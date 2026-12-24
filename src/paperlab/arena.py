"""
One yardstick for all strategies on an order book, so that studies of different papers can be compared.

How far does a signal see, how fast is it used up, what is left of it when the order comes a little later, and what do
spread and fees leave of that? And what does a resting order earn once it is filled? Every study answers with the same
functions on the same days.

Time runs in steps of 0.1 s (``books``). Row k of an array is the state at the end of step k. A decision in row k may
use rows up to k and nothing later. An order with a delay of d steps meets the book of row k + d.

Bybit sends the book of a contract every 0.1 s at a fixed moment of the step, the phase, so a decision made from the
book of row k with a delay of 0.1 s trades exactly at the next book. Three things follow:

- A delay of zero trades at the price that made the signal. Nobody can do that; it is there to compare with papers.
- Trades are stamped by the matching engine and are newer than the book of their row. A signal made from trades with a
  delay of zero would buy at quotes that are already gone; its shortest honest delay is 0.1 s.
- Another contract has another phase. Take its values through ``known_to``, or a part of the phase looks like a lead.

All results are in basis points of the price.
"""

from typing import Callable, Iterable, List, Mapping, NamedTuple, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from paperlab import books, sources, stats

SECOND = 10  # steps
STALE = 5 * SECOND  # a book without any message for longer is not believed

# The shared calendar: one day in 15, so that every weekday takes its turn. The choice of contracts comes from outside:
# four of the largest on Binance in April 2023, and the five of Bieganowski and Slepaczuk (arXiv 2602.00776), BTC in both.
CALENDAR = pd.date_range("2023-01-19", "2026-12-14", freq="15D")
DEVELOPMENT_END = pd.Timestamp("2023-06-08")
RESERVE = pd.date_range("2023-01-26", "2026-12-21", freq="15D")  # never read before the final test of what survived
LINEAR = ("BTCUSDT", "ETHUSDT", "XRPUSDT", "DOGEUSDT", "LTCUSDT", "ETCUSDT", "ROSEUSDT", "ENJUSDT")
SPOT, SPOT_FROM = ("BTCUSDT", "ETHUSDT", "ETHBTC"), pd.Timestamp("2025-04-29")  # books every 0.2 s
SHARED = [*(("linear", symbol) for symbol in LINEAR), ("inverse", "BTCUSD"), *(("spot", symbol) for symbol in SPOT)]
HORIZONS = (0.1, 0.2, 0.5, 1, 2, 5, 10, 30, 60, 300, 900, 3600)  # seconds
DELAYS = (0.0, 0.1, 0.2, 0.5, 1.0)  # seconds


class Market(NamedTuple):
    """One contract and day; every array has one value per step."""

    symbol: str
    day: pd.Timestamp
    bid: np.ndarray
    ask: np.ndarray
    bid_size: np.ndarray
    ask_size: np.ndarray
    mid: np.ndarray
    good: np.ndarray  # the book is known, not crossed and not older than five seconds
    table: pd.DataFrame  # everything else of books.read("tenths", ...)


def market(symbol: str, day: object, kind: str = "linear") -> Market:
    day = pd.Timestamp(day)
    if day in RESERVE:
        raise RuntimeError(f"{day.date()} is kept for the final test")
    table = books.read("tenths", symbol, f"{day:%Y-%m-%d}", kind)
    bid, ask, bid_size, ask_size = (table[name].to_numpy(float) for name in ("bid", "ask", "bid_size", "ask_size"))
    return Market(symbol, day, bid, ask, bid_size, ask_size, (bid + ask) / 2.0, usable(bid, ask, table["updates"].to_numpy()), table)


def usable(bid: np.ndarray, ask: np.ndarray, updates: np.ndarray) -> np.ndarray:
    """False before the first book, while the book is crossed, and when no message came for more than five seconds."""
    rows = np.arange(len(bid))
    last = np.maximum.accumulate(np.where(updates > 0, rows, -1))
    with np.errstate(invalid="ignore"):
        return (last >= 0) & (rows - last <= STALE) & (ask > bid)


# ------------------------------------------------------------------- building signals


def imbalance(m: Market) -> np.ndarray:
    """Between -1 (all waiting size is on the ask) and 1 (all on the bid), at the best prices."""
    with np.errstate(invalid="ignore", divide="ignore"):
        return (m.bid_size - m.ask_size) / (m.bid_size + m.ask_size)


def phase(m: Market) -> np.ndarray:
    """Milliseconds from the start of a step to the moment up to which its book is known, from the last message."""
    last = m.table["last"].to_numpy(float)
    return pd.Series(np.where(last >= 0, last, np.nan)).ffill().fillna(100.0).to_numpy()


def known_to(m: Market, other: Market, values: np.ndarray) -> np.ndarray:
    """
    ``values`` of another contract, one per step, as they were known when the book of ``m`` was sent.

    Where the other book comes later in the step than the book of ``m``, the value of the step before is taken.
    """
    values = np.asarray(values, dtype=float)
    return np.where(phase(other) <= phase(m), values, np.append(np.nan, values[:-1]))


def trailing(values: np.ndarray, seconds: float) -> np.ndarray:
    """Sum over the last ``seconds`` up to and including each step; NaN until there are so many."""
    n = steps(seconds)
    total = np.concatenate([[0.0], np.cumsum(np.nan_to_num(np.asarray(values, dtype=float)))])
    out = np.full(len(values), np.nan)
    out[n - 1:] = total[n:] - total[:-n]
    return out


def steps(seconds: float) -> int:
    n = round(seconds * SECOND)
    if n < 0 or abs(n - seconds * SECOND) > 1e-9:
        raise ValueError(f"{seconds} s is not a whole number of steps of 0.1 s")
    return n


def moved(m: Market, seconds: float, after: float = 0.0) -> np.ndarray:
    """
    Change of the mid-price from ``after`` seconds after each row to ``after + seconds``, in basis points.

    NaN unless the book is good at the row and at both ends. Negative ``seconds`` give the past change up to the row.
    """
    n, first = steps(abs(seconds)), steps(after)
    out = np.full(len(m.mid), np.nan)
    size = len(m.mid) - n - first
    if size <= 0:
        return out
    start, end = slice(first, first + size), slice(first + n, first + n + size)
    with np.errstate(invalid="ignore"):
        change = np.where(m.good[start] & m.good[end], (m.mid[end] / m.mid[start] - 1.0) * 1e4, np.nan)
    if seconds < 0:
        out[n:n + size] = change if first == 0 else np.nan
        return out
    out[:size] = np.where(m.good[:size], change, np.nan)
    return out


# --------------------------------------------------------------- how far a signal sees


def skill(signal: np.ndarray, m: Market, horizons: Iterable[float] = HORIZONS, every: float = 0.1) -> pd.DataFrame:
    """
    Sums from which correlation, slope and hit rate follow for each horizon, one row per horizon.

    They add up over days and contracts: see ``correlation``. ``every`` thins the rows, for example to one per second.
    ``hits`` counts the rows in which the price moved in the direction of the signal, ``moves`` those in which it moved.
    """
    rows = np.zeros(len(signal), bool)
    rows[steps(every) - 1::steps(every)] = True
    rows &= np.isfinite(signal)
    out = []
    for h in horizons:
        later = moved(m, h)
        used = rows & np.isfinite(later)
        x, y = signal[used], later[used]
        push = np.sign(x) * np.sign(y)
        out.append({"horizon": h, "n": used.sum(), "x": x.sum(), "y": y.sum(), "xx": x @ x, "yy": y @ y, "xy": x @ y,
                    "hits": (push > 0).sum(), "moves": (push != 0).sum()})
    return pd.DataFrame(out).set_index("horizon")


def correlation(sums: pd.DataFrame) -> pd.Series:
    """Correlation of signal and later move from the sums of ``skill``."""
    n = sums["n"]
    cov = sums["xy"] - sums["x"] * sums["y"] / n
    return cov / np.sqrt((sums["xx"] - sums["x"] ** 2 / n) * (sums["yy"] - sums["y"] ** 2 / n))


def events(signal: np.ndarray, threshold: float, apart: float) -> np.ndarray:
    """
    Rows in which the absolute signal reaches ``threshold``, each at least ``apart`` seconds after the one before.

    The threshold must come from earlier days. Rows without a signal do not count.
    """
    strong = np.flatnonzero(np.nan_to_num(np.abs(signal)) >= threshold)
    chosen, wait = [], steps(apart)
    position = 0
    while position < len(strong):
        chosen.append(strong[position])
        position = np.searchsorted(strong, strong[position] + wait)
    return np.array(chosen, dtype=int)


def response(rows: np.ndarray, side: np.ndarray, m: Market, horizons: Iterable[float] = HORIZONS) -> pd.DataFrame:
    """
    Mean move of the mid-price in the direction ``side`` after events in ``rows``: the most a taker could catch.

    ``gross`` is the mean in basis points and ``n`` the number of events whose later price is known.
    """
    out = []
    for h in horizons:
        later = side * moved(m, h)[rows]
        out.append({"horizon": h, "n": np.isfinite(later).sum(), "gross": np.nanmean(later) if np.isfinite(later).any() else np.nan})
    return pd.DataFrame(out).set_index("horizon")


def half_time(gross: pd.Series) -> float:
    """
    Seconds until half of the final move after an event has happened, from the ``gross`` of ``response``.

    The final move is the largest one over the horizons. The value is interpolated between horizons; a move that is
    already half done at the first horizon gives that horizon, and a signal without a positive move gives NaN.
    """
    gross = gross.dropna()
    if not len(gross) or not gross.max() > 0:
        return np.nan
    goal, done = gross.max() / 2.0, gross.to_numpy() >= gross.max() / 2.0
    k = int(np.argmax(done))
    if k == 0:
        return float(gross.index[0])
    (t0, t1), (g0, g1) = gross.index[k - 1:k + 1], gross.to_numpy()[k - 1:k + 1]
    return float(t0 + (t1 - t0) * (goal - g0) / (g1 - g0))


# ----------------------------------------------------------------- trading at the market


class Taken(NamedTuple):
    """Sums of a day for a position of one unit of money, in basis points."""

    gross: float  # at mid-prices
    spread: float  # what crossing half the spread cost at every change of the position
    turnover: float  # sum of the changes; a round trip is 2
    trips: float  # turnover / 2
    held: float  # share of the day with a position

    def net(self, fee: float) -> float:
        """After a fee in basis points per side."""
        return self.gross - self.spread - fee * self.turnover

    def break_even(self) -> float:
        """The fee per side that eats the whole profit."""
        return (self.gross - self.spread) / self.turnover if self.turnover else np.nan


def take(wanted: np.ndarray, m: Market, delay: float, cost: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> Taken:
    """
    Holds ``wanted`` (between -1 and 1, NaN = no change) with market orders that arrive ``delay`` seconds later.

    A change waits while the book is not good. Everything is closed at the last good book of the day. An order pays
    half of the spread, or ``cost``: basis points from the mid-price for buying and for selling, see ``walk``.
    """
    position = executed(wanted, m, delay)
    change = np.diff(position, prepend=0.0)
    mid = pd.Series(np.where(m.good, m.mid, np.nan)).ffill().to_numpy()
    with np.errstate(invalid="ignore"):
        step = np.nan_to_num(np.diff(mid) / mid[:-1]) * 1e4
        buying, selling = cost or 2 * ((m.ask - m.bid) / 2.0 / m.mid * 1e4,)
    bought, sold = change > 0, change < 0
    paid = change[bought] @ buying[bought] - change[sold] @ selling[sold]  # NaN when the book was too thin for an order
    turnover = np.abs(change).sum()
    return Taken(float(position[:-1] @ step), float(paid), float(turnover), float(turnover / 2.0), float((position != 0).mean()))


def executed(wanted: np.ndarray, m: Market, delay: float) -> np.ndarray:
    """The position held after each step."""
    d = steps(delay)
    asked = np.concatenate([np.full(d, np.nan), np.asarray(wanted, dtype=float)[:len(wanted) - d]])
    asked = pd.Series(asked).ffill().fillna(0.0).to_numpy(copy=True)  # the last order that has arrived
    good = np.flatnonzero(m.good)
    if not len(good):
        return np.zeros(len(asked))
    asked[good[-1]:] = 0.0
    return pd.Series(np.where(m.good, asked, np.nan)).ffill().fillna(0.0).to_numpy()


def hold(rows: np.ndarray, side: np.ndarray, seconds: float, size: int) -> np.ndarray:
    """
    The wanted position of a rule that enters at events and leaves ``seconds`` later, for a day of ``size`` steps.

    ``rows`` must increase. An event before the exit starts the time anew, on its own side.
    """
    wanted, leave = np.full(size, np.nan), rows + steps(seconds)
    last = np.append(rows[1:], 2 * size) > leave  # no newer event up to the exit
    wanted[leave[last & (leave < size)]] = 0.0
    wanted[rows] = side
    return wanted


def walk(m: Market, order: str, kind: str = "linear") -> Tuple[np.ndarray, np.ndarray]:
    """What a market order of "10k", "100k" or "1m" dollars pays against the mid-price, at the last full second."""
    seconds = books.read("seconds", m.symbol, f"{m.day:%Y-%m-%d}", kind)
    last = (np.arange(len(m.mid)) + 1) // SECOND - 1
    return tuple(np.where(last >= 0, seconds[f"{side}_cost_{order}"].to_numpy(float)[last], np.nan) for side in ("ask", "bid"))


# --------------------------------------------------------------------- resting orders


FILLS = ("front", "back", "through")


def rest(rows: np.ndarray, side: np.ndarray, m: Market, life: float, delay: float = 0.1,
         after: Sequence[float] = (1, 5, 60)) -> pd.DataFrame:
    """
    Limit orders at the best price of their own side, one per row, cancelled ``life`` seconds after they arrive.

    ``side`` is 1 for a buy order and -1 for a sell order. The order arrives ``delay`` seconds after the decision with
    the price that was best at the decision. If that price would trade at once, the exchange refuses it (post only).
    The public data have no queue, so there are three answers to the question when an order is filled:

        front    by the first market order that reaches its price: the best case
        back     when the trades that reached its price are more than what waited there when it arrived; cancellations
                 ahead of it are not counted, so this is too late rather than too early
        through  only when a trade went beyond its price, or the other side of the book came to it: the worst case

    One row per order: ``refused``, for each answer the step of the fill (-1 without one), and the profit in basis
    points against the mid-price at the arrival (``half``: what the order hoped to earn) and ``after`` seconds
    after the fill (``front_5`` and so on, before fees; NaN without a fill or without a later price).
    """
    rows, side, size_of_day = np.asarray(rows, dtype=int), np.asarray(side), len(m.mid)
    d, n = steps(delay), steps(life)
    keep = rows + d + n < size_of_day
    out = pd.DataFrame({"row": rows, "side": side})
    price = np.where(side > 0, m.bid[rows], m.ask[rows])
    arrive = np.minimum(rows + d, size_of_day - 1)
    good = keep & m.good[rows] & m.good[arrive]
    with np.errstate(invalid="ignore"):
        refused = np.where(side > 0, m.ask[arrive] <= price, m.bid[arrive] >= price)
    best = np.where(side > 0, m.bid[arrive], m.ask[arrive])
    size = np.where(side > 0, m.bid_size[arrive], m.ask_size[arrive])
    ahead = np.where(price == best, size, 0.0)  # a price better than the best has nobody ahead of it
    behind = np.where(side > 0, best > price, best < price)  # the market left: the queue there is not known
    out["price"], out["refused"], out["known"] = price, refused, good
    out["half"] = np.where(good, side * (m.mid[arrive] - price) / price * 1e4, np.nan)
    filled = {name: np.full(len(rows), -1) for name in FILLS}
    for sign, extreme, volume, other in ((1, "sell_low", "sell", m.ask), (-1, "buy_high", "buy", m.bid)):
        own = np.flatnonzero(good & ~refused & (side == sign))
        reached, traded = m.table[extreme].to_numpy(float), m.table[volume].to_numpy(float)
        for part in np.array_split(own, max(1, len(own) * n // 4_000_000 + 1)):
            if not len(part):
                continue
            window = arrive[part][:, None] + 1 + np.arange(n)  # steps after the one in which the order arrived
            p = price[part][:, None]
            with np.errstate(invalid="ignore"):
                touch = sign * (reached[window] - p) <= 0
                beyond = (sign * (reached[window] - p) < 0) | (sign * (other[window] - p) <= 0)
            served = np.cumsum(np.where(touch, traded[window], 0.0), axis=1) > ahead[part][:, None]
            served &= ~behind[part][:, None]
            for name, happened in (("front", touch | beyond), ("back", served | beyond), ("through", beyond)):
                first = np.argmax(happened, axis=1)
                filled[name][part] = np.where(happened.any(axis=1), arrive[part] + 1 + first, -1)
    for name in FILLS:
        out[name] = filled[name]
    for name in FILLS:
        for h in after:
            end = np.minimum(filled[name] + steps(h), size_of_day - 1)
            known = (filled[name] >= 0) & (filled[name] + steps(h) < size_of_day) & m.good[end]
            out[f"{name}_{h}"] = np.where(known, side * (m.mid[end] - price) / price * 1e4, np.nan)
    return out


# ------------------------------------------------------------ the same table for every study


def calendar(study) -> List[pd.Timestamp]:
    """The shared days that the study may see now."""
    return list(study.visible(pd.Series(0, index=CALENDAR)).index)


def standard(study, signal: Callable[[Market], np.ndarray], seconds: float, contracts: Sequence[str] = LINEAR,
             kind: str = "linear", strong: float = 0.9, name: str = "standard") -> pd.DataFrame:
    """
    The same questions to the signal of every study: one row per contract and day.

    ``signal(m)`` has one number per step, positive when it expects a rise, from rows up to that step. An event is a
    step whose absolute signal is above the ``strong`` quantile, averaged over the four sampled days before it, at least
    ``seconds`` after the event before. ``seconds`` is the horizon of the paper: the rule holds its position so long.

        corr_H      correlation of the signal with the move of the next H seconds, once a second
        gross_H     mean move in the direction of the signal H seconds after an event, basis points
        events      number of events
        take_D      gross profit per round trip when the order comes D seconds late, basis points at mid-prices
        cross_D     what crossing the spread twice cost per round trip
        trips_D     number of round trips
    """
    rows = []
    for symbol in contracts:
        levels: List[float] = []
        for day in calendar(study):
            stamp = f"{day:%Y-%m-%d}"
            known = float(np.mean(levels[-4:])) if len(levels) >= 4 else np.nan

            def make(symbol=symbol, stamp=stamp, known=known) -> pd.DataFrame:
                return pd.DataFrame([one_day(signal, market(symbol, stamp, kind), known, seconds, strong)])

            found = sources.cached(f"{study.slug}-{name}-{symbol}-{stamp}", make).iloc[0]
            levels.append(found["level"])
            rows.append({"contract": symbol, "day": day, **found})
    return pd.DataFrame(rows)


def one_day(signal: Callable[[Market], np.ndarray], m: Market, threshold: float, seconds: float, strong: float) -> dict:
    values = np.where(m.good, signal(m), np.nan)
    out = {"phase": float(np.median(phase(m))), "level": np.nanquantile(np.abs(values), strong) if np.isfinite(values).any() else np.nan}
    out |= {f"corr_{h}": c for h, c in correlation(skill(values, m, every=1.0)).items()}
    rows = events(values, threshold, seconds) if np.isfinite(threshold) else np.array([], int)
    side = np.sign(values[rows])
    out |= {f"gross_{h}": g for h, g in response(rows, side, m)["gross"].items()}
    out["events"] = len(rows)
    for delay in DELAYS:
        done = take(hold(rows, side, seconds, len(m.mid)), m, delay)
        out |= {f"take_{delay}": done.gross / done.trips if done.trips else np.nan,
                f"cross_{delay}": done.spread / done.trips if done.trips else np.nan, f"trips_{delay}": done.trips}
    return out


def by_day(frame: pd.DataFrame, column: str) -> pd.Series:
    """One value per day: the average over the contracts, each with the same weight."""
    return frame.groupby("day")[column].mean().dropna()


def tested(frame: pd.DataFrame, column: str) -> Tuple[float, float]:
    """Average over days and its t-statistic; the days are the observations, because contracts of a day move together."""
    values = by_day(frame, column).to_numpy()
    if len(values) < 3:
        return (float(values.mean()) if len(values) else np.nan), np.nan
    test = stats.mean_test(values)
    return test.estimate, test.t


def horizon_table(frame: pd.DataFrame) -> pd.DataFrame:
    """How far the signal sees: correlation once a second, move after an event, and the share of the largest move."""
    rows = [{"Seconds": h, "Correlation": tested(frame, f"corr_{h}")[0], "t": tested(frame, f"corr_{h}")[1],
             "Move after an event, bp": tested(frame, f"gross_{h}")[0], "t of the move": tested(frame, f"gross_{h}")[1]}
            for h in HORIZONS]
    table = pd.DataFrame(rows)
    largest = table["Move after an event, bp"].max()
    table["Share of the largest %"] = 100.0 * table["Move after an event, bp"] / largest if largest > 0 else np.nan
    return table


def delay_table(frame: pd.DataFrame, fees: Mapping[str, float]) -> pd.DataFrame:
    """
    What a taker keeps of a round trip, in basis points, by delay. ``fees`` are basis points per side, by name.

    Zero delay is a price that nobody gets. The break-even fee is the one per side that leaves nothing.
    """
    rows = []
    for d in DELAYS:
        left = frame.assign(left=frame[f"take_{d}"] - frame[f"cross_{d}"])
        average, t = tested(left, "left")
        rows.append({"Delay, s": d, "Round trips a day": by_day(frame, f"trips_{d}").mean(), "At mid-prices": tested(frame, f"take_{d}")[0],
                     "Spread": tested(frame, f"cross_{d}")[0], "Before fees": average, "t": t, "Break-even fee": average / 2.0,
                     **{f"After fee of {name}": average - 2.0 * fee for name, fee in fees.items()}})
    return pd.DataFrame(rows)


def calendar_table(frame: pd.DataFrame, columns: Mapping[str, str]) -> pd.DataFrame:
    """Half-year by half-year: does it fade? ``columns`` maps titles to columns of ``standard`` or added ones."""
    half = [f"{day.year}, {'first' if day.month < 7 else 'second'} half" for day in frame["day"]]
    groups = frame.assign(half=half).groupby("half")
    rows = [{"Half-year": name, "Days": own["day"].nunique(), **{title: by_day(own, column).mean() for title, column in columns.items()}}
            for name, own in groups]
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


def fade(days: pd.DatetimeIndex, values: np.ndarray) -> Optional[stats.Test]:
    """Change per year, in percent of the average: -20 means that a fifth of the average is lost every year."""
    values = np.asarray(values, dtype=float)
    average = values.mean() if len(values) else np.nan
    if len(values) < 24 or not average > 0:
        return None
    years = (days - days[0]).days.to_numpy() / 365.25
    return stats.regression(values, (years - years.mean())[:, None])[1].scaled(100.0 / average)
