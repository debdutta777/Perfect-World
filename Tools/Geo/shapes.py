"""Steps 4-6: reads the released inputs and gives metric building, road, rail, water and land shapes.

Everything here works in grid centimetres (citygeo: x east, y SOUTH, whole numbers) and reads only
release/*.zst, so the pack can be rebuilt from the released files alone. Results for a tile do not
depend on which window of tiles is asked for (test_geo.py checks this).
"""
import collections, hashlib, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import Polygon, LineString, box
import citygeo as g

EXTRACT = g.RELEASE / "osm_extract.jsonl.zst"
GAPS = g.RELEASE / "gap_outlines.jsonl.zst"
HEIGHTS = g.RELEASE / "building_heights.jsonl.zst"
GROUND = g.RELEASE / "ground_trees.jsonl.zst"

# Default carriageway widths in metres where the map gives none [E]; oneway halves of big roads are narrower.
WIDTH = {"motorway": 10.5, "trunk": 10.5, "primary": 10.0, "secondary": 8.5, "tertiary": 7.0, "motorway_link": 6.0,
         "trunk_link": 6.0, "primary_link": 5.5, "secondary_link": 5.5, "tertiary_link": 5.0, "unclassified": 5.0,
         "residential": 4.5, "living_street": 3.5, "service": 3.5, "road": 4.0, "pedestrian": 5.0, "track": 3.0,
         "cycleway": 2.0, "footway": 2.0, "path": 1.5, "steps": 2.0}
# Clear widths in metres. CLEAR: gaps.py cuts machine-drawn houses back so that at least this much stays open.
# FLOOR: a street is never packed narrower than this; where a MAPPED house stands closer, the piece is marked "tight".
CLEAR = {"motorway": 9.0, "trunk": 7.5, "primary": 7.0, "secondary": 6.0, "tertiary": 5.0, "motorway_link": 5.0, "trunk_link": 5.0,
         "primary_link": 4.5, "secondary_link": 4.5, "tertiary_link": 4.0, "unclassified": 3.5, "residential": 3.0, "living_street": 2.5,
         "service": 2.5, "road": 2.5, "pedestrian": 2.5, "track": 2.5, "cycleway": 1.5, "footway": 1.2, "path": 1.2, "steps": 1.2}
FLOOR = {"motorway": 7.0, "trunk": 5.5, "primary": 5.5, "secondary": 5.0, "tertiary": 4.0, "motorway_link": 4.0, "trunk_link": 4.0,
         "primary_link": 3.5, "secondary_link": 3.5, "tertiary_link": 3.5, "unclassified": 2.0, "residential": 1.8, "living_street": 1.8,
         "service": 1.8, "road": 1.8, "pedestrian": 1.8, "track": 1.8, "cycleway": 0.9, "footway": 0.9, "path": 0.9, "steps": 0.9}
MAIN = {c for c in CLEAR if c.removesuffix("_link") in ("motorway", "trunk", "primary", "secondary", "tertiary")}
FOOT = {"footway", "path", "steps", "cycleway", "pedestrian", "track"}
SPLIT_FRONT_M, PLOT_MIN_M, PLOT_MAX_M = 14.0, 4.5, 9.0
NEVER_SPLIT = {"flats", "works", "civic", "worship", "roof", "construction"}
TALL_FLOORS = 8                    # a building mapped this tall is one tower, never a row of plots
ON_LINE_CM = 20                    # a street this close to a house runs through it or against it
PIECE_CM = 4800


def decode_line(flat):
    a = np.asarray(flat, dtype=np.int64).reshape(-1, 2)
    a = np.cumsum(a, axis=0) / 1e7
    x, y = g.en_to_grid(*g.to_en(a[:, 0], a[:, 1]))
    return np.column_stack([np.rint(x), np.rint(y)])


def decode_area(polygons):
    shapes = []
    for rings in polygons:
        pts = [decode_line(r) for r in rings]
        if len(pts[0]) >= 3:
            shapes.append(Polygon(pts[0], [p for p in pts[1:] if len(p) >= 3]))
    if not shapes:
        return Polygon()
    shape = shapes[0] if len(shapes) == 1 else shapely.MultiPolygon(shapes)
    return shape if shape.is_valid else shapely.make_valid(shape)


def parts_of(shape):
    if shape.geom_type == "Polygon":
        return [] if shape.is_empty else [shape]
    return [p for s in getattr(shape, "geoms", []) for p in parts_of(s)]


def window_box(tiles, margin_m):
    c0, c1 = min(t[0] for t in tiles), max(t[0] for t in tiles) + 1
    r0, r1 = min(t[1] for t in tiles), max(t[1] for t in tiles) + 1
    m = margin_m * 100
    return c0 * g.TILE_CM - m, r0 * g.TILE_CM - m, c1 * g.TILE_CM + m, r1 * g.TILE_CM + m


def lonlat_box(win):
    """The window as integer 1e-7 degrees, a little too large, to skip far records quickly."""
    e0, n1 = g.grid_to_en(win[0], win[1])
    e1, n0 = g.grid_to_en(win[2], win[3])
    lon, lat = g.to_lonlat([e0, e0, e1, e1], [n0, n1, n0, n1])
    return ((min(lon) - 1e-3) * 1e7, (min(lat) - 1e-3) * 1e7, (max(lon) + 1e-3) * 1e7, (max(lat) + 1e-3) * 1e7)


def near(first_ring, b, slack=300000):
    """Cheap test on the first point of an outline; slack is 3 km, outlines are far smaller."""
    return b[0] - slack <= first_ring[0] <= b[2] + slack and b[1] - slack <= first_ring[1] <= b[3] + slack


def at_ground(r):
    """Only real bridges and tunnels leave the ground. A layer number alone does not: the game reads it the same way."""
    return not r.get("br") and not r.get("tu")


class City:
    def __init__(self, tiles, margin_m=250.0, buildings=True, gaps=True, split=True):
        self.tiles = tiles
        self.win = window_box(tiles, margin_m)
        frame = box(*self.win)
        b = lonlat_box(self.win)
        self.records = collections.defaultdict(list)   # kind -> [(fields, shape)]
        self.roads = []                                # every road, whole rectangle: connectivity needs it
        raw = []
        for r in g.read_lines(EXTRACT):
            k = r["k"]
            if k == "road":
                self.roads.append((r, decode_line(r["g"])))
                continue
            if k == "building":
                if buildings and r["g"] and near(r["g"][0][0], b):
                    shape = decode_area(r["g"])
                    if not shape.is_empty and shape.intersects(frame):
                        raw.append((r, shape))
                continue
            geometry = r.pop("g")
            if isinstance(geometry[0] if geometry else 0, int):
                pts = decode_line(geometry)
                shape = shapely.Point(pts[0]) if len(pts) == 1 else LineString(pts)
            else:
                shape = decode_area(geometry)
            if not shape.is_empty and shape.intersects(frame):
                self.records[k].append((r, shape))
        self.frame = frame
        if buildings:
            self.make_buildings(raw, gaps, split)

    # ---- buildings -----------------------------------------------------------------------------
    def make_buildings(self, raw, gaps, split):
        self.stats = collections.Counter()
        outlines = []
        for r, shape in raw:
            for j, p in enumerate(sorted(parts_of(shape), key=lambda p: (-p.area, p.bounds))):
                if p.area >= 4e4:                      # 4 m2 in cm2
                    outlines.append((f"osm:{r['i']}" + (f"/{j}" if j else ""), 0, r, p))
        # Drop an outline that lies 90% inside a bigger one (drawn twice in the source).
        shapes = [o[3] for o in outlines]
        tree = STRtree(shapes)
        gone = set()
        if shapes:
            a, c = tree.query(shapes, predicate="intersects")
            mask = a != c
            for i, j in zip(a[mask], c[mask]):
                p, q = shapes[i], shapes[j]
                if (p.area, outlines[i][0]) < (q.area, outlines[j][0]) and p.intersection(q).area > 0.9 * p.area:
                    gone.add(int(i))
        self.stats["duplicate_outlines_dropped"] = len(gone)
        outlines = [o for i, o in enumerate(outlines) if i not in gone]
        if gaps and GAPS.exists():
            b = lonlat_box(self.win)
            for code, ring in g.read_lines(GAPS):
                if near(ring, b, 0):
                    p = Polygon(decode_line(ring))
                    if not p.is_valid:
                        p = max(parts_of(shapely.make_valid(p)), key=lambda q: q.area, default=None)
                    if p is not None and p.intersects(self.frame):
                        outlines.append((f"gob:{code}", 1, {}, p))
        outlines.sort(key=lambda o: o[0])
        self.stats["outlines"] = len(outlines)
        self.buildings = []
        lines = [LineString(pts) for r, pts in self.roads if not r.get("tu") and len(pts) > 1]
        streets = STRtree(lines)
        main_streets = MainStreets(self.roads, self.frame)
        works = STRtree([q for r, s in self.records["land"] if r["c"] in ("industrial", "railway") for q in parts_of(s)])
        for ident, source, r, p in outlines:
            # Sheds and yards are long by nature: only street rows outside works and rail land are cut.
            cut = split and len(works.query(p.centroid, predicate="intersects")) == 0
            pieces = split_plots(ident, r, p, lines, streets) if cut else [p]
            if source == 0:
                pieces = [open_main_street(q, main_streets, self.stats) for q in pieces]
            if len(pieces) > 1:
                self.stats["outlines_split"] += 1
                self.stats["plots_from_split"] += len(pieces)
            for j, q in enumerate(pieces):
                q = shapely.set_precision(q, 1.0)
                q = max(parts_of(q), key=lambda s: s.area, default=None)
                if q is None or q.area < 2e4:
                    continue
                self.buildings.append(dict(id=ident + (f"#{j}" if len(pieces) > 1 else ""), parent=ident, source=source,
                                           split=len(pieces) > 1, r=r, shape=q))
        self.stats["buildings"] = len(self.buildings)


class MainStreets:
    """Ground-level main streets: their middle line, and the ground their FLOOR width needs."""

    def __init__(self, roads, frame):
        self.lines, self.ground = [], []
        for r, pts in roads:
            if r["c"] in MAIN and at_ground(r) and not r.get("bp") and len(pts) > 1:
                line = LineString(pts)
                if line.intersects(frame):
                    self.lines.append(line)
                    self.ground.append(line.buffer(FLOOR[r["c"]] * 50 + 10, quad_segs=16))
        self.tree = STRtree(self.lines)


def open_main_street(p, main, stats):
    """A mapped house drawn onto the middle of a main street gives way to the street's FLOOR width; its largest part stays.
    The map cannot have both, and a closed main street is the worse fault. Houses that only stand close are not touched."""
    if not len(main.tree.query(p, predicate="dwithin", distance=ON_LINE_CM)):
        return p
    away = [main.ground[i] for i in main.tree.query(p, predicate="dwithin", distance=1000)]
    left = sorted(parts_of(p.difference(shapely.union_all(away))), key=lambda s: -s.area)
    stats["houses_cut_back_from_main_street"] += 1
    stats["m2_cut_from_main_street"] += round((p.area - (left[0].area if left else 0)) / 1e4)
    return left[0] if left else Polygon()


def split_plots(ident, r, p, lines, streets):
    """Cuts a long street outline into plots 4.5-9 m wide, square to its own front. Rule-made, not surveyed."""
    if r.get("c") in NEVER_SPLIT or p.area > 900e4 or p.interiors or (r.get("l") or 0) >= TALL_FLOORS or (r.get("h") or 0) >= TALL_FLOORS * 3.1:
        return [p]
    hull = shapely.oriented_envelope(p)
    if hull.geom_type != "Polygon":
        return [p]
    c = np.asarray(hull.exterior.coords)[:4]
    sides = [(c[i], c[(i + 1) % 4]) for i in range(4)]
    near_ids = streets.query(p.buffer(1000))
    if len(near_ids) == 0:
        return [p]                                     # not on a street
    best = None
    for i, (u, v) in enumerate(sides):
        mid = shapely.Point((u + v) / 2)
        d = min(lines[k].distance(mid) for k in near_ids)
        key = (round(d), i)
        if best is None or key < best[0]:
            best = (key, u, v)
    _, u, v = best
    front = float(np.hypot(*(v - u)))
    depth = hull.area / max(front, 1.0)
    if front <= SPLIT_FRONT_M * 100 or depth > 3000 or p.area < 0.6 * hull.area:
        return [p]                                     # narrow, deep like a hall, or an odd shape
    seed = hashlib.sha256(ident.encode()).digest()
    count = max(2, round(front / 675.0))
    while front / count > 850:
        count += 1
    while front / count < 480:
        count -= 1
    cuts, plot = [0.0], front / count
    room = min(plot - PLOT_MIN_M * 100, PLOT_MAX_M * 100 - plot) / 2
    for k in range(1, count):
        cuts.append(k * plot + (seed[k % 32] / 255 * 2 - 1) * max(0.0, room))
    cuts.append(front)
    along = (v - u) / front
    side = np.array([-along[1], along[0]])
    out = []
    for a, b in zip(cuts, cuts[1:]):
        lo = -1e4 if a == 0 else a
        hi = front + 1e4 if b == front else b
        q = u + along * lo
        w = u + along * hi
        strip = Polygon([q - side * 1e5, w - side * 1e5, w + side * 1e5, q + side * 1e5])
        got = parts_of(p.intersection(strip))
        if not got:
            return [p]
        got.sort(key=lambda s: -s.area)
        if len(got) > 1 and got[1].area > 5e4:
            return [p]                                 # a cut would leave a stray piece: keep it whole
        out.append(got[0])
    return out


# ---- roads --------------------------------------------------------------------------------------
def make_graph(city):
    """Splits ways at shared OSM nodes. Returns edges near the window and the whole-map components."""
    uses = collections.Counter()
    for r, pts in city.roads:
        refs = np.cumsum(r["n"]).tolist()
        r["refs"] = refs
        uses.update(refs)
        uses[refs[0]] += 1
        uses[refs[-1]] += 1
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    length = collections.Counter()
    for r, pts in city.roads:
        a = find(r["refs"][0])
        for b in r["refs"][1:]:
            b = find(b)
            if b != a:
                parent[max(a, b)] = min(a, b)
                a = min(a, b)
    for r, pts in city.roads:
        length[find(r["refs"][0])] += float(np.hypot(*np.diff(pts, axis=0).T).sum())
    main = max(length, key=lambda k: (length[k], -k))
    frame = city.frame
    edges = []
    for r, pts in city.roads:
        if not LineString(pts).intersects(frame):
            continue
        refs = r["refs"]
        start = 0
        for i in range(1, len(refs)):
            if uses[refs[i]] >= 2 or i == len(refs) - 1:
                edges.append(dict(r=r, a=refs[start], b=refs[i], pts=pts[start:i + 1], island=find(refs[0]) != main))
                start = i
    return edges, length, main


def wanted(r):
    """Width in metres from the map's own tags, else from the class. A main street never asks for less than its FLOOR,
    also when the map says one lane or a smaller width."""
    want = r.get("w") or (r["ln"] * 3.2 if r.get("ln") else WIDTH[r["c"]])
    if not r.get("w") and not r.get("ln") and r.get("ow") and r["c"] in ("primary", "secondary", "tertiary"):
        want *= 0.85
    return max(want, FLOOR[r["c"]]) if r["c"] in MAIN else want


def narrow(edges, solid):
    """Sets widths. Every edge that is not a bridge or tunnel, whatever its layer number, is measured in pieces of 48 m or less, each against its own houses;
    neighbouring pieces of equal width are joined again. Buildings are never changed. No piece gets narrower
    than FLOOR: a minor street drawn through a house becomes a covered passage, and any other piece with a
    house inside its floor width is marked tight, so a person or a later rule can settle it."""
    stats, out, work = collections.Counter(), [], []
    for e in edges:
        r = e["r"]
        e["width"], e["passage"], e["tight"] = round(wanted(r) * 100), bool(r.get("bp")), False
        if len(e["pts"]) < 2 or not np.diff(e["pts"], axis=0).any():
            continue
        if not at_ground(r):
            out.append(e)
        else:
            work += [(e, k, *p) for k, p in enumerate(pieces(e))]
    lines = np.array([LineString(p[2]) for p in work])
    gap = np.full(len(work), np.inf)
    if len(solid) and len(work):
        tree = STRtree(solid)
        i, j = tree.query(lines, predicate="dwithin", distance=[p[0]["width"] / 2 + 5 for p in work])
        np.minimum.at(gap, i, shapely.distance(lines[i], tree.geometries[j]))
    last = None
    for (e, k, pts, a, b), d in zip(work, gap):
        f = dict(e, pts=pts, a=a, b=b)
        floor = min(e["width"], round(FLOOR[e["r"]["c"]] * 100))
        if d <= ON_LINE_CM and (e["passage"] or e["r"]["c"] not in MAIN):   # the map draws the line through or against a house
            stats["pieces_through_building"] += not e["passage"]
            f["passage"], f["width"] = True, floor
        elif d * 2 - 10 < floor:
            f["width"], f["tight"] = floor, True
            stats["pieces_tight"] += 1
        elif d * 2 - 10 < e["width"]:
            f["width"] = int(d * 2 - 10)
            stats["pieces_narrowed"] += 1
        if k and all(last[key] == f[key] for key in ("width", "passage", "tight")):
            last["pts"], last["b"] = np.vstack([last["pts"], pts[1:]]), b
        else:
            out.append(f)
            last = f
    return out, stats


def pieces(e):
    pts = e["pts"]
    seg = np.hypot(*np.diff(pts, axis=0).T)
    total = float(seg.sum())
    n = max(1, math.ceil(total / PIECE_CM))
    if n == 1:
        return [(pts, e["a"], e["b"])]
    at = np.concatenate([[0], np.cumsum(seg)])
    out, prev, last = [], e["a"], 0.0
    for k in range(1, n + 1):
        d = total * k / n
        inner = pts[(at > last + 1) & (at < d - 1)]
        p0 = [np.rint(np.interp(last, at, pts[:, i])) for i in (0, 1)]
        p1 = [np.rint(np.interp(d, at, pts[:, i])) for i in (0, 1)] if k < n else pts[-1]
        if k == 1:
            p0 = pts[0]
        node = e["b"] if k == n else ("cut", int(p1[0]), int(p1[1]), e["r"]["i"], e["a"], k)
        out.append((np.vstack([p0, inner, p1]), prev, node))
        prev, last = node, d
    return out


def cut_at_tiles(pts):
    """Splits a polyline at every tile edge. Yields (col, row, points); shared cut points are identical."""
    T = g.TILE_CM
    runs, cur = [], [tuple(int(v) for v in pts[0])]
    for p, q in zip(pts, pts[1:]):
        x0, y0, x1, y1 = (int(v) for v in (*p, *q))
        ts = set()
        for a, b in ((x0, x1), (y0, y1)):
            if a != b:
                lo, hi = min(a, b), max(a, b)
                for k in range(math.floor(lo / T) + 1, math.ceil(hi / T)):
                    ts.add(((k * T - a) / (b - a), k * T, a is x0 and b is x1 and (a, b) == (x0, x1)))
        for t, line_at, _ in sorted(ts):
            x, y = round(x0 + t * (x1 - x0)), round(y0 + t * (y1 - y0))
            # Put the point exactly on the tile edge it belongs to.
            if abs(x - line_at) <= 1 and x0 != x1:
                x = line_at
            if abs(y - line_at) <= 1 and y0 != y1:
                y = line_at
            if (x, y) != cur[-1]:
                cur.append((x, y))
            runs.append(cur)
            cur = [(x, y)]
        if (x1, y1) != cur[-1]:
            cur.append((x1, y1))
            if x1 % T == 0 or y1 % T == 0:             # a vertex exactly on an edge also cuts
                runs.append(cur)
                cur = [(x1, y1)]
    runs.append(cur)
    for run in runs:
        if len(run) < 2:
            continue
        mx, my = (run[0][0] + run[1][0]) / 2, (run[0][1] + run[1][1]) / 2
        yield int(mx // T), int(my // T), run
