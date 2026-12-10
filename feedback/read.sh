#!/usr/bin/env bash
# The newest feedback, newest last:  feedback/read.sh [how many, default 20]
set -euo pipefail
cd "$(dirname "$0")"
[[ -f ../.env ]] && { set -a; source ../.env; set +a; }
export CLOUDSDK_ACTIVE_CONFIG_NAME=${GCLOUD_CONFIG:-beach}
BUCKET="${PROJECT:-${PROJECT_ID:?set PROJECT_ID in .env}}-feedback"
for f in $(gcloud storage ls "gs://$BUCKET/**" | sort | tail -n "${1:-20}"); do
  gcloud storage cat "$f" | python3 -c 'import json, sys; n = json.load(sys.stdin); print(n["time"], n["page"]); print("  " + n["message"]); print()'
done
