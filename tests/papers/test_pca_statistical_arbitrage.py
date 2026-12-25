"""The score, the hedge and the rule of Avellaneda and Lee on made-up markets with a known middle, or with none."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

FILE = Path(__file__).resolve().parents[2] / "papers" / "pca-statistical-arbitrage" / "replicate.py"
spec = importlib.util.spec_from_file_location("pca_statistical_arbitrage", FILE)
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)
residuals = code.residuals


def market(steps: int, contracts: int = 30, back: float = 0.8, seed: int = 3):
    """Returns with one strong and one weak common factor and a residual price that keeps the part ``back`` of its distance to zero."""
    rng = np.random.default_rng(seed)
    common = rng.normal(0.0, 0.04, (steps, 1)) * rng.uniform(0.6, 1.4, contracts) + rng.normal(0.0, 0.01, (steps, 1)) * rng.normal(0.0, 1.0, contracts)
    price = np.zeros((steps + 1, contracts))
    for t in range(steps):
        price[t + 1] = back * price[t] + rng.normal(0.0, 0.02, contracts)
    index = pd.date_range("2020-01-01", periods=steps)
    return pd.DataFrame(common + np.diff(price, axis=0), index, [f"C{k}" for k in range(contracts)]), price[1:]


def test_the_score_finds_the_distance_from_the_middle_and_half_of_it_is_old():
    returns, price = market(400)
    seen = {"with": [], "without": [], "today": [], "both ends": []}
    for t in range(100, 400, 5):
        window, usual = returns.to_numpy()[t - 59: t + 1], 0.02 / np.sqrt(1.0 - 0.8**2)
        got = residuals.scores(window)
        assert got.factors <= 2 and 1.0 < np.median(got.time) < 9.0  # the truth is -1 / log(0.8) = 4.5
        seen["with"].append(got.score)
        seen["without"].append(residuals.scores(window, drift=False).score)
        middle = price[t - 59: t + 1].mean(axis=0)
        seen["today"].append((price[t] - middle) / usual)
        seen["both ends"].append(((price[t] + price[t - 60]) / 2.0 - middle) / usual)
    frame = pd.DataFrame({name: np.concatenate(values) for name, values in seen.items()}).dropna()
    assert len(frame) > 0.9 * 1800
    related = frame.corr()
    assert related.loc["with", "both ends"] > 0.65 and related.loc["with", "both ends"] > related.loc["with", "today"] + 0.1
    assert related.loc["without", "today"] > 0.6 and related.loc["without", "today"] > related.loc["without", "both ends"] + 0.1
    assert frame["today"][frame["with"] < -1.25].mean() < -0.5 and frame["today"][frame["with"] > 1.25].mean() > 0.5


def test_the_hedge_leaves_no_common_move():
    returns = market(60)[0].to_numpy()
    got = residuals.scores(returns, explained=None, fixed=3)
    side = np.where(np.arange(30) % 4 == 0, 1.0, np.where(np.arange(30) % 4 == 1, -1.0, 0.0))
    held = side - side @ got.hedge
    y = (returns - returns.mean(axis=0)) / returns.std(axis=0, ddof=1)
    factors = returns @ (np.linalg.svd(y, full_matrices=False)[2][:3].T / returns.std(axis=0, ddof=1)[:, None])
    result = returns @ held
    assert np.allclose((factors - factors.mean(axis=0)).T @ result, 0.0, atol=1e-10) and abs(result.std()) > 0


def test_a_position_opens_far_from_the_middle_and_closes_near_it():
    path = [-1.0, -1.3, -0.9, -0.51, -0.49, 0.2, 1.24, 1.26, 0.8, 0.74, 1.3, -1.4, np.nan, -1.2]
    now, seen = np.zeros(1), []
    for score in path:
        now = residuals.side(now, np.array([score]))
        seen.append(now[0])
    assert seen == [0.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, -1.0, -1.0, 0.0, -1.0, 1.0, 0.0, 0.0]


def test_nothing_is_known_before_its_day():
    returns, _ = market(160, seed=5)
    returns.iloc[:70, 2] = np.nan  # begins later
    member = pd.DataFrame(np.random.default_rng(6).random(returns.shape) < 0.95, returns.index, returns.columns)
    held, _ = residuals.positions(returns, member, 0.02)
    changed = returns.copy()
    changed.iloc[120:] = changed.iloc[120:].to_numpy()[::-1]
    pd.testing.assert_frame_equal(residuals.positions(changed, member, 0.02)[0].iloc[:120], held.iloc[:120])
    assert (held.iloc[:60] == 0).all().all() and (held.iloc[60:].abs().sum(axis=1) > 0).mean() > 0.9


@pytest.mark.parametrize("back, wins", [(0.8, True), (1.0, False)])
def test_the_rule_earns_where_prices_come_back_and_nothing_on_a_random_walk(back, wins):
    returns, _ = market(1500, back=back, seed=8)
    held, seen = residuals.positions(returns, pd.DataFrame(True, returns.index, returns.columns), 1.0 / 30.0)
    gain = (held.shift(1) * returns).sum(axis=1).iloc[61:]
    t = gain.mean() / gain.std() * np.sqrt(len(gain))
    assert (t > 10.0) if wins else abs(t) < 3.0
    assert (seen["side"].iloc[60:] != 0).mean().mean() > 0.2  # it trades in both


def test_a_random_walk_that_is_pinned_at_both_ends_looks_as_if_it_came_back():
    rng = np.random.default_rng(9)
    for _ in range(200):
        steps = rng.normal(0.0, 1.0, 60)
        path = np.r_[0.0, np.cumsum(steps - steps.mean())]
        x, z = path[:-1], path[1:]
        slope = ((x - x.mean()) * (z - z.mean())).sum() / ((x - x.mean()) ** 2).sum()
        assert slope < 1.0 and np.isclose(slope, 1.0 - 60 * (np.diff(path) ** 2).sum() / (2.0 * (60 * (x**2).sum() - x.sum() ** 2)))


def test_random_walks_seem_to_come_back_as_fast_as_the_shares_of_the_paper():
    walks = np.random.default_rng(1).normal(0.0, 1.0, (60, 3000))
    times = residuals.scores(walks, explained=None, fixed=0).time
    quartiles = np.percentile(times[times < 30.0], [25, 50, 75])
    assert np.allclose(quartiles, [5.3, 8.1, 12.2], atol=0.4) and (times < 30.0).mean() > 0.95  # Table 3: 4.9, 7.5 and 11


def test_coins_worth_a_dollar_and_the_first_fifty_can_be_left_out():
    index, names = pd.date_range("2020-01-01", periods=5), ["USDCUSDT", "AUSDT", "BUSDT", "CUSDT"]
    b = code.board.Board(**{name: None for name in code.board.Board._fields})._replace(value=pd.DataFrame([[9.0, 3.0, 2.0, 1.0]] * 5, index, names))
    rule = {"top": 1, "days": 2, "age": 2, "pegged": ["USDC"]}
    assert list(code.members(b, rule, 0).iloc[-1]) == [True, False, False] and list(code.members(b, rule, 1).iloc[-1]) == [False, True, False]


def test_little_volume_makes_a_return_larger():
    index = pd.date_range("2020-01-01", periods=61)
    value = pd.DataFrame({"A": np.r_[np.full(60, 100.0), 50.0], "B": np.r_[np.full(60, 100.0), 400.0]}, index)
    returns = pd.DataFrame(0.01, index, ["A", "B"])
    last = code.by_volume(returns, value).iloc[-1]
    assert np.isclose(last["A"], 0.01 * (59 * 100 + 50) / 60 / 50) and np.isclose(last["B"], 0.01 * (59 * 100 + 400) / 60 / 400)
