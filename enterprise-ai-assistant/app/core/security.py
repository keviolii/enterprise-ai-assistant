"""Security: API key authentication and rate limiting."""

import time
from collections import defaultdict

import structlog
from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader

from app.config import Settings, get_settings

logger = structlog.get_logger()

# ── API Key Header ────────────────────────────────────────
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# ── Rate Limiter (in-memory, per-key) ─────────────────────
_rate_limit_store: dict[str, list[float]] = defaultdict(list)


def _check_rate_limit(api_key: str, rpm: int) -> None:
    """Sliding-window rate limiter. Raises 429 if limit exceeded."""
    now = time.time()
    window_start = now - 60.0

    # Prune old timestamps
    _rate_limit_store[api_key] = [
        ts for ts in _rate_limit_store[api_key] if ts > window_start
    ]

    if len(_rate_limit_store[api_key]) >= rpm:
        logger.warning("rate_limit_exceeded", api_key=api_key[:8] + "...")
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Max {rpm} requests per minute.",
        )

    _rate_limit_store[api_key].append(now)


# ── Dependency ────────────────────────────────────────────
async def verify_api_key(
    api_key: str | None = Security(api_key_header),
    settings: Settings = Depends(get_settings),
) -> str:
    """Validate the X-API-Key header and enforce rate limits.

    Returns the validated API key string for downstream use.
    """
    if not api_key:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header.")

    if api_key not in settings.valid_api_keys:
        logger.warning("invalid_api_key", key_prefix=api_key[:8] + "...")
        raise HTTPException(status_code=403, detail="Invalid API key.")

    _check_rate_limit(api_key, settings.rate_limit_rpm)
    return api_key
