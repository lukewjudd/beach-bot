# Sydney Eastern Suburbs Beach Knowledge Base (for a daily beach-picker)

Compiled 2026-11-02. Purpose: turn local, surfer and agency knowledge into rules a scoring script can use with Open-Meteo weather and marine forecasts.

How to read the confidence tags:
- **[SRC]**: the number or fact is stated in the cited source.
- **[DERIVED]**: worked out from a sourced fact, for example offshore wind taken as the opposite of the sourced facing direction.
- **[HEURISTIC]**: no published number exists. This is a starting value to calibrate against what you see at the beach. Every heuristic says which sourced fact it rests on.

Source IDs such as `[S4]` refer to the **Sources** list at the end.

**How this file relates to the code.** The newer rules (R-P11 and later, R-R1a, R-LG, R-SP, R-SU7) describe the code as built. Many older rules are the original research record: some were built with different numbers (calm water is +15, not +20; wind points are a table in `scoring.py`), some only in part, and a few not at all. Where they differ, `bot/src/beach_bot/` is what runs and the [SRC] facts here are the evidence behind it.

---

## 0. Key findings to read first

1. **Open-Meteo marine returns `null` waves at every one of these beaches with the default `cell_selection=land`.** You must pass `cell_selection=sea`. With that setting all nine beaches collapse onto only **two** MeteoFrance MFWAM cells, about 2–4 km offshore: (-33.875, 151.292) for Bondi–Clovelly and (-33.958, 151.292) for Coogee–Little Bay. ECMWF WAM with `cell_selection=sea` snaps Coogee/Maroubra/Malabar/Little Bay to (-33.989, 151.236), which sits near the Botany Bay entrance, so avoid it. **Per-beach differences therefore have to come from the orientation and shelter rules below, not from the model.** [S30 own API test, S29]
2. **Beachwatch has a public GeoJSON API** (documented on its Data feeds page, no key, CC BY 4.0, 24 requests a minute; the forecast updates at 6am and 1:30pm, and during the day if conditions change): `https://api.beachwatch.nsw.gov.au/public/sites/geojson` (246 sites; per-site `pollutionForecast` of Unlikely/Possible/Likely/Forecast not available, plus `latestResult` and `latestResultRating`). It works without a key (tested 2026-11-02). [S12]
3. Beachwatch rates **Gordons Bay as more rain-sensitive than Clovelly**: Gordons Bay "often after 10 mm", Clovelly "often after 20 mm". Beachwatch classes both as **ocean beaches, not enclosed waters**, so the 3-day harbour/estuary rule does not apply to them. [S10]
4. **Coogee has been graded Poor** (2022-23 and again in 2026). Poor-grade advice is to avoid swimming **for up to 3 days after rain**, not 1 day. [S10, S54]

---

## 1. Per-location table: beaches

Bearings are the direction the beach faces, looking out to sea. Wind and swell directions are the direction they come FROM.

| Location | Swim-area lat, lon | Faces (approx bearing) | Offshore wind (from) | Sheltered from | Ruined by (onshore) | Swell exposure E / NE / SE / S | Best for | Beachsafe hazard (1–10) | Patrol |
|---|---|---|---|---|---|---|---|---|---|
| **Bondi – North** (North Bondi SLSC end) | -33.8905, 151.2805 [S50 club -33.8900,151.2811, moved into water] | SSE–SE, ~150° [S1 "faces southeast"; S14 "faces nearly dead south"] | NNW–NW [S18, S19] | NE wind (Ben Buckler headland) [S19/S55]; E swell shadowed by Ben Buckler [S14] | S, SE, SSE onshore [DERIVED] | E: low–mod (shadowed) [S14] · NE: low (shadowed) [S14] · SE: high · S: **highest** (Bondi is a "south swell magnet") [S14, S15] | Calm swim when small. "Lowest waves and best swimming is in the northern half" [S1] | Beach overall 7 [S1]; north end commonly quoted 4/10 [S37] | Lifeguards year-round [S1, S10]; SLSC volunteers in summer [S1] |
| **Bondi – South** (Backpackers rip / Icebergs end) | -33.8925, 151.2765 [approx, S50] | SE, ~140° [S1] | NNW–NW [S18] | Partly from S wind by the south headland [HEURISTIC] | S/SE onshore | Higher energy than the north. "The left into the southern headland rip holding waves up to 2.5 m" [S1] | Surf (boards are restricted to the south) [S1, S19] | South end 7/10; Backpackers rip [S37] | Year-round lifeguards [S1] |
| **Tamarama** | -33.9007, 151.2709 [S12, S2] | E–ESE, ~100° [DERIVED from map; Beachsafe gives no bearing] | W–NW [S20] | Little shelter; narrow, deep embayment [S2]. Partly out of a N–NE wind under the north cliff (field report, 3 Dec 2026; R-W6) | E, NE, SE onshore | All E-sector swells hit it. "Energetic wave climate… at least one and often two rips" [S2] | Experienced swimmers only; **closed to boards during patrol hours** [S2] | **8** (Sydney's highest rescue rate, 5.5 per 1000 swimmers) [S2] | Late Sept to April [S10]; Waverley lifeguards year-round per [S2] (conflict) |
| **Bronte** | -33.9031, 151.2688 [S12, S3] | E, ~90° [DERIVED] | W / WNW [S21] | South-end reef is sheltered from S wind by cliffs [S21] | NE, E, SE onshore. NE wind brings bluebottles to the south end [S56] | E: high (best surf direction per surfnerd) · NE: high · SE: high (best per surf-forecast) · S: lower but the reef still works [S21] | Surf (Bronte Reef rights in E–SE swell; beach-break left in the north half) [S3]. Swim between the flags only. **Bronte Baths** for laps | 7. Rips at both ends, including the "Bronte Express" at the south; 130 rescues a year [S3] | Sept to May [S10] |
| **Clovelly** (favourite) | -33.9138, 151.2666 [S4] | SE, inlet axis ~120° [S4 "southeast-facing gap"]. UNSW calls it "south-facing" [S25] | NW [S22] | **Almost landlocked**: "most wave energy is expended breaking on the seaward arms" [S4]. Sheltered from N–NE wind (it blows down or off the inlet) [DERIVED] | SE wind blows straight down the inlet axis [DERIVED] | Low for all directions. SE is the most direct, through the mouth [DERIVED from S4]. A swell surge still enters the inlet [S46] | **Calm swim, snorkel** (popular SCUBA site [S4]), small pool on the south side | **2** ("lowest energy and quietest patrolled beach in Sydney") [S4] | Since May 2024: council lifeguards **every day, all year, sunrise to sunset** [S33]. Older Beachwatch text says late Sept to April [S10] |
| **Gordons Bay** | -33.9158, 151.2648 (snorkel trail start) [S50]; Beachwatch site -33.9157, 151.2646 [S12] | E, ~90° [DERIVED]. Wider mouth than Clovelly [S5] | W [DERIVED] | Beach is "deep at the rear and consequently well protected from most waves" [S5] | E, NE onshore [DERIVED] | More exposed than Clovelly. "Do not enter the water if there are waves in the bay" [S44] | **Snorkel/dive** (underwater nature trail). Not a beach swim: hard access, boat storage [S5] | **2** [S5] | **Unpatrolled** [S10] |
| **Coogee** | -33.9208, 151.2582 [S12, S6] | Bay opens SE per Beachsafe [S6]; beach faces ~E–ESE, ~100° [DERIVED] | W [S23] | SE and S swell blocked by **Wedding Cake Island**, 700 m offshore [S6, S23] | E, NE onshore. "Even a light onshore ruins the surf" [S23] | E: moderate · NE: moderate · SE: **low** (island lee) · S: low [S6, S23] | Swim (steep, reflective beach, rips usually absent; 0.4 rescues per 1000 beachgoers) [S6]; ocean pools at both ends | **4** [S6] | Lifeguards year-round [S10]; council hours 7am–7pm in daylight saving, 7am–5pm in winter [S34]; SLSC volunteers on weekends and holidays, late Sept–April [S34] |
| **Maroubra** (north/central) | -33.9475, 151.2572 [S7]; Beachwatch -33.9489, 151.2575 [S12] | E, ~90° [S7 "east-facing bay"] | W, NW, SW [S24] | Some protection from N wind [S57], though a summer N wind "can ruin the lot" at the north-end reefs [S57] | E, NE, SE onshore | E: **highest** · NE: high (The Reef works in NE–E) · SE: high · S: lower than Bondi [S7, S14, S24] | **Surf** (National Surfing Reserve) [S7] | **6**. 4–5 rip systems; Maroubra SLSC averages **285 rescues a year**, the most in NSW [S7] | Lifeguards year-round [S10] |
| **South Maroubra** (very south end) | -33.9514, 151.2573 [S12] | E–NE (lee of Magic Point) [DERIVED from S7] | W [DERIVED] | "Usually has lower waves" [S7]; S swell partly blocked by Magic Point [HEURISTIC] | E, NE onshore | Lower than the main beach [S7] | Swim at the southern end [S7]; South Maroubra Rockpool | Lower than the main beach (80 rescues a year) [S7] | Lifeguards year-round [S10] |
| **Malabar** (Long Bay) | -33.9644, 151.2523 [S8, S12] | SE / ESE, ~110° (1.3 km deep bay) [S8] | NW [DERIVED] | Deep bay: "lowered waves averaging less than 1 m" [S8] | E, SE straight up the bay [DERIVED] | E/SE: moderate (refracted) · NE: low · S: low [DERIVED from S8] | Calm swim, but "deep water just offshore" [S8]; left reef on the northern rocks in large SE swell [S8] | **3** [S8] | **Unpatrolled** (lifeguard tower only) [S8, S10] |
| **Little Bay** (south beach) | -33.9799, 151.2514 [S12, S9] | Bay faces E; the popular south beach faces **NE** [S9] | W–SW [DERIVED] | 100 m shallow rocky entrance lowers the waves. "Usually low wave to calm conditions inside the bay" [S9] | NE, E onshore at the south beach [DERIVED] | E: moderate (breaks at the entrance) · NE: moderate · SE/S: low [DERIVED from S9] | **Calm swim, beginner snorkel** [S9, S58] | **2** [S9] | **Unpatrolled** [S9, S10] |

### 1a. Surf-specific: when each spot starts working

| Spot | Works from (swell direction) | Starts working at (open-ocean Hs) | Holds / maxes out | Wind | Tide | Notes |
|---|---|---|---|---|---|---|
| Bondi South | S, SE best. Window NE–S [S19] | ≈0.6 m ("at least 2 ft" [S19]) | Left into the south rip holds up to **2.5 m** [S1]; closes out above head height [S55] | NNW/NW offshore [S18] | Mid, rising [S19] (another guide: all tides) | Hard boards are restricted to the south end [S19] |
| Bondi North / Ben Buckler | Big S/SE swell | **≥2 m** [HEURISTIC; Beachsafe: "during big swell the northern point, Ben Buckler, produces a good left" S1] | – | NW | – | Beginner-friendly beach break when small [S55] |
| Tamarama | NE–E (surfnerd) vs SE (surf-forecast): **conflict** [S20] | ≈0.6 m (surfnerd range 1–8 ft) [S20] | Inconsistent reef [S20] | NW [S20] | – | Closed to boards in patrol hours [S2]; "most dangerous beach in Sydney" [S59] |
| Bronte (beach + reef) | E best (surfnerd) / SE best (surf-forecast); "still works on a south swell" [S21] | ≈0.8 m [HEURISTIC]. Reef "gets hollow in moderate east swells" [S21] | – | W / WNW [S21]. Reef sheltered from S wind [S21] | Works all tides; rising best [S21] | Rocks off the south end [S3] |
| Clovelly (outside the bay) / Clovelly Bombie | SE (Clovelly break) [S22]; ENE (Bombie) [S22] | Big swell only, **≥2 m** [HEURISTIC; "rideable left break over the rocks outside the bay" S4] | – | NW [S22] | – | No surf inside the bay [S4] |
| Coogee | E (SE/S blocked by Wedding Cake Island) | **≥1.5–2 m E** [HEURISTIC; "usually just a small shorebreak" S6] | "The Southy" offshore reef in big swell [S6] | W [S23] | – | Summer is usually flat [S23] |
| Maroubra | NE–S, best E / NE / ESE [S24] | ≈0.5 m. Most consistent in the east [S7, S24] | "Can max out with a big swell" [S59] | W / NW / SW [S24] | – | Breaks: The Point, Dunnybowl, Stromies (north), Skatepark, Southies, The Reef (NE–E rights) [S7] |
| Malabar | Larger SE swell [S8] | **≥2 m SE** [HEURISTIC; "larger southeast swell" S8] | – | NW–W | – | Left reef on the northern rocks [S8] |

---

## 2. Per-location table: ocean pools

| Pool | lat, lon [S50] | Exposure / when it's bad | Tide effect | Cleaning closure | Hours / access | Best for |
|---|---|---|---|---|---|---|
| **Bondi Icebergs** | -33.8953, 151.2744 | South end of Bondi. "A strong swell sends water crashing over the southern wall"; may close in big swells [S36]. Damaged by waves in April 2025 [S36], since reopened | Open on summer Thursdays only "when the tides permit" [S36] | **Closed most Thursdays** [S36, S35] | Run by the Icebergs club, not the council; entry fee; conditions line 02 9130 4804 [S36] | 50 m lap pool (fee) |
| **Bronte Baths** | -33.9052, 151.2693 | Closed for dangerous surf in a storm (2024) [S51]; storm repairs in 2022 [S51] | Cleaned in a window that ends at low tide [S35] | **Wednesdays, about 4 h before low tide** [S35] | Free, council | Lap pool, free |
| **Giles Baths** (north Coogee) | -33.9202, 151.2606 | "Can be rough during strong surf" [S38]. Strong swell sends waves up to the concrete above the pool [S38] | Low tide is shallow. **Mid tide + slight swell is ideal**; mid–high is fun but wavy [S38] | Not found | Free, unpatrolled [S38] | Snorkel/splash in small swell (fish life) [S38] |
| **Wylie's Baths** | -33.9256, 151.2594 | Calms down as the tide drops [S39] | **Calmest within ±3 h of low tide** [S39] | Possible closures for events and maintenance [S39] | **7am–7pm 1 Oct–12 Apr; 7am–5pm 13 Apr–30 Sep. Adult $6.50** [S39]. Has a webcam and conditions report on its website [S39] | Laps / long swim (tidal) |
| **McIver's Ladies Baths** | -33.9243, 151.2587 | High tide + strong swell = "washing machine" [S40] | Calm swim at **low tide** [S40] | **Tuesdays** (can change at short notice) [S40] | **Women and children only**. 7am–7pm Oct–Mar; 7am–4pm Apr–Sep [S40] | Calm swim (if eligible) |
| **Ross Jones Memorial Pool** (south Coogee, by the SLSC) | -33.9228, 151.2578 | Waves spill over the walls at high tide and in rough seas, even 3 h after high tide [S41] | Swimmable at any tide; trickier at a big high tide plus swell [S41] | **Mondays** (can change) [S41] | Free | Laps when calm |
| **Ivor (Ivo) Rowe Rockpool** (South Coogee) | -33.9334, 151.2617 | Covered at high tide; rough surf [S42] | **Low tide only**; "the tide can come in very fast" [S42] | – | Free, small (~10 m), waist deep [S42] | Novelty dip, not laps |
| **Mahon Pool** (north Maroubra) | -33.9430, 151.2639 | "Waves crash all the way over the edge at high tide… during very high seas, it becomes unsafe to swim" [S43] | Mid–high tide is the "wave pool" experience. At low tide it's calmer but shallow [S43] | Not found | Free | Scenic dip; laps only when calm |
| **South Maroubra Rockpool** (bonus; Beachwatch monitors it) | -33.9535, 151.2580 [S12] | – | "During very low tides, the rockpool may be empty" [S10] | – | Free | Kids' wade |

---

## 3. Sydney-wide patterns (with numbers)

### 3.1 Rain and water quality (Beachwatch)
- **Default advice**: avoid swimming at ocean beaches "during and for up to one day following" heavy rain, and for up to 3 days at harbour or estuarine sites. [S10, S11]
- **Poor-grade sites**: "avoid swimming at all times during and for up to 3 days following rainfall". **Fair**: up to 3 days. [S10]
- **"Dry weather"** is defined as no rain recorded in the previous 24 h. [S10]
- **Per-site rain sensitivity** (2022-23 report; enterococci exceeding the safe limit) [S10]:

| Site | Grade (22-23) | "Occasionally" exceeds after | "Often/regularly" exceeds after | Dry-weather pass rate |
|---|---|---|---|---|
| Bondi | Good | 5 mm | 20 mm ("regularly") | 98% |
| Tamarama | Good | light rain | **5 mm** | 98% |
| Bronte | Good | light rain | 10 mm | 90% |
| **Clovelly** | Good (down from Very Good) | 10 mm | **20 mm** | 98% |
| **Gordons Bay** | Good | light rain | **10 mm** | 97% |
| Coogee | **Poor** (still Poor in 2026 [S54]) | little or no rain | 10 mm ("regularly") | 86% |
| Maroubra | Good (2026: Good [S54]) | 5 mm | 20 mm | 95% |
| South Maroubra | Good | 5 mm | 20 mm | 91% |
| South Maroubra Rockpool | Good | little or no rain | 5 mm | 88% |
| Malabar | **Poor** in 22-23 (improved by 2026 [S54]) | little or no rain | **5 mm** | 88% |
| Little Bay | Good | little or no rain | 10 mm | 89% |

- **Enclosed bays vs ocean beaches**: Beachwatch classes Clovelly and Gordons Bay as **ocean beaches**, so the 1-day rule applies. Harbour and estuarine sites recover more slowly "due to lower levels of flushing". [S10] Gordons Bay is more rain-sensitive than Clovelly. [S10]
- **Ocean pools**: Beachwatch monitors only South Maroubra Rockpool among these pools. Its advice is to avoid it for 1 day after rain. [S10] The other pools are filled by the sea next to beaches with the grades above. Treat each pool like its adjacent beach. [HEURISTIC]
- **Beachwatch data access**:
  - **Public API** (Data feeds page: no key, CC BY 4.0, limit 24 requests a minute, updated 6am and 1:30pm and when conditions change): `GET https://api.beachwatch.nsw.gov.au/public/sites/geojson` returns a GeoJSON FeatureCollection with `siteName`, `pollutionForecast` (Unlikely/Possible/Likely/Forecast not available), `pollutionForecastTimeStamp`, `latestResult` (Good/Bad…), `latestResultRating` and `latestResultObservationDate`. Tested 2026-11-02 with no key. Undocumented, so wrap it in try/except. [S12]
  - Official open data on CKAN: `https://data.nsw.gov.au/data/dataset/beachwatch` (CC-BY 3.0; datastore_search API, location resource id `52f93d20-45dd-4202-9992-536428cf7de3`) plus RSS pollution-forecast feeds per region. [S13]
  - Unofficial Python wrapper: PyPI `beachwatch` (github.com/ben-n93/beachwatch). [S13]
  - Forecasts are rainfall-driven (Unlikely / Possible / Likely). [S60]

### 3.2 Bluebottles
- **Wind is the main driver.** NE winds and southerly winds both push bluebottles toward the east coast. They drift about **50° left or right of the wind direction**. [S25]
- **Probabilities (UNSW, 4 years of data at Maroubra, Coogee and Clovelly)**: after a summer **NE** wind, Maroubra has a **24%** chance of bluebottles the next day. **Clovelly: 4% after NE, rising to 12% after southerlies.** Ranking: Maroubra > Coogee > Clovelly. [S25]
- **Season**: they peak in summer, "a few weeks before maximum ocean temperatures", but are also recorded in winter and spring. [S25]
- Winds **over 30 km/h** dominated drift direction in replica experiments. [S25 via search summary]
- Bronte's southern end is especially exposed to NE winds. [S56]

### 3.3 Upwelling (cold water) and water temperature
- **Mechanism**: a NE wind along the coast pushes surface water out to sea (Ekman transport), and cold water upwells. "It usually takes a couple of days of nor'easters to see any noticeable change." "Three or more days of NE winds" is an early warning. [S16]
- **Magnitude**: Swellnet reported water falling from **24–25 °C to ~20 °C** in March 2016, while the EAC offshore stayed at ~25 °C. Water was also greener, with plankton. [S17] A 2013 comment reports 23–24 °C falling sharply after one strong NE day. [S16]
- **Recovery**: lasts "until we see a southerly wind change" pushing the warm water back. A Newcastle event took ~3 weeks. [S16, S17]
- Long weak NE sea-breeze cycles can also cause it, e.g. nearly two weeks of afternoon NE breezes in 2016. [S17]
- **Monthly sea temperature at Bondi (approx. averages)** [S47]: Jan 22.9 · Feb 23.5 · Mar ~23 (not given; interpolated) · Apr 21.5 · May 19.8 · Jun 18.4 · Jul ~17 · Aug 17.7 · Sep 18.3 · Oct 19.2 · Nov 20.5 · Dec 21.9 °C. Summer range 17–25 °C, depending on upwelling and the EAC. [S61]
- **EAC**: it strengthens and extends south in summer and weakens in winter. Its eddies make near-shore temperatures deviate strongly from the monthly mean, more often in summer. [S62]
- Live SST: Open-Meteo `sea_surface_temperature` (MeteoFrance, ~8 km, 6-hourly). [S29]

### 3.4 NE sea breeze
- Forms at right angles to the coast, then turns anticlockwise to **NE by mid-afternoon**, peaking mid-to-late afternoon. Typical speed **15–20 kn (28–37 km/h)**. A weak sea breeze dies just after sunset; a strong one can last until near midnight. Mainly late spring and summer. [S26]
- The upwelling-cooled sea strengthens it. [S16]

### 3.5 Southerly busters
- BoM definition: a southerly change with gusts **>29 kn (54 km/h)** and a temperature drop of **≥5 °C within 3 h**. Falls of 10–15 °C in under 1 h are common. Strong ones gust **≥40 kn (74 km/h)**. Record at Sydney Airport: 61 kn. [S27]
- Frequency: **~5 a year** [S27] vs **~10 a year** near Sydney [S28] (conflict). Mostly **October–February**, arriving **late afternoon or early evening**, often after hot N–NW days. Gusts usually ease within **30–60 min**. [S27]
- After the change, a S swell builds. This hits Bondi hardest and Maroubra less. [S14, S15]

### 3.6 Snorkel visibility (Clovelly and Gordons Bay)
- Typical visibility: Clovelly **10–15 m** ("up to 30 inside the bay") [S45]; Gordons Bay **5–10 m**, exceptional days 15 m [S45b].
- Even with swell surging into the Clovelly inlet, "underwater visibility is great". [S46]
- Gordons Bay: "quite exposed… visibility may be poor… do not enter the water if there are waves in the bay". [S44]
- Drivers: (1) **swell/surge stirring sediment** [S44, S63]; (2) **rain runoff**. A general rule is to wait up to a few days after a rainstorm [S63], which fits Beachwatch's 10–20 mm sensitivity [S10]; (3) **wind**: an anecdote says strong SW winds of 20+ kn in the past 1–3 days leave water murky even with low swell [S49, anecdotal]; (4) **upwelling** brings cold, green, plankton-laden water [S16, S17].
- **No published numeric swell limit was found** for snorkelling at either site. The thresholds in §4 are heuristics.

### 3.7 Data sources: reliability near shore
- **Open-Meteo marine** [S29]:
  - Models: MeteoFrance MFWAM 0.08° (~8 km, 3-hourly, 10 days); ECMWF WAM 9 km hourly (15 days); GFS Wave 0.25° (~25 km).
  - Docs: "Accuracy at coastal areas is limited"; "not suitable for coastal navigation".
  - `cell_selection` = land (default) / sea / nearest.
- **Own test (2026-11-02)** [S30]:
  - Default `cell_selection=land` returns `wave_height: null` for all beach coordinates.
  - With `cell_selection=sea`, `best_match` uses MFWAM cells (-33.875, 151.292) and (-33.958, 151.292).
  - `ecmwf_wam` returned no swell partition variables at the offshore point tested.
  - **Recommendation**: query ONE fixed offshore point, e.g. `-33.92, 151.33`, with `cell_selection=sea&models=best_match`. Read `wave_height`, `swell_wave_height/direction/period` and `wind_wave_*`. Apply the per-beach exposure coefficients in §4.2.
- **Tides**:
  - Open-Meteo `sea_level_height_msl` (MeteoFrance SMOC, ~8 km, hourly) includes tides plus the inverse-barometer effect. It is referenced to **mean sea level, not LAT**, and is "reasonably accurate near unobstructed coasts". It works at the offshore point (0.26–0.28 m in the test). Use it for rising/falling and high/low timing, not absolute depth. [S29, S30]
  - Official Fort Denison predictions: free NSW tide-table PDFs (National Tidal Centre / BoM), heights relative to the Fort Denison gauge zero. [S31] No official free API was found. Third-party APIs exist, e.g. tidesatlas (free key; terms unverified). [S31b]

---

## 4. Scoring rules (if/then)

Notation: `Hs` is the offshore significant wave height from Open-Meteo (`wave_height`) at the single offshore point. `dir` is `swell_wave_direction` (degrees FROM). `wind_kmh` and `wind_dir` come from the Open-Meteo forecast API at the beach (10 m, km/h). `rain24`/`rain48`/`rain72` are summed `precipitation` over the previous 24/48/72 h. `tide` is `sea_level_height_msl`. Scores are 0–100. A hard "NO" removes the location from that slot.

### 4.1 Wind relative to beach
Compute `rel = angle_diff(wind_dir, facing_bearing)`, where `facing_bearing` is the direction the beach faces (§1). Then:
- `rel ≤ 45°` → **onshore**
- `45° < rel < 135°` → **cross-shore**
- `rel ≥ 135°` → **offshore**

[DERIVED: offshore = wind from behind the beach, consistent with the sourced offshore directions in §1]

- R-W1: IF offshore AND wind_kmh ≤ 25 → +10 (glassy; best surf and snorkel). [S18–S24 all list offshore as best]
- R-W2: IF onshore AND wind_kmh ≥ 15 → −15 for swim/snorkel and −30 for surf. [HEURISTIC; "even a light onshore ruins the surf" at Coogee, S23]
- R-W3: IF onshore AND wind_kmh ≥ 28 → −35 swim (choppy, whitecaps; matches the 15–20 kn sea-breeze range in S26). Surf → NO. [HEURISTIC]
- R-W4: IF wind_kmh ≥ 40 from any direction → −25 at exposed beaches (Bondi, Tamarama, Bronte, Maroubra). [HEURISTIC]
- R-W5: IF wind_gusts ≥ 54 km/h from S–SW AND temperature drop forecast ≥ 5 °C within 3 h → flag "southerly buster". Weekday-evening slot −40 for every beach except Bronte reef and Clovelly (−20). [S27 definition; shelter from S21, S4]
- R-W6 (replaced by measured fetch, R-W10, 9 Dec 2026): hand-set wind shelters. Was: IF wind_dir is 0–70° (N–NE) → Bondi North +10 (Ben Buckler shelter) [S19/S55]. Clovelly: a N–NE wind (0–70°) raises no chop in the inlet (`no_chop`; it blows across the narrow gap and the north wall keeps it off the water), though it still chills. Until 8 Dec 2026 this was written as +5 but never coded. Webcam, 8 Dec 2026 4:14pm: lightly rippled water, people swimming, in NE 24 km/h gusting 35 (BOM Little Bay) that the bot scored 3/10 [DERIVED, field report]. Gordons Bay, Little Bay south beach and Bronte south end −10 (onshore; bluebottles) [DERIVED, S56].
  - Tamarama +5 for wind from 345–50° (N–NE), half Bondi's: the north cliff gives partial cover. Field report, Thu 3 Dec 2026, 5:30–6:30pm: calm water in the photo, wind "present but not bad", in a ~22 km/h NNE gusting ~32 (North Bondi personal weather station). No published source on the shelter; surf sites only say NW is offshore [S20]. Scored that hour: 53 → 58 with the wind that blew. Replay of Nov 2025 to Mar 2026: no session rating changes. [FIELD]
- R-W7 (dropped 9 Dec 2026): North Bondi lost 15 in a southerly (160–200°, "blows straight up the beach"). Once chop went by angle (R-W9) a southerly there already costs full onshore chop, so the rule charged for the same wind twice. The Bronte, Maroubra and Coogee adjustments listed here were never coded. Replay of Nov 2025 to Mar 2026: North Bondi +1 on average, up a rating in 29 sessions; no session rating changed. Was: IF wind_dir is 160–200° (S) → Bondi −15 (onshore) [DERIVED]. Bronte reef +5 [S21]. Maroubra −5. Coogee 0 (the S headland gives partial shelter, HEURISTIC).
- R-W10 Chop by measured fetch (2026-12-09). Fetch is the open water upwind: the US Army Shore Protection Manual's effective fetch, rays every 6° across 42° either side of the wind weighted cos²/cos, from the swell windows' coastline rays (OpenStreetMap, capped at 30 km). Chop = the speed curve (R-W9) × sqrt(fetch / 25 km), fetch-limited wind waves growing with its square root; open beaches measure 24–27 km straight onshore. Fetch replaces the angle share where it's measured (it already shrinks side-on and is nil offshore); harbour beaches, with no coastline measured, keep the angle share. It replaces the hand-set shelters (R-W6): Ben Buckler +10 at North Bondi, Tamarama +5 and Clovelly's no-chop sector, which all measure about 0 km in a north-easterly. Measured: North Bondi 15 km from 164° (past the south headland), Clovelly 0 km from the NE and about 4 km from the SE. Replay of Nov 2025 to Mar 2026: 8+ sessions 205 → 216, 9+ 119 → 123, two 10s; sheltered bays gain most (Malabar +5.1, Gordons Bay +4.9, Little Bay +3.8, Clovelly +3.7), open beaches least (Bronte +0.6, Maroubra +0.8); Clovelly leads 387 sessions (was 324). Field days: Clovelly 8 Dec 4pm 59 → 66 (cam: rippled, swimmers), Tamarama 3 Dec 6pm 59 → 71 (calm water; three times the +5 it had), North Bondi 9 Dec 11am 37 → 42 (cam calmer than that: something the coastline can't see). Kept as built pending field reports.
- R-W5/R-W6 on slopes (2026-12-09). Shelter (R-W6) and a wind up the beach (R-W7) scale with the wind: nothing at 8 km/h, the full amount by 17.5 km/h, along the chop curve; they were flat amounts at any speed (a 3 km/h southerly cost North Bondi 15). Every wind sector (these, and Clovelly's no-chop sector) eases in over 15° past its edges instead of switching on. The hazard-beach gale cost (−25 at 40 km/h+) now builds from 35 to 45 km/h, and the southerly buster (R-W5) from gusts of 48 to 60 km/h (the note shows from 54). Why: North Bondi at 10am on 9 Dec 2026, a 12 km/h onshore south-south-easterly with the beach full of swimmers, lost 26 points to the wind; now 17. Replay of Nov 2025 to Mar 2026: neutral (one session down a rating, five up). R-W7 was then dropped as a duplicate.
- R-W8 Wind as chop, chill and sand (7 Dec 2026; supersedes the R-W1 to R-W3 point values and the flat gust penalty for beaches and pools; surf is unchanged). [DERIVED; field reports 3 and 4 Dec 2026]
  - Felt speed v = mean + 0.25 × (gust − mean). Chop uses the mean (sustained wind builds chop), comfort uses v.
  - Chop (beach, R-W9 since 9 Dec 2026; it was a table of steps, offshore 0, cross 0/4/10/18/18 and onshore 0/9/25/25/35 for under 8/15/20/28/28+ km/h): straight onshore it's a slope through (8 km/h, 0), (12, 9), (17.5, 25), (28, 30), (35, 35); times the share the direction gets onto the water, a slope through (22.5° off straight onshore, 1), (67.5°, 0.5), (112.5°, 0.5), (157.5°, 0), centred on the old 45° and 135° lines. Pools take 0.35 of it. Why: on 9 Dec 2026 Bronte's wind went from 3.7 to −12 of 15 between 4pm and 5pm because an onshore 14.9 km/h became 15.1; now they're 1.4 apart. Replay of Nov 2025 to Mar 2026: neutral (beaches within half a point on average; 15 sessions down a rating, 14 up). Re-anchored the same day on the Beaufort scale's sea at each force's middle: (8 km/h, 0), (15.5, 8) force 3 large wavelets and scattered whitecaps, (24, 18) force 4 small waves and frequent whitecaps, (33.5, 28) force 5 many whitecaps, (44, 35) force 6 whitecaps everywhere. The first curve reached 25 by 17.5 km/h; on 9 Dec 2026 at 11am North Bondi's cam showed only the tiniest whitecaps in a measured 17–20 km/h S–SSE (Beaufort 3–4) and the bot charged 21 of chop; now 11, and the hour goes from 42 to 54. Replay of Nov 2025 to Mar 2026: every beach up 1–4 points, none down (open beaches most: Bronte +3.9, Maroubra +3.8); 9+ sessions 123 → 133, 8+ 216 → 219.
  - Air the wind brings: T = s·T_land + (1 − s)·T_sea, s = (1 − cos rel)/2 (0 onshore, 1 offshore). Water vapour e blends the same way (Magnus formula, from Open-Meteo `relative_humidity_2m`, land cell and blend).
  - Felt warmth for the chill: T + 0.33 × (e − 19 hPa), Steadman's humidity term in BOM's apparent temperature. 19 hPa is the median 9am–7pm, Nov 2025 to Mar 2026; the middle 80% runs 12.6–24.7, so about ±2°. Dry air chills more. The furnace check uses plain T.
  - Chill (from 11 km/h felt since 9 Dec 2026, the top of Beaufort's light breeze, "felt on the face"; it was 8): 0.4 × (min(v, 30) − 11)⁺ × κ(T_felt) + 0.4 × (v − 30)⁺, with κ(T) = clamp((33 − T)/10, 0.25, 1). From Newton cooling (heat lost ∝ skin 33° − air) and Steadman's apparent temperature (about 0.19° per km/h, at about 2 Weather points per degree).
  - Sand: min(15, 0.8 × (v − 22)⁺) + min(10, 0.5 × (gust − 45)⁺). Furnace wind (T ≥ 40, v ≥ 20): 5 more. No blowing-sand term where people sit on concrete (`sandy=False`: Clovelly); the gust term still counts.
  - Beach Wind = 15 − chop − chill − sand, then R-W4 to R-W7. Pool Wind = 15 − 0.35 × chop − chill − sand (R-SC1).
  - Replay of Nov 2025 to Mar 2026 (453 sessions): 50 up a point or two, 24 down one (cool, gusty southerlies); 8+ sessions 119 → 127. Tamarama 6pm on 3 Dec with the wind that actually blew: 47 → 53. Giles 5pm on 4 Dec: 62 → 74. Humidity on top: 11 sessions up a point, 6 down; 8+ sessions 128. Neither field report moves (both hot enough to be at the 0.25 floor).
  - Clovelly's no-chop and concrete rules, same replay: Clovelly up a rating in 109 of 430 sessions (71 by one, 29 by two, 9 by three), Clovelly 8+ 113 → 153. 78 of the 109 are N–NE breezes (mostly midday and afternoon); the rest are strong winds from elsewhere, where no sand now blows. 8 Dec 2026 afternoon: 25 → 50.

### 4.2 Swell exposure and "too rough" limits

> Since 2026-11-05 the bot measures each spot's swell window from the coastline and models refraction and period (`bot/src/beach_bot/swell.py`). The k coefficients below are now its prior: the result sits halfway between them and the geometry.
Effective height at the beach is `Hb = Hs × k(beach, swell_sector)`. Swell sectors: NE 22.5–67.5°, E 67.5–112.5°, SE 112.5–157.5°, S 157.5–202.5°. Outside these sectors (W/N) use k = 0.1.

**k coefficients [HEURISTIC]**, ranked using the sourced exposure statements in §1 (S14, S15 for Bondi; S6, S23 for Coogee's Wedding Cake Island shelter; S4, S5, S8, S9 for the sheltered bays):

| Location | NE | E | SE | S |
|---|---|---|---|---|
| Bondi North | 0.3 | 0.5 | 0.8 | 0.9 |
| Bondi South | 0.4 | 0.6 | 0.9 | 1.0 |
| Tamarama | 0.8 | 1.0 | 0.9 | 0.6 |
| Bronte | 0.8 | 1.0 | 0.9 | 0.6 |
| Clovelly | 0.15 | 0.25 | 0.35 | 0.25 |
| Gordons Bay | 0.4 | 0.5 | 0.35 | 0.2 |
| Coogee | 0.6 | 0.6 | 0.35 | 0.25 |
| Maroubra | 0.9 | 1.0 | 0.9 | 0.6 |
| South Maroubra | 0.6 | 0.7 | 0.6 | 0.4 |
| Malabar | 0.25 | 0.45 | 0.5 | 0.3 |
| Little Bay | 0.35 | 0.4 | 0.35 | 0.2 |

**Swim/snorkel limits on `Hb` [HEURISTIC]**, anchored where sources give numbers:
- R-S1 Calm swim, on a slope (2026-12-09; replaces +15 under 0.5 m, 0 to 0.8 m, −20 over): straight lines through (0.35 m, +15), (0.65 m, 0), (0.95 m, −20), flat past the ends; over the beach's swim limit it's ruled out (R-S5), a safety call rather than a score. Centred on the old 0.5 m and 0.8 m lines, so only the jumps go. Replay of Nov 2025 to Mar 2026: 9+ sessions 123 → 117, 8+ 207 → 203, two 10s unchanged; beaches average 0.5–1 point lower, because most calm hours sat just under the old 0.5 m line and took full marks (0.45 m isn't as calm as 0.2 m). Patrolled exposed beaches: swim between the flags only; Beachsafe hazard ≥6 at Bondi South, Tamarama, Bronte, Maroubra [S1–S3, S7].
- R-S8 Clean waves count smaller for calm water (2026-12-09). Clean = period part × wind part: period 0 at 7 s, 1 from 12 s (the surfer's period: the bigger of the swell and whole-sea periods); wind 1 with no chop, 0 once the chop is 18 points (a cross-shore 20 km/h). For the calm-water points the height at the beach counts as height × (1 − 0.5 × clean), so a fully clean set counts as half its size. The swim limit (R-S5) still goes on the real height. Notes "clean waves" when clean ≥ 0.5 and 0.8 m+ at the beach (raised from 0.4 m on 11 Dec 2026: Malabar at 0.5 m was a shorebreak lapping the sand, nothing anyone would call a wave). The site shows it in green, as good news. Why: crisp, well-spaced waves under an offshore are a joy to swim in, but the score only saw size, and long-period swell is scored taller at the beach (it breaks bigger and wraps further), so the cleanest days lost the most. Replay of Nov 2025 to Mar 2026: open beaches +2 points on average (Maroubra, Bronte, Tamarama, Bondi each up a rating in 60–80 sessions), Clovelly +1.5, Gordons Bay +0.8; 9+ sessions 117 → 123, 8+ 203 → 205. 16 Mar 2026 7am, 1.1 m of 12 s groundswell, glassy: Bronte and Maroubra 56 → 82. 40% was also tried: about four fifths of the lift.
- R-S9 Tide labels (2026-12-09): a beach with `tide_note` says "high tide" or "low tide" within an hour and a half of the turn. A label only, worth no points. Clovelly has it: at high tide on 9 Dec 2026 (9:52am, a 1.2 m SSE swell) the webcam showed swell washing over the lower ledges and into the inlet, and its swimmers like to know.
- R-S10 What the lifeguards see (2026-12-10). Each Randwick lifeguard beach takes a factor on the swell reaching it, by swell sector (NE/E/SE/S, blended by angle), fitted to the lifeguard log by bot/scripts/fit_wrap.py: log(reported / modelled), with the modelled height put on the buoy's scale that morning, less the mean over every beach and day (the lifeguards' own way of reporting: 1.57x on average), weighted to days whose swell came from within 45° of the sector and shrunk toward 1 for few days. 27–28 mornings each, 9 Nov to 10 Dec 2026: Clovelly 1.31 NE, 1.33 E, 1.17 SE, 1.10 S (its mouth faces the east swells); Coogee 0.81, 0.76, 0.88, 0.93; Maroubra 0.86, 0.92, 0.98, 1.03. Little Bay (3 mornings) and beaches without lifeguards keep 1. Refit as the log grows. Replay of Nov 2025 to Mar 2026: Clovelly −2.1 points on average, Coogee +1.7, Maroubra +1.2; 9+ sessions 136 → 129.
- R-S11 Swell anchored to the Sydney buoy (2026-12-10). Measured beats modelled: each run scales every wave height (the whole sea, both swells and the wind waves) by how far the buoy is from its usual. The buoy reads 1.27x the model on average (222 readings, 11 Nov to 10 Dec 2026); every rule was set against the model, so that much is already in them and only the gap from 1.27 counts. Hours the buoy has read take that reading (the nearest within 90 minutes); after the last reading 0.8 of the gap (the last 6 hours averaged) holds, fading over 60 hours, as the log shows a model running high or low keeps doing it (0.78 of the gap left after 3 hours, 0.52 after a day, 0.36 after two). Period isn't anchored: the buoy's peak period runs about 2 s over the model's and the gap doesn't last (gone in 12 hours). No buoy, no change. The buoy log keeps comparing against the model's own height. Not in the backtest: no archive of buoy readings to hand.
- R-S12 Surge off the walls (2026-12-10). Where the tide is up against vertical concrete, swell bounces back across the water instead of running up a beach, so for calm water the height at the beach counts × (1 + walls × share), share going 0 at 0.2 m above mean sea level to 1 at 0.8 m (the top quarter of tides), and the clean-waves credit (R-S8) goes as the share comes in: long, clean swell is what bounces best. Notes "surge off the walls" when it adds 0.15 m or more. Clovelly has walls 0.7 (concrete both sides of the inlet; engineering tables give 0.7–0.9 of a wave back off a vertical wall). Why: on 10 Dec 2026 (1.6 m SSE at 11 s on the buoy, high tide at 9am, an offshore) Clovelly scored 87 while the inlet was a washing machine, throwing swimmers about, with swell washing over the concrete; lifeguard heights can't show it (no tide effect in their reports). That morning goes from 87 to 67. Replay of Nov 2025 to Mar 2026: Clovelly −2.8 on average, 5+ points off in 89 of 453 sessions; with R-S10, Clovelly leads 244 sessions instead of 354, and 9+ sessions 136 → 128.
- R-S2 Tamarama: one step stricter (NO at Hb > 0.9 m). [Hazard 8; highest rescue rate, S2]
- R-S3 Clovelly swim: NO only when **Hs > 2.5 m from SE/E** (inside-bay Hb > ~0.8). Randwick lifeguards logged Clovelly as "rough" at a 2 m report. [S52] Beachsafe calls it the quietest patrolled beach [S4].
- R-S4 Snorkel at Clovelly: Hs < 1.0 m → +25; 1.0–1.5 → 0; 1.5–2.0 → −25; >2.0 → NO. [HEURISTIC; S46 says visibility holds with surge; S52 says rough at 2 m]
- R-S5 Gordons Bay: NO when the modelled wave height in the bay (Hb, from each swell train's direction and period) is over its swim limit, 0.6 m, shown as "waves in the bay". [HEURISTIC; "do not enter the water if there are waves in the bay", S44] Until 2026-11-23 it was NO whenever the offshore Hs was over 1.2 m from NE/E/SE, whatever the period; on 23 Nov that ruled the bay out all day for 1.2–1.3 m ENE wind swell at 7 s, while the cam showed the middle of the bay calm with only surge on the rocks at the edges, and Hb was 0.5–0.6 m.
- R-S6 Little Bay snorkel: Hs < 1.0 → +15; > 1.8 → NO ("higher waves break at the bay entrance", S9). [HEURISTIC]
- R-S7 Any location: IF swell_period ≥ 12 s → multiply Hb by 1.3. Long-period groundswell wraps into bays and adds surge. [HEURISTIC; the NSW hazardous-surf warnings use height **and** period, S64]

### 4.3 Surf rules (where surf is a slot activity)
- R-SU1 Bondi South works IF dir is SSE–S (135–200°) AND 0.6 ≤ Hs ≤ 2.5 AND wind is NNW–NW or < 10 km/h. [S1, S18, S19]
- R-SU2 Maroubra works IF dir is NE–SE (30–150°) AND 0.5 ≤ Hs ≤ 2.5 AND wind is W/NW/SW or < 10 km/h. Prefer Maroubra over Bondi in E swell; prefer Bondi in S swell. [S7, S14, S15, S24]
- R-SU3 Bronte works IF dir is E–SE AND 0.8 ≤ Hs ≤ 2.5 AND wind is W/WNW. A S wind is tolerable at the reef. Rising tide +5. [S21]
- R-SU4 Coogee works only IF dir is E AND Hs ≥ 1.5. [HEURISTIC, S6, S23] Malabar left only IF SE AND Hs ≥ 2. [HEURISTIC, S8]
- R-SU5 Tamarama: never during patrol hours (boards banned) [S2].
- R-SU6 Surf period (added 2026-11-09): read the longer of the swell period and the whole sea's period. The forecast's swell partition (MeteoFrance) reads about 3 s short of the peak period on groundswell days. On 11 Apr 2024 (6–8 ft barrels at Bronte) it read 6.8 s, against 9.3 s for the whole sea and a 9.65 s ERA5 peak. [research/surf-history.md]
- R-SU7 Offshore wind for surf (added 2026-11-09): judge an offshore of 8 km/h or more against the breaking-wave speed c = √(g·Hb/0.78), with r = offshore component ÷ c. Full points up to r 0.8, then 0.85 at r 1.3, 0.6 at 2, 0.35 at 3 and 0.25 from 3.5. Gusts are judged the same way: ×0.85 from 3c and ×0.7 from 4c. Anything ≥45 km/h, or gusting ≥70, gets 2 points. The physics says offshore wind holds waves up and makes them plunge, and that strong offshores don't spoil the wave's shape. What they spoil is catching the wave, and bigger, faster waves tolerate more. The breakpoints are judgement, tuned on the backtest. Cross-shore and onshore scoring is unchanged. [research/offshore-wind-surf.md]
  - Backtest against 39 dated days since 2023, with R-SU6 and R-SU7 together:
    - Good days: median 5/10 → 7, and 2 → 5 reaching 8+.
    - Maroubra on 12 Apr 2026 (4–6 ft, W 21 gusting 49): 7 → 9.
    - High-confidence blown-out days: still 1–4.
    - Days with a break at 8+: about 9 a year → 28.

- R-SU8 Reefs and bombies (added 2026-11-09): Ben Buckler (expert), Clovelly Bombie (advanced), Wedding Cake Island (expert), Lurline Bay (advanced), Malabar (advanced) and Mackenzies (intermediate). Each has a `level`, a `min_hs` at the break (none for Mackenzies), the swell range it breaks on (`works_from`), and where known a best tide. Below 0.7× min it's not breaking; up to min it's only just breaking; from min to max it gets full size points with groundswell (11 s+), less at 9–11 s, and little under 9 s. Swell from outside its range scores as nothing. A best tide is ±3 points of quality. The bombies and the Malabar point have their swell window measured at the pin, not walked back to the shore. Ben Buckler and Wedding Cake are out past the drains, so rain there is a warning, not a closure. Advanced and expert breaks never make the session's surf call, the event's top 3 or the calendar. Pros-only slabs (Cape Solander, Voodoo, Honeycomb) and unnamed spots are left out. Maroubra's north point is left out: two rounds of searching found no dated session that names the point itself. Maroubra (north end) is scored instead. It's the "Dunny Bowl" corner: intermediate, a touch smaller than the open beach, and sheltered from N–NE wind (`wind_shelter`, which scores that wind at half strength). Its sand is stripped by big winter S swells, which the model can't see. [Wannasurf Sydney South, Surf-forecast, research/surf-history.md, research/eastern-reefs-dated.md, research/maroubra-north.md]
  - Checked against dated sessions (mostly a local's daily filmed surf check, 2023–2026):
    - Clovelly Bombie: 8, 8, 8 on its three good days. The forecast had E swell each time, as Wannasurf says.
    - Wedding Cake: 5–8 on good days. The outer bank needs far more swell than the inside "Southie".
    - Malabar needs a big swell, E round to S. Dated good days had 2.6–4.6m at the pin. Two of them score 1 because rain closes it on water quality, which is deliberate.
    - Mackenzies is best at low tide in a solid S swell. Its good days have a median of 7 and its so-so days 5.
    - Maroubra (north end): on ten dated north-corner days, good days have a median of 6 and the flat day 2. Two of the three poor days score 6–7: one fell when ABC reported the corner's sand stripped (Aug 2024), and the other we can't explain. In a N–NE wind of 12 km/h or more it scores 1–3 points above the open beach.
  - Backtest 2023-01 to 2026-11, days a year at 8+: Ben Buckler 1.3, Wedding Cake 1.6, Clovelly Bombie 2.9, Lurline 2.9, Malabar 2.6, Mackenzies 13, Maroubra (north end) 15. The original four breaks are unchanged.

- R-SU9 Pros-only spots (added 2026-11-10, research/pro-spots-dated.md). Scored so people know when to go and watch, never the surf call or the calendar (level "pro", tagged "Pros only", each with `watch_from`):
  - Cape Solander ("Ours", Kurnell): an E swell 2m+ at the break, 45–160°, high tide. Watch from the whale-watching platform.
  - Queenscliff Bombie: a big E swell only, 3m+ at the break, 60–130°.
  - Deadmans (under North Head): S and E both work, 2m+, high tide, out of the S–SW wind.
  - Long Reef Bombie: S–SE swell 2.5m+.
  - Ben Buckler and Wedding Cake Island stay "expert" and now have watch-from spots too.
  - Backtest against dated sessions:
    - Cape Solander: good days 6, 7, 8 and 8.
    - Queenscliff Bombie: 1 on every big S swell that only "tickled" it, and 7 on the E swell of 5 Aug 2025.
    - Long Reef Bombie: its good day 8, its poor day 2.
    - Deadmans: the ridden day 7, good days 5–6, and most so-so days 1–3, after facing it ENE (sheltered by North Head).
  - Days a year at 8+: Solander 2.3, Queenscliff Bombie 0.4, Long Reef Bombie 0.2, Deadmans 3.1.
  - Still left out: Voodoo (Bate Bay, outside the region's swell, one dated session), Honeycomb (part of Lurline Bay), Diamonds and Diggers Rights (no dated sessions), Kelso Beach (no location), Lighthouse Rights (no pin).

- R-SU10 Not checked yet (added 2026-11-10). Breaks set up from the surf guides alone, with too few dated sessions to check them against. They're scored and shown, tagged "Not checked yet", and kept out of the surf call and the calendar (`checked=False`) until real days back them up:
  - Eastern: Diamonds (pros only, Diamond Bay) and Voodoo (pros only, Bate Bay, faces S).
  - Northern: Diggers Rights (pros only), Turimetta and Little Avalon (advanced), the Wedge (advanced, the north end of Whale Beach, measured at the pin), and Bungan, Bilgola and Whale Beach (intermediate).
  - Days a year at 8+ over the archive: Diamonds 5.4, Voodoo 2.1, Diggers Rights 0.2, Turimetta 6.6, Little Avalon 5.6, the Wedge 3.1, Bungan 5.0, Bilgola 7.4, Whale Beach 8.7.

### 4.4 Rain / water-quality rules
- R-R1 IF the Beachwatch API `pollutionForecast` for the site = "Likely" → NO. = "Possible" → −10. Beachwatch calls "Possible" "usually suitable for swimming", with caution for young children, the elderly and people with some health conditions (its advice: consider waiting), so it's a nudge between two otherwise equal beaches, not a ruling (was −30 until 2026-11-15, more than heavy rain). [S12, S60]
- R-R1a Beachwatch's forecast comes out around 6am, after the morning session has started and its call has frozen. A session that started today and was called without that forecast is called again, once, on the first run that has it, and that call is the one kept. [S12]
- R-R2 Fallback when the API fails, using the per-site thresholds in §3.1 [S10]:
  - IF rain24 ≥ "often" threshold → NO.
  - IF rain24 ≥ "occasionally" threshold → −25.
  - IF rain in the previous 24–48 h ≥ "often" threshold → −15 (1-day rule).
- R-R3 Poor-graded sites (Coogee; Malabar until confirmed Good): IF rain72 ≥ 5 mm → NO. IF rain72 ≥ 1 mm → −20. [S10 Poor = up to 3 days]
- R-R4 Snorkel visibility: IF rain48 ≥ 10 mm → Clovelly and Gordons snorkel −20; IF rain48 ≥ 20 mm → snorkel NO. [S10 thresholds + S63]
- R-R5 Pools inherit the adjacent beach's rain rule. Icebergs/Bondi; Bronte Baths/Bronte; Giles, Ross Jones, Wylie's and McIver's/Coogee; Ivor Rowe/Coogee; Mahon/Maroubra. [HEURISTIC]

### 4.5 Temperature / upwelling / bluebottle rules
- R-T1 IF wind_dir is NE (20–70°) with daily mean ≥ 15 km/h on ≥ 3 of the last 4 days → expect SST −2 to −5 °C below Open-Meteo's offshore SST (the model at ~8 km may lag) → −10 for all swim slots and add a note "cold upwelling likely". [S16, S17]
- R-T2 Warmth on slopes, no steps (2026-12-09; replaces +5 over 22° and the air bands 26/23/21/19/17). Air (the warmth the day is heading to: mornings count up to 1pm, evenings the afternoon, both 3° under): 0 at 20°, +2.5 a degree to +15 at 26°; below 20°, −2.5 a degree to −15 at 14°. Water, straight lines between (14°, −15), (16°, −10), (18°, −3), (19°, 0), (21°, +5), (23°, +10): NOAA's Coastal Water Temperature Guide puts most people's comfort at 21–26°; World Aquatics requires wetsuits for races under 18° and won't race under 16°; cold shock is worst at 10–15° (Tipton, Extreme Physiology & Medicine 2014). On a hot day cold water is refreshing: its cost shrinks by up to half, from air heading to 24° up to 28°+. Warm water's bonus is the same whatever the air, so warmer water always scores higher. Weather tops out at 25 (air 15, water 10). Why: 21.9° and 22.1° water were a whole rating apart (Shelly 10, the east 9 on Sun 13 Dec 2026). [NOAA CWTG, World Aquatics, PMC4052348]
- R-T4 Air anchored to BOM's town highs (2026-12-09). Each run reads BOM's 7-day town forecasts from its public FTP (IDN11060.xml) and moves each day's air temperature, land and beach alike, by BOM's high (Bondi for the east, Mona Vale for the north) less the model's 9am–5pm land high, capped at ±6°. The model keeps the hour-by-hour shape (when the sea breeze comes in); BOM sets the level. No BOM, no change. Why: on 9 Dec 2026 the model had the coast at 24.8° (an evening shown as 22°) while BOM had Bondi at 28° and Sydney at 29°; the models split from ECMWF's 23° to GFS's 31°. On the same run Monday 14 Dec went the other way: model 42.5°, BOM 37°. Not in the backtest: there's no archive of BOM's town forecasts.
- R-WX1 Rain on a slope (2026-12-09; replaces −8 at 40–60% and −20 at 60%+). The chance of rain costs nothing at 20% and the full 20 at 60%, in a straight line; rain in the forecast hour costs the full 20 by 0.5mm. The bigger of the two counts. "Rain about" is still noted at 60% or 0.5mm.
- R-WX2 Cloud by the sunshine it blocks (2026-12-09; replaces −5 at 85%+ total cloud). Open-Meteo's low, mid and high cloud overlap at random, with high cloud (thin cirrus) counting for 0.3 of its cover. The sunshine lost follows Kasten and Czeplak (1980): 0.75 × cover^3.4, so partly cloudy takes little and only a near-full sky takes much. A full grey sky costs 8, and a hot day halves that (from air heading to 24° up to 28°, like cold water in R-T2). Without layers, the total cloud stands in. Why: Sat 13 Dec 2026, which BOM called partly cloudy with 8+ hours of sun, lost 5 for 10 hours because high cloud took the total past 85%.
- R-B1 Bluebottle risk, Nov–Mar, next day after NE or S/SE onshore wind ≥ 20 km/h:
  - Maroubra −20 (24% next-day risk after NE)
  - Coogee −10
  - Bronte south and Tamarama −10
  - Clovelly −3 after NE, −8 after S (4% / 12%)
  - Pools −0 (minor)
  - IF wind ≥ 30 km/h, double the penalty.

  [S25, S56]

### 4.6 Tide rules (pools mainly)
- R-P1 Wylie's: IF |time to low tide| ≤ 3 h → +15; IF within 2 h of high tide AND Hs ≥ 1.5 → −20. [S39]
- R-P2 McIver's: low tide +10. High tide AND Hs ≥ 1.5 → −20. Eligibility: women and children only. If the user is not eligible, exclude it. [S40]
- R-P3 Ross Jones, Mahon, Giles, Icebergs: IF within 3 h of high tide AND Hs ≥ 1.5 (SE/E/S) → −20. IF Hs ≥ 2.5 at high tide → NO ("unsafe in very high seas", waves over the walls). [S36, S38, S41, S43; HEURISTIC numbers]
- R-P4 Ivor Rowe: only within ±2 h of low tide; otherwise NO. [S42]
- R-P5 Giles: mid tide AND Hs < 1.0 → +15 (snorkel-friendly). [S38]
  - Since 7 Dec 2026, the tide only costs Giles points at low tide (within 1.5 h; too shallow) or when Hs ≥ 1.0. High tide in a small swell is fine. Field report: a swimmer found it "glorious" 4–6pm on Fri 4 Dec 2026, at high tide with 0.5 m of swell at 4–5 s. The bot had docked those hours 10 for the tide. [FIELD; S38 says mid–high is "fun but wavy"]
- R-P6 South Maroubra Rockpool: very low tide → NO (may be empty). [S10]
- R-P7 Cleaning days:
  - Icebergs Thursday → NO (unless a summer Thursday with a favourable tide; treat it as NO).
  - Bronte Baths Wednesday → NO within the 4 h before low tide.
  - McIver's Tuesday → NO.
  - Ross Jones Monday → NO.

  [S35, S36, S40, S41]
- R-P8 Opening hours: Wylie's 7am–7pm (1 Oct–12 Apr) / 7am–5pm; McIver's 7am–7pm (Oct–Mar) / 7am–4pm. Weekday early-morning slots before 7am → NO for these two. [S39, S40]
- R-P9 Clovelly: big high tide (king tide) floods the concourse. Minor −5 for access only. [S65]
- R-P10 Bronte (surf): rising tide +5 [S21]. Bondi South: mid, rising tide +5 [S19].
- R-P11 Closed for works (added 2026-11-13): a pool shut for repairs is out for every session in the council's dates (`Pool.closed_for`), set by hand from the notice. Wylie's Baths: closed 3 Nov 2026 for wall repairs to stop it draining at low tide (the kiosk stays open); expected to reopen Tue 8 Dec 2026, so the last closed day is 7 Dec (the end date counts as closed). If the works run over, move the end date. [Randwick City Council, Wylie's Baths Pool Maintenance Works]
- R-P12 A pool's best tide only ever costs points (2026-11-30). The right tide adds nothing; the wrong one costs 10 (low or mid-tide pools) or 5 (Mahon's mid-to-high "wave pool"), on top of the high-tide swell penalties in R-P1 to R-P3. The right tide doesn't make a pool swim better than a calm beach, but the wrong one can make it worse. Before, the right tide added 10 (5 for Mahon), so on 3 Dec McIver's at low tide beat Clovelly 90 to 88 on the tide alone. A pool now tops out at 90 (9/10); a beach can reach 100 with snorkelling. The +15/+10 figures in R-P1, R-P2 and R-P5 are superseded by this.
- R-SC1 A perfect hour is 100 (10/10) at any beach or pool (2026-12-09). Every hour starts at 45; beaches add up to Calm water 15, Wind 15 and Weather 25, pools Calm in the pool 15, Wind 15 and Weather 25 (R-T2). Water quality, a pool's tide and Extras (bluebottles, a cleaning day) only take points away. Snorkelling is a label only: "good snorkelling" and "murky for snorkelling" are notes, worth no points (a different activity; it doesn't make the swim nicer). This supersedes the snorkel points in R-S4, R-S6, R-R4 and R-P5, and the 9/10 pool ceiling in R-P12. Pools also lost a flat 5 for any wind that wasn't offshore (it applied to a 3 km/h breeze, on top of the chop). Why: before, an ordinary beach topped out at 95 and a pool at 90, so neither could be a 10; Mahon Pool on 10 Dec 2026 showed bars of 8–10 and a 6. Replay of Nov 2025 to Mar 2026 (453 sessions): about half up one rating, 38 up two, none down; 10/10 5 → 11, 8+ 162 → 220, 9+ (the calendar, unchanged at 9+) 71 → 113; the best pool averages 68 (was 55) and leads 30 sessions (was 7). Mahon, Thu 10 Dec 6–8am: 68 → 78 (the 1.2m swell still costs 5 at the tide from 7am). Revised the same day: the first version started every hour at 50 with Weather 20, which let calm and still alone make 80 (Mon 2 Nov 2026, a glassy 20° morning with 19.7° water, became an 8). Weather now carries more, so a cool day can't be glorious. Scores and bars are rounded down, never up: 89.6 is an 8, and a bar is 10 only when that part lost nothing. Replay of Nov 2025 to Mar 2026: 10/10 5 → 2 (23 Dec midday and 11 Feb morning at Clovelly), 8+ 162 → 207, 9+ 71 → 115, Mon 2 Nov back to 7. Scores keep a tenth of a point before they're rounded down (99.97 is 100; 89.6 is 89), and the Wind part is no longer rounded to a whole point. Rain and cloud on slopes (R-WX1, R-WX2) and chill from 11 km/h (R-W8) leave last summer with the same two 10s, 8+ 207 and 9+ 123.
- R-SC2 The weather sets how good a swim can be (2026-12-21). A swim or pool hour can't score past 65 + 1.4 × the Weather part (R-T2, R-WX1, R-WX2): 65 (a 6) when the weather adds nothing (air heading to 20°, water 19°, sun, no rain), 100 at full weather, 54 (a 5) for that day under a full grey sky, 45 for a rainy one. Calm water and wind still take their shortfall off below that. Why: the score was a sum, so perfect calm water and no wind (30 points) carried a day whose weather did nothing to a 7, and a cold grey one to a 6; calm and still make a swim possible but aren't a reason to go. Replay of Nov 2025 to Mar 2026 and Nov to 20 Dec 2026 (603 sessions): 105 change rating, about one down each; 9+ 154 → 131, 8+ 273 → 256, 7+ 384 → 350. The 8s that drop are sunny but cool (water 20–21°, air heading to 21–23°) or partly cloudy. Rainy calm days fall furthest: Clovelly 15 Feb 2026, 92% rain under a full sky, 52 → 33. 60 + 1.6 × Weather was also tried: it also took sunny 23° mornings with 21° water from 8 to 7 (8+ 273 → 234).

### 4.7 Patrol / time-slot rules
- R-PT1 Weekday early morning (before ~7am) and evening (after 7pm): no patrols anywhere. Prefer low-hazard locations: Clovelly (2), Little Bay (2), Gordons (2), Malabar (3), Coogee (4) [S4–S9]. Then apply exposed beaches (hazard ≥6) −15. [Beachsafe hazard ratings] **Removed 2026-11-06**: no points are taken off for unpatrolled hours; the bot no longer scores patrols.
- R-PT2 Clovelly has lifeguards every day, sunrise to sunset, all year (since 2024) [S33]. Coogee and Maroubra 7am–7pm in daylight saving, 7am–5pm otherwise [S34]. Bondi year-round [S1]. Tamarama late Sept–Apr [S10]. Bronte Sept–May [S10]. Gordons, Malabar and Little Bay are unpatrolled [S10].
- R-PT3 Summer weekday evening (Oct–Mar): assume a 28–37 km/h NE sea breeze from mid-afternoon to sunset or later [S26]. Apply R-W6 automatically even if the model under-forecasts. This favours Bondi North, Clovelly and pools over Gordons, Little Bay and Bronte. [DERIVED]
- R-PT4 Weekend daytime: patrol bonus +5 at patrolled beaches. SLSC volunteers are on duty on weekends and holidays, late Sept–April [S34].
- R-PT5 Unpatrolled label (added 2026-12-01). A spot Beachwatch lists as "not patrolled" carries an "Unpatrolled" tag on the site. It's only a label: it's scored as usual and can still lead a session (Gordons Bay is unpatrolled and a favourite), so people make up their own minds. [Beachwatch site details, PatrolDescription]
- R-H1 Sheltered waters (added 2026-12-01). A beach is on the ocean or on one of four sheltered waters: Sydney Harbour (with Middle Harbour), Pittwater, Botany Bay or a lagoon. Sheltered spots get no ocean swell, no bluebottles, and never lead a session or go in the calendar; the site shows each water behind its own opt-in tick, only in the region that has it.

- R-LG1 Lifeguard reports (added 2026-11-09). Randwick Council's lifeguards post a report for each beach they patrol each morning, about 6:45–8:30am: beach status, summary, wave height, rips, bluebottles, water temperature and a free-text description. It is published as an RSS feed [S-LG]. The feed currently covers Clovelly, Coogee and Maroubra, and the reports page also lists Little Bay. A beach's item stays in the feed until its next report, so a report from an earlier day is ignored. The rules apply to today only:
  - Beach status "Closed" → NO for that beach for the rest of the day, with the reason "closed by lifeguards". Its ocean pools are scored as usual.
  - Bluebottles sighted → the beach's R-B1 penalty applies whatever the wind, with the note "bluebottles reported".
  - "None sighted" → R-B1's wind-based penalty is dropped.
  - Wave height is logged next to the swell model's height at that beach and hour, for calibrating exposure (§4.2). On 9 Nov 2026, with a 2m south swell, the lifeguards had 2m at Coogee and "+2m" at Maroubra; the model had 0.9 m and 1.2 m.
  - Water temperature: see R-LG2. Wave height and water temperature are logged next to the models' figures, for calibration.
  - Rips and the description are shown only.
- R-LG2 Measured water temperature (added 2026-11-12). The marine model's sea temperature is a cell offshore, and it misses cold water that a southerly or an upwelling pushes onto the beaches. On 12 Nov 2026 the model had 20°C; the lifeguards had 17°C at Coogee, 19°C at Clovelly and 20°C at Maroubra. For today's hours, the middle of the region's lifeguard readings replaces the model's figure (readings outside 10–30°C are ignored). It drives the "cold water" note, the warm-water bonus, the warm-day rule and spear's water-temperature part, and the site labels it "lifeguards". Later days keep the model. Spear's "sea has cooled" check (R-SP) compares the model with itself, so a lifeguard reading never counts as a sudden drop. The lifeguard log keeps each reading next to the model's figure, so the model's usual bias can be measured and later corrected.
- R-RF1 Forecast rain is a vote (added 2026-11-12). Rain still to come comes from eight models (ECMWF IFS, ECMWF AIFS, ICON, GFS, UKMO, GEM, JMA, Météo-France), not one. Each 9am-to-9am rain day gets the third wettest model's total, so it takes three models agreeing to call a day wet. It's spread over the hours the way the models' average has it. Rain that's fallen still comes from the BOM gauges, with the six-model 75th percentile as the fallback. Backtested on Sydney Airport's gauge, Aug 2024 to Oct 2026: the vote caught 59–61% of 10mm days against 42% for the single default model, for about the same false alarms. Prompted by 13 Nov 2026, when the default model's 14mm (ECMWF, GEM agreeing; five models under 2.5mm) took Saturday's Clovelly from 9 to 6. [research/rain-forecast-verification.md]
- R-LG3 Council closures (added 2026-11-12). Northern Beaches Council shows a live status for each beach and rockpool on its own listing pages: "open", "check at location" (usually unpatrolled that day) or "closed", with a short message. The bot reads both pages hourly. "Closed" → NO for that spot for the rest of today, with the reason "closed by council" (storms still say storms). It covers swell closures, pollution, damage and rockpool cleaning. "Check at location" changes nothing. Names are matched without "Beach", "Rockpool" or "Baths". Surf breaks aren't affected: a closure is for swimmers. No other council in the area publishes one; Randwick's lifeguard reports (R-LG1) do the same job there.
- R-LG4 Wave buoys (added 2026-11-12). Measured waves, near real time, from the Australian Ocean Data Network (no key): Manly Hydraulics Laboratory's Sydney buoy, about 11 km off Long Reef in ~90 m of water, and the IMOS Collaroy–Narrabeen buoy, about 1 km off Narrabeen in ~11 m. Readings arrive about 1–2 hours late. The site shows the region's own buoy (Sydney for the eastern suburbs, Narrabeen for the northern beaches) on today's sessions while the reading is under 3 hours old, next to the forecast swell. The scores use it to anchor the swell (R-S11). Every 3 hours a reading is logged next to the model's offshore height, swell period and direction for 30 days, to check the model (on 12 Nov 2026 the buoy had a 14.8 s groundswell under the model's 6 s wind swell). The Narrabeen buoy is close enough to the beach to calibrate the northern beaches' exposure against.
- R-LG5 The lifeguards' wave height sets today's (2026-12-10). Where a lifeguard report gives a wave height, it's put on the model's scale (÷ 1.57: they report the breaking face and the bigger sets, 1.57x the buoy-scaled model on average over 84 reports) and set against the model's height at the beach at the hour they reported. That ratio, kept within 0.5–3x, scales the beach's height for every hour of today, so the model's shape (tide, surge, a swell easing or building) stays and their report sets the size. Tomorrow is the model's again. The lifeguard log still compares their height with the model's own. Their "dangerous" isn't used: it's a judgment, and it would be all or nothing. Why: on 10 Dec 2026 Clovelly's lifeguards reported 1.5 m (5 ft) at 8:34am against the model's 0.5 m; a swim that morning was "not amazing, getting in and out a little tricky, nothing too hairy". With the surge (R-S12) it scored 67; with their height it's 50, a 5. Counting the surge toward the swim limit was tried and dropped: it would have ruled that morning out.

### 4.9 Spearfishing (both regions; added 2026-11-11)
Spots, rules and conditions research: research/spearfishing-spots.md, research/spearfishing-conditions.md and research/spearospotter-notes.md. Code: bot/src/beach_bot/spear.py (scoring) and spearspots.py (the spots).
- R-SP8 Each spot's reef comes from the NSW seabed survey (scripts/build_spear_reefs.py → spear_reefs.json). Around the shore entry, depth and slope are sampled every 30 m out to 400 m from NSW Marine LiDAR 2018 (5 m grid), and reef or sand from NSW Marine Habitats. The pin goes on the nearest reef at 3–15 m. Around it (150 m) the card shows the depth range (10th–90th percentile) and whether it's reef, reef and sand, or mostly sand, and "with drop-offs" when 30%+ of it is steeper than 10°. Surge (R-SP2) is worked out at the median reef depth there. The swell windows are measured at that pin.
- R-SP0 Only spots where it's legal to spear from shore are listed (checked against the live DPIRD closures and aquatic reserve pages on 2026-11-11). Closed waters aren't shown at all, so the site doesn't repeat the rules or protected-species lists: they're implied by what's listed. Also left out: Diamond Bay and Turimetta Head (sewage outfalls), Magic Point (grey nurse shark habitat; legal, but don't) and Bare Island (closed to visitors until about late 2027).
- R-SP1 Visibility (40% of the score) is predicted in metres: `base[water] × exp(−0.009 × swell memory) × exp(−0.0044 × rain index) × season`.
  - Base, for a calm, dry day: 8.1 m on the open coast, 6.2 m in a bay (Botany Bay, Broken Bay) and 5.7 m in the harbour.
  - Swell memory: the most swell energy at the reef (height² × period, summed over the trains) in the last 72 h, each hour fading with a 24 h half-life as the stirred-up sand settles.
  - Rain index: a week of rain, each day back counting 0.6 of the one after. Spots by a lagoon, estuary or drain, and the bays and harbour, take it 1.75× harder. A 100 mm week caps those spots at 3 m.
  - Season: ×1.15 June–September and ×0.93 December–February.
  - The base, rain and season numbers are fitted to the Reef Life Survey's dated visibility readings (331 site-days on 204 dates, 2009–2025; bot/scripts/fit_spear_vis.py). Held out a year at a time, it ranks visibility with Spearman 0.41, mostly from the open coast being clearer than the bays and the harbour. The surveys only run on calm days, so the swell term comes from the pilot instead (open coast: 10 m after a small three days, 6 m after 3 m offshore).
  - The bar: 3 m is 0, 5 m 0.3, 8 m 0.6, 12 m 0.85 and 15 m+ full marks. A normal 5–10 m Sydney day is a 3–7, and it takes about 12 m for an 8.
  - The site shows a band, not metres: under 4 m murky, under 5.5 m fair, under 7 m good, 7 m+ clear (a calm, dry open-coast day). The metres are scuba survey divers' horizontal readings on calm days; spearos judge from the surface (can you see the bottom, and how clearly), which reads lower, and there's no one way to measure it. A spearo said 8 m sounded far too generous (Dec 2026). Field reports by band would calibrate it.
- R-SP2 Surge (25%): how far the water swings back and forth on the bottom at the spot's dive depth, Hs / (2 sinh(kh)) from linear wave theory, each train added as energy. 0.4 m or less is full marks, 0.8 m 0.6, 1.2 m 0.3 and 1.8 m+ 0. Long-period swell surges harder: 1 m at 12 s moves the water about 1 m at 8 m deep, and 1.2 m at 7 s about 0.6 m.
- R-SP2a Entry: waves breaking at the entry (the swimming-beach breaker formula, on the swell at the reef) over 1.0 m at a rock-platform entry or 1.5 m at a sheltered one rule the hour out. Both limits drop a fifth for 12 s+ groundswell.
- R-SP3 Runoff: a lagoon mouth (Narrabeen Head) is a no-go for 72 h after 30 mm. The harbour (Camp Cove) is a no-go for 72 h after 20 mm. A note says bull sharks are more likely after 20 mm in 48 h at lagoon, estuary, bay and harbour spots; it doesn't change the score.
- R-SP4 Tide (10%): bay and harbour spots want the incoming tide (the clean water coming in; the ebb carries the runoff, and after 20 mm it scores 0.2). Spots with a rock exit want high tide. Others prefer high slack.
- R-SP5 "May be murky down deep": clear on the surface and milky a few metres down. It's flagged, not scored, when any of these holds:
  - the swell memory is still 2.5× what today's swell would stir up, after a solid swell (sand still settling);
  - 2+ days of NE wind and the sea 1.5° colder than three days ago (cold upwelling);
  - 20 mm+ of rain one to six days ago at a spot by an outlet (old runoff).
  - It can miss: a replay of 7 Nov 2026 (milky at 3 m on the northern beaches, fine on top) flags nothing. The swell was small and short-period and it was dry, so cold water pushing in along the bottom, which the surface temperature can't see, is the likeliest cause.
- R-SP6 Wind (15%, chop and drift: halved by a spot's wind shelter, ×0.7 onshore, ×0.6 for 30 km/h+ offshore, ×0.7 for a 2 km/h+ current), light (5%, sun height and cloud) and water temperature (5%, comfort in a 5 mm suit).
- R-SP7 Visibility and surge set the ceiling: the score is the weighted parts × min(1, 0.4 + 0.8 × the lower of the two), so a glassy, sunny day in 3 m of visibility is still a poor dive. 8/10 is worth it on the site. Spearfishing never goes in the calendar. Spots tagged Experienced (long swims, jump entries, exposed points) or Not checked yet are scored and shown but never make the session's call.

### 4.8 Tie-break
- R-TB1 After all rules, IF Clovelly's score ≥ (best score − 5) AND Clovelly is not "NO" → pick Clovelly. (User preference. A 5-point tolerance acts as a soft tie.)

---

## 5. Gaps and conflicts

1. **No published swell numbers for "too rough to swim/snorkel"** at any of these locations. All the Hb limits and k coefficients are heuristics, ranked from the sourced exposure statements. Calibrate them against Randwick and Waverley lifeguard daily reports, which give wave height per beach; Randwick's showed "Clovelly 2 m rough" [S52].
2. **Bondi orientation**: Beachsafe says the beach "faces southeast" [S1]; Swellnet says "nearly dead south" [S14]. Using ~150°.
3. **Clovelly orientation**: Beachsafe says SE-facing [S4]; UNSW calls it south-facing [S25].
4. **Best swell direction disagreements**:
   - Tamarama: NE (surfnerd) vs SE (surf-forecast) [S20].
   - Bronte: E vs SE [S21].
   - Maroubra: NE (surf-forecast) vs E/NE/ESE (Surfline) vs NE–S (surfnerd) [S24].
   - Bondi: S (surf-forecast) vs SE (surfnerd) [S18, S19].
5. **Southerly busters per year**: ~5 [S27] vs ~10 [S28].
6. **Patrol seasons**:
   - Clovelly: the Beachwatch report says late Sept–Apr, but it predates May 2024. Council lifeguards are now year-round [S33].
   - Tamarama: "late Sept–Apr" [S10] vs "year round" [S2].
   - Council websites (Randwick, Waverley) block automated fetching (Cloudflare), so hours come from search snippets and news. Verify manually.
7. **Beach grades change yearly.** Coogee is Poor in 2022-23 and 2026. Malabar was Poor in 2022-23 and had improved by 2026 [S10, S54]. Prefer the live API over hard-coded grades.
8. **Gordons Bay shelter**: one source says the bay stays calm "even when the open coast is rough" [S45b]; another says it is "quite exposed" [S44]. The rules use the cautious view.
9. **Mahon Pool exposure**: one reviewer says "open to the south-westerly swell" [S43]. SW swell does not reach this east-facing coast, so this is likely a mistake for S/SE swell.
10. **Not found**: cleaning days for Giles and Mahon; Bondi Icebergs fee and hours; an official free Fort Denison tide API; Beachsafe API terms (the `/api/v4/beach/{slug}` endpoint used here is undocumented).

---

## Sources
- [S-LG] Randwick City Council lifeguard reports, RSS feed: https://www.randwick.nsw.gov.au/integration/feeds/lifeguard-reports (the reports page links to it; read 2026-11-09).

- **S1** Beachsafe (SLSA), Bondi Beach: https://beachsafe.org.au/beach/nsw/waverley/bondi-beach/bondi-beach (data read via undocumented JSON https://beachsafe.org.au/api/v4/beach/bondi-beach)
- **S2** Beachsafe, Tamarama: https://beachsafe.org.au/beach/nsw/waverley/tamarama/tamarama (JSON /api/v4/beach/tamarama)
- **S3** Beachsafe, Bronte: https://beachsafe.org.au/beach/nsw/waverley/bronte/bronte (JSON /api/v4/beach/bronte)
- **S4** Beachsafe, Clovelly: https://beachsafe.org.au/beach/nsw/randwick/clovelly/clovelly (JSON /api/v4/beach/clovelly)
- **S5** Beachsafe, Gordon's Bay: https://beachsafe.org.au/beach/nsw/randwick/clovelly/gordon-s-bay (JSON /api/v4/beach/gordon-s-bay)
- **S6** Beachsafe, Coogee: https://beachsafe.org.au/beach/nsw/randwick/coogee/coogee (JSON /api/v4/beach/coogee)
- **S7** Beachsafe, Maroubra: https://beachsafe.org.au/beach/nsw/randwick/maroubra-south/maroubra (JSON /api/v4/beach/maroubra)
- **S8** Beachsafe, Malabar/Long Bay: https://beachsafe.org.au/beach/nsw/randwick/malabar/malabar-long-bay
- **S9** Beachsafe, Little Bay 1 & 2: https://beachsafe.org.au/beach/nsw/randwick/little-bay/little-bay-2-2
- **S10** NSW Beachwatch, State of the Beaches 2022–23, Sydney region (per-beach rain thresholds, grades, patrol notes, grade definitions): https://www.environment.nsw.gov.au/sites/default/files/state-of-the-beaches-2022-23-sydney-region-230279.pdf
- **S11** NSW Beachwatch, State of the Beaches 2023–24 statewide summary: https://www.environment.nsw.gov.au/sites/default/files/state-of-the-beaches-2023-24-statewide-summary-240249.pdf
- **S12** Beachwatch public API: https://api.beachwatch.nsw.gov.au/public/sites/geojson ; terms and schedule https://www.beachwatch.nsw.gov.au/waterMonitoring/beachwatchDataFeeds ; guide https://www.beachwatch.nsw.gov.au/assets/documents/public-api-documentation.pdf (checked 2026-11-15)
- **S13** Data.NSW Beachwatch dataset (CKAN API, RSS): https://data.nsw.gov.au/data/dataset/beachwatch ; https://data.gov.au/data/dataset/nsw-beachwatch ; wrapper https://pypi.org/project/beachwatch , https://github.com/ben-n93/beachwatch
- **S14** Swellnet, "South facing vs north facing: what is your beach?": https://swellnet.com/news/swellnet-analysis/2013/10/25/south-facing-vs-north-facing-what-your-beach
- **S15** Swellnet forecaster notes, 25 Jun 2014 (Bondi "south swell magnet" 3 ft vs Maroubra 1.5 ft): https://swellnet.com/reports/forecaster-notes/sydney-hunter-illawarra/2014/06/25/continuing-flukey-south-swells-and-gusty
- **S16** Swellnet, "Why does the water get colder in Sydney after a nor'easter?": https://www.swellnet.com/news/swellnet-analysis/2006/07/03/why-does-water-get-colder-sydney-after-noreaster
- **S17** Swellnet, "Sydney's cold water episode explained" (2016): https://www.swellnet.com/news/swellnet-analysis/2016/03/10/sydneys-cold-water-episode-explained
- **S18** Surf-forecast, Bondi Beach: https://www.surf-forecast.com/breaks/Bondi-Beach
- **S19** Surfnerd, Bondi Beach: https://www.surfnerd.com/surf-forecast/bondi-beach
- **S20** Surf-forecast, Tamarama Reef: https://www.surf-forecast.com/breaks/Tamarama-Reef ; Surfnerd Tamarama: https://www.surfnerd.com/surf-forecast/tamarama
- **S21** Surfnerd, Bronte: https://www.surfnerd.com/surf-forecast/bronte ; Surf-forecast Bronte Reef: https://www.surf-forecast.com/breaks/Bronte-Reef ; Bronte Beach: https://www.surf-forecast.com/breaks/Bronte-Beach
- **S22** Surf-forecast, Clovelly: https://www.surf-forecast.com/breaks/Clovelly-1 ; Clovelly Bombie: https://www.surf-forecast.com/breaks/Clovelly-Bombie
- **S23** Surf-forecast, Coogee guide and reviews: https://www.surf-forecast.com/breaks/Coogee ; https://www.surf-forecast.com/breaks/Coogee/reviews
- **S24** Surf-forecast Maroubra: https://www.surf-forecast.com/breaks/Maroubra-Beach ; Surfline Maroubra (403 to fetch; summary via search): https://www.surfline.com/travel/zones/sydney/surf-guide/maroubra/5842041f4e65fad6a7708bf5 ; Surfnerd: https://surfnerd.com/surf-forecast/maroubra
- **S25** The Conversation / UNSW, "Want to avoid a bluebottle sting?": https://theconversation.com/want-to-avoid-a-bluebottle-sting-heres-how-to-predict-which-beach-theyll-land-on-179947 ; https://www.unsw.edu.au/news/2022/03/want-to-avoid-a-bluebottle-sting--here-s-how-to-predict-which-be
- **S26** Weatherzone, "Sydney sea breezes and extreme heat, part 1": https://www.weatherzone.com/au/news/sydney-sea-breezes-and-extreme-heat-part-1/181613
- **S27** Bureau of Meteorology, "The big bust: southerly busters explained": https://media.bom.gov.au/social/blog/18/the-big-bust-southerly-busters-explained/
- **S28** BoM aviation education, "Flying in south-east Australia": https://www.bom.gov.au/aviation/data/education/flying-se.pdf
- **S29** Open-Meteo Marine Weather API docs: https://open-meteo.com/en/docs/marine-weather-api ; launch post: https://openmeteo.substack.com/p/marine-weather-forecast-api
- **S30** Own reproducible test, 2026-11-02: `https://marine-api.open-meteo.com/v1/marine?latitude=-33.9138&longitude=151.2666&hourly=wave_height&models=best_match&cell_selection=land` (returns null) vs `...&cell_selection=sea` (snaps to -33.875, 151.292)
- **S31** NSW tide tables (Fort Denison, National Tidal Centre): https://www.nsw.gov.au/driving-boating-and-transport/using-waterways-boating-and-transport-information/conditions-weather-and-tides/nsw-tide-tables ; e.g. https://www.nsw.gov.au/sites/default/files/2023-06/nsw_tides_2023–2024.pdf
- **S31b** Tidesatlas Fort Denison (third-party API; unverified terms): https://tidesatlas.com/en/australia/new-south-wales/fort-denison
- **S33** Yahoo News (17 May 2024), Clovelly year-round lifeguards: https://au.news.yahoo.com/major-change-popular-sydney-swim-223200535.html
- **S34** Randwick Council, Coogee Beach page (patrol hours; via search snippet, Cloudflare blocks fetch): https://randwick.nsw.gov.au/facilities-and-recreation/beaches-and-coast/beaches/coogee-beach ; Lifeguards: https://www.randwick.nsw.gov.au/facilities-and-recreation/beaches-and-coast/lifeguards
- **S35** Waverley Council, ocean pool cleaning schedules (Bronte Wed, North Bondi Thu, ~4 h before low tide; via search snippet): https://www.waverley.nsw.gov.au/recreation/beaches_and_coast/pool_cleaning_schedule/bronte_pool_cleaning_schedule
- **S36** Visit Bondi Beach, Icebergs: https://www.visitbondibeach.com/bondi-blog/can-anyone-swim-at-bondi-icebergs-swimming-pool ; April 2025 closure: https://visitbondibeach.com/bondi-blog/2025/4/2/bondi-icebergs-closed-due-to-destructive-waves ; https://icebergs.com.au/contact
- **S37** Waverley Council heritage page, Backpackers' Rip: https://celebrating.waverley.nsw.gov.au/nodes/view/73513
- **S38** Ocean Pools NSW, Giles Baths review: https://oceanpoolsnsw.net.au/giles-baths-coogee-nsw-2034/ ; Randwick: https://www.randwick.nsw.gov.au/facilities-and-recreation/beaches-and-coast/ocean-pools/giles-baths
- **S39** Wylie's Baths, location, hours and fees: https://wylies.com.au/information ; tide advice: https://australiatravelquestions.com/?p=23341 ; https://oceanpoolsnsw.net.au/?p=2564
- **S40** Randwick, McIver's Ladies Baths: https://randwick.nsw.gov.au/facilities-and-recreation/beaches-and-coast/ocean-pools/mcivers-baths ; https://oceanpoolsnsw.net.au/mcivers-baths-coogee-nsw-2034/
- **S41** Randwick, Ross Jones Memorial Pool: https://www.randwick.nsw.gov.au/facilities-and-recreation/beaches-and-coast/ocean-pools/ross-jones-memorial-pool ; https://oceanpoolsnsw.net.au/ross-jones-memorial-pool-coogee-nsw-2034/
- **S42** Ocean Pools NSW, Ivo Rowe: https://oceanpoolsnsw.net.au/ivo-rowe-rock-pool-south-coogee-nsw-2034/ ; https://australiaunseen.com/pages/rock-pool/ivo-rowe-pool
- **S43** Time Out, Mahon Pool: https://www.timeout.com/sydney/sport-and-fitness/mahon-pool ; https://oceanpoolsnsw.net.au/?p=3990
- **S44** Snorkeling Report, Gordons Bay: https://www.snorkeling-report.com/spot/snorkeling-gordons-bay-cogee/
- **S45** Secret Sydney, Clovelly (visibility 10–15 m): https://secretsydney.com/clovelly-beach-sydney/ ; **S45b** Dive Planner Pro, Gordons Bay (5–10 m): https://diveplannerpro.com/spots/au/australia/australia-gordons-bay
- **S46** Lonely Planet, Clovelly Beach: https://www.nonprod.lonelyplanet.com/points-of-interest/clovelly-beach/368097 (URL as returned by search)
- **S47** Visit Bondi Beach, average sea temperatures by month: https://visitbondibeach.com/bondi-blog/2024/8/28/average-sea-temperatures-at-bondi-beach-month-by-month-guide
- **S49** Seabreeze forum (anecdotal SW-wind visibility): https://seabreeze.com.au/forums/Surfing/Shortboards/Predicting-the-best-time-for-surfing
- **S50** OpenStreetMap Nominatim geocodes (queried 2026-11-02): https://nominatim.openstreetmap.org/
- **S51** Waverley Council news, Bronte Pool closures: https://www.waverley.nsw.gov.au/top/news_and_media/council_news/all/2022/coastal_damage_from_high_seas ; https://www.visitbondibeach.com/bondi-blog/2024/4/6/storm-chaos-forced-closures-around-bondi-beach
- **S52** Randwick Council lifeguard report (Clovelly 2 m "rough"; via search snippet): https://www.randwick.nsw.gov.au/home
- **S54** Time Out, best and worst Sydney beaches for water quality, 2026 (25 Sep 2026): https://www.timeout.com/sydney/news/revealed-the-best-and-worst-sydney-beaches-for-water-quality-in-2026-092526
- **S55** The Surf Atlas, Bondi (north/south differences; Ben Buckler shelter from NE): https://thesurfatlas.com/australia-surfing/bondi-surf/ ; https://visitbondibeach.com/bondi-blog/bondi-beach-surf-guide
- **S56** City Hub, bluebottles at Bronte's NE-exposed south end: https://cityhub.com.au/waverley-council-to-clean-up-bronte-beach-after-invasion-of-bluebottles ; Australian Museum: https://australianmuseum.net.au/Bluebottle
- **S57** The Surf Atlas, Maroubra: https://thesurfatlas.com/australia-surfing/surfing-in-maroubra/
- **S58** Sydney Coastal Councils Summerama, snorkelling at Little Bay: https://www.sydneycoastalcouncils.com.au/summerama/summerama-blog/snorkelling-at-little-bay%e2%80%af2-sessions/ ; Concrete Playground snorkel spots: https://concreteplayground.com/sydney/travel-leisure/the-ten-best-snorkelling-spots-in-sydney/amp
- **S59** Mondo.surf Tamarama / Maroubra guides: https://www.mondo.surf/surf-spot/tamarama/guide/9954 ; https://www.mondo.surf/surf-spot/maroubra-beach/guide/9951
- **S60** Beachwatch forecast method (rainfall-driven Unlikely/Possible/Likely; described by Derwent Estuary program): https://derwentestuary.org.au/assets/Information_regarding_forecasting_program_2024-25.pdf ; dataset metadata https://datasets.live.lz.seed.nsw.gov.au/dataset/beachwatch/metaexport/iso19115_pdf
- **S61** OceanFit, "Coriolis effect: when the water gets cold in summer" (17–25 °C summer range): https://oceanfit.com.au/education/coriolis-effect-when-the-water-gets-cold-in-summer/
- **S62** Macquarie Univ., "Annual cycling in wind, temperature and along-shore currents on the Sydney shelf": https://researchers.mq.edu.au/en/publications/annual-cycling-in-wind-temperature-and-along-shore-currents-on-th/ ; UTS EAC overview: https://opus.lib.uts.edu.au/handle/10453/18064
- **S63** General snorkel-visibility guidance (rain/waves stir sediment): https://canvas.ubc.ca/eportfolios/45097/entries/141320 ; https://www.scubadoctor.com.au/downloads/how-to-assess-visibility-at-snorkel-sites-2.pdf
- **S64** Transport for NSW, checking the weather (hazardous surf = wave height and period; max waves up to 2× Hs; gusts 40% above mean): https://www.nsw.gov.au/driving-boating-and-transport/waterways-safety-and-rules/before-you-go-boating/checking-weather ; BoM Hazardous Surf Warning launch: https://media.bom.gov.au/releases/373/new-service-to-improve-safety-for-rock-fishers-boaters-and-swimmers
- **S65** Ocean Pools NSW, Clovelly (king tide over concourse): https://oceanpoolsnsw.net.au/clovelly-ocean-pool-nsw-2096/
