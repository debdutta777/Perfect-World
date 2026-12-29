"""Step 8. Builds tile files from the four released inputs only (release/*.zst). Real geography only.

Usage: pack.py [--tiles first|all|29_15,...] [--out FOLDER] [--lock FILE]
Writes FOLDER/t29_15.pwtile and FOLDER/manifest.json. The lock file keeps building IDs when the map changes.
"""
import collections, hashlib, json, pathlib, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shapely
from shapely import STRtree
from shapely.geometry import LineString, box
import citygeo as g
import packfmt as pf
import shapes

LOCK = g.KOLKATA_GEO / "building_ids.lock.jsonl"
WATER_WIDTH_CM = {"river": 0, "canal": 1200, "stream": 300, "drain": 250, "ditch": 150}


def option(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def load_lock(path):
    lock = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            key, ident = json.loads(line)
            lock[key] = ident
    return lock


def save_lock(path, lock):
    g.replace_atomic(path, "".join(g.dump([k, lock[k]]) + "\n" for k in sorted(lock)))


def hand_heights():
    path = g.HERE / "tall_buildings.json"
    return {b["id"]: b for b in json.loads(path.read_text(encoding="utf-8"))["buildings"]} if path.exists() else {}


def assign_heights(buildings, table, hand):
    """Fills height, floors and rule. The neighbourhood default is the raster median of nearby buildings."""
    centres = []
    values = []
    for b in buildings:
        row = table.get(b["id"])
        b["raster"], b["ceiling"] = (row[1], row[2] >= 9500) if row else (None, False)
        if row and row[1] < 9500:
            centres.append(b["shape"].centroid)
            values.append(row[1])
    near = STRtree(centres)
    for b in buildings:
        r = b["r"]
        b["tall_unknown"] = False
        if b["parent"].removeprefix("osm:") in hand:   # over 100 m a published height beats the map's floor count
            b["height"], b["rule"] = round(hand[b["parent"].removeprefix("osm:")]["height_m"] * 100), 4
        elif r.get("h"):
            b["height"], b["rule"] = round(r["h"] * 100), 0
        elif r.get("l"):
            b["height"], b["rule"] = round(r["l"] * 310), 1
        elif b["raster"] and b["raster"] >= 200:
            # At the raster's 100 m ceiling the value is only a lower bound. It is kept, because a
            # neighbourhood default would turn a tower into a house, and flagged for the hand list.
            b["height"], b["rule"], b["tall_unknown"] = b["raster"], 2, b["ceiling"]
        else:
            around = near.query(b["shape"].centroid, predicate="dwithin", distance=15000)
            small = b["shape"].area < 30e4
            b["height"] = 310 if small else int(statistics.median(values[i] for i in around)) if len(around) >= 5 else 620
            b["rule"] = 3
        b["floors"] = max(1, round(b["height"] / 310))
        b["min"] = round((r.get("mh") or 0) * 100)
        if b["min"] >= b["height"]:
            b["min"] = 0


def ring_points(shape, ox, oy):
    """Outer ring first, then holes; closed without repeating the first point."""
    shape = shapely.orient_polygons(shape)             # outer ring: positive area with y south
    return [[(round(x) - ox, round(y) - oy) for x, y in ring.coords[:-1]] for ring in (shape.exterior, *shape.interiors)]


def main():
    tiles = g.parse_tiles(option("--tiles", "first"))
    out = pathlib.Path(option("--out", str(g.PACK)))
    lock_path = pathlib.Path(option("--lock", str(LOCK)))
    lock = load_lock(lock_path)
    table = {r[0]: r for r in g.read_lines(shapes.HEIGHTS)}
    ground = {tuple(r["t"]): r for r in g.read_lines(shapes.GROUND) if tuple(r["t"]) in set(tiles)}
    hand = hand_heights()
    blocks = collections.defaultdict(list)
    for c, r in tiles:
        blocks[c // 8, r // 8].append((c, r))
    manifest_path = out / "manifest.json"
    inputs = {p.name: g.sha256(p) for p in (shapes.EXTRACT, shapes.GAPS, shapes.HEIGHTS, shapes.GROUND)}
    done, totals = {}, collections.Counter()
    for block in sorted(blocks):
        for name, data, count in build(blocks[block], table, ground, hand, lock):
            g.replace_atomic(out / name, data)
            done[name] = entry(data, count)
            totals.update(count)
        print(block, dict(totals), flush=True)
    save_lock(lock_path, lock)
    write_manifest(manifest_path, inputs, done)


def entry(data, count):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), **count}


def write_manifest(path, inputs, done, **more):
    g.replace_atomic(path, json.dumps({
        "schema": "pw.city_pack/1", "format": pf.VERSION, "revision": g.PACK_REVISION, "licence": "ODbL-1.0",
        "projection": g.PROJ, "gridWestE": g.GRID_WEST_E, "gridNorthN": g.GRID_NORTH_N, "tileMetres": g.TILE_M,
        "columns": g.COLS, "rows": g.ROWS, "inputs": inputs, "tiles": done, **more}, indent=1, sort_keys=True) + "\n")


def build(tiles, table, ground, hand, lock):
    city = shapes.City(tiles, 250)
    assign_heights(city.buildings, table, hand)
    solid = [b["shape"] for b in city.buildings]
    edges, lengths, _ = shapes.make_graph(city)
    edges, road_stats = shapes.narrow(edges, solid)
    print("buildings", dict(city.stats), "roads", dict(road_stats), flush=True)
    T = g.TILE_CM
    parts = {t: collections.defaultdict(list) for t in tiles}
    here = set()                                       # (tile, street end) for the neighbours too

    for b in city.buildings:
        t = g.tile_of(b["shape"].centroid.x, b["shape"].centroid.y)
        if t in parts:
            parts[t]["buildings"].append(b)
    for e in edges:
        r = e["r"]
        pts = e["pts"]
        ends = [key_of(e["a"]), key_of(e["b"])]
        if r.get("ow") == -1:
            pts, ends = pts[::-1], ends[::-1]
        runs = list(shapes.cut_at_tiles(pts))
        for i, (c, w, run) in enumerate(runs):
            a = ends[0] if i == 0 else f"t{run[0][0]},{run[0][1]},{r['i']}"
            z = ends[1] if i == len(runs) - 1 else f"t{run[-1][0]},{run[-1][1]},{r['i']}"
            here |= {(c, w, a), (c, w, z)}
            if (c, w) in parts:
                parts[c, w]["edges"].append((r, e, a, z, run))
    for (c, w), part in parts.items():
        part["edges"] = [(r, e, a, z, [step_in(run[0], a, c, w, here), *run[1:-1], step_in(run[-1], z, c, w, here)]) for r, e, a, z, run in part["edges"]]
    for kind in ("rail", "waterway"):
        for r, s in city.records[kind]:
            for c, w, run in shapes.cut_at_tiles(shapely.get_coordinates(s)):
                if (c, w) in parts:
                    parts[c, w][kind].append((r, run))
    wet = STRtree([p for r, s in city.records["water"] for p in shapes.parts_of(s)])
    for kind in ("water", "land", "closed"):
        for r, s in city.records[kind]:
            for t in tiles:
                frame = box(t[0] * T, t[1] * T, (t[0] + 1) * T, (t[1] + 1) * T)
                if not s.intersects(frame):
                    continue
                for p in shapes.parts_of(shapely.set_precision(s.intersection(frame), 1.0)):
                    if p.area >= 1e4:
                        parts[t][kind].append((r, p))
    for kind in ("place", "point"):
        for r, s in city.records[kind]:
            t = g.tile_of(s.x, s.y)
            if t in parts:
                parts[t]["points"].append((r, int(s.x), int(s.y)))

    for t in tiles:
        yield finish(t, parts[t], ground[t], lock, wet)


def step_in(p, end, c, w, here):
    """A street that stops exactly on a tile edge, with nothing going on in the next tile, ends 1 cm inside its own tile.
    So a point on the edge always means a street that goes on."""
    out = []
    for v, tile, before, after in ((p[0], c, (c - 1, w), (c + 1, w)), (p[1], w, (c, w - 1), (c, w + 1))):
        if v == tile * g.TILE_CM and (*before, end) not in here:
            v += 1
        elif v == (tile + 1) * g.TILE_CM and (*after, end) not in here:
            v -= 1
        out.append(v)
    return tuple(out)


def key_of(ref):
    return f"n{ref}" if isinstance(ref, int) else "c" + ",".join(str(v) for v in ref[1:])


def finish(t, part, ground, lock, wet):
    T = g.TILE_CM
    ox, oy = t[0] * T, t[1] * T
    texts = {("", "")}
    for r, *_ in part["edges"] + part["waterway"] + part["water"] + part["land"] + part["points"]:
        texts.add((r.get("nm", ""), r.get("bn", "")))
    names = sorted(texts)                              # index 0 is always the empty name
    index = {n: i for i, n in enumerate(names)}

    def name(r):
        return index[r.get("nm", ""), r.get("bn", "")]

    buildings = []
    used = set()
    for b in sorted(part["buildings"], key=lambda b: b["id"]):
        ident = lock.get(b["id"])
        if ident is None:
            ident = f"bldg.kolkata.{g.tile_name(*t)}.{g.stable_hash(b['id'])}"
            lock[b["id"]] = ident
        tile, digest = ident.split(".")[2:]
        assert ident not in used, "building ID used twice"
        used.add(ident)
        buildings.append(dict(hash=digest, home=tuple(int(v) for v in tile[1:].split("_")),
                              type=pf.BUILDING_TYPES.index(b["r"].get("c", "unknown")), rule=b["rule"],
                              flags=pf.B_GOOGLE * b["source"] | pf.B_SPLIT * b["split"] | pf.B_TALL_UNKNOWN * b["tall_unknown"],
                              height=b["height"], min=b["min"], floors=b["floors"], rings=ring_points(b["shape"], ox, oy)))

    where = {}
    for r, e, a, z, run in part["edges"]:
        where[a], where[z] = run[0], run[-1]
    keys = sorted(where, key=lambda k: (where[k][1], where[k][0], k))
    at = {k: i for i, k in enumerate(keys)}
    nodes = []
    for k in keys:
        x, y = where[k]
        border = x % T == 0 or y % T == 0
        nodes.append((x - ox, y - oy, int(g.stable_hash(k)[:8], 16) | 1 if border else 0))
    edges = []
    for r, e, a, z, run in part["edges"]:
        flags = (pf.R_ONEWAY * bool(r.get("ow")) | pf.R_BRIDGE * bool(r.get("br")) | pf.R_TUNNEL * bool(r.get("tu"))
                 | pf.R_PRIVATE * bool(r.get("pv")) | pf.R_PASSAGE * e["passage"] | pf.R_ISLAND * e["island"]
                 | pf.R_FOOT * (r["c"] in shapes.FOOT) | pf.R_TIGHT * e["tight"])
        edges.append(dict(way=int(r["i"][1:].split(".")[0]), a=at[a], b=at[z], flags=flags, layer=r.get("ly", 0),
                          width=e["width"], lanes=r.get("ln", 0), name=name(r), inner=[(x - ox, y - oy) for x, y in run[1:-1]],
                          **{"class": pf.ROAD_CLASSES.index(r["c"])}))
    edges.sort(key=lambda e: (e["way"], e["a"], e["b"], e["inner"]))

    def lines(kind, classes):
        out = []
        for r, run in part[kind]:
            covered = kind == "waterway" and len(wet.query(shapely.Point((run[0][0] + run[1][0]) / 2, (run[0][1] + run[1][1]) / 2), predicate="intersects")) > 0
            out.append(dict(flags=pf.L_BRIDGE * bool(r.get("br")) | pf.L_TUNNEL * bool(r.get("tu")) | pf.L_YARD * bool(r.get("yd")) | pf.L_IN_WATER_AREA * covered,
                            layer=r.get("ly", 0), name=name(r), pts=[(x - ox, y - oy) for x, y in run], **{"class": classes.index(r["c"])}))
        return sorted(out, key=lambda e: (e["class"], e["pts"]))

    def areas(kind, table):
        out = [dict(kind=table.index(r.get("c", "closed")), name=name(r) if kind != "closed" else 0, rings=ring_points(p, ox, oy)) for r, p in part[kind]]
        return sorted(out, key=lambda e: (e["kind"], e["rings"]))

    trees = ground["tr"]
    data = pf.encode(dict(
        col=t[0], row=t[1], revision=g.PACK_REVISION, names=names, buildings=buildings, nodes=nodes, edges=edges,
        rails=lines("rail", pf.RAIL_CLASSES), waterways=lines("waterway", pf.WATERWAY_CLASSES),
        water=areas("water", pf.WATER_KINDS), land=sorted(areas("land", pf.LAND_KINDS) + areas("closed", pf.LAND_KINDS), key=lambda e: (e["kind"], e["rings"])),
        points=sorted((pf.POINT_KINDS.index(r["c"]), x - ox, y - oy, name(r)) for r, x, y in part["points"]),
        trees=[tuple(trees[i:i + 3]) for i in range(0, len(trees), 3)], ground=ground["z"], cover=ground["c"]))
    count = dict(buildings=len(buildings), edges=len(edges), water=len(part["water"]), trees=len(trees) // 3)
    return f"{g.tile_name(*t)}.pwtile", data, count


if __name__ == "__main__":
    main()
