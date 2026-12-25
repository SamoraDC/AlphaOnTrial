"""Lakonishok and Smidt (1988): stocks rise on the last trading day of a month and the first three of the next."""

import io

import numpy as np
import pandas as pd

from paperlab import library, sources, stats
from paperlab.study import mean_effect

DOW = ("https://www.measuringworth.com/datasets/DJA/export.php?monthStartD=1&dayStartD=1&yearStartD=1885"
       "&monthEndD=11&dayEndD=30&yearEndD=2026")
SIZES = ["Lo 10", *(f"Dec {i}" for i in range(2, 10)), "Hi 10"]
PAPER = {  # average daily change in percent, pp. 418-419 as quoted by Pham (2005) and Ramsundhar (2008)
    "-9 to -5": -0.032, "-4": 0.002, "-3": -0.023, "-2": 0.061, "-1": 0.122, "1": 0.084, "2": 0.127, "3": 0.140, "4": 0.016,
    "5 to 9": -0.001,
}


# ------------------------------------------------------------------ the data


def dow(study) -> pd.Series:
    """Daily changes of the Dow Jones average between closing values, without dividends."""
    text = sources.fetch(DOW).read_text()
    frame = pd.read_csv(io.StringIO(text[text.index('"Date"'):]))
    level = pd.Series(frame["DJIA"].to_numpy(float), pd.to_datetime(frame["Date"], format="%m/%d/%Y"))
    return study.visible(level).pct_change().dropna()


def market(study) -> pd.Series:
    """Daily return of all US stocks with dividends, above Treasury bills."""
    return study.visible(library.french("F-F_Research_Data_Factors_daily"))["Mkt-RF"].dropna()


def sizes(study) -> pd.DataFrame:
    """Daily returns of ten portfolios by company size, stocks weighted by size inside each."""
    return study.visible(library.french("Portfolios_Formed_on_ME_Daily"))[SIZES]


# -------------------------------------------------------------- the calendar


def calendar(dates: pd.DatetimeIndex, days: int = 4) -> pd.DataFrame:
    """
    For every trading day its cycle and its place in it.

    A cycle begins on the last trading day of a month and ends on the last but one of the next. ``place`` is counted as in the
    paper: -1 is the last trading day of a month, 1 the first of the next. The exchange prints its calendar in advance, so the
    place is known before the day; from the data alone the last month is known to be over only when its last weekday is there.
    """
    month = dates.to_period("M")
    last_weekday = pd.offsets.BMonthEnd().rollback(month[-1].end_time.normalize())
    ends = np.r_[month[1:] != month[:-1], dates[-1] >= last_weekday]
    cycle = np.r_[0, np.cumsum(month[1:] != month[:-1])] + ends
    place = pd.Series(cycle).groupby(cycle).cumcount().to_numpy()
    left = pd.Series(cycle).groupby(cycle).cumcount(ascending=False).to_numpy()
    frame = pd.DataFrame({"cycle": cycle, "turn": place < days, "after": np.where(place == 0, -1, place), "before": -2 - left}, dates)
    return frame[(cycle > cycle[0]) & (cycle < cycle[-1])]  # the first and the last cycle are not complete


def by_cycle(returns: pd.Series, chosen: pd.Series) -> pd.Series:
    """Sum of the returns of the chosen days of each cycle, dated by the last day of the cycle."""
    days = calendar(returns.index)
    last = pd.Series(days.index, days.index).groupby(days["cycle"]).last()
    total = returns.loc[days.index].where(chosen.loc[days.index], 0.0).groupby(days["cycle"]).sum()
    return pd.Series(total.to_numpy(), pd.DatetimeIndex(last))


def turn_and_rest(returns: pd.Series) -> pd.DataFrame:
    """The four days, the other days, and the four days minus four average days of the same cycle."""
    days = calendar(returns.index)
    frame = pd.DataFrame({"turn": by_cycle(returns, days["turn"]), "rest": by_cycle(returns, ~days["turn"])})
    length = days.groupby("cycle").size().to_numpy()
    frame["excess"] = frame["turn"] - days["turn"].sum() / len(frame) * (frame["turn"] + frame["rest"]) / length
    return frame


# ----------------------------------------------------------------- the results


def effects(study):
    changes = dow(study)
    parts, whole = turn_and_rest(changes), turn_and_rest(market(study))
    far, near = study.design["rule"]["pressure"]
    pressed = by_cycle(changes, calendar(changes.index)["before"].between(-far, -near))
    return [
        mean_effect("turn_excess", parts["excess"]),
        mean_effect("rest_loses", -parts["rest"]),
        mean_effect("week_before", -pressed),
        mean_effect("outside_january", parts["excess"][parts.index.month != 1]),
        mean_effect("whole_market", whole["excess"], net=whole["excess"] - study.design["costs"]["pct_round_trip"] / 100.0),
        mean_effect("smallest_companies", turn_and_rest(sizes(study)["Lo 10"].dropna())["excess"]),
    ]


def periods(study, dates: pd.DatetimeIndex) -> dict:
    """The windows to show: the sample, and the years before and after it once the study is open."""
    first, last = study.sample
    found = {"Sample": (dates >= first) & (dates <= last)}
    return found if study.sealed else {"Before the sample": dates < first, **found, "After the sample": dates > last}


def table_of_days(study) -> pd.DataFrame:
    """Every number of the paper's table, with plain changes and with changes of the logarithm."""
    plain = dow(study) * 100.0
    logs = np.log1p(plain / 100.0) * 100.0
    days = calendar(plain.index)
    groups = {"-9 to -5": days["before"].between(-9, -5), **{str(k): days["before"] == k for k in (-4, -3, -2)},
              "-1": days["after"] == -1, **{str(k): days["after"] == k for k in (1, 2, 3, 4)}, "5 to 9": days["after"].between(5, 9)}
    sample = periods(study, days.index)
    rows = []
    for name, chosen in groups.items():
        row = {"Trading day": name, "Paper %": PAPER[name], "Ours %": plain[days.index][chosen & sample["Sample"]].mean(),
               "Ours, logarithms %": logs[days.index][chosen & sample["Sample"]].mean()}
        if not study.sealed:
            row["After the sample %"] = plain[days.index][chosen & sample["After the sample"]].mean()
        rows.append(row)
    return pd.DataFrame(rows)


def table_of_sums(study) -> pd.DataFrame:
    """The paper's three sums; in logarithms the swings of the other days weigh more."""
    plain = dow(study)
    rows = []
    for name, returns in (("Plain changes", plain), ("Changes of the logarithm", np.log1p(plain))):
        parts = turn_and_rest(returns) * 100.0
        for period, chosen in periods(study, parts.index).items():
            part = parts[chosen]
            rows.append({"Measure": name, "Window": period, "Months": len(part), "Four days %": part["turn"].mean(),
                         "Other days %": part["rest"].mean(), "Whole month %": (part["turn"] + part["rest"]).mean(),
                         "Four average days %": (part["turn"] - part["excess"]).mean()})
    paper = {"Measure": "Paper", "Window": "Sample", "Months": 1052, "Four days %": 0.473, "Other days %": 0.349 - 0.473,
             "Whole month %": 0.349, "Four average days %": 0.0612}
    return pd.DataFrame([paper, *rows])


def table_of_strategies(study) -> pd.DataFrame:
    """The whole market held always, on the four days or on the others, with bills in between; cycles added up, not compounded."""
    parts = turn_and_rest(market(study)) * 100.0
    held = {"Always in the market": parts["turn"] + parts["rest"], "Four days, bills otherwise": parts["turn"],
            "The same after costs": parts["turn"] - study.design["costs"]["pct_round_trip"], "Other days, bills otherwise": parts["rest"]}
    rows = []
    for period, chosen in periods(study, parts.index).items():
        if not chosen.any():
            continue
        always = held["Always in the market"][chosen]
        for name, gains in held.items():
            x = gains[chosen]
            rows.append({"Window": period, "Strategy": name, "Above bills % per year": x.mean() * 12.0,
                         "Volatility % per year": x.std() * 12.0**0.5, "Sharpe ratio": stats.sharpe(x, 12.0),
                         "Worst month %": x.min(), "Sharpe ratio minus always (t)": stats.sharpe_difference(x, always, 12.0).t})
    return pd.DataFrame(rows)


def table_of_sizes(study) -> pd.DataFrame:
    """The main measure for each tenth of the market, from the smallest companies to the largest."""
    returns, rows = sizes(study), []
    for i, name in enumerate(SIZES, start=1):
        excess = turn_and_rest(returns[name].dropna())["excess"] * 100.0
        row = {"Tenth, smallest first": i}
        for period, chosen in periods(study, excess.index).items():
            if chosen.any():
                test = stats.mean_test(excess[chosen])
                row |= {f"{period} %": test.estimate, f"{period} (t)": test.t}
        rows.append(row)
    return pd.DataFrame(rows)


def table_of_windows(study) -> pd.DataFrame:
    """Four trading days in a row, at every place of the month: was the paper's window the best by luck?"""
    changes = dow(study) * 100.0
    days = calendar(changes.index)
    x = changes[days.index]
    length = days.groupby("cycle")["turn"].transform("size")
    last = pd.Series(days.index, days.index).groupby(days["cycle"]).last()
    average = x.groupby(days["cycle"]).transform("sum") / length
    rows = []
    for start in range(0, 16):  # days after the last trading day of the month; the shortest months lose the last places
        place = days.groupby("cycle").cumcount()
        chosen = place.between(start, start + 3)
        held = (x - average).where(chosen, 0.0).groupby(days["cycle"]).sum()
        full = chosen.groupby(days["cycle"]).sum() == 4
        excess = pd.Series(held.to_numpy(), pd.DatetimeIndex(last))[full.to_numpy()]
        row = {"First day": -1 if start == 0 else start}
        for period, inside in periods(study, excess.index).items():
            test = stats.mean_test(excess[inside])
            row |= {f"{period} %": test.estimate, f"{period} (t)": test.t}
        rows.append(row)
    return pd.DataFrame(rows)


def tables(study):
    return {"days": table_of_days(study), "sums": table_of_sums(study), "strategies": table_of_strategies(study),
            "sizes": table_of_sizes(study), "windows": table_of_windows(study)}
