"""The board of many contracts: what is known when, who takes part, and the accounting of a portfolio step by step."""

import numpy as np
import pandas as pd
import pytest

from paperlab import board


def candles_of(start: str, count: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    close = (50.0 + np.cumsum(rng.choice([-0.05, 0.0, 0.05], count))).round(2)
    first = np.r_[50.0, close[:-1]]
    value = np.where(rng.random(count) < 0.1, 0.0, rng.integers(1, 99, count)).astype(float)
    return pd.DataFrame({"open": first, "high": np.maximum(first, close) + 0.05, "low": np.minimum(first, close) - 0.05, "close": close,
                         "volume": value / close, "value": value, "bought": value / 2}, index=pd.date_range(start, periods=count, freq="5min"))


def test_a_step_holds_only_candles_that_ended_by_its_label():
    frame = candles_of("2021-01-01", 300, 1)
    rate = pd.Series([0.001, 0.002], index=pd.to_datetime(["2021-01-01 08:00", "2021-01-01 16:00"]))
    out = board.steps(frame, rate, "1h", (5, 60))
    for label, row in out.iterrows():
        own = frame[(frame.index + board.FIVE > label - pd.Timedelta(hours=1)) & (frame.index + board.FIVE <= label)]
        assert (row["open"], row["high"], row["low"], row["close"]) == (own["open"].iloc[0], own["high"].max(), own["low"].min(), own["close"].iloc[-1])
        assert np.isclose(row["value"], own["value"].sum()) and row["paid"] == {8: 0.001, 16: 0.002}.get(label.hour, 0.0) * (label.day == 1)
        after = frame[frame.index + board.FIVE <= label + board.FIVE]
        assert row["later_5"] == after["close"].iloc[-1]
    assert out.index[0] == pd.Timestamp("2021-01-01 01:00") and out["tick"].isna().all()  # the first month is not over


def test_the_price_step_is_that_of_the_month_before():
    close = pd.Series([1.00, 1.05, 1.15, 1.15, 1.10, 1.11, 1.13], index=pd.to_datetime(
        ["2021-01-03", "2021-01-09", "2021-01-20", "2021-02-01", "2021-02-03", "2021-02-10", "2021-03-02"]))
    ticks = board._tick(close)
    assert np.isclose(ticks["2021-02-01"], 0.05) and np.isclose(ticks["2021-03-01"], 0.01)


@pytest.fixture
def small():
    rng, index = np.random.default_rng(3), pd.date_range("2021-01-01", periods=80, freq="D")
    names = [f"C{i}" for i in range(14)]
    price = pd.DataFrame(np.exp(np.cumsum(rng.normal(0, 0.03, (80, 14)), axis=0)) * 10, index=index, columns=names)
    value = pd.DataFrame(rng.uniform(1, 2, (80, 14)) * np.arange(1, 15), index=index, columns=names)
    price.iloc[50:, 3], value.iloc[50:, 3] = np.nan, np.nan  # delisted
    price.iloc[:40, 5], value.iloc[:40, 5] = np.nan, np.nan  # listed late
    empty = price * 0 + 1.0
    paid = pd.DataFrame(rng.normal(0, 1e-3, (80, 14)), index=index, columns=names).where(price.notna())
    return board.Board(price, price, price, price, value, value, value / 2, paid, empty * 1e-4, {5: price})


def test_the_universe_uses_the_past_only(small):
    member = board.universe(small, top=5, days=10, age=20)
    changed = small._replace(value=small.value.copy())
    changed.value.iloc[60:] = np.random.default_rng(0).uniform(1, 99, (20, 14))
    assert member.iloc[:60].equals(board.universe(changed, top=5, days=10, age=20).iloc[:60])
    assert not member["C3"].iloc[50:].any() and not member["C5"].iloc[:59].any() and (member.iloc[20:].sum(axis=1) == 5).all()


def test_weights_have_two_equal_sides(small):
    member = small.close.notna()
    signal = small.close.pct_change(5)
    for weights in (board.spread_weights(signal, member, 0.3), board.neutral_weights(signal, member)):
        used = weights[signal.notna().any(axis=1)]
        assert np.allclose(used.sum(axis=1), 0.0) and np.allclose(used.abs().sum(axis=1), 1.0)
        assert (weights.where(~member, 0.0) == 0).all().all() and (weights.iloc[:5] == 0).all().all()
    best = signal.iloc[70].idxmax()
    assert np.isclose(board.spread_weights(signal, member, 0.3).loc[signal.index[70], best], 0.5 / 3)  # 3.9 of 13 are 3


def test_the_account_step_by_step(small):
    rng = np.random.default_rng(9)
    weights = pd.DataFrame(rng.normal(0, 0.1, (80, 14)), index=small.close.index, columns=small.close.columns)
    costs = board.cost(small, fee=5.0)
    got = board.trade(weights, small, costs)
    held = np.zeros(14)
    price = small.later[5].to_numpy()
    last = np.full(14, np.nan)
    for k in range(79):
        last = np.where(np.isnan(price[k]), last, price[k])
        want = np.where(np.isnan(last), 0.0, weights.to_numpy()[k])
        change, held = np.abs(want - held), want  # held: what the prices made of the shares since the last trade
        following = np.where(np.isnan(price[k + 1]), last, price[k + 1])
        gain = np.where(np.isnan(last), 0.0, following / last - 1.0)
        paid = np.nan_to_num(small.paid.to_numpy()[k + 1])
        step_cost = np.nansum(change * 7.0) / 1e4
        row = got.iloc[k]
        assert np.isclose(row["long"] + row["short"], held @ gain) and np.isclose(row["funding"], -held @ paid)
        assert np.isclose(row["cost"], step_cost) and np.isclose(row["turnover"], change.sum())
        assert np.isclose(row["net"], held @ gain - held @ paid - step_cost)
        held = held * (1.0 + gain) / (1.0 + held @ gain - held @ paid)
    assert len(got) == 79


def test_keeping_the_same_shares_costs_trades_and_buying_once_costs_none(small):
    flat = small._replace(paid=small.paid * 0.0)
    costs, names = board.cost(flat, fee=5.0), flat.close.columns
    alive = [name for name in names if name not in ("C3", "C5")]
    even = pd.DataFrame(0.5 / len(alive), flat.close.index, names).where(flat.close.notna(), 0.0)
    even[["C3", "C5"]] = 0.0
    assert (board.trade(even, flat, costs)["turnover"].iloc[1:] > 1e-4).all()
    worth = 0.5 / len(alive) * flat.later[5][alive] / flat.later[5][alive].iloc[0]
    bought = worth.div(0.5 + worth.sum(axis=1), axis=0).reindex(columns=names, fill_value=0.0)  # half of the money stays in cash
    assert np.allclose(board.trade(bought, flat, costs)["turnover"].iloc[1:], 0.0, atol=1e-12)


def test_reach_finds_a_signal_that_works_and_none_in_noise(small):
    later = small.close.shift(-1) / small.close - 1
    member = small.close.notna()
    good = board.reach(later, small, member, ahead=(1, 5))
    assert np.allclose(good[1].dropna(), 1.0) and 0.1 < good[5].mean() < 0.9
    noise = pd.DataFrame(np.random.default_rng(1).normal(size=(80, 14)), index=later.index, columns=later.columns)
    assert abs(board.reach(noise, small, member, ahead=(1,))[1].mean()) < 0.1


def test_years():
    index = pd.date_range("2021-01-01", periods=730, freq="D")
    result = pd.DataFrame({"net": np.random.default_rng(0).normal(0.001, 0.01, 730)}, index=index)
    table = board.yearly(result)
    first = result["net"][:365]
    assert list(table["Year"]) == [2021, 2022] and np.isclose(table["Per year %"][0], first.mean() * 365.25 * 100)
    assert np.isclose(table["Sharpe ratio"][0], first.mean() / first.std() * np.sqrt(365.25))


def test_the_tables_of_all_contracts_are_made_once_and_cut_for_a_sealed_study(monkeypatch, tmp_path):
    read = []

    def one(symbol, every, delays):
        read.append(symbol)
        return board.steps(candles_of("2021-01-01" if symbol == "A" else "2021-01-03", 2000, len(symbol)), pd.Series(dtype=float, index=pd.DatetimeIndex([])), every, delays)

    monkeypatch.setattr(board.candles, "contracts", lambda: pd.DataFrame({"symbol": ["A", "BB"]}))
    monkeypatch.setattr(board, "one", one)
    monkeypatch.setattr(board.sources, "CACHE", tmp_path / "raw")

    class Sealed:
        def visible(self, table):
            return table[table.index <= pd.Timestamp("2021-01-05")]

    first = board.board(Sealed(), "1D", ("close", "value"), (5,))
    again = board.board(Sealed(), "1D", ("close", "value"), (5,))
    assert read == ["A", "BB"] and first.open is None and list(first.close.columns) == ["A", "BB"]
    assert first.close.index[-1] == pd.Timestamp("2021-01-05") and first.close["BB"].isna().sum() == 2
    pd.testing.assert_frame_equal(first.later[5], again.later[5], check_freq=False)
