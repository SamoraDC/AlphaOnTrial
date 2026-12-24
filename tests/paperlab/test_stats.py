"""The statistics must agree with outside references: statsmodels, published tables, known truths."""

import math

import numpy as np
import pytest
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

from paperlab import stats


@pytest.fixture
def rng():
    return np.random.default_rng(7)


def persistent(rng, n, rho=0.4):
    shocks = rng.standard_normal(n)
    x = np.empty(n)
    x[0] = shocks[0]
    for i in range(1, n):
        x[i] = rho * x[i - 1] + shocks[i]
    return x


@pytest.mark.parametrize("n", [60, 333, 1200])
def test_mean_and_regression_match_statsmodels(rng, n):
    x = np.column_stack([persistent(rng, n), rng.standard_normal(n)])
    y = 0.2 + x @ [0.5, -0.3] + persistent(rng, n)
    lag = stats.newey_west_lag(n)
    hac = dict(cov_type="HAC", cov_kwds={"maxlags": lag, "use_correction": False})
    expected = sm.OLS(y, sm.add_constant(x)).fit(**hac)
    for mine, estimate, error in zip(stats.regression(y, x), expected.params, expected.bse):
        assert mine.estimate == pytest.approx(estimate, rel=1e-9)
        assert mine.std_error == pytest.approx(error, rel=1e-9)
    alone = sm.OLS(y, np.ones(n)).fit(**hac)
    assert stats.mean_test(y).std_error == pytest.approx(alone.bse[0], rel=1e-9)
    assert stats.mean_test(y).t == pytest.approx(alone.tvalues[0], rel=1e-9)


def test_lag_rule():
    assert [stats.newey_west_lag(n) for n in (100, 240, 1200)] == [4, 4, 6]


def test_interval_and_p_values():
    test = stats.make_test(1.96, 1.0, 100)
    assert test.interval()[0] == pytest.approx(0.0, abs=1e-4)
    assert stats.p_two_sided(test.t) == pytest.approx(0.05, abs=1e-4)
    assert stats.p_one_sided(-test.t) == pytest.approx(0.975, abs=1e-4)


def test_sharpe_error_covers_the_truth(rng):
    truth, inside = 0.1, 0
    for _ in range(600):
        test = stats.sharpe_test(truth + rng.standard_normal(400))
        low, high = test.interval()
        inside += low < truth < high
    assert 0.92 < inside / 600 < 0.98


def test_sharpe_difference_is_zero_for_the_same_strategy(rng):
    x = rng.standard_normal(500) + 0.1
    assert stats.sharpe_difference(x, 3.0 * x).estimate == pytest.approx(0.0, abs=1e-12)


def test_fieller_interval_against_simulation(rng):
    """The interval holds the true ratio 95 percent of the time, unlike a naive one near zero."""
    top, bottom, inside = 0.5, 1.0, 0
    draws = 4000
    for _ in range(draws):
        a = stats.make_test(rng.normal(top, 0.3), 0.3, 1)
        b = stats.make_test(rng.normal(bottom, 0.2), 0.2, 1)
        interval = stats.ratio_interval(a, b)
        inside += interval is not None and interval[0] < top / bottom < interval[1]
    assert 0.935 < inside / draws < 0.965


def test_fieller_needs_a_significant_denominator():
    assert stats.ratio_interval(stats.make_test(1, 0.1, 9), stats.make_test(1, 0.6, 9)) is None
    low, high = stats.ratio_interval(stats.make_test(0.5, 1e-9, 9), stats.make_test(1, 1e-9, 9))
    assert low == pytest.approx(0.5) and high == pytest.approx(0.5)


def test_power_and_detectable_effect_agree():
    effect = stats.detectable_effect(0.2, chance=0.8)
    assert effect == pytest.approx(0.2 * (1.959964 + 0.841621), rel=1e-5)
    assert stats.power(effect, 0.2) == pytest.approx(0.8, abs=1e-9)
    assert stats.power(0.0, 0.2) == pytest.approx(0.025, abs=1e-9)


def test_break_is_found_where_it_was_put(rng):
    x = np.r_[rng.normal(1.0, 1.0, 300), rng.normal(0.0, 1.0, 200)]
    found = stats.break_test(x)
    assert abs(found.position - 300) < 15 and found.p < 0.01
    assert found.before > found.after


def test_break_false_alarm_rate(rng):
    """About 5 percent on data without a break; the correction for autocorrelation adds a little."""
    alarms = np.mean([stats.break_test(rng.standard_normal(240), candidates=60).p < 0.05 for _ in range(400)])
    assert 0.02 < alarms < 0.10


def test_multiple_testing_matches_statsmodels(rng):
    p = list(rng.uniform(0, 0.2, 25) ** 2)
    assert stats.holm(p) == pytest.approx(list(multipletests(p, method="holm")[1]))
    assert stats.benjamini_hochberg(p) == pytest.approx(list(multipletests(p, method="fdr_bh")[1]))
    assert stats.holm([math.nan, 0.01]) == [1.0, 0.02]
