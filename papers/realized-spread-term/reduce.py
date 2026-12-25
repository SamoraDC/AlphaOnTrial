"""
One contract and one day: what the passive side of every market order earned later, and what orders of our own would have.

The mid-price ``tau`` seconds after an order is that of the last book sent up to that moment, as in the paper. Bybit sends a book every
0.1 s, so that book is up to 0.1 s old: 0.1 s after an order it can still be the one from before it.
"""

from typing import Dict

import numpy as np
import pandas as pd

from paperlab import arena, books

HORIZONS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 2.0, 5.0, 10.0, 15.0, 30.0, 60.0, 300.0, 600.0)  # seconds, all in the paper
FIRST_SECOND = HORIZONS[:10]
EVERY, LIFE = 10.1, 10.0  # seconds: a new pair of our own orders, and how long they wait
HOLD = (1, 5, 60)  # seconds from the fill to the exit


def latest_book(time: np.ndarray, m: arena.Market) -> np.ndarray:
    """Row of the last book sent up to each instant (ms after midnight); -1 before the first."""
    phase = arena.phase(m)
    row = np.clip(np.ceil(np.asarray(time, dtype=float) / 100.0).astype(int) - 1, 0, len(phase) - 1)
    return row - (100.0 * row + phase[row] > time)


def realized(orders: pd.DataFrame, m: arena.Market) -> pd.DataFrame:
    """
    Effective spread (equation 1, column 0.0) and realized spreads (equation 2) of every order in basis points, and ``dollars``.

    Only orders with a good book before them and at every horizon: all points of the curve are about the same orders.
    """
    time, side, price = (orders[name].to_numpy(float) for name in ("time", "side", "price"))
    mid = (orders["bid"].to_numpy() + orders["ask"].to_numpy()) / 2.0
    row = latest_book(time, m)
    known = (orders["ask"].to_numpy() > orders["bid"].to_numpy()) & (row >= 0) & m.good[row]
    out = {0.0: side * (price - mid) / mid * 1e4}
    for h in HORIZONS:
        later = latest_book(time + 1000.0 * h, m)
        known &= (time + 1000.0 * h < 100.0 * len(m.mid)) & (later >= 0) & m.good[later]
        out[h] = side * (price - m.mid[later]) / mid * 1e4
    return pd.DataFrame({**out, "dollars": orders["size"].to_numpy(float) * price})[known]


def trades(symbol: str, day: str) -> Dict[str, float]:
    """
    Averages over the market orders of the day, per horizon.

        all_H    weighted by dollars       each_H   every order alike
        small_H  orders below the size that waited at the best price, by dollars
        sweep_H  orders of that size or more, by dollars
    """
    m, orders = arena.market(symbol, day), books.read("orders", symbol, day)
    spreads = realized(orders, m)
    own = orders.loc[spreads.index]
    waited = np.where(own["side"] > 0, own["ask_size"], own["bid_size"])
    sweep = own["size"].to_numpy() >= waited
    dollars, curve = spreads.pop("dollars").to_numpy(), spreads.to_numpy()
    out = {"orders": len(spreads), "left_out": 1.0 - len(spreads) / len(orders) if len(orders) else np.nan, "dollars": dollars.sum(),
           "hidden": (own["hidden"] * own["price"]).sum() / dollars.sum() if len(own) else np.nan, "sweep_dollars": dollars[sweep].sum(),
           "tick_bp": arena.tick(m) / np.nanmean(m.mid) * 1e4, "spread_ticks": float(np.nanmedian((m.ask - m.bid)[m.good]) / arena.tick(m))}
    for name, weight in (("all", dollars), ("each", np.ones(len(dollars))), ("small", dollars * ~sweep), ("sweep", dollars * sweep)):
        average = weight @ curve / weight.sum() if weight.sum() > 0 else np.full(curve.shape[1], np.nan)
        out |= {f"{name}_{h}": value for h, value in zip(spreads.columns, average)}
    return out


def resting(m: arena.Market) -> Dict[str, float]:
    """
    A buy and a sell order at the best prices every 10.1 s. For each rule R of the fill and H seconds from fill to exit:

        filled_R    share of the orders         made_R_H    profit per fill, exit at the mid-price, before fees
        leave_R_H   what a market order of 10,000 dollars pays at the exit against the mid-price
    """
    rows = np.repeat(np.arange(arena.steps(EVERY), len(m.mid), arena.steps(EVERY)), 2)
    side = np.tile([1, -1], len(rows) // 2)
    sent = arena.rest(rows, side, m, LIFE, 0.1, HOLD)
    buying, selling = arena.crossing(m)
    out = {"sent": int(sent["known"].sum())}
    for rule in arena.FILLS:
        out[f"filled_{rule}"] = arena.made(sent, HOLD[0]).loc[rule, "filled"]
        for h in HOLD:
            gain, end = sent[f"{rule}_{h}"].to_numpy(), np.minimum(sent[rule].to_numpy() + arena.steps(h), len(m.mid) - 1)
            leave = np.where(side > 0, selling[end], buying[end])
            both = np.isfinite(gain) & np.isfinite(leave)
            out[f"made_{rule}_{h}"] = gain[both].mean() if both.any() else np.nan
            out[f"leave_{rule}_{h}"] = leave[both].mean() if both.any() else np.nan
    return out


def market_flow(m: arena.Market) -> np.ndarray:
    """Dollars bought minus dollars sold at the market in the step: who copies it stands on the other side of the passive trader."""
    return (m.table["buy"].to_numpy(float) - m.table["sell"].to_numpy(float)) * m.mid


def reader(symbol: str, day: str):
    """What ``sources.cached`` needs to make the row of a contract and day."""
    return lambda: pd.DataFrame([{**trades(symbol, day), **resting(arena.market(symbol, day))}])
