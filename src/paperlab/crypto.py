"""
Readers of the public archives of Binance and Bybit. All times are UTC.

One day of a liquid contract is large, so every reader handles one day. Reduce it to what the
study needs, keep that with ``sources.cached(..., keep_raw=False)`` and go on to the next day.
Times are those of the matching engine; others see a state some milliseconds later.
"""

import io
import json
import zipfile
from typing import Dict, Iterator, List, NamedTuple, Tuple

import numpy as np
import pandas as pd

from paperlab.sources import check_day, fetch, limited

ARCHIVE = "https://data.binance.vision/data/{market}/{span}/{kind}/{symbol}/{symbol}-{kind}-{date}.zip"
BYBIT_BOOK = "https://quote-saver.bycsi.com/orderbook/{market}/{symbol}/{date}_{symbol}_ob{depth}.data.zip"
BYBIT_TRADES = "https://public.bybit.com/trading/{symbol}/{symbol}{date}.csv.gz"
BYBIT_DEPTH_CHANGE = "2025-08-21"  # linear and inverse books hold 500 levels before this day, 200 from it on

TRADES = ["id", "price", "quantity", "first", "last", "time", "buyer_is_maker", "best_match"]
QUOTES = ["update", "bid", "bid_size", "ask", "ask_size", "time", "event_time"]


def binance_trades(symbol: str, date: str, market: str = "futures/um") -> pd.DataFrame:
    """
    Aggregated trades of one day: price, quantity and ``sign`` (+1 when a buyer crossed the spread).

    ``market`` is 'spot', 'futures/um' or 'futures/cm'.
    """
    check_day(date)
    url = ARCHIVE.format(market=market, span="daily", kind="aggTrades", symbol=symbol, date=date)
    frame = _csv(_text(url), TRADES)
    maker = frame["buyer_is_maker"].astype(str).str.lower() == "true"
    out = pd.DataFrame({"price": frame["price"], "quantity": frame["quantity"], "sign": np.where(maker, -1, 1)})
    out.index = _times(frame["time"])
    return out


def binance_quotes(symbol: str, date: str) -> pd.DataFrame:
    """Best bid and ask of a USD-M future at every change, 2023-05-16 to 2024-03-30, in exchange order."""
    check_day(date)
    url = ARCHIVE.format(market="futures/um", span="daily", kind="bookTicker", symbol=symbol, date=date)
    frame = _csv(_text(url), QUOTES).sort_values("update", kind="stable")
    frame.index = _times(frame["time"])
    return frame[["bid", "bid_size", "ask", "ask_size"]]


@limited
def binance_funding(symbol: str, first: str, last: str) -> pd.Series:
    """Funding rate paid by longs to shorts, per period, for months 'YYYY-MM'."""
    parts = []
    for month in pd.period_range(first, last, freq="M"):
        url = ARCHIVE.format(market="futures/um", span="monthly", kind="fundingRate", symbol=symbol, date=month)
        parts.append(_csv(_text(url), ["time", "hours", "rate"]))
    frame = pd.concat(parts)
    return pd.Series(frame["rate"].to_numpy(), index=_times(frame["time"]).round("s"), name=symbol).sort_index()


class Book(NamedTuple):
    time: pd.Timestamp
    bids: List[Tuple[float, float]]  # price and size, best first
    asks: List[Tuple[float, float]]


def bybit_book(symbol: str, date: str, levels: int = 10, market: str = "linear") -> Iterator[Book]:
    """
    Every state of the order book of one day, about ten per second, best ``levels`` on each side.

    The file holds a full book now and then and changes in between; both are applied here.
    """
    check_day(date)
    depth = 200 if market == "spot" or date >= BYBIT_DEPTH_CHANGE else 500
    path = fetch(BYBIT_BOOK.format(market=market, symbol=symbol, date=date, depth=depth), timeout=600)
    with zipfile.ZipFile(path) as archive, archive.open(archive.namelist()[0]) as lines:
        yield from rebuild(lines, levels)


def rebuild(lines: Iterator[bytes], levels: int) -> Iterator[Book]:
    bids: Dict[float, float] = {}
    asks: Dict[float, float] = {}
    for line in lines:
        message = json.loads(line)
        data = message["data"]
        if message["type"] == "snapshot":
            bids.clear()
            asks.clear()
        for side, changes in ((bids, data["b"]), (asks, data["a"])):
            for price, size in changes:
                if float(size) == 0.0:
                    side.pop(float(price), None)
                else:
                    side[float(price)] = float(size)
        best_bids = sorted(bids, reverse=True)[:levels]
        best_asks = sorted(asks)[:levels]
        yield Book(pd.Timestamp(message.get("cts", message["ts"]), unit="ms"),
                   [(p, bids[p]) for p in best_bids], [(p, asks[p]) for p in best_asks])


def bybit_trades(symbol: str, date: str) -> pd.DataFrame:
    """Trades of one day in time order: price, size and ``sign`` of the taker."""
    check_day(date)
    frame = pd.read_csv(fetch(BYBIT_TRADES.format(symbol=symbol, date=date)), compression="gzip")
    if frame["timestamp"].iloc[0] > frame["timestamp"].iloc[-1]:
        frame = frame[::-1]  # files of the first years run backwards, also inside the same second
    out = pd.DataFrame({"price": frame["price"], "size": frame["size"], "sign": np.where(frame["side"] == "Buy", 1, -1)})
    out.index = pd.to_datetime(frame["timestamp"].astype(float), unit="s")
    return out.sort_index(kind="stable")


def _text(url: str) -> str:
    with zipfile.ZipFile(fetch(url, timeout=600)) as archive:
        return archive.read(archive.namelist()[0]).decode()


def _csv(text: str, names: List[str]) -> pd.DataFrame:
    """Older files have no header line."""
    header = not text[:1].isdigit()
    frame = pd.read_csv(io.StringIO(text), header=None, skiprows=int(header))
    frame.columns = names[: frame.shape[1]]
    return frame


def _times(stamps: pd.Series) -> pd.DatetimeIndex:
    """Spot files switched from milliseconds to microseconds on 2025-01-01."""
    unit = "us" if int(stamps.iloc[0]) > 10**14 else "ms"
    return pd.DatetimeIndex(pd.to_datetime(stamps.to_numpy(), unit=unit))
