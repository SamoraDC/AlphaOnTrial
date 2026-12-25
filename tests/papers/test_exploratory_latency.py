"""The two strategies of papers/exploratory-latency on made-up books, against slow versions and known answers."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

study = Study("exploratory-latency")
orders, replicate = study.module("orders"), study.module("replicate")


def market(seed: int, size: int = 3000) -> arena.Market:
    rng = np.random.default_rng(seed)
    bid = 100.0 + 0.1 * np.cumsum(rng.choice([-1, 0, 0, 0, 1], size))
    ask = bid + 0.1 * rng.integers(1, 3, size)
    updates = np.ones(size)
    updates[:3] = updates[900:980] = 0  # nothing known yet, and a hole in the feed
    table = pd.DataFrame({"bid": bid, "ask": ask, "updates": updates, "last": np.where(updates > 0, 40, -1),
                          "bid_size": rng.integers(1, 9, size), "ask_size": rng.integers(1, 9, size),
                          "bid_10k": rng.random(size), "ask_10k": rng.random(size)})
    return arena.Market("BTCUSD", pd.Timestamp("2023-04-15"), "inverse", bid, ask, table["bid_size"].to_numpy(float),
                        table["ask_size"].to_numpy(float), (bid + ask) / 2, arena.usable(bid, ask, updates), table)


def signal(seed: int, m: arena.Market, share: float = 0.05) -> np.ndarray:
    rng = np.random.default_rng(seed + 100)
    return np.where(m.good & (rng.random(len(m.mid)) < share), rng.choice([-1, 1], len(m.mid)), 0)


def test_a_trigger_is_a_millisecond_with_enough_dollars_in_one_market():
    time = pd.Series([10.0, 10.4, 11.0, 12.0, 12.0])
    assert orders.large(time, pd.Series([5000.0, 5000.0, 9000.0, 9501.0, 1.0])).tolist() == [True, False, False, True, False]
    own = pd.DataFrame({"time": [100_020.2, 100_020.8, 100_050.0], "size": [6000.0, 6000.0, 9999.0]})
    binance = pd.DataFrame({"time": [99_985.0, 99_990.0], "size": [100.0, 100.0], "last": [100.0, 100.0]})
    # 100,020 happens in both markets and counts once
    assert orders.triggers([binance], own, travel=35.0).tolist() == [100_020.0, 100_025.0, 100_050.0]


def test_orders_take_turns():
    rows, side = orders.alternate(np.array([0, 1, 0, 1, -1, -1, 0, 1, -1]))
    assert rows.tolist() == [1, 4, 7, 8] and side.tolist() == [1, -1, 1, -1]
    assert len(orders.alternate(np.zeros(5))[0]) == 0


def test_the_later_price_is_read_after_enough_triggers_or_five_seconds():
    assert orders.later_time(np.array([0.0, 1.0, 2.0, 7000.0, 7001.0]), 2).tolist() == [2.0, 5001.0, 5002.0, 12000.0, 12001.0]


@pytest.mark.parametrize("delay", [0.0, 0.1, 0.5])
def test_the_price_seen_is_older_than_the_trigger_and_the_price_met_is_not(delay):
    m = market(1)
    rows, side = orders.alternate(signal(1, m))
    until = rows + np.random.default_rng(8).integers(0, 9, len(rows))
    found, d = orders.outcome(rows, side, until, m, delay), arena.steps(delay)
    for k, s, u, got in zip(rows, side, until, found.itertuples()):
        end = max(u, k + d)
        if end >= len(m.mid) or not (m.good[k - 1] and m.good[k + d] and m.good[u] and m.good[end]):
            assert np.isnan(got.naive) and np.isnan(got.missed)
        elif s > 0:
            assert got.naive == pytest.approx((m.ask[u] / m.ask[k - 1] - 1) * 1e4)
            assert got.market == pytest.approx((m.ask[end] / m.ask[k + d] - 1) * 1e4)
            assert got.missed == (m.ask[k + d] > m.ask[k - 1])
        else:
            assert got.naive == pytest.approx((m.bid[k - 1] / m.bid[u] - 1) * 1e4)
            assert got.missed == (m.bid[k + d] < m.bid[k - 1])
    assert found["missed"].mean() > 0.05


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("delay", [0.0, 0.1, 1.0])
def test_positions_add_up_to_what_the_shared_yardstick_says(seed, delay):
    m = market(seed)
    rows, side = orders.alternate(signal(seed, m))
    wanted = np.full(len(m.mid), np.nan)
    wanted[rows] = side
    whole, each = arena.take(wanted, m, delay), orders.positions(rows, side, m, delay)
    assert each["mid"].sum() == pytest.approx(whole.gross) and each["paid"].sum() == pytest.approx(whole.crossing)
    assert len(each) == whole.trips


def test_a_thick_side_and_a_thin_side():
    m = market(2, 4)
    m.table["bid_400k"], m.table["ask_400k"] = [0.0, 5.0, 0.0, np.nan], [4.0, 0.0, 0.0, 2.0]
    assert orders.one_sided(m).tolist() == [4.0, -5.0, 0.0, 0.0]


def tape(seed: int, m: arena.Market, count: int) -> pd.DataFrame:
    """Trades of Binance at random milliseconds around the price of the contract."""
    rng = np.random.default_rng(seed)
    time = np.sort(rng.integers(0, 100 * len(m.mid), count)).astype(float)
    return pd.DataFrame({"time": time, "side": 1, "size": rng.choice([1.0, 200.0], count), "last": 100.0 * np.exp(2e-4 * np.cumsum(rng.normal(size=count)))})


def test_the_gap_is_what_a_slow_reading_of_its_definition_says():
    m = market(3, 8000)
    trades, sent = tape(3, m, 20000), 100.0 * np.arange(8000) + 40.0
    time = np.array([100.0, 70_123.0, 431_007.0, 700_050.0])
    row = np.searchsorted(sent, time) - 1
    away, jump = orders.apart(m, trades, time, row, 35.0)

    def micro(at: float) -> float:
        k = int(np.searchsorted(sent, at, side="right")) - 1
        return (m.ask[k] * m.ask_size[k] + m.bid[k] * m.bid_size[k]) / (m.ask_size[k] + m.bid_size[k]) if m.good[k] else np.nan

    def binance(at: float) -> float:
        return trades["last"][trades["time"] + 35.0 <= at].iloc[-1]

    for t, a, j in zip(time[2:], away[2:], jump[2:]):
        gaps = [(micro(c) / binance(c) - 1) * 1e4 for c in np.arange(500.0, t + 1, 500.0)[-1200:]]
        assert a == pytest.approx((micro(t - 1e-6) / binance(t) - 1) * 1e4 - np.nanmedian(gaps))
        assert j == pytest.approx((binance(t) / binance(t - 500) - 1) * 1e4)
    assert np.isnan(away[:2]).all()


def test_a_decision_knows_nothing_after_its_trigger(monkeypatch):
    m = market(4, 9000)
    m = m._replace(table=m.table.assign(bid_400k=np.where(m.bid_size > 5, 0.0, 6.0), ask_400k=np.where(m.ask_size > 5, 0.0, 6.0)))
    trades, spot = tape(4, m, 30000), tape(5, m, 3000)
    own = pd.DataFrame({"time": [20_000.3, 800_111.0], "size": [1e4, 1e4]})
    now = {"futures/um": trades, "spot": spot}
    monkeypatch.setattr(orders.tapes, "read", lambda symbol, day, exchange="futures/um": now[exchange])
    monkeypatch.setattr(orders.books, "read", lambda *what: own)
    whole = orders.signals(m)
    assert (whole["lead-lag"] != 0).sum() > 20 and (whole["imbalance"] != 0).sum() > 20
    sent = orders.sending(m)
    assert (sent[whole["row"] - 1] < whole["time"]).all() and (whole["time"] <= sent[whole["row"]]).all()
    for k in np.flatnonzero(whole["lead-lag"])[::7]:  # every price and size after the trigger is another one
        t, row = whole["time"][k], whole["row"][k]
        now["futures/um"] = trades.assign(last=trades["last"].where(trades["time"] + orders.TRAVEL <= t, 50.0))
        late = np.arange(9000) >= row
        other = m._replace(bid=np.where(late, m.bid * 2, m.bid), ask=np.where(late, m.ask * 2, m.ask))
        changed = orders.signals(other).set_index("time").loc[t]
        assert changed["lead-lag"] == whole["lead-lag"][k] and changed["imbalance"] == whole["imbalance"][k]


def made_up(rng: np.random.Generator, hours: int, biased: bool) -> pd.DataFrame:
    """Orders per hour from a crowded or a blind lottery; busy hours have many orders and larger gains, as in the data."""
    busy = np.exp(0.8 * rng.normal(size=hours))
    counts, rows = rng.poisson(8 * busy), []
    for n, scale in zip(counts, busy):
        gain = 2.0 + scale * rng.normal(size=n)
        filled = rng.random(n) < (0.2 + 0.6 * (gain < 2.0) if biased else 0.5)
        rows.append((n, gain.sum(), filled.sum(), gain[filled].sum()))
    return pd.DataFrame(rows, columns=["n", "naive", "filled", "gain"], dtype=float)


def test_the_bias_test_finds_the_bias_and_seldom_a_false_one():
    rng = np.random.default_rng(5)
    alarms = [not test.interval()[0] <= 0.0 <= test.interval()[1]
              for test in (replicate.missed_test(made_up(rng, 170, False)) for _ in range(600))]
    assert np.mean(alarms) < 0.08
    found = replicate.missed_test(made_up(rng, 5000, True))
    exact = made_up(np.random.default_rng(6), 60000, True)
    truth = exact["naive"].sum() / exact["n"].sum() - exact["gain"].sum() / exact["filled"].sum()
    assert found.estimate == pytest.approx(truth, abs=4 * found.std_error) and found.t > 5
