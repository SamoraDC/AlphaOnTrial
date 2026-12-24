//! Pre-trade limits, daily loss and the service wiring.

mod support;

use common::types::{OrderType, Price, Side::Ask, Side::Bid};
use risk_manager::{LimitChecker, RiskManagerService};
use support::{config, order, position};

fn checker_with_long() -> LimitChecker {
    let mut checker = LimitChecker::new(config());
    let _ = checker.update_position(position("AAPL", Bid, 100.0, 100.0, 100.0));
    checker
}

#[test]
fn market_order_without_reference_price_is_rejected() {
    let checker = LimitChecker::new(config());
    assert!(checker.check(&order("AAPL", Bid, 1e9, None)).is_err());
}

#[test]
fn market_order_is_sized_with_the_known_mark() {
    let checker = checker_with_long();
    assert!(checker.check(&order("AAPL", Bid, 1e6, None)).is_err());
}

#[test]
fn malformed_orders_are_rejected() {
    let checker = LimitChecker::new(config());
    for (qty, price) in [
        (10.0, f64::NAN),
        (10.0, f64::INFINITY),
        (10.0, 0.0),
        (10.0, -1.0),
        (f64::NAN, 100.0),
        (f64::INFINITY, 100.0),
        (0.0, 100.0),
        (-500.0, 100.0),
    ] {
        let result = checker.check(&order("AAPL", Bid, qty, Some(price)));
        assert!(result.is_err(), "accepted qty={qty} price={price}");
    }
    let mut limit_without_price = order("AAPL", Bid, 1.0, None);
    limit_without_price.order_type = OrderType::Limit;
    assert!(checker_with_long().check(&limit_without_price).is_err());
}

#[test]
fn non_finite_limits_reject_everything() {
    let mut bad = config();
    bad.max_position_size = f64::NAN;
    let checker = LimitChecker::new(bad);
    assert!(checker.check(&order("AAPL", Bid, 1.0, Some(1.0))).is_err());
}

#[test]
fn low_limit_price_cannot_shrink_a_sell_below_market_value() {
    let checker = checker_with_long();
    // Marketable sell that flips to a 900-share short near the 100 mark.
    assert!(checker
        .check(&order("AAPL", Ask, 1000.0, Some(1.0)))
        .is_err());
}

#[test]
fn risk_reducing_order_is_allowed_at_the_limits() {
    let checker = checker_with_long();
    assert!(checker
        .check(&order("AAPL", Ask, 100.0, Some(100.0)))
        .is_ok());
    assert!(checker
        .check(&order("AAPL", Bid, 1.0, Some(100.0)))
        .is_err());
}

#[test]
fn max_open_positions_only_blocks_new_symbols() {
    let mut checker = LimitChecker::new(config());
    for i in 0..5 {
        let _ = checker.update_position(position(&format!("S{i}"), Bid, 10.0, 100.0, 100.0));
    }
    assert!(checker.check(&order("NEW", Bid, 1.0, Some(100.0))).is_err());
    assert!(checker.check(&order("S0", Bid, 1.0, Some(100.0))).is_ok());
    assert!(checker.check(&order("S0", Ask, 10.0, Some(100.0))).is_ok());
}

#[test]
fn repeated_updates_do_not_accumulate_realized_pnl() {
    let mut checker = LimitChecker::new(config());
    let mut snapshot = position("AAPL", Bid, 10.0, 100.0, 100.0);
    snapshot.realized_pnl = -10.0;
    for _ in 0..3 {
        let _ = checker.update_position(snapshot.clone());
    }
    assert!((checker.get_daily_pnl() + 10.0).abs() < 1e-9);
}

#[test]
fn daily_loss_includes_unrealized_since_start_of_day() {
    let mut checker = LimitChecker::new(config());
    let _ = checker.update_position(position("AAPL", Bid, 50.0, 100.0, 70.0));
    assert!((checker.get_daily_pnl() + 1500.0).abs() < 1e-9);
    assert!(checker
        .check(&order("MSFT", Bid, 1.0, Some(100.0)))
        .is_err());

    checker.reset_daily_pnl();
    assert_eq!(checker.get_daily_pnl(), 0.0);
    let _ = checker.update_position(position("AAPL", Bid, 50.0, 100.0, 72.0));
    assert!((checker.get_daily_pnl() - 100.0).abs() < 1e-9);
}

#[test]
fn invalid_snapshot_blocks_trading_until_repaired() {
    let mut checker = checker_with_long();
    let _ = checker.update_position(position("AAPL", Bid, 100.0, 100.0, f64::NAN));
    assert!(checker
        .check(&order("MSFT", Bid, 1.0, Some(100.0)))
        .is_err());
    let _ = checker.update_position(position("AAPL", Bid, 100.0, 100.0, 100.0));
    assert!(checker.check(&order("MSFT", Bid, 1.0, Some(1.0))).is_ok());
}

fn service() -> Option<RiskManagerService> {
    RiskManagerService::new(config()).ok()
}

#[test]
fn service_feeds_the_limit_checker() {
    let Some(mut svc) = service() else {
        panic!("service")
    };
    svc.update_position(position("AAPL", Bid, 100.0, 100.0, 100.0));
    assert_eq!(svc.limit_checker().get_positions().len(), 1);
    assert!(svc
        .check_order(&order("AAPL", Bid, 1.0, Some(100.0)))
        .is_err());
}

#[test]
fn circuit_breaker_trips_on_loss_and_latches() {
    let Some(mut svc) = service() else {
        panic!("service")
    };
    svc.update_position(position("AAPL", Bid, 50.0, 100.0, 70.0));
    // Price fully recovers: the daily loss is gone but the breaker stays latched.
    svc.update_position(position("AAPL", Bid, 50.0, 100.0, 100.0));
    assert!(svc
        .check_order(&order("MSFT", Bid, 1.0, Some(100.0)))
        .is_err());
    // Exits stay possible while tripped.
    assert!(svc
        .check_order(&order("AAPL", Ask, 50.0, Some(100.0)))
        .is_ok());
}

#[test]
fn disabled_circuit_breaker_does_not_trip() {
    let mut cfg = config();
    cfg.enable_circuit_breaker = false;
    let Ok(mut svc) = RiskManagerService::new(cfg) else {
        panic!("service")
    };
    svc.update_position(position("AAPL", Bid, 50.0, 100.0, 70.0));
    svc.update_position(position("AAPL", Bid, 50.0, 100.0, 100.0));
    assert!(svc
        .check_order(&order("MSFT", Bid, 1.0, Some(Price(100.0).0)))
        .is_ok());
}

#[test]
fn repeated_closing_snapshots_count_once_and_reopening_starts_from_zero() {
    let mut checker = LimitChecker::new(config());
    let mut tracker = risk_manager::PnLTracker::new();
    let mut closed = position("AAPL", Bid, 0.0, 100.0, 100.0);
    closed.realized_pnl = -10.0;
    let mut reopened = position("AAPL", Bid, 1.0, 100.0, 100.0);
    reopened.realized_pnl = 0.0;
    for snapshot in [&closed, &closed, &reopened] {
        let _ = checker.update_position(snapshot.clone());
        tracker.update(snapshot);
    }
    assert!((checker.get_daily_pnl() + 10.0).abs() < 1e-9);
    assert!((tracker.get_realized_pnl() + 10.0).abs() < 1e-9);
}
