"""Metric formulas, hand-checked."""

import numpy as np
import pandas as pd
import pytest

from src.backtesting.performance import PerformanceAnalyzer
from src.models.events import FillEvent

RETURNS = [0.02, -0.01, 0.03, -0.02]


def _curve(returns, start=100000.0):
    equity = start * np.cumprod(np.concatenate([[1.0], 1 + np.asarray(returns)]))
    return pd.DataFrame({
        'timestamp': pd.bdate_range('2024-01-02', periods=len(equity)), 'equity': equity})


def _fill(quantity, price, commission):
    return FillEvent(
        symbol='AAA', exchange='SIM', quantity=quantity,
        direction='BUY' if quantity > 0 else 'SELL', fill_price=price, commission=commission)


def _metrics(curve, rf=0.0):
    return PerformanceAnalyzer(rf).calculate_performance_metrics(curve, 100000.0)


def test_sortino_uses_downside_deviation_over_all_periods():
    downside = np.sqrt((0.01 ** 2 + 0.02 ** 2) / 4)
    expected = np.mean(RETURNS) / downside * np.sqrt(252)
    assert _metrics(_curve(RETURNS)).sortino_ratio == pytest.approx(expected)


def test_calmar_uses_annualised_return():
    result = _metrics(_curve(RETURNS))
    total = np.prod(1 + np.asarray(RETURNS)) - 1
    annual = (1 + total) ** (252 / 4) - 1
    assert result.calmar_ratio == pytest.approx(annual / 0.02)


def test_trade_pnl_is_net_of_both_commissions():
    analyzer = PerformanceAnalyzer()
    analyzer.record_fill(_fill(10, 100.0, 6.0))
    analyzer.record_fill(_fill(-10, 101.0, 6.0))
    result = analyzer.calculate_performance_metrics(_curve(RETURNS), 100000.0)
    assert result.win_rate == 0.0
    assert result.average_loss == pytest.approx(-2.0)


def test_flip_splits_commission():
    analyzer = PerformanceAnalyzer()
    analyzer.record_fill(_fill(10, 100.0, 1.0))
    analyzer.record_fill(_fill(-30, 110.0, 3.0))
    analyzer.record_fill(_fill(20, 100.0, 2.0))
    assert [t['pnl'] for t in analyzer.trades] == pytest.approx([98.0, 196.0])


def test_zero_variance_sharpe_is_undefined_not_zero():
    assert np.isnan(_metrics(_curve([0.0, 0.0, 0.0])).sharpe_ratio)


def test_sharpe_has_standard_error_and_interval():
    returns = np.random.default_rng(0).normal(0.001, 0.01, 2000)
    result = _metrics(_curve(returns))
    # iid normal returns: se is close to sqrt(periods / n)
    assert result.sharpe_std_error == pytest.approx(np.sqrt(252 / 2000), rel=0.15)
    assert result.sharpe_ci_low == pytest.approx(
        result.sharpe_ratio - 1.95996 * result.sharpe_std_error, rel=1e-4)
    assert result.sharpe_ci_high > result.sharpe_ratio


def test_standard_error_grows_with_positive_autocorrelation():
    from src.backtesting import metrics

    noise = np.random.default_rng(1).normal(0, 0.01, 4000)
    persistent = noise.copy()
    for i in range(1, len(noise)):
        persistent[i] += 0.5 * persistent[i - 1]
    assert (metrics.sharpe_standard_error(persistent)
            > 1.3 * metrics.sharpe_standard_error(persistent, lags=0))


def test_metrics_module_and_analyzer_agree():
    from src.backtesting.metrics import PerformanceMetrics

    curve = _curve(RETURNS)
    one, two = PerformanceMetrics.calculate([], curve, 100000.0), _metrics(curve, rf=0.02)
    assert one['sharpe_ratio'] == pytest.approx(two.sharpe_ratio)
    assert one['sortino_ratio'] == pytest.approx(two.sortino_ratio)
    assert one['max_drawdown_pct'] == pytest.approx(-two.max_drawdown)
