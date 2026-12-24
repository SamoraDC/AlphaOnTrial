"""
The fourteen paper replications, written from the conventions of the protocol.

Every window reports the paper's own version (``test``) and the version after
trading costs (``tradable``). Means, alphas and slopes are in percent; the moving
average paper's estimate is a difference of annualised Sharpe ratios.
"""

from pathlib import Path
from typing import Any, Callable, Dict, List, NamedTuple, Optional

import numpy as np
import pandas as pd

from src.research import inference

MINIMUM_BEFORE_MONTHS = 60
Result = Dict[str, Any]


class Paper(NamedTuple):
    id: str
    months: pd.PeriodIndex  # one per observation
    sample: List[str]
    evaluate: Callable[[np.ndarray], Result]  # mask over the observations
    series: Dict[str, np.ndarray] = {}  # intermediate series the binary also writes


def read_panel(panels: Path, name: str) -> pd.DataFrame:
    frame = pd.read_csv(Path(panels) / f"{name}.csv", index_col="date", parse_dates=True,
                        float_precision="round_trip")
    return frame.sort_index()


def _months(frame: pd.DataFrame, end: str) -> pd.DataFrame:
    out = frame.copy()
    out.index = frame.index.to_period("M")
    return out[out.index <= pd.Period(end, "M")]


def split_windows(months: pd.PeriodIndex, sample: List[str]) -> Dict[str, np.ndarray]:
    """Masks of the windows that exist."""
    first, last = (pd.Period(s, "M") for s in sample)
    masks = {
        "in_sample": np.asarray((months >= first) & (months <= last)),
        "before_sample": np.asarray(months < first),
        "after_sample": np.asarray(months > last),
    }
    if months[masks["before_sample"]].nunique() < MINIMUM_BEFORE_MONTHS:
        del masks["before_sample"]
    return {name: mask for name, mask in masks.items() if mask.any()}


def _mean_test(values: np.ndarray) -> Dict[str, float]:
    return inference.mean_test(values).scaled(100.0).as_dict()


def _simple_t(values: np.ndarray) -> float:
    return float(values.mean() / values.std(ddof=1) * np.sqrt(len(values)))


def _leg(monthly: pd.DataFrame, long: str, short: Optional[str]) -> pd.Series:
    return (monthly[long] if short is None else monthly[long] - monthly[short]).dropna()


def portfolio_paper(monthly: pd.DataFrame, spec: Dict) -> Paper:
    series = _leg(monthly, spec["long"], spec.get("short"))
    traded = _leg(monthly, spec.get("investable_long", spec["long"]),
                  spec.get("investable_short", spec.get("short"))).reindex(series.index)
    cost = spec["cost_pct_month"]

    def evaluate(mask: np.ndarray) -> Result:
        own, held = series.to_numpy()[mask], traded[mask].dropna().to_numpy()
        return {
            "test": _mean_test(own), "simple_t": _simple_t(own), "tradable": _mean_test(held - cost / 100.0),
            "details": {"value_weighted_pct": float(held.mean() * 100.0), "cost_pct_month": cost},
        }

    return Paper(spec["id"], series.index, spec["in_sample"], evaluate)


def industry_weights(returns: np.ndarray, formation: int, holding: int, names: int) -> np.ndarray:
    """
    Target weights held during each month (NaN until enough history).

    The cohort formed at the end of month s ranks growth over months
    s-formation+1 .. s; ties go to the earlier column.
    """
    months, assets = returns.shape
    cohorts = np.full((months, assets), np.nan)
    for s in range(formation - 1, months):
        growth = np.prod(1.0 + returns[s - formation + 1 : s + 1], axis=0)
        order = np.argsort(-growth, kind="stable")
        weight = np.zeros(assets)
        weight[order[:names]] += 1.0 / names
        weight[order[-names:]] -= 1.0 / names
        cohorts[s] = weight
    held = np.full((months, assets), np.nan)
    for t in range(formation + holding - 1, months):
        held[t] = cohorts[t - holding : t].mean(axis=0)
    return held


def industry_momentum(industries: pd.DataFrame, spec: Dict) -> Paper:
    returns = industries.to_numpy()
    weights = industry_weights(returns, spec["formation_months"], spec["holding_months"], spec["names_per_side"])
    valid = ~np.isnan(weights[:, 0])
    gross, turnover = np.zeros(valid.sum()), np.zeros(valid.sum())
    drifted = np.zeros(returns.shape[1])
    for k, (weight, month) in enumerate(zip(weights[valid], returns[valid])):
        gross[k] = weight @ month
        turnover[k] = np.abs(weight - drifted).sum()
        drifted = weight * (1.0 + month) / (1.0 + gross[k])
    c1 = spec["cost_bps_one_way"] / 1e4

    def evaluate(mask: np.ndarray) -> Result:
        per_month = float(turnover[mask].mean())
        return {
            "test": _mean_test(gross[mask]), "simple_t": _simple_t(gross[mask]),
            "tradable": _mean_test(gross[mask] - turnover[mask] * c1),
            "details": {"turnover_per_month": per_month, "cost_pct_month": 100.0 * c1 * per_month},
        }

    series = {"industry_momentum_return": gross, "industry_momentum_turnover": turnover}
    return Paper("industry_momentum", industries.index[valid], spec["in_sample"], evaluate, series)


def realised_variance(daily: pd.Series) -> pd.Series:
    """Sum of squared deviations from the month's own mean."""
    month = daily.index.to_period("M")
    deviation = daily - daily.groupby(month).transform("mean")
    return (deviation**2).groupby(month).sum()


def volatility_managed(monthly: pd.DataFrame, daily: pd.DataFrame, spec: Dict) -> Paper:
    market = monthly["mkt_rf"].dropna()
    variance = realised_variance(daily["mkt_rf"].dropna())
    variance.index = variance.index + 1  # last month's variance sets this month's weight
    frame = pd.DataFrame({"market": market, "variance": variance.reindex(market.index)}).dropna()
    first, last = (pd.Period(s, "M") for s in spec["in_sample"])
    sample = frame[(frame.index >= first) & (frame.index <= last)]
    scale = sample["market"].std() / (sample["market"] / sample["variance"]).std()
    weight = scale / frame["variance"].to_numpy()
    held = frame["market"].to_numpy()
    managed = weight * held
    net = managed - np.abs(np.diff(weight, prepend=0.0)) * spec["cost_bps_one_way"] / 1e4

    def alpha(y: np.ndarray, x: np.ndarray) -> Dict[str, float]:
        return inference.regression(y, x)[0].scaled(1200.0).as_dict()

    def evaluate(mask: np.ndarray) -> Result:
        x = held[mask]
        return {
            "test": alpha(managed[mask], x), "simple_t": None, "tradable": alpha(net[mask], x),
            "details": {"sharpe_market": inference.sharpe(x, 12.0),
                        "sharpe_managed": inference.sharpe(managed[mask], 12.0)},
        }

    series = {"inverse_variance": 1.0 / frame["variance"].to_numpy()}
    return Paper("volatility_managed_market", frame.index, spec["in_sample"], evaluate, series)


def max_drawdown(total: np.ndarray) -> float:
    """Most negative fall from a peak, the initial capital included."""
    wealth = np.cumprod(1.0 + total)
    peak = np.maximum(np.maximum.accumulate(wealth), 1.0)
    return float(min((wealth / peak - 1.0).min(), 0.0))


def moving_average_timing(monthly: pd.DataFrame, spec: Dict) -> Paper:
    frame = monthly[["mkt_rf", "rf"]].dropna()
    frame = frame[frame.index >= pd.Period("1926-07", "M")]
    level = (1.0 + frame["mkt_rf"] + frame["rf"]).cumprod()
    average = level.rolling(spec["months"]).mean()
    valid = average.shift(1).notna().to_numpy()
    invested = (level > average).shift(1).to_numpy()[valid].astype(float)
    frame = frame[valid]
    market, rf = frame["mkt_rf"].to_numpy(), frame["rf"].to_numpy()
    timing = market * invested
    net = timing - np.abs(np.diff(invested, prepend=0.0)) * spec["cost_bps_one_way"] / 1e4

    def evaluate(mask: np.ndarray) -> Result:
        x, m = timing[mask], market[mask]
        return {
            "test": inference.sharpe_difference(x, m, 12.0).as_dict(), "simple_t": None,
            "tradable": inference.sharpe_difference(net[mask], m, 12.0).as_dict(),
            "details": {
                "sharpe_market": inference.sharpe(m, 12.0), "sharpe_timing": inference.sharpe(x, 12.0),
                "max_drawdown_pct_market": max_drawdown(m + rf[mask]) * 100.0,
                "max_drawdown_pct_timing": max_drawdown(x + rf[mask]) * 100.0,
            },
        }

    series = {"moving_average_position": invested}
    return Paper("moving_average_timing", frame.index, spec["in_sample"], evaluate, series)


def turn_of_month_dummy(dates: pd.DatetimeIndex, days_after: int, days_before: int = 1) -> np.ndarray:
    """1 on the last ``days_before`` and first ``days_after`` rows of every month."""
    month = pd.Series(dates.to_period("M"))
    groups = month.groupby(month)
    from_start = groups.cumcount().to_numpy()
    from_end = groups.cumcount(ascending=False).to_numpy()
    return ((from_start < days_after) | (from_end < days_before)).astype(float)


def turn_of_month(daily: pd.DataFrame, spec: Dict) -> Paper:
    dummy = turn_of_month_dummy(daily.index, spec["days_after"], spec["days_before"])
    months = daily.index.to_period("M")
    excess = daily["mkt_rf"].to_numpy()
    total = excess + daily["rf"].to_numpy()
    round_trip = 2.0 * spec["cost_bps_one_way"] / 1e4
    length = spec["days_before"] + spec["days_after"]

    def evaluate(mask: np.ndarray) -> Result:
        slope = inference.regression(excess[mask], dummy[mask])[1].scaled(100.0)
        count = months[mask].nunique()
        inside = total[mask][dummy[mask] == 1]
        # The slope at which holding only the dummy days pays for its round trips.
        break_even = round_trip / (length * (1.0 - dummy[mask].mean()))
        return {
            "test": slope.as_dict(), "simple_t": None,
            "tradable": slope.shifted(-100.0 * break_even).as_dict(),
            "details": {"window_return_pct": float(100.0 * inside.sum() / count),
                        "month_return_pct": float(100.0 * total[mask].sum() / count)},
        }

    return Paper("turn_of_month_market", months, spec["in_sample"], evaluate, {"turn_of_month": dummy})


def build_papers(protocol: Dict, panels: Path) -> List[Paper]:
    """The papers in the order of the result files."""
    end = protocol["data"]["french_end"]
    monthly = _months(read_panel(panels, "monthly"), end)
    industries = _months(read_panel(panels, "industries_monthly"), end)
    daily = read_panel(panels, "market_daily")
    daily = daily[daily.index.to_period("M") <= pd.Period(end, "M")].dropna()
    return [portfolio_paper(monthly, spec) for spec in protocol["paper"]] + [
        industry_momentum(industries, protocol["industry_momentum"]),
        volatility_managed(monthly, daily, protocol["volatility_managed"]),
        moving_average_timing(monthly, protocol["moving_average_timing"]),
        turn_of_month(daily, protocol["turn_of_month"]),
    ]


def verdicts(results: List[Result], protocol: Dict, earlier: int) -> None:
    """Attach the verdicts; the two families are corrected separately."""
    level = protocol["statistics"]["significance"]
    hurdle = inference.normal_quantile(1.0 - level / (len(results) + earlier))

    def family(key: str) -> List[float]:
        raw = [None if r["after_sample"] is None else r["after_sample"][key]["p_one_sided"] for r in results]
        return inference.holm(raw, earlier)

    for result, effect_p, tradable_p in zip(results, family("test"), family("tradable")):
        power: Dict[str, Optional[float]] = {"power": None, "power_half": None}
        inside, after = result["in_sample"], result["after_sample"]
        if inside is not None and after is not None:
            ratio = inside["tradable"]["estimate"] / after["tradable"]["std_error"]
            power = {"power": inference.normal_cdf(ratio - hurdle),
                     "power_half": inference.normal_cdf(ratio / 2.0 - hurdle)}
        result["verdict"] = {"effect_p": effect_p, "effect_persists": effect_p < level,
                             "tradable_p": tradable_p, "survives_costs": tradable_p < level, **power}


def replicate(protocol: Dict, panels: Path, final: bool = False, earlier: int = 0) -> List[Result]:
    """The content of papers.json (``final``) or papers_in_sample.json."""
    results = []
    for paper in build_papers(protocol, panels):
        result: Result = {"id": paper.id, "in_sample": None, "before_sample": None, "after_sample": None,
                          "verdict": None}
        for name, mask in split_windows(paper.months, paper.sample).items():
            if final or name != "after_sample":
                months = paper.months[mask]
                result[name] = {"from": str(months.min()), "to": str(months.max()), **paper.evaluate(mask)}
        results.append(result)
    if final:
        verdicts(results, protocol, earlier)
    return results
