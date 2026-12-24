"""The language of the formulas and the portfolios made from them, on expressions and prices with known answers."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

FILE = Path(__file__).resolve().parents[2] / "papers" / "formulaic-alphas" / "replicate.py"
spec = importlib.util.spec_from_file_location("formulaic_alphas", FILE)
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)
formulas = code.formulas


@pytest.fixture
def market():
    rng = np.random.default_rng(3)
    close = 50.0 * np.exp(np.cumsum(rng.normal(0.0, 0.03, (80, 12)), axis=0))
    start = np.vstack([close[:1], close[:-1]])
    fields = {"open": start, "close": close, "high": np.maximum(start, close) * 1.01, "low": np.minimum(start, close) * 0.99,
              "volume": np.exp(rng.normal(10.0, 1.0, close.shape))}
    fields["vwap"] = (fields["high"] + fields["low"] + close) / 3.0
    return formulas.Market(fields)


def value(market, text):
    return market.value(formulas.parse(text))


@pytest.mark.parametrize("text, expected", [
    ("1 + 2 * 3", 7.0), ("(1 + 2) * 3", 9.0), ("-1 * 2 ^ 2", -4.0), ("2 ^ 3 ^ 1", 8.0), ("8 / 4 / 2", 1.0), ("5 - 2 - 1", 2.0),
    ("1 < 2 ? 3 : 4", 3.0), ("(2 < 1) || (1 == 1) ? 5 : 6", 5.0), ("2 < 1 ? 5 : 1 < 0 ? 6 : 7", 7.0), (".5 + 1.", 1.5), ("3 - -1", 4.0)])
def test_arithmetic_is_read_as_usual(market, text, expected):
    assert float(value(market, text)) == expected


@pytest.mark.parametrize("text", ["1 +", "rank(close", "close (open", "a & b", "(1) 2", "? 1 : 2"])
def test_nonsense_is_refused(text):
    with pytest.raises((ValueError, IndexError)):
        formulas.parse(text)


@pytest.mark.parametrize("text", ["closeopen", "median(close, 3)", "rank(returns * cap)"])
def test_unknown_names_stop_the_program(market, text):
    with pytest.raises(KeyError):
        value(market, text)


def test_windows_agree_with_pandas(market):
    close, volume = pd.DataFrame(market.fields["close"]), pd.DataFrame(market.fields["volume"])
    same = {
        "sum(close, 7.9)": close.rolling(7).sum(), "stddev(volume, 5)": volume.rolling(5).std(), "delta(close, 3)": close.diff(3),
        "ts_min(close, 4)": close.rolling(4).min(), "max(close, 6)": close.rolling(6).max(), "Ts_Rank(volume, 10)": volume.rolling(10).rank(pct=True),
        "correlation(close, volume, 10)": close.rolling(10).corr(volume), "covariance(close, volume, 5)": close.rolling(5).cov(volume),
        "product(close / 50, 3)": (close / 50.0).rolling(3).apply(np.prod), "adv20": volume.rolling(20).mean(),
        "delay(rank(close), 2)": close.rank(axis=1, pct=True).shift(2), "returns": close.pct_change(),
        "decay_linear(close, 3)": (3.0 * close + 2.0 * close.shift(1) + close.shift(2)) / 6.0,
        "ts_argmax(close, 5)": close.rolling(5).apply(lambda x: 4 - np.argmax(x.to_numpy())),
    }
    for text, wanted in same.items():
        np.testing.assert_allclose(value(market, text), wanted.to_numpy(), rtol=1e-8, atol=1e-10, err_msg=text)


def test_min_and_max_of_two_series_are_taken_day_by_day(market):
    np.testing.assert_allclose(value(market, "min(open, close)"), np.minimum(market.fields["open"], market.fields["close"]))


def test_what_stands_still_is_related_to_nothing_and_a_gap_stays_a_gap(market):
    market.fields["low"][:, 0] = 5.0
    market.fields["volume"][40, 1] = np.nan
    found = value(market, "correlation(low, volume, 5)")
    assert (found[10:, 0] == 0.0).all() and np.isnan(found[40:45, 1]).all() and np.isfinite(found[45:, 1]).all() and np.isfinite(found[39, 1])


def test_a_division_by_zero_does_not_spoil_later_days(market):
    market.fields["open"][30, 2] = 0.0
    found = value(market, "sum(close / open, 5) + correlation(1 / open, close, 5)")
    assert np.isnan(found[30:35, 2]).all() and np.isfinite(found[35:, 2]).all() and np.isfinite(found[29, 2])


def test_what_is_equal_on_paper_is_not_put_in_order_by_rounding(market):
    market.fields["low"][:, :5] = np.array([1.1, 2.3, 3.7, 0.7, 9.9])  # five coins that stand still have a covariance of exactly zero
    assert (value(market, "covariance(low, close, 5)")[10:, :5] == 0.0).all()
    assert (value(market, "(rank(close) + 0.2) - (0.2 + rank(close))") == 0.0).all()
    assert (value(market, "0.1 + 0.2 < 0.3 * close / close") == 0.0).all() and (value(market, "0.1 + 0.2 == 0.3 * close / close") == 1.0).all()
    np.testing.assert_allclose(value(market, "ts_rank(1.1 * open / open * 3 - 0.3, 5)")[4:], 0.6)  # five equal days


def test_a_coin_that_lost_almost_everything_keeps_its_correlations(market):
    """Its early prices must not drown the moves of today."""
    price = market.fields["close"][:, 0]
    wanted = pd.Series(price[40:]).rolling(5).corr(pd.Series(market.fields["volume"][40:, 0]))[4:]
    price[40:] *= 1e-7
    np.testing.assert_allclose(value(market, "correlation(close, volume, 5)")[44:, 0], wanted, rtol=1e-4, atol=1e-5)


def test_the_largest_power_stays_the_largest(market):
    found = value(market, "signedpower(0.05 * close / close, 0 - 1000)")
    assert (found > 1e299).all()


def test_sums_over_the_contracts(market):
    x = value(market, "scale(indneutralize(close, IndClass.sector))")
    np.testing.assert_allclose(x.sum(axis=1), 0.0, atol=1e-9)
    np.testing.assert_allclose(np.abs(x).sum(axis=1), 1.0, rtol=1e-9)
    np.testing.assert_allclose(np.abs(value(market, "scale(close, 3)")).sum(axis=1), 3.0, rtol=1e-9)


def test_comparisons_without_a_value_have_none(market):
    found = value(market, "(delay(close, 3) < close) ? 1 : -1")
    assert np.isnan(found[:3]).all() and set(np.unique(found[3:])) == {-1.0, 1.0}


def test_no_formula_uses_a_later_day(market):
    """Cutting the last days off must not change what came before, whatever the operator."""
    texts = ["rank(correlation(rank(close), volume, 6))", "decay_linear(ts_rank(vwap, 5), 4.7)", "scale(ts_argmax(high, 9)) - indneutralize(adv5, x)",
             "stddev(returns, 20) + sum(delta(low, 2), 3)", "product(rank(open), 3) ^ rank(volume)"]
    cut = formulas.Market({k: v[:50] for k, v in market.fields.items() if k != "returns"})
    for text in texts:
        np.testing.assert_allclose(value(market, text)[:50], value(cut, text), rtol=1e-9, atol=1e-12, err_msg=text)


# ------------------------------------------------------------------ the portfolios


def test_a_portfolio_is_neutral_and_needs_ten_contracts():
    days = pd.date_range("2020-01-01", periods=2)
    signal = pd.DataFrame(np.vstack([np.arange(12.0), np.r_[np.arange(8.0), [np.nan] * 4]]), days)
    member = pd.DataFrame(True, days, signal.columns)
    found = code.portfolio(signal, member)
    assert np.isclose(found.iloc[0].sum(), 0.0) and np.isclose(found.iloc[0].abs().sum(), 1.0) and (found.iloc[1] == 0.0).all()
    assert found.iloc[0].is_monotonic_increasing


def test_the_short_way_to_the_profits_is_the_long_one():
    """With a contract that starts late, one that stops, and one day without a trade."""
    rng, days = np.random.default_rng(4), pd.date_range("2020-01-01", periods=40)
    table = lambda x: pd.DataFrame(x, days).add_prefix("C")
    price = table(np.exp(np.cumsum(rng.normal(0.0, 0.05, (40, 14)), axis=0)))
    price.iloc[:10, 0], price.iloc[30:, 1], price.iloc[20, 2] = np.nan, np.nan, np.nan
    b = code.board.Board(*[None] * 7, paid=table(rng.normal(0.0, 0.001, (40, 14))).where(price.notna()), tick=price * 0.0, later={5: price})
    member = price.notna() & (np.arange(40) >= 3)[:, None]
    weights = code.portfolio(table(rng.normal(size=(40, 14))), member)
    wanted = code.result(weights, b, price.notna() * 5.0)["earned"]
    pd.testing.assert_series_equal(code.earned_by(weights, code.gains(b, member)), wanted, check_names=False)
    assert wanted.index[0] == days[1] and wanted.isna().sum() == 3 and wanted.iloc[3:].abs().min() > 0.0


def test_average_sharpe_and_its_error():
    """Forty strategies that share half of their variance: the error must count that."""
    rng, true, found, errors = np.random.default_rng(5), 0.05, [], []
    for _ in range(200):
        x = true + np.sqrt(0.5) * rng.standard_normal((800, 1)) + np.sqrt(0.5) * rng.standard_normal((800, 40))
        test = code.average_sharpe(pd.DataFrame(x), np.ones(800, bool))
        found.append(test.estimate)
        errors.append(test.std_error)
    assert abs(np.mean(found) - true * np.sqrt(365.0)) < 0.15 and 0.85 < np.mean(errors) / np.std(found) < 1.15


def test_average_correlation_and_its_error():
    rng, found, errors = np.random.default_rng(6), [], []
    for _ in range(200):
        x = np.sqrt(0.3) * rng.standard_normal((500, 1)) + np.sqrt(0.7) * rng.standard_normal((500, 20))
        test = code.unshared(pd.DataFrame(x), np.ones(500, bool))
        found.append(test.estimate)
        errors.append(test.std_error)
    assert abs(np.mean(found) - 70.0) < 1.0 and 0.85 < np.mean(errors) / np.std(found) < 1.15


def test_a_falling_sharpe_ratio_is_seen_and_late_starters_are_no_problem():
    rng = np.random.default_rng(7)
    days = 1460
    x = 0.01 * (np.linspace(0.15, 0.0, days)[:, None] + rng.standard_normal((days, 30)))  # from 2.9 a year to 0 in four years
    x[:400, :5] = np.nan
    found = code.change_of_sharpe(pd.DataFrame(x), np.ones(days, bool))
    assert -1.0 < found.estimate < -0.45 and found.t < -3.0
    assert code.change_of_sharpe(pd.DataFrame(x[:100]), np.ones(100, bool)) is None


def test_the_best_are_chosen_from_finished_days_only():
    days = pd.date_range("2020-12-20", "2021-02-10")
    kept = pd.DataFrame({1: 0.0, 2: 0.001}, days[1:])
    kept.loc["2021-01-01", 1] = 100.0  # ends five minutes into the first of January, when the choice is made
    chosen = pd.DataFrame(code.best(kept, days, {"past": 5, "number": 1}), days, [1, 2])
    assert (chosen.loc[:"2020-12-31"] == 0.0).all().all() and (chosen.loc["2021-01-01":"2021-01-31", 2] == 1.0).all()
    kept.loc["2020-12-31", 1] = 100.0
    assert (pd.DataFrame(code.best(kept, days, {"past": 5, "number": 1}), days, [1, 2]).loc["2021-01-01":"2021-01-31", 1] == 1.0).all()


def test_all_formulas_are_found_in_the_article():
    if not list((FILE.parents[2] / "data" / "raw" / "arxiv.org").glob("*1601.00991v3")):
        pytest.skip("the article is not on this disk")
    trees = formulas.formulas()
    used = set().union(*(formulas.names(tree) for tree in trees.values()))
    assert len(trees) == 101 and [n for n, tree in trees.items() if "cap" in formulas.names(tree)] == [56]
    assert sum("indneutralize" in formulas.names(tree) for tree in trees.values()) == 18 and {"adv180", "ts_argmin", "signedpower"} <= used
