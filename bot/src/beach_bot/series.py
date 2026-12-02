"""Look-backs over the hourly forecast: rain days, the models' rain vote, and Context (rain history, persistent
winds, warmth, tides) for the scorer."""

from collections import defaultdict
from datetime import datetime, timedelta
from statistics import mean

from .config import COOL_CHANGE, FORECAST_RAIN_VOTES, WARMTH_AHEAD_TO, WARMTH_DISCOUNT, WARMTH_LAND_MIN_SEA


def rain_day(t):
    """The 9am-to-9am day an hour's rain counts to (BOM's rain day). Open-Meteo labels an hour by when it ends, so
    10:00 Fri (9-10am) to 09:00 Sat (8-9am) is Saturday's."""
    d = datetime.fromisoformat(t)
    return (d.date() if d.hour <= 9 else d.date() + timedelta(days=1)).isoformat()


def consensus_rain(models):
    """Rain still to come, hour by hour, from several models' forecasts ({model: {hour: mm}}) (R-RF1). Each rain
    day's total is the FORECAST_RAIN_VOTES-th wettest model's, spread over the hours the way the models' average
    has it: models agree on how much far better than on which hour. A model missing a day sits it out; a day with
    fewer models than votes takes the driest."""
    days = defaultdict(lambda: defaultdict(float))  # day -> model -> mm
    shape = defaultdict(list)  # hour -> each model's mm
    for m, series in models.items():
        for t, v in series.items():
            days[rain_day(t)][m] += v
            shape[t].append(v)
    total = {}
    for d, per_model in days.items():
        wettest = sorted(per_model.values(), reverse=True)
        total[d] = wettest[min(FORECAST_RAIN_VOTES, len(wettest)) - 1]
    avg = {t: mean(vs) for t, vs in shape.items()}
    day_avg = defaultdict(float)
    for t, v in avg.items():
        day_avg[rain_day(t)] += v
    return {
        t: (total[rain_day(t)] * v / day_avg[rain_day(t)] if day_avg[rain_day(t)] > 0 else 0.0) for t, v in avg.items()
    }


class Context:
    """Rolling look-backs over the hourly series (rain history, persistent winds)."""

    def __init__(self, hours):
        self.times = sorted(hours)
        self.hours = hours
        self.index = {t: i for i, t in enumerate(self.times)}

    def _window(self, t, h_from, h_to):
        i = self.index[t]
        return [self.hours[self.times[j]] for j in range(max(0, i - h_to), max(0, i - h_from))]

    def warmth(self, t):
        """Air temperature to score this hour's warmth on: where the day's heading (see WARMTH_DISCOUNT).
        The hour itself is the land/sea blend; where the day's heading is the land cell's headline high, since
        the sea cell drags the blend 4-5° under it on sea-breeze days (7 Nov 2026: land 28°, Observatory Hill
        29°, blend 24°). Falls back to the blend when there's no land series."""
        now = self.hours[t]["temperature_2m"]
        day, hr = t[:10], int(t[11:13])
        sst = self.hours[t].get("sea_surface_temperature")
        land = sst is None or sst >= WARMTH_LAND_MIN_SEA  # cold water: a hot day on land doesn't make the swim
        temps = {}
        for k in range(24):
            h = self.hours.get(f"{day}T{k:02d}:00") or {}
            v = h.get("temperature_2m_land") if land else None
            v = h.get("temperature_2m") if v is None else v
            if v is not None:
                temps[k] = v
        here = temps.get(hr, now)  # this hour on the same series, for spotting a change
        if hr < 12:  # morning: the warmth still to come, up to early afternoon
            ahead = max([now] + [v for k, v in temps.items() if hr <= k <= WARMTH_AHEAD_TO])
        else:  # afternoon and evening: the afternoon's warmth, unless a change has since come through
            peak = max([here] + [v for k, v in temps.items() if 12 <= k <= hr])
            ahead = now if peak - here >= COOL_CHANGE else peak
        return max(now, ahead - WARMTH_DISCOUNT)

    def rain(self, t, h_from, h_to):
        return sum((h.get("precipitation") or 0) for h in self._window(t, h_from, h_to))

    def mean_wind(self, t, hours_back):
        w = self._window(t, 0, hours_back)
        speeds = [h["wind_speed_10m"] for h in w]
        dirs = [h["wind_direction_10m"] for h in w]
        return (mean(speeds) if speeds else 0), dirs

    def ne_days(self, t):
        """Days out of the last 4 with mean NE wind >= 15 km/h (R-T1)."""
        count = 0
        for d in range(4):
            w = self._window(t, d * 24, (d + 1) * 24)
            if not w:
                continue
            ne = [h for h in w if 20 <= h["wind_direction_10m"] <= 70]
            if len(ne) >= len(w) / 2 and mean(h["wind_speed_10m"] for h in w) >= 15:
                count += 1
        return count

    def tide_times(self, day):
        """High and low tides on a day: [("high", "2026-11-04T17:00"), ...] (to the hour)."""
        self.tide(self.times[len(self.times) // 2])  # builds self._tides
        return [(kind, self.times[i]) for i, kind in self._tides if self.times[i].startswith(day)]

    def tide(self, t):
        """(hours to the nearest high tide, hours to the nearest low tide) from `sea_level_height_msl`.
        Positive = still to come. None when there's no tide data around this hour."""
        if not hasattr(self, "_tides"):
            levels = [self.hours[k].get("sea_level_height_msl") for k in self.times]
            self._tides = []
            for i in range(2, len(levels) - 2):
                win = levels[i - 2 : i + 3]
                if None in win:
                    continue
                if levels[i] == max(win) and levels[i] > levels[i + 1]:
                    self._tides.append((i, "high"))
                elif levels[i] == min(win) and levels[i] < levels[i + 1]:
                    self._tides.append((i, "low"))
        i = self.index[t]
        nearest = {}
        for j, kind in self._tides:
            if abs(j - i) <= 8 and (kind not in nearest or abs(j - i) < abs(nearest[kind])):
                nearest[kind] = j - i
        if "high" not in nearest or "low" not in nearest:
            return None
        return nearest["high"], nearest["low"]
