# AutoLogg API examples

Deutsch zuerst, English below.

## Deutsch

Beispiele für die **AutoLogg Kunden-API**: Fahrten lesen und zuordnen, Reservierungen anlegen/ändern/stornieren, Exporte erzeugen und den Fahrzeugstatus (Kilometerstand, offene Fahrten, Reservierungen) lesen. Gedacht für Home Assistant, Loxone, eigene Skripte und KI-Assistenten.

- Basis-URL: `https://api.autologg.com/v2/public/v1`
- Dokumentation (OpenAPI): `https://api.autologg.com/v2/public/v1/docs`

### Schlüssel erzeugen

Der API-Zugang ist in **PRO** enthalten. In der App oder im Web: **Einstellungen → API-Zugang → Schlüssel erzeugen**. Name, Berechtigungen (Scopes), optional einzelne Fahrzeuge und erlaubte IP-Adressen wählen. Der Schlüssel (`al_live_…`) wird **nur einmal** angezeigt. Ein Schlüssel hat genau die Rechte seines Benutzers, bis zu 5 aktive Schlüssel, Gültigkeit 1 bis 24 Monate (Standard 12).

Scopes: `vehicles:read`, `trips:read`, `trips:write`, `reservations:read`, `reservations:write`, `exports:write`, `mcp`.

### Anmeldung

Gleichwertig: `Authorization: Bearer <SCHLÜSSEL>`, `X-API-Key: <SCHLÜSSEL>` oder HTTP-Basic-Auth (Passwort = Schlüssel; ist das Passwort leer, gilt der Benutzername als Schlüssel).

### Limits

Je Schlüssel 2 Aufrufe/s (kurzzeitig bis 20) und 60 schreibende Aufrufe/min; 10.000 Aufrufe/Tag (Enterprise 100.000) und 10 Exporte/h je Schlüssel und für alle Schlüssel eines Kontos zusammen. Jede Antwort enthält `X-RateLimit-Limit`, `X-RateLimit-Remaining` und `X-RateLimit-Reset` (Tageskontingent, Unix-Zeit, Reset um Mitternacht UTC). Bei HTTP 429 wartet man die Sekunden aus `Retry-After` ab (der Python-Client macht das automatisch). Fehlercodes bei 429: `RATE_LIMITED`, `DAILY_LIMIT_REACHED`, `WRITE_LIMIT_REACHED`, `EXPORT_LIMIT_REACHED`, `IP_BLOCKED`. Nach 20 Anmeldungen mit unbekanntem oder ungültig geformtem Schlüssel in 10 Minuten wird die IP-Adresse 15 Minuten gesperrt (bei Wiederholung 24 Stunden); ein gültiger Schlüssel funktioniert auch dann. Anfragen dürfen höchstens 100 kB groß sein.

Hinweis: Die WAF antwortet bei zu vielen Aufrufen je IP-Adresse ebenfalls mit `429` und `Retry-After`. Auch Anfragen an unbekannte Pfade zählen mit.

Fehler haben das Format `{"error": {"code", "message", "request_id"}}`; jede Antwort trägt `X-Request-Id`, bitte dem Support nennen. Häufige Codes: `VALIDATION_FAILED` (400), `UNAUTHORIZED` (401), `API_ACCESS_NOT_ENABLED`, `INSUFFICIENT_SCOPE`, `IP_NOT_ALLOWED`, `BLOCKED`, `FORBIDDEN` (403), `NOT_FOUND` (404), `CONFLICT`, `IDEMPOTENCY_IN_PROGRESS` (409), `PAYLOAD_TOO_LARGE` (413), `UNPROCESSABLE`, `IDEMPOTENCY_KEY_REUSED` (422), `API_DISABLED`, `EXPORT_UNAVAILABLE`, `AUTH_UNAVAILABLE` (503).

Fachregeln: Eine **Geschäftsfahrt** braucht immer Geschäftspartner **und** Zweck, sonst antwortet die API mit 422. Über die API lassen sich Fahrten nur als `business`, `private` oder `commute` zuordnen; Mischfahrten gehören in die App. **Lücken lassen sich nicht per API füllen** (422). Fahrten werden über die API weder angelegt noch gelöscht; eine Live-Position gibt es nicht. Zeitangaben sind ISO 8601 in UTC (`2026-11-26T08:00:00Z`), Felder in snake_case. Exporte: Zeitraum in ganzen UTC-Tagen, `to` ist exklusiv (`2026-11-01T00:00:00Z` bis `2026-12-01T00:00:00Z` = November), höchstens 366 Tage.

### Sicherheit

- Schlüssel **nie committen** und nicht in Skripte schreiben, die weitergegeben werden. Verwenden Sie die Umgebungsvariable `AUTOLOGG_API_KEY` bzw. die Secret-Verwaltung Ihres Systems.
- Je Anwendung einen eigenen Schlüssel mit möglichst wenigen Scopes (nur lesen, wenn Schreiben nicht nötig ist), ggf. auf Fahrzeuge und IP-Adressen beschränkt.
- Verdacht auf Missbrauch: Schlüssel in der App widerrufen oder tauschen.

### Inhalt

| Ordner | Inhalt |
|---|---|
| `python/` | Kleiner Client `autologg_api` mit Beispielen und Tests |
| `home-assistant/` | REST-Sensoren und Reservierungs-Befehl |
| `loxone/` | Virtueller HTTP-Eingang (noch nicht am echten Miniserver geprüft) |
| `node-red/` | Importierbarer Flow: offene Fahrten |
| `postman/` | Collection v2.1 mit allen Endpunkten |
| `curl/` | Shell-Beispiele |
| `mcp/` | KI-Assistent per MCP anbinden |

Tests: `cd python && pip install -e ".[test]" && pytest`

### Lizenz

MIT, siehe `LICENSE`.

---

## English

Examples for the **AutoLogg customer API**: read and assign trips, create/change/cancel reservations, create exports and read the vehicle status (odometer, open trips, reservations). Meant for Home Assistant, Loxone, your own scripts and AI assistants.

- Base URL: `https://api.autologg.com/v2/public/v1`
- Documentation (OpenAPI): `https://api.autologg.com/v2/public/v1/docs`

### Create a key

API access is included in **PRO**. In the app or on the web: **Settings → API access → Create key**. Choose a name, permissions (scopes) and optionally single vehicles and allowed IP addresses. The key (`al_live_…`) is shown **only once**. A key has exactly the rights of its user; up to 5 active keys; valid for 1 to 24 months (default 12).

Scopes: `vehicles:read`, `trips:read`, `trips:write`, `reservations:read`, `reservations:write`, `exports:write`, `mcp`.

### Authentication

Equivalent: `Authorization: Bearer <KEY>`, `X-API-Key: <KEY>` or HTTP Basic auth (password = key; if the password is empty the user name is taken as the key).

### Limits

Per key 2 calls/s (briefly up to 20) and 60 write calls/min; 10,000 calls/day (Enterprise 100,000) and 10 exports/hour per key and for all keys of an account together. Every response carries `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset` (daily quota, Unix time, reset at midnight UTC). On HTTP 429 wait for the seconds in `Retry-After` (the Python client does this automatically). 429 error codes: `RATE_LIMITED`, `DAILY_LIMIT_REACHED`, `WRITE_LIMIT_REACHED`, `EXPORT_LIMIT_REACHED`, `IP_BLOCKED`. After 20 logins with an unknown or malformed key within 10 minutes the IP address is blocked for 15 minutes (24 hours on repetition); a valid key still works. Requests may be at most 100 kB.

Note: the WAF also answers with `429` and `Retry-After` when an IP address makes too many calls. Requests to unknown paths count as well.

Errors look like `{"error": {"code", "message", "request_id"}}`; every response carries `X-Request-Id`, please quote it to support. Common codes: `VALIDATION_FAILED` (400), `UNAUTHORIZED` (401), `API_ACCESS_NOT_ENABLED`, `INSUFFICIENT_SCOPE`, `IP_NOT_ALLOWED`, `BLOCKED`, `FORBIDDEN` (403), `NOT_FOUND` (404), `CONFLICT`, `IDEMPOTENCY_IN_PROGRESS` (409), `PAYLOAD_TOO_LARGE` (413), `UNPROCESSABLE`, `IDEMPOTENCY_KEY_REUSED` (422), `API_DISABLED`, `EXPORT_UNAVAILABLE`, `AUTH_UNAVAILABLE` (503).

Business rules: a **business trip** always needs a business partner **and** a purpose, otherwise the API answers 422. Via the API trips can only be assigned as `business`, `private` or `commute`; mixed trips belong in the app. **Gaps cannot be filled via the API** (422). Trips are neither created nor deleted via the API; there is no live position. Times are ISO 8601 in UTC (`2026-11-26T08:00:00Z`), fields are snake_case. Exports: the period is in whole UTC days, `to` is exclusive (`2026-11-01T00:00:00Z` to `2026-12-01T00:00:00Z` = November), at most 366 days.

### Security

- **Never commit keys** and never put them into scripts you share. Use the environment variable `AUTOLOGG_API_KEY` or your system's secret store.
- Use one key per application with as few scopes as possible (read-only if you do not need to write), optionally restricted to vehicles and IP addresses.
- If you suspect abuse, revoke or rotate the key in the app.

### Contents

| Folder | Contents |
|---|---|
| `python/` | Small client `autologg_api` with examples and tests |
| `home-assistant/` | REST sensors and reservation command |
| `loxone/` | Virtual HTTP input (not yet verified on a real Miniserver) |
| `node-red/` | Importable flow: open trips |
| `postman/` | Collection v2.1 with all endpoints |
| `curl/` | Shell examples |
| `mcp/` | Connect an AI assistant via MCP |

Tests: `cd python && pip install -e ".[test]" && pytest`

### License

MIT, see `LICENSE`.
