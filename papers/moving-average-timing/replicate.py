"""Faber (2007): hold an asset while it is above the average of its last ten month-ends, otherwise Treasury bills."""

import zipfile

import numpy as np
import pandas as pd

from paperlab import library, sources, stats
from paperlab.study import Effect, mean_effect

NAREIT = "https://www.reit.com/sites/default/files/returns/MonthlyHistoricalReturns.xls"
CLASSES = ["US stocks", "Foreign stocks", "Bonds", "Commodities", "Real estate"]
PAPER = {  # Table 2 of the working paper: buy and hold, rule
    "Return, % per year": (9.75, 10.66),
    "Standard deviation of yearly returns, %": (19.91, 15.38),
    "Sharpe ratio from these two and 4%": (0.29, 0.43),
    "Largest loss from a peak, %": (-83.66, -49.98),
    "Ulcer index, %": (20.33, 11.70),
}
TABLE_7 = (  # its yearly returns of the five classes in equal parts, 1976 to 2005: without and with the rule
    [15.04, 8.24, 13.65, 17.89, 18.95, -3.34, 21.34, 17.97, 9.43, 26.58, 25.50, 8.53, 18.46, 19.25, -1.10, 18.19, 3.88, 11.90, 1.76, 22.74,
     19.32, 9.96, -0.49, 14.16, 12.73, -9.74, 2.09, 25.70, 17.44, 11.74],
    [15.95, 7.17, 11.94, 14.63, 12.69, 4.57, 22.10, 15.74, 6.92, 26.17, 21.52, 11.86, 11.83, 18.15, 4.92, 6.33, 4.73, 12.81, 2.49, 21.72,
     19.26, 9.94, 7.44, 13.12, 13.76, 3.10, 3.33, 20.52, 15.08, 8.21])


# ------------------------------------------------------------------ the data


def stocks_and_bills(study) -> pd.DataFrame:
    """S&P composite with dividends and the bill rate; before 1926 prices are averages of the month."""
    raw = study.visible(library.goyal_welch())
    built = (raw["Index"] + raw["D12"].shift(1) / 12.0) / raw["Index"].shift(1) - 1.0  # last month's dividend rate: no look-ahead
    return pd.DataFrame({"US stocks": raw["CRSP_SPvw"].fillna(built), "Bills": raw["Rfree"]}).dropna()


def bond_returns(par_yield: pd.Series, years: float = 10.0) -> pd.Series:
    """Buy a new bond at par each month-end and sell it a month later at the new yield; coupons twice a year, yields in decimals."""
    coupon, rate, n = par_yield.shift(1), par_yield / 2.0, 2.0 * years
    passed = 1.0 / 6.0  # one month in half-years: every payment is that much nearer
    annuity = (1.0 - (1.0 + rate) ** -n) / rate
    return (1.0 + rate) ** passed * (coupon / 2.0 * annuity + (1.0 + rate) ** -n) - 1.0


def bonds(study) -> pd.Series:
    """Ten-year Treasury bonds, from the par yields of the Federal Reserve."""
    daily = study.visible(library.fed_yields())["SVENPY10"].dropna() / 100.0
    month_end = daily.groupby(daily.index + pd.offsets.MonthEnd(0)).last()
    return bond_returns(month_end).dropna()


def parse_international(text: str) -> pd.Series:
    """The first table of French's international files: value-weighted dollar returns, column Mkt."""
    rows = {}
    for line in text.splitlines():
        cells = line.split()
        if len(cells) > 1 and len(cells[0]) == 6 and cells[0].isdigit():
            rows[pd.Timestamp(f"{cells[0][:4]}-{cells[0][4:]}-01") + pd.offsets.MonthEnd(0)] = float(cells[1]) / 100.0
        elif rows:
            break
    return pd.Series(rows)


def foreign_stocks(study) -> pd.Series:
    file = sources.fetch(library.FRENCH.format(name="F-F_International_Indices").replace("_CSV.zip", ".zip"))
    with zipfile.ZipFile(file) as archive:
        return study.visible(parse_international(archive.read("Ind_all.Dat").decode("latin-1")))


def real_estate(study) -> pd.Series:
    """Total return of all listed US real estate investment trusts."""
    raw = pd.read_excel(sources.fetch(NAREIT), sheet_name="Index Data", header=None)
    dates = pd.to_datetime(raw.iloc[:, 0].where(raw.iloc[:, 0].map(lambda v: hasattr(v, "year"))), errors="coerce")
    found = pd.to_numeric(raw.iloc[:, 1][dates.notna()], errors="coerce")
    found.index = pd.DatetimeIndex(dates.dropna()) + pd.offsets.MonthEnd(0)
    return study.visible(found.dropna() / 100.0)


def total_returns(study) -> pd.DataFrame:
    """Monthly returns with income of the five classes and of bills."""
    frame = stocks_and_bills(study)
    futures = study.visible(library.aqr("Commodities-for-the-Long-Run-Index-Level-Data-Monthly", "Commodities for the Long Run"))
    frame["Foreign stocks"] = foreign_stocks(study)
    frame["Bonds"] = bonds(study)
    frame["Commodities"] = futures["Excess return of equal-weight commodities portfolio"] + frame["Bills"]
    frame["Real estate"] = real_estate(study)
    return frame


# ------------------------------------------------------------------- the rule


def invested(returns: pd.Series, months: int) -> pd.Series:
    """1 in the months that follow a month-end above the average of the last ``months`` month-ends, 0 in the others."""
    known = returns.dropna()
    level = (1.0 + known).cumprod()
    above = (level > level.rolling(months).mean()).astype(float).where(level.rolling(months).count() >= months)
    return above.shift(1).dropna()


def timed(returns: pd.Series, bills: pd.Series, months: int) -> pd.DataFrame:
    """Return above bills of the asset, whether the rule holds it, and the share of money that it moves."""
    held = invested(returns, months)
    frame = pd.DataFrame({"market": returns - bills, "held": held}).dropna()
    frame["moved"] = frame["held"].diff().abs().fillna(0.0)
    return frame


# ------------------------------------------------- calmer than a rule that is out at random


def _calmer(m: np.ndarray) -> float:
    """From the means of x, x^2, s, s x and s x^2: volatility of a random rule minus that of the rule, over that of the market."""
    mean, square, share, kept, kept_square = m
    variance = square - mean**2
    chance = share * variance + share * (1.0 - share) * mean**2
    return float((np.sqrt(chance) - np.sqrt(kept_square - kept**2)) / np.sqrt(variance))


def _moments(market: np.ndarray, held: np.ndarray) -> np.ndarray:
    return np.column_stack([market, market**2, held, held * market, held * market**2])


def _influence(market: np.ndarray, held: np.ndarray) -> np.ndarray:
    """How much each month moves the number (delta method, derivatives by small steps)."""
    moments = _moments(market, held)
    center = moments.mean(axis=0)
    steps = np.diag(1e-5 * np.maximum(np.abs(center), 1e-6))
    gradient = np.array([(_calmer(center + h) - _calmer(center - h)) / (2.0 * h.max()) for h in steps])
    return (moments - center) @ gradient / len(moments)


def calmer_test(pairs) -> "stats.Test | None":
    """
    Volatility saved beyond a rule that is out as often but at random, averaged over (market, held) pairs on the same dates.

    A random rule with share p has the variance p v + p (1 - p) m^2. None when a rule was never in or never out.
    """
    if any(held.mean() in (0.0, 1.0) for _, held in pairs):
        return None
    n = len(pairs[0][0])
    estimate = np.mean([_calmer(_moments(x, s).mean(axis=0)) for x, s in pairs])
    influence = np.mean([_influence(x, s) for x, s in pairs], axis=0)
    return stats.influence_test(estimate, influence, np.ones(n, bool), n).scaled(100.0)


def in_and_out(frame: pd.DataFrame) -> dict:
    """What the market did while the rule was in and while it was out."""
    x, s = frame["market"] * 100.0, frame["held"] == 1.0
    return {"time_invested_pct": s.mean() * 100.0, "volatility_cut_pct": (1.0 - (x * s).std() / x.std()) * 100.0,
            "volatility_in": x[s].std() * 12**0.5, "volatility_out": x[~s].std() * 12**0.5,
            "mean_in": x[s].mean(), "mean_out": x[~s].mean()}


def needed(x: np.ndarray, s: np.ndarray) -> float:
    """The theorem: how many times the variance inside the variance outside must be, if the average return were the same in both."""
    share = s.mean()
    return float(1.0 + 1.0 / share + x.mean() ** 2 / share / x[s == 1.0].var(ddof=1))


def break_even(frame: pd.DataFrame) -> float:
    """Cost in % of the money moved at which the rule has the Sharpe ratio of buy and hold; negative if it is lower even without."""
    x, rule, moved = frame["market"], frame["held"] * frame["market"], frame["moved"]
    low, high = -0.2, 0.2
    for _ in range(60):
        middle = (low + high) / 2.0
        low, high = (middle, high) if stats.sharpe(rule - middle * moved) > stats.sharpe(x) else (low, middle)
    return middle * 100.0


# ---------------------------------------------------------------- the effects


def portfolio(study, returns: pd.DataFrame) -> tuple:
    """The five classes on the months for which all of them have a signal."""
    months = study.design["rule"]["months"]
    each = {name: timed(returns[name], returns["Bills"], months) for name in CLASSES}
    common = sorted(set.intersection(*(set(f.index) for f in each.values())))
    return {name: f.loc[common] for name, f in each.items()}, pd.DatetimeIndex(common)


def effects(study):
    returns = total_returns(study)
    cost = study.design["costs"]["one_way_pct"] / 100.0
    stocks = timed(returns["US stocks"], returns["Bills"], study.design["rule"]["months"])
    x, s = stocks["market"].to_numpy(), stocks["held"].to_numpy()
    net = s * x - cost * stocks["moved"].to_numpy()
    each, common = portfolio(study, returns)
    pairs = [(f["market"].to_numpy(), f["held"].to_numpy()) for f in each.values()]
    holding = np.mean([m for m, _ in pairs], axis=0)
    timing = np.mean([m * h for m, h in pairs], axis=0)
    timing_net = timing - cost * np.mean([f["moved"].to_numpy() for f in each.values()], axis=0)
    out = stocks["held"] == 0.0
    return [
        Effect("sharpe_gain", stocks.index, lambda mask: stats.sharpe_difference((s * x)[mask], x[mask], 12.0),
               net=lambda mask: stats.sharpe_difference(net[mask], x[mask], 12.0),
               details=lambda mask: {"hold": stats.sharpe(x[mask], 12.0), "rule": stats.sharpe((s * x)[mask], 12.0),
                                     "break_even_cost_pct": break_even(stocks[mask]),
                                     "round_trips_per_year": stocks["moved"][mask].mean() * 6.0}),
        Effect("calmer_than_chance", stocks.index, lambda mask: calmer_test([(x[mask], s[mask])]),
               details=lambda mask: in_and_out(stocks[mask])),
        mean_effect("loss_avoided", -stocks["market"][out]),
        Effect("five_classes_calmer", common, lambda mask: calmer_test([(m[mask], h[mask]) for m, h in pairs])),
        Effect("five_classes_sharpe", common, lambda mask: stats.sharpe_difference(timing[mask], holding[mask], 12.0),
               net=lambda mask: stats.sharpe_difference(timing_net[mask], holding[mask], 12.0),
               details=lambda mask: {"hold": stats.sharpe(holding[mask], 12.0), "rule": stats.sharpe(timing[mask], 12.0)}),
    ]


# ----------------------------------------------------------------- the tables


def measures(wealth: np.ndarray) -> np.ndarray:
    """The numbers of ``PAPER`` for each row of monthly growth factors; the first month must be a January."""
    level = np.cumprod(wealth, axis=1)
    years = wealth.shape[1] // 12
    yearly = wealth[:, : years * 12].reshape(len(wealth), years, 12).prod(axis=2) - 1.0
    growth = (level[:, -1] ** (12.0 / wealth.shape[1]) - 1.0) * 100.0
    spread = yearly.std(axis=1, ddof=1) * 100.0
    peak = np.maximum(np.maximum.accumulate(level, axis=1), 1.0)
    depth = (level / peak - 1.0) * 100.0
    return np.column_stack([growth, spread, (growth - 4.0) / spread, depth.min(axis=1), np.sqrt((depth**2).mean(axis=1))])


BETTER = np.array([1.0, -1.0, 1.0, 1.0, -1.0])  # whether more of a measure is better; losses are negative


def against_chance(study, returns: pd.DataFrame, first: str, last: str) -> pd.DataFrame:
    """
    The rule against itself with its months in and out moved along the calendar, by every possible number of months.

    The moved rule is out equally often and for spells of the same length, but at times that have nothing to do with the market.
    """
    frame = timed(returns["US stocks"], returns["Bills"], study.design["rule"]["months"])[first:last]
    x, s = frame["market"].to_numpy(), frame["held"].to_numpy()
    bills = returns["Bills"].reindex(frame.index).to_numpy()
    found = measures(1.0 + bills + np.array([np.ones(len(s)), s]) * x)
    moved = np.array([np.roll(s, k) for k in range(1, len(s))])
    chance = np.vstack([measures(1.0 + bills + part * x) for part in np.array_split(moved, 8)])
    good = (chance * BETTER >= found[1] * BETTER).mean(axis=0) * 100.0
    return pd.DataFrame({"Hold": found[0], "Rule": found[1], "Rule at random times": np.median(chance, axis=0),
                         "Random times as good %": good}, index=list(PAPER))


def table_of_measures(study, returns: pd.DataFrame) -> pd.DataFrame:
    """Table 2 of the paper, ours, and the same for the later years."""
    table = pd.DataFrame(PAPER, index=["Paper hold", "Paper rule"]).T
    table = table.join(against_chance(study, returns, "1900-01", "2005-12"))
    if not study.sealed:
        last = returns["US stocks"].dropna().index[-1]
        table = table.join(against_chance(study, returns, "2006-01", f"{last:%Y-%m}").add_prefix("Later: "))
    return table.rename_axis("Measure").reset_index()


def table_by_class(study, returns: pd.DataFrame) -> pd.DataFrame:
    """Return above bills in % per month and volatility in % per year while the rule was in and while it was out."""
    each, common = portfolio(study, returns)
    stocks = timed(returns["US stocks"], returns["Bills"], study.design["rule"]["months"])
    end, rows = study.sample[1], []

    def row(frame: pd.DataFrame) -> dict:
        found, x, s = in_and_out(frame), frame["market"].to_numpy(), frame["held"].to_numpy()
        return {"Time in %": found["time_invested_pct"], "Return in": found["mean_in"], "Return out": found["mean_out"],
                "Volatility in": found["volatility_in"], "Volatility out": found["volatility_out"],
                "Variance out / in": (found["volatility_out"] / found["volatility_in"]) ** 2, "Needed": needed(x, s),
                "Saved beyond chance %": calmer_test([(x, s)]).estimate, "t of saved": calmer_test([(x, s)]).t,
                "Sharpe gain": stats.sharpe(s * x, 12.0) - stats.sharpe(x, 12.0)}

    crash = (stocks.index.year >= 1929) & (stocks.index.year <= 1939)  # the stormiest years, chosen after seeing the sample
    spans = [("US stocks, 1900 to 1925", stocks["1900":"1925"], None), ("US stocks, 1926 to 2005", stocks["1926":"2005"], stocks),
             ("US stocks, 1929 to 1939", stocks[crash], None),
             ("US stocks, 1900 to 2005 without 1929 to 1939", stocks[~crash]["1900":"2005"], None)]
    spans += [(f"{name}, {common[0]:%Y-%m} to 2005", f[:end], None if name == "US stocks" else f) for name, f in each.items()]
    for name, sample, whole in spans:
        rows.append({"Asset": name, **row(sample)})  # the later columns stay empty where another line shows the same asset
        if whole is not None and not study.sealed:
            rows[-1].update({f"Later: {k}": v for k, v in row(whole[whole.index > end]).items()})
    return pd.DataFrame(rows)


def table_of_portfolio(study, returns: pd.DataFrame) -> pd.DataFrame:
    """Five classes in equal parts, 1976 to 2005: the paper's yearly returns in its Table 7 against ours."""
    each, common = portfolio(study, returns)
    bills = returns["Bills"].reindex(common)
    ours = {"hold": sum(f["market"] for f in each.values()) / 5.0 + bills,
            "rule": sum(f["market"] * f["held"] for f in each.values()) / 5.0 + bills, "bills": bills}
    yearly = {k: ((1.0 + v["1976":"2005"]).groupby(v["1976":"2005"].index.year).prod() - 1.0) * 100.0 for k, v in ours.items()}
    columns = {}
    for name, printed in (("hold", TABLE_7[0]), ("rule", TABLE_7[1])):
        for who, x in (("Paper", np.array(printed)), ("Ours", yearly[name].to_numpy())):
            growth, spread = (np.prod(1.0 + x / 100.0) ** (1.0 / len(x)) - 1.0) * 100.0, x.std(ddof=1)
            above = x - yearly["bills"].to_numpy()
            columns[f"{who} {name}"] = [growth, spread, (growth - 4.0) / spread, above.mean() / above.std(ddof=1),
                                         np.corrcoef(printed, yearly[name])[0, 1]]
    return pd.DataFrame({"Measure": [*list(PAPER)[:3], "Sharpe ratio from returns above bills", "Correlation, paper and ours"], **columns})


def table_of_lengths(study, returns: pd.DataFrame) -> pd.DataFrame:
    """Other lengths of the average, those of the paper's Table 4."""
    end, rows = study.sample[1], []
    later = [] if study.sealed else ["after 2005"]
    for months in (6, 8, 10, 12, 14):
        frame = timed(returns["US stocks"], returns["Bills"], months)
        for window in ["1900 to 2005", *later]:
            part = frame["1900":end] if window == "1900 to 2005" else frame[frame.index > end]
            x, s = part["market"].to_numpy(), part["held"].to_numpy()
            gain = stats.sharpe_difference(s * x, x, 12.0)
            calm = calmer_test([(x, s)])
            rows.append({"Months": months, "Window": window, "Saved beyond chance %": calm.estimate, "t of saved": calm.t,
                         "Sharpe gain": gain.estimate, "t of gain": gain.t})
    return pd.DataFrame(rows)


def made_up_market(rng: np.random.Generator, n: int, mean: float, deviation: float) -> np.ndarray:
    """Returns with calm and stormy times in which a fall says no more about the next storm than a rise of the same size."""
    shocks, out, variance = rng.standard_t(6, n + 100) / np.sqrt(1.5), np.empty(n + 100), 1.0
    for t, z in enumerate(shocks):
        out[t] = np.sqrt(variance) * z
        variance = 0.05 + 0.12 * out[t] ** 2 + 0.83 * variance
    return mean + deviation * out[100:]


def table_of_no_skill(study, returns: pd.DataFrame, runs: int = 400) -> pd.DataFrame:
    """What the saved volatility shows in made-up markets as long as the sample or 20 years, without and with its average gain."""
    x = timed(returns["US stocks"], returns["Bills"], study.design["rule"]["months"])["1900":study.sample[1]]["market"]
    rng, rows = np.random.default_rng(3), []
    for name, mean in (("none", 0.0), ("as in the sample", x.mean())):
        for n in (240, len(x)):
            tests = []
            for _ in range(runs):
                made = pd.Series(made_up_market(rng, n + 10, mean, x.std()))
                frame = timed(made, 0.0 * made, study.design["rule"]["months"])
                tests.append(calmer_test([(frame["market"].to_numpy(), frame["held"].to_numpy())]))
            tests = [t for t in tests if t is not None]
            rows.append({"Average gain": name, "Length in months": n, "Saved beyond chance %": np.mean([t.estimate for t in tests]),
                         "Interval above zero, % of markets": np.mean([t.interval()[0] > 0 for t in tests]) * 100.0,
                         "Interval below zero, % of markets": np.mean([t.interval()[1] < 0 for t in tests]) * 100.0})
    return pd.DataFrame(rows)


def tables(study):
    returns = total_returns(study)
    return {"measures": table_of_measures(study, returns), "in_and_out": table_by_class(study, returns),
            "portfolio": table_of_portfolio(study, returns), "lengths": table_of_lengths(study, returns),
            "no_skill": table_of_no_skill(study, returns)}
