# MCP (e.g. for Claude, ChatGPT) / MCP (z. B. für Claude, ChatGPT)

## Deutsch

AutoLogg stellt einen MCP-Server bereit (Streamable HTTP, zustandslos), an den sich jede Anwendung mit MCP-Unterstützung anbinden lässt, z. B. Claude oder ChatGPT:

- URL: `https://api.autologg.com/v2/public/mcp`
- Header: `Authorization: Bearer <SCHLÜSSEL>`
- Der Schlüssel braucht den Scope `mcp`; für die Werkzeuge gelten dieselben Scopes (`trips:read`, `exports:write`) und dieselben Limits wie bei der REST-API.

Werkzeuge (4): `search_trips`, `get_trip`, `create_export`, `get_export`. Sie lesen Fahrten bzw. erzeugen Exporte; Fahrten und Reservierungen lassen sich darüber nicht ändern.

Die genaue Konfigurationsdatei hängt von der Anwendung ab. Das neutrale Beispiel `mcp.example.json` zeigt die nötigen Angaben; Feldnamen bitte in der Anleitung der eigenen Anwendung nachsehen. Am besten einen eigenen Schlüssel anlegen, nur mit den Scopes, die gebraucht werden.

Hinweis: Die Werkzeugliste lässt sich nicht aus der OpenAPI-Spezifikation ableiten und wurde nicht live geprüft; maßgeblich ist die Antwort des Servers auf `tools/list`.

## English

AutoLogg provides an MCP server (Streamable HTTP, stateless) that any application with MCP support can connect to, e.g. Claude or ChatGPT:

- URL: `https://api.autologg.com/v2/public/mcp`
- Header: `Authorization: Bearer <KEY>`
- The key needs the `mcp` scope; the tools use the same scopes (`trips:read`, `exports:write`) and the same limits as the REST API.

Tools (4): `search_trips`, `get_trip`, `create_export`, `get_export`. They read trips or create exports; trips and reservations cannot be changed through them.

The exact configuration file depends on your application. The neutral `mcp.example.json` shows the required values; check your application's documentation for field names. Create a dedicated key with only the scopes that are needed.

Note: the tool list cannot be derived from the OpenAPI specification and has not been verified live; the server's `tools/list` answer is authoritative.
