//! Python bindings. All state is kept per symbol; unavailable values are NaN.

use crate::features::{valid_ohlcv, warm_macd};
use crate::indicators::{calculate_momentum_simd, calculate_returns_simd, EMA, MACD, RSI, SMA};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyList;
use std::collections::HashMap;

#[pyclass]
#[derive(Clone)]
pub struct Bar {
    #[pyo3(get, set)]
    pub symbol: String,
    #[pyo3(get, set)]
    pub open: f64,
    #[pyo3(get, set)]
    pub high: f64,
    #[pyo3(get, set)]
    pub low: f64,
    #[pyo3(get, set)]
    pub close: f64,
    #[pyo3(get, set)]
    pub volume: f64,
    #[pyo3(get, set)]
    pub timestamp: i64,
}

#[pymethods]
impl Bar {
    #[new]
    pub fn new(
        symbol: String,
        open: f64,
        high: f64,
        low: f64,
        close: f64,
        volume: f64,
        timestamp: i64,
    ) -> Self {
        Self {
            symbol,
            open,
            high,
            low,
            close,
            volume,
            timestamp,
        }
    }
}

impl Bar {
    fn validate(&self, previous_timestamp: Option<i64>) -> PyResult<()> {
        if !valid_ohlcv(self.open, self.high, self.low, self.close, self.volume) {
            return Err(PyValueError::new_err(format!(
                "invalid bar for {} at {}",
                self.symbol, self.timestamp
            )));
        }
        if previous_timestamp.is_some_and(|t| self.timestamp <= t) {
            return Err(PyValueError::new_err(format!(
                "bars for {} must have strictly increasing timestamps (got {})",
                self.symbol, self.timestamp
            )));
        }
        Ok(())
    }
}

/// Indicator state of one symbol.
struct Stream {
    rsi: RSI,
    macd: MACD,
    ema_fast: EMA,
    ema_slow: EMA,
    sma: SMA,
    bars_seen: usize,
    last_timestamp: Option<i64>,
}

impl Stream {
    fn new() -> Self {
        Self {
            rsi: RSI::new(14),
            macd: MACD::new(12, 26, 9),
            ema_fast: EMA::new(12),
            ema_slow: EMA::new(26),
            sma: SMA::new(20),
            bars_seen: 0,
            last_timestamp: None,
        }
    }

    fn push(&mut self, bar: &Bar) -> Vec<f64> {
        let close = bar.close;
        self.bars_seen += 1;
        self.last_timestamp = Some(bar.timestamp);

        let mut features = vec![close, self.rsi.update(close).unwrap_or(f64::NAN)];
        features.extend(warm_macd(self.macd.update(close), self.bars_seen));

        let fast = self.ema_fast.update(close);
        let slow = self.ema_slow.update(close);
        let warm = |period, v| {
            if self.bars_seen >= period {
                v
            } else {
                f64::NAN
            }
        };
        features.extend([warm(12, fast), warm(26, slow), warm(26, fast - slow)]);

        let sma = self.sma.update(close).unwrap_or(f64::NAN);
        features.extend([sma, (close - sma) / sma * 100.0]); // Distance from SMA

        features.push(bar.volume);
        features.push((bar.high - bar.low) / close * 100.0); // Range %
        features
    }
}

#[pyclass]
pub struct FeatureComputer {
    streams: HashMap<String, Stream>,
}

#[pymethods]
impl FeatureComputer {
    #[new]
    pub fn new() -> Self {
        Self {
            streams: HashMap::new(),
        }
    }

    /// Compute features from a single completed bar (streaming mode).
    /// Invalid, replayed or out-of-order bars raise `ValueError`.
    pub fn compute_streaming(&mut self, bar: &Bar) -> PyResult<Vec<f64>> {
        let previous = self.streams.get(&bar.symbol).and_then(|s| s.last_timestamp);
        bar.validate(previous)?;
        let stream = self
            .streams
            .entry(bar.symbol.clone())
            .or_insert_with(Stream::new);
        Ok(stream.push(bar))
    }

    /// Compute features from a list of bars (batch mode). Rows follow the input
    /// order; each uses only earlier bars of the same symbol.
    pub fn compute_batch(&self, bars: &Bound<'_, PyList>) -> PyResult<Vec<Vec<f64>>> {
        let mut history: HashMap<String, Vec<(usize, Bar)>> = HashMap::new();
        for (index, item) in bars.iter().enumerate() {
            let bar: Bar = item.extract()?;
            let series = history.entry(bar.symbol.clone()).or_default();
            bar.validate(series.last().map(|(_, b)| b.timestamp))?;
            series.push((index, bar));
        }

        let mut rows = vec![Vec::new(); bars.len()];
        for series in history.values() {
            let closes: Vec<f64> = series.iter().map(|(_, b)| b.close).collect();
            // SIMD-accelerated calculations
            let returns = calculate_returns_simd(&closes);
            let momentum = calculate_momentum_simd(&closes, 10);

            for (i, (index, bar)) in series.iter().enumerate() {
                let lagged = |values: &[f64], lag: usize| {
                    i.checked_sub(lag)
                        .and_then(|j| values.get(j).copied())
                        .unwrap_or(f64::NAN)
                };
                rows[*index] = vec![
                    bar.close,
                    lagged(&returns, 1),
                    lagged(&momentum, 10),
                    bar.volume,
                    (bar.high - bar.low) / bar.close * 100.0,
                ];
            }
        }
        Ok(rows)
    }

    /// Compute market microstructure features
    pub fn compute_microstructure(
        &self,
        bid_price: f64,
        ask_price: f64,
        bid_depth: f64,
        ask_depth: f64,
    ) -> PyResult<Vec<f64>> {
        let depths_ok = [bid_depth, ask_depth]
            .iter()
            .all(|d| d.is_finite() && *d >= 0.0);
        let quote_ok = bid_price > 0.0 && ask_price >= bid_price && ask_price.is_finite();
        if !depths_ok || !quote_ok {
            return Err(PyValueError::new_err(format!(
                "invalid or crossed quote: {bid_price}/{ask_price} depth {bid_depth}/{ask_depth}"
            )));
        }
        let mid_price = (bid_price + ask_price) / 2.0;
        let spread = ask_price - bid_price;
        let spread_bps = (spread / mid_price) * 10000.0;

        let total_depth = bid_depth + ask_depth;
        let depth_imbalance = if total_depth > 0.0 {
            (bid_depth - ask_depth) / total_depth
        } else {
            0.0
        };

        Ok(vec![
            spread,
            spread_bps,
            depth_imbalance,
            bid_depth,
            ask_depth,
            mid_price,
        ])
    }
}

impl Default for FeatureComputer {
    fn default() -> Self {
        Self::new()
    }
}

/// Python module initialization
#[pymodule]
fn signal_bridge(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<FeatureComputer>()?;
    m.add_class::<Bar>()?;
    Ok(())
}
