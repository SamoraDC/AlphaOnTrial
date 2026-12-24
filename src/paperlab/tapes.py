"""
Market orders on Binance on the days of the shared order books, to see whether one exchange moves before the other.

``read`` gives one row per market order: ``time`` in ms after midnight UTC (the matching engine), ``side`` (1 when a buyer
crossed the spread), ``size`` in coins, ``last`` and ``worst`` price of its fills. ``arena.tape`` puts them on the grid of a Bybit
contract, each order in the row whose book was sent after it. How far the clocks of the two exchanges are apart is not
known, so a study that uses both shows its result for shifts of some tenths of a second.

Like ``books`` this file holds nothing but the reduction: a change of it makes every day be downloaded again.
"""

import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv

from paperlab import sources

ARCHIVE = "https://data.binance.vision/data/{market}/daily/aggTrades/{symbol}/{symbol}-aggTrades-{date}.zip"
COLUMNS = ["id", "price", "size", "first", "last", "time", "buyer_is_maker", "best_match"]


def read(symbol: str, date: str, market: str = "futures/um") -> pd.DataFrame:
    """``market`` is 'futures/um' or 'spot'."""
    symbol, date, market = str(symbol), str(date), str(market)
    sources.check_day(date)

    def make() -> pd.DataFrame:
        return reduce(sources.fetch(ARCHIVE.format(market=market, symbol=symbol, date=date), timeout=600), date)

    return sources.cached(f"tape-{market.replace('/', '-')}-{symbol}-{date}", make, keep_raw=False)


def reduce(file: Path, date: str) -> pd.DataFrame:
    """Prints of the same instant and side belong to one market order."""
    time, price, size, side = _trades(file, int(pd.Timestamp(date).timestamp()) * 1000)
    starts = np.flatnonzero(np.r_[True, (np.diff(time) != 0) | (np.diff(side) != 0)])
    ends = np.r_[starts[1:], len(time)] - 1
    sizes = np.add.reduceat(size, starts).astype(np.float32)
    bits = sizes.view(np.uint32)
    bits[:] = (bits + (1 << 10)) & 0xFFFFF800  # four digits are enough for sizes
    return pd.DataFrame({"time": time[starts], "side": side[starts].astype(np.int8), "size": sizes, "last": price[ends],
                         "worst": side[starts] * np.maximum.reduceat(side * price, starts)})


def _trades(file: Path, midnight: int) -> tuple:
    """Time in ms after midnight, price, size and side of the taker, in the order of the exchange."""
    with zipfile.ZipFile(file) as archive:
        text = archive.read(archive.namelist()[0])
    header = int(not text[:1].isdigit())
    names = COLUMNS[: text[: text.index(b"\n")].count(b",") + 1]
    kinds = {"price": pa.float64(), "size": pa.float64(), "time": pa.int64(), "buyer_is_maker": pa.string()}
    table = pyarrow.csv.read_csv(io.BytesIO(text), pyarrow.csv.ReadOptions(column_names=names, skip_rows=header),
                                 convert_options=pyarrow.csv.ConvertOptions(include_columns=list(kinds), column_types=kinds))
    time = table["time"].to_numpy()
    time = (time / 1000.0 if time[0] > 10**14 else time.astype(float)) - midnight  # spot in microseconds since 2025
    maker = np.char.lower(table["buyer_is_maker"].to_numpy(zero_copy_only=False).astype(str))
    if not np.isin(maker, ("true", "false")).all():
        raise ValueError(f"{file.name}: a trade without a side")
    if (np.diff(time) < 0).any():
        raise ValueError(f"{file.name}: trades out of order")
    return time, table["price"].to_numpy(), table["size"].to_numpy(), np.where(maker == "true", -1, 1)
