"""
Bouchaud, Gefen, Potters and Wyart (2004): orders repeat for thousands of trades, prices do not.

flow.py reduces each contract and day to correlations in trade time and to forecasts of the afternoon with the weights of the morning. Here
the correlations of the days of a window are averaged contract by contract, as the paper averages a year, and the exponents are read from the averages. The
error comes from leaving out one day at a time. Forecasts and the traded rule give one value per contract and day, averaged as everywhere.
"""

from functools import lru_cache
from typing import Dict, List, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import arena, crew, sources, stats, yardstick
from paperlab.study import Effect, mean_effect


class Moments(NamedTuple):
    """Correlations of all contracts and days; NaN where a day had too few orders. The days without any are left out."""

    contracts: tuple
    days: pd.DatetimeIndex
    C: np.ndarray  # contract, day, lag
    S: np.ndarray
    S_book: np.ndarray
    D: np.ndarray
    orders: np.ndarray  # contract, day

    @property
    def enough(self) -> np.ndarray:
        return np.isfinite(self.C[:, :, 0])


@lru_cache(maxsize=None)
def moments(study) -> Moments:
    work = study.module("flow")
    days = yardstick.calendar(study)
    pairs = [(symbol, f"{day:%Y-%m-%d}") for symbol in arena.LINEAR for day in days]
    kept = crew.each(lambda pair: sources.cached("-".join((study.slug, "moments", *pair)), work.reader("moments", *pair)), pairs)
    shape = (len(arena.LINEAR), len(days), -1)
    orders = np.array([frame["orders"].iloc[0] for frame in kept], dtype=float).reshape(shape[:2])
    columns = [np.array([frame[name].to_numpy(float) for frame in kept]).reshape(shape) for name in ("C", "S", "S_book", "D")]
    for column in columns:
        column[orders < study.design["method"]["least_orders"]] = np.nan
    some = np.isfinite(columns[0][:, :, 0]).any(axis=0)
    return Moments(arena.LINEAR, pd.DatetimeIndex(days)[some], *(column[:, some] for column in columns), orders[:, some])


@lru_cache(maxsize=None)
def forecasts(study) -> pd.DataFrame:
    work = study.module("flow")
    pairs = [(symbol, f"{day:%Y-%m-%d}") for symbol in arena.LINEAR for day in yardstick.calendar(study)]
    one = lambda pair: sources.cached("-".join((study.slug, "judged", *pair)), work.reader("judged", *pair)).iloc[0]  # noqa: E731
    frame = pd.DataFrame(crew.each(one, pairs)).reset_index(drop=True)
    frame.insert(0, "day", [pd.Timestamp(date) for _, date in pairs])
    frame.insert(0, "contract", [symbol for symbol, _ in pairs])
    soon, far = study.design["method"]["surprise_after"], study.design["method"]["ahead"]
    return frame.assign(gap=frame[f"surprise_{soon}"] - frame[f"expected_{soon}"], better=frame[f"price_{far}"] - frame[f"stays_{far}"])


@lru_cache(maxsize=None)
def yard(study, kind: str) -> pd.DataFrame:
    method = study.design["method"]
    frame = yardstick.measure(study, study.module("flow").signal(kind, method["ahead"]), method["hold"], name=kind)
    return frame.assign(left=yardstick.after_fees(frame))


# -------------------------------------------------------------------- numbers of a window of days


@lru_cache(maxsize=None)
def numbers(study, contract: int, days: Tuple[int, ...]) -> Dict[str, float]:
    """What is read from the average correlations of one contract over some days."""
    m = moments(study)
    return read(study, *(x[contract, list(days)].mean(axis=0) for x in (m.C, m.S, m.S_book)))


def read(study, C: np.ndarray, S: np.ndarray, S_book: np.ndarray) -> Dict[str, float]:
    work, method = study.module("flow"), study.design["method"]
    k, fit = method["trades_later"], (method["fit_from"], method["trades_later"])
    found, plain = work.exponents(C, S, *fit, method["shift"]), work.exponents(C, S, *fit, 0.0)
    stays = work.permanent(C)[k - 1]
    return {"hidden": work.hidden(C, S, k), "hidden_book": work.hidden(C, S_book, k), "hidden_most": 100.0 * (1.0 - 1.0 / stays),
            "growth": work.response(S)[k - 1] / S[0], "permanent": stays, "gap_plain": plain["gap"], **found}


def counting(study, rows: np.ndarray, only: Optional[str] = None) -> List[Tuple[int, List[int]]]:
    """The contracts that count in a window, each with its days: those with enough orders on at least half of all days."""
    m = moments(study)
    own = [(c, [int(d) for d in np.flatnonzero(m.enough[c] & rows)]) for c, name in enumerate(m.contracts) if only in (None, name)]
    return [(c, days) for c, days in own if 2 * len(days) >= max(rows.sum(), 1)]


def average(study, rows: np.ndarray, number: str, only: Optional[str] = None) -> float:
    """The number of each contract from its average day, then the average contract. One from which it cannot be read is left out."""
    values = np.array([numbers(study, c, tuple(days))[number] for c, days in counting(study, rows, only)])
    return float(values[np.isfinite(values)].mean()) if np.isfinite(values).any() else np.nan


def influence(study, rows: np.ndarray, number: str, only: Optional[str] = None) -> np.ndarray:
    """For each day of the window, what the average loses when the day is left out of all contracts."""
    whole = [(c, days, numbers(study, c, tuple(days))[number]) for c, days in counting(study, rows, only)]
    whole, n = [(c, days, value) for c, days, value in whole if np.isfinite(value)], int(rows.sum())
    lost = np.zeros((max(len(whole), 1), n))
    for i, (c, days, value) in enumerate(whole):
        for j, day in enumerate(np.flatnonzero(rows)):
            if day in days and len(days) > 1:
                lost[i, j] = value - numbers(study, c, tuple(d for d in days if d != day))[number]
    return (n - 1) / n * np.nan_to_num(lost).mean(axis=0)


def pooled_effect(study, name: str, number: str) -> Effect:
    def estimate(rows: np.ndarray) -> Optional[stats.Test]:
        if len(counting(study, rows)) == 0:
            return None
        return stats.influence_test(average(study, rows, number), influence(study, rows, number), np.ones(rows.sum(), bool), int(rows.sum()))

    return Effect(name, moments(study).days, estimate)


def effects(study):
    seen, traded = forecasts(study), yard(study, "flow")
    gain = yardstick.by_day(traded, "take_0.1")
    return [
        pooled_effect(study, "hidden", "hidden"),
        pooled_effect(study, "balance", "gap"),
        mean_effect("fading_forecasts", yardstick.by_day(seen, "better"), scale=1.0),
        mean_effect("surprise", yardstick.by_day(seen, "gap"), scale=1.0),
        mean_effect("follow", gain, net=yardstick.by_day(traded, "left"), scale=1.0),
        Effect("follow_fades", gain.index, lambda mask: yardstick.fade(gain.index[mask], gain.to_numpy()[mask])),
    ]


# ---------------------------------------------------------------------------------------- the tables

ROWS = {"growth": ("Response after 1,000 trades, times that after one", 2.0), "permanent": ("… if impact stayed", 50.0),
        "hidden": ("Hidden by fading, %", 96.0), "hidden_most": ("… in exact balance", 98.0), "hidden_book": ("… with the mid-price of the last book", np.nan),
        "gamma": ("γ, persistence of the signs", 0.24), "beta": ("β, fading of the impact", 0.42), "critical": ("βc, fading in exact balance", 0.38),
        "gap": ("βc less β", -0.04), "gap_plain": ("… without the shift of 20 trades", np.nan)}


def match(study) -> pd.DataFrame:
    """
    The numbers of the paper next to ours, and what our estimators read from the curve that the paper fits to France Telecom. The
    development days keep their columns when the later days come in.
    """
    m, paper = moments(study), study.design["paper_curve"]
    theirs = read(study, *study.module("flow").power_laws(**paper), np.full(study.module("flow").LAGS + 1, np.nan))
    early = np.asarray(m.days <= study.development[1])
    windows = {"Development": (early, None), "Development Bitcoin": (early, "BTCUSDT")}
    windows |= {} if early.all() else {"Later": (~early, None), "Later Bitcoin": (~early, "BTCUSDT")}
    table = [{"Number": label, "France Telecom": printed, "Its curve by our fit": theirs[number]} for number, (label, printed) in ROWS.items()]
    for title, (rows, contract) in windows.items():
        for line, number in zip(table, ROWS):
            error = float(np.sqrt(np.sum(influence(study, rows, number, contract) ** 2)))  # days half a month apart are taken as unrelated
            line |= {title: average(study, rows, number, contract), f"{title} error": error}
    return pd.DataFrame(table)


def curve(study, rows: np.ndarray, contract: Optional[str] = None) -> pd.DataFrame:
    """Figures 1, 3, 8 and 10 of the paper as numbers, average over the contracts that count; its fits for France Telecom beside them."""
    work, m, used = study.module("flow"), moments(study), counting(study, rows, contract)
    if not used:
        return pd.DataFrame()
    C, S, D = (np.array([x[c, days].mean(axis=0) for c, days in used]) for x in (m.C, m.S, m.D))
    G, typical, lines = np.array([work.propagator(c, s) for c, s in zip(C, S)]), np.sqrt(D), []
    k = np.arange(1, 1001)
    paper = 1.0 + np.append(0.0, np.cumsum(0.20 * k ** -0.24)[:-1])
    for lag in work.SHOWN:
        lines.append({"Trades": lag, "Correlation of signs": (C[:, lag] / C[:, 0]).mean(), "Correlation in France Telecom": 0.20 * lag ** -0.24,
                     "Response": np.mean([work.response(s)[lag - 1] / s[0] for s in S]),
                     "… if impact stayed": np.mean([work.permanent(c)[lag - 1] for c in C]), "… in France Telecom": paper[lag - 1],
                     "Impact left": (G[:, lag - 1] / G[:, 0]).mean(), "Impact left in France Telecom": (21.0 / (20.0 + lag)) ** 0.42,
                     "Typical move per root of trades": (typical[:, lag] / typical[:, 1]).mean()})
    return pd.DataFrame(lines)


def foreseen(frame: pd.DataFrame, study) -> pd.DataFrame:
    """Out of sample: what past signs tell about the next orders and about the price."""
    return pd.DataFrame([{"Trades ahead": h, "Orders foreseen, R² %": yardstick.by_day(frame, f"flow_{h}").mean(),
                          "Price foreseen, R² %": yardstick.by_day(frame, f"price_{h}").mean(),
                          "… if every impact stayed": yardstick.by_day(frame, f"stays_{h}").mean(),
                          "Move after an expected order, bp": yardstick.by_day(frame, f"expected_{h}").mean(),
                          "after a surprise, bp": yardstick.by_day(frame, f"surprise_{h}").mean()} for h in study.module("flow").AHEAD])


def payers(study, frame: pd.DataFrame) -> pd.DataFrame:
    """What the waiting side earns at the fill and how far the price then moves against it, by the side that was expected."""
    late, rows = study.design["method"]["settled_after"], []
    for who, own in (("All contracts", frame), ("Bitcoin", frame[frame["contract"] == "BTCUSDT"])):
        half, expected, surprise = (yardstick.by_day(own, name).mean() for name in ("half", f"expected_{late}", f"surprise_{late}"))
        rows.append({"Market": who, "Half-spread, bp": half, f"Move {late} trades after an expected order": expected, "after a surprise": surprise,
                     "Left for the waiting side, expected": half - expected, "surprise": half - surprise,
                     "Orders on the likelier side %": yardstick.by_day(own, "hit").mean()})
    return pd.DataFrame(rows)


def steps(study, frame: pd.DataFrame) -> pd.DataFrame:
    """
    The same numbers where the price step of the day is below one basis point of the price and where it is above. The paper finds prices that
    turn back where the step is large (Figure 2). A contract counts in a group with five days or more.
    """
    m, coarse = moments(study), study.design["method"]["coarse_bp"]
    rows = []
    for name, own in ((f"below {coarse:g} bp", frame[frame["tick_bp"] < coarse]), (f"{coarse:g} bp or more", frame[frame["tick_bp"] >= coarse])):
        found = []
        for contract, part in own.groupby("contract"):
            c = m.contracts.index(contract)
            days = tuple(int(d) for d in np.flatnonzero(m.days.isin(part["day"]) & m.enough[c]))
            if len(days) >= 5:
                found.append(numbers(study, c, days))
        rows.append({"Price step": name, "Contracts": len(found), "Contracts and days": len(own),
                     **{title: np.mean([f[number] for f in found]) if found else np.nan for title, number in
                        (("Hidden, %", "hidden"), ("βc less β", "gap"), ("2β + γ", "sum"))},
                     **{title: own[column].mean() for title, column in (("Half-spread, bp", "half"), ("Surprise less expected, bp", "gap"),
                        ("Move after a signal, bp", f"gross_{study.design['method']['hold']}"), ("After regular fees, bp", "left"))}})
    return pd.DataFrame(rows)


def rules(flow: pd.DataFrame, price: pd.DataFrame) -> pd.DataFrame:
    """Two ways to use the persistence: go with the expected orders, or with the price that the model expects of them."""
    rows = []
    for name, frame in (("Side of the next orders", flow), ("Price expected by the model", price)):
        for who, own in (("all contracts", frame), ("Bitcoin", frame[frame["contract"] == "BTCUSDT"])):
            gross, left = yardstick.tested(own, "take_0.1"), yardstick.tested(own, "left")
            rows.append({"Signal": f"{name}, {who}", "At mid-prices, bp": gross[0], "t": gross[1], "Half-spreads": yardstick.tested(own, "touch_0.1")[0],
                         "Through the book": yardstick.tested(own, "cross_0.1")[0], "After regular fees": left[0],
                         "Round trips a day": yardstick.by_day(own, "trips_0.1").mean()})
    return pd.DataFrame(rows)


def tables(study) -> Dict[str, pd.DataFrame]:
    hold, m = study.design["method"]["hold"], moments(study)
    late = np.asarray(m.days > pd.Timestamp(0 if study.sealed else study.development[1]))
    newest = lambda frame: frame if study.sealed else frame[frame["day"] > study.development[1]]  # noqa: E731
    both = yard(study, "flow").merge(forecasts(study), on=["contract", "day"])
    own, price = newest(both), newest(yard(study, "price"))
    columns = {"Orders foreseen, R² %": "flow_100", "Price foreseen, R² %": "price_100", "… if impact stayed": "stays_100", "Surprise less expected, bp": "gap",
               "Move after a signal, bp": f"gross_{hold}", "After regular fees, bp": "left"}
    calendar = yardstick.calendar_table(both, columns)
    half = pd.Series([f"{day.year}, {'first' if day.month < 7 else 'second'} half" for day in m.days])
    for place, (title, number) in enumerate((("Hidden, %", "hidden"), ("βc less β", "gap"), ("2β + γ", "sum")), start=2):
        calendar.insert(place, title, [average(study, (half == name).to_numpy(), number) for name in calendar["Half-year"]])
    contracts = yardstick.contract_table(own, {"Move after a signal, bp": f"gross_{hold}", "Book, bp": "cross_0.1", "After regular fees, bp": "left",
                                               "Price step, bp": "tick_bp", **{k: v for k, v in columns.items() if v in ("flow_100", "price_100", "stays_100", "gap")}})
    for title, number in (("2β + γ", "sum"), ("βc less β", "gap"), ("Hidden, %", "hidden")):
        contracts.insert(1, title, [average(study, late, number, name) for name in contracts["Contract"]])
    contracts.insert(1, "Orders a day", [m.orders[m.contracts.index(name), late].mean() for name in contracts["Contract"]])
    return {
        "match": match(study), "curve": curve(study, late), "curve_bitcoin": curve(study, late, "BTCUSDT"),
        "foreseen": foreseen(own, study), "foreseen_development": foreseen(both[both["day"] <= study.development[1]], study),
        "payers": payers(study, own), "steps": steps(study, own), "rules": rules(own, price), "horizon": yardstick.horizon_table(own, hold), "delay": yardstick.delay_table(own),
        "delay_price": yardstick.delay_table(price), "calendar": calendar, "contracts": contracts,
    }
