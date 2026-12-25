"""
Pairs trading with the distance rule, as described in the thesis behind the article (Fil 2019, sections 3.1 and 3.3).

In a formation period the price changes of every coin are divided by their own standard deviation and added up. The spread of a
pair is the difference of two such sums. In the trading period the pair is opened when the spread is more than two of its standard deviations
away from its mean, one dollar long in the coin that fell behind and one dollar short in the other, and closed when the spread is back at
its mean or the period ends. Mean and standard deviations come from the formation period only.
"""

from itertools import combinations
from typing import NamedTuple, Optional, Tuple

import numpy as np


class Rule(NamedTuple):
    formation: int  # bars
    trading: int  # bars
    lag: int = 1  # bars between the signal and the trade
    threshold: float = 2.0


class Outcome(NamedTuple):
    """One value per pair of coins, for one trading period."""

    first: np.ndarray  # positions of the two coins
    second: np.ndarray
    distance: np.ndarray  # sum of squared differences in the formation period; small is alike
    gain: np.ndarray  # profit on a dollar long and a dollar short, before costs; 0 when nothing was opened
    trades: np.ndarray  # pairs opened and closed again
    met: np.ndarray  # trades closed because the spread came back, not because the time was over
    held: np.ndarray  # bars with an open position


def period(signal: np.ndarray, long_at: np.ndarray, short_at: np.ndarray, rule: Rule, paid: Optional[np.ndarray] = None,
           number: Optional[int] = None) -> Outcome:
    """
    ``signal`` has the prices that everybody sees, bars by coins, first the formation and then the trading period.

    ``long_at`` and ``short_at`` have the prices at which one buys and sells; only their trading period is used. Give the same array
    three times to trade at the prices of the signal. ``paid`` has the funding that a long position pays at the end of each bar, as a share
    of its value. With ``number`` only so many pairs are traded, those that moved most alike.
    A coin with a missing price in the formation period takes no part; one that leaves later is traded up to its last price.
    """
    n = rule.formation
    known = np.flatnonzero(~np.isnan(signal[: n + 1]).any(axis=0))
    change = np.diff(np.log(signal[:, known]), axis=0, prepend=np.nan)
    change[0] = 0.0
    moves = change[1:n].std(axis=0) > 0
    known, change = known[moves], change[:, moves]
    index = np.cumsum((change - change[1:n].mean(axis=0)) / change[1:n].std(axis=0), axis=0)
    index -= index[0].copy()  # both coins start at zero
    pairs = np.array(list(combinations(range(len(known)), 2)), dtype=int).reshape(-1, 2)
    first, second = pairs[:, 0], pairs[:, 1]
    gaps = index[:, first] - index[:, second]
    distance = np.square(gaps[:n]).sum(axis=0)
    if number is not None:
        near = nearest(distance, number)
        first, second, gaps, distance = first[near], second[near], gaps[:, near], distance[near]
    z = (gaps[n:] - gaps[:n].mean(axis=0)) / gaps[:n].std(axis=0)
    buy, sell = long_at[-rule.trading:, known], short_at[-rule.trading:, known]
    fund = np.zeros_like(buy) if paid is None else paid[-rule.trading:, known]
    owed = np.cumsum(fund, axis=0) - fund  # before the end of each bar
    there = np.logical_and.accumulate(~np.isnan(gaps[n:]), axis=0).sum(axis=0)  # bars until one of the two leaves
    done = [_pair(z[:there[k], k], buy[:, a], sell[:, a], buy[:, b], sell[:, b], owed[:, a] - owed[:, b], rule)
            for k, (a, b) in enumerate(zip(first, second))]
    gain, trades, met, held = np.array(done, dtype=float).reshape(-1, 4).T
    return Outcome(known[first], known[second], distance, gain, trades.astype(int), met.astype(int), held.astype(int))


def _pair(z: np.ndarray, buy_a: np.ndarray, sell_a: np.ndarray, buy_b: np.ndarray, sell_b: np.ndarray, owed: np.ndarray,
          rule: Rule) -> Tuple[float, int, int, int]:
    """Profit of all trades of one pair, their number, those that came back and the bars held."""
    end, at, total, count, met, held = len(z) - 1, 0, 0.0, 0, 0, 0
    wide = np.flatnonzero(np.abs(z) > rule.threshold)
    while True:
        k = np.searchsorted(wide, at)
        if k == len(wide) or wide[k] + rule.lag >= end:
            return total, count, met, held
        opened = wide[k]
        side = np.sign(z[opened])  # 1: the first coin is dear, sell it and buy the second
        back = np.flatnonzero(z[opened:] * side <= 0)
        closed = opened + back[0] if len(back) else end
        go_in, go_out = opened + rule.lag, min(closed + rule.lag, end)
        if go_out > go_in:
            if side > 0:
                total += sell_b[go_out] / buy_b[go_in] - buy_a[go_out] / sell_a[go_in]
            else:
                total += sell_a[go_out] / buy_a[go_in] - buy_b[go_out] / sell_b[go_in]
            total += side * (owed[go_out] - owed[go_in])
            count, met, held = count + 1, met + len(back[:1]), held + go_out - go_in
        at = closed + 1


def nearest(distance: np.ndarray, number: int = 20) -> np.ndarray:
    """The pairs that moved most alike in the formation period."""
    return np.argsort(distance, kind="stable")[:number]


def per_traded_pair(outcome: Outcome, cost: float = 0.0, chosen: Optional[np.ndarray] = None) -> float:
    """Average profit of the pairs that were traded, after ``cost`` for each trade; the return on employed capital of the thesis."""
    chosen = np.arange(len(outcome.gain)) if chosen is None else chosen
    used = chosen[outcome.trades[chosen] > 0]
    return float((outcome.gain[used] - cost * outcome.trades[used]).mean()) if len(used) else 0.0
