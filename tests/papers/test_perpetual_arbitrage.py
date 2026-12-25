"""The rule for a perpetual and its coin on made-up prices with a known answer, and against a slow version written hour by hour."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab import stats
from paperlab.study import Study

FILE = Path(__file__).resolve().parents[2] / "papers" / "perpetual-arbitrage" / "basis.py"
spec = importlib.util.spec_from_file_location("perpetual_basis", FILE)
basis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(basis)
START = pd.Timestamp("2021-03-01")


def candles(prices, value=1.0, bought=0.5):
    index = pd.date_range(START, periods=len(prices), freq="5min").as_unit("ms")
    return pd.DataFrame({"close": prices, "value": value, "bought": bought}, index=index)


def market(days=40, seed=3):
    """A coin that wanders and a perpetual whose premium comes back; funding every eight hours."""
    rng = np.random.default_rng(seed)
    n = days * 288
    spot = 100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.001, n)))
    premium = np.zeros(n)
    for t in range(1, n):
        premium[t] = 0.995 * premium[t - 1] + rng.normal(0.0, 0.0002)
    moments = pd.date_range(START, periods=3 * days + 1, freq="8h")
    return candles(spot * (1.0 + premium)), candles(spot), pd.Series(rng.normal(1e-4, 1e-4, len(moments)), index=moments)


def slowly(rho, threshold, both_sides=True):
    position, out = 0, []
    for now, limit in zip(rho, threshold):
        if (position == 1 and now <= 0) or (position == -1 and now >= 0):
            position = 0
        if position == 0:
            position = 1 if now > limit else -1 if both_sides and now < -limit else 0
        out.append(position)
    return np.array(out, float)


def test_the_rule_equals_the_version_written_hour_by_hour():
    rho = np.random.default_rng(1).normal(0.1, 1.0, 5000)
    for limit in (0.0, 0.5, 1.5):
        threshold = np.full(len(rho), limit)
        for both in (True, False):
            np.testing.assert_array_equal(basis.rule(rho, threshold, np.ones(len(rho), bool), both), slowly(rho, threshold, both))


def test_an_opening_needs_permission_but_a_closing_does_not():
    rho, allowed = np.array([1.0, 1.0, 1.0, -1.0, 1.0]), np.array([False, True, False, False, False])
    np.testing.assert_array_equal(basis.rule(rho, np.full(5, 0.5), allowed, False), [0, 1, 1, 0, 0])


@pytest.mark.parametrize("minutes", [0, 5, 60])
def test_a_trade_earns_the_gap_the_funding_and_nothing_else(minutes):
    perpetual, spot, paid = market()
    p = basis.pair(perpetual, spot, paid)
    position = np.zeros(len(p.hours))
    position[100:140] = 1.0
    result = basis.earn(p, position, minutes, np.zeros(len(p.hours)), np.full(len(p.hours), 0.001))
    leg = basis.carried_out(p, minutes)
    held = result[result["position"] != 0]
    base = leg.perpetual[100:140]
    np.testing.assert_allclose((held["price"] * base).sum(), (leg.perpetual - leg.spot)[100] - (leg.perpetual - leg.spot)[140], atol=1e-9)
    inside = paid[(paid.index > leg.time[100]) & (paid.index <= leg.time[140])]
    np.testing.assert_allclose(held["funding"].sum(), inside.sum())
    np.testing.assert_allclose(result["cost"].sum(), 0.002)
    assert (result["cost"] > 0).sum() == 2 and (held["cost"] > 0).sum() == 2  # both costs belong to hours with a position
    trade = basis.trades(p, result, minutes)
    assert len(trade) == 1 and trade["hours"][0] == 40
    np.testing.assert_allclose(trade["net"][0], result["net"].sum())


def test_interest_is_paid_on_the_coin_that_was_bought():
    perpetual, spot, paid = market()
    p = basis.pair(perpetual, spot, paid * 0.0)
    position = np.zeros(len(p.hours))
    position[8:32] = 1.0
    result = basis.earn(p, position, 0, np.full(len(p.hours), 0.0001), np.zeros(len(p.hours)))
    np.testing.assert_allclose(result["interest"].sum(), -0.0003, rtol=0.02)  # three times eight hours


def test_a_turn_costs_both_the_closing_and_the_opening():
    perpetual, spot, paid = market()
    p = basis.pair(perpetual, spot, paid)
    position = np.zeros(len(p.hours))
    position[10:20], position[20:30] = 1.0, -1.0
    result = basis.earn(p, position, 0, np.zeros(len(p.hours)), np.full(len(p.hours), 0.001))
    np.testing.assert_allclose(result["cost"].sum(), 0.004)
    assert result["opened"].sum() == 2


def test_no_price_from_before_the_order():
    perpetual, spot, paid = market(3)
    quiet = slice(110, 140)  # the spot market stands still for two and a half hours
    spot.iloc[quiet, spot.columns.get_loc("value")] = 0.0
    p = basis.pair(perpetual, spot, paid)
    leg = basis.carried_out(p, 5)
    fine = leg.time.notna()
    assert (leg.time[fine] >= p.hours[fine] + pd.Timedelta(minutes=5)).all()
    stopped = perpetual.index[quiet] + basis.FIVE
    assert not leg.time.isin(stopped).any()
    assert np.isnan(leg.perpetual[-1])  # nothing is known after the last hour


def test_the_papers_prices_keep_an_old_price_while_a_market_stands_still():
    perpetual, spot, paid = market(3)
    p = basis.printed(perpetual, spot.drop(spot.index[110:140]), paid)
    assert len(p.hours) == 72
    at = p.hours.get_loc(START + pd.Timedelta(hours=11))
    assert p.spot[at] == p.spot[at - 1] == spot["close"].iloc[109] and p.perpetual[at] == perpetual["close"].iloc[131]


def test_a_contract_of_a_thousand_coins_and_another_coin_of_the_same_name():
    perpetual, spot, paid = market(3)
    p = basis.pair(perpetual.assign(close=perpetual["close"] * 1000.0), spot, paid, 1000.0)
    assert abs(p.perpetual / p.spot - 1.0).max() < 0.02
    assert len(basis.pair(perpetual.assign(close=perpetual["close"] * 30.0), spot, paid).end) == 0


def test_the_distance_is_zero_at_the_fair_price():
    bill, clamp, interest = 0.00005, 0.0005, 0.0001
    fair = 100.0 / (1.0 + clamp - bill)  # equation (8)
    np.testing.assert_allclose(basis.deviation(np.array([fair]), np.array([100.0]), np.array([bill]), clamp, interest), 0.0, atol=1e-9)


def test_orders_and_the_gap_are_measured_over_the_same_eight_hours():
    n = 288 * 4
    premium = np.repeat(np.arange(12) % 3, 96) * 1e-3
    perpetual = candles(100.0 / (1.0 - premium), 2.0, np.repeat(np.arange(12) / 6.0, 96))
    own = basis.pushed(perpetual, basis.pair(perpetual, candles(np.full(n, 100.0)), pd.Series([0.0], index=[START])))
    first = own.iloc[0]  # the second interval: a gap of 0 became one of 10 basis points
    np.testing.assert_allclose(first[["start", "change", "orders"]].astype(float), [0.0, 10.0, 100.0 * (2.0 / 12.0 - 1.0)], atol=1e-6)
    assert own.index[0] == START + pd.Timedelta(hours=16) - pd.Timedelta(minutes=1)


def made_up_panel(rng, moments=900, coins=5, slope=0.0):
    """Coins that share shocks, with volatility that comes in waves, as the changes of the real gap do."""
    wave = np.zeros(moments)
    for t in range(1, moments):
        wave[t] = 0.97 * wave[t - 1] + rng.normal(0.0, 0.15)
    common, size = rng.normal(size=moments), np.exp(wave)
    orders = 5.0 * rng.normal(size=(moments, coins)) + 3.0 * common[:, None]
    start = size[:, None] * rng.normal(size=(moments, coins))
    change = size[:, None] * (rng.normal(size=(moments, 1)) + rng.normal(size=(moments, coins))) + np.arange(coins) + slope * orders
    return [x.ravel() for x in (change, orders, start, np.tile(np.arange(coins), (moments, 1)), np.tile(np.arange(moments), (coins, 1)).T)]


def test_the_slope_is_found_and_no_slope_is_seldom_claimed():
    rng = np.random.default_rng(5)
    top, bottom, table = basis.panel_sums(*made_up_panel(rng, slope=0.3))
    np.testing.assert_allclose(top.sum() / bottom.sum(), table["slope"][2])  # the same number as from one large regression
    assert abs(top.sum() / bottom.sum() - 0.3) < 0.05
    claims = sum(abs(stats.ratio_test(*basis.panel_sums(*made_up_panel(rng))[:2]).t) > 1.96 for _ in range(300))
    assert claims <= 24  # 5% would be 15


def test_gaps_that_close_by_themselves_look_like_pressure_of_orders():
    """The orders follow the closing and move nothing; only the version that knows the gap at the start finds that out."""
    rng = np.random.default_rng(8)
    n = 20000
    start = rng.normal(0.0, 10.0, n)
    change, orders = -0.5 * start + rng.normal(0.0, 3.0, n), -0.3 * start + rng.normal(0.0, 4.0, n)
    values = (change, orders, start, np.zeros(n), np.arange(n))
    assert basis.panel_sums(*values)[2]["slope"][2] > 0.3
    assert abs(basis.panel_sums(*values, given_start=True)[2]["slope"][2]) < 0.05


def test_a_contract_needs_a_spot_market_of_the_same_coin(monkeypatch):
    replicate = Study(FILE.parent).module("replicate")
    prices = {("futures/um", "1000AUSDT"): 1.0, ("spot", "AUSDT"): 0.001,  # a thousand coins in one contract
              ("futures/um", "1000BUSDT"): 1.0, ("spot", "1000BUSDT"): 1.0,  # the coin itself is called 1000
              ("futures/um", "CUSDT"): 1.0, ("spot", "CUSDT"): 7.0,  # another coin under the same name
              ("futures/um", "DUSDT"): 1.0}  # no market at all

    def read(symbol, first="", last="", market="futures/um"):
        if (market, symbol) not in prices:
            raise ValueError("No objects to concatenate")
        return candles(np.full(288, prices[market, symbol]))

    monkeypatch.setattr(replicate.candles, "read", read)
    study = type("Open", (), {"visible": staticmethod(lambda table: table)})
    found = [replicate.has_spot(study, symbol, START + pd.Timedelta(days=1)) for symbol in ("1000AUSDT", "1000BUSDT", "CUSDT", "DUSDT")]
    assert found == [True, True, False, False]
    assert not replicate.has_spot(study, "1000AUSDT", START + pd.Timedelta(days=3))  # nothing traded on the day before
    assert replicate.spot_market("1000AUSDT", "", "")[1] == 1000.0 and replicate.spot_market("1000BUSDT", "", "")[1] == 1.0
