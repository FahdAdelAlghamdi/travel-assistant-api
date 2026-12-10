"""Shared HTTP layer used by every external API client.

One `httpx.AsyncClient` is created at startup and reused for all calls
(connection pooling), and every call goes through `get_json`, which adds:
  * a retry with exponential backoff for transient failures,
  * conversion of every failure into a single `UpstreamError` type.
"""

import asyncio
import logging
from typing import Any

import httpx

from app.core.errors import UpstreamError

logger = logging.getLogger(__name__)

# Status codes worth retrying: the server may succeed on a second attempt.
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class HttpClient:
    def __init__(self, client: httpx.AsyncClient, retries: int = 1, backoff: float = 0.2):
        self._client = client
        self._retries = retries
        self._backoff = backoff

    async def get_json(self, service: str, url: str, params: dict[str, Any] | None = None) -> Any:
        last_reason = "unknown error"
        for attempt in range(self._retries + 1):
            try:
                response = await self._client.get(url, params=params)
                if response.status_code in RETRYABLE_STATUS:
                    last_reason = f"HTTP {response.status_code}"
                elif response.is_error:
                    # 4xx other than 429: retrying will not help.
                    raise UpstreamError(service, f"HTTP {response.status_code}")
                else:
                    return response.json()
            except UpstreamError:
                raise
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                last_reason = type(exc).__name__
            except ValueError:  # body was not valid JSON
                raise UpstreamError(service, "invalid JSON response") from None

            if attempt < self._retries:
                delay = self._backoff * (2**attempt)
                logger.warning("%s attempt %d failed (%s); retrying in %.1fs", service, attempt + 1, last_reason, delay)
                await asyncio.sleep(delay)

        raise UpstreamError(service, last_reason)
