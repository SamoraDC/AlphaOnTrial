"""The features, the regression from sums and the rule of papers/bitcoin-lead-lag on made-up markets with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

study = Study("bitcoin-lead-lag")
features, replicate = study.module("features"), study.module("replicate")
SIZE = 20_000


def world(monkeypatch, seed: int, lag: int = 3, change_after: int = SIZE):
    """
    A random leader on Binance and a contract on Bybit whose mid-price takes over a tenth of the leader's last ``lag`` moves each. The
    moves after ``change_after`` come from another seed.
    """
    rng, other = np.random.default_rng(seed), np.random.default_rng(seed + 1000)
    draw = lambda make: np.concatenate([make(rng)[:change_after], make(other)[change_after:]])  # noqa: E731
    news = draw(lambda g: g.normal(size=SIZE))
    slow = sum(np.r_[np.zeros(k), news[:SIZE - k]] for k in range(1, lag + 1)) * 0.1 + draw(lambda g: 0.1 * g.normal(size=SIZE))
    leader, mid = 1000.0 * np.exp(np.cumsum(news) * 1e-5), 1000.0 * np.exp(np.cumsum(slow) * 1e-5)
    table = pd.DataFrame({"bid": mid - 0.01, "ask": mid + 0.01, "updates": 1.0, "last": 40, "buy": draw(lambda g: g.integers(0, 9, SIZE)),
                          "sell": draw(lambda g: g.integers(0, 9, SIZE)), "bid_size": draw(lambda g: g.integers(1, 9, SIZE)),
                          "ask_size": draw(lambda g: g.integers(1, 9, SIZE)),
                          **{f"{s}_{o}": draw(lambda g: g.random(SIZE)) for s in ("bid", "ask") for o in ("10k", "400k")}})
    m = arena.Market("XRPUSDT", pd.Timestamp("2023-02-03"), "linear", mid - 0.01, mid + 0.01, table["bid_size"].to_numpy(float),
                     table["ask_size"].to_numpy(float), mid, np.ones(SIZE, bool), table)
    at = 100.0 * np.arange(SIZE)
    tape = pd.DataFrame({"time": at + 4.0, "side": draw(lambda g: g.choice([-1, 1], SIZE)), "size": 1.0, "last": leader, "worst": leader})
    orders = pd.DataFrame({"time": at + 20.0, "side": draw(lambda g: g.choice([-1, 1], SIZE)), "size": draw(lambda g: g.integers(1, 5, SIZE)),
                           "price": mid, "last": mid})
    near = pd.DataFrame({"ask_5bp": [11_000.0], "bid_5bp": [9_000.0]} | {f"{s}_{b}bp": [0.0] for s in ("ask", "bid") for b in (1, 2)})
    monkeypatch.setattr(arena.tapes, "read", lambda *a, **k: tape)
    monkeypatch.setattr(features.books, "read", lambda table, *a, **k: orders if table == "orders" else near)
    monkeypatch.setattr(arena, "market", lambda *a, **k: m)
    return m, orders


def test_past_moves_and_divergence_one_by_one():
    rng = np.random.default_rng(0)
    own, other = 100.0 + np.cumsum(rng.normal(size=(2, 400)), axis=1) * 0.01
    past, gap = features.past(own), features.divergence(other, own, 2.0)
    apart = [(b / a - 1) * 1e4 for a, b in zip(own, other)]
    assert np.isnan(past[:5]).all() and np.isnan(gap[:19]).all()
    for k in range(20, 400):
        assert past[k] == pytest.approx((own[k] / own[k - 5] - 1) * 1e4)
        assert gap[k] == pytest.approx(apart[k] - np.mean(apart[k - 19:k + 1]))


def test_the_bend_is_odd_and_flattens():
    x = np.array([10.0, 1e4, 1e6])
    assert np.allclose(features.squeeze(-x), -features.squeeze(x)) and features.squeeze(x)[0] == pytest.approx(0.01, rel=0.01)
    assert features.squeeze(x)[2] < 3 * features.squeeze(x)[1]


def test_nothing_looks_ahead(monkeypatch):
    cut = 9000
    a = features.features(world(monkeypatch, 1)[0])
    b = features.features(world(monkeypatch, 1, change_after=cut)[0])
    assert np.allclose(a[:cut], b[:cut], equal_nan=True) and not np.allclose(a[cut + 50:], b[cut + 50:])
    c = features.targets(world(monkeypatch, 1)[0])
    assert c["late"][100] == pytest.approx(c["mid"][101])


def test_the_forecast_finds_what_the_leader_has_not_yet_passed_on(monkeypatch):
    """Known answer: of the slow market's next five moves only what it still has to take over from the leader can be forecast."""
    monkeypatch.setattr(features.past, "__defaults__", (0.1,))  # so that the last move of the leader itself is a feature
    first, second = (features.moments("XRPUSDT", "x", "linear") if world(monkeypatch, s, lag=1) else None for s in (2, 3))
    (first, size), (second, _) = (features.total([day.set_index(["block", "row"])]) for day in (first, second))
    assert size == "10k" and SIZE - 11 - 200 < first.loc["1", "1"] < SIZE - 11
    columns = features.names(first.index, "10k", ("own", "twin", "binance"))
    assert columns == ["ask_10k.own", "bid_10k.own", "thick.own", "flow.own", "past.own", "flow.binance", "past.binance", "gap.binance"]
    # five moves of variance 0.01 (news) + 0.01 (noise), and only the news of the last step is known
    for target, share in (("mid", 0.1), ("mid_long", 0.05), ("late", 0.0)):
        wrong, total = features.errors(second, columns, target, features.fitted(first, columns, target))
        assert 1 - wrong / total == pytest.approx(share, abs=0.012)
    blind = [c for c in columns if c.endswith("own")]
    wrong, total = features.errors(second, blind, "mid", features.fitted(first, blind, "mid"))
    assert abs(1 - wrong / total) < 0.01


def test_a_book_whose_levels_end_early_is_not_taken_for_a_thin_one():
    """At a high price 200 levels of a small price step end before five basis points, and the sum there is missing."""
    nan, sides = np.nan, ("ask", "bid")
    seconds = pd.DataFrame({f"{s}_{b}bp": v for s in sides for b, v in ((5, [9e6, nan, nan]), (2, [2e6, 2e6, nan]), (1, [8e5, 8e5, 8e5]))})
    near = features.nearby(seconds)
    assert near["ask"].tolist() == near["bid"].tolist() == [9e6, 2e6, 8e5]
    assert features.size(near["ask"].iloc[1:].median()) == "400k" and features.size(9_000.0) == "10k"


def test_regression_from_sums_is_least_squares():
    rng = np.random.default_rng(4)
    x = pd.DataFrame(rng.normal(size=(300, 4)) @ rng.normal(size=(4, 4)), columns=["1", "a", "b", "y"]).assign(**{"1": 1.0, "still": 0.0})
    old, new = x[:200], x[200:]
    sums = lambda t: pd.DataFrame(t.T.to_numpy() @ t.to_numpy(), index=t.columns, columns=t.columns)  # noqa: E731
    weights = features.fitted(sums(old), ["a", "still", "b"], "y")
    direct = np.linalg.lstsq(old[["1", "a", "b"]], old["y"], rcond=None)[0]
    assert np.allclose(weights, [direct[0], direct[1], 0.0, direct[2]])
    wrong, total = features.errors(sums(new), ["a", "still", "b"], "y", weights)
    assert wrong == pytest.approx(((new["y"] - new[["1", "a", "b"]] @ direct) ** 2).sum())
    assert total == pytest.approx(((new["y"] - new["y"].mean()) ** 2).sum())
    assert replicate.alone(sums(new), {"a": 1.0, "b": -2.0}, "y") == pytest.approx(np.corrcoef(new["a"] - 2 * new["b"], new["y"])[0, 1] ** 2)


def test_the_rule_and_the_resting_orders_one_by_one(monkeypatch):
    m, orders = world(monkeypatch, 5)
    forecast = np.random.default_rng(6).normal(size=SIZE)
    forecast[:40] = np.nan
    wanted = pd.Series(features.turning(forecast, 1.5)).ffill().to_numpy()
    position = 0.0
    for k in range(SIZE):
        position = 1.0 if forecast[k] > 1.5 else -1.0 if forecast[k] < -1.5 else position
        assert (wanted[k] == position) or (position == 0.0 and np.isnan(wanted[k]))
    got = features.turned(forecast, m, 1.5)
    assert got["trips_0.1"] == (np.diff(np.nan_to_num(wanted)[:-2], prepend=0.0) != 0).sum()

    got, sums = features.fills(forecast, m, orders, 1.5), {"warned": np.zeros(2), "calm": np.zeros(2)}
    for k in range(41, SIZE - 100):
        side, value = orders["side"][k], orders["size"][k] * orders["price"][k]
        lost = side * (m.mid[k + 100] / orders["price"][k] - 1) * 1e4
        sums["warned" if side * forecast[k - 1] > 1.5 else "calm"] += value * lost, value
    for name, (lost, value) in sums.items():
        assert got[f"{name}_10.0"] == pytest.approx(lost / value, rel=1e-2, abs=1e-3) and got[f"{name}_value_10.0"] == pytest.approx(value, rel=1e-3)
