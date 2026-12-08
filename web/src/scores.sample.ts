// Written by bot/tests/test_run.py from a real export (trimmed): type-checked against Scores, never loaded
import type { Scores } from "./types";

export const sample: Scores = {
 "schema": 1,
 "region": {
  "id": "eastern",
  "name": "Eastern suburbs",
  "key": "beach"
 },
 "generated_at": "2026-11-02T11:30+11:00",
 "thresholds": {
  "post": 80,
  "fire": 100,
  "surf": 80
 },
 "favourite": {
  "id": "swim-clovelly",
  "tolerance": 5
 },
 "spots": [
  {
   "id": "swim-bondi-north-end",
   "name": "Bondi (north end)",
   "kind": "swim",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Bondi",
   "lat": -33.8905,
   "lon": 151.2805
  },
  {
   "id": "swim-tamarama",
   "name": "Tamarama",
   "kind": "swim",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Tamarama",
   "lat": -33.9007,
   "lon": 151.2709
  },
  {
   "id": "swim-bronte",
   "name": "Bronte",
   "kind": "swim",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Bronte",
   "lat": -33.9031,
   "lon": 151.2688
  },
  {
   "id": "harbour-shark-beach",
   "name": "Shark Beach",
   "kind": "harbour",
   "snorkel": true,
   "women_only": false,
   "unpatrolled": true,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Shark Beach",
   "lat": -33.8502,
   "lon": 151.2675
  },
  {
   "id": "harbour-camp-cove",
   "name": "Camp Cove",
   "kind": "harbour",
   "snorkel": true,
   "women_only": false,
   "unpatrolled": false,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Camp Cove",
   "lat": -33.8398,
   "lon": 151.2789
  },
  {
   "id": "harbour-parsley-bay",
   "name": "Parsley Bay",
   "kind": "harbour",
   "snorkel": true,
   "women_only": false,
   "unpatrolled": true,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Parsley Bay",
   "lat": -33.8515,
   "lon": 151.2775
  },
  {
   "id": "botany-congwong-bay",
   "name": "Congwong Bay",
   "kind": "botany",
   "snorkel": true,
   "women_only": false,
   "unpatrolled": true,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Congwong Bay",
   "lat": -33.989,
   "lon": 151.2348
  },
  {
   "id": "botany-frenchmans-bay",
   "name": "Frenchmans Bay",
   "kind": "botany",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": true,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Frenchmans Bay",
   "lat": -33.9874,
   "lon": 151.2315
  },
  {
   "id": "botany-yarra-bay",
   "name": "Yarra Bay",
   "kind": "botany",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": true,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Yarra Bay",
   "lat": -33.9781,
   "lon": 151.2285
  },
  {
   "id": "surf-bondi-south-end",
   "name": "Bondi (south end)",
   "kind": "surf",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": "all",
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Bondi",
   "lat": -33.8932,
   "lon": 151.2772
  },
  {
   "id": "surf-maroubra",
   "name": "Maroubra",
   "kind": "surf",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": "all",
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Maroubra",
   "lat": -33.948,
   "lon": 151.2665
  },
  {
   "id": "surf-bronte",
   "name": "Bronte",
   "kind": "surf",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": "all",
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Bronte",
   "lat": -33.9045,
   "lon": 151.277
  },
  {
   "id": "pool-bondi-icebergs",
   "name": "Bondi Icebergs",
   "kind": "pool",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Bondi",
   "lat": -33.8953,
   "lon": 151.2744
  },
  {
   "id": "pool-bronte-baths",
   "name": "Bronte Baths",
   "kind": "pool",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Bronte",
   "lat": -33.9052,
   "lon": 151.2693
  },
  {
   "id": "pool-giles-baths",
   "name": "Giles Baths",
   "kind": "pool",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": null,
   "watch_from": null,
   "checked": true,
   "entry": null,
   "seabed": null,
   "area": "Coogee",
   "lat": -33.9202,
   "lon": 151.2606
  },
  {
   "id": "spear-north-bondi",
   "name": "North Bondi",
   "kind": "spear",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": "all",
   "watch_from": null,
   "checked": true,
   "entry": "In at the boat ramp, not the beach",
   "seabed": {
    "range_m": [
     4,
     10
    ],
    "reef": 0.38,
    "steep": 0.38
   },
   "area": "North Bondi",
   "lat": -33.89363,
   "lon": 151.28252
  },
  {
   "id": "spear-mackenzies-bay",
   "name": "Mackenzies Bay",
   "kind": "spear",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": "all",
   "watch_from": null,
   "checked": true,
   "entry": "Off Flat Rock, on the Mackenzies Point platform",
   "seabed": {
    "range_m": [
     3,
     11
    ],
    "reef": 0.49,
    "steep": 0.33
   },
   "area": "Mackenzies Bay",
   "lat": -33.89954,
   "lon": 151.2762
  },
  {
   "id": "spear-wedding-cake-island",
   "name": "Wedding Cake Island",
   "kind": "spear",
   "snorkel": false,
   "women_only": false,
   "unpatrolled": false,
   "level": "advanced",
   "watch_from": null,
   "checked": true,
   "entry": "About a 600m swim from Trenerry Reserve",
   "seabed": {
    "range_m": [
     2,
     13
    ],
    "reef": 0.99,
    "steep": 0.4
   },
   "area": "Wedding Cake Island",
   "lat": -33.9259,
   "lon": 151.26475
  }
 ],
 "sessions": [
  {
   "key": "beach20261102am",
   "hours": [
    "6am",
    "7am",
    "8am"
   ],
   "date": "2026-11-02",
   "label": "Mon AM",
   "start": "2026-11-02T05:54:00+11:00",
   "end": "2026-11-02T11:00:00+11:00",
   "started": true,
   "beachwatch": true,
   "posted": false,
   "in_event": false,
   "confidence": "high",
   "sun": {
    "rise": "5:54am",
    "set": "7:23pm"
   },
   "tides": [
    {
     "kind": "high",
     "time": "3am"
    },
    {
     "kind": "low",
     "time": "8am"
    },
    {
     "kind": "high",
     "time": "3pm"
    }
   ],
   "fire": false,
   "surf": {
    "id": "surf-mackenzies",
    "name": "Mackenzies",
    "score": 44,
    "rating": 4,
    "window": [
     "6am",
     "8am"
    ],
    "posted": false,
    "in_event": false
   },
   "spear": {
    "id": "spear-mackenzies-bay",
    "name": "Mackenzies Bay",
    "score": 67,
    "rating": 6,
    "window": [
     "7am",
     "9am"
    ]
   },
   "lead": {
    "id": "swim-clovelly",
    "kind": "swim",
    "name": "Clovelly",
    "score": 75,
    "rating": 7,
    "window": [
     "9am",
     "11am"
    ]
   },
   "conditions": {
    "wind_kmh": 7,
    "wind_dir": "NE",
    "wind_deg": 56,
    "gust_kmh": 17,
    "wind_desc": "light",
    "swell_m": 0.9,
    "swell_dir": "SSE",
    "swell_deg": 156,
    "period_s": 7,
    "air_c": 21,
    "water_c": 19.7,
    "water_measured": false,
    "rain_pct": 25,
    "uv": 5,
    "cloud_pct": 44,
    "trains": [
     {
      "kind": "swell",
      "m": 0.7,
      "dir": "SSE",
      "deg": 156,
      "s": 7
     }
    ]
   },
   "report": {
    "Wind": 9,
    "Calm water": 10,
    "Weather": 5,
    "Water quality": 10
   },
   "coast": {
    "Wind": 9,
    "Calm water": 9,
    "Weather": 5,
    "Water quality": 10
   },
   "reports": {
    "swim-bondi-north-end": {
     "Wind": 9,
     "Calm water": 7,
     "Weather": 5,
     "Water quality": 10
    },
    "swim-tamarama": {
     "Wind": 9,
     "Calm water": 7,
     "Weather": 5,
     "Water quality": 10
    },
    "swim-bronte": {
     "Wind": 9,
     "Calm water": 8,
     "Weather": 5,
     "Water quality": 10
    },
    "harbour-shark-beach": {
     "Wind": 9,
     "Calm water": 10,
     "Weather": 5,
     "Water quality": 10
    },
    "harbour-camp-cove": {
     "Wind": 9,
     "Calm water": 10,
     "Weather": 5,
     "Water quality": 10
    },
    "harbour-parsley-bay": {
     "Wind": 9,
     "Calm water": 10,
     "Weather": 5,
     "Water quality": 10
    },
    "botany-congwong-bay": {
     "Wind": 9,
     "Calm water": 10,
     "Weather": 5,
     "Water quality": 10
    },
    "botany-frenchmans-bay": {
     "Wind": 10,
     "Calm water": 10,
     "Weather": 5,
     "Water quality": 10
    },
    "botany-yarra-bay": {
     "Wind": 10,
     "Calm water": 10,
     "Weather": 5,
     "Water quality": 8
    },
    "surf-bondi-south-end": {
     "Wind": 6,
     "Wave size": 5,
     "Wave quality": 1,
     "Weather": 1,
     "Water quality": 10
    },
    "surf-maroubra": {
     "Wind": 3,
     "Wave size": 2,
     "Wave quality": 1,
     "Weather": 1,
     "Water quality": 10
    },
    "surf-bronte": {
     "Wind": 3,
     "Wave size": 2,
     "Wave quality": 1,
     "Weather": 1,
     "Water quality": 10
    },
    "pool-bondi-icebergs": {
     "Wind": 9,
     "Calm in the pool": 10,
     "Weather": 5,
     "Water quality": 10
    },
    "pool-bronte-baths": {
     "Wind": 9,
     "Calm in the pool": 10,
     "Weather": 5,
     "Water quality": 10
    },
    "pool-giles-baths": {
     "Wind": 9,
     "Calm in the pool": 10,
     "Tide": 9,
     "Weather": 5,
     "Water quality": 10
    },
    "spear-north-bondi": {
     "Visibility": 6,
     "Surge": 9,
     "Wind": 10,
     "Tide": 7,
     "Light": 9,
     "Water temp": 8
    },
    "spear-mackenzies-bay": {
     "Visibility": 6,
     "Surge": 10,
     "Wind": 10,
     "Tide": 7,
     "Light": 9,
     "Water temp": 8
    },
    "spear-wedding-cake-island": {
     "Visibility": 6,
     "Surge": 10,
     "Wind": 10,
     "Tide": 7,
     "Light": 9,
     "Water temp": 8
    }
   },
   "ruled_out": {},
   "scores": [
    {
     "id": "swim-clovelly",
     "score": 75,
     "rating": 7,
     "window": [
      "9am",
      "11am"
     ],
     "notes": [
      "cold water",
      "good snorkelling",
      "low tide"
     ],
     "hourly": [
      72,
      72,
      73
     ],
     "here": {
      "wind_kmh": 8,
      "wind_dir": "NE",
      "wind_kind": "cross, sheltered",
      "waves_m": 0.3
     }
    },
    {
     "id": "swim-gordons-bay",
     "score": 75,
     "rating": 7,
     "window": [
      "9am",
      "11am"
     ],
     "notes": [
      "cold water",
      "good snorkelling"
     ],
     "hourly": [
      71,
      71,
      73
     ],
     "here": {
      "wind_kmh": 8,
      "wind_dir": "NE",
      "wind_kind": "onshore, sheltered",
      "waves_m": 0.3
     }
    },
    {
     "id": "swim-coogee",
     "score": 75,
     "rating": 7,
     "window": [
      "9am",
      "11am"
     ],
     "notes": [
      "cold water"
     ],
     "hourly": [
      71,
      71,
      73
     ],
     "here": {
      "wind_kmh": 8,
      "wind_dir": "NE",
      "wind_kind": "onshore",
      "waves_m": 0.3
     }
    }
   ],
   "frozen": true
  },
  {
   "key": "beach20261102md",
   "hours": [
    "11am",
    "12pm",
    "1pm"
   ],
   "date": "2026-11-02",
   "label": "Mon Midday",
   "start": "2026-11-02T11:00:00+11:00",
   "end": "2026-11-02T14:00:00+11:00",
   "started": true,
   "beachwatch": true,
   "posted": false,
   "in_event": false,
   "confidence": "high",
   "sun": {
    "rise": "5:54am",
    "set": "7:23pm"
   },
   "tides": [
    {
     "kind": "high",
     "time": "3am"
    },
    {
     "kind": "low",
     "time": "8am"
    },
    {
     "kind": "high",
     "time": "3pm"
    }
   ],
   "fire": false,
   "surf": {
    "id": "surf-bondi-south-end",
    "name": "Bondi (south end)",
    "score": 33,
    "rating": 3,
    "window": [
     "12pm",
     "2pm"
    ],
    "posted": false,
    "in_event": false
   },
   "spear": {
    "id": "spear-little-bay",
    "name": "Little Bay",
    "score": 63,
    "rating": 6,
    "window": [
     "11am",
     "1pm"
    ]
   },
   "lead": {
    "id": "swim-clovelly",
    "kind": "swim",
    "name": "Clovelly",
    "score": 68,
    "rating": 6,
    "window": [
     "11am",
     "1pm"
    ]
   },
   "conditions": {
    "wind_kmh": 15,
    "wind_dir": "ENE",
    "wind_deg": 67,
    "gust_kmh": 32,
    "wind_desc": "moderate",
    "swell_m": 0.8,
    "swell_dir": "SSE",
    "swell_deg": 157,
    "period_s": 7,
    "air_c": 21,
    "water_c": 19.8,
    "water_measured": false,
    "rain_pct": 36,
    "uv": 8,
    "cloud_pct": 18,
    "trains": [
     {
      "kind": "swell",
      "m": 0.6,
      "dir": "SSE",
      "deg": 157,
      "s": 7
     }
    ]
   },
   "report": {
    "Wind": 9,
    "Calm water": 10,
    "Weather": 4,
    "Water quality": 10
   },
   "coast": {
    "Wind": 7,
    "Calm water": 9,
    "Weather": 4,
    "Water quality": 10
   },
   "reports": {
    "swim-bondi-north-end": {
     "Wind": 9,
     "Calm water": 7,
     "Weather": 4,
     "Water quality": 10
    },
    "swim-tamarama": {
     "Wind": 7,
     "Calm water": 8,
     "Weather": 4,
     "Water quality": 10
    },
    "swim-bronte": {
     "Wind": 6,
     "Calm water": 8,
     "Weather": 4,
     "Water quality": 10
    },
    "harbour-shark-beach": {
     "Wind": 7,
     "Calm water": 10,
     "Weather": 4,
     "Water quality": 10
    },
    "harbour-camp-cove": {
     "Wind": 7,
     "Calm water": 10,
     "Weather": 4,
     "Water quality": 10
    },
    "harbour-parsley-bay": {
     "Wind": 7,
     "Calm water": 10,
     "Weather": 4,
     "Water quality": 10
    },
    "botany-congwong-bay": {
     "Wind": 8,
     "Calm water": 10,
     "Weather": 4,
     "Water quality": 10
    },
    "botany-frenchmans-bay": {
     "Wind": 9,
     "Calm water": 10,
     "Weather": 4,
     "Water quality": 10
    },
    "botany-yarra-bay": {
     "Wind": 9,
     "Calm water": 10,
     "Weather": 4,
     "Water quality": 8
    },
    "surf-bondi-south-end": {
     "Wind": 2,
     "Wave size": 5,
     "Wave quality": 2,
     "Weather": 1,
     "Water quality": 10
    },
    "surf-maroubra": {
     "Wind": 1,
     "Wave size": 2,
     "Wave quality": 1,
     "Weather": 1,
     "Water quality": 10
    },
    "surf-bronte": {
     "Wind": 1,
     "Wave size": 2,
     "Wave quality": 1,
     "Weather": 1,
     "Water quality": 10
    },
    "pool-bondi-icebergs": {
     "Wind": 8,
     "Calm in the pool": 10,
     "Weather": 4,
     "Water quality": 10
    },
    "pool-bronte-baths": {
     "Wind": 8,
     "Calm in the pool": 10,
     "Weather": 4,
     "Water quality": 10
    },
    "pool-giles-baths": {
     "Wind": 8,
     "Calm in the pool": 10,
     "Tide": 10,
     "Weather": 4,
     "Water quality": 10
    },
    "spear-north-bondi": {
     "Visibility": 6,
     "Surge": 9,
     "Wind": 7,
     "Tide": 7,
     "Light": 10,
     "Water temp": 8
    },
    "spear-mackenzies-bay": {
     "Visibility": 6,
     "Surge": 10,
     "Wind": 5,
     "Tide": 7,
     "Light": 10,
     "Water temp": 8
    },
    "spear-wedding-cake-island": {
     "Visibility": 6,
     "Surge": 10,
     "Wind": 5,
     "Tide": 7,
     "Light": 10,
     "Water temp": 8
    }
   },
   "ruled_out": {},
   "scores": [
    {
     "id": "swim-clovelly",
     "score": 68,
     "rating": 6,
     "window": [
      "11am",
      "1pm"
     ],
     "notes": [
      "cold water",
      "good snorkelling"
     ],
     "hourly": [
      70,
      67,
      68
     ],
     "here": {
      "wind_kmh": 17,
      "wind_dir": "ENE",
      "wind_kind": "cross, sheltered",
      "waves_m": 0.3
     }
    },
    {
     "id": "swim-gordons-bay",
     "score": 68,
     "rating": 6,
     "window": [
      "11am",
      "1pm"
     ],
     "notes": [
      "cold water",
      "good snorkelling"
     ],
     "hourly": [
      70,
      67,
      68
     ],
     "here": {
      "wind_kmh": 17,
      "wind_dir": "ENE",
      "wind_kind": "onshore, sheltered",
      "waves_m": 0.3
     }
    },
    {
     "id": "botany-frenchmans-bay",
     "score": 68,
     "rating": 6,
     "window": [
      "11am",
      "1pm"
     ],
     "notes": [
      "cold water"
     ],
     "hourly": [
      70,
      68,
      69
     ],
     "here": {
      "wind_kmh": 17,
      "wind_dir": "ENE",
      "wind_kind": "offshore",
      "waves_m": 0.0
     }
    }
   ],
   "frozen": true
  }
 ],
 "lifeguards": {},
 "buoys": [],
 "buoy_log": [],
 "swell_hours": {
  "start": "2026-11-02T00:00",
  "swell": [
   [
    0.78,
    157,
    6.1
   ],
   [
    0.78,
    157,
    6.8
   ],
   [
    0.78,
    156,
    7.2
   ]
  ],
  "swell2": [
   null,
   null,
   null
  ],
  "chop": [
   null,
   null,
   null
  ],
  "tide": [
   0.07,
   0.26,
   0.38
  ],
  "breaks": {
   "surf-bondi-south-end": [
    0.7,
    0.7,
    0.7
   ],
   "surf-maroubra": [
    0.4,
    0.5,
    0.5
   ],
   "surf-bronte": [
    0.5,
    0.5,
    0.6
   ]
  }
 },
 "calendar_doubted": [],
 "lifeguard_log": []
};
