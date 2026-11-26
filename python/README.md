# autologg_api (Python)

Small example client / Kleiner Beispiel-Client. `pip install -e ".[test]"`, then / dann `pytest`.

```python
from autologg_api import AutoLoggClient

client = AutoLoggClient()          # reads / liest AUTOLOGG_API_KEY
for trip in client.iter_trips(open=True):
    print(trip["id"], trip["start_address"])
```

Features: typed, retry on HTTP 429 with `Retry-After`, paging iterator, automatic `Idempotency-Key` on POST/PATCH.
Examples / Beispiele: `examples/`.
