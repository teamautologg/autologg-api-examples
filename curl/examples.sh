#!/usr/bin/env sh
# curl examples for the AutoLogg customer API.
# Usage: export AUTOLOGG_API_KEY=al_live_...   (never put the key into a file you commit)
#        sh curl/examples.sh
set -eu

BASE="https://api.autologg.com/v2/public/v1"
: "${AUTOLOGG_API_KEY:?Set AUTOLOGG_API_KEY first}"
AUTH="Authorization: Bearer ${AUTOLOGG_API_KEY}"

# Who am I, which limits apply?
curl -sS -H "$AUTH" "$BASE/me"

# Vehicles
curl -sS -H "$AUTH" "$BASE/vehicles"

# Vehicle status (odometer, open trips, reservations) - replace 123 with a vehicle id
curl -sS -H "$AUTH" "$BASE/vehicles/123/status"

# Open trips, page 1
curl -sS -H "$AUTH" "$BASE/trips?open=true&page=1&page_size=50"

# Trips of a month (from/to: ISO 8601 in UTC, filter on the trip start)
curl -sS -H "$AUTH" "$BASE/trips?from=2026-11-01T00:00:00Z&to=2026-12-01T00:00:00Z&vehicle_id=123"

# Assign a trip: type is business, private or commute (mixed trips and gaps: in the app, 422).
# A business trip needs partner AND purpose; Idempotency-Key makes retries safe
curl -sS -X PATCH -H "$AUTH" -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s)" \
  -d '{"type":"business","partner":"ACME GmbH","purpose":"Customer meeting"}' \
  "$BASE/trips/TRIP_ID"

# Partners (of your own trips, last 12 months, most frequent first)
curl -sS -H "$AUTH" "$BASE/partners"

# Reservations
curl -sS -H "$AUTH" "$BASE/reservations?vehicle_id=123&from=2026-12-01T00:00:00Z&to=2026-12-31T00:00:00Z"
curl -sS -X POST -H "$AUTH" -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s)" \
  -d '{"vehicle_id":123,"start_time":"2026-12-01T08:00:00Z","end_time":"2026-12-01T17:00:00Z",
          "type":"business","partner":"ACME GmbH","purpose":"Customer meeting"}' \
  "$BASE/reservations"
# Change only some fields of a reservation
curl -sS -X PATCH -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"end_time":"2026-12-01T18:00:00Z"}' "$BASE/reservations/RESERVATION_ID"
curl -sS -X DELETE -H "$AUTH" "$BASE/reservations/RESERVATION_ID"

# Export (async): create, then poll until "status" is "done" (download_url is valid for 15 minutes).
# The period is whole UTC days and "to" is exclusive: this is November 2026.
curl -sS -X POST -H "$AUTH" -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s)" \
  -d '{"format":"csv","from":"2026-11-01T00:00:00Z","to":"2026-12-01T00:00:00Z"}' \
  "$BASE/exports"
curl -sS -H "$AUTH" "$BASE/exports/EXPORT_ID"

# Alternatives to the Bearer header (equivalent):
#   -H "X-API-Key: $AUTOLOGG_API_KEY"
#   -u "key:$AUTOLOGG_API_KEY"        (Basic auth, password = key)
#
# Limits: on HTTP 429 wait for the seconds in the Retry-After header. The WAF answers with
# 429 + Retry-After as well when one IP address makes too many calls.
