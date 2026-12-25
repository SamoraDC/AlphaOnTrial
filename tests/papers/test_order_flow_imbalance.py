"""The estimators of the study on made-up quotes, trades and books whose answer is known."""

import copy
import json
import zlib
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm

from paperlab import crypto
from paperlab.study import Study

STUDY = Study("order-flow-imbalance")
code, reduce = STUDY.module("replicate"), STUDY.module("reduce")


@pytest.mark.parametrize("old,new,flow", [
    ((10, 5, 11, 7), (10, 8, 11, 7), 3),  # shares join the bid
    ((10, 5, 11, 7), (10, 1, 11, 7), -4),  # sold to or cancelled at the bid: the same
    ((10, 5, 12, 7), (11, 2, 12, 7), 2),  # a better bid
    ((10, 5, 11, 7), (9, 6, 11, 7), -5),  # the bid is emptied
    ((10, 5, 11, 7), (10, 5, 11, 9), -2),  # shares join the ask
    ((10, 5, 12, 7), (10, 5, 11, 4), -4),  # a better ask
    ((10, 5, 11, 7), (10, 5, 12, 3), 7),  # the ask is emptied
])
def test_the_contribution_of_each_event(old, new, flow):
    assert reduce.order_flow(*np.array([old, new], dtype=float).T).tolist() == [flow]


def quotes(seed=1, n=20_000, seconds=400):
    rng = np.random.default_rng(seed)
    time = np.sort(rng.integers(0, seconds * 1000, n)).astype(float)
    bid = 100 + 0.5 * np.cumsum(rng.choice([-1, 0, 1], n, p=[0.02, 0.96, 0.02]))
    ask = bid + rng.choice([0.5, 1.0], n, p=[0.9, 0.1])
    return time, bid, rng.integers(1, 50, n).astype(float), ask, rng.integers(1, 50, n).astype(float)


def test_the_reduction_agrees_with_counting_quote_by_quote():
    time, bid, bid_size, ask, ask_size = data = quotes()
    rows, _ = reduce.ten_seconds([data], 0, 40)
    flow = np.append(0.0, [reduce.order_flow(*(c[i - 1:i + 1] for c in data[1:]))[0] for i in range(1, len(time))])
    quiet = np.append(True, (np.diff(bid) == 0) & (np.diff(ask) == 0))
    for k in range(1, 41):
        inside = (time > (k - 1) * 10_000) & (time <= k * 10_000)
        last = np.flatnonzero(time <= k * 10_000)[-1]
        assert rows["mid"][k] == (bid[last] + ask[last]) / 2 and rows["quotes"][k] == inside.sum()
        assert rows["ofi"][k] == pytest.approx(flow[inside].sum())
        assert rows["ofi_quiet"][k] == pytest.approx(flow[inside & quiet].sum())
        assert rows["depth"][k] == pytest.approx((bid_size + ask_size)[inside].sum() / 2)
    seen = sorted({np.flatnonzero(time <= s * 1000)[-1] for s in range(1, 401)})
    second = np.ceil(time[seen][1:] / 10_000).astype(int)
    assert np.allclose(rows["ofi_1s"][1:], np.bincount(second, reduce.order_flow(*(c[seen] for c in data[1:])))[1:])
    assert rows["tick"][0] == 0.5


def test_the_pieces_in_which_a_file_is_read_do_not_matter():
    data = quotes(2)
    whole, path = reduce.ten_seconds([data], 0, 40)
    pieces = zip(*(np.split(c, [1, 7, 5000, 5001, 19_999]) for c in data))
    parts, same = reduce.ten_seconds(pieces, 0, 40)
    pd.testing.assert_frame_equal(whole, parts)
    assert np.array_equal(path.mid, same.mid) and np.allclose(path.flow, same.flow)


def test_quotes_outside_the_day_and_a_clock_that_runs_back():
    data = quotes(3)
    rows, _ = reduce.ten_seconds([data], 100_000, 20)
    whole, _ = reduce.ten_seconds([data], 0, 40)
    assert np.allclose(rows["ofi"][1:], whole["ofi"][11:31]) and np.allclose(rows["mid"], whole["mid"][10:31])
    back = data[0].copy()
    back[7000] -= 50_000.0  # the quote belongs to its place in the file, not to its wrong clock
    held = [np.maximum.accumulate(back), *data[1:]]
    pieces = lambda time: zip(*(np.split(c, [7000]) for c in (time, *data[1:])))  # noqa: E731
    pd.testing.assert_frame_equal(reduce.ten_seconds(pieces(back), 0, 40)[0], reduce.ten_seconds([held], 0, 40)[0])


def test_quotes_without_a_price_or_a_size_are_ignored():
    data = quotes(8)
    whole, _ = reduce.ten_seconds([data], 0, 40)
    empty = [np.insert(c, [500, 900], [c[500], 0.0 if i else c[900]]) for i, c in enumerate(data)]
    empty[1][500], empty[4][500] = 0.0, 0.0
    assert np.allclose(reduce.ten_seconds([empty], 0, 40)[0], whole)


def test_regressions_agree_with_statsmodels_and_dead_half_hours_say_nothing():
    rng = np.random.default_rng(4)
    noise, a, b = rng.standard_normal((3, 5, 180))
    y = 0.8 * a + 0.3 * b + noise * (1 + np.abs(a))
    y[2] = 0.0
    found = code.fit(y, 1e5 * a, b)
    for h in (0, 1, 3, 4):
        known = sm.OLS(y[h], sm.add_constant(np.column_stack([1e5 * a[h], b[h]]))).fit(cov_type="HC0")
        assert np.allclose(found.slope[h], known.params[1:]) and np.allclose(found.t[h], known.tvalues[1:])
        assert found.r2[h] == pytest.approx(known.rsquared)
    assert np.isnan(found.r2[2]) and np.isnan(found.t[2]).all()


def day(left=1.0, seed=5, steps=8640):
    """A day in which every unit of flow moves the price by 0.01 ticks; the share ``left`` of it stays."""
    rng = np.random.default_rng(seed)
    flow = 300.0 * rng.standard_normal(steps)
    push = 0.01 * flow
    price = np.cumsum(push + rng.standard_normal(steps)) - (1 - left) * np.append(0.0, np.cumsum(push)[:-1])
    blank = {name: np.append(0.0, flow) for name in ("ofi", "ofi_quiet", "ofi_100ms", "ofi_1s")}
    return pd.DataFrame({"mid": 0.5 * (20_000 + np.append(0.0, price)), **blank, "quotes": 100.0, "depth": 5000.0, "spread": 50.0, "tick": 0.5})


def test_a_day_with_a_known_impact():
    halves = code.half_hours(day())
    assert len(halves) == 48 and halves["slope"].mean() == pytest.approx(0.01, rel=0.02)
    assert halves["r2"].mean() == pytest.approx(0.9, abs=0.01)  # variance 9 of 10
    assert (halves["depth"] == 50).all() and (halves["spread"] == 1).all(), "a spread of 0.5 is one tick"
    assert halves["t_curve"].abs().mean() < 1.2, "a straight line has no curvature"


@pytest.mark.parametrize("left", [1.0, 0.5])
def test_how_much_of_the_move_is_left_after_a_minute(left):
    halves = code.half_hours(day(left)).assign(day=pd.Timestamp("2023-05-17"), contract="A")
    assert code.daily_ratio(halves, "move_later", "move_now").iloc[0] == pytest.approx(left, abs=0.03)
    follow = halves["follow"].sum() / halves["follow_count"].sum()
    assert 0.08 < halves["follow_count"].sum() / 8640 < 0.12
    # a strong flow of about 5 ticks per interval; without a reversal nobody gains by following it
    assert follow == pytest.approx(-(1 - left) * 0.01 * 300 * 2.06 / 20_000 * 1e4, abs=0.15)


def test_what_a_resting_order_earns_and_loses():
    """Bid 99, ask 101. A buyer pays 101 at second 5; the mid-price is 104 ten seconds later. A seller gets 103 at 16."""
    time = np.array([0.0, 1_000.0, 7_000.0, 30_000.0])
    path_rows = reduce.ten_seconds([(time, np.array([99.0, 99.0, 103.0, 103.0]), np.array([5.0, 9.0, 5.0, 5.0]),
                                   np.array([101.0, 101.0, 105.0, 105.0]), np.full(4, 5.0))], 0, 3)
    rows, path = path_rows
    trades = reduce.add_trades(rows, path, np.array([5_000.0, 16_000.0, 25_000.0]), np.array([101.0, 103.0, 103.0]),
                             np.array([2.0, 1.0, 1.0]), np.array([True, False, False]))
    assert trades["trades"].tolist() == [0, 2, -1, -1]
    value = trades["value_all"].sum()
    assert value == 202 + 103, "the last trade is too close to the end to have a result"
    assert trades["earned_all"][1] == pytest.approx(202 * 1 / 100 * 1e4) and trades["moved_all"][1] == pytest.approx(202 * 4 / 100 * 1e4)
    assert trades["earned_all"][2] == pytest.approx(103 * 1 / 104 * 1e4) and trades["moved_all"][2] == 0
    # the flow before the first trade is +4 (the bid grew), before the second +5: a new bid of 5, and an ask of 5 emptied
    assert trades["value_with"].tolist() == [0, 202, 0, 0] and trades["value_against"].tolist() == [0, 0, 103, 0]


def made_up_depth(rng, days, halves):
    """Impact falls with depth to the power 0.9; whole days differ in depth and in impact."""
    by_day, frames = lambda: np.repeat(rng.standard_normal(len(days)), halves), []  # noqa: E731
    deep = 0.25 * by_day()
    for contract, level in (("A", 2.0), ("B", 6.0)):
        depth = np.exp(level + 0.4 * rng.standard_normal(len(days) * halves) + deep)
        noise = 0.2 * rng.standard_normal(len(depth)) + 0.2 * by_day()
        frames.append(pd.DataFrame({"day": np.repeat(days, halves), "contract": contract, "depth": depth,
                                    "slope": np.exp(-0.5 - 0.9 * np.log(depth) + noise)}))
    return pd.concat(frames)


@pytest.mark.parametrize("number", [150, 37])
def test_the_exponent_of_depth_and_how_often_its_interval_is_right(number):
    """A 95 percent interval holds the truth at least that often, also with the 37 later days: 98 to 99 percent."""
    days, inside, runs = pd.date_range("2023-05-17", periods=number, freq="8D"), 0, 400
    for seed in range(runs):
        halves = made_up_depth(np.random.default_rng(seed), days, 12)
        interval = code.depth_exponent(halves, days).interval()
        inside += interval[0] < 0.9 < interval[1]
    assert inside / runs > 0.95
    assert code._constant(halves) == pytest.approx(np.exp(-0.5), rel=0.2)


def test_the_exponent_with_one_contract_is_a_clustered_regression():
    """Same slope as statsmodels, and an error at least as large as the one clustered by day."""
    days = pd.date_range("2023-05-17", periods=60, freq="8D")
    halves = made_up_depth(np.random.default_rng(1), days, 12).query("contract == 'A'")
    known = sm.OLS(np.log(halves["slope"]), sm.add_constant(np.log(halves["depth"]))).fit(
        cov_type="cluster", cov_kwds={"groups": days.get_indexer(halves["day"]), "use_correction": False})
    found = code.depth_exponent(halves, days)
    assert found.estimate == pytest.approx(-known.params["depth"])
    assert 1.0 <= found.std_error / known.bse["depth"] < 1.6


def test_half_hours_with_a_hole_in_the_record_are_left_out():
    rows = day()
    whole = code.half_hours(rows)
    rows.loc[185:190, "quotes"] = 0.0  # one silent minute at the start of the second half-hour, within a minute of the first
    assert len(whole) == 48 and list(code.half_hours(rows).index) == list(range(2, 48))
    rows.loc[185, "quotes"] = 1.0
    assert len(code.half_hours(rows)) == 48, "fifty seconds are not a hole"
    rows.loc[8635:8640, "quotes"] = 0.0
    assert list(code.half_hours(rows).index) == list(range(47))


def test_a_file_out_of_order_is_sorted_by_the_number_of_the_update(monkeypatch):
    time, *book = quotes(9, seconds=86_400)
    whole = np.stack([np.arange(len(time)) + 7e12, time, *book])
    trades = [np.array([5e4, 6e6]), np.array([101.0, 100.0]), np.array([1.0, 2.0]), np.array([True, False])]

    def read(pieces):
        monkeypatch.setattr(reduce, "_columns", lambda url, names, wanted: iter([trades] if "aggTrades" in url else [list(p) for p in pieces]))
        return reduce.binance_day("A", "1970-01-01")

    right = read(np.split(whole, [4000, 9000], axis=1))
    first, second, third = np.split(whole, [4000, 9000], axis=1)
    pd.testing.assert_frame_equal(read([second, first, third]), right)
    pd.testing.assert_frame_equal(read([whole[:, np.random.default_rng(1).permutation(whole.shape[1])]]), right)
    assert right["ofi"].abs().sum() > 0 and right["trades"].abs().sum() == 3


def message(kind, bids, asks, at):
    return json.dumps({"type": kind, "ts": at, "data": {"b": bids, "a": asks}}).encode()


def test_the_fast_book_agrees_with_the_shared_one():
    rng = np.random.default_rng(6)
    lines = [message("delta", [["1", "1"]], [], 0)]  # a change before the first book is ignored
    for at in range(1, 600):
        kind = "snapshot" if at in (1, 300) else "delta"
        size = lambda: str(rng.choice(["0", "2.5", "7"], p=[0.45, 0.3, 0.25]) if kind == "delta" else 3)  # noqa: E731
        middle = 500 + at // 60
        bids = [[str(middle - i), size()] for i in rng.choice(np.arange(1, 9), 5, replace=False)] + [[str(100), "1"]]
        asks = [[str(middle + i), size()] for i in rng.choice(np.arange(1, 9), 5, replace=False)] + [[str(900), "1"]]
        lines.append(message(kind, bids, asks, at))
    fast = reduce.best_quotes(iter(lines)).T
    slow = [(book.time.value // 10**6, *book.bids[0], *book.asks[0]) for book in crypto.rebuild(iter(lines[1:]), levels=1)]
    assert np.allclose(fast, np.array(slow, dtype=float))


def stylised_book(depth, events, seed):
    """The book of section 2.2: every level behind the best holds ``depth`` shares, orders act at the best price only."""
    rng, side, out = np.random.default_rng(seed), {"bid": [1000, depth], "ask": [-1010, depth]}, []  # the ask is mirrored
    for _ in range(events):
        price, queue = book = side[rng.choice(["bid", "ask"])]
        if rng.random() < 0.5:  # shares join, or a full level makes them bid one tick more
            size = rng.uniform(0, depth)
            book[:] = [price + 1, size] if queue == depth else [price, min(queue + size, depth)]
        else:  # shares leave, or the level is emptied
            size = rng.uniform(0, 1.2 * depth)
            book[:] = [price, queue - size] if size < queue else [price - 1, depth]
        out.append((side["bid"][0], side["bid"][1], -side["ask"][0], side["ask"][1]))
    return np.array(out, dtype=float).T


def test_the_stylised_book_obeys_the_theorem():
    """OrderFlowImbalance.lean: the change is OFI / (2 D) up to one tick, and the regression finds that line."""
    depth, cuts = 40.0, np.arange(0, 60_001, 250)
    book = stylised_book(depth, 60_001, seed=7)
    flow, mid = np.append(0.0, np.cumsum(reduce.order_flow(*book))), (book[0] + book[2]) / 2
    ofi, change = np.diff(flow[cuts]), np.diff(mid[cuts])
    assert np.abs(change - ofi / (2 * depth)).max() < 1
    found = code.fit(change[None], ofi[None])
    assert abs(found.slope[0, 0] - 1 / (2 * depth)) <= 1 / ofi.std()
    assert found.r2[0] >= 1 - 1 / change.var() > 0.5


def test_a_sealed_study_asks_for_no_later_day(monkeypatch):
    asked = []
    monkeypatch.setattr(code, "cached", lambda name, make, keep_raw: asked.append(name) or day())
    plan = {"contracts": ["A", "B"], "first": "2023-05-17", "last": "2024-03-30", "every": 8}
    sealed = SimpleNamespace(design={"binance": plan}, module=STUDY.module, visible=lambda table: table[table.index <= pd.Timestamp("2023-06-08 23:59")])
    halves = code.panel.__wrapped__(sealed, "binance")
    assert sorted({name[-10:] for name in asked}) == ["2023-05-17", "2023-05-25", "2023-06-02"] and len(halves) == 6 * 48


class OpenStudy(SimpleNamespace):
    __hash__ = object.__hash__  # the panels are remembered per study


def test_every_table_is_built_when_the_study_is_open(monkeypatch):
    """Invented days in which resting orders earn 1.5 and lose 2 basis points and trades say nothing new."""
    def invented(name, make, keep_raw):
        rows, rng = day(seed=zlib.crc32(name.encode())), np.random.default_rng(zlib.crc32(name.encode()))
        rows["depth"] *= np.append(1.0, np.repeat(np.exp(0.01 * rng.standard_normal(48)), 180))
        if "bybit" in name:  # books only
            return rows
        rows["trades"] = 0.5 * rows["ofi"] + 150.0 * rng.standard_normal(len(rows))
        for side, value in (("all", 100.0), ("with", 60.0), ("against", 40.0)):
            rows[f"value_{side}"], rows[f"earned_{side}"], rows[f"moved_{side}"] = value, 1.5 * value, 2.0 * value
        return rows

    design = copy.deepcopy(STUDY.design)
    for exchange, step in (("binance", 40), ("bybit", 200)):
        design[exchange] |= {"every": step, "contracts": design[exchange]["contracts"][:3]}
    study = OpenStudy(design=design, sealed=False, module=STUDY.module, visible=lambda table: table,
                      development=(pd.Timestamp("2023-05-16"), pd.Timestamp("2023-06-08 23:59")))
    monkeypatch.setattr(code, "cached", invented)
    stocks = code.half_hours(day()).assign(day=pd.Timestamp("2011-03-01"), contract="BAC")
    monkeypatch.setattr(code, "author_quotes", lambda study: stocks)
    code.panel.cache_clear()
    found = {effect.id: effect for effect in code.effects(study)}
    assert list(found) == [effect["id"] for effect in design["effect"]]
    everything = {name: effect.estimate(np.ones(len(effect.dates), bool)).estimate for name, effect in found.items()}
    assert everything["order_flow"] == pytest.approx(90, abs=1) and everything["on_bybit"] == pytest.approx(90, abs=1)
    assert everything["beyond_trades"] == pytest.approx(90 - 45, abs=2)  # half of the variance of trades is order flow
    assert everything["still_there"] == pytest.approx(100, abs=2) and everything["resting_order_loss"] == pytest.approx(0.5)
    tables = code.tables(study)
    comparison = tables["comparison"].set_index("Average")
    assert list(comparison) == ["Paper", "BAC and CVX 2011", "Binance development", "Binance later", "Bybit later"]
    details = tables["details"].set_index("Average")["Binance later"]
    assert details["Trades significant beside order flow, % of half-hours"] < 12
    assert np.isnan(comparison.loc["R² of trades alone %", "Bybit later"].astype(float))
    result = tables["sides"].set_index("Who")
    assert result.loc["Resting order, any trade", "Result"] == pytest.approx(-0.5)
    assert result["Share of value %"].tolist()[:3] == pytest.approx([100, 60, 40]) and result["Result"].iloc[-2] == -5
    assert details["Part of the move still there a minute later %"] == pytest.approx(100, abs=2)
    assert len(tables["contracts"]) == 3 and tables["calendar"]["Bybit days"].sum() == len(found["on_bybit"].dates)
    code.panel.cache_clear()
