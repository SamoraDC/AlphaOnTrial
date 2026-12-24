//! Average-cost accounting for long and short positions.

mod support;

use common::types::{Price, Side, Side::Ask, Side::Bid};
use risk_manager::PnLTracker;
use support::trade;

fn run(fills: &[(Side, f64, f64)]) -> PnLTracker {
    let mut tracker = PnLTracker::new();
    for &(side, qty, price) in fills {
        let _ = tracker.update_with_trade("X", &trade("X", side, qty, price));
    }
    tracker
}

/// (signed quantity, average entry price), zeros when flat.
fn state(tracker: &PnLTracker) -> (f64, f64) {
    tracker.get_position("X").map_or((0.0, 0.0), |p| {
        let sign = if p.side == Bid { 1.0 } else { -1.0 };
        (sign * p.quantity.0, p.avg_entry_price.0)
    })
}

fn assert_book(tracker: &PnLTracker, qty: f64, avg: f64, realized: f64) {
    assert_eq!(state(tracker), (qty, avg));
    assert!(
        (tracker.get_realized_pnl() - realized).abs() < 1e-9,
        "realized {} != {realized}",
        tracker.get_realized_pnl()
    );
}

#[test]
fn short_sell_then_cover_is_flat_with_profit() {
    assert_book(
        &run(&[(Ask, 10.0, 100.0), (Bid, 10.0, 90.0)]),
        0.0,
        0.0,
        100.0,
    );
}

#[test]
fn short_open_add_partial_close() {
    let t = run(&[(Ask, 10.0, 100.0)]);
    assert_book(&t, -10.0, 100.0, 0.0);
    assert!((t.calculate_unrealized_pnl("X", Price(90.0)) - 100.0).abs() < 1e-9);
    assert_book(
        &run(&[(Ask, 10.0, 100.0), (Ask, 10.0, 110.0)]),
        -20.0,
        105.0,
        0.0,
    );
    assert_book(
        &run(&[(Ask, 10.0, 100.0), (Ask, 10.0, 110.0), (Bid, 5.0, 95.0)]),
        -15.0,
        105.0,
        50.0,
    );
}

#[test]
fn short_flips_to_long() {
    assert_book(
        &run(&[(Ask, 10.0, 100.0), (Bid, 25.0, 90.0)]),
        15.0,
        90.0,
        100.0,
    );
}

#[test]
fn long_open_add_partial_full_and_flip() {
    assert_book(
        &run(&[(Bid, 10.0, 100.0), (Bid, 10.0, 110.0)]),
        20.0,
        105.0,
        0.0,
    );
    assert_book(
        &run(&[(Bid, 10.0, 100.0), (Ask, 4.0, 110.0)]),
        6.0,
        100.0,
        40.0,
    );
    assert_book(
        &run(&[(Bid, 10.0, 100.0), (Ask, 10.0, 90.0)]),
        0.0,
        0.0,
        -100.0,
    );
    assert_book(
        &run(&[(Bid, 10.0, 100.0), (Ask, 15.0, 110.0)]),
        -5.0,
        110.0,
        100.0,
    );
}

#[test]
fn fractional_fills_close_to_exactly_flat() {
    let t = run(&[(Bid, 0.1, 100.0), (Bid, 0.2, 100.0), (Ask, 0.3, 100.0)]);
    assert!(t.get_position("X").is_none(), "dust left: {:?}", state(&t));
}

#[test]
fn invalid_fills_do_not_change_the_book() {
    for (qty, price) in [
        (f64::NAN, 100.0),
        (-5.0, 100.0),
        (0.0, 100.0),
        (1.0, f64::NAN),
        (1.0, f64::INFINITY),
        (1.0, 0.0),
    ] {
        let t = run(&[(Bid, 10.0, 100.0), (Ask, qty, price)]);
        assert_book(&t, 10.0, 100.0, 0.0);
    }
}

#[test]
fn snapshot_updates_count_realized_pnl_once() {
    let mut t = PnLTracker::new();
    let mut snapshot = support::position("X", Bid, 10.0, 100.0, 100.0);
    snapshot.realized_pnl = -10.0;
    for _ in 0..3 {
        t.update(&snapshot);
    }
    assert!((t.get_realized_pnl() + 10.0).abs() < 1e-9);
}

#[test]
fn position_open_time_is_stable() {
    let t = run(&[(Bid, 1.0, 100.0)]);
    let opened = t.to_position("X", Price(101.0)).map(|p| p.opened_at);
    assert_eq!(opened, Some(support::t0()));
}
