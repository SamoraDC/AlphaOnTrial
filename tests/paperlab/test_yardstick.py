"""The daily answers of the yardstick, and tables that treat days, not trades, as observations."""

import numpy as np
import pandas as pd
import pytest

from paperlab import arena, sources, yardstick

SIZE = 9000  # steps of the made-up days


def planted_market(symbol: str, day: object, kind: str = "linear") -> arena.Market:
    """A random walk that drifts for two seconds after the size at the bid has jumped; a wide book on every fifth step."""
    rng = np.random.default_rng([sum(map(ord, symbol)), pd.Timestamp(day).day_of_year, pd.Timestamp(day).year])
    signal = np.where(rng.random(SIZE) < 0.01, rng.choice([-1.0, 1.0], SIZE), 0.0)
    push = np.convolve(signal, np.ones(20), mode="full")[:SIZE]
    mid = 100.0 * np.exp(np.cumsum(rng.normal(0, 0.3, SIZE) + 0.1 * np.r_[0.0, push[:-1]]) / 1e4)
    table = pd.DataFrame({"updates": np.ones(SIZE), "last": np.full(SIZE, 40), "bid_10k": np.full(SIZE, 0.5), "ask_10k": np.full(SIZE, 0.7), "signal": signal})
    ones = np.full(SIZE, 5.0)
    return arena.Market(symbol, pd.Timestamp(day), kind, mid * (1 - 1e-4), mid * (1 + 1e-4), ones, ones, mid, np.ones(SIZE, bool), table)


class FakeStudy:
    slug = "made-up"

    def visible(self, table):
        return table[table.index <= pd.Timestamp("2023-06-08")]


def test_a_planted_edge_is_found_with_its_size_and_its_costs(monkeypatch, tmp_path):
    monkeypatch.setattr(sources, "CACHE", tmp_path / "raw")
    monkeypatch.setattr(arena, "market", planted_market)
    frame = yardstick.measure(FakeStudy(), lambda m: m.table["signal"].to_numpy(), 2.0, contracts=("A", "B"), processes=1)
    assert len(frame) == 20 and list(frame["contract"].unique()) == ["A", "B"]
    early = frame["day"] < pd.Timestamp("2023-03-20")  # four days that only set the level
    assert (frame.loc[early, "events"] == 0).all() and (frame.loc[~early, "events"] > 40).all() and (frame["level"] == 1.0).all()
    move, t = yardstick.tested(frame, "gross_2.0")
    assert abs(move - 2.0) < 0.35 and t > 5 and abs(yardstick.tested(frame, "gross_1.0")[0] - 1.0) < 0.35  # 20 steps of 0.1 bp
    assert abs(yardstick.half_time(frame, 2.0) - 1.0) < 0.35
    table = yardstick.delay_table(frame)
    at_once, late = table.iloc[0], table.iloc[4]
    assert abs(at_once["At mid-prices"] - 2.0) < 0.4 and late["At mid-prices"] < 1.6
    assert np.isclose(at_once["Half-spreads"], 2.0, atol=0.01) and np.isclose(at_once["Through the book"], 3.2, atol=0.01)
    assert np.isclose(at_once["After regular fees"], at_once["Before fees"] - 12.0) and np.isclose(at_once["Break-even fee"], at_once["Before fees"] / 2)


def test_the_level_of_a_day_uses_only_earlier_days(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(sources, "CACHE", tmp_path / "raw")
    monkeypatch.setattr(arena, "market", planted_market)
    monkeypatch.setattr(yardstick, "rule", lambda signal, m, threshold, seconds: seen.setdefault((m.symbol, m.day), threshold) and {} or {"events": 0})
    frame = yardstick.measure(FakeStudy(), lambda m: m.table["signal"].to_numpy() * m.day.day, 2.0, contracts=("A",), processes=1)
    levels = dict(zip(frame["day"], frame["level"]))
    for (_, day), threshold in seen.items():
        before = [levels[d] for d in arena.earlier(day)]
        assert np.isnan(threshold) if len(before) < 4 else np.isclose(threshold, np.mean(before))


@pytest.fixture
def results():
    rng, rows = np.random.default_rng(4), []
    for day in pd.date_range("2023-07-03", periods=60, freq="15D"):
        for k, contract in enumerate("AB"):
            years = (day - pd.Timestamp("2023-07-03")).days / 365.25
            row = {"contract": contract, "day": day} | {f"gross_{h}": h for h in arena.HORIZONS}
            for d in arena.DELAYS:
                row |= {f"take_{d}": 10.0 - 2.0 * years + k + rng.normal(0, 0.1), f"cross_{d}": 1.0, f"touch_{d}": 0.5, f"trips_{d}": 5.0}
            rows.append(row)
    return pd.DataFrame(rows)


def test_tables_treat_the_days_as_observations(results):
    left = results.groupby("day")["take_0.1"].mean() - 1.0
    table = yardstick.delay_table(results)
    assert np.isclose(table["Before fees"][1], left.mean()) and left.mean() - 12.0 < table["After regular fees"][1] < left.mean() - 11.0
    assert (table["After the best fees"] > table["After regular fees"] + 5.0).all()
    contracts = yardstick.contract_table(results, {"Kept": "take_0.1"})
    assert contracts["Kept"][1] > contracts["Kept"][0] and list(contracts["Days above zero %"]) == [100.0, 100.0]
    halves = yardstick.calendar_table(results, {"Kept": "take_0.1"})
    assert halves["Days"].sum() == 60 and halves["Kept"].is_monotonic_decreasing
    kept = yardstick.by_day(results, "take_0.1")
    lost = yardstick.fade(kept.index, kept.to_numpy())
    assert np.isclose(lost.estimate, -200.0 / kept.mean(), rtol=0.02) and lost.t < -20


def test_a_day_counts_when_half_of_the_contracts_have_a_value(results):
    results = pd.concat([results, results[results["contract"] == "A"].assign(contract="C"), results[results["contract"] == "B"].assign(contract="D")])
    results = results.reset_index(drop=True)
    third, fourth = (results["day"] == pd.Timestamp(day) for day in ("2023-08-02", "2023-08-17"))
    results.loc[third & results["contract"].isin(["B", "D"]), "take_0.1"] = np.nan
    results.loc[fourth & (results["contract"] != "A"), "take_0.1"] = np.nan
    days = yardstick.by_day(results, "take_0.1")
    assert len(days) == 59 and pd.Timestamp("2023-08-17") not in days.index
    assert np.isclose(days["2023-08-02"], results.loc[third & results["contract"].isin(["A", "C"]), "take_0.1"].mean())
    assert len(yardstick.by_day(results.assign(empty=np.nan), "empty")) == 0


def test_correlations_add_the_days_first():
    rng, rows, pairs = np.random.default_rng(1), [], []
    for day in pd.date_range("2023-07-03", periods=5, freq="15D"):
        x = rng.normal(day.day / 10, 1, 300)
        y = x * 0.5 + rng.normal(0, 1, 300)
        pairs.append(np.stack([x, y]))
        sums = {"n": 300, "x": x.sum(), "y": y.sum(), "xx": x @ x, "yy": y @ y, "xy": x @ y, "hits": 0, "moves": 0}
        rows.append({"contract": "A", "day": day} | {f"{name}_{h}": value for h in arena.HORIZONS for name, value in sums.items()})
    assert np.isclose(yardstick.correlations(pd.DataFrame(rows))[1], np.corrcoef(np.concatenate(pairs, axis=1))[0, 1])
