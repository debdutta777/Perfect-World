"""Step 7. Ground level, ground cover and tree points per tile.
Output (released): release/ground_trees.jsonl.zst, one record per tile. Resumable through work/ground/<tile>.json.

Ground: the 30 m surface model includes roofs, so take a low percentile over 330 m, blur, clamp to 1-10 m.
Trees: peaks of the 1 m canopy raster, 4 m or taller, not on buildings, water, carriageways or tracks.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import pyproj, rasterio, shapely
from rasterio.windows import from_bounds, Window
from scipy import ndimage
from shapely import STRtree
import citygeo as g
import shapes

STEP_CM, SIDE = 1600, 33           # ground samples every 16 m, edges shared with the neighbour
COVER_CM, COVER_SIDE = 800, 64     # ground cover every 8 m
KERB_CM, TRACK_CM = 30, 200        # a trunk stands this far outside the widest carriageway, and from a track's middle
GRASS = 30                         # ESA WorldCover class


def smooth_ground():
    e0, n0, e1, n1 = g.rect_en(3000)
    lon, lat = g.to_lonlat([e0, e0, e1, e1], [n0, n1, n0, n1])
    with rasterio.open(next((g.SRC / "dem").glob("*.tif"))) as d:
        win = from_bounds(min(lon), min(lat), max(lon), max(lat), d.transform).round_offsets().round_lengths()
        a, tr = d.read(1, window=win), d.window_transform(win)
    a = ndimage.percentile_filter(a, 20, size=11)
    a = np.clip(ndimage.gaussian_filter(a, 5), 1.0, 10.0)
    return a, tr


def sample_grid(col, row, step, side, half):
    x = col * g.TILE_CM + np.arange(side) * step + half
    y = row * g.TILE_CM + np.arange(side) * step + half
    xx, yy = np.meshgrid(x, y)
    return xx, yy


def cache():
    return g.cache_for(g.WORK / "ground", __file__, shapes.EXTRACT, shapes.GAPS)


def main():
    arg = sys.argv[sys.argv.index("--tiles") + 1] if "--tiles" in sys.argv else "first"
    folder = cache()
    run(g.parse_tiles(arg), folder)
    join(folder)


def run(tiles, folder):
    """Writes one part file for every asked tile that has none."""
    todo = [t for t in tiles if not (folder / f"{g.tile_name(*t)}.json").exists()]
    dem, tr = smooth_ground()
    print("ground", float(dem.min()), float(dem.max()), "todo", len(todo), flush=True)
    cover = rasterio.open(next((g.SRC / "landcover").glob("*.tif")))
    canopy = [rasterio.open(p) for p in sorted((g.SRC / "canopy").glob("*.tif"))]
    print(canopy[0].profile["dtype"], canopy[0].res, canopy[0].crs, canopy[0].nodata, flush=True)
    merc = pyproj.Transformer.from_crs(g.PROJ, canopy[0].crs, always_xy=True)
    back = pyproj.Transformer.from_crs(canopy[0].crs, g.PROJ, always_xy=True)
    blocks = {}
    for c, r in todo:
        blocks.setdefault((c // 8, r // 8), []).append((c, r))
    for block in sorted(blocks):
        city = shapes.City(blocks[block], 60, split=False)
        solid = STRtree([b["shape"] for b in city.buildings])
        shut = STRtree([p for r, s in city.records["closed"] for p in shapes.parts_of(s)])
        wet = STRtree([p for r, s in city.records["water"] for p in shapes.parts_of(s)])
        frame = city.frame
        open_lines = [(shapely.LineString(p), max(120, shapes.wanted(r) * 50 + KERB_CM)) for r, p in city.roads if shapes.at_ground(r) and len(p) > 1]
        open_lines = [(ln, d) for ln, d in open_lines if ln.dwithin(frame, 2000)]
        open_lines += [(s, TRACK_CM) for r, s in city.records["rail"] if shapes.at_ground(r) and r["c"] != "subway"]
        lines, room = np.array([ln for ln, d in open_lines]), np.array([d for ln, d in open_lines], float)
        for c, r in blocks[block]:
            xx, yy = sample_grid(c, r, STEP_CM, SIDE, 0)
            lon, lat = g.to_lonlat(*g.grid_to_en(xx.ravel(), yy.ravel()))
            px, py = ~tr * (np.asarray(lon), np.asarray(lat))
            z = ndimage.map_coordinates(dem, [py - 0.5, px - 0.5], order=1, mode="nearest")
            xx, yy = sample_grid(c, r, COVER_CM, COVER_SIDE, COVER_CM // 2)
            lon, lat = g.to_lonlat(*g.grid_to_en(xx.ravel(), yy.ravel()))
            win = from_bounds(min(lon), min(lat), max(lon), max(lat), cover.transform)
            win = Window(int(win.col_off) - 1, int(win.row_off) - 1, int(win.width) + 4, int(win.height) + 4)
            patch, pt = cover.read(1, window=win), cover.window_transform(win)
            cx, cy = ~pt * (np.asarray(lon), np.asarray(lat))
            kinds = patch[cy.astype(int), cx.astype(int)]
            # Closed ground shows nothing of its inside: no real tree positions, and plain grass as its cover.
            hidden = shut.query(shapely.points(xx.ravel(), yy.ravel()), predicate="intersects")[0]
            kinds = kinds.copy()
            kinds[hidden] = GRASS
            trees = tree_points(c, r, canopy, merc, back)
            if len(trees):
                pts = shapely.points(trees[:, 0], trees[:, 1])
                bad = np.zeros(len(pts), bool)
                bad[solid.query(pts, predicate="intersects")[0]] = True
                bad[shut.query(pts, predicate="intersects")[0]] = True
                bad[wet.query(pts, predicate="intersects")[0]] = True
                if len(lines):
                    bad[STRtree(pts).query(lines, predicate="dwithin", distance=room)[1]] = True
                trees = trees[~bad]
            trees = trees - np.array([c * g.TILE_CM, r * g.TILE_CM, 0])
            g.replace_atomic(folder / f"{g.tile_name(c, r)}.json", g.dump(
                {"t": [c, r], "z": np.rint(z * 100).astype(int).tolist(), "c": kinds.astype(int).tolist(),
                 "tr": trees.astype(int).ravel().tolist()}))
        print(block, "done", flush=True)


def join(folder):
    paths = sorted(folder.glob("*.json"))
    with g.LinesOut(shapes.GROUND) as f:
        for p in paths:
            f.write(json.loads(p.read_text(encoding="utf-8")))
    print("tiles", len(paths))


def tree_points(c, r, canopy, merc, back):
    T = g.TILE_CM
    e, n = g.grid_to_en(np.array([c, c + 1, c, c + 1]) * T, np.array([r, r, r + 1, r + 1]) * T)
    mx, my = merc.transform(e, n)
    x0, y0, x1, y1 = min(mx) - 12, min(my) - 12, max(mx) + 12, max(my) + 12
    found = []
    for d in canopy:
        b = d.bounds
        if b.left >= x1 or b.right <= x0 or b.bottom >= y1 or b.top <= y0:
            continue
        win = from_bounds(max(x0, b.left), max(y0, b.bottom), min(x1, b.right), min(y1, b.top), d.transform)
        win = Window(int(win.col_off), int(win.row_off), int(win.width), int(win.height))
        a, tr = d.read(1, window=win).astype(np.float32), d.window_transform(win)
        a[a > 60] = 0                                  # no-data and nonsense
        soft = ndimage.gaussian_filter(a, 1.0)
        peak = (soft == ndimage.maximum_filter(soft, size=7)) & (a >= 4)
        iy, ix = np.nonzero(peak)
        px, py = tr * (ix + 0.5, iy + 0.5)
        ee, nn = back.transform(px, py)
        x, y = g.en_to_grid(np.asarray(ee), np.asarray(nn))
        found.append(np.column_stack([np.rint(x), np.rint(y), np.rint(ndimage.maximum_filter(a, 3)[iy, ix] * 10)]))
    if not found:
        return np.zeros((0, 3))
    pts = np.vstack(found)
    pts = pts[(pts[:, 0] >= c * T) & (pts[:, 0] < (c + 1) * T) & (pts[:, 1] >= r * T) & (pts[:, 1] < (r + 1) * T)]
    return pts[np.lexsort((pts[:, 0], pts[:, 1]))]


if __name__ == "__main__":
    main()
