"""
Every large move within an hour of one USDT future of Binance, and what came after it. One table per contract, made from
five-minute candles; nothing but this reduction is in this file.

The rule of the article (section 1.1): the price has moved within at most 60 minutes by more than a fixed percentage, and by more than some
times the usual 60-minute move at that time of the day, the average over the 60 days before. Minute 0 is the end of the first candle at which
both hold. Per day and direction only the first event of a contract counts. All of this is known at minute 0. A price counts only in a
candle with trades: after a pause of the exchange the old price is no price of the last hour.
"""

from typing import List

import numpy as np
import pandas as pd

from paperlab import candles, sources

CANDLE, HOUR, DAY = pd.Timedelta(minutes=5), 12, 288  # candles
PAST = 60  # days
AHEAD = (5, 10, 15, 30, 45, 60, 90, 120, 240)  # minutes
PERCENT, TIMES = (2.0, 4.0, 6.0), (6.0, 8.0, 10.0)  # the filters of Table 4


def of(symbol: str) -> pd.DataFrame:
    """One row per event, contract, direction and pair of filters; the index is minute 0."""
    symbol = str(symbol)

    def make() -> pd.DataFrame:
        return find(candles.read(symbol))

    return sources.cached(f"crash-events-{symbol}", make).assign(contract=symbol)


def before(x: np.ndarray) -> np.ndarray:
    """Average over the ``PAST`` days before, for each time of the day (days by candles); NaN when one is missing."""
    total = np.vstack([np.zeros((1, x.shape[1])), np.cumsum(np.nan_to_num(x), axis=0)])
    holes = np.vstack([np.zeros((1, x.shape[1])), np.cumsum(np.isnan(x), axis=0)])
    out = np.full(x.shape, np.nan)
    if len(x) > PAST:
        full = holes[PAST:-1] == holes[:-PAST - 1]
        out[PAST:] = np.where(full, (total[PAST:-1] - total[:-PAST - 1]) / PAST, np.nan)
    return out


def find(frame: pd.DataFrame) -> pd.DataFrame:
    if len(frame) < (PAST + 1) * DAY:
        return pd.DataFrame()
    grid = pd.date_range(frame.index[0].floor("D"), frame.index[-1].ceil("D"), freq=CANDLE, inclusive="left")
    frame = frame.reindex(grid)
    close = frame["close"].ffill().to_numpy(float)
    value, bought = (frame[name].fillna(0.0).to_numpy(float) for name in ("value", "bought"))
    volume = frame["volume"].fillna(0.0).to_numpy(float)
    whole_hour = np.abs(close / np.r_[np.full(HOUR, np.nan), close[:-HOUR]] - 1.0) * 100.0
    real = np.where(value > 0, close, np.nan)
    lagged = np.vstack([np.r_[np.full(k, np.nan), real[:-k]] for k in range(1, HOUR + 1)])  # 5 to 60 minutes ago
    usual = before(whole_hour.reshape(-1, DAY)).ravel()
    traded = before((value > 0).reshape(-1, DAY).mean(axis=1, keepdims=True).astype(float)).repeat(DAY)
    dollars = before(value.reshape(-1, DAY).sum(axis=1, keepdims=True)).repeat(DAY)
    small = np.abs(np.diff(close, prepend=np.nan))
    small = np.where(small > 1e-12, small, np.inf).reshape(-1, DAY).min(axis=1)
    step = pd.Series(small).rolling(PAST, min_periods=1).min().shift(1).to_numpy().repeat(DAY)
    with np.errstate(invalid="ignore", divide="ignore"):
        price = np.where(volume > 0, value / volume, np.nan)  # average price of everything traded in a candle
    price = pd.Series(price).bfill().ffill().to_numpy()  # without a trade the next one, after the end of a contract the last
    ended = len(close)
    found: List[pd.DataFrame] = []
    with np.errstate(invalid="ignore"):
        for side, extreme in ((-1, np.fmax.reduce(lagged)), (1, np.fmin.reduce(lagged))):
            size = side * (real / extreme - 1.0) * 100.0
            for percent in PERCENT:
                for times in TIMES:
                    hit = np.flatnonzero((size > percent) & (size > times * usual))
                    first = hit[np.r_[True, np.diff(hit // DAY) > 0]] if len(hit) else hit
                    found.append(pd.DataFrame({"at": first, "side": side, "percent": percent, "times": times, "size": size[first]}))
    out = pd.concat(found, ignore_index=True)
    at = out["at"].to_numpy(int)

    def then(minutes: int) -> np.ndarray:
        """Return from minute 0; the last price stays for a contract that ended in the meantime."""
        return (close[np.minimum(at + minutes // 5, ended - 1)] / close[at] - 1.0) * 100.0

    def around(first: int, last: int) -> np.ndarray:
        """Share of the traded value that buyers took from the book, between two moments in minutes."""
        a, b = np.maximum(at + 1 + first // 5, 0), np.minimum(at + 1 + last // 5, ended)
        sums = [np.r_[0.0, np.cumsum(x)] for x in (bought, value)]
        with np.errstate(invalid="ignore", divide="ignore"):
            return (sums[0][b] - sums[0][a]) / (sums[1][b] - sums[1][a]) * 100.0

    entry, leave = price[np.minimum(at + 1, ended - 1)], price[np.minimum(at + 1 + HOUR, ended - 1)]
    out = out.assign(**{f"after_{m}": then(m) for m in AHEAD}, late=(leave / entry - 1.0) * 100.0,
                     usual=usual[at], traded=traded[at], dollars=dollars[at], step=step[at] / close[at] * 1e4,
                     bought_before=around(-60, 0), bought_after=around(0, 60), bought_usual=around(-1500, -60))
    out.index = pd.DatetimeIndex(grid[at] + CANDLE, name="minute_0")  # the end of the candle
    return out.drop(columns="at").sort_index(kind="stable")
