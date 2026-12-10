"""The swell follows the Sydney buoy (R-S11), and each lifeguard beach takes what its lifeguards see (R-S10)."""

import dataclasses

from beach_bot import swell
from beach_bot.beaches import EASTERN
from beach_bot.config import BUOY_BIAS
from beach_bot.forecast import anchor_to_buoy
from beach_bot.scoring import at_beach


def sea(hs=1.2):
    return {
        f"2026-12-10T{k:02d}:00": {
            "wave_height": hs,
            "swell_wave_height": hs,
            "swell_wave_direction": 168,
            "swell_wave_period": 8,
            "wind_wave_height": 0.2,
        }
        for k in range(24)
    } | {
        f"2026-12-12T{k:02d}:00": {"wave_height": hs, "swell_wave_height": hs, "wind_wave_height": 0.2}
        for k in range(24)
    }


def reading(time, hs, buoy="Sydney"):
    return {"buoy": buoy, "time": f"2026-12-10T{time}+11:00", "hs": hs, "period": 10.8, "deg": 168}


def test_a_buoy_at_its_usual_gap_changes_nothing():
    hours = sea()
    anchor_to_buoy(hours, [reading("06:00", round(1.2 * BUOY_BIAS, 3))])
    assert abs(hours["2026-12-10T06:00"]["wave_height"] - 1.2) < 0.01
    assert abs(hours["2026-12-10T12:00"]["swell_wave_height"] - 1.2) < 0.01


def test_a_bigger_sea_than_forecast_shows_now_and_fades():
    hours = sea()
    anchor_to_buoy(hours, [reading("06:00", 1.2 * BUOY_BIAS * 1.5), reading("06:30", 1.2 * BUOY_BIAS * 1.5)])
    now = hours["2026-12-10T06:00"]
    assert abs(now["wave_height"] - 1.8) < 0.01  # the hour the buoy read: all of it
    assert now["wave_height_model"] == 1.2  # kept for the buoy log
    assert abs(now["wind_wave_height"] - 0.3) < 0.01  # every part of the sea
    later = hours["2026-12-10T18:00"]["wave_height"]
    two_days = hours["2026-12-12T06:00"]["wave_height"]
    assert 1.2 < two_days < later < 1.8


def test_no_reading_or_another_buoy_leaves_the_model():
    hours = sea()
    anchor_to_buoy(hours, [])
    anchor_to_buoy(hours, [reading("06:00", 3.0, buoy="Collaroy Narrabeen")])
    assert hours["2026-12-10T06:00"]["wave_height"] == 1.2
    assert "buoy_factor" not in hours["2026-12-10T06:00"]


def test_clovelly_takes_more_of_the_swell_than_the_geometry_gives():
    clovelly = next(b for b in EASTERN.beaches if b.name == "Clovelly")
    h = sea()["2026-12-10T06:00"]
    assert at_beach(h, clovelly) > at_beach(h, dataclasses.replace(clovelly, seen=None))
    # between the anchors it blends, and past them it holds
    assert swell.seen(clovelly, 112.5) == (clovelly.seen["E"] + clovelly.seen["SE"]) / 2
    assert swell.seen(clovelly, 200) == clovelly.seen["S"]
    assert swell.seen(dataclasses.replace(clovelly, seen=None), 90) == 1


def test_clovelly_surges_off_its_walls_at_high_tide():
    """10 Dec 2026: 1.6 m SSE at 11 s, high tide at 9am, a washing machine in the inlet (R-S12)."""
    from datetime import date

    from beach_bot.reports import Reports
    from beach_bot.scoring import swim_parts
    from beach_bot.series import Context

    clovelly = next(b for b in EASTERN.beaches if b.name == "Clovelly")
    base = {
        "wave_height": 1.3,
        "swell_wave_height": 1.2,
        "swell_wave_direction": 168,
        "swell_wave_period": 9,
        "wave_period": 10,
        "wind_speed_10m": 8,
        "wind_direction_10m": 290,
        "wind_gusts_10m": 12,
        "temperature_2m": 25,
        "apparent_temperature": 25,
        "precipitation": 0,
        "precipitation_probability": 0,
        "cloud_cover": 0,
    }
    hours = {
        "2026-12-10T08:00": base | {"sea_level_height_msl": -0.3},
        "2026-12-10T09:00": base | {"sea_level_height_msl": 0.95},
    }
    ctx = Context(hours)

    def calm(t, beach=clovelly):
        parts, notes, _ = swim_parts(beach, t, hours[t], ctx, Reports(), date(2026, 12, 10))
        return parts["Calm water"], notes

    low, low_notes = calm("2026-12-10T08:00")
    high, high_notes = calm("2026-12-10T09:00")
    assert high < low - 10
    assert "surge off the walls" in high_notes and "surge off the walls" not in low_notes
    assert "clean waves" not in high_notes
    # no walls, no surge, whatever the tide
    assert calm("2026-12-10T09:00", dataclasses.replace(clovelly, walls=0))[0] >= low


def test_the_lifeguards_set_todays_height():
    """R-LG5: Clovelly 1.5 m at 8:34am on 10 Dec 2026, the model 0.5 m. Today only, the model's shape kept."""
    from datetime import date

    from beach_bot.config import LIFEGUARD_SCALE
    from beach_bot.forecast import measured_waves

    clovelly = next(b for b in EASTERN.beaches if b.name == "Clovelly")
    hours = sea()
    model = at_beach(hours["2026-12-10T08:00"], clovelly)
    report = {"time": "2026-12-10T08:34+11:00", "waves_m": 1.5}
    measured_waves(hours, EASTERN, {clovelly.lifeguard: report}, date(2026, 12, 10))
    assert abs(at_beach(hours["2026-12-10T08:00"], clovelly) - 1.5 / LIFEGUARD_SCALE) < 0.01
    assert at_beach(hours["2026-12-10T08:00"], clovelly, measured=False) == model  # the log's comparison
    assert "lifeguard_waves" not in hours["2026-12-12T08:00"]  # tomorrow is the model's
    coogee = next(b for b in EASTERN.beaches if b.name == "Coogee")
    assert "Coogee" not in hours["2026-12-10T08:00"]["lifeguard_waves"]  # no report there
    assert at_beach(hours["2026-12-10T08:00"], coogee) == at_beach(hours["2026-12-10T08:00"], coogee, measured=False)
