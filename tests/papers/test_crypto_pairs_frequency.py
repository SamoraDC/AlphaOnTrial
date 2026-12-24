"""The pairs rule on made-up prices, and against a slow version written candle by candle."""

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from paperlab.study import Study

FILE = Path(__file__).resolve().parents[2] / "papers" / "crypto-pairs-frequency" / "pairs.py"
spec = importlib.util.spec_from_file_location("crypto_pairs", FILE)
pairs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pairs)


def walk(bars, coins, seed=1, back=0.02):
    """Prices that share a market and return to it."""
    rng = np.random.default_rng(seed)
    market, own = np.cumsum(rng.normal(0.0, 0.003, bars)), np.zeros((bars, coins))
    for t in range(1, bars):
        own[t] = (1.0 - back) * own[t - 1] + rng.normal(0.0, 0.003, coins)
    return np.exp(market[:, None] + own)


def slowly(prices, a, b, rule):
    """The same rule one candle after the other."""
    n = rule.formation
    change = np.diff(np.log(prices), axis=0)
    mean, spread = change[: n - 1].mean(axis=0), change[: n - 1].std(axis=0)
    index = np.vstack([np.zeros(2), np.cumsum((change[:, [a, b]] - mean[[a, b]]) / spread[[a, b]], axis=0)])
    gap = index[:, 0] - index[:, 1]
    z = (gap - gap[:n].mean()) / gap[:n].std()
    total, count, met, held, side, entry, end = 0.0, 0, 0, 0, 0, None, len(prices) - 1
    t = n
    while t <= end:
        if side == 0 and abs(z[t]) > rule.threshold and t + rule.lag < end:
            side, entry = np.sign(z[t]), t + rule.lag
        elif side != 0 and (z[t] * side <= 0 or t == end):
            leave = min(t + rule.lag, end)
            if leave > entry:
                ra, rb = prices[leave, a] / prices[entry, a], prices[leave, b] / prices[entry, b]
                total, count = total + (rb - ra if side > 0 else ra - rb), count + 1
                met, held = met + int(z[t] * side <= 0), held + leave - entry
            side = 0
        t += 1
    return total, count, met, held, np.square(gap[:n]).sum()


def test_the_fast_rule_equals_the_slow_one():
    for seed, lag in ((1, 1), (2, 0), (3, 4)):
        prices, rule = walk(900, 5, seed), pairs.Rule(600, 300, lag)
        found = pairs.period(prices, prices, prices, rule)
        assert len(found.gain) == 10 and found.trades.sum() > 5
        for k in range(10):
            gain, count, met, held, distance = slowly(prices, found.first[k], found.second[k], rule)
            assert np.isclose(found.gain[k], gain) and found.trades[k] == count
            assert np.isclose(found.distance[k], distance) and found.met[k] == met and found.held[k] == held


def test_costs_in_the_prices_lower_the_gain_by_four_trades():
    prices, rule = walk(900, 5), pairs.Rule(600, 300)
    free, paid = pairs.period(prices, prices, prices, rule), pairs.period(prices, prices * 1.001, prices * 0.999, rule)
    np.testing.assert_allclose(free.gain - paid.gain, 0.004 * free.trades, rtol=0.1)


def test_the_choice_uses_the_formation_period_only():
    prices, rule = walk(900, 6), pairs.Rule(600, 300)
    other = prices.copy()
    other[600:] *= np.exp(np.random.default_rng(9).normal(0.0, 0.05, (300, 6)))
    first, second = (pairs.period(p, p, p, rule) for p in (prices, other))
    np.testing.assert_allclose(first.distance, second.distance)


def test_a_coin_without_all_prices_takes_no_part_and_the_alike_come_first():
    prices = walk(900, 5)
    prices[:, 4] = prices[:, 3] * np.exp(np.random.default_rng(3).normal(0.0, 1e-4, 900))
    prices[100, 0] = np.nan
    found = pairs.period(prices, prices, prices, pairs.Rule(600, 300))
    assert 0 not in found.first and len(found.gain) == 6
    best = pairs.nearest(found.distance, 1)[0]
    assert {found.first[best], found.second[best]} == {3, 4}
    few, order = pairs.period(prices, prices, prices, pairs.Rule(600, 300), number=2), pairs.nearest(found.distance, 2)
    np.testing.assert_allclose(few.gain, found.gain[order])


def test_only_traded_pairs_count():
    outcome = pairs.Outcome(np.zeros(3), np.ones(3), np.array([3.0, 1.0, 2.0]), np.array([0.02, 0.01, 0.0]), np.array([1, 2, 0]),
                            np.zeros(3), np.zeros(3))
    assert np.isclose(pairs.per_traded_pair(outcome, 0.001), (0.019 + 0.008) / 2.0)
    assert list(pairs.nearest(outcome.distance, 2)) == [1, 2] and np.isclose(pairs.per_traded_pair(outcome, 0.001, np.array([2])), 0.0)


def test_a_coin_that_leaves_is_sold_at_its_last_price_and_not_traded_afterwards():
    prices, rule = walk(900, 5), pairs.Rule(600, 300)
    gone = prices.copy()
    gone[750:, 0] = np.nan
    found, short = pairs.period(gone, gone, gone, rule), pairs.period(prices[:750], prices[:750], prices[:750], pairs.Rule(600, 150))
    with_it = found.first == 0
    assert with_it.sum() == 4 and found.trades[with_it].sum() > 0
    np.testing.assert_allclose(found.gain[with_it], short.gain[with_it])


def test_funding_is_paid_by_the_long_side_while_the_position_is_open():
    prices, rule = walk(900, 2, 3), pairs.Rule(600, 300)
    free, same = pairs.period(prices, prices, prices, rule), pairs.period(prices, prices, prices, rule, np.full((900, 2), 1e-4))
    np.testing.assert_allclose(free.gain, same.gain)  # what the long side pays the short side receives
    paid, z = np.zeros((900, 2)), []
    for t in range(600, 900):  # one payment at a time finds the bars in which the first coin was held
        paid[:], paid[t, 0] = 0.0, 1.0
        z.append(free.gain[0] - pairs.period(prices, prices, prices, rule, paid).gain[0])
    assert np.count_nonzero(np.round(z, 9)) == free.held[0] > 0


replicate = Study(FILE.parent).module("replicate")


def candle(times, price, volume=1.0):
    price, volume = np.broadcast_to(price, len(times)).astype(float), np.broadcast_to(volume, len(times)).astype(float)
    return pd.DataFrame({"open": price, "high": price, "low": price, "close": price, "volume": volume, "value": price * volume}, index=times)


def test_candles_off_the_grid_are_kept_and_a_long_silence_ends_a_coin():
    times = pd.date_range("2018-01-01", periods=2000, freq="5min")
    volume = np.r_[np.ones(1000), np.zeros(1000)]
    late = times.where(np.arange(2000) < 500, times + pd.Timedelta(seconds=196))
    close, average = replicate.on_grid(candle(late, np.arange(1.0, 2001.0), volume))
    assert close.loc[times[499]] == 500.0 and close.loc[times[501]] == 501.0  # known at the end of the candle that it is moved to
    assert np.isnan(close.iloc[-1]) and np.isfinite(close.loc[times[1200]]) and np.isnan(average.iloc[-1])


def test_a_period_is_dated_by_the_day_on_which_its_profit_is_known():
    table = pd.DataFrame({"X": 1.0}, index=pd.date_range("2018-01-01", "2018-01-19", freq="5min")[1:])
    rule = {"formation_days": 6, "trading_days": 3, "step_days": 3}
    starts = replicate.periods(table, rule)
    assert [str(day.date()) for day in starts] == ["2018-01-07", "2018-01-10", "2018-01-13", "2018-01-16"]
    assert str(replicate.last_day(starts[-1], rule).date()) == "2018-01-18"


def test_futures_on_made_up_contracts(monkeypatch):
    """Forty contracts, one of which leaves; one is pegged, and one only looks so by its name."""
    days, names = pd.date_range("2030-01-01", periods=90, freq="1D"), [f"C{k}USDT" for k in range(38)] + ["TUSDT", "USDCUSDT"]
    times, prices = pd.date_range(days[0], periods=89 * 288, freq="5min"), walk(89 * 288, 40)
    own = {name: candle(times, prices[:, k]) for k, name in enumerate(names)}
    own["C3USDT"] = own["C3USDT"].iloc[: 70 * 288 + 100]
    value = pd.DataFrame([np.arange(40.0, 0.0, -1.0) + 1e6] * 89, index=days[1:], columns=names)
    value.loc[days[71]:, "C3USDT"] = np.nan
    tick = pd.DataFrame(1e-4, index=days[1:], columns=names)
    tick.loc[:, "C5USDT"] = np.nan
    seen = []
    monkeypatch.setattr(replicate.board, "board", lambda study, every, fields: SimpleNamespace(value=value, tick=tick))
    monkeypatch.setattr(replicate.candles, "read", lambda name: seen.append(name) or own[name])
    monkeypatch.setattr(replicate.funding, "read", lambda name: pd.Series(1e-4, index=pd.date_range(days[0], days[-1], freq="8h")))
    monkeypatch.setattr(replicate.crew, "each", lambda work, items: [work(item) for item in items])
    found = replicate.futures.__wrapped__(Study(FILE.parent), (None, None))
    assert "TUSDT" in seen and "USDCUSDT" not in seen
    assert len(found) >= 8 and found.notna().all().all() and (found[0, 1, "net"] < found[0, 1, "held"]).all()
    np.testing.assert_allclose(found[0, 1, "held"], found[0, 1, "gross"], atol=1e-6)  # both sides owe the same here
    assert str(found.index[0].date()) == "2030-03-05"  # the 61st row is the end of 2 March, three days follow
