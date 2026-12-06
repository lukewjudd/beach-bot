"""Wind on a swim (R-W8): chop on the water, chill on your skin, sand on the beach. Only the chill eases when
it's warm, and only up to a fresh breeze."""

from datetime import date

from conftest import make_forecast

from beach_bot.beaches import BEACHES
from beach_bot.reports import Reports
from beach_bot.scoring import swim_parts
from beach_bot.series import Context

DAY = date(2026, 11, 4)
CLOVELLY = next(b for b in BEACHES if b.name == "Clovelly")
T = "2026-11-04T15:00"


def wind_points(temp, speed, gust, direction=270, humidity=None):
    def weather(t, h):
        if humidity is not None:
            h.update(relative_humidity_2m=humidity, relative_humidity_2m_land=humidity)
        h.update(
            temperature_2m=temp,
            temperature_2m_land=temp,
            wind_speed_10m=speed,
            wind_gusts_10m=gust,
            wind_direction_10m=direction,
        )
        return h

    hours, _ = make_forecast(DAY, weather)
    parts, notes, _ = swim_parts(CLOVELLY, T, hours[T], Context(hours), Reports(), DAY)
    return parts["Wind"], notes


def test_a_breeze_costs_less_on_a_hot_day_than_a_cool_one():
    hot, notes = wind_points(temp=32, speed=20, gust=30)
    cool, _ = wind_points(temp=21, speed=20, gust=30)
    assert hot > cool
    assert "warm wind" in notes


def test_warmth_doesnt_save_a_wild_day():
    hot_wild, _ = wind_points(temp=32, speed=35, gust=60)
    hot_breeze, _ = wind_points(temp=32, speed=20, gust=30)
    assert hot_wild <= hot_breeze - 15  # blowing sand and the chill past 30 km/h aren't eased by warmth


def test_gusts_count_but_dont_stack_a_penalty_on_a_light_wind():
    steady, _ = wind_points(temp=26, speed=13, gust=18)
    gusty, _ = wind_points(temp=26, speed=13, gust=49)
    assert 0 < steady - gusty <= 5


def test_onshore_chop_still_costs_whatever_the_warmth():
    offshore, _ = wind_points(temp=32, speed=20, gust=30, direction=270)
    onshore, _ = wind_points(temp=32, speed=20, gust=30, direction=CLOVELLY.facing)
    assert offshore - onshore >= 15


def test_a_dry_wind_chills_more_than_a_muggy_one():
    dry, _ = wind_points(temp=24, speed=20, gust=30, humidity=30)
    muggy, _ = wind_points(temp=24, speed=20, gust=30, humidity=85)
    assert muggy > dry


def test_tamarama_is_partly_sheltered_from_a_north_easterly():
    tamarama = next(b for b in BEACHES if b.name == "Tamarama")

    def points(direction):
        def weather(t, h):
            h.update(wind_speed_10m=22, wind_gusts_10m=32, wind_direction_10m=direction)
            return h

        hours, _ = make_forecast(DAY, weather)
        parts, _, _ = swim_parts(tamarama, T, hours[T], Context(hours), Reports(), DAY)
        return parts["Wind"]

    assert points(20) - points(180) == 5  # NNE vs S: both cross-shore at a beach facing 100°, only one sheltered
