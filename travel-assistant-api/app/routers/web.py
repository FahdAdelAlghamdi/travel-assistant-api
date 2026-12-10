"""The public website.

The browser cannot hold a secret API key (anyone could read it from the page
source), so the website gets its own endpoint without a key. To protect it,
it is rate-limited per IP address instead of per API key.
"""

from pathlib import Path

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import FileResponse

from app.core.errors import RateLimitError
from app.routers.trip import (
    ERROR_RESPONSES,
    BaseParam,
    CityParam,
    LangParam,
    build_trip_response,
    get_trip_service,
)
from app.schemas import TripResponse
from app.services.trip_service import TripService

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

router = APIRouter()


async def enforce_ip_rate_limit(request: Request, response: Response) -> str:
    ip = request.client.host if request.client else "unknown"
    limiter = request.app.state.web_rate_limiter
    result = limiter.hit(ip)
    if not result.allowed:
        raise RateLimitError(
            f"Too many requests. Please wait {result.headers()['Retry-After']} seconds.", headers=result.headers()
        )
    response.headers.update(result.headers())
    request.state.client = "web"
    return ip


@router.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-cache"})


@router.get(
    "/web/trip-info",
    response_model=TripResponse,
    tags=["Website"],
    responses={k: v for k, v in ERROR_RESPONSES.items() if k != 401},
    summary="Same as /v1/trip-info, for the public website (limited per IP, no key)",
)
async def web_trip_info(
    request: Request,
    response: Response,
    city: CityParam,
    base: BaseParam = None,
    lang: LangParam = "en",
    _: str = Depends(enforce_ip_rate_limit),
    service: TripService = Depends(get_trip_service),
) -> TripResponse:
    return await build_trip_response(request, response, service, city, base, lang)
