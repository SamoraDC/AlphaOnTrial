//! What happens if the published parameters are nudged, and how much of the best
//! variant's performance is luck. Diagnostic only: it never changes a decision.

use crate::engine::simulate;
use crate::evaluate::YEAR;
use crate::market::Market;
use crate::monthly::month_number;
use crate::papers::parse_month;
use crate::protocol::{Kind, Protocol, StrategySpec};
use crate::stats::overfitting::{overfitting_probability, Overfitting};
use crate::stats::sharpe::sharpe;
use anyhow::Result;
use rayon::prelude::*;
use serde::Serialize;

#[derive(Debug, Clone, Serialize)]
pub struct Neighbourhood {
    pub id: String,
    /// (variant, net annual Sharpe ratio on the common out-of-sample period).
    pub variants: Vec<(String, f64)>,
    pub published: f64,
    pub overfitting: Option<Overfitting>,
}

/// Parameter values around the published ones, the published one included.
fn variants(kind: &Kind) -> Vec<(String, Kind)> {
    let mut out = Vec::new();
    match kind {
        Kind::TimeSeriesMomentum { .. } => {
            for months in [3, 6, 9, 12] {
                let mut variant = kind.clone();
                if let Kind::TimeSeriesMomentum {
                    lookback_months, ..
                } = &mut variant
                {
                    *lookback_months = months;
                }
                out.push((format!("lookback {months}m"), variant));
            }
        }
        Kind::CrossSectional {
            formation_months, ..
        } => {
            let choices: &[usize] = if *formation_months > 12 {
                &[12, 24, 36, 48]
            } else {
                &[3, 6, 9, 12]
            };
            for &months in choices {
                let mut variant = kind.clone();
                if let Kind::CrossSectional {
                    formation_months,
                    holding_months,
                    ..
                } = &mut variant
                {
                    (*formation_months, *holding_months) = (months, months);
                }
                out.push((format!("{months}m/{months}m"), variant));
            }
        }
        Kind::MovingAverage { .. } => {
            for length in [6, 8, 10, 12] {
                let mut variant = kind.clone();
                if let Kind::MovingAverage { months, .. } = &mut variant {
                    *months = length;
                }
                out.push((format!("{length}-month average"), variant));
            }
        }
        Kind::VolatilityManaged { .. } => {
            for cap in [1.0, 1.25, 1.5, 2.0] {
                let mut variant = kind.clone();
                if let Kind::VolatilityManaged { max_exposure, .. } = &mut variant {
                    *max_exposure = cap;
                }
                out.push((format!("cap {cap}"), variant));
            }
        }
        Kind::TurnOfMonth { .. } => {
            for days in [1, 2, 3, 4] {
                let mut variant = kind.clone();
                if let Kind::TurnOfMonth { days_after, .. } = &mut variant {
                    *days_after = days;
                }
                out.push((format!("{days} sessions after"), variant));
            }
        }
        Kind::FixedWeights { .. } | Kind::Average { .. } => {}
    }
    out
}

pub fn neighbourhoods(market: &Market, protocol: &Protocol) -> Result<Vec<Neighbourhood>> {
    let costs = protocol.retail_costs(market)?;
    let mut results = Vec::new();
    for spec in &protocol.strategy {
        let choices = variants(&spec.kind);
        if choices.is_empty() {
            continue;
        }
        let runs = choices
            .par_iter()
            .map(|(_, kind)| {
                let mut trial = protocol.clone();
                trial.strategy = vec![StrategySpec {
                    kind: kind.clone(),
                    ..spec.clone()
                }];
                simulate(market, trial.build(market, &spec.id)?.as_ref(), &costs)
            })
            .collect::<Result<Vec<_>>>()?;
        let boundary = parse_month(&spec.out_of_sample_from)?;
        let start = runs.iter().map(|r| r.start).max().unwrap_or(0);
        let start = (start..market.sessions())
            .find(|&s| month_number(market.dates()[s]) >= boundary)
            .unwrap_or(market.sessions());
        let series: Vec<Vec<f64>> = runs
            .iter()
            .map(|run| {
                (start..market.sessions())
                    .map(|s| run.returns[s] - market.bill(s))
                    .collect()
            })
            .collect();
        let annual: Vec<f64> = series.iter().map(|x| sharpe(x) * YEAR.sqrt()).collect();
        let original = format!("{:?}", spec.kind);
        let published = choices
            .iter()
            .position(|(_, kind)| format!("{kind:?}") == original)
            .map_or(f64::NAN, |k| annual[k]);
        results.push(Neighbourhood {
            id: spec.id.clone(),
            variants: choices.iter().map(|(n, _)| n.clone()).zip(annual).collect(),
            published,
            overfitting: overfitting_probability(&series, 16),
        });
    }
    Ok(results)
}
