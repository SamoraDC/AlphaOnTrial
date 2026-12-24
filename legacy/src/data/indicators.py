"""
Technical indicators implementation using NumPy for vectorized operations.
"""

from typing import Tuple
import numpy as np
import pandas as pd


def wilder_smooth(values: pd.Series, period: int) -> pd.Series:
    """
    Wilder's (1978) smoothing: seed with the mean of the first ``period`` valid
    observations, then ``s[t] = s[t-1] + (x[t] - s[t-1]) / period``.
    """
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = np.flatnonzero(values.notna().to_numpy())
    if len(valid) < period:
        return out
    first = valid[0]
    seed_at = first + period - 1
    tail = values.iloc[seed_at:].astype(float).copy()
    tail.iloc[0] = values.iloc[first : seed_at + 1].mean()
    out.iloc[seed_at:] = tail.ewm(alpha=1.0 / period, adjust=False).mean().to_numpy()
    return out


def true_range(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    """True range; undefined on the first bar, which has no previous close."""
    prev = close.shift()
    ranges = pd.concat([high - low, (high - prev).abs(), (low - prev).abs()], axis=1)
    return ranges.max(axis=1).where(prev.notna())


def session_dates(index: pd.DatetimeIndex) -> np.ndarray:
    """Trading-session date of each bar (US/Eastern for timezone-aware data)."""
    local = index.tz_convert("America/New_York") if index.tz is not None else index
    return np.asarray(local.date)


class TechnicalIndicators:
    """
    Collection of technical indicators implemented with NumPy vectorization.

    All indicators are optimized for performance using vectorized operations.
    """

    @staticmethod
    def sma(prices: pd.Series, period: int) -> pd.Series:
        """
        Simple Moving Average.

        Args:
            prices: Price series
            period: Lookback period

        Returns:
            SMA values
        """
        return prices.rolling(window=period).mean()

    @staticmethod
    def ema(prices: pd.Series, period: int) -> pd.Series:
        """
        Exponential Moving Average.

        Args:
            prices: Price series
            period: Lookback period

        Returns:
            EMA values
        """
        return prices.ewm(span=period, adjust=False).mean()

    @staticmethod
    def rsi(prices: pd.Series, period: int = 14) -> pd.Series:
        """
        Relative Strength Index.

        Args:
            prices: Price series
            period: RSI period

        Returns:
            RSI values (0-100)
        """
        delta = prices.diff()
        avg_gain = wilder_smooth(delta.clip(lower=0), period)
        avg_loss = wilder_smooth((-delta).clip(lower=0), period)

        total = avg_gain + avg_loss
        # No movement at all is neutral; only gains is 100.
        return (100 * avg_gain / total).where(total != 0, 50.0)

    @staticmethod
    def macd(
        prices: pd.Series,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        Moving Average Convergence Divergence.

        Args:
            prices: Price series
            fast: Fast EMA period
            slow: Slow EMA period
            signal: Signal line period

        Returns:
            Tuple of (macd, signal, histogram)
        """
        ema_fast = prices.ewm(span=fast, adjust=False).mean()
        ema_slow = prices.ewm(span=slow, adjust=False).mean()

        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line

        return macd_line, signal_line, histogram

    @staticmethod
    def bollinger_bands(
        prices: pd.Series,
        period: int = 20,
        num_std: float = 2.0,
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        Bollinger Bands.

        Args:
            prices: Price series
            period: MA period
            num_std: Number of standard deviations

        Returns:
            Tuple of (upper_band, middle_band, lower_band)
        """
        middle = prices.rolling(window=period).mean()
        # Bollinger's definition uses the population standard deviation.
        std = prices.rolling(window=period).std(ddof=0)

        upper = middle + (std * num_std)
        lower = middle - (std * num_std)

        return upper, middle, lower

    @staticmethod
    def atr(
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        period: int = 14,
    ) -> pd.Series:
        """
        Average True Range.

        Args:
            high: High prices
            low: Low prices
            close: Close prices
            period: ATR period

        Returns:
            ATR values
        """
        return wilder_smooth(true_range(high, low, close), period)

    @staticmethod
    def stochastic(
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        period: int = 14,
        smooth_k: int = 3,
        smooth_d: int = 3,
    ) -> Tuple[pd.Series, pd.Series]:
        """
        Stochastic Oscillator.

        Args:
            high: High prices
            low: Low prices
            close: Close prices
            period: Lookback period
            smooth_k: %K smoothing
            smooth_d: %D smoothing

        Returns:
            Tuple of (%K, %D)
        """
        lowest_low = low.rolling(window=period).min()
        highest_high = high.rolling(window=period).max()

        k = 100 * (close - lowest_low) / (highest_high - lowest_low)
        k_smooth = k.rolling(window=smooth_k).mean()
        d = k_smooth.rolling(window=smooth_d).mean()

        return k_smooth, d

    @staticmethod
    def adx(
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        period: int = 14,
    ) -> pd.Series:
        """
        Average Directional Index.

        Args:
            high: High prices
            low: Low prices
            close: Close prices
            period: ADX period

        Returns:
            ADX values
        """
        up_move = high - high.shift()
        down_move = low.shift() - low

        plus_dm = up_move.where((up_move > down_move) & (up_move > 0), 0.0)
        minus_dm = down_move.where((down_move > up_move) & (down_move > 0), 0.0)
        plus_dm = plus_dm.where(up_move.notna())
        minus_dm = minus_dm.where(down_move.notna())

        atr_smooth = wilder_smooth(true_range(high, low, close), period)
        plus_di = 100 * wilder_smooth(plus_dm, period) / atr_smooth
        minus_di = 100 * wilder_smooth(minus_dm, period) / atr_smooth

        total = plus_di + minus_di
        dx = (100 * (plus_di - minus_di).abs() / total).where(total != 0, 0.0)
        dx = dx.where(atr_smooth.notna())
        return wilder_smooth(dx, period)

    @staticmethod
    def vwap(
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        volume: pd.Series,
    ) -> pd.Series:
        """
        Volume Weighted Average Price, restarted at each trading session.

        Args:
            high: High prices
            low: Low prices
            close: Close prices
            volume: Volume

        Returns:
            VWAP values (anchored to the first bar if the index has no dates)
        """
        typical_price = (high + low + close) / 3
        traded = typical_price * volume
        if isinstance(close.index, pd.DatetimeIndex):
            day = session_dates(close.index)
            return traded.groupby(day).cumsum() / volume.groupby(day).cumsum()
        return traded.cumsum() / volume.cumsum()
