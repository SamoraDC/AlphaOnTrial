"""
Fama and French (1993): the premiums for value and size, and whether they are paid for a shared movement of stocks.

Every portfolio is the authors' own, in the version of Kenneth French's library that is current when this runs.
Returns are monthly and weighted by company size.
"""

import re
import zipfile
from typing import Dict, NamedTuple, Tuple

import numpy as np
import pandas as pd
from scipy.stats import f as f_distribution

from paperlab import library, stats
from paperlab.sorts import sides
from paperlab.sources import fetch
from paperlab.stats import Test
from paperlab.study import Effect, mean_effect

FACTORS = ["Mkt-RF", "SMB", "HML"]
MODELS = {"Market alone": FACTORS[:1], "Market, size and value": FACTORS}
GROUPS = {"SMALL LoBM": "Small, growth", "ME1 BM2": "Small, middle", "SMALL HiBM": "Small, value",
          "BIG LoBM": "Big, growth", "ME2 BM2": "Big, middle", "BIG HiBM": "Big, value"}
# The library keeps one edition of the factor file per year: the July data, or the first month after it that was kept.
EDITIONS = {year: f"{'09' if year in (2009, 2010, 2026) else '08'}%20{year}%20Update/ftp/F-F_Research_Data_Factors_"
                  f"{'TXT' if year < 2015 else 'CSV'}.zip" for year in range(2005, 2027)}
ARCHIVE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/Historical_Archives/"


# ----------------------------------------------------------------- regressions


class Fit(NamedTuple):
    """Least squares with a constant, for one portfolio (a vector) or several (one column each)."""

    beta: np.ndarray  # the intercept comes first
    residual: np.ndarray
    pull: np.ndarray  # pull[t] * residual[t] is what month t adds to the error of the intercept


def fit(y: np.ndarray, x: np.ndarray) -> Fit:
    design = np.column_stack([np.ones(len(y)), x])
    inverse = np.linalg.inv(design.T @ design / len(y))
    beta = inverse @ (design.T @ y) / len(y)
    return Fit(beta, y - design @ beta, design @ inverse[0])


def explained_premium(spread: np.ndarray, few: np.ndarray, many: np.ndarray) -> Test:
    """Intercept with few factors minus intercept with many: the premium that the added factors explain."""
    n, one, other = len(spread), fit(spread, few), fit(spread, many)
    by_month = (one.pull * one.residual - other.pull * other.residual) / n
    return stats.influence_test(one.beta[0] - other.beta[0], by_month, np.ones(n, dtype=bool), n)


def shared_movement(returns: np.ndarray, few: np.ndarray, many: np.ndarray) -> Test:
    """
    Rise of the R² when factors are added, averaged over the columns, in points; adjusted as in the paper.

    A ratio of two sums over the months: the movement that the added factors explain, over all movement.
    """
    n = len(returns)
    movement = (returns - returns.mean(axis=0)) ** 2
    left_one, left_other = (fit(returns, x).residual ** 2 * (n - 1) / (n - 1 - x.shape[1]) for x in (few, many))
    explained, total = ((part / movement.mean(axis=0)).mean(axis=1) for part in (left_one - left_other, movement))
    return stats.ratio_test(explained, total).scaled(100.0)


def r2(returns: np.ndarray, x: np.ndarray) -> float:
    """Average adjusted R² of the columns."""
    n, left = len(returns), fit(returns, x).residual.var(axis=0) / returns.var(axis=0)
    return float((1.0 - left * (n - 1) / (n - 1 - x.shape[1])).mean())


def all_intercepts_zero(returns: np.ndarray, x: np.ndarray) -> Tuple[float, float]:
    """F statistic of Gibbons, Ross and Shanken (1989), as in Table 9c of the paper, and its p-value."""
    (n, portfolios), free = returns.shape, len(returns) - x.shape[1] - 1
    found = fit(returns, x)
    design = np.column_stack([np.ones(n), x])
    omega = np.linalg.inv(design.T @ design)[0, 0]
    covariance = found.residual.T @ found.residual / free
    size = found.beta[0] @ np.linalg.solve(covariance, found.beta[0])
    statistic = size * (free - portfolios + 1) / (portfolios * free * omega)
    return float(statistic), float(f_distribution.sf(statistic, portfolios, free - portfolios + 1))


# ------------------------------------------------------------------- the data


class Data(NamedTuple):
    """Decimals per month."""

    factors: pd.DataFrame  # Mkt-RF, SMB, HML, RF
    six: pd.DataFrame  # small and big companies by low, middle and high book-to-market
    stocks: pd.DataFrame  # the 25 portfolios of size and book-to-market above Treasury bills
    earnings_yield: pd.Series  # the fifth with the highest earnings-price ratio minus the fifth with the lowest


def load(study) -> Data:
    factors, six, stocks, by_yield = (study.visible(library.french(name)) for name in (
        "F-F_Research_Data_Factors", "6_Portfolios_2x3", "25_Portfolios_5x5", "Portfolios_Formed_on_E-P"))
    return Data(factors, six, stocks.sub(factors["RF"], axis=0).dropna(), (by_yield["Hi 20"] - by_yield["Lo 20"]).dropna())


def effects(study):
    data, costs, least = load(study), study.design["costs"], study.design["regressions"]["minimum_months"]
    smb, hml = data.factors["SMB"], data.factors["HML"]
    groups = pd.DataFrame({k: (data.six[small] + data.six[big]) / 2.0 for k, small, big in (
        ("low", "SMALL LoBM", "BIG LoBM"), ("middle", "ME1 BM2", "ME2 BM2"), ("high", "SMALL HiBM", "BIG HiBM"))})
    value = sides(groups, "high", "low")

    def regression(id, y, test, details):
        """An effect that compares the market alone with all three factors, both in percent."""
        x = 100.0 * data.factors.loc[y.index, FACTORS].to_numpy()
        y, dates = 100.0 * y.to_numpy(), y.index
        return Effect(id, dates, lambda mask: test(y[mask], x[mask, :1], x[mask]) if mask.sum() >= least else None,
                      details=lambda mask: details(y[mask], x[mask, :1], x[mask]))

    def intercepts(y, few, many) -> Dict[str, float]:
        one, other = stats.regression(y, few)[0], stats.regression(y, many)[0]
        return {"market_alone": one.estimate, "market_alone_t": one.t, "three_factors": other.estimate, "three_factors_t": other.t}

    return [
        mean_effect("value", hml, net=hml - costs["value_pct_month"] / 100.0),
        mean_effect("size", smb, net=smb - costs["size_pct_month"] / 100.0),
        mean_effect("value_side", value.long_side),
        mean_effect("growth_side", value.short_side),
        regression("shared_movement", data.stocks, shared_movement,
                   lambda y, few, many: {"market_alone": 100.0 * r2(y, few), "three_factors": 100.0 * r2(y, many)}),
        regression("earnings_yield_explained", data.earnings_yield, explained_premium, intercepts),
    ]


# ---------------------------------------------------------------- extra tables


def windows(study) -> Dict[str, slice]:
    """The paper's months and, once the study is open, all later ones."""
    first, last = study.sample
    found = {"Sample": slice(first, last)}
    if not study.sealed:
        found["After the sample"] = slice(last + pd.Timedelta(1, "ns"), None)
    return found


def edition(study, address: str) -> pd.DataFrame:
    """The factor file as the library published it in an earlier year, in decimals; some are text, some have commas."""
    with zipfile.ZipFile(fetch(ARCHIVE + address)) as archive:
        lines = archive.read(archive.namelist()[0]).decode("latin-1").splitlines()
    rows = [cells for cells in (re.split(r"[,\s]+", line.strip()) for line in lines) if re.fullmatch(r"\d{6}", cells[0])]
    dates = pd.to_datetime([cells[0] for cells in rows], format="%Y%m") + pd.offsets.MonthEnd(0)
    table = pd.DataFrame([[float(v) for v in cells[1:4]] for cells in rows], index=dates, columns=FACTORS) / 100.0
    return study.visible(table)


def editions(study, data: Data) -> pd.DataFrame:
    """The paper's months in every edition of the authors' own data, with the plain t-values that the paper prints."""
    published, (first, last) = study.design["published"], study.sample
    names = {"Mkt-RF": "Market", "SMB": "Size", "HML": "Value"}

    def premiums(table: pd.DataFrame) -> pd.Series:
        months = 100.0 * table.loc[first:last, FACTORS]
        plain_t = months.mean() / (months.std() / np.sqrt(len(months)))
        return pd.concat([months.mean().rename(lambda f: f"{names[f]} %"), plain_t.rename(lambda f: f"{names[f]} t")])

    paper = {f"{names[f]} {mark}": published[key][f] for mark, key in (("%", "means"), ("t", "t_values")) for f in FACTORS}
    found = pd.DataFrame([premiums(edition(study, address)) for address in EDITIONS.values()])
    span = f"{len(found)} yearly editions, {min(EDITIONS)} to {max(EDITIONS)}"
    rows = {"Paper": paper, f"Lowest of {span}": found.min(), f"Highest of {span}": found.max(), "Used here": premiums(data.factors)}
    return pd.DataFrame([{"Data": name, **row} for name, row in rows.items()])


def parts(study, data: Data) -> pd.DataFrame:
    """Where the two premiums are earned: by company size, by month of the year and when the market falls."""
    published, rows = study.design["published"], []
    january = data.factors.index.month == 1
    for name, factor in (("Value", "HML"), ("Size", "SMB")):
        series = data.factors[factor]
        if factor == "HML":
            rows += [(f"{name}, small companies", None, data.six["SMALL HiBM"] - data.six["SMALL LoBM"]),
                     (f"{name}, big companies", None, data.six["BIG HiBM"] - data.six["BIG LoBM"])]
        rows += [(f"{name}, January", published["january"][factor], series[january]),
                 (f"{name}, other months", published["other_months"][factor], series[~january]),
                 (f"{name}, worst tenth of market months", None, series)]
    out = []
    for label, paper, series in rows:
        row = {"Premium": label, "Paper %": paper}
        for window, months in windows(study).items():
            values = series[months]
            if "worst" in label:
                market = data.factors.loc[months, "Mkt-RF"]
                values = values[market <= market.quantile(0.1)]
            test = stats.mean_test(100.0 * values.to_numpy())
            row |= {f"{window} %": test.estimate, f"{window} t": test.t}
        out.append(row)
    return pd.DataFrame(out)


def pricing(study, data: Data) -> pd.DataFrame:
    """How well each model describes the 25 portfolios: their movement, and their average returns."""
    published, rows = study.design["published"], []
    for model, names in MODELS.items():
        row = {"Explained by": model, "Paper, R² %": 100.0 * published["r2"][model],
               "Paper, average error %": published["mean_error"][model]}
        for window, months in windows(study).items():
            table = data.stocks[months]
            y, x = 100.0 * table.to_numpy(), 100.0 * data.factors.loc[table.index, names].to_numpy()
            row |= {f"{window}, R² %": 100.0 * r2(y, x), f"{window}, average error %": np.abs(fit(y, x).beta[0]).mean(),
                    f"{window}, p of no error": round(all_intercepts_zero(y, x)[1], 4)}
        rows.append(row)
    return pd.DataFrame(rows)


def companies(study) -> pd.DataFrame:
    """Number of companies in each group and their share of the value of all six."""
    found = {title: study.visible(table) for title, table in library.french_tables("6_Portfolios_2x3")
             if title in ("Number of Firms in Portfolios", "Average Market Cap")}
    number, value = found["Number of Firms in Portfolios"], found["Number of Firms in Portfolios"] * found["Average Market Cap"]
    out = pd.DataFrame({"Group": list(GROUPS.values())})
    for date in dict.fromkeys((number.index[number.index <= study.sample[1]][-1], number.index[-1])):
        month = date.strftime("%Y-%m")
        out[f"Companies, {month}"] = number.loc[date, list(GROUPS)].to_numpy()
        out[f"Share of value, {month} %"] = 100.0 * (value.loc[date] / value.loc[date].sum())[list(GROUPS)].to_numpy()
    return out


def losses(returns: pd.Series, number: int = 5) -> pd.DataFrame:
    """The deepest falls of one unit that follows the premium from month to month, before costs and interest."""
    wealth = (1.0 + returns).cumprod()
    peak = wealth.cummax().clip(lower=1.0)
    below = wealth < peak
    rows = []
    for _, stretch in (wealth / peak - 1.0)[below].groupby((~below).cumsum()[below]):
        over = stretch.index[-1] < returns.index[-1]
        rows.append({"Months below the last peak": f"{stretch.index[0]:%Y-%m} to {f'{stretch.index[-1]:%Y-%m}' if over else 'the end of the data'}",
                     "Number": len(stretch), "Lowest": f"{stretch.idxmin():%Y-%m}", "Loss %": 100.0 * stretch.min()})
    return pd.DataFrame(rows).nsmallest(number, "Loss %")


def tables(study):
    data = load(study)
    return {"editions": editions(study, data), "parts": parts(study, data), "pricing": pricing(study, data),
            "companies": companies(study), "losses": losses(data.factors["HML"])}
