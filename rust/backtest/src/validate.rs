//! Does the whole pipeline stay silent when there is nothing to find?
//!
//! Real ETF sessions are shuffled in time after removing every ETF's average
//! excess return. Volatilities, fat tails and correlations between ETFs survive;
//! any predictability does not. A strategy "discovery" on such data is false by
//! construction, so each test must reject about as often as its nominal level.
//!
//! This checks the statistics, not causality: a small look-ahead barely moves the
//! rejection rates. `tests/causality.rs` and the types in `market.rs` do that.

use crate::evaluate::{approval_hurdle, gross_tests, judge};
use crate::market::Market;
use crate::protocol::Protocol;
use crate::stats::basic::{normal_cdf, normal_quantile};
use anyhow::{ensure, Result};
use rand::{Rng, SeedableRng};
use rand_chacha::ChaCha8Rng;
use rayon::prelude::*;
use serde::Serialize;

#[derive(Debug, Clone, Serialize)]
pub struct Calibration {
    pub simulations: usize,
    pub sessions: usize,
    pub level: f64,
    /// (strategy, share of simulations where its own test rejects).
    pub rejection: Vec<(String, f64)>,
    /// Range that contains every rate at once 99 percent of the time if the
    /// pipeline is correct (Bonferroni over the strategies and the family).
    pub expected: (f64, f64),
    /// Share of simulations with at least one Holm-adjusted rejection.
    pub family_error: f64,
    /// Share of simulations with at least one approved strategy, and the highest
    /// share that a correct rule would show.
    pub approval_error: f64,
    pub approval_limit: f64,
}

impl Calibration {
    pub fn passed(&self) -> bool {
        let (_, high) = self.expected;
        self.rejection.iter().all(|(_, rate)| *rate <= high)
            && self.family_error <= high
            && self.approval_error <= self.approval_limit
    }
}

pub fn calibrate(market: &Market, protocol: &Protocol, simulations: usize) -> Result<Calibration> {
    ensure!(simulations > 0, "at least one simulation");
    let last = market.sessions();
    let first = (0..market.assets())
        .map(|a| market.first_session(a))
        .max()
        .unwrap_or(0);
    ensure!(first + 1000 < last, "not enough common history");
    let drift: Vec<f64> = (0..market.assets())
        .map(|a| market.mean_excess(a, first..last))
        .collect();
    let sessions = last - first;
    let level = protocol.statistics.significance;
    // Per simulation: rejection by each test alone, by any after Holm, any approval.
    let outcomes: Vec<(Vec<bool>, bool, bool)> = (0..simulations as u64)
        .into_par_iter()
        .map(|i| {
            let mut rng = ChaCha8Rng::seed_from_u64(protocol.statistics.seed.wrapping_add(i));
            let rows: Vec<usize> = (0..sessions)
                .map(|_| rng.random_range(first..last))
                .collect();
            let shuffled = market.resample(&rows, |asset, r| r - drift[asset])?;
            let tests = gross_tests(&shuffled, protocol)?;
            let verdicts = judge(protocol, &tests, 0);
            Ok((
                tests.iter().map(|e| e.test.p_one_sided < level).collect(),
                verdicts.iter().any(|v| v.holm_p < level),
                verdicts.iter().any(|v| v.approved),
            ))
        })
        .collect::<Result<_>>()?;

    let n = simulations as f64;
    let rate = |hits: usize| hits as f64 / n;
    let comparisons = protocol.strategy.len() as f64 + 1.0;
    let sure = normal_quantile(1.0 - 0.005 / comparisons);
    let margin = |share: f64| sure * (share * (1.0 - share) / n).sqrt();
    // Bonferroni: each strategy clears the hurdle by luck with this probability.
    let trials = protocol.strategy.len();
    let approvals = trials as f64 * normal_cdf(-approval_hurdle(protocol, trials));
    Ok(Calibration {
        simulations,
        sessions,
        level,
        rejection: protocol
            .strategy
            .iter()
            .enumerate()
            .map(|(k, spec)| {
                let hits = outcomes.iter().filter(|(alone, _, _)| alone[k]).count();
                (spec.id.clone(), rate(hits))
            })
            .collect(),
        expected: ((level - margin(level)).max(0.0), level + margin(level)),
        family_error: rate(outcomes.iter().filter(|(_, any, _)| *any).count()),
        approval_error: rate(outcomes.iter().filter(|(_, _, any)| *any).count()),
        approval_limit: approvals + margin(approvals),
    })
}
