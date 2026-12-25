"""
How much of the next half second of a slow Bitcoin market can be forecast, and what the paper's rule, a late order and the resting
orders on the other side make of it.

The R² of a day is that of a regression on its first 18 hours for the 6 hours that follow, in the proportion of the paper. The signal that
trades is a regression on the four sampled days before, as for every strategy of the shared yardstick (features.py). An observation is a day.
"""

from functools import lru_cache
from typing import Dict, List

import numpy as np
import pandas as pd

from paperlab import arena, crew, stats, yardstick
from paperlab.study import Effect, mean_effect

INVERSE, USDT = "BTCUSD", "BTCUSDT"
CONTRACTS = {INVERSE: "inverse", **{symbol: "linear" for symbol in arena.LINEAR}}
ALL = ("own", "twin", "binance")
MODELS = {  # name: target, markets, whether Bybit's prices are last trades
    "r2": ("mid", ALL, False), "r2_long": ("mid_long", ALL, False), "r2_late": ("late", ALL, False),
    "r2_traded": ("traded", ALL, True), "r2_bybit": ("mid", ("own", "twin"), False), "r2_own": ("mid", ("own",), False)}
PROCESSES = 2
STRONG = 0.1  # share of the steps in which the forecast is beyond the threshold


# ---------------------------------------------------------------------- the forecasts


@lru_cache(maxsize=None)  # this file is compiled anew for every run
def sums(study, travel: float, contracts: tuple = tuple(CONTRACTS)) -> Dict[tuple, pd.DataFrame]:
    """The sums of products of every contract and day."""
    pairs = [(symbol, day) for symbol in contracts for day in yardstick.calendar(study)]
    kept = study.module("features").kept_moments
    found = crew.each(lambda p: kept(study.slug, p[0], f"{p[1]:%Y-%m-%d}", CONTRACTS[p[0]], travel), pairs, PROCESSES)
    return dict(zip(pairs, found))


def scores(study, days: Dict[tuple, pd.DataFrame]) -> pd.DataFrame:
    """R² in percent of every model on every contract and day, for the last quarter of the day, and the usual size of the price moves."""
    f, rows = study.module("features"), []
    quarter = arena.steps(f.BLOCK)
    for (symbol, day), own in days.items():
        fit, order = f.total([own], (0, 1, 2))
        test, whole, row = f.total([own], (3,))[0], f.total([own])[0], {"contract": symbol, "day": day}
        if test.loc["1", "1"] < 0.5 * quarter or fit.loc["1", "1"] < 1.5 * quarter:  # half of the books are missing
            continue
        for name, (target, markets, traded) in MODELS.items():
            columns = f.names(fit.index, order, markets, traded)
            wrong, all_of_it = f.errors(test, columns, target, f.fitted(fit, columns, target))
            row[name] = 100.0 * (1.0 - wrong / all_of_it)
        before = [days[symbol, d] for d in arena.earlier(day)]
        if before:  # the model that trades
            fit, order = f.total(before)
            columns = f.names(fit.index, order, ALL)
            wrong, all_of_it = f.errors(whole, columns, "mid", f.fitted(fit, columns, "mid"))
            row["r2_old"] = 100.0 * (1.0 - wrong / all_of_it)
        rows.append({**row, "deviation": np.sqrt(whole.loc["mid", "mid"] / whole.loc["1", "1"])})
    return pd.DataFrame(rows).assign(leader=lambda t: t["r2"] - t["r2_bybit"])


@lru_cache(maxsize=1)
def forecasts(study) -> pd.DataFrame:
    return scores(study, sums(study, study.module("features").TRAVEL))


# ----------------------------------------------------------------- the forecast as a signal


@lru_cache(maxsize=1)
def shared(study) -> pd.DataFrame:
    """The yardstick on the paper's contract and the eight others."""
    sums(study, study.module("features").TRAVEL)  # the models come first: every forecast needs four of them
    signal, rule = study.module("features").forecaster(study.slug), study.design["yardstick"]
    parts = [yardstick.measure(study, signal, rule["seconds"], contracts, kind, rule["strong"], processes=PROCESSES)
             for contracts, kind in (((INVERSE,), "inverse"), (arena.LINEAR, "linear"))]
    return pd.concat(parts, ignore_index=True)


@lru_cache(maxsize=1)
def trades(study) -> pd.DataFrame:
    """The paper's own rule and the resting orders, one row per contract and day; the threshold is that of the yardstick."""
    seen, kept = shared(study), study.module("features").kept_trades
    threshold = seen.groupby("contract")["level"].transform(lambda x: x.shift().rolling(4).mean())
    items = list(zip(seen["contract"], seen["day"], threshold.astype(float)))
    found = crew.each(lambda i: kept(study.slug, i[0], f"{i[1]:%Y-%m-%d}", CONTRACTS[i[0]], i[2]), items, PROCESSES)
    out = pd.concat([seen[["contract", "day", "tick_bp"]], pd.DataFrame(found).reset_index(drop=True)], axis=1).dropna(subset=["take_0.0"])
    return out.assign(beyond=out["warned_10.0"] - out["calm_10.0"])


def after_fees(frame: pd.DataFrame, client: str) -> pd.Series:
    """``yardstick.after_fees`` with the fee of each contract's own kind."""
    delay, kinds = 0.1, frame["contract"].map(CONTRACTS)
    left = pd.Series(np.nan, index=frame.index)
    for kind in kinds.unique():
        left[kinds == kind] = yardstick.after_fees(frame[kinds == kind], delay, client, kind)
    return left


# ---------------------------------------------------------------------------- effects


def of(frame: pd.DataFrame, contract: str) -> pd.DataFrame:
    return frame[frame["contract"] == contract].set_index("day", drop=False).rename_axis(None).sort_index()


def effects(study) -> List[Effect]:
    r2, orders = forecasts(study), trades(study)
    main, rule, costs = of(r2, INVERSE)["r2"], of(orders, INVERSE), study.design["costs"]
    assert costs["delay"] == 0.1
    return [
        mean_effect("inverse", main, scale=1.0),
        mean_effect("usdt", of(r2, USDT)["r2"], scale=1.0),
        mean_effect("leader", yardstick.by_day(r2, "leader"), scale=1.0),
        mean_effect("rule", rule["take_0.1"] - rule["cross_0.1"], after_fees(rule, costs["client"]), scale=1.0),
        mean_effect("payer", yardstick.by_day(orders, "beyond"), scale=1.0),
        Effect("fade", main.index, lambda mask: yardstick.fade(main.index[mask], main[mask].to_numpy())),
    ]


# ----------------------------------------------------------------------------- tables


def newest(study, frame: pd.DataFrame) -> pd.DataFrame:
    """The later days once they are open, the development days before."""
    return frame if study.sealed else frame[frame["day"] > study.development[1]]


def tables(study) -> dict:
    orders, held = trades(study), shared(study).copy()
    held["left"] = after_fees(held, study.design["costs"]["client"])
    linear, asked = held[held["contract"] != INVERSE], {
        "Late by 0.1 s, bp": "take_0.1", "At once, bp": "take_0.0", "Move after 0.5 s, bp": "gross_0.5",
        "Move after 10 s, bp": "gross_10.0", "After book and fees, bp": "left", "Round trips a day": "trips_0.1"}
    return {
        "paper": beside_the_paper(study),
        "single": single(study),
        "clock": clock(study),
        "worth": worth(study),
        "payers": payers(newest(study, orders)),
        "rule": yardstick.delay_table(newest(study, of(orders, INVERSE).reset_index(drop=True)), "inverse"),
        "horizon": yardstick.horizon_table(newest(study, held), 10.0),
        "delay": yardstick.delay_table(newest(study, linear)),
        "delay_inverse": yardstick.delay_table(newest(study, held[held["contract"] == INVERSE]), "inverse"),
        "calendar": yardstick.calendar_table(held, asked),
        "contracts": yardstick.contract_table(newest(study, held), {**asked, "Price step, bp": "tick_bp"}),
        "years": years(study),
    }


def windows(study) -> Dict[str, slice]:
    out = {"Development": slice(None, study.development[1])}
    return out if study.sealed else {**out, "Later": slice(study.development[1] + pd.Timedelta(1), None)}


def beside_the_paper(study) -> pd.DataFrame:
    """Tables 4 and 5 next to ours. Ours are averages over days."""
    r2, orders = forecasts(study), trades(study)
    inverse, usdt, rule = of(r2, INVERSE), of(r2, USDT), of(orders, INVERSE)
    trades_a_day = (19811.2 + 11508.8) / 7.5 / 2.0
    rows = [
        ("Inverse, next 0.5 s %", 28.9, inverse["r2"]), ("Inverse, next 1 s %", 32.0, inverse["r2_long"]),
        ("USDT, next 0.5 s %", 21.9, usdt["r2"]), ("USDT, next 1 s %", 28.0, usdt["r2_long"]),
        ("Inverse, last trades for prices %", 28.9, inverse["r2_traded"]),
        ("Inverse, model of the four sampled days before %", None, inverse["r2_old"]),
        ("Inverse, 0.5 s that begin 0.1 s later %", None, inverse["r2_late"]),
        ("Inverse, without Binance %", None, inverse["r2_bybit"]),
        ("Rule on the inverse: round trips a day", trades_a_day, rule["trips_0.0"]),
        ("… gain of each at the best price, no delay, bp", 19811.2 / (2.0 * trades_a_day), rule["take_0.0"] - rule["touch_0.0"])]
    table = pd.DataFrame([{"Out of sample": label, "Paper": paper} for label, paper, _ in rows])
    for name, part in windows(study).items():
        table[name] = [values.loc[part].mean() for _, _, values in rows]
    return table


def single(study) -> pd.DataFrame:
    """R² of one feature alone for the next 0.5 s of the inverse contract, in sample, all days together: Tables 2 and 3."""
    published = [("Its own thin side", "own", 16.28), ("Its own classical imbalance", "thick.own", 12.42),
                 ("Thin side of the USDT perpetual", "twin", 6.79), ("Classical imbalance of the USDT perpetual", "thick.twin", 6.73),
                 ("Gap to the USDT perpetual", "gap.twin", 3.93), ("Gap to Binance", "gap.binance", 13.31)]
    days = sums(study, study.module("features").TRAVEL)
    table = pd.DataFrame([{"One feature": label, "Paper": paper} for label, _, paper in published])
    for name, part in windows(study).items():
        shown = pd.DatetimeIndex([d for s, d in days if s == INVERSE]).sort_values()
        shown = pd.Series(shown, index=shown).loc[part]
        total, order = study.module("features").total([days[INVERSE, d] for d in shown])
        found = []
        for _, column, _ in published:
            weights = {column: 1.0} if "." in column else {f"ask_{order}.{column}": -1.0, f"bid_{order}.{column}": 1.0}
            found.append(100.0 * alone(total, weights, "mid"))
        table[name] = found
    return table


def alone(total: pd.DataFrame, weights: Dict[str, float], target: str) -> float:
    """Squared correlation of a weighted sum of features with the target, from sums of products."""
    w = pd.Series(weights)
    n, x, y = total.loc["1", "1"], w @ total.loc[w.index, "1"], total.loc["1", target]
    xx, xy, yy = w @ total.loc[w.index, w.index] @ w, w @ total.loc[w.index, target], total.loc[target, target]
    return float((xy - x * y / n) ** 2 / ((xx - x * x / n) * (yy - y * y / n)))


def clock(study) -> pd.DataFrame:
    """The main R² when Binance's trades are known earlier or later: how much rests on two clocks that may differ."""
    rows = []
    for shift in study.design["clocks"]["milliseconds"]:
        own = newest(study, scores(study, sums(study, float(shift), (INVERSE,))))
        rows.append({"Binance known after, ms": shift, "R² %": own["r2"].mean(), "Added by Binance, points": own["leader"].mean(),
                     "R² from 0.1 s later on %": own["r2_late"].mean()})
    return pd.DataFrame(rows)


def worth(study) -> pd.DataFrame:
    """
    What an R² is worth in money: the usual size of a forecast is the root of R² times the usual move, and the strongest tenth of them
    can average at most root ten times as much (theorem ``gain_is_bounded``). A round trip costs the book and two fees.
    """
    r2, orders, rows = newest(study, forecasts(study)), newest(study, trades(study)), []
    for name in CONTRACTS:
        own, sent = of(r2, name), of(orders, name)
        explained, usual = max(own["r2"].mean() / 100.0, 0.0), np.sqrt((own["deviation"] ** 2).mean())
        rows.append({"Contract": name, "Price step, bp": sent["tick_bp"].mean(), "Usual move in 0.5 s, bp": usual, "R² %": own["r2"].mean(),
                     "Added by Binance, points": own["leader"].mean(), "Usual forecast, bp": usual * np.sqrt(explained),
                     "Strongest tenth at most, bp": usual * np.sqrt(explained / STRONG),
                     "… if the forecast were perfect, bp": usual / np.sqrt(STRONG), "Rule caught, bp": sent["take_0.1"].mean(),
                     "Cost of a round trip, bp": (sent["take_0.1"] - after_fees(sent, "regular")).mean()})
    return pd.DataFrame(rows).sort_values("Price step, bp")


def payers(orders: pd.DataFrame) -> pd.DataFrame:
    """What resting orders lost after a fill, half of the spread included and fees not, next to the bots of the authors."""
    seconds = {"0.5 s, bp": 0.5, "5 s, bp": 5.0, "10 s, bp": 10.0, "60 s, bp": 60.0}
    paper = {"Paper: bots that never cancel": (0.49, 1.65, 2.28, 2.94), "Paper: bots that cancel on the forecast": (0.51, 0.97, 1.24, 1.99)}
    rows = [{"Resting orders": name, **dict(zip(seconds, lost))} for name, lost in paper.items()]
    total = orders["warned_value_10.0"] + orders["calm_value_10.0"]
    for name, group in (("Inverse contract", orders[orders["contract"] == INVERSE]), ("Nine contracts", orders)):
        for label, kind in (("hit on the side of a strong forecast", "warned"), ("all others", "calm")):
            share = yardstick.by_day(group.assign(share=group[f"{kind}_value_10.0"] / total[group.index]), "share").mean()
            rows.append({"Resting orders": f"{name}: {label}", "Share of dollars %": 100.0 * share,
                         **{title: yardstick.tested(group, f"{kind}_{h}")[0] for title, h in seconds.items()}})
    return pd.DataFrame(rows)[["Resting orders", "Share of dollars %", *seconds]]


def years(study) -> pd.DataFrame:
    """Half-year by half-year: the same three markets, the same model."""
    r2, orders = forecasts(study), trades(study)
    left = orders.assign(gain=orders["take_0.1"] - orders["cross_0.1"], left=after_fees(orders, "regular"))
    main = yardstick.calendar_table(of(r2, INVERSE), {"Inverse R² %": "r2", "… 1 s %": "r2_long", "… without Binance %": "r2_bybit",
                                                      "Usual move in 0.5 s, bp": "deviation"})
    others = [yardstick.calendar_table(of(r2, USDT), {"USDT R² %": "r2"}), yardstick.calendar_table(r2, {"Binance adds, points": "leader"}),
              yardstick.calendar_table(of(left, INVERSE), {"Rule before fees, bp": "gain", "Rule after fees, bp": "left"}),
              yardstick.calendar_table(left, {"Resting orders lose beyond others, bp": "beyond"})]
    for table in others:
        main = main.merge(table.drop(columns="Days"), on="Half-year", how="left")
    return main
