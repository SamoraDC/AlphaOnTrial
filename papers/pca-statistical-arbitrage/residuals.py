"""
The signal of Avellaneda and Lee: how far the part of a price that the market does not explain is from its own middle.

At every step the last ``WINDOW`` returns of the contracts that take part give the common factors (principal components of their correlations,
section 2.1), what each contract owes to them, and a residual. The sum of the residuals is read as a process that is pulled back to
a middle (appendix); its distance from the middle in standard deviations is the s-score. Everything is known at the step.
"""

from typing import Dict, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

WINDOW = 60  # steps for the factors, the sensitivities and the process; section 4 has 60 days
SLOWEST = 30.0  # steps: a residual that needs longer to come back is not traded
OPEN, CLOSE_SHORT, CLOSE_LONG = 1.25, 0.75, 0.50  # section 4.1


class Scores(NamedTuple):
    score: np.ndarray  # NaN where the process does not come back fast enough
    hedge: np.ndarray  # row i: dollars in every contract that carry the common moves of one dollar of contract i
    factors: int
    time: np.ndarray  # steps the residual needs to come back


def scores(returns: np.ndarray, explained: Optional[float] = 0.55, fixed: int = 1, drift: bool = True) -> Scores:
    """
    ``returns``: steps by contracts, the newest last. As many factors as explain that share of the variance, or a fixed number.

    With the constant of the article (``drift``) the sum of the residuals starts and ends at zero; without it the sum is the price itself
    after the common moves.
    """
    n, count = returns.shape
    deviation = returns.std(axis=0, ddof=1)
    y = (returns - returns.mean(axis=0)) / deviation
    size, vectors = np.linalg.eigh(y.T @ y / (n - 1))
    size, vectors = size[::-1], vectors[:, ::-1]
    m = fixed if explained is None else int(np.searchsorted(np.cumsum(size) / count, explained) + 1)
    amounts = vectors[:, :m] / deviation[:, None]  # dollars of the factor portfolio in each contract, equation 9
    design = np.column_stack([np.full(n, float(drift)), returns @ amounts])
    slope = np.linalg.lstsq(design, returns, rcond=None)[0]
    path = np.cumsum(returns - design @ slope, axis=0)
    x, z = path[:-1], path[1:]
    centred = x - x.mean(axis=0)
    b = (centred * z).sum(axis=0) / (centred**2).sum(axis=0)
    a = z.mean(axis=0) - b * x.mean(axis=0)
    noise = (z - a - b * x).var(axis=0, ddof=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        time = np.where((b > 0) & (b < 1), -1.0 / np.log(b), np.inf)
        fast = time < SLOWEST
        middle = a / (1.0 - b)
        middle = middle - (middle[fast].mean() if fast.any() else 0.0)  # equation 18
        score = np.where(fast, (path[-1] - middle) / np.sqrt(noise / (1.0 - b**2)), np.nan)
    return Scores(score, slope[1:].T @ amounts.T, m, time)


def side(now: np.ndarray, score: np.ndarray) -> np.ndarray:
    """The next side of each contract (-1, 0, 1); without a score there is no position."""
    long = ((now > 0) & (score <= -CLOSE_LONG)) | (score < -OPEN)
    short = ((now < 0) & (score >= CLOSE_SHORT)) | (score > OPEN)
    return long.astype(float) - short.astype(float)


def positions(returns: pd.DataFrame, member: pd.DataFrame, share: float, **how) -> Tuple[pd.DataFrame, Dict[str, pd.DataFrame]]:
    """
    Wanted shares of the capital, step by step: ``share`` in every contract with a position, and against it what carries its common
    moves. A contract needs a return in each step of the window. Also the side, the score and the number of factors. ``how``: see ``scores``.
    """
    values, takes = returns.to_numpy(), member.to_numpy()
    held, sides, seen = np.zeros(values.shape), np.zeros(values.shape), np.full(values.shape, np.nan)
    line = pd.DataFrame(np.nan, returns.index, ["factors", "time"])
    now = np.zeros(values.shape[1])
    for t in range(WINDOW, len(values)):
        window = values[t - WINDOW + 1: t + 1]
        use = np.flatnonzero(takes[t] & np.isfinite(window).all(axis=0))
        use = use[window[:, use].std(axis=0) > 0]
        after = np.zeros_like(now)
        if len(use) >= 10:
            found = scores(window[:, use], **how)
            after[use] = side(now[use], found.score)
            held[t, use] = share * (after[use] - after[use] @ found.hedge)
            seen[t, use], line.iloc[t] = found.score, (found.factors, np.median(found.time))
        now = after
        sides[t] = after
    shape = {"index": returns.index, "columns": returns.columns}
    return pd.DataFrame(held, **shape), {"side": pd.DataFrame(sides, **shape), "score": pd.DataFrame(seen, **shape), "line": line}
