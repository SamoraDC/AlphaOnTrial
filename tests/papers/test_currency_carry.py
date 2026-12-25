"""The authors' sorting rule, the two estimators and the tables of the study, on made-up currencies."""

import importlib.util
import math
import tomllib
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "currency-carry"
spec = importlib.util.spec_from_file_location("currency_carry", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)
DESIGN = tomllib.loads((FOLDER / "study.toml").read_text(encoding="utf-8"))
CARRY = 0.6  # share of the interest gap that made-up exchange rates leave to the investor


class Made:
    """A study that needs no file: monthly gaps and moves of made-up currencies, 1973 to 2026."""

    design = DESIGN
    sample = (pd.Timestamp("1983-11-01"), pd.Timestamp("2009-12-31"))
    publication = pd.Timestamp("2011-11-30")

    def __init__(self, sealed: bool, seed: int = 3):
        self.sealed = sealed
        rng = np.random.default_rng(seed)
        self.dates = pd.date_range("1973-01-31", "2026-12-31", freq="ME")
        areas = [*DESIGN["policy_rates"]["areas"], "US"]
        level = pd.Series(np.linspace(-4.0, 8.0, len(areas)), index=areas)
        self.rates = pd.DataFrame(5.0 + level.to_numpy() + rng.normal(0, 0.5, (len(self.dates), len(areas))), self.dates, areas)
        self.rates.loc["2001-01":"2004-12", "JP"] = np.nan
        self.rates.loc["1999-01":, DESIGN["policy_rates"]["replaced_by_the_euro"]] = np.nan
        self.rates.loc[:"1998-12", "XM"] = np.nan
        names = [f"Currency {i:02d}" for i in range(20)]
        slope = np.linspace(-0.004, 0.010, 20)
        self.gap = pd.DataFrame(slope + rng.normal(0, 0.0005, (len(self.dates), 20)), self.dates, names)
        self.fall = (1.0 - CARRY) * self.gap.shift(1) + rng.normal(0, 0.02, (len(self.dates), 20))
        self.gap.iloc[:200, 5] = np.nan
        self.news = pd.Series(rng.normal(0, 0.4, len(self.dates)), self.dates)

    def visible(self, data):
        return data[data.index <= self.sample[1]] if self.sealed else data

    def sheet(self, study, url: str, name: str) -> pd.DataFrame:
        first, last = ("1983-11", "2021-05") if url == code.PORTFOLIOS else ("1983-11", "2020-04")
        if url == code.CURRENCIES:
            table = self.gap if name.startswith("Interest") else self.fall
        else:
            count = 6 if name.startswith("All") else 5
            built = code.sort(self.gap, self.fall, count).level
            table = built - (0.0 if "(net)" not in name else 0.001 * np.r_[-1.0, np.ones(count - 1)])
            table = table.rename(columns=lambda j: f"Portfolio{j}")
            table["Aggregate Equity Volatility"] = np.exp(self.news.cumsum() / 10.0)
        table = table[first:last]
        table.insert(0, "Dates", 0.0)
        return study.visible(table)

    def french(self, name: str) -> pd.DataFrame:
        """Stocks whose daily moves follow the volatility news, so that both measures agree."""
        if not name.endswith("daily"):
            return pd.DataFrame({"Mkt-RF": 0.01, "RF": 0.002}, index=self.dates)
        days = pd.date_range(self.dates[0], self.dates[-1], freq="B")
        size = np.exp(self.news.cumsum() / 10.0).reindex(days, method="bfill").to_numpy()
        return pd.DataFrame({"Mkt-RF": 0.01 * size * np.where(np.arange(len(days)) % 2, 1, -1), "RF": 0.0}, index=days)

    def bis(self, study, table: str, **only: str) -> pd.DataFrame:
        if table == "WS_CBPOL":
            return study.visible(self.rates)
        known = self.rates.sub(self.rates["US"], axis=0).ffill().shift(1).fillna(0.0) / 1200.0
        noise = np.random.default_rng(8).normal(0, 0.02, known.shape)
        return study.visible(np.exp(((1.0 - CARRY) * known + noise).cumsum()))


@pytest.fixture
def made(monkeypatch):
    def build(sealed: bool) -> Made:
        study = Made(sealed)
        monkeypatch.setattr(code, "sheet", study.sheet)
        monkeypatch.setattr(code, "bis", study.bis)
        monkeypatch.setattr(code.library, "french", study.french)
        return study
    return build


# -------------------------------------------------------------------- the rule


@pytest.mark.parametrize("count, sizes", [(9, [1, 1, 1, 1, 1, 4]), (17, [2, 2, 2, 2, 2, 7]), (36, [6] * 6)])
def test_the_last_portfolio_takes_the_remainder(count, sizes):
    gap = pd.DataFrame([np.random.default_rng(1).permutation(count) / 100.0])
    places = code.place(gap, gap * 0.0, 6)
    assert places.iloc[0].value_counts().sort_index().tolist() == sizes
    order = places.iloc[0].to_numpy()[np.argsort(gap.iloc[0].to_numpy())]
    assert (np.diff(order) >= 0).all(), "a higher rate is never in a lower portfolio"


def test_too_few_currencies_and_missing_months_are_left_out():
    gap = pd.DataFrame([[0.1, 0.2, np.nan], [0.1, 0.2, 0.3]])
    fall = pd.DataFrame([[0.0, 0.0, 0.0], [0.0, np.nan, 0.0]])
    assert code.place(gap, fall, 3).isna().all().all()
    assert code.place(gap, fall, 2).fillna(-1).to_numpy().tolist() == [[0, 1, -1], [0, -1, 1]]


def test_the_return_of_a_month_by_hand():
    dates = pd.date_range("2000-01-31", periods=3, freq="ME")
    gap = pd.DataFrame({"a": [-0.01, 9.0, 9.0], "b": [0.00, 9.0, 9.0], "c": [0.02, -9.0, 9.0]}, index=dates)
    fall = pd.DataFrame({"a": [9.0, 0.01, 0.0], "b": [9.0, 0.0, 0.0], "c": [9.0, 0.005, 0.0]}, index=dates)
    first = code.sort(gap, fall, 3).level.iloc[0]
    assert first.name == dates[1], "ranked in January, earned in February"
    assert np.allclose(first, np.expm1([-0.02, 0.0, 0.015]))


def test_nothing_known_later_changes_an_earlier_month():
    study = Made(sealed=False)
    before = code.sort(study.gap, study.fall, 6).level
    gap, fall = study.gap.copy(), study.fall.copy()
    gap.loc["2005-01":] *= -3.0
    fall.loc["2005-02":] += 0.5
    after = code.sort(gap, fall, 6).level
    assert before[:"2005-01"].equals(after[:"2005-01"]) and not before["2005-02":].equals(after["2005-02":])


def test_a_file_of_the_bank_for_international_settlements_is_read(tmp_path, monkeypatch):
    """Daily, yearly and average columns and rows are left out, and the seal applies."""
    text = ("FREQ,REF_AREA,COLLECTION,Title,2000,2000-01,2000-01-31,2000-02,2010-01\n"
            "M,CH,E,x,9,1.5,9,1.6,1.9\nM,CH,A,x,9,9,9,9,9\nD,CH,E,x,9,9,9,9,9\nM,US,E,x,9,,9,1.0,1.0\n")
    with zipfile.ZipFile(tmp_path / "file.zip", "w") as archive:
        archive.writestr("table.csv", text)
    monkeypatch.setattr(code.sources, "fetch", lambda url: tmp_path / "file.zip")
    found = code.bis(Made(sealed=True), "WS_XRU", COLLECTION="E")
    assert found.index.tolist() == [pd.Timestamp("2000-01-31"), pd.Timestamp("2000-02-29")]
    assert found["CH"].tolist() == [1.5, 1.6] and np.isnan(found["US"].iloc[0])
    assert len(code.bis(Made(sealed=False), "WS_XRU", COLLECTION="E")) == 3


# -------------------------------------------------------------- the estimators


def test_the_interval_of_the_share_covers_the_truth_when_the_gap_moves_slowly():
    """Interest gaps last for years: monthly persistence 0.97, as large and as noisy as in the paper."""
    rng, inside = np.random.default_rng(5), 0
    for _ in range(400):
        shocks, gap = 0.0035 * math.sqrt(1 - 0.97**2) * rng.standard_normal(400), np.zeros(400)
        for t in range(1, 400):
            gap[t] = 0.97 * gap[t - 1] + shocks[t]
        gap = 0.01 + gap[-313:]
        low, high = code.share_test(0.7 * gap + 0.026 * rng.standard_normal(313), gap).interval()
        inside += low < 70.0 < high
    assert 0.92 < inside / 400 < 0.98


def test_a_share_needs_a_positive_gap():
    x = np.ones(30)
    assert code.share_test(x, -x) is None and code.share_test(0.7 * x, x).estimate == pytest.approx(70.0)


def test_the_loss_is_the_slope_that_was_put_in():
    rng = np.random.default_rng(6)
    news, dollar, noise = rng.standard_normal((3, 4000))
    found = code.loss_test(1.0 - 1.5 * news + 0.4 * dollar + noise, news, dollar)
    assert found.estimate == pytest.approx(1.5, abs=0.06) and found.std_error == pytest.approx(1 / np.sqrt(4000), rel=0.25)


def test_the_cost_outside_the_file_is_the_nearest_average():
    dates = pd.date_range("2000-01-31", periods=6, freq="ME")
    cost = pd.Series([1.0, 3.0, 5.0], index=dates[2:5])
    assert code.nearest(cost, dates, 2).tolist() == [2.0, 2.0, 1.0, 3.0, 5.0, 4.0]


# ------------------------------------------------------- sealed and open studies


def test_effects_find_the_made_up_carry(made):
    study = made(sealed=False)
    found = {e.id: e for e in code.effects(study)}
    assert list(found) == [e["id"] for e in DESIGN["effect"]]
    everything = {k: e.estimate(np.ones(len(e.dates), bool)) for k, e in found.items()}
    assert abs(everything["interest_kept"].estimate - 100 * CARRY) < 2.5 * everything["interest_kept"].std_error
    before_costs = everything["high_rate_side"].estimate + everything["low_rate_side"].estimate
    assert before_costs - everything["high_minus_low"].estimate == pytest.approx(2.4)
    assert found["high_minus_low"].dates[-1] == pd.Timestamp("2021-05-31") and found["policy_rates"].dates[-1] == pd.Timestamp("2026-11-30")
    assert found["policy_rates"].dates[0] == pd.Timestamp("1973-04-30")
    assert 0 < everything["policy_rates"].estimate - found["policy_rates"].net(np.ones(len(found["policy_rates"].dates), bool)).estimate
    assert set(found["high_minus_low"].details(np.arange(451) < 100)) == {"sharpe", "deviation", "worst_month"}


def test_a_missing_policy_rate_keeps_the_last_one_and_the_euro_replaces_its_members(made):
    held = code.policy_rates(made(sealed=False)).held
    assert held["JP"].notna().all()
    assert held.loc["1999-01", ["DE", "FR"]].notna().all(axis=None) and held.loc["1999-02":, ["DE", "FR"]].isna().all(axis=None)
    assert held.loc[:"1999-01", "XM"].isna().all() and held.loc["1999-02":, "XM"].notna().all()


def test_tables_of_an_open_study_add_up(made):
    study = made(sealed=False)
    tables = code.tables(study)
    paths = tables["sources_of_return"]
    assert paths["Months"].tolist() == ["1983-12 to 2009-12", "2010-01 to 2011-11", "2011-12 to 2020-04"]
    assert np.allclose(paths["Before costs %"] - paths["Bid-ask spreads %"], paths["After costs %"])
    assert (paths["Months rebuilt to the last digit %"] == 100).all()
    single = code.single_currencies(study)
    whole = (code.spread(single.gap) - code.spread(single.fall)) * 1200
    adds = tables["by_currency"].filter(like="Adds")
    assert np.allclose(adds.sum(), [whole[:"2009-12"].mean(), whole["2010-01":].mean()])
    assert tables["policy_rate_years"]["Months"].tolist() == ["1973-04 to 1983-10", "1983-11 to 2009-12", "2010-01 to 2021-05", "2021-06 to 2026-11"]
    assert tables["policy_rate_years"]["Correlation with the authors' portfolios"].isna().tolist() == [True, False, False, True]
    assert tables["by_volatility"]["Number"].iloc[:3].sum() == 313 and len(tables["by_volatility"]) == 6
    assert len(tables["volatility_measures"]) == 4 and (tables["volatility_measures"]["Correlation of the two"] > 0.9).all()
    assert list(tables) == [make.__name__ for make in (
        code.table_one, code.printed_errors, code.sources_of_return, code.by_volatility, code.volatility_measures,
        code.worst_months, code.by_currency, code.policy_rate_years)]
    assert tables["worst_months"]["Spread after costs %"].is_monotonic_increasing and len(tables["worst_months"]) == 8


def test_a_sealed_study_shows_only_the_sample_of_the_paper(made):
    study = made(sealed=True)
    assert max(e.dates[-1] for e in code.effects(study)) == pd.Timestamp("2009-12-31")
    tables = code.tables(study)
    for name in ("sources_of_return", "by_volatility", "volatility_measures", "policy_rate_years"):
        assert set(tables[name]["Months"].str[-7:]) == {"2009-12"}, name
    assert tables["worst_months"]["Month"].max() <= "2009-12"
    assert not [c for c in tables["by_currency"] if "to" in c and "2009-12" not in c]


def test_the_sample_does_not_move_when_the_later_months_are_opened(made):
    sealed, opened = (code.effects(made(sealed=x)) for x in (True, False))
    for a, b in zip(sealed, opened):
        masks = [np.asarray((e.dates >= Made.sample[0]) & (e.dates <= Made.sample[1])) for e in (a, b)]
        assert a.estimate(masks[0]) == pytest.approx(b.estimate(masks[1]), rel=1e-9), a.id


def test_the_printed_errors_divide_by_months(made):
    """What the report says about the brackets of Table I, from the numbers of the paper alone."""
    table = code.printed_errors(made(sealed=True))
    assert (abs(table["Printed error"] - table["Deviation / √months"]) < 0.0055).all()
    assert np.allclose(table["Deviation / √years"] / table["Deviation / √months"], np.sqrt(12))
    chosen = table.set_index(["Currencies", "Spread"])["t"]
    assert chosen["all", "3 minus 1"] < 1 and chosen["developed", "5 minus 1"] < 1.96 < chosen["all", "6 minus 1"]
