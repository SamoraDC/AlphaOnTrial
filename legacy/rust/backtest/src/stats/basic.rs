//! Moments, the normal distribution, autocorrelation-robust tests of a mean and
//! the Holm correction for multiple tests.

use serde::Serialize;

pub fn mean(x: &[f64]) -> f64 {
    x.iter().sum::<f64>() / x.len() as f64
}

/// Sample variance (divides by n - 1).
pub fn variance(x: &[f64]) -> f64 {
    let m = mean(x);
    x.iter().map(|v| (v - m).powi(2)).sum::<f64>() / (x.len() as f64 - 1.0)
}

/// Population skewness and (non-excess) kurtosis.
pub fn skewness_kurtosis(x: &[f64]) -> (f64, f64) {
    let (n, m) = (x.len() as f64, mean(x));
    let moment = |power: i32| x.iter().map(|v| (v - m).powi(power)).sum::<f64>() / n;
    let m2 = moment(2);
    (moment(3) / m2.powf(1.5), moment(4) / (m2 * m2))
}

pub fn normal_cdf(x: f64) -> f64 {
    0.5 * libm::erfc(-x / std::f64::consts::SQRT_2)
}

/// Inverse of [`normal_cdf`]: Acklam's approximation plus one Halley step.
pub fn normal_quantile(p: f64) -> f64 {
    if !(p > 0.0 && p < 1.0) {
        return if p == 0.0 {
            f64::NEG_INFINITY
        } else if p == 1.0 {
            f64::INFINITY
        } else {
            f64::NAN
        };
    }
    let poly = |c: &[f64], x: f64| c.iter().fold(0.0, |sum, k| sum * x + k);
    let tail = |q: f64| {
        poly(
            &[
                -7.784894002430293e-3,
                -3.223964580411365e-1,
                -2.400758277161838,
                -2.549732539343734,
                4.374664141464968,
                2.938163982698783,
            ],
            q,
        ) / poly(
            &[
                7.784695709041462e-3,
                3.224671290700398e-1,
                2.445134137142996,
                3.754408661907416,
                1.0,
            ],
            q,
        )
    };
    let x = if p < 0.02425 {
        tail((-2.0 * p.ln()).sqrt())
    } else if p > 1.0 - 0.02425 {
        -tail((-2.0 * (1.0 - p).ln()).sqrt())
    } else {
        let q = p - 0.5;
        let r = q * q;
        q * poly(
            &[
                -3.969683028665376e1,
                2.209460984245205e2,
                -2.759285104469687e2,
                1.38357751867269e2,
                -3.066479806614716e1,
                2.506628277459239,
            ],
            r,
        ) / poly(
            &[
                -5.447609879822406e1,
                1.615858368580409e2,
                -1.556989798598866e2,
                6.680131188771972e1,
                -1.328068155288572e1,
                1.0,
            ],
            r,
        )
    };
    let error = normal_cdf(x) - p;
    let step = error * (std::f64::consts::TAU).sqrt() * (x * x / 2.0).exp();
    x - step / (1.0 + x * step / 2.0)
}

/// Newey-West lag length used everywhere in the protocol.
pub fn newey_west_lag(n: usize) -> usize {
    (4.0 * (n as f64 / 100.0).powf(2.0 / 9.0)).floor() as usize
}

/// Bartlett-weighted long-run covariance of the columns (each of mean zero).
pub fn long_run_covariance(columns: &[Vec<f64>], lags: usize) -> Vec<Vec<f64>> {
    let n = columns[0].len();
    let k = columns.len();
    let mut result = vec![vec![0.0; k]; k];
    for lag in 0..=lags.min(n - 1) {
        let weight = 1.0 - lag as f64 / (lags as f64 + 1.0);
        for i in 0..k {
            for j in 0..k {
                let cov: f64 = columns[i][lag..]
                    .iter()
                    .zip(&columns[j])
                    .map(|(a, b)| a * b)
                    .sum::<f64>()
                    / n as f64;
                result[i][j] += weight * cov;
                if lag > 0 {
                    result[j][i] += weight * cov;
                }
            }
        }
    }
    result
}

/// An estimate with its autocorrelation-robust standard error.
#[derive(Debug, Clone, Copy, Serialize)]
pub struct Test {
    pub estimate: f64,
    pub std_error: f64,
    pub t: f64,
    /// Probability of a value this large if the true value were zero.
    pub p_one_sided: f64,
    pub n: usize,
}

impl Test {
    pub fn new(estimate: f64, std_error: f64, n: usize) -> Self {
        let t = estimate / std_error;
        Self {
            estimate,
            std_error,
            t,
            p_one_sided: normal_cdf(-t),
            n,
        }
    }

    /// The same test with the estimate in another unit.
    pub fn scaled(self, factor: f64) -> Self {
        Self {
            estimate: self.estimate * factor,
            std_error: self.std_error * factor,
            ..self
        }
    }
}

/// Test that the mean is positive, with a Newey-West standard error.
pub fn mean_test(x: &[f64]) -> Test {
    let m = mean(x);
    let centred = vec![x.iter().map(|v| v - m).collect::<Vec<_>>()];
    let long_run = long_run_covariance(&centred, newey_west_lag(x.len()))[0][0];
    Test::new(m, (long_run / x.len() as f64).sqrt(), x.len())
}

/// The textbook t-statistic reported by most of the replicated papers.
pub fn simple_t(x: &[f64]) -> f64 {
    mean(x) / (variance(x) / x.len() as f64).sqrt()
}

/// Holm step-down adjusted p-values, in the input order. `earlier` tests outside
/// this family count as hypotheses that were never rejected. A test without a
/// p-value proves nothing, so it counts as 1.
pub fn holm(p: &[f64], earlier: usize) -> Vec<f64> {
    let p: Vec<f64> = p
        .iter()
        .map(|&v| if v.is_nan() { 1.0 } else { v })
        .collect();
    let mut order: Vec<usize> = (0..p.len()).collect();
    order.sort_by(|&a, &b| p[a].total_cmp(&p[b]));
    let mut adjusted = vec![0.0; p.len()];
    let mut running: f64 = 0.0;
    for (rank, &i) in order.iter().enumerate() {
        let tests = (p.len() - rank + earlier) as f64;
        running = running.max(tests * p[i]).min(1.0);
        adjusted[i] = running;
    }
    adjusted
}

/// Chance that an estimate with this standard error ends up more than `hurdle`
/// standard errors above zero if the true value is `effect`.
pub fn power(effect: f64, std_error: f64, hurdle: f64) -> f64 {
    normal_cdf(effect / std_error - hurdle)
}

/// Worst peak-to-trough loss of compounded returns, as a negative fraction.
pub fn max_drawdown(returns: &[f64]) -> f64 {
    let (mut level, mut peak, mut worst) = (1.0f64, 1.0f64, 0.0f64);
    for r in returns {
        level *= 1.0 + r;
        peak = peak.max(level);
        worst = worst.min(level / peak - 1.0);
    }
    worst
}

/// Compound annual growth rate.
pub fn annual_growth(returns: &[f64], per_year: f64) -> f64 {
    let log: f64 = returns.iter().map(|r| r.ln_1p()).sum();
    (log * per_year / returns.len() as f64).exp_m1()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn normal_quantile_inverts_the_cdf() {
        for p in [1e-10, 0.001, 0.02, 0.1, 0.5, 0.7, 0.975, 0.99999] {
            assert!((normal_cdf(normal_quantile(p)) / p - 1.0).abs() < 1e-12);
        }
        assert!((normal_quantile(0.975) - 1.959963984540054).abs() < 1e-13);
        assert!(normal_quantile(1.5).is_nan());
    }

    #[test]
    fn holm_matches_a_worked_example() {
        let adjusted = holm(&[0.01, 0.04, 0.03, 0.005], 0);
        for (a, b) in adjusted.iter().zip([0.03, 0.06, 0.06, 0.02]) {
            assert!((a - b).abs() < 1e-12);
        }
        assert_eq!(holm(&[0.9, 0.8], 0), [1.0, 1.0]);
    }

    #[test]
    fn earlier_tests_raise_every_adjusted_p_value() {
        // Two tests now and two before: factors 4 and 3 instead of 2 and 1.
        for (a, b) in holm(&[0.01, 0.04], 2).iter().zip([0.04, 0.12]) {
            assert!((a - b).abs() < 1e-12);
        }
    }

    #[test]
    fn a_missing_p_value_proves_nothing() {
        assert_eq!(holm(&[f64::NAN, 0.01], 0), [1.0, 0.02]);
        assert_eq!(holm(&[f64::NAN], 0), [1.0]);
    }

    #[test]
    fn power_is_one_half_at_the_hurdle() {
        assert!((power(3.0, 1.0, 3.0) - 0.5).abs() < 1e-15);
        assert!((power(0.0, 1.0, normal_quantile(0.95)) - 0.05).abs() < 1e-12);
        assert!(power(5.0, 1.0, 3.0) > power(4.0, 1.0, 3.0));
    }

    #[test]
    fn drawdown_starts_from_the_initial_capital() {
        assert!((max_drawdown(&[-0.1, 0.05, -0.2]) + 0.244).abs() < 1e-12);
        assert_eq!(max_drawdown(&[0.1, 0.2]), 0.0);
    }
}
