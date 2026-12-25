"""The statistics must agree with outside references: closed forms, statsmodels, published tables, known truths."""

import math

import numpy as np
import pytest
import statsmodels.api as sm
from scipy.signal import lfilter
from statsmodels.stats.multitest import multipletests

from paperlab import stats


@pytest.fixture
def rng():
    return np.random.default_rng(7)


def persistent(rng, n, rho=0.4):
    return lfilter([1.0], [1.0, -rho], rng.standard_normal(n))


def test_the_long_run_variance_follows_the_formula_of_the_article(rng):
    """Sum over the first B cosines, written out term by term."""
    x = persistent(rng, 97)
    n, terms = len(x), stats.cosine_terms(97)
    assert terms == int(0.4 * 97 ** (2 / 3)) == 8
    t = np.arange(1, n + 1)
    sums = [math.sqrt(2 / n) * np.sum(np.cos(math.pi * j * (t - 0.5) / n) * x) for j in range(1, terms + 1)]
    assert stats.long_run_covariance(x[:, None])[0, 0] == pytest.approx(np.mean(np.square(sums)), rel=1e-10)


def test_regression_takes_the_larger_of_the_cosine_and_the_white_error(rng):
    x = np.column_stack([persistent(rng, 300, 0.8), rng.standard_normal(300)])
    y = 0.2 + x @ [0.5, -0.3] + persistent(rng, 300, 0.8)
    expected = sm.OLS(y, sm.add_constant(x)).fit(cov_type="HC3")
    pull = np.linalg.pinv(sm.add_constant(x))
    cosine = [math.sqrt(stats.long_run_covariance((row * expected.resid)[:, None])[0, 0] * 300) for row in pull]
    found = stats.regression(y, x)
    assert [f.estimate for f in found] == pytest.approx(list(expected.params), rel=1e-9)
    assert [f.std_error for f in found] == pytest.approx([max(a, b) for a, b in zip(cosine, expected.bse)], rel=1e-9)
    assert found[1].std_error > expected.bse[1] and found[2].std_error > cosine[2], "each of the two is the larger one once"
    assert all(f.freedom == stats.cosine_terms(300) for f in found)


def burst(rng, n):
    """A quiet series with a few weeks of excitement, like searches for a word or fear of default."""
    middle = rng.integers(n // 5, n - n // 5)
    return np.exp(0.5 * rng.standard_normal(n) + 2.5 * np.exp(-0.5 * ((np.arange(n) - middle) / (0.02 * n)) ** 2))


def test_a_burst_does_not_make_a_slope_or_a_ratio_look_certain():
    """The cosine error alone gives false alarms in 40 to 60 percent of these cases."""
    rng, runs, slopes, ratios = np.random.default_rng(3), 1500, 0, 0
    for _ in range(runs):
        x = burst(rng, 200)
        noise = rng.standard_t(5, 200) * np.sqrt(x)
        low, high = stats.regression(noise, x)[1].interval()
        slopes += low > 0 or high < 0
        low, high = stats.ratio_test(x * (0.8 + 0.5 * rng.standard_normal(200)), x).interval()
        ratios += low > 0.8 or high < 0.8
    assert 0.01 < slopes / runs < 0.075 and 0.01 < ratios / runs < 0.075


def test_a_ratio_of_calm_series_agrees_with_the_delta_method(rng):
    bottom = 1.0 + 0.1 * rng.standard_normal(5000)
    top = 0.6 * bottom + 0.2 * rng.standard_normal(5000)
    test = stats.ratio_test(top, bottom)
    assert test.estimate == pytest.approx(0.6, abs=0.01) and test.std_error == pytest.approx(0.2 / math.sqrt(5000), rel=0.15)


@pytest.mark.parametrize("n,rho", [(12, 0.0), (24, 0.3), (60, 0.3), (300, 0.3)])
def test_five_percent_false_alarms_even_in_short_windows(n, rho):
    rng = np.random.default_rng(n)
    alarms = 0
    for _ in range(3000):
        x = lfilter([1.0], [1.0, -rho], rng.standard_t(5, n + 30))[30:]
        low, high = stats.mean_test(x).interval()
        alarms += low > 0 or high < 0
    assert 0.035 < alarms / 3000 < 0.065


def test_quantiles_and_p_values():
    normal, short = stats.make_test(1.96, 1.0, 100), stats.make_test(1.96, 1.0, 12, freedom=2)
    assert normal.interval()[0] == pytest.approx(0.0, abs=1e-4) and short.interval()[0] < -2.0
    assert stats.p_two_sided(normal) == pytest.approx(0.05, abs=1e-4)
    assert stats.p_one_sided(normal.scaled(-1.0)) == pytest.approx(0.975, abs=1e-4)
    assert stats.p_one_sided(short) == pytest.approx(0.0945, abs=1e-3)
    assert short.shifted(1.0).freedom == 2


def test_sharpe_error_covers_the_truth(rng):
    truth, inside = 0.1, 0
    for _ in range(800):
        low, high = stats.sharpe_test(truth + rng.standard_normal(400)).interval()
        inside += low < truth < high
    assert 0.92 < inside / 800 < 0.98


def test_sharpe_difference_is_zero_for_the_same_strategy(rng):
    x = rng.standard_normal(500) + 0.1
    assert stats.sharpe_difference(x, 3.0 * x).estimate == pytest.approx(0.0, abs=1e-12)


def test_the_difference_of_two_windows_has_welch_degrees_of_freedom():
    a, b = stats.make_test(1.0, 0.1, 50, 10), stats.make_test(0.4, 0.3, 50, 5)
    gap = stats.difference(a, b)
    assert gap.estimate == pytest.approx(0.6) and gap.std_error == pytest.approx(math.hypot(0.1, 0.3))
    assert gap.freedom == pytest.approx((0.01 + 0.09) ** 2 / (0.01**2 / 10 + 0.09**2 / 5))
    assert math.isinf(stats.difference(stats.make_test(1, 1, 5), stats.make_test(1, 1, 5)).freedom)


def test_fieller_interval_against_simulation():
    """The interval holds the true ratio 95 percent of the time."""
    rng, inside, draws = np.random.default_rng(2), 0, 2000
    for _ in range(draws):
        a, b = stats.mean_test(0.5 + 4.0 * rng.standard_normal(180)), stats.mean_test(1.0 + 3.0 * rng.standard_normal(240))
        interval = stats.ratio_interval(a, b)
        inside += interval is None or interval[0] < 0.5 < interval[1]
    assert 0.93 < inside / draws < 0.97


def test_fieller_needs_a_significant_denominator():
    assert stats.ratio_interval(stats.make_test(1, 0.1, 9), stats.make_test(1, 0.6, 9)) is None
    assert stats.ratio_interval(stats.make_test(1, 0.1, 9), stats.make_test(0, 0.6, 9)) is None
    low, high = stats.ratio_interval(stats.make_test(0.5, 1e-9, 9), stats.make_test(1, 1e-9, 9))
    assert low == pytest.approx(0.5) and high == pytest.approx(0.5)


def test_power_and_detectable_effect_agree():
    test = stats.make_test(0.1, 0.2, 100)
    effect = stats.detectable_effect(test, chance=0.8)
    assert effect == pytest.approx(0.2 * (1.959964 + 0.841621), rel=1e-5)
    assert stats.power(effect, test) == pytest.approx(0.8, abs=1e-9)
    assert stats.power(0.0, test) == pytest.approx(0.025, abs=1e-9)
    assert stats.power(effect, stats.make_test(0.1, 0.2, 100, freedom=5)) < 0.7


def test_power_with_few_degrees_of_freedom_against_simulation(rng):
    """Not a shifted t: with three degrees of freedom that gives 5 percent instead of 20."""
    test = stats.make_test(0.0, 1.0, 24, freedom=3)
    t = (1.56 + rng.standard_normal(200_000)) / np.sqrt(rng.chisquare(3, 200_000) / 3)
    assert stats.power(1.56, test) == pytest.approx(np.mean(t > stats.quantile(0.975, 3)), abs=0.004)
    assert stats.power(stats.detectable_effect(test), test) == pytest.approx(0.8, abs=1e-6)


def test_break_is_found_where_it_was_put_also_late_in_a_long_sample(rng):
    x = np.r_[rng.normal(1.0, 1.0, 300), rng.normal(0.0, 1.0, 200)]
    found = stats.break_test(x)
    assert abs(found.position - 300) < 15 and found.p < 0.01 and found.before > found.after
    late = stats.break_test(np.r_[rng.normal(1.0, 1.0, 1050), rng.normal(0.0, 1.0, 150)])
    assert abs(late.position - 1050) < 25 and late.searched == (60, 1140)


def test_the_break_table_agrees_with_andrews():
    """Andrews (2003): 7.12, 8.68 and 12.16 for 10, 5 and 1 percent with 15 percent trimming."""
    table = dict(zip(stats._BREAK_P, stats._BREAK_Q[0.15]))
    assert [table[p] for p in (0.1, 0.05, 0.01)] == pytest.approx([7.12, 8.68, 12.16], rel=0.015)


def test_break_false_alarm_rate(rng):
    alarms = np.mean([stats.break_test(rng.standard_normal(240), candidates=60).p < 0.05 for _ in range(400)])
    assert 0.02 < alarms < 0.09
    assert stats.break_test(rng.standard_normal(100)) is None


def test_multiple_testing_matches_statsmodels(rng):
    p = list(rng.uniform(0, 0.2, 25) ** 2)
    assert stats.holm(p) == pytest.approx(list(multipletests(p, method="holm")[1]))
    assert stats.benjamini_hochberg(p) == pytest.approx(list(multipletests(p, method="fdr_bh")[1]))
    assert stats.holm([math.nan, 0.01]) == [1.0, 0.02]
