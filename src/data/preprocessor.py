"""
Data preprocessing module for cleaning and transforming market data
"""

import pandas as pd
import numpy as np
from typing import Optional, List
from loguru import logger

from .indicators import TechnicalIndicators


class DataPreprocessor:
    """
    Preprocesses market data for analysis and trading
    """

    @staticmethod
    def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Add common technical indicators to price data

        Args:
            df: DataFrame with OHLCV data

        Returns:
            DataFrame with added technical indicators
        """
        df = df.copy()

        # Moving averages
        df['sma_20'] = df['close'].rolling(window=20).mean()
        df['sma_50'] = df['close'].rolling(window=50).mean()
        df['sma_200'] = df['close'].rolling(window=200).mean()

        # Exponential moving averages
        df['ema_12'] = df['close'].ewm(span=12, adjust=False).mean()
        df['ema_26'] = df['close'].ewm(span=26, adjust=False).mean()

        # MACD
        df['macd'] = df['ema_12'] - df['ema_26']
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        df['macd_histogram'] = df['macd'] - df['macd_signal']

        # RSI (Relative Strength Index)
        df['rsi'] = TechnicalIndicators.rsi(df['close'], 14)

        # Bollinger Bands
        upper, middle, lower = TechnicalIndicators.bollinger_bands(df['close'], 20, 2)
        df['bb_upper'], df['bb_middle'], df['bb_lower'] = upper, middle, lower

        # Average True Range (ATR)
        df['atr'] = TechnicalIndicators.atr(df['high'], df['low'], df['close'], 14)

        # Volume indicators
        df['volume_sma'] = df['volume'].rolling(window=20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_sma']

        logger.info("Technical indicators added to DataFrame")
        return df

    @staticmethod
    def calculate_returns(df: pd.DataFrame, periods: int = 1) -> pd.DataFrame:
        """
        Calculate returns for given periods

        Args:
            df: DataFrame with price data
            periods: Number of periods for return calculation

        Returns:
            DataFrame with returns column
        """
        if periods < 1:
            raise ValueError("periods must be at least 1; negative values look ahead")
        df = df.copy()
        df['returns'] = df['close'].pct_change(periods)
        df['log_returns'] = np.log(df['close'] / df['close'].shift(periods))
        return df

    @staticmethod
    def normalize_data(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: str = 'minmax',
        window: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Normalize columns using only the data available at each bar.

        Args:
            df: Input DataFrame
            columns: Columns to normalize (default: all numeric)
            method: Normalization method ('minmax' or 'zscore')
            window: Trailing window length; None uses an expanding window

        Returns:
            DataFrame with normalized columns (NaN until two observations exist)
        """
        if method not in ('minmax', 'zscore'):
            raise ValueError(f"Unknown normalization method: {method}")
        df = df.copy()

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()

        for col in columns:
            if col in df.columns:
                past = (df[col].expanding(min_periods=2) if window is None
                        else df[col].rolling(window, min_periods=2))
                if method == 'minmax':
                    low = past.min()
                    df[f'{col}_norm'] = (df[col] - low) / (past.max() - low)
                else:
                    df[f'{col}_norm'] = (df[col] - past.mean()) / past.std()

        logger.info(f"Normalized {len(columns)} columns using {method} method")
        return df

    @staticmethod
    def handle_missing_data(
        df: pd.DataFrame,
        method: str = 'forward_fill'
    ) -> pd.DataFrame:
        """
        Handle missing data in DataFrame

        Args:
            df: Input DataFrame
            method: 'forward_fill' or 'drop'. Back-filling and interpolation are
                   refused because they write future values into past bars.

        Returns:
            DataFrame with missing data handled
        """
        if method not in ('forward_fill', 'drop'):
            raise ValueError(f"Unsupported missing-data method: {method}")

        missing = int(df.isna().any(axis=1).sum())
        df = df.ffill() if method == 'forward_fill' else df.dropna()

        logger.info(f"Handled {missing} rows with missing data using {method}")
        return df

    @staticmethod
    def detect_outliers(
        df: pd.DataFrame,
        column: str,
        threshold: float = 3.0,
        min_periods: int = 20
    ) -> pd.Series:
        """
        Detect outliers with a z-score against strictly earlier observations

        Args:
            df: Input DataFrame
            column: Column to check for outliers
            threshold: Z-score threshold for outlier detection
            min_periods: Earlier observations required before flagging anything

        Returns:
            Boolean series indicating outliers
        """
        past = df[column].expanding(min_periods=min_periods)
        z_scores = (df[column] - past.mean().shift(1)).abs() / past.std().shift(1)
        outliers = z_scores > threshold

        logger.info(f"Found {outliers.sum()} outliers in {column}")
        return outliers

    @staticmethod
    def split_train_test(
        df: pd.DataFrame,
        train_ratio: float = 0.8
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """
        Split data into training and testing sets

        Args:
            df: Input DataFrame
            train_ratio: Ratio of training data (0-1)

        Returns:
            Tuple of (train_df, test_df)
        """
        split_index = int(len(df) * train_ratio)
        train_df = df.iloc[:split_index]
        test_df = df.iloc[split_index:]

        logger.info(f"Split data: train={len(train_df)}, test={len(test_df)}")
        return train_df, test_df
