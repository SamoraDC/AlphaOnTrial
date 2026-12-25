"""The rules of the catalogue on made-up markets: none looks ahead, and each does what its section says."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

FILE = Path(__file__).resolve().parents[2] / "papers" / "trading-strategies-151" / "replicate.py"
spec = importlib.util.spec_from_file_location("trading_strategies_151", FILE)
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)
rules = code.rules
DAYS = pd.date_range("2020-01-01", periods=420)


def market(close: np.ndarray, value: np.ndarray = None, carry: np.ndarray = None, member: np.ndarray = None) -> "rules.Market":
    days, names = DAYS[: len(close)], [f"C{k:02d}" for k in range(close.shape[1])]
    frame = lambda x: pd.DataFrame(x, days, names)  # noqa: E731
    before = np.vstack([close[:1], close[:-1]])
    member = np.ones(close.shape, bool) if member is None else member
    returns = frame(close).pct_change(fill_method=None)
    return rules.Market(frame(close), frame(np.maximum(close, before) * 1.01), frame(np.minimum(close, before) * 0.99),
                        frame(np.full(close.shape, 1e6) if value is None else value), frame((1e6 if value is None else value) / close), frame(np.zeros(close.shape) if carry is None else carry),
                        frame(member), returns, returns.mean(axis=1).fillna(0.0))


def noise(rows: int = 400, columns: int = 24, seed: int = 5):
    rng = np.random.default_rng(seed)
    common = rng.normal(0.0, 0.02, (rows, 1)) * rng.uniform(0.5, 1.5, columns)
    close = 20.0 * np.exp(np.cumsum(common + rng.normal(0.0, 0.03, (rows, columns)), axis=0))
    close[: rows // 3, :3] = np.nan  # three contracts that begin later
    close[-30:, 3] = np.nan  # and one that ends
    return close, np.exp(rng.normal(14.0, 1.0, close.shape)), rng.normal(0.0, 1e-4, close.shape), np.isfinite(close) & (rng.random(close.shape) < 0.97)


@pytest.fixture(scope="module")
def whole():
    return noise()


@pytest.mark.parametrize("rule", rules.RULES, ids=lambda rule: rule.name)
def test_no_rule_looks_ahead_and_none_uses_more_than_the_capital(whole, rule):
    full = rule.weights(market(*whole))
    size = full.abs().sum(axis=1)
    assert full.notna().all().all() and size.max() <= 1.0 + 1e-9 and size.iloc[-60:].max() > 0
    for end in (300, 353):
        changed = [np.where(np.arange(len(x))[:, None] < end, x, x[::-1]) if x.dtype != bool else x for x in whole]
        pd.testing.assert_frame_equal(rule.weights(market(*changed)).iloc[:end], full.iloc[:end], atol=1e-9)


def test_winners_are_bought_and_losers_sold():
    drift = np.linspace(-0.01, 0.01, 20)
    rng = np.random.default_rng(1)
    m = market(np.exp(np.cumsum(drift + rng.normal(0.0, 1e-4, (400, 20)), axis=0)))
    for rule in rules.RULES:
        if rule.number in ("3.1", "4.1.1", "4.1.2", "4.2", "10.4", "4.6", "3.11", "3.12", "3.13", "8.1"):
            last = rule.weights(m).iloc[-1]
            assert last.iloc[-1] > 0 and last.iloc[0] <= 0 and last.idxmax() in m.close.columns[10:], rule.name
    last = rules.price_momentum(m).iloc[-1]
    assert np.allclose(last.iloc[[0, 1, 18, 19]], [-0.25, -0.25, 0.25, 0.25])


def test_the_side_of_three_averages_lasts_until_the_two_short_ones_cross():
    enter = np.array([[1.0], [0.0], [0.0], [0.0], [-1.0], [0.0]])
    stay_long, stay_short = np.array([[True], [True], [False], [False], [False], [False]]), np.array([[False], [False], [False], [True], [True], [True]])
    assert list(rules.state(enter, stay_long, stay_short)[:, 0]) == [1.0, 1.0, 0.0, 0.0, -1.0, -1.0]


def test_the_smooth_part_is_that_of_hodrick_and_prescott():
    from statsmodels.tsa.filters.hp_filter import hpfilter
    prices = 100.0 + np.cumsum(np.random.default_rng(2).normal(0.0, 1.0, len(rules.HP)))
    smooth = hpfilter(prices, lamb=100.0 * 365.0**2)[1]
    assert np.isclose(rules.HP @ prices, smooth[-10:].mean() - smooth[-30:].mean(), rtol=1e-4)
    table = pd.DataFrame({"A": np.r_[prices, 1.0]})
    assert np.isclose(rules.weighted(table, rules.HP[::-1])["A"].iloc[-2], rules.HP @ prices) and rules.weighted(table, rules.HP[::-1])["A"].notna().sum() == 2


def test_the_exponential_average_has_the_weights_of_equation_320():
    prices = np.random.default_rng(3).normal(50.0, 1.0, (40, 1))
    share = (29.0 / 31.0) ** np.arange(30)
    direct = (share * prices[-31:-1, 0][::-1]).sum() / share.sum()  # from the day before the price of now
    average = rules.before(rules.weighted(pd.DataFrame(prices), share / share.sum())).iloc[-1, 0]
    assert np.isclose(average, direct) and rules.one_exponential(market(prices)).iloc[-1, 0] == np.sign(prices[-1, 0] - direct)


def test_the_price_of_now_is_not_in_the_average_it_is_compared_with():
    m = market(np.arange(1.0, 121.0)[:, None])
    assert rules.before(rules.sma(m.close, 30)).iloc[-1, 0] == np.arange(90.0, 120.0).mean()
    assert rules.one_average(m).iloc[-1, 0] == 1.0 and rules.one_average(m).iloc[29, 0] == 0.0 and rules.one_average(m).iloc[30, 0] == 1.0


def test_skewness_uses_fifths(whole):
    m = market(*whole)
    chosen = rules.ends(-m.returns.rolling(84, min_periods=84).skew(), m, 0.2).iloc[-1]
    assert (chosen > 0).sum() == (chosen < 0).sum() == np.floor(0.2 * m.member.iloc[-1].where(m.returns.iloc[-84:].notna().all()).sum())
    pd.testing.assert_series_equal(rules.low_skewness(m).iloc[-1] > 0, rules.kept(rules.ends(-m.returns.rolling(84, min_periods=84).skew(), m, 0.2), 7).iloc[-1] > 0)


def test_the_mixture_with_the_smallest_variance_waits_for_both(whole):
    m = market(*whole)
    one, two, both = rules.price_momentum(m), rules.carry(m), rules.momentum_and_carry(m)
    first = np.flatnonzero((one != 0).any(axis=1))[0]
    share = lambda t: ((both - two).iloc[t] @ (one - two).iloc[t]) / ((one - two).iloc[t] @ (one - two).iloc[t])  # noqa: E731
    assert np.isclose(share(first + 40), 0.5) and not np.isclose(share(first + 100), 0.5)
    past = [(w.shift(1) * (m.returns + m.carry).fillna(0.0)).sum(axis=1).iloc[first + 17: first + 101] for w in (one, two)]
    va, vb, cov = past[0].var(), past[1].var(), past[0].cov(past[1])
    assert np.isclose(share(first + 100), np.clip((vb - cov) / (va + vb - 2.0 * cov), 0.0, 1.0))


def test_pivot_and_channel():
    close = np.full((60, 1), 10.0)
    close[-1] = 10.05  # above the centre of the day before (10) and below its resistance (10.1)
    assert rules.pivot(market(close)).iloc[-1, 0] == 1.0
    close[-1] = 10.2  # beyond the resistance
    assert rules.pivot(market(close)).iloc[-1, 0] == 0.0
    path = 10.0 + np.sin(np.arange(200) / 9.0)[:, None]
    held = rules.channel(market(path)).iloc[:, 0]
    assert held.iloc[np.argmin(path[100:160]) + 101] == 1.0 and held.iloc[np.argmax(path[100:160]) + 101] == -1.0


def test_reversal_is_proportional_and_neutral(whole):
    m = market(*whole)
    day = np.log1p(m.returns).where(m.member).iloc[-1]
    wanted = -(day - day.mean())
    assert np.allclose(rules.one_group(m).iloc[-1], (wanted / wanted.abs().sum()).fillna(0.0))
    line, size = rules.against_market(m, 60), np.log(m.value.rolling(30, min_periods=30).mean())
    weights = rules.weighted_regression(m).iloc[-1]
    assert abs(weights.sum()) < 1e-9 and abs((weights * line["slope"].iloc[-1]).sum()) < 1e-9 and abs((weights * size.iloc[-1]).sum()) < 1e-9
    for rule in rules.RULES:
        if rule.family == "reversal" and rule.name != "Channel of 20 days":
            assert abs(rule.weights(m).iloc[-1].sum()) < 1e-9, rule.name


def test_the_optimal_portfolio_beats_every_neighbour(whole):
    m = market(*whole)
    weights, line = rules.optimised(m).iloc[-1], rules.against_market(m, 60)
    use = weights != 0
    slope, rest = line["slope"].iloc[-1][use].to_numpy(), line["rest"].iloc[-1][use].to_numpy()
    covariance = m.index.iloc[-60:].var() * np.outer(slope, slope) + np.diag(rest)
    day = np.log1p(m.returns.iloc[-1][use]).to_numpy()
    ratio = lambda w: -(day - day.mean()) @ w / np.sqrt(w @ covariance @ w)  # noqa: E731
    best, rng = ratio(weights[use].to_numpy()), np.random.default_rng(4)
    for _ in range(200):
        step = rng.normal(0.0, 0.01, use.sum())
        assert ratio(weights[use].to_numpy() + step - step.mean()) <= best + 1e-12


def test_pairs_are_formed_by_the_highest_correlation():
    related = np.array([[1.0, 0.2, 0.9, 0.1, 0.0], [0.2, 1.0, 0.8, 0.5, 0.0], [0.9, 0.8, 1.0, 0.3, 0.0], [0.1, 0.5, 0.3, 1.0, 0.0], [0.0, 0.0, 0.0, 0.0, 1.0]])
    names = rules.closest(related)
    assert names[0] == names[2] == 1 and names[1] == names[3] == 2 and names[4] == 0


def test_the_side_that_is_paid_is_taken(whole):
    close, value, _, member = whole
    carry = np.tile(np.linspace(-1e-4, 3e-4, close.shape[1]), (len(close), 1))
    m = market(close, value, carry, np.isfinite(close))
    high, all_together = rules.carry(m).iloc[-1], rules.market_carry(m).iloc[-1]
    assert high.iloc[-1] > 0 > high.iloc[0] and (all_together[np.isfinite(close[-1])] > 0).all() and (rules.market_carry(market(close, value, -carry, member)).iloc[-1] <= 0).all()


def test_neighbours_find_a_pattern_that_repeats():
    path = 10.0 + np.sin(2.0 * np.pi * np.arange(400) / 25.0)  # in a cycle of 25 days the two averages tell every day apart
    m = market(np.column_stack([path] * 2), np.exp(np.column_stack([path] * 2)))
    side = rules._like_today(np.stack([x.to_numpy()[:, 0] for x in (rules.sma(m.value, 10).shift(1), rules.sma(m.close, 10).shift(1), rules.sma(m.close, 30).shift(1))], axis=-1),
                             (m.close.shift(-5) / m.close - 1.0).to_numpy()[:, 0], np.arange(400), 5, 100, 10)
    ahead = np.sign(path[205:] - path[200:-5])
    assert (side[200:395] == ahead)[np.abs(path[205:] - path[200:-5]) > 0.2].all()


def test_the_combination_follows_the_eleven_steps():
    rng = np.random.default_rng(7)
    earned = rng.normal(0.001, 0.01, (120, 30)) * np.linspace(0.5, 2.0, 30)
    r = earned[-20:][::-1].T  # rules by days, the newest day first
    x = r - r.mean(axis=1, keepdims=True)
    sigma = np.sqrt((x**2).sum(axis=1) / 19)
    y = (x / sigma[:, None])[:, :19]
    loads = np.array([[y[i, s] - y[:, s].mean() for s in range(18)] for i in range(30)])
    expected = earned[-84:].mean(axis=0) / sigma
    rest = expected - loads @ np.linalg.pinv(loads) @ expected
    wanted = rest / sigma / np.abs(rest / sigma).sum()
    assert np.allclose(rules.together(earned), wanted) and np.isclose(np.abs(rules.together(earned)).sum(), 1.0)
    earned[-1, :11] = np.nan  # too few rules are left
    assert (rules.together(earned) == 0).all() and (rules.together(earned[:50]) == 0).all()


def test_the_average_ratio_counts_every_rule_once():
    days = DAYS[:300]
    x = pd.DataFrame(np.random.default_rng(8).normal(0.001, 0.01, (300, 5)), days)
    x.iloc[:250, 4] = np.nan  # fewer than 60 days: left out
    test = code.average_sharpe(x, np.ones(300, bool))
    direct = x.iloc[:, :4].mean() / x.iloc[:, :4].std(ddof=0) * np.sqrt(365.0)
    assert np.isclose(test.estimate, direct.mean()) and test.n == 300


def made_up_board(rows: int = 300, columns: int = 170) -> "code.board.Board":
    rng = np.random.default_rng(11)
    days, names = pd.date_range("2021-01-02", periods=rows), ["USDCUSDT", *(f"C{k:03d}USDT" for k in range(1, columns))]
    close = 20.0 * np.exp(np.cumsum(rng.normal(0.0, 0.03, (rows, columns)), axis=0))
    frame = lambda x: pd.DataFrame(np.broadcast_to(x, close.shape).copy(), days, names)  # noqa: E731
    value = np.exp(np.linspace(20.0, 10.0, columns)) * np.ones((rows, 1))
    return code.board.Board(frame(close), frame(close * 1.01), frame(close * 0.99), frame(close), frame(value / close), frame(value), frame(value / 2),
                            frame(1e-4), frame(1e-4), {5: frame(close), 60: frame(close)})


def test_a_result_has_the_date_on_which_it_is_known():
    b = made_up_board(rows=5, columns=2)
    weights = pd.DataFrame(0.0, b.close.index, b.close.columns)
    weights.iloc[2, 1] = 1.0
    out = code.result(weights, b, pd.DataFrame(5.0, b.close.index, b.close.columns))
    assert list(out.index) == list(b.close.index[1:]) and out["net"].iloc[:2].isna().all()
    assert np.isclose(out["long"].iloc[2], b.close.iloc[3, 1] / b.close.iloc[2, 1] - 1.0) and np.isclose(out["cost"].iloc[2], 5e-4) and np.isclose(out["funding"].iloc[2], -1e-4)
    value = b.close.iloc[3, 1] / b.close.iloc[2, 1]
    assert np.isclose(out["net"].iloc[3], -5e-4 * value / (value - 1e-4))  # sold a day later; the funding it paid came out of the capital


def test_a_coin_worth_a_dollar_never_takes_part_and_the_three_groups_do_not_mix():
    study = code.Study(FILE.parent)
    taking_part = code.members(study, made_up_board())
    names = {name: set(member.columns) for name, member in taking_part.items()}
    assert {name: int(member.iloc[-1].sum()) for name, member in taking_part.items()} == {"design": 50, "more": 25, "less": 100}
    assert "USDCUSDT" not in set().union(*names.values()) and names["more"] < names["design"] and not names["design"] & names["less"]


def test_no_portfolio_uses_what_comes_after_its_midnight(monkeypatch):
    """The rules, the mixes and the combination of 3.20: other prices after midnight 200, and at five past, change no order up to then."""
    study, now, found = code.Study(FILE.parent), 200, []
    original = code.board.trade
    for changed in (False, True):
        b = made_up_board(rows=now + 5, columns=80)
        if changed:
            for table in b[:-1]:
                table.iloc[now + 1:] *= np.linspace(0.5, 2.0, 80)
            for table in b.later.values():
                table.iloc[now:] *= np.linspace(0.5, 2.0, 80)
        orders: list = []
        monkeypatch.setattr(code.board, "board", lambda *_, b=b, **__: b)
        monkeypatch.setattr(code.board, "trade", lambda weights, *rest, orders=orders: (orders.append(weights.iloc[: now + 1]), original(weights, *rest))[1])
        code._everything.cache_clear()
        r = code.everything(study)
        assert r.combined["turnover"].iloc[now - 1] > 0
        found.append(orders)
    code._everything.cache_clear()
    assert len(found[0]) == len(found[1])
    for one, two in zip(*found):
        pd.testing.assert_frame_equal(one, two, atol=1e-9)
