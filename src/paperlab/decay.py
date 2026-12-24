"""
How much of an effect is left after the paper's sample, and the verdicts.

The rules are the same for every study and are applied by code, never by hand. Every word
needs evidence: a test that fails to find something is reported as not knowing. Estimates are
measured from the value that means "no effect" and are positive when they agree with the paper.
"""

import math
from typing import Any, Dict, Optional, Tuple

from scipy.optimize import brentq

from paperlab import stats
from paperlab.stats import Test

SIGNIFICANCE = 0.05  # one-sided: "smaller than before" and "more or less than half" have a direction
MINIMUM_OBSERVATIONS = 24
REPRODUCTION_RANGE = (0.75, 1.0 / 0.75)  # ours divided by published

REPRODUCED, PARTLY, NOT_REPRODUCED, NOT_TESTABLE = "reproduced", "partly", "not reproduced", "not testable"
HOLDS, DECAYED, POSITIVE = "holds", "decayed", "still positive"
MOSTLY_GONE, INCONCLUSIVE, REVERSED = "mostly gone", "inconclusive", "reversed"
PRESENT, ABSENT = "present", "absent"  # another market: no size to compare with
NO_BASE, TOO_FEW = "nothing to follow", "too few data"
TRADABLE, NOT_SHOWN, LOSES = "yes", "not shown", "no"
NOT_A_STRATEGY, NOT_TESTED = "not a strategy", "not tested"


def half_life(kept: float, start: float, end: float) -> float:
    """
    Half-life in years of an exponential decay that begins at time zero.

    ``kept`` is the average share of the effect seen between ``start`` and ``end`` years
    later. Infinite if nothing was lost, 0 if nothing was left.
    """
    if kept >= 1.0:
        return math.inf
    if kept <= 0.0:
        return 0.0
    start = max(start, 0.0)

    def excess(log_life: float) -> float:
        rate = math.log(2.0) / math.exp(log_life)
        width = rate * (end - start)
        average = math.exp(-rate * start) * (-math.expm1(-width) / width if width > 1e-12 else 1.0)
        return average - kept

    low, high = math.log(end) - 25.0, math.log(end) + 14.0  # beyond a million times the window: no decay
    if excess(high) < 0:
        return math.inf
    return 0.0 if excess(low) > 0 else math.exp(brentq(excess, low, high))


def compare(before: Test, after: Test, start: float, end: float) -> Dict[str, Any]:
    """The decay between two windows that do not overlap; ``start`` and ``end`` in years after the first."""
    base = before.estimate > 0
    interval = stats.ratio_interval(after, before) if base else None
    kept = after.estimate / before.estimate if base else None
    drop = stats.difference(before, after)
    halving = stats.combined(before, after, -1.0)
    known = after.std_error > 0
    return {
        "kept": kept,
        "kept_interval": interval,
        "drop": drop.estimate,
        "drop_t": drop.t,
        "drop_p": stats.p_one_sided(drop),
        "half_life_years": None if kept is None else half_life(kept, start, end),
        "half_life_interval": None if interval is None else tuple(half_life(k, start, end) for k in interval),
        "power": stats.power(before.estimate, after) if known and base else None,
        "power_of_halving": stats.power(0.5 * before.estimate, halving, 1.0 - 2.0 * SIGNIFICANCE) if known and base else None,
        "detectable": stats.detectable_effect(after) if known else None,
    }


def judge_reproduction(published: float, published_t: Optional[float], ours: Optional[Test]) -> str:
    """Same sign and similar size, and above zero here too unless the paper's own number was not."""
    if ours is None or not ours.std_error > 0:
        return NOT_TESTABLE
    clear = ours.interval()[0] > 0
    needed = published_t is None or abs(published_t) >= 1.96
    low, high = REPRODUCTION_RANGE
    close = low <= ours.estimate / abs(published) <= high
    if close and (clear or not needed):
        return REPRODUCED
    return PARTLY if ours.estimate > 0 and (close or clear) else NOT_REPRODUCED


def judge_after(before: Test, after: Test) -> str:
    """
    What the later data prove about an effect that was there in the sample.

    =================  ===================================================================
    nothing to follow  not above zero in the sample
    decayed            above zero, and smaller than in the sample
    holds              above zero, and more than half of the effect in the sample
    still positive     above zero, but neither of the two can be shown
    mostly gone        not above zero, and less than half of the effect in the sample
    inconclusive       not above zero, and half or more may still be there
    reversed           below zero
    =================  ===================================================================
    """
    if after.n < MINIMUM_OBSERVATIONS or not after.std_error > 0:
        return TOO_FEW
    if not before.interval()[0] > 0:
        return NO_BASE
    low, high = after.interval()
    if high < 0:
        return REVERSED
    against_half = stats.combined(after, before, -0.5)
    if low > 0:
        if stats.p_one_sided(stats.difference(before, after)) < SIGNIFICANCE:
            return DECAYED
        return HOLDS if stats.p_one_sided(against_half) < SIGNIFICANCE else POSITIVE
    return MOSTLY_GONE if stats.tail(-against_half.t, against_half.freedom) < SIGNIFICANCE else INCONCLUSIVE


def judge_elsewhere(published: Optional[float], after: Test) -> str:
    """
    The verdict when the paper's own data cannot be had and another market or period is used.

    ``present`` is above zero, ``absent`` not above zero and less than half of the published size,
    ``reversed`` below zero. A smaller size alone is not called decay: it may come from the market
    and not from time.
    """
    if after.n < MINIMUM_OBSERVATIONS or not after.std_error > 0:
        return TOO_FEW
    low, high = after.interval()
    if high < 0:
        return REVERSED
    if low > 0:
        return PRESENT
    less_than_half = published is not None and after.interval(1.0 - 2.0 * SIGNIFICANCE)[1] < 0.5 * abs(published)
    return ABSENT if less_than_half else INCONCLUSIVE


def judge_tradable(net_after: Optional[Test]) -> str:
    """Whether the version after trading costs earned something after the sample."""
    if net_after is None:
        return NOT_A_STRATEGY
    if net_after.n < MINIMUM_OBSERVATIONS or not net_after.std_error > 0:
        return TOO_FEW
    low, high = net_after.interval()
    return TRADABLE if low > 0 else LOSES if high < 0 else NOT_SHOWN


def years_between(first: Any, last: Any) -> float:
    return (last - first).total_seconds() / (365.25 * 86400.0)


Interval = Optional[Tuple[float, float]]
