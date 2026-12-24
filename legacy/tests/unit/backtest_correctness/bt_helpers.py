"""Small builders shared by the backtest correctness tests."""

import inspect

import numpy as np
import pandas as pd

from src.backtesting.data_handler import HistoricalDataHandler
from src.backtesting.engine import BacktestEngine
from src.backtesting.execution_handler import SimulatedExecutionHandler
from src.backtesting.portfolio_handler import PortfolioHandler
from src.strategies.base import Signal, SignalType


def frame(dates, opens, closes):
    """OHLCV frame with a timestamp column."""
    opens, closes = np.asarray(opens, float), np.asarray(closes, float)
    return pd.DataFrame({
        'timestamp': pd.to_datetime(dates, utc=True),
        'open': opens,
        'high': np.maximum(opens, closes) + 1.0,
        'low': np.minimum(opens, closes) - 0.5,
        'close': closes,
        'volume': 1_000_000.0,
    })


def random_walk(n, seed, start='2022-01-03', drift=0.0, vol=0.015, gap=0.004):
    """Business-day random walk with independent overnight gaps."""
    rng = np.random.default_rng(seed)
    gaps = rng.normal(0, gap, n)
    moves = rng.normal(drift, vol, n)
    closes, opens, previous = np.empty(n), np.empty(n), 100.0
    for i in range(n):
        opens[i] = previous * np.exp(gaps[i])
        closes[i] = previous = opens[i] * np.exp(moves[i])
    data = frame(pd.bdate_range(start, periods=n), opens, closes)
    data['volume'] = rng.uniform(5e5, 2e6, n)
    return data


def trending(n, seed):
    """Random walk with alternating drift regimes, so every strategy trades."""
    rng = np.random.default_rng(seed)
    drift = np.repeat(rng.choice([-0.012, 0.0, 0.012], size=n // 25 + 1), 25)[:n]
    moves = drift + rng.normal(0, 0.012, n)
    closes = 100 * np.exp(np.cumsum(moves))
    opens = np.concatenate([[100.0], closes[:-1]]) * np.exp(rng.normal(0, 0.003, n))
    data = frame(pd.bdate_range('2022-01-03', periods=n), opens, closes)
    data['volume'] = rng.uniform(5e5, 2e6, n)
    return data


def _supported(cls, **kwargs):
    known = inspect.signature(cls.__init__).parameters
    return {k: v for k, v in kwargs.items() if k in known}


def make_engine(directory, frames, strategy, capital=100000.0, costs=None, portfolio=None):
    """Write the frames as CSV and wire an engine with zero costs unless given."""
    for symbol, data in frames.items():
        data.to_csv(directory / f"{symbol}.csv", index=False)
    parameters = dict(commission_rate=0.0, slippage_bps=0.0, market_impact_bps=0.0,
                      half_spread_bps=0.0)
    parameters.update(costs or {})
    return BacktestEngine(
        data_handler=HistoricalDataHandler(list(frames), directory),
        execution_handler=SimulatedExecutionHandler(
            **_supported(SimulatedExecutionHandler, **parameters)),
        portfolio_handler=PortfolioHandler(
            capital, **_supported(PortfolioHandler, **(portfolio or {}))),
        strategy=strategy,
    )


class Scripted:
    """Emits (date, symbol) -> (signal type, shares) decisions."""

    name = 'scripted'

    def __init__(self, script):
        self.script = script

    def generate_signals_for_symbol(self, symbol, data):
        key = (str(data.index[-1].date()), symbol)
        if key not in self.script:
            return []
        kind, shares = self.script[key]
        metadata = {} if shares is None else {'quantity': shares}
        return [Signal(timestamp=data.index[-1], symbol=symbol, signal_type=SignalType[kind],
                       price=float(data['close'].iloc[-1]), metadata=metadata)]
