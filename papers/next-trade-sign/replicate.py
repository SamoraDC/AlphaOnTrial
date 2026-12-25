"""
Muni Toke and Yoshida (2020): which side does the next market order hit, and what is it worth to know it?

``model`` learns and judges one contract and day. Here its numbers are averaged over the contracts of a day, and days are the observations.
The common yardstick asks the forecast of the full model the questions of all studies.
"""

from functools import lru_cache
from typing import Dict

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, yardstick
from paperlab.study import Effect, mean_effect

PROCESSES = 2
BITCOIN = "BTCUSDT"

# title, name in ``model.judged``, Figure 8 and Figure 9 of the paper (our reading of the marks, averaged over the stocks)
FORECASTS = (("Same side as the last order", "last", 81.5, 0.0), ("… if every fill were an order of its own", "raw", np.nan, np.nan),
             ("Side of the longer queue", "imbalance", 76.6, 72.4), ("Best simple rule of the morning", "simple", np.nan, np.nan),
             ("Hawkes model", "hawkes", 78.0, 37.2), ("Ratio model: flow", "flow", 77.7, 37.9),
             ("Ratio model: book, last side", "state", 84.5, 37.7), ("… with the books of other orders", "chance", np.nan, np.nan),
             ("… learned 15 days earlier", "old", np.nan, np.nan), ("Ratio model: book, last side, flow", "full", 87.0, 52.4))


# ----------------------------------------------------------------------- contracts and days


@lru_cache(maxsize=None)
def judged(study) -> pd.DataFrame:
    """One row per contract and day: the numbers of ``model.judged`` and those of the yardstick."""
    model, plan = study.module("model"), study.design["method"]
    used = {name: plan[name] for name in ("learn_hours", "gap_minutes", "least_orders", "most_orders", "hold", "sure")}
    learning = {name: plan[name] for name in ("learn_hours", "gap_minutes", "least_orders", "most_orders")}  # what the fits depend on
    pairs = [(symbol, f"{day:%Y-%m-%d}") for symbol in arena.LINEAR for day in yardstick.calendar(study)]
    crew.each(lambda pair: len(model.fitted(study.slug, *pair, learning)), pairs, PROCESSES)
    rows = pd.DataFrame(crew.each(lambda pair: model.row(study.slug, *pair, learning, used, tuple(plan["horizons"])), pairs, PROCESSES))
    rows = rows.reset_index(drop=True).assign(day=[pd.Timestamp(day) for _, day in pairs], contract=[symbol for symbol, _ in pairs])
    measured = yardstick.measure(study, model.signal(study.slug, learning), plan["hold"], processes=PROCESSES)
    out = measured.drop(columns="tick_bp").merge(rows, on=["contract", "day"])
    return out.copy().assign(  # one block of memory again after the merge
        gain_last=out["hit_state"] - out["hit_last"], gain_simple=out["hit_state"] - out["hit_simple"], gain_turns=out["turn_full"] - out["turn_hawkes"],
        stale=out["move_expected_10.0"] - out["move_unexpected_10.0"],
        after_fees=yardstick.after_fees(out, 0.1, study.design["costs"]["client"]), coarse=out["tick_bp"] >= plan["coarse_bp"])


def effects(study):
    frame = judged(study)
    gross, net = yardstick.by_day(frame, "take_0.1"), yardstick.by_day(frame, "after_fees")
    return [
        *(mean_effect(name, yardstick.by_day(frame, column), scale=1.0) for name, column in
          (("gain_last", "gain_last"), ("gain_simple", "gain_simple"), ("gain_turns", "gain_turns"), ("stale_orders", "stale"))),
        mean_effect("taker", gross, net, scale=1.0),
        Effect("taker_fades", pd.DatetimeIndex(gross.index), lambda mask: yardstick.fade(gross.index[mask], gross.to_numpy()[mask])),
    ]


# ------------------------------------------------------------------------------- the tables


def newest(study, frame: pd.DataFrame) -> pd.DataFrame:
    """The later days once they are open, the development days before."""
    return frame if study.sealed else frame[frame["day"] > study.development[1]]


def average(frame: pd.DataFrame, column: str) -> float:
    return yardstick.by_day(frame, column).mean() if column in frame else np.nan


def periods(study, frame: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    early = {"development": frame[frame["day"] <= study.development[1]]}
    return early if study.sealed else early | {"later": newest(study, frame)}


def models(study, frame: pd.DataFrame) -> pd.DataFrame:
    """Figures 8 and 9 beside ours: share of the sides named rightly, over all orders and over those on the other side than the last."""
    rows, frame = [], frame.assign(hit_raw=frame["raw_last"])
    bitcoin = frame[frame["contract"] == BITCOIN]
    for title, name, paper, turns in FORECASTS:
        rows.append({"Forecast": title, "Paper %": paper, **{f"{when.capitalize()} %": average(own, f"hit_{name}") for when, own in periods(study, frame).items()},
                     **{f"Bitcoin in {when} %": average(own, f"hit_{name}") for when, own in periods(study, bitcoin).items()},
                     "Paper at side changes %": turns, **{f"{when.capitalize()} at side changes %": average(own, f"turn_{name}") for when, own in periods(study, frame).items()}})
    return pd.DataFrame(rows)


def ages(study, frame: pd.DataFrame) -> pd.DataFrame:
    """Hits when the forecast is some tenths of a second old at the arrival of the order."""
    rows = [("up to the order, as in the paper", "hit_{}"), *((f"the last book, {age:g} s before the order", f"aged_{{}}_{age}") for age in (0.0, 0.1, 0.5, 1.0))]
    names = (("Same side %", "last"), ("Ratio model: book, last side %", "state"), ("… with flow %", "full"))
    return pd.DataFrame([{"What is known": title, **{column: average(newest(study, frame), pattern.format(name)) for column, name in names}} for title, pattern in rows])


def worth(study, frame: pd.DataFrame) -> pd.DataFrame:
    """
    What a hit is worth, by the probability that the full model gives to its own forecast: all orders of a contract together, then the average
    over the contracts with at least 100 such orders. The hits needed are those at which a round trip with these average moves earns its cost
    (the last theorem of the proof); above 100% no forecast is good enough.
    The moves begin with the last book before the order, a moment that no trader knows in advance: they flatter the follower.
    """
    own, h = newest(study, frame), study.design["method"]["hold"]
    fee = own["day"].map(lambda day: 2.0 * fees.fee("bybit", "linear", study.design["costs"]["client"], day).taker)
    cost = (own["cross_0.1"] + fee).groupby(own["contract"]).mean()
    total, rows = own.groupby("contract")[[c for c in own if c.startswith("sure") and c.endswith(f"_{h}")]].sum(), []
    everything = sum(total[f"sure{k}_n_{h}"] for k in range(5))
    for k, title in enumerate(("50 to 60%", "60 to 70%", "70 to 80%", "80 to 90%", "90% or more")):
        n, hit, gain, loss = (total[f"sure{k}_{name}_{h}"] for name in ("n", "hit", "with", "against"))
        some = n >= 100
        n, hit, gain, loss = n[some], hit[some], gain[some] / hit[some], loss[some] / (n - hit)[some]
        needed = 100.0 * (loss.mean() + cost[some].mean()) / (gain.mean() + loss.mean()) if gain.mean() + loss.mean() > 0 else np.nan
        rows.append({"Probability of the model": title, "Contracts": int(some.sum()), "Share of the orders %": (100.0 * n / everything[some]).mean(),
                     "Hits %": (100.0 * hit / n).mean(), "Price with the forecast after a hit, bp": gain.mean(), "Price against it after a miss, bp": loss.mean(),
                     "On average, bp": ((hit * gain - (n - hit) * loss) / n).mean(), "Cost of a round trip, bp": cost[some].mean(),
                     "Hits needed %": needed})
    return pd.DataFrame(rows)


def quotes(study, frame: pd.DataFrame) -> pd.DataFrame:
    """Waiting orders by what the model expects, under the four answers to the question who is filled; bp per fill, before fees."""
    own, rows = newest(study, frame), []
    total = own.groupby("contract")[[c for c in own if c.startswith("quote_")]].sum()
    for title, name in (("Both sides, always", "all"), ("On the side that the model expects to be hit", "expected"), ("On the other side", "other"),
                        ("Expected with 80% or more", "sure_expected"), ("… and the other side then", "sure_other")):
        some = total[total[f"quote_{name}_sent"] >= 100]
        rows.append({"Waiting orders": title, "Contracts": len(some), "Filled at the end of the queue %": (100.0 * some[f"quote_{name}_back_filled"] / some[f"quote_{name}_sent"]).mean(),
                     **{f"Filled: {rule}": (some[f"quote_{name}_{rule}_gain"] / some[f"quote_{name}_{rule}_n"]).mean() for rule in arena.FILLS}})
    return pd.DataFrame(rows)


def tables(study) -> Dict[str, pd.DataFrame]:
    frame, hold = judged(study), study.design["method"]["hold"]
    frame = frame.assign(coarse_share=100.0 * frame["coarse"], gain_coarse=frame["gain_simple"].where(frame["coarse"]), gain_fine=frame["gain_simple"].where(~frame["coarse"]))
    named = {"Above the best simple rule, points": "gain_simple", "Above the last side, points": "gain_last", "Taker 0.1 s late, bp": "take_0.1"}
    by_contract = {**named, "… after half-spreads": "thin", "… 10 thousand dollars": "deep", "… after fees": "after_fees", "Expected less unexpected orders, bp": "stale",
                   "Waiting order loses to an expected order, bp": "loss_expected_10.0", "… to an unexpected one, bp": "loss_unexpected_10.0",
                   "Same side %": "hit_last", "Seconds between orders": "wait", "Price step, bp": "tick_bp", "Days with a coarse step %": "coarse_share"}
    half = [f"{day.year}, {'first' if day.month < 7 else 'second'} half" for day in frame["day"]]
    by_half = yardstick.calendar_table(frame, {"Same side %": "hit_last", "Ratio model %": "hit_state", **named, "… after fees": "after_fees", "Expected less unexpected orders, bp": "stale"})
    for title, column in (("Coarse steps, points", "gain_coarse"), ("Fine steps, points", "gain_fine")):
        by_half[title] = by_half["Half-year"].map(frame.groupby(half)[column].mean())
    frame = frame.assign(thin=frame["take_0.1"] - frame["touch_0.1"], deep=frame["take_0.1"] - frame["cross_0.1"])
    late = newest(study, frame)
    return {"models": models(study, frame), "ages": ages(study, frame), "worth": worth(study, frame), "quotes": quotes(study, frame),
            "horizon": yardstick.horizon_table(late, hold), "delay": yardstick.delay_table(late), "calendar": by_half,
            "contracts": yardstick.contract_table(late, by_contract),
            "early_contracts": yardstick.contract_table(periods(study, frame)["development"], by_contract)}  # stays when the later days are open
