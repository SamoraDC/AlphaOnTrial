//! Indicator and bridge correctness. Reference numbers come from an
//! independent Python implementation of the textbook formulas.

use signal_bridge::bridge::{Bar, FeatureComputer};
use signal_bridge::{atr, bollinger_bands, rsi};

const CLOSES: [f64; 20] = [
    44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61,
    46.28, 46.28, 46.00, 46.03, 46.41, 46.22, 45.64,
];

fn assert_close(actual: &[f64], expected: &[f64]) {
    assert_eq!(actual.len(), expected.len(), "{actual:?}");
    for (a, e) in actual.iter().zip(expected) {
        assert!((a - e).abs() < 1e-8, "{a} != {e} in {actual:?}");
    }
}

#[test]
fn rsi_matches_wilder_reference() {
    assert_close(
        &rsi(&CLOSES, 14),
        &[
            70.4641350211,
            66.2496185536,
            66.4809418347,
            69.3468531629,
            66.2947126589,
            57.9150206701,
        ],
    );
}

#[test]
fn rsi_of_flat_series_is_neutral() {
    assert_close(&rsi(&[5.0; 5], 3), &[50.0, 50.0]);
}

#[test]
fn atr_matches_wilder_reference() {
    let highs: Vec<f64> = (0..20)
        .map(|i| CLOSES[i] + 0.3 + 0.05 * (i % 3) as f64)
        .collect();
    let lows: Vec<f64> = (0..20)
        .map(|i| CLOSES[i] - 0.2 - 0.07 * (i % 4) as f64)
        .collect();
    assert_close(
        &atr(&highs, &lows, &CLOSES, 5),
        &[
            0.856,
            0.8128,
            0.80224,
            0.805792,
            0.7586336,
            0.74490688,
            0.757925504,
            0.7303404032,
            0.7882723226,
            0.778617858,
            0.7648942864,
            0.7219154292,
            0.7335323433,
            0.7148258747,
            0.7698606997,
        ],
    );
}

#[test]
fn atr_with_mismatched_inputs_does_not_panic() {
    assert!(atr(&[1.0], &[1.0], &CLOSES, 5).is_empty());
}

#[test]
fn bollinger_honours_std_dev() {
    let (lower, middle, upper) = bollinger_bands(&CLOSES[..5], 5, 3.0);
    assert_close(&lower, &[43.30674470839009]);
    assert_close(&middle, &[44.104]);
    assert_close(&upper, &[44.90125529160991]);
}

fn bar(symbol: &str, close: f64, timestamp: i64) -> Bar {
    Bar {
        symbol: symbol.into(),
        open: close,
        high: close + 1.0,
        low: close - 1.0,
        close,
        volume: 1000.0,
        timestamp,
    }
}

fn same(a: &[f64], b: &[f64]) -> bool {
    a.len() == b.len()
        && a.iter()
            .zip(b)
            .all(|(x, y)| x.to_bits() == y.to_bits() || (x - y).abs() < 1e-9)
}

#[test]
fn streaming_state_is_per_symbol() {
    let mut alone = FeatureComputer::new();
    let mut mixed = FeatureComputer::new();
    for i in 0..40 {
        let a = bar("A", CLOSES[i % 20], i as i64);
        let expected = alone.compute_streaming(&a).ok();
        let _ = mixed.compute_streaming(&bar("B", 1000.0 + i as f64, i as i64));
        let actual = mixed.compute_streaming(&a).ok();
        assert!(
            matches!((&actual, &expected), (Some(x), Some(y)) if same(x, y)),
            "bar {i}: {actual:?} != {expected:?}"
        );
    }
}

#[test]
fn streaming_rejects_replayed_and_invalid_bars() {
    let mut computer = FeatureComputer::new();
    assert!(computer.compute_streaming(&bar("A", 10.0, 5)).is_ok());
    assert!(computer.compute_streaming(&bar("A", 10.0, 5)).is_err());
    assert!(computer.compute_streaming(&bar("A", 10.0, 4)).is_err());
    assert!(computer.compute_streaming(&bar("A", f64::NAN, 6)).is_err());
    assert!(computer.compute_streaming(&bar("A", 10.0, 6)).is_ok());
}

#[test]
fn warm_up_values_are_nan_not_fabricated() {
    let mut computer = FeatureComputer::new();
    let first = computer
        .compute_streaming(&bar("A", 10.0, 1))
        .unwrap_or_default();
    // RSI, MACD x3, EMA x3, SMA, SMA distance.
    assert!(
        (1..10).all(|i| first.get(i).is_some_and(|v| v.is_nan())),
        "{first:?}"
    );
}
