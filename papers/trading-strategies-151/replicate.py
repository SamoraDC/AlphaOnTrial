"""
Kakushadze and Serur (2018), 151 Trading Strategies: those that need only prices, volume and funding, on all USDT futures.

Every day at midnight UTC each rule of rules.py says which share of the capital it wants in each contract. Orders are filled five
minutes later. The book gives no results, so the question is ours: which of its rules earn something, and is it more than trading costs?
"""

from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, List, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import board, fees, ledger, stats
from paperlab.stats import Test
from paperlab.study import Effect, Study

rules = Study(Path(__file__).parent).module("rules")
YEAR = 365.0  # days: this market never closes
FAMILIES = ("momentum", "trend", "reversal", "low risk", "carry", "learning")
Mask = np.ndarray


class Results(NamedTuple):
    """Shares of the capital per day. Rows are the days on which a result is known, columns rules by their place in RULES; NaN before the first position."""

    earned: pd.DataFrame  # prices and funding, before the cost of trading
    kept: pd.DataFrame  # after it
    turnover: pd.DataFrame
    late: pd.DataFrame  # earned when the orders come an hour after midnight
    parts: Dict[str, pd.DataFrame]  # long, short and funding
    exposure: pd.DataFrame  # long minus short
    mixes: Dict[str, pd.DataFrame]  # rules of a family in equal parts, orders netted, the whole capital at work; columns of ``result``
    versions: Dict[str, Dict[str, pd.DataFrame]]  # the same mixes traded in another way or on other contracts
    combined: pd.DataFrame  # section 3.20
    bought: pd.DataFrame  # no rule: all contracts that take part, in equal parts
    contracts: pd.Series  # how many of them


def result(weights: pd.DataFrame, b: board.Board, costs: pd.DataFrame, delay: int = 5) -> pd.DataFrame:
    """What the weights of each midnight earned until the next one. The row has the date of the next one, when this is known."""
    out = board.trade(weights, b, costs, delay)
    out["earned"] = out["long"] + out["short"] + out["funding"]
    out["exposure"] = weights.sum(axis=1).reindex(out.index)
    out = out.where((weights != 0).any(axis=1).cummax().reindex(out.index))
    return out.set_axis(weights.index[1:])


def costs(study, b: board.Board, client: str) -> pd.DataFrame:
    """Basis points of what is traded: the fee of the day for this kind of client, a price step and one more."""
    fee = pd.Series([fees.fee("binance", "futures/um", client, day).taker for day in b.close.index], b.close.index)
    return board.cost(b, 0.0, study.design["costs"]["extra_bp"]).add(fee, axis=0)


def members(study, b: board.Board) -> Dict[str, pd.DataFrame]:
    """Who takes part each midnight: by design, only the more traded half of them, and the hundred contracts that follow."""
    rule = study.design["universe"]
    free = [name for name in b.value.columns if name.removesuffix("USDT") not in study.design["pegged"]["coins"]]
    value = b._replace(value=b.value[free])
    top = {size: board.universe(value, size, rule["days"], rule["age"]) for size in (rule["top"] // 2, rule["top"], 3 * rule["top"])}
    chosen = {"design": top[rule["top"]], "more": top[rule["top"] // 2], "less": top[3 * rule["top"]] & ~top[rule["top"]]}
    return {name: member.loc[:, member.any()] for name, member in chosen.items()}


def netted(shares: Iterable, held: List[np.ndarray], member: pd.DataFrame) -> pd.DataFrame:
    """The rules in these proportions, one number or one per day for each: what one buys and another sells is not traded."""
    whole = sum(share * own for share, own in zip(shares, held))
    return rules.whole(pd.DataFrame(whole, member.index, member.columns).astype(float))


def families(held: List[np.ndarray], member: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """The rules of each family in equal parts, and all of them."""
    groups = {**{family: (family,) for family in FAMILIES}, "all": FAMILIES}
    return {name: netted([float(rule.family in group) for rule in rules.RULES], held, member) for name, group in groups.items()}


def everything(study) -> Results:
    return _everything(study, study.limits)


@lru_cache(maxsize=1)
def _everything(study, limits: Tuple) -> Results:
    b = board.board(study, "1D")
    taking_part = members(study, b)
    member = taking_part["design"]
    cost, m = costs(study, b, study.design["costs"]["client"]), rules.market(b, member)
    held, found = [], {}
    for i, rule in enumerate(rules.RULES):
        weights = rule.weights(m)
        for name, series in {**result(weights, b, cost), "late": result(weights, b, cost, 60)["earned"]}.items():
            found.setdefault(name, {})[i] = series
        held.append(weights.to_numpy(np.float32))
    tables = {name: pd.DataFrame(columns) for name, columns in found.items()}

    past = tables["net"].reindex(member.index).to_numpy()
    # the result with the date of row t ends five minutes after that midnight, too late for its orders
    share = np.stack([rules.together(past[:t]) for t in range(len(member))])
    mixes = families(held, member)
    versions = {"an hour later": {name: result(mix, b, cost, 60) for name, mix in mixes.items()},
                **{f"averaged over {days} days": {name: result(rules.whole(rules.kept(mix, days)), b, cost) for name, mix in mixes.items()} for days in (7, 28)},
                "with the lowest public fee": {name: result(mix, b, costs(study, b, "best")) for name, mix in mixes.items()}}
    for version, size in (("the 25 most traded", "more"), ("the hundred after the 50", "less")):
        other = taking_part[size]
        own = rules.market(b, other)
        versions[version] = {name: result(mix, b, cost) for name, mix in families([rule.weights(own).to_numpy(np.float32) for rule in rules.RULES], other).items()}
    return Results(tables["earned"], tables["net"], tables["turnover"], tables["late"], {name: tables[name] for name in ("long", "short", "funding")},
                   tables["exposure"], {name: result(mix, b, cost) for name, mix in mixes.items()}, versions,
                   result(netted(share.T[:, :, None], held, member), b, cost), result(rules.alone(member.astype(float), m), b, cost),
                   member.sum(axis=1).shift(1))


# --------------------------------------------------------------------- the effects


def average_sharpe(earned: pd.DataFrame, mask: Mask) -> Optional[Test]:
    """Mean of the yearly Sharpe ratios of the rules; its error counts that they move together."""
    x = earned.to_numpy()[mask]
    x = x[:, (~np.isnan(x)).sum(axis=0) >= 60]
    x = x[~np.isnan(x).all(axis=1)] if x.shape[1] else np.empty((0, 0))
    if not x.size:
        return None
    known, n = ~np.isnan(x), (~np.isnan(x)).sum(axis=0)
    mean, square = np.nanmean(x, axis=0), np.nanmean(x**2, axis=0)
    spread = np.sqrt(square - mean**2)
    pull = (square * (x - mean) - 0.5 * mean * (x**2 - square)) / spread**3 / n  # delta method, as in stats.sharpe_test
    influence = np.where(known, pull, 0.0).mean(axis=1) * np.sqrt(YEAR)
    return stats.influence_test(float((mean / spread).mean() * np.sqrt(YEAR)), influence, np.ones(len(x), bool), len(x))


def effects(study) -> List[Effect]:
    r = everything(study)
    days = r.combined.index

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
        *(yearly(name, r.mixes[name]) for name in ("momentum", "trend", "reversal", "carry")),
        yearly("combined", r.combined),
    ]


# ---------------------------------------------------------------------- the tables


def ratios(frame: pd.DataFrame) -> pd.Series:
    """Yearly Sharpe ratio of each column; missing where it has less than 60 days."""
    return (frame.mean() / frame.std() * np.sqrt(YEAR)).where(frame.notna().sum() >= 60)


def tables(study) -> Dict[str, pd.DataFrame]:
    r = everything(study)
    masks = study.windows(r.combined.index)
    use = masks.get("after_sample", masks.get("development"))
    family = pd.Series([rule.family for rule in rules.RULES])
    before, after, late = (ratios(x[use]) for x in (r.earned, r.kept, r.late))
    trades = r.turnover[use].mean()
    p_values = pd.Series({i: stats.p_one_sided(stats.mean_test(r.kept[i][use].dropna().to_numpy())) for i in before.dropna().index})
    listed = pd.DataFrame({
        "Section": [rule.number for rule in rules.RULES], "Rule": [rule.name for rule in rules.RULES], "Family": family,
        "Days": r.earned[use].notna().sum(), "Traded per day": trades, "Long minus short": r.exposure[use].mean(),
        "Before costs": before, "An hour later": late, "After costs": after, "p after costs": p_values,
        "p, all tried": pd.Series(stats.holm(p_values.to_numpy()), p_values.index)})
    parts = {f"{part.capitalize()} %": 100.0 * YEAR * r.parts[part][use].mean() for part in ("long", "short", "funding")}
    groups = pd.DataFrame({"Family": family, "Rules": 1.0, "Traded per day": trades, "Before costs": before, "An hour later": late, "After costs": after, **parts})
    groups = groups.groupby("Family").agg({"Rules": "sum", **{name: "mean" for name in groups.columns[2:]}}).reindex(FAMILIES).reset_index()
    years = [{"Year": year, "Contracts": r.contracts.reindex(own.index)[own.notna().any(axis=1)].mean(), "Rules above zero %": 100.0 * (ratios(own).dropna() > 0).mean(),
              **{f"{name.capitalize()} %": 100.0 * YEAR * mix.loc[use & (mix.index.year == year), "net"].mean()
                 for name, mix in (*((f, r.mixes[f]) for f in FAMILIES), ("all rules", r.mixes["all"]), ("combined", r.combined), ("no rule", r.bought))}}
             for year, own in r.kept[use].groupby(r.kept.index[use].year)]
    mixes = pd.concat({**r.mixes, "combined": r.combined, "all contracts bought": r.bought}, axis=1)[use]
    mixed = [{"Mix": name, "Before costs %": 100.0 * YEAR * mixes[name]["earned"].mean(), "After costs %": 100.0 * YEAR * mixes[name]["net"].mean(),
              "Deviation %": 100.0 * np.sqrt(YEAR) * mixes[name]["net"].std(), "Sharpe ratio after costs": ratios(mixes[name][["net"]]).iloc[0],
              "Traded per day": mixes[name]["turnover"].mean()} for name in (*FAMILIES, "all", "combined", "all contracts bought")]
    ways = [{"Version": version, **{("all rules" if name == "all" else name).capitalize(): ratios(own[use][["net"]]).iloc[0] for name, own in frames.items()}}
            for version, frames in {"as designed": r.mixes, **r.versions}.items()]
    related = pd.DataFrame({name: mixes[name]["earned"] for name in FAMILIES}).corr().rename_axis("Correlation of").reset_index()
    ledger.shorten()
    return {"rules": listed, "families": groups, "years": pd.DataFrame(years), "mixes": pd.DataFrame(mixed), "versions": pd.DataFrame(ways), "correlations": related}
