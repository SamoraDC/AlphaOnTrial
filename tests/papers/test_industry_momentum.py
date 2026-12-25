"""Rankings, holding, costs and the split of the industry momentum study, on made-up returns whose answers are known."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab import stats

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "industry-momentum"
spec = importlib.util.spec_from_file_location("industry_momentum", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)


def frame(values: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame(values, index=pd.date_range("1950-01-31", periods=len(values), freq="ME"))


def test_steady_industries_give_the_difference_of_their_returns():
    steady = np.tile(np.arange(17) / 1000.0, (40, 1))  # industry 16 always rises most
    held = code.momentum(frame(steady), 6, 6, 3)
    assert held.returns.index[0] == pd.Timestamp("1950-12-31")  # six months to rank the first time, six rankings to hold
    np.testing.assert_allclose(held.returns, 0.015 - 0.001)
    best, middle, worst = code.ranked(steady, 6, 3)
    assert [list(np.flatnonzero(side[20])) for side in (best, middle, worst)] == [[14, 15, 16], [7, 8, 9], [0, 1, 2]]


def test_a_month_is_ranked_only_with_months_before_it():
    rng = np.random.default_rng(1)
    returns = rng.normal(0.01, 0.05, (60, 17))
    changed = returns.copy()
    changed[40:] = rng.normal(0.0, 0.2, (20, 17))
    first, second = (code.momentum(frame(r), 6, 6, 3).returns for r in (returns, changed))
    pd.testing.assert_series_equal(first[:29], second[:29])  # months 11 to 39
    best, _, worst = code.ranked(returns, 6, 3)
    assert first.iloc[-1] == pytest.approx((best - worst)[53:59].mean(axis=0) @ returns[59])


def test_turnover_counts_every_dollar_bought_and_sold():
    flip = np.zeros((30, 4))
    flip[::2, 0], flip[1::2, 1] = 0.1, 0.1  # the best industry changes every month
    flip[::2, 3], flip[1::2, 2] = -0.1, -0.1
    held = code.momentum(frame(flip), 1, 1, 1)
    assert held.turnover.iloc[0] == pytest.approx(2.0)  # one dollar bought and one sold short, from nothing
    assert held.turnover.iloc[1:].to_numpy() == pytest.approx(4.0)  # both sides are closed and opened anew


def test_an_industry_without_data_is_neither_ranked_nor_counted_as_zero():
    returns = np.tile(np.arange(5) / 1000.0, (12, 1))
    returns[:8, 4] = np.nan
    best, _, _ = code.ranked(returns, 6, 1)
    assert best[10, 3] == 1.0 and best[10, 4] == 0.0
    returns[9:, 3] = np.nan  # held and then gone: the month is unknown
    months = code.momentum(frame(returns), 6, 1, 1).returns.index
    assert pd.Timestamp("1950-10-31") not in months and pd.Timestamp("1950-11-30") in months


def test_the_spread_by_ranking_has_the_mean_of_the_spread_by_month():
    returns = np.random.default_rng(2).normal(0.0, 0.05, (4000, 10))
    best, _, worst = code.ranked(returns, 6, 3)
    months = code.hold(best - worst, frame(returns), 6).returns
    rankings = code.by_ranking(best - worst, returns, 6)
    assert np.nanmean(rankings) == pytest.approx(months.mean(), abs=2e-4)
    assert np.nanstd(rankings) < months.std()  # averaging over months hides risk


def test_the_explained_part_and_the_rest_add_up():
    rng = np.random.default_rng(3)
    x = rng.normal(0.5, 3.0, 5000)
    y = 0.2 + 0.6 * x + rng.normal(0.0, 2.0, 5000)
    part, rest = code.explained(y, x), stats.regression(y, x)[0]
    assert part.estimate + rest.estimate == pytest.approx(y.mean())
    assert part.estimate == pytest.approx(0.3, abs=4 * part.std_error) and rest.estimate == pytest.approx(0.2, abs=4 * rest.std_error)


def test_the_error_of_the_explained_part_is_right():
    rng = np.random.default_rng(4)
    draws = []
    for _ in range(1500):  # nothing to explain: industry momentum earns nothing on average
        x = 3.5 * rng.standard_t(5, 385) / np.sqrt(5.0 / 3.0)
        draws.append(code.explained(0.7 + 0.7 * x + rng.normal(0.0, 3.0, 385), x))
    low, high = np.array([d.interval() for d in draws]).T
    assert 0.03 < np.mean((low > 0) | (high < 0)) < 0.075
    assert np.mean([d.std_error for d in draws]) == pytest.approx(np.std([d.estimate for d in draws]), rel=0.1)


def test_profit_is_the_part_between_industries_plus_the_part_within():
    """The first theorem of IndustryMomentum.lean, in numbers."""
    rng = np.random.default_rng(5)
    industry, x, y = rng.integers(0, 7, 200), rng.normal(size=200), rng.normal(size=200)
    mean = lambda v: pd.Series(v).groupby(industry).transform("mean").to_numpy()
    whole = np.mean((x - x.mean()) * (y - y.mean()))
    between, within = np.mean((mean(x) - x.mean()) * (mean(y) - y.mean())), np.mean((x - mean(x)) * (y - mean(y)))
    assert whole == pytest.approx(between + within)


def test_the_strategy_is_matched_with_portfolios_of_the_same_month(monkeypatch):
    months = pd.date_range("1950-01-31", periods=600, freq="ME")
    rng = np.random.default_rng(6)
    own = pd.Series(rng.normal(0.003, 0.03, 599), months[1:])
    factors = pd.DataFrame(rng.normal(0.005, 0.03, (600, 5)), months, ["Mkt-RF", "SMB", "HML", "RF", "Mom"])
    own += 0.7 * factors["Mom"][1:]
    monkeypatch.setattr(code, "strategy", lambda study: code.Portfolio(own, own))
    monkeypatch.setattr(code, "sorts", lambda study, name, limits: pd.DataFrame({code.STOCKS: 2.0 * factors["Mom"][:-1], code.INDUSTRIES: 0.0}))
    monkeypatch.setattr(code.library, "french", lambda name: factors[["Mom"]] if "Momentum" in name else factors.drop(columns="Mom"))
    study = type("Made up", (), {"visible": staticmethod(lambda table: table), "limits": (None, None)})
    priced, pair = code.strategy_and_factors(study), code.stocks_and_strategy(study)
    assert (len(priced), len(pair)) == (599, 598)  # only months that both have
    found = stats.regression(priced[code.INDUSTRIES], priced[code.FACTORS].to_numpy())
    assert found[0].estimate == pytest.approx(0.3, abs=0.5) and found[4].estimate == pytest.approx(0.7, abs=0.15)
    assert np.corrcoef(pair.T)[0, 1] > 0.4
