//! Average-cost P&L accounting for long and short positions.
//!
//! Invariant, for fills applied through the tracker:
//! `equity change = realized + unrealized - fees`.

use crate::realized::RealizedBaselines;
use chrono::{DateTime, Utc};
use common::types::{Position, Price, Quantity, Side, Symbol, Trade};
use common::{Result, TradingError};
use std::collections::HashMap;
use tracing::warn;

/// Residual quantities below this fraction of the traded size are rounding dust.
const QTY_TOLERANCE: f64 = 1e-9;

#[derive(Debug, Clone)]
pub struct PositionState {
    /// Absolute size; direction is given by `side`.
    pub quantity: Quantity,
    pub avg_entry_price: Price,
    /// `Bid` is long, `Ask` is short.
    pub side: Side,
    /// Gross realized P&L since the position was opened (flips included).
    pub realized_pnl: f64,
    /// Entry notional of the open quantity.
    pub total_cost: f64,
    /// Time the current direction was opened.
    pub opened_at: DateTime<Utc>,
}

pub struct PnLTracker {
    positions: HashMap<String, PositionState>,
    total_realized_pnl: f64,
    daily_pnl: f64,
    total_fees: f64,
    trade_count: u64,
    realized_seen: RealizedBaselines,
}

fn direction(side: Side) -> f64 {
    match side {
        Side::Bid => 1.0,
        Side::Ask => -1.0,
    }
}

fn positive(value: f64) -> bool {
    value.is_finite() && value > 0.0
}

impl PnLTracker {
    pub fn new() -> Self {
        Self {
            positions: HashMap::new(),
            total_realized_pnl: 0.0,
            daily_pnl: 0.0,
            total_fees: 0.0,
            trade_count: 0,
            realized_seen: RealizedBaselines::default(),
        }
    }

    /// Apply a fill without fees.
    pub fn update_with_trade(&mut self, symbol: &str, trade: &Trade) -> Result<()> {
        self.update_with_trade_and_fee(symbol, trade, 0.0)
    }

    /// Apply a fill. Invalid input is rejected and leaves the book untouched.
    /// A negative `fee` is a rebate.
    pub fn update_with_trade_and_fee(
        &mut self,
        symbol: &str,
        trade: &Trade,
        fee: f64,
    ) -> Result<()> {
        let (qty, price) = (trade.quantity.0, trade.price.0);
        if !positive(qty) || !positive(price) || !fee.is_finite() || trade.symbol.0 != symbol {
            return Err(TradingError::OrderValidation(format!(
                "invalid fill for {symbol}: symbol={} qty={qty} price={price} fee={fee}",
                trade.symbol.0
            )));
        }

        let signed = qty * direction(trade.side);
        let mut state = self.positions.remove(symbol).unwrap_or(PositionState {
            quantity: Quantity(0.0),
            avg_entry_price: Price(0.0),
            side: trade.side,
            realized_pnl: 0.0,
            total_cost: 0.0,
            opened_at: trade.timestamp,
        });
        let held = state.quantity.0 * direction(state.side);
        let mut remaining = held + signed;
        if remaining.abs() <= QTY_TOLERANCE * held.abs().max(qty) {
            remaining = 0.0;
        }

        if held == 0.0 || held.signum() == signed.signum() {
            // Open or add: weighted average entry.
            let cost = state.avg_entry_price.0 * held.abs() + price * qty;
            state.avg_entry_price = Price(cost / remaining.abs());
        } else {
            // Reduce, close or flip: realize on the quantity actually closed.
            let closed = qty.min(held.abs());
            let pnl = (price - state.avg_entry_price.0) * closed * held.signum();
            state.realized_pnl += pnl;
            self.total_realized_pnl += pnl;
            self.daily_pnl += pnl;
            if remaining != 0.0 && remaining.signum() != held.signum() {
                state.avg_entry_price = Price(price);
                state.opened_at = trade.timestamp;
            }
        }

        self.total_fees += fee;
        self.daily_pnl -= fee;
        self.trade_count += 1;

        self.realized_seen
            .delta(symbol, state.realized_pnl, remaining != 0.0);
        if remaining != 0.0 {
            state.side = if remaining > 0.0 {
                Side::Bid
            } else {
                Side::Ask
            };
            state.quantity = Quantity(remaining.abs());
            state.total_cost = state.avg_entry_price.0 * remaining.abs();
            self.positions.insert(symbol.to_string(), state);
        }
        Ok(())
    }

    /// Unrealized P&L of one symbol; zero if flat, NaN if the price is invalid.
    pub fn calculate_unrealized_pnl(&self, symbol: &str, current_price: Price) -> f64 {
        let Some(position) = self.positions.get(symbol) else {
            return 0.0;
        };
        if !positive(current_price.0) {
            return f64::NAN;
        }
        (current_price.0 - position.avg_entry_price.0)
            * position.quantity.0
            * direction(position.side)
    }

    /// Total unrealized P&L; NaN if any open position has no valid price.
    pub fn get_unrealized_pnl(&self, current_prices: &HashMap<String, Price>) -> f64 {
        self.positions
            .keys()
            .map(|symbol| {
                current_prices.get(symbol).map_or(f64::NAN, |&price| {
                    self.calculate_unrealized_pnl(symbol, price)
                })
            })
            .sum()
    }

    /// Realized + unrealized - fees.
    pub fn get_total_pnl(&self, current_prices: &HashMap<String, Price>) -> f64 {
        self.total_realized_pnl + self.get_unrealized_pnl(current_prices) - self.total_fees
    }

    /// Convert internal state to Position for compatibility
    pub fn to_position(&self, symbol: &str, current_price: Price) -> Option<Position> {
        self.positions.get(symbol).map(|state| Position {
            symbol: Symbol(symbol.to_string()),
            side: state.side,
            quantity: state.quantity,
            entry_price: state.avg_entry_price,
            current_price,
            unrealized_pnl: self.calculate_unrealized_pnl(symbol, current_price),
            realized_pnl: state.realized_pnl,
            opened_at: state.opened_at,
            updated_at: Utc::now(),
        })
    }

    /// Realized P&L net of fees since the last reset (excludes unrealized).
    pub fn get_daily_pnl(&self) -> f64 {
        self.daily_pnl
    }

    /// Reset daily P&L
    pub fn reset_daily_pnl(&mut self) {
        self.daily_pnl = 0.0;
    }

    /// Get position state
    pub fn get_position(&self, symbol: &str) -> Option<&PositionState> {
        self.positions.get(symbol)
    }

    /// Get all positions
    pub fn get_all_positions(&self) -> &HashMap<String, PositionState> {
        &self.positions
    }

    /// Gross realized P&L (before fees).
    pub fn get_realized_pnl(&self) -> f64 {
        self.total_realized_pnl
    }

    /// Fees paid on fills.
    pub fn get_total_fees(&self) -> f64 {
        self.total_fees
    }

    /// Get trade count
    pub fn get_trade_count(&self) -> u64 {
        self.trade_count
    }

    /// Replace a symbol's state with an external snapshot.
    ///
    /// `position.realized_pnl` is cumulative for the life of the position, so
    /// only its change since the previous snapshot is booked. A zero quantity
    /// closes the position.
    pub fn update(&mut self, position: &Position) {
        let qty = position.quantity.0;
        let open = qty != 0.0;
        if !qty.is_finite()
            || qty < 0.0
            || !position.realized_pnl.is_finite()
            || (open && !positive(position.entry_price.0))
        {
            warn!("Ignoring invalid position snapshot: {position:?}");
            return;
        }

        self.positions.remove(&position.symbol.0);
        let delta = self
            .realized_seen
            .delta(&position.symbol.0, position.realized_pnl, open);
        self.total_realized_pnl += delta;
        self.daily_pnl += delta;

        if open {
            let state = PositionState {
                quantity: position.quantity,
                avg_entry_price: position.entry_price,
                side: position.side,
                realized_pnl: position.realized_pnl,
                total_cost: position.entry_price.0 * qty,
                opened_at: position.opened_at,
            };
            self.positions.insert(position.symbol.0.clone(), state);
        }
    }
}

impl Default for PnLTracker {
    fn default() -> Self {
        Self::new()
    }
}
