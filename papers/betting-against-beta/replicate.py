"""
Frazzini and Pedersen (2014): buy low-beta stocks with borrowed money and sell high-beta stocks short.

The factor itself is the one that the authors publish. The same bet is also rebuilt from Kenneth
French's portfolios sorted on beta, which shows its two sides and what is left in large companies.
"""

from dataclasses import replace
from typing import Dict, List, NamedTuple, Optional

import numpy as np
import pandas as pd

from paperlab import library, stats
from paperlab.stats import Test
from paperlab.study import Effect, mean_effect

UPDATE = ("Betting-Against-Beta-Equity-Factors-Monthly", "BAB Factors")
ORIGINAL = ("Betting-Against-Beta-Original-Paper-Data", "BAB factors")
SORT, SIZE_SORT = "Portfolios_Formed_on_BETA", "25_Portfolios_ME_BETA_5x5"
TENTHS = ["Lo 10", *(f"Dec {i}" for i in range(2, 10)), "Hi 10"]
FIFTHS = ["Lo 20", "Qnt 2", "Qnt 3", "Qnt 4", "Hi 20"]
MARKET, FOUR, SIX = ["Mkt-RF"], ["Mkt-RF", "SMB", "HML", "Mom"], ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"]
MONTH_END = pd.offsets.MonthEnd(0)


# ------------------------------------------------------------------------ data


def authors(study, source=UPDATE) -> pd.DataFrame:
    """Monthly returns of the factors published by the authors, one column per market."""
    return study.visible(library.aqr(*source))


def factors(study, name: str = "F-F_Research_Data_Factors") -> pd.DataFrame:
    return study.visible(library.french(name).join(library.french("F-F_Momentum_Factor")))


def prior_betas(study, names: List[str], months: pd.DatetimeIndex) -> pd.DataFrame:
    """Beta of each portfolio when it was formed, at the end of June, for the twelve months from July on."""
    table = study.visible(dict(library.french_tables(SORT))["Value-Weighted Average of Prior Beta"])[names]
    return table.set_axis(table.index.year).reindex(months.year - (months.month < 7)).set_axis(months)


def ted_spread(study) -> pd.Series:
    """Last value of each month; a month without a value in its last week is left out."""
    daily = study.visible(library.fred("TEDRATE"))
    last = daily.groupby(daily.index + MONTH_END).tail(1)
    months = last.index + MONTH_END
    return last.set_axis(months)[(months - last.index).days < 7].asfreq("ME")


# --------------------------------------------------------------------- the bet


class Bet(NamedTuple):
    factor: pd.Series  # equation (17)
    low_side: pd.Series  # low-beta portfolio at the risk of the market, minus the market
    high_side: pd.Series  # the market minus the high-beta portfolio at the risk of the market; the two sides add up
    bought: pd.Series  # dollars in low-beta stocks; what is bought beyond what is sold is borrowed
    sold: pd.Series  # dollars of high-beta stocks sold short
    unlevered: pd.Series  # the low-beta portfolio minus the high-beta portfolio, dollar for dollar


def bet_against_beta(returns: pd.DataFrame, betas: pd.DataFrame, market: pd.Series, riskless: pd.Series,
                     weight_of_estimate: float) -> Bet:
    """
    Equations (15) to (17) of the paper with portfolios in the place of stocks.

    The betas, estimated before the month begins, are pulled towards one. Portfolios below the
    middle rank are bought and those above it sold, in proportion to the distance from it, and
    each side is scaled to a beta of one. ``market`` is an excess return.
    """
    whole = returns.notna().all(axis=1) & betas.notna().all(axis=1)
    returns, betas = returns[whole], weight_of_estimate * betas[whole] + 1.0 - weight_of_estimate
    market, riskless = market.reindex(returns.index), riskless.reindex(returns.index)
    rank = betas.rank(axis=1)
    distance = rank.sub(rank.mean(axis=1), axis=0)

    def side(tilt: pd.DataFrame):
        shares = tilt.clip(lower=0.0)
        shares = shares.div(shares.sum(axis=1), axis=0)
        return (shares * returns).sum(axis=1) - riskless, (shares * betas).sum(axis=1)

    (low, low_beta), (high, high_beta) = side(-distance), side(distance)
    return Bet(low / low_beta - high / high_beta, low / low_beta - market, market - high / high_beta,
               1.0 / low_beta, 1.0 / high_beta, low - high)


def rebuilt(study, returns: pd.DataFrame, betas: pd.DataFrame) -> Bet:
    known = factors(study)
    return bet_against_beta(returns, betas, known["Mkt-RF"], known["RF"], study.design["bet"]["weight_of_estimate"])


def with_tenths(study, weighting: str) -> Bet:
    """The bet with French's ten portfolios; ``weighting`` is that of the stocks inside each."""
    returns = study.visible(library.french(SORT, weighting))[TENTHS]
    return rebuilt(study, returns, prior_betas(study, TENTHS, returns.index))


def by_company_size(study) -> List[pd.Series]:
    """
    The bet inside each fifth of company size, from the smallest to the largest.

    The file has no betas, so a portfolio gets that of the same fifth of beta among all companies.
    """
    returns = study.visible(library.french(SIZE_SORT))
    betas = prior_betas(study, FIFTHS, returns.index)
    return [rebuilt(study, returns.iloc[:, i : i + 5].set_axis(FIFTHS, axis=1), betas).factor for i in range(0, 25, 5)]


def after_costs(study, bet: pd.Series, trading: float, borrowed) -> pd.Series:
    """Trading in percent per month, and the interest above the bill rate on the dollars borrowed."""
    interest = borrowed * study.design["costs"]["interest_above_bills"] / 12.0
    return bet - (trading + interest) / 100.0


# ----------------------------------------------------------------- the effects


def coefficient(id: str, y: pd.Series, x: pd.DataFrame, pick: int, sign: float, least: int) -> Effect:
    """Coefficient ``pick``, 0 for the intercept, of y in percent on x; nothing with fewer than ``least`` months."""
    table = pd.concat([y.rename("y") * 100.0, x], axis=1, join="inner").dropna()

    def estimate(mask: np.ndarray) -> Optional[Test]:
        used = table[mask]
        return stats.regression(used["y"], used[x.columns].to_numpy())[pick].scaled(sign) if len(used) >= least else None

    return Effect(id, pd.DatetimeIndex(table.index), estimate)


def effects(study):
    costs, least = study.design["costs"], study.design["bet"]["minimum_months"]
    us, abroad = (authors(study)[name].dropna() for name in ("USA", "Global Ex USA"))
    sized, ted = with_tenths(study, "value"), ted_spread(study)
    funding = pd.DataFrame({"level a month before": ted.shift(1), "change": ted.diff()})
    us_net = after_costs(study, us, costs["trading"], costs["borrowed"])
    sized_net = after_costs(study, sized.factor, costs["trading_by_size"], sized.bought - sized.sold)

    def dollars(mask: np.ndarray) -> Dict[str, float]:
        return {"dollars_bought": sized.bought[mask].mean(), "dollars_sold": sized.sold[mask].mean()}

    return [
        replace(mean_effect("factor", us, net=us_net), details=lambda mask: {"sharpe": stats.sharpe(us[mask], 12.0)}),
        coefficient("alpha", us, factors(study)[FOUR], 0, 1.0, least),
        mean_effect("abroad", abroad),
        replace(mean_effect("by_size", sized.factor, net=sized_net), details=dollars),
        mean_effect("low_beta_side", sized.low_side),
        coefficient("funding", us, funding, 2, -1.0, least),
    ]


# ------------------------------------------------------------------ the tables


def by_window(study, effect: Effect) -> Dict[str, Optional[float]]:
    """Estimate and t in the sample and after it; the latter stays empty while the study is sealed."""
    row = {}
    for window, label in (("in_sample", "In sample"), ("after_sample", "After the sample")):
        mask = study.windows(effect.dates).get(window)
        found = None if mask is None else effect.estimate(mask)
        row |= {f"{label} %": found.estimate if found else None, f"{label} t": found.t if found else None}
    return row


def side_by_side(study, group: Dict[str, pd.Series]) -> pd.DataFrame:
    """
    Several versions of one factor over the same months of the sample; the correlation is with the first.

    The plain t of the paper treats the months as independent.
    """
    same = pd.concat(group, axis=1, join="inner")[: study.sample[1]].dropna()
    market = factors(study)["Mkt-RF"].reindex(same.index)
    rows = []
    for name, returns in same.items():
        test = stats.mean_test(returns.to_numpy() * 100.0)
        rows.append({"Factor": name, "Months": f"{same.index[0]:%Y-%m} to {same.index[-1]:%Y-%m}", "Mean %": test.estimate,
                     "t": test.t, "Plain t": returns.mean() / returns.sem(),
                     "Volatility % a year": 100.0 * returns.std() * 12.0**0.5, "Sharpe ratio": stats.sharpe(returns, 12.0),
                     "US market beta": returns.cov(market) / market.var(), "Correlation": returns.corr(same.iloc[:, 0])})
    return pd.DataFrame(rows)


def vintages(study) -> pd.DataFrame:
    """The authors' original file against the update that also covers the later years."""
    old, new = authors(study, ORIGINAL), authors(study)
    both = [name for name in new.columns if f"{name} Equities" in old]
    listed = [f"{name} Equities" for name in both]
    equal_parts = old[listed].mean(axis=1, skipna=False), new[both].mean(axis=1, skipna=False)
    groups = [{"US, original file, all its months": old["U.S. Equities"]}]
    for name, (first, second) in {"US": (old["U.S. Equities"], new["USA"]),
                                  "Abroad": (old["International Equities"], new["Global Ex USA"]),
                                  "The 19 countries of the paper in equal parts": equal_parts}.items():
        groups.append({f"{name}, original file": first, f"{name}, update": second})
    return pd.concat([side_by_side(study, group) for group in groups])


def versions(study) -> pd.DataFrame:
    """The authors' US factor against the same bet rebuilt by us."""
    equal, sized = with_tenths(study, "equal"), with_tenths(study, "value")
    return side_by_side(study, {
        "Original file of the authors": authors(study, ORIGINAL)["U.S. Equities"], "Their update": authors(study)["USA"],
        "Ours, stocks weighted equally": equal.factor, "Ours, stocks weighted by size": sized.factor,
        "Ours, weighted by size, without leverage": sized.unlevered})


def alphas(study) -> pd.DataFrame:
    """What is left of the bet, since 1963, when more and more known factors are held constant."""
    known, least = factors(study, "F-F_Research_Data_5_Factors_2x3"), study.design["bet"]["minimum_months"]
    models = {"market": MARKET, "and size, value, momentum": FOUR, "and profitability, investment": SIX}
    rows = []
    for name, bet in (("As in the paper", authors(study)["USA"]), ("Weighted by size", with_tenths(study, "value").factor)):
        for held, columns in models.items():
            rows.append({"Bet": name, "Held constant": held,
                         **by_window(study, coefficient("", bet, known[columns], 0, 1.0, least))})
    return pd.DataFrame(rows)


# Table B3: average of the two tenths that make a fifth. Table B9: small and large companies in equal parts.
PAPER_BY_SIZE = (0.92, 0.68, 0.54, 0.39, 0.30, 0.51)


def sizes(study) -> pd.DataFrame:
    fifths = by_company_size(study)
    named = dict(zip(("Smallest fifth", "Second", "Third", "Fourth", "Largest fifth"), fifths))
    named["All five in equal parts"] = sum(fifths) / len(fifths)
    return pd.DataFrame([{"Companies": name, "Paper %": paper, **by_window(study, mean_effect("", returns))}
                         for (name, returns), paper in zip(named.items(), PAPER_BY_SIZE)])


def two_sides(study) -> pd.DataFrame:
    """Who gives the return away: the two sides add up to the bet weighted by size."""
    bet = with_tenths(study, "value")
    sides = {"Low-beta stocks minus the market": bet.low_side, "The market minus high-beta stocks": bet.high_side}
    return pd.DataFrame([{"Side": name, **by_window(study, mean_effect("", returns))} for name, returns in sides.items()])


def net_returns(study) -> pd.DataFrame:
    """After costs, with the average cost of fifty years and with that of the last ten of them."""
    costs, us, sized = study.design["costs"], authors(study)["USA"].dropna(), with_tenths(study, "value")
    rows = []
    for name, bet, borrowed, key in (("As in the paper", us, costs["borrowed"], "trading"),
                                     ("Weighted by size", sized.factor, sized.bought - sized.sold, "trading_by_size")):
        for years, trading in (("1968 to 2017", costs[key]), ("2008 to 2017", costs[f"{key}_last_ten_years"])):
            net = mean_effect("", after_costs(study, bet, trading, borrowed))
            rows.append({"Bet": name, "Trading cost %": trading, "Cost measured in": years, **by_window(study, net)})
    return pd.DataFrame(rows)


def falls(study, number: int = 4) -> pd.DataFrame:
    """The deepest losses of the factor, each from the month after a peak to the lowest point before the next peak."""
    us, known = authors(study)["USA"].dropna(), factors(study)
    wealth, market = (1.0 + us).cumprod(), 1.0 + known["Mkt-RF"] + known["RF"]
    peak = wealth.cummax().clip(lower=1.0)
    below = (wealth / peak - 1.0)[wealth < peak]
    rows = []
    for _, stretch in below.groupby(peak[below.index]):
        first, last = stretch.index[0], stretch.idxmin()
        rows.append({"From": f"{first:%Y-%m}", "To": f"{last:%Y-%m}", "Factor %": 100.0 * stretch.min(),
                     "Market %": 100.0 * (market[first:last].prod() - 1.0)})
    return pd.DataFrame(rows).nsmallest(number, "Factor %")


def countries(study) -> pd.DataFrame:
    """Every market of the update next to the authors' original file."""
    old, new = authors(study, ORIGINAL), authors(study)
    rows = []
    for name in (n for n in new.columns if len(n) == 3 and n != "USA"):
        paper = old.get(f"{name} Equities")
        rows.append({"Country": name, "Original file %": None if paper is None else 100.0 * paper.mean(),
                     "Correlation with it": None if paper is None else new[name].corr(paper),
                     **by_window(study, mean_effect("", new[name]))})
    return pd.DataFrame(rows)


def tables(study) -> Dict[str, pd.DataFrame]:
    return {"vintages": vintages(study), "versions": versions(study), "alphas": alphas(study), "sizes": sizes(study),
            "two_sides": two_sides(study), "net_returns": net_returns(study), "falls": falls(study),
            "countries": countries(study)}
