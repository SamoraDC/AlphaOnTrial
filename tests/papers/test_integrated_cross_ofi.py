"""The regressions of the cross-impact study against slow versions, and on made-up flow with a known answer."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from paperlab.study import Study

STUDY = Study("integrated-cross-ofi")
flows, replicate = STUDY.module("flows"), STUDY.module("replicate")
NAMES = ("A", "B", "C")


def descent(x: np.ndarray, y: np.ndarray, penalty: float) -> np.ndarray:
    """Coordinate descent, one slope at a time, for min 1/(2n) |y - xb|² + penalty |b|."""
    b = np.zeros(x.shape[1])
    for _ in range(3000):
        old = b.copy()
        for j in range(len(b)):
            pull = x[:, j] @ (y - x @ b) / len(y) + (x[:, j] @ x[:, j]) / len(y) * b[j]
            b[j] = np.sign(pull) * max(abs(pull) - penalty, 0.0) / (x[:, j] @ x[:, j] / len(y))
        if np.abs(b - old).max() < 1e-10:
            break
    return b


def cross_validated(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    middle, scale = x.mean(axis=0), x.std(axis=0)
    z = (x - middle) / scale
    penalties = np.abs(z.T @ (y - y.mean())).max() / len(y) * np.geomspace(1.0, 1e-3, 100)
    errors = np.zeros(100)
    for fold in np.array_split(np.arange(len(y)), 5):
        inside = np.setdiff1d(np.arange(len(y)), fold)
        m, level = z[inside].mean(axis=0), y[inside].mean()
        errors += [np.mean((y[fold] - level - (z[fold] - m) @ descent(z[inside] - m, y[inside] - level, p)) ** 2) for p in penalties]
    b = descent(z, y - y.mean(), penalties[errors.argmin()]) / scale
    return np.concatenate([[y.mean() - middle @ b], b])


def test_lasso_agrees_with_coordinate_descent():
    rng = np.random.default_rng(4)
    x = rng.normal(size=(32, 5))
    x[:, 4] += x[:, 0]
    y = 0.8 * x[:, 0] - 0.5 * x[:, 3] + rng.normal(size=32)
    got = flows.lasso(x, y[:, None], [(0, 0, 30, 0, 1, 1), (0, 2, 30, 0, 1, 1), (0, 0, 30, 3, 4, 0)])
    assert np.allclose(got[0], cross_validated(x[:30], y[:30]), atol=1e-6) and np.allclose(got[1], cross_validated(x[2:], y[2:]), atol=1e-6)
    alone = cross_validated(x[:30, 3:], y[:30])
    assert np.allclose(got[2], [alone[0], 0, 0, 0, *alone[1:]], atol=1e-6) and (got[0][1:] != 0).any()


def test_lasso_with_more_predictors_than_rows_a_useless_one_a_copy_and_a_gap():
    rng = np.random.default_rng(5)
    x = rng.normal(size=(31, 60))
    x[:, 7], x[:, 8] = 3.0, x[:, 9]
    y = 4.0 * x[:, [20]] + 0.1 * rng.normal(size=(31, 1))
    good, bad = flows.lasso(x, y, [(0, 0, 30, 0, 0, 1)]), flows.lasso(np.where(np.arange(31)[:, None] == 3, np.nan, x), y, [(0, 0, 30, 0, 0, 1)])
    assert abs(good[0][21] - 4.0) < 0.2 and good[0][8] == 0 and np.isnan(bad).all()


def test_first_component():
    rng = np.random.default_rng(6)
    flow = rng.normal(size=(40, 1)) * np.arange(1, 5) + 0.3 * rng.normal(size=(40, 4))
    flow[35, 2] = np.nan
    got = flows.first_component(flow, 30)
    assert np.isnan(got[:29]).all() and np.isnan(got[35:]).all()
    values, vectors = np.linalg.eigh(np.cov(flow[4:34].T))
    expected = vectors[:, -1] * np.sign(vectors[:, -1].sum())
    assert np.allclose(got[33], expected / np.abs(expected).sum()) and (np.diff(got[33]) > 0).all()


def test_flow_and_returns_of_a_minute(monkeypatch):
    rng = np.random.default_rng(7)
    ladder = pd.DataFrame({f"flow_{k}": rng.normal(size=86400) for k in range(1, 11)}
                          | {f"{side}_size_{k}": rng.integers(1, 9, 86400) for side in ("bid", "ask") for k in range(1, 11)})
    bid = 100.0 + 0.01 * np.cumsum(rng.integers(-1, 2, 864_000))
    good = np.ones(864_000, bool)
    good[600 * 700] = False
    market = SimpleNamespace(bid=bid, ask=bid + 0.02, mid=bid + 0.01, good=good)
    monkeypatch.setattr(flows.arena, "market", lambda *_: market)
    monkeypatch.setattr(flows.books, "read", lambda *_: ladder)
    got = flows.bars("X", "2023-02-03")
    rows = slice(60 * 96, 60 * 101)  # the five minutes up to minute 100
    depth = ladder.filter(like="size").to_numpy()[rows].mean()
    assert np.isclose(got["best_5"][100], ladder["flow_1"].to_numpy()[rows].sum() / depth) and np.isnan(got["best_5"][3])
    assert np.isclose(got["next"][100], 1e4 * np.log(market.mid[600 * 102] / market.mid[600 * 101]))
    assert np.isclose(got["now"][100], 1e4 * np.log(market.mid[600 * 101 - 1] / market.mid[600 * 100 - 1]))
    assert got["next"].isna().to_numpy().nonzero()[0].tolist() == [698, 699, 1438, 1439]
    assert np.allclose(got["int_1"][59::30], got["inside"][59::30]) and got["outside"][:30].isna().all()


def made_up_day(seed: int, minutes: int = 400, lead: float = 0.0) -> dict:
    """Three contracts; the flow of A moves B one minute later with the strength ``lead``."""
    rng = np.random.default_rng(seed)
    flow = {name: rng.normal(size=minutes) for name in NAMES}
    out = {}
    for name in NAMES:
        table = pd.DataFrame({f"{kind}_{k}": pd.Series(flow[name]).rolling(k).sum() for kind in ("best", "int") for k in flows.LAGS})
        noise = rng.normal(size=minutes) + (lead * flow["A"] if name == "B" else 0.0)
        out[name] = table.assign(next=noise, spread=0.1)
        out[name].loc[minutes - 2:, "next"] = np.nan
    return out


def test_a_lead_of_another_contract_is_found_and_only_there():
    before = [made_up_day(seed, lead=2.0) for seed in range(4)]
    forecast = flows.forecasts(made_up_day(9, lead=2.0), before)
    r2 = forecast.groupby("contract").apply(lambda own: replicate.next_minute(own, flows.MODELS), include_groups=False)
    assert r2.loc["B", "lasso_all"] > 0.6 and r2.loc["B", "long_all"] > 0.7
    assert r2.loc["B", ["lasso_own", "ols_own", "placebo", "long_own", "mean"]].max() < 0.1 and r2.loc[["A", "C"], list(flows.MODELS)].to_numpy().max() < 0.1


def test_forecasts_do_not_look_ahead():
    day, changed = made_up_day(1), made_up_day(1)
    for table in changed.values():
        table.iloc[201:, :] = 50.0 * made_up_day(2)["A"].iloc[201:, :]
        table.loc[200, "next"] = 99.0  # known only after minute 200
    a, b = (flows.forecasts(tables, []).set_index(["contract", "minute"]) for tables in (day, changed))
    real = [name for name in flows.MODELS if name not in ("placebo", "long_own", "long_all")]
    early = a.index.get_level_values("minute") <= 200
    assert np.allclose(a.loc[early, real], b.loc[early, real], equal_nan=True) and a.loc[early, real].notna().any().all()
    assert not np.allclose(a.loc[~early, real], b.loc[~early, real], equal_nan=True)


def test_same_minute_uses_the_half_hour_before():
    rng = np.random.default_rng(8)
    tables = {}
    for name in NAMES:
        flow = rng.normal(size=1440)
        tables[name] = pd.DataFrame({"best_1": flow + rng.normal(size=1440), "inside": flow, "outside": flow, "now": 3.0 * flow + 0.1})
    errors = flows.same_minute(tables)
    x, y = tables["B"]["best_1"].to_numpy(), tables["B"]["now"].to_numpy()
    slope, constant = np.polyfit(x[60:90], y[60:90], 1)
    row = errors[(errors["contract"] == "B") & (errors["half_hour"] == 3)].iloc[0]
    assert np.isclose(row["best"], np.sum((y[90:120] - constant - slope * x[90:120]) ** 2)) and row["int"] < 1e-9 and row["int_all"] < 0.1
    assert np.isclose(row["total"], 30 * y[90:120].var())


def test_least_squares_on_noise_loses_what_theory_says():
    """Seven independent predictors, 30 minutes: 1 - (n + 1)(n - 2) / (n (n - p - 2)) = -0.378."""
    got = flows.noise(8, 1440, seed=1).set_index("reading")
    assert got.loc["single", "ols_own"] == pytest.approx(-0.378, abs=0.03)
    assert got.loc["spans", "ols_own"] < -0.4 and -0.2 < got[["lasso_own", "lasso_all"]].to_numpy().min() < -0.05


def test_portfolio():
    forecast = pd.DataFrame({"contract": ["A", "B"] * 3, "minute": [1, 1, 2, 2, 3, 3], "next": [10.0, -4.0, 1.0, 1.0, 2.0, np.nan],
                             "spread": 1.0, "f": [3.0, -2.0, 0.5, 0.9, 4.0, 9.0], "sd_f": [1.0, 2.0, 1.0, 1.0, 1.0, 1.0]})
    got = replicate.portfolio(forecast, "f", 5.0)
    assert np.isclose(got["gross"], (0.75 * 10 + 0.25 * 4 + 2.0) / 100) and np.isclose(got["turnover"], 3.0)
    assert np.isclose(got["net"], got["gross"] - 3.0 * 5.5 / 100) and np.isclose(got["invested"], 200 / 3)


def test_least_squares_when_a_contract_hardly_trades():
    """Some spans do not change for thirty minutes and then jump: only rounding tells their values from their mean."""
    rng = np.random.default_rng(1)
    for _ in range(100):
        x, y = rng.normal(size=(31, 7)), rng.normal(size=30)
        x[:30, 3:] = 1e3 * rng.normal(size=4)
        x[30, 3:] = x[29, 3:] + 5.0
        b = flows.least_squares(x[None, :30], y[None])[0]
        assert abs(b[0] + x[30] @ b[1:]) < 10.0
