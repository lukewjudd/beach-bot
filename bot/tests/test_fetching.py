"""Fetching: a hung or failing feed costs a short wait, not the whole run."""

import pytest
import requests

from beach_bot import forecast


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
    return serve


def test_a_hung_request_is_tried_again_with_a_short_timeout(server):
    calls = server(requests.ReadTimeout("hung"), Answer(200, {"ok": 1}))
    assert forecast.fetch_json("https://api.open-meteo.com/v1/forecast", {}) == {"ok": 1}
    assert calls == [forecast.LIVE_TIMEOUT, forecast.LIVE_TIMEOUT]


def test_a_server_error_is_tried_again_but_gives_up_after_three(server):
    calls = server(Answer(502), Answer(503), Answer(503))
    with pytest.raises(requests.HTTPError):
        forecast.fetch_json("https://api.open-meteo.com/v1/forecast", {})
    assert len(calls) == 3


def test_too_many_requests_is_not_tried_again(server):
    calls = server(Answer(429), Answer(200, {}))
    with pytest.raises(requests.HTTPError):
        forecast.fetch_json("https://api.beachwatch.nsw.gov.au/public/sites/geojson", {})
    assert len(calls) == 1


def test_a_buoy_outage_is_remembered_for_the_run(server, monkeypatch):
    monkeypatch.setattr(forecast, "_BUOYS", {})
    calls = server(requests.ConnectTimeout("down"), Answer(503))
    assert forecast._buoy_features("2026-12-02T10") is None
    assert forecast._buoy_features("2026-12-02T10") is None  # the second region: no waiting again
    assert len(calls) == 2
