"""Sliding-window rate limiter, one window per API client.

Why sliding window and not a fixed "per clock minute" counter? With a fixed
window a client could send 20 requests at 10:00:59 and 20 more at 10:01:00,
i.e. 40 requests in two seconds. A sliding window always looks at the last
60 seconds, so that burst is impossible.

No lock is needed: asyncio runs on one thread and `hit` never awaits, so two
requests can never be inside it at the same time.
"""

import math
import time
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    reset_after: float  # seconds until a new request will be accepted

    def headers(self) -> dict[str, str]:
        headers = {
            "X-RateLimit-Limit": str(self.limit),
            "X-RateLimit-Remaining": str(self.remaining),
            "X-RateLimit-Reset": str(math.ceil(self.reset_after)),
        }
        if not self.allowed:
            headers["Retry-After"] = str(max(1, math.ceil(self.reset_after)))
        return headers


class SlidingWindowRateLimiter:
    def __init__(self, limit: int, window_seconds: float, clock: Callable[[], float] = time.monotonic):
        self.limit = limit
        self.window = window_seconds
        self._clock = clock
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def hit(self, client: str) -> RateLimitResult:
        now = self._clock()
        hits = self._hits[client]
        while hits and hits[0] <= now - self.window:
            hits.popleft()  # forget requests older than the window

        if len(hits) >= self.limit:
            return RateLimitResult(False, self.limit, 0, hits[0] + self.window - now)

        hits.append(now)
        return RateLimitResult(True, self.limit, self.limit - len(hits), hits[0] + self.window - now)
