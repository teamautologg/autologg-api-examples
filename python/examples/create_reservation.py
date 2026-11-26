"""Create a reservation.

Usage:  python examples/create_reservation.py <vehicle_id> 2026-12-01T08:00:00Z 2026-12-01T17:00:00Z ["Note"]
Times are ISO 8601 in UTC.
"""

import sys

from autologg_api import AutoLoggClient


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    vehicle_id, start, end = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    fields = {"vehicle_id": vehicle_id, "start_time": start, "end_time": end}
    if len(sys.argv) > 4:
        fields["comment"] = sys.argv[4]
    reservation = AutoLoggClient().create_reservation(**fields)
    print(f"Reservation created: {reservation.get('id')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
