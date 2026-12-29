"""Section 6.3: tests the 14 provisional Gate sites against the released map and writes
Data/Content/city_site/ (its own file, never part of the map pack).

pass: the plan's point stands. move: a plot was found within 400 m. drop: none was found.
The test uses the plan's distances. Closed ground (defence, port, airside, power, water plant) counts as protected.
A pass is not proof: the map misses many small temples, mosques, schools and graves.
"""
import collections, json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import shapely
from shapely import STRtree, affinity
from shapely.geometry import Point, box
import citygeo as g
import shapes

SITES = [
    (1, "canal_works", "Cordoned Canal Works", 22.6082, 88.3692, "F"), (2, "river_warehouse", "River Warehouse Gate", 22.5912, 88.3532, "D"),
    (3, "dockyard", "Old Dockyard Gate", 22.5183, 88.3077, "B"), (4, "maidan", "Maidan Gate", 22.5565, 88.3480, "C"),
    (5, "goods_shed", "Goods Shed Gate", 22.5690, 88.3740, "E"), (6, "tram_depot", "Old Tram Yard Gate", 22.5994, 88.3805, "F"),
    (7, "cold_store", "Cold Store Gate", 22.5833, 88.3508, "F"), (8, "bypass_edge", "Bypass Gate", 22.5444, 88.4023, "E"),
    (9, "wetland_edge", "Wetland Gate", 22.5450, 88.4300, "F"), (10, "newtown_junction", "New Town Gate", 22.5786, 88.4718, "D"),
    (11, "unfinished_block", "Unfinished Block Gate", 22.6125, 88.4637, "E"), (12, "pond_edge", "Pond Para Gate", 22.4870, 88.3760, "F"),
    (13, "foundry", "Foundry Gate", 22.5231, 88.3190, "E"), (14, "howrah_yard", "Howrah Yard Gate", 22.5896, 88.3335, "E")]
NEED = {"F": 118, "E": 133, "D": 162, "C": 188, "B": 222}
PLOT = {"F": (40, 44), "E": (48, 56), "D": (56, 72), "C": (72, 80), "B": (80, 84)}   # section 6.2
REACH_M, STEP_M = 400, 10


def test_site(site):
    number, key, name, lat, lon, rank = site
    e, n = (float(v) for v in g.to_en(lon, lat))
    x, y = g.en_to_grid(e, n)
    c, r = g.tile_of(x, y)
    tiles = [(c - 1, r - 1), (c + 1, r + 1)]
    city = shapes.City(tiles, 150, split=False)
    # A place mapped as an outline and drawn as a building of that kind both count.
    guarded = [(r["c"], s) for r, s in city.records["protected"]] + [("closed ground", s) for r, s in city.records["closed"]]
    guarded += [(b["r"]["c"], b["shape"]) for b in city.buildings if b["r"].get("c") in ("worship",)]
    kinds = [k for k, s in guarded]
    guard = STRtree([s for k, s in guarded])
    roads = STRtree([s for s in (shapely.LineString(p) for r, p in city.roads if r["c"] not in ("path", "footway", "track")) if s.intersects(city.frame)])
    solid = STRtree([b["shape"] for b in city.buildings])
    wet = STRtree([p for r, s in city.records["water"] for p in shapes.parts_of(s)])
    rail = STRtree([s for r, s in city.records["rail"] if not r.get("tu") and r["c"] not in ("subway", "construction")])
    w, d = (v * 100 for v in PLOT[rank])
    base = box(-w / 2, -d / 2, w / 2, d / 2)

    def nearest(px, py):
        i = guard.query_nearest(Point(px, py), all_matches=False)
        return (float(guard.geometries[i[0]].distance(Point(px, py))) / 100, kinds[i[0]]) if len(i) else (math.inf, "none")

    def clashes(px, py, yaw):
        plot = affinity.translate(affinity.rotate(base, yaw, origin=(0, 0)), px, py)
        hit = {}
        for label, tree, room in (("buildings", solid, 100), ("streets", roads, 300), ("water", wet, 0), ("tracks", rail, 400)):
            count = len(tree.query(plot.buffer(room), predicate="intersects"))
            if count:
                hit[label] = count
        return hit

    here, what = nearest(x, y)
    around = len(solid.query(Point(x, y), predicate="dwithin", distance=NEED[rank] * 100))
    best_here = min(((clashes(x, y, yaw), yaw) for yaw in range(0, 180, 15)), key=lambda c: (len(c[0]), sum(c[0].values()), c[1]))
    row = dict(number=number, id=f"gate.kolkata.{key}", name=name, rank=rank, plan=dict(lat=lat, lon=lon, e=round(e), n=round(n)),
               needMetres=NEED[rank], nearestAtPlan=dict(metres=None if math.isinf(here) else round(here), kind=what),
               buildingsInCircle=around, clashAtPlan=best_here[0])
    if here >= NEED[rank] and not best_here[0]:
        return {**row, "result": "pass", "e": round(e), "n": round(n), "yawDegrees": best_here[1], "movedMetres": 0}
    steps = range(-REACH_M, REACH_M + 1, STEP_M)
    spots = sorted((math.hypot(a, b), a, b) for a in steps for b in steps if math.hypot(a, b) <= REACH_M)
    for far, a, b in spots:
        px, py = x + a * 100, y + b * 100
        d_here, what = nearest(px, py)
        if d_here < NEED[rank]:
            continue
        for yaw in range(0, 180, 15):
            if not clashes(px, py, yaw):
                ee, nn = g.grid_to_en(px, py)
                return {**row, "result": "move", "e": round(ee), "n": round(nn), "yawDegrees": yaw, "movedMetres": round(far),
                        "nearest": dict(metres=None if math.isinf(d_here) else round(d_here), kind=what)}
    return {**row, "result": "drop", "e": round(e), "n": round(n), "yawDegrees": 0, "movedMetres": 0}


def main():
    rows = []
    for site in SITES:
        rows.append(test_site(site))
        print(g.dump(rows[-1]), flush=True)
    text = json.dumps({
        "type": "city_site", "id": "city_site.kolkata", "city": "city.kolkata", "status": "provisional",
        "frame": "e and n are metres in the city projection (CityPack.h). yawDegrees turns the plot clockwise from north, seen from above.",
        "warning": "Tested against the map only. A person who knows the city must look at every plot before it is used.",
        "sites": rows}, indent=1, ensure_ascii=False) + "\n"
    g.replace_atomic(g.REPO / "Data/Content/city_site/city_site.kolkata.json.draft", text)
    print(collections.Counter(r["result"] for r in rows))


if __name__ == "__main__":
    main()
