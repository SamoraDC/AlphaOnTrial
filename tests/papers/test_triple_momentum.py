"""Orientation, windows, costs and tables of the triple momentum study, on made-up portfolios whose answers are known."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "triple-momentum"
spec = importlib.util.spec_from_file_location("triple_momentum", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)

EARNED = {"RevenueSurprise": 0.4, "EarningsSurprise": 0.6, "Mom6m": 0.8}  # percent a month, best minus worst


def portfolios(first="1973-01", last="2026-10", groups=5, noise=2.0, seed=0) -> pd.DataFrame:
    """Portfolios whose return rises evenly from 01 to the last one; Mom6m begins three months late."""
    rng, months, rows = np.random.default_rng(seed), pd.date_range(first, last, freq="MS") + pd.Timedelta(days=14), []
    for signal, gap in {**EARNED, "SomethingElse": 9.0}.items():
        common = noise * rng.standard_normal(len(months))
        for k in range(groups):
            own = common + gap * k / (groups - 1) + 0.05 * rng.standard_normal(len(months))
            rows.append(pd.DataFrame({"signalname": signal, "port": f"{k + 1:02d}", "date": months, "ret": own}))
        rows.append(pd.DataFrame({"signalname": signal, "port": "LS", "date": months, "ret": 99.0}))
    table = pd.concat(rows, ignore_index=True)
    return table[~((table["signalname"] == "Mom6m") & (table["date"] < pd.Timestamp("1974-04-01")))]


@pytest.fixture
def study(monkeypatch):
    monkeypatch.setattr(code.library, "openap", lambda path: portfolios(groups=5 if "Quintiles" in path else 10, seed=len(path)))
    code.spreads.cache_clear()
    yield Study(FOLDER)
    code.spreads.cache_clear()


def test_best_minus_worst_in_the_months_that_all_three_have(study):
    table = code.spreads(study, "QuintilesEW", study.limits)
    assert list(table.columns) == ["revenue", "earnings", "price"] and table.index[0] == pd.Timestamp("1974-04-30")
    assert np.allclose(100.0 * table.mean(), [0.4, 0.6, 0.8], atol=0.02)
    if study.sealed:
        assert table.index[-1] == pd.Timestamp("2009-12-31")


def test_a_third_in_each_and_the_costs_of_the_same_positions(study):
    found = {effect.id: effect for effect in code.effects(study)}
    masks = study.windows(found["three"].dates)
    first = masks["in_sample"]
    assert found["three"].estimate(first).estimate == pytest.approx(0.6, abs=0.02)
    big = found["by_size"]
    assert big.estimate(first).estimate - big.net(first).estimate == pytest.approx((0.46 + 0.46 + 0.65) / 3.0)


def test_revenue_that_only_rides_on_the_others_adds_nothing():
    rng, months = np.random.default_rng(1), pd.date_range("1974-01-31", periods=432, freq="ME")
    others = pd.DataFrame(0.006 + 0.03 * rng.standard_normal((432, 2)), months, ["earnings", "price"])
    rides = 0.5 * others["earnings"] + 0.2 * others["price"] + 0.001 * rng.standard_normal(432)
    everything = np.ones(432, dtype=bool)
    assert abs(code.beyond(rides, others).estimate(everything).t) < 2.5
    own = code.beyond(rides + 0.003, others).estimate(everything)
    assert own.estimate == pytest.approx(0.3, abs=0.02) and own.t > 10


def test_what_the_numbers_of_the_paper_say():
    published = Study(FOLDER).design["published"]
    sums = code.parts(published).set_index("Signals")
    whole = sums.loc["revenue + earnings + price"]
    assert whole.tolist() == pytest.approx([1.37, 1.44, 1.77])
    assert (sums["Crossed, in the paper %"] <= sums["Single strategies, sum %"]).all()
    pairs = code.together(published).set_index("Strategy, by the other signal")
    assert pairs.loc["price, by earnings", "Difference"] == pytest.approx(0.47)
    assert pairs.loc["price, by revenue", "Difference"] == pytest.approx(0.74)


def test_the_published_average_is_that_of_the_three(study):
    design = study.design
    assert design["effect"][0]["published"] == pytest.approx(sum(design["published"]["alone"].values()) / 3.0)


def test_tables(study):
    found = code.tables(study)
    assert list(found) == ["parts", "together", "versions", "holding", "periods", "apart"]
    assert len(found["versions"]) == 5 and found["holding"].iloc[:, 0].tolist() == [1, 3, 6, 12]
    assert found["periods"]["Years"].iloc[0] == "1974–1979" and found["apart"]["Strategy"].tolist()[:3] == ["revenue", "earnings", "price"]
    assert np.allclose(found["versions"]["Three %"], 0.6, atol=0.03)
    if study.sealed:
        assert not any(name.startswith("Later") for name in found["versions"])


def test_later_years_stand_next_to_those_of_the_paper(study, monkeypatch):
    """On made-up portfolios: opening the study adds columns and leaves the others alone."""
    monkeypatch.setattr(Study, "sealed", True)
    before = code.tables(study)
    code.spreads.cache_clear()
    monkeypatch.setattr(Study, "sealed", False)
    after = code.tables(study)
    for name in ("versions", "holding"):
        pd.testing.assert_frame_equal(before[name], after[name][before[name].columns])
        assert np.allclose(after[name]["Later: Three %"], 0.6, atol=0.03)
    assert after["apart"]["Years"].tolist() == ["of the paper"] * 3 + ["later"] * 3
