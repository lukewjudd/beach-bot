"""Hour-by-hour scores for swimming and surfing. Rule ids (R-W1 etc.) refer to beach-knowledge.md."""

import math
from datetime import date

from . import swell
from .beaches import Beach, Pool, SurfSpot
from .config import STORM_CAPE, STORM_CODE, STORM_RAIN_PROB
from .geo import angle_diff, in_range, sector_share, swell_sector, wind_kind
from .reports import Reports, council_name
from .series import Context

# ---------------------------------------------------------------- swell reaching a spot
# The sea is split into wave trains (the main swell, a second swell from another direction, and the local wind
# chop). Each goes through swell.py on its own (how much reaches the spot from that direction at that period,
# then how big it breaks), and the trains add as energy. A spot open from every direction gets the whole sea,
# and one that only faces east shrugs off a south swell even when an east wind chop is running alongside it.


def wave_trains(h: dict):
    """[(height, direction, period)] for the main swell, the second swell and the wind chop. Falls back to the
    combined height on the main swell's direction when the forecast doesn't split them."""
    trains = [
        (h.get(f"{p}_height"), h.get(f"{p}_direction"), h.get(f"{p}_period") or 0)
        for p in ("swell_wave", "secondary_swell_wave", "wind_wave")
    ]
    trains = [(ht, d, per) for ht, d, per in trains if ht and d is not None]
    if not trains or h.get("secondary_swell_wave_height") is None and h.get("wind_wave_height") is None:
        return [(h.get("wave_height") or 0, h.get("swell_wave_direction") or 0, h.get("swell_wave_period") or 0)]
    return trains


def at_beach(h: dict, spot, measured=True):
    """Breaking wave height at a swimming beach: the model's, set to today's lifeguard report where there is one
    (R-LG5; measured=False for the model's own)."""
    key = swell.key(spot)
    hb = sum(swell.breaker(ht * swell.exposure(spot, key, d, per), per) ** 2 for ht, d, per in wave_trains(h)) ** 0.5
    return hb * (h.get("lifeguard_waves", {}).get(spot.name, 1.0) if measured else 1.0)


def surf_period(h: dict):
    """The period a surfer would quote. The forecast's swell period (MeteoFrance's swell partition) reads about 3 s
    short of the peak period on groundswell days: 6.8 s on 11 Apr 2024, when the whole sea was 9.3 s and the
    reanalysis peak 9.65 s, with 6-8 ft barrels at Bronte. So take the longer of the swell's and the whole sea's.
    Backtested against 39 dated days since 2023 (research/surf-history.md): good days went from a median 5/10 to 7,
    and the blown-out days stayed low."""
    return max(h.get("swell_wave_period") or 0, h.get("wave_period") or 0)


def at_break(h: dict, spot):
    """Wave size at a surf break: the whole sea on the main swell's direction and period. Unlike the beaches it
    isn't split into trains: the size bands were set against the combined height, and splitting them out
    dropped classic days (1.8m SSE at 11s, offshore wind) out of the sweet spot."""
    per = surf_period(h)
    k = swell.exposure(spot, swell.key(spot), h.get("swell_wave_direction") or 0, per)
    return swell.breaker((h.get("wave_height") or 0) * k, per, exponent=0.7, ref=10)


def storm(h: dict):
    """Thunderstorm risk this hour: get out of the water."""
    if (h.get("weather_code") or 0) >= STORM_CODE:
        return True
    return (h.get("cape") or 0) >= STORM_CAPE and (h.get("precipitation_probability") or 0) >= STORM_RAIN_PROB


SWIM_BASE = 45  # where every swim hour starts: with every part at its top it's 100, a 10/10 (R-SC1)
# The most each part can add. A part never goes past its top, so one strong part can't cover for a weak one
# (Bondi's north-easterly bonus used to lift its wind to 25 and make a 19° water day a 10/10), and a 10/10 needs
# every part at full marks. The site's bars are these parts out of 10.
# Beaches and pools have the same ceiling, so a perfect pool and a perfect beach are both 10/10. Weather is the
# biggest part (warm air and warm water: R-T2), so calm and still alone can't make a cool day glorious. Water
# quality, a pool's Tide and Extras (bluebottles, a cleaning day) only take points away
SWIM_TOPS = {"Calm water": 15, "Wind": 15, "Weather": 25, "Water quality": 0, "Extras": 0}
POOL_TOPS = {"Calm in the pool": 15, "Tide": 0, "Wind": 15, "Weather": 25, "Water quality": 0, "Extras": 0}


# The weather sets how good a swim can be (R-SC2). Calm water and no wind make a swim possible, but they're
# no reason to go: the day is the reason. So the score can't go past a ceiling set by the Weather part alone, 65 (a 6)
# when the weather adds nothing (air heading to 20°, water 19°, sun, no rain) and 1.4 a point either way: 100 at
# full weather, 54 for the same day under a full grey sky
WX_CAP_ZERO, WX_CAP_SLOPE = 65, 1.4


def weather_cap(wx: float):
    """The most a swim hour can score with this Weather part (R-SC2)."""
    return WX_CAP_ZERO + WX_CAP_SLOPE * wx


def capped(parts, tops):
    return {k: v if v is None else min(v, tops[k]) for k, v in parts.items()}


# Wind (§4.1, R-W8). Wind does three things to a swim, and only one of them depends on how warm it is:
# - Chop: onshore and cross-shore wind roughs up the water. Offshore leaves it smooth.
# - Chill: wind cools your skin, more so when you're wet from a swim. Newton's law of cooling: the heat it takes
#   is proportional to skin minus air temperature (skin is about 33°), so on a hot day a breeze is welcome and on a
#   cool one it bites. The size comes from BOM's apparent temperature (Steadman): about 0.19° colder per km/h,
#   and the Weather part's warmth bands are worth about 2 points a degree, so about 0.4 points per km/h past a
#   glassy 8. Warmth only softens it up to 30 km/h felt.
# - Sand: past about 22 km/h at 10m dry sand starts to blow, and past 45 km/h gusts umbrellas and towels go with
#   it. Warmth doesn't help with that, so a hot day only softens the chill ("up to a point").
# Chop goes on the mean wind (it's the sustained wind that builds it). Comfort goes on a felt speed, the mean plus
# a quarter of the gusts above it, rather than stacking a gust penalty on top: hot afternoons often carry big model
# gusts on a moderate wind (Giles Baths, 4 Dec 2026: 13 km/h gusting 49, a "glorious" swim).
SKIN_C = 33
CHILL_FROM = 11  # km/h felt: Beaufort's light breeze (6-11, "felt on the face") doesn't chill anyone
HUMIDITY_C_PER_HPA = 0.33
TYPICAL_VAPOUR_HPA = 19
GUST_SHARE = 0.25
# Chop at a swimming beach (R-W9), on slopes with no steps. By mean wind speed, straight onshore: (km/h, points),
# anchored on the Beaufort scale's sea at the middle of each force: force 2 (6-11 km/h) small wavelets, glassy
# crests, 0; force 3 (12-19) large wavelets, scattered whitecaps, 8; force 4 (20-28) small waves, frequent
# whitecaps, 18; force 5 (29-38) moderate waves, many whitecaps, 28; force 6 (39-49) whitecaps everywhere, 35.
# By direction, the share of that: (degrees off straight onshore, share): full onshore, half side-on, nothing once
# it blows off the land. Centred on the old 45° and 135° lines
CHOP_SPEED = ((8, 0), (15.5, 8), (24, 18), (33.5, 28), (44, 35))
CHOP_ANGLE = ((22.5, 1.0), (67.5, 0.5), (112.5, 0.5), (157.5, 0.0))


def felt_wind(h: dict):
    """The wind you feel: the mean plus a quarter of the gusts above it, km/h."""
    v = h["wind_speed_10m"]
    return v + GUST_SHARE * max(0, (h.get("wind_gusts_10m") or v) - v)


def vapour_pressure(temp: float, rh: float):
    """Water vapour in the air, hPa (Magnus formula)."""
    return rh / 100 * 6.105 * math.exp(17.27 * temp / (237.7 + temp))


def wind_air(h: dict, facing: int):
    """The air the wind brings: (temperature, how warm it feels on the skin). Land air when it's offshore, sea air
    when it's onshore, and a blend between (by the cosine of the angle off onshore). Falls back to the one series
    when there's no land one.

    How warm it feels adds humidity the way BOM's apparent temperature does (Steadman): 0.33° per hPa of water
    vapour, against a typical Sydney summer day's 19 hPa (the median from 9am to 7pm, Nov 2025 to Mar 2026; most
    days fall between 13 and 25). Dry air takes heat off you faster, so a dry westerly chills about 2° more than
    the same breeze on a muggy day, and a muggy sea breeze about 2° less."""
    sea = h["temperature_2m"]
    land = h.get("temperature_2m_land", sea)
    s = (1 - math.cos(math.radians(angle_diff(h["wind_direction_10m"], facing)))) / 2  # 0 onshore, 1 offshore
    temp = s * land + (1 - s) * sea
    rh_sea = h.get("relative_humidity_2m")
    if rh_sea is None:
        return temp, temp
    rh_land = h.get("relative_humidity_2m_land", rh_sea)
    e = s * vapour_pressure(land, rh_land) + (1 - s) * vapour_pressure(sea, rh_sea)
    return temp, temp + HUMIDITY_C_PER_HPA * (e - TYPICAL_VAPOUR_HPA)


def chill_share(feels: float):
    """How much of the wind's chill still bites: all of it at 23° and under, half at 28°, and a quarter from 30.5°
    (a breeze on a hot day is still a breeze)."""
    return max(0.25, min(1.0, (SKIN_C - feels) / 10))


def wind_comfort(h: dict, facing: int, notes: list, sandy: bool = True):
    """Points the wind costs on the sand, whatever the water's doing: (chill, sand, felt speed). Where people sit on
    concrete (sandy=False) nothing blows in their face, but towels and umbrellas still fly."""
    v = felt_wind(h)
    temp, feels = wind_air(h, facing)
    share = chill_share(feels)
    # Warmth only takes the edge off up to a fresh breeze: past 30 km/h felt, the rest of the chill bites in full
    chill = 0.4 * max(0, min(v, 30) - CHILL_FROM) * share + 0.4 * max(0, v - 30)
    gust = h.get("wind_gusts_10m") or 0
    sand = sandy * min(15, 0.8 * max(0, v - 22))  # flying sand
    sand += min(10, 0.5 * max(0, gust - 45))  # flying umbrellas
    if temp >= 40 and v >= 20:  # a furnace westerly (not 38°: Giles was "glorious" in one, 4 Dec 2026)
        sand += 5
        notes.append("hot wind")
    elif share < 0.6 and v >= 15:
        notes.append("warm wind")
    return chill, sand, v


def chop_points(v: float, wind_dir: float, facing: int):
    """Points the wind's chop costs a swim (R-W9): its speed curve times the share its direction gets onto the
    water."""
    return slope(CHOP_SPEED, v) * slope(CHOP_ANGLE, angle_diff(wind_dir, facing))


def swim_parts(b: Beach, t: str, h: dict, ctx: Context, reports: Reports, today: date):
    """The points for each part of a swim hour: (parts, notes, nogo). parts holds Calm water, Wind, Weather and
    Water quality (what the site's bars show) and Extras (bluebottles); a part that rules the hour
    out is None, and nogo says why."""
    notes, nogo = [], None
    if storm(h):
        nogo = "storms ⚡"
    hs = h.get("wave_height") or 0
    sdir = h.get("swell_wave_direction") or 0
    wind = h["wind_speed_10m"]
    wdir = h["wind_direction_10m"]
    month = int(t[5:7])

    # The wind's chop on the water (§4.1, R-W6), needed for how clean the waves are as well as for the Wind part
    kind = wind_kind(wdir, b.facing)  # a label now (the snorkelling note); chop slides with the angle
    chop = beach_chop(b, wind, wdir)

    # Swell at the beach (§4.2, R-S7), and how clean it is (R-S8): crisp, well-spaced waves under an offshore are a
    # joy to swim in, so they count smaller than the same height of messy wind swell. The swim limit below still
    # goes on the real height: clean waves are no safer
    sector = swell_sector(sdir)
    hb = at_beach(h, b)
    clean = clean_waves(h, chop)
    # Swell off the walls (R-S12): where the tide is up against concrete, what comes in bounces back across the
    # water as well, so it counts bigger, by the wall's share at high tide and nothing once the ledges show. Clean
    # waves are no help there (they're the ones that bounce best), so their credit goes as the walls come in
    tide_h = h.get("sea_level_height_msl")
    at_walls = slope(WALL_TIDE, tide_h) if b.walls and tide_h is not None else 0.0
    surge = b.walls * at_walls
    calm = slope(CALM_POINTS, hb * (1 - CLEAN_SHARE * clean * (1 - at_walls)) * (1 + surge))
    if surge * hb >= SURGE_NOTE:
        notes.append("surge off the walls")
    if clean * (1 - at_walls) >= 0.5 and hb >= CLEAN_NOTE_M:
        notes.append("clean waves")
    if b.swell_out and hs > b.swell_out[0] and sector in b.swell_out[1]:  # R-S3
        calm, nogo = None, nogo or b.swell_out[2]
    elif hb > b.swim_limit:  # R-S5 for Gordons Bay's wording
        calm, nogo = None, nogo or b.over_limit or f"~{hb:.1f}m at the beach"

    # High or low tide (R-S9): a label only, within an hour and a half of the turn
    tide = ctx.tide(t) if b.tide_note else None
    if tide is not None and min(abs(tide[0]), abs(tide[1])) <= 1.5:
        notes.append("high tide" if abs(tide[0]) <= abs(tide[1]) else "low tide")

    # Wind (§4.1)
    chill, sand, felt = wind_comfort(h, b.facing, notes, b.sandy)
    w = 15 - chop - chill - sand
    # A gale at a dangerous beach (hazard 6+): nothing at 35 km/h, the full 25 by 45
    if b.hazard >= 6:
        w -= BLOWN_OUT * clamp01((wind - BLOWN_OUT_FROM) / (BLOWN_OUT_FULL - BLOWN_OUT_FROM))
    # A southerly buster (R-W5): from gusts of 48 km/h to the full cost at 60, from the south to south-west
    gust = h.get("wind_gusts_10m") or 0
    buster = clamp01((gust - BUSTER_FROM) / (BUSTER_FULL - BUSTER_FROM)) * sector_share(wdir, (160, 250))
    w -= b.southerly_change * buster
    if buster >= 0.5:
        notes.append("southerly change")

    q_notes = []
    q = water_quality(b, t, ctx, reports, today, q_notes)
    if q is None:
        nogo = nogo or q_notes[-1]
    notes += q_notes

    # The lifeguards closed it this morning (R-LG1): out for the rest of today. Their word is the reason given
    # over the model's (swell, pollution), though storms still say storms.
    lg = lifeguards_say(b, t, reports, today)
    if lg and lg["closed"] and not storm(h):
        nogo = "closed by lifeguards"
    elif council_closed(b.name, "beaches", t, reports, today) and not storm(h):
        nogo = "closed by council"

    # Snorkelling (R-S4, R-R4): small swell, and clear water. Rain and runoff cloud it for a couple of days. A label
    # only: it's a different activity, and doesn't make a swim any nicer
    extras = 0
    if b.snorkel:
        if ctx.rain(t, 0, 48) >= 10 or beachwatch_says(b, t, reports, today) == "Possible":
            notes.append("murky for snorkelling")
        elif hs < 1.0 and not (kind == "onshore" and wind >= 15):
            notes.append("good snorkelling")
    wx = None if storm(h) else weather(h, t, ctx, notes)

    # Bluebottles (R-B1). Today, the lifeguards' word beats the wind (R-LG1): none sighted clears the guess, and
    # some sighted takes the beach's full penalty whatever the wind's done.
    stingers = lg["stingers"] if lg else None
    if stingers == "seen":
        extras -= b.bluebottles
        notes.append("bluebottles reported")
    elif stingers is None and month in (11, 12, 1, 2, 3) and not b.harbour:  # they don't make it into the harbour
        w24, dirs = ctx.mean_wind(t, 24)
        ne = sum(20 <= d <= 70 for d in dirs) > len(dirs) / 2 if dirs else False
        south = sum(135 <= d <= 200 for d in dirs) > len(dirs) / 2 if dirs else False
        if (ne or south) and w24 >= 20:
            pen = b.bluebottles_ne if ne and b.bluebottles_ne is not None else b.bluebottles
            extras -= pen * (2 if w24 >= 30 else 1)
            if pen >= 8:
                notes.append("bluebottles possible")

    parts = {"Calm water": calm, "Wind": w, "Weather": wx, "Water quality": q, "Extras": extras}
    return capped(parts, SWIM_TOPS), notes, nogo


def score_swim_hour(b: Beach, t: str, h: dict, ctx: Context, reports: Reports, today: date):
    """Returns (score, notes). score None = no-go."""
    parts, notes, nogo = swim_parts(b, t, h, ctx, reports, today)
    if nogo:
        return None, [nogo]  # just the reason it's a no-go
    return max(0, min(100, SWIM_BASE + sum(parts.values()), weather_cap(parts["Weather"]))), notes


def lifeguards_say(b: Beach, t: str, reports: Reports, today: date):
    """The lifeguards' report for this beach this morning (R-LG1), which only covers today. Only Randwick's
    patrolled beaches have one; `reports` is Reports."""
    if not b.lifeguard or t[:10] != today.isoformat():
        return None
    return reports.lifeguards.get(b.lifeguard)


def council_says(name: str, kind: str, t: str, reports: Reports, today: date):
    """Northern Beaches Council's status for this beach or rockpool (`kind` "beaches" or "pools") right now, which
    stands for the rest of today (R-LG3); the bot runs hourly, so a reopening is picked up within the hour."""
    if t[:10] != today.isoformat():
        return None
    return reports.council.get(kind, {}).get(council_name(name))


def council_closed(name: str, kind: str, t: str, reports: Reports, today: date):
    cs = council_says(name, kind, t, reports, today)
    return bool(cs and cs["status"].startswith("closed"))


def beachwatch_says(b: Beach, t: str, reports: Reports, today: date):
    """Beachwatch's pollution forecast for this beach, which only covers today."""
    bw = reports.beachwatch.get(b.beachwatch) if t[:10] == today.isoformat() else None
    return bw if bw in ("Unlikely", "Possible", "Likely") else None


def water_quality(b: Beach, t: str, ctx: Context, reports: Reports, today: date, notes: list):
    """Points for water quality (§4.4), or None when it's a no-go. Beachwatch first, then the rain rules."""
    bw = beachwatch_says(b, t, reports, today)
    if bw == "Likely":
        notes.append("pollution likely")  # Beachwatch is credited on the site's data sources page
        return None
    if bw == "Possible":
        notes.append("pollution possible")
        return -10  # "usually suitable for swimming", caution for the young, old or unwell: a nudge, not a ruling
    if bw == "Unlikely":
        return 0
    s = 0
    r24, r48, r72 = ctx.rain(t, 0, 24), ctx.rain(t, 24, 48), ctx.rain(t, 0, 72)
    if r24 >= b.rain_often:
        notes.append(f"{r24:.0f}mm rain in last 24h")
        return None
    if r24 >= b.rain_occ:
        s -= 25
        notes.append("recent rain")
    if r48 >= b.rain_often:
        s -= 15
    if b.poor_grade and r72 >= 5:
        notes.append("rain in last 3 days")
        return None
    if b.poor_grade and r72 >= 1:
        s -= 20
    return s


def weather(h: dict, t: str, ctx: Context, notes: list):
    """Points for air temperature (where the day's heading: Context.warmth), rain, cloud and water temperature
    (§4.5)."""
    s = 0
    temp = ctx.warmth(t)
    s += air_points(temp)
    rain = rain_share(h)
    s -= RAIN_COST * rain
    if rain >= 1:
        notes.append("rain about")
    s -= cloud_cost(h, temp)
    sst = h.get("sea_surface_temperature")
    if sst is not None:
        s += water_points(sst, temp)
        if sst < 20:
            notes.append("cold water")
    if ctx.ne_days(t) >= 3:
        notes.append("cold upwelling likely")
    return s


# Warmth (R-T2), on slopes with no steps, so a tenth of a degree is worth a fraction of a point, never a rating.
# A perfect day needs both: air heading to 26° and water at 23° (the marine model reached 24° on 5 days last summer)
AIR_ZERO, AIR_FULL = 20, 26  # nothing at 20°, the full 15 at 26°: 2.5 points a degree
# Water: (°C, points), joined by straight lines. 21-26° is where most people are comfortable (NOAA's Coastal Water
# Temperature Guide); World Aquatics requires wetsuits for races under 18° and won't race under 16°; cold shock is
# worst at 10-15°. 19° is cool but fine: no points either way
WATER_POINTS = ((14, -15), (16, -10), (18, -3), (19, 0), (21, 5), (23, 10))
# A hot day makes cold water refreshing: its cost shrinks, by up to half from air heading to 24° up to 28°+. Warm
# water's bonus is the same whatever the air, so warmer water always scores higher
REFRESH_FROM, REFRESH_FULL, REFRESH_SHARE = 24, 28, 0.5


def air_points(temp: float):
    """What the air adds: up to 15 at 26°. Below 20° it costs 2.5 a degree, down to -15 at 14°."""
    if temp >= AIR_ZERO:
        return 15 * min(1.0, (temp - AIR_ZERO) / (AIR_FULL - AIR_ZERO))
    return max(-15.0, 2.5 * (temp - AIR_ZERO))


# Rain (R-WX1), on a slope: a chance of rain costs nothing at 20% and the full 20 at 60%; rain in the forecast hour
# costs the full 20 by 0.5mm. The bigger of the two counts
RAIN_COST = 20
RAIN_CHANCE_FROM, RAIN_CHANCE_FULL, RAIN_MM_FULL = 20, 60, 0.5

# Cloud (R-WX2): how much sunshine it takes. Layers overlap at random, and high cloud (thin cirrus) counts for 0.3 of
# its cover. The sun it blocks follows Kasten and Czeplak (1980): sunshine falls by 0.75 x cover^3.4, so a partly
# cloudy sky takes little and only a full grey sky takes the lot (a quarter still gets through). Overcast costs up
# to 8, and a hot day halves that (from 24° to 28°: cloud takes the sting out of it)
CLOUD_COST = 8
HIGH_CLOUD_SHARE = 0.3
SUN_LOST_MAX, SUN_LOST_POWER = 0.75, 3.4


# Calm water (R-S1), on a slope: (metres of wave at the beach, points), joined by straight lines and flat past the
# ends. Centred on the old steps (15 under 0.5m, -20 over 0.8m), so on average only the jumps go: flat under 0.35m,
# a lively swim worth nothing at 0.65m, dodging waves by 0.95m. Past the beach's swim_limit it's ruled out (R-S5):
# that's a safety call, not a score
CALM_POINTS = ((0.35, 15), (0.65, 0), (0.95, -20))


# Clean waves (R-S8): 0 to 1, the period part times the wind part. Period: nothing at 7 s (short, choppy wind swell),
# fully clean from 12 s (long, even lines well apart). Wind: clean when it raises no chop, messy once the chop is
# a cross-shore 20 km/h's worth (18 points). A fully clean set counts as 60% of its height for calm water
CLEAN_PERIOD_FROM, CLEAN_PERIOD_FULL, CLEAN_CHOP_MESSY, CLEAN_SHARE = 7, 12, 18, 0.5
CLEAN_NOTE_M = 0.8  # the note needs a wave worth the name: under this it's a shorebreak lapping the sand
# R-S12: the tide (m on mean sea level) from where the walls start meeting the water to where they take it all, and
# how much extra swell is worth saying
WALL_TIDE = ((0.2, 0.0), (0.8, 1.0))
SURGE_NOTE = 0.15


def clean_waves(h: dict, chop: float):
    """How clean the waves are this hour, 0 to 1 (R-S8): long period and no chop."""
    period = surf_period(h)
    per = clamp01((period - CLEAN_PERIOD_FROM) / (CLEAN_PERIOD_FULL - CLEAN_PERIOD_FROM))
    return per * (1 - clamp01(chop / CLEAN_CHOP_MESSY))


BLOWN_OUT, BLOWN_OUT_FROM, BLOWN_OUT_FULL = 25, 35, 45
BUSTER_FROM, BUSTER_FULL = 48, 60  # km/h gusts: a southerly buster (R-W5), centred on the old 54


# Fetch (R-W10): chop needs open water upwind to build. Short-fetch wind waves grow with the square root of the fetch
# (the Shore Protection Manual's fetch-limited growth), so the chop points, set on open beaches, scale by
# sqrt(fetch / 25 km): an open beach straight onshore measures 24-27 km. A bay corner behind a headland measures
# well under 1 km and gets little chop: this replaced the hand-set shelters at Bondi's north end, Tamarama and
# Clovelly (R-W6)
FETCH_OPEN = 25


def beach_chop(b, wind: float, wind_dir: float):
    """Chop at a beach (R-W9, R-W10). Where the coastline is measured, the fetch says it all: it shrinks for a
    side-on wind (half its rays run into the coast) and is nil offshore, so it replaces the angle share. The
    harbour beaches, with no coastline measured, keep the angle share."""
    km = swell.effective_fetch(swell.key(b), round(wind_dir))
    if km is None:
        return chop_points(wind, wind_dir, b.facing)
    return slope(CHOP_SPEED, wind) * math.sqrt(min(1.0, km / FETCH_OPEN))


def fetch_share(spot, wind_dir: float):
    """0 to 1: how much of an open beach's chop this wind can raise at this spot. 1 where there's no coastline to
    measure (the harbour beaches keep their old chop)."""
    km = swell.effective_fetch(swell.key(spot), round(wind_dir))
    return 1.0 if km is None else math.sqrt(min(1.0, km / FETCH_OPEN))


def slope(table, x: float):
    """x on a table of (x, points) joined by straight lines, flat past either end: a rule with no steps."""
    if x <= table[0][0]:
        return float(table[0][1])
    for (x0, p0), (x1, p1) in zip(table, table[1:], strict=False):
        if x <= x1:
            return p0 + (p1 - p0) * (x - x0) / (x1 - x0)
    return float(table[-1][1])


def whole_points(score: float):
    """A score as the whole points it has earned, to a tenth of a point: 89.6 is 89 (an 8, never a 9), but 99.997
    is 100, so a wisp of cloud worth a thousandth of a point can't cost a rating."""
    return int(round(score, 1))


def clamp01(x: float):
    return min(1.0, max(0.0, x))


def heat(air: float):
    """0 on a day heading to 24° or cooler, 1 from 28°: how much a hot day eases cloud and cold water."""
    return clamp01((air - REFRESH_FROM) / (REFRESH_FULL - REFRESH_FROM))


def rain_share(h: dict):
    """0 to 1: how much of the rain cost this hour takes (R-WX1)."""
    chance = h.get("precipitation_probability") or 0
    mm = h.get("precipitation") or 0
    return max(clamp01((chance - RAIN_CHANCE_FROM) / (RAIN_CHANCE_FULL - RAIN_CHANCE_FROM)), clamp01(mm / RAIN_MM_FULL))


def cloud_cover(h: dict):
    """0 to 1: the sky's cover as far as the sun's concerned. With layers, they overlap at random and high cloud
    counts for HIGH_CLOUD_SHARE; without them (old data), the total."""
    if h.get("cloud_cover_low") is None:
        return clamp01((h.get("cloud_cover") or 0) / 100)
    clear = (1 - (h.get("cloud_cover_low") or 0) / 100) * (1 - (h.get("cloud_cover_mid") or 0) / 100)
    clear *= 1 - HIGH_CLOUD_SHARE * (h.get("cloud_cover_high") or 0) / 100
    return clamp01(1 - clear)


def cloud_cost(h: dict, air: float):
    """Points the cloud costs (R-WX2): up to CLOUD_COST for a full grey sky, on Kasten and Czeplak's curve."""
    lost = SUN_LOST_MAX * cloud_cover(h) ** SUN_LOST_POWER
    return CLOUD_COST * lost / SUN_LOST_MAX * (1 - 0.5 * heat(air))


def water_points(sst: float, air: float):
    """What the water adds or costs (WATER_POINTS): up to 10 at 23°, nothing at 19°, -15 by 14°. On a hot day cold
    water costs up to half as much (REFRESH_SHARE), since it's refreshing then."""
    p = slope(WATER_POINTS, sst)
    if p < 0:
        p *= 1 - REFRESH_SHARE * heat(air)
    return p


POOL_BASE = SWIM_BASE


def pool_parts(p: Pool, t: str, h: dict, ctx: Context, reports: Reports, today: date):
    """The points for each part of an hour at an ocean pool (beach-knowledge.md §2, rules R-P*): (parts, notes,
    nogo). parts holds Calm in the pool, Tide, Wind, Weather and Water quality (the site's bars) and Extras (a
    cleaning day). Pools stay flat when the beaches are rough; what matters is swell over the walls near high tide."""
    notes, nogo = [], None
    if storm(h):
        nogo = "storms ⚡"
    hs = h.get("wave_height") or 0
    hour = int(t[11:13])
    day = date.fromisoformat(t[:10])
    tide = ctx.tide(t)  # (hours to nearest high, hours to nearest low), or None without tide data

    # Cleaning days (R-P7) and opening hours (R-P8). Only Bronte's cleaning window is known (the ~4h before low
    # tide); for the others it's a few hours sometime that day, so it's a warning rather than a closure.
    extras = 0
    if p.cleaning_day == day.weekday():
        if p.cleaning_before_low:
            if tide and 0 <= tide[1] <= 4:
                nogo = nogo or "closed for cleaning before low tide"
        else:
            extras -= 15
            notes.append(f"may be shut for cleaning ({day:%A}s)")
    if p.opens is not None:
        summer = (day.month, day.day) >= (10, 1) or (day.month, day.day) <= (4, 12)
        if hour < p.opens or hour >= (p.closes_summer if summer else p.closes_winter):
            nogo = nogo or (f"closed until {p.opens}am" if hour < p.opens else "closed for the day")

    if p.closed_for and p.closed_for[0] <= t[:10] <= p.closed_for[1]:  # R-P11: works
        nogo = nogo or p.closed_for[2]
    if council_closed(p.name, "pools", t, reports, today):
        nogo = nogo or "closed by council"  # R-LG3: cleaning, swell or damage

    # Swell over the walls (R-P3)
    near_high = tide is not None and abs(tide[0]) <= 2.5
    surge = hs * p.exposure
    calm = 0
    if surge >= 3.2 or (surge >= 2.5 and (near_high or tide is None)):
        calm, nogo = None, nogo or "waves over the walls"
    elif surge >= 1.5 and near_high:
        calm = -20
        notes.append("washy at high tide")
    elif surge >= 2.0:
        calm = -10
    elif surge < 1.0:
        calm = 15
    elif surge < 1.5:
        calm = 8

    # Tide preferences (R-P1, R-P3, R-P5, R-P12): the right tide doesn't make a swim better than a beach's, but the
    # wrong one makes it worse, so it only ever costs points
    tide_pts = 0
    if tide is not None and p.best_tide:
        to_high, to_low = abs(tide[0]), abs(tide[1])
        if p.best_tide == "low":
            tide_pts = 0 if to_low <= 3 else -10
            if not tide_pts:
                notes.append("low tide")
        elif p.best_tide == "mid":
            # Low tide is too shallow whatever the swell; high tide only spoils it when there's swell to wash in
            # (R-P5: Giles was "glorious" at high tide on 4 Dec 2026, 0.5m of swell, and lost 10 for it)
            tide_pts = 0 if to_low >= 1.5 and hs < 1.0 else -10
            if not tide_pts:
                notes.append("mid tide" if to_high >= 1.5 else "high tide, small swell")
        elif p.best_tide == "mid_high":
            tide_pts = 0 if to_high <= 3 and hs < 1.2 else -5
            if not tide_pts:
                notes.append("wave pool fun")

    # Wind: the walls keep most of the chop out (about a third of a beach's), but you're on the deck in the same
    # breeze, so comfort counts the same as on the sand
    chill, sand, felt = wind_comfort(h, p.facing, notes)
    w = 15 - 0.35 * chop_points(h["wind_speed_10m"], h["wind_direction_10m"], p.facing) - chill - sand

    q_notes = []
    q = water_quality(p.beach, t, ctx, reports, today, q_notes)  # R-R5: pools share the beach's water
    if q is None:
        nogo = nogo or q_notes[-1]
    notes += q_notes
    wx = None if storm(h) else weather(h, t, ctx, notes)
    parts = {"Calm in the pool": calm, "Tide": tide_pts, "Wind": w, "Weather": wx, "Water quality": q, "Extras": extras}
    return capped(parts, POOL_TOPS), notes, nogo


def score_pool_hour(p: Pool, t: str, h: dict, ctx: Context, reports: Reports, today: date):
    """Returns (score, notes) for an ocean pool. None = closed or unsafe."""
    parts, notes, nogo = pool_parts(p, t, h, ctx, reports, today)
    if nogo:
        return None, [nogo]
    return max(0, min(100, POOL_BASE + sum(parts.values()), weather_cap(parts["Weather"]))), notes


def surf_parts(sp: SurfSpot, t: str, h: dict, ctx: Context, reports: Reports, today: date):
    """The points for each part of a surf hour: (parts, factor, notes, nogo). parts holds Wave size, Wave quality
    (the gap between waves), Wind, Weather and Water quality. Size sets the ceiling: the quality points (period,
    wind and weather) only count for `factor` of themselves, so no waves is 1/10 however nice the wind."""
    notes = []
    nogo = "storms ⚡" if storm(h) else None
    q_notes = []
    q_water = water_quality(sp.beach, t, ctx, reports, today, q_notes)
    if q_water is None and sp.out_to_sea:  # out past the drains: say so, but it's not a closure out there
        q_water = 0
    elif q_water is None:
        nogo = nogo or q_notes[-1]
    notes += q_notes
    sdir = h.get("swell_wave_direction") or 0
    period = surf_period(h)
    wind = h["wind_speed_10m"]
    if sp.wind_shelter and in_range(h["wind_direction_10m"], *sp.wind_shelter):
        # the headland takes the edge off it: score the wind (and its gusts) at half strength
        h = {**h, "wind_speed_10m": wind * 0.5, "wind_gusts_10m": (h.get("wind_gusts_10m") or 0) * 0.5}
        wind = h["wind_speed_10m"]
        notes.append("sheltered from the wind")
    size = at_break(h, sp)

    # Size at the break (§1a): ~1-1.8m is the sweet spot for the beachies. Reefs and bombies (R-SU8) need a
    # minimum before they break properly, and from there they hold right up to their maximum
    if sp.works_from and not in_range(sdir, *sp.works_from):
        size_pts, factor = 0, 0.15
        notes.append("wrong swell direction")
    elif sp.min_hs and size < sp.min_hs * 0.7:
        size_pts, factor = 0, 0.1
        notes.append("not breaking")
    elif sp.min_hs and size < sp.min_hs:
        size_pts, factor = 12, 0.5
        notes.append("only just breaking")
    elif sp.min_hs and size <= sp.max_hs:
        # Reefs want groundswell: short-period swell breaks on them lumpy and inconsistent
        size_pts, factor = (35, 1.0) if period >= 11 else (28, 0.9) if period >= 9 else (15, 0.6)
        if period < 9:
            notes.append("too short a period for the reef")
    elif sp.min_hs:
        size_pts, factor = 8, 0.4
        notes.append("maxing out")
    elif size < 0.3:
        size_pts, factor = 0, 0.1
        notes.append("flat")
    elif size < 0.5:
        size_pts, factor = 8, 0.35
        notes.append("tiny")
    elif size < 0.8:
        size_pts, factor = 18, 0.6
        notes.append("small")
    elif size < 1.0:
        size_pts, factor = 18, 0.8
    elif size < 1.4:
        size_pts, factor = 25, 0.95
    elif size <= 2.0:
        size_pts, factor = 35, 1.0
    elif size <= sp.max_hs:
        size_pts, factor = 30, 0.95
    else:
        size_pts, factor = 8, 0.4
        notes.append("closing out")

    # Quality: gap between waves (short wind chop is mushy, groundswell is clean) and wind
    per = 0 if period < 6 else 5 if period < 8 else 10 if period < 10 else 15 if period < 12 else 22
    per += 3 if period >= 14 else 0
    if sp.bonus_dirs and in_range(sdir, *sp.bonus_dirs):
        per += 5
    tide = ctx.tide(t) if sp.best_tide else None  # (hours to nearest high, hours to nearest low)
    if tide is not None:
        to_high, to_low = abs(tide[0]), abs(tide[1])
        right = {"low": to_low <= 2, "high": to_high <= 2, "mid": min(to_high, to_low) >= 1.5}[sp.best_tide]
        per += 3 if right else -3
        if right:
            notes.append(f"{sp.best_tide} tide")
    if period < 6:
        notes.append("short, choppy swell")
    kind = wind_kind(h["wind_direction_10m"], sp.facing)
    if wind < 8:
        w = 28
    elif kind == "offshore":
        w = offshore_points(h, sp, size)
    elif kind == "cross":
        w = 15 if wind < 12 else 8 if wind < 20 else 3
        notes.append("cross-shore wind")
    else:
        w = 6 if wind < 12 else 1 if wind < 20 else 0
        notes.append("onshore wind")
    if (h.get("wind_gusts_10m") or 0) >= 40 and kind != "offshore":  # offshore gusts are in offshore_points
        w -= 5
    temp = ctx.warmth(t)
    wx = 5 if temp >= 24 else 0 if temp >= 16 else -5
    if (h.get("precipitation_probability") or 0) >= 60:
        wx -= 5
    parts = {"Wave size": size_pts, "Wave quality": per, "Wind": w, "Weather": wx, "Water quality": q_water}
    return parts, factor, notes, nogo


def offshore_points(h: dict, sp: SurfSpot, size: float):
    """Wind points (of 30) for an offshore of 8 km/h or more, judged against how fast the waves are breaking
    (research/offshore-wind-surf.md). Offshore wind holds a wave up and makes it plunge, and lab and field studies
    find the shape keeps improving or holds up to well past the wave's own speed; what a strong offshore spoils is
    catching the wave (paddling in, spray, late drops), and bigger, faster waves shrug that off. So the same 21 km/h
    westerly that's too much for a 0.6m wave is ideal on 1.5m of groundswell: Maroubra on 12 Apr 2026, 4-6 ft and
    clean in a 21 km/h westerly gusting 49, scored 7/10 under a flat "over 20 km/h is bad" rule."""
    wind, gust = h["wind_speed_10m"], h.get("wind_gusts_10m") or 0
    if wind >= 45 or gust >= 70:
        return 2  # wild, whatever the swell
    off_dir = (sp.facing + 180) % 360  # wind blowing from here is straight offshore
    across = math.cos(math.radians(abs((h["wind_direction_10m"] - off_dir + 180) % 360 - 180)))
    c = math.sqrt(9.81 * max(size, 0.3) / 0.78) * 3.6  # breaking-wave speed, km/h (solitary wave, depth = H/0.78)
    r = wind * across / c
    f = (
        1.0
        if r <= 0.8
        else _lerp(r, 0.8, 1.3, 1.0, 0.85)
        if r <= 1.3
        else _lerp(r, 1.3, 2.0, 0.85, 0.6)
        if r <= 2.0
        else _lerp(r, 2.0, 3.0, 0.6, 0.35)
        if r <= 3.0
        else _lerp(r, 3.0, 3.5, 0.35, 0.25)
    )
    rg = gust * across / c
    f *= 1.0 if rg < 3 else 0.85 if rg < 4 else 0.7
    return round(30 * f)


def _lerp(x, x0, x1, y0, y1):
    return y0 + (y1 - y0) * min(1, max(0, (x - x0) / (x1 - x0)))


def score_surf_hour(sp: SurfSpot, t: str, h: dict, ctx: Context, reports: Reports, today: date):
    """Returns (score, notes) for surfing. Every spot always gets a score: flat or blown out is just low, and
    storms and dirty water drop it to the floor."""
    parts, factor, notes, nogo = surf_parts(sp, t, h, ctx, reports, today)
    if nogo:
        return 10, [nogo]
    quality = parts["Wave quality"] + parts["Wind"] + parts["Weather"]
    s = 5 + parts["Wave size"] + max(0, quality) * factor + parts["Water quality"]
    return max(10, min(100, s)), notes  # 1/10 is the floor
