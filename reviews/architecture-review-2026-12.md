# Beach Bot architecture review, December 2026

Read-only review of the repo at `0035bc7`. The fetch-retry changes were uncommitted when the review started and were committed as `0035bc7` during it; the code reviewed is the same. Checked by reading the code, running `uv run pytest -q` (109 pass, 6.6 s) and `npx tsc --noEmit` (clean). Not checked: the site in a browser, gzipped bundle sizes, and every rule in the knowledge files (I sampled them).

## Verdict

The project is in better shape than a few weeks of heavy iteration usually leaves. The domain logic (scoring, swell, spearfishing, calendar sync) is clear, well commented and well tested in the style you want: real pipeline, fakes only at the network edge. There is almost no dead code. The weak spots are at the seams, not in the rules. The hourly run has three small failure paths that can lose data or skip a region. The bot-to-site contract has no version and no guard. Bot state rides inside the public scores file. A few modules (`forecast.py`, `export.py`, `sessions.py`, `main.ts`) have each picked up three or four jobs. And the setup docs describe a bot from a month ago. None of this needs a rewrite. About a day of safety fixes and doc sweeping is worth doing now. The structural tidy is worth doing after that, in independent chunks, with the tests as the net.

## The architecture as it is

```
Cloud Scheduler (:15 hourly) -> Cloud Run job: beach-bot --sync
  cli.run_region, once per region (eastern, northern), in sequence:
    forecast.load_data      Open-Meteo weather (land + sea cell blend) and marine,
                            multi-model rain, BOM gauges (FTP), Beachwatch,
                            Randwick lifeguards, council statuses, AODN buoys
                            -> hours: {"2026-12-02T07:00": {field: value}}, sun, Reports
    forecast.Context        look-backs over hours (rain, wind, warmth, tides)
    sessions.build_sessions three sessions a day, this week and next
    sessions.score_session  scoring.py (swim, pool, surf) + spear.py, via swell.py
                            -> best 2-hour window per spot, notes, ruled-out reasons
    export.load_previous    last scores JSON from the bucket (the bot's only memory)
    calendar.sync           Google Calendar, next 3 days, 9/10+, two-run grace
    export.export_scores    the JSON for the site
    export.keep_this_week   freezes started sessions, carries the logs forward
    export.upload_scores    gzipped, public bucket, 5-minute cache

GitHub Pages: web/ (Vite + TS)
  index.html preloads scores-<region>.json
  main.ts     all state and rendering (week, hero, cards, pins)
  map.ts      Leaflet + PMTiles, lazy chunk; wind.ts, swell.ts canvas layers
  clovelly.ts, clovelly3d.ts   lazy chunks (three.js only on demand)
```

Data shapes: `hours` is a dict of dicts keyed by a naive Sydney-local hour string, mutated in place by four functions in `load_data`. Spots are dataclasses in `beaches.py` and `spearspots.py`. A scored spot is a `(score, spot, notes)` tuple. `Reports` is a dict subclass (Beachwatch) with attributes (lifeguards, council, buoys), passed everywhere under the name `beachwatch`.

## Findings

Ranked by value against effort within each group. Effort: S is under an hour or two, M is half a day to a day, L is more.

### Worth doing now

**1. A transient bucket error wipes the bot's memory. (High value, S)**
`export.load_previous` catches every exception and returns `None` (`bot/src/beach_bot/export.py:479-489`). `cli.run_region` then builds from nothing and uploads over the top (`bot/src/beach_bot/cli.py:67-73`, `85-90`). One failed download loses this week's frozen calls, 120 days of `lifeguard_log`, 30 days of `buoy_log` and the calendar's `calendar_doubted` grace, for good. Fix: return `None` only for "not found"; let anything else raise, so the run fails, Cloud Run retries, and the site keeps the last good file.

**2. A run with no near-term sessions crashes before upload. (Medium, S)**
`calendar.sync` returns a plain `set()` when there are no sessions (`bot/src/beach_bot/calendar.py:156-158`), but the caller reads `posted.doubted` (`bot/src/beach_bot/cli.py:83-84`). That is an `AttributeError`. It happens when the marine model has no wave height for the next three days, because `cli.py:40-44` drops those sessions. Fix: return `Posted()`.

**3. One region failing stops the other. (Medium, S)**
`cli.main` loops regions with no isolation (`bot/src/beach_bot/cli.py:25-29`). If the eastern fetch raises, the northern beaches get no update either. Fix: catch per region, carry on, exit non-zero at the end.
Related: Beachwatch's whole-state GeoJSON, the BOM bundle and the Randwick feed are fetched once per region (`bot/src/beach_bot/forecast.py:129`, `136`, `467`); only the buoys are cached per run (`forecast.py:249-282`). The northern region has no Randwick beaches, so its lifeguard fetch is wasted. Cache all three the way `_BUOYS` is.

**4. The site trusts whatever JSON arrives. (High, S to M)**
There is no schema version in the file (`export.py:201-219`) and no check on load (`web/src/main.ts:319-327`, `362-370`). How a change breaks it today:
- The bot and site deploy separately: `deploy.sh` by hand, the site on push. Whichever goes first runs against the other's old shape.
- Frozen sessions keep their old shape until Sunday (`export.py:449-450`). So a renamed or removed session field breaks the site for up to a week even after both are deployed. That is why `types.ts` marks most fields optional.
- On first load a bad shape throws in `render()`, outside the `try` (`main.ts:326-327`): blank page. On refresh it throws inside the `try` and is swallowed (`main.ts:364-373`): half-updated page, no message.

Fix: add `"schema": <int>` to the export; the site checks it and shows "reload for the new version" if it is newer than it knows. Write down the rule that falls out of the freeze: additive changes are free, and a removed field must stay readable for seven days. Then add one contract test. One cheap way, not tried here: a pytest exports the saved real forecast (`bot/tests/fixtures/forecast-2026-11-02.json`) to `web/src/scores.sample.ts` as `const sample: Scores = {...}`, and fails if the file is stale. `tsc` in CI then flags any field the bot sends that `types.ts` does not know, and any type mismatch, with no new test framework.

`types.ts` already lags the export. Not in the types: `buoy_log`, `lifeguard_log`, `calendar_doubted`, `region.tiles` and `region.bounds`, a session's `beachwatch` and `frozen`, and a lifeguard report's `waves_m`, `stingers`, `modelled_m`, `modelled_water_c` (`web/src/types.ts:130-155` against `export.py:144`, `202-218`, `349-353`).

**5. SETUP.md describes last month's bot. (Medium, S)**
- "every hour from 4:15am to 9:15pm" (`SETUP.md:3`, also `deploy.sh:2`). The schedule is `15 * * * *`, round the clock (`deploy.sh:84`). README has it right.
- "every morning and evening session for the next 2 days", "best eastern suburbs beach": there are three sessions and two regions.
- "8/10 or better get an event", "stays until below 7/10", "9/10 or 10/10 gets a fire" (`SETUP.md:3`). Code: 9/10, 8/10, 10/10 (`config.py:11-13`).
- `CLOVELLY_TOLERANCE` (`SETUP.md:58`) is now `FAVOURITE_TOLERANCE`.
- `--json ../web/public/scores.json` (`SETUP.md:73`): `--json` takes a directory now (`cli.py:20`, `64-65`).
- No mention of `CALENDAR_ID_NORTH`.

Same sweep, same hour:
- `bot/src/beach_bot/__init__.py:1-13` and `bot/pyproject.toml:4` still say eastern suburbs only, key-file only.
- `web/vite.config.ts:6` raises the chunk warning to 1500 "for MapLibre"; the site uses Leaflet. Drop the override so Vite warns again.
- `web/src/map.ts:1` says one extract of the eastern suburbs.
- `bot/tests/test_calendar.py:103` is named "drops off below 7"; the bar is 8.
- `bot/src/beach_bot/backtest.py:116`, `122` count a fire at rating 9; `FIRE_THRESHOLD` is 100. Its `"surf"` kind (`backtest.py:20`) is never returned by `lead_kind`.

**6. A comment has swallowed code in two canvas layers. (Low, S)**
`web/src/swell.ts:53` and `web/src/wind.ts:38`: the `.trim() || "rgba(...)"` fallback sits inside the line comment, so it never runs. It is harmless today because `--swell` and `--wind` are always set (`web/src/style.css:15-16`), but the fallback is dead and the line misleads. Move the comment above.

**7. The orchestration has no test. (High, M)**
`bot/tests/test_cli.py` only imports the module. Findings 1 to 3 all live in `run_region`, the one function with no behaviour test. Other risky logic with no test:
- `fetch_weather`'s land and sea blend and vector-averaged wind direction (`forecast.py:63-96`).
- `Context.tide` and `tide_times` (`forecast.py:561-587`), which feed pool closures, pool tide points, surf and spearfishing.
- How `past_rain` and `gauge_rain` merge into `hours` (`forecast.py:392-427`, `461-482`). `consensus_rain` and `hourly_rain` are tested; the merge is not.
- `keep_this_week` across a Monday rollover with a real exported session, and with `previous=None`.
- Sessions on the two daylight-saving days.

One sociable test covers most of it: drive `run_region` with canned responses at the `requests.get` edge (as `test_fetching.py` does), the existing `FakeCalendar`, and an in-memory bucket. Run it twice an hour apart and assert on the uploaded JSON. That needs `load_data` to take `now` instead of calling `datetime.now(TZ)` six times (`forecast.py:130-149`), which is worth doing anyway: a run that straddles midnight currently mixes two "todays".

**8. Production installs unpinned dependencies. (Low to medium, S)**
`bot/Dockerfile:5` runs `pip install .`, which ignores `uv.lock`. CI tests the locked set (`.github/workflows/ci.yml:17`); the job runs whatever is newest on deploy day. Install from the lock in the image. Also have `deploy.sh` run `uv run pytest -q` first: it deploys the working tree, tested or not.

**9. Three ocean beaches have no swell window. (Unknown value, S to check)**
Mackenzies Bay, Turimetta and Fishermans Beach are on the ocean but missing from `swell_windows.json`, so `swell.exposure` quietly uses the hand-set prior through the branch labelled "harbour beaches" (`bot/src/beach_bot/swell.py:169-173`). The test that guards this only covers spearfishing spots (`bot/tests/test_spear.py:89-100`). Either this is deliberate (say so in the data) or the build script needs a rerun. Extend the test to every ocean beach and surf break either way.

### Worth doing later

**10. Bot state lives in the public scores file. (Medium, M)**
`lifeguard_log`, `buoy_log`, `calendar_doubted`, and the `frozen` and `beachwatch` flags are the bot's own memory (`export.py:413-476`, `cli.py:83-85`). The site reads none of them. They are small, so cost is not the issue. The issue is coupling: the contract carries private state, and finding 1 is dangerous because of it. Move them to a `state-<region>.json` next to the scores. Frozen sessions can stay in the scores file: the site shows them.

**11. `forecast.py` does three jobs. (Medium, M)**
It fetches and parses seven feeds, merges rain models, and holds `Context` (look-backs, the warmth rule, tide finding). `scoring.py` imports `Context` and `council_name` from it (`scoring.py:9`), so pure scoring depends on the module that imports `requests`. Split into feeds (HTTP and parsing) and series (`Context`, `consensus_rain`, `rain_day`). The parsers are already pure and tested, so this is mostly moving code.

**12. `Reports` is a dict in disguise, and five arguments travel together. (Medium, M)**
`Reports(dict)` (`forecast.py:180-190`) is called `beachwatch` in about twenty signatures, and code guards against it being a plain dict with `getattr(beachwatch, "lifeguards", {})` in five places (`scoring.py:196`, `204`; `export.py:344`, `370`, `395`). Make it a plain dataclass with a `.beachwatch` field. Then `hours, ctx, beachwatch, today` (and often `now`) can be one small run object. This touches many test call sites, which pass `{}`, so do it in one sitting.

**13. `Session` stores results four ways. (Medium, M)**
- `score_session` is the same loop four times (`sessions.py:141-194`).
- Windows live in three dicts keyed by name; hourly results in one dict keyed by `(kind, name)` (`sessions.py:44-51`). The comment at `sessions.py:44-45` records the bug this split once caused.
- A result is a bare tuple, read as `x[0]`, `x[1]` throughout.
- `window_hours` and export's `window` accept a spot or a name string (`sessions.py:213-220`, `export.py:109-112`).
- `report()` recomputes every hour's parts for every spot in every session, because scoring threw the parts away (`sessions.py:319-352`, called from `export.py:187-190`). The run scores everything twice.

One `Call` dataclass (spot, score, notes, window, hourly, parts) in one dict keyed by spot fixes all five.

**14. A spot's kind is worked out five ways. (Low to medium, S)**
`export.kind_of` uses `isinstance` (`export.py:42-51`), `sessions.spot_key` the class name (`sessions.py:223-225`), `swell.key` uses `hasattr(spot, "depth")` and `hasattr(spot, "max_hs")` (`swell.py:162-166`), `Region.pin` builds `"<name> surf"` strings (`beaches.py:598-601`), and `windows_of` uses `isinstance` again (`sessions.py:204-210`). Give each spot class a `kind` and derive the rest from it. The `hasattr` version is the fragile one: adding a `depth` field to a beach would silently change its swell window.

**15. Beach-specific rules are hard-coded by name in the scorer. (Low to medium, M)**
`scoring.py:110`, `112`, `124`, `126`, `129`, `170`, `188` test for "Clovelly", "Gordons Bay", "Bondi (north end)", "Bronte" and a bluebottle table by name. `export.py:285` repeats the R-W6 Bondi rule to label the wind as sheltered. All are eastern names in a scorer that also runs the northern beaches, which therefore cannot have the same kind of rule. Move them to `Beach` fields (a wind shelter range as `SurfSpot` already has, a bluebottle penalty, a southerly-change penalty).

**16. `export.py` holds domain logic and I/O as well as the shape. (Low to medium, S to M)**
It builds the JSON, computes per-spot conditions (`conditions_here`, `export.py:270-310`), keeps two logs, freezes the week and talks to the bucket. `calendar.py` imports a time formatter from it (`calendar.py:10`). `export.py:304` repeats the surf breaker constants from `scoring.py:53`. `swell_hours` and `swell_trains` repeat the same train loop (`export.py:242-246`, `261-266`), and the three-hour slot expression appears twice (`export.py:396`, `418-419`). Split into shape, history (freeze and logs) and storage.

**17. The site re-derives bot rules and parses bot prose. (Medium, M)**
- Air, rain and water chip colours repeat the scoring bands (`web/src/main.ts:700-705` against `scoring.py:252-256`). The comment even says so.
- "Worth it" is a literal 8 in three places (`main.ts:41`, `177`, `512`) while `thresholds.post` arrives in the JSON and is used once (`main.ts:178`).
- `out_of_10` is rewritten at `main.ts:648`.
- Notes are an untyped API. The site decides what is a warning by regex on the note text (`main.ts:157`) and detects storms with `why.includes("storms")` (`main.ts:647`). Rewording a note in Python silently changes the site's styling.
- Slot names and hours exist in `config.py:24-26` and `main.ts:205-211`. Regions exist in `beaches.py`, `web/src/regions.ts` and a third time inline in `web/index.html:19-22`. The compass list is in `main.ts:1015` and `swellchart.ts:16`.

Fix where it is cheap: have the bot send the chip ratings and a `warn` flag per note, and use `thresholds.post` everywhere. `regions.ts` has to exist before the scores load, so leave it and drop the unused `region.tiles` and `region.bounds` from the export instead.

**18. `main.ts` is one 1,054-line module with about twenty mutable globals. (Medium, M to L)**
It holds state, URL handling, settings, week picker, hero, cards, pins and sharing. Every change rebuilds whole sections with `innerHTML` and rebinds listeners (`main.ts:1040-1052`, `902-943`). Two effects:
- Accessibility: the button you just pressed is destroyed, so keyboard focus drops to the page after picking a session or opening a card. The hero is an `aria-live` region that is replaced whole, so screen readers re-read all of it.
- `here()` builds the wind text twice (`main.ts:804-805`, `826-827`).

Split by section (state, week, hero, spots, formatting helpers), use event delegation on the containers (three document-level handlers already do, `main.ts:947-982`), and restore focus by `data-i` or `data-id` after a render. The web has no tests at all; `localise`, `hourOfLabel`, `span`, `weekOf` and `shows` are pure and worth a few once they sit in their own module.

**19. The About figures load with the first paint. (Low, S)**
`main.ts:13` globs seventeen SVGs (154 KB) eagerly as raw text. The entry chunk is 191 KB before compression, so most of it is drawings for a dialog few people open. Load them on first open of the dialog.

**20. The knowledge files and the scorer have drifted. (Medium for trust, S for a note, M for a full pass)**
Every rule ID cited in code exists in the docs. The other direction is weaker: 37 of 92 rule IDs are never cited in code. Sampled, three kinds:
- Built with different numbers: R-S1 says calm water is +20 (`beach-knowledge.md:192`), code gives 15 (`scoring.py:109`). R-W1 to R-W4 (`beach-knowledge.md:162-165`) are replaced by the `WIND_POINTS` table (`scoring.py:78-85`). R-T1 says -10; code only adds a note (`scoring.py:267-268`). R-T2 says under 18 degrees is -10; code never penalises cold water (`scoring.py:260-266`). R-R4 says 20 mm rules snorkelling out; code takes 10 points (`scoring.py:149-153`).
- Built in part: R-W5 asks for a 5-degree drop and applies to weekday evenings; code checks gusts and direction only, in every session (`scoring.py:128-130`). R-W6 and R-W7 list adjustments for five beaches; code has Bondi's only (`scoring.py:124-127`).
- Not built: R-PT1, R-PT3, R-PT4 (patrol hours, sea-breeze assumption), R-P4, R-P6.

The newer rules (R-P11, R-P12, R-R1a, R-LG, R-SP, R-SU7) match the code closely. Cheapest honest fix: a note at the top of each knowledge file that the older rules are the research record and the code wins, plus "as built" on the ones that moved. A full pass is half a day.

**21. Expired compatibility shims. (Low, S)**
Frozen sessions live at most a week, so any shim for an older shape is dead seven days after the bot change that needed it. Candidates: the fallback for scores without `swell_deg` (`main.ts:1048`), "called before surf / spearfishing had its own" (`main.ts:169-170`, `592-596`), the old `scores.json` upload (`cli.py:91-92`), and the one-off cleanup of per-session calendar events (`calendar.py:241-248`, with its test). Also dead: the `"surf"` branches in `calendar.py:27`, `30`, `61` and the harbour branch of `lead_kind` (`sessions.py:265`), since `best_swim` never returns a harbour beach and `lead_kind` never returns surf.

**22. A Cloud Run retry uses up the calendar's two-run grace. (Low, S)**
If the eastern region syncs and uploads and the northern then fails, the retry minutes later counts as the "second run in a row" for eastern's doubted sessions (`calendar.py:197-202`). Finding 3 mostly removes the cause. A timestamp on the doubt would close it.

### Leave alone (looks messy but is fine)

- **`beaches.py` at 1,411 lines.** It is data with the reasons beside it. The separate coordinate dicts are a little awkward but fail fast: every spot has a pin (checked).
- **Scores file size.** 546 KB and 861 KB as compact JSON, 43 KB and 57 KB gzipped. `reports` and `here` are most of it. Not worth trimming.
- **Timezones.** Every clock read is explicit Sydney time. Naive local hour keys match Open-Meteo and BOM. The string comparison of session starts in `keep_this_week` (`export.py:442`) is safe: sessions start after sunrise, so a day's offsets always match. The repeated 2am hour at the end of daylight saving is outside every session.
- **`calendar.sync`.** Dense, but idempotent (fingerprints, deleted-ID handling) and the best-tested part of the bot.
- **The long if-chains in `scoring.py` and `spear.py`.** They read like the rules and are tested rule by rule. Tables would not be clearer.
- **`swell.py`.** Pure, cached, documented. The second copy of the wavenumber loop in `spear.py:65-70` is ten lines; not worth a shared helper.
- **The fetch retries (`0035bc7`).** Correct as written: 429 and other 4xx are not retried, the last 5xx raises, the backtest keeps its long timeout, and a buoy outage is remembered for the run. `test_fetching.py` patches `requests.get`, which is the right edge to fake.
- **Dead code.** No unreferenced functions or constants in the bot, and no dead selectors in `style.css` (both checked by script; the `hs-*` classes are used by the inlined About figures).
- **Web loading.** Scores preload, map, Clovelly and three.js are split out, and reduced motion is honoured.
- **CI and cost.** Two small jobs; Pages builds with a type-check. Nothing to trim.

## Proposed cleanup plan

Six chunks. Each stands alone, except that D is safer after A's test exists.

**A. Make the hourly run safe. (S to M, about half a day)**
Findings 1, 2, 3, 7, 22.
Files: `bot/src/beach_bot/cli.py`, `export.py` (`load_previous`), `calendar.py` (`sync` return), `forecast.py` (`load_data` takes `now`; per-run caches for Beachwatch, BOM, lifeguards), new `bot/tests/test_run.py`, small additions to `test_storms_and_rain.py` (rain merge) and a tide test.

**B. Give the contract a version and a guard. (S to M, about half a day)**
Findings 4, 10, 21.
Files: `bot/src/beach_bot/export.py`, `cli.py`, `web/src/types.ts`, `web/src/main.ts` (load guard, delete shims), `bot/src/beach_bot/calendar.py` (legacy cleanup), new contract test and sample file, optionally a `state-<region>.json`.

**C. Docs and comment sweep. (S, one to two hours)**
Findings 5, 6, 20 (the note; the full rule pass is optional).
Files: `SETUP.md`, `deploy.sh` (header), `bot/src/beach_bot/__init__.py`, `bot/pyproject.toml`, `bot/src/beach_bot/backtest.py`, `bot/tests/test_calendar.py`, `web/vite.config.ts`, `web/src/map.ts`, `web/src/swell.ts`, `web/src/wind.ts`, `beach-knowledge.md`, `northern-beaches-knowledge.md`, `CHANGELOG.md`.

**D. Bot structure, behaviour unchanged. (M, one to two days, can be split by finding)**
Findings 11 to 16.
Files: `bot/src/beach_bot/forecast.py` (split), `scoring.py`, `sessions.py`, `export.py` (split), `calendar.py`, `spear.py`, `swell.py`, `beaches.py`, `spearspots.py`, `backtest.py`, `bot/scripts/*.py` (imports), most of `bot/tests/` (call sites only).

**E. Web structure. (M, one to two days)**
Findings 17, 18, 19.
Files: `web/src/main.ts` (split into several modules), `web/src/swellchart.ts`, `web/index.html`, `web/src/types.ts`, `bot/src/beach_bot/export.py` (chip ratings, note flags: a contract change, so after B), optional small test setup in `web/package.json`.

**F. Ops. (S, about an hour)**
Findings 8, 9.
Files: `bot/Dockerfile`, `deploy.sh` (run the tests first), `bot/tests/test_swell.py` (every ocean spot has a window), possibly `bot/src/beach_bot/swell_windows.json` via `bot/scripts/build_swell_windows.py`.

Suggested order: A, C, F, B, then D and E as time allows.
