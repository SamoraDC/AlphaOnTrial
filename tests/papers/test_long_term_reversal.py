"""The tables, the assumed cost and the whole study on made-up markets whose answers are known."""

import importlib.util
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats as distributions

from paperlab import library
from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "long-term-reversal"
spec = importlib.util.spec_from_file_location("long_term_reversal", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)

END = pd.Timestamp("1980-12-31")
STEPS = np.linspace(0.5, -0.5, 10)  # losers stand first, as in the files of Kenneth French


def test_the_average_stock_counts_companies_and_keeps_empty_months_missing():
    returns = pd.DataFrame([[0.10, 0.40], [0.10, np.nan], [np.nan, np.nan]])
    np.testing.assert_allclose(code.average_stock(returns, pd.DataFrame([[3, 1]] * 3)), [0.175, 0.10, np.nan])


def test_the_formula_of_the_paper_is_the_two_sample_test_with_equal_variances():
    rng = np.random.default_rng(1)
    losers, winners = 20.0 + 30.0 * rng.standard_normal(16), -5.0 + 10.0 * rng.standard_normal(16)
    assert code.pooled_t(losers, winners) == pytest.approx(distributions.ttest_ind(losers, winners).statistic)


def test_turnover_falls_with_the_square_root_of_the_months_of_the_sort():
    """The assumption behind the cost: the sort on 48 months against that on 11 months, on returns without memory."""
    returns = np.random.default_rng(2).standard_normal((400, 1500))
    total = np.vstack([np.zeros(1500), returns.cumsum(axis=0)])

    def replaced(months):
        past = total[months:] - total[:-months]
        top = past >= np.quantile(past, 0.9, axis=1, keepdims=True)
        return (top[1:] & ~top[:-1]).sum() / top[1:].sum()

    assert replaced(48) / replaced(11) == pytest.approx(np.sqrt(11 / 48), rel=0.08)


# ------------------------------------------------- the whole study on made-up files


def made_up_library(monkeypatch, folder, poison):
    """Losers beat winners by 12 percent in January and 1 percent in other months of the sample, by a quarter of it later."""
    rng = np.random.default_rng(3)
    months = pd.date_range("1926-07-31", "2026-10-31", freq="ME")
    gap = np.where(months.month == 1, 0.12, 0.01) * np.where(months <= END, 1.0, 0.25)
    market = 0.05 * rng.standard_normal(len(months))

    def spoil(frame):
        frame = frame.copy()
        if poison:
            frame.loc[frame.index > END] = 1e6
        return frame

    def sort(names, steps, scale=1.0):
        table = market[:, None] + np.outer(gap * scale, steps) + 1e-4 * rng.standard_normal((len(months), len(steps)))
        return spoil(pd.DataFrame(table, months, names))

    names = ["Lo PRIOR", *[f"PRIOR {k}" for k in range(2, 10)], "Hi PRIOR"]
    files = {(code.TENTHS, "equal"): sort(names, STEPS), (code.TENTHS, "value"): sort(names, STEPS, 0.5),
             (code.BY_SIZE, "equal"): sort([f"{s} {k}" for s in range(5) for k in range(5)], np.tile(np.linspace(0.5, -0.5, 5), 5)),
             ("F-F_Research_Data_Factors", "value"): spoil(pd.DataFrame(
                 {"Mkt-RF": market, **{n: 0.03 * rng.standard_normal(len(months)) for n in ("SMB", "HML")}}, months))}
    fifths = sort(["01", "02", "03", "04", "05"], np.linspace(-0.5, 0.5, 5)) * 100.0
    signals = fifths.rename_axis("date").reset_index().melt("date", var_name="port", value_name="ret").assign(signalname="LRreversal")
    cost = pd.concat([spoil(pd.DataFrame({"ret": value, "cost": 0.1}, months[:1098])).rename_axis("date").reset_index()
                      .assign(signalname="Mom36m", port=port) for port, value in (("01", 0.0), ("10", 3.0))])
    folder.mkdir(parents=True, exist_ok=True)
    cost.to_parquet(folder / "costs.parquet")
    monkeypatch.setattr(library, "french", lambda name, weighting="value": files[name, weighting])
    monkeypatch.setattr(library, "french_tables", lambda name: [("Number of Firms in Portfolios", spoil(pd.DataFrame(100.0, months, names)))])
    monkeypatch.setattr(library, "openap", lambda path: signals)
    return folder / "costs.parquet"


def run(tmp_path, monkeypatch, opened, poison=False):
    costs = made_up_library(monkeypatch, tmp_path / "files", poison)
    folder = tmp_path / "papers" / "long-term-reversal"
    (folder / "results").mkdir(parents=True)
    for name in ("study.toml", "replicate.py"):
        shutil.copy(FOLDER / name, folder)
    if opened:
        record = {"design_commit": "0" * 40, "design_sha256": Study(folder).design_sha256, "opened": "2000-01-01"}
        (folder / "results" / "openings.json").write_text(json.dumps([record]))
    study, load = Study(folder), Study.module

    def module(self, name):
        found = load(self, name)
        found.fetch = lambda url: costs
        return found

    with monkeypatch.context() as patched:
        patched.setattr(Study, "module", module)
        results = study.run()
    return results["effects"], {f.stem: pd.read_csv(f) for f in (folder / "results").glob("*.csv")}


def test_a_sealed_study_never_depends_on_later_months(tmp_path, monkeypatch):
    seen = []
    for poison in (False, True):
        effects, tables = run(tmp_path / str(poison), monkeypatch, opened=False, poison=poison)
        assert all(list(effect["windows"]) == ["in_sample"] for effect in effects.values())
        assert not any(column.startswith("Later") for table in tables.values() for column in table)
        seen.append((json.dumps(effects, sort_keys=True), {name: table.to_csv() for name, table in tables.items()}))
    assert seen[0] == seen[1]


def test_an_open_study_finds_what_was_put_in(tmp_path, monkeypatch):
    effects, tables = run(tmp_path, monkeypatch, opened=True)
    average = (12.0 + 11 * 1.0) / 12  # percent per month
    for name, inside in (("losers_minus_winners", average), ("january_losers", 6.0), ("outside_january", 1.0),
                         ("losers_side", average / 2), ("winners_side", average / 2), ("weighted_by_size", average / 2)):
        windows = effects[name]["windows"]
        assert windows["in_sample"]["estimate"] == pytest.approx(inside, abs=0.01), name
        assert windows["after_sample"]["estimate"] == pytest.approx(inside / 4, abs=0.02), name
    traded = effects["weighted_by_size"]["windows"]["in_sample"]
    assert traded["net"]["estimate"] == pytest.approx(traded["estimate"] - 0.31, abs=1e-4)
    test = tables["paper_test"].set_index("Returns")
    assert test.loc["Ours, sample", "Difference %"] == pytest.approx(36 * average, abs=0.1)
    assert list(test["Test periods"]) == [16, 16, 15] and list(test["Periods above zero"][1:]) == [16, 15]
    seasons = tables["seasons"].set_index(["Side", "Months"])
    assert seasons.loc[("Average stock against the winners", "October to December"), "Sample %"] == pytest.approx(0.5, abs=0.01)
    assert list(tables["costs"]["Earned %"]) == [3.0, 3.0] and list(tables["costs"]["Cost %"]) == pytest.approx([0.2, 0.2])
    paper = tables["constructions"].iloc[0]
    assert (paper["Sample, January %"] * 3 + paper["Sample, other months %"] * 33) == pytest.approx(24.6, abs=1e-3)
