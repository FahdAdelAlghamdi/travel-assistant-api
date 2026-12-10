"""ExchangeRate-API (open.er-api.com): base currency -> all exchange rates.

Raw response (shortened):
    {"result": "success", "base_code": "SAR",
     "time_last_update_utc": "Thu, 10 Dec 2026 00:02:31 +0000",
     "rates": {"AED": 0.9793, "USD": 0.2667, ...}}
"""

from dataclasses import dataclass

from app.clients.base import HttpClient
from app.config import Settings
from app.core.errors import UpstreamError

SERVICE = "currency"


@dataclass(frozen=True)
class RateTable:
    base: str
    rates: dict[str, float]
    updated_at: str | None


class CurrencyClient:
    def __init__(self, http: HttpClient, settings: Settings):
        self._http = http
        self._url = settings.fx_url

    async def latest(self, base: str) -> RateTable:
        data = await self._http.get_json(SERVICE, f"{self._url}/{base}")
        if not isinstance(data, dict) or data.get("result") != "success":
            reason = data.get("error-type", "unknown error") if isinstance(data, dict) else "unknown error"
            raise UpstreamError(SERVICE, str(reason))
        try:
            rates = {code: float(rate) for code, rate in data["rates"].items()}
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            raise UpstreamError(SERVICE, "unexpected response format") from exc
        return RateTable(base=base, rates=rates, updated_at=data.get("time_last_update_utc"))
