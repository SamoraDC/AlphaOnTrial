"""
The quotes of the paper replayed in a market, simulated or real, and the reduction of a month of prices to daily numbers.

Prices are counted from the start of a session in units of 1/k, the average distance by which a market order goes beyond
the last price. In these units two numbers describe the quotes: ``lean`` = gamma sigma^2 T k, how far one share held at the
start moves both of them, and ``base`` = (k / gamma) ln(1 + gamma / k), half of the spread at the end of a session.

``sources.cached`` makes the daily tables again when this file changes.
"""

import zipfile
from pathlib import Path
from typing import Callable, Dict, NamedTuple, Union

import numpy as np
import pandas as pd

from paperlab.library import BINANCE
from paperlab.sources import fetch

DAY = 86400  # seconds
MAIN = "0.1"  # the risk aversion of Table 1
AFTER = (0, 5, 60)  # seconds after a trade at which its profit is measured
Number = Union[float, np.ndarray]


class Market(NamedTuple):
    """Rows are steps, columns are sessions."""

    seen: np.ndarray  # the price on which the quotes are based
    top: np.ndarray  # a sell order below this price is filled during the step
    bottom: np.ndarray  # a buy order above this price is filled
    sell_now: np.ndarray  # what a sell order gets that is already below the market when it arrives
    buy_now: np.ndarray
    end: np.ndarray  # the last price of the session


class Outcome(NamedTuple):
    """One number per session."""

    profit: np.ndarray  # cash plus the shares left at the last price
    held: np.ndarray  # shares left at the end
    trades: np.ndarray
    crossed: np.ndarray  # trades of orders that were already beyond the market when they arrived


def replay(market: Market, lean: float, base: Number, inventory: bool, late: int = 0, wider: Number = 0.0) -> Outcome:
    """
    Equations (29) and (30), one share per order. Without ``inventory`` the same average spread is centred on the price.

    ``late`` steps pass before a decision reaches the exchange; ``wider`` moves both quotes away from the centre.
    """
    steps, sessions = market.seen.shape
    cash, held, trades, crossed = (np.zeros(sessions) for _ in range(4))
    known = [held] * (late + 1)
    for i in range(steps):
        left = 1.0 - i / steps
        centre = market.seen[i] - (lean * left * known[0] if inventory else 0.0)
        half = base + wider + lean * (left / 2.0 if inventory else 0.25)
        ask, bid = centre + half, centre - half
        sold, bought = market.top[i] > ask, market.bottom[i] < bid
        cash = (cash + np.where(sold, np.maximum(ask, market.sell_now[i]), 0.0)
                - np.where(bought, np.minimum(bid, market.buy_now[i]), 0.0))
        held = held + bought - sold
        trades = trades + sold + bought
        crossed = crossed + (market.sell_now[i] > ask) + (market.buy_now[i] < bid)
        known = [*known[1:], held]
    return Outcome(cash + held * market.end, held, trades, crossed)


def base_of(lean: float, risk: Number) -> Number:
    """``risk`` is k^2 sigma^2 T, so that lean / risk = gamma / k."""
    return np.log1p(lean / risk) / (lean / risk)


def by_day(name: str, outcome: Outcome, half: Number, days: int) -> Dict[str, np.ndarray]:
    """The sessions of each day in a few numbers; profits in units of ``half``, half of the average spread."""
    profit, held, trades, crossed = (x.reshape(days, -1) for x in outcome._replace(profit=outcome.profit / half))
    return {f"{name} profit": profit.mean(axis=1), f"{name} profit_sd": profit.std(axis=1, ddof=1),
            f"{name} held": np.abs(held).mean(axis=1), f"{name} held_sd": held.std(axis=1, ddof=1),
            f"{name} trades": trades.mean(axis=1), f"{name} crossed": crossed.mean(axis=1)}


# ----------------------------------------------------------- the real market


def candles(file: Path, start: pd.Timestamp, days: int) -> pd.DataFrame:
    """Open, high, low, close of every second from ``start``; a second without trades repeats the last price."""
    with zipfile.ZipFile(file) as archive:
        name = archive.namelist()[0]
        with archive.open(name) as lines:
            header = not lines.read(1).isdigit()
        with archive.open(name) as lines:
            raw = pd.read_csv(lines, header=None, skiprows=int(header), usecols=[0, 1, 2, 3, 4, 8])  # 8: trades
    raw = raw.to_numpy(dtype=float)
    unit = 1e6 if raw[0, 0] > 1e14 else 1e3  # microseconds since 2025
    second = (raw[:, 0] // unit - (start - pd.Timestamp("1970-01-01")).total_seconds()).astype(np.int64)
    inside = (second >= 0) & (second < days * DAY)
    table = np.full((days * DAY, 5), np.nan)
    table[second[inside]] = raw[inside, 1:]
    bars = pd.DataFrame(table, columns=["open", "high", "low", "close", "trades"])
    traded = bars["trades"] > 0
    bars["close"] = bars["close"].where(traded).ffill().bfill()
    for name in ("open", "high", "low"):
        bars[name] = bars[name].where(traded, bars["close"])
    return bars


def later(x: np.ndarray, seconds: int) -> np.ndarray:
    """The value ``seconds`` later, or earlier when negative; the ends repeat."""
    return x[np.clip(np.arange(len(x)) + seconds, 0, len(x) - 1)]


@np.errstate(divide="ignore", invalid="ignore")  # nothing can be measured after a day without trades: missing values
def market_days(bars: pd.DataFrame, start: pd.Timestamp, leans: Dict[str, float], steps: int,
                fee_levels: Dict[str, float]) -> pd.DataFrame:
    """
    Both strategies in every session, one row per day from the second day on. A day without a single trade is a gap.

    What the quotes need to know about the market comes from the day before: how often and how far orders go beyond
    the last price, and how much the price moves in a session. Runs are named by the risk aversion of the paper;
    "late" repeats Table 1 with quotes that arrive a second late, "fee-..." with quotes moved out by a fee.
    """
    days, sessions = len(bars) // DAY, DAY // steps
    opened, high, low, close = (bars[c].to_numpy() for c in ("open", "high", "low", "close"))
    before = later(close, -1)  # the last price when a second begins
    top, bottom = np.maximum(high, before), np.minimum(low, before)
    move = close.reshape(-1, steps)[:, -1] / before.reshape(-1, steps)[:, 0] - 1.0
    first = before.reshape(-1, steps)[sessions:, 0]
    out = {"change": close.reshape(days, DAY)[1:, -1] / before.reshape(days, DAY)[1:, 0] - 1.0,
           "active": (bars["trades"] > 0).to_numpy().reshape(days, DAY).mean(axis=1)[:-1]}

    for late in (0, 1):
        seen = later(close, -1 - late)
        beyond = np.stack([top / seen - 1.0, 1.0 - bottom / seen]).reshape(2, days, DAY)
        reached = beyond > 0.0
        count = reached.sum(axis=(0, 2))
        reach = np.where(count > 0, np.where(reached, beyond, 0.0).sum(axis=(0, 2)) / np.maximum(count, 1), np.nan)
        risk = np.repeat(((move.reshape(days, sessions) ** 2).mean(axis=1) / reach**2)[:-1], sessions)
        unit = np.repeat(reach[:-1], sessions)

        def scaled(x: np.ndarray) -> np.ndarray:
            return ((x.reshape(-1, steps)[sessions:] / first[:, None] - 1.0) / unit[:, None]).T

        market = Market(scaled(seen), scaled(top), scaled(bottom), scaled(np.minimum(before, opened)),
                        scaled(np.maximum(before, opened)), scaled(close)[-1])
        plan = {"late": (leans[MAIN], 0.0)} if late else {
            **{gamma: (lean, 0.0) for gamma, lean in leans.items()},
            **{f"fee-{name}": (leans[MAIN], fee / unit) for name, fee in fee_levels.items()}}
        for name, (lean, wider) in plan.items():
            base = base_of(lean, risk)
            half = base + wider + lean / 4.0
            out[f"{name} half_bp"] = (half * unit * 1e4)[::sessions]
            for kind in ("inventory", "symmetric"):
                outcome = replay(market, lean, base, kind == "inventory", late, wider)
                out |= by_day(f"{name} {kind}", outcome, half, days - 1)
            if name == MAIN:
                out |= {"arrival": reached.mean(axis=(0, 2))[:-1], "move": np.sqrt(risk[::sessions] / steps)}
                out |= {f"after {s}": left_after(market, half, scaled(later(close, s)), days - 1) for s in AFTER}
    table = pd.DataFrame(out, index=pd.date_range(start, periods=days, name="day")[1:])
    return table[(bars["trades"] > 0).to_numpy().reshape(days, DAY)[1:].any(axis=1)]


def left_after(market: Market, half: Number, price: np.ndarray, days: int) -> np.ndarray:
    """What symmetric quotes have left of the half-spread when their trades are valued at ``price``, per day."""
    ask, bid = market.seen + half, market.seen - half
    sold, bought = market.top > ask, market.bottom < bid
    gain = sold * (np.maximum(ask, market.sell_now) - price) + bought * (price - np.minimum(bid, market.buy_now))
    total, trades = (gain / half).sum(axis=0), sold.sum(axis=0) + bought.sum(axis=0)
    return total.reshape(days, -1).sum(axis=1) / trades.reshape(days, -1).sum(axis=1)


def month_of(symbol: str, month: pd.Period, leans: Dict[str, float], steps: int,
             fee_levels: Dict[str, float]) -> Callable[[], pd.DataFrame]:
    """What reads one month of the archive and keeps only the daily numbers."""

    def make() -> pd.DataFrame:
        file = fetch(BINANCE.format(market="spot", symbol=symbol, interval="1s", month=month), timeout=600)
        bars = candles(file, month.start_time, month.days_in_month)
        return market_days(bars, month.start_time, leans, steps, fee_levels)

    return make
