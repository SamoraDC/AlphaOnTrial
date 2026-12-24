"""
Cash reservation in PortfolioHandler: several signals on the same bar must not
spend the same cash twice.
"""

from datetime import datetime

import pytest

from src.backtesting.portfolio_handler import PortfolioHandler
from src.backtesting.position_sizers import PercentageOfEquitySizer
from src.models.events import FillEvent, SignalEvent

PRICE = 150.0
WHEN = datetime(2024, 1, 2)
SYMBOLS = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'META']


class Prices:
    def get_latest_bar(self, symbol):
        return type('Bar', (), {'close': PRICE})()


def portfolio(fraction=0.4, capital=100_000.0):
    return PortfolioHandler(
        capital, position_sizer=PercentageOfEquitySizer(fraction), data_handler=Prices())


def signal(symbol, kind='LONG'):
    return SignalEvent(timestamp=WHEN, symbol=symbol, signal_type=kind,
                       strength=1.0, strategy_id='test')


def fill(order, price=PRICE):
    quantity = order.quantity if order.direction == 'BUY' else -order.quantity
    return FillEvent(timestamp=WHEN, symbol=order.symbol, exchange='SIM', quantity=quantity,
                     direction=order.direction, fill_price=price, commission=0.0)


def test_nothing_is_reserved_initially():
    handler = portfolio()
    assert handler.reserved_cash == 0.0
    assert handler.portfolio.cash == 100_000.0


def test_order_reserves_its_estimated_cost():
    handler = portfolio()
    [order] = handler.generate_orders(signal('AAPL'))
    assert handler.reserved_cash == pytest.approx(order.quantity * PRICE * (1 + handler.cost_rate))


def test_same_bar_signals_cannot_overdraw():
    handler = portfolio()
    orders = [o for s in SYMBOLS for o in handler.generate_orders(signal(s))]
    committed = sum(o.quantity * PRICE for o in orders)
    assert 0 < committed <= 100_000.0
    assert handler.reserved_cash <= handler.portfolio.cash
    # The third signal only gets what the first two left, the rest get nothing
    assert len(orders) == 3
    assert orders[2].quantity < orders[0].quantity

    for order in orders:
        handler.update_fill(fill(order))
    assert handler.portfolio.cash >= 0
    assert handler.reserved_cash == pytest.approx(0.0)


def test_repeating_a_pending_signal_does_not_order_twice():
    handler = portfolio()
    assert handler.generate_orders(signal('AAPL'))
    assert handler.generate_orders(signal('AAPL')) == []


def test_released_order_frees_the_cash():
    handler = portfolio()
    [order] = handler.generate_orders(signal('AAPL'))
    handler.release(order.symbol, order.direction)
    assert handler.reserved_cash == 0.0
    assert handler.pending_quantity('AAPL') == 0


def test_clear_drops_every_reservation():
    handler = portfolio()
    for symbol in SYMBOLS[:2]:
        handler.generate_orders(signal(symbol))
    handler.clear_reserved_cash()
    assert handler.reserved_cash == 0.0
    assert all(handler.pending_quantity(s) == 0 for s in SYMBOLS)
