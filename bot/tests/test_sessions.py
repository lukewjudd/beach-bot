import re
from datetime import date, datetime

from conftest import make_forecast, score

from beach_bot.beaches import BEACHES
from beach_bot.calendar import event_body, fingerprint
from beach_bot.config import TZ
from beach_bot.export import export_scores
from beach_bot.reports import Reports
from beach_bot.series import Context
from beach_bot.sessions import build_sessions, out_of_10, report, score_session

WED = date(2026, 11, 4)


def test_calm_warm_morning_is_worth_it_at_clovelly():
    hours, sun = make_forecast(WED)
    sessions, ctx = score(hours, sun, WED)

    am = sessions["am"]
    assert am.is_good
    assert am.best_swim[1].name == "Clovelly"
    title, _ = event_body(am, hours, ctx, Reports(), WED)
    assert f"{out_of_10(am.best_swim[0])}/10 Clovelly" in title


def test_a_chilly_first_hour_doesnt_sink_a_good_morning():
    def cold_dawn(t, h):
        if t.startswith(WED.isoformat()) and t[11:13] == "06":
            h["temperature_2m"] = 15.0
            h["cloud_cover"] = 95  # and grey: still the worst hour, even with the day's warmth credited
        return h

    hours, sun = make_forecast(WED, cold_dawn)
    sessions, _ = score(hours, sun, WED)

    assert sessions["am"].is_good
    assert sessions["am"].windows["swim", "Clovelly"][0][11:13] == "07"


def test_heavy_rain_the_day_before_rules_out_clovelly():
    def downpour(t, h):
        if t.startswith("2026-11-03") and 6 <= int(t[11:13]):
            h["precipitation"] = 5.0  # 90mm from 6am on: every morning hour is past Clovelly's 20mm limit
        return h

    hours, sun = make_forecast(WED, downpour)
    sessions, _ = score(hours, sun, WED)

    assert "Clovelly" not in [b.name for _, b, _ in sessions["am"].swim]


def test_a_gusty_onshore_wind_is_not_worth_it():
    def blowing(t, h):
        h.update(wind_speed_10m=35.0, wind_direction_10m=45, wind_gusts_10m=55.0)
        return h

    hours, sun = make_forecast(WED, blowing)
    sessions, _ = score(hours, sun, WED)

    assert not sessions["am"].is_good
    assert not sessions["pm"].is_good


def test_water_temperature_counts_on_a_slope_not_in_steps():
    def water(temp):
        def tweak(t, h):
            h["sea_surface_temperature"] = temp
            return h

        return tweak

    def best(temp):
        sessions, _ = score(*make_forecast(WED, water(temp)), WED)
        return sessions["am"].best_swim

    # Either side of 22° is a fraction of a point apart, not a rating (it was 5 points: Sunday 13 Dec 2026)
    assert 0 <= best(22.1)[0] - best(21.9)[0] <= 1
    # Warmer water earns more; cold water earns nothing, and says so
    assert best(18.5)[0] <= best(21.0)[0] - 5
    assert "cold water" in best(18.5)[2]


def test_the_site_and_calendar_agree_on_what_is_worth_it(real_forecast):
    hours, sun, beachwatch, now = real_forecast
    ctx = Context(hours)
    sessions = build_sessions(hours, sun, now)
    for s in sessions:
        score_session(s, hours, ctx, beachwatch, now.date())

    data = export_scores(sessions, hours, ctx, beachwatch, now)

    for sess, exported in zip(sessions, data["sessions"], strict=True):
        assert exported["posted"] == bool(sess.is_good)
        assert exported["posted"] == (exported["lead"]["rating"] >= 8)


def test_monday_2_nov_was_not_worth_it(real_forecast):
    hours, sun, beachwatch, now = real_forecast
    ctx = Context(hours)
    sessions = build_sessions(hours, sun, now)
    for s in sessions:
        score_session(s, hours, ctx, beachwatch, now.date())
    monday = {s.slot: s for s in sessions if s.day == now.date()}

    # Glassy but only 16-19°: Clovelly's the pick, but it's a 7 (glassy earns full wind points whichever way)
    assert monday["am"].best_swim[1].name == "Clovelly"
    assert out_of_10(monday["am"].best_swim[0]) == 7
    assert not monday["am"].is_good
    # NE sea breeze gusting past 40 km/h under full cloud
    assert not monday["pm"].is_good


def test_conditions_are_per_spot_where_they_should_be():
    # A NE breeze and a 1m E swell: onshore and rough at Maroubra, sheltered inside Clovelly
    def ne_breeze(t, h):
        h.update(wind_speed_10m=22.0, wind_direction_10m=45, wind_gusts_10m=30.0, wave_height=1.0)
        h["swell_wave_direction"] = 90
        return h

    hours, sun = make_forecast(WED, ne_breeze)
    sessions, ctx = score(hours, sun, WED)
    am = sessions["am"]
    beach = {b.name: b for _, b, _ in am.swim}
    clovelly = report(am, hours, ctx, Reports(), WED, beach["Clovelly"])
    maroubra = report(am, hours, ctx, Reports(), WED, beach["Maroubra"])

    assert clovelly["Calm water"] > maroubra["Calm water"]
    assert clovelly["Wind"] > maroubra["Wind"]  # cross-shore at Clovelly, onshore at Maroubra
    assert "Water temp" not in clovelly  # one sea temperature for the coast: a summary stat, not a spot row


def test_beachwatch_wins_over_the_rain_rules_for_water_quality():
    def a_little_rain(t, h):
        if t.startswith("2026-11-02"):
            h["precipitation"] = 0.3  # ~7mm two days before: Coogee's Poor-grade rule would mark it down
        return h

    hours, sun = make_forecast(WED, a_little_rain)
    sessions, ctx = score(hours, sun, WED)
    am = sessions["am"]
    coogee = next(b for b in BEACHES if b.name == "Coogee")  # ruled out for swimming by the rain, still reported

    assert report(am, hours, ctx, Reports(), WED, coogee)["Water quality"] < 10  # no Beachwatch forecast
    assert report(am, hours, ctx, Reports({"Coogee Beach": "Unlikely"}), WED, coogee)["Water quality"] == 10


def test_started_sessions_keep_their_last_call_until_the_week_is_out():
    from datetime import datetime

    from beach_bot.config import TZ
    from beach_bot.history import keep_this_week

    now = datetime(2026, 11, 4, 18, 0, tzinfo=TZ)  # Wednesday evening
    fresh = {
        "sessions": [
            {
                "key": "beach20261104pm",
                "date": "2026-11-04",
                "start": "2026-11-04T17:00:00+11:00",
                "lead": {"rating": 9},
            }
        ]
    }
    previous = {
        "sessions": [
            {
                "key": "beach20261026am",
                "date": "2026-10-26",
                "start": "2026-10-26T05:50:00+11:00",
                "lead": {"rating": 5},
            },
            {
                "key": "beach20261102am",
                "date": "2026-11-02",
                "start": "2026-11-02T05:52:00+11:00",
                "lead": {"rating": 4},
            },
            {
                "key": "beach20261104pm",
                "date": "2026-11-04",
                "start": "2026-11-04T17:00:00+11:00",
                "lead": {"rating": 3},
            },
        ]
    }
    keys = {s["key"]: s for s in keep_this_week(fresh, previous, now)["sessions"]}

    assert "beach20261026am" not in keys  # last week: gone
    assert keys["beach20261102am"]["frozen"]  # Monday this week: kept
    assert keys["beach20261104pm"]["lead"]["rating"] == 3  # started an hour ago: the call it had, not a rescore


def test_a_morning_frozen_before_beachwatch_is_called_again_once_with_it():
    from datetime import datetime

    from beach_bot.config import TZ
    from beach_bot.history import keep_this_week

    def run(now, old_am, new_am, day="2026-11-15"):
        base = {"key": f"beach{day.replace('-', '')}am", "date": day, "start": f"{day}T05:48:00+11:00"}
        out = keep_this_week({"sessions": [{**base, **new_am}]}, {"sessions": [{**base, **old_am}]}, now)
        return out["sessions"][0]

    at_8 = datetime(2026, 11, 15, 8, 15, tzinfo=TZ)
    # Frozen at 5am on the rain rules; Beachwatch is out by 8: the 8am call, with it, is kept
    am = run(at_8, {"lead": {"rating": 6}, "beachwatch": False}, {"lead": {"rating": 3}, "beachwatch": True})
    assert am["lead"]["rating"] == 3 and am["frozen"]
    # From then on it's frozen as usual
    am = run(at_8, {"lead": {"rating": 3}, "beachwatch": True}, {"lead": {"rating": 7}, "beachwatch": True})
    assert am["lead"]["rating"] == 3
    # Beachwatch down all morning: the 5am call stands
    am = run(at_8, {"lead": {"rating": 6}, "beachwatch": False}, {"lead": {"rating": 2}, "beachwatch": False})
    assert am["lead"]["rating"] == 6
    # Yesterday's sessions aren't touched
    am = run(at_8, {"lead": {"rating": 6}}, {"lead": {"rating": 2}, "beachwatch": True}, day="2026-11-14")
    assert am["lead"]["rating"] == 6


def test_harbour_beaches_never_lead_or_make_a_session_worth_it():
    # A big swell rules the ocean beaches out; the harbour stays calm but must not post on its own
    def big_swell(t, h):
        h.update(wave_height=5.0, swell_wave_direction=135, swell_wave_period=12, wind_direction_10m=200)
        return h

    sessions, _ = score(*make_forecast(WED, big_swell), WED)
    am = sessions["am"]

    assert any(b.harbour for _, b, _ in am.swim)  # still scored, for the site
    assert am.best_swim is None or not am.best_swim[1].harbour
    harbour_best = max(sc for sc, b, _ in am.swim if b.harbour)
    assert am.best < harbour_best  # a calm harbour doesn't make the session worth it


def test_the_event_title_is_just_the_call():
    hours, sun = make_forecast(WED)
    sessions, ctx = score(hours, sun, WED)
    title, _ = event_body(sessions["am"], hours, ctx, Reports(), WED)
    assert title.endswith("Clovelly · Wed morning")
    assert "km/h" not in title and "°" not in title  # wind and temperatures live in the description


def test_events_are_only_rewritten_when_the_call_changes():
    hours, sun = make_forecast(WED)
    sessions, ctx = score(hours, sun, WED)
    title, desc = event_body(sessions["am"], hours, ctx, Reports(), WED)
    body = {
        "summary": title,
        "description": desc,
        "start": {"dateTime": "2026-11-04T06:00:00+11:00"},
        "end": {"dateTime": "2026-11-04T10:00:00+11:00"},
        "location": "Clovelly, NSW",
    }
    later = {**body, "description": desc.replace("Last changed", "Last changed (an hour on)")}
    wobble = {**body, "description": desc.replace("Weather", "Weather (a point either way)")}
    # 6 Nov: the sea warmed to 20 overnight and "cold water" dropped off the top 3 spots' notes
    notes = {**body, "description": desc.replace("(good snorkelling)", "(cold water, good snorkelling)")}
    # 13 Nov: Gordons Bay went 6 to 7 and back, and Bondi swapped in for it, each an email
    top3 = {**body, "description": re.sub(r"(\n\s+2\. )[^\n]*", r"\1Bondi (north end): 9/10 swim", desc)}
    new_lead = {**body, "summary": title.replace("Clovelly", "Bronte")}
    assert top3["description"] != desc
    assert fingerprint(later) == fingerprint(body) == fingerprint(wobble) == fingerprint(notes) == fingerprint(top3)
    assert fingerprint(new_lead) != fingerprint(body)


def test_every_day_is_three_sessions_end_to_end():
    for day in (WED, date(2026, 11, 7)):  # a weekday and a Saturday: the same split
        hours, sun = make_forecast(day)
        sessions, ctx = score(hours, sun, day)

        assert list(sessions) == ["am", "md", "pm"]
        assert sessions["am"].hours[-1][11:13] == "10"  # to 11am
        assert [t[11:13] for t in sessions["md"].hours] == ["11", "12", "13"]  # 11am to 2pm, no gap either side
        assert sessions["pm"].hours[0][11:13] == "14"
        assert sessions["md"].key.endswith("md")  # base32hex, so it can be a Google event id
        title, _ = event_body(sessions["md"], hours, ctx, Reports(), day)
        assert title.endswith(f"· {day:%a} midday")


def test_weekday_middays_are_on_the_site_but_not_the_calendar():
    sat = date(2026, 11, 7)
    weekday, _ = score(*make_forecast(WED), WED)
    weekend, _ = score(*make_forecast(sat), sat)
    assert not weekday["md"].in_calendar
    assert weekday["am"].in_calendar and weekday["pm"].in_calendar
    assert all(s.in_calendar for s in weekend.values())

    hours, sun = make_forecast(WED)
    ctx = Context(hours)
    now = datetime(2026, 11, 4, 3, tzinfo=TZ)
    sessions = build_sessions(hours, sun, now, days=[WED])
    for s in sessions:
        score_session(s, hours, ctx, Reports(), WED)
    md = next(s for s in sessions if s.slot == "md")
    assert md.is_good
    data = export_scores(sessions, hours, ctx, Reports(), now, posted=set())  # the calendar posted nothing
    assert next(x for x in data["sessions"] if x["key"] == md.key)["posted"]  # still worth it on the site


def test_weather_rates_a_cool_start_to_a_hot_day_like_the_score_does():
    def hot_day(t, h):  # 7 Nov 2026 at Clovelly: 17-22° through the morning, the land going to 29°, sunny
        hr = int(t[11:13])
        h["temperature_2m"] = 17.0 + max(0, min(hr - 6, 5))
        h["temperature_2m_land"] = 19.0 + max(0, min(hr - 6, 7)) * 1.5
        h["sea_surface_temperature"] = 20.5
        return h

    hours, sun = make_forecast(WED, hot_day)
    sessions, ctx = score(hours, sun, WED)
    assert report(sessions["am"], hours, ctx, Reports(), WED)["Weather"] >= 8  # was 6: the hour's 22° air alone

    def wet(t, h):
        h.update(precipitation_probability=80, precipitation=1.0, cloud_cover=100)
        return h

    hours, sun = make_forecast(WED, wet)
    sessions, ctx = score(hours, sun, WED)
    assert report(sessions["am"], hours, ctx, Reports(), WED)["Weather"] <= 5  # 26° but raining (it used to read 7)


def test_a_light_breeze_is_good_whichever_way_it_blows():
    # 7 Nov 2026 midday at Clovelly: 6-10 km/h across the inlet scored like a breezy day
    def light_ne(t, h):
        h.update(wind_speed_10m=10.0, wind_direction_10m=45, wind_gusts_10m=15.0)
        return h

    hours, sun = make_forecast(WED, light_ne)
    sessions, ctx = score(hours, sun, WED)
    clovelly = next(b for _, b, _ in sessions["am"].swim if b.name == "Clovelly")
    assert report(sessions["am"], hours, ctx, Reports(), WED, clovelly)["Wind"] >= 9


def test_the_bars_add_up_to_the_score():
    # Each bar step is 5 of the score's points, so the bars account for the score to within the extras
    # (bluebottles) and rounding
    def mixed(t, h):
        h.update(wind_speed_10m=17.0, wind_direction_10m=100, wind_gusts_10m=28.0, temperature_2m=22.0)
        h.update(wave_height=1.1, precipitation_probability=45)
        return h

    hours, sun = make_forecast(WED, mixed)
    sessions, ctx = score(hours, sun, WED)
    for sc, b, _ in sessions["am"].swim:
        bars = report(sessions["am"], hours, ctx, Reports(), WED, b)
        expected = 100 - 5 * sum(10 - v for v in bars.values())  # every bar at 10 is 100
        assert abs(sc - expected) <= 12, (b.name, sc, bars)


def test_no_part_goes_past_its_top():
    # 27 Nov 2024 at Bondi (north end): a glassy north-easter, but 19° water. Its NE bonus used to lift wind to
    # 25 of 15 and make it a 10/10; capped, the cool water costs it the 10
    def glassy_ne(t, h):
        h.update(wind_speed_10m=6.0, wind_direction_10m=30, wind_gusts_10m=14.0, sea_surface_temperature=19.0)
        return h

    hours, sun = make_forecast(WED, glassy_ne)
    sessions, ctx = score(hours, sun, WED)
    sc, bondi, _ = next(x for x in sessions["am"].swim if x[1].name == "Bondi (north end)")
    assert sc < 100
    assert report(sessions["am"], hours, ctx, Reports(), WED, bondi)["Wind"] == 10


def test_storms_after_the_best_hours_show_on_the_strip_and_as_a_warning():
    # 7 Nov 2026 at Clovelly: a good 2-4pm, then storms from 4pm. The score is the good stretch; the strip and
    # the warning show the rest
    def storms_from_4(t, h):
        if t.startswith(WED.isoformat()) and int(t[11:13]) >= 16:
            h["weather_code"] = 95
        return h

    hours, sun = make_forecast(WED, storms_from_4)
    ctx = Context(hours)
    now = datetime(2026, 11, 4, 3, tzinfo=TZ)
    sessions = build_sessions(hours, sun, now, days=[WED])
    for s in sessions:
        score_session(s, hours, ctx, Reports(), WED)
    pm = next(s for s in sessions if s.slot == "pm")
    assert pm.is_good  # 2-4pm is still worth it

    data = export_scores(sessions, hours, ctx, Reports(), now, posted=set())
    out = next(x for x in data["sessions"] if x["key"] == pm.key)
    assert out["hours"][:3] == ["2pm", "3pm", "4pm"]
    clovelly = next(x for x in out["scores"] if x["id"] == "swim-clovelly")
    assert clovelly["hourly"][0] >= 80 and clovelly["hourly"][2] is None
    assert clovelly["why"]["2"] == "storms ⚡"
    assert clovelly["later"] == "⚡ storms from 4pm"


def test_gordons_bay_goes_on_the_waves_in_the_bay_not_the_swell_outside():
    from beach_bot.scoring import score_swim_hour

    gordons = next(b for b in BEACHES if b.name == "Gordons Bay")
    t = f"{WED.isoformat()}T11:00"

    def at(**sea):
        hours, _ = make_forecast(WED, lambda _, h: {**h, **sea})
        return score_swim_hour(gordons, t, hours[t], Context(hours), Reports(), WED)

    # 23 Nov: 1.25m ENE wind swell at 7s, the middle of the bay calm on the cam. It used to be out on the 1.2m alone
    sea = dict(secondary_swell_wave_height=0.22, secondary_swell_wave_direction=159, secondary_swell_wave_period=11.7)
    sea |= dict(wind_wave_height=0.12, wind_wave_direction=298, wind_wave_period=1.7)
    sc, notes = at(wave_height=1.25, swell_wave_height=1.22, swell_wave_direction=65, swell_wave_period=7.3, **sea)
    assert sc is not None, notes
    # A proper ENE swell still fills the bay
    sc, notes = at(wave_height=2.2, swell_wave_height=2.1, swell_wave_direction=70, swell_wave_period=10, **sea)
    assert sc is None and notes == ["waves in the bay"]


def test_pittwater_botany_bay_and_lagoon_spots_have_their_own_kind_and_never_lead():
    from beach_bot.beaches import NORTHERN

    def big_swell(t, h):
        h.update(wave_height=5.0, swell_wave_direction=135, swell_wave_period=12, wind_direction_10m=200)
        return h

    hours, sun = make_forecast(WED, big_swell)
    sessions, ctx = score(hours, sun, WED, region=NORTHERN)
    am = sessions["am"]
    assert {b.water for _, b, _ in am.swim} >= {"ocean", "harbour", "pittwater", "lagoon"}
    assert am.best_swim is None or am.best_swim[1].water == "ocean"  # the calm bays never lead

    data = export_scores(
        list(sessions.values()), hours, ctx, Reports(), datetime(2026, 11, 4, 3, tzinfo=TZ), region=NORTHERN
    )
    spots = {s["name"]: s for s in data["spots"]}
    assert spots["The Basin"]["kind"] == "pittwater" and spots["The Basin"]["unpatrolled"]
    assert spots["Narrabeen Lagoon"]["kind"] == "lagoon"
    by_id = {s["id"]: s for s in data["spots"]}  # the beach shares its name with the surf break
    assert by_id["swim-turimetta"]["unpatrolled"]  # labelled, and an ocean beach: it can still lead
    assert not spots["Manly"]["unpatrolled"]
    east = {
        s["name"]: s for s in export_scores([], hours, ctx, Reports(), datetime(2026, 11, 4, 3, tzinfo=TZ))["spots"]
    }
    assert east["Congwong Bay"]["kind"] == "botany"
