"""Open-Meteo Geocoding: city name -> coordinates, country and timezone.

Raw response (shortened):
    {"results": [{"name": "Dubai", "latitude": 25.07, "longitude": 55.30,
                  "country_code": "AE", "country": "United Arab Emirates",
                  "timezone": "Asia/Dubai", ...}]}
"""

from app.clients.base import HttpClient
from app.config import Settings
from app.core.errors import CityNotFoundError, UpstreamError
from app.schemas import Location

SERVICE = "geocoding"


class GeocodingClient:
    def __init__(self, http: HttpClient, settings: Settings):
        self._http = http
        self._url = settings.geocoding_url

    async def search(self, city: str, lang: str = "en") -> Location:
        """`lang` controls the language of the returned city and country names."""
        data = await self._http.get_json(
            SERVICE, self._url, {"name": city, "count": 1, "language": lang, "format": "json"}
        )
        results = data.get("results") if isinstance(data, dict) else None
        if not results:
            raise CityNotFoundError(f"City '{city}' was not found")

        top = results[0]
        try:
            return Location(
                name=top["name"],
                country=top.get("country"),
                country_code=(top.get("country_code") or "").upper() or None,
                latitude=float(top["latitude"]),
                longitude=float(top["longitude"]),
                timezone=top.get("timezone") or "UTC",
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise UpstreamError(SERVICE, "unexpected response format") from exc
