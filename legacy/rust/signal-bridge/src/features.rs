//! Streaming feature vectors.
//!
//! The vector for bar `t` depends only on that symbol's bars up to `t` (plus
//! the supplied order book). Bars must be completed bars. Values that are not
//! yet available are NaN, never placeholders.

use crate::indicators::{BollingerBands, EMA, MACD, RSI, SMA};
use common::types::{Bar, OrderBook};
use std::collections::{HashMap, VecDeque};

/// Number of values in a feature vector.
pub const FEATURE_COUNT: usize = 30;
const MOMENTUM_PERIOD: usize = 10;
const MACD_SLOW: usize = 26;
const MACD_SIGNAL: usize = 9;

/// A bar is usable if prices are finite and positive, `high >= low` and the
/// volume is finite and non-negative.
pub(crate) fn valid_ohlcv(open: f64, high: f64, low: f64, close: f64, volume: f64) -> bool {
    [open, high, low, close]
        .iter()
        .all(|p| p.is_finite() && *p > 0.0)
        && high >= low
        && volume.is_finite()
        && volume >= 0.0
}

fn valid_bar(bar: &Bar) -> bool {
    valid_ohlcv(bar.open.0, bar.high.0, bar.low.0, bar.close.0, bar.volume.0)
}

/// MACD line, signal and histogram, NaN while the slow averages warm up.
pub(crate) fn warm_macd(values: (f64, f64, f64), bars_seen: usize) -> [f64; 3] {
    let (line, signal, histogram) = values;
    let line_ready = bars_seen >= MACD_SLOW;
    let signal_ready = bars_seen >= MACD_SLOW + MACD_SIGNAL - 1;
    let mask = |ready: bool, v: f64| if ready { v } else { f64::NAN };
    [
        mask(line_ready, line),
        mask(signal_ready, signal),
        mask(signal_ready, histogram),
    ]
}

struct SymbolState {
    rsi_14: RSI,
    macd: MACD,
    ema_9: EMA,
    ema_21: EMA,
    sma_50: SMA,
    sma_200: SMA,
    bb: BollingerBands,
    bars_seen: usize,
    /// Last `MOMENTUM_PERIOD + 1` closes.
    closes: VecDeque<f64>,
    previous_volume: f64,
    last_bar: Option<Bar>,
    /// Bar-derived features of `last_bar`.
    cached: Vec<f64>,
}

impl SymbolState {
    fn new() -> Self {
        Self {
            rsi_14: RSI::new(14),
            macd: MACD::new(12, MACD_SLOW, MACD_SIGNAL),
            ema_9: EMA::new(9),
            ema_21: EMA::new(21),
            sma_50: SMA::new(50),
            sma_200: SMA::new(200),
            bb: BollingerBands::new(20),
            bars_seen: 0,
            closes: VecDeque::with_capacity(MOMENTUM_PERIOD + 2),
            previous_volume: f64::NAN,
            last_bar: None,
            cached: Vec::new(),
        }
    }

    /// Advance all indicators by one new bar.
    fn push(&mut self, bar: &Bar) {
        let close = bar.close.0;
        self.bars_seen += 1;
        let mut f = vec![close, bar.open.0, bar.high.0, bar.low.0];

        f.push(self.rsi_14.update(close).unwrap_or(f64::NAN));
        f.extend(warm_macd(self.macd.update(close), self.bars_seen));

        let ema9 = self.ema_9.update(close);
        let ema21 = self.ema_21.update(close);
        let warm = |period, v| {
            if self.bars_seen >= period {
                v
            } else {
                f64::NAN
            }
        };
        f.extend([warm(9, ema9), warm(21, ema21), warm(21, ema9 - ema21)]);

        let sma50 = self.sma_50.update(close).unwrap_or(f64::NAN);
        f.extend([sma50, (close - sma50) / sma50 * 100.0]);
        f.push(self.sma_200.update(close).unwrap_or(f64::NAN));

        match self.bb.update(close) {
            Some((lower, middle, upper)) => {
                // %B indicator
                let pct_b = if upper - lower > 0.0 {
                    (close - lower) / (upper - lower)
                } else {
                    0.5
                };
                f.extend([lower, middle, upper, pct_b]);
            }
            None => f.extend([f64::NAN; 4]),
        }

        f.push(bar.volume.0);
        f.push(if self.previous_volume > 0.0 {
            (bar.volume.0 - self.previous_volume) / self.previous_volume
        } else {
            f64::NAN
        });
        self.previous_volume = bar.volume.0;

        let previous_close = self.closes.back().copied().unwrap_or(f64::NAN);
        self.closes.push_back(close);
        if self.closes.len() > MOMENTUM_PERIOD + 1 {
            self.closes.pop_front();
        }
        let momentum = match self.closes.front() {
            Some(&old) if self.closes.len() > MOMENTUM_PERIOD => (close - old) / old * 100.0,
            _ => f64::NAN,
        };
        f.extend([(close / previous_close).ln(), momentum]);

        self.cached = f;
        self.last_bar = Some(bar.clone());
    }
}

fn book_features(symbol: &str, book: &OrderBook) -> [f64; 8] {
    let unavailable = [f64::NAN; 8];
    let (Some(bid), Some(ask)) = (book.bids.first(), book.asks.first()) else {
        return unavailable;
    };
    let (best_bid, best_ask) = (bid.price.0, ask.price.0);
    let usable = book.symbol.0 == symbol && best_bid > 0.0 && best_ask >= best_bid;
    if !usable || !best_ask.is_finite() {
        return unavailable;
    }
    let mid = (best_bid + best_ask) / 2.0;
    let spread = best_ask - best_bid;

    // Order book depth (top 5 levels)
    let bid_depth: f64 = book.bids.iter().take(5).map(|l| l.quantity.0).sum();
    let ask_depth: f64 = book.asks.iter().take(5).map(|l| l.quantity.0).sum();
    let total = bid_depth + ask_depth;
    let imbalance = if total > 0.0 {
        (bid_depth - ask_depth) / total
    } else {
        0.0
    };

    [
        best_bid,
        best_ask,
        mid,
        spread,
        spread / mid * 10_000.0,
        bid_depth,
        ask_depth,
        imbalance,
    ]
}

pub struct FeatureEngine {
    symbols: HashMap<String, SymbolState>,
}

impl FeatureEngine {
    pub fn new() -> Self {
        Self {
            symbols: HashMap::new(),
        }
    }

    /// Features for the last bar of `bars`.
    ///
    /// Earlier bars of the same symbol that have not been seen yet are consumed
    /// first. Returns an empty vector if the last bar is invalid, older than
    /// one already consumed, or a changed version of the latest one.
    pub fn compute_features(&mut self, bars: &[Bar], orderbook: &OrderBook) -> Vec<f64> {
        let Some(current) = bars.last().filter(|b| valid_bar(b)) else {
            return Vec::new();
        };
        let symbol = current.symbol.0.as_str();
        let state = self
            .symbols
            .entry(symbol.to_string())
            .or_insert_with(SymbolState::new);

        if let Some(last) = &state.last_bar {
            let revised = current.timestamp == last.timestamp
                && (current.close != last.close || current.volume != last.volume);
            if current.timestamp < last.timestamp || revised {
                return Vec::new();
            }
        }

        for bar in bars {
            let consumed = state
                .last_bar
                .as_ref()
                .is_some_and(|last| bar.timestamp <= last.timestamp);
            if !consumed
                && bar.symbol.0 == symbol
                && bar.timestamp <= current.timestamp
                && valid_bar(bar)
            {
                state.push(bar);
            }
        }

        let cached = &state.cached;
        let split = cached.len().saturating_sub(2);
        let mut features = Vec::with_capacity(FEATURE_COUNT);
        features.extend_from_slice(&cached[..split]);
        features.extend(book_features(symbol, orderbook));
        features.extend_from_slice(&cached[split..]);
        features
    }
}

impl Default for FeatureEngine {
    fn default() -> Self {
        Self::new()
    }
}
