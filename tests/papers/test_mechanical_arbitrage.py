"""The gaps of the study against slow versions, on made-up books; nothing here reads market data."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena, books, stats
from paperlab.study import Study

STUDY = Study("mechanical-arbitrage")
CODE, REPLICATE = STUDY.module("pairs"), STUDY.module("replicate")


def market(kind: str, mid: np.ndarray, spread: float, phase: int, good=None) -> arena.Market:
    size = len(mid)
    bid, ask = mid * (1 - spread / 2e4), mid * (1 + spread / 2e4)
    table = pd.DataFrame({"last": np.full(size, phase), "bid_10k": 0.1, "ask_10k": 0.2, "updates": 1}, index=range(size))
    dollars = np.full(size, 30_000.0)
    sizes = dollars if kind == "inverse" else dollars / mid
    return arena.Market("X", pd.Timestamp("2023-02-03"), kind, bid, ask, sizes, sizes, mid, np.ones(size, bool) if good is None else good, table)


def joined(a: arena.Market, b: arena.Market):
    parts = ((b.mid / a.mid - 1) * 1e4, (b.bid / a.ask - 1) * 1e4, (b.ask / a.bid - 1) * 1e4)
    return CODE.Pair(a, b, *parts, a.good & b.good)


def world(seed: int, size: int = 4000, late: int = 7, kind: str = "inverse", often: float = 0.01):
    """b repeats a with jumps after ``late`` rows; a now and then jumps by some basis points."""
    rng = np.random.default_rng(seed)
    path = np.cumsum(np.where(rng.random(size) < often, rng.normal(0, 4, size), 0.0))
    a = 20_000 * np.exp(path / 1e4)
    b = 20_010 * np.exp(np.append(np.zeros(late), path[:-late]) / 1e4)
    good = rng.random(size) > 0.002
    return joined(market("linear", a, 0.1, 20, good), market(kind, b, 0.2, 60))


def test_the_usual_distance_leaves_out_the_present():
    rng = np.random.default_rng(1)
    x, good = rng.normal(size=300), rng.random(300) > 0.05
    got = CODE.usual(x, good, 2.0)
    for k in range(300):
        rows = [j for j in range(k - 20, k) if j >= 0 and good[j]]
        assert np.isclose(got[k], np.mean(x[rows]) if k >= 20 and len(rows) >= 18 else np.nan, equal_nan=True)


@pytest.mark.parametrize("wait, longest", [(1, 30), (2, 5)])
def test_gaps_one_by_one(wait, longest):
    p = world(2)
    average, cut = CODE.usual(p.mid, p.good, 20.0), 0.4
    expected = []
    for side in (1, -1):
        excess = [np.nan_to_num((p.bid[k] - average[k]) if side > 0 else (average[k] - p.ask[k]), nan=-1) if p.good[k] else -1 for k in range(len(p.mid))]
        k = 0
        while k < len(excess):
            if excess[k] <= 0:
                k += 1
                continue
            end = k
            while end < len(excess) and excess[end] > 0:
                end += 1
            wide = [j for j in range(k, end) if excess[j] >= cut]
            if wide:
                enter = next((j for j in range(k, end) if j - wait >= k and all(excess[i] >= cut for i in range(j - wait, j + 1))), -1)
                leave = -1
                if enter >= 0:
                    leave = next((j for j in range(enter + 1, min(enter + longest + 1, len(excess)))
                                  if p.good[j] and side * (p.mid[j] - average[enter]) <= 0), enter + longest)
                    leave = leave if leave < len(excess) and p.good[leave] else -1
                expected.append((side, wide[0], end, enter, leave))
            k = end
    got = CODE.gaps(p, average, cut, wait, longest)
    assert len(expected) > 20 and (got["enter"] >= 0).sum() > 10
    assert sorted(map(tuple, got[["side", "start", "end", "enter", "leave"]].to_numpy().tolist())) == sorted(expected)


def test_a_late_contract_pays_the_promised_profit():
    """b does what a did 0.7 s before: the first contract opens every gap, and what is promised is about what is kept."""
    p = world(3, size=60_000, often=0.002)
    average = CODE.usual(p.mid, p.good, 100.0)
    found = CODE.gaps(p, average, 0.4, 1, 200)
    found = found[(found["enter"] >= 0) & (found["leave"] >= 0)].reset_index(drop=True)
    got = CODE.earned(p, average, found)
    assert got["good_arbs"] > 0.6 and got["led_by_a"] > 0.95 and abs(got["seconds"] - 0.7) < 0.11
    assert 0.75 * got["expected"] < got["realised"] <= got["expected"]
    assert np.isclose(got["touch_0.0"], 0.3, atol=1e-3) and np.isclose(got["10k_0.0"], 0.3 + 0.6, atol=1e-3)  # four halves, four walks
    assert got["realised"] + 0.15 < got["gross_0.0"] < 1.35 * got["expected"] + 0.15  # prices jump beyond the usual distance
    assert abs(got["gross_1.0"]) < 0.5 * got["gross_0.0"]  # after 0.7 s nothing is left but the slow average
    assert np.isclose(got["room"], 30_000, rtol=0.01)


def test_without_a_way_back_a_gap_loses_the_half_spreads():
    """The distance is a random walk: at mid-prices nothing is earned, and what is kept is minus the half-spreads or less, although every gap promises a profit."""
    left, promised, kept = [], [], []
    for seed in range(200):
        rng = np.random.default_rng(seed)
        a = np.full(6000, 20_000.0)
        b = a * np.exp(np.cumsum(rng.normal(0, 0.1, 6000)) / 1e4)
        p = joined(market("linear", a, 0.1, 20), market("inverse", b, 0.3, 60))
        average = CODE.usual(p.mid, p.good, 10.0)
        found = CODE.gaps(p, average, 0.4, 1, 100)
        found = found[(found["enter"] >= 0) & (found["leave"] >= 0)].reset_index(drop=True)
        got = CODE.earned(p, average, found)
        kept.append(got["realised"])
        left.append(len(found) * got["gross_0.0"])
        promised.append(got["expected"])
    assert min(promised) > 0.4 and abs(np.mean(left)) < 3.0 * np.std(left) / 200 ** 0.5
    assert -0.35 < np.mean(kept) < -0.2


@pytest.mark.parametrize("kind", ["inverse", "spot"])
def test_stale_orders_lose_what_the_market_moves(monkeypatch, kind):
    """All market orders hit a gap and are right about the next 5 s, or come when there is no gap and are wrong by the half-spread."""
    p = world(4, kind=kind)
    every = CODE.gaps(p, CODE.usual(p.mid, p.good, 20.0), 0.4, 1, 200)
    rows, side = every["start"].to_numpy() + 1, every["side"].to_numpy()
    keep = (every["end"] - every["start"] > 2).to_numpy() & (rows + 60 < len(p.mid))
    rows, side = rows[keep], side[keep]
    time = 100.0 * rows + 30.0  # after the later photograph of the row in which the gap opened (60 ms)
    price = np.where(side > 0, p.b.bid[rows], p.b.ask[rows])
    size = np.full(len(rows), 1000.0) if kind == "inverse" else 1000.0 / price
    orders = pd.DataFrame({"time": np.r_[time, time], "side": np.r_[-side, side], "price": np.r_[price, price], "size": np.r_[size, size]}).sort_values("time")
    monkeypatch.setattr(books, "read", lambda *a: orders)
    got = CODE.hit(p, every)
    later = p.b.mid[rows + 50]
    assert np.isclose(got["sniped"], np.mean(-side * (later / price - 1)) * 1e4) and np.isclose(got["other"], -got["sniped"])
    assert got["sniped"] > 1 and np.isclose(got["sniped_share"], 0.5)


@pytest.mark.parametrize("symbol, kind, day", [("BTCUSD", "inverse", "2023-02-18"), ("ETHUSDT", "spot", "2025-06-07")])
def test_a_whole_day_and_the_signal(monkeypatch, symbol, kind, day):
    """Every kind of pair goes through all the code; the signal expects b to follow and a to stay."""
    p = world(5, size=40_000, kind=kind)
    monkeypatch.setattr(arena, "market", lambda s, d, k="linear": (p.a if k == "linear" else p.b)._replace(symbol=s, day=pd.Timestamp(d)))
    monkeypatch.setattr(CODE, "tau", lambda *a: 20.0)
    monkeypatch.setattr(CODE, "hit", lambda *a: {})
    got = CODE.day(symbol, kind, day, 0.41, 0.99)
    assert got["gaps"] > 20 and got["expected"] > 0.41 and got["one_book"] < 0.2
    assert CODE.partner(symbol, kind) == ("BTCUSDT" if kind == "inverse" else symbol, "linear")
    signal = CODE.behind(arena.market(symbol, day, kind))
    follows = arena.correlation(arena.skill(signal, p.b, (1.0,), every=0.1))[1.0]
    leads = arena.correlation(arena.skill(-signal, p.a, (1.0,), every=0.1))[1.0]
    assert follows > 0.5 and abs(leads) < 0.1


def test_correlation_with_photographs_at_two_moments():
    """One price, photographed at two moments: the plain correlation is too low, the one over overlapping intervals is one."""
    fine = 100 * np.exp(np.cumsum(np.random.default_rng(6).normal(0, 1e-5, 200_000)))
    early, late = fine[::10], fine[4::10]
    assert abs(CODE.correlation(early, late, 0.1) - 0.6) < 0.03 and abs(CODE.overlapping(early, late) - 1.0) < 0.03
    assert CODE.correlation(early, late, 10.0) > 0.98
    slow = CODE.returns(fine[:5000], 20, True)
    assert np.isclose(slow[0], fine[20 + 0:40].mean() / fine[:20].mean() - 1, rtol=1e-6)


def test_exact_times():
    a = pd.DataFrame({"time": [0, 10, 500, 900], "bid": [100.0, 100.0, 101.0, 101.0], "ask": [100.1, 100.2, 101.1, 101.1]})
    b = pd.DataFrame({"time": [5, 530, 950], "bid": [100.0, 101.0, 101.0], "ask": [100.1, 101.1, 101.2]})
    t = CODE.together(a, b)
    assert t["time"].tolist() == [5, 10, 500, 530, 900, 950]
    assert np.isclose(t["bid"][2], (100.0 / 101.1 - 1) * 1e4) and np.isclose(t["ask"][3], (101.1 / 101.0 - 1) * 1e4)
    time, value = t["time"].to_numpy(float), t["mid"].to_numpy()
    got = CODE.usual_in_time(time, value, 0.4)
    slow = [np.mean([value[np.searchsorted(time, x, side="right") - 1] for x in np.arange(u - 400, u) + 0.0]) if u - 400 >= 5 else np.nan for u in time]
    assert np.allclose(got, slow, equal_nan=True)
    start, end = CODE.runs(np.array([-1, 0.2, 0.5, 0.1, 0.6, -1, 0.3, -1, 0.9]), 0.4)
    assert start.tolist() == [2, 8] and end.tolist() == [5, 9]


def test_correlation_of_two_daily_numbers():
    rng, wrong, right = np.random.default_rng(7), 0, []
    for _ in range(400):
        x = rng.lognormal(size=86)
        test = REPLICATE.together(x, rng.normal(size=86))
        wrong += abs(test.t) > stats.quantile(0.975, test.freedom)
        right.append(REPLICATE.together(x, x + rng.normal(size=86)).estimate)
    assert wrong / 400 < 0.08 and 0.7 < np.mean(right) < 0.95
    y = x + 1
    assert np.isclose(REPLICATE.together(x, y).estimate, np.corrcoef(x, y)[0, 1])
