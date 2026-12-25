"""
The features of the paper on one day of one Bybit contract, the sums from which regressions follow, and the paper's rule.

Rows are steps of 0.1 s of ``arena.Market``; row k knows the last book sent in step k and nothing later. Three of the paper's
fourteen markets have free data on all days: the inverse and the USDT Bitcoin perpetual of Bybit and the USDT perpetual of
Binance. Another coin has its Bybit and its Binance contract. Names of features end with the market:

    ask, bid      IMBa and IMBb, equation 3: basis points from the best price to the average price of a market order
    thick         the classical imbalance of the two best queues, equation 2
    flow          TFI, equation 6: dollars bought less dollars sold at the market in 0.5 s, on a logarithmic scale
    past          PRET, equation 8: move of the price in the last 0.5 s, basis points
    gap           DIV, equation 10: price of the other market against the own one, less the average of this gap over 19 s

The price of a Bybit contract is its mid-price, that of a Binance contract its last trade, because Binance publishes no quotes for
most days. ``past_traded`` and ``gap_traded`` take the last trade on Bybit too, as the paper does.
"""

from typing import Dict, List

import numpy as np
import pandas as pd

from paperlab import arena, books, sources

ORDERS = ("10k", "400k")  # dollars for which the shared tables have the average price at every step
CAP = 50.0  # basis points for an order that the book cannot hold: the paper takes infinity
LOOKBACK = 0.5  # seconds, chosen most often by the paper for flows and past returns (section 3.6)
WINDOW = 19.0  # seconds, the middle one of the three windows that the paper chose most often for its divergence
UNIT = 1000.0  # dollars: flows far below count in proportion, flows far above by their logarithm
TRAVEL = 35.0  # ms from Binance in Tokyo to Bybit in Singapore, half of a round trip of 68
TARGETS = {"mid": 0.5, "mid_long": 1.0, "late": 0.5, "traded": 0.5}  # horizons in seconds
LATE = 0.1  # seconds after the row at which the target "late" begins
BLOCK = 6 * 3600.0  # seconds: the paper fits on six days and tests on the two that follow, we do it with quarters of a day
FILL_HORIZONS = (0.5, 5.0, 10.0, 60.0)  # seconds after which a resting order is valued: Tables 11 and 12
TWIN = {"BTCUSD": ("BTCUSDT", "linear"), "BTCUSDT": ("BTCUSD", "inverse")}


# --------------------------------------------------------------------------- features


def squeeze(dollars: np.ndarray) -> np.ndarray:
    """A bend like that of Figure 5: the paper finds one step function per market, we use the same smooth curve for all."""
    return np.sign(dollars) * np.log1p(np.abs(dollars) / UNIT)


def past(price: np.ndarray, seconds: float = LOOKBACK) -> np.ndarray:
    """Basis points by which a price rose over the last ``seconds``."""
    n = arena.steps(seconds)
    before = np.concatenate([np.full(n, np.nan), price[:-n]])
    with np.errstate(invalid="ignore", divide="ignore"):
        return (price / before - 1.0) * 1e4


def divergence(other: np.ndarray, own: np.ndarray, seconds: float = WINDOW) -> np.ndarray:
    """How far the other price is above the own one, against the average of the last ``seconds``, in basis points."""
    with np.errstate(invalid="ignore", divide="ignore"):
        gap = (other / own - 1.0) * 1e4
    return gap - pd.Series(gap).rolling(arena.steps(seconds)).mean().to_numpy()


def middle(m: arena.Market) -> np.ndarray:
    """The last mid-price of a good book."""
    return pd.Series(np.where(m.good, m.mid, np.nan)).ffill().to_numpy()


def last_trade(m: arena.Market) -> np.ndarray:
    """The price of the last trade on Bybit that was known when the book of each row was sent."""
    orders = books.read("orders", m.symbol, f"{m.day:%Y-%m-%d}", m.kind)
    price = np.full(len(m.mid), np.nan)
    price[books.step_of(orders["time"].to_numpy(), m.table["last"].to_numpy())] = orders["last"].to_numpy()
    return pd.Series(price).ffill().to_numpy()


def bybit(m: arena.Market, traded: bool) -> Dict[str, np.ndarray]:
    """What one Bybit contract shows by itself, on its own steps."""
    dollars = (m.table["buy"].to_numpy(float) - m.table["sell"].to_numpy(float)) * (1.0 if m.kind == "inverse" else middle(m))
    out = {f"{side}_{order}": np.fmin(m.table[f"{side}_{order}"].to_numpy(float), CAP) for order in ORDERS for side in ("ask", "bid")}
    out |= {"thick": arena.imbalance(m), "flow": squeeze(arena.trailing(dollars, LOOKBACK)), "past": past(middle(m))}
    return {**out, "past_traded": past(last_trade(m))} if traded else out


def features(m: arena.Market, travel: float = TRAVEL, traded: bool = True) -> pd.DataFrame:
    """All features of a day, one row per step; ``traded`` adds those made from the last trades on Bybit."""
    prices, day = {"gap": middle, **({"gap_traded": last_trade} if traded else {})}, f"{m.day:%Y-%m-%d}"
    own = {name: price(m) for name, price in prices.items()}
    out = {f"{name}.own": values for name, values in bybit(m, traded).items()}
    if m.symbol in TWIN:
        twin = arena.market(TWIN[m.symbol][0], day, TWIN[m.symbol][1])
        out |= {f"{name}.twin": arena.known_to(m, twin, values) for name, values in bybit(twin, traded).items()}
        out |= {f"{name}.twin": divergence(arena.known_to(m, twin, price(twin)), own[name]) for name, price in prices.items()}
    tape = arena.tape(m, "BTCUSDT" if m.symbol in TWIN else m.symbol, shift=travel)
    price = tape["price"].to_numpy(float)
    dollars = (tape["buy"].to_numpy(float) - tape["sell"].to_numpy(float)) * price
    out |= {"flow.binance": squeeze(arena.trailing(dollars, LOOKBACK)), "past.binance": past(price)}
    return pd.DataFrame(out | {f"{name}.binance": divergence(price, mine) for name, mine in own.items()})


def targets(m: arena.Market) -> pd.DataFrame:
    """Later moves in basis points: of the mid-price, of the mid-price from 0.1 s later on, and from last trade to last trade."""
    late, n = arena.steps(LATE), arena.steps(TARGETS["traded"])
    moves = {name: arena.moved(m, TARGETS[name]) for name in ("mid", "mid_long", "late")}
    moves["late"] = np.append(moves["late"][late:], np.full(late, np.nan))
    moves["traded"] = np.append(past(last_trade(m), TARGETS["traded"])[n:], np.full(n, np.nan))
    return pd.DataFrame(moves)


# ------------------------------------------------------------------- from days to a model


def names(found: pd.Index, order: str, markets: tuple, traded: bool = False) -> List[str]:
    """The columns of a model: its order size, its markets, and the last trades of Bybit instead of its mid-prices if wanted."""
    suffix = "_traded" if traded else ""
    kinds = (f"ask_{order}", f"bid_{order}", "thick", "flow")
    return [c for c in found for name, _, market in [c.partition(".")] if market in markets and (
        name in kinds or name == "past" + ("" if market == "binance" else suffix) or name == "gap" + suffix)]


def moments(symbol: str, stamp: str, kind: str, travel: float = TRAVEL) -> pd.DataFrame:
    """
    Sums of all products of the features, a constant ("1") and the targets over each quarter of a day, and the median money within five
    basis points of the mid-price. The last rows of a quarter are left out: their targets lie in the next one.
    """
    m, n, parts = arena.market(symbol, stamp, kind), arena.steps(BLOCK), []
    every = pd.concat([features(m, travel), targets(m)], axis=1)
    every.insert(0, "1", 1.0)
    money = nearby(books.read("seconds", symbol, stamp, kind))
    for block, start in enumerate(range(0, len(every), n)):
        rows = slice(start, start + n - arena.steps(max(TARGETS.values()) + LATE))
        x = every.iloc[rows].to_numpy()
        x = x[np.isfinite(x).all(axis=1) & m.good[rows]]
        near = money.iloc[start // arena.SECOND:(start + n) // arena.SECOND].median().mean()
        parts.append(pd.DataFrame(x.T @ x, index=every.columns, columns=every.columns).assign(near=near, block=block))
    return pd.concat(parts).reset_index(names="row")


def nearby(seconds: pd.DataFrame) -> pd.DataFrame:
    """
    Dollars within five basis points of the mid-price, by side. The higher a price, the less far 200 levels reach: where they end before,
    the money within two or one basis points stands in, which is less than the true sum, so that a deep book is not taken for a thin one.
    """
    return pd.DataFrame({s: seconds[f"{s}_5bp"].fillna(seconds[f"{s}_2bp"]).fillna(seconds[f"{s}_1bp"]) for s in ("ask", "bid")})


def total(days: List[pd.DataFrame], blocks: tuple = (0, 1, 2, 3)) -> tuple:
    """The sums of some quarters of some days, and the order size that suits their books."""
    parts = [day.loc[b] for day in days for b in blocks if b in day.index.levels[0]]
    return sum((p.drop(columns="near") for p in parts[1:]), parts[0].drop(columns="near")), size(np.nanmean([p["near"].iloc[0] for p in parts]))


def size(near: float) -> str:
    """The order for which we have an average price that is nearest to the median money within five basis points, as in section 3.1."""
    return min(ORDERS, key=lambda name: abs(np.log(max(near, 1.0) / (1000.0 * float(name[:-1])))))


def fitted(sums: pd.DataFrame, columns: List[str], target: str) -> np.ndarray:
    """Least squares with a constant, from sums over some days; the constant comes first. A feature that never moves gets zero."""
    x = ["1", *columns]
    a, b = sums.loc[x, x].to_numpy(), sums.loc[x, target].to_numpy()
    scale = np.sqrt(np.diag(a))
    scale[scale == 0] = 1.0
    return np.linalg.pinv(a / np.outer(scale, scale), rcond=1e-10, hermitian=True) @ (b / scale) / scale


def errors(sums: pd.DataFrame, columns: List[str], target: str, weights: np.ndarray) -> tuple:
    """Sum of squared errors of a forecast on some days, and of the average of these days."""
    x = ["1", *columns]
    b, yy = sums.loc[x, target].to_numpy(), sums.loc[target, target]
    left = yy - 2.0 * weights @ b + weights @ sums.loc[x, x].to_numpy() @ weights
    return left, yy - sums.loc["1", target] ** 2 / sums.loc["1", "1"]


# ------------------------------------------------------------------ one day of the strategy


def turning(forecast: np.ndarray, threshold: float) -> np.ndarray:
    """Section 4.2: buy above the threshold and stay long until the forecast is below minus the threshold, and the other way round."""
    with np.errstate(invalid="ignore"):
        return np.where(forecast > threshold, 1.0, np.where(forecast < -threshold, -1.0, np.nan))


def turned(forecast: np.ndarray, m: arena.Market, threshold: float) -> dict:
    """The rule by delay, per time in the market from one turn to the next, with the column names of ``yardstick.rule``."""
    out, wanted = {}, turning(forecast, threshold)
    for d in arena.DELAYS:
        done, thin = arena.take(wanted, m, d), arena.take(wanted, m, d, "touch")
        per = 1.0 / done.trips if done.trips else np.nan
        out |= {f"take_{d}": done.gross * per, f"cross_{d}": done.crossing * per, f"touch_{d}": thin.crossing * per,
                f"trips_{d}": done.trips, f"room_{d}": done.room}
    return out


def fills(forecast: np.ndarray, m: arena.Market, orders: pd.DataFrame, threshold: float) -> dict:
    """
    What the resting orders lost that market orders met on this day, per dollar, in basis points: the later mid-price against the price.

    ``warned`` are those hit in the direction of a forecast beyond the threshold that was known one step before the trade; ``calm`` are
    all others. ``value`` are dollars.
    """
    row = books.step_of(orders["time"].to_numpy(), m.table["last"].to_numpy())
    kept = row >= 1
    row, side, price = row[kept], orders["side"].to_numpy(float)[kept], orders["price"].to_numpy(float)[kept]
    value = orders["size"].to_numpy(float)[kept] * (1.0 if m.kind == "inverse" else price)
    with np.errstate(invalid="ignore"):
        warned = side * forecast[row - 1] > threshold
    known, out = np.isfinite(forecast[row - 1]), {}
    for h in FILL_HORIZONS:
        end = row + arena.steps(h)
        there = known & (end < len(m.mid))
        there[there] = m.good[end[there]]
        loss = side[there] * (m.mid[end[there]] / price[there] - 1.0) * 1e4
        for name, own in (("warned", warned[there]), ("calm", ~warned[there])):
            weight = value[there] * own
            out[f"{name}_{h}"] = weight @ loss / weight.sum() if weight.sum() > 0 else np.nan
            out[f"{name}_value_{h}"] = weight.sum()
    return out


# ----------------------------------------------------------------------- kept on disk


def kept_moments(slug: str, symbol: str, stamp: str, kind: str, travel: float = TRAVEL) -> pd.DataFrame:
    def make() -> pd.DataFrame:
        return moments(symbol, stamp, kind, travel)

    return sources.cached(f"{slug}-moments{travel:g}-{kind}-{symbol}-{stamp}", make).set_index(["block", "row"])


def model(slug: str, symbol: str, day: object, kind: str) -> tuple:
    """Columns and weights of the forecast for a day, from the four sampled days before it; None on the first day."""
    before = [kept_moments(slug, symbol, f"{d:%Y-%m-%d}", kind) for d in arena.earlier(day)]
    if not before:
        return None
    sums, order = total(before)
    columns = names(sums.index, order, ("own", "twin", "binance"))
    return columns, fitted(sums, columns, "mid")


def forecaster(slug: str):
    """The signal for the yardstick: the expected move of the mid-price in 0.5 s, basis points."""

    def forecast(m: arena.Market) -> np.ndarray:
        found = model(slug, m.symbol, m.day, m.kind)
        if found is None:
            return np.full(len(m.mid), np.nan)
        columns, weights = found
        return weights[0] + features(m, traded=False)[columns].to_numpy() @ weights[1:]

    return forecast


def kept_trades(slug: str, symbol: str, stamp: str, kind: str, threshold: float) -> pd.Series:
    """The paper's rule and the resting orders of one day."""

    def make() -> pd.DataFrame:
        m = arena.market(symbol, stamp, kind)
        forecast = np.where(m.good, forecaster(slug)(m), np.nan)
        orders = books.read("orders", symbol, stamp, kind)
        return pd.DataFrame([{**turned(forecast, m, threshold), **fills(forecast, m, orders, threshold)}])

    if not np.isfinite(threshold):  # no four earlier days with a forecast
        return pd.Series(dtype=float)
    return sources.cached(f"{slug}-trades-{kind}-{symbol}-{stamp}", make).iloc[0]
