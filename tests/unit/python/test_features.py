"""
Unit tests for src.data.indicators.TechnicalIndicators.
"""

import numpy as np
import pandas as pd
import pytest

from src.data.indicators import TechnicalIndicators as TI


@pytest.fixture
def prices():
    rng = np.random.default_rng(7)
    return pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, 200))),
                     index=pd.date_range('2024-01-01', periods=200, freq='D'))


class TestTechnicalIndicators:
    def test_sma(self, prices):
        result = TI.sma(prices, 20)
        assert result.iloc[:19].isna().all()
        assert result.iloc[19] == pytest.approx(prices.iloc[:20].mean())
        assert result.iloc[-1] == pytest.approx(prices.iloc[-20:].mean())

    def test_ema_follows_the_recursion(self, prices):
        result = TI.ema(prices, 20).dropna()
        previous, current = result.iloc[-2], result.iloc[-1]
        assert current == pytest.approx(previous + 2 / 21 * (prices.iloc[-1] - previous))

    def test_rsi_bounds(self, prices):
        values = TI.rsi(prices, 14).dropna()
        assert len(values) > 0
        assert values.between(0, 100).all()

    def test_rsi_of_monotonic_series(self):
        rising = pd.Series(np.arange(1.0, 40.0))
        assert TI.rsi(rising, 14).iloc[-1] == pytest.approx(100.0)
        assert TI.rsi(rising[::-1].reset_index(drop=True), 14).iloc[-1] == pytest.approx(0.0)

    def test_bollinger_bands(self, prices):
        upper, middle, lower = TI.bollinger_bands(prices, 20, 2)
        window = prices.iloc[-20:]
        assert middle.iloc[-1] == pytest.approx(window.mean())
        half_width = upper.iloc[-1] - middle.iloc[-1]
        assert half_width == pytest.approx(middle.iloc[-1] - lower.iloc[-1])
        assert half_width == pytest.approx(2 * window.std(ddof=0))

    def test_macd(self, prices):
        line, signal, histogram = TI.macd(prices, 12, 26, 9)
        pd.testing.assert_series_equal(
            line, TI.ema(prices, 12) - TI.ema(prices, 26), check_names=False)
        np.testing.assert_allclose(histogram.dropna(), (line - signal).dropna())


class TestProperties:
    @pytest.mark.parametrize('indicator', [TI.sma, TI.ema, TI.rsi])
    def test_past_values_ignore_the_future(self, prices, indicator):
        full = indicator(prices, 14)
        partial = indicator(prices.iloc[:120], 14)
        pd.testing.assert_series_equal(full.iloc[:120], partial)

    def test_constant_prices_give_no_infinities(self):
        flat = pd.Series([100.0] * 50)
        for values in (TI.rsi(flat, 14), *TI.bollinger_bands(flat, 20, 2), *TI.macd(flat)):
            assert not np.isinf(values).any()

    def test_window_longer_than_data(self):
        result = TI.sma(pd.Series([100.0, 101.0, 102.0]), 20)
        assert len(result) == 3 and result.isna().all()

    @pytest.mark.parametrize('scale', [1e-8, 1e8])
    def test_rsi_is_scale_invariant(self, prices, scale):
        np.testing.assert_allclose(TI.rsi(prices * scale, 14), TI.rsi(prices, 14), rtol=1e-6)
