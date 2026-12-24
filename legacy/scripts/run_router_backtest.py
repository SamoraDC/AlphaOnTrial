#!/usr/bin/env python3
"""
Backtest the strategy router on local data.

The regime, and so the strategy, is chosen bar by bar from data up to that bar.
The output is a measurement of one historical sample with default parameters. It
is not evidence that the system is ready to trade.
"""

import json
import math
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional

from loguru import logger

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.strategies.strategy_router import StrategyRouter
from src.backtesting.engine import BacktestEngine
from src.backtesting.data_handler import HistoricalDataHandler
from src.backtesting.execution_handler import SimulatedExecutionHandler
from src.backtesting.portfolio_handler import PortfolioHandler


def build_engine(
    data_handler: HistoricalDataHandler,
    initial_capital: float = 100000.0,
    execution_handler: Optional[SimulatedExecutionHandler] = None,
) -> BacktestEngine:
    """Engine with the router as strategy; each sub-strategy sets its own size."""
    return BacktestEngine(
        data_handler=data_handler,
        execution_handler=execution_handler or SimulatedExecutionHandler(),
        portfolio_handler=PortfolioHandler(initial_capital=initial_capital),
        strategy=StrategyRouter(enable_regime_detection=True, min_confidence=0.5),
    )


def _json_value(value: Any) -> Any:
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def run_router_backtest(
    symbols: Optional[List[str]] = None,
    data_dir: Optional[Path] = None,
    output_dir: Optional[Path] = None,
    initial_capital: float = 100000.0,
):
    """Run the backtest and save the metrics as JSON."""
    symbols = symbols or ['AAPL', 'MSFT', 'GOOGL']
    data_handler = HistoricalDataHandler(
        symbols=symbols, data_dir=data_dir or project_root / 'data' / 'historical')
    engine = build_engine(data_handler, initial_capital)
    results = engine.run()
    metrics = results['metrics']

    for key, value in metrics.items():
        logger.info(f"  {key:26s}: {value}")
    engine.strategy.print_routing_summary()

    output_dir = output_dir or project_root / "data" / "backtest_results"
    output_dir.mkdir(parents=True, exist_ok=True)
    stamps = results['equity_curve']['timestamp']
    report = {
        'strategy': 'StrategyRouter',
        'generated_at': datetime.now().isoformat(),
        'symbols': symbols,
        'period': {'start': stamps.iloc[0].isoformat(), 'end': stamps.iloc[-1].isoformat()},
        'initial_capital': initial_capital,
        'metrics': {k: _json_value(v) for k, v in metrics.items()},
        'costs': results['costs'],
        'unfilled_orders': len(results['unfilled_orders']),
        'routing_summary': engine.strategy.get_routing_summary(),
    }
    output_file = output_dir / f"router_backtest_{datetime.now():%Y%m%d_%H%M%S}.json"
    output_file.write_text(json.dumps(report, indent=2, allow_nan=False))
    logger.info(f"Results saved to: {output_file}")
    return results, metrics


if __name__ == "__main__":
    run_router_backtest()
