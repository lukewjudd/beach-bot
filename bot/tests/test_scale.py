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
    h.update(temperature_2m=28, temperature_2m_land=28, sea_surface_temperature=24, wind_speed_10m=4)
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


def test_water_temperature_is_a_slope_cold_costs_and_warm_earns():
    from beach_bot.scoring import water_points

    temps = [14 + i / 10 for i in range(0, 100)]
    pts = [water_points(t, 20) for t in temps]
    assert all(b >= a for a, b in zip(pts, pts[1:], strict=False))  # warmer is never worse
    assert abs(water_points(22.1, 20) - water_points(21.9, 20)) < 1  # no steps: 22° isn't a line
    assert water_points(15, 20) <= -10 < 0 == water_points(19, 20) < water_points(23, 20) == 10


def test_cold_water_is_refreshing_on_a_hot_day_but_warm_water_still_wins():
    from beach_bot.scoring import water_points

    assert water_points(17, 30) > water_points(17, 20)  # costs half as much on a hot day
    assert water_points(15, 30) < -5  # but freezing still bites
    assert water_points(21, 30) == water_points(21, 20) < water_points(23, 30)
