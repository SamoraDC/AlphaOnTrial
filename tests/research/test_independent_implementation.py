"""
Tests of the independent Python implementation on small synthetic data.

The last test compares it with the Rust series and runs only when QUANT_BIN (the
compiled binary) and RESEARCH_PANELS (the panel folder) are set.
"""

import os
import subprocess
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.research import compare, inference, papers, simulator, strategies

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = tomllib.loads((ROOT / "config" / "research" / "protocol.toml").read_text())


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

    cash = 1.0 + 1.0 * (0.001 - 0.005 / 365)
    long_value, short_value = 0.5 * 1.10, -0.5 * 0.80  # the orders drift overnight
    cash -= long_value + short_value
    cash -= long_value * 0.0005 + abs(short_value) * 0.0010  # default and country costs
    long_value, short_value = long_value * 1.02, short_value * 1.05
    first = cash + long_value + short_value

    years = 2 / 365
    free = cash - abs(short_value)
    cash += free * (0.002 - 0.005 * years) - abs(short_value) * 0.01 * years
    second = cash + long_value * 1.01 * 0.99 + short_value * 1.03 * 1.02

    assert run.first_fill == 1
    np.testing.assert_allclose(run.returns, [0.0, first - 1.0, second / first - 1.0], rtol=0, atol=1e-15)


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


def test_borrowed_cash_pays_the_margin_spread_and_stress_doubles_it():
    costs = simulator.build_costs(PROTOCOL, ["SPY", "EWA"], "stressed")
    np.testing.assert_allclose(costs.one_way, [0.0010, 0.0020])
    np.testing.assert_allclose(costs.borrow, [0.01, 0.02])
    paid = simulator.carry(-0.5, np.zeros(2), 0.001, 1 / 365, costs)
    assert paid == pytest.approx(-0.5 * (0.001 + 0.05 / 365), abs=1e-18)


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


def test_holm_and_newey_west_lag():
    assert inference.holm([0.04, None, 0.01, 0.03]) == pytest.approx([0.06, None, 0.03, 0.06])
    assert inference.newey_west_lag(100) == 4


@pytest.mark.skipif(not (os.environ.get("QUANT_BIN") and os.environ.get("RESEARCH_PANELS")),
                    reason="set QUANT_BIN and RESEARCH_PANELS to compare with Rust")
def test_agrees_with_rust(tmp_path: Path):
    panels = Path(os.environ["RESEARCH_PANELS"]).resolve()
    (tmp_path / "data" / "research").mkdir(parents=True)
    (tmp_path / "data" / "research" / "panels").symlink_to(panels)
    # The binary checks the panels against the manifest written next to them.
    manifest = panels.parent / "manifest.json"
    (tmp_path / "data" / "research" / "manifest.json").symlink_to(manifest)
    (tmp_path / "config").symlink_to(ROOT / "config")
    series = tmp_path / "series.json"
    binary = Path(os.environ["QUANT_BIN"]).resolve()
    subprocess.run([str(binary), "--root", str(tmp_path), "series", str(series)],
                   check=True, capture_output=True)
    assert compare.main([str(series), "--panels", str(panels)]) == 0
