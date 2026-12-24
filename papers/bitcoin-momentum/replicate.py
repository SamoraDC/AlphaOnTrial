"""Liu and Tsyvinski (2021): does Bitcoin's return of one week forecast the return of the next?"""

import json
import math
import time
from pathlib import Path
from typing import Dict, Optional, Sequence

import numpy as np
import pandas as pd
import requests

from paperlab import stats
from paperlab.sources import fetch
from paperlab.stats import Test
from paperlab.study import Effect, period

LAST_DAY = "2026-12-20"  # end of the last complete week when the design was written
COIN = ["PriceUSD", "CapMrktCurUSD", "CapMVRVCur", "IssTotUSD", "FlowInExNtv"]
COIN_METRICS = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&frequency=1d&page_size=10000"
                f"&metrics={','.join(COIN)}&start_time=2011-01-01&end_time={LAST_DAY}")
WIKIPEDIA = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/Bitcoin/daily"
             f"/20150701/{LAST_DAY.replace('-', '')}")
GROUPS = ["Worst fifth", "Second", "Middle", "Fourth", "Best fifth"]
NORMAL_WEEKS = 4  # Table 19: searches minus "the average of previous four weeks"
LEAST = 10  # a group with fewer weeks says nothing


# ------------------------------------------------------------------------ data


def coin(study) -> pd.DataFrame:
    """One row per day; prices are those of midnight UTC at the end of the day."""
    rows = json.loads(fetch(COIN_METRICS).read_text())["data"]
    return study.visible(pd.DataFrame(rows, index=pd.to_datetime([r["time"][:10] for r in rows]))[COIN].astype(float))


def patient_fetch(url: str, tries: int = 10) -> Path:
    """Wikimedia answers few requests per minute and says how long to wait."""
    for left in range(tries, 0, -1):
        try:
            return fetch(url)
        except requests.HTTPError as refusal:
            if refusal.response.status_code != 429 or left == 1:
                raise
            time.sleep(float(refusal.response.headers.get("retry-after", 30)) + 1.0)


def attention(study) -> pd.Series:
    """Readers of the article 'Bitcoin' per day, without known robots."""
    rows = json.loads(patient_fetch(WIKIPEDIA).read_text())["items"]
    return study.visible(pd.Series([float(r["views"]) for r in rows], index=pd.to_datetime([r["timestamp"][:8] for r in rows])))


def before(weeks: pd.Series) -> pd.Series:
    """What was normal: the average of the four weeks before."""
    return weeks.rolling(NORMAL_WEEKS).mean().shift(1)


def by_week(days: pd.DataFrame, last_day: str = "SUN") -> pd.DataFrame:
    """
    Weeks from Monday to Sunday, dated by the Sunday; the last one only if it is complete.

    ``gains``: every coin is worth the price at which it last moved. When it moves again that value rises by the
    gain its holder takes. New coins are left out. As a share of the value of all coins at the start of the week.
    ``sent``: coins sent to exchanges, against the average of the weeks before. Later knowledge of who owns an
    address is in this series, so it describes and cannot be traded on.
    """
    weeks = days.resample(f"W-{last_day}")
    close, new_coins = weeks.last(), weeks["IssTotUSD"].sum()
    paid, sent = close["CapMrktCurUSD"] / close["CapMVRVCur"], weeks["FlowInExNtv"].sum(min_count=7)
    out = pd.DataFrame({"return": close["PriceUSD"].pct_change(),
                        "gains": (paid.diff() - new_coins) / close["CapMrktCurUSD"].shift(1),
                        "sent": sent / before(sent) - 1.0})
    return out[out.index <= days.index[-1]]


def ahead(returns: pd.Series, most: int) -> pd.DataFrame:
    """One row per return to be forecast; column k holds the return k periods before it, column 0 the return itself."""
    return pd.DataFrame({k: returns.shift(k) for k in range(most + 1)}).dropna(subset=[0, 1])


def unusual_attention(days: pd.Series) -> pd.Series:
    """Views per day of a week minus the average of the weeks before it, dated by the week that it forecasts."""
    weeks = days.resample("W-SUN")
    views = weeks.mean().where(weeks.count() >= 6)
    return (views - before(views)).shift(1)


# ------------------------------------------------------------------ estimators


def slope(y: np.ndarray, *signals: np.ndarray) -> Test:
    """
    Slope of y on a signal; with several signals the average of their slopes, one regression each.

    The average is the profit of a position ``hold`` that adds up the positions of the single slopes, so its error is
    that of the regression of y on ``hold``.
    """
    apart = [x - x.mean() for x in signals]
    hold = np.mean([x / np.sum(x**2) for x in apart], axis=0)
    return stats.regression(y, hold)[1].scaled(np.sum(hold**2))


def slope_after_costs(y: np.ndarray, x: np.ndarray, costs: np.ndarray) -> Test:
    """
    The same slope less trading costs.

    Holding x minus its mean earns the slope times the variance of x, so the costs of that position, divided by the
    variance, can be taken from the slope.
    """
    hold = x - x.mean()
    return stats.ratio_test(hold * (y - y.mean()) - costs, hold**2)


def above_average(y: np.ndarray, group: np.ndarray) -> Optional[Test]:
    """Mean of y in a group minus its mean over all weeks: the gap to the other weeks times their share."""
    return stats.regression(y, group)[1].scaled(1.0 - group.mean()) if group.sum() >= LEAST else None


def long_minus_short(y: np.ndarray, held: np.ndarray) -> Optional[Test]:
    """Mean of y where ``held`` is 1 minus its mean where ``held`` is -1; weeks in cash, 0, have a mean of their own."""
    if min((held > 0).sum(), (held < 0).sum()) < LEAST:
        return None
    return stats.regression(y, np.column_stack([held / 2.0, np.abs(held)]))[1]


def fifths(x: np.ndarray) -> np.ndarray:
    """0 for the lowest fifth to 4 for the highest."""
    return pd.qcut(x, 5, labels=False)


def per_deviation(y: np.ndarray, x: np.ndarray) -> Test:
    """Slope of y in percent on x in standard deviations."""
    return stats.regression(100.0 * y, (x - x.mean()) / x.std())[1]


# --------------------------------------------------------------------- effects


def effects(study):
    rules, cost = study.design["rules"], study.design["costs"]["one_way_pct"] / 100.0
    returns = by_week(coin(study))["return"]
    table = ahead(returns, 4)
    y, x = table[0].to_numpy(), table[1].to_numpy()
    traded = (table[1] - table[2]).abs().fillna(0.0).to_numpy()  # the position is this week's return minus a constant

    def details(mask):
        """For somebody who adds one dollar of Bitcoin per 100% of this week's return: profit and costs per week."""
        r, found = np.corrcoef(x[mask], y[mask])[0, 1], slope(y[mask], x[mask]).estimate
        return {"ordinary_t": r * math.sqrt((mask.sum() - 2) / (1.0 - r * r)),
                "one_standard_deviation_pct": 100.0 * found * x[mask].std(),
                "timing_profit_pct": 100.0 * found * x[mask].var(), "timing_costs_pct": 100.0 * cost * traded[mask].mean(),
                "break_even_cost_pct": 100.0 * found * x[mask].var() / traded[mask].mean()}

    def side_of_the_fifth(number: int, sign: float):
        """Next week after the best (4) or the worst (0) fifth of the window, against all weeks."""
        return lambda mask: above_average(sign * 100.0 * y[mask], fifths(x[mask]) == number)

    whole = table.dropna()

    first, last = rules["cutoffs_from"]
    low, high = returns[period(first)[0]:period(last)[1]].quantile([0.2, 0.8])
    new = table[table.index > period(last)[1]]
    asset, side = 100.0 * new[0].to_numpy(), ((new[1] > high).astype(int) - (new[1] < low).astype(int)).to_numpy()

    def trades(held):
        """Per week: from cash at the start of the window, back to cash at its end, two trades to turn around."""
        return (np.diff(held, prepend=0) != 0).astype(int) + (np.diff(held, append=0) != 0)

    def known_cutoffs(mask, charge=0.0):
        """Bought after weeks above the upper cut-off, sold short after weeks below the lower one, else in cash."""
        held = side[mask]
        return long_minus_short(asset[mask] - held * trades(held) * charge, held)

    seen = pd.DataFrame({"next": returns, "views": unusual_attention(attention(study))}).dropna()
    reaction, views = seen["next"].to_numpy(), seen["views"].to_numpy()

    return [
        Effect("weekly_slope", table.index, lambda mask: slope(y[mask], x[mask]),
               net=lambda mask: slope_after_costs(y[mask], x[mask], cost * traded[mask]), details=details),
        Effect("weeks_two_to_four", whole.index, lambda mask: slope(*(whole[k].to_numpy()[mask] for k in (0, 2, 3, 4)))),
        Effect("after_best_weeks", table.index, side_of_the_fifth(4, 1.0)),
        Effect("after_worst_weeks", table.index, side_of_the_fifth(0, -1.0)),
        Effect("known_cutoffs", new.index, known_cutoffs, net=lambda mask: known_cutoffs(mask, 100.0 * cost),
               details=lambda mask: {"best_weeks": int((side[mask] > 0).sum()), "worst_weeks": int((side[mask] < 0).sum())}),
        Effect("attention", seen.index, lambda mask: per_deviation(reaction[mask], views[mask])),
    ]


# ---------------------------------------------------------------------- tables


def open_windows(study, dates: pd.DatetimeIndex) -> Dict[str, np.ndarray]:
    """The paper's sample and, once the study is open, the weeks after it, by what is added to the name of a column."""
    found = study.windows(dates)
    return {word: found[name] for name, word in (("in_sample", ""), ("after_sample", " later")) if name in found}


def group_table(study, weeks: pd.DataFrame) -> pd.DataFrame:
    """Table 15 for the next week, what the regression line says instead, and what holders did in the week that ranks."""
    pairs = weeks.shift(1).assign(next=weeks["return"]).dropna(subset=["next", "return"])
    out = pd.DataFrame({"Weeks": GROUPS, "Next week in the paper %": study.design["published"]["next_week"]})
    for word, mask in open_windows(study, pairs.index).items():
        part = pairs[mask]
        tilt = slope(part["next"].to_numpy(), part["return"].to_numpy()).estimate
        part = part.assign(line=part["next"].mean() + tilt * (part["return"] - part["return"].mean()))
        means = 100.0 * part.groupby(fifths(part["return"])).mean()
        for column, name in (("return", "That week %"), ("next", "Next week %"), ("line", "On the line %"),
                             ("gains", "Gains taken %"), ("sent", "Extra coins sent %")):
            out[name + word] = means[column].to_numpy()
    return out


def horizon_table(study, returns: pd.Series, printed: Sequence[float], most: int, unit: str) -> pd.DataFrame:
    """Table 14: the slope for each distance between the two returns."""
    rows, table = [], ahead(returns, most)
    for k in range(1, most + 1):
        row = {unit: k, "Slope in the paper": printed[k - 1] if k <= len(printed) else None}
        pairs = table[[0, k]].dropna()
        for word, mask in open_windows(study, pairs.index).items():
            found = slope(pairs[0].to_numpy()[mask], pairs[k].to_numpy()[mask])
            row |= {"Slope" + word: found.estimate, "t" + word: found.t}
        rows.append(row)
    return pd.DataFrame(rows)


def attention_table(study, returns: pd.Series, unusual: pd.Series, most: int) -> pd.DataFrame:
    """Table 24, Panel B: the reaction to unusual attention, week by week."""
    rows, printed = [], study.design["published"]["attention_by_week"]
    for k in range(1, most + 1):
        row = {"Weeks later": k, "In the paper %": printed[k - 1] if k <= len(printed) else None}
        seen = pd.DataFrame({"next": returns, "views": unusual.shift(k - 1)}).dropna()
        for word, mask in open_windows(study, seen.index).items():
            found = per_deviation(seen["next"].to_numpy()[mask], seen["views"].to_numpy()[mask])
            row |= {"Ours %" + word: found.estimate, "t" + word: found.t}
        rows.append(row)
    return pd.DataFrame(rows)


def period_table(study, returns: pd.Series) -> pd.DataFrame:
    """The main effect in the blocks of the figure, counted from the end of the paper's sample."""
    rows, table = [], ahead(returns, 1)
    age = (table.index - study.sample[1]).total_seconds() / (365.25 * 86400.0 * study.design["figure"]["block_years"])
    block = np.where(age <= 0, np.ceil(age) - 1, np.floor(age)).astype(int)
    for k in np.unique(block):
        part = table[block == k]
        if len(part) < 26:
            continue
        found = slope(part[0].to_numpy(), part[1].to_numpy())
        rows.append({"Weeks": f"{part.index[0]:%Y-%m} to {part.index[-1]:%Y-%m}", "Number": len(part), "Slope": found.estimate, "t": found.t,
                     "Average week %": 100.0 * part[0].mean(), "Standard deviation of a week %": 100.0 * part[0].std()})
    return pd.DataFrame(rows)


def weekday_table(study, days: pd.DataFrame) -> pd.DataFrame:
    """The main effect for weeks that end on another day at the same hour."""
    rows = []
    for name in ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"):
        table, row = ahead(by_week(days, name[:3].upper())["return"], 1), {"Weeks end on": name}
        for word, mask in open_windows(study, table.index).items():
            found = slope(table[0].to_numpy()[mask], table[1].to_numpy()[mask])
            row |= {"Slope" + word: found.estimate, "t" + word: found.t}
        rows.append(row)
    return pd.DataFrame(rows)


def largest_weeks(study, returns: pd.Series, signal: pd.Series, name: str, number: int = 5) -> pd.DataFrame:
    """The weeks of the paper's sample that add most to the slope of a week's return on a signal known before it."""
    table = pd.DataFrame({"next": returns, "signal": signal}).dropna()
    table = table[study.windows(table.index)["in_sample"]]
    part = (table["signal"] - table["signal"].mean()) * (table["next"] - table["next"].mean())
    out = pd.DataFrame({"Week to": (table.index - pd.Timedelta(days=7)).strftime("%Y-%m-%d"), name: table["signal"],
                        "Next week %": 100.0 * table["next"], "Share of the slope %": 100.0 * part / part.sum()})
    out = out.nlargest(number, "Share of the slope %")
    return out.assign(**{"Together %": out["Share of the slope %"].cumsum()})


def tables(study):
    days, printed = coin(study), study.design["published"]
    weeks = by_week(days)
    unusual = unusual_attention(attention(study))
    return {
        "groups": group_table(study, weeks),
        "weeks_later": horizon_table(study, weeks["return"], printed["slope_by_week"], 8, "Weeks later"),
        "days_later": horizon_table(study, days["PriceUSD"].pct_change(), printed["slope_by_day"], 7, "Days later"),
        "attention_later": attention_table(study, weeks["return"], unusual, 8),
        "periods": period_table(study, weeks["return"]),
        "weekdays": weekday_table(study, days),
        "largest_weeks": largest_weeks(study, weeks["return"], 100.0 * weeks["return"].shift(1), "That week %"),
        "largest_attention": largest_weeks(study, weeks["return"], unusual, "Extra readers per day"),
    }
