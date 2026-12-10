"""In-memory TTL cache with LRU eviction and request coalescing ("single-flight").

Request coalescing: if 50 users ask for "Dubai" at the same moment and the
cache is empty, only the first request calls the external APIs. The other 49
wait for that same result instead of sending 49 more identical calls.

Note: this cache lives inside one process. With several servers you would move
it to Redis so every instance shares it; the interface would stay the same.
"""

import asyncio
import time
from collections import OrderedDict
from collections.abc import Awaitable, Callable
from typing import Any

TTL = float | Callable[[Any], float]


class TTLCache:
    def __init__(self, max_entries: int = 1000, clock: Callable[[], float] = time.monotonic):
        self._data: OrderedDict[str, tuple[float, Any]] = OrderedDict()
        self._inflight: dict[str, asyncio.Future] = {}
        self._max = max_entries
        self._clock = clock
        self.hits = 0
        self.misses = 0
        self.coalesced = 0

    def get(self, key: str) -> tuple[bool, Any]:
        item = self._data.get(key)
        if item is None:
            return False, None
        expires_at, value = item
        if expires_at <= self._clock():
            del self._data[key]
            return False, None
        self._data.move_to_end(key)  # mark as recently used
        return True, value

    def set(self, key: str, value: Any, ttl: float) -> None:
        self._data[key] = (self._clock() + ttl, value)
        self._data.move_to_end(key)
        while len(self._data) > self._max:
            self._data.popitem(last=False)  # evict least recently used

    async def get_or_set(self, key: str, factory: Callable[[], Awaitable[Any]], ttl: TTL) -> tuple[Any, bool]:
        """Return (value, from_cache). Exceptions from `factory` are never cached."""
        found, value = self.get(key)
        if found:
            self.hits += 1
            return value, True

        pending = self._inflight.get(key)
        if pending is not None:
            self.coalesced += 1
            return await asyncio.shield(pending), True

        self.misses += 1
        future: asyncio.Future = asyncio.get_running_loop().create_future()
        self._inflight[key] = future
        try:
            value = await factory()
        except asyncio.CancelledError:
            future.cancel()
            raise
        except Exception as exc:
            future.set_exception(exc)
            future.exception()  # mark as retrieved so asyncio does not warn when nobody waited
            raise
        else:
            seconds = ttl(value) if callable(ttl) else ttl
            if seconds > 0:
                self.set(key, value, seconds)
            future.set_result(value)
            return value, False
        finally:
            self._inflight.pop(key, None)

    def stats(self) -> dict:
        lookups = self.hits + self.misses + self.coalesced
        return {
            "entries": len(self._data),
            "hits": self.hits,
            "misses": self.misses,
            "coalesced": self.coalesced,
            "hit_rate": round((self.hits + self.coalesced) / lookups, 3) if lookups else 0.0,
        }
