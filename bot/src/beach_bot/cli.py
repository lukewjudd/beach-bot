"""Command line: `beach-bot` (dry run), `beach-bot --sync` (calendar + bucket)."""

import argparse
import json
import os
import sys
import traceback
from datetime import datetime, timedelta

from .beaches import REGIONS
from .calendar import event_body, sync
from .config import DAYS_AHEAD, TZ
from .export import export_scores
from .forecast import load_data
from .history import keep_this_week
from .series import Context
from .sessions import build_sessions, score_session
from .storage import load_previous, upload_scores


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sync", action="store_true", help="write to Google Calendar and upload to the bucket")
    ap.add_argument("--all", action="store_true", help="print the full report for every session")
    ap.add_argument("--json", metavar="DIR", help="also write each region's scores-<region>.json here")
    ap.add_argument("--region", help="just this region (eastern, northern)")
    args = ap.parse_args()

    now = datetime.now(TZ)
    failed = []
    for region in REGIONS:
        if args.region and region.id != args.region:
            continue
        print(f"== {region.name}")
        # One region failing (a feed down, a bad answer) still lets the other update; the run then fails, so
        # Cloud Run tries again
        try:
            run_region(region, now, args)
        except Exception:
            traceback.print_exc()
            failed.append(region.name)
    if failed:
        sys.exit(f"failed: {', '.join(failed)}")


def run_region(region, now, args):
    hours, sun, reports = load_data(region, now)
    ctx = Context(hours)
    # The site shows this week and next, Monday to Sunday; only sessions the swell forecast reaches get scored
    # (missing swell would read as dead calm)
    next_sunday = now.date() + timedelta(days=13 - now.weekday())
    days = [now.date() + timedelta(days=o) for o in range((next_sunday - now.date()).days + 1)]
    days = [d for d in days if d.isoformat() in sun]
    sessions = [
        s
        for s in build_sessions(hours, sun, now, days, region)
        if all(hours[t].get("wave_height") is not None for t in s.hours)
    ]
    for sess in sessions:
        score_session(sess, hours, ctx, reports, now.date())
    # The calendar only gets the next couple of days: further out the forecast isn't good enough to plan on
    soon = [s for s in sessions if s.day <= now.date() + timedelta(days=DAYS_AHEAD)]

    for sess in soon:
        flag = "📅" if sess.for_calendar else "✅" if sess.is_good else "  "  # calendar-worthy, worth it
        swim = sess.best_swim
        surf = sess.surf[0] if sess.surf else None
        print(
            f"{flag} {sess.start:%a %d %b} {sess.slot}  "
            f"swim: {swim.spot.name if swim else '-'} {swim.score if swim else ''}  "
            f"surf: {surf.spot.name + ' ' + str(surf.score) if surf else '-'}"
        )
        if sess.for_calendar or args.all:
            title, desc = event_body(sess, hours, ctx, reports, now.date())
            print(f"     → {title}")
            print("       " + desc.replace("\n", "\n       "))

    name = f"scores-{region.id}.json"
    path = os.path.join(args.json, name) if args.json else None
    bucket = os.environ.get("BEACH_BUCKET") if args.sync else None
    if bucket:
        previous = load_previous(bucket, name)
    elif path and os.path.exists(path):  # local runs carry forward from the last local file
        with open(path) as f:
            previous = json.load(f)
    else:
        previous = None

    # Each region has its own calendar; one without an id set yet just isn't posted
    cal = os.environ.get(region.calendar_env)
    posted = None
    if args.sync and cal:
        posted = sync(soon, hours, ctx, reports, now, cal, doubted=(previous or {}).get("calendar_doubted", []))
    if args.sync and not cal:
        print(f"no {region.calendar_env} set: {region.name} isn't posted to a calendar")
    data = export_scores(sessions, hours, ctx, reports, now, posted, sun, region)
    if posted is not None:  # sessions kept in an event on one run's grace: out next run if they're still down
        data["calendar_doubted"] = sorted(posted.doubted)
    data = keep_this_week(data, previous, now)
    if path:
        with open(path, "w") as f:
            json.dump(data, f, indent=1)
    if bucket:
        upload_scores(data, bucket, name)


if __name__ == "__main__":
    main()
