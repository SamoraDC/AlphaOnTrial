"""The bet, the days it is held and the whole study, on made-up markets whose answers are known."""

import importlib.util
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab import library
from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "short-term-reversal"
spec = importlib.util.spec_from_file_location("short_term_reversal", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)

END = pd.Timestamp("1987-12-31")
TENTHS = [f"{k:02d}" for k in range(1, 11)]
STEPS = np.linspace(-0.5, 0.5, 10)  # losers of the month before stand last, as in the files of Chen and Zimmermann


def test_only_the_chosen_trading_days_are_held():
    days = pd.bdate_range("2000-01-03", "2000-02-29")
    daily = pd.DataFrame({"01": 0.01, "10": -0.02}, days)
    january, february = 21, 21
    whole, share = code.held(daily)
    np.testing.assert_allclose(whole["01"], [1.01**january - 1, 1.01**february - 1])
    assert (share == 1.0).all()
    later, share = code.held(daily, first=2)
    np.testing.assert_allclose(later["10"], [0.98 ** (january - 1) - 1, 0.98 ** (february - 1) - 1])
    np.testing.assert_allclose(share, [20 / 21, 20 / 21])
    np.testing.assert_allclose(code.held(daily, 1, 1)[0]["01"], 0.01)


def test_the_days_of_a_month_multiply_to_the_month():
    days = pd.bdate_range("2000-01-03", "2000-06-30")
    daily = pd.DataFrame(0.02 * np.random.default_rng(1).standard_normal((len(days), 2)), days)
    parts = [1.0 + code.held(daily, *part)[0] for name, part in code.DAYS.items() if name != "Whole month"]
    np.testing.assert_allclose(np.prod([p.to_numpy() for p in parts], axis=0), 1.0 + code.held(daily)[0])


def test_the_average_stock_counts_companies_and_skips_empty_portfolios():
    returns = pd.DataFrame([[0.10, 0.40], [0.10, np.nan]])
    np.testing.assert_allclose(code.average_stock(returns, pd.DataFrame([[3, 1], [3, 1]])), [0.175, 0.10])


def test_the_estimate_is_what_the_market_does_not_explain():
    months = pd.date_range("1950-01-31", periods=400, freq="ME")
    rng = np.random.default_rng(2)
    market = pd.Series(0.01 + 0.05 * rng.standard_normal(400), months)
    found = code.intercept(0.02 + 0.3 * market + 0.01 * rng.standard_normal(400), market)
    assert found.estimate == pytest.approx(2.0, abs=0.15) and found.t > 20


# ------------------------------------------------- the whole study on made-up files


def made_up_library(monkeypatch, folder, poison=False):
    """Losers beat winners by 2 percent a month beyond the market in the sample and by 0.5 later; ``poison`` spoils later rows."""
    rng = np.random.default_rng(3)
    months, days = pd.date_range("1926-07-31", "2026-10-31", freq="ME"), pd.bdate_range("1926-07-01", "2026-10-30")
    rate, market = 0.002, pd.Series(0.006 + 0.05 * rng.standard_normal(len(months)), months)
    alpha = pd.Series(np.where(months <= END, 0.02, 0.005), months)

    def spoil(frame):
        frame = frame.copy()
        if poison:
            frame.loc[frame.index > END] = 1e6
        return frame

    def sort(names, steps, scale=1.0):
        """Alpha times the step, beta one plus a tenth of it, and a little noise."""
        table = rate + np.outer(alpha * scale, steps) + np.outer(market, 1.0 + 0.1 * steps)
        return pd.DataFrame(table + 1e-4 * rng.standard_normal(table.shape), months, names)

    names = ["Lo PRIOR", *[f"PRIOR {k}" for k in range(2, 10)], "Hi PRIOR"]
    sizes = [f"{size} {k}" for size in range(5) for k in range(5)]
    files = {(code.TENTHS, "equal"): sort(names, -STEPS), (code.TENTHS, "value"): sort(names, -STEPS, 0.5),
             (code.BY_SIZE, "equal"): sort(sizes, np.tile(-np.linspace(-0.5, 0.5, 5), 5)),
             (code.BY_SIZE, "value"): sort(sizes, np.tile(-np.linspace(-0.5, 0.5, 5), 5)),
             ("F-F_Research_Data_Factors", "value"): pd.DataFrame({"Mkt-RF": market, "RF": rate}),
             ("F-F_Research_Data_Factors_daily", "value"):
                 pd.DataFrame({"Mkt-RF": 0.01 * rng.standard_normal(len(days))}, days)}
    count = pd.DataFrame(100.0, months, names)

    def signals(path):
        parts = [spoil(sort(TENTHS, STEPS) * 100.0).rename_axis("date").reset_index()
                 .melt("date", var_name="port", value_name="ret").assign(signalname=name, Nlong=100)
                 for name in ("STreversal", "MomSeasonShort")]
        return pd.concat(parts)

    daily = pd.DataFrame(np.outer(alpha.reindex(days + code.MONTH_END).to_numpy() / 21, STEPS)
                         + 0.01 * rng.standard_normal((len(days), 1)), days, TENTHS)
    columns = pd.date_range("1926-07-31", "2017-12-31", freq="ME")
    cost = pd.concat([spoil(pd.DataFrame({"ret": value, "cost": 1.0}, columns)).rename_axis("date").reset_index()
                      .assign(signalname="Mom1m", port=port) for port, value in (("1", 0.0), ("10", 3.0))])
    file = folder / "costs.parquet"
    folder.mkdir(parents=True, exist_ok=True)
    cost.to_parquet(file)
    monkeypatch.setattr(library, "french", lambda name, weighting="value": spoil(files[name, weighting]))
    monkeypatch.setattr(library, "french_tables", lambda name: [
        ("Number of Firms in Portfolios", count if name == code.TENTHS else pd.DataFrame(20.0, months, sizes))])
    monkeypatch.setattr(library, "openap", signals)
    return spoil(daily), file


def run(tmp_path, monkeypatch, opened, poison=False):
    daily, costs = made_up_library(monkeypatch, tmp_path / "files", poison)
    folder = tmp_path / "papers" / "short-term-reversal"
    (folder / "results").mkdir(parents=True)
    for name in ("study.toml", "replicate.py", "reduce.py"):
        shutil.copy(FOLDER / name, folder)
    if opened:
        record = {"design_commit": "0" * 40, "design_sha256": Study(folder).design_sha256, "opened": "2000-01-01"}
        (folder / "results" / "openings.json").write_text(json.dumps([record]))
    study, load = Study(folder), Study.module

    def module(self, name):
        found = load(self, name)
        if name == "replicate":
            found.cached, found.fetch = (lambda *a, **k: daily), (lambda url: costs)
        return found

    monkeypatch.setattr(Study, "module", module)
    results = study.run()
    monkeypatch.setattr(Study, "module", load)
    return results["effects"], {f.stem: pd.read_csv(f) for f in (folder / "results").glob("*.csv")}


def test_a_sealed_study_never_depends_on_later_months(tmp_path, monkeypatch):
    seen = []
    for poison in (False, True):
        effects, tables = run(tmp_path / str(poison), monkeypatch, opened=False, poison=poison)
        assert all(list(effect["windows"]) == ["in_sample"] for effect in effects.values())
        assert not any(column.startswith(("Later", "1988", "2001")) for table in tables.values() for column in table)
        seen.append((json.dumps(effects, sort_keys=True), {name: table.to_csv() for name, table in tables.items()}))
    assert seen[0] == seen[1]


def test_an_open_study_finds_what_was_put_in(tmp_path, monkeypatch):
    effects, tables = run(tmp_path, monkeypatch, opened=True)
    for name, inside, later in (("reversal", 2.0, 0.5), ("losers_side", 1.0, 0.25), ("winners_side", 1.0, 0.25),
                                ("weighted_by_size", 1.0, 0.25), ("same_month_last_year", 2.0, 0.5)):
        windows = effects[name]["windows"]
        assert windows["in_sample"]["estimate"] == pytest.approx(inside, abs=0.01), name
        assert windows["after_sample"]["estimate"] == pytest.approx(later, abs=0.01), name
    traded = effects["weighted_by_size"]["windows"]["after_sample"]
    assert traded["net"]["estimate"] == pytest.approx(traded["estimate"] - 1.65, abs=1e-4)
    skipped = effects["one_day_later"]["windows"]
    assert skipped["in_sample"]["from"] == "1963-01-31" and "before_sample" not in skipped
    assert skipped["in_sample"]["estimate"] == pytest.approx(2.0 * 20 / 21, abs=0.2)
    costs = tables["costs"].set_index("Years")
    assert list(costs.loc["Later", ["earned %", "cost %", "left %"]]) == [3.0, 2.0, 1.0]
    assert {"Later %", "1988–2000 %", "2001–2026 %"} <= set(tables["constructions"])
