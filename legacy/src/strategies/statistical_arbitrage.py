"""
Statistical Arbitrage Strategy using Cointegration

This strategy identifies pairs of stocks that are cointegrated (move together in the long run)
and trades mean reversion when they diverge.

Based on:
- Engle-Granger cointegration test
- Ornstein-Uhlenbeck mean reversion model
- Kalman filter for dynamic hedge ratio estimation
"""

from typing import Dict, Any, List, Optional, Tuple
import pandas as pd
import numpy as np
from scipy import stats
from statsmodels.tsa.stattools import coint, adfuller
from loguru import logger

from src.strategies.base import Strategy, Signal, SignalType


class StatisticalArbitrageStrategy(Strategy):
    """
    Pairs trading strategy using cointegration

    At every bar t the hedge ratio, cointegration test and half-life are
    estimated on the trailing ``formation_period`` bars ending at t. An open
    position keeps the hedge ratio it was entered with.

    Signals refer to the first leg only (``close``); the hedge leg of size
    ``metadata['hedge_ratio']`` must be traded by the caller.

    Parameters:
        entry_threshold: Z-score threshold for entry (default: 2.0)
        exit_threshold: Z-score threshold for exit (default: 0.5)
        lookback_period: Period for calculating statistics (default: 60)
        position_size_pct: Position size as % of account (default: 0.1)
        max_holding_period: Maximum bars to hold (default: 20)
        formation_period: Trailing estimation window (default: 252)
        stop_threshold: Z-score at which a diverging trade is cut (default: 4.0)
    """

    def __init__(
        self,
        name: str = "StatisticalArbitrage",
        parameters: Optional[Dict[str, Any]] = None
    ):
        """Initialize statistical arbitrage strategy"""
        default_params = {
            'entry_threshold': 2.0,
            'exit_threshold': 0.5,
            'lookback_period': 60,
            'position_size_pct': 0.1,
            'max_holding_period': 20,
            'formation_period': 252,
            'stop_threshold': 4.0,
            'min_half_life': 1,      # Minimum mean reversion speed
            'max_half_life': 30,     # Maximum mean reversion speed
            'confidence_level': 0.05  # p-value for cointegration test
        }

        if parameters:
            default_params.update(parameters)

        super().__init__(name, default_params)
        self.hedge_ratio = None
        self.spread_mean = None
        self.spread_std = None
        self.entry_bars = {}

    def generate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """
        Generate signals for pairs trading

        Args:
            data: DataFrame with prices for both stocks
                Columns should include: close, close_y (for the pair)

        Returns:
            List of trading signals
        """
        if not self._validate_pair_data(data):
            return []
        if 'close_y' not in data.columns:
            data = data.assign(close_y=data['price_y'])

        signals: List[Signal] = []
        symbol = data.attrs.get('symbol', 'UNKNOWN')
        lookback = self.get_parameter('lookback_period', 60)
        formation = self.get_parameter('formation_period', 252)
        if formation <= lookback:
            raise ValueError("formation_period must exceed lookback_period")

        # Each call replays the whole history, so no state may carry over
        self.entry_bars.pop(symbol, None)
        self.hedge_ratio = None

        for i in range(formation - 1, len(data)):
            window = data.iloc[i - formation + 1:i + 1]
            if window[['close', 'close_y']].isna().any().any():
                continue

            if symbol in self.entry_bars:
                signal = self._exit_signal(symbol, i, window)
            else:
                signal = self._entry_signal(symbol, i, window)
            if signal is not None:
                signals.append(signal)

        logger.info(f"Generated {len(signals)} statistical arbitrage signals")
        return signals

    def _z_score(self, spread: pd.Series) -> float:
        """Score the latest spread against the preceding lookback bars"""
        lookback = self.get_parameter('lookback_period', 60)
        history = spread.iloc[-lookback - 1:-1]
        std = history.std()
        if not std > 0:
            return np.nan
        return float((spread.iloc[-1] - history.mean()) / std)

    def _exit_signal(
        self, symbol: str, i: int, window: pd.DataFrame
    ) -> Optional[Signal]:
        """Exit on reversion, stop-loss or time, using the entry hedge ratio"""
        position = self.entry_bars[symbol]
        spread = window['close'] - position['hedge_ratio'] * window['close_y']
        z_score = self._z_score(spread)
        bars_held = i - position['bar']

        # +1 long spread (profits as z rises), -1 short spread
        direction = 1 if position['side'] == 'long' else -1
        reason = None
        if direction * z_score >= -self.get_parameter('exit_threshold', 0.5):
            reason = 'mean_reversion'
        elif direction * z_score <= -self.get_parameter('stop_threshold', 4.0):
            reason = 'stop_loss'
        elif bars_held >= self.get_parameter('max_holding_period', 20):
            reason = 'max_holding_period'
        if reason is None:
            return None

        del self.entry_bars[symbol]
        entry_threshold = self.get_parameter('entry_threshold', 2.0)
        confidence = min(abs(z_score) / entry_threshold, 1.0)
        return Signal(
            timestamp=window.index[-1],
            symbol=symbol,
            signal_type=SignalType.EXIT,
            price=window['close'].iloc[-1],
            confidence=confidence if np.isfinite(confidence) else 1.0,
            metadata={
                'z_score': z_score,
                'spread': spread.iloc[-1],
                'reason': reason,
                'bars_held': bars_held
            }
        )

    def _entry_signal(
        self, symbol: str, i: int, window: pd.DataFrame
    ) -> Optional[Signal]:
        """Enter if the spread is stretched and the pair is cointegrated so far"""
        spread = self._calculate_spread(window)
        if spread is None:
            return None
        z_score = self._z_score(spread)
        entry_threshold = self.get_parameter('entry_threshold', 2.0)
        stop_threshold = self.get_parameter('stop_threshold', 4.0)
        if not entry_threshold < abs(z_score) < stop_threshold:
            return None

        half_life = self._calculate_half_life(spread)
        if not (self.get_parameter('min_half_life', 1) <= half_life
                <= self.get_parameter('max_half_life', 30)):
            return None
        if not self._test_cointegration(window):
            return None

        side = 'short' if z_score > 0 else 'long'
        self.entry_bars[symbol] = {
            'bar': i, 'side': side, 'hedge_ratio': self.hedge_ratio
        }
        return Signal(
            timestamp=window.index[-1],
            symbol=symbol,
            signal_type=SignalType.SHORT if side == 'short' else SignalType.LONG,
            price=window['close'].iloc[-1],
            confidence=min(abs(z_score) / entry_threshold, 1.0),
            metadata={
                'z_score': z_score,
                'spread': spread.iloc[-1],
                'hedge_ratio': self.hedge_ratio,
                'half_life': half_life,
                'reason': 'spread_too_high' if side == 'short' else 'spread_too_low'
            }
        )

    def _validate_pair_data(self, data: pd.DataFrame) -> bool:
        """Validate that data contains both series"""
        if 'close' not in data.columns or not {'close_y', 'price_y'} & set(data.columns):
            logger.error("Missing required columns for pairs: close and close_y")
            return False
        return True

    def _test_cointegration(self, data: pd.DataFrame) -> bool:
        """
        Test if two series are cointegrated using Engle-Granger test

        Args:
            data: DataFrame with both price series

        Returns:
            True if cointegrated at specified confidence level
        """
        series1 = data['close'].values
        series2 = data['close_y'].values

        try:
            # Engle-Granger cointegration test
            score, pvalue, _ = coint(series1, series2)

            confidence = self.get_parameter('confidence_level', 0.05)
            is_cointegrated = pvalue < confidence

            logger.debug(
                f"Cointegration test: score={score:.4f}, "
                f"p-value={pvalue:.4f}, cointegrated={is_cointegrated}"
            )

            return is_cointegrated

        except Exception as e:
            logger.error(f"Cointegration test failed: {e}")
            return False

    def _calculate_spread(self, data: pd.DataFrame) -> Optional[pd.Series]:
        """
        Calculate spread between two series

        Uses OLS regression on the rows passed in (callers pass the trailing
        window only) to find the hedge ratio, then calculates:
        spread = stock_a - hedge_ratio * stock_b

        Args:
            data: DataFrame with both price series

        Returns:
            Spread series
        """
        try:
            series1 = data['close'].values
            series2 = data['close_y'].values

            # OLS regression to find hedge ratio
            from scipy.stats import linregress
            slope, intercept, r_value, p_value, std_err = linregress(series2, series1)

            self.hedge_ratio = slope

            # Calculate spread
            spread = series1 - self.hedge_ratio * series2

            logger.debug(
                f"Hedge ratio: {self.hedge_ratio:.4f}, "
                f"R²: {r_value**2:.4f}"
            )

            return pd.Series(spread, index=data.index)

        except Exception as e:
            logger.error(f"Error calculating spread: {e}")
            return None

    def _calculate_half_life(self, spread: pd.Series) -> float:
        """
        Calculate mean reversion half-life using Ornstein-Uhlenbeck model

        The half-life tells us how quickly the spread reverts to its mean.

        Args:
            spread: Spread series

        Returns:
            Half-life in number of bars
        """
        try:
            # Lag the spread
            spread_lag = spread.shift(1)
            spread_diff = spread - spread_lag

            # Remove NaN
            spread_lag = spread_lag.dropna()
            spread_diff = spread_diff.dropna()

            # Ensure same length
            min_len = min(len(spread_lag), len(spread_diff))
            spread_lag = spread_lag.iloc[-min_len:]
            spread_diff = spread_diff.iloc[-min_len:]

            # AR(1) regression
            from scipy.stats import linregress
            slope, intercept, _, _, _ = linregress(spread_lag.values, spread_diff.values)

            # Half-life = -ln(2) / ln(1 + slope)
            # Outside (-1, 0) the spread is explosive or oscillating
            if -1 < slope < 0:
                half_life = -np.log(2) / np.log(1 + slope)
            else:
                half_life = np.inf

            return half_life

        except Exception as e:
            logger.warning(f"Error calculating half-life: {e}")
            return np.inf

    def calculate_position_size(
        self,
        signal: Signal,
        account_value: float,
        current_position: float = 0.0
    ) -> float:
        """
        Calculate position size for pairs trade

        Args:
            signal: Trading signal
            account_value: Current account value
            current_position: Current position

        Returns:
            Position size
        """
        position_pct = self.get_parameter('position_size_pct', 0.1)

        # Scale by confidence
        adjusted_pct = position_pct * signal.confidence

        target_value = account_value * adjusted_pct
        shares = target_value / signal.price

        return shares
