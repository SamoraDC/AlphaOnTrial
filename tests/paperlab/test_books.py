"""The Rust replay of an order book against a slow and simple one in Python, on a day of random messages."""

import gzip
import hashlib
import json
import shutil
import zipfile

import numpy as np
import pandas as pd
import pytest

from paperlab import books, sources

pytestmark = pytest.mark.skipif(shutil.which("rustc") is None, reason="the replay is a Rust program")
MIDNIGHT = 1_679_270_400_000  # 2023-03-20
PROGRAM = hashlib.sha256(books.PROGRAM.read_bytes()).hexdigest()


def messages(seed: int, count: int, levels: int = 260) -> list:
    """(sent, type, number, bids, asks) as Bybit sends them, with a second full book, a lost message and a clock that runs back."""
    rng = np.random.default_rng(seed)
    middle, sent, number, out = 5000, MIDNIGHT + 1234, 77, []
    bids, asks = {}, {}
    for i in range(count):
        full = i in (0, count // 2)
        if full:
            bids = {middle - k: float(rng.integers(1, 90_000)) / 1000 for k in range(1, levels) if rng.random() < 0.9}
            asks = {middle + k: float(rng.integers(1, 90_000)) / 1000 for k in range(0, levels) if rng.random() < 0.9}
            changes = dict(bids), dict(asks)
        else:
            changes = {}, {}
            move = int(rng.integers(-2, 3))
            middle += move
            for side, change, sign in ((bids, changes[0], -1), (asks, changes[1], 1)):
                for price in [p for p in side if sign * (p - middle) < (1 if sign < 0 else 0)]:
                    change[price] = 0.0
                for k in rng.integers(1 if sign < 0 else 0, 40, size=int(rng.integers(0, 9))):
                    change[middle + sign * int(k)] = 0.0 if rng.random() < 0.3 else float(rng.integers(1, 90_000)) / 1000
                for price, size in change.items():
                    side.pop(price, None)
                    if size:
                        side[price] = size
        out.append((sent, "snapshot" if full else "delta", number, *changes))
        sent += int(rng.choice([-20, 3, 100, 101, 99, 700, 100], p=[0.02, 0.08, 0.3, 0.2, 0.2, 0.02, 0.18]))
        number += 2 if i == count // 3 else 1
    return out


def write(folder, day: list, trades: pd.DataFrame) -> tuple:
    book, prints = folder / "book.zip", folder / "trades.csv.gz"
    side = lambda x: [[f"{p / 100:.2f}", f"{q:.3f}".rstrip("0").rstrip(".")] for p, q in x.items()]  # noqa: E731
    lines = [json.dumps({"topic": "orderbook.500.X", "type": kind, "ts": sent, "data": {
        "s": "X", "b": side(bids), "a": side(asks), "u": number, "seq": 9}, **({"cts": sent - 4} if number % 2 else {})},
        separators=(",", ":")) for sent, kind, number, bids, asks in day]
    with zipfile.ZipFile(book, "w") as archive:
        archive.writestr("day.data", "\n\n".join(lines) + "\n")
    with gzip.open(prints, "wt") as text:
        trades.to_csv(text, index=False)
    return book, prints


def flow(new: list, old: list, m: int, bid: bool) -> float:
    if m >= len(new) or m >= len(old):
        return 0.0
    (price, size), (price_before, size_before) = new[m], old[m]
    if price == price_before:
        return size - size_before
    return size if (price > price_before) == bid else -size_before


def simple(day: list) -> list:
    """Per message: time held at its maximum, bids and asks from the best price on, and the flow of ten levels."""
    book, clock, before, out = ({}, {}), 0, None, []
    for sent, kind, _, *changes in day:
        clock = max(clock, sent - MIDNIGHT)
        if kind == "snapshot":
            book, before = ({}, {}), None
        for side, change in zip(book, changes):
            for price, size in change.items():
                side.pop(price, None)
                if size:
                    side[price] = size
        now = sorted(book[0].items(), reverse=True), sorted(book[1].items())
        flows = [0.0] * 10 if before is None else [flow(now[0], before[0], m, True) - flow(now[1], before[1], m, False) for m in range(10)]
        out.append((clock, now, flows))
        before = now
    return out


@pytest.fixture(scope="module")
def reduced(tmp_path_factory):
    folder, rng = tmp_path_factory.mktemp("book"), np.random.default_rng(5)
    day = messages(3, 900)
    instants = np.sort(rng.integers(0, 60_000, 400)) + MIDNIGHT + rng.integers(0, 9, 400) / 10
    trades = pd.DataFrame({"timestamp": np.repeat(instants, 2) / 1000, "side": np.repeat(rng.choice(["Buy", "Sell"], 400), 2),
                           "size": rng.integers(1, 5000, 800) / 1000, "price": 50 + rng.integers(-9, 9, 800) / 100, "RPI": rng.integers(0, 2, 800)})
    files = write(folder, day, trades[::-1])  # as the files of the first years, backwards
    return simple(day), trades, books._reduce(*files, "2023-03-20", "linear", True, PROGRAM), day


def last_before(states: list, end: float):
    known = [state for state in states if state[0] <= end]
    return known[-1] if known else None


def test_state_of_every_step_is_the_last_one_sent_by_its_end(reduced):
    states, _, tables, _ = reduced
    tenths = tables["tenths"]
    assert len(tenths) == 864_000
    assert tenths.loc[:11, "bid"].isna().all() and tenths.loc[:11, "updates"].eq(0).all()  # the first message comes at 1.234 s
    for row in [*range(12, 40), *range(100, 900, 7), 863_999]:
        _, (bids, asks), _ = last_before(states, (row + 1) * 100)
        expected = [bids[0][0] / 100, asks[0][0] / 100, bids[0][1], asks[0][1], *(sum(q for _, q in side[:5]) for side in (bids, asks))]
        assert np.allclose(tenths.iloc[row, :6].to_numpy(float), expected, rtol=2e-4), row
        for name, side in (("bid", bids), ("ask", asks)):
            level = tables["deep"].iloc[row]
            assert np.allclose(level[[f"{name}_gap_{k}" for k in range(1, 11)]].to_numpy(float), [abs(p - side[0][0]) / 100 for p, _ in side[:10]], atol=1e-6)
            assert np.allclose(level[[f"{name}_size_{k}" for k in range(1, 11)]].to_numpy(float), [q for _, q in side[:10]], rtol=2e-4)


def test_flows_and_messages_are_counted_in_their_own_step(reduced):
    states, _, tables, _ = reduced
    for table, step, groups in ((tables["tenths"], 100, {"flow": (0, 1), "flow_2to5": (1, 5), "flow_6to10": (5, 10)}),
                                (tables["seconds"], 1000, {f"flow_{m}": (m - 1, m) for m in range(1, 11)})):
        rows = np.array([int(np.ceil(clock / step)) - 1 for clock, _, _ in states])
        for name, (first, last) in groups.items():
            sums = np.bincount(rows, [sum(flows[first:last]) for _, _, flows in states], minlength=len(table))
            assert np.allclose(table[name], sums, rtol=2e-4, atol=1e-3), name
    assert np.array_equal(tables["tenths"]["updates"], np.bincount([int(np.ceil(c / 100)) - 1 for c, _, _ in states], minlength=864_000))


def test_time_and_delay_of_the_last_message_of_a_step(reduced):
    states, _, tables, day = reduced
    last, late = {}, {}
    for (clock, _, _), message in zip(states, day):
        row = int(np.ceil(clock / 100)) - 1
        last[row], late[row] = clock - 100 * row, 4 if message[2] % 2 else -1
    for name, expected in (("last", last), ("sent_after", late)):
        found = tables["tenths"][name]
        assert found[found.index.isin(expected)].to_dict() == expected and (found[~found.index.isin(expected)] == -1).all()
    assert 1 <= min(last.values()) and max(last.values()) == 100


def test_levels_depth_and_costs_come_from_the_best_200_levels(reduced):
    states, _, tables, _ = reduced
    seconds, compared = tables["seconds"], 0
    for row in range(2, 90):
        _, (bids, asks), _ = last_before(states, (row + 1) * 1000)
        mid = (bids[0][0] + asks[0][0]) / 200
        for name, side in (("bid", bids), ("ask", asks)):
            assert np.allclose(seconds.loc[row, [f"{name}_gap_{k}" for k in range(1, 11)]].to_numpy(float),
                               [abs(p - side[0][0]) / 100 for p, _ in side[:10]], atol=1e-6)
            assert np.allclose(seconds.loc[row, [f"{name}_size_{k}" for k in range(1, 11)]].to_numpy(float), [q for _, q in side[:10]], rtol=2e-4)
            seen = [(abs(p / 100 / mid - 1) * 1e4, p / 100, q) for p, q in side[:200]]
            assert np.isclose(seconds.loc[row, f"{name}_reach"], seen[-1][0], rtol=2e-4)
            for band in books.BANDS:
                offered = sum(p * q for far, p, q in seen if far <= band + 1e-9) if len(side) < 200 or seen[-1][0] >= band else np.nan
                assert np.isclose(seconds.loc[row, f"{name}_{band}bp"], offered, rtol=2e-4, equal_nan=True)
            for label, dollars in zip(books.ORDERS, (1e4, 1e5, 1e6)):
                spent = coins = 0.0
                for _, p, q in seen:
                    part = min(dollars - spent, p * q)
                    spent, coins = spent + part, coins + part / p
                paid = abs(spent / coins / mid - 1) * 1e4 if spent >= dollars - 1e-6 else np.nan
                assert np.isclose(seconds.loc[row, f"{name}_cost_{label}"], paid, rtol=1e-3, atol=1e-6, equal_nan=True)
                compared += np.isfinite(paid)
    assert compared > 100


def test_the_rows_before_a_full_book_still_see_the_old_one(reduced):
    states, _, tables, day = reduced
    moment = next(m[0] for i, m in enumerate(day) if m[1] == "snapshot" and i > 0) - MIDNIGHT
    row = int(np.ceil(moment / 100)) - 2
    assert np.isfinite(tables["tenths"].loc[row, ["bid_10k", "ask_10k"]].to_numpy(float)).all()
    assert np.isfinite(tables["seconds"].loc[int(np.ceil(moment / 1000)) - 2, ["bid_reach", "ask_cost_10k"]].to_numpy(float)).all()


def test_distance_to_the_average_price_of_a_large_order(monkeypatch, tmp_path):
    """400,000 dollars against a book with 100,000 on each level; in an inverse contract the sizes are dollars already."""
    bids, asks = {100_000 - k: 100.0 for k in range(1, 9)}, {100_000 + k: 100.0 for k in range(1, 9)}
    trades = pd.DataFrame({"timestamp": [MIDNIGHT / 1000 + 1], "side": ["Buy"], "size": [1.0], "price": [1000.0]})
    book, _ = write(tmp_path, [(MIDNIGHT + 500, "snapshot", 1, bids, asks)], trades)
    row = books.replay(book, MIDNIGHT, "linear", False, PROGRAM)[0]["tenths"].iloc[7]
    coins = 300 + (400_000 - 100 * sum(1000 + k / 100 for k in (1, 2, 3))) / 1000.04
    assert np.isclose(row["ask_400k"], (400_000 / coins / 1000.01 - 1) * 1e4, rtol=1e-6) and 0.1 < row["bid_400k"] < 0.2
    assert row["ask_10k"] == row["bid_10k"] == 0.0  # the best level alone holds more
    inverse = books.replay(book, MIDNIGHT, "inverse", False, PROGRAM)[0]["tenths"].iloc[7]
    assert np.isnan(inverse["ask_400k"]) and np.isnan(inverse["ask_10k"])  # 800 dollars in all


def test_trades_of_one_instant_are_one_order_and_meet_the_quotes_sent_before(reduced):
    states, trades, tables, _ = reduced
    orders = tables["orders"]
    time = np.round(trades["timestamp"] * 1e4) / 10 - MIDNIGHT
    expected = trades.assign(time=time, block=((time.diff() != 0) | (trades["side"] != trades["side"].shift())).cumsum()).groupby("block")
    assert len(orders) == expected.ngroups and np.allclose(orders["time"], expected["time"].first(), atol=0.05)
    assert np.allclose(orders["size"], expected["size"].sum(), rtol=2e-4) and orders["time"].is_monotonic_increasing
    worst = expected.apply(lambda x: x["price"].max() if x["side"].iloc[0] == "Buy" else x["price"].min())
    assert np.allclose(orders["worst"], worst) and (orders["worst"] != orders["last"]).any()
    assert np.allclose(orders["hidden"], expected.apply(lambda x: (x["size"] * (x["RPI"] > 0)).sum()), rtol=2e-4)
    assert np.allclose(orders["price"], expected.apply(lambda x: np.average(x["price"], weights=x["size"])), rtol=1e-12)
    retail = expected.apply(lambda x: (x["size"] * x["price"] * x["RPI"]).sum() / max((x["size"] * x["RPI"]).sum(), 1e-9)).to_numpy()
    assert np.allclose(orders["hidden_price"], np.where(orders["hidden"] > 0, retail, np.nan), equal_nan=True)
    for _, order in orders.iloc[::17].iterrows():
        earlier = [state for state in states if state[0] < order["time"]]
        assert np.isnan(order["bid"]) if not earlier else np.isclose(order["bid"], earlier[-1][1][0][0][0] / 100)


def test_trades_are_counted_with_the_first_book_that_follows_them(reduced):
    _, _, tables, _ = reduced
    orders, tenths = tables["orders"], tables["tenths"]
    known, phase = [], 100
    for row, last in enumerate(tenths["last"][:700]):
        phase = last if last >= 0 else phase
        known.append(100 * row + phase)  # up to this moment row is known
    own_row = [next(row for row, moment in enumerate(known) if moment >= time) for time in orders["time"]]
    assert (np.array(own_row) != np.ceil(orders["time"] / 100) - 1).any()
    for name, sign, extreme in (("buy", 1, "buy_high"), ("sell", -1, "sell_low")):
        own = orders[orders["side"] == sign]
        rows = np.array(own_row)[orders["side"] == sign]
        assert np.allclose(own.groupby(rows)["size"].sum(), tenths[name][tenths[f"{name}_orders"] > 0], rtol=5e-4)
        assert tenths[f"{name}_orders"].sum() == len(own)
        assert np.allclose(sign * (sign * own["worst"]).groupby(rows).max(), tenths[extreme].dropna())


def test_quality_notes(reduced):
    note, day = reduced[2]["notes"].iloc[0], messages(3, 900)
    assert (note["messages"], note["full"], note["lost"]) == (900, 2, 1)
    assert note["first_lost_ms"] == max(m[0] for m in day[:302]) - MIDNIGHT
    assert (note["full_inside"], note["full_differs"]) == (1, 1) and note["first_full_ms"] == max(m[0] for m in day[:451]) - MIDNIGHT
    assert note["clock_back"] == sum(b[0] < max(m[0] for m in day[: i + 1]) for i, b in enumerate(day[1:])) > 0
    assert note["with_engine_time"] == sum(m[2] % 2 for m in day) and note["sent_after_ms"] == 4


@pytest.mark.parametrize("text, problem", [
    ("<html>not found</html>\n", "neither a full book nor a change"),
    ('{"type":"snapshot","ts":1679270400500,"data":{"b":[["1.0","2.0","3.0"]],"a":[],"u":4}}\n', "more than two numbers"),
    ('{"type":"snapshot","ts":1679270400500,"data":{"b":[["1.0e3","2.0"]],"a":[],"u":4}}\n', "not a number"),
    ("", "empty")])
def test_a_file_that_is_something_else_stops_the_program(text, problem, tmp_path):
    with zipfile.ZipFile(tmp_path / "day.zip", "w") as archive:
        archive.writestr("day", text)
    with pytest.raises(ValueError, match=problem):
        books.replay(tmp_path / "day.zip", MIDNIGHT, "linear", False, PROGRAM)


def test_a_sealed_study_cannot_read_a_later_day():
    with sources.only(None, pd.Timestamp("2023-06-08")), pytest.raises(RuntimeError, match="sealed"):
        books.read("tenths", "BTCUSDT", "2024-01-01")


@pytest.mark.parametrize("levels, seen", [(199, True), (200, False), (260, False)])
def test_depth_beyond_the_last_of_200_levels_is_missing(levels, seen, tmp_path):
    """Files hold 200 or 500 levels; a book with fewer is known completely."""
    side = {k: 1.0 for k in range(1, levels + 1)}
    day = [(MIDNIGHT + 500, "snapshot", 1, {100_000 - k: q for k, q in side.items()}, {100_000 + k: q for k, q in side.items()})]
    trades = pd.DataFrame({"timestamp": [MIDNIGHT / 1000 + 1], "side": ["Buy"], "size": [1.0], "price": [1000.0]})
    book, _ = write(tmp_path, day, trades)
    seconds = books.replay(book, MIDNIGHT, "linear", False, PROGRAM)[0]["seconds"].iloc[5]
    assert np.isclose(seconds["bid_reach"], min(levels, 200) / 10) and np.isclose(seconds["bid_10bp"], sum(1000 - k / 100 for k in range(1, 101)))
    assert np.isnan(seconds["bid_50bp"]) != seen


def test_an_unknown_side_of_a_trade_stops_the_reader(tmp_path):
    trades = pd.DataFrame({"timestamp": [MIDNIGHT / 1000 + 1], "side": [""], "size": [1.0], "price": [1000.0]})
    _, prints = write(tmp_path, messages(1, 2), trades)
    with pytest.raises(ValueError, match="neither bought nor sold"):
        books._trades(prints, MIDNIGHT)
