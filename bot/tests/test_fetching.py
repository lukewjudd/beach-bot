"""Fetching: a hung or failing feed costs a short wait, not the whole run."""

from datetime import datetime

import pytest
import requests

from beach_bot import forecast
from beach_bot.config import TZ


class Answer:
    def __init__(self, status, body=None):
        self.status_code = status
        self.body = body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code}")

    def json(self):
        return self.body


@pytest.fixture
def server(monkeypatch):
    """A fake server answering each call in turn, without the waits between tries."""
    calls = []

    def serve(*answers):
        def get(url, **kw):
            calls.append(kw.get("timeout"))
            a = answers[len(calls) - 1]
            if isinstance(a, Exception):
                raise a
            return a

        monkeypatch.setattr(forecast.requests, "get", get)
        return calls

    monkeypatch.setattr(forecast.time, "sleep", lambda s: None)
    monkeypatch.setattr(forecast, "_DOWN", {})
    return serve


def test_a_hung_request_is_tried_again_with_a_short_timeout(server):
    calls = server(requests.ReadTimeout("hung"), Answer(200, {"ok": 1}))
    assert forecast.fetch_json("https://api.open-meteo.com/v1/forecast", {}) == {"ok": 1}
    assert calls == [forecast.LIVE_TIMEOUT, forecast.LIVE_TIMEOUT]


def test_a_server_error_is_tried_again_but_gives_up_after_three(server):
    calls = server(Answer(502), Answer(503), Answer(500))
    with pytest.raises(requests.HTTPError):
        forecast.fetch_json("https://api.open-meteo.com/v1/forecast", {})
    assert len(calls) == 3


def test_a_host_that_hangs_every_try_is_down_for_the_rest_of_the_run(server):
    calls = server(*[requests.ReadTimeout("hung")] * 3)
    for url in ("https://api.open-meteo.com/v1/forecast", "https://api.open-meteo.com/v1/forecast?again"):
        with pytest.raises(requests.ReadTimeout):  # the second fails at once: the run ends and Cloud Run retries
            forecast.fetch_json(url, {})
    assert len(calls) == 3


def test_too_many_requests_is_not_tried_again(server):
    calls = server(Answer(429), Answer(200, {}))
    with pytest.raises(requests.HTTPError):
        forecast.fetch_json("https://api.beachwatch.nsw.gov.au/public/sites/geojson", {})
    assert len(calls) == 1


def test_a_buoy_outage_is_remembered_for_the_run(server, monkeypatch):
    monkeypatch.setattr(forecast, "_RUN", {})
    calls = server(requests.ConnectTimeout("down"), Answer(503))
    now = datetime(2026, 12, 2, 10, 15, tzinfo=TZ)
    assert forecast.buoy_readings({"Sydney"}, now) == []
    assert forecast.buoy_readings({"Sydney"}, now) == []  # the second region: no waiting again
    assert len(calls) == 2


def test_a_feed_both_regions_read_is_fetched_once_a_run(monkeypatch):
    monkeypatch.setattr(forecast, "_RUN", {})
    fetches = []
    get = lambda: fetches.append(1) or {"features": []}  # noqa: E731
    assert forecast.once("beachwatch", "2026-12-02T10", get) == {"features": []}
    assert forecast.once("beachwatch", "2026-12-02T10", get) == {"features": []}
    assert len(fetches) == 1
    forecast.once("beachwatch", "2026-12-02T11", get)  # a new hour: fetched again
    assert len(fetches) == 2
