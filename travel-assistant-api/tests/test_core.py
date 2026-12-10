"""Unit tests for the cache and the rate limiter, using a fake clock."""

import asyncio

import pytest

from app.core.cache import TTLCache
from app.core.rate_limit import SlidingWindowRateLimiter


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


# --- cache --------------------------------------------------------------------


def test_cache_expires_after_ttl():
    clock = FakeClock()
    cache = TTLCache(clock=clock)
    cache.set("k", "v", ttl=10)

    clock.now += 9
    assert cache.get("k") == (True, "v")
    clock.now += 2
    assert cache.get("k") == (False, None)


def test_cache_evicts_least_recently_used():
    cache = TTLCache(max_entries=2)
    cache.set("a", 1, 60)
    cache.set("b", 2, 60)
    cache.get("a")  # "a" is now more recent than "b"
    cache.set("c", 3, 60)

    assert cache.get("b") == (False, None)
    assert cache.get("a") == (True, 1)
    assert cache.get("c") == (True, 3)


def test_concurrent_requests_are_coalesced():
    calls = 0

    async def slow_factory():
        nonlocal calls
        calls += 1
        await asyncio.sleep(0.05)
        return "result"

    async def scenario():
        cache = TTLCache()
        return await asyncio.gather(*(cache.get_or_set("dubai", slow_factory, 60) for _ in range(50)))

    results = asyncio.run(scenario())
    assert calls == 1  # 50 simultaneous requests -> one upstream call
    assert [value for value, _ in results] == ["result"] * 50
    assert sum(not hit for _, hit in results) == 1


def test_errors_are_not_cached():
    attempts = 0

    async def failing():
        nonlocal attempts
        attempts += 1
        raise RuntimeError("down")

    async def scenario():
        cache = TTLCache()
        for _ in range(2):
            with pytest.raises(RuntimeError):
                await cache.get_or_set("k", failing, 60)

    asyncio.run(scenario())
    assert attempts == 2


def test_ttl_can_depend_on_the_value():
    async def scenario():
        cache = TTLCache()
        await cache.get_or_set("keep", lambda: asyncio.sleep(0, result="ok"), lambda v: 60)
        await cache.get_or_set("skip", lambda: asyncio.sleep(0, result="partial"), lambda v: 0)
        return cache

    cache = asyncio.run(scenario())
    assert cache.get("keep") == (True, "ok")
    assert cache.get("skip") == (False, None)


# --- rate limiter ---------------------------------------------------------------


def test_rate_limiter_blocks_after_limit_and_recovers():
    clock = FakeClock()
    limiter = SlidingWindowRateLimiter(limit=3, window_seconds=60, clock=clock)

    assert [limiter.hit("a").allowed for _ in range(3)] == [True, True, True]
    blocked = limiter.hit("a")
    assert not blocked.allowed
    assert blocked.reset_after == 60

    clock.now += 60
    assert limiter.hit("a").allowed


def test_rate_limiter_window_slides():
    clock = FakeClock()
    limiter = SlidingWindowRateLimiter(limit=2, window_seconds=60, clock=clock)
    limiter.hit("a")  # t=0
    clock.now += 30
    limiter.hit("a")  # t=30
    clock.now += 31  # t=61: the first hit left the window, the second has not
    assert limiter.hit("a").allowed
    assert not limiter.hit("a").allowed


def test_rate_limiter_clients_are_independent():
    limiter = SlidingWindowRateLimiter(limit=1, window_seconds=60)
    assert limiter.hit("a").allowed
    assert not limiter.hit("a").allowed
    assert limiter.hit("b").allowed
