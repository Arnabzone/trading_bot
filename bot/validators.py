"""Pydantic validation models for CLI input."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .models import OrderSide, OrderType


class OrderRequestInput(BaseModel):
    """Validated order input coming from the CLI."""

    model_config = ConfigDict(str_strip_whitespace=True, use_enum_values=False)

    symbol: str = Field(..., min_length=1, max_length=20)
    side: OrderSide
    order_type: OrderType = Field(alias="type")
    quantity: Decimal = Field(..., gt=Decimal("0"))
    price: Decimal | None = Field(default=None, gt=Decimal("0"))
    stop_price: Decimal | None = Field(default=None, gt=Decimal("0"))

    @field_validator("symbol")
    @classmethod
    def validate_symbol(cls, value: str) -> str:
        """Ensure the Binance symbol is uppercase alphanumeric."""
        normalized = value.upper()
        if not normalized.isalnum():
            raise ValueError("symbol must be uppercase alphanumeric, e.g. BTCUSDT")
        if not normalized.endswith("USDT"):
            raise ValueError("symbol must target a USDT-M contract, e.g. BTCUSDT")
        return normalized

    @model_validator(mode="after")
    def validate_order_dependencies(self) -> "OrderRequestInput":
        """Validate field combinations for each order type."""
        if self.order_type == OrderType.MARKET:
            if self.price is not None:
                raise ValueError("price is forbidden for MARKET orders")
            if self.stop_price is not None:
                raise ValueError("stop_price is forbidden for MARKET orders")
        elif self.order_type == OrderType.LIMIT:
            if self.price is None:
                raise ValueError("price is required for LIMIT orders")
            if self.stop_price is not None:
                raise ValueError("stop_price is forbidden for LIMIT orders")
        elif self.order_type == OrderType.STOP_LIMIT:
            if self.price is None:
                raise ValueError("price is required for STOP_LIMIT orders")
            if self.stop_price is None:
                raise ValueError("stop_price is required for STOP_LIMIT orders")
        return self
