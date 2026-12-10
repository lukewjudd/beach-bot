"""The shape of scores-<region>.json for the map site (web/src/types.ts; the rule for changing it is at SCHEMA in
config.py). What carries from run to run is in history.py, and the bucket in storage.py."""

from datetime import timedelta

from . import swell
from .beaches import EASTERN, Beach, Pool, SpearSpot, SurfSpot
from .config import (
    DAYS_AHEAD,
    EVENT_THRESHOLD,
    FAVOURITE_TOLERANCE,
    FIRE_THRESHOLD,
    SCHEMA,
    SLOT_NAMES,
    SURF_THRESHOLD,
)
from .geo import compass, in_range, wind_kind
from .scoring import at_beach, at_break, fetch_share, surf_period, whole_points
from .sessions import (
    coast_report,
    conditions,
    hour_label,
    later_warning,
    lead_call,
    lead_kind,
    out_of_10,
    report,
    spear_context,
    spot_key,
    window,
    window_hours,
)
from .spear import predicted_vis, surge, swell_here


def slug(name, kind):
    return kind + "-" + "".join(c if c.isalnum() else "-" for c in name.lower()).strip("-").replace("--", "-")


def kind_of(spot):
    """What the site calls a spot: a swimming beach, a pool, a surf break, a spearfishing spot, or a beach on
    sheltered water, by which water ("harbour", "pittwater", "botany", "lagoon")."""
    return spot.water if spot.kind == "swim" and spot.harbour else spot.kind


def spot_id(spot):
    return slug(spot.name, kind_of(spot))


def area(beach):
    """The place a spot belongs to, so the site can group a beach with its surf break and pools ("Coogee")."""
    return beach.name.split(" (")[0]


def clock(t):
    return t.strftime("%-I:%M%p").lower()  # 5:41am


def export_scores(sessions, hours, ctx, reports, now, posted=None, sun=None, region=EASTERN):
    """Everything the map site needs for one region, as one JSON-able dict. `posted` is the session keys with a
    live calendar event (from sync), so the site says "worth it" exactly when the calendar has it; without a
    sync, 8/10+. `sun` is load_data()'s sunrise and sunset by date."""
    all_spots = [*region.beaches, *region.surf, *region.pools, *region.spear]
    by_name = {}  # (name, kind) -> spot: a beach and its surf break can share a name ("Maroubra")
    spots = []
    for sp in all_spots:
        by_name[sp.name, kind_of(sp)] = sp
        water = sp.beach if isinstance(sp, Pool | SurfSpot) else sp  # spearfishing spots are their own place
        spots.append(
            {
                "id": spot_id(sp),
                "name": sp.name,
                "kind": kind_of(sp),
                "snorkel": getattr(sp, "snorkel", False),
                "women_only": getattr(sp, "women_only", False),
                "unpatrolled": getattr(sp, "unpatrolled", False),
                "level": getattr(sp, "level", None),
                "watch_from": getattr(sp, "watch_from", None),
                "checked": getattr(sp, "checked", True),
                "entry": getattr(sp, "entry_note", None),
                # Spearfishing: the bottom round the pin, from the NSW seabed survey (depth range, reef share)
                "seabed": (
                    {k: sp.reef[k] for k in ("range_m", "reef", "steep") if k in sp.reef}
                    if isinstance(sp, SpearSpot) and sp.reef
                    else None
                ),
                "area": area(water),
                "lat": region.pin(sp)[0],
                "lon": region.pin(sp)[1],
            }
        )

    out_sessions = []
    for sess in sessions:
        lead = lead_call(sess)
        keys = window_hours(sess, lead.spot if lead else None)
        c = conditions(sess, hours, keys)
        best = sess.best
        kind = lead_kind(sess)

        def labels(spot, sess=sess):
            """A spot's best hours as labels, or None."""
            w = window(sess, spot)
            return [hour_label(w[0], 0), hour_label(w[1], 1)] if w else None

        def entry(sc, spot, notes, sess=sess):
            """A spot's call, plus every hour of the session for the site's hour-by-hour strip: the score (None
            when ruled out) and, for hours ruled out or stormy, why."""
            results = sess.hourly.get(spot_key(spot), [])
            why = {str(k): ns[0] for k, (s, ns) in enumerate(results) if ns and (s is None or "storms" in ns[0])}
            out = {"id": spot_id(spot), "score": sc, "rating": out_of_10(sc), "window": labels(spot)}
            out["notes"] = notes
            out["hourly"] = [None if s is None else whole_points(s) for s, _ in results]  # never rounded up into a 10
            if why:
                out["why"] = why
            if later := later_warning(sess, spot):
                out["later"] = later
            if here := conditions_here(sess, spot, hours, ctx):
                out["here"] = here
            return out

        scores = [entry(sc, b, notes) for sc, b, notes in sess.swim]
        scores += [entry(sc, sp, notes) for sc, sp, notes in sess.surf]
        scores += [entry(sc, p, notes) for sc, p, notes in sess.pools]
        scores += [entry(sc, sp, notes) for sc, sp, notes in sess.spear]
        out_sessions.append(
            {
                "key": sess.key,
                "hours": [hour_label(t, 0) for t in sess.hours],  # each hour's start, for the strip
                "date": sess.day.isoformat(),
                "label": f"{sess.start:%a} {SLOT_NAMES[sess.slot][0]}",
                "start": sess.start.isoformat(),
                "end": sess.end.isoformat(),
                "started": sess.start <= now,
                # Called with Beachwatch's forecast for its day (only today's exists, from about 6am): R-R1a
                "beachwatch": sess.day == now.date() and len(reports.beachwatch) > 0,
                # Worth it on the site at 8/10; the calendar holds out for 9 (in_event says if it has one)
                "posted": bool(sess.is_good),
                "in_event": sess.key in posted if posted is not None else bool(sess.for_calendar),
                # Past a couple of days the forecast is a guide, not a plan (and the calendar doesn't post it)
                "confidence": "high" if sess.day <= now.date() + timedelta(days=DAYS_AHEAD) else "low",
                "sun": (
                    {"rise": clock(sun[sess.day.isoformat()][0]), "set": clock(sun[sess.day.isoformat()][1])}
                    if sun and sess.day.isoformat() in sun
                    else None
                ),
                "tides": [{"kind": kind, "time": hour_label(t, 0)} for kind, t in ctx.tide_times(sess.day.isoformat())],
                "fire": best >= FIRE_THRESHOLD,
                # Surf's own call, for the site's surf mode: the best break on the surf scale, and whether it's in
                # the day's surf event (pumping, 8/10+ on that scale)
                "surf": surf_call(sess, posted, labels),
                # Spearfishing's own call: the best spot for everyone (not the advanced or unchecked ones)
                "spear": spear_call(sess, labels),
                "lead": {
                    "id": slug(lead.spot.name, kind) if lead else None,
                    "kind": kind,
                    "name": lead.spot.name if lead else None,
                    "score": best,
                    "rating": out_of_10(best),
                    "window": labels(lead.spot) if lead else None,
                },
                "conditions": {
                    "wind_kmh": round(c["wind"]),
                    "wind_dir": c["wind_dir"],
                    "wind_deg": round(c["wind_deg"]),  # direction it blows FROM, for the map's wind animation
                    "gust_kmh": round(c["gust"]),
                    "wind_desc": c["wind_desc"],
                    "swell_m": round(c["hs"], 1),
                    "swell_dir": c["swell_dir"],
                    "swell_deg": c["swell_deg"],  # where it comes FROM, for the map's swell layer
                    "period_s": round(c["period"]),
                    "air_c": round(c["air"]),
                    "water_c": round(c["sea"], 1) if c["sea"] else None,
                    "water_measured": c["sea_measured"],  # today's lifeguard reports, not the model
                    "rain_pct": round(c["rain_prob"]),
                    "uv": round(c["uv"]),
                    "cloud_pct": round(100 * c["cloud"]),  # the sky as the sun sees it (R-WX2)
                    "trains": swell_trains(hours, keys),
                },
                "report": report(sess, hours, ctx, reports, now.date()),
                "coast": coast_report(sess, hours, ctx, reports, now.date()),
                # Conditions at each spot, so the site can show the one you've picked
                "reports": {spot_id(sp): report(sess, hours, ctx, reports, now.date(), sp) for sp in all_spots},
                # Only beaches and pools get ruled out (surf always scores), and their names are unique
                "ruled_out": {
                    spot_id(by_name.get((name, "pool")) or next(b for b in region.beaches if b.name == name)): why
                    for name, why in sess.ruled_out.items()
                }
                | {spot_id(sp): why for sp in region.spear if (why := sess.spear_ruled_out.get(sp.name))},
                "scores": scores,
            }
        )
    fav = next(b for b in region.beaches if b.name == region.favourite)
    return {
        "schema": SCHEMA,
        "region": {"id": region.id, "name": region.name, "key": region.key},
        "generated_at": now.isoformat(timespec="minutes"),
        "thresholds": {"post": EVENT_THRESHOLD, "fire": FIRE_THRESHOLD, "surf": SURF_THRESHOLD},
        # The favourite wins close calls (R-TB1); the site ranks its list the same way as the headline
        "favourite": {"id": spot_id(fav), "tolerance": FAVOURITE_TOLERANCE},
        "spots": spots,
        "sessions": out_sessions,
        "lifeguards": lifeguards(region, hours, reports),
        "buoys": buoys(region, hours, reports),
        "buoy_log": buoy_rows(hours, reports),  # this run's; keep_this_week adds the last month's
        "swell_hours": swell_hours(hours, sessions, region),
    }


def swell_hours(hours, sessions, region=EASTERN):
    """Every hour from the Monday of this week to the last forecast day, for the swell chart: each wave train
    offshore as [height m, direction it comes from, period s] (null when there isn't one), the tide (sea level, m)
    and the height at each surf break. Hour i is `start` plus i hours. The main swell's period is the longer of
    its own and the whole sea's (R-SU6)."""
    days = sorted({s.day for s in sessions})
    if not days:
        return None
    # From the Monday of the first session's week, so the chart shows the whole week: the days already gone come
    # from the forecast's look-back (load_data fetches the past week)
    first = (days[0] - timedelta(days=days[0].weekday())).isoformat()
    keys = sorted(t for t in hours if first <= t[:10] <= days[-1].isoformat())
    if not keys:
        return None
    out = {"start": keys[0], "swell": [], "swell2": [], "chop": [], "tide": []}
    # The wave height at each surf break, hour by hour, as the surf score sees it: the chart draws the open
    # break's line over the offshore swell, so you can see what its shelter does to it
    out["breaks"] = {spot_id(sp): [round(at_break(hours[t], sp), 1) for t in keys] for sp in region.surf}
    for t in keys:
        h = hours[t]
        for kind, p in (("swell", "swell_wave"), ("swell2", "secondary_swell_wave"), ("chop", "wind_wave")):
            ht, deg = h.get(f"{p}_height"), h.get(f"{p}_direction")
            per = surf_period(h) if kind == "swell" else h.get(f"{p}_period") or 0
            ok = ht is not None and deg is not None and ht >= 0.05
            out[kind].append([round(ht, 2), round(deg), round(per, 1)] if ok else None)
        tide = h.get("sea_level_height_msl")
        out["tide"].append(None if tide is None else round(tide, 2))
    return out


def swell_trains(hours, keys):
    """Every wave train in the sea at the middle of the session's best hours, for surf mode: the main swell, a
    second swell from another direction, and the local wind chop. Surfers read a day by these: a clean groundswell
    under some wind chop is a different day from chop alone. The main swell's period is the longer of its own and
    the whole sea's, as the surf score reads it (R-SU6: the swell partition reads short on groundswell days)."""
    if not keys:
        return []
    h = hours[keys[len(keys) // 2]]
    out = []
    for kind, p in (("swell", "swell_wave"), ("swell2", "secondary_swell_wave"), ("chop", "wind_wave")):
        ht, deg, per = h.get(f"{p}_height"), h.get(f"{p}_direction"), h.get(f"{p}_period") or 0
        if not ht or ht < 0.1 or deg is None:
            continue
        per = surf_period(h) if kind == "swell" else per
        out.append({"kind": kind, "m": round(ht, 1), "dir": compass(deg), "deg": round(deg), "s": round(per)})
    return out


def conditions_here(sess, spot, hours, ctx=None):
    """What the session is like at this spot rather than out at sea, over its best window: the waves at its sand
    or break (the swell chip is the offshore swell, the same for the whole coast) and which way the wind blows
    there. Pools are left without waves: what matters there is swell over the walls, which the score covers."""
    keys = [t for t in window_hours(sess, spot) if t in hours]
    if not keys:
        return None
    mid = hours[keys[len(keys) // 2]]
    wdir, kmh = mid["wind_direction_10m"], mid["wind_speed_10m"]
    out = {
        "wind_kmh": round(kmh),
        "wind_dir": compass(wdir),
        "wind_kind": "light" if round(kmh) < 8 else wind_kind(wdir, spot.facing),
    }
    if isinstance(spot, Beach):  # R-W10: little open water upwind for this wind
        sheltered = fetch_share(spot, wdir) < 0.5
    else:
        sheltered = getattr(spot, "wind_shelter", None) and in_range(wdir, *spot.wind_shelter)
    if sheltered and round(kmh) >= 8:
        out["wind_kind"] += ", sheltered"
    if isinstance(spot, SpearSpot):
        # What it's like on the reef: the predicted visibility, the swell there, and how far the water surges on
        # the bottom
        sctx = spear_context(ctx)
        out["vis_m"] = round(sum(predicted_vis(spot, t, sctx) for t in keys) / len(keys))
        out["waves_m"] = round(sum(swell_here(hours[t], spot) for t in keys) / len(keys), 1)
        out["surge_m"] = round(sum(surge(hours[t], spot) for t in keys) / len(keys), 1)
    elif isinstance(spot, SurfSpot):
        out["waves_m"] = round(sum(at_break(hours[t], spot) for t in keys) / len(keys), 1)
        # Each swell train as it arrives at this break (its exposure to that direction and period, then breaking
        # height), biggest first: a south groundswell can be the bigger wave at Bondi's south end while an east
        # wind swell is the bigger one offshore. The score itself reads the whole sea on the main swell's direction
        key = swell.key(spot)
        trains = []
        for t in swell_trains(hours, keys):
            k = swell.exposure(spot, key, t["deg"], t["s"])
            m = swell.breaker(t["m"] * k, t["s"], exponent=0.7, ref=10)
            if m >= 0.1:
                trains.append({**t, "m": round(m, 1)})
        out["trains"] = sorted(trains, key=lambda t: -t["m"])
    elif not isinstance(spot, Pool):
        out["waves_m"] = round(sum(at_beach(hours[t], spot) for t in keys) / len(keys), 1)
    return out


def surf_call(sess, posted, labels):
    """The session's best surf break, or None where no break was scored."""
    if not sess.surf:
        return None
    sc, sp, _ = sess.surf[0]
    in_event = sess.key in getattr(posted, "surf", set()) if posted is not None else sess.surf_for_calendar
    return {
        "id": spot_id(sp),
        "name": sp.name,
        "score": sc,
        "rating": out_of_10(sc),
        "window": labels(sp),
        "posted": sc >= SURF_THRESHOLD,
        "in_event": bool(in_event),
    }


def spear_call(sess, labels):
    """The session's best spearfishing spot for everyone, or None when every one is a no-go."""
    best = next((x for x in sess.spear if not x.spot.advanced), None)
    if not best:
        return None
    sc, sp, _ = best
    return {"id": spot_id(sp), "name": sp.name, "score": sc, "rating": out_of_10(sc), "window": labels(sp)}


def lifeguards(region, hours, reports):
    """This morning's lifeguard reports by spot id (R-LG1), each with what the swell model had for that beach at
    that hour, so the two can be compared over time (see LIFEGUARD_LOG_DAYS)."""
    out = {}
    for b in region.beaches:
        rep = reports.lifeguards.get(b.lifeguard) if b.lifeguard else None
        if not rep:
            continue
        h = hours.get(rep["time"][:13] + ":00")
        model_c = h.get("sea_surface_temperature_model", h.get("sea_surface_temperature")) if h else None
        out[spot_id(b)] = {
            **rep,
            "modelled_m": round(at_beach(h, b, measured=False), 1) if h else None,
            "modelled_water_c": round(model_c, 1) if model_c is not None else None,
        }
    return out


BUOY_NAMES = {"Sydney": "Sydney buoy", "Collaroy Narrabeen": "Narrabeen buoy"}


def _model_at(hours, time):
    """The marine model offshore at a reading's hour: (Hs, swell period, swell direction), or Nones."""
    h = hours.get(time[:13] + ":00") or {}
    hs = h.get("wave_height_model", h.get("wave_height"))  # the model's own, before the buoy scaled it
    return hs, h.get("swell_wave_period"), h.get("swell_wave_direction")


def buoys(region, hours, reports):
    """The latest reading from each of the region's wave buoys (R-LG4), its own first (region.buoys), with the
    model's offshore figures for the same hour."""
    latest = {}
    for r in reports.buoys:
        latest[r["buoy"]] = r  # oldest first, so the last one stands
    out = []
    for name in [b for b in region.buoys if b in latest]:
        r = latest[name]
        hs, per, deg = _model_at(hours, r["time"])
        out.append(
            {
                "name": BUOY_NAMES.get(name, name),
                "time": r["time"],
                "hs_m": r["hs"],
                "period_s": r["period"],
                "deg": r["deg"],
                "dir": compass(r["deg"]) if r["deg"] is not None else None,
                "modelled_m": round(hs, 1) if hs is not None else None,
                "modelled_period_s": round(per, 1) if per is not None else None,
            }
        )
    return out


def buoy_rows(hours, reports):
    """One row per buoy every three hours (the reading nearest after 0, 3, 6... local), measured next to modelled,
    for checking the model and each beach's exposure against."""
    rows = {}
    for r in reports.buoys:
        slot = f"{r['time'][:11]}{int(r['time'][11:13]) // 3 * 3:02d}"
        if (slot, r["buoy"]) in rows:
            continue
        hs, per, deg = _model_at(hours, r["time"])
        rows[slot, r["buoy"]] = {
            "time": r["time"][:16],
            "buoy": r["buoy"],
            "hs": r["hs"],
            "period": r["period"],
            "deg": r["deg"],
            "model_hs": round(hs, 2) if hs is not None else None,
            "model_period": round(per, 1) if per is not None else None,
            "model_deg": round(deg) if deg is not None else None,
        }
    return list(rows.values())
