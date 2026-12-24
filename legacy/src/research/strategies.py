"""
The ETF strategies and benchmarks, written from the conventions of the protocol.

Each rule maps session numbers to target weights over all symbols, using data up
to the close of that session only.
"""

from typing import Callable, Dict, List, Optional, Sequence

import numpy as np
import pandas as pd
from pandas.tseries.holiday import (
    AbstractHolidayCalendar, GoodFriday, Holiday, USLaborDay, USMartinLutherKingJr,
    USMemorialDay, USPresidentsDay, USThanksgivingDay, nearest_workday, sunday_to_monday,
)

from src.research.simulator import Market

Decisions = Dict[int, np.ndarray]


class NyseHolidays(AbstractHolidayCalendar):
    """Scheduled full-day closures of the New York Stock Exchange, 1993 onwards."""

    rules = [
        Holiday("New Year", month=1, day=1, observance=sunday_to_monday),
        Holiday("Martin Luther King", month=1, day=1, offset=USMartinLutherKingJr.offset,
                start_date="1998-01-01"),
        USPresidentsDay,
        GoodFriday,
        USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, observance=nearest_workday, start_date="2022-01-01"),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay,
        USThanksgivingDay,
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
    ]


def scheduled_sessions(first: pd.Timestamp, last: pd.Timestamp) -> pd.DatetimeIndex:
    """Weekdays that are not scheduled holidays."""
    weekdays = pd.bdate_range(first, last)
    return weekdays.difference(NyseHolidays().holidays(first, last))


def month_end_sessions(dates: pd.DatetimeIndex) -> np.ndarray:
    """Rows that are the last row of their month."""
    month = dates.to_period("M").asi8
    return np.flatnonzero(np.r_[month[1:] != month[:-1], True])


def cap_gross(weights: np.ndarray, limit: float) -> np.ndarray:
    gross = np.abs(weights).sum()
    return weights * (limit / gross) if gross > limit else weights


def rank_order(score: np.ndarray) -> np.ndarray:
    """Best first; equal scores keep column order."""
    return np.argsort(-score, kind="stable")


def cross_sectional(market: Market, columns: Sequence[int], formation: int, holding: int,
                    names: int, direction: str) -> Decisions:
    columns = np.sort(np.asarray(columns))
    ends = month_end_sessions(market.dates)
    total = market.total[:, columns]

    def cohort(m: int) -> Optional[np.ndarray]:
        start, stop = ends[m - formation], ends[m]
        listed = np.flatnonzero(~np.isnan(total[start + 1]))
        if len(listed) < 2 * names:
            return None
        growth = np.prod(1.0 + total[start + 1 : stop + 1][:, listed], axis=0)
        order = listed[rank_order(growth)]
        weight = np.zeros(len(columns))
        weight[order[:names]] += 1.0 / names
        weight[order[-names:]] -= 1.0 / names
        return weight if direction == "winners" else -weight

    cohorts: Dict[int, Optional[np.ndarray]] = {m: cohort(m) for m in range(formation, len(ends))}
    out: Decisions = {}
    for p in range(formation + holding - 1, len(ends)):
        members = [cohorts[m] for m in range(p - holding + 1, p + 1)]
        if any(w is None for w in members):
            continue
        weights = np.zeros(len(market.symbols))
        weights[columns] = np.mean(members, axis=0)
        out[int(ends[p])] = weights
    return out


def ex_ante_volatility(returns: np.ndarray, center_of_mass: float) -> np.ndarray:
    """Exponentially weighted annualised volatility of each column (oldest row first)."""
    decay = center_of_mass / (center_of_mass + 1.0)
    weights = decay ** np.arange(len(returns) - 1, -1, -1, dtype=float)
    weights /= weights.sum()
    mean = weights @ returns
    return np.sqrt(weights @ (returns - mean) ** 2 * 252.0)


def time_series_momentum(market: Market, columns: Sequence[int], lookback: int, target: float,
                         center_of_mass: float, window: int, minimum: int, limit: float) -> Decisions:
    columns = np.asarray(columns)
    ends = month_end_sessions(market.dates)
    total = market.total[:, columns]
    count = np.cumsum(~np.isnan(total), axis=0)
    out: Decisions = {}
    for p in range(lookback, len(ends)):
        t, start = ends[p], ends[p - lookback]
        span = total[start + 1 : t + 1]
        eligible = np.flatnonzero(~np.isnan(span).any(axis=0) & (count[t] >= window))
        if len(eligible) < minimum:
            continue
        growth = np.prod(1.0 + span[:, eligible], axis=0)
        bills = np.prod(1.0 + market.rf[start + 1 : t + 1])
        sign = np.where(growth > bills, 1.0, -1.0)
        volatility = ex_ante_volatility(total[t - window + 1 : t + 1][:, eligible], center_of_mass)
        weights = np.zeros(len(market.symbols))
        weights[columns[eligible]] = sign * target / volatility / len(eligible)
        out[int(t)] = cap_gross(weights, limit)
    return out


def fixed_weights(market: Market, weights: Dict[str, float]) -> Decisions:
    target = np.zeros(len(market.symbols))
    for symbol, weight in weights.items():
        target[market.column(symbol)] = weight
    columns = [market.column(s) for s in weights]
    listed = ~np.isnan(market.total[:, columns]).any(axis=1)
    return {int(t): target.copy() for t in month_end_sessions(market.dates) if listed[t]}


def average(members: List[Decisions], limit: float) -> Decisions:
    common = set(members[0]).intersection(*members[1:])
    return {t: cap_gross(np.mean([m[t] for m in members], axis=0), limit) for t in sorted(common)}


def moving_average(market: Market, assets: Sequence[str], months: int) -> Decisions:
    columns = [market.column(s) for s in assets]
    ends = month_end_sessions(market.dates)
    total = market.total[:, columns]
    level = np.cumprod(1.0 + np.nan_to_num(total), axis=0)
    out: Decisions = {}
    for p in range(months - 1, len(ends)):
        first = ends[p - months + 1]
        if first + 1 >= len(total) or np.isnan(total[first + 1]).any():
            continue
        t = ends[p]
        above = level[t] > level[ends[p - months + 1 : p + 1]].mean(axis=0)
        weights = np.zeros(len(market.symbols))
        weights[columns] = np.where(above, 1.0 / len(columns), 0.0)
        out[int(t)] = weights
    return out


def volatility_managed(market: Market, asset: str, minimum: int, limit: float) -> Decisions:
    column = market.column(asset)
    ends = month_end_sessions(market.dates)
    excess = market.total[:, column] - market.rf
    history: List[float] = []
    out: Decisions = {}
    for previous, t in zip(ends[:-1], ends[1:]):
        span = excess[previous + 1 : t + 1]
        if np.isnan(span).any():
            continue
        history.append(float(((span - span.mean()) ** 2).sum()))
        if len(history) >= minimum:
            weights = np.zeros(len(market.symbols))
            weights[column] = min(limit, float(np.mean(history)) / history[-1])
            out[int(t)] = weights
    return out


def turn_of_month(market: Market, asset: str, days_after: int) -> Decisions:
    column = market.column(asset)
    dates = market.dates
    calendar = scheduled_sessions(dates[0].replace(day=1), dates[-1] + pd.Timedelta(days=45))
    month = pd.Series(calendar.to_period("M").asi8)
    groups = month.groupby(month)
    inside = ((groups.cumcount() < days_after) | (groups.cumcount(ascending=False) == 0)).to_numpy()
    out: Decisions = {}
    for t, date in enumerate(dates):
        if np.isnan(market.total[t, column]):
            continue
        following = calendar.searchsorted(date, side="right")
        position = calendar.searchsorted(date, side="left")
        today, tomorrow = bool(inside[position]), bool(inside[following])
        if today == tomorrow:
            continue
        weights = np.zeros(len(market.symbols))
        weights[column] = 1.0 if tomorrow else 0.0
        out[t] = weights
    return out


def _universe(market: Market, protocol: Dict, name: str) -> List[int]:
    return [market.column(s) for s in protocol["universe"][name]]


def strategy_decisions(protocol: Dict, market: Market) -> Dict[str, Decisions]:
    """Decisions of every strategy, members of averages included."""
    limit = protocol["universe"]["max_gross_exposure"]
    out: Dict[str, Decisions] = {}
    rules: Dict[str, Callable[[Dict], Decisions]] = {
        "time_series_momentum": lambda s: time_series_momentum(
            market, _universe(market, protocol, s["universe"]), s["lookback_months"], s["asset_volatility"],
            s["volatility_center_of_mass_days"], s["volatility_window_days"], s["minimum_assets"], limit),
        "cross_sectional": lambda s: cross_sectional(
            market, _universe(market, protocol, s["universe"]), s["formation_months"], s["holding_months"],
            s["names_per_side"], s["direction"]),
        "fixed_weights": lambda s: fixed_weights(market, s["weights"]),
        "average": lambda s: average([out[m] for m in s["members"]], limit),
        "moving_average": lambda s: moving_average(market, s["assets"], s["months"]),
        "volatility_managed": lambda s: volatility_managed(
            market, s["asset"], s["minimum_months"], s["max_exposure"]),
        "turn_of_month": lambda s: turn_of_month(market, s["asset"], s["days_after"]),
    }
    for spec in protocol["strategy"]:
        out[spec["id"]] = rules[spec["kind"]](spec)
    return out


def benchmark_decisions(protocol: Dict, market: Market) -> Dict[str, Decisions]:
    return {b["id"]: fixed_weights(market, b["weights"]) for b in protocol["benchmark"]}
