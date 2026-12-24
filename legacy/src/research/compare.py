"""
Compare the independent Python implementation with the files of the Rust binary.

    python -m src.research.compare results FOLDER [--earlier-papers K] [--earlier-strategies K]
    python -m src.research.compare series SERIES.json

Only differences are ever printed, never a value: the files hold sealed results.
"""

import argparse
import json
import math
import sys
import tomllib
from pathlib import Path
from typing import Any, Dict, Iterator, List, NamedTuple, Optional, Tuple

import numpy as np

from src.research import evaluate, papers, simulator

ROOT = Path(__file__).resolve().parents[2]
SERIES_TOLERANCE = 1e-9  # returns and weights
STATISTIC_TOLERANCE = 1e-6  # relative or absolute
INTERVAL_TOLERANCE = 0.06  # share of the interval's width: two bootstraps differ by simulation error
RESULT_FILES = ("papers_in_sample", "papers", "strategies_in_sample", "strategies")
# Text the binary copies from the protocol; the conventions do not list these fields.
DESCRIPTIVE = {"family", "citation", "rule", "unit", "published", "published_t", "construction", "source",
               "cost_is_assumption", "hypothesis", "benchmark"}
RUNS = {"gross": "gross", "net": "net", "stressed": "stressed", "expensive_borrow": "expensive_borrow"}
BENCHMARK_RUNS = {"benchmark_gross": "gross", "benchmark_net": "net"}


class Gap(NamedTuple):
    path: str
    size: float  # inf when the two cannot be subtracted
    tolerance: float

    @property
    def failed(self) -> bool:
        return not self.size <= self.tolerance


def walk(theirs: Any, mine: Any, path: str, tolerance: float) -> Iterator[Gap]:
    """One gap per leaf; numbers are scaled by max(1, |a|, |b|)."""
    if isinstance(mine, float) and math.isnan(mine):
        mine = None  # the binary writes a number that is not one as null
    if path.endswith("sharpe_interval"):
        width = mine[1] - mine[0]
        yield from (Gap(f"{path}[{i}]", abs(theirs[i] - mine[i]) / width, INTERVAL_TOLERANCE) for i in (0, 1))
    elif isinstance(mine, dict) and isinstance(theirs, dict):
        for key in sorted(set(mine) ^ set(theirs)):
            yield Gap(f"{path}.{key} (on one side only)", math.inf, tolerance)
        for key in mine:
            if key in theirs:
                yield from walk(theirs[key], mine[key], f"{path}.{key}", tolerance)
    elif isinstance(mine, (list, np.ndarray)) and isinstance(theirs, list):
        if len(mine) != len(theirs):
            yield Gap(f"{path} (length)", math.inf, tolerance)
            return
        for i, (a, b) in enumerate(zip(theirs, mine)):
            label = b["id"] if isinstance(b, dict) and "id" in b else i
            yield from walk(a, b, f"{path}[{label}]", tolerance)
    elif mine is None or theirs is None:
        yield Gap(path, 0.0 if mine is theirs else math.inf, tolerance)
    elif isinstance(mine, (str, bool, int, np.integer)) or isinstance(theirs, (str, bool, int)):
        # Text, truth values and counts must be identical.
        same = type(theirs) is type(mine) and theirs == mine
        yield Gap(path, 0.0 if same else math.inf, 0.0)
    elif isinstance(mine, float) and isinstance(theirs, float):
        yield Gap(path, abs(theirs - mine) / max(1.0, abs(theirs), abs(mine)), tolerance)
    else:
        yield Gap(f"{path} (shape)", math.inf, tolerance)


def report(label: str, gaps: List[Gap], shown: int = 12) -> bool:
    """Print the largest difference of one file and every failing path."""
    exact = max((g.size for g in gaps if g.tolerance != INTERVAL_TOLERANCE), default=math.inf)
    random = [g.size for g in gaps if g.tolerance == INTERVAL_TOLERANCE]
    failed = [g for g in gaps if g.failed]
    interval = f"  sharpe_interval {max(random):.3e}" if random else ""
    print(f"{label:28} largest {exact:.3e}{interval}  {'FAIL' if failed or not gaps else 'ok'}")
    for gap in failed[:shown]:
        print(f"    {gap.path}: {gap.size:.3e}")
    if len(failed) > shown:
        print(f"    and {len(failed) - shown} more")
    return bool(gaps) and not failed


def simulate_all(protocol: Dict, panels: Path) -> Tuple[simulator.Market, evaluate.Simulations]:
    market = simulator.load_market(panels, protocol["data"]["etf_end"])
    return market, evaluate.Simulations(protocol, market)


def expected_results(protocol: Dict, panels: Path, names: List[str], earlier_papers: int = 0,
                     earlier_strategies: int = 0, simulated: Optional[Tuple] = None) -> Dict[str, List[Dict]]:
    """My own version of the result files that are asked for."""
    out: Dict[str, List[Dict]] = {}
    for name in names:
        final = not name.endswith("_in_sample")
        if name.startswith("papers"):
            out[name] = papers.replicate(protocol, panels, final, earlier_papers)
        else:
            simulated = simulated or simulate_all(protocol, panels)
            out[name] = evaluate.evaluate(protocol, *simulated, final, earlier_strategies)
    return out


def compare_results(folder: Path, expected: Dict[str, List[Dict]]) -> bool:
    """Check the files of a results folder against ``expected``."""
    passed = bool(expected)
    for name, mine in expected.items():
        theirs = json.loads((Path(folder) / f"{name}.json").read_text())
        theirs = [{k: v for k, v in entry.items() if k not in DESCRIPTIVE} for entry in theirs]
        passed &= report(f"{name}.json", list(walk(theirs, mine, name, STATISTIC_TOLERANCE)))
    return passed


def expected_series(protocol: Dict, panels: Path, simulated: Optional[Tuple] = None) -> Dict[str, Any]:
    """My own version of the file written by ``quant series``."""
    market, simulations = simulated or simulate_all(protocol, panels)
    dates = [str(d.date()) for d in market.dates]
    out: Dict[str, Any] = {"dates": dates}
    for spec in protocol["strategy"]:
        name = spec["id"]
        runs, benchmark = simulations.strategy[name], simulations.benchmark[name]
        entry = {series: runs[scenario].returns for series, scenario in RUNS.items()}
        for series, scenario in BENCHMARK_RUNS.items():
            entry[series] = None if benchmark is None else benchmark[scenario].returns
        entry["start"] = runs["net"].first_fill
        entry["decisions"] = [[dates[t], w] for t, w in sorted(simulations.decisions[name].items())]
        out[name] = entry
    out["papers"] = {}
    for paper in papers.build_papers(protocol, panels):
        out["papers"].update(paper.series)
    return out


def compare_series(file: Path, expected: Dict[str, Any]) -> bool:
    theirs = json.loads(Path(file).read_text())
    passed = set(theirs) == set(expected)
    if not passed:
        print(f"entries on one side only: {sorted(set(theirs) ^ set(expected))}")
    for name, mine in expected.items():
        if name in theirs:
            passed &= report(f"series {name}", list(walk(theirs[name], mine, name, SERIES_TOLERANCE)))
    return passed


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("kind", choices=("results", "series"))
    parser.add_argument("path", type=Path, help="results folder, or series file")
    parser.add_argument("--panels", type=Path)
    parser.add_argument("--protocol", type=Path)
    parser.add_argument("--earlier-papers", type=int, default=0, help="K: tests of earlier final results")
    parser.add_argument("--earlier-strategies", type=int, default=0)
    args = parser.parse_args(argv)

    # A results folder is <root>/data/research/results.
    root = ROOT
    if args.kind == "results" and (args.path.resolve().parents[2] / "config" / "research").exists():
        root = args.path.resolve().parents[2]
    protocol = tomllib.loads((args.protocol or root / "config" / "research" / "protocol.toml").read_text())
    if args.kind == "results":
        panels = args.panels or args.path.resolve().parent / "panels"
        names = [n for n in RESULT_FILES if (args.path / f"{n}.json").exists()]
        passed = compare_results(args.path, expected_results(
            protocol, panels, names, args.earlier_papers, args.earlier_strategies))
    else:
        panels = args.panels or root / "data" / "research" / "panels"
        passed = compare_series(args.path, expected_series(protocol, panels))
    print("AGREE" if passed else "DISAGREE")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
