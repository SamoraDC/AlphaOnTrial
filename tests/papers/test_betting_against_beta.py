"""The rebuilt bet, the regressions and the whole study, on made-up markets whose answers are known."""

import importlib.util
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab import library
from paperlab.study import Study

FOLDER = Path(__file__).resolve().parents[2] / "papers" / "betting-against-beta"
spec = importlib.util.spec_from_file_location("betting_against_beta", FOLDER / "replicate.py")
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)

BETAS = np.linspace(0.5, 1.85, 10)
TIGHTNESS, PRICE_OF_RISK, RISKLESS = 0.004, 0.003, 0.002  # psi, lambda and the riskless rate of the paper


def monthly(first="1963-07", last="2026-10"):
    return pd.date_range(first, pd.Timestamp(last) + code.MONTH_END, freq="ME")


def flat_line(betas, months, seed=1):
    """Returns on the paper's equation (8), with one source of risk: the surprise of the market."""
    surprise = 0.045 * np.random.default_rng(seed).standard_normal(len(months))
    returns = RISKLESS + TIGHTNESS + np.outer(PRICE_OF_RISK + surprise, betas)
    names = code.TENTHS if len(betas) == 10 else code.FIFTHS
    market = pd.Series(TIGHTNESS + PRICE_OF_RISK + surprise, months)  # beta one, in excess of the riskless rate
    return pd.DataFrame(returns, months, names), market, pd.Series(RISKLESS, months)


def constant(betas, months, names=code.TENTHS):
    return pd.DataFrame(np.tile(betas, (len(months), 1)), months, names)


# ------------------------------------------------------------------- the bet


def test_the_bet_earns_the_tightness_times_the_spread_of_betas():
    """Proposition 2 to the last digit: with exact betas the bet has no risk left."""
    returns, market, riskless = flat_line(BETAS, monthly())
    found = code.bet_against_beta(returns, constant(BETAS, returns.index), market, riskless, 1.0)
    shares = np.array([4.5, 3.5, 2.5, 1.5, 0.5]) / 12.5
    low, high = shares @ BETAS[:5], shares @ BETAS[:4:-1]
    np.testing.assert_allclose(found.factor, TIGHTNESS * (high - low) / (low * high), atol=1e-12)
    np.testing.assert_allclose(found.low_side, TIGHTNESS * (1 / low - 1), atol=1e-12)
    np.testing.assert_allclose(found.high_side, TIGHTNESS * (1 - 1 / high), atol=1e-12)
    np.testing.assert_allclose(found.low_side + found.high_side, found.factor, atol=1e-12)
    np.testing.assert_allclose(found.bought, 1 / low, atol=1e-12)
    np.testing.assert_allclose(found.sold, 1 / high, atol=1e-12)
    np.testing.assert_allclose(found.unlevered, (low - high) * (market - TIGHTNESS), atol=1e-12)


def test_four_portfolios_by_hand():
    months = monthly("2000-01", "2000-01")
    names = list("abcd")
    returns = pd.DataFrame([[0.05, 0.01, 0.03, 0.02]], months, names)
    estimates = pd.DataFrame([[2.0, 0.0, 1.0, 0.5]], months, names)
    found = code.bet_against_beta(returns, estimates, pd.Series(0.01, months), pd.Series(0.005, months), 0.6)
    # betas 1.6, 0.4, 1.0, 0.7; ranks 4, 1, 3, 2: buy 3/4 of b and 1/4 of d, sell 3/4 of a and 1/4 of c
    low, low_beta = 0.75 * 0.01 + 0.25 * 0.02 - 0.005, 0.75 * 0.4 + 0.25 * 0.7
    high, high_beta = 0.75 * 0.05 + 0.25 * 0.03 - 0.005, 0.75 * 1.6 + 0.25 * 1.0
    assert found.factor.iloc[0] == pytest.approx(low / low_beta - high / high_beta, abs=1e-15)
    assert found.unlevered.iloc[0] == pytest.approx(low - high, abs=1e-15)


def test_months_without_a_return_or_a_beta_are_left_out():
    returns, market, riskless = flat_line(BETAS, monthly("1990-01", "1990-12"))
    betas = constant(BETAS, returns.index)
    returns.iloc[2, 4], betas.iloc[7, 9] = np.nan, np.nan
    found = code.bet_against_beta(returns, betas, market, riskless, 1.0)
    assert list(found.factor.index.month) == [1, 2, 4, 5, 6, 7, 9, 10, 11, 12]


# ------------------------------------------------- the whole study on made-up files


def made_up_library(monkeypatch, poison=False):
    """Files of the right shape. The authors' factor earns 0.7 in the sample and 0.2 later; ``poison`` spoils later rows."""
    rng = np.random.default_rng(7)
    end = pd.Timestamp("2012-03-31")
    days = pd.bdate_range("1986-01-02", "2022-01-21")
    ted = pd.Series(1.0 + 0.4 * np.sin(np.arange(len(days)) / 90.0) + 0.4 * rng.standard_normal(len(days)), days)
    change = ted.groupby(ted.index + code.MONTH_END).last().diff()

    def spoil(frame):
        frame = frame.copy()
        if poison:
            frame[frame.index > end] = 1e6
        return frame

    def noise(months, columns, mean=0.0, size=0.03):
        return pd.DataFrame(mean + size * rng.standard_normal((len(months), len(columns))), months, columns)

    listed = ["AUS", "JPN", "USA", "Global", "Global Ex USA"]
    months = monthly("1930-12")
    update = noise(months, listed) + np.where(months <= end, 0.007, 0.002)[:, None]
    update["USA"] -= 0.02 * change.reindex(months).fillna(0.0)
    update.loc[:"1987-01", ["AUS", "JPN", "Global Ex USA"]] = np.nan
    early = monthly("1929-04", "2012-03")
    original = noise(early, ["U.S. Equities", "International Equities", "AUS Equities", "JPN Equities"], 0.007)
    returns, market, _ = flat_line(BETAS, monthly())
    returns += 0.001 * rng.standard_normal(returns.shape)
    surprises = monthly("1926-07")
    three = noise(surprises, ["Mkt-RF", "SMB", "HML"]).assign(RF=RISKLESS)
    three.loc[market.index, "Mkt-RF"] = market
    five = pd.concat([three, noise(surprises, ["RMW", "CMA"])], axis=1).loc["1963-07":]
    estimate = (BETAS - 0.4) / 0.6  # the study pulls it back to BETAS
    years = pd.date_range("1963-12-31", "2026-12-31", freq="YE")
    fifths = pd.DataFrame(np.tile(estimate.reshape(5, 2).mean(axis=1), (len(years), 1)), years, code.FIFTHS)
    betas = pd.concat([fifths, constant(estimate, years)], axis=1)
    by_fifth, _, _ = flat_line(BETAS.reshape(5, 2).mean(axis=1), monthly())
    by_size = pd.concat([by_fifth.add_prefix(f"ME{i} ") for i in range(1, 6)], axis=1)
    files = {code.SORT: pd.concat([returns, by_fifth], axis=1), code.SIZE_SORT: by_size, "F-F_Research_Data_Factors": three,
             "F-F_Research_Data_5_Factors_2x3": five, "F-F_Momentum_Factor": noise(surprises, ["Mom"])}
    aqr = {code.UPDATE: update, code.ORIGINAL: original}
    monkeypatch.setattr(library, "aqr", lambda file, sheet: spoil(aqr[file, sheet]))
    monkeypatch.setattr(library, "french", lambda name, weighting="value": spoil(files[name]))
    monkeypatch.setattr(library, "french_tables", lambda name: [("Value-Weighted Average of Prior Beta", spoil(betas))])
    monkeypatch.setattr(library, "fred", lambda series: spoil(ted.to_frame()).iloc[:, 0])


def run(tmp_path, opened):
    folder = tmp_path / "papers" / f"open-{opened}"
    (folder / "results").mkdir(parents=True)
    for name in ("study.toml", "replicate.py"):
        shutil.copy(FOLDER / name, folder)
    study = Study(folder)
    if opened:
        record = {"design_commit": "0" * 40, "design_sha256": study.design_sha256, "opened": "2000-01-01"}
        (folder / "results" / "openings.json").write_text(json.dumps([record]))
    assert study.sealed is not opened
    results = study.run()
    return results["effects"], {file.stem: pd.read_csv(file) for file in (folder / "results").glob("*.csv")}


def test_a_sealed_study_never_depends_on_later_months(tmp_path, monkeypatch):
    seen = []
    for name, poison in (("clean", False), ("spoiled", True)):
        made_up_library(monkeypatch, poison)
        effects, tables = run(tmp_path / name, opened=False)
        assert all(list(effect["windows"]) == ["in_sample"] for effect in effects.values())
        assert all(table[column].isna().all() for table in tables.values() for column in table if column.startswith("After"))
        seen.append((json.dumps(effects, sort_keys=True), {name: table.to_csv() for name, table in tables.items()}))
    assert seen[0] == seen[1]


def test_an_open_study_finds_what_was_put_in(tmp_path, monkeypatch):
    made_up_library(monkeypatch)
    effects, tables = run(tmp_path, opened=True)
    later = {name: effect["windows"]["after_sample"] for name, effect in effects.items()}
    assert effects["factor"]["windows"]["in_sample"]["estimate"] == pytest.approx(0.7, abs=0.3)
    assert later["factor"]["estimate"] == pytest.approx(0.2, abs=0.7)
    cost = 0.60 + 0.70 * 0.587 / 12
    assert later["factor"]["net"]["estimate"] == pytest.approx(later["factor"]["estimate"] - cost, abs=1e-4)
    shares = np.array([4.5, 3.5, 2.5, 1.5, 0.5]) / 12.5
    low, high = shares @ BETAS[:5], shares @ BETAS[:4:-1]
    assert later["by_size"]["estimate"] == pytest.approx(100 * TIGHTNESS * (high - low) / (low * high), abs=0.05)
    assert later["by_size"]["details"] == pytest.approx({"dollars_bought": 1 / low, "dollars_sold": 1 / high}, abs=1e-4)
    cost = 0.08 + (1 / low - 1 / high) * 0.587 / 12
    assert later["by_size"]["net"]["estimate"] == pytest.approx(later["by_size"]["estimate"] - cost, abs=1e-4)
    assert effects["funding"]["windows"]["in_sample"]["estimate"] == pytest.approx(2.0, abs=1.0)
    assert later["funding"]["estimate"] == pytest.approx(2.0, abs=1.5)
    assert later["funding"]["to"] == "2021-12-31", "the last month of the spread has no month end"
    assert "until_publication" not in effects["alpha"]["windows"], "22 months are too few for five coefficients"
    assert "until_publication" in effects["factor"]["windows"]
    for name in ("alphas", "sizes", "two_sides", "net_returns"):
        assert tables[name]["After the sample %"].notna().all(), name
    assert tables["two_sides"]["After the sample %"].sum() == pytest.approx(later["by_size"]["estimate"], abs=1e-4)


def test_a_beta_is_used_from_july_to_june(monkeypatch):
    years = pd.date_range("2000-12-31", "2002-12-31", freq="YE")
    table = pd.DataFrame(np.array([[1.0], [2.0], [3.0]]) * np.ones(10), years, code.TENTHS)
    monkeypatch.setattr(library, "french_tables", lambda name: [("Value-Weighted Average of Prior Beta", table)])

    class Open:
        visible = staticmethod(lambda data: data)

    found = code.prior_betas(Open, code.TENTHS, monthly("2000-06", "2003-07"))["Hi 10"]
    assert np.isnan(found.iloc[0]) and np.isnan(found.iloc[-1]), "formed later, or not formed yet"
    assert (found["2000-07":"2001-06"] == 1.0).all() and (found["2001-07":"2002-06"] == 2.0).all()
    assert (found["2002-07":"2003-06"] == 3.0).all()


def test_the_deepest_falls(monkeypatch):
    months = monthly("2000-01", "2000-08")
    path = pd.Series([0.10, -0.20, -0.10, 0.50, -0.05, 0.10, -0.30, 0.10], months)
    monkeypatch.setattr(code, "authors", lambda study: pd.DataFrame({"USA": path}))
    monkeypatch.setattr(code, "factors", lambda study: pd.DataFrame({"Mkt-RF": 0.01, "RF": 0.0}, months))
    found = code.falls(None, 2)
    assert list(found["From"]) == ["2000-07", "2000-02"] and list(found["To"]) == ["2000-07", "2000-03"]
    assert list(found["Factor %"]) == pytest.approx([-30.0, -28.0])
    assert list(found["Market %"]) == pytest.approx([1.0, 2.01])


def test_the_report_says_what_the_tables_say():
    text = " ".join((FOLDER / "README.md").read_text(encoding="utf-8").split())
    tables = {file.stem: pd.read_csv(file) for file in (FOLDER / "results").glob("*.csv")}
    old = tables["vintages"].set_index("Factor")
    ours = tables["versions"].set_index("Factor")
    sizes = tables["sizes"].set_index("Companies")["In sample %"]
    fall = tables["falls"].set_index("From").loc["1998-06"]
    alphas = tables["alphas"].set_index(["Bet", "Held constant"])
    left = alphas.loc[("As in the paper", "and profitability, investment")]
    listed = "The 19 countries of the paper in equal parts"
    mean, by_size, equal = ours["Mean %"], "Ours, stocks weighted by size", "Ours, stocks weighted equally"
    sides = tables["two_sides"].set_index("Side").to_numpy()
    for sentence in (
        f"exactly: {old['Mean %'].iloc[0]:.2f}%, t = {old['Plain t'].iloc[0]:.2f}, "
        f"Sharpe ratio {old['Sharpe ratio'].iloc[0]:.2f}",
        f"the update earns {old['Mean %']['US, update']:.2f}% instead of {old['Mean %']['US, original file']:.2f}%, "
        f"with a correlation of {old['Correlation']['US, update']:.2f}.",
        f"On the update it would be {old['Plain t']['US, update']:.1f} if the months were independent of each other",
        f"our t of {old['t']['US, update']:.1f} allows for that",
        f"rises from {old['Mean %'][listed + ', original file']:.2f}% to {old['Mean %'][listed + ', update']:.2f}%",
        f"It earns {mean[by_size]:.2f}% value-weighted and {mean[equal]:.2f}% equal-weighted, "
        f"against {mean['Original file of the authors']:.2f}% for the authors",
        f"equally over five groups of companies by size, we get {sizes['All five in equal parts']:.2f}%",
        f"nothing to earn: −{-mean['Ours, weighted by size, without leverage']:.2f}% in our data",
        f"to February 2000 the factor lost {-fall['Factor %']:.0f}% while the market gained {fall['Market %']:.0f}%",
        f"beat the market by {sides[0, 0]:.2f}% a month in the sample (t = {sides[0, 1]:.1f})",
        f"fell short of it by {sides[1, 0]:.2f}% (t = {sides[1, 1]:.1f})",
        f"correlations of only {ours['Correlation'][by_size]:.2f} (value-weighted) and {ours['Correlation'][equal]:.2f}",
        f"{left['In sample %']:.2f}% a month (t = {left['In sample t']:.1f}) is left in the sample since 1963",
        f"our value-weighted version has a market beta of {ours['US market beta'][by_size]:.2f}",
    ):
        assert sentence in text, sentence
    assert fall["To"] == "2000-02"
