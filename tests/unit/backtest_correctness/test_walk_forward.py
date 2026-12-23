"""Walk-forward splits and execution."""

from datetime import timedelta

import pandas as pd
import pytest

from bt_helpers import trending
from src.backtesting.walk_forward import WalkForwardAnalyzer
from src.strategies.moving_average import MovingAverageCrossover


def _data():
    return trending(600, seed=3).set_index('timestamp')


def test_splits_do_not_overlap_and_respect_embargo():
    analyzer = WalkForwardAnalyzer(180, 90, embargo_days=10)
    data = _data()
    windows = analyzer.create_windows(data)
    assert len(windows) > 2
    for window in windows:
        assert window.test_start - window.train_end == timedelta(days=10)
    for first, second in zip(windows, windows[1:]):
        assert second.test_start >= first.test_end


def test_overlapping_test_windows_are_refused():
    with pytest.raises(ValueError, match='overlap'):
        WalkForwardAnalyzer(180, 90, step_size_days=30)


def test_run_analysis_trades_only_inside_test_windows():
    result = WalkForwardAnalyzer(250, 120).run_analysis(
        MovingAverageCrossover, _data(),
        {'fast_period': [3, 5], 'slow_period': [15]}, symbol='AAA')
    assert result['windows']
    for window in result['windows']:
        curve = window['test_results']['equity_curve']
        assert curve['timestamp'].min() >= window['test_start']
        assert curve['timestamp'].max() < window['test_end']
        assert window['trials'] == 2
    low, high = result['aggregated']['oos_sharpe_ci']
    assert low < result['aggregated']['oos_sharpe'] < high


def test_parameters_dict_is_not_silently_ignored():
    assert MovingAverageCrossover(parameters={'fast_period': 7}).get_parameter('fast_period') == 7
    with pytest.raises(ValueError, match='Unknown'):
        MovingAverageCrossover(parameters={'fats_period': 7})
