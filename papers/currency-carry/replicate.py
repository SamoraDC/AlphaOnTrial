"""
Lustig, Roussanov and Verdelhan (2011): currencies ranked by their interest rate against the dollar.

A dollar investor earns the interest gap known at the start of the month minus the fall of the currency during it.
The main numbers are the authors' own portfolios. Their file of single currencies shows where the return comes from,
and central bank rates carry the same rule to the years that their files do not cover.
"""

import math
import re
import zipfile
from dataclasses import replace
from functools import lru_cache
from typing import Dict, List, NamedTuple, Optional

import numpy as np
import pandas as pd
import xlrd

from paperlab import library, sources, stats
from paperlab.stats import Test
from paperlab.study import Effect, mean_effect, period

PORTFOLIOS = "https://web.mit.edu/adrienv/www/CurrencyPortfolios.xls"
CURRENCIES = "https://web.mit.edu/adrienv/www/Data_for_AugmentedUIP_allcountries.xls"
BIS = "https://data.bis.org/static/bulk/{table}_csv_col.zip"
YEAR = 1200.0  # monthly decimals to percent per year


# ------------------------------------------------------------------- reading


def sheet(study, url: str, name: str) -> pd.DataFrame:
    """One sheet of an Excel file of the authors, a row per month end; text becomes missing."""
    table = xlrd.open_workbook(sources.fetch(url)).sheet_by_name(name)
    frame = pd.DataFrame([table.row_values(i) for i in range(1, table.nrows)], columns=table.row_values(0))
    frame = frame.apply(pd.to_numeric, errors="coerce")
    days = pd.to_timedelta(frame.iloc[:, 0].to_numpy(), unit="D")
    frame.index = pd.Timestamp("1899-12-30") + days + pd.offsets.MonthEnd(0)
    return study.visible(frame[frame.index.notna()])


def bis(study, table: str, **only: str) -> pd.DataFrame:
    """Monthly series of the Bank for International Settlements, a column per country."""
    keys = ["FREQ", "REF_AREA", *only]
    with zipfile.ZipFile(sources.fetch(BIS.format(table=table))) as archive, archive.open(archive.namelist()[0]) as file:
        frame = pd.read_csv(file, usecols=lambda c: c in keys or bool(re.fullmatch(r"\d{4}-\d{2}", c)), low_memory=False)
    for key, value in {"FREQ": "M", **only}.items():
        frame = frame[frame.pop(key) == value]
    frame = frame.set_index("REF_AREA").T.apply(pd.to_numeric, errors="coerce")
    frame.index = pd.to_datetime(frame.index, format="%Y-%m") + pd.offsets.MonthEnd(0)
    return study.visible(frame.sort_index())


# ----------------------------------------------------------- the authors' rule


def place(gap: pd.DataFrame, fall: pd.DataFrame, portfolios: int) -> pd.DataFrame:
    """
    Portfolio of every currency in every month, 0 for the lowest interest rates.

    Every portfolio gets n // portfolios currencies and the last one also the remainder. The paper does not say so,
    but this rule returns the authors' six series to the last digit. Equal rates keep the order of the columns.
    """
    rank = gap.where(fall.notna()).rank(axis=1, method="first") - 1.0
    size = rank.count(axis=1) // portfolios
    return rank.floordiv(size.where(size > 0), axis=0).clip(upper=portfolios - 1)


def averages(values: pd.DataFrame, places: pd.DataFrame, portfolios: int) -> pd.DataFrame:
    """Average of the members of every portfolio, numbered from 1 as in the paper."""
    return pd.DataFrame({j + 1: values.where(places == j).mean(axis=1) for j in range(portfolios)})


def spread(portfolios: pd.DataFrame) -> pd.Series:
    return portfolios.iloc[:, -1] - portfolios.iloc[:, 0]


class Sorted(NamedTuple):
    """Portfolios of one sort, dated by the month of the return, in monthly decimals."""

    gap: pd.DataFrame  # interest gap to the dollar, known when the month starts
    fall: pd.DataFrame  # fall of the currencies against the dollar, in logs
    level: pd.DataFrame  # ordinary return
    held: pd.DataFrame  # portfolio of every currency
    returns: pd.DataFrame  # log return of every currency


def sort(gap: pd.DataFrame, fall: pd.DataFrame, portfolios: int) -> Sorted:
    """``gap`` is dated by the month end at which it is known; it is used in the month that follows."""
    known = gap.shift(1)
    held = place(known, fall, portfolios)
    returns = known - fall
    tables = [averages(values, held, portfolios) for values in (known, fall, np.expm1(returns))]
    some = tables[0].notna().all(axis=1)
    return Sorted(*(t[some] for t in tables), held[some], returns[some])


@lru_cache(maxsize=2)
def single_currencies(study) -> Sorted:
    """The six portfolios built again from the authors' file of single currencies."""
    names = ("Interest Rate Differences", "Changes in Exchange Rates")
    gap, fall = (sheet(study, CURRENCIES, name).iloc[:, 1:] for name in names)
    return sort(gap, fall, 6)


@lru_cache(maxsize=2)
def policy_rates(study) -> Sorted:
    """The same rule for developed currencies, with the central bank's rate in place of the forward discount."""
    rules = study.design["policy_rates"]
    rates = bis(study, "WS_CBPOL").ffill()
    rates.loc[rates.index > period(rules["last_ranking_before_the_euro"])[1], rules["replaced_by_the_euro"]] = np.nan
    gap = rates[rules["areas"]].sub(rates["US"], axis=0) / YEAR
    fall = np.log(bis(study, "WS_XRU", COLLECTION="E")[rules["areas"]]).diff()
    first, last = period(rules["first"])[0], period(rules["last"])[1]
    return sort(gap[first:last], fall[first:last], 5)


# --------------------------------------------------------------- the authors' files


class Authors(NamedTuple):
    gross: pd.DataFrame
    net: pd.DataFrame  # after bid-ask spreads

    @property
    def cost(self) -> pd.Series:
        """What the spread between the last and the first portfolio pays per month."""
        return spread(self.gross) - spread(self.net)


@lru_cache(maxsize=4)
def authors(study, which: str) -> Authors:
    """Their portfolios of 'All' or of 'Developed' currencies; ordinary returns."""
    found = [sheet(study, PORTFOLIOS, f"{which} currencies{kind}") for kind in ("", " (net)")]
    return Authors(*(f[[c for c in f.columns if str(c).startswith("Portfolio")]].dropna() for f in found))


def volatility_news(study) -> pd.Series:
    """Change of the log of their stock market volatility: daily returns of the month, average over countries."""
    return np.log(sheet(study, PORTFOLIOS, "All currencies")["Aggregate Equity Volatility"]).diff()


def us_volatility_news(study) -> pd.Series:
    """The same for US stocks alone, from Kenneth French's daily market return."""
    daily = study.visible(library.french("F-F_Research_Data_Factors_daily"))
    total = daily["Mkt-RF"] + daily["RF"]
    return np.log(total.groupby(total.index + pd.offsets.MonthEnd(0)).std()).diff()


def nearest(cost: pd.Series, dates: pd.DatetimeIndex, months: int) -> pd.Series:
    """The cost of the same month; outside the file, the average of its first or last ``months``."""
    out = cost.reindex(dates)
    out[dates < cost.index[0]] = cost.iloc[:months].mean()
    out[dates > cost.index[-1]] = cost.iloc[-months:].mean()
    return out


# ------------------------------------------------------------------- estimates


def share_test(kept: np.ndarray, gap: np.ndarray) -> Optional[Test]:
    """Return over interest gap in percent; None when there was no gap on average."""
    return stats.ratio_test(kept, gap).scaled(100.0) if gap.mean() > 0 else None


def loss_test(returns: np.ndarray, news: np.ndarray, dollar: np.ndarray) -> Test:
    """Minus the slope on ``news`` in a regression that also holds the average currency, as in Table XIII."""
    return stats.regression(returns, np.column_stack([news, dollar]))[1].scaled(-1.0)


def on_dates(id: str, table: pd.DataFrame, test) -> Effect:
    """An effect computed from the columns of ``table`` in the months of a window."""
    table = table.dropna()
    values = table.to_numpy()
    return Effect(id, pd.DatetimeIndex(table.index), lambda mask: test(*values[mask].T))


def with_risk(effect: Effect) -> Effect:
    """Add the Sharpe ratio, the deviation and the worst month of a return in percent per year."""

    def details(mask: np.ndarray) -> Dict[str, float]:
        x = effect.series[mask]
        return {"sharpe": stats.sharpe(x / 12.0, 12.0), "deviation": float(x.std(ddof=1) / math.sqrt(12.0)),
                "worst_month": float(x.min() / 12.0)}

    return replace(effect, details=details)


def risk_table(study, news: pd.Series) -> pd.DataFrame:
    """What the loss needs: the spread after costs, news about volatility and the average currency, in percent."""
    net = authors(study, "All").net
    return pd.DataFrame({"return": 100.0 * spread(net), "news": news.reindex(net.index), "dollar": 100.0 * net.mean(axis=1)})


def effects(study) -> List[Effect]:
    every, developed = authors(study, "All"), authors(study, "Developed")
    net, single = spread(every.net), single_currencies(study)
    kept = pd.DataFrame({"return": spread(single.gap) - spread(single.fall), "gap": spread(single.gap)})
    by_rate = spread(policy_rates(study).level)
    cost = nearest(developed.cost, by_rate.index, study.design["costs"]["nearest_months"])
    return [
        with_risk(mean_effect("high_minus_low", net, net=net, scale=YEAR)),
        mean_effect("high_rate_side", every.gross.iloc[:, -1], scale=YEAR),
        mean_effect("low_rate_side", -every.gross.iloc[:, 0], scale=YEAR),
        on_dates("interest_kept", kept, share_test),
        on_dates("volatility_loss", risk_table(study, volatility_news(study)), loss_test),
        with_risk(mean_effect("policy_rates", by_rate, net=by_rate - cost, scale=YEAR)),
    ]


# ---------------------------------------------------------------- extra tables


def windows(study, dates: pd.DatetimeIndex, *cuts: str) -> Dict[str, np.ndarray]:
    """Consecutive periods that end at ``cuts`` and at the last month; a sealed study only sees its own sample."""
    edges = [dates[0] - pd.Timedelta(days=1), *(period(c)[1] for c in cuts), dates[-1]]
    masks = [np.asarray((dates > a) & (dates <= b)) for a, b in zip(edges, edges[1:])]
    inside = np.asarray((dates >= study.sample[0]) & (dates <= study.sample[1]))
    masks = [m for m in masks if m.any() and not (study.sealed and (m & ~inside).any())]
    return {f"{dates[m][0]:%Y-%m} to {dates[m][-1]:%Y-%m}": m for m in masks}


def table_one(study) -> pd.DataFrame:
    """Table I of the paper against the portfolios built again from single currencies, in the paper's sample."""
    single, every, paper = single_currencies(study), authors(study, "All"), study.design["table_one"]

    def with_ends(x: List[float]) -> List[float]:
        return [*x, x[-1] - x[0], sum(x) / len(x)]

    def ours(table: pd.DataFrame) -> List[float]:
        return with_ends((table[slice(*study.sample)].mean() * YEAR).tolist())

    out = {"Portfolio": ["1, lowest rates", "2", "3", "4", "5", "6, highest rates", "6 minus 1", "Average of the six"]}
    for name, key, table in (("Interest gap", "interest_gap", single.gap), ("Fall of the currency", "spot_change", single.fall),
                             ("Return in logs", "excess_return", single.gap - single.fall)):
        out |= {f"{name} % (paper)": with_ends(paper[key]), f"{name} % (ours)": ours(table)}
    return pd.DataFrame(out | {"Ordinary return %": ours(every.gross), "After costs %": ours(every.net)})


def printed_errors(study) -> pd.DataFrame:
    """The standard errors printed in Table I divide by months where an annual mean needs years."""
    months = len(authors(study, "All").net[slice(*study.sample)])
    rows = []
    for which, spreads in study.design["table_one_spreads"].items():
        for number, mean, deviation, printed in spreads:
            error = deviation / math.sqrt(months / 12.0)
            rows.append({"Currencies": which, "Spread": f"{number} minus 1", "Mean %": mean, "Deviation %": deviation,
                         "Printed error": printed, "Deviation / √months": deviation / math.sqrt(months),
                         "Deviation / √years": error, "t as printed": mean / printed, "t": mean / error})
    return pd.DataFrame(rows)


def sources_of_return(study) -> pd.DataFrame:
    """Interest gap, exchange rate, cost and what is left, in the months that both files of the authors cover."""
    single, every = single_currencies(study), authors(study, "All")
    dates = single.gap.index.intersection(every.net.index)
    gross = spread(every.gross)[dates]
    parts = {"Interest gap %": spread(single.gap), "Lost on exchange rates %": spread(single.fall), "Before costs %": gross,
             "Bid-ask spreads %": every.cost, "After costs %": spread(every.net)}
    exact = (spread(single.level)[dates] - gross).abs() < 1e-5
    rows = []
    for label, mask in windows(study, dates, study.design["windows"]["in_sample"][1], study.design["paper"]["published"]).items():
        rows.append({"Months": label} | {name: float(x[dates][mask].mean() * YEAR) for name, x in parts.items()}
                    | {"Months rebuilt to the last digit %": 100.0 * float(exact[mask].mean())})
    return pd.DataFrame(rows)


def by_volatility(study) -> pd.DataFrame:
    """Months grouped by the change of stock market volatility, thirds of the paper's sample."""
    every, news = authors(study, "All"), volatility_news(study).dropna()
    low, high = news[slice(*study.sample)].quantile([1.0 / 3.0, 2.0 / 3.0])
    groups = {"falls": news <= low, "changes little": (news > low) & (news <= high), "rises": news > high}
    rows = []
    for label, mask in windows(study, news.index, study.design["windows"]["in_sample"][1]).items():
        for name, group in groups.items():
            dates = news.index[mask & group.to_numpy()]
            net = stats.mean_test(100.0 * spread(every.net)[dates].to_numpy())
            rows.append({"Months": label, "Volatility": name, "Number": len(dates),
                         "High-rate currencies %": 100.0 * float(every.gross.iloc[:, -1][dates].mean()),
                         "Low-rate currencies %": 100.0 * float(every.gross.iloc[:, 0][dates].mean()),
                         "Spread after costs %": net.estimate, "t": net.t})
    return pd.DataFrame(rows)


def volatility_measures(study) -> pd.DataFrame:
    """The loss with the authors' volatility and with that of US stocks, which is less noisy before 1996."""
    news = {"stocks of all countries (authors)": volatility_news(study), "US stocks (French)": us_volatility_news(study)}
    both = pd.DataFrame(news).reindex(authors(study, "All").net.index).dropna()
    rows = []
    for label, mask in windows(study, both.index, study.design["windows"]["in_sample"][1]).items():
        for name in both:
            found = loss_test(*risk_table(study, both[name]).reindex(both.index)[mask].to_numpy().T)
            rows.append({"Months": label, "Volatility of": name, "Loss %": found.estimate, "t": found.t,
                         "Correlation of the two": float(both[mask].corr().iloc[0, 1])})
    return pd.DataFrame(rows)


def worst_months(study) -> pd.DataFrame:
    """The months in which the spread lost most, with what stocks did."""
    every, market = authors(study, "All"), study.visible(library.french("F-F_Research_Data_Factors"))
    frame = 100.0 * pd.DataFrame({
        "High-rate currencies %": every.gross.iloc[:, -1], "Low-rate currencies %": every.gross.iloc[:, 0],
        "Spread after costs %": spread(every.net), "US stocks %": (market["Mkt-RF"] + market["RF"]).reindex(every.net.index),
    })
    worst = frame.nsmallest(8, "Spread after costs %")
    worst.insert(0, "Month", worst.index.strftime("%Y-%m"))
    return worst


def by_currency(study) -> pd.DataFrame:
    """How much every currency adds to the spread before costs, in logs; the column adds up to the spread."""
    single = single_currencies(study)
    out = {}
    for label, mask in windows(study, single.gap.index, study.design["windows"]["in_sample"][1]).items():
        held, returns = single.held[mask], single.returns[mask]
        high, low = held == single.gap.shape[1] - 1, held == 0
        weights = high.div(high.sum(axis=1), axis=0) - low.div(low.sum(axis=1), axis=0)
        out |= {f"Adds {label} %": (weights * returns.fillna(0.0)).mean() * YEAR, f"Months high {label}": high.sum(),
                f"Months low {label}": low.sum()}
    table = pd.DataFrame(out).rename_axis("Currency").reset_index()
    return table.sort_values(table.columns[1], ascending=False)


def policy_rate_years(study) -> pd.DataFrame:
    """The version with central bank rates before, inside and after the paper's sample and after the authors' file."""
    rates, developed = policy_rates(study), authors(study, "Developed")
    returns, gap, theirs = spread(rates.level), spread(rates.gap), spread(developed.gross)
    net = returns - nearest(developed.cost, returns.index, study.design["costs"]["nearest_months"])
    before = str((study.sample[0] - pd.Timedelta(days=1)).to_period("M"))
    cuts = dict.fromkeys((before, study.design["windows"]["in_sample"][1], str(theirs.index[-1].to_period("M"))))
    rows = []
    for label, mask in windows(study, returns.index, *cuts).items():
        gross, after = (stats.mean_test(YEAR * x[mask].to_numpy()) for x in (returns, net))
        both = pd.concat([returns[mask], theirs], axis=1, join="inner")
        rows.append({"Months": label, "Interest gap %": float(gap[mask].mean() * YEAR), "Return before costs %": gross.estimate,
                     "t": gross.t, "After costs %": after.estimate, "t after costs": after.t,
                     "Correlation with the authors' portfolios": float(both.corr().iloc[0, 1]) if len(both) > 12 else None})
    return pd.DataFrame(rows)


def tables(study) -> Dict[str, pd.DataFrame]:
    makers = (table_one, printed_errors, sources_of_return, by_volatility, volatility_measures, worst_months, by_currency,
              policy_rate_years)
    return {make.__name__: make(study) for make in makers}
