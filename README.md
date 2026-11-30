# AutoLogg API examples

Deutsch zuerst, English below.

## Deutsch

Beispiele für die **AutoLogg Kunden-API**: Fahrten abrufen, Fahrten zuordnen und Exporte. Zuordnen heißt Art, Partner, Zweck, Kommentar und Fahrer setzen – Kilometer und Zeiten bleiben unverändert, gesperrte Fahrten bleiben gesperrt. Reservierungen und Fahrzeugverwaltung gibt es nur in der App. Gedacht für andere Programme wie Buchhaltung oder CRM, eigene Skripte und MCP (z. B. für Claude, ChatGPT); Beispiele gibt es auch für Home Assistant, Loxone und Node-RED. Die API antwortet immer auf Englisch, die Dokumentation gibt es auf Deutsch (`/docs?lang=de`) und Englisch.

- Basis-URL: `https://api.autologg.com/v2/public/v1`
- Dokumentation (OpenAPI): `https://api.autologg.com/v2/public/v1/docs?lang=de` (English: `…/docs`)

### Test-Client: Schlüssel prüfen

```bash
cd python && pip install -e .
export AUTOLOGG_API_KEY=al_live_…
autologg-check                          # nur lesen
autologg-check --assign-trip <FAHRT_ID>   # zusätzlich Zuordnen: Kommentar setzen und zurücksetzen
```

Prüft Schlüssel, Fahrten, Fahrerliste, MCP je nach Scopes und meldet PASS/FAIL/SKIP mit `request_id` (Exit-Code 1 bei Fehlern). Mit `--base-url` gegen eine andere Umgebung.

### Schlüssel erzeugen

Der API-Zugang ist in **PRO** enthalten. In der App oder im Web: **Einstellungen → API-Zugang → Schlüssel erzeugen**. Name, Berechtigungen (Scopes), optional einzelne Fahrzeuge und erlaubte IP-Adressen wählen. Der Schlüssel (`al_live_…`) wird **nur einmal** angezeigt. Ein Schlüssel hat genau die Rechte seines Benutzers, bis zu 5 aktive Schlüssel, Gültigkeit 1 bis 24 Monate (Standard 12).

Scopes: `trips:read`, `trips:write` (Fahrten zuordnen, Fahrerliste), `exports:write`, `mcp`. Beispiel zum Zuordnen nach Terminen: `python/examples/assign_from_appointments.py`. Optional lässt sich der Schlüssel auf einzelne Fahrzeuge beschränken (Filter für Fahrten und Exporte).

### Anmeldung

Gleichwertig: `Authorization: Bearer <SCHLÜSSEL>`, `X-API-Key: <SCHLÜSSEL>` oder HTTP-Basic-Auth (Passwort = Schlüssel; ist das Passwort leer, gilt der Benutzername als Schlüssel).

### Limits

Für alle Schlüssel eines Kontos zusammen (API und MCP): **60 Aufrufe pro Stunde**, also im Schnitt einer pro Minute, davon höchstens 10 innerhalb einer Minute. Dazu 10 Exporte pro Stunde und 1 Zuordnung pro Sekunde. Fragen Sie daher nur so oft ab, wie Sie die Daten brauchen (z. B. einmal pro Stunde). Jede Antwort enthält `X-RateLimit-Limit`, `X-RateLimit-Remaining` und `X-RateLimit-Reset` (Stundenkontingent, Unix-Zeit der nächsten vollen Stunde). Bei HTTP 429 wartet man die Sekunden aus `Retry-After` ab (der Python-Client macht das automatisch). Fehlercodes bei 429: `RATE_LIMITED` (Minute), `HOURLY_LIMIT_REACHED`, `EXPORT_LIMIT_REACHED`, `WRITE_RATE_LIMITED`, `IP_BLOCKED`. Nach 20 Anmeldungen mit unbekanntem oder ungültig geformtem Schlüssel in 10 Minuten wird die IP-Adresse 15 Minuten gesperrt (bei Wiederholung 24 Stunden); ein gültiger Schlüssel funktioniert auch dann. Anfragen dürfen höchstens 100 kB groß sein.

Hinweis: Die WAF antwortet bei zu vielen Aufrufen je IP-Adresse ebenfalls mit `429` und `Retry-After`. Auch Anfragen an unbekannte Pfade zählen mit.

Fehler haben das Format `{"error": {"code", "message", "request_id"}}`; jede Antwort trägt `X-Request-Id`, bitte dem Support nennen. Häufige Codes: `VALIDATION_FAILED` (400), `UNAUTHORIZED` (401), `API_ACCESS_NOT_ENABLED`, `INSUFFICIENT_SCOPE`, `IP_NOT_ALLOWED`, `BLOCKED`, `FORBIDDEN` (403), `NOT_FOUND` (404), `IDEMPOTENCY_IN_PROGRESS` (409), `PAYLOAD_TOO_LARGE` (413), `UNPROCESSABLE`, `IDEMPOTENCY_KEY_REUSED` (422), `API_DISABLED`, `EXPORT_UNAVAILABLE`, `AUTH_UNAVAILABLE` (503).

Fachregeln: Über die API werden Fahrten gelesen und (mit `trips:write`) zugeordnet, nie angelegt oder gelöscht; Kilometer, Zeiten und Strecke ändern sich nie, eine Live-Position gibt es nicht. Zeitangaben sind ISO 8601 in UTC (`2026-11-26T08:00:00Z`), Felder in snake_case. Exporte (`POST /exports`): Zeitraum in ganzen Kalendertagen (Europe/Vienna), `to` ist exklusiv (`2026-11-01` bis `2026-12-01` = November), höchstens 366 Tage.

**Direkter Download für ein Fahrzeug:** `GET /exports/download?vehicle_id=…&format=csv|xlsx|pdf&from=…&to=…` liefert das Fahrtenbuch genau eines Fahrzeugs sofort, höchstens 93 Tage. Eine CSV bis 4 MB kommt direkt, alles andere per `303` auf einen 15 Minuten gültigen Download-Link. Mit curl: `curl -L -o fahrten.csv -H "Authorization: Bearer $AUTOLOGG_API_KEY" "…"` – den Schlüssel als `Authorization: Bearer` übergeben, damit er nicht an den Link weitergegeben wird. Der Aufruf zählt gegen das Exportlimit. Beispiel: `python/examples/download_month_csv.py`.

### Sicherheit

- Schlüssel **nie committen** und nicht in Skripte schreiben, die weitergegeben werden. Verwenden Sie die Umgebungsvariable `AUTOLOGG_API_KEY` bzw. die Secret-Verwaltung Ihres Systems.
- Je Anwendung einen eigenen Schlüssel mit möglichst wenigen Scopes (z. B. nur `trips:read`), ggf. auf Fahrzeuge und IP-Adressen beschränkt.
- Verdacht auf Missbrauch: Schlüssel in der App widerrufen oder tauschen.

### Inhalt

| Ordner | Inhalt |
|---|---|
| `python/` | Kleiner Client `autologg_api` mit Beispielen und Tests |
| `home-assistant/` | REST-Sensor „offene Fahrten“, optional Monats-CSV |
| `loxone/` | Virtueller HTTP-Eingang: offene Fahrten (noch nicht am echten Miniserver geprüft) |
| `node-red/` | Importierbarer Flow: offene Fahrten |
| `postman/` | Collection v2.1 mit allen Endpunkten (Fahrten, Exporte) |
| `curl/` | Shell-Beispiele |
| `mcp/` | MCP anbinden (z. B. für Claude, ChatGPT) |

Tests: `cd python && pip install -e ".[test]" && pytest`

### Lizenz

MIT, siehe `LICENSE`.

---

## English

Examples for the **AutoLogg customer API**: retrieve trips, assign trips and exports. Assigning means setting type, partner, purpose, comment and driver – kilometres and times never change, locked trips stay locked. Reservations and vehicle management exist only in the app. Meant for other programs such as accounting or a CRM, your own scripts and MCP (e.g. for Claude, ChatGPT); there are also examples for Home Assistant, Loxone and Node-RED. The API always answers in English; the documentation is available in English (`/docs`) and German (`/docs?lang=de`).

- Base URL: `https://api.autologg.com/v2/public/v1`
- Documentation (OpenAPI): `https://api.autologg.com/v2/public/v1/docs` (Deutsch: `…/docs?lang=de`)

### Test client: check a key

```bash
cd python && pip install -e .
export AUTOLOGG_API_KEY=al_live_…
autologg-check                         # read only
autologg-check --assign-trip <TRIP_ID>   # also assigning: sets and restores the comment
```

Checks the key, trips, the driver list and MCP depending on the scopes and reports PASS/FAIL/SKIP with the `request_id` (exit code 1 on failures). Use `--base-url` for another environment.

### Create a key

API access is included in **PRO**. In the app or on the web: **Settings → API access → Create key**. Choose a name, permissions (scopes) and optionally single vehicles and allowed IP addresses. The key (`al_live_…`) is shown **only once**. A key has exactly the rights of its user; up to 5 active keys; valid for 1 to 24 months (default 12).

Scopes: `trips:read`, `trips:write` (assign trips, list drivers), `exports:write`, `mcp`. Example for assigning by appointments: `python/examples/assign_from_appointments.py`. Optionally restrict the key to single vehicles (a filter for trips and exports).

### Authentication

Equivalent: `Authorization: Bearer <KEY>`, `X-API-Key: <KEY>` or HTTP Basic auth (password = key; if the password is empty the user name is taken as the key).

### Limits

For all keys of an account together (API and MCP): **60 calls per hour**, i.e. one per minute on average, at most 10 of them within one minute. Plus 10 exports per hour and 1 assignment per second. So only fetch as often as you need the data (e.g. once an hour). Every response carries `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset` (hourly quota, Unix time of the next full hour). On HTTP 429 wait for the seconds in `Retry-After` (the Python client does this automatically). 429 error codes: `RATE_LIMITED` (minute), `HOURLY_LIMIT_REACHED`, `EXPORT_LIMIT_REACHED`, `WRITE_RATE_LIMITED`, `IP_BLOCKED`. After 20 logins with an unknown or malformed key within 10 minutes the IP address is blocked for 15 minutes (24 hours on repetition); a valid key still works. Requests may be at most 100 kB.

Note: the WAF also answers with `429` and `Retry-After` when an IP address makes too many calls. Requests to unknown paths count as well.

Errors look like `{"error": {"code", "message", "request_id"}}`; every response carries `X-Request-Id`, please quote it to support. Common codes: `VALIDATION_FAILED` (400), `UNAUTHORIZED` (401), `API_ACCESS_NOT_ENABLED`, `INSUFFICIENT_SCOPE`, `IP_NOT_ALLOWED`, `BLOCKED`, `FORBIDDEN` (403), `NOT_FOUND` (404), `IDEMPOTENCY_IN_PROGRESS` (409), `PAYLOAD_TOO_LARGE` (413), `UNPROCESSABLE`, `IDEMPOTENCY_KEY_REUSED` (422), `API_DISABLED`, `EXPORT_UNAVAILABLE`, `AUTH_UNAVAILABLE` (503).

Rules: via the API trips are read and (with `trips:write`) assigned, never created or deleted; kilometres, times and route never change, and there is no live position. Times are ISO 8601 in UTC (`2026-11-26T08:00:00Z`), fields are snake_case. Exports (`POST /exports`): the period is in whole calendar days (Europe/Vienna), `to` is exclusive (`2026-11-01` to `2026-12-01` = November), at most 366 days.

**Direct download for one vehicle:** `GET /exports/download?vehicle_id=…&format=csv|xlsx|pdf&from=…&to=…` returns the logbook of exactly one vehicle immediately, at most 93 days. A CSV up to 4 MB comes back directly, everything else as a `303` redirect to a download link valid for 15 minutes. With curl: `curl -L -o fahrten.csv -H "Authorization: Bearer $AUTOLOGG_API_KEY" "…"` – pass the key as `Authorization: Bearer` so it is not forwarded to the link. The call counts against the export limit. Example: `python/examples/download_month_csv.py`.

### Security

- **Never commit keys** and never put them into scripts you share. Use the environment variable `AUTOLOGG_API_KEY` or your system's secret store.
- Use one key per application with as few scopes as possible (e.g. only `trips:read`), optionally restricted to vehicles and IP addresses.
- If you suspect abuse, revoke or rotate the key in the app.

### Contents

| Folder | Contents |
|---|---|
| `python/` | Small client `autologg_api` with examples and tests |
| `home-assistant/` | REST sensor "open trips", optional monthly CSV |
| `loxone/` | Virtual HTTP input: open trips (not yet verified on a real Miniserver) |
| `node-red/` | Importable flow: open trips |
| `postman/` | Collection v2.1 with all endpoints (trips, exports) |
| `curl/` | Shell examples |
| `mcp/` | Connect via MCP (e.g. for Claude, ChatGPT) |

Tests: `cd python && pip install -e ".[test]" && pytest`

### License

MIT, see `LICENSE`.
