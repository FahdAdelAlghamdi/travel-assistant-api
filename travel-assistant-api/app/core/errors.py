"""Domain errors and the handlers that turn them into consistent JSON responses."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base error: every subclass maps to one HTTP status and a stable error code."""

    status_code = 500
    code = "internal_error"

    def __init__(self, message: str, *, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.message = message
        self.headers = headers


class CityNotFoundError(AppError):
    status_code = 404
    code = "city_not_found"


class UpstreamError(AppError):
    """An external API failed (timeout, network error, bad status or bad payload)."""

    status_code = 503
    code = "upstream_unavailable"

    def __init__(self, service: str, reason: str):
        super().__init__(f"{service} is unavailable: {reason}")
        self.service = service
        self.reason = reason


class UnsupportedCurrencyError(AppError):
    status_code = 422
    code = "unsupported_currency"


class AuthError(AppError):
    status_code = 401
    code = "invalid_api_key"


class RateLimitError(AppError):
    status_code = 429
    code = "rate_limit_exceeded"


def _body(request: Request, code: str, message: str, details=None) -> dict:
    error = {"code": code, "message": message, "request_id": getattr(request.state, "request_id", None)}
    if details is not None:
        error["details"] = details
    return {"error": error}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError):
        return JSONResponse(
            status_code=exc.status_code,
            content=_body(request, exc.code, exc.message),
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_error(request: Request, exc: RequestValidationError):
        details = [{"field": ".".join(map(str, e["loc"][1:])), "message": e["msg"]} for e in exc.errors()]
        return JSONResponse(
            status_code=422,
            content=_body(request, "validation_error", "Invalid request parameters", details),
        )
