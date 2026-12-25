"""The estimators of the study of the next trade's side, on made-up orders and books with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena, books
from paperlab.study import Study

STUDY = Study("next-trade-sign")
model = STUDY.module("model")
PLAN = {"learn_hours": 0.5, "gap_minutes": 1.0, "least_orders": 100, "most_orders": 100000, "hold": 10.0, "sure": 0.8}


def made_day(seed: int = 0, seconds: int = 3600, pull: float = 3.0, step: float = 0.0):
    """
    One order every second or so. The longer queue calls the side: log-odds of ``pull`` times the imbalance. The price rises by ``step`` after
    each buyer and falls after each seller.
    """
    rng, n = np.random.default_rng(seed), seconds * 10
    queue = np.repeat(rng.uniform(-0.9, 0.9, n // 10), 10)
    time = np.sort(rng.choice(np.arange(20, n - 20), seconds, replace=False)) * 100.0 + 50.0
    row = (time // 100).astype(int) - 1  # the book of the step before, sent at its end
    side = np.where(rng.random(len(time)) < 1.0 / (1.0 + np.exp(-pull * queue[row])), 1, -1)
    push = np.zeros(n)
    push[row + 1] = side * step
    mid = 100.0 + np.cumsum(push)
    bid, ask, bid_size, ask_size = mid - 0.005, mid + 0.005, 10.0 * (1.0 + queue), 10.0 * (1.0 - queue)
    last = np.full(n, 100)
    orders = pd.DataFrame({"time": time, "side": side.astype(np.int8), "size": 1.0, "price": np.where(side > 0, ask[row], bid[row]), "fills": 1,
                           "bid": bid[row], "ask": ask[row], "bid_size": bid_size[row], "ask_size": ask_size[row]})
    orders["worst"] = orders["price"]
    table = books.on_grid(orders, last).assign(updates=1, last=last)
    m = arena.Market("MADE", pd.Timestamp("2023-01-19"), "linear", bid, ask, bid_size, ask_size, mid, np.ones(n, bool), table)
    return m, orders


def test_the_fading_sum_equals_the_long_way():
    rng = np.random.default_rng(1)
    time, jump = np.cumsum(rng.exponential(300.0, 200)), rng.random(200)
    slow = [sum(jump[j] * np.exp(-2.0 * (time[i] - time[j]) / 1000.0) for j in range(i)) for i in range(200)]
    assert model.decayed(time, jump, 2.0) == pytest.approx(slow)
    assert len(model.decayed(np.array([]), np.array([]), 2.0)) == 0


def test_the_hawkes_model_finds_its_parameters():
    rng, end = np.random.default_rng(2), 20000.0  # seconds; each order calls 0.5 others on average, within 0.2 s
    waves = [rng.uniform(0.0, end, rng.poisson(0.5 * end))]
    while len(waves[-1]):
        parents = np.repeat(waves[-1], rng.poisson(0.5, len(waves[-1])))
        waves.append(parents + rng.exponential(1.0 / 5.0, len(parents)))
    time = np.sort(np.concatenate(waves))
    mu, alpha, beta = model.hawkes(1000.0 * time[time < end], 1000.0 * end)
    assert mu == pytest.approx(0.5, rel=0.05)
    assert alpha / beta == pytest.approx(0.5, abs=0.03)
    assert beta == pytest.approx(5.0, rel=0.15)


def test_the_hawkes_model_survives_orders_that_never_come_close_together():
    mu, alpha, beta = model.hawkes(3000.0 * np.arange(300.0), 900000.0)  # one order every three seconds, as on a day with little trade
    assert np.isfinite([mu, alpha, beta]).all() and mu > 0 and alpha >= 0
    assert mu + alpha / beta * mu == pytest.approx(1.0 / 3.0, rel=0.2)


def test_the_ratio_model_learns_without_knowing_the_activity():
    """Orders of two kinds as thinned Poisson processes: the common activity changes a hundredfold and is never shown to the model."""
    rng, n = np.random.default_rng(3), 400000
    x = np.column_stack([np.ones(n), rng.uniform(-1, 1, n)])
    activity = np.where(x[:, 1] > 0, 0.1, 0.001) * rng.random(n)  # and is related to the covariate
    buys, sells = activity * np.exp(x @ [0.4, 1.0]), activity * np.exp(x @ [0.1, -0.5])
    draw = rng.random(n)
    side = np.where(draw < buys, 1.0, np.where(draw < buys + sells, -1.0, 0.0))
    assert model.logit(x[side != 0], side[side != 0]) == pytest.approx([0.3, 1.5], abs=0.12)


def test_learning_and_judging_find_what_the_queue_says():
    m, orders = made_day()
    d = model.day_of(m, orders)
    assert len(d.time) == len(orders) and np.allclose(d.imbalance, ((d.m.bid_size - d.m.ask_size) / 20.0)[d.row])
    fit = model.learn(d, PLAN)
    assert fit["state_imbalance"] == pytest.approx(3.0, abs=0.5) and abs(fit["state_last"]) < 0.2
    out = model.judged(d, fit, fit * np.nan, PLAN, (1.0, 10.0))
    best = 100.0 * np.mean(1.0 / (1.0 + np.exp(-3.0 * np.abs(np.linspace(-0.9, 0.9, 1001)))))
    assert out["hit_state"] == pytest.approx(best, abs=3.0) and out["hit_imbalance"] == pytest.approx(best, abs=3.0)
    assert abs(out["hit_last"] - 50.0) < 4.0 and abs(out["hit_chance"] - 50.0) < 4.0  # the placebo finds nothing
    assert out["hit_simple"] == out["hit_imbalance"] and np.isnan(out["hit_old"])
    assert out["turn_last"] == 0.0
    assert abs(out["move_expected_1.0"]) < 1e-9 and out["loss_expected_10.0"] == pytest.approx(-0.5, abs=0.01)  # they paid half of the spread


def test_a_price_that_follows_the_orders_hurts_the_waiting_side():
    m, orders = made_day(step=0.01)
    d = model.day_of(m, orders)
    fit = model.learn(d, PLAN)
    out = model.judged(d, fit, fit, PLAN, (1.0, 10.0))
    assert out["loss_expected_1.0"] > 0.3 and out["loss_expected_1.0"] == pytest.approx(out["move_expected_1.0"] - out["paid_expected"])
    assert out["hit_old"] == out["hit_state"]


def test_what_a_trader_sees_holds_nothing_of_later():
    m, orders = made_day()
    d = model.day_of(m, orders)
    fit = model.learn(d, PLAN)
    whole, cut = model.at_steps(d, fit), 25000
    before = orders["time"] <= d.shown[cut - 1]
    changed = m._replace(bid_size=np.where(np.arange(len(m.mid)) < cut, m.bid_size, 1.0))
    other = model.at_steps(model.day_of(changed, orders.assign(side=np.where(before, orders["side"], 1))), fit)
    for name, values in whole.items():
        assert np.array_equal(values[:cut], other[name][:cut], equal_nan=True), name
    # just before an order both views agree, since no other order came between the book and the order
    fresh = np.flatnonzero(np.append(np.inf, np.diff(d.time)) > 200.0)[1:]
    exact = model.at_orders(d, fit)
    for name in ("imbalance", "last", "last_wide"):
        assert np.array_equal(whole[name][d.row[fresh]], exact[name][fresh]), name
