"""
De Bondt and Thaler (1985): buy the stocks that lost most over years, sell those that gained most.

The paper adds up 36 monthly returns after each of 16 sorts. We hold the same bet every month and test the mean of its
monthly returns, which do not overlap. The table ``paper_test`` repeats the paper's own arithmetic.
"""

import math
from functools import lru_cache
from typing import Dict, List, NamedTuple

import numpy as np
import pandas as pd

from paperlab import library, stats
from paperlab.sources import fetch
from paperlab.study import Effect, mean_effect

TENTHS, BY_SIZE = "10_Portfolios_Prior_60_13", "25_Portfolios_ME_Prior_60_13"
ALL_STOCKS = "Portfolios/Full Sets OP/PredictorPortsFull.parquet"
NYSE_ONLY = "Portfolios/Full Sets Alt/PredictorAltPorts_LiqScreen_NYSEonly.parquet"
TENTHS_OF_ALL = "Portfolios/Full Sets Alt/PredictorAltPorts_DecilesEW.parquet"
ABOVE_FIVE = "Portfolios/Full Sets Alt/PredictorAltPorts_LiqScreen_Price_gt_5.parquet"
COSTS = "https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/2020.07/PortCosts/allportretdecvwcost.parquet"
FIFTHS = ("Smallest fifth", "2nd", "3rd", "4th", "Largest fifth")
HOLDING = 36  # months of a test period of the paper


class Bet(NamedTuple):
    """Losers, winners and the average of all stocks, each stock with the same weight."""

    losers: pd.Series
    winners: pd.Series
    average: pd.Series

    @property
    def spread(self) -> pd.Series:
        return (self.losers - self.winners).dropna()


# ------------------------------------------------------------------- the data


def average_stock(returns: pd.DataFrame, stocks: pd.DataFrame) -> pd.Series:
    """The market index of the paper: all stocks weighted equally, from portfolios and their numbers of stocks."""
    stocks = stocks.where(returns.notna())
    return (returns * stocks).sum(axis=1, min_count=1) / stocks.sum(axis=1, min_count=1)


@lru_cache(maxsize=None)
def reversal(study) -> Bet:
    """Tenths of months t-60 to t-13, cut at NYSE stocks and filled with stocks of all exchanges."""
    returns = study.visible(library.french(TENTHS, "equal"))
    stocks = study.visible(next(f for title, f in library.french_tables(TENTHS) if title.startswith("Number of Firms")))
    return Bet(returns["Lo PRIOR"], returns["Hi PRIOR"], average_stock(returns, stocks))


def by_size(study) -> pd.Series:
    returns = study.visible(library.french(TENTHS, "value"))
    return (returns["Lo PRIOR"] - returns["Hi PRIOR"]).dropna()


def inside_fifth(study, k: int) -> pd.Series:
    """The bet with fifths of past returns inside one fifth of company size."""
    returns = study.visible(library.french(BY_SIZE, "equal"))
    return (returns.iloc[:, 5 * k] - returns.iloc[:, 5 * k + 4]).dropna()


def three_years(study, path: str) -> pd.Series:
    """Fifths, or tenths in one file, of months t-36 to t-13 by Chen and Zimmermann; they buy the last portfolio, the losers."""
    rows = library.openap(path)
    rows = rows[(rows["signalname"] == "LRreversal") & (rows["port"] != "LS")]
    rows = rows.assign(date=pd.to_datetime(rows["date"]) + pd.offsets.MonthEnd(0))
    table = study.visible(rows.pivot(index="date", columns="port", values="ret")) / 100.0
    return (table[max(table.columns)] - table[min(table.columns)]).dropna()


# ---------------------------------------------------------------- the effects


def effects(study) -> List[Effect]:
    bet, weighted = reversal(study), by_size(study)
    spread, losers, winners = bet.spread, bet.losers - bet.average, bet.average - bet.winners
    return [
        mean_effect("losers_minus_winners", spread),
        mean_effect("january_losers", losers[losers.index.month == 1]),
        mean_effect("outside_january", spread[spread.index.month != 1]),
        mean_effect("losers_side", losers),
        mean_effect("winners_side", winners),
        mean_effect("weighted_by_size", weighted, net=weighted - study.design["costs"]["pct_month"] / 100.0),
    ]


# ------------------------------------------------------------------ the tables


def spans(study, last: pd.Timestamp) -> Dict[str, slice]:
    """The paper's test periods and, once the study is open, all months after them."""
    out = {"Sample": slice(*study.sample)}
    if last > study.sample[1]:
        out["Later"] = slice(study.sample[1] + pd.Timedelta(days=1), last)
    return out


def percent(returns: pd.Series) -> stats.Test:
    return stats.mean_test(returns.to_numpy() * 100.0)


def by_season(study, bets: Dict[str, pd.Series], names: str) -> pd.DataFrame:
    """One row per bet on the months that all of them have: every month, January alone, the other months."""
    last, rows = min(bet.index[-1] for bet in bets.values()), []
    for name, bet in bets.items():
        row = {names: name}
        for label, span in spans(study, last).items():
            months = bet[span]
            january = months.index.month == 1
            test = percent(months)
            row.update({f"{label} %": test.estimate, f"{label} t": test.t, f"{label}, January %": percent(months[january]).estimate,
                        f"{label}, other months %": percent(months[~january]).estimate})
        rows.append(row)
    return pd.DataFrame(rows)


def constructions(study) -> pd.DataFrame:
    """Which stocks are in the sort explains the distance to the paper."""
    table = by_season(study, {
        "NYSE stocks only, 3 years, fifths": three_years(study, NYSE_ONLY),
        "All exchanges, 3 years, fifths": three_years(study, ALL_STOCKS),
        "… only shares above 5 dollars": three_years(study, ABOVE_FIVE),
        "All exchanges, 3 years, tenths": three_years(study, TENTHS_OF_ALL),
        "All exchanges, 5 years, tenths (main effect)": reversal(study).spread,
        "… weighted by size": by_size(study),
    }, "Sort")
    main, seen = study.effects[study.main], {int(k): v for k, v in study.design["published"]["difference"].items()}
    januaries = seen[1] + (seen[13] - seen[12]) + (seen[25] - seen[24])
    paper = {"Sort": "Paper: NYSE, 3 years, 35 stocks", "Sample %": seen[36] / HOLDING, "Sample t": main["published_t"],
             "Sample, January %": januaries / 3.0, "Sample, other months %": (seen[36] - januaries) / (HOLDING - 3)}
    return pd.concat([pd.DataFrame([paper]).reindex(columns=table.columns).astype(table.dtypes), table], ignore_index=True)


def seasons(study) -> pd.DataFrame:
    """Which side earns it, and when."""
    bet, rows = reversal(study), []
    sides = {"Losers against the average stock": bet.losers - bet.average, "Average stock against the winners": bet.average - bet.winners}
    for side, returns in sides.items():
        for months in ("January", "February to September", "October to December"):
            number = returns.index.month
            chosen = {"January": number == 1, "October to December": number >= 10}.get(months, (number > 1) & (number < 10))
            row = {"Side": side, "Months": months}
            for label, span in spans(study, returns.index[-1]).items():
                test = percent(returns[chosen][span])
                row.update({f"{label} %": test.estimate, f"{label} t": test.t})
            rows.append(row)
    return pd.DataFrame(rows)


def pooled_t(losers: np.ndarray, winners: np.ndarray) -> float:
    """The statistic of step 4, p. 798: two samples of equal size, as if losers and winners were unrelated."""
    pooled = (losers.var(ddof=1) + winners.var(ddof=1)) / 2.0
    return float((losers.mean() - winners.mean()) / math.sqrt(2.0 * pooled / len(losers)))


def paper_test(study) -> pd.DataFrame:
    """The paper's arithmetic on our portfolios: sums of 36 monthly returns against the average stock."""
    main, given = study.effects[study.main], study.design["published"]
    rows = [{"Returns": "Paper", "Test periods": 16, "Losers %": given["losers"], "Winners %": given["winners"],
             "Difference %": given["losers"] - given["winners"], "t, formula of the paper": main["published_t"]}]
    bet = reversal(study)
    for label, span in spans(study, bet.spread.index[-1]).items():
        excess = pd.DataFrame({"losers": bet.losers - bet.average, "winners": bet.winners - bet.average}).dropna()[span] * 100.0
        periods = len(excess) // HOLDING
        sums = excess.iloc[: periods * HOLDING].to_numpy().reshape(periods, HOLDING, 2).sum(axis=1)
        gap = sums[:, 0] - sums[:, 1]
        rows.append({"Returns": f"Ours, {label.lower()}", "Test periods": periods, "Losers %": sums[:, 0].mean(), "Winners %": sums[:, 1].mean(),
                     "Difference %": gap.mean(), "t, formula of the paper": pooled_t(sums[:, 0], sums[:, 1]),
                     "t, monthly returns": percent(bet.spread[span]).t, "Periods above zero": int((gap > 0).sum())})
    return pd.DataFrame(rows)


def factors(study) -> pd.DataFrame:
    """What the market, size and value of Fama and French (1993) leave of the bet."""
    given, rows = study.visible(library.french("F-F_Research_Data_Factors")), []
    for name, bet in {"Equal weights": reversal(study).spread, "Weighted by size": by_size(study)}.items():
        joined = pd.concat([bet.rename("bet"), given[["Mkt-RF", "SMB", "HML"]]], axis=1, join="inner").dropna()
        for label, span in spans(study, joined.index[-1]).items():
            months = joined[span] * 100.0
            left, *slopes = stats.regression(months["bet"], months[["Mkt-RF", "SMB", "HML"]])
            rows.append({"Bet": name, "Months": label, "Average %": months["bet"].mean(), "Left %": left.estimate, "Left t": left.t,
                         **{f"Slope on {n}": s.estimate for n, s in zip(("the market", "size", "value"), slopes)}})
    return pd.DataFrame(rows)


def costs(study) -> pd.DataFrame:
    """Tenths of months t-36 to t-13 weighted by size, with the effective spreads of Chen and Velikov (2023), which end in 2017."""
    table = pd.read_parquet(fetch(COSTS), filters=[("signalname", "==", "Mom36m")])
    table = table.assign(date=pd.to_datetime(table["date"]) + pd.offsets.MonthEnd(0))
    table = study.visible(table.pivot(index="date", columns="port", values=["ret", "cost"]))
    first, last = min(table["ret"].columns), max(table["ret"].columns)
    cost = (table["cost"][first] + table["cost"][last]).dropna()
    spread = (table["ret"][last] - table["ret"][first]).reindex(cost.index)
    return pd.DataFrame([{"Months": label, "From": f"{cost[span].index[0]:%Y-%m}", "To": f"{cost[span].index[-1]:%Y-%m}",
                          "Earned %": spread[span].mean(), "Cost %": cost[span].mean(), "Cost assumed %": study.design["costs"]["pct_month"]}
                         for label, span in spans(study, cost.index[-1]).items()])


def tables(study) -> Dict[str, pd.DataFrame]:
    return {
        "constructions": constructions(study),
        "seasons": seasons(study),
        "sizes": by_season(study, {name: inside_fifth(study, k) for k, name in enumerate(FIFTHS)}, "Companies"),
        "paper_test": paper_test(study),
        "factors": factors(study),
        "costs": costs(study),
    }
