"""Shared domain models for requests and responses."""

from __future__ import annotations

from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class OrderSide(str, Enum):
    """Supported Binance order sides."""

    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Supported CLI order types."""

    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LIMIT = "STOP_LIMIT"


class BinanceOrderType(str, Enum):
    """Binance API order types used for outbound requests."""

    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"


class OrderResponse(BaseModel):
    """Parsed Binance order response."""

    model_config = ConfigDict(populate_by_name=True)

    order_id: int = Field(alias="orderId")
    symbol: str
    status: str
    side: OrderSide
    order_type: str = Field(alias="type")
    price: Decimal = Field(default=Decimal("0"), alias="price")
    avg_price: Decimal = Field(default=Decimal("0"), alias="avgPrice")
    orig_qty: Decimal = Field(alias="origQty")
    executed_qty: Decimal = Field(alias="executedQty")
    stop_price: Decimal = Field(default=Decimal("0"), alias="stopPrice")
    client_order_id: str | None = Field(default=None, alias="clientOrderId")


class OrderSummary(BaseModel):
    """A lightweight domain summary used by the CLI layer."""

    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: Decimal
    price: Decimal | None = None
    stop_price: Decimal | None = None
    order_id: int
    status: str
    executed_qty: Decimal
    avg_price: Decimal
