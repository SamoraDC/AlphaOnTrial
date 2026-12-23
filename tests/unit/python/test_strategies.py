"""
Behaviour and invariants of the momentum and mean reversion strategies.
"""

import numpy as np
import pandas as pd
import pytest

from src.strategies.base import SignalType
from src.strategies.mean_reversion import MeanReversion
from src.strategies.momentum import MomentumStrategy


def ohlcv(close):
    close = np.asarray(close, float)
    data = pd.DataFrame(
        {'open': close, 'high': close + 0.5, 'low': close - 0.5,
         'close': close, 'volume': 1_000_000.0},
        index=pd.date_range('2023-01-01', periods=len(close), freq='1h'))
    data.attrs['symbol'] = 'TEST'
    return data


def noisy(n=400, seed=42):
    rng = np.random.default_rng(seed)
    drift = np.repeat(rng.choice([-0.006, 0.006], n // 40 + 1), 40)[:n]
    return ohlcv(100 * np.exp(np.cumsum(drift + rng.normal(0, 0.008, n))))


def momentum():
    return MomentumStrategy(use_adx_filter=False, volume_confirmation=False)


def key(signals):
    return [(s.timestamp, s.signal_type, s.price) for s in signals]


class TestMomentumStrategy:
    def test_uptrend_generates_long_entry(self):
        signals = momentum().generate_signals(ohlcv(np.linspace(100, 130, 80) +
                                              np.sin(np.arange(80))), latest_only=False)
        assert signals and signals[0].signal_type == SignalType.LONG

    def test_downtrend_generates_no_long_entry(self):
        # Short entries are disabled in this strategy, so it stays flat
        signals = momentum().generate_signals(ohlcv(np.linspace(130, 100, 80)),
                                              latest_only=False)
        assert signals == []

    def test_flat_market_generates_nothing(self):
        assert momentum().generate_signals(ohlcv(np.full(100, 100.0)), latest_only=False) == []


class TestMeanReversionStrategy:
    @staticmethod
    def shock(level):
        base = 100 + 0.2 * np.sin(np.arange(30))
        return ohlcv(np.append(base, level))

    def test_oversold_generates_long(self):
        signals = MeanReversion().generate_signals(self.shock(85.0))
        assert [s.signal_type for s in signals] == [SignalType.LONG]

    def test_overbought_generates_short(self):
        signals = MeanReversion().generate_signals(self.shock(115.0))
        assert [s.signal_type for s in signals] == [SignalType.SHORT]


@pytest.mark.parametrize('factory', [momentum, MeanReversion])
class TestStrategyInvariants:
    def test_signals_are_well_formed(self, factory):
        data = noisy()
        signals = factory().generate_signals(data, latest_only=False)
        assert signals
        for signal in signals:
            assert signal.symbol == 'TEST'
            assert signal.timestamp in data.index
            assert signal.price == data.loc[signal.timestamp, 'close']
            assert 0.0 <= signal.confidence <= 1.0

    def test_no_future_data_leakage(self, factory):
        data = noisy()
        full = factory().generate_signals(data, latest_only=False)
        for end in (100, 200, 333):
            partial = factory().generate_signals(data.iloc[:end], latest_only=False)
            assert key(partial) == key([s for s in full if s.timestamp <= data.index[end - 1]])

    def test_deterministic(self, factory):
        data = noisy()
        assert key(factory().generate_signals(data, latest_only=False)) == \
            key(factory().generate_signals(data, latest_only=False))

    def test_missing_prices_do_not_crash_or_signal_on_the_gap(self, factory):
        data = noisy()
        data.iloc[100:106, data.columns.get_loc('close')] = np.nan
        signals = factory().generate_signals(data, latest_only=False)
        assert all(np.isfinite(s.price) for s in signals)

    def test_unknown_parameters_are_rejected(self, factory):
        strategy_class = type(factory())
        with pytest.raises(ValueError):
            strategy_class(parameters={'lookback': -5})
