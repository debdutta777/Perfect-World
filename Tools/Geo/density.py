"""Density check (section 4.2): plots and pieces per 256 m render tile in the three cells with the most mapped buildings.
Writes KolkataGeo/reports/density.json."""
import collections, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import citygeo as g
import shapes

CELLS = [(22.48, 88.32), (22.60, 88.37), (22.64, 88.37)]   # south-west corners, 0.04 x 0.05 degrees, from the survey
HALF = g.TILE_CM // 2


def facts(cells, places):
    v = np.array(sorted(cells.get(p, 0) for p in places))
    out = {"median": int(np.median(v)), "p95": int(np.percentile(v, 95)), "max": int(v[-1])}
    return {**out, "instancesAt140": {k: n * 140 for k, n in out.items()}}


def main():
    report = {}
    for lat, lon in CELLS:
        x0, y1 = g.en_to_grid(*g.to_en(lon, lat))
        x1, y0 = g.en_to_grid(*g.to_en(lon + 0.05, min(lat + 0.04, g.NORTH)))
        a, b = g.tile_of(x0, y0), g.tile_of(x1, y1)
        inner = [(c, r) for c in range(a[0] + 1, b[0]) for r in range(a[1] + 1, b[1])]
        city = shapes.City([inner[0], inner[-1]], 60)
        places = [(c * 2 + i, r * 2 + j) for c, r in inner for i in (0, 1) for j in (0, 1)]
        want = set(places)
        plots, mapped, outlines = collections.Counter(), collections.Counter(), set()
        for q in city.buildings:
            c = q["shape"].centroid
            p = int(c.x // HALF), int(c.y // HALF)
            if p in want:
                plots[p] += 1
                if q["parent"] not in outlines:
                    outlines.add(q["parent"])
                    mapped[p] += q["source"] == 0
        report[f"{lat},{lon}"] = {"renderTiles": len(places), "mappedOutlines": facts(mapped, places),
                                  "afterGapFillingAndPlotCuts": facts(plots, places), "facts": dict(city.stats)}
        print(lat, lon, json.dumps(report[f"{lat},{lon}"]), flush=True)
    report["inputs"] = {p.name: g.sha256(p) for p in (shapes.EXTRACT, shapes.GAPS)}
    g.replace_atomic(g.KOLKATA_GEO / "reports/density.json", json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
