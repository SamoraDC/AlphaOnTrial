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
        "last": np.where(updates > 0, 40, -1), "bid_10k": rng.random(size) * 5, "ask_10k": rng.random(size) * 5, "sell": np.where(sold, rng.integers(1, 9, size), 0), "sell_low": np.where(sold, (bid - rng.choice([0, 0.1], size)).round(1), np.nan),
        "buy": np.where(bought, rng.integers(1, 9, size), 0), "buy_high": np.where(bought, (ask + rng.choice([0, 0.1], size)).round(1), np.nan)})
    good = arena.usable(bid, ask, updates)
    return arena.Market("X", pd.Timestamp("2023-02-03"), "linear", bid, ask, table["bid_size"].to_numpy(float),
                        table["ask_size"].to_numpy(float), (bid + ask) / 2, good, table)


def test_a_book_is_good_only_when_it_is_known_fresh_and_not_crossed():
    m = random_market(1)
    updates = m.table["updates"].to_numpy()
    for k in range(len(m.mid)):
        last = [j for j in range(k + 1) if updates[j] > 0]
        assert m.good[k] == (bool(last) and k - last[-1] <= 50 and m.ask[k] > m.bid[k])
    assert not m.good[:5].any() and not m.good[455:470].any()


@pytest.mark.parametrize("seconds", [0.1, 3.0, -2.0, 500.0])
def test_moves(seconds):
    m = random_market(2)
    got, n = arena.moved(m, seconds), round(abs(seconds) * 10)
    for k in range(len(m.mid)):
        start, end = (k - n, k) if seconds < 0 else (k, k + n)
        known = 0 <= start and end < len(m.mid) and m.good[start] and m.good[end]
        assert np.isclose(got[k], (m.mid[end] / m.mid[start] - 1) * 1e4 if known else np.nan, equal_nan=True)
    some = np.array([3, 700, 200])
    assert np.array_equal(arena.moved(m, seconds, some), got[some], equal_nan=True)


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


def test_a_signal_of_zero_is_no_event():
    signal = np.where(np.random.default_rng(0).random(500) < 0.05, 2.0, 0.0)
    signal[:20] = np.nan
    assert arena.level(signal, 0.5) == 2.0 and np.isnan(arena.level(signal * 0, 0.9))
    assert np.array_equal(arena.events(signal, 0.0, 0.1), np.flatnonzero(np.nan_to_num(signal)))


def test_correlation_adds_up_over_days():
    markets, rng = [random_market(s) for s in (4, 5)], np.random.default_rng(1)
    signals = [rng.normal(size=900) for _ in markets]
    sums = sum(arena.skill(x, m, (0.5, 2), every=0.1) for x, m in zip(signals, markets))
    for h in (0.5, 2):
        pairs = np.concatenate([np.stack([x, arena.moved(m, h)]) for x, m in zip(signals, markets)], axis=1)
        pairs = pairs[:, np.isfinite(pairs).all(axis=0)]
        assert np.isclose(arena.correlation(sums)[h], np.corrcoef(pairs)[0, 1]) and sums.loc[h, "n"] == pairs.shape[1]
        assert sums.loc[h, "hits"] == (np.sign(pairs[0]) == np.sign(pairs[1])).sum() and sums.loc[h, "moves"] == (pairs[1] != 0).sum()


@pytest.mark.parametrize("seed, delay, order", [(6, 0.0, "touch"), (6, 0.1, "10k"), (7, 0.5, "10k"), (8, 2.0, "touch")])
def test_trading_at_the_market_against_a_cash_account(seed, delay, order):
    """Every trade is booked in coins and cash; the sum of the round trips must be the profit of ``take``."""
    m, rng = random_market(seed), np.random.default_rng(seed)
    wanted = np.where(rng.random(900) < 0.1, rng.choice([-1, 0, 1], 900), np.nan)
    got, d, last_good = arena.take(wanted, m, delay, order), round(delay * 10), np.flatnonzero(m.good)[-1]
    held = gross = paid = turnover = 0.0
    wish, busy, entry, waited = 0.0, 0, None, []
    for k in range(900):
        if k >= d and np.isfinite(wanted[k - d]):
            wish = wanted[k - d]
        if m.good[k]:
            goal = wish if k < last_good else 0.0
            if goal != held:
                if held:
                    gross += held * (m.mid[k] / entry - 1) * 1e4
                buys = goal > held
                price = (m.ask[k] * (1 + m.table["ask_10k"][k] / 1e4) if buys else m.bid[k] * (1 - m.table["bid_10k"][k] / 1e4)) if order == "10k" \
                    else m.ask[k] if buys else m.bid[k]
                paid += abs(goal - held) * abs(price / m.mid[k] - 1) * 1e4
                turnover += abs(goal - held)
                waited.append((m.ask_size[k] if buys else m.bid_size[k]) * m.mid[k])
                held, entry = goal, m.mid[k]
        busy += held != 0
    assert np.allclose((got.gross, got.crossing, got.turnover, got.held, got.room), (gross, paid, turnover, busy / 900, np.median(waited)))
    assert turnover > 10 and np.isclose(got.net(got.break_even()), 0.0)


def test_a_book_that_is_too_thin_gives_no_result():
    m = random_market(9)
    m = m._replace(good=np.ones(900, bool), table=m.table.assign(ask_10k=np.nan))
    wanted = np.full(900, np.nan)
    wanted[[100, 200]] = 1.0, 0.0
    assert np.isnan(arena.take(wanted, m, 0.1).crossing) and np.isfinite(arena.take(wanted, m, 0.1, "touch").crossing)
    assert arena.take(np.full(900, np.nan), m, 0.1).turnover == 0.0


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
        unseen = s * (best - price) > 0
        queue = math.nan if unseen else waiting if best == price else 0.0
        back = middle = math.inf if unseen else queue
        fill = {name: -1 for name in arena.FILLS}
        for j in range(a + 1, a + 1 + n):
            reach = m.table["sell_low" if s > 0 else "buy_high"][j]
            amount, other = m.table["sell" if s > 0 else "buy"][j], m.ask[j] if s > 0 else m.bid[j]
            touched, through = s * (reach - price) <= 0, s * (reach - price) < 0 or s * (other - price) <= 0
            sold = amount if touched else 0.0
            for name, now in (("front", touched or through), ("back", (touched and sold > back) or through),
                              ("middle", (touched and sold > middle) or through), ("through", through)):
                if now and fill[name] < 0 and not row["refused"]:
                    fill[name] = j
            best, shown = (m.bid[j], m.bid_size[j]) if s > 0 else (m.ask[j], m.ask_size[j])
            back, middle = max(back - sold, 0.0), max(middle - sold, 0.0)
            if s * (best - price) > 0:  # a better price hides the queue
                queue = max(queue - sold, 0.0) if queue == queue else queue
                continue
            left = shown if best == price else 0.0
            if queue == queue and math.isfinite(middle):  # cancellations come evenly from the whole queue
                middle *= min(1.0, left / max(queue - sold, 1e-12))
            back, middle, queue = min(back, left), min(middle, left), left
        for name, step in fill.items():
            seen[name] += step >= 0
            assert row[name] == step, (i, name)
            later = step >= 0 and step + 10 < 900 and m.good[step + 10]
            assert np.isclose(row[f"{name}_1"], s * (m.mid[step + 10] - price) / price * 1e4 if later else np.nan, equal_nan=True)
    assert seen["front"] > seen["middle"] >= seen["back"] >= seen["through"] > 20
    table = arena.made(got, 1)
    sent = got[got["known"]]
    assert np.isclose(table.loc["back", "filled"], (sent["back"] >= 0).mean())
    assert np.isclose(table.loc["back", "per_order"], np.nansum(sent["back_1"]) / (len(sent) - (sent["back_1"].isna() & (sent["back"] >= 0)).sum()))


def test_half_of_the_move():
    gross = pd.Series([1.0, 2.0, 4.0, 3.0], index=[0.1, 1.0, 5.0, 10.0])
    assert np.isclose(arena.half_time(gross, 5.0), 1.0) and np.isclose(arena.half_time(gross, 10.0), 0.1 + 0.9 * 0.5)
    assert np.isclose(arena.half_time(gross + [0, 0.5, 2, 0], 5.0), 1.0 + 4.0 * 0.5 / 3.5)
    assert arena.half_time(pd.Series([3.0, 4.0], index=[0.1, 1.0]), 1.0) == 0.1
    assert np.isnan(arena.half_time(-gross, 5.0)) and np.isnan(arena.half_time(gross[:2], 5.0))


def test_nothing_looks_ahead():
    """What a rule wants and holds up to a row does not change when everything after it does."""
    m, cut = random_market(12), 600
    other = random_market(13)
    mixed = pd.concat([m.table[:cut], other.table[cut:]])
    bid, ask = mixed["bid"].to_numpy(), mixed["ask"].to_numpy()
    changed = arena.Market("X", m.day, "linear", bid, ask, mixed["bid_size"].to_numpy(float), mixed["ask_size"].to_numpy(float),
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
