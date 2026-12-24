"""
Event-driven backtesting framework.
"""

from .engine import BacktestEngine, BacktestError, StrategyError
from .data_handler import HistoricalDataHandler
from .execution_handler import SimulatedExecutionHandler
from .portfolio_handler import PortfolioHandler
from .performance import PerformanceAnalyzer

__all__ = [
    'BacktestEngine',
    'BacktestError',
    'StrategyError',
    'HistoricalDataHandler',
    'SimulatedExecutionHandler',
    'PortfolioHandler',
    'PerformanceAnalyzer',
]
