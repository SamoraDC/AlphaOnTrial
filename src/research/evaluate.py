"""
Evaluation and verdicts of the ETF strategies, written from the conventions.
"""

from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from src.research import inference, simulator, strategies
from src.research.papers import max_drawdown

YEAR = 252
MINIMUM_SESSIONS = 252
Result = Dict[str, Any]
Runs = Dict[str, simulator.Run]  # scenario -> run


class Simulations:
    """Every strategy and benchmark under every scenario."""

    def __init__(self, protocol: Dict, market: simulator.Market) -> None:
        costs = {s: simulator.build_costs(protocol, market.symbols, s) for s in simulator.SCENARIOS}
        self.decisions = strategies.strategy_decisions(protocol, market)
        benchmarks = strategies.benchmark_decisions(protocol, market)
        self.strategy: Dict[str, Runs] = {}
        self.benchmark: Dict[str, Optional[Runs]] = {}
        cache: Dict[str, Runs] = {}
        for spec in protocol["strategy"]:
            name, against = spec["id"], spec.get("benchmark")
            self.strategy[name] = {s: simulator.simulate(market, self.decisions[name], c) for s, c in costs.items()}
            if against is not None and against not in cache:
                cache[against] = {s: simulator.simulate(market, benchmarks[against], c) for s, c in costs.items()}
            self.benchmark[name] = None if against is None else cache[against]


def metrics(returns: np.ndarray, rf: np.ndarray) -> Dict[str, float]:
    excess = returns - rf
    return {
        "annual_return": float(np.prod(1.0 + returns) ** (YEAR / len(returns)) - 1.0),
        "annual_excess": float(excess.mean() * YEAR),
        "volatility": float(excess.std(ddof=1) * np.sqrt(YEAR)),
        "sharpe": inference.sharpe(excess, YEAR),
        "max_drawdown": max_drawdown(returns),
    }


def hypothesis_test(kind: str, returns: np.ndarray, benchmark: Optional[np.ndarray],
                    rf: np.ndarray) -> Tuple[inference.Test, np.ndarray]:
    """The test of a strategy's hypothesis, per session, and its test series."""
    excess = returns - rf
    if kind == "mean_excess_positive":
        return inference.mean_test(excess), excess
    if kind == "mean_above_benchmark":
        series = returns - benchmark
        return inference.mean_test(series), series
    if kind == "sharpe_above_benchmark":
        other = benchmark - rf
        series = excess / excess.std(ddof=1) - other / other.std(ddof=1)
        return inference.sharpe_difference(excess, other), series
    raise ValueError(f"Unknown hypothesis {kind!r}")


def window_result(protocol: Dict, market: simulator.Market, spec: Dict, runs: Runs,
                  benchmark: Optional[Runs], window: slice) -> Tuple[Result, np.ndarray]:
    """One entry of the result file, without verdict, and the net test series."""
    stats = protocol["statistics"]
    rf = market.rf[window]
    net = runs["net"]
    returns = net.returns[window]
    n = len(returns)

    def against(scenario: str) -> Optional[np.ndarray]:
        return None if benchmark is None else benchmark[scenario].returns[window]

    test, series = hypothesis_test(spec["hypothesis"], returns, against("net"), rf)
    gross, _ = hypothesis_test(spec["hypothesis"], runs["gross"].returns[window], against("gross"), rf)
    spy = market.total[window, market.column("SPY")] - rf
    alpha, beta = inference.regression(returns - rf, spy)
    dates = market.dates[window]
    result: Result = {
        "id": spec["id"], "from": str(dates[0].date()), "to": str(dates[-1].date()), "sessions": n,
        **{s: metrics(runs[s].returns[window], rf) for s in simulator.SCENARIOS},
        "benchmark_net": None if benchmark is None else metrics(against("net"), rf),
        "sharpe_interval": inference.bootstrap_sharpe_interval(
            returns - rf, stats["bootstrap_samples"], stats["bootstrap_block_days"], stats["seed"], YEAR),
        "test": test.as_dict(), "gross_test": gross.as_dict(), "verdict": None,
        "years_needed": inference.years_needed(series, stats["significance"], YEAR),
        "market_beta": beta.estimate, "market_alpha_year": alpha.scaled(YEAR).as_dict(),
        "turnover_year": float(net.turnover[window].sum() * YEAR / n),
        "trading_cost_year": float(net.cost[window].sum() * YEAR / n),
        "average_gross_exposure": float(net.exposure[window].mean()),
        "maximum_gross_exposure": float(net.exposure[window].max()),
    }
    return result, series


def published_effect(spec: Dict, series: np.ndarray) -> Optional[float]:
    """The published effect in the units of the per-session test."""
    size = spec.get("published_effect")
    if size is None:
        return None
    if spec["hypothesis"] == "mean_excess_positive":
        return float(size * series.std(ddof=1) / np.sqrt(YEAR))
    if spec["hypothesis"] == "sharpe_above_benchmark":
        return float(size / np.sqrt(YEAR))
    return float(size / 100.0 / YEAR)


def verdicts(protocol: Dict, results: List[Result], series: List[np.ndarray], earlier: int) -> None:
    level = protocol["statistics"]["significance"]
    minimum = protocol["decision"]["deflated_sharpe_minimum"]
    trials = len(results) + earlier
    hurdle = max(inference.normal_quantile(1.0 - level / trials),
                 inference.expected_maximum(trials) + inference.normal_quantile(minimum))

    def power(effect: float, error: float) -> float:
        return inference.normal_cdf(effect / error - hurdle)

    adjusted = inference.holm([r["test"]["p_one_sided"] for r in results], earlier)
    for spec, result, values, holm_p in zip(protocol["strategy"], results, series, adjusted):
        deflated = inference.deflated_sharpe(values, trials)
        effect = published_effect(spec, values)
        cost = result["gross_test"]["estimate"] - result["test"]["estimate"]  # per session
        error = result["test"]["std_error"]
        result["verdict"] = {
            "holm_p": holm_p, "deflated_sharpe": deflated,
            "approved": bool(holm_p < level and deflated > minimum and result["net"]["annual_excess"] > 0),
            "power": None if effect is None else power(effect - cost, error),
            "power_half": None if effect is None else power(effect / 2.0 - cost, error),
        }


def evaluate(protocol: Dict, market: simulator.Market, simulations: Simulations, final: bool = False,
             earlier: int = 0) -> List[Result]:
    """The content of strategies.json (``final``) or strategies_in_sample.json."""
    results: List[Result] = []
    series: List[np.ndarray] = []
    for spec in protocol["strategy"]:
        runs, benchmark = simulations.strategy[spec["id"]], simulations.benchmark[spec["id"]]
        fills = [r["net"].first_fill for r in (runs, benchmark) if r is not None]
        if None in fills:
            raise ValueError(f"{spec['id']} never trades")
        start = max(fills)
        split = int(market.dates.searchsorted(np.datetime64(f"{spec['out_of_sample_from']}-01")))
        window = slice(max(start, split), len(market.dates)) if final else slice(start, split)
        length = window.stop - window.start
        if length < MINIMUM_SESSIONS:
            if final:
                raise ValueError(f"{spec['id']} has only {max(length, 0)} sessions out of sample")
            continue
        result, values = window_result(protocol, market, spec, runs, benchmark, window)
        results.append(result)
        series.append(values)
    if final:
        verdicts(protocol, results, series, earlier)
    return results
