"""Shared pytest configuration.

This project is backtest-only by default. Tests that contact a broker or launch the
trading scripts are not collected unless RUN_EXTERNAL_TESTS=1 is set on purpose.
"""

import os

collect_ignore = []

if os.environ.get("RUN_EXTERNAL_TESTS") != "1":
    collect_ignore += [
        "test_alpaca_quick.py",  # calls the Alpaca API as soon as it is imported
        "test_alpaca_api_limits.py",  # calls the Alpaca API
        "integration/test_autonomous_system.py",  # runs scripts/autonomous_trading_system.sh
    ]
