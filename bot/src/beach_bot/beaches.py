"""The beaches, pools and surf spots of each region, with the local knowledge from beach-knowledge.md
(eastern suburbs) and northern-beaches-knowledge.md."""

from dataclasses import dataclass, field
from typing import ClassVar

from .spearspots import NORTHERN_SPEAR, NORTHERN_SPEAR_COORDS, SPEAR_COORDS, SPEAR_SPOTS, SpearSpot  # noqa: F401 (re-exported)


def ref(spot):
    """A spot's name as the pins and swell windows know it: surf breaks and spearfishing spots share names with
    their beaches, so theirs say which ("Bondi (south end) surf", "Bare Island spear")."""
    return spot.name if spot.kind in ("swim", "pool") else f"{spot.name} {spot.kind}"


@dataclass
class Beach:
    kind: ClassVar[str] = "swim"  # what kind of spot: swim, pool, surf or spear (the class says it once)
    name: str
    facing: int  # bearing the beach faces (looking out to sea)
    k: dict  # swell exposure by sector (R-S, §4.2)
    rain_occ: float  # mm in 24h: "occasionally" fails (§3.1)
    rain_often: float  # mm in 24h: "often" fails
    hazard: int  # Beachsafe 1-10
    beachwatch: str  # site name in the Beachwatch feed
    lifeguard: str | None = None  # title in the Randwick lifeguard reports feed (Randwick's patrolled beaches)
    swim_limit: float = 1.2  # Hb above this = no swim
    poor_grade: bool = False  # R-R3: 3-day rain rule
    snorkel: bool = False
    # Which water it's on: the "ocean", or sheltered water ("harbour", "pittwater", "botany" for Botany Bay,
    # "lagoon"). Sheltered spots get no ocean swell and never lead a session (R-H1); the site has a tick for each
    water: str = "ocean"
    unpatrolled: bool = False  # Beachwatch says it has no lifeguards: a label on the site, nothing more (R-PT5)
    # The beach's own quirks (the scorer reads these; most beaches keep the defaults):
    wind_shelter: tuple | None = None  # (from, to): wind from here is blocked by a headland (R-W6)
    shelter_points: int = 10  # what that shelter is worth (R-W6): 10 under a big headland, less for partial cover
    sandy: bool = True  # False where people sit on concrete, not sand: a strong wind blows no sand at them (R-W8)
    tide_note: bool = False  # say "high tide" or "low tide" around them: a label only, no points (R-S9)
    no_chop: tuple | None = None  # (from, to): wind from here can't raise chop on the water (R-W6); it still blows
    wind_exposed: tuple | None = None  # (from, to): wind from here funnels in, -15 (R-W7)
    southerly_change: int = 40  # points a southerly buster (gusts 54+) costs (R-W5); less where the cliffs block it
    bluebottles: int = 5  # points when they're about (R-B1): the beaches that catch them most lose more
    bluebottles_ne: int | None = None  # instead, when it's a north-easter bringing them (Clovelly's inlet: few)
    swell_out: tuple | None = None  # (offshore Hs m, sectors, why): swell that rules it out whatever the beach (R-S3)
    over_limit: str | None = None  # how a no-go over swim_limit is put, where "~1.3m at the beach" isn't apt (R-S5)
    notes: list = field(default_factory=list)

    @property
    def harbour(self) -> bool:
        """On sheltered water (any but the ocean): no ocean swell, and it never leads a session."""
        return self.water != "ocean"


BEACHES = [
    Beach(
        "Bondi (north end)",
        150,
        {"NE": 0.3, "E": 0.5, "SE": 0.8, "S": 0.9},
        5,
        20,
        7,
        "Bondi Beach",
        wind_shelter=(0, 70),  # R-W6: under Ben Buckler, out of the NE
        wind_exposed=(160, 200),  # R-W7: a southerly blows straight up the beach
    ),
    Beach(
        "Tamarama",
        100,
        {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.6},
        1,
        5,
        8,
        "Tamarama Beach",
        swim_limit=0.9,
        bluebottles=10,
        # R-W6: the north cliff takes the edge off a N to NE wind. Partial cover, so half Bondi's. Field report,
        # 3 Dec 2026: calm water and wind "present but not bad" in a ~22 km/h NNE
        wind_shelter=(345, 50),
        shelter_points=5,
    ),
    Beach(
        "Bronte",
        90,
        {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.6},
        1,
        10,
        7,
        "Bronte Beach",
        southerly_change=20,
        bluebottles=10,
    ),
    Beach(
        "Clovelly",
        120,
        {"NE": 0.15, "E": 0.25, "SE": 0.35, "S": 0.25},
        10,
        20,
        2,
        "Clovelly Beach",
        lifeguard="Clovelly Beach",
        snorkel=True,
        southerly_change=20,
        # R-W6: a N to NE wind blows across the narrow inlet and the north wall keeps it off the water. Webcam,
        # 8 Dec 2026 4pm: lightly rippled and people swimming in NE 24 km/h gusting 35 (BOM Little Bay)
        no_chop=(0, 70),
        sandy=False,  # everyone sits on the concrete promenade
        tide_note=True,  # high tide with a swell washes over the ledges (webcam, 9 Dec 2026); low tide shows the rocks
        bluebottles=8,
        bluebottles_ne=3,  # the inlet faces south-east: a north-easter brings few in
        swell_out=(2.5, ("E", "SE"), "too much swell in the inlet"),
    ),
    Beach(
        "Gordons Bay",
        90,
        {"NE": 0.4, "E": 0.5, "SE": 0.35, "S": 0.2},
        1,
        10,
        2,
        "Gordons Bay (East)",
        swim_limit=0.6,
        snorkel=True,
        unpatrolled=True,
        over_limit="waves in the bay",  # the council's words for it
    ),
    Beach(
        "Coogee",
        100,
        {"NE": 0.6, "E": 0.6, "SE": 0.35, "S": 0.25},
        1,
        10,
        4,
        "Coogee Beach",
        poor_grade=True,
        lifeguard="Coogee Beach",
        bluebottles=10,
    ),
    Beach(
        "Maroubra",
        90,
        {"NE": 0.9, "E": 1.0, "SE": 0.9, "S": 0.6},
        5,
        20,
        6,
        "Maroubra Beach",
        lifeguard="Maroubra Beach",
        bluebottles=20,  # catches the most
    ),
    Beach("Malabar", 110, {"NE": 0.25, "E": 0.45, "SE": 0.5, "S": 0.3}, 1, 5, 3, "Malabar Beach"),
    Beach(
        "Little Bay",
        45,
        {"NE": 0.35, "E": 0.4, "SE": 0.35, "S": 0.2},
        1,
        10,
        2,
        "Little Bay Beach",
        lifeguard="Little Bay Beach",
        snorkel=True,
    ),
    # Harbour beaches (research/eastern-additions.md §1): next to no ocean swell (k near 0), wind chop only.
    # Rain is the risk: Beachwatch and Woollahra say stay out 3 days after rain (R-H1, via poor_grade).
    # Hazard: Beachsafe doesn't rate them; 1-2 is a guess.
    # Netted Oct-Apr; only picks up swell in very big NE/E swells
    Beach(
        "Shark Beach",
        340,
        {"NE": 0.15, "E": 0.1, "SE": 0.05, "S": 0.0},
        5,
        20,
        1,
        "Nielsen Park",
        swim_limit=0.5,
        poor_grade=True,
        snorkel=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Not netted (boat exclusion zone); lifeguards weekends late Oct to Anzac Day and over the summer holidays
    Beach(
        "Camp Cove",
        310,
        {"NE": 0.08, "E": 0.05, "SE": 0.02, "S": 0.0},
        5,
        10,
        2,
        "Camp Cove",
        swim_limit=0.5,
        poor_grade=True,
        snorkel=True,
        water="harbour",
    ),
    # Netted inlet; the net comes out each winter
    Beach(
        "Parsley Bay",
        335,
        {"NE": 0.05, "E": 0.03, "SE": 0.0, "S": 0.0},
        1,
        5,
        1,
        "Parsley Bay",
        poor_grade=True,
        snorkel=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Netted all year, next to the ferry wharf; westerlies are onshore
    Beach(
        "Watsons Bay",
        275,
        {"NE": 0.03, "E": 0.02, "SE": 0.0, "S": 0.0},
        1,
        10,
        1,
        "Watsons Bay",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Netted enclosure in Double Bay; graded Good this year after two Poor years
    Beach(
        "Murray Rose Pool",
        330,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        5,
        1,
        "Murray Rose Pool",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Milk Beach (no Beachwatch site) and Rose Bay (graded Poor every year, not netted) are left out
    # Added 2026-12-01 (research/new-spots-2026-12.md, R-H1, R-PT5). Pins and facings from the OSM sand outlines;
    # rain thresholds from Beachwatch's 2025-26 report. Spots with no Beachwatch site borrow the nearest one's
    # Unpatrolled; rocky, at least one rip (Beachsafe 7/10); the sand comes and goes. No Beachwatch site: Tamarama's
    Beach(
        "Mackenzies Bay",
        100,
        {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.6},
        1,
        5,
        7,
        "Tamarama Beach",
        swim_limit=0.6,
        unpatrolled=True,
    ),
    # Poor every year, not netted; ferry wharf and seaplanes
    Beach(
        "Rose Bay Beach",
        312,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        5,
        1,
        "Rose Bay Beach",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # No Beachwatch site: Nielsen Park's water (740 m)
    Beach(
        "Milk Beach",
        350,
        {"NE": 0.1, "E": 0.05, "SE": 0.0, "S": 0.0},
        5,
        20,
        1,
        "Nielsen Park",
        swim_limit=0.5,
        poor_grade=True,
        snorkel=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Nude beach. No Beachwatch site: Camp Cove's water (430 m)
    Beach(
        "Lady Bay",
        312,
        {"NE": 0.08, "E": 0.05, "SE": 0.02, "S": 0.0},
        5,
        10,
        2,
        "Camp Cove",
        swim_limit=0.5,
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # No Beachwatch site: Watsons Bay's water (180 m)
    Beach(
        "Gibsons Beach",
        318,
        {"NE": 0.03, "E": 0.02, "SE": 0.0, "S": 0.0},
        1,
        10,
        1,
        "Watsons Bay",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Botany Bay: Kamay NP; faces the bay entrance, so a big SE/S swell gets in. Beachsafe 2/10
    Beach(
        "Congwong Bay",
        190,
        {"NE": 0.0, "E": 0.1, "SE": 0.2, "S": 0.1},
        1,
        10,
        2,
        "Congwong Bay",
        swim_limit=0.6,
        poor_grade=True,
        snorkel=True,
        water="botany",
        unpatrolled=True,
    ),
    # Poor; often fails even in dry weather
    Beach(
        "Frenchmans Bay",
        255,
        {"NE": 0.0, "E": 0.0, "SE": 0.05, "S": 0.05},
        1,
        5,
        1,
        "Frenchmans Bay",
        poor_grade=True,
        water="botany",
        unpatrolled=True,
    ),
    # Poor; sailing club, next to Port Botany
    Beach(
        "Yarra Bay",
        240,
        {"NE": 0.0, "E": 0.0, "SE": 0.05, "S": 0.1},
        1,
        5,
        1,
        "Yarra Bay",
        poor_grade=True,
        water="botany",
        unpatrolled=True,
    ),
]


@dataclass
class SurfSpot:
    kind: ClassVar[str] = "surf"
    name: str
    facing: int
    k: dict  # how much of the open-ocean swell reaches the break, by swell sector (§1a)
    max_hs: float = 2.5  # above this (at the break) it closes out
    bonus_dirs: tuple = None  # swell direction range that gets a small bonus
    beach: Beach | None = None  # the beach it breaks off: shares its water (and Beachwatch site)
    level: str = "all"  # who it's for: "all", "intermediate", "advanced", "expert" or "pro" (R-SU8, R-SU9)
    min_hs: float = 0  # reefs and bombies: barely breaks below this at the break (m)
    best_tide: str | None = None  # "low", "mid" or "high"
    at_pin: bool = False  # a bombie or point reef: its swell window is measured at the pin, not walked back to shore
    works_from: tuple = None  # reefs: the swell directions it actually breaks on (from, to); others it ignores
    out_to_sea: bool = False  # well offshore, clear of the stormwater drains: rain is a warning, not a closure
    wind_shelter: tuple = None  # (from, to): wind from here is blocked by a headland and blows at about half strength
    watch_from: str | None = None  # big-wave spots: a public place to watch from (R-SU9)
    checked: bool = True  # False: set up from surf guides only, with no dated sessions to check it against (R-SU10)

    @property
    def advanced(self):
        """Breaks kept out of the surf call and the calendar, though scored and shown: advanced, expert and pros-only
        breaks, and any not yet checked against real days."""
        return self.level in ("advanced", "expert", "pro") or not self.checked


SURF_SPOTS = [
    # R-SU1: a south swell magnet; Ben Buckler shadows the NE
    SurfSpot("Bondi (south end)", 140, {"NE": 0.3, "E": 0.6, "SE": 0.9, "S": 1.0}, bonus_dirs=(157, 200)),
    # R-SU2: most consistent in E swell; S swell mostly misses it
    SurfSpot("Maroubra", 90, {"NE": 0.9, "E": 1.0, "SE": 0.9, "S": 0.6}, bonus_dirs=(67, 112)),
    # R-SU3: E-SE reef and beachie, still works a bit in S
    SurfSpot("Bronte", 90, {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.6}),
    # R-SU4: Wedding Cake Island blocks SE/S; needs a solid E swell
    SurfSpot("Coogee", 100, {"NE": 0.5, "E": 0.7, "SE": 0.3, "S": 0.2}, max_hs=3.0),
    # R-SU8: the reefs and bombies that only turn on a few times a year. Advanced and expert only
    # (research/surf-history.md, Wannasurf, Surf-forecast). Ben Buckler: the bombie off North Bondi's headland,
    # ridden in XL south swell (22 ft on 1 Apr 2025, "super fun and pretty solid" on 16 Jun 2024)
    SurfSpot(
        "Ben Buckler",
        150,
        {"NE": 0.2, "E": 0.7, "SE": 1.0, "S": 1.0},
        max_hs=7.0,
        level="expert",
        min_hs=2.0,
        at_pin=True,
        works_from=(130, 200),
        out_to_sea=True,
        watch_from="the Ben Buckler headland, at the north end of Bondi",
    ),
    # Maroubra (north end): the "Dunny Bowl" rip bowl in the north corner, sharper rights into the rocks and longer
    # lefts. The sheltered option in a solid E-SE swell when the south end is too big; out of the northerlies, ruined
    # by southerlies. Its sand is stripped by big winter S swells and takes weeks to months to come back
    # (research/maroubra-north.md). The point off the boulders past it has no dated sessions, so it isn't scored
    SurfSpot(
        "Maroubra (north end)",
        110,
        {"NE": 0.4, "E": 0.8, "SE": 0.85, "S": 0.6},  # a corner: a touch smaller than the open beach
        max_hs=3.0,
        bonus_dirs=(90, 157),
        level="intermediate",
        wind_shelter=(345, 50),  # tucked in under Mistral Point, out of the N to NE
    ),
    # Mackenzies: a sand-bottom left tucked in the bay north of Tama; bodyboarders' spot, comes and goes with the sand.
    # Best at low tide in a solid S swell (research/eastern-reefs-dated.md)
    SurfSpot(
        "Mackenzies", 110, {"NE": 0.5, "E": 0.8, "SE": 1.0, "S": 1.0}, max_hs=2.0, level="intermediate", best_tide="low"
    ),
    # Clovelly Bombie: outside the mouth of Clovelly. ENE-E swell, 1.5m+ (holds 5m), W wind, mid-high tide.
    # Fickle: works a few times a year
    SurfSpot(
        "Clovelly Bombie",
        80,
        {"NE": 0.9, "E": 1.0, "SE": 0.6, "S": 0.3},
        max_hs=5.0,
        level="advanced",
        min_hs=1.5,
        best_tide="high",
        at_pin=True,
        works_from=(45, 115),
    ),
    # Wedding Cake Island: big-wave reef off Coogee, ridden at 15-20 ft on 8 May 2023 and in the XL swell of
    # 28 Mar 2026; "not working well" in a hefty south swell on 16 Jun 2024
    SurfSpot(
        "Wedding Cake Island",
        130,
        {"NE": 0.6, "E": 1.0, "SE": 1.0, "S": 0.9},
        max_hs=8.0,
        level="expert",
        min_hs=2.5,
        at_pin=True,
        works_from=(80, 200),
        out_to_sea=True,
        watch_from="Grant Reserve, on Coogee's south headland",
    ),
    # Lurline Bay: heavy reef between Coogee and Maroubra, ridden in the XL SSE swell of 1 Apr 2025
    SurfSpot(
        "Lurline Bay",
        100,
        {"NE": 0.7, "E": 1.0, "SE": 0.9, "S": 0.7},
        max_hs=5.0,
        level="advanced",
        min_hs=2.0,
        works_from=(90, 190),
    ),
    # R-SU9: pros only, scored so people know when to go and watch (research/pro-spots-dated.md). Cape Solander
    # ("Ours"): the slab under the Kurnell cliffs. E swell 2m+ at the break, long period; S is offshore in an E swell
    SurfSpot(
        "Cape Solander",
        80,
        {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.5},
        max_hs=7.0,
        level="pro",
        min_hs=2.0,
        best_tide="high",
        at_pin=True,
        works_from=(45, 160),
        out_to_sea=True,
        watch_from="the whale-watching platform at Cape Solander (Kamay National Park: $8 a car, gates 7am to 7:30pm)",
    ),
    # R-SU10: not yet checked against real days, set up from the surf guides (research/pro-spots-dated.md §8).
    # Diamonds: a right reef in Diamond Bay, Dover Heights. Ladder off the cliff walk
    SurfSpot(
        "Diamonds",
        100,
        {"NE": 0.6, "E": 1.0, "SE": 0.9, "S": 0.6},
        max_hs=3.5,
        level="pro",
        min_hs=1.6,
        best_tide="high",
        at_pin=True,
        works_from=(80, 190),
        watch_from="Diamond Bay Reserve, on the cliff walk",
        checked=False,
    ),
    # Voodoo: a heavy left 300-500m out in Bate Bay, on the south side of Kurnell. Faces S, unlike everything else
    SurfSpot(
        "Voodoo",
        190,
        {"NE": 0.05, "E": 0.3, "SE": 0.8, "S": 1.0},
        max_hs=4.0,
        level="pro",
        min_hs=1.5,
        at_pin=True,
        works_from=(150, 215),
        out_to_sea=True,
        checked=False,
    ),
    # Malabar: a left reef off Boora Point that only works in big swell (about 3 ft there when Maroubra is 6-10 ft),
    # E round to S; dated good days had 2.6-4.6m at the pin (research/eastern-reefs-dated.md). N-W wind, better at
    # low tide when big. Urchins. The old ocean outfall is just south, so it follows Malabar's water quality
    SurfSpot(
        "Malabar",
        80,
        {"NE": 0.3, "E": 0.7, "SE": 1.0, "S": 0.9},
        max_hs=5.0,
        level="advanced",
        min_hs=2.0,
        best_tide="low",
        at_pin=True,
        works_from=(80, 195),
    ),
]

# Map positions for the website (swim areas from beach-knowledge.md §1; surf markers sit just offshore)
COORDS = {
    "Bondi (north end)": (-33.8905, 151.2805),
    "Tamarama": (-33.9007, 151.2709),
    "Bronte": (-33.9031, 151.2688),
    "Clovelly": (-33.9138, 151.2666),
    "Gordons Bay": (-33.9149, 151.2613),  # the sand at the back of the bay (OSM beach polygon)
    "Coogee": (-33.9208, 151.2582),
    "Maroubra": (-33.9475, 151.2572),
    "Malabar": (-33.9644, 151.2523),
    "Little Bay": (-33.9799, 151.2514),
    # Harbour: inside the OSM beach polygons (eastern-additions.md §6)
    "Shark Beach": (-33.8502, 151.2675),
    "Camp Cove": (-33.8398, 151.2789),  # the sand is a crescent; nearest point on it to the centre
    "Parsley Bay": (-33.8515, 151.2775),
    "Watsons Bay": (-33.8443, 151.2816),
    "Murray Rose Pool": (-33.8719, 151.2474),
    # Added 2026-12-01 (research/new-spots-2026-12.md)
    "Mackenzies Bay": (-33.8998, 151.2728),  # OSM bay node; no sand outline
    "Rose Bay Beach": (-33.8689, 151.2688),
    "Milk Beach": (-33.8565, 151.2673),
    "Lady Bay": (-33.8356, 151.2794),
    "Gibsons Beach": (-33.8467, 151.2807),
    "Congwong Bay": (-33.9890, 151.2348),
    "Frenchmans Bay": (-33.9874, 151.2315),
    "Yarra Bay": (-33.9781, 151.2285),
}
SURF_COORDS = {  # pushed further out to sea than the swim markers so the two don't overlap
    "Bondi (south end)": (-33.8932, 151.2772),  # off the Icebergs end, not Ben Buckler (that's the north)
    "Maroubra": (-33.9480, 151.2665),
    "Bronte": (-33.9045, 151.2770),
    "Coogee": (-33.9215, 151.2670),
    "Ben Buckler": (-33.8942, 151.2868),  # off the end of the headland (OSM: Ben Buckler -33.8915, 151.2842)
    "Mackenzies": (-33.8999, 151.2745),  # in the bay (OSM: Mackenzies Bay -33.8998, 151.2728)
    "Maroubra (north end)": (-33.9455, 151.2640),  # off the north corner (the point's guide pin: -33.9460, 151.2601)
    "Clovelly Bombie": (-33.9128, 151.2714),  # just outside the mouth of Clovelly
    "Wedding Cake Island": (-33.9264, 151.2672),  # off the seaward side of the islet (OSM -33.9259, 151.2654)
    "Lurline Bay": (-33.9378, 151.2638),  # OSM: Lurline Bay -33.9375, 151.2618
    "Malabar": (-33.9672, 151.2680),  # just off Boora Point (OSM -33.9681, 151.2652)
    "Cape Solander": (-34.0166, 151.2332),  # 100m seaward of the cape (OSM -34.0166, 151.2318): the slab
    "Diamonds": (-33.8625, 151.2832),  # Wannasurf pin
    "Voodoo": (-34.0435, 151.2085),  # Wannasurf pin, about 500m from Suck Rock
}


@dataclass
class Pool:
    """An ocean pool (beach-knowledge.md §2). Water quality follows the beach next to it (R-R5)."""

    kind: ClassVar[str] = "pool"
    name: str
    beach: Beach  # the beach whose water fills it
    exposure: float  # how readily big swell washes over the walls (1 = fully exposed)
    best_tide: str | None = None  # "low", "mid" or "mid_high"
    cleaning_day: int | None = None  # weekday (Mon=0) it's drained for cleaning, for a few hours
    cleaning_before_low: bool = False  # only closed in the ~4h before low tide (Bronte Baths)
    opens: int | None = None  # opening hour, for pools with gates
    closes_summer: int = 19  # 1 Oct - 12 Apr
    closes_winter: int = 17
    facing_override: int | None = None  # where it faces, when that differs from its beach
    women_only: bool = False  # women and children only (McIver's)
    # Closed for works (R-P11): (first day, last day, why), ISO dates, from the council's notice. Set by hand
    closed_for: tuple[str, str, str] | None = None

    @property
    def facing(self):
        """For on/offshore wind: you're sitting on the deck in the same breeze as the beach next door."""
        return self.facing_override if self.facing_override is not None else self.beach.facing


_BEACH = {b.name: b for b in BEACHES}

# Surf spots share the water (and Beachwatch site) of the beach they break off
BEACH_FOR_SURF = {
    "Bondi (south end)": _BEACH["Bondi (north end)"],
    "Maroubra": _BEACH["Maroubra"],
    "Bronte": _BEACH["Bronte"],
    "Coogee": _BEACH["Coogee"],
    "Ben Buckler": _BEACH["Bondi (north end)"],
    "Mackenzies": _BEACH["Tamarama"],
    "Maroubra (north end)": _BEACH["Maroubra"],
    "Clovelly Bombie": _BEACH["Clovelly"],
    "Wedding Cake Island": _BEACH["Coogee"],
    "Lurline Bay": _BEACH["Maroubra"],
    "Malabar": _BEACH["Malabar"],
    "Cape Solander": _BEACH["Little Bay"],
    "Diamonds": _BEACH["Bondi (north end)"],  # no Beachwatch site at Diamond Bay
    "Voodoo": _BEACH["Little Bay"],  # no Beachwatch site in Bate Bay; out to sea, so rain is only a warning
}
for _sp in SURF_SPOTS:
    _sp.beach = BEACH_FOR_SURF[_sp.name]

POOLS = [
    # R-P7: Thursdays. Sits at Bondi's south end facing east, not the south-east of the north end
    Pool("Bondi Icebergs", _BEACH["Bondi (north end)"], 1.0, cleaning_day=3, facing_override=90),
    Pool("Bronte Baths", _BEACH["Bronte"], 0.8, cleaning_day=2, cleaning_before_low=True),  # R-P7: Wednesdays
    Pool("Giles Baths", _BEACH["Coogee"], 0.8, best_tide="mid"),  # R-P5
    Pool(
        "Wylie's Baths",
        _BEACH["Coogee"],
        0.6,
        best_tide="low",
        opens=7,  # R-P1, R-P8
        # Randwick Council: closed from 3 Nov 2026 to stop the northern wall leaking at low tide (the kiosk stays
        # open); expected to reopen on Tue 8 Dec. The end date is the last closed day.
        closed_for=("2026-11-03", "2026-12-07", "closed for wall repairs"),
    ),
    Pool("Ross Jones Pool", _BEACH["Coogee"], 0.9, cleaning_day=0),  # R-P7: Mondays
    Pool("Mahon Pool", _BEACH["Maroubra"], 1.0, best_tide="mid_high"),  # R-P3
    # Women and children only; cleaned Tuesdays; 7am-7pm Oct-Mar, 7am-4pm in winter (from 1 Apr; the bot's
    # winter hours start 13 Apr, so the first fortnight of April shows it open an hour late)
    Pool(
        "McIver's Ladies Baths",
        _BEACH["Coogee"],
        0.7,
        best_tide="low",
        cleaning_day=1,
        opens=7,
        closes_winter=16,
        women_only=True,
    ),
    # Rings of rocks on the sand at South Maroubra: swim near high tide, empty at very low tide
    Pool("South Maroubra Rockpool", _BEACH["Maroubra"], 0.8, best_tide="mid_high", facing_override=70),
]
# Ivor Rowe (a small wading pool), Wally Weekes (empties at low tide) and North Bondi's kids' pool are left out

POOL_COORDS = {
    "Bondi Icebergs": (-33.8953, 151.2744),
    "Bronte Baths": (-33.9052, 151.2693),
    "Giles Baths": (-33.9202, 151.2606),
    "Wylie's Baths": (-33.9256, 151.2594),
    "Ross Jones Pool": (-33.9228, 151.2578),
    "Mahon Pool": (-33.9430, 151.2639),
    "McIver's Ladies Baths": (-33.9242, 151.2587),
    "South Maroubra Rockpool": (-33.9536, 151.2583),
}


@dataclass(frozen=True, eq=False)  # fixed once defined; compared by identity
class Region:
    """One stretch of coast: its spots, where its forecasts come from, its favourite and its calendar."""

    id: str  # "eastern"
    name: str  # "Eastern suburbs"
    key: str  # session and calendar event id prefix: Google wants base32hex, so letters a-v only
    beaches: list
    pools: list
    surf: list
    coords: dict  # map pins, by spot name ("<name> surf" for surf breaks, which share names with beaches)
    forecast_point: tuple  # weather (a blend of the land and sea cells either side)
    marine_point: tuple  # swell, sea temperature and tides; beaches differ via k
    favourite: str  # wins close calls (R-TB1)
    calendar_env: str  # env var holding the region's Google Calendar id
    tiles: str  # map/<tiles>.pmtiles
    bounds: tuple  # ((south, west), (north, east)) the map can pan within; inside the tiles' bbox
    rain_gauges: tuple = ("94768", "94767")  # BOM stations: Observatory Hill, Sydney Airport
    bom_town: str = "Bondi"  # BOM's town forecast whose highs the air temperature is anchored to (R-T4)
    spear: list = field(default_factory=list)  # shore spearfishing spots (spearspots.py)
    council_status: bool = False  # the council posts each beach's and rockpool's status (R-LG3)
    buoys: tuple = ("Sydney",)  # wave buoys, by their site_name in the national feed (R-LG4)

    def pin(self, spot):
        return self.coords[ref(spot)]


EASTERN = Region(
    id="eastern",
    name="Eastern suburbs",
    key="beach",
    beaches=BEACHES,
    pools=POOLS,
    surf=SURF_SPOTS,
    coords={
        **COORDS,
        **POOL_COORDS,
        **{f"{name} surf": pin for name, pin in SURF_COORDS.items()},
        **{f"{name} spear": pin for name, pin in SPEAR_COORDS.items()},
    },
    spear=SPEAR_SPOTS,
    forecast_point=(-33.914, 151.267),  # Clovelly
    marine_point=(-33.92, 151.33),
    favourite="Clovelly",
    calendar_env="BEACH_CALENDAR_ID",
    tiles="eastern-suburbs",
    bounds=((-34.05, 151.05), (-33.80, 151.40)),  # = the eastern-suburbs.pmtiles bbox
)


# ---------------------------------------------------------------- Northern beaches (northern-beaches-knowledge.md)
NORTHERN_BEACHES = [
    # §2. Ocean beaches, south to north
    Beach("Manly", 75, {"NE": 0.7, "E": 0.8, "SE": 0.6, "S": 0.4}, 1, 10, 6, "South Steyne Beach"),
    Beach(
        "Shelly Beach",
        290,
        {"NE": 0.3, "E": 0.3, "SE": 0.15, "S": 0.1},
        1,
        10,
        2,
        "Shelly Beach (Manly)",
        swim_limit=0.6,
        snorkel=True,
    ),  # faces W into Cabbage Tree Bay; R-NS1, R-NS2
    Beach("Queenscliff", 105, {"NE": 0.7, "E": 0.9, "SE": 0.8, "S": 0.7}, 1, 10, 6, "Queenscliff Beach"),  # R-NL1
    Beach("Freshwater", 130, {"NE": 0.6, "E": 0.9, "SE": 0.9, "S": 0.8}, 1, 20, 7, "Freshwater Beach"),
    Beach("South Curl Curl", 115, {"NE": 0.7, "E": 1.0, "SE": 1.0, "S": 0.9}, 5, 20, 7, "South Curl Curl Beach"),
    Beach(
        "North Curl Curl", 130, {"NE": 0.5, "E": 0.9, "SE": 1.0, "S": 0.9}, 10, 20, 6, "North Curl Curl Beach"
    ),  # R-NL1
    Beach("Dee Why", 125, {"NE": 0.6, "E": 0.9, "SE": 0.8, "S": 0.7}, 10, 20, 6, "Dee Why Beach"),
    Beach(
        "Long Reef", 155, {"NE": 0.3, "E": 0.7, "SE": 1.0, "S": 0.9}, 5, 20, 6, "Long Reef Beach"
    ),  # NE wind offshore; R-NL1
    Beach(
        "Collaroy", 75, {"NE": 0.8, "E": 0.7, "SE": 0.4, "S": 0.25}, 1, 5, 5, "Collaroy Beach"
    ),  # sheltered from southerlies
    Beach(
        "North Narrabeen",
        110,
        {"NE": 0.9, "E": 1.0, "SE": 0.9, "S": 0.7},
        1,
        20,
        7,
        "North Narrabeen Beach",
        swim_limit=1.0,
    ),  # R-NS3, R-NL1
    Beach("Warriewood", 80, {"NE": 0.9, "E": 0.9, "SE": 0.6, "S": 0.4}, 5, 20, 6, "Warriewood Beach"),
    Beach("Mona Vale", 115, {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.7}, 1, 20, 7, "Mona Vale Beach"),
    Beach("Bungan", 115, {"NE": 0.7, "E": 1.0, "SE": 0.9, "S": 0.8}, 1, 20, 7, "Bungan Beach"),  # R-NPT3
    Beach("Newport", 95, {"NE": 0.7, "E": 0.6, "SE": 0.45, "S": 0.3}, 1, 20, 6, "Newport Beach"),  # Newport Reef lee
    Beach("Bilgola", 125, {"NE": 0.6, "E": 0.9, "SE": 0.7, "S": 0.7}, 10, 20, 6, "Bilgola Beach"),
    Beach("Avalon", 125, {"NE": 0.7, "E": 1.0, "SE": 1.0, "S": 0.9}, 20, 30, 7, "Avalon Beach"),  # "often" [HEURISTIC]
    Beach(
        "Whale Beach", 95, {"NE": 0.9, "E": 1.0, "SE": 0.9, "S": 0.7}, 10, 20, 7, "Whale Beach"
    ),  # "often" [HEURISTIC]
    Beach("Palm Beach", 75, {"NE": 0.8, "E": 0.8, "SE": 0.5, "S": 0.35}, 10, 20, 6, "Palm Beach"),  # south end
    # §3. Harbour and Pittwater: estuarine, so the 3-day rain rule (R-NL2)
    Beach(
        "Manly Cove",
        195,
        {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05},
        1,
        20,
        1,
        "Manly Cove",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    Beach(
        "Little Manly Cove",
        190,
        {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05},
        5,
        20,
        1,
        "Little Manly Cove",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    Beach(
        "Fairlight",
        190,
        {"NE": 0.05, "E": 0.15, "SE": 0.15, "S": 0.1},
        5,
        20,
        1,
        "Fairlight Beach",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),  # "receives low swell through the heads"
    Beach(
        "Forty Baskets",
        60,
        {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05},
        5,
        20,
        1,
        "Forty Baskets Pool",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    Beach(
        "Paradise Beach Baths",
        275,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        10,
        1,
        "Paradise Beach Baths",
        poor_grade=True,
        water="pittwater",
        unpatrolled=True,
    ),
    # Mosman, Middle Harbour and the lower north shore (research/mosman-harbour.md, R-NH1): all Beachwatch-tested,
    # unpatrolled and estuarine, so the 3-day rain rule. Facings from the OSM outlines. The three near the Middle
    # Harbour mouth get a trace of E/SE swell; the rest none. Rain thresholds from the 2025-26 report
    Beach(
        "Balmoral Baths",
        45,
        {"NE": 0.0, "E": 0.05, "SE": 0.05, "S": 0.0},
        1,
        10,
        1,
        "Balmoral Baths",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),  # netted ~80x80m
    Beach(
        "Edwards Beach",
        90,
        {"NE": 0.0, "E": 0.05, "SE": 0.05, "S": 0.0},
        5,
        20,
        1,
        "Edwards Beach",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),  # Balmoral's north end
    Beach(
        "Chinamans Beach",
        65,
        {"NE": 0.0, "E": 0.05, "SE": 0.05, "S": 0.0},
        1,
        10,
        1,
        "Chinamans Beach",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Netted; Chowder Bay's dive site (seahorses, frogfish) off the jetty steps
    Beach(
        "Clifton Gardens",
        116,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        10,
        1,
        "Clifton Gardens",
        poor_grade=True,
        snorkel=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Netted 64m; faces WSW, so the NE sea breeze is offshore: the afternoon pick
    Beach(
        "Clontarf",
        240,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        10,
        1,
        "Clontarf Pool",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    Beach(
        "Northbridge Baths",
        66,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        10,
        1,
        "Northbridge Baths",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),  # enclosed
    Beach(
        "Hayes Street Beach",
        157,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        5,
        1,
        "Hayes Street Beach",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),  # Neutral Bay
    # Cremorne Point's free 24h harbour pool, filled by the harbour: scored as a harbour spot (so it never leads a
    # session or goes in the calendar, as an ocean pool can) on Hayes Street's water. It's cleaned on dates North
    # Sydney Council posts, with no set weekday, so closures aren't known here
    Beach(
        "MacCallum Pool",
        222,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        5,
        1,
        "Hayes Street Beach",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Added 2026-12-01 (research/new-spots-2026-12.md, R-H1, R-PT5). Left out: Gurney Crescent Baths (closed since
    # Aug 2023, to be removed) and Bayview Baths (the enclosure is being rebuilt, Sep-Dec 2026)
    # Unpatrolled; rips at both ends and among the rocks (Beachsafe 7/10). Cat A, 100% dry-weather pass
    Beach(
        "Turimetta",
        113,
        {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.6},
        10,
        20,
        7,
        "Turimetta Beach",
        swim_limit=1.0,
        unpatrolled=True,
    ),
    # Long Reef boat ramp; aquatic reserve. No Beachwatch site: Collaroy's water (610 m)
    Beach(
        "Fishermans Beach",
        53,
        {"NE": 0.5, "E": 0.4, "SE": 0.1, "S": 0.05},
        1,
        5,
        2,  # Beachsafe 2/10
        "Collaroy Beach",
        swim_limit=0.8,
        unpatrolled=True,
    ),
    # Walk-in on the Manly Scenic Walkway. No Beachwatch site: Forty Baskets' water (590 m)
    Beach(
        "Reef Beach",
        42,
        {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05},
        5,
        20,
        1,
        "Forty Baskets Pool",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Kayak or boat only; little penguin habitat. No Beachwatch site: Little Manly's water (600 m)
    Beach(
        "Store Beach",
        320,
        {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05},
        5,
        20,
        1,
        "Little Manly Cove",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Bush track from Little Manly. No Beachwatch site: Little Manly's water (440 m)
    Beach(
        "Collins Flat",
        214,
        {"NE": 0.0, "E": 0.1, "SE": 0.1, "S": 0.05},
        5,
        20,
        1,
        "Little Manly Cove",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Middle Harbour, Fair; next to the Roseville Bridge boat ramp
    Beach(
        "Davidson Reserve",
        207,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        5,
        1,
        "Davidson Reserve",
        poor_grade=True,
        water="harbour",
        unpatrolled=True,
    ),
    # Narrabeen Lagoon: Poor; Bilarong has no daily forecast. Birdwood Park "often" fails after any rain
    Beach(
        "Bilarong Reserve",
        190,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        5,
        1,
        "Bilarong Reserve",
        poor_grade=True,
        water="lagoon",
        unpatrolled=True,
    ),
    Beach(
        "Narrabeen Lagoon",
        10,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        1,
        1,
        "Narrabeen Lagoon (Birdwood Park)",
        poor_grade=True,
        water="lagoon",
        unpatrolled=True,
    ),
    # Pittwater
    Beach(
        "Clareville Beach",
        330,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        10,
        20,
        1,
        "Clareville Beach",
        poor_grade=True,
        snorkel=True,
        water="pittwater",
        unpatrolled=True,
    ),
    # Small netted enclosure
    Beach(
        "Taylors Point Baths",
        258,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        10,
        20,
        1,
        "Taylors Point Baths",
        poor_grade=True,
        water="pittwater",
        unpatrolled=True,
    ),
    # Boat or ferry (or the Elvina Track) only
    Beach(
        "Elvina Bay",
        45,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        5,
        10,
        1,
        "Elvina Bay",
        poor_grade=True,
        snorkel=True,
        water="pittwater",
        unpatrolled=True,
    ),
    # Boat only; netted enclosure by Tennis Court Wharf
    Beach(
        "North Scotland Island",
        10,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        10,
        20,
        1,
        "North Scotland Island",
        poor_grade=True,
        water="pittwater",
        unpatrolled=True,
    ),
    # Boat only
    Beach(
        "South Scotland Island",
        180,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        5,
        10,
        1,
        "South Scotland Island",
        poor_grade=True,
        water="pittwater",
        unpatrolled=True,
    ),
    # Very Good. Palm Beach ferry or a steep 2.8 km walk; NPWS campground
    Beach(
        "The Basin",
        120,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        10,
        30,
        1,
        "The Basin",
        poor_grade=True,
        snorkel=True,
        water="pittwater",
        unpatrolled=True,
    ),
    # Very Good. No road access: Palm Beach ferry, water taxi or boat
    Beach(
        "Great Mackerel Beach",
        101,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        10,
        30,
        1,
        "Great Mackerel Beach",
        poor_grade=True,
        water="pittwater",
        unpatrolled=True,
    ),
    # Pittwater side of Palm Beach, next to the seaplane wharf
    Beach(
        "Barrenjoey Beach",
        281,
        {"NE": 0.0, "E": 0.0, "SE": 0.0, "S": 0.0},
        1,
        10,
        1,
        "Barrenjoey Beach",
        poor_grade=True,
        water="pittwater",
        unpatrolled=True,
    ),
]
_NB = {b.name: b for b in NORTHERN_BEACHES}

NORTHERN_SURF = [
    SurfSpot("Manly", 75, {"NE": 0.8, "E": 0.9, "SE": 0.7, "S": 0.5}, bonus_dirs=(22, 67)),  # offshore WSW
    SurfSpot("Freshwater", 130, {"NE": 0.7, "E": 0.9, "SE": 0.9, "S": 0.7}),  # offshore NW
    SurfSpot("Curl Curl", 115, {"NE": 0.6, "E": 0.9, "SE": 1.0, "S": 0.9}, bonus_dirs=(112, 157)),  # R-NSU4
    # R-NSU2: only above 1.5m (needs a min_hs); faces NE along the point so S-WSW is offshore
    SurfSpot("Dee Why Point", 40, {"NE": 0.2, "E": 0.5, "SE": 0.9, "S": 1.0}, max_hs=4.0, bonus_dirs=(147, 192)),
    SurfSpot("Long Reef", 115, {"NE": 0.3, "E": 0.8, "SE": 1.0, "S": 0.9}, bonus_dirs=(112, 157)),  # offshore W-WNW
    SurfSpot("North Narrabeen", 115, {"NE": 1.0, "E": 1.0, "SE": 0.8, "S": 0.6}, max_hs=3.0, bonus_dirs=(22, 67)),
    SurfSpot("Warriewood", 60, {"NE": 0.8, "E": 1.0, "SE": 0.8, "S": 0.5}, bonus_dirs=(101, 124)),  # SSW offshore
    SurfSpot("Newport", 95, {"NE": 0.8, "E": 0.8, "SE": 0.6, "S": 0.4}, max_hs=2.0),  # The Peak, small-moderate
    SurfSpot("Avalon", 115, {"NE": 0.8, "E": 1.0, "SE": 1.0, "S": 0.9}, max_hs=3.0),  # offshore W
    SurfSpot("Palm Beach", 90, {"NE": 0.8, "E": 1.0, "SE": 1.0, "S": 0.8}, bonus_dirs=(112, 157)),  # offshore W
    # R-NSU6: more breaks from research/northern-reefs-dated.md, each with dated sessions (realsurf's Dee Why reports,
    # Sprout Daily's Manly blog, Tracks). Queenscliff: Manly's north end, a size bigger than South Steyne on S/SE
    SurfSpot("Queenscliff", 105, {"NE": 0.7, "E": 0.9, "SE": 0.9, "S": 0.8}, best_tide="mid"),
    # The Bower (Fairy Bower, with Winki Pop folded in): the right point off the Shelly Beach headland. Faces the open
    # ESE, unlike Shelly Beach inside the bay. 1.2m+ at the break, holds 4m; big S/SSE runs past it
    SurfSpot(
        "The Bower",
        115,
        {"NE": 0.7, "E": 1.0, "SE": 0.9, "S": 0.4},
        max_hs=4.5,
        level="advanced",
        min_hs=1.0,
        best_tide="mid",
        at_pin=True,
        works_from=(60, 150),
    ),
    # R-SU9: pros only. Queenscliff Bombie: only on a big E swell; big S swells just "tickle" it (2022-04-01)
    SurfSpot(
        "Queenscliff Bombie",
        90,
        {"NE": 0.7, "E": 1.0, "SE": 0.8, "S": 0.4},
        max_hs=8.0,
        level="pro",
        min_hs=3.0,
        at_pin=True,
        works_from=(60, 130),
        out_to_sea=True,
        watch_from="the Queenscliff headland, by the rock pool",
    ),
    # Deadmans: the slab under the North Head cliffs off Shelly. S and E both work; out of the SW-SE wind
    SurfSpot(
        "Deadmans",
        70,  # breaks along the cliffs facing ENE, with North Head between it and the S-SW wind
        {"NE": 0.6, "E": 1.0, "SE": 1.0, "S": 0.9},
        max_hs=6.0,
        level="pro",
        min_hs=2.0,
        best_tide="high",
        at_pin=True,
        works_from=(60, 195),
        out_to_sea=True,
        wind_shelter=(135, 225),
        watch_from="the Shelly Beach headland car park and cliffs",
    ),
    # Long Reef Bombie: out off the point, S-SE swell 2.5m+, a long paddle
    SurfSpot(
        "Long Reef Bombie",
        150,
        {"NE": 0.3, "E": 0.7, "SE": 1.0, "S": 1.0},
        max_hs=7.0,
        level="pro",
        min_hs=2.5,
        at_pin=True,
        works_from=(120, 200),
        out_to_sea=True,
        watch_from="the Long Reef headland track",
    ),
    # R-SU10: not yet checked against real days, set up from the surf guides (research/northern-reefs-dated.md).
    # Diggers Rights: a right slab below the Harbord Diggers, Freshwater. Over 3.5m, about 5 days a year
    SurfSpot(
        "Diggers Rights",
        110,
        {"NE": 0.6, "E": 1.0, "SE": 0.8, "S": 0.5},
        max_hs=6.0,
        level="pro",
        min_hs=2.5,
        at_pin=True,
        works_from=(60, 140),
        watch_from="the clifftop above the ledge, below the Harbord Diggers",
        checked=False,
    ),
    # Turimetta: a beach and a left over rocks between Narrabeen and Warriewood; ESE best
    SurfSpot(
        "Turimetta",
        100,
        {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.6},
        level="advanced",
        min_hs=0.8,
        best_tide="mid",
        checked=False,
    ),
    # Bungan: sand over rock, steep at the south end. NE-E; a 1.5m SSE was tiny
    SurfSpot(
        "Bungan",
        115,
        {"NE": 0.9, "E": 1.0, "SE": 0.6, "S": 0.4},
        level="intermediate",
        best_tide="low",
        checked=False,
    ),
    # Bilgola: sand over rock at the north end; NE best, fickle
    SurfSpot(
        "Bilgola",
        120,
        {"NE": 0.9, "E": 1.0, "SE": 0.7, "S": 0.5},
        level="intermediate",
        checked=False,
    ),
    # Little Avalon: a right reef ledge about 400m off the Avalon pool; fun at 2-4 ft, mid to high tide
    SurfSpot(
        "Little Avalon",
        110,
        {"NE": 0.8, "E": 1.0, "SE": 0.9, "S": 0.7},
        max_hs=2.5,
        level="advanced",
        min_hs=0.8,
        best_tide="high",
        at_pin=True,
        checked=False,
    ),
    # Whale Beach: the beach; NE-E best, low to mid tide
    SurfSpot(
        "Whale Beach",
        95,
        {"NE": 0.9, "E": 1.0, "SE": 0.7, "S": 0.5},
        level="intermediate",
        best_tide="low",
        checked=False,
    ),
    # The Wedge: a left over reef and sand at the NORTH end of Whale Beach; NE favoured, low to mid tide
    SurfSpot(
        "The Wedge",
        95,
        {"NE": 1.0, "E": 0.9, "SE": 0.5, "S": 0.3},
        level="advanced",
        min_hs=1.0,
        best_tide="low",
        works_from=(20, 120),
        checked=False,
        at_pin=True,  # the wedge forms right off the north headland; walking back to shore puts it behind it
    ),
    # Collaroy's south corner: tucked behind Long Reef, the hideout in a southerly ("Everybody's at Collaroy",
    # 18 Apr 2025). Needs a big swell outside to get 0.6-1m in the corner
    SurfSpot(
        "Collaroy",
        80,
        {"NE": 0.4, "E": 0.4, "SE": 0.35, "S": 0.15},  # a corner: a 2.5m+ swell outside is about 1m here
        max_hs=3.0,
        best_tide="mid",
        wind_shelter=(160, 225),
    ),
    # South Narrabeen ("Southy"): A-frames, E-SE best, overwhelmed above about 3m; advanced when it's over 2m
    SurfSpot(
        "South Narrabeen",
        95,
        {"NE": 0.9, "E": 1.0, "SE": 0.9, "S": 0.5},
        max_hs=2.6,
        level="intermediate",
        best_tide="mid",
    ),
    # Mona Vale: a fast right off the Rip Bowl. NE best; a 1.5m SSE gave knee-high
    SurfSpot(
        "Mona Vale",
        100,
        {"NE": 1.0, "E": 0.9, "SE": 0.6, "S": 0.3},
        bonus_dirs=(22, 67),
        level="intermediate",
        best_tide="mid",
    ),
    # North Avalon: a heavy left by the north headland. ENE best, but it worked in the big SSE of 2 Apr 2025
    SurfSpot(
        "North Avalon",
        110,
        {"NE": 0.9, "E": 1.0, "SE": 0.9, "S": 0.7},
        max_hs=3.0,
        level="intermediate",
        best_tide="low",
    ),
]

NORTHERN_BEACH_FOR_SURF = {
    "Manly": _NB["Manly"],
    "Freshwater": _NB["Freshwater"],
    "Curl Curl": _NB["North Curl Curl"],
    "Dee Why Point": _NB["Dee Why"],
    "Long Reef": _NB["Long Reef"],
    "North Narrabeen": _NB["North Narrabeen"],
    "Warriewood": _NB["Warriewood"],
    "Newport": _NB["Newport"],
    "Avalon": _NB["Avalon"],
    "Palm Beach": _NB["Palm Beach"],
    "Queenscliff": _NB["Queenscliff"],
    "The Bower": _NB["Shelly Beach"],
    "Collaroy": _NB["Collaroy"],
    "South Narrabeen": _NB["Collaroy"],  # the same stretch of sand; South Narrabeen has no Beachwatch site of its own
    "Mona Vale": _NB["Mona Vale"],
    "North Avalon": _NB["Avalon"],
    "Queenscliff Bombie": _NB["Queenscliff"],
    "Deadmans": _NB["Shelly Beach"],
    "Long Reef Bombie": _NB["Long Reef"],
    "Diggers Rights": _NB["Freshwater"],
    "Turimetta": _NB["Turimetta"],
    "Bungan": _NB["Bungan"],
    "Bilgola": _NB["Bilgola"],
    "Little Avalon": _NB["Avalon"],
    "Whale Beach": _NB["Whale Beach"],
    "The Wedge": _NB["Whale Beach"],
}
for _sp in NORTHERN_SURF:
    _sp.beach = NORTHERN_BEACH_FOR_SURF[_sp.name]

# cleaning_day = the weekday the pool RE-OPENS (it's shut from the previous evening, often until 5pm): R-NP1
NORTHERN_POOLS = [
    Pool("Fairy Bower", _NB["Shelly Beach"], 0.7, cleaning_day=2, facing_override=10),  # Wednesdays, daytime (R-NP2)
    Pool("Queenscliff Rockpool", _NB["Queenscliff"], 0.9, cleaning_day=2),  # Tue night -> Wed
    Pool("Freshwater Rockpool", _NB["Freshwater"], 0.9, cleaning_day=3),  # Wed night -> Thu
    Pool("North Curl Curl Rockpool", _NB["North Curl Curl"], 1.0, best_tide="low"),  # never cleaned; R-NP3
    Pool("South Curl Curl Rockpool", _NB["South Curl Curl"], 0.9, cleaning_day=0),  # Sun night -> Mon
    Pool("Dee Why Rockpool", _NB["Dee Why"], 0.8, cleaning_day=4),  # Thu night -> Fri
    Pool("Collaroy Rockpool", _NB["Collaroy"], 0.7, cleaning_day=1),  # Mon night -> Tue
    Pool("North Narrabeen Rockpool", _NB["North Narrabeen"], 0.8, cleaning_day=1),  # Mon night -> Tue
    Pool("Mona Vale Rockpool", _NB["Mona Vale"], 0.9, cleaning_day=3),  # Wed night -> Thu
    Pool("Newport Rockpool", _NB["Newport"], 0.6, cleaning_day=3),  # Wed night -> Thu
    Pool("Bilgola Rockpool", _NB["Bilgola"], 0.8, cleaning_day=2),  # Tue night -> Wed
    Pool("Avalon Rockpool", _NB["Avalon"], 0.9, cleaning_day=4),  # Thu night -> Fri
    Pool("Whale Beach Rockpool", _NB["Whale Beach"], 0.8, cleaning_day=4),  # Thu night -> Fri
    Pool("Palm Beach Rockpool", _NB["Palm Beach"], 0.7, cleaning_day=0),  # Sun night -> Mon
    Pool("Fairlight Rockpool", _NB["Fairlight"], 0.2, cleaning_day=3),  # Thursdays, daytime (R-NP2)
]

NORTHERN_COORDS = {  # on the sand: OSM natural=beach polygon centres (§2, §3)
    "Manly": (-33.7981, 151.2893),
    "Shelly Beach": (-33.8006, 151.2980),
    "Queenscliff": (-33.7878, 151.2881),
    "Freshwater": (-33.7818, 151.2909),
    "South Curl Curl": (-33.7720, 151.2943),  # south part of the Curl Curl polygon
    "North Curl Curl": (-33.7680, 151.2979),  # north part of the Curl Curl polygon
    "Dee Why": (-33.7505, 151.2990),
    "Long Reef": (-33.7447, 151.3075),
    "Collaroy": (-33.7286, 151.3007),
    "North Narrabeen": (-33.7072, 151.3046),
    "Warriewood": (-33.6904, 151.3087),
    "Mona Vale": (-33.6826, 151.3122),
    "Bungan": (-33.6675, 151.3192),
    "Newport": (-33.6537, 151.3237),
    "Bilgola": (-33.6454, 151.3281),
    "Avalon": (-33.6351, 151.3329),
    "Whale Beach": (-33.6106, 151.3317),
    "Palm Beach": (-33.5978, 151.3251),  # centre of the patrolled southern 600m, not the whole 2.3km
    "Manly Cove": (-33.7989, 151.2827),
    "Little Manly Cove": (-33.8065, 151.2866),
    "Fairlight": (-33.7999, 151.2750),
    "Forty Baskets": (-33.8035, 151.2700),
    "Paradise Beach Baths": (-33.6243, 151.3168),
    # Mosman and the lower north shore (OSM points on the sand or in the baths)
    "Balmoral Baths": (-33.8272, 151.2533),
    "Edwards Beach": (-33.8210, 151.2512),
    "Chinamans Beach": (-33.8147, 151.2484),
    "Clifton Gardens": (-33.8398, 151.2527),
    "Clontarf": (-33.8060, 151.2519),
    "Northbridge Baths": (-33.8064, 151.2222),
    "Hayes Street Beach": (-33.8416, 151.2194),
    "MacCallum Pool": (-33.8453, 151.2280),
    # Added 2026-12-01 (research/new-spots-2026-12.md)
    "Turimetta": (-33.6980, 151.3108),
    "Fishermans Beach": (-33.7373, 151.3063),
    "Reef Beach": (-33.8076, 151.2740),
    "Store Beach": (-33.8121, 151.2896),
    "Collins Flat": (-33.8083, 151.2914),
    "Davidson Reserve": (-33.7677, 151.2004),
    "Bilarong Reserve": (-33.7107, 151.2869),  # Beachwatch point
    "Narrabeen Lagoon": (-33.7042, 151.3030),
    "Clareville Beach": (-33.6344, 151.3116),
    "Taylors Point Baths": (-33.6351, 151.3071),
    "Elvina Bay": (-33.6391, 151.2782),  # Beachwatch point
    "North Scotland Island": (-33.6362, 151.2922),  # Beachwatch point
    "South Scotland Island": (-33.6445, 151.2914),  # Beachwatch point
    "The Basin": (-33.6040, 151.2934),
    "Great Mackerel Beach": (-33.5904, 151.3009),
    "Barrenjoey Beach": (-33.5868, 151.3244),
}
NORTHERN_POOL_COORDS = {  # OSM leisure=swimming_pool polygon centres (main pool where there's a toddler pool too)
    "Fairy Bower": (-33.8008, 151.2945),
    "Queenscliff Rockpool": (-33.7863, 151.2894),
    "Freshwater Rockpool": (-33.7816, 151.2948),
    "North Curl Curl Rockpool": (-33.7676, 151.3016),
    "South Curl Curl Rockpool": (-33.7745, 151.2934),
    "Dee Why Rockpool": (-33.7552, 151.2988),
    "Collaroy Rockpool": (-33.7335, 151.3044),
    "North Narrabeen Rockpool": (-33.7035, 151.3093),
    "Mona Vale Rockpool": (-33.6787, 151.3166),
    "Newport Rockpool": (-33.6585, 151.3246),
    "Bilgola Rockpool": (-33.6474, 151.3278),
    "Avalon Rockpool": (-33.6376, 151.3322),
    "Whale Beach Rockpool": (-33.6135, 151.3322),
    "Palm Beach Rockpool": (-33.5998, 151.3278),
    "Fairlight Rockpool": (-33.8002, 151.2755),
}
NORTHERN_SURF_COORDS = {  # just seaward of each break, checked to be on the water side of the OSM coastline
    "Manly": (-33.7925, 151.2905),
    "Freshwater": (-33.7830, 151.2925),
    "Curl Curl": (-33.7695, 151.3000),
    "Dee Why Point": (-33.7548, 151.3008),
    "Long Reef": (-33.7488, 151.3060),
    "North Narrabeen": (-33.7045, 151.3075),
    "Warriewood": (-33.6898, 151.3112),
    "Newport": (-33.6500, 151.3265),
    "Avalon": (-33.6366, 151.3350),
    "Palm Beach": (-33.5905, 151.3285),
    "Queenscliff": (-33.7842, 151.2925),  # off the north end (Wannasurf pin -33.7836, 151.2907)
    "The Bower": (-33.7993, 151.2986),  # Wannasurf pin, off the headland
    "Collaroy": (-33.7318, 151.3052),  # off the south corner, by the rockpool
    "South Narrabeen": (-33.7180, 151.3062),
    "Mona Vale": (-33.6830, 151.3160),  # Wannasurf pin -33.682, 151.314
    "North Avalon": (-33.6342, 151.3360),  # Mondo pin -33.6342, 151.3352
    "Queenscliff Bombie": (-33.7892, 151.2949),
    "Deadmans": (-33.8003, 151.3005),
    "Long Reef Bombie": (-33.7459, 151.3084),
    "Diggers Rights": (-33.7798, 151.2964),  # Wannasurf pin, below the Harbord Diggers
    "Turimetta": (-33.7002, 151.3122),  # off the Wannasurf pin -33.700, 151.310
    "Bungan": (-33.6662, 151.3228),  # off the Wannasurf pin -33.666, 151.321
    "Bilgola": (-33.6441, 151.3322),  # off the north end (Wannasurf -33.6439, 151.3308)
    "Little Avalon": (-33.6398, 151.3337),  # Mondo pin, about 400m off the pool
    "Whale Beach": (-33.6108, 151.3342),
    "The Wedge": (-33.6080, 151.3355),  # off the north end of the sand (OSM beach -33.6134 to -33.6075)
}

NORTHERN = Region(
    id="northern",
    name="Northern beaches",
    key="north",  # base32hex: letters a-v only
    beaches=NORTHERN_BEACHES,
    pools=NORTHERN_POOLS,
    surf=NORTHERN_SURF,
    coords={
        **NORTHERN_COORDS,
        **NORTHERN_POOL_COORDS,
        **{f"{name} surf": pin for name, pin in NORTHERN_SURF_COORDS.items()},
        **{f"{name} spear": pin for name, pin in NORTHERN_SPEAR_COORDS.items()},
    },
    spear=NORTHERN_SPEAR,
    forecast_point=(-33.752, 151.297),  # Dee Why: land cell by Narrabeen Lagoon, sea cell off Curl Curl
    marine_point=(-33.70, 151.37),  # MFWAM cell (-33.708, 151.375), ~6km off Narrabeen
    favourite="Shelly Beach",
    calendar_env="BEACH_CALENDAR_ID_NORTH",
    tiles="northern-beaches",
    bounds=((-33.87, 151.05), (-33.53, 151.45)),  # = the northern-beaches.pmtiles bbox
    rain_gauges=("94759", "94768"),  # Terrey Hills, Observatory Hill
    bom_town="Mona Vale",
    council_status=True,
    buoys=("Collaroy Narrabeen", "Sydney"),
)
REGIONS = [EASTERN, NORTHERN]
