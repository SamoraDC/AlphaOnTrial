use chrono::{DateTime, Duration, Utc};
use common::types::{Bar, Price, Quantity, Symbol, Trade};
use std::collections::HashMap;

/// Time window for bar aggregation
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum TimeWindow {
    Seconds1,
    Seconds5,
    Seconds15,
    Seconds30,
    Minutes1,
    Minutes5,
    Minutes15,
    Minutes30,
    Hours1,
    Hours4,
    Days1,
}

impl TimeWindow {
    pub fn duration(&self) -> Duration {
        match self {
            TimeWindow::Seconds1 => Duration::seconds(1),
            TimeWindow::Seconds5 => Duration::seconds(5),
            TimeWindow::Seconds15 => Duration::seconds(15),
            TimeWindow::Seconds30 => Duration::seconds(30),
            TimeWindow::Minutes1 => Duration::minutes(1),
            TimeWindow::Minutes5 => Duration::minutes(5),
            TimeWindow::Minutes15 => Duration::minutes(15),
            TimeWindow::Minutes30 => Duration::minutes(30),
            TimeWindow::Hours1 => Duration::hours(1),
            TimeWindow::Hours4 => Duration::hours(4),
            TimeWindow::Days1 => Duration::days(1),
        }
    }

    pub fn floor_timestamp(&self, timestamp: DateTime<Utc>) -> DateTime<Utc> {
        let duration = self.duration();
        let seconds = duration.num_seconds();
        let ts_seconds = timestamp.timestamp();
        // Euclidean division also floors timestamps before 1970.
        let floored = ts_seconds.div_euclid(seconds) * seconds;
        DateTime::from_timestamp(floored, 0).unwrap_or(timestamp)
    }
}

/// Accumulator for building bars from trades
#[derive(Debug, Clone)]
struct BarAccumulator {
    symbol: Symbol,
    window: TimeWindow,
    window_start: DateTime<Utc>,
    open: Option<Price>,
    high: Price,
    low: Price,
    close: Price,
    volume: Quantity,
    trade_count: u64,
    /// Event times of the open and close: trades can arrive out of order.
    first_trade: DateTime<Utc>,
    last_trade: DateTime<Utc>,
}

impl BarAccumulator {
    fn new(symbol: Symbol, window: TimeWindow, timestamp: DateTime<Utc>) -> Self {
        let window_start = window.floor_timestamp(timestamp);

        Self {
            symbol,
            window,
            window_start,
            open: None,
            high: Price(0.0),
            low: Price(f64::MAX),
            close: Price(0.0),
            volume: Quantity(0.0),
            trade_count: 0,
            first_trade: timestamp,
            last_trade: timestamp,
        }
    }

    fn update(&mut self, trade: &Trade) {
        if self.open.is_none() || trade.timestamp < self.first_trade {
            self.open = Some(trade.price);
            self.first_trade = trade.timestamp;
        }
        if self.trade_count == 0 || trade.timestamp >= self.last_trade {
            self.close = trade.price;
            self.last_trade = trade.timestamp;
        }
        self.high = Price(self.high.0.max(trade.price.0));
        self.low = Price(self.low.0.min(trade.price.0));

        // Update volume
        self.volume = Quantity(self.volume.0 + trade.quantity.0);
        self.trade_count += 1;
    }

    fn to_bar(&self) -> Option<Bar> {
        self.open.map(|open| Bar {
            symbol: self.symbol.clone(),
            open,
            high: self.high,
            low: self.low,
            close: self.close,
            volume: self.volume,
            timestamp: self.window_start,
        })
    }

    fn is_in_window(&self, timestamp: DateTime<Utc>) -> bool {
        let window_end = self.window_start + self.window.duration();
        timestamp >= self.window_start && timestamp < window_end
    }
}

/// Tick-to-bar aggregator with support for multiple timeframes
pub struct BarAggregator {
    accumulators: HashMap<(String, TimeWindow), BarAccumulator>,
    windows: Vec<TimeWindow>,
    /// Start of the newest bar already emitted by `flush`, per key.
    flushed: HashMap<(String, TimeWindow), DateTime<Utc>>,
    late_trades: u64,
}

impl BarAggregator {
    pub fn new(windows: Vec<TimeWindow>) -> Self {
        Self {
            accumulators: HashMap::new(),
            windows,
            flushed: HashMap::new(),
            late_trades: 0,
        }
    }

    /// Process a trade and emit completed bars.
    ///
    /// A trade for a window that is already closed is dropped and counted:
    /// reopening it would publish a second, different bar for the same period.
    pub fn process_trade(&mut self, trade: &Trade) -> Vec<Bar> {
        let mut completed_bars = Vec::new();
        let (price, quantity) = (trade.price.0, trade.quantity.0);
        if !(price.is_finite() && price > 0.0 && quantity.is_finite() && quantity >= 0.0) {
            tracing::warn!("{}: ignored invalid trade {}", trade.symbol, trade.trade_id);
            return completed_bars;
        }

        for &window in &self.windows {
            let key = (trade.symbol.0.clone(), window);
            let start = window.floor_timestamp(trade.timestamp);
            let closed = self.flushed.get(&key).is_some_and(|last| start <= *last);
            let older = self
                .accumulators
                .get(&key)
                .is_some_and(|current| start < current.window_start);
            if closed || older {
                self.late_trades += 1;
                continue;
            }

            let accumulator = self.accumulators.entry(key).or_insert_with(|| {
                BarAccumulator::new(trade.symbol.clone(), window, trade.timestamp)
            });

            // A trade in a newer window completes the current bar.
            if !accumulator.is_in_window(trade.timestamp) {
                if let Some(bar) = accumulator.to_bar() {
                    completed_bars.push(bar);
                }
                *accumulator = BarAccumulator::new(trade.symbol.clone(), window, trade.timestamp);
            }

            accumulator.update(trade);
        }

        completed_bars
    }

    /// Trades dropped because their window had already closed (one count per
    /// time window).
    pub fn late_trades(&self) -> u64 {
        self.late_trades
    }

    /// Get current (incomplete) bar for a symbol and window
    pub fn get_current_bar(&self, symbol: &str, window: TimeWindow) -> Option<Bar> {
        let key = (symbol.to_string(), window);
        self.accumulators.get(&key).and_then(|acc| acc.to_bar())
    }

    /// Force completion of all current bars
    pub fn flush(&mut self) -> Vec<Bar> {
        let mut completed_bars = Vec::new();

        for (key, accumulator) in self.accumulators.drain() {
            if let Some(bar) = accumulator.to_bar() {
                completed_bars.push(bar);
                self.flushed.insert(key, accumulator.window_start);
            }
        }

        completed_bars
    }
}

impl Default for BarAggregator {
    fn default() -> Self {
        Self::new(vec![TimeWindow::Minutes1])
    }
}

/// VWAP (Volume Weighted Average Price) calculator
pub struct VwapCalculator {
    cumulative_pv: f64,
    cumulative_volume: f64,
}

impl VwapCalculator {
    pub fn new() -> Self {
        Self {
            cumulative_pv: 0.0,
            cumulative_volume: 0.0,
        }
    }

    pub fn update(&mut self, price: f64, volume: f64) {
        self.cumulative_pv += price * volume;
        self.cumulative_volume += volume;
    }

    pub fn vwap(&self) -> Option<f64> {
        if self.cumulative_volume > 0.0 {
            Some(self.cumulative_pv / self.cumulative_volume)
        } else {
            None
        }
    }
}

impl Default for VwapCalculator {
    fn default() -> Self {
        Self::new()
    }
}

/// Market microstructure features
#[derive(Debug, Clone)]
pub struct MicrostructureFeatures {
    pub spread: f64,
    pub spread_bps: f64,
    pub depth_imbalance: f64,
    pub bid_depth: f64,
    pub ask_depth: f64,
    pub mid_price: f64,
    pub vwap: Option<f64>,
}

impl MicrostructureFeatures {
    pub fn new(
        bid_price: f64,
        ask_price: f64,
        bid_depth: f64,
        ask_depth: f64,
        vwap: Option<f64>,
    ) -> Self {
        let mid_price = (bid_price + ask_price) / 2.0;
        let spread = ask_price - bid_price;
        let spread_bps = (spread / mid_price) * 10000.0;

        let total_depth = bid_depth + ask_depth;
        let depth_imbalance = if total_depth > 0.0 {
            (bid_depth - ask_depth) / total_depth
        } else {
            0.0
        };

        Self {
            spread,
            spread_bps,
            depth_imbalance,
            bid_depth,
            ask_depth,
            mid_price,
            vwap,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use common::types::Side;

    fn trade(second: i64, price: f64) -> Trade {
        Trade {
            symbol: Symbol("AAPL".to_string()),
            price: Price(price),
            quantity: Quantity(1.0),
            side: Side::Bid,
            timestamp: DateTime::from_timestamp(second, 0).unwrap_or_default(),
            trade_id: second.to_string(),
        }
    }

    fn minute_bars() -> BarAggregator {
        BarAggregator::new(vec![TimeWindow::Minutes1])
    }

    #[test]
    fn late_trade_does_not_close_the_current_bar() {
        let mut aggregator = minute_bars();
        aggregator.process_trade(&trade(120, 10.0));
        assert!(aggregator.process_trade(&trade(30, 99.0)).is_empty());
        assert_eq!(aggregator.late_trades(), 1);

        let bars = aggregator.process_trade(&trade(180, 11.0));
        assert_eq!(bars.len(), 1);
        assert_eq!(bars[0].timestamp.timestamp(), 120);
        assert_eq!((bars[0].high.0, bars[0].volume.0), (10.0, 1.0));
    }

    #[test]
    fn open_and_close_follow_event_time_not_arrival_order() {
        let mut aggregator = minute_bars();
        aggregator.process_trade(&trade(150, 10.0));
        aggregator.process_trade(&trade(130, 9.0));
        let bar = aggregator.get_current_bar("AAPL", TimeWindow::Minutes1);
        assert!(matches!(bar, Some(b) if (b.open.0, b.close.0) == (9.0, 10.0)));
    }

    #[test]
    fn flushed_window_is_not_emitted_twice() {
        let mut aggregator = minute_bars();
        aggregator.process_trade(&trade(120, 10.0));
        assert_eq!(aggregator.flush().len(), 1);
        aggregator.process_trade(&trade(125, 12.0));
        assert!(aggregator.flush().is_empty());
    }

    #[test]
    fn invalid_trades_are_ignored() {
        let mut aggregator = minute_bars();
        aggregator.process_trade(&trade(120, f64::NAN));
        aggregator.process_trade(&trade(121, -1.0));
        assert!(aggregator.flush().is_empty());
    }

    #[test]
    fn timestamps_before_1970_floor_downwards() {
        let stamp = trade(-30, 1.0).timestamp;
        let floored = TimeWindow::Minutes1.floor_timestamp(stamp);
        assert_eq!(floored.timestamp(), -60);
    }
}
