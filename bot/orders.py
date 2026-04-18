"""Order placement business logic."""

from __future__ import annotations

import logging
from decimal import Decimal

from .client import BinanceFuturesClient
from .models import BinanceOrderType, OrderResponse, OrderSide, OrderSummary, OrderType


class OrderService:
    """Service layer responsible for orchestrating order placement."""

    def __init__(self, client: BinanceFuturesClient, logger: logging.Logger) -> None:
        self._client = client
        self._logger = logger

    async def place_market_order(
        self,
        *,
        symbol: str,
        side: OrderSide,
        quantity: Decimal,
    ) -> OrderSummary:
        """Place a MARKET order."""
        payload = {
            "symbol": symbol,
            "side": side.value,
            "type": BinanceOrderType.MARKET.value,
            "quantity": quantity,
            "newOrderRespType": "RESULT",
        }
        return await self._submit_order(
            payload=payload,
            symbol=symbol,
            side=side,
            order_type=OrderType.MARKET,
            quantity=quantity,
        )

    async def place_limit_order(
        self,
        *,
        symbol: str,
        side: OrderSide,
        quantity: Decimal,
        price: Decimal,
    ) -> OrderSummary:
        """Place a LIMIT order."""
        payload = {
            "symbol": symbol,
            "side": side.value,
            "type": BinanceOrderType.LIMIT.value,
            "quantity": quantity,
            "price": price,
            "timeInForce": "GTC",
            "newOrderRespType": "RESULT",
        }
        return await self._submit_order(
            payload=payload,
            symbol=symbol,
            side=side,
            order_type=OrderType.LIMIT,
            quantity=quantity,
            price=price,
        )

    async def place_stop_limit_order(
        self,
        *,
        symbol: str,
        side: OrderSide,
        quantity: Decimal,
        price: Decimal,
        stop_price: Decimal,
    ) -> OrderSummary:
        """Place a STOP_LIMIT order using Binance's STOP order type."""
        payload = {
            "symbol": symbol,
            "side": side.value,
            "type": BinanceOrderType.STOP.value,
            "quantity": quantity,
            "price": price,
            "stopPrice": stop_price,
            "timeInForce": "GTC",
            "workingType": "MARK_PRICE",
            "priceProtect": "TRUE",
            "newOrderRespType": "RESULT",
        }
        return await self._submit_order(
            payload=payload,
            symbol=symbol,
            side=side,
            order_type=OrderType.STOP_LIMIT,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )

    async def _submit_order(
        self,
        *,
        payload: dict,
        symbol: str,
        side: OrderSide,
        order_type: OrderType,
        quantity: Decimal,
        price: Decimal | None = None,
        stop_price: Decimal | None = None,
    ) -> OrderSummary:
        """Submit an order to Binance and normalize the response."""
        response_payload = await self._client.create_order(payload)
        response = OrderResponse.model_validate(response_payload)
        summary = OrderSummary(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            order_id=response.order_id,
            status=response.status,
            executed_qty=response.executed_qty,
            avg_price=response.avg_price,
        )
        self._logger.info("order_submission_succeeded summary=%s", summary.model_dump())
        return summary
