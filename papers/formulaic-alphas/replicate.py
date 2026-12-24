"""
Kakushadze (2016): the 101 formulas on all USDT futures of Binance, delisted ones included.

Every day at midnight UTC each formula ranks the contracts that trade much. Its portfolio is long the upper and short the lower
half, in proportion to the distance of the rank from the middle, and is held for a day. Orders are filled five minutes later.
"""

from functools import lru_cache
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import board, fees, ledger, stats
from paperlab.stats import Test
from paperlab.study import Effect, Study

formulas = Study(Path(__file__).parent).module("formulas")
YEAR = 365.0  # days: this market never closes
FEWEST = 10  # contracts with a value, below that a formula holds nothing
Mask = np.ndarray


class Results(NamedTuple):
    """Shares of the capital per day. Rows are days, columns formulas; NaN before the first position of a formula."""

    earned: pd.DataFrame  # prices and funding, before the cost of trading
    kept: pd.DataFrame  # after it
    turnover: pd.DataFrame
    parts: Dict[str, pd.DataFrame]  # long, short and funding
    versions: Dict[str, pd.DataFrame]  # earned under another assumption
    lean: pd.Series  # correlation of a formula with the return of the last five days
    mix: pd.DataFrame  # all formulas in equal parts, orders netted; columns of board.trade
    picked: pd.DataFrame  # the ten best of the past year in equal parts


def portfolio(value: pd.DataFrame, member: pd.DataFrame, ranked: bool = True) -> pd.DataFrame:
    """Long and short weights that add up to zero, their absolute values to one."""
    value = value.where(member)
    value = value.where(value.notna().sum(axis=1) >= FEWEST)
    return board.neutral_weights(value.rank(axis=1) if ranked else value, member)


def result(weights: pd.DataFrame, b: board.Board, costs: pd.DataFrame, delay: int = 5) -> pd.DataFrame:
    out = board.trade(weights, b, costs, delay)
    out["earned"] = out["long"] + out["short"] + out["funding"]
    started = (weights != 0).any(axis=1).cummax().reindex(out.index)
    return out.where(started)


def market(b: board.Board, coins: bool = False, from_today: bool = True) -> "formulas.Market":
    """Volume counts dollars: the number of coins says nothing across contracts, and the formulas compare volume with 'adv'."""
    fields = {name: getattr(b, name).to_numpy() for name in ("open", "high", "low", "close")}
    volume, value = b.volume.to_numpy(), b.value.to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        fields |= {"vwap": value / volume, "volume": volume if coins else value}
    return formulas.Market(fields, from_today)


def costs(study, b: board.Board) -> pd.DataFrame:
    """Basis points of what is traded: the fee of the day for a client without discount, a price step and one more."""
    rule = study.design["costs"]
    fee = pd.Series([fees.fee("binance", "futures/um", rule["client"], day).taker for day in b.close.index], b.close.index)
    return board.cost(b, 0.0, rule["extra_bp"]).add(fee, axis=0)


def everything(study) -> Results:
    return _everything(study, study.limits)


@lru_cache(maxsize=1)
def _everything(study, limits: Tuple) -> Results:
    b = board.board(study, "1D")
    member = board.universe(b, **study.design["universe"])
    member = member.loc[:, member.any()]
    cost, recent = costs(study, b), (b.close / b.close.shift(5) - 1.0).reindex_like(member).where(member).rank(axis=1)
    found: Dict[str, Dict[int, pd.Series]] = {}
    held: Dict[int, np.ndarray] = {}
    lean: Dict[int, float] = {}

    def keep(name: str, number: int, series: pd.Series) -> None:
        found.setdefault(name, {})[number] = series

    def values(source: "formulas.Market", tree: tuple) -> pd.DataFrame:
        return pd.DataFrame(source.value(tree), b.close.index, b.close.columns).reindex_like(member)

    trees = {n: tree for n, tree in formulas.formulas().items() if "cap" not in formulas.names(tree)}
    standard = market(b)
    for number, tree in trees.items():
        value = values(standard, tree)
        weights = portfolio(value, member)
        out = result(weights, b, cost)
        for name in ("earned", "net", "turnover", "long", "short", "funding"):
            keep(name, number, out[name])
        keep("an hour after the close", number, result(weights, b, cost, 60)["earned"])
        keep("weights in proportion to the value", number, result(portfolio(value, member, ranked=False), b, cost)["earned"])
        lean[number] = value.where(member).rank(axis=1).corrwith(recent, axis=1).mean()
        held[number] = weights.to_numpy(np.float32)
    del standard
    for name, other, wanted in (("volume in coins", market(b, coins=True), lambda n: any(x == "volume" or x.startswith("adv") for x in n)),
                                ("days counted from the far end", market(b, from_today=False), lambda n: n & {"ts_argmax", "ts_argmin"})):
        for number, tree in trees.items():
            if wanted(formulas.names(tree)):
                keep(name, number, result(portfolio(values(other, tree), member), b, cost)["earned"])
    tables = {name: pd.DataFrame(columns) for name, columns in found.items()}
    earned, kept = tables.pop("earned"), tables.pop("net")

    def together(share: np.ndarray) -> pd.DataFrame:
        """The formulas in the proportions of each day (days by formulas): what one buys and another sells is netted."""
        whole = sum(share[:, [i]] * held[number] for i, number in enumerate(trees))
        size = np.abs(whole).sum(axis=1, keepdims=True)
        return result(pd.DataFrame(whole / np.where(size > 0, size, 1.0), member.index, member.columns).astype(float), b, cost)

    return Results(earned, kept, tables.pop("turnover"), {name: tables.pop(name) for name in ("long", "short", "funding")}, tables,
                   pd.Series(lean), together(np.ones((len(member), len(trees)))), together(best(kept, member.index, study.design["picked"])))


def best(kept: pd.DataFrame, days: pd.DatetimeIndex, rule: Dict[str, int]) -> np.ndarray:
    """1 for the formulas that kept most in the ``past`` days, chosen anew on the first day of each month; days by formulas."""
    # a row of `kept` ends five minutes after the next midnight: on the first of a month the row of the day before is not over
    average = kept.rolling(rule["past"], min_periods=rule["past"]).mean().shift(2).reindex(days)
    first = pd.Series(days.is_month_start, days)
    chosen = (average.rank(axis=1, ascending=False) <= rule["number"]).where(first).ffill().fillna(0.0)
    return chosen.to_numpy(float)


# --------------------------------------------------------------------- the effects


def average_sharpe(earned: pd.DataFrame, mask: Mask) -> Optional[Test]:
    """Mean of the yearly Sharpe ratios of the formulas; its error counts that they move together."""
    x = _long_enough(earned, mask)
    if not x.size:
        return None
    known, n = ~np.isnan(x), (~np.isnan(x)).sum(axis=0)
    mean, square = np.nanmean(x, axis=0), np.nanmean(x**2, axis=0)
    spread = np.sqrt(square - mean**2)
    pull = (square * (x - mean) - 0.5 * mean * (x**2 - square)) / spread**3 / n  # delta method, as in stats.sharpe_test
    influence = np.where(known, pull, 0.0).mean(axis=1) * np.sqrt(YEAR)
    return stats.influence_test(float((mean / spread).mean() * np.sqrt(YEAR)), influence, np.ones(len(x), bool), len(x))


def _long_enough(earned: pd.DataFrame, mask: Mask) -> np.ndarray:
    """The days of the window with any position, and the formulas with at least 60 of them."""
    x = earned.to_numpy()[mask]
    x = x[:, (~np.isnan(x)).sum(axis=0) >= 60]
    return x[~np.isnan(x).all(axis=1)] if x.shape[1] else np.empty((0, 0))


def change_of_sharpe(earned: pd.DataFrame, mask: Mask) -> Optional[Test]:
    """How much the average yearly Sharpe ratio of the formulas changes from one year to the next."""
    x = _long_enough(earned, mask)
    if len(x) < 180:
        return None
    level = np.nanmean(x / np.nanstd(x, axis=0), axis=1) * np.sqrt(YEAR)
    years = np.arange(len(x)) / YEAR
    return stats.regression(level, (years - years.mean())[:, None])[1]


def average_correlation(earned: pd.DataFrame, mask: Mask) -> Optional[Test]:
    """Mean correlation of the daily returns of two formulas, in percent, over the days on which all of them trade."""
    x = earned[mask]
    x = x.loc[:, x.notna().sum() >= 0.5 * len(x)].dropna().to_numpy()
    if len(x) < 60 or x.shape[1] < 2:
        return None
    z = (x - x.mean(axis=0)) / x.std(axis=0)
    related, pairs = z.T @ z / len(z), x.shape[1] * (x.shape[1] - 1)
    estimate = (related.sum() - x.shape[1]) / pairs
    influence = (z.sum(axis=1) ** 2 - (z**2).sum(axis=1) - z**2 @ (related.sum(axis=1) - 1.0)) / pairs / len(z)
    return stats.influence_test(100.0 * estimate, 100.0 * influence, np.ones(len(z), bool), len(z))


def effects(study) -> List[Effect]:
    r = everything(study)
    days = r.mix.index

    def yearly(id: str, frame: pd.DataFrame) -> Effect:
        def test(column: str):
            def estimate(mask: Mask) -> Optional[Test]:
                own = frame[column].to_numpy()[mask]
                own = own[~np.isnan(own)]
                return stats.mean_test(own * YEAR * 100.0) if len(own) >= 60 else None
            return estimate

        return Effect(id, days, test("earned"), net=test("net"))

    return [
        Effect("sharpe", days, lambda mask: average_sharpe(r.earned, mask), net=lambda mask: average_sharpe(r.kept, mask)),
        yearly("mix", r.mix),
        yearly("picked", r.picked),
        Effect("correlation", days, lambda mask: average_correlation(r.earned, mask)),
        Effect("fade", days, lambda mask: change_of_sharpe(r.earned, mask)),
    ]


# ---------------------------------------------------------------------- the tables


def ratios(frame: pd.DataFrame) -> pd.Series:
    """Yearly Sharpe ratio of each column with at least 60 days."""
    frame = frame.loc[:, frame.notna().sum() >= 60]
    return frame.mean() / frame.std() * np.sqrt(YEAR)


def tables(study) -> Dict[str, pd.DataFrame]:
    r = everything(study)
    masks = study.windows(r.mix.index)
    use = masks.get("after_sample", masks.get("development"))
    earned, kept, turnover = r.earned[use], r.kept[use], r.turnover[use]
    before, after = ratios(earned), ratios(kept)
    kinds = pd.cut(r.lean, [-1.0, -0.1, 0.1, 1.0], labels=["sells what rose", "neither", "buys what rose"]).astype(str)
    trees = formulas.formulas()
    neutral = pd.Series({n: "indneutralize" in formulas.names(trees[n]) for n in before.index})
    pairs = earned.dropna().corr().to_numpy()[np.triu_indices(earned.shape[1], 1)] * 100.0
    trades = turnover.mean()[before.index]
    p_values = [stats.p_one_sided(stats.mean_test(kept[n].dropna().to_numpy())) for n in before.index]

    def line(quantity: str, paper: Tuple[Optional[float], Optional[float]], ours) -> dict:
        return {"Quantity": quantity, "Paper, median": paper[0], "Paper, mean": paper[1], "Ours, median": np.median(ours), "Ours, mean": np.mean(ours)}

    printed = study.design["published"]
    one = pd.DataFrame([
        line("Yearly Sharpe ratio before costs", printed["sharpe"], before), line("Yearly Sharpe ratio after costs", (None, None), after),
        line("Traded per day, share of the capital", printed["turnover"], trades), line("Days held", printed["holding_days"], 1.0 / trades),
        line("Correlation of two formulas, %", printed["correlation"], pairs)])
    listed = pd.DataFrame({
        "Formula": before.index, "It": kinds[before.index], "Neutralised": np.where(neutral, "yes", ""), "Traded per day": trades,
        "Before costs": before, "After costs": after, "p after costs": p_values, "p, a hundred tries": stats.benjamini_hochberg(p_values)})
    groups = [{"It": name, "Formulas": len(own), "Traded per day": trades[own].mean(), "Before costs": before[own].mean(), "An hour later":
               ratios(r.versions["an hour after the close"][use])[own].mean(), "After costs": after[own].mean(),
               **{f"{part.capitalize()} %": 100.0 * YEAR * r.parts[part][use][own].mean().mean() for part in ("long", "short", "funding")}}
              for name, own in before.groupby(kinds[before.index]).groups.items()]
    versions = [{"Version": "as designed", "Formulas": len(before), "Before costs": before.mean(), "The same formulas as designed": before.mean()}]
    for name, frame in {**r.versions, "without the neutralised formulas": r.earned.loc[:, ~neutral.reindex(r.earned.columns, fill_value=False)]}.items():
        own = ratios(frame[use])
        versions.append({"Version": name, "Formulas": len(own), "Before costs": own.mean(), "The same formulas as designed": before.reindex(own.index).mean()})
    by_year = {year: ratios(own) for year, own in earned.groupby(earned.index.year)}
    years = [{"Year": year, "Formulas": len(own), "Before costs": own.mean(), "Above zero %": 100.0 * (own > 0).mean(),
              "Like the year before": own.corr(by_year[year - 1], method="spearman") if year - 1 in by_year else np.nan,
              "After costs": ratios(kept[kept.index.year == year]).mean(),
              **{f"{name}, after costs %": 100.0 * YEAR * mix.loc[use & (mix.index.year == year), "net"].mean() for name, mix in (("Mix", r.mix), ("Ten best", r.picked))}}
             for year, own in by_year.items()]
    ledger.shorten()
    return {"table_one": one, "formulas": listed, "kinds": pd.DataFrame(groups), "versions": pd.DataFrame(versions), "years": pd.DataFrame(years)}
