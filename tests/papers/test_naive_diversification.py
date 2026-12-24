"""The estimators on made-up returns whose answers are known, and the authors' program against plain linear algebra."""

import importlib.util
import shutil
import zipfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from paperlab import sources, stats
from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "naive-diversification"


def load(name):
    spec = importlib.util.spec_from_file_location(f"naive_diversification_{name}", FOLDER / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


code, program = load("replicate"), load("authors")
ONE_MINUS_TWO = np.array([1.0, -1.0])


def test_the_contrast_is_the_usual_difference_when_no_month_stands_out():
    x = np.random.default_rng(1).standard_normal((400, 2)) * [0.04, 0.06] + 0.01
    ours, usual = code.contrast([x], ONE_MINUS_TWO), stats.sharpe_difference(x[:, 0], x[:, 1])
    assert ours.estimate == pytest.approx(usual.estimate, abs=1e-12)
    assert code.usual([x], ONE_MINUS_TWO).std_error == pytest.approx(usual.std_error, rel=0.01)
    assert 1.0 <= ours.std_error / usual.std_error < 1.5
    assert ours.freedom == usual.freedom == stats.cosine_terms(400)


def test_two_data_sets_are_averaged_month_by_month():
    x = np.random.default_rng(2).standard_normal((300, 2)) + 0.1
    once, twice = code.contrast([x], ONE_MINUS_TWO), code.contrast([x, x], ONE_MINUS_TWO)
    assert twice.estimate == pytest.approx(once.estimate) and twice.std_error == pytest.approx(once.std_error)


def test_one_month_that_carries_everything_leaves_no_certainty():
    x = np.random.default_rng(3).standard_normal((377, 2)) * 0.04 + 0.01
    x[100, 1] = 30.0
    found = code.contrast([x[:, 1:]], np.array([1.0]))
    assert found.freedom == 1.0
    assert code.heaviest(x[:, 1])[0] == 100 and code.heaviest(x[:, 1])[1] > 0.99


def test_the_interval_keeps_its_promise_in_a_made_up_market():
    """Eleven assets, 120 months to learn from: the interval must miss the average answer about once in twenty."""
    rng = np.random.default_rng(4)
    past = rng.standard_normal((497, 1)) * 0.045 + rng.standard_normal((497, 11)) * 0.03 + 0.005
    market = {"Industry": frame(past), "FF-4-factor": frame(past)}
    found = code.false_alarms(market, [np.tile(past[:377, :1], (1, len(code.RULES)))], 120, 200)
    assert (found["Test used here %"].iloc[:4] < 8.0).all()


def frame(values, first="1963-07"):
    index = pd.date_range(first, periods=len(values), freq="ME")
    return pd.DataFrame(np.column_stack([np.zeros(len(values)), values]), index)


def test_the_best_portfolio_in_hindsight_beats_every_other():
    x = np.random.default_rng(5).standard_normal((500, 4)) * 0.05 + [0.0, 0.002, 0.004, 0.006]
    scale = np.sqrt((500 - 4 - 2) / 499)
    best = code.hindsight(x) / scale
    assert best == pytest.approx(np.sqrt(x.mean(axis=0) @ np.linalg.solve(np.cov(x.T), x.mean(axis=0))))
    assert all(best >= code.sharpes(x @ w) for w in np.random.default_rng(6).standard_normal((200, 4)))


def test_the_paper_s_p_value_is_right_when_its_assumptions_hold():
    rng = np.random.default_rng(7)
    z = [code.jobson_korkie(*(rng.standard_normal((2, 300)) + 0.15)) for _ in range(2000)]
    assert abs(np.mean(z)) < 0.08 and np.std(z) == pytest.approx(1.0, abs=0.06)


def test_costs_follow_equation_16():
    study = SimpleNamespace(design={"costs": {"pct_of_trade": 0.5}})
    np.testing.assert_allclose(code.after_costs(study, np.array([0.10]), np.array([0.4])), [1.10 * 0.998 - 1.0])


def test_reading_a_file_of_the_authors():
    found = code.parse("%Date RF A\n19630728\t0.0027\t-0.01 0.02\n19630828\t0.0025\t\t0.03\n")
    assert list(found.index.strftime("%Y-%m-%d")) == ["1963-07-31", "1963-08-31"]
    assert found.iloc[0].tolist() == [0.0027, -0.01, 0.02] and np.isnan(found.iloc[1, 1])


def test_only_february_2000_changes_its_sign():
    index = pd.date_range("2000-01", periods=3, freq="ME")
    tables = {"MKT/SMB/HML": pd.DataFrame(1.0, index, range(4)), "FF-4-factor": pd.DataFrame(1.0, index, range(25))}
    found = code.corrected(tables)
    assert found["MKT/SMB/HML"].iloc[1].tolist() == [1.0, -1.0, -1.0, 1.0]
    assert found["FF-4-factor"].iloc[1].tolist() == [1.0] * 21 + [-1.0, -1.0, 1.0, 1.0]
    assert all((t == 1.0).all().all() for t in tables.values()) and all((f.iloc[[0, 2]] == 1.0).all().all() for f in found.values())


def test_a_program_that_changed_is_not_run():
    with pytest.raises(ValueError, match="nothing to replace"):
        program.patched("x = 1;", "dgu_static.m")


STUDY = Study(FOLDER)
ARCHIVE = sources._file(STUDY.design["authors_code"]["url"])


@pytest.mark.skipif(not ARCHIVE.exists() or not shutil.which("octave-cli"), reason="needs Octave and the authors' archive")
def test_the_authors_program_against_plain_linear_algebra(monkeypatch):
    """Weights from the 120 months before, never from the month held; later months change nothing."""
    monkeypatch.setattr(program, "archive", lambda study: zipfile.ZipFile(ARCHIVE))
    rng = np.random.default_rng(8)
    x = 0.006 + 0.04 * rng.standard_normal((150, 1)) + rng.standard_normal((150, 11)) * 0.03
    table = frame(x)
    table.iloc[:, 0] = 0.003
    found = program.run_program(STUDY, {"Industry": table})
    shorter = program.run_program(STUDY, {"Industry": table.iloc[:-5]})
    pd.testing.assert_frame_equal(found.iloc[:-5], shorter)
    ones = np.ones(11)
    for k in range(30):
        past, held = x[k:k + 120], x[k + 120]
        wanted = np.linalg.solve(np.cov(past.T), past.mean(axis=0))
        least = np.linalg.solve(np.cov(past.T), ones)
        row = found.iloc[k]
        assert row["Industry|excess|1/N"] == pytest.approx(held.mean())
        assert row["Industry|excess|vw"] == pytest.approx(held[-1])
        assert row["Industry|excess|mv"] == pytest.approx(held @ wanted / abs(wanted.sum()))
        assert row["Industry|excess|min"] == pytest.approx(held @ least / least.sum())
