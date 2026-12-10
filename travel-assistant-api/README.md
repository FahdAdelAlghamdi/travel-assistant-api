# Travel Assistant API

Type a city name and get its **current weather**, **today's prayer times** and the **exchange rate** to the local currency in **one API call**.

It ships with a **bilingual (Arabic / English) website** at `/` and a documented REST API at `/docs`.

Behind that single endpoint the service integrates **4 external APIs**, each with its own JSON format, and turns them into one consistent response. It is built to keep working when one of them is slow or down.

```
GET /v1/trip-info?city=Dubai
```

```json
{
  "city": "Dubai",
  "country": "United Arab Emirates",
  "country_code": "AE",
  "coordinates": { "lat": 25.07725, "lon": 55.30927 },
  "timezone": "Asia/Dubai",
  "weather": { "temp_c": 23.0, "feels_like_c": 21.5, "humidity_pct": 60.0, "wind_kmh": 21.3,
               "condition": "Clear sky", "is_day": false, "observed_at": "2026-12-10T02:30" },
  "prayer_times": { "Fajr": "05:29", "Sunrise": "06:53", "Dhuhr": "12:11", "Asr": "15:10",
                    "Maghrib": "17:30", "Isha": "19:00", "date": "10-12-2026",
                    "hijri_date": "1 Rajab 1448", "method": "Umm Al-Qura University, Makkah" },
  "currency": { "base": "SAR", "code": "AED", "rate": 0.979333, "updated_at": "Wed, 09 Dec 2026 00:02:32 +0000" },
  "unavailable": [],
  "local_time": "2026-12-10T02:33:26+04:00",
  "cached": false,
  "meta": {
    "request_id": "7afaa8ccb1a048a5",
    "duration_ms": 863.1,
    "sources_ms": { "geocoding": 448.8, "weather": 414.2, "prayer_times": 404.4, "currency": 306.2 }
  }
}
```

The response above is real output from the live APIs. Note in `meta.sources_ms` that the three parallel calls took ~300–414 ms each, yet the whole request took 863 ms (geocoding + the slowest parallel call), not the ~1.6 s it would take sequentially.

## The website

Open http://127.0.0.1:8000 after starting the server.

- **Arabic and English**, full right-to-left layout, city and country names returned in the chosen language
- **Live local clock** of the city, Gregorian and Hijri dates
- **Next prayer with a live countdown** and a day timeline showing where "now" is between the prayers
- **Currency converter** with swap and quick amounts
- **Animated weather illustration**; the page's ambient light changes with the city's weather and day/night
- **Behind the scenes** panel: a waterfall chart of the real upstream timings that shows the sequential geocoding step, the three parallel calls, the time saved by running them in parallel, and cache hits
- Shareable URLs (`/?city=Tokyo&base=USD`), recent searches, keyboard shortcut `/`, responsive down to small phones, respects reduced-motion settings

The browser cannot keep an API key secret, so the website calls `/web/trip-info`, which needs no key and is **rate-limited per IP** instead (30/min by default). API clients keep using `/v1/trip-info` with their key and their own quota.

## Features

| Area | What it does |
|---|---|
| **Integration** | 4 external APIs, 4 different JSON formats, normalised into one Pydantic model |
| **Sequential + parallel calls** | Geocoding first (everything depends on it), then weather, prayer times and currency concurrently with `asyncio.gather` |
| **Resilience** | Per-call timeout, retry with exponential backoff on transient errors (5xx, 429, network), graceful degradation: a failed source goes into `unavailable` and the rest is still returned |
| **Caching** | In-memory TTL + LRU cache at three levels: full answer (10 min), coordinates (24 h), exchange-rate table (1 h, shared by every city). **Request coalescing**: 50 simultaneous requests for the same city make one upstream call. Partial answers are cached for only 30 s so a recovered API is picked up quickly |
| **Security** | API key in `X-API-Key` header, constant-time comparison, keys mapped to client names so keys never appear in logs |
| **Rate limiting** | Sliding window per client (default 20/min), `X-RateLimit-*` headers and `Retry-After` on 429 |
| **Observability** | Request ID (`X-Request-ID`, propagated if the caller sends one), response time header, structured logs, SQLite request log, `/v1/stats` endpoint |
| **Errors** | One consistent error shape: `{"error": {"code", "message", "request_id"}}` |
| **Docs** | Swagger UI at `/docs` with an *Authorize* button, ReDoc at `/redoc` |
| **Quality** | 44 tests (offline, using a fake upstream), Ruff lint/format, GitHub Actions CI, multi-stage Docker image running as non-root |

## Architecture

```
                         ┌──────────────────────────────────────────────┐
  GET /v1/trip-info ───► │ middleware: request id · timing · SQLite log │
                         │ deps: API key ─► rate limit                  │
                         └──────────────────┬───────────────────────────┘
                                            ▼
                                ┌─────────────────────┐   hit
                                │  cache (10 min)     │ ───────► response
                                └─────────┬───────────┘
                                          ▼ miss
                               ┌─────────────────────┐
                    step 1     │ Geocoding (Open-Meteo)│  lat, lon, timezone, country
                  (sequential) └─────────┬───────────┘
                                         ▼
               ┌─────────────────────────┼──────────────────────────┐
     step 2    ▼                         ▼                          ▼
  (parallel) Weather (Open-Meteo)   Prayer times (Aladhan)   Exchange rate (open.er-api)
               └──────── each with timeout + retry; failures → "unavailable" ───────┘
                                         ▼
                                 unified TripInfo
```

```
app/
├── main.py              # app factory, lifespan (startup/shutdown), middleware
├── config.py            # settings from environment / .env
├── schemas.py           # unified Pydantic response models
├── clients/             # one file per external API: call it, translate its JSON
│   ├── base.py          #   shared HTTP client: retry, backoff, error mapping
│   ├── geocoding.py
│   ├── weather.py
│   ├── prayer.py
│   └── currency.py
├── services/
│   └── trip_service.py  # orchestration: sequential → parallel, timeouts, caching
├── core/
│   ├── cache.py         # TTL + LRU cache with request coalescing
│   ├── rate_limit.py    # sliding-window limiter
│   ├── security.py      # API key + rate-limit dependencies
│   ├── database.py      # SQLite request log + stats queries
│   ├── countries.py     # country → currency table
│   └── errors.py        # error types + JSON error handlers
├── routers/
│   ├── trip.py          # /v1/trip-info, /v1/stats
│   ├── web.py           # website page + /web/trip-info (limited per IP)
│   └── health.py        # /health
└── static/              # the website: index.html, styles.css, app.js (no build step)
tests/                   # 44 tests, no network needed
```

## Running it

**Requirements:** Python 3.11+

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env        # then edit API_KEYS
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 for the website, or http://127.0.0.1:8000/docs, click **Authorize**, enter your key, and try `/v1/trip-info`.

```bash
curl -H "X-API-Key: demo-key-change-me" "http://127.0.0.1:8000/v1/trip-info?city=Istanbul"
curl -H "X-API-Key: demo-key-change-me" "http://127.0.0.1:8000/v1/trip-info?city=Paris&base=USD"
curl -H "X-API-Key: demo-key-change-me" "http://127.0.0.1:8000/v1/stats"
```

**With Docker:**

```bash
docker compose up --build
```

**Tests and lint:**

```bash
pytest
ruff check . && ruff format --check .
```

## Deploying

The repository is ready for [Render](https://render.com)'s free tier: `render.yaml` describes the service, and Render builds the `Dockerfile`, generates a random `API_KEYS` secret and redeploys on every push. Dashboard → **New → Blueprint** → select the repository → **Apply**.

The container reads the port from `$PORT` and trusts `X-Forwarded-For` from the platform's proxy, so the per-IP limit sees real visitor addresses. Step-by-step guide in Arabic: [docs/DEPLOY_AR.md](docs/DEPLOY_AR.md).

## Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/v1/trip-info?city=&base=&lang=` | API key, rate limited | The unified answer. `base` defaults to `SAR`, `lang` is `en` or `ar` |
| GET | `/web/trip-info?city=&base=&lang=` | none, limited per IP | Same answer, used by the website |
| GET | `/` | none | The website |
| GET | `/v1/stats` | API key | Totals, status codes, cache hit rate, average latency, top cities, failing sources |
| GET | `/health` | none | Liveness check for load balancers / Docker |

| Status | `error.code` | When |
|---|---|---|
| 401 | `invalid_api_key` | Missing or wrong `X-API-Key` |
| 404 | `city_not_found` | Geocoder found nothing |
| 422 | `validation_error` / `unsupported_currency` | Bad parameters |
| 429 | `rate_limit_exceeded` | Over the limit; see `Retry-After` |
| 503 | `upstream_unavailable` | Geocoding is down (nothing can be built without coordinates) |

## Configuration

All settings come from environment variables (or `.env`), see [.env.example](.env.example).

| Variable | Default | Meaning |
|---|---|---|
| `API_KEYS` | `demo:demo-key-change-me` | `name:key` pairs, comma-separated |
| `RATE_LIMIT_REQUESTS` / `RATE_LIMIT_WINDOW_SECONDS` | `20` / `60` | Rate limit per client |
| `WEB_RATE_LIMIT_REQUESTS` | `30` | Website requests per IP per window |
| `TRIP_CACHE_TTL_SECONDS` | `600` | Cache lifetime of a complete answer |
| `UPSTREAM_TIMEOUT_SECONDS` | `3` | Time budget per external source |
| `UPSTREAM_RETRIES` | `1` | Retries on transient upstream errors |
| `BASE_CURRENCY` | `SAR` | Default currency to convert from |
| `PRAYER_METHOD` | `4` | Aladhan calculation method (4 = Umm Al-Qura) |
| `DATABASE_PATH` | `data/requests.db` | SQLite file |

## Design decisions

- **Why a static country → currency table instead of another API?** It almost never changes; another call would add latency and a fifth point of failure.
- **Why query prayer times by coordinates and the city's local date?** The geocoder already resolved the exact place, and "today" in Tokyo is not "today" on a server in Riyadh.
- **Why does geocoding failure return 503 while other failures return 200?** Without coordinates nothing can be built, but without the weather the rest is still useful.
- **Why in-memory cache and rate limiter?** One instance is enough for this project. Both sit behind small interfaces; with several instances they would move to Redis without touching the endpoint code.
- **Why SQLite through `asyncio.to_thread`?** `sqlite3` is blocking; running it in a thread keeps the event loop free.

## Data sources

All free and keyless: [Open-Meteo Geocoding](https://open-meteo.com/en/docs/geocoding-api), [Open-Meteo Forecast](https://open-meteo.com/en/docs), [Aladhan](https://aladhan.com/prayer-times-api), [ExchangeRate-API open access](https://www.exchangerate-api.com/docs/free).
