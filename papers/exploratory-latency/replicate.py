"""
The two strategies of the paper on its own contract, first as a naive backtest and then with a delay, and the lead of
Binance over Bybit on eight more contracts with the shared yardstick.

In the paper's week an observation is an hour, because eight days are too few for a test; on the later days it is a day.
"""

from functools import lru_cache
from typing import Callable, List, Optional

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, stats, yardstick
from paperlab.study import Effect

SYMBOL, KIND = "BTCUSD", "inverse"  # the contract of the paper
FIRST, LAST = pd.Timestamp("2023-04-14 19:43:04"), pd.Timestamp("2023-04-21 20:10:02")  # section 3.2
WEEK = pd.date_range("2023-04-14", "2023-04-21")


def effects(study) -> List[Effect]:
    sent, held = everything(study)
    lead, book = by_time(sent[sent["rule"] == "lead-lag"]), by_time(sent[sent["rule"] == "imbalance"])
    late = by_time(held[(held["rule"] == "lead-lag") & (held["delay"] == study.design["costs"]["delay"])])
    others = lead_of_binance(study)
    others = yardstick.by_day(others[others["contract"] != SYMBOL], "take_0.1")
    return [
        Effect("leadlag", lead.index, ratio(lead["naive"], lead["n"])),
        Effect("imbalance", book.index, ratio(book["naive"], book["n"])),
        Effect("winners_missed", lead.index, lambda mask: missed_test(lead[mask])),
        Effect("round_trip", late.index, ratio(late["left"], late["n"]), net=ratio(late["left"] - late["fee"], late["n"])),
        Effect("other_contracts", others.index, lambda mask: stats.mean_test(others[mask])),
        Effect("fade", others.index, lambda mask: yardstick.fade(others.index[mask], others[mask].to_numpy())),
    ]


# ---------------------------------------------------------------- the paper's contract


def days(study) -> List[str]:
    """The paper's week and the shared days that the study may see, without those before the paper's sample."""
    shared = arena.CALENDAR[arena.CALENDAR > WEEK[-1]]
    return [f"{day:%Y-%m-%d}" for day in study.visible(pd.Series(0, index=WEEK.append(shared))).index]


def daily(study, name: str, stamps: List[str], **options) -> pd.DataFrame:
    """A function of ``orders.py`` for each day, one after the other below each other."""
    kept = study.module("orders").kept
    found = crew.each(lambda stamp: kept(study.slug, name, SYMBOL, stamp, KIND, options), stamps, 3)
    return pd.concat([frame.assign(day=pd.Timestamp(stamp)) for stamp, frame in zip(stamps, found)], ignore_index=True)


@lru_cache(maxsize=1)  # this file is compiled anew for every run
def everything(study) -> tuple:
    """
    All orders and all positions with the instant to which they belong, inside the hours of the experiment.

    ``n`` counts orders whose later price is known, ``gain`` is the later gain of an order that met the next book and was
    filled there because the price was not worse, ``filled`` counts them.
    """
    sent, held = daily(study, "sent", days(study)), daily(study, "held", days(study))
    sent = sent.assign(naive=sent["naive_0.0"], n=1.0, filled=1.0 - sent["missed_0.0"]).dropna(subset=["naive"])
    sent["gain"] = sent["market_0.0"] * sent["filled"]
    client = study.design["costs"]["client"]
    paid = held["day"].map({day: 2.0 * fees.fee("bybit", KIND, client, day).taker for day in held["day"].unique()})
    held = held.assign(left=held["mid"] - held["paid"], fee=paid, n=1.0, row=held["end"]).dropna(subset=["left"])
    return timed(sent), timed(held)


def timed(frame: pd.DataFrame) -> pd.DataFrame:
    """Adds ``when``: the hour in the paper's week, the day later on. Drops what lies outside the experiment."""
    moment = frame["day"] + pd.to_timedelta(frame["row"] * 100, unit="ms")
    week = frame["day"].isin(WEEK)
    return frame.assign(when=moment.dt.floor("h").where(week, frame["day"]))[~week | ((moment >= FIRST) & (moment <= LAST))]


def by_time(frame: pd.DataFrame) -> pd.DataFrame:
    """Sums per observation. Hours and days without an order stay, with zeros: they carry no weight in a ratio."""
    hours = pd.date_range(FIRST.floor("h"), LAST.floor("h"), freq="h")
    later = pd.DatetimeIndex(sorted(set(frame["day"]) - set(WEEK)))
    return frame.drop(columns=["day", "rule"]).groupby("when").sum().reindex(hours.append(later), fill_value=0.0)


def ratio(top: pd.Series, count: pd.Series) -> Callable[[np.ndarray], Optional[stats.Test]]:
    """The mean over all orders of a window, with an error that respects that orders of one hour or day belong together."""
    return lambda mask: stats.ratio_test(top[mask], count[mask]) if count[mask].sum() > 0 else None


def missed_test(sums: pd.DataFrame) -> Optional[stats.Test]:
    """Mean gain on paper of all orders less the mean gain of the filled ones: the bias of a backtest that fills all."""
    n, filled = sums["n"].sum(), sums["filled"].sum()
    if not n or not filled:
        return None
    everyone, lucky = sums["naive"].sum() / n, sums["gain"].sum() / filled
    push = (sums["naive"] - everyone * sums["n"]) / n - (sums["gain"] - lucky * sums["filled"]) / filled
    return stats.influence_test(everyone - lucky, push.to_numpy(), np.ones(len(sums), bool), len(sums))


# --------------------------------------------------------------- the shared yardstick


@lru_cache(maxsize=1)
def lead_of_binance(study) -> pd.DataFrame:
    """The yardstick on the paper's contract and the eight others; only shared days."""
    signal, rule = study.module("orders").lag, study.design["yardstick"]
    parts = [yardstick.measure(study, signal, rule["seconds"], contracts, kind, rule["strong"], "lag", processes=3)
             for contracts, kind in (((SYMBOL,), KIND), (arena.LINEAR, "linear"))]
    return pd.concat(parts, ignore_index=True)


# ------------------------------------------------------------------------- tables


def tables(study) -> dict:
    sent, held = everything(study)
    lag = lead_of_binance(study).copy()
    linear, seconds = lag[lag["contract"] != SYMBOL], study.design["yardstick"]["seconds"]
    lag["left"] = np.where(lag["contract"] == SYMBOL, yardstick.after_fees(lag, kind=KIND), yardstick.after_fees(lag))
    asked = {"Late by 0.1 s, bp": "take_0.1", "At once, bp": "take_0.0", "Move after 2 s, bp": f"gross_{seconds}",
             "After book and fees, bp": "left", "Round trips a day": "trips_0.1"}
    return {
        "paper": beside_the_paper(sent, held),
        "experiment": experiment(daily(study, "probes", [f"{day:%Y-%m-%d}" for day in WEEK], delay=0.0)),
        "variants": variants(study),
        "late": by_delay(sent, held),
        "years": by_half_year(sent, held),
        "horizon": yardstick.horizon_table(linear, seconds),
        "delay": yardstick.delay_table(linear),
        "delay_inverse": yardstick.delay_table(lag[lag["contract"] == SYMBOL], KIND),
        "calendar": yardstick.calendar_table(lag, asked),
        "contracts": yardstick.contract_table(lag, {**asked, "Price step, bp": "tick_bp"}),
    }


def beside_the_paper(sent: pd.DataFrame, held: pd.DataFrame) -> pd.DataFrame:
    """Tables 8 and 9 next to ours, in the paper's week."""
    published = {"lead-lag": [624, 2.086, 100 * 381 / 624, 1.455, 1.374, None, 3.689, 1.782, None],
                 "imbalance": [466, 1.834, 100 * 352 / 466, 1.523, 1.439, None, 3.873, 2.317, None]}
    names = ["Orders", "Gain on paper, bp", "Filled at the price seen %", "Gain of the filled orders, bp",
             "Gain of market orders, bp", "… one book later, bp", "Round trip on paper, bp",
             "… of market orders, bp", "… of 10,000 dollars, 0.1 s late, bp"]
    out = {"In the paper's week": names}
    for rule in published:
        own, kept = (f[f["day"].isin(WEEK) & (f["rule"] == rule)] for f in (sent, held))
        late = kept[kept["delay"] == 0.1]
        out[f"{rule.capitalize()}, paper"] = published[rule]
        out[f"{rule.capitalize()}, ours"] = [
            len(own), own["naive"].mean(), 100 * own["filled"].mean(), own["gain"].sum() / own["filled"].sum(),
            own["market_0.0"].mean(), own["market_0.1"].mean(), own["trip"].mean(), own["trip_next"].mean(), late["left"].mean()]
    return pd.DataFrame(out)


def experiment(sums: pd.DataFrame) -> pd.DataFrame:
    """The buy and the sell order at every trigger: how often the price has gone, and what that costs (Tables 3, 6 and 7)."""
    moment = sums["day"] + pd.to_timedelta(sums["minute"], unit="min")
    s = sums[(moment >= FIRST) & (moment <= LAST)].drop(columns="day").sum()
    slope = (s["xy"] - s["naive"] * s["slip"] / s["n"]) / (s["xx"] - s["naive"] ** 2 / s["n"])
    return pd.DataFrame([
        ("Trigger events of the three markets, thousands", 797.16 + 134.78 + 30.69, s["triggers"] / 1e3),
        ("Seconds from a trigger to the later price", 1.48, s["seconds"] / s["triggers"]),
        ("Orders that miss the price seen %", 1.354, 100 * s["missed"] / s["n"]),
        ("… when the price then moves against the order or stays %", 0.088, 100 * (s["missed"] - s["missed_up"]) / (s["n"] - s["up"])),
        ("… when it moves in favour %", None, 100 * s["missed_up"] / s["up"]),
        ("Slippage per basis point of later gain, bp", 0.0486, -slope),
    ], columns=["At every trigger, both sides", "Paper", "Ours"])


def variants(study) -> pd.DataFrame:
    """Choices that the paper leaves open or that our data force on us, in the paper's week."""
    choices = {"as designed": {}, "price seen: the book after the trigger": {"seen": 0},
               "later price: ten of our triggers": {"horizon": 10},
               "later price: the last book before it": {"read": 1},
               "Binance known 0.1 s earlier": {"travel": -65.0}, "Binance known 0.1 s later": {"travel": 135.0},
               "Binance known 0.2 s later": {"travel": 235.0}, "without the first day": {}}
    rows = []
    for name, options in choices.items():
        own = daily(study, "sent", [f"{day:%Y-%m-%d}" for day in WEEK], **options)
        own = timed(own.dropna(subset=["naive_0.0"]))
        if name == "without the first day":  # it fitted the paper's model of failures; Table 8 does not say whether it is left out
            own = own[own["when"] >= FIRST + pd.Timedelta("1D")]
        row = {"Lead-lag and imbalance": name}
        for rule in ("lead-lag", "imbalance"):
            part = own[own["rule"] == rule]
            row |= {f"{rule.capitalize()}: orders": len(part), f"{rule.capitalize()}: on paper, bp": part["naive_0.0"].mean(),
                    f"{rule.capitalize()}: 0.1 s late, bp": part["market_0.1"].mean()}
        rows.append(row)
    return pd.DataFrame(rows)


def by_delay(sent: pd.DataFrame, held: pd.DataFrame) -> pd.DataFrame:
    """The paper's lead-lag rule by delay, all days together. A delay of zero meets the first book after the trigger."""
    sent, held, rows = sent[sent["rule"] == "lead-lag"], held[held["rule"] == "lead-lag"], []
    for d in arena.DELAYS:
        kept = held[held["delay"] == d]
        rows.append({"Delay, s": d, "Filled at the price seen %": 100 * (1 - sent[f"missed_{d}"].mean()),
                     "Gain of market orders, bp": sent[f"market_{d}"].mean(),
                     "Round trip at mid-prices, bp": kept["mid"].mean(), "Through the book, bp": kept["paid"].mean(),
                     "Left before fees, bp": kept["left"].mean(), "After regular fees, bp": (kept["left"] - kept["fee"]).mean()})
    return pd.DataFrame(rows)


def by_half_year(sent: pd.DataFrame, held: pd.DataFrame) -> pd.DataFrame:
    """The paper's two rules through the years, on the paper's contract."""
    def half(day: pd.Series) -> pd.Series:
        text = day.dt.year.astype(str) + ", " + np.where(day.dt.month < 7, "first", "second") + " half"
        return text.where(~day.isin(WEEK), "the paper's week")

    rows = []
    for name, own in sent.assign(half=half(sent["day"])).groupby("half", sort=False):
        lead, book = own[own["rule"] == "lead-lag"], own[own["rule"] == "imbalance"]
        kept = held[(half(held["day"]) == name) & (held["rule"] == "lead-lag") & (held["delay"] == 0.1)]
        rows.append({"Half-year": name, "Days": own["day"].nunique(), "Lead-lag orders a day": len(lead) / own["day"].nunique(),
                     "On paper, bp": lead["naive"].mean(), "Filled %": 100 * lead["filled"].mean(),
                     "Filled orders, bp": lead["gain"].sum() / max(lead["filled"].sum(), 1), "0.1 s late, bp": lead["market_0.1"].mean(),
                     "Round trip after fees, bp": (kept["left"] - kept["fee"]).mean(),
                     "Imbalance orders a day": len(book) / own["day"].nunique(), "Imbalance on paper, bp": book["naive"].mean()})
    return pd.DataFrame(rows)
