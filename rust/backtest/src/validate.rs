//! Does the whole pipeline stay silent when there is nothing to find?
//!
//! Real ETF sessions are shuffled in time after removing every ETF's average
//! excess return. Volatilities, fat tails and correlations between ETFs survive;
//! any predictability does not. A strategy "discovery" on such data is false by
//! construction, so each test must reject about as often as its nominal level. A
//! look-ahead bug or a wrong standard error shows up as too many rejections.

use crate::evaluate::gross_p_values;
use crate::market::Market;
use crate::protocol::Protocol;
use crate::stats::basic::{holm, normal_quantile};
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
}

impl Calibration {
    pub fn passed(&self) -> bool {
        let (_, high) = self.expected;
        self.rejection.iter().all(|(_, rate)| *rate <= high) && self.family_error <= high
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
    let p_values: Vec<Vec<f64>> = (0..simulations as u64)
        .into_par_iter()
        .map(|i| {
            let mut rng = ChaCha8Rng::seed_from_u64(protocol.statistics.seed.wrapping_add(i));
            let rows: Vec<usize> = (0..sessions)
                .map(|_| rng.random_range(first..last))
                .collect();
            let shuffled = market.resample(&rows, |asset, r| r - drift[asset])?;
            gross_p_values(&shuffled, protocol)
        })
        .collect::<Result<_>>()?;

    let level = protocol.statistics.significance;
    let n = simulations as f64;
    let rate = |hits: usize| hits as f64 / n;
    let comparisons = protocol.strategy.len() as f64 + 1.0;
    let margin = normal_quantile(1.0 - 0.005 / comparisons) * (level * (1.0 - level) / n).sqrt();
    Ok(Calibration {
        simulations,
        sessions,
        level,
        rejection: protocol
            .strategy
            .iter()
            .enumerate()
            .map(|(k, spec)| {
                let hits = p_values.iter().filter(|p| p[k] < level).count();
                (spec.id.clone(), rate(hits))
            })
            .collect(),
        expected: ((level - margin).max(0.0), level + margin),
        family_error: rate(
            p_values
                .iter()
                .filter(|p| holm(p).iter().any(|&q| q < level))
                .count(),
        ),
    })
}
