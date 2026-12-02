#!/usr/bin/env bash
# Deploys the beach bot as a Cloud Run Job, run by Cloud Scheduler every hour at a quarter past, Sydney time.
# Safe to re-run: it updates whatever already exists.
#
# Settings come from .env (PROJECT_ID, CALENDAR_ID, and CALENDAR_ID_NORTH once the northern beaches have a
# calendar) or the environment:
#   ./deploy.sh
set -euo pipefail
cd "$(dirname "$0")"
[[ -f .env ]] && { set -a; source .env; set +a; }
# Always use the personal gcloud profile, whatever is active in the shell
export CLOUDSDK_ACTIVE_CONFIG_NAME=${GCLOUD_CONFIG:-beach}

PROJECT=${PROJECT:-${PROJECT_ID:?set PROJECT_ID in .env to your personal Google Cloud project id}}
CALENDAR_ID=${CALENDAR_ID:?set CALENDAR_ID to the Beach calendar id}
CALENDAR_ID_NORTH=${CALENDAR_ID_NORTH:-}  # optional: without it the northern beaches are scored but not posted
REGION=${REGION:-us-central1}   # free tier region; the schedule still runs on Sydney time
SA_NAME=beach-bot
SA="$SA_NAME@$PROJECT.iam.gserviceaccount.com"
BUCKET="$PROJECT-scores-syd"     # public: holds scores.json for the map site
BUCKET_REGION=australia-southeast1  # Sydney, next to the people loading it (~20ms vs ~600ms from the US)

ACCOUNT=$(gcloud config get-value account 2>/dev/null)
echo "Deploying to project '$PROJECT' as $ACCOUNT"
g() { gcloud --project "$PROJECT" --quiet "$@"; }

# It deploys the working tree as it is, so check it first: a failing test stops the deploy
echo "→ Tests"
(cd bot && uv run --locked pytest -q)

echo "→ Enabling APIs"
g services enable run.googleapis.com cloudscheduler.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com calendar-json.googleapis.com

echo "→ Service account"
g iam service-accounts describe "$SA" >/dev/null 2>&1 \
  || g iam service-accounts create "$SA_NAME" --display-name "Beach bot"

echo "→ Build permissions"
# New projects build as the compute default account, which starts with no rights to build
NUMBER=$(g projects describe "$PROJECT" --format "value(projectNumber)")
g projects add-iam-policy-binding "$PROJECT" --condition None \
  --member "serviceAccount:$NUMBER-compute@developer.gserviceaccount.com" --role roles/run.builder >/dev/null

echo "→ Public scores bucket"
g storage buckets describe "gs://$BUCKET" >/dev/null 2>&1 \
  || g storage buckets create "gs://$BUCKET" --location "$BUCKET_REGION" --uniform-bucket-level-access
g storage buckets add-iam-policy-binding "gs://$BUCKET" --member allUsers --role roles/storage.objectViewer >/dev/null
g storage buckets add-iam-policy-binding "gs://$BUCKET" --member "serviceAccount:$SA" --role roles/storage.objectAdmin >/dev/null
CORS=$(mktemp)
# Range/Content-Range/ETag let the map read tiles out of the .pmtiles file with byte-range requests
echo '[{"origin": ["*"], "method": ["GET", "HEAD"], "responseHeader": ["Content-Type", "Range", "Content-Range", "ETag"], "maxAgeSeconds": 3600}]' > "$CORS"
g storage buckets update "gs://$BUCKET" --cors-file "$CORS" >/dev/null
rm "$CORS"

echo "→ Map tiles"
# Served from the bucket rather than GitHub Pages: Pages' CDN fetches the whole 4.8MB file on a cache miss
# (~1.6s for the first tile), while the bucket answers every range request directly (~150ms from Sydney)
for tiles in map/*.pmtiles; do  # one extract per region
  g storage cp "$tiles" "gs://$BUCKET/$tiles" \
    --content-type application/octet-stream --cache-control "public, max-age=86400" >/dev/null
done

echo "→ Building and deploying the job"
g run jobs deploy beach-bot --source bot --region "$REGION" \
  --service-account "$SA" \
  --set-env-vars "BEACH_CALENDAR_ID=$CALENDAR_ID,BEACH_CALENDAR_ID_NORTH=$CALENDAR_ID_NORTH,BEACH_BUCKET=$BUCKET" \
  --max-retries 2 --task-timeout 600  # Open-Meteo sometimes hangs for one container: a fresh one gets through

echo "→ Image cleanup"
# Every deploy leaves a ~75 MB image in Artifact Registry, billed past the first 0.5 GB: keep the three newest
# (the running one and two to roll back to) and let the registry delete the rest, about once a day
POLICY=$(mktemp)
cat > "$POLICY" <<'JSON'
[
  {"name": "keep-newest-3", "action": {"type": "Keep"}, "mostRecentVersions": {"keepCount": 3}},
  {"name": "delete-older", "action": {"type": "Delete"}, "condition": {"olderThan": "1d"}}
]
JSON
g artifacts repositories set-cleanup-policies cloud-run-source-deploy --location "$REGION" \
  --policy "$POLICY" --no-dry-run >/dev/null
rm -f "$POLICY"

g run jobs add-iam-policy-binding beach-bot --region "$REGION" \
  --member "serviceAccount:$SA" --role roles/run.invoker >/dev/null

echo "→ Schedule"
SCHED=(--location "$REGION" --schedule "15 * * * *" --time-zone "Australia/Sydney"
  --uri "https://run.googleapis.com/v2/projects/$PROJECT/locations/$REGION/jobs/beach-bot:run"
  --http-method POST --oauth-service-account-email "$SA")
g scheduler jobs create http beach-bot-schedule "${SCHED[@]}" 2>/dev/null \
  || g scheduler jobs update http beach-bot-schedule "${SCHED[@]}"

echo
echo "Done. Share the Beach calendar with $SA (Make changes to events), then test it:"
echo "  gcloud --project $PROJECT run jobs execute beach-bot --region $REGION --wait"
