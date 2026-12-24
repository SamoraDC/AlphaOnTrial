//! Shared builders for the risk-manager integration tests.
#![allow(dead_code)]

use chrono::{DateTime, TimeZone, Utc};
use common::config::RiskConfig;
use common::types::{
    Order, OrderStatus, OrderType, Position, Price, Quantity, Side, Symbol, Trade,
};

pub fn config() -> RiskConfig {
    RiskConfig {
        max_position_size: 10_000.0,
        max_notional_exposure: 50_000.0,
        max_open_positions: 5,
        stop_loss_percent: 5.0,
        trailing_stop_percent: 3.0,
        enable_circuit_breaker: true,
        max_loss_threshold: 1_000.0,
    }
}

pub fn t0() -> DateTime<Utc> {
    Utc.with_ymd_and_hms(2024, 1, 2, 14, 30, 0)
        .single()
        .unwrap_or_default()
}

pub fn order(symbol: &str, side: Side, qty: f64, price: Option<f64>) -> Order {
    Order {
        order_id: "o".into(),
        client_order_id: "c".into(),
        symbol: Symbol(symbol.into()),
        side,
        order_type: if price.is_some() {
            OrderType::Limit
        } else {
            OrderType::Market
        },
        quantity: Quantity(qty),
        price: price.map(Price),
        stop_price: None,
        status: OrderStatus::Pending,
        filled_quantity: Quantity(0.0),
        average_price: None,
        created_at: t0(),
        updated_at: t0(),
    }
}

pub fn position(symbol: &str, side: Side, qty: f64, entry: f64, current: f64) -> Position {
    let sign = if side == Side::Bid { 1.0 } else { -1.0 };
    Position {
        symbol: Symbol(symbol.into()),
        side,
        quantity: Quantity(qty),
        entry_price: Price(entry),
        current_price: Price(current),
        unrealized_pnl: (current - entry) * qty * sign,
        realized_pnl: 0.0,
        opened_at: t0(),
        updated_at: t0(),
    }
}

pub fn trade(symbol: &str, side: Side, qty: f64, price: f64) -> Trade {
    Trade {
        symbol: Symbol(symbol.into()),
        price: Price(price),
        quantity: Quantity(qty),
        side,
        timestamp: t0(),
        trade_id: "t".into(),
    }
}
