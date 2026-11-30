# MCP (e.g. for Claude, ChatGPT) / MCP (z. B. für Claude, ChatGPT)

## Deutsch

AutoLogg stellt einen MCP-Server bereit (Streamable HTTP, zustandslos), an den sich jede Anwendung mit MCP-Unterstützung anbinden lässt, z. B. Claude oder ChatGPT:

- URL: `https://api.autologg.com/v2/public/mcp`
- Header: `Authorization: Bearer <SCHLÜSSEL>`
- Der Schlüssel braucht den Scope `mcp`; für die Werkzeuge gelten dieselben Scopes (`trips:read`, `trips:write`, `exports:write`) und dieselben Limits wie bei der REST-API.

Werkzeuge (6): `search_trips`, `get_trip`, `assign_trip`, `list_drivers`, `create_export`, `get_export`. `assign_trip` und `list_drivers` brauchen `trips:write`; zugeordnet werden Art, Partner, Zweck, Kommentar und Fahrer, Reservierungen lassen sich nicht ändern.

Die genaue Konfigurationsdatei hängt von der Anwendung ab. Das neutrale Beispiel `mcp.example.json` zeigt die nötigen Angaben; Feldnamen bitte in der Anleitung der eigenen Anwendung nachsehen. Am besten einen eigenen Schlüssel anlegen, nur mit den Scopes, die gebraucht werden.

Die Werkzeugliste wurde am 30.11.2026 live geprüft (`autologg-check` testet `initialize` und `tools/list`); maßgeblich ist die Antwort des Servers auf `tools/list`. Ein MCP-Client sendet beim Verbinden mehrere Anfragen kurz hintereinander, deshalb sind bis zu 10 Aufrufe pro Minute erlaubt (100 pro Stunde für alle Schlüssel zusammen).

## English

AutoLogg provides an MCP server (Streamable HTTP, stateless) that any application with MCP support can connect to, e.g. Claude or ChatGPT:

- URL: `https://api.autologg.com/v2/public/mcp`
- Header: `Authorization: Bearer <KEY>`
- The key needs the `mcp` scope; the tools use the same scopes (`trips:read`, `trips:write`, `exports:write`) and the same limits as the REST API.

Tools (6): `search_trips`, `get_trip`, `assign_trip`, `list_drivers`, `create_export`, `get_export`. `assign_trip` and `list_drivers` need `trips:write`; they set type, partner, purpose, comment and driver; reservations cannot be changed.

The exact configuration file depends on your application. The neutral `mcp.example.json` shows the required values; check your application's documentation for field names. Create a dedicated key with only the scopes that are needed.

The tool list was verified live on 30.11.2026 (`autologg-check` tests `initialize` and `tools/list`); the server's `tools/list` answer is authoritative. An MCP client sends several requests right after connecting, which is why up to 10 calls per minute are allowed (100 per hour for all keys together).
