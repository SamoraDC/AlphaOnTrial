"""
Position sizing rules.

A sizer only converts a rule into a share count at the price known at the close
of the decision bar. Cash, leverage and cost limits are applied in one place,
PortfolioHandler.
"""

import math
from typing import Optional

from loguru import logger

from src.models.portfolio import Portfolio
from src.models.events import SignalEvent


class PositionSizer:
    """Base class for position sizing strategies."""

    def calculate_position_size(
        self, signal: SignalEvent, portfolio: Portfolio, current_price: Optional[float] = None
    ) -> int:
        """Target position: positive long, negative short, 0 to exit."""
        raise NotImplementedError

    def _to_target(
        self, signal: SignalEvent, portfolio: Portfolio,
        current_price: Optional[float], notional: float,
    ) -> int:
        if signal.signal_type == 'EXIT':
            return 0
        price = current_price
        if price is None and signal.symbol in portfolio.positions:
            price = portfolio.positions[signal.symbol].current_price
        if price is None or price <= 0:
            logger.warning(f"No valid price for {signal.symbol}, cannot size position")
            return 0
        shares = int(math.floor(max(notional, 0.0) / price + 1e-9))
        return shares if signal.signal_type == 'LONG' else -shares


class FixedAmountSizer(PositionSizer):
    """Fixed notional amount per position."""

    def __init__(self, amount: float):
        if not isinstance(amount, (int, float)):
            raise TypeError(f"amount must be a number, got {type(amount).__name__}")
        if amount <= 0:
            raise ValueError(f"amount must be positive, got {amount}")
        self.amount = amount

    def calculate_position_size(self, signal, portfolio, current_price=None) -> int:
        return self._to_target(signal, portfolio, current_price, self.amount)


class PercentageOfEquitySizer(PositionSizer):
    """Fraction of current equity per position."""

    def __init__(self, percentage: float):
        if not isinstance(percentage, (int, float)):
            raise TypeError(f"percentage must be a number, got {type(percentage).__name__}")
        if not 0 < percentage <= 1:
            raise ValueError(f"percentage must be in range (0, 1], got {percentage}")
        self.percentage = percentage

    def calculate_position_size(self, signal, portfolio, current_price=None) -> int:
        return self._to_target(
            signal, portfolio, current_price, portfolio.equity * self.percentage)


class KellyPositionSizer(PositionSizer):
    """
    Fractional Kelly using signal strength as the win probability and an assumed
    2:1 payoff. Both are assumptions, not estimates: do not treat the result as
    optimal sizing.
    """

    def __init__(self, fraction: float = 0.25):
        if not isinstance(fraction, (int, float)):
            raise TypeError(f"fraction must be a number, got {type(fraction).__name__}")
        if not 0 < fraction <= 1:
            raise ValueError(f"fraction must be in range (0, 1], got {fraction}")
        self.fraction = fraction

    def calculate_position_size(self, signal, portfolio, current_price=None) -> int:
        payoff = 2.0
        kelly = (signal.strength * payoff - (1 - signal.strength)) / payoff
        kelly = min(max(kelly, 0.0), 1.0) * self.fraction
        return self._to_target(signal, portfolio, current_price, portfolio.equity * kelly)
