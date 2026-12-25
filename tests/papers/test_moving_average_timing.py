"""The estimators of papers/moving-average-timing on made-up data with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import stats
from paperlab.study import Study

rule = Study("moving-average-timing").module("replicate")


def months(n: int) -> pd.DatetimeIndex:
    return pd.date_range("1950-01-31", periods=n, freq="ME")


def test_the_signal_uses_nothing_from_its_own_month():
    rng = np.random.default_rng(1)
    returns = pd.Series(rng.normal(0.005, 0.05, 200), months(200))
    held = rule.invested(returns, 10)
    changed = returns.copy()
    changed.iloc[150:] += 0.3
    pd.testing.assert_series_equal(held.iloc[:141], rule.invested(changed, 10).iloc[:141])  # the first signal is for month 11
    assert held.index[0] == returns.index[10]
    level = (1.0 + returns).cumprod()
    assert held.loc[returns.index[60]] == float(level.iloc[59] > level.iloc[50:60].mean())


def test_a_bond_whose_yield_stays_earns_its_yield():
    returns = rule.bond_returns(pd.Series(0.06, months(5))).dropna()
    assert returns.to_numpy() == pytest.approx(1.03 ** (1.0 / 6.0) - 1.0)


def test_a_bond_loses_about_its_duration_times_the_rise():
    jump = rule.bond_returns(pd.Series([0.05, 0.051], months(2))).iloc[-1]
    assert jump == pytest.approx(0.00413 - 0.001 * 7.7, abs=2e-4)


def test_the_volatility_saved_is_the_one_put_in():
    rng = np.random.default_rng(2)
    n, share, inside, outside, mean = 400_000, 0.7, 4.0, 7.0, 0.5
    held = (rng.random(n) < share).astype(float)
    market = mean + rng.normal(size=n) * np.where(held == 1.0, inside, outside)
    variance = share * inside**2 + (1 - share) * outside**2
    between = share * (1 - share) * mean**2
    truth = 100.0 * (np.sqrt(share * variance + between) - np.sqrt(share * inside**2 + between)) / np.sqrt(variance)
    found = rule.calmer_test([(market, held)])
    assert found.estimate == pytest.approx(truth, abs=0.2)


@pytest.mark.parametrize("n", [240, 1272])
def test_false_alarms_when_the_signal_knows_nothing(n):
    """
    The rule itself, run on returns whose storms do not follow falls: about 5 in 100 intervals may exclude zero.

    The average gain is zero here. With a gain the rule is really out more often in storms, because only then do prices
    fall below their average by luck; the table ``no_skill`` of the study shows how much that saves.
    """
    rng, alarms, runs = np.random.default_rng(3), 0, 72_000 // n
    for _ in range(runs):
        returns = pd.Series(rule.made_up_market(rng, n + 10, 0.0, 0.045), months(n + 10))
        frame = rule.timed(returns, pd.Series(0.0, returns.index), 10)
        low, high = rule.calmer_test([(frame["market"].to_numpy(), frame["held"].to_numpy())]).interval()
        alarms += low > 0 or high < 0
    assert 0.01 <= alarms / runs <= 0.10


def test_two_equal_assets_give_the_answer_of_one():
    rng = np.random.default_rng(4)
    pair = (rng.normal(0.5, 4.0, 300), (rng.random(300) < 0.7).astype(float))
    one, two = rule.calmer_test([pair]), rule.calmer_test([pair, pair])
    assert (one.estimate, one.std_error) == pytest.approx((two.estimate, two.std_error))
    assert rule.calmer_test([(pair[0], np.ones(300))]) is None


def test_break_even_cost_makes_the_two_equal():
    rng = np.random.default_rng(5)
    returns = pd.Series(rng.normal(0.006, 0.03, 600) + 0.01 * np.sign(np.sin(np.arange(600) / 12.0)), months(600))
    frame = rule.timed(returns, pd.Series(0.0, returns.index), 10)
    cost = rule.break_even(frame) / 100.0
    net = frame["held"] * frame["market"] - cost * frame["moved"]
    assert stats.sharpe(net) == pytest.approx(stats.sharpe(frame["market"]), abs=1e-9)


def test_random_times_do_not_beat_a_rule_that_knows_the_future():
    rng = np.random.default_rng(6)
    wealth = 1.0 + rng.normal(0.005, 0.04, (1, 240))
    hold, perfect = rule.measures(np.vstack([wealth, np.maximum(wealth, 1.0)]))
    assert perfect[0] > hold[0] and perfect[3] == perfect[4] == 0.0
    assert hold[3] == pytest.approx(100.0 * min((wealth[0].cumprod() / np.maximum.accumulate(np.r_[1.0, wealth[0].cumprod()])[1:]) - 1.0))
