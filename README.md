# AutoLogg API examples

Deutsch zuerst, English below.

## Deutsch

Beispiele für die **AutoLogg Kunden-API**: Fahrten lesen und zuordnen, Reservierungen anlegen/ändern/stornieren, Exporte erzeugen und den Fahrzeugstatus (Kilometerstand, offene Fahrten, Reservierungen) lesen. Gedacht für Home Assistant, Loxone, eigene Skripte und KI-Assistenten.

- Basis-URL: `https://api.autologg.com/public/v1`
- Dokumentation (OpenAPI): `https://api.autologg.com/public/v1/docs`

### Schlüssel erzeugen

Der API-Zugang ist in **PRO** enthalten. In der App oder im Web: **Einstellungen → API-Zugang → Schlüssel erzeugen**. Name, Berechtigungen (Scopes), optional einzelne Fahrzeuge und erlaubte IP-Adressen wählen. Der Schlüssel (`al_live_…`) wird **nur einmal** angezeigt. Ein Schlüssel hat genau die Rechte seines Benutzers, höchstens 5 aktive Schlüssel pro Benutzer, Gültigkeit 12 Monate (bis 24).

Scopes: `vehicles:read`, `trips:read`, `trips:write`, `reservations:read`, `reservations:write`, `exports:write`, `mcp`.

### Anmeldung

Gleichwertig: `Authorization: Bearer <SCHLÜSSEL>`, `X-API-Key: <SCHLÜSSEL>` oder HTTP-Basic-Auth (Passwort = Schlüssel; ist das Passwort leer, gilt der Benutzername als Schlüssel).

### Limits

Je Schlüssel 2 Aufrufe/s (Burst 20), 10.000 Aufrufe/Tag (Enterprise 100.000), 60 Schreibaufrufe/min, 10 Exporte/h. Bei HTTP 429 wartet man die Zeit aus `Retry-After` ab (der Python-Client macht das automatisch). Zu viele fehlgeschlagene Anmeldungen sperren die IP-Adresse vorübergehend. Fehler haben das Format `{"error": {"code", "message", "request_id"}}`; die `request_id` bitte dem Support nennen.

Fachregel: Eine **Geschäftsfahrt** braucht immer Geschäftspartner **und** Zweck, sonst antwortet die API mit 422.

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

- Base URL: `https://api.autologg.com/public/v1`
- Documentation (OpenAPI): `https://api.autologg.com/public/v1/docs`

### Create a key

API access is included in **PRO**. In the app or on the web: **Settings → API access → Create key**. Choose a name, permissions (scopes) and optionally single vehicles and allowed IP addresses. The key (`al_live_…`) is shown **only once**. A key has exactly the rights of its user; at most 5 active keys per user; valid for 12 months (up to 24).

Scopes: `vehicles:read`, `trips:read`, `trips:write`, `reservations:read`, `reservations:write`, `exports:write`, `mcp`.

### Authentication

Equivalent: `Authorization: Bearer <KEY>`, `X-API-Key: <KEY>` or HTTP Basic auth (password = key; if the password is empty the user name is taken as the key).

### Limits

Per key 2 calls/s (burst 20), 10,000 calls/day (Enterprise 100,000), 60 write calls/min, 10 exports/hour. On HTTP 429 wait for the time in `Retry-After` (the Python client does this automatically). Too many failed logins block the IP address temporarily. Errors look like `{"error": {"code", "message", "request_id"}}`; please quote the `request_id` to support.

Business rule: a **business trip** always needs a business partner **and** a purpose, otherwise the API answers 422.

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
