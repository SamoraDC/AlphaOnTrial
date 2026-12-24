//! Stop-loss lifecycle.

mod support;

use common::types::{Position, Price, Side::Ask, Side::Bid};
use risk_manager::{StopLossConfig, StopLossType, StopManager};
use support::{config, position};

fn at(price: f64) -> Position {
    position("X", Bid, 10.0, 100.0, price)
}

#[test]
fn stop_fires_once_per_position() {
    let mut m = StopManager::new(config());
    assert!(m.check(&at(100.0)).is_none());
    assert!(m.check(&at(90.0)).is_some());
    assert!(m.check(&at(89.0)).is_none(), "fired twice");
    assert!(m.check(&at(80.0)).is_none(), "fired again");
}

#[test]
fn stop_rearms_after_flat_or_added_exposure() {
    let mut m = StopManager::new(config());
    assert!(m.check(&at(90.0)).is_some());
    assert!(m.check(&position("X", Bid, 0.0, 100.0, 90.0)).is_none());
    assert!(m.check(&at(90.0)).is_some(), "new position after flat");
    let bigger = position("X", Bid, 20.0, 100.0, 89.0);
    assert!(m.check(&bigger).is_some(), "added exposure is unprotected");
}

#[test]
fn stale_long_stop_does_not_fire_on_new_short() {
    let mut m = StopManager::new(config());
    assert!(m.check(&at(100.0)).is_none());
    let short = position("X", Ask, 10.0, 80.0, 80.0);
    assert!(m.check(&short).is_none(), "long stop applied to a short");
}

#[test]
fn configured_trailing_percent_is_applied() {
    let mut m = StopManager::new(config()); // 5% stop, 3% trailing
    assert!(m.check(&at(100.0)).is_none());
    assert!(m.check(&at(120.0)).is_none());
    let trigger = m.check(&at(116.0)); // below 120 * 0.97 = 116.4
    assert_eq!(trigger.map(|t| t.stop_type), Some(StopLossType::Trailing));
}

#[test]
fn static_stop_follows_the_average_entry() {
    let mut cfg = config();
    cfg.trailing_stop_percent = 0.0;
    let mut m = StopManager::new(cfg);
    assert!(m.check(&at(100.0)).is_none());
    // Added at 140: average entry 120, stop moves to 114.
    assert!(m.check(&position("X", Bid, 20.0, 120.0, 113.0)).is_some());
}

#[test]
fn bad_prices_neither_fire_nor_poison_the_stop() {
    let mut m = StopManager::new(config());
    assert!(m.check(&at(100.0)).is_none());
    for bad in [0.0, -1.0, f64::NAN, f64::INFINITY] {
        assert!(m.check(&at(bad)).is_none(), "fired on {bad}");
    }
    assert!(m.check(&at(100.0)).is_none(), "extreme was poisoned");
    assert!(StopLossConfig::static_stop(f64::NAN).is_err());
    assert!(StopLossConfig::absolute_stop(Price(f64::NAN)).is_err());
}

#[test]
fn out_of_range_config_percent_does_not_panic() {
    let mut cfg = config();
    cfg.stop_loss_percent = 150.0;
    let mut m = StopManager::new(cfg);
    let _ = m.check(&at(100.0));
}

#[test]
fn entry_stop_tightens_with_the_average_entry_while_trailing() {
    let mut m = StopManager::new(config());
    assert!(m.check(&at(100.0)).is_none());
    // Added higher: entry 130, so the 5% stop is 123.5, above the trailing one.
    assert!(m.check(&position("X", Bid, 40.0, 130.0, 123.0)).is_some());
}

#[test]
fn adding_after_a_partial_exit_rearms_and_keeps_the_custom_stop() {
    let mut m = StopManager::new(config());
    let custom = StopLossConfig::absolute_stop(Price(95.0));
    assert!(custom.is_ok_and(|c| m.set_stop(&at(100.0), c).is_ok()));
    assert!(m.check(&at(95.0)).is_some());
    let partly_closed = position("X", Bid, 4.0, 100.0, 94.0);
    assert!(m.check(&partly_closed).is_none());
    let added = position("X", Bid, 8.0, 100.0, 94.0);
    let trigger = m.check(&added);
    assert_eq!(trigger.map(|t| t.stop_type), Some(StopLossType::Absolute));
}
