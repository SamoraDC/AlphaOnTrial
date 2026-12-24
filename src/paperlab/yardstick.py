"""
The same questions to the signal of every study on order books, day by day, and the tables that every report shows.

``measure`` asks them for each contract and day of the shared calendar. The observations are days: contracts of one day move
together, and the many events inside a day are not independent. ``by_day`` averages first over the contracts.
"""

from typing import Callable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, sources, stats
from paperlab.arena import DELAYS, HORIZONS, Market

SUMS = ("n", "x", "y", "xx", "yy", "xy", "hits", "moves")


def calendar(study, kind: str = "linear") -> List[pd.Timestamp]:
    """The shared days that the study may see now."""
    days = arena.CALENDAR if kind != "spot" else arena.CALENDAR[arena.CALENDAR >= arena.SPOT_FROM]
    return list(study.visible(pd.Series(0, index=days)).index)


def measure(study, signal: Callable[[Market], np.ndarray], seconds: float, contracts: Sequence[str] = arena.LINEAR,
            kind: str = "linear", strong: float = 0.9, name: str = "yardstick", processes: int = 3) -> pd.DataFrame:
    """
    One row per contract and day.

    ``signal(m)`` has one number per step, positive when it expects a rise, from rows up to that step. An event is a step whose
    absolute signal is above the ``strong`` quantile, averaged over the four sampled days before it, at least ``seconds`` after
    the event before. ``seconds`` is the horizon of the paper: the rule holds its position so long. The first four days
    of a contract only set the level.

        level       the quantile of the day itself, for later days
        N_H         the sums of ``arena.skill`` for the horizon of H seconds (n, x, y, xx, yy, xy, hits, moves)
        gross_H     mean move in the direction of the signal H seconds after an event
        events      number of events
        take_D      profit per round trip at mid-prices when the order comes D seconds late
        cross_D     what an order of 10,000 dollars pays for getting in and out; touch_D: half of the spread twice
        trips_D     round trips; room_D: dollars at the best price when the orders came, median
    """
    days = calendar(study, kind)
    pairs = [(symbol, f"{day:%Y-%m-%d}") for symbol in contracts for day in days]

    def first(pair: Tuple[str, str]) -> pd.Series:
        symbol, stamp = pair

        def make() -> pd.DataFrame:
            return pd.DataFrame([sight(signal, arena.market(symbol, stamp, kind), strong)])

        return sources.cached(f"{study.slug}-{name}-sight-{kind}-{symbol}-{stamp}", make).iloc[0]

    seen = pd.DataFrame(crew.each(first, pairs, processes))
    seen.insert(0, "day", [pd.Timestamp(stamp) for _, stamp in pairs])
    seen.insert(0, "contract", [symbol for symbol, _ in pairs])
    known = seen.groupby("contract")["level"].transform(lambda x: x.shift().rolling(4).mean())

    def second(item: Tuple[Tuple[str, str], float]) -> pd.Series:
        (symbol, stamp), threshold = item

        def make() -> pd.DataFrame:
            return pd.DataFrame([rule(signal, arena.market(symbol, stamp, kind), threshold, seconds)])

        return sources.cached(f"{study.slug}-{name}-rule-{kind}-{symbol}-{stamp}", make).iloc[0]

    traded = pd.DataFrame(crew.each(second, list(zip(pairs, known.astype(float).tolist())), processes))
    return pd.concat([seen.reset_index(drop=True), traded.reset_index(drop=True)], axis=1)


def sight(signal: Callable[[Market], np.ndarray], m: Market, strong: float) -> dict:
    values = np.where(m.good, signal(m), np.nan)
    sums = arena.skill(values, m)
    return {"level": arena.level(values, strong), "tick_bp": arena.tick(m) / np.nanmean(m.mid) * 1e4,
            **{f"{name}_{h}": sums.loc[h, name] for h in sums.index for name in SUMS}}


def rule(signal: Callable[[Market], np.ndarray], m: Market, threshold: float, seconds: float) -> dict:
    values = np.where(m.good, signal(m), np.nan)
    rows = arena.events(values, threshold, seconds) if np.isfinite(threshold) else np.array([], int)
    side = np.sign(values[rows])
    out = {"events": len(rows), **{f"gross_{h}": g for h, g in arena.response(rows, side, m)["gross"].items()}}
    wanted = arena.hold(rows, side, seconds, len(m.mid))
    for delay in DELAYS:
        done, thin = arena.take(wanted, m, delay), arena.take(wanted, m, delay, "touch")
        per = 1.0 / done.trips if done.trips else np.nan
        out |= {f"take_{delay}": done.gross * per, f"cross_{delay}": done.crossing * per, f"touch_{delay}": thin.crossing * per,
                f"trips_{delay}": done.trips, f"room_{delay}": done.room}
    return out


# ------------------------------------------------------------------ averages over days


def by_day(frame: pd.DataFrame, column: str) -> pd.Series:
    """One value per day, the average over the contracts that have one; a day counts when at least half of all contracts do."""
    wide = frame.pivot(index="day", columns="contract", values=column).dropna(axis=1, how="all")
    return wide[2 * wide.notna().sum(axis=1) >= max(wide.shape[1], 1)].mean(axis=1)


def tested(frame: pd.DataFrame, column: str) -> Tuple[float, float]:
    """Average over days and its t-statistic."""
    values = by_day(frame, column).to_numpy()
    if len(values) < 3:
        return (float(values.mean()) if len(values) else np.nan), np.nan
    test = stats.mean_test(values)
    return test.estimate, test.t


def correlations(frame: pd.DataFrame) -> pd.Series:
    """Correlation by horizon: the sums of all days of a contract first, then the average over the contracts."""
    found = {}
    for h in HORIZONS:
        sums = frame.groupby("contract")[[f"{name}_{h}" for name in SUMS]].sum().set_axis(SUMS, axis=1)
        found[h] = arena.correlation(sums).mean()
    return pd.Series(found)


def fade(days: pd.DatetimeIndex, values: np.ndarray) -> Optional[stats.Test]:
    """Change per year, in percent of the average: -20 means that a fifth of the average is lost every year."""
    values = np.asarray(values, dtype=float)
    average = values.mean() if len(values) else np.nan
    if len(values) < 24 or not average > 0:
        return None
    years = (days - days[0]).days.to_numpy() / 365.25
    return stats.regression(values, (years - years.mean())[:, None])[1].scaled(100.0 / average)


# ----------------------------------------------------------------- tables for the report


def horizon_table(frame: pd.DataFrame, final: float) -> pd.DataFrame:
    """How far the signal sees: correlation, move after an event, and its share of the move at the horizon ``final``."""
    related = correlations(frame)
    rows = [{"Seconds": h, "Correlation": related[h], "Move after an event, bp": tested(frame, f"gross_{h}")[0],
             "t": tested(frame, f"gross_{h}")[1]} for h in HORIZONS]
    table = pd.DataFrame(rows)
    whole = table.loc[table["Seconds"] == final, "Move after an event, bp"].iloc[0]
    table[f"Share of the move at {final:g} s %"] = 100.0 * table["Move after an event, bp"] / whole if whole > 0 else np.nan
    return table


def half_time(frame: pd.DataFrame, final: float) -> float:
    """Seconds until half of the move at ``final`` has happened, from the averages over all days."""
    return arena.half_time(pd.Series({h: tested(frame, f"gross_{h}")[0] for h in HORIZONS}), final)


def after_fees(frame: pd.DataFrame, delay: float = 0.1, client: str = "regular", kind: str = "linear") -> pd.Series:
    """What a round trip of 10,000 dollars left on each contract and day, after the book and the taker fees of that day."""
    paid = frame["day"].map(lambda day: 2.0 * fees.fee("bybit", kind, client, day).taker)
    return frame[f"take_{delay}"] - frame[f"cross_{delay}"] - paid


def delay_table(frame: pd.DataFrame, kind: str = "linear") -> pd.DataFrame:
    """
    What a taker of 10,000 dollars keeps of a round trip, in basis points, by delay.

    Zero delay is a price that nobody gets. The break-even fee is the one per side that leaves nothing. The last two columns take
    off the fees of the day for a client without discount and for the lowest public tier.
    """
    rows = []
    for d in DELAYS:
        average, t = tested(frame.assign(left=frame[f"take_{d}"] - frame[f"cross_{d}"]), "left")
        rows.append({"Delay, s": d, "Round trips a day": by_day(frame, f"trips_{d}").mean(), "At mid-prices": tested(frame, f"take_{d}")[0],
                     "Half-spreads": tested(frame, f"touch_{d}")[0], "Through the book": tested(frame, f"cross_{d}")[0],
                     "Before fees": average, "t": t, "Break-even fee": average / 2.0,
                     "After regular fees": tested(frame.assign(left=after_fees(frame, d, "regular", kind)), "left")[0],
                     "After the best fees": tested(frame.assign(left=after_fees(frame, d, "best", kind)), "left")[0]})
    return pd.DataFrame(rows)


def calendar_table(frame: pd.DataFrame, columns: Mapping[str, str]) -> pd.DataFrame:
    """Half-year by half-year: does it fade? ``columns`` maps titles to columns of ``measure`` or added ones."""
    half = [f"{day.year}, {'first' if day.month < 7 else 'second'} half" for day in frame["day"]]
    rows = [{"Half-year": name, "Days": own["day"].nunique(), **{title: by_day(own, column).mean() for title, column in columns.items()}}
            for name, own in frame.assign(half=half).groupby("half")]
    return pd.DataFrame(rows)


def contract_table(frame: pd.DataFrame, columns: Mapping[str, str]) -> pd.DataFrame:
    """Contract by contract, with the share of days on which the first of the ``columns`` was above zero."""
    rows = []
    for name in dict.fromkeys(frame["contract"]):
        own = frame[frame["contract"] == name]
        first = own[next(iter(columns.values()))].dropna()
        rows.append({"Contract": name, **{title: own[column].mean() for title, column in columns.items()},
                     "Days above zero %": 100.0 * (first > 0).mean() if len(first) else np.nan})
    return pd.DataFrame(rows)
