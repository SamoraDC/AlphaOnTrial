"""The estimators and the whole run of the study, on made-up prices whose momentum is known."""

import importlib.util
import json
import math
import shutil
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import requests

from paperlab import sources, stats
from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "bitcoin-momentum"
spec = importlib.util.spec_from_file_location("bitcoin_momentum", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)


# ------------------------------------------------------------------ estimators


def forecastable(rng, weeks=500, slope=0.2, noise=0.1):
    """Returns with a known slope on the week before, and the same returns one and two weeks earlier."""
    r = np.zeros(weeks + 200)
    for t in range(1, len(r)):
        r[t] = slope * r[t - 1] + noise * rng.standard_normal()
    r = r[200:]
    return r[2:], r[1:-1], np.abs(r[1:-1] - r[:-2])


def test_the_slope_without_costs_is_the_regression():
    y, x, _ = forecastable(np.random.default_rng(1))
    theirs = stats.regression(y, x)[1]
    assert code.slope(y, x) == pytest.approx(theirs, rel=1e-9)
    assert code.slope_after_costs(y, x, np.zeros(len(y))) == pytest.approx(theirs, rel=0.01)


def test_costs_are_those_of_an_account_that_holds_the_position():
    y, x, traded = forecastable(np.random.default_rng(2))
    hold, cash = x - x.mean(), 0.0
    for position, following, trade in zip(hold, y, traded):
        cash += position * following - 0.01 * trade
    assert code.slope_after_costs(y, x, 0.01 * traded).estimate == pytest.approx(cash / np.sum(hold**2), rel=1e-12)


def test_the_interval_of_the_slope_after_costs_covers_the_truth():
    rng, slope, noise, cost, inside = np.random.default_rng(3), 0.2, 0.1, 0.01, 0
    deviation = noise / math.sqrt(1 - slope**2)
    truth = slope - cost * math.sqrt(4 * (1 - slope) / math.pi) / deviation  # the change is normal with variance 2(1-b)d^2
    for _ in range(300):
        y, x, traded = forecastable(rng, slope=slope, noise=noise)
        low, high = code.slope_after_costs(y, x, cost * traded).interval()
        inside += low < truth < high
    assert 0.90 < inside / 300 < 0.98


def test_the_interval_is_right_when_costs_are_the_only_risk():
    rng, inside = np.random.default_rng(8), 0
    for _ in range(300):
        r = rng.standard_normal(501)
        low, high = code.slope_after_costs(np.zeros(500), r[1:], np.abs(np.diff(r))).interval()
        inside += low < -2.0 / math.sqrt(math.pi) < high  # minus the average change of a normal return with variance 1
    assert 0.90 < inside / 300 < 1.0, "the larger of two errors is used, here a little too large"


def test_averaging_slopes_keeps_their_common_error():
    y, x, _ = forecastable(np.random.default_rng(4))
    assert code.slope(y, x, x, x) == pytest.approx(code.slope(y, x), rel=1e-9)


def test_the_interval_of_an_average_of_different_slopes_covers_the_truth():
    """If each week keeps the share b of the week before, the slopes two to four weeks later are b^2, b^3 and b^4."""
    rng, b, inside = np.random.default_rng(9), 0.5, 0
    for _ in range(300):
        r = rng.standard_normal(700)
        for t in range(1, 700):
            r[t] += b * r[t - 1]
        r = r[200:]
        average = code.slope(r[4:], *(r[4 - k:-k] for k in (2, 3, 4)))
        assert average.estimate == pytest.approx(np.mean([code.slope(r[4:], r[4 - k:-k]).estimate for k in (2, 3, 4)]))
        low, high = average.interval()
        inside += low < (b**2 + b**3 + b**4) / 3 < high
    assert 0.90 < inside / 300 < 0.98


def test_attention_counts_in_standard_deviations():
    rng = np.random.default_rng(10)
    x = 1e5 * rng.standard_normal(300) + 7.0
    y = 0.02 * x / 1e5 + 0.05 * rng.standard_normal(300)
    ours, plain = code.per_deviation(y, x), stats.regression(y, x)[1]
    assert ours.estimate == pytest.approx(100.0 * plain.estimate * x.std()) and ours.t == pytest.approx(plain.t)


def test_wild_weeks_that_come_together_raise_no_false_alarm():
    """Bitcoin's first years: a tenth of the weeks is five times as wild as the rest, and nothing can be forecast."""
    rng, wild, alarms = np.random.default_rng(11), np.r_[np.full(40, 5.0), np.ones(345)], np.zeros(3)
    for _ in range(400):
        r = wild * rng.standard_normal(385)
        y, x = r[1:], r[:-1]
        held = (x > 1).astype(int) - (x < -1).astype(int)
        for k, test in enumerate((code.slope(y, x), code.above_average(y, code.fifths(x) == 4), code.long_minus_short(y, held))):
            low, high = test.interval()
            alarms[k] += low > 0 or high < 0
    assert (alarms / 400 < 0.07).all()


def test_groups_are_compared_as_plain_averages():
    rng = np.random.default_rng(5)
    held = rng.integers(-1, 2, 400)
    y = 0.5 * held + rng.standard_normal(400) * (1 + (held > 0))
    assert code.above_average(y, held > 0).estimate == pytest.approx(y[held > 0].mean() - y.mean())
    gap = code.long_minus_short(y, held)
    assert gap.estimate == pytest.approx(y[held > 0].mean() - y[held < 0].mean())
    welch = math.sqrt(sum(y[held == side].var(ddof=1) / (held == side).sum() for side in (1, -1)))
    assert gap.std_error > 0.97 * welch, "never below the error of two separate groups"
    few = np.arange(400) < 5
    assert code.above_average(y, few) is None and code.long_minus_short(y, np.where(few, 1, -1)) is None, "five weeks say nothing"


def test_the_interval_of_one_side_covers_the_truth():
    """A group against all weeks, which contain the group."""
    rng, inside = np.random.default_rng(6), 0
    for _ in range(300):
        group = rng.random(400) < 0.2
        y = 2.0 * group + rng.standard_normal(400) * (1 + 2 * group)
        low, high = code.above_average(y, group).interval()
        inside += low < 2.0 * 0.8 < high  # 2 minus the average of all weeks, 0.4
    assert 0.90 < inside / 300 < 0.99


# ------------------------------------------------------------------------ weeks


def test_weeks_end_on_sunday_and_gains_are_those_of_a_ledger():
    """100 coins bought at 1. In the second week the price is 2, ten coins change hands and five new ones are mined."""
    days = pd.DataFrame(index=pd.date_range("2024-01-01", "2024-01-17"))  # Monday to a Wednesday
    second = days.index >= "2024-01-08"
    days["PriceUSD"] = np.where(second, 2.0, 1.0)
    coins, ledger = np.where(second, 105.0, 100.0), np.where(second, 90 * 1.0 + 10 * 2.0 + 5 * 2.0, 100.0)
    days["CapMrktCurUSD"] = coins * days["PriceUSD"]
    days["CapMVRVCur"] = days["CapMrktCurUSD"] / ledger
    days["IssTotUSD"] = np.where(days.index == "2024-01-08", 5 * 2.0, 0.0)
    days["FlowInExNtv"] = 1.0
    weeks = code.by_week(days)
    assert list(weeks.index.strftime("%Y-%m-%d")) == ["2024-01-07", "2024-01-14"], "the third week is not over"
    assert weeks["return"].iloc[1] == pytest.approx(1.0)
    assert weeks["gains"].iloc[1] == pytest.approx(10 * (2 - 1) / 100)


def test_coins_sent_to_exchanges_are_compared_with_the_four_weeks_before():
    days = pd.DataFrame(1.0, index=pd.date_range("2024-01-01", "2024-02-04"), columns=code.COIN)
    days.loc["2024-01-29":, "FlowInExNtv"] = 1.5
    days.loc["2024-01-01", "FlowInExNtv"] = None
    assert code.by_week(days)["sent"].isna().all(), "a normal needs four whole weeks"
    days.loc["2024-01-01", "FlowInExNtv"] = 1.0
    assert code.by_week(days)["sent"].iloc[-1] == pytest.approx(0.5)


def test_attention_is_known_before_the_week_it_forecasts():
    days = pd.Series(1.0, index=pd.date_range("2024-01-01", "2024-02-18"))
    days["2024-02-05":"2024-02-11"] = 3.0  # the sixth week
    unusual = code.unusual_attention(days)
    assert unusual["2024-02-11"] == 0.0 and unusual["2024-02-18"] == 2.0
    one_day_lost = code.unusual_attention(days.drop(pd.Timestamp("2024-01-24")))
    pd.testing.assert_series_equal(one_day_lost, unusual)
    assert code.unusual_attention(days[:"2024-02-15"]).index[-1] == pd.Timestamp("2024-02-18")
    assert np.isnan(code.unusual_attention(days["2024-01-03":])["2024-02-11"]), "the first week has five days"


def test_wikimedia_is_asked_again_after_the_time_it_names(monkeypatch):
    answers, slept = [429, 429, 200], []

    def busy(url):
        status = answers.pop(0)
        if status != 200:
            raise requests.HTTPError(response=SimpleNamespace(status_code=status, headers={"retry-after": "14"}))
        return Path("file")

    monkeypatch.setattr(code, "fetch", busy)
    monkeypatch.setattr(code.time, "sleep", slept.append)
    assert code.patient_fetch("address") == Path("file") and slept == [15.0, 15.0]


# ----------------------------------------------------------------- the whole run


def made_up_files(folder: Path, later_level: float = 1.0) -> dict:
    """Answers of both services. Daily returns follow the total of the week before until May 2018 and nothing after it."""
    rng, days = np.random.default_rng(7), pd.date_range("2011-01-01", code.LAST_DAY)
    sunday, this_week, returns = 0.0, 0.0, np.zeros(len(days))
    before = np.asarray(days <= "2018-05-31")
    for t, day in enumerate(days):
        strength = 0.4 if before[t] else 0.0
        returns[t] = strength * sunday / 7 + 0.03 * rng.standard_normal()
        this_week += returns[t]
        if day.day_of_week == 6:
            sunday, this_week = this_week, 0.0
    price = 100.0 * np.exp(np.cumsum(returns)) * np.where(before, 1.0, later_level)
    coin = [{"asset": "btc", "time": f"{d:%Y-%m-%d}T00:00:00.000000000Z", "PriceUSD": str(p), "CapMrktCurUSD": str(1e6 * p),
             "CapMVRVCur": str(p / 100.0), "IssTotUSD": "0", "FlowInExNtv": None if d < pd.Timestamp("2011-04-24") else "5"}
            for d, p in zip(days, price)]
    since = days[days >= "2015-07-01"]
    views = [{"timestamp": f"{d:%Y%m%d}00", "views": int(v)} for d, v in zip(since, rng.integers(9_000, 11_000, len(since)))]
    out = {}
    for name, content in ((code.COIN_METRICS, {"data": coin}), (code.WIKIPEDIA, {"items": views})):
        out[name] = folder / f"{len(out)}-{later_level}.json"
        out[name].write_text(json.dumps(content))
    return out


def copy_of_the_study(folder: Path, opened: bool) -> Study:
    folder.mkdir()
    for name in ("study.toml", "replicate.py"):
        shutil.copy(FOLDER / name, folder / name)
    if opened:
        opening = {"design_commit": "0" * 40, "design_sha256": Study(folder).design_sha256, "opened": "2026-12-24"}
        (folder / "results").mkdir()
        (folder / "results" / "openings.json").write_text(json.dumps([opening]))
    return Study(folder)


def run(folder: Path, files: dict, monkeypatch, opened: bool) -> tuple:
    monkeypatch.setattr(sources, "fetch", files.__getitem__)
    study = copy_of_the_study(folder, opened)
    return study, study.run(), {f.stem: pd.read_csv(f) for f in (folder / "results").glob("*.csv")}


def test_a_sealed_study_reads_neither_service_after_the_sample(tmp_path, monkeypatch):
    monkeypatch.setattr(code, "fetch", made_up_files(tmp_path).__getitem__)
    study = copy_of_the_study(tmp_path / "sealed", opened=False)
    assert code.coin(study).index[-1] == code.attention(study).index[-1] == pd.Timestamp("2018-05-31")


def test_a_sealed_study_does_not_depend_on_later_prices(tmp_path, monkeypatch):
    first = run(tmp_path / "a", made_up_files(tmp_path), monkeypatch, opened=False)
    second = run(tmp_path / "b", made_up_files(tmp_path, later_level=9.0), monkeypatch, opened=False)
    assert first[1]["effects"] == second[1]["effects"]
    assert {w for e in first[1]["effects"].values() for w in e["windows"]} == {"in_sample"}
    for name, table in first[2].items():
        pd.testing.assert_frame_equal(table, second[2][name])
        assert not [c for c in table if "later" in c.lower() and c not in ("Weeks later", "Days later")]


def test_opening_a_study_does_not_change_its_sample(tmp_path, monkeypatch):
    files = made_up_files(tmp_path)
    closed, opened = (run(tmp_path / name, files, monkeypatch, opened=name == "b") for name in ("a", "b"))
    for name, effect in closed[1]["effects"].items():
        assert effect["windows"]["in_sample"] == opened[1]["effects"][name]["windows"]["in_sample"]
    for name, table in closed[2].items():
        pd.testing.assert_frame_equal(table, opened[2][name][list(table)].iloc[: len(table)])


def test_an_open_study_finds_the_momentum_and_its_end(tmp_path, monkeypatch):
    study, results, tables = run(tmp_path / "open", made_up_files(tmp_path), monkeypatch, opened=True)
    main = results["effects"]["weekly_slope"]
    assert main["windows"]["in_sample"]["estimate"] == pytest.approx(0.4, abs=0.12)
    assert main["windows"]["after_sample"]["estimate"] == pytest.approx(0.0, abs=0.12)
    assert main["verdict"]["after_sample"] == "mostly gone"
    assert results["verdict"]["tradable"] in ("not shown", "no"), "the verdict of the rule with known cut-offs"
    for effect in results["effects"].values():
        assert {"in_sample", "after_sample", "until_publication", "after_publication"} == set(effect["windows"])
        assert effect["windows"]["after_sample"]["from"] == "2018-06-03" and effect["windows"]["after_sample"]["to"] == code.LAST_DAY
    assert {"That week % later", "Next week % later", "Gains taken % later", "Extra coins sent % later"} <= set(tables["groups"])
    assert {"Slope later", "t later"} <= set(tables["weeks_later"]) and {"Ours % later"} <= set(tables["attention_later"])
    assert tables["weekdays"].loc[0, "Slope later"] == tables["weeks_later"].loc[0, "Slope later"]
    assert len(tables["periods"]) == 9 and tables["periods"]["Weeks"].iloc[4].startswith("2018-06")
    assert tables["weeks_later"].loc[0, "Slope later"] == pytest.approx(main["windows"]["after_sample"]["estimate"], abs=1e-5)
    later = {name: effect["windows"]["after_sample"]["estimate"] for name, effect in results["effects"].items()}
    gap = {name: tables["groups"][name].iloc[4] - tables["groups"][name].iloc[0] for name in tables["groups"].columns[1:]}
    assert gap["Next week % later"] == pytest.approx(later["after_best_weeks"] + later["after_worst_weeks"], abs=1e-3)
    assert gap["On the line %"] == pytest.approx(tables["weeks_later"].loc[0, "Slope"] * gap["That week %"], abs=1e-3)
    assert later["weeks_two_to_four"] == pytest.approx(tables["weeks_later"]["Slope later"].iloc[1:4].mean(), abs=1e-5)
    assert later["attention"] == pytest.approx(tables["attention_later"].loc[0, "Ours % later"], abs=1e-4)


def test_the_rule_with_known_cutoffs_is_an_account_that_never_looks_ahead(tmp_path, monkeypatch):
    """The same number from a plain loop over the weeks that knows only the past."""
    files = made_up_files(tmp_path)
    _, results, _ = run(tmp_path / "rule", files, monkeypatch, opened=True)
    rows = json.loads(files[code.COIN_METRICS].read_text())["data"]
    price = {pd.Timestamp(r["time"][:10]): float(r["PriceUSD"]) for r in rows}
    sundays = [d for d in price if d.day_of_week == 6]
    returns = {b: price[b] / price[a] - 1.0 for a, b in zip(sundays, sundays[1:])}
    learned = sorted(r for d, r in returns.items() if d.year <= 2012)
    low, high = np.quantile(learned, [0.2, 0.8])
    end = pd.Timestamp("2018-05-31")
    for name, inside in (("in_sample", lambda held: pd.Timestamp("2012-12-31") < held <= end), ("after_sample", lambda held: held > end)):
        earned, position = {1: [], -1: []}, 0  # every account starts and ends in cash
        for decided, held in zip(returns, list(returns)[1:]):
            if not inside(held):
                continue
            wanted = 1 if returns[decided] > high else -1 if returns[decided] < low else 0
            if wanted != position:
                if position:
                    earned[position][-1] -= 0.375
                if wanted:
                    earned[wanted].append(-0.375)
            elif wanted:
                earned[wanted].append(0.0)
            if wanted:
                earned[wanted][-1] += 100.0 * wanted * returns[held]
            position = wanted
        if position:
            earned[position][-1] -= 0.375
        found = results["effects"]["known_cutoffs"]["windows"][name]
        assert found["net"]["estimate"] == pytest.approx(np.mean(earned[1]) + np.mean(earned[-1]), abs=1e-9)
        assert found["details"] == {"best_weeks": len(earned[1]), "worst_weeks": len(earned[-1])}
