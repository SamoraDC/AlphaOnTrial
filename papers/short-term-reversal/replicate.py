"""
Jegadeesh (1990): buy the tenth of stocks that fell most last month, sell the tenth that rose most.

Every estimate is the paper's: the intercept of equation (3), what a return leaves over once the return of the
average stock is taken out. Returns are decimals until they reach a regression, which works in percent per month.
"""

from functools import lru_cache
from typing import Dict, List, NamedTuple, Optional, Tuple

import pandas as pd

from paperlab import library, stats
from paperlab.sources import cached, fetch
from paperlab.stats import Test
from paperlab.study import Effect, period

TENTHS, BY_SIZE = "10_Portfolios_Prior_1_0", "25_Portfolios_ME_Prior_1_0"
ALL_STOCKS = "Portfolios/Full Sets OP/PredictorPortsFull.parquet"
NYSE_ONLY = "Portfolios/Full Sets Alt/PredictorAltPorts_LiqScreen_NYSEonly.parquet"
COSTS = "https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/2020.07/PortCosts/{file}.parquet"
MONTH_END = pd.offsets.MonthEnd(0)


class Bet(NamedTuple):
    """Two portfolios and the market they are measured against, all in excess of the riskless rate."""

    bought: pd.Series
    sold: pd.Series
    market: pd.Series

    @property
    def spread(self) -> pd.Series:
        return self.bought - self.sold


# ------------------------------------------------------------------- the data


def riskless(study) -> pd.Series:
    return study.visible(library.french("F-F_Research_Data_Factors")["RF"])


def average_stock(returns: pd.DataFrame, stocks: pd.DataFrame) -> pd.Series:
    """Return of all stocks weighted equally, from equally weighted portfolios and their numbers of stocks."""
    stocks = stocks.where(returns.notna())
    return (returns * stocks).sum(axis=1) / stocks.sum(axis=1)


@lru_cache(maxsize=None)
def french(study, name: str) -> Dict[str, pd.DataFrame]:
    """Returns weighted equally and by size, and the number of stocks, of one file of portfolios."""
    tables = library.french_tables(name)
    stocks = next(frame for title, frame in tables if title.startswith("Number of Firms"))
    return {"equal": study.visible(library.french(name, "equal")), "value": study.visible(library.french(name, "value")),
            "stocks": study.visible(stocks)}


def reversal(study, weighting: str = "equal") -> Bet:
    """Losers and winners of the month before, tenths cut at NYSE stocks."""
    data, rate = french(study, TENTHS), riskless(study)
    returns = data[weighting]
    if weighting == "equal":
        market = average_stock(returns, data["stocks"]) - rate
    else:
        market = study.visible(library.french("F-F_Research_Data_Factors")["Mkt-RF"])
    return Bet(returns["Lo PRIOR"] - rate, returns["Hi PRIOR"] - rate, market)


@lru_cache(maxsize=None)
def replication(study, path: str, signal: str) -> Bet:
    """One sort of Chen and Zimmermann; the last tenth is the one the paper of the signal buys."""
    rows = library.openap(path)
    rows = rows[(rows["signalname"] == signal) & (rows["port"] != "LS")]
    rows = rows.assign(date=pd.to_datetime(rows["date"]) + MONTH_END)
    table = study.visible(rows.pivot(index="date", columns="port", values=["ret", "Nlong"]))
    returns, rate = table["ret"] / 100.0, riskless(study)
    return Bet(returns["10"] - rate, returns["01"] - rate, average_stock(returns, table["Nlong"]) - rate)


def held(daily: pd.DataFrame, first: int = 1, last: int = 31) -> Tuple[pd.DataFrame, pd.Series]:
    """Monthly return from holding only on trading days ``first`` to ``last``, and the share of the month that is."""
    month = daily.index + MONTH_END
    day = pd.Series(1, daily.index).groupby(month).cumsum()
    inside = ((day >= first) & (day <= last)).to_numpy()
    returns = (1.0 + daily[inside]).groupby(month[inside]).prod(min_count=1) - 1.0
    return returns, pd.Series(inside, month).groupby(level=0).mean().reindex(returns.index)


def reversal_on_days(study, first: int = 1, last: int = 31) -> Bet:
    """The same bet, owned only on some trading days of the month. All exchanges, tenths of all stocks."""
    daily = study.visible(cached("short-term-reversal-daily", study.module("reduce").daily_tenths, keep_raw=False))
    returns, share = held(daily, first, last)
    rate = riskless(study).reindex(returns.index) * share
    return Bet(returns["10"] - rate, returns["01"] - rate, returns.mean(axis=1) - rate)


# ---------------------------------------------------------------- the estimate


def intercept(returns: pd.Series, market: pd.Series) -> Test:
    """Equation (3) of the paper on the months both have."""
    y, x = returns.dropna().align(market.dropna(), join="inner")
    return stats.regression(y * 100.0, x.to_frame() * 100.0)[0]


def abnormal(study, id: str, returns: pd.Series, market: pd.Series, cost: Optional[float] = None) -> Effect:
    """Equation (3) in any window. The search for a break uses the slope of the paper's own years."""
    returns, market = returns.dropna().align(market.dropna(), join="inner")
    own = slice(*study.sample)
    slope = stats.regression(returns[own], market[own].to_frame())[1].estimate
    return Effect(id, pd.DatetimeIndex(returns.index), lambda mask: intercept(returns[mask], market[mask]),
                  None if cost is None else lambda mask: intercept(returns[mask] - cost, market[mask]),
                  details=lambda mask: {"plain_average": float(returns[mask].mean() * 100.0)},
                  series=((returns - slope * market) * 100.0).to_numpy())


def effects(study) -> List[Effect]:
    bet, by_size = reversal(study), reversal(study, "value")
    later, first = reversal_on_days(study, first=2), period(study.design["periods"]["daily_from"])[0]
    season = replication(study, ALL_STOCKS, "MomSeasonShort")
    return [
        abnormal(study, "reversal", bet.spread, bet.market),
        abnormal(study, "one_day_later", later.spread[first:], later.market[first:]),
        abnormal(study, "losers_side", bet.bought, bet.market),
        abnormal(study, "winners_side", -bet.sold, -bet.market),
        abnormal(study, "weighted_by_size", by_size.spread, by_size.market, cost=study.design["costs"]["pct_month"] / 100.0),
        abnormal(study, "same_month_last_year", season.spread, season.market),
    ]


# ------------------------------------------------------------------ the tables


def spans(study, last: pd.Timestamp) -> List[Tuple[str, slice]]:
    """The periods of the design with at least five years up to ``last``, and their names."""
    out = []
    for name, together in (("inside", "Sample"), ("later", "Later")):
        parts = [(period(a)[0], min(period(b)[1], last)) for a, b in study.design["periods"][name]]
        parts = [(a, b) for a, b in parts if (b - a).days >= 5 * 365]
        out += [(f"{a.year}–{b.year}", slice(a, b)) for a, b in parts]
        if parts:
            out.append((together, slice(parts[0][0], parts[-1][1])))
    return out


def by_period(study, bets: Dict[str, Bet], names: str) -> pd.DataFrame:
    """One row per bet, the intercept and its t in every period, on the months that all bets have."""
    last, rows = min(bet.spread.last_valid_index() for bet in bets.values()), []
    for name, bet in bets.items():
        row = {names: name}
        for label, span in spans(study, last):
            test = intercept(bet.spread[span], bet.market)
            row.update({f"{label} %": test.estimate, f"{label} t": test.t})
        rows.append(row)
    return pd.DataFrame(rows)


def constructions(study) -> pd.DataFrame:
    """Which stocks are in the sort explains the distance to the paper."""
    table = by_period(study, {
        "NYSE stocks only": replication(study, NYSE_ONLY, "STreversal"),
        "All exchanges, tenths cut at NYSE stocks (main effect)": reversal(study),
        "All exchanges, tenths of all stocks": replication(study, ALL_STOCKS, "STreversal"),
    }, "Stocks")
    main, since = study.effects[study.main], study.design["published"]["since_1963"]
    paper = {"Stocks": "Paper", "1963–1987 %": since[0], "1963–1987 t": since[1],
             "Sample %": main["published"], "Sample t": main["published_t"]}
    return pd.concat([pd.DataFrame([paper]).reindex(columns=table.columns).astype(table.dtypes), table], ignore_index=True)


DAYS = {"First": (1, 1), "2nd to 5th": (2, 5), "6th to 10th": (6, 10), "11th to last": (11, 31), "Whole month": (1, 31)}
FIFTHS = ("Smallest fifth", "2nd", "3rd", "4th", "Largest fifth")


def sizes(study) -> Dict[str, Bet]:
    """The bet inside each fifth of company size, fifths cut at NYSE stocks."""
    returns, rate, market = french(study, BY_SIZE)["equal"], riskless(study), reversal(study).market
    return {name: Bet(returns.iloc[:, 5 * k] - rate, returns.iloc[:, 5 * k + 4] - rate, market)
            for k, name in enumerate(FIFTHS)}


def volatility(study) -> pd.DataFrame:
    """Months ranked by how much the market moved from day to day in the month before, known when the bet starts."""
    daily = study.visible(library.french("F-F_Research_Data_Factors_daily")["Mkt-RF"])
    moved = daily.groupby(daily.index + MONTH_END).std()
    moved.index = moved.index + pd.offsets.MonthEnd(1)
    rows = [{"Month before": name} for name in ("Calm", "Middle", "Turbulent")]
    for prefix, bet in (("", reversal(study)), ("By size: ", reversal(study, "value"))):
        for label, span in spans(study, bet.spread.last_valid_index()):
            if label not in ("Sample", "Later"):
                continue
            level = moved.reindex(bet.spread[span].dropna().index)
            for k, row in enumerate(rows):
                months = level.index[pd.qcut(level, 3, labels=False) == k]
                test = intercept(bet.spread[months], bet.market)
                row.update({f"{prefix}{label} %": test.estimate, f"{prefix}{label} t": test.t})
    return pd.DataFrame(rows)


def costs(study) -> pd.DataFrame:
    """Plain averages with the effective spreads of Chen and Velikov for these tenths, which end in 2017."""
    rows: Dict[str, Dict[str, object]] = {}
    for prefix, file in (("", "allportretdeccost"), ("By size: ", "allportretdecvwcost")):
        table = pd.read_parquet(fetch(COSTS.format(file=file)), filters=[("signalname", "==", "Mom1m")])
        table = table.assign(date=pd.to_datetime(table["date"]) + MONTH_END).pivot(index="date", columns="port",
                                                                                  values=["ret", "cost"])
        table = study.visible(table)
        gross, cost = table["ret"]["10"] - table["ret"]["1"], table["cost"]["10"] + table["cost"]["1"]
        for label, span in spans(study, (gross - cost).last_valid_index()):
            row = rows.setdefault(label, {"Years": label})
            row.update({f"{prefix}earned %": gross[span].mean(), f"{prefix}cost %": cost[span].mean(),
                        f"{prefix}left %": (gross - cost)[span].mean()})
    return pd.DataFrame(rows.values())


def tables(study) -> Dict[str, pd.DataFrame]:
    return {
        "constructions": constructions(study),
        "days": by_period(study, {name: reversal_on_days(study, *days) for name, days in DAYS.items()}, "Trading days"),
        "sizes": by_period(study, sizes(study), "Companies"),
        "volatility": volatility(study),
        "costs": costs(study),
    }
