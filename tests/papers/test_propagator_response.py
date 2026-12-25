"""The estimators of papers/propagator-response on made-up markets of which the answer is known."""

import numpy as np
import pandas as pd
import pytest
from scipy.linalg import solve_toeplitz
from scipy.signal import fftconvolve, lfilter

from paperlab import arena, stats
from paperlab.study import Study

STUDY = Study("propagator-response")
flow = STUDY.module("flow")


LEAN = 0.75 * np.arange(1, 201.0) ** -1.2 / np.sum(np.arange(1, 201.0) ** -1.2)


def persistent_signs(size: int, seed: int, weights: np.ndarray = LEAN) -> np.ndarray:
    """Signs whose chance leans on a sum of old signs with weights that fade slowly, newest first."""
    rng, past = np.random.default_rng(seed), len(weights)
    sign, draw, newest_last = np.zeros(size + past), rng.random(size + past), weights[::-1].copy()
    sign[:past] = rng.choice([-1.0, 1.0], past)
    for n in range(past, size + past):
        sign[n] = 1.0 if draw[n] < 0.5 + 0.5 * newest_last @ sign[n - past:n] else -1.0
    return sign[past:]


@pytest.fixture(scope="module")
def signs() -> np.ndarray:
    return persistent_signs(120_000, 1)


def prices(change_of_signs: np.ndarray, seed: int, noise: float = 1.0) -> np.ndarray:
    news = np.random.default_rng(seed).normal(0.0, noise, len(change_of_signs))
    return np.append(0.0, np.cumsum(change_of_signs + news))[:-1]  # p[n] is the price before trade n


def test_lagged_is_the_slow_average():
    rng = np.random.default_rng(0)
    a, b = rng.normal(size=50), rng.normal(size=50)
    slow = [np.mean([a[n + k] * b[n] for n in range(50 - k)]) for k in range(8)]
    np.testing.assert_allclose(flow.lagged(a, b, 7), slow)


def test_exponent_of_a_power_law():
    k = np.arange(1, 1001.0)
    assert flow.exponent(0.2 * k ** -0.24, 10, 1000) == pytest.approx(0.24, abs=0.005)
    assert flow.exponent((20.0 + k) ** -0.42, 10, 1000, 20.0) == pytest.approx(0.42, abs=0.005)
    noisy = 0.2 * k ** -0.7 + np.random.default_rng(3).normal(0.0, 0.01, 1000)  # many values below zero
    assert (noisy < 0).any() and flow.exponent(noisy, 10, 1000) == pytest.approx(0.7, abs=0.1)
    assert np.isnan(flow.exponent(-k, 10, 1000))


def test_the_balanced_propagator_of_a_pure_power_law_has_the_exponent_of_the_paper():
    k = np.arange(1, 2001.0)
    for gamma in (0.24, 0.5):
        C = np.append(1.0, 0.2 * k ** -gamma)
        beta = flow.exponent(flow.balanced(C), 10, 1000)
        assert 2.0 * beta + gamma == pytest.approx(1.0, abs=0.02)


def test_the_propagator_comes_back_from_the_correlations():
    """Equation (17): the response follows from the impact and the signs, and the impact from the response."""
    k = np.arange(2001.0)
    C, G = np.append(1.0, 0.2 * k[1:] ** -0.24), 3.0 * (21.0 / (20.0 + k + 1.0)) ** 0.42
    K = np.diff(np.append(0.0, G))
    S = np.array([K @ C[np.abs(int(lag) - np.arange(2001))] for lag in k])
    np.testing.assert_allclose(flow.propagator(C, S), G, rtol=1e-6)


def test_the_curve_of_the_paper_gives_its_numbers():
    """The response of France Telecom doubles, its maximum lies between 100 and 1,000 trades, and by our fit its impact fades too slowly."""
    C, S = flow.power_laws(**STUDY.design["paper_curve"])
    np.testing.assert_allclose(C[[0, 1, 1000]], [1.0, 0.2, 0.2 * 1000 ** -0.24])
    R = flow.response(S) / S[0]
    assert R[999] == pytest.approx(2.0, abs=0.05) and 100 < np.argmax(R) + 1 < 1000
    assert flow.permanent(C)[999] == pytest.approx(51.0, abs=0.5) and flow.hidden(C, S, 1000) == pytest.approx(96.0, abs=0.2)
    assert flow.exponents(C, S, 10, 1000, 20.0)["gap"] == pytest.approx(0.06, abs=0.002)
    assert flow.response(flow.power_laws(0.24, 0.2, 0.42, 20.0, past=100_000)[1])[999] / S[0] == pytest.approx(R[999], abs=0.02)


def average_day(rule: str) -> tuple:
    """Correlations of twelve made-up days, averaged as in the study: ``stays``, or ``surprise`` where only the unexpected part moves the price."""
    days = []
    for seed in range(100, 112):
        signs = persistent_signs(60_000, seed)
        expected = np.append(0.0, lfilter(LEAN, [1.0], signs)[:-1])
        days.append(flow.moments(signs, prices(0.5 * (signs - expected * (rule == "surprise")), seed + 1000, 0.3)))
    return tuple(np.mean([day[name] for day in days], axis=0) for name in ("C", "S"))


def test_permanent_impact_hides_nothing():
    C, S = average_day("stays")
    assert flow.permanent(C)[999] > 3.0
    assert flow.hidden(C, S, 1000) == pytest.approx(0.0, abs=4.0)
    found = flow.exponents(C, S, 10, 1000, 20.0)
    assert found["beta"] == pytest.approx(0.0, abs=0.03) and found["gap"] > 0.15


def test_a_price_moved_by_surprises_is_in_balance():
    """One day of this length has an error of 0.045 in the gap, twelve of 0.013."""
    C, S = average_day("surprise")
    assert flow.response(S)[999] / S[0] == pytest.approx(1.0, abs=0.5)  # its error is about 0.13; an impact that stays gives more than 3
    assert flow.hidden(C, S, 1000) == pytest.approx(100.0 * (1.0 - 1.0 / flow.permanent(C)[999]), abs=6.0)
    found = flow.exponents(C, S, 10, 1000, 20.0)
    assert found["gap"] == pytest.approx(0.0, abs=0.04)
    assert found["sum"] > 1.15  # in exact balance: why the study compares beta with beta_c and not the sum with 1


def made_up_day(monkeypatch, signs: np.ndarray, price: np.ndarray) -> None:
    time = np.linspace(100.0, 86_399_000.0, len(signs))
    day = flow.Trades(time, signs, price, price, np.full(len(signs), 0.1))
    monkeypatch.setattr(flow, "trades", lambda symbol, date: day)


def test_forecasts_are_judged_out_of_sample(monkeypatch, signs):
    made_up_day(monkeypatch, signs, prices(0.5 * signs, 5, 0.2))
    stays = flow.judged("X", "2023-01-19")
    assert stays["flow_100"] > 5.0 and stays["price_100"] > 5.0  # impact stays: whoever knows the orders knows the price
    assert stays["stays_100"] == pytest.approx(stays["price_100"], abs=2.0)
    assert stays["expected_100"] > stays["surprise_100"] and stays["hit"] > 55.0
    assert stays["surprise_1"] == pytest.approx(stays["expected_1"], abs=0.01)
    made_up_day(monkeypatch, signs, prices(0.5 * signs, 5, 3.0))
    news = flow.judged("X", "2023-01-19")  # impact stays and news hide it: orders are foreseen better than prices, and yet nothing fades
    assert news["flow_100"] - news["price_100"] > 5.0 and news["price_100"] == pytest.approx(news["stays_100"], abs=2.0)
    made_up_day(monkeypatch, signs, prices(0.0 * signs, 6))
    chance = flow.judged("X", "2023-01-19")
    assert chance["price_100"] < 0.5 and chance["flow_100"] == pytest.approx(stays["flow_100"])


def test_a_surprise_moves_the_next_price_more_also_with_the_curve_of_the_paper(monkeypatch):
    """One trade later the sign of the difference is that of exact balance; a hundred trades later it is not."""
    signs = persistent_signs(600_000, 2, solve_toeplitz(np.append(1.0, 0.2 * np.arange(1, 2000.0) ** -0.24), 0.2 * np.arange(1, 2001.0) ** -0.24))
    impact = (21.0 / (20.0 + np.arange(1.0, 600_001.0))) ** 0.42
    made_up_day(monkeypatch, signs, prices(fftconvolve(signs, np.diff(impact, prepend=0.0))[:len(signs)], 5, 0.2))
    found = flow.judged("X", "2023-01-19")
    assert found["surprise_1"] > found["expected_1"] + 0.1 and found["surprise_100"] < found["expected_100"] - 0.1
    assert found["price_100"] > found["stays_100"] + 1.0


def test_the_weights_are_those_of_a_regression(signs):
    price = prices(0.5 * signs, 7)
    w, start = flow.learn(signs, price), 200
    n = np.arange(start, len(signs) - 10)
    past = np.column_stack([signs[n - 1 - k] for k in range(flow.PAST)])
    slow = np.linalg.lstsq(past, price[n + 10] - price[n], rcond=None)[0]
    np.testing.assert_allclose(w.price[10], slow, atol=0.02)
    guess = flow.apply(w.price[10], signs)
    assert guess[n[0] - 1] == pytest.approx(past[0] @ w.price[10])


def test_the_signal_knows_nothing_later(monkeypatch, signs):
    """Other orders after 15:00 must not change the signal before."""
    size = 864_000
    table = pd.DataFrame({"last": np.full(size, 50)})
    empty = np.full(size, 1.0)
    m = arena.Market("X", pd.Timestamp("2023-01-19"), "linear", empty, empty, empty, empty, empty, empty > 0, table)
    price, cut = prices(0.5 * signs, 8), int(np.searchsorted(np.linspace(100.0, 86_399_000.0, len(signs)), 54_000_000.0))
    made_up_day(monkeypatch, signs, price)
    whole = flow.signal("flow", 100)(m)
    made_up_day(monkeypatch, np.append(signs[:cut], -signs[cut:]), np.append(price[:cut], price[cut:] * 2.0))
    changed = flow.signal("flow", 100)(m)
    assert np.isnan(whole[:432_000 + 3_000]).all() and np.isfinite(whole[435_000:]).all()
    np.testing.assert_array_equal(whole[:540_000], changed[:540_000])
    assert (whole[540_100:] != changed[540_100:]).any()


def test_leaving_out_days_gives_the_error_of_a_mean(monkeypatch):
    """For a number that is an average of the days, the error must be that of ``mean_test``."""
    code = STUDY.module("replicate")
    rng = np.random.default_rng(9)
    days = pd.date_range("2023-01-19", periods=40, freq="15D")
    first = rng.normal(5.0, 1.0, (1, 40, 1))
    monkeypatch.setattr(code, "moments", lambda study: code.Moments(("A",), days, first, first, first, first, np.full((1, 40), 1e5)))
    monkeypatch.setattr(code, "numbers", lambda study, c, own: {"mean": first[c, list(own), 0].mean()})
    found = code.pooled_effect(STUDY, "x", "mean").estimate(np.ones(40, bool))
    plain = stats.mean_test(first[0, :, 0])
    assert found.estimate == pytest.approx(plain.estimate) and found.std_error == pytest.approx(plain.std_error, rel=0.05)
