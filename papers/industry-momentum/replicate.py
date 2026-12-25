"""
Moskowitz and Grinblatt (1999): buy the industries that rose most, sell those that rose least.

Two questions. Do industries keep moving in the same direction? And how much of the momentum of single stocks is the
momentum of their industries? The second needs single stocks, which are not public. So the industry strategy is compared with
ready-made portfolios: a regression splits the profit of the fifths of all stocks by past return (Mom6m of Chen and Zimmermann)
into what the industry strategy explains and a rest, and a regression on the market, size, value and momentum factors of
French shows what is left of the industry strategy. IndMom, their sort of stocks by the past return of the industry, skips a
month, where the paper itself finds no industry momentum over the next month; it is only in a table.
"""

from functools import lru_cache
from typing import NamedTuple, Tuple

import numpy as np
import pandas as pd

from paperlab import library, stats
from paperlab.stats import Test
from paperlab.study import Effect, mean_effect

SORTS = "Portfolios/Full Sets Alt/PredictorAltPorts_{name}.parquet"
STOCKS, INDUSTRIES = "Mom6m", "IndMom"
FACTORS = ["Mkt-RF", "SMB", "HML", "Mom"]
VERSIONS = {  # the last has tenths of single stocks and thirds by industry, new in January and July
    "fifths by size, monthly": "QuintilesVW",
    "fifths, equal weights, monthly": "QuintilesEW",
    "held six months, equal weights": "HoldPer_6",
}
DIVISIONS = (10, 12, 17, 30, 49)


class Portfolio(NamedTuple):
    returns: pd.Series
    turnover: pd.Series  # dollars bought and sold per dollar on each side


# ------------------------------------------------------------------- the strategy


def ranked(returns: np.ndarray, formation: int, names: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Weights of the best, middle and worst industries chosen at the end of each month; NaN before there is enough history."""
    months, width = returns.shape
    best, middle, worst = (np.full((months, width), np.nan) for _ in range(3))
    for s in range(formation - 1, months):
        growth = np.prod(1.0 + returns[s - formation + 1 : s + 1], axis=0)
        known = np.flatnonzero(~np.isnan(growth))
        order = known[np.argsort(-growth[known], kind="stable")]
        start = (len(order) - names) // 2  # ranks 8 to 10 of 17
        for side, chosen in ((best, order[:names]), (middle, order[start : start + names]), (worst, order[-names:])):
            side[s] = 0.0
            side[s, chosen] = 1.0 / names
    return best, middle, worst


def earned(weights: np.ndarray, returns: np.ndarray) -> np.ndarray:
    """Return of each row; an industry that is not held may be missing, one that is held may not."""
    return np.where(weights == 0.0, 0.0, weights * returns).sum(axis=1)


def hold(chosen: np.ndarray, returns: pd.DataFrame, holding: int) -> Portfolio:
    """Each month one part of the money follows each of the last ``holding`` rankings, and all parts have equal size again."""
    values = returns.to_numpy()
    weights = np.full(chosen.shape, np.nan)
    for t in range(holding, len(chosen)):
        weights[t] = chosen[t - holding : t].mean(axis=0)
    gains = earned(weights, values)
    traded, before = np.full(len(chosen), np.nan), np.zeros(chosen.shape[1])
    for t in np.flatnonzero(~np.isnan(gains)):
        traded[t] = np.abs(weights[t] - before).sum()
        before = weights[t] * (1.0 + np.where(weights[t] == 0.0, 0.0, values[t])) / (1.0 + gains[t])
    return Portfolio(pd.Series(gains, returns.index).dropna(), pd.Series(traded, returns.index).dropna())


def momentum(returns: pd.DataFrame, formation: int, holding: int, names: int) -> Portfolio:
    """Best minus worst industries."""
    best, _, worst = ranked(returns.to_numpy(), formation, names)
    return hold(best - worst, returns, holding)


# ---------------------------------------------- how much of one is in the other


def explained(y: np.ndarray, x: np.ndarray) -> Test:
    """
    The part of the mean of y that a fixed holding of x earns: slope times mean of x.

    It is the mean of y minus the intercept of the regression of y on x, so its error is that of the difference of the two.
    """
    centred, n = x - x.mean(), len(x)
    slope = centred @ y / (centred @ centred)
    residual = y - y.mean() - slope * centred
    influence = slope * centred / n + x.mean() * centred * residual / (centred @ centred)
    return stats.influence_test(slope * x.mean(), influence, np.ones(n, bool), n)


@lru_cache(maxsize=8)
def sorts(study, name: str, limits: Tuple) -> pd.DataFrame:
    """Highest minus lowest portfolio of the two sorts, in percent; months in which both exist."""
    ports = library.openap(SORTS.format(name=name))
    ports = ports[ports["signalname"].isin((STOCKS, INDUSTRIES)) & (ports["port"] != "LS")]
    table = ports.pivot(index="date", columns=["signalname", "port"], values="ret")
    table.index = pd.DatetimeIndex(pd.to_datetime(table.index)) + pd.offsets.MonthEnd(0)
    table = study.visible(table.sort_index())
    return pd.DataFrame({s: table[s][max(table[s].columns)] - table[s][min(table[s].columns)] for s in (STOCKS, INDUSTRIES)}).dropna()


def industries(study, number: int) -> pd.DataFrame:
    return study.visible(library.french(f"{number}_Industry_Portfolios"))


def strategy(study) -> Portfolio:
    """The rule of the main effect."""
    return momentum(industries(study, 17), *(study.design["rule"][k] for k in ("formation", "holding", "names")))


def stocks_and_strategy(study) -> pd.DataFrame:
    """Fifths of all stocks by their own past return, weighted by size, next to the industry strategy; in percent."""
    stocks = sorts(study, "QuintilesVW", study.limits)[STOCKS]
    return pd.DataFrame({STOCKS: stocks, INDUSTRIES: strategy(study).returns * 100.0}).dropna()


def strategy_and_factors(study) -> pd.DataFrame:
    """The industry strategy next to the market, size, value and momentum factors; in percent."""
    parts = [study.visible(library.french(name)) for name in ("F-F_Research_Data_Factors", "F-F_Momentum_Factor")]
    return pd.concat([strategy(study).returns.rename(INDUSTRIES), *parts], axis=1, sort=True)[[INDUSTRIES, *FACTORS]].dropna() * 100.0


def effects(study):
    rule, cost = study.design["rule"], study.design["costs"]["pct_one_way"] / 100.0
    returns = industries(study, 17)
    best, middle, worst = ranked(returns.to_numpy(), rule["formation"], rule["names"])
    main = hold(best - worst, returns, rule["holding"])
    fast = momentum(returns, 1, 1, rule["names"])
    pair, priced = stocks_and_strategy(study), strategy_and_factors(study)
    stock, industry = pair[STOCKS].to_numpy(), pair[INDUSTRIES].to_numpy()
    held, factors = priced[INDUSTRIES].to_numpy(), priced[FACTORS].to_numpy()

    def with_costs(id: str, held: Portfolio) -> Effect:
        effect = mean_effect(id, held.returns, net=held.returns - cost * held.turnover)
        turnover = held.turnover.to_numpy()
        return Effect(effect.id, effect.dates, effect.estimate, effect.net, series=effect.series,
                      details=lambda mask: {"turnover": turnover[mask].mean(), "cost": 100.0 * cost * turnover[mask].mean()})

    return [
        with_costs("industry_momentum", main),
        mean_effect("winners_side", hold(best - middle, returns, rule["holding"]).returns),
        mean_effect("losers_side", hold(middle - worst, returns, rule["holding"]).returns),
        with_costs("one_month", fast),
        Effect("explained", pair.index, lambda mask: explained(stock[mask], industry[mask])),
        Effect("beyond_stocks", priced.index, lambda mask: stats.regression(held[mask], factors[mask])[0]),
    ]


# -------------------------------------------------------------------- the tables

NAMES = {"in_sample": "In the sample", "before_sample": "Before the sample", "after_sample": "After the sample"}
PAPER = {  # Table III, Panel A, winners minus losers: percent per month and t
    (1, 1): (1.05, 5.63), (6, 1): (0.49, 2.35), (6, 6): (0.43, 4.24), (6, 12): (0.40, 5.01),
}


def split(study) -> pd.DataFrame:
    """Stock momentum cut into what industry momentum explains and what is left, and what is left the other way round."""
    rows = []
    pairs = {"our strategy, held six months": stocks_and_strategy(study), **{v: sorts(study, name, study.limits) for v, name in VERSIONS.items()}}
    for version, pair in pairs.items():
        masks = study.windows(pair.index)
        for window in [w for w in ("in_sample", "after_sample") if w in masks]:
            stock, industry = (pair[s][masks[window]].to_numpy() for s in (STOCKS, INDUSTRIES))
            whole, part = stats.mean_test(stock), explained(stock, industry)
            rest, beyond = stats.regression(stock, industry)[0], stats.regression(industry, stock)[0]
            rows.append((version, NAMES[window], whole.estimate, whole.t, part.estimate, 100.0 * part.estimate / whole.estimate, rest.estimate,
                         rest.t, stats.mean_test(industry).estimate, beyond.estimate, beyond.t))
    return pd.DataFrame(rows, columns=["Portfolios", "Months", "Stock momentum %", "t", "Explained %", "Share explained", "Left %", "t of what is left",
                                       "Industry momentum %", "Not explained by stocks %", "t of that"])


def divisions(study) -> pd.DataFrame:
    """The same rule on other lists of industries, always with about 15% of them on each side, as 3 of 20."""
    rows, rule = [], study.design["rule"]
    for number in DIVISIONS:
        names = round(0.15 * number)
        held = momentum(industries(study, number), rule["formation"], rule["holding"], names).returns * 100.0
        for window, mask in study.windows(held.index).items():
            if window in NAMES:
                found = stats.mean_test(held[mask])
                rows.append((NAMES[window], number, names, found.estimate, found.t))
    return pd.DataFrame(rows, columns=["Months", "Industries", "On each side", "Winners minus losers %", "t"])


def by_ranking(chosen: np.ndarray, returns: np.ndarray, holding: int) -> np.ndarray:
    """Average monthly return of each ranking over its own holding period; neighbours share all months but one."""
    out = np.full(len(chosen), np.nan)
    for s in range(len(chosen) - holding):
        out[s + holding] = np.mean([earned(chosen[s : s + 1], returns[s + h : s + h + 1])[0] for h in range(1, holding + 1)])
    return out


def precision(study) -> pd.DataFrame:
    """The spread of the monthly results that the paper's t-statistics imply, against ours counted in two ways."""
    returns, rows = industries(study, 17), []
    first, last = study.sample
    for (formation, holding), (mean, t) in PAPER.items():
        best, _, worst = ranked(returns.to_numpy(), formation, study.design["rule"]["names"])
        months = hold(best - worst, returns, holding).returns[first:last] * 100.0
        rankings = pd.Series(by_ranking(best - worst, returns.to_numpy(), holding), returns.index)[first:last].dropna() * 100.0
        rows.append((formation, holding, mean, t, mean * np.sqrt(383.0) / t, months.mean(), stats.mean_test(months).t, months.std(), rankings.std()))
    return pd.DataFrame(rows, columns=["Months ranked", "Months held", "Paper %", "Paper t", "Implied spread", "Ours %", "Our t",
                                       "Our spread by month", "Our spread by ranking"])


def tables(study):
    return {"split": split(study), "precision": precision(study), "divisions": divisions(study)}
