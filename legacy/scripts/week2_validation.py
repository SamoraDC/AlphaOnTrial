#!/usr/bin/env python3
"""
Replay of the momentum, simplified momentum and mean reversion strategies.
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(Path(__file__).parent))

from signal_report import run_signal_report
from src.strategies.momentum import MomentumStrategy
from src.strategies.momentum_simplified import SimplifiedMomentumStrategy
from src.strategies.mean_reversion import MeanReversion


def main() -> int:
    """Report each strategy with per-period net returns (portfolio_metrics)."""
    strategies = {
        'week2_momentum': MomentumStrategy(
            rsi_period=14, rsi_oversold=30, rsi_overbought=70, ema_fast=12,
            ema_slow=26, macd_signal=9, position_size=0.15, stop_loss_pct=0.02,
            take_profit_pct=0.03, macd_histogram_threshold=0.0005,
            volume_confirmation=True, volume_multiplier=1.05,
            use_trailing_stop=True, trailing_stop_pct=0.015,
        ),
        'week2_simplified_momentum': SimplifiedMomentumStrategy(
            rsi_period=14, ema_fast=12, ema_slow=26, macd_signal=9,
            macd_histogram_threshold=0.0005, position_size=0.15,
            stop_loss_pct=0.02, take_profit_pct=0.03, min_holding_period=10,
            use_trailing_stop=True, trailing_stop_pct=0.015,
        ),
        'week2_mean_reversion': MeanReversion(
            bb_period=20, bb_std=2.0, position_size=0.15, stop_loss_pct=0.02,
            take_profit_pct=0.03, touch_threshold=1.001,
        ),
    }
    reports = [run_signal_report(s, name) for name, s in strategies.items()]
    return 0 if all(reports) else 1


if __name__ == "__main__":
    sys.exit(main())
