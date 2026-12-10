"""Unified response models.

Every external API returns JSON in its own shape. The clients translate those
shapes into the models below, so the rest of the app (and our users) only ever
see one consistent format.
"""

from pydantic import BaseModel, ConfigDict, Field


class Location(BaseModel):
    name: str
    country: str | None = None
    country_code: str | None = Field(None, description="ISO 3166-1 alpha-2, e.g. AE")
    latitude: float
    longitude: float
    timezone: str = "UTC"


class Coordinates(BaseModel):
    lat: float
    lon: float


class Weather(BaseModel):
    temp_c: float
    feels_like_c: float | None = None
    humidity_pct: float | None = None
    wind_kmh: float
    condition: str
    code: int | None = Field(None, description="WMO weather code")
    is_day: bool | None = None
    observed_at: str | None = Field(None, description="Local time of the observation")


class PrayerTimes(BaseModel):
    # Capitalised field names keep the output identical to the familiar Aladhan names.
    Fajr: str
    Sunrise: str
    Dhuhr: str
    Asr: str
    Maghrib: str
    Isha: str
    date: str = Field(description="Gregorian date, DD-MM-YYYY")
    hijri_date: str = Field(description="Hijri date, e.g. 19 Jumada al-Akhirah 1448")
    hijri_date_ar: str | None = Field(None, description="Hijri date in Arabic")
    method: str


class Currency(BaseModel):
    base: str = Field(description="Currency you convert from, e.g. SAR")
    code: str = Field(description="Local currency of the city, e.g. AED")
    rate: float = Field(description="1 unit of `base` equals `rate` units of `code`")
    updated_at: str | None = None


class UnavailableSource(BaseModel):
    source: str
    reason: str


class TripInfo(BaseModel):
    """The part of the answer that is cached."""

    city: str
    country: str | None = None
    country_code: str | None = None
    coordinates: Coordinates
    timezone: str
    weather: Weather | None = None
    prayer_times: PrayerTimes | None = None
    currency: Currency | None = None
    unavailable: list[UnavailableSource] = Field(default_factory=list)


class Meta(BaseModel):
    request_id: str
    duration_ms: float
    sources_ms: dict[str, float] = Field(
        default_factory=dict, description="Time spent on each upstream call (empty when served from cache)"
    )


class TripResponse(TripInfo):
    local_time: str = Field(description="Current local time in the city (never cached)")
    cached: bool
    meta: Meta

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "city": "Dubai",
                "country": "United Arab Emirates",
                "country_code": "AE",
                "coordinates": {"lat": 25.0772, "lon": 55.3093},
                "timezone": "Asia/Dubai",
                "weather": {
                    "temp_c": 27.4,
                    "feels_like_c": 28.9,
                    "humidity_pct": 55,
                    "wind_kmh": 12.1,
                    "condition": "Clear sky",
                    "code": 0,
                    "is_day": True,
                    "observed_at": "2026-12-10T14:15",
                },
                "prayer_times": {
                    "Fajr": "05:31",
                    "Sunrise": "06:50",
                    "Dhuhr": "12:16",
                    "Asr": "15:14",
                    "Maghrib": "17:36",
                    "Isha": "19:06",
                    "date": "10-12-2026",
                    "hijri_date": "19 Jumādá al-ākhirah 1448",
                    "hijri_date_ar": "19 جُمادى الآخرة 1448",
                    "method": "Umm Al-Qura University, Makkah",
                },
                "currency": {
                    "base": "SAR",
                    "code": "AED",
                    "rate": 0.9793,
                    "updated_at": "Thu, 10 Dec 2026 00:02:31 +0000",
                },
                "unavailable": [],
                "local_time": "2026-12-10T14:20:05+04:00",
                "cached": False,
                "meta": {
                    "request_id": "6f1c2a9e0b5d4c3e",
                    "duration_ms": 412.7,
                    "sources_ms": {"geocoding": 180.2, "weather": 150.4, "prayer_times": 220.9, "currency": 95.1},
                },
            }
        }
    )


class HealthResponse(BaseModel):
    status: str
    version: str
    uptime_seconds: float


class StatsResponse(BaseModel):
    total_requests: int
    requests_last_24h: int
    status_codes: dict[str, int]
    cache_hit_rate: float = Field(description="Share of successful trip requests served from cache")
    avg_duration_ms: float
    top_cities: list[dict]
    source_failures: dict[str, int]
    cache: dict
