import time

from fastapi import APIRouter, Request

from app.schemas import HealthResponse

router = APIRouter(tags=["Monitoring"])


@router.get("/health", response_model=HealthResponse, summary="Liveness check (no API key needed)")
async def health(request: Request) -> HealthResponse:
    state = request.app.state
    return HealthResponse(
        status="ok",
        version=state.settings.app_version,
        uptime_seconds=round(time.monotonic() - state.started_at, 1),
    )
