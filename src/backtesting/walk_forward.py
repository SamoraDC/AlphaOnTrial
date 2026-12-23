"""
Walk-forward analysis.

Parameters are chosen on a training window and evaluated on a later test window.
Windows are half-open [start, end): no bar belongs to both, and an embargo can
separate them. Test windows never overlap, so their returns can be stitched.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import product
from math import isnan
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from loguru import logger

from src.backtesting import metrics as formulas
from src.backtesting.data_handler import HistoricalDataHandler
from src.backtesting.engine import BacktestEngine
from src.backtesting.execution_handler import SimulatedExecutionHandler
from src.backtesting.portfolio_handler import PortfolioHandler


@dataclass
class WalkForwardWindow:
    """One window; train_end and test_end are exclusive."""
    train_start: datetime
    train_end: datetime
    test_start: datetime
    test_end: datetime
    window_id: int


class WalkForwardAnalyzer:
    """Rolling train/test evaluation of a parameterised strategy."""

    def __init__(
        self,
        train_period_days: int = 252,
        test_period_days: int = 63,
        step_size_days: Optional[int] = None,
        optimization_metric: str = 'sharpe_ratio',
        embargo_days: int = 0,
        execution_parameters: Optional[Dict[str, Any]] = None,
    ):
        """
        Args:
            train_period_days: Calendar days of each training window
            test_period_days: Calendar days of each test window
            step_size_days: Calendar days between windows (default: test period)
            optimization_metric: Engine metric maximised on training data
            embargo_days: Calendar days skipped between train and test
            execution_parameters: Arguments of SimulatedExecutionHandler

        Raises:
            ValueError: If the step is shorter than the test period
        """
        step = test_period_days if step_size_days is None else step_size_days
        if train_period_days <= 0 or test_period_days <= 0 or embargo_days < 0:
            raise ValueError("Periods must be positive and the embargo non-negative")
        if step < test_period_days:
            raise ValueError("step_size_days below test_period_days would overlap test windows")
        self.train_period = train_period_days
        self.test_period = test_period_days
        self.step_size = step
        self.embargo = embargo_days
        self.optimization_metric = optimization_metric
        self.execution_parameters = execution_parameters or {}

    def create_windows(self, data: pd.DataFrame) -> List[WalkForwardWindow]:
        """Windows over a DataFrame with a sorted datetime index."""
        windows: List[WalkForwardWindow] = []
        last = data.index[-1]
        train_start = data.index[0]
        while True:
            train_end = train_start + timedelta(days=self.train_period)
            test_start = train_end + timedelta(days=self.embargo)
            test_end = test_start + timedelta(days=self.test_period)
            # The end is exclusive, so a window ending the day after the last bar is complete
            if test_end > last + timedelta(days=1):
                break
            windows.append(WalkForwardWindow(
                train_start, train_end, test_start, test_end, len(windows)))
            train_start = train_start + timedelta(days=self.step_size)
        logger.info(f"Created {len(windows)} walk-forward windows")
        return windows

    def _backtest(
        self, strategy, data: pd.DataFrame, symbol: str, initial_capital: float,
        start: datetime,
    ) -> tuple:
        """Trade from start to the end of data; earlier rows are warm-up only."""
        data_handler = HistoricalDataHandler.from_frames({symbol: data})
        execution = SimulatedExecutionHandler(**self.execution_parameters)
        portfolio = PortfolioHandler(initial_capital=initial_capital)
        engine = BacktestEngine(
            data_handler, execution, portfolio, strategy, start_date=start)
        return engine.run(), portfolio, execution

    def run_analysis(
        self,
        strategy_class: type,
        data: pd.DataFrame,
        parameter_grid: Dict[str, List[Any]],
        symbol: str = "UNKNOWN",
        initial_capital: float = 100000.0,
    ) -> Dict[str, Any]:
        """
        Optimise on each training window and evaluate on the following test window.

        strategy_class is instantiated as strategy_class(**parameters).
        """
        if not data.index.is_monotonic_increasing:
            raise ValueError("data must be sorted by time")
        results, returns = [], []
        for window in self.create_windows(data):
            train = data[(data.index >= window.train_start) & (data.index < window.train_end)]
            seen = data[data.index < window.test_end]
            test_rows = int((seen.index >= window.test_start).sum())
            if len(train) < 30 or test_rows < 10:
                logger.warning(f"Insufficient data in window {window.window_id}, skipping")
                continue
            params, trials = self._optimize_parameters(
                strategy_class, train, parameter_grid, symbol, initial_capital)
            run, portfolio, execution = self._backtest(
                strategy_class(**params), seen, symbol, initial_capital, window.test_start)

            # Charge the cost of closing whatever is still open
            equity = run['equity_curve']['equity'].to_numpy().copy()
            equity[-1] -= portfolio.gross_exposure() * execution.cost_rate_estimate
            window_returns = formulas.returns_from_equity(equity, initial_capital)
            returns.extend(window_returns)
            drawdown = formulas.max_drawdown(equity, initial_capital)[0]
            results.append({
                'window_id': window.window_id,
                'train_start': window.train_start, 'train_end': window.train_end,
                'test_start': window.test_start, 'test_end': window.test_end,
                'best_params': params, 'trials': trials, 'test_results': run,
                'sharpe_ratio': formulas.sharpe_ratio(window_returns, 0.02),
                'total_return': float(equity[-1] / initial_capital - 1),
                'max_drawdown': abs(drawdown),
            })
        return {
            'windows': results,
            'aggregated': self._aggregate_results(results, returns),
            'symbol': symbol,
        }

    def _optimize_parameters(
        self, strategy_class: type, data: pd.DataFrame,
        parameter_grid: Dict[str, List[Any]], symbol: str, initial_capital: float,
    ) -> tuple:
        """Best parameters on training data and the number of combinations tried."""
        names = list(parameter_grid)
        combinations = list(product(*parameter_grid.values()))
        best_score, best_params = -np.inf, None
        for combination in combinations:
            params = dict(zip(names, combination))
            run, _, _ = self._backtest(
                strategy_class(**params), data, symbol, initial_capital, data.index[0])
            score = run['metrics'][self.optimization_metric]
            if not isnan(score) and score > best_score:
                best_score, best_params = score, params
        if best_params is None:
            raise ValueError(
                f"{self.optimization_metric} is undefined for every parameter set "
                "(no trades in the training window?)")
        logger.info(f"Best parameters {best_params} ({self.optimization_metric}={best_score:.4f})")
        return best_params, len(combinations)

    def _aggregate_results(
        self, windows: List[Dict[str, Any]], returns: List[float]
    ) -> Dict[str, Any]:
        """Statistics of the stitched out-of-sample returns and of the windows."""
        if not windows:
            return {}
        window_returns = [w['total_return'] for w in windows]
        sharpes = [w['sharpe_ratio'] for w in windows if not isnan(w['sharpe_ratio'])]
        periods = formulas.infer_periods_per_year(
            windows[0]['test_results']['equity_curve']['timestamp'])
        sharpe = formulas.sharpe_ratio(returns, 0.02, periods)
        error = formulas.sharpe_standard_error(returns, 0.02, periods)
        low, high = formulas.sharpe_confidence_interval(sharpe, error)
        return {
            'num_windows': len(windows),
            'oos_sharpe': sharpe,
            'oos_sharpe_std_error': error,
            'oos_sharpe_ci': (low, high),
            'avg_sharpe': float(np.mean(sharpes)) if sharpes else float('nan'),
            'std_sharpe': float(np.std(sharpes)) if sharpes else float('nan'),
            'avg_return': float(np.mean(window_returns)),
            'std_return': float(np.std(window_returns)),
            'compound_return': float(np.prod([1 + r for r in window_returns]) - 1),
            'avg_drawdown': float(np.mean([w['max_drawdown'] for w in windows])),
            'max_drawdown': float(max(w['max_drawdown'] for w in windows)),
            'win_rate': sum(r > 0 for r in window_returns) / len(window_returns),
        }
