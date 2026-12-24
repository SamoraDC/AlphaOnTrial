"""
The Rust statistics against established libraries and brute force.

Needs the compiled binary: ``cargo build -p backtest --profile research`` and, if
it is not in rust/target, QUANT_BIN pointing at it.
"""

import json
import os
import subprocess
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest

sm = pytest.importorskip("statsmodels.api")
from scipy import stats  # noqa: E402
from statsmodels.stats.multitest import multipletests  # noqa: E402
from statsmodels.stats.sandwich_covariance import S_hac_simple  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BINARY = Path(os.environ.get("QUANT_BIN", ROOT / "rust" / "target" / "research" / "quant"))
pytestmark = pytest.mark.skipif(not BINARY.exists(), reason=f"{BINARY} is not built")


def autocorrelated(rng, n, scale, drift):
    """Fat-tailed AR(1) returns: the case where naive standard errors fail."""
    noise = rng.standard_t(5, n) * scale
    out = np.empty(n)
    previous = 0.0
    for i in range(n):
        previous = 0.2 * previous + noise[i]
        out[i] = drift + previous
    return out


@pytest.fixture(scope="module")
def sample():
    rng = np.random.default_rng(42)
    a = autocorrelated(rng, 1500, 0.008, 0.0010)
    b = 0.6 * a + autocorrelated(rng, 1500, 0.006, 0.0002)
    trials = [autocorrelated(rng, 480, 0.01, 0.0002 * k).tolist() for k in range(5)]
    return {
        "a": a.tolist(), "b": b.tolist(), "p_values": rng.uniform(0, 0.2, 9).tolist(),
        "trials": trials, "blocks": 8, "bootstrap_block": 21.0, "bootstrap_samples": 4000,
    }


@pytest.fixture(scope="module")
def rust(sample, tmp_path_factory):
    file = tmp_path_factory.mktemp("stats") / "sample.json"
    file.write_text(json.dumps(sample))
    run = subprocess.run([str(BINARY), "statistics", str(file)], capture_output=True, text=True, check=True)
    return json.loads(run.stdout)


def lags(n):
    return int(np.floor(4 * (n / 100) ** (2 / 9)))


def test_mean_and_regression_match_statsmodels(sample, rust):
    a, b = np.array(sample["a"]), np.array(sample["b"])
    options = {"cov_type": "HAC", "cov_kwds": {"maxlags": lags(len(a)), "use_correction": False}}
    fit = sm.OLS(a, np.ones(len(a))).fit(**options)
    assert rust["mean"]["std_error"] == pytest.approx(fit.bse[0], rel=1e-10)
    assert rust["mean"]["p_one_sided"] == pytest.approx(stats.norm.sf(fit.tvalues[0]), rel=1e-9)
    assert rust["simple_t"] == pytest.approx(stats.ttest_1samp(a, 0).statistic, rel=1e-10)
    fit = sm.OLS(a, sm.add_constant(b)).fit(**options)
    for k, name in enumerate(("intercept", "slope")):
        assert rust["regression"][name]["estimate"] == pytest.approx(fit.params[k], rel=1e-9)
        assert rust["regression"][name]["std_error"] == pytest.approx(fit.bse[k], rel=1e-9)


def test_moments_and_drawdown(sample, rust):
    a = np.array(sample["a"])
    assert rust["skewness"] == pytest.approx(stats.skew(a), rel=1e-9)
    assert rust["kurtosis"] == pytest.approx(stats.kurtosis(a, fisher=False), rel=1e-9)
    level = np.r_[1.0, np.cumprod(1 + a)]
    assert rust["max_drawdown"] == pytest.approx((level / np.maximum.accumulate(level) - 1).min(), rel=1e-10)
    assert rust["annual_growth"] == pytest.approx(level[-1] ** (252 / len(a)) - 1, rel=1e-9)


def delta_method(moments, gradient):
    n = len(moments)
    centred = moments - moments.mean(axis=0)
    # statsmodels returns the sum of cross products, not divided by n
    long_run = S_hac_simple(centred, nlags=lags(n)) / n
    return float(np.sqrt(gradient @ long_run @ gradient / n))


def sharpe_gradient(x):
    mean, second = x.mean(), (x**2).mean()
    spread = (second - mean**2) ** 1.5
    return np.array([second / spread, -mean / (2 * spread)])


def test_sharpe_errors_match_the_delta_method(sample, rust):
    a, b = np.array(sample["a"]), np.array(sample["b"])
    single = delta_method(np.column_stack([a, a**2]), sharpe_gradient(a))
    assert rust["sharpe"]["std_error"] == pytest.approx(single, rel=1e-9)
    joint = delta_method(
        np.column_stack([a, a**2, b, b**2]), np.r_[sharpe_gradient(a), -sharpe_gradient(b)]
    )
    assert rust["sharpe_difference"]["std_error"] == pytest.approx(joint, rel=1e-9)
    difference = a.mean() / a.std(ddof=1) - b.mean() / b.std(ddof=1)
    assert rust["sharpe_difference"]["estimate"] == pytest.approx(difference, rel=1e-9)


def test_holm_matches_statsmodels(sample, rust):
    assert rust["holm"] == pytest.approx(multipletests(sample["p_values"], method="holm")[1])


def test_probabilistic_and_deflated_sharpe(sample, rust):
    a = np.array(sample["a"])
    n, sr = len(a), a.mean() / a.std(ddof=1)
    assert sr > 0, "a record length only exists for a positive Sharpe ratio"
    shape = 1 - stats.skew(a) * sr + (stats.kurtosis(a, fisher=False) - 1) / 4 * sr**2
    assert rust["probabilistic_sharpe"] == pytest.approx(
        stats.norm.cdf((sr - 0.01) * np.sqrt(n - 1) / np.sqrt(shape)), rel=1e-9
    )
    assert rust["minimum_track_record"] == pytest.approx(1 + shape * (stats.norm.ppf(0.95) / sr) ** 2, rel=1e-9)
    hurdle = rust["expected_maximum"] / np.sqrt(n - 1)
    assert rust["deflated_sharpe"] == pytest.approx(
        stats.norm.cdf((sr - hurdle) * np.sqrt(n - 1) / np.sqrt(shape)), rel=1e-9
    )


def test_expected_maximum_is_close_to_simulation(sample, rust):
    draws = np.random.default_rng(0).standard_normal((200_000, len(sample["trials"])))
    assert rust["expected_maximum"] == pytest.approx(draws.max(axis=1).mean(), rel=0.04)


def test_the_hurdle_holds_for_worthless_strategies(sample, rust):
    """Approving the best of N worthless strategies must be rarer than the nominal 5 percent."""
    trials, sessions = len(sample["trials"]), 1000
    draws = np.random.default_rng(3).standard_normal((4000, trials, sessions))
    best = (draws.mean(axis=2) / draws.std(axis=2, ddof=1)).max(axis=1)
    hurdle = rust["expected_maximum"] / np.sqrt(sessions - 1)
    deflated = stats.norm.cdf((best - hurdle) * np.sqrt(sessions - 1))
    expected = 1 - stats.norm.cdf(rust["expected_maximum"] + stats.norm.ppf(0.95)) ** trials
    assert expected < 0.05
    assert (deflated > 0.95).mean() == pytest.approx(expected, abs=0.006)


def test_bootstrap_interval_matches_arch(sample, rust):
    arch = pytest.importorskip("arch.bootstrap")
    a = np.array(sample["a"])
    resampler = arch.StationaryBootstrap(int(sample["bootstrap_block"]), a, seed=1)
    low, high = resampler.conf_int(lambda x: x.mean() / x.std(ddof=1), reps=4000, method="percentile").ravel()
    width = high - low
    assert rust["bootstrap_interval"][0] == pytest.approx(low, abs=0.06 * width)
    assert rust["bootstrap_interval"][1] == pytest.approx(high, abs=0.06 * width)


def test_overfitting_probability_by_brute_force(sample, rust):
    trials = np.array(sample["trials"])
    blocks = np.array_split(np.arange(trials.shape[1]), sample["blocks"])
    overfit = total = 0
    for chosen in combinations(range(len(blocks)), len(blocks) // 2):
        inside = np.concatenate([blocks[i] for i in chosen])
        outside = np.setdiff1d(np.arange(trials.shape[1]), inside)
        score = [trials[:, rows].mean(axis=1) / trials[:, rows].std(axis=1, ddof=1) for rows in (inside, outside)]
        rank = stats.rankdata(score[1])[np.argmax(score[0])] / (len(trials) + 1)
        overfit += rank <= 0.5
        total += 1
    assert rust["overfitting"]["splits"] == total
    assert rust["overfitting"]["probability"] == pytest.approx(overfit / total, abs=1e-12)
