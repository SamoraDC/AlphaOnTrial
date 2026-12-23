"""Shared pytest configuration.

This project is backtest-only by default. Tests that contact a broker or launch the
trading scripts are not collected unless RUN_EXTERNAL_TESTS=1 is set on purpose.
"""

import os

collect_ignore = []

if os.environ.get("RUN_EXTERNAL_TESTS") != "1":
    # load_dotenv() searches parent folders; tests must not pick up real credentials
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"
    for name in ("ALPACA_API_KEY", "ALPACA_SECRET_KEY"):
        os.environ.pop(name, None)
    collect_ignore += [
        "test_alpaca_quick.py",  # calls the Alpaca API as soon as it is imported
        "test_alpaca_api_limits.py",  # calls the Alpaca API
        "integration/test_autonomous_system.py",  # runs scripts/autonomous_trading_system.sh
        "integration/test_observability_integration.py",  # scrapes live local services
        "observability/test_api.py",  # starts a server on port 8000
        "observability/test_integration.py",  # starts servers and websockets
        "observability/test_performance.py",  # needs the running services
        "observability/test_startup.py",  # runs the start script against live services
    ]
