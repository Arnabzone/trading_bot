"""Async Binance Futures REST client."""

from __future__ import annotations

import logging
import time
from collections.abc import Mapping
from decimal import Decimal
from urllib.parse import urlencode

import httpx

from .auth import generate_signature
from .exceptions import AuthenticationError, BinanceAPIError, NetworkError


class BinanceFuturesClient:
    """Async wrapper around the Binance Futures Testnet REST API."""

    def __init__(
        self,
        *,
        api_key: str,
        secret_key: str,
        base_url: str,
        recv_window: int,
        timeout_seconds: float,
        logger: logging.Logger,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._secret_key = secret_key
        self._base_url = base_url.rstrip("/")
        self._recv_window = recv_window
        self._logger = logger
        self._time_offset_ms = 0
        self._client = http_client or httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(timeout_seconds),
        )
        self._owns_client = http_client is None

    async def __aenter__(self) -> "BinanceFuturesClient":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the underlying HTTP client if it is owned by this wrapper."""
        if self._owns_client:
            await self._client.aclose()

    async def get_server_time(self) -> int:
        """Fetch Binance server time in milliseconds."""
        payload = await self._request("GET", "/fapi/v1/time")
        server_time = payload.get("serverTime")
        if not isinstance(server_time, int):
            raise BinanceAPIError("Binance time response did not include serverTime")
        return server_time

    async def sync_timestamp(self) -> int:
        """Synchronize local request timestamps with Binance server time."""
        server_time = await self.get_server_time()
        local_time = int(time.time() * 1000)
        self._time_offset_ms = server_time - local_time
        self._logger.info(
            "timestamp_sync_completed server_time_ms=%s local_time_ms=%s offset_ms=%s",
            server_time,
            local_time,
            self._time_offset_ms,
        )
        return self._time_offset_ms

    async def create_order(self, payload: Mapping[str, str | int | Decimal]) -> dict:
        """Create a new futures order using a signed request."""
        if not self._api_key or not self._secret_key:
            raise AuthenticationError("Missing Binance API credentials in environment variables")

        signed_payload = dict(payload)
        signed_payload["timestamp"] = int(time.time() * 1000) + self._time_offset_ms
        signed_payload["recvWindow"] = self._recv_window

        query_string = urlencode(
            [(key, str(value)) for key, value in signed_payload.items()],
            doseq=True,
        )
        signature = generate_signature(self._secret_key, query_string)
        signed_payload["signature"] = signature

        return await self._request(
            "POST",
            "/fapi/v1/order",
            params=signed_payload,
            signed=True,
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str | int | Decimal] | None = None,
        signed: bool = False,
    ) -> dict:
        headers = {"X-MBX-APIKEY": self._api_key} if signed else {}
        serializable_params = {
            key: str(value) if isinstance(value, Decimal) else value
            for key, value in (params or {}).items()
        }
        loggable_params = dict(serializable_params)
        if "signature" in loggable_params:
            loggable_params["signature"] = "***REDACTED***"

        self._logger.info(
            "binance_request method=%s path=%s signed=%s payload=%s",
            method,
            path,
            signed,
            loggable_params,
        )

        try:
            response = await self._client.request(
                method,
                path,
                params=serializable_params,
                headers=headers,
            )
        except httpx.TimeoutException as exc:
            self._logger.exception("binance_timeout path=%s payload=%s", path, serializable_params)
            raise NetworkError("Request to Binance timed out") from exc
        except httpx.NetworkError as exc:
            self._logger.exception("binance_network_error path=%s payload=%s", path, serializable_params)
            raise NetworkError(f"Network failure while contacting Binance: {exc}") from exc
        except httpx.HTTPError as exc:
            self._logger.exception("binance_http_error path=%s payload=%s", path, serializable_params)
            raise NetworkError(f"Unexpected HTTP client error: {exc}") from exc

        try:
            response_payload = response.json()
        except ValueError as exc:
            self._logger.exception(
                "binance_invalid_json status=%s body=%s",
                response.status_code,
                response.text,
            )
            raise BinanceAPIError("Received a malformed response from Binance") from exc

        self._logger.info(
            "binance_response status=%s path=%s payload=%s",
            response.status_code,
            path,
            response_payload,
        )

        if response.is_error:
            error_code = response_payload.get("code")
            error_message = response_payload.get("msg", "Unknown Binance error")
            if response.status_code in {401, 403} or error_code in {-1022, -2015}:
                raise AuthenticationError(f"Authentication failed: {error_message}")
            raise BinanceAPIError(
                f"Binance API error ({error_code}): {error_message}",
                code=error_code,
            )

        return response_payload
