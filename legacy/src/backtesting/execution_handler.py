"""
Simulated execution: orders fill at the open of the bar they are executed on.
"""

from typing import Optional

import numpy as np
from loguru import logger

from src.models.events import OrderEvent, FillEvent
from src.models.market import Bar


class SimulatedExecutionHandler:
    """
    Deterministic cost model, all per side.

    fill price = reference price moved against the trader by
    half spread + slippage + impact; commission is charged on the notional.
    Randomness (slippage noise or partial fills) requires an explicit seed.
    """

    def __init__(
        self,
        commission_rate: float = 0.001,
        slippage_bps: float = 5.0,
        market_impact_bps: float = 2.0,
        partial_fill_probability: float = 0.0,
        half_spread_bps: float = 2.0,
        slippage_std_bps: float = 0.0,
        seed: Optional[int] = None,
    ):
        """
        Args:
            commission_rate: Commission as a fraction of notional (0.001 = 10 bps)
            slippage_bps: Slippage in basis points
            market_impact_bps: Extra basis points per $1M of notional
            partial_fill_probability: Probability of a partial fill (needs seed)
            half_spread_bps: Half bid-ask spread in basis points
            slippage_std_bps: Standard deviation of slippage noise (needs seed)
            seed: Seed of the random generator
        """
        values = (commission_rate, slippage_bps, market_impact_bps,
                  half_spread_bps, slippage_std_bps)
        if min(values) < 0 or not 0 <= partial_fill_probability <= 1:
            raise ValueError("Cost parameters must be non-negative, probability in [0, 1]")
        if (partial_fill_probability > 0 or slippage_std_bps > 0) and seed is None:
            raise ValueError("Random execution needs an explicit seed")
        self.commission_rate = commission_rate
        self.slippage_bps = slippage_bps
        self.market_impact_bps = market_impact_bps
        self.partial_fill_probability = partial_fill_probability
        self.half_spread_bps = half_spread_bps
        self.slippage_std_bps = slippage_std_bps
        self.data_handler = None
        self._rng = np.random.default_rng(seed)

    @property
    def cost_rate_estimate(self) -> float:
        """Proportional cost per side, excluding size-dependent impact."""
        return self.commission_rate + (self.half_spread_bps + self.slippage_bps) / 1e4

    def set_data_handler(self, data_handler):
        """Set data handler used when no bar is passed to execute_order."""
        self.data_handler = data_handler

    def quote(self, order: OrderEvent, bar: Bar, slippage_bps: Optional[float] = None) -> Optional[float]:
        """
        Price at which the order would fill on this bar, or None.

        Limit orders fill only if the bar reaches the limit, never at a price
        worse than the limit.
        """
        sign = 1 if order.direction == 'BUY' else -1
        slip = self.slippage_bps if slippage_bps is None else slippage_bps
        impact = self.market_impact_bps * order.quantity * bar.open / 1_000_000
        cost = (self.half_spread_bps + slip + impact) / 1e4
        price = bar.open * (1 + sign * cost)
        if order.order_type == 'LMT':
            if order.price is None:
                raise ValueError("Limit order without a limit price")
            touched = bar.low <= order.price if sign > 0 else bar.high >= order.price
            if not touched:
                return None
            marketable = (order.price - bar.open) * sign >= 0
            price = sign * min(sign * price, sign * order.price) if marketable else order.price
        return price

    def execute_order(self, order: OrderEvent, bar: Optional[Bar] = None) -> Optional[FillEvent]:
        """
        Fill an order at the open of a bar.

        The caller must pass the bar following the decision. Without a bar, the
        data handler's latest bar is used.

        Raises:
            ValueError: If no bar is available
        """
        if bar is None and self.data_handler is not None:
            bar = self.data_handler.get_latest_bar(order.symbol)
        if bar is None:
            raise ValueError(f"No bar available to execute order for {order.symbol}")

        quantity = order.quantity
        if self.partial_fill_probability and self._rng.random() < self.partial_fill_probability:
            quantity = max(int(order.quantity * self._rng.uniform(0.5, 1.0)), 1)
        slippage = self.slippage_bps
        if self.slippage_std_bps:
            slippage = max(self._rng.normal(self.slippage_bps, self.slippage_std_bps), 0.0)

        price = self.quote(order.model_copy(update={'quantity': quantity}), bar, slippage)
        if price is None:
            return None
        fill = FillEvent(
            timestamp=bar.timestamp,
            symbol=order.symbol,
            exchange='SIMULATED',
            quantity=quantity if order.direction == 'BUY' else -quantity,
            direction=order.direction,
            fill_price=price,
            commission=price * quantity * self.commission_rate,
        )
        logger.debug(f"Filled {order.direction} {quantity} {order.symbol} @ {price:.4f}")
        return fill
