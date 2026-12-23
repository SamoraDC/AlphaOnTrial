pub mod circuit_breaker;
/// Risk Management Component
///
/// Enforces position limits, tracks P&L, and manages stop-loss triggers.
pub mod limits;
pub mod pnl;
mod pre_trade;
mod realized;
mod stop_state;
pub mod stops;

pub use circuit_breaker::CircuitBreaker;
pub use limits::LimitChecker;
pub use pnl::PnLTracker;
pub use pre_trade::SharedRiskManager;
pub use stops::{StopLossConfig, StopLossTrigger, StopLossType, StopManager};

use common::{
    types::{Order, Position, Price},
    Result,
};
use tracing::{info, warn};

pub struct RiskManagerService {
    limit_checker: LimitChecker,
    pnl_tracker: PnLTracker,
    stop_manager: StopManager,
    circuit_breaker: CircuitBreaker,
}

impl RiskManagerService {
    pub fn new(config: common::config::RiskConfig) -> Result<Self> {
        info!("Initializing Risk Manager Service");
        Ok(Self {
            limit_checker: LimitChecker::new(config.clone()),
            pnl_tracker: PnLTracker::new(),
            stop_manager: StopManager::new(config.clone()),
            circuit_breaker: CircuitBreaker::new(config),
        })
    }

    /// Approve or reject an order. While the circuit breaker is tripped only
    /// orders that reduce an existing position pass.
    pub fn check_order(&self, order: &Order) -> Result<bool> {
        self.limit_checker.check(order)?;
        if !self.limit_checker.is_reducing(order) {
            self.circuit_breaker.check()?;
        }
        Ok(true)
    }

    /// Feed a position snapshot to P&L, limits, circuit breaker and stops.
    pub fn update_position(&mut self, position: Position) -> Option<StopLossTrigger> {
        self.pnl_tracker.update(&position);

        // An unusable snapshot is logged and halts trading inside the checker.
        if self.limit_checker.update_position(position.clone()).is_ok() {
            self.evaluate_breaker();
        }

        let trigger = self.stop_manager.check(&position);

        if trigger.is_some() {
            warn!("Stop-loss triggered for position: {:?}", position.symbol);
        }

        trigger
    }

    /// Record a market price, needed to value market orders.
    pub fn set_reference_price(&mut self, symbol: &str, price: Price) -> Result<()> {
        self.limit_checker.set_reference_price(symbol, price)?;
        self.evaluate_breaker();
        Ok(())
    }

    /// Restart the daily P&L. A tripped circuit breaker stays tripped.
    pub fn start_new_day(&mut self) {
        self.limit_checker.reset_daily_pnl();
        self.pnl_tracker.reset_daily_pnl();
    }

    /// Explicitly re-enable trading after a circuit breaker trip.
    pub fn reset_circuit_breaker(&mut self) {
        self.circuit_breaker.reset();
    }

    /// Get circuit breaker for direct access
    pub fn circuit_breaker(&self) -> &CircuitBreaker {
        &self.circuit_breaker
    }

    fn evaluate_breaker(&mut self) {
        self.circuit_breaker
            .evaluate(self.limit_checker.get_daily_pnl());
    }

    /// Set a custom stop-loss for a position
    pub fn set_stop_loss(&mut self, position: &Position, config: StopLossConfig) -> Result<()> {
        self.stop_manager.set_stop(position, config)
    }

    /// Remove stop-loss for a symbol
    pub fn remove_stop_loss(&mut self, symbol: &common::types::Symbol) {
        self.stop_manager.remove_stop(symbol);
    }

    /// Get stop manager for direct access
    pub fn stop_manager(&self) -> &StopManager {
        &self.stop_manager
    }

    /// Get mutable stop manager for direct access
    pub fn stop_manager_mut(&mut self) -> &mut StopManager {
        &mut self.stop_manager
    }

    /// Get limit checker for direct access
    pub fn limit_checker(&self) -> &LimitChecker {
        &self.limit_checker
    }

    /// Get P&L tracker for direct access
    pub fn pnl_tracker(&self) -> &PnLTracker {
        &self.pnl_tracker
    }
}
