"""
Zawadowski, Andor and Kertész (2006): does a price that fell by more than 4 percent within an hour come back in the next one?

The article has US stocks of 2000 to 2002; here all USDT futures of Binance, delisted ones included. The search for events is in
events.py. Events of all contracts together are at least 60 minutes apart, as in the article, and a day is one observation.
"""

from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import candles, crew, fees, funding, ledger, stats
from paperlab.stats import Test
from paperlab.study import Effect, Study

events = Study(Path(__file__).parent).module("events")
APART = pd.Timedelta(minutes=60)
FALL, RISE = -1, 1
Mask = np.ndarray


def everything(study) -> pd.DataFrame:
    """All events of liquid contracts that the study may see now, oldest first."""
    return _everything(study, study.limits)


@lru_cache(maxsize=2)
def _everything(study, limits: Tuple) -> pd.DataFrame:
    rule = study.design["liquid"]
    symbols = candles.contracts()["symbol"]
    if limits[1] is not None:
        symbols = symbols[(candles.contracts()["first"] <= f"{limits[1]:%Y-%m}").to_numpy()]
    found = [part for part in crew.each(events.of, list(symbols)) if len(part)]
    out = pd.concat(found)
    out = study.visible(out[(out["traded"] >= rule["traded_share"]) & (out["dollars"] >= rule["dollars_a_day"])])
    known = out.index + pd.Timedelta(minutes=max(events.AHEAD) + 5)  # when everything that came after an event is known
    last, end = study.development[1], pd.Timestamp(study.design["last_moment"])
    out = out[((out.index > last) | (known <= last)) & (known <= end)]  # the same events of 2020 before and after the opening
    bitcoin = candles.read("BTCUSDT")["close"]
    bitcoin.index = bitcoin.index + events.CANDLE
    then = bitcoin.reindex(out.index + APART, method="ffill").to_numpy() / bitcoin.reindex(out.index, method="ffill").to_numpy()
    cost = study.design["costs"]
    fee = np.array([fees.fee("binance", "futures/um", cost["client"], day).taker for day in out.index.normalize()])
    out["less_bitcoin"] = out["after_60"] - (then - 1.0) * 100.0
    out["paid"] = 2.0 * (fee + cost["wider"] * (out["step"] + cost["extra_bp"]) / 2.0) / 100.0  # percent, for both trades
    out["funding"] = 0.0
    for symbol, own in out.groupby("contract"):
        out.loc[out["contract"] == symbol, "funding"] = paid_in_the_hour(funding.read(symbol), own.index)
    return out.sort_values("dollars", ascending=False).sort_index(kind="stable")


def paid_in_the_hour(rate: pd.Series, moments: pd.DatetimeIndex) -> np.ndarray:
    """Funding in percent that a long position pays from after each moment until an hour later; negative if it receives."""
    total = np.r_[0.0, np.cumsum(rate.to_numpy())]
    first, last = (np.searchsorted(rate.index, at, side="right") for at in (moments, moments + APART))
    return (total[last] - total[first]) * 100.0


def chosen(frame: pd.DataFrame, side: int, percent: float = 4.0, times: float = 8.0) -> pd.DataFrame:
    """Events of one kind, each at least an hour after the one before; of several at the same moment the most traded contract."""
    own = every(frame, side, percent, times)
    keep: List[int] = []
    for k, moment in enumerate(own.index):
        if not keep or moment - own.index[keep[-1]] >= APART:
            keep.append(k)
    return own.iloc[keep]


def every(frame: pd.DataFrame, side: int, percent: float = 4.0, times: float = 8.0) -> pd.DataFrame:
    """The same events without the rule of an hour between them: all contracts that crash in one wave."""
    return frame[(frame["side"] == side) & (frame["percent"] == percent) & (frame["times"] == times)]


def after_costs(own: pd.DataFrame) -> pd.DataFrame:
    """With what is left for a buyer at minute 0 and for one who comes in the five minutes after it."""
    paid = own["paid"] + own["funding"]
    return own.assign(kept=own["after_60"] - paid, late_kept=own["late"] - paid)


def by_day(own: pd.DataFrame, column: str) -> pd.Series:
    """One value for each day with an event."""
    return own[column].groupby(own.index.normalize()).mean()


def effects(study) -> List[Effect]:
    frame = everything(study)
    falls, rises = after_costs(chosen(frame, FALL)), chosen(frame, RISE)

    def mean(id: str, own: pd.DataFrame, column: str, sign: float = 1.0, net: Optional[str] = None) -> Effect:
        values, left = sign * by_day(own, column), None if net is None else by_day(own, net)
        return Effect(id, values.index, lambda mask: stats.mean_test(values.to_numpy()[mask]),
                      None if left is None else lambda mask: stats.mean_test(left.to_numpy()[mask]))

    return [
        mean("rebound", falls, "after_60", net="kept"),
        mean("after_rises", rises, "after_60", -1.0),
        mean("late_buyer", falls, "late", net="late_kept"),
        Effect("bigger_falls", falls.index, lambda mask: stats.regression(falls["after_60"][mask], falls[["size"]][mask])[1]),
        mean("without_bitcoin", falls[falls["contract"] != "BTCUSDT"], "less_bitcoin"),
        mean("every_crash", after_costs(every(frame, FALL)), "late", net="late_kept"),
    ]


# ---------------------------------------------------------------------- the tables


def tables(study) -> Dict[str, pd.DataFrame]:
    frame = everything(study)
    last = study.development[1]
    frame = frame if study.sealed else frame[frame.index > last]
    falls, rises = chosen(frame, FALL), chosen(frame, RISE)

    def tested(own: pd.DataFrame, column: str) -> Tuple[float, float]:
        values = by_day(own, column).to_numpy()
        test = stats.mean_test(values) if len(values) >= 12 else None
        return (test.estimate, test.t) if test else (values.mean() if len(values) else np.nan, np.nan)

    reach = [{"Minutes": m, "After falls %": tested(falls, f"after_{m}")[0], "t": tested(falls, f"after_{m}")[1],
              "After rises %": tested(rises, f"after_{m}")[0], "t of rises": tested(rises, f"after_{m}")[1]} for m in events.AHEAD]
    printed = study.design["published"]
    filters = []
    for i, percent in enumerate(events.PERCENT):
        for j, times in enumerate(events.TIMES):
            own = chosen(frame, FALL, percent, times)
            filters.append({"Fall above %": percent, "Times the usual move": times, "Events, Nasdaq": printed["number"][i][j],
                            "Next hour, Nasdaq %": printed["rebound"][i][j], "Events": len(own), "Next hour %": tested(own, "after_60")[0], "t": tested(own, "after_60")[1]})
    kept = after_costs(falls)
    whole = after_costs(every(frame, FALL))

    def rows(name: str, groups) -> pd.DataFrame:
        return pd.DataFrame([{name: label, "Events": len(own), "Days": own.index.normalize().nunique(), "Fall %": own["size"].mean(), "Next hour %": tested(own, "after_60")[0],
                              "Late buyer %": tested(own, "late")[0], "After costs %": tested(own, "late_kept")[0], "t after costs": tested(own, "late_kept")[1]}
                             for label, own in groups])

    size = pd.cut(kept["dollars"] / 1e6, [0.0, 50.0, 250.0, np.inf], labels=["10 to 50 million", "50 to 250 million", "above 250 million"]).astype(str)
    takers = pd.DataFrame([{"Events": label, "Usual %": tested(own, "bought_usual")[0], "Hour before %": tested(own, "bought_before")[0],
                            "Hour after %": tested(own, "bought_after")[0]} for label, own in (("Falls", falls), ("Rises", rises))])
    ledger.shorten()
    return {"reach": pd.DataFrame(reach), "filters": pd.DataFrame(filters), "years": rows("Year", kept.groupby(kept.index.year)),
            "liquidity": rows("Traded a day, dollars", kept.groupby(size)), "takers": takers,
            "together": rows("Events that count", [("an hour apart, as in the paper", kept), ("all", whole)])}
