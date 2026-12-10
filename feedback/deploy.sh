#!/usr/bin/env bash
# Deploys the site's feedback box (main.py) as a Cloud Run service, and its private bucket. Safe to re-run.
#   feedback/deploy.sh
set -euo pipefail
cd "$(dirname "$0")"
[[ -f ../.env ]] && { set -a; source ../.env; set +a; }
export CLOUDSDK_ACTIVE_CONFIG_NAME=${GCLOUD_CONFIG:-beach}  # the personal gcloud profile, whatever's active

PROJECT=${PROJECT:-${PROJECT_ID:?set PROJECT_ID in .env}}
REGION=${REGION:-us-central1}  # free tier
SA_NAME=beach-feedback
SA="$SA_NAME@$PROJECT.iam.gserviceaccount.com"
BUCKET="$PROJECT-feedback"  # private: only you read it (read.sh)
g() { gcloud --project "$PROJECT" --quiet "$@"; }

echo "→ Service account, with no rights but adding to the bucket"
g iam service-accounts describe "$SA" >/dev/null 2>&1 \
  || g iam service-accounts create "$SA_NAME" --display-name "Beach bot feedback"

echo "→ Private bucket"
g storage buckets describe "gs://$BUCKET" >/dev/null 2>&1 \
  || g storage buckets create "gs://$BUCKET" --location "$REGION" --uniform-bucket-level-access \
    --public-access-prevention
g storage buckets add-iam-policy-binding "gs://$BUCKET" --member "serviceAccount:$SA" \
  --role roles/storage.objectCreator >/dev/null

echo "→ Building and deploying"
# One instance at most, so main.py's limits hold for everyone; scales to nothing when idle
g run deploy beach-feedback --source . --region "$REGION" --service-account "$SA" \
  --set-env-vars "BUCKET=$BUCKET" --allow-unauthenticated \
  --max-instances 1 --min-instances 0 --concurrency 10 --cpu 1 --memory 256Mi --timeout 10

echo "→ No request log (it would hold senders' addresses)"
FILTER="resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"beach-feedback\" AND log_id(\"run.googleapis.com/requests\")"
g logging sinks describe _Default --format "value(exclusions[].name)" | grep -q feedback-requests \
  || g logging sinks update _Default --add-exclusion "name=feedback-requests,filter=$FILTER"

echo "Done: $(g run services describe beach-feedback --region "$REGION" --format 'value(status.url)')"
