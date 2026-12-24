#!/usr/bin/env python3
"""
Replay of the momentum strategy with its default parameters.
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(Path(__file__).parent))

from signal_report import run_signal_report
from src.strategies.momentum import MomentumStrategy


def main() -> int:
    """Report the strategy with per-period net returns (portfolio_metrics)."""
    return 0 if run_signal_report(MomentumStrategy(), 'week3.5_momentum') else 1


if __name__ == "__main__":
    sys.exit(main())
