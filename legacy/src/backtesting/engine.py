"""
Event-driven backtesting engine.

Timing: a decision taken at the close of bar t uses data up to t. Its order
fills at the open of that symbol's next bar. Orders with no next bar expire.
"""

from datetime import datetime
from math import isfinite
from typing import Dict, List, Optional

import pandas as pd
from loguru import logger

from src.models.events import OrderEvent, SignalEvent
from .data_handler import HistoricalDataHandler
from .execution_handler import SimulatedExecutionHandler
from .portfolio_handler import PortfolioHandler
from .performance import PerformanceAnalyzer


class BacktestError(RuntimeError):
    """The backtest cannot produce a valid result."""


class StrategyError(BacktestError):
    """A strategy raised or returned something invalid."""


def _utc(value) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    return stamp.tz_localize('UTC') if stamp.tzinfo is None else stamp.tz_convert('UTC')


class BacktestEngine:
    """
    Replays bars in timestamp order. For each timestamp:
    financing accrual, fill of pending orders at the open, mark to market at the
    close, then strategy decisions on the close.
    """

    def __init__(
        self,
        data_handler: HistoricalDataHandler,
        execution_handler: SimulatedExecutionHandler,
        portfolio_handler: PortfolioHandler,
        strategy,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        periods_per_year: Optional[float] = None,
        risk_free_rate: float = 0.02,
    ):
        """
        Args:
            data_handler: Historical data provider
            execution_handler: Order execution simulator
            portfolio_handler: Portfolio and position tracker
            strategy: Object with generate_signals_for_symbol(symbol, history)
            start_date: First bar traded; earlier bars are warm-up history only
            end_date: Last bar processed
            periods_per_year: Annualisation factor (inferred if None)
            risk_free_rate: Annual risk-free rate for the ratios

        Raises:
            TypeError: If the strategy lacks generate_signals_for_symbol
        """
        if not callable(getattr(strategy, 'generate_signals_for_symbol', None)):
            raise TypeError(
                f"Strategy {type(strategy).__name__} has no generate_signals_for_symbol method")
        self.data_handler = data_handler
        self.execution_handler = execution_handler
        self.portfolio_handler = portfolio_handler
        self.strategy = strategy
        self.strategy_name = getattr(strategy, 'name', type(strategy).__name__)
        self.start_date = _utc(start_date) if start_date is not None else None
        self.end_date = _utc(end_date) if end_date is not None else None
        self.performance_analyzer = PerformanceAnalyzer(risk_free_rate, periods_per_year)

        execution_handler.set_data_handler(data_handler)
        if portfolio_handler.data_handler is None:
            portfolio_handler.data_handler = data_handler
        portfolio_handler.cost_rate = execution_handler.cost_rate_estimate

        self.pending: Dict[str, List[OrderEvent]] = {}
        self.signal_log: List[Dict] = []
        self.order_log: List[Dict] = []
        self.unfilled_orders: List[Dict] = []
        self.reduced_orders: List[Dict] = []
        self.sizing_sources: Dict[str, int] = {}
        self.stale_signals_ignored = 0
        self.events_processed = 0
        self.signals_generated = 0
        self.orders_placed = 0
        self.fills_executed = 0
        self._has_run = False

    def run(self) -> Dict:
        """
        Execute the backtest.

        Returns:
            Metrics, equity curve, fills, signals, orders and unfilled orders
        """
        if self._has_run:
            raise BacktestError("An engine instance can only be run once")
        self._has_run = True
        loaded = getattr(self.data_handler, 'symbol_data', None)
        if loaded is not None:
            missing = [s for s in self.data_handler.symbols if s not in loaded]
            if missing:
                raise BacktestError(
                    f"No data for {missing}; refusing to backtest a silently reduced universe")
        started = datetime.now()
        seen: Dict[str, datetime] = {}
        previous = None

        while self.data_handler.continue_backtest:
            self.data_handler.update_bars()
            bars = {}
            for symbol in self.data_handler.symbols:
                latest = self.data_handler.get_latest_bars(symbol, n=1)
                if latest and latest[-1].timestamp != seen.get(symbol):
                    bars[symbol] = latest[-1]
                    seen[symbol] = latest[-1].timestamp
            if not bars:
                continue
            now = max(bar.timestamp for bar in bars.values())
            if previous is not None and now <= previous:
                raise BacktestError(f"Bars are not in time order at {now}")
            previous = now
            if self.end_date is not None and _utc(now) > self.end_date:
                break
            if self.start_date is not None and _utc(now) < self.start_date:
                continue
            self._process_bar(now, bars)

        for symbol, orders in self.pending.items():
            for order in orders:
                self._unfilled(order, 'no next bar')
        self.pending = {}
        self.portfolio_handler.clear_reserved_cash()
        return self._generate_results((datetime.now() - started).total_seconds())

    def _process_bar(self, now: datetime, bars: Dict):
        portfolio = self.portfolio_handler
        for symbol, fee in portfolio.accrue_financing(now).items():
            self.performance_analyzer.record_financing(symbol, fee)

        portfolio.mark_to_market({s: b.open for s, b in bars.items()})
        self._fill_pending(bars)
        portfolio.mark_to_market({s: b.close for s, b in bars.items()})
        portfolio.update_timeindex(now)
        self.events_processed += 1
        if portfolio.portfolio.equity <= 0:
            raise BacktestError(f"Equity is non-positive at {now}: the account is ruined")

        for symbol, bar in bars.items():
            for signal in self._signals_for(symbol, bar):
                self._submit(signal)

    def _fill_pending(self, bars: Dict):
        portfolio = self.portfolio_handler
        due = [o for s in bars for o in self.pending.pop(s, [])]
        # Orders that reduce positions go first so their cash can be reused
        due.sort(key=lambda o: portfolio.quantity(o.symbol) * (1 if o.direction == 'BUY' else -1) >= 0)
        for order in due:
            bar = bars[order.symbol]
            price = self.execution_handler.quote(order, bar)
            if price is None:
                self._unfilled(order, 'limit not reached')
                continue
            quantity = portfolio.fundable_quantity(
                order, price, self.execution_handler.commission_rate)
            if quantity < order.quantity:
                self.reduced_orders.append({
                    'timestamp': bar.timestamp, 'symbol': order.symbol,
                    'requested': order.quantity, 'allowed': quantity,
                })
            if quantity == 0:
                self._unfilled(order, 'cash or exposure limit at the open')
                continue
            fill = self.execution_handler.execute_order(
                order.model_copy(update={'quantity': quantity}), bar)
            if fill is None:
                self._unfilled(order, 'not filled')
                continue
            portfolio.update_fill(fill)
            self.performance_analyzer.record_fill(fill)
            self.fills_executed += 1

    def _unfilled(self, order: OrderEvent, reason: str):
        self.portfolio_handler.release(order.symbol, order.direction)
        self.unfilled_orders.append({
            'decision_time': order.timestamp, 'symbol': order.symbol,
            'direction': order.direction, 'quantity': order.quantity, 'reason': reason,
        })
        logger.warning(f"Order not filled ({reason}): {order.direction} {order.quantity} {order.symbol}")

    def _history(self, symbol: str) -> pd.DataFrame:
        if hasattr(self.data_handler, 'get_history'):
            return self.data_handler.get_history(symbol)
        bars = self.data_handler.get_latest_bars(symbol, n=10 ** 9)
        fields = ['open', 'high', 'low', 'close', 'volume']
        return pd.DataFrame(
            [[getattr(b, f) for f in fields] for b in bars], columns=fields,
            index=pd.Index([b.timestamp for b in bars], name='timestamp'))

    def _signals_for(self, symbol: str, bar) -> List[SignalEvent]:
        """Ask the strategy for decisions at this close and size them."""
        portfolio = self.portfolio_handler
        try:
            if hasattr(self.strategy, 'sync_position'):
                position = portfolio.portfolio.positions.get(symbol)
                self.strategy.sync_position(
                    symbol, position.quantity if position else 0,
                    position.average_price if position else None,
                    portfolio.entry_times.get(symbol))
            history = self._history(symbol)
            stamps = history.index
            signals = self.strategy.generate_signals_for_symbol(symbol, history) or []
            events = []
            for signal in signals:
                kind = signal.signal_type.value
                if kind == 'HOLD':
                    continue
                if signal.symbol != symbol:
                    raise ValueError(f"signal for {signal.symbol!r} while processing {symbol!r}")
                stamp = _utc(signal.timestamp)
                if stamp != _utc(bar.timestamp):
                    if stamp < _utc(bar.timestamp) and signal.timestamp in stamps:
                        self.stale_signals_ignored += 1
                        continue
                    raise ValueError(f"signal stamped {signal.timestamp}, current bar is {bar.timestamp}")
                events.append(SignalEvent(
                    timestamp=bar.timestamp, symbol=symbol, signal_type=kind,
                    strength=float(getattr(signal, 'confidence', 1.0)),
                    strategy_id=self.strategy_name,
                    metadata=self._sized_metadata(signal, kind),
                ))
            return events
        except Exception as e:
            raise StrategyError(
                f"Strategy {self.strategy_name} failed for {symbol} at {bar.timestamp}: "
                f"{type(e).__name__}: {e}") from e

    def _sized_metadata(self, signal, kind: str) -> Dict:
        """
        Attach the requested size. Precedence: the signal's own request, then an
        explicitly configured sizer, then the strategy's calculate_position_size,
        then the default sizer.
        """
        metadata = dict(signal.metadata or {})
        if kind == 'EXIT':
            return metadata
        portfolio = self.portfolio_handler
        method = getattr(self.strategy, 'calculate_position_size', None)
        if metadata.get('quantity') is not None or metadata.get('target_weight') is not None:
            source, requested = 'signal', metadata.get('quantity', metadata.get('target_weight'))
        elif getattr(signal, 'quantity', 0):
            source, requested = 'signal', signal.quantity
            metadata['quantity'] = requested
        elif method is not None and not portfolio.sizer_is_explicit:
            source = 'strategy'
            requested = method(signal, portfolio.portfolio.equity, portfolio.quantity(signal.symbol))
            metadata['quantity'] = requested
        else:
            source, requested = type(portfolio.position_sizer).__name__, 0
        if not isfinite(requested):
            raise ValueError(f"non-finite position size {requested}")
        self.sizing_sources[source] = self.sizing_sources.get(source, 0) + 1
        return metadata

    def _submit(self, signal: SignalEvent):
        self.signals_generated += 1
        self.signal_log.append({
            'timestamp': signal.timestamp, 'symbol': signal.symbol,
            'signal_type': signal.signal_type, 'strength': signal.strength,
        })
        for order in self.portfolio_handler.generate_orders(signal):
            self.pending.setdefault(order.symbol, []).append(order)
            self.orders_placed += 1
            self.order_log.append({
                'timestamp': order.timestamp, 'symbol': order.symbol,
                'direction': order.direction, 'quantity': order.quantity,
            })

    def _generate_results(self, duration: float) -> Dict:
        portfolio = self.portfolio_handler
        equity_curve = portfolio.get_equity_curve()
        metrics = self.performance_analyzer.calculate_performance_metrics(
            equity_curve=equity_curve, initial_capital=portfolio.initial_capital)
        fills = portfolio.get_holdings()
        return {
            'metrics': metrics.to_dict() | {
                k: v for k, v in metrics.model_dump().items() if isinstance(v, float)},
            'equity_curve': equity_curve,
            'holdings': fills,
            'fills': fills,
            'signals': pd.DataFrame(self.signal_log),
            'orders': pd.DataFrame(self.order_log),
            'trades': pd.DataFrame(self.performance_analyzer.trades),
            'unfilled_orders': self.unfilled_orders,
            'reduced_orders': self.reduced_orders,
            'sizing_sources': self.sizing_sources,
            'costs': {
                'commission': float(fills['commission'].sum()) if len(fills) else 0.0,
                'borrow_fees': portfolio.borrow_fees_paid,
                'margin_interest': portfolio.margin_interest_paid,
            },
            'execution_stats': {
                'duration_seconds': duration,
                'events_processed': self.events_processed,
                'signals_generated': self.signals_generated,
                'orders_placed': self.orders_placed,
                'fills_executed': self.fills_executed,
                'stale_signals_ignored': self.stale_signals_ignored,
                'events_per_second': self.events_processed / duration if duration > 0 else 0,
            },
        }
