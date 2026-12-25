"""
Chen, Chen, Hsin and Lee (2014): buy what did well in revenue, earnings and price, sell what did badly.

The portfolios are those of Chen and Zimmermann (Open Source Asset Pricing). They sort on one signal at a time, so the three strategies
are held side by side instead of in the few stocks that pass all three sorts.
"""

from functools import lru_cache
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from paperlab import library, stats
from paperlab.study import Effect, mean_effect

LEGS = {"revenue": "RevenueSurprise", "earnings": "EarningsSurprise", "price": "Mom6m"}
FILE = "Portfolios/Full Sets Alt/PredictorAltPorts_{name}.parquet"
VERSIONS = {  # the last three have tenths for earnings and price, fifths for revenue
    "fifths, every stock counts the same, as in the paper": "QuintilesEW", "fifths, weighted by size": "QuintilesVW",
    "tenths, only stocks above 5 dollars": "LiqScreen_Price_gt_5", "tenths, without the smallest fifth of the NYSE": "LiqScreen_ME_gt_NYSE20pct",
    "tenths, only the NYSE": "LiqScreen_NYSEonly",
}
HELD = {months: f"HoldPer_{months}" for months in (1, 3, 6, 12)}  # tenths for earnings and price here too


@lru_cache(maxsize=16)
def spreads(study, name: str, limits: Tuple) -> pd.DataFrame:
    """Best minus worst portfolio of each signal, one column per signal, in the months in which all three exist."""
    ports = library.openap(FILE.format(name=name))
    ports = ports[ports["signalname"].isin(LEGS.values()) & (ports["port"] != "LS")]
    table = ports.pivot_table(index=pd.to_datetime(ports["date"]) + pd.offsets.MonthEnd(0), columns=["signalname", "port"], values="ret") / 100.0
    table = study.visible(table)
    out = {leg: table[signal][table[signal].columns.max()] - table[signal][table[signal].columns.min()] for leg, signal in LEGS.items()}
    return pd.DataFrame(out).dropna().loc[study.design["windows"]["in_sample"][0]:]


def beyond(y: pd.Series, others: pd.DataFrame) -> Effect:
    """The part of a strategy that no fixed mix of the others earns: the intercept of a regression over months."""
    return Effect("revenue_adds", y.index, lambda mask: stats.regression(100.0 * y[mask], 100.0 * others[mask].to_numpy())[0])


def effects(study):
    alike, by_size = (spreads(study, name, study.limits) for name in ("QuintilesEW", "QuintilesVW"))
    cost = pd.Series(study.design["costs"]["pct_month"])[list(LEGS)].mean() / 100.0  # a third of the capital in each
    big = by_size.mean(axis=1)
    return [
        mean_effect("three", alike.mean(axis=1)),
        *(mean_effect(leg, alike[leg]) for leg in LEGS),
        beyond(alike["revenue"], alike[["earnings", "price"]]),
        mean_effect("by_size", big, net=big - cost),
    ]


# ---------------------------------------------------------------------- the tables


def parts(published: Dict[str, Dict]) -> pd.DataFrame:
    """The crossed strategies of the paper between two sums of its own numbers: signals held apart, and single strategies."""
    return pd.DataFrame([{"Signals": name, "Parts held apart, sum %": sum(apart.values()), "Crossed, in the paper %": published["crossed"][name],
                          "Single strategies, sum %": sum(published["alone"][leg] for leg in apart)} for name, apart in published["apart"].items()])


def together(published: Dict[str, Dict]) -> pd.DataFrame:
    """Does a signal earn more when another one agrees? Numbers of the paper."""
    return pd.DataFrame([{"Strategy, by the other signal": name, "Other signal worst %": worst, "Other signal best %": best, "Difference": best - worst}
                         for name, (worst, best) in published["together"].items()])


def line(own: pd.DataFrame) -> dict:
    whole = stats.mean_test(100.0 * own.mean(axis=1).to_numpy())
    return {**{f"{leg.capitalize()} %": 100.0 * own[leg].mean() for leg in LEGS}, "Three %": whole.estimate, "t": whole.t}


def tables(study):
    def both(frame: pd.DataFrame) -> dict:
        """The paper's years and, once the study is open, the later ones next to them."""
        masks = study.windows(frame.index)
        later = line(frame[masks["after_sample"]]) if "after_sample" in masks else {}
        return {**line(frame[masks["in_sample"]]), **{f"Later: {name}": value for name, value in later.items()}}

    alike, by_size = (spreads(study, name, study.limits) for name in ("QuintilesEW", "QuintilesVW"))
    periods = []
    for _, own in alike.groupby(np.clip(alike.index.year // 5 * 5, 1975, 2020)):  # the odd years at both ends join their neighbours
        big = 100.0 * by_size.reindex(own.index).mean(axis=1)
        periods.append({"Years": f"{own.index[0].year}–{own.index[-1].year}", **line(own), "By size %": big.mean()})
    apart, masks = [], study.windows(alike.index)
    for window, years in (("in_sample", "of the paper"), ("after_sample", "later")):
        for leg in LEGS if window in masks else ():
            own, others = 100.0 * alike[masks[window]], [other for other in LEGS if other != leg]
            rest, *slopes = stats.regression(own[leg], own[others].to_numpy())
            apart.append({"Years": years, "Strategy": leg, "Alone %": own[leg].mean(), "Beyond the other two %": rest.estimate, "t": rest.t,
                          **{f"Slope on {other}": slope.estimate for other, slope in zip(others, slopes)}})
    return {
        "parts": parts(study.design["published"]), "together": together(study.design["published"]),
        "versions": pd.DataFrame([{"Stocks": name, **both(spreads(study, file, study.limits))} for name, file in VERSIONS.items()]),
        "holding": pd.DataFrame([{"Renewed every, months": months, **both(spreads(study, file, study.limits))} for months, file in HELD.items()]),
        "periods": pd.DataFrame(periods), "apart": pd.DataFrame(apart),
    }
