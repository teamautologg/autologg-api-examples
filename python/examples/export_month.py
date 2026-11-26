"""Create a monthly export and print the download link.

Usage:  python examples/export_month.py 2026-11 [csv|xlsx|pdf]
The download link is short-lived; download the file right away.
"""

import calendar
import sys

from autologg_api import AutoLoggClient


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    year, month = (int(p) for p in sys.argv[1].split("-"))
    fmt = sys.argv[2] if len(sys.argv) > 2 else "csv"
    last_day = calendar.monthrange(year, month)[1]
    client = AutoLoggClient()
    job = client.create_export(fmt, f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}")
    result = client.wait_for_export(job["id"])
    if result["status"] != "done":
        print("Export failed", file=sys.stderr)
        return 1
    print(result["download_url"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
