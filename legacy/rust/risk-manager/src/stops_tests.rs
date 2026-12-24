use super::*;
use chrono::Utc;

fn create_test_position(symbol: &str, side: Side, entry: f64, current: f64, qty: f64) -> Position {
    let entry_price = Price(entry);
    let current_price = Price(current);
    let quantity = common::types::Quantity(qty);

    let unrealized_pnl = match side {
        Side::Bid => (current - entry) * qty,
        Side::Ask => (entry - current) * qty,
    };

    Position {
        symbol: Symbol(symbol.to_string()),
        side,
        quantity,
        entry_price,
        current_price,
        unrealized_pnl,
        realized_pnl: 0.0,
        opened_at: Utc::now(),
        updated_at: Utc::now(),
    }
}

fn create_test_config() -> RiskConfig {
    RiskConfig {
        max_position_size: 10000.0,
        max_notional_exposure: 50000.0,
        max_open_positions: 5,
        stop_loss_percent: 5.0,
        trailing_stop_percent: 3.0,
        enable_circuit_breaker: true,
        max_loss_threshold: 1000.0,
    }
}

#[test]
fn test_static_stop_long_position() {
    let mut manager = StopManager::new(create_test_config());
    let position = create_test_position("BTCUSDT", Side::Bid, 50000.0, 50000.0, 1.0);

    let config = StopLossConfig::static_stop(5.0).unwrap();
    manager.set_stop(&position, config).unwrap();

    // Price hasn't hit stop
    let mut pos_updated = position.clone();
    pos_updated.current_price = Price(48000.0); // -4% loss
    assert!(manager.check(&pos_updated).is_none());

    // Price hits stop (5% loss)
    pos_updated.current_price = Price(47500.0);
    let trigger = manager.check(&pos_updated);
    assert!(trigger.is_some());

    let trigger = trigger.unwrap();
    assert_eq!(trigger.stop_type, StopLossType::Static);
    assert_eq!(trigger.close_side(), Side::Ask);
}

#[test]
fn test_static_stop_short_position() {
    let mut manager = StopManager::new(create_test_config());
    let position = create_test_position("ETHUSDT", Side::Ask, 3000.0, 3000.0, 10.0);

    let config = StopLossConfig::static_stop(5.0).unwrap();
    manager.set_stop(&position, config).unwrap();

    // Price hasn't hit stop
    let mut pos_updated = position.clone();
    pos_updated.current_price = Price(3100.0); // -3.3% loss
    assert!(manager.check(&pos_updated).is_none());

    // Price hits stop (5% loss)
    pos_updated.current_price = Price(3150.0);
    let trigger = manager.check(&pos_updated);
    assert!(trigger.is_some());

    let trigger = trigger.unwrap();
    assert_eq!(trigger.stop_type, StopLossType::Static);
    assert_eq!(trigger.close_side(), Side::Bid);
}

#[test]
fn test_trailing_stop_follows_price_up() {
    let mut manager = StopManager::new(create_test_config());
    let position = create_test_position("BTCUSDT", Side::Bid, 50000.0, 50000.0, 1.0);

    let config = StopLossConfig::trailing_stop(3.0).unwrap();
    manager.set_stop(&position, config).unwrap();

    // Price moves up - stop should trail
    let mut pos_updated = position.clone();
    pos_updated.current_price = Price(52000.0);
    assert!(manager.check(&pos_updated).is_none());

    // Get updated state
    let state = manager.get_stop(&position.symbol).unwrap();
    assert!(state.trigger_price.0 > 50000.0 * 0.97); // Stop trailed up

    // Price drops but not below new stop
    pos_updated.current_price = Price(51000.0);
    assert!(manager.check(&pos_updated).is_none());

    // Price drops below trailing stop
    pos_updated.current_price = Price(50000.0);
    let trigger = manager.check(&pos_updated);
    assert!(trigger.is_some());
}

#[test]
fn test_absolute_stop() {
    let mut manager = StopManager::new(create_test_config());
    let position = create_test_position("BTCUSDT", Side::Bid, 50000.0, 50000.0, 1.0);

    let config = StopLossConfig::absolute_stop(Price(48000.0)).unwrap();
    manager.set_stop(&position, config).unwrap();

    // Price above absolute stop
    let mut pos_updated = position.clone();
    pos_updated.current_price = Price(49000.0);
    assert!(manager.check(&pos_updated).is_none());

    // Price at absolute stop
    pos_updated.current_price = Price(48000.0);
    let trigger = manager.check(&pos_updated);
    assert!(trigger.is_some());
}

#[test]
fn test_max_loss_value() {
    let mut manager = StopManager::new(create_test_config());
    let position = create_test_position("BTCUSDT", Side::Bid, 50000.0, 50000.0, 1.0);

    let config = StopLossConfig::static_stop(10.0)
        .unwrap()
        .with_max_loss(2000.0)
        .unwrap();
    manager.set_stop(&position, config).unwrap();

    // Loss below max
    let mut pos_updated = position.clone();
    pos_updated.current_price = Price(49000.0);
    pos_updated.unrealized_pnl = -1000.0;
    assert!(manager.check(&pos_updated).is_none());

    // Loss exceeds max value (even if price stop not hit)
    pos_updated.current_price = Price(47000.0);
    pos_updated.unrealized_pnl = -3000.0;
    let trigger = manager.check(&pos_updated);
    assert!(trigger.is_some());
}

#[test]
fn test_auto_configure_from_config() {
    let config = create_test_config();
    let mut manager = StopManager::new(config);

    // Position without explicit stop should use config default
    let position = create_test_position("BTCUSDT", Side::Bid, 50000.0, 50000.0, 1.0);

    // First check auto-configures (doesn't trigger because price at entry)
    let result = manager.check(&position);
    assert!(result.is_none());
    assert!(manager.has_stop(&position.symbol));

    // Second check should trigger (5% from config)
    let mut pos_updated = position.clone();
    pos_updated.current_price = Price(47400.0); // Just below 5% stop (47500 is the trigger)
    let trigger = manager.check(&pos_updated);
    assert!(trigger.is_some());
}

#[test]
fn test_remove_stop() {
    let mut manager = StopManager::new(create_test_config());
    let position = create_test_position("BTCUSDT", Side::Bid, 50000.0, 50000.0, 1.0);

    let config = StopLossConfig::static_stop(5.0).unwrap();
    manager.set_stop(&position, config).unwrap();

    assert!(manager.has_stop(&position.symbol));
    manager.remove_stop(&position.symbol);
    assert!(!manager.has_stop(&position.symbol));
}

#[test]
fn test_invalid_configurations() {
    assert!(StopLossConfig::static_stop(0.0).is_err());
    assert!(StopLossConfig::static_stop(150.0).is_err());
    assert!(StopLossConfig::trailing_stop(-5.0).is_err());
    assert!(StopLossConfig::absolute_stop(Price(-100.0)).is_err());

    let config = StopLossConfig::static_stop(5.0).unwrap();
    assert!(config.with_max_loss(-100.0).is_err());
}
