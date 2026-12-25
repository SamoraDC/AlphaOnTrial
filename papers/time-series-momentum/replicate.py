"""
Moskowitz, Ooi and Pedersen (2012): buy what rose over the past year and sell what fell, one market at a time.

The returns of the strategy are those that the authors publish: the file of the paper until 2009 and the
update of their firm afterwards. The test of who pays is rebuilt from the weekly positions of US futures traders.
"""

import functools
import io
import math
from dataclasses import replace
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote

import numpy as np
import pandas as pd

from paperlab import library, stats
from paperlab.sources import fetch
from paperlab.stats import Test
from paperlab.study import Effect, mean_effect

TREND = (("Time-Series-Momentum-Original-Paper-Data", "TSMOM factors"), ("Time-Series-Momentum-Factors-Monthly", "TSMOM Factors"))
EVERYWHERE = (("Value-and-Momentum-Everywhere-Original-Paper-Data", "VME Factors"),
              ("Value-and-Momentum-Everywhere-Factors-Monthly", "VME Factors"))
UPDATED_NAMES = {"MOMLS_VME_COM": "MOM^CM", "MOMLS_VME_EQ": "MOM^EQ", "MOMLS_VME_FI": "MOM^FI", "MOMLS_VME_FX": "MOM^FX"}
CLASSES = {"CM": "Commodities", "EQ": "Stock indices", "FI": "Bonds", "FX": "Currencies"}
MONTH_END = pd.offsets.MonthEnd(0)

CFTC = "https://publicreporting.cftc.gov/resource/6dca-aqww.csv?$limit=50000&$order=report_date_as_yyyy_mm_dd&$select={select}&$where={where}"
GROUPS = {"Speculators": "noncomm", "Hedgers": "comm", "Small traders": "nonrept"}
# Contract of the CFTC: series of the exchange rate, and whether it counts dollars per unit of the currency.
CURRENCIES = {"090741": ("DEXCAUS", False), "092741": ("DEXSZUS", False), "096742": ("DEXUSUK", True), "097741": ("DEXJPUS", False),
              "099741": ("DEXUSEU", True), "112741": ("DEXUSNZ", True), "232741": ("DEXUSAL", True)}
BONDS = {"042601": 2, "044601": 4, "043602": 7, "020601": 20}  # duration in years that the paper gives the 2, 5, 10 and 30-year contracts
STOCKS = "138741"


# ------------------------------------------------------- the authors' returns


@functools.lru_cache(maxsize=None)  # this module is loaded anew for every run
def workbook(file: str, sheet: str) -> pd.DataFrame:
    return library.aqr(file, sheet)


def spliced(study, files) -> pd.DataFrame:
    """The file of the paper inside the sample and the update after it, under the names of the former."""
    old, new = (study.visible(workbook(*file)) for file in files)
    end = study.sample[1]
    new = new.rename(columns=UPDATED_NAMES)
    return pd.concat([old[old.index <= end], new[new.index > end]], join="inner")


def trend(study) -> pd.DataFrame:
    return spliced(study, TREND)


@functools.lru_cache(maxsize=None)
def factors(study) -> pd.DataFrame:
    """Market of the developed countries, in excess of bills, with size, value, momentum and the bill rate of the US."""
    world = study.visible(workbook("Betting-Against-Beta-Equity-Factors-Monthly", "MKT"))["Global"].rename("World")
    us = study.visible(library.french("F-F_Research_Data_Factors")).join(study.visible(library.french("F-F_Momentum_Factor")))
    return us.join(world)


def quarters(monthly: pd.DataFrame) -> pd.DataFrame:
    """Compounded returns of whole quarters, dated by their last day."""
    whole = monthly.dropna()
    parts = (1.0 + whole).groupby(whole.index + pd.offsets.QuarterEnd(0))
    return parts.prod()[parts.size() == 3] - 1.0


# ---------------------------------------------------------------------- costs


def chance_of_a_turn(months: int = 12) -> float:
    """Probability that the sum of the last ``months`` returns changes its sign within a month, for a random walk."""
    return math.acos((months - 1) / months) / math.pi


def monthly_costs(design: Dict, months: pd.DatetimeIndex) -> pd.DataFrame:
    """
    Cost of the strategy as a share of its capital, for each class of assets and for all contracts together.

    What is traded in a month, as a multiple of the position: twice the position when the trend turns, a
    tenth because volatility changes, and twice the position whenever an expiring contract is replaced.
    """
    era = np.searchsorted([pd.Period(p).end_time for p in design["periods_end"]], months)
    out = pd.DataFrame(index=months)
    for name in CLASSES:
        kind = design[name]
        position = design["calm"] * np.mean(0.40 / (np.array(kind["volatility"]) / 100.0))
        traded = 2.0 * chance_of_a_turn() + design["resized"] + 2.0 * kind["rolls_per_year"] / 12.0
        out[name] = position * traded * np.array(kind["one_way"])[era] / 100.0
    contracts = pd.Series({name: design[name]["contracts"] for name in CLASSES})
    out["TSMOM"] = out[list(CLASSES)] @ (contracts / contracts.sum())
    return out


# ------------------------------------------------------- who holds the futures


def shares(reports: pd.DataFrame, months: pd.DatetimeIndex, days_until_known: int) -> Dict[str, pd.DataFrame]:
    """Net position of each group as a share of open interest, from the last report known at each month end."""
    known = pd.to_datetime(reports["report_date_as_yyyy_mm_dd"]) + pd.Timedelta(days=days_until_known)
    interest = reports["open_interest_all"].where(reports["open_interest_all"] > 0)
    out = {}
    for group, name in GROUPS.items():
        net = (reports[f"{name}_positions_long_all"] - reports[f"{name}_positions_short_all"]) / interest
        table = pd.DataFrame({"month": known + MONTH_END, "known": known, "code": reports["code"], "net": net}).dropna()
        last = table.sort_values("known").groupby(["month", "code"])["net"].last().unstack()
        out[group] = last.reindex(months)
    return out


def reports(study) -> pd.DataFrame:
    """Weekly positions; a row counts only when it was public, which is what the seal is applied to."""
    columns = [f"{g}_positions_{side}_all" for g in GROUPS.values() for side in ("long", "short")]
    codes = ",".join(f"'{c}'" for c in (*CURRENCIES, *BONDS, STOCKS))
    select = ",".join(["report_date_as_yyyy_mm_dd", "cftc_contract_market_code as code", "open_interest_all", *columns])
    url = CFTC.format(select=quote(select, safe=","), where=quote(f"cftc_contract_market_code in({codes})", safe=",()"))
    table = pd.read_csv(io.StringIO(fetch(url).read_text()), dtype={"code": str})
    table.index = pd.to_datetime(table["report_date_as_yyyy_mm_dd"]) + pd.Timedelta(days=study.design["positions"]["days_until_known"])
    return study.visible(table.sort_index())


def last_of_month(daily: pd.DataFrame) -> pd.DataFrame:
    """Last value of each month, missing when the last week of the month has none."""
    recent = daily.sort_index().ffill(limit=5)
    last = recent.groupby(recent.index + MONTH_END).tail(1)
    months = last.index + MONTH_END
    return last.set_axis(months)[(months - last.index).days < 7].asfreq("ME")


def bond_returns(yields: pd.DataFrame, durations: Dict[str, int], bills: pd.Series) -> pd.DataFrame:
    """Monthly return of zero-coupon bonds above bills; ``yields`` in percent by whole years of maturity, at month ends."""
    out = {}
    for code, years in durations.items():
        shorter = max(years - 1, 1)
        slope = (yields[years] - yields[shorter]) / max(years - shorter, 1)
        aged = yields[years] - slope / 12.0  # one month later the bond has one month less to run
        gain = (years * yields[years].shift(1) - (years - 1.0 / 12.0) * aged) / 100.0
        out[code] = np.exp(gain) - 1.0 - bills.reindex(yields.index)
    return pd.DataFrame(out)


def contract_returns(study) -> pd.DataFrame:
    """Monthly returns of the markets behind the contracts: exchange rates without interest, bonds and stocks above bills."""
    rates = pd.concat({code: study.visible(library.fred(name)) for code, (name, _) in CURRENCIES.items()}, axis=1, sort=True)
    rates = last_of_month(rates)
    for code, (_, dollars) in CURRENCIES.items():
        rates[code] = rates[code] if dollars else 1.0 / rates[code]
    us = factors(study)
    curve = study.visible(library.fed_yields())
    curve = last_of_month(curve[[f"SVENY{n:02d}" for n in range(1, 31)]].set_axis(range(1, 31), axis=1))
    return pd.concat([rates.pct_change(fill_method=None), bond_returns(curve, BONDS, us["RF"]), us["Mkt-RF"].rename(STOCKS)], axis=1, sort=True)


def year_of(returns: pd.DataFrame) -> pd.DataFrame:
    """Return of the last twelve months, the present one included."""
    return np.expm1(np.log1p(returns).rolling(12).sum())


def in_direction(change: pd.DataFrame, past: pd.DataFrame, least: int) -> pd.Series:
    """Average over the contracts of the change of a position, counted as positive when it follows the price."""
    followed = (change * np.sign(past)).where(past.notna())
    return followed.mean(axis=1)[followed.notna().sum(axis=1) >= least]


# ----------------------------------------------------------------- the effects


def coefficient(id: str, y: pd.Series, x: pd.DataFrame, pick: int, scale: float, least: int = 36) -> Effect:
    """Coefficient ``pick``, 0 for the intercept, of y on x; nothing with fewer than ``least`` dates."""
    table = pd.concat([y.rename("y"), x], axis=1, join="inner").dropna()

    def estimate(mask: np.ndarray) -> Optional[Test]:
        used = table[mask]
        return stats.regression(used["y"], used[x.columns].to_numpy())[pick].scaled(scale) if len(used) >= least else None

    return Effect(id, pd.DatetimeIndex(table.index), estimate)


def at_ten_percent(study, returns: pd.Series) -> pd.Series:
    """Scaled to a volatility of 10% a year in the sample, always with the same factor."""
    return returns * 0.10 / (returns[study.sample[0] : study.sample[1]].std() * math.sqrt(12.0))


def plain_ols(y: pd.Series, x: pd.DataFrame, pick: int) -> Tuple[float, float]:
    """Coefficient and the t-value that treats all dates as independent and equally noisy."""
    design = np.column_stack([np.ones(len(x)), x])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    residual = y - design @ beta
    error = math.sqrt(residual @ residual / (len(y) - design.shape[1]) * np.linalg.inv(design.T @ design)[pick, pick])
    return beta[pick], beta[pick] / error


def beyond_relative(study, id: str, ours: str, theirs: str) -> Effect:
    y, x = at_ten_percent(study, trend(study)[ours]), at_ten_percent(study, spliced(study, EVERYWHERE)[theirs])
    return coefficient(id, y, x.to_frame(), 0, 100.0)


def next_month_slope(id: str, change: pd.DataFrame, returns: pd.DataFrame, least: int) -> Effect:
    """
    Slope of next month's return on the change of a position, all contracts together, in percent per ten points.

    Both the products and the squares are added up by month, so that months are the observations. No
    intercept is taken off: a yearly change of position is close to zero on average.
    """
    moved = change.shift(1).where(returns.notna())
    used = moved.notna().sum(axis=1) >= least
    top, bottom = (moved * returns).sum(axis=1)[used].to_numpy(), (moved**2).sum(axis=1)[used].to_numpy()

    def estimate(mask: np.ndarray) -> Optional[Test]:
        return stats.ratio_test(top[mask], bottom[mask]).scaled(10.0) if mask.sum() >= 36 else None

    return Effect(id, pd.DatetimeIndex(moved.index[used]), estimate)


@functools.lru_cache(maxsize=None)
def traders(study):
    """Yearly changes of the position of every group, and the returns of the same contracts."""
    returns = contract_returns(study)
    net = shares(reports(study), returns.index, study.design["positions"]["days_until_known"])
    returns = returns[list(net["Speculators"].columns)]
    return {group: position.diff(12) for group, position in net.items()}, returns


def effects(study) -> List[Effect]:
    ours, known, least = trend(study)["TSMOM"], factors(study), study.design["positions"]["minimum_contracts"]
    costs = monthly_costs(study.design["costs"], ours.index)["TSMOM"]
    by_quarter = quarters(pd.concat([ours, known["World"]], axis=1, join="inner"))
    curve = pd.DataFrame({"market": by_quarter["World"], "squared": by_quarter["World"] ** 2})

    def carried(mask: np.ndarray) -> Dict[str, float]:
        """The plain t of the paper, and the coefficient without the best quarter of the strategy."""
        y, x = by_quarter["TSMOM"][mask], curve[mask]
        rest = y.index != y.idxmax()
        return {"plain_t": plain_ols(y, x, 2)[1], "without_best_quarter": plain_ols(y[rest], x[rest], 2)[0]}

    def grown(mask: np.ndarray) -> Dict[str, float]:
        """Sharpe ratio, mean cost, and what 100 dollars become without and with interest on bills (Figure 3 of the paper)."""
        gains = ours[mask]
        return {"sharpe": stats.sharpe(gains, 12.0), "cost": 100.0 * costs[mask].mean(), "growth_of_100": 100.0 * (1.0 + gains).prod(),
                "growth_with_bills": 100.0 * (1.0 + gains + known["RF"].reindex(gains.index)).prod(skipna=False)}

    changes, returns = traders(study)
    following = in_direction(changes["Speculators"], year_of(returns), least)
    return [
        coefficient("alpha", ours, known[["World", "SMB", "HML", "Mom"]], 0, 100.0),
        replace(mean_effect("gain", ours, net=ours - costs), details=grown),
        beyond_relative(study, "beyond_relative", "TSMOM", "MOM^AA"),
        replace(coefficient("smile", by_quarter["TSMOM"], curve, 2, 1.0, least=20), details=carried),
        mean_effect("speculators_follow", following),
        next_month_slope("hedgers_pay", changes["Speculators"], returns, least),
    ]


# ------------------------------------------------------------------ the tables


def by_window(study, effect: Effect) -> Dict[str, Optional[float]]:
    """Estimate and t in the sample and after it; the latter stays empty while the study is sealed."""
    row = {}
    for window, label in (("in_sample", "in sample"), ("after_sample", "after")):
        mask = study.windows(effect.dates).get(window)
        found = None if mask is None else effect.estimate(mask)
        row |= {f"Gain {label} %": found.estimate if found else None, f"t {label}": found.t if found else None}
    return row


PUBLISHED = {"TSMOM": (0.76, 5.90), "CM": (0.57, 4.43), "EQ": (0.47, 3.00), "FI": (0.59, 3.77), "FX": (0.42, 3.75)}  # Table 5, Panel A


def classes(study) -> pd.DataFrame:
    """Every class of assets: its intercept beyond relative momentum next to the paper's, its gain and its cost."""
    returns, rows = trend(study), []
    costs = monthly_costs(study.design["costs"], returns.index)
    for name, label in {"TSMOM": "All", **CLASSES}.items():
        column = name if name == "TSMOM" else f"TSMOM^{name}"
        beyond = beyond_relative(study, "", column, "MOM^AA" if name == "TSMOM" else f"MOM^{name}")
        inside = beyond.estimate(study.windows(beyond.dates)["in_sample"])
        rows.append({"Markets": label, "Paper beyond relative %": PUBLISHED[name][0], "Paper t": PUBLISHED[name][1],
                     "Ours %": inside.estimate, "Ours t": inside.t, **by_window(study, mean_effect("", returns[column])),
                     "Cost since 2003 %": 100.0 * costs[name].iloc[-1]})
    return pd.DataFrame(rows)


def smile(study) -> pd.DataFrame:
    """Quarters sorted by the return of the stock market, with the limits of the sample also for later quarters."""
    both = quarters(pd.concat([trend(study)["TSMOM"], factors(study)["World"]], axis=1, join="inner")) * 100.0
    sample = both[study.sample[0] : study.sample[1]]
    limits = sample["World"].quantile([0.2, 0.4, 0.6, 0.8]).to_numpy()
    rows = []
    for k, label in enumerate(("Worst fifth", "Second", "Middle", "Fourth", "Best fifth")):
        row = {"Quarters of the stock market": label}
        for part, name in ((sample, "in sample"), (both[study.sample[1] :], "after")):
            chosen = part[np.searchsorted(limits, part["World"]) == k]
            row |= {f"Number {name}": len(chosen) or None, f"Stocks {name} %": chosen["World"].mean(),
                    f"Trend {name} %": chosen["TSMOM"].mean()}
        rows.append(row)
    return pd.DataFrame(rows)


def intercepts(study) -> pd.DataFrame:
    """The intercepts of Table 3 with returns above bills, as in the file, and with the bill rate added to them."""
    start, end = study.sample
    ours, known, others = trend(study)["TSMOM"], factors(study), spliced(study, EVERYWHERE)
    panels = {"Panel A, monthly": (known[["World", "SMB", "HML", "Mom"]], False, 1.58, 7.99),
              "Panel A, quarterly": (known[["World", "SMB", "HML", "Mom"]], True, 4.75, 7.73),
              "Panel B, monthly": (known[["World"]].join(others[["VAL", "MOM"]]), False, 1.09, 5.40),
              "Panel B, quarterly": (known[["World"]].join(others[["VAL", "MOM"]]), True, 2.93, 4.12)}
    rows = []
    for name, (x, quarterly, published, t) in panels.items():
        row = {"Table 3": name, "Paper %": published, "Paper t": t}
        for label, y in (("above bills", ours), ("with bills", ours + known["RF"])):
            table = pd.concat([y.rename("y"), x], axis=1, join="inner").dropna()[start:end]
            table = quarters(table) if quarterly else table
            value, plain = plain_ols(table["y"], table[x.columns], 0)
            row |= {f"Ours {label} %": 100.0 * value, f"Plain t {label}": plain}
        rows.append(row)
    return pd.DataFrame(rows)


def vintages(study) -> pd.DataFrame:
    """The file of the paper and the update of today over the same months."""
    old, new = (study.visible(workbook(*file))[study.sample[0] : study.sample[1]] for file in TREND)
    known, rows = factors(study)[["World", "SMB", "HML", "Mom"]], []
    for name in old.columns:
        a, b = old[name] * 100.0, new[name] * 100.0
        alphas = [e.estimate(np.ones(len(e.dates), bool)).estimate for e in (coefficient("", x, known, 0, 1.0) for x in (a, b))]
        rows.append({"Returns": name, "Paper file, mean %": a.mean(), "Update, mean %": b.mean(), "Correlation": a.corr(b),
                     "Paper file, alpha %": alphas[0], "Update, alpha %": alphas[1], "Largest gap in a month": (a - b).abs().max()})
    return pd.DataFrame(rows)


def who_gains(study) -> pd.DataFrame:
    """Next month's gain on what each group bought in a year, for contracts worth 10,000 dollars; the groups add up to zero."""
    changes, returns = traders(study)
    rows = []
    for group, change in changes.items():
        gain = (change.shift(1) * returns).mean(axis=1).dropna()
        found = by_window(study, mean_effect("", gain, scale=1e4))
        rows.append({"Group": group, **{k.replace("Gain", "Dollars a month").replace(" %", ""): v for k, v in found.items()}})
    return pd.DataFrame(rows)


def tables(study) -> Dict[str, pd.DataFrame]:
    return {"classes": classes(study), "smile": smile(study), "intercepts": intercepts(study), "vintages": vintages(study),
            "who_gains": who_gains(study)}
