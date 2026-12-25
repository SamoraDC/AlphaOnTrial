"""Ariel (1990): stocks rise on the trading day before a holiday."""

import numpy as np
import pandas as pd
from pandas.tseries.holiday import GoodFriday

from paperlab import library, stats
from paperlab.study import Effect, mean_effect

SIZES = ["Lo 10", *(f"Dec {i}" for i in range(2, 10)), "Hi 10"]
MONTHLY_SIZES = ["Lo 10", *(f"{i}-Dec" for i in range(2, 10)), "Hi 10"]  # the same tenths in the monthly file
FEW = 12  # holidays; fewer say nothing
HOLIDAYS = ["New Year", "Presidents' Day", "Good Friday", "Memorial Day", "Independence Day", "Labor Day", "Thanksgiving", "Christmas"]


# ------------------------------------------------------------------ the data


def factors(study) -> pd.DataFrame:
    return study.visible(library.french("F-F_Research_Data_Factors_daily"))


def market(study) -> pd.Series:
    """Daily return of all US stocks with dividends, weighted by size."""
    frame = factors(study)
    return (frame["Mkt-RF"] + frame["RF"]).dropna()


def sizes(study, weighting: str = "value") -> pd.DataFrame:
    """Daily returns of ten portfolios by company size."""
    return study.visible(library.french("Portfolios_Formed_on_ME_Daily", weighting))[SIZES]


def alike(study) -> pd.Series:
    """Daily return of all US stocks, each with the same weight: the ten portfolios, weighted by their numbers of companies."""
    tables = library.french_tables("Portfolios_Formed_on_ME")
    firms = study.visible(next(frame for title, frame in tables if "Number of Firms" in title))[MONTHLY_SIZES]
    returns = sizes(study, "equal").dropna()
    firms = firms.set_axis(SIZES, axis=1).set_axis(firms.index.to_period("M")).reindex(returns.index.to_period("M"))
    return pd.Series((returns.to_numpy() * firms.to_numpy()).sum(axis=1) / firms.to_numpy().sum(axis=1), returns.index).dropna()


# -------------------------------------------------------------- the calendar


def nth(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday of a month (Monday is 0); the last one for n = -1."""
    first = pd.Timestamp(year, month, 1)
    days = pd.date_range(first, first + pd.offsets.MonthEnd(1))
    return days[days.day_of_week == weekday][n if n < 0 else n - 1]


def holiday_dates(year: int) -> dict:
    """
    The paper's eight holidays in one year, from the law as it was known before; nothing here is read from the returns.

    Some moved to a Monday in 1971. Thanksgiving was the last Thursday of November until 1938, a week earlier from
    1939 to 1941, and the fourth Thursday since.
    """
    thanksgiving = nth(year, 11, 3, -1) if year < 1939 else nth(year, 11, 3, -1) - pd.Timedelta(days=7) if year < 1942 else nth(year, 11, 3, 4)
    dates = [
        pd.Timestamp(year, 1, 1),
        nth(year, 2, 0, 3) if year > 1970 else pd.Timestamp(year, 2, 22),
        GoodFriday.dates(f"{year}-01-01", f"{year}-12-31")[0],
        nth(year, 5, 0, -1) if year > 1970 else pd.Timestamp(year, 5, 30),
        pd.Timestamp(year, 7, 4), nth(year, 9, 0, 1), thanksgiving, pd.Timestamp(year, 12, 25),
    ]
    return dict(zip(HOLIDAYS, dates))


def new_holidays(year: int) -> dict:
    """Two closings that the exchange added after the paper."""
    out = {"Martin Luther King Day (from 1998)": nth(year, 1, 0, 3)} if year >= 1998 else {}
    return out | ({"Juneteenth (from 2022)": pd.Timestamp(year, 6, 19)} if year >= 2022 else {})


def days_before(dates: pd.DatetimeIndex, holidays=holiday_dates) -> pd.Series:
    """
    The last trading day before each holiday, with the name of the holiday.

    A holiday on a Saturday counts whether the exchange closed on the Friday or not, as in the paper: eight days in every
    year. The exchange prints its calendar in advance, so the day is known before it comes. At the end of the data a day counts
    only if no weekday lies between it and the holiday.
    """
    found = {}
    for year in range(dates[0].year, dates[-1].year + 2):
        for name, holiday in holidays(year).items():
            place = dates.searchsorted(holiday) - 1
            if place >= 0 and (holiday <= dates[-1] or np.busday_count((dates[-1] + pd.Timedelta(days=1)).date(), holiday.date()) == 0):
                found[dates[place]] = name
    return pd.Series(found).sort_index()


def turn_of_month(dates: pd.DatetimeIndex, first: int) -> np.ndarray:
    """The last trading day of every month and the ``first`` days of the next."""
    month = dates.to_period("M")
    last_weekday = pd.offsets.BMonthEnd().rollback(month[-1].end_time.normalize())
    ends = np.r_[month[1:] != month[:-1], dates[-1] >= last_weekday]
    place = pd.Series(range(len(dates))).groupby(np.asarray(month)).cumcount().to_numpy()
    return ends | (place < first)


# ---------------------------------------------------------------- the measure


def excess(returns: pd.Series, chosen: pd.Series, allowed: np.ndarray | None = None) -> pd.Series:
    """
    One value per holiday: the return of its day minus the average of the other days of the same calendar year.

    ``chosen`` holds the days before holidays. ``allowed`` leaves days out of both sides. The sample of the paper is made
    of whole years, so its average uses nothing from later years.
    """
    held = returns.index.isin(chosen.index)
    allowed = np.ones(len(returns), bool) if allowed is None else allowed
    others = returns[~held & allowed]
    average = others.groupby(others.index.year).mean()
    days = returns[held & allowed]
    return days - average.reindex(days.index.year).to_numpy()


def with_next_day(returns: pd.Series, chosen: pd.Series) -> pd.Series:
    """The day before a holiday and the next trading day together, minus two average other days; dated by the second day."""
    alone = excess(returns, chosen)
    places = returns.index.get_indexer(alone.index)
    alone, places = alone[places < len(returns) - 1], places[places < len(returns) - 1]
    ordinary = returns.iloc[places].to_numpy() - alone.to_numpy()
    return pd.Series(alone.to_numpy() + returns.iloc[places + 1].to_numpy() - ordinary, returns.index[places + 1])


def dummies(dates: pd.DatetimeIndex, chosen: pd.Series) -> np.ndarray:
    """The day before a holiday, and all weekdays but Tuesday, as in the paper; Saturdays had trading until 1952."""
    return np.column_stack([dates.isin(chosen.index), *(dates.day_of_week == day for day in (0, 2, 3, 4, 5))]).astype(float)


def coefficient(returns: pd.Series, columns: np.ndarray, inside: np.ndarray):
    """
    The coefficient of the first column in a regression of the returns, in percent; dummies for days that never come are left out.

    The days of the first column are few and far apart. An error taken over all days misses good and bad runs of such days (16% false
    alarms on made-up data, see papers/pre-fomc-drift), so they get an error of their own.
    """
    x = columns[inside]
    if x[:, 0].sum() < FEW:
        return None
    y, design = returns.to_numpy()[inside] * 100.0, np.column_stack([np.ones(len(x)), x[:, x.any(axis=0)]])
    pull = np.linalg.pinv(design)
    beta = pull @ y
    return stats.influence_test(beta[1], pull[1] * (y - design @ beta), x[:, 0] == 1.0, len(y))


def sharpe_pull(x: np.ndarray) -> np.ndarray:
    """How much each day moves the Sharpe ratio per day (delta method)."""
    z = (x - x.mean()) / x.std()
    return (z - 0.5 * x.mean() / x.std() * (z**2 - 1.0)) / len(x)


def sharpe_gain(rule: np.ndarray, always: np.ndarray, held: np.ndarray, days: float) -> stats.Test:
    """Yearly Sharpe ratio of the rule minus that of holding always, with an error of their own for the days before holidays."""
    pull = np.sqrt(days) * (sharpe_pull(rule) - sharpe_pull(always))
    return stats.influence_test(stats.sharpe(rule, days) - stats.sharpe(always, days), pull, held, len(rule))


# ---------------------------------------------------------------- the results


def effects(study):
    returns, same = market(study), alike(study)
    chosen = days_before(returns.index)
    columns = dummies(returns.index, chosen)
    away = ~turn_of_month(returns.index, study.design["rule"]["turn"])
    above_bills = factors(study)["Mkt-RF"].reindex(chosen.index)
    return [
        mean_effect("holiday_excess", excess(returns, chosen)),
        mean_effect("every_company_alike", excess(same, chosen)),
        Effect("same_weekday", returns.index, lambda mask: coefficient(returns, columns, mask)),
        mean_effect("away_from_turn", excess(returns, chosen, away)),
        mean_effect("with_day_after", with_next_day(returns, chosen)),
        mean_effect("hold_before_holidays", above_bills, net=above_bills - study.design["costs"]["pct_round_trip"] / 100.0),
    ]


def periods(study, dates: pd.DatetimeIndex) -> dict:
    """The windows to show: the sample, and the years before and after it once the study is open."""
    first, last = study.sample
    found = {"Sample": (dates >= first) & (dates <= last)}
    return found if study.sealed else {"Before the sample": dates < first, **found, "After the sample": dates > last}


def table_of_days(study) -> pd.DataFrame:
    """The paper's comparison: means, swings, days that rise, and the share of the whole return, which adds up in logarithms."""
    rows = [
        {"Index": "Weighted by size", "Window": "Paper", "Days before": 160, "Before a holiday %": 0.364, "Other days %": 0.026, "Ratio": 14.0,
         "Swing before %": 0.61, "Swing other %": 0.78, "Rises before %": 75.0, "Share of the return %": 34.7},
        {"Index": "Every company alike", "Window": "Paper", "Days before": 160, "Before a holiday %": 0.528, "Other days %": 0.059, "Ratio": 8.9,
         "Swing before %": 0.66, "Swing other %": 0.79, "Rises before %": 85.6},
    ]
    for name, returns in (("Weighted by size", market(study)), ("Every company alike", alike(study))):
        held = returns.index.isin(days_before(returns.index).index)
        for period, inside in periods(study, returns.index).items():
            before, other = returns[held & inside] * 100.0, returns[~held & inside] * 100.0
            logs = np.log1p(returns[inside])
            rows.append({"Index": name, "Window": period, "Days before": len(before), "Before a holiday %": before.mean(),
                         "Other days %": other.mean(), "Ratio": before.mean() / other.mean(), "Swing before %": before.std(),
                         "Swing other %": other.std(), "Rises before %": (before > 0).mean() * 100.0,
                         "Share of the return %": logs[held[inside]].sum() / logs.sum() * 100.0})
    return pd.DataFrame(rows).sort_values("Index", ascending=False, kind="stable")


def table_of_holidays(study) -> pd.DataFrame:
    """The main measure for each holiday, and for the closings that the exchange added later."""
    returns = market(study)
    chosen, added = days_before(returns.index), days_before(returns.index, new_holidays)
    old = excess(returns, chosen) * 100.0
    new = excess(returns, pd.concat([chosen, added]).sort_index()).reindex(added.index) * 100.0
    rows = []
    for name in [*HOLIDAYS, *([] if study.sealed else dict.fromkeys(added))]:
        part = old[chosen == name] if name in HOLIDAYS else new[added == name]
        row = {"Holiday": name}
        for period, inside in periods(study, part.index).items():
            if inside.sum() >= 3:
                test = stats.mean_test(part[inside])
                row |= {f"{period}, days": test.n, f"{period} %": test.estimate, f"{period} (t)": test.t}
        rows.append(row)
    return pd.DataFrame(rows)


def table_of_neighbours(study) -> pd.DataFrame:
    """The trading days around a holiday, each minus an average day of the same year that is not the day before a holiday."""
    returns = market(study) * 100.0
    held = returns.index.isin(days_before(returns.index).index)
    others = returns[~held]
    average = others.groupby(others.index.year).mean()
    rows = []
    for step in (-4, -3, -2, -1, 1, 2, 3, 4):
        places = np.flatnonzero(held) + step + (1 if step < 0 else 0)
        places = places[(places >= 0) & (places < len(returns))]
        part = returns.iloc[places] - average.reindex(returns.index[places].year).to_numpy()
        row = {"Trading day around the holiday": step}
        for period, inside in periods(study, part.index).items():
            test = stats.mean_test(part[inside])
            row |= {f"{period} %": test.estimate, f"{period} (t)": test.t}
        rows.append(row)
    return pd.DataFrame(rows)


def table_of_controls(study) -> pd.DataFrame:
    """The coefficient of the day before a holiday when other calendar patterns get dummies of their own."""
    returns = market(study)
    dates, chosen = returns.index, days_before(returns.index)
    weekdays = dummies(dates, chosen)
    turn, january = turn_of_month(dates, study.design["rule"]["turn"]), dates.month == 1
    sets = {"Nothing": weekdays[:, :1], "Weekdays, as in the paper": weekdays,
            "Weekdays, turn of the month, January": np.column_stack([weekdays, turn, january]).astype(float)}
    rows = []
    for name, columns in sets.items():
        row = {"Taken out": name}
        for period, inside in periods(study, dates).items():
            test = coefficient(returns, columns, inside)
            row |= {f"{period} %": test.estimate, f"{period} (t)": test.t}
        rows.append(row)
    return pd.DataFrame(rows)


def table_of_sizes(study) -> pd.DataFrame:
    """The main measure for each tenth of the market, from the smallest companies to the largest."""
    returns, rows = sizes(study), []
    for i, name in enumerate(SIZES, start=1):
        x = returns[name].dropna()
        part = excess(x, days_before(x.index)) * 100.0
        row = {"Tenth, smallest first": i}
        for period, inside in periods(study, part.index).items():
            test = stats.mean_test(part[inside])
            row |= {f"{period} %": test.estimate, f"{period} (t)": test.t}
        rows.append(row)
    return pd.DataFrame(rows)


def table_of_strategies(study) -> pd.DataFrame:
    """
    The market held always, or only on the day before a holiday, with bills in between; days added up, not compounded.

    The rule has the higher Sharpe ratio exactly when its share of the gain is above its volatility over that of the market, the
    "share needed". As usual, volatility comes from all days, so the eight jumps a year between bills and stocks count as risk. The
    theorem does not count them, because the calendar is known; its share needed is a little lower.
    """
    x = factors(study)["Mkt-RF"].dropna() * 100.0
    held = x.index.isin(days_before(x.index).index)
    rows = []
    for period, inside in periods(study, x.index).items():
        always = x[inside]
        days = len(always) / ((always.index[-1] - always.index[0]).days / 365.25)
        rule = always.where(held[inside], 0.0)
        paid = rule - study.design["costs"]["pct_round_trip"] * held[inside]
        for name, gains in (("Always in the market", always), ("Days before holidays, bills otherwise", rule), ("The same after costs", paid)):
            rows.append({"Window": period, "Strategy": name, "Above bills % per year": gains.mean() * days,
                         "Volatility % per year": gains.std() * days**0.5, "Sharpe ratio": stats.sharpe(gains, days),
                         "Sharpe ratio minus always (t)": np.nan if name[0] == "A" else
                         sharpe_gain(gains.to_numpy(), always.to_numpy(), held[inside], days).t,
                         "Share of the gain %": gains.sum() / always.sum() * 100.0,
                         "Share needed %": gains.std() / always.std() * 100.0 if name[0] != "A" else np.nan})
    return pd.DataFrame(rows)


def tables(study):
    return {"days": table_of_days(study), "holidays": table_of_holidays(study), "neighbours": table_of_neighbours(study),
            "controls": table_of_controls(study), "sizes": table_of_sizes(study), "strategies": table_of_strategies(study)}
