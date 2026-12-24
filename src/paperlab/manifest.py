"""
The hashes of the shared tables, so that a copy made elsewhere can be compared with the one used here.

catalogue/order_books.csv has one line per contract and day: the hashes of the two files that the exchange published,
and one for the values of each table. catalogue/shared_tables.csv has one line for everything else that several studies
share: the trades of Binance on the same days, and the candles and the funding of all its futures. The hash of a table is
taken from its values and not from the file, because another version of the software may store the same values in another way.
"""

import hashlib
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterator, List, Tuple

import pandas as pd

from paperlab import arena, books, candles, funding, sources, tapes

FILE = Path(__file__).resolve().parents[2] / "catalogue" / "order_books.csv"
OTHERS = FILE.with_name("shared_tables.csv")
KEY = ["market", "symbol", "day"]
Day = Tuple[str, str, str]


def content(table: pd.DataFrame) -> str:
    digest = hashlib.sha256()
    for name in table:
        digest.update(f"{name}:{table[name].dtype}:{len(table)};".encode())
        digest.update(table[name].to_numpy().tobytes())
    return digest.hexdigest()[:16]


def shared_days() -> List[Day]:
    """Every contract and day of the shared calendar, development and test."""
    return [(kind, symbol, f"{day:%Y-%m-%d}") for kind, symbol in arena.SHARED for day in arena.CALENDAR
            if kind != "spot" or day >= arena.SPOT_FROM]


def describe(kind: str, symbol: str, day: str) -> Dict[str, str]:
    """The hashes of a day whose tables are here."""
    out: Dict[str, str] = {}
    for table in books.TABLES:
        if table == "deep" and (kind, symbol) not in books.DEEP:
            continue
        name, make = books._maker(table, symbol, day, kind)
        if not sources.kept(name, make):
            raise FileNotFoundError(f"the table {table} is not here")
        if not out:
            raw = {record["url"]: str(record["sha256"])[:16] for record in sources.origin(name, make)}
            out = {what: raw[url] for what, url in zip(("book", "trades"), books.addresses(symbol, day, kind))}
        out[table] = content(sources.cached(name, make))
    return out


def difference(kind: str, symbol: str, day: str, known: Dict[str, str]) -> str:
    """Empty when the tables here are the published ones, otherwise what differs."""
    here = describe(kind, symbol, day)
    wrong = [name for name, value in known.items() if here.get(name, "") != value]
    if not wrong:
        return ""
    cause = "the exchange now offers other files" if {"book", "trades"} & set(wrong) else "the same files gave other tables"
    return f"{kind} {symbol} {day}: {cause} ({', '.join(wrong)})"


# ------------------------------------------------------------------ everything else


@contextmanager
def offline() -> Iterator[None]:
    """Inside this block nothing is downloaded: a table that is not here raises FileNotFoundError."""
    def refuse(url: str, *_, **__) -> Path:
        raise FileNotFoundError(f"not here: {url}")

    kept, sources.fetch = sources.fetch, refuse
    try:
        yield
    finally:
        sources.fetch = kept


def others() -> List[Tuple[str, str]]:
    """Kind and name of the other shared tables."""
    days = [f"{day:%Y-%m-%d}" for day in arena.CALENDAR]
    traded = [*(("futures/um", symbol) for symbol in arena.LINEAR), ("spot", "BTCUSDT")]
    contracts = list(candles.contracts()["symbol"])
    return [*(("trades", f"{market} {symbol} {day}") for day in days for market, symbol in traded),
            *(("candles", symbol) for symbol in contracts), *(("funding", symbol) for symbol in contracts)]


def other(kind: str, name: str) -> str:
    """The hash of one of them; it is made first if it is not here."""
    if kind == "trades":
        market, symbol, day = name.split()
        return content(tapes.read(symbol, day, market))
    table = candles.read(name) if kind == "candles" else funding.read(name).to_frame()
    return content(table.assign(moment=table.index.astype("datetime64[s]").astype("int64")))


def published_others() -> Dict[Tuple[str, str], str]:
    return {(row["kind"], row["name"]): row["values"] for row in pd.read_csv(OTHERS, dtype=str).to_dict("records")}


def published() -> Dict[Day, Dict[str, str]]:
    frame = pd.read_csv(FILE, dtype=str, keep_default_na=False)
    return {tuple(row[key] for key in KEY): {name: value for name, value in row.items() if name not in KEY and value}
            for row in frame.to_dict("records")}


def write(processes: int = 2) -> int:
    """Describe everything that is here; the number of tables that are missing."""
    rows, missing = [], 0
    for kind, symbol, day in shared_days():
        try:
            rows.append({"market": kind, "symbol": symbol, "day": day, **describe(kind, symbol, day)})
        except FileNotFoundError:
            missing += 1
    pd.DataFrame(rows).fillna("").to_csv(FILE, index=False)
    names = others()
    with ProcessPoolExecutor(processes) as pool:
        found = list(pool.map(_here, names, chunksize=10))
    pd.DataFrame([(*name, value) for name, value in zip(names, found) if value], columns=["kind", "name", "values"]).to_csv(OTHERS, index=False)
    return missing + found.count("")


def _here(name: Tuple[str, str]) -> str:
    try:
        with offline():
            return other(*name)
    except FileNotFoundError:
        return ""

