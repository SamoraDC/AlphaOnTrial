"""
Corsi (2009): forecast volatility from its averages over the last day, week and month (the HAR model).

Volatility is in percent per year: the root of the sum of squared five-minute returns of a day. As in the
paper, every model is fitted again each day to the last 1,000 days, the long-memory model to the last 250,
and judged on what came after.
"""

import math
from functools import lru_cache
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import stats
from paperlab.sources import cached, fetch
from paperlab.stats import Test
from paperlab.study import Effect

RISK_LAB = "https://dachxiu.chicagobooth.edu/data.php?ticker={ticker}"
STOCKS, EMINI, BONDS, FRANC = "84398", "ES&ft=1", "US&ft=1", "SF&ft=1"  # the fund SPY and three futures
FIVE_MINUTES, ALL_TRADES = 5, 2  # columns of a Risk Lab file

WEEK, MONTH = 5, 22  # days: equation (4) and p. 188
WINDOW = 1000  # days a model is fitted to: p. 190
ARFIMA_ORDER, ARFIMA_WINDOW, ARFIMA_CUTOFF = 5, 250, 1000  # p. 190
# First and last day of a forecast, counted from the day it is made. Equation (12) of the paper: a forecast
# over h days is made h days before the first of h + 1 days.
TOMORROW, ONE_WEEK, TWO_WEEKS, NEXT_TEN_DAYS = (1, 1), (5, 10), (10, 20), (1, 10)


# ------------------------------------------------------------------------ data


def parse_risk_lab(text: str, column: int = FIVE_MINUTES) -> pd.Series:
    """One estimate per day. As in the chart of the source, zeros are missing and 300% is the largest value."""
    rows = [line.split(" ") for line in text.split("\n")[6:]]
    rows = [row for row in rows if len(row) >= 12]
    series = pd.Series([float(row[column]) for row in rows], index=pd.to_datetime([row[1] for row in rows]), dtype=float)
    if not (series.index.is_monotonic_increasing and series.index.is_unique):
        raise ValueError("a day is repeated or out of order")
    return series[series >= 1e-6].clip(upper=3.0) * 100.0


@lru_cache(maxsize=None)
def risk_lab(study, ticker: str, column: int = FIVE_MINUTES) -> pd.Series:
    """Daily volatility from the Risk Lab of Dacheng Xiu, University of Chicago."""
    text = fetch(RISK_LAB.format(ticker=ticker)).read_text(encoding="utf-8", errors="replace")
    return study.visible(parse_risk_lab(text, column))[: study.design["data"]["last_day"]]


def pit_futures(study) -> pd.Series:
    """S&P 500 futures, April 1997 to August 2013: the data of Bollerslev, Patton and Quaedvlieg (2016)."""
    variance = study.visible(cached("har-volatility-pit-futures", study.module("pit_futures").make))["variance"]
    return np.sqrt(252.0 * variance)


# ---------------------------------------------------------------------- models


def lags(series: np.ndarray, count: int) -> np.ndarray:
    """Row t holds the values of days t, t-1, ..., t-count+1; missing where there is no past."""
    out = np.full((len(series), count), np.nan)
    for k in range(min(count, len(series))):
        out[k:, k] = series[: len(series) - k]
    return out


def averages(series: np.ndarray) -> np.ndarray:
    """The three regressors of the HAR model: the last day, the average of 5 days, the average of 22 days."""
    past = lags(series, MONTH)
    return np.column_stack([past[:, 0], past[:, :WEEK].mean(axis=1), past.mean(axis=1)])


def moving_regression(x: np.ndarray, y: np.ndarray, window: int) -> np.ndarray:
    """Row t: constant and slopes of y on x of the day before, from the last ``window`` pairs known on day t."""
    n, rows = len(y), np.column_stack([np.ones(len(y)), x])
    out = np.full(rows.shape, np.nan)
    days = np.arange(int(np.isnan(rows).any(axis=1).sum()) + window, n)
    if len(days):
        k, before = rows.shape[1], np.nan_to_num(rows[:-1])
        square = np.concatenate([np.zeros((1, k, k)), np.cumsum(before[:, :, None] * before[:, None, :], axis=0)])
        cross = np.concatenate([np.zeros((1, k)), np.cumsum(before * y[1:, None], axis=0)])
        square, cross = square[days] - square[days - window], cross[days] - cross[days - window]
        out[days] = np.linalg.solve(square, cross[..., None])[..., 0]
    return out


def iterate(constant: np.ndarray, weights: np.ndarray, series: np.ndarray, days: int) -> np.ndarray:
    """Row t: forecasts for 1, 2, ..., ``days`` days later; each takes the earlier ones as if they had happened."""
    past, out = lags(series, weights.shape[1]), np.empty((len(series), days))
    for j in range(days):
        out[:, j] = constant + (weights * past).sum(axis=1)
        past = np.column_stack([out[:, j], past[:, :-1]])
    return out


def steps(fit: np.ndarray) -> np.ndarray:
    """The HAR model as an autoregression on 22 days: its weights form three steps."""
    weights = np.repeat(fit[:, 3:] / MONTH, MONTH, axis=1)
    weights[:, :WEEK] += fit[:, 2:3] / WEEK
    weights[:, 0] += fit[:, 1]
    return weights


def har(series: np.ndarray, days: int) -> np.ndarray:
    fit = moving_regression(averages(series), series, WINDOW)
    return iterate(fit[:, 0], steps(fit), series, days)


def autoregression(series: np.ndarray, order: int, days: int, window: int = WINDOW) -> np.ndarray:
    fit = moving_regression(lags(series, order), series, window)
    return iterate(fit[:, 0], fit[:, 1:], series, days)


def memory(series: np.ndarray) -> float:
    """The fractional difference d by the regression of Geweke and Porter-Hudak on the sqrt(n) lowest frequencies."""
    n, count = len(series), int(math.sqrt(len(series)))
    frequency = 2.0 * np.pi * np.arange(1, count + 1) / n
    power = np.abs(np.fft.fft(series - series.mean())[1 : count + 1]) ** 2
    return float(np.polyfit(-2.0 * np.log(2.0 * np.sin(frequency / 2.0)), np.log(power), 1)[0])


def arfima(series: np.ndarray, d: float, days: int) -> np.ndarray:
    """The long-memory rival: take the fractional difference, fit an autoregression to it, and undo the difference."""
    weights = np.cumprod(np.r_[1.0, (np.arange(ARFIMA_CUTOFF) - d) / np.arange(1, ARFIMA_CUTOFF + 1)])
    n, out = len(series), np.empty((len(series), days))
    difference = autoregression(np.convolve(series, weights)[:n], ARFIMA_ORDER, days, ARFIMA_WINDOW)
    for j in range(days):
        observed = np.convolve(series, weights[j + 1 :])[:n]
        out[:, j] = difference[:, j] - observed - sum(weights[k] * out[:, j - k] for k in range(1, j + 1))
    return out


def forecasts(series: pd.Series, d: Optional[float] = None) -> Dict[str, np.ndarray]:
    """
    What every model says on day t about the next 20 days.

    A forecast outside the range of the last 1,000 days is moved to its edge: a short autoregression can explode.
    """
    values, days = series.to_numpy(), TWO_WEEKS[1]
    out = {"AR(1)": autoregression(values, 1, days), "AR(3)": autoregression(values, 3, days), "HAR": har(values, days)}
    if d is not None:
        out["ARFIMA"] = arfima(values, d, days)
    low, high = (getattr(series.rolling(WINDOW), side)().to_numpy()[:, None] for side in ("min", "max"))
    return {name: np.clip(forecast, low, high) for name, forecast in out.items()}


# ------------------------------------------------------------------- judgement


class Race(NamedTuple):
    """What the models said about the same days and what happened."""

    dates: pd.DatetimeIndex  # the last of the days that were forecast
    outcome: np.ndarray
    said: Dict[str, np.ndarray]


def race(series: pd.Series, models: Dict[str, np.ndarray], span: Tuple[int, int]) -> Race:
    """Average volatility from day ``span[0]`` to day ``span[1]`` after the forecast."""
    first, last = span
    total, made = np.r_[0.0, np.cumsum(series.to_numpy())], np.arange(max(len(series) - last, 0))
    outcome = (total[made + last + 1] - total[made + first]) / (last - first + 1)
    said = {name: forecast[made, first - 1 : last].mean(axis=1) for name, forecast in models.items()}
    known = ~np.isnan(np.column_stack(list(said.values()))).any(axis=1)
    return Race(series.index[last:][known], outcome[known], {name: f[known] for name, f in said.items()})


def share(dates: pd.DatetimeIndex, part: np.ndarray, whole: np.ndarray) -> Test:
    """
    Sum of ``part`` in percent of the sum of ``whole``, both added up by quarter before the test.

    Every forecast rests on the last 1,000 days and a calm or wild market lasts for months, so days are far from
    separate evidence: in made-up histories where nothing changes, daily errors call the later years "smaller" in
    12 to 15 percent of the cases instead of 5. Quarters give 3 percent.
    """
    sums = pd.DataFrame({"part": part, "whole": whole}).groupby(dates.to_period("Q")).sum()
    return stats.ratio_test(sums["part"], sums["whole"]).scaled(100.0)


def explained(own: Race, model: str, mask: np.ndarray) -> Test:
    """R2 of a regression of what happened on what was forecast: 100% minus the share it leaves open."""
    y, x = own.outcome[mask], own.said[model][mask]
    slope, constant = np.polyfit(x, y, 1)
    return share(own.dates[mask], (y - constant - slope * x) ** 2, (y - y.mean()) ** 2).scaled(-1.0).shifted(100.0)


def relative_error(own: Race, model: str, base: str, mask: np.ndarray) -> Test:
    """Average absolute error of one model in percent of the other's."""
    return share(own.dates[mask], *(np.abs(own.outcome - own.said[name])[mask] for name in (model, base)))


def saved(own: Race, model: str, base: str, mask: np.ndarray) -> Test:
    """How much smaller the average error of ``model`` is, in percent of the error of ``base``."""
    return relative_error(own, model, base, mask).scaled(-1.0).shifted(100.0)


# --------------------------------------------------------------------- effects


@lru_cache(maxsize=None)
def stocks(study) -> Tuple[pd.Series, Dict[str, np.ndarray]]:
    """The S&P 500 and every forecast. As in the paper, d comes from all its years; later years do not change it."""
    series = risk_lab(study, STOCKS)
    return series, forecasts(series, memory(series[: study.sample[1]].to_numpy()))


def weight(name: str, series: pd.Series, position: int) -> Effect:
    """One coefficient of the HAR regression fitted to the days of a window, as in Table 2."""
    x, y = averages(series.to_numpy())[MONTH - 1 : -1], series.to_numpy()[MONTH:]
    return Effect(name, series.index[MONTH:], lambda mask: stats.regression(y[mask], x[mask])[position])


def effects(study) -> List[Effect]:
    series, models = stocks(study)
    tomorrow, later = race(series, models, TOMORROW), race(series, models, TWO_WEEKS)
    bonds, franc = (race(s, forecasts(s), TWO_WEEKS) for s in (risk_lab(study, BONDS), risk_lab(study, FRANC)))

    def effect(name: str, own: Race, measure: Callable[..., Test], *which: str) -> Effect:
        return Effect(name, own.dates, lambda mask: measure(own, *which, mask))

    return [
        effect("explained_tomorrow", tomorrow, explained, "HAR"),
        effect("saved_in_stocks", later, saved, "HAR", "AR(1)"),
        effect("saved_in_bonds", bonds, saved, "HAR", "AR(1)"),
        effect("saved_in_the_franc", franc, saved, "HAR", "AR(1)"),
        weight("weight_of_the_week", series, 2),
        weight("weight_of_the_month", series, 3),
    ]


# ---------------------------------------------------------------- extra tables

HORIZONS = {"Tomorrow": TOMORROW, "Days 5 to 10": ONE_WEEK, "Days 10 to 20": TWO_WEEKS, "Days 1 to 10": NEXT_TEN_DAYS}
MODELS = ("AR(1)", "AR(3)", "ARFIMA", "HAR")
PUBLISHED = {  # Table 5, S&P500: average absolute error and R2; the paper has no forecast for days 1 to 10
    "Tomorrow": {"AR(1)": (2.669, 64.0), "AR(3)": (2.518, 68.0), "ARFIMA": (2.762, 65.1), "HAR": (2.475, 69.6)},
    "Days 5 to 10": {"AR(1)": (3.550, 32.3), "AR(3)": (2.583, 61.3), "ARFIMA": (2.403, 67.8), "HAR": (2.237, 69.8)},
    "Days 10 to 20": {"AR(1)": (4.012, 16.6), "AR(3)": (3.184, 40.8), "ARFIMA": (2.478, 63.3), "HAR": (2.437, 62.7)},
}


def windows(study, dates: pd.DatetimeIndex) -> Dict[str, np.ndarray]:
    """The days of the paper's sample and, once the study is open, the later ones."""
    inside = np.asarray(dates <= study.sample[1])
    return {"Ours, in sample": inside} if study.sealed else {"Ours, in sample": inside, "After the sample": ~inside}


def span_text(dates: pd.DatetimeIndex) -> str:
    return f"{dates[0]:%Y-%m} to {dates[-1]:%Y-%m}"


def scores(own: Race, mask: np.ndarray) -> Dict[str, Tuple[float, float]]:
    """Average absolute error, in points of volatility, and R2 of every model."""
    return {name: (np.abs(own.outcome - said)[mask].mean(), explained(own, name, mask).estimate)
            for name, said in own.said.items()}


def accuracy_table(study) -> pd.DataFrame:
    """Table 5 of the paper next to ours: average error in points of volatility and R2 of every model."""
    series, models = stocks(study)
    rows = []
    for label, span in HORIZONS.items():
        own = race(series, models, span)
        found = {"Paper": PUBLISHED[label]} if label in PUBLISHED else {}
        found |= {name: scores(own, mask) for name, mask in windows(study, own.dates).items()}
        for source, values in found.items():
            rows.append({"Forecast": label, "Numbers": source, **{f"{m} error": values[m][0] for m in MODELS},
                         **{f"{m} R2 %": values[m][1] for m in MODELS}})
    return pd.DataFrame(rows)


def horizon_table(accuracy: pd.DataFrame) -> pd.DataFrame:
    """The same in one row per forecast: what HAR explains, saves against AR(1) and the error of ARFIMA in percent of its own."""
    parts = {
        "Explained %": accuracy["HAR R2 %"],
        "Saved %": 100.0 * (1.0 - accuracy["HAR error"] / accuracy["AR(1) error"]),
        "ARFIMA (HAR = 100)": 100.0 * accuracy["ARFIMA error"] / accuracy["HAR error"],
    }
    out = pd.DataFrame({"Forecast": list(HORIZONS)})
    for name, values in parts.items():
        for source, short in (("Paper", "paper"), ("Ours, in sample", "ours"), ("After the sample", "later")):
            chosen = accuracy["Numbers"] == source
            if chosen.any():
                out[f"{name}, {short}"] = out["Forecast"].map(dict(zip(accuracy["Forecast"][chosen], values[chosen])))
    return out


def series_table(study) -> pd.DataFrame:
    """The same numbers from other measures of the volatility of the S&P 500."""
    measures = {
        "Fund, five-minute returns": risk_lab(study, STOCKS),
        "Fund, every trade": risk_lab(study, STOCKS, ALL_TRADES),
        "E-mini futures, five-minute returns": risk_lab(study, EMINI),
        "Pit futures, five-minute returns": pit_futures(study),
    }
    rows = []
    for name, series in measures.items():
        models = forecasts(series, memory(series[: study.sample[1]].to_numpy()))
        day, later = race(series, models, TOMORROW), race(series, models, TWO_WEEKS)
        slopes = [weight("", series, k) for k in (1, 2, 3)]
        for source in windows(study, day.dates):
            now, then, fit = (windows(study, dates)[source] for dates in (day.dates, later.dates, slopes[0].dates))
            rows.append({
                "Volatility from": name, "Numbers": source, "Days": span_text(day.dates[now]),
                "Explained tomorrow %": explained(day, "HAR", now).estimate,
                "Saved %": saved(later, "HAR", "AR(1)", then).estimate,
                "ARFIMA error (HAR = 100)": relative_error(later, "ARFIMA", "HAR", then).estimate,
                **{f"Weight of the {k}": s.estimate(fit).estimate for k, s in zip(("day", "week", "month"), slopes)},
            })
    return pd.DataFrame(rows)


def year_table(study) -> pd.DataFrame:
    """When the longer averages help: blocks of five years counted from the end of the sample."""
    series, models = stocks(study)
    day, later = race(series, models, TOMORROW), race(series, models, TWO_WEEKS)
    rows = []
    for k in range(-2, 4):
        start, end = (study.sample[1] + pd.DateOffset(years=5 * i) for i in (k, k + 1))
        now, then = (np.asarray((dates > start) & (dates <= end)) for dates in (day.dates, later.dates))
        if then.any():
            error = {name: values[0] for name, values in scores(later, then).items()}
            rows.append({
                "Days": span_text(day.dates[now]), "Average volatility": day.outcome[now].mean(),
                "Explained tomorrow %": explained(day, "HAR", now).estimate,
                **{f"{m} error": error[m] for m in MODELS}, "Saved %": 100.0 * (1.0 - error["HAR"] / error["AR(1)"]),
            })
    return pd.DataFrame(rows)


def memory_table(study) -> pd.DataFrame:
    """
    How much of a distance from the mean is left in the forecast when the last 22 days all had it.

    One regression on the paper's years for each model; floor and ceiling are those of the theorem in Har.lean.
    """
    series = risk_lab(study, STOCKS)[: study.sample[1]].to_numpy()
    day, week, month = (weight("", pd.Series(series), k).estimate(slice(None)).estimate for k in (1, 2, 3))
    alone = stats.regression(series[1:], series[:-1, None])[1].estimate
    total, start = day + week + month, np.ones(MONTH)
    weights = steps(np.array([[0.0, day, week, month]]))
    left = iterate(np.zeros(MONTH), np.repeat(weights, MONTH, axis=0), start, 60)[-1]
    share = pd.DataFrame([{"Yesterday alone %": alone**h, "Three averages %": left[h - 1], "Floor %": total**h,
                           "Ceiling %": total ** math.ceil(h / MONTH)} for h in (1, 5, 10, 20, 60)]) * 100.0
    share.insert(0, "Days ahead", (1, 5, 10, 20, 60))
    return share


def market_table(study) -> pd.DataFrame:
    """Bonds and the franc after the sample, next to Table 5 of the paper."""
    published = {  # errors of AR(1) and HAR, R2 of HAR
        ("Treasury bonds", BONDS, "Tomorrow"): (2.044, 1.886, 26.4),
        ("Treasury bonds", BONDS, "Days 10 to 20"): (1.388, 1.052, 43.8),
        ("Swiss franc", FRANC, "Tomorrow"): (1.796, 1.622, 55.1),
        ("Swiss franc", FRANC, "Days 10 to 20"): (2.178, 1.381, 57.0),
    }
    rows = []
    for (market, ticker, label), printed in published.items():
        series = risk_lab(study, ticker)
        own = race(series, forecasts(series), HORIZONS[label])
        found = scores(own, np.ones(len(own.dates), bool))
        for source, (short, har_error, r2) in (("Paper", printed), ("After the sample", (found["AR(1)"][0], *found["HAR"]))):
            rows.append({"Market": market, "Forecast": label, "Numbers": source, "AR(1) error": short, "HAR error": har_error,
                         "HAR R2 %": r2, "Saved %": 100.0 * (1.0 - har_error / short)})
    return pd.DataFrame(rows)


def tables(study) -> Dict[str, pd.DataFrame]:
    accuracy = accuracy_table(study)
    out = {"accuracy": accuracy, "horizons": horizon_table(accuracy), "series": series_table(study),
           "years": year_table(study), "memory": memory_table(study)}
    return out if study.sealed else out | {"markets": market_table(study)}
