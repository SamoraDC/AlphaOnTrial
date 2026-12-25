"""The estimators and the tables of the study, on made-up returns whose premiums and movements are known."""

import importlib.util
import json
import re
import shutil
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm

from paperlab import library
from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "value-and-size"
spec = importlib.util.spec_from_file_location("value_and_size", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)

SLOPES = np.array([[1.0, 1.2, -0.4], [1.1, 0.0, 0.7], [0.9, -0.2, 0.3]])  # market, size, value
OWN = np.array([1.5, 2.0, 1.0])  # standard deviation of what no factor explains


def made_up_factors(rng, n):
    """Percent per month; size and value earn 0.1 and 0.5 beyond the market."""
    market = 0.4 + 4.0 * rng.standard_normal(n)
    size = 0.1 + 0.2 * market + 2.0 * rng.standard_normal(n)
    value = 0.5 - 0.3 * market + 2.5 * rng.standard_normal(n)
    return np.column_stack([market, size, value])


def made_up_returns(rng, factors, intercept=0.0):
    return intercept + factors @ SLOPES.T + OWN * rng.standard_normal((len(factors), 3))


def coverage(test, truth, runs=2000, n=300):
    """Share of 95% intervals with the truth inside, and the error reported over the error seen (known to 1.6%)."""
    found = []
    for seed in range(runs):
        rng = np.random.default_rng(seed)
        x = made_up_factors(rng, n)
        found.append(test(made_up_returns(rng, x), x))
    inside = np.mean([t.interval()[0] < truth < t.interval()[1] for t in found])
    estimates = np.array([t.estimate for t in found])
    assert estimates.mean() == pytest.approx(truth, abs=4 * estimates.std() / np.sqrt(runs))
    return inside, np.mean([t.std_error for t in found]) / estimates.std()


def test_the_explained_premium_is_slopes_times_premiums_beyond_the_market():
    weights = np.array([-1.0, 1.0, 0.0])
    slopes = weights @ SLOPES
    truth = slopes[1] * 0.1 + slopes[2] * 0.5  # an intercept of the portfolio itself would drop out
    inside, ratio = coverage(lambda y, x: code.explained_premium(y @ weights + 0.3, x[:, :1], x), truth)
    assert inside == pytest.approx(0.94, abs=0.02) and ratio == pytest.approx(0.98, abs=0.05)


def test_the_explained_premium_is_the_difference_of_two_intercepts():
    rng = np.random.default_rng(1)
    x = made_up_factors(rng, 200)
    y = made_up_returns(rng, x)[:, 0]
    found = code.explained_premium(y, x[:, :1], x)
    one, other = (sm.OLS(y, sm.add_constant(z)).fit().params for z in (x[:, :1], x))
    assert found.estimate == pytest.approx(one[0] - other[0], abs=1e-12)
    beyond_the_market = [sm.OLS(x[:, k], sm.add_constant(x[:, :1])).fit().params[0] for k in (1, 2)]
    assert found.estimate == pytest.approx(other[2:] @ beyond_the_market, abs=1e-12), "slopes times premiums"


def test_the_shared_movement_is_the_rise_of_the_r2():
    residual_size, residual_value = 2.0**2, 2.5**2
    extra = SLOPES[:, 1] ** 2 * residual_size + SLOPES[:, 2] ** 2 * residual_value
    market = (SLOPES[:, 0] + 0.2 * SLOPES[:, 1] - 0.3 * SLOPES[:, 2]) ** 2 * 4.0**2
    truth = 100.0 * (extra / (market + extra + OWN**2)).mean()
    inside, ratio = coverage(lambda y, x: code.shared_movement(y, x[:, :1], x), truth)
    assert 0.94 < inside < 0.99 and 0.95 < ratio < 1.15, "the shared test of a ratio is a little too careful here"


def test_r2_agrees_with_statsmodels():
    rng = np.random.default_rng(2)
    x = made_up_factors(rng, 90)
    y = made_up_returns(rng, x)
    one, other = (np.mean([sm.OLS(column, sm.add_constant(z)).fit().rsquared_adj for column in y.T]) for z in (x[:, :1], x))
    assert code.r2(y, x) == pytest.approx(other, abs=1e-12)
    assert code.shared_movement(y, x[:, :1], x).estimate == pytest.approx(100.0 * (other - one), abs=1e-10)


def test_the_joint_test_rejects_a_true_model_five_times_in_a_hundred():
    p = []
    for seed in range(2000):
        rng = np.random.default_rng(seed)
        x = made_up_factors(rng, 60)
        p.append(code.all_intercepts_zero(made_up_returns(rng, x), x)[1])
    assert np.mean(np.array(p) < 0.05) == pytest.approx(0.05, abs=0.015)
    assert np.mean(np.array(p) < 0.5) == pytest.approx(0.5, abs=0.035)


def test_the_joint_test_measures_what_the_portfolios_add_to_the_best_mix_of_the_factors():
    """The reading of Gibbons, Ross and Shanken: squared Sharpe ratios with and without the portfolios."""
    rng = np.random.default_rng(3)
    x = made_up_factors(rng, 120)
    y = made_up_returns(rng, x, intercept=0.2)

    def best(z):
        return z.mean(axis=0) @ np.linalg.solve(np.cov(z.T, bias=True), z.mean(axis=0))

    gain = (best(np.column_stack([x, y])) - best(x)) / (1.0 + best(x))
    assert code.all_intercepts_zero(y, x)[0] == pytest.approx(gain * (120 - 3 - 3) / 3, rel=1e-9)


def test_losses_are_counted_from_the_last_peak():
    returns = pd.Series([0.10, -0.20, 0.10, 0.20, 0.05, -0.50, 0.10], index=pd.date_range("2000-01-31", periods=7, freq="ME"))
    table = code.losses(returns).set_index("Months below the last peak")
    assert list(table.index) == ["2000-06 to the end of the data", "2000-02 to 2000-03"]
    assert table["Loss %"].to_numpy() == pytest.approx([-50.0, -20.0]) and list(table["Number"]) == [2, 2]
    assert list(table["Lowest"]) == ["2000-06", "2000-02"]
    first_month = pd.Series([-0.1, 0.3], index=returns.index[:2])
    assert code.losses(first_month)["Loss %"].iloc[0] == pytest.approx(-10.0), "the start counts as a peak"


# ------------------------------------------------ the whole study on made-up files


def made_up_library(folder: Path, monkeypatch, later=0.0):
    """Files like those of the library, 1951 to 2026; ``later`` is added to every return after 1991."""
    rng = np.random.default_rng(4)
    dates = pd.date_range("1951-07-31", "2026-10-31", freq="ME")
    six = pd.DataFrame(0.01 + 0.04 * rng.standard_normal((len(dates), 1)) + 0.01 * rng.standard_normal((len(dates), 6)),
                       index=dates, columns=list(code.GROUPS))
    early = dates <= pd.Timestamp("1991-12-31")
    six.loc[early, ["SMALL HiBM", "BIG HiBM"]] += 0.004
    six.loc[~early] += later * np.arange(1, 7)
    small, big = six.iloc[:, :3].mean(axis=1), six.iloc[:, 3:].mean(axis=1)
    factors = pd.DataFrame({"Mkt-RF": six.mean(axis=1) - 0.003, "SMB": small - big,
                            "HML": (six["SMALL HiBM"] + six["BIG HiBM"] - six["SMALL LoBM"] - six["BIG LoBM"]) / 2, "RF": 0.003})
    stocks = pd.DataFrame({f"P{i}": six.iloc[:, i % 6] + 0.01 * rng.standard_normal(len(dates)) for i in range(25)})
    by_yield = pd.DataFrame({"Hi 20": six["BIG HiBM"], "Lo 20": six["BIG LoBM"]}) + 0.01 * rng.standard_normal((len(dates), 2))
    files = {"F-F_Research_Data_Factors": factors, "6_Portfolios_2x3": six, "25_Portfolios_5x5": stocks,
             "Portfolios_Formed_on_E-P": by_yield}
    counts = pd.DataFrame(np.arange(1, 7) * np.ones((len(dates), 1)), index=dates, columns=six.columns)
    counts.loc[~early] += later
    monkeypatch.setattr(library, "french", lambda name, weighting="value": files[name])
    monkeypatch.setattr(library, "french_tables",
                        lambda name: [("Number of Firms in Portfolios", counts), ("Average Market Cap", counts)])

    def old_file(address):
        """Text with blanks or with commas, and a yearly table below that must not be read."""
        comma = "CSV" in address
        rows = [[f"{d:%Y%m}", *(f"{100 * v:.6f}" for v in row)] for d, row in zip(dates, factors.to_numpy())]
        lines = ["This file was made up", ",Mkt-RF,SMB,HML,RF" if comma else "   Mkt-RF  SMB  HML  RF"]
        lines += [(",   " if comma else "   ").join(row) for row in rows] + ["", "Annual Factors", "1990   1.0   2.0   3.0   4.0"]
        file = folder / f"{abs(hash(address))}.zip"
        with zipfile.ZipFile(file, "w") as archive:
            archive.writestr("file.txt", "\r\n".join(lines))
        return file

    return factors, old_file


def copy_of_the_study(folder: Path, monkeypatch, later=0.0):
    """The study in another folder, reading the made-up files."""
    folder.mkdir(parents=True)
    for name in ("study.toml", "replicate.py"):
        shutil.copy(FOLDER / name, folder / name)
    factors, old_file = made_up_library(folder.parent, monkeypatch, later)
    monkeypatch.setattr("paperlab.sources.fetch", old_file)
    return Study(folder), factors


def test_a_sealed_study_does_not_depend_on_anything_after_the_sample(tmp_path, monkeypatch):
    seen = []
    for name, later in (("one", 0.0), ("other", 0.07)):
        study, _ = copy_of_the_study(tmp_path / name / "value-and-size", monkeypatch, later)
        assert study.sealed
        assert all(set(effect["windows"]) == {"in_sample"} for effect in study.run()["effects"].values())
        seen.append({file.name: file.read_text() for file in (study.path / "results").iterdir()})
        assert not [text for text in seen[-1].values() if re.search(r"\b(199[2-9]|20\d\d)-\d\d\b", text)], "a later month"
    assert seen[0] == seen[1] and len(seen[0]) == 6


def test_an_open_study_fills_every_window_and_table(tmp_path, monkeypatch):
    study, factors = copy_of_the_study(tmp_path / "value-and-size", monkeypatch)
    (study.path / "results").mkdir()
    opening = {"design_commit": "0" * 7, "design_sha256": study.design_sha256, "opened": "2026-12-24"}
    (study.path / "results" / "openings.json").write_text(json.dumps([opening]))
    assert not study.sealed
    results = study.run()
    later = {"in_sample", "before_sample", "after_sample", "until_publication", "after_publication"}
    for name, effect in results["effects"].items():
        short_window = {"until_publication"} if name in ("shared_movement", "earnings_yield_explained") else set()
        assert set(effect["windows"]) == later - short_window, name  # 14 months are too few for the regressions
    value = results["effects"]["value"]["windows"]
    assert value["in_sample"]["estimate"] - value["in_sample"]["net"]["estimate"] == pytest.approx(study.design["costs"]["value_pct_month"])
    assert value["in_sample"]["estimate"] == pytest.approx(100 * factors["HML"]["1963-07":"1991-12"].mean())
    for window in later:
        two = sum(results["effects"][side]["windows"][window]["estimate"] for side in ("value_side", "growth_side"))
        assert two == pytest.approx(value[window]["estimate"], abs=1e-9)

    tables = {file.stem: pd.read_csv(file) for file in (study.path / "results").glob("*.csv")}
    assert set(tables) == {"editions", "parts", "pricing", "companies", "losses"}
    data = tables["editions"].set_index("Data")
    lowest, highest = (next(row for name, row in data.iterrows() if name.startswith(f"{word} of 22")) for word in ("Lowest", "Highest"))
    for row in (lowest, highest):  # every made-up edition holds the same months
        assert np.allclose(row.astype(float), data.loc["Used here"].astype(float), atol=1e-4)
    parts = tables["parts"].set_index("Premium")
    january = factors["HML"][factors.index.month == 1]
    assert parts.loc["Value, January", "After the sample %"] == pytest.approx(100 * january["1992":].mean(), rel=1e-4)
    halves = parts.loc[["Value, small companies", "Value, big companies"], "Sample %"].mean()
    assert halves == pytest.approx(value["in_sample"]["estimate"], rel=1e-4)
    assert parts.loc["Size, worst tenth of market months", "After the sample %"] is not None
    assert {"Sample, p of no error", "After the sample, p of no error", "After the sample, average error %"} <= set(tables["pricing"])
    assert tables["companies"].filter(like="Share").sum().to_numpy() == pytest.approx([100.0, 100.0], abs=1e-3)
    assert list(tables["companies"].filter(like="Companies")) == ["Companies, 1991-12", "Companies, 2026-10"]
