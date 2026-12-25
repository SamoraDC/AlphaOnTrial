"""
He, Manela, Ross and von Wachter: the distance of a perpetual from spot, their rule for trading it back, and what the rule earns.

A position of +1 is one perpetual sold and one coin bought, -1 the reverse. Between opening and closing the numbers of coins stay
the same, so nothing has to be traded in between. Results are shares of the price of the perpetual, hour by hour.
"""

from typing import Dict, List, NamedTuple, Tuple

import numpy as np
import pandas as pd

PER_YEAR = 1095.0  # payments of funding, one every eight hours
FIVE = pd.Timedelta(minutes=5)
HOUR = pd.Timedelta(hours=1)


class Pair(NamedTuple):
    """The candles in which both markets traded. ``end`` is the time at which a candle is known."""

    end: pd.DatetimeIndex
    perpetual: np.ndarray
    spot: np.ndarray
    hours: pd.DatetimeIndex  # full hours with at least one such candle in the hour before
    paid: pd.Series  # funding by the time of its payment


class Leg(NamedTuple):
    """Prices at which a decision of each hour is carried out, some minutes later."""

    time: pd.DatetimeIndex
    perpetual: np.ndarray
    spot: np.ndarray


def pair(perpetual: pd.DataFrame, spot: pd.DataFrame, paid: pd.Series, multiple: float = 1.0) -> Pair:
    """``multiple`` is the number of coins in one contract. A ratio beyond 2 or below 1/2 is another coin under the same name."""
    both = perpetual[["close", "value"]].join(spot[["close", "value"]].add_suffix("_spot"), how="inner")
    ratio = both["close"] / (both["close_spot"] * multiple)
    both = both[(both["value"] > 0) & (both["value_spot"] > 0) & ratio.between(0.5, 2.0)]
    end = pd.DatetimeIndex(both.index + FIVE).as_unit("ns")
    paid = paid.set_axis(paid.index.floor("min").as_unit("ns"))
    return Pair(end, both["close"].to_numpy(), both["close_spot"].to_numpy() * multiple, end.ceil("h").unique(), paid)


def printed(perpetual: pd.DataFrame, spot: pd.DataFrame, paid: pd.Series, multiple: float = 1.0) -> Pair:
    """
    The hourly prices of the paper: the last price of each market by every full hour, however old it is.

    While one market stands still its old price is compared with a new one, so nobody could trade at both. The paper has a price for
    every hour from 2020 on, so it must have filled such hours too.
    """
    grid = pd.date_range((perpetual.index[0] + FIVE).ceil("h"), (perpetual.index[-1] + FIVE).floor("h"), freq="h").as_unit("ns")
    last = [own["close"].set_axis(own.index + FIVE).reindex(grid, method="ffill").to_numpy() for own in (perpetual, spot)]
    fine = ~np.isnan(last[1])
    return Pair(grid[fine], last[0][fine], last[1][fine] * multiple, grid[fine], paid.set_axis(paid.index.floor("min").as_unit("ns")))


def carried_out(p: Pair, minutes: int) -> Leg:
    """
    The first candle that ends ``minutes`` after each full hour or later; 0 takes the last price before the hour, which made the signal.

    Hours whose order is not yet carried out when the data end have no price.
    """
    wanted = p.hours + pd.Timedelta(minutes=minutes)
    if minutes == 0:
        at = p.end.searchsorted(wanted, side="right") - 1
        return Leg(p.hours, p.perpetual[at], p.spot[at])
    at = p.end.searchsorted(wanted, side="left")
    missing, at = at == len(p.end), np.minimum(at, len(p.end) - 1)
    return Leg(p.end[at].where(~missing), np.where(missing, np.nan, p.perpetual[at]), np.where(missing, np.nan, p.spot[at]))


def deviation(perpetual: np.ndarray, spot: np.ndarray, bill: np.ndarray, clamp: float, interest: float) -> np.ndarray:
    """Equation (17): the yearly interest rate, above the bill rate, at which the price of the perpetual would be fair. ``bill`` is per eight hours."""
    return PER_YEAR * ((perpetual - spot) / perpetual + np.sign(interest - bill) * clamp - bill)


def rule(rho: np.ndarray, threshold: np.ndarray, allowed: np.ndarray, both_sides: bool = True) -> np.ndarray:
    """Open when the distance is beyond the threshold, close when it comes to zero or crosses it; the position decided at each hour."""
    def side(x: np.ndarray) -> np.ndarray:
        event = np.where(allowed & (x > threshold), 1.0, np.where(x <= 0.0, 0.0, np.nan))
        return pd.Series(event).ffill().fillna(0.0).to_numpy()

    return side(rho) - (side(-rho) if both_sides else 0.0)


def earn(p: Pair, position: np.ndarray, minutes: int, bill: np.ndarray, one_way: np.ndarray) -> pd.DataFrame:
    """
    One row per hour, labelled with the moment at which its result is known, a payment of funding at that moment included: ``price``, ``funding``, ``interest``, ``cost``.

    ``bill`` is the bill rate per eight hours; who buys the coin gives it up, who sells the coin receives it. ``one_way`` is the
    cost of trading both markets once, as a share. Opening is charged to the first hour of a position, closing to its last.
    """
    leg = carried_out(p, minutes)
    known = p.paid.to_numpy().cumsum()
    received = np.r_[0.0, known][p.paid.index.searchsorted(leg.time, side="right")]
    start, later = position[:-1], position[1:]
    base, days = leg.perpetual[:-1], np.diff(leg.time) / np.timedelta64(8, "h")
    opened = np.abs(start - np.r_[0.0, start[:-1]] * (np.sign(np.r_[0.0, start[:-1]]) == np.sign(start)))
    closed = np.abs(start) * (np.sign(start) != np.sign(later))
    out = pd.DataFrame({
        "price": start * (np.diff(leg.spot) - np.diff(leg.perpetual)) / base,
        "funding": start * np.diff(received),
        "interest": -start * bill[:-1] * days * leg.spot[:-1] / base,
        "cost": opened * one_way[:-1] + closed * one_way[1:],
        "position": start, "opened": opened > 0, "hour": p.hours[:-1],
    }, index=pd.DatetimeIndex(leg.time[1:]))
    out = out[out.index.notna() & out["price"].notna()]
    out["gross"] = out["price"] + out["funding"] + out["interest"]
    out["net"] = out["gross"] - out["cost"]
    return out


def trades(p: Pair, result: pd.DataFrame, minutes: int = 0) -> pd.DataFrame:
    """One row per position that was opened: how long it lasted and the worst moment in between."""
    held = result[result["position"] != 0]
    number = held["opened"].cumsum()
    price = pd.Series(carried_out(p, minutes).perpetual, index=p.hours).reindex(held["hour"]).to_numpy()
    after = pd.Series(carried_out(p, minutes).perpetual, index=p.hours).shift(-1).reindex(held["hour"]).to_numpy()
    rows: List[Dict[str, float]] = []
    for _, own in held.assign(before=price, after=after).groupby(number):
        path = own["gross"].cumsum()
        against = own["position"].iloc[0] * (own["after"] / own["before"].iloc[0] - 1.0)  # a rise hurts who sold the perpetual
        rows.append({"hours": len(own), "gross": path.iloc[-1], "net": own["net"].sum(), "worst": min(path.min(), 0.0),
                     "against": max(against.max(), 0.0), "side": own["position"].iloc[0]})
    return pd.DataFrame(rows, columns=["hours", "gross", "net", "worst", "against", "side"])


def held_for(p: Pair, position: np.ndarray, hours: int, minutes: int) -> pd.DataFrame:
    """Every opening of the rule, kept for a fixed time instead of until the prices meet: gain from prices and from funding."""
    opened = np.flatnonzero((position != 0) & (np.r_[0.0, position[:-1]] != position))
    leg = carried_out(p, minutes)
    until = np.searchsorted(p.hours, p.hours[opened] + hours * HOUR, side="left")
    fine = until < len(p.hours)
    opened, until = opened[fine], until[fine]
    received = np.r_[0.0, p.paid.to_numpy().cumsum()][p.paid.index.searchsorted(leg.time, side="right")]
    side, base = position[opened], leg.perpetual[opened]
    price = side * ((leg.spot[until] - leg.spot[opened]) - (leg.perpetual[until] - base)) / base
    out = pd.DataFrame({"price": price, "funding": side * (received[until] - received[opened])}, index=p.hours[opened])
    return out.dropna()


def pushed(perpetual: pd.DataFrame, p: Pair) -> pd.DataFrame:
    """
    Table 12, one row per interval of eight hours: distance at its start and its change, in basis points of the perpetual, and the orders in between.

    ``orders`` is what buyers took from the book of the perpetual minus what sellers took, in percent of all.
    """
    frame = perpetual[["value", "bought"]].set_axis(perpetual.index + FIVE)
    sums = frame.resample("8h", closed="right", label="right").sum()
    premium = pd.Series(1e4 * (1.0 - p.spot / p.perpetual), index=p.end).groupby(p.hours.take(p.hours.searchsorted(p.end))).last()
    premium = premium[premium.index.hour % 8 == 0]
    out = pd.DataFrame({"start": premium.shift(1), "change": premium.diff(), "orders": 100.0 * (2.0 * sums["bought"] / sums["value"] - 1.0)})
    regular = premium.index.to_series().diff() == pd.Timedelta(hours=8)
    out = out[regular.reindex(out.index, fill_value=False)].dropna()
    return out.set_axis(out.index - pd.Timedelta(minutes=1))


def panel_sums(change: np.ndarray, orders: np.ndarray, start: np.ndarray, coin: np.ndarray, moment: np.ndarray,
               given_start: bool = False) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame]:
    """
    Equation (26): the slope of the change on the orders in the third of the intervals that began with the widest distance.

    Thirds are made within each coin. The slope is the sum over all moments of the first result divided by that of the second,
    so that a test may treat the coins of one moment as a single observation. The third result has the slopes of all thirds.
    ``given_start`` adds the gap at the start with its sign, which the paper leaves out: wide gaps close by themselves, and while they
    close the orders lean the same way.
    """
    third = pd.Series(np.abs(start)).groupby(coin).transform(lambda x: pd.qcut(x, 3, labels=False, duplicates="drop")).to_numpy()
    coins = np.column_stack([(coin == c).astype(float) for c in np.unique(coin)])
    levels = np.column_stack([coins, *((third == k).astype(float) for k in (1, 2))])
    if given_start:
        levels = np.column_stack([levels, *((third == k) * start for k in range(3))])
    slopes = np.column_stack([(third == k) * orders for k in range(3)])
    every = np.linalg.lstsq(np.column_stack([levels, slopes]), change, rcond=None)[0][-3:]
    others = np.column_stack([levels, slopes[:, :2]])
    clean = slopes[:, 2] - others @ np.linalg.lstsq(others, slopes[:, 2], rcond=None)[0]
    left = change - others @ np.linalg.lstsq(others, change, rcond=None)[0]
    sums = pd.DataFrame({"top": clean * left, "bottom": clean**2}).groupby(moment).sum()
    table = pd.DataFrame({"slope": every, "distance": [np.abs(start)[third == k].mean() for k in range(3)]})
    return sums["top"].to_numpy(), sums["bottom"].to_numpy(), table
