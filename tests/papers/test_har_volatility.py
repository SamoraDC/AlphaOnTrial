"""The models, the measures of accuracy and the tables of the HAR study, on made-up volatility."""

import importlib.util
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.signal import fftconvolve

from paperlab import stats

FILE = Path(__file__).resolve().parents[2] / "papers" / "har-volatility" / "replicate.py"
spec = importlib.util.spec_from_file_location("har_volatility", FILE)
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)

DAY, WEEK, MONTH = 0.35, 0.35, 0.24  # weights of the made-up world


def histories(paths, days, noise=0.25, seed=1, level=np.exp):
    """Volatility whose logarithm follows the HAR model; one row per history."""
    rng = np.random.default_rng(seed)
    weights = code.steps(np.array([[0.0, DAY, WEEK, MONTH]]))[0]
    past, out = np.zeros((paths, 22)), np.empty((paths, days + 500))
    for t in range(days + 500):
        out[:, t] = past @ weights + noise * rng.standard_normal(paths)
        past = np.column_stack([out[:, t], past[:, :-1]])
    return level(out[:, 500:] + 2.5)


def dated(values, start="1996-01-02"):
    return pd.Series(values, index=pd.bdate_range(start, periods=len(values)))


# ------------------------------------------------------------------------ data


def text(rows):
    return "\n".join(["SPY", "84398", "A FUND", "3", "20000103", "20000105"] + [" ".join(map(str, r)) for r in rows])


def row(day, trades, five):
    return [84398, day, trades, 1, 0.01, five, 0.1, 0.1, 1, 0.01, 0.1, 0.1]


def test_a_file_of_the_risk_lab_is_read_like_its_own_chart():
    rows = [row(20000103, 0.2, 0.21), row(20000104, 0.0, 0.15), row(20000105, 0.3, 7.0), [84398, 20000106]]
    five, trades = code.parse_risk_lab(text(rows)), code.parse_risk_lab(text(rows), code.ALL_TRADES)
    assert five.tolist() == pytest.approx([21.0, 15.0, 300.0]), "percent per year, never above 300"
    assert list(trades.index.strftime("%Y%m%d")) == ["20000103", "20000105"], "a zero is a missing day"
    with pytest.raises(ValueError):
        code.parse_risk_lab(text([row(20000104, 0.2, 0.2), row(20000103, 0.2, 0.2)]))


# ---------------------------------------------------------------------- models


def test_the_three_averages():
    x = np.arange(1.0, 31.0)
    day, week, month = code.averages(x)[25]
    assert (day, week, month) == (26.0, 24.0, 15.5)
    assert np.isnan(code.averages(x)[20, 2]) and not np.isnan(code.averages(x)[21]).any()


def test_the_moving_regression_is_least_squares_on_the_last_known_pairs():
    rng = np.random.default_rng(3)
    x, y = rng.standard_normal((400, 2)), rng.standard_normal(400)
    fit = code.moving_regression(x, y, 100)
    assert np.isnan(fit[:100]).all()
    for t in (100, 257, 399):
        pairs = np.arange(t - 100, t)
        by_hand = np.linalg.lstsq(np.column_stack([np.ones(100), x[pairs]]), y[pairs + 1], rcond=None)[0]
        assert fit[t] == pytest.approx(by_hand)


def test_the_model_is_an_autoregression_with_three_steps():
    weights = code.steps(np.array([[1.0, 0.4, 0.3, 0.2]]))[0]
    past = np.random.default_rng(4).uniform(5, 30, 22)
    assert weights @ past == pytest.approx(0.4 * past[0] + 0.3 * past[:5].mean() + 0.2 * past.mean())
    assert weights.sum() == pytest.approx(0.9) and len(np.unique(weights.round(12))) == 3


def test_forecasts_come_close_to_the_true_expectation():
    """In a HAR world the fitted model must say what the average of many futures says."""
    x = histories(1, 41000, noise=1.0, seed=5, level=lambda v: v + 20.0)[0]
    code_window, code.WINDOW = code.WINDOW, 40000
    try:
        said = code.har(x, 20)[-1]
    finally:
        code.WINDOW = code_window
    weights = code.steps(np.array([[0.0, DAY, WEEK, MONTH]]))[0]
    mean, past, truth = 22.5, x[-22:][::-1], []
    for _ in range(20):
        truth.append(mean + weights @ (past - mean))
        past = np.r_[truth[-1], past[:-1]]
    assert said == pytest.approx(np.array(truth), abs=0.15)


def test_no_forecast_uses_a_later_day():
    x = dated(histories(1, 1400, seed=6)[0])
    changed = x.copy()
    changed.iloc[1301:] *= 3.0
    before, after = code.forecasts(x, 0.45), code.forecasts(changed, 0.45)
    for name in before:
        assert np.array_equal(before[name][:1301], after[name][:1301], equal_nan=True), name
        assert not np.isnan(before[name][1021:]).any(), name


def test_a_forecast_stays_inside_the_range_of_its_window():
    x = dated(np.r_[histories(1, 1100, seed=7)[0], 1.5 ** np.arange(1, 13) * 12.0, np.full(30, 12.0)])
    low, high = x.rolling(code.WINDOW).min().to_numpy(), x.rolling(code.WINDOW).max().to_numpy()
    for name, said in code.forecasts(x, 0.45).items():
        known = ~np.isnan(said).any(axis=1)
        assert (said[known].max(axis=1) <= high[known]).all() and (said[known].min(axis=1) >= low[known]).all(), name


def test_the_memory_of_a_long_memory_series_is_found():
    rng = np.random.default_rng(8)
    d, lags = 0.4, 20000
    weights = np.cumprod(np.r_[1.0, (np.arange(lags) + d) / np.arange(1, lags + 1)])  # (1 - L)^(-d)
    found = [code.memory(fftconvolve(rng.standard_normal(2 * lags), weights)[lags : 2 * lags]) for _ in range(12)]
    assert np.mean(found) == pytest.approx(d, abs=0.05)
    assert abs(np.mean([code.memory(rng.standard_normal(4000)) for _ in range(12)])) < 0.08


def test_the_long_memory_model_at_its_two_ends():
    """Without memory it is the short autoregression; with d = 1 it is an autoregression of the changes."""
    x = histories(1, 1600, seed=9)[0]
    short = code.autoregression(x, code.ARFIMA_ORDER, 20, code.ARFIMA_WINDOW)
    assert code.arfima(x, 0.0, 20)[-1] == pytest.approx(short[-1])
    changes = code.autoregression(np.r_[x[0], np.diff(x)], code.ARFIMA_ORDER, 20, code.ARFIMA_WINDOW)
    assert code.arfima(x, 1.0, 20)[-1] == pytest.approx(x[-1] + np.cumsum(changes[-1]))


def test_the_long_memory_model_wins_in_its_own_world():
    rng = np.random.default_rng(10)
    weights = np.cumprod(np.r_[1.0, (np.arange(6000) + 0.45) / np.arange(1, 6001)])
    x = dated(np.convolve(rng.standard_normal(12000), weights)[6000:12000] + 30.0)
    own = code.race(x, code.forecasts(x, 0.45), code.TWO_WEEKS)
    everything = np.ones(len(own.dates), bool)
    assert code.relative_error(own, "ARFIMA", "HAR", everything).estimate < 101
    assert code.saved(own, "HAR", "AR(1)", everything).estimate > 5


# ------------------------------------------------------------------- judgement


def test_a_race_compares_the_average_of_the_right_days():
    x = dated(np.arange(100.0))
    perfect = np.column_stack([np.arange(100.0) + k for k in range(1, 21)])
    own = code.race(x, {"HAR": perfect}, code.TWO_WEEKS)
    assert own.outcome == pytest.approx(own.said["HAR"]) and own.outcome[0] == 15.0, "days 10 to 20 after day 0"
    assert own.dates[0] == x.index[20] and own.dates[-1] == x.index[-1]


def test_the_measures_of_accuracy():
    rng = np.random.default_rng(11)
    y = rng.standard_normal(3000)
    said = {"HAR": y + rng.standard_normal(3000), "AR(1)": y + 2.0 * rng.standard_normal(3000)}
    own = code.Race(pd.bdate_range("2000-01-03", periods=3000), y, said)
    mask = np.arange(3000) < 2500
    assert code.explained(own, "HAR", mask).estimate == pytest.approx(100 * np.corrcoef(y[mask], said["HAR"][mask])[0, 1] ** 2)
    ratio = np.abs(y - said["HAR"])[mask].mean() / np.abs(y - said["AR(1)"])[mask].mean()
    assert code.saved(own, "HAR", "AR(1)", mask).estimate == pytest.approx(100 * (1 - ratio)) == pytest.approx(50, abs=3)
    assert code.relative_error(own, "AR(1)", "HAR", mask).estimate == pytest.approx(100 / ratio)


@pytest.mark.parametrize("measure, truth", [(lambda own, all_: code.explained(own, "HAR", all_), 50.0),
                                            (lambda own, all_: code.saved(own, "HAR", "AR(1)", all_), 50.0)])
def test_intervals_cover_the_truth_when_days_are_unrelated(measure, truth):
    """They are then wider than needed, the price of quarters; with related days they are about right."""
    rng, inside, everything = np.random.default_rng(12), 0, np.ones(2000, bool)
    for _ in range(200):
        y = rng.standard_normal(2000)
        said = {"HAR": y + rng.standard_normal(2000), "AR(1)": y + 2.0 * rng.standard_normal(2000)}
        low, high = measure(code.Race(pd.bdate_range("2000-01-03", periods=2000), y, said), everything).interval()
        inside += low <= truth <= high
    assert inside >= 190


def test_an_unchanged_world_is_seldom_called_changed():
    """
    Two windows as long as those of the study, in histories where nothing happens at the border.

    With 600 histories made from the real sample, 3% were called smaller; tests on single days gave 12% to 15%.
    """
    called, clear = {"explained": 0, "saved": 0}, 0
    for path in histories(60, 1022 + 1893 + 4828, seed=14):
        x = dated(path)
        models = code.forecasts(x)
        for name, span, measure in (("explained", code.TOMORROW, lambda own, m: code.explained(own, "HAR", m)),
                                    ("saved", code.TWO_WEEKS, lambda own, m: code.saved(own, "HAR", "AR(1)", m))):
            own = code.race(x, models, span)
            before = np.asarray(own.dates <= x.index[1022 + 1893])
            called[name] += stats.p_one_sided(stats.difference(measure(own, before), measure(own, ~before))) < 0.05
        clear += measure(own, ~before).interval()[0] > 0
    assert max(called.values()) <= 6, "3 of 60 are expected"
    assert clear >= 55, "a saving that is there is found in a window as long as the later one"


# ------------------------------------------------------------ the whole study


def test_the_design_quotes_the_same_table_as_the_code():
    design = {e["id"]: e for e in tomllib.loads(FILE.with_name("study.toml").read_text(encoding="utf-8"))["effect"]}
    (short, _), (har, _) = (code.PUBLISHED["Days 10 to 20"][m] for m in ("AR(1)", "HAR"))
    assert design["explained_tomorrow"]["published"] == code.PUBLISHED["Tomorrow"]["HAR"][1]
    assert design["saved_in_stocks"]["published"] == pytest.approx(100 * (1 - har / short), abs=0.05)


class MadeUpStudy:
    """Stocks from 1996, bonds and franc from 2008, as in the real files."""

    sample = (pd.Timestamp("1990-01-01"), pd.Timestamp("2007-07-31 23:59:59"))

    def __init__(self, monkeypatch, sealed):
        self.sealed = sealed
        stocks, bonds, franc = histories(3, 7700, seed=15)
        stocks = dated(stocks)
        others = {code.BONDS: dated(bonds[:3000], "2011-09-01"), code.FRANC: dated(franc[:3800], "2008-09-22")}
        monkeypatch.setattr(code, "risk_lab", lambda study, ticker, column=5: self.visible(others.get(ticker, stocks)))
        monkeypatch.setattr(code, "pit_futures", lambda study: self.visible(stocks)["1997-04-08":])

    def visible(self, data):
        return data[data.index <= self.sample[1]] if self.sealed else data


def test_an_open_study_speaks_of_both_periods(monkeypatch):
    study = MadeUpStudy(monkeypatch, sealed=False)
    effects = {e.id: e for e in code.effects(study)}
    for name, effect in effects.items():
        later = np.asarray(effect.dates > study.sample[1])
        test = effect.estimate(later)
        assert test.std_error > 0 and test.n >= 24, name
        assert (effect.dates[0] > study.sample[1]) == (name in ("saved_in_bonds", "saved_in_the_franc")), name
    tables = code.tables(study)
    assert set(tables) == {"accuracy", "horizons", "series", "years", "memory", "markets"}
    ours = ["Ours, in sample", "After the sample"]
    assert list(tables["accuracy"]["Numbers"]) == ["Paper", *ours] * 3 + ours
    assert tables["horizons"].shape == (4, 10) and tables["horizons"].isna().sum().sum() == 3, "the paper has no days 1 to 10"
    assert len(tables["series"]) == 8 and len(tables["years"]) == 6 and len(tables["markets"]) == 8
    assert not any(t.isna().any().any() for name, t in tables.items() if name != "horizons")


def test_a_sealed_study_shows_only_the_sample(monkeypatch):
    study = MadeUpStudy(monkeypatch, sealed=True)
    effects = {e.id: e for e in code.effects(study)}
    assert len(effects["saved_in_bonds"].dates) == 0 == len(effects["saved_in_the_franc"].dates)
    assert max(e.dates[-1] for e in effects.values() if len(e.dates)) <= study.sample[1]
    tables = code.tables(study)
    assert "markets" not in tables
    assert "After the sample" not in set(tables["accuracy"]["Numbers"]) | set(tables["series"]["Numbers"])
    assert tables["horizons"].shape == (4, 7)


def test_the_forecast_forgets_no_faster_than_the_floor_and_no_slower_than_the_ceiling(monkeypatch):
    """The theorem of Har.lean, in numbers."""
    table = code.memory_table(MadeUpStudy(monkeypatch, sealed=True)).set_index("Days ahead")
    left = table["Three averages %"]
    assert (left >= table["Floor %"] - 1e-9).all() and (left <= table["Ceiling %"] + 1e-9).all()
    assert (table["Yesterday alone %"] < left).loc[5:].all()
