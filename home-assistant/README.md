# Home Assistant

## Deutsch

REST-Sensor „offene Fahrten“ (Fahrten, die noch zugeordnet werden müssen) und optional ein `shell_command`, das das Fahrtenbuch eines Fahrzeugs als CSV speichert.

1. In AutoLogg (App/Web → Einstellungen → API-Zugang) einen Schlüssel mit der Berechtigung `trips:read` erzeugen; für das optionale Monats-CSV zusätzlich `exports:write`.
2. Die Zeilen aus `secrets.yaml.example` in die echte `secrets.yaml` von Home Assistant übernehmen und die Platzhalter ersetzen (Schlüssel, Fahrzeug-ID, Zeitraum). Diese Datei niemals committen; der Schlüssel steht nur dort.
3. Die Blöcke aus `configuration.yaml` in die eigene Konfiguration übernehmen. Den `shell_command`-Block nur, wenn Sie das CSV wollen.
4. Konfiguration prüfen und neu laden. Die Abfrage alle 5 Minuten (`scan_interval: 300`) bleibt weit unter den Limits.

Der Sensor liest `total` aus `GET /trips?open=true&page_size=1`. Das Monats-CSV (`GET /exports/download`) gilt für genau ein Fahrzeug, höchstens 93 Tage; `to` ist exklusiv. Der Schlüssel wird als `Authorization: Bearer` mitgegeben, damit `curl -L` ihn nicht an den Download-Link weitergibt.

Hinweis: Die YAML-Datei wurde nicht gegen eine echte Home-Assistant-Installation getestet. Die Feldnamen entsprechen der OpenAPI-Spezifikation (`/v2/public/v1/docs`).

## English

REST sensor "open trips" (trips that still need to be assigned) and, optionally, a `shell_command` that saves the logbook of one vehicle as CSV.

1. Create a key in AutoLogg (app/web → Settings → API access) with `trips:read`; for the optional monthly CSV add `exports:write`.
2. Copy the lines from `secrets.yaml.example` into your real `secrets.yaml` and replace the placeholders (key, vehicle id, period). Never commit that file; the key lives only there.
3. Merge the blocks from `configuration.yaml` into your configuration. Take the `shell_command` block only if you want the CSV.
4. Check the configuration and reload. Polling every 5 minutes (`scan_interval: 300`) stays far below the limits.

The sensor reads `total` from `GET /trips?open=true&page_size=1`. The monthly CSV (`GET /exports/download`) is for exactly one vehicle, at most 93 days; `to` is exclusive. The key is passed as `Authorization: Bearer` so that `curl -L` does not forward it to the download link.

Note: not tested against a real Home Assistant installation. Field names follow the OpenAPI specification (`/v2/public/v1/docs`).
