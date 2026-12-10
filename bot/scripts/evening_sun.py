"""Where the evening sun stays longest at every beach: a test before it goes on the site. Pools are small enough to
work out when you get there.

For each spot, NSW Spatial Services' public 5 m elevation (NSW_5M_Elevation, from stereo aerial photos) is fetched for
900 m round it: the ground only, no buildings or trees. Every seat (2 m apart on the spot's dry sand) sends a ray
towards the sun every 5 minutes through the last 5 hours before sunset, and keeps the last time it was in the sun.
The best zone is every seat within 15 minutes of the best one. Where most of the spot is in it, it says "anywhere".
On Clovelly it gives the same place and time as the 1 m LiDAR surface (the outer north terraces, 7:34-7:49pm on
10 Dec 2026).

  uv run --group build --with pillow python scripts/evening_sun.py 2026-12-10 ../research/evening-sun [names...]

Writes <out>/<spot>.jpg (the aerial photo with the zones), <out>/summary.csv and a contact sheet per region, and the
site's web/src/evening-sun.json: where to sit on each beach for the most sun.
Spots with no sand outline (a reserve or a jetty on Pittwater) are left out.
"""

import csv
import io
import json
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import requests
import shapely
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union

from beach_bot.beaches import EASTERN, NORTHERN
from beach_bot.export import spot_id

SRV = "https://maps.six.nsw.gov.au/arcgis/rest/services/public"
TZ = ZoneInfo("Australia/Sydney")
REACH = 900  # m of ground round it: a 5° sun clears what's further
CELL = 5
# Where people sit (the seats): OpenStreetMap's sand (natural=beach) that's above the tide on the height grid, and a
# few drawn by hand (HAND: the concrete at Clovelly). Kept to the spot: within AROUND m of its pin
AROUND = 250
# m above sea level on the height grid: dry at most high tides (Sydney's mean high water is about 0.5), and on the ocean
# out of the wash. The grid reads shallow water at 0.5 in places, so the photo has to show sand too (SAND_BRIGHT)
DRY = {"ocean": 0.8, "sheltered": 0.4}
SAND_BRIGHT = 110  # mean of the photo's red, green and blue: dry sand is 180-235, wet sand 110, water under 90
SEAT = 2  # m between seats
MARGIN = 40  # m of photo round the seats
# m of sand past OSM's coastline still counted: it's drawn anywhere from the back of the beach to the low-tide line, so
# it only rules out what's clearly water (Botany Bay's sand outlines run 100 m out into the bay)
PAST_COAST = 30
OSM = Path(__file__).parent.parent.parent / "research" / "evening-sun" / "osm"  # Overpass answers, cached
ANYWHERE = 0.75  # this share of the seats in the best zone: the whole spot is as good
STEP = 5  # minutes
BEST = 15  # minutes: the best zone
TO_MGA = Transformer.from_crs(4326, 7856, always_xy=True)
SITE = Path(__file__).parent.parent.parent / "web" / "src" / "evening-sun.json"
BOLD = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 34)
PLAIN = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 24)


def get(url):
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=180)
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(10 * (attempt + 1))  # their server has bad minutes


def sun(when, lat, lon):
    """The sun's height and bearing (degrees) at a UTC time: the Astronomical Almanac's low-precision formula."""
    n = when.timestamp() / 86400 - 10957.5
    L = (280.46 + 0.9856474 * n) % 360
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = math.radians(L + 1.915 * math.sin(g) + 0.02 * math.sin(2 * g))
    eps = math.radians(23.439 - 4e-7 * n)
    dec = math.asin(math.sin(eps) * math.sin(lam))
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    ha = math.radians((280.46061837 + 360.98564736629 * n + lon) % 360) - ra
    p = math.radians(lat)
    alt = math.asin(math.sin(p) * math.sin(dec) + math.cos(p) * math.cos(dec) * math.cos(ha))
    az = math.atan2(-math.sin(ha), math.tan(dec) * math.cos(p) - math.sin(p) * math.cos(ha))
    return math.degrees(alt), math.degrees(az) % 360


def sunset(day, lat, lon):
    t = datetime.fromisoformat(f"{day}T23:00").replace(tzinfo=TZ)
    while sun(t.astimezone(UTC), lat, lon)[0] < -0.83:
        t -= timedelta(minutes=1)
    return t + timedelta(minutes=1)


def ground(w, s, e, n):
    url = (
        f"{SRV}/NSW_5M_Elevation/ImageServer/exportImage?bbox={w},{s},{e},{n}&bboxSR=7856&imageSR=7856"
        f"&size={int((e - w) / CELL)},{int((n - s) / CELL)}&format=tiff&pixelType=F32"
        "&interpolation=RSP_BilinearInterpolation&f=image"
    )
    z = np.array(Image.open(io.BytesIO(get(url))), dtype=np.float32)
    return np.maximum(np.where(np.isfinite(z) & (z > -50), z, 0), 0)


# Seats drawn by hand, in MGA zone 56 metres (EPSG:7856), where OSM's outlines miss where people sit
HAND = {
    "Clovelly": [
        # the north terraces, to the outer end
        [
            (339838.5, 6246030.6),
            (339868.5, 6246030.6),
            (339876.8, 6246012.3),
            (339940.1, 6245992.3),
            (339983.5, 6245985.6),
            (339983.5, 6245953.9),
            (339923.5, 6245963.9),
            (339863.5, 6245995.6),
            (339843.5, 6246012.3),
        ],
        # the south promenade, the pool to the surf club
        [
            (339790.1, 6246003.9),
            (339856.8, 6245958.9),
            (339906.8, 6245918.9),
            (339910.1, 6245903.9),
            (339896.8, 6245902.3),
            (339850.1, 6245942.3),
            (339813.5, 6245972.3),
            (339786.8, 6245995.6),
        ],
    ],
}


def outlines():
    """OSM's sand and pool outlines in MGA metres: [(kind, polygon)]. Overpass answers, saved in OSM."""
    out = []
    for f in sorted(OSM.glob("*.json")):
        for e in json.loads(f.read_text())["elements"]:
            t = e.get("tags", {})
            kind = "sand" if t.get("natural") == "beach" else "pool" if t.get("leisure") == "swimming_pool" else None
            rings = [e["geometry"]] if e["type"] == "way" and "geometry" in e else []
            if e["type"] == "relation":
                rings = [m["geometry"] for m in e.get("members", []) if m.get("role") == "outer" and "geometry" in m]
            for g in rings:
                if kind and len(g) >= 4:
                    poly = Polygon([TO_MGA.transform(q["lon"], q["lat"]) for q in g]).buffer(0)
                    if poly.area > 20:
                        out.append((kind, poly))
    return out


COAST = Path(__file__).parent / "coastline.json"  # OSM's coastline, from build_swell_windows.py (gitignored)


LINES = []  # the coastline, loaded once in main()


def coast_lines():
    """The coastline in MGA metres, as lines with the land on their left (OSM's rule)."""
    return [LineString([TO_MGA.transform(lon, lat) for lat, lon in way]) for way in json.loads(COAST.read_text())]


def land_near(x0, y0, lines, r=AROUND + 50):
    """Land within r m: the box cut along the coastline, keeping the pieces on the coast's left. Harbour shores are
    coastline too. With no coastline near (a lagoon), all of it."""
    box_ = Point(x0, y0).buffer(r, cap_style="square")
    near = [ln.intersection(box_) for ln in lines if ln.intersects(box_)]
    if not near:
        return box_
    land = []
    for face in polygonize(shapely.node(unary_union([box_.boundary, *near]))):
        p = face.representative_point()
        seg = min(lines, key=lambda ln: ln.distance(p))
        d = seg.project(p)
        a, b = seg.interpolate(max(d - 1, 0)), seg.interpolate(min(d + 1, seg.length))
        if (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x) > 0:  # left of the coast's direction
            land.append(face)
    return unary_union(land) if land else box_


def seats(spot, x0, y0, shapes):
    """Where people sit at a spot, as a shape (sand still to be kept above the tide), and where it came from."""
    near = Point(x0, y0).buffer(AROUND)
    pin = Point(x0, y0)
    sand = [p for k, p in shapes if k == "sand" and p.intersects(near)]
    if sand:  # the beach at the pin, not the next one along (Barrenjoey's pin is 200 m from Palm Beach's sand)
        first = min(p.distance(pin) for p in sand)
        sand = [p for p in sand if p.distance(pin) <= first + 30]
    sand = near.intersection(unary_union(sand)).intersection(land_near(x0, y0, LINES).buffer(PAST_COAST))
    if spot.name in HAND:  # drawn seats, on top of any sand (and not kept to the circle: they're placed by hand)
        return unary_union([sand, *(Polygon(p) for p in HAND[spot.name])]), "drawn"
    return (sand, "sand") if not sand.is_empty else (Point(x0, y0).buffer(25), "none")


def sandy(x0, y0, xs, ys):
    """Which seats look like sand on the aerial photo: bright, and no greener than red (water is dark or green)."""
    r = AROUND
    url = (
        f"{SRV}/NSW_Imagery/MapServer/export?bbox={x0 - r},{y0 - r},{x0 + r},{y0 + r}&bboxSR=7856&imageSR=7856"
        f"&size={2 * r},{2 * r}&format=png&f=image"
    )
    im = np.array(Image.open(io.BytesIO(get(url))).convert("RGB")).astype(int)
    px = im[np.clip((y0 + r - ys).astype(int), 0, 2 * r - 1), np.clip((xs - x0 + r).astype(int), 0, 2 * r - 1)]
    return (px.mean(axis=1) >= SAND_BRIGHT) & (px[:, 0] >= px[:, 1] - 5)


def evening(spot, lat, lon, day, shapes):
    x0, y0 = TO_MGA.transform(lon, lat)
    W, N = x0 - REACH, y0 + REACH
    z = ground(W, y0 - REACH, x0 + REACH, N)
    H, Wd = z.shape
    top = float(z.max())
    area, source = seats(spot, x0, y0, shapes)
    grid = np.arange(-AROUND, AROUND, SEAT) + SEAT / 2
    gx, gy = np.meshgrid(x0 + grid, y0 - grid)
    inside = shapely.contains_xy(area, gx, gy)
    xs, ys = gx[inside], gy[inside]
    zs = z[((N - ys) / CELL).astype(int), ((xs - W) / CELL).astype(int)]
    if source == "sand":  # OSM's sand often runs out past the low-tide line
        dry = (zs >= DRY["ocean" if spot.water == "ocean" else "sheltered"]) & sandy(x0, y0, xs, ys)
        xs, ys, zs = xs[dry], ys[dry], zs[dry]
    zs = zs + 0.3
    rr = xs  # one per seat

    def lit(alt, az):
        dx, dy, rise = math.sin(math.radians(az)), math.cos(math.radians(az)), math.tan(math.radians(alt))
        shade = np.zeros(len(rr), bool)
        d = CELL / 2
        while d < REACH:
            zz = zs + d * rise
            live = ~shade & (zz <= top)
            if not live.any():
                break
            c = ((xs + dx * d - W) / CELL).astype(int)
            r = ((N - ys - dy * d) / CELL).astype(int)
            ok = (c >= 0) & (r >= 0) & (c < Wd) & (r < H)
            h = np.zeros(len(rr), np.float32)
            h[ok] = z[r[ok], c[ok]]
            shade |= live & (h > zz)
            d += CELL / 2
        return ~shade

    down = sunset(day, lat, lon)
    last = np.full(len(rr), np.nan)  # minutes before sunset the sun last reached each cell
    t = down - timedelta(hours=5)
    while t < down:
        alt, az = sun(t.astimezone(UTC), lat, lon)
        if alt > 0:
            last[lit(alt, az)] = (down - t).seconds / 60
        t += timedelta(minutes=STEP)
    return xs, ys, last, down, source


def picture(name, xs, ys, last, down, out):
    """The aerial photo round the seats, each seat coloured by when it loses the sun."""
    x0, y0 = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    R = max(150, (xs.max() - xs.min()) / 2 + MARGIN, (ys.max() - ys.min()) / 2 + MARGIN)
    PX = min(3, 1400 / (2 * R))
    img = get(
        f"{SRV}/NSW_Imagery/MapServer/export?bbox={x0 - R},{y0 - R},{x0 + R},{y0 + R}&bboxSR=7856&imageSR=7856"
        f"&size={round(2 * R * PX)},{round(2 * R * PX)}&format=jpg&f=image"
    )
    photo = Image.open(io.BytesIO(img)).convert("RGB")
    im = Image.blend(photo, Image.new("RGB", photo.size, (0, 0, 0)), 0.45).convert("RGBA")
    over = Image.new("RGBA", photo.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(over)
    best = np.nanmin(last) if len(last) and np.isfinite(last).any() else None
    for x, y, v in zip(xs, ys, np.where(np.isnan(last), 999, last), strict=True):
        f = max(0.0, 1 - v / 120)
        col = (
            (255, 140, 0, 230)
            if best is not None and v <= best + BEST
            else (int(40 + 200 * f), int(70 + 150 * f), int(170 - 140 * f), 170)
        )
        px, py = (x - x0 + R - SEAT / 2) * PX, (y0 + R - y - SEAT / 2) * PX
        dr.rectangle([px, py, px + SEAT * PX, py + SEAT * PX], fill=col)
    photo = Image.alpha_composite(im, over).convert("RGB")
    im = Image.new("RGB", (photo.size[0], photo.size[1] + 84), (0, 0, 0))
    im.paste(photo, (0, 84))
    d2 = ImageDraw.Draw(im)
    d2.text((18, 8), f"{name}: sunset {down:%-I:%M}pm", fill=(255, 255, 255), font=BOLD)
    if best is None:
        line = "In shade for the last 5 hours"
    else:
        t1 = down - timedelta(minutes=float(best))
        if share(last) >= ANYWHERE:
            line = f"Anywhere: sun until {t1 - timedelta(minutes=BEST):%-I:%M}–{t1:%-I:%M}pm"
        else:
            zone = f"{t1 - timedelta(minutes=BEST):%-I:%M}–{t1:%-I:%M}pm"
            line = f"Orange: sun until {zone}. Yellow to blue: shade sooner"
    d2.text((18, 50), line, fill=(220, 220, 220), font=PLAIN)
    im.save(out)


def share(last):
    """Share of the seats in the best zone."""
    if not np.isfinite(last).any():
        return 0.0
    return float(np.mean(np.where(np.isnan(last), 999, last) <= np.nanmin(last) + BEST))


# Where to sit, said by hand where the compass reads oddly (Clovelly's terraces run out along the inlet's north side)
WHERE = {"Clovelly": "on the north side, out towards the point"}
ENDS = ("north", "east", "south", "west")


def where(spot, xs, ys, last):
    """Where to sit for the most sun, to follow "Sit": which end of the beach (along the shore) and whether it's down
    by the water or up the back (across it, by the way the beach faces). "at the north end, near the water"."""
    if spot.name in WHERE:
        return WHERE[spot.name]
    pick = np.where(np.isnan(last), 999, last) <= np.nanmin(last) + BEST
    out = math.sin(math.radians(spot.facing)), math.cos(math.radians(spot.facing))  # towards the water
    side = out[1], -out[0]  # along the shore

    def spread(u):  # how far the sand reaches that way from its middle, and how far the zone sits
        a = (xs - xs.mean()) * u[0] + (ys - ys.mean()) * u[1]
        return np.percentile(np.abs(a), 90), a[pick].mean()

    reach, along = spread(side)
    depth, across = spread(out)
    words = []
    if abs(along) > max(0.3 * reach, 15):
        u = side if along > 0 else (-side[0], -side[1])
        words.append(f"at the {ENDS[round(math.degrees(math.atan2(*u)) % 360 / 90) % 4]} end")
    if abs(across) > max(0.3 * depth, 5):
        words.append("near the water" if across > 0 else "up the back")
    return ", ".join(words) if words else "in the middle"


def one(region, spot, day, outdir, shapes):
    lat, lon = region.coords[spot.name]
    xs, ys, last, down, source = evening(spot, lat, lon, day, shapes)
    if source == "none" or not np.isfinite(last).any():
        print(f"{spot.name}: no sand outline, left out")
        return None
    safe = spot.name.replace("/", "-").replace("'", "")
    picture(spot.name, xs, ys, last, down, outdir / f"{safe}.jpg")
    ok = np.isfinite(last)
    until = lambda m: (down - timedelta(minutes=float(m))).strftime("%H:%M") if m is not None else ""  # noqa: E731
    row = {
        "region": region.id,
        "spot": spot.name,
        "sunset": down.strftime("%H:%M"),
        "seats": source,
        "spots": len(xs),
        "best_until": until(np.nanmin(last)) if ok.any() else "",
        "median_until": until(np.nanmedian(last)) if ok.any() else "",
        "best_share": round(share(last), 2),
        "anywhere": share(last) >= ANYWHERE,
        "file": f"{safe}.jpg",
        "id": spot_id(spot),
        "before": round(float(np.nanmin(last))),
        "where": where(spot, xs, ys, last),
    }
    (outdir / f"{safe}.json").write_text(json.dumps(row))
    print(f"{spot.name:28} sun until {row['best_until'] or '-':5} at best, {row['median_until'] or '-':5} typically")
    return row


def safely(region, spot, day, outdir, shapes):
    """One spot, or the one it already did (its .json is there), or None if a server won't answer."""
    done = outdir / f"{spot.name.replace('/', '-').replace("'", '')}.json"
    if done.exists():
        return json.loads(done.read_text())
    try:
        return one(region, spot, day, outdir, shapes)
    except requests.RequestException as e:
        print(f"{spot.name}: skipped ({e})")
        return None


def sheet(rows, outdir, region):
    files = [outdir / r["file"] for r in rows if r["region"] == region]
    cols, size = 4, 460
    rows_n = math.ceil(len(files) / cols)
    out = Image.new("RGB", (cols * (size + 8), rows_n * (size + 8)), (0, 0, 0))
    for i, f in enumerate(files):
        out.paste(Image.open(f).resize((size, size)), ((i % cols) * (size + 8), (i // cols) * (size + 8)))
    out.save(outdir / f"sheet-{region}.jpg", quality=82)


def main():
    day, outdir = sys.argv[1], Path(sys.argv[2])
    names = set(sys.argv[3:])
    outdir.mkdir(parents=True, exist_ok=True)
    jobs = [
        (region, spot) for region in (EASTERN, NORTHERN) for spot in region.beaches if not names or spot.name in names
    ]
    with ThreadPoolExecutor(4) as pool:
        shapes = outlines()
        LINES.extend(coast_lines())
        rows = [r for r in pool.map(lambda j: safely(*j, day, outdir, shapes), jobs) if r]
    with open(outdir / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    if not names:  # the site's copy: every beach, so only from a full run
        site = {r["id"]: {k: r[k] for k in ("anywhere", "where")} for r in rows}
        SITE.write_text(json.dumps(site, separators=(",", ":"), sort_keys=True) + "\n")
    for region in {r["region"] for r in rows}:
        sheet(rows, outdir, region)
    print(f"wrote {len(rows)} spots to {outdir}")


if __name__ == "__main__":
    main()
