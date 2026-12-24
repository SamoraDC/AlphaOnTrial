"""
Behaviour of MomentumStrategy's parameters and rules.

The earlier version of this file asserted performance targets (win rate, signal
counts) on synthetic data, using parameters the strategy never had. These tests
check what each parameter actually does; none of them claims profitability.
"""

import numpy as np
import pandas as pd
import pytest

from src.strategies.base import SignalType
from src.strategies.momentum import MomentumStrategy


def regimes(n=600, seed=11):
    """Alternating up and down drifts with noise and volume spikes."""
    rng = np.random.default_rng(seed)
    drift = np.repeat(rng.choice([-0.005, 0.005], n // 50 + 1), 50)[:n]
    close = 100 * np.exp(np.cumsum(drift + rng.normal(0, 0.007, n)))
    volume = rng.uniform(1e5, 2e5, n)
    volume[::7] *= 4
    data = pd.DataFrame(
        {'open': close, 'high': close * 1.01, 'low': close * 0.99, 'close': close,
         'volume': volume},
        index=pd.date_range('2024-01-01', periods=n, freq='1h'))
    data.attrs['symbol'] = 'AAPL'
    return data


def run(data=None, **parameters):
    parameters.setdefault('use_adx_filter', False)
    strategy = MomentumStrategy(parameters=parameters)
    return strategy.generate_signals(regimes() if data is None else data, latest_only=False)


def entries(signals):
    return [s for s in signals if s.signal_type == SignalType.LONG]


def exits(signals):
    return [s for s in signals if s.signal_type == SignalType.EXIT]


def positions(signals):
    """(entry, exit) pairs; a position still open at the end is left out."""
    return list(zip(entries(signals), exits(signals)))


class TestEntries:
    @pytest.mark.parametrize('name', ['histogram_threshold', 'enable_volume_filter',
                                      'rsi_entry_level'])
    def test_parameters_that_never_existed_are_rejected(self, name):
        with pytest.raises(ValueError, match=name):
            MomentumStrategy(parameters={name: 1})

    @pytest.mark.parametrize('threshold', [0.0005, 0.5])
    def test_entries_meet_three_of_five_conditions(self, threshold):
        data = regimes()
        sma = data['close'].rolling(50).mean()
        found = entries(run(data, macd_histogram_threshold=threshold, volume_confirmation=False))

        assert found
        for signal in found:
            meta = signal.metadata
            assert meta['histogram_threshold'] == threshold
            assert sum([
                58 < meta['rsi'] < 82,
                meta['macd'] > meta['macd_signal'],
                meta['macd_histogram'] > threshold,
                signal.price > sma[signal.timestamp],
                True,  # volume confirmation is off
            ]) >= 3

    def test_no_short_entries(self):
        assert all(s.signal_type != SignalType.SHORT for s in run())

    @pytest.mark.parametrize('multiplier', [1.0, 1.5, 2.0])
    def test_volume_multiplier_governs_the_volume_condition(self, multiplier):
        data = regimes()
        sma = data['close'].rolling(50).mean()
        found = entries(run(data, volume_multiplier=multiplier))

        assert found
        for signal in found:
            meta = signal.metadata
            assert sum([
                58 < meta['rsi'] < 82,
                meta['macd'] > meta['macd_signal'],
                meta['macd_histogram'] > meta['histogram_threshold'],
                signal.price > sma[signal.timestamp],
                meta['volume_ratio'] > multiplier,
            ]) >= 3

    @pytest.mark.parametrize('period', [20, 100])
    def test_sma_period_changes_the_trend_condition(self, period):
        data = regimes()
        sma = data['close'].rolling(period).mean()
        found = entries(run(data, sma_period=period, volume_confirmation=False))

        assert found
        for signal in found:
            meta = signal.metadata
            assert sum([
                58 < meta['rsi'] < 82,
                meta['macd'] > meta['macd_signal'],
                meta['macd_histogram'] > meta['histogram_threshold'],
                signal.price > sma[signal.timestamp],
                True,
            ]) >= 3


class TestExits:
    def test_entries_and_exits_alternate(self):
        kinds = [s.signal_type for s in run()]

        assert kinds
        assert kinds == [SignalType.LONG, SignalType.EXIT] * (len(kinds) // 2) \
            + [SignalType.LONG] * (len(kinds) % 2)

    @pytest.mark.parametrize('trailing_pct', [0.01, 0.025])
    def test_trailing_stop_fires_only_below_the_peak(self, trailing_pct):
        data = regimes()
        found = [(entry, exit_) for entry, exit_ in positions(
            run(data, trailing_stop_pct=trailing_pct, stop_loss_pct=0.04))
            if exit_.metadata['exit_reason'] == 'trailing_stop_loss']

        assert found
        for entry, exit_ in found:
            peak = data.loc[entry.timestamp:exit_.timestamp, 'close'].max()
            assert exit_.price < peak * (1 - trailing_pct)

    def test_without_trailing_stop_no_trailing_exit(self):
        reasons = {s.metadata['exit_reason'] for s in exits(run(use_trailing_stop=False))}

        assert reasons
        assert 'trailing_stop_loss' not in reasons

    def test_stop_loss_exits_have_lost_at_least_the_stop(self):
        found = [s for s in exits(run(stop_loss_pct=0.01, use_trailing_stop=False))
                 if s.metadata['exit_reason'] == 'stop_loss']

        assert found
        assert all(s.metadata['pnl_pct'] <= -0.01 for s in found)

    def test_profit_and_reversal_exits_respect_the_holding_period(self):
        signals = run(min_holding_period=12, use_trailing_stop=False, stop_loss_pct=0.04)
        delayed = [s for s in exits(signals)
                   if s.metadata['exit_reason'] in ('take_profit', 'technical_reversal')]

        assert delayed
        assert all(s.metadata['bars_held'] >= 12 for s in delayed)


class TestConsistency:
    def test_adx_filter_only_enters_above_the_threshold(self):
        found = entries(run(use_adx_filter=True, adx_threshold=25.0))

        assert found
        assert all(s.metadata['adx'] >= 25.0 for s in found)

    def test_later_data_does_not_change_earlier_signals(self):
        data = regimes()
        full = run(data)
        partial = run(data.iloc[:300])

        assert [(s.timestamp, s.signal_type) for s in partial] == \
            [(s.timestamp, s.signal_type) for s in full if s.timestamp <= data.index[299]]

    def test_default_call_reports_only_the_last_bar(self):
        data = regimes()
        strategy = MomentumStrategy(use_adx_filter=False)

        assert all(s.timestamp == data.index[-1] for s in strategy.generate_signals(data))
