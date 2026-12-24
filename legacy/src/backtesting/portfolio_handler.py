"""
Portfolio handler: cash, positions, order sizing limits and financing costs.
"""

import math
from datetime import datetime
from typing import Dict, List, Optional

import pandas as pd
from loguru import logger

from src.models.portfolio import Portfolio
from src.models.events import SignalEvent, OrderEvent, FillEvent
from .position_sizers import (
    PositionSizer, FixedAmountSizer, PercentageOfEquitySizer, KellyPositionSizer,
)

__all__ = [
    'PortfolioHandler', 'PositionSizer', 'FixedAmountSizer',
    'PercentageOfEquitySizer', 'KellyPositionSizer',
]


def _whole(value: float) -> int:
    """Floor to a non-negative whole number of shares."""
    return max(int(math.floor(value + 1e-9)), 0)


class PortfolioHandler:
    """
    Tracks positions, cash and equity and turns signals into orders.

    Rules:
    - Order quantity uses equity and the close known when the signal is made.
    - A signal's metadata 'quantity' (shares) or 'target_weight' (fraction of
      equity) takes precedence over the sizer.
    - Long purchases are funded by free cash. Short sale proceeds are held as
      collateral. Borrowing beyond equity needs max_gross_exposure above 1.
    - Gross exposure (|long| + |short|) may not be increased past the limit.
      Price moves can still push it above; positions are not force-liquidated.
    """

    def __init__(
        self,
        initial_capital: float,
        position_sizer: Optional[PositionSizer] = None,
        data_handler=None,
        max_gross_exposure: float = 1.0,
        borrow_fee_annual: float = 0.005,
        margin_rate_annual: float = 0.05,
    ):
        """
        Args:
            initial_capital: Starting capital
            position_sizer: Sizing rule; FixedAmountSizer(10000) if None
            data_handler: Source of latest prices
            max_gross_exposure: Limit on gross exposure as a multiple of equity
            borrow_fee_annual: Fee on short market value, accrued on calendar days
            margin_rate_annual: Interest on negative cash, accrued on calendar days
        """
        if not isinstance(initial_capital, (int, float)):
            raise TypeError(f"initial_capital must be a number, got {type(initial_capital).__name__}")
        if initial_capital <= 0:
            raise ValueError(f"initial_capital must be positive, got {initial_capital}")
        if position_sizer is not None and not isinstance(position_sizer, PositionSizer):
            raise TypeError(
                f"position_sizer must be a PositionSizer instance or None, "
                f"got {type(position_sizer).__name__}")
        if max_gross_exposure <= 0 or borrow_fee_annual < 0 or margin_rate_annual < 0:
            raise ValueError("max_gross_exposure must be positive and rates non-negative")

        self.initial_capital = initial_capital
        self.data_handler = data_handler
        self.sizer_is_explicit = position_sizer is not None
        self.position_sizer = position_sizer or FixedAmountSizer(10000.0)
        self.max_gross_exposure = max_gross_exposure
        self.borrow_fee_annual = borrow_fee_annual
        self.margin_rate_annual = margin_rate_annual
        # Proportional cost allowance per side used when sizing; the engine sets
        # it from the execution handler.
        self.cost_rate = 0.0015

        self.portfolio = Portfolio(initial_capital=initial_capital, cash=initial_capital)
        self.equity_curve: List[Dict] = []
        self.holdings_history: List[Dict] = []
        self.entry_times: Dict[str, datetime] = {}
        self.borrow_fees_paid = 0.0
        self.margin_interest_paid = 0.0
        self._last_accrual = None

        # Cash and exposure committed to orders that have not filled yet
        self.reserved_cash: float = 0.0
        self._pending: List[Dict] = []

    # ------------------------------------------------------------------ marks
    def quantity(self, symbol: str) -> int:
        position = self.portfolio.positions.get(symbol)
        return position.quantity if position else 0

    def mark_to_market(self, prices: Dict[str, float]):
        """Revalue open positions; symbols without a price keep their last mark."""
        for symbol, price in prices.items():
            if symbol in self.portfolio.positions:
                self.portfolio.positions[symbol].current_price = price

    def gross_exposure(self) -> float:
        return sum(abs(p.market_value) for p in self.portfolio.positions.values())

    def _short_value(self) -> float:
        return sum(-p.market_value for p in self.portfolio.positions.values() if p.quantity < 0)

    def _leverage_allowance(self) -> float:
        return max(self.max_gross_exposure - 1.0, 0.0) * max(self.portfolio.equity, 0.0)

    def accrue_financing(self, timestamp: datetime) -> Dict[str, float]:
        """
        Charge borrow fees and margin interest for the calendar days elapsed
        since the previous call, on the positions and marks held overnight.

        Returns:
            Borrow fee per symbol
        """
        today = timestamp.date()
        fees: Dict[str, float] = {}
        if self._last_accrual is not None:
            years = (today - self._last_accrual).days / 365.0
            if years > 0:
                interest = max(-self.portfolio.cash, 0.0) * self.margin_rate_annual * years
                for symbol, position in self.portfolio.positions.items():
                    if position.quantity < 0:
                        fees[symbol] = -position.market_value * self.borrow_fee_annual * years
                self.portfolio.cash -= sum(fees.values()) + interest
                self.borrow_fees_paid += sum(fees.values())
                self.margin_interest_paid += interest
        self._last_accrual = today
        return fees

    def update_timeindex(self, timestamp: datetime):
        """Record the equity snapshot for a bar."""
        if not isinstance(timestamp, datetime):
            raise TypeError(f"timestamp must be a datetime, got {type(timestamp).__name__}")
        self.portfolio.timestamp = timestamp
        self.equity_curve.append({
            'timestamp': timestamp,
            'equity': self.portfolio.equity,
            'cash': self.portfolio.cash,
            'total_pnl': self.portfolio.total_pnl,
            'return_pct': self.portfolio.return_percentage,
            'gross_exposure': self.gross_exposure(),
            'borrow_fees': self.borrow_fees_paid,
        })

    # ----------------------------------------------------------------- orders
    def pending_quantity(self, symbol: str) -> int:
        return sum(p['quantity'] for p in self._pending if p['symbol'] == symbol)

    def _latest_price(self, symbol: str) -> Optional[float]:
        if self.data_handler:
            if hasattr(self.data_handler, 'get_latest_bar'):
                bar = self.data_handler.get_latest_bar(symbol)
            else:
                bar = next(iter(self.data_handler.get_latest_bars(symbol, n=1)), None)
            if bar:
                return bar.close
        position = self.portfolio.positions.get(symbol)
        return position.current_price if position else None

    def _target(self, signal: SignalEvent, price: Optional[float]) -> int:
        sign = 1 if signal.signal_type == 'LONG' else -1
        meta = signal.metadata
        if meta.get('quantity') is not None:
            return sign * _whole(abs(meta['quantity']))
        if meta.get('target_weight') is not None:
            if not price:
                return 0
            return sign * _whole(abs(meta['target_weight']) * self.portfolio.equity / price)
        return self.position_sizer.calculate_position_size(
            signal=signal, portfolio=self.portfolio, current_price=price)

    def generate_orders(self, signal: SignalEvent) -> List[OrderEvent]:
        """
        Turn a signal into at most one market order.

        EXIT closes the whole position (plus pending orders). LONG and SHORT set a
        target position; the increase in exposure is limited by free cash and by
        the gross exposure limit.
        """
        symbol = signal.symbol
        price = self._latest_price(symbol)
        current = self.quantity(symbol) + self.pending_quantity(symbol)

        if signal.signal_type == 'EXIT':
            delta = -current
        else:
            delta = self._target(signal, price) - current
        if delta == 0:
            return []

        reducing = min(abs(delta), abs(current)) if delta * current < 0 else 0
        increasing = abs(delta) - reducing
        cash_need = exposure = 0.0

        if increasing:
            if price is None or price <= 0:
                logger.warning(f"No price for {symbol}; cannot size the order")
                return []
            unit = price * (1 + self.cost_rate)
            equity = self.portfolio.equity
            pending_exposure = sum(p['exposure'] for p in self._pending)
            headroom = (self.max_gross_exposure * equity - self.gross_exposure()
                        - pending_exposure + reducing * price)
            increasing = min(increasing, _whole(headroom / unit))
            if delta > 0:
                short_left = self._short_value() - reducing * price
                power = (self.portfolio.cash - self.reserved_cash - short_left
                         - reducing * unit + self._leverage_allowance())
                increasing = min(increasing, _whole(power / unit))
                cash_need = (reducing + increasing) * unit
            exposure = increasing * price
        elif delta > 0 and price:
            cash_need = reducing * price * (1 + self.cost_rate)

        quantity = reducing + increasing
        if quantity == 0:
            return []

        signed = quantity if delta > 0 else -quantity
        order = OrderEvent(
            timestamp=signal.timestamp, symbol=symbol, order_type='MKT',
            quantity=quantity, direction='BUY' if signed > 0 else 'SELL',
            metadata={'signal_type': signal.signal_type},
        )
        self.reserved_cash += cash_need
        self._pending.append(
            {'symbol': symbol, 'quantity': signed, 'cash': cash_need, 'exposure': exposure})
        return [order]

    def release(self, symbol: str, direction: str):
        """Release the reservation of the oldest pending order that matches."""
        sign = 1 if direction == 'BUY' else -1
        for index, pending in enumerate(self._pending):
            if pending['symbol'] == symbol and pending['quantity'] * sign > 0:
                self.reserved_cash = max(self.reserved_cash - pending['cash'], 0.0)
                del self._pending[index]
                return

    def clear_reserved_cash(self):
        """Drop every pending reservation."""
        self.reserved_cash = 0.0
        self._pending = []

    def fundable_quantity(
        self, order: OrderEvent, fill_price: float, commission_rate: float
    ) -> int:
        """
        Shares of an order that can be filled at the actual price.

        Gap policy: the part that reduces a position always fills; the part that
        increases exposure is cut to what free cash and the gross limit allow at
        the fill price. Open positions must be marked at the fill bar's open.
        """
        current = self.quantity(order.symbol)
        sign = 1 if order.direction == 'BUY' else -1
        reducing = min(order.quantity, abs(current)) if sign * current < 0 else 0
        increasing = order.quantity - reducing
        if not increasing:
            return order.quantity

        unit = fill_price * (1 + commission_rate)
        mark = (self.portfolio.positions[order.symbol].current_price
                if reducing else fill_price)
        headroom = (self.max_gross_exposure * self.portfolio.equity
                    - self.gross_exposure() + reducing * mark)
        increasing = min(increasing, _whole(headroom / unit))
        if sign > 0:
            short_left = self._short_value() - reducing * mark
            power = (self.portfolio.cash - reducing * unit - short_left
                     + self._leverage_allowance())
            increasing = min(increasing, _whole(power / unit))
        return reducing + increasing

    def update_fill(self, fill: FillEvent):
        """
        Apply a fill.

        Raises:
            ValueError: If opening long shares costs more than the funds available
        """
        old_quantity = self.quantity(fill.symbol)
        if fill.quantity > 0:
            cover = min(fill.quantity, max(-old_quantity, 0))
            opening = fill.quantity - cover
            cost = opening * fill.fill_price + fill.commission * opening / fill.quantity
            available = (self.portfolio.cash - cover * fill.fill_price
                         + self._leverage_allowance())
            if opening and cost > available + 1e-6:
                raise ValueError(
                    f"Insufficient cash for fill: need ${cost:,.2f}, have ${available:,.2f}")

        self.portfolio.update_position(fill.symbol, fill.quantity, fill.fill_price)
        self.portfolio.cash -= fill.commission
        self.release(fill.symbol, fill.direction)

        new_quantity = self.quantity(fill.symbol)
        if new_quantity == 0:
            self.entry_times.pop(fill.symbol, None)
        elif old_quantity * new_quantity <= 0:
            self.entry_times[fill.symbol] = fill.timestamp

        self.holdings_history.append({
            'timestamp': fill.timestamp,
            'symbol': fill.symbol,
            'quantity': fill.quantity,
            'price': fill.fill_price,
            'commission': fill.commission,
            'cash': self.portfolio.cash,
            'equity': self.portfolio.equity,
        })

    def get_equity_curve(self) -> pd.DataFrame:
        """Get equity curve as DataFrame."""
        return pd.DataFrame(self.equity_curve)

    def get_holdings(self) -> pd.DataFrame:
        """Get fill history as DataFrame."""
        return pd.DataFrame(self.holdings_history)
