"""Budish, Cramton and Shim (2015): gaps between two contracts on the same asset, their number, their profit, and who pays for them."""

from functools import lru_cache
from typing import Dict, List

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, stats, yardstick
from paperlab.study import Effect, mean_effect

PAIRS = {"BTC inverse": ("BTCUSD", "inverse"), "BTC spot": ("BTCUSDT", "spot"), "ETH spot": ("ETHUSDT", "spot")}  # each against its USDT perpetual
MAIN = "BTC inverse"
WORKERS = 2


@lru_cache(maxsize=1)
def panel(study) -> pd.DataFrame:
    """One row per pair and day, from pairs.py, with the fees of that day for a round trip in both legs."""
    code, method = study.module("pairs"), study.design["method"]
    items = [(name, *PAIRS[name], f"{day:%Y-%m-%d}") for name in PAIRS for day in yardstick.calendar(study, PAIRS[name][1])]
    related = pd.concat(crew.each(lambda item: code.related(*item[1:]), items, WORKERS), ignore_index=True)
    found = pd.concat(crew.each(lambda item: code.kept_day(*item[1:], method["cut_bp"], method["average_correlation"]), items, WORKERS), ignore_index=True)
    frame = pd.concat([related, found], axis=1)
    frame.insert(0, "day", [pd.Timestamp(item[-1]) for item in items])
    frame.insert(0, "contract", [item[0] for item in items])
    for client in ("regular", "best"):
        frame[f"fees_{client}"] = [2.0 * sum(fees.fee("bybit", kind, client, item[-1]).taker for kind in ("linear", item[2])) for item in items]
    for delay in arena.DELAYS:
        frame[f"left_{delay}"] = frame[f"gross_{delay}"] - frame[f"10k_{delay}"]
        for client in ("regular", "best"):
            frame[f"{client}_{delay}"] = frame[f"left_{delay}"] - frame[f"fees_{client}"]
    frame["breakdown"] = frame["simple_60.0"] - frame["overlapping"]
    frame["extra_loss"] = frame["sniped"] - frame["other"]
    return frame


def main_pair(study) -> pd.DataFrame:
    return panel(study).query("contract == @MAIN").set_index("day").dropna(subset=["realised"])


def effects(study) -> List[Effect]:
    own = main_pair(study)
    days = pd.DatetimeIndex(own.index)

    def follows(mask: np.ndarray):
        return together(own["distance"].to_numpy()[mask], own["gaps"].to_numpy()[mask]) if mask.sum() >= 24 else None

    late = study.design["costs"]["delay_seconds"]
    return [
        mean_effect("gap_profit", own["realised"], scale=1.0),
        Effect("follows_volatility", days, follows),
        mean_effect("breakdown", own["breakdown"], scale=1.0),
        mean_effect("stale_quotes", own["extra_loss"], scale=1.0),
        mean_effect("taker", own[f"gross_{late}"], own[f"{study.design['costs']['client']}_{late}"], scale=1.0),
        Effect("fade", days, lambda mask: yardstick.fade(days[mask], own["realised"].to_numpy()[mask])),
    ]


def together(x: np.ndarray, y: np.ndarray) -> stats.Test:
    """Correlation of two daily numbers, as the slope between them when both have the standard deviation one."""
    return stats.regression((y - y.mean()) / y.std(), ((x - x.mean()) / x.std())[:, None])[1]


# ------------------------------------------------------------------------ tables


def tables(study) -> Dict[str, pd.DataFrame]:
    frame, code, method = panel(study), study.module("pairs"), study.design["method"]
    if not study.sealed:  # the later days alone, as soon as there are any
        shown, early = frame[frame["day"] > arena.DEVELOPMENT_END], frame[frame["day"] <= arena.DEVELOPMENT_END]
    else:
        shown, early = frame, frame
    own = frame[frame["contract"] == MAIN]
    measured = {(symbol, kind): yardstick.measure(study, code.behind, method["hold"], (symbol,), kind, processes=WORKERS)
                for symbol, kind in (("BTCUSD", "inverse"), ("BTCUSDT", "linear"), ("BTCUSDT", "spot"), ("ETHUSDT", "spot"))
                if yardstick.calendar(study, kind)}
    follower = measured["BTCUSD", "inverse"]
    late = follower if study.sealed else follower[follower["day"] > arena.DEVELOPMENT_END]
    contracts = pd.concat([one.copy().assign(contract=f"{symbol} {kind}", after=yardstick.after_fees(one, 0.1, "regular", kind))
                           for (symbol, kind), one in measured.items()], ignore_index=True)
    legs = {"Move after 5 s, bp": f"gross_{method['hold']}", "Price step, bp": "tick_bp", "Events a day": "events",
            "One leg at 0.1 s, mid-prices": "take_0.1", "After regular fees": "after"}
    each = {"Kept per gap, bp": "realised", "Promised, median": "median", "Gaps a day": "gaps", "Seconds open, median": "seconds",
            "Gone in the next book %": "gone", "Correlation 0.1 s": "simple_0.1", "Correlation 1 s": "simple_1.0", "Price step, bp": "tick_b",
            "… of the perpetual": "tick_a", "Dollars at the best price": "room", "Before fees at 0.1 s": "left_0.1", "After regular fees": "regular_0.1"}
    years = {"Kept per gap, bp": "realised", "Promised, median": "median", "Gaps a day": "gaps", "Travelled, %": "travelled", "Seconds open, median": "seconds",
             "Gone in the next book %": "gone", "Correlation 1 s": "simple_1.0", "Half-spreads, bp": "halves", "Before fees at 0.1 s": "left_0.1",
             "Four regular fees": "fees_regular", "Four best fees": "fees_best", "Extra loss when stale": "extra_loss"}
    named = lambda table: table.assign(gone=100.0 * table["one_book"], halves=table["half_a"] + table["half_b"], travelled=table["distance"] / 100.0)  # noqa: E731
    return {
        "paper": paper_table(study, early[early["contract"] == MAIN], shown[shown["contract"] == MAIN]),
        "both_legs": both_legs(shown[shown["contract"] == MAIN]),
        "years": yardstick.calendar_table(named(own), years),
        "pairs": yardstick.contract_table(named(shown), each),
        "correlation": pd.DataFrame([{"Seconds": h, **{name: shown.loc[shown["contract"] == name, f"simple_{h}"].mean() for name in PAIRS}} for h in code.CORRELATED]),
        "exact": exact_table(study),
        "days": pd.DataFrame({"Observed on": own["day"].dt.strftime("%Y-%m-%d"), "Gaps": own["gaps"], "Travelled, %": own["distance"] / 100.0, "Promised, median, bp": own["median"],
                              "Kept, mean, bp": own["realised"], "Seconds open, median": own["seconds"], "Seconds of the average": own["tau"]}),
        "horizon": yardstick.horizon_table(late, method["hold"]),
        "delay": yardstick.delay_table(late, "inverse"),
        "calendar": yardstick.calendar_table(follower.assign(after=yardstick.after_fees(follower, 0.1, "regular", "inverse")),
                                             {"Events a day": "events", "Move after 5 s, bp": f"gross_{method['hold']}", "At 0.1 s, mid-prices": "take_0.1",
                                              "Through the book": "cross_0.1", "After regular fees": "after"}),
        "contracts": yardstick.contract_table(contracts if study.sealed else contracts[contracts["day"] > arena.DEVELOPMENT_END], legs),
    }


def paper_table(study, early: pd.DataFrame, later: pd.DataFrame) -> pd.DataFrame:
    """Table I and the text of the paper next to our pair; index points are turned into basis points at an index of 1,224."""
    rows = [("Profit promised by a gap, median, bp", 0.65, "median", 1.0), ("… mean, bp", 0.74, "expected", 1.0), ("… 99th percentile, bp", 1.80, "largest_1pc", 1.0),
            ("Profit kept, mean, bp", np.nan, "realised", 1.0), ("Gaps a day, mean", 801.0, "gaps", 1.0), ("Gaps that closed in time %", 99.99, "good_arbs", 100.0),
            ("Opened by the liquid contract %", 88.56, "led_by_a", 100.0), ("Correlation over 0.1 s", 0.4633, "simple_0.1", 1.0),
            ("Correlation over 1 s", 0.6893, "simple_1.0", 1.0), ("Correlation over 60 s", 0.9798, "simple_60.0", 1.0)]
    return pd.DataFrame([{"Number": name, "Paper": paper, "Development days": factor * early[column].mean(), "Later days": np.nan if study.sealed else factor * later[column].mean()}
                        for name, paper, column, factor in rows])


def both_legs(frame: pd.DataFrame) -> pd.DataFrame:
    """Both legs by delay, bp per round trip; the break-even fee is the one per order that leaves nothing after four of them."""
    rows = []
    for d in arena.DELAYS:
        left, t = yardstick.tested(frame, f"left_{d}")
        rows.append({"Delay, s": d, "At mid-prices": frame[f"gross_{d}"].mean(), "Half-spreads": frame[f"touch_{d}"].mean(), "Through the book": frame[f"10k_{d}"].mean(),
                     "Before fees": left, "t": t, "Break-even fee": left / 4.0, "After regular fees": frame[f"regular_{d}"].mean(), "After the best fees": frame[f"best_{d}"].mean()})
    return pd.DataFrame(rows)


@lru_cache(maxsize=1)
def exact_gaps(study) -> pd.DataFrame:
    """Gaps between the two Bitcoin perpetuals of Binance in milliseconds, on the development days that have both files."""
    code, method, found = study.module("pairs"), study.design["method"], []
    for stamp in method["exact_days"]:
        if len(study.visible(pd.Series(0, index=[pd.Timestamp(stamp)]))):
            seconds = code.tau(*PAIRS[MAIN], stamp, method["average_correlation"])
            found.append(code.exact(stamp, seconds, method["cut_bp"], method["shortest_ms"]).assign(day=pd.Timestamp(stamp), tau=seconds))
    return pd.concat(found, ignore_index=True) if found else pd.DataFrame()


def exact_table(study) -> pd.DataFrame:
    rows, code = [], study.module("pairs")
    for day, own in exact_gaps(study).groupby("day"):
        related = code.milliseconds(f"{day:%Y-%m-%d}").set_index("ms")["correlation"]
        rows.append({"Binance on": f"{day:%Y-%m-%d}", "Gaps": len(own), "Milliseconds open, median": own["duration"].median(), "Open 100 ms or longer %": 100.0 * (own["duration"] >= 100).mean(),
                     "Promised, median, bp": own["expected"].median(), "Promised, mean, bp": own["expected"].mean(), **{f"Correlation {h} ms": related[h] for h in related.index}})
    return pd.DataFrame(rows)
