//! Latching kill switch on the daily loss.

use common::{config::RiskConfig, Result, TradingError};
use tracing::error;

pub struct CircuitBreaker {
    config: RiskConfig,
    is_tripped: bool,
}

impl CircuitBreaker {
    pub fn new(config: RiskConfig) -> Self {
        Self {
            config,
            is_tripped: false,
        }
    }

    /// Trip if the daily loss reached the threshold or cannot be evaluated.
    /// Does nothing when `enable_circuit_breaker` is off. Never un-trips.
    pub fn evaluate(&mut self, daily_pnl: f64) {
        let threshold = self.config.max_loss_threshold;
        let healthy = daily_pnl.is_finite() && threshold.is_finite() && daily_pnl > -threshold;
        if self.config.enable_circuit_breaker && !healthy && !self.is_tripped {
            error!("Circuit breaker tripped: daily P&L {daily_pnl}, limit {threshold}");
            self.trip();
        }
    }

    pub fn check(&self) -> Result<()> {
        if self.is_tripped {
            return Err(TradingError::RiskCheck(
                "Circuit breaker tripped".to_string(),
            ));
        }
        Ok(())
    }

    pub fn is_tripped(&self) -> bool {
        self.is_tripped
    }

    pub fn trip(&mut self) {
        self.is_tripped = true;
    }

    /// The only way to clear a trip.
    pub fn reset(&mut self) {
        self.is_tripped = false;
    }
}
