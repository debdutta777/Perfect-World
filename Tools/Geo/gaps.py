"""Step 5b. Chooses the machine-drawn outlines that fill holes in OpenStreetMap.
Output (released): release/gap_outlines.jsonl.zst, rows of [plus code, ring] in delta-coded 1e-7 degrees.

Kept: confidence 0.70 or more, 12 m2 or more, under 20% overlap with any mapped building, not crossing a
mapped street or track, not on water or closed ground. An outline that reaches into the clear width of a street
(shapes.CLEAR), a track, a mapped house or a larger machine outline is cut back to it, and dropped when less than
60% or less than 12 m2 is left. So a machine outline never squeezes a street and never overlaps a mapped house.
Works in blocks of tiles with a border, resumable through work/gaps/<block>.json.
"""
import array, collections, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import shapely
from shapely import STRtree
import citygeo as g
import shapes

CONFIDENCE = 0.70   # the per-area thresholds file is not among the approved downloads
MIN_AREA_CM2 = 12e4
BLOCK, BORDER_M = 14, 100


def load():
    """Compact table: a Python object per outline would need several GB."""
    codes, xy, at = [], array.array("i"), array.array("q", [0])
    why = collections.Counter()
    for code, conf, rings in g.read_lines(g.WORK / "google_raw.jsonl.zst"):
        why["read"] += 1
        if conf < CONFIDENCE:
            why["low confidence"] += 1
        elif codes and codes[-1] == code:              # the file is sorted by code
            why["repeated code"] += 1
        else:
            codes.append(code)
            for p in rings[0][:-1]:
                xy.extend(p)
            at.append(len(xy) // 2)
    xy = np.frombuffer(xy, dtype=np.int32).reshape(-1, 2)
    x, y = g.en_to_grid(*g.to_en(xy[:, 0] / 1e7, xy[:, 1] / 1e7))
    return codes, np.column_stack([np.rint(x), np.rint(y)]).astype(np.int32), np.frombuffer(at, dtype=np.int64), why


def cut_back(p, away, before):
    """p without the shapes in away; None when too little, a thin strip or a ring with a hole would be left."""
    q = max(shapes.parts_of(p.difference(shapely.union_all(away))), key=lambda s: s.area, default=None)
    if q is None or q.area < max(MIN_AREA_CM2, 0.6 * before) or q.interiors or q.buffer(-100).is_empty:
        return None
    return q


def keep_out(city):
    """Ground that must stay open: streets at their clear width, tracks at 2 m each side of the middle."""
    out = []
    for r, pts in city.roads:
        if r.get("tu") or r.get("br") or r.get("bp") or len(pts) < 2:
            continue
        line = shapely.LineString(pts)
        if line.intersects(city.frame):
            out.append(line.buffer(min(shapes.wanted(r), shapes.CLEAR[r["c"]]) * 50 + 15, quad_segs=4))
    for r, s in city.records["rail"]:
        if not r.get("tu") and not r.get("br") and r["c"] != "subway":
            out.append(s.buffer(200, quad_segs=4))
    return out


def choose(tiles, codes, grid, at, first):
    """Outlines whose first corner lies in these tiles, after every test."""
    city = shapes.City(tiles, 400, gaps=False, split=False)
    win = shapes.window_box(tiles, BORDER_M)
    core = shapes.window_box(tiles, 0)
    idx = np.nonzero((first[:, 0] >= win[0]) & (first[:, 1] >= win[1]) & (first[:, 0] < win[2]) & (first[:, 1] < win[3]))[0]
    why = collections.Counter()
    ids, polys = [], []
    for i in idx:
        p = shapely.Polygon(grid[at[i]:at[i + 1]])
        if p.is_valid and p.area >= MIN_AREA_CM2:
            ids.append(int(i))
            polys.append(p.simplify(30))
    why["too small or broken"] = len(idx) - len(ids)
    if not ids:
        return [], why
    ids, polys = np.array(ids), np.array(polys)
    bad = np.zeros(len(polys), bool)
    solid = STRtree([b["shape"] for b in city.buildings])
    wet = STRtree([p for k in ("water", "closed") for r, s in city.records[k] for p in shapes.parts_of(s)])
    a, b = solid.query(polys, predicate="intersects")
    cover = np.zeros(len(polys))
    np.add.at(cover, a, shapely.area(shapely.intersection(polys[a], solid.geometries[b])))
    area = shapely.area(polys)
    hit = cover > 0.2 * area
    why["overlaps mapped building"] = int(hit.sum())
    bad |= hit
    hit = np.zeros(len(polys), bool)
    hit[wet.query(polys, predicate="intersects")[0]] = True
    why["on water or closed ground"] = int((hit & ~bad).sum())
    bad |= hit
    away = collections.defaultdict(list)
    for i, j in zip(a, b):
        if not bad[i]:
            away[int(i)].append(solid.geometries[j].buffer(5, join_style="mitre"))
    open_ground = STRtree(keep_out(city))
    for i, j in zip(*open_ground.query(polys, predicate="intersects")):
        if not bad[i]:
            away[int(i)].append(open_ground.geometries[j])
    for i, shapes_away in away.items():
        q = cut_back(polys[i], shapes_away, area[i])
        why["cut back"] += q is not None
        why["street, track or mapped house takes too much"] += q is None
        if q is None:
            bad[i] = True
        else:
            polys[i] = q
    raw_area, area = area, shapely.area(polys)
    ids, polys, area, raw_area = ids[~bad], polys[~bad], area[~bad], raw_area[~bad]
    a, b = STRtree(polys).query(polys, predicate="intersects")
    a, b = a[a < b], b[a < b]
    shared = shapely.area(shapely.intersection(polys[a], polys[b]))
    drop = set()
    for i, j, s in zip(a, b, shared):                  # they also overlap each other: the larger one stays
        if s > 0.2 * min(area[i], area[j]):
            drop.add(int(i if (area[i], codes[ids[i]]) < (area[j], codes[ids[j]]) else j))
    why["overlaps another machine outline"] = len(drop)
    away = collections.defaultdict(list)               # small overlaps: the smaller one gives way
    for i, j, s in zip(a, b, shared):
        if s > 0 and int(i) not in drop and int(j) not in drop:
            small, large = (i, j) if (area[i], codes[ids[i]]) < (area[j], codes[ids[j]]) else (j, i)
            away[int(small)].append(polys[large].buffer(3, join_style="mitre"))
    for i, q in [(i, cut_back(polys[i], v, raw_area[i])) for i, v in away.items()]:
        why["cut back from a larger machine outline"] += q is not None
        if q is None:
            why["larger machine outline takes too much"] += 1
            drop.add(i)
        else:
            polys[i] = q
    out = []
    for k, (i, p) in enumerate(zip(ids, polys)):
        x, y = first[i]
        if k in drop or not (core[0] <= x < core[2] and core[1] <= y < core[3]):
            continue
        xy = np.asarray(p.exterior.coords)[:-1]
        lon, lat = g.to_lonlat(*g.grid_to_en(xy[:, 0], xy[:, 1]))
        q = np.column_stack([np.rint(np.asarray(lon) * 1e7), np.rint(np.asarray(lat) * 1e7)]).astype(np.int64)
        q[1:] -= q[:-1].copy()
        out.append([codes[i], q.ravel().tolist()])
    why["kept"] = len(out)
    return out, why


def main():
    folder = g.cache_for(g.WORK / "gaps", __file__, shapes.EXTRACT, g.WORK / "google_raw.jsonl.zst")
    codes, grid, at, why = load()
    first = grid[at[:-1]]
    print("outlines", len(codes), dict(why), flush=True)
    for r in range(0, g.ROWS, BLOCK):
        for c in range(0, g.COLS, BLOCK):
            path = folder / f"{c:02d}_{r:02d}.json"
            if path.exists():
                continue
            tiles = [(c, r), (min(c + BLOCK, g.COLS) - 1, min(r + BLOCK, g.ROWS) - 1)]
            rows, facts = choose(tiles, codes, grid, at, first)
            g.replace_atomic(path, g.dump({"rows": rows, "why": facts}))
            print(c, r, dict(facts), flush=True)
    rows = []
    for path in sorted(folder.glob("*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        rows += d["rows"]
        why.update(d["why"])
    rows.sort()
    with g.LinesOut(shapes.GAPS) as f:
        for row in rows:
            f.write(row)
    print("kept", len(rows), dict(why))


if __name__ == "__main__":
    main()
