import time

from tests.conftest import HEADERS


def get_trip(client, city="Dubai", **params):
    return client.get("/v1/trip-info", params={"city": city, **params}, headers=HEADERS)


# --- happy path ---------------------------------------------------------------


def test_returns_unified_response(client):
    r = get_trip(client)
    assert r.status_code == 200
    body = r.json()

    assert body["city"] == "Dubai"
    assert body["country_code"] == "AE"
    assert body["timezone"] == "Asia/Dubai"
    assert body["coordinates"] == {"lat": 25.07725, "lon": 55.30927}
    assert body["weather"]["temp_c"] == 27.4
    assert body["weather"]["condition"] == "Clear sky"
    assert body["prayer_times"]["Fajr"] == "05:31"
    assert body["prayer_times"]["Maghrib"] == "17:36"  # "(+04)" suffix stripped
    assert body["prayer_times"]["hijri_date"] == "19 Jumādá al-ākhirah 1448"
    assert body["currency"] == {
        "base": "SAR",
        "code": "AED",
        "rate": 0.9793,
        "updated_at": "Thu, 10 Dec 2026 00:02:31 +0000",
    }
    assert body["unavailable"] == []
    assert body["cached"] is False
    assert body["local_time"].endswith("+04:00")
    assert set(body["meta"]["sources_ms"]) == {"geocoding", "weather", "prayer_times", "currency"}


def test_response_headers(client):
    r = get_trip(client)
    assert r.headers["X-Cache"] == "MISS"
    assert r.headers["X-RateLimit-Limit"] == "20"
    assert r.headers["X-RateLimit-Remaining"] == "19"
    assert len(r.headers["X-Request-ID"]) == 16
    assert r.json()["meta"]["request_id"] == r.headers["X-Request-ID"]


def test_request_id_is_propagated(client):
    r = client.get("/v1/trip-info", params={"city": "Dubai"}, headers={**HEADERS, "X-Request-ID": "abc-123"})
    assert r.headers["X-Request-ID"] == "abc-123"
    assert r.json()["meta"]["request_id"] == "abc-123"


def test_saudi_city_rate_is_one(client):
    body = get_trip(client, "Riyadh").json()
    assert body["currency"]["code"] == "SAR"
    assert body["currency"]["rate"] == 1.0


# --- parallelism --------------------------------------------------------------


def test_sources_are_called_in_parallel(make_client, upstream):
    client = make_client(upstream_timeout_seconds=2)
    for source in ("weather", "prayer_times", "currency"):
        upstream.delay[source] = 0.3

    started = time.perf_counter()
    r = get_trip(client)
    elapsed = time.perf_counter() - started

    assert r.status_code == 200 and r.json()["unavailable"] == []
    # Sequential would take >= 0.9s; parallel takes about 0.3s.
    assert elapsed < 0.75, f"took {elapsed:.2f}s, calls are not parallel"


# --- caching ------------------------------------------------------------------


def test_second_request_is_served_from_cache(client, upstream):
    get_trip(client, "Dubai")
    r = get_trip(client, "  dUBAI ")  # same city, different spelling of whitespace/case

    assert r.json()["cached"] is True
    assert r.headers["X-Cache"] == "HIT"
    assert r.json()["meta"]["sources_ms"] == {}
    assert upstream.calls == {"geocoding": 1, "weather": 1, "prayer_times": 1, "currency": 1}


def test_exchange_rates_are_shared_between_cities(client, upstream):
    get_trip(client, "Dubai")
    get_trip(client, "Riyadh")
    assert upstream.calls["currency"] == 1  # one SAR rate table serves both cities
    assert upstream.calls["weather"] == 2


def test_different_base_currency_is_a_different_cache_entry(client, upstream):
    get_trip(client, "Dubai")
    r = get_trip(client, "Dubai", base="usd")
    assert r.json()["cached"] is False
    assert r.json()["currency"]["base"] == "USD"


# --- partial failures ---------------------------------------------------------


def test_one_failed_source_does_not_break_the_response(client, upstream):
    upstream.failures["weather"] = "500"
    r = get_trip(client)

    assert r.status_code == 200
    body = r.json()
    assert body["weather"] is None
    assert body["unavailable"] == [{"source": "weather", "reason": "HTTP 500"}]
    assert body["prayer_times"] is not None
    assert body["currency"] is not None


def test_slow_source_times_out(client, upstream):
    upstream.failures["prayer_times"] = "timeout"
    started = time.perf_counter()
    body = get_trip(client).json()

    assert time.perf_counter() - started < 2
    assert body["prayer_times"] is None
    assert body["unavailable"] == [{"source": "prayer_times", "reason": "timeout"}]
    assert body["weather"] is not None


def test_unexpected_payload_is_reported(client, upstream):
    upstream.failures["currency"] = "garbage"
    body = get_trip(client).json()
    assert body["currency"] is None
    assert body["unavailable"][0]["source"] == "currency"


def test_all_three_sources_down(client, upstream):
    for source in ("weather", "prayer_times", "currency"):
        upstream.failures[source] = "500"
    r = get_trip(client)
    assert r.status_code == 200
    assert {u["source"] for u in r.json()["unavailable"]} == {"weather", "prayer_times", "currency"}


def test_transient_error_is_retried(make_client, upstream):
    client = make_client(upstream_retries=1)
    upstream.failures["weather"] = "flaky"
    body = get_trip(client).json()
    assert body["weather"] is not None
    assert upstream.calls["weather"] == 2


def test_partial_result_is_not_cached_for_long(make_client, upstream):
    client = make_client(partial_cache_ttl_seconds=0)
    upstream.failures["weather"] = "500"
    get_trip(client)

    upstream.failures.clear()  # weather recovers
    body = get_trip(client).json()
    assert body["cached"] is False
    assert body["weather"] is not None


# --- errors -------------------------------------------------------------------


def test_unknown_city_returns_404(client):
    r = get_trip(client, "Atlantisxyz")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "city_not_found"
    assert r.json()["error"]["request_id"] == r.headers["X-Request-ID"]


def test_geocoding_down_returns_503(client, upstream):
    upstream.failures["geocoding"] = "500"
    r = get_trip(client)
    assert r.status_code == 503
    assert r.json()["error"]["code"] == "upstream_unavailable"


def test_geocoding_timeout_returns_503(client, upstream):
    upstream.failures["geocoding"] = "timeout"
    r = get_trip(client)
    assert r.status_code == 503
    assert "timeout" in r.json()["error"]["message"]


def test_city_too_short_is_rejected(client):
    r = get_trip(client, "a")
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"
    assert r.json()["error"]["details"][0]["field"] == "city"


def test_unsupported_base_currency(client):
    r = get_trip(client, base="XYZ")
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "unsupported_currency"
