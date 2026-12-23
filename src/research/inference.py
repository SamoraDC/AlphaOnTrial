"""
Statistical tests of the research protocol, written from the specification.

Newey-West with Bartlett weights, lag = floor(4 (n/100)^(2/9)), covariances
divided by n, no small-sample correction. p-values are one-sided normal.
"""

import math
from typing import Dict, List, NamedTuple, Optional, Sequence

import numpy as np


class Test(NamedTuple):
    estimate: float
    std_error: float
    t: float
    n: int

    def as_dict(self) -> Dict[str, float]:
        return dict(self._asdict())

    def scaled(self, factor: float) -> "Test":
        return Test(self.estimate * factor, self.std_error * abs(factor), self.t * math.copysign(1.0, factor), self.n)


def make_test(estimate: float, std_error: float, n: int) -> Test:
    t = estimate / std_error if std_error > 0 else float("nan")
    return Test(float(estimate), float(std_error), float(t), int(n))


def newey_west_lag(n: int) -> int:
    return int(math.floor(4.0 * (n / 100.0) ** (2.0 / 9.0)))


def long_run_covariance(moments: np.ndarray) -> np.ndarray:
    """Bartlett long-run covariance of the columns of an (n, k) array, demeaned."""
    u = np.asarray(moments, dtype=float)
    u = u - u.mean(axis=0)
    n = len(u)
    lag = newey_west_lag(n)
    total = u.T @ u / n
    for j in range(1, min(lag, n - 1) + 1):
        gamma = u[j:].T @ u[:-j] / n
        total += (1.0 - j / (lag + 1.0)) * (gamma + gamma.T)
    return total


def mean_test(x: np.ndarray) -> Test:
    x = np.asarray(x, dtype=float)
    n = len(x)
    variance = long_run_covariance(x[:, None])[0, 0] / n
    return make_test(x.mean(), math.sqrt(variance), n)


def regression(y: np.ndarray, x: np.ndarray) -> List[Test]:
    """OLS of y on a constant and x; returns [intercept, slope] with HAC errors."""
    y = np.asarray(y, dtype=float)
    design = np.column_stack([np.ones(len(y)), np.asarray(x, dtype=float)])
    n = len(y)
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    scores = design * (y - design @ beta)[:, None]
    # The scores have mean zero by the normal equations.
    meat = long_run_covariance(scores)
    bread = np.linalg.inv(design.T @ design / n)
    covariance = bread @ meat @ bread / n
    return [make_test(beta[i], math.sqrt(covariance[i, i]), n) for i in range(design.shape[1])]


def sharpe(x: np.ndarray, periods: float = 1.0) -> float:
    x = np.asarray(x, dtype=float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(periods))


def _sharpe_gradient(x: np.ndarray) -> np.ndarray:
    """Gradient of m / sqrt(g - m^2) with respect to (m, g)."""
    m, g = x.mean(), np.mean(x**2)
    cube = (g - m * m) ** 1.5
    return np.array([g / cube, -0.5 * m / cube])


def sharpe_test(x: np.ndarray, periods: float = 1.0) -> Test:
    x = np.asarray(x, dtype=float)
    gradient = _sharpe_gradient(x)
    omega = long_run_covariance(np.column_stack([x, x**2]))
    error = math.sqrt(gradient @ omega @ gradient / len(x) * periods)
    return make_test(sharpe(x, periods), error, len(x))


def sharpe_difference(a: np.ndarray, b: np.ndarray, periods: float = 1.0) -> Test:
    """Sharpe(a) - Sharpe(b), delta method on the four moments."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ga, gb = _sharpe_gradient(a), _sharpe_gradient(b)
    gradient = np.array([ga[0], -gb[0], ga[1], -gb[1]])
    omega = long_run_covariance(np.column_stack([a, b, a**2, b**2]))
    error = math.sqrt(gradient @ omega @ gradient / len(a) * periods)
    return make_test(sharpe(a, periods) - sharpe(b, periods), error, len(a))


def p_value(t: float) -> float:
    """One-sided normal p-value of the hypothesis 'estimate is positive'."""
    return 0.5 * math.erfc(t / math.sqrt(2.0))


def holm(p_values: Sequence[Optional[float]]) -> List[Optional[float]]:
    """Holm step-down adjusted p-values; missing entries are not counted."""
    present = [i for i, p in enumerate(p_values) if p is not None and not math.isnan(p)]
    out: List[Optional[float]] = [None] * len(p_values)
    running = 0.0
    for rank, i in enumerate(sorted(present, key=lambda j: p_values[j])):
        running = max(running, min(1.0, (len(present) - rank) * p_values[i]))
        out[i] = running
    return out
