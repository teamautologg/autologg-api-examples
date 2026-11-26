# AI assistant via MCP / KI-Assistent per MCP

## Deutsch

AutoLogg stellt einen MCP-Server bereit (Streamable HTTP, zustandslos), an den sich ein KI-Assistent mit MCP-Unterstützung anbinden lässt:

- URL: `https://api.autologg.com/v2/public/mcp`
- Header: `Authorization: Bearer <SCHLÜSSEL>`
- Der Schlüssel braucht den Scope `mcp`; die übrigen Scopes (z. B. `trips:write`) gelten dort genauso. Es gelten dieselben Limits wie bei der REST-API.

Werkzeuge: `list_vehicles`, `get_vehicle_status`, `search_trips`, `get_trip`, `list_partners`, `update_trip`, `list_reservations`, `create_reservation`, `update_reservation`, `cancel_reservation`, `create_export`, `get_export`. Schreibende Werkzeuge ändern immer genau einen Datensatz.

Die genaue Konfigurationsdatei hängt vom Assistenten ab. Das neutrale Beispiel `mcp.example.json` zeigt die nötigen Angaben; Feldnamen bitte in der Anleitung des eigenen Assistenten nachsehen. Am besten einen eigenen Schlüssel nur mit den Scopes anlegen, die der Assistent braucht (nur lesen, wenn er nichts ändern soll).

Hinweis: Die Werkzeugliste lässt sich nicht aus der OpenAPI-Spezifikation ableiten und wurde nicht live geprüft; maßgeblich ist die Antwort des Servers auf `tools/list`.

## English

AutoLogg provides an MCP server (Streamable HTTP, stateless) that any AI assistant with MCP support can connect to:

- URL: `https://api.autologg.com/v2/public/mcp`
- Header: `Authorization: Bearer <KEY>`
- The key needs the `mcp` scope; the other scopes (for example `trips:write`) apply there as well. The same limits as for the REST API apply.

Tools: `list_vehicles`, `get_vehicle_status`, `search_trips`, `get_trip`, `list_partners`, `update_trip`, `list_reservations`, `create_reservation`, `update_reservation`, `cancel_reservation`, `create_export`, `get_export`. Write tools always change exactly one record.

The exact configuration file depends on your assistant. The neutral `mcp.example.json` shows the required values; check your assistant's documentation for field names. Create a dedicated key with only the scopes the assistant needs (read-only if it must not change anything).

Note: the tool list cannot be derived from the OpenAPI specification and has not been verified live; the server's `tools/list` answer is authoritative.
