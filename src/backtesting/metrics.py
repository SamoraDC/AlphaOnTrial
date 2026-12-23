"""
Performance metric formulas for backtesting.

This module is the single source of the formulas. Every function works on the
marked-to-market equity curve or on per-period returns derived from it.
Undefined quantities (for example the Sharpe ratio of a zero-variance series)
are returned as NaN, never as 0.
"""

from typing import Any, Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

_EPS = 1e-12
_Z95 = 1.959963984540054


def infer_periods_per_year(timestamps: Sequence) -> float:
    """Infer the annualisation factor from bar timestamps (252 if unknown)."""
    if timestamps is None or len(timestamps) < 2:
        return 252.0
    index = pd.DatetimeIndex(pd.to_datetime(list(timestamps), utc=True))
    gap_days = float(np.median(np.diff(index.as_unit('ns').asi8))) / 86_400e9
    if gap_days >= 27:
        return 12.0
    if gap_days >= 6:
        return 52.0
    days = 365.0 if np.mean(index.dayofweek >= 5) > 0.2 else 252.0
    if gap_days >= 0.9:
        return days
    bars_per_day = float(np.median(pd.Series(index.date).value_counts()))
    return days * bars_per_day


def returns_from_equity(equity: Sequence[float], initial_capital: float) -> np.ndarray:
    """Simple per-period returns, counting the move away from initial capital."""
    values = np.asarray(list(equity), dtype=float)
    if values.size and not np.isclose(values[0], initial_capital, rtol=0, atol=1e-9):
        values = np.concatenate([[initial_capital], values])
    if values.size < 2:
        return np.array([], dtype=float)
    return values[1:] / values[:-1] - 1.0


def _excess(returns: Sequence[float], risk_free_rate: float, periods: float) -> np.ndarray:
    values = np.asarray(returns, dtype=float)
    values = values[np.isfinite(values)]
    return values - risk_free_rate / periods


def sharpe_ratio(returns, risk_free_rate: float = 0.0, periods_per_year: float = 252.0) -> float:
    """Annualised Sharpe ratio; NaN if undefined."""
    excess = _excess(returns, risk_free_rate, periods_per_year)
    if excess.size < 2:
        return float('nan')
    std = excess.std(ddof=1)
    if std <= _EPS:
        return float('nan')
    return float(excess.mean() / std * np.sqrt(periods_per_year))


def sortino_ratio(returns, risk_free_rate: float = 0.0, periods_per_year: float = 252.0) -> float:
    """Annualised Sortino ratio; downside deviation uses every observation."""
    excess = _excess(returns, risk_free_rate, periods_per_year)
    if excess.size < 2:
        return float('nan')
    downside = np.sqrt(np.mean(np.minimum(excess, 0.0) ** 2))
    if downside <= _EPS:
        return float('nan')
    return float(excess.mean() / downside * np.sqrt(periods_per_year))


def sharpe_standard_error(
    returns, risk_free_rate: float = 0.0, periods_per_year: float = 252.0,
    lags: Optional[int] = None,
) -> float:
    """
    HAC standard error of the annualised Sharpe ratio.

    Delta method on the first two moments with a Newey-West (Bartlett) long-run
    covariance (Lo 2002; Ledoit and Wolf 2008). Annualisation is by the square
    root of periods per year.
    """
    excess = _excess(returns, risk_free_rate, periods_per_year)
    n = excess.size
    if n < 3:
        return float('nan')
    mean = excess.mean()
    second = np.mean(excess ** 2)
    var = second - mean ** 2
    if var <= _EPS ** 2:
        return float('nan')
    if lags is None:
        lags = int(np.floor(4 * (n / 100.0) ** (2.0 / 9.0)))
    lags = min(max(lags, 0), n - 1)
    moments = np.column_stack([excess - mean, excess ** 2 - second])
    long_run = moments.T @ moments / n
    for lag in range(1, lags + 1):
        cov = moments[lag:].T @ moments[:-lag] / n
        long_run += (1.0 - lag / (lags + 1.0)) * (cov + cov.T)
    gradient = np.array([second / var ** 1.5, -mean / (2.0 * var ** 1.5)])
    variance = float(gradient @ long_run @ gradient) / n
    return float(np.sqrt(max(variance, 0.0) * periods_per_year))


def sharpe_confidence_interval(sharpe: float, std_error: float) -> tuple:
    """Two-sided 95% normal confidence interval."""
    return sharpe - _Z95 * std_error, sharpe + _Z95 * std_error


def max_drawdown(equity: Sequence[float], initial_capital: float) -> tuple:
    """(worst drawdown as a negative fraction, in dollars, longest duration in bars)."""
    values = np.concatenate([[initial_capital], np.asarray(list(equity), dtype=float)])
    peak = np.maximum.accumulate(values)
    drawdown = values / peak - 1.0
    duration = longest = 0
    for value in drawdown:
        duration = duration + 1 if value < -_EPS else 0
        longest = max(longest, duration)
    return float(drawdown.min()), float((values - peak).min()), int(longest)


def annualized_return(total_return: float, num_periods: int, periods_per_year: float = 252.0) -> float:
    """Geometric annual growth rate; NaN when undefined or numerically unbounded."""
    if num_periods <= 0 or total_return <= -1.0:
        return float('nan') if num_periods <= 0 else -1.0
    exponent = np.log1p(total_return) * periods_per_year / num_periods
    return float(np.expm1(exponent)) if exponent < 700 else float('nan')


def trade_statistics(pnls: Sequence[float]) -> Dict[str, float]:
    """Statistics of closed trades, from net PnL per trade."""
    values = np.asarray(list(pnls), dtype=float)
    wins, losses = values[values > 0], values[values < 0]
    gross_loss = float(-losses.sum())
    if gross_loss > 0:
        profit_factor = float(wins.sum()) / gross_loss
    else:
        profit_factor = float('inf') if wins.size else float('nan')
    return {
        'total_trades': int(values.size),
        'winning_trades': int(wins.size),
        'losing_trades': int(losses.size),
        'win_rate': float(wins.size / values.size * 100) if values.size else 0.0,
        'profit_factor': profit_factor,
        'average_win': float(wins.mean()) if wins.size else 0.0,
        'average_loss': float(losses.mean()) if losses.size else 0.0,
        'largest_win': float(wins.max()) if wins.size else 0.0,
        'largest_loss': float(losses.min()) if losses.size else 0.0,
    }


def summarize(
    equity: Sequence[float], initial_capital: float, timestamps: Optional[Sequence] = None,
    risk_free_rate: float = 0.02, periods_per_year: Optional[float] = None,
) -> Dict[str, float]:
    """All equity-curve metrics as fractions (not percentages)."""
    equity = list(equity)
    periods = periods_per_year or infer_periods_per_year(timestamps)
    returns = returns_from_equity(equity, initial_capital)
    total = equity[-1] / initial_capital - 1.0 if equity else 0.0
    worst, worst_dollars, duration = max_drawdown(equity, initial_capital)
    annual = annualized_return(total, returns.size, periods)
    sharpe = sharpe_ratio(returns, risk_free_rate, periods)
    error = sharpe_standard_error(returns, risk_free_rate, periods)
    low, high = sharpe_confidence_interval(sharpe, error)
    return {
        'total_return': float(total),
        'annual_return': annual,
        'sharpe_ratio': sharpe,
        'sharpe_std_error': error,
        'sharpe_ci_low': float(low),
        'sharpe_ci_high': float(high),
        'sortino_ratio': sortino_ratio(returns, risk_free_rate, periods),
        'max_drawdown': worst,
        'max_drawdown_dollars': worst_dollars,
        'max_drawdown_duration': duration,
        'volatility': float(returns.std(ddof=1) * np.sqrt(periods)) if returns.size > 1 else float('nan'),
        'calmar_ratio': float(annual / abs(worst)) if worst < 0 else float('nan'),
        'n_periods': int(returns.size),
        'periods_per_year': float(periods),
    }


class PerformanceMetrics:
    """Dictionary-style metrics over Trade objects and an equity curve."""

    @staticmethod
    def calculate(
        trades: List[Any], equity_curve: pd.DataFrame, initial_capital: float,
        risk_free_rate: float = 0.02,
    ) -> Dict[str, Any]:
        """
        Calculate metrics. trades need a net ``pnl`` attribute.

        total_return is a fraction; max_drawdown_pct a negative percentage;
        max_drawdown is in dollars.
        """
        if equity_curve.empty:
            return PerformanceMetrics._empty_metrics()
        timestamps = equity_curve['timestamp'] if 'timestamp' in equity_curve else None
        core = summarize(equity_curve['equity'], initial_capital, timestamps, risk_free_rate)
        pnls = [t.pnl for t in trades]
        stats = trade_statistics(pnls)
        total_profit = sum(p for p in pnls if p > 0)
        total_loss = sum(p for p in pnls if p < 0)
        return {
            **core,
            'total_return_pct': core['total_return'] * 100,
            'max_drawdown': core['max_drawdown_dollars'],
            'max_drawdown_pct': core['max_drawdown'] * 100,
            'net_profit': total_profit + total_loss,
            'num_trades': stats['total_trades'],
            'num_winning': stats['winning_trades'],
            'num_losing': stats['losing_trades'],
            'win_rate': stats['win_rate'],
            'total_profit': total_profit,
            'total_loss': total_loss,
            'avg_win': stats['average_win'],
            'avg_loss': stats['average_loss'],
            'profit_factor': stats['profit_factor'],
            'expectancy': float(np.mean(pnls)) if pnls else 0.0,
        }

    @staticmethod
    def _empty_metrics() -> Dict[str, Any]:
        """Metrics of an empty backtest."""
        zero = ['total_return', 'total_return_pct', 'annual_return', 'net_profit', 'num_trades',
                'num_winning', 'num_losing', 'win_rate', 'total_profit', 'total_loss',
                'avg_win', 'avg_loss', 'expectancy', 'max_drawdown', 'max_drawdown_pct']
        undefined = ['sharpe_ratio', 'sortino_ratio', 'calmar_ratio', 'volatility', 'profit_factor']
        return {**{k: 0.0 for k in zero}, **{k: float('nan') for k in undefined}}
