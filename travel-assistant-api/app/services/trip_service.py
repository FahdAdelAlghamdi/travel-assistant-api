"""Orchestration: the heart of the integration.

    city ──► geocoding ──┬──► weather       ─┐
          (sequential)   ├──► prayer times  ─┼──► one unified TripInfo
                         └──► currency      ─┘
                            (in parallel)

Step 1 must finish first: the other three calls need its coordinates,
timezone and country. Step 2 runs the three calls at the same time, so the
total wait is the slowest call, not the sum of all three.

If one of the three fails or times out, the answer still comes back with the
other two, and the failed one is listed in `unavailable`.
"""

import asyncio
import logging
import time
from collections.abc import Awaitable
from typing import Any

from app.clients.base import HttpClient
from app.clients.currency import CurrencyClient
from app.clients.geocoding import GeocodingClient
from app.clients.prayer import PrayerClient
from app.clients.weather import WeatherClient
from app.config import Settings
from app.core.cache import TTLCache
from app.core.countries import currency_for
from app.core.errors import UpstreamError
from app.schemas import Coordinates, Currency, Location, TripInfo, UnavailableSource

logger = logging.getLogger(__name__)


def normalize_city(city: str) -> str:
    return " ".join(city.split())


class TripService:
    def __init__(self, settings: Settings, http: HttpClient, cache: TTLCache):
        self.settings = settings
        self.cache = cache
        self.geocoding = GeocodingClient(http, settings)
        self.weather = WeatherClient(http, settings)
        self.prayer = PrayerClient(http, settings)
        self.currency = CurrencyClient(http, settings)

    async def get_trip_info(self, city: str, base: str, lang: str = "en") -> tuple[TripInfo, bool, dict[str, float]]:
        """Return (info, served_from_cache, per-source timings in ms)."""
        city = normalize_city(city)
        timings: dict[str, float] = {}
        key = f"trip:{city.casefold()}:{base}:{lang}"

        def ttl(info: TripInfo) -> float:
            # A partial answer is cached only briefly so a recovered API is picked up quickly.
            s = self.settings
            return s.partial_cache_ttl_seconds if info.unavailable else s.trip_cache_ttl_seconds

        info, cached = await self.cache.get_or_set(key, lambda: self._build(city, base, lang, timings), ttl)
        return info, cached, timings

    # ------------------------------------------------------------------
    async def _build(self, city: str, base: str, lang: str, timings: dict[str, float]) -> TripInfo:
        # Step 1 (sequential). If this fails there is nothing to build: let the error propagate.
        location = await self._locate(city, lang, timings)

        # Step 2 (parallel). safe_call never raises, so gather always returns all three.
        results = await asyncio.gather(
            self._safe_call("weather", self.weather.current(location.latitude, location.longitude), timings),
            self._safe_call("prayer_times", self.prayer.today(location), timings),
            self._safe_call("currency", self._currency(location, base), timings),
        )

        sections: dict[str, Any] = {}
        unavailable: list[UnavailableSource] = []
        for name, value, error in results:
            sections[name] = value
            if error:
                unavailable.append(UnavailableSource(source=name, reason=error))

        return TripInfo(
            city=location.name,
            country=location.country,
            country_code=location.country_code,
            coordinates=Coordinates(lat=location.latitude, lon=location.longitude),
            timezone=location.timezone,
            unavailable=unavailable,
            **sections,
        )

    async def _locate(self, city: str, lang: str, timings: dict[str, float]) -> Location:
        start = time.perf_counter()
        try:
            location, _ = await self.cache.get_or_set(
                f"geo:{city.casefold()}:{lang}",
                lambda: asyncio.wait_for(self.geocoding.search(city, lang), self.settings.upstream_timeout_seconds),
                self.settings.geocode_cache_ttl_seconds,
            )
        except TimeoutError:
            raise UpstreamError("geocoding", "timeout") from None
        finally:
            timings["geocoding"] = round((time.perf_counter() - start) * 1000, 1)
        return location

    async def _currency(self, location: Location, base: str) -> Currency:
        code = currency_for(location.country_code)
        if code is None:
            raise UpstreamError("currency", f"no known currency for country {location.country_code!r}")
        table, _ = await self.cache.get_or_set(
            f"fx:{base}", lambda: self.currency.latest(base), self.settings.fx_cache_ttl_seconds
        )
        if code not in table.rates:
            raise UpstreamError("currency", f"no rate for {code}")
        return Currency(base=base, code=code, rate=table.rates[code], updated_at=table.updated_at)

    async def _safe_call(
        self, name: str, call: Awaitable[Any], timings: dict[str, float]
    ) -> tuple[str, Any | None, str | None]:
        """Run one source with a timeout. Return (name, value, error) and never raise."""
        start = time.perf_counter()
        try:
            value = await asyncio.wait_for(call, timeout=self.settings.upstream_timeout_seconds)
            return name, value, None
        except TimeoutError:
            reason = "timeout"
        except UpstreamError as exc:
            reason = exc.reason
        except Exception:  # a bug in our own code must not take down the other sources
            logger.exception("unexpected error in %s", name)
            reason = "internal error"
        finally:
            timings[name] = round((time.perf_counter() - start) * 1000, 1)

        logger.warning("source %s unavailable: %s", name, reason)
        return name, None, reason
