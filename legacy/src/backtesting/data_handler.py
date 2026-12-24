"""
Historical data handler for backtesting.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional
import pandas as pd
from loguru import logger

from src.models.market import Bar
from src.models.events import MarketEvent


class HistoricalDataHandler:
    """
    Handles historical market data replay for backtesting.

    Supports CSV and Parquet formats with efficient data loading and bar generation.
    """

    def __init__(
        self,
        symbols: list[str],
        data_dir: Path,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ):
        """
        Initialize historical data handler.

        Args:
            symbols: List of symbols to load
            data_dir: Directory containing historical data files
            start_date: Start date for data
            end_date: End date for data

        Raises:
            ValueError: If symbols is empty or invalid
            TypeError: If parameters have incorrect types
            FileNotFoundError: If data directory doesn't exist
        """
        # Validate parameters
        if not symbols:
            raise ValueError("symbols list cannot be empty")

        if not isinstance(symbols, list):
            raise TypeError(f"symbols must be a list, got {type(symbols).__name__}")

        if not all(isinstance(s, str) for s in symbols):
            raise TypeError("All symbols must be strings")

        # Convert and validate data_dir
        try:
            self.data_dir = Path(data_dir)
        except (TypeError, ValueError) as e:
            raise TypeError(f"data_dir must be a valid path: {e}")

        if not self.data_dir.is_dir():
            raise FileNotFoundError(f"Data directory does not exist: {self.data_dir}")

        # Validate date parameters
        if start_date is not None and not isinstance(start_date, datetime):
            raise TypeError(f"start_date must be datetime or None, got {type(start_date).__name__}")

        if end_date is not None and not isinstance(end_date, datetime):
            raise TypeError(f"end_date must be datetime or None, got {type(end_date).__name__}")

        if start_date and end_date and start_date >= end_date:
            raise ValueError(f"start_date ({start_date}) must be before end_date ({end_date})")

        self.symbols = symbols

        # TIMEZONE FIX: Ensure dates are timezone-aware (UTC) for consistent comparisons
        # This prevents "can't compare offset-naive and offset-aware datetimes" errors
        if start_date is not None:
            self.start_date = start_date if start_date.tzinfo is not None else start_date.replace(tzinfo=timezone.utc)
        else:
            self.start_date = None

        if end_date is not None:
            self.end_date = end_date if end_date.tzinfo is not None else end_date.replace(tzinfo=timezone.utc)
        else:
            self.end_date = None

        self._reset_state()
        for symbol in symbols:
            self._add_frame(symbol, self._read_file(symbol))
        self._build_timeline()

        logger.info(
            f"Loaded historical data for {len(symbols)} symbols "
            f"from {start_date} to {end_date}"
        )

    @classmethod
    def from_frames(cls, frames: Dict[str, pd.DataFrame]) -> 'HistoricalDataHandler':
        """Build a handler from in-memory OHLCV frames (timestamp column or index)."""
        if not frames:
            raise ValueError("symbols list cannot be empty")
        handler = cls.__new__(cls)
        handler.data_dir = None
        handler.symbols = list(frames)
        handler.start_date = handler.end_date = None
        handler._reset_state()
        for symbol, frame in frames.items():
            handler._add_frame(symbol, frame)
        handler._build_timeline()
        return handler

    def _reset_state(self):
        self.symbol_data: Dict[str, pd.DataFrame] = {}
        self.latest_bars: Dict[str, list[Bar]] = {s: [] for s in self.symbols}
        self.continue_backtest = True
        self.bar_index = 0
        self.current_timestamp = None
        self._history: Dict[str, pd.DataFrame] = {}

    def _check_data_availability(self, symbol: str) -> bool:
        """True if a non-empty data file exists for the symbol."""
        try:
            return len(self._read_file(symbol)) > 0
        except (FileNotFoundError, ValueError):
            return False

    def _read_file(self, symbol: str) -> pd.DataFrame:
        """Read one symbol from Parquet or CSV."""
        parquet_path = self.data_dir / f"{symbol}.parquet"
        csv_path = self.data_dir / f"{symbol}.csv"
        try:
            if parquet_path.exists():
                return pd.read_parquet(parquet_path)
            if csv_path.exists():
                return pd.read_csv(csv_path)
        except Exception as e:
            raise ValueError(f"Invalid data file for {symbol}: {e}") from e
        raise FileNotFoundError(
            f"No data file found for {symbol} (checked: {parquet_path}, {csv_path}). "
            "A backtest never downloads data; fetch it first with: "
            f"python scripts/download_market_data.py --symbols {symbol}")

    def _add_frame(self, symbol: str, df: pd.DataFrame):
        """Validate, normalise to UTC, filter by date and store a symbol's bars."""
        required = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        if 'timestamp' not in df.columns and isinstance(df.index, pd.DatetimeIndex):
            df = df.rename_axis('timestamp').reset_index()
        missing = [col for col in required if col not in df.columns]
        if missing:
            raise ValueError(
                f"Missing required columns for {symbol}: {missing}. "
                f"Available columns: {list(df.columns)}")

        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'], utc=True)
        valid = df[required].notna().all(axis=1)
        if not valid.all():
            logger.warning(f"{symbol}: dropping {(~valid).sum()} bars with missing values")
            df = df[valid]
        if (df[['open', 'high', 'low', 'close']] <= 0).any().any():
            raise ValueError(f"Non-positive price in data for {symbol}")
        if self.start_date:
            df = df[df['timestamp'] >= self.start_date]
        if self.end_date:
            df = df[df['timestamp'] <= self.end_date]
        if df.empty:
            # Left out of symbol_data; BacktestEngine refuses to run without it
            logger.warning(f"No data for {symbol} in date range {self.start_date} to {self.end_date}")
            return
        df = df.sort_values('timestamp').reset_index(drop=True)
        if df['timestamp'].duplicated().any():
            raise ValueError(f"Duplicate timestamps in data for {symbol}")
        if df['high'].lt(df['low']).any():
            logger.warning(f"Found invalid bars for {symbol} where high < low")

        self.symbol_data[symbol] = df
        columns = ['open', 'high', 'low', 'close', 'volume']
        self._history[symbol] = df.set_index('timestamp')[columns].astype(float)

    def _build_timeline(self):
        stamps = set()
        for df in self.symbol_data.values():
            stamps.update(df['timestamp'])
        self._timeline = sorted(stamps)

    def update_bars(self):
        """
        Advance to the next timestamp of the union of all symbols' timestamps.

        Only symbols with a bar at that timestamp receive one.

        Raises:
            ValueError: If bar data is invalid
        """
        if self.bar_index >= len(self._timeline):
            self.continue_backtest = False
            return
        now = self._timeline[self.bar_index]
        for symbol, df in self.symbol_data.items():
            position = len(self.latest_bars[symbol])
            if position >= len(df) or df['timestamp'].iat[position] != now:
                continue
            row = df.iloc[position]
            try:
                bar = Bar(
                    symbol=symbol,
                    timestamp=row['timestamp'],
                    open=float(row['open']),
                    high=float(row['high']),
                    low=float(row['low']),
                    close=float(row['close']),
                    volume=float(row['volume']),
                    vwap=float(row['vwap']) if 'vwap' in row and pd.notna(row['vwap']) else None,
                    trade_count=int(row['trade_count'])
                    if 'trade_count' in row and pd.notna(row['trade_count']) else None,
                )
            except (ValueError, TypeError) as e:
                raise ValueError(f"Invalid bar data for {symbol} at {now}: {e}") from e
            self.latest_bars[symbol].append(bar)
        self.current_timestamp = now
        self.bar_index += 1

    def get_history(self, symbol: str) -> pd.DataFrame:
        """Every bar of a symbol up to and including the current timestamp."""
        if symbol not in self._history:
            raise KeyError(f"No data loaded for {symbol}")
        return self._history[symbol].iloc[:len(self.latest_bars[symbol])].copy()

    def get_latest_bar(self, symbol: str) -> Optional[Bar]:
        """
        Get most recent bar for symbol.

        Args:
            symbol: Symbol to query

        Returns:
            Latest bar or None

        Raises:
            TypeError: If symbol is not a string
        """
        if not isinstance(symbol, str):
            raise TypeError(f"symbol must be a string, got {type(symbol).__name__}")

        try:
            return self.latest_bars[symbol][-1]
        except IndexError:
            logger.debug(f"No bars available for {symbol}")
            return None
        except KeyError:
            logger.warning(f"Unknown symbol: {symbol}. Available symbols: {list(self.symbols)}")
            return None

    def get_latest_bars(self, symbol: str, n: int = 1) -> list[Bar]:
        """
        Get N most recent bars for symbol.

        Args:
            symbol: Symbol to query
            n: Number of bars to retrieve

        Returns:
            List of bars (oldest to newest)

        Raises:
            TypeError: If parameters have incorrect types
            ValueError: If n is not positive
        """
        if not isinstance(symbol, str):
            raise TypeError(f"symbol must be a string, got {type(symbol).__name__}")

        if not isinstance(n, int):
            raise TypeError(f"n must be an integer, got {type(n).__name__}")

        if n <= 0:
            raise ValueError(f"n must be positive, got {n}")

        try:
            bars = self.latest_bars[symbol][-n:]
            if len(bars) < n:
                logger.debug(f"Requested {n} bars for {symbol}, but only {len(bars)} available")
            return bars
        except KeyError:
            logger.warning(f"Unknown symbol: {symbol}. Available symbols: {list(self.symbols)}")
            return []

    def get_latest_bar_value(self, symbol: str, field: str) -> Optional[float]:
        """
        Get specific field value from latest bar.

        Args:
            symbol: Symbol to query
            field: Field name (open, high, low, close, volume)

        Returns:
            Field value or None

        Raises:
            TypeError: If parameters have incorrect types
            ValueError: If field name is invalid
        """
        if not isinstance(symbol, str):
            raise TypeError(f"symbol must be a string, got {type(symbol).__name__}")

        if not isinstance(field, str):
            raise TypeError(f"field must be a string, got {type(field).__name__}")

        valid_fields = ['open', 'high', 'low', 'close', 'volume', 'vwap', 'trade_count', 'timestamp']
        if field not in valid_fields:
            raise ValueError(f"Invalid field '{field}'. Valid fields: {valid_fields}")

        bar = self.get_latest_bar(symbol)
        if bar:
            value = getattr(bar, field, None)
            if value is None:
                logger.debug(f"Field '{field}' is None for {symbol}")
            return value
        return None

    def get_latest_bars_values(
        self, symbol: str, field: str, n: int = 1
    ) -> list[float]:
        """
        Get field values from N most recent bars.

        Args:
            symbol: Symbol to query
            field: Field name
            n: Number of bars

        Returns:
            List of field values

        Raises:
            TypeError: If parameters have incorrect types
            ValueError: If field name is invalid or n is not positive
        """
        if not isinstance(field, str):
            raise TypeError(f"field must be a string, got {type(field).__name__}")

        valid_fields = ['open', 'high', 'low', 'close', 'volume', 'vwap', 'trade_count']
        if field not in valid_fields:
            raise ValueError(f"Invalid field '{field}'. Valid fields: {valid_fields}")

        # get_latest_bars will validate symbol and n
        bars = self.get_latest_bars(symbol, n)
        values = []
        for bar in bars:
            if hasattr(bar, field):
                val = getattr(bar, field)
                if val is not None:
                    values.append(val)
            else:
                logger.warning(f"Bar for {symbol} missing field '{field}'")

        return values
