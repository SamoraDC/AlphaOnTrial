//! Pre-trade risk gate shared by every component that can send an order.

use crate::errors::{Result, TradingError};
use crate::types::Order;

/// Decides whether an order may be sent.
///
/// The default implementation denies, so an implementor has to opt in to
/// approving orders.
pub trait PreTradeCheck: Send + Sync {
    /// `Ok(())` approves the order; any error blocks it.
    fn check(&self, order: &Order) -> Result<()> {
        Err(TradingError::RiskCheck(format!(
            "no pre-trade risk check configured: order '{}' for {} denied",
            order.client_order_id, order.symbol
        )))
    }
}

/// Check that denies every order. Use it wherever no real risk check exists.
#[derive(Debug, Clone, Copy, Default)]
pub struct DenyAll;

impl PreTradeCheck for DenyAll {}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::types::{OrderStatus, OrderType, Quantity, Side, Symbol};

    fn order() -> Order {
        Order {
            order_id: "o".into(),
            client_order_id: "c".into(),
            symbol: Symbol("AAPL".into()),
            side: Side::Bid,
            order_type: OrderType::Market,
            quantity: Quantity(1.0),
            price: None,
            stop_price: None,
            status: OrderStatus::Pending,
            filled_quantity: Quantity(0.0),
            average_price: None,
            created_at: chrono::Utc::now(),
            updated_at: chrono::Utc::now(),
        }
    }

    #[test]
    fn default_and_deny_all_reject() {
        struct Unimplemented;
        impl PreTradeCheck for Unimplemented {}
        assert!(Unimplemented.check(&order()).is_err());
        assert!(DenyAll.check(&order()).is_err());
    }
}
