#!/usr/bin/env sh
# curl examples for the AutoLogg customer API.
# Usage: export AUTOLOGG_API_KEY=al_live_...   (never put the key into a file you commit)
#        sh curl/examples.sh
set -eu

BASE="https://api.autologg.com/public/v1"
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

# Trips of a month
curl -sS -H "$AUTH" "$BASE/trips?from=2026-11-01&to=2026-11-30&vehicle_id=123"

# Assign a trip (business trip needs partner AND purpose); Idempotency-Key makes retries safe
curl -sS -X PATCH -H "$AUTH" -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s)" \
  -d '{"type":"business","partner":"ACME GmbH","purpose":"Customer meeting"}' \
  "$BASE/trips/TRIP_ID"

# Partners
curl -sS -H "$AUTH" "$BASE/partners"

# Reservations
curl -sS -H "$AUTH" "$BASE/reservations?vehicle_id=123&from=2026-12-01&to=2026-12-31"
curl -sS -X POST -H "$AUTH" -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s)" \
  -d '{"vehicle_id":123,"start_time":"2026-12-01T08:00:00Z","end_time":"2026-12-01T17:00:00Z"}' \
  "$BASE/reservations"
curl -sS -X DELETE -H "$AUTH" "$BASE/reservations/RESERVATION_ID"

# Export (async): create, then poll
curl -sS -X POST -H "$AUTH" -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s)" \
  -d '{"format":"csv","from":"2026-11-01","to":"2026-11-30"}' \
  "$BASE/exports"
curl -sS -H "$AUTH" "$BASE/exports/EXPORT_ID"

# Alternatives to the Bearer header (equivalent):
#   -H "X-API-Key: $AUTOLOGG_API_KEY"
#   -u "key:$AUTOLOGG_API_KEY"        (Basic auth, password = key)
