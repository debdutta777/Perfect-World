"""Step 10. Checks a pack folder and writes KolkataGeo/reports/verify.json.
verify.py [--pack FOLDER] [--source]   --source also compares with the untouched OSM clip, by its own projection.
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


def compare_source(tiles, report):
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

    def px(lon, lat):
        return ((lon - 88.37) * per_lon - west) / 2, (north - (n_mid + (lat - lat_mid) * per_lat)) / 2

    src = {k: Image.new("L", (W, H)) for k in ("building", "road", "water")}
    draw = {k: ImageDraw.Draw(v) for k, v in src.items()}
    for o in osmium.FileProcessor(str(g.WORK / "clip.osm.pbf")).with_areas():
        if o.is_way() and "highway" in o.tags:
            pts = [px(n.lon, n.lat) for n in o.nodes if n.location.valid()]
            if any(-50 < x < W + 50 and -50 < y < H + 50 for x, y in pts):
                draw["road"].line(pts, fill=255, width=2)
        elif o.is_area() and ("building" in o.tags or o.tags.get("natural") == "water"):
            kind = "building" if "building" in o.tags else "water"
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
    Image.merge("RGB", [src["building"], got["building"], src["road"]]).save(g.PICTURES / "source_against_pack.png")


def main():
    folder = pathlib.Path(sys.argv[sys.argv.index("--pack") + 1]) if "--pack" in sys.argv else g.PACK
    tiles = load(folder)
    report = {"tiles": len(tiles)}
    problems = []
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
    machine = [bool(b["flags"] & pf.B_GOOGLE) for t in tiles.values() for b in t["buildings"]]
    a, b = solid.query(houses, predicate="intersects")
    pairs = [(i, j) for i, j in zip(a, b) if i < j]
    shared = [(houses[i].intersection(houses[j]).area, i, j) for i, j in pairs]
    over = collections.Counter()
    for area, i, j in shared:
        if area > 1e4:
            over[("machine and " if machine[i] or machine[j] else "mapped and ") + ("machine" if machine[i] and machine[j] else "mapped")] += 1
            over["more than half of the smaller one"] += area > 0.5 * min(houses[i].area, houses[j].area)
    report["overlappingHousesOver1m2"] = dict(over)
    if over["machine and mapped"] or over["machine and machine"]:
        problems.append("machine outlines overlap other houses")
    narrow_main = collections.Counter()
    tight = collections.Counter()
    lengths, exits, crossing = collections.Counter(), set(), []
    for key, t in tiles.items():
        for en, bn in t["names"]:
            for text in (en, bn):
                if text:
                    all_names.add(text)
                    if names.blocked(text) and text not in names.WELL_KNOWN:
                        blocked_names.append(text)
        cells = collections.Counter()
        for b in t["buildings"]:
            ident = (b["home"], b["hash"])
            if ident in ids:
                problems.append(f"building ID twice {ident}")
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
                tight[g.tile_name(*key) + " way " + str(e["way"]) + " " + pf.ROAD_CLASSES[e["class"]]] += line.length / 100
            cls = pf.ROAD_CLASSES[e["class"]]
            if cls in shapes.MAIN and (e["width"] < shapes.FLOOR[cls] * 100 or e["flags"] & pf.R_PASSAGE):
                narrow_main[e["way"]] = e["width"]
            counts["island metres"] += line.length / 100 if e["flags"] & pf.R_ISLAND else 0
            if not e["flags"] & (COMMON | pf.R_PASSAGE | pf.R_TIGHT) and e["layer"] == 0:
                street = line.buffer(e["width"] / 2, cap_style="flat")
                for i in solid.query(street, predicate="intersects"):
                    if street.intersection(houses[i]).area > 1000:
                        crossing.append([g.tile_name(*key), e["way"]])
                        break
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
    leaving = {find(e) for e in exits}
    big = max(lengths, key=lengths.get)
    lost = {str(k): round(v) for k, v in lengths.items() if k != big and k not in leaving}
    report["streets"] = {"metres": round(counts["street metres"]), "largestPieceMetres": round(lengths[big]),
                         "piecesLeavingThePack": len(leaving), "cutOffPieces": len(lost), "cutOffMetres": sum(lost.values()),
                         "notJoinedInTheWholeCityMetres": round(counts["island metres"]), "coveredPassagePieces": counts["passage pieces"],
                         "coveredPassageMetres": round(counts["passage metres"]),
                         "tightMetres": round(counts["tight street metres"]), "tight": {k: round(v) for k, v in sorted(tight.items(), key=lambda kv: -kv[1])},
                         "mainStreetsUnderTheirFloorWidth": dict(narrow_main),
                         "note": "A minor street drawn through or within 20 cm of a house is packed as a covered passage; a street with a mapped house inside its least width is marked tight. Both are left out of the next number, so look at them.",
                         "streetsThroughBuildings": len(crossing), "examples": crossing[:10]}
    report["counts"] = {k: round(v) for k, v in counts.items()}
    report["heightRules"] = dict(rules)
    values = sorted(density.values())
    report["density"] = {"buildingsPerRenderTile": {"median": values[len(values) // 2], "p95": values[min(len(values) - 1, int(len(values) * 0.95))], "max": values[-1]},
                         "instancesAt140Each": {"median": values[len(values) // 2] * 140, "p95": values[min(len(values) - 1, int(len(values) * 0.95))] * 140, "max": values[-1] * 140}}
    report["names"] = {"count": len(all_names), "blocked": sorted(set(blocked_names))}
    if "--source" in sys.argv:
        compare_source(tiles, report)
        for k, v in report["agreementWithSource"].items():
            if v["asIs"] < 0.8 or max(v["mirroredEastWest"], v["mirroredNorthSouth"]) > v["asIs"] - 0.2:
                problems.append(f"{k} does not match the source picture")
    if blocked_names:
        problems.append("blocked names")
    if narrow_main:
        problems.append("main streets under their floor width")
    if crossing:
        problems.append("streets through buildings")
    report["problems"] = problems
    text = json.dumps(report, indent=1, ensure_ascii=False)
    print(text)
    if "--out" in sys.argv:
        g.replace_atomic(sys.argv[sys.argv.index("--out") + 1], text + "\n")
    return 1 if problems else 0


sys.exit(main())
