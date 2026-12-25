"""The maker of the negative-drift study against single orders of arena.rest, a slow account, and the market of the paper with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

maker = Study("negative-drift").module("maker")


def book(bid: np.ndarray, ask: np.ndarray, sell_low: np.ndarray, buy_high: np.ndarray, seed: int = 0, updates=None) -> arena.Market:
    rng, size = np.random.default_rng(seed), len(bid)
    updates = np.ones(size) if updates is None else updates
    table = pd.DataFrame({"bid": bid, "ask": ask, "bid_size": rng.integers(1, 9, size), "ask_size": rng.integers(1, 9, size), "updates": updates,
                          "bid_10k": rng.random(size) * 5, "ask_10k": rng.random(size) * 5,
                          "sell": np.where(np.isfinite(sell_low), rng.integers(1, 9, size), 0), "sell_low": sell_low,
                          "buy": np.where(np.isfinite(buy_high), rng.integers(1, 9, size), 0), "buy_high": buy_high})
    return arena.Market("X", pd.Timestamp("2023-02-03"), "linear", bid, ask, table["bid_size"].to_numpy(float), table["ask_size"].to_numpy(float),
                        (bid + ask) / 2, arena.usable(bid, ask, updates), table)


def random_market(seed: int, size: int = 1500) -> arena.Market:
    rng = np.random.default_rng(seed)
    bid = (100.0 + np.cumsum(rng.choice([-0.1, 0.0, 0.0, 0.0, 0.0, 0.1], size))).round(1)
    ask = (bid + rng.choice([0.1, 0.2, 0.3], size, p=[0.8, 0.15, 0.05])).round(1)
    updates = (rng.random(size) < 0.7).astype(float)
    updates[:5] = updates[430:500] = 0
    sell_low = np.where(rng.random(size) < 0.3, (bid - rng.choice([0, 0.1], size)).round(1), np.nan)
    buy_high = np.where(rng.random(size) < 0.3, (ask + rng.choice([0, 0.1], size)).round(1), np.nan)
    return book(bid, ask, sell_low, buy_high, seed, updates)


def one_by_one(m: arena.Market, single: pd.DataFrame, rule: str, start: int, stop: int) -> tuple:
    """The same maker for one session, written as they would act; ``single`` has the fill of every order they could send, from ``arena.rest``."""
    live, position, fills, orders = {1: None, -1: None}, 0, [], []
    asked = {1: None, -1: None}
    for k in range(start, stop):
        for side in (1, -1):
            own, other = (m.bid, m.ask) if side > 0 else (m.ask, m.bid)
            if live[side] and live[side][1] == k:
                fills.append((k, side, live[side][0]))
                position, live[side], asked[side] = position + side, None, None
            if asked[side] is not None:
                price, asked[side], live[side] = asked[side], None, None
                if side * (other[k] - price) > 0:
                    order = single.loc[(k - 1, side)]
                    assert order["known"] and not order["refused"] and order["price"] == price
                    live[side] = (price, order[rule])
                    orders.append((k - 1, side, price))
        for side in (1, -1):
            best = m.bid[k] if side > 0 else m.ask[k]
            if m.good[k] and side * position <= 0 and (live[side] is None or side * (best - live[side][0]) > 0):
                asked[side] = best
    return fills, orders


@pytest.mark.parametrize("seed", [1, 2])
@pytest.mark.parametrize("rule", arena.FILLS)
def test_the_maker_acts_order_by_order(rule, seed):
    m = random_market(seed)
    run = maker.simulate(m, maker.QUEUES, length=400)
    rows = np.repeat(np.arange(1200), 2)
    always_good = m._replace(good=np.ones(len(m.good), bool))  # an order may arrive while the feed is silent
    single = arena.rest(rows, np.tile([1, -1], 1200), always_good, life=20.0, delay=0.1, after=(0.1,)).set_index(["row", "side"])
    for session in range(3):
        fills, orders = one_by_one(m, single, rule, 400 * session, 400 * (session + 1))
        for events, expected in ((run.fills, fills), (run.orders, orders)):
            own = events[(events["rule"] == rule) & (events["session"] == session)].sort_values(["step", "side"], ascending=[True, False])
            assert len(expected) > 5
            assert np.allclose(own[["step", "side", "price"]].to_numpy(float), np.array(expected, dtype=float))


def test_profit_against_a_cash_account():
    m = random_market(5)
    run = maker.simulate(m, maker.QUEUES, length=400)
    got = maker.profits(m, run, maker.QUEUES, length=400).set_index("rule")
    for rule in maker.QUEUES:
        gross = close = left = 0.0
        own = run.fills[run.fills["rule"] == rule]
        for session in range(3):
            rows = np.arange(400 * session, 400 * (session + 1))
            first, last = rows[m.good[rows]][[0, -1]]
            cash = coins = 0.0
            for _, order in own[own["session"] == session].iterrows():
                cash, coins = cash - order["side"] * order["price"], coins + order["side"]
                assert abs(coins) <= 1
            gross += (cash + coins * m.mid[last]) / m.mid[first] * 1e4
            left += abs(coins)
            if coins:
                price = m.bid[last] * (1 - m.table["bid_10k"][last] / 1e4) if coins > 0 else m.ask[last] * (1 + m.table["ask_10k"][last] / 1e4)
                close += abs(price / m.mid[last] - 1) * 1e4
        assert np.allclose(got.loc[rule, ["gross", "left", "close"]].to_numpy(float) * len(own), (gross, left, close))


def paper_market(seconds: int, chance: float, rate: float, seed: int) -> arena.Market:
    """Section 3: in the middle of every second the price moves one step up or down, or a trade at the best price comes with chance ``rate``."""
    rng = np.random.default_rng(seed)
    step = rng.choice([-1, 0, 1], seconds, p=[chance, 1 - 2 * chance, chance])
    move = np.zeros(seconds * 10)
    move[5::10] = step
    bid = (1000.0 + np.cumsum(move)).round(1)
    sell, buy = np.full(len(bid), np.nan), np.full(len(bid), np.nan)
    at = np.arange(5, len(bid), 10)  # a trade meets the orders of the step before it: at the old price, unless the price passes them
    sold, bought = at[(rng.random(seconds) < rate) & (step >= 0)], at[(rng.random(seconds) < rate) & (step <= 0)]
    sell[sold], buy[bought] = bid[sold - 1], bid[bought - 1] + 1.0
    return book(bid, bid + 1.0, sell, buy, seed)


def test_the_formula_in_the_market_of_the_paper():
    assert np.isclose(maker.formula(0.0173, 0.0173, 0.018), 0.4855, atol=1e-4)  # Table 1; the paper prints 0.48
    m = paper_market(200_000, 0.02, 0.03, 7)
    rules = ("front",)
    run = maker.simulate(m, rules, length=20_000)
    seen = maker.by_second(m, run, rules, length=20_000).iloc[0]
    known = maker.formula(0.02, 0.02, 0.03)
    assert seen["sure"] == 1.0 and abs(seen["adverse"] - 0.02) < 0.001 and abs(seen["rate"] - 0.03) < 0.0015 and seen["size"] == 1.0
    assert abs(seen["formula"] - known) < 0.02 and abs(seen["seen"] - known) < 0.02
    after = maker.after_fills(m, run.fills, rules).iloc[0]
    assert np.isclose(after["half"], 0.5) and abs(after["drift_0.1"] - known) < 0.02 and abs(after["moved"] - after["drift_0.1"]) < 0.02


def test_what_a_calm_fill_loses_later():
    """Both orders buy at 100. The first is filled as the price falls, the second two steps before it falls."""
    bid = np.where(np.arange(60) < 30, 100.0, 99.0)
    nan = np.full(60, np.nan)
    fills = pd.DataFrame({"rule": ["front"] * 2, "side": [1, 1], "step": [30, 28], "price": [100.0, 100.0]})
    m = book(bid, bid + 1.0, nan, nan)
    assert maker.after_fills(m, fills[:1], ("front",)).iloc[0][["drift_0.1", "drift_1.0", "moved"]].tolist() == pytest.approx([1, 1, 1])
    both = maker.after_fills(m, fills, ("front",)).iloc[0]
    assert both[["drift_0.1", "drift_1.0", "moved", "later"]].tolist() == pytest.approx([0.5, 1, 0.5, 1])


def test_drawn_fills_match_their_rates():
    m = paper_market(100_000, 0.02, 0.5, 3)
    run = maker.simulate(m, maker.DRAWN, length=20_000, coin=0.002, clock=200.0, seed=1)
    coin, clock = (run.fills[run.fills["rule"] == name] for name in ("coin", "clock"))
    seen = maker.by_second(m, run, maker.DRAWN, length=20_000).set_index("rule")
    assert seen.loc["coin", "sure"] == 1.0 and abs(seen.loc["coin", "rate"] - 0.02) < 0.002  # ten steps a second
    assert (m.bid[clock["step"] - 1] == clock["price"]).where(clock["side"] > 0, True).all()  # never passed by the price
    assert min(len(coin), len(clock)) > 1000


def test_the_price_that_passes_an_order():
    bid = np.array([10.0, 10, 9, 9, 10, 10, 10])
    low, high = np.full(7, np.nan), np.full(7, np.nan)
    low[5], high[6] = 9.5, 11.0
    assert np.array_equal(maker.run_over(book(bid, bid + 1, low, high)), [0, 0, -1, 0, 1, -1, 0])


def test_nothing_looks_ahead():
    m, cut = random_market(8), 700
    other = random_market(9)
    mixed = pd.concat([m.table[:cut], other.table[cut:]], ignore_index=True)
    bid, ask = mixed["bid"].to_numpy(), mixed["ask"].to_numpy()
    changed = m._replace(bid=bid, ask=ask, bid_size=mixed["bid_size"].to_numpy(float), ask_size=mixed["ask_size"].to_numpy(float), mid=(bid + ask) / 2,
                         good=arena.usable(bid, ask, mixed["updates"].to_numpy()), table=mixed)
    first, second = (maker.simulate(x, maker.QUEUES, length=1200) for x in (m, changed))
    for a, b, last in ((first.fills, second.fills, cut), (first.orders, second.orders, cut - 1)):
        a, b = a[a["step"] < last], b[b["step"] < last]
        assert len(a) > 50 and np.array_equal(a.to_numpy(), b.to_numpy())
    assert np.array_equal(maker.run_over(m)[:cut], maker.run_over(changed)[:cut])
