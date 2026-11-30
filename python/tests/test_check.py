import responses

from autologg_api import AutoLoggClient
from autologg_api.check import main, mcp_url_for, run_checks

BASE = "https://api.autologg.com/v2/public/v1"
MCP = "https://api.autologg.com/v2/public/mcp"
KEY = "al_live_" + "X" * 38
TRIP = {"id": "t1", "vehicle_id": 10, "start_time": "2026-11-25T07:00:00Z", "type": {"id": 1, "name": "business"},
        "locked": False, "distance_km": 25, "comment": "old"}


def me(scopes):
    return {"user": {"id": 1}, "key": {"id": 7, "name": "Test", "scopes": scopes},
            "limits": {"per_minute": 10, "per_hour": 60}}


def run(**kwargs):
    lines = []
    client = AutoLoggClient(api_key=KEY, sleep=lambda s: None)
    report = run_checks(client, mcp_url=MCP, api_key=KEY, pause=lambda: None, out=lines.append, **kwargs)
    return report, lines


@responses.activate
def test_read_only_key_passes_and_skips_the_rest():
    responses.add(responses.GET, f"{BASE}/me", json=me(["trips:read"]))
    responses.add(responses.GET, f"{BASE}/trips", json={"data": [TRIP], "total": 1})
    responses.add(responses.GET, f"{BASE}/trips/t1", json=TRIP)
    responses.add(responses.GET, f"{BASE}/trips", json={"data": [], "total": 0})
    report, lines = run()
    assert report.failed == 0
    assert report.passed == 4
    assert any(line.startswith("SKIP  drivers") for line in lines)
    assert any(line.startswith("SKIP  MCP") for line in lines)


@responses.activate
def test_invalid_key_stops_after_me():
    responses.add(responses.GET, f"{BASE}/me", status=401,
                  json={"error": {"code": "UNAUTHORIZED", "message": "API key missing or invalid.", "request_id": "r1"}})
    report, lines = run()
    assert report.failed == 1
    assert len(responses.calls) == 1
    assert "401 UNAUTHORIZED" in lines[0]


@responses.activate
def test_write_and_mcp_checks_restore_the_comment():
    responses.add(responses.GET, f"{BASE}/me", json=me(["trips:read", "trips:write", "mcp"]))
    responses.add(responses.GET, f"{BASE}/trips", json={"data": [TRIP], "total": 1})
    responses.add(responses.GET, f"{BASE}/trips/t1", json=TRIP)
    responses.add(responses.GET, f"{BASE}/trips", json={"data": [], "total": 0})
    responses.add(responses.GET, f"{BASE}/vehicles/10/drivers", json={"data": [{"id": 1, "name": "Anna MUSTER"}]})
    responses.add(responses.GET, f"{BASE}/trips/t1", json=TRIP)
    responses.add(responses.PATCH, f"{BASE}/trips/t1", json={**TRIP, "comment": "old [API test]"})
    responses.add(responses.PATCH, f"{BASE}/trips/t1", json=TRIP)
    responses.add(responses.POST, MCP, json={"jsonrpc": "2.0", "id": 1, "result": {"protocolVersion": "2025-06-18"}})
    responses.add(responses.POST, MCP, json={"jsonrpc": "2.0", "id": 2, "result": {"tools": [{"name": "search_trips"}]}})
    report, lines = run(assign_trip="t1")
    assert report.failed == 0, lines
    patches = [c for c in responses.calls if c.request.method == "PATCH"]
    assert [p.request.body for p in patches] == [b'{"comment": "old [API test]"}', b'{"comment": "old"}']
    assert any("search_trips" in line for line in lines)


def test_mcp_url_follows_the_base_url():
    assert mcp_url_for(BASE) == MCP
    assert mcp_url_for("https://api-test.autologg.com/v2/public/v1/") == "https://api-test.autologg.com/v2/public/mcp"


def test_main_without_key(monkeypatch, capsys):
    monkeypatch.delenv("AUTOLOGG_API_KEY", raising=False)
    assert main([]) == 2
    assert "AUTOLOGG_API_KEY" in capsys.readouterr().err
