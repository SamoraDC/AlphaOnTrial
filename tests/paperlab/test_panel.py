"""Panel regressions against explicit dummies in statsmodels."""

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm

from paperlab import panel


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


def reference(table, months_too, lag):
    y, x1, x2 = table
    t, i = np.nonzero(~np.isnan(y))
    frame = pd.DataFrame({"y": y[t, i], "x1": x1[t, i], "x2": x2[t, i], "t": t, "i": i})
    parts = [frame[["x1", "x2"]], pd.get_dummies(frame["i"], prefix="i", dtype=float)]
    if months_too:
        parts.append(pd.get_dummies(frame["t"], prefix="t", dtype=float).iloc[:, 1:])
    model = sm.OLS(frame["y"], pd.concat(parts, axis=1))
    if lag == 0:
        return model.fit(cov_type="cluster", cov_kwds={"groups": frame["t"], "use_correction": False})
    return model.fit(cov_type="nw-groupsum", cov_kwds={"time": frame["t"].to_numpy(), "maxlags": lag, "use_correction": False})


@pytest.mark.parametrize("months_too", [False, True])
@pytest.mark.parametrize("lag", [0, 3])
def test_matches_statsmodels(table, months_too, lag):
    y, x1, x2 = table
    mine, expected = panel.fixed_effects(y, [x1, x2], months=months_too, lag=lag), reference(table, months_too, lag)
    for test, name in zip(mine.tests, ["x1", "x2"]):
        assert test.estimate == pytest.approx(expected.params[name], rel=1e-8)
        assert test.std_error == pytest.approx(expected.bse[name], rel=1e-6)


def test_combination_uses_the_covariance(table):
    y, x1, x2 = table
    fit = panel.fixed_effects(y, [x1, x2], lag=0)
    expected = reference(table, False, 0).t_test("x1 - x2 = 0")
    test = fit.combination([1, -1])
    assert test.estimate == pytest.approx(expected.effect[0], rel=1e-8)
    assert test.std_error == pytest.approx(expected.sd[0, 0], rel=1e-6)


def test_empty_months_change_nothing(table):
    y, x1, x2 = table
    gap = np.full((5, y.shape[1]), np.nan)
    longer = panel.fixed_effects(np.vstack([gap, y]), [np.vstack([gap, x1]), np.vstack([gap, x2])], lag=2)
    assert longer.tests == panel.fixed_effects(y, [x1, x2], lag=2).tests
