"""Application factory.

`create_app()` builds a fresh app. Tests call it with their own settings and a
fake HTTP transport, so they never touch the real internet.
Run locally with:  uvicorn app.main:app --reload
"""

import logging
import time
import uuid
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles

from app.clients.base import HttpClient
from app.config import Settings, get_settings
from app.core.cache import TTLCache
from app.core.database import RequestLog
from app.core.errors import register_error_handlers
from app.core.rate_limit import SlidingWindowRateLimiter
from app.routers import health, trip, web
from app.services.trip_service import TripService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(name)s: %(message)s")
logger = logging.getLogger("travel_api")


def create_app(settings: Settings | None = None, transport: httpx.AsyncBaseTransport | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Startup: one shared HTTP client (connection pooling) for every upstream call.
        http = httpx.AsyncClient(
            transport=transport,
            timeout=settings.upstream_timeout_seconds,
            headers={"User-Agent": f"travel-assistant-api/{settings.app_version}"},
            limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
        )
        cache = TTLCache(max_entries=settings.cache_max_entries)
        request_log = RequestLog(settings.database_path)
        await request_log.init()

        app.state.settings = settings
        app.state.started_at = time.monotonic()
        app.state.api_keys = settings.api_key_map
        app.state.cache = cache
        app.state.request_log = request_log
        app.state.rate_limiter = SlidingWindowRateLimiter(
            settings.rate_limit_requests, settings.rate_limit_window_seconds
        )
        app.state.web_rate_limiter = SlidingWindowRateLimiter(
            settings.web_rate_limit_requests, settings.rate_limit_window_seconds
        )
        app.state.trip_service = TripService(settings, HttpClient(http, retries=settings.upstream_retries), cache)
        logger.info("%s v%s started (%s)", settings.app_name, settings.app_version, settings.environment)
        yield
        # Shutdown: close pooled connections cleanly.
        await http.aclose()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Type a city, get its **current weather**, **today's prayer times** and the "
            "**exchange rate** from SAR to the local currency, in one call.\n\n"
            "Click **Authorize** and enter your API key (default for local runs: `demo-key-change-me`).\n\n"
            "The website lives at [/](/)."
        ),
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        """Attach a request id, time the request and write it to the SQLite log."""
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:16]
        request.state.request_id = request_id
        started = time.perf_counter()

        response = await call_next(request)

        duration_ms = round((time.perf_counter() - started) * 1000, 1)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time-ms"] = str(duration_ms)

        if request.url.path.startswith(("/v1/", "/web/")):
            state = request.state
            await request.app.state.request_log.record(
                request_id=request_id,
                client=getattr(state, "client", None),
                method=request.method,
                path=request.url.path,
                city=getattr(state, "city", None),
                status_code=response.status_code,
                duration_ms=duration_ms,
                cached=getattr(state, "cached", False),
                unavailable=",".join(getattr(state, "unavailable", [])),
                client_ip=request.client.host if request.client else None,
            )
        logger.info(
            "%s %s -> %d in %.1fms [%s]",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
            request_id,
        )
        return response

    register_error_handlers(app)
    app.include_router(trip.router)
    app.include_router(health.router)
    app.include_router(web.router)
    app.mount("/static", StaticFiles(directory=web.STATIC_DIR), name="static")
    return app


app = create_app()
