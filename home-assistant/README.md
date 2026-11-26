# Home Assistant

## Deutsch

REST-Sensoren für Kilometerstand, offene Fahrten und aktuelle Reservierung sowie ein `rest_command` zum Reservieren.

1. In AutoLogg (App/Web → Einstellungen → API-Zugang) einen Schlüssel mit den Berechtigungen `vehicles:read` und (für das Reservieren) `reservations:write` erzeugen.
2. Die Zeile aus `secrets.yaml.example` in die echte `secrets.yaml` von Home Assistant übernehmen und den Platzhalter ersetzen. Diese Datei niemals committen.
3. Die Blöcke aus `configuration.yaml` in die eigene Konfiguration übernehmen; `123` durch die Fahrzeug-ID ersetzen (`GET /vehicles`).
4. Konfiguration prüfen und neu laden. Die Abfrage alle 5 Minuten (`scan_interval: 300`) bleibt weit unter den Limits.

Hinweis: Die YAML-Datei wurde nicht gegen eine echte Home-Assistant-Installation getestet. Die Feldnamen der Reservierung (`start_time`, `end_time`) bitte gegen `/public/v1/docs` prüfen.

## English

REST sensors for odometer, open trips and the current reservation, plus a `rest_command` to book the vehicle.

1. Create a key in AutoLogg (app/web → Settings → API access) with `vehicles:read` and, to book, `reservations:write`.
2. Copy the line from `secrets.yaml.example` into your real `secrets.yaml` and replace the placeholder. Never commit that file.
3. Merge the blocks from `configuration.yaml` into your configuration and replace `123` with your vehicle id (`GET /vehicles`).
4. Check the configuration and reload. Polling every 5 minutes (`scan_interval: 300`) stays far below the limits.

Note: not tested against a real Home Assistant installation. Verify the reservation field names (`start_time`, `end_time`) against `/public/v1/docs`.
