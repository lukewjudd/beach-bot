"""Clovelly's seabed at 1 m, from the NSW Marine LiDAR 2018 point cloud, for the site's underwater map.

The point cloud (four 1 km .laz tiles, SydEstB2018-C3-AHD_33962xx and 34062xx) is ordered free from ELVIS
(elevation.fsdf.org.au): it isn't committed. Put the tiles in scripts/clovelly_lidar/ (gitignored), then:

  uv run --group build python scripts/build_clovelly_depth.py

Writes web/src/clovelly-depth.json: a grid of 1 m cells over the inlet, each with its height above AHD (the seabed,
or the rock where it's above water) and whether the survey called it reef or sand. Depth at any tide is then the
sea level (on AHD) less the cell's height, which the site works out as you drag the tide.

Also writes web/src/clovelly-buildings.json for the 3D view: the roof height of each 1 m cell the survey called a
building (class 6), so the houses, surf club and pool building stand up out of the ground. It's loaded only with 3D.

And web/src/clovelly-surface.json for the shade on the map: the top of everything (ground, trees, buildings, poles) in
two grids, 1 m over the inlet and 2 m for 600 m round it, where the hill and houses that shade the inlet late in the day
are. The site casts the sun's rays across it (as ShadeMap and UMEP's shadow casting do over a surface model).

Classes kept (Report of Survey, table 3.10): 2 ground (rock above the water), 15 shoals, 16 seabed sand, 17
seabed reef. Each cell takes the median height of its points. Single empty cells between readings (the laser
missed under white water) are filled from their neighbours; bigger gaps stay empty.

Bathymetry © State of New South Wales (DCCEEW), NSW Marine LiDAR Topo-Bathy 2018, CC BY 4.0.
"""

import base64
import glob
import json
from pathlib import Path

import laspy
import numpy as np
from pyproj import Transformer

HERE = Path(__file__).parent
TILES = HERE / "clovelly_lidar"
OUT = HERE.parent.parent / "web" / "src" / "clovelly-depth.json"
OUT_BUILDINGS = OUT.with_name("clovelly-buildings.json")
# The inlet from the beach to just past its mouth (MGA zone 56, metres): picked off a 1 m render of the area
BOX = (339707, 6245847, 340087, 6246107)  # west, south, east, north
CELL = 1.0
KEEP = (2, 15, 16, 17)
BUILDING = 6
ROOF_STEP = 0.25  # m: roofs are stored in quarter metres, one byte a cell (0 = not a building)
NONE = -32768  # no reading
OUT_SURFACE = OUT.with_name("clovelly-surface.json")
# The surface model: every class but noise (7) and the survey's water-column returns (14)
SURFACE = (1, 2, 3, 4, 5, 6, 9, 15, 16, 17)
AROUND = (339100, 6245450, 340400, 6246500)  # the 2 m grid: far enough that a 5° sun clears what's past it
FINE_STEP = 0.25  # m a step in the 1 m grid (the inlet tops out under 64 m)
COARSE_STEP = 0.5  # m a step in the 2 m grid (the hill tops out under 128 m)


def main():
    w0, s0, e0, n0 = BOX
    W, H = int((e0 - w0) / CELL), int((n0 - s0) / CELL)
    xs, ys, zs, cs = [], [], [], []
    bx, by, bz = [], [], []
    for f in sorted(glob.glob(str(TILES / "*.laz"))):
        las = laspy.read(f)
        x, y, z, c = (np.asarray(v) for v in (las.x, las.y, las.z, las.classification))
        m = (x >= w0) & (x < e0) & (y > s0) & (y <= n0) & np.isin(c, KEEP)
        xs.append(x[m]), ys.append(y[m]), zs.append(z[m]), cs.append(c[m])
        m = (x >= w0) & (x < e0) & (y > s0) & (y <= n0) & (c == BUILDING)
        bx.append(x[m]), by.append(y[m]), bz.append(z[m])
    if not xs:
        raise SystemExit(f"no .laz tiles in {TILES}: order them from ELVIS (see the docstring)")
    x, y, z, c = (np.concatenate(v) for v in (xs, ys, zs, cs))
    col = np.clip(((x - w0) / CELL).astype(int), 0, W - 1)
    row = np.clip(((n0 - y) / CELL).astype(int), 0, H - 1)  # row 0 is the north edge
    idx = row * W + col

    # Median height per cell
    order = np.lexsort((z, idx))
    idx, z, c = idx[order], z[order], c[order]
    cells, start, count = np.unique(idx, return_index=True, return_counts=True)
    height = np.full(W * H, np.nan)
    height[cells] = z[start + count // 2]
    # Reef or sand: the majority of the cell's seabed points (rock above the water counts as reef)
    reef = np.zeros(W * H)
    sand = np.zeros(W * H)
    np.add.at(reef, idx, (c == 17) | (c == 2))
    np.add.at(sand, idx, (c == 16) | (c == 15))
    height = height.reshape(H, W)

    # Fill lone empty cells from their neighbours (median of those with a reading, needing at least 5 of 8)
    pad = np.pad(height, 1, constant_values=np.nan)
    neigh = np.stack(
        [pad[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    )
    filled = np.isnan(height) & (np.sum(~np.isnan(neigh), axis=0) >= 5)
    height[filled] = np.nanmedian(neigh[:, filled], axis=0)

    kind = np.where(reef >= sand, 2, 1).reshape(H, W)  # 1 sand, 2 reef
    kind[np.isnan(height)] = 0
    cm = np.where(np.isnan(height), NONE, np.round(height * 100)).astype("<i2")

    to_ll = Transformer.from_crs(7856, 4326, always_xy=True)
    corners = [to_ll.transform(px, py) for px, py in ((w0, n0), (e0, n0), (e0, s0), (w0, s0))]  # NW NE SE SW
    data = {
        "source": "NSW Marine LiDAR Topo-Bathy 2018 (DCCEEW), CC BY 4.0; captured 17-19 Aug 2018",
        "crs": "EPSG:7856",
        "box": list(BOX),
        "cell": CELL,
        "w": W,
        "h": H,
        "corners": [[round(lat, 6), round(lon, 6)] for lon, lat in corners],
        # Height above AHD in cm, row by row from the north-west corner; -32768 = no reading
        "z": base64.b64encode(cm.tobytes()).decode(),
        # 0 no reading, 1 sand, 2 reef or rock
        "kind": base64.b64encode(kind.astype(np.uint8).tobytes()).decode(),
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    have = int((cm != NONE).sum())
    lo, hi = np.nanmin(height), np.nanmax(height)
    print(f"{W}x{H} cells, {have} with a reading ({filled.sum()} filled), heights {lo:.1f} to {hi:.1f} m AHD")
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")
    buildings(np.concatenate(bx), np.concatenate(by), np.concatenate(bz), W, H)
    surface()


def buildings(x, y, z, W, H):
    """Roof heights: the median of each cell's building points, with lone gaps in a roof filled and lone specks
    (a cell with fewer than two building neighbours: a wire, a stray return) dropped."""
    w0, _, _, n0 = BOX
    col = np.clip(((x - w0) / CELL).astype(int), 0, W - 1)
    row = np.clip(((n0 - y) / CELL).astype(int), 0, H - 1)
    idx = row * W + col
    order = np.lexsort((z, idx))
    idx, z = idx[order], z[order]
    cells, start, count = np.unique(idx, return_index=True, return_counts=True)
    roof = np.full(W * H, np.nan)
    roof[cells] = z[start + count // 2]
    roof = roof.reshape(H, W)
    for fill in (True, False):
        pad = np.pad(roof, 1, constant_values=np.nan)
        neigh = np.stack(
            [pad[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
        )
        near = np.sum(~np.isnan(neigh), axis=0)
        if fill:
            gap = np.isnan(roof) & (near >= 5)
            roof[gap] = np.nanmedian(neigh[:, gap], axis=0)
        else:
            roof[~np.isnan(roof) & (near < 2)] = np.nan
    q = np.where(np.isnan(roof), 0, np.clip(np.round(roof / ROOF_STEP), 1, 255)).astype(np.uint8)
    data = {
        "source": "NSW Marine LiDAR Topo-Bathy 2018 (DCCEEW), CC BY 4.0: class 6, buildings",
        "box": list(BOX),
        "cell": CELL,
        "w": W,
        "h": H,
        "step": ROOF_STEP,
        # Roof height above AHD in steps, row by row from the north-west corner; 0 = not a building
        "roof": base64.b64encode(q.tobytes()).decode(),
    }
    OUT_BUILDINGS.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(f"{int((q > 0).sum())} building cells, roofs up to {np.nanmax(roof):.1f} m AHD")
    print(f"wrote {OUT_BUILDINGS} ({OUT_BUILDINGS.stat().st_size // 1024} KB)")


def surface():
    """The top of everything at 1 m over AROUND: the highest point in each cell, then the median of each 3x3, which
    drops wires, birds and lone stray returns but keeps a tree or a roof. Water (and cells with no return, which are
    all sea) is 0: the site raises it to the tide."""
    w0, s0, e0, n0 = AROUND
    W, H = e0 - w0, n0 - s0
    top = np.full(W * H, -np.inf)
    for f in sorted(glob.glob(str(TILES / "*.laz"))):
        las = laspy.read(f)
        x, y, z, c = (np.asarray(v) for v in (las.x, las.y, las.z, las.classification))
        m = (x >= w0) & (x < e0) & (y > s0) & (y <= n0) & np.isin(c, SURFACE)
        col = (x[m] - w0).astype(int)
        row = np.clip((n0 - y[m]).astype(int), 0, H - 1)
        np.maximum.at(top, row * W + col, z[m])
    top = np.maximum(np.where(np.isinf(top), 0, top), 0).reshape(H, W)
    pad = np.pad(top, 1, mode="edge")
    nine = [pad[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    top = np.median(np.stack(nine), axis=0)

    bw, bs, be, bn = BOX
    fine = top[n0 - bn : n0 - bs, bw - w0 : be - w0]
    coarse = top.reshape(H // 2, 2, W // 2, 2).max(axis=(1, 3))  # a cell's highest: a tree still casts its shadow
    q = lambda a, step: np.clip(np.round(a / step), 0, 255).astype(np.uint8)  # noqa: E731
    data = {
        "source": "NSW Marine LiDAR Topo-Bathy 2018 (DCCEEW), CC BY 4.0: the top of every return but noise",
        "fine": {
            "box": list(BOX),
            "cell": 1,
            "w": fine.shape[1],
            "h": fine.shape[0],
            "step": FINE_STEP,
            "top": base64.b64encode(q(fine, FINE_STEP).tobytes()).decode(),
        },
        "coarse": {
            "box": list(AROUND),
            "cell": 2,
            "w": W // 2,
            "h": H // 2,
            "step": COARSE_STEP,
            "top": base64.b64encode(q(coarse, COARSE_STEP).tobytes()).decode(),
        },
    }
    OUT_SURFACE.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(f"surface: inlet up to {fine.max():.1f} m, round it up to {coarse.max():.1f} m AHD")
    print(f"wrote {OUT_SURFACE} ({OUT_SURFACE.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
