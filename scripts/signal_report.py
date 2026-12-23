"""
Shared driver for the signal-replay scripts.

Statistics come from per-bar portfolio returns net of costs, with fills one bar
after the signal. They describe one historical window that has also been used
to tune the strategies, so they are in-sample and are not evidence of an edge.
"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from loguru import logger

from src.api.alpaca_client import AlpacaClient
from src.utils.signal_returns import portfolio_metrics

SYMBOLS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA']
COST_BPS = 5.0
RESULTS_DIR = Path(__file__).parent.parent / 'data' / 'backtest_results'


def run_signal_report(
    strategy: Any,
    name: str,
    symbols: Optional[List[str]] = None,
    days: int = 180,
    end: Optional[datetime] = None,
) -> Optional[Dict[str, Any]]:
    """
    Fetch adjusted daily bars, replay the strategy and save the statistics.

    Pass ``end`` to reproduce an earlier run; the default is the current time.
    """
    symbols = symbols or SYMBOLS
    end = end or datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    client = AlpacaClient()

    market_data, signals, failed = {}, [], {}
    for symbol in symbols:
        try:
            data = client.get_historical_bars(symbol=symbol, start=start, end=end)
            if data is None or len(data) == 0:
                raise ValueError("no data returned")
            data.attrs['symbol'] = symbol
            signals.extend(strategy.generate_signals(data))
            market_data[symbol] = data
        except Exception as e:
            logger.error(f"{symbol}: {e}")
            failed[symbol] = str(e)

    if not market_data:
        logger.error("No data loaded")
        return None
    if failed:
        logger.warning(f"Results exclude symbols that failed: {sorted(failed)}")

    metrics = portfolio_metrics(market_data, signals, cost_bps=COST_BPS)
    logger.info(f"{name} (in-sample, net of {COST_BPS} bps per side)")
    for key, value in metrics.items():
        logger.info(f"  {key}: {value:.4f}")

    report = {
        'strategy': name,
        'parameters': strategy.parameters,
        'period': {'start': start.isoformat(), 'end': end.isoformat()},
        'symbols': sorted(market_data),
        'failed_symbols': failed,
        'price_adjustment': 'all',
        'execution': 'close of the bar after the signal',
        'sample': 'in-sample',
        'metrics': metrics,
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = end.strftime('%Y%m%d_%H%M%S')
    output = RESULTS_DIR / f"{name}_{stamp}.json"
    output.write_text(json.dumps(report, indent=2, default=str))
    logger.info(f"Saved {output}")
    return report
