//! Stop-loss management.
//!
//! A stop fires once. It is re-armed when the position goes flat, changes side
//! or open time, grows, or when `set_stop`/`remove_stop` is called. Callers must
//! act on the returned [`StopLossTrigger`]; nothing is executed here.

pub use crate::stop_state::{StopLossConfig, StopLossState, StopLossType};

use crate::stop_state::{positive, valid_percentage};
use common::{
    config::RiskConfig,
    types::{Position, Price, Side, Symbol},
    Result,
};
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use tracing::{info, warn};

/// Manages stop-loss orders and triggers
pub struct StopManager {
    config: RiskConfig,
    /// Stop states per symbol, including fired ones
    stops: HashMap<String, StopLossState>,
    /// Triggered stops pending execution
    triggered_stops: Vec<(Symbol, String)>, // (symbol, reason)
}

impl StopManager {
    pub fn new(config: RiskConfig) -> Self {
        info!(
            "Initializing StopManager with config: stop_loss={}%, trailing={}%",
            config.stop_loss_percent, config.trailing_stop_percent
        );
        Self {
            config,
            stops: HashMap::new(),
            triggered_stops: Vec::new(),
        }
    }

    /// Add or update stop-loss for a position
    pub fn set_stop(&mut self, position: &Position, config: StopLossConfig) -> Result<()> {
        let state = StopLossState::new(position, config, None)?;
        self.insert(&position.symbol.0, state);
        Ok(())
    }

    fn insert(&mut self, symbol: &str, state: StopLossState) {
        info!(
            "Stop-loss set for {symbol}: type={:?}, trigger_price={:.8}, entry_price={:.8}",
            state.config.stop_type, state.trigger_price.0, state.entry_price.0
        );
        self.stops.insert(symbol.to_string(), state);
    }

    /// Remove stop-loss for a symbol
    pub fn remove_stop(&mut self, symbol: &Symbol) {
        if self.stops.remove(&symbol.0).is_some() {
            info!("Stop-loss removed for {}", symbol.0);
        }
    }

    /// Default stop from the risk config: the tighter of the entry stop and
    /// the trailing stop. Either is skipped if its percentage is not in (0, 100].
    fn default_state(&self, position: &Position) -> Option<StopLossState> {
        let fixed = self.config.stop_loss_percent;
        let trailing = self.config.trailing_stop_percent;
        let stop = if valid_percentage(fixed) {
            StopLossConfig::static_stop(fixed)
        } else {
            StopLossConfig::trailing_stop(trailing)
        };
        stop.and_then(|config| StopLossState::new(position, config, Some(trailing)))
            .map_err(|e| warn!("No default stop for {}: {e}", position.symbol.0))
            .ok()
    }

    /// Check position against stop-loss rules
    pub fn check(&mut self, position: &Position) -> Option<StopLossTrigger> {
        let symbol = position.symbol.0.as_str();
        let quantity = position.quantity.0;
        if quantity == 0.0 {
            self.stops.remove(symbol);
            return None;
        }
        // A bad tick must neither fire a stop nor move the trailing extreme.
        if !positive(quantity)
            || !positive(position.current_price.0)
            || !positive(position.entry_price.0)
        {
            warn!("Ignoring invalid position in stop check: {position:?}");
            return None;
        }

        if self
            .stops
            .get(symbol)
            .is_some_and(|s| !s.protects(position) || s.outgrown_by(position))
        {
            self.stops.remove(symbol);
        }
        if !self.stops.contains_key(symbol) {
            let state = self.default_state(position)?;
            self.insert(symbol, state);
        }

        let state = self.stops.get_mut(symbol)?;
        if state.fired {
            return None;
        }
        if let Err(e) = state.sync(position) {
            warn!("Failed to update stop for {symbol}: {e}");
            return None;
        }

        let direction = match position.side {
            Side::Bid => 1.0,
            Side::Ask => -1.0,
        };
        let pnl = (position.current_price.0 - position.entry_price.0) * quantity * direction;
        let price_hit = state.update(position.current_price);
        let max_loss = state.config.max_loss_value;
        let loss_hit = max_loss.is_some_and(|limit| pnl <= -limit);
        if !price_hit && !loss_hit {
            return None;
        }

        state.fired = true;
        let stop_type = state.binding;
        let trigger_price = state.trigger_price;
        let reason = if price_hit {
            format!(
                "{stop_type:?} stop triggered at {:.8} (current: {:.8})",
                trigger_price.0, position.current_price.0
            )
        } else {
            format!(
                "Max loss ${:.2} exceeded (current loss: ${:.2})",
                max_loss.unwrap_or_default(),
                -pnl
            )
        };
        warn!("STOP-LOSS TRIGGERED for {symbol}: {reason}");
        self.triggered_stops
            .push((position.symbol.clone(), reason.clone()));

        Some(StopLossTrigger {
            symbol: position.symbol.clone(),
            position: position.clone(),
            trigger_price,
            current_price: position.current_price,
            unrealized_pnl: pnl,
            stop_type,
            reason,
        })
    }

    /// Get all stop-loss states, including fired ones awaiting re-arm
    pub fn get_active_stops(&self) -> &HashMap<String, StopLossState> {
        &self.stops
    }

    /// Get triggered stops (pending execution)
    pub fn get_triggered_stops(&self) -> &Vec<(Symbol, String)> {
        &self.triggered_stops
    }

    /// Clear triggered stops after processing
    pub fn clear_triggered(&mut self) {
        self.triggered_stops.clear();
    }

    /// Get stop-loss state for a specific symbol
    pub fn get_stop(&self, symbol: &Symbol) -> Option<&StopLossState> {
        self.stops.get(&symbol.0)
    }

    /// Check if a position has an armed stop
    pub fn has_stop(&self, symbol: &Symbol) -> bool {
        self.stops.get(&symbol.0).is_some_and(|s| !s.fired)
    }
}

/// Stop-loss trigger event: an order intent the caller must act on.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StopLossTrigger {
    pub symbol: Symbol,
    pub position: Position,
    pub trigger_price: Price,
    pub current_price: Price,
    pub unrealized_pnl: f64,
    pub stop_type: StopLossType,
    pub reason: String,
}

impl StopLossTrigger {
    /// Get the quantity to close (full position)
    pub fn close_quantity(&self) -> common::types::Quantity {
        self.position.quantity
    }

    /// Get the side for the closing order (opposite of position side)
    pub fn close_side(&self) -> Side {
        match self.position.side {
            Side::Bid => Side::Ask, // Close long with sell
            Side::Ask => Side::Bid, // Close short with buy
        }
    }
}

#[cfg(test)]
#[path = "stops_tests.rs"]
mod tests;
