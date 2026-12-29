"""Section 6.3: tests the 14 provisional Gate sites against the released map and writes
Data/Content/city_site/ (its own file, never part of the map pack).

Two separate answers per site:
1. protectedPlaces: the plan's own test. Is any protected place nearer than half the plot diagonal + cordon + 50 m
   to the plan's point? Closed ground (defence, port, airside, power, water plant) counts as protected.
2. atPlan: what a fenced plot on that very point would remove. Section 6.4 lets the site overlay remove the plot and
   close minor roads, so works buildings and minor streets may go. Homes, water, tracks in use and main streets may not.

result: "pass" = stays at the plan's point; "move" = the best spot within 400 m that removes nothing it may not, keeps the
reason the plan gives for the site (canal edge, sidings...) and stays clear of the other towers; "ask" = no such spot.
None of this is proof: the map misses many small temples, mosques, schools and graves, and a building without a
type counts as a home unless it stands on works, rail, trade or building land.
"""
import collections, json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import shapely
from shapely import STRtree, affinity
from shapely.geometry import Point, box
import citygeo as g
import shapes

# last item: what a moved site must stay near, and how near in metres (section 6.3, "Why here"; the distances are ours)
SITES = [
    (1, "canal_works", "Cordoned Canal Works", 22.6082, 88.3692, "F", ("canal", 60)), (2, "river_warehouse", "River Warehouse Gate", 22.5912, 88.3532, "D", ("industrial", 0)),
    (3, "dockyard", "Old Dockyard Gate", 22.5183, 88.3077, "B", ("industrial", 0)), (4, "maidan", "Maidan Gate", 22.5565, 88.3480, "C", ("green", 0)),
    (5, "goods_shed", "Goods Shed Gate", 22.5690, 88.3740, "E", ("rail", 60)), (6, "tram_depot", "Old Tram Yard Gate", 22.5994, 88.3805, "F", ("industrial", 0)),
    (7, "cold_store", "Cold Store Gate", 22.5833, 88.3508, "F", None), (8, "bypass_edge", "Bypass Gate", 22.5444, 88.4023, "E", ("main road", 200)),
    (9, "wetland_edge", "Wetland Gate", 22.5450, 88.4300, "F", ("lake", 40)), (10, "newtown_junction", "New Town Gate", 22.5786, 88.4718, "D", ("main road", 120)),
    (11, "unfinished_block", "Unfinished Block Gate", 22.6125, 88.4637, "E", ("construction", 0)), (12, "pond_edge", "Pond Para Gate", 22.4870, 88.3760, "F", ("lake", 80)),
    (13, "foundry", "Foundry Gate", 22.5231, 88.3190, "E", ("industrial", 0)), (14, "howrah_yard", "Howrah Yard Gate", 22.5896, 88.3335, "E", ("rail", 60))]
NEED = {"F": 118, "E": 133, "D": 162, "C": 188, "B": 222}
PLOT = {"F": (40, 44), "E": (48, 56), "D": (56, 72), "C": (72, 80), "B": (80, 84)}   # section 6.2
REACH_M, STEP_M = 400, 10
NOT_HOMES = {"works", "commercial", "roof", "construction"}
MAY_NOT_GO = ("homes", "main streets", "water", "tracks in use")
COST = {"works": 8, "other non-homes": 8, "minor streets": 8, "sidings": 15}   # one of these weighs as much as so many metres of moving


class Site:
    def __init__(self, site):
        self.number, self.key, self.name, self.lat, self.lon, self.rank, self.near = site
        e, n = (float(v) for v in g.to_en(self.lon, self.lat))
        self.e, self.n = e, n
        self.x, self.y = g.en_to_grid(e, n)
        c, r = g.tile_of(self.x, self.y)
        city = shapes.City([(c - 1, r - 1), (c + 1, r + 1)], 150, split=False)
        land = collections.defaultdict(list)
        for r, s in city.records["land"]:
            land[r["c"]] += shapes.parts_of(s)
        # A place mapped as an outline and drawn as a building of that kind both count.
        guarded = [(r["c"], s) for r, s in city.records["protected"]] + [("closed ground", s) for r, s in city.records["closed"]]
        guarded += [(b["r"]["c"], b["shape"]) for b in city.buildings if b["r"].get("c") == "worship"]
        self.kinds, self.guard = [k for k, s in guarded], STRtree([s for k, s in guarded])
        works = STRtree([p for k in ("industrial", "railway", "construction", "commercial") for p in land[k]])
        groups = collections.defaultdict(list)
        for b in city.buildings:
            kind = b["r"].get("c")
            if kind in NOT_HOMES:
                groups["works" if kind == "works" else "other non-homes"].append(b["shape"])
            elif kind is None and len(works.query(b["shape"].centroid, predicate="intersects")):
                groups["works"].append(b["shape"])
            else:
                groups["homes"].append(b["shape"])      # unknown buildings elsewhere, civic buildings and worship too
        main = []
        for r, pts in city.roads:
            line = shapely.LineString(pts)
            if r["c"] in ("path", "footway", "track") or r.get("tu") or not line.intersects(city.frame):
                continue
            (main if r["c"] in shapes.MAIN else groups["minor streets"]).append(line)
        groups["main streets"] = main
        wet = [(r["c"], p) for r, s in city.records["water"] for p in shapes.parts_of(s)]
        groups["water"] = [p for k, p in wet]
        for r, s in city.records["rail"]:
            if not r.get("tu") and r["c"] not in ("subway", "construction"):
                groups["sidings" if r.get("yd") or r["c"] in ("disused", "abandoned") else "tracks in use"].append(s)
        room = {"homes": 100, "main streets": 600, "water": 0, "tracks in use": 400, "minor streets": 0, "sidings": 200}
        self.groups = {k: (STRtree(v), room.get(k, 0)) for k, v in groups.items() if v}
        lines = [s for r, s in city.records["waterway"] if r["c"] == "canal"]
        self.features = {"canal": [p for k, p in wet if k == "canal"] + lines, "lake": [p for k, p in wet if k in ("lake", "pond")],
                         "rail": groups["sidings"] + groups["tracks in use"], "main road": main,
                         "green": [p for k in ("park", "grass", "pitch") for p in land[k]],
                         "industrial": land["industrial"], "construction": land["construction"]}
        w, d = (v * 100 for v in PLOT[self.rank])
        self.base = box(-w / 2, -d / 2, w / 2, d / 2)
        self.near_tree = STRtree(self.features[self.near[0]]) if self.near else None

    def nearest(self, x, y):
        i = self.guard.query_nearest(Point(x, y), all_matches=False)
        return (float(self.guard.geometries[i[0]].distance(Point(x, y))) / 100, self.kinds[i[0]]) if len(i) else (math.inf, "none")

    def plot(self, x, y, yaw):
        return affinity.translate(affinity.rotate(self.base, yaw, origin=(0, 0)), x, y)

    def removed(self, plot):
        out = {}
        for label, (tree, room) in self.groups.items():
            n = len(tree.query(plot.buffer(room) if room else plot, predicate="intersects"))
            if n:
                out[label] = n
        return out

    def to_feature(self, plot):
        """Metres from the fence to the thing the site is named for; 0 when the plot touches it."""
        if not self.near:
            return None
        i = self.near_tree.query_nearest(plot, all_matches=False)
        return float(self.near_tree.geometries[i[0]].distance(plot)) / 100 if len(i) else math.inf

    def best_yaw(self, x, y):
        """Fewest forbidden things, then the lowest cost."""
        options = []
        for yaw in range(0, 180, 15):
            plot = self.plot(x, y, yaw)
            gone = self.removed(plot)
            options.append((sum(gone.get(k, 0) for k in MAY_NOT_GO), sum(COST.get(k, 0) * v for k, v in gone.items()), yaw, gone, self.to_feature(plot)))
        return min(options, key=lambda o: o[:3])


def clear_of_towers(site, e, n, placed):
    """Fences and cordons of two towers may not meet: NEED holds half the diagonal, the cordon and 50 m."""
    return all(math.hypot(e - p["e"], n - p["n"]) >= NEED[site.rank] - 50 + NEED[p["rank"]] - 50 for p in placed)


def whole(v):
    return None if v is None or math.isinf(v) else round(v)


def test_site(s, placed):
    here, what = s.nearest(s.x, s.y)
    bad, cost, yaw, gone, feature = s.best_yaw(s.x, s.y)
    limit = max(s.near[1], feature) if s.near else None    # the plan's own point is near enough by definition
    row = dict(number=s.number, id=f"gate.kolkata.{s.key}", name=s.name, rank=s.rank, plan=dict(lat=s.lat, lon=s.lon, e=round(s.e), n=round(s.n)),
               protectedPlaces=dict(result="pass" if here >= NEED[s.rank] else "fail", needMetres=NEED[s.rank], nearestMetres=whole(here), kind=what),
               atPlan=dict(removes=gone, notAllowed=[k for k in MAY_NOT_GO if k in gone], yawDegrees=yaw))
    if s.near:
        row["keepsNear"] = dict(what=s.near[0], limitMetres=whole(limit), atPlanMetres=whole(feature))
    if here >= NEED[s.rank] and not bad and clear_of_towers(s, s.e, s.n, placed):
        return {**row, "result": "pass", "e": round(s.e), "n": round(s.n), "yawDegrees": yaw, "movedMetres": 0, "removes": gone}
    steps = range(-REACH_M, REACH_M + 1, STEP_M)
    best = None
    for far, a, b in sorted((math.hypot(a, b), a, b) for a in steps for b in steps if math.hypot(a, b) <= REACH_M):
        if best and far >= best[0]:
            break                                      # nothing further away can score better
        x, y = s.x + a * 100, s.y + b * 100
        e, n = g.grid_to_en(x, y)
        d, kind = s.nearest(x, y)
        if d < NEED[s.rank] or not clear_of_towers(s, e, n, placed):
            continue
        bad, cost, yaw, gone, feature = s.best_yaw(x, y)
        if bad or s.near and feature > limit:
            continue
        if best is None or far + cost < best[0]:
            best = (far + cost, far, e, n, yaw, gone, feature, d, kind)
    if best is None:
        return {**row, "result": "ask", "e": round(s.e), "n": round(s.n), "yawDegrees": row["atPlan"]["yawDegrees"], "movedMetres": 0, "removes": row["atPlan"]["removes"]}
    _, far, e, n, yaw, gone, feature, d, kind = best
    if s.near:
        row["keepsNear"]["metres"] = whole(feature)
    return {**row, "result": "move", "e": round(e), "n": round(n), "yawDegrees": yaw, "movedMetres": round(far), "removes": gone,
            "nearest": dict(metres=whole(d), kind=kind)}


def main():
    rows = []
    for site in sorted(SITES, key=lambda s: ("BCDEF".index(s[5]), s[0])):   # the largest towers choose first
        rows.append(test_site(Site(site), rows))
        print(g.dump(rows[-1]), flush=True)
    rows.sort(key=lambda r: r["number"])
    text = json.dumps({
        "type": "city_site", "id": "city_site.kolkata", "city": "city.kolkata", "status": "provisional",
        "frame": "e and n are metres in the city projection (CityPack.h). yawDegrees turns the plot clockwise from north, seen from above.",
        "warning": "Tested against the map only. A person who knows the city must look at every plot before it is used.",
        "results": "protectedPlaces is the plan's own test at the plan's point. atPlan.removes counts what a plot there would take away; result says whether the plot stays (pass), moves (move) or needs the owner (ask).",
        "sites": rows}, indent=1, ensure_ascii=False) + "\n"
    g.replace_atomic(g.REPO / "Data/Content/city_site/city_site.kolkata.json.draft", text)
    print("protected-place test", collections.Counter(r["protectedPlaces"]["result"] for r in rows), "placement", collections.Counter(r["result"] for r in rows))


if __name__ == "__main__":
    main()
