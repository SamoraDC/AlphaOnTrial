"""
Statistics of the research protocol, written from its conventions.

Newey-West with Bartlett weights, lag = floor(4 (n/100)^(2/9)), covariances
divided by n, no small-sample correction. p-values are one-sided normal.
"""

import math
from statistics import NormalDist
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

import numpy as np

EULER_GAMMA = 0.5772156649015329
_NORMAL = NormalDist()


class Test(NamedTuple):
    estimate: float
    std_error: float
    t: float
    n: int

    def as_dict(self) -> Dict[str, float]:
        return {**self._asdict(), "p_one_sided": p_value(self.t)}

    def shifted(self, amount: float) -> "Test":
        return make_test(self.estimate + amount, self.std_error, self.n)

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


def holm(p_values: Sequence[Optional[float]], earlier: int = 0) -> List[float]:
    """
    Holm step-down adjusted p-values over these tests and ``earlier`` ones.

    The smallest is multiplied by N = tests + earlier, the next by N - 1, and so on.

    A p-value that is missing or not a number counts as 1 and stays in the family.
    """
    values = [1.0 if p is None or math.isnan(p) else float(p) for p in p_values]
    out = [1.0] * len(values)
    running = 0.0
    for rank, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        running = max(running, (len(values) + earlier - rank) * values[i])
        out[i] = min(1.0, running)
    return out


def normal_quantile(p: float) -> float:
    return _NORMAL.inv_cdf(p)


def normal_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def expected_maximum(trials: float) -> float:
    """Expected maximum of ``trials`` independent standard normal values."""
    return ((1.0 - EULER_GAMMA) * normal_quantile(1.0 - 1.0 / trials)
            + EULER_GAMMA * normal_quantile(1.0 - 1.0 / (trials * math.e)))


def shape_variance(x: np.ndarray) -> Tuple[float, float]:
    """Sharpe ratio S per observation and V = 1 - skew S + (kurtosis - 1) / 4 S^2."""
    x = np.asarray(x, dtype=float)
    ratio = sharpe(x)
    centred = x - x.mean()
    second = np.mean(centred**2)
    skew = np.mean(centred**3) / second**1.5
    kurtosis = np.mean(centred**4) / second**2
    return ratio, float(1.0 - skew * ratio + (kurtosis - 1.0) / 4.0 * ratio**2)


def deflated_sharpe(x: np.ndarray, trials: int) -> float:
    ratio, variance = shape_variance(x)
    root = math.sqrt(len(x) - 1)
    return normal_cdf((ratio - expected_maximum(trials) / root) * root / math.sqrt(variance))


def years_needed(x: np.ndarray, significance: float, periods: int = 252) -> Optional[float]:
    ratio, variance = shape_variance(x)
    if not ratio > 0:
        return None
    return (1.0 + variance * (normal_quantile(1.0 - significance) / ratio) ** 2) / periods


def bootstrap_sharpe_interval(x: np.ndarray, samples: int, block: float, seed: int,
                              periods: int = 252) -> List[float]:
    """
    95 percent percentile interval of the annual Sharpe ratio from a stationary
    bootstrap: circular blocks with geometric lengths of mean ``block``.

    Each resample is summed block by block from cumulative sums.
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    rng = np.random.default_rng(seed)
    wrapped = np.r_[x, x]
    first = np.r_[0.0, np.cumsum(wrapped)]
    second = np.r_[0.0, np.cumsum(wrapped**2)]
    blocks = int(n / block + 8 * math.sqrt(n / block) + 20)
    ratios = np.empty(samples)
    done = 0
    while done < samples:
        rows = min(500, samples - done)
        lengths = np.minimum(rng.geometric(1.0 / block, (rows, blocks)), n)
        ends = np.cumsum(lengths, axis=1)
        if (ends[:, -1] < n).any():
            blocks *= 2
            continue
        lengths = np.clip(n - (ends - lengths), 0, lengths)  # cut the sample at n
        starts = rng.integers(0, n, (rows, blocks))
        total = (first[starts + lengths] - first[starts]).sum(axis=1)
        squares = (second[starts + lengths] - second[starts]).sum(axis=1)
        mean = total / n
        ratios[done : done + rows] = mean / np.sqrt((squares - n * mean**2) / (n - 1))
        done += rows
    return [float(v) for v in np.quantile(ratios * math.sqrt(periods), [0.025, 0.975])]
