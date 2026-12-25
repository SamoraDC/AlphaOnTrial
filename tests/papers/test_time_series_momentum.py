"""Costs, positions, bonds and the two tests of who trades with the trend, on made-up markets whose answers are known."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "time-series-momentum"
spec = importlib.util.spec_from_file_location("time_series_momentum", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)


def months(number, first="1986-01-31"):
    return pd.date_range(first, periods=number, freq="ME")


def test_a_random_walk_turns_as_often_as_the_costs_assume():
    returns = np.random.default_rng(1).standard_normal(400_000)
    trend = np.sign(np.convolve(returns, np.ones(12), "valid"))
    assert np.mean(trend[1:] != trend[:-1]) == pytest.approx(code.chance_of_a_turn(), abs=0.003)


def test_costs_by_hand():
    kind = {"one_way": [0.6, 0.2, 0.1], "rolls_per_year": 12, "contracts": 1, "volatility": [20.0, 40.0]}
    design = {"periods_end": ["1992-12", "2002-12"], "resized": 0.1, "calm": 1.2, **{name: kind for name in code.CLASSES}}
    found = code.monthly_costs(design, pd.DatetimeIndex(["1992-12-31", "1993-01-31", "2002-12-31", "2003-01-31"]))
    traded = 1.2 * 1.5 * (2 * code.chance_of_a_turn() + 0.1 + 2.0)  # positions of 200% and 100%, larger in calm months
    assert found["TSMOM"].to_numpy() == pytest.approx(traded * np.array([0.006, 0.002, 0.002, 0.001]))


def test_a_report_counts_only_once_it_is_public_and_the_groups_add_up_to_zero():
    row = {"open_interest_all": 100, "code": "A", "noncomm_positions_long_all": 50, "noncomm_positions_short_all": 10,
           "comm_positions_long_all": 30, "comm_positions_short_all": 75, "nonrept_positions_long_all": 20, "nonrept_positions_short_all": 15}
    late = {**row, "noncomm_positions_long_all": 90, "comm_positions_long_all": 0, "nonrept_positions_long_all": 10}
    table = pd.DataFrame([{**row, "report_date_as_yyyy_mm_dd": "2001-01-23"}, {**late, "report_date_as_yyyy_mm_dd": "2001-01-30"}])
    found = code.shares(table, months(3, "2001-01-31"), 7)
    assert found["Speculators"]["A"].iloc[:2].tolist() == [0.4, 0.8]  # the report of 30 January belongs to February
    assert found["Speculators"]["A"].isna().iloc[2]  # and says nothing about March
    assert sum(found.values())["A"].iloc[:2].abs().max() < 1e-12


def test_a_bond_on_a_flat_and_quiet_curve_earns_its_yield():
    yields = pd.DataFrame(6.0, months(5), range(1, 31))
    found = code.bond_returns(yields, code.BONDS, pd.Series(0.002, yields.index))
    assert found.iloc[1:].to_numpy() == pytest.approx(np.exp(0.005) - 1.002)


def test_a_bond_loses_its_duration_when_yields_rise():
    yields = pd.DataFrame(6.0, months(2), range(1, 31))
    yields.iloc[1] += 0.01
    found = code.bond_returns(yields, {"x": 7}, pd.Series(0.0, yields.index))["x"].iloc[1]
    assert found == pytest.approx(0.005 - 0.0001 * 7, abs=3e-5)


def test_unfinished_months_and_quarters_are_left_out():
    days = pd.bdate_range("2001-01-01", "2001-05-15")
    assert code.last_of_month(pd.DataFrame({"x": 1.0}, days)).index[-1] == pd.Timestamp("2001-04-30")
    table = code.quarters(pd.DataFrame({"x": 0.1}, months(5, "2001-01-31")))
    assert table.index.tolist() == [pd.Timestamp("2001-03-31")] and table["x"].iloc[0] == pytest.approx(1.1**3 - 1)


def market(seed, number=276, contracts=12, slope=0.0, feedback=0.5):
    """Prices and positions; speculators buy what rose, and next month's price answers to their yearly change by ``slope``."""
    rng, index = np.random.default_rng(seed), months(number + 24)
    returns, position = np.zeros((number + 24, contracts)), np.zeros((number + 24, contracts))
    common, own = 0.02 * rng.standard_normal(number + 24), 0.03 * rng.standard_normal((number + 24, contracts))
    for t in range(1, number + 24):
        moved = position[t - 1] - position[t - 13] if t >= 13 else 0.0
        returns[t] = common[t] + own[t] + slope * moved
        position[t] = 0.9 * position[t - 1] + feedback * returns[t] + 0.05 * rng.standard_normal(contracts)
    return pd.DataFrame(position, index).diff(12), pd.DataFrame(returns, index)


def all_dates(effect):
    return effect.estimate(np.ones(len(effect.dates), bool))


def test_the_slope_is_found_and_not_invented():
    found = [all_dates(code.next_month_slope("", *market(seed, slope=0.05), 4)).estimate for seed in range(40)]
    assert np.mean(found) == pytest.approx(0.5, abs=0.05)  # percent per ten points
    alarms = [abs(t.t) > 1.0 and (t.interval()[0] > 0 or t.interval()[1] < 0)
              for t in (all_dates(code.next_month_slope("", *market(seed), 4)) for seed in range(120))]
    assert np.mean(alarms) < 0.10


def test_positions_that_ignore_prices_are_not_said_to_follow_them():
    def follows(seed, feedback):
        change, returns = market(seed, feedback=feedback)
        return code.stats.mean_test(code.in_direction(change, code.year_of(returns), 4).to_numpy())

    assert all(follows(seed, 0.5).interval()[0] > 0 for seed in range(5))
    alarms = [low > 0 or high < 0 for low, high in (follows(seed, 0.0).interval() for seed in range(120))]
    assert np.mean(alarms) < 0.11


def test_the_file_of_the_paper_ends_where_the_update_begins(monkeypatch):
    study = Study(FOLDER)
    index = pd.date_range("2009-11-30", periods=4, freq="ME")
    files = {"old": pd.DataFrame({"MOM^CM": 1.0}, index), "new": pd.DataFrame({"MOMLS_VME_COM": 2.0}, index)}
    monkeypatch.setattr(code, "workbook", lambda file: files[file])
    monkeypatch.setattr(study, "visible", lambda table: table)
    assert code.spliced(study, (("old",), ("new",)))["MOM^CM"].tolist() == [1.0, 1.0, 2.0, 2.0]
