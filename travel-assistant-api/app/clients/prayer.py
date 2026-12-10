"""Aladhan: coordinates + date -> prayer times.

We query by coordinates (not by city name) so the result matches the exact
place the geocoder found, and we ask for *today in the city's timezone*,
which may differ from today on the server.

Raw response (shortened):
    {"code": 200, "data": {
        "timings": {"Fajr": "05:31", "Sunrise": "06:50", "Dhuhr": "12:16", ...},
        "date": {"gregorian": {"date": "10-12-2026"},
                 "hijri": {"day": "19", "month": {"en": "Jumādá al-ākhirah"}, "year": "1448"}},
        "meta": {"method": {"name": "Umm Al-Qura University, Makkah"}}}}
"""

from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.clients.base import HttpClient
from app.config import Settings
from app.core.errors import UpstreamError
from app.schemas import Location, PrayerTimes

SERVICE = "prayer_times"
PRAYERS = ("Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha")


def local_now(timezone: str) -> datetime:
    try:
        return datetime.now(ZoneInfo(timezone))
    except (ZoneInfoNotFoundError, ValueError):
        return datetime.now(ZoneInfo("UTC"))


def _clean_time(value: str) -> str:
    # Aladhan sometimes appends the offset, e.g. "05:31 (+04)". Keep "05:31".
    return value.split(" ")[0]


class PrayerClient:
    def __init__(self, http: HttpClient, settings: Settings):
        self._http = http
        self._url = settings.prayer_url
        self._method = settings.prayer_method

    async def today(self, location: Location) -> PrayerTimes:
        date = local_now(location.timezone).strftime("%d-%m-%Y")
        data = await self._http.get_json(
            SERVICE,
            f"{self._url}/{date}",
            {
                "latitude": location.latitude,
                "longitude": location.longitude,
                "method": self._method,
                "timezonestring": location.timezone,
            },
        )
        try:
            payload = data["data"]
            timings = payload["timings"]
            hijri = payload["date"]["hijri"]
            month_ar = hijri["month"].get("ar")
            return PrayerTimes(
                **{name: _clean_time(timings[name]) for name in PRAYERS},
                date=payload["date"]["gregorian"]["date"],
                hijri_date=f"{hijri['day']} {hijri['month']['en']} {hijri['year']}",
                hijri_date_ar=f"{hijri['day']} {month_ar} {hijri['year']}" if month_ar else None,
                method=payload.get("meta", {}).get("method", {}).get("name", str(self._method)),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise UpstreamError(SERVICE, "unexpected response format") from exc
