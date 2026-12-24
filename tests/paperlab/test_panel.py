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
    """Coefficients and the variance of the first one, with the dummies written out."""
    t, i = np.nonzero(~np.isnan(np.stack([y, x1, x2])).any(axis=0))
    frame = pd.DataFrame({"y": y[t, i], "x1": x1[t, i], "x2": x2[t, i]})
    dummies = [pd.get_dummies(i, dtype=float)] + ([pd.get_dummies(t, dtype=float).iloc[:, 1:]] if months_too else [])
    dummies = np.column_stack([d.to_numpy() for d in dummies])
    fit = sm.OLS(frame["y"], np.column_stack([frame[["x1", "x2"]], dummies])).fit()
    z = np.column_stack([sm.OLS(frame[c], dummies).fit().resid for c in ("x1", "x2")])
    sums = pd.DataFrame(z * fit.resid.to_numpy()[:, None]).groupby(t).sum()
    influence = sums.to_numpy() @ np.linalg.inv(z.T @ z)[0]
    on = (frame["x1"] != 0).groupby(t).any().to_numpy()
    variance = [stats.long_run_covariance(part[:, None])[0, 0] * len(part) for part in (influence[on], influence[~on])]
    return fit.params.to_numpy()[:2], variance, [stats.cosine_terms(k) for k in (on.sum(), (~on).sum())]


@pytest.mark.parametrize("months_too", [False, True])
@pytest.mark.parametrize("holes", [False, True])
def test_matches_explicit_dummies(table, months_too, holes):
    y, x1, x2 = table
    if holes:  # a missing regressor drops the cell, it does not count as zero
        x2 = np.where(np.random.default_rng(1).random(x2.shape) < 0.2, np.nan, x2)
    fit = panel.fixed_effects(y, [x1, x2], months=months_too)
    beta, variance, terms = reference(y, x1, x2, months_too)
    first = fit.tests[0]
    assert fit.beta == pytest.approx(beta, rel=1e-7)
    assert first.std_error == pytest.approx(np.sqrt(sum(variance)), rel=1e-6)
    assert first.freedom == pytest.approx(sum(variance) ** 2 / sum(v**2 / k for v, k in zip(variance, terms)), rel=1e-6)
    assert fit.combination([1, -1]).estimate == pytest.approx(beta[0] - beta[1], rel=1e-7)
    assert fit.tests[1].freedom == pytest.approx(stats.cosine_terms(80))  # a regressor that is never zero has one part


def test_empty_months_change_nothing(table):
    y, x1, x2 = table
    gap = np.full((5, y.shape[1]), np.nan)
    longer = panel.fixed_effects(np.vstack([gap, y]), [np.vstack([gap, x1]), np.vstack([gap, x2])])
    assert longer.tests == panel.fixed_effects(y, [x1, x2]).tests


@pytest.mark.parametrize("before,after", [(50, 50), (400, 26)])
def test_false_alarms_when_assets_move_together(before, after):
    """Also when a short window is compared with a long one; one variance for all months gave 37 percent."""
    alarms, months = 0, before + after
    for seed in range(400):
        rng = np.random.default_rng(seed)
        x = np.tile((np.arange(months) >= before).astype(float)[:, None], (1, 8)) * np.r_[1, rng.integers(0, 2, 7)]
        y = 1.5 * rng.standard_normal((months, 1)) + rng.standard_normal((months, 8))
        low, high = panel.fixed_effects(y, [x]).tests[0].interval()
        alarms += low > 0 or high < 0
    assert 0.02 < alarms / 400 < 0.09
