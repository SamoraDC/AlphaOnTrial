"""Jegadeesh and Titman (1993): buy the decile of past winners, sell the decile of past losers."""

import pandas as pd

from paperlab import library, stats
from paperlab.sorts import sides
from paperlab.study import mean_effect

SORT = "10_Portfolios_Prior_12_2"


def spreads(study):
    """Stocks weighted equally, as in the paper, and by size, which is what can be traded."""
    return [sides(study.visible(library.french(SORT, weighting)), "Hi PRIOR", "Lo PRIOR") for weighting in ("equal", "value")]


def effects(study):
    equal, by_size = spreads(study)
    january = equal.spread.index.month == 1
    return [
        mean_effect("winners_minus_losers", equal.spread),
        mean_effect("outside_january", equal.spread[~january]),
        mean_effect("january_loss", -equal.spread[january]),
        mean_effect("winners_side", equal.long_side),
        mean_effect("losers_side", equal.short_side),
        mean_effect("weighted_by_size", by_size.spread, net=by_size.spread - study.design["costs"]["pct_month"] / 100.0),
    ]


CRASHES = ["2001-01", "2009-03", "2009-04", "2009-05"]


def without_crashes(study) -> pd.DataFrame:
    """How much of the later average hangs on four months, chosen after seeing them."""
    later = spreads(study)[0].spread[study.sample[1]:] * 100.0
    rest = later[~later.index.strftime("%Y-%m").isin(CRASHES)]
    rows = [(name, len(x), *stats.mean_test(x.to_numpy())[:3:2]) for name, x in
            (("All months after the sample", later), ("Without January 2001 and March to May 2009", rest))]
    return pd.DataFrame(rows, columns=["Months", "Number", "Winners minus losers %", "t"])


def tables(study):
    """The worst months: what a seller of losers has to survive."""
    deciles = study.visible(library.french(SORT, "value"))
    market = study.visible(library.french("F-F_Research_Data_Factors"))
    total = 1.0 + market["Mkt-RF"] + market["RF"]
    frame = pd.DataFrame({
        "Winners %": deciles["Hi PRIOR"], "Losers %": deciles["Lo PRIOR"],
        "Winners minus losers %": deciles["Hi PRIOR"] - deciles["Lo PRIOR"],
        "Market, 24 months before %": total.rolling(24).apply(lambda x: x.prod(), raw=True).shift(1) - 1.0,
    })
    worst = frame.nsmallest(8, "Winners minus losers %") * 100.0
    worst.insert(0, "Month", worst.index.strftime("%Y-%m"))
    return {"worst_months": worst} if study.sealed else {"worst_months": worst, "without_crashes": without_crashes(study)}
