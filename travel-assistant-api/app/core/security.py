"""API-key authentication and rate limiting, exposed as FastAPI dependencies."""

import secrets

from fastapi import Depends, Request, Response, Security
from fastapi.security import APIKeyHeader

from app.core.errors import AuthError, RateLimitError

# Declaring the header this way also adds an "Authorize" button to Swagger (/docs).
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False, description="Your API key")


async def require_api_key(request: Request, api_key: str | None = Security(api_key_header)) -> str:
    """Return the client name that owns the key, or raise 401."""
    if not api_key:
        raise AuthError("Missing API key. Send it in the X-API-Key header.")

    client = None
    for secret, name in request.app.state.api_keys.items():
        # compare_digest takes the same time whether the first or the last
        # character differs, so an attacker cannot guess the key by timing.
        if secrets.compare_digest(secret.encode(), api_key.encode()):
            client = name
    if client is None:
        raise AuthError("Invalid API key.")

    request.state.client = client
    return client


async def enforce_rate_limit(request: Request, response: Response, client: str = Depends(require_api_key)) -> str:
    result = request.app.state.rate_limiter.hit(client)
    if not result.allowed:
        raise RateLimitError(
            f"Rate limit of {result.limit} requests per {request.app.state.rate_limiter.window:g}s exceeded.",
            headers=result.headers(),
        )
    response.headers.update(result.headers())
    return client
