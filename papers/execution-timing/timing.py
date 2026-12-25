"""
The rule of Stoikov and Waeber: when to sell (or buy) one lot within a minute, from the imbalance of the two best queues.

The imbalance is the share of the waiting size that is on the bid, in 20 buckets. A seller wants it low: then the price is about to fall
and they are just in time. A dynamic program decides for every moment left whether to trade now or to wait for a better imbalance. A buyer sees
the mirror image (the share on the ask), so one table of transitions, learned from both sides, serves both and cannot follow a trend.

``learned`` counts the transitions in the first hours of a contract and day, ``tried`` applies the rule to the rest of the day.
"""

import warnings
from typing import Dict, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import arena, sources
from paperlab.arena import DELAYS, Market

LATE = (*DELAYS, 2.0)  # seconds: from 2 s on the authors see no advantage (slide 28)
STATES = 20  # slide 18
STEP = 0.5  # seconds between two decisions of the dynamic program: 120 in a minute (slide 18)
WINDOW = 60.0  # seconds (slide 23)
WAIT = 50  # steps that an order may wait for a good book; a window without one is dropped
OWNER = (10, 60)  # seconds after which we ask what the owner of the resting order has
FEWEST = 180  # windows of a day


# ------------------------------------------------------------------------- the rule


def bucket(share: np.ndarray) -> np.ndarray:
    """0 to 19, and -1 where the share is not known."""
    known = np.isfinite(share)
    return np.where(known, np.minimum(np.where(known, share, 0.0) * STATES, STATES - 1).astype(int), -1)


def transitions(states: np.ndarray, ahead: int) -> np.ndarray:
    """How often one bucket followed another ``ahead`` rows later. A buyer sees the mirror image, which is counted as well."""
    now, later = states[:-ahead], states[ahead:]
    both = (now >= 0) & (later >= 0)
    count = np.bincount(now[both] * STATES + later[both], minlength=STATES**2).reshape(STATES, STATES).astype(float)
    return count + count[::-1, ::-1]


def chances(count: np.ndarray) -> np.ndarray:
    """Transition matrix; a bucket that never occurred stays where it is."""
    total = count.sum(axis=1, keepdims=True)
    return np.where(total > 0, count / np.maximum(total, 1.0), np.eye(STATES))


def region(chance: np.ndarray, cost: np.ndarray, moves: int) -> np.ndarray:
    """
    Trade (True) or wait, for each of ``moves`` + 1 decisions and each bucket: Bellman's recursion of slide 21 for a minimum.

    ``cost`` is what a trade decided in this bucket is worth: its own imbalance, or the one expected when the order arrives.
    """
    trade, value = np.ones((moves + 1, STATES), bool), cost
    for k in range(moves - 1, -1, -1):
        wait = chance @ value
        trade[k] = cost <= wait
        value = np.minimum(cost, wait)
    return trade


def middle() -> np.ndarray:
    return (np.arange(STATES) + 0.5) / STATES


def regions(counts: Dict[float, np.ndarray]) -> Dict[float, np.ndarray]:
    """The table of the rule for each delay. ``counts`` holds the transitions over 0.5 s (key 0) and over each delay."""
    chance, last = chances(counts[0.0]), arena.steps(WINDOW) // arena.steps(STEP)
    out = {0.0: region(chance, middle(), last)}
    for delay in LATE[1:]:
        out[delay] = region(chance, chances(counts[delay]) @ middle(), int((WINDOW - delay) / STEP + 1e-9))
    return out


def chosen(states: np.ndarray, starts: np.ndarray, table: np.ndarray, delay: float) -> np.ndarray:
    """
    Steps after the start of each window at which an order meets the book.

    The rule looks at every row and sends the order in the first one that lies in the trade region. Without one it trades at the end.
    """
    last, d = arena.steps(WINDOW), arena.steps(delay)
    asked = np.arange(last - d + 1)
    seen = states[starts[:, None] + asked[None, :]]
    now = table[np.minimum(asked // arena.steps(STEP), len(table) - 1)][asked[None, :], seen] & (seen >= 0)
    return np.where(now.any(axis=1), now.argmax(axis=1) + d, last)


# ---------------------------------------------------------------------- one contract and day


def split(m: Market, hours: float, gap: float) -> Tuple[slice, np.ndarray]:
    """The first ``hours`` with a book, for learning, and the starts of the minutes that begin ``gap`` seconds later."""
    good = np.flatnonzero(m.good)
    first = good[0] if len(good) else len(m.good)
    end = min(first + arena.steps(hours * 3600), len(m.good))
    length = arena.steps(WINDOW)
    starts = np.arange(end + arena.steps(gap), len(m.good) - length - arena.steps(OWNER[-1]) - WAIT, length)
    return slice(first, end), starts


def share(m: Market) -> np.ndarray:
    """Share of the waiting size that is on the bid."""
    return np.where(m.good, (arena.imbalance(m) + 1.0) / 2.0, np.nan)


def learned(slug: str, symbol: str, stamp: str, hours: float, gap: float) -> Dict[float, np.ndarray]:
    def make() -> pd.DataFrame:
        m = arena.market(symbol, stamp)
        states = bucket(share(m)[split(m, hours, gap)[0]])
        return pd.DataFrame({f"{key}": transitions(states, arena.steps(key or STEP)).ravel() for key in LATE})

    kept = sources.cached(f"{slug}-learned-{symbol}-{stamp}", make)
    return {key: kept[f"{key}"].to_numpy().reshape(STATES, STATES) for key in LATE}


def tried(slug: str, symbol: str, stamp: str, hours: float, gap: float, old: Optional[np.ndarray]) -> pd.Series:
    """All numbers of a contract and day. ``old`` is the table learned on the sampled day before, None on the first one."""
    counts = learned(slug, symbol, stamp, hours, gap)

    def make() -> pd.DataFrame:
        return pd.DataFrame([evaluate(arena.market(symbol, stamp), regions(counts), old, hours, gap)])

    return sources.cached(f"{slug}-tried-{symbol}-{stamp}", make).iloc[0]


def evaluate(m: Market, tables: Dict[float, np.ndarray], old: Optional[np.ndarray], hours: float, gap: float) -> Dict[str, float]:
    """
    Savings against an order at the end of the minute, in basis points of the mid-price at its start; positive is good for the trader.
    Over both sides together it makes no difference whether that order comes at the end or at any other fixed moment, except for the spread.

        best_D, mid_D, book_D   at the best price, at mid-prices, and for 10,000 dollars through the book, for an order D seconds late
        ..._sell, ..._buy       each side alone (without it: their average)
        adjusted_D              the rule that knows its delay (best price)
        old_D                   the rule learned on the sampled day before (best price)
        sold                    imbalance at the sale (no delay); a buyer's is mirrored. Over both sides it is 0.5 at any fixed moment
        placebo                 the rule looks at the imbalance of half a test period later or earlier (no delay, best price)
        owner_H                 what the owner of the order that the rule hits (0.1 s late) has H seconds later, before fees
        usual_H                 the same for the owner of the order that is hit at the end of the minute, whatever the book shows
        room, usual_room        dollars at the best price that these two orders met, median
        wait_F, both_F          a limit order first, then the market at the end, or as soon as the rule says so; F: rule for the fill
        filled_wait_F, ...      share of lots that the limit order traded
    """
    learn, starts = split(m, hours, gap)
    rows, size = np.arange(len(m.good)), len(m.good)
    ready = np.minimum.accumulate(np.where(m.good, rows, size)[::-1])[::-1]  # the next good book
    length = arena.steps(WINDOW)
    keep = m.good[starts] & (ready[starts + length] - starts - length <= WAIT)
    starts = starts[keep]
    if len(starts) < FEWEST:
        return {"windows": float(len(starts))}
    base, end = m.mid[starts], ready[starts + length]
    beyond = {"sell": m.table["bid_10k"].to_numpy(float) / 1e4, "buy": m.table["ask_10k"].to_numpy(float) / 1e4}
    prices = {"sell": {"best": m.bid, "mid": m.mid, "book": m.bid * (1.0 - beyond["sell"])},
              "buy": {"best": m.ask, "mid": m.mid, "book": m.ask * (1.0 + beyond["buy"])}}
    x = share(m)
    states = {"sell": bucket(x), "buy": bucket(1.0 - x)}
    sign = {"sell": 1.0, "buy": -1.0}
    out: Dict[str, float] = {"windows": float(len(starts)), "step_bp": arena.tick(m) / np.nanmean(m.mid[learn]) * 1e4,
                             "spread_bp": float(np.mean((m.ask[end] - m.bid[end]) / base) * 1e4)}

    def both(name: str, sides: Dict[str, np.ndarray], apart: bool = False) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)  # a mean of nothing is missing
            means = {side: float(np.nanmean(values)) for side, values in sides.items()}
        out[name] = (means["sell"] + means["buy"]) / 2.0
        if apart:
            out.update({f"{name}_{side}": value for side, value in means.items()})

    def met(table: np.ndarray, delay: float, seen: Dict[str, np.ndarray] = states) -> Dict[str, np.ndarray]:
        return {side: np.minimum(ready[starts + chosen(seen[side], starts, table, delay)], end) for side in sign}

    def saved(at: Dict[str, np.ndarray], price: str) -> Dict[str, np.ndarray]:
        return {side: sign[side] * (prices[side][price][at[side]] - prices[side][price][end]) / base * 1e4 for side in sign}

    for delay in LATE:
        at = met(tables[0.0], delay)
        for price in ("best", "mid", "book"):
            both(f"{price}_{delay}", saved(at, price), apart=True)
        if delay:
            both(f"adjusted_{delay}", saved(met(tables[delay], delay), "best"))
        if old is not None:
            both(f"old_{delay}", saved(met(old, delay), "best"))
        if delay == 0.0:
            out["deviation"] = float(np.std(np.concatenate(list(saved(at, "best").values()))))
            both("seconds", {side: (at[side] - starts) / arena.SECOND for side in sign})
            both("sold", {side: np.where(states[side][at[side]] >= 0, x[at[side]] if side == "sell" else 1.0 - x[at[side]], np.nan) for side in sign})
            both("last_second", {side: at[side] - starts >= length - arena.SECOND for side in sign})
    away = {side: np.append(own[:starts[0]], np.roll(own[starts[0]:], (size - starts[0]) // 2)) for side, own in states.items()}
    both("placebo", saved(met(tables[0.0], 0.0, away), "best"))

    first = met(tables[0.0], 0.1)
    for h in OWNER:
        for name, at in (("owner", first), ("usual", {side: end for side in sign})):
            later = {side: at[side] + arena.steps(h) for side in sign}
            both(f"{name}_{h}", {side: np.where(m.good[later[side]], sign[side] * (m.mid[later[side]] - prices[side]["best"][at[side]])
                                                / base * 1e4, np.nan) for side in sign})

    shown = {"sell": m.bid_size * m.bid, "buy": m.ask_size * m.ask}
    out["room"] = float(np.median(np.concatenate([shown[side][first[side]] for side in sign])))
    out["usual_room"] = float(np.median(np.concatenate([shown[side][end] for side in sign])))

    for rule in arena.FILLS:
        parts: Dict[str, Dict[str, np.ndarray]] = {name: {} for name in ("wait", "both", "filled_wait", "filled_both")}
        for side in sign:
            quote = resting(m, starts, side)
            limit = (m.ask if side == "sell" else m.bid)[starts]
            final = prices[side]["book"][end]
            for name, until in (("wait", end), ("both", first[side])):
                filled = (quote[rule].to_numpy() >= 0) & (quote[rule].to_numpy() <= until)
                got = np.where(filled, limit, prices[side]["book"][until])
                parts[name][side] = sign[side] * (got - final) / base * 1e4
                parts[f"filled_{name}"][side] = filled.astype(float)
        for name, sides in parts.items():
            both(f"{name}_{rule}", sides)
    return out


def resting(m: Market, starts: np.ndarray, side: str) -> pd.DataFrame:
    """Limit orders at the best price of the own side, sent at the start of the minute and alive until its end."""
    direction = np.full(len(starts), -1 if side == "sell" else 1)
    return arena.rest(starts, direction, m, life=WINDOW - 0.1, delay=0.1, after=())
