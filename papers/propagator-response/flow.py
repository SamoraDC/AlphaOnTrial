"""
One contract and one day in trade time: signs of market orders, the price before each, and what one tells about the other.

Time advances by one with every market order (all fills of one instant and side are one order, as in the paper). ``p`` is the logarithm of
the mid-price just before an order, in basis points. The last book is up to 0.1 s old by then, while the first fill of the order shows the
best price at that very moment; so ``p`` is the first fill moved back by half of the last known spread. ``p_book`` is the mid-price of that old
book, the definition of the paper word for word.
"""

from typing import Callable, Dict, NamedTuple, Tuple

import numpy as np
import pandas as pd
from scipy import fft
from scipy.linalg import solve_toeplitz
from scipy.signal import fftconvolve, lfilter

from paperlab import arena, books

LAGS = 2000  # of the correlations that are kept; the propagator needs more than the 1,000 at which it is read
SHOWN = (1, 3, 10, 30, 100, 300, 1000)  # trades
PAST = 100  # orders that a forecast looks back
AHEAD = (1, 10, 100, 1000)  # orders that it looks ahead
NOON, GAP = 43_200_000.0, 300_000.0  # ms: forecasts learn before noon UTC and are judged from five minutes after it
LEAST = 2000  # orders in the morning, 20 for each coefficient


class Trades(NamedTuple):
    time: np.ndarray
    sign: np.ndarray
    p: np.ndarray
    p_book: np.ndarray
    half: np.ndarray  # half of the last known spread, bp


def trades(symbol: str, day: str) -> Trades:
    o = books.read("orders", symbol, day)
    o = o[(o["ask"] > o["bid"]).to_numpy()]
    sign, mid = o["side"].to_numpy(float), (o["bid"].to_numpy() + o["ask"].to_numpy()) / 2.0
    half = (o["ask"].to_numpy() - o["bid"].to_numpy()) / 2.0
    first = np.where(o["hidden"].to_numpy() > 0, mid, o["first"].to_numpy() - sign * half)  # a hidden order fills inside the spread
    return Trades(o["time"].to_numpy(), sign, np.log(first) * 1e4, np.log(mid) * 1e4, half / mid * 1e4)


# ----------------------------------------------------------------------- correlations and the propagator


def lagged(later: np.ndarray, earlier: np.ndarray, lags: int) -> np.ndarray:
    """Average of later[n + k] earlier[n] for k = 0 to ``lags``."""
    size = len(earlier)
    n = fft.next_fast_len(size + lags + 1, real=True)
    total = fft.irfft(fft.rfft(later, n) * np.conj(fft.rfft(earlier, n)), n)[:lags + 1]
    return total / np.maximum(size - np.arange(lags + 1), 1)


def moments(sign: np.ndarray, price: np.ndarray, lags: int = LAGS) -> pd.DataFrame:
    """
    By lag k: ``C``, the correlation (6) of two signs, and ``S``, that of a sign with the price change k trades later, both less the means.
    """
    change, sign = np.diff(price), sign[:-1]
    sign, change = sign - sign.mean(), change - change.mean()
    return pd.DataFrame({"C": lagged(sign, sign, lags), "S": lagged(change, sign, lags)})


def spread_out(price: np.ndarray, lag: int) -> float:
    """D(lag) / lag of equation (1), without the drift of the day."""
    if len(price) <= lag:
        return np.nan
    return float(np.var(price[lag:] - price[:-lag]) / lag)


def day_moments(symbol: str, day: str) -> pd.DataFrame:
    t = trades(symbol, day)
    if len(t.sign) < 2 * LAGS:
        return pd.DataFrame({"C": np.full(LAGS + 1, np.nan), "S": np.nan, "S_book": np.nan, "D": np.nan, "orders": len(t.sign)})
    out = moments(t.sign, t.p)
    out["S_book"] = moments(t.sign, t.p_book)["S"]
    out["D"] = pd.Series({k: spread_out(t.p, k) for k in SHOWN})
    return out.assign(orders=len(t.sign))


def response(S: np.ndarray) -> np.ndarray:
    """R(l) of equation (3) for l = 1, 2, ..."""
    return np.cumsum(S)


def permanent(C: np.ndarray) -> np.ndarray:
    """R(l) / R(1) if the impact of every trade stayed, equation (19), for l = 1, 2, ...; the number of coherent trades (8)."""
    return np.cumsum(C) / C[0]


def propagator(C: np.ndarray, S: np.ndarray) -> np.ndarray:
    """G(l) for l = 1, 2, ...: the impact of one trade for which the model (12) gives exactly the correlations measured, without a form for it."""
    return np.cumsum(solve_toeplitz(C, S))


def hidden(C: np.ndarray, S: np.ndarray, trades_later: int) -> float:
    """How much of the response that a permanent impact would have after so many trades is missing, in percent."""
    k = trades_later - 1
    return 100.0 * (1.0 - response(S)[k] / S[0] / permanent(C)[k])


def exponent(values: np.ndarray, first: int, last: int, shift: float = 0.0, bins: int = 10) -> float:
    """
    b in values[k - 1] ~ (shift + k) ** -b for k from ``first`` to ``last``, from averages in bins of equal width in log k.

    The fit is in levels (Poisson likelihood) and not in logarithms: a correlation near zero may come out negative.
    """
    edges = np.unique(np.round(np.geomspace(first, last + 1, bins + 1)).astype(int))
    k = np.arange(first, last + 1)
    group = np.searchsorted(edges, k, side="right")
    x = pd.Series(np.log(shift + k)).groupby(group).mean().to_numpy()
    y = pd.Series(values[first - 1:last]).groupby(group).mean().to_numpy()
    if not y.sum() > 0:
        return np.nan
    y, x, b = y / y.sum(), x - x.mean(), 0.0
    for _ in range(200):  # for each b the level follows; what is left is one increasing equation for the slope
        mu = np.exp(-b * x)
        mu /= mu.sum()
        step = (mu @ x - y @ x) / (mu @ x ** 2 - (mu @ x) ** 2)
        b += np.clip(step, -0.5, 0.5)
        if abs(step) < 1e-10:
            return float(b)
    return np.nan


def balanced(C: np.ndarray) -> np.ndarray:
    """
    G(l) that would make price changes unrelated to all earlier orders, the appendix of the paper: only the surprise in a sign moves the price.
    """
    return propagator(C, np.append(1.0, np.zeros(len(C) - 1)))


def exponents(C: np.ndarray, S: np.ndarray, first: int, last: int, shift: float) -> Dict[str, float]:
    """
    gamma of the signs, beta of the impact and beta_c of a market in balance with the same signs, all by the same fit.

    2 beta_c + gamma is 1 only for pure power laws and very long lags. With real signs and 1,000 trades the fit gives another value also in
    exact balance, so beta is compared with beta_c and not with (1 - gamma) / 2. ``gap`` is beta_c - beta: above zero impact fades too slowly.
    """
    gamma, beta, critical = exponent(C[1:], first, last), exponent(propagator(C, S), first, last, shift), exponent(balanced(C), first, last, shift)
    return {"gamma": gamma, "beta": beta, "critical": critical, "sum": 2.0 * beta + gamma, "gap": critical - beta}


def power_laws(gamma: float, start: float, beta: float, shift: float, past: int = 1_000_000) -> Tuple[np.ndarray, np.ndarray]:
    """
    C and S of the model (12) for the power laws (7) and (22) of the paper: what our estimators would have seen in its fitted market. All old
    trades count, as in equation (17); those before ``past`` by an integral. With 2,000 old trades the response would grow 5 times, not 2.
    """
    lag = np.abs(np.arange(-past, LAGS + 1.0))
    signs = np.where(lag > 0, start * np.maximum(lag, 1.0) ** -gamma, 1.0)
    left = ((shift + 1.0) / (shift + np.arange(1.0, past + 2.0))) ** beta
    older = beta * (shift + 1.0) ** beta * start * past ** -(beta + gamma) / (beta + gamma)
    return signs[past:], fftconvolve(signs, np.diff(left, prepend=0.0), mode="valid") - older


# --------------------------------------------------------------------------- forecasts from past signs


class Weights(NamedTuple):
    flow: Dict[int, np.ndarray]  # sum of the next H signs from the last PAST signs, newest first
    price: Dict[int, np.ndarray]  # price change over the next H trades
    impact: float  # of one trade if it were permanent


def learn(sign: np.ndarray, price: np.ndarray) -> Weights:
    """
    The best linear forecasts from the last signs. The one of the price is the forecast of the model (12) with an impact of any form.
    """
    reach = PAST + max(AHEAD)
    change, before = np.diff(price), sign[:-1]
    c, s = lagged(before, before, reach), lagged(change, before, reach)
    known = c[:PAST]
    total = lambda x, h: np.array([x[1 + k:1 + k + h].sum() for k in range(PAST)])  # noqa: E731
    return Weights({h: solve_toeplitz(known, total(c, h)) for h in AHEAD}, {h: solve_toeplitz(known, total(s, h)) for h in AHEAD}, s[0] / c[0])


def apply(weights: np.ndarray, sign: np.ndarray) -> np.ndarray:
    """The forecast just after each order."""
    return lfilter(weights, [1.0], sign)


def fitted(t: Trades):
    """Weights of the morning, or None when it had too few orders."""
    early = t.time < NOON
    return learn(t.sign[early], t.p[early]) if early.sum() >= LEAST else None


def judged(symbol: str, day: str) -> Dict[str, float]:
    """
    The afternoon of one day with the weights of its morning.

        flow_H, price_H    share of the squared sum of the next H signs, and of the squared price change, that is foreseen, %
        stays_H            the same for the price if every impact stayed: the forecast of the signs times the impact of one trade
        expected_H         move in the direction of an order H trades later, bp, for orders on the side that was more likely
        surprise_H         the same for orders on the other side
        half               half of the spread at an order, bp
        hit                orders on the likelier side, %
    """
    t = trades(symbol, day)
    w = fitted(t)
    start = int(np.searchsorted(t.time, NOON + GAP))
    out = {"orders": len(t.sign)}
    if w is None or len(t.sign) - start < 1000:
        return out
    n = np.arange(max(start, PAST), len(t.sign))  # orders of which the state just before is used
    before = apply(w.flow[1], t.sign)[n - 1]
    likely = t.sign[n] * before > 0
    out |= {"hit": 100.0 * likely.mean(), "half": t.half[n].mean()}
    count = np.append(0.0, np.cumsum(t.sign))
    for h in AHEAD:
        m = n[n + h < len(t.sign)]
        move, flow = t.p[m + h] - t.p[m], count[m + h] - count[m]
        expected = apply(w.flow[h], t.sign)[m - 1]
        for name, truth, guess in (("flow", flow, expected), ("price", move, apply(w.price[h], t.sign)[m - 1]), ("stays", move, w.impact * expected)):
            out[f"{name}_{h}"] = 100.0 * (1.0 - np.sum((truth - guess) ** 2) / np.sum(truth ** 2)) if truth.any() else np.nan
        mine, side = t.sign[m] * move, likely[:len(m)]
        if side.any() and not side.all():
            out |= {f"expected_{h}": mine[side].mean(), f"surprise_{h}": mine[~side].mean()}
    return out


def signal(kind: str, ahead: int) -> Callable[[arena.Market], np.ndarray]:
    """
    A forecast for every step of the afternoon, after the last order that was known with its book: ``flow``, the average expected sign of
    the next ``ahead`` orders, or ``price``, the expected move of the price over them in basis points.
    """
    def make(m: arena.Market) -> np.ndarray:
        out = np.full(len(m.mid), np.nan)
        t = trades(m.symbol, f"{m.day:%Y-%m-%d}")
        w = fitted(t)
        if w is None:
            return out
        value = apply(w.flow[ahead], t.sign) / ahead if kind == "flow" else apply(w.price[ahead], t.sign)
        last = m.table["last"].to_numpy()
        out[books.step_of(t.time, last)] = value  # the last order of a step wins
        out = pd.Series(out).ffill().to_numpy(copy=True)
        out[:int((NOON + GAP) / 100.0)] = np.nan
        return out
    return make


def reader(what: str, symbol: str, day: str) -> Callable[[], pd.DataFrame]:
    """What ``sources.cached`` needs to make the table of one contract and day: ``moments`` or ``judged``."""
    if what == "moments":
        return lambda: day_moments(symbol, day)
    return lambda: pd.DataFrame([judged(symbol, day)])
