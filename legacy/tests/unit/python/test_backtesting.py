"""
Unit tests for backtest components: portfolio accounting, position sizing,
execution costs and performance formulas.
"""

from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from src.backtesting import metrics
from src.backtesting.execution_handler import SimulatedExecutionHandler
from src.backtesting.portfolio_handler import PortfolioHandler
from src.backtesting.position_sizers import PercentageOfEquitySizer
from src.models.events import FillEvent, OrderEvent, SignalEvent
from src.models.market import Bar

WHEN = datetime(2024, 1, 2)


def fill(quantity, price, commission=0.0):
    return FillEvent(timestamp=WHEN, symbol='BTC', exchange='SIM', quantity=quantity,
                     direction='BUY' if quantity > 0 else 'SELL',
                     fill_price=price, commission=commission)


class TestPortfolio:
    def test_initialization(self):
        portfolio = PortfolioHandler(100_000.0).portfolio
        assert portfolio.cash == portfolio.equity == 100_000.0
        assert portfolio.positions == {}

    def test_buy_reduces_cash_and_creates_position(self):
        handler = PortfolioHandler(100_000.0)
        handler.update_fill(fill(2, 10_000.0))
        assert handler.portfolio.cash == pytest.approx(80_000.0)
        assert handler.quantity('BTC') == 2
        assert handler.portfolio.positions['BTC'].average_price == 10_000.0

    def test_sell_increases_cash_and_reduces_position(self):
        handler = PortfolioHandler(100_000.0)
        handler.update_fill(fill(2, 10_000.0))
        handler.update_fill(fill(-1, 11_000.0))
        assert handler.quantity('BTC') == 1
        assert handler.portfolio.cash == pytest.approx(91_000.0)

    def test_commission_is_deducted_from_cash(self):
        handler = PortfolioHandler(100_000.0)
        handler.update_fill(fill(1, 10_000.0, commission=10.0))
        assert handler.portfolio.cash == pytest.approx(89_990.0)

    def test_equity_includes_marked_positions(self):
        handler = PortfolioHandler(100_000.0)
        handler.update_fill(fill(1, 50_000.0))
        handler.mark_to_market({'BTC': 55_000.0})
        assert handler.portfolio.equity == pytest.approx(105_000.0)

    def test_fill_beyond_cash_is_refused(self):
        handler = PortfolioHandler(10_000.0)
        with pytest.raises(ValueError, match='Insufficient cash'):
            handler.update_fill(fill(1, 50_000.0))

    def test_sizer_uses_equity_and_close(self):
        handler = PortfolioHandler(10_000.0, position_sizer=PercentageOfEquitySizer(0.5))
        signal = SignalEvent(timestamp=WHEN, symbol='BTC', signal_type='LONG',
                             strength=1.0, strategy_id='t')
        size = handler.position_sizer.calculate_position_size(signal, handler.portfolio, 300.0)
        assert size == 16

    def test_exit_without_position_creates_no_order(self):
        handler = PortfolioHandler(10_000.0)
        signal = SignalEvent(timestamp=WHEN, symbol='BTC', signal_type='EXIT',
                             strength=1.0, strategy_id='t')
        assert handler.generate_orders(signal) == []


class TestExecutionCosts:
    @pytest.mark.parametrize('direction,expected', [('BUY', 50_050.0), ('SELL', 49_950.0)])
    def test_slippage_moves_price_against_the_trader(self, direction, expected):
        handler = SimulatedExecutionHandler(
            commission_rate=0.001, slippage_bps=10.0, market_impact_bps=0.0, half_spread_bps=0.0)
        order = OrderEvent(timestamp=WHEN, symbol='BTC', order_type='MKT',
                           quantity=1, direction=direction)
        bar = Bar(symbol='BTC', timestamp=WHEN, open=50_000.0, high=51_000.0,
                  low=49_000.0, close=50_500.0, volume=10.0)
        executed = handler.execute_order(order, bar)
        assert executed.fill_price == pytest.approx(expected)
        assert executed.commission == pytest.approx(expected * 0.001)


class TestPerformanceMetrics:
    RETURNS = np.array([0.01, -0.02, 0.015, 0.005, -0.01, 0.02])

    def test_sharpe_ratio_matches_definition(self):
        excess = self.RETURNS - 0.02 / 252
        expected = excess.mean() / excess.std(ddof=1) * np.sqrt(252)
        value = metrics.sharpe_ratio(self.RETURNS, risk_free_rate=0.02, periods_per_year=252)
        assert value == pytest.approx(expected)

    def test_sharpe_of_constant_returns_is_undefined(self):
        assert np.isnan(metrics.sharpe_ratio(np.full(10, 0.01)))

    def test_max_drawdown_is_peak_to_trough(self):
        assert metrics.max_drawdown([110.0, 88.0, 99.0, 120.0], 100.0)[0] == pytest.approx(-0.2)

    def test_drawdown_counts_the_initial_capital_as_a_peak(self):
        assert metrics.max_drawdown([90.0, 95.0], 100.0)[0] == pytest.approx(-0.1)

    def test_win_rate_and_profit_factor(self):
        stats = metrics.trade_statistics([100, -50, 200, -30, 150, -20])
        assert stats['win_rate'] == pytest.approx(50.0)
        assert stats['profit_factor'] == pytest.approx(450 / 100)


class TestDataValidation:
    def frame(self):
        return pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01', periods=5),
            'open': 10.0, 'high': 11.0, 'low': 9.0, 'close': 10.0, 'volume': 100.0,
        })

    def test_bars_are_replayed_in_time_order(self):
        from src.backtesting.data_handler import HistoricalDataHandler

        handler = HistoricalDataHandler.from_frames({'X': self.frame().iloc[::-1]})
        seen = []
        while True:
            handler.update_bars()
            if not handler.continue_backtest:
                break
            seen.append(handler.get_latest_bar('X').timestamp)
        assert len(seen) == 5 and seen == sorted(seen)

    def test_rows_with_missing_values_are_dropped(self):
        from src.backtesting.data_handler import HistoricalDataHandler

        data = self.frame()
        data.loc[2, 'close'] = np.nan
        handler = HistoricalDataHandler.from_frames({'X': data})
        assert len(handler.symbol_data['X']) == 4
        assert not handler.symbol_data['X']['close'].isna().any()
