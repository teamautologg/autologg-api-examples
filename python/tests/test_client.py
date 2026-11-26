import pytest
import responses

from autologg_api import AutoLoggClient, AutoLoggError, RateLimitError

BASE = "https://api.autologg.com/v2/public/v1"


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
    responses.add(responses.GET, f"{BASE}/vehicles", status=429, headers={"Retry-After": "3"},
                  json={"error": {"code": "RATE_LIMITED", "message": "x", "request_id": "r1"}})
    responses.add(responses.GET, f"{BASE}/vehicles", json={"data": [{"id": 1}]})
    assert client.vehicles() == {"data": [{"id": 1}]}
    assert sleeps == [3.0]


@responses.activate
def test_429_exhausted_raises(client, sleeps):
    responses.add(responses.GET, f"{BASE}/vehicles", status=429, headers={"Retry-After": "1"},
                  json={"error": {"code": "RATE_LIMITED", "message": "zu viele", "request_id": "r1"}})
    with pytest.raises(RateLimitError) as exc:
        client.vehicles()
    assert exc.value.code == "RATE_LIMITED"
    assert len(sleeps) == 3


@responses.activate
def test_error_format_is_parsed(client):
    responses.add(responses.PATCH, f"{BASE}/trips/t1", status=422,
                  json={"error": {"code": "UNPROCESSABLE", "message": "Partner fehlt", "request_id": "r9"}})
    with pytest.raises(AutoLoggError) as exc:
        client.update_trip("t1", type="business")
    assert (exc.value.status, exc.value.code, exc.value.request_id) == (422, "UNPROCESSABLE", "r9")


@responses.activate
def test_idempotency_key_on_post_and_patch_only(client):
    responses.add(responses.POST, f"{BASE}/reservations", status=201, json={"id": "r1"})
    responses.add(responses.PATCH, f"{BASE}/trips/t1", json={"id": "t1"})
    responses.add(responses.GET, f"{BASE}/trips/t1", json={"id": "t1"})
    client.create_reservation(vehicle_id=1)
    client.update_trip("t1", comment="x")
    client.trip("t1")
    post, patch, get = (c.request for c in responses.calls)
    assert post.headers["Idempotency-Key"]
    assert patch.headers["Idempotency-Key"]
    assert post.headers["Idempotency-Key"] != patch.headers["Idempotency-Key"]
    assert "Idempotency-Key" not in get.headers


@responses.activate
def test_idempotency_key_is_reused_on_retry(client):
    responses.add(responses.POST, f"{BASE}/reservations", status=429, headers={"Retry-After": "0"},
                  json={"error": {"code": "RATE_LIMITED", "message": "x", "request_id": "r"}})
    responses.add(responses.POST, f"{BASE}/reservations", status=201, json={"id": "r1"})
    client.create_reservation(vehicle_id=1)
    keys = {c.request.headers["Idempotency-Key"] for c in responses.calls}
    assert len(responses.calls) == 2 and len(keys) == 1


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
    list(client.iter_trips(from_="2026-11-01T00:00:00Z", to="2026-12-01T00:00:00Z"))
    url = responses.calls[0].request.url
    assert "from=2026-11-01T00%3A00%3A00Z" in url and "to=2026-12-01T00%3A00%3A00Z" in url


@responses.activate
def test_cancel_reservation_returns_none_on_204(client):
    responses.add(responses.DELETE, f"{BASE}/reservations/r1", status=204)
    assert client.cancel_reservation("r1") is None


@responses.activate
def test_wait_for_export_polls_until_done(client, sleeps):
    responses.add(responses.GET, f"{BASE}/exports/e1", json={"id": "e1", "status": "pending"})
    responses.add(responses.GET, f"{BASE}/exports/e1",
                  json={"id": "e1", "status": "done", "download_url": "https://example.invalid/f"})
    result = client.wait_for_export("e1")
    assert result["status"] == "done" and sleeps == [2.0]
