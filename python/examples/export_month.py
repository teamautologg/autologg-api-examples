"""Create a monthly export and print the download link.

Usage:  python examples/export_month.py 2026-11 [csv|xlsx|pdf]
The period is whole calendar days (Europe/Vienna); "to" is exclusive (first day of the next month).
The download link is valid for 15 minutes; download the file right away.
"""

import sys

from autologg_api import AutoLoggClient


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    year, month = (int(p) for p in sys.argv[1].split("-"))
    fmt = sys.argv[2] if len(sys.argv) > 2 else "csv"
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)
    client = AutoLoggClient()
    job = client.create_export(fmt, f"{year:04d}-{month:02d}-01",
                              f"{next_year:04d}-{next_month:02d}-01")
    result = client.wait_for_export(job["id"])
    if result["status"] != "done":
        print("Export failed", file=sys.stderr)
        return 1
    print(result["download_url"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
