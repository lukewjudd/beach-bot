"""A perfect hour is 100 (10/10) at any beach or pool, and snorkelling never changes a swim's score (R-SC1)."""

import math
from dataclasses import replace
from datetime import date

from conftest import make_forecast

from beach_bot.beaches import BEACHES, POOLS
from beach_bot.reports import Reports
from beach_bot.scoring import score_pool_hour, score_swim_hour, whole_points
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
    return whole_points(fn(spot, T, hours[T], ctx, Reports(), DAY)[0])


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


def test_cloud_costs_on_a_curve_and_high_cloud_barely_counts():
    from beach_bot.scoring import CLOUD_COST, cloud_cost

    sky = lambda low=0, mid=0, high=0: {"cloud_cover_low": low, "cloud_cover_mid": mid, "cloud_cover_high": high}  # noqa: E731
    costs = [cloud_cost(sky(low=c), 20) for c in range(0, 101, 5)]
    assert all(b >= a for a, b in zip(costs, costs[1:], strict=False))  # more cloud never costs less
    assert cloud_cost(sky(low=100), 20) == CLOUD_COST  # a full grey sky
    assert cloud_cost(sky(low=50), 20) < 1  # partly cloudy takes little (Kasten and Czeplak)
    assert cloud_cost(sky(high=100), 20) < 0.5  # a sheet of cirrus: the sun still gets through
    assert cloud_cost(sky(low=100), 30) == CLOUD_COST / 2  # a hot day halves it


def test_rain_chance_costs_on_a_slope():
    from beach_bot.scoring import RAIN_COST, rain_share

    assert rain_share({"precipitation_probability": 20}) == 0
    assert RAIN_COST * rain_share({"precipitation_probability": 40}) == RAIN_COST / 2
    assert rain_share({"precipitation_probability": 39}) < rain_share({"precipitation_probability": 41})
    assert rain_share({"precipitation_probability": 10, "precipitation": 0.5}) == 1  # it's raining


def test_calm_water_is_a_slope():
    from beach_bot.scoring import CALM_POINTS, slope

    heights = [i / 100 for i in range(0, 151)]
    pts = [slope(CALM_POINTS, hb) for hb in heights]
    assert all(b <= a for a, b in zip(pts, pts[1:], strict=False))  # more wave is never calmer
    assert slope(CALM_POINTS, 0.2) == 15 and abs(slope(CALM_POINTS, 0.65)) < 1e-9 and slope(CALM_POINTS, 1.1) == -20
    assert abs(slope(CALM_POINTS, 0.505) - slope(CALM_POINTS, 0.495)) < 1  # 0.5m is not a line any more


def test_clean_waves_count_smaller_but_are_no_safer():
    from beach_bot.scoring import swim_parts

    bronte = next(b for b in BEACHES if b.name == "Bronte")

    def parts(period, wind_dir, height=1.0):
        def sea(t, h):
            h.update(wave_height=height, swell_wave_height=height, swell_wave_direction=100, swell_wave_period=period)
            h.update(wave_period=period, wind_speed_10m=14, wind_gusts_10m=20, wind_direction_10m=wind_dir)
            return h

        hours, _ = make_forecast(DAY, sea)
        return swim_parts(bronte, T, hours[T], Context(hours), Reports(), DAY)

    clean, notes, _ = parts(13, 280)  # long-period groundswell under an offshore westerly
    messy, _, _ = parts(6, 100)  # short wind swell under an onshore easterly, same height offshore
    assert clean["Calm water"] > messy["Calm water"] + 10
    assert "clean waves" in notes
    _, _, nogo = parts(13, 280, height=3.0)  # big and clean is still too big
    assert nogo


def test_chop_slides_with_wind_speed_and_angle():
    from beach_bot.scoring import chop_points

    assert chop_points(7, 90, 90) == 0  # glassy
    assert abs(chop_points(15.1, 90, 90) - chop_points(14.9, 90, 90)) < 1  # 15 km/h isn't a line
    assert abs(chop_points(18, 46, 90) - chop_points(18, 44, 90)) < 1  # nor is 45° off onshore
    assert chop_points(18, 90, 90) > chop_points(18, 180, 90) > chop_points(18, 270, 90) == 0  # on, side, off
    speeds = [chop_points(v / 2, 90, 90) for v in range(0, 90)]
    assert all(b >= a for a, b in zip(speeds, speeds[1:], strict=False))


def test_clovelly_says_high_or_low_tide_but_scores_the_same():
    from dataclasses import replace as copy

    from beach_bot.scoring import swim_parts

    clovelly = next(b for b in BEACHES if b.name == "Clovelly")

    def tides(t, h):
        hr = int(t[11:13]) + int(t[8:10]) * 24
        h["sea_level_height_msl"] = math.cos(2 * math.pi * (hr - 10) / 12.4)  # high at 10am on day 0
        return h

    hours, _ = make_forecast(DAY, tides)
    ctx = Context(hours)
    out = {}
    for t in hours:
        if t.startswith("2026-01-14"):
            parts, notes, _ = swim_parts(clovelly, t, hours[t], ctx, Reports(), DAY)
            plain, _, _ = swim_parts(copy(clovelly, tide_note=False), t, hours[t], ctx, Reports(), DAY)
            assert parts == plain  # a label, no points
            out[t[11:13]] = [n for n in notes if "tide" in n]
    assert any(v == ["high tide"] for v in out.values()) and any(v == ["low tide"] for v in out.values())
    assert any(v == [] for v in out.values())  # mid tide says nothing


def test_north_bondi_shelter_grows_with_the_wind_and_a_southerly_is_just_chop():
    from beach_bot.geo import sector_share
    from beach_bot.scoring import swim_parts

    bondi = next(b for b in BEACHES if b.name == "Bondi (north end)")
    plain = replace(bondi, wind_shelter=None)

    def rule(speed, direction):  # what the beach's own wind rules add at this wind
        def w(t, h):
            h.update(wind_speed_10m=speed, wind_gusts_10m=speed + 5, wind_direction_10m=direction)
            return h

        hours, _ = make_forecast(DAY, w)
        ctx = Context(hours)
        wind = [swim_parts(x, T, hours[T], ctx, Reports(), DAY)[0]["Wind"] for x in (bondi, plain)]
        return wind[0] - wind[1]

    assert abs(rule(6, 30)) < 0.01  # Ben Buckler's shelter is worth nothing on a glassy day
    assert abs(rule(25, 30) - 10) < 0.01  # and the full 10 in a proper north-easter
    assert 0 < rule(12, 30) < 10
    assert abs(rule(20, 180)) < 0.01  # a southerly costs its chop, nothing more (R-W7 is gone)
    assert abs(sector_share(69, (0, 70)) - sector_share(71, (0, 70))) < 0.1  # no edge at 70°
