"""The forecasts of the predictable-horizon study on made-up books and numbers with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

STUDY = Study("predictable-horizon")
forecasts, replicate = STUDY.module("forecasts"), STUDY.module("replicate")


def averages(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    whole = np.hstack([x, y])
    return whole.T @ whole / len(x)


def day(rng, n=4000, p=5, slope=0.5):
    """Five predictors; only the second one matters, for the first of two moves."""
    x = rng.normal(size=(n, p))
    y = rng.normal(size=(n, 2))
    y[:, 0] += slope * x[:, 1]
    return x, y


def book(seconds: int, seed: int = 0) -> arena.Market:
    """A random walk whose next step follows the imbalance of the moment."""
    rng, n = np.random.default_rng(seed), seconds * 10
    push = rng.choice([-1.0, 1.0], n)
    mid = 100.0 + 0.01 * np.cumsum(np.append(0.0, push[:-1]) + rng.normal(size=n))
    bid_size, ask_size = np.where(push > 0, 9.0, 1.0), np.where(push > 0, 1.0, 9.0)
    table = pd.DataFrame({"flow": rng.normal(size=n), "flow_2to5": rng.normal(size=n), "flow_6to10": rng.normal(size=n),
                          "buy": rng.random(n), "sell": rng.random(n), "bid_5": 2 * bid_size, "ask_5": 2 * ask_size})
    return arena.Market("MADE", pd.Timestamp("2023-01-19"), "linear", mid - 0.005, mid + 0.005, bid_size, ask_size, mid, np.ones(n, bool), table)


def test_ridge_finds_the_slope_and_uses_only_its_columns():
    rng = np.random.default_rng(1)
    days = [averages(*day(rng)) for _ in range(4)]
    b = forecasts.fit(days, np.array([0, 1, 2]), p=5)
    assert b.shape == (5, 2)
    assert b[1, 0] == pytest.approx(0.5, abs=0.03)
    assert np.abs(b[[0, 2], 0]).max() < 0.03 and (b[3:] == 0).all()
    assert np.abs(b[:, 1]).max() < 0.01  # nothing to find: the penalty chosen on left-out days is heavy


def test_ridge_equals_the_textbook_formula():
    rng = np.random.default_rng(2)
    x, y = day(rng, n=300)
    total, used = averages(x, y), np.arange(5)
    for penalty, b in zip(forecasts.PENALTIES, forecasts._ridge(total, used, 5)):
        gram = x.T @ x / len(x)
        assert np.allclose(b, np.linalg.solve(gram + penalty * np.diag(np.diag(gram)), x.T @ y / len(x)))


def test_predictors_know_nothing_of_later_rows():
    m = book(1500)
    rows = forecasts.decisions(m)
    rows = rows[(rows > 7000) & (rows < 12000)]
    cut = 12000
    later = np.arange(len(m.mid)) >= cut
    other = m._replace(mid=np.where(later, m.mid * 1.01, m.mid), bid_size=np.where(later, 5.0, m.bid_size),
                       table=m.table.where(np.repeat(~later[:, None], m.table.shape[1], axis=1), 3.0))
    assert np.array_equal(forecasts.predictors(m, rows), forecasts.predictors(other, rows))
    assert np.array_equal(forecasts.size_of_moves(m, rows), forecasts.size_of_moves(other, rows))


def test_mirrored_book_gives_the_opposite_forecast():
    m = book(1500)
    rows = forecasts.decisions(m)[800:1200]
    t = m.table
    mirrored = m._replace(bid_size=m.ask_size, ask_size=m.bid_size, mid=m.mid, table=pd.DataFrame(
        {"flow": -t["flow"], "flow_2to5": -t["flow_2to5"], "flow_6to10": -t["flow_6to10"], "buy": t["sell"], "sell": t["buy"], "bid_5": t["ask_5"], "ask_5": t["bid_5"]}))
    kept = np.setdiff1d(np.arange(forecasts.PLAIN), forecasts.MOVES)  # the prices of this mirror are the same
    a, b = forecasts.predictors(m, rows), forecasts.predictors(mirrored, rows)
    assert np.allclose(a[:, kept], -b[:, kept])
    assert np.allclose(forecasts.network(a), -forecasts.network(-a))


def test_typical_size_is_the_root_mean_square_of_the_past():
    values = np.random.default_rng(3).normal(size=60000)
    rows = np.array([10, 5988, 5999, 40004])
    found = forecasts.typical(values, rows)
    seconds = values[9::10]
    assert np.isnan(found[:2]).all()
    assert found[2] == pytest.approx(np.sqrt(np.mean(seconds[:600] ** 2)))
    assert found[3] == pytest.approx(np.sqrt(np.mean(seconds[4000 - 3600:4000] ** 2)))


def test_a_day_without_a_book_gives_no_result_and_no_error():
    m = book(1500)
    empty = m._replace(good=np.zeros(len(m.mid), bool))
    rows, x, y = forecasts.sample(empty)
    assert len(rows) == len(x) == len(y) == 0
    kept = forecasts.wait(empty, rows, np.array([]))
    assert kept["wait_front"].isna().all()
    assert replicate.p_values(forecasts, kept, 12) is None


def test_confidence_set_drops_the_worse_models_and_keeps_equals():
    rng = np.random.default_rng(4)
    common = rng.normal(size=(200, 1))  # shared luck of a window does not matter
    losses = common + np.array([1.0, 0.5, 0.0, 0.0]) + 0.3 * rng.normal(size=(200, 4))
    p = forecasts.confidence_set(losses)
    assert p[0] == 0.0 and p[1] == 0.0
    assert p[2:].min() > 0.01 and p[2:].max() == 1.0


def test_a_day_without_any_fit_is_missing_and_not_a_horizon_of_zero():
    one = pd.DataFrame({"kind": "forecast", "hour": np.repeat(np.arange(23), 2), "horizon": np.tile([0.1, 0.2], 23), "n": 3000})
    kept = one.assign(**{name: 1.0 for name in replicate.NAMES})
    assert replicate.p_values(forecasts, kept, 12) is None
    kept["all"] = 0.9
    assert replicate.p_values(forecasts, kept, 12).shape == (2, 7)


def test_bootstrap_draws_whole_blocks_of_neighbours():
    weights = forecasts.draw_weights(6, 500, 3, 1) * 6
    assert np.allclose(weights.sum(axis=1), 6)
    for row in weights[:50]:
        assert any(np.allclose(row, sum(np.isin(np.arange(6), (np.arange(3) + start) % 6) for start in pair)) for pair in np.ndindex(6, 6))


def test_no_change_is_seldom_rejected_when_models_are_as_good():
    rng = np.random.default_rng(5)
    rejected = [forecasts.confidence_set(rng.normal(size=(23, 7)), draws=400, seed=k)[0] <= 0.01 for k in range(400)]
    assert np.mean(rejected) < 0.02


@pytest.mark.parametrize("p, answer", [([0, 0, 0.5, 0], 0.2), ([1, 0, 0, 0.3], 0.5), ([1, 1, 0, 0], 1.0), ([1, 1, 1, 1, 0], 0.0),
                                       ([0, 0, 0, 0, 0], 2.0), ([0, 1, 0, 0], 0.1), ([0.01, 0.009, 1, 1], 0.2)])
def test_longest_horizon_is_the_end_of_the_first_run(p, answer):
    assert forecasts.longest(p, (0.1, 0.2, 0.5, 1.0, 2.0)) == answer


def test_count_of_the_paper():
    average = replicate.paper(None).iloc[-1]
    assert average["Price changes ahead"] == pytest.approx(STUDY.effects["changes_ahead"]["published"], abs=0.005)
    assert average["Seconds ahead"] == pytest.approx(STUDY.effects["seconds_ahead"]["published"], abs=0.05)


def test_the_whole_chain_sees_exactly_as_far_as_the_book(monkeypatch):
    """The made-up price follows the imbalance for one step of 0.1 s: that is where its foreseen share must be largest and right."""
    monkeypatch.setattr(forecasts, "HORIZONS", (0.1, 1.0, 10.0))
    monkeypatch.setattr(forecasts, "TRADED", 10.0)
    days = []
    for seed in range(3):
        _, x, y = forecasts.sample(book(7200, seed))
        days.append(averages(x, y))
    b = forecasts.fit(days, forecasts.MODELS["all"])
    _, x, y = forecasts.sample(book(7200, 9))
    share = 1.0 - np.square(y - x @ b).sum(axis=0) / np.square(y).sum(axis=0)
    assert share[0] == pytest.approx(0.5, abs=0.03)  # half of the variance of a step
    assert share[1] == pytest.approx(0.05, abs=0.03)  # a tenth of that
    assert abs(share[2]) < 0.02
