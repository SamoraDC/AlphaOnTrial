"""
Stoikov and Waeber (2016) on crypto futures: is it worth something to choose the moment of an order that has to be sent anyway?

The rule and all its numbers for one contract and day are in timing.py. Here they become averages over days.
"""

from typing import Dict, List

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, stats, yardstick
from paperlab.study import Effect, Study, mean_effect

PROCESSES = 3


def tried(study: Study) -> pd.DataFrame:
    """One row per contract and day."""
    if not hasattr(study, "kept_rows"):
        timing, method = study.module("timing"), study.design["method"]
        days = [f"{day:%Y-%m-%d}" for day in yardstick.calendar(study)]
        pairs = [(symbol, stamp) for symbol in arena.LINEAR for stamp in days]

        def learned(pair):
            return timing.learned(study.slug, *pair, method["hours"], method["gap"])

        known = dict(zip(pairs, crew.each(learned, pairs, PROCESSES)))
        before = dict(zip(days[1:], days))

        def work(pair):
            symbol, stamp = pair
            old = timing.regions(known[symbol, before[stamp]])[0.0] if stamp in before else None
            return timing.tried(study.slug, symbol, stamp, method["hours"], method["gap"], old)

        rows = pd.DataFrame(crew.each(work, pairs, PROCESSES)).reset_index(drop=True)
        rows.insert(0, "day", [pd.Timestamp(stamp) for _, stamp in pairs])
        rows.insert(0, "contract", [symbol for symbol, _ in pairs])
        study.kept_rows = completed(rows, timing, study.design["costs"]["client"])
    return study.kept_rows


def completed(rows: pd.DataFrame, timing, client: str) -> pd.DataFrame:
    """Adds what fees change and, as a share of the spread, what is compared with the paper."""
    paid = [fees.fee("bybit", "linear", client, day) for day in rows["day"]]
    taker, maker = (np.array([getattr(fee, name) for fee in paid]) for name in ("taker", "maker"))
    more = {}
    for delay in timing.LATE:  # a seller keeps 1 - fee of the price, a buyer pays 1 + fee of it
        more[f"net_{delay}"] = (rows[f"book_{delay}_sell"] * (1 - taker / 1e4) + rows[f"book_{delay}_buy"] * (1 + taker / 1e4)) / 2
        for kind in ("best", "adjusted", "old", "mid", "book"):
            if f"{kind}_{delay}" in rows:
                more[f"share_{kind}_{delay}"] = 100.0 * rows[f"{kind}_{delay}"] / rows["spread_bp"]
    more["share_placebo"] = 100.0 * rows["placebo"] / rows["spread_bp"]
    more["share_deviation"] = 100.0 * rows["deviation"] / rows["spread_bp"]
    for h in timing.OWNER:
        for who in ("owner", "usual"):
            more[f"share_{who}_{h}"] = -100.0 * rows[f"{who}_{h}"] / rows["spread_bp"]
    for rule in arena.FILLS:  # a filled limit order pays the maker's fee instead of the taker's
        for name in ("wait", "both"):
            more[f"after_{name}_{rule}"] = rows[f"{name}_{rule}"] + rows[f"filled_{name}_{rule}"] * (taker - maker)
        more[f"beyond_{rule}"] = more[f"after_both_{rule}"] - more[f"after_wait_{rule}"]
        more[f"beyond_before_fees_{rule}"] = rows[f"both_{rule}"] - rows[f"wait_{rule}"]
    return pd.concat([rows, pd.DataFrame(more, index=rows.index)], axis=1)


def coarse(study: Study, rows: pd.DataFrame, column: str) -> pd.Series:
    """One value per day, the average over the contracts whose price step was coarse on that day."""
    method = study.design["method"]
    own = rows[(rows["step_bp"] >= method["coarse"]) & rows[column].notna()].groupby("day")[column]
    return own.mean()[own.count() >= method["fewest"]]


def effects(study: Study) -> List[Effect]:
    rows = tried(study)
    saving = coarse(study, rows, "share_best_0.0")
    late = coarse(study, rows, "share_best_2.0").reindex(saving.index)
    net = yardstick.by_day(rows, "net_0.1")
    first, second = saving.to_numpy(), late.to_numpy()

    def lost(mask: np.ndarray):
        return stats.ratio_test(first[mask] - second[mask], first[mask]).scaled(100.0) if first[mask].sum() > 0 else None

    return [mean_effect("saving", saving, scale=1.0),
            Effect("latency", pd.DatetimeIndex(saving.index), lost),
            mean_effect("must_trade", yardstick.by_day(rows, "best_0.1"), net=net, scale=1.0),
            mean_effect("owner", coarse(study, rows, "share_owner_10"), scale=1.0),
            mean_effect("beyond_waiting", yardstick.by_day(rows, "beyond_back"), scale=1.0),
            Effect("fade", pd.DatetimeIndex(net.index), lambda mask: yardstick.fade(net.index[mask], net.to_numpy()[mask]))]


def tables(study: Study) -> Dict[str, pd.DataFrame]:
    rows, method = tried(study), study.design["method"]
    seen = yardstick.measure(study, arena.imbalance, method["hold"], processes=PROCESSES)
    both = seen.merge(rows, on=["contract", "day"])
    both["fair"] = from_imbalance(both, method["hold"])
    start, end = study.development
    windows = {"Development": both[(both["day"] >= start) & (both["day"] <= end)]}
    if not study.sealed:
        windows["Later days"] = both[both["day"] > end]
    found = {"comparison": comparison(study, windows), "latency": latency(study, rows), "waiting": waiting(rows),
             "owners": owners(study, rows), "single": single(rows), "horizon": yardstick.horizon_table(seen, method["hold"]),
             "delay": yardstick.delay_table(seen)}
    both["taker"] = yardstick.after_fees(seen)
    found["calendar"] = yardstick.calendar_table(both, {
        "Best price, no delay, bp": "best_0.0", "Best price, 0.1 s, bp": "best_0.1", "10,000 dollars, 0.1 s, after fees, bp": "net_0.1",
        "The rule adds to waiting, bp": "beyond_back", "Taker who need not trade, bp": "taker"})
    found["contracts"] = yardstick.contract_table(both, {
        "10,000 dollars, 0.1 s, after fees, bp": "net_0.1", "Best price, 0.1 s, bp": "best_0.1",
        "Dollars at the best price, the rule": "room", "… the clock": "usual_room", "Price step, bp": "step_bp",
        "Best price, no delay, % of the spread": "share_best_0.0", "Placebo, bp": "placebo", "Seconds until the order": "seconds",
        "Imbalance at the sale": "sold", "Mid-price, no delay, bp": "mid_0.0", "… if the imbalance explained all, bp": "fair",
        "The rule adds to waiting, bp": "beyond_back", "Taker who need not trade, bp": "taker"})
    return found


def from_imbalance(both: pd.DataFrame, seconds: float) -> pd.Series:
    """
    The saving that would follow if price plus slope times imbalance were a fair game (the hypothesis of the proof): the slope of the
    move over the window, from the sums of the contract and day, times the distance between the imbalance at the sale and one half.
    """
    n, x, y, xx, xy = (both[f"{name}_{seconds}"] for name in ("n", "x", "y", "xx", "xy"))
    slope = (xy - x * y / n) / (xx - x**2 / n)  # basis points per unit of arena.imbalance, which runs from -1 to 1
    return slope * 2.0 * (0.5 - both["sold"])


def tested(values: pd.Series) -> tuple:
    test = stats.mean_test(values.to_numpy()) if len(values) >= 3 else None
    return (test.estimate, test.t) if test else (values.mean() if len(values) else np.nan, np.nan)


def comparison(study: Study, windows: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """The numbers of the talk (slides 24 and 28) next to ours, average over the contracts with a coarse price step; the last line has all eight."""
    cost = study.design["paper_latency"]
    paper = {delay: 100.0 * (cost["saving"] - dollars) / cost["spread"] for delay, dollars in zip(cost["seconds"], cost["dollars"])}
    lines = [("Saving, no delay, % of the spread", 100.0 * cost["saving"] / cost["spread"], "share_best_0.0"),
             ("… 0.1 s late", paper[0.1], "share_best_0.1"), ("… 2 s late", paper[2.0], "share_best_2.0"),
             ("… when the rule sees the book of another hour", np.nan, "share_placebo"),
             ("Standard deviation of one lot, % of the spread", 100.0 * cost["deviation"] / cost["spread"], "share_deviation"),
             ("Seconds until the order", np.nan, "seconds"), ("Orders in the last second, %", np.nan, "last_second")]
    out = pd.DataFrame({"Average": [title for title, _, _ in lines] + ["Part of the saving that the imbalance explains, %", "Minutes",
                                    "10,000 dollars, 0.1 s late, after fees, bp"],
                        "Paper": [number for _, number, _ in lines] + [np.nan, cost["minutes"], np.nan]})
    for name, own in windows.items():
        steps = own["step_bp"] >= study.design["method"]["coarse"]
        out[name] = [(100.0 if column == "last_second" else 1.0) * coarse(study, own, column).mean() for _, _, column in lines] \
            + [100.0 * coarse(study, own, "fair").mean() / coarse(study, own, "mid_0.0").mean(), own.loc[steps, "windows"].sum(),
               yardstick.by_day(own, "net_0.1").mean()]
    return out


def latency(study: Study, rows: pd.DataFrame) -> pd.DataFrame:
    """What is left of the saving when the order comes later: as a share of the spread (coarse steps) and in basis points (all contracts)."""
    out, cost, at_once = [], study.design["paper_latency"], coarse(study, rows, "share_best_0.0")
    for delay in study.module("timing").LATE:
        share, t = tested(coarse(study, rows, f"share_best_{delay}"))
        best, net = (tested(yardstick.by_day(rows, f"{kind}_{delay}")) for kind in ("best", "net"))
        sides = [yardstick.by_day(rows, f"book_{delay}_{side}").mean() for side in ("sell", "buy")]
        aware = coarse(study, rows, f"share_adjusted_{delay}").mean() if delay else share
        out.append({"Delay, s": delay, "% of the spread": share, "t": t, "… the rule knows its delay": aware,
                    "Lost by the delay, %": (at_once - coarse(study, rows, f"share_best_{delay}")).mean(),
                    "Lost in the paper, %": 100.0 * cost["dollars"][cost["seconds"].index(delay)] / cost["spread"] if delay else 0.0,
                    "… learned 15 days before": coarse(study, rows, f"share_old_{delay}").mean(), "Best price, bp": best[0],
                    "10,000 dollars, bp": net[0], "t (dollars)": net[1], "… selling": sides[0], "… buying": sides[1]})
    return pd.DataFrame(out)


def waiting(rows: pd.DataFrame) -> pd.DataFrame:
    """A limit order first: what it saves against an order at the end of the minute, alone and with the rule, for the four rules of the fill."""
    out = []
    for rule in arena.FILLS:
        added, t = tested(yardstick.by_day(rows, f"beyond_{rule}"))
        out.append({"Place in the queue": rule, "Filled, waiting %": 100 * yardstick.by_day(rows, f"filled_wait_{rule}").mean(),
                    "Filled, with the rule %": 100 * yardstick.by_day(rows, f"filled_both_{rule}").mean(),
                    "Waiting, after fees, bp": yardstick.by_day(rows, f"after_wait_{rule}").mean(),
                    "With the rule, after fees, bp": yardstick.by_day(rows, f"after_both_{rule}").mean(), "The rule adds, bp": added, "t": t,
                    "… before fees, bp": yardstick.by_day(rows, f"beyond_before_fees_{rule}").mean()})
    return pd.DataFrame(out)


def owners(study: Study, rows: pd.DataFrame) -> pd.DataFrame:
    """What is left to the owner of the resting order that was hit: by the rule (0.1 s late), and at the end of the minute whatever the book shows."""
    out = []
    for h in study.module("timing").OWNER:
        for who, title in (("owner", "the rule"), ("usual", "the clock")):
            share, t = tested(-coarse(study, rows, f"share_{who}_{h}"))
            result, t_bp = tested(yardstick.by_day(rows, f"{who}_{h}"))
            out.append({"Hit by": title, "Seconds later": h, "Result, % of the spread": share, "t": t,
                        "Result, all contracts, bp": result, "t (bp)": t_bp})
    return pd.DataFrame(out)


def single(rows: pd.DataFrame) -> pd.DataFrame:
    """Bitcoin alone, and the average of the contracts without the two thinnest books."""
    thick = [symbol for symbol in arena.LINEAR if symbol not in ("ROSEUSDT", "ENJUSDT")]
    groups = {"Bitcoin": ["BTCUSDT"], "Without ROSE and ENJ": thick, "All eight": list(arena.LINEAR)}
    wanted = {"Best price, 0.1 s": "best_0.1", "10,000 dollars, 0.1 s, after fees": "net_0.1", "The rule adds to waiting": "beyond_back"}
    out = []
    for name, symbols in groups.items():
        own = rows[rows["contract"].isin(symbols)]
        line = {"Contracts": name}
        for title, column in wanted.items():
            line[f"{title}, bp"], line[f"{title}, t"] = tested(yardstick.by_day(own, column))
        out.append(line)
    return pd.DataFrame(out)
