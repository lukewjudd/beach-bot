"""The hourly run end to end: the saved real forecast in, the scores file out, with a stand-in bucket and calendar.
The bucket is the bot's only memory, so these check what survives from one run to the next, and what a failure
does to it."""

import gzip
import json
import os
import sys
from argparse import Namespace
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from google.api_core.exceptions import NotFound, ServiceUnavailable
from test_calendar import FakeCalendar

from beach_bot import calendar, cli
from beach_bot.beaches import EASTERN
from beach_bot.forecast import Reports


class FakeBucket:
    """Just enough of Cloud Storage: blobs kept as stored (gzipped), and an optional error on every read."""

    def __init__(self):
        self.files = {}
        self.read_error = None

    def bucket(self, name):
        return self

    def blob(self, name):
        bucket = self

        class Blob:
            cache_control = content_encoding = None

            def download_as_bytes(self):
                if bucket.read_error:
                    raise bucket.read_error
                if name not in bucket.files:
                    raise NotFound(name)
                return bucket.files[name]

            def upload_from_string(self, data, content_type):
                bucket.files[name] = data

        return Blob()

    def scores(self, name="scores-eastern.json"):
        return json.loads(gzip.decompress(self.files[name]))


@pytest.fixture
def world(monkeypatch, real_forecast):
    """The saved forecast (Mon 2 Nov 2026) behind load_data, an empty bucket and an empty calendar."""
    hours, sun, beachwatch, now = real_forecast
    bucket, cal = FakeBucket(), FakeCalendar()
    forecast = {"hours": hours}

    def load_data(region, now):
        if forecast.get("down") == region.id:
            raise ConnectionError("forecast down")
        return json.loads(json.dumps(forecast["hours"])), sun, Reports(beachwatch, {}, {}, [])

    monkeypatch.setattr(cli, "load_data", load_data)
    monkeypatch.setattr("google.cloud.storage.Client", lambda: bucket)
    monkeypatch.setattr(calendar, "calendar_service", lambda: cal)
    monkeypatch.setenv("BEACH_BUCKET", "scores")
    monkeypatch.setenv("BEACH_CALENDAR_ID", "cal")
    monkeypatch.delenv("BEACH_CALENDAR_ID_NORTH", raising=False)
    return Namespace(bucket=bucket, cal=cal, forecast=forecast, now=now)


ARGS = Namespace(sync=True, all=False, json=None, region=None)


def test_a_started_session_keeps_the_call_made_before_it_started(world):
    cli.run_region(EASTERN, world.now, ARGS)  # 4:30am: nothing has started
    first = {s["key"]: s for s in world.bucket.scores()["sessions"]}

    # By late morning the forecast has turned windy, but the morning's call stands
    world.forecast["hours"] = {
        t: {**h, "wind_speed_10m": 45.0, "wind_gusts_10m": 60.0} for t, h in world.forecast["hours"].items()
    }
    cli.run_region(EASTERN, world.now + timedelta(hours=7), ARGS)
    second = {s["key"]: s for s in world.bucket.scores()["sessions"]}

    am = next(k for k, s in first.items() if s["date"] == "2026-11-02" and s["key"].endswith("am"))
    assert second[am]["frozen"] and second[am]["scores"] == first[am]["scores"]
    later = next(k for k, s in first.items() if s["date"] == "2026-11-03" and s["key"].endswith("am"))
    assert not second[later].get("frozen") and second[later]["scores"] != first[later]["scores"]


def test_a_failed_read_of_the_last_scores_stops_the_run_rather_than_start_afresh(world):
    cli.run_region(EASTERN, world.now, ARGS)
    before = world.bucket.files["scores-eastern.json"]

    world.bucket.read_error = ServiceUnavailable("storage hiccup")
    with pytest.raises(ServiceUnavailable):
        cli.run_region(EASTERN, world.now + timedelta(hours=7), ARGS)
    assert world.bucket.files["scores-eastern.json"] == before  # the week's frozen calls and logs are intact


def test_one_region_failing_still_updates_the_other_and_fails_the_run(world, monkeypatch):
    world.forecast["down"] = "eastern"
    monkeypatch.setattr(sys, "argv", ["beach-bot", "--sync"])
    monkeypatch.setattr(cli, "datetime", type("D", (), {"now": staticmethod(lambda tz: world.now)}))
    with pytest.raises(SystemExit) as stop:
        cli.main()
    assert "Eastern suburbs" in str(stop.value.code)
    assert "scores-northern.json" in world.bucket.files
    assert "scores-eastern.json" not in world.bucket.files


def test_a_run_with_no_sessions_to_post_still_uploads(world):
    # The marine model has no waves for any hour: nothing gets scored, nothing goes in the calendar
    world.forecast["hours"] = {t: {**h, "wave_height": None} for t, h in world.forecast["hours"].items()}
    cli.run_region(EASTERN, world.now, ARGS)
    assert world.bucket.scores()["sessions"] == []
    assert world.cal.log == []


def test_the_scores_go_up_gzipped(world):
    cli.run_region(EASTERN, datetime.fromisoformat("2026-11-02T04:30:00+11:00"), ARGS)
    assert world.bucket.files["scores-eastern.json"][:2] == b"\x1f\x8b"


SAMPLE = Path(__file__).parents[2] / "web" / "src" / "scores.sample.ts"


def trimmed(data):
    """A real export cut down to a few of everything: two sessions, three spots of each kind, three of any list."""
    keep = {}
    for s in data["spots"]:
        keep.setdefault(s["kind"], [])
        if len(keep[s["kind"]]) < 3:
            keep[s["kind"]].append(s["id"])
    ids, kept = {s["id"] for s in data["spots"]}, {i for v in keep.values() for i in v}

    def cut(x):
        if isinstance(x, dict):
            by_spot = bool(x) and set(x) <= ids
            return {k: cut(v) for k, v in x.items() if not by_spot or k in kept}
        if isinstance(x, list):
            return [cut(v) for v in x[:3]]
        return x

    return {
        **cut(data),
        "spots": [cut(s) for s in data["spots"] if s["id"] in kept],
        "sessions": [cut(s) for s in data["sessions"][:2]],
    }


def test_the_site_types_match_what_the_bot_writes(world):
    """The export of the saved forecast, as a typed constant the site's type-check (tsc, in CI) reads: a field the
    bot writes that web/src/types.ts doesn't know, or a type that doesn't match, fails it. When the export
    changes on purpose, rewrite the sample with UPDATE_SAMPLE=1 and check web/ type-checks."""
    cli.run_region(EASTERN, world.now, ARGS)
    cli.run_region(EASTERN, world.now + timedelta(hours=7), ARGS)  # frozen sessions and the logs too
    sample = (
        "// Written by bot/tests/test_run.py from a real export (trimmed): type-checked against Scores, never loaded\n"
        'import type { Scores } from "./types";\n\n'
        f"export const sample: Scores = {json.dumps(trimmed(world.bucket.scores()), indent=1, ensure_ascii=False)};\n"
    )
    if os.environ.get("UPDATE_SAMPLE"):
        SAMPLE.write_text(sample)
    assert SAMPLE.read_text() == sample, "the export changed: rerun with UPDATE_SAMPLE=1, then type-check web/"
