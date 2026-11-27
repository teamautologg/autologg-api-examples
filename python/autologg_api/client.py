"""Small typed client for the AutoLogg customer API (v2/public/v1)."""

from __future__ import annotations

import os
import time
import uuid
from typing import Any, Callable, Dict, Iterator, Optional, Union

import requests

DEFAULT_BASE_URL = "https://api.autologg.com/v2/public/v1"
ENV_API_KEY = "AUTOLOGG_API_KEY"

JsonDict = Dict[str, Any]


class AutoLoggError(Exception):
    """Raised for every non-2xx answer. Mirrors the API error format."""

    def __init__(self, status: int, code: str, message: str, request_id: Optional[str] = None):
        super().__init__(f"{status} {code}: {message} (request_id={request_id})")
        self.status = status
        self.code = code
        self.message = message
        self.request_id = request_id


class RateLimitError(AutoLoggError):
    """Raised when the retries for HTTP 429 are exhausted."""

    def __init__(self, status: int, code: str, message: str, request_id: Optional[str], retry_after: float):
        super().__init__(status, code, message, request_id)
        self.retry_after = retry_after


class AutoLoggClient:
    """Thin wrapper around the REST API.

    * Reads the key from the ``AUTOLOGG_API_KEY`` environment variable by default.
    * Retries HTTP 429 and honours the ``Retry-After`` header.
    * Adds an ``Idempotency-Key`` header to every POST. The same key is reused for
      the retries of one call, so a retry never creates a duplicate.
    * Trips and exports. With the scope ``trips:write`` a key may also assign trips
      (type, partner, purpose, comment, driver); kilometres and times never change.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        max_retries: int = 3,
        timeout: float = 30.0,
        session: Optional[requests.Session] = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        key = api_key or os.environ.get(ENV_API_KEY)
        if not key:
            raise ValueError(f"No API key given. Set the environment variable {ENV_API_KEY}.")
        self._base_url = base_url.rstrip("/")
        self._max_retries = max_retries
        self._timeout = timeout
        self._sleep = sleep
        self._session = session or requests.Session()
        self._session.headers.update({"Authorization": f"Bearer {key}", "Accept": "application/json"})

    # ------------------------------------------------------------------ core

    def _send(
        self,
        method: str,
        path: str,
        params: Optional[JsonDict] = None,
        json: Optional[JsonDict] = None,
        idempotency_key: Optional[str] = None,
        allow_redirects: bool = True,
        stream: bool = False,
    ) -> requests.Response:
        """Send one call, retry HTTP 429 and return the (successful or redirect) response."""
        headers: Dict[str, str] = {}
        if method.upper() == "POST":
            headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
        url = f"{self._base_url}{path}"
        if params:
            params = {k: _encode_param(v) for k, v in params.items() if v is not None}

        attempt = 0
        while True:
            response = self._session.request(
                method, url, params=params, json=json, headers=headers, timeout=self._timeout,
                allow_redirects=allow_redirects, stream=stream,
            )
            if response.status_code == 429:
                retry_after = _retry_after(response)
                if attempt >= self._max_retries:
                    raise _error_from(response, retry_after)
                attempt += 1
                self._sleep(retry_after)
                continue
            if response.status_code >= 400:
                raise _error_from(response)
            return response

    def request(
        self,
        method: str,
        path: str,
        params: Optional[JsonDict] = None,
        json: Optional[JsonDict] = None,
        idempotency_key: Optional[str] = None,
    ) -> Any:
        response = self._send(method, path, params=params, json=json, idempotency_key=idempotency_key)
        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    # ------------------------------------------------------------- endpoints

    def me(self) -> JsonDict:
        return self.request("GET", "/me")

    def trips(self, **filters: Any) -> JsonDict:
        """One page: filters vehicle_id, from, to, type, open, page, page_size."""
        return self.request("GET", "/trips", params=_rename_filters(filters))

    def iter_trips(self, page_size: int = 100, **filters: Any) -> Iterator[JsonDict]:
        """Iterate over all matching trips and fetch further pages on demand."""
        page = 1
        seen = 0
        while True:
            result = self.trips(page=page, page_size=page_size, **filters)
            data = result.get("data", [])
            for trip in data:
                yield trip
            seen += len(data)
            if not data or seen >= result.get("total", 0):
                return
            page += 1

    def trip(self, trip_id: str) -> JsonDict:
        return self.request("GET", f"/trips/{trip_id}")

    def assign_trip(
        self,
        trip_id: str,
        type: Optional[str] = None,
        partner: Optional[str] = None,
        purpose: Optional[str] = None,
        comment: Optional[str] = None,
        driver_user_id: Optional[int] = None,
    ) -> JsonDict:
        """Assign one trip (scope ``trips:write``) and return it as saved.

        type business|private|commute. Only the given fields change; a business trip needs
        partner and purpose. Errors: 409 ``trip_locked``, 422 ``partner_purpose_required`` or
        ``driver_not_allowed``, 404 for a trip the key does not see.
        """
        body: JsonDict = {
            k: v
            for k, v in {
                "type": type, "partner": partner, "purpose": purpose,
                "comment": comment, "driver_user_id": driver_user_id,
            }.items()
            if v is not None
        }
        if not body:
            raise ValueError("Nothing to assign: give at least one field.")
        return self.request("PATCH", f"/trips/{trip_id}", json=body)

    def drivers(self, vehicle_id: int) -> JsonDict:
        """Drivers a trip of this vehicle may be assigned to (scope ``trips:write``)."""
        return self.request("GET", f"/vehicles/{vehicle_id}/drivers")

    def create_export(self, format: str, from_: str, to: str, vehicle_ids: Optional[list] = None) -> JsonDict:
        """format csv|xlsx|pdf. The period is in whole calendar days (Europe/Vienna); ``to`` is exclusive,
        e.g. ``"2026-11-01"`` to ``"2026-12-01"`` is November."""
        body: JsonDict = {"format": format, "from": from_, "to": to}
        if vehicle_ids:
            body["vehicle_ids"] = vehicle_ids
        return self.request("POST", "/exports", json=body)

    def export(self, export_id: str) -> JsonDict:
        return self.request("GET", f"/exports/{export_id}")

    def download_export(
        self,
        vehicle_id: int,
        from_: str,
        to: str,
        path: Union[str, "os.PathLike[str]"],
        format: str = "csv",
    ) -> str:
        """Download the logbook of exactly one vehicle straight into a file.

        Period: whole calendar days (Europe/Vienna), ``to`` exclusive, at most 93 days (else 422, use
        :meth:`create_export`). A CSV up to 4 MB is answered directly; otherwise the API
        answers ``303 See Other`` with a download link that is valid for 15 minutes. The
        link is fetched WITHOUT the ``Authorization`` header, so the key never reaches
        the storage host. Returns the file name that was written.
        """
        params = {"vehicle_id": vehicle_id, "format": format, "from": from_, "to": to}
        response = self._send("GET", "/exports/download", params=params, allow_redirects=False, stream=True)
        if response.status_code in (301, 302, 303, 307, 308):
            location = response.headers.get("Location")
            if not location:
                raise AutoLoggError(response.status_code, "HTTP_ERROR", "Redirect without Location header",
                                    response.headers.get("X-Request-Id"))
            response.close()
            # Plain request on purpose: no session, therefore no Authorization header.
            response = requests.get(location, stream=True, timeout=self._timeout)
            if response.status_code >= 400:
                raise _error_from(response)
        try:
            with open(path, "wb") as handle:
                for chunk in response.iter_content(chunk_size=65536):
                    handle.write(chunk)
        finally:
            response.close()
        return os.fspath(path)

    def wait_for_export(self, export_id: str, poll_seconds: float = 2.0, timeout: float = 300.0) -> JsonDict:
        """Poll until the export is done or failed."""
        deadline = time.monotonic() + timeout
        while True:
            result = self.export(export_id)
            if result.get("status") in ("done", "failed"):
                return result
            if time.monotonic() > deadline:
                raise TimeoutError(f"Export {export_id} not finished after {timeout} seconds")
            self._sleep(poll_seconds)


# --------------------------------------------------------------------- helpers


def _rename_filters(filters: JsonDict) -> JsonDict:
    # "from" is a Python keyword, so callers may pass from_ instead.
    return {("from" if k == "from_" else k): v for k, v in filters.items()}


def _encode_param(value: Any) -> Any:
    if isinstance(value, bool):
        return "true" if value else "false"
    return value


def _retry_after(response: requests.Response) -> float:
    try:
        return max(0.0, float(response.headers.get("Retry-After", "1")))
    except ValueError:
        return 1.0


def _error_from(response: requests.Response, retry_after: Optional[float] = None) -> AutoLoggError:
    code, message = "HTTP_ERROR", response.text[:200]
    request_id = response.headers.get("X-Request-Id")
    try:
        error = response.json().get("error", {})
        code = error.get("code", code)
        message = error.get("message", message)
        request_id = error.get("request_id", request_id)
    except (ValueError, AttributeError):
        pass
    if response.status_code == 429:
        return RateLimitError(429, code, message, request_id, retry_after or 1.0)
    return AutoLoggError(response.status_code, code, message, request_id)
