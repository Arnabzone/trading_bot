"""Authentication helpers for signed Binance requests."""

from __future__ import annotations

import hashlib
import hmac


def generate_signature(secret_key: str, query_string: str) -> str:
    """Return an HMAC SHA256 signature for a Binance query string."""
    return hmac.new(
        secret_key.encode("utf-8"),
        query_string.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
