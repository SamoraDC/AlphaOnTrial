//! Daily portfolio simulation.
//!
//! For every session, in this order:
//! 1. interest and borrow fees accrue on the balances of the previous close;
//! 2. holdings move to the open, then orders decided at an EARLIER close fill;
//! 3. holdings move to the close and equity is recorded;
//! 4. the strategy sees the session's close and may place orders for later.
//!
//! Because step 4 comes last and fills happen only in step 2, a decision can
//! never earn a return that its own inputs already contain.
//!
//! Orders are sized in shares at the decision close, so their value drifts with
//! the overnight move, as it does for a real market-on-open order.

use crate::market::Market;
use crate::strategies::Strategy;
use anyhow::{bail, ensure, Result};

/// Trading and financing assumptions.
#[derive(Debug, Clone)]
pub struct Costs {
    /// Cost of trading one dollar of each asset, as a fraction.
    pub one_way: Vec<f64>,
    /// Annual fee on the value of each short position.
    pub borrow: Vec<f64>,
    /// Free cash earns the T-bill rate minus this annual spread, floored at zero.
    pub cash_spread: f64,
    /// Borrowed cash pays the T-bill rate plus this annual spread.
    pub margin_spread: f64,
    /// Whether the proceeds of short sales earn interest.
    pub short_proceeds_earn_interest: bool,
}

impl Costs {
    /// No trading cost, and all cash earns the T-bill rate: the convention of
    /// academic papers.
    pub fn none(assets: usize) -> Self {
        Self {
            one_way: vec![0.0; assets],
            borrow: vec![0.0; assets],
            cash_spread: 0.0,
            margin_spread: 0.0,
            short_proceeds_earn_interest: true,
        }
    }

    /// Every rate multiplied, for sensitivity analysis.
    pub fn scaled(&self, factor: f64) -> Self {
        let scale = |rates: &[f64]| rates.iter().map(|r| r * factor).collect();
        Self {
            one_way: scale(&self.one_way),
            borrow: scale(&self.borrow),
            cash_spread: self.cash_spread * factor,
            margin_spread: self.margin_spread * factor,
            short_proceeds_earn_interest: self.short_proceeds_earn_interest,
        }
    }

    /// The same costs with no borrow fee below `rate` a year.
    pub fn with_minimum_borrow(&self, rate: f64) -> Self {
        Self {
            borrow: self.borrow.iter().map(|r| r.max(rate)).collect(),
            ..self.clone()
        }
    }

    /// Interest minus borrow fees earned over one period.
    fn carry(&self, holdings: &[f64], cash: f64, bill: f64, days: f64) -> f64 {
        let years = days / 365.0;
        let mut proceeds = 0.0;
        let mut fees = 0.0;
        for (value, rate) in holdings.iter().zip(&self.borrow) {
            if *value < 0.0 {
                proceeds -= value;
                fees -= value * rate * years;
            }
        }
        let free = if self.short_proceeds_earn_interest {
            cash
        } else {
            cash - proceeds
        };
        let rate = if free >= 0.0 {
            // The floor applies to what the broker pays, not to negative T-bill rates.
            (bill - self.cash_spread * years).max(bill.min(0.0))
        } else {
            bill + self.margin_spread * years
        };
        free * rate - fees
    }
}

/// Result of one simulation. Vectors have one entry per session.
#[derive(Debug, Clone)]
pub struct Run {
    /// Session of the first fill; nothing was invested before.
    pub start: usize,
    pub returns: Vec<f64>,
    /// Traded value divided by equity.
    pub turnover: Vec<f64>,
    /// Trading costs divided by the previous equity.
    pub trading_cost: Vec<f64>,
    /// Sum of absolute holdings divided by equity at the close.
    pub gross: Vec<f64>,
    /// Sum of holdings divided by equity at the close.
    pub net: Vec<f64>,
    /// (session, target weights) of every decision.
    pub decisions: Vec<(usize, Vec<f64>)>,
}

/// Run a strategy over the whole market.
pub fn simulate(market: &Market, strategy: &dyn Strategy, costs: &Costs) -> Result<Run> {
    let assets = market.assets();
    ensure!(
        costs.one_way.len() == assets && costs.borrow.len() == assets,
        "one cost per asset is required"
    );
    let sessions = market.sessions();
    let mut holdings = vec![0.0; assets];
    let mut cash = 1.0;
    let mut equity = 1.0;
    // Value of the ordered position, marked to market until it can be filled.
    let mut orders: Vec<Option<f64>> = vec![None; assets];
    let mut run = Run {
        start: sessions,
        returns: vec![0.0; sessions],
        turnover: vec![0.0; sessions],
        trading_cost: vec![0.0; sessions],
        gross: vec![0.0; sessions],
        net: vec![0.0; sessions],
        decisions: Vec::new(),
    };

    for session in 0..sessions {
        if session > 0 {
            cash += costs.carry(&holdings, cash, market.bill(session), market.days(session));
        }

        let (mut traded, mut paid) = (0.0, 0.0);
        for asset in 0..assets {
            let gap = 1.0 + market.overnight(asset, session);
            if holdings[asset] != 0.0 {
                holdings[asset] *= gap;
            }
            let Some(value) = orders[asset].as_mut() else {
                continue;
            };
            *value *= gap;
            if !market.traded(asset, session) {
                continue;
            }
            let trade = *value - holdings[asset];
            holdings[asset] = *value;
            orders[asset] = None;
            cash -= trade;
            traded += trade.abs();
            paid += trade.abs() * costs.one_way[asset];
        }
        cash -= paid;
        if traded > 0.0 && run.start == sessions {
            run.start = session;
        }

        for asset in 0..assets {
            let move_ = 1.0 + market.intraday(asset, session);
            if holdings[asset] != 0.0 {
                holdings[asset] *= move_;
            }
            if let Some(value) = orders[asset].as_mut() {
                *value *= move_;
            }
        }

        let previous = equity;
        equity = cash + holdings.iter().sum::<f64>();
        if !(equity.is_finite() && equity > 0.0) {
            bail!("the account is ruined on {}", market.dates()[session]);
        }
        run.returns[session] = equity / previous - 1.0;
        run.turnover[session] = traded / previous;
        run.trading_cost[session] = paid / previous;
        run.gross[session] = holdings.iter().map(|h| h.abs()).sum::<f64>() / equity;
        run.net[session] = holdings.iter().sum::<f64>() / equity;

        if let Some(weights) = strategy.decide(&market.view(session)) {
            ensure!(
                weights.len() == assets && weights.iter().all(|w| w.is_finite()),
                "invalid weights on {}",
                market.dates()[session]
            );
            for asset in 0..assets {
                // Assets that are neither held nor wanted need no order.
                let idle = weights[asset] == 0.0 && holdings[asset] == 0.0;
                orders[asset] = (!idle).then_some(weights[asset] * equity);
            }
            run.decisions.push((session, weights));
        }
    }
    Ok(run)
}
