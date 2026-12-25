"""Lucca and Moench (2015): the stock market rises in the day before a scheduled announcement of the Federal Reserve."""

import numpy as np
import pandas as pd

from paperlab import library, stats
from paperlab.study import Effect, mean_effect

YEAR = 252.0  # trading days
FEW = 12  # meetings; fewer say nothing
# Left out of the paper's regressions on the VIX (footnote 26) for a gain of 9.5% from 2 pm to 2 pm. From close to close that gain
# belongs to the day before. The table like_the_paper shows the slope with this meeting too.
OUTLIER = "2008-10-29"


def daily(study):
    """US market, with a mark on the days of an announcement, since 1980, and the European market; both above US bills."""
    meetings = study.module("meetings")
    factors = study.visible(library.french("F-F_Research_Data_Factors_daily"))["1980":]
    europe = study.visible(library.french("Europe_3_Factors_Daily"))["Mkt-RF"]
    days = factors[["Mkt-RF"]].rename(columns={"Mkt-RF": "market"}).dropna()
    days = days[~days.index.isin(meetings.left_out())]
    table = study.visible(meetings.scheduled())
    missing = table.index[(table.index <= days.index[-1]) & ~table.index.isin(days.index)]
    if len(missing):
        raise ValueError(f"no return on {list(missing.date)}")
    days["meeting"] = days.index.isin(table.index)
    return days, europe, table


def extra_test(market: np.ndarray, meeting: np.ndarray):
    """
    Mean on the marked days minus the mean on all others, in percent: the dummy regression (1) of the paper.

    Good and bad meetings come in runs. An error taken over all days misses that (16% false alarms with runs like those of the
    sample, on made-up data), so the meetings, one after the other, get an error of their own.
    """
    if meeting.sum() < FEW:
        return None
    return stats.difference(*(stats.mean_test(market[days] * 100.0) for days in (meeting, ~meeting)))


def sharpe_pull(x: np.ndarray) -> np.ndarray:
    """How much each day moves the Sharpe ratio per day (delta method)."""
    z = (x - x.mean()) / x.std()
    return (z - 0.5 * x.mean() / x.std() * (z**2 - 1.0)) / len(x)


def sharpe_gain(market: np.ndarray, meeting: np.ndarray):
    """Yearly Sharpe ratio of holding the market on the marked days and bills otherwise, minus that of holding it always."""
    if meeting.sum() < FEW:
        return None
    held = np.where(meeting, market, 0.0)
    pull = np.sqrt(YEAR) * (sharpe_pull(held) - sharpe_pull(market))
    return stats.influence_test(stats.sharpe(held, YEAR) - stats.sharpe(market, YEAR), pull, meeting, len(market))


def against_fear(study, days: pd.DataFrame, without: str = OUTLIER) -> pd.DataFrame:
    """Return on each meeting day in percent, and the VIX at the close two trading days before in standard deviations of the sample."""
    vix = study.visible(library.fred("VIXCLS")).reindex(days.index).shift(2)
    table = pd.DataFrame({"gain": days["market"] * 100.0, "vix": vix})[days["meeting"]].dropna()
    table = table[table.index != pd.Timestamp(without)]
    first, last = study.sample
    return table.assign(vix=table["vix"] / table["vix"][first:last].std())  # the size of a step is fixed in the sample


def effects(study):
    days, europe, meetings = daily(study)
    market, marked = days["market"].to_numpy(), days["meeting"].to_numpy()
    on_the_day = days["market"][marked]
    fear = against_fear(study, days)
    gain, vix = fear["gain"].to_numpy(), fear["vix"].to_numpy()
    around = meetings["around"].reindex(on_the_day.index).dropna() / 100.0
    without = (1.0 + on_the_day[around.index]) / (1.0 + around) - 1.0
    return [
        mean_effect("meeting_day", on_the_day, net=on_the_day - study.design["costs"]["pct_round_trip"] / 100.0),
        Effect("against_other_days", days.index, lambda mask: extra_test(market[mask], marked[mask])),
        mean_effect("without_announcement", without),
        mean_effect("europe_before_news", europe[europe.index.isin(on_the_day.index)]),
        Effect("more_when_afraid", fear.index, lambda mask: stats.regression(gain[mask], vix[mask])[1]),
        Effect("sharpe_gain", days.index, lambda mask: sharpe_gain(market[mask], marked[mask])),
    ]


def share_row(name: str, days: pd.DataFrame) -> dict:
    """
    What decides whether a calendar beats holding always (theorem calendar_beats_always_iff), and how much of the capacity to
    bear risk would have to step aside if that alone made the premium (theorem absent_share).
    """
    market, marked = days["market"].to_numpy(), days["meeting"].to_numpy()
    on, off = market[marked], market[~marked]
    held = np.where(marked, market, 0.0)
    risk, rest = (len(part) * part.var(ddof=1) for part in (on, off))
    price, usual = (part.mean() / part.var(ddof=1) for part in (on, off))
    absent = 100.0 * (1.0 - usual / price) if price > usual > 0 else np.nan  # says nothing when other days lose
    return {"Days": name, "Meetings": len(on), "Premium on meeting days %": 100.0 * on.sum() / market.sum(),
            "Variance on them %": 100.0 * risk / (risk + rest), "Share needed %": 100.0 * np.sqrt(risk / (risk + rest)),
            "Sharpe, only these days": stats.sharpe(held, YEAR), "Sharpe, always": stats.sharpe(market, YEAR),
            "Gain on another day %": 100.0 * off.mean(), "Capacity absent %": absent}


def shares(study, days: pd.DataFrame) -> pd.DataFrame:
    first, last = study.sample
    parts = [("1980 to 1993", days[:"1993"]), ("The paper's sample", days[first:last])]
    if not study.sealed:
        parts += [("After the sample", days[days.index > last]), ("After publication", days[days.index > study.publication])]
    return pd.DataFrame([share_row(name, part) for name, part in parts])


def around_the_day(study, days: pd.DataFrame, europe: pd.Series) -> pd.DataFrame:
    """Mean return from three trading days before the announcement to three days after it, with its t-statistic."""
    first, last = study.sample
    windows = [("sample", first, last)]
    if not study.sealed:
        windows.append(("later", last, None))
    rows = []
    for offset in range(-3, 4):
        row = {"Trading day": f"{offset:+d}" if offset else "0"}
        for name, start, end in windows:
            for market, returns in (("US", days["market"]), ("Europe", europe)):
                places = np.flatnonzero(returns.index.isin(days.index[days["meeting"]])) + offset
                chosen = returns.iloc[places[(places >= 0) & (places < len(returns))]]
                test = stats.mean_test(chosen[(chosen.index > start) & (chosen.index <= (end or chosen.index[-1]))].to_numpy() * 100.0)
                row |= {f"{market}, {name} %": test.estimate, f"t {market}, {name}": test.t}
        rows.append(row)
    return pd.DataFrame(rows)


def press_conferences(study, days: pd.DataFrame, europe: pd.Series, meetings: pd.DataFrame) -> pd.DataFrame:
    """Later literature says that the drift moved to meetings with a press conference. They began in April 2011."""
    later = meetings[(meetings.index > study.sample[1]) & (meetings.index <= days.index[-1])]
    until, since = later[later.index < "2019"], later[later.index >= "2019"]
    groups = [("2011 to 2018, press conference", until[until["press"]]), ("2011 to 2018, none", until[~until["press"]]),
              ("since 2019, press conference at each", since)]
    rows = []
    for name, group in groups:
        us, other = (stats.mean_test(x[x.index.isin(group.index)].to_numpy() * 100.0) for x in (days["market"], europe))
        rows.append({"Meetings": name, "Number": us.n, "US market %": us.estimate, "t": us.t, "European market %": other.estimate, "t Europe": other.t})
    return pd.DataFrame(rows)


def white_test(y: np.ndarray, x: np.ndarray):
    """Slope of a regression and its t with the Huber-White error of the paper, which treats the meetings as unrelated."""
    design = np.column_stack([np.ones(len(y)), x])
    pull = np.linalg.pinv(design)
    beta = pull @ y
    return beta[1], beta[1] / np.sqrt(np.sum((pull[1] * (y - design @ beta)) ** 2))


def like_the_paper(study, days: pd.DataFrame) -> pd.DataFrame:
    """The paper's own measures on our data: log returns, its standard errors, its sample."""
    first, last = study.sample
    factors = study.visible(library.french("F-F_Research_Data_Factors_daily"))
    log = 100.0 * (np.log1p(factors["Mkt-RF"] + factors["RF"]) - np.log1p(factors["RF"])).reindex(days.index)
    sample, longer = days[first:last], days[:last]
    y, marked = log[first:last].to_numpy(), sample["meeting"].to_numpy()
    on = y[marked]
    premium, others = (part.sum() / len(y) * YEAR for part in (on, y[~marked]))
    fear, every = (against_fear(study, days, without)[first:last] for without in (OUTLIER, None))
    dummy, dummy_t = white_test(y, marked.astype(float))
    long_dummy, long_t = white_test(log[:last].to_numpy(), longer["meeting"].to_numpy().astype(float))
    slope, slope_t = white_test(fear["gain"].to_numpy(), fear["vix"].to_numpy())
    with_it, with_it_t = white_test(every["gain"].to_numpy(), every["vix"].to_numpy())
    rows = [("Mean on meeting days, %", 0.36, 3.7, on.mean(), on.mean() / on.std(ddof=1) * np.sqrt(len(on))),
            ("Meeting days minus others, %", 0.35, 3.5, dummy, dummy_t),
            ("The same since 1980, %", 0.27, 3.9, long_dummy, long_t),
            ("Yearly gain on meeting days, %", 2.90, None, premium, None),
            ("Yearly gain on other days, %", 2.34, None, others, None),
            ("Share of the premium on meeting days, %", 55.3, None, 100.0 * premium / (premium + others), None),
            ("Sharpe ratio of the meeting days", 0.92, None, stats.sharpe(on, 8.0), None),
            ("Slope on the VIX, %", 0.31, 3.9, slope, slope_t),
            ("Slope on the VIX with 29 October 2008, %", None, None, with_it, with_it_t)]
    return pd.DataFrame(rows, columns=["Measure", "Paper", "t, paper", "Ours", "t, ours"])


def meetings_needed(study, days: pd.DataFrame) -> pd.DataFrame:
    """How many meetings show an effect with a probability of 80%, if they are unrelated or if they come in runs, as in the sample."""
    first, last = study.sample
    gain = days["market"][days["meeting"]][first:last].to_numpy() * 100.0
    runs = stats.mean_test(gain)
    noises = {"if unrelated": gain.std(ddof=1), "with runs": runs.std_error * np.sqrt(runs.n)}  # of one meeting

    def needed(size: float, noise: float) -> int:
        tests = (stats.make_test(size, noise / np.sqrt(n), n, stats.cosine_terms(n)) for n in range(FEW, 10**5))
        return next(test.n for test in tests if stats.power(size, test) >= 0.8)

    rows = []
    for name, share in (("As in the sample", 1.0), ("Half of it", 0.5)):
        numbers = {f"Meetings {how}": needed(share * runs.estimate, noise) for how, noise in noises.items()}
        rows.append({"Effect": name, "Gain per meeting %": share * runs.estimate, **numbers,
                     "Years if unrelated": numbers["Meetings if unrelated"] / 8.0, "Years with runs": numbers["Meetings with runs"] / 8.0})
    return pd.DataFrame(rows)


def tables(study):
    days, europe, meetings = daily(study)
    out = {"shares": shares(study, days), "around_the_day": around_the_day(study, days, europe),
           "like_the_paper": like_the_paper(study, days), "meetings_needed": meetings_needed(study, days)}
    return out if study.sealed else out | {"press_conferences": press_conferences(study, days, europe, meetings)}
