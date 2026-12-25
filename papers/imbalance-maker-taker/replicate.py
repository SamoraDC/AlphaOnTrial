"""
Albers, Cucuringu, Howison and Shestopaloff (2025): trading with the imbalance of the two best queues loses for takers and for makers.

``reduce`` reads the paper's week on Binance, ``rules`` runs the strategies. Here their hourly sums are put together: blocks of eight hours
in the paper's week, whole days on Bybit after it. The common yardstick asks the imbalance the questions of all studies.
"""

from functools import lru_cache
from types import SimpleNamespace
from typing import Dict, List, Sequence

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, stats, yardstick
from paperlab.study import Effect, mean_effect

BITCOIN = "BTCUSDT"
PROCESSES = 2


# ----------------------------------------------------------------------------- the hours


def early(study) -> SimpleNamespace:
    """The study as the shared calendar may see it: while it is sealed, nothing between the development days and the paper's week."""
    cut = lambda data: study.visible(data)[lambda x: x.index <= arena.DEVELOPMENT_END] if study.sealed else study.visible(data)  # noqa: E731
    return SimpleNamespace(slug=study.slug, visible=cut)


def shared_days(study) -> List[str]:
    return [f"{day:%Y-%m-%d}" for day in yardstick.calendar(early(study))]


def week(study) -> List[str]:
    return [f"{day:%Y-%m-%d}" for day in study.visible(pd.Series(0, index=pd.date_range(*study.design["windows"]["in_sample"]))).index]


@lru_cache(maxsize=None)
def hours(study, which: str, exchange: str, contracts: Sequence[str] = (BITCOIN,)) -> pd.DataFrame:
    """The hourly sums of ``rules.day``, with the columns ``time``, ``day`` and ``contract``."""
    rules, quotes = study.module("rules"), study.module("reduce").table
    plan = {name: study.design["method"][name] for name in ("threshold", "delays", "looks", "reversal_share")}  # what the kept tables depend on
    days = week(study) if exchange == "binance" else shared_days(study)
    fitted = None
    if which == "makers":  # the model is fitted before the days are shared out among the processes
        train = study.design["method"]["train"] if exchange == "binance" else [day for day in days if pd.Timestamp(day) <= arena.DEVELOPMENT_END]
        crew.each(lambda day: len(rules.day(study.slug, "lessons", exchange, BITCOIN, day, plan, quotes)), train, PROCESSES)
        fitted = rules.fit(study.slug, exchange, BITCOIN, train, plan, quotes)

    def one(pair) -> pd.DataFrame:
        contract, day = pair
        table = rules.day(study.slug, which, exchange, contract, day, plan, quotes, fitted)
        return table.assign(contract=contract, day=pd.Timestamp(day), time=pd.Timestamp(day) + pd.to_timedelta(np.arange(24), unit="h"))

    return pd.concat(crew.each(one, [(contract, day) for contract in contracts for day in days], PROCESSES), ignore_index=True)


def every_quote(study) -> pd.DataFrame:
    """The taker who reads every quote of the paper's week, hour by hour."""
    reduce, plan = study.module("reduce"), study.design["method"]
    parts = [reduce.table("trips", BITCOIN, day, plan["threshold"]).reset_index(drop=True).assign(
        day=pd.Timestamp(day), time=pd.Timestamp(day) + pd.to_timedelta(np.arange(24), unit="h")) for day in week(study)]
    return pd.concat(parts, ignore_index=True)


def per_trip(sums: pd.DataFrame, name: str, by) -> pd.Series:
    """Average gain of a round trip in each group."""
    total = sums.groupby(by)[[f"{name}_gain", f"{name}_n"]].sum()
    return (total[f"{name}_gain"] / total[f"{name}_n"].where(total[f"{name}_n"] > 0)).dropna()


def second_half(study, sums: pd.DataFrame) -> pd.DataFrame:
    """The hours for which the reversal model was not fitted."""
    return sums[~sums["day"].isin(pd.to_datetime(study.design["method"]["train"])) & (sums["day"] > arena.DEVELOPMENT_END)]


# --------------------------------------------------------------------------- the estimates


def both(study, which: str, name: str) -> pd.Series:
    """Blocks of the paper's week on Binance, then the days after it on Bybit."""
    ours, later = hours(study, which, "binance"), hours(study, which, "bybit")
    if name.startswith("reversal"):
        ours = second_half(study, ours)
    blocks = per_trip(ours, name, ours["time"].dt.floor(f"{study.design['method']['block_hours']}h"))
    return pd.concat([blocks, per_trip(later[later["day"] > study.sample[1]], name, "day")])


def late(study) -> pd.DataFrame:
    """The taker on every contract and day of Bybit: gain at mid-prices, after the book and after fees, per round trip."""
    sums = hours(study, "takers", "bybit", arena.LINEAR)
    out = sums.groupby(["contract", "day"], as_index=False).agg(tick_bp=("tick_bp", "first"))
    keys = pd.MultiIndex.from_frame(out[["contract", "day"]])
    for delay in study.design["method"]["delays"]:
        for order in ("mid", "touch", "10k"):
            out[f"rule_{delay:g}_{order}"] = per_trip(sums, f"take_{delay:g}_{order}", ["contract", "day"]).reindex(keys).to_numpy()
        out[f"rule_{delay:g}_trips"] = sums.groupby(["contract", "day"])[f"take_{delay:g}_mid_n"].sum().reindex(keys).to_numpy()
    paid = [2.0 * fees.fee("bybit", "linear", study.design["costs"]["client"], day).taker for day in out["day"]]
    rank = out.groupby("day")["tick_bp"].rank(ascending=False, method="first")
    return out.assign(net=out["rule_0.1_10k"] - paid, wide=rank <= study.design["method"]["wide"])


def effects(study):
    costs = study.design["costs"]
    gain, single = both(study, "takers", "take_0_touch"), late(study)
    before, after = yardstick.by_day(single, "rule_0.1_mid"), yardstick.by_day(single, "net")
    fill, rebate = study.design["method"]["fill"], 2.0 * costs["paper_rebate"]
    later = before[before.index > study.sample[1]]
    return [
        mean_effect("taker_loss", 2.0 * costs["paper_taker"] - gain, scale=1.0),
        mean_effect("taker_gain", gain, scale=1.0),
        mean_effect("naive_loss", -both(study, "makers", f"naive_{fill}") - rebate, scale=1.0),
        mean_effect("reversal_gain", both(study, "makers", f"reversal_{fill}") + rebate, scale=1.0),
        mean_effect("taker_late", before, after, scale=1.0),
        Effect("gain_fades", pd.DatetimeIndex(later.index), lambda mask: yardstick.fade(later.index[mask], later.to_numpy()[mask])),
    ]


# ------------------------------------------------------------------------------ the tables


def newest(study, frame: pd.DataFrame) -> pd.DataFrame:
    """The days after the paper's week once they are open, the development days before."""
    return frame if study.sealed else frame[frame["day"] > study.sample[1]]


def windows(sums: pd.DataFrame, name: str, length: int) -> pd.Series:
    """Average gain of a round trip in every run of ``length`` hours."""
    rolled = sums.sort_values("time")[[f"{name}_gain", f"{name}_n"]].rolling(length).sum().dropna()
    return rolled[f"{name}_gain"] / rolled[f"{name}_n"]


def taker(study) -> pd.DataFrame:
    """The first row of Table 2 beside ours, by how often the taker looks and how late he comes."""
    plan, fee = study.design["method"], 2.0 * study.design["costs"]["paper_taker"]
    raw = every_quote(study).rename(columns={"gain_0": "raw_gain", "n": "raw_n"})
    grid, bybit = hours(study, "takers", "binance"), newest(study, hours(study, "takers", "bybit"))
    rows = []

    def add(label: str, name: str, sums: pd.DataFrame, paper: float = np.nan) -> None:
        length, trips = windows(sums, name, plan["window_hours"]), sums[f"{name}_n"].sum()
        there = bybit[f"{name}_gain"].sum() / bybit[f"{name}_n"].sum() if f"{name}_n" in bybit else np.nan
        rows.append({"The taker looks and trades": label, "Paper": paper, "Our week": sums[f"{name}_gain"].sum() / trips, "Lowest 79 hours": length.min(),
                     "Highest 79 hours": length.max(), "Bybit": there, "Trades a day (paper)": np.nan if np.isnan(paper) else 18927 * 24 / plan["window_hours"],
                     "Trades a day (ours)": trips / sums["day"].nunique()})

    add("ten times a second, at once", "take_0_touch", grid, study.effects["taker_gain"]["published"])
    add("… 0.1 s later", "take_0.1_touch", grid)
    add("… 0.5 s later", "take_0.5_touch", grid)
    for every in plan["looks"]:
        add(f"every {every:g} s, at once", f"look_{every:g}", grid)
    add("at every quote, at once", "raw", raw)
    table = pd.DataFrame(rows)
    table.insert(3, "After the paper's fees", table["Our week"] - fee)
    return table


def maker_rows(study, sums: pd.DataFrame, unseen: pd.DataFrame) -> pd.DataFrame:
    """The makers of Table 2 and Table 4 under the four answers to the question who is filled."""
    rebate, rows = study.design["costs"]["paper_rebate"], []

    def add(label: str, paper: float, value) -> None:
        rows.append({"Maker": label, "Paper": paper, **{f"Filled: {rule}": value(rule) for rule in arena.FILLS}})

    def ratio(frame: pd.DataFrame, top: str, bottom: str) -> float:
        return frame[top].sum() / frame[bottom].sum() if frame[bottom].sum() > 0 else np.nan

    add("Orders that are filled, %", 100.0 * 127051 / 232897, lambda r: 100.0 * ratio(sums, f"orders_{r}_filled", f"orders_{r}_sent"))
    add("Price five seconds after a fill, bp", -0.8, lambda r: ratio(sums, f"orders_{r}_gain", f"orders_{r}_filled"))
    add("… after an order that was not filled", np.nan, lambda r: sums[f"orders_{r}_lost_gain"].sum() / (sums[f"orders_{r}_sent"].sum() - sums[f"orders_{r}_filled"].sum()))
    add("… after a fill on the days the model has not seen", -0.74, lambda r: ratio(unseen, f"orders_{r}_gain", f"orders_{r}_filled"))
    add("… if it expects a reversal", -0.62, lambda r: ratio(unseen, f"chosen_{r}_gain", f"chosen_{r}_filled"))
    add("Always quotes, bp per round trip", -0.4307, lambda r: ratio(sums, f"naive_{r}_gain", f"naive_{r}_n") + 2.0 * rebate)
    add("Follows the imbalance", -0.4705, lambda r: ratio(sums, f"follow_{r}_gain", f"follow_{r}_n") + 2.0 * rebate)
    add("… and cancels when it turns", -0.4921, lambda r: ratio(sums, f"cancel_{r}_gain", f"cancel_{r}_n") + 2.0 * rebate)
    add("Waits for a reversal", 0.71, lambda r: ratio(unseen, f"reversal_{r}_gain", f"reversal_{r}_n") + 2.0 * rebate)
    add("… with orders 0.1 s late", np.nan, lambda r: ratio(unseen, f"reversal_late_{r}_gain", f"reversal_late_{r}_n") + 2.0 * rebate)
    return pd.DataFrame(rows)


def counts(study, sums: pd.DataFrame, unseen: pd.DataFrame) -> pd.DataFrame:
    """
    Round trips a day. The paper's Table 2 has 12,623 in 79 hours, its Table 4 15,380 and 654 fills a day, two for a round trip.
    The last row counts the orders of the experiment, which always quotes on both sides whatever it holds.
    """
    rows = [("Always quotes", 12623 * 24 / study.design["method"]["window_hours"], 15380 / 2.0, "naive", sums),
            ("Waits for a reversal", np.nan, 654 / 2.0, "reversal", unseen)]
    a_day = lambda frame, column: frame[column].sum() / max(frame["day"].nunique(), 1)  # noqa: E731
    out = [{"Maker": label, "Paper, Table 2": second, "Paper, Table 4": fourth, **{f"Filled: {r}": a_day(frame, f"{name}_{r}_n") for r in arena.FILLS},
            "Seconds held (middle)": frame[f"{name}_middle_held"].sum() / max(frame[f"{name}_middle_n"].sum(), 1.0)} for label, second, fourth, name, frame in rows]
    sent = {"Maker": "Orders sent in the experiment (paper: section 2)", "Paper, Table 2": 232897 / 7.0, **{f"Filled: {r}": a_day(sums, f"orders_{r}_sent") for r in arena.FILLS}}
    return pd.DataFrame([*out, sent])


def same_day(study) -> pd.DataFrame:
    """The one shared day inside the paper's week, on both exchanges: what is the market and what is the time?"""
    day, rebate, rows = pd.Timestamp("2024-02-13"), 2.0 * study.design["costs"]["paper_rebate"], []
    fill = study.design["method"]["fill"]
    for label, which, name, extra in (("Taker at once, before fees", "takers", "take_0_touch", 0.0), ("… 0.1 s later", "takers", "take_0.1_touch", 0.0),
                                      ("Always quotes", "makers", f"naive_{fill}", rebate), ("Follows the imbalance", "makers", f"follow_{fill}", rebate)):
        row = {"Bitcoin on 13 February 2024 (bp per round trip)": label}
        for exchange in ("binance", "bybit"):
            sums = hours(study, which, exchange)
            row[exchange.capitalize()] = per_trip(sums, name, "day").get(day, np.nan) + extra
        rows.append(row)
    return pd.DataFrame(rows)


def with_maker(study, measured: pd.DataFrame) -> pd.DataFrame:
    """The common yardstick, the paper's taker and Bitcoin's makers in one table of contracts and days."""
    sums, rebate = hours(study, "makers", "bybit"), 2.0 * study.design["costs"]["paper_rebate"]
    out = measured.merge(late(study).drop(columns="tick_bp"), on=["contract", "day"])
    for name in ("naive", "reversal"):
        gain = per_trip(second_half(study, sums) if name == "reversal" else sums, f"{name}_{study.design['method']['fill']}", "day") + rebate
        out[name] = np.where(out["contract"] == BITCOIN, out["day"].map(gain), np.nan)
    return out.assign(wide_share=100.0 * out["wide"], bitcoin=out["rule_0_touch"].where(out["contract"] == BITCOIN))


def by_half_year(study, both_: pd.DataFrame) -> pd.DataFrame:
    """Does it fade? Bitcoin's columns are averages over days as well."""
    hold = study.design["method"]["hold"]
    table = yardstick.calendar_table(both_, {f"Move in {hold:g} s after a strong imbalance": f"gross_{hold}", "Taker 0.1 s late": "rule_0.1_mid",
                                             "… after book and fees": "net"})
    half = both_["day"].map(lambda day: f"{day.year}, {'first' if day.month < 7 else 'second'} half")
    for title, column in (("Bitcoin: taker at once", "bitcoin"), ("Bitcoin: always quotes", "naive"), ("Bitcoin: waits for a reversal", "reversal")):
        table[title] = table["Half-year"].map(both_.groupby(half)[column].mean())
    for title, some in (("Coarse price steps", both_["wide"]), ("Fine price steps", ~both_["wide"])):
        table[title] = table["Half-year"].map(both_[some].groupby(half[some])["rule_0.1_mid"].mean())
    return table


def tables(study) -> Dict[str, pd.DataFrame]:
    hold = study.design["method"]["hold"]
    ours, bybit = hours(study, "makers", "binance"), newest(study, hours(study, "makers", "bybit"))
    measured = yardstick.measure(early(study), arena.imbalance, hold, processes=PROCESSES)
    everything = with_maker(study, measured)
    newest_ = newest(study, everything)
    return {
        "taker": taker(study), "makers": maker_rows(study, ours, second_half(study, ours)),
        "makers_bybit": maker_rows(study, bybit, second_half(study, bybit)), "counts": counts(study, ours, second_half(study, ours)),
        "same_day": same_day(study),
        "horizon": yardstick.horizon_table(newest_, hold), "delay": yardstick.delay_table(newest_),
        "calendar": by_half_year(study, everything),
        "contracts": yardstick.contract_table(newest_, {
            "Taker 0.1 s late": "rule_0.1_mid", "Price step in bp": "tick_bp", "Days with a coarse step %": "wide_share", "Round trips a day": "rule_0.1_trips",
            "… at the best prices": "rule_0.1_touch", "… 10 thousand dollars": "rule_0.1_10k", "… after fees": "net", f"Move in {hold:g} s after a strong imbalance": f"gross_{hold}"}),
    }
