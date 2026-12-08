// Shape of scores-<region>.json, written by the bot (bot/src/beach_bot/export.py) on every run. scores.sample.ts
// (a real export, written by bot/tests/test_run.py) is type-checked against it, so a field the bot adds has to be
// added here too. Changing the shape: see SCHEMA in bot/src/beach_bot/config.py.

// The sheltered waters: beaches there get no ocean swell and never lead a session, and each has its own tick
export type Water = "harbour" | "pittwater" | "botany" | "lagoon";
export type SpotKind = "swim" | Water | "pool" | "surf" | "spear";

export interface Spot {
  id: string;
  name: string;
  kind: SpotKind;
  snorkel?: boolean;
  women_only?: boolean;
  /** No lifeguards, per Beachwatch: a label, it can still lead */
  unpatrolled?: boolean;
  level?: "all" | "intermediate" | "advanced" | "expert" | "pro" | null; // surf breaks and spear spots: who it's for
  /** Big-wave spots: a public place to watch from */
  watch_from?: string | null;
  /** False: set up from the guides, not yet checked against real days */
  checked?: boolean;
  /** Spearfishing spots: how to get in */
  entry?: string | null;
  /** Spearfishing spots: the bottom round the pin, from the NSW seabed survey */
  seabed?: { range_m: [number, number]; reef?: number | null; steep?: number | null } | null;
  /** The place it belongs to, e.g. Coogee for the beach, its surf break and its pools */
  area?: string;
  lat: number;
  lon: number;
}

export interface SpotScore {
  id: string;
  score: number;
  rating: number;
  window: [string, string] | null;
  notes: string[];
  /** Every hour of the session, for the hour-by-hour strip: the score, or null when ruled out */
  hourly?: (number | null)[];
  /** Why an hour was ruled out or stormy, by its index in hourly */
  why?: Record<string, string>;
  /** What rules out the rest of the session after the best hours, e.g. "⚡ storms from 4pm" */
  later?: string;
  /** Conditions at this spot over its best window, not out at sea: waves at its sand or break (none for pools),
   * and which way the wind blows there ("offshore", "cross", "onshore", "light", maybe ", sheltered") */
  here?: {
    waves_m?: number;
    wind_kmh: number;
    wind_dir: string;
    wind_kind: string;
    /** Spearfishing: predicted visibility (m) and how far the water surges on the bottom (m) */
    vis_m?: number;
    surge_m?: number;
    /** Surf breaks: each swell train as it arrives at the break, biggest first */
    trains?: { kind: "swell" | "swell2" | "chop"; m: number; dir: string; deg: number; s: number }[];
  };
}

export interface Session {
  key: string;
  /** The start of each hour in the session ("2pm"), matching each spot's hourly */
  hours?: string[];
  date: string;
  label: string;
  start: string;
  end: string;
  started: boolean;
  /** Called once it started and kept as it stood until the week is out */
  frozen?: boolean;
  /** Called with Beachwatch's forecast for the day (the bot re-calls a frozen session once it arrives) */
  beachwatch?: boolean;
  /** Worth it on the site: 8/10 or better */
  posted: boolean;
  /** In the shared calendar's event for the day: 9/10 or better (or still above 8 once in) */
  in_event?: boolean;
  fire: boolean;
  /** "low" past a couple of days out: a guide, not something the calendar posts */
  confidence?: "high" | "low";
  tides?: { kind: "high" | "low"; time: string }[];
  sun?: { rise: string; set: string } | null;
  /** Surf's own call: the best break on the surf scale, and whether it's in the day's surf event */
  surf?: SurfCall | null;
  /** Spearfishing's own call: the best spot for everyone (no advanced or unchecked spots) */
  spear?: SpearCall | null;
  lead: { id: string | null; kind: SpotKind; name: string | null; score: number; rating: number; window: [string, string] | null };
  conditions: {
    wind_kmh: number;
    wind_dir: string;
    wind_deg?: number;
    gust_kmh: number;
    wind_desc: string;
    swell_m: number;
    swell_dir: string;
    /** Where the swell comes from, in degrees, for the map's swell layer */
    swell_deg: number;
    /** Every wave train at the middle of the best hours, for surf mode: main swell, second swell, wind chop */
    trains?: { kind: "swell" | "swell2" | "chop"; m: number; dir: string; deg: number; s: number }[];
    period_s: number;
    air_c: number;
    water_c: number | null;
    /** Today's lifeguard reports (the middle reading), not the marine model */
    water_measured?: boolean;
    rain_pct: number;
    uv: number;
    cloud_pct?: number; // the sky as the sun sees it: high thin cloud counts for little (R-WX2)
  };
  report: Record<string, number>;
  /** The typical beach: the median of each row across every beach */
  coast?: Record<string, number>;
  /** Conditions at each spot, by spot id */
  reports?: Record<string, Record<string, number>>;
  /** Spots that are a no-go all session, and why (e.g. "waves over the walls") */
  ruled_out?: Record<string, string>;
  scores: SpotScore[];
}

export interface SurfCall {
  id: string;
  name: string;
  score: number;
  rating: number;
  window: [string, string] | null;
  /** Pumping: 8/10 or better on the surf scale */
  posted: boolean;
  in_event: boolean;
}

export interface SpearCall {
  id: string;
  name: string;
  score: number;
  rating: number;
  window: [string, string] | null;
}

/** A lifeguard's morning report for a beach (Randwick's patrolled beaches), as the feed has it */
export interface LifeguardReport {
  time: string;
  summary: string | null;
  status: string | null;
  closed: boolean;
  water_c: number | null;
  waves: string | null;
  rips: string | null;
  bluebottles: string | null;
  description: string | null;
  /** Wave height as a number, the largest the report gives */
  waves_m?: number | null;
  /** Bluebottles, as the scorer reads them: none, seen, or not said */
  stingers?: "none" | "seen" | null;
  /** What the swell model and the sea temperature model had for that beach at that hour */
  modelled_m?: number | null;
  modelled_water_c?: number | null;
}

export interface Scores {
  /** The shape's version: the site asks for a reload when it's newer than SCHEMA in main.ts */
  schema?: number;
  region?: { id: string; name: string; key: string };
  generated_at: string;
  thresholds: { post: number; fire: number; surf?: number };
  favourite?: { id: string; tolerance: number };
  spots: Spot[];
  sessions: Session[];
  /** This morning's lifeguard reports, by spot id */
  lifeguards?: Record<string, LifeguardReport>;
  /** The latest reading from each wave buoy, the region's own first */
  buoys?: Buoy[];
  /** Every forecast hour, for surf mode's swell chart */
  swell_hours?: SwellHours | null;
  /** The bot's own memory, carried from run to run; the site doesn't read these */
  buoy_log?: unknown[];
  lifeguard_log?: unknown[];
  calendar_doubted?: string[];
}

/** Hour i is `start` (Sydney local) plus i hours. Each train is [height m, from deg, period s], or null */
export interface SwellHours {
  start: string;
  swell: ([number, number, number] | null)[];
  swell2: ([number, number, number] | null)[];
  chop: ([number, number, number] | null)[];
  tide: (number | null)[];
  /** The wave height at each surf break (m), by spot id */
  breaks?: Record<string, number[]>;
}

/** A wave buoy's latest reading (measured, not forecast), with the model's offshore figures for that hour */
export interface Buoy {
  name: string;
  time: string;
  hs_m: number;
  period_s: number | null;
  deg: number | null;
  dir: string | null;
  modelled_m: number | null;
  modelled_period_s: number | null;
}
