//! The order path must not be able to bypass the risk manager.

mod support;

use common::config::ExecutionConfig;
use common::types::{Price, Side};
use execution_engine::{ExecutionEngineService, DRY_RUN_STATUS};
use risk_manager::{RiskManagerService, SharedRiskManager};
use std::sync::Arc;
use support::{config, order, position};

fn dry_run() -> ExecutionConfig {
    ExecutionConfig {
        exchange_api_url: "https://paper-api.alpaca.markets/v2".into(),
        api_key: None,
        api_secret: None,
        rate_limit_per_second: 100,
        retry_attempts: 1,
        retry_delay_ms: 1,
        paper_trading: true,
        max_slippage_bps: 50.0,
    }
}

#[tokio::test]
async fn risk_limits_and_breaker_stop_orders_before_the_router() -> common::Result<()> {
    let risk = SharedRiskManager::new(RiskManagerService::new(config())?);
    risk.update(|r| r.set_reference_price("AAPL", Price(100.0)))??;
    let engine = ExecutionEngineService::new(dry_run(), Arc::new(risk.clone())).await?;

    let accepted = engine
        .submit_order(order("AAPL", Side::Bid, 10.0, None))
        .await?;
    assert_eq!(accepted.status, DRY_RUN_STATUS);

    // 1,000 shares at 100 exceed the 10,000 position limit.
    let oversized = order("AAPL", Side::Bid, 1_000.0, None);
    assert!(engine.submit_order(oversized).await.is_err());
    // A market order without any known price cannot be valued.
    let unpriced = order("MSFT", Side::Bid, 1.0, None);
    assert!(engine.submit_order(unpriced).await.is_err());

    // A loss of 1,100 trips the breaker: only risk-reducing orders pass.
    risk.update(|r| r.update_position(position("AAPL", Side::Bid, 100.0, 100.0, 89.0)))?;
    assert!(engine
        .submit_order(order("AAPL", Side::Bid, 1.0, None))
        .await
        .is_err());
    let exit = engine
        .submit_order(order("AAPL", Side::Ask, 100.0, None))
        .await?;
    assert_eq!(exit.status, DRY_RUN_STATUS);
    Ok(())
}
