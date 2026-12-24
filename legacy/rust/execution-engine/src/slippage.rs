use common::{types::Order, Result, TradingError};

/// Observed market inputs for one symbol. Nothing here has a default: a value
/// that was not measured must stay `None`, and estimation then fails.
#[derive(Debug, Clone, Copy, Default)]
pub struct MarketConditions {
    /// Average daily volume, in the same units as the order quantity.
    pub average_daily_volume: Option<f64>,
    /// Daily return volatility as a fraction (0.02 = 2%).
    pub daily_volatility: Option<f64>,
    /// Quoted bid-ask spread in basis points.
    pub spread_bps: Option<f64>,
}

/// Pre-trade cost estimate: half the spread plus square-root market impact,
/// `Y * daily_volatility * sqrt(quantity / average_daily_volume)`.
pub struct SlippageEstimator {
    /// `Y` in the impact law. Of order 1; calibrate it on your own fills.
    impact_coefficient: f64,
}

impl SlippageEstimator {
    pub fn new() -> Self {
        Self {
            impact_coefficient: 1.0,
        }
    }

    pub fn with_impact_coefficient(impact_coefficient: f64) -> Self {
        Self { impact_coefficient }
    }

    /// Estimated cost in basis points (5.0 = 0.05%).
    ///
    /// Every order type is costed as if it crossed the market at once, which
    /// ignores the price protection and the non-fill risk of limit and stop
    /// orders.
    pub fn estimate(&self, order: &Order, market: &MarketConditions) -> Result<f64> {
        let adv = required("average_daily_volume", market.average_daily_volume, false)?;
        let volatility = required("daily_volatility", market.daily_volatility, true)?;
        let spread_bps = required("spread_bps", market.spread_bps, true)?;
        let quantity = required("order quantity", Some(order.quantity.0), false)?;
        let coefficient = required("impact coefficient", Some(self.impact_coefficient), true)?;

        let impact_bps = coefficient * volatility * (quantity / adv).sqrt() * 10_000.0;
        let cost = spread_bps / 2.0 + impact_bps;
        Ok(cost)
    }
}

impl Default for SlippageEstimator {
    fn default() -> Self {
        Self::new()
    }
}

fn required(name: &str, value: Option<f64>, zero_allowed: bool) -> Result<f64> {
    let value = value.ok_or_else(|| TradingError::MarketData(format!("missing {name}")))?;
    if value.is_finite() && (value > 0.0 || (zero_allowed && value == 0.0)) {
        Ok(value)
    } else {
        Err(TradingError::MarketData(format!("invalid {name}: {value}")))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use chrono::Utc;
    use common::types::{OrderStatus, OrderType, Quantity, Side, Symbol};

    fn order(quantity: f64) -> Order {
        Order {
            order_id: "test".to_string(),
            client_order_id: "client".to_string(),
            symbol: Symbol("AAPL".to_string()),
            side: Side::Bid,
            order_type: OrderType::Market,
            quantity: Quantity(quantity),
            price: None,
            stop_price: None,
            status: OrderStatus::Pending,
            filled_quantity: Quantity(0.0),
            average_price: None,
            created_at: Utc::now(),
            updated_at: Utc::now(),
        }
    }

    const MARKET: MarketConditions = MarketConditions {
        average_daily_volume: Some(1_000_000.0),
        daily_volatility: Some(0.02),
        spread_bps: Some(4.0),
    };

    #[test]
    fn square_root_law_matches_hand_calculation() {
        // 1% of ADV: 0.02 * sqrt(0.01) = 20 bps, plus 2 bps half spread.
        let cost = SlippageEstimator::new().estimate(&order(10_000.0), &MARKET);
        assert!(matches!(cost, Ok(c) if (c - 22.0).abs() < 1e-9));
    }

    #[test]
    fn missing_or_invalid_inputs_are_errors() {
        let estimator = SlippageEstimator::new();
        for market in [
            MarketConditions {
                average_daily_volume: None,
                ..MARKET
            },
            MarketConditions {
                daily_volatility: None,
                ..MARKET
            },
            MarketConditions {
                spread_bps: None,
                ..MARKET
            },
            MarketConditions {
                average_daily_volume: Some(0.0),
                ..MARKET
            },
            MarketConditions {
                daily_volatility: Some(f64::NAN),
                ..MARKET
            },
        ] {
            assert!(estimator.estimate(&order(100.0), &market).is_err());
        }
        assert!(estimator.estimate(&order(-1.0), &MARKET).is_err());
    }
}
