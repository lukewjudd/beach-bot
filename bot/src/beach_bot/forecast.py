"""Fetching forecasts (Open-Meteo, Beachwatch) and what is measured on the day (Randwick's lifeguards, Northern
Beaches Council's closures, the wave buoys, BOM's rain gauges), and parsing them. The look-backs over the hourly
series are in series.py; the reports the scorer reads, in reports.py."""

import html
import io
import json
import math
import re
import sys
import tarfile
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from statistics import quantiles
from urllib.parse import urlsplit

import requests

from .beaches import EASTERN
from .config import (
    BOM_OBS_URL,
    BOM_SHIFT_MAX,
    BOM_TOWNS_URL,
    BUOY_ANCHOR,
    BUOY_BIAS,
    BUOY_LAYER,
    BUOY_MEMORY,
    BUOY_PERSIST,
    BUOY_WFS,
    COUNCIL_STATUS_PAGES,
    FORECAST_DAYS,
    FORECAST_RAIN_MODELS,
    LIFEGUARD_FEED,
    LIFEGUARD_SCALE,
    LIFEGUARD_WAVES,
    RAIN_MODELS,
    TZ,
)
from .reports import Reports, council_name
from .series import consensus_rain

LIVE_TIMEOUT = (10, 30)  # s to connect, s to wait for an answer: Open-Meteo usually answers in under a second
RETRY_AFTER = (3, 10)  # s before the second and third tries
_DOWN = {}  # host -> the error that ran out its tries this run


def fetch_json(url, params, timeout=LIVE_TIMEOUT, tries=3):
    """Now and then Open-Meteo hangs, and it tends to keep hanging for the same container (2 Dec 2026: eight tries
    over four minutes, then a fresh Cloud Run attempt got straight through). So: a couple of quick tries, and once
    a host has run out of them it's down for the rest of the run, so the run fails fast and Cloud Run starts a new
    container. Only a hang, a dropped connection or a server error is tried again: never "too many requests"
    (Beachwatch allows 24 a minute) or a bad request."""
    host = urlsplit(url).hostname
    if host in _DOWN:
        raise _DOWN[host]
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code < 500 or attempt == tries - 1:
                r.raise_for_status()
                return r.json()
            err = requests.HTTPError(f"{r.status_code} from {url}")
        except (requests.Timeout, requests.ConnectionError) as e:
            if attempt == tries - 1:
                _DOWN[host] = e
                raise
            err = e
        print(f"retrying {url} ({err})", file=sys.stderr)
        time.sleep(RETRY_AFTER[min(attempt, len(RETRY_AFTER) - 1)])


def fetch_weather(url, params, **fetch):
    """There's no model grid cell on the coast itself: the nearest land cell is ~7km inland
    (too hot, too calm) and the coastal cell is over the water (too cool, too windy). The beach
    sits between them, so average the two. Wind direction is averaged as a vector."""
    land = fetch_json(url, {**params, "cell_selection": "land"}, **fetch)
    sea = fetch_json(url, {**params, "cell_selection": "sea"}, **fetch)
    out = {**land, "hourly": {"time": land["hourly"]["time"]}}
    for k, lv in land["hourly"].items():
        if k == "time":
            continue
        sv = sea["hourly"][k]
        if k == "weather_code":  # codes aren't quantities: keep the worse of the two (95+ = thunderstorm)
            out["hourly"][k] = [max(a or 0, b or 0) for a, b in zip(lv, sv, strict=True)]
            continue
        if k == "wind_direction_10m":
            ws_l, ws_s = land["hourly"]["wind_speed_10m"], sea["hourly"]["wind_speed_10m"]
            vals = []
            for a, b, sa, sb in zip(lv, sv, ws_l, ws_s, strict=True):
                if None in (a, b, sa, sb):
                    vals.append(a if a is not None else b)
                    continue
                x = sa * math.sin(math.radians(a)) + sb * math.sin(math.radians(b))
                y = sa * math.cos(math.radians(a)) + sb * math.cos(math.radians(b))
                vals.append(round(math.degrees(math.atan2(x, y)) % 360))
            out["hourly"][k] = vals
        else:
            out["hourly"][k] = [
                a if b is None else b if a is None else (a + b) / 2 for a, b in zip(lv, sv, strict=True)
            ]
    if "temperature_2m" in land["hourly"]:
        # The land cell on its own is the day's headline high (it sits by Observatory Hill in the east): what
        # Context.warmth reads for where the day's heading. On sea-breeze days the blend runs 4-5° under it.
        out["hourly"]["temperature_2m_land"] = land["hourly"]["temperature_2m"]
    if "relative_humidity_2m" in land["hourly"]:
        out["hourly"]["relative_humidity_2m_land"] = land["hourly"]["relative_humidity_2m"]  # goes with the land air
    return out


_RUN = {}


def once(feed, key, fetch):
    """A feed both regions read, fetched once per run: `key` (the hour) keeps a long local session from reusing an
    old answer. An outage is remembered too (as the exception, raised again), so the second region doesn't wait
    for it a second time."""
    if (feed, key) not in _RUN:
        try:
            _RUN[feed, key] = fetch()
        except Exception as e:
            _RUN[feed, key] = e
    if isinstance(_RUN[feed, key], Exception):
        raise _RUN[feed, key]
    return _RUN[feed, key]


def load_data(region=EASTERN, now=None):
    """Everything the run scores from, as of `now` (one clock for the whole run, so a run that straddles midnight
    doesn't mix two todays)."""
    now = now or datetime.now(TZ)
    hour = now.strftime("%Y-%m-%dT%H")
    wx = fetch_weather(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": region.forecast_point[0],
            "longitude": region.forecast_point[1],
            "hourly": "temperature_2m,relative_humidity_2m,precipitation,precipitation_probability,wind_speed_10m,"
            "wind_direction_10m,wind_gusts_10m,cloud_cover,cloud_cover_low,cloud_cover_mid,cloud_cover_high,uv_index,"
            "weather_code,cape",
            "daily": "sunrise,sunset",
            "timezone": "Australia/Sydney",
            "past_days": 7,  # a week back: spearfishing reads a week of rain and three days of swell
            "forecast_days": FORECAST_DAYS,
        },
    )
    sea = fetch_json(
        "https://marine-api.open-meteo.com/v1/marine",
        {
            "latitude": region.marine_point[0],
            "longitude": region.marine_point[1],
            "cell_selection": "sea",
            "hourly": "wave_height,swell_wave_height,swell_wave_direction,swell_wave_period,"
            "secondary_swell_wave_height,secondary_swell_wave_direction,secondary_swell_wave_period,"
            "wind_wave_height,wind_wave_direction,wind_wave_period,wave_period,"
            "sea_surface_temperature,sea_level_height_msl,ocean_current_velocity",
            "timezone": "Australia/Sydney",
            "past_days": 7,  # a week back: spearfishing reads a week of rain and three days of swell
            "forecast_days": FORECAST_DAYS,
        },
    )
    try:
        bw = once("beachwatch", hour, lambda: fetch_json("https://api.beachwatch.nsw.gov.au/public/sites/geojson", {}))
        beachwatch = fresh_forecasts(bw["features"], now.date())
    except Exception as e:  # Beachwatch down: fall back to rain rules
        print(f"Beachwatch unavailable ({e}); using rain thresholds", file=sys.stderr)
        beachwatch = {}
    reports = Reports(
        beachwatch=beachwatch, lifeguards=lifeguard_reports(now.date(), hour), buoys=buoy_readings(region.buoys, now)
    )
    if region.council_status:
        reports.council = council_statuses()

    hours = {}
    for i, t in enumerate(wx["hourly"]["time"]):
        hours[t] = {k: v[i] for k, v in wx["hourly"].items() if k != "time"}
    for i, t in enumerate(sea["hourly"]["time"]):
        if t in hours:
            hours[t].update({k: v[i] for k, v in sea["hourly"].items() if k != "time"})
    anchor_to_bom(hours, bom_highs(region.bom_town, hour))
    anchor_to_buoy(hours, reports.buoys)
    past_rain(hours, now, region.forecast_point)
    gauge_rain(hours, region.rain_gauges, hour)
    measured_water(hours, region, reports.lifeguards, now.date())
    measured_waves(hours, region, reports.lifeguards, now.date())
    sun = {
        d: (datetime.fromisoformat(r), datetime.fromisoformat(s))
        for d, r, s in zip(wx["daily"]["time"], wx["daily"]["sunrise"], wx["daily"]["sunset"], strict=True)
    }
    return hours, sun, reports


def measured_water(hours, region, lifeguards, today):
    """Today's water temperature from the region's lifeguard reports (R-LG2), in place of the marine model's.
    The model's is a cell offshore and misses the cold a southerly or upwelling pushes onto the beaches (Coogee
    17C on 12 Nov 2026 with the model at 20C). Readings vary beach to beach (17 to 20 that morning, 2km apart),
    so the middle one stands for the region. Only today's hours: the reports say nothing about tomorrow. The
    model's own reading is kept as sea_surface_temperature_model, for the trend and to compare against."""
    temps = sorted(
        rep["water_c"]
        for b in region.beaches
        if b.lifeguard and (rep := lifeguards.get(b.lifeguard)) and 10 <= (rep.get("water_c") or 0) <= 30
    )
    if not temps:
        return None
    n = len(temps)
    water = temps[n // 2] if n % 2 else (temps[n // 2 - 1] + temps[n // 2]) / 2
    for t, h in hours.items():
        h["sea_surface_temperature_model"] = h.get("sea_surface_temperature")
        if t[:10] == today.isoformat():
            h["sea_surface_temperature"] = water
            h["water_measured"] = True
    return water


def measured_waves(hours, region, lifeguards, today):
    """Today's waves at each lifeguard beach from its lifeguards' report (R-LG5): measured beats modelled. Their
    height, put on the model's scale (LIFEGUARD_SCALE), over the model's at the hour they reported, scales the
    beach's height for the rest of today, so the model's shape (the tide, the surge, a swell easing) stays and their
    report sets the size. Hours keep it as lifeguard_waves {beach name: scale}; the lifeguard log still compares
    against the model's own height. 10 Dec 2026: Clovelly 1.5 m at 8:34am against the model's 0.5 m."""
    from .scoring import at_beach  # scoring doesn't import this module, but keeps it to the one call

    for b in region.beaches:
        rep = lifeguards.get(b.lifeguard) if b.lifeguard else None
        h = hours.get(rep["time"][:13] + ":00") if rep and rep.get("waves_m") else None
        model = at_beach(h, b, measured=False) if h else 0
        if model < 0.05:
            continue  # no report, no height, or a flat model to scale from
        lo, hi = LIFEGUARD_WAVES
        scale = min(hi, max(lo, rep["waves_m"] / LIFEGUARD_SCALE / model))
        for t, hh in hours.items():
            if t[:10] == today.isoformat():
                hh.setdefault("lifeguard_waves", {})[b.name] = scale


BROWSER_UA = "Mozilla/5.0 (compatible; beach-bot)"


def council_statuses():
    """Northern Beaches Council's status for each beach and rockpool right now (R-LG3), as
    {"beaches": {name: {"status", "message"}}, "pools": {...}} with council_name() keys, or empty if the site's
    down. The listings are 20 to a page."""
    out = {"beaches": {}, "pools": {}}
    for url, kind in zip(COUNCIL_STATUS_PAGES, ("beaches", "pools"), strict=True):
        for page in range(5):
            try:
                r = requests.get(url, params={"page": page}, headers={"User-Agent": BROWSER_UA}, timeout=30)
                r.raise_for_status()
            except Exception as e:
                print(f"council statuses unavailable ({e})", file=sys.stderr)
                break
            rows = parse_council(r.text)
            if not rows or rows.keys() <= out[kind].keys():
                break
            out[kind].update(rows)
    return out


def parse_council(text):
    """{council_name: {"status": "open" | "check at location" | "closed" | ..., "message": str | None}}"""
    rows = {}
    for art in re.findall(r"<article\b.*?</article>", text, re.S):
        name = re.search(r'node__title">.*?<span>([^<]+)</span>', art, re.S)
        status = re.search(r"status-wrapper status-([\w-]+)", art)
        if not name or not status:
            continue
        msg = re.search(r"ras-message'>.*?Message</span>\s*<span>(.*?)</span>", art, re.S)
        rows[council_name(html.unescape(name[1]))] = {
            "status": status[1].replace("-", " "),
            "message": html.unescape(re.sub(r"<[^>]+>", "", msg[1])).strip() if msg else None,
        }
    return rows


def buoy_readings(sites, now):
    """The last day's readings from the region's wave buoys (R-LG4), oldest first: [{"buoy", "time" (local, to
    the minute), "hs" (m), "period" (peak, s), "deg" (peak direction, from)}], or [] if the feed's down. MHL's
    buoys give Hs from zero crossings (WHTH), the IMOS ones spectral Hs (WSSH): near enough the same thing."""
    if not sites:
        return []
    hour = now.strftime("%Y-%m-%dT%H")
    try:
        return parse_buoys(once("buoys", hour, lambda: _buoy_features(hour)), sites)
    except Exception as e:  # the readings on the day go without
        print(f"wave buoys unavailable ({e})", file=sys.stderr)
        return []


def _buoy_features(hour):
    """Every Sydney buoy's last day. The server is often down, and then can take a minute to say so: two short
    tries (and `once` keeps the second region from waiting for an outage again). The buoys only feed the readings
    on the day, so going without is cheap."""
    since = (datetime.fromisoformat(hour + ":00").replace(tzinfo=TZ) - timedelta(hours=24)).astimezone(UTC)
    params = {
        "service": "WFS",
        "version": "1.0.0",
        "request": "GetFeature",
        "typeName": BUOY_LAYER,
        "outputFormat": "application/json",
        "propertyName": "site_name,TIME,WSSH,WHTH,WPPE,WPDI",
        # Sydney's stretch of coast, by place: a filter on the station names trips the server's firewall
        "CQL_FILTER": f"TIME > '{since:%Y-%m-%dT%H:%M:%SZ}' AND "
        "LATITUDE > -34.2 AND LATITUDE < -33.4 AND LONGITUDE > 151",
    }
    for attempt in range(2):
        try:
            # It turns away python-requests' own user agent
            r = requests.get(BUOY_WFS, params=params, headers={"User-Agent": "beach-bot"}, timeout=LIVE_TIMEOUT)
            r.raise_for_status()
            return r.json()["features"]
        except Exception:
            if attempt == 1:
                raise


def parse_buoys(features, sites):
    out = []
    for f in features:
        p = f["properties"]
        if p.get("site_name") not in sites:
            continue
        hs = p.get("WSSH") if p.get("WSSH") is not None else p.get("WHTH")
        if hs is None or not p.get("TIME"):
            continue
        t = datetime.fromisoformat(p["TIME"].replace("Z", "+00:00")).astimezone(TZ)
        out.append(
            {
                "buoy": p["site_name"],
                "time": t.isoformat(timespec="minutes"),
                "hs": round(hs, 2),
                "period": round(p["WPPE"], 1) if p.get("WPPE") is not None else None,
                "deg": round(p["WPDI"]) if p.get("WPDI") is not None else None,
            }
        )
    return sorted(out, key=lambda r: r["time"])


def lifeguard_reports(today, hour=None):
    """Randwick Council's lifeguard reports (Clovelly, Coogee, Maroubra, Little Bay), or {} if the feed's down.
    It's the council's RSS feed for exactly this; the reports page itself sits behind a bot check, so only the
    feed is read."""

    def get():
        r = requests.get(LIFEGUARD_FEED, timeout=30)
        r.raise_for_status()
        return r.text

    try:
        return parse_lifeguards(once("lifeguards", hour or today.isoformat(), get), today)
    except Exception as e:
        print(f"lifeguard reports unavailable ({e})", file=sys.stderr)
        return {}


def parse_lifeguards(xml_text, today):
    """Today's report per beach, by feed title. A beach's item stays in the feed until its next report, so one
    from an earlier day is dropped rather than read as today's. Each report's description is labelled fields
    (<p><strong>Rips:</strong> Dangerous</p>); the free-text Description is kept as it's written."""
    out = {}
    for item in ET.fromstring(xml_text).iter("item"):
        title = (item.findtext("title") or "").strip()
        try:
            when = parsedate_to_datetime(item.findtext("pubDate") or "").astimezone(TZ)
        except (TypeError, ValueError):
            continue
        if not title or when.date() != today:
            continue
        fields = {
            k.strip().lower(): html.unescape(re.sub(r"<[^>]+>", "", v)).strip()
            for k, v in re.findall(
                r"<strong>\s*([^<:]+):\s*</strong>(.*?)</p>", item.findtext("description") or "", re.S
            )
        }
        out[title] = {
            "time": when.isoformat(timespec="minutes"),
            "summary": fields.get("summary"),
            "status": fields.get("beach status"),
            "closed": (fields.get("beach status") or "").lower().startswith("closed"),
            "water_c": _number(fields.get("water temp")),
            "waves": fields.get("wave height"),
            "waves_m": _number(fields.get("wave height"), largest=True),
            "rips": fields.get("rips"),
            "bluebottles": fields.get("bluebottles"),
            "stingers": _stingers(fields.get("bluebottles")),
            "description": fields.get("description"),
        }
    return out


def _number(text, largest=False):
    """18 from "18 C"; 2 from "+2m"; with largest, 1 from "0.5-1m"."""
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", text or "")]
    return (max(nums) if largest else nums[0]) if nums else None


def _stingers(text):
    """ "none" when the lifeguards say there aren't any, "seen" when they've seen some, None when it's not said
    or it's worded in a way that isn't clear either way."""
    t = (text or "").lower()
    if not t:
        return None
    if re.search(r"\b(none|nil|no)\b", t):
        return "none"
    if re.search(r"sighted|present|some|few|many|lots|numerous|heavy|light|moderate|scattered|\d", t):
        return "seen"
    return None


def fresh_forecasts(features, today):
    """Beachwatch pollution forecasts that were issued today. The feed updates around 6am, so an early run
    sees yesterday's call, which can say "Unlikely" from before a storm; that one is dropped (rain rules apply).
    It's updated at 6am and 1:30pm (and when conditions change), though today's 6am call can take a couple of hours
    to show up."""
    out = {}
    for f in features:
        p = f["properties"]
        stamp = p.get("pollutionForecastTimeStamp")
        if not stamp:
            continue
        # .NET writes 7 decimal places, which fromisoformat won't take
        issued = datetime.fromisoformat(re.sub(r"\.\d+", "", stamp)).astimezone(TZ).date()
        if issued == today:
            out[p["siteName"]] = p.get("pollutionForecast")
    return out


def past_rain(hours, now, point):
    """Rain across several models, over the default model's. Past hours: a wetter read, as a fallback for when the
    BOM gauges are down. One model smears storms out: on the night of 3 Nov 2026 the default had 6mm where Sydney
    Airport measured 22mm, so the rain rules never kicked in. The 75th percentile of six models had 12.5mm there
    and barely moves on ordinary days. Leaning wet is the safe side for water quality, since it's the runoff that
    matters. Hours to come: a vote of eight models (consensus_rain, R-RF1)."""
    models = tuple(dict.fromkeys(RAIN_MODELS + FORECAST_RAIN_MODELS))
    try:
        wx = fetch_weather(
            "https://api.open-meteo.com/v1/forecast",
            {
                "latitude": point[0],
                "longitude": point[1],
                "hourly": "precipitation",
                "models": ",".join(models),
                "timezone": "Australia/Sydney",
                "past_days": 7,  # a week back: spearfishing reads a week of rain and three days of swell
                "forecast_days": FORECAST_DAYS,
            },
        )
    except Exception as e:  # keep the single model's rain
        print(f"multi-model rain unavailable ({e}); using the default model", file=sys.stderr)
        return
    h = wx["hourly"]
    cutoff = now.strftime("%Y-%m-%dT%H:00")
    for i, t in enumerate(h["time"]):
        if t in hours and t <= cutoff:
            vals = [h[f"precipitation_{m}"][i] or 0 for m in RAIN_MODELS]
            hours[t]["precipitation"] = quantiles(vals, n=4, method="inclusive")[2]
    ahead = {
        m: {t: v for t, v in zip(h["time"], h[f"precipitation_{m}"], strict=True) if t > cutoff and v is not None}
        for m in FORECAST_RAIN_MODELS
    }
    for t, mm in consensus_rain(ahead).items():
        if t in hours:
            hours[t]["precipitation"] = mm


def bom_highs(town, hour=None):
    """BOM's forecast high for each of the next 7 days at a town ({"2026-12-09": 28, ...}), from its town
    forecasts on the public FTP. Empty if the feed's down or the town isn't in it."""

    def get():
        with urllib.request.urlopen(BOM_TOWNS_URL, timeout=60) as r:
            return r.read()

    try:
        return parse_bom_highs(once("bom-towns", hour, get), town)
    except Exception as e:  # keep the model's temperatures
        print(f"BOM town forecasts unavailable ({e}); using the model's temperatures", file=sys.stderr)
        return {}


def parse_bom_highs(xml_bytes, town):
    root = ET.fromstring(xml_bytes)
    area = next((a for a in root.iter("area") if a.get("description") == town), None)
    highs = {}
    for fp in area.findall("forecast-period") if area is not None else []:
        high = next((e.text for e in fp.findall("element") if e.get("type") == "air_temperature_maximum"), None)
        if high is not None:
            highs[fp.get("start-time-local")[:10]] = float(high)
    return highs


def anchor_to_bom(hours, highs):
    """Shift each day's air temperature so the model's high matches BOM's for the region's town (R-T4). Models
    disagree most about the sea breeze (9 Dec 2026: ECMWF had Sydney at 23°, GFS 31°, BOM 29), and BOM's
    forecasters see them all. The whole day moves by the same amount, land and beach air alike, so the model's
    shape (when the sea breeze comes in) stays. Hours keep the shift as bom_shift."""
    for day, high in highs.items():
        keys = [t for t in hours if t.startswith(day)]
        daytime = [hours[t].get("temperature_2m_land") for t in keys if 9 <= int(t[11:13]) <= 17]
        daytime = [v for v in daytime if v is not None]
        if not daytime:
            continue
        shift = max(-BOM_SHIFT_MAX, min(BOM_SHIFT_MAX, high - max(daytime)))
        for t in keys:
            h = hours[t]
            for k in ("temperature_2m", "temperature_2m_land"):
                if h.get(k) is not None:
                    h[k] += shift
            h["bom_shift"] = shift


WAVE_HEIGHTS = ("wave_height", "swell_wave_height", "secondary_swell_wave_height", "wind_wave_height")


def anchor_to_buoy(hours, readings):
    """Scale the swell by what the Sydney buoy is measuring (R-S11): measured beats modelled. The buoy usually reads
    BUOY_BIAS times the model, and every rule was set against the model, so only the buoy's gap from its usual counts.
    Hours the buoy has read take the reading's gap (the nearest within 90 minutes); after the last reading the gap
    fades, BUOY_PERSIST of it and less with every hour (BUOY_MEMORY), since a model that's running high or low
    tends to keep doing it for a day or two. The last 6 hours of readings are averaged, as one reading is noisy.
    Hours keep the model's height as wave_height_model (what the buoy log compares against) and the scale as
    buoy_factor. With no readings (the feed's down) nothing changes."""
    usual = math.log(BUOY_BIAS)
    gaps = []
    for r in readings:
        h = hours.get(r["time"][:13] + ":00") if r["buoy"] == BUOY_ANCHOR else None
        if h and h.get("wave_height") and r.get("hs"):
            gaps.append((datetime.fromisoformat(r["time"]), math.log(r["hs"] / h["wave_height"]) - usual))
    if not gaps:
        return
    last = gaps[-1][0]
    recent = [g for t, g in gaps if t >= last - timedelta(hours=6)]
    live = sum(recent) / len(recent)
    for t, h in hours.items():
        if h.get("wave_height") is None:
            continue
        when = datetime.fromisoformat(t).replace(tzinfo=last.tzinfo)
        if when > last:
            gap = live * BUOY_PERSIST * math.exp(-(when - last).total_seconds() / 3600 / BUOY_MEMORY)
        else:
            near = [g for t2, g in gaps if abs((t2 - when).total_seconds()) <= 5400]
            if not near:
                continue  # before the buoy's day of readings: the model as it is
            gap = sum(near) / len(near)
        h["wave_height_model"] = h["wave_height"]
        h["buoy_factor"] = math.exp(gap)
        for k in WAVE_HEIGHTS:
            if h.get(k) is not None:
                h[k] *= h["buoy_factor"]


def gauge_rain(hours, stations, hour=None):
    """Rain that's actually fallen, from BOM's rain gauges, over the top of the modelled rain. Storms are patchy
    (on 3 Nov 2026 Observatory Hill had 50mm and the airport 22mm), so it takes the wetter station: for water
    quality it's the runoff that matters. Comes from BOM's public FTP, which is how BOM shares data for automated
    use: one bundle with the last ~72h of half-hourly readings for every NSW station."""

    def get():
        with urllib.request.urlopen(BOM_OBS_URL, timeout=60) as r:
            return r.read()

    try:
        bundle = tarfile.open(fileobj=io.BytesIO(once("bom", hour, get)), mode="r:gz")
        gauges = []
        for station in stations:
            f = bundle.extractfile(f"IDN60910.{station}.json")
            gauges.append(hourly_rain(json.load(f)["observations"]["data"]))
    except Exception as e:  # keep the modelled rain
        print(f"BOM rain gauges unavailable ({e}); using modelled rain", file=sys.stderr)
        return
    gauges = [g for g in gauges if g]
    if not gauges:
        return
    first, last = max(min(g) for g in gauges), min(max(g) for g in gauges)  # hours every gauge covers
    for t, h in hours.items():
        if first <= t <= last:
            h["precipitation"] = max(g.get(t, 0) for g in gauges)


def hourly_rain(observations):
    """BOM's half-hourly "rain since 9am" readings -> mm per hour, keyed like Open-Meteo (the hour ending at t)."""
    obs = sorted(observations, key=lambda o: o["aifstime_local"])
    hourly, prev = {}, None
    for o in obs:
        try:
            total = float(o["rain_trace"])
        except (TypeError, ValueError):  # "-" when the gauge didn't report
            continue
        at = datetime.strptime(o["aifstime_local"], "%Y%m%d%H%M%S")
        if prev is not None:
            fell = total if total < prev else total - prev  # the count resets at 9am
            end = at if at.minute == 0 else at.replace(minute=0) + timedelta(hours=1)
            key = end.strftime("%Y-%m-%dT%H:%M")
            hourly[key] = hourly.get(key, 0) + fell
        prev = total
    return hourly
