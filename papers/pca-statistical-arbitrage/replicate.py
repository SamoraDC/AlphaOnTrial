"""
Avellaneda and Lee (2010): betting that the part of a price which common factors do not explain returns to its middle.

The article trades US stocks from 1997 to 2007 once a day. Here the most traded USDT futures of Binance, delisted ones included, once a day
as in the article and every four hours. The signal is in residuals.py. Orders are filled five minutes after the close that gives the signal.
"""

from functools import lru_cache
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import board, fees, ledger, stats
from paperlab.stats import Test
from paperlab.study import Effect, Study

residuals = Study(Path(__file__).parent).module("residuals")
YEAR = {"1D": 365.0, "4h": 2190.0}  # steps: this market never closes
Mask = np.ndarray


class Run(NamedTuple):
    """One version of the strategy; the columns of board.trade and more, as shares of the capital per step, dated by the end of the step."""

    result: pd.DataFrame
    side: pd.DataFrame
    score: pd.DataFrame
    line: pd.DataFrame


def costs(study, b: board.Board) -> pd.DataFrame:
    """Basis points of what is traded: the fee of the day for a client without discount, a price step and one more."""
    rule = study.design["costs"]
    fee = pd.Series([fees.fee("binance", "futures/um", rule["client"], day).taker for day in b.close.index.normalize()], b.close.index)
    return board.cost(b, 0.0, rule["extra_bp"]).add(fee, axis=0)


def by_volume(returns: pd.DataFrame, value: pd.DataFrame) -> pd.DataFrame:
    """Returns in trading time (equation 20): a move on little volume counts more, one on much volume less."""
    usual = value.rolling(residuals.WINDOW, min_periods=residuals.WINDOW).mean()
    return returns * usual / value.where(value > 0)


def members(b: board.Board, rule: dict, skip: int) -> pd.DataFrame:
    """The ``top`` contracts by traded value after the first ``skip``, without coins that are worth a dollar."""
    free = b._replace(value=b.value[[name for name in b.value if name.removesuffix("USDT") not in rule["pegged"]]])
    first, last = (board.universe(free, top, rule["days"], rule["age"]) for top in (skip, skip + rule["top"]))
    return last & ~first


def version(study, every: str, limits: Tuple, delay: int = 5, volume: bool = False, skip: int = 0, **how) -> Run:
    b = board.board(study, every) if every == "1D" else board.board(study, every, ("close", "value"), (5,))
    rule = study.design["universe"]
    member = members(b, rule, skip)
    member = member.loc[:, member.any()]
    close, value = b.close.reindex_like(member), b.value.reindex_like(member)
    returns = close / close.shift(1) - 1.0
    held, seen = residuals.positions(by_volume(returns, value) if volume else returns, member, 1.0 / rule["top"], **how)
    out = board.trade(held, b, costs(study, b), delay)
    out["earned"] = out["long"] + out["short"] + out["funding"]
    out["cheap"] = out["earned"] - out["turnover"] * study.design["costs"]["paper_bp"] / 1e4
    out["invested"], out["open"] = held.abs().sum(axis=1), (seen["side"] != 0).sum(axis=1)
    out = out.where((held != 0).any(axis=1).cummax().reindex(out.index))
    return Run(out.set_axis(held.index[1:]), seen["side"], seen["score"], seen["line"])  # dated by the close at which the result is known


VERSIONS = {
    "as designed": {"every": "1D"}, "one factor": {"every": "1D", "explained": None}, "five factors": {"every": "1D", "explained": None, "fixed": 5},
    "75% of the variance": {"every": "1D", "explained": 0.75}, "no constant in the residual": {"every": "1D", "drift": False}, "trading time": {"every": "1D", "volume": True},
    "an hour late": {"every": "1D", "delay": 60}, "contracts 51 to 100": {"every": "1D", "skip": 50}, "every four hours": {"every": "4h"},
}


@lru_cache(maxsize=len(VERSIONS))
def run(study, name: str, limits: Tuple) -> Run:
    return version(study, limits=limits, **VERSIONS[name])


def everything(study) -> Dict[str, Run]:
    return {name: run(study, name, study.limits) for name in VERSIONS}


# --------------------------------------------------------------------- the effects


def ratio(frame: pd.DataFrame, column: str, every: str, mask: Mask) -> Optional[Test]:
    """Yearly Sharpe ratio over the steps since the first position."""
    x = frame[column].to_numpy()[mask]
    x = x[~np.isnan(x)]
    return stats.sharpe_test(x, YEAR[every]) if len(x) >= 60 else None


def gain_by_volume(r: Run, value: pd.DataFrame, later: pd.DataFrame) -> pd.Series:
    """
    The test of who pays, day by day: how much more a new position earns in its first week when the price had run away on little
    volume than on much. Percent; the two halves are formed by the volume of the last five days over that of the last sixty.
    """
    opened = (r.side != 0) & (r.side != r.side.shift(1, fill_value=0.0))
    busy = (value.rolling(5).mean() / value.rolling(60).mean()).reindex_like(r.side).where(opened)
    middle = busy.stack().expanding(100).median().groupby(level=0).last().shift(1).reindex(r.side.index).ffill()
    gain = (later.shift(-7) / later - 1.0).reindex_like(r.side)
    gain = 100.0 * r.side * gain.sub(gain.where(r.score.notna()).mean(axis=1), axis=0)
    quiet, loud = (gain.where(opened & busy.lt(middle, axis=0)), gain.where(opened & busy.ge(middle, axis=0)))
    return (quiet.mean(axis=1) - loud.mean(axis=1)).shift(7).dropna()  # dated by the end of the week


def effects(study) -> List[Effect]:
    runs = everything(study)
    b = board.board(study, "1D")

    def sharpe(id: str, name: str) -> Effect:
        frame, every = runs[name].result, VERSIONS[name]["every"]
        return Effect(id, frame.index, lambda mask: ratio(frame, "cheap", every, mask), net=lambda mask: ratio(frame, "net", every, mask))

    quiet = gain_by_volume(runs["as designed"], b.value, b.later[5].ffill())
    return [
        sharpe("residuals", "as designed"), sharpe("five_factors", "five factors"), sharpe("trading_time", "trading time"), sharpe("four_hours", "every four hours"),
        Effect("quiet", quiet.index, lambda mask: stats.mean_test(quiet.to_numpy()[mask])),
    ]


# ---------------------------------------------------------------------- the tables


def tables(study) -> Dict[str, pd.DataFrame]:
    runs = everything(study)

    def used(frame: pd.DataFrame) -> pd.DataFrame:
        masks = study.windows(frame.index)
        return frame[masks.get("after_sample", masks.get("development"))].dropna(subset=["earned"])

    def ratio_of(x: pd.Series, year: float) -> float:
        return stats.sharpe(x, year) if len(x) >= 60 else np.nan

    def line(own: pd.DataFrame, every: str) -> dict:
        year = YEAR[every]
        return {"Traded a day": own["turnover"].mean() * year / 365.0, "Invested": own["invested"].mean(),
                "Before costs %": 100.0 * year * own["earned"].mean(), "After the paper's costs %": 100.0 * year * own["cheap"].mean(),
                "After ours %": 100.0 * year * own["net"].mean(), "Sharpe ratio before": ratio_of(own["earned"], year),
                "after the paper's costs": ratio_of(own["cheap"], year), "after ours": ratio_of(own["net"], year)}

    versions = []
    for name, how in VERSIONS.items():
        own = used(runs[name].result)
        versions.append({"Version": name, "Steps": len(own), "Factors": runs[name].line["factors"].reindex(own.index).mean(), **line(own, how["every"])})
    main, fast = used(runs["as designed"].result), used(runs["every four hours"].result)
    years = [{"Year": year, "Open positions": own["open"].mean(), **{k: v for k, v in line(own, "1D").items() if "Sharpe" in k or "after" in k},
              "Long %": 36500.0 * own["long"].mean(), "Short %": 36500.0 * own["short"].mean(), "Funding %": 36500.0 * own["funding"].mean(),
              "Every four hours, after ours": stats.sharpe(fast.loc[fast.index.year == year, "net"], YEAR["4h"])} for year, own in main.groupby(main.index.year)]
    b, r = board.board(study, "1D"), runs["as designed"]
    price = b.later[5].ffill().reindex_like(r.side)
    masks = study.windows(r.side.index)
    use = masks.get("after_sample", masks.get("development"))
    common = r.score.notna()
    reach = []
    for ahead in (1, 2, 3, 5, 10, 20, 30):
        later = price.shift(-ahead) / price - 1.0
        beyond = 100.0 * later.sub(later.where(common).mean(axis=1), axis=0)
        groups = {"below -1.25": r.score < -1.25, "-1.25 to 0": (r.score >= -1.25) & (r.score < 0), "0 to 1.25": (r.score >= 0) & (r.score <= 1.25), "above 1.25": r.score > 1.25}
        reach.append({"Days": ahead, **{f"Score {name}, %": beyond.where(which)[use].mean(axis=1).mean() for name, which in groups.items()}})
    ledger.shorten()
    return {"versions": pd.DataFrame(versions), "years": pd.DataFrame(years), "reach": pd.DataFrame(reach)}
