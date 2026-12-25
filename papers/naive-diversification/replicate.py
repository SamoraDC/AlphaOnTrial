"""
DeMiguel, Garlappi and Uppal (2009): equal weights against portfolios optimised on past returns.

Every portfolio is built by the authors' own program (``authors.py``, ``portfolios.m``). The months of the paper use the
authors' data files; the months before and after come from today's edition of the same library, which has been revised.
"""

import re
from typing import Dict, List, NamedTuple, Sequence, Tuple

import numpy as np
import pandas as pd

from paperlab import library, stats
from paperlab.stats import Test
from paperlab.study import Effect

DATA_SETS = ["S&P sectors", "Industry", "International", "MKT/SMB/HML", "FF-1-factor", "FF-4-factor"]  # in the order of Table 3
UPDATED = ["Industry", "MKT/SMB/HML", "FF-1-factor", "FF-4-factor"]  # those the library still updates

RULES = {  # the names of the paper
    "1/N": "Equal weights",
    "mv": "Mean-variance",
    "bs": "Mean-variance, averages shrunk (Bayes-Stein)",
    "dm": "Mean-variance, partly trusting a factor model",
    "min": "Least variance",
    "vw": "The market portfolio",
    "mp": "Mean-variance with one hidden factor",
    "mv-c": "Mean-variance, no short sales",
    "bs-c": "Bayes-Stein, no short sales",
    "min-c": "Least variance, no short sales",
    "g-min-c": "Least variance, every weight at least half of 1/N",
    "mv-min": "Mean-variance mixed with least variance",
    "ew-min": "Equal weights mixed with least variance",
    "mv with cash": "Mean-variance, free to hold cash or borrow",
}
MODELS = [rule for rule in RULES if rule not in ("1/N", "mv with cash")]  # the 12 reported in Table 3

# ------------------------------------------------------------------- the data


def parse(text: str) -> pd.DataFrame:
    """One of their files: date, Treasury bill, assets above it, factors last; decimals, a few cells are empty."""
    rows = [re.split(r" *\t *| +", line.strip(" ")) for line in text.splitlines()[1:] if line.strip()]
    table = pd.DataFrame([[float(cell) if cell else np.nan for cell in row] for row in rows])
    table.index = pd.to_datetime(table.pop(0).astype(int).astype(str).str[:6], format="%Y%m") + pd.offsets.MonthEnd(0)
    return table


def authors_data(study) -> Dict[str, pd.DataFrame]:
    """The data sets of Table 3 as the authors used them; those of the library start in July 1963."""
    program = study.module("authors")
    files = program.archive(study)
    tables = {name: parse(files.read(f"DGU_Replication_Code_and_Data/Data/{program.DATA_SETS[name].file}").decode("latin-1"))
              for name in DATA_SETS}
    return {name: study.visible(table["1963-07":]) for name, table in tables.items()}


def corrected(tables: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    """The two data sets that hold SMB and HML, with the signs that five editions of the library from 2005 to 2020 give in February 2000."""
    month, out = pd.Timestamp("2000-02-29"), {}
    for name, first in (("MKT/SMB/HML", 1), ("FF-4-factor", 21)):  # the column of SMB; HML is the next
        out[name] = tables[name].copy()
        out[name].loc[month, out[name].columns[first:first + 2]] *= -1.0
    return out


def todays_data(study) -> Dict[str, pd.DataFrame]:
    """The same data sets from the library, from the first month of each."""
    factors, industries, stocks, momentum = (study.visible(library.french(name)) for name in (
        "F-F_Research_Data_Factors", "10_Industry_Portfolios", "25_Portfolios_5x5", "F-F_Momentum_Factor"))
    bill, market, both = factors["RF"], factors["Mkt-RF"], factors[["SMB", "HML"]]
    without_largest = stocks.iloc[:, :20].sub(bill, axis=0)  # as the paper; the fifth size group comes last
    return {
        "Industry": pd.concat([bill, industries.sub(bill, axis=0), market], axis=1).dropna(),
        "MKT/SMB/HML": pd.concat([bill, both, market], axis=1).dropna(),
        "FF-1-factor": pd.concat([bill, without_largest, market], axis=1).dropna(),
        "FF-4-factor": pd.concat([bill, without_largest, both, momentum, market], axis=1).dropna(),
    }


# -------------------------------------------------------------- Sharpe ratios


def sharpes(x: np.ndarray) -> np.ndarray:
    """Average over standard deviation, column by column."""
    return x.mean(axis=0) / x.std(axis=0, ddof=1)


def influence(x: np.ndarray) -> np.ndarray:
    """What each month adds to the error of the Sharpe ratio of every column (delta method, before dividing by n)."""
    ratio, z = x.mean(axis=0) / x.std(axis=0), (x - x.mean(axis=0)) / x.std(axis=0)
    return z - 0.5 * ratio * (z**2 - 1.0)


def contrast(blocks: Sequence[np.ndarray], weights: np.ndarray) -> Test:
    """
    Weighted sum of the Sharpe ratios of the rules (columns), averaged over data sets (blocks) with the same months.

    One month can carry the Sharpe ratio of a rule that borrows many times its wealth, and the error of
    ``stats.sharpe_difference`` then misses it. As for slopes in ``paperlab.stats``, the larger of two errors counts, the
    cosine one and White's with the HC3 correction, and there are never more degrees of freedom than months that carry the
    variance. ``false_alarms`` shows how often each test errs.
    """
    n = len(blocks[0])
    plain, jackknifed, carrying = np.zeros(n), np.zeros(n), np.zeros(n)
    for x in blocks:
        share = (x - x.mean(axis=0)) ** 2 / (n * x.var(axis=0))  # of the variance of each rule
        added = influence(x) / (n * len(blocks))
        plain += added @ weights
        jackknifed += (added / np.maximum(1.0 - share, 1e-6)) @ weights
        carrying += share @ np.abs(weights)
    error = np.sqrt(max(stats.long_run_covariance(plain[:, None])[0, 0] * n, np.sum(jackknifed**2)))
    freedom = min(stats.cosine_terms(n), max(carrying.sum() ** 2 / np.sum(carrying**2) - 1.0, 1.0))
    return stats.make_test(float(np.mean([sharpes(x) @ weights for x in blocks])), error, n, freedom)


def hindsight(assets: np.ndarray) -> float:
    """
    Sharpe ratio of the best portfolio of these months, chosen knowing them.

    The authors divide by a covariance matrix that is larger than the usual one, against small-sample bias; so do we.
    """
    n, k = assets.shape
    best = assets @ np.linalg.solve(np.cov(assets.T), assets.mean(axis=0))
    return float(np.sqrt((n - k - 2) / (n - 1)) * sharpes(best))


def jobson_korkie(a: np.ndarray, b: np.ndarray) -> float:
    """The paper's z statistic for equal Sharpe ratios (its footnote 16); it assumes independent normal returns."""
    n, (va, cab), (_, vb) = len(a), *np.cov(a, b)
    ma, mb, sa, sb = a.mean(), b.mean(), np.sqrt(va), np.sqrt(vb)
    theta = (2 * va * vb - 2 * sa * sb * cab + 0.5 * ma**2 * vb + 0.5 * mb**2 * va - ma * mb / (sa * sb) * cab**2) / n
    return float((sb * ma - sa * mb) / np.sqrt(theta))


# ------------------------------------------------------------------ the effects


class Months(NamedTuple):
    """The months in which every updated data set has portfolios; one array per data set, one column per rule."""

    dates: pd.DatetimeIndex
    excess: List[np.ndarray]  # above Treasury bills
    net: List[np.ndarray]  # the same after trading costs
    traded: List[np.ndarray]  # share of wealth


def after_costs(study, excess: np.ndarray, traded: np.ndarray) -> np.ndarray:
    """
    Equation (16) of the paper, with the trades as the authors' program counts them: it lets the weights of the month before
    drift with the returns of the month that begins. For 1/N in the industries the right month gives the same three digits.
    """
    return (1.0 + excess) * (1.0 - study.design["costs"]["pct_of_trade"] / 100.0 * traded) - 1.0


def every_rule(found: pd.DataFrame, what: str, name: str) -> pd.DataFrame:
    return found[[f"{name}|{what}|{rule}" for rule in RULES]].set_axis(list(RULES), axis=1)


def months_of(study, found: pd.DataFrame) -> Months:
    found = found[[f"{name}|{what}|{rule}" for name in UPDATED for what in ("excess", "traded") for rule in RULES]].dropna()
    excess, traded = ([every_rule(found, what, name).to_numpy() for name in UPDATED] for what in ("excess", "traded"))
    return Months(found.index, excess, [after_costs(study, r, t) for r, t in zip(excess, traded)], traded)


def load(study) -> Months:
    """The paper's months from the authors' files, all others from the library as it is today."""
    run, (first, last) = study.module("authors").portfolios, study.sample
    theirs, today = run(study, authors_data(study)), run(study, todays_data(study))
    outside = today[(today.index < first) | (today.index > last)]
    return months_of(study, pd.concat([theirs.loc[first:last, today.columns], outside]).sort_index())


def vector(rules: Dict[str, float]) -> np.ndarray:
    return np.array([rules.get(rule, 0.0) for rule in RULES])


CONTRASTS = {
    "equal_minus_mean_variance": vector({"1/N": 1.0, "mv": -1.0}),
    "equal_minus_all_models": vector({"1/N": 1.0, **{model: -1.0 / len(MODELS) for model in MODELS}}),
    "mean_variance_with_cash": vector({"mv with cash": 1.0, "1/N": -1.0}),
    "price_of_past_averages": vector({"min-c": 1.0, "mv-c": -1.0}),
    "least_risk_minus_equal": vector({"min-c": 1.0, "1/N": -1.0}),
    "industries_minus_market": vector({"1/N": 1.0, "vw": -1.0}),
}
INVESTABLE = "industries_minus_market"  # industry funds exist; the other data sets hold factors or small companies


def effects(study):
    months = load(study)

    def effect(id: str) -> Effect:
        chosen, places = CONTRASTS[id], [0] if id == INVESTABLE else range(len(UPDATED))
        excess, net = [months.excess[i] for i in places], [months.net[i] for i in places]
        return Effect(id, months.dates, lambda mask: contrast([x[mask] for x in excess], chosen),
                      net=(lambda mask: contrast([x[mask] for x in net], chosen)) if id == INVESTABLE else None,
                      details=lambda mask: {UPDATED[i]: float(sharpes(x[mask]) @ chosen) for i, x in zip(places, excess)})

    return [effect(id) for id in study.effects]


# ------------------------------------------------------------------- the tables

SHOWN = ["1/N", "vw", "min-c", "mv-c", "mv", "mv with cash"]
MAIN = CONTRASTS["equal_minus_mean_variance"]


def table_3(study, data: Dict[str, pd.DataFrame], found: pd.DataFrame) -> pd.DataFrame:
    """Every number of Table 3 next to what the authors' program gives here with the authors' files."""
    printed, printed_p, rows = study.design["published"]["table3"], study.design["published"]["table3_p"], []
    for j, name in enumerate(DATA_SETS):
        returns = every_rule(found, "excess", name).dropna()
        ours = dict(zip(RULES, sharpes(returns.to_numpy())))
        ours["mv (in sample)"] = hindsight(data[name].loc[returns.index].iloc[:, 1:].to_numpy())
        for rule in printed:
            p = [None, None]
            if rule in printed_p:
                z = jobson_korkie(returns["1/N"].to_numpy(), returns[rule].to_numpy())
                p = [printed_p[rule][j], stats.tail(abs(z))]
            rows.append((name, rule, printed[rule][j], ours[rule], *p))
    return pd.DataFrame(rows, columns=["Data set", "Rule", "Published", "Ours", "Published p", "Our p"])


def usual(blocks: Sequence[np.ndarray], weights: np.ndarray) -> Test:
    """The same difference with the cosine error alone, as in ``stats.sharpe_difference``."""
    n = len(blocks[0])
    by_month = np.mean([influence(x) @ weights for x in blocks], axis=0) / n
    return stats.influence_test(float(np.mean([sharpes(x) @ weights for x in blocks])), by_month, np.ones(n, bool), n)


def made_up_market(rng: np.random.Generator, assets: np.ndarray, months: int, window: int) -> np.ndarray:
    """1/N and mv on independent normal returns that have the averages and covariances of ``assets``."""
    shocks = rng.standard_normal((window + months, assets.shape[1]))
    r = assets.mean(axis=0) + shocks @ np.linalg.cholesky(np.cov(assets.T)).T
    past = np.lib.stride_tricks.sliding_window_view(r, window, axis=0)[:-1]  # month held, asset, month of the window
    mean = past.mean(axis=2)
    dev = past - mean[:, :, None]
    wanted = np.linalg.solve(dev @ dev.transpose(0, 2, 1) / window, mean[:, :, None])[:, :, 0]
    return np.column_stack([r[window:].mean(axis=1), np.sum(wanted * r[window:], axis=1) / np.abs(wanted.sum(axis=1))])


def false_alarms(data: Dict[str, pd.DataFrame], blocks: Sequence[np.ndarray], window: int, samples: int = 300) -> pd.DataFrame:
    """
    How often a 95% interval for 1/N minus mv misses the right answer, which should be about 5%.

    First in made-up markets, where the right answer is the average over all histories. Then with the returns of
    the sample, moved so that every rule has the same Sharpe ratio and drawn anew in stretches of 12 months: a
    harder case, because it treats the one most violent month of 31 years as an ordinary event.
    """
    rng, n, rows = np.random.default_rng(1), len(blocks[0]), []
    simple = np.array([1.0, -1.0])

    def missed(histories: list, chosen: np.ndarray, truth: float) -> List[float]:
        intervals = [np.array([test(h, chosen).interval() for h in histories]) for test in (usual, contrast)]
        return [100.0 * float(np.mean((i[:, 0] > truth) | (i[:, 1] < truth))) for i in intervals]

    for name in ("Industry", "FF-4-factor"):
        for months in (n, 120):
            made = [[made_up_market(rng, data[name]["1963-07":].iloc[:, 1:].to_numpy(), months, window)] for _ in range(samples)]
            truth = np.mean([sharpes(history[0]) @ simple for history in made])
            rows.append((f"Made-up market like {name}", months, *missed(made, simple, truth)))
    equal = [(x - x.mean(axis=0)) + 0.15 * x.std(axis=0, ddof=1) for x in blocks]
    picks = [(rng.integers(0, n, n // 12 + 1)[:, None] + np.arange(12)).ravel()[:n] % n for _ in range(samples)]
    rows.append(("The four data sets, drawn anew", n, *missed([[x[rows_] for x in equal] for rows_ in picks], MAIN, 0.0)))
    return pd.DataFrame(rows, columns=["Returns", "Months", "Usual test %", "Test used here %"])


def heaviest(returns: np.ndarray) -> Tuple[int, float]:
    """The month with the largest part of the variance, and that part."""
    share = (returns - returns.mean()) ** 2 / np.sum((returns - returns.mean()) ** 2)
    return int(np.argmax(share)), float(share.max())


def tables(study):
    theirs, today, run = authors_data(study), todays_data(study), study.module("authors").portfolios
    first, last = study.sample
    all_theirs, months = run(study, theirs), load(study)
    sample, later = (months.dates >= first) & (months.dates <= last), months.dates > last
    paper = Months(months.dates[sample], *([x[sample] for x in blocks] for blocks in months[1:]))
    signs = months_of(study, run(study, {**{name: theirs[name] for name in UPDATED}, **corrected(theirs)})).excess
    revised = months_of(study, run(study, today)[first:last]).excess
    printed, columns = study.design["published"]["table3"], [DATA_SETS.index(name) for name in UPDATED]
    average = lambda blocks: np.mean([sharpes(x) for x in blocks], axis=0)  # noqa: E731

    rules = pd.DataFrame({
        "Rule": list(RULES.values()),
        "Published": [np.mean([printed[r][j] for j in columns]) if r in printed else np.nan for r in RULES],
        "Ours": average(paper.excess),
        "After costs": average(paper.net),
        "Traded per month %": 100.0 * np.mean([x.mean(axis=0) for x in paper.traded], axis=0),
        "With today's library": average(revised),
    }, index=list(RULES))
    rules.loc["mv with cash", "Published"] = np.mean(study.design["published"]["with_cash"])

    column = list(RULES).index("mv")
    heavy = [heaviest(x[:, column]) for x in paper.excess]
    differences = pd.DataFrame({
        "Published": [printed["1/N"][j] - printed["mv"][j] for j in columns],
        "Ours": [sharpes(x) @ MAIN for x in paper.excess],
        "Two signs corrected": [sharpes(x) @ MAIN for x in signs],
        "Today's library": [sharpes(x) @ MAIN for x in revised],
        "Without the heaviest month": [sharpes(np.delete(x, month, axis=0)) @ MAIN for x, (month, _) in zip(paper.excess, heavy)],
    }, index=UPDATED)
    if not study.sealed:
        rules["After the sample"] = average([x[later] for x in months.excess])
        rules["After the sample and costs"] = average([x[later] for x in months.net])
        differences["After the sample"] = [sharpes(x[later]) @ MAIN for x in months.excess]
    differences.loc["Average"] = differences.mean()
    carried = pd.DataFrame({
        "Heaviest month": [paper.dates[month].strftime("%Y-%m") for month, _ in heavy],
        "Return of mv in it %": [100.0 * x[month, column] for x, (month, _) in zip(paper.excess, heavy)],
        "Share of its variance %": [100.0 * share for _, share in heavy],
    }, index=UPDATED)
    return {
        "table3": table_3(study, theirs, all_theirs), "rules": rules.loc[SHOWN], "all_rules": rules,
        "by_data_set": differences.join(carried).rename_axis("Data set").reset_index(),
        "false_alarms": false_alarms({name: x[:last] for name, x in today.items()}, paper.excess,
                                     study.design["method"]["window_months"]),
    }
