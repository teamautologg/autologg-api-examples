"""Assign a trip to a type.

A business trip always needs a business partner AND a purpose. The server enforces
this; a missing value comes back as HTTP 422, which is raised as AutoLoggError.

Usage:
  python examples/assign_trip.py <trip_id> private
  python examples/assign_trip.py <trip_id> business --partner "ACME GmbH" --purpose "Customer meeting"
"""

import argparse
import sys

from autologg_api import AutoLoggClient, AutoLoggError


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("trip_id")
    parser.add_argument("type", choices=["business", "private", "commute"],
                        help="mixed trips and gaps cannot be assigned via the API")
    parser.add_argument("--partner")
    parser.add_argument("--purpose")
    parser.add_argument("--comment")
    args = parser.parse_args()

    fields = {"type": args.type}
    for name in ("partner", "purpose", "comment"):
        value = getattr(args, name)
        if value:
            fields[name] = value
    if args.type == "business" and not (args.partner and args.purpose):
        parser.error("a business trip needs --partner and --purpose")

    try:
        trip = AutoLoggClient().update_trip(args.trip_id, **fields)
    except AutoLoggError as err:
        print(f"Error: {err.message} [{err.code}] request_id={err.request_id}", file=sys.stderr)
        return 1
    print(f"Trip {trip['id']} is now: {trip['type']['name']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
