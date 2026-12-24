//! Market Data Feed Component
//!
//! Handles WebSocket connections to exchanges, order book reconstruction,
//! and tick-to-bar aggregation. Publishes market data via ZMQ.

pub mod aggregation;
pub mod orderbook;
pub mod publisher;
pub mod websocket;

pub use aggregation::{BarAggregator, TimeWindow};
pub use orderbook::OrderBookManager;
pub use publisher::MarketDataPublisher;
pub use websocket::WebSocketClient;

use common::{Result, TradingError};
use tracing::info;

/// Main market data service
///
/// Its parts are built but not yet wired together: see [`MarketDataService::run`].
#[allow(dead_code)]
pub struct MarketDataService {
    ws_client: WebSocketClient,
    orderbook_manager: OrderBookManager,
    bar_aggregator: BarAggregator,
    publisher: MarketDataPublisher,
}

impl MarketDataService {
    pub async fn new(config: common::config::MarketDataConfig) -> Result<Self> {
        info!(
            "Initializing Market Data Service for exchange: {}",
            config.exchange
        );

        // Load API credentials from environment
        let api_key = std::env::var("ALPACA_API_KEY").map_err(|_| {
            TradingError::Configuration("ALPACA_API_KEY environment variable not set".to_string())
        })?;

        let api_secret = std::env::var("ALPACA_SECRET_KEY").map_err(|_| {
            TradingError::Configuration(
                "ALPACA_SECRET_KEY environment variable not set".to_string(),
            )
        })?;

        // Create WebSocket client with proper parameters
        let ws_client = WebSocketClient::new(api_key, api_secret, config.symbols.clone())?;

        let orderbook_manager = OrderBookManager::new();

        // Create BarAggregator with default time windows
        let time_windows = vec![
            TimeWindow::Minutes1,
            TimeWindow::Minutes5,
            TimeWindow::Minutes15,
        ];
        let bar_aggregator = BarAggregator::new(time_windows);

        let publisher = MarketDataPublisher::new(&config.zmq_publish_address)?;

        Ok(Self {
            ws_client,
            orderbook_manager,
            bar_aggregator,
            publisher,
        })
    }

    /// The event loop (receive, update books, aggregate, publish) is not
    /// implemented: this always fails instead of idling as if it were running.
    pub async fn run(&mut self) -> Result<()> {
        Err(TradingError::MarketData(
            "not implemented: the market data event loop does not exist yet".to_string(),
        ))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn run_reports_not_implemented() {
        let mut service = MarketDataService {
            ws_client: match WebSocketClient::new("k".into(), "s".into(), vec![]) {
                Ok(client) => client,
                Err(e) => panic!("{e}"),
            },
            orderbook_manager: OrderBookManager::new(),
            bar_aggregator: BarAggregator::new(vec![]),
            publisher: match MarketDataPublisher::new("tcp://127.0.0.1:1") {
                Ok(publisher) => publisher,
                Err(e) => panic!("{e}"),
            },
        };
        let result = tokio::time::timeout(std::time::Duration::from_secs(1), service.run()).await;
        assert!(matches!(result, Ok(Err(TradingError::MarketData(_)))));
    }
}
