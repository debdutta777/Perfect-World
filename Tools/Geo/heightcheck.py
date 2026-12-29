"""Height check (section 4.2): the raster median against every OSM building that has a height or a floor count,
over the whole rectangle. The plan passes it when the median error is under 3.1 m for buildings under 95 m; real mapped
heights and floor counts are judged apart too, because floors x 3.1 m is itself a guess. Towers over 100 m are compared
with the hand list (tall_buildings.json).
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
    tall, low, measured = [], [], 0
    for t in sorted(by_tile):
        for key, median, p90, pixels in heights.tile_rows(*t, by_tile[t], files, tf):
            r = tagged[key]
            measured += 1
            truth = r.get("h") or r["l"] * 3.1
            if truth < 95:
                low.append([key, round(truth, 1), "height" if r.get("h") else "floors", median / 100, p90 / 100])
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
    hand = {b["id"]: b["height_m"] for b in json.loads((g.HERE / "tall_buildings.json").read_text(encoding="utf-8"))["buildings"]}
    rows = [[k, hand[k], h, src, m, p] for k, h, src, m, p in sorted(tall + low) if k in hand]
    out["towers"] = {"columns": ["osm id", "published m", "map m", "map value from", "raster median m", "raster p90 m"], "rows": rows,
                     "checked": len(rows), "rasterSeesATower": sum(r[5] >= 90 for r in rows),
                     "note": "Matched by name and place against a published list, not measured. The raster stops at 100 m."}
    limit = 3.1
    out["passes"] = {"planTestAllTogether": out["all"]["medianAbsoluteError"] < limit,
                     "mappedHeightsOnly": out["height"]["medianAbsoluteError"] < limit,
                     "floorCountsOnly": out["floors"]["medianAbsoluteError"] < limit,
                     "tenTowersOver100mChecked": len(rows) >= 10}
    out["conclusion"] = "The skyline is approximate: buildings over about 16 m mostly read too low."
    out["inputs"] = {"osm_extract.jsonl.zst": g.sha256(shapes.EXTRACT), "heightRasters": [f[0].name for f in files]}
    out["taggedAt95mOrMore"] = {"columns": ["osm id", "map height m", "from", "raster median m", "raster p90 m"], "rows": sorted(tall, key=lambda r: -r[1])}
    g.replace_atomic(g.KOLKATA_GEO / "reports/heightcheck.json", json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "taggedAt95mOrMore"}, indent=1), len(tall), tall[:12])


if __name__ == "__main__":
    main()
