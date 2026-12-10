"""Tunables: thresholds, session times and forecast points."""

from zoneinfo import ZoneInfo

TZ = ZoneInfo("Australia/Sydney")

# ---------------------------------------------------------------- tunables
DAYS_AHEAD = 2  # calendar events: today + this many days
FORECAST_DAYS = 12  # the site shows this week and next (as far as the swell forecast reaches, ~9 days)
EVENT_THRESHOLD = 80  # "worth it" on the site (8/10)
CALENDAR_THRESHOLD = 90  # a session goes in the calendar at 9/10: an event should mean drop everything and go
KEEP_THRESHOLD = 80  # a session in an event stays until it drops below this (8/10), so it doesn't flip-flop
# The scores file's shape, which the site checks. Adding a field is free. Removing or renaming one needs this bumped
# and the site updated first, and the old field kept readable for a week: frozen sessions keep the shape they were
# written in until the week is out.
SCHEMA = 1
FIRE_THRESHOLD = 100  # a 🔥 in the title: 10/10, every part of the score at full marks
# Surf is scored on its own scale (waves, not calm water), so it never leads a session or counts towards its
# score: it's a swimming app. Surfers get their own calendar event, clearly labelled, when it's pumping.
SURF_THRESHOLD = 80  # a surf break's 8/10: pumping, worth a surf event (about 8 days a year in the east)
SURF_KEEP_THRESHOLD = 70  # a surf event stays until the surf drops below 7/10
FAVOURITE_TOLERANCE = 5  # R-TB1: a region's favourite (Clovelly in the east) wins if within this many points
WINDOW_HOURS = 2  # sessions are judged on their best stretch this long, not the whole slot
SITE_URL = "https://lukewjudd.github.io/beach-bot/"  # linked at the bottom of every event

# Every day is cut into three sessions that cover it end to end (None = sunrise/sunset), the same every day of the
# week: not everyone works nine to five, and a lunchtime swim is as real as a before-work one
SESSIONS = {"am": (None, 11), "md": (11, 14), "pm": (14, None)}
# Slot codes end each session key, so they must stay base32hex (letters a-v) for Google event ids
SLOT_NAMES = {"am": ("AM", "morning"), "md": ("Midday", "midday"), "pm": ("PM", "evening")}

# Warmth is scored on where the day's heading, not just the hour: a 7am swim on a day going to 30 is a warm-day
# swim. Mornings get credit for the warmth up to 1pm, less WARMTH_DISCOUNT; evenings keep the afternoon's warmth
# (less the same), unless a change has knocked the temperature down by COOL_CHANGE since the afternoon peak.
WARMTH_DISCOUNT = 3  # degrees off the warmth still to come (backtested: the bar for the full warmth bonus)
WARMTH_AHEAD_TO = 13  # a morning looks ahead to this hour
COOL_CHANGE = 4  # degrees below the afternoon peak that means a change has come through
# Where the day's heading is read off the land cell's high (the blend with the sea cell runs 4-5° under it on
# sea-breeze days), but only once the water is this warm: a hot westerly in spring is still an 18° swim
WARMTH_LAND_MIN_SEA = 20

# BOM rain gauges (each region lists its own), from the NSW observations bundle on BOM's public FTP
BOM_OBS_URL = "ftp://ftp.bom.gov.au/anon/gen/fwo/IDN60910.tgz"
# BOM's town forecasts for NSW (7 days, a high for each), on the same public FTP (R-T4)
BOM_TOWNS_URL = "ftp://ftp.bom.gov.au/anon/gen/fwo/IDN11060.xml"
BOM_SHIFT_MAX = 6  # degrees: a bigger gap than this is more likely a bad read than a better forecast
# Past rain the gauges don't cover is read across these models (75th percentile); one model alone under-reads storms
RAIN_MODELS = ("best_match", "ecmwf_ifs025", "icon_seamless", "gem_seamless", "jma_seamless", "ukmo_seamless")
# Rain still to come is a vote of these eight (R-RF1): a rain day (9am to 9am) gets the third-wettest model's total,
# so it takes three models agreeing. Backtested against Sydney Airport's gauge, Aug 2024 to Oct 2026
# (research/rain-forecast-verification.md): it caught more of the 10mm and 20mm days than any one model, with fewer
# false alarms two days out than the default model
FORECAST_RAIN_MODELS = (
    "ecmwf_ifs025",
    "ecmwf_aifs025_single",
    "icon_seamless",
    "gfs_seamless",
    "ukmo_seamless",
    "gem_seamless",
    "jma_seamless",
    "meteofrance_seamless",
)
FORECAST_RAIN_VOTES = 3  # the Nth wettest model's day total

# Lightning: thunderstorm weather codes, or lots of storm energy (CAPE) with rain likely
STORM_CODE = 95
STORM_CAPE = 1000  # J/kg
STORM_RAIN_PROB = 60

# Randwick Council's lifeguard reports: each patrolled beach, once a morning (about 6:45-8:30am)
LIFEGUARD_FEED = "https://www.randwick.nsw.gov.au/integration/feeds/lifeguard-reports"
# Northern Beaches Council's live status for each beach and rockpool (open / check at location / closed), on its
# own listing pages, 20 a page
COUNCIL_STATUS_PAGES = (
    "https://www.northernbeaches.nsw.gov.au/things-to-do/beaches",
    "https://www.northernbeaches.nsw.gov.au/things-to-do/rockpools",
)
# Measured waves: the national ocean data service's near-real-time wave buoys (no key). Each region names its
# buoys by site_name: MHL's Sydney buoy (11 km off Long Reef, ~90 m deep) and IMOS's Collaroy-Narrabeen nearshore
# buoy (1 km off Narrabeen, ~11 m deep)
BUOY_WFS = "https://geoserver-123.aodn.org.au/geoserver/ows"
BUOY_LAYER = "aodn:aodn_wave_nrt_v2_timeseries_data"
BUOY_LOG_DAYS = 30  # measured vs modelled, every 3 hours
# Swell anchored to the buoy (R-S11). The Sydney buoy is in deep water off Long Reef, like the marine model's cell:
# the Narrabeen buoy is in 11 m and already shaped by the shore, so it isn't used for this. The buoy usually reads
# BUOY_BIAS times the model; every rule was set against the model, so that much is already in them, and only how far
# the buoy is from its usual moves the swell
BUOY_ANCHOR = "Sydney"
BUOY_BIAS = 1.27  # the buoy over the model, geometric mean of 222 three-hourly readings, 11 Nov to 10 Dec 2026
BUOY_PERSIST = 0.8  # how much of the buoy's gap from the usual still holds just after a reading...
BUOY_MEMORY = 60  # ...fading over this many hours (fitted to the same log: 0.78 at 3 h, 0.52 at 24 h, 0.36 at 48 h)
# The lifeguards' wave height, on the model's scale (R-LG5): they report the breaking face and the bigger sets,
# 1.57x the buoy-scaled model on average over 84 reports to 10 Dec 2026 (scripts/fit_wrap.py)
LIFEGUARD_SCALE = 1.57
LIFEGUARD_WAVES = (0.5, 3.0)  # the most their report can shrink or grow the model's height: past that it's a misread
LIFEGUARD_LOG_DAYS = 120  # how long scores.json keeps reported vs modelled wave heights for calibration
