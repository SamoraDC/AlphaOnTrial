"""
From order books to forecasts: the order flow of a day by minute, and every regression of the paper on it.

A minute ends with row 600, 1200, ... of ``arena.market``, the first book sent after all contracts have closed the minute: a
decision there may use the flow of every contract. ``bars`` has one row per minute of a contract, ``forecasts`` one per
contract and minute, ``same_minute`` the errors of the regressions inside the minute.
"""

import hashlib
import os
import subprocess
from pathlib import Path
from typing import Callable, Dict, List, Sequence

import numpy as np
import pandas as pd

from paperlab import arena, books, sources

LAGS = (1, 2, 3, 5, 10, 20, 30)  # minutes over which flow is added up, set L of the paper (p. 1384)
WINDOW = 30  # minutes in a regression
MINUTES, LEVELS = 1440, 10
PROGRAM = Path(__file__).with_name("lasso.rs")
MODELS = ("mean", "ols_own", "lasso_own", "lasso_all", "placebo", "ols_own_int", "lasso_own_int", "lasso_all_int", "long_own", "long_all")


# ------------------------------------------------------------------- one contract and day


def bars(symbol: str, date: str) -> pd.DataFrame:
    """
    ``best_K`` and ``int_K``: flow of the last K minutes at the best price and in the integrated form, equations (3) and (4).
    ``inside`` and ``outside``: integrated flow of the minute with the weights of its own half-hour and of the one before.
    ``now``: return of the minute; ``next``: return from the decision after it to the next one; both in basis points.
    ``spread`` at the decision, in basis points.
    """
    m = arena.market(symbol, date)
    ladder = books.read("seconds", symbol, date)
    flow = ladder[[f"flow_{k}" for k in range(1, LEVELS + 1)]].to_numpy(float).reshape(MINUTES, 60, LEVELS).sum(axis=1)
    size = ladder[[f"{side}_size_{k}" for side in ("bid", "ask") for k in range(1, LEVELS + 1)]].to_numpy(float)
    depth = np.nanmean(size.reshape(MINUTES, -1), axis=1)
    level = np.stack([_sums(flow, k) / _sums(depth[:, None], k) * k for k in LAGS], axis=1)  # minute, lag, level
    weight = first_component(level[:, 0])
    before = np.roll(weight[WINDOW - 1::WINDOW], 1, axis=0)
    before[0] = np.nan
    out = {f"best_{k}": level[:, j, 0] for j, k in enumerate(LAGS)}
    out |= {f"int_{k}": np.einsum("tm,tm->t", weight, level[:, j]) for j, k in enumerate(LAGS)}
    for name, used in (("inside", weight[WINDOW - 1::WINDOW]), ("outside", before)):
        out[name] = np.einsum("tm,tm->t", np.repeat(used, WINDOW, axis=0), level[:, 0])
    mid = np.log(np.where(m.good, m.mid, np.nan)) * 1e4
    closing, decision = mid[599::600], np.append(mid[600::600], np.nan)
    out["now"] = np.diff(closing, prepend=np.nan)
    out["next"] = np.append(np.diff(decision), np.nan)
    out["spread"] = np.append(((m.ask - m.bid) / m.mid * 1e4)[600::600], np.nan)
    return pd.DataFrame(out)


def _sums(values: np.ndarray, k: int) -> np.ndarray:
    """Sum over the last k rows; missing until there are so many."""
    total = np.vstack([np.zeros(values.shape[1]), np.cumsum(values, axis=0)])
    return np.vstack([np.full((k - 1, values.shape[1]), np.nan), total[k:] - total[:-k]])


def first_component(flow: np.ndarray, window: int = WINDOW) -> np.ndarray:
    """
    Weights of the first principal component over the last ``window`` rows, for every row; their absolute values add up to one.

    A component has no sign of its own: more flow counts as more. Missing until there are enough rows.
    """
    out = np.full(flow.shape, np.nan)
    if len(flow) >= window:
        runs = np.lib.stride_tricks.sliding_window_view(flow, window, axis=0)  # run, level, row
        runs = runs - runs.mean(axis=2, keepdims=True)
        known = np.isfinite(runs).all(axis=(1, 2))
        weight = np.linalg.eigh(np.einsum("rik,rjk->rij", runs[known], runs[known]))[1][:, :, -1]
        weight *= np.where(weight.sum(axis=1, keepdims=True) < 0, -1.0, 1.0)
        out[np.flatnonzero(known) + window - 1] = weight / np.abs(weight).sum(axis=1, keepdims=True)
    return out


# --------------------------------------------------------------------------- regressions


def lasso(x: np.ndarray, y: np.ndarray, jobs: Sequence[Sequence[int]]) -> np.ndarray:
    """
    Constant and slopes of one LASSO per job, its penalty chosen in five folds of consecutive rows (lasso.rs).

    A job is: column of ``y``, first row, number of rows, first and last column of its own predictors, 1 if the others may enter too.
    """
    head = np.concatenate([[*x.shape, len(jobs)], np.ravel(jobs)]).astype("<i8").tobytes()
    done = subprocess.run([str(_compiled())], input=head + x.astype("<f8").tobytes() + y.astype("<f8").tobytes(),
                          stdout=subprocess.PIPE, check=True)
    return np.frombuffer(done.stdout, "<f8").reshape(len(jobs), x.shape[1] + 1)


def program() -> str:
    """Name of the text of lasso.rs, so that a kept table changes with it."""
    return hashlib.sha256(PROGRAM.read_bytes()).hexdigest()[:12]


def _compiled() -> Path:
    binary = sources.CACHE.parent / "bin" / f"lasso-{program()}.exe"
    if not binary.exists():
        binary.parent.mkdir(parents=True, exist_ok=True)
        partial = binary.with_name(f"{os.getpid()}-{binary.name}")
        subprocess.run(["rustc", "--edition", "2021", "-O", "-o", str(partial), str(PROGRAM)], check=True)
        os.replace(partial, binary)
    return binary


def least_squares(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """
    Constant and slopes, one regression per leading index: x is (..., rows, predictors), y is (..., rows). NaN when a number is missing.

    When a contract hardly trades, its spans repeat each other. What only rounding tells apart counts as the same and gets the smallest slopes.
    """
    middle, out = x.mean(axis=-2, keepdims=True), np.full((*x.shape[:-2], x.shape[-1] + 1), np.nan)
    known = np.isfinite(middle).all(axis=(-1, -2)) & np.isfinite(y).all(axis=-1)
    if known.any():
        slope = np.einsum("...ij,...j->...i", np.linalg.pinv((x - middle)[known], rcond=1e-9), y[known])
        out[known] = np.concatenate([y[known].mean(axis=-1)[..., None] - np.einsum("...i,...i->...", middle[known][..., 0, :], slope)[..., None],
                                     slope], axis=-1)
    return out


def rolled(x: np.ndarray, y: np.ndarray, coefficients: np.ndarray, window: int = WINDOW) -> tuple:
    """
    Forecast of every row from the regression on the ``window`` rows before it, and the standard deviation of the fits.

    ``coefficients[s]`` belongs to the rows s to s + window - 1 and forecasts row s + window.
    """
    runs = np.lib.stride_tricks.sliding_window_view(x, window, axis=0)[:-1]  # run, predictor, row
    empty = np.full(window, np.nan)
    fits = np.einsum("rpk,rp->rk", runs, coefficients[:, 1:])
    return (np.concatenate([empty, coefficients[:, 0] + np.einsum("rp,rp->r", x[window:], coefficients[:, 1:])]),
            np.concatenate([empty, fits.std(axis=1)]))


def every_minute(x: np.ndarray, y: np.ndarray, own: np.ndarray, others: bool, column: int = 0) -> np.ndarray:
    """LASSO coefficients for all runs of ``WINDOW`` rows; ``own`` are the first and last column of the contract itself."""
    return lasso(x, y, [(column, s, WINDOW, own[0], own[1], int(others)) for s in range(len(x) - WINDOW)])


# ------------------------------------------------------------------------ one day of all contracts


def forecasts(tables: Dict[str, pd.DataFrame], earlier: List[Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    """
    The forecast of ``next`` by every model for each contract and minute, from the thirty minutes before.

    mean        average return of the thirty minutes, no flow at all
    ols_own     own flow over seven spans, least squares: the paper's model without other assets
    lasso_own   the same predictors, estimated with LASSO like the model below
    lasso_all   the flow of all contracts, LASSO: the paper's cross-impact model
    placebo     like lasso_all, but the flow of the other contracts comes from twelve hours away
    ..._int     the same with integrated flow
    long_...    LASSO on all minutes of the four sampled days before instead of thirty minutes: one regression for the whole day

    ``sd_...`` is the standard deviation of the fits in the thirty minutes, for the weights of the paper's portfolio. ``picked_own``
    and ``picked_others`` count the predictors that ``lasso_all`` kept.
    """
    rows, count, first = [], len(LAGS), LAGS[-1] - 1  # the first minute with all spans
    x = {kind: np.hstack([table[[f"{kind}_{k}" for k in LAGS]].to_numpy()[first:-2] for table in tables.values()]) for kind in ("best", "int")}
    for i, (symbol, table) in enumerate(tables.items()):
        y, own = table["next"].to_numpy()[first:-2], np.array([i * count, (i + 1) * count - 1])
        mine = slice(own[0], own[1] + 1)
        out = {"contract": symbol, "minute": np.arange(first, first + len(y)), "next": y, "spread": table["spread"].to_numpy()[first:-2]}
        out["mean"] = np.append(np.full(WINDOW, np.nan), np.lib.stride_tricks.sliding_window_view(y, WINDOW)[:-1].mean(axis=1))
        elsewhere = np.roll(x["best"], len(y) // 2, axis=0)
        elsewhere[:, mine] = x["best"][:, mine]
        for name, table_x, others in (("lasso_own", x["best"], False), ("lasso_all", x["best"], True), ("placebo", elsewhere, True),
                                      ("lasso_own_int", x["int"], False), ("lasso_all_int", x["int"], True)):
            slopes = every_minute(table_x, y[:, None], own, others)
            out[name], out[f"sd_{name}"] = rolled(table_x, y, slopes)
            if name == "lasso_all":
                picked, of_own = slopes[:, 1:] != 0, slopes[:, 1 + own[0]:2 + own[1]] != 0
                out["picked_own"] = np.append(np.zeros(WINDOW), of_own.sum(axis=1))
                out["picked_others"] = np.append(np.zeros(WINDOW), picked.sum(axis=1) - of_own.sum(axis=1))
        for name, kind in (("ols_own", "best"), ("ols_own_int", "int")):
            runs = np.lib.stride_tricks.sliding_window_view(x[kind][:, mine], WINDOW, axis=0)[:-1].transpose(0, 2, 1)
            beta = least_squares(runs, np.lib.stride_tricks.sliding_window_view(y, WINDOW)[:-1])
            out[name], out[f"sd_{name}"] = rolled(x[kind][:, mine], y, beta)
        for name, others in (("long_own", False), ("long_all", True)):
            out[name] = _from_earlier(symbol, x["best"], own, others, earlier)
        rows.append(pd.DataFrame(out).drop(columns=[f"sd_{name}" for name in ("placebo", "lasso_own_int", "ols_own_int", "lasso_all_int")]))
    return pd.concat(rows, ignore_index=True)


def _from_earlier(symbol: str, x: np.ndarray, own: np.ndarray, others: bool, earlier: List[Dict[str, pd.DataFrame]]) -> np.ndarray:
    """Forecasts of a day with one regression on all minutes of the four sampled days before."""
    if len(earlier) < 4:
        return np.full(len(x), np.nan)
    first = LAGS[-1] - 1
    old_x = np.vstack([np.hstack([t[[f"best_{k}" for k in LAGS]].to_numpy()[first:-2] for t in day.values()]) for day in earlier])
    old_y = np.concatenate([day[symbol]["next"].to_numpy()[first:-2] for day in earlier])
    known = np.isfinite(old_x).all(axis=1) & np.isfinite(old_y)
    beta = lasso(old_x[known], old_y[known][:, None], [(0, 0, int(known.sum()), own[0], own[1], int(others))])[0]
    return beta[0] + x @ beta[1:]


def same_minute(tables: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Squared errors of the regressions of a minute's return on the flow of the same minute, equations (6) to (9).

    Each half-hour gives the coefficients for the next one. One row per contract and half-hour: ``total`` around the mean, and the
    errors with own best flow (``best``), own integrated flow (``int``), and with the others by LASSO (``best_all``, ``int_all``).
    """
    blocks, count, rows = MINUTES // WINDOW, len(tables), []
    now = np.stack([t["now"].to_numpy() for t in tables.values()], axis=1)
    x = {"best": np.stack([t["best_1"].to_numpy() for t in tables.values()], axis=1)}
    x["int"], outside = (np.stack([t[name].to_numpy() for t in tables.values()], axis=1) for name in ("inside", "outside"))
    later = {"best": x["best"], "int": outside}
    errors = {}
    for kind in ("best", "int"):
        jobs = [(i, b * WINDOW, WINDOW, i, i, 1) for i in range(count) for b in range(blocks - 1)]
        everyone = lasso(x[kind], now, jobs).reshape(count, blocks - 1, count + 1)
        for i in range(count):
            y = now[:, i].reshape(blocks, WINDOW)
            alone = least_squares(x[kind][:, i].reshape(blocks, WINDOW, 1)[:-1], y[:-1])
            new = later[kind].reshape(blocks, WINDOW, count)[1:]
            errors[kind, i] = ((y[1:] - alone[:, :1] - alone[:, 1:] * new[:, :, i]) ** 2).sum(axis=1)
            errors[f"{kind}_all", i] = ((y[1:] - everyone[i][:, :1] - np.einsum("bkj,bj->bk", new, everyone[i][:, 1:])) ** 2).sum(axis=1)
            errors["total", i] = ((y[1:] - y[1:].mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    for i, symbol in enumerate(tables):
        rows.append(pd.DataFrame({"contract": symbol, "half_hour": np.arange(1, blocks),
                                  **{name: errors[name, i] for name in ("total", "best", "best_all", "int", "int_all")}}))
    return pd.concat(rows, ignore_index=True)


# --------------------------------------------------------------------------------- kept tables


def kept_bars(study: str, date: str) -> Dict[str, pd.DataFrame]:
    def one(symbol: str) -> pd.DataFrame:
        return sources.cached(f"{study}-bars-{symbol}-{date}", lambda: bars(symbol, date))

    return {symbol: one(symbol) for symbol in arena.LINEAR}


def kept_forecasts(study: str, date: str) -> pd.DataFrame:
    before, estimator = [f"{day:%Y-%m-%d}" for day in arena.earlier(date)], program()

    def make() -> pd.DataFrame:
        assert estimator
        return forecasts(kept_bars(study, date), [kept_bars(study, day) for day in before])

    return sources.cached(f"{study}-forecasts-{date}", make)


def kept_same_minute(study: str, date: str) -> pd.DataFrame:
    estimator = program()

    def make() -> pd.DataFrame:
        assert estimator
        return same_minute(kept_bars(study, date))

    return sources.cached(f"{study}-same-minute-{date}", make)


def signal(study: str) -> Callable[[arena.Market], np.ndarray]:
    """The forecast of the paper's cross-impact model for ``yardstick.measure``: it stands for 1.1 s, so that ``arena.skill`` sees each one once."""
    estimator, stands = program(), arena.SECOND + 1

    def read(m: arena.Market) -> np.ndarray:
        assert estimator
        forecast = kept_forecasts(study, f"{m.day:%Y-%m-%d}")
        own = forecast[forecast["contract"] == m.symbol]
        out = np.full(len(m.mid), np.nan)
        for k in range(stands):
            out[(own["minute"].to_numpy() + 1) * 60 * arena.SECOND + k] = own["lasso_all"].to_numpy()
        return out

    return read


def kept_noise(study: str, assets: int, minutes: int) -> pd.DataFrame:
    estimator = program()

    def make() -> pd.DataFrame:
        assert estimator
        return noise(assets, minutes, seed=2023)

    return sources.cached(f"{study}-noise-{assets}", make)


# -------------------------------------------------------------------------------- pure noise


def noise(assets: int, minutes: int, seed: int) -> pd.DataFrame:
    """
    The out-of-sample R² of the same models when flow and returns are independent random numbers: nothing can be forecast.

    ``spans``: flow added up over the last 1 to 30 minutes, as in equation (3); ``single``: flow of the single minute so long ago.
    """
    rng, out = np.random.default_rng(seed), []
    flow = rng.normal(size=(minutes + LAGS[-1] - 1, assets))
    y = rng.normal(size=(minutes, min(assets, 8)))
    for reading in ("spans", "single"):
        table = [_sums(flow, k) if reading == "spans" else np.vstack([np.full((k - 1, assets), np.nan), flow[:len(flow) - k + 1]]) for k in LAGS]
        x = np.stack(table, axis=2)[LAGS[-1] - 1:].reshape(minutes, -1)
        errors = {"ols_own": [], "lasso_own": [], "lasso_all": []}
        for i in range(y.shape[1]):
            own = np.array([i * len(LAGS), (i + 1) * len(LAGS) - 1])
            mine = x[:, own[0]:own[1] + 1]
            runs = np.lib.stride_tricks.sliding_window_view(mine, WINDOW, axis=0)[:-1].transpose(0, 2, 1)
            beta = least_squares(runs, np.lib.stride_tricks.sliding_window_view(y[:, i], WINDOW)[:-1])
            errors["ols_own"].append(rolled(mine, y[:, i], beta)[0] - y[:, i])
            for name in ("lasso_own", "lasso_all"):
                errors[name].append(rolled(x, y[:, i], every_minute(x, y[:, [i]], own, name == "lasso_all"))[0] - y[:, i])
        whole = np.square(y[WINDOW:]).sum()
        out.append({"reading": reading, "assets": assets, **{k: 1.0 - np.square(np.array(v)[:, WINDOW:]).sum() / whole for k, v in errors.items()}})
    return pd.DataFrame(out)
