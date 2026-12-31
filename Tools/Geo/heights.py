"""Step 5c. Reads the 2.5D height raster under every building and plot of the asked tiles.
Output (released): release/building_heights.jsonl.zst, rows of [building key, median cm, 90th percentile cm, pixels].
Resumable: each tile's rows go to work/heights/<tile>.json first; the release file joins whatever exists.

Usage: heights.py [--tiles first|all|29_15,30_15]
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import rasterio, rasterio.features
import shapely
from rasterio.windows import from_bounds, Window
from rasterio.transform import Affine
import pyproj
import citygeo as g
import shapes

BAND_HEIGHT, BAND_PRESENCE = 2, 3
MIN_PRESENCE = 0.3


def sources():
    out = []
    for path in sorted((g.SRC / "heights").glob("*/*.tif")):
        with rasterio.open(path) as d:
            out.append((path, d.bounds, d.crs, d.descriptions, d.nodata))
    return out


def tile_rows(col, row, buildings, files, tf):
    mine = [b for b in buildings if g.tile_of(b["shape"].centroid.x, b["shape"].centroid.y) == (col, row)]
    if not mine:
        return []
    polys = []
    for b in mine:
        p = b["shape"].buffer(-100)                    # stay 1 m inside, away from neighbours
        if p.is_empty or p.area < 4e4:
            p = b["shape"]
        polys.append(shapely.transform(p, lambda xy: np.column_stack(tf.transform(*g.grid_to_en(xy[:, 0], xy[:, 1])))))
    x0, y0, x1, y1 = shapely.total_bounds(polys)
    x0, y0, x1, y1 = np.floor(x0) - 1, np.floor(y0) - 1, np.ceil(x1) + 1, np.ceil(y1) + 1
    w, h = int((x1 - x0) * 2), int((y1 - y0) * 2)
    height = np.full((h, w), np.nan, np.float32)
    for path, b, crs, desc, nodata in files:
        if b.left >= x1 or b.right <= x0 or b.bottom >= y1 or b.top <= y0:
            continue
        with rasterio.open(path) as d:
            win = from_bounds(x0, y0, x1, y1, d.transform)
            win = Window(round(win.col_off), round(win.row_off), w, h)
            v = d.read([BAND_HEIGHT, BAND_PRESENCE], window=win, boundless=True, fill_value=0).astype(np.float32)
            ok = np.isnan(height) & np.isfinite(v[0]) & (v[1] >= MIN_PRESENCE) & (v[0] > 0)
            height[ok] = v[0][ok]
    labels = rasterio.features.rasterize([(p, i + 1) for i, p in enumerate(polys)], out_shape=(h, w),
                                         transform=Affine(0.5, 0, x0, 0, -0.5, y1), dtype="int32")
    good = (labels > 0) & np.isfinite(height)
    lab, val = labels[good], height[good]
    order = np.argsort(lab, kind="stable")
    lab, val = lab[order], val[order]
    at = np.searchsorted(lab, np.arange(1, len(mine) + 2))
    rows = []
    for i, b in enumerate(mine):
        v = val[at[i]:at[i + 1]]
        if len(v) >= 12:
            rows.append([b["id"], round(float(np.median(v)) * 100), round(float(np.percentile(v, 90)) * 100), len(v)])
    return sorted(rows)


def cache():
    return g.cache_for(g.WORK / "heights", __file__, shapes.EXTRACT, shapes.GAPS)


def main():
    arg = sys.argv[sys.argv.index("--tiles") + 1] if "--tiles" in sys.argv else "first"
    folder = cache()
    run(g.parse_tiles(arg), folder)
    join(folder)


def run(tiles, folder):
    """Writes one part file for every asked tile that has none."""
    tiles = [t for t in tiles if not (folder / f"{g.tile_name(*t)}.json").exists()]
    files = sources()
    assert files, "no height files yet"
    tf = pyproj.Transformer.from_crs(g.PROJ, files[0][2], always_xy=True)
    print("todo", len(tiles), "files", len(files), files[0][3], "nodata", files[0][4], flush=True)
    blocks = {}
    for c, r in tiles:
        blocks.setdefault((c // 8, r // 8), []).append((c, r))
    for block in sorted(blocks):
        city = shapes.City(blocks[block], 250)
        for t in blocks[block]:
            rows = tile_rows(*t, city.buildings, files, tf)
            g.replace_atomic(folder / f"{g.tile_name(*t)}.json", g.dump(rows))
        print(block, len(blocks[block]), "tiles done", flush=True)


def join(folder):
    rows = {}
    for path in sorted(folder.glob("*.json")):
        for r in json.loads(path.read_text(encoding="utf-8")):
            rows[r[0]] = r
    with g.LinesOut(shapes.HEIGHTS) as f:
        for key in sorted(rows):
            f.write(rows[key])
    print("rows", len(rows))


if __name__ == "__main__":
    main()
