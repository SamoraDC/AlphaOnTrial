"""
Regressions on a table of months by assets with fixed effects.

Errors follow the idea of Driscoll and Kraay (1998): the products of regressors and residuals
are summed inside each month, so assets may move together, and the long-run variance of the
monthly sums is the one of ``stats``. Months in which a regressor is not zero, such as the later
years of a dummy, get a variance of their own.
"""

from typing import List, NamedTuple, Sequence

import numpy as np

from paperlab import stats
from paperlab.stats import Test


def _remove_means(z: np.ndarray, use: np.ndarray, months: bool) -> np.ndarray:
    """Residuals from asset effects, and month effects if asked, on the cells in use."""
    z = np.where(use, z, 0.0)
    per_asset, per_month = use.sum(axis=0), use.sum(axis=1)
    per_asset, per_month = np.maximum(per_asset, 1), np.maximum(per_month, 1)
    for _ in range(2000 if months else 1):
        start = z
        z = np.where(use, z - z.sum(axis=0) / per_asset, 0.0)
        if months:
            z = np.where(use, z - (z.sum(axis=1) / per_month)[:, None], 0.0)
            if np.abs(z - start).max() < 1e-12:
                break
    return z


def fixed_effects(y: np.ndarray, regressors: Sequence[np.ndarray], months: bool = False) -> "Fit":
    """
    y and every regressor are (months, assets); a cell with anything missing is dropped.

    Asset effects always, month effects with ``months=True``.
    """
    y = np.asarray(y, dtype=float)
    regressors = [np.asarray(x, dtype=float) for x in regressors]
    use = ~np.isnan(np.stack([y, *regressors])).any(axis=0)
    z = [_remove_means(np.nan_to_num(x), use, months) for x in regressors]
    target = _remove_means(np.nan_to_num(y), use, months)
    x = np.stack([column[use] for column in z], axis=1)
    bread = np.linalg.inv(x.T @ x)
    beta = bread @ (x.T @ target[use])
    residual = target - sum(b * column for b, column in zip(beta, z))
    kept = use.any(axis=1)  # months without data carry no information
    scores = np.stack([(column * residual).sum(axis=1)[kept] for column in z], axis=1)
    active = np.stack([((column != 0) & use).any(axis=1)[kept] for column in regressors], axis=1)
    return Fit(beta, scores @ bread, active, int(use.sum()))


class Fit(NamedTuple):
    beta: np.ndarray
    influence: np.ndarray  # of each month (row) on each coefficient
    active: np.ndarray  # months in which each regressor is not zero for some asset
    n: int

    def combination(self, weights: Sequence[float]) -> Test:
        """A weighted sum of the coefficients."""
        w = np.asarray(weights, dtype=float)
        return stats.influence_test(w @ self.beta, self.influence @ w, self.active[:, w != 0].any(axis=1), self.n)

    @property
    def tests(self) -> List[Test]:
        return [self.combination(row) for row in np.eye(len(self.beta))]
