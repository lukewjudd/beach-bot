"""A perfect hour is 100 (10/10) at any beach or pool, and snorkelling never changes a swim's score (R-SC1)."""

from dataclasses import replace
from datetime import date

from conftest import make_forecast

from beach_bot.beaches import BEACHES, POOLS
from beach_bot.reports import Reports
from beach_bot.scoring import score_pool_hour, score_swim_hour
from beach_bot.series import Context

DAY = date(2026, 1, 14)
T = "2026-01-14T10:00"


def perfect(t, h):
    h.update(temperature_2m=28, temperature_2m_land=28, sea_surface_temperature=23, wind_speed_10m=4)
    h.update(wind_gusts_10m=8, wave_height=0.3, precipitation=0, precipitation_probability=0, cloud_cover=10)
    return h


def score(spot):
    hours, _ = make_forecast(DAY, perfect)
    ctx = Context(hours)
    fn = score_pool_hour if spot in POOLS else score_swim_hour
    return fn(spot, T, hours[T], ctx, Reports(), DAY)[0]


def test_a_perfect_hour_is_100_at_a_beach_and_at_a_pool():
    assert score(next(b for b in BEACHES if b.name == "Coogee")) == 100
    assert score(next(p for p in POOLS if p.name == "Mahon Pool")) == 100


def test_snorkelling_is_a_label_not_points():
    clovelly = next(b for b in BEACHES if b.name == "Clovelly")
    assert score(clovelly) == score(replace(clovelly, snorkel=False))
