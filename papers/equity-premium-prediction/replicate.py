"""
Welch and Goyal (2008): do published predictors forecast the US stock market better than its own past average?

A forecast uses only what was known before its period. The benchmark is the average premium of all earlier periods. The
model is a regression of the premium on a predictor, fitted to the same earlier periods and fitted again every time.
"""

import hashlib
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, NamedTuple, Sequence, Tuple

import numpy as np
import pandas as pd

from paperlab import library, stats
from paperlab.sources import fetch
from paperlab.stats import Test
from paperlab.study import Effect, mean_effect

ORIGINAL = "https://drive.google.com/uc?export=download&id=1T0pCslc2vxMDt7EFGI0MJ6mndeQvObBT"
SCRIPT = "https://www.ivo-welch.org/professional/goyal-welch/goyal-welch-plots.R"
SCRIPT_SHA256 = "b5a060758e5fdd5f8b0a53ad76150b43c805d828a8009d3e1f7eb261355d3a63"
START, END = pd.Timestamp("1800-01-01"), pd.Timestamp("2200-01-01")
SINCE = pd.Timestamp("1965-01-01")  # the second evaluation period of Table 1, in which all predictors can be compared


# ------------------------------------------------------------------------ data


def today(study, sheet: str) -> pd.DataFrame:
    return study.visible(library.goyal_welch(sheet))


def original(study, sheet: str) -> pd.DataFrame:
    """The authors' workbook as it was for the paper; it ends in 2005."""
    frame = pd.read_excel(fetch(ORIGINAL), sheet_name=sheet, index_col=0).apply(pd.to_numeric, errors="coerce")
    stamps = frame.index.astype(int).astype(str)
    if sheet == "Monthly":
        frame.index = pd.to_datetime(stamps, format="%Y%m") + pd.offsets.MonthEnd(0)
    else:
        frame.index = pd.to_datetime(stamps, format="%Y") + pd.offsets.YearEnd(0)
    return study.visible(frame)


def predictors(table: pd.DataFrame, wait: int = 0) -> pd.DataFrame:
    """Section 1 of the paper, dated when a value is known; ``wait`` delays inflation, which is published later."""
    price, dividends, earnings = (np.log(table[c]) for c in ("Index", "D12", "E12"))
    out = {"d/p": dividends - price, "d/y": dividends - price.shift(1), "e/p": earnings - price,
           "d/e": dividends - earnings, **{name: table[name] for name in ("b/m", "svar", "ntis", "tbl", "lty", "ltr")},
           "tms": table["lty"] - table["tbl"], "dfy": table["BAA"] - table["AAA"],
           "dfr": table["corpr"] - table["ltr"], "infl": table["infl"].shift(wait)}
    if "eqis" in table:  # only in the annual sheet
        out |= {"eqis": table["eqis"], "i/k": table["ik"]}
    return pd.DataFrame(out)


def yearly_premium(table: pd.DataFrame) -> pd.Series:
    """Log return of the S&P 500 with its dividends minus the log safe return."""
    return np.log((table["Index"] + table["D12"]) / table["Index"].shift(1)) - np.log1p(table["Rfree"])


# ------------------------------------------------------------------- forecasts


def past_and_present(premium: pd.Series, known: pd.DataFrame) -> Tuple[pd.Index, np.ndarray, np.ndarray]:
    """The premium of each period next to a constant and the predictors as they were known one period before."""
    table = pd.concat([premium.rename("outcome"), known.shift(1)], axis=1).dropna()
    return table.index, table["outcome"].to_numpy(), np.column_stack([np.ones(len(table)), table[known.columns]])


def forecast(premium: pd.Series, known: pd.DataFrame, first: pd.Timestamp) -> pd.DataFrame:
    """What happened in each period from ``first`` on, and its two forecasts. ``known`` is dated when it became known."""
    dates, y, x = past_and_present(premium, known)
    rows = []
    for t in np.flatnonzero(dates >= first):
        line = np.linalg.lstsq(x[:t], y[:t], rcond=None)[0]
        rows.append((y[t], y[:t].mean(), x[t] @ line, line[-1]))
    return pd.DataFrame(rows, index=dates[dates >= first], columns=["outcome", "average", "model", "slope"])


def fit(premium: pd.Series, known: pd.DataFrame, last: pd.Timestamp = END) -> float:
    """Adjusted R² of the regression on everything up to ``last``, in percent."""
    _, y, x = past_and_present(premium.loc[:last], known.loc[:last])
    left = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    return 100.0 * (1.0 - left @ left / (len(y) - x.shape[1]) / y.var(ddof=1))


def year_end(year: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=12, day=31)


class Yearly(NamedTuple):
    premium: pd.Series
    known: Dict[str, pd.DataFrame]  # per row of Table 1, from the first year that the paper uses
    forecasts: Dict[str, pd.DataFrame]  # the first one 20 years later


def yearly(table: pd.DataFrame, design: Dict) -> Yearly:
    premium, every, known, forecasts = yearly_premium(table), predictors(table), {}, {}
    for name, about in design["predictors"].items():
        columns = design["forecasts"]["all_at_once"] if name == "all" else [name]
        known[name] = every.loc[every.index >= year_end(about["first"]), columns]
        forecasts[name] = forecast(premium, known[name], year_end(about["first"] + 20))
    return Yearly(premium, known, forecasts)


class Errors(NamedTuple):
    """Squared forecast errors in squared percent, periods by predictors; NaN where a predictor has no forecast."""

    dates: pd.DatetimeIndex
    average: np.ndarray
    model: np.ndarray

    def at(self, mask: np.ndarray) -> "Errors":
        return Errors(self.dates[mask], self.average[mask], self.model[mask])

    def roots(self) -> Tuple[np.ndarray, np.ndarray]:
        """Root mean squared error per predictor, of the past average and of the model."""
        return np.sqrt(np.nanmean(self.average, axis=0)), np.sqrt(np.nanmean(self.model, axis=0))


def errors(forecasts: Sequence[pd.DataFrame], first: pd.Timestamp = START, last: pd.Timestamp = END) -> Errors:
    def squared(kind: str) -> pd.DataFrame:
        return pd.concat([1e4 * (f["outcome"] - f[kind]) ** 2 for f in forecasts], axis=1, sort=True).loc[first:last]

    average, model = squared("average"), squared("model")
    return Errors(pd.DatetimeIndex(average.index), average.to_numpy(), model.to_numpy())


def extra_error(e: Errors) -> Test:
    """
    Root mean squared error of the model minus that of the past average, averaged over the predictors.

    A difference of two roots is the difference of the two squares over the sum of the roots. So this is the mean of one
    number per period, and gets the test of a mean (Diebold and Mariano, 1995). ``stats.ratio_test`` would be too
    careful here: with 20 years it gave 0.2 percent false alarms in simulations, and this one 3 to 6.
    """
    share = len(e.dates) / np.sum(~np.isnan(e.model), axis=0)  # a predictor that starts late speaks with fewer periods
    return stats.mean_test(np.nansum((e.model - e.average) / sum(e.roots()) * share, axis=1) / len(share))


def error_effect(id: str, forecasts: Sequence[pd.DataFrame], first: pd.Timestamp = START) -> Effect:
    e = errors(forecasts, first)

    def details(mask: np.ndarray) -> Dict[str, float]:
        average, model = e.at(mask).roots()
        return {"error_of_the_average": float(average.mean()), "error_of_the_model": float(model.mean())}

    return Effect(id, e.dates, lambda mask: extra_error(e.at(mask)), details=details)


# ----------------------------------------------------- the paper's own bootstrap


def f_statistics(y: np.ndarray, x: np.ndarray, start: int, windows: Sequence[np.ndarray]) -> List[np.ndarray]:
    """F of the regression, and McCracken's MSE-F of the forecasts from ``start`` on per window; one sample per row."""
    count = np.arange(1, y.shape[1] + 1)
    sum_x, sum_y = np.cumsum(x, axis=1), np.cumsum(y, axis=1)
    xx = np.cumsum(x * x, axis=1) - sum_x**2 / count
    xy = np.cumsum(x * y, axis=1) - sum_x * sum_y / count
    explained = xy[:, -1] ** 2 / xx[:, -1]
    left = np.sum((y - y.mean(axis=1, keepdims=True)) ** 2, axis=1) - explained
    before = np.s_[:, start - 1 : -1]  # sums that end one period before each forecast
    average = y[:, start:] - (sum_y / count)[before]
    model = average - xy[before] / xx[before] * (x[:, start:] - (sum_x / count)[before])
    out = [explained / (left / (y.shape[1] - 2))]
    for window in windows:
        rivals = np.mean(average[:, window] ** 2, axis=1), np.mean(model[:, window] ** 2, axis=1)
        out.append(window.sum() * (rivals[0] - rivals[1]) / rivals[1])
    return out


def bootstrap(premium: pd.Series, known: pd.Series, first: pd.Timestamp,
              windows: Sequence[Tuple[pd.Timestamp, pd.Timestamp]], draws: int, seed: int) -> List[float]:
    """
    p-values of the fit and of a gain in accuracy in each window, if nothing could be predicted.

    As in Mark (1995): the premium is its average plus noise, the predictor follows its own past, and the two errors of
    a period are drawn together.
    """
    known = known.dropna()
    y, x, dates = premium.reindex(known.index).to_numpy()[1:], known.to_numpy(), known.index[1:]
    n, start = len(y), int(np.argmax(dates >= first))
    masks = [np.asarray((dates[start:] >= low) & (dates[start:] <= high)) for low, high in windows]
    slope, constant = np.polyfit(x[:-1], x[1:], 1)
    noise, news = y - y.mean(), x[1:] - constant - slope * x[:-1]
    random = np.random.default_rng(seed)
    pick = random.integers(0, n, (draws, n))
    path = np.empty((draws, n))
    path[:, 0] = x[random.integers(0, n + 1, draws)]
    for t in range(n - 1):
        path[:, t + 1] = constant + slope * path[:, t] + news[pick[:, t]]
    found = f_statistics(y[None], x[None, :-1], start, masks)
    chance = f_statistics(y.mean() + noise[pick], path, start, masks)
    return [float(np.mean(c >= f)) for c, f in zip(chance, found)]


# --------------------------------------------------------------- market timing


class Timing(NamedTuple):
    """Investors who split their money every month between stocks and bills according to a forecast."""

    premium: pd.Series  # simple return of stocks minus that of bills
    safe: pd.Series
    weights: pd.DataFrame  # share in stocks; "average" is the patient investor, the other columns are the timers
    risk_aversion: float

    def returns(self, name: str, cost: float = 0.0) -> pd.Series:
        gross = self.safe + self.weights[name] * self.premium
        return gross - cost * trades(self.weights[name], self.premium + self.safe, gross)

    def gain(self, name: str, mask: np.ndarray, cost: float = 0.0) -> Test:
        """Utility of the timer above that of the patient investor, in percent per month."""
        return stats.mean_test(self.edge(name, mask, cost))

    def edge(self, name: str, mask: np.ndarray, cost: float = 0.0) -> np.ndarray:
        """That gain month by month, so that several timers can be averaged."""
        timer, patient = (worth(self.returns(who, cost)[mask], self.risk_aversion) for who in (name, "average"))
        return 100.0 * (timer - patient)

    def paid(self, name: str, fewer: bool) -> pd.Series:
        """Money that went from the timer to the other side of his bet, in months with fewer or with more stocks."""
        gap = self.weights["average"] - self.weights[name]
        return (gap.clip(lower=0.0) if fewer else gap.clip(upper=0.0)) * self.premium

    def habits(self, name: str, mask: np.ndarray) -> Dict[str, float]:
        """How the timer differs from the patient investor, in percent."""
        own, other = self.weights[name][mask], self.weights["average"][mask]
        given_up = 100.0 * ((other - own) * self.premium[mask]).mean()
        return {"stocks": 100.0 * own.mean(), "stocks_of_the_patient": 100.0 * other.mean(),
                "months_with_fewer": 100.0 * (own < other).mean(), "months_with_more": 100.0 * (own > other).mean(),
                "return_given_up": given_up, "worth_of_lower_risk": given_up + self.gain(name, mask).estimate}


def trades(weight: pd.Series, stocks: pd.Series, portfolio: pd.Series) -> pd.Series:
    """Share of the money that changes hands at the start of each month; the first purchase is left out."""
    drifted = weight * (1.0 + stocks) / (1.0 + portfolio)
    return (weight - drifted.shift(1)).abs().fillna(0.0)


def worth(returns: pd.Series, risk_aversion: float) -> np.ndarray:
    """What each month adds to the utility, which is the mean return less half of risk aversion times variance."""
    return (returns - 0.5 * risk_aversion * (returns - returns.mean()) ** 2).to_numpy()


def timing(table: pd.DataFrame, design: Dict) -> Timing:
    """Table 3 of the paper: no negative forecast, and the past average while a slope has the wrong sign."""
    rule = design["timing"]
    premium = table["CRSP_SPvw"] - table["Rfree"]
    known = predictors(table, wait=1)
    known = known[known.index >= pd.Timestamp(rule["first_month"]) - pd.offsets.MonthEnd(1)]
    beliefs = {}
    for name, about in design["predictors"].items():
        if "timing" in about:
            f = forecast(premium, known[[name]], pd.Timestamp(rule["first_forecast"]))
            beliefs.setdefault("average", f["average"])
            beliefs[name] = f["model"].where(f["slope"] * about["sign"] > 0, f["average"])
    beliefs = pd.DataFrame(beliefs)
    variance = premium.rolling(rule["variance_months"]).var().shift(1).reindex(beliefs.index)
    weights = beliefs.div(rule["risk_aversion"] * variance, axis=0).clip(0.0, rule["limit"])
    return Timing(premium.reindex(beliefs.index), table["Rfree"].reindex(beliefs.index), weights, rule["risk_aversion"])


# ----------------------------------------------------------------- the effects


@lru_cache(maxsize=2)
def ours(study) -> Tuple[Yearly, Timing]:
    """Kept for one run only: every run loads this file again, so an opening cannot find the sealed numbers here."""
    return yearly(today(study, "Annual"), study.design), timing(today(study, "Monthly"), study.design)


def effects(study):
    years, months = ours(study)
    cost = study.design["costs"]["one_way_pct"] / 100.0
    single = [f for name, f in years.forecasts.items() if name != "all"]
    dates = pd.DatetimeIndex(months.weights.index)
    return [
        error_effect("average_predictor", single, SINCE),
        error_effect("dividend_price", [years.forecasts["d/p"]]),
        error_effect("all_at_once", [years.forecasts["all"]], SINCE),
        Effect("timer_loss", dates, lambda mask: months.gain("d/p", mask).scaled(-1.0),
               details=lambda mask: months.habits("d/p", mask)),
        mean_effect("timer_sells", months.paid("d/p", fewer=True)),
        Effect("best_timer", dates, lambda mask: months.gain("tms", mask), lambda mask: months.gain("tms", mask, cost),
               details=lambda mask: months.habits("tms", mask)),
    ]


# ------------------------------------------------------------------ the tables


def windows(study, label: str, first: pd.Timestamp = START) -> Dict[str, Tuple[pd.Timestamp, pd.Timestamp]]:
    """The paper's years and, once the study is open, the later ones."""
    end = study.sample[1]
    return {label: (first, end)} | ({} if study.sealed else {"after 2005": (end + pd.Timedelta(days=1), END)})


def predictor_table(study) -> pd.DataFrame:
    """Every row of Table 1, printed and ours. Extra errors are positive when the past average forecasts better."""
    now, then, end = ours(study)[0], yearly(original(study, "Annual"), study.design), study.sample[1]
    rule, rows = study.design["forecasts"], []

    def extra(source: Yearly, name: str, first: pd.Timestamp = START, last: pd.Timestamp = end) -> float:
        return extra_error(errors([source.forecasts[name]], first, last)).estimate

    def chance(source: Yearly, name: str, last: pd.Timestamp, *tested: Tuple[pd.Timestamp, pd.Timestamp]) -> List[float]:
        if name == "all":  # the bootstrap is made for one predictor; the paper has none for this row either
            return [np.nan] * (len(tested) + 1)
        first, known = year_end(study.design["predictors"][name]["first"] + 20), source.known[name][name].loc[:last]
        return bootstrap(source.premium.loc[:last], known, first, tested, rule["draws"], rule["seed"])

    for name, about in study.design["predictors"].items():
        p, p_then = (chance(source, name, end, (START, end), (SINCE, end)) for source in (now, then))
        row = {
            "Predictor": about["name"], "Symbol": name, "Since": about["first"],
            "R² paper %": about["fit"], "R² original data %": fit(then.premium, then.known[name], end),
            "R² %": fit(now.premium, now.known[name], end), "p of R² original data": p_then[0], "p of R²": p[0],
            "whole period paper": -about["whole_period"], "whole period original data": extra(then, name),
            "whole period": extra(now, name), "p whole period original data": p_then[1], "p whole period": p[1],
            "1965–2005 paper": -about["from_1965"], "1965–2005 original data": extra(then, name, SINCE),
            "1965–2005": extra(now, name, SINCE), "p 1965–2005 original data": p_then[2], "p 1965–2005": p[2],
        }
        if not study.sealed:
            later = windows(study, "")["after 2005"]
            p = chance(now, name, END, later)
            row |= {"after 2005": extra(now, name, *later), "p after 2005": p[1],
                    "R² with later years %": fit(now.premium, now.known[name]), "p of R² with later years": p[0]}
        rows.append(row)
    table = pd.DataFrame(rows)
    if not study.sealed:  # sixteen tests at once
        single = table["Symbol"] != "all"
        table.loc[single, "Adjusted p after 2005"] = stats.benjamini_hochberg(table.loc[single, "p after 2005"])
    return table


def period_table(study) -> pd.DataFrame:
    """The extra error in the periods that the paper speaks of; a predictor counts if it covers nine tenths of them."""
    forecasts, rows = ours(study)[0].forecasts, []
    periods = [(1892, 1945), (1946, 1975), (1976, 2005)]
    if not study.sealed:
        periods.append((2006, forecasts["d/p"].index[-1].year))
    for first, last in periods:
        window = pd.Timestamp(year=first, month=1, day=1), year_end(last)
        single = {name: f.loc[window[0]:window[1]] for name, f in forecasts.items() if name != "all"}
        there = [f for f in single.values() if len(f) >= 0.9 * (last - first + 1)]
        ratio, many = errors([single["d/p"]]), extra_error(errors(there))
        better = sum(extra_error(errors([f])).estimate < 0 for f in there)
        rows.append({"Years": f"{first}–{last}", "Error of the past average": ratio.roots()[0][0],
                     "Dividend-price ratio": extra_error(ratio).estimate, "t of the ratio": extra_error(ratio).t,
                     "Average predictor": many.estimate, "t of the average predictor": many.t,
                     "Beat the past average": f"{better} of {len(there)}"})
    return pd.DataFrame(rows)


def kind_table(study) -> pd.DataFrame:
    """The extra error by kind of predictor; the kinds were fixed in the design."""
    forecasts, rows = ours(study)[0].forecasts, []
    for kind, names in study.design["kinds"].items():
        row = {"Kind of predictor": kind, "Symbols": ", ".join(names)}
        for label, window in windows(study, "1965–2005", SINCE).items():
            test = extra_error(errors([forecasts[name] for name in names], *window))
            row |= {f"Extra error {label}": test.estimate, f"t {label}": test.t}
        rows.append(row)
    return pd.DataFrame(rows)


def timer_table(study) -> pd.DataFrame:
    """Every row of Table 3 that the monthly sheet allows: utility above the patient investor, percent per month."""
    now, then = ours(study)[1], timing(original(study, "Monthly"), study.design)
    cost, dates, rows = study.design["costs"]["one_way_pct"] / 100.0, now.weights.index, []
    names = now.weights.columns.drop("average")
    within = {label: np.asarray((dates >= first) & (dates <= last))
              for label, (first, last) in windows(study, "1947–2005").items()}
    for name in names:
        about = study.design["predictors"][name]
        row = {"Predictor": about["name"], "Symbol": name, "Gain paper": about["timing"],
               "Gain original data": then.gain(name, np.ones(len(then.weights), bool)).estimate}
        for label, mask in within.items():
            gain, paid = now.gain(name, mask), [100.0 * now.paid(name, fewer)[mask].mean() for fewer in (True, False)]
            row |= {f"Gain {label}": gain.estimate, f"t {label}": gain.t,
                    f"After costs {label}": now.gain(name, mask, cost).estimate,
                    f"Paid with fewer stocks {label}": paid[0], f"Paid with more stocks {label}": paid[1]}
        rows.append(row)
    table = pd.DataFrame(rows)
    mean = {c: table[c].mean() for c in table.select_dtypes("number") if not c.startswith("t ")}
    mean |= {f"t {label}": stats.mean_test(np.mean([now.edge(name, mask) for name in names], axis=0)).t
             for label, mask in within.items()}
    return pd.concat([table, pd.DataFrame([{"Predictor": "Average of these", "Symbol": "", **mean}])], ignore_index=True)


def stars(p: pd.Series) -> pd.Series:
    """One for 10 percent, two for 5 and three for 1, as in the paper."""
    return (p < 0.10).astype(int) + (p < 0.05) + (p < 0.01)


def agreement_table(study, by_predictor: pd.DataFrame, by_timer: pd.DataFrame) -> pd.DataFrame:
    """How far our numbers are from the printed ones, with the authors' original data and with today's."""
    single = by_predictor[by_predictor["Symbol"] != "all"]
    printed_stars = {"p of R²": "fit_stars", "p whole period": "stars_whole_period", "p 1965–2005": "stars_from_1965"}

    def gaps(table: pd.DataFrame, paper: str, *versions: str) -> List[pd.Series]:
        return [(table[version] - table[paper]).abs() for version in versions]

    def star_gaps(version: str) -> pd.Series:
        about = [study.design["predictors"][name] for name in single["Symbol"]]
        return pd.concat([(stars(single[p + version]) - [a.get(key, 0) for a in about]).abs()
                          for p, key in printed_stars.items()])

    compared = {
        "Table 1: R² in the sample, %": gaps(by_predictor, "R² paper %", "R² original data %", "R² %"),
        "Table 1: extra error, whole period": gaps(
            by_predictor, "whole period paper", "whole period original data", "whole period"),
        "Table 1: extra error, from 1965": gaps(
            by_predictor, "1965–2005 paper", "1965–2005 original data", "1965–2005"),
        "Table 1: stars of significance": [star_gaps(" original data"), star_gaps("")],
        "Table 3: gain from timing, % per month": gaps(
            by_timer[:-1], "Gain paper", "Gain original data", "Gain 1947–2005"),
    }
    return pd.DataFrame([{
        "Numbers of the paper": label, "Printed": len(then), "Largest gap, original data": then.max(),
        "Largest gap, today's data": now.max(), "Median gap, today's data": now.median(),
    } for label, (then, now) in compared.items()])


def welch_table(study) -> pd.DataFrame:
    """Welch's script next to ours, on the original data. He takes the ratio, not its log, and log(1 + premium)."""
    table, script = original(study, "Annual"), fetch(SCRIPT)
    if hashlib.sha256(script.read_bytes()).hexdigest() != SCRIPT_SHA256:
        raise ValueError(f"{SCRIPT} has changed: read it before running it")
    with tempfile.TemporaryDirectory() as folder:
        pd.DataFrame({"yyyy": table.index.year, "sp500index": table["Index"], "sp500d12": table["D12"],
                      "tbill": 100.0 * table["Rfree"]}).to_csv(Path(folder) / "goyal-welch-a.csv", index=False)
        wrapper = Path(__file__).resolve().parent / "welch.R"
        subprocess.run(["Rscript", "--vanilla", str(wrapper), str(script.resolve()), "errors.csv"], cwd=folder,
                       check=True, capture_output=True)
        his = pd.read_csv(Path(folder) / "errors.csv", index_col="yyyy")
    premium = np.log((table["Index"] + table["D12"]) / table["Index"].shift(1) - table["Rfree"])
    mine = forecast(premium, (table["D12"] / table["Index"]).to_frame("ratio"), year_end(1892))
    for kind, column in {"average": "oos.meanresid", "model": "oos.xyresid"}.items():
        if not np.allclose(mine["outcome"] - mine[kind], his[column], rtol=0.0, atol=1e-10):
            raise ValueError("our forecasts are not those of Welch's script")
    model, average = (100.0 * np.sqrt((his[column] ** 2).mean()) for column in ("oos.xyresid", "oos.meanresid"))
    paper = yearly(table, study.design).forecasts["d/p"]
    return pd.DataFrame([
        ("Welch's script, unchanged", len(his), model - average),
        ("Our code, definitions of the script", len(mine), extra_error(errors([mine])).estimate),
        ("Our code, definitions of the paper", len(paper), extra_error(errors([paper])).estimate),
        ("Table 1 of the paper", np.nan, -study.design["predictors"]["d/p"]["whole_period"]),
    ], columns=["Dividend-price ratio, original data", "Forecasts", "Extra error"])


def tables(study):
    by_predictor, by_timer = predictor_table(study), timer_table(study)
    return {"predictors": by_predictor, "timers": by_timer, "periods": period_table(study), "kinds": kind_table(study),
            "agreement": agreement_table(study, by_predictor, by_timer), "welch_script": welch_table(study)}
