"""What a waiting order loses at the moment of its fill, and how much of a maker's profit is made by the rule that decides when he is filled."""

from functools import lru_cache
from typing import Dict, List

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, sources, stats, yardstick
from paperlab.study import MINIMUM_OBSERVATIONS, Effect, mean_effect

TECHNIQUES = {"trades": "Every market order fills it (technique 1)", "clock": "First market order after a random time (technique 2)",
              "coin": "Adverse moves and a coin (technique 3)", "middle": "Estimated place in the queue", "front": "First in the queue",
              "back": "Last in the queue", "through": "Only when the price passes"}
PAPER_FILLED = {"trades": 85.0, "clock": 30.0, "coin": 65.0, "middle": 60.0}  # % of the orders, Table 5
LAST = 60.0  # seconds, for the tables of the yardstick


@lru_cache(maxsize=1)
def days(study) -> pd.DataFrame:
    """One row per contract and day: the numbers of maker.py by rule, whether the contract belongs to the wide half, and what was left."""
    code = study.module("maker")
    pairs = [(symbol, f"{day:%Y-%m-%d}") for symbol in arena.LINEAR for day in yardstick.calendar(study)]
    rows = crew.each(lambda pair: code.flat(sources.cached(f"{study.slug}-{pair[0]}-{pair[1]}", code.reader(*pair))), pairs)
    frame = pd.DataFrame(rows)
    frame.insert(0, "day", [pd.Timestamp(day) for _, day in pairs])
    frame.insert(0, "contract", [symbol for symbol, _ in pairs])
    known = frame.groupby("contract")["tick_bp"].shift().fillna(frame["tick_bp"])  # of the sampled day before; the first day has none
    wide = known.groupby(frame["day"]).rank(method="first", ascending=False) <= study.design["method"]["wide"]
    paid = [fees.fee("bybit", "linear", study.design["costs"]["client"], day) for day in frame["day"]]
    maker, taker = (np.array([getattr(fee, name) for fee in paid]) for name in ("maker", "taker"))
    after = study.design["method"]["after"]
    more = {"wide": wide, "sized": frame["formula_middle"] * frame["size"], "wide_days": 100.0 * wide, "one": 100.0 * frame["one_step"]}
    for rule in TECHNIQUES:
        more[f"kept_{rule}"] = frame[f"half_{rule}"] - frame[f"drift_{after}_{rule}"]
        more[f"allowed_{rule}"] = frame[f"gross_{rule}"] - frame[f"close_{rule}"] - frame[f"left_{rule}"] * taker  # the maker fee that leaves nothing
        more[f"net_{rule}"] = more[f"allowed_{rule}"] - maker
        more[f"filled_{rule}"] = 100.0 * frame[f"fills_{rule}"] / frame[f"orders_{rule}"]
        more[f"in_halves_{rule}"] = frame[f"drift_bp_{after}_{rule}"] / frame[f"half_bp_{rule}"]
        more[f"sure_{rule}"] = 100.0 * frame[f"sure_{rule}"]
    return pd.concat([frame.drop(columns=[name for name in more if name in frame]), pd.DataFrame(more)], axis=1).copy()


def half(frame: pd.DataFrame, column: str, wide: bool = True) -> pd.Series:
    """Per day the average over the wide (or the other) half; a day counts when at least half of these contracts have a value."""
    own = frame[frame["wide"] == wide].groupby("day")[column]
    return own.mean()[2 * own.count() >= own.size()].dropna()


def effects(study) -> List[Effect]:
    frame, method = days(study), study.design["method"]
    drift, rule = half(frame, f"drift_{method['after']}_{method['rule']}"), method["newcomer"]
    return [
        mean_effect("drift", drift, scale=1.0),
        mean_effect("formula", half(frame, f"formula_{method['rule']}"), scale=1.0),
        mean_effect("first_in_queue", half(frame, f"drift_{method['after']}_front"), scale=1.0),
        mean_effect("place", (half(frame, "kept_front") - half(frame, "kept_back")).dropna(), scale=1.0),
        mean_effect("newcomer", half(frame, f"gross_{rule}"), half(frame, f"net_{rule}"), scale=1.0),
        Effect("drift_fades", pd.DatetimeIndex(drift.index), lambda mask: yardstick.fade(drift.index[mask], drift.to_numpy()[mask])),
    ]


# ------------------------------------------------------------------------ tables


def tables(study) -> Dict[str, pd.DataFrame]:
    frame = days(study)
    follower = yardstick.measure(study, study.module("maker").run_over, study.design["method"]["after"])
    old, new = (lambda table: table[table["day"] <= arena.DEVELOPMENT_END]), (lambda table: table[table["day"] > arena.DEVELOPMENT_END])
    test = old if study.sealed else new  # the later days alone, as soon as there are any
    return {
        "model": model_table(old(frame), new(frame)), "rules": rules_table(test(frame)), "after_fill": after_table(test(frame)),
        "calendar": calendar_table(study, frame, follower), "contracts": contract_table(test(frame), test(follower)), "fees_by_year": year_table(frame),
        "horizon": yardstick.horizon_table(test(follower), LAST), "delay": yardstick.delay_table(test(follower)),
    }


def average(series: pd.Series) -> tuple:
    """Mean and t-statistic; no t for a few days, whose standard error has one or two degrees of freedom."""
    if not len(series):
        return np.nan, np.nan
    test = stats.mean_test(series.to_numpy())
    return test.estimate, test.t if test.n >= MINIMUM_OBSERVATIONS else np.nan


def model_table(development: pd.DataFrame, later: pd.DataFrame) -> pd.DataFrame:
    """Tables 1 and 2 of the paper, seconds of the clock, orders filled by the estimated place in the queue."""
    rows = [("Price against the order, chance per second", 0.0173, "adverse"), ("Fill in a second without such a move (R)", 0.018, "rate_middle"),
            ("Fill in a second with such a move, %", 99.0, "sure_middle"), ("Loss from the formula, price steps", 0.48, "formula_middle"),
            ("… with moves of their average size", np.nan, "sized"),
            ("Loss seen in the seconds with a fill, price steps", 0.45, "seen_middle"),
            ("Loss in the second from the last book before the fill, price steps", 0.42, "drift_1.0_middle")]
    out = []
    for name, paper, column in rows:
        row = {"Average": name, "Paper": paper}
        for title, frame in (("Development", development), ("Later days", later)):
            if len(frame):
                row |= {f"{title}: wide steps": half(frame, column).mean(), f"{title}: narrow steps": half(frame, column, False).mean()}
        out.append(row)
    return pd.DataFrame(out)


def rules_table(frame: pd.DataFrame) -> pd.DataFrame:
    """The same maker with seven rules for the fill: section 5 of the paper, Table 5 and Figure 7. Wide price steps, except the last two columns."""
    rows = []
    for rule, name in TECHNIQUES.items():
        gross, t = average(half(frame, f"gross_{rule}"))
        rows.append({"An order is filled": name, "Filled % (paper)": PAPER_FILLED.get(rule, np.nan), "Filled %": half(frame, f"filled_{rule}").mean(),
                     "Fills a day": half(frame, f"fills_{rule}").mean(), "Half-spread (steps)": half(frame, f"half_{rule}").mean(),
                     "Drift (steps)": half(frame, f"drift_1.0_{rule}").mean(), "Profit per fill (bp)": gross, "t": t,
                     "After fees (bp)": half(frame, f"net_{rule}").mean(), "Narrow steps: profit per fill": half(frame, f"gross_{rule}", False).mean(),
                     "Narrow steps: after fees": half(frame, f"net_{rule}", False).mean()})
    return pd.DataFrame(rows)


def after_table(frame: pd.DataFrame) -> pd.DataFrame:
    """Does the price come back? Loss of the mid-price against the filled order since the last book before the fill, price steps, wide half."""
    rows = []
    for rule in arena.FILLS:
        found = {h: average(half(frame, f"drift_{h}_{rule}")) for h in (0.1, 1.0, 5.0, 60.0)}
        rows.append({"Filled": rule, "Half-spread": half(frame, f"half_{rule}").mean(), **{f"After {h:g} s": value for h, (value, _) in found.items()},
                     "t after 60 s": found[60.0][1],
                     "Filled in the 0.1 s of an adverse move %": 100.0 * half(frame, f"moved_{rule}").mean(), "Kept after 60 s": half(frame, f"half_{rule}").mean() - found[60.0][0],
                     "Other fills: loss from 0.1 to 1 s": half(frame, f"later_{rule}").mean()})
    return pd.DataFrame(rows)


def calendar_table(study, frame: pd.DataFrame, follower: pd.DataFrame) -> pd.DataFrame:
    """Half-year by half-year, wide half; the last two columns are about all eight contracts and the taker who copies the price that passed the maker."""
    after = yardstick.after_fees(follower)
    columns = {"Drift (steps)": half(frame, "drift_1.0_middle"), "Formula (steps)": half(frame, "formula_middle"),
               "Drift of the first (steps)": half(frame, "drift_1.0_front"), "Kept by the first (steps)": half(frame, "kept_front"),
               "Kept by the last (steps)": half(frame, "kept_back"), "Last: profit per fill (bp)": half(frame, "gross_back"),
               "Last: fee that leaves nothing (bp)": half(frame, "allowed_back"), "First: fee that leaves nothing (bp)": half(frame, "allowed_front"),
               "Price step (bp)": half(frame, "tick_bp"), "Copying the move: after 1 s (bp)": yardstick.by_day(follower, "gross_1.0"),
               "Copying the move: after fees (bp)": yardstick.by_day(follower.assign(left=after), "left")}
    table = pd.DataFrame(columns).rename_axis("day").reset_index()
    names = [f"{day.year}, {'first' if day.month < 7 else 'second'} half" for day in table["day"]]
    rows = [{"Half-year": name, "Days": len(own), **own[list(columns)].mean()} for name, own in table.groupby(names)]
    return pd.DataFrame(rows)


def contract_table(frame: pd.DataFrame, follower: pd.DataFrame) -> pd.DataFrame:
    """Contract by contract, averages over days. A drift above 1 half-spread takes more than the maker earns."""
    joined = frame.assign(copied=follower["gross_1.0"].to_numpy(), copied_net=yardstick.after_fees(follower).to_numpy())
    columns = {"Drift (steps)": "drift_1.0_middle", "Drift (half-spreads)": "in_halves_middle", "Drift of the first (half-spreads)": "in_halves_front",
               "Size of a move (steps)": "size", "Price step (bp)": "tick_bp", "Spread of one step (% of time)": "one", "Among the wide (% of days)": "wide_days",
               "Last: fee that leaves nothing (bp)": "allowed_back", "First: fee that leaves nothing (bp)": "allowed_front",
               "Copying the move: after 1 s (bp)": "copied", "Copying the move: after fees (bp)": "copied_net"}
    return yardstick.contract_table(joined, columns)


def year_table(frame: pd.DataFrame) -> pd.DataFrame:
    """The maker fee that leaves nothing, in basis points per fill, by contract and calendar year; below zero it is a rebate that he would need."""
    parts = []
    for name, rule in (("Last", "back"), ("First", "front")):
        table = frame.pivot_table(index="contract", columns=frame["day"].dt.year, values=f"allowed_{rule}", sort=False)
        parts.append(table.rename(columns=lambda year: f"{name} in the queue: {year}"))
    return pd.concat(parts, axis=1).reset_index().rename(columns={"contract": "Contract"})
