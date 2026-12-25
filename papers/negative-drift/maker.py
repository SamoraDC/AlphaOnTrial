"""
The naive market maker of the paper on one contract and day, once for every way to decide when a waiting order is filled.

He keeps one buy order at the best bid and one sell order at the best ask. After a fill he sends only the order that brings him
back to zero; when the best price moves away from an order, the order follows it (with ``trades`` and ``clock`` also when it moves
past the order, which these two never fill then). Time runs in steps of 0.1 s, in 48 half-hours that
start and end without a position. A decision on the book of row k reaches the exchange with the book of row k + 1, the trades of
row k + 2 are the first to meet the order, and an order that is moved can still be filled at its old price in row k + 1.

    front, middle, back, through   the rules of ``arena.rest``; ``middle`` estimates the place in the queue, as the paper's simulator does
    trades                         technique 1 of section 5: every market order at its price fills the order, a price move alone does not
    clock                          technique 2: the first market order at its price after a random (exponential) waiting time
    coin                           technique 3, the paper's own: every adverse move fills the order, otherwise a coin does

The rates of ``clock`` and ``coin`` come from the fills of ``middle`` on the same day, as the paper takes them from its simulator.
"""

from typing import Dict, List, NamedTuple, Sequence
from zlib import crc32

import numpy as np
import pandas as pd

from paperlab import arena

SESSION = 18_000  # steps in half an hour
QUEUES = (*arena.FILLS, "trades")
DRAWN = ("clock", "coin")
AFTER = (0.1, 1.0, 5.0, 60.0)  # seconds from the last book before the fill
SECOND = arena.SECOND


class Run(NamedTuple):
    """
    ``fills`` and ``orders`` have one row per event: ``rule``, ``session``, ``side``, ``step`` (of the fill, or of the decision that sent
    the order) and ``price``. ``waiting`` tells for the end of every second, side (buy, sell), rule and session whether an order was there.
    """

    fills: pd.DataFrame
    orders: pd.DataFrame
    waiting: np.ndarray


def simulate(m: arena.Market, rules: Sequence[str], length: int = SESSION, coin: float = 0.0, clock: float = np.inf, seed: int = 0) -> Run:
    """``coin`` is the chance of a fill per step without an adverse move, ``clock`` the average waiting time in steps."""
    sessions = len(m.mid) // length
    shape = (2, len(rules), sessions)  # side, rule, session
    front, middle, back, _, trades, timed, tossed = (np.array([r == name for r in rules])[None, :, None] for name in (*QUEUES, *DRAWN))
    queued, any_trade, moves_fill, drawn = middle | back, front | trades, ~trades & ~timed, bool((timed | tossed).any())
    sign, random = np.array([1, -1])[:, None, None], np.random.default_rng(seed)

    def split(bids: np.ndarray, asks: np.ndarray) -> np.ndarray:
        """Step, side, (every rule), session."""
        both = np.stack([bids, asks])[:, :sessions * length].astype(float)
        return np.ascontiguousarray(both.reshape(2, sessions, length).transpose(2, 0, 1))[:, :, None, :]

    # prices of the ask side are turned round, so that on both sides a higher price of one's own is a better one
    own, other, shown = split(m.bid, -m.ask), split(m.ask, -m.bid), split(m.bid_size, m.ask_size)
    low, high = (m.table[name].to_numpy(float) for name in ("sell_low", "buy_high"))
    reached = split(np.nan_to_num(low, nan=np.inf), np.nan_to_num(-high, nan=np.inf))
    volume, good = split(m.table["sell"].to_numpy(float), m.table["buy"].to_numpy(float)), split(m.good, m.good) > 0
    price, target = np.full(shape, np.nan), np.full(shape, np.nan)  # no order is a price of NaN: every comparison with it is false
    ahead, queue, until, position = np.zeros(shape), np.zeros(shape), np.zeros(shape), np.zeros(shape[1:], dtype=int)
    fills, orders, waiting = [], [], np.zeros((length // SECOND, *shape), dtype=bool)
    old = np.seterr(invalid="ignore", divide="ignore")
    try:
        for k in range(length):
            best, against, size = own[k], other[k], shown[k]
            # 1. the trades and the book of this step meet the orders that were there before it
            touch = reached[k] <= price
            sold = np.where(touch, volume[k], 0.0)
            filled = (((reached[k] < price) | (against <= price)) & moves_fill) | (touch & (any_trade | (queued & (sold > ahead))))
            if drawn:
                filled |= (touch & timed & (k >= until)) | (tossed & (price == price) & (random.random(shape) < coin))
            # 2. what waits before the others, exactly as in arena._queue
            after = np.where(best == price, size, np.where(best < price, 0.0, np.nan))  # NaN: a better price hides the queue
            hidden, rest, left = after != after, np.maximum(queue - sold, 0.0), np.maximum(ahead - sold, 0.0)
            stayed = np.minimum(after / np.maximum(rest, 1e-12), 1.0)
            share = np.where(middle & (stayed == stayed) & (left < np.inf), stayed, 1.0)
            ahead, queue = np.where(hidden, left, np.minimum(left * share, after)), np.where(hidden, rest, after)
            if filled.any():
                fills.append(_event(filled, price, k))
                position += filled[0].astype(int) - filled[1]
                price, target = np.where(filled, np.nan, price), np.where(filled, np.nan, target)  # an order just filled cannot be moved
            # 3. the decision of the step before arrives
            sent = target == target
            if sent.any():
                accepted = sent & (against > target)  # post only: refused when it would trade at once
                price = np.where(sent, np.where(accepted, target, np.nan), price)
                first = np.where(best == target, size, np.where(best < target, 0.0, np.nan))
                queue = np.where(accepted, first, queue)
                ahead = np.where(accepted, np.where(first == first, first, np.inf), ahead)
                if drawn:
                    until = np.where(accepted, k + random.exponential(clock, shape), until)
                orders.append(_event(accepted, target, k - 1))
            if k % SECOND == SECOND - 1:
                waiting[k // SECOND] = price == price
            # 4. new decisions: an order where one is missing, and one that follows the best price
            wanted = good[k] & (sign * position <= 0) & ((price != price) | (best > price) | (~moves_fill & (best < price)))
            target = np.where(wanted, best, np.nan)
    finally:
        np.seterr(**old)
    return Run(_events(fills, rules, length), _events(orders, rules, length), waiting)


def _event(there: np.ndarray, price: np.ndarray, step: int) -> tuple:
    side, rule, session = np.nonzero(there)
    side = 1 - 2 * side
    return rule, session, side, np.full(len(rule), step), side * price[there]


def _events(parts: List[tuple], rules: Sequence[str], length: int) -> pd.DataFrame:
    rule, session, side, step, price = (np.concatenate(x) for x in zip(*parts)) if parts else [np.array([])] * 5
    names = np.array(rules)[rule.astype(int)]
    return pd.DataFrame({"rule": names, "session": session.astype(int), "side": side, "step": (session * length + step).astype(int), "price": price})


# --------------------------------------------------------------- the numbers of the paper


def formula(up: float, down: float, rate: float) -> float:
    """Equation (3) for a buy order, as a loss: price steps that the mid-price falls in the step of the fill."""
    return (down - rate * up) / (down + rate * (1.0 - down))


def by_second(m: arena.Market, run: Run, rules: Sequence[str], length: int = SESSION) -> pd.DataFrame:
    """
    Section 4.1, one row per rule. The day is cut into whole seconds. ``adverse`` is the chance that the mid-price moves against an order,
    the average of P(D) for buy and P(U) for sell orders. ``rate`` is the share of the other seconds, with an order waiting at their
    start, in which it was filled (R), ``sure`` the same for the adverse ones, ``seen`` the average loss of the mid-price in the seconds
    with a fill, in price steps, and ``size`` the average adverse move.
    """
    tick, sessions = arena.tick(m), run.waiting.shape[3]
    ends = np.arange(SECOND - 1, sessions * length, SECOND).reshape(sessions, -1).T  # row at the end of each second, by session
    mid, good = m.mid[ends], m.good[ends]
    known = good[:-1] & good[1:]
    move = np.where(known, np.round(np.diff(mid, axis=0) / tick, 6), 0.0)
    against = np.stack([-move, move], axis=1)  # buy, sell: above zero is a loss
    out = []
    for i, rule in enumerate(rules):
        there = run.waiting[:-1, :, i, :] & known[:, None, :]
        done = np.zeros((length // SECOND, 2, sessions), dtype=bool)
        own = run.fills[run.fills["rule"] == rule]
        inside = own["step"].to_numpy() % length
        done[inside // SECOND, (own["side"].to_numpy() < 0).astype(int), own["session"].to_numpy()] = True
        filled, bad = done[1:] & there, against > 0
        adverse = bad[np.broadcast_to(known[:, None, :], bad.shape)].mean() if known.any() else np.nan
        rate, sure = _share(filled, there & ~bad), _share(filled, there & bad)
        out.append({"rule": rule, "adverse": adverse, "rate": rate, "sure": sure, "formula": formula(adverse, adverse, rate) if adverse > 0 else np.nan,
                    "seen": against[filled].mean() if filled.any() else np.nan, "size": against[bad].mean() if bad.any() else np.nan})
    return pd.DataFrame(out)


def _share(filled: np.ndarray, among: np.ndarray) -> float:
    return float(filled[among].mean()) if among.any() else np.nan


def after_fills(m: arena.Market, fills: pd.DataFrame, rules: Sequence[str]) -> pd.DataFrame:
    """
    One row per rule: ``half``, the distance from the order's price to the mid-price of the last book before the fill; ``drift_H``, the
    loss of the mid-price in the H seconds that begin with that book; ``moved``, the share of the fills whose step moved it against the
    order; ``later``, what the other fills lose in the rest of the first second, which no rule for the fill forces. In price steps;
    ``half_bp`` and ``drift_bp_1.0`` in basis points.
    """
    tick, before, side = arena.tick(m), fills["step"].to_numpy() - 1, fills["side"].to_numpy(float)
    mid, known = m.mid[before], m.good[before]
    found = {"half_bp": np.where(known, side * (mid / fills["price"].to_numpy() - 1.0) * 1e4, np.nan)}
    for h in AFTER:
        found[f"drift_bp_{h}"] = -side * arena.moved(m, h, before)
        found[f"drift_{h}"] = found[f"drift_bp_{h}"] * mid / 1e4 / tick
    found["half"] = np.where(known, side * (mid - fills["price"].to_numpy()) / tick, np.nan)
    first = found[f"drift_{AFTER[0]}"]
    found["moved"] = np.where(np.isfinite(first), first > 1e-6, np.nan)
    found["later"] = np.where(first <= 1e-6, found["drift_1.0"] - first, np.nan)
    return pd.DataFrame(found).groupby(fills["rule"].to_numpy()).mean().reindex(rules).rename_axis("rule").reset_index()


def profits(m: arena.Market, run: Run, rules: Sequence[str], length: int = SESSION) -> pd.DataFrame:
    """
    One row per rule: ``orders``, ``fills``, ``gross``, the profit of the day per fill with what is left at the end of each half-hour
    valued at the mid-price, ``left``, the units that had to be closed per fill, and ``close``, what a market order of 10,000 dollars pays for
    that per fill. Basis points of the price at the start, before fees.
    """
    sessions = len(m.mid) // length
    good = m.good[:sessions * length].reshape(sessions, length)
    last = np.arange(sessions) * length + np.where(good, np.arange(length), 0).max(axis=1)
    start = m.mid[np.arange(sessions) * length + good.argmax(axis=1)]
    buying, selling = arena.crossing(m)
    own = run.fills[good.any(axis=1)[run.fills["session"].to_numpy()]]
    session, side = own["session"].to_numpy(), own["side"].to_numpy(float)
    own = own.assign(gain=side * (m.mid[last[session]] - own["price"].to_numpy()) / start[session] * 1e4)
    out = []
    for rule in rules:
        mine = own[own["rule"] == rule]
        left = np.bincount(mine["session"], mine["side"], sessions)
        cost = np.where(left > 0, selling[last], np.where(left < 0, buying[last], 0.0))
        n = len(mine)
        out.append({"rule": rule, "orders": int((run.orders["rule"] == rule).sum()), "fills": n, "gross": mine["gain"].sum() / n if n else np.nan,
                    "left": np.abs(left).sum() / n if n else np.nan, "close": np.abs(left) @ cost / n if n else np.nan})
    return pd.DataFrame(out)


# ----------------------------------------------------------------- one contract and day


def day(m: arena.Market) -> pd.DataFrame:
    """Everything above for all seven rules, one row per rule."""
    first = simulate(m, QUEUES)
    parts = [_joined(m, first, QUEUES)]
    base = parts[0].set_index("rule").loc["middle"]
    if base["fills"] > 0:
        coin, clock = rates(m, first)
        parts.append(_joined(m, simulate(m, DRAWN, coin=coin, clock=clock, seed=crc32(f"{m.symbol} {m.day:%Y-%m-%d}".encode())), DRAWN))
    out = pd.concat(parts, ignore_index=True)
    step, spread, mid = arena.tick(m), (m.ask - m.bid)[m.good], m.mid[m.good]
    if not len(mid):
        return out.assign(tick_bp=np.nan, one_step=np.nan)
    return out.assign(tick_bp=step / mid.mean() * 1e4, one_step=float((np.round(spread / step) == 1).mean()))


def _joined(m: arena.Market, run: Run, rules: Sequence[str]) -> pd.DataFrame:
    out = profits(m, run, rules)
    for part in (after_fills(m, run.fills, rules), by_second(m, run, rules)):
        out = out.merge(part, on="rule")
    return out


def rates(m: arena.Market, run: Run, length: int = SESSION) -> tuple:
    """
    Calibration on the fills of ``middle``, without cutting the day into seconds, as in section 5. The coin: fills without an adverse move per
    step in which an order waited. The clock: the average time between two fills, in steps.
    """
    own = run.fills[run.fills["rule"] == "middle"]
    step, side = own["step"].to_numpy(), own["side"].to_numpy(float)
    against = side * (m.mid[step] - m.mid[step - 1]) < 0
    waited = run.waiting[:, :, QUEUES.index("middle"), :].sum() * SECOND  # order-steps, from the end of every second
    return float((~against).sum() / max(waited, 1)), float(run.waiting.shape[3] * length / len(own))


def run_over(m: arena.Market) -> np.ndarray:
    """
    For the yardstick: -1 when an order at the best bid of the step before was passed by the price in this step, 1 for one at the best ask,
    0 when none or both were. A trader who copies it stands on the other side of the maker's worst fills.
    """
    bid, ask = np.append(np.nan, m.bid[:-1]), np.append(np.nan, m.ask[:-1])
    with np.errstate(invalid="ignore"):
        bought = (m.ask <= bid) | (m.table["sell_low"].to_numpy(float) < bid)
        sold = (m.bid >= ask) | (m.table["buy_high"].to_numpy(float) > ask)
    return sold.astype(float) - bought


def reader(symbol: str, stamp: str):
    """What ``sources.cached`` needs to make the rows of a contract and day."""
    return lambda: day(arena.market(symbol, stamp))


def flat(rows: pd.DataFrame) -> Dict[str, float]:
    """One row per rule becomes one row: ``fills_back`` and so on."""
    common = {name: float(rows[name].iloc[0]) for name in ("tick_bp", "one_step", "adverse", "size")}
    return common | {f"{column}_{row['rule']}": float(row[column]) for _, row in rows.iterrows()
                     for column in rows.columns if column not in ("rule", *common)}
