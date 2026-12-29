"""Step 3, strip. Turns the private clip into the first released input: release/osm_extract.jsonl.zst.

Only the tags listed here survive, names only through names.py. Interiors of defence, port, airside,
power, prison and water-plant ground are blanked: buildings, minor roads, sidings, ponds, moats, drains,
land outlines and points inside are cut away and one unlabelled "closed" outline is kept. Rivers, canals,
main roads and through railways that cross such ground stay, because they are public or seen from outside. Also writes work/dropped_names.txt (private, for review).

Record: {"k": kind, "i": osm id, "g": geometry, ...}. Geometry is integer 1e-7 degrees, delta coded:
a line is [lon, lat, dlon, dlat, ...]; an area is a list of polygons, each a list of rings.
"""
import collections, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import osmium, shapely
from shapely import STRtree
from shapely.geometry import Point, Polygon, MultiPolygon, box
import math
import citygeo as g
import names

MAJOR = {"motorway", "trunk", "primary", "secondary", "tertiary",
         "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"}
MINOR = {"residential", "living_street", "unclassified", "service", "pedestrian", "footway", "path",
         "steps", "track", "cycleway", "road"}
RAIL = {"rail", "tram", "subway", "light_rail", "narrow_gauge", "construction", "disused", "abandoned"}
WATERWAY = {"river", "canal", "stream", "drain", "ditch"}
GREEN = {("leisure", "park"): "park", ("leisure", "garden"): "park", ("leisure", "playground"): "park",
         ("leisure", "pitch"): "pitch", ("leisure", "stadium"): "pitch", ("leisure", "golf_course"): "grass",
         ("landuse", "grass"): "grass", ("landuse", "recreation_ground"): "grass", ("landuse", "meadow"): "grass",
         ("landuse", "village_green"): "grass", ("natural", "grassland"): "grass", ("natural", "scrub"): "scrub",
         ("landuse", "forest"): "wood", ("natural", "wood"): "wood", ("landuse", "farmland"): "farm",
         ("landuse", "orchard"): "farm", ("natural", "wetland"): "wetland", ("natural", "mud"): "mud",
         ("natural", "sand"): "mud", ("landuse", "cemetery"): "cemetery", ("amenity", "grave_yard"): "cemetery",
         ("landuse", "industrial"): "industrial", ("landuse", "railway"): "railway",
         ("landuse", "construction"): "construction", ("landuse", "brownfield"): "construction",
         ("landuse", "commercial"): "commercial", ("landuse", "retail"): "commercial",
         ("landuse", "residential"): "residential", ("amenity", "parking"): "paved", ("place", "square"): "paved"}
PROTECTED = {("amenity", "hospital"): "health", ("amenity", "clinic"): "health", ("amenity", "nursing_home"): "health",
             ("amenity", "doctors"): "health", ("amenity", "social_facility"): "health", ("healthcare", "hospital"): "health",
             ("healthcare", "clinic"): "health", ("healthcare", "hospice"): "health", ("building", "hospital"): "health",
             ("amenity", "school"): "school", ("amenity", "college"): "school", ("amenity", "university"): "school",
             ("amenity", "kindergarten"): "school", ("building", "school"): "school", ("building", "college"): "school",
             ("building", "university"): "school", ("building", "kindergarten"): "school",
             ("amenity", "place_of_worship"): "worship", ("landuse", "religious"): "worship",
             ("building", "temple"): "worship", ("building", "mosque"): "worship", ("building", "church"): "worship",
             ("building", "shrine"): "worship", ("building", "chapel"): "worship", ("building", "cathedral"): "worship",
             ("amenity", "grave_yard"): "grave", ("landuse", "cemetery"): "grave", ("amenity", "crematorium"): "grave",
             ("tourism", "museum"): "museum", ("landuse", "military"): "military"}
BUILDING = {}
for cls, words in {
    "house": "house detached semidetached_house residential terrace bungalow",
    "flats": "apartments dormitory", "hut": "hut shed cabin garage garages static_caravan kiosk toilets",
    "commercial": "commercial retail office supermarket hotel shop", "works": "industrial warehouse factory manufacture storage_tank",
    "civic": "public civic government hospital school college university kindergarten train_station transportation stadium museum fire_station",
    "worship": "temple mosque church shrine chapel cathedral religious", "roof": "roof carport canopy",
    "construction": "construction"}.items():
    for word in words.split():
        BUILDING[word] = cls

DLAT = g.MARGIN_M / 110700
DLON = g.MARGIN_M / (111320 * math.cos(math.radians(22.55)))
BOX = box(g.WEST - DLON, g.SOUTH - DLAT, g.EAST + DLON, g.NORTH + DLAT)


def first(table, tags):
    for (key, value), out in table.items():
        if tags.get(key) == value:
            return out
    return None


def number(text):
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(m|metres?|meters?)?\s*$", text or "")
    return float(m.group(1)) if m else None


def is_closed(t):
    return (t.get("landuse") in ("military", "port", "harbour") or t.get("military") not in (None, "no")
            or t.get("industrial") == "port" or t.get("aeroway") in ("aerodrome",)
            or t.get("power") in ("plant", "substation") or t.get("man_made") in ("water_works", "wastewater_plant")
            or t.get("amenity") == "prison") and t.get("leisure") != "park"


def closed_by_hand():
    """Way numbers of closed ground that the map tags only as works land: closed_ground.json."""
    rows = json.loads((g.HERE / "closed_ground.json").read_text(encoding="utf-8"))["outlines"]
    return {w for row in rows for w in row["ways"]}


def rings(area):
    out = []
    for outer in area.outer_rings():
        shell = [(p.lon, p.lat) for p in outer]
        holes = [[(p.lon, p.lat) for p in inner] for inner in area.inner_rings(outer)]
        out.append(Polygon(shell, holes))
    shape = MultiPolygon(out) if len(out) != 1 else out[0]
    if not BOX.covers(shape):
        shape = shapely.make_valid(shape) if not shape.is_valid else shape
        shape = shape.intersection(BOX)
    return shape


def polys(shape):
    if shape.geom_type == "Polygon":
        return [] if shape.is_empty else [shape]
    return [p for part in getattr(shape, "geoms", []) for p in polys(part)]


def coded(coords, ring=False):
    pts = [(round(x * 1e7), round(y * 1e7)) for x, y in coords]
    if ring:
        pts = pts[:-1]
    out, px, py = [], 0, 0
    for x, y in pts:
        out += [x - px, y - py]
        px, py = x, y
    return out


def coded_area(shape):
    return [[coded(r.coords, True) for r in (p.exterior, *p.interiors)] for p in polys(shape)]


def main():
    out = g.RELEASE / "osm_extract.jsonl.zst"
    clip = str(g.WORK / "clip.osm.pbf")
    closed, listed, found = [], closed_by_hand(), set()
    for o in osmium.FileProcessor(clip).with_areas():
        if not o.is_area():
            continue
        by_hand = o.from_way() and o.orig_id() in listed
        if by_hand:
            found.add(o.orig_id())
        if by_hand or is_closed(o.tags):
            closed.append(shapely.make_valid(rings(o)))
    if found != listed:                                # a newer map may have renumbered them: never release open ground
        sys.exit(f"closed_ground.json: ways not in this map file: {sorted(listed - found)}")
    closed = [p for p in closed if not p.is_empty]
    union = shapely.union_all(closed)
    parts = polys(union)
    tree = STRtree(parts)
    for p in parts:
        shapely.prepare(p)

    def inside(geometry):
        return any(parts[i].intersects(geometry) for i in tree.query(geometry))

    def outside(geometry):
        """The part of a shape that is not on closed ground."""
        hit = [parts[i] for i in tree.query(geometry) if parts[i].intersects(geometry)]
        if not hit:
            return geometry
        if not geometry.is_valid:
            geometry = shapely.make_valid(geometry)
        counts["cut_by_closed_ground"] += 1
        return geometry.difference(shapely.union_all(hit))

    def line_runs(line, blank):
        """Coordinate runs of a line; the parts on closed ground are left out when blank is set."""
        left = outside(line) if blank else line
        return [list(p.coords) for p in getattr(left, "geoms", [left]) if p.geom_type == "LineString" and not p.is_empty]

    counts, dropped, kept = collections.Counter(), collections.Counter(), collections.Counter()

    def name_fields(kind, t):
        en, bn = names.pick(kind, t)
        raw = t.get("name")
        if raw and not en and not bn:
            dropped[(kind, raw)] += 1
        elif en or bn:
            kept[(kind, en, bn)] += 1
        return {**({"nm": en} if en else {}), **({"bn": bn} if bn else {})}

    with g.LinesOut(out) as f:
        def put(kind, ident, geometry, **fields):
            counts[kind] += 1
            f.write({"k": kind, "i": ident, "g": geometry, **{k: v for k, v in fields.items() if v not in (None, "", 0, False)}})

        for i, p in enumerate(parts):
            put("closed", f"c{i}", coded_area(p))
        for o in osmium.FileProcessor(clip).with_areas():
            t = o.tags
            if not t:
                continue
            if o.is_node():
                loc = o.location
                pt = Point(loc.lon, loc.lat)
                if not BOX.contains(pt):
                    continue
                ident, geometry = f"n{o.id}", coded([(loc.lon, loc.lat)])
                cls = first(PROTECTED, t)
                if cls is None and t.get("historic") not in (None, "no"):
                    cls = "monument"
                if cls and not inside(pt):
                    put("protected", ident, geometry, c=cls)
                kind = None
                if t.get("place") in ("suburb", "neighbourhood", "quarter", "village", "town", "locality", "city", "hamlet"):
                    nm = name_fields("area", t)
                    if nm:
                        put("place", ident, geometry, c=t["place"], **nm)
                    continue
                if t.get("highway") == "bus_stop":
                    kind = "bus_stop"
                elif t.get("highway") == "traffic_signals":
                    kind = "signals"
                elif t.get("highway") == "street_lamp":
                    kind = "lamp"
                elif t.get("railway") in ("station", "halt"):
                    kind = "metro_station" if t.get("station") == "subway" or t.get("subway") == "yes" else "station"
                elif t.get("railway") == "tram_stop":
                    kind = "tram_stop"
                elif t.get("railway") == "subway_entrance":
                    kind = "metro_entrance"
                elif t.get("amenity") == "ferry_terminal":
                    kind = "ferry"
                elif t.get("natural") == "tree":
                    kind = "tree"
                if kind and not inside(pt):
                    put("point", ident, geometry, c=kind)
                if re.search(r"\bghat\b", t.get("name:en") or t.get("name") or "", re.I) and not t.get("shop"):
                    nm = name_fields("ghat", t)
                    if nm and not inside(pt):
                        put("place", ident, geometry, c="ghat", **nm)
            elif o.is_way():
                hw, rw, ww = t.get("highway"), t.get("railway"), t.get("waterway")
                if t.get("area") == "yes":
                    continue
                if not (hw in MAJOR or hw in MINOR or rw in RAIL or ww in WATERWAY):
                    continue
                pts = [(n.ref, n.location.lon, n.location.lat) for n in o.nodes if n.location.valid()]
                if len(pts) < 2:
                    continue
                line = shapely.LineString([(p[1], p[2]) for p in pts])
                if not BOX.intersects(line):
                    continue
                bridge = t.get("bridge") not in (None, "no")
                tunnel = t.get("tunnel") not in (None, "no")
                layer = int(t["layer"]) if re.match(r"^-?\d$", t.get("layer") or "") else (1 if bridge else -1 if tunnel and t.get("tunnel") != "building_passage" else 0)
                common = dict(br=bridge, tu=tunnel, ly=layer)
                if hw in MAJOR or hw in MINOR:
                    runs = [pts]
                    if hw in MINOR and inside(line):
                        runs, run = [], []
                        for p in pts:
                            if inside(Point(p[1], p[2])):
                                if len(run) > 1:
                                    runs.append(run)
                                run = []
                            else:
                                run.append(p)
                        if len(run) > 1:
                            runs.append(run)
                    width = number(t.get("width"))
                    lanes = number(t.get("lanes"))
                    for j, run in enumerate(runs):
                        refs, prev = [], 0
                        for p in run:
                            refs.append(p[0] - prev)
                            prev = p[0]
                        put("road", f"w{o.id}" + (f".{j}" if j else ""), coded([(p[1], p[2]) for p in run]), n=refs, c=hw,
                            ow={"yes": 1, "true": 1, "1": 1, "-1": -1}.get(t.get("oneway") or "", 1 if t.get("junction") == "roundabout" or hw == "motorway" else 0),
                            w=width if width and 0.8 <= width <= 60 else None, ln=int(lanes) if lanes and 1 <= lanes <= 12 else None,
                            pv=t.get("access") in ("private", "no"), bp=t.get("tunnel") == "building_passage" or t.get("covered") == "yes",
                            **common, **name_fields("bridge" if bridge else "road", t))
                if rw in RAIL:
                    yard = t.get("service") is not None or rw in ("disused", "abandoned", "construction")
                    for j, run in enumerate(line_runs(line, yard)):
                        put("rail", f"w{o.id}" + (f".{j}" if j else ""), coded(run), c=rw, yd=t.get("service") is not None, **common)
                if ww in WATERWAY:
                    label = name_fields("waterway", t)
                    for j, run in enumerate(line_runs(line, ww not in ("river", "canal"))):
                        put("waterway", f"w{o.id}" + (f".{j}" if j else ""), coded(run), c=ww, **common, **label)
            elif o.is_area():
                ident = ("w" if o.from_way() else "r") + str(o.orig_id())
                try:
                    shape = rings(o)
                except Exception:
                    counts["bad_area"] += 1
                    continue
                if shape.is_empty or is_closed(t) and not t.get("building"):
                    continue
                b = t.get("building")
                cls = first(PROTECTED, t)
                if cls is None and t.get("historic") not in (None, "no"):
                    cls = "monument"
                if cls and not inside(shape.representative_point()):
                    put("protected", ident, coded_area(shape), c=cls)
                if b and b != "no":
                    if inside(shape.representative_point()):
                        counts["building_in_closed_dropped"] += 1
                        continue
                    levels, height, low = number(t.get("building:levels")), number(t.get("height")), number(t.get("min_height"))
                    put("building", ident, coded_area(shape),
                        c=BUILDING.get(b) or ("civic" if cls in ("health", "school") else "worship" if cls == "worship" else None),
                        l=levels if levels and 0 < levels <= 80 else None, h=height if height and 1.5 <= height <= 320 else None,
                        mh=low if low and low > 0 else None)
                    continue
                if t.get("natural") == "water" or t.get("waterway") == "riverbank" or t.get("landuse") in ("reservoir", "basin"):
                    sub = t.get("water") or ("river" if t.get("waterway") == "riverbank" else "")
                    kind = {"river": "river", "canal": "canal", "lake": "lake", "reservoir": "lake", "basin": "lake"}.get(sub, "pond")
                    if kind not in ("river", "canal"):
                        shape = outside(shape)
                        if not polys(shape):
                            continue
                    put("water", ident, coded_area(shape), c=kind, **name_fields("water", t))
                    continue
                shape = outside(shape)
                if not polys(shape):
                    continue
                if t.get("highway") in ("pedestrian", "footway", "service") and t.get("area") == "yes":
                    put("land", ident, coded_area(shape), c="paved")
                    continue
                land = first(GREEN, t)
                if land:
                    put("land", ident, coded_area(shape), c=land, **(name_fields("park", t) if land in ("park", "grass") else {}))
                if t.get("place") in ("suburb", "neighbourhood", "quarter", "village", "town", "locality"):
                    nm = name_fields("area", t)
                    if nm:
                        c = shape.representative_point()
                        put("place", ident, coded([(c.x, c.y)]), c=t["place"], **nm)
    for path, table in (("dropped_names.txt", dropped), ("kept_names.txt", kept)):
        g.replace_atomic(g.WORK / path, "".join(f"{n}\t" + "\t".join(k) + "\n" for k, n in sorted(table.items(), key=lambda kv: (kv[0][0], -kv[1], kv[0]))))
    print(dict(counts), "names kept", len(kept), "dropped", len(dropped))
    print(out.stat().st_size, g.sha256(out))


if __name__ == "__main__":
    main()
