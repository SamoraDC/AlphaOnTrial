"""Decay measures and verdict rules."""

import math

import numpy as np
import pytest

from paperlab import decay, stats


def test(estimate, error=0.1, n=300):
    return stats.make_test(estimate, error, n)


test.__test__ = False


@pytest.mark.parametrize("life,years", [(3.0, 10.0), (10.0, 25.0), (50.0, 5.0), (0.5, 30.0)])
def test_half_life_is_recovered_from_a_true_exponential(life, years):
    t = np.linspace(0, years, 200_001)
    kept = np.trapezoid(0.5 ** (t / life), t) / years
    assert decay.half_life(kept, years) == pytest.approx(life, rel=1e-4)


def test_half_life_limits():
    assert decay.half_life(1.2, 10) == math.inf
    assert decay.half_life(-0.1, 10) == 0.0
    assert decay.half_life(0.999999, 10) > 1e4


def test_compare_reports_a_consistent_story():
    out = decay.compare(test(1.0), test(0.4), years=20.0)
    assert out["kept"] == pytest.approx(0.4)
    low, high = out["kept_interval"]
    assert low < 0.4 < high
    assert out["half_life_interval"][0] < out["half_life_years"] < out["half_life_interval"][1]
    assert out["drop"] == pytest.approx(0.6) and out["drop_t"] == pytest.approx(0.6 / math.hypot(0.1, 0.1))
    assert out["power"] == pytest.approx(stats.normal_cdf(10 - 1.959964), abs=1e-6)


def test_compare_without_an_effect_to_start_from():
    out = decay.compare(test(-0.2), test(0.4), years=20.0)
    assert out["kept"] is None and out["half_life_years"] is None


@pytest.mark.parametrize("before,after,verdict", [
    (test(1.0), test(0.9), decay.HOLDS),
    (test(1.0), test(0.5), decay.DECAYED),
    (test(1.0), test(0.1), decay.VANISHED),
    (test(0.3), test(0.15), decay.INCONCLUSIVE),
    (test(1.0), test(0.5, error=0.6), decay.INCONCLUSIVE),
    (test(1.0), test(-0.5), decay.REVERSED),
    (test(0.1), test(2.0), decay.HOLDS),
])
def test_verdict_after_the_sample(before, after, verdict):
    assert decay.judge_after(before, after) == verdict


@pytest.mark.parametrize("published,published_t,ours,verdict", [
    (1.0, 4.0, test(0.9), decay.REPRODUCED),
    (-1.0, -4.0, test(0.9), decay.REPRODUCED),  # estimates are oriented, published numbers are not
    (1.0, 4.0, test(0.5), decay.PARTLY),
    (1.0, 4.0, test(0.9, error=0.8), decay.PARTLY),
    (1.0, 1.2, test(0.9, error=0.8), decay.REPRODUCED),
    (1.0, None, test(3.0), decay.PARTLY),
    (1.0, 4.0, test(0.2, error=0.8), decay.NOT_REPRODUCED),
    (1.0, 4.0, test(-0.9), decay.NOT_REPRODUCED),
    (1.0, 4.0, None, decay.NOT_TESTABLE),
])
def test_verdict_on_the_reproduction(published, published_t, ours, verdict):
    assert decay.judge_reproduction(published, published_t, ours) == verdict


def test_verdict_on_trading():
    assert decay.judge_tradable(test(0.3)) == decay.TRADABLE
    assert decay.judge_tradable(test(0.1)) == decay.NOT_TRADABLE
    assert decay.judge_tradable(None) == decay.NOT_A_STRATEGY


def test_false_verdicts_on_an_effect_that_never_existed():
    """A lucky in-sample number followed by nothing: 'holds' must be rare."""
    rng = np.random.default_rng(3)
    verdicts = []
    while len(verdicts) < 3000:
        before = test(rng.normal(0, 0.1))
        if before.t > 1.96:
            verdicts.append(decay.judge_after(before, test(rng.normal(0, 0.1))))
    above = np.mean([v in (decay.HOLDS, decay.DECAYED) for v in verdicts])
    assert 0.015 < above < 0.035
