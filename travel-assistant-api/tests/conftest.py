"""Test fixtures.

`FakeUpstream` plays the role of the four external APIs through
`httpx.MockTransport`, so tests are fast, deterministic and work offline.
Each test can make any source fail, slow down or return garbage.
"""

import asyncio
from collections import Counter

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

API_KEY = "test-key"
HEADERS = {"X-API-Key": API_KEY}

GEO = {
    "dubai": {
        "name": "Dubai",
        "latitude": 25.07725,
        "longitude": 55.30927,
        "country_code": "AE",
        "country": "United Arab Emirates",
        "timezone": "Asia/Dubai",
    },
    "riyadh": {
        "name": "Riyadh",
        "latitude": 24.68773,
        "longitude": 46.72185,
        "country_code": "SA",
        "country": "Saudi Arabia",
        "timezone": "Asia/Riyadh",
    },
}

WEATHER = {
    "current": {
        "time": "2026-12-10T14:15",
        "temperature_2m": 27.4,
        "apparent_temperature": 28.9,
        "relative_humidity_2m": 55,
        "is_day": 1,
        "weather_code": 0,
        "wind_speed_10m": 12.1,
    }
}

PRAYER = {
    "code": 200,
    "status": "OK",
    "data": {
        "timings": {
            "Fajr": "05:31",
            "Sunrise": "06:50",
            "Dhuhr": "12:16",
            "Asr": "15:14",
            "Sunset": "17:36",
            "Maghrib": "17:36 (+04)",
            "Isha": "19:06",
        },
        "date": {
            "gregorian": {"date": "10-12-2026"},
            "hijri": {"day": "19", "month": {"en": "Jumādá al-ākhirah", "ar": "جُمادى الآخرة"}, "year": "1448"},
        },
        "meta": {"method": {"name": "Umm Al-Qura University, Makkah"}},
    },
}

FX = {
    "result": "success",
    "base_code": "SAR",
    "time_last_update_utc": "Thu, 10 Dec 2026 00:02:31 +0000",
    "rates": {"SAR": 1, "AED": 0.9793, "USD": 0.2667, "EUR": 0.2451},
}

HOSTS = {
    "geocoding-api.open-meteo.com": "geocoding",
    "api.open-meteo.com": "weather",
    "api.aladhan.com": "prayer_times",
    "open.er-api.com": "currency",
}


class FakeUpstream:
    def __init__(self):
        self.calls: Counter[str] = Counter()
        self.requests: list[httpx.Request] = []
        # source -> "500" | "timeout" | "garbage" | "flaky" (fails once, then works)
        self.failures: dict[str, str] = {}
        self.delay: dict[str, float] = {}

    async def __call__(self, request: httpx.Request) -> httpx.Response:
        source = HOSTS[request.url.host]
        self.calls[source] += 1
        self.requests.append(request)

        if delay := self.delay.get(source):
            await asyncio.sleep(delay)

        mode = self.failures.get(source)
        if mode == "500":
            return httpx.Response(500, json={"error": "boom"})
        if mode == "timeout":
            await asyncio.sleep(10)
        if mode == "garbage":
            return httpx.Response(200, json={"unexpected": True})
        if mode == "flaky" and self.calls[source] == 1:
            return httpx.Response(503)

        if source == "geocoding":
            hit = GEO.get(request.url.params["name"].casefold())
            return httpx.Response(200, json={"results": [hit]} if hit else {"generationtime_ms": 0.1})
        if source == "weather":
            return httpx.Response(200, json=WEATHER)
        if source == "prayer_times":
            return httpx.Response(200, json=PRAYER)
        return httpx.Response(200, json=FX)


@pytest.fixture
def upstream() -> FakeUpstream:
    return FakeUpstream()


@pytest.fixture
def make_client(upstream, tmp_path):
    """Build a TestClient; keyword arguments override settings for one test."""
    clients = []

    def _make(**overrides) -> TestClient:
        values = {
            "api_keys": f"tester:{API_KEY},other:other-key",
            "database_path": str(tmp_path / "test.db"),
            "upstream_timeout_seconds": 0.5,
            "upstream_retries": 0,
            **overrides,
        }
        app = create_app(Settings(_env_file=None, **values), transport=httpx.MockTransport(upstream))
        client = TestClient(app)
        client.__enter__()  # runs the lifespan (startup)
        clients.append(client)
        return client

    yield _make
    for c in clients:
        c.__exit__(None, None, None)


@pytest.fixture
def client(make_client) -> TestClient:
    return make_client()
