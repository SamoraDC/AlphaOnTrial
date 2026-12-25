"""
One yardstick for strategies that hold many contracts at a time, from an hour to months: momentum, reversal, statistical
arbitrage. ``board`` puts the candles of all USDT futures of Binance on a common grid, delisted contracts included.

The label of a row is the END of its step: everything in row t is known at t. Nobody can trade at the very price that made
the signal, so ``trade`` enters ``delay`` minutes after t, at the close of a later five-minute candle, and holds until the
same delay after the next row. Positions are shares of the capital; long and short sides are kept apart.

A contract is on the board from its first trade to its last. Choose it with ``universe``, which looks only at the past, and
never from a list of contracts that still exist.
"""

import hashlib
from functools import lru_cache
from typing import Dict, Iterable, List, NamedTuple, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from paperlab import candles, crew, funding, sources, stats

FIVE = pd.Timedelta(minutes=5)
FIELDS = ("open", "high", "low", "close", "volume", "value", "bought")


class Board(NamedTuple):
    """Rows are steps, columns are contracts; NaN where a contract does not exist yet, not any more, or did not trade."""

    open: Optional[pd.DataFrame]  # a field that was not asked for is None
    high: Optional[pd.DataFrame]
    low: Optional[pd.DataFrame]
    close: Optional[pd.DataFrame]
    volume: Optional[pd.DataFrame]  # coins
    value: Optional[pd.DataFrame]  # dollars
    bought: Optional[pd.DataFrame]  # dollars that buyers took from the book
    paid: pd.DataFrame  # funding that a long position paid during the step, as a share of its value
    tick: pd.DataFrame  # smallest price step seen in the month before, as a share of the price
    later: Dict[int, pd.DataFrame]  # price ``delay`` minutes after the end of the step


def board(study, every: str = "1D", fields: Sequence[str] = FIELDS, delays: Sequence[int] = (5, 60)) -> Board:
    """
    All contracts in steps of ``every`` ('1h', '4h', '1D', '7D'). One table per field is kept in data/reduced.

    Ask for few fields when the steps are short: a field in steps of an hour has 60 million numbers.
    """
    names = [*fields, "paid", "tick", *(f"later_{d}" for d in delays)]
    listing = hashlib.sha256(candles.CONTRACTS.read_bytes()).hexdigest()
    found: Dict[str, pd.DataFrame] = {}
    for name in names:
        def make(name=name, names=tuple(names), listing=listing) -> pd.DataFrame:
            return _together(every, names)[name]

        found[name] = study.visible(sources.cached(f"board-{every}-{name}", make))
    _together.cache_clear()
    return Board(**{name: found.get(name) for name in (*FIELDS, "paid", "tick")}, later={d: found[f"later_{d}"] for d in delays})


@lru_cache(maxsize=1)
def _together(every: str, names: Tuple[str, ...]) -> Dict[str, pd.DataFrame]:
    """The tables of all fields, from one pass over the contracts."""
    delays, symbols = [int(name[6:]) for name in names if name.startswith("later_")], list(candles.contracts()["symbol"])
    size = np.float32 if pd.Timedelta(every) < pd.Timedelta("1D") else np.float64

    def part(symbol: str) -> Optional[pd.DataFrame]:
        own = one(symbol, every, delays)
        return own[list(names)].astype(size) if len(own) else None

    parts = {symbol: own for symbol, own in zip(symbols, crew.each(part, symbols, 3)) if own is not None}
    return {name: pd.DataFrame({symbol: own[name] for symbol, own in parts.items()}).sort_index() for name in names}


def one(symbol: str, every: str, delays: Sequence[int]) -> pd.DataFrame:
    """The steps of one contract; a step without a trade is missing."""
    return steps(candles.read(symbol), funding.read(symbol), every, delays)


def steps(frame: pd.DataFrame, rate: pd.Series, every: str, delays: Sequence[int]) -> pd.DataFrame:
    if not len(frame):
        return pd.DataFrame()
    frame = frame.set_axis(frame.index + FIVE)  # known at the end of the candle
    groups = frame.resample(every, closed="right", label="right", origin="epoch")
    out = groups.agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum", "value": "sum", "bought": "sum"})
    out = out[out.index <= frame.index[-1].ceil(every)]
    out["paid"] = funding.by_step(rate, out.index).to_numpy()
    out["tick"] = _tick(frame["close"]).reindex(out.index, method="ffill") / out["close"]
    for d in delays:
        at = out.index + pd.Timedelta(minutes=d)
        out[f"later_{d}"] = frame["close"].reindex(at, method="ffill", tolerance=pd.Timedelta(hours=1)).to_numpy()
    return out[out["value"] > 0].astype(np.float64)


def _tick(close: pd.Series) -> pd.Series:
    """The greatest common step of the prices of each month, known at its end."""
    def step(prices: pd.Series) -> float:
        whole = np.unique(np.round(prices.to_numpy() * 1e8).astype(np.int64))
        return float(np.gcd.reduce(np.diff(whole)) / 1e8) if len(whole) > 1 else np.nan

    return close.resample("MS", closed="right", label="right").apply(step).ffill()


# ----------------------------------------------------------------- who takes part


def universe(b: Board, top: int, days: int = 30, age: int = 30) -> pd.DataFrame:
    """
    True for the ``top`` contracts by traded value of the last ``days``, known at each row.

    A contract must have traded for ``age`` days and in the last step. Contracts of one coin in two sizes count twice.
    """
    step = b.value.index[1] - b.value.index[0]
    n, old = max(1, round(pd.Timedelta(days=days) / step)), max(1, round(pd.Timedelta(days=age) / step))
    average = b.value.fillna(0.0).rolling(n, min_periods=n).mean()
    seen = b.value.notna().cumsum()
    able = b.value.notna() & (seen >= old)
    return average.where(able).rank(axis=1, ascending=False, method="first") <= top


def spread_weights(signal: pd.DataFrame, member: pd.DataFrame, share: float = 0.2) -> pd.DataFrame:
    """
    Long the highest and short the lowest ``share`` of the members by signal, equal weights, each side half of the capital.

    Rows with fewer than ten members that have a signal stay empty.
    """
    ranked = signal.where(member)
    count = ranked.notna().sum(axis=1)
    number = np.maximum(1, np.floor(count * share)).where(count >= 10)
    high = ranked.rank(axis=1, ascending=False, method="first").le(number, axis=0)
    low = ranked.rank(axis=1, ascending=True, method="first").le(number, axis=0)
    return (high.astype(float) - low.astype(float)).div(2.0 * number, axis=0).fillna(0.0)


def neutral_weights(signal: pd.DataFrame, member: pd.DataFrame) -> pd.DataFrame:
    """Weights in proportion to the distance of the signal from its average over the members, absolute sum one."""
    ranked = signal.where(member)
    ranked = ranked.sub(ranked.mean(axis=1), axis=0)
    return ranked.div(ranked.abs().sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)


# --------------------------------------------------------------------- what it earns


def cost(b: Board, fee: float, extra: float = 1.0) -> pd.DataFrame:
    """
    Basis points for buying or selling one unit: the fee, one price step and ``extra``.

    The books of these contracts are mostly one step wide, so that crossing costs half a step; a whole one plus one basis
    point is on the safe side for orders of some thousand dollars. It says nothing about large ones.
    """
    return fee + extra + b.tick * 1e4


def trade(weights: pd.DataFrame, b: Board, costs: pd.DataFrame, delay: int = 5) -> pd.DataFrame:
    """
    Result of holding ``weights`` (decided at each row) from ``delay`` minutes after the row to as long after the next.

    One row per step, labelled with the row of the decision: ``long`` and ``short`` at prices without costs, ``funding``
    received, ``cost`` of all trades, ``net`` and ``turnover``, as shares of the capital. Prices move the shares away from what was
    wanted; the trades that bring them back count like all others. A contract that stops trading leaves at its last price. The last
    row has no result yet and is left out.
    """
    price = b.later[delay].reindex_like(weights).ffill()
    returns = (price.shift(-1) / price - 1.0).fillna(0.0)
    held = weights.where(price.notna(), 0.0).fillna(0.0)
    paid = b.paid.reindex_like(weights).shift(-1).fillna(0.0)
    out = pd.DataFrame({"long": (held.clip(lower=0.0) * returns).sum(axis=1), "short": (held.clip(upper=0.0) * returns).sum(axis=1),
                        "funding": -(held * paid).sum(axis=1)})
    capital = (1.0 + out.sum(axis=1)).clip(lower=0.1)  # at the end of the step, for each dollar at its start
    change = held - (held * (1.0 + returns)).div(capital, axis=0).shift(1).fillna(0.0)
    out["cost"] = (change.abs() * costs.reindex_like(weights).ffill()).sum(axis=1) / 1e4
    out["turnover"] = change.abs().sum(axis=1)
    out["net"] = out["long"] + out["short"] + out["funding"] - out["cost"]
    return out.iloc[:-1]


def reach(signal: pd.DataFrame, b: Board, member: pd.DataFrame, ahead: Iterable[int] = (1, 2, 5, 10, 20), delay: int = 5) -> pd.DataFrame:
    """Rank correlation of the signal with the return over the next steps, each row one value; its average is the reach."""
    price, ranked = b.later[delay].ffill(), signal.where(member).rank(axis=1)
    out = {}
    for n in ahead:
        later = (price.shift(-n) / price - 1.0).where(member & signal.notna())
        out[n] = ranked.where(later.notna()).corrwith(later.rank(axis=1), axis=1)
    return pd.DataFrame(out)


def yearly(result: pd.DataFrame, column: str = "net", scale: float = 100.0) -> pd.DataFrame:
    """Average per step, t-statistic and yearly Sharpe ratio, year by year."""
    per_year = pd.Timedelta(days=365.25) / (result.index[1] - result.index[0])
    rows: List[dict] = []
    for name, own in result[column].groupby(result.index.year):
        test: Optional[stats.Test] = stats.mean_test(own.to_numpy()) if len(own) >= 12 else None
        rows.append({"Year": name, "Per year %": own.mean() * per_year * scale, "t": test.t if test else np.nan,
                     "Sharpe ratio": own.mean() / own.std() * np.sqrt(per_year) if own.std() > 0 else np.nan})
    return pd.DataFrame(rows)
