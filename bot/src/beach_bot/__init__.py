"""Beach bot: scores Sydney's beaches, pools and surf breaks (eastern suburbs and northern beaches) for each
morning, midday and evening session this week and next, publishes the scores for the map site, and keeps a
shared Google Calendar in sync.

Rules come from beach-knowledge.md and northern-beaches-knowledge.md (rule ids like R-W1 refer to them).

Usage:
  beach-bot                      # dry run: print the scored sessions
  beach-bot --all                # and the full report for each
  beach-bot --json DIR           # also write scores-<region>.json to DIR
  beach-bot --sync               # update Google Calendar and upload the scores

--sync reads env vars:
  BEACH_BUCKET                   the public scores bucket
  BEACH_CALENDAR_ID              the eastern suburbs' calendar
  BEACH_CALENDAR_ID_NORTH        the northern beaches' (optional)
  GOOGLE_SERVICE_ACCOUNT_JSON    a key, for local runs only (on Cloud Run the job's own account is used)
"""
