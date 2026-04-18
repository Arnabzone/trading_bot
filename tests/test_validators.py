"""Validation tests for CLI request parsing."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from bot.models import OrderSide, OrderType
from bot.validators import OrderRequestInput


def test_rejects_invalid_side() -> None:
    with pytest.raises(ValidationError):
        OrderRequestInput.model_validate(
            {
                "symbol": "BTCUSDT",
                "side": "LONG",
                "type": OrderType.MARKET,
                "quantity": Decimal("0.01"),
            }
        )


def test_rejects_invalid_type() -> None:
    with pytest.raises(ValidationError):
        OrderRequestInput.model_validate(
            {
                "symbol": "BTCUSDT",
                "side": OrderSide.BUY,
                "type": "ICEBERG",
                "quantity": Decimal("0.01"),
            }
        )


def test_rejects_negative_quantity() -> None:
    with pytest.raises(ValidationError):
        OrderRequestInput.model_validate(
            {
                "symbol": "BTCUSDT",
                "side": OrderSide.BUY,
                "type": OrderType.MARKET,
                "quantity": Decimal("-1"),
            }
        )


def test_rejects_limit_order_without_price() -> None:
    with pytest.raises(ValidationError):
        OrderRequestInput.model_validate(
            {
                "symbol": "BTCUSDT",
                "side": OrderSide.SELL,
                "type": OrderType.LIMIT,
                "quantity": Decimal("0.01"),
            }
        )
