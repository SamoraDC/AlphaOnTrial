"""
Five-minute candles of every USD-M future of Binance that is quoted in USDT, delisted ones included, since 2020.

``read`` gives one contract: open, high, low, close, ``volume`` in coins, ``value`` in dollars and ``bought``, the part of the
value that buyers took from the book. The index is the START of the candle (UTC): its close is known five minutes later.
``CONTRACTS`` lists all contracts with their first and last month, taken from the archive in December 2026, so that a
study can choose among those that existed at the time and not among the survivors.

After a contract is delisted the archive goes on for months or years with a frozen price and no volume. Those rows are
dropped at the end of the series; inside it a candle without trades stays, with value 0.

Like ``books`` this file holds nothing but the reduction: a change of it makes everything be downloaded again.
"""

import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List, Optional

import numpy as np
import pandas as pd
import requests

from paperlab import sources

URL = "https://data.binance.vision/data/{market}/monthly/klines/{symbol}/5m/{symbol}-5m-{month}.zip"
CONTRACTS = Path(__file__).resolve().parents[2] / "catalogue" / "futures.csv"
NAMES = ["time", "open", "high", "low", "close", "volume", "close_time", "value", "trades", "bought_volume", "bought", "ignore"]
KEPT = ["open", "high", "low", "close", "volume", "value", "bought"]


def contracts() -> pd.DataFrame:
    """symbol, first and last month of the archive."""
    return pd.read_csv(CONTRACTS, dtype=str)


def read(symbol: str, first: str = "", last: str = "", market: str = "futures/um") -> pd.DataFrame:
    """All candles of a contract; for ``market='spot'`` give the months 'YYYY-MM' to read."""
    symbol, first, last, market = str(symbol), str(first), str(last), str(market)
    if not first:
        row = contracts().set_index("symbol").loc[symbol]
        first, last = row["first"], row["last"]

    def make() -> pd.DataFrame:
        urls = [URL.format(market=market, symbol=symbol, month=month) for month in pd.period_range(first, last, freq="M")]
        with ThreadPoolExecutor(6) as pool:
            return reduce([file for file in pool.map(_fetch, urls) if file])

    return sources.cached(f"candles-{market.replace('/', '-')}-{symbol}-{first}-{last}", make, keep_raw=False)


def _fetch(url: str) -> Optional[Path]:
    """None for a month that the archive does not have: a few contracts were stopped and listed again."""
    try:
        return sources.fetch(url)
    except requests.HTTPError as error:
        if error.response is not None and error.response.status_code == 404:
            return None
        raise


def reduce(files: List[Path]) -> pd.DataFrame:
    frame = pd.concat([_month(file) for file in files])
    time = frame.pop("time").to_numpy()
    frame.index = pd.DatetimeIndex(np.where(time > 10**14, time // 1000, time).astype("datetime64[ms]"), name="time")
    frame = frame[~frame.index.duplicated()].sort_index()
    traded = np.flatnonzero(frame["value"].to_numpy() > 0)
    frame = frame.iloc[: traded[-1] + 1] if len(traded) else frame.iloc[:0]
    for name in ("volume", "value", "bought"):  # four digits are enough for sizes
        values = frame[name].to_numpy(np.float32, copy=True)
        values.view(np.uint32)[:] = (values.view(np.uint32) + (1 << 10)) & 0xFFFFF800
        frame[name] = values
    return frame


def _month(file: Path) -> pd.DataFrame:
    with zipfile.ZipFile(file) as archive:
        text = archive.read(archive.namelist()[0])
    header = int(not text[:1].isdigit())
    return pd.read_csv(io.BytesIO(text), header=None, skiprows=header, names=NAMES, usecols=["time", *KEPT],
                       dtype={"time": np.int64, **{name: np.float64 for name in KEPT}})
