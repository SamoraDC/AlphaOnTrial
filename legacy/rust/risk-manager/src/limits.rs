//! Pre-trade limits. Every check fails closed: anything that cannot be valued
//! is rejected.
//!
//! Orders that only reduce an existing position are exempt from the size,
//! exposure, position-count and daily-loss limits.

use crate::realized::RealizedBaselines;
use common::{
    config::RiskConfig,
    types::{Order, OrderType, Position, Price, Side},
    Result, TradingError,
};
use std::collections::{HashMap, HashSet};
use tracing::warn;

pub struct LimitChecker {
    config: RiskConfig,
    positions: HashMap<String, Position>,
    /// Latest known price per symbol, used to value orders.
    marks: HashMap<String, f64>,
    /// Symbols whose last snapshot was unusable; trading halts until repaired.
    invalid: HashSet<String>,
    realized_seen: RealizedBaselines,
    realized_total: f64,
    /// Realized + unrealized at the start of the day.
    day_start_pnl: f64,
}

fn positive(value: f64) -> bool {
    value.is_finite() && value > 0.0
}

/// NaN counts as exceeding the limit.
fn exceeds(value: f64, limit: f64) -> bool {
    value.is_nan() || value > limit
}

fn signed_quantity(position: &Position) -> f64 {
    match position.side {
        Side::Bid => position.quantity.0,
        Side::Ask => -position.quantity.0,
    }
}

fn reject(message: String) -> TradingError {
    TradingError::Risk(message)
}

impl LimitChecker {
    pub fn new(config: RiskConfig) -> Self {
        Self {
            config,
            positions: HashMap::new(),
            marks: HashMap::new(),
            invalid: HashSet::new(),
            realized_seen: RealizedBaselines::default(),
            realized_total: 0.0,
            day_start_pnl: 0.0,
        }
    }

    /// Multi-level risk check
    pub fn check(&self, order: &Order) -> Result<()> {
        self.check_config()?;
        let price = self.valuation_price(order)?;
        if !self.invalid.is_empty() {
            return Err(reject(format!(
                "Unusable position data for {:?}",
                self.invalid
            )));
        }
        if self.is_reducing(order) {
            return Ok(());
        }
        self.check_size_and_exposure(order, price)?;
        self.check_open_positions(order)?;
        self.check_daily_loss()
    }

    /// True if the order can only shrink the current position.
    pub fn is_reducing(&self, order: &Order) -> bool {
        let quantity = order.quantity.0;
        positive(quantity)
            && self
                .positions
                .get(&order.symbol.0)
                .is_some_and(|p| p.side != order.side && quantity <= p.quantity.0)
    }

    fn check_config(&self) -> Result<()> {
        let c = &self.config;
        if positive(c.max_position_size)
            && positive(c.max_notional_exposure)
            && positive(c.max_loss_threshold)
        {
            Ok(())
        } else {
            Err(reject("Risk limits are not finite positive numbers".into()))
        }
    }

    /// Validate the order and return the price used to value it: the highest of
    /// the order's own prices and the latest mark, so a low limit price cannot
    /// understate a marketable order.
    fn valuation_price(&self, order: &Order) -> Result<f64> {
        if !positive(order.quantity.0) {
            return Err(reject(format!("Invalid quantity {}", order.quantity.0)));
        }
        let prices = [order.price, order.stop_price];
        if prices.iter().flatten().any(|p| !positive(p.0)) {
            return Err(reject(format!(
                "Invalid order price for {}",
                order.symbol.0
            )));
        }
        let missing = match order.order_type {
            OrderType::Market => false,
            OrderType::Limit => order.price.is_none(),
            OrderType::StopMarket => order.stop_price.is_none(),
            OrderType::StopLimit => order.price.is_none() || order.stop_price.is_none(),
        };
        let price = prices
            .iter()
            .flatten()
            .map(|p| p.0)
            .chain(self.marks.get(&order.symbol.0).copied())
            .fold(0.0, f64::max);
        if missing || !positive(price) {
            return Err(reject(format!(
                "No price to value order for {}",
                order.symbol.0
            )));
        }
        Ok(price)
    }

    fn check_size_and_exposure(&self, order: &Order, price: f64) -> Result<()> {
        let max_size = self.config.max_position_size;
        let order_value = price * order.quantity.0;
        if exceeds(order_value, max_size) {
            return Err(reject(format!(
                "Order size {order_value} exceeds max position size {max_size}"
            )));
        }

        let held = self
            .positions
            .get(&order.symbol.0)
            .map_or(0.0, signed_quantity);
        let change = match order.side {
            Side::Bid => order.quantity.0,
            Side::Ask => -order.quantity.0,
        };
        let new_value = (held + change).abs() * price;
        if exceeds(new_value, max_size) {
            return Err(reject(format!(
                "Position size {new_value} would exceed max {max_size}"
            )));
        }

        let other: f64 = self
            .positions
            .values()
            .filter(|p| p.symbol != order.symbol)
            .map(|p| p.quantity.0 * p.current_price.0)
            .sum();
        let total = other + new_value;
        if exceeds(total, self.config.max_notional_exposure) {
            return Err(reject(format!(
                "Total exposure {total} would exceed max {}",
                self.config.max_notional_exposure
            )));
        }
        Ok(())
    }

    fn check_open_positions(&self, order: &Order) -> Result<()> {
        let max = self.config.max_open_positions;
        if !self.positions.contains_key(&order.symbol.0) && self.positions.len() >= max {
            return Err(reject(format!(
                "Open positions {} would exceed max {max}",
                self.positions.len()
            )));
        }
        Ok(())
    }

    fn check_daily_loss(&self) -> Result<()> {
        let pnl = self.get_daily_pnl();
        if pnl.is_nan() || pnl <= -self.config.max_loss_threshold {
            return Err(reject(format!(
                "Daily loss {pnl} exceeds threshold {}",
                self.config.max_loss_threshold
            )));
        }
        Ok(())
    }

    /// Record the latest price of a symbol, revaluing any open position.
    pub fn set_reference_price(&mut self, symbol: &str, price: Price) -> Result<()> {
        if !positive(price.0) {
            return Err(reject(format!("Invalid price {} for {symbol}", price.0)));
        }
        self.marks.insert(symbol.to_string(), price.0);
        if let Some(position) = self.positions.get_mut(symbol) {
            position.current_price = price;
            position.unrealized_pnl =
                (price.0 - position.entry_price.0) * signed_quantity(position);
        }
        Ok(())
    }

    /// Update position tracking from a snapshot.
    ///
    /// `realized_pnl` is cumulative for the life of the position; only its
    /// change is counted. A zero quantity closes the position. Unrealized P&L is
    /// recomputed from the prices. An unusable snapshot halts trading.
    pub fn update_position(&mut self, mut position: Position) -> Result<()> {
        let symbol = position.symbol.0.clone();
        let quantity = position.quantity.0;
        let open = quantity != 0.0;
        let usable = quantity.is_finite()
            && quantity >= 0.0
            && position.realized_pnl.is_finite()
            && (!open || (positive(position.entry_price.0) && positive(position.current_price.0)));
        if !usable {
            warn!("Unusable position snapshot: {position:?}");
            self.invalid.insert(symbol.clone());
            return Err(reject(format!("Unusable position snapshot for {symbol}")));
        }
        self.invalid.remove(&symbol);

        self.realized_total += self
            .realized_seen
            .delta(&symbol, position.realized_pnl, open);

        if open {
            position.unrealized_pnl =
                (position.current_price.0 - position.entry_price.0) * signed_quantity(&position);
            self.marks.insert(symbol.clone(), position.current_price.0);
            self.positions.insert(symbol, position);
        } else {
            if positive(position.current_price.0) {
                self.marks.insert(symbol.clone(), position.current_price.0);
            }
            self.positions.remove(&symbol);
        }
        Ok(())
    }

    fn total_pnl(&self) -> f64 {
        let unrealized: f64 = self.positions.values().map(|p| p.unrealized_pnl).sum();
        self.realized_total + unrealized
    }

    /// Start a new trading day.
    pub fn reset_daily_pnl(&mut self) {
        self.day_start_pnl = self.total_pnl();
    }

    /// Get current positions
    pub fn get_positions(&self) -> &HashMap<String, Position> {
        &self.positions
    }

    /// Realized plus unrealized P&L since the start of the day.
    pub fn get_daily_pnl(&self) -> f64 {
        self.total_pnl() - self.day_start_pnl
    }
}
