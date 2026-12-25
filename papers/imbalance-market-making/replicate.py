"""
Cartea, Donnelly and Jaimungal (2018): a market maker who quotes by the imbalance of the two best queues.

``quoting`` holds the model, the best rule and the simulation of a day. Here the days are put together: averages over the four
contracts with the widest price step of each day, then over days. The yardstick shows what the imbalance is worth to a taker.
"""

from functools import lru_cache

import numpy as np
import pandas as pd

from paperlab import arena, crew, fees, stats, yardstick
from paperlab.study import Effect, mean_effect

INTC = {"naive_certain": -11.98, "one_certain": -9.42, "five_certain": 24.45, "five_random": 2.40}  # Tables 2, 3, 5 and 7
AVERAGE = {"naive_certain": -10.13, "one_certain": 6.77, "five_certain": 19.81, "five_random": 3.49}  # of the 11 stocks, same tables
NAMES = {"naive_certain": "Sharpe ratio, always quoting", "one_certain": "… best rule without the imbalance",
         "five_certain": "… best rule with five imbalance states", "five_random": "… the same with cautious fills"}
FILLED = {"certain": "every market order (paper)", "random": "cautious, by chance (paper)", "front": "first in the queue", "middle": "middle of the queue",
          "back": "end of the queue", "through": "only when the price passes"}


@lru_cache(maxsize=None)
def panel(study) -> pd.DataFrame:
    """One row per contract and day: price step, rules, single waiting orders and the counts of the day itself."""
    quoting, method = study.module("quoting"), study.design["method"]
    days = [f"{day:%Y-%m-%d}" for day in yardstick.calendar(study)]
    frame = pd.concat(crew.each(lambda symbol: quoting.contract(symbol, days, method), arena.LINEAR), ignore_index=True)
    frame["day"] = pd.to_datetime(frame["day"])
    frame["wide"] = frame.groupby("day")["step_bp"].rank(ascending=False, method="first") <= method["wide"]
    return priced(study, frame)


def priced(study, frame: pd.DataFrame) -> pd.DataFrame:
    """Adds what a fill earned and paid, in basis points, and the effects of single contracts."""
    client, least = study.design["costs"]["client"], study.design["method"]["least_fills"]
    out = {"gain": frame["five_certain_sharpe"] - frame["one_certain_sharpe"], "naive_loss": -frame["naive_certain_sharpe"],
           "stayers_loss": -frame["wait_0_front_sum"] / frame["wait_0_front_known"].where(frame["wait_0_front_known"] >= least)}
    paid = {name: [fees.fee("bybit", "linear", name, day) for day in frame["day"]] for name in {client, "best"}}
    for rule in ("naive", "five"):
        for fill in FILLED:
            key = f"{rule}_{fill}"
            if f"{key}_fills" not in frame:
                continue
            n = frame[f"{key}_fills"].where(frame[f"{key}_fills"] >= least)
            out[f"{key}_a_fill"] = frame[f"{key}_profit"] / n
            out[f"{key}_half_a_fill"] = frame[f"{key}_earned"] / n
            out[f"{key}_close_a_fill"] = frame[f"{key}_close"] / n
            for who, fee in paid.items():
                maker, taker = np.array([f.maker for f in fee]), np.array([f.taker for f in fee])
                out[f"{key}_{who}"] = (frame[f"{key}_profit"] - frame[f"{key}_close"] - taker * frame[f"{key}_left"]) / n - maker
    return pd.concat([frame, pd.DataFrame(out)], axis=1)


def wide(frame: pd.DataFrame, column: str) -> pd.Series:
    """One value per day: the average over the contracts with a wide price step."""
    return frame[frame["wide"]].groupby("day")[column].mean().dropna()


def effects(study):
    frame = panel(study)
    gain = wide(frame, "gain")
    return [
        mean_effect("imbalance_gain", gain, scale=1.0),
        mean_effect("cautious_fills", wide(frame, "five_random_sharpe"), scale=1.0),
        mean_effect("naive_loss", wide(frame, "naive_loss"), scale=1.0),
        mean_effect("stayers_loss", wide(frame, "stayers_loss"), scale=1.0),
        mean_effect("resting_rule", wide(frame, "five_back_a_fill"), wide(frame, f"five_back_{study.design['costs']['client']}"), scale=1.0),
        Effect("gain_fades", pd.DatetimeIndex(gain.index), lambda mask: yardstick.fade(gain.index[mask], gain.to_numpy()[mask])),
    ]


# ---------------------------------------------------------------------------- the tables


def newest(study, frame: pd.DataFrame) -> pd.DataFrame:
    """The later days once they are open, the development days before."""
    return frame if study.sealed else frame[frame["day"] > study.development[1]]


def together(study, frame: pd.DataFrame, key: str) -> float:
    """Sharpe ratio as in the paper: all sessions of a contract in one ratio, then the average over the contracts by their days among the wide."""
    own = frame[frame["wide"] & frame[f"{key}_sharpe"].notna()].groupby("contract")
    n, x, xx = (own[f"{key}_{name}"].sum() for name in ("n", "x", "xx"))
    spread = np.sqrt((xx - x**2 / n) / (n - 1.0))
    ratio = (x / n / spread).where(spread > 0, 0.0) * np.sqrt(study.design["method"]["sessions_a_year"])
    return float(np.average(ratio, weights=own.size())) if len(ratio) else np.nan


def paper(study, frame: pd.DataFrame) -> pd.DataFrame:
    """The numbers of the paper beside ours."""
    rows = [(label, INTC[key], AVERAGE[key], f"{key}_sharpe", 1.0) for key, label in NAMES.items()]
    rows += [("Market orders that take the whole queue, imbalance against them %", 5.0, 13.4, "empties_0", 100.0),
             ("… imbalance with them %", 32.0, 54.9, "empties_4", 100.0)]
    rows += [(f"Price change after a market order, imbalance {name}, steps", there, np.nan, f"move_{k}", 1.0)
             for k, (name, there) in enumerate((("against it", 0.044), ("neutral", 0.211), ("with it", 0.457)))]
    table = pd.DataFrame([{"Average": label, "Paper, Intel": intel, "Paper, 11 stocks": average} for label, intel, average, _, _ in rows])
    joined = {"Average": "What the imbalance adds, all sessions of a contract in one ratio", "Paper, Intel": INTC["five_certain"] - INTC["one_certain"],
              "Paper, 11 stocks": AVERAGE["five_certain"] - AVERAGE["one_certain"]}
    samples = {"Development": frame[frame["day"] <= study.development[1]]}
    if not study.sealed:
        samples["Later"] = newest(study, frame)
    for name, own in samples.items():
        table[name] = [scale * wide(own, column).mean() for *_, column, scale in rows]
        joined[name] = together(study, own, "five_certain") - together(study, own, "one_certain")
    return pd.concat([table[:len(NAMES)], pd.DataFrame([joined]), table[len(NAMES):]], ignore_index=True)


def fills(frame: pd.DataFrame, rule: str) -> pd.DataFrame:
    """What a fill earns and pays under each answer to the question who is filled, in basis points."""
    rows = []
    for fill, label in FILLED.items():
        key = f"{rule}_{fill}"
        if f"{key}_a_fill" not in frame:
            continue
        gross, half = wide(frame, f"{key}_a_fill"), wide(frame, f"{key}_half_a_fill")
        test = stats.mean_test(gross) if len(gross) >= 3 else None
        rows.append({"Filled": label, "Fills a day": wide(frame, f"{key}_fills").mean(), "Half-spread": half.mean(),
                     "Price moves against it": (half - gross).mean(), "Before fees": gross.mean(), "t": test.t if test else np.nan,
                     "Closing": wide(frame, f"{key}_close_a_fill").mean(), "After regular fees": wide(frame, f"{key}_regular").mean(),
                     "After the best fees": wide(frame, f"{key}_best").mean(), "Sharpe before fees": wide(frame, f"{key}_sharpe").mean()})
    return pd.DataFrame(rows)


def states(frame: pd.DataFrame) -> pd.DataFrame:
    """Single waiting orders by the state of the book, seen from the side of the order; profits in basis points ten seconds after the fill."""
    rows, total = [], sum(frame[f"wait_{k}_sent"] for k in range(5))
    for k, label in enumerate(("own queue much shorter", "shorter", "equal", "longer", "much longer")):
        own = frame.assign(share=100.0 * frame[f"wait_{k}_sent"] / total, half=frame[f"wait_{k}_half"] / frame[f"wait_{k}_sent"])
        row = {"State": label, "Share of orders %": wide(own, "share").mean(), "Half-spread": wide(own, "half").mean()}
        for name in arena.FILLS:
            known = frame[f"wait_{k}_{name}_known"]
            own = own.assign(filled=100.0 * frame[f"wait_{k}_{name}_filled"] / frame[f"wait_{k}_sent"],
                             gain=frame[f"wait_{k}_{name}_sum"] / known.where(known >= 20))
            row |= {f"Filled in 1 s, {name} %": wide(own, "filled").mean(), f"A fill, {name}": wide(own, "gain").mean()}
        rows.append(row)
    return pd.DataFrame(rows)


def by_half_year(study, frame: pd.DataFrame, taker: pd.DataFrame) -> pd.DataFrame:
    """Does it fade? The effects on the wide contracts beside what the imbalance is worth to a taker of all eight."""
    hold = study.design["method"]["hold"]
    table = yardstick.calendar_table(taker, {f"Move in {hold:g} s after a strong imbalance": f"gross_{hold}", "Taker after fees": "taker"})
    half = {day: f"{day.year}, {'first' if day.month < 7 else 'second'} half" for day in frame["day"].unique()}
    for title, column in (("Imbalance adds, Sharpe", "gain"), ("Cautious fills, Sharpe", "five_random_sharpe"),
                          ("First in the queue, bp", "five_front_a_fill"), ("End of the queue, bp", "five_back_a_fill"), ("… after fees", "five_back_regular"),
                          ("Order against the imbalance loses, bp", "stayers_loss")):
        values = wide(frame, column)
        table[title] = table["Half-year"].map(values.groupby(values.index.map(half)).mean())
    return table


def by_contract(study, frame: pd.DataFrame, taker: pd.DataFrame) -> pd.DataFrame:
    hold = study.design["method"]["hold"]
    both = taker.merge(frame.drop(columns="step_bp"), on=["contract", "day"]).assign(among=lambda x: 100.0 * x["wide"])
    return yardstick.contract_table(both, {
        "Imbalance adds, Sharpe": "gain", "Price step, bp": "tick_bp", "Among the wide steps, % of days": "among", "Always quoting, Sharpe": "naive_certain_sharpe",
        "First in the queue, bp": "five_front_a_fill", "End of the queue, bp": "five_back_a_fill", "… after fees": "five_back_regular",
        "Order against the imbalance loses, bp": "stayers_loss", f"Move in {hold:g} s after a strong imbalance": f"gross_{hold}", "Taker after fees": "taker"})


def tables(study):
    quoting, hold = study.module("quoting"), study.design["method"]["hold"]
    frame = panel(study)
    taker = yardstick.measure(study, quoting.imbalance_signal, hold)
    taker["taker"] = yardstick.after_fees(taker)
    late, late_taker = newest(study, frame), newest(study, taker)
    return {"paper": paper(study, frame), "fills": fills(late, "five"), "naive_fills": fills(late, "naive"), "states": states(late),
            "horizon": yardstick.horizon_table(late_taker, hold), "delay": yardstick.delay_table(late_taker),
            "calendar": by_half_year(study, frame, taker), "contracts": by_contract(study, late, late_taker)}
