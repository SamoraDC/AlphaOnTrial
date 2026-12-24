//! Stop-loss configuration and per-position trigger state.

use chrono::{DateTime, Utc};
use common::{
    types::{Position, Price, Quantity, Side},
    Result, TradingError,
};
use serde::{Deserialize, Serialize};
use tracing::debug;

/// Stop-loss type configuration
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub enum StopLossType {
    /// Static stop-loss at a fixed percentage from entry
    Static,
    /// Trailing stop-loss that follows price movements
    Trailing,
    /// Absolute stop-loss at a specific price level
    Absolute,
}

/// Stop-loss configuration per position
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StopLossConfig {
    /// Type of stop-loss
    pub stop_type: StopLossType,
    /// Percentage-based stop (for Static and Trailing)
    pub percentage: Option<f64>,
    /// Absolute price level (for Absolute type)
    pub price_level: Option<Price>,
    /// Maximum loss in absolute value (currency units)
    pub max_loss_value: Option<f64>,
}

pub(crate) fn positive(value: f64) -> bool {
    value.is_finite() && value > 0.0
}

pub(crate) fn valid_percentage(value: f64) -> bool {
    positive(value) && value <= 100.0
}

fn invalid(message: &str) -> TradingError {
    TradingError::Configuration(message.to_string())
}

impl StopLossConfig {
    /// Create a static stop-loss configuration
    pub fn static_stop(percentage: f64) -> Result<Self> {
        Self {
            stop_type: StopLossType::Static,
            percentage: Some(percentage),
            price_level: None,
            max_loss_value: None,
        }
        .validated()
    }

    /// Create a trailing stop-loss configuration
    pub fn trailing_stop(percentage: f64) -> Result<Self> {
        Self {
            stop_type: StopLossType::Trailing,
            percentage: Some(percentage),
            price_level: None,
            max_loss_value: None,
        }
        .validated()
    }

    /// Create an absolute price stop-loss configuration
    pub fn absolute_stop(price_level: Price) -> Result<Self> {
        Self {
            stop_type: StopLossType::Absolute,
            percentage: None,
            price_level: Some(price_level),
            max_loss_value: None,
        }
        .validated()
    }

    /// Add maximum loss value constraint
    pub fn with_max_loss(mut self, max_loss: f64) -> Result<Self> {
        self.max_loss_value = Some(max_loss);
        self.validated()
    }

    /// Reject missing, non-finite or out-of-range values.
    pub(crate) fn validated(self) -> Result<Self> {
        let level_ok = match self.stop_type {
            StopLossType::Static | StopLossType::Trailing => {
                self.percentage.is_some_and(valid_percentage)
            }
            StopLossType::Absolute => self.price_level.is_some_and(|p| positive(p.0)),
        };
        if !level_ok {
            return Err(invalid(
                "Stop-loss needs a percentage in (0, 100] or a positive price",
            ));
        }
        if self.max_loss_value.is_some_and(|loss| !positive(loss)) {
            return Err(invalid("Maximum loss value must be positive"));
        }
        Ok(self)
    }
}

/// Tracked stop-loss state for a position
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StopLossState {
    pub(crate) config: StopLossConfig,
    /// Additional trailing distance from the best price, if any
    trailing_percent: Option<f64>,
    /// Current stop-loss trigger price
    pub(crate) trigger_price: Price,
    /// Which rule produced `trigger_price`
    pub(crate) binding: StopLossType,
    /// Highest price seen (for trailing stops on long positions)
    highest_price: Price,
    /// Lowest price seen (for trailing stops on short positions)
    lowest_price: Price,
    /// Position entry price
    pub(crate) entry_price: Price,
    /// Position side
    side: Side,
    /// Open time of the protected position
    opened_at: DateTime<Utc>,
    /// Largest quantity covered
    quantity: Quantity,
    /// Set once the stop has fired
    pub(crate) fired: bool,
}

impl StopLossState {
    pub(crate) fn new(
        position: &Position,
        config: StopLossConfig,
        trailing_percent: Option<f64>,
    ) -> Result<Self> {
        let config = config.validated()?;
        let (entry, current) = (position.entry_price.0, position.current_price.0);
        if !positive(entry) || !positive(current) {
            return Err(invalid("Position prices must be finite and positive"));
        }
        let trailing_percent = match config.stop_type {
            StopLossType::Trailing => config.percentage,
            _ => trailing_percent.filter(|&p| valid_percentage(p)),
        };
        let trigger_price = Self::entry_trigger(position, &config)?;
        let mut state = Self {
            binding: config.stop_type,
            config,
            trailing_percent,
            trigger_price,
            highest_price: Price(entry.max(current)),
            lowest_price: Price(entry.min(current)),
            entry_price: position.entry_price,
            side: position.side,
            opened_at: position.opened_at,
            quantity: position.quantity,
            fired: false,
        };
        state.ratchet();
        Ok(state)
    }

    /// Trigger implied by the entry price alone.
    fn entry_trigger(position: &Position, config: &StopLossConfig) -> Result<Price> {
        match (config.stop_type, config.percentage, config.price_level) {
            (StopLossType::Absolute, _, Some(level)) => Ok(level),
            (StopLossType::Static | StopLossType::Trailing, Some(percentage), _) => {
                let distance = percentage / 100.0;
                let factor = match position.side {
                    Side::Bid => 1.0 - distance, // Long: stop below entry
                    Side::Ask => 1.0 + distance, // Short: stop above entry
                };
                Ok(Price(position.entry_price.0 * factor))
            }
            _ => Err(invalid("Incomplete stop-loss configuration")),
        }
    }

    /// Move the trigger toward the price; it never loosens.
    fn ratchet(&mut self) {
        let Some(percentage) = self.trailing_percent else {
            return;
        };
        let candidate = match self.side {
            Side::Bid => self.highest_price.0 * (1.0 - percentage / 100.0),
            Side::Ask => self.lowest_price.0 * (1.0 + percentage / 100.0),
        };
        let tighter = match self.side {
            Side::Bid => candidate > self.trigger_price.0,
            Side::Ask => candidate < self.trigger_price.0,
        };
        if tighter {
            debug!("Trailing stop: {} -> {candidate}", self.trigger_price.0);
            self.trigger_price = Price(candidate);
            self.binding = StopLossType::Trailing;
        }
    }

    /// Whether this state still belongs to `position`.
    pub(crate) fn protects(&self, position: &Position) -> bool {
        self.side == position.side && self.opened_at == position.opened_at
    }

    /// Whether this stop may act. After firing it stays latched while the
    /// position only shrinks, and re-arms (same configuration) if it grows.
    pub(crate) fn armed_for(&mut self, position: &Position) -> bool {
        if self.fired {
            if position.quantity.0 > self.quantity.0 {
                self.fired = false;
            } else {
                self.quantity = position.quantity;
            }
        }
        !self.fired
    }

    /// Follow adds and reductions of the position.
    pub(crate) fn sync(&mut self, position: &Position) -> Result<()> {
        self.quantity = position.quantity;
        if position.entry_price != self.entry_price {
            self.entry_price = position.entry_price;
            let from_entry = Self::entry_trigger(position, &self.config)?;
            let tighter = match self.side {
                Side::Bid => from_entry.0 > self.trigger_price.0,
                Side::Ask => from_entry.0 < self.trigger_price.0,
            };
            // A trailing stop never loosens; a plain stop follows the entry.
            if tighter || self.trailing_percent.is_none() {
                self.trigger_price = from_entry;
                self.binding = self.config.stop_type;
            }
        }
        Ok(())
    }

    /// Update with a new price and report whether the stop is hit.
    pub(crate) fn update(&mut self, current_price: Price) -> bool {
        if current_price.0 > self.highest_price.0 {
            self.highest_price = current_price;
        }
        if current_price.0 < self.lowest_price.0 {
            self.lowest_price = current_price;
        }
        self.ratchet();
        match self.side {
            Side::Bid => current_price.0 <= self.trigger_price.0,
            Side::Ask => current_price.0 >= self.trigger_price.0,
        }
    }
}
