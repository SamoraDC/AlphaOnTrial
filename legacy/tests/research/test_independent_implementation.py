"""
Tests of the independent Python implementation: by hand, then against the binary.

The comparisons need the compiled binary (``cargo build -p backtest --profile
research``, or QUANT_BIN) and run on invented data. One more runs the in-sample
commands on real panels when RESEARCH_PANELS names them.
"""

import copy
import json
import math
import os
import re
import subprocess
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.research import compare, evaluate, inference, papers, simulator, strategies
from tests.research import synthetic

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = tomllib.loads((ROOT / "config" / "research" / "protocol.toml").read_text())
COSTS = PROTOCOL["costs"]
SPY_COST = COSTS["one_way_bps"]["default"] / 1e4
EWA_COST = COSTS["one_way_bps"]["countries"] / 1e4
EWA_BORROW = COSTS["borrow_pct_year"]["countries"] / 100.0
CASH_SPREAD = COSTS["cash_spread_pct_year"] / 100.0
MARGIN_SPREAD = COSTS["margin_spread_pct_year"] / 100.0
BINARY = Path(os.environ.get("QUANT_BIN", ROOT / "rust" / "target" / "research" / "quant"))
needs_binary = pytest.mark.skipif(not BINARY.exists(), reason=f"{BINARY} is not built")


def make_market(dates, symbols, overnight, intraday, volume=None, rf=None) -> simulator.Market:
    shape = (len(dates), len(symbols))
    return simulator.Market(
        pd.DatetimeIndex(dates), list(symbols),
        np.asarray(overnight, dtype=float), np.asarray(intraday, dtype=float),
        np.ones(shape) if volume is None else np.asarray(volume, dtype=float),
        np.zeros(len(dates)) if rf is None else np.asarray(rf, dtype=float),
    )


def hand_market(volume=None) -> simulator.Market:
    return make_market(
        ["2024-01-02", "2024-01-03", "2024-01-05"], ["SPY", "EWA"],
        overnight=[[0.0, 0.0], [0.10, -0.20], [0.01, 0.03]],
        intraday=[[0.0, 0.0], [0.02, 0.05], [-0.01, 0.02]],
        volume=volume, rf=[0.0, 0.001, 0.002],
    )


def test_simulator_long_and_short_by_hand():
    market = hand_market()
    costs = simulator.build_costs(PROTOCOL, market.symbols, "net")
    run = simulator.simulate(market, {0: np.array([0.5, -0.5])}, costs)

    cash = 1.0 + 1.0 * (0.001 - CASH_SPREAD / 365)
    long_value, short_value = 0.5 * 1.10, -0.5 * 0.80  # the orders drift overnight
    cash -= long_value + short_value
    traded = long_value + abs(short_value)
    paid = long_value * SPY_COST + abs(short_value) * EWA_COST
    cash -= paid
    long_value, short_value = long_value * 1.02, short_value * 1.05
    first = cash + long_value + short_value

    years = 2 / 365
    free = cash - abs(short_value)
    cash += free * (0.002 - CASH_SPREAD * years) - abs(short_value) * EWA_BORROW * years
    second = cash + long_value * 1.01 * 0.99 + short_value * 1.03 * 1.02

    assert run.first_fill == 1
    np.testing.assert_allclose(run.returns, [0.0, first - 1.0, second / first - 1.0], rtol=0, atol=1e-15)
    np.testing.assert_allclose(run.turnover, [0.0, traded, 0.0])
    np.testing.assert_allclose(run.cost, [0.0, paid, 0.0])
    assert run.exposure[1] == pytest.approx((abs(long_value) + abs(short_value)) / first)


def test_simulator_gross_interest_and_waiting_order():
    market = hand_market(volume=[[1, 1], [0, 1], [1, 1]])
    costs = simulator.build_costs(PROTOCOL, market.symbols, "gross")
    run = simulator.simulate(market, {0: np.array([1.0, 0.0])}, costs)

    cash = 1.001  # SPY does not trade on session 1
    waiting = 1.0 * 1.10 * 1.02
    assert run.returns[1] == pytest.approx(0.001, abs=1e-15)
    cash += cash * 0.002
    target = waiting * 1.01
    final = cash - target + target * 0.99
    assert run.first_fill == 2
    assert run.returns[2] == pytest.approx(final / 1.001 - 1.0, abs=1e-15)


def test_stressed_and_expensive_borrow_scenarios():
    net, stressed, dear = (simulator.build_costs(PROTOCOL, ["SPY", "EWA"], name)
                           for name in ("net", "stressed", "expensive_borrow"))
    times = COSTS["stress_multiplier"]
    np.testing.assert_allclose(stressed.one_way, times * net.one_way)
    np.testing.assert_allclose(stressed.borrow, times * net.borrow)
    floor = COSTS["borrow_stress_pct_year"] / 100.0
    np.testing.assert_allclose(dear.borrow, np.maximum(net.borrow, floor))
    np.testing.assert_allclose(dear.one_way, net.one_way)
    paid = simulator.carry(-0.5, np.zeros(2), 0.001, 1 / 365, stressed)
    assert paid == pytest.approx(-0.5 * (0.001 + times * MARGIN_SPREAD / 365), abs=1e-18)


def test_the_etf_panels_are_cut_at_the_protocol_end(tmp_path):
    days = pd.to_datetime(["2024-01-02", "2024-01-03", "2024-01-05"])
    for name in ("etf_overnight", "etf_intraday", "etf_volume", "bills_daily"):
        column = "rf" if name == "bills_daily" else "SPY"
        pd.DataFrame({column: [0.0, 0.0, 0.0]}, days).to_csv(tmp_path / f"{name}.csv", index_label="date")
    assert len(simulator.load_market(tmp_path, "2024-01-03").dates) == 2
    with pytest.raises(ValueError, match="not a session"):
        simulator.load_market(tmp_path, "2024-01-04")


def test_ranking_ties_favour_the_earlier_column():
    np.testing.assert_array_equal(strategies.rank_order(np.array([1.0, 2.0, 1.0, 2.0])), [1, 3, 0, 2])
    returns = np.zeros((12, 6))  # every industry identical
    weights = papers.industry_weights(returns, formation=6, holding=6, names=2)
    assert np.isnan(weights[10]).all()
    np.testing.assert_allclose(weights[11], [0.5, 0.5, 0.0, 0.0, -0.5, -0.5])

    dates = strategies.scheduled_sessions(pd.Timestamp("2020-01-01"), pd.Timestamp("2020-04-30"))
    flat = np.zeros((len(dates), 4))
    market = make_market(dates, list("ABCD"), flat, flat)
    decisions = strategies.cross_sectional(market, [0, 1, 2, 3], 1, 1, 1, "losers")
    np.testing.assert_allclose(next(iter(decisions.values())), [-1.0, 0.0, 0.0, 1.0])


def all_rules(market: simulator.Market):
    columns = list(range(len(market.symbols)))
    return {
        "cross": strategies.cross_sectional(market, columns, 3, 3, 1, "winners"),
        "trend": strategies.time_series_momentum(market, columns, 12, 0.4, 60, 252, 3, 2.0),
        "average_price": strategies.moving_average(market, market.symbols[:2], 10),
        "managed": strategies.volatility_managed(market, "SPY", 6, 1.5),
        "calendar": strategies.turn_of_month(market, "SPY", 3),
    }


def test_no_decision_or_return_uses_the_future():
    dates = strategies.scheduled_sessions(pd.Timestamp("2019-01-01"), pd.Timestamp("2021-12-31"))
    rng = np.random.default_rng(7)
    shape = (len(dates), 4)
    overnight, intraday = rng.normal(0, 0.008, shape), rng.normal(0, 0.008, shape)
    rf = np.full(len(dates), 0.0001)
    market = make_market(dates, ["SPY", "B", "C", "D"], overnight, intraday, rf=rf)
    cut = 500
    later = [overnight.copy(), intraday.copy()]
    for values in later:
        values[cut + 1 :] = rng.normal(0, 0.05, (len(dates) - cut - 1, 4))
    changed = make_market(dates, market.symbols, *later, rf=rf)

    costs = simulator.build_costs(PROTOCOL, ["SPY", "EWA", "EWC", "EWD"], "net")
    before, after = all_rules(market), all_rules(changed)
    for name, decisions in before.items():
        past = [t for t in decisions if t <= cut]
        assert past, name
        assert past == [t for t in after[name] if t <= cut], name
        for t in past:
            np.testing.assert_array_equal(decisions[t], after[name][t])
        np.testing.assert_array_equal(
            simulator.simulate(market, decisions, costs).returns[: cut + 1],
            simulator.simulate(changed, after[name], costs).returns[: cut + 1],
        )


def test_scheduled_calendar_ignores_unscheduled_closures():
    sessions = strategies.scheduled_sessions(pd.Timestamp("2000-12-29"), pd.Timestamp("2007-01-05"))
    for day in ("2001-09-11", "2004-06-11", "2007-01-02", "2004-12-31"):
        assert pd.Timestamp(day) in sessions
    for day in ("2001-12-25", "2004-07-05", "2007-01-01", "2006-04-14"):
        assert pd.Timestamp(day) not in sessions


def test_statistics_by_hand():
    assert inference.holm([0.04, None, 0.01, 0.03]) == pytest.approx([0.09, 1.0, 0.04, 0.09])
    # Five earlier tests: the factors are 9, 8, 7 and 6.
    assert inference.holm([0.04, float("nan"), 0.01, 0.03], earlier=5) == pytest.approx([0.28, 1.0, 0.09, 0.24])
    assert inference.holm([0.3, 0.6], earlier=2) == [1.0, 1.0]
    # Not the old formula, which multiplied the Holm p-values of m tests by the rounds: they differ after the first.
    assert inference.holm([0.001, 0.002], earlier=2) == pytest.approx([0.004, 0.006])
    assert [2 * p for p in inference.holm([0.001, 0.002])] == pytest.approx([0.004, 0.004])
    assert inference.newey_west_lag(100) == 4
    assert inference.normal_quantile(0.95) == pytest.approx(1.6448536269514722, abs=1e-12)
    assert inference.expected_maximum(9) == pytest.approx(1.5213, abs=1e-3)
    series = np.array([0.02, -0.01] * 200)  # two points: no skew, kurtosis 1
    ratio, variance = inference.shape_variance(series)
    assert variance == pytest.approx(1.0)
    hurdle = inference.expected_maximum(9) / math.sqrt(399)
    assert inference.deflated_sharpe(series, 9) == pytest.approx(
        inference.normal_cdf((ratio - hurdle) * math.sqrt(399)))
    assert inference.years_needed(series, 0.05) == pytest.approx(
        (1 + (inference.normal_quantile(0.95) / ratio) ** 2) / 252)
    assert inference.years_needed(-series, 0.05) is None
    assert papers.max_drawdown(np.array([-0.1, 0.5, -0.2])) == pytest.approx(-0.2)


def quant(root: Path, *arguments: str) -> None:
    run = subprocess.run([str(BINARY.resolve()), "--root", str(root), *arguments], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr


def final_runs(root: Path) -> None:
    for command in ("papers", "strategies"):
        quant(root, command)
        quant(root, command, "--final")
        synthetic.commit(root)


class Project:
    """Invented data, the binary's files on it, and my version of them."""

    def __init__(self, root: Path, seed: int, second_round: bool) -> None:
        self.root = synthetic.create(root, seed)
        file = self.root / "config" / "research" / "protocol.toml"
        final_runs(self.root)
        self.earlier = (0, 0)
        if second_round:  # other estimates and another threshold: a second final result of each command
            text = file.read_text()
            text = text.replace("cost_pct_month = 0.04", "cost_pct_month = 0.06", 1)
            text = text.replace("one_way_bps = { default = 5.0", "one_way_bps = { default = 6.0", 1)
            # So strict that a small p-value alone does not approve: the two conditions can be told apart.
            text = text.replace("deflated_sharpe_minimum = 0.95", "deflated_sharpe_minimum = 0.9999999999999", 1)
            # A strategy that loses money and still beats a benchmark that loses twice as much.
            text = text.replace("weights = { PRF = 1.0 }", "weights = { IWB = 0.5, PRF = -0.5 }", 1)
            file.write_text(text.replace("weights = { IWB = 1.0 }", "weights = { IWB = 1.0, PRF = -1.0 }", 1))
            synthetic.commit(self.root)
            final_runs(self.root)
            self.earlier = (14, 9)
        self.protocol = tomllib.loads(file.read_text())
        self.panels = self.root / "data" / "research" / "panels"
        self.results = self.root / "data" / "research" / "results"
        self.simulated = compare.simulate_all(self.protocol, self.panels)
        self.expected = compare.expected_results(
            self.protocol, self.panels, list(compare.RESULT_FILES), *self.earlier, self.simulated)


@pytest.fixture(scope="module")
def first(tmp_path_factory) -> Project:
    return Project(tmp_path_factory.mktemp("first"), 11, second_round=True)


@pytest.fixture(scope="module")
def second(tmp_path_factory) -> Project:
    return Project(tmp_path_factory.mktemp("second"), 23, second_round=False)


@needs_binary
@pytest.mark.parametrize("name", ["first", "second"])
def test_every_file_agrees_with_the_binary(name, request, tmp_path):
    project: Project = request.getfixturevalue(name)
    ledger = (project.root / "data" / "research" / "ledger.jsonl").read_text().splitlines()
    entries = [json.loads(line) for line in ledger[-2:]]
    assert [(e["tests"], e["earlier_tests"]) for e in entries] == list(zip((14, 9), project.earlier))
    assert compare.compare_results(project.results, project.expected)
    if project.earlier != (0, 0):
        losing = next(r for r in project.expected["strategies"] if r["id"] == "fundamental_index")
        verdict, minimum = losing["verdict"], project.protocol["decision"]["deflated_sharpe_minimum"]
        assert verdict["holm_p"] < 0.05 and verdict["deflated_sharpe"] > minimum
        assert losing["net"]["annual_excess"] < 0 and not verdict["approved"]
    file = tmp_path / "series.json"
    quant(project.root, "series", str(file))
    assert compare.compare_series(file, compare.expected_series(project.protocol, project.panels, project.simulated))


def shifted_month(month: str, by: int) -> str:
    return str(pd.Period(month, "M") + by)


def power_before_costs(project: Project):
    """The strategies' power with the published effect not reduced by the costs."""
    level = project.protocol["statistics"]["significance"]
    minimum = project.protocol["decision"]["deflated_sharpe_minimum"]
    wrong = copy.deepcopy(project.expected["strategies"])
    trials = len(wrong) + project.earlier[1]
    hurdle = max(inference.normal_quantile(1.0 - level / trials),
                 inference.expected_maximum(trials) + inference.normal_quantile(minimum))
    for r in wrong:
        cost = r["gross_test"]["estimate"] - r["test"]["estimate"]
        for key in ("power", "power_half"):
            # Only a power strictly inside (0, 1) can be turned back into its ratio.
            if r["verdict"][key] is not None and 0.0 < r["verdict"][key] < 1.0:
                ratio = inference.normal_quantile(r["verdict"][key]) + hurdle
                r["verdict"][key] = inference.normal_cdf(ratio + cost / r["test"]["std_error"] - hurdle)
    return "strategies", wrong


def mutations(project: Project):
    """Plausible mistakes, one at a time: (name, result file, wrong version)."""
    protocol, expected = project.protocol, project.expected
    level = protocol["statistics"]["significance"]
    minimum = protocol["decision"]["deflated_sharpe_minimum"]

    def edit(file: str, change):
        wrong = copy.deepcopy(expected[file])
        change(wrong)
        return file, wrong

    papers_k, strategies_k = project.earlier

    def passes(result, p: float) -> bool:
        return p < level and result["verdict"]["deflated_sharpe"] > minimum

    def from_gross(results):
        adjusted = inference.holm([r["gross_test"]["p_one_sided"] for r in results], strategies_k)
        for result, p in zip(results, adjusted):
            result["verdict"].update(holm_p=p, approved=passes(result, p) and result["net"]["annual_excess"] > 0)

    def two_conditions(results):
        for r in results:
            r["verdict"]["approved"] = passes(r, r["verdict"]["holm_p"])

    def old_holm_papers(results):
        """Holm over the m tests alone, times the two final results there have been."""
        for key, name in (("test", "effect_p"), ("tradable", "tradable_p")):
            adjusted = inference.holm([r["after_sample"][key]["p_one_sided"] for r in results])
            for r, p in zip(results, adjusted):
                r["verdict"][name] = min(1.0, 2.0 * p)

    def old_turn_of_month_cost(results):
        spec = protocol["turn_of_month"]
        cost = 200.0 * spec["cost_bps_one_way"] / 1e4 / (spec["days_before"] + spec["days_after"])
        window = results[-1]["after_sample"]
        window["tradable"]["estimate"] = window["test"]["estimate"] - cost

    def either(results):
        for r in results:
            r["verdict"]["approved"] = (r["verdict"]["holm_p"] < level
                                        or r["verdict"]["deflated_sharpe"] > minimum)

    def one_family(results):
        raw = [r["after_sample"][key]["p_one_sided"] for key in ("test", "tradable") for r in results]
        adjusted = inference.holm(raw, papers_k)
        for i, result in enumerate(results):
            result["verdict"].update(effect_p=adjusted[i], tradable_p=adjusted[len(results) + i])

    def before_costs(results):
        for r in results:
            r["verdict"].update(tradable_p=r["verdict"]["effect_p"],
                                survives_costs=r["verdict"]["effect_persists"])

    def cheap_borrow(results):
        for r in results:
            r["expensive_borrow"] = r["net"]

    def one_session_more(results):
        results[0]["sessions"] += 1

    def wider_interval(results):
        results[0]["sharpe_interval"][1] += 0.1

    def month_early():
        changed = copy.deepcopy(protocol)
        sample = changed["paper"][1]["in_sample"]
        sample[0] = shifted_month(sample[0], -1)
        return "papers", papers.replicate(changed, project.panels, True, papers_k)

    def free_trading():
        changed = copy.deepcopy(protocol)
        for spec in changed["paper"]:
            spec["cost_pct_month"] = 0.0
        return "papers", papers.replicate(changed, project.panels, True, papers_k)

    def window_early():
        changed = copy.deepcopy(protocol)
        spec = next(s for s in changed["strategy"] if s["id"] == "moving_average")
        spec["out_of_sample_from"] = shifted_month(spec["out_of_sample_from"], -1)
        return "strategies", evaluate.evaluate(changed, *project.simulated, True, strategies_k)

    def forgetting_earlier_tests(file: str):
        if file == "papers":
            return file, papers.replicate(protocol, project.panels, True, 0)
        return file, evaluate.evaluate(protocol, *project.simulated, True, 0)

    yield "verdict from the gross run", *edit("strategies", from_gross)
    yield "OR instead of AND", *edit("strategies", either)
    yield "one Holm family for both questions", *edit("papers", one_family)
    yield "cost verdict taken before costs", *edit("papers", before_costs)
    yield "expensive borrow not applied", *edit("strategies", cheap_borrow)
    yield "one session too many", *edit("strategies", one_session_more)
    yield "interval off by 0.1", *edit("strategies", wider_interval)
    yield "paper sample starts a month early", *month_early()
    yield "tradable version without cost", *free_trading()
    yield "strategy window starts a month early", *window_early()
    yield "paper verdicts without earlier tests", *forgetting_earlier_tests("papers")
    yield "strategy verdicts without earlier tests", *forgetting_earlier_tests("strategies")
    yield "approval without a positive return", *edit("strategies", two_conditions)
    yield "old Holm for papers", *edit("papers", old_holm_papers)
    yield "old turn-of-month cost", *edit("papers", old_turn_of_month_cost)


@needs_binary
def test_the_comparison_can_fail(first, second):
    cases = [(first, *case) for case in mutations(first)]
    # Under the first project's extreme threshold every power is too close to 0 to tell apart.
    cases.append((second, "power before costs", *power_before_costs(second)))
    for project, name, file, wrong in cases:
        assert wrong != project.expected[file], f"{name}: changes nothing"
        assert not compare.compare_results(project.results, {file: wrong}), f"{name}: not detected"
    assert len(cases) >= 10


@needs_binary
@pytest.mark.skipif(not os.environ.get("RESEARCH_PANELS"), reason="set RESEARCH_PANELS to use real data")
def test_real_in_sample_files_agree(tmp_path):
    """Never --final here: the later results are sealed."""
    panels = Path(os.environ["RESEARCH_PANELS"]).resolve()
    research = tmp_path / "data" / "research"
    research.mkdir(parents=True)
    (research / "panels").symlink_to(panels)
    (research / "manifest.json").symlink_to(panels.parent / "manifest.json")
    (tmp_path / "config").symlink_to(ROOT / "config")
    for command in ("papers", "strategies"):
        quant(tmp_path, command)
    quant(tmp_path, "series", str(tmp_path / "series.json"))
    simulated = compare.simulate_all(PROTOCOL, panels)
    names = ["papers_in_sample", "strategies_in_sample"]
    assert compare.compare_results(research / "results",
                                   compare.expected_results(PROTOCOL, panels, names, simulated=simulated))
    assert compare.compare_series(tmp_path / "series.json", compare.expected_series(PROTOCOL, panels, simulated))
