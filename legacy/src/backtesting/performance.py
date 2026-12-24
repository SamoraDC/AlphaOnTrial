"""
Performance analysis: trade reconstruction plus the formulas in metrics.py.
"""

from typing import Dict, List, Optional

import pandas as pd
from loguru import logger

from src.models.portfolio import PerformanceMetrics
from src.models.events import FillEvent
from . import metrics as formulas


class PerformanceAnalyzer:
    """
    Turns an equity curve and a fill log into PerformanceMetrics.

    Returns, drawdown and volatility are percentages; ratios are plain numbers.
    Trade PnL is net of entry and exit commission and of borrow fees.
    """

    def __init__(self, risk_free_rate: float = 0.02, periods_per_year: Optional[float] = None):
        """
        Args:
            risk_free_rate: Annual risk-free rate for Sharpe and Sortino
            periods_per_year: Annualisation factor; inferred from timestamps if None
        """
        self.risk_free_rate = risk_free_rate
        self.periods_per_year = periods_per_year
        self.fills: List[FillEvent] = []
        self.trades: List[Dict] = []
        self._open: Dict[str, Dict] = {}

    def record_fill(self, fill: FillEvent):
        """Record a fill and close round trips using average cost."""
        self.fills.append(fill)
        quantity, price = fill.quantity, fill.fill_price
        per_share_fee = fill.commission / abs(quantity) if quantity else 0.0
        book = self._open.get(fill.symbol)

        if book is not None and book['quantity'] * quantity < 0:
            position = book['quantity']
            closed = min(abs(position), abs(quantity))
            share = closed / abs(position)
            sign = 1 if position > 0 else -1
            carried = book['costs'] * share
            pnl = closed * (price - book['price']) * sign - carried - per_share_fee * closed
            self.trades.append({
                'symbol': fill.symbol, 'quantity': sign * closed, 'entry_price': book['price'],
                'exit_price': price, 'exit_time': fill.timestamp, 'pnl': pnl,
            })
            book['costs'] -= carried
            book['quantity'] += sign * -closed
            quantity += sign * closed
            if book['quantity'] == 0:
                del self._open[fill.symbol]
                book = None

        if quantity == 0:
            return
        fee = per_share_fee * abs(quantity)
        if book is None:
            self._open[fill.symbol] = {'quantity': quantity, 'price': price, 'costs': fee}
        else:
            total = book['quantity'] + quantity
            book['price'] = (book['quantity'] * book['price'] + quantity * price) / total
            book['quantity'] = total
            book['costs'] += fee

    def record_financing(self, symbol: str, amount: float):
        """Attribute a borrow fee to the open trade of a symbol."""
        if symbol in self._open:
            self._open[symbol]['costs'] += amount

    def calculate_performance_metrics(
        self, equity_curve: pd.DataFrame, initial_capital: float,
    ) -> PerformanceMetrics:
        """Compute metrics from the marked-to-market equity curve."""
        if equity_curve.empty:
            logger.warning("Empty equity curve, returning empty metrics")
            nan = float('nan')
            return PerformanceMetrics(
                sharpe_ratio=nan, sortino_ratio=nan, calmar_ratio=nan, volatility=nan)

        timestamps = equity_curve['timestamp'] if 'timestamp' in equity_curve else None
        core = formulas.summarize(
            equity_curve['equity'], initial_capital, timestamps,
            self.risk_free_rate, self.periods_per_year,
        )
        result = PerformanceMetrics(
            total_return=core['total_return'] * 100,
            annual_return=core['annual_return'] * 100,
            sharpe_ratio=core['sharpe_ratio'],
            sharpe_std_error=core['sharpe_std_error'],
            sharpe_ci_low=core['sharpe_ci_low'],
            sharpe_ci_high=core['sharpe_ci_high'],
            sortino_ratio=core['sortino_ratio'],
            max_drawdown=abs(core['max_drawdown']) * 100,
            max_drawdown_duration=core['max_drawdown_duration'],
            volatility=core['volatility'] * 100,
            calmar_ratio=core['calmar_ratio'],
            n_periods=core['n_periods'],
            periods_per_year=core['periods_per_year'],
            **formulas.trade_statistics([t['pnl'] for t in self.trades]),
        )
        logger.info(
            f"Performance: Return={result.total_return:.2f}%, Sharpe={result.sharpe_ratio:.2f} "
            f"[{result.sharpe_ci_low:.2f}, {result.sharpe_ci_high:.2f}], "
            f"MaxDD={result.max_drawdown:.2f}%"
        )
        return result
