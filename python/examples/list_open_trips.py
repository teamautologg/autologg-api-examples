"""List all open trips (trips that still need to be assigned in the app).

Usage:  AUTOLOGG_API_KEY=al_live_... python examples/list_open_trips.py [vehicle_id]
"""

import sys

from autologg_api import AutoLoggClient


def main() -> None:
    client = AutoLoggClient()
    filters = {"open": True}
    if len(sys.argv) > 1:
        filters["vehicle_id"] = int(sys.argv[1])
    count = 0
    for trip in client.iter_trips(**filters):
        count += 1
        print(f"{trip['id']}  {trip['start_time']}  {trip.get('start_address')} -> "
              f"{trip.get('end_address')}  {trip.get('distance_km')} km")
    print(f"{count} open trip(s)")


if __name__ == "__main__":
    main()
