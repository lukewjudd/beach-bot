"""What carries from one run to the next in the scores file: the week's frozen calls, and the logs of what the
lifeguards and buoys measured next to the models (the bot keeps no other history)."""

from datetime import timedelta

from .config import BUOY_LOG_DAYS, LIFEGUARD_LOG_DAYS


def buoy_log(data, previous, now):
    """The last BUOY_LOG_DAYS of buoy_rows, carried in scores.json like the lifeguard log. A slot keeps its first
    reading."""
    since = (now.date() - timedelta(days=BUOY_LOG_DAYS)).isoformat()

    def slot(r):
        return f"{r['time'][:11]}{int(r['time'][11:13]) // 3 * 3:02d}", r["buoy"]

    rows = {slot(r): r for r in (previous or {}).get("buoy_log", []) if r["time"][:10] >= since}
    for r in data.get("buoy_log", []):
        rows.setdefault(slot(r), r)
    return sorted(rows.values(), key=lambda r: (r["time"], r["buoy"]))


def keep_this_week(data, previous, now):
    """Sessions that have started keep the last call made before they started, until the week (Mon-Sun) is out,
    so the site can show how each one was called. The bot keeps no history of its own: `previous` is the last
    scores.json, which already holds those frozen calls."""
    data["lifeguard_log"] = lifeguard_log(data, previous, now)
    data["buoy_log"] = buoy_log(data, previous, now)
    if not data.get("buoys") and previous:
        data["buoys"] = previous.get(
            "buoys", []
        )  # the feed failed this run: the last reading (the site hides it at 3h)
    if not previous:
        return data
    monday = (now.date() - timedelta(days=now.weekday())).isoformat()
    fresh = {s["key"]: s for s in data["sessions"]}
    for old in previous.get("sessions", []):
        if old["date"] < monday or old["start"] > now.isoformat():
            continue  # last week's, or hasn't started yet (the fresh call wins)
        new = fresh.get(old["key"])
        if new and old["date"] == now.date().isoformat() and not old.get("beachwatch") and new.get("beachwatch"):
            # Frozen before Beachwatch's forecast was out (the morning, every day): called again, once, with it (R-R1a)
            fresh[old["key"]] = {**new, "started": True, "frozen": True}
            continue
        # Started: freeze the call as it stood, whether this run recalculated it or the forecast has moved on
        fresh[old["key"]] = {**old, "started": True, "frozen": True}
    data["sessions"] = sorted(fresh.values(), key=lambda s: s["start"])
    return data


def lifeguard_log(data, previous, now):
    """Wave height and water temperature the lifeguards reported next to the models', one row per beach per
    morning, kept for LIFEGUARD_LOG_DAYS: the observations to tune each beach's exposure (and the sea
    temperature) against. Carried in scores.json like the
    week's frozen calls, since the bot keeps no history of its own."""
    since = (now.date() - timedelta(days=LIFEGUARD_LOG_DAYS)).isoformat()
    rows = {(r["date"], r["id"]): r for r in (previous or {}).get("lifeguard_log", []) if r["date"] >= since}
    for sid, rep in data.get("lifeguards", {}).items():
        if rep.get("waves_m") is None and rep.get("modelled_m") is None:
            continue
        day = rep["time"][:10]
        rows[day, sid] = {
            "date": day,
            "id": sid,
            "time": rep["time"][11:16],
            "reported": rep.get("waves"),
            "reported_m": rep.get("waves_m"),
            "modelled_m": rep.get("modelled_m"),
            "water_c": rep.get("water_c"),
            "modelled_water_c": rep.get("modelled_water_c"),
        }
    return sorted(rows.values(), key=lambda r: (r["date"], r["id"]))
