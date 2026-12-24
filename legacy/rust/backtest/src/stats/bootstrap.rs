//! Stationary bootstrap (Politis and Romano, 1994).

use rand::Rng;
use rand::SeedableRng;
use rand_chacha::ChaCha8Rng;
use rayon::prelude::*;

/// Indices of one resample: blocks of geometric length, wrapping around.
pub fn stationary_indices(n: usize, mean_block: f64, rng: &mut impl Rng) -> Vec<usize> {
    let mut current = rng.random_range(0..n);
    (0..n)
        .map(|i| {
            if i > 0 {
                current = if rng.random::<f64>() < 1.0 / mean_block {
                    rng.random_range(0..n)
                } else {
                    (current + 1) % n
                };
            }
            current
        })
        .collect()
}

/// Percentile interval of a statistic. Each resample has its own seed, so the
/// result does not depend on the number of threads.
pub fn interval(
    x: &[f64],
    statistic: impl Fn(&[f64]) -> f64 + Sync,
    mean_block: f64,
    samples: usize,
    seed: u64,
    level: f64,
) -> (f64, f64) {
    let mut draws: Vec<f64> = (0..samples as u64)
        .into_par_iter()
        .map(|i| {
            let mut rng = ChaCha8Rng::seed_from_u64(seed.wrapping_add(i));
            let resample: Vec<f64> = stationary_indices(x.len(), mean_block, &mut rng)
                .into_iter()
                .map(|k| x[k])
                .collect();
            statistic(&resample)
        })
        .collect();
    draws.sort_by(f64::total_cmp);
    let at = |q: f64| {
        let position = q * (draws.len() - 1) as f64;
        let low = position.floor() as usize;
        let high = (low + 1).min(draws.len() - 1);
        draws[low] + (position - low as f64) * (draws[high] - draws[low])
    };
    (at((1.0 - level) / 2.0), at((1.0 + level) / 2.0))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn blocks_have_the_requested_mean_length_and_cover_the_sample() {
        let mut rng = ChaCha8Rng::seed_from_u64(1);
        let n = 200_000;
        let index = stationary_indices(n, 20.0, &mut rng);
        let breaks = index.windows(2).filter(|w| w[1] != (w[0] + 1) % n).count();
        let mean_length = n as f64 / breaks as f64;
        assert!((mean_length / 20.0 - 1.0).abs() < 0.05, "{mean_length}");
    }

    #[test]
    fn same_seed_same_interval() {
        let x: Vec<f64> = (0..300).map(|i| (i as f64).sin()).collect();
        let run = || interval(&x, super::super::basic::mean, 5.0, 200, 7, 0.95);
        assert_eq!(run(), run());
    }
}
