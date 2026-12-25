"""The estimators of the study of realized spreads, on made-up days with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

STUDY = Study("realized-spread-term")
REDUCE, CODE = STUDY.module("reduce"), STUDY.module("replicate")


def day(seed: int, mid: np.ndarray, gaps: float = 0.2) -> arena.Market:
    """Books at the phase of 30 ms, some of them missing, around a given mid-price."""
    rng, n = np.random.default_rng(seed), len(mid)
    updates = (rng.random(n) >= gaps).astype(float)
    updates[0] = 1
    shown = mid[np.maximum.accumulate(np.where(updates > 0, np.arange(n), 0))]
    bid, ask = shown - 0.01, shown + 0.01
    table = pd.DataFrame({"updates": updates, "last": np.where(updates > 0, 30, -1), "bid": bid, "ask": ask})
    table[["bid_10k", "ask_10k"]] = 2.0
    size = np.full(n, 5.0)
    return arena.Market("X", pd.Timestamp("2023-02-03"), "linear", bid, ask, size, size, shown, arena.usable(bid, ask, updates), table)


def orders(m: arena.Market, time: np.ndarray, side: np.ndarray, size: np.ndarray) -> pd.DataFrame:
    row = REDUCE.latest_book(time, m)
    bid, ask = m.bid[row], m.ask[row]
    return pd.DataFrame({"time": time, "side": side, "size": size, "price": np.where(side > 0, ask, bid), "bid": bid, "ask": ask})


def test_the_book_of_an_instant_is_the_last_one_sent():
    m = day(1, np.arange(400.0) + 100)
    sent = [100 * k + 30 for k in range(400) if m.table["updates"][k] > 0]
    for time in (29.0, 30.0, 130.0, 131.5, 2000.0, 12_345.6, 39_999.0):
        row = REDUCE.latest_book(np.array([time]), m)[0]
        before = [t for t in sent if t <= time]
        assert (row == -1) if not before else m.mid[row] == 100 + (before[-1] - 30) / 100


def test_realized_spreads_against_a_slow_version():
    rng = np.random.default_rng(2)
    m = day(2, 100 + np.cumsum(rng.normal(0, 0.01, 9000)))
    m.good[2000:2040] = False
    time = np.sort(rng.uniform(0, 900_000, 300))
    side = rng.choice([-1, 1], 300)
    own = orders(m, time, side, rng.integers(1, 9, 300))
    got = REDUCE.realized(own, m)
    sent = np.flatnonzero(m.table["updates"].to_numpy() > 0) * 100 + 30
    kept = 0
    for k, order in own.iterrows():
        rows = []
        for h in (0.0, *REDUCE.HORIZONS):
            now = order["time"] + 1000 * h
            past = sent[sent <= now]
            # the state between two messages is that of the last one, but it is too old after five seconds
            rows.append(int(now // 100 if now % 100 >= 30 else now // 100 - 1) if len(past) and now < 900_000 else -1)
        if min(rows) < 0 or not all(m.good[r] for r in rows):
            assert k not in got.index
            continue
        kept += 1
        before = (order["bid"] + order["ask"]) / 2
        assert np.isclose(got.loc[k, "dollars"], order["size"] * order["price"])
        for h, row in zip(REDUCE.HORIZONS, rows[1:]):
            assert np.isclose(got.loc[k, h], order["side"] * (order["price"] - m.mid[row]) / before * 1e4)
    assert 50 < kept == len(got) < 300


def test_the_curve_and_its_line_find_a_known_impact():
    """After every order the mid-price goes on in its direction by 0.004 per 0.1 s for a second: 0.4 bp of a price of 100 each time."""
    n, start = 20_000, np.arange(100, 13_000, 20)
    push = np.zeros(n)
    side = np.random.default_rng(3).choice([-1.0, 1.0], len(start))
    for j in range(1, 11):
        push[start + j] += 0.004 * side
    m = day(3, 100 + np.cumsum(push), gaps=0.0)
    got = REDUCE.realized(orders(m, start * 100.0 + 50, side, np.ones(len(start))), m)
    curve = got[list(REDUCE.HORIZONS)].mean().to_numpy()
    assert np.allclose(curve[:10], 1.0 - 0.4 * np.arange(1, 11), atol=0.01)
    fall, at_once = CODE.line(np.array(REDUCE.FIRST_SECOND), curve[None, :10])
    assert np.allclose((fall[0], at_once[0]), (4.0, 1.0), atol=0.02)
    # the order of the next two seconds pushes at random: nothing more is lost on average
    assert abs(curve[10] + 3.0) < 0.1


def test_together_adds_up_dollars():
    frame = pd.DataFrame({"day": pd.to_datetime(["2023-02-03"] * 2), "all_1.0": [1.0, -2.0], "dollars": [300.0, 100.0]})
    assert CODE.together(frame, 1.0).tolist() == [0.25]


def test_a_resting_order_and_its_way_out():
    """In every step somebody trades just beyond the best prices of the step before, so orders that wait there are filled under every rule."""
    n = 40_000
    mid = 100 + np.cumsum(np.random.default_rng(5).choice([-0.01, 0.0, 0.01], n))
    m = day(5, mid, gaps=0.0)
    trades = pd.DataFrame({"sell_low": np.append(np.nan, m.bid[:-1]) - 0.005, "sell": 1.0, "buy_high": np.append(np.nan, m.ask[:-1]) + 0.005, "buy": 1.0})
    m = m._replace(table=m.table.join(trades))
    got = REDUCE.resting(m)
    assert got["filled_front"] >= got["filled_middle"] >= got["filled_back"] >= got["filled_through"] > 0.5
    # half of a spread of 2 bp, and 2 bp for walking through the book, on the way out
    assert got["leave_back_1"] == pytest.approx(3.0, abs=0.05)
    assert got["made_front_1"] >= got["made_through_1"] - 0.05


@pytest.mark.parametrize("times", [[], [86_300_000.0]])
def test_a_day_without_a_usable_order_gives_missing_values(monkeypatch, times):
    m = day(6, np.full(864_000, 100.0), gaps=0.0)
    own = orders(m, np.array(times), np.ones(len(times)), np.ones(len(times))).assign(hidden=0.0, bid_size=5.0, ask_size=5.0)
    monkeypatch.setattr(REDUCE.arena, "market", lambda *_: m)
    monkeypatch.setattr(REDUCE.books, "read", lambda *_: own)
    got = REDUCE.trades("X", "2023-02-03")
    assert got["orders"] == got["dollars"] == 0 and np.isnan(got["all_1.0"]) and np.isnan(got["each_1.0"])
    known = {name: [value, 1.0] for name, value in got.items() if name.startswith(("all_", "each_"))}
    frame = pd.DataFrame({**known, "dollars": [0.0, 50.0], "day": pd.Timestamp("2023-02-03")})
    assert CODE.together(frame, 1.0).tolist() == [1.0]  # the contract without orders does not count
