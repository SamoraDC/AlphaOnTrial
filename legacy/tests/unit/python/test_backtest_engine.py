"""
Unit tests for BacktestEngine wiring, accounting and failure modes.

Deeper timing and causality checks live in tests/unit/backtest_correctness.
"""

import pandas as pd
import pytest

from src.backtesting.data_handler import HistoricalDataHandler
from src.backtesting.engine import BacktestEngine, BacktestError, StrategyError
from src.backtesting.execution_handler import SimulatedExecutionHandler
from src.backtesting.portfolio_handler import PortfolioHandler
from src.strategies.base import Signal, SignalType

DATES = pd.date_range('2024-01-01', periods=6, freq='D', tz='UTC')
OPENS = [100.0, 102.0, 104.0, 106.0, 108.0, 110.0]
CLOSES = [101.0, 103.0, 105.0, 107.0, 109.0, 111.0]


def bars(opens=OPENS, closes=CLOSES):
    return pd.DataFrame({
        'open': opens,
        'high': [max(o, c) + 1 for o, c in zip(opens, closes)],
        'low': [min(o, c) - 1 for o, c in zip(opens, closes)],
        'close': closes,
        'volume': [10_000.0] * len(opens),
    }, index=DATES[:len(opens)])


class Script:
    """Emits one signal at chosen bar positions."""

    name = 'script'

    def __init__(self, actions=None, quantity=10):
        self.actions = actions or {}
        self.quantity = quantity

    def generate_signals_for_symbol(self, symbol, history):
        kind = self.actions.get(len(history) - 1)
        if kind is None:
            return []
        return [Signal(timestamp=history.index[-1], symbol=symbol, signal_type=kind,
                       price=float(history['close'].iloc[-1]),
                       metadata={'quantity': self.quantity})]


def engine(strategy, frames=None, capital=100_000.0, commission=0.0, slippage=0.0):
    return BacktestEngine(
        data_handler=HistoricalDataHandler.from_frames(frames or {'AAPL': bars()}),
        execution_handler=SimulatedExecutionHandler(
            commission_rate=commission, slippage_bps=slippage,
            market_impact_bps=0.0, half_spread_bps=0.0),
        portfolio_handler=PortfolioHandler(capital),
        strategy=strategy,
    )


class TestInitialization:
    def test_strategy_without_entry_point_is_rejected(self):
        with pytest.raises(TypeError, match='generate_signals_for_symbol'):
            engine(object())

    def test_initial_capital_reaches_the_portfolio(self):
        built = engine(Script(), capital=50_000.0)
        assert built.portfolio_handler.portfolio.cash == 50_000.0
        assert built.portfolio_handler.portfolio.equity == 50_000.0
        assert built.portfolio_handler.portfolio.positions == {}

    @pytest.mark.parametrize('capital', [0, -1.0])
    def test_non_positive_capital_is_rejected(self, capital):
        with pytest.raises(ValueError):
            PortfolioHandler(capital)


class TestRun:
    def test_no_signals_leaves_equity_flat(self):
        results = engine(Script()).run()
        curve = results['equity_curve']
        assert len(curve) == 6
        assert (curve['equity'] == 100_000.0).all()
        assert len(results['fills']) == 0

    def test_order_fills_at_next_open(self):
        results = engine(Script({1: SignalType.LONG})).run()
        fill = results['fills'].iloc[0]
        assert fill['timestamp'] == DATES[2]
        assert fill['price'] == OPENS[2]
        assert fill['quantity'] == 10

    def test_long_round_trip_profit(self):
        results = engine(Script({0: SignalType.LONG, 2: SignalType.EXIT})).run()
        assert list(results['fills']['price']) == [OPENS[1], OPENS[3]]
        assert results['trades']['pnl'].tolist() == [pytest.approx(10 * (106 - 102))]
        assert results['equity_curve']['equity'].iloc[-1] == pytest.approx(100_040.0)

    def test_long_round_trip_loss(self):
        frames = {'AAPL': bars(OPENS[::-1], CLOSES[::-1])}
        results = engine(Script({0: SignalType.LONG, 2: SignalType.EXIT}), frames).run()
        assert results['trades']['pnl'].tolist() == [pytest.approx(-40.0)]

    def test_short_position_profits_when_price_falls(self):
        frames = {'AAPL': bars(OPENS[::-1], CLOSES[::-1])}
        results = engine(Script({0: SignalType.SHORT, 2: SignalType.EXIT}), frames).run()
        assert results['fills']['quantity'].tolist() == [-10, 10]
        assert results['trades']['pnl'].iloc[0] > 0

    def test_open_position_is_marked_at_the_close(self):
        results = engine(Script({0: SignalType.LONG})).run()
        expected = 100_000.0 + 10 * (CLOSES[-1] - OPENS[1])
        assert results['equity_curve']['equity'].iloc[-1] == pytest.approx(expected)

    def test_commission_and_slippage_are_charged(self):
        results = engine(Script({0: SignalType.LONG, 2: SignalType.EXIT}),
                         commission=0.001, slippage=10.0).run()
        buy, sell = results['fills']['price'].tolist()
        assert buy == pytest.approx(OPENS[1] * 1.001)
        assert sell == pytest.approx(OPENS[3] * 0.999)
        assert results['costs']['commission'] == pytest.approx(0.001 * 10 * (buy + sell))

    def test_signal_on_last_bar_never_fills(self):
        results = engine(Script({5: SignalType.LONG})).run()
        assert len(results['fills']) == 0
        assert [o['reason'] for o in results['unfilled_orders']] == ['no next bar']

    def test_order_is_cut_to_available_cash(self):
        results = engine(Script({0: SignalType.LONG}, quantity=1_000), capital=1_000.0).run()
        bought = results['fills']['quantity'].sum()
        assert 0 < bought * OPENS[1] <= 1_000.0

    def test_multiple_symbols_share_the_cash(self):
        frames = {s: bars() for s in ('AAPL', 'MSFT', 'GOOG')}
        results = engine(Script({0: SignalType.LONG}, quantity=8), frames, capital=1_000.0).run()
        spent = (results['fills']['quantity'] * results['fills']['price']).sum()
        assert spent <= 1_000.0
        assert results['equity_curve']['cash'].min() >= 0


class TestFailureModes:
    def test_engine_runs_once(self):
        built = engine(Script())
        built.run()
        with pytest.raises(BacktestError):
            built.run()

    def test_strategy_exception_is_not_swallowed(self):
        class Broken:
            def generate_signals_for_symbol(self, symbol, history):
                raise KeyError('boom')

        with pytest.raises(StrategyError, match='boom'):
            engine(Broken()).run()

    def test_non_positive_price_is_rejected(self):
        with pytest.raises(ValueError, match='Non-positive price'):
            engine(Script(), {'AAPL': bars([-1.0] + OPENS[1:], CLOSES)})

    def test_empty_universe_is_rejected(self):
        with pytest.raises(ValueError):
            HistoricalDataHandler.from_frames({})

    def test_single_bar(self):
        results = engine(Script({0: SignalType.LONG}), {'AAPL': bars(OPENS[:1], CLOSES[:1])}).run()
        assert len(results['equity_curve']) == 1
        assert len(results['fills']) == 0
