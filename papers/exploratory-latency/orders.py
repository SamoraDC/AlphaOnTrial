"""
The two strategies of the paper on one day of one Bybit contract: when they send an order, and what a delay does to it.

Rows are steps of 0.1 s of ``arena.Market``. The paper decides only at trigger events: a millisecond in which one of nine
markets traded more than 9,500 dollars. We use three of the nine, which made 62% of the triggers (Table 3), so ten of the
paper's triggers are six of ours. An order is of the smallest size: it meets the best price and nothing else.

A decision is made at the instant of its trigger and uses nothing later. The authors look at the last book that they have
received: for a trigger inside step k that is the book of row k - 1. It makes the signal together with the trades of Binance up
to the trigger, and its price is the one that a naive backtest pays. The real order arrives some milliseconds later, between
the books k - 1 and k. We see only those two and the later ones, so an order meets the book of row k at best (0 to 0.1 s after
the trigger) and with a delay of d steps the book of row k + d (at least d steps after it).
"""

import numpy as np
import pandas as pd

from paperlab import arena, books, sources, tapes

TRIGGER = 9500.0  # dollars within a millisecond (Algorithm 1)
HORIZON = 6  # triggers until the later price is read: 10 in the paper, times 0.62
LONGEST = 5000.0  # ms: the longest horizon in Table 4 is 5.00 s
ILLIQUID = 3.5  # basis points from the best price to the average price of 400,000 dollars (section 7.1)
CHEAPER, JUMP = 2.5, 1.5  # basis points: gap between the exchanges, and what Binance moved in 0.5 s (section 7.1)
TRAVEL = 35.0  # ms from Tokyo to Singapore, half of the round trip that Amazon measures between its two regions
DELAYS = (0.0, 0.1, 0.2, 0.5, 1.0)
RULES = ("imbalance", "lead-lag")


def triggers(tapes_of_binance: list, own: pd.DataFrame, travel: float = TRAVEL) -> np.ndarray:
    """Milliseconds after midnight at which a trigger was known next to Bybit, each once and in order."""
    found = [np.floor(own["time"].to_numpy())[large(own["time"], own["size"])]]
    found += [np.floor(t["time"].to_numpy())[large(t["time"], t["size"] * t["last"])] + travel for t in tapes_of_binance]
    return np.unique(np.concatenate(found))


def sending(m: arena.Market) -> np.ndarray:
    """The instant at which the book of each row was sent, ms after midnight."""
    return 100.0 * np.arange(len(m.mid)) + arena.phase(m)


def large(time: pd.Series, dollars: pd.Series) -> np.ndarray:
    """Marks the first order of every millisecond in which more than the threshold was traded."""
    ms = np.floor(time.to_numpy())
    starts = np.r_[True, np.diff(ms) != 0]
    total = np.add.reduceat(dollars.to_numpy(float), np.flatnonzero(starts)) if len(ms) else np.array([])
    out = np.zeros(len(ms), bool)
    out[np.flatnonzero(starts)[total > TRIGGER]] = True
    return out


def one_sided(m: arena.Market, order: str = "400k") -> np.ndarray:
    """
    Strategy 1 as a number: basis points that an order would walk through the thin side while the best price of the
    other side holds all of it. Positive when the bid is the thick side; zero when neither or both are.
    """
    bid, ask = m.table[f"bid_{order}"].to_numpy(float), m.table[f"ask_{order}"].to_numpy(float)
    return np.where(bid == 0, np.nan_to_num(ask), 0.0) - np.where(ask == 0, np.nan_to_num(bid), 0.0)


def apart(m: arena.Market, tape: pd.DataFrame, time: np.ndarray, row: np.ndarray, travel: float = TRAVEL) -> tuple:
    """
    Bybit's price in the books of ``row`` against Binance's last price at the instants ``time``, less the median of this gap over
    ten minutes, and Binance's move in the 0.5 s before; basis points.
    """
    known, last = tape["time"].to_numpy() + travel, np.append(np.nan, tape["last"].to_numpy())

    def binance(at: np.ndarray) -> np.ndarray:
        return last[np.searchsorted(known, at, side="right")]

    with np.errstate(invalid="ignore", divide="ignore"):
        micro = (m.ask * m.ask_size + m.bid * m.bid_size) / (m.ask_size + m.bid_size)  # as defined in section 4
        micro = np.append(np.where(m.good, micro, np.nan), np.nan)  # row -1: no book yet
        clock = np.arange(500.0, 100.0 * len(m.mid) + 1.0, 500.0)  # the median is updated every 0.5 s
        gaps = (micro[np.searchsorted(sending(m), clock, side="right") - 1] / binance(clock) - 1.0) * 1e4
        usual = np.append(pd.Series(gaps).rolling(1200, min_periods=600).median().ffill(), np.nan)
        gap = (micro[row] / binance(time) - 1.0) * 1e4
        jump = (binance(time) / binance(time - 500.0) - 1.0) * 1e4
    return gap - usual[np.searchsorted(clock, time, side="right") - 1], jump


def alternate(signal: np.ndarray) -> tuple:
    """Places and sides of the orders: a buy only after a sell and the other way round, so the first of each run."""
    at = np.flatnonzero(signal)
    side = np.sign(signal[at]).astype(int)
    first = np.r_[True, np.diff(side) != 0] if len(at) else np.array([], bool)
    return at[first], side[first]


def later_time(time: np.ndarray, horizon: int = HORIZON) -> np.ndarray:
    """For each trigger the instant at which ``horizon`` further ones have come, at most five seconds later."""
    return np.minimum(np.append(time, np.full(horizon, np.inf))[horizon:], time + LONGEST)


def outcome(rows: np.ndarray, side: np.ndarray, until: np.ndarray, m: arena.Market, delay: float, seen: int = 1) -> pd.DataFrame:
    """
    Each order at the price it saw, ``seen`` steps before the row of its trigger, and at the price that it meets.

    ``naive``   equation 7: the same side of the book at ``until`` against the best price at the decision, basis points
    ``market``  the same against the price that a market order gets when it arrives, zero if that is after ``until``
    ``slip``    equation 5 in basis points: negative when the price got worse on the way
    ``missed``  an order with the price it saw as its limit is not filled
    Missing where the book is not known.
    """
    look, arrive = rows - seen, rows + arena.steps(delay)
    end = np.maximum(until, look)
    inside = (np.maximum(end, arrive) < len(m.mid)) & (look >= 0)
    look, arrive, end = (np.where(inside, k, 0) for k in (look, arrive, end))
    ok = inside & m.good[look] & m.good[arrive] & m.good[end] & m.good[np.maximum(end, arrive)]
    saw, met, price, final = (np.where(side > 0, m.ask[k], m.bid[k]) for k in (look, arrive, end, np.maximum(end, arrive)))
    out = {"naive": gain(side, saw, price), "market": gain(side, met, final), "slip": -gain(side, saw, met)}
    out = {name: np.where(ok, value, np.nan) for name, value in out.items()}
    return pd.DataFrame({**out, "missed": np.where(ok, out["slip"] < 0, np.nan)})


def gain(side: np.ndarray, start: np.ndarray, end: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(side > 0, end / start - 1.0, start / end - 1.0) * 1e4


def turned(rows: np.ndarray, side: np.ndarray, m: arena.Market) -> np.ndarray:
    """
    From each order to the next one, both at the best prices of the books in ``rows``: the realised gain of section 7.2 in basis
    points. Missing for the last order of the day.
    """
    price = np.where(side > 0, m.ask[rows], m.bid[rows])
    price = np.where(m.good[rows], price, np.nan)
    return np.append(side[:-1] * (price[1:] / price[:-1] - 1.0) * 1e4, np.nan) if len(rows) else np.array([])


def positions(rows: np.ndarray, side: np.ndarray, m: arena.Market, delay: float) -> pd.DataFrame:
    """
    The strategy as a trader runs it: always long or short 10,000 dollars, turned round at each order, closed at night.

    One row per position: the step in which it ends, the gain at mid-prices and what the two market orders paid against the
    mid-price while walking through the book, in basis points. An order waits while the book is not good.
    """
    good = np.flatnonzero(m.good)
    at = np.searchsorted(good, rows + arena.steps(delay))
    known = at < len(good) - 1
    turn, side = good[at[known]], side[known]
    last = np.r_[turn[1:] != turn[:-1], True] if len(turn) else np.array([], bool)  # two orders for the same book: the later one
    turn, side = turn[last], side[last]
    changed = np.r_[True, np.diff(side) != 0] if len(turn) else np.array([], bool)
    turn, side = turn[changed], side[changed]
    if not len(turn):
        return pd.DataFrame({"end": np.array([], int), "mid": np.array([]), "paid": np.array([])})
    end = np.r_[turn[1:], good[-1]]
    buying, selling = arena.crossing(m, "10k")
    paid = np.where(side > 0, buying[turn] + selling[end], selling[turn] + buying[end])
    return pd.DataFrame({"end": end, "mid": side * (m.mid[end] / m.mid[turn] - 1.0) * 1e4, "paid": paid})


def signals(m: arena.Market, travel: float = TRAVEL, horizon: int = HORIZON, seen: int = 1, read: int = 0) -> pd.DataFrame:
    """
    One row per trigger: ``time`` (ms), ``row`` of the first book sent after it, ``until``, the row of the later price, and
    the two signals of the paper. ``read`` = 1 takes the last book before the later instant instead of the first one after it.
    """
    day = f"{m.day:%Y-%m-%d}"
    futures, spot = tapes.read("BTCUSDT", day), tapes.read("BTCUSDT", day, "spot")
    time, sent_at = triggers([futures, spot], books.read("orders", m.symbol, day, m.kind), travel), sending(m)
    row, until = np.searchsorted(sent_at, time), np.searchsorted(sent_at, later_time(time, horizon)) - read
    there = (row >= 1) & (row < len(m.mid))
    time, row, until = time[there], row[there], until[there]
    now = m.good[row] & m.good[row - seen]
    thick, (away, jump) = one_sided(m)[row - seen], apart(m, futures, time, row - seen, travel)
    with np.errstate(invalid="ignore"):
        cheap, dear = (away <= -CHEAPER) & (jump >= JUMP), (away >= CHEAPER) & (jump <= -JUMP)
    return pd.DataFrame({"time": time, "row": row, "until": until,
                         "imbalance": np.where(now & (np.abs(thick) > ILLIQUID), np.sign(thick), 0),
                         "lead-lag": np.where(now, cheap.astype(int) - dear.astype(int), 0)})


def sent(symbol: str, day: str, kind: str, seen: int = 1, **options) -> pd.DataFrame:
    """One row per order of both strategies: its step, its side and its outcome for each delay."""
    m = arena.market(symbol, day, kind)
    found, out = signals(m, seen=seen, **options), []
    for rule in RULES:
        at, side = alternate(found[rule].to_numpy())
        rows, until = found["row"].to_numpy()[at], found["until"].to_numpy()[at]
        frame = pd.DataFrame({"rule": rule, "row": rows, "side": side, "trip": turned(rows - seen, side, m),
                              "trip_next": turned(rows, side, m)})
        for d in DELAYS:
            frame = frame.join(outcome(rows, side, until, m, d, seen).add_suffix(f"_{d}"))
        out.append(frame)
    return pd.concat(out, ignore_index=True)


def held(symbol: str, day: str, kind: str) -> pd.DataFrame:
    """One row per position of both strategies and each delay."""
    m = arena.market(symbol, day, kind)
    found, out = signals(m), []
    for rule in RULES:
        at, side = alternate(found[rule].to_numpy())
        out += [positions(found["row"].to_numpy()[at], side, m, d).assign(rule=rule, delay=d) for d in DELAYS]
    return pd.concat(out, ignore_index=True)


def probes(symbol: str, day: str, kind: str, delay: float = 0.1) -> pd.DataFrame:
    """
    The experiment of the paper: a buy and a sell order at every trigger. One row per minute with the sums for the failure rate
    by the sign of the later return, and for the slope of slippage on the later return; ``triggers`` counts them, ``seconds``
    adds up the time from each to its later price.
    """
    m = arena.market(symbol, day, kind)
    found = signals(m)
    rows, until, minute = found["row"].to_numpy(), found["until"].to_numpy(), (found["time"].to_numpy() // 60_000).astype(int)
    seconds = (later_time(found["time"].to_numpy()) - found["time"].to_numpy()) / 1000.0
    f = pd.concat([outcome(rows, np.full(len(rows), s), until, m, delay).assign(minute=minute, triggers=0.5, seconds=seconds / 2)
                   for s in (1, -1)]).dropna()
    f = f.assign(n=1, up=f["naive"] > 0, xx=f["naive"] ** 2, xy=f["naive"] * f["slip"], yy=f["slip"] ** 2)
    f = f.assign(missed_up=f["missed"] * f["up"])
    names = ["n", "triggers", "seconds", "naive", "slip", "missed", "up", "missed_up", "xx", "xy", "yy"]
    return f.groupby("minute")[names].sum().reset_index()


def lag(m: arena.Market) -> np.ndarray:
    """
    Strategy 2 as a number for the shared yardstick, on any contract and at every step: how far Bybit is behind Binance
    against the usual gap, in basis points, when Binance moved that way in the last 0.5 s; zero otherwise.
    """
    symbol = {"BTCUSD": "BTCUSDT"}.get(m.symbol, m.symbol)
    away, jump = apart(m, tapes.read(symbol, f"{m.day:%Y-%m-%d}"), sending(m), np.arange(len(m.mid)))
    with np.errstate(invalid="ignore"):
        return np.where(away * jump < 0, -away, np.where(np.isfinite(away * jump), 0.0, np.nan))


def kept(slug: str, name: str, symbol: str, stamp: str, kind: str, options: dict) -> pd.DataFrame:
    """The table of ``sent``, ``held`` or ``probes`` for one day, made once and kept."""
    work, label = {"sent": sent, "held": held, "probes": probes}[name], "".join(f"-{key}{value:g}" for key, value in options.items())

    def make() -> pd.DataFrame:
        return work(symbol, stamp, kind, **options)

    return sources.cached(f"{slug}-{name}{label}-{kind}-{symbol}-{stamp}", make)
