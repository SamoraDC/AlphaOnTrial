"""
One contract and one day: spread, impact and volatility per trade as in the paper, what the paper's market maker earns by holding time,
and what resting orders of our own earned.

A trade is a market order: prints of one instant and side are one. The paper takes the mid-price from the quotes just before it. Bybit
sends its book every 0.1 s, and many orders can stand before the same book, so the mid-price comes from the trade itself: the price of its
first fill is the ask or the bid, and half of the last known spread lies between it and the mid-price. ``calibration`` measures the error of
this on days of Binance, which published every change of its best prices.
"""

import re
import zipfile
from typing import Dict, NamedTuple, Tuple

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv
from pypdf import PdfReader

from paperlab import arena, books, crypto, sources

LAGS = (1, 10, 100, 1000)  # trades; the paper follows the impact up to some thousands
FEWEST = 50  # trades; an hour or a day with fewer says nothing
EVERY, LIFE = 10.1, 10.0  # seconds: a new pair of our own orders, and how long they wait
HOLD = (10, 60)  # seconds from the fill to the price at which it is valued
WARM = 4  # hours of the day that only serve to judge the later ones
HOURS = 12  # hours with trades that a day needs for a comparison of its hours
QUOTES = "https://data.binance.vision/data/futures/um/daily/bookTicker/{symbol}/{symbol}-bookTicker-{date}.zip"
NAMES = ["update", "bid", "bid_size", "ask", "ask_size", "time", "sent"]
ARTICLE = "https://arxiv.org/pdf/physics/0603084v3"


class Trades(NamedTuple):
    """Market orders in their sequence; NaN where the mid-price or the spread is not known."""

    side: np.ndarray  # 1 for a buyer, -1 for a seller
    money: np.ndarray  # value of the order: the weight v of the paper
    mid: np.ndarray  # just before the order
    width: np.ndarray  # ask minus bid just before it
    paid: np.ndarray  # average price of its fills

    def only(self, rows: np.ndarray) -> "Trades":
        return Trades(*(column[rows] for column in self))


# ------------------------------------------------------------- the quantities of the paper


def ahead(values: np.ndarray, lag: int) -> np.ndarray:
    """The value ``lag`` trades later, NaN at the end."""
    out = np.full(len(values), np.nan)
    if lag < len(values):
        out[:-lag] = values[lag:]
    return out


def average(values: np.ndarray, weight: np.ndarray) -> float:
    known = np.isfinite(values) & np.isfinite(weight)
    total = weight[known].sum()
    return float(weight[known] @ values[known] / total) if total > 0 else np.nan


def law(t: Trades) -> Dict[str, float]:
    """
    Averages over the trades, in basis points; v is the value of a trade and L counts trades.

        spread, impact_L   weighted by v; impact_L is the move of the mid-price up to the L-th next trade, in the direction of the trade
        paid               twice the distance from the mid-price to the average price of the fills, weighted by v
        plain, each_1      spread and impact_1 with every trade alike
        sigma              root mean square of the move from one trade to the next
        follow             C1, the average of sign times next sign; follow_v is the same weighted by v
        maker_L            the paper's market makers: they take a share of each trade at the best price and give it back to the L-th next
                           trade at the best price of that one, so that they lose what the price of trades goes on in the direction of the
                           first. dealer_L is the same at the average prices paid, which for large orders lie beyond the best one
        trades             how many
    """
    known = np.isfinite(t.mid) & np.isfinite(t.width)
    names = ("spread", "paid", "plain", "each_1", "sigma", "follow", "follow_v",
             *(f"{name}_{lag}" for lag in LAGS for name in ("impact", "maker", "dealer")))
    if known.sum() < FEWEST:
        return {**dict.fromkeys(names, np.nan), "trades": int(known.sum())}
    v, best = np.where(known, t.money, np.nan), t.mid + t.side * t.width / 2.0
    wide, paid = t.width / t.mid * 1e4, 2.0 * t.side * (t.paid - t.mid) / t.mid * 1e4
    out = {"trades": int(known.sum()), "spread": average(wide, v), "paid": average(paid, v), "plain": float(np.nanmean(wide))}
    for lag in LAGS:
        move, same = t.side * (ahead(t.mid, lag) / t.mid - 1.0) * 1e4, t.side * ahead(t.side, lag)
        out[f"impact_{lag}"] = average(move, v)
        out[f"maker_{lag}"] = average(-t.side * (ahead(best, lag) - best) / t.mid * 1e4, v)
        out[f"dealer_{lag}"] = average(-t.side * (ahead(t.paid, lag) - t.paid) / t.mid * 1e4, v)
        if lag == 1:
            alike = np.isfinite(move)
            out |= {"each_1": float(move[alike].mean()), "sigma": float(np.sqrt(np.mean(move[alike] ** 2))),
                    "follow": float(same[alike].mean()), "follow_v": average(same, np.where(alike, v, np.nan))}
    return out


def on_line(found: Dict[str, float], spread: str = "spread", impact: str = "impact_1", follow: str = "follow") -> float:
    """The spread in percent of 2 R1 / (1 - C1), the spread at which the paper's fast market maker earns nothing."""
    needed = line(found, impact, follow)
    return 100.0 * found[spread] / needed if needed > 0 else np.nan


def line(found: Dict[str, float], impact: str = "impact_1", follow: str = "follow") -> float:
    return 2.0 * found[impact] / (1.0 - found[follow])


def impacts(t: Trades) -> Tuple[float, float, float]:
    """The line 2 R1 / (1 - C1) from the first, third, fifth ... trade of a stretch and from the others, and the spread."""
    known = np.flatnonzero(np.isfinite(t.mid) & np.isfinite(ahead(t.mid, 1)))
    if len(known) < FEWEST:
        return np.nan, np.nan, np.nan
    v, move, same = t.money, t.side * (ahead(t.mid, 1) / t.mid - 1.0) * 1e4, t.side * ahead(t.side, 1)
    halves = [2.0 * average(move[own], v[own]) / (1.0 - same[own].mean()) for own in (known[::2], known[1::2])]
    return halves[0], halves[1], average(t.width[known] / t.mid[known] * 1e4, v[known])


def along(first: np.ndarray, second: np.ndarray, spread: np.ndarray) -> Tuple[float, float]:
    """
    Do the hours with a higher line have a higher spread? Two covariances, whose ratio is 1 when the spread is proportional to the line and
    0 when it ignores it. All three series are divided by their means.

    The line of an hour is a noisy average, and noise in the explaining variable makes a slope too small. ``first`` and ``second`` are two
    measurements of it from different trades, so that their covariance has no noise in it.
    """
    known = np.isfinite(first) & np.isfinite(second) & np.isfinite(spread)
    if known.sum() < HOURS:
        return np.nan, np.nan
    first, second, spread = first[known], second[known], spread[known]
    level = (first.mean() + second.mean()) / 2.0
    if not level > 0:
        return np.nan, np.nan
    a, b, s = first / level, second / level, spread / spread.mean()
    a, b, s = a - a.mean(), b - b.mean(), s - s.mean()
    return float(np.mean(s * (a + b) / 2.0)), float(np.mean(a * b))


def correlation(x: np.ndarray, y: np.ndarray) -> float:
    """Between the logarithms of two positive series; NaN when one of them does not move."""
    with np.errstate(invalid="ignore", divide="ignore"):
        x, y = np.log(x), np.log(y)
    known = np.isfinite(x) & np.isfinite(y)
    if known.sum() < HOURS or x[known].std() < 1e-12 or y[known].std() < 1e-12:
        return np.nan
    return float(np.corrcoef(x[known], y[known])[0, 1])


def by_hour(t: Trades, hour: np.ndarray) -> pd.DataFrame:
    """The law for every hour of the day, the two measurements of its line, and the volatility per unit of time, sigma times the root of the number of trades."""
    rows = []
    for h in range(24):
        own = t.only(hour == h)
        found, (first, second, _) = law(own), impacts(own)
        rows.append({**found, "line": on_line(found), "first": first, "second": second, "clock": found["sigma"] * np.sqrt(found["trades"])})
    return pd.DataFrame(rows)


# ------------------------------------------------------------- Bybit


def trades(orders: pd.DataFrame) -> Trades:
    """Mid-price from the first fill. An order that met a hidden one got a better price than the best: there it comes from the last book."""
    side, bid, ask, first, price = (orders[name].to_numpy(float) for name in ("side", "bid", "ask", "first", "price"))
    width = np.where(ask > bid, ask - bid, np.nan)
    shown = orders["hidden"].to_numpy(float) == 0
    mid = np.where(shown, first - side * width / 2.0, (bid + ask) / 2.0 + 0.0 * width)
    return Trades(side, orders["size"].to_numpy(float) * price, mid, width, price)


def resting(m: arena.Market, hourly: np.ndarray) -> Dict[str, float]:
    """
    A buy and a sell order at the best prices every 10.1 s; for each rule R of the fill, in basis points per fill:

        filled_R            share of the orders
        made_R_H            profit H seconds after the fill, at the mid-price, before fees
        good_R, bad_R       made_R_10 of the orders sent after an hour in which the spread was high or low against its line
        fills_R             fills behind good_R; leave_R is what a market order of 10,000 dollars pays at their exit after 10 s
        above_R, count_R    sum of made_R_10 and number of fills after an hour in which the spread was above its line: the paper's own rule

    ``hourly`` has the spread in percent of the line for each hour. An hour is high when it is above the median of the hours of the day
    before it; the first four hours only serve to judge the later ones. An order looks at the full hour before its own.
    """
    rows = np.repeat(np.arange(arena.steps(EVERY), len(m.mid), arena.steps(EVERY)), 2)
    side = np.tile([1, -1], len(rows) // 2)
    sent = arena.rest(rows, side, m, LIFE, 0.1, HOLD)
    state, above = judged(hourly)
    hour, (buying, selling), out = rows // arena.steps(3600), arena.crossing(m), {}
    for rule in arena.FILLS:
        out[f"filled_{rule}"] = arena.made(sent, HOLD[0]).loc[rule, "filled"]
        out |= {f"made_{rule}_{h}": mean(sent[f"{rule}_{h}"].to_numpy()) for h in HOLD}
        gain, end = sent[f"{rule}_{HOLD[0]}"].to_numpy(), np.minimum(sent[rule].to_numpy() + arena.steps(HOLD[0]), len(m.mid) - 1)
        leave = np.where(side > 0, selling[end], buying[end])
        both = np.isfinite(gain) & np.isfinite(leave)
        good, over = both & (state[hour] > 0), both & above[hour]
        out |= {f"good_{rule}": mean(gain[good]), f"bad_{rule}": mean(gain[both & (state[hour] < 0)]), f"leave_{rule}": mean(leave[good]),
                f"fills_{rule}": int(good.sum()), f"above_{rule}": float(gain[over].sum()), f"count_{rule}": int(over.sum())}
    return out


def judged(hourly: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """For each hour of the day what the hour before it says: 1 high, -1 low, 0 unknown; and whether the spread stood above its line."""
    state, above = np.zeros(24), np.zeros(24, bool)
    for hour in range(1, 24):
        last, past = hourly[hour - 1], hourly[:hour - 1]
        above[hour] = np.isfinite(last) and last > 100.0
        if hour > WARM and np.isfinite(last) and np.isfinite(past).sum() >= WARM - 1:
            state[hour] = 1.0 if last > np.nanmedian(past) else -1.0
    return state, above


def mean(values: np.ndarray) -> float:
    known = values[np.isfinite(values)]
    return float(known.mean()) if len(known) else np.nan


def reader(symbol: str, day: str):
    """What ``sources.cached`` needs to make the row of a contract and day."""

    def make() -> pd.DataFrame:
        m, orders = arena.market(symbol, day), books.read("orders", symbol, day)
        t = trades(orders)
        found, hours = law(t), by_hour(t, np.minimum(orders["time"].to_numpy() // 3_600_000, 23).astype(int))
        spread, sigma, clock = (hours[name].to_numpy(float) for name in ("spread", "sigma", "clock"))
        first, second = hours["first"].to_numpy(float), hours["second"].to_numpy(float)
        moves, varies = along(first, second, spread)
        chance, _ = along(np.roll(first, 12), np.roll(second, 12), spread)  # the line of the hour twelve hours away
        step, waited = arena.tick(m), np.where(t.side > 0, orders["ask_size"], orders["bid_size"])
        fits = np.where(orders["size"].to_numpy(float) <= waited, t.money, np.nan)  # orders that the best price could serve
        wide, move = t.width / t.mid * 1e4, t.side * (ahead(t.mid, 1) / t.mid - 1.0) * 1e4
        inside = {"spread": average(wide, fits), "impact_1": average(move, fits), "follow": found["follow"]}
        book = law(t._replace(mid=(orders["bid"].to_numpy() + orders["ask"].to_numpy()) / 2.0 + 0.0 * t.width))
        return pd.DataFrame([{
            **found, "tick_bp": step / np.nanmean(m.mid) * 1e4, "one_step": mean(np.where(t.width > 0, t.width < 1.5 * step, np.nan)),
            "hidden": float(t.money[orders["hidden"].to_numpy() > 0].sum() / t.money.sum()) if len(t.money) else np.nan,
            "in_best": float(np.nansum(fits) / t.money.sum()) if len(t.money) else np.nan,
            "line": on_line(found), "line_v": on_line(found, follow="follow_v"), "line_paid": on_line(found, spread="paid"),
            "line_each": on_line(found, "plain", "each_1"), "line_inside": on_line(inside), "line_book": on_line(book),
            "moves": moves, "varies": varies, "chance": chance, "with_sigma": correlation(spread, sigma), "with_clock": correlation(spread, clock),
            **resting(m, hours["line"].to_numpy(float))}])

    return make


def last_orders(m: arena.Market) -> np.ndarray:
    """The copy-cat of Section 2.3: 1 when the market orders of the step bought more than they sold, -1 when less, 0 without orders."""
    return np.sign(m.table["buy"].to_numpy(float) - m.table["sell"].to_numpy(float))


# ------------------------------------------------------------- the error of a book every 0.1 s


def calibration(symbol: str, day: str):
    """What ``sources.cached`` needs for one day of Binance: every change of the best prices, and a book every 0.1 s in the two possible ways."""

    def make() -> pd.DataFrame:
        time, bid, ask = best_prices(symbol, day)
        prints = crypto.binance_trades(symbol, day)
        at = np.round((prints.index - pd.Timestamp(day)).total_seconds().to_numpy() * 1000.0)
        sign, price, size = prints["sign"].to_numpy(float), prints["price"].to_numpy(float), prints["quantity"].to_numpy(float)
        start = np.flatnonzero(np.r_[True, (np.diff(at) != 0) | (np.diff(sign) != 0)])
        money, coins = np.add.reduceat(price * size, start), np.add.reduceat(size, start)
        at, side, first, paid = at[start], sign[start], price[start], money / coins
        before = np.searchsorted(time, at, side="left") - 1  # a change of the same millisecond may be the work of this order
        sent = np.searchsorted(time, np.ceil(at / 100.0) * 100.0 - 100.0, side="right") - 1  # the book of the last full tenth of a second

        def seen(row: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
            width = np.where((row >= 0) & (ask[row] > bid[row]), ask[row] - bid[row], np.nan)
            return (bid[row] + ask[row]) / 2.0 + 0.0 * width, width

        exact, (stale, width) = seen(before), seen(sent)
        found = {"exact": law(Trades(side, money, *exact, paid)), "trade": law(Trades(side, money, first - side * width / 2.0, width, paid)),
                 "book": law(Trades(side, money, stale, width, paid))}
        return pd.DataFrame([{f"{name}_{key}": value for name, one in found.items()
                              for key, value in {"line": on_line(one), "line_each": on_line(one, "plain", "each_1"), **one}.items()}])

    return make


def best_prices(symbol: str, day: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Time in ms after midnight, best bid and best ask at every change of a day of Binance."""
    file = sources.fetch(QUOTES.format(symbol=symbol, date=day), timeout=600)
    kinds = {"bid": pa.float64(), "ask": pa.float64(), "time": pa.int64()}
    with zipfile.ZipFile(file) as archive:
        with archive.open(archive.namelist()[0]) as text:
            header = int(not text.read(1).isdigit())
        with archive.open(archive.namelist()[0]) as text:
            parts = [[part[name].to_numpy() for name in ("time", "bid", "ask")] for part in pyarrow.csv.open_csv(
                text, pyarrow.csv.ReadOptions(column_names=NAMES, skip_rows=header, block_size=1 << 24),
                convert_options=pyarrow.csv.ConvertOptions(include_columns=list(kinds), column_types=kinds))]
    time, bid, ask = (np.concatenate([part[k] for part in parts]) for k in range(3))
    order = np.argsort(time, kind="stable")
    return time[order] - pd.Timestamp(day).timestamp() * 1000.0, bid[order], ask[order]


# ------------------------------------------------------------- the paper's own stocks


def paris():
    """What ``sources.cached`` needs for Table 2 of the article, read from its open copy: 68 stocks in 2002, every trade alike."""

    def make() -> pd.DataFrame:
        pages = PdfReader(sources.fetch(ARTICLE)).pages
        text = "\n".join(page.extract_text() for page in pages[29:31])
        rows = re.findall(r"^([A-Z]{1,4}) ((?:[\d.]+ ){10}[\d.]+)\s*$", text, re.MULTILINE)
        names = ["turnover", "waiting", "value", "trades", "sigma", "spread", "spread_sd", "impact_1", "follow", "growth", "tick"]
        return pd.DataFrame([[float(x) for x in values.split()] for _, values in rows], columns=names, index=[code for code, _ in rows]).reset_index()

    return make
