"""
Lucchese, Pakkanen and Veraart (2024): how far ahead does an order book forecast the price?

forecasts.py fits simple models on four earlier days and keeps their errors by hour. Here the paper's test, the model confidence set,
finds the longest horizon at which they beat a forecast of no change, for each contract and day. Every number is first one value per
contract and day, then the average over the contracts, then tested over days.
"""

from functools import lru_cache
from typing import Dict

import numpy as np
import pandas as pd

from paperlab import arena, crew, stats, yardstick
from paperlab.study import Effect, mean_effect

HORIZONS = arena.HORIZONS
STEPS = {"below 1 bp": (0.0, 1.0), "1 to 5 bp": (1.0, 5.0), "above 5 bp": (5.0, np.inf)}
NAMES = {"none": "No change", "book_1": "Waiting size at one level", "flow_1": "Order flow at one level", "book_5": "Waiting size at five levels",
         "flow_10": "Order flow at ten levels", "all": "All predictors", "network": "Network on all"}
NEAREST = {"none": 0, "book_1": 11, "flow_1": 22, "book_5": 84, "flow_10": 89, "all": None, "network": None}  # Table 5, 99% level

# Tables 1 and 4: updates and price changes per day in thousands, and the last horizon of the first unbroken run of p-values below 0.01.
# The paper prints two digits; its shading (dark: below 0.01, light: below 0.05) tells an 0.01 below the level from one above it.
STOCKS = {"LILAK": (49.89, 3.77, 20), "QRTEA": (121.32, 2.79, 200), "XRAY": (83.07, 7.11, 30), "CHTR": (80.97, 19.21, 20),
          "PCAR": (131.38, 13.03, 50), "EXC": (298.32, 7.21, 300), "AAL": (398.13, 10.99, 100), "WBA": (328.5, 15.18, 50),
          "ATVI": (423.01, 20.25, 100), "AAPL": (1137.36, 127.86, 30)}
SESSION = 23400.0  # seconds from 9:30 to 16:00


# ------------------------------------------------------------------ one row per contract and day


@lru_cache(maxsize=None)
def panel(study) -> pd.DataFrame:
    """
    For each contract and day: ``ahead`` and ``changes`` (longest horizon in seconds and average price changes), the same for forecasts
    of moves about which they know nothing (``chance``), ``beaten_H`` (1 if no change is rejected at H seconds), ``MODEL_H`` (share of the
    squared moves that the model foresees), ``in_MODEL`` (horizons where it is among the best) and the waiting orders.
    """
    work, method = study.module("forecasts"), study.design["method"]
    days = [f"{day:%Y-%m-%d}" for day in yardstick.calendar(study)]
    pairs = [(symbol, date) for symbol in arena.LINEAR for date in days]
    changes = crew.each(lambda pair: float(work.kept_sums(study.slug, *pair)["changes"].iloc[0]), pairs)

    def one(item) -> dict:
        (symbol, date), rate = item
        out = {"contract": symbol, "day": pd.Timestamp(date), "rate": rate}
        if not work.ready(date):
            return out
        kept = work.kept_judgement(study.slug, symbol, date)
        for kind, names in (("forecast", ("ahead", "changes")), ("chance", ("chance", "chance_changes"))):
            p = p_values(work, kept[kept["kind"] == kind], method["hours"])
            if p is None:
                return out
            ahead = work.longest(p[:, 0], HORIZONS, method["level"])
            out |= dict(zip(names, (ahead, ahead * rate)))
            if kind == "forecast":
                beaten = p[:, 0] < method["level"]
                out |= {f"beaten_{h}": float(b) for h, b in zip(HORIZONS, beaten)} | {"found": beaten.sum()}
                out |= {f"in_{name}": (p[beaten, k] >= method["level"]).sum() for k, name in enumerate(NAMES)}
        own = kept[kept["kind"] == "forecast"]
        weighted = own[list(NAMES)].mul(own["n"], axis=0).groupby(own["horizon"]).sum()
        for name in list(NAMES)[1:]:
            out |= {f"{name}_{h}": value for h, value in (100.0 * (1.0 - weighted[name] / weighted["none"].where(weighted["none"] > 0))).items()}
        waits = kept[kept["kind"] == "wait"].set_index("horizon")
        for column in (c for c in kept if c.startswith(("wait_", "filled_"))):
            out |= {f"{column}_with": waits.loc[1.0, column], f"{column}_against": waits.loc[-1.0, column]}
        return out

    return pd.DataFrame(crew.each(one, list(zip(pairs, changes))))


def p_values(work, kept: pd.DataFrame, least: int):
    """One row per horizon and one column per model, from one window per hour; None on a day with too few hours or without a fit."""
    if kept["hour"].nunique() < least or (kept["all"] == kept["none"]).all():
        return None
    return np.array([work.confidence_set(own[list(NAMES)].to_numpy(), block=2) for _, own in kept.groupby("horizon")])


@lru_cache(maxsize=None)
def yard(study) -> pd.DataFrame:
    """The ten-second forecast of the model with all predictors on the shared yardstick."""
    panel(study)  # makes the fits first, each once
    return yardstick.measure(study, study.module("forecasts").signal(study.slug), study.design["method"]["hold"])


def effects(study):
    frame, traded = panel(study), yard(study)
    short = study.design["method"]["short"]
    frame = frame.assign(against=frame["wait_front_with"] - frame["wait_front_against"], ten=frame[f"flow_10_{short}"] - frame[f"flow_1_{short}"])
    known = yardstick.by_day(frame, f"all_{short}")
    return [
        mean_effect("changes_ahead", yardstick.by_day(frame, "changes"), scale=1.0),
        mean_effect("seconds_ahead", yardstick.by_day(frame, "ahead"), scale=1.0),
        mean_effect("ten_levels", yardstick.by_day(frame, "ten"), scale=1.0),
        mean_effect("waiting_against", yardstick.by_day(frame, "against"), scale=1.0),
        mean_effect("taker", yardstick.by_day(traded, "take_0.1"),
                    net=yardstick.by_day(traded.assign(left=yardstick.after_fees(traded)), "left"), scale=1.0),
        Effect("fade", known.index, lambda mask: yardstick.fade(known.index[mask], known.to_numpy()[mask])),
    ]


# ---------------------------------------------------------------------------------------- the tables


def half_life(frame: pd.DataFrame) -> float:
    """Seconds after which the share that all predictors foresee has fallen to half of its largest value, from averages over all days."""
    curve = pd.Series({h: yardstick.by_day(frame, f"all_{h}").mean() for h in HORIZONS}).dropna()
    if not len(curve) or not curve.max() > 0:
        return np.nan
    after = curve.loc[curve.idxmax():]
    below = np.flatnonzero(after.to_numpy() < curve.max() / 2.0)
    if not len(below):
        return np.nan
    k = below[0]
    (t0, t1), (r0, r1) = np.log(after.index[k - 1:k + 1]), after.to_numpy()[k - 1:k + 1]
    return float(np.exp(t0 + (t1 - t0) * (r0 - curve.max() / 2.0) / (r0 - r1)))


def paper(study) -> pd.DataFrame:
    rows = [{"Stock": name, "Last horizon, updates": last, "Updates per price change": updates / changes, "Seconds per update": SESSION / updates / 1e3,
             "Price changes ahead": last * changes / updates, "Seconds ahead": last * SESSION / updates / 1e3}
            for name, (updates, changes, last) in STOCKS.items()]
    table = pd.DataFrame(rows)
    return pd.concat([table, pd.DataFrame([{"Stock": "Average", **table.drop(columns="Stock").mean()}])], ignore_index=True)


def limits(frame: pd.DataFrame) -> pd.DataFrame:
    """How far the book sees, contract by contract."""
    rows = []
    for name in arena.LINEAR:
        own = frame[frame["contract"] == name]
        rows.append({"Contract": name, "Price step, bp": own["tick_bp"].mean(), "Price changes a second": own["rate"].mean(),
                     "Seconds ahead": own["ahead"].mean(), "Price changes ahead": own["changes"].mean(),
                     "Foreseen of 1 s %": own["all_1.0"].mean(), "of 10 s %": own["all_10.0"].mean(), "Half-life, s": half_life(own)})
    table = pd.DataFrame(rows)
    average = {"Contract": "Average", **table.drop(columns="Contract").mean()}
    stocks = paper(None).iloc[-1]
    return pd.concat([table, pd.DataFrame([average, {"Contract": "Paper, 10 stocks", "Seconds ahead": stocks["Seconds ahead"],
                                                    "Price changes ahead": stocks["Price changes ahead"]}])], ignore_index=True)


def curve(frame: pd.DataFrame) -> pd.DataFrame:
    """Share of the squared moves that each model foresees, and how often no change is rejected, by horizon."""
    return pd.DataFrame([{"Seconds": h, "No change rejected on % of days": 100.0 * yardstick.by_day(frame, f"beaten_{h}").mean(),
                          **{f"{NAMES[name]} %": yardstick.by_day(frame, f"{name}_{h}").mean() for name in list(NAMES)[1:]}} for h in HORIZONS])


def models(frame: pd.DataFrame) -> pd.DataFrame:
    """Table 5 of the paper: how often a model is among the best where no change is rejected."""
    known = frame.dropna(subset=["found"])
    return pd.DataFrame([{"Model": label, "Nearest model of the paper %": NEAREST[name], "Ours %": 100.0 * known[f"in_{name}"].sum() / max(known["found"].sum(), 1)}
                         for name, label in NAMES.items()])


def whole_window(study, frame: pd.DataFrame) -> pd.DataFrame:
    """Table 4 of the paper with days as windows: p-value of no change by contract, and the longest horizon. More days see further."""
    work, rows = study.module("forecasts"), []
    for name, own in frame.dropna(subset=["found"]).groupby("contract", sort=False):
        kept = pd.concat([work.kept_judgement(study.slug, name, f"{day:%Y-%m-%d}").query("kind == 'forecast'").assign(day=day) for day in own["day"]])
        daily = kept[list(NAMES)].mul(kept["n"], axis=0).groupby([kept["horizon"], kept["day"]]).sum().div(kept["n"].groupby([kept["horizon"], kept["day"]]).sum(), axis=0)
        p = [work.confidence_set(daily.loc[h].to_numpy(), block=2)[0] for h in HORIZONS]
        ahead = work.longest(p, HORIZONS, study.design["method"]["level"])
        rows.append({"Contract": name, "Days together": own["day"].nunique(), **{f"{h:g} s": value for h, value in zip(HORIZONS, p)}, "Longest, s": ahead,
                     "Longest, price changes": ahead * own["rate"].mean(), "Day by day, s": own["ahead"].mean()})
    return pd.DataFrame(rows)


def waiting(frame: pd.DataFrame) -> pd.DataFrame:
    """Waiting orders under the four rules for a fill, ten seconds later, in basis points before fees."""
    rows = []
    for rule in arena.FILLS:
        test = stats.mean_test(yardstick.by_day(frame.assign(gap=frame[f"wait_{rule}_with"] - frame[f"wait_{rule}_against"]), "gap"))
        rows.append({"Rule for the fill": rule, "Forecast for it, bp": yardstick.by_day(frame, f"wait_{rule}_with").mean(),
                     "Forecast against it, bp": yardstick.by_day(frame, f"wait_{rule}_against").mean(), "Difference": test.estimate, "t": test.t,
                     "Filled, for %": 100.0 * yardstick.by_day(frame, f"filled_{rule}_with").mean(),
                     "Filled, against %": 100.0 * yardstick.by_day(frame, f"filled_{rule}_against").mean()})
    return pd.DataFrame(rows)


def steps(frame: pd.DataFrame) -> pd.DataFrame:
    """The same numbers by the price step of the contract on that day."""
    rows = []
    for name, (low, high) in STEPS.items():
        own = frame[(frame["tick_bp"] >= low) & (frame["tick_bp"] < high)].dropna(subset=["ahead"])
        rows.append({"Price step": name, "Contracts and days": len(own), "Seconds ahead": own["ahead"].mean(), "Price changes ahead": own["changes"].mean(),
                     "Foreseen of 1 s %": own["all_1.0"].mean(), "of 10 s %": own["all_10.0"].mean(), "Move after a forecast, bp": own["gross_10.0"].mean(),
                     "Book, bp": own["cross_0.1"].mean(), "After regular fees, bp": own["left"].mean()})
    return pd.DataFrame(rows)


def newest(study, frame: pd.DataFrame) -> pd.DataFrame:
    """The later days once they are open, the development days before."""
    return frame if study.sealed else frame[frame["day"] > study.development[1]]


def tables(study) -> Dict[str, pd.DataFrame]:
    hold = study.design["method"]["hold"]
    frame = panel(study).merge(yard(study), on=["contract", "day"])
    frame["left"] = yardstick.after_fees(frame)
    late = newest(study, frame)
    calendar = yardstick.calendar_table(frame, {"Price changes ahead": "changes", "Seconds ahead": "ahead", "… by chance": "chance",
                                                "Foreseen of 1 s %": "all_1.0", "of 10 s %": "all_10.0",
                                                "Move after a forecast, bp": f"gross_{hold}", "After regular fees, bp": "left"})
    half = frame["day"].dt.year.astype(str) + np.where(frame["day"].dt.month < 7, ", first half", ", second half")
    calendar["Half-life, s"] = calendar["Half-year"].map({name: half_life(own) for name, own in frame.groupby(half)})
    whole = curve(late)
    return {
        "limits": limits(late), "curve": whole[whole["Seconds"] <= 300], "curve_long": whole[whole["Seconds"] > 300], "models": models(late),
        "whole_window": whole_window(study, late), "paper": paper(study), "waiting": waiting(late), "steps": steps(late),
        "horizon": yardstick.horizon_table(late, hold), "delay": yardstick.delay_table(late), "calendar": calendar,
        "contracts": yardstick.contract_table(late, {"Price changes ahead": "changes", "Seconds ahead": "ahead", "… by chance": "chance",
                                                     "Price step, bp": "tick_bp", "Move after a forecast, bp": f"gross_{hold}",
                                                     "Book, bp": "cross_0.1", "After regular fees, bp": "left"}),
    }
