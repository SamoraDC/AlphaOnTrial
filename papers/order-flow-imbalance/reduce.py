"""
From raw files to one row per ten seconds: the slow part, done once per contract and day.

``sources.cached`` makes every table again when this file changes, so it holds nothing but the reduction.
"""

import json
import zipfile
from array import array
from typing import Callable, Dict, Iterable, Iterator, List, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv

from paperlab import crypto
from paperlab.sources import fetch

STEP = 10_000  # ms, the interval of the paper; also how long after a trade its result is measured

Quotes = Tuple[np.ndarray, ...]  # time in ms, bid, bid size, ask, ask size


def order_flow(bid: np.ndarray, bid_size: np.ndarray, ask: np.ndarray, ask_size: np.ndarray) -> np.ndarray:
    """The e_n of the paper (p. 4) for every quote after the first: demand added minus supply added."""
    demand = (bid[1:] >= bid[:-1]) * bid_size[1:] - (bid[1:] <= bid[:-1]) * bid_size[:-1]
    supply = (ask[1:] <= ask[:-1]) * ask_size[1:] - (ask[1:] >= ask[:-1]) * ask_size[:-1]
    return demand - supply


def _ends(group: np.ndarray) -> np.ndarray:
    """Positions where a run of equal values ends. The last position is left out, its run may go on."""
    return np.flatnonzero(group[1:] != group[:-1])


class Path(NamedTuple):
    """The mid-price at every change and the flow up to every tenth of a second, to look them up at a trade."""

    time: np.ndarray
    mid: np.ndarray
    start: int
    flow: np.ndarray

    def before(self, time: np.ndarray) -> np.ndarray:
        return self.mid[np.maximum(np.searchsorted(self.time, time, side="left") - 1, 0)]

    def at(self, time: np.ndarray) -> np.ndarray:
        return self.mid[np.maximum(np.searchsorted(self.time, time, side="right") - 1, 0)]

    def imbalance_before(self, time: np.ndarray) -> np.ndarray:
        """OFI of the ten seconds up to the last full tenth of a second before each time."""
        last = np.maximum(np.ceil((time - self.start) / 100.0).astype(int) - 1, 0)
        return self.flow[last] - self.flow[np.maximum(last - STEP // 100, 0)]


def ten_seconds(blocks: Iterable[Quotes], start: int, steps: int) -> Tuple[pd.DataFrame, Path]:
    """
    One row per interval (t - 10 s, t]: the mid-price at its end and sums over the quotes inside. Row 0 is the start.

    ``ofi_quiet`` leaves out the quotes that change a best price. ``ofi_100ms`` and ``ofi_1s`` see only the last
    quote of every tenth of a second and of every second.
    """
    sums = {name: np.zeros(steps + 1) for name in ("ofi", "ofi_quiet", "quotes", "depth", "spread")}
    closing, by_tenth = np.full(steps + 1, np.nan), np.zeros(steps * STEP // 100 + 1)
    last, sampled, times, mids = None, [], [], []
    for block in blocks:
        block = np.stack([np.asarray(column, dtype=float) for column in block])
        block = block[:, (block[0] <= start + steps * STEP) & (block[1:] > 0).all(axis=0)]  # positive, as in the paper
        if not block.size:
            continue
        seen = np.concatenate([block[:, :1] if last is None else last, block], axis=1)
        seen[0] = np.maximum.accumulate(seen[0])  # the order of the exchange counts; a clock that runs back is held
        time, bid, bid_size, ask, ask_size = seen
        last = seen[:, -1:]
        flow, mid = order_flow(bid, bid_size, ask, ask_size), (bid + ask) / 2.0
        quiet = (bid[1:] == bid[:-1]) & (ask[1:] == ask[:-1])
        step = np.clip(np.ceil((time - start) / STEP), 0, steps).astype(int)
        for name, values in (("ofi", flow), ("ofi_quiet", flow * quiet), ("quotes", np.ones(len(flow))),
                             ("depth", (bid_size + ask_size)[1:] / 2.0), ("spread", (ask - bid)[1:])):
            sums[name] += np.bincount(step[1:], values, minlength=steps + 1)
        ends = np.append(_ends(step), len(step) - 1)
        closing[step[ends]] = mid[ends]
        tenth = np.clip(np.ceil((time - start) / 100.0), 0, len(by_tenth) - 1).astype(int)
        by_tenth += np.bincount(tenth[1:], flow, minlength=len(by_tenth))
        sampled.append(seen[:, _ends(tenth)])
        moved = np.flatnonzero(np.diff(mid)) + 1
        times.append(time[moved] if times else np.append(time[0], time[moved]))
        mids.append(mid[moved] if mids else np.append(mid[0], mid[moved]))
    path = Path(np.concatenate(times), np.concatenate(mids), start, np.cumsum(by_tenth))
    closing[0] = path.mid[0] if np.isnan(closing[0]) else closing[0]
    rows = pd.DataFrame({"mid": pd.Series(closing).ffill(), **sums})
    sampled = np.concatenate([*sampled, last], axis=1)
    for name, width in (("ofi_100ms", 100.0), ("ofi_1s", 1000.0)):
        keep = np.append(_ends(np.ceil((sampled[0] - start) / width)), sampled.shape[1] - 1)
        time, *quotes = sampled[:, keep]
        step = np.clip(np.ceil((time - start) / STEP), 0, steps).astype(int)
        rows[name] = np.bincount(step[1:], order_flow(*quotes), minlength=steps + 1)
    rows["tick"] = tick_size(sampled[[1, 3]])
    return rows, path


def tick_size(prices: np.ndarray) -> float:
    """The greatest common step of all prices seen."""
    levels = np.unique(np.round(np.asarray(prices) * 1e8).astype(np.int64))
    return float(np.gcd.reduce(np.diff(levels)) / 1e8) if len(levels) > 1 else np.nan


def add_trades(rows: pd.DataFrame, path: Path, time: np.ndarray, price: np.ndarray, quantity: np.ndarray,
               buyer: np.ndarray) -> pd.DataFrame:
    """
    Trades per interval; ``buyer`` is True when a buyer crossed the spread.

    For every trade: what the resting order earned against the mid-price just before, and how far the mid-price
    moved against it in the next ten seconds, in basis points and weighted by value. ``with`` holds the trades in
    the direction of the imbalance of the ten seconds before them, ``against`` those in the other direction.
    """
    steps = len(rows) - 1
    step = np.clip(np.ceil((time - path.start) / STEP), 0, steps).astype(int)
    sign = np.where(buyer, 1.0, -1.0)
    rows["trades"] = np.bincount(step, sign * quantity, minlength=steps + 1)
    before, after, value = path.before(time), path.at(time + STEP), price * quantity
    earned, moved = sign * (price - before) / before * 1e4, sign * (after - before) / before * 1e4
    known, direction = time + STEP <= path.start + steps * STEP, sign * path.imbalance_before(time)
    for side, mine in (("all", known), ("with", known & (direction > 0)), ("against", known & (direction < 0))):
        for name, weight in (("value", value), ("earned", value * earned), ("moved", value * moved)):
            rows[f"{name}_{side}"] = np.bincount(step[mine], weight[mine], minlength=steps + 1)
    return rows


# ------------------------------------------------------------------------- the files


def _columns(url: str, names: List[str], wanted: List[str]) -> Iterator[List[np.ndarray]]:
    """A zipped CSV file of Binance in pieces: the shared reader needs too much memory for a busy day."""
    kinds = {"time": pa.int64(), "buyer_is_maker": pa.bool_()}
    with zipfile.ZipFile(fetch(url, timeout=600)) as archive, archive.open(archive.namelist()[0]) as raw:
        header = int(not raw.peek(1)[:1].isdigit())
        reading = pyarrow.csv.ReadOptions(use_threads=False, block_size=1 << 24, column_names=names, skip_rows=header)
        converting = pyarrow.csv.ConvertOptions(include_columns=wanted,
                                                column_types={name: kinds.get(name, pa.float64()) for name in wanted})
        for batch in pyarrow.csv.open_csv(raw, read_options=reading, convert_options=converting):
            yield [column.to_numpy(zero_copy_only=False) for column in batch.columns]


def _midnight(day: str) -> int:
    return int(pd.Timestamp(day).timestamp()) * 1000


class OutOfOrder(ValueError):
    pass


def _numbered(blocks: Iterable[List[np.ndarray]]) -> Iterator[List[np.ndarray]]:
    """The blocks without their first column, the number of the update, which must never fall."""
    last = -np.inf
    for number, *quotes in blocks:
        if number[0] < last or (np.diff(number) < 0).any():
            raise OutOfOrder
        last = number[-1]
        yield quotes


def binance_day(contract: str, day: str) -> pd.DataFrame:
    """Every update of the best quotes and every trade of a USD-M future."""
    address = {"market": "futures/um", "span": "daily", "symbol": contract, "date": day}
    quotes = lambda: _columns(crypto.ARCHIVE.format(kind="bookTicker", **address), crypto.QUOTES,  # noqa: E731
                              ["update", "time", "bid", "bid_size", "ask", "ask_size"])
    try:
        rows, path = ten_seconds(_numbered(quotes()), _midnight(day), 8640)
    except OutOfOrder:  # no file of the development days; it needs the whole day in memory
        whole = np.concatenate([np.stack(block) for block in quotes()], axis=1)
        rows, path = ten_seconds([whole[1:, np.argsort(whole[0], kind="stable")]], _midnight(day), 8640)
    trades = _columns(crypto.ARCHIVE.format(kind="aggTrades", **address), crypto.TRADES[:7],
                      ["time", "price", "quantity", "buyer_is_maker"])
    time, price, quantity, maker = (np.concatenate(column) for column in zip(*trades))
    return add_trades(rows, path, time, price, quantity, ~maker.astype(bool))


def best_quotes(lines: Iterable[bytes]) -> np.ndarray:
    """
    Time, best bid, its size, best ask and its size after every message of a Bybit book.

    The same answer as ``crypto.rebuild`` in a fraction of the time: the best price is followed, not searched.
    """
    bids: Optional[Dict[float, float]] = None
    out = array("d")
    for line in lines:
        message = json.loads(line)
        if message["type"] == "snapshot":
            bids, asks, bid, ask = {}, {}, None, None
        if bids is None:  # changes to a book that was not sent yet
            continue
        for price, size in message["data"]["b"]:
            price, size = float(price), float(size)
            if size:
                bids[price] = size
                bid = price if bid is None or price > bid else bid
            else:
                bids.pop(price, None)
                bid = max(bids, default=None) if price == bid else bid
        for price, size in message["data"]["a"]:
            price, size = float(price), float(size)
            if size:
                asks[price] = size
                ask = price if ask is None or price < ask else ask
            else:
                asks.pop(price, None)
                ask = min(asks, default=None) if price == ask else ask
        if bid is not None and ask is not None:
            out.extend((message.get("cts", message["ts"]), bid, bids[bid], ask, asks[ask]))
    return np.array(out).reshape(-1, 5).T


def bybit_day(contract: str, day: str) -> pd.DataFrame:
    """Best quotes of a USDT perpetual; ``ofi_100ms`` means the same whether a file sends ten books a second or more."""
    depth = 200 if day >= crypto.BYBIT_DEPTH_CHANGE else 500
    address = crypto.BYBIT_BOOK.format(market="linear", symbol=contract, date=day, depth=depth)
    with zipfile.ZipFile(fetch(address, timeout=600)) as archive, archive.open(archive.namelist()[0]) as lines:
        return ten_seconds([tuple(best_quotes(lines))], _midnight(day), 8640)[0]


READERS = {"binance": binance_day, "bybit": bybit_day}


def reader(exchange: str, contract: str, day: str) -> Callable[[], pd.DataFrame]:
    """What ``sources.cached`` needs to make the table of one contract and day."""
    return lambda: READERS[exchange](contract, day)
