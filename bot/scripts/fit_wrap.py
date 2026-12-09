"""Fit how much swell reaches each lifeguard beach (Beach.seen, R-S10) to Randwick's lifeguard reports.

The bot logs each morning's lifeguard wave height next to its own modelled height (lifeguard_log), and the Sydney
buoy next to the offshore model every 3 hours (buoy_log), both in the scores file. The modelled height is put onto
the buoy's scale first (the buoy over the model at that slot), then:

    residual = log(reported / modelled on the buoy's scale) - the mean over every beach and day

The mean is the lifeguards' own way of reporting (a breaking face, the bigger sets: about 1.4x the buoy's Hs at
Maroubra) and stays out of it: only how each beach differs from the rest is fitted. Each beach gets a factor at the
NE, E, SE and S anchors from the days whose model swell came from near that bearing (weights fading to nothing 45°
away), pulled toward 1 when there are few days (n / (n + 3)). Reports come in half-metre steps and the model's in
tenths, so a day's residual is clipped to 2.5x either way.

  CLOUDSDK_ACTIVE_CONFIG_NAME=beach gcloud storage cat gs://beach-bot-513422-scores-syd/scores-eastern.json \
    | gunzip > /tmp/scores-eastern.json
  uv run python scripts/fit_wrap.py /tmp/scores-eastern.json

Prints each beach's factors to paste into beaches.py as seen={...}.
"""

import json
import math
import sys
from collections import defaultdict

from beach_bot.config import BUOY_ANCHOR

SECTORS = (("NE", 45), ("E", 90), ("SE", 135), ("S", 180))
REACH = 45  # degrees: a day counts toward an anchor this far either side
PRIOR_DAYS = 3  # shrink toward 1 as if there were this many days at 1
CLIP = math.log(2.5)


def main(path):
    data = json.load(open(path))
    buoy = [r for r in data["buoy_log"] if r["buoy"] == BUOY_ANCHOR and r.get("model_hs")]
    buoy.sort(key=lambda r: r["time"])

    def slot(date, time):
        t = f"{date}T{time}"
        before = [r for r in buoy if r["time"] <= t]
        return before[-1] if before and before[-1]["time"][:10] == date else None

    rows = []
    for x in data["lifeguard_log"]:
        if not x.get("reported_m") or not x.get("modelled_m") or x["modelled_m"] < 0.2:
            continue  # a model 0.1 is rounding, not a height
        b = slot(x["date"], x["time"])
        if b is None:
            continue  # no buoy that morning: no direction or scale to put it against
        r = math.log(x["reported_m"] / (x["modelled_m"] * b["hs"] / b["model_hs"]))
        rows.append((x["id"], b["model_deg"], r))
    c = sum(r for _, _, r in rows) / len(rows)
    print(f"{len(rows)} reports; lifeguards report {math.exp(c):.2f}x the buoy-scaled model on average")

    by = defaultdict(list)
    for spot, deg, r in rows:
        by[spot].append((deg, max(-CLIP, min(CLIP, r - c))))
    for spot, days in sorted(by.items()):
        out = {}
        for name, anchor in SECTORS:
            w = [(max(0.0, 1 - abs((deg - anchor + 180) % 360 - 180) / REACH), r) for deg, r in days]
            n = sum(a for a, _ in w)
            mean = sum(a * r for a, r in w) / n if n else 0.0
            out[name] = round(math.exp(mean * n / (n + PRIOR_DAYS)), 2)
        print(f"{spot} ({len(days)} days): seen={out}")


if __name__ == "__main__":
    main(sys.argv[1])
