"""Service tests for Binance order submission flows."""

from __future__ import annotations

import logging
from decimal import Decimal

import httpx
import pytest
import respx

from bot.client import BinanceFuturesClient
from bot.exceptions import BinanceAPIError
from bot.models import OrderSide
from bot.orders import OrderService


@pytest.mark.asyncio
@respx.mock
async def test_place_market_order_success() -> None:
    logger = logging.getLogger("test_market")
    transport = httpx.AsyncClient(base_url="https://testnet.binancefuture.com")
    client = BinanceFuturesClient(
        api_key="key",
        secret_key="secret",
        base_url="https://testnet.binancefuture.com",
        recv_window=5000,
        timeout_seconds=5,
        logger=logger,
        http_client=transport,
    )
    service = OrderService(client=client, logger=logger)

    respx.get("https://testnet.binancefuture.com/fapi/v1/time").mock(
        return_value=httpx.Response(200, json={"serverTime": 1700000000000})
    )
    respx.post("https://testnet.binancefuture.com/fapi/v1/order").mock(
        return_value=httpx.Response(
            200,
            json={
                "orderId": 12345678,
                "symbol": "BTCUSDT",
                "status": "FILLED",
                "side": "BUY",
                "type": "MARKET",
                "price": "0",
                "avgPrice": "64500.5",
                "origQty": "0.01",
                "executedQty": "0.01",
                "stopPrice": "0",
                "clientOrderId": "abc",
            },
        )
    )

    await client.sync_timestamp()
    summary = await service.place_market_order(
        symbol="BTCUSDT",
        side=OrderSide.BUY,
        quantity=Decimal("0.01"),
    )

    assert summary.order_id == 12345678
    assert summary.status == "FILLED"
    assert summary.executed_qty == Decimal("0.01")
    assert summary.avg_price == Decimal("64500.5")
    await client.close()


@pytest.mark.asyncio
@respx.mock
async def test_place_limit_order_success() -> None:
    logger = logging.getLogger("test_limit")
    transport = httpx.AsyncClient(base_url="https://testnet.binancefuture.com")
    client = BinanceFuturesClient(
        api_key="key",
        secret_key="secret",
        base_url="https://testnet.binancefuture.com",
        recv_window=5000,
        timeout_seconds=5,
        logger=logger,
        http_client=transport,
    )
    service = OrderService(client=client, logger=logger)

    respx.get("https://testnet.binancefuture.com/fapi/v1/time").mock(
        return_value=httpx.Response(200, json={"serverTime": 1700000000000})
    )
    respx.post("https://testnet.binancefuture.com/fapi/v1/order").mock(
        return_value=httpx.Response(
            200,
            json={
                "orderId": 87654321,
                "symbol": "BTCUSDT",
                "status": "NEW",
                "side": "SELL",
                "type": "LIMIT",
                "price": "65000",
                "avgPrice": "0",
                "origQty": "0.01",
                "executedQty": "0.00",
                "stopPrice": "0",
                "clientOrderId": "def",
            },
        )
    )

    await client.sync_timestamp()
    summary = await service.place_limit_order(
        symbol="BTCUSDT",
        side=OrderSide.SELL,
        quantity=Decimal("0.01"),
        price=Decimal("65000"),
    )

    assert summary.order_id == 87654321
    assert summary.status == "NEW"
    assert summary.price == Decimal("65000")
    await client.close()


@pytest.mark.asyncio
@respx.mock
async def test_order_rejection_raises_binance_api_error() -> None:
    logger = logging.getLogger("test_rejection")
    transport = httpx.AsyncClient(base_url="https://testnet.binancefuture.com")
    client = BinanceFuturesClient(
        api_key="key",
        secret_key="secret",
        base_url="https://testnet.binancefuture.com",
        recv_window=5000,
        timeout_seconds=5,
        logger=logger,
        http_client=transport,
    )
    service = OrderService(client=client, logger=logger)

    respx.get("https://testnet.binancefuture.com/fapi/v1/time").mock(
        return_value=httpx.Response(200, json={"serverTime": 1700000000000})
    )
    respx.post("https://testnet.binancefuture.com/fapi/v1/order").mock(
        return_value=httpx.Response(
            400,
            json={"code": -2019, "msg": "Margin is insufficient."},
        )
    )

    await client.sync_timestamp()
    with pytest.raises(BinanceAPIError) as exc_info:
        await service.place_market_order(
            symbol="BTCUSDT",
            side=OrderSide.BUY,
            quantity=Decimal("0.01"),
        )

    assert "Margin is insufficient." in str(exc_info.value)
    await client.close()
