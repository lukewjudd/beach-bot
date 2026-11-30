# New swim spots: eastern harbour, Botany Bay, northern harbour, Narrabeen Lagoon, Pittwater

Compiled 2026-12-01. Tags as in `eastern-additions.md` and `mosman-harbour.md`:
- **[SRC]**: stated in the cited source.
- **[DERIVED]**: worked out from a sourced fact or from OSM geometry.
- **[HEURISTIC]**: a starting value with no published number behind it. Calibrate it.

Sources are `[N1]`… at the bottom.

## 0. Method

1. **Beachwatch** [N1, N2, N3]. Site names and ids came from `public/sites/geojson` (fetched 2026-12-01). For each of the 18 tested sites I fetched, 3 s apart:
   - `site/{id}/details`: SiteType, AnnualGrade, PatrolDescription, Description, Amenities, Alerts, RainGaugeName.
   - `report/2026/site/{id}`: the 2025-26 report text. This gives `WaterQualityAndRainfall`, `DryWeatherPercentage`, sanitary category and microbial category (assessment period Dec 2023–Apr 2026).
   - `trend/annualgrade?id={id}`: grades by year.
2. **Rain thresholds** are mapped as in the existing entries: "no / little or no / light rain" → 1, otherwise the mm figure. "Occasionally" → `rain_occ`; "often / regularly / frequently" → `rain_often`. Where the report gives only one threshold, the other is [HEURISTIC] and flagged.
3. **Pins and facing (OSM)** [N4, N5]. Overpass (the main server was at capacity, so I used the maps.mail.ru mirror), OSM API `relation/{id}/full` for multipolygons, and one Nominatim search (Fishermans Beach).
   - Pin: the polygon centroid when it falls inside the sand. Otherwise, the interior point nearest the Beachwatch point or centroid, at least ~5–15 m from the edge.
   - Facing: the normal to the polygon's long axis (PCA of its vertices), on the side toward a water point in the bay [DERIVED]. Small or crescent polygons give a rough axis, so those are marked low confidence.
   - Where OSM has no sand polygon (Mackenzies, Bilarong, Elvina, Scotland Island N/S), the pin is the Beachwatch point or an OSM bay node, and the facing is a judgement from the map [HEURISTIC].
4. **Beachsafe**: the undocumented JSON (`/api/v4/beach/{slug}`) now returns HTTP 204 (no content) for every slug, including bondi-beach, and the web pages are JavaScript-only. So the hazard ratings below come from Beachsafe text quoted in web-search snippets [N6–N9]. They could not be checked against the live page. Beachsafe does not rate harbour or Pittwater beaches (eastern-additions §0.7), so those are 1–2 [HEURISTIC].
5. **Rain gauges** (Beachwatch `RainGaugeName`) [N2]:
   - Sydney Harbour sites: Sydney (Observatory Hill).
   - Botany Bay: Sydney Airport AMO.
   - Turimetta, Narrabeen Lagoon and Pittwater: Terrey Hills AWS.

   Both regions' `rain_gauges` tuples already cover these.

## 1. Key findings

- **Every Botany Bay, harbour, lagoon and Pittwater site is `Estuarine` or `Lagoon`**, so `poor_grade=True` (3-day rule). Turimetta is the only one typed `Ocean beach` [N2].
- **Every site is "not patrolled"** [N2].
- **No Beachwatch site:** Mackenzies Bay, Milk Beach, Lady Bay, Gibsons Beach, Reef Beach, Store Beach, Collins Flat, Fishermans Beach [N1]. Each borrows the nearest site that shares its water (§2).
- **Gurney Crescent Baths is still closed.** The Beachwatch "Site temporarily closed … structural instability of the baths and jetty" alert dates from 17 Aug 2023 and is still live. The council plans to remove the pool in 2026 [N2, N10].
- **Bayview Baths:** the enclosure collapsed in 2007. The council says the rebuild (a 25 m lap pool) starts September 2026 and finishes around December 2026, weather permitting. An earlier date was "2026 to 2027" [N11]. The site is graded **Poor**, with the **lowest dry-weather pass rate here (67%)** [N3].
- **Grade changes since the brief:** The Basin and Great Mackerel are **Very Good**, not just Good. Davidson Reserve and Gurney moved from Poor to Fair in 24-25. Elvina Bay fell from Very Good (24-25) to Good (25-26) [N3].
- **Sewage overflow alert at Gurney Crescent**, 6 Oct 2026 (since cleared) [N2].

## 2. Per-spot table

Columns:
- **k**: swell exposure in the order NE/E/SE/S.
- **Rain**: `rain_occ`/`rain_often` in mm.
- **Dry**: the 2025-26 dry-weather pass rate.
- **Grades**: report years 23-24 → 24-25 → 25-26.

### 2a. Eastern suburbs

| Spot | Pin (source) | Faces | k NE/E/SE/S (why) | Beachwatch site | Grades / patrol | Rain → occ/often (dry) | Net / access / hazards | Card notes |
|---|---|---|---|---|---|---|---|---|
| **Mackenzies Bay** | -33.8998, 151.2728: OSM `natural=bay` node 8678101521. No sand polygon, because the sand comes and goes [N4, N12] | ~100 [HEURISTIC: the bay opens ESE between Mackenzies Point and Tamarama's north headland] | 0.8/1.0/0.9/0.6 [HEURISTIC: same open-ocean exposure as Tamarama, 280 m south] | **none**. Borrow **"Tamarama Beach"** (280 m away, same stretch of coast) | Tamarama: Good. Unpatrolled [N6] | Tamarama's 1/5 (bot values) | Beachsafe hazard **7/10**: "rock strewn surf zone, usually containing at least one rip"; mainly fishers, sunbathers and waders [N6]. A known surf break. Sometimes rocks only, no sand [N12] | Rocks, rips, no lifeguards; often no sand. **Advise against** as a swim spot |
| **Rose Bay Beach** | -33.8689, 151.2688: interior point of OSM way 176726580. The centroid is outside the crescent [eastern-additions] | ~312 NW [DERIVED: axis 42°] | 0/0/0/0 (deep in the harbour) | **"Rose Bay Beach"** | Poor → Poor → **Poor** (Poor every year since at least 22-23). Category C. Not patrolled [N2, N3] | "occasionally … after little or no rain, and often after 5 mm" → **1/5** (79%) | Not netted. Ferry wharf and seaplane base (local knowledge). Tidal flats [eastern-additions H7] | Poor water. **Advise against** |
| **Milk Beach** | -33.8565, 151.2673: centroid of OSM way 4354525 (34 m polygon, 6 m from the edge) [N4] | ~350 N [eastern-additions; this polygon is too small for a reliable axis (PCA gives 39)] | 0.1/0.05/0/0 [HEURISTIC: as Shark Beach but less exposed] | **none**. Borrow **"Nielsen Park"** (740 m away, same Vaucluse shore) | Nielsen Park: Very Good | Nielsen Park's 5/20 | Not netted, 50 m long [eastern-additions H7]. Short walk down from Vaucluse; the Hermitage Foreshore track | Snorkelling, city view. Small; water is borrowed |
| **Lady Bay** | -33.8356, 151.2794: centroid of OSM way 47894641 (90 m long, 3 m from the edge; the beach is narrow) [N4] | ~312 NW [DERIVED: axis 42°] | 0.08/0.05/0.02/0 [HEURISTIC: as Camp Cove; Beachsafe calls it "one of the more open beaches" [eastern-additions H7]] | **none**. Borrow **"Camp Cove"** (430 m away, same South Head shore) | Camp Cove: Very Good | Camp Cove's 5/10 | OSM: `naturism=yes`, `lifeguard=no` [N4]. Steep steps down from South Head (local knowledge). Unrated by Beachsafe → hazard 2 [HEURISTIC] | **Nude beach**: say so on the card |
| **Gibsons Beach** | -33.8467, 151.2807: centroid of OSM way 176725263 (112 m long, 5 m from the edge) [N4] | ~318 NW [DERIVED: axis 48°] | 0.03/0.02/0/0 [HEURISTIC: as Watsons Bay] | **none**. Borrow **"Watsons Bay"** (180 m away, same bay) | Watsons Bay: Good | Watsons Bay's 1/10 | Not netted. Small and lined with private houses and pools (OSM shows four pools behind the sand) [N4]. Moored boats (local knowledge) | Tiny. Little reason to list it separately from Watsons Bay |
| **Congwong Bay** | -33.9890, 151.2348: OSM relation 5926010 "Congwong Beach", 14 m from the edge [N4]. Beachwatch: -33.9893, 151.2348 | ~190 S [DERIVED: axis 101°] | 0/0.1/0.2/0.1 [HEURISTIC: faces the Botany Bay entrance, so a big SE/S swell reaches it] | **"Congwong Bay"** | Good → Good → **Good** (Good since 2017; Very Good 2014–16). Category B. Not patrolled [N2, N3] | "occasionally … after light rain, and regularly after 10 mm" → **1/10** (96%) | Not netted. 160 m. Beachsafe hazard **2/10** [N7]. In Kamay Botany Bay NP; parking, showers, toilets [N2]. **Little Congwong** (OSM rel 5922776, `nudism=yes`) is 400 m east along the track [N4] | Beachwatch: "calm, clear waters … swimming, snorkeling and scuba diving" [N2]. `snorkel=True`. Bull sharks in Botany Bay after rain (general NSW advice, see mosman-harbour M13) |
| **Frenchmans Bay** | -33.9874, 151.2315: OSM relation 5926011 "Frenchmans Bay", 13 m from the edge [N4] | ~255 WSW [DERIVED: axis 165°] | 0/0/0.05/0.05 [HEURISTIC: inside La Perouse Point] | **"Frenchmans Bay"** | Poor → Poor → **Poor** (Poor 2023–26). Category C [N3] | "**often** … after little or no rain, and regularly after 5 mm" → **1/5** (79%) | Beachsafe hazard **1/10** [N8]. Kamay ferry wharf (OSM `man_made=pier` "Kamay Wharf La Perouse") at the south end [N4]. Cafe, BBQ, playground [N2] | Poor; often fails even in dry weather. **Advise against** |
| **Yarra Bay** | -33.9781, 151.2285: OSM relation 5926014 "Yarra Bay Beach", 15 m from the edge. The centroid falls outside this 700 m crescent [N4] | ~240 SW [DERIVED: axis 149°] | 0/0/0.05/0.1 [HEURISTIC: Beachsafe calls it "south-facing" [N8]; it is open to the Port Botany side] | **"Yarra Bay"** | Poor → Poor → **Poor**. Category C [N3] | "occasionally … after little or no rain, and often after 5 mm" → **1/5** (81%) | Sailing club; sailing and boats in the bay [N2]. Next to Port Botany (local knowledge). No Beachsafe rating found → 1 [HEURISTIC] | Poor water. **Advise against** |

### 2b. Northern beaches: ocean

| Spot | Pin | Faces | k | Beachwatch | Grades / patrol | Rain | Hazards | Notes |
|---|---|---|---|---|---|---|---|---|
| **Turimetta Beach** | -33.6980, 151.3108: OSM way 13858421, 15 m from the edge [N4]. Beachwatch: -33.6981, 151.3109 | ~113 ESE [DERIVED: axis 23°; the coastline normal agrees, 116°] | 0.8/1.0/0.9/0.6 [HEURISTIC: open coast, with some shelter from S under Narrabeen Head; between Warriewood and North Narrabeen] | **"Turimetta Beach"** (`Ocean beach`) | Good → Good → **Good**. **Category A**, dry pass **100%**. Not patrolled [N2, N3] | "occasionally … after 10 mm or more, and regularly after 20 mm" → **10/20** | Beachsafe hazard **7/10**: 350 m long, "two to three rips" at the ends and a central rip among the rocks; storms strip the sand to rock [N9]. A swimmer drowned in 2016 [N9]. Bush-track walk-in; parking only [N2] | Unpatrolled with rips: say so on the card. `swim_limit=1.0` as North Narrabeen [HEURISTIC] |
| **Fishermans Beach** (Collaroy) | -33.7373, 151.3063: OSM relation 3359340 "Fishermans Beach", 15 m from the edge (Nominatim) [N4, N5] | ~53 NE [DERIVED: axis 143°] | 0.5/0.4/0.1/0.05 [HEURISTIC: Long Reef blocks SE–S; NE swell comes straight in] | **none** (no site in the feed). Borrow **"Collaroy Beach"** (610 m north, same bay, faces the same way). Long Reef Beach (890 m) is on the other side of the headland | Collaroy: per bot | Collaroy's 1/5 | Long Reef boat ramp (Anzac Ave) at the beach; inside Long Reef Aquatic Reserve; unpatrolled [N13]. A search snippet says the council page carries a "closed" status for dangerous surf and stormwater pollution; I could not open the page to confirm [N13]. Beachsafe has a page (`fishermans-4`) but its rating could not be read → 3 [HEURISTIC] | Boats launching, reef and rocks, stormwater. **Advise against** |

### 2c. Northern beaches: harbour (inside North Head, North Harbour, Middle Harbour)

| Spot | Pin | Faces | k | Beachwatch | Grades | Rain | Access / hazards | Notes |
|---|---|---|---|---|---|---|---|---|
| **Reef Beach** (Balgowlah Hts) | -33.8076, 151.2740: centroid of OSM way 179541460, 7 m from the edge [N4] | ~42 NE [DERIVED: axis 132°; mosman-harbour said ~40] | 0/0.1/0.1/0.05 [HEURISTIC: as Forty Baskets] | **none**. Borrow **"Forty Baskets Pool"** (590 m away, same North Harbour shore) | Forty Baskets: per bot | Forty Baskets' 5/20 | NPWS: on the Manly Scenic Walkway, Sydney Harbour NP, "open sunrise to sunset". Walk-in only; no facilities listed [N14] | Bush walk-in. Water is borrowed |
| **Store Beach** | -33.8121, 151.2896: OSM relation 2927697 "Store Beach", 8 m from the edge. The centroid falls outside this curved beach [N4] | ~320 NW [DERIVED, low confidence: axis 51°] | 0/0.1/0.1/0.05 [HEURISTIC: as Little Manly; it is closer to the Heads but faces away from them] | **none**. Borrow **"Little Manly Cove"** (600 m away, same Spring Cove) | Little Manly: per bot | Little Manly's 5/20 | **Kayak or boat only** [N15]. Little penguin habitat: a 4-knot boating zone covers Store Beach, and boaters are asked to watch out Sep–Apr [N16]. Lonely Planet says access is prohibited from dusk [N15]; I found no NPWS notice confirming this | Boat/kayak only, penguins. A lunchtime spot, not a swim card. **Optional** |
| **Collins Flat** | -33.8083, 151.2914: centroid of OSM way 223791501 (`opening_hours=sunrise-sunset`), 30 m from the edge [N4] | ~214 SW [DERIVED: axis 124°] | 0/0.1/0.1/0.05 [HEURISTIC: as Little Manly] | **none**. Borrow **"Little Manly Cove"** (440 m away) | Little Manly: per bot | 5/20 | Short bush track from Little Manly. Inside the penguin 4-knot zone [N16] | Quiet, sheltered. Water is borrowed |
| **Gurney Crescent Baths** (Pickering Point, Seaforth) | -33.7935, 151.2354: OSM `swimming_area` way 392406762 [N4] | ~238 WSW [DERIVED, low confidence: 23 m polygon] | 0 | **"Gurney Crescent Baths"** | Poor → Fair → **Fair**. Category B, sanitary **High** [N3] | "occasionally … after little or no rain, and regularly after 5 mm" → **1/5** (92%) | **Closed since 17 Aug 2023** (structural instability); removal planned 2026 [N2, N10]. Sewage overflow 6 Oct 2026 [N2] | **Don't add** |
| **Davidson Reserve** (Davidson Park, Killarney Hts) | -33.7677, 151.2004: centroid of unnamed OSM beach way 1517569054, 22 m from the Beachwatch point [N4] | ~207 SSW [DERIVED: axis 117°] | 0 (upper Middle Harbour) | **"Davidson Reserve"** | Poor → Fair → **Fair**. Category B, sanitary **High** [N3] | "occasionally … after little or no rain, and regularly after 5 mm" → **1/5** (91%) | NPWS multi-lane boat ramp (Roseville Bridge ramp), open 24 h [N17]. A net is claimed only by a review site [N17], so treat it as **not netted** | Busy boat ramp, Fair water, deep in the harbour. **Advise against** |

### 2d. Narrabeen Lagoon (`SiteType: Lagoon`, tested weekly year-round [N2])

| Spot | Pin | Faces | k | Beachwatch | Grades | Rain | Notes |
|---|---|---|---|---|---|---|---|
| **Bilarong Reserve** | -33.7107, 151.2869: the Beachwatch point. OSM has no sand polygon here [N1, N4] | ~190 S [HEURISTIC: north shore of the lagoon] | 0 | **"Bilarong Reserve"** | Poor → Poor → **Poor** (2023–26). Category C. **No daily pollution forecast** ("Forecast not available") [N1, N3] | "**often** … in response to little or no rain, and frequently after 5 mm" → **1/5** (82%) | Poor, and no forecast, so the bot would rely on the rain fallback only. **Advise against** |
| **Narrabeen Lagoon (Birdwood Park)** | -33.7042, 151.3030: centroid of unnamed OSM beach way 1569888112 (65 m long), inside the lagoon south of the entrance. The Beachwatch point (-33.7040, 151.3050) is by the bridge [N1, N4] | ~10 N [DERIVED: axis 100°, faces the lagoon channel] | 0 | **"Narrabeen Lagoon (Birdwood Park)"** | Poor → Poor → **Poor**. Category C [N3] | "occasionally … after no rain, and often after rain" → **1/1** [DERIVED: "after rain" has no mm figure, so any rain counts]. 1/5 would be the lenient alternative [HEURISTIC] (81%) | Tidal entrance currents near the bridge (local knowledge). **Advise against** |

### 2e. Pittwater (all `Estuarine`, Terrey Hills gauge, not patrolled [N2])

| Spot | Pin | Faces | Beachwatch / grades (23-24 → 24-25 → 25-26) | Rain → occ/often (dry) | Net / access / hazards | Notes |
|---|---|---|---|---|---|---|
| **Bayview Baths** | -33.6589, 151.2990: OSM `swimming_area` way 1395890898 [N4] | ~100 E [DERIVED: axis 10°] | **"Bayview Baths"**: Poor → Poor → **Poor**. Category C, sanitary **High** [N3] | "**often** … after little or no rain, and regularly after 5 mm" → **1/5** (**67%**, the worst here) | Enclosure collapsed 2007; rebuild Sept–Dec 2026, may slip [N11]. Next to Bayview wharf and moorings | **Advise against** (Poor; no usable pool until the rebuild) |
| **Clareville Beach** | -33.6344, 151.3116: OSM way 1019862631, 15 m from the edge [N4] | ~330 NNW [DERIVED: axis 60°; the coastline normal agrees, 331°] | **"Clareville Beach"**: Good ×3. **Category A** | "often … after 10 mm, and regularly after 20 mm" → **10/20** (98%) | Not netted. BBQ, toilets, showers, parking [N2]. Moorings off the beach (local knowledge) | Beachwatch mentions "snorkeling" [N2] → `snorkel=True` (weak source) |
| **Taylors Point Baths** | -33.6351, 151.3071: OSM `swimming_area` way 1017723153 "Taylors Point Tidal Pool" [N4] | ~258 W [DERIVED, low confidence: 36 m enclosure] | **"Taylors Point Baths"**: Good ×3. Category A | "occasionally … after 10 mm, and often after 20 mm" → **10/20** (98%) | **Netted**, "15 metre by 2 metre" per Beachwatch (probably a typo for 20 m) [N2]. No amenities. Renewed 2022 [N11 list] | 400 m from Clareville. Could be one card ("Clareville / Taylors Point") |
| **Elvina Bay** | -33.6391, 151.2782: the Beachwatch point, by South Elvina wharf. No OSM sand polygon [N1, N4] | ~45 NE [HEURISTIC: the bay opens NE to Pittwater] | **"Elvina Bay"**: Good → **Very Good** → Good (trend "Declined"). Category B [N3] | Only "often … after 10 mm or more" → **5/10** (`rain_occ` [HEURISTIC]) (98%) | **Boat/ferry only** (Church Point ferry to the Elvina wharves) or the Elvina Track from West Head Rd (local knowledge). No amenities [N2] | Beachwatch: snorkelling, paddleboarding [N2] |
| **North Scotland Island** | -33.6362, 151.2922: the Beachwatch point, by Tennis Court Wharf (OSM node 5390571610) [N1, N4] | ~10 N [HEURISTIC: north shore of the island] | **"North Scotland Island"**: Good ×3. Category A | "occasionally … after 10 mm, and often after 20 mm" → **10/20** (98%) | **Small netted enclosure next to a ferry wharf**; "accessible only by boat" [N2] | Boat-only island |
| **South Scotland Island** | -33.6445, 151.2914: the Beachwatch point, by Carols Wharf (OSM node 247297235) [N1, N4] | ~180 S [HEURISTIC: south shore, facing Church Point] | **"South Scotland Island"**: Good ×3. Category A | Only "often … after 10 mm or more" → **5/10** (`rain_occ` [HEURISTIC]) (98%) | Not netted. "Accessible only by boat". No amenities [N2] | Church Point moorings nearby |
| **The Basin** | -33.6040, 151.2934: inside unnamed OSM beach way 243514378 (5 m from the edge; a narrow beach) [N4] | ~120 ESE [DERIVED: axis 44° gives 134; the coastline normal gives 115] | **"The Basin"**: **Very Good** ×4 (2023–26). Category A [N3] | Only "occasionally … in response to 10 mm or more" → **10/30** (`rain_often` [HEURISTIC]) (98%) | **Ferry from Palm Beach, boat, or a 2.8 km steep walk from West Head Rd**; NPWS campground [N18]. One visitor reports a shark net on one side of the inlet (unconfirmed) [N18] | Best water in this batch. Beachwatch: snorkelling [N2] |
| **Great Mackerel Beach** | -33.5904, 151.3009: inside OSM way 14059935, 10 m from the edge. The centroid falls outside the curved beach [N4] | ~101 E [DERIVED: axis 11°; the coastline normal gives 100] | **"Great Mackerel Beach"**: Very Good → Good → **Very Good**. Category A [N3] | Only "occasionally … in response to 10 mm or more" → **10/30** (`rain_often` [HEURISTIC]) (97%) | **No road access**: Palm Beach ferry, water taxi or boat, or a walk from West Head [N19]. No amenities [N2] | Boat/ferry only |
| **Barrenjoey Beach** | -33.5868, 151.3244: inside OSM relation 2978552 (named "Station Beach" in OSM), 7 m from the edge, 17 m from the Beachwatch point [N4] | ~281 W [DERIVED: axis 11°] | **"Barrenjoey Beach"**: Good ×3. Category B | "occasionally … after little or no rain, and often after 10 mm" → **1/10** (92%) | Not netted. Next to the Palm Beach seaplane wharf and "Palm Beach Water Airport" (OSM) [N4]. Sailboarders and sailors launch from the north car park [N2] | Seaplanes and boat traffic: note it on the card |

Swell for all Pittwater, Middle Harbour and lagoon spots: `k` = 0 [HEURISTIC]. They sit well inside Broken Bay or the harbour, and the bot's existing Paradise Beach Baths entry uses 0 too. Hazard 1 for all of them [HEURISTIC; Beachsafe doesn't rate them].

## 3. Ranking

**Worth adding:** The Basin (VG), Great Mackerel (VG), Turimetta (Good, Cat A, 100% dry), Congwong Bay (Good, snorkel), Clareville + Taylors Point (Good, Cat A), North Scotland Island (netted), Barrenjoey Beach, Elvina Bay, South Scotland Island.

**Optional, with borrowed water:** Milk Beach, Lady Bay (nude), Reef Beach, Collins Flat, Store Beach (boat only), Gibsons Beach (tiny, next to Watsons Bay).

**Advise against:**
- Gurney Crescent: closed.
- Bayview Baths: Poor, 67% dry pass, pool being rebuilt.
- Bilarong and Birdwood Park: Poor lagoon; Bilarong has no forecast.
- Rose Bay, Frenchmans, Yarra Bay: Poor every year.
- Davidson Reserve: Fair, boat ramp.
- Mackenzies: hazard 7, rocks, often no sand, no water testing.
- Fishermans: boat ramp, reef, unconfirmed council "closed" status, no testing.

## 4. Draft entries

Argument order as in `beaches.py`: name, facing, k, rain_occ, rain_often, hazard, beachwatch, then keywords. `harbour=` is left out.

```python
# --- Eastern suburbs (BEACHES) ---
# Unpatrolled; rocky, at least one rip (Beachsafe 7/10); the sand comes and goes. No Beachwatch site: Tamarama's
Beach("Mackenzies Bay", 100, {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.6}, 1, 5, 7, "Tamarama Beach", swim_limit=0.6),
# Poor every year, not netted; ferry wharf and seaplanes
Beach("Rose Bay Beach", 312, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 1, 5, 1, "Rose Bay Beach", poor_grade=True),
# No Beachwatch site: Nielsen Park's water (740 m)
Beach("Milk Beach", 350, {"NE": 0.1, "E": 0.05, "SE": 0.0, "S": 0.0}, 5, 20, 1, "Nielsen Park", swim_limit=0.5, poor_grade=True, snorkel=True),
# Nude beach. No Beachwatch site: Camp Cove's water (430 m)
Beach("Lady Bay", 312, {"NE": 0.08, "E": 0.05, "SE": 0.02, "S": 0.0}, 5, 10, 2, "Camp Cove", swim_limit=0.5, poor_grade=True),
# No Beachwatch site: Watsons Bay's water (180 m)
Beach("Gibsons Beach", 318, {"NE": 0.03, "E": 0.02, "SE": 0.0, "S": 0.0}, 1, 10, 1, "Watsons Bay", poor_grade=True),
# Botany Bay: Kamay NP; faces the bay entrance, so a big SE/S swell gets in. Beachsafe 2/10
Beach("Congwong Bay", 190, {"NE": 0.0, "E": 0.1, "SE": 0.2, "S": 0.1}, 1, 10, 2, "Congwong Bay", swim_limit=0.6, poor_grade=True, snorkel=True),
# Poor; often fails even in dry weather
Beach("Frenchmans Bay", 255, {"NE": 0.0, "E": 0.0, "SE": 0.05, "S": 0.05}, 1, 5, 1, "Frenchmans Bay", poor_grade=True),
# Poor; sailing club, next to Port Botany
Beach("Yarra Bay", 240, {"NE": 0.0, "E": 0.0, "SE": 0.05, "S": 0.1}, 1, 5, 1, "Yarra Bay", poor_grade=True),

# --- Northern beaches (NORTHERN_BEACHES) ---
# Unpatrolled; rips at both ends and among the rocks (Beachsafe 7/10). Cat A, 100% dry-weather pass
Beach("Turimetta", 113, {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.6}, 10, 20, 7, "Turimetta Beach", swim_limit=1.0),
# Long Reef boat ramp; aquatic reserve. No Beachwatch site: Collaroy's water (610 m)
Beach("Fishermans Beach", 53, {"NE": 0.5, "E": 0.4, "SE": 0.1, "S": 0.05}, 1, 5, 3, "Collaroy Beach", swim_limit=0.8),
# Walk-in on the Manly Scenic Walkway. No Beachwatch site: Forty Baskets' water (590 m)
Beach("Reef Beach", 42, {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05}, 5, 20, 1, "Forty Baskets Pool", poor_grade=True),
# Kayak or boat only; little penguin habitat. No Beachwatch site: Little Manly's water (600 m)
Beach("Store Beach", 320, {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05}, 5, 20, 1, "Little Manly Cove", poor_grade=True),
# Bush track from Little Manly. No Beachwatch site: Little Manly's water (440 m)
Beach("Collins Flat", 214, {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05}, 5, 20, 1, "Little Manly Cove", poor_grade=True),
# CLOSED since Aug 2023, removal planned: don't add
# Beach("Gurney Crescent Baths", 238, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 1, 5, 1, "Gurney Crescent Baths", poor_grade=True),
# Fair; next to the Roseville Bridge boat ramp
Beach("Davidson Reserve", 207, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 1, 5, 1, "Davidson Reserve", poor_grade=True),
# Narrabeen Lagoon: Poor; Bilarong has no daily forecast
Beach("Bilarong Reserve", 190, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 1, 5, 1, "Bilarong Reserve", poor_grade=True),
Beach("Narrabeen Lagoon", 10, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 1, 1, 1, "Narrabeen Lagoon (Birdwood Park)", poor_grade=True),
# Pittwater
# Poor (67% dry pass); the enclosure is being rebuilt (Sep-Dec 2026)
Beach("Bayview Baths", 100, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 1, 5, 1, "Bayview Baths", poor_grade=True),
Beach("Clareville Beach", 330, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 10, 20, 1, "Clareville Beach", poor_grade=True, snorkel=True),
# Small netted enclosure
Beach("Taylors Point Baths", 258, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 10, 20, 1, "Taylors Point Baths", poor_grade=True),
# Boat or ferry (or the Elvina Track) only
Beach("Elvina Bay", 45, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 5, 10, 1, "Elvina Bay", poor_grade=True, snorkel=True),
# Boat only; netted enclosure by Tennis Court Wharf
Beach("North Scotland Island", 10, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 10, 20, 1, "North Scotland Island", poor_grade=True),
# Boat only
Beach("South Scotland Island", 180, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 5, 10, 1, "South Scotland Island", poor_grade=True),
# Very Good. Palm Beach ferry or a steep 2.8 km walk; NPWS campground
Beach("The Basin", 120, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 10, 30, 1, "The Basin", poor_grade=True, snorkel=True),
# Very Good. No road access: Palm Beach ferry, water taxi or boat
Beach("Great Mackerel Beach", 101, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 10, 30, 1, "Great Mackerel Beach", poor_grade=True),
# Pittwater side of Palm Beach, next to the seaplane wharf
Beach("Barrenjoey Beach", 281, {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0}, 1, 10, 1, "Barrenjoey Beach", poor_grade=True),
```

Coords:

```python
# COORDS (eastern)
"Mackenzies Bay": (-33.8998, 151.2728),  # OSM bay node; no sand polygon
"Rose Bay Beach": (-33.8689, 151.2688),
"Milk Beach": (-33.8565, 151.2673),
"Lady Bay": (-33.8356, 151.2794),
"Gibsons Beach": (-33.8467, 151.2807),
"Congwong Bay": (-33.9890, 151.2348),
"Frenchmans Bay": (-33.9874, 151.2315),
"Yarra Bay": (-33.9781, 151.2285),
# NORTHERN_COORDS
"Turimetta": (-33.6980, 151.3108),
"Fishermans Beach": (-33.7373, 151.3063),
"Reef Beach": (-33.8076, 151.2740),
"Store Beach": (-33.8121, 151.2896),
"Collins Flat": (-33.8083, 151.2914),
"Gurney Crescent Baths": (-33.7935, 151.2354),
"Davidson Reserve": (-33.7677, 151.2004),
"Bilarong Reserve": (-33.7107, 151.2869),  # Beachwatch point
"Narrabeen Lagoon": (-33.7042, 151.3030),
"Bayview Baths": (-33.6589, 151.2990),
"Clareville Beach": (-33.6344, 151.3116),
"Taylors Point Baths": (-33.6351, 151.3071),
"Elvina Bay": (-33.6391, 151.2782),  # Beachwatch point
"North Scotland Island": (-33.6362, 151.2922),  # Beachwatch point
"South Scotland Island": (-33.6445, 151.2914),  # Beachwatch point
"The Basin": (-33.6040, 151.2934),
"Great Mackerel Beach": (-33.5904, 151.3009),
"Barrenjoey Beach": (-33.5868, 151.3244),
```

## 5. Beachsafe check (2026-12-01, in a browser)

Read on beachsafe.org.au: Mackenzies 7/10 and Turimetta 7/10 (confirmed), Fishermans (Collaroy) 2/10 (was guessed 3; corrected), Yarra Bay 1/10 (confirmed). The other new spots weren't checked one by one: they're sheltered bays and harbour beaches, and a hazard rating only changes a score at 6 or more.

## Sources

- **N1** Beachwatch public GeoJSON: https://api.beachwatch.nsw.gov.au/public/sites/geojson (fetched 2026-12-01). Site ids:
  - Rose Bay `93c7a40f-bf76-420d-9c53-2435adda70b9`
  - Congwong `7d0a9388-37fc-45f4-8fb3-e60ae4d09b1d`
  - Frenchmans `8bb75641-1783-43b9-861d-df7aa0594cd2`
  - Yarra `c7e2681c-94dd-465b-8c87-9c5a56809c8e`
  - Turimetta `811e1dd7-4a4b-4146-a1c6-c05c67a24d03`
  - Gurney `3397c49e-fd59-4b4f-a2d6-57c2a08450a6`
  - Davidson `b26de7f7-65b8-4f72-b954-991ddbacb3e9`
  - Bilarong `0d0ff9bb-cd49-4557-8f1b-c818e43d20d7`
  - Birdwood Park `f05ac321-7e70-4c4a-99cd-cc0f8a0acb5d`
  - Bayview `6e9006c1-4bc7-4154-800a-a237388965ab`
  - Clareville `ff59b0d0-b560-4892-986c-f987ba3e9dd0`
  - Taylors Point `ad19c3a4-de25-422c-a124-cdf6587298c0`
  - Elvina `48228c69-739e-4287-9843-40a25a3b0a3a`
  - N Scotland `8cb9490e-dafb-4647-b25b-98cfb777acd6`
  - S Scotland `ccd00273-502a-4a03-bb59-b4e0d63536dc`
  - The Basin `8df916b3-5679-41b0-8cb8-0e250ef205a6`
  - Great Mackerel `3fd8c380-65ac-45df-9138-1582b74b54d5`
  - Barrenjoey `e469a86a-1a9b-4e8a-a62d-1b90141b5bd5`
- **N2** Beachwatch site details: https://api.beachwatch.nsw.gov.au/site/{id}/details (fetched 2026-12-01).
- **N3** Beachwatch 2025-26 report and grade history: https://api.beachwatch.nsw.gov.au/report/2026/site/{id} and https://api.beachwatch.nsw.gov.au/trend/annualgrade?id={id} (fetched 2026-12-01).
- **N4** OpenStreetMap via Overpass (https://maps.mail.ru/osm/tools/overpass/api/interpreter; the overpass-api.de server was at capacity) and https://api.openstreetmap.org/api/0.6/relation/{id}/full.json. Data 2026-11-30, ODbL.
- **N5** Nominatim search "Fishermans Beach, Collaroy" → relation 3359340.
- **N6** Beachsafe, Mackenzies (via search snippets; the page is JavaScript-only): https://beachsafe.org.au/beach/nsw/waverley/tamarama/mackenzies
- **N7** Beachsafe, Congwong Bay (snippet): https://beachsafe.org.au/beach/nsw/randwick/la-perouse/congwong-bay-1 ; Randwick Council: https://www.randwick.nsw.gov.au/facilities-and-recreation/beaches-and-coast/beaches/congwong-beach
- **N8** Beachsafe, Frenchmans Bay (snippet; also carries Yarra Bay's "south-facing bay" text): https://m.beachsafe.org.au/beach/nsw/randwick/phillip-bay/frenchmans-bay-n
- **N9** Beachsafe, Turimetta (snippet): https://beachsafe.org.au/beach/nsw/pittwater/warriewood/turimetta ; Wikipedia: https://en.wikipedia.org/wiki/Turimetta_Beach
- **N10** Northern Beaches Your Say, Pickering Point tidal pool decommissioning: https://yoursay.northernbeaches.nsw.gov.au/pickering-point-seaforth-tidal-pool-decommissioning
- **N11** Northern Beaches Council, Bayview wharf and tidal pool (28 Jul 2026): https://www.northernbeaches.nsw.gov.au/council/news/bayview-wharf-restoration-works-step-closer ; https://yoursay.northernbeaches.nsw.gov.au/bayview-wharf-upgrade ; https://www.pittwateronlinenews.com/Bayview-Baths-and-Wharf-Restoration-Consult-2025.php ; Taylors Point renewal: https://www.northernbeaches.nsw.gov.au/council/news/and-after-taylors-point-pretty-ever
- **N12** Wikipedia, Mackenzies Bay: https://en.wikipedia.org/wiki/Mackenzies_Bay ; research/eastern-reefs-dated.md §6 (sand comes and goes)
- **N13** Fishermans Beach: https://www.northernbeaches.nsw.gov.au/things-to-do/recreation-area/fishermans-beach (returned an empty page to a direct fetch; contents via search snippet) ; https://concreteplayground.com/sydney/things-to-do/fishermans-beach ; https://www.dpi.nsw.gov.au/fishing/marine-protected-areas/aquatic-reserves/long-reef-aquatic-reserve/how-to-get-there
- **N14** NPWS, Reef Beach: https://www.nationalparks.nsw.gov.au/things-to-do/swimming-spots/reef-beach
- **N15** Lonely Planet, Store Beach: https://www.lonelyplanet.com/australia/sydney/attractions/store-beach/a/poi-sig/1271647/362319
- **N16** James Griffin MP, penguin 4-knot zone: https://www.jamesgriffinmp.com/work_continues_to_protect_penguin_population ; NSW little penguins: https://www.environment.nsw.gov.au/node/20421
- **N17** NPWS, Davidson Park picnic area and boat ramp: https://www.nationalparks.nsw.gov.au/things-to-do/picnic-areas/davidson-park-picnic-area-and-boat-ramp ; review claiming a net: https://wanderlog.com/place/details/6282143
- **N18** NPWS, The Basin campground and track: https://www.nationalparks.nsw.gov.au/camping-and-accommodation/campgrounds/the-basin-campground ; https://www.nationalparks.nsw.gov.au/things-to-do/walking-tracks/the-basin-track-and-mackerel-track ; net report: https://wanderlog.com/place/details/862947
- **N19** Great Mackerel Beach access: https://www.northernbeaches.nsw.gov.au/things-to-do/recreation-area/great-mackerel-beach ; https://en.wikipedia.org/wiki/Mackerel_Beach
