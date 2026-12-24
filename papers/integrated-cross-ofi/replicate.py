"""
Cont, Cucuringu and Zhang (2023): does the order flow of other assets explain or forecast the return of a minute?

The paper compares its cross-impact model, estimated by LASSO, with a model without other assets, estimated by least squares. Here
the two are also compared with the same estimator, with flow from another time of the day, and with pure noise. flows.py holds
the regressions. Every number is first one value per contract and day, then the average over the contracts, then tested over days.
"""

from functools import lru_cache

import numpy as np
import pandas as pd

from paperlab import crew, fees, stats, yardstick
from paperlab.study import Effect, mean_effect

HOLD = 60.0  # seconds: the horizon of the paper
TICKS = {"below 1 bp": (0.0, 1.0), "1 to 5 bp": (1.0, 5.0), "above 5 bp": (5.0, np.inf)}
ERRORS = ("best", "best_all", "int", "int_all")
ENOUGH = 0.5  # share of a day that a contract must have; an R² from a few minutes can be anything


# ------------------------------------------------------------------ one row per contract and day


@lru_cache(maxsize=None)
def panel(study) -> pd.DataFrame:
    """Out-of-sample R² of every model and the profit of the paper's portfolio, for each contract and day that the study may see."""
    flows, days = study.module("flows"), [f"{day:%Y-%m-%d}" for day in yardstick.calendar(study)]
    crew.each(lambda date: len(flows.kept_bars(study.slug, date)), days, 3)

    def one(date: str) -> pd.DataFrame:
        forecast = flows.kept_forecasts(study.slug, date)
        out = forecast.groupby("contract", sort=False).apply(lambda own: next_minute(own, flows.MODELS), include_groups=False)
        out = out.where(out["minutes"] >= ENOUGH * flows.MINUTES)
        halves = flows.kept_same_minute(study.slug, date).dropna().groupby("contract", sort=False)[["total", *ERRORS]]
        minute = halves.sum()[halves.size() * flows.WINDOW >= ENOUGH * flows.MINUTES]
        out = out.join(1.0 - minute[list(ERRORS)].div(minute["total"], axis=0))
        for model in ("ols_own", "lasso_own", "lasso_all"):
            for name, value in portfolio(forecast, model, fees.fee("bybit", "linear", "regular", date).taker).items():
                out[f"{name}_{model}"] = value  # one portfolio of all contracts: the same number in every row
        return out.rename_axis("contract").reset_index().assign(day=pd.Timestamp(date))

    return pd.concat(crew.each(one, days, 3), ignore_index=True)


def next_minute(own: pd.DataFrame, models) -> pd.Series:
    """
    R² of the forecasts of a day against a forecast of zero, on the minutes that all models have. ``kept``: share of the minutes in
    which the cross-impact model uses any flow at all, ``kept_others``: that of other contracts. ``square``: average square of the return.

    The two long models need four earlier days; before that they are missing and do not take minutes from the others.
    """
    own = own.dropna(axis=1, how="all").dropna()
    whole = np.square(own["next"]).sum()
    r2 = {m: 1.0 - np.square(own["next"] - own[m]).sum() / whole if m in own and whole > 0 else np.nan for m in models}
    return pd.Series({**r2, "minutes": len(own), "square": whole / max(len(own), 1), "kept": (own["picked_own"] + own["picked_others"] > 0).mean(), "kept_others": (own["picked_others"] > 0).mean()})


def portfolio(forecast: pd.DataFrame, model: str, fee: float) -> dict:
    """
    Equation (18): in every minute hold the contracts whose forecast exceeds the spread, by forecast over its deviation.

    The sum of a day in percent of the capital: at mid-prices as in the paper, after half of the spread, and after the taker fee too.
    """
    table = forecast.pivot(index="minute", columns="contract")
    f, sd, spread, later = (table[name].to_numpy() for name in (model, f"sd_{model}", "spread", "next"))
    with np.errstate(invalid="ignore", divide="ignore"):
        wish = np.where((np.abs(f) > spread) & (sd > 0) & np.isfinite(later), f / sd, 0.0)
        total = np.abs(wish).sum(axis=1, keepdims=True)
        held = np.where(total > 0, wish / total, 0.0)
    change = np.abs(np.diff(held, axis=0, prepend=0.0))
    gross, crossing = (held * np.nan_to_num(later)).sum(), (change * np.nan_to_num(spread) / 2.0).sum()
    return {"gross": gross / 100.0, "crossed": (gross - crossing) / 100.0, "net": (gross - crossing - fee * change.sum()) / 100.0,
            "turnover": change.sum(), "invested": 100.0 * (total > 0).mean()}


def daily(study, column: str) -> pd.Series:
    return yardstick.by_day(panel(study), column)


# --------------------------------------------------------------------------- the forecast as a signal


@lru_cache(maxsize=None)
def yard(study) -> pd.DataFrame:
    """The cross-impact forecast of the paper on the shared yardstick."""
    panel(study)  # makes the forecasts first, each once
    frame = yardstick.measure(study, study.module("flows").signal(study.slug), HOLD)
    frame["quotes_lose"] = frame[f"gross_{HOLD}"] - frame["touch_0.1"] / 2.0  # the owner of the quote earned half of the spread
    return frame


def effects(study):
    frame = yard(study)
    strength = daily(study, "int")
    return [
        mean_effect("others_same_method", daily(study, "lasso_all") - daily(study, "lasso_own")),
        mean_effect("as_published", daily(study, "lasso_all") - daily(study, "ols_own")),
        mean_effect("ten_levels", daily(study, "int") - daily(study, "best")),
        mean_effect("slow_quotes", yardstick.by_day(frame, "quotes_lose"), scale=1.0),
        mean_effect("taker", yardstick.by_day(frame, "take_0.1"),
                    net=yardstick.by_day(frame.assign(left=yardstick.after_fees(frame)), "left"), scale=1.0),
        Effect("fade", strength.index, lambda mask: yardstick.fade(strength.index[mask], strength.to_numpy()[mask])),
    ]


# ---------------------------------------------------------------------------------------- the tables


# label, column, number of the paper, column of the table of pure noise
ROWS = [
    ("Same minute: own flow, best price", "best", 64.64, None),
    ("… best price, all contracts", "best_all", 66.03, None),
    ("… own flow, ten levels", "int", 83.83, None),
    ("… ten levels, all contracts", "int_all", 83.62, None),
    ("Next minute: own flow, least squares", "ols_own", -37.0, "ols_own"),
    ("… all contracts, LASSO", "lasso_all", -10.0, "lasso_all"),
    ("… own flow, LASSO", "lasso_own", None, "lasso_own"),
    ("… own flow, the others' from 12 hours away, LASSO", "placebo", None, "lasso_all"),
]
DETAILS = [
    ("Next minute, ten levels: own flow, least squares", "ols_own_int", -36.0, "ols_own"),
    ("… all contracts, LASSO", "lasso_all_int", -10.0, "lasso_all"),
    ("… own flow, LASSO", "lasso_own_int", None, "lasso_own"),
    ("Next minute, best price: own flow, LASSO on four earlier days", "long_own", None, None),
    ("… all contracts, LASSO on four earlier days", "long_all", None, None),
    ("… average return of 30 minutes, no flow", "mean", None, None),
]
DIFFERENCES = [
    ("Others added, as published", "lasso_all", "ols_own"),
    ("Others added, both by LASSO", "lasso_all", "lasso_own"),
    ("… with ten levels", "lasso_all_int", "lasso_own_int"),
    ("… against the others' flow from 12 hours away", "lasso_all", "placebo"),
    ("… both by LASSO on four earlier days", "long_all", "long_own"),
    ("LASSO instead of least squares, own flow", "lasso_own", "ols_own"),
    ("Same minute: ten levels against the best price", "int", "best"),
    ("… others added to the best price", "best_all", "best"),
    ("… others added to ten levels", "int_all", "int"),
]


def periods(study) -> dict:
    """The development days, and the later ones once they are open."""
    frame = panel(study)
    old = frame["day"] <= study.development[1]
    return {"Development": frame[old]} if study.sealed else {"Development": frame[old], "Later": frame[~old]}


def comparison(study, rows) -> pd.DataFrame:
    """R² in percent: the paper, our days, and the same regressions on random numbers for 8 assets, as many as ours, and 100, as in the paper."""
    kept = study.module("flows").kept_noise
    table = pd.DataFrame([{"R² out of sample %": label, "Paper": paper} for label, _, paper, _ in rows])
    for name, frame in periods(study).items():
        table[name] = [100.0 * yardstick.by_day(frame, column).mean() for _, column, _, _ in rows]
    for assets, minutes in ((8, 1440), (100, 160)):
        chance = kept(study.slug, assets, minutes).set_index("reading").loc["spans"]
        table[f"Noise, {assets} assets"] = [None if column is None else 100.0 * chance[column] for *_, column in rows]
    return table


def differences(study) -> pd.DataFrame:
    rows = []
    for label, more, less in DIFFERENCES:
        row = {"Points of R²": label}
        for name, frame in periods(study).items():
            gain = 100.0 * yardstick.by_day(frame.assign(gain=frame[more] - frame[less]), "gain")
            test = stats.mean_test(gain)
            row |= {name: test.estimate, f"{name} t": test.t, f"{name} days above zero %": 100.0 * (gain > 0).mean()}
        rows.append(row)
    return pd.DataFrame(rows)


def noise(study) -> pd.DataFrame:
    """Out-of-sample R² when there is nothing to forecast, for our eight contracts and for the hundred stocks of the paper."""
    flows = study.module("flows")
    table = pd.concat([flows.kept_noise(study.slug, 8, 1440), flows.kept_noise(study.slug, 100, 160)], ignore_index=True)
    names = {"spans": "added up over the last 1 to 30 minutes", "single": "of the single minute 1 to 30 minutes ago"}
    return pd.DataFrame({"Flow": table["reading"].map(names), "Assets": table["assets"],
                         "Own flow, least squares %": 100.0 * table["ols_own"], "Own flow, LASSO %": 100.0 * table["lasso_own"],
                         "All assets, LASSO %": 100.0 * table["lasso_all"]})


def strategy(study) -> pd.DataFrame:
    """The portfolio of equation (18) in percent of the capital a day; the paper's yearly number is spread over its 252 days."""
    rows = []
    for name, frame in periods(study).items():
        for label, model, paper in (("Own flow, least squares", "ols_own", 0.21), ("All contracts, LASSO", "lasso_all", 0.43),
                                    ("Own flow, LASSO", "lasso_own", None)):
            day = frame.groupby("day")[[f"{what}_{model}" for what in ("gross", "crossed", "net", "turnover", "invested")]].first()
            test = stats.mean_test(day[f"gross_{model}"])
            rows.append({"Days": name, "Model": label, "Paper, % a day": None if paper is None else 100.0 * paper / 252.0,
                         "At mid-prices, % a day": test.estimate, "t": test.t, "After half-spreads": day[f"crossed_{model}"].mean(),
                         "After regular fees": day[f"net_{model}"].mean(), "Turnover a day": day[f"turnover_{model}"].mean(),
                         "Minutes invested %": day[f"invested_{model}"].mean()})
    return pd.DataFrame(rows)


def needed(study) -> pd.DataFrame:
    """
    Both sides of the last theorem, as square roots in basis points: orders at the market can pay only if what is known of the move
    of a minute exceeds the cost of a minute with a position times the root of the share of such minutes.

    Known is what the two forecasts fitted on four earlier days know; another forecast may know more.
    """
    yards, rows = yard(study), []
    yards = yards.assign(paid=(yards["take_0.1"] - yardstick.after_fees(yards)) * yards["trips_0.1"] / yards["events"].where(yards["events"] > 0),
                         share=yards["events"] * HOLD / 86400.0)
    for name, frame in periods(study).items():
        both = frame.merge(yards, on=["contract", "day"]).dropna(subset=["paid", "long_own", "long_all"])
        both = both.assign(own=both["long_own"] * both["square"], everyone=both["long_all"] * both["square"], need=both["paid"] ** 2 * both["share"])
        square = {column: yardstick.by_day(both, column).mean() for column in ("square", "own", "everyone", "need")}
        size, own, everyone, need = (np.sqrt(max(value, 0.0)) for value in square.values())
        rows.append({"Days": name, "Move of a minute, bp": size, "Known from own flow, bp": own, "Known from all contracts, bp": everyone,
                     "Cost of a minute with a position, bp": yardstick.by_day(both, "paid").mean(),
                     "Minutes with a position %": 100.0 * yardstick.by_day(both, "share").mean(), "Must be known, bp": need})
    return pd.DataFrame(rows)


def ticks(study) -> pd.DataFrame:
    """The same numbers by the price step of the contract on that day; paper: Table 6."""
    frame = newest(study, panel(study).merge(yard(study), on=["contract", "day"]))
    rows = []
    for name, (low, high) in TICKS.items():
        own = frame[(frame["tick_bp"] >= low) & (frame["tick_bp"] < high)]
        rows.append({"Price step": name, "Contracts and days": len(own), **{title: factor * own[column].mean() for title, column, factor in (
            ("Same minute, best price %", "best", 100.0), ("Same minute, ten levels %", "int", 100.0),
            ("Next minute, own flow, LASSO %", "lasso_own", 100.0), ("Next minute, all contracts, LASSO %", "lasso_all", 100.0),
            ("Move after a forecast, bp", f"gross_{HOLD}", 1.0), ("Book, bp", "cross_0.1", 1.0))}})
    return pd.DataFrame(rows)


def newest(study, frame: pd.DataFrame) -> pd.DataFrame:
    """The later days once they are open, the development days before."""
    return frame if study.sealed else frame[frame["day"] > study.development[1]]


def tables(study):
    frame = yard(study).merge(panel(study)[["contract", "day", "lasso_own", "lasso_all", "best", "int", "int_all", "kept", "kept_others"]], on=["contract", "day"])
    frame = frame.assign(others=100.0 * (frame["lasso_all"] - frame["lasso_own"]), ten=100.0 * frame["int"], ten_all=100.0 * frame["int_all"], best=100.0 * frame["best"],
                         left=yardstick.after_fees(frame),
                         kept=100.0 * frame["kept"], kept_others=100.0 * frame["kept_others"])
    late = newest(study, frame)
    return {
        "comparison": comparison(study, ROWS), "details": comparison(study, DETAILS), "differences": differences(study),
        "noise": noise(study), "strategy": strategy(study), "needed": needed(study), "ticks": ticks(study),
        "horizon": yardstick.horizon_table(late, HOLD), "delay": yardstick.delay_table(late),
        "calendar": yardstick.calendar_table(frame, {"Others added, points of R²": "others", "Same minute, ten levels %": "ten",
                                                     "Same minute, best price %": "best", "Move after a forecast, bp": f"gross_{HOLD}",
                                                     "After regular fees, bp": "left"}),
        "contracts": yardstick.contract_table(late, {"Others added, points of R²": "others", "Price step, bp": "tick_bp",
                                                     "Same minute, best price %": "best", "Same minute, ten levels %": "ten",
                                                     "Same minute, ten levels of all contracts %": "ten_all",
                                                     "Forecasts that use any flow %": "kept", "… flow of others %": "kept_others",
                                                     "Move after a forecast, bp": f"gross_{HOLD}", "After regular fees, bp": "left"}),
    }
