"""
Turn a strategy's signals into per-period returns net of costs.

This is a small accounting tool for research scripts, not a replacement for the
backtesting engine. Convention: a signal computed from the close of bar t is
filled at the close of bar t + execution_lag, so the new position first earns
the return of the bar after that.
"""

from typing import Any, Dict, List, Sequence

import numpy as np
import pandas as pd

from src.strategies.base import Signal, SignalType

TARGETS = {SignalType.LONG: 1.0, SignalType.SHORT: -1.0, SignalType.EXIT: 0.0}


def net_returns_from_signals(
    close: pd.Series,
    signals: Sequence[Signal],
    cost_bps: float,
    execution_lag: int = 1,
) -> pd.DataFrame:
    """
    Per-bar returns of one symbol trading its full sleeve on each signal.

    Args:
        close: Adjusted close prices with a unique, increasing index
        signals: Signals for this symbol, timestamped with index labels
        cost_bps: Commission, spread and slippage per unit of turnover
        execution_lag: Bars between the signal and its fill (at least 0)

    Returns:
        DataFrame with position (held during the bar), gross, cost and net.
        A position still open at the end is charged its closing cost.
    """
    if execution_lag < 0 or cost_bps < 0:
        raise ValueError("execution_lag and cost_bps must be non-negative")
    if not (close.index.is_unique and close.index.is_monotonic_increasing):
        raise ValueError("close must have a unique, increasing index")

    target = pd.Series(np.nan, index=close.index)
    for signal in sorted(signals, key=lambda s: s.timestamp):
        if signal.signal_type in TARGETS:
            target.loc[[signal.timestamp]] = TARGETS[signal.signal_type]
    # Position established at each close, after the execution delay
    filled = target.ffill().shift(execution_lag).fillna(0.0)

    position = filled.shift(1).fillna(0.0)
    gross = position * close.pct_change().fillna(0.0)
    turnover = filled.diff().abs().fillna(filled.abs())
    turnover.iloc[-1] += abs(filled.iloc[-1])
    cost = turnover * cost_bps / 1e4
    return pd.DataFrame(
        {"position": position, "filled": filled, "gross": gross,
         "cost": cost, "net": gross - cost}
    )


def summarize(net: pd.Series, periods_per_year: int) -> Dict[str, float]:
    """Compounded return, annualised Sharpe (zero risk-free rate) and drawdown."""
    values = np.asarray(net, dtype=float)
    if len(values) < 2 or not np.isfinite(values).all():
        raise ValueError("At least two finite per-period returns are required")
    equity = np.cumprod(1 + values)
    peak = np.maximum.accumulate(np.maximum(equity, 1.0))
    std = values.std(ddof=1)
    return {
        "total_return": float(equity[-1] - 1),
        "sharpe_ratio": float(values.mean() / std * np.sqrt(periods_per_year))
        if std > 0 else 0.0,
        "max_drawdown": float((1 - equity / peak).max()),
        "n_periods": float(len(values)),
    }


def trade_returns(frame: pd.DataFrame) -> List[float]:
    """Compounded net return of each holding episode, including both costs."""
    trades: List[float] = []
    growth = 1.0
    for held, filled, gross, cost in zip(
        frame["position"], frame["filled"], frame["gross"], frame["cost"]
    ):
        growth *= 1 + gross
        if filled == held:
            continue
        unit_cost = cost / abs(filled - held)
        if held != 0:
            trades.append(growth * (1 - unit_cost * abs(held)) - 1)
        growth = 1 - unit_cost * abs(filled)

    last = frame.iloc[-1]
    if last["filled"] != 0:
        # Close whatever is still open; summary costs already include this
        exit_cost = last["cost"] if last["filled"] == last["position"] else (
            last["cost"] * abs(last["filled"])
            / (abs(last["filled"]) + abs(last["filled"] - last["position"]))
        )
        trades.append(growth * (1 - exit_cost) - 1)
    return trades


def portfolio_metrics(
    market_data: Dict[str, pd.DataFrame],
    signals: Sequence[Signal],
    cost_bps: float = 5.0,
    periods_per_year: int = 252,
    execution_lag: int = 1,
) -> Dict[str, Any]:
    """
    Equal-capital portfolio of per-symbol sleeves, rebalanced every bar.

    A sleeve is in cash on dates where its symbol has no bar. The rebalancing
    between sleeves is not charged.
    """
    if not market_data:
        raise ValueError("No market data")
    nets, trades = {}, []
    for symbol, data in market_data.items():
        own = [s for s in signals if s.symbol == symbol]
        frame = net_returns_from_signals(data["close"], own, cost_bps, execution_lag)
        nets[symbol] = frame["net"]
        trades.extend(trade_returns(frame))

    net = pd.DataFrame(nets).sort_index().fillna(0.0).mean(axis=1)
    wins = [t for t in trades if t > 0]
    losses = [t for t in trades if t < 0]
    return {
        **summarize(net, periods_per_year),
        "cost_bps": cost_bps,
        "total_trades": len(trades),
        "winning_trades": len(wins),
        "losing_trades": len(losses),
        "win_rate": len(wins) / len(trades) if trades else 0.0,
        "avg_win": float(np.mean(wins)) if wins else 0.0,
        "avg_loss": float(np.mean(losses)) if losses else 0.0,
        "profit_factor": sum(wins) / -sum(losses) if losses else 0.0,
        "total_signals": len(signals),
    }
