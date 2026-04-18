# Binance Futures Testnet Trading Bot

## Project Overview

This project is a production-minded Python 3.13.1 CLI trading bot for Binance Futures Testnet (USDT-M). It uses a clean layered architecture, direct REST integration with `httpx`, strong request validation with Pydantic v2, asynchronous execution with `asyncio`, and rotating structured logs suitable for backend engineering assignments and portfolio review.

## Features

- Places real Binance Futures Testnet orders through signed REST requests
- Supports `MARKET`, `LIMIT`, and bonus `STOP_LIMIT` orders
- Supports both `BUY` and `SELL` sides
- Validates symbol, side, type, quantity, price, and stop price combinations
- Synchronizes timestamps with Binance before sending signed orders
- Handles Binance API failures, auth failures, malformed responses, and network issues
- Writes rotating structured logs to `logs/trading_bot.log`
- Includes async tests with mocked Binance API calls using `respx`

## Architecture

```text
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── auth.py
│   ├── client.py
│   ├── config.py
│   ├── exceptions.py
│   ├── logging_config.py
│   ├── models.py
│   ├── orders.py
│   └── validators.py
├── tests/
│   ├── test_orders.py
│   └── test_validators.py
├── logs/
│   └── trading_bot.log
├── .env.example
├── cli.py
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Binance Testnet Setup

1. Create a Binance account if you do not already have one.
2. Visit the Binance Futures Testnet portal.
3. Generate a Futures Testnet API key and secret.
4. Fund the testnet wallet using the testnet faucet if needed.

Base URL used by this project:

```text
https://testnet.binancefuture.com
```

## Install Dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Configure Environment Variables

Copy `.env.example` to `.env` and provide your Binance Futures Testnet credentials:

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_SECRET_KEY=your_testnet_secret_key
BINANCE_BASE_URL=https://testnet.binancefuture.com
BINANCE_RECV_WINDOW=5000
REQUEST_TIMEOUT_SECONDS=10
LOG_FILE=logs/trading_bot.log
```

## Running Examples

### Example MARKET Order

```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Example LIMIT Order

```bash
python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

### Example STOP-LIMIT Order

```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 --price 65100 --stop-price 65050
```

## CLI Output Example

```text
Request Summary:
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Quantity: 0.01
Response Summary:
Order ID: 12345678
Status: NEW
Executed Qty: 0.01
Avg Price: 0.00
Final Message:
SUCCESS: Order placed successfully
```

## Running Tests

```bash
pytest
```

## Assumptions Made

- The assignment targets Binance Futures USDT-M Testnet only.
- `STOP_LIMIT` is implemented through Binance Futures `STOP` orders with `timeInForce=GTC`.
- Symbols are validated as uppercase alphanumeric contracts ending with `USDT`.
- The CLI expects decimal-compatible numeric input for quantities and prices.
- Logs are intentionally verbose enough to support debugging and recruiter review without hardcoding secrets.

## Notes on Error Handling

The bot explicitly handles:

- Invalid CLI input and missing required fields
- Authentication errors such as invalid signatures or bad API keys
- Binance API rejections such as insufficient balance or timestamp drift
- Timeouts, DNS failures, and lower-level network problems
- Malformed JSON or unexpected API payloads
