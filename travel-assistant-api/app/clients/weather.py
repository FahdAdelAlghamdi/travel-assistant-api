"""Open-Meteo Forecast: coordinates -> current weather.

Raw response (shortened):
    {"current": {"time": "2026-12-10T14:15", "temperature_2m": 27.4,
                 "apparent_temperature": 28.9, "relative_humidity_2m": 55,
                 "is_day": 1, "weather_code": 0, "wind_speed_10m": 12.1}}
"""

from app.clients.base import HttpClient
from app.config import Settings
from app.core.errors import UpstreamError
from app.schemas import Weather

SERVICE = "weather"

# WMO weather interpretation codes used by Open-Meteo.
WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

CURRENT_FIELDS = "temperature_2m,apparent_temperature,relative_humidity_2m,is_day,weather_code,wind_speed_10m"


class WeatherClient:
    def __init__(self, http: HttpClient, settings: Settings):
        self._http = http
        self._url = settings.weather_url

    async def current(self, lat: float, lon: float) -> Weather:
        data = await self._http.get_json(
            SERVICE,
            self._url,
            {
                "latitude": lat,
                "longitude": lon,
                "current": CURRENT_FIELDS,
                "wind_speed_unit": "kmh",
                "timezone": "auto",
            },
        )
        try:
            cur = data["current"]
            code = cur.get("weather_code")
            is_day = cur.get("is_day")
            return Weather(
                temp_c=cur["temperature_2m"],
                feels_like_c=cur.get("apparent_temperature"),
                humidity_pct=cur.get("relative_humidity_2m"),
                wind_kmh=cur["wind_speed_10m"],
                condition=WMO_CODES.get(code, "Unknown"),
                code=code,
                is_day=None if is_day is None else bool(is_day),
                observed_at=cur.get("time"),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise UpstreamError(SERVICE, "unexpected response format") from exc
