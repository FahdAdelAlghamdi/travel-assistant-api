"""The public website: static page, key-less endpoint limited per IP, Arabic support."""

from tests.conftest import HEADERS


def test_homepage_is_served(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "/static/app.js" in r.text


def test_static_assets_are_served(client):
    for path in ("/static/app.js", "/static/styles.css", "/static/favicon.svg"):
        assert client.get(path).status_code == 200, path


def test_web_endpoint_needs_no_api_key(client):
    r = client.get("/web/trip-info", params={"city": "Dubai"})
    assert r.status_code == 200
    assert r.json()["city"] == "Dubai"


def test_web_endpoint_is_limited_per_ip(make_client):
    client = make_client(web_rate_limit_requests=2)
    statuses = [client.get("/web/trip-info", params={"city": "Dubai"}).status_code for _ in range(3)]
    assert statuses == [200, 200, 429]
    # API-key clients have their own, separate quota.
    assert client.get("/v1/trip-info", params={"city": "Dubai"}, headers=HEADERS).status_code == 200


def test_web_requests_are_logged_as_web_client(client):
    client.get("/web/trip-info", params={"city": "Dubai"})
    stats = client.get("/v1/stats", headers=HEADERS).json()
    assert stats["total_requests"] == 1
    assert stats["top_cities"] == [{"city": "Dubai", "requests": 1}]


def test_language_is_forwarded_to_geocoding(client, upstream):
    client.get("/web/trip-info", params={"city": "Dubai", "lang": "ar"})
    geo = [r for r in upstream.requests if r.url.host == "geocoding-api.open-meteo.com"]
    assert geo[0].url.params["language"] == "ar"


def test_each_language_has_its_own_cache_entry(client, upstream):
    client.get("/web/trip-info", params={"city": "Dubai", "lang": "en"})
    r = client.get("/web/trip-info", params={"city": "Dubai", "lang": "ar"})
    assert r.json()["cached"] is False
    assert upstream.calls["geocoding"] == 2


def test_invalid_language_is_rejected(client):
    r = client.get("/web/trip-info", params={"city": "Dubai", "lang": "fr"})
    assert r.status_code == 422


def test_arabic_hijri_date_and_weather_code(client):
    body = client.get("/web/trip-info", params={"city": "Dubai"}).json()
    assert body["prayer_times"]["hijri_date_ar"] == "19 جُمادى الآخرة 1448"
    assert body["weather"]["code"] == 0
