"""
Cont, Kukanov and Stoikov (2014): price changes over ten seconds follow the imbalance of all orders at the best quotes.

Every change of the best bid or ask adds to the order flow imbalance (OFI). A day of a contract is reduced to 8,640
rows of ten seconds, and these to 48 regressions of half an hour. Estimates are averages over half-hours, then
contracts, then days; their errors come from the days.
"""

from functools import lru_cache
from typing import NamedTuple

import numpy as np
import pandas as pd

from paperlab import stats
from paperlab.sources import cached, fetch
from paperlab.study import Effect, mean_effect

HALF_HOUR = 180  # intervals in one regression
MINUTE = 6  # intervals
AUTHOR_QUOTES = "https://raw.githubusercontent.com/sstoikov/microprice/master/{symbol}_20110301_20110331.csv"


# ------------------------------------------------------------------- the half-hours


@lru_cache(maxsize=None)
def panel(study, exchange: str) -> pd.DataFrame:
    """The half-hours of every sampled day that the study may see."""
    plan, parts, reduce = study.design[exchange], [], study.module("reduce")
    days = pd.date_range(plan["first"], plan["last"], freq=f"{plan['every']}D")
    for day in study.visible(pd.Series(0, index=days)).index:
        for contract in plan["contracts"]:
            name = f"order-flow-imbalance-{exchange}-{contract}-{day:%Y-%m-%d}"
            rows = cached(name, reduce.reader(exchange, contract, f"{day:%Y-%m-%d}"), keep_raw=False)
            parts.append(half_hours(rows).assign(day=day, contract=contract))
    return pd.concat(parts, ignore_index=True)


def author_quotes(study) -> pd.DataFrame:
    """Bank of America and Chevron in March 2011, one quote per second, published by Stoikov with a later paper."""
    names, parts = ["day", "second", "bid", "bid_size", "ask", "ask_size"], []
    reduce = study.module("reduce")
    for symbol in ("BAC", "CVX"):
        frame = pd.read_csv(fetch(AUTHOR_QUOTES.format(symbol=symbol)), header=None, names=names)
        frame.index = pd.Timestamp("1899-12-30") + pd.to_timedelta(frame.pop("day"), unit="D")
        for day, own in study.visible(frame).groupby(level=0):
            time, *quotes = own.to_numpy(dtype=float).T
            rows, _ = reduce.ten_seconds([(time * 1000.0, *quotes)], 34_200_000, 2340)  # 9:30 to 16:00
            parts.append(half_hours(rows).assign(day=day, contract=symbol))
    return pd.concat(parts, ignore_index=True)


# ------------------------------------------------------------------- the regressions


class Fit(NamedTuple):
    slope: np.ndarray  # one row per regression, one column per regressor
    t: np.ndarray  # with White's standard errors, as in the paper
    r2: np.ndarray


def fit(y: np.ndarray, *regressors: np.ndarray) -> Fit:
    """Least squares with a constant, one regression per row of ``y``; rows without any variation give NaN."""
    y = y - y.mean(axis=1, keepdims=True)
    x = np.stack([r - r.mean(axis=1, keepdims=True) for r in regressors], axis=2)
    scale = np.sqrt((x**2).mean(axis=1))
    alive = (scale > 0).all(axis=1) & (y != 0).any(axis=1)
    slope, t, r2 = np.full(scale.shape, np.nan), np.full(scale.shape, np.nan), np.full(len(y), np.nan)
    y, x, scale = y[alive], x[alive] / scale[alive][:, None, :], scale[alive]
    bread = np.linalg.pinv(np.einsum("hni,hnj->hij", x, x))
    b = np.einsum("hij,hnj,hn->hi", bread, x, y)
    residual = y - np.einsum("hni,hi->hn", x, b)
    influence = np.einsum("hij,hnj,hn->hni", bread, x, residual)
    slope[alive], t[alive] = b / scale, b / np.sqrt((influence**2).sum(axis=1))
    r2[alive] = 1.0 - (residual**2).sum(axis=1) / (y**2).sum(axis=1)
    return Fit(slope, t, r2)


def broken(quotes: np.ndarray) -> np.ndarray:
    """
    Half-hours that, with the minute after them, touch a minute without any quote.

    These contracts send several quotes per second, so a silent minute is a hole in the record: the same
    minutes are missing in all contracts. Trades go on in a hole while the last known price stands still.
    """
    starts = np.flatnonzero(np.convolve(quotes == 0, np.ones(MINUTE), mode="valid") == MINUTE)
    hole = np.zeros(len(quotes) + MINUTE, dtype=bool)
    for shift in range(MINUTE):
        hole[starts + shift] = True
    return np.array([hole[k:k + HALF_HOUR + MINUTE].any() for k in range(0, len(quotes), HALF_HOUR)])


def half_hours(rows: pd.DataFrame) -> pd.DataFrame:
    """Every regression of the paper in every half-hour, and the sums that the other estimates need."""

    def table(values) -> np.ndarray:
        return np.asarray(values, dtype=float).reshape(-1, HALF_HOUR)

    inside, tick = rows.iloc[1:], rows["tick"].iloc[0]
    mid = rows["mid"].to_numpy() / tick
    change, ofi = table(np.diff(mid)), table(inside["ofi"])
    line, curve = fit(change, ofi), fit(change, ofi, ofi * np.abs(ofi))
    out = {"r2": line.r2, "slope": line.slope[:, 0], "t": line.t[:, 0], "r2_curve": curve.r2,
           "t_curve": curve.t[:, 1], "quotes": table(inside["quotes"]).sum(axis=1), "tick": tick,
           "price": table(inside["mid"]).mean(axis=1)}
    for name, unit in (("depth", 1.0), ("spread", tick)):  # averages over quotes, as in the paper
        out[name] = table(inside[name]).sum(axis=1) / np.maximum(out["quotes"], 1.0) / unit
    for name in ("quiet", "100ms", "1s"):
        out[f"r2_{name}"] = fit(change, table(inside[f"ofi_{name}"])).r2

    later = np.append(mid[1 + MINUTE:], np.full(MINUTE, np.nan))  # one minute after the end of each interval
    known, now, later = table(~np.isnan(later)) > 0, table(mid[1:]), table(np.nan_to_num(later))
    push = np.nan_to_num(line.slope) * ofi * known  # no mean is taken out: it would contain the flow of that minute
    out["move_now"], out["move_later"] = (push * change).sum(axis=1), (push * (later - now + change)).sum(axis=1)
    left_out = broken(inside["quotes"].to_numpy())
    usual = np.where(left_out, np.inf, np.quantile(np.abs(ofi), 0.9, axis=1))  # strong: above the 90th percentile
    strong = known & (np.abs(ofi) > np.append(np.inf, usual[:-1])[:, None])  # of the half-hour before
    out["follow"] = (strong * np.sign(ofi) * (later / now - 1.0) * 1e4).sum(axis=1)
    out["follow_count"] = strong.sum(axis=1)

    if "trades" in rows:
        trades = table(inside["trades"])
        alone, both = fit(change, trades), fit(change, ofi, trades)
        out |= {"r2_trades": alone.r2, "r2_both": both.r2, "t_trades_beside": both.t[:, 1]}
        out |= {f"{name}_{side}": table(inside[f"{name}_{side}"]).sum(axis=1)
                for name in ("value", "earned", "moved") for side in ("all", "with", "against")}
    return pd.DataFrame(out)[~left_out]


# ------------------------------------------------------------------------ the estimates


def daily(halves: pd.DataFrame, column: str) -> pd.Series:
    """Average over the half-hours of a contract, then over contracts: one value per day."""
    return halves.groupby(["day", "contract"])[column].mean().groupby("day").mean()


def daily_ratio(halves: pd.DataFrame, top: str, bottom: str) -> pd.Series:
    """Ratio of two sums over the day of a contract, then the average over contracts."""
    sums = halves.groupby(["day", "contract"])
    return (sums[top].sum() / sums[bottom].sum()).groupby("day").mean()


def depth_exponent(halves: pd.DataFrame, days: pd.DatetimeIndex) -> stats.Test:
    """
    The lambda of equation (5): log impact on log depth, one regression per contract, minus the average slope.

    A slope is a sum over days divided by another, so ``ratio_test`` gives its error; all half-hours of a day move together.
    """
    used, slopes = halves[halves["day"].isin(days) & (halves["slope"] > 0)], []
    error, weight = np.zeros(len(days)), np.zeros(len(days))
    for _, own in used.groupby("contract"):
        x, y = np.log(own["depth"].to_numpy()), np.log(own["slope"].to_numpy())
        x, y, day = x - x.mean(), y - y.mean(), days.get_indexer(own["day"])
        slopes.append(x @ y / (x @ x))
        error += np.bincount(day, x * (y - slopes[-1] * x) / (x @ x), minlength=len(days))
        weight += np.bincount(day, x * x / (x @ x), minlength=len(days))
    return stats.ratio_test(error + np.mean(slopes) * weight, weight).scaled(-1.0)


def effects(study):
    binance, bybit = panel(study, "binance"), panel(study, "bybit")
    share, days = daily(binance, "r2"), pd.DatetimeIndex(sorted(binance["day"].unique()))
    lost = daily_ratio(binance, "moved_all", "value_all") - daily_ratio(binance, "earned_all", "value_all")
    return [
        mean_effect("order_flow", share),
        mean_effect("beyond_trades", share - daily(binance, "r2_trades")),
        Effect("depth_exponent", days, lambda mask: depth_exponent(binance, days[mask])),
        mean_effect("still_there", daily_ratio(binance, "move_later", "move_now")),
        mean_effect("resting_order_loss", lost, scale=1.0),
        mean_effect("on_bybit", daily(bybit, "r2_100ms")),
    ]


# ---------------------------------------------------------------------------- the tables


def _mean(column: str, scale: float = 1.0):
    return lambda halves: scale * halves.groupby("contract")[column].mean().mean()


def _significant(column: str, sign: int = 0):
    """Percentage of half-hours with a t beyond 1.96, on both sides or on the side of ``sign``."""
    def share(halves: pd.DataFrame) -> float:
        t = halves[column].dropna()
        return 100.0 * ((t * sign if sign else t.abs()) > 1.96).groupby(halves["contract"]).mean().mean()
    return share


def _lambda(halves: pd.DataFrame) -> float:
    return depth_exponent(halves, pd.DatetimeIndex(sorted(halves["day"].unique()))).estimate


def _constant(halves: pd.DataFrame) -> float:
    """The c of equation (6): impact on depth to the power minus lambda, one regression per contract."""
    found = []
    for _, own in halves[halves["slope"] > 0].groupby("contract"):
        power = np.polyfit(np.log(own["depth"]), np.log(own["slope"]), 1)[0]
        found.append(np.polyfit(own["depth"] ** power, own["slope"], 1)[0])
    return float(np.mean(found))


# label, average over 50 stocks (Tables 2 to 4 of the paper, page 9 for the curve), column it needs, how to compute it
MEASURES = [  # shown in the report
    ("Half-hours", 50.0 * 273, "t", len),
    ("R² of order flow, every quote %", 65.0, "r2", _mean("r2", 100.0)),
    ("… ten quotes a second %", None, "r2_100ms", _mean("r2_100ms", 100.0)),
    ("… one quote a second %", None, "r2_1s", _mean("r2_1s", 100.0)),
    ("… without the quotes that change a price %", None, "r2_quiet", _mean("r2_quiet", 100.0)),
    ("R² of trades alone %", 32.0, "r2_trades", _mean("r2_trades", 100.0)),
    ("R² of both %", 67.0, "r2_both", _mean("r2_both", 100.0)),
    ("Exponent of depth", 0.98, "slope", _lambda),
]
DETAILS = [  # kept in results/details.csv
    ("Constant c", 0.45, "slope", _constant),
    ("t of the slope", 11.47, "t", _mean("t")),
    ("R² with a curved line %", 68.0, "r2_curve", _mean("r2_curve", 100.0)),
    ("R² for Bank of America, one quote a second %", 79.0, "r2_1s", lambda h: _mean("r2_1s", 100.0)(h[h["contract"] == "BAC"])),
    ("Trades significant beside order flow, % of half-hours", 31.0, "t_trades_beside", _significant("t_trades_beside")),
    ("Curve significant, % of half-hours", 9.0, "t_curve", _significant("t_curve")),
    ("… and flatter for large imbalances, % of half-hours", None, "t_curve", _significant("t_curve", -1)),
    ("Part of the move still there a minute later %", None, "move_later",
     lambda h: 100.0 * daily_ratio(h, "move_later", "move_now").mean()),
]


def comparison(study, measures) -> pd.DataFrame:
    """The averages of the paper beside ours. What a source cannot show is left out."""
    binance, bybit = panel(study, "binance"), panel(study, "bybit")
    samples = {"BAC and CVX 2011": author_quotes(study).drop(columns=["r2", "r2_100ms", "r2_quiet"]),
               "Binance development": binance[binance["day"] <= study.development[1]]}
    if not study.sealed:
        samples["Binance later"] = binance[binance["day"] > study.development[1]]
        samples["Bybit later"] = bybit[bybit["day"] > study.development[1]].drop(columns=["r2", "r2_quiet"])
    table = pd.DataFrame([{"Average": label, "Paper": paper} for label, paper, _, _ in measures])
    for name, halves in samples.items():
        table[name] = [compute(halves) if column in halves else None for _, _, column, compute in measures]
    return table


def newest(study, halves: pd.DataFrame) -> pd.DataFrame:
    """The later days once they are open, the development days before."""
    return halves if study.sealed else halves[halves["day"] > study.development[1]]


def contracts(study) -> pd.DataFrame:
    """Contract by contract, from the coarsest price grid to the finest."""
    binance, rows = panel(study, "binance"), []
    development = binance[binance["day"] <= study.development[1]].groupby("contract")["r2"].mean()
    for name, own in newest(study, binance).groupby("contract"):
        lost = daily_ratio(own, "moved_all", "value_all") - daily_ratio(own, "earned_all", "value_all")
        rows.append({
            "Contract": name, "Tick in bps": (own["tick"] / own["price"]).mean() * 1e4,
            "Spread in ticks": own["spread"].mean(), "Million quotes a day": own.groupby("day")["quotes"].sum().mean() / 1e6,
            "Depth in thousand dollars": (own["depth"] * own["price"]).mean() / 1e3,
            "Order flow in development %": 100.0 * development[name], "Order flow %": 100.0 * own["r2"].mean(),
            "Trades %": 100.0 * own["r2_trades"].mean(),
            "Both %": 100.0 * own["r2_both"].mean(), "Exponent of depth": _lambda(own),
            "Resting order loses bps": lost.mean(),
        })
    return pd.DataFrame(rows).sort_values("Tick in bps", ascending=False)


def sides(study) -> pd.DataFrame:
    """Who earns and who pays, in basis points of the value traded and before fees; fees come last."""
    halves, fees, rows = newest(study, panel(study, "binance")), study.design["costs"], []
    for who, side in (("Resting order, any trade", "all"), ("… hit by a trade with the last imbalance", "with"),
                      ("… hit by a trade against it", "against")):
        earned, moved = (daily_ratio(halves, f"{name}_{side}", f"value_{side}") for name in ("earned", "moved"))
        result = stats.mean_test(earned - moved)
        rows.append({"Who": who, "Share of value %": 100.0 * daily_ratio(halves, f"value_{side}", "value_all").mean(),
                     "Half-spread earned": earned.mean(), "Price moves against it": moved.mean(),
                     "Result": result.estimate, "t": result.t})
    follow = stats.mean_test(daily_ratio(halves, "follow", "follow_count"))
    rows += [{"Who": "Follower of a strong imbalance, one minute", "Result": follow.estimate, "t": follow.t},
             {"Who": "Fee of a market order", "Result": -fees["market_order_bps"]},
             {"Who": "Fee of a resting order", "Result": -fees["resting_order_bps"]}]
    return pd.DataFrame(rows)


def calendar(study) -> pd.DataFrame:
    """Does the relation fade? The contracts read on both exchanges, at ten quotes a second."""
    bybit, columns = panel(study, "bybit"), []
    binance = panel(study, "binance")
    for name, halves in (("Binance", binance[binance["contract"].isin(bybit["contract"])]), ("Bybit", bybit)):
        share = 100.0 * daily(halves, "r2_100ms")
        half = share.groupby([f"{day.year}, {'first' if day.month < 7 else 'second'} half" for day in share.index])
        columns += [half.size().rename(f"{name} days"), half.mean().rename(f"{name} %")]
    return pd.concat(columns, axis=1).rename_axis("Half-year").sort_index().reset_index()


def tables(study):
    return {"comparison": comparison(study, MEASURES), "details": comparison(study, DETAILS),
            "contracts": contracts(study), "sides": sides(study), "calendar": calendar(study)}
