"""
Every change of the best quotes of a Binance future on one day: 45 million rows for Bitcoin, read once.

"trips" keeps what the paper's imbalance taker earns when he reads every quote, "grid" the last quotes of every tenth of a second.
The file holds nothing but this reduction: when it changes, the days are downloaded again.
"""

import zipfile
from functools import lru_cache
from typing import Dict, List, NamedTuple

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv

from paperlab.sources import cached, fetch

ARCHIVE = "https://data.binance.vision/data/futures/um/daily/bookTicker/{symbol}/{symbol}-bookTicker-{date}.zip"
COLUMNS = ["update", "bid", "bid_size", "ask", "ask_size", "time", "sent"]
STEPS = 864_000  # tenths of a second in a day
PARTS = 8  # of a day, sorted one after the other
SCALE = 100.0  # prices are kept as whole hundredths of a dollar
DELAYS = (0, 10, 100, 500)  # ms


class Quotes(NamedTuple):
    """Every update of the best quotes in the order of the exchange; prices in hundredths of a dollar, time in ms after midnight."""

    time: np.ndarray
    bid: np.ndarray
    ask: np.ndarray
    lean: np.ndarray  # 1 when the imbalance is above the threshold, -1 when it is below minus the threshold, else 0


def round_trips(q: Quotes, delays=DELAYS) -> pd.DataFrame:
    """
    The imbalance taker: buys at the ask when the imbalance is above the threshold, sells at the bid when it is below minus the
    threshold, never holds more than one unit. A signal against the position closes it and opens the opposite one.

    One row per round trip: ``open`` and ``close`` in ms, ``side``, and for each delay D in ms ``gain_D``, the profit in basis points
    at the quotes that were valid D ms after each signal, before fees. The first signal opens; the last position is not closed.
    """
    strong = np.flatnonzero(q.lean)
    turn = strong[np.flatnonzero(np.diff(q.lean[strong], prepend=0))]
    side, out = q.lean[turn].astype(float), {}
    for delay in delays:
        at = turn if delay == 0 else np.searchsorted(q.time, q.time[turn] + delay, side="right") - 1
        inwards = np.where(side > 0, q.ask[at], q.bid[at]).astype(float)  # the price at which this signal trades
        out[f"gain_{delay}"] = side[:-1] * (inwards[1:] / inwards[:-1] - 1.0) * 1e4
    return pd.DataFrame({"open": q.time[turn][:-1], "close": q.time[turn][1:], "side": side[:-1].astype(np.int8), **out})


def read(symbol: str, day: str, threshold: float) -> Dict[str, pd.DataFrame]:
    """Both tables of a day: the sums of the round trips that began in each hour, and the last quotes of each step of 0.1 s (time in ms up to the end of the step)."""
    midnight = int(pd.Timestamp(day).timestamp()) * 1000
    parts: List[List[tuple]] = [[] for _ in range(PARTS)]
    newest = np.full(STEPS, -1, dtype=np.int64)  # number of the last update of each step
    count = np.zeros(STEPS, dtype=np.int32)
    book = np.full((4, STEPS), np.nan)
    kinds = {name: pa.int64() if name in ("update", "time") else pa.float64() for name in COLUMNS[:6]}
    with zipfile.ZipFile(fetch(ARCHIVE.format(symbol=symbol, date=day), timeout=600)) as archive, archive.open(archive.namelist()[0]) as raw:
        header = int(not raw.peek(1)[:1].isdigit())
        reading = pyarrow.csv.ReadOptions(use_threads=False, block_size=1 << 25, column_names=COLUMNS, skip_rows=header)
        converting = pyarrow.csv.ConvertOptions(include_columns=list(kinds), column_types=kinds)
        for batch in pyarrow.csv.open_csv(raw, read_options=reading, convert_options=converting):
            number, bid, bid_size, ask, ask_size, time = (column.to_numpy() for column in batch.columns)
            time = time - midnight
            inside = (time > 0) & (time <= STEPS * 100) & (bid_size + ask_size > 0)
            number, bid, bid_size, ask, ask_size, time = (x[inside] for x in (number, bid, bid_size, ask, ask_size, time))
            step = (time + 99) // 100 - 1
            count += np.bincount(step, minlength=STEPS).astype(np.int32)
            order = np.lexsort((number, step))  # the file mixes different hours of the day line by line
            ends = order[np.append(np.flatnonzero(np.diff(step[order])), len(order) - 1)] if len(order) else order
            ends = ends[number[ends] > newest[step[ends]]]
            newest[step[ends]] = number[ends]
            book[:, step[ends]] = np.stack([x[ends] for x in (bid, ask, bid_size, ask_size)])
            imbalance = (bid_size - ask_size) / (bid_size + ask_size)
            lean = (imbalance > threshold).astype(np.int8) - (imbalance < -threshold).astype(np.int8)
            kept = (number, time.astype(np.int32), np.round(bid * SCALE).astype(np.int32), np.round(ask * SCALE).astype(np.int32), lean)
            part = (step * PARTS // STEPS).astype(np.int8)
            for k in np.unique(part):
                parts[k].append(tuple(x[part == k] for x in kept))
    found = []
    for k, blocks in enumerate(parts):
        parts[k] = []
        if not blocks:
            continue
        number, *columns = (np.concatenate(x) for x in zip(*blocks))
        order = np.argsort(number, kind="stable")
        time, bid, ask, lean = (x[order] for x in columns)
        changed = np.append(True, (np.diff(bid) != 0) | (np.diff(ask) != 0) | (np.diff(lean) != 0))  # the rest repeats itself
        found.append((np.maximum.accumulate(time)[changed], bid[changed], ask[changed], lean[changed]))
    grid = pd.DataFrame(book.T, columns=["bid", "ask", "bid_size", "ask_size"]).assign(updates=count)
    grid[["bid_size", "ask_size"]] = grid[["bid_size", "ask_size"]].astype(np.float32)
    trips = round_trips(Quotes(*(np.concatenate(x) for x in zip(*found))))
    hours = trips.assign(n=1, held=(trips["close"] - trips["open"]) / 1000.0).groupby(trips["open"] // 3_600_000).sum()
    return {"trips": hours.drop(columns=["open", "close", "side"]).reindex(range(24), fill_value=0), "grid": grid.ffill()}


_read = lru_cache(maxsize=1)(read)


def table(name: str, symbol: str, day: str, threshold: float) -> pd.DataFrame:
    """The table "trips" or "grid" of one contract and day; the file of 0.4 GB is read once for both and deleted."""

    def maker(which: str):
        return lambda: _read(symbol, day, threshold)[which]

    both = {which: cached(f"imbalance-maker-taker-{which}-{symbol}-{day}", maker(which), keep_raw=False) for which in ("trips", "grid")}
    _read.cache_clear()
    return both[name]
