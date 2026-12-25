"""
Funding of the perpetual futures of Binance: what the owner of a long position pays to the short side every few hours.

``read`` gives the rate of every payment of one contract, as a share of the position (0.0001 is one basis point); a negative
rate is paid by the short side. The index is the moment of the payment (UTC). ``by_step`` adds the payments up inside the
steps of a strategy. Leaving funding out makes a short position in a popular coin look worse than it was, and a long one better.

Like ``candles`` this file holds nothing but the reduction.
"""

import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd

from paperlab import candles, sources

URL = "https://data.binance.vision/data/futures/um/monthly/fundingRate/{symbol}/{symbol}-fundingRate-{month}.zip"


def read(symbol: str) -> pd.Series:
    symbol = str(symbol)
    row = candles.contracts().set_index("symbol").loc[symbol]
    first, last = row["first"], row["last"]

    def make() -> pd.DataFrame:
        urls = [URL.format(symbol=symbol, month=month) for month in pd.period_range(first, last, freq="M")]
        with ThreadPoolExecutor(6) as pool:
            return reduce([file for file in pool.map(candles._fetch, urls) if file])

    return sources.cached(f"funding-{symbol}-{first}-{last}", make, keep_raw=False)["rate"]


def reduce(files: List[Path]) -> pd.DataFrame:
    parts = [_month(file) for file in files]
    frame = pd.concat(parts) if parts else pd.DataFrame({"time": np.array([], dtype=np.int64), "rate": np.array([], dtype=float)})
    index = pd.DatetimeIndex(frame["time"].to_numpy().astype("datetime64[ms]"), name="time").round("s")
    out = pd.DataFrame({"rate": frame["rate"].to_numpy(float)}, index=index)
    return out[~out.index.duplicated()].sort_index()


def _month(file: Path) -> pd.DataFrame:
    with zipfile.ZipFile(file) as archive:
        text = archive.read(archive.namelist()[0])
    header = int(not text[:1].isdigit())
    return pd.read_csv(io.BytesIO(text), header=None, skiprows=header, names=["time", "hours", "rate"], usecols=["time", "rate"])


def by_step(rate: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    """Payments in (index[k-1], index[k]] added to step k: what a position held over that step pays when it is long."""
    after = np.searchsorted(index, rate.index, side="left")
    inside = (after > 0) & (after < len(index))
    return pd.Series(np.bincount(after[inside], rate.to_numpy()[inside], minlength=len(index)), index=index)
