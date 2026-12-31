"""Step 10. Checks a pack folder; every failure is listed under its tile in "failuresByTile".
verify.py [--pack FOLDER] [--source] [--out FILE] [--picture NAME]
--source also compares with the untouched OSM clip, tile by tile, by its own hand-written projection.
"""
import collections, json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import LineString, Polygon
import citygeo as g
import names
import packfmt as pf
import shapes

COMMON = pf.R_BRIDGE | pf.R_TUNNEL


def load(folder):
    out = {}
    for p in sorted(folder.glob("*.pwtile")):
        t = pf.decode(p.read_bytes())
        assert p.name == g.tile_name(t["col"], t["row"]) + ".pwtile"
        out[t["col"], t["row"]] = t
    return out


def shift(t, pts):
    return [(x + t["col"] * g.TILE_CM, y + t["row"] * g.TILE_CM) for x, y in pts]


def edge_line(t, e):
    return shift(t, [t["nodes"][e["a"]][:2], *e["inner"], t["nodes"][e["b"]][:2]])


def free_width(line, width, solid):
    """Least open width in cm along a street: at every metre, the widest stretch across it that no house covers."""
    n = max(1, math.ceil(line.length / 100))
    at = (np.arange(n) + 0.5) * line.length / n
    p = shapely.get_coordinates(shapely.line_interpolate_point(line, at))
    d = shapely.get_coordinates(shapely.line_interpolate_point(line, np.minimum(at + 5, line.length))) - shapely.get_coordinates(
        shapely.line_interpolate_point(line, np.maximum(at - 5, 0)))
    side = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None] * width / 2
    across = shapely.linestrings(np.stack([p - side, p + side], axis=1))
    near = solid.geometries[solid.query(line, predicate="dwithin", distance=width / 2 + 10)]
    if not len(near):
        return width
    free, of = shapely.get_parts(shapely.difference(across, shapely.union_all(near)), return_index=True)
    best = np.zeros(n)
    np.maximum.at(best, of, shapely.length(free))
    return int(best.min())


def compare_source(tiles, report, fail, picture):
    """Draws buildings, streets and water of the raw clip with a plain hand-written formula, and the pack, at 2 m.
    The agreement must be high as they stand and low when either axis is mirrored."""
    import osmium
    from PIL import Image, ImageDraw
    c0, r0 = min(c for c, r in tiles), min(r for c, r in tiles)
    cols, rows = max(c for c, r in tiles) - c0 + 1, max(r for c, r in tiles) - r0 + 1
    W, H = cols * 256, rows * 256
    a = 6378137.0
    f = 1 / 298.257223563
    e2 = f * (2 - f)

    def arc(lat):                                      # meridian distance by numeric integration, no projection library
        phi = np.linspace(math.radians(22.555), math.radians(lat), 201)
        m = a * (1 - e2) / (1 - e2 * np.sin(phi) ** 2) ** 1.5
        return float(((m[1:] + m[:-1]) / 2 * np.diff(phi)).sum())

    west, north = g.GRID_WEST_E + c0 * 512, g.GRID_NORTH_N - r0 * 512
    lat_mid = 22.555 + (north - rows * 256) / 110700
    n_mid = arc(lat_mid)
    per_lat = (arc(lat_mid + 0.01) - n_mid) / 0.01
    s = math.sin(math.radians(lat_mid))
    per_lon = a / math.sqrt(1 - e2 * s * s) * math.cos(math.radians(lat_mid)) * math.pi / 180
    shrink = per_lon * math.tan(math.radians(lat_mid)) * math.pi / 180    # a degree east is shorter further north
    bend = math.radians(1) * math.sin(math.radians(lat_mid)) / 2          # parallels curve north away from the middle

    def px(lon, lat):
        east = lon - 88.37
        return ((east * (per_lon - (lat - lat_mid) * shrink) - west) / 2,
                (north - (n_mid + (lat - lat_mid) * per_lat + east * east * per_lon * bend)) / 2)

    src = {k: Image.new("L", (W, H)) for k in ("building", "road", "water")}
    draw = {k: ImageDraw.Draw(v) for k, v in src.items()}
    for o in osmium.FileProcessor(str(g.WORK / "clip.osm.pbf")).with_areas():
        if o.is_way() and "highway" in o.tags:
            pts = [px(n.lon, n.lat) for n in o.nodes if n.location.valid()]
            if any(-50 < x < W + 50 and -50 < y < H + 50 for x, y in pts):
                draw["road"].line(pts, fill=255, width=2)
        elif o.is_area() and (o.tags.get("building", "no") != "no" or o.tags.get("natural") == "water"):
            kind = "building" if o.tags.get("building", "no") != "no" else "water"
            for ring in o.outer_rings():
                pts = [px(n.lon, n.lat) for n in ring]
                if kind == "water" or any(-50 < x < W + 50 and -50 < y < H + 50 for x, y in pts):
                    draw[kind].polygon(pts, fill=255)
    got = {k: Image.new("L", (W, H)) for k in src}
    draw = {k: ImageDraw.Draw(v) for k, v in got.items()}
    ox, oy = c0 * g.TILE_CM, r0 * g.TILE_CM
    for t in tiles.values():
        def at(pts):
            return [((x - ox) / 200, (y - oy) / 200) for x, y in shift(t, pts)]
        for b in t["buildings"]:
            if not b["flags"] & pf.B_GOOGLE:
                draw["building"].polygon(at(b["rings"][0]), fill=255)
        for w in t["water"]:
            draw["water"].polygon(at(w["rings"][0]), fill=255)
        for e in t["edges"]:
            draw["road"].line([((x - ox) / 200, (y - oy) / 200) for x, y in edge_line(t, e)], fill=255, width=2)
    out = {}
    for k in src:
        A, B = np.asarray(src[k]) > 0, np.asarray(got[k]) > 0
        iou = lambda P, Q: round(float((P & Q).sum() / max(1, (P | Q).sum())), 3)
        out[k] = {"asIs": iou(A, B), "mirroredEastWest": iou(A[:, ::-1], B), "mirroredNorthSouth": iou(A[::-1], B)}
    report["agreementWithSource"] = out
    # Tile by tile, away from closed ground, where the pack is blank on purpose.
    blank = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(blank)
    for t in tiles.values():
        for area in t["land"]:
            if area["kind"] == 0:
                pts = [((x - ox) / 200, (y - oy) / 200) for x, y in shift(t, area["rings"][0])]
                draw.polygon(pts, fill=255)
                draw.line(pts + pts[:1], fill=255, width=9)
    open_ground = np.asarray(blank) == 0
    low = {}
    for c, r in tiles:
        cut = np.s_[(r - r0) * 256:(r - r0 + 1) * 256, (c - c0) * 256:(c - c0 + 1) * 256]
        for k, least in (("building", 0.8), ("road", 0.75), ("water", 0.9)):
            A, B = ((np.asarray(v[k])[cut] > 0) & open_ground[cut] for v in (src, got))
            if (A | B).sum() < 400:                    # under 1,600 m2 of it: too little to judge
                continue
            v = float((A & B).sum() / (A | B).sum())
            low.setdefault(k, []).append((round(v, 3), g.tile_name(c, r)))
            if v < least:
                fail(g.tile_name(c, r), f"{k} agrees only {v:.2f} with the source map")
    report["agreementByTile"] = {k: {"tiles": len(v), "median": sorted(v)[len(v) // 2][0], "lowest": sorted(v)[:5]} for k, v in low.items()}
    Image.merge("RGB", [src["building"], got["building"], src["road"]]).save(g.PICTURES / picture)


def main():
    folder = pathlib.Path(sys.argv[sys.argv.index("--pack") + 1]) if "--pack" in sys.argv else g.PACK
    tiles = load(folder)
    report = {"tiles": len(tiles)}
    problems = []
    failures, seen = collections.defaultdict(list), collections.defaultdict(collections.Counter)   # faults, and facts worth a look

    def fail(tile, what):
        failures[tile].append(what)
    counts, rules, blocked_names, all_names = collections.Counter(), collections.Counter(), [], set()
    ids = set()
    density = {}
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    # All buildings together, so a street is also tested against houses that belong to the next tile.
    houses = [Polygon(shift(t, b["rings"][0]), [shift(t, r) for r in b["rings"][1:]]) for t in tiles.values() for b in t["buildings"]]
    solid = STRtree(houses)
    home = [g.tile_name(*k) for k, t in tiles.items() for b in t["buildings"]]
    machine = [bool(b["flags"] & pf.B_GOOGLE) for t in tiles.values() for b in t["buildings"]]
    a, b = solid.query(houses, predicate="intersects")
    pairs = [(i, j) for i, j in zip(a, b) if i < j]
    shared = [(houses[i].intersection(houses[j]).area, i, j) for i, j in pairs]
    over = collections.Counter()
    for area, i, j in shared:
        if area > 1e4:
            over[("machine and " if machine[i] or machine[j] else "mapped and ") + ("machine" if machine[i] and machine[j] else "mapped")] += 1
            half = area > 0.5 * min(houses[i].area, houses[j].area)
            over["more than half of the smaller one"] += half
            if machine[i] or machine[j]:
                fail(home[i], "a machine outline overlaps another house")
            elif half:
                seen[home[i]]["mapped houses that lie on each other by half or more"] += 1
    report["overlappingHousesOver1m2"] = dict(over)
    if over["machine and mapped"] or over["machine and machine"]:
        problems.append("machine outlines overlap other houses")
    narrow_main = collections.Counter()
    tight_lines = []
    tight = collections.Counter()
    lengths, exits, crossing = collections.Counter(), set(), []
    for key, t in tiles.items():
        for en, bn in t["names"]:
            for text in (en, bn):
                if text:
                    all_names.add(text)
                    if names.blocked(text) and text not in names.WELL_KNOWN:
                        fail(g.tile_name(*key), "blocked name")
                        blocked_names.append(text)
        cells = collections.Counter()
        for b in t["buildings"]:
            ident = (b["home"], b["hash"])
            if ident in ids:
                problems.append(f"building ID twice {ident}")
                fail(g.tile_name(*key), f"building ID twice {ident}")
            ids.add(ident)
            rules[pf.HEIGHT_RULES[b["rule"]]] += 1
            counts["machine outlines"] += bool(b["flags"] & pf.B_GOOGLE)
            counts["split plots"] += bool(b["flags"] & pf.B_SPLIT)
            counts["tall unknown"] += bool(b["flags"] & pf.B_TALL_UNKNOWN)
            c = Polygon(b["rings"][0]).centroid
            cells[min(1, max(0, int(c.x // 25600))), min(1, max(0, int(c.y // 25600)))] += 1
        for i in range(2):
            for j in range(2):
                density[f"{g.tile_name(*key)}/{i}{j}"] = cells[i, j]
        for k in ("buildings", "edges", "rails", "water", "trees"):
            counts[k] += len(t[k])

        def node(i):
            x, y, border = t["nodes"][i]
            return ("b", border, x + t["col"] * g.TILE_CM, y + t["row"] * g.TILE_CM) if border else (key, i)

        for e in t["edges"]:
            pts = edge_line(t, e)
            line = LineString(pts)
            a, b = find(node(e["a"])), find(node(e["b"]))
            if a != b:
                parent[a] = b
            counts["street metres"] += line.length / 100
            counts["passage pieces"] += bool(e["flags"] & pf.R_PASSAGE)
            if e["flags"] & pf.R_PASSAGE:
                counts["passage metres"] += line.length / 100
            elif not e["flags"] & pf.R_FOOT and e["width"] < 200:
                counts["vehicle street metres under 2 m wide"] += line.length / 100
                counts["vehicle street metres under 1 m wide"] += line.length / 100 * (e["width"] < 100)
            if e["flags"] & pf.R_TIGHT:
                counts["tight street metres"] += line.length / 100
                tight_lines.append((g.tile_name(*key), e["way"], pf.ROAD_CLASSES[e["class"]], e["width"], line))
                tight[g.tile_name(*key) + " way " + str(e["way"]) + " " + pf.ROAD_CLASSES[e["class"]]] += line.length / 100
            cls = pf.ROAD_CLASSES[e["class"]]
            if cls in shapes.MAIN and (e["width"] < shapes.FLOOR[cls] * 100 or e["flags"] & pf.R_PASSAGE):
                narrow_main[e["way"]] = e["width"]
                fail(g.tile_name(*key), f"main street way {e['way']} is under its floor width")
            counts["island metres"] += line.length / 100 if e["flags"] & pf.R_ISLAND else 0
            if not (e["flags"] & (COMMON | pf.R_PASSAGE | pf.R_TIGHT)):
                street = line.buffer(e["width"] / 2, cap_style="flat")
                for i in solid.query(street, predicate="intersects"):
                    if street.intersection(houses[i]).area > 1000:
                        crossing.append([g.tile_name(*key), e["way"]])
                        fail(g.tile_name(*key), f"street way {e['way']} runs through a house")
                        break
            elif e["flags"] & pf.R_BRIDGE and cls in shapes.MAIN:
                under = solid.query(line.buffer(e["width"] / 2, cap_style="flat"), predicate="intersects")
                seen[g.tile_name(*key)]["houses under or beside a main bridge deck"] += len(under)
        for x, y, border in t["nodes"]:
            if border:
                place = (x + t["col"] * g.TILE_CM, y + t["row"] * g.TILE_CM)
                other = [k for k in ((key[0] + (x == g.TILE_CM) - (x == 0), key[1]), (key[0], key[1] + (y == g.TILE_CM) - (y == 0))) if k != key]
                if any(k not in tiles for k in other):
                    exits.add(("b", border, *place))
    for key, t in tiles.items():
        for e in t["edges"]:
            i = e["a"]
            x, y, border = t["nodes"][i]
            root = find(("b", border, x + t["col"] * g.TILE_CM, y + t["row"] * g.TILE_CM) if border else (key, i))
            lengths[root] += LineString(edge_line(t, e)).length / 100
    # Every street end on a tile edge must be there, with the same key, in the neighbour tile. Ground samples too.
    ends = {key: {(x, y, border) for x, y, border in t["nodes"] if border} for key, t in tiles.items()}
    for (c, r), t in tiles.items():
        for other, axis, mine, theirs in (((c + 1, r), 0, g.TILE_CM, 0), ((c, r + 1), 1, g.TILE_CM, 0)):
            if other not in tiles:
                continue
            A = {(n[1 - axis], n[2]) for n in ends[c, r] if n[axis] == mine}
            B = {(n[1 - axis], n[2]) for n in ends[other] if n[axis] == theirs}
            counts["street ends joined at tile edges"] += len(A & B)
            if A != B:
                fail(g.tile_name(c, r), f"{len(A ^ B)} street ends do not match {g.tile_name(*other)}")
            P, Q = np.array(t["ground"]).reshape(33, 33), np.array(tiles[other]["ground"]).reshape(33, 33)
            if not (np.array_equal(P[:, -1], Q[:, 0]) if axis == 0 else np.array_equal(P[-1], Q[0])):
                fail(g.tile_name(c, r), f"ground does not match {g.tile_name(*other)}")
    leaving = {find(e) for e in exits}
    big = max(lengths, key=lengths.get)
    lost = {str(k): round(v) for k, v in lengths.items() if k != big and k not in leaving}
    for key, t in tiles.items():
        blank = [Polygon(a["rings"][0], a["rings"][1:]).buffer(-100) for a in t["land"] if a["kind"] == 0]
        if blank and t["trees"]:
            inside = len(STRtree(blank).query(shapely.points([p[:2] for p in t["trees"]]), predicate="intersects")[0])
            if inside:
                fail(g.tile_name(*key), f"{inside} real tree positions on closed ground")
    # Trees may not stand in a carriageway or on a track. Bridges are left out: a tree may stand under one.
    trunks = [(g.tile_name(*key), shapely.Point(shift(t, [p[:2]])[0])) for key, t in tiles.items() for p in t["trees"]]
    if trunks:
        roads_, half = [], []
        for t in tiles.values():
            for e in t["edges"]:
                if not e["flags"] & COMMON:
                    roads_.append(LineString(edge_line(t, e)))
                    half.append(e["width"] / 2)
            for e in t["rails"]:
                if not e["flags"] & (pf.L_BRIDGE | pf.L_TUNNEL) and pf.RAIL_CLASSES[e["class"]] != "subway":
                    roads_.append(LineString(shift(t, e["pts"])))
                    half.append(150.0)
        hit = set(STRtree([p for _, p in trunks]).query(np.array(roads_), predicate="dwithin", distance=np.array(half))[1].tolist())
        report["treesInCarriagewayOrOnTrack"] = len(hit)
        for i in hit:
            fail(trunks[i][0], "a tree stands in a carriageway or on a track")
    tight_rows = [(tile, way, cls, width, round(line.length / 100, 1), free_width(line, width, solid)) for tile, way, cls, width, line in tight_lines]
    for tile, way, cls, width, metres, free in tight_rows:
        if cls in shapes.MAIN and free < 120:
            fail(tile, f"main street way {way} has only {free} cm free between houses")
    # Why is a street not joined to the rest? Either the whole source map has it as an island, or something is wrong.
    shut = STRtree([Polygon(shift(t, a["rings"][0])) for t in tiles.values() for a in t["land"] if a["kind"] == 0])
    alone, near_shut = collections.defaultdict(lambda: True), set()
    place = {}
    for key, t in tiles.items():
        for e in t["edges"]:
            x, y, border = t["nodes"][e["a"]]
            root = find(("b", border, x + t["col"] * g.TILE_CM, y + t["row"] * g.TILE_CM) if border else (key, e["a"]))
            if str(root) in lost:
                alone[root] &= bool(e["flags"] & pf.R_ISLAND)
                place.setdefault(root, (g.tile_name(*key), e["way"]))
                if len(shut.query(LineString(edge_line(t, e)), predicate="dwithin", distance=2500)):
                    near_shut.add(root)
    exceptions, unexplained = collections.Counter(), 0
    for root, (tile, way) in place.items():
        if not alone[root]:
            unexplained += 1
            fail(tile, f"street piece at way {way} is cut off, but is joined in the source map")
        else:
            why = "island next to closed ground: its link was blanked" if root in near_shut else "island in the source map itself"
            exceptions[why] += 1
            exceptions[why + ", metres"] += lost[str(root)]
            seen[tile]["street metres not joined to the city"] += lost[str(root)]
    report["streets"] = {"metres": round(counts["street metres"]), "largestPieceMetres": round(lengths[big]),
                         "piecesLeavingThePack": len(leaving), "cutOffPieces": len(lost), "cutOffMetres": sum(lost.values()),
                         "cutOffExplained": dict(exceptions), "cutOffUnexplained": unexplained,
                         "notJoinedInTheWholeCityMetres": round(counts["island metres"]), "coveredPassagePieces": counts["passage pieces"],
                         "coveredPassageMetres": round(counts["passage metres"]),
                         "tightMetres": round(counts["tight street metres"]), "tight": {k: round(v) for k, v in sorted(tight.items(), key=lambda kv: -kv[1])[:60]},
                         "tightEntries": len(tight), "tightEntriesNotShownHere": max(0, len(tight) - 60),
                         "tightFreeWidth": {"note": "Widest open stretch across the packed width, measured every metre; the least value of each piece. The full list is the .tight.csv file next to this report.",
                                            "pieces": len(tight_rows), "mainStreetPieces": sum(r[2] in shapes.MAIN for r in tight_rows),
                                            "mainStreetLeastFreeCm": min((r[5] for r in tight_rows if r[2] in shapes.MAIN), default=None),
                                            "mainStreetPiecesUnder120Cm": sum(r[2] in shapes.MAIN and r[5] < 120 for r in tight_rows),
                                            "minorPiecesUnder60Cm": sum(r[2] not in shapes.MAIN and r[5] < 60 for r in tight_rows),
                                            "minorPiecesUnder60CmMetres": round(sum(r[4] for r in tight_rows if r[2] not in shapes.MAIN and r[5] < 60))},
                         "mainStreetsUnderTheirFloorWidth": dict(narrow_main),
                         "note": "A minor street drawn through or within 20 cm of a house is packed as a covered passage; a street with a mapped house inside its least width is marked tight. Both are left out of the next number, so look at them. Every other street that is not a bridge or tunnel is tested, whatever its map layer.",
                         "streetsThroughBuildings": len(crossing), "examples": crossing[:10]}
    report["counts"] = {k: round(v) for k, v in counts.items()}
    report["heightRules"] = dict(rules)
    values = sorted(density.values())
    report["density"] = {"buildingsPerRenderTile": {"median": values[len(values) // 2], "p95": values[min(len(values) - 1, int(len(values) * 0.95))], "max": values[-1]},
                         "instancesAt140Each": {"median": values[len(values) // 2] * 140, "p95": values[min(len(values) - 1, int(len(values) * 0.95))] * 140, "max": values[-1] * 140}}
    report["names"] = {"count": len(all_names), "blocked": sorted(set(blocked_names))}
    if "--source" in sys.argv:
        compare_source(tiles, report, fail, sys.argv[sys.argv.index("--picture") + 1] if "--picture" in sys.argv else "source_against_pack.png")
        for k, v in report["agreementWithSource"].items():
            if v["asIs"] < 0.8 or max(v["mirroredEastWest"], v["mirroredNorthSouth"]) > v["asIs"] - 0.2:
                problems.append(f"{k} does not match the source picture")
    if blocked_names:
        problems.append("blocked names")
    if narrow_main:
        problems.append("main streets under their floor width")
    if crossing:
        problems.append("streets through buildings")
    for tile in set(home):
        seen[tile] += collections.Counter()
    for name_, metres in tight.items():
        seen[name_.split()[0]]["tight street metres"] += round(metres)
    if unexplained:
        problems.append("streets cut off without a reason")
    if failures and not problems:
        problems.append("see failuresByTile")
    report["failuresByTile"] = {k: dict(collections.Counter(v)) for k, v in sorted(failures.items())}
    report["tilesWithoutFailure"] = len(tiles) - len(failures)
    report["worthALookByTile"] = {k: dict(v) for k, v in sorted(seen.items()) if v}
    report["problems"] = problems
    text = json.dumps(report, indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in report.items() if k != "worthALookByTile"}, indent=1, ensure_ascii=False))
    if "--out" in sys.argv:
        out = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
        g.replace_atomic(out, text + "\n")
        g.replace_atomic(out.with_name(out.name.replace("verify.json", "tight.csv")), "tile,way,class,width_cm,metres,least_free_cm\n" + "".join(
            ",".join(map(str, r)) + "\n" for r in sorted(tight_rows, key=lambda r: (r[2] not in shapes.MAIN, r[5], r[0], r[1], r[4]))))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
