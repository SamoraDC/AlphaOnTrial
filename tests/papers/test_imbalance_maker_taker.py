"""The rules of the study of Albers and others against slow and simple versions, on small made-up books with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

STUDY = Study("imbalance-maker-taker")


def made_up(seed: int, size: int = 1500) -> arena.Market:
    """A book with a price step of 0.1 whose price stays for a few steps, with trades at, inside and beyond the best prices."""
    rng = np.random.default_rng(seed)
    bid = (100.0 + np.cumsum(rng.choice([-0.1, 0.0, 0.1], size, p=[0.1, 0.8, 0.1]))).round(1)
    ask = (bid + rng.choice([0.1, 0.2], size, p=[0.9, 0.1])).round(1)
    sold, bought = rng.random(size) < 0.4, rng.random(size) < 0.4
    table = pd.DataFrame({
        "bid": bid, "ask": ask, "bid_size": 1.0 + 29.0 * rng.random(size), "ask_size": 1.0 + 29.0 * rng.random(size),
        "updates": 1, "last": 100, "bid_10k": rng.random(size), "ask_10k": rng.random(size),
        "sell": np.where(sold, 15.0 * rng.random(size), 0.0), "buy": np.where(bought, 15.0 * rng.random(size), 0.0),
        "sell_low": np.where(sold, (bid - rng.choice([0, 0, 0, 0.1], size)).round(1), np.nan),
        "buy_high": np.where(bought, (ask + rng.choice([0, 0, 0, 0.1], size)).round(1), np.nan)})
    return arena.Market("X", pd.Timestamp("2023-02-03"), "linear", bid, ask, table["bid_size"].to_numpy(), table["ask_size"].to_numpy(),
                        (bid + ask) / 2.0, np.ones(size, bool), table)


def slow_fate(m: arena.Market, sign: int, k: int, rule: str) -> tuple:
    """One order, step by step."""
    own, shown, other = (m.bid, m.bid_size, m.ask) if sign > 0 else (m.ask, m.ask_size, m.bid)
    reached, traded = (m.table["sell_low"], m.table["sell"]) if sign > 0 else (m.table["buy_high"], m.table["buy"])
    price, ahead, queue, alone = own[k], shown[k], shown[k], False
    for j in range(k + 1, len(own)):
        touch = sign * (reached[j] - price) <= 0
        beyond = sign * (reached[j] - price) < 0 or sign * (other[j] - price) <= 0
        sold = traded[j] if touch else 0.0
        if alone:
            hit = touch or beyond
        else:
            hit = beyond or {"front": touch, "through": False}.get(rule, sold > ahead)
        if hit:
            return j, True
        if sign * (own[j] - price) > 0:
            return j, False
        alone = alone or own[j] != price
        if not alone:
            left = ahead - sold
            if rule == "middle":
                left *= min(1.0, shown[j] / max(queue - sold, 1e-12))
            ahead, queue = min(left, shown[j]), shown[j]
    return len(own), False


@pytest.mark.parametrize("seed", [1, 2, 3])
@pytest.mark.parametrize("sign", [1, -1])
def test_the_end_of_every_order(seed, sign):
    m, makers = made_up(seed, 700), STUDY.module("rules")
    makers.SHORT = 1 if seed == 1 else 24  # both ways of following the middle of the queue
    got = makers.fates(m, sign)
    for rule in arena.FILLS:
        slow = [slow_fate(m, sign, k, rule) for k in range(700)]
        assert np.array_equal(got[rule].end, [e for e, _ in slow]), rule
        assert np.array_equal(got[rule].filled, [f for _, f in slow]), rule


def test_the_end_agrees_with_the_common_yardstick():
    """While the price stays or falls behind the order, ``arena.rest`` without delay must fill it in the same step."""
    m, makers, rows = made_up(5), STUDY.module("rules"), np.arange(1300)
    rest = arena.rest(rows, np.ones(1300, int), m, life=10.0, delay=0.0)
    for rule in arena.FILLS:
        fate = makers.fates(m, 1)[rule]
        ours = fate.filled[rows] & (fate.end[rows] <= rows + 100)
        stays = np.array([(m.bid[k:e + 1] >= m.bid[k]).all() for k, e in zip(rows, fate.end[rows])])  # behind the market the rules differ a little
        used = ours & stays & ~rest["refused"].to_numpy()
        assert used.sum() > 300 and np.array_equal(rest[rule].to_numpy()[used], fate.end[rows][used])


def slow_quote(m, buy, sell, may_buy, may_sell, late):
    """The basic maker of the paper, step by step."""
    held, entry, live, wait, gains = 0, 0.0, {}, {}, []
    fate, may, price = {1: buy, -1: sell}, {1: may_buy, -1: may_sell}, {1: m.bid, -1: m.ask}
    for k in range(len(m.mid)):
        for side in (1, -1):
            if side in live and fate[side].end[live[side]] == k:
                sent = live.pop(side)
                if fate[side].filled[sent]:
                    paid = price[side][sent]
                    if held == 0:
                        held, entry = side, paid
                    else:
                        gains.append(held * (paid / entry - 1.0) * 1e4)
                        held = 0
        for side in (1, -1):
            if held == side:
                live.pop(side, None), wait.pop(side, None)
            elif side not in live:
                if side not in wait and may[side][k]:
                    wait[side] = k + late
                if wait.get(side) == k:
                    live[side] = wait.pop(side)
    return np.array(gains)


@pytest.mark.parametrize("late", [0, 2])
@pytest.mark.parametrize("rule", ["front", "middle", "back"])
def test_the_basic_maker(rule, late):
    m, makers, rng = made_up(9), STUDY.module("rules"), np.random.default_rng(0)
    fate = {sign: makers.fates(m, sign)[rule] for sign in (1, -1)}
    for may in (np.ones((2, len(m.mid)), bool), rng.random((2, len(m.mid))) < 0.3):
        got, slow = makers.quote(m, fate[1], fate[-1], *may, late=late), slow_quote(m, fate[1], fate[-1], *may, late)
        assert len(slow) > 20 and np.allclose(got.gain, slow)


@pytest.mark.parametrize("delay, order", [(0.0, "touch"), (0.3, "10k")])
def test_the_taker_agrees_with_the_common_yardstick(delay, order):
    m, rules = made_up(4), STUDY.module("rules")
    lean = rules.leaning(m, 0.5)
    imbalance = arena.imbalance(m)
    assert np.array_equal(lean, np.select([imbalance > 0.5, imbalance < -0.5], [1, -1], 0))
    trips = rules.take(m, 0.5, delay, order)
    assert len(trips.gain) > 100 and (trips.side[1:] == -trips.side[:-1]).all() and np.array_equal(trips.open[1:], trips.close[:-1])
    done = arena.take(np.where(lean == 0, np.nan, lean), m, delay, order)  # also closes the last position, at the end of the day
    last = arena.take(np.where(np.arange(len(lean)) < trips.close[-1] - round(delay * 10), np.nan, np.where(lean == 0, np.nan, lean)), m, delay, order)
    assert trips.gain.sum() == pytest.approx(done.gross - done.crossing - (last.gross - last.crossing), rel=2e-3, abs=2.0)


def test_the_taker_who_reads_every_quote():
    reduce = STUDY.module("reduce")
    q = reduce.Quotes(np.array([0, 5, 20, 21, 40, 300]), np.array([1000, 1000, 1010, 1010, 1020, 990]), np.array([1001, 1001, 1011, 1011, 1021, 991]),
                      np.array([0, 1, 0, -1, -1, 1], dtype=np.int8))
    got = reduce.round_trips(q, (0, 10))
    assert got["open"].tolist() == [5, 21] and got["close"].tolist() == [21, 300] and got["side"].tolist() == [1, -1]
    assert np.allclose(got["gain_0"], [(1010 / 1001 - 1) * 1e4, -(991 / 1010 - 1) * 1e4])
    assert np.allclose(got["gain_10"], [(1010 / 1001 - 1) * 1e4, -(991 / 1010 - 1) * 1e4])
    assert np.allclose(reduce.round_trips(q, (20,))["gain_20"], [(1020 / 1011 - 1) * 1e4, -(991 / 1020 - 1) * 1e4])


def long_market(seed: int = 0) -> arena.Market:
    m = made_up(seed, 12_000)
    return m._replace(table=m.table.assign(buy_orders=(m.table["buy"] > 0) * 2, sell_orders=(m.table["sell"] > 0) * 1))


def test_signals_do_not_see_the_future_and_treat_both_sides_alike():
    m, rules, rows = long_market(), STUDY.module("rules"), np.array([9001, 9500, 10_000])
    x = rules.features(m, 1, rows)
    cut = {name: getattr(m, name)[:10_001] for name in ("bid", "ask", "bid_size", "ask_size", "mid", "good")}
    assert np.allclose(rules.features(m._replace(table=m.table[:10_001], **cut), 1, rows), x, atol=1e-4)
    assert np.isfinite(x).all() and x.shape[1] == 156
    t = m.table  # the mirror image of the market: every price below what it was above, buyers become sellers
    mirror = m._replace(bid=1e4 / m.ask, ask=1e4 / m.bid, bid_size=m.ask_size, ask_size=m.bid_size, mid=1e4 / m.mid,
                        table=t.assign(buy=t["sell"], sell=t["buy"], buy_orders=t["sell_orders"], sell_orders=t["buy_orders"]))
    assert np.allclose(rules.features(mirror, -1, rows), x, atol=1e-3)


def test_the_label_of_a_reversal():
    m, rules = made_up(3), STUDY.module("rules")
    fate = rules.fates(m, -1)["middle"]
    got = rules.reversed_after(m, -1, np.arange(1400), fate)
    for k in range(1400):
        good = False
        if fate.filled[k] and fate.end[k] < len(m.mid):
            change = next((x for x in m.ask[fate.end[k]:] if x != m.ask[k]), m.ask[k])
            good = change < m.ask[k]
        assert got[k] == good


def test_the_model_finds_what_was_put_in():
    rules, rng = STUDY.module("rules"), np.random.default_rng(0)
    x, true = rng.normal(size=(40_000, 3)), np.array([1.0, -0.5, 0.0])
    y = rng.random(40_000) < 1.0 / (1.0 + np.exp(1.5 - x @ true))
    assert np.allclose(rules.logistic(x, y.astype(float)), [-1.5, *true], atol=0.06)
    fitted = rules.model(pd.DataFrame(3.0 * x + 7.0, columns=["a", "b", "c"]).assign(reversal=y), 0.1)
    assert (rules.score(fitted, 3.0 * x + 7.0) > fitted.loc["limit", "weight"]).mean() == pytest.approx(0.1, abs=0.001)


def test_averages_of_round_trips():
    code = STUDY.module("replicate")
    sums = pd.DataFrame({"time": pd.date_range("2024-02-12", periods=4, freq="h"), "a_gain": [1.0, 3.0, 0.0, 6.0], "a_n": [1, 1, 0, 2]})
    assert code.per_trip(sums, "a", [0, 0, 1, 2]).to_dict() == {0: 2.0, 2: 3.0}
    assert code.windows(sums, "a", 2).tolist() == [2.0, 3.0, 3.0]


def test_a_taker_who_looks_seldom():
    m, rules = made_up(6), STUDY.module("rules")
    imbalance, held, entry, gains = arena.imbalance(m), 0, 0.0, []
    for k in range(19, len(imbalance), 20):  # the ends of every second step of a second
        side = int(np.sign(imbalance[k])) if abs(imbalance[k]) > 0.5 else 0
        if side and side != held:
            price = m.ask[k] if side > 0 else m.bid[k]
            gains += [held * (price / entry - 1.0) * 1e4] if held else []
            held, entry = side, price
    assert len(gains) > 5 and np.allclose(rules.take(m, 0.5, 0.0, every=2.0).gain, gains)


def test_an_order_too_large_for_the_book_does_not_count():
    """Its hour would lose the gain of all round trips and keep their number."""
    rules = STUDY.module("rules")
    sums = rules.hourly("x", rules.Trips(np.array([0, 5, 9]), np.array([5, 9, 12]), np.ones(3), np.array([1.0, np.nan, 3.0])))
    assert sums["x_n"][0] == 2 and sums["x_gain"][0] == 4.0
