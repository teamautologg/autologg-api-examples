"""Assign open trips to your appointments (e.g. exported from a CRM or calendar).

The CSV has one appointment per line: start;end;partner;purpose, times in ISO 8601,
e.g. 2026-11-26T09:00:00+01:00;2026-11-26T11:00:00+01:00;Muster GmbH;Wartung Server

Every open trip that ENDS within an appointment (with 60 minutes slack before its start)
becomes a business trip with that partner and purpose. Kilometres and times are never
changed; locked trips are skipped. Without --apply it only prints what it would do.

Usage:  AUTOLOGG_API_KEY=al_live_... python examples/assign_from_appointments.py appointments.csv [--apply]
The key needs the scopes "Fahrten lesen" and "Fahrten zuordnen".
"""

import csv
import sys
from datetime import datetime, timedelta

from autologg_api import AutoLoggClient, AutoLoggError

SLACK = timedelta(minutes=60)


def parse(value: str) -> datetime:
    return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))


def load_appointments(path: str):
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.reader(handle, delimiter=";"):
            if len(row) >= 4 and not row[0].startswith("#"):
                yield parse(row[0]), parse(row[1]), row[2].strip(), row[3].strip()


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    apply = "--apply" in sys.argv[2:]
    appointments = list(load_appointments(sys.argv[1]))
    if not appointments:
        sys.exit("No appointments in the file.")
    first = min(a[0] for a in appointments) - SLACK
    last = max(a[1] for a in appointments) + SLACK

    client = AutoLoggClient()
    for trip in client.iter_trips(open=True, from_=first.isoformat(), to=last.isoformat()):
        if trip.get("locked"):
            continue
        end = parse(trip["end_time"])
        match = next((a for a in appointments if a[0] - SLACK <= end <= a[1]), None)
        if not match:
            continue
        _, _, partner, purpose = match
        print(f"{trip['id']}  {trip['start_time']}  -> business, {partner} / {purpose}")
        if apply:
            try:
                client.assign_trip(trip["id"], type="business", partner=partner, purpose=purpose)
            except AutoLoggError as error:
                print(f"   not assigned: {error.code} {error.message}")
    if not apply:
        print("Dry run - add --apply to assign.")


if __name__ == "__main__":
    main()
