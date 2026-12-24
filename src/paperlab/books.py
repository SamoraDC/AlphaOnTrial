"""
Order books and trades of Bybit, reduced once to the tables that the studies of market microstructure share.

A day of one contract is up to 200 MB of messages. ``read`` turns it into tables of a few MB and deletes the raw files:

    tenths   864,000 rows, one per 0.1 s: state of the book at the end of the step, order flow and trades inside it
    seconds  86,400 rows: ten levels a side, order flow at each level, and from the best 200 levels the money offered
             near the mid-price (dollars; missing when the levels end before) and the cost of market orders (basis points)
    orders   one row per market order: side, size, prices, and the best quotes just before it
    notes    one row: messages, full books and lost messages, to judge the quality of the file
    deep     864,000 rows, only for ``DEEP``: ten levels a side every 0.1 s

Row k of a table with steps of S ms covers (k S, (k + 1) S] after midnight UTC. Its state is never later than the end of
the step. The clock of the book is the time at which Bybit sent the message, a few milliseconds after the matching
engine; the clock of the trades is the engine. Changes come in batches of about 0.1 s: what happens inside a batch is
seen only as a sum.

The batches of a contract come at the same phase of the step all day, and every contract has its own: 6 ms after the
start of a step for one, 75 ms for another. ``last`` gives this time (-1 without a message). In ``tenths`` a trade after the
last message of its step is counted in the next step, so that book and trades of a row are of one moment, and the
next row is one message later. Whoever compares two contracts must use ``last`` too, or the phase looks like one
leading the other: ``arena.known_to`` does so.

``bid_10k`` and ``ask_10k`` are basis points from the best price to the average price of an order of 10,000 dollars that
sells to the bids or buys from the asks, ``bid_400k`` and ``ask_400k`` the same for 400,000 dollars.
``price`` is the average price of a market order; its value is size times price, for inverse contracts the size itself.
``hidden`` is the part of the size that met orders for retail clients, which the book does not show, and
``hidden_price`` their average price.

Sizes and sums are kept to four digits, prices and times in full. The replay is a Rust program, books.rs, compiled when
it is needed (https://rustup.rs). This file holds nothing but the reduction and its own readers: when it changes, every
day has to be downloaded again.
"""

import gzip
import hashlib
import json
import os
import subprocess
import tempfile
import zipfile
from functools import lru_cache
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv

from paperlab import sources

try:
    import fcntl  # Linux and macOS
except ImportError:
    fcntl = None

PROGRAM = Path(__file__).with_name("books.rs")
BOOK = "https://quote-saver.bycsi.com/orderbook/{market}/{symbol}/{date}_{symbol}_ob{depth}.data.zip"
TRADES = {"spot": "https://public.bybit.com/spot/{symbol}/{symbol}_{date}.csv.gz"}
FUTURES_TRADES = "https://public.bybit.com/trading/{symbol}/{symbol}{date}.csv.gz"
SHALLOWER = "2025-08-21"  # books of futures hold 500 levels a side before this day, 200 from it on; spot always 200
TABLES = ("tenths", "seconds", "orders", "notes", "deep")
DEEP = (("linear", "BTCUSDT"), ("linear", "DOGEUSDT"))  # contracts that also get the table "deep"

DAY = 86_400_000  # ms
LEVELS = range(1, 11)
BANDS = (1, 2, 5, 10, 20, 50)  # basis points from the mid-price
ORDERS = ("10k", "100k", "1m")  # dollars
SIDES = ("bid", "ask")
QUOTES = ["time", "bid", "ask", "bid_size", "ask_size"]
STATE = ["bid", "ask", "bid_size", "ask_size", "bid_5", "ask_5", "bid_10k", "ask_10k", "bid_400k", "ask_400k",
         "flow", "flow_2to5", "flow_6to10", "updates", "last", "sent_after"]
LEVEL = [f"{side}_{what}_{k}" for side in SIDES for what in ("gap", "size") for k in LEVELS]
SECOND = [*LEVEL]
SECOND += [f"{side}_{what}" for side in SIDES
           for what in ("reach", *(f"{b}bp" for b in BANDS), *(f"cost_{o}" for o in ORDERS))]
SECOND += [f"flow_{k}" for k in LEVELS]


def read(table: str, symbol: str, date: str, market: str = "linear") -> pd.DataFrame:
    """One of ``TABLES`` for the day 'YYYY-MM-DD'; ``market`` is 'linear', 'spot' (sizes in coins) or 'inverse' (in dollars)."""
    sources.check_day(str(date))
    build(symbol, date, market)
    return sources.cached(*_maker(table, str(symbol), str(date), str(market)))


def build(symbol: str, date: str, market: str = "linear", keep_raw: bool = False) -> bool:
    """Makes the tables of a day unless they are there; True when there was something to do. One process at a time."""
    symbol, date, market = str(symbol), str(date), str(market)  # numpy's texts would look like other values
    makers = [_maker(table, symbol, date, market) for table in TABLES if table != "deep" or (market, symbol) in DEEP]
    if all(sources.kept(*maker) for maker in makers):
        return False
    folder = sources.CACHE.parent / "locks"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"l2-{market}-{symbol}-{date}").open("w") as lock:
        if fcntl:
            fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            for maker in makers:  # one replay for all tables
                sources.cached(*maker)
        finally:
            _reduce.cache_clear()
            if not keep_raw:
                for url in addresses(symbol, date, market):
                    sources.forget_file(url)
    return True


def _maker(table: str, symbol: str, date: str, market: str) -> Tuple[str, Callable[[], pd.DataFrame]]:
    code = b"\n".join(line for line in PROGRAM.read_bytes().splitlines() if not line.lstrip().startswith(b"//"))
    program = hashlib.sha256(code).hexdigest()

    def make() -> pd.DataFrame:
        files = [sources.fetch(url, timeout=600) for url in addresses(symbol, date, market)]
        return _reduce(*files, date, market, (market, symbol) in DEEP, program)[table]

    return f"l2-{market}-{symbol}-{date}-{table}", make


def addresses(symbol: str, date: str, market: str) -> List[str]:
    depth = 200 if market == "spot" or date >= SHALLOWER else 500
    return [BOOK.format(market=market, symbol=symbol, date=date, depth=depth),
            TRADES.get(market, FUTURES_TRADES).format(symbol=symbol, date=date)]


# --------------------------------------------------------------- the reduction


@lru_cache(maxsize=1)
def _reduce(book: Path, trades: Path, date: str, market: str, deep: bool, program: str) -> Dict[str, pd.DataFrame]:
    midnight = int(pd.Timestamp(date).timestamp()) * 1000
    tables, notes = replay(book, midnight, market, deep, program)
    orders = market_orders(*_trades(trades, midnight), tables.pop("quotes"), in_dollars=market == "inverse")
    tables["tenths"] = pd.concat([tables["tenths"], on_grid(orders, tables["tenths"]["last"].to_numpy())], axis=1)
    notes = pd.DataFrame([{**notes, "orders": len(orders)}])
    return {name: _short(table) for name, table in {**tables, "orders": orders, "notes": notes}.items()}


def _short(table: pd.DataFrame) -> pd.DataFrame:
    """Every 32-bit number with 12 instead of 23 bits after the first one (an error of 0.01%), which halves the files."""
    for name in table.columns[table.dtypes == np.float32]:
        if "_gap_" not in name:
            values = table[name].to_numpy(copy=True)
            bits = values.view(np.uint32)
            bits[np.isfinite(values)] = (bits[np.isfinite(values)] + (1 << 10)) & 0xFFFFF800
            table[name] = values
    return table


def replay(book: Path, midnight: int, market: str, deep: bool, program: str) -> Tuple[Dict[str, pd.DataFrame], dict]:
    """The tables of the Rust program, with the best quotes after every message, and its notes."""
    with tempfile.TemporaryDirectory(dir=book.parent) as folder, zipfile.ZipFile(book) as archive:
        kind = "inverse" if market == "inverse" else "linear"
        run = subprocess.Popen([str(_compiled(program)), kind, folder, str(midnight), *(["deep"] if deep else [])],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        with archive.open(archive.namelist()[0]) as lines:
            try:
                while block := lines.read(1 << 20):
                    run.stdin.write(block)
            except BrokenPipeError:  # the program stopped; its message follows
                pass
        said, problem = run.communicate()
        if run.returncode:
            raise ValueError(f"{book.name}: {problem.decode().strip()}")
        tables = {}
        for name, columns in (("quotes", QUOTES), ("tenths", STATE), ("seconds", SECOND), *([("deep", LEVEL)] if deep else [])):
            values = np.fromfile(Path(folder) / name).reshape(len(columns), -1)
            tables[name] = pd.DataFrame({column: _typed(column, row) for column, row in zip(columns, values)})
    return tables, json.loads(said)


def _typed(name: str, values: np.ndarray) -> np.ndarray:
    """Prices and times in full, milliseconds as small whole numbers (-1 = missing), the rest with 32 bits."""
    if name in ("time", "bid", "ask"):
        return values
    if name in ("last", "sent_after"):
        return np.nan_to_num(values, nan=-1.0).clip(-32768, 32767).astype(np.int16)
    return values.astype(np.float32)


def _compiled(program: str) -> Path:
    """The Rust program in data/bin/, under a name that changes with its text."""
    binary = sources.CACHE.parent / "bin" / f"books-{program[:12]}.exe"  # Windows wants the ending, others do not mind
    if not binary.exists():
        binary.parent.mkdir(parents=True, exist_ok=True)
        partial = binary.with_name(f"{os.getpid()}-{binary.name}")
        subprocess.run(["rustc", "--edition", "2021", "-O", "-o", str(partial), str(PROGRAM)], check=True)
        os.replace(partial, binary)
    return binary


def _trades(file: Path, midnight: int) -> tuple:
    """
    Time in ms after midnight, price, size, side (+1 when a buyer crossed the spread) and the size that met a hidden
    "retail price improvement" order, in the order of the exchange.
    """
    with gzip.open(file) as text:
        spot = b"volume" in text.readline()
    names = ("volume", "rpi") if spot else ("size", "RPI")
    kinds = {"timestamp": pa.float64(), "price": pa.float64(), names[0]: pa.float64(), "side": pa.string(), names[1]: pa.float64()}
    options = pyarrow.csv.ConvertOptions(include_columns=list(kinds), column_types=kinds, include_missing_columns=True)
    with gzip.open(file) as text:
        table = pyarrow.csv.read_csv(text, convert_options=options)
    time, price, size, side, hidden = (table[name].to_numpy(zero_copy_only=False) for name in
                                       ("timestamp", "price", names[0], "side", names[1]))
    time = (time if spot else np.round(time * 1e4) / 10.0) - midnight  # futures in seconds with four decimals
    word = np.char.lower(side.astype(str))
    if not np.isin(word, ("buy", "sell")).all():
        raise ValueError(f"{file.name}: a trade that is neither bought nor sold")
    side = np.where(word == "buy", 1, -1)
    columns = [time, price, size, side, size * (np.nan_to_num(hidden.astype(float)) > 0)]
    if len(time) and time[0] > time[-1]:  # files of the first years run backwards
        columns = [column[::-1] for column in columns]
    order = np.argsort(columns[0], kind="stable")
    return tuple(column[order] for column in columns)


def market_orders(time: np.ndarray, price: np.ndarray, size: np.ndarray, side: np.ndarray, hidden: np.ndarray,
                  quotes: pd.DataFrame, in_dollars: bool = False) -> pd.DataFrame:
    """
    Trades of the same instant and side belong to one market order. ``first`` and ``last`` are the prices of its first
    and last fill, ``worst`` the highest price paid or the lowest one got, ``bid`` to ``ask_size`` the last quotes sent
    before it (up to a batch old).
    """
    starts = np.flatnonzero(np.r_[True, (np.diff(time) != 0) | (np.diff(side) != 0)]) if len(time) else np.array([], int)
    ends = np.r_[starts[1:], len(time)] - 1 if len(starts) else starts
    total = lambda x: np.add.reduceat(x, starts) if len(starts) else np.array([])  # noqa: E731

    def average(part: np.ndarray) -> np.ndarray:
        with np.errstate(invalid="ignore"):
            return total(part) / total(part / price) if in_dollars else total(part * price) / total(part)

    worst = side[starts] * np.maximum.reduceat(side * price, starts) if len(starts) else np.array([])
    out = pd.DataFrame({"time": time[starts], "side": side[starts].astype(np.int8), "size": total(size).astype(np.float32),
                        "price": average(size), "first": price[starts], "last": price[ends], "worst": worst,
                        "fills": (ends - starts + 1).astype(np.int32), "hidden": total(hidden).astype(np.float32),
                        "hidden_price": average(hidden)})
    before = np.searchsorted(quotes["time"].to_numpy(), out["time"].to_numpy(), side="left") - 1
    for name in QUOTES[1:]:
        values = quotes[name].to_numpy()
        out[name] = np.where(before >= 0, values[np.maximum(before, 0)], np.nan).astype(values.dtype)
    return out


def step_of(time: np.ndarray, last: np.ndarray) -> np.ndarray:
    """The step of 0.1 s in which each instant (ms) is known together with the book: after the last message, the next one."""
    row = np.clip(np.ceil(time / 100.0).astype(int) - 1, 0, len(last) - 1)
    phase = pd.Series(np.where(last >= 0, last, np.nan)).ffill().fillna(100.0).to_numpy()
    return np.minimum(row + (time > 100.0 * row + phase[row]), len(last) - 1)


def on_grid(orders: pd.DataFrame, last: np.ndarray) -> pd.DataFrame:
    """What traded in each step: number and size of the orders of each side, highest price paid, lowest price got."""
    rows, row, out = len(last), step_of(orders["time"].to_numpy(), last), {}
    for name, sign in (("buy", 1), ("sell", -1)):
        own = np.flatnonzero(orders["side"].to_numpy() == sign)
        out[name] = np.bincount(row[own], orders["size"].to_numpy(float)[own], minlength=rows).astype(np.float32)
        out[f"{name}_orders"] = np.bincount(row[own], minlength=rows).astype(np.int32)
        extreme = np.full(rows, np.nan)
        if len(own):
            starts = np.flatnonzero(np.r_[True, np.diff(row[own]) > 0])
            extreme[row[own][starts]] = sign * np.maximum.reduceat(sign * orders["worst"].to_numpy()[own], starts)
        out["buy_high" if sign > 0 else "sell_low"] = extreme
    return pd.DataFrame(out)
