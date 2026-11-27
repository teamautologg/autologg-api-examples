#!/usr/bin/env sh
# curl examples for the AutoLogg customer API (read trips, create exports).
# Usage: export AUTOLOGG_API_KEY=al_live_...   (never put the key into a file you commit)
#        sh curl/examples.sh
set -eu

BASE="https://api.autologg.com/v2/public/v1"
: "${AUTOLOGG_API_KEY:?Set AUTOLOGG_API_KEY first}"
AUTH="Authorization: Bearer ${AUTOLOGG_API_KEY}"

# Who am I, which limits apply?
curl -sS -H "$AUTH" "$BASE/me"

# Open trips, page 1 ("total" in the answer is the number of open trips)
curl -sS -H "$AUTH" "$BASE/trips?open=true&page=1&page_size=50"

# Only the number of open trips
curl -sS -H "$AUTH" "$BASE/trips?open=true&page_size=1"

# Trips of a month (from/to: a date like 2026-11-01 or ISO 8601; whole days (Europe/Vienna), filter on the trip start)
curl -sS -H "$AUTH" "$BASE/trips?from=2026-11-01&to=2026-12-01&vehicle_id=123"

# One trip
curl -sS -H "$AUTH" "$BASE/trips/TRIP_ID"

# Direct download for exactly ONE vehicle (max. 93 days; format csv, xlsx or pdf).
# A CSV up to 4 MB arrives directly, everything else via 303 to a 15-minute download link.
# -L follows the link; with the key as "Authorization: Bearer" curl does not send it on to the link.
curl -sS -L -o fahrten.csv -H "$AUTH" \
  "$BASE/exports/download?vehicle_id=123&format=csv&from=2026-11-01&to=2026-12-01"

# Export (async, for several vehicles or longer periods): create, then poll until "status" is "done"
# (download_url is valid for 15 minutes).
# The period is whole calendar days (Europe/Vienna) and "to" is exclusive: this is November 2026.
curl -sS -X POST -H "$AUTH" -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s)" \
  -d '{"format":"csv","from":"2026-11-01","to":"2026-12-01"}' \
  "$BASE/exports"
curl -sS -H "$AUTH" "$BASE/exports/EXPORT_ID"

# Alternatives to the Bearer header (equivalent, but not with -L downloads):
#   -H "X-API-Key: $AUTOLOGG_API_KEY"
#   -u "key:$AUTOLOGG_API_KEY"        (Basic auth, password = key)
#
# Limits: on HTTP 429 wait for the seconds in the Retry-After header. The WAF answers with
# 429 + Retry-After as well when one IP address makes too many calls.
