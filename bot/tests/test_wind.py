"""Wind on a swim (R-W8): chop on the water, chill on your skin, sand on the beach. Only the chill eases when
it's warm, and only up to a fresh breeze."""

from datetime import date

from conftest import make_forecast

from beach_bot.beaches import BEACHES
from beach_bot.reports import Reports
from beach_bot.scoring import swim_parts, wind_comfort
from beach_bot.series import Context

DAY = date(2026, 11, 4)
SANDY = next(b for b in BEACHES if b.name == "Coogee")  # an ordinary sandy beach facing east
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
    parts, notes, _ = swim_parts(SANDY, T, hours[T], Context(hours), Reports(), DAY)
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
    onshore, _ = wind_points(temp=32, speed=20, gust=30, direction=SANDY.facing)
    assert offshore - onshore >= 10  # Beaufort force 3-4: wavelets breaking, scattered whitecaps


def test_a_dry_wind_chills_more_than_a_muggy_one():
    dry, _ = wind_points(temp=24, speed=20, gust=30, humidity=30)
    muggy, _ = wind_points(temp=24, speed=20, gust=30, humidity=85)
    assert muggy > dry


def test_tamarama_is_sheltered_from_a_north_easterly_by_measured_fetch():
    from beach_bot.scoring import fetch_share

    tamarama = next(b for b in BEACHES if b.name == "Tamarama")
    # The north cliff: barely any open water upwind in a north-north-easterly, the open sea in an easterly
    # (field report, 3 Dec 2026: calm water in a ~22 km/h NNE)
    assert fetch_share(tamarama, 20) < 0.1
    assert fetch_share(tamarama, 100) > 0.8


def test_a_north_easterly_raises_no_chop_in_clovellys_inlet():
    from beach_bot.scoring import fetch_share

    clovelly = next(b for b in BEACHES if b.name == "Clovelly")
    # The inlet's north wall: no open water upwind (webcam, 8 Dec 2026: lightly rippled in a 24 km/h NE)
    assert fetch_share(clovelly, 45) < 0.05
    assert fetch_share(clovelly, 135) > 0.3  # the mouth opens to the south-east


def test_no_sand_blows_on_clovellys_concrete():
    h = {
        "wind_speed_10m": 35,
        "wind_gusts_10m": 40,
        "wind_direction_10m": 200,
        "temperature_2m": 22,
        "temperature_2m_land": 22,
        "relative_humidity_2m": 60,
        "relative_humidity_2m_land": 60,
    }
    _, sand, _ = wind_comfort(h, 120, [])
    _, concrete, _ = wind_comfort(h, 120, [], sandy=False)
    assert sand > 5 and concrete == 0
