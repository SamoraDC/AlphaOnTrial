"""The estimators of the study of spread, impact and volatility, on made-up trades with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

STUDY = Study("spread-impact-volatility")
REDUCE, CODE = STUDY.module("reduce"), STUDY.module("replicate")


def market(rng: np.random.Generator, n: int, again: float, theta: float, news: float, phi: float = 0.0) -> tuple:
    """
    The model of Madhavan, Richardson and Roomans (section 2.1): sides that repeat with correlation ``again``, a price that moves by theta
    times the surprise and by news, and a spread of 2 (theta + phi), in basis points of a price of 10,000.
    """
    same = rng.random(n) < (1.0 + again) / 2.0
    side = np.cumprod(np.where(same, 1.0, -1.0))
    before = np.append(0.0, side[:-1])
    value = 1e4 + np.append(0.0, np.cumsum(rng.normal(0, news, n) + theta * (side - again * before)))[:-1]
    mid, width = value - theta * again * before, np.full(n, 2.0 * (theta + phi))
    return REDUCE.Trades(side, rng.lognormal(0, 1, n), mid, width, mid + side * width / 2.0)


def test_the_model_of_the_paper_stands_on_the_line():
    t = market(np.random.default_rng(1), 400_000, 0.4, 0.5, 0.3)
    found = REDUCE.law(t)
    assert found["spread"] == pytest.approx(1.0, abs=0.03) and found["follow"] == pytest.approx(0.4, abs=0.01)
    assert found["impact_1"] == pytest.approx(0.5 * 0.6, abs=0.01)  # theta (1 - rho)
    assert found["impact_100"] == pytest.approx(0.5, abs=0.03)
    assert found["sigma"] == pytest.approx(np.hypot(0.3, 0.3), abs=0.01)  # equation (9)
    assert REDUCE.on_line(found) == pytest.approx(100.0, abs=3)
    assert abs(found["maker_1"]) < 0.01 and abs(found["maker_100"]) < 0.03  # nobody earns at any speed


def test_an_extra_charge_lifts_the_spread_and_pays_the_fast_maker():
    found = REDUCE.law(market(np.random.default_rng(2), 400_000, 0.4, 0.5, 0.3, phi=0.2))
    assert REDUCE.on_line(found) == pytest.approx(140.0, abs=4)
    assert found["maker_1"] == pytest.approx(0.2 * 0.6, abs=0.01)  # the theorem maker_gain: phi (1 - rho)
    assert found["maker_100"] == pytest.approx(0.2, abs=0.03)


def test_the_gain_of_the_maker_is_spread_less_impact_for_any_trades():
    rng = np.random.default_rng(3)
    n = 500
    side, mid, width, money = rng.choice([-1.0, 1.0], n), 1e6 + np.cumsum(rng.normal(0, 1, n)), rng.uniform(1, 5, n), rng.lognormal(0, 1, n)
    t = REDUCE.Trades(side, money, mid, width, mid + side * width)
    found, lag = REDUCE.law(t), 10
    here, there = slice(None, -lag), slice(lag, None)
    by_hand = (width[here] - side[here] * side[there] * width[there]) / 2.0 - side[here] * (mid[there] - mid[here])
    assert found["maker_10"] == pytest.approx(money[here] @ (by_hand / mid[here] * 1e4) / money[here].sum(), rel=1e-6)
    assert found["paid"] == pytest.approx(2.0 * found["spread"], rel=1e-9)


def test_unknown_books_are_left_out():
    t = market(np.random.default_rng(4), 5000, 0.0, 0.5, 0.3)
    holes = t.mid.copy()
    holes[1000:3000] = np.nan
    found = REDUCE.law(t._replace(mid=holes))
    assert found["trades"] == 3000 and found["impact_1"] == pytest.approx(0.5, abs=0.05)
    empty = REDUCE.law(t.only(np.arange(10)))
    assert empty["trades"] == 10 and np.isnan(empty["spread"]) and np.isnan(REDUCE.on_line(empty))


@pytest.mark.parametrize("power", [0.0, 0.5, 1.0])
def test_the_slope_through_the_day_survives_the_noise_of_the_impact(power):
    rng = np.random.default_rng(5)
    top, bottom = [], []
    for _ in range(400):
        true = 1.0 + 0.3 * rng.normal(size=24).clip(-2, 2)
        first, second = true + rng.normal(0, 0.4, 24), true + rng.normal(0, 0.4, 24)  # noise larger than the changes themselves
        a, b = REDUCE.along(first, second, 7.0 * (1.0 + power * (true - 1.0)))
        top.append(a)
        bottom.append(b)
    assert np.sum(top) / np.sum(bottom) == pytest.approx(power, abs=0.06)


def test_hours_are_judged_by_earlier_hours_only():
    hourly = np.array([10.0, 20, 30, 40, 50, 5, np.nan, 200, 15, *[22.0] * 15])
    state, above = REDUCE.judged(hourly)
    assert (state[:5] == 0).all() and state[5] == 1 and state[6] == -1 and state[7] == 0 and state[8] == 1 and state[9] == -1
    assert above[8] and above.sum() == 1
    later = hourly.copy()
    later[12:] = 999.0
    assert (REDUCE.judged(later)[0][:13] == state[:13]).all()


def test_the_middle_of_a_trade_comes_from_its_price():
    orders = pd.DataFrame({"side": [1, -1, 1], "bid": [99.0, 99, 100], "ask": [101.0, 101, 99], "first": [105.0, 103, 101], "price": [106.0, 103, 101],
                           "size": [2.0, 1, 1], "hidden": [0.0, 1, 0]})
    t = REDUCE.trades(orders)
    assert t.mid[0] == 104.0  # the ask had moved to 105 since the last book
    assert t.mid[1] == 100.0  # a hidden order gives no quote: the last book
    assert np.isnan(t.mid[2]) and t.money[0] == 212.0  # a crossed book says nothing


def test_resting_orders_know_which_hour_was_wide():
    n = 24 * 36_000
    rng = np.random.default_rng(6)
    mid = 100.0 + 0.01 * np.cumsum(rng.choice([-1, 0, 1], n, p=[0.02, 0.96, 0.02]))
    bid, ask, size = mid - 0.005, mid + 0.005, np.full(n, 5.0)
    table = pd.DataFrame({"updates": 1.0, "last": 50, "bid": bid, "ask": ask, "sell": 1.0, "buy": 1.0, "sell_low": bid, "buy_high": ask})
    table[["bid_10k", "ask_10k"]] = 1.0
    m = arena.Market("X", pd.Timestamp("2023-02-03"), "linear", bid, ask, size, size, mid, arena.usable(bid, ask, np.ones(n)), table)
    out = REDUCE.resting(m, np.tile([90.0, 110.0], 12))
    assert out["filled_front"] > out["filled_back"] > 0 and out["made_front_10"] > out["made_back_10"] > out["made_through_10"]
    assert out["leave_back"] == pytest.approx(1.5, abs=0.02)  # half of the spread and one basis point beyond the best price
    assert 0 < out["count_back"] < out["filled_back"] * 2 * n / 101  # only the hours after one above its line


def test_across_contracts_the_fit_goes_through_zero():
    x = np.array([1.0, 2.0, 4.0])
    assert CODE.through_zero(x, 3.0 * x) == pytest.approx(3.0) and CODE.fit(x, 3.0 * x) == pytest.approx(1.0)


@pytest.mark.parametrize("count", [0, 1, 30])
def test_a_day_with_hardly_any_trade_gives_no_line_and_no_error(monkeypatch, count):
    n, flat = 24 * 36_000, np.full(24 * 36_000, 100.0)
    table = pd.DataFrame({"updates": np.ones(n), "last": 50, "buy": 0.0, "sell": 0.0, "sell_low": np.nan, "buy_high": np.nan, "bid_10k": np.nan, "ask_10k": np.nan})
    m = arena.Market("X", pd.Timestamp("2023-02-03"), "linear", flat - 0.5, flat + 0.5, flat, flat, flat, np.ones(n, bool), table)
    orders = pd.DataFrame({"time": np.linspace(1e6, 8e7, count), "side": np.ones(count, np.int8), "bid": 99.5, "ask": 100.5, "first": 100.5, "price": 100.5,
                           "size": 1.0, "hidden": 0.0, "bid_size": 100.0, "ask_size": 100.0}, index=range(count))
    monkeypatch.setattr(REDUCE.arena, "market", lambda *_: m)
    monkeypatch.setattr(REDUCE.books, "read", lambda *_: orders)
    row = REDUCE.reader("X", "2023-02-03")().iloc[0]
    assert row["trades"] == count and np.isnan(row["line"]) and np.isnan(row["maker_1"]) and np.isnan(row["moves"]) and row["filled_back"] == 0


def test_few_trades_and_missing_contracts_do_not_move_the_main_number(monkeypatch):
    days = pd.date_range("2023-06-18", periods=40, freq="15D")
    pairs = [(symbol, day) for symbol in arena.LINEAR for day in days]
    rows = [{**dict.fromkeys(("maker_1", "maker_100", "with_sigma", "with_clock", *(f"{a}_{r}" for a in ("good", "leave") for r in arena.FILLS)), 0.0),
             **dict.fromkeys(CODE.VERSIONS, 100.0 if symbol == "ENJUSDT" else 50.0), "trades": 5000, "tick_bp": 1.0, "moves": 1.0, "varies": 1.0}
            for symbol, _ in pairs]
    for row, (symbol, day) in zip(rows, pairs):
        if symbol == "ENJUSDT" and day >= days[20]:  # a thin book whose impact is a matter of chance
            row |= {"trades": 300, "line": 90_000.0}
    monkeypatch.setattr(CODE.yardstick, "calendar", lambda study: list(days))
    monkeypatch.setattr(CODE.crew, "each", lambda work, items: [pd.Series(row) for row in rows])
    CODE.days.cache_clear()
    effects = {effect.id: effect.estimate(np.ones(len(effect.dates), bool)) for effect in CODE.effects(STUDY)}
    CODE.days.cache_clear()
    assert 50.0 < effects["level"].estimate < 57.0
    assert effects["level_fades"].estimate == pytest.approx(0.0, abs=1e-9)  # the contract went missing, no spread changed
