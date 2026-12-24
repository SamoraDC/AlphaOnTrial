"""
How much of an effect is left after the paper's sample, and the verdicts.

The rules are the same for every study and are applied by code, never by hand.
Estimates are oriented so that a positive number agrees with the paper.
"""

import math
from typing import Any, Dict, Optional, Tuple

from scipy.optimize import brentq

from paperlab import stats
from paperlab.stats import Test

DECAY_SIGNIFICANCE = 0.05  # one-sided: the direction "smaller than before" is fixed in advance
REPRODUCTION_RANGE = (0.75, 1.0 / 0.75)  # ours divided by published

REPRODUCED, PARTLY, NOT_REPRODUCED, NOT_TESTABLE = "reproduced", "partly", "not reproduced", "not testable"
HOLDS, DECAYED, VANISHED = "holds", "decayed", "vanished"
INCONCLUSIVE, REVERSED = "inconclusive", "reversed"
TRADABLE, NOT_TRADABLE, NOT_A_STRATEGY = "yes", "no", "not a strategy"


def half_life(kept: float, years: float) -> float:
    """
    Half-life in years of an exponential decay that starts at the end of the sample.

    ``kept`` is the average effect over the following ``years``, as a share of the
    effect in the sample. Infinite if nothing was lost, 0 if nothing was left.
    """
    if kept >= 1.0:
        return math.inf
    if kept <= 0.0:
        return 0.0

    def excess(log_life: float) -> float:
        rate = math.log(2.0) * years / math.exp(log_life)
        return -math.expm1(-rate) / rate - kept

    return math.exp(brentq(excess, math.log(years) - 14.0, math.log(years) + 14.0))


def compare(before: Test, after: Test, years: float) -> Dict[str, Any]:
    """The decay between two windows that do not overlap."""
    change = stats.difference(before, after)
    kept = after.estimate / before.estimate if before.estimate > 0 else None
    interval = stats.ratio_interval(after, before) if before.estimate > 0 else None
    return {
        "kept": kept,
        "kept_interval": interval,
        "drop": change.estimate,
        "drop_t": change.t,
        "drop_p": stats.p_one_sided(change.t),
        "half_life_years": None if kept is None else half_life(kept, years),
        "half_life_interval": None if interval is None else tuple(half_life(k, years) for k in interval),
        "power": stats.power(before.estimate, after.std_error) if after.std_error > 0 else None,
        "detectable": stats.detectable_effect(after.std_error),
    }


def judge_reproduction(published: float, published_t: Optional[float], ours: Optional[Test]) -> str:
    """Same sign, similar size and, if the paper's number was significant, significant here too."""
    if ours is None:
        return NOT_TESTABLE
    significant = published_t is None or abs(published_t) < 1.96 or ours.t >= 1.96
    low, high = REPRODUCTION_RANGE
    close = low <= ours.estimate / abs(published) <= high
    if close and significant:
        return REPRODUCED
    return PARTLY if ours.estimate > 0 and (close or significant) else NOT_REPRODUCED


def judge_after(before: Test, after: Test) -> str:
    """
    Two questions: is the later effect above zero, and is it smaller than before?

    ================  ===================  ==================
    after the sample  not clearly smaller  clearly smaller
    ================  ===================  ==================
    above zero        holds                decayed
    not above zero    inconclusive         vanished
    below zero        reversed             reversed
    ================  ===================  ==================
    """
    low, high = after.interval()
    if high < 0:
        return REVERSED
    smaller = stats.p_one_sided(stats.difference(before, after).t) < DECAY_SIGNIFICANCE
    if low > 0:
        return DECAYED if smaller else HOLDS
    return VANISHED if smaller else INCONCLUSIVE


def judge_tradable(net_after: Optional[Test]) -> str:
    """Whether the version after trading costs was above zero after the sample."""
    if net_after is None:
        return NOT_A_STRATEGY
    return TRADABLE if net_after.interval()[0] > 0 else NOT_TRADABLE


def years_between(first: Any, last: Any) -> float:
    return (last - first).days / 365.25


Interval = Optional[Tuple[float, float]]
