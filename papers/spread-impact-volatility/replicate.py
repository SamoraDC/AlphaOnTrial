"""Does the spread pay for the impact of trades? The paper's line, its volatility relation and its market maker on eight crypto futures."""

from functools import lru_cache
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, sources, stats, yardstick
from paperlab.study import MINIMUM_OBSERVATIONS, Effect, mean_effect

VERSIONS = {"line": "As in the paper: quoted spread, weighted by value", "line_v": "Correlation of signs weighted by value as well",
            "line_paid": "Spread really paid, not the quoted one", "line_inside": "Only orders that the best price could serve",
            "line_each": "Every order alike", "line_book": "Mid-price of the last book, up to 0.1 s old"}

ENOUGH = 1000  # trades of a day; the line of fewer can fall close to zero, and one ratio of thousands of percent would decide the average


@lru_cache(maxsize=1)
def days(study) -> pd.DataFrame:
    """One row per contract and day: the averages of reduce.py, whether the contract is coarse that day, and the result of resting orders after costs."""
    code = study.module("reduce")
    pairs = [(symbol, f"{day:%Y-%m-%d}") for symbol in arena.LINEAR for day in yardstick.calendar(study)]
    rows = crew.each(lambda pair: sources.cached(f"{study.slug}-{pair[0]}-{pair[1]}", code.reader(*pair)).iloc[0], pairs)
    frame = pd.DataFrame(rows).reset_index(drop=True)
    frame.insert(0, "day", [pd.Timestamp(day) for _, day in pairs])
    frame.insert(0, "contract", [symbol for symbol, _ in pairs])
    frame.loc[frame["trades"] < ENOUGH, list(VERSIONS)] = np.nan
    rank = frame.groupby("day")["tick_bp"].rank(method="first", ascending=False)
    frame["coarse"] = rank <= frame.groupby("day")["tick_bp"].transform("size") / 2.0
    paid = [fees.fee("bybit", "linear", study.design["costs"]["client"], day) for day in frame["day"]]
    frame["maker_fee"], frame["taker_fee"] = [fee.maker for fee in paid], [fee.taker for fee in paid]
    for rule in arena.FILLS:
        frame[f"net_{rule}"] = frame[f"good_{rule}"] - frame["maker_fee"] - frame[f"leave_{rule}"] - frame["taker_fee"]
    frame["speed"] = frame["maker_1"] - frame["maker_100"]
    frame["closer"] = 100.0 * (frame["with_sigma"] - frame["with_clock"])
    return frame


def effects(study) -> List[Effect]:
    frame = days(study)
    level = yardstick.by_day(frame, "line")
    known = frame.dropna(subset=["moves", "varies"]).groupby("day")[["moves", "varies"]].sum()  # all contracts together: the covariance of one is noisy

    def follow(mask: np.ndarray) -> Optional[stats.Test]:
        return stats.ratio_test(known["moves"].to_numpy()[mask], known["varies"].to_numpy()[mask]).scaled(100.0)

    # a contract without a value on some days must not look like a change: only distances from the average of each contract count
    same = yardstick.by_day(frame.assign(line=frame["line"] - frame.groupby("contract")["line"].transform("mean") + level.mean()), "line")

    def fade(mask: np.ndarray) -> Optional[stats.Test]:
        return yardstick.fade(pd.DatetimeIndex(same.index[mask]), same.to_numpy()[mask])

    return [
        mean_effect("level", level, scale=1.0),
        Effect("follow", pd.DatetimeIndex(known.index), follow),
        mean_effect("volatility", yardstick.by_day(frame, "closer"), scale=1.0),
        mean_effect("speed", yardstick.by_day(frame, "speed"), scale=1.0),
        mean_effect("resting", yardstick.by_day(frame, "good_back"), yardstick.by_day(frame, "net_back"), scale=1.0),
        Effect("level_fades", pd.DatetimeIndex(same.index), fade),
    ]


# ------------------------------------------------------------------------ tables


def tables(study) -> Dict[str, pd.DataFrame]:
    frame, code, method = days(study), study.module("reduce"), study.design["method"]
    follower = yardstick.measure(study, code.last_orders, method["follow_seconds"])
    joined = frame.assign(follow=follower[f"gross_{method['follow_seconds']}"].to_numpy(), taker=yardstick.after_fees(follower).to_numpy(),
                          pinned=100.0 * frame["one_step"], fits=100.0 * frame["in_best"], unseen=100.0 * frame["hidden"])
    calendar = {"Spread, % of the line": "line", "… at prices paid": "line_paid", "Maker, one trade": "maker_1", "Maker, 100 trades": "maker_100",
                "Resting order per fill": "good_back", "… after costs": "net_back", "Copy-cat after costs": "taker", "Met hidden orders, % of value": "unseen"}
    contracts = {"Spread, % of the line": "line", "… at prices paid": "line_paid", "Price step, bp": "tick_bp", "Spread one step, % of trades": "pinned",
                 "Spread, bp": "spread", "Impact, bp": "impact_1", "Maker, one trade": "maker_1", "End of the queue": "made_back_10", "After costs": "net_back"}
    old, new = (lambda table: table[table["day"] <= arena.DEVELOPMENT_END]), (lambda table: table[table["day"] > arena.DEVELOPMENT_END])
    test = old if study.sealed else new  # the later days alone, as soon as there are any
    return {
        "paper": paper_table(sources.cached(f"{study.slug}-paris", code.paris()), old(frame), new(frame)),
        "law": law_table(old(frame), new(frame)), "speed": speed_table(old(frame), new(frame)),
        "hours": hours_table(old(frame), new(frame)), "maker": maker_table(test(frame)),
        "calibration": calibration_table(study, code), "horizon": yardstick.horizon_table(test(follower), method["final"]),
        "delay": yardstick.delay_table(test(follower)), "calendar": yardstick.calendar_table(joined, calendar),
        "contracts": yardstick.contract_table(test(joined), contracts), "development": development_table(old(joined)),
    }


def development_table(frame: pd.DataFrame) -> pd.DataFrame:
    """The development days by contract; unlike the other tables it stays the same when the later days are open."""
    columns = {"Spread, % of the line": "line", "… at prices paid": "line_paid", "Spread one step, % of trades": "pinned",
               "Fits into the best price, % of value": "fits", "Spread, bp": "spread", "Impact, bp": "impact_1", "Maker, one trade": "maker_1"}
    rows = [(name, own) for name, own in frame.groupby("contract", sort=False)]
    rows += [("Fine steps", frame[~frame["coarse"]]), ("Coarse steps", frame[frame["coarse"]]), ("All", frame)]
    return pd.DataFrame([{"Contract": name, **{title: own[column].mean() for title, column in columns.items()}} for name, own in rows])


def through_zero(x: np.ndarray, y: np.ndarray) -> float:
    return float(x @ y / (x @ x))


def fit(x: np.ndarray, y: np.ndarray) -> float:
    """R2 of the line through zero, against the mean."""
    return float(1.0 - np.sum((y - through_zero(x, y) * x) ** 2) / np.sum((y - y.mean()) ** 2))


def relations(spread: pd.Series, impact: pd.Series, plain: pd.Series, each: pd.Series, follow: pd.Series, growth: pd.Series, sigma: pd.Series) -> list:
    """The relations of the paper across stocks or contracts, one average of each quantity per contract."""
    return [through_zero(impact.to_numpy(), spread.to_numpy()), (2.0 / (1.0 - follow)).mean(), through_zero(each.to_numpy(), plain.to_numpy()),
            growth.mean(), through_zero(each.to_numpy() ** 2, sigma.to_numpy() ** 2), through_zero(sigma.to_numpy(), plain.to_numpy()),
            fit(sigma.to_numpy(), plain.to_numpy()), float(np.polyfit(np.log(each / (1.0 - follow)), np.log(plain), 1)[0])]


def paper_table(paris: pd.DataFrame, development: pd.DataFrame, later: pd.DataFrame) -> pd.DataFrame:
    """The article's numbers, what its own Table 2 gives, and the same relations across our eight contracts."""
    names = ["Slope of spread on impact, by value traded", "The line 2/(1-C1)", "Slope of spread on impact, every trade alike",
             "Impact later over impact at once", "Variance per trade over squared impact", "Spread over volatility per trade", "… its R2", "Spread rises, % per 1% of the line"]
    table = pd.DataFrame({"Across stocks or contracts": names, "Paper prints": [2.86, 2.64, np.nan, 1.75, 10.9, 1.58, 0.96, np.nan]})
    p = paris
    table["Its Table 2 gives"] = relations(p["spread"], p["impact_1"], p["spread"], p["impact_1"], p["follow"], p["growth"], p["sigma"])
    table.loc[0, "Its Table 2 gives"] = np.nan  # the table has no averages by value
    for name, frame in (("Development", development), ("Later days", later)):
        if len(frame):
            own = frame.groupby("contract")[["spread", "impact_1", "plain", "each_1", "follow", "impact_100", "sigma"]].mean()
            table[name] = relations(own["spread"], own["impact_1"], own["plain"], own["each_1"], own["follow"], own["impact_100"] / own["impact_1"], own["sigma"])
    return table


def average(series: pd.Series, null: float = 0.0) -> tuple:
    """Mean and t-statistic against ``null``; no t for a few days, whose standard error has one or two degrees of freedom."""
    series = series.dropna()
    if not len(series):
        return np.nan, np.nan
    test = stats.mean_test(series.to_numpy() - null)
    return test.estimate + null, test.t if test.n >= MINIMUM_OBSERVATIONS else np.nan


def halves(frame: pd.DataFrame, column: str) -> pd.Series:
    """Average of the coarse contracts (True) and of the others, days first."""
    return frame.groupby(["day", "coarse"])[column].mean().unstack().mean()


def law_table(development: pd.DataFrame, later: pd.DataFrame) -> pd.DataFrame:
    """The spread in percent of its line, measured in several ways."""
    test, rows = later if len(later) else development, []
    for column, name in VERSIONS.items():
        value, t = average(yardstick.by_day(test, column), 100.0)
        split, bitcoin = halves(test, column), test.loc[test["contract"] == "BTCUSDT", column].mean()
        rows.append({"Spread, % of the line": name, "Development": yardstick.by_day(development, column).mean(), "Later days": value if len(later) else np.nan,
                     "t against 100": t, "Fine steps": split[False], "Coarse steps": split[True], "Bitcoin": bitcoin})
    return pd.DataFrame(rows)


def speed_table(development: pd.DataFrame, later: pd.DataFrame) -> pd.DataFrame:
    """The paper's market maker by the number of trades for which he holds, basis points of the value taken, before fees."""
    test, rows = later if len(later) else development, []
    for lag in (1, 10, 100, 1000):
        value, t = average(yardstick.by_day(test, f"maker_{lag}"))
        paid, paid_t = average(yardstick.by_day(test, f"dealer_{lag}"))
        split = halves(test, f"maker_{lag}")
        rows.append({"Holds for, trades": lag, "Development": yardstick.by_day(development, f"maker_{lag}").mean(), "Later days": value if len(later) else np.nan,
                     "t": t, "Fine steps": split[False], "Coarse steps": split[True], "At prices paid": paid, "t of it": paid_t})
    return pd.DataFrame(rows)


def hours_table(development: pd.DataFrame, later: pd.DataFrame) -> pd.DataFrame:
    """Hour by hour inside a day: does the spread follow the line, does it follow the line of an hour twelve hours away, and which volatility does it follow?"""
    test, rows = later if len(later) else development, []
    for name, own in (("Development, all contracts", development), ("Later days, all contracts", later), ("Fine steps", test[~test["coarse"]]),
                      ("Coarse steps", test[test["coarse"]]), ("Bitcoin", test[test["contract"] == "BTCUSDT"])):
        known = own.dropna(subset=["moves", "varies"])
        if len(known):
            rows.append({"Hours of": name, "Spread rises, % per 1% of the line": known["moves"].sum() / known["varies"].sum(),
                         "… with the line of 12 hours away": known["chance"].sum() / known["varies"].sum(),
                         "Correlation with volatility per trade": own["with_sigma"].mean(), "… with volatility per hour": own["with_clock"].mean()})
    return pd.DataFrame(rows)


def maker_table(frame: pd.DataFrame) -> pd.DataFrame:
    """
    Orders at the best price under the four rules for their fill, basis points per fill. "Wide hours" follow an hour in which the spread was
    high against its line for that day, "narrow hours" the others. The last columns are the paper's own rule: quote only where the spread was
    above its line.
    """
    rows = []
    for rule in arena.FILLS:
        found = {name: yardstick.by_day(frame, column).mean() for name, column in
                 (("filled", f"filled_{rule}"), ("all", f"made_{rule}_10"), ("later", f"made_{rule}_60"), ("good", f"good_{rule}"),
                  ("bad", f"bad_{rule}"), ("net", f"net_{rule}"))}
        count = frame[f"count_{rule}"].sum()
        rows.append({"Filled": rule, "% filled": 100.0 * found["filled"], "After 10 s": found["all"], "After 60 s": found["later"],
                     "Wide hours": found["good"], "Narrow hours": found["bad"], "Wide hours after costs": found["net"],
                     "Spread above its line": frame[f"above_{rule}"].sum() / count if count else np.nan, "Fills a day there": count / frame["day"].nunique()})
    return pd.DataFrame(rows)


def calibration_table(study, code) -> pd.DataFrame:
    """Binance on two development days: the spread in percent of its line with every quote, in our way, and with the last book of a tenth of a second."""
    pairs = [(symbol, day) for symbol in arena.LINEAR for day in study.design["method"]["calibration_days"]]
    found = pd.DataFrame([sources.cached(f"{study.slug}-quotes-{symbol}-{day}", code.calibration(symbol, day), keep_raw=False).iloc[0] for symbol, day in pairs])
    found.insert(0, "contract", [symbol for symbol, _ in pairs])
    table = found.groupby("contract", sort=False)[["exact_line", "trade_line", "book_line", "exact_maker_1", "trade_maker_1", "exact_impact_1", "trade_impact_1"]].mean()
    table.loc["Average"] = table.mean()
    return table.reset_index().set_axis(["Contract", "Every quote", "From the trade", "Last book", "Maker, every quote", "Maker, from the trade",
                                         "Impact, every quote", "Impact, from the trade"], axis=1)
