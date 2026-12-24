"""Panel regressions against explicit dummies in statsmodels, and their false alarms."""

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm

from paperlab import panel, stats


@pytest.fixture(scope="module")
def table():
    rng = np.random.default_rng(5)
    months, assets = 80, 9
    common = rng.standard_normal(months)[:, None]
    x1 = (np.arange(months)[:, None] > rng.integers(20, 60, assets)).astype(float)
    x2 = rng.standard_normal((months, assets)) + 0.5 * common
    y = 0.3 * np.arange(assets) - 0.5 * x1 + 0.2 * x2 + common + rng.standard_normal((months, assets))
    y[rng.random(y.shape) < 0.25] = np.nan
    return y, x1, x2


def reference(y, x1, x2, months_too):
    """Estimates, and the regressors and residuals after the dummies are taken out."""
    t, i = np.nonzero(~np.isnan(np.stack([y, x1, x2])).any(axis=0))
    frame = pd.DataFrame({"y": y[t, i], "x1": x1[t, i], "x2": x2[t, i]})
    dummies = [pd.get_dummies(i, dtype=float)] + ([pd.get_dummies(t, dtype=float).iloc[:, 1:]] if months_too else [])
    dummies = np.column_stack([d.to_numpy() for d in dummies])
    fit = sm.OLS(frame["y"], np.column_stack([frame[["x1", "x2"]], dummies])).fit()
    z = np.column_stack([sm.OLS(frame[c], dummies).fit().resid for c in ("x1", "x2")])
    sums = pd.DataFrame(z * fit.resid.to_numpy()[:, None]).groupby(t).sum().to_numpy()
    bread = np.linalg.inv(z.T @ z)
    return fit.params.to_numpy()[:2], bread @ (stats.long_run_covariance(sums) * len(sums)) @ bread


@pytest.mark.parametrize("months_too", [False, True])
@pytest.mark.parametrize("holes", [False, True])
def test_matches_explicit_dummies(table, months_too, holes):
    y, x1, x2 = table
    if holes:  # a missing regressor drops the cell, it does not count as zero
        x2 = np.where(np.random.default_rng(1).random(x2.shape) < 0.2, np.nan, x2)
    fit = panel.fixed_effects(y, [x1, x2], months=months_too)
    beta, covariance = reference(y, x1, x2, months_too)
    assert fit.beta == pytest.approx(beta, rel=1e-7)
    assert fit.covariance == pytest.approx(covariance, rel=1e-6)
    assert fit.combination([1, -1]).estimate == pytest.approx(beta[0] - beta[1], rel=1e-7)
    assert fit.tests[0].freedom == stats.cosine_terms(80)


def test_empty_months_change_nothing(table):
    y, x1, x2 = table
    gap = np.full((5, y.shape[1]), np.nan)
    longer = panel.fixed_effects(np.vstack([gap, y]), [np.vstack([gap, x1]), np.vstack([gap, x2])])
    assert longer.tests == panel.fixed_effects(y, [x1, x2]).tests


def test_false_alarms_when_assets_move_together():
    alarms = 0
    for seed in range(400):
        rng = np.random.default_rng(seed)
        x = np.tile((np.arange(100) >= 50).astype(float)[:, None], (1, 8)) * rng.integers(0, 2, 8)
        y = 1.5 * rng.standard_normal((100, 1)) + rng.standard_normal((100, 8))
        if x.std() > 0:
            low, high = panel.fixed_effects(y, [x]).tests[0].interval()
            alarms += low > 0 or high < 0
    assert 0.02 < alarms / 400 < 0.09
