"""
Statistics shared by every study.

Means, regressions and Sharpe ratios get Newey-West standard errors: Bartlett
weights, lag floor(4 (n/100)^(2/9)), covariances divided by n, no small-sample
correction. p-values and intervals use the normal distribution.
"""

import math
from statistics import NormalDist
from typing import List, NamedTuple, Optional, Sequence, Tuple

import numpy as np

_NORMAL = NormalDist()


class Test(NamedTuple):
    """An estimate with its standard error."""

    estimate: float
    std_error: float
    t: float
    n: int

    def interval(self, level: float = 0.95) -> Tuple[float, float]:
        half = normal_quantile(0.5 + level / 2.0) * self.std_error
        return self.estimate - half, self.estimate + half

    def scaled(self, factor: float) -> "Test":
        return make_test(self.estimate * factor, self.std_error * abs(factor), self.n)

    def shifted(self, amount: float) -> "Test":
        return make_test(self.estimate + amount, self.std_error, self.n)


def make_test(estimate: float, std_error: float, n: int) -> Test:
    t = estimate / std_error if std_error > 0 else float("nan")
    return Test(float(estimate), float(std_error), float(t), int(n))


def normal_quantile(p: float) -> float:
    return _NORMAL.inv_cdf(p)


def normal_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def p_one_sided(t: float) -> float:
    """p-value of 'the effect is not positive'."""
    return normal_cdf(-t)


def p_two_sided(t: float) -> float:
    return 2.0 * normal_cdf(-abs(t))


# ------------------------------------------------------------ standard errors


def newey_west_lag(n: int) -> int:
    return int(math.floor(4.0 * (n / 100.0) ** (2.0 / 9.0)))


def long_run_covariance(moments: np.ndarray, lag: Optional[int] = None) -> np.ndarray:
    """Bartlett long-run covariance of the columns of an (n, k) array, demeaned."""
    u = np.asarray(moments, dtype=float)
    u = u - u.mean(axis=0)
    n = len(u)
    lag = newey_west_lag(n) if lag is None else lag
    total = u.T @ u / n
    for j in range(1, min(lag, n - 1) + 1):
        gamma = u[j:].T @ u[:-j] / n
        total += (1.0 - j / (lag + 1.0)) * (gamma + gamma.T)
    return total


def mean_test(x: Sequence[float], lag: Optional[int] = None) -> Test:
    x = np.asarray(x, dtype=float)
    variance = long_run_covariance(x[:, None], lag)[0, 0] / len(x)
    return make_test(x.mean(), math.sqrt(variance), len(x))


def regression(y: Sequence[float], x: np.ndarray, lag: Optional[int] = None) -> List[Test]:
    """OLS of y on a constant and the columns of x: [intercept, slopes...]."""
    y, x = np.asarray(y, dtype=float), np.asarray(x, dtype=float)
    n = len(y)
    design = np.column_stack([np.ones(n), x])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    scores = design * (y - design @ beta)[:, None]  # mean zero by the normal equations
    bread = np.linalg.inv(design.T @ design / n)
    covariance = bread @ long_run_covariance(scores, lag) @ bread / n
    return [make_test(b, math.sqrt(v), n) for b, v in zip(beta, np.diag(covariance))]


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
    gradient = _sharpe_gradient(x)
    omega = long_run_covariance(np.column_stack([x, x**2]))
    return make_test(sharpe(x, periods), math.sqrt(gradient @ omega @ gradient / len(x) * periods), len(x))


def sharpe_difference(a: Sequence[float], b: Sequence[float], periods: float = 1.0) -> Test:
    """Sharpe(a) - Sharpe(b) on the same dates, delta method on four moments."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ga, gb = _sharpe_gradient(a), _sharpe_gradient(b)
    gradient = np.array([ga[0], -gb[0], ga[1], -gb[1]])
    omega = long_run_covariance(np.column_stack([a, b, a**2, b**2]))
    error = math.sqrt(gradient @ omega @ gradient / len(a) * periods)
    return make_test(sharpe(a, periods) - sharpe(b, periods), error, len(a))


# ------------------------------------------------- comparing two windows


def difference(a: Test, b: Test) -> Test:
    """a - b for estimates from windows that do not overlap."""
    return make_test(a.estimate - b.estimate, math.hypot(a.std_error, b.std_error), min(a.n, b.n))


def ratio_interval(numerator: Test, denominator: Test, level: float = 0.95) -> Optional[Tuple[float, float]]:
    """
    Fieller interval of numerator / denominator, independent estimates.

    None when the denominator is not distinguishable from zero: no finite interval exists.
    """
    z = normal_quantile(0.5 + level / 2.0)
    a, b = numerator.estimate, denominator.estimate
    aa = a * a - (z * numerator.std_error) ** 2
    bb = b * b - (z * denominator.std_error) ** 2
    if bb <= 0:
        return None
    root = math.sqrt(max((a * b) ** 2 - aa * bb, 0.0))
    return (a * b - root) / bb, (a * b + root) / bb


def power(effect: float, std_error: float, level: float = 0.95) -> float:
    """Chance that the interval ends up above zero if the effect is really ``effect``."""
    return normal_cdf(effect / std_error - normal_quantile(0.5 + level / 2.0))


def detectable_effect(std_error: float, chance: float = 0.8, level: float = 0.95) -> float:
    """Smallest true effect found with probability ``chance``."""
    return (normal_quantile(chance) + normal_quantile(0.5 + level / 2.0)) * std_error


# ------------------------------------------------------ one break in the mean

# Upper quantiles of sup W over the middle 70 percent of the sample, one parameter:
# 200,000 simulated Brownian bridges with 3,600 steps. Andrews (2003, Econometrica 71)
# prints 7.12, 8.68 and 12.16 for 10, 5 and 1 percent.
_BREAK_P = [0.99, 0.95, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.25, 0.2, 0.15, 0.1, 0.075, 0.05, 0.04, 0.03, 0.02, 0.01,
            0.005, 0.002, 0.001]
_BREAK_Q = [0.85, 1.22, 1.52, 1.98, 2.41, 2.85, 3.34, 3.91, 4.62, 5.05, 5.58, 6.25, 7.18, 7.82, 8.73, 9.23, 9.86, 10.74,
            12.26, 13.73, 15.68, 17.04]


class Break(NamedTuple):
    position: int  # first observation of the second regime
    before: float
    after: float
    statistic: float
    p: float  # between 0.001 and 0.99, the range of the table


def break_test(x: Sequence[float], trim: float = 0.15, candidates: int = 400) -> Break:
    """Largest Wald statistic for one change in the mean at an unknown date (Andrews, 1993)."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    first, last = int(math.ceil(trim * n)), int(math.floor((1.0 - trim) * n))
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
            best = (int(k), before, after, wald)
    p = float(np.exp(np.interp(best[3], _BREAK_Q, np.log(_BREAK_P))))
    return Break(*best, p)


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
