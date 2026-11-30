# autologg_api (Python)

Small example client / Kleiner Beispiel-Client. `pip install -e ".[test]"`, then / dann `pytest`.

Test client / Test-Client: `AUTOLOGG_API_KEY=al_live_… autologg-check` (read only / nur lesen; `--assign-trip <TRIP_ID>` also writes / schreibt auch; `--base-url` for another environment / für eine andere Umgebung).

```python
from autologg_api import AutoLoggClient

client = AutoLoggClient()          # reads / liest AUTOLOGG_API_KEY
for trip in client.iter_trips(open=True):
    print(trip["id"], trip["start_address"])

# Logbook of one vehicle straight into a file / Fahrtenbuch eines Fahrzeugs direkt in eine Datei
client.download_export(123, "2026-11-01", "2026-12-01", "fahrten.csv")
```

Features: typed, retry on HTTP 429 with `Retry-After`, paging iterator, automatic `Idempotency-Key` on POST, direct download that follows the 303 link without sending the key on.
Examples / Beispiele: `examples/` (`list_open_trips.py`, `export_month.py`, `download_month_csv.py`).
