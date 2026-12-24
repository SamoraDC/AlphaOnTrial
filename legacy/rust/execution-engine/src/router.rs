use crate::broker::{Broker, Limiter};
use crate::gate::{self, Mode, LIVE_OPT_IN_VAR};
use crate::retry::RetryPolicy;
use common::{
    config::ExecutionConfig,
    types::{Order, OrderType, Quantity, Side},
    DenyAll, PreTradeCheck, Result, TradingError,
};
use governor::{Quota, RateLimiter};
use reqwest::Client;
use serde::{Deserialize, Serialize};
use std::num::NonZeroU32;
use std::sync::Arc;
use std::time::Duration;

/// Status of a simulated order. It is never "filled": nothing was executed.
pub const DRY_RUN_STATUS: &str = "dry_run";
const DRY_RUN_ID_PREFIX: &str = "dry-run-";
const MAX_CLIENT_ORDER_ID_LEN: usize = 128;
const REQUEST_TIMEOUT: Duration = Duration::from_secs(10);

#[derive(Debug, Serialize, Deserialize)]
pub struct AlpacaOrderRequest {
    pub symbol: String,
    pub qty: f64,
    pub side: String,
    pub r#type: String,
    pub time_in_force: String,
    pub client_order_id: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub limit_price: Option<f64>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub stop_price: Option<f64>,
}

#[derive(Debug, Deserialize)]
pub struct AlpacaOrderResponse {
    pub id: String,
    pub status: String,
    pub symbol: String,
    pub qty: String,
    pub filled_qty: String,
    pub side: String,
}

pub struct OrderRouter {
    config: ExecutionConfig,
    mode: Mode,
    /// `None` in dry-run mode: there is nothing to talk to.
    broker: Option<Broker>,
    pre_trade: Option<Arc<dyn PreTradeCheck>>,
    retry_policy: RetryPolicy,
    rate_limiter: Arc<Limiter>,
}

impl OrderRouter {
    /// Build a router. With `paper_trading = true` it only simulates. Sending
    /// real orders also needs [`Self::with_pre_trade_check`].
    pub fn new(config: ExecutionConfig) -> Result<Self> {
        let opt_in = std::env::var(LIVE_OPT_IN_VAR).ok();
        Self::build(config, opt_in.as_deref(), REQUEST_TIMEOUT)
    }

    pub(crate) fn build(
        config: ExecutionConfig,
        opt_in: Option<&str>,
        timeout: Duration,
    ) -> Result<Self> {
        let endpoint = gate::resolve(&config.exchange_api_url, config.paper_trading, opt_in)?;
        config.validate_credentials()?;

        let quota = NonZeroU32::new(config.rate_limit_per_second)
            .map(Quota::per_second)
            .ok_or_else(|| {
                TradingError::Configuration(
                    "rate_limit_per_second must be greater than 0".to_string(),
                )
            })?;

        let broker = match endpoint.mode {
            Mode::DryRun => None,
            Mode::Live => {
                let mut builder = Client::builder()
                    .timeout(timeout)
                    .min_tls_version(reqwest::tls::Version::TLS_1_2)
                    // A redirect would carry the APCA-* headers to another host.
                    .redirect(reqwest::redirect::Policy::none())
                    .https_only(!endpoint.loopback);
                if endpoint.loopback {
                    builder = builder.no_proxy();
                }
                let client = builder
                    .build()
                    .map_err(|e| TradingError::Network(format!("HTTP client error: {e}")))?;
                let missing =
                    || TradingError::Configuration("API credentials not configured".to_string());
                Some(Broker {
                    client,
                    origin: endpoint.origin,
                    api_key: config.api_key.clone().ok_or_else(missing)?,
                    api_secret: config.api_secret.clone().ok_or_else(missing)?,
                })
            }
        };

        Ok(Self {
            retry_policy: RetryPolicy::new(config.retry_attempts, config.retry_delay_ms),
            rate_limiter: Arc::new(RateLimiter::direct(quota)),
            mode: endpoint.mode,
            broker,
            pre_trade: None,
            config,
        })
    }

    /// Every order routed from now on must pass `check`. Without one, live
    /// orders are all denied.
    pub fn with_pre_trade_check(mut self, check: Arc<dyn PreTradeCheck>) -> Self {
        self.pre_trade = Some(check);
        self
    }

    /// Route one logical order. Transient failures are retried under the same
    /// `client_order_id`, which is generated if the order has none.
    pub async fn route(
        &self,
        order: Order,
        current_market_price: Option<f64>,
    ) -> Result<AlpacaOrderResponse> {
        validate_order(&order)?;
        if let (Some(limit), Some(market)) = (order.price, current_market_price) {
            self.check_slippage(limit.0, market)?;
        }
        let request = build_request(&order)?;

        match (&self.pre_trade, self.mode) {
            (Some(check), _) => check.check(&order)?,
            (None, Mode::Live) => DenyAll.check(&order)?,
            (None, Mode::DryRun) => {}
        }

        match &self.broker {
            Some(broker) => {
                broker
                    .submit(&self.rate_limiter, &self.retry_policy, &request)
                    .await
            }
            None => {
                // Same pacing as live, so a dry run does not look faster.
                self.rate_limiter.until_ready().await;
                Ok(AlpacaOrderResponse {
                    id: format!("{DRY_RUN_ID_PREFIX}{}", uuid::Uuid::new_v4()),
                    status: DRY_RUN_STATUS.to_string(),
                    symbol: request.symbol,
                    qty: request.qty.to_string(),
                    filled_qty: "0".to_string(),
                    side: request.side,
                })
            }
        }
    }

    fn check_slippage(&self, limit: f64, market: f64) -> Result<()> {
        if !(market.is_finite() && market > 0.0) {
            return Err(TradingError::MarketData(format!(
                "Invalid market price for slippage calculation: {market} (must be positive)"
            )));
        }
        let slippage_bps = ((limit - market).abs() / market) * 10000.0;
        if slippage_bps > self.config.max_slippage_bps {
            return Err(TradingError::Risk(format!(
                "Slippage too high: {:.2} bps (limit={limit}, market={market}, max={})",
                slippage_bps, self.config.max_slippage_bps
            )));
        }
        Ok(())
    }

    /// Fragment large order into smaller pieces (TWAP-style).
    ///
    /// Stops at the first failing slice; the error says how many went through.
    pub async fn execute_twap(
        &self,
        order: Order,
        num_slices: usize,
        interval_ms: u64,
    ) -> Result<Vec<AlpacaOrderResponse>> {
        if num_slices == 0 {
            return Err(TradingError::OrderValidation(
                "TWAP needs at least one slice".to_string(),
            ));
        }
        let slice_qty = order.quantity.0 / num_slices as f64;
        let parent_id = logical_id(&order);
        let mut responses = Vec::new();

        for i in 0..num_slices {
            let mut slice = order.clone();
            slice.quantity = Quantity(slice_qty);
            slice.client_order_id = format!("{parent_id}_slice_{i}");

            let response = self.route(slice, None).await.map_err(|e| {
                TradingError::Execution(format!(
                    "TWAP '{parent_id}' stopped after {i} of {num_slices} slices: {e}"
                ))
            })?;
            responses.push(response);

            if i + 1 < num_slices {
                tokio::time::sleep(Duration::from_millis(interval_ms)).await;
            }
        }

        Ok(responses)
    }

    /// Get order status
    pub async fn get_order_status(&self, order_id: &str) -> Result<AlpacaOrderResponse> {
        validate_order_id(order_id)?;
        match &self.broker {
            Some(broker) => broker.status(&self.rate_limiter, order_id).await,
            None => Err(TradingError::Execution(format!(
                "dry-run mode: order '{order_id}' was never sent, so it has no broker status"
            ))),
        }
    }

    /// Cancel order. Anything but a success reply from the broker is an error.
    pub async fn cancel_order(&self, order_id: &str) -> Result<()> {
        validate_order_id(order_id)?;
        match &self.broker {
            Some(broker) => broker.cancel(&self.rate_limiter, order_id).await,
            None if order_id.starts_with(DRY_RUN_ID_PREFIX) => Ok(()),
            None => Err(TradingError::Execution(format!(
                "dry-run mode cannot cancel '{order_id}': nothing was contacted"
            ))),
        }
    }
}

/// The order id goes into a URL path: an empty or path-like value would turn a
/// single cancel into a request on another resource.
fn validate_order_id(order_id: &str) -> Result<()> {
    let ok = !order_id.is_empty()
        && order_id
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_');
    if ok {
        Ok(())
    } else {
        Err(TradingError::OrderValidation(format!(
            "invalid order id: {order_id:?}"
        )))
    }
}

fn validate_order(order: &Order) -> Result<()> {
    let positive = |v: f64| v.is_finite() && v > 0.0;
    let invalid = |what: &str| Err(TradingError::OrderValidation(what.to_string()));
    let price = order.price.map(|p| p.0);
    let stop = order.stop_price.map(|p| p.0);

    if order.symbol.0.trim().is_empty() {
        return invalid("symbol is empty");
    }
    if !positive(order.quantity.0) {
        return invalid("quantity must be a positive number");
    }
    if price.is_some_and(|p| !positive(p)) || stop.is_some_and(|p| !positive(p)) {
        return invalid("prices must be positive numbers");
    }
    if matches!(order.order_type, OrderType::Limit | OrderType::StopLimit) && price.is_none() {
        return invalid("limit orders need a limit price");
    }
    if matches!(
        order.order_type,
        OrderType::StopMarket | OrderType::StopLimit
    ) && stop.is_none()
    {
        return invalid("stop orders need a stop price");
    }
    if order.client_order_id.len() > MAX_CLIENT_ORDER_ID_LEN {
        return invalid("client_order_id is longer than 128 characters");
    }
    Ok(())
}

fn logical_id(order: &Order) -> String {
    if order.client_order_id.is_empty() {
        uuid::Uuid::new_v4().to_string()
    } else {
        order.client_order_id.clone()
    }
}

fn build_request(order: &Order) -> Result<AlpacaOrderRequest> {
    let side = match order.side {
        Side::Bid => "buy",
        Side::Ask => "sell",
    };
    let (order_type, has_limit, has_stop) = match order.order_type {
        OrderType::Market => ("market", false, false),
        OrderType::Limit => ("limit", true, false),
        OrderType::StopMarket => ("stop", false, true),
        OrderType::StopLimit => ("stop_limit", true, true),
    };

    Ok(AlpacaOrderRequest {
        symbol: order.symbol.0.clone(),
        qty: order.quantity.0,
        side: side.to_string(),
        r#type: order_type.to_string(),
        time_in_force: "gtc".to_string(),
        client_order_id: logical_id(order),
        limit_price: order.price.filter(|_| has_limit).map(|p| p.0),
        stop_price: order.stop_price.filter(|_| has_stop).map(|p| p.0),
    })
}

#[cfg(test)]
#[path = "router_tests.rs"]
mod tests;
