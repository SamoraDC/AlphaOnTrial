"""The rule of Stoikov and Waeber against slow versions, and on made-up books whose answer is known."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

STUDY = Study("execution-timing")
TIMING, CODE = STUDY.module("timing"), STUDY.module("replicate")
STATES = TIMING.STATES
HOURS, GAP = 0.5, 60.0


def lasting(rng: np.random.Generator, size: int, stay: float = 0.97) -> np.ndarray:
    """An imbalance that keeps its value for a while and then draws a new one: a Markov chain."""
    fresh = rng.random(size) > stay
    fresh[0] = True
    return rng.uniform(0.02, 0.98, size)[np.maximum.accumulate(np.where(fresh, np.arange(size), 0))]


def made_up(share: np.ndarray, mid: np.ndarray, rng: np.random.Generator, bid_10k: object = 0.0, ask_10k: object = 0.0) -> arena.Market:
    size = len(mid)
    bid, ask, bid_size, ask_size = mid - 0.005, mid + 0.005, 100.0 * share, 100.0 * (1.0 - share)
    sold, bought = rng.random(size) < 0.2, rng.random(size) < 0.2
    table = pd.DataFrame({
        "bid": bid, "ask": ask, "updates": 1, "last": 50, "sell": np.where(sold, 20.0 * rng.random(size), 0.0),
        "buy": np.where(bought, 20.0 * rng.random(size), 0.0), "sell_low": np.where(sold, bid, np.nan), "buy_high": np.where(bought, ask, np.nan)})
    table["bid_10k"], table["ask_10k"] = bid_10k, ask_10k
    return arena.Market("X", pd.Timestamp("2023-02-03"), "linear", bid, ask, bid_size, ask_size, mid, np.ones(size, bool), table)


def answers(m: arena.Market) -> dict:
    states = TIMING.bucket(TIMING.share(m)[TIMING.split(m, HOURS, GAP)[0]])
    counts = {key: TIMING.transitions(states, arena.steps(key or TIMING.STEP)) for key in TIMING.LATE}
    return TIMING.evaluate(m, TIMING.regions(counts), None, HOURS, GAP)


def test_transitions_count_both_sides():
    states = np.random.default_rng(1).integers(-1, STATES, 400)
    slow = np.zeros((STATES, STATES))
    for now, later in zip(states[:-3], states[3:]):
        if now >= 0 and later >= 0:
            slow[now, later] += 1
            slow[STATES - 1 - now, STATES - 1 - later] += 1
    assert np.array_equal(TIMING.transitions(states, 3), slow)
    assert np.allclose(TIMING.chances(slow).sum(axis=1), 1.0)


def expected(rule: np.ndarray, chance: np.ndarray, cost: np.ndarray) -> np.ndarray:
    """Average cost of a rule, by going backwards; the last decision always trades."""
    value = cost
    for trade in rule[:-1][::-1]:
        value = np.where(trade, cost, chance @ value)
    return value


def test_no_other_rule_beats_the_region():
    rng = np.random.default_rng(2)
    chance = rng.random((STATES, STATES)) ** 6 + np.eye(STATES) * 3.0
    chance /= chance.sum(axis=1, keepdims=True)
    cost = TIMING.middle()
    best = TIMING.region(chance, cost, 30)
    assert best[-1].all() and (best[1:] >= best[:-1]).all()  # it grows towards the end, as the proof says
    lowest = expected(best, chance, cost)
    for _ in range(200):
        level = np.sort(rng.random(31))[:, None] if rng.random() < 0.5 else rng.random((31, STATES))
        assert (lowest <= expected(cost[None, :] <= level, chance, cost) + 1e-12).all()


@pytest.mark.parametrize("delay", [0.0, 0.1, 2.0])
def test_the_order_is_sent_at_the_first_good_row(delay):
    rng = np.random.default_rng(3)
    states, starts = rng.integers(-1, STATES, 6000), np.array([0, 700, 5000])
    table = rng.random((121, STATES)) < 0.004
    last, d = arena.steps(TIMING.WINDOW), arena.steps(delay)
    for start, got in zip(starts, TIMING.chosen(states, starts, table, delay)):
        slow = next((k + d for k in range(last - d + 1) if states[start + k] >= 0 and table[k // 5, states[start + k]]), last)
        assert got == slow


def test_a_fair_game_saves_what_the_imbalance_says():
    """Price plus 0.02 times imbalance never changes: the saving is 0.02 times the distance of the imbalance at the sale from one half."""
    rng = np.random.default_rng(4)
    share = lasting(rng, 150_000)
    out = answers(made_up(share, 100.0 - 0.02 * share, rng))
    assert out["sold"] < 0.2
    assert out["mid_0.0"] == pytest.approx(2.0 * (0.5 - out["sold"]), rel=0.01) and out["best_0.0"] == pytest.approx(out["mid_0.0"], rel=0.01)
    assert out["mid_0.0"] > out["mid_0.1"] > out["mid_1.0"] > 0
    assert out["spread_bp"] == pytest.approx(1.0, rel=0.01)


def test_noise_saves_nothing_and_a_dearer_book_costs():
    """The price does not listen to the imbalance; the book takes 1 basis point more from whoever trades against the thin side."""
    rng = np.random.default_rng(5)
    share, mid = lasting(rng, 150_000), 100.0 + 0.0005 * np.cumsum(rng.choice([-1.0, 1.0], 150_000))
    out = answers(made_up(share, mid, rng, np.where(share < 0.5, 1.0, 0.0), np.where(share > 0.5, 1.0, 0.0)))
    error = out["deviation"] / np.sqrt(out["windows"])
    assert abs(out["best_0.0"]) < 4 * error and abs(out["placebo"]) < 4 * error
    assert -0.7 < out["book_0.0"] - out["best_0.0"] < -0.3  # 1 at the moment of the rule against 1/2 at the end
    assert out["usual_10"] == pytest.approx(0.5, abs=0.01)  # both sides at one moment: the half-spread


def test_buying_and_selling_mirror_each_other():
    rng = np.random.default_rng(6)
    share, steps = lasting(rng, 150_000), 0.0005 * np.cumsum(rng.choice([-1.0, 1.0], 150_000))
    one, two = (answers(made_up(s, p, np.random.default_rng(7))) for s, p in ((share, 100.0 + steps), (1.0 - share, 100.0 - steps)))
    assert one["best_0.1_sell"] == pytest.approx(two["best_0.1_buy"], rel=0.02) and one["best_0.1"] == pytest.approx(two["best_0.1"], rel=0.02)


def test_the_fee_takes_only_its_share_of_the_saving():
    names = [f"{kind}_{delay}" for delay in TIMING.LATE for kind in ("best", "mid", "book")] + ["placebo", "deviation", "owner_10", "owner_60", "usual_10", "usual_60"]
    names += [f"{name}_{rule}" for rule in arena.FILLS for name in ("wait", "both")]
    row = {name: 1.0 for name in names} | {f"book_{delay}_{side}": value for delay in TIMING.LATE for side, value in (("sell", 3.0), ("buy", 1.0))}
    row |= {f"filled_wait_{rule}": 0.6 for rule in arena.FILLS} | {f"filled_both_{rule}": 0.4 for rule in arena.FILLS}
    out = CODE.completed(pd.DataFrame([{"day": pd.Timestamp("2023-02-03"), "spread_bp": 2.0, **row}]), TIMING, "regular").iloc[0]
    fee = CODE.fees.fee("bybit", "linear", "regular", "2023-02-03")
    assert out["net_0.1"] == pytest.approx((3.0 * (1 - fee.taker / 1e4) + 1.0 * (1 + fee.taker / 1e4)) / 2)
    assert out["beyond_back"] == pytest.approx(-0.2 * (fee.taker - fee.maker)) and out["share_best_0.0"] == 50.0 and out["share_owner_10"] == -50.0
