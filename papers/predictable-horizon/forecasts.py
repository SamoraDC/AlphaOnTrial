"""
From order books to forecasts at twelve horizons, and the model confidence set that judges them.

``predictors`` turns a day of a contract into columns that are known at each step. ``sums`` keeps the sums of products of a day, from
which every ridge regression follows, so that four earlier days are fitted without reading them again. ``judge`` applies the fit to the
next day. ``benchmark_p`` is the test of the paper (Hansen, Lunde and Nason, 2011).
"""

from functools import lru_cache
from typing import Callable, Dict, Iterable, Iterator, List, Sequence, Tuple

import numpy as np
import pandas as pd

from paperlab import arena, sources

SPANS = (0.1, 0.5, 1.0, 5.0, 10.0, 60.0)  # seconds of flow, trades and moves; the paper looks back 100 updates, 2 to 47 seconds
MEMORY, LEAST = 3600.0, 600.0  # seconds from which the typical size of a predictor is taken, and the fewest
LIMIT = 5.0  # a predictor is cut at five times its typical size
EVERY = 11  # steps between two rows, so that all ten parts of a second take turns
HORIZONS = arena.HORIZONS
PENALTIES = (1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0, 1000.0)  # times the sum of squares of each predictor
TRADED = 10.0  # seconds: the horizon of the strategy

# Columns: flow at the best price, at levels 2 to 5 and 6 to 10, trades, moves (6 spans each), imbalance at the best price and over
# five levels (now, average of 1 s, average of 10 s), 64 units of the network.
FLOW, DEEP, TRADES, MOVES, BOOK, BOOK5 = (np.arange(a, b) for a, b in ((0, 6), (6, 18), (18, 24), (24, 30), (30, 33), (33, 36)))
PLAIN, UNITS = 36, 64
MODELS: Dict[str, np.ndarray] = {
    "book_1": BOOK,
    "flow_1": FLOW,
    "book_5": np.r_[BOOK, BOOK5],
    "flow_10": np.r_[FLOW, DEEP],
    "all": np.arange(PLAIN),
    "network": np.arange(PLAIN + UNITS),
}


# ------------------------------------------------------------------------------- one contract and day


def typical(values: np.ndarray, rows: np.ndarray) -> np.ndarray:
    """
    Root of the average square of ``values`` over the last hour, known at each of ``rows``; missing in the first ten minutes.

    It is taken from the last step of each full second and stands until the next second is over.
    """
    square = np.square(np.nan_to_num(values[arena.SECOND - 1::arena.SECOND]))
    total, n = np.cumsum(square), int(MEMORY)
    total[n:] -= total[:-n].copy()
    count = np.minimum(np.arange(1, len(total) + 1), n)
    root = np.where(count >= LEAST, np.sqrt(np.maximum(total, 0.0) / count), np.nan)
    second = (rows + 1) // arena.SECOND - 1
    return np.where(second >= 0, root[np.maximum(second, 0)], np.nan)


def decisions(m: arena.Market) -> np.ndarray:
    """The rows in which a forecast is made: every 1.1 seconds, the same rows as in ``arena.skill``."""
    return np.arange(EVERY - 1, len(m.mid), EVERY)


def size_of_moves(m: arena.Market, rows: np.ndarray) -> np.ndarray:
    """Typical move of the mid-price in one second, in basis points: the unit of every move in this study."""
    size = typical(arena.moved(m, -1.0), rows)
    return np.where(size > 1e-9, size, np.nan)


def predictors(m: arena.Market, rows: np.ndarray) -> np.ndarray:
    """36 columns for ``rows``, all from what was known at the row. Each changes its sign when buyers and sellers change sides."""
    t, columns = m.table, []

    def scaled(values: np.ndarray) -> np.ndarray:
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.nan_to_num(np.clip(values[rows] / typical(values, rows), -LIMIT, LIMIT))

    def spans(values: np.ndarray, lengths: Sequence[float]) -> Iterator[np.ndarray]:
        total = np.concatenate([[0.0], np.cumsum(np.nan_to_num(values))])
        for n in map(arena.steps, lengths):
            yield np.concatenate([np.full(n - 1, np.nan), total[n:] - total[:-n]]) if n > 1 else values

    for flow in (t["flow"], t["flow_2to5"], t["flow_6to10"], t["buy"].astype(float) - t["sell"]):
        columns += map(scaled, spans(flow.to_numpy(float), SPANS))
    columns += [scaled(arena.moved(m, -span)) for span in SPANS]
    with np.errstate(invalid="ignore", divide="ignore"):
        five = ((t["bid_5"] - t["ask_5"]) / (t["bid_5"] + t["ask_5"])).to_numpy(float)
    for now in (arena.imbalance(m), five):
        now = np.nan_to_num(np.where(m.good, now, 0.0))
        columns += [now[rows], *(np.nan_to_num(total[rows] / arena.steps(span)) for span, total in zip((1.0, 10.0), spans(now, (1.0, 10.0))))]
    return np.column_stack(columns)


def network(x: np.ndarray) -> np.ndarray:
    """The predictors and 64 curved functions of them: a network with one hidden layer whose first weights are drawn once and kept."""
    weights = np.random.default_rng(2024).normal(size=(PLAIN, UNITS)) / np.sqrt(PLAIN)
    return np.hstack([x, np.tanh(x @ weights)])


def sample(m: arena.Market) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The rows that count, their predictors, and the later moves in units of the typical move."""
    rows = decisions(m)
    size = size_of_moves(m, rows)
    later = np.column_stack([arena.moved(m, h, rows) for h in HORIZONS]) / size[:, None]
    used = m.good[rows] & np.isfinite(later).all(axis=1)  # also drops the last hour
    return rows[used], network(predictors(m, rows[used])), later[used]


def sums(symbol: str, date: str) -> pd.DataFrame:
    """Averages of products of the day: predictors with predictors, with the moves, and the squares of the moves."""
    m = arena.market(symbol, date)
    _, x, y = sample(m)
    whole = np.hstack([x, y])
    changes = np.mean(np.diff(m.mid[m.good]) != 0) * arena.SECOND
    return pd.DataFrame(whole.T @ whole / max(len(x), 1)).assign(rows=len(x), changes=changes).rename(columns=str)


def kept_sums(study: str, symbol: str, date: str) -> pd.DataFrame:
    return sources.cached(f"{study}-sums-{symbol}-{date}", lambda: sums(symbol, date))


def fit(days: Sequence[np.ndarray], used: np.ndarray, p: int = PLAIN + UNITS) -> np.ndarray:
    """
    Ridge regressions of all horizons on the columns ``used``, one column of slopes per horizon, zero for the other predictors.

    Every day counts the same. The penalty of each horizon is the one that forecasts the days left out one at a time best.
    """
    total = np.sum(days, axis=0)
    error = np.zeros((len(PENALTIES), total.shape[1] - p))
    for day in days:
        for k, b in enumerate(_ridge(total - day, used, p)):
            error[k] += np.einsum("ij,ik,kj->j", b, day[np.ix_(used, used)], b) - 2.0 * np.einsum("ij,ij->j", b, day[np.ix_(used, range(p, len(day)))])
    best, slopes = error.argmin(axis=0), np.stack(_ridge(total, used, p))
    out = np.zeros((p, total.shape[1] - p))
    out[used] = slopes[best, :, np.arange(len(best))].T
    return out


def _ridge(total: np.ndarray, used: np.ndarray, p: int) -> List[np.ndarray]:
    scale = np.sqrt(np.maximum(np.diag(total)[used], 1e-12))
    values, vectors = np.linalg.eigh(total[np.ix_(used, used)] / np.outer(scale, scale))
    pull = vectors.T @ (total[np.ix_(used, range(p, len(total)))] / scale[:, None])
    return [(vectors @ (pull / (np.maximum(values, 0.0) + penalty)[:, None])) / scale[:, None] for penalty in PENALTIES]


def slopes(study: str, symbol: str, date: str, names: Iterable[str] = tuple(MODELS)) -> Dict[str, np.ndarray]:
    """The fit of the models on the four sampled days before ``date``; all zero when fewer than two of them had a usable book."""
    before = [kept_sums(study, symbol, f"{day:%Y-%m-%d}") for day in arena.earlier(date)]
    days = [own.iloc[:, :-2].to_numpy() for own in before if own["rows"].iloc[0] > 0]
    return {name: fit(days, MODELS[name]) if len(days) > 1 else np.zeros((PLAIN + UNITS, len(HORIZONS))) for name in names}


def judge(symbol: str, date: str, models: Dict[str, np.ndarray]) -> pd.DataFrame:
    """
    Squared errors of the forecasts, by hour and horizon, in squared typical moves; ``none`` is the forecast of no change.

    ``kind`` "forecast": the moves that followed; "chance": the moves of half a day later, about which the forecasts know nothing;
    "wait": what waiting orders earned, in basis points, by side of the ten-second forecast.
    """
    m = arena.market(symbol, date)
    rows, x, y = sample(m)
    hour, found, out = rows // arena.steps(3600.0), {name: x @ b for name, b in models.items()}, []
    for kind, later in (("forecast", y), ("chance", np.roll(y, len(y) // 2, axis=0))):
        errors = {"none": np.square(later), **{name: np.square(later - f) for name, f in found.items()}}
        for w in np.unique(hour):
            own = hour == w
            out.append(pd.DataFrame({"kind": kind, "hour": w, "horizon": HORIZONS, "n": own.sum(),
                                     **{name: e[own].mean(axis=0) for name, e in errors.items()}}))
    out.append(wait(m, rows, found["all"][:, HORIZONS.index(TRADED)]))
    return pd.concat(out, ignore_index=True)


def wait(m: arena.Market, rows: np.ndarray, forecast: np.ndarray, life: float = 1.0) -> pd.DataFrame:
    """
    An order to buy at the bid and one to sell at the ask every 11 seconds, 0.1 s after the forecast, kept for a second.

    ``horizon`` is 1 for the orders that the forecast favours and -1 for the others. Value ten seconds after the fill against the price paid.
    """
    rows, forecast = np.repeat(rows[::10], 2), np.repeat(forecast[::10], 2)
    side = np.tile([1, -1], len(rows) // 2)
    orders = arena.rest(rows, side, m, life, after=(TRADED,))
    favour = np.sign(forecast) * side
    found = {k: arena.made(orders[favour == k], TRADED) for k in (1, -1)}
    return pd.DataFrame([{"kind": "wait", "hour": -1, "horizon": float(k), "n": int((favour == k).sum()),
                          **{f"wait_{rule}": own.loc[rule, "per_fill"] for rule in arena.FILLS},
                          **{f"filled_{rule}": own.loc[rule, "filled"] for rule in arena.FILLS}} for k, own in found.items()])


def ready(date: str) -> bool:
    """Whether at least two sampled days lie before ``date``: one to fit and one to choose the penalty."""
    return len(arena.earlier(date)) > 1


def kept_judgement(study: str, symbol: str, date: str) -> pd.DataFrame:
    return sources.cached(f"{study}-judge-{symbol}-{date}", lambda: judge(symbol, date, slopes(study, symbol, date)))


def signal(study: str) -> Callable[[arena.Market], np.ndarray]:
    """Forecast of the move of the next ten seconds in basis points, made every 1.1 seconds, for ``yardstick.measure``."""
    column = HORIZONS.index(TRADED)

    def read(m: arena.Market) -> np.ndarray:
        date = f"{m.day:%Y-%m-%d}"
        if not ready(date):
            return np.full(len(m.mid), np.nan)
        rows, out = decisions(m), np.full(len(m.mid), np.nan)
        out[rows] = predictors(m, rows) @ slopes(study, m.symbol, date, ("all",))["all"][:PLAIN, column] * size_of_moves(m, rows)
        return out

    return read


# ------------------------------------------------------------------------------- the model confidence set


@lru_cache(maxsize=None)
def draw_weights(n: int, draws: int, block: int, seed: int) -> np.ndarray:
    """One row per bootstrap sample: the share of each of the ``n`` windows in it, when ``block`` neighbours are drawn at a time."""
    first = np.random.default_rng(seed).integers(0, n, size=(draws, -(-n // block)))
    drawn = ((first[:, :, None] + np.arange(block)) % n).reshape(draws, -1)[:, :n]
    return np.bincount((drawn + n * np.arange(draws)[:, None]).ravel(), minlength=n * draws).reshape(draws, n) / n


def confidence_set(losses: np.ndarray, draws: int = 10_000, block: int = 2, seed: int = 11) -> np.ndarray:
    """
    P-value of each model (column) in the model confidence set, from one row of losses per window (section A.2 of the paper).

    The worst model leaves first; the p-value is the largest one met on the way. The spread of each average comes from a bootstrap
    that draws ``block`` neighbouring windows at a time. The paper does not say how many samples it drew. Even with
    10,000 the seed decides a few days whose p-value lies at the level.
    """
    n, k = losses.shape
    mean, again = losses.mean(axis=0), draw_weights(n, draws, block, seed) @ losses
    alive, p, highest = list(range(k)), np.ones(k), 0.0
    while len(alive) > 1:
        gap = mean[alive] - mean[alive].mean()
        noise = again[:, alive] - again[:, alive].mean(axis=1, keepdims=True) - gap
        spread = np.sqrt(np.square(noise).mean(axis=0))
        if not (spread > 0).all():  # equal models: nothing tells them apart
            break
        t = gap / spread
        highest = max(highest, float(((noise / spread).max(axis=1) >= t.max()).mean()))
        worst = alive[int(t.argmax())]
        p[worst] = highest
        alive.remove(worst)
    return p


def longest(p: Sequence[float], horizons: Sequence[float], level: float = 0.01) -> float:
    """
    The last horizon of the first unbroken run of rejections, which must begin at one of the first four horizons; zero without one.

    In Table 4 of the paper every stock has such a run; the last to begin is QRTEA's, at the fourth horizon. A single rejection far away is
    not believed: with twelve horizons it can be luck.
    """
    beaten = [bool(value < level) for value in p]
    if not any(beaten[:4]):
        return 0.0
    end = beaten.index(True)
    while end + 1 < len(beaten) and beaten[end + 1]:
        end += 1
    return float(horizons[end])
