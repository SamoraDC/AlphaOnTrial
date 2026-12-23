"""
The thirteen paper replications (monthly data), written from the specification.

Estimates of mean returns, alphas and daily slopes are in percent; the moving
average paper's estimate is a difference of annualised Sharpe ratios.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from src.research import inference

MINIMUM_BEFORE_MONTHS = 60
Result = Dict[str, Any]


def read_panel(panels: Path, name: str) -> pd.DataFrame:
    frame = pd.read_csv(Path(panels) / f"{name}.csv", index_col="date", parse_dates=True,
                        float_precision="round_trip")
    return frame.sort_index()


def _months(frame: pd.DataFrame, end: str) -> pd.DataFrame:
    out = frame.copy()
    out.index = frame.index.to_period("M")
    return out[out.index <= pd.Period(end, "M")]


def split_windows(index: pd.PeriodIndex, sample: List[str]) -> Dict[str, np.ndarray]:
    """Boolean masks for the paper's sample, what precedes it and what follows."""
    first, last = (pd.Period(s, "M") for s in sample)
    before = np.asarray(index < first)
    masks = {"in_sample": np.asarray((index >= first) & (index <= last)), "after_sample": np.asarray(index > last)}
    if index[before].nunique() >= MINIMUM_BEFORE_MONTHS:
        masks["before_sample"] = before
    return masks


def windowed(index: pd.PeriodIndex, sample: List[str], evaluate) -> Dict[str, Optional[Result]]:
    """Apply ``evaluate(mask)`` to every window that exists."""
    out: Dict[str, Optional[Result]] = {"in_sample": None, "before_sample": None, "after_sample": None}
    for name, mask in split_windows(index, sample).items():
        if mask.any():
            out[name] = evaluate(mask)
    return out


def _mean_window(series: pd.Series) -> Result:
    values = series.to_numpy()
    return {
        "test": inference.mean_test(values).scaled(100.0).as_dict(),
        "details": {"sharpe": inference.sharpe(values, 12.0)},
    }


def _leg(monthly: pd.DataFrame, long: str, short: Optional[str]) -> pd.Series:
    series = monthly[long] if short is None else monthly[long] - monthly[short]
    return series.dropna()


def portfolio_paper(monthly: pd.DataFrame, spec: Dict) -> Result:
    series = _leg(monthly, spec["long"], spec.get("short"))
    sample = spec["in_sample"]
    out: Result = {"id": spec["id"], "details": {}}
    out.update(windowed(series.index, sample, lambda m: _mean_window(series[m])))
    out["after_sample_net"] = None
    if "cost_pct_month" in spec:
        traded = _leg(monthly, spec.get("investable_long", spec["long"]),
                      spec.get("investable_short", spec.get("short")))
        net = traded - spec["cost_pct_month"] / 100.0
        after = net[net.index > pd.Period(sample[1], "M")]
        out["after_sample_net"] = _mean_window(after)
    return out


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


def industry_returns(returns: np.ndarray, weights: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Portfolio return and turnover of every month that has weights."""
    valid = ~np.isnan(weights[:, 0])
    portfolio = np.full(len(returns), np.nan)
    turnover = np.full(len(returns), np.nan)
    drifted = np.zeros(returns.shape[1])
    for t in np.flatnonzero(valid):
        portfolio[t] = weights[t] @ returns[t]
        turnover[t] = np.abs(weights[t] - drifted).sum()
        drifted = weights[t] * (1.0 + returns[t]) / (1.0 + portfolio[t])
    return portfolio[valid], turnover[valid]


def industry_momentum(industries: pd.DataFrame, spec: Dict) -> Result:
    returns = industries.to_numpy()
    weights = industry_weights(returns, spec["formation_months"], spec["holding_months"], spec["names_per_side"])
    gross, turnover = industry_returns(returns, weights)
    index = industries.index[~np.isnan(weights[:, 0])]
    series, traded = pd.Series(gross, index), pd.Series(turnover, index)
    net = series - traded * spec["cost_bps_one_way"] / 1e4
    out: Result = {"id": "industry_momentum", "details": {}}

    def evaluate(mask: np.ndarray) -> Result:
        window = _mean_window(series[mask])
        window["details"]["turnover"] = float(traded[mask].mean())
        return window

    out.update(windowed(index, spec["in_sample"], evaluate))
    out["after_sample_net"] = _mean_window(net[index > pd.Period(spec["in_sample"][1], "M")])
    return out


def realised_variance(daily: pd.Series) -> pd.Series:
    """Sum of squared deviations from the month's own mean."""
    month = daily.index.to_period("M")
    deviation = daily - daily.groupby(month).transform("mean")
    return (deviation**2).groupby(month).sum()


def volatility_managed(monthly: pd.DataFrame, daily: pd.DataFrame, spec: Dict) -> Result:
    market = monthly["mkt_rf"].dropna()
    variance = realised_variance(daily["mkt_rf"].dropna())
    lagged = variance.copy()
    lagged.index = variance.index + 1
    frame = pd.DataFrame({"market": market, "variance": lagged.reindex(market.index)}).dropna()
    first, last = (pd.Period(s, "M") for s in spec["in_sample"])
    sample = frame[(frame.index >= first) & (frame.index <= last)]
    scale = sample["market"].std() / (sample["market"] / sample["variance"]).std()
    managed = scale * frame["market"] / frame["variance"]

    def evaluate(mask: np.ndarray) -> Result:
        y, x = managed[mask].to_numpy(), frame["market"][mask].to_numpy()
        alpha, beta = inference.regression(y, x)
        return {
            "test": alpha.scaled(1200.0).as_dict(),
            "details": {"beta": beta.estimate, "c": float(scale),
                        "sharpe_managed": inference.sharpe(y, 12.0), "sharpe_market": inference.sharpe(x, 12.0)},
        }

    out: Result = {"id": "volatility_managed", "details": {"c": float(scale)}, "after_sample_net": None}
    out.update(windowed(frame.index, spec["in_sample"], evaluate))
    return out


def max_drawdown_pct(total: np.ndarray) -> float:
    wealth = np.cumprod(1.0 + total)
    peak = np.maximum.accumulate(np.r_[1.0, wealth])[1:]
    return float((wealth / peak - 1.0).min() * 100.0)


def moving_average_timing(monthly: pd.DataFrame, spec: Dict) -> Result:
    frame = monthly[["mkt_rf", "rf"]].dropna()
    frame = frame[frame.index >= pd.Period("1926-07", "M")]
    level = (1.0 + frame["mkt_rf"] + frame["rf"]).cumprod()
    average = level.rolling(spec["months"]).mean()
    signal = (level > average).shift(1)
    valid = average.shift(1).notna()
    frame, held = frame[valid], signal[valid].astype(bool)
    timing = frame["mkt_rf"].where(held, 0.0)

    def evaluate(mask: np.ndarray) -> Result:
        x, m, rf = timing[mask].to_numpy(), frame["mkt_rf"][mask].to_numpy(), frame["rf"][mask].to_numpy()
        return {
            "test": inference.sharpe_difference(x, m, 12.0).as_dict(),
            "details": {
                "sharpe_market": inference.sharpe(m, 12.0), "sharpe_timing": inference.sharpe(x, 12.0),
                "max_drawdown_market_pct": max_drawdown_pct(m + rf),
                "max_drawdown_timing_pct": max_drawdown_pct(x + rf),
                "share_invested": float(held[mask].mean()),
            },
        }

    out: Result = {"id": "moving_average_timing", "details": {}, "after_sample_net": None}
    out.update(windowed(frame.index, spec["in_sample"], evaluate))
    return out


def turn_of_month_dummy(dates: pd.DatetimeIndex, days_after: int, days_before: int = 1) -> np.ndarray:
    """1 on the last ``days_before`` and first ``days_after`` rows of every month."""
    month = pd.Series(dates.to_period("M"))
    groups = month.groupby(month)
    from_start = groups.cumcount().to_numpy()
    from_end = groups.cumcount(ascending=False).to_numpy()
    return ((from_start < days_after) | (from_end < days_before)).astype(float)


def window_and_month_returns(total: pd.Series, dummy: np.ndarray, days_after: int) -> Tuple[float, float]:
    """Mean compounded return (percent) of a turn-of-month window and of a month."""
    month = total.index.to_period("M")
    growth = pd.Series(np.log1p(total.to_numpy()))
    by_month = np.expm1(growth.groupby(month.asi8).sum())
    position = pd.Series(month.asi8).groupby(month.asi8).cumcount().to_numpy()
    # A window belongs to the month in which it starts: its last session.
    label = np.where(position < days_after, month.asi8 - 1, month.asi8)
    inside = dummy.astype(bool)
    windows = growth[inside].groupby(label[inside])
    complete = windows.size() == days_after + 1
    four = np.expm1(windows.sum()[complete])
    return float(four.mean() * 100.0), float(by_month.mean() * 100.0)


def turn_of_month(daily: pd.DataFrame, spec: Dict) -> Result:
    dummy = turn_of_month_dummy(daily.index, spec["days_after"], spec["days_before"])
    month = daily.index.to_period("M")
    excess = daily["mkt_rf"].to_numpy()

    def evaluate(mask: np.ndarray) -> Result:
        _, slope = inference.regression(excess[mask], dummy[mask])
        total = daily["mkt_rf"][mask] + daily["rf"][mask]
        four, full = window_and_month_returns(total, dummy[mask], spec["days_after"])
        return {
            "test": slope.scaled(100.0).as_dict(),
            "details": {"window_pct": four, "month_pct": full,
                        "mean_inside_pct": float(excess[mask][dummy[mask] == 1].mean() * 100.0),
                        "mean_outside_pct": float(excess[mask][dummy[mask] == 0].mean() * 100.0)},
        }

    out: Result = {"id": "turn_of_month", "details": {}, "after_sample_net": None}
    out.update(windowed(month, spec["in_sample"], evaluate))
    return out


def replicate(protocol: Dict, panels: Path) -> List[Result]:
    """All replications, with Holm-adjusted post-sample p-values."""
    end = protocol["data"]["french_end"]
    monthly = _months(read_panel(panels, "monthly"), end)
    industries = _months(read_panel(panels, "industries_monthly"), end)
    daily = read_panel(panels, "market_daily")
    daily = daily[daily.index.to_period("M") <= pd.Period(end, "M")].dropna()

    results = [portfolio_paper(monthly, spec) for spec in protocol["paper"]]
    results.append(industry_momentum(industries, protocol["industry_momentum"]))
    results.append(volatility_managed(monthly, daily, protocol["volatility_managed"]))
    results.append(moving_average_timing(monthly, protocol["moving_average_timing"]))
    results.append(turn_of_month(daily, protocol["turn_of_month"]))

    raw = [None if r["after_sample"] is None else inference.p_value(r["after_sample"]["test"]["t"])
           for r in results]
    for result, adjusted in zip(results, inference.holm(raw)):
        result["holm_p"] = adjusted
    return results
