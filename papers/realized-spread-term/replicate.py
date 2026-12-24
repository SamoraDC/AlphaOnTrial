"""What a passive trader has left some time after a trade: the paper's curve on eight crypto futures, and its use by a maker and by a taker."""

from functools import lru_cache
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, sources, stats, yardstick
from paperlab.study import MINIMUM_OBSERVATIONS, Effect, mean_effect

SHOWN = (0.0, 0.1, 0.2, 0.5, 1.0, 5.0, 15.0, 60.0, 600.0)  # seconds of the table; 0 is the effective spread
PAPER = {0.0: 2.0, 0.1: 1.3, 1.0: 1.46}  # all stocks in 2015, working paper, pp. 10-11; its Figure 3 has about 0.9 after 1 s instead of 1.46


@lru_cache(maxsize=1)
def days(study) -> pd.DataFrame:
    """One row per contract and day: the averages of reduce.py, the half to which the contract belongs, and the fees."""
    code = study.module("reduce")
    pairs = [(symbol, f"{day:%Y-%m-%d}") for symbol in arena.LINEAR for day in yardstick.calendar(study)]
    rows = crew.each(lambda pair: sources.cached(f"{study.slug}-{pair[0]}-{pair[1]}", code.reader(*pair)).iloc[0], pairs)
    frame = pd.DataFrame(rows).reset_index(drop=True)
    frame.insert(0, "day", [pd.Timestamp(day) for _, day in pairs])
    frame.insert(0, "contract", [symbol for symbol, _ in pairs])
    rank = frame.groupby("day")["tick_bp"].rank(method="first", ascending=False)
    frame["coarse"] = rank <= frame.groupby("day")["tick_bp"].transform("size") / 2.0
    paid = [fees.fee("bybit", "linear", study.design["costs"]["client"], day) for day in frame["day"]]
    frame["maker_fee"], frame["taker_fee"] = [fee.maker for fee in paid], [fee.taker for fee in paid]
    for rule in arena.FILLS:
        frame[f"net_{rule}"] = frame[f"made_{rule}_1"] - frame["maker_fee"] - frame[f"leave_{rule}_1"] - frame["taker_fee"]
        frame[f"both_rest_{rule}"] = frame[f"made_{rule}_1"] - 2.0 * frame["maker_fee"]
    first = np.array(code.FIRST_SECOND)
    curve = frame[[f"each_{h}" for h in first]].to_numpy()
    frame["slope"], frame["intercept"] = line(first, curve)
    frame["later_slope"], _ = line(first[1:], curve[:, 1:])
    frame["size_matters"] = frame["each_1.0"] - frame["all_1.0"]
    return frame


def line(horizons: np.ndarray, curve: np.ndarray) -> tuple:
    """
    Fall per second and value at zero of the straight line through each row of ``curve``, as in equation (3) for horizons up to one second.

    Every trade has all horizons, so the line through the averages is the regression over all trades of the day.
    """
    x = horizons - horizons.mean()
    slope = (curve - curve.mean(axis=1, keepdims=True)) @ x / (x @ x)
    return -slope, curve.mean(axis=1) - slope * horizons.mean()


def together(frame: pd.DataFrame, horizon: float) -> pd.Series:
    """All contracts as one market, as the paper adds up all stocks: dollars earned over dollars traded, per day."""
    earned = (frame[f"all_{horizon}"] * frame["dollars"]).groupby(frame["day"]).sum(min_count=1)
    return earned / frame.groupby("day")["dollars"].sum()


def halves(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    """Average contract of each half, per day: columns True (coarse price steps) and False."""
    return frame.groupby(["day", "coarse"])[column].mean().unstack()


def effects(study) -> List[Effect]:
    frame = days(study)
    whole, split = together(frame, 1.0).dropna(), halves(frame, "all_1.0")
    year = (whole.index - pd.Timestamp("2023-01-01")).days.to_numpy() / 365.25

    def decline(mask: np.ndarray) -> Optional[stats.Test]:
        return stats.regression(whole.to_numpy()[mask], year[mask][:, None])[1].scaled(-1.0) if mask.sum() >= 24 else None

    return [
        mean_effect("after_one_second", whole, scale=1.0),
        mean_effect("slope", yardstick.by_day(frame, "slope"), scale=1.0),
        mean_effect("coarse_steps", split[True] - split[False], scale=1.0),
        mean_effect("size_matters", yardstick.by_day(frame, "size_matters"), scale=1.0),
        mean_effect("resting_order", yardstick.by_day(frame, "made_back_1"), yardstick.by_day(frame, "net_back"), scale=1.0),
        Effect("yearly_decline", pd.DatetimeIndex(whole.index), decline),
    ]


# ------------------------------------------------------------------------ tables


def tables(study) -> Dict[str, pd.DataFrame]:
    frame, method = days(study), study.design["method"]
    follower = yardstick.measure(study, study.module("reduce").market_flow, method["follow"])
    joined = frame.assign(follow=follower["gross_60.0"].to_numpy(), taker=yardstick.after_fees(follower).to_numpy(),
                          hidden_share=100.0 * frame["hidden"], skipped=100.0 * frame["left_out"])
    columns = {"Left after 1 s, bp": "all_1.0", "… after 60 s": "all_60.0", "Resting order per fill": "made_back_1", "… after costs": "net_back",
               "Follower's move at 60 s": "follow", "Follower after costs": "taker"}
    described = {"Left after 1 s, bp": "all_1.0", "Effective spread, bp": "all_0.0", "Price step, bp": "tick_bp", "Spread in steps": "spread_ticks",
                 "Front of the queue, per fill": "made_front_1", "End of the queue, per fill": "made_back_1", "After costs": "net_back"}
    calendar = yardstick.calendar_table(joined, {**columns, "Met hidden orders, % of dollars": "hidden_share", "Orders left out, %": "skipped"})
    calendar.insert(2, "All together after 1 s, bp", yardstick.calendar_table(
        together(frame, 1.0).rename("whole").reset_index().assign(contract="all"), {"x": "whole"})["x"])
    old, new = (lambda table: table[table["day"] <= arena.DEVELOPMENT_END]), (lambda table: table[table["day"] > arena.DEVELOPMENT_END])
    test = old if study.sealed else new  # the later days alone, as soon as there are any
    return {
        "curve": curve_table(old(frame), test(frame)), "regression": regression_table(old(frame), new(frame)), "maker": maker_table(test(frame)),
        "fade": fade_table(test(frame), test(follower)), "horizon": yardstick.horizon_table(test(follower), method["final"]),
        "delay": yardstick.delay_table(test(follower)), "calendar": calendar, "contracts": yardstick.contract_table(test(joined), described),
    }


def average(series: pd.Series) -> tuple:
    """Mean and t-statistic; no t for a few days, whose standard error has one or two degrees of freedom."""
    test = stats.mean_test(series.dropna().to_numpy())
    return test.estimate, test.t if test.n >= MINIMUM_OBSERVATIONS else np.nan


def curve_table(development: pd.DataFrame, frame: pd.DataFrame) -> pd.DataFrame:
    """
    What is left by horizon. "All together" adds up the dollars of all contracts, on the days of ``frame`` and before on the ten development
    days; the other columns are averages over contracts, by dollars inside each except for "every order alike".
    """
    rows = []
    for h in SHOWN:
        value, t = average(together(frame, h))
        split = halves(frame, f"all_{h}").mean()
        rows.append({"Seconds": h, "Paper": PAPER.get(h, np.nan), "Development days": together(development, h).mean(), "All together": value,
                     "t": t, "Fine steps": split[False], "Coarse steps": split[True],
                     "Every order alike": yardstick.by_day(frame, f"each_{h}").mean(),
                     "Smaller than the queue": yardstick.by_day(frame, f"small_{h}").mean(),
                     "Whole best price": yardstick.by_day(frame, f"sweep_{h}").mean()})
    return pd.DataFrame(rows)


def regression_table(development: pd.DataFrame, later: pd.DataFrame) -> pd.DataFrame:
    """
    Table 2 of the paper for 2015. Horizon without profit: value at zero over fall per second, blank when nothing is left even at zero.

    The book is up to 0.1 s old, so the first point is too high and the line too steep: the last column leaves that point out.
    """
    rows = [("Paper, large stocks", 1.92, 0.65, np.nan), ("Paper, small stocks", 10.63, 0.57, np.nan)]
    for name, frame in (("Development", development), ("Later days", later)):
        if len(frame):
            value, fall, later_fall = (halves(frame, column).mean() for column in ("intercept", "slope", "later_slope"))
            rows += [(f"{name}, {'coarse' if coarse else 'fine'} steps", value[coarse], fall[coarse], later_fall[coarse]) for coarse in (False, True)]
    return pd.DataFrame([{"Trades of": name, "At once, bp": a, "Fall, bp per second": b, "Zero after, s": a / b if a > 0 and b > 0 else np.nan,
                          "Fall without the first point": c} for name, a, b, c in rows])


def maker_table(frame: pd.DataFrame) -> pd.DataFrame:
    """
    A resting order at the best price under the four rules for its fill, basis points per fill. The break-even fee is the one per side, with
    a waiting order on both legs, that leaves nothing; below zero it is a rebate.
    """
    rows = []
    for coarse in (False, True):
        for rule in arena.FILLS:
            found = {name: halves(frame, column)[coarse].mean() for name, column in
                     (("filled", f"filled_{rule}"), ("gain", f"made_{rule}_1"), ("later", f"made_{rule}_60"),
                      ("rest", f"both_rest_{rule}"), ("net", f"net_{rule}"))}
            rows.append({"Price steps": "coarse" if coarse else "fine", "Filled": rule, "% filled": 100.0 * found["filled"],
                         "After 1 s": found["gain"], "After 60 s": found["later"], "Two maker fees off": found["rest"],
                         "Out at the market": found["net"], "Break-even fee": found["gain"] / 2.0})
    return pd.DataFrame(rows)


def fade_table(frame: pd.DataFrame, follower: pd.DataFrame) -> pd.DataFrame:
    """Change per year in percent of the average (``yardstick.fade``), for amounts that are above zero."""
    rows = []
    for name, series in (("Loss of the passive side after 1 s", -together(frame, 1.0)),
                         ("Loss of a resting order per fill", -yardstick.by_day(frame, "made_back_1")),
                         ("Move 60 s after a strong market order", yardstick.by_day(follower, "gross_60.0"))):
        series = series.dropna()
        test = yardstick.fade(series.index, series.to_numpy())
        rows.append({"Amount": name, "Average, bp": series.mean(), "Change per year, %": test.estimate if test else np.nan,
                     "t": test.t if test else np.nan})
    return pd.DataFrame(rows)
