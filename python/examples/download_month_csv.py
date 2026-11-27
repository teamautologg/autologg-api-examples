"""Download the logbook of ONE vehicle for a month as a file (direct download).

Usage:  AUTOLOGG_API_KEY=al_live_... python examples/download_month_csv.py <vehicle_id> 2026-11 [csv|xlsx|pdf]
Writes fahrtenbuch-<vehicle_id>-<month>.<format> into the current folder.
The period is whole calendar days (Europe/Vienna) ("to" is exclusive) and at most 93 days. A CSV up to 4 MB is
delivered directly, everything else via a short-lived download link; the client follows it
and does not send the key to the link. For several vehicles use export_month.py.
"""

import sys

from autologg_api import AutoLoggClient


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    vehicle_id = int(sys.argv[1])
    year, month = (int(p) for p in sys.argv[2].split("-"))
    fmt = sys.argv[3] if len(sys.argv) > 3 else "csv"
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)
    target = f"fahrtenbuch-{vehicle_id}-{year:04d}-{month:02d}.{fmt}"
    AutoLoggClient().download_export(
        vehicle_id,
        f"{year:04d}-{month:02d}-01",
        f"{next_year:04d}-{next_month:02d}-01",
        target,
        format=fmt,
    )
    print(f"Saved {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
