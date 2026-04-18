"""Typer-powered CLI for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import asyncio
from decimal import Decimal

import typer
from pydantic import ValidationError as PydanticValidationError

from bot.client import BinanceFuturesClient
from bot.config import Settings
from bot.exceptions import (
    AuthenticationError,
    BinanceAPIError,
    NetworkError,
    ValidationError,
)
from bot.logging_config import configure_logging
from bot.models import OrderSide, OrderSummary, OrderType
from bot.orders import OrderService
from bot.validators import OrderRequestInput

app = typer.Typer(add_completion=False, no_args_is_help=True)


def _format_decimal(value: Decimal | None) -> str:
    if value is None:
        return "N/A"
    if value == 0:
        return "0.00"
    return format(value.normalize(), "f")


def _print_success(summary: OrderSummary) -> None:
    typer.echo("Request Summary:")
    typer.echo(f"Symbol: {summary.symbol}")
    typer.echo(f"Side: {summary.side.value}")
    typer.echo(f"Type: {summary.order_type.value}")
    typer.echo(f"Quantity: {_format_decimal(summary.quantity)}")
    if summary.price is not None:
        typer.echo(f"Price: {_format_decimal(summary.price)}")
    if summary.stop_price is not None:
        typer.echo(f"Stop Price: {_format_decimal(summary.stop_price)}")
    typer.echo("Response Summary:")
    typer.echo(f"Order ID: {summary.order_id}")
    typer.echo(f"Status: {summary.status}")
    typer.echo(f"Executed Qty: {_format_decimal(summary.executed_qty)}")
    typer.echo(f"Avg Price: {_format_decimal(summary.avg_price)}")
    typer.echo("Final Message:")
    typer.echo("SUCCESS: Order placed successfully")


def _print_failure(message: str) -> None:
    typer.echo("Final Message:")
    typer.echo(f"ERROR: {message}")


async def _execute_place_order(
    *,
    symbol: str,
    side: OrderSide,
    order_type: OrderType,
    quantity: Decimal,
    price: Decimal | None,
    stop_price: Decimal | None,
) -> None:
    settings = Settings.from_env()
    logger = configure_logging(settings.log_file)

    try:
        validated = OrderRequestInput.model_validate(
            {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity,
                "price": price,
                "stop_price": stop_price,
            }
        )
    except PydanticValidationError as exc:
        logger.exception("cli_validation_error errors=%s", exc.errors())
        raise ValidationError(str(exc)) from exc

    async with BinanceFuturesClient(
        api_key=settings.binance_api_key,
        secret_key=settings.binance_secret_key,
        base_url=settings.binance_base_url,
        recv_window=settings.recv_window,
        timeout_seconds=settings.request_timeout_seconds,
        logger=logger,
    ) as client:
        await client.sync_timestamp()
        service = OrderService(client=client, logger=logger)

        if validated.order_type == OrderType.MARKET:
            summary = await service.place_market_order(
                symbol=validated.symbol,
                side=validated.side,
                quantity=validated.quantity,
            )
        elif validated.order_type == OrderType.LIMIT:
            summary = await service.place_limit_order(
                symbol=validated.symbol,
                side=validated.side,
                quantity=validated.quantity,
                price=validated.price,
            )
        else:
            summary = await service.place_stop_limit_order(
                symbol=validated.symbol,
                side=validated.side,
                quantity=validated.quantity,
                price=validated.price,
                stop_price=validated.stop_price,
            )

    _print_success(summary)


@app.command("place-order")
def place_order(
    symbol: str = typer.Option(..., help="Trading symbol, e.g. BTCUSDT."),
    side: OrderSide = typer.Option(..., case_sensitive=False, help="BUY or SELL."),
    type: OrderType = typer.Option(..., case_sensitive=False, help="MARKET, LIMIT, or STOP_LIMIT."),
    quantity: Decimal = typer.Option(..., help="Order quantity, must be greater than zero."),
    price: Decimal | None = typer.Option(None, help="Limit price for LIMIT or STOP_LIMIT orders."),
    stop_price: Decimal | None = typer.Option(None, help="Trigger price for STOP_LIMIT orders."),
) -> None:
    """Place a futures testnet order on Binance."""
    try:
        asyncio.run(
            _execute_place_order(
                symbol=symbol,
                side=side,
                order_type=type,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
            )
        )
    except ValidationError as exc:
        _print_failure(str(exc))
        raise typer.Exit(code=1) from exc
    except AuthenticationError as exc:
        _print_failure(str(exc))
        raise typer.Exit(code=1) from exc
    except BinanceAPIError as exc:
        _print_failure(str(exc))
        raise typer.Exit(code=1) from exc
    except NetworkError as exc:
        _print_failure(str(exc))
        raise typer.Exit(code=1) from exc
    except Exception as exc:  # pragma: no cover
        settings = Settings.from_env()
        logger = configure_logging(settings.log_file)
        logger.exception("unexpected_cli_error")
        _print_failure(f"Unexpected failure: {exc}")
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    app()
