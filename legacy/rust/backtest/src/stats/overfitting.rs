//! Probability of backtest overfitting by combinatorially symmetric
//! cross-validation (Bailey, Borwein, Lopez de Prado and Zhu, 2015).

use serde::Serialize;

#[derive(Debug, Clone, Copy, Serialize)]
pub struct Overfitting {
    /// Share of splits where the best in-sample configuration ends in the lower
    /// half out of sample.
    pub probability: f64,
    pub splits: usize,
    /// Mean per-period Sharpe ratio of the selected configuration.
    pub selected_in_sample: f64,
    pub selected_out_of_sample: f64,
}

#[derive(Clone, Copy, Default)]
struct Sums {
    n: f64,
    x: f64,
    xx: f64,
}

impl Sums {
    fn add(self, other: Sums) -> Sums {
        Sums {
            n: self.n + other.n,
            x: self.x + other.x,
            xx: self.xx + other.xx,
        }
    }

    fn sharpe(self) -> f64 {
        let mean = self.x / self.n;
        let variance = (self.xx - self.n * mean * mean) / (self.n - 1.0);
        mean / variance.sqrt()
    }
}

/// `trials[k]` is the return series of configuration `k`. `blocks` must be even
/// and at most 20.
pub fn overfitting_probability(trials: &[Vec<f64>], blocks: usize) -> Option<Overfitting> {
    let length = trials.first()?.len();
    if trials.len() < 2 || blocks < 2 || blocks % 2 == 1 || blocks > 20 || length < 2 * blocks {
        return None;
    }
    let sums: Vec<Vec<Sums>> = trials
        .iter()
        .map(|series| {
            (0..blocks)
                .map(|b| {
                    let range = b * length / blocks..(b + 1) * length / blocks;
                    series[range].iter().fold(Sums::default(), |s, &x| Sums {
                        n: s.n + 1.0,
                        x: s.x + x,
                        xx: s.xx + x * x,
                    })
                })
                .collect()
        })
        .collect();

    let (mut splits, mut overfit) = (0usize, 0usize);
    let (mut inside, mut outside) = (0.0, 0.0);
    for mask in 0u32..1 << blocks {
        if mask.count_ones() as usize != blocks / 2 {
            continue;
        }
        let score = |training: bool| -> Vec<f64> {
            sums.iter()
                .map(|row| {
                    row.iter()
                        .enumerate()
                        .filter(|(b, _)| (mask >> b & 1 == 1) == training)
                        .fold(Sums::default(), |s, (_, &block)| s.add(block))
                        .sharpe()
                })
                .collect()
        };
        let (train, test) = (score(true), score(false));
        let best = (0..train.len()).max_by(|&a, &b| train[a].total_cmp(&train[b]))?;
        let below = test.iter().filter(|&&s| s < test[best]).count() as f64;
        let ties = test.iter().filter(|&&s| s == test[best]).count() as f64;
        let rank = below + (ties + 1.0) / 2.0;
        splits += 1;
        overfit += usize::from(rank / (test.len() as f64 + 1.0) <= 0.5);
        inside += train[best];
        outside += test[best];
    }
    Some(Overfitting {
        probability: overfit as f64 / splits as f64,
        splits,
        selected_in_sample: inside / splits as f64,
        selected_out_of_sample: outside / splits as f64,
    })
}
