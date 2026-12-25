"""
The strategies of Kakushadze and Serur that need nothing but prices, volume and the interest between longs and shorts.

Every rule is a function of the market up to the row and gives the wanted share of the capital in each contract. ``number`` is
the section of the book. What the book counts in months is counted in weeks here (``WEEK``); what it counts in days stays.
Where it names an example, the example is taken. Formation is twelve everywhere, also where the book allows six to twelve; of the
range for a long average (100 to 200 days) and of that for the time of holding (1 to 3 months) the lower end is taken.

A row is a midnight. The newest close is the price of now, t = 0 in the book. Where a rule compares that price with an average, a
channel or a pivot, these end with the day before (note to equation 321). All other averages end with the newest close.
"""

from typing import Callable, Dict, List, NamedTuple

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.linalg import solveh_banded

from paperlab import board

WEEK = 7
FORMATION, SKIPPED = 12, 1  # "months" of section 3.1
DECILE = 0.1
Table = pd.DataFrame


class Market(NamedTuple):
    """Rows are days, columns contracts. ``carry`` is what a long position received per day, ``member`` who takes part."""

    close: Table
    high: Table
    low: Table
    value: Table  # dollars
    volume: Table  # coins, which stand for the shares or contracts of the book
    carry: Table
    member: Table
    returns: Table  # of the day
    index: pd.Series  # return of all members in equal parts


class Rule(NamedTuple):
    number: str
    name: str
    family: str
    weights: Callable[[Market], Table]


RULES: List[Rule] = []


def rule(number: str, name: str, family: str) -> Callable:
    def add(weights: Callable[[Market], Table]) -> Callable[[Market], Table]:
        RULES.append(Rule(number, name, family, weights))
        return weights

    return add


def market(b: board.Board, member: Table) -> Market:
    close, high, low, value, volume, paid = (x.reindex(columns=member.columns) for x in (b.close, b.high, b.low, b.value, b.volume, b.paid))
    returns = close / close.shift(1) - 1.0
    yesterday = member.shift(1, fill_value=False)
    return Market(close, high, low, value, volume, -paid, member, returns, returns.where(yesterday).mean(axis=1).fillna(0.0))


# ------------------------------------------------------------------- the ways to hold


def ends(signal: Table, m: Market, share: float = DECILE) -> Table:
    """Buy the highest and sell the lowest tenth of the members, half of the capital on each side."""
    return board.spread_weights(signal, m.member, share)


def against(value: Table, m: Market) -> Table:
    """Sell what is above the average of the members and buy what is below, in proportion to the distance (equation 297)."""
    return board.neutral_weights(-value, m.member)


def alone(side: Table, m: Market) -> Table:
    """Each contract on its own: the same part of the capital for every member, long, short or nothing."""
    return side.where(m.member).fillna(0.0).div(m.member.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)


def kept(weights: Table, days: int) -> Table:
    """Hold each choice for ``days``: every day the same small part of the money is placed anew (Jegadeesh and Titman)."""
    return weights.rolling(days, min_periods=1).sum() / days


def whole(weights: Table) -> Table:
    """Scaled so that the absolute shares add up to one."""
    return weights.div(weights.abs().sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)


def table(values: np.ndarray, m: Market) -> Table:
    return pd.DataFrame(values, m.close.index, m.close.columns)


def past_return(m: Market, weeks: int, skipped: int = 0) -> Table:
    """Return of ``weeks`` that ended ``skipped`` weeks ago; a price may be missing for two days."""
    prices = m.close.ffill(limit=2)
    return prices.shift(WEEK * skipped) / prices.shift(WEEK * (skipped + weeks)) - 1.0


def steadiness(weeks: Callable[[int], np.ndarray]) -> np.ndarray:
    """Average over deviation (equation 269) of the weekly returns ``weeks(0)`` ... of the formation, the newest first."""
    total = squares = 0.0
    for k in range(FORMATION):
        total, squares = total + weeks(k), squares + weeks(k) ** 2
    average = total / FORMATION
    with np.errstate(invalid="ignore", divide="ignore"):
        return average / np.sqrt((squares - FORMATION * average**2) / (FORMATION - 1))


def sma(prices: Table, days: int) -> Table:
    return prices.rolling(days, min_periods=days).mean()


def before(average: Table) -> Table:
    """The average as it stood a day earlier: equation 319 ends with t = 1, the day before the price of t = 0."""
    return average.shift(1)


def deviation(m: Market, days: int) -> Table:
    return m.returns.rolling(days, min_periods=days).std()


# ------------------------------------------------------------------- winners and losers


@rule("3.1", "Price momentum", "momentum")
def price_momentum(m: Market) -> Table:
    return kept(ends(past_return(m, FORMATION, SKIPPED), m), WEEK)


@rule("3.1", "Price momentum per unit of risk", "momentum")
def smooth_momentum(m: Market) -> Table:
    return kept(ends(table(steadiness(lambda k: past_return(m, 1, SKIPPED + k).to_numpy()), m), m), WEEK)


@rule("3.7", "Residual momentum", "momentum")
def residual_momentum(m: Market) -> Table:
    """36 weeks give the sensitivity to the market, the newest 12 of them what is left of the return."""
    level = (1.0 + m.index).cumprod()

    def weeks(k: int) -> List[np.ndarray]:
        ahead, back = WEEK * (SKIPPED + k), WEEK * (SKIPPED + k + 1)
        return [past_return(m, 1, SKIPPED + k).to_numpy(), (level.shift(ahead) / level.shift(back) - 1.0).to_numpy()[:, None]]

    sy = sx = sxx = sxy = 0.0
    for k in range(36):
        y, x = weeks(k)
        sy, sx, sxx, sxy = sy + y, sx + x, sxx + x * x, sxy + x * y
    with np.errstate(invalid="ignore", divide="ignore"):  # no market yet
        slope = (sxy - sx * sy / 36.0) / (sxx - sx * sx / 36.0)
    return kept(ends(table(steadiness(lambda k: weeks(k)[0] - slope * weeks(k)[1]), m), m), WEEK)


@rule("4.1.1", "Momentum with a moving average as filter", "momentum")
def filtered_momentum(m: Market) -> Table:
    chosen, average = ends(past_return(m, FORMATION), m), before(sma(m.close, 100))
    return kept(chosen.where(((chosen > 0) & (m.close > average)) | ((chosen < 0) & (m.close < average)), 0.0), WEEK)


@rule("4.1.2", "Dual momentum", "momentum")
def dual_momentum(m: Market) -> Table:
    """The best tenth, and only while the whole market stands above its average of 100 days; otherwise nothing."""
    level = (1.0 + m.index).cumprod()
    rising = level > before(sma(level, 100))
    return kept(whole(ends(past_return(m, FORMATION), m).clip(lower=0.0)).where(rising, 0.0), WEEK)


def against_market(m: Market, days: int = FORMATION * WEEK) -> Dict[str, Table]:
    """Intercept, slope and share of the variance explained by the market, from the daily returns of the last ``days``."""
    x, y = m.index, m.returns
    n = {"window": days, "min_periods": days}
    mx, my = x.rolling(**n).mean(), y.rolling(**n).mean()
    cov = y.mul(x, axis=0).rolling(**n).mean().sub(my.mul(mx, axis=0))
    vx, vy = (x**2).rolling(**n).mean() - mx**2, (y**2).rolling(**n).mean() - my**2
    slope = cov.div(vx, axis=0)
    return {"alpha": my - slope.mul(mx, axis=0), "slope": slope, "r2": slope * cov / vy.where(vy > 1e-14), "rest": (vy - slope * cov).clip(lower=0.0)}


@rule("4.2", "Rotation by alpha", "momentum")
def alpha_rotation(m: Market) -> Table:
    return kept(ends(against_market(m)["alpha"], m), WEEK)


@rule("4.3", "R squared and alpha", "momentum")
def r_squared(m: Market) -> Table:
    """The fifth that follows the market least, of it the fifth with the highest alpha, against the opposite corner."""
    line = against_market(m)
    r2, alpha = line["r2"].where(m.member), line["alpha"].where(m.member)
    place = r2.rank(axis=1, pct=True)
    loners, followers = alpha.where(place <= 0.2), alpha.where(place > 0.8)
    long = (loners.rank(axis=1, pct=True) > 0.8).astype(float)
    short = (followers.rank(axis=1, pct=True) <= 0.2).astype(float)
    both = (long.sum(axis=1) > 0) & (short.sum(axis=1) > 0)
    return kept((0.5 * whole(long) - 0.5 * whole(short)).where(both, 0.0), WEEK)


# ------------------------------------------------------------------- trends, each contract alone


def weighted(prices: Table, shares: np.ndarray) -> Table:
    """Sum of the last prices times ``shares``, whose first number belongs to the newest price."""
    values, out = prices.to_numpy(), np.zeros(prices.shape)
    for k, share in enumerate(shares[: len(values)]):
        out[k:] += share * values[: len(values) - k]
    out[: len(shares) - 1] = np.nan
    return pd.DataFrame(out, prices.index, prices.columns)


def crossing(fast: Table, slow: Table) -> Table:
    return np.sign(fast - slow).where(fast.notna() & slow.notna())


@rule("3.11", "Price against its average of 30 days", "trend")
def one_average(m: Market) -> Table:
    return alone(crossing(m.close, before(sma(m.close, 30))), m)


@rule("3.11", "Price against its exponential average", "trend")
def one_exponential(m: Market) -> Table:
    shares = (29.0 / 31.0) ** np.arange(30)  # (T - 1) / (T + 1), footnote 223
    return alone(crossing(m.close, before(weighted(m.close, shares / shares.sum()))), m)


@rule("3.12", "Two averages, 10 and 30 days", "trend")
def two_averages(m: Market) -> Table:
    return alone(crossing(sma(m.close, 10), sma(m.close, 30)), m)


@rule("3.12", "Two averages with a stop at 2%", "trend")
def two_averages_with_stop(m: Market) -> Table:
    side = crossing(sma(m.close, 10), sma(m.close, 30))
    return alone(side.where(~((side * m.returns) < -0.02), 0.0), m)


@rule("3.13", "Three averages, 3, 10 and 21 days", "trend")
def three_averages(m: Market) -> Table:
    a, b, c = (sma(m.close, days).to_numpy() for days in (3, 10, 21))
    return alone(table(state(enter=np.where((a > b) & (b > c), 1.0, np.where((a < b) & (b < c), -1.0, 0.0)), stay_long=a > b, stay_short=a < b), m), m)


def state(enter: np.ndarray, stay_long: np.ndarray, stay_short: np.ndarray) -> np.ndarray:
    """A side that begins where ``enter`` says so and lasts as long as its condition to stay holds."""
    out, now = np.zeros_like(enter), np.zeros(enter.shape[1])
    for t in range(len(enter)):
        now = np.where(((now > 0) & stay_long[t]) | ((now < 0) & stay_short[t]), now, 0.0)
        now = np.where(enter[t] != 0, enter[t], now)
        out[t] = now
    return out


@rule("8.1", "Two averages of the smoothed price", "trend")
def smoothed_averages(m: Market) -> Table:
    """The filter of Hodrick and Prescott on 36 weeks of days that are over, then the averages of 10 and 30 days."""
    return alone(np.sign(weighted(m.close, HP[::-1])), m)


def hodrick_prescott(days: int = 36 * WEEK, per_year: float = 365.0, fast: int = 10, slow: int = 30) -> np.ndarray:
    """What each price of the window adds to the difference of the two averages of the smooth part (equation 438)."""
    strength = 100.0 * per_year**2
    second = np.zeros((days - 2, days))
    rows = np.arange(days - 2)
    second[rows, rows], second[rows, rows + 1], second[rows, rows + 2] = 1.0, -2.0, 1.0
    full = np.eye(days) + strength * second.T @ second
    bands = np.stack([np.r_[np.diag(full, k), np.zeros(k)] for k in range(3)])
    wanted = np.zeros(days)
    wanted[-fast:] += 1.0 / fast
    wanted[-slow:] -= 1.0 / slow
    return solveh_banded(bands, wanted, lower=True)


HP = hodrick_prescott()


@rule("10.4", "Sign of the past return over risk", "trend")
def trend_following(m: Market) -> Table:
    return kept(whole((np.sign(past_return(m, FORMATION)) / deviation(m, FORMATION * WEEK)).where(m.member).fillna(0.0)), WEEK)


@rule("4.6", "Trend of several assets, long only", "trend")
def long_only_trend(m: Market) -> Table:
    past, average = past_return(m, FORMATION), before(sma(m.close, 100))
    return kept(whole((past / deviation(m, FORMATION * WEEK) ** 2).where(m.member & (past > 0) & (m.close > average)).fillna(0.0)), WEEK)


@rule("3.14", "Pivot, support and resistance", "trend")
def pivot(m: Market) -> Table:
    high, low, close = (x.shift(1) for x in (m.high, m.low, m.close))
    centre = (high + low + close) / 3.0
    up, down = (m.close > centre) & (m.close < 2.0 * centre - low), (m.close < centre) & (m.close > 2.0 * centre - high)
    return alone(up.astype(float) - down.astype(float), m)


# ------------------------------------------------------------------- back to the average


@rule("3.15", "Channel of 20 days", "reversal")
def channel(m: Market) -> Table:
    """Buy at the lowest and sell at the highest close of the 20 days before; hold until the other side is reached."""
    past = m.close.shift(1).rolling(20, min_periods=20)
    low, high = m.close <= past.min(), m.close >= past.max()
    side = (low.astype(float) - high.astype(float)).replace(0.0, np.nan).ffill()
    return alone(side.where(m.close.notna()), m)


@rule("3.8", "Pairs of the closest contracts", "reversal")
def pairs(m: Market) -> Table:
    """
    Each contract against the one it moved with most in the last 60 days; the pairs are formed anew each month.

    One factor for all pairs, as in equation 297: the pair that has moved apart most gets most of the money.
    """
    return by_group(m, lambda related: closest(related))


@rule("3.9", "Reversal of the day, one group", "reversal")
def one_group(m: Market) -> Table:
    return against(np.log1p(m.returns), m)


@rule("3.9.1", "Reversal of the day in five groups", "reversal")
def five_groups(m: Market) -> Table:
    """Groups of contracts that moved together in the last 60 days, formed anew each month."""
    return by_group(m, lambda related: fcluster(linkage(1.0 - related[np.triu_indices(len(related), 1)], "average"), 5, "maxclust"))


def by_group(m: Market, group: Callable[[np.ndarray], np.ndarray], days: int = 60) -> Table:
    out = np.zeros(m.close.shape)
    returns, member, starts = m.returns.to_numpy(), m.member.to_numpy(), np.flatnonzero(m.close.index.is_month_start)
    for start, end in zip(starts, [*starts[1:], len(out)]):
        chosen = np.flatnonzero(member[start] & np.isfinite(returns[max(0, start - days + 1): start + 1]).all(axis=0)) if start >= days else np.array([], int)
        if len(chosen) < 10:
            continue
        window = returns[start - days + 1: start + 1][:, chosen]
        chosen, window = chosen[window.std(axis=0) > 0], window[:, window.std(axis=0) > 0]
        names = group(np.corrcoef(window.T))
        day = np.log1p(returns[start:end][:, chosen])
        day = np.where(member[start:end][:, chosen], day, np.nan)
        for name in np.unique(names[names > 0]):
            own = names == name
            there = np.isfinite(day[:, own])
            count = there.sum(axis=1, keepdims=True)
            average = np.where(there, day[:, own], 0.0).sum(axis=1, keepdims=True) / np.maximum(count, 1)
            out[np.ix_(np.arange(start, end), chosen[own])] = np.where(there & (count > 1), -(day[:, own] - average), 0.0)
    return whole(table(out, m))


def closest(related: np.ndarray) -> np.ndarray:
    """Pairs in the order of their correlation, each contract once: 1, 1, 2, 2, ... and 0 for one that is left over."""
    names, order = np.zeros(len(related), int), np.dstack(np.unravel_index(np.argsort(-related, axis=None), related.shape))[0]
    for i, j in order:
        if i < j and not names[i] and not names[j]:
            names[i] = names[j] = names.max() + 1
    return names


@rule("3.10", "Reversal of the day, free of market and size", "reversal")
def weighted_regression(m: Market) -> Table:
    """What a regression on the slope to the market and the logarithm of the traded value leaves, over the variance (equation 314)."""
    line = against_market(m, 60)
    size = np.log(m.value.rolling(30, min_periods=30).mean())
    return residuals(np.log1p(m.returns), [line["slope"], size], deviation(m, 60) ** 2, m)


def residuals(y: Table, loads: List[Table], variance: Table, m: Market) -> Table:
    out, ys, xs, vs, member = np.zeros(y.shape), y.to_numpy(), [x.to_numpy() for x in loads], variance.to_numpy(), m.member.to_numpy()
    for t in range(len(out)):
        use = member[t] & np.isfinite(ys[t]) & (vs[t] > 0) & np.all([np.isfinite(x[t]) for x in xs], axis=0)
        if use.sum() >= 10:
            z, design = 1.0 / vs[t, use], np.column_stack([np.ones(use.sum()), *[x[t, use] for x in xs]])
            slope = np.linalg.lstsq(design * np.sqrt(z)[:, None], ys[t, use] * np.sqrt(z), rcond=None)[0]
            out[t, use] = -z * (ys[t, use] - design @ slope)
    return whole(table(out, m))


@rule("3.18", "Reversal of the day, optimised", "reversal")
def optimised(m: Market) -> Table:
    """Inverse covariance times the expected return, neutral in dollars (equation 358); one factor gives the covariance."""
    line = against_market(m, 60)
    slope, rest, y = (x.where(m.member).to_numpy() for x in (line["slope"], line["rest"], np.log1p(m.returns)))
    common, out = m.index.rolling(60, min_periods=60).var().to_numpy(), np.zeros(slope.shape)
    for t in range(len(out)):
        use = np.isfinite(slope[t]) & (rest[t] > 0) & np.isfinite(y[t])
        if use.sum() >= 10 and common[t] > 0:
            covariance = common[t] * np.outer(slope[t, use], slope[t, use]) + np.diag(rest[t, use])
            solved = np.linalg.solve(covariance, np.column_stack([-(y[t, use] - y[t, use].mean()), np.ones(use.sum())]))
            out[t, use] = solved[:, 0] - solved[:, 1] * solved[:, 0].sum() / solved[:, 1].sum()
    return whole(table(out, m))


@rule("10.3", "Reversal of the week", "reversal")
def contrarian(m: Market) -> Table:
    return kept(against(past_return(m, 1), m), WEEK)


@rule("10.3.1", "Reversal of the week where trading grew", "reversal")
def contrarian_with_volume(m: Market) -> Table:
    """Only the half whose volume grew most. The second filter of the book, open interest, is not in our data."""
    week = m.volume.rolling(WEEK, min_periods=WEEK).sum()
    grown = np.log(week / week.shift(WEEK)).where(m.member).rank(axis=1, pct=True) > 0.5
    return kept(board.neutral_weights(-past_return(m, 1), m.member & grown), WEEK)


@rule("4.4", "Close within the range of the day", "reversal")
def closing_strength(m: Market) -> Table:
    span = m.high - m.low
    return ends(-((m.close - m.low) / span.where(span > 0)), m)


# ------------------------------------------------------------------- quiet contracts, interest, mixtures


@rule("3.4", "Low volatility", "low risk")
def low_volatility(m: Market) -> Table:
    return kept(ends(-deviation(m, FORMATION * WEEK), m), FORMATION * WEEK)


@rule("9.5", "Low skewness", "low risk")
def low_skewness(m: Market) -> Table:
    """The book names fifths here, not tenths."""
    return kept(ends(-m.returns.rolling(FORMATION * WEEK, min_periods=FORMATION * WEEK).skew(), m, 0.2), WEEK)


@rule("3.6", "Momentum and low volatility", "low risk")
def two_factors(m: Market) -> Table:
    """The average of two ranks (equation 277). The example of the book, value, needs accounts; low volatility takes its place."""
    ranks = [x.where(m.member).rank(axis=1) for x in (past_return(m, FORMATION, SKIPPED), -deviation(m, FORMATION * WEEK))]
    return kept(ends(sum(r.sub(r.mean(axis=1), axis=0) for r in ranks) / 2.0, m), WEEK)


def income(m: Market) -> Table:
    """What a long position received per day over the last week; the interest difference of the currency strategies."""
    return m.carry.rolling(WEEK, min_periods=WEEK).mean()


@rule("8.2.1", "Carry, high minus low", "carry")
def carry(m: Market) -> Table:
    return kept(ends(income(m), m), WEEK)


@rule("8.3", "Carry of the whole market", "carry")
def market_carry(m: Market) -> Table:
    """All contracts on the side that is paid on average."""
    side = np.sign(income(m).where(m.member).mean(axis=1))
    return kept(alone(m.member.astype(float).mul(side, axis=0), m), WEEK)


@rule("8.4", "Momentum and carry", "carry")
def momentum_and_carry(m: Market) -> Table:
    """
    The mixture of both with the smallest variance over the last twelve weeks (equation 451), neither of them sold short.

    Until both have been held for so long, half of each.
    """
    one, two = price_momentum(m), carry(m)
    # each weight was held during the day that ends now; a day before the first position says nothing about the variance
    held = [w.shift(1, fill_value=0.0) for w in (one, two)]
    a, b = ((w * (m.returns + m.carry).fillna(0.0)).sum(axis=1).where((w != 0).any(axis=1).cummax()) for w in held)
    n = {"window": FORMATION * WEEK, "min_periods": FORMATION * WEEK}
    va, vb, cov = a.rolling(**n).var(), b.rolling(**n).var(), a.rolling(**n).cov(b)
    share = ((vb - cov) / (va + vb - 2.0 * cov)).clip(0.0, 1.0).fillna(0.5)
    return one.mul(share, axis=0) + two.mul(1.0 - share, axis=0)


# ------------------------------------------------------------------- learning


@rule("3.17", "Nearest neighbours", "learning")
def nearest_neighbours(m: Market, ahead: int = 5, sample: int = 100, near: int = 10) -> Table:
    """
    The ten days of the last hundred that look most like today, by the averages of volume over 10 days and of the price over 10
    and 30 days; the average return of the five days after them gives the side.
    """
    volume = before(sma(m.volume, 10))
    seen = np.stack([x.to_numpy() for x in (volume, before(sma(m.close, 10)), before(sma(m.close, 30)))], axis=-1)
    later = (m.close.shift(-ahead) / m.close - 1.0).to_numpy()
    side = np.zeros(m.close.shape)
    for c in np.flatnonzero(m.member.any().to_numpy()):
        side[:, c] = _like_today(seen[:, c], later[:, c], np.flatnonzero(m.member.iloc[:, c].to_numpy()), ahead, sample, near)
    return kept(alone(table(side, m), m), ahead)


def _like_today(seen: np.ndarray, later: np.ndarray, days: np.ndarray, ahead: int, sample: int, near: int) -> np.ndarray:
    out = np.zeros(len(seen))
    days = days[days >= ahead + sample - 1]
    if not len(days):
        return out
    earlier = days[:, None] - ahead - np.arange(sample)  # the return after each of these days is known today
    known = seen[earlier]
    low, high = known.min(axis=1), known.max(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        gap = (((known - seen[days][:, None, :]) / (high - low)[:, None, :]) ** 2).sum(axis=-1)
    fine = np.isfinite(gap).all(axis=1) & np.isfinite(later[earlier]).all(axis=1)
    order = np.argsort(np.where(np.isfinite(gap), gap, np.inf), axis=1, kind="stable")[:, :near]
    out[days[fine]] = np.sign(np.take_along_axis(later[earlier], order, axis=1).mean(axis=1))[fine]
    return out


def together(earned: np.ndarray, sample: int = 20, past: int = FORMATION * WEEK) -> np.ndarray:
    """
    The eleven steps of section 3.20: how much of each rule to hold, from their returns up to now (days by rules).

    ``sample`` is M + 1 and stays below the number of rules; the expected return is the average of the last ``past`` days.
    """
    recent, longer = earned[-sample:][::-1].T, earned[-past:]
    use = np.isfinite(longer).all(axis=0) & (longer.std(axis=0) > 0) & (recent.std(axis=1) > 0) if len(longer) == past else np.zeros(earned.shape[1], bool)
    out = np.zeros(earned.shape[1])
    if use.sum() <= sample:
        return out
    x = recent[use] - recent[use].mean(axis=1, keepdims=True)
    risk = np.sqrt((x**2).mean(axis=1))
    y = (x / risk[:, None])[:, :-1]
    loads = (y - y.mean(axis=0))[:, :-1]
    wanted = longer[:, use].mean(axis=0) / risk
    rest = wanted - loads @ np.linalg.lstsq(loads, wanted, rcond=None)[0]
    share = rest / risk
    out[use] = share / np.abs(share).sum()
    return out
