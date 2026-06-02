#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
EPISODE_ID="${EPISODE_ID:-EP-0001}"

curl "$BASE_URL/core/episodes/$EPISODE_ID/evidence-summary"
