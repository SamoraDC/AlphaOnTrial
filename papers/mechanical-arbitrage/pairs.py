"""
Two contracts on the same coin, watched as one: when can one be bought and the other sold at a profit against their usual distance?

The rule is that of the online appendix, A.2.1. ``a`` is the liquid contract (the USDT perpetual), ``b`` the other one. Their distance is
b / a - 1 in basis points, its average that of the last tau seconds without the current moment. The pair has a bid (sell b at its bid, buy a at
its ask) and an ask. A gap is open while the bid is above the average or the ask below it; it counts once it exceeds ``cut``.

Books are photographs every 0.1 s, those of two contracts 30 to 50 ms apart. Row k holds both, known when the later one was sent. A gap that is
there in one row only may exist because the older photograph missed a move, so a gap must still be there one new photograph of both contracts
later: that is our version of the 4 milliseconds of the paper.
"""

from typing import Dict, NamedTuple, Tuple

import numpy as np
import pandas as pd

from paperlab import arena, books, sources

AVERAGED = (1, 2, 5, 10, 20, 30, 60, 120, 300)  # seconds: where tau is looked for
CORRELATED = (0.1, 0.2, 0.5, 1.0, 10.0, 60.0)
LATER = 5.0  # seconds after which a resting order that was hit is valued
ONE_SECOND = 1.0  # who moved in the last second before a gap opened it
QUOTES = "https://data.binance.vision/data/futures/{market}/daily/bookTicker/{symbol}/{symbol}-bookTicker-{day}.zip"


class Pair(NamedTuple):
    a: arena.Market
    b: arena.Market
    mid: np.ndarray  # distance of the mid-prices, bp
    bid: np.ndarray  # got for selling b and buying a
    ask: np.ndarray  # paid for buying b and selling a
    good: np.ndarray


def partner(symbol: str, kind: str) -> Tuple[str, str]:
    """The contract with which ``symbol`` is compared: the USDT perpetual on the same coin, and for that one the inverse contract."""
    return ("BTCUSD", "inverse") if (symbol, kind) == ("BTCUSDT", "linear") else ("BTCUSDT" if kind == "inverse" else symbol, "linear")


def pair(symbol: str, kind: str, day: object) -> Pair:
    a, b = arena.market(partner(symbol, kind)[0], day), arena.market(symbol, day, kind)
    with np.errstate(invalid="ignore", divide="ignore"):
        return Pair(a, b, *((one / two - 1.0) * 1e4 for one, two in ((b.mid, a.mid), (b.bid, a.ask), (b.ask, a.bid))), a.good & b.good)


# ------------------------------------------------------------------------ the rule


def usual(distance: np.ndarray, good: np.ndarray, seconds: float) -> np.ndarray:
    """Average distance over the last ``seconds``, without the current row; NaN unless nine tenths of the rows are known."""
    n = arena.steps(seconds)
    known = good & np.isfinite(distance)
    count = arena.trailing(known, seconds)
    with np.errstate(invalid="ignore", divide="ignore"):
        average = np.where(count >= 0.9 * n, arena.trailing(np.where(known, distance, 0.0), seconds) / count, np.nan)
    return np.append(np.nan, average[:-1])


def runs(excess: np.ndarray, cut: float) -> Tuple[np.ndarray, np.ndarray]:
    """
    First row with an ``excess`` of at least ``cut`` and first row without any, for each stretch of rows with an excess above zero.

    A stretch that never reaches ``cut`` is no gap; one that reaches it several times is one gap.
    """
    open_, wide = np.nan_to_num(excess, nan=-1.0) > 0, np.nan_to_num(excess, nan=-1.0) >= cut
    edges = np.flatnonzero(np.diff(np.concatenate([[False], open_, [False]]).astype(np.int8)))
    first, end = edges[::2], edges[1::2]
    rows = np.append(np.flatnonzero(wide), len(excess))
    start = rows[np.searchsorted(rows, first)]
    found = start < end
    return start[found], end[found]


def gaps(p: Pair, average: np.ndarray, cut: float, wait: int, longest: int) -> pd.DataFrame:
    """
    One row per gap: ``side`` 1 when b is too dear (sell b, buy a), the rows ``start`` and ``end`` of the gap, ``enter``, the first row in which
    it has been above ``cut`` for ``wait`` rows (-1: never), and ``leave``, the first row after ``enter`` in which the mid-prices are back at their usual
    distance, ``longest`` rows later at the latest (-1: the day ended). ``expected`` is the profit of the paper, bp per dollar in each leg.
    """
    found = []
    for side, excess in ((1, p.bid - average), (-1, average - p.ask)):
        excess = np.where(p.good, excess, np.nan)
        wide = np.nan_to_num(excess, nan=-1.0) >= cut
        lasting = np.flatnonzero(arena.trailing(wide, (wait + 1) / arena.SECOND) == wait + 1)
        lasting = np.append(lasting, len(wide) + wait)
        for start, end in zip(*runs(excess, cut)):
            enter = lasting[np.searchsorted(lasting, start + wait)]
            if enter >= end:
                found.append((side, start, end, -1, -1, np.nan))
                continue
            back = side * (p.mid[enter + 1:enter + longest + 1] - average[enter]) <= 0
            back &= p.good[enter + 1:enter + longest + 1]
            leave = enter + 1 + int(np.argmax(back)) if back.any() else enter + longest
            leave = leave if leave < len(wide) and p.good[leave] else -1
            found.append((side, start, end, enter, leave, excess[enter]))
    return pd.DataFrame(found, columns=["side", "start", "end", "enter", "leave", "expected"]).sort_values("start", ignore_index=True)


# --------------------------------------------------------------- correlation by interval


def returns(prices: np.ndarray, rows: int, averaged: bool) -> np.ndarray:
    """Change over ``rows`` rows, of prices or, as in the appendix, of averages over neighbouring intervals; ten overlapping ones per interval."""
    if averaged:
        total = np.append(0.0, np.cumsum(prices))
        prices = (total[rows:] - total[:-rows]) / rows
    at = np.arange(rows, len(prices), max(1, rows // 10))
    return prices[at] / prices[at - rows] - 1.0


def correlation(x: np.ndarray, y: np.ndarray, seconds: float, averaged: bool = False) -> float:
    n = arena.steps(seconds)
    return float(np.corrcoef(returns(x, n, averaged), returns(y, n, averaged))[0, 1])


def overlapping(early: np.ndarray, late: np.ndarray) -> float:
    """
    Correlation at 0.1 s when the photographs of ``late`` are taken some ms after those of ``early``: every pair of overlapping intervals
    counts (Hayashi and Yoshida). It also counts what one contract repeats of the other within these 0.2 s, so it is too high, never too low.
    """
    x, y = returns(early, 1, False), returns(late, 1, False)
    return float((y[:-1] * (x[:-1] + x[1:])).sum() / np.sqrt((x @ x) * (y @ y)))


def related(symbol: str, kind: str, stamp: str) -> pd.DataFrame:
    """Correlations of one day, kept: the days after it need them for the length of their average."""

    def make() -> pd.DataFrame:
        p = pair(symbol, kind, stamp)
        x, y = (pd.Series(np.where(m.good, m.mid, np.nan)).ffill().bfill().to_numpy() for m in (p.a, p.b))
        first = np.median(arena.phase(p.a)) <= np.median(arena.phase(p.b))
        return pd.DataFrame([{**{f"averaged_{h}": correlation(x, y, h, True) for h in AVERAGED},
                              **{f"simple_{h}": correlation(x, y, h) for h in CORRELATED},
                              "overlapping": overlapping(x, y) if first else overlapping(y, x)}])

    return sources.cached(f"mechanical-arbitrage-related-{kind}-{symbol}-{stamp}", make)


def tau(symbol: str, kind: str, day: object, goal: float) -> float:
    """
    Seconds until averaged returns have the correlation ``goal`` (0.99 in the paper), from the four sampled days before; NaN without any.

    When no interval reaches it the longest one is taken.
    """
    before = [d for d in arena.earlier(day) if kind != "spot" or d >= arena.SPOT_FROM]
    if not before:
        return np.nan
    known = pd.concat([related(symbol, kind, f"{d:%Y-%m-%d}") for d in before])
    return float(next((h for h in AVERAGED if known[f"averaged_{h}"].mean() >= goal), AVERAGED[-1]))


# ------------------------------------------------------------------ a day in one row


def day(symbol: str, kind: str, stamp: str, cut: float, goal: float) -> Dict[str, float]:
    """Everything that the study needs of one pair and day; NaN where there was no gap."""
    p, seconds = pair(symbol, kind, stamp), tau(symbol, kind, stamp, goal)
    half = [np.nanmean(np.where(m.good, arena.crossing(m, "touch")[0], np.nan)) for m in (p.a, p.b)]
    step = [arena.tick(m) / np.nanmean(m.mid) * 1e4 for m in (p.a, p.b)]
    out = {"half_a": half[0], "half_b": half[1], "tick_a": step[0], "tick_b": step[1], "tau": seconds,
           "distance": np.nansum(np.abs(np.diff(np.log(p.a.mid[p.a.good])))) * 1e4}
    if not np.isfinite(seconds):
        return out
    average = usual(p.mid, p.good, seconds)
    every = gaps(p, average, cut, 2 if kind == "spot" else 1, arena.steps(seconds))
    out |= {"seen": len(every), **hit(p, every)}
    lasting = every[(every["enter"] >= 0) & (every["leave"] >= 0)].reset_index(drop=True)
    out |= {"gaps": len(lasting), "one_book": (every["enter"] < 0).mean() if len(every) else np.nan}
    return out | (earned(p, average, lasting) if len(lasting) else {})


def kept_day(symbol: str, kind: str, stamp: str, cut: float, goal: float) -> pd.DataFrame:
    return sources.cached(f"mechanical-arbitrage-day-{kind}-{symbol}-{stamp}", lambda: pd.DataFrame([day(symbol, kind, stamp, cut, goal)]))


def earned(p: Pair, average: np.ndarray, found: pd.DataFrame) -> Dict[str, float]:
    """
    Averages over the gaps of a day. ``realised`` is the promise when the distance came back and otherwise what the mid-prices left at the end.
    It never exceeds the promise: the first row on or beyond the average is on average well beyond it, half a basis point on the development
    days, and that comes from the rule that chose the row. ``gross_D`` to ``trips_D`` are both legs D seconds late, at the prices found then.
    """
    side, enter, leave = (found[name].to_numpy() for name in ("side", "enter", "leave"))
    price = np.where(side > 0, p.bid[enter], p.ask[enter])
    room_a = np.where(side > 0, p.a.ask_size[enter], p.a.bid_size[enter]) * p.a.mid[enter]
    room_b = np.where(side > 0, p.b.bid_size[enter], p.b.ask_size[enter]) * (1.0 if p.b.kind == "inverse" else p.b.mid[enter])
    room, expected = np.minimum(room_a, room_b), found["expected"].to_numpy()
    before = np.maximum(found["start"].to_numpy() - arena.steps(ONE_SECOND), 0)
    start = found["start"].to_numpy()
    by_a, by_b = (-side * (p.a.mid[start] / p.a.mid[before] - 1.0), side * (p.b.mid[start] / p.b.mid[before] - 1.0))
    out = {"expected": expected.mean(), "median": np.median(expected), "largest_1pc": np.quantile(expected, 0.99),
           "realised": np.minimum(side * (price - p.mid[leave]), expected).mean(),
           "good_arbs": (side * (p.mid[leave] - average[enter]) <= 0).mean(),
           "seconds": np.median(found["end"] - found["start"]) / arena.SECOND, "to_close": np.median(leave - enter) / arena.SECOND,
           "led_by_a": (by_a > by_b).mean(), "room": np.median(room), "prize": (expected * room).sum() / 1e4}
    costs = {order: [arena.crossing(m, order) for m in (p.a, p.b)] for order in ("10k", "touch")}
    for delay in arena.DELAYS:
        first, last = (np.minimum(rows + arena.steps(delay), len(p.mid) - 1) for rows in (enter, leave))
        known = p.good[first] & p.good[last]
        first, last, own = first[known], last[known], side[known]
        out[f"gross_{delay}"] = (own * ((p.a.mid[last] / p.a.mid[first]) - (p.b.mid[last] / p.b.mid[first]))).mean() * 1e4
        for order, ((buy_a, sell_a), (buy_b, sell_b)) in costs.items():
            into = np.where(own > 0, buy_a[first] + sell_b[first], sell_a[first] + buy_b[first])
            back = np.where(own > 0, sell_a[last] + buy_b[last], buy_a[last] + sell_b[last])
            out[f"{order}_{delay}"] = (into + back).mean()
        out[f"trips_{delay}"] = len(first)
    return out


def hit(p: Pair, every: pd.DataFrame) -> Dict[str, float]:
    """
    What the resting orders of b lost on market orders that came on the profitable side of an open gap, ``LATER`` seconds later and after the
    half-spread they had earned: ``sniped``, bp of the dollars traded; ``other`` is the same for all other market orders of the day.
    """
    m = p.b
    orders = books.read("orders", m.symbol, f"{m.day:%Y-%m-%d}", m.kind)
    time, side, price = (orders[name].to_numpy(float) for name in ("time", "side", "price"))
    dollars = orders["size"].to_numpy(float) * (1.0 if m.kind == "inverse" else price)
    row = books.step_of(time, m.table["last"].to_numpy()) + arena.steps(LATER)
    inside = row < len(m.mid)
    lost = np.where(inside & m.good[np.minimum(row, len(m.mid) - 1)], side * (m.mid[np.minimum(row, len(m.mid) - 1)] / price - 1.0) * 1e4, np.nan)
    moment = 100.0 * np.arange(len(m.mid)) + np.maximum(arena.phase(p.a), arena.phase(p.b))
    stale = np.zeros(len(time), bool)
    for want in (1, -1):  # b too dear: its bids are stale and get sold to
        own = every[every["side"] == want]
        if len(own):
            opened, closed = moment[own["start"]], moment[np.minimum(own["end"], len(moment) - 1)]
            at = np.searchsorted(opened, time, side="left") - 1
            stale |= (at >= 0) & (time <= closed[np.maximum(at, 0)]) & (side == -want)
    out = {}
    for name, which in (("sniped", stale), ("other", ~stale)):
        which = which & np.isfinite(lost)
        out[name] = lost[which] @ dollars[which] / dollars[which].sum() if which.any() else np.nan
    return out | {"sniped_share": dollars[stale].sum() / dollars.sum()}


# ------------------------------------------------------- the same gap for the yardstick


def behind(m: arena.Market, goal: float = 0.99) -> np.ndarray:
    """
    How far ``m`` is behind its partner, bp: positive when the partner says that ``m`` must rise. The partner's price is the one known when
    the book of ``m`` was sent.
    """
    symbol, kind = partner(m.symbol, m.kind)
    other = arena.market(symbol, m.day, kind)
    seconds = tau(*((symbol, kind) if m.kind == "linear" else (m.symbol, m.kind)), m.day, goal)
    if not np.isfinite(seconds):
        return np.full(len(m.mid), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        distance = (arena.known_to(m, other, np.where(other.good, other.mid, np.nan)) / m.mid - 1.0) * 1e4
    return distance - usual(distance, m.good & np.isfinite(distance), seconds)


# --------------------------------------------------------- milliseconds, from Binance


def quotes(symbol: str, market: str, stamp: str) -> pd.DataFrame:
    """Best prices of Binance after the last message of every millisecond in which they changed; time in ms after midnight."""
    import zipfile

    import pyarrow as pa
    import pyarrow.csv
    names = ["transaction_time", "best_bid_price", "best_ask_price"]
    with zipfile.ZipFile(sources.fetch(QUOTES.format(symbol=symbol, market=market, day=stamp), timeout=600)) as archive:
        with archive.open(archive.namelist()[0]) as text:
            table = pyarrow.csv.read_csv(text, convert_options=pyarrow.csv.ConvertOptions(
                include_columns=names, column_types=dict(zip(names, (pa.int64(), pa.float64(), pa.float64()))))).to_pandas()
    table.columns = ["time", "bid", "ask"]
    table["time"] -= int(pd.Timestamp(stamp).timestamp()) * 1000
    table = table[(table["time"] >= 0) & (table["bid"] > 0) & (table["ask"] > table["bid"])]
    table = table.sort_values("time", kind="stable").drop_duplicates("time", keep="last")
    return table[(table[["bid", "ask"]] != table[["bid", "ask"]].shift()).any(axis=1)].reset_index(drop=True)


def together(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Distance of two streams of quotes, one row per ms in which one of them changed: ``time``, ``mid``, ``bid``, ``ask`` as in ``Pair``."""
    time = np.union1d(a["time"], b["time"])
    time = time[time >= max(a["time"].iloc[0], b["time"].iloc[0])]
    a, b = (table.iloc[np.searchsorted(table["time"], time, side="right") - 1] for table in (a, b))
    a_bid, a_ask, b_bid, b_ask = (x.to_numpy() for x in (a["bid"], a["ask"], b["bid"], b["ask"]))
    return pd.DataFrame({"time": time, "mid": ((b_bid + b_ask) / (a_bid + a_ask) - 1.0) * 1e4, "bid": (b_bid / a_ask - 1.0) * 1e4,
                         "ask": (b_ask / a_bid - 1.0) * 1e4, "a": (a_bid + a_ask) / 2.0, "b": (b_bid + b_ask) / 2.0})


def usual_in_time(time: np.ndarray, distance: np.ndarray, seconds: float) -> np.ndarray:
    """Average over the ``seconds`` before each instant of a distance that keeps its value until the next one; NaN at the start."""
    total = np.append(0.0, np.cumsum(distance[:-1] * np.diff(time)))
    begin = time - 1000.0 * seconds
    average = (total - np.interp(begin, time, total)) / (1000.0 * seconds)
    return np.where(begin >= time[0], average, np.nan)


def exact(stamp: str, seconds: float, cut: float, shortest: float) -> pd.DataFrame:
    """Gaps between the two perpetuals of Binance on Bitcoin, in ms: ``duration`` until the prices uncross and ``expected`` at the start."""

    def make() -> pd.DataFrame:
        t = together(quotes("BTCUSDT", "um", stamp), quotes("BTCUSD_PERP", "cm", stamp))
        time, average = t["time"].to_numpy(float), usual_in_time(t["time"].to_numpy(float), t["mid"].to_numpy(), seconds)
        found = []
        for side, excess in ((1, t["bid"].to_numpy() - average), (-1, average - t["ask"].to_numpy())):
            start, end = runs(excess, cut)
            start, end = start[end < len(time)], end[end < len(time)]
            found.append(pd.DataFrame({"side": side, "duration": time[end] - time[start], "expected": excess[start]}))
        table = pd.concat(found)
        return table[table["duration"] >= shortest].reset_index(drop=True)

    return sources.cached(f"mechanical-arbitrage-exact-{stamp}-{seconds:g}-{cut:g}-{shortest:g}", make, keep_raw=False)


def milliseconds(stamp: str, lengths: Tuple[int, ...] = (1, 10, 100, 1000, 10_000, 60_000)) -> pd.DataFrame:
    """Correlation of the two mid-prices of Binance by return interval in ms, sampled every 7 ms or every tenth of the interval."""

    def make() -> pd.DataFrame:
        t = together(quotes("BTCUSDT", "um", stamp), quotes("BTCUSD_PERP", "cm", stamp))
        time, rows = t["time"].to_numpy(), []
        for h in lengths:
            grid = np.arange(time[0] + h, time[-1], max(h // 10, 7))
            now, old = (np.searchsorted(time, g, side="right") - 1 for g in (grid, grid - h))
            x, y = (t[name].to_numpy()[now] / t[name].to_numpy()[old] - 1.0 for name in ("a", "b"))
            rows.append({"ms": h, "correlation": np.corrcoef(x, y)[0, 1]})
        return pd.DataFrame(rows)

    return sources.cached(f"mechanical-arbitrage-ms-{stamp}", make, keep_raw=False)
