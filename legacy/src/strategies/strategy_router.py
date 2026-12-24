"""
Strategy Router - Intelligent Strategy Selection

Routes each symbol to the optimal strategy based on:
1. Market regime detection (trending/ranging/volatile)
2. Symbol characteristics (volatility, liquidity)
3. Strategy performance history

This maximizes alpha generation by using the right strategy for each market condition.
"""

from typing import Dict, List, Any, Optional
import pandas as pd
from loguru import logger

from src.strategies.base import Strategy, Signal, SignalType
from src.strategies.momentum_simplified import SimplifiedMomentumStrategy
from src.strategies.mean_reversion import MeanReversion
from src.strategies.trend_following import TrendFollowingStrategy
from src.strategies.market_regime import RegimeDetector, MarketRegime


class StrategyRouter:
    """
    Intelligent strategy router that selects optimal strategy per symbol

    Features:
    - Market regime detection
    - Per-symbol strategy selection
    - Performance tracking
    - Automatic strategy switching
    """

    def __init__(
        self,
        regime_detector: Optional[RegimeDetector] = None,
        enable_regime_detection: bool = True,
        min_confidence: float = 0.6,
    ):
        """
        Initialize strategy router

        Args:
            regime_detector: Custom RegimeDetector instance
            enable_regime_detection: Whether to use regime detection
            min_confidence: Minimum confidence for regime-based routing
        """
        self.regime_detector = regime_detector or RegimeDetector()
        self.enable_regime_detection = enable_regime_detection
        self.min_confidence = min_confidence

        # Initialize all strategies
        self.strategies = {
            'momentum': SimplifiedMomentumStrategy(),
            'mean_reversion': MeanReversion(),
            'trend_following': TrendFollowingStrategy(),
        }

        # Strategy that opened each symbol's position; it keeps managing it
        self.position_owner: Dict[str, str] = {}
        self.name = "StrategyRouter"

        # Track routing decisions
        self.routing_history = {}  # {symbol: [{'timestamp': ..., 'strategy': ..., 'regime': ...}]}

        logger.info(
            f"StrategyRouter initialized with {len(self.strategies)} strategies | "
            f"Regime detection: {enable_regime_detection}"
        )

    def select_strategy(self, symbol: str, data: pd.DataFrame) -> Strategy:
        """
        Select optimal strategy for given symbol and market data

        Args:
            symbol: Stock symbol
            data: Historical price data

        Returns:
            Optimal Strategy instance
        """
        if not self.enable_regime_detection or len(data) < 100:
            # Default to momentum if regime detection disabled or insufficient data
            logger.info(f"{symbol}: Using default Momentum strategy (regime detection disabled)")
            self._record_routing(symbol, 'momentum', MarketRegime.UNKNOWN, 0.0, self._last_time(data))
            return self.strategies['momentum']

        # Detect market regime
        regime_info = self.regime_detector.detect_regime(data)
        regime = regime_info['regime']
        confidence = regime_info['confidence']

        # Select strategy based on regime
        if confidence < self.min_confidence:
            # Low confidence - use default momentum
            strategy_name = 'momentum'
            logger.info(
                f"{symbol}: Low confidence ({confidence:.2f}) - using default Momentum strategy"
            )
        else:
            # High confidence - use regime-optimal strategy
            strategy_map = {
                MarketRegime.TRENDING: 'trend_following',
                MarketRegime.RANGING: 'mean_reversion',
                MarketRegime.VOLATILE: 'momentum',
                MarketRegime.UNKNOWN: 'momentum',
            }
            strategy_name = strategy_map[regime]
            logger.info(
                f"{symbol}: Regime={regime.value.upper()} (conf={confidence:.2f}) → "
                f"Strategy={strategy_name.upper()} | {regime_info['recommendation']}"
            )

        # Record routing decision
        self._record_routing(symbol, strategy_name, regime, confidence, self._last_time(data))

        return self.strategies[strategy_name]

    def generate_signals(
        self,
        symbols_data: Dict[str, pd.DataFrame],
        force_strategy: Optional[str] = None
    ) -> List[Signal]:
        """
        Generate signals for multiple symbols using optimal strategies

        Args:
            symbols_data: Dictionary {symbol: DataFrame}
            force_strategy: Optional strategy name to force for all symbols

        Returns:
            Combined list of signals from all strategies
        """
        all_signals = []

        for symbol, data in symbols_data.items():
            # Set symbol attribute on dataframe
            data = data.copy()
            data.attrs['symbol'] = symbol

            # Select optimal strategy
            if force_strategy and force_strategy in self.strategies:
                strategy = self.strategies[force_strategy]
                logger.info(f"{symbol}: Using forced strategy: {force_strategy}")
            else:
                strategy = self.select_strategy(symbol, data)

            # A failing strategy must stop the caller, not be skipped
            signals = strategy.generate_signals(data)
            all_signals.extend(signals)
            logger.info(f"{symbol}: Generated {len(signals)} signals using {strategy.name}")

        logger.info(f"Total signals generated: {len(all_signals)} across {len(symbols_data)} symbols")
        return all_signals

    def _record_routing(
        self,
        symbol: str,
        strategy_name: str,
        regime: MarketRegime,
        confidence: float,
        timestamp: Any = None,
    ):
        """Record routing decision for analysis"""
        if symbol not in self.routing_history:
            self.routing_history[symbol] = []

        self.routing_history[symbol].append({
            'timestamp': timestamp,
            'strategy': strategy_name,
            'regime': regime.value,
            'confidence': confidence,
        })

    def get_routing_summary(self) -> Dict[str, Any]:
        """
        Get summary of routing decisions

        Returns:
            Dictionary with routing statistics
        """
        summary = {
            'total_symbols': len(self.routing_history),
            'strategy_usage': {
                'momentum': 0,
                'mean_reversion': 0,
                'trend_following': 0,
            },
            'regime_distribution': {
                'trending': 0,
                'ranging': 0,
                'volatile': 0,
                'unknown': 0,
            },
            'avg_confidence': 0.0,
        }

        total_decisions = 0
        total_confidence = 0.0

        for symbol, history in self.routing_history.items():
            for decision in history:
                # Count strategy usage
                strategy = decision['strategy']
                if strategy in summary['strategy_usage']:
                    summary['strategy_usage'][strategy] += 1

                # Count regime distribution
                regime = decision['regime']
                if regime in summary['regime_distribution']:
                    summary['regime_distribution'][regime] += 1

                # Sum confidence
                total_confidence += decision['confidence']
                total_decisions += 1

        if total_decisions > 0:
            summary['avg_confidence'] = total_confidence / total_decisions

        return summary

    def print_routing_summary(self):
        """Print formatted routing summary"""
        summary = self.get_routing_summary()

        logger.info("\n" + "=" * 80)
        logger.info("STRATEGY ROUTER SUMMARY")
        logger.info("=" * 80)

        logger.info(f"\nTotal Symbols: {summary['total_symbols']}")

        logger.info("\nStrategy Usage:")
        for strategy, count in summary['strategy_usage'].items():
            logger.info(f"  {strategy:20s}: {count:3d} symbols")

        logger.info("\nRegime Distribution:")
        for regime, count in summary['regime_distribution'].items():
            logger.info(f"  {regime:20s}: {count:3d} decisions")

        logger.info(f"\nAverage Confidence: {summary['avg_confidence']:.2%}")
        logger.info("=" * 80 + "\n")

    @staticmethod
    def _last_time(data: pd.DataFrame) -> Any:
        return data.index[-1] if len(data) else None

    def generate_signals_per_symbol(
        self,
        symbol: str,
        data: pd.DataFrame,
        force_strategy: Optional[str] = None
    ) -> List[Signal]:
        """
        Generate signals for one symbol at the last bar of its history.

        The strategy is chosen from that history only. While a position opened by
        one strategy is held, that strategy keeps managing it.

        Args:
            symbol: Stock symbol
            data: Price history up to the decision bar
            force_strategy: Optional strategy name to force

        Returns:
            List of signals for the last bar
        """
        data = data.copy()
        data.attrs['symbol'] = symbol
        if data.empty:
            return []

        if force_strategy and force_strategy not in self.strategies:
            raise ValueError(f"Unknown strategy: {force_strategy}")
        name = force_strategy or self.position_owner.get(symbol)
        if name is None:
            selected = self.select_strategy(symbol, data)
            name = next(k for k, v in self.strategies.items() if v is selected)

        signals = [s for s in self.strategies[name].generate_signals(data)
                   if s.timestamp == data.index[-1]]
        for signal in signals:
            signal.metadata['strategy'] = name
            if signal.signal_type in (SignalType.LONG, SignalType.SHORT):
                self.position_owner[symbol] = name
        return signals

    def generate_signals_for_symbol(self, symbol: str, data: pd.DataFrame) -> List[Signal]:
        """Backtest engine entry point."""
        return self.generate_signals_per_symbol(symbol, data)

    def calculate_position_size(
        self, signal: Signal, account_value: float, current_position: float = 0.0
    ) -> float:
        """Size with the rule of the strategy that produced the signal."""
        strategy = self.strategies[signal.metadata['strategy']]
        return strategy.calculate_position_size(signal, account_value, current_position)

    def sync_position(
        self, symbol: str, quantity: int, average_price: Optional[float], entry_time: Any
    ) -> None:
        """Forward actual fills to the strategies and release ownership when flat."""
        for strategy in self.strategies.values():
            strategy.sync_position(symbol, quantity, average_price, entry_time)
        if quantity == 0:
            self.position_owner.pop(symbol, None)
