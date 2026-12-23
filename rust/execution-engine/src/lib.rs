//! Execution Engine Component
//!
//! Handles order routing, smart order execution, and slippage minimization.
mod broker;
mod gate;
pub mod retry;
pub mod router;
pub mod slippage;
pub mod stop_loss_executor;

pub use gate::{LIVE_OPT_IN_VALUE, LIVE_OPT_IN_VAR};
pub use retry::RetryPolicy;
pub use router::{AlpacaOrderResponse, OrderRouter, DRY_RUN_STATUS};
pub use slippage::{MarketConditions, SlippageEstimator};
pub use stop_loss_executor::StopLossExecutor;

use common::{types::Order, PreTradeCheck, Result};
use std::sync::Arc;

pub struct ExecutionEngineService {
    router: OrderRouter,
}

impl ExecutionEngineService {
    /// `pre_trade` is consulted for every order, in dry-run and live mode.
    /// Pass [`common::DenyAll`] when there is no real risk check.
    pub async fn new(
        config: common::config::ExecutionConfig,
        pre_trade: Arc<dyn PreTradeCheck>,
    ) -> Result<Self> {
        Ok(Self {
            router: OrderRouter::new(config)?.with_pre_trade_check(pre_trade),
        })
    }

    /// Check risk, then route. In dry-run mode the reply has
    /// [`DRY_RUN_STATUS`] and nothing was executed.
    pub async fn submit_order(&self, order: Order) -> Result<AlpacaOrderResponse> {
        // No market data feed yet, so there is no reference price to pass.
        self.router.route(order, None).await
    }
}
