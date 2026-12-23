#!/usr/bin/env python3
"""
Replay of the simplified momentum strategy.
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(Path(__file__).parent))

from signal_report import run_signal_report
from src.strategies.momentum_simplified import SimplifiedMomentumStrategy


def main() -> int:
    """Report the strategy with per-period net returns (portfolio_metrics)."""
    strategy = SimplifiedMomentumStrategy(
        rsi_period=14, ema_fast=12, ema_slow=26, macd_signal=9,
        macd_histogram_threshold=0.0005, position_size=0.15, stop_loss_pct=0.02,
        take_profit_pct=0.03, min_holding_period=10, use_trailing_stop=True,
        trailing_stop_pct=0.015,
    )
    return 0 if run_signal_report(strategy, 'strategy2_simplified') else 1


if __name__ == "__main__":
    sys.exit(main())
