"""
One yardstick for all strategies on an order book, so that studies of different papers can be compared.

How far does a signal see, how fast is it used up, what is left of it when the order comes a little later, and what do
the book and the fees leave of that? And what does a resting order earn? Every study answers with the same functions on
the same days. ``yardstick`` puts the answers together.

Time runs in steps of 0.1 s (``books``). Row k holds the book and the trades up to one moment, the last message of the step.
A decision in row k may use rows up to k and nothing later. An order with a delay of d steps meets the book of row k + d:

- A delay of zero trades at the price that made the signal. Nobody can do that; it is there to compare with papers.
- A delay of 0.1 s trades at the very next book, exactly 0.1 s later. That is a fast trader next to the exchange.
- Another contract has another moment in the step. Take its values through ``known_to``, and trades of Binance through
  ``tape``; otherwise a part of the phase looks like one market leading the other.

Money is an order of 10,000 dollars unless a function says otherwise. Right after a strong signal the best price often holds
only a few dollars, so half of the spread is not what such an order pays: ``take`` lets it walk through the book.
All results are in basis points of the price.
"""

from typing import Callable, Dict, Iterable, List, Mapping, NamedTuple, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from paperlab import books, tapes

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
HORIZONS = (0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0, 300.0, 900.0, 3600.0)  # seconds
DELAYS = (0.0, 0.1, 0.2, 0.5, 1.0)  # seconds


class Market(NamedTuple):
    """One contract and day; every array has one value per step."""

    symbol: str
    day: pd.Timestamp
    kind: str  # 'linear', 'inverse' or 'spot'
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
    return Market(symbol, day, kind, bid, ask, bid_size, ask_size, (bid + ask) / 2.0, usable(bid, ask, table["updates"].to_numpy()), table)


def earlier(day: object, count: int = 4) -> List[pd.Timestamp]:
    """The sampled days before ``day``, for fitting; fewer at the start of the calendar."""
    return list(CALENDAR[CALENDAR < pd.Timestamp(day)][-count:])


def usable(bid: np.ndarray, ask: np.ndarray, updates: np.ndarray) -> np.ndarray:
    """False before the first book, while the book is crossed, and when no message came for more than five seconds."""
    rows = np.arange(len(bid))
    last = np.maximum.accumulate(np.where(updates > 0, rows, -1))
    with np.errstate(invalid="ignore"):
        return (last >= 0) & (rows - last <= STALE) & (ask > bid)


def steps(seconds: float) -> int:
    n = round(seconds * SECOND)
    if n < 0 or abs(n - seconds * SECOND) > 1e-9:
        raise ValueError(f"{seconds} s is not a whole number of steps of 0.1 s")
    return n


def tick(m: Market) -> float:
    """The price step of the day: the smallest difference between two best prices that occurred."""
    whole = np.unique(np.round(np.concatenate([m.bid[m.good], m.ask[m.good]]) * 1e8).astype(np.int64))
    return float(np.gcd.reduce(np.diff(whole)) / 1e8) if len(whole) > 1 else np.nan


# ------------------------------------------------------------------- building signals


def imbalance(m: Market) -> np.ndarray:
    """Between -1 (all waiting size is on the ask) and 1 (all on the bid), at the best prices."""
    with np.errstate(invalid="ignore", divide="ignore"):
        return (m.bid_size - m.ask_size) / (m.bid_size + m.ask_size)


def phase(m: Market) -> np.ndarray:
    """Milliseconds from the start of a step to the moment up to which its row is known, from the last message."""
    last = m.table["last"].to_numpy(float)
    return pd.Series(np.where(last >= 0, last, np.nan)).ffill().fillna(100.0).to_numpy()


def known_to(m: Market, other: Market, values: np.ndarray) -> np.ndarray:
    """
    ``values`` of another contract, one per step, as they were known when the book of ``m`` was sent.

    Where the other book comes later in the step than the book of ``m``, the value of the step before is taken.
    """
    values = np.asarray(values, dtype=float)
    return np.where(phase(other) <= phase(m), values, np.append(np.nan, values[:-1]))


def tape(m: Market, symbol: str, exchange: str = "futures/um", shift: float = 0.0) -> pd.DataFrame:
    """
    Trades of Binance as they were known when the book of ``m`` was sent: ``price`` (the last one) and the columns of
    ``books.on_grid``. ``shift`` is added to Binance's clock, in ms: the two clocks may differ, so show several.
    """
    orders = tapes.read(symbol, f"{m.day:%Y-%m-%d}", exchange)
    orders = orders.assign(time=orders["time"] + shift)
    last = m.table["last"].to_numpy()
    price = np.full(len(last), np.nan)
    price[books.step_of(orders["time"].to_numpy(), last)] = orders["last"].to_numpy()  # the last one of a step wins
    return books.on_grid(orders, last).assign(price=pd.Series(price).ffill())


def trailing(values: np.ndarray, seconds: float) -> np.ndarray:
    """Sum over the last ``seconds`` up to and including each step; NaN until there are so many."""
    n = steps(seconds)
    total = np.concatenate([[0.0], np.cumsum(np.nan_to_num(np.asarray(values, dtype=float)))])
    out = np.full(len(values), np.nan)
    out[n - 1:] = total[n:] - total[:-n]
    return out


def moved(m: Market, seconds: float, rows: Optional[np.ndarray] = None) -> np.ndarray:
    """
    Change of the mid-price over the next ``seconds``, in basis points, for every row or for some ``rows``.

    NaN unless the book is good at both ends. Negative ``seconds`` give the change up to the row, for signals.
    """
    rows = np.arange(len(m.mid)) if rows is None else np.asarray(rows, dtype=int)
    n = steps(abs(seconds)) * (1 if seconds >= 0 else -1)
    first, last = np.minimum(rows, rows + n), np.maximum(rows, rows + n)
    inside = (first >= 0) & (last < len(m.mid))
    first, last = np.where(inside, first, 0), np.where(inside, last, 0)
    with np.errstate(invalid="ignore"):
        return np.where(inside & m.good[first] & m.good[last], (m.mid[last] / m.mid[first] - 1.0) * 1e4, np.nan)


# --------------------------------------------------------------- how far a signal sees


def skill(signal: np.ndarray, m: Market, horizons: Iterable[float] = HORIZONS, every: float = 1.1) -> pd.DataFrame:
    """
    Sums from which correlation, slope and hit rate follow for each horizon, one row per horizon.

    Add them up over the days of a contract first and then ask ``correlation``: the correlation inside single days is
    too low for long horizons. ``every`` thins the rows; 1.1 s takes all ten parts of a second in turn.
    ``hits`` counts the rows in which the price moved in the direction of the signal, ``moves`` those in which it moved.
    """
    rows = np.arange(steps(every) - 1, len(signal), steps(every))
    rows = rows[np.isfinite(signal[rows])]
    out = []
    for h in horizons:
        later = moved(m, h, rows)
        used = np.isfinite(later)
        x, y = signal[rows][used], later[used]
        push = np.sign(x) * np.sign(y)
        out.append({"horizon": h, "n": used.sum(), "x": x.sum(), "y": y.sum(), "xx": x @ x, "yy": y @ y, "xy": x @ y,
                    "hits": (push > 0).sum(), "moves": (push != 0).sum()})
    return pd.DataFrame(out).set_index("horizon")


def correlation(sums: pd.DataFrame) -> pd.Series:
    """Correlation of signal and later move from the sums of ``skill``."""
    n = sums["n"]
    cov = sums["xy"] - sums["x"] * sums["y"] / n
    return cov / np.sqrt((sums["xx"] - sums["x"] ** 2 / n) * (sums["yy"] - sums["y"] ** 2 / n))


def forecast_r2(sums: pd.DataFrame) -> pd.Series:
    """Out-of-sample R2 when the signal is itself a forecast of the move in basis points, against forecasting nothing."""
    return (2.0 * sums["xy"] - sums["xx"]) / sums["yy"]


def level(signal: np.ndarray, strong: float) -> float:
    """The ``strong`` quantile of the absolute signal over the rows in which it is not zero."""
    size = np.abs(signal[np.isfinite(signal) & (signal != 0)])
    return float(np.quantile(size, strong)) if len(size) else np.nan


def events(signal: np.ndarray, threshold: float, apart: float) -> np.ndarray:
    """
    Rows in which the absolute signal reaches ``threshold``, each at least ``apart`` seconds after the one before.

    The threshold must come from earlier days. Rows without a signal, or with a signal of zero, do not count.
    """
    size = np.nan_to_num(np.abs(signal))
    strong = np.flatnonzero((size >= threshold) & (size > 0))
    chosen, position, wait = [], 0, steps(apart)
    while position < len(strong):
        chosen.append(strong[position])
        position = np.searchsorted(strong, strong[position] + wait)
    return np.array(chosen, dtype=int)


def response(rows: np.ndarray, side: np.ndarray, m: Market, horizons: Iterable[float] = HORIZONS) -> pd.DataFrame:
    """
    Mean move of the mid-price in the direction ``side`` after events in ``rows``: the most a taker could catch.

    ``gross`` is the mean in basis points and ``n`` the number of events whose later price is known. The moves of events
    that follow each other closely overlap: only the average of a day is an observation.
    """
    out = []
    for h in horizons:
        later = side * moved(m, h, rows)
        known = np.isfinite(later)
        out.append({"horizon": h, "n": known.sum(), "gross": later[known].mean() if known.any() else np.nan})
    return pd.DataFrame(out).set_index("horizon")


def half_time(gross: pd.Series, final: float) -> float:
    """
    Seconds until half of the move at horizon ``final`` has happened, from averages over many days.

    ``final`` is fixed in the design: the largest of many noisy horizons would always find something. NaN when nothing is
    left at that horizon. The value is interpolated; a move that is half done at the first horizon gives that horizon.
    """
    gross = gross.dropna().loc[:final]
    if not len(gross) or gross.index[-1] != final or not gross.loc[final] > 0:
        return np.nan
    goal, k = gross.loc[final] / 2.0, int(np.argmax(gross.to_numpy() >= gross.loc[final] / 2.0))
    if k == 0:
        return float(gross.index[0])
    (t0, t1), (g0, g1) = gross.index[k - 1:k + 1], gross.to_numpy()[k - 1:k + 1]
    return float(t0 + (t1 - t0) * (goal - g0) / (g1 - g0))


# ----------------------------------------------------------------- trading at the market


class Taken(NamedTuple):
    """Sums of a day for a position of one unit of money, in basis points."""

    gross: float  # at mid-prices
    crossing: float  # what market orders paid against the mid-price
    turnover: float  # sum of the changes; a round trip is 2
    held: float  # share of the day with a position
    room: float  # median of the dollars that waited at the best price when the orders came

    @property
    def trips(self) -> float:
        return self.turnover / 2.0

    def net(self, fee: float) -> float:
        """After a fee in basis points per side."""
        return self.gross - self.crossing - fee * self.turnover

    def break_even(self) -> float:
        """The fee per side that eats the whole profit."""
        return (self.gross - self.crossing) / self.turnover if self.turnover else np.nan


def crossing(m: Market, order: str = "10k") -> Tuple[np.ndarray, np.ndarray]:
    """
    What a market order pays against the mid-price for buying and for selling, row by row, in basis points.

    ``order`` is "10k" or "400k" dollars, or "touch": half of the spread, the assumption of most papers. NaN where 200 levels do
    not hold so much.
    """
    if order == "touch":
        half = (m.ask - m.bid) / 2.0 / m.mid * 1e4
        return half, half
    beyond_ask, beyond_bid = (m.table[f"{side}_{order}"].to_numpy(float) / 1e4 for side in ("ask", "bid"))
    return (m.ask * (1.0 + beyond_ask) / m.mid - 1.0) * 1e4, (1.0 - m.bid * (1.0 - beyond_bid) / m.mid) * 1e4


def take(wanted: np.ndarray, m: Market, delay: float, order: str = "10k") -> Taken:
    """
    Holds ``wanted`` (between -1 and 1, NaN = no change) with market orders that arrive ``delay`` seconds later.

    A change waits while the book is not good. Everything is closed at the last good book of the day.
    """
    position = executed(wanted, m, delay)
    change = np.diff(position, prepend=0.0)
    at = np.flatnonzero(change)
    if not len(at):
        return Taken(0.0, 0.0, 0.0, 0.0, np.nan)
    buying, selling = crossing(m, order)
    paid = np.where(change[at] > 0, buying[at], selling[at]) * np.abs(change[at])  # NaN: the book was too thin for the order
    waiting = np.where(change[at] > 0, m.ask_size[at], m.bid_size[at]) * (1.0 if m.kind == "inverse" else m.mid[at])
    gross = position[at[:-1]] @ (m.mid[at[1:]] / m.mid[at[:-1]] - 1.0) * 1e4
    return Taken(float(gross), float(paid.sum()), float(np.abs(change[at]).sum()), float((position != 0).mean()), float(np.median(waiting)))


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


# --------------------------------------------------------------------- resting orders


FILLS = ("front", "middle", "back", "through")


def rest(rows: np.ndarray, side: np.ndarray, m: Market, life: float, delay: float = 0.1,
         after: Sequence[float] = (1, 5, 60)) -> pd.DataFrame:
    """
    Limit orders at the best price of their own side, one per row, cancelled ``life`` seconds after they arrive.

    ``side`` is 1 for a buy order and -1 for a sell order. The order arrives ``delay`` seconds after the decision with
    the price that was best at the decision. If that price would trade at once, the exchange refuses it (post only).
    The public data have no queue, so there are four answers to the question when an order is filled:

        front    by the first market order that reaches its price: the best case
        middle   an estimate: what leaves the queue without a trade leaves evenly from before and behind the order
        back     when the trades at its price are more than what waited there when it arrived: nobody ahead cancels
        through  only when a trade went beyond its price, or the other side of the book came to it: the worst case

    One row per order: ``known``, ``refused``, for each answer the step of the fill (-1 without one), and the profit in basis
    points against the mid-price at the arrival (``half``: what the order hoped to earn) and ``after`` seconds
    after the fill (``front_5`` and so on, before fees; NaN without a fill or without a later price). Sum up with ``made``.
    """
    rows, side, size = np.asarray(rows, dtype=int), np.asarray(side), len(m.mid)
    d, n = steps(delay), steps(life)
    arrive = np.minimum(rows + d, size - 1)
    known = (rows + d + n < size) & m.good[rows] & m.good[arrive]
    price = np.where(side > 0, m.bid[rows], m.ask[rows])
    with np.errstate(invalid="ignore"):
        refused = np.where(side > 0, m.ask[arrive] <= price, m.bid[arrive] >= price)
    out = pd.DataFrame({"row": rows, "side": side, "price": price, "known": known, "refused": refused,
                        "half": np.where(known, side * (m.mid[arrive] - price) / price * 1e4, np.nan)})
    filled = {name: np.full(len(rows), -1) for name in FILLS}
    for sign in (1, -1):
        own = np.flatnonzero(known & ~refused & (side == sign))
        if len(own):
            for name, step in _queue(sign, arrive[own], price[own], m, n).items():
                filled[name][own] = step
    for name in FILLS:
        out[name] = filled[name]
    for name in FILLS:
        for h in after:
            end = np.minimum(filled[name] + steps(h), size - 1)
            there = (filled[name] >= 0) & (filled[name] + steps(h) < size) & m.good[end]
            out[f"{name}_{h}"] = np.where(there, side * (m.mid[end] - price) / price * 1e4, np.nan)
    return out


def _queue(sign: int, arrive: np.ndarray, price: np.ndarray, m: Market, n: int) -> Dict[str, np.ndarray]:
    """
    Follows the queue of all orders of one side step by step for ``n`` steps; the step of the fill under each rule.

    ``ahead`` is what waits before the order: for ``back`` only trades shorten it, for ``middle`` also a fair share of the
    cancellations. While a better price exists the queue at the order's price is not seen, and it is infinite until it is.
    """
    extreme, volume = ("sell_low", "sell") if sign > 0 else ("buy_high", "buy")
    reached, traded = m.table[extreme].to_numpy(float), m.table[volume].to_numpy(float)
    own, shown, other = (m.bid, m.bid_size, m.ask) if sign > 0 else (m.ask, m.ask_size, m.bid)

    def seen(k: np.ndarray) -> np.ndarray:
        """Size at the order's price in the book of step k: zero when the best price is worse, NaN when it is better."""
        gap = sign * (own[k] - price)
        return np.where(gap == 0, shown[k], np.where(gap < 0, 0.0, np.nan))

    queue = seen(arrive)
    ahead = {"middle": np.where(np.isnan(queue), np.inf, queue), "back": np.where(np.isnan(queue), np.inf, queue)}
    step = {name: np.full(len(arrive), -1) for name in FILLS}
    for j in range(1, n + 1):
        k = arrive + j
        with np.errstate(invalid="ignore"):
            touch = sign * (reached[k] - price) <= 0
            beyond = (sign * (reached[k] - price) < 0) | (sign * (other[k] - price) <= 0)
        sold = np.where(touch, traded[k], 0.0)
        now = {"front": touch | beyond, "through": beyond, **{name: (touch & (sold > ahead[name])) | beyond for name in ahead}}
        for name, happened in now.items():
            step[name] = np.where(happened & (step[name] < 0), k, step[name])
        after = seen(k)
        with np.errstate(invalid="ignore", divide="ignore"):
            stayed = np.clip(after / np.maximum(queue - sold, 1e-12), 0.0, 1.0)  # below 1: something left without a trade
        for name in ahead:
            left = np.maximum(ahead[name] - sold, 0.0)
            share = np.where(np.isfinite(stayed) & np.isfinite(left), stayed, 1.0) if name == "middle" else 1.0
            ahead[name] = np.where(np.isnan(after), left, np.minimum(left * share, after))  # never more than what is shown
        queue = np.where(np.isnan(after), np.maximum(queue - sold, 0.0), after)
    return step


def made(out: pd.DataFrame, after: float) -> pd.DataFrame:
    """
    What the orders of ``rest`` earned ``after`` seconds after the fill, before fees, one row per rule.

    ``per_order`` counts orders that were refused or never filled as zero. Compare strategies by it: an order that is seldom filled
    can look better per fill and earn less.
    """
    sent = out[out["known"]]
    rows = {name: {"filled": (sent[name] >= 0).mean(), "per_fill": sent[f"{name}_{after}"].mean(),
                   "per_order": sent[f"{name}_{after}"].where(sent[name] >= 0, 0.0).mean()} for name in FILLS}
    return pd.DataFrame(rows).T
