"""Two things about known places, read from a finished pack only (landmark_points.json is the list):
1. How far the packed map is from published positions -> KolkataGeo/reports/<area>.landmarks.json
2. Where a landmark MODEL replaces map geometry -> KolkataGeo/overlays/landmark_masks.json. The pack itself never changes:
   the bake and the game must leave out what the mask lists and put the model there.

Usage: landmarks.py [river_core]
"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon
import citygeo as g
import packfmt as pf
import verify


def ring(t, r):
    return verify.shift(t, r)


class Pack:
    def __init__(self, folder):
        self.tiles = verify.load(folder)
        self.houses, self.house_of, self.edges, self.points, self.land, self.river = [], [], [], [], [], []
        self.trees, self.rails = [], []
        for key, t in self.tiles.items():
            for b in t["buildings"]:
                self.houses.append(Polygon(ring(t, b["rings"][0]), [ring(t, r) for r in b["rings"][1:]]))
                self.house_of.append((key, b))
            for i, e in enumerate(t["edges"]):
                self.edges.append((key, i, e, t["names"][e["name"]][0], LineString(verify.edge_line(t, e))))
            self.trees += [(key, i, h, Point(ring(t, [(x, y)])[0])) for i, (x, y, h) in enumerate(t["trees"])]
            self.rails += [(key, i, e, LineString(ring(t, e["pts"]))) for i, e in enumerate(t["rails"])]
            for kind, x, y, name in t["points"]:
                self.points.append((pf.POINT_KINDS[kind], t["names"][name][0], Point(ring(t, [(x, y)])[0])))
            for a in t["land"]:
                self.land.append((pf.LAND_KINDS[a["kind"]], t["names"][a["name"]][0], Polygon(ring(t, a["rings"][0]), [ring(t, r) for r in a["rings"][1:]])))
            for a in t["water"]:
                if pf.WATER_KINDS[a["kind"]] == "river":
                    self.river.append(Polygon(ring(t, a["rings"][0]), [ring(t, r) for r in a["rings"][1:]]))
        self.tree = STRtree(self.houses)


def building_id(b):
    return f"bldg.kolkata.{g.tile_name(*b['home'])}.{b['hash']}"


def compare(pack, place):
    e, n = g.to_en(place["lon"], place["lat"])
    at = Point(*g.en_to_grid(e, n))
    row = {k: place[k] for k in ("name", "from", "limit_m")} | {"publishedEN": [round(e), round(n)], "tile": g.tile_name(*g.tile_of(at.x, at.y))}
    kind = place["is"]
    if kind in ("bridge", "street"):
        found = [(line.distance(at), f"way {e_['way']}", line) for _, _, e_, name, line in pack.edges
                 if e_["way"] in place.get("ways", ()) or name and name == place.get("named")]
    elif kind == "point":
        found = [(p.distance(at), k + (" " + name if name else ""), p) for k, name, p in pack.points
                 if k in place["kinds"] and ("named" not in place or name == place["named"])]
    elif kind == "land":
        found = [(p.distance(at), k + (" " + name if name else ""), p) for k, name, p in pack.land if k in place["kinds"]]
    else:
        i = pack.tree.query_nearest(at, all_matches=False)
        found = [(pack.houses[j].distance(at), building_id(pack.house_of[j][1]), pack.houses[j]) for j in i]
    if not found:
        return {**row, "found": None, "ok": False}
    d, what, shape = min(found, key=lambda f: f[:2])
    near = shapely.ops.nearest_points(shape, at)[0]
    pe, pn = g.grid_to_en(near.x, near.y)
    row |= {"found": what, "metresAway": round(d / 100, 1), "packE_N": [round(pe), round(pn)], "ok": bool(d / 100 <= place["limit_m"])}
    if kind == "building":
        w = shapely.oriented_envelope(shape).exterior.coords
        row["outlineMetres"] = sorted((round(math.dist(w[0], w[1]) / 100), round(math.dist(w[1], w[2]) / 100)), reverse=True)
    return row


def mask(pack, m):
    parts = [line for _, _, e, _, line in pack.edges if e["way"] == m["axis_way"]]
    pts = np.array([p for line in parts for p in line.coords])
    far = max(((a, b) for a in pts for b in pts), key=lambda ab: math.dist(*ab))
    west, east = sorted((tuple(float(v) for v in p) for p in far))
    ux, uy = (east[0] - west[0]) / math.dist(west, east), (east[1] - west[1]) / math.dist(west, east)
    long = LineString([(west[0] - ux * 60000, west[1] - uy * 60000), (east[0] + ux * 60000, east[1] + uy * 60000)])
    # The model stands mid-river: the middle of the longest stretch of its axis that is over the river.
    wet = long.intersection(shapely.union_all(pack.river))
    wet = max(getattr(wet, "geoms", [wet]), key=lambda s: s.length)
    c = wet.interpolate(0.5, normalized=True)
    way_mid = ((west[0] + east[0]) / 2, (west[1] + east[1]) / 2)
    half, side = m["length_m"] * 50, m["width_m"] * 50
    corner = lambda a, b: (c.x + ux * a - uy * b, c.y + uy * a + ux * b)
    area = Polygon([corner(-half, -side), corner(half, -side), corner(half, side), corner(-half, side)])
    en = lambda p: [round(v, 2) for v in g.grid_to_en(*p)]
    game = lambda p: [round((g.grid_to_en(*p)[0] - g.ORIGIN_E) * 100), round((g.ORIGIN_N - g.grid_to_en(*p)[1]) * 100)]
    replaced, cut, under = [], [], []
    for key, i, e, name, line in pack.edges:
        if not line.intersects(area):
            continue
        inside = line.intersection(area).length / max(1.0, line.length)
        row = dict(tile=g.tile_name(*key), edge=i, way=e["way"], cls=pf.ROAD_CLASSES[e["class"]], layer=e["layer"], insideShare=round(inside, 2))
        if e["flags"] & pf.R_BRIDGE and e["layer"] > 0:
            (replaced if inside > 0.98 else cut).append(row)
        elif not e["flags"] & pf.R_TUNNEL:
            under.append(row)
    trees = [dict(tile=g.tile_name(*key), tree=i, heightCm=h * 10, gameXY_cm=game((p.x, p.y))) for key, i, h, p in pack.trees if p.within(area)]
    rails = [dict(tile=g.tile_name(*key), rail=i, cls=pf.RAIL_CLASSES[e["class"]], layer=e["layer"], metresInside=round(line.intersection(area).length / 100, 1))
             for key, i, e, line in pack.rails if line.intersects(area) and not e["flags"] & (pf.L_BRIDGE | pf.L_TUNNEL) and pf.RAIL_CLASSES[e["class"]] != "subway"]
    houses = [dict(id=building_id(pack.house_of[i][1]), tile=g.tile_name(*pack.house_of[i][0]), heightCm=pack.house_of[i][1]["height"],
                   metresFromMidRiver=round(float(np.dot(np.array(pack.houses[i].centroid.coords[0]) - (c.x, c.y), (ux, uy))) / 100))
              for i in sorted(pack.tree.query(area, predicate="intersects"))]
    return {
        "id": m["id"], "name": m["name"], "status": "provisional", "modelReady": m["ready"], "farAsset": m["far_asset"], "modelFrom": m["from"],
        "centreEN": en((c.x, c.y)), "centreGameXY_cm": game((c.x, c.y)), "gameYawDegrees": round(math.degrees(math.atan2(uy, ux)), 3),
        "yawNote": "Direction of the model's +X, from the west (Howrah) end to the east end, X east and Y south, clockwise seen from above.",
        "outlineEN": [en(p) for p in area.exterior.coords[:-1]], "endsEN": {"west": en(corner(-half, 0)), "east": en(corner(half, 0))},
        "deckKerbMetresAboveHighWater": {"middle": m["deck_kerb_mid_m"], "ends": m["deck_kerb_end_m"]},
        "fit": {"riverOnAxisMetres": round(wet.length / 100, 1), "mainSpanMetres": m["main_span_m"], "modelLengthMetres": m["length_m"],
                "mappedDeckMetres": round(math.dist(west, east) / 100, 1),
                "middleOfMappedWayFromMidRiverMetres": round(math.dist(way_mid, (c.x, c.y)) / 100, 1)},
        "leaveOut": {"roads": replaced, "trees": trees, "treesNote": "every tree inside the outline: it would stand through the deck. The number is its place in the tile's own list",
                     "note": "bridge road pieces wholly inside the outline: the model's deck replaces drawing and collision; keep them in the street net, with the model's deck height"},
        "trimAtOutline": {"roads": cut, "note": "bridge road pieces that cross the outline: draw only the part outside and join it to the deck end"},
        "keepBelow": {"roads": under, "rails": rails, "note": "ground streets and tracks under the deck stay; check their headroom against the deck height"},
        "housesInOutline": {"houses": houses, "note": "not removed. Compare each height with the deck above it; those at the river bank may be ghat sheds and market roofs"},
        "tiles": sorted({g.tile_name(*g.tile_of(*p)) for p in shapely.get_coordinates(area.segmentize(5000)).tolist()})}


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "river_core"
    pack = Pack(g.PACK / name)
    spec = json.loads((g.HERE / "landmark_points.json").read_text(encoding="utf-8"))
    rows = [compare(pack, p) for p in spec["places"]]
    for r in rows:
        print(g.dump(r))
    g.replace_atomic(g.KOLKATA_GEO / "reports" / f"{name}.landmarks.json", json.dumps({
        "about": "Published position against the nearest matching thing in the pack. A published point is often a middle or an entrance, so tens of metres are normal.", "places": rows}, indent=1) + "\n")
    waiting = [{"name": n, "ways": sorted({e["way"] for _, _, e, nm, _ in pack.edges if nm == n and e["flags"] & pf.R_BRIDGE}),
                "note": "no model yet: the mapped decks stay"} for n in spec["bridgesWithoutModel"]]
    masks = [mask(pack, m) for m in spec["models"]]
    g.replace_atomic(g.KOLKATA_GEO / "overlays" / "landmark_masks.json", json.dumps({
        "about": "Where a landmark model takes the place of map geometry. Positions are worked out from the map (ODbL), so this file belongs to the KolkataGeo database. It is not part of the pack.",
        "frame": "EN: metres in the city projection. Game: X = (E - originE) x 100, Y = (originN - N) x 100, Y south.",
        "packManifestSha256": g.sha256(g.PACK / name / "manifest.json"), "masks": masks, "bridgesWithoutModel": waiting}, indent=1) + "\n")
    print(json.dumps(masks, indent=1))
    return 0 if all(r["ok"] for r in rows) else 1


if __name__ == "__main__":
    import shapely.ops
    sys.exit(main())
