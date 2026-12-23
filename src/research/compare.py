"""
Compare the independent Python implementation with the Rust series.

    python -m src.research.compare SERIES.json [--panels DIR] [--protocol FILE]

Only absolute differences are ever printed: the series hold sealed results.
"""

import argparse
import json
import math
import sys
import tomllib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from src.research import papers, simulator, strategies

ROOT = Path(__file__).resolve().parents[2]
RETURN_TOLERANCE = 1e-9
STATISTIC_TOLERANCE = 1e-6
# Descriptive fields of a paper that are copied from the protocol, not computed.
DESCRIPTIVE = ("id", "citation", "construction", "family", "published", "published_t", "rule", "source", "unit")
# Rust name of a series -> (run of the strategy or its benchmark, scenario)
SERIES = {
    "gross": ("strategy", "gross"),
    "net": ("strategy", "net"),
    "stressed": ("strategy", "stressed"),
    "benchmark_gross": ("benchmark", "gross"),
    "benchmark_net": ("benchmark", "net"),
}


def run_etf(protocol: Dict, panels: Path) -> Dict[str, Dict[str, Any]]:
    """Every strategy and its benchmark in the shape of the Rust output."""
    market = simulator.load_market(panels)
    costs = {s: simulator.build_costs(protocol, market.symbols, s) for s in simulator.SCENARIOS}
    decisions = strategies.strategy_decisions(protocol, market)
    benchmarks = strategies.benchmark_decisions(protocol, market)
    dates = [str(d.date()) for d in market.dates]
    out: Dict[str, Dict[str, Any]] = {}
    for spec in protocol["strategy"]:
        name = spec["id"]
        entry: Dict[str, Any] = {"dates": dates}
        for series, (side, scenario) in SERIES.items():
            chosen = decisions[name] if side == "strategy" else benchmarks.get(spec.get("benchmark"))
            if chosen is None:
                entry[series] = None
                continue
            run = simulator.simulate(market, chosen, costs[scenario])
            entry[series] = run.returns
            if series == "net":
                entry["start"] = run.first_fill
        entry["decisions"] = [(dates[t], w) for t, w in sorted(decisions[name].items())]
        out[name] = entry
    return out


def series_difference(mine: Optional[np.ndarray], theirs: Optional[list]) -> Tuple[float, int]:
    """Largest absolute difference and its position; inf for any mismatch of shape."""
    if mine is None and theirs is None:
        return 0.0, -1
    if mine is None or theirs is None:
        return math.inf, -1
    other = np.array([np.nan if v is None else v for v in theirs], dtype=float)
    if other.shape != mine.shape:
        return math.inf, -1
    gap = np.abs(mine - other)
    gap[np.isnan(gap)] = math.inf
    return (float(gap.max()), int(gap.argmax())) if gap.size else (0.0, -1)


def decision_difference(mine: List, theirs: List) -> Tuple[float, Optional[str]]:
    a, b = dict(mine), dict(theirs)
    unmatched = sorted(set(a) ^ set(b))
    if unmatched:
        return math.inf, f"{len(unmatched)} decision dates on one side only, first {unmatched[0]}"
    worst, where = 0.0, None
    for date, weights in a.items():
        gap, column = series_difference(weights, b[date])
        if gap > worst:
            worst, where = gap, f"{date} column {column}"
    return worst, where


def tree_difference(theirs: Any, mine: Any, path: str = "") -> Tuple[float, str]:
    """Largest difference over every value of the Rust object, matched by name."""
    if theirs is None or mine is None:
        both = theirs is None and mine is None
        # An absent object and an empty one say the same thing.
        empty = (theirs in (None, {})) and (mine in (None, {}))
        return (0.0, path) if both or empty else (math.inf, f"{path}: present on one side only")
    if isinstance(theirs, dict):
        if not isinstance(mine, dict):
            return math.inf, f"{path}: not an object here"
        worst = (0.0, path)
        for key, value in theirs.items():
            child = f"{path}.{key}" if path else key
            if key not in mine:
                found = (math.inf, f"{child}: not computed here")
            else:
                found = tree_difference(value, mine[key], child)
            if found[0] > worst[0]:
                worst = found
        return worst
    if isinstance(theirs, str) or isinstance(mine, str):
        return (0.0, path) if theirs == mine else (math.inf, f"{path}: text differs")
    if isinstance(theirs, list):
        if not isinstance(mine, list) or len(mine) != len(theirs):
            return math.inf, f"{path}: length differs"
        found = [tree_difference(a, b, f"{path}[{i}]") for i, (a, b) in enumerate(zip(theirs, mine))]
        return max(found, key=lambda f: f[0], default=(0.0, path))
    if isinstance(mine, (dict, list)):
        return math.inf, f"{path}: shape differs"
    gap = abs(float(theirs) - float(mine))
    return (math.inf, path) if math.isnan(gap) else (gap, path)


def compare(rust: Dict, protocol: Dict, panels: Path) -> bool:
    """Print the differences; True when all are within tolerance."""
    passed = True
    etf = run_etf(protocol, panels)
    ids = {k for k, v in rust.items() if k not in ("dates", "papers")}
    if ids != set(etf):
        print(f"strategy ids differ: {sorted(ids ^ set(etf))}")
        passed = False
    for name in (n for n in etf if n in ids):
        mine, theirs = etf[name], rust[name]
        if rust["dates"] != mine["dates"]:
            print(f"{name}: session dates differ")
            passed = False
            continue
        for series in SERIES:
            gap, at = series_difference(mine[series], theirs[series])
            where = f"  at {mine['dates'][at]}" if gap > RETURN_TOLERANCE and at >= 0 else ""
            print(f"{name:20} {series:16} {gap:.3e}{where}")
            passed &= gap <= RETURN_TOLERANCE
        gap, where = decision_difference(mine["decisions"], theirs["decisions"])
        note = f"  {where}" if gap > RETURN_TOLERANCE else ""
        print(f"{name:20} {'decisions':16} {gap:.3e}{note}")
        passed &= gap <= RETURN_TOLERANCE
        # The Rust file gives the session number of the first net fill.
        same_start = mine.get("start") == theirs.get("start")
        print(f"{name:20} {'start':16} {'same' if same_start else 'DIFFERS'}")
        passed &= same_start

    results = {r["id"]: r for r in papers.replicate(protocol, panels)}
    theirs_by_id = {r["id"]: r for r in rust["papers"]}
    if set(results) != set(theirs_by_id):
        print(f"paper ids differ: {sorted(set(results) ^ set(theirs_by_id))}")
        passed = False
    for name in (n for n in results if n in theirs_by_id):
        computed = {k: v for k, v in theirs_by_id[name].items() if k not in DESCRIPTIVE}
        gap, where = tree_difference(computed, results[name])
        note = f"  {where}" if gap > STATISTIC_TOLERANCE else ""
        print(f"paper {name:28} {gap:.3e}{note}")
        passed &= gap <= STATISTIC_TOLERANCE
    return passed


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("series", type=Path)
    parser.add_argument("--panels", type=Path, default=ROOT / "data" / "research" / "panels")
    parser.add_argument("--protocol", type=Path, default=ROOT / "config" / "research" / "protocol.toml")
    args = parser.parse_args(argv)
    protocol = tomllib.loads(args.protocol.read_text())
    rust = json.loads(args.series.read_text())
    passed = compare(rust, protocol, args.panels)
    print("AGREE" if passed else "DISAGREE")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
