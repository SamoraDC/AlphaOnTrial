//! Feature code: causal, per symbol, and no silently corrupted numbers.

use chrono::{TimeZone, Utc};
use common::types::{Bar, OrderBook, Price, Quantity, Symbol};
use pyo3::prelude::*;
use pyo3::types::PyList;
use signal_bridge::bridge;
use signal_bridge::{calculate_returns_simd, FeatureEngine, EMA, SMA};

fn bar(symbol: &str, i: usize) -> Bar {
    let close = 100.0 + (i as f64 * 0.7).sin() * 5.0 + i as f64 * 0.1;
    Bar {
        symbol: Symbol(symbol.into()),
        open: Price(close),
        high: Price(close + 1.0),
        low: Price(close - 1.0),
        close: Price(close),
        volume: Quantity(1000.0 + i as f64),
        timestamp: Utc
            .timestamp_opt(1_700_000_000 + 60 * i as i64, 0)
            .single()
            .unwrap_or_default(),
    }
}

fn book() -> OrderBook {
    OrderBook {
        symbol: Symbol("A".into()),
        bids: vec![],
        asks: vec![],
        timestamp: Utc::now(),
        sequence: 0,
    }
}

fn same(a: &[f64], b: &[f64]) -> bool {
    a.len() == b.len()
        && a.iter()
            .zip(b)
            .all(|(x, y)| (x.is_nan() && y.is_nan()) || (x - y).abs() < 1e-9)
}

#[test]
fn history_in_one_call_matches_bar_by_bar() {
    let bars: Vec<Bar> = (0..60).map(|i| bar("A", i)).collect();
    let mut incremental = FeatureEngine::new();
    let mut last = Vec::new();
    for t in 0..bars.len() {
        last = incremental.compute_features(&bars[..=t], &book());
    }
    let batch = FeatureEngine::new().compute_features(&bars, &book());
    assert!(same(&last, &batch), "{last:?}\n{batch:?}");
}

#[test]
fn recomputing_the_same_bar_does_not_advance_indicators() {
    let bars: Vec<Bar> = (0..40).map(|i| bar("A", i)).collect();
    let mut engine = FeatureEngine::new();
    let first = engine.compute_features(&bars, &book());
    let second = engine.compute_features(&bars, &book());
    assert!(same(&first, &second), "{first:?}\n{second:?}");
    // An older bar cannot be computed from state that already saw its future.
    assert!(engine.compute_features(&bars[..20], &book()).is_empty());
}

#[test]
fn engine_state_is_per_symbol() {
    let mut alone = FeatureEngine::new();
    let mut mixed = FeatureEngine::new();
    for i in 0..30 {
        let expected = alone.compute_features(&[bar("A", i)], &book());
        mixed.compute_features(&[bar("B", i * 7)], &book());
        let actual = mixed.compute_features(&[bar("A", i)], &book());
        assert!(same(&actual, &expected), "bar {i}");
    }
}

#[test]
fn a_bad_value_does_not_poison_moving_averages() {
    let mut sma = SMA::new(2);
    let mut ema = EMA::new(3);
    sma.update(1.0);
    ema.update(1.0);
    sma.update(f64::NAN);
    ema.update(f64::NAN);
    assert_eq!(sma.update(3.0), Some(2.0));
    assert_eq!(ema.update(3.0), 2.0);
    assert_eq!(SMA::new(0).update(1.0), None);
}

#[test]
fn rolling_sum_does_not_drift() {
    let mut sma = SMA::new(2);
    let mut last = None;
    for value in [1e17, 1.0, 1.0, 1.0, 1.0] {
        last = sma.update(value);
    }
    assert_eq!(last, Some(1.0));
}

#[test]
fn log_returns_match_std_and_reject_bad_prices() {
    let prices: Vec<f64> = (0..23).map(|i| bar("A", i).close.0).collect();
    for (r, w) in calculate_returns_simd(&prices)
        .iter()
        .zip(prices.windows(2))
    {
        assert!((r - (w[1] / w[0]).ln()).abs() < 1e-14);
    }
    let bad = calculate_returns_simd(&[1.0, 0.0, 1.0, -1.0, 1.0]);
    assert!(bad.iter().all(|r| !r.is_finite()), "{bad:?}");
}

fn py_bar(symbol: &str, close: f64, timestamp: i64) -> bridge::Bar {
    bridge::Bar {
        symbol: symbol.into(),
        open: close,
        high: close,
        low: close,
        close,
        volume: 1.0,
        timestamp,
    }
}

fn batch(bars: Vec<bridge::Bar>) -> Option<Vec<Vec<f64>>> {
    Python::with_gil(|py| {
        let items: Vec<PyObject> = bars.into_iter().map(|b| b.into_py(py)).collect();
        let list = PyList::new_bound(py, items);
        bridge::FeatureComputer::new().compute_batch(&list).ok()
    })
}

#[test]
fn batch_returns_never_cross_symbols() {
    let rows = batch(vec![
        py_bar("A", 100.0, 1),
        py_bar("B", 500.0, 1),
        py_bar("A", 110.0, 2),
    ])
    .unwrap_or_default();
    assert_eq!(rows.len(), 3);
    assert!(rows[0][1].is_nan() && rows[1][1].is_nan(), "{rows:?}");
    assert!((rows[2][1] - 1.1_f64.ln()).abs() < 1e-12, "{rows:?}");
}

#[test]
fn batch_rejects_out_of_order_bars() {
    assert!(batch(vec![py_bar("A", 100.0, 2), py_bar("A", 101.0, 1)]).is_none());
}

#[test]
fn microstructure_rejects_crossed_or_invalid_quotes() {
    let computer = bridge::FeatureComputer::new();
    assert!(computer
        .compute_microstructure(101.0, 100.0, 1.0, 1.0)
        .is_err());
    assert!(computer.compute_microstructure(0.0, 0.0, 1.0, 1.0).is_err());
    assert!(computer
        .compute_microstructure(f64::NAN, 1.0, 1.0, 1.0)
        .is_err());
    assert!(computer
        .compute_microstructure(100.0, 101.0, 1.0, 1.0)
        .is_ok());
}

#[test]
fn batch_rows_do_not_depend_on_later_bars() {
    let bars: Vec<_> = (0..30)
        .map(|i| py_bar("A", bar("A", i).close.0, i as i64))
        .collect();
    let full = batch(bars.clone()).unwrap_or_default();
    for t in 1..=bars.len() {
        let prefix = batch(bars[..t].to_vec()).unwrap_or_default();
        assert_eq!(prefix.len(), t);
        assert!(same(&prefix[t - 1], &full[t - 1]), "bar {t}");
    }
}
