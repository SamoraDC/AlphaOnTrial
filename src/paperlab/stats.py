"""
Statistics shared by every study.

Observations may be related over time. The long-run variance is the average of the first
B = 0.4 n^(2/3) squared cosine weighted sums, and tests use Student's t with B degrees of
freedom, as Lazarus, Lewis, Stock and Watson (2018, JBES 36, 541-559) recommend. False alarms
stay at 5 percent even with a dozen observations; Newey-West errors with normal quantiles give
9 to 14 percent for two years of monthly data.
"""

import math
from typing import List, NamedTuple, Optional, Sequence, Tuple

import numpy as np
from scipy import fft
from scipy import stats as distributions
from scipy.optimize import brentq

ALWAYS = math.inf  # degrees of freedom of a normal test


class Test(NamedTuple):
    """An estimate with its standard error and the degrees of freedom of its t-statistic."""

    estimate: float
    std_error: float
    t: float
    n: int
    freedom: float = ALWAYS

    def interval(self, level: float = 0.95) -> Tuple[float, float]:
        half = quantile(0.5 + level / 2.0, self.freedom) * self.std_error
        return self.estimate - half, self.estimate + half

    def scaled(self, factor: float) -> "Test":
        return make_test(self.estimate * factor, self.std_error * abs(factor), self.n, self.freedom)

    def shifted(self, amount: float) -> "Test":
        return make_test(self.estimate + amount, self.std_error, self.n, self.freedom)


def make_test(estimate: float, std_error: float, n: int, freedom: float = ALWAYS) -> Test:
    t = estimate / std_error if std_error > 0 else float("nan")
    return Test(float(estimate), float(std_error), float(t), int(n), float(freedom))


def quantile(p: float, freedom: float = ALWAYS) -> float:
    return float(distributions.norm.ppf(p) if math.isinf(freedom) else distributions.t.ppf(p, freedom))


def tail(t: float, freedom: float = ALWAYS) -> float:
    """Probability of a larger t-statistic when there is no effect."""
    return float(distributions.norm.sf(t) if math.isinf(freedom) else distributions.t.sf(t, freedom))


def p_one_sided(test: Test) -> float:
    """p-value of 'the effect is not positive'."""
    return tail(test.t, test.freedom)


def p_two_sided(test: Test) -> float:
    return 2.0 * tail(abs(test.t), test.freedom)


# ------------------------------------------------------------ standard errors


def cosine_terms(n: int) -> int:
    """Number of cosine weighted sums, which is also the degrees of freedom."""
    return max(1, int(0.4 * n ** (2.0 / 3.0)))


def long_run_covariance(moments: np.ndarray) -> np.ndarray:
    """Long-run covariance of the columns of an (n, k) array, demeaned."""
    u = np.asarray(moments, dtype=float)
    u = u - u.mean(axis=0)
    n = len(u)
    # scipy's transform is twice the sum of u(t) cos(pi k (t + 1/2) / n)
    sums = fft.dct(u, type=2, axis=0)[1 : cosine_terms(n) + 1] * math.sqrt(2.0 / n) / 2.0
    return sums.T @ sums / cosine_terms(n)


def mean_test(x: Sequence[float]) -> Test:
    x = np.asarray(x, dtype=float)
    n = len(x)
    return make_test(x.mean(), math.sqrt(long_run_covariance(x[:, None])[0, 0] / n), n, cosine_terms(n))


def influence_test(estimate: float, influence: np.ndarray, window: np.ndarray, n: int) -> Test:
    """
    Test of an estimate whose error is the sum of ``influence``, one value per date.

    ``window`` marks the dates that the estimate is about, such as a few later years compared
    with many earlier ones. The two parts get their own variance and degrees of freedom: with one
    variance for all dates, a window of 26 months after 900 others gave 37 percent false alarms.
    """
    parts = [part for part in (influence[window], influence[~window]) if len(part) > 1]
    if not parts:
        return make_test(estimate, 0.0, n)
    variances = [long_run_covariance(part[:, None])[0, 0] * len(part) for part in parts]
    spread = sum(v**2 / cosine_terms(len(part)) for v, part in zip(variances, parts))
    freedom = sum(variances) ** 2 / spread if spread > 0 else ALWAYS
    return make_test(estimate, math.sqrt(sum(variances)), n, freedom)


def _carried_test(estimate: float, influence: np.ndarray, leverage: np.ndarray, weight: np.ndarray) -> Test:
    """
    For an estimate that forces ``influence`` to sum to zero, such as a slope or a ratio.

    When a few neighbouring dates carry the estimate (a crisis, a burst of attention), their
    influences cancel each other and the cosine sums miss them: 28 to 76 percent false alarms for
    slopes in simulations. So the larger of two errors counts, the cosine one and White's with
    the HC3 correction, and there are never more degrees of freedom than dates that carry
    the estimate. That gives 1 to 7 percent.
    """
    n = len(influence)
    cosine = long_run_covariance(influence[:, None])[0, 0] * n
    white = float(np.sum((influence / np.maximum(1.0 - leverage, 1e-6)) ** 2))
    carried = float(weight.sum() ** 2 / np.sum(weight**2))
    return make_test(estimate, math.sqrt(max(cosine, white)), n, min(cosine_terms(n), max(carried - 1.0, 1.0)))


def regression(y: Sequence[float], x: np.ndarray) -> List[Test]:
    """OLS of y on a constant and the columns of x: [intercept, slopes...]."""
    y, x = np.asarray(y, dtype=float), np.asarray(x, dtype=float)
    design = np.column_stack([np.ones(len(y)), x])
    pull = np.linalg.pinv(design)  # how much each date moves each coefficient
    beta = pull @ y
    residual, leverage = y - design @ beta, np.einsum("ij,ji->i", design, pull)
    return [_carried_test(b, row * residual, leverage, row**2) for b, row in zip(beta, pull)]


def ratio_test(top: Sequence[float], bottom: Sequence[float]) -> Test:
    """
    Sum of ``top`` over sum of ``bottom``, for example errors of a forecast over those of a benchmark.

    Careful to a fault with fewer than about 50 observations (false alarms below 1 percent), where a
    mean of differences says more. Too sure when both sums depend on their own past for months, as
    daily errors of a volatility forecast do: add them up by quarter first.
    """
    top, bottom = np.asarray(top, dtype=float), np.asarray(bottom, dtype=float)
    share = bottom / bottom.sum()
    ratio = top.sum() / bottom.sum()
    return _carried_test(ratio, (top - ratio * bottom) / bottom.sum(), share, np.abs(bottom))


def sharpe(x: Sequence[float], periods: float = 1.0) -> float:
    x = np.asarray(x, dtype=float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(periods))


def _sharpe_gradient(x: np.ndarray) -> np.ndarray:
    """Gradient of m / sqrt(g - m^2) with respect to the first two moments."""
    m, g = x.mean(), np.mean(x**2)
    cube = (g - m * m) ** 1.5
    return np.array([g / cube, -0.5 * m / cube])


def sharpe_test(x: Sequence[float], periods: float = 1.0) -> Test:
    """Annualised Sharpe ratio, delta method on two moments."""
    x = np.asarray(x, dtype=float)
    gradient, n = _sharpe_gradient(x), len(x)
    omega = long_run_covariance(np.column_stack([x, x**2]))
    return make_test(sharpe(x, periods), math.sqrt(gradient @ omega @ gradient / n * periods), n, cosine_terms(n))


def sharpe_difference(a: Sequence[float], b: Sequence[float], periods: float = 1.0) -> Test:
    """Sharpe(a) - Sharpe(b) on the same dates, delta method on four moments."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ga, gb, n = _sharpe_gradient(a), _sharpe_gradient(b), len(a)
    gradient = np.array([ga[0], -gb[0], ga[1], -gb[1]])
    omega = long_run_covariance(np.column_stack([a, b, a**2, b**2]))
    error = math.sqrt(max(gradient @ omega @ gradient, 0.0) / n * periods)  # rounding can go below zero
    return make_test(sharpe(a, periods) - sharpe(b, periods), error, n, cosine_terms(n))


# ------------------------------------------------- comparing two windows


def combined(a: Test, b: Test, weight: float) -> Test:
    """a + weight * b for estimates from windows that do not overlap (Welch's degrees of freedom)."""
    va, vb = a.std_error**2, (weight * b.std_error) ** 2
    spread = va**2 / a.freedom + vb**2 / b.freedom
    freedom = (va + vb) ** 2 / spread if spread > 0 else ALWAYS
    return make_test(a.estimate + weight * b.estimate, math.sqrt(va + vb), min(a.n, b.n), freedom)


def difference(a: Test, b: Test) -> Test:
    return combined(a, b, -1.0)


def ratio_interval(numerator: Test, denominator: Test, level: float = 0.95) -> Optional[Tuple[float, float]]:
    """
    Fieller interval of numerator / denominator, independent estimates.

    None when the denominator is not distinguishable from zero: no finite interval exists.
    """
    a, b = numerator.estimate, denominator.estimate
    if b == 0:
        return None
    z = quantile(0.5 + level / 2.0, combined(numerator, denominator, -a / b).freedom)
    aa = a * a - (z * numerator.std_error) ** 2
    bb = b * b - (z * denominator.std_error) ** 2
    if bb <= 0:
        return None
    root = math.sqrt(max((a * b) ** 2 - aa * bb, 0.0))
    return (a * b - root) / bb, (a * b + root) / bb


def power(effect: float, test: Test, level: float = 0.95) -> float:
    """Chance that the interval of a test this precise ends up above zero if the effect is ``effect``."""
    needed, center = quantile(0.5 + level / 2.0, test.freedom), effect / test.std_error
    if math.isinf(test.freedom):
        return tail(needed - center)
    return float(distributions.nct.sf(needed, test.freedom, center))


def detectable_effect(test: Test, chance: float = 0.8, level: float = 0.95) -> float:
    """Smallest true effect that a test this precise finds with probability ``chance``."""
    needed = quantile(0.5 + level / 2.0, test.freedom)
    return brentq(lambda effect: power(effect, test, level) - chance, 0.0, 3.0 * (needed + quantile(chance)) * test.std_error)


# ------------------------------------------------------ one break in the mean

MINIMUM_FOR_BREAK = 180
# Upper quantiles of sup W for one parameter when the first and last 5, 10 or 15 percent cannot hold
# the break: 180,000 simulated Brownian bridges with 3,600 steps. For 15 percent Andrews (2003,
# Econometrica 71) prints 7.12, 8.68 and 12.16 at 10, 5 and 1 percent.
_BREAK_P = [0.99, 0.95, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.25, 0.2, 0.15, 0.1, 0.075, 0.05, 0.04, 0.03, 0.02, 0.01,
            0.005, 0.002, 0.001]
_BREAK_Q = {
    0.05: [1.25, 1.74, 2.1, 2.65, 3.14, 3.64, 4.18, 4.79, 5.52, 5.97, 6.52, 7.21, 8.16, 8.82, 9.74, 10.22, 10.83, 11.74,
           13.34, 14.92, 16.98, 18.45],
    0.10: [1.02, 1.44, 1.76, 2.26, 2.72, 3.19, 3.7, 4.3, 5.01, 5.45, 5.99, 6.68, 7.61, 8.27, 9.18, 9.7, 10.3, 11.2,
           12.77, 14.32, 16.33, 17.82],
    0.15: [0.84, 1.22, 1.51, 1.98, 2.41, 2.86, 3.34, 3.91, 4.62, 5.06, 5.58, 6.25, 7.17, 7.82, 8.74, 9.23, 9.87, 10.72,
           12.28, 13.82, 16.0, 17.41],
}


class Break(NamedTuple):
    position: int  # first observation of the second regime
    before: float
    after: float
    statistic: float
    p: float  # between 0.001 and 0.99, the range of the table
    searched: Tuple[int, int]  # first and last position that could have been chosen


def newey_west_lag(n: int) -> int:
    return int(math.floor(4.0 * (n / 100.0) ** (2.0 / 9.0)))


def break_test(x: Sequence[float], candidates: int = 400) -> Optional[Break]:
    """
    Largest Wald statistic for one change in the mean at an unknown date (Andrews, 1993).

    Each side keeps at least 5 percent of the sample and 36 observations. The variance is
    Newey-West around the two means. None with fewer than ``MINIMUM_FOR_BREAK`` observations.
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < MINIMUM_FOR_BREAK:
        return None
    trim = next((t for t in _BREAK_Q if t * n >= 36), 0.15)
    first, last = int(math.ceil(max(trim * n, 1))), int(math.floor((1.0 - trim) * n))
    positions = np.unique(np.linspace(first, last, min(candidates, last - first + 1)).astype(int))
    lag, best = newey_west_lag(n), None
    total = np.r_[0.0, np.cumsum(x)]
    for k in positions:
        before, after = total[k] / k, (total[n] - total[k]) / (n - k)
        residual = np.r_[x[:k] - before, x[k:] - after]
        omega = residual @ residual / n
        for j in range(1, lag + 1):
            omega += 2.0 * (1.0 - j / (lag + 1.0)) * (residual[j:] @ residual[:-j]) / n
        wald = (after - before) ** 2 / (omega * (1.0 / k + 1.0 / (n - k)))
        if best is None or wald > best[3]:
            best = (int(k), float(before), float(after), float(wald))
    p = float(np.exp(np.interp(best[3], _BREAK_Q[trim], np.log(_BREAK_P))))
    return Break(*best, p, (first, last))


# --------------------------------------------------------- many tests at once


def holm(p_values: Sequence[float]) -> List[float]:
    """Holm step-down adjusted p-values; NaN counts as 1."""
    values = [1.0 if math.isnan(p) else float(p) for p in p_values]
    out, running = [1.0] * len(values), 0.0
    for rank, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        running = max(running, (len(values) - rank) * values[i])
        out[i] = min(1.0, running)
    return out


def benjamini_hochberg(p_values: Sequence[float]) -> List[float]:
    """Adjusted p-values that control the false discovery rate; NaN counts as 1."""
    values = [1.0 if math.isnan(p) else float(p) for p in p_values]
    out, running = [1.0] * len(values), 1.0
    for rank, i in reversed(list(enumerate(sorted(range(len(values)), key=values.__getitem__), start=1))):
        running = min(running, len(values) / rank * values[i])
        out[i] = running
    return out
