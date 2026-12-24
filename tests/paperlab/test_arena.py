"""The yardstick of the microstructure studies against slow and simple versions, on small random markets."""

import math

import numpy as np
import pandas as pd
import pytest

from paperlab import arena


def random_market(seed: int, size: int = 900) -> arena.Market:
    rng = np.random.default_rng(seed)
    bid = 100.0 + np.cumsum(rng.choice([-0.1, 0.0, 0.0, 0.0, 0.1], size)).round(1)
    ask = (bid + rng.choice([0.1, 0.2, 0.3], size, p=[0.8, 0.15, 0.05])).round(1)
    updates = (rng.random(size) < 0.7).astype(float)
    updates[:5] = updates[400:470] = 0  # nothing known yet, and a hole in the feed
    crossed = rng.integers(0, size, 6)
    ask[crossed] = bid[crossed]
    sold, bought = rng.random(size) < 0.3, rng.random(size) < 0.3
    table = pd.DataFrame({
        "bid": bid, "ask": ask, "bid_size": rng.integers(1, 9, size), "ask_size": rng.integers(1, 9, size), "updates": updates,
        "last": np.where(updates > 0, 40, -1), "sell": np.where(sold, rng.integers(1, 9, size), 0), "sell_low": np.where(sold, (bid - rng.choice([0, 0.1], size)).round(1), np.nan),
        "buy": np.where(bought, rng.integers(1, 9, size), 0), "buy_high": np.where(bought, (ask + rng.choice([0, 0.1], size)).round(1), np.nan)})
    good = arena.usable(bid, ask, updates)
    return arena.Market("X", pd.Timestamp("2023-02-03"), bid, ask, table["bid_size"].to_numpy(float),
                        table["ask_size"].to_numpy(float), (bid + ask) / 2, good, table)


def test_a_book_is_good_only_when_it_is_known_fresh_and_not_crossed():
    m = random_market(1)
    updates = m.table["updates"].to_numpy()
    for k in range(len(m.mid)):
        last = [j for j in range(k + 1) if updates[j] > 0]
        assert m.good[k] == (bool(last) and k - last[-1] <= 50 and m.ask[k] > m.bid[k])
    assert not m.good[:5].any() and not m.good[455:470].any()


@pytest.mark.parametrize("seconds, after", [(0.1, 0.0), (3.0, 0.0), (3.0, 0.5), (-2.0, 0.0), (500.0, 0.0)])
def test_moves(seconds, after):
    m = random_market(2)
    got, n, first = arena.moved(m, seconds, after), round(abs(seconds) * 10), round(after * 10)
    for k in range(len(m.mid)):
        start, end = (k - n, k) if seconds < 0 else (k + first, k + first + n)
        known = 0 <= start and end < len(m.mid) and m.good[start] and m.good[end] and m.good[k]
        assert np.isclose(got[k], (m.mid[end] / m.mid[start] - 1) * 1e4 if known else np.nan, equal_nan=True)


def test_steps_refuses_times_between_two_rows():
    assert arena.steps(0.3) == 3 and arena.steps(3600) == 36_000
    for wrong in (0.05, -1.0):
        with pytest.raises(ValueError):
            arena.steps(wrong)


def test_values_of_another_contract_are_not_known_before_they_are_sent():
    early, late = random_market(1), random_market(2)
    late.table["last"] = np.where(late.table["updates"] > 0, 70, -1)
    late.table.loc[500:, "last"] = np.where(late.table["updates"][500:] > 0, 20, -1)  # a new start of the feed
    x = np.arange(900.0)
    assert np.array_equal(arena.known_to(late, early, x)[6:480], x[6:480])
    assert np.array_equal(arena.known_to(early, late, x)[6:480], x[5:479]) and np.array_equal(arena.known_to(early, late, x)[520:], x[520:])


def test_trailing_sum():
    x = np.random.default_rng(0).normal(size=50)
    x[7] = np.nan
    got = arena.trailing(x, 0.8)
    assert np.isnan(got[:7]).all() and np.allclose(got[7:], [np.nansum(x[k - 7:k + 1]) for k in range(7, 50)])


def test_events_keep_their_distance():
    signal = np.random.default_rng(3).normal(size=2000)
    signal[5:9] = np.nan
    expected, last = [], -math.inf
    for k, value in enumerate(signal):
        if abs(value) >= 1.2 and k - last >= 30:
            expected.append(k)
            last = k
    assert np.array_equal(arena.events(signal, 1.2, 3.0), expected)


def test_correlation_adds_up_over_days():
    markets, rng = [random_market(s) for s in (4, 5)], np.random.default_rng(1)
    signals = [rng.normal(size=900) for _ in markets]
    sums = sum(arena.skill(x, m, (0.5, 2)) for x, m in zip(signals, markets))
    for h in (0.5, 2):
        pairs = np.concatenate([np.stack([x, arena.moved(m, h)]) for x, m in zip(signals, markets)], axis=1)
        pairs = pairs[:, np.isfinite(pairs).all(axis=0)]
        assert np.isclose(arena.correlation(sums)[h], np.corrcoef(pairs)[0, 1]) and sums.loc[h, "n"] == pairs.shape[1]
        assert sums.loc[h, "hits"] == (np.sign(pairs[0]) == np.sign(pairs[1])).sum() and sums.loc[h, "moves"] == (pairs[1] != 0).sum()


@pytest.mark.parametrize("seed, delay", [(6, 0.0), (6, 0.1), (7, 0.5), (8, 2.0)])
def test_trading_at_the_market_step_by_step(seed, delay):
    m, rng = random_market(seed), np.random.default_rng(seed)
    wanted = np.where(rng.random(900) < 0.1, rng.choice([-1, 0, 1], 900), np.nan)
    got, d, last_good = arena.take(wanted, m, delay), round(delay * 10), np.flatnonzero(m.good)[-1]
    held = gross = paid = turnover = 0.0
    order, busy, mid = 0.0, 0, None
    for k in range(900):
        if m.good[k]:
            gross += held * ((m.mid[k] / mid - 1) * 1e4 if mid else 0.0)
            mid = m.mid[k]
        if k >= d and np.isfinite(wanted[k - d]):
            order = wanted[k - d]
        if m.good[k]:
            goal = order if k < last_good else 0.0
            paid += abs(goal - held) * (m.ask[k] - m.bid[k]) / 2 / m.mid[k] * 1e4
            turnover += abs(goal - held)
            held = goal
        busy += held != 0
    assert np.allclose((got.gross, got.spread, got.turnover, got.held), (gross, paid, turnover, busy / 900)) and turnover > 10
    assert np.isclose(got.net(got.break_even()), 0.0)


def test_buying_and_selling_can_cost_more_than_half_the_spread():
    m = random_market(9)
    m = m._replace(good=np.ones(900, bool))
    wanted = np.full(900, np.nan)
    wanted[[100, 200]] = 1.0, 0.0
    done = arena.take(wanted, m, 0.1, cost=(np.full(900, 3.0), np.full(900, 5.0)))
    assert done.spread == 8.0 and done.turnover == 2.0 and done.held == 0.1111111111111111


def test_holding_after_events():
    got = arena.hold(np.array([3, 10, 12, 95]), np.array([1, -1, 1, 1]), 0.5, 100)
    expected = {3: 1, 8: 0, 10: -1, 12: 1, 17: 0, 95: 1}
    assert {k: got[k] for k in np.flatnonzero(np.isfinite(got))} == expected


@pytest.mark.parametrize("delay", [0.0, 0.1, 0.3])
def test_resting_orders_one_by_one(delay):
    m, rng = random_market(11), np.random.default_rng(2)
    rows, d, n = np.arange(3, 890, 4), round(delay * 10), 25
    side = rng.choice([-1, 1], len(rows))
    got = arena.rest(rows, side, m, life=2.5, delay=delay, after=(1,))
    seen = {name: 0 for name in arena.FILLS}
    for i, (k, s) in enumerate(zip(rows, side)):
        a, row = k + d, got.iloc[i]
        price = m.bid[k] if s > 0 else m.ask[k]
        if a + n >= 900 or not (m.good[k] and m.good[a]):
            assert not row["known"] and (row[list(arena.FILLS)] == -1).all()
            continue
        assert row["known"] and row["refused"] == (m.ask[a] <= price if s > 0 else m.bid[a] >= price)
        best, waiting = (m.bid[a], m.bid_size[a]) if s > 0 else (m.ask[a], m.ask_size[a])
        behind, ahead = s * (best - price) > 0, waiting if best == price else 0.0
        fill, traded = {name: -1 for name in arena.FILLS}, 0.0
        for j in range(a + 1, a + 1 + n):
            reach = m.table["sell_low" if s > 0 else "buy_high"][j]
            amount, other = m.table["sell" if s > 0 else "buy"][j], m.ask[j] if s > 0 else m.bid[j]
            touched, through = s * (reach - price) <= 0, s * (reach - price) < 0 or s * (other - price) <= 0
            traded += amount if touched else 0.0
            for name, now in (("front", touched or through), ("back", (traded > ahead and not behind) or through), ("through", through)):
                if now and fill[name] < 0 and not row["refused"]:
                    fill[name] = j
        for name, step in fill.items():
            seen[name] += step >= 0
            assert row[name] == step, (i, name)
            later = step >= 0 and step + 10 < 900 and m.good[step + 10]
            assert np.isclose(row[f"{name}_1"], s * (m.mid[step + 10] - price) / price * 1e4 if later else np.nan, equal_nan=True)
    assert seen["front"] > seen["back"] > 20 and seen["back"] >= seen["through"] > 20


def test_half_of_the_move():
    gross = pd.Series([1.0, 2.0, 4.0, 3.0], index=[0.1, 1.0, 5.0, 10.0])
    assert np.isclose(arena.half_time(gross), 1.0)
    assert np.isclose(arena.half_time(gross + [0, 0.5, 2, 0]), 1.0 + 4.0 * 0.5 / 3.5)
    assert arena.half_time(pd.Series([3.0, 4.0], index=[0.1, 1.0])) == 0.1 and np.isnan(arena.half_time(-gross))


def test_nothing_looks_ahead():
    """What a rule wants and holds up to a row does not change when everything after it does."""
    m, cut = random_market(12), 600
    other = random_market(13)
    mixed = pd.concat([m.table[:cut], other.table[cut:]])
    bid, ask = mixed["bid"].to_numpy(), mixed["ask"].to_numpy()
    changed = arena.Market("X", m.day, bid, ask, mixed["bid_size"].to_numpy(float), mixed["ask_size"].to_numpy(float),
                           (bid + ask) / 2, arena.usable(bid, ask, mixed["updates"].to_numpy()), mixed)
    results = []
    for x in (m, changed):
        signal = arena.imbalance(x) + arena.trailing(arena.imbalance(x), 1.0) + np.nan_to_num(arena.moved(x, -2.0))
        rows = arena.events(signal, 1.0, 0.5)
        wanted = arena.hold(rows, np.sign(signal[rows]), 2.0, len(signal))
        kept = rows[rows < cut]
        results.append((x.good[:cut], signal[:cut], kept, wanted[:cut], arena.executed(wanted, x, 0.2)[:cut]))
    for a, b in zip(*results):
        assert np.array_equal(a, b, equal_nan=True)


def test_reserved_days_are_refused():
    assert not set(arena.CALENDAR) & set(arena.RESERVE) and len(arena.CALENDAR) == 96
    with pytest.raises(RuntimeError, match="final test"):
        arena.market("BTCUSDT", arena.RESERVE[3])


def test_tables_treat_the_days_as_observations():
    rng, rows = np.random.default_rng(4), []
    for day in pd.date_range("2023-07-03", periods=60, freq="15D"):
        for k, contract in enumerate("AB"):
            years = (day - pd.Timestamp("2023-07-03")).days / 365.25
            row = {"contract": contract, "day": day} | {f"corr_{h}": 0.1 for h in arena.HORIZONS} | {f"gross_{h}": h for h in arena.HORIZONS}
            for d in arena.DELAYS:
                row |= {f"take_{d}": 10.0 - 2.0 * years + k + rng.normal(0, 0.1), f"cross_{d}": 1.0, f"trips_{d}": 5.0}
            rows.append(row)
    frame = pd.DataFrame(rows)
    delays = arena.delay_table(frame, {"a": 2.0})
    left = frame.groupby("day")["take_0.1"].mean() - 1.0
    assert np.isclose(delays["Before fees"][1], left.mean()) and np.isclose(delays["After fee of a"][1], left.mean() - 4.0)
    assert arena.horizon_table(frame)["Share of the largest %"].iloc[-1] == 100.0
    contracts = arena.contract_table(frame, {"Kept": "take_0.1"})
    assert contracts["Kept"][1] > contracts["Kept"][0] and list(contracts["Days above zero %"]) == [100.0, 100.0]
    halves = arena.calendar_table(frame, {"Kept": "take_0.1"})
    assert halves["Days"].sum() == 60 and halves["Kept"].is_monotonic_decreasing
    kept = arena.by_day(frame, "take_0.1")
    lost = arena.fade(kept.index, kept.to_numpy())
    assert np.isclose(lost.estimate, -200.0 / kept.mean(), rtol=0.02) and lost.t < -20
