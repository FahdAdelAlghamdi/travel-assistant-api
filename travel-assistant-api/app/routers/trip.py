import time
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Request, Response

from app.clients.prayer import local_now
from app.core.countries import SUPPORTED_CURRENCIES
from app.core.errors import UnsupportedCurrencyError
from app.core.security import enforce_rate_limit, require_api_key
from app.schemas import Meta, StatsResponse, TripResponse
from app.services.trip_service import TripService

router = APIRouter(prefix="/v1")

ERROR_RESPONSES = {
    401: {"description": "Missing or invalid API key"},
    404: {"description": "City not found"},
    422: {"description": "Invalid parameters or unsupported currency"},
    429: {"description": "Rate limit exceeded (see Retry-After header)"},
    503: {"description": "Geocoding is unavailable, so no answer can be built"},
}

# Query parameters shared by the API endpoint and the website endpoint.
CityParam = Annotated[str, Query(min_length=2, max_length=100, description="City name", examples=["Dubai"])]
BaseParam = Annotated[
    str | None,
    Query(pattern=r"^[A-Za-z]{3}$", description="Currency to convert from (default SAR)", examples=["SAR"]),
]
LangParam = Annotated[Literal["en", "ar"], Query(description="Language of city and country names")]


def get_trip_service(request: Request) -> TripService:
    return request.app.state.trip_service


async def build_trip_response(
    request: Request, response: Response, service: TripService, city: str, base: str | None, lang: str
) -> TripResponse:
    """Shared by /v1/trip-info (API key) and /web/trip-info (public website)."""
    started = time.perf_counter()
    base_code = (base or request.app.state.settings.base_currency).upper()
    if base_code not in SUPPORTED_CURRENCIES:
        raise UnsupportedCurrencyError(f"Currency '{base_code}' is not supported")

    info, cached, timings = await service.get_trip_info(city, base_code, lang)

    # Read by the logging middleware.
    request.state.city = info.city
    request.state.cached = cached
    request.state.unavailable = [u.source for u in info.unavailable]

    response.headers["X-Cache"] = "HIT" if cached else "MISS"
    return TripResponse(
        **info.model_dump(),
        local_time=local_now(info.timezone).isoformat(timespec="seconds"),
        cached=cached,
        meta=Meta(
            request_id=request.state.request_id,
            duration_ms=round((time.perf_counter() - started) * 1000, 1),
            sources_ms={} if cached else timings,
        ),
    )


@router.get(
    "/trip-info",
    response_model=TripResponse,
    tags=["Travel"],
    responses=ERROR_RESPONSES,
    summary="Weather, prayer times and exchange rate for a city",
)
async def trip_info(
    request: Request,
    response: Response,
    city: CityParam,
    base: BaseParam = None,
    lang: LangParam = "en",
    client: str = Depends(enforce_rate_limit),
    service: TripService = Depends(get_trip_service),
) -> TripResponse:
    """
    Looks up the city, then fetches **in parallel**:

    * current weather (Open-Meteo)
    * today's prayer times (Aladhan, Umm Al-Qura method by default)
    * the exchange rate from `base` to the city's local currency (open.er-api.com)

    If one source fails, the others are still returned and the failed one is
    listed in `unavailable`. Results are cached for 10 minutes.
    Accepts city names in English or Arabic; `lang=ar` returns Arabic names.
    """
    return await build_trip_response(request, response, service, city, base, lang)


@router.get("/stats", response_model=StatsResponse, tags=["Monitoring"], summary="Usage statistics")
async def stats(request: Request, _: str = Depends(require_api_key)) -> StatsResponse:
    """Aggregated numbers from the SQLite request log plus live cache counters."""
    data = await request.app.state.request_log.stats()
    return StatsResponse(**data, cache=request.app.state.cache.stats())
