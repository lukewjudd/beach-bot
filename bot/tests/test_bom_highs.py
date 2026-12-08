"""BOM's town highs anchor the model's air temperature (R-T4)."""

from beach_bot.forecast import anchor_to_bom, parse_bom_highs

TOWNS = b"""<?xml version="1.0"?><product><forecast>
<area aac="NSW_PT131" description="Bondi" type="location">
  <forecast-period index="0" start-time-local="2026-12-09T05:00:00+11:00">
    <element type="air_temperature_maximum" units="Celsius">28</element></forecast-period>
  <forecast-period index="1" start-time-local="2026-12-10T00:00:00+11:00">
    <element type="air_temperature_minimum" units="Celsius">18</element>
    <element type="air_temperature_maximum" units="Celsius">27</element></forecast-period>
</area>
<area aac="NSW_PT001" description="Parramatta" type="location">
  <forecast-period index="0" start-time-local="2026-12-09T05:00:00+11:00">
    <element type="air_temperature_maximum" units="Celsius">33</element></forecast-period>
</area></forecast></product>"""


def day(peak, at=13):
    return {
        f"2026-12-09T{k:02d}:00": {"temperature_2m": peak - 4 - abs(k - at), "temperature_2m_land": peak - abs(k - at)}
        for k in range(24)
    }


def test_reads_the_town_highs():
    assert parse_bom_highs(TOWNS, "Bondi") == {"2026-12-09": 28.0, "2026-12-10": 27.0}
    assert parse_bom_highs(TOWNS, "Nowhere") == {}


def test_each_day_moves_to_bom_high_keeping_its_shape():
    hours = day(24.8)
    anchor_to_bom(hours, {"2026-12-09": 28.0})
    land = [h["temperature_2m_land"] for h in hours.values()]
    assert max(land) == 28.0
    assert hours["2026-12-09T16:00"]["temperature_2m"] == 24.8 - 4 - 3 + 3.2  # the beach air moves the same
    assert land[13] - land[16] == 3  # the sea breeze still takes 3° off by 4pm


def test_a_wild_gap_is_capped_and_no_bom_means_no_change():
    hours = day(20)
    anchor_to_bom(hours, {"2026-12-09": 40.0})
    assert max(h["temperature_2m_land"] for h in hours.values()) == 26
    untouched = day(24.8)
    anchor_to_bom(untouched, {})
    assert untouched == day(24.8)
