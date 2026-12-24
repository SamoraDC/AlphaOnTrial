"""
The hashes of the shared order-book tables, so that a copy made elsewhere can be compared with the one used here.

catalogue/order_books.csv has one line per contract and day: the hashes of the two files that the exchange published,
and one for the values of each table. The hash of a table is taken from its values and not from the file, because
another version of the software may store the same values in another way.
"""

import hashlib
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

from paperlab import arena, books, sources

FILE = Path(__file__).resolve().parents[2] / "catalogue" / "order_books.csv"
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


def published() -> Dict[Day, Dict[str, str]]:
    frame = pd.read_csv(FILE, dtype=str, keep_default_na=False)
    return {tuple(row[key] for key in KEY): {name: value for name, value in row.items() if name not in KEY and value}
            for row in frame.to_dict("records")}


def write() -> int:
    """Describe all days that are here; the number of days that are missing."""
    rows, missing = [], 0
    for kind, symbol, day in shared_days():
        try:
            rows.append({"market": kind, "symbol": symbol, "day": day, **describe(kind, symbol, day)})
        except FileNotFoundError:
            missing += 1
    pd.DataFrame(rows).fillna("").to_csv(FILE, index=False)
    return missing

