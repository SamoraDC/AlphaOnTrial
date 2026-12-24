"""The estimators of the study on made-up data with known answers, and the whole run before and after the opening."""

import importlib.util
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab import stats
from paperlab import study as engine
from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "equity-premium-prediction"
spec = importlib.util.spec_from_file_location("equity_premium_prediction", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)


def years(first, last):
    return pd.date_range(f"{first}-12-31", f"{last}-12-31", freq="YE")


def world(rng, slope=0.0, first=1871, last=2025, persistence=0.8):
    """A predictor that follows its own past and a premium that depends on its value one year before."""
    dates = years(first, last)
    x, y = np.zeros(len(dates)), np.zeros(len(dates))
    for t in range(1, len(dates)):
        x[t] = persistence * x[t - 1] + rng.normal()
        y[t] = 0.05 + slope * x[t - 1] + 0.18 * rng.normal()
    return pd.Series(y, dates), pd.DataFrame({"x": x}, dates)


# ------------------------------------------------------------------- forecasts


def test_forecasts_are_least_squares_on_the_past_and_nothing_else():
    premium, known = world(np.random.default_rng(1), slope=0.05)
    first = pd.Timestamp("1900-12-31")
    f = code.forecast(premium, known, first)
    assert f.index[0] == first and len(f) == 126
    year = pd.Timestamp("1950-12-31")
    past_y, past_x = premium.loc["1872":"1949"].to_numpy(), known["x"].loc["1871":"1948"].to_numpy()
    slope, constant = np.polyfit(past_x, past_y, 1)
    assert f.loc[year, "average"] == pytest.approx(past_y.mean())
    assert f.loc[year, "model"] == pytest.approx(constant + slope * known["x"].loc["1949-12-31"])
    assert f.loc[year, "slope"] == pytest.approx(slope) and f.loc[year, "outcome"] == premium[year]
    premium[premium.index > year] = 99.0
    known[known.index >= year] = -99.0
    pd.testing.assert_frame_equal(code.forecast(premium, known, first).loc[:year], f.loc[:year])


def test_a_real_predictor_wins_and_an_empty_one_loses():
    rng = np.random.default_rng(2)
    gains = {slope: np.mean([code.extra_error(code.errors([code.forecast(*world(rng, slope), pd.Timestamp("1892-12-31"))])).estimate
                             for _ in range(60)]) for slope in (0.0, 0.15)}
    assert gains[0.0] > 0 and gains[0.15] < -2


def test_the_adjusted_fit():
    premium, known = world(np.random.default_rng(3), slope=0.1)
    y, x = premium.iloc[1:101].to_numpy(), known["x"].iloc[:100].to_numpy()
    r2 = np.corrcoef(x, y)[0, 1] ** 2
    assert code.fit(premium, known, premium.index[100]) == pytest.approx(100 * (1 - (1 - r2) * 99 / 98))


def test_the_extra_error_by_hand():
    dates = years(2001, 2004)
    e = code.Errors(dates, np.array([[1.0, np.nan], [9.0, np.nan], [1.0, 4.0], [5.0, 4.0]]),
                    np.array([[4.0, np.nan], [4.0, np.nan], [4.0, 16.0], [4.0, 16.0]]))
    assert code.extra_error(e).estimate == pytest.approx(((2 - 2) + (4 - 2)) / 2)
    assert code.extra_error(e.at(np.array([False, False, True, True]))).estimate == pytest.approx((2 - 3**0.5 + 2) / 2)


def test_few_years_give_no_false_alarms():
    """Twenty and 41 yearly forecasts of 16 predictors, as good as the past average in truth; surprises with fat tails."""
    rng = np.random.default_rng(12)
    for n in (20, 41):
        alarms = 0
        for _ in range(600):
            surprise = rng.standard_t(4, size=n)
            surprise[n // 2 : n // 2 + 2] *= 3.0  # a crisis
            average = np.repeat((surprise + 0.3 * rng.normal(size=n))[:, None] ** 2, 16, axis=1)
            model = (surprise[:, None] + 0.3 * rng.normal(size=(n, 16))) ** 2
            low, high = code.extra_error(code.Errors(years(2001, 2000 + n), average, model)).interval()
            alarms += low > 0 or high < 0
        assert 0.01 < alarms / 600 < 0.075


def test_the_interval_of_the_extra_error_covers_the_truth():
    rng, inside, n = np.random.default_rng(4), 0, 80
    root = np.linalg.cholesky([[1.0, 0.9, 0.5], [0.9, 1.44, 0.6], [0.5, 0.6, 2.25]])
    for _ in range(500):
        average, one, two = (rng.normal(size=(n, 3)) @ root.T).T ** 2
        two[:30] = np.nan  # the second predictor starts late
        e = code.Errors(years(1901, 1980), np.c_[average, np.where(np.isnan(two), np.nan, average)], np.c_[one, two])
        low, high = code.extra_error(e).interval()
        inside += low < (0.2 + 0.5) / 2 < high
    assert inside / 500 > 0.94, "the interval is a little too wide when the two errors really differ, never too narrow"


def test_the_effect_is_the_gap_between_the_two_errors_shown_with_it():
    rng = np.random.default_rng(5)
    f = [code.forecast(*world(rng), pd.Timestamp("1920-12-31")) for _ in range(2)]
    effect = code.error_effect("x", f)
    everything = np.ones(len(effect.dates), bool)
    found = effect.details(everything)
    assert found["error_of_the_model"] - found["error_of_the_average"] == pytest.approx(effect.estimate(everything).estimate)


# ------------------------------------------------------------------- bootstrap


def test_the_fast_statistics_are_those_of_the_forecasts():
    premium, known = world(np.random.default_rng(6), slope=0.05, last=1950)
    first = pd.Timestamp("1892-12-31")
    f = code.forecast(premium, known, first)
    mse = [((f["outcome"] - f[kind]) ** 2) for kind in ("average", "model")]
    late = f.index >= pd.Timestamp("1930-12-31")
    x, y = known["x"].to_numpy()[:-1], premium.to_numpy()[1:]
    fast = code.f_statistics(y[None], x[None], 20, [np.ones(len(f), bool), late])
    assert fast[1][0] == pytest.approx(len(f) * (mse[0].mean() - mse[1].mean()) / mse[1].mean())
    assert fast[2][0] == pytest.approx(late.sum() * (mse[0][late].mean() - mse[1][late].mean()) / mse[1][late].mean())
    r2 = np.corrcoef(x, y)[0, 1] ** 2
    assert fast[0][0] == pytest.approx(r2 / ((1 - r2) / (len(y) - 2)))


def test_bootstrap_p_values_are_even_without_and_small_with_predictability():
    rng = np.random.default_rng(7)
    first, window = pd.Timestamp("1940-12-31"), [(pd.Timestamp("1960-01-01"), code.END)]

    def p(slope):
        premium, known = world(rng, slope, first=1920, last=2000)
        return code.bootstrap(premium, known["x"], first, window, draws=300, seed=1)

    empty = np.array([p(0.0) for _ in range(300)])
    assert np.all(np.abs((empty < 0.1).mean(axis=0) - 0.1) < 0.05) and np.all(np.abs(empty.mean(axis=0) - 0.5) < 0.06)
    assert np.median([p(0.15) for _ in range(20)], axis=0).max() < 0.01
    premium, known = world(rng, first=1920, last=2000)
    assert code.bootstrap(premium, known["x"], first, window, 200, 3) == code.bootstrap(premium, known["x"], first, window, 200, 3)


# --------------------------------------------------------------- market timing


def test_the_utility_gain_and_its_error():
    rng, truth, inside = np.random.default_rng(8), (0.01 - 1.5 * 0.05**2) - (0.004 - 1.5 * 0.02**2), 0
    for _ in range(400):
        a = pd.Series(0.01 + 0.05 * rng.normal(size=300))
        b = pd.Series(0.004 + 0.02 * rng.normal(size=300) * 0.6 + 0.4 * (a - 0.01) * 0.8)
        b = 0.004 + (b - 0.004) * 0.02 / np.hypot(0.012, 0.016)
        gap = stats.mean_test(code.worth(a, 3) - code.worth(b, 3))
        assert gap.estimate == pytest.approx(a.mean() - 1.5 * a.var(ddof=0) - b.mean() + 1.5 * b.var(ddof=0))
        low, high = gap.interval()
        inside += low < truth < high
    assert 0.90 < inside / 400 < 0.98


def test_trades_and_costs():
    up = pd.Series([0.10, -0.05, 0.02])
    assert np.allclose(code.trades(pd.Series([1.0, 1.0, 1.0]), up, up), 0), "a portfolio of stocks alone needs no trade"
    half = pd.Series([0.5, 0.5, 0.5])
    drifted = 0.5 * 1.10 / 1.05
    assert np.allclose(code.trades(half, up, 0.5 * up)[:2], [0, drifted - 0.5])
    timer = code.Timing(up - 0.0, 0.0 * up, pd.DataFrame({"average": [1.0, 1.0, 1.0], "x": half}), 3.0)
    assert (timer.returns("x") - timer.returns("x", 0.01))[1] == pytest.approx(0.01 * (drifted - 0.5))
    assert np.allclose(timer.returns("average", 0.01), timer.returns("average"))


def made_up_months(last="2025-12"):
    """Monthly sheet in which stocks pay more after a high dividend yield."""
    dates = pd.date_range("1920-01-31", pd.Period(last).end_time.normalize(), freq="ME")
    rng, n = np.random.default_rng(9), len(dates)
    noise = lambda level, size: level + size * rng.normal(size=n)  # noqa: E731
    ratio = np.zeros(n)
    for t in range(1, n):
        ratio[t] = 0.98 * ratio[t - 1] + 0.05 * rng.normal()
    safe = np.full(n, 0.003)
    stocks = safe + 0.005 + 0.08 * np.r_[0.0, ratio[:-1]] + 0.045 * rng.normal(size=n)
    price = 100 * np.exp(np.cumsum(np.log1p(stocks) - np.exp(ratio - 3.2) / 12))
    return pd.DataFrame({
        "Index": price, "D12": price * np.exp(ratio - 3.2), "E12": price * np.exp(ratio - 2.6 + 0.1 * rng.normal(size=n)),
        "b/m": noise(0.6, 0.1), "tbl": noise(0.036, 0.005), "AAA": noise(0.05, 0.002), "BAA": noise(0.06, 0.002),
        "lty": noise(0.045, 0.004), "ntis": noise(0.01, 0.02), "Rfree": safe, "infl": noise(0.002, 0.004),
        "ltr": noise(0.004, 0.02), "corpr": noise(0.005, 0.02), "svar": np.abs(noise(0.002, 0.001)), "CRSP_SPvw": stocks,
    }, index=dates)


def made_up_years(last=2025):
    """Annual sheet: the last month of each year, with yearly returns behind the index."""
    dates, rng = years(1871, last), np.random.default_rng(10)
    n = len(dates)
    ratio, premium = np.zeros(n), np.zeros(n)
    for t in range(1, n):
        ratio[t] = 0.85 * ratio[t - 1] + 0.2 * rng.normal()
        premium[t] = 0.05 + 0.15 * ratio[t - 1] + 0.17 * rng.normal()
    price = np.exp(np.cumsum(premium + np.log1p(0.04) - np.log1p(np.exp(ratio - 3.0))))
    noise = lambda level, size: level + size * rng.normal(size=n)  # noqa: E731
    return pd.DataFrame({
        "Index": price, "D12": price * np.exp(ratio - 3.0), "E12": price * np.exp(noise(-2.5, 0.3)), "b/m": noise(0.6, 0.2),
        "tbl": noise(0.04, 0.02), "AAA": noise(0.05, 0.01), "BAA": noise(0.06, 0.01), "lty": noise(0.05, 0.02),
        "ntis": noise(0.02, 0.02), "Rfree": np.full(n, 0.04), "infl": noise(0.03, 0.03), "eqis": noise(0.2, 0.08),
        "ltr": noise(0.05, 0.08), "corpr": noise(0.06, 0.08), "svar": np.abs(noise(0.02, 0.02)), "ik": noise(0.036, 0.003),
    }, index=dates)


def test_the_timer_follows_the_rules_of_the_paper():
    design, table = Study("equity-premium-prediction").design, made_up_months()
    t = code.timing(table, design)
    assert t.weights.index[0] == pd.Timestamp("1947-12-31") and len(t.weights.columns) == 15
    assert t.weights.min().min() >= 0 and t.weights.max().max() <= 1.5
    month = pd.Timestamp("1980-06-30")
    premium = table["CRSP_SPvw"] - table["Rfree"]
    past = premium.loc["1927-12":"1980-05"]
    ratio = np.log(table["D12"] / table["Index"]).loc["1927-11":"1980-05"]
    slope, constant = np.polyfit(ratio[:-1], past, 1)
    variance = premium.loc["1975-06":"1980-05"].var()
    assert t.weights.loc[month, "average"] == pytest.approx(min(past.mean() / (3 * variance), 1.5))
    assert t.weights.loc[month, "d/p"] == pytest.approx(np.clip((constant + slope * ratio.iloc[-1]) / (3 * variance), 0, 1.5))
    changed = table.copy()
    changed.loc[changed.index >= month] *= 1.7
    pd.testing.assert_frame_equal(code.timing(changed, design).weights.loc[:month], t.weights.loc[:month])


def test_a_slope_with_the_wrong_sign_is_not_used():
    design, table = Study("equity-premium-prediction").design, made_up_months()
    table["tbl"] = np.exp(table["D12"] / table["Index"]) - 1  # more bills, more premium: against the theory of the paper
    weights = code.timing(table, design).weights
    assert (weights["tbl"] == weights["average"]).mean() > 0.95 and (weights["d/p"] == weights["average"]).mean() < 0.5


def test_what_the_timer_pays_is_the_gap_in_returns():
    t = code.timing(made_up_months(), Study("equity-premium-prediction").design)
    everything = np.ones(len(t.weights), bool)
    gap = 100 * (t.returns("average") - t.returns("d/p")).mean()
    paid = 100 * (t.paid("d/p", fewer=True) + t.paid("d/p", fewer=False)).mean()
    habits = t.habits("d/p", everything)
    assert paid == pytest.approx(gap) and habits["return_given_up"] == pytest.approx(gap)
    assert habits["return_given_up"] - habits["worth_of_lower_risk"] == pytest.approx(-t.gain("d/p", everything).estimate)
    assert t.gain("d/p", everything).t > 2, "here the signal is real"


# --------------------------------------------------------------- the whole study


@pytest.fixture
def made_up(monkeypatch):
    sheets = {"Annual": made_up_years(), "Monthly": made_up_months()}
    monkeypatch.setattr(code.library, "goyal_welch", lambda sheet="Monthly": sheets[sheet].copy())
    monkeypatch.setattr(code, "original", lambda study, sheet: study.visible(sheets[sheet].loc[:"2005"].copy()))
    monkeypatch.setattr(code, "welch_table", lambda study: pd.DataFrame())

    def build(opened):
        monkeypatch.setattr(engine.Study, "openings", property(
            lambda self: [{"design_commit": "0" * 40, "design_sha256": self.design_sha256, "opened": "2000-01-01"}] if opened else []))
        study = Study("equity-premium-prediction")
        study.design["forecasts"]["draws"] = 100
        return study

    return build


def test_a_sealed_run_shows_nothing_after_the_sample(made_up):
    study = made_up(opened=False)
    effects = code.effects(study)
    assert [e.id for e in effects] == list(study.effects)
    for effect in effects:
        assert effect.dates[-1] == pd.Timestamp("2005-12-31") and list(study._evaluate(effect)["windows"]) == ["in_sample"]
    tables = code.tables(study)
    assert len(tables["predictors"]) == 17 and len(tables["timers"]) == 15 and len(tables["periods"]) == 3
    assert not [c for t in tables.values() for c in t if "after 2005" in c or "later" in c]
    assert sorted(name for names in study.design["kinds"].values() for name in names) == \
        sorted(name for name in study.design["predictors"] if name != "all")


def test_an_opened_run_adds_the_later_years_and_leaves_the_sample_alone(made_up):
    sealed = made_up(opened=False)
    before, tables_before = {e.id: sealed._evaluate(e) for e in code.effects(sealed)}, code.tables(sealed)
    study = made_up(opened=True)
    after, tables = {e.id: study._evaluate(e) for e in code.effects(study)}, code.tables(study)
    for id, effect in after.items():
        assert effect["windows"]["in_sample"] == before[id]["windows"]["in_sample"]
        assert effect["windows"]["after_sample"]["from"][:4] == "2006" and effect["windows"]["after_sample"]["to"] == "2025-12-31"
    main = after[study.main]
    assert main["windows"]["after_sample"]["n"] == 20 and "until_publication" not in main["windows"]
    assert main["verdict"]["after_sample"] == "too few data", "a rule of the repository for fewer than 24 observations"
    assert study.traded == "best_timer" and after["best_timer"]["tradable"] in ("yes", "not shown", "no")
    assert after["best_timer"]["windows"]["after_sample"]["net"]["estimate"] < after["best_timer"]["windows"]["after_sample"]["estimate"]
    for name in ("predictors", "timers", "kinds"):
        old = tables_before[name]
        pd.testing.assert_frame_equal(tables[name][old.columns], old)
        assert any("after 2005" in c for c in tables[name])
    assert list(tables["periods"]["Years"])[-1] == "2006–2025"
    single = tables["predictors"].iloc[:-1]
    assert (single["Adjusted p after 2005"] >= single["p after 2005"]).all()
    whole = tables["predictors"].set_index("Symbol")
    later = whole["after 2005"].drop("all").mean()
    assert later == pytest.approx(main["windows"]["after_sample"]["estimate"])
    parts = tables["timers"].set_index("Symbol").loc["d/p", ["Paid with fewer stocks after 2005", "Paid with more stocks after 2005"]]
    assert parts.sum() == pytest.approx(after["timer_loss"]["windows"]["after_sample"]["details"]["return_given_up"])


def test_the_main_number_is_the_mean_of_the_printed_ones():
    design = Study("equity-premium-prediction").design
    printed = [-about["from_1965"] for name, about in design["predictors"].items() if name != "all"]
    assert len(printed) == 16 and round(np.mean(printed), 2) == design["effect"][0]["published"]


@pytest.mark.skipif(shutil.which("Rscript") is None, reason="needs R")
def test_the_wrapper_gives_a_script_the_helpers_it_expects(tmp_path):
    (tmp_path / "script.R").write_text("""
        d <- read.csv("goyal-welch-a.csv"); fitted <- lm(y ~ x, data=d)
        r <- iaw$residuals(fitted); stopifnot(last(d$yyyy, 1) == 2003); pdf("p.pdf"); plot(1); iaw$pdf.end()
        plotwork <- data.frame(yyyy=d$yyyy, is.meanresid=0, is.xyresid=r, oos.meanresid=1/3, oos.xyresid=2/3)
    """)
    (tmp_path / "goyal-welch-a.csv").write_text("yyyy,x,y\n2001,1,1\n2002,2,3\n2003,3,2\n")
    run = code.subprocess.run(["Rscript", "--vanilla", str(FOLDER / "welch.R"), "script.R", "errors.csv"], cwd=tmp_path,
                              capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    out = pd.read_csv(tmp_path / "errors.csv", index_col="yyyy")
    assert list(out.index) == [2002, 2003] and out["oos.xyresid"].iloc[0] == 2 / 3


# ------------------------------------------------------------- the theorem again


def test_the_formula_proved_in_lean_agrees_with_a_simulation():
    """EquityPremium.expected_gain: squared signal times (squared slope less variance over spread), and the change."""
    rng = np.random.default_rng(11)
    n, slope, sd, change = 25, 0.3, 1.0, -0.8
    x = np.cumsum(rng.normal(size=n + 1)) * 0.5
    spread, signal = ((x[:n] - x[:n].mean()) ** 2).sum(), x[n] - x[:n].mean()
    draws = 400_000
    y = 0.2 + slope * x + sd * rng.normal(size=(draws, n + 1))
    y[:, n] += change
    average = y[:, :n].mean(axis=1)
    fitted = (y[:, :n] @ (x[:n] - x[:n].mean())) / spread
    gain = (y[:, n] - average) ** 2 - (y[:, n] - average - fitted * signal) ** 2
    formula = signal**2 * (slope**2 - sd**2 / spread) + 2 * slope * signal * change
    assert abs(gain.mean() - formula) < 4 * gain.std() / draws**0.5
    evidence = fitted**2 * spread
    assert evidence.mean() == pytest.approx(slope**2 * spread + sd**2, rel=0.01)
