"""Configuration loading for the trading bot."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field


load_dotenv()


class Settings(BaseModel):
    """Application settings sourced from environment variables."""

    model_config = ConfigDict(frozen=True)

    binance_api_key: str = Field(..., alias="BINANCE_API_KEY")
    binance_secret_key: str = Field(..., alias="BINANCE_SECRET_KEY")
    binance_base_url: str = Field(
        default="https://testnet.binancefuture.com",
        alias="BINANCE_BASE_URL",
    )
    recv_window: int = Field(default=5000, alias="BINANCE_RECV_WINDOW")
    request_timeout_seconds: float = Field(default=10.0, alias="REQUEST_TIMEOUT_SECONDS")
    log_file: Path = Field(default=Path("logs/trading_bot.log"), alias="LOG_FILE")

    @classmethod
    def from_env(cls) -> "Settings":
        """Build settings from environment variables."""
        env_data = {
            "BINANCE_API_KEY": os.getenv("BINANCE_API_KEY", ""),
            "BINANCE_SECRET_KEY": os.getenv("BINANCE_SECRET_KEY", ""),
            "BINANCE_BASE_URL": os.getenv(
                "BINANCE_BASE_URL",
                "https://testnet.binancefuture.com",
            ),
            "BINANCE_RECV_WINDOW": os.getenv("BINANCE_RECV_WINDOW", 5000),
            "REQUEST_TIMEOUT_SECONDS": os.getenv("REQUEST_TIMEOUT_SECONDS", 10.0),
            "LOG_FILE": os.getenv("LOG_FILE", "logs/trading_bot.log"),
        }
        return cls.model_validate(env_data)
