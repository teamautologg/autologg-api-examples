"""Test client: checks an API key against the AutoLogg customer API.

    export AUTOLOGG_API_KEY=al_live_...
    autologg-check                      # read-only checks
    autologg-check --base-url https://api-test.autologg.com/v2/public/v1
    autologg-check --assign-trip <trip-id>   # also writes: sets and restores the comment of one trip

Every check prints PASS / FAIL / SKIP; the exit code is 0 only if nothing failed. Checks that
need a scope the key does not have are skipped. The calls stay well within the limits
(100 calls per hour for all keys of an account, at most 10 per minute): the read-only run makes
about 8 calls and waits between them.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Any, Callable, List, Optional

import requests

from .client import DEFAULT_BASE_URL, ENV_API_KEY, AutoLoggClient, AutoLoggError

PAUSE_SECONDS = 7.0  # 10 calls per minute at most


@dataclass
class Report:
    lines: List[str] = field(default_factory=list)
    failed: int = 0
    passed: int = 0
    skipped: int = 0
    out: Callable[[str], None] = print

    def ok(self, name: str, info: str = "") -> None:
        self.passed += 1
        self._line("PASS", name, info)

    def fail(self, name: str, info: str = "") -> None:
        self.failed += 1
        self._line("FAIL", name, info)

    def skip(self, name: str, info: str = "") -> None:
        self.skipped += 1
        self._line("SKIP", name, info)

    def _line(self, status: str, name: str, info: str) -> None:
        line = f"{status}  {name}" + (f"  - {info}" if info else "")
        self.lines.append(line)
        self.out(line)


def run_checks(
    client: AutoLoggClient,
    mcp_url: Optional[str] = None,
    api_key: Optional[str] = None,
    assign_trip: Optional[str] = None,
    pause: Callable[[], None] = lambda: time.sleep(PAUSE_SECONDS),
    out: Callable[[str], None] = print,
    http: Any = requests,
) -> Report:
    report = Report(out=out)

    def step(name: str, fn: Callable[[], Optional[str]]) -> Any:
        try:
            info = fn()
            report.ok(name, info or "")
            return True
        except AutoLoggError as error:
            report.fail(name, f"{error.status} {error.code}: {error.message} (request_id {error.request_id})")
        except Exception as error:  # noqa: BLE001 - a test client reports everything
            report.fail(name, repr(error))
        finally:
            pause()
        return False

    me: dict = {}

    def check_me() -> str:
        me.update(client.me())
        key = me.get("key", {})
        return f"key '{key.get('name')}', scopes {', '.join(key.get('scopes', []))}, limits {me.get('limits')}"

    if not step("GET /me (key valid)", check_me):
        return report
    scopes = set(me.get("key", {}).get("scopes", []))

    trips: List[dict] = []

    if "trips:read" in scopes:
        def check_trips() -> str:
            page = client.trips(page_size=5)
            trips.extend(page.get("data", []))
            return f"{page.get('total')} trips visible, first page {len(trips)}"

        step("GET /trips", check_trips)

        if trips:
            first = trips[0]

            def check_trip() -> str:
                trip = client.trip(first["id"])
                missing = [k for k in ("id", "vehicle_id", "start_time", "type", "locked") if k not in trip]
                if missing:
                    raise AssertionError(f"fields missing: {missing}")
                return f"{trip['id']} ({trip['type']['name']}, {trip.get('distance_km')} km)"

            step("GET /trips/{id}", check_trip)

        def check_open() -> str:
            return f"{client.trips(open=True, page_size=1).get('total')} open trips"

        step("GET /trips?open=true", check_open)
    else:
        report.skip("trips", "key has no trips:read")

    if "trips:write" in scopes and trips:
        vehicle_id = trips[0]["vehicle_id"]

        def check_drivers() -> str:
            drivers = client.drivers(vehicle_id).get("data", [])
            return f"vehicle {vehicle_id}: {len(drivers)} drivers"

        step("GET /vehicles/{id}/drivers", check_drivers)
    else:
        report.skip("drivers", "key has no trips:write" if "trips:write" not in scopes else "no trip seen")

    if assign_trip:
        if "trips:write" not in scopes:
            report.skip("PATCH /trips/{id}", "key has no trips:write")
        else:
            original: dict = {}

            def set_comment() -> str:
                original.update(client.trip(assign_trip))
                saved = client.assign_trip(assign_trip, comment=(original.get("comment") or "") + " [API test]")
                if not str(saved.get("comment", "")).endswith("[API test]"):
                    raise AssertionError("comment not saved")
                return "comment set"

            if step("PATCH /trips/{id} (comment)", set_comment):
                step("PATCH /trips/{id} (restore comment)",
                     lambda: (client.assign_trip(assign_trip, comment=original.get("comment") or ""), "restored")[1])

    if "mcp" in scopes and mcp_url and api_key:
        def check_mcp() -> str:
            headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json, text/event-stream"}
            init = http.post(mcp_url, json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
                "protocolVersion": "2025-06-18", "capabilities": {},
                "clientInfo": {"name": "autologg-check", "version": "1"}}}, headers=headers, timeout=30)
            init.raise_for_status()
            tools = http.post(mcp_url, json={"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, headers=headers, timeout=30)
            tools.raise_for_status()
            names = [t["name"] for t in tools.json().get("result", {}).get("tools", [])]
            if not names:
                raise AssertionError("no tools")
            return ", ".join(names)

        step("MCP initialize + tools/list", check_mcp)
    else:
        report.skip("MCP", "key has no mcp" if "mcp" not in scopes else "no MCP address")

    if "exports:write" not in scopes:
        report.skip("exports", "key has no exports:write")

    return report


def mcp_url_for(base_url: str) -> str:
    """https://api.autologg.com/v2/public/v1 -> https://api.autologg.com/v2/public/mcp"""
    root = base_url.rstrip("/")
    if root.endswith("/v1"):
        root = root[: -len("/v1")]
    return root + "/mcp"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="autologg-check", description="Check an AutoLogg API key against the customer API.")
    parser.add_argument("--base-url", default=os.environ.get("AUTOLOGG_BASE_URL", DEFAULT_BASE_URL),
                        help=f"API base URL (default {DEFAULT_BASE_URL}, or AUTOLOGG_BASE_URL)")
    parser.add_argument("--assign-trip", metavar="TRIP_ID",
                        help="also test writing: append ' [API test]' to the comment of this trip and restore it")
    args = parser.parse_args(argv)

    key = os.environ.get(ENV_API_KEY)
    if not key:
        print(f"Set the environment variable {ENV_API_KEY} to your key (al_live_...).", file=sys.stderr)
        return 2
    client = AutoLoggClient(api_key=key, base_url=args.base_url)
    print(f"Checking {args.base_url} ...")
    report = run_checks(client, mcp_url=mcp_url_for(args.base_url), api_key=key, assign_trip=args.assign_trip)
    print(f"\n{report.passed} passed, {report.failed} failed, {report.skipped} skipped")
    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
