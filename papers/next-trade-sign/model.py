"""
Which side does the next market order hit? The seven forecasts of Muni Toke and Yoshida (section 6) for one contract and day.

A side is 1 for a buyer (the paper's "ask trade") and -1 for a seller. The models learn on the first part of the day and are judged on
the rest. ``at_orders`` gives them what the paper gives them: everything up to the instant before the order. ``at_steps`` gives them what
the feed had shown at the end of each step of 0.1 s; only that can be traded. ``judged`` counts the hits, follows the price after the orders
that the model expected and after those that it did not, and puts waiting orders on both sides of the book.
"""

from typing import Callable, Dict, NamedTuple, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy.linalg import solve_banded

from paperlab import arena, books, sources
from paperlab.arena import Market

HOUR = 3_600_000.0  # ms
STATE, FULL, FLOW = ("one", "imbalance", "last", "last_wide"), ("one", "imbalance", "last", "last_wide", "buys", "sells"), ("one", "buys", "sells")
MODELS = {"state": STATE, "flow": FLOW, "full": FULL}
FITTED = ["wide_from", *(f"{side}_{name}" for side in ("buys", "sells") for name in ("mu", "alpha", "beta")),
          *(f"{model}_{name}" for model, names in MODELS.items() for name in names)]
FORECASTS = ("last", "imbalance", "hawkes", "flow", "state", "full", "chance", "old", "simple")
AGES = (0.0, 0.1, 0.5, 1.0)  # seconds between the last book used and the order
SURE = (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)  # probability that the full model gives to its own forecast
GROUPS = ("all", "expected", "other", "sure_expected", "sure_other")


# ------------------------------------------------------------------------ estimators


def decayed(time: np.ndarray, jump: np.ndarray, beta: float) -> np.ndarray:
    """
    Sum of ``jump`` over all earlier events, each faded by exp(-beta seconds), just before every event; ``time`` in ms.

    The recursion x(n) = a(n) (x(n-1) + jump(n-1)) is a linear system with two diagonals.
    """
    if not len(time):
        return np.array([])
    fade = np.append(0.0, np.exp(-beta * np.diff(time) / 1000.0))
    bands = np.ones((2, len(time)))
    bands[1, :-1], bands[1, -1] = -fade[1:], 0.0
    return solve_banded((1, 0), bands, fade * np.append(0.0, jump[:-1]), check_finite=False)


def hawkes(time: np.ndarray, end: float) -> Tuple[float, float, float]:
    """
    Intensity mu + alpha * (sum of exp(-beta age) over past events), by maximum likelihood; per second.

    For a given beta the likelihood is concave in mu and alpha (Newton's method). The best beta is searched between 1/100 and 1000 per
    second, first on a grid, since there may be several peaks, then around the best point.
    """
    span = (end - time[0]) / 1000.0

    def best(log_beta: float) -> Tuple[float, float, float]:
        beta = 10.0**log_beta
        past = decayed(time, np.ones(len(time)), beta)
        if past.max() < 1e-12:  # all is forgotten before the next order: a constant intensity is the best that this beta can do
            return len(time) * (np.log(len(time) / span) - 1.0), len(time) / span, 0.0
        weight = np.array([span, -np.expm1(-beta * (end - time) / 1000.0).sum() / beta])  # what mu and alpha add to the integral
        x = np.array([0.5 * len(time) / span, 0.5 * len(time) / weight[1]])
        value = np.log(x[0] + x[1] * past).sum() - weight @ x
        for _ in range(40):
            rate = x[0] + x[1] * past
            pull = np.array([(1.0 / rate).sum(), (past / rate).sum()]) - weight
            cross = (past / rate**2).sum()
            step = np.linalg.solve([[(1.0 / rate**2).sum(), cross], [cross, ((past / rate) ** 2).sum()]], pull)
            size = 1.0
            while size > 1e-10:
                new = x + size * step
                if (new > 0).all() and (gain := np.log(new[0] + new[1] * past).sum() - weight @ new) >= value:
                    break
                size /= 2.0
            else:
                break
            x, done, value = new, gain - value < 1e-6, gain
            if done:
                break
        return value, x[0], x[1]

    tried = {b: best(b) for b in np.arange(-2.0, 3.01, 0.5)}
    for width in (0.25, 0.125, 0.0625, 0.03125):
        top = max(tried, key=lambda b: tried[b][0])
        tried |= {b: best(b) for b in (top - width, top + width)}
    top = max(tried, key=lambda b: tried[b][0])
    return tried[top][1], tried[top][2], 10.0**top


def logit(x: np.ndarray, side: np.ndarray) -> np.ndarray:
    """The ratio model with two sides, equation (31): theta that maximises the sum of log P(side), P(buy) = 1 / (1 + exp(-x theta))."""
    theta, bought = np.zeros(x.shape[1]), side > 0
    for _ in range(50):
        p = 1.0 / (1.0 + np.exp(-np.clip(x @ theta, -35.0, 35.0)))
        curve = (x * (p * (1.0 - p))[:, None]).T @ x + 1e-6 * len(x) * np.eye(x.shape[1])  # keeps theta finite if a covariate decides alone
        step = np.linalg.solve(curve, x.T @ (bought - p) - 1e-6 * len(x) * theta)
        theta = theta + step * min(1.0, 5.0 / max(np.abs(step).max(), 1e-300))
        if np.abs(step).max() < 1e-8:
            break
    return theta


# ----------------------------------------------------------------------- the covariates


class Day(NamedTuple):
    """The market orders of a day with a known book before them, and the moments at which the feed showed each step."""

    m: Market
    time: np.ndarray
    side: np.ndarray
    price: np.ndarray
    fills: np.ndarray
    bid: np.ndarray
    ask: np.ndarray
    imbalance: np.ndarray
    row: np.ndarray  # the step of the last book sent before the order
    shown: np.ndarray  # when the book of each step was sent


def load(symbol: str, stamp: str) -> Day:
    m, orders = arena.market(symbol, stamp), books.read("orders", symbol, stamp)
    return day_of(m, orders)


def day_of(m: Market, orders: pd.DataFrame) -> Day:
    shown = 100.0 * np.arange(len(m.mid)) + arena.phase(m)
    time = orders["time"].to_numpy(float)
    row = np.searchsorted(shown, time, side="left") - 1
    bid, ask, bids, asks = (orders[name].to_numpy(float) for name in ("bid", "ask", "bid_size", "ask_size"))
    with np.errstate(invalid="ignore", divide="ignore"):
        imbalance = (bids - asks) / (bids + asks)
    known = (row >= 0) & m.good[np.maximum(row, 0)] & np.isfinite(imbalance) & (ask > bid)
    columns = (time, orders["side"].to_numpy(float), orders["price"].to_numpy(float), orders["fills"].to_numpy(float), bid, ask, imbalance, row)
    return Day(m, *(column[known] for column in columns), shown)


def flows(mu: float, alpha: float, past: np.ndarray) -> np.ndarray:
    """Equations (44) and (45): the logarithm of the intensity of one side given its own past."""
    return np.log(mu + alpha * past)


def table(imbalance: np.ndarray, last: np.ndarray, spread: np.ndarray, past: Dict[str, np.ndarray], fit: pd.Series) -> Dict[str, np.ndarray]:
    """All covariates of equations (36), (44) and (45), by name."""
    wide = np.where(spread > fit["wide_from"], 1.0, -1.0)
    return {"one": np.ones(len(last)), "imbalance": imbalance, "last": last, "last_wide": last * wide,
            **{name: flows(fit[f"{name}_mu"], fit[f"{name}_alpha"], past[name]) for name in ("buys", "sells")}}


def at_orders(d: Day, fit: pd.Series) -> Dict[str, np.ndarray]:
    """What the paper lets the models know: the order before, the flow and the book up to the instant before each order."""
    past = {name: decayed(d.time, d.side == sign, fit[f"{name}_beta"]) for name, sign in (("buys", 1), ("sells", -1))}
    return table(d.imbalance, np.append(np.nan, d.side[:-1]), d.ask - d.bid, past, fit)


def at_steps(d: Day, fit: pd.Series) -> Dict[str, np.ndarray]:
    """The same at the end of every step, from the book sent then and the orders before it."""
    seen = np.searchsorted(d.time, d.shown, side="right") - 1  # the last order that the book can hold
    there = np.maximum(seen, 0)
    past = {}
    for name, sign in (("buys", 1), ("sells", -1)):
        beta, own = fit[f"{name}_beta"], d.side == sign
        past[name] = np.exp(-beta * np.maximum(d.shown - d.time[there], 0.0) / 1000.0) * (decayed(d.time, own, beta) + own)[there]
    return table(arena.imbalance(d.m), np.where(seen >= 0, d.side[there], np.nan), d.m.ask - d.m.bid, past, fit)


def belief(covariates: Dict[str, np.ndarray], fit: pd.Series, model: str) -> np.ndarray:
    """P(buy) - P(sell) under a ratio model, between -1 and 1."""
    return np.tanh(sum(fit[f"{model}_{name}"] * covariates[name] for name in MODELS[model]) / 2.0)


# ------------------------------------------------------------------------------ learning


def learn(d: Day, plan: Dict[str, float]) -> pd.Series:
    """All parameters from the first hours of the day; missing when a side has too few orders in them."""
    learning = d.time < plan["learn_hours"] * HOUR
    fit = pd.Series(np.nan, index=FITTED)
    if min((learning & (d.side == sign)).sum() for sign in (1, -1)) < plan["least_orders"]:
        return fit
    fit["wide_from"] = (d.ask - d.bid)[learning].mean()
    for name, sign in (("buys", 1), ("sells", -1)):
        own = d.time[learning & (d.side == sign)][-int(plan["most_orders"]):]
        fit[[f"{name}_mu", f"{name}_alpha", f"{name}_beta"]] = hawkes(own, plan["learn_hours"] * HOUR)
    covariates, use = at_orders(d, fit), np.flatnonzero(learning)[1:]
    for model, names in MODELS.items():
        fit[[f"{model}_{name}" for name in names]] = logit(np.column_stack([covariates[name][use] for name in names]), d.side[use])
    return fit


def fitted(slug: str, symbol: str, stamp: str, plan: Dict[str, float]) -> pd.Series:
    """The parameters of a contract and day, kept."""

    def make() -> pd.DataFrame:
        return learn(load(symbol, stamp), plan).to_frame("value").reset_index(names="name")

    return sources.cached(f"{slug}-fit-{symbol}-{stamp}", make).set_index("name")["value"]


def signal(slug: str, plan: Dict[str, float], model: str = "full") -> Callable[[Market], np.ndarray]:
    """For the common yardstick: the forecast at every step after the hours of learning."""

    def forecast(m: Market) -> np.ndarray:
        fit = fitted(slug, m.symbol, f"{m.day:%Y-%m-%d}", plan)
        if fit.isna().any():
            return np.full(len(m.mid), np.nan)
        d = day_of(m, books.read("orders", m.symbol, f"{m.day:%Y-%m-%d}"))
        return np.where(d.shown >= plan["learn_hours"] * HOUR + plan["gap_minutes"] * 60_000.0, belief(at_steps(d, fit), fit, model), np.nan)

    return forecast


# ------------------------------------------------------------------------------ judging


def called(score: np.ndarray) -> np.ndarray:
    """The side that a forecast names; a score of zero is a buyer, as in the paper's rules ("+1 otherwise")."""
    return np.where(score < 0, -1.0, 1.0)


def hits(score: np.ndarray, side: np.ndarray) -> float:
    known = np.isfinite(score)
    return 100.0 * (called(score) == side)[known].mean() if known.any() else np.nan


def chance(d, fit: pd.Series, plan: Dict[str, float], covariates: Dict[str, np.ndarray]) -> np.ndarray:
    """The state model learnt and used with the imbalance and the spread of other orders of the same half, drawn at random."""
    rng, learning = np.random.default_rng(1), d.time < plan["learn_hours"] * HOUR
    other = np.arange(len(d.time))
    for half in (learning, ~learning):
        own = np.flatnonzero(half & (other > 0))  # nothing is known before the first order
        other[own] = rng.permutation(own)
    mixed = dict(covariates, imbalance=covariates["imbalance"][other])
    mixed["last_wide"] = covariates["last"] * (covariates["last_wide"] * covariates["last"])[other]
    use, names = np.flatnonzero(learning)[1:], MODELS["state"]
    theta = logit(np.column_stack([mixed[name][use] for name in names]), d.side[use])
    return np.tanh(sum(t * mixed[name] for t, name in zip(theta, names)) / 2.0)


def forecasts(d, fit: pd.Series, old: pd.Series, plan: Dict[str, float]) -> Dict[str, np.ndarray]:
    """One score per order for every forecast, positive for a buyer."""
    x = at_orders(d, fit)
    out = {"last": x["last"], "imbalance": d.imbalance, "hawkes": x["buys"] - x["sells"], "chance": chance(d, fit, plan, x),
           **{name: belief(x, fit, name) for name in MODELS}}
    out["old"] = belief(at_orders(d, old), old, "state") if old.notna().all() else np.full(len(d.time), np.nan)
    learning = np.flatnonzero(d.time < plan["learn_hours"] * HOUR)[1:]
    rules = (x["last"], -x["last"], d.imbalance)  # always the same side again, always the other one, the longer queue
    out["simple"] = rules[int(np.argmax([hits(rule[learning], d.side[learning]) for rule in rules]))]
    return out


def judged(d, fit: pd.Series, old: pd.Series, plan: Dict[str, float], horizons: Sequence[float]) -> Dict[str, float]:
    """All numbers of a day, from the orders after the hours of learning."""
    test = np.flatnonzero(d.time >= plan["learn_hours"] * HOUR + plan["gap_minutes"] * 60_000.0)
    out = {"tick_bp": arena.tick(d.m) / np.nanmean(d.m.mid) * 1e4, "orders": float(len(test))}
    if fit.isna().any() or len(test) < plan["least_orders"]:
        return out
    side, given = d.side[test], forecasts(d, fit, old, plan)
    turn = side != d.side[test - 1]
    fresh = d.time[test - 1] <= d.shown[d.row[test]]  # no other order since the last book was sent
    out |= {"turns": 100.0 * turn.mean(), "fresh": 100.0 * fresh.mean(), "wait": np.diff(d.time[test]).mean() / 1000.0,
            "raw_last": 100.0 * (1.0 - turn.sum() / d.fills[test].sum())}  # every fill counted as a trade of its own
    for name in FORECASTS:
        score = given[name][test]
        out |= {f"hit_{name}": hits(score, side), f"turn_{name}": hits(score[turn], side[turn]), f"fresh_{name}": hits(score[fresh], side[fresh])}

    steps = at_steps(d, fit)
    for age in AGES:
        row = np.searchsorted(d.shown, d.time[test] - 1000.0 * age, side="left") - 1
        for name, score in (("last", steps["last"]), ("state", belief(steps, fit, "state")), ("full", belief(steps, fit, "full"))):
            out[f"aged_{name}_{age}"] = hits(np.where(d.m.good, score, np.nan)[row], side)

    own, sign = test[fresh], side[fresh]  # the price before an order is known only if no other came since the last book
    middle = (d.bid[own] + d.ask[own]) / 2.0
    paid = sign * (d.price[own] - middle) / middle * 1e4
    score = given["full"][own]
    expected, trust = called(score) == sign, np.minimum((np.abs(score) + 1.0) / 2.0, 1.0 - 1e-9)
    out |= {"paid_expected": paid[expected].mean(), "paid_unexpected": paid[~expected].mean()}
    for h in horizons:
        move = sign * arena.moved(d.m, h, d.row[own])
        known = np.isfinite(move)
        for name, some in (("expected", expected), ("unexpected", ~expected)):
            out |= {f"move_{name}_{h}": move[known & some].mean(), f"loss_{name}_{h}": (move - paid)[known & some].mean()}
        for k, (low, high) in enumerate(zip(SURE[:-1], SURE[1:])):
            inside = known & (trust >= low) & (trust < high)
            out |= {f"sure{k}_n_{h}": float(inside.sum()), f"sure{k}_trust_{h}": trust[inside].sum(), f"sure{k}_hit_{h}": float((inside & expected).sum()),
                    f"sure{k}_with_{h}": move[inside & expected].sum(), f"sure{k}_against_{h}": move[inside & ~expected].sum()}
    return out | quotes(d, fit, steps, plan)


def quotes(d, fit: pd.Series, steps: Dict[str, np.ndarray], plan: Dict[str, float]) -> Dict[str, float]:
    """
    A buy and a sell order at the best prices every few seconds, cancelled as long after: which of the two lost?

    ``expected`` is the one that the full model expects to be hit: the sell order when it expects a buyer. ``sure`` asks for a
    probability of at least ``plan["sure"]``. Sums over orders; the profit is taken against the mid-price ``hold`` seconds after the fill.
    """
    score, hold = belief(steps, fit, "full"), plan["hold"]
    begin = np.searchsorted(d.shown, plan["learn_hours"] * HOUR + plan["gap_minutes"] * 60_000.0)
    rows = np.arange(begin, len(score), arena.steps(hold))
    rows = rows[d.m.good[rows] & np.isfinite(score[rows])]
    side = np.repeat([1.0, -1.0], len(rows))
    twice = np.concatenate([score[rows], score[rows]])
    done = arena.rest(np.concatenate([rows, rows]), side, d.m, life=hold, after=(hold,))
    hit, sure = side == -called(twice), (np.abs(twice) + 1.0) / 2.0 >= plan["sure"]
    out = {}
    for name, some in zip(GROUPS, (np.ones(len(side), bool), hit, ~hit, hit & sure, ~hit & sure)):
        own = done[some & done["known"].to_numpy()]
        out[f"quote_{name}_sent"] = float(len(own))
        for rule in arena.FILLS:
            gain = own[f"{rule}_{hold}"]
            out |= {f"quote_{name}_{rule}_filled": float((own[rule] >= 0).sum()), f"quote_{name}_{rule}_n": float(gain.notna().sum()),
                    f"quote_{name}_{rule}_gain": gain.sum()}
    return out


def row(slug: str, symbol: str, stamp: str, learning: Dict[str, float], plan: Dict[str, float], horizons: Sequence[float]) -> pd.Series:
    """The numbers of a contract and day, kept. ``learning`` is the part of ``plan`` on which the parameters depend."""
    fit, before = fitted(slug, symbol, stamp, learning), arena.earlier(stamp, 1)
    old = fitted(slug, symbol, f"{before[0]:%Y-%m-%d}", learning) if before else fit * np.nan

    def make() -> pd.DataFrame:
        return pd.DataFrame([judged(load(symbol, stamp), fit, old, plan, horizons)])

    return sources.cached(f"{slug}-judged-{symbol}-{stamp}", make).iloc[0]
