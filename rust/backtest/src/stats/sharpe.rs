//! Sharpe ratios with honest uncertainty.

use super::basic::{
    long_run_covariance, mean, newey_west_lag, normal_cdf, normal_quantile, skewness_kurtosis,
    variance, Test,
};

const EULER_MASCHERONI: f64 = 0.577_215_664_901_532_9;

/// Sharpe ratio per period of a series of excess returns.
pub fn sharpe(excess: &[f64]) -> f64 {
    mean(excess) / variance(excess).sqrt()
}

/// First two moments of a series and the gradient of its Sharpe ratio.
fn moments(x: &[f64]) -> ([Vec<f64>; 2], [f64; 2]) {
    let first = mean(x);
    let second = x.iter().map(|v| v * v).sum::<f64>() / x.len() as f64;
    let spread = (second - first * first).powf(1.5);
    (
        [
            x.iter().map(|v| v - first).collect(),
            x.iter().map(|v| v * v - second).collect(),
        ],
        [second / spread, -first / (2.0 * spread)],
    )
}

fn delta_error(columns: Vec<Vec<f64>>, gradient: &[f64]) -> f64 {
    let n = columns[0].len();
    let cov = long_run_covariance(&columns, newey_west_lag(n));
    let mut total = 0.0;
    for (i, a) in gradient.iter().enumerate() {
        for (j, b) in gradient.iter().enumerate() {
            total += a * cov[i][j] * b;
        }
    }
    (total.max(0.0) / n as f64).sqrt()
}

/// Sharpe ratio per period with a standard error robust to autocorrelation and
/// fat tails (Lo, 2002; Ledoit and Wolf, 2008).
pub fn sharpe_test(excess: &[f64]) -> Test {
    let (columns, gradient) = moments(excess);
    Test::new(
        sharpe(excess),
        delta_error(columns.into(), &gradient),
        excess.len(),
    )
}

/// Test that `a` has a higher Sharpe ratio than `b` on the same dates.
pub fn sharpe_difference_test(a: &[f64], b: &[f64]) -> Test {
    let (columns_a, gradient_a) = moments(a);
    let (columns_b, gradient_b) = moments(b);
    let columns = columns_a.into_iter().chain(columns_b).collect();
    let gradient = [gradient_a[0], gradient_a[1], -gradient_b[0], -gradient_b[1]];
    Test::new(
        sharpe(a) - sharpe(b),
        delta_error(columns, &gradient),
        a.len(),
    )
}

/// Variance factor of an estimated Sharpe ratio with skewness and fat tails.
fn shape(x: &[f64], sharpe: f64) -> f64 {
    let (skew, kurtosis) = skewness_kurtosis(x);
    1.0 - skew * sharpe + (kurtosis - 1.0) / 4.0 * sharpe * sharpe
}

/// Probability that the true Sharpe ratio per period exceeds `threshold`
/// (Bailey and Lopez de Prado, 2012).
pub fn probabilistic_sharpe(excess: &[f64], threshold: f64) -> f64 {
    let sr = sharpe(excess);
    let n = excess.len() as f64;
    normal_cdf((sr - threshold) * (n - 1.0).sqrt() / shape(excess, sr).sqrt())
}

/// Best Sharpe ratio expected from `trials` worthless strategies whose estimates
/// have this variance.
pub fn expected_maximum_sharpe(variance: f64, trials: usize) -> f64 {
    if trials < 2 {
        return 0.0;
    }
    let n = trials as f64;
    variance.sqrt()
        * ((1.0 - EULER_MASCHERONI) * normal_quantile(1.0 - 1.0 / n)
            + EULER_MASCHERONI * normal_quantile(1.0 - 1.0 / (n * std::f64::consts::E)))
}

/// Probability that the true Sharpe ratio is positive after accounting for the
/// number of strategies tried (Bailey and Lopez de Prado, 2014).
pub fn deflated_sharpe(excess: &[f64], all_sharpes: &[f64]) -> f64 {
    let spread = if all_sharpes.len() < 2 {
        0.0
    } else {
        variance(all_sharpes)
    };
    probabilistic_sharpe(excess, expected_maximum_sharpe(spread, all_sharpes.len()))
}

/// Observations needed for the observed Sharpe ratio to be significant.
/// Infinite if it is not positive.
pub fn minimum_track_record(excess: &[f64], significance: f64) -> f64 {
    let sr = sharpe(excess);
    if sr <= 0.0 {
        return f64::INFINITY;
    }
    1.0 + shape(excess, sr) * (normal_quantile(1.0 - significance) / sr).powi(2)
}
