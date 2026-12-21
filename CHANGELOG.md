# Changelog

What changed and why, newest first. Dates are Sydney time.

## 2026-12-21

- **The weather caps the score.** Calm water and no wind used to carry a day the weather did nothing for to a 7, and a cold grey one to a 6. Now, however calm, a mild day with nothing special about its weather is at most a 6, a grey one a 5 and a rainy one a 4. Warm, sunny days are unchanged. Over last summer and this one so far, 8+ sessions go from 273 to 256 and 9+ from 154 to 131. Rule R-SC2.

## 2026-12-11

- **"Clean waves" only when there are waves,** 0.8 m or more at the beach, up from 0.4 m. This morning Malabar at 0.5 m was a shorebreak lapping the sand and still got the note. Good news like "clean waves" and "wave pool fun" now shows in green, without the ⚠ that marks a warning.
- **"Surge off the walls" is a warning now,** in amber with the ⚠ like the others. It was plain grey.

## 2026-12-10

- **A Feedback button,** next to the cog. Write anything and it comes straight to me. Only the message, the time and the page it was sent from are kept: no address or anything else about who sent it. It's a tiny Cloud Run service (feedback/) on the free tier, one instance at most, with limits to keep spam small: 2,000 characters, 3 messages an hour and 10 a day from one sender, 200 a day in all, and bots that fill a hidden field, send within 3 seconds or paste in links are quietly dropped.
- **Where to sit for the evening sun.** On an evening session, a beach's card says where the sun lasts longest: "Sit at the north end for the most sun" at Coogee, "Sit on the north side, out towards the point" at Clovelly, or "Sun anywhere on the sand" where all of it gets the sun. Worked out by tracing the sun over the ground from NSW's 5 m elevation, on OpenStreetMap's sand where the aerial photo shows it's dry. A general guide: the ground's shadows only, so buildings and trees don't count yet. Pools are left out (small enough to see when you get there), and so are six Pittwater and harbour spots with no sand outline.
- **About, plainer still.** The modes are a short list, "ringed" is gone, and a dozen lines of fragments, "=" shorthand and scoring jargon ("Short, steep, messy", "Mornings count the warmth still to come") are now ordinary sentences. The Clovelly figure is just the inlet and the bounce.
- **About tidied again.** Plainer wording for Clovelly at high tide, the spear note gone, and ten lines that read like a machine wrote them ("a fade, not a cut") rewritten as plain sentences. The Clovelly figure marks the concrete edge.
- **The lifeguards' wave height sets the day's.** At Clovelly, Coogee, Maroubra and Little Bay, the morning report's wave height now sets the beach's for the rest of the day (scaled to the model's terms: they report the bigger sets, about 1.57x), keeping the model's ups and downs with the tide. This morning Clovelly's lifeguards had 1.5 m against the model's 0.5 m: the morning goes from 67 to 50, a 5, which is about how the swim felt (not amazing, tricky getting in and out). Their "dangerous" isn't used. Rule R-LG5.
- **The About page, as short notes.** Cut by about a third: no more explaining period three times or the lifeguards in three places, warmth and sky in one section, wind, water and pools out on their own, captions trimmed. New: Clovelly at high tide, with a LiDAR plan of the inlet (swell bouncing wall to wall, water at high and low tide) and how much of a wave a concrete wall, a rock ledge and a sand beach send back.
- **Clovelly surges off its walls at high tide.** This morning, with a 1.6 m south-south-easterly at 11 seconds and high tide at 9am, the inlet was a washing machine: swell bouncing back off the concrete, throwing swimmers about. The bot had it at 87 with 0.4 m of waves. Now, as the tide comes up against the walls, the swell counts up to 1.7x bigger for calm water, and clean waves lose their credit there (they bounce best). The card says "surge off the walls". This morning goes from 87 to 67. Last summer replayed: Clovelly 2.8 points lower on average, 5+ lower on 89 of 453 sessions. Rule R-S12.
- **Each lifeguard beach gets the swell its lifeguards see.** Fitted to a month of Randwick's lifeguard reports, next to the other lifeguard beaches: Clovelly gets about a third more of an east or north-east swell than the model gave (its mouth faces it), and a tenth more of a southerly; Coogee about a fifth less. Last summer replayed: Clovelly −2.1, Coogee +1.7, Maroubra +1.2. Rule R-S10.
- **The swell follows the Sydney buoy.** Measured beats modelled: the buoy usually reads 1.27x the model (already allowed for), and when it reads more or less than that, every beach's swell moves with it, fading over a couple of days after the last reading. This morning it was right on its usual, so nothing changed. Rule R-S11.

## 2026-12-09

- **GoatCounter counts which coast and mode people look at,** not just switches to surf or spear. Each visit counts its coast (region/eastern or region/northern) and its mode (mode/swim, mode/surf or mode/spear), whether it was remembered, came from a link or was switched to. Like visits, each counts once per visitor in 8 hours. Events that fire before GoatCounter's script has loaded now wait for it instead of being lost.
- **Shade on the Clovelly map.** The underwater map now darkens what's in shade at the time on the tide chart: shadows from the cliffs, surf club, houses and the hill behind the beach, cast from the 2018 LiDAR survey's surface (ground, buildings and trees) towards the sun. Hover a spot for "in the sun" or "in shade". This evening the beach loses the sun about 5:50pm, the south promenade about 6:50pm, and the big north terraces last, until about 7:30pm. A test at Clovelly before the other beaches.
- **Removed: an open tab counting again after half an hour.** GoatCounter counts each page once per visitor (their IP and browser) for 8 hours, so the extra count was always thrown away. It never added a visit, and the About line saying it did is gone. A visit is one person on one page in 8 hours; reloads don't add to it.
- **Chop follows the Beaufort scale.** A 20 km/h onshore cost about as much chop as a wild day, while the North Bondi cam showed the tiniest whitecaps in just that wind. Now the chop at each wind speed matches the sea the Beaufort scale describes: scattered whitecaps at 12–19 km/h cost about 8, frequent whitecaps at 20–28 about 18, whitecaps everywhere 35. North Bondi at 11am goes from 42 to 54. Last summer replayed: every beach up 1 to 4 points, open beaches most; calendar posts (9+) 123 → 133. Rule R-W9.
- **Chop depends on how much open water the wind crosses.** Measured for every beach and wind direction from the coastline (the engineers' effective fetch): a corner tucked behind a headland gets little chop, an open beach in an onshore gets the lot. It replaces the hand-set shelters at North Bondi, Tamarama and Clovelly. Last summer replayed: sheltered bays up 4 to 5 points on average (Malabar, Gordons Bay, Little Bay, Clovelly), open beaches under 1, Glorious sessions 205 → 216. Tamarama in a north-easter gains more than its old +5 shelter: kept as measured, to check against field reports. Rule R-W10.
- **Wind rules grow with the wind, with no edges.** North Bondi's southerly penalty and its north-easterly shelter (and Tamarama's) were flat amounts at any speed, so a light 12 km/h onshore breeze cost North Bondi 26 points this morning while the cam showed a beach full of swimmers. Now they build with the wind like chop does (nothing when it's glassy, the full amount by about 18 km/h), and every wind direction rule eases in over 15° rather than switching on. The gale and southerly buster costs slide too. The southerly penalty is gone altogether: chop already counts a southerly as onshore at North Bondi, so it was charging twice. North Bondi at 10am goes from 47 to 62. Last summer replayed: neutral.
- **Clovelly says when it's high or low tide**, within an hour and a half of the turn. A label only: the score doesn't change. At high tide this morning the swell was washing over the ledges. Rule R-S9.
- **Chop slides with the wind's speed and angle.** It was a table: an onshore wind cost 9 points under 15 km/h and 25 from 15, and a wind just past 45° off straight onshore counted as cross-shore and cost under half. This evening Bronte's wind points dropped 16 between 4pm and 5pm for a few tenths of a km/h. Now chop builds smoothly with speed and shrinks smoothly as the wind swings side-on and offshore. Last summer replayed: neutral on average. Rule R-W9.
- **Air temperature follows BOM's forecast high.** The weather models disagree most about sea breezes: today the model had the coast at 24.8° and showed this evening as 22°, while BOM has Bondi at 28°. Each day's air now moves up or down to BOM's high for Bondi (Mona Vale in the north), keeping the model's hour-by-hour shape. Today goes up 3°, so this evening reads 25° and Little Bay goes from 72 to 81; Monday comes down from the model's 42.5° to BOM's 37°. Rule R-T4.
- **Clean waves don't count against a swim like messy ones.** Calm water only looked at size, and long-period swell is scored taller at the beach, so the crispest groundswell mornings lost the most. Now waves count smaller the cleaner they are (long period, no chop): a fully clean set counts as half its height. The swim limit still goes on the real height. Last summer replayed: open beaches up about 2 points on average, and on the cleanest morning (16 Mar, 1.1m of 12-second groundswell, glassy) Bronte and Maroubra go from 56 to 82. Rule R-S8.
- **The sky and rain chips are coloured by what they cost**: 10 less half the points, so a grey sky is amber (green on a hot day) and rain that's likely is red. Rain's colour used to jump at 40% and 60%.
- **Calm water slides with the waves.** It was full marks under 0.5m at the beach, nothing to 0.8m and −20 past it, so 0.49m and 0.51m were 15 points apart. Now it's a straight line from full marks at 0.35m to nothing at 0.65m and −20 at 0.95m, centred on the old lines. Last summer replayed: beaches average half a point to a point lower (most calm hours sat just under 0.5m), 9+ sessions 123 → 117, the two 10s unchanged. Rule R-S1.
- **The Sun line shows the sky**: sunny, mostly sunny, partly cloudy, mostly cloudy or overcast, as the sun sees it, so thin high cloud doesn't read as grey.
- **Rain and cloud on slopes too.** A chance of rain costs nothing at 20% and the full 20 by 60%, instead of jumping at 40% and 60%. Cloud costs by the sunshine it blocks (Kasten and Czeplak's curve): partly cloudy barely, a full grey sky 8, half that on a hot day, and thin high cloud hardly at all. It used to be 5 for any hour over 85% total cloud, so Saturday, which BOM calls partly cloudy, lost 5 all day for high cloud. The wind's chill now starts at 11 km/h, Beaufort's light breeze, which nobody finds chilly. About draws five skies, clear to grey, and what each costs. Rules R-WX1, R-WX2.
- **About draws the water temperature scale** (points from 14° to 25°, on a mild and a hot day) and credits NOAA and World Aquatics for it. Also brought up to date: the weather chart drops "noted, no penalty", the pools say Giles is fine anywhere but low tide and Mahon wants mid to high, and the lifeguards' water temperature replaces the forecast's for the day.
- **Warm air and warm water count on a slope, with no steps.** Water was worth 5 over 22° and nothing under, so 21.9° and 22.1° were a whole rating apart (Shelly a 10 and the east a 9 on Sunday, from 0.4° of model water). Now water adds up to 10 at 23°, nothing at 19°, and costs from there down: 10 at 16°, where World Aquatics won't race. On a hot day cold water is refreshing, so it costs half. Air adds up to 15 at 26° on the same kind of slope. The site shows the water to a tenth of a degree. Rule R-T2.
- **A 10 has to be perfect.** The first fix for 10s started every hour 5 points higher, which let a glassy 20° morning with 19.7° water score a Glorious 8. Weather now carries more of the score (25 of it), and scores and bars round down: 89.6 is an 8, not a 9. Last summer replayed: two 10s (Clovelly, 23 Dec midday and 11 Feb morning), Glorious sessions 207, calendar posts 115. Rule R-SC1.
- **A perfect hour is 10/10 at any beach or pool.** An ordinary beach used to top out at 95 and a pool at 90, so only the snorkelling spots could ever reach 10: Mahon Pool on Thursday morning showed bars of 8 to 10 and scored a 6. Every hour now starts at 50 instead of 45, pools get the same 15 for wind as beaches, and pools no longer lose 5 for any breeze that isn't offshore. Snorkelling is a label only, with no points either way: it's a different activity and doesn't make a swim nicer. Last summer replayed: about half the sessions up a rating, 38 up two, none down; Glorious (8+) sessions 162 → 220, calendar posts (still 9+) 71 → 113, and pools lead 30 sessions instead of 7. Rule R-SC1.

## 2026-12-08

- **Clovelly holds up in a north-easterly.** The wind blows across the narrow inlet, so it raises no chop there, and nobody sits on sand, so none blows in their face. The chill still counts. The webcam at 4pm today showed calm water and people swimming in a 24 km/h north-easter the bot called 3/10; it now scores 5. Last summer replayed: Clovelly up a rating or more in 109 of 430 sessions, mostly north-easterly middays and afternoons. Rule R-W6.
- **Clicking "Beach Bot" reloads the page.** It opens the plain page, so a shared session or spot link clears. Your mode and region stay.

## 2026-12-07

- **Coming back to an open tab after half an hour counts as a visit.** GoatCounter only counted page loads, so someone who keeps the tab open and checks it each morning counted once. A quick switch away and back still doesn't count.
- **Tamarama is partly sheltered from a north to north-east wind** (+5, half of Bondi's shelter). A swimmer found calm water and a wind "present but not bad" there on 3 Dec in a 22 km/h north-north-easterly. Rule R-W6.
- **Words for every rating, not "Not worth it".** The headline says Glorious (8-10), Pretty good (5-7), If you're desperate (3-4) or Miserable (1-2). A 7 used to read "Not worth it", which sounded like a bad swim: a friend went to Giles Baths on a Friday it called that and found it glorious. The scores and the 8/10 bar are unchanged.
- **Giles Baths is no longer docked for high tide in a small swell.** It still loses 10 at low tide (too shallow) or when the sea is 1m or more. That Friday, 4–6pm scores 4, 6 and 7 instead of 3, 5 and 6: a forecast gust spike at 4pm still holds it back. Rule R-P5.
- **Wind is scored as chop, chill and sand, and warm air takes the edge off.** Chop on the water still depends on direction. The chill eases when the air the wind brings is warm (land air when it's offshore, sea air when onshore), but only up to about 30 km/h. Blowing sand and big gusts cost the same whatever the temperature. Gusts now count a quarter towards a felt speed instead of a flat penalty. Humidity counts too: dry air chills more, so a dry breeze bites about 2° more than a muggy one (the bot now fetches humidity). Last summer replayed: 50 sessions up a point or two, 24 down one (cool, gusty southerlies). The About page now draws it. Rule R-W8.

## 2026-12-04

- **Spear visibility is a band, not metres.** The site says murky, fair, good or clear instead of "about 7m". The metres came from scuba survey divers' calm-day readings, which run higher than what a spearo sees from the surface, and there's no one way to measure visibility anyway. Clear means a calm, dry day on the open coast. The score is unchanged. Rule R-SP1.

## 2026-12-02

- **Tidier site, a lighter first load** (chunk E of the review).
  - The About dialog's 17 drawings load the first time it opens, not with the page: the first download drops from about 191 KB to 36 KB.
  - "Worth it" (8/10) comes from the scores file's own threshold everywhere, not a literal 8 in four places.
  - The site's pure helpers (escaping, hour labels, calendar weeks) are in `format.ts`, and the browser's settings and visit counter in `prefs.ts`. The site has its first tests (Vitest, run in CI) for those helpers.
  - Keyboard focus stays where it was when the page redraws. Picking a session, or opening or closing a spot's card, used to rebuild the button you'd just pressed and drop focus to the top of the page.
- **Tidier bot internals, same behaviour** (chunk D of the review; the scores file is byte-for-byte the same, checked by the export test).
  - Each kind of spot says what it is (`kind`), and its map pin and swell window key come from that, instead of five separate checks (one guessed from which fields a spot had).
  - The day's reports (Beachwatch, lifeguards, council, buoys) are one plain object, `Reports`, passed as `reports`, instead of a dict that also carried attributes and travelled under the name `beachwatch`.
  - `forecast.py` now only fetches and parses the feeds. The look-backs over the hourly forecast (`Context`, the rain vote) are in `series.py` and the reports in `reports.py`, so scoring no longer imports the module that makes web requests.
  - A spot's call is a `Call` (score, spot, notes) read by name rather than as `x[0]` and `x[1]`. A session's best windows are one dict keyed by kind and name, not three kept apart by hand. Window lookups take a spot, never a name string, and `lead_call` gives the spot a session leads with.
  - Beach-specific rules (Clovelly's big-swell closure, Gordons Bay's "waves in the bay", Bondi's shelter from the north-east and exposure to a southerly, the southerly buster at Clovelly and Bronte, the bluebottle penalties) are fields on each beach, not names checked in the scorer, so a northern beach can have the same kind of rule. Scores checked identical before and after across weather that triggers each one.
  - `export.py` only shapes the scores file now. The week's freeze and the lifeguard and buoy logs are in `history.py`, and reading and writing the bucket in `storage.py`.
- **The hourly run can't lose its memory or skip a region** (from the architecture review, `reviews/architecture-review-2026-12.md`).
  - Reading last run's scores now fails the run on anything but "no file yet", so Cloud Run tries again. Before, a brief storage error started the week afresh and uploaded over this week's frozen calls and the lifeguard and buoy logs.
  - One region failing no longer stops the other from updating.
  - A run with nothing to post to the calendar no longer crashes.
  - Beachwatch, the BOM gauges, the lifeguard feed and the buoys are fetched once a run, not once per region.
  - The whole run uses one clock.
  - When Open-Meteo hangs, the run now gives up after three quick tries and lets Cloud Run start a fresh container, which now gets two goes instead of one. A hang tends to stick to one container: on 2 Dec eight tries over four minutes failed, and the fresh container connected straight away. A host that has run out of tries is skipped for the rest of the run, so the second region doesn't wait for it again.
  - New tests run the whole hourly cycle against a stand-in bucket and calendar.
- **The bot and site agree on the scores file's shape.**
  - The file now carries a version number. A site that's older than the file reloads to get the new code instead of misreading it.
  - A file the site can't show gives a message on first load instead of a blank page, and keeps the last good scores up on an hourly refresh.
  - A trimmed real export (`web/src/scores.sample.ts`, written by a bot test) is type-checked against `types.ts` in CI, so a field the bot adds can't go unnoticed. `types.ts` gained the fields it was missing.
  - The rule for changing the shape is at `SCHEMA` in `config.py`: adding a field is free, and a removed one stays readable for a week.
  - Gone: the old `scores.json` upload, the one-off cleanup of per-session calendar events, two unused region fields, and code for sessions frozen before surf, spearfishing and swell directions were added.
- **Deploys install what's tested.** The bot's image now installs the exact versions in `uv.lock` (the ones CI tests), not whatever was newest on deploy day, and `deploy.sh` runs the tests first. Mackenzies Bay, Turimetta and Fishermans Beach get their own swell windows; they'd been using the rough fallback for sheltered water. A test now checks every ocean beach and surf break has one.
- **Docs match the bot again.** SETUP.md had the old thresholds, schedule, session count, a renamed setting and an old `--json` usage. Fixed, along with the package description, the deploy header, a few stale comments, and two map layers whose colour fallback had slipped inside a comment. Both knowledge files now say up front that older rules are the research record and the code is what runs.
- **Slow feeds no longer stall a run.** About 1 run in 5 took around 8 minutes. Open-Meteo now gets 30 seconds to answer (it was 180) and is tried up to three times a few seconds apart, instead of failing the run and starting it again. Only hangs, dropped connections and server errors are retried, never "too many requests". When the wave buoys' server is down, the run now notices once, after two short tries, instead of once per region after three long ones. The backtest keeps its long timeout.
- **Cheaper to run.** The scores files are now stored gzipped (eastern 850 KB to 60 KB, northern 1.4 MB to 100 KB), so each visit downloads about 14 times less from the bucket, which was most of its cost. The deploy also sets a cleanup rule on Artifact Registry: keep the three newest bot images and delete older ones, instead of keeping all 61 (2 GB).

## 2026-12-01

- **Wylie's Baths reopens Tuesday 8 December.** The wall repairs are expected to be done by then, so 7 December is the last day it's ruled out (it was 8 December, which kept the reopening day closed). Rule R-P11.
- **Clovelly in 3D has its land and buildings.** The 3D view used to flatten the land to 3 m and leave out buildings. Now the cliffs, terraces, car park, surf club and houses stand at their true height, from the same 2018 LiDAR survey as the seabed (its building points, in a 7 KB file loaded only with 3D), under the aerial photo. Walls are a plain sandstone colour, since the photo only sees roofs. Underwater heights are still stretched 2.5×. The view starts higher to see over the cliffs.
- **Clovelly's underwater map shows its aerial photo again.** The photo came live from NSW Spatial Services' imagery server, which was taking over a minute to answer, so the map sat on a blank background. The photo for the map's box now ships with the site (a 280 KB WebP), and the map and 3D view both use it.
- **A region only shows the waters it has.** The Activity menu showed every water's tick in both regions (Pittwater in the eastern suburbs, Botany Bay in the north): the ticks were meant to hide, but their layout style overrode it. Now the east shows Harbour and Botany Bay, the north Harbour, Pittwater and Lagoon.
- **24 more swim spots, grouped by water.** Each beach is now on the ocean or on one of four sheltered waters, each with its own tick under Activity, shown only in the region that has it: Harbour (Sydney and Middle Harbour), Pittwater, Botany Bay and Lagoon. Sheltered spots never lead a session or go in the calendar. New:
  - Eastern suburbs: Mackenzies Bay (ocean); Rose Bay, Milk Beach, Lady Bay and Gibsons Beach (harbour); Congwong, Frenchmans and Yarra Bays (Botany Bay).
  - Northern beaches: Turimetta and Fishermans Beach (ocean); Reef Beach, Store Beach, Collins Flat and Davidson Reserve (harbour); Bilarong Reserve and Narrabeen Lagoon (lagoon); Clareville, Taylors Point Baths, Elvina Bay, North and South Scotland Island, The Basin, Great Mackerel Beach and Barrenjoey Beach (Pittwater). Paradise Beach Baths moves from Harbour to Pittwater.
  - Beachwatch-tested spots use their own site and rain thresholds; the rest borrow the nearest site. Poor-graded ones get the strict three-day rain rule. Left out: Gurney Crescent Baths (closed since 2023) and Bayview Baths (being rebuilt). The Turimetta surf break now uses Turimetta's own Beachwatch site, not North Narrabeen's. Research in research/new-spots-2026-12.md. Rule R-H1.
- **"Unpatrolled" label.** Spots Beachwatch lists with no lifeguards carry an "Unpatrolled" tag: Gordons Bay, most harbour spots (all but Camp Cove) and the new spots. It's only a label, so Gordons Bay and Turimetta can still lead a session. Rule R-PT5.
- **The "scores are old" warning waits 90 minutes, was 60.** The bot runs at quarter past each hour and can take a few minutes, and an open tab checks every 5 minutes through a 5-minute cache, so an hour-old file is normal for a while. It now warns once a run looks missed.
- **A good day all day is tinted green.** In the week's day cards, a day whose morning, midday and evening are all 8/10 or better gets a light wash of the same green as its scores, so a run of good sessions stands out at a glance. Finished sessions count on the call they had.

## 2026-11-30

- **A pool's tide only costs points now.** McIver's, Wylie's and Giles earned 10 points at their best tide (Mahon 5), which a beach has nothing to match, so on 3 Dec McIver's at low tide beat Clovelly 90 to 88 on the tide alone. The right tide doesn't make a pool swim better; the wrong one makes it worse. So the right tide now adds nothing and the wrong one costs 10 (Mahon 5). The Tide bar reads 10 until it costs, like water quality. A pool now tops out at 9/10. Rule R-P12.

## 2026-11-23

- **Gordons Bay goes on the waves in the bay, not the swell outside.** It was ruled out ("waves in the bay") whenever the open sea was over 1.2m from NE to SE, whatever the period. On 23 Nov that took it out all day for 1.2–1.3m of ENE wind swell at 7 seconds, while the cam showed the middle of the bay calm, with only surge on the rocks at the edges. It now uses the bot's own estimate of the waves inside the bay, which allows for each swell's direction and period, against Gordons' 0.6m limit. On 23 Nov that's 0.6m at dawn and under it from mid-morning. Rule R-S5.

## 2026-11-15

- **Beachwatch credited under its licence.** Its forecast feed turns out to be documented (the Data feeds page): open, no key, CC BY 4.0, 24 requests a minute, updated at 6am and 1:30pm. The bot was already using it as documented, with one request per region an hour. The About page now gives the licence, and the notes no longer call the feed undocumented.
- **"Pollution possible" costs less: 10 points, was 30.** Beachwatch says "possible" means the water is usually suitable for swimming, with caution for young children, older people and those with some health conditions. At 30 it cost more than heavy rain, and it knocked Clovelly from the best swim of the day to off the list on 15 Nov. Now it tips the balance between two otherwise equal beaches, and the note still shows. "Pollution likely" still rules a beach out. Rule R-R1.
- **The morning call gets Beachwatch's forecast.** A session's call freezes when it starts, and the morning starts before Beachwatch's daily forecast is out (about 6 to 8am). So every morning was called on the rain rules alone: on 15 Nov that put Clovelly's water quality at 10 when Beachwatch had it at "possible", and Coogee's at 1 when Beachwatch had it at "unlikely". Now a session that started today and was called without the forecast is called again, once, on the first run that has it, and that's the call it keeps. Rule R-R1a.

## 2026-11-13

- **The underwater map opens on a page left open across a deploy.** Each deploy renames the site's code files, so a phone tab opened earlier asked for the old Clovelly file, which was gone, and tapping "Under the water at Clovelly" did nothing. The page now reloads once when that happens and reopens the underwater map. The same fix covers the main map's code. It reloads at most once a minute, so an outage can't loop.
- **Clovelly in 3D.** The underwater map has a Map / 3D switch. 3D is the same 1m LiDAR seabed as a surface you turn and zoom (drag, pinch or scroll), with NSW's aerial photo draped over it (it's exported for the survey's own box and projection, so every cell lines up) and a see-through sea that rises and falls with the tide chart. Heights under the water are stretched 2.5× so the reef's ledges show, and the land is flattened to 3m so the cliffs don't wall in the inlet. Gaps in the survey (white water, buildings it left out) are filled from their surroundings. three.js (about 125KB gzipped) loads only when 3D is picked.
- **Clovelly's underwater map has a tide chart.** The hour slider is now the week's tide curve, scrolled sideways (a swipe, a mouse drag, the mouse wheel or the arrow keys) under a centre line; the map shows the water at whatever time is under the line, to five minutes. Each high and low is marked with its time, and night (8pm to 5am) is shaded. Depths are always in metres, whatever the height setting, and the aerial photo under it is now four pixels a metre, as sharp as the main map at its closest. Less text: the intro line is gone, a spot's readout is just its depth ("2.1m deep", no "reef or rock"), and the credits are one short line.
- **A shared spot link zooms the map to the spot** on a computer. The scores usually arrive before the map has loaded, so there was no pin to fly to yet, and the map refitted itself to the whole coast as the page settled. It now flies to the spot once the map's ready, and stops refitting once it's been moved.
- **Smaller map credits.** On a phone they were a box of 15px text four lines tall in the map's corner. They're now 10px, on two lines beside the Wind and Swell buttons, and the aerial photos' credit is just "© Spatial Services NSW". The full credits are still in About.
- **The map zooms in two more levels** (19, was 17): as fine as NSW's aerial photos go, about 30cm a pixel, close enough to pick out a pool's steps or the rocks at a spear entry.
- **Wylie's Baths is closed for repairs.** Randwick Council shut it on 3 November for about five weeks to stop the northern wall leaking. Until 8 December it shows as "closed for wall repairs" and never leads a session; that date moves if the works run over. The council's page is behind a bot check, so the dates are set by hand. Rule R-P11.
- **Fewer calendar emails.** Saturday's Clovelly event was rewritten 12 times in two days, and Google emails every change. Two causes. First, an event was rewritten whenever the second or third spot in a session's top 3 changed, e.g. Gordons Bay going from 6 to 7 and back, or Bondi swapping in for it as the models updated. The event is now only rewritten when its title (score, spot, sessions), times or place change; the rest of the description catches up then, and the link always has the latest. Second, on Thursday evening one run had every Saturday session down to 6, which deleted the event, and the next run put it back. A session now only comes out of an event once two runs in a row say so: the first run leaves the event as it is. Which sessions are on that grace is carried in the scores file, as the week's frozen calls are.

## 2026-11-12

- **Forecast rain is a vote of eight models.** Saturday's Clovelly dropped from 9 to 6, and its calendar event went, because the one model the bot read had moved to 14mm on Friday night, over Clovelly's 10mm limit. Five of the other seven had under 2.5mm. Rain still to come now comes from eight models (ECMWF, its AI model, ICON, GFS, UK Met Office, Canada, Japan, Météo-France), taking the third wettest: three have to agree. On two years of Sydney Airport's rain gauge, that caught about 60% of the 10mm days 1–2 days ahead, against 42% for the old model, for about the same false alarms. Saturday now reads 6mm. Rain that's fallen still comes from the BOM gauges. About has a figure of the vote. Rule R-RF1; the test is research/rain-forecast-verification.md and bot/scripts/verify_rain_models.py.
- **Northern Beaches Council's closures count.** The council posts a live status for every beach and rockpool. When it says closed (big surf, pollution, damage, a rockpool being cleaned), that spot is out for the rest of the day with "closed by council", as Randwick's lifeguard closures already were. Read hourly. Rule R-LG3.
- **Measured waves from the buoys.** Today's sessions show what the wave buoy measured last, next to the forecast: the Sydney buoy for the eastern suburbs and the Collaroy–Narrabeen buoy, a kilometre off Narrabeen, for the northern beaches (e.g. "Sydney buoy 1.2m SSE @ 15s · 11am"). It's hidden once the reading is 3 hours old. Every 3 hours a reading is logged next to the model's figures for a month, to check the model against. The scores don't use it yet. The buoy service is slow at times, so it's asked once per run, up to three times, and when it still fails the last reading stands. Rule R-LG4.
- **Today's water temperature comes from the lifeguards.** The sea temperature was the marine model's, a reading offshore that said 20°C all week while Coogee's lifeguards measured 17°C this morning. Today's sessions now use the middle of the lifeguards' readings (Clovelly, Coogee, Maroubra), shown as "Water 19° lifeguards", and it drives the cold-water note and spear's water temperature. Later days still use the model. Each reading is logged next to the model's figure, so the model can be corrected once there are a few weeks of them. Rule R-LG2.
- **It's Beach Bot.** The page title, header and link previews said "Beach Calls" and "Best beach sessions in Sydney's eastern suburbs". They now say Beach Bot, "Swim, surf and fish in Sydney.", and the page has Open Graph tags so WhatsApp, iMessage and Slack show that when a link's shared.
- **The page scrolls in every mode on desktop.** Swim mode was still locked to the window's height with the map and list squeezed in; it now scrolls like surf and spear, with the map and list in their own screen-high block.
- **The reason sits under the spot name** in the top card ("Barely any wind · calm water · clean water"), rather than wrapping back to the start of the row.
- **About uses the page's own visual cues.** "How it works" is now a key of the score pills (8 worth going, 9 in the calendar, 6 so-so, 3 don't bother, 0 out), the AM/MID/PM labels, the ringed best hours on a mini strip and a dashed early-forecast day. "Swim, surf or spear" is a key of the actual tags (Harbour, Snorkel, Intermediate, Advanced and Expert, Pros only, Experienced, Not checked yet) and a tiny swell-and-tide chart, each with a few words.
- **A picture of wind swell against groundswell** in About (chop.svg, drawn by draw_about_figures.py): the same 1.5m from above, short crossing crests with whitecaps against long even lines, and how big each breaks at a beach by the score's own formula (about 1.3m against 1.7m). It replaces the sentence that said so.
- **A shorter About.** The opening sections (how often, what a score means, swim or surf, the surf reefs, spear mode, the swell chart) are now two short paragraphs: how it works, and swim, surf or spear. The detailed explainers below are unchanged.

## 2026-11-11

- **Share a spot.** An open card has a Share button (the phone's share sheet, else the link's copied), and the address follows the open card, so it can be copied as it is. A spot link (`?s=<session>&spot=<id>`) opens the page on that session with the card open, the map on its pin and the list showing on a phone. It opens in the spot's own mode (its id starts with its kind: `surf-`, `spear-`, `harbour-`...), and a harbour spot shows even with Harbour unticked, for that visit only. Clovelly's link with `&depth` opens the underwater map too.
- **Tidier visit counts.** GoatCounter counted each visit under the page's full address, so every session link (`?s=`), mode (`?mode=`) and the slash at the end made a row of its own. Visits now all count as `/beach-bot`. What people do is counted as events instead: `link/<spot>` (opened a shared link), `share/<spot>`, `mode/surf`, `mode/spear` and `clovelly-depth`. Where visitors came from (WhatsApp and so on) GoatCounter records anyway. The About note says so.
- **Fix: heights in metres are rounded to one decimal.** The formatter said it rounded but didn't, so the Clovelly map could read "3.5500000000000003m deep". It now reads 3.6m everywhere (feet were already whole).
- **Swell and wind lines show over the aerial photos.** In light mode the swell lines were a dark teal that vanished against the dark sea in the photos. With Aerial picked, both now draw in bright white (the map sets its own colours, so the rest of the page keeps its theme).
- **Mosman and the lower north shore,** on request from friends there: Balmoral Baths, Edwards Beach, Chinamans Beach, Clifton Gardens (tagged Snorkel), Clontarf, Northbridge Baths, Hayes Street Beach and MacCallum Pool, as harbour spots in the northern region (tick Harbour in swim mode). All are Beachwatch-tested except MacCallum, which goes on Hayes Street's water. Rule R-NH1 in northern-beaches-knowledge.md; research in research/mosman-harbour.md. Gurney Crescent Baths is left out: closed since 2023.
- **The swell chart shows the whole week.** It used to start on the first session still to come, so by Wednesday, Monday and Tuesday were blank. It now starts on Monday, with the days already gone from the forecast's week of look-back. Clovelly's underwater map gets those days' tides too.
- **Spearfishing, a third mode** (Settings: Swim, Surf or Spear). Rules R-SP0 to R-SP7 in beach-knowledge.md §4.9; research in research/spearfishing-*.md and research/spearospotter-notes.md (ideas from a friend's spearoSpotter and from spearo.app).
  - **Shore spots, only ones it's legal to spear from** (19 to start; 26 with the seven below):
    - **Eastern:** North Bondi, Wedding Cake Island, Lurline Bay, Mahon Pool, South Maroubra, Long Bay, Little Bay, Cape Banks, La Perouse, Kurnell bay side, the Leap and Yena, Camp Cove.
    - **Northern:** Freshwater Head, Long Reef, Narrabeen Head, Bungan Head, Bilgola Head, Little Head, Barrenjoey Head.
    - Closed waters, the outfalls, Magic Point and Bare Island (shut until about late 2027) aren't listed, so the site doesn't repeat the rules: they're implied. The closures were checked against the live DPIRD pages.
    - Each card says how to get in, e.g. "In at the boat ramp, not the beach". Long swims, jump entries and exposed points are tagged Experienced; the headlands set up from guides alone are tagged Not checked yet. Neither makes the call.
  - **Six bars:**
    - Visibility (40%), predicted in metres from the reef's usual clarity, the last three days' swell there, a week of rain and the season. Fitted to the Reef Life Survey's dated visibility readings: 331 site-days, 2009–2025 (bot/scripts/fit_spear_vis.py).
    - Surge (25%): how far the water moves on the bottom at the dive depth.
    - Wind, tide, light and water temperature.
    - Visibility and surge set the ceiling.
  - **No-gos:** storms, waves breaking over the entry, a lagoon flushing after rain, and the harbour after rain.
  - **"May be murky down deep":** a note for clear-on-top, milky-below days, from settling sand, cold upwelling or old runoff. It didn't flag 7 Nov, when the water was milky at 3 m: nothing in the forecast explains that day.
  - **On the site:** the top card leads with predicted visibility; each card says what it's like on the reef ("About 8m visibility · under 1ft of swell on the reef · next to no surge"); the swell chart shows in spear mode too.
  - **The forecast now looks back a week** (was four days), for the rain index, and reads the ocean current.
- **Easter egg: under the water at Clovelly.** Clovelly's card has a link to a 1m depth map of the inlet, built from the 2018 NSW marine LiDAR point cloud (about 2 seabed points per square metre; bot/scripts/build_clovelly_depth.py, tiles ordered free from ELVIS and kept out of git). A slider runs through the session's day hour by hour, and the water over the seabed follows the forecast tide. It sits on NSW's aerial photo of the inlet, exported in the survey's own map projection so the two line up: the concrete and rocks are the photo, and only the water is coloured, see-through, in 1m depth bands with light relief shading. It starts at Clovelly's best hours, and you can hover or tap for the depth and whether it's reef or sand. Research in research/clovelly-bathymetry.md.
- **Spearfishing reefs from the NSW seabed survey.** Each spot's pin now sits on the nearest reef to its entry at 3–15 m, found from NSW Marine LiDAR 2018 depths and the NSW Marine Habitats reef map (bot/scripts/build_spear_reefs.py). Its card says what's down there ("Reef, with drop-offs, 4–14m deep"), and surge is worked out at the real reef depth rather than a guess. Rule R-SP8; data sources in research/spearfishing-data-sources.md.
- **Seven more spearfishing spots,** ideas from spearo.app, checked against the survey: Mackenzies Bay (Flat Rock), Henry Head (Experienced), Boat Harbour, Dee Why Head (North Curl Curl's reef), Mona Vale Headland, Newport Reef and Avalon's north headland. The last five and Boat Harbour are tagged Not checked yet.
- **Aerial photos on the map:** a layers button in the map's top-right corner picks Map or Aerial (NSW Spatial Services' imagery, where reefs show as dark patches against the sand), and the page remembers it. The credits line wraps in its own corner rather than reaching across the Wind and Swell switches on a phone.
- **A clearer fish icon** for spear spots: one outline with a forked tail, so it reads at pin size.
- **Fix: a surf break's best hours overwrote its beach's.** Session windows were keyed by name, so Maroubra, Bronte and Coogee's swim cards showed their surf break's best hours (and the strip ringed those). Surf breaks and spear spots now keep their own.

## 2026-11-10

- **Nine more breaks, tagged "Not checked yet".** These were left out for want of dated sessions, but they're well-known breaks and worth showing. Their numbers come from the surf guides, and they stay out of the surf call and the calendar until real days back them up (`checked=False`, rule R-SU10).
  - **Northern:** the Wedge (the north end of Whale Beach, measured at the pin so NE swell gets in), Little Avalon, Turimetta, Bungan, Bilgola, Whale Beach, and Diggers Rights (pros only).
  - **Eastern:** Diamonds (pros only, Diamond Bay) and Voodoo (pros only, Bate Bay, facing south).
  - **How often they're good:** each scores 8+ on about 0–9 days a year over the archive. Diamonds and Diggers Rights had their minimum sizes nudged so the slabs come out rarer and Diggers Rights a touch more often.
- **Pros-only spots, scored so you know when to go and watch.** Cape Solander, Queenscliff Bombie, Deadmans and Long Reef Bombie, from research/pro-spots-dated.md. Rule R-SU9.
  - **New level, "pro":** tagged "Pros only". Like advanced and expert breaks, they never make the surf call or the calendar.
  - **Watch from:** each card has a line saying where to watch from, such as "Watch from the whale-watching platform at Cape Solander". Ben Buckler and Wedding Cake Island get one too.
  - **Backtested on dated big days:**
    - Solander's good days score 6–8.
    - Queenscliff Bombie scores 1 on the big south swells that only "tickled" it and 7 on an east swell it was ridden on.
    - Long Reef Bombie's good day scores 8.
  - **Deadmans** needed facing ENE (sheltered by North Head) and a 2m minimum to score its ridden days 5–7.
  - **Still left out:** Voodoo, Honeycomb (part of Lurline Bay), Diamonds, Diggers Rights, Kelso Beach and Lighthouse Rights. Each has no dated sessions or no location.
  - **Research fix:** a Deadmans date in northern-reefs-dated.md was a misread (2 Apr 2022, not 2 Jan) and is dropped.
- **Six more surf breaks on the northern beaches,** from research/northern-reefs-dated.md. The dated sessions come from realsurf's Dee Why reports, Sprout Daily's Manly blog and Tracks. Rule R-NSU6.
  - **The breaks:**
    - Queenscliff (Manly's north end, a size bigger than South Steyne on south swell).
    - The Bower (Fairy Bower with Winki Pop; advanced; faces the open ESE rather than borrowing Shelly Beach's).
    - Collaroy's south corner (the hideout in a southerly: S–SW wind at half strength, low exposure behind Long Reef).
    - South Narrabeen, Mona Vale and North Avalon (intermediate).
  - **Fixed:** R-NSU3 now counts Collaroy as a southerly hideout.
  - **Backtested 2022 to 2026:**
    - South Narrabeen's good days score 6, 8 and 8, and its poor days mostly 1–3.
    - Collaroy's "Everybody's at Collaroy" day scores 6.
    - The new breaks score 8+ on about 2–10 days a year.
    - Two tunes came from the dates: South Narrabeen now closes out above 2.6m, and Collaroy gets less of the swell.
  - **Left out:** the pros-only bombies, the locals' and bodyboard spots, and four breaks with too few dated sessions (Bungan, Little Avalon, Turimetta, the Wedge).
- **Surf mode shows the swell.** Feedback from a surfer: they want to see the swell. Ideas from open-swells (ideas only: it has no licence).
  - **Every train, in the top card:** the Ocean line has a chip per wave train at the middle of the session's best hours: the main swell, a second swell and the wind chop. For example "3ft ENE @ 6s · 1ft SSE @ 9s · Chop 1ft NNE @ 2s". A groundswell hiding under wind swell now shows. Exported as `conditions.trains`.
  - **At each break, on its card:** each train's height once it gets there (that break's exposure to its direction and period, then breaking height), biggest first. For example "Under 1ft ENE @ 6s, under 1ft SSE @ 9s at the break". Several breaks can share the top score, so this sits on every card rather than only the top one. Exported as `here.trains`.
  - **A swell chart for the week** (`swellchart.ts`):
    - each train offshore hour by hour: the main swell as a filled area, the second swell and the chop as lines
    - arrows every six hours for the way the main swell comes from, and the tide underneath in its own sand colour. The legend lists the tide too, and the chop's key is dashed like its line, so the two greys aren't confused
    - night shading and the selected session as a band
    - hover or drag for a readout; tap to jump to that session.
    - open a break's card and the chart adds that break's own line: the wave height at the break, hour by hour, over the offshore swell, so you can see what its shelter does. The legend and readout name the break. Exported as `swell_hours.breaks`, by spot id.
    - Exported as `swell_hours`, every forecast hour, about 50 KB with the breaks. It works on a phone.
    - On desktop, surf mode scrolls the page so the chart doesn't squeeze the map and list. They keep a full-height block under it. Swim mode stays a fixed-height page.
  - The main swell's period is the longer of its own and the whole sea's, as the surf score reads it (R-SU6). Swim mode is unchanged.

- **Each spot's card says what it's like there, not out at sea.** Feedback: are the chips beach-specific? They aren't. Wind, air, rain, swell, water and tides are one value for the whole coast. So every spot's card now has a short line with what is specific to it: the waves at its sand or break, and which way the wind blows there (offshore, cross-shore, onshore, or sheltered, such as Bondi's north end in a nor'easter). For example "Under 1ft at the sand · cross-shore". Exported as `here` on each score.
- **The top card names its top pick, and the bars live in the cards.** Clicking AM, Midday or PM didn't make it obvious the top card's hours were one spot's. Its bars were the typical beach's, so they could disagree with the headline score. Now:
  - the headline's spot name ("Clovelly · 8/10") opens its card and flies the map to it, and its hours sit under it with the best ones highlighted (no caption line, to save space)
  - the top card has no bars. Each spot's own bars are in its card, so they always match its score.
  - tried and dropped: taking the hours out of the top card and auto-opening the top pick's card instead. On a phone the hours ended up a long scroll from the session you tapped.
- **Visit counts with GoatCounter.** One script tag in `index.html` gives daily unique visitors, page views and referrers at beachbot.goatcounter.com. It uses no cookies, needs no consent banner, and doesn't count localhost. The About section says so.

## 2026-11-09

- **Seven more surf breaks in the eastern suburbs, tagged by level.** Ben Buckler and Wedding Cake Island (expert), Clovelly Bombie, Lurline Bay and Malabar (advanced), and Mackenzies and Maroubra (north end) (intermediate).
  - **New per-break fields:** a level, a minimum size at the break, the swell directions it breaks on, and a best tide where known. Reefs want groundswell: short-period swell scores lower on them. Rule R-SU8.
  - **Swell windows:** the bombies and Malabar's point are measured at the pin rather than walked back to the shore (`at_pin`).
  - **Water:** Ben Buckler and Wedding Cake are out past the drains, so rain there is a warning rather than a closure.
  - **Kept out of the call:** advanced and expert breaks are scored and shown on the site with an amber tag, but never make the session's surf call, the event's top 3 or the calendar.
  - **Checked against about 150 dated sessions** (research/eastern-reefs-dated.md, mostly a local's daily filmed surf check):
    - Clovelly Bombie scores 8 on all three of its good days.
    - Malabar was retuned to need a big swell from E to S.
    - Mackenzies was retuned to take S swell and prefer low tide.
    - Maroubra's north point is left out: two rounds of searching found no dated session that names it (research/maroubra-north.md).
    - Maroubra (north end), the Dunny Bowl corner, is scored instead. It's out of the N–NE wind (new `wind_shelter`, which scores that wind at half strength), so in a nor'easter it beats the open beach by 1–3 points.
  - **Backtested 2023 to 2026:** the bombies and Malabar are good 1–3 days a year, Mackenzies about 13 and Maroubra's north corner about 15. The original four breaks are unchanged.

- **Smoother swell animation.**
  - **No more jump once per crest:** each crest now keeps its own pattern the whole way across. Before, the loop wrapped every crest spacing and each crest took on its neighbour's gaps, so the whole field jolted.
  - **Arcs fade in and out:** each arc fades in, travels, fades out and comes round again, out of step with its neighbours, so nothing pops in or out.
  - **A slight trail:** three fainter copies just behind each arc.
  - **Eased changes:** the layer fades in and out when switched, and cross-fades to a new swell when the direction or period changes between sessions. A change in height just brightens or dims the lines in place, so scrubbing hours doesn't flicker.
- **Runs every hour around the clock instead of 4:15am to 9:15pm.** The site no longer says "updated 7h ago" overnight, and the overnight model updates reach the morning calls before the 4:15 run. It still fits Cloud Run's free tier, at about 40% of the free compute.
- **A Swell switch on the map, next to Wind, off by default.** It draws faint swell lines drifting the way the swell is travelling, in the spirit of Windy's and Surfline's swell maps.
  - **Shape:** each crest is a short arc bowing forward in the middle, staggered so it reads as sea rather than a grid.
  - **Period:** long-period groundswell gets wider-spaced, quicker lines; short wind swell gets tight ones.
  - **Size:** bigger swell draws brighter.
  - **Open ocean only:** the lines are clipped to the open ocean using an outline built from the OpenStreetMap coastline (`scripts/build_sea_mask.py` writes `web/src/sea.json`), cut across the heads so they stay off land, the harbour, Botany Bay and Broken Bay/Pittwater.
  - **Switches:** Wind and Swell are now one small pill of icon chips that fill in when on, replacing the full-size toggle. The browser remembers each.
  - **Layering:** both the wind trails and the swell lines now draw under the score pins rather than over them. Each has its own map pane below Leaflet's markers, held in place on screen as the map pans.
  - **Reduced motion:** with reduced motion on, the lines are drawn still.
  - **Data:** scores.json now has the swell direction in degrees (`swell_deg`); older files fall back to the compass point.

- **The surf score is checked against real days, and two fixes make good days score like good days.** I collected 38 dated days since 2023 from Tracks, Weatherzone, ABC, Aquabumps and dated surf checks (in research/surf-history.md), plus a 12 Apr 2026 drone clip of Maroubra at 4–6 ft. Bad and flat days already scored low, but good days had a median of 5/10, and Maroubra on 12 April was a 7.
  - **Period:** surf now reads the longer of the swell period and the whole sea's period. The forecast's swell period runs about 3 s short on groundswell days: 6.8 s against a 9.65 s peak on the morning of Bronte's 6–8 ft barrels, 11 Apr 2024. So nearly every groundswell missed its quality points.
  - **Offshore wind** is now judged against how fast the waves are breaking. Under the old rule anything over 20 km/h was poor and gusts of 40+ cost more; now a 21 km/h westerly is ideal on 1.5 m of groundswell but too much on a 0.6 m wave. The physics behind it is in research/offshore-wind-surf.md.
  - **Unchanged:** cross-shore and onshore wind, and swimming.
  - **Result:**
    - Good days: median 7, with 5 of 18 at 8+ (was 2).
    - Maroubra on 12 April: 9/10.
    - High-confidence storm, East Coast Low and closure days: still 1–4.
    - Days with a break at 8+: about 28 a year, up from 9, so expect more surf calendar events.

- **About explains swell types and refraction, with two new figures.** Before step 1, "First, two kinds of swell" covers wind swell and groundswell and why period matters. Its figure is drawn to scale: a 6 s wind swell (56 m between crests, about 17 km/h) and a 14 s groundswell (306 m, about 39 km/h) over the same 600 m of sea, plus a side-on seabed showing where each starts to feel the bottom (half its wavelength: 28 m deep about 2 km out, against 153 m about 30 km out). Step 2 now opens with a headland: an 8 s and a 14 s swell from the ESE meeting a made-up point. The crests come from solving each period's arrival time over the seabed (wave speed from depth, Dijkstra over 16 directions), and the rays are traced square to them, so the drawing is computed rather than sketched. It shows both swells wrapping, the groundswell turning much further out and lining up with the bay's beach, and the rays bunching on the point and fanning out across the bay. Rick Salmon's *Introduction to Ocean Waves* (Scripps) is cited in the sources for the physics.

- **Settings behind a cog**, top right next to the info button. It has swim or surf, the coast (Eastern suburbs or Northern beaches, moved out of the header) and units: wind in km/h, knots or mph, waves in metres or feet (whole feet, as surfers say it), and °C or °F. Units change only what's shown, including numbers in the bot's notes and the lifeguard reports ("~1.4m at the beach" becomes "~5ft at the beach"); scoring stays in km/h, metres and °C. Settings are saved in the browser, ready to become account preferences later. The line under the title says which coast and mode you're on ("Eastern suburbs · Swim").
- **Swim or surf.** A setting picks which model the whole site follows. Swim is the default and is the site as it was, minus the surf breaks (Surf is gone from the Activity filter). Surf mode changes the whole page:
  - the week grid shows each session's best surf break on the surf scale;
  - the call says "Worth it" when the surf's pumping (8/10 or better);
  - the headline shows that break's bars and hour strip;
  - the list and map show only the surf breaks, with filled badges, since nothing else is on screen to tell them apart from.

  The site remembers your choice, and `?mode=surf` in the link opens surf mode. scores.json now has each session's surf call (break, score, and whether it's in the day's surf event) and the surf threshold, so the site shows what the calendar posted. The About dialog explains the two models.

- **The lifeguards' morning reports count on the day.** Randwick Council's lifeguards post a report each morning for Clovelly, Coogee, Maroubra and Little Bay (RSS feed, usually by 8:30am). The bot reads it on every run and only takes today's reports: an older one, like Clovelly's Sunday report still in the feed on Monday, is ignored. A beach they've closed is out for the rest of the day, with the reason "closed by lifeguards"; its ocean pools aren't. On 9 Nov this closed Coogee and Maroubra in a 2m south swell. Bluebottles sighted cost the beach its usual bluebottle points whatever the wind has done, and "none sighted" drops the wind-based guess. If the feed is down, scoring goes on as before.
- **The site shows the report under a beach's conditions** for today's sessions: status, waves, rips, bluebottles, water temperature and the lifeguards' own words. About has a step for it (11. What the lifeguards say) and credits the feed.
- **Reported vs modelled wave height is logged** in scores.json (`lifeguard_log`, kept 120 days): one row per beach per morning, to tune each beach's swell exposure against. The first morning already shows the model under-reading a big south swell: the lifeguards had 2m at Coogee and Maroubra, and the model had 0.9 m and 1.2 m.

## 2026-11-07

- **Surf bars shrink with the waves.** A surf score starts from 5 and the wave size scales the quality, wind and weather points (tiny waves keep a third of them), but the surf bars showed those points before the scaling: Bondi (south end) this evening read Wind 6, Wave size 6, Wave quality 6 and Weather 10 for a 2/10. Now each bar is what the part actually adds, as a share of the most it could: Wind 1, Wave size 4, Wave quality 2 and Weather 5.
- **Swimming leads; surf is on its own scale.** A session's call, score and "worth it" now come only from the ocean beaches and pools: surf never leads (it led 20 of 405 worth-it sessions since Nov 2024) and doesn't count towards a session's score, since a surf 8 (waves, wind, swell) isn't a swim 8. Surf breaks stay on the site for anyone who surfs, with outlined badges and pins rather than filled ones, sorted after the swims. When the surf's pumping (8/10 or better on its scale, kept until it drops below 7) the calendar gets a separate "🏄 Surf 8/10 Maroubra · Sat morning" event for the day, never mixed into the swim event: about 15 days in two years.
- **Hour by hour.** Under each session's call, and in each spot's card, a strip shows every hour of the session coloured by its own score, with the best two hours (what the score is) ringed, storms marked ⚡, ruled-out hours greyed and hours already gone faded. Underneath it says when the best two hours are and, when storms or a closure end the session after them, that too ("Best 2–4pm · ⚡ storms from 4pm"); the calendar event says the latter. Clovelly this evening was a 7 for 2-4pm and gave no hint of the storms from 4pm. The scores file carries each spot's hours, so it's about twice the size.
- **Every day is three sessions: morning (sunrise to 11am), midday (11am to 2pm) and evening (2pm to sunset)**, the same on weekdays and weekends. Weekdays used to be before work (to 10am) and after work (from 4pm), and weekends skipped 11am to 2pm; not everyone works nine to five. Each is still scored on its best two hours, locked in when it starts and posted like the others ("8/10 Bondi (north end) · Sat midday"). Backtested from Nov 2024 (eastern suburbs): 364 posts instead of 201, mostly new middays (124) and weekday evenings now starting at 2pm (63, up from 36).
- **The calendar holds out for 9/10.** Sessions at 9/10 or better go in the day's event (8/10 is still "worth it" on the site), and one stays in until it drops below 8/10. The 🔥 is now for a 10/10. Backtest from Nov 2024 (eastern): about 42 event days a year, 0.8 a week, two or three a week in January and February and almost none from May to October.
- **No part of the score goes past its top**, so a 10/10 needs every part at full marks. Bondi (north end)'s north-easterly bonus could lift its wind to 25 of 15 and make a 19° water morning a 10/10 (three of the eight 10s since Nov 2024); now the bonus still helps a north-easterly but stops at full marks, and the bars always add up.
- **Every bar is a part of the score.** The bars under a spot (Wind, Calm water, Weather, Water quality; a pool's calm and tide; a surf spot's waves) used to be worked out on their own rules, so Clovelly's midday read 10, 10, 8 and 10 and still scored 7: the Wind bar liked the light breeze, the score didn't. Now the scoring keeps its points for each part, and each bar is those points out of 10: 10 is the most the part can add, and each step down is 5 points the score didn't get. Weather counts warmth where the day's heading, rain, cloud and warm water. The About dialog has a table of what each wind is worth (how the bars work was too much detail for it, so it stays out).
- **A light breeze is good whichever way it blows.** Wind points at a beach go by strength first: under 8 km/h is the full 15 from any direction, 8-15 km/h is 12 offshore, 8 cross-shore and 3 onshore, and direction matters more as it strengthens (stronger winds score as before). Clovelly's midday today, 6-10 km/h across the inlet, goes from 76 to about 85. Backtest from Nov 2024 (eastern): 203 calendar days instead of 189, 9/10s up from 77 to 103, and Clovelly leads 66% of posts (51% before).
- **One calendar event per day.** A day's good sessions are bundled into a single event ("9/10 Clovelly · Sat morning & evening") running from the first to the last, with each session's call, top 3 spots and conditions in the description. A session stays in until it drops below 7/10, and the event goes once none are left; once it's started it's left alone. Old one-per-session events are cleared the first time a day is posted the new way. Backtest: 189 events over two years instead of 274 (1.8 a week, about 3 a week in summer).
- **Weekday middays are on the site but never in the calendar**: most people can't get away at lunch on a workday. A good one still says "Worth it" on the site. That leaves 274 calendar posts in the backtest instead of 364 (201 before the three sessions).
- **The site stacks AM, MID and PM under each date** on phones and desktops alike, and finished sessions can be opened again: greyed in the week, with "Finished" on their card and the call they had before they started. A midday card shows the tides from 9am to 4pm and no sunrise or sunset.
- **No more best-window times** ("best 11am–1pm") on the site or in calendar events. The score still comes from a spot's best two hours; the session's times are the ones that matter.
- **The About dialog has a 24-hour clock of the three sessions**, and the warmth figure shades all three.
- **Where the day's heading is read off the land, not the land/sea blend.** The bot averages an inland and an offshore grid cell to get the temperature at the beach, and on sea-breeze days the sea cell drags that 4-5° under the day's real high. On 7 Nov the land cell said 28°, Observatory Hill measured 29.4° and the blend said 24°, so Freshwater's morning got no warmth points and scored 76 instead of 85. A morning now looks ahead to the land cell's high (an evening keeps the afternoon's land high, and a southerly change is spotted on the land series too), still less 3°, so the full warmth bonus needs a day of about 29° as intended. The hour itself is still scored on the blend, and the temperatures shown are unchanged. Only once the water is 20° or warmer: a hot spring westerly heats the land but an 18° sea is still an 18° swim. Backtested from Nov 2024 (eastern suburbs): 15 more sessions posted (186 to 201), none lost, and 9/10s up from 39 to 66, mostly hot summer mornings.

## 2026-11-06

- The poo in the About dialog's stormwater picture is drawn in SVG instead of an emoji (a floater, not a cartoon pile), so it looks the same on every device and in both themes.
- **No penalty for unpatrolled hours.** Exposed beaches (Beachsafe hazard 6 or more: Bondi, Tamarama, Bronte, Maroubra and the northern equivalents) lost 15 points before 7am and after 7pm (5pm in winter) for having no flags up. That's gone: a dawn or dusk swim is scored on the conditions.
- **The About dialog covers everything a score takes in**, with a figure for each: water quality after rain (how much rain each beach can take, with a stormwater drain and what comes out of it), warmth by where the day is heading (a day going to 30° with a southerly), what rain, cloud, storms and air and water temperature are worth in points, ocean pools and the tide, and the winds that bring bluebottles. The figures load from `web/src/about/` on their own, and the map drawing decides land from sea with three rays instead of one (Maroubra came out inside out).
- **The About dialog's wind step is drawn, not just a compass.** A side-on picture of the same swell under an offshore wind (smooth and clear) and an onshore one (chop and whitecaps), and Coogee's map with arrows blowing in from every 15°, coloured offshore, cross-shore or onshore. The text now also covers wind strength: glassy under about 8 km/h, offshore stops helping past about 25 km/h, and gusts count against any wind.
- **The About dialog walks through the swell model step by step**, with figures drawn from the bot's own data (`scripts/draw_about_figures.py`, replacing `draw_bondi_example.py`): finding North Bondi's open ocean from the coastline, up close and zoomed out to Maroubra (the lines just west of south cross the bay and land between Bronte and Maroubra), Collaroy's share by direction at 8 s and 14 s (soft window edges and wrap round Long Reef), how much of a swell reaches North Bondi from each direction (a fan of lines coloured green, amber and red, in the same style as the first figure), breaking height by period at a beach and a surf break, and which winds are offshore at Coogee. It also covers each wave train being scored on its own direction and the blend with local knowledge. The sources list now credits the OpenStreetMap coastline for the swell windows.
- **Fewer "event updated" emails.** An event is now only rewritten when its title (score, spot, session), times, place, or the top 3 spots and their scores change. The 4am run rewrote Saturday's Clovelly event because the sea forecast nudged from just under 20° to 20°, which dropped a "cold water" note from the top 3 spots. Spot notes and the best window no longer count.

## 2026-11-05 (night): longer sessions, and warmth by the day

- **Calendar titles are just the call**: "8/10 Clovelly · Sat morning". The wind and the air/water temperatures ("23°/20° water") move out of the title; they were already in the description.
- **Events are only rewritten when the call changes** (the score, the spot, the times, the best window or the top 3 spots). The description's "Updated" time changed every run, so every hourly run rewrote the event and Google emailed an "event updated" each time.
- **Calmer wind trails on the map.** They scale with how wind feels (its force grows with the square of its speed), so 8 km/h is a slow, faint drift and 30 km/h still streaks. Gusts are a brief puff every several seconds instead of the trails surging up to the full gust value half the time: forecast gusts are the strongest few seconds in the hour. Saturday's 8 km/h gusting 21 at Clovelly peaked at the speed of a 21 km/h wind before; it now moves at about a fifth of that.
- **Weekday sessions run to 10am and start at 4pm** (were 9am and 5pm). Weekends are unchanged (to 11am, from 2pm).
- **Warmth counts where the day's heading**, not just the hour. A morning gets credit for the warmth still to come up to 1pm, and an evening keeps the afternoon's, less 3° either way, so the full warmth bonus effectively needs a day of about 29°. After a southerly change (4° or more below the afternoon's peak) an evening is scored on the temperature it actually is. A 7am Clovelly swim on a day going to 30° used to score as a 22° swim and couldn't reach 10/10. The temperatures shown on the site and in events are still the real ones.
- Backtest since 2023: 68 good days a year instead of 43 (321 posts instead of 191), and 🔥 days from about 6 to 18 a year. Summer (January to March) averages about 15 posts a month, up from 11. Without the 3° allowance it was about 100 good days a year, too many to mean "go today".

## 2026-11-05 (evening): swell from the coastline

- **Each spot's swell window is measured from the coastline** instead of four hand-set numbers. From just off each beach (and from each surf break, near the sand where it breaks) a line is drawn every 2° out to sea against the OpenStreetMap coastline: bearings that reach open ocean are the window, and the headlands are the shadow. It picks up Ben Buckler over Bondi's north end, Wedding Cake Island off Coogee, Long Reef over Collaroy and Barrenjoey over Palm Beach without being told. `scripts/build_swell_windows.py` rebuilds it; the result is `swell_windows.json`.
- **Swell bends and wraps by period.** Long-period swell bends further toward the beach as it shallows, so a south groundswell gets into corners a short south swell doesn't (Collaroy in SSE: 0.58 of the swell at 8 s, 0.75 at 14 s). Window edges are soft, about 0.7 of the height right at a headland's line and fading behind it (Kraus's fit to Goda's diffraction diagrams), and wind chop spreads further round than groundswell. Oblique swell loses some height spreading along the coast.
- **Period scales height smoothly** instead of jumping 1.3× at 12 s: period^0.4 at the swimming beaches (Komar & Gaughan's breaker formula), period^0.7 at the surf breaks (fitted to the old size-by-period table and the Bondi webcam check).
- **The hand-set exposures stay as local knowledge**: each spot's result is halfway (in log terms) between the geometry and the old NE/E/SE/S numbers, until real data replaces them. They mostly agree for E and SE swell; harbour beaches keep their hand-set numbers.
- Backtest since 2023: 191 posts instead of 185. Bondi's north end wins 8 more easterly-swell days that Clovelly used to lead (the geometry has Ben Buckler sheltering it more from the east than the old 0.5), and three south-swell surf days at Bondi's south end drop out (1.4 m of S swell now reads about 1.1 m at the break, below the sweet spot).
- **How it works, on the site**: the About dialog has a North Bondi example, drawn from the bot's own data (`scripts/draw_bondi_example.py`): the coastline, Ben Buckler, the open swell window, how much of a NE, E, SE and S swell gets in, and which winds are offshore there.
- Next: the NSW Nearshore Wave Tool (CC BY 4.0) has a modelled transfer to the 10 m contour off every open beach. Access has been requested; its numbers would replace the geometry and the hand-set prior.

## 2026-11-05

- **Smarter swell at the beaches** (ideas from spearoSpotter). Each beach's exposure to swell is now blended smoothly between NE, E, SE and S instead of four buckets (a 112° and a 113° swell used to be treated differently). And the sea is weighed as separate wave trains, the main swell, a second swell and the local wind chop, each against how exposed the beach is from its own direction, so a beach facing away from a south groundswell isn't hit by it just because an east chop is running too. Surf breaks keep the combined sea height (just with the smooth blend), since their size bands were set against it.
- Backtest since 2023: 185 posts instead of 173 (about 3 more a year), nearly all Bondi's north end on northerly days with an ENE swell, where it's tucked behind Ben Buckler. Surf posts are unchanged bar two borderline days.
- **More room for the map on desktop.** The week toggle sits beside the days, each day's AM and PM sit side by side under its date, the day heading shares a row with the verdict, and the coast ratings move into a column beside the stat lines. At 1440×900 the top goes from 529px to 349px and the map from 355px to 535px tall. Phones are unchanged.
- Desktop week strip: AM and PM are centred in each day (they were spilling past the card's right edge), and on narrower desktop windows each label sits over its score.

## 2026-11-04 (night): northern beaches and harbour beaches

- **Harbour beaches are extras**: scored and shown, but they never lead a session, never make it "worth it" and never post to the calendar. On the site they're off until you tick Harbour, so the eastern map opens on the ocean coast as before; ticking it takes the map out to include them.
- **"Worth it" says why**, from the lead spot's best conditions ("Calm water · clean water · light NE wind · 24° and dry").
- **A pool leads when it's what makes the session worth it**, instead of the favourite beach taking the headline with the pool's score.
- **Clicking a map pin zooms in** to it, the same as clicking its card.
- **Northern beaches**, Manly to Palm Beach, as a second region with its own calendar (`CALENDAR_ID_NORTH`; scored but not posted until it's set). 18 ocean beaches, 5 harbour and Pittwater spots, 15 rock pools and 10 surf breaks, from `northern-beaches-knowledge.md`. Shelly Beach is the favourite. Forecasts from Dee Why with swell off Narrabeen, and rain from the Terrey Hills and Observatory Hill gauges.
- **Harbour beaches** as their own category: Shark Beach, Camp Cove, Parsley Bay, Watsons Bay and Murray Rose Pool in the east. Next to no swell (only a very big NE/E swell reaches Shark Beach), no bluebottles, the 3-day rain rule, and left out of the coast-wide summary. On the site they're labelled Harbour, with their own activity filter.
- **Missing eastern pools**: McIver's Ladies Baths (labelled Women only) and South Maroubra Rockpool.
- **Eastern / Northern switch** on the site, remembered per browser and defaulting to Eastern; a calendar link opens the right region. Each region has its own map tiles and scores file (`scores-<region>.json`; `scores.json` stays as the eastern copy for older links).
- Every map pin was checked against OpenStreetMap's beach and pool outlines.
- **Wider map tiles** for both regions (eastern 8MB, northern 7.6MB), reaching well inland, so a wide screen never shows a blank strip beside the coast, and the map can zoom out one more level to fit the whole northern coastline.

## 2026-11-04 (evening): site redesign

From a round of UI feedback.

- **A week at a glance.** Days run Monday to Sunday, with morning and evening inside each day, and there's a "Next week" view as far as the swell forecast reaches (about 9 days). Anything more than two days out is marked as an early forecast (dashed day, a note in the summary), and the calendar still only posts two days ahead.
- **Every day shows its AM and PM score**, labelled, so the whole week reads at a glance; tap either to open that session. The summary heading just says the day and morning or evening (no clock times), and the conditions include sunrise and sunset.
- **Sessions that have finished stay for the rest of the week**, greyed out and not clickable, showing the call the bot made before they started (frozen when they start, so it's what you were told, not a rescore with hindsight). They clear on Monday. The bot keeps no history of its own: each run carries them forward from the last scores.json.
- **Calendar links open their own session** (`?s=beach20261107am`), and the page keeps that link as you move around, so it can be shared.
- **Summary card** has a heading saying which session it is, then the stats on labelled lines by what they describe: **Weather** (wind, air, rain), **Ocean** (swell, water temperature, tides), **Sun** (sunrise for a morning or sunset for an evening, UV) and **Coast** (the coast-wide ratings: bars on desktop, coloured numbers on phones). Wind and swell lead their lines, and only that half of the day's tides shows. Chips that are good or bad for a swim get a traffic-light border using the bot's own rules (wind and swell from the coast's ratings, air and rain from the scoring bands, water by how it feels going in: 20°+ green, 17–19° amber, colder red, though cool water still never costs points); tides, sun and UV stay plain.
- **Traffic lights**: red, amber and green for every score, using Beachwatch's red. Ruled-out spots show 0 in red instead of "–".
- **Spots**: an Activity filter you can tick several of (Swim, Snorkel, Pool, Surf; all by default) and Sort (Best first, North to south, By place, which groups a beach with its surf break and pools).
- **Conditions live in the spot's card**: tap a card to open it, and tap a pin to open and scroll to its card. Pools are rated on calm in the pool and the tide, surf spots on wave size and wave quality.
- **Map**: pins show an icon for the kind of spot plus the score (just the score when zoomed out), popups just name the spot with a link to its details, the zoom buttons and a proper Wind on/off switch sit bottom-left, and phones get a List / Map toggle.
- **No water temperature row** in the conditions: it's one sea temperature for the whole coast, already a stat in the summary. It still counts in the scores, and "cold water" (under 20°) still shows as a note.
- **Spot cards use the same icon-and-score badge as their map pin.** Clicking a pin opens its popup (name, score, kind, Details) and its card; the pins no longer redraw underneath, which was closing the popup. Opened cards scroll fully into view below the filters.
- **About the data**: an info button top right explains how often the bot runs, what a score means, and the sources (Open-Meteo, BOM rain gauges, NSW Beachwatch, local knowledge, the map). Notes just say "pollution likely" now instead of crediting Beachwatch on every card.
- **Freshness**: the page fetches new scores every 5 minutes and when you come back to the tab, and warns when they're over an hour old.

## 2026-11-04

### Pools and wind
- Pools now feel the wind direction like the beach next to them, at about half the weight (the walls keep the chop out, but you're on the deck in the same breeze). Ross Jones scored 8 for wind in an onshore NE while Coogee beach scored 6; they now match. Icebergs faces east rather than Bondi's south-east.
- Fixed the backtest, which broke when the calendar emoji went, and added a test so CI catches that.

### Calendar
- Event titles and descriptions drop the 🏖️ 🏊 🏄 💨 ⏰ emoji; only 🔥 stays for 9/10+. Surf spots say "surf" after the name, e.g. `8/10 Clovelly · Maroubra surf 1.4m · NE 12 km/h gust 20 · 24°/21° water`.
- Events end with a link to the map site, and say they're removed below 7/10.

### Site tidy-up (from a UI review)
- "Not worth it" gets one line on why, without naming a spot: the reason most spots are ruled out ("pollution likely at 12 of 15 beaches and pools"), or else the weakest conditions.
- Spot cards show what kind of spot it is (Beach, Pool, Surf, Snorkel) as labels on the right, instead of "swim · ..." at the start of the notes.
- No more kind emoji. Pins are shaped by kind instead (beach circle, pool rounded square, surf diamond), and the Beaches / Pools / Surf filters show the matching shape as the legend. The wind chip just says "Wind", and the wind trails switch is a plain square button above the map's zoom buttons.
- Score pills meet contrast: darker grey, amber and green (4.5:1 or better).
- Tabs and filters are 44px tall and map pins are bigger, so they're easier to tap.
- When nothing's worth it, the conditions panel shows the whole coast (the typical beach across all of them) instead of naming a spot.
- Warning notes (pollution, rain, murky water, closures, storms) are amber with a ⚠, so they stand out from things like "wave pool fun".
- The Wind trails switch lives on the map now.
- Finished sessions drop off the tabs.
- "Updated" shows how long ago ("updated 25 min ago") and goes amber after two hours.
- Spots can be picked with the keyboard, pills read as "3 out of 10" to screen readers, and decorative emoji are hidden from them.
- "fresh water" is now "cold water", since fresh water sounds like runoff.
- No "top pick" ring on the map when nothing's worth it.


After a night of thunderstorms (about 22mm at Sydney Airport), the 4am run still gave Little Bay 6/10.

### Fixed
- **Stale Beachwatch forecasts.** Beachwatch publishes around 6am, so the 4am run read the previous day's "pollution unlikely" from before the storm, and that overrode the rain rules. Only forecasts issued today are used now; otherwise it goes off recent rain.
- **Rain that's already fallen comes from BOM's rain gauges** at Observatory Hill and Sydney Airport (whichever is wetter), via BOM's public FTP. The model had 6mm for that night; the gauges had 50mm at Observatory Hill and 22mm at the airport. If BOM is down, past rain falls back to the 75th percentile across six weather models, which leans wet (12.5mm that night).
- **Thunderstorms rule out swimming and pools**, and drop surf spots to 1/10. Storm risk is a thunderstorm weather code, or high storm energy (CAPE ≥ 1000) with rain likely.
- **Surf spots now count water quality**, so a surf spot can't rank well straight after heavy rain.

- **"Good snorkelling" only shows when the water is clear.** It used to go on swell alone, so it showed the morning after 50mm of rain. Now rain in the last 48 hours (10mm+) or a Beachwatch pollution warning gives "murky for snorkelling" instead, and an onshore wind rules it out too.
- **Ruled-out spots show why they're ruled out.** The map popup for Clovelly said "Good snorkelling" when it was actually closed for pollution, because it showed the first note rather than the reason.

### Changed
- Runs every hour from 4:15am to 9:15pm instead of 4am, 3pm and 7pm. The 6:15 run lands just after Beachwatch's daily update.
- A posted event stays until the session drops below 7/10, instead of disappearing the moment it slips under 8. The site's "Worth it" follows the calendar.
- Site: the Worth it / Not worth it verdict leads the summary card, and wind is a chip alongside swell, air and water. When it's not worth it, the card no longer names a "best option".
- Conditions: swimming spots and pools show **Calm water** only, and surf spots show **Surf quality** in its place. The old "Surf" row on a swimming beach read like good news when it meant big waves.

## 2026-11-03

- Site: on phones the page scrolls normally, so the spots list is reachable.

## 2026-11-02

- Site: the spots list ranks spots the same way as the headline, and "show top pick" respects the filters and flies to the pin.
- Water quality: Beachwatch's forecast always wins over the rain rules.
- Map: animated wind trails, off by default.
- Conditions for every spot, not just the area.
- Pools: unknown cleaning windows are a warning rather than a closure.
- Every surf spot is graded (1/10 at worst) instead of only showing ones that work.
- Ocean pools scored, with Beaches / Pools / Surf filters on the site.
- Map moved to Leaflet with self-hosted Protomaps tiles, served from a Sydney bucket.
- Project split into `bot/` (Python, ruff, pytest) and `web/` (Vite + TypeScript), with CI and GitHub Pages deploys.
- First version: forecast scoring, calendar sync, Cloud Run deploy and the map site.
