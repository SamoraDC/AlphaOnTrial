"""Decay measures and verdict rules: every word needs evidence."""

import math
from collections import Counter

import numpy as np
import pytest

from paperlab import decay, stats


def make(estimate, error=0.1, n=300, freedom=stats.ALWAYS):
    return stats.make_test(estimate, error, n, freedom)


@pytest.mark.parametrize("life,start,end", [(3.0, 0.0, 10.0), (10.0, 0.0, 25.0), (50.0, 0.0, 5.0), (10.0, 9.0, 10.0), (4.0, 2.0, 30.0)])
def test_half_life_is_recovered_from_a_true_exponential(life, start, end):
    t = np.linspace(start, end, 200_001)
    kept = np.trapezoid(0.5 ** (t / life), t) / (end - start)
    assert decay.half_life(kept, start, end) == pytest.approx(life, rel=1e-4)


@pytest.mark.parametrize("kept,answer", [(1.2, math.inf), (1.0, math.inf), (-0.1, 0.0), (0.0, 0.0), (1 - 1e-15, math.inf)])
def test_half_life_limits(kept, answer):
    assert decay.half_life(kept, 0.1, 10) == answer


def test_half_life_never_fails_close_to_its_limits():
    values = [decay.half_life(k, 0.1, 10) for k in (1e-12, 1e-7, 1e-3, 0.5, 1 - 1e-6, 1 - 1e-9)]
    assert values == sorted(values) and values[0] >= 0


def test_compare_reports_a_consistent_story():
    out = decay.compare(make(1.0), make(0.4), 0.0, 20.0)
    assert out["kept"] == pytest.approx(0.4)
    assert out["kept_interval"][0] < 0.4 < out["kept_interval"][1]
    assert out["half_life_interval"][0] < out["half_life_years"] < out["half_life_interval"][1]
    assert out["drop"] == pytest.approx(0.6) and out["drop_t"] == pytest.approx(0.6 / math.hypot(0.1, 0.1))
    assert out["power"] == pytest.approx(1.0) and out["power_of_halving"] == pytest.approx(stats.power(0.5, make(0, math.hypot(0.1, 0.1)), 0.9))


def test_compare_without_an_effect_to_start_from():
    out = decay.compare(make(-0.2), make(0.4), 0.0, 20.0)
    assert out["kept"] is None and out["half_life_years"] is None and out["power"] is None and out["power_of_halving"] is None


@pytest.mark.parametrize("before,after,verdict", [
    (make(1.0), make(0.9), decay.HOLDS),
    (make(1.0), make(0.5), decay.DECAYED),
    (make(1.0), make(0.75, error=0.02), decay.DECAYED),
    (make(1.0), make(0.1), decay.MOSTLY_GONE),
    (make(1.0, error=0.3), make(0.6, error=0.25), decay.POSITIVE),
    (make(1.0), make(0.54, error=0.277), decay.INCONCLUSIVE),  # 0 to 108 percent left is not "gone"
    (make(1.0), make(0.5, error=0.6), decay.INCONCLUSIVE),
    (make(1.0), make(-0.5), decay.REVERSED),
    (make(0.1), make(2.0), decay.NO_BASE),  # nothing was there in the sample
    (make(-0.59, error=0.095), make(0.5), decay.NO_BASE),
    (make(-0.5), make(-0.5), decay.NO_BASE),  # nothing turned round
    (make(1.0), make(0.9, n=1, error=0.0), decay.TOO_FEW),
    (make(1.0), make(0.9, n=23), decay.TOO_FEW),
    (make(1.0), make(0.3, freedom=3), decay.INCONCLUSIVE),  # t = 3 with three degrees of freedom
])
def test_verdict_after_the_sample(before, after, verdict):
    assert decay.judge_after(before, after) == verdict


@pytest.mark.parametrize("published,after,verdict", [
    (65.0, make(60.0, error=2.0), decay.PRESENT),
    (65.0, make(5.0, error=1.0), decay.PRESENT),  # smaller elsewhere is not decay
    (65.0, make(2.0, error=2.0), decay.ABSENT),
    (65.0, make(20.0, error=15.0), decay.INCONCLUSIVE),
    (None, make(2.0, error=2.0), decay.INCONCLUSIVE),
    (65.0, make(-20.0, error=5.0), decay.REVERSED),
    (65.0, make(2.0, error=0.0), decay.TOO_FEW),
])
def test_verdict_in_another_market(published, after, verdict):
    assert decay.judge_elsewhere(published, after) == verdict


@pytest.mark.parametrize("published,published_t,ours,verdict", [
    (1.0, 4.0, make(0.9), decay.REPRODUCED),
    (-1.0, -4.0, make(0.9), decay.REPRODUCED),
    (1.0, 4.0, make(0.5), decay.PARTLY),
    (1.0, 4.0, make(0.9, error=0.8), decay.PARTLY),
    (1.0, 1.2, make(0.9, error=0.8), decay.REPRODUCED),  # the paper's own number was not significant either
    (1.0, None, make(0.8, error=2.0), decay.PARTLY),  # without a published t ours must be clear
    (1.0, 1.2, make(0.001, error=0.8), decay.NOT_REPRODUCED),
    (1.0, None, make(3.0), decay.PARTLY),
    (1.0, 4.0, make(0.2, error=0.8), decay.NOT_REPRODUCED),
    (1.0, 4.0, make(-0.9), decay.NOT_REPRODUCED),
    (1.0, 4.0, None, decay.NOT_TESTABLE),
])
def test_verdict_on_the_reproduction(published, published_t, ours, verdict):
    assert decay.judge_reproduction(published, published_t, ours) == verdict


@pytest.mark.parametrize("net,verdict", [
    (make(0.3), decay.TRADABLE), (make(0.1), decay.NOT_SHOWN), (make(-0.3), decay.LOSES), (None, decay.NOT_A_STRATEGY),
    (make(0.3, n=0), decay.TOO_FEW),
])
def test_verdict_on_trading(net, verdict):
    assert decay.judge_tradable(net) == verdict


@pytest.mark.parametrize("share,wrong,limit", [
    (1.0, {decay.DECAYED, decay.MOSTLY_GONE, decay.REVERSED}, 0.09),
    (0.5, {decay.HOLDS, decay.MOSTLY_GONE, decay.REVERSED}, 0.12),
    (0.0, {decay.HOLDS, decay.DECAYED, decay.POSITIVE}, 0.05),
])
def test_wrong_words_are_rare_when_the_truth_is_known(share, wrong, limit):
    """The precision of the momentum study: t of 5.5 in 300 months, 442 later months."""
    rng, mean = np.random.default_rng(3), 5.5 / math.sqrt(300)
    said = Counter(decay.judge_after(stats.mean_test(mean + rng.standard_normal(300)),
                                     stats.mean_test(share * mean + rng.standard_normal(442))) for _ in range(800))
    assert sum(said[w] for w in wrong) / 800 < limit, said
