//! One-regressor least squares with autocorrelation-robust standard errors.

use super::basic::{long_run_covariance, mean, newey_west_lag, Test};
use serde::Serialize;

#[derive(Debug, Clone, Copy, Serialize)]
pub struct Regression {
    pub intercept: Test,
    pub slope: Test,
}

/// Regress `y` on a constant and `x`.
pub fn regress(y: &[f64], x: &[f64]) -> Regression {
    let n = y.len();
    let (mean_y, mean_x) = (mean(y), mean(x));
    let sxx: f64 = x.iter().map(|v| (v - mean_x).powi(2)).sum();
    let sxy: f64 = x
        .iter()
        .zip(y)
        .map(|(a, b)| (a - mean_x) * (b - mean_y))
        .sum();
    let slope = sxy / sxx;
    let intercept = mean_y - slope * mean_x;

    // Influence of each observation on the two coefficients.
    let residual = |i: usize| y[i] - intercept - slope * x[i];
    let on_slope: Vec<f64> = (0..n)
        .map(|i| (x[i] - mean_x) * residual(i) * n as f64 / sxx)
        .collect();
    let on_intercept: Vec<f64> = (0..n).map(|i| residual(i) - mean_x * on_slope[i]).collect();
    let cov = long_run_covariance(&[on_intercept, on_slope], newey_west_lag(n));
    let error = |k: usize| (cov[k][k] / n as f64).sqrt();
    Regression {
        intercept: Test::new(intercept, error(0), n),
        slope: Test::new(slope, error(1), n),
    }
}

#[cfg(test)]
mod tests {
    use super::regress;

    #[test]
    fn recovers_an_exact_line() {
        let x: Vec<f64> = (0..50).map(|i| (i as f64 * 0.7).sin()).collect();
        let y: Vec<f64> = x.iter().map(|v| 0.3 - 2.0 * v).collect();
        let fit = regress(&y, &x);
        assert!((fit.intercept.estimate - 0.3).abs() < 1e-12);
        assert!((fit.slope.estimate + 2.0).abs() < 1e-12);
    }
}
