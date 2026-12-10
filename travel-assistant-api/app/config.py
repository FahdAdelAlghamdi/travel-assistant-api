"""Application settings, loaded from environment variables or a .env file."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Travel Assistant API"
    app_version: str = "1.0.0"
    environment: str = "development"

    # --- Security ---------------------------------------------------------
    # Format: "client_name:secret_key,other_client:other_key"
    # The client name (never the key) is what appears in logs and stats.
    api_keys: str = "demo:demo-key-change-me"

    # --- Rate limiting ----------------------------------------------------
    rate_limit_requests: int = Field(default=20, ge=1)
    rate_limit_window_seconds: int = Field(default=60, ge=1)
    # The public website has no API key, so it is limited per IP address instead.
    web_rate_limit_requests: int = Field(default=30, ge=1)

    # --- Caching ----------------------------------------------------------
    trip_cache_ttl_seconds: int = 600  # full response: 10 minutes
    partial_cache_ttl_seconds: int = 30  # response with a failed source
    geocode_cache_ttl_seconds: int = 86_400  # coordinates rarely change
    fx_cache_ttl_seconds: int = 3_600  # exchange rates refresh hourly
    cache_max_entries: int = 1_000

    # --- Upstream APIs ----------------------------------------------------
    upstream_timeout_seconds: float = Field(default=3.0, gt=0)
    upstream_retries: int = Field(default=1, ge=0)
    geocoding_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    weather_url: str = "https://api.open-meteo.com/v1/forecast"
    prayer_url: str = "https://api.aladhan.com/v1/timings"
    fx_url: str = "https://open.er-api.com/v6/latest"

    # --- Domain defaults ----------------------------------------------------
    base_currency: str = "SAR"
    # Aladhan calculation method. 4 = Umm Al-Qura University, Makkah.
    prayer_method: int = 4

    # --- Storage ----------------------------------------------------------
    database_path: str = "data/requests.db"

    @field_validator("base_currency")
    @classmethod
    def _upper(cls, v: str) -> str:
        return v.strip().upper()

    @property
    def api_key_map(self) -> dict[str, str]:
        """Return {secret_key: client_name}.

        An entry without a name (just "secret") belongs to a client called "default".
        That is what a hosting platform produces when it generates a random key.
        """
        mapping: dict[str, str] = {}
        for pair in self.api_keys.split(","):
            pair = pair.strip()
            if not pair:
                continue
            name, sep, key = pair.partition(":")
            if not sep:
                name, key = "default", name
            if not key.strip() or not name.strip():
                raise ValueError(f"Invalid API_KEYS entry: {pair!r} (expected name:key or key)")
            mapping[key.strip()] = name.strip()
        return mapping


@lru_cache
def get_settings() -> Settings:
    return Settings()
