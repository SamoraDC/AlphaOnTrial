//! Connects the risk manager to the order router.

use crate::RiskManagerService;
use common::{types::Order, PreTradeCheck, Result, TradingError};
use std::sync::{Arc, RwLock};

/// A risk manager that one task updates while the order router consults it.
///
/// If a panic poisoned the lock the state cannot be trusted, so every order is
/// denied.
#[derive(Clone)]
pub struct SharedRiskManager(Arc<RwLock<RiskManagerService>>);

impl SharedRiskManager {
    pub fn new(service: RiskManagerService) -> Self {
        Self(Arc::new(RwLock::new(service)))
    }

    /// Update the state, for example with a new position or price.
    pub fn update<T>(&self, change: impl FnOnce(&mut RiskManagerService) -> T) -> Result<T> {
        let mut service = self.0.write().map_err(|_| unusable())?;
        Ok(change(&mut service))
    }
}

impl PreTradeCheck for SharedRiskManager {
    fn check(&self, order: &Order) -> Result<()> {
        let service = self.0.read().map_err(|_| unusable())?;
        service.check_order(order).map(|_| ())
    }
}

fn unusable() -> TradingError {
    TradingError::Risk("risk manager state is unusable after a panic".to_string())
}
