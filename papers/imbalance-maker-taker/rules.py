"""
The strategies of the paper on books in steps of 0.1 s: a taker and three makers who follow the imbalance, the basic maker, and the maker
who waits for a reversal. ``day`` runs them on one contract and day and keeps sums for each hour.

A waiting order joins the end of the queue at the best price of its side in the book of step k. It is cancelled when a better price
appears (the paper's rule) and stays when the best price falls behind it, where the next trade fills it. The public data show no
queue, so ``fates`` answers the question when it is filled in the four ways of ``arena.rest``: front, middle, back and through.
"""

from typing import Callable, Dict, List, NamedTuple, Optional, Sequence

import numpy as np
import pandas as pd

from paperlab import arena, books, tapes
from paperlab.sources import cached

HOUR = 36_000  # steps
PATIENCE = HOUR  # an order alone behind the market is followed for so long
SHORT = 24  # steps: orders of shorter runs of the same price are followed step by step, all at once
SMALLEST = -600.0  # logarithm of the smallest share of a queue that can still be written down


class Fate(NamedTuple):
    """For an order that joins the queue in the book of step k: the step in which it is filled or cancelled, and which of the two."""

    end: np.ndarray  # number of steps of the day when nothing happens before midnight
    filled: np.ndarray


def fates(m: arena.Market, sign: int) -> Dict[str, Fate]:
    """``sign`` is 1 for buy orders at the bid and -1 for sell orders at the ask."""
    size = len(m.mid)
    own, shown, other = (m.bid, m.bid_size, m.ask) if sign > 0 else (m.ask, m.ask_size, m.bid)
    extreme, volume = ("sell_low", "sell") if sign > 0 else ("buy_high", "buy")
    reached, traded = m.table[extreme].to_numpy(float), m.table[volume].to_numpy(float)
    start = np.flatnonzero(np.append(True, own[1:] != own[:-1]))  # runs of steps with the same best price
    run = np.repeat(np.arange(len(start)), np.diff(np.append(start, size)))
    after = np.append(start[1:], size)  # first step with another price
    price = own[start]

    # Every run gets its steps and the step after it, in which its orders can still be filled before the price moves.
    place = np.arange(size) + run  # where step k stands in this longer list
    here = np.repeat(np.arange(len(start)), after - start + 1)
    step = np.arange(size + len(start)) - here
    known = step < size
    step = np.minimum(step, size - 1)
    first = np.append(True, here[1:] != here[:-1])
    with np.errstate(invalid="ignore"):
        touch = known & ~first & (sign * (reached[step] - price[here]) <= 0)
        beyond = known & ~first & ((touch & (sign * (reached[step] - price[here]) < 0)) | (sign * (other[step] - price[here]) <= 0))
    sold = np.where(touch, traded[step], 0.0)
    last = after + np.arange(len(start))  # place of the step after the run

    def next_true(flag: np.ndarray) -> np.ndarray:
        """For each step, the place of the first ``flag`` after it."""
        where = np.append(np.flatnonzero(flag), len(flag) + size)
        return where[np.searchsorted(where, place, side="right")]

    through = next_true(beyond)
    total = np.cumsum(sold)
    gone = np.searchsorted(total, total[place] + shown, side="right")  # trades exceed what was shown at step k
    gone = np.minimum.accumulate(gone[::-1])[::-1]  # and never more waits ahead than what is shown later
    found = {"front": np.minimum(next_true(touch), through), "middle": np.minimum(_middle(shown, sold, place, start, after), through),
             "back": np.minimum(gone, through), "through": through}
    lonely, lonely_filled = _alone(sign, own, other, reached, price, after)
    out = {}
    for name, where in found.items():
        inside = where <= last[run]
        end = np.where(inside, step[np.minimum(where, len(step) - 1)], lonely[run])
        out[name] = Fate(end, np.where(inside, True, lonely_filled[run]))
    return out


def _middle(shown: np.ndarray, sold: np.ndarray, place: np.ndarray, start: np.ndarray, after: np.ndarray) -> np.ndarray:
    """
    What leaves the queue without a trade leaves evenly from before and behind the order; the place of the fill.

    What is ahead of an order follows a' = (a - sold) * stayed, where ``stayed`` depends on the book alone. Divided by the product C of all
    ``stayed`` since the run began, it falls by sold / C in each step, so one sorted sum answers for all orders of a run.
    """
    out, slow = np.full(len(shown), len(sold) + len(shown)), np.zeros(len(shown), dtype=bool)
    traded = np.append(sold[place], 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        stayed = np.clip(shown[1:] / np.maximum(shown[:-1] - traded[1:-1], 1e-12), 0.0, 1.0)
        shrink = np.append(0.0, np.log(stayed))
    for first, end in zip(start.tolist(), after.tolist()):
        if end - first <= SHORT:
            slow[first:end] = True
            continue
        shrunk = np.cumsum(shrink[first:end])
        shrunk -= shrunk[0]
        if not shrunk[-1] > SMALLEST:
            slow[first:end] = True
            continue
        scale = np.exp(-shrunk)
        fallen = np.append(0.0, np.cumsum(sold[place[first] + 1:place[end - 1] + 2] * scale))
        hit = np.searchsorted(fallen, fallen[:-1] + shown[first:end] * scale, side="right")
        out[first:end] = np.where(hit <= end - first, place[first] + hit, len(sold) + len(shown))
    alive = np.flatnonzero(slow)
    last = np.repeat(place[after - 1] + 1, after - start)
    ahead, at = shown[alive], place[alive]
    while len(alive):
        at = at + 1
        hit = sold[at] > ahead
        out[alive[hit]] = at[hit]
        go = ~hit & (at < last[alive])
        alive, ahead, at = alive[go], ahead[go], at[go]
        k = alive + (at - place[alive])
        with np.errstate(invalid="ignore", divide="ignore"):
            ahead = (ahead - sold[at]) * np.clip(shown[k] / np.maximum(shown[k - 1] - sold[at], 1e-12), 0.0, 1.0)
    return out


def _alone(sign: int, own: np.ndarray, other: np.ndarray, reached: np.ndarray, price: np.ndarray, after: np.ndarray) -> tuple:
    """The end of orders that are still there after their run: cancelled when a better price came, else the next trade fills them."""
    size, end, filled = len(own), np.full(len(price), len(own)), np.zeros(len(price), dtype=bool)
    alive = np.flatnonzero(after < size)
    better = sign * (own[after[alive]] - price[alive]) > 0
    end[alive[better]] = after[alive[better]]
    alive = alive[~better]
    for wait in range(1, PATIENCE):
        k = after[alive] + wait
        alive, k = alive[k < size], k[k < size]
        if not len(alive):
            break
        with np.errstate(invalid="ignore"):
            hit = (sign * (reached[k] - price[alive]) <= 0) | (sign * (other[k] - price[alive]) <= 0)
            done = hit | (sign * (own[k] - price[alive]) > 0)
        end[alive[done]], filled[alive[done]] = k[done], hit[done]
        alive = alive[~done]
    return end, filled


def following(flag: np.ndarray) -> np.ndarray:
    """For each step the first step from it on with ``flag``, or the number of steps; one entry more than ``flag``."""
    where = np.append(np.flatnonzero(flag), len(flag))
    return where[np.searchsorted(where, np.arange(len(flag) + 1))]


def shortened(fate: Fate, unwanted: np.ndarray) -> Fate:
    """Orders that are also cancelled at the first later step with ``unwanted``; a fill in that step comes first."""
    stop = following(unwanted)[1:]
    early = stop < fate.end
    return Fate(np.where(early, stop, fate.end), fate.filled & ~early)


class Trips(NamedTuple):
    """Round trips between the limit prices of two orders."""

    open: np.ndarray  # steps
    close: np.ndarray
    side: np.ndarray
    gain: np.ndarray  # basis points, before fees


def quote(m: arena.Market, buy: Fate, sell: Fate, may_buy: Optional[np.ndarray] = None, may_sell: Optional[np.ndarray] = None,
          late: int = 0) -> Trips:
    """
    The paper's basic maker: without a position one order on each side, with a position only the order that closes it.

    An order that was not used stays in its queue; one that ended is replaced at the best price ``late`` steps later. ``may_buy`` and
    ``may_sell`` tell in which steps a new order may be sent.
    """
    size, good = len(m.mid), m.good
    ready = [following(good if may is None else good & may) for may in (may_buy, may_sell)]
    ready = [np.minimum(np.where(r < size, r + late, size), size).tolist() for r in ready]
    ends = [np.append(f.end, size + 1).tolist() for f in (buy, sell)]
    hits = [np.append(f.filled, False).tolist() for f in (buy, sell)]
    prices = (m.bid.tolist(), m.ask.tolist())
    sent = [ready[0][0], ready[1][0]]  # step in which the live order of each side joined its queue
    end = [ends[0][sent[0]], ends[1][sent[1]]]
    held, entry, since = 0, 0.0, 0
    opened: List[int] = []
    closed: List[int] = []
    sides: List[int] = []
    gains: List[float] = []
    while True:
        now = min(end)
        if now >= size:
            break
        for k, side in ((0, 1), (1, -1)):
            if end[k] != now:
                continue
            if hits[k][sent[k]]:
                paid = prices[k][sent[k]]
                if held == 0:
                    held, entry, since = side, paid, now
                else:
                    opened.append(since)
                    closed.append(now)
                    sides.append(held)
                    gains.append(held * (paid / entry - 1.0) * 1e4)
                    held = 0
            sent[k] = -1
        for k, side in ((0, 1), (1, -1)):
            if held == side:  # no second unit
                sent[k], end[k] = -1, size + 1
            elif sent[k] < 0:
                sent[k] = ready[k][now]
                end[k] = ends[k][sent[k]]
    return Trips(np.array(opened, dtype=int), np.array(closed, dtype=int), np.array(sides, dtype=int), np.array(gains, dtype=float))


def without_limit(m: arena.Market, fate: Fate) -> np.ndarray:
    """One order after the other on one side, whatever is held: the steps in which they joined, as in the experiment of the paper."""
    ready, end, size = following(m.good).tolist(), fate.end.tolist(), len(m.mid)
    sent, k = [], ready[0]
    while k < size:
        sent.append(k)
        k = ready[end[k]] if end[k] < size else size
    return np.array(sent, dtype=int)


# ------------------------------------------------------------------------------ the taker


def leaning(m: arena.Market, threshold: float) -> np.ndarray:
    """1 where the imbalance is above the threshold, -1 where it is below minus the threshold, else 0."""
    signal = np.where(m.good, arena.imbalance(m), np.nan)
    with np.errstate(invalid="ignore"):
        return (signal > threshold).astype(int) - (signal < -threshold).astype(int)


def take(m: arena.Market, threshold: float, delay: float, order: str = "touch", every: float = 0.1) -> Trips:
    """
    The imbalance taker: a signal against the position closes it and opens the opposite one, ``delay`` seconds later.

    Prices are the best ones ("touch", as in the paper) or those of an order of 10,000 dollars that walks through the book ("10k").
    He looks at the book ``every`` so many seconds.
    """
    lean = leaning(m, threshold)
    lean[np.arange(1, len(lean) + 1) % arena.steps(every) != 0] = 0
    strong = np.flatnonzero(lean)
    turn = strong[np.flatnonzero(np.diff(lean[strong], prepend=0))]
    at = following(m.good)[np.minimum(turn + arena.steps(delay), len(lean))]
    turn, at = turn[at < len(lean)], at[at < len(lean)]
    side = lean[turn]
    buying, selling = arena.crossing(m, order)
    price = np.where(side > 0, m.mid[at] * (1.0 + buying[at] / 1e4), m.mid[at] * (1.0 - selling[at] / 1e4))
    return Trips(at[:-1], at[1:], side[:-1], side[:-1] * (price[1:] / price[:-1] - 1.0) * 1e4)


# -------------------------------------------------------------------- waiting for a reversal

SCALES = (1, 10, 50, 300, 3000)  # steps: 0.1 s to 5 minutes, three windows of each, as in the paper
WARM = 3 * SCALES[-1] + 1  # steps before the first forecast of a day


def features(m: arena.Market, sign: int, rows: np.ndarray) -> np.ndarray:
    """
    The paper's four groups of signals for an order of side ``sign`` in each of ``rows`` (all from WARM on), one column each.

    Prices in basis points, positive when the price moved in the direction of the order. Sizes are shares of the average volume per
    step in the hour before, in logarithms, so that a model of one year can be used in another. The cost of an order of 500,000 dollars
    is left out, because the best quotes of Binance do not show it.
    """
    buy, sell, buys, sells = (np.nan_to_num(m.table[name].to_numpy(float)) for name in ("buy", "sell", "buy_orders", "sell_orders"))
    log_mid = np.log(pd.Series(m.mid).ffill().bfill().to_numpy()) * 1e4
    move = np.diff(log_mid, prepend=log_mid[0])
    traded = buy + sell

    def total(x: np.ndarray) -> np.ndarray:
        return np.concatenate([[0.0], np.cumsum(x)])

    sums = [total(x) for x in ((buys, sells, buy, sell) if sign > 0 else (sells, buys, sell, buy))]
    volume, weighted, squared = total(traded), total(traded * (log_mid - log_mid[0])), total(move * np.append(0.0, move[:-1]))
    back = np.maximum(rows + 1 - HOUR, 0)
    usual = (volume[rows + 1] - volume[back]) / (rows + 1 - back) + 1e-12
    out: List[np.ndarray] = []
    price = log_mid[rows] - log_mid[0]
    for n in SCALES:
        high, low = (getattr(pd.Series(log_mid).rolling(n + 1), what)().to_numpy() for what in ("max", "min"))
        largest = pd.Series(traded).rolling(n).max().to_numpy()
        for window in range(3):
            end = rows - window * n
            start = end - n
            with_it, against, bought, sold = (x[end + 1] - x[start + 1] for x in sums)
            amount = bought + sold
            average = np.where(amount > 0, (weighted[end + 1] - weighted[start + 1]) / np.maximum(amount, 1e-12), log_mid[end] - log_mid[0])
            out += [sign * (log_mid[end] - log_mid[start]), high[end] - low[end], sign * (average - price), np.log1p(largest[end] / usual),
                    np.log1p(amount / np.maximum(with_it + against, 1.0) / usual), np.log1p(with_it), np.log1p(against),
                    np.log1p(bought / usual), np.log1p(sold / usual), (squared[end + 1] - squared[start + 1]) / n]
    near, far = (m.bid_size, m.ask_size) if sign > 0 else (m.ask_size, m.bid_size)
    out += [np.log1p(near[rows] / usual), np.log1p(far[rows] / usual)]
    changed = move != 0
    changes = total(changed)
    back = np.maximum(rows + 1 - 6000, 0)
    out.append(np.log1p((rows + 1 - back) / (1.0 + changes[rows + 1] - changes[back])))  # how long a price lasted in ten minutes
    since = np.maximum.accumulate(np.where(changed, np.arange(len(move)), 0))
    out.append(np.log1p(rows - since[rows]))
    ten = np.append(np.zeros(100), log_mid[100:] - log_mid[:-100])  # moves over ten seconds
    first, second = total(ten), total(ten**2)
    for count in (100, 500):
        back = np.maximum(rows + 1 - 100 * count, 0)
        size = rows + 1 - back
        out.append(np.sqrt(np.maximum((second[rows + 1] - second[back]) / size - ((first[rows + 1] - first[back]) / size) ** 2, 0.0)))
    return np.stack(out, axis=1).astype(np.float32)


def fresh(m: arena.Market, sign: int) -> np.ndarray:
    """The steps in which the best price of the side has changed: there the paper's traders had to send a new order."""
    own = m.bid if sign > 0 else m.ask
    rows = np.flatnonzero(np.append(False, own[1:] != own[:-1]) & m.good)
    return rows[rows >= WARM]


def reversed_after(m: arena.Market, sign: int, rows: np.ndarray, fate: Fate) -> np.ndarray:
    """The paper's reversal: the order is filled, and the next change of the best price after the fill is in its favour."""
    own, size = sign * (m.bid if sign > 0 else m.ask), len(m.mid)
    price, at = own[rows], np.minimum(fate.end[rows], size - 1)
    change = np.append(np.flatnonzero(np.append(False, own[1:] != own[:-1])), size - 1)  # first steps of new prices
    later = change[np.minimum(np.searchsorted(change, at, side="right"), len(change) - 1)]
    then = np.where(own[at] == price, own[later], own[at])
    return fate.filled[rows] & (fate.end[rows] < size) & (then > price)


def lessons(m: arena.Market, count: int = 4000) -> pd.DataFrame:
    """About ``count`` orders of each side, evenly spread over a day, with their signals and their outcome, to fit the model."""
    parts = []
    for sign in (1, -1):
        rows = fresh(m, sign)
        rows = rows[:: max(len(rows) // count, 1)]
        table = pd.DataFrame(features(m, sign, rows)).rename(columns=str)
        parts.append(table.assign(reversal=reversed_after(m, sign, rows, fates(m, sign)["middle"])))
    return pd.concat(parts, ignore_index=True)


def logistic(x: np.ndarray, y: np.ndarray, ridge: float = 1.0) -> np.ndarray:
    """Coefficients of a logistic regression, the constant first; ``ridge`` keeps related columns in check."""
    x = np.column_stack([np.ones(len(x)), x])
    penalty, b = np.append(0.0, np.full(x.shape[1] - 1, ridge)), np.zeros(x.shape[1])
    b[0] = np.log(y.mean() / (1.0 - y.mean()))
    for _ in range(50):
        p = 1.0 / (1.0 + np.exp(-(x @ b)))
        step = np.linalg.solve((x * (p * (1.0 - p))[:, None]).T @ x + np.diag(penalty), x.T @ (y - p) - penalty * b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    return b


def model(table: pd.DataFrame, share: float) -> pd.DataFrame:
    """One row per signal: mean, spread and coefficient; the row "limit" has the forecast that only ``share`` of the orders exceed."""
    y, x = table["reversal"].to_numpy(float), table.drop(columns="reversal").to_numpy(float)
    mean, spread = x.mean(axis=0), np.maximum(x.std(axis=0), 1e-9)
    b = logistic(np.clip((x - mean) / spread, -5.0, 5.0), y)
    fitted = pd.DataFrame({"mean": np.append(0.0, mean), "spread": np.append(1.0, spread), "weight": b}, index=["constant", *table.columns[:-1]])
    limit = np.quantile(score(fitted, x), 1.0 - share)
    return pd.concat([fitted, pd.DataFrame({"mean": [y.mean()], "spread": [len(y)], "weight": [limit]}, index=["limit"])])


def score(fitted: pd.DataFrame, x: np.ndarray) -> np.ndarray:
    """Logarithm of the odds of a reversal."""
    mean, spread, weight = (fitted[name].to_numpy()[: x.shape[1] + 1] for name in ("mean", "spread", "weight"))
    return weight[0] + np.clip((x - mean[1:]) / spread[1:], -5.0, 5.0) @ weight[1:]


def expected(m: arena.Market, sign: int, fitted: pd.DataFrame) -> np.ndarray:
    """The steps in which the model expects a reversal in favour of a new order of side ``sign``."""
    rows, out = fresh(m, sign), np.zeros(len(m.mid), dtype=bool)
    out[rows] = score(fitted, features(m, sign, rows)) > fitted.loc["limit", "weight"]
    return out


# ------------------------------------------------------------------------- one contract and day


def binance(symbol: str, day: str, grid: pd.DataFrame) -> arena.Market:
    """Binance's best quotes at the end of every step, and its trades, in the form of the shared books."""
    last = np.full(len(grid), 100)
    table = pd.concat([grid, books.on_grid(tapes.read(symbol, day), last)], axis=1).assign(last=last)
    bid, ask, bid_size, ask_size = (table[name].to_numpy(float) for name in ("bid", "ask", "bid_size", "ask_size"))
    return arena.Market(symbol, pd.Timestamp(day), "linear", bid, ask, bid_size, ask_size, (bid + ask) / 2.0,
                        arena.usable(bid, ask, table["updates"].to_numpy()), table)


def hourly(name: str, trips: Trips) -> Dict[str, np.ndarray]:
    """Sums for each hour in which a round trip began. One without a price, because the book held too little for the order, does not count."""
    trips = Trips(*(values[np.isfinite(trips.gain)] for values in trips))
    hour = trips.open // HOUR
    return {f"{name}_{what}": np.bincount(hour, values, minlength=24) for what, values in
            (("n", np.ones(len(hour))), ("gain", trips.gain), ("held", (trips.close - trips.open) / arena.SECOND))}


def takers(m: arena.Market, threshold: float, delays: Sequence[float], looks: Sequence[float]) -> pd.DataFrame:
    """The imbalance taker by delay and by how often he looks, at the best prices and, where the depth is known, with 10,000 dollars through the book."""
    out: Dict[str, np.ndarray] = {}
    for delay in delays:
        for order in ("touch", "10k") if "bid_10k" in m.table else ("touch",):
            out |= hourly(f"take_{delay:g}_{order}", take(m, threshold, delay, order))
        flat = m._replace(bid=m.mid, ask=m.mid)  # the same trades at mid-prices; the signal needs the sizes only
        out |= hourly(f"take_{delay:g}_mid", take(flat, threshold, delay))
    for every in looks:
        out |= hourly(f"look_{every:g}", take(m, threshold, 0.0, every=every))
    return pd.DataFrame(out).assign(tick_bp=arena.tick(m) / np.nanmean(m.mid) * 1e4)


def makers(m: arena.Market, threshold: float, fitted: Optional[pd.DataFrame]) -> pd.DataFrame:
    """The makers of the paper under the four answers to the question who is filled, and what the single orders were worth."""
    fate = {sign: fates(m, sign) for sign in (1, -1)}
    with np.errstate(invalid="ignore"):
        lean, against = leaning(m, threshold), {sign: sign * arena.imbalance(m) < 0 for sign in (1, -1)}
    turn = {sign: expected(m, sign, fitted) for sign in (1, -1)} if fitted is not None else None
    out: Dict[str, np.ndarray] = {}
    for rule in arena.FILLS:
        buy, sell = fate[1][rule], fate[-1][rule]
        out |= hourly(f"naive_{rule}", quote(m, buy, sell))
        out |= hourly(f"follow_{rule}", quote(m, buy, sell, lean > 0, lean < 0))
        out |= hourly(f"cancel_{rule}", quote(m, shortened(buy, against[1]), shortened(sell, against[-1]), lean > 0, lean < 0))
        if turn is not None:
            out |= hourly(f"reversal_{rule}", quote(m, buy, sell, turn[1], turn[-1]))
            out |= hourly(f"reversal_late_{rule}", quote(m, buy, sell, turn[1], turn[-1], late=1))
            out |= single_orders(m, f"chosen_{rule}", fate, rule, {sign: np.flatnonzero(turn[sign]) for sign in turn})
        out |= single_orders(m, f"orders_{rule}", fate, rule, {sign: without_limit(m, fate[sign][rule]) for sign in fate})
    return pd.DataFrame(out)


def single_orders(m: arena.Market, name: str, fate: Dict[int, Dict[str, Fate]], rule: str, steps: Dict[int, np.ndarray],
                  seconds: float = 5.0) -> Dict[str, np.ndarray]:
    """Orders sent in ``steps``, whatever is held: how many are filled, and the mid-price ``seconds`` after their end against their own price."""
    out = {f"{name}_{what}": np.zeros(24) for what in ("sent", "filled", "gain", "lost_gain")}
    for sign, own in ((1, m.bid), (-1, m.ask)):
        sent = steps[sign]
        then = fate[sign][rule].end[sent] + arena.steps(seconds)
        known = then < len(m.mid)
        known[known] = m.good[then[known]]
        sent, then, filled = sent[known], then[known], fate[sign][rule].filled[sent][known]
        gain, hour = sign * (m.mid[then] / own[sent] - 1.0) * 1e4, sent // HOUR
        for what, values in (("sent", np.ones(len(sent))), ("filled", filled), ("gain", gain * filled), ("lost_gain", gain * ~filled)):
            out[f"{name}_{what}"] += np.bincount(hour, values.astype(float), minlength=24)
    return out


def day(study_slug: str, which: str, exchange: str, symbol: str, date: str, plan: dict, quotes: Callable, fitted: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """One of the tables "takers", "makers" (24 rows, one per hour) or "lessons" of a contract and day; ``quotes`` reads Binance's days."""

    def make() -> pd.DataFrame:
        m = binance(symbol, date, quotes("grid", symbol, date, plan["threshold"])) if exchange == "binance" else arena.market(symbol, date)
        if which == "takers":
            return takers(m, plan["threshold"], plan["delays"], plan["looks"])
        return lessons(m) if which == "lessons" else makers(m, plan["threshold"], fitted)

    return cached(f"{study_slug}-{which}-{exchange}-{symbol}-{date}", make)


def fit(study_slug: str, exchange: str, symbol: str, dates: List[str], plan: dict, quotes: Callable) -> pd.DataFrame:
    """The reversal model of one exchange, fitted on ``dates`` and kept."""

    def make() -> pd.DataFrame:
        tables = [day(study_slug, "lessons", exchange, symbol, date, plan, quotes) for date in dates]
        return model(pd.concat(tables, ignore_index=True), plan["reversal_share"])

    return cached(f"{study_slug}-model-{exchange}-{symbol}", make)
