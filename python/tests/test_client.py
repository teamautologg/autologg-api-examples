import pytest
import responses

from autologg_api import AutoLoggClient, AutoLoggError, RateLimitError

BASE = "https://api.autologg.com/v2/public/v1"
DOWNLOAD = f"{BASE}/exports/download"
PERIOD = ("2026-11-01", "2026-12-01")


@pytest.fixture
def sleeps():
    return []


@pytest.fixture
def client(sleeps):
    return AutoLoggClient(api_key="al_live_" + "X" * 38, sleep=sleeps.append)


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("AUTOLOGG_API_KEY", raising=False)
    with pytest.raises(ValueError):
        AutoLoggClient()


def test_key_from_environment(monkeypatch):
    monkeypatch.setenv("AUTOLOGG_API_KEY", "al_live_" + "Y" * 38)
    assert AutoLoggClient() is not None


@responses.activate
def test_sends_bearer_header(client):
    responses.add(responses.GET, f"{BASE}/me", json={"user": {"id": 1}})
    client.me()
    assert responses.calls[0].request.headers["Authorization"].startswith("Bearer al_live_")


@responses.activate
def test_retry_on_429_uses_retry_after(client, sleeps):
    responses.add(responses.GET, f"{BASE}/trips", status=429, headers={"Retry-After": "3"},
                  json={"error": {"code": "RATE_LIMITED", "message": "x", "request_id": "r1"}})
    responses.add(responses.GET, f"{BASE}/trips", json={"data": [], "page": 1, "page_size": 1, "total": 0})
    assert client.trips(page_size=1)["total"] == 0
    assert sleeps == [3.0]


@responses.activate
def test_429_exhausted_raises(client, sleeps):
    responses.add(responses.GET, f"{BASE}/me", status=429, headers={"Retry-After": "1"},
                  json={"error": {"code": "RATE_LIMITED", "message": "zu viele", "request_id": "r1"}})
    with pytest.raises(RateLimitError) as exc:
        client.me()
    assert exc.value.code == "RATE_LIMITED"
    assert len(sleeps) == 3


@responses.activate
def test_error_format_is_parsed(client):
    responses.add(responses.GET, f"{BASE}/trips/t1", status=404,
                  json={"error": {"code": "NOT_FOUND", "message": "Fahrt nicht gefunden", "request_id": "r9"}})
    with pytest.raises(AutoLoggError) as exc:
        client.trip("t1")
    assert (exc.value.status, exc.value.code, exc.value.request_id) == (404, "NOT_FOUND", "r9")


@responses.activate
def test_idempotency_key_on_post_only(client):
    responses.add(responses.POST, f"{BASE}/exports", status=202, json={"id": "e1", "status": "pending"})
    responses.add(responses.GET, f"{BASE}/trips/t1", json={"id": "t1"})
    client.create_export("csv", *PERIOD)
    client.trip("t1")
    post, get = (c.request for c in responses.calls)
    assert post.headers["Idempotency-Key"]
    assert "Idempotency-Key" not in get.headers


@responses.activate
def test_idempotency_key_is_reused_on_retry(client):
    responses.add(responses.POST, f"{BASE}/exports", status=429, headers={"Retry-After": "0"},
                  json={"error": {"code": "RATE_LIMITED", "message": "x", "request_id": "r"}})
    responses.add(responses.POST, f"{BASE}/exports", status=202, json={"id": "e1", "status": "pending"})
    client.create_export("csv", *PERIOD, vehicle_ids=[1])
    keys = {c.request.headers["Idempotency-Key"] for c in responses.calls}
    assert len(responses.calls) == 2 and len(keys) == 1
    assert b'"vehicle_ids": [1]' in responses.calls[1].request.body


@responses.activate
def test_iter_trips_follows_pages(client):
    responses.add(responses.GET, f"{BASE}/trips",
                  json={"data": [{"id": "a"}, {"id": "b"}], "page": 1, "page_size": 2, "total": 3})
    responses.add(responses.GET, f"{BASE}/trips",
                  json={"data": [{"id": "c"}], "page": 2, "page_size": 2, "total": 3})
    ids = [t["id"] for t in client.iter_trips(page_size=2, open=True)]
    assert ids == ["a", "b", "c"]
    assert "open=true" in responses.calls[0].request.url
    assert "page=2" in responses.calls[1].request.url


@responses.activate
def test_from_underscore_becomes_from(client):
    responses.add(responses.GET, f"{BASE}/trips", json={"data": [], "page": 1, "page_size": 100, "total": 0})
    list(client.iter_trips(from_="2026-11-01", to="2026-12-01"))
    url = responses.calls[0].request.url
    assert "from=2026-11-01" in url and "to=2026-12-01" in url


@responses.activate
def test_wait_for_export_polls_until_done(client, sleeps):
    responses.add(responses.GET, f"{BASE}/exports/e1", json={"id": "e1", "status": "pending"})
    responses.add(responses.GET, f"{BASE}/exports/e1",
                  json={"id": "e1", "status": "done", "download_url": "https://example.invalid/f"})
    result = client.wait_for_export("e1")
    assert result["status"] == "done" and sleeps == [2.0]


@responses.activate
def test_download_export_direct_csv(client, tmp_path):
    responses.add(responses.GET, DOWNLOAD, body=b"a;b\n1;2\n", content_type="text/csv",
                  headers={"Content-Disposition": 'attachment; filename="fahrten.csv"'})
    target = tmp_path / "fahrten.csv"
    assert client.download_export(123, *PERIOD, target) == str(target)
    assert target.read_bytes() == b"a;b\n1;2\n"
    request = responses.calls[0].request
    assert "vehicle_id=123" in request.url and "format=csv" in request.url
    assert "from=2026-11-01" in request.url
    assert request.headers["Authorization"].startswith("Bearer al_live_")
    assert "Idempotency-Key" not in request.headers


@responses.activate
def test_download_export_follows_303_without_key(client, tmp_path):
    link = "https://files.example.invalid/x?sig=abc"
    responses.add(responses.GET, DOWNLOAD, status=303, headers={"Location": link})
    responses.add(responses.GET, link, body=b"%PDF-1.7")
    target = tmp_path / "fahrtenbuch.pdf"
    client.download_export(123, *PERIOD, target, format="pdf")
    assert target.read_bytes() == b"%PDF-1.7"
    first, second = (c.request for c in responses.calls)
    assert "format=pdf" in first.url and "Authorization" in first.headers
    assert second.url == link and "Authorization" not in second.headers


@responses.activate
def test_download_export_error_is_raised_and_no_file_written(client, tmp_path):
    responses.add(responses.GET, DOWNLOAD, status=422,
                  json={"error": {"code": "UNPROCESSABLE", "message": "Zeitraum zu lang", "request_id": "r5"}})
    target = tmp_path / "x.csv"
    with pytest.raises(AutoLoggError) as exc:
        client.download_export(123, *PERIOD, target)
    assert exc.value.status == 422 and not target.exists()


@responses.activate
def test_download_export_retries_429(client, sleeps, tmp_path):
    responses.add(responses.GET, DOWNLOAD, status=429, headers={"Retry-After": "2"},
                  json={"error": {"code": "EXPORT_LIMIT_REACHED", "message": "x", "request_id": "r"}})
    responses.add(responses.GET, DOWNLOAD, body=b"x")
    client.download_export(123, *PERIOD, tmp_path / "a.csv")
    assert sleeps == [2.0]


@responses.activate
def test_assign_trip_sends_only_given_fields(client):
    responses.add(responses.PATCH, f"{BASE}/trips/t1", json={"id": "t1", "type": {"id": 1, "name": "business"}})
    trip = client.assign_trip("t1", type="business", partner="Muster GmbH", purpose="Wartung")
    assert trip["id"] == "t1"
    import json as _json
    assert _json.loads(responses.calls[0].request.body) == {
        "type": "business", "partner": "Muster GmbH", "purpose": "Wartung"}
    assert "Idempotency-Key" not in responses.calls[0].request.headers


def test_assign_trip_needs_a_field(client):
    with pytest.raises(ValueError):
        client.assign_trip("t1")


@responses.activate
def test_assign_trip_locked_raises(client):
    responses.add(responses.PATCH, f"{BASE}/trips/t1", status=409,
                  json={"error": {"code": "TRIP_LOCKED", "message": "Fahrt ist gesperrt."}})
    with pytest.raises(AutoLoggError) as raised:
        client.assign_trip("t1", comment="x")
    assert raised.value.status == 409 and raised.value.code == "TRIP_LOCKED"


@responses.activate
def test_drivers_of_vehicle(client):
    responses.add(responses.GET, f"{BASE}/vehicles/10/drivers", json={"data": [{"id": 1, "name": "Anna MUSTER"}]})
    assert client.drivers(10)["data"][0]["name"] == "Anna MUSTER"
