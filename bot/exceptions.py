"""Custom exception hierarchy for the trading bot."""


class TradingBotError(Exception):
    """Base exception for all trading bot errors."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an application-level error."""

    def __init__(self, message: str, code: int | None = None) -> None:
        super().__init__(message)
        self.code = code


class ValidationError(TradingBotError):
    """Raised when user-provided input is invalid."""


class NetworkError(TradingBotError):
    """Raised when the application cannot reach Binance."""


class AuthenticationError(TradingBotError):
    """Raised when signing or authentication fails."""
