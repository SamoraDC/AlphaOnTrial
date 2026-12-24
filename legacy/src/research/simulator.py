"""
Daily ETF simulator, written from the conventions of the protocol.

Orders are target values fixed at the decision close; until filled at an open
they drift with the ETF's returns.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Mapping, NamedTuple, Optional

import numpy as np
import pandas as pd

from src.research.papers import read_panel

SCENARIOS = ("gross", "net", "stressed", "expensive_borrow")


@dataclass
class Market:
    dates: pd.DatetimeIndex
    symbols: List[str]
    overnight: np.ndarray  # (sessions, symbols), NaN before listing
    intraday: np.ndarray
    volume: np.ndarray
    rf: np.ndarray  # T-bill return since the previous session

    @property
    def total(self) -> np.ndarray:
        return (1.0 + self.overnight) * (1.0 + self.intraday) - 1.0

    def column(self, symbol: str) -> int:
        return self.symbols.index(symbol)


def load_market(panels: Path, end: str) -> Market:
    """The ETF panels up to ``end``, which must be a session."""
    last = pd.Timestamp(end)
    frames = {k: read_panel(panels, f"etf_{k}").loc[:last] for k in ("overnight", "intraday", "volume")}
    if any(frame.empty or frame.index[-1] != last for frame in frames.values()):
        raise ValueError(f"etf_end {end} is not a session of the panels")
    dates, symbols = frames["overnight"].index, list(frames["overnight"].columns)
    for frame in frames.values():
        if not frame.index.equals(dates) or list(frame.columns) != symbols:
            raise ValueError("ETF panels are not aligned")
    bills = read_panel(panels, "bills_daily")["rf"].reindex(dates)
    bills.iloc[0] = 0.0
    if bills.isna().any():
        raise ValueError("Missing T-bill returns")
    return Market(dates, symbols, *(f.to_numpy(float) for f in frames.values()), bills.to_numpy(float))


class Costs(NamedTuple):
    trading: bool  # False in the gross scenario
    one_way: np.ndarray  # per symbol, fraction
    borrow: np.ndarray  # per symbol, fraction a year
    cash_spread: float
    margin_spread: float


def build_costs(protocol: Dict, symbols: List[str], scenario: str) -> Costs:
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario {scenario!r}")
    costs, universe = protocol["costs"], protocol["universe"]
    multiplier = costs["stress_multiplier"] if scenario == "stressed" else 1.0

    def lookup(table: Mapping[str, float], symbol: str) -> float:
        if symbol in table:
            return table[symbol]
        for group in ("countries", "commodities", "currencies"):
            if symbol in universe[group] and group in table:
                return table[group]
        return table["default"]

    one_way = np.array([lookup(costs["one_way_bps"], s) / 1e4 for s in symbols])
    borrow = np.array([lookup(costs["borrow_pct_year"], s) / 100.0 for s in symbols])
    if scenario == "expensive_borrow":
        borrow = np.maximum(borrow, costs["borrow_stress_pct_year"] / 100.0)
    return Costs(
        scenario != "gross", one_way * multiplier, borrow * multiplier,
        costs["cash_spread_pct_year"] / 100.0 * multiplier,
        costs["margin_spread_pct_year"] / 100.0 * multiplier,
    )


class Run(NamedTuple):
    returns: np.ndarray
    first_fill: Optional[int]
    turnover: np.ndarray  # |trades| of each session / previous equity
    cost: np.ndarray  # trading cost of each session / previous equity
    exposure: np.ndarray  # sum of |holdings| / equity at each close


def carry(cash: float, held: np.ndarray, rf: float, years: float, costs: Costs) -> float:
    """Interest less borrow fees on the balances of the previous close."""
    if not costs.trading:
        return cash * rf
    short_values = np.where(held < 0, -held, 0.0)
    free = cash - short_values.sum()
    if free >= 0:
        rate = max(rf - costs.cash_spread * years, min(rf, 0.0))
    else:
        rate = rf + costs.margin_spread * years
    return free * rate - float(short_values @ costs.borrow) * years


def simulate(market: Market, decisions: Mapping[int, np.ndarray], costs: Costs) -> Run:
    """``decisions`` maps a session number to target weights over all symbols."""
    sessions, assets = market.overnight.shape
    overnight = np.nan_to_num(market.overnight)
    intraday = np.nan_to_num(market.intraday)
    days = np.r_[0, np.diff(market.dates.to_numpy()).astype("timedelta64[D]").astype(int)]
    tradable = market.volume > 0

    cash, equity = 1.0, 1.0
    held = np.zeros(assets)
    order = np.zeros(assets)
    waiting = np.zeros(assets, dtype=bool)
    returns, turnover, cost, exposure = (np.zeros(sessions) for _ in range(4))
    first_fill: Optional[int] = None

    for t in range(sessions):
        if t > 0:
            cash += carry(cash, held, market.rf[t], days[t] / 365.0, costs)
        held *= 1.0 + overnight[t]
        if waiting.any():
            order[waiting] *= 1.0 + overnight[t][waiting]
            fill = waiting & tradable[t]
            if fill.any():
                trade = np.where(fill, order - held, 0.0)
                held = np.where(fill, order, held)
                cash -= trade.sum()
                turnover[t] = np.abs(trade).sum() / equity
                if costs.trading:
                    paid = float(np.abs(trade) @ costs.one_way)
                    cash -= paid
                    cost[t] = paid / equity
                waiting &= ~fill
                if first_fill is None and np.any(trade != 0.0):
                    first_fill = t
        held *= 1.0 + intraday[t]
        order[waiting] *= 1.0 + intraday[t][waiting]
        close = cash + held.sum()
        returns[t] = close / equity - 1.0
        equity = close
        exposure[t] = np.abs(held).sum() / equity
        weights = decisions.get(t)
        if weights is not None:
            order = weights * equity
            waiting = (weights != 0.0) | (held != 0.0)
    return Run(returns, first_fill, turnover, cost, exposure)
