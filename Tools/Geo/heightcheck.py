"""Height check (section 4.2): the raster median against every OSM building that has a height or a floor count,
over the whole rectangle. Pass: median error under 3.1 m for buildings under 95 m.
Writes KolkataGeo/reports/heightcheck.json. It checks the source raster, not only the packed tiles."""
import collections, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import pyproj
import citygeo as g
import heights
import shapes


def main():
    tagged, by_tile = {}, collections.defaultdict(list)
    for r in g.read_lines(shapes.EXTRACT):
        if r["k"] != "building" or not (r.get("h") or r.get("l")):
            continue
        shape = max(shapes.parts_of(shapes.decode_area(r["g"])), key=lambda p: p.area, default=None)
        if shape is not None:
            tagged[r["i"]] = r
            by_tile[g.tile_of(shape.centroid.x, shape.centroid.y)].append(dict(id=r["i"], shape=shape))
    files = heights.sources()
    tf = pyproj.Transformer.from_crs(g.PROJ, files[0][2], always_xy=True)
    pairs = {"height": [], "floors": []}
    tall, measured = [], 0
    for t in sorted(by_tile):
        for key, median, p90, pixels in heights.tile_rows(*t, by_tile[t], files, tf):
            r = tagged[key]
            measured += 1
            truth = r.get("h") or r["l"] * 3.1
            if truth >= 95:
                tall.append([key, round(truth, 1), "height" if r.get("h") else "floors", median / 100, p90 / 100])
            else:
                pairs["height" if r.get("h") else "floors"].append((truth, median / 100))

    def facts(v):
        a = np.array(v)
        d = a[:, 1] - a[:, 0]
        return {"compared": len(v), "medianAbsoluteError": round(float(np.median(np.abs(d))), 2),
                "p90AbsoluteError": round(float(np.percentile(np.abs(d), 90)), 2), "medianBias": round(float(np.median(d)), 2)}

    out = {"taggedInMap": len(tagged), "measured": measured, "all": facts(pairs["height"] + pairs["floors"])}
    for k, v in pairs.items():
        out[k] = facts(v)
        for lo, hi in ((0, 8), (8, 16), (16, 40), (40, 95)):
            some = [p for p in v if lo <= p[0] < hi]
            if some:
                out[k][f"{lo}-{hi} m"] = facts(some)
    out["pass"] = out["all"]["medianAbsoluteError"] < 3.1
    out["taggedAt95mOrMore"] = {"columns": ["osm id", "map height m", "from", "raster median m", "raster p90 m"], "rows": sorted(tall, key=lambda r: -r[1])}
    g.replace_atomic(g.KOLKATA_GEO / "reports/heightcheck.json", json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "taggedAt95mOrMore"}, indent=1), len(tall), tall[:12])


if __name__ == "__main__":
    main()
