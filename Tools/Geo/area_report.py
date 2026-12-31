"""Density, size and the worst tiles for the renderer, read from a finished pack.
Writes KolkataGeo/reports/<area>.density.json and <area>.tiles.csv (one line per 512 m tile).

Usage: area_report.py [river_core]
Per 256 m render tile (four per file):
  houses      houses whose middle lies in it; x140 is the plan's own flat guess for detail pieces
  wallPanels  3 m wide, one floor high pieces of wall that do NOT stand against another house (0.4 m probe). This follows
              the real outlines, so it is the better guide. Roofs, signs, balconies and street things come on top.
"""
import collections, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import shapely
from shapely import STRtree
import citygeo as g
import packfmt as pf
import verify

HALF = g.TILE_CM // 2
PANEL_CM, PROBE_CM = 300, 40
CAP = 20000                                            # section 5.2: detailed pieces per render tile


def spread(values):
    v = np.array(sorted(values))
    return {"median": int(np.median(v)), "p95": int(np.percentile(v, 95)), "max": int(v[-1]), "sum": int(v.sum())}


def odd_heights(tiles, folder):
    """Buildings whose mapped height or floor count is more than three times off the height raster, either way: for a person."""
    import pack, shapes
    lock = {v: k for k, v in pack.load_lock(folder / "building_ids.lock.jsonl").items()}
    table = {r[0]: r[1] for r in g.read_lines(shapes.HEIGHTS)}
    out = []
    for key, t in tiles.items():
        for b in t["buildings"]:
            ident = f"bldg.kolkata.{g.tile_name(*b['home'])}.{b['hash']}"
            raster = table.get(lock[ident])
            if b["rule"] in (0, 1) and raster and max(b["height"], raster) > 3 * min(b["height"], raster):
                out.append({"tile": g.tile_name(*key), "id": ident, "source": lock[ident], "packedCm": b["height"], "rasterCm": raster,
                            "m2": round(shapely.Polygon(b["rings"][0]).area / 1e4)})
    return sorted(out, key=lambda r: (-max(r["packedCm"] / r["rasterCm"], r["rasterCm"] / r["packedCm"]), r["id"]))


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "river_core"
    folder = g.PACK / name
    tiles = verify.load(folder)
    rows = {(c * 2 + i, r * 2 + j): collections.Counter() for c, r in tiles for i in (0, 1) for j in (0, 1)}
    houses, owner, probes, panels, from_house = [], [], [], [], []
    for key, t in tiles.items():
        for b in t["buildings"]:
            rings = [np.array(verify.shift(t, r), float) for r in b["rings"]]
            p = shapely.Polygon(rings[0], rings[1:])
            c = p.centroid
            cell = min(key[0] * 2 + 1, max(key[0] * 2, int(c.x // HALF))), min(key[1] * 2 + 1, max(key[1] * 2, int(c.y // HALF)))
            floors = max(1, b["floors"] - round(b["min"] / 310))
            for q in rings:                            # the outside goes one way round and holes the other: outward is always the same side
                d = np.roll(q, -1, axis=0) - q
                size = np.hypot(*d.T)
                keep = size > 1
                q, d, size = q[keep], d[keep], size[keep]
                out = np.column_stack([d[:, 1], -d[:, 0]]) / size[:, None]
                probes.append(q + d / 2 + out * PROBE_CM)
                panels.append(np.maximum(1, np.rint(size / PANEL_CM)) * floors * (size >= 60))
                from_house.append(np.full(len(q), len(houses)))
            rows[cell]["houses"] += 1
            rows[cell]["corners"] += sum(map(len, rings))
            rows[cell]["machine"] += bool(b["flags"] & pf.B_GOOGLE)
            rows[cell]["over 10 floors"] += b["floors"] > 10
            houses.append(p)
            owner.append(cell)
        for e in t["edges"]:
            line = verify.edge_line(t, e)
            for p, q in zip(line, line[1:]):
                cell = min(key[0] * 2 + 1, int((p[0] + q[0]) / 2 // HALF)), min(key[1] * 2 + 1, int((p[1] + q[1]) / 2 // HALF))
                rows[cell]["street m"] += np.hypot(q[0] - p[0], q[1] - p[1]) / 100
        for x, y, h in t["trees"]:
            rows[key[0] * 2 + (x >= HALF), key[1] * 2 + (y >= HALF)]["trees"] += 1
    probes, panels, from_house = np.vstack(probes), np.concatenate(panels), np.concatenate(from_house)
    hit, other = STRtree(houses).query(shapely.points(probes), predicate="intersects")
    blind = np.zeros(len(probes), bool)
    blind[hit[other != from_house[hit]]] = True
    for h, n in zip(from_house[~blind], panels[~blind]):
        rows[owner[h]]["wallPanels"] += int(n)
    label = lambda cell: f"{g.tile_name(cell[0] // 2, cell[1] // 2)}/{'NS'[cell[1] % 2]}{'WE'[cell[0] % 2]}"
    fact = lambda cell: {"tile": label(cell), **{k: round(rows[cell][k]) for k in ("houses", "wallPanels", "corners", "trees", "street m", "machine", "over 10 floors")},
                         "x140": rows[cell]["houses"] * 140}
    worst = lambda k: [fact(c) for c in sorted(rows, key=lambda c: (-rows[c][k], c))[:12]]
    size = {g.tile_name(*key): (folder / (g.tile_name(*key) + ".pwtile")).stat().st_size for key in tiles}
    total = len(houses)
    built = [c for c in rows if rows[c]["houses"] >= 20]
    report = {
        "area": name, "tiles": len(tiles), "km2": round(len(tiles) * 0.512 ** 2, 2), "renderTiles": len(rows), "renderTilesWith20HousesOrMore": len(built),
        "houses": total, "housesPerKm2": round(total / (len(tiles) * 0.512 ** 2)),
        "bytesPerTile": spread(size.values()), "largestFiles": sorted(((v, k) for k, v in size.items()), reverse=True)[:8],
        "perRenderTile": {k: spread(rows[c][k] for c in rows) for k in ("houses", "wallPanels", "corners", "trees", "street m")},
        "perBuiltRenderTile": {k: spread(rows[c][k] for c in built) for k in ("houses", "wallPanels")},
        "overTheCapOf20000": {"byFlat140": sum(rows[c]["houses"] * 140 > CAP for c in rows), "byWallPanels": sum(rows[c]["wallPanels"] > CAP for c in rows),
                              "byHalfOfCapInWallPanels": sum(rows[c]["wallPanels"] > CAP / 2 for c in rows)},
        "blindWallShare": round(float(panels[blind].sum() / panels.sum()), 3),
        "worstByWallPanels": worst("wallPanels"), "worstByHouses": worst("houses"), "worstByTrees": worst("trees")[:5],
        "mappedHeightFarFromRaster": odd_heights(tiles, folder),
        "packManifestSha256": g.sha256(folder / "manifest.json")}
    g.replace_atomic(g.KOLKATA_GEO / "reports" / f"{name}.density.json", json.dumps(report, indent=1) + "\n")
    lines = ["tile,bytes,houses,wall_panels,trees,street_m,worst_quarter_panels\n"]
    for key in sorted(tiles, key=lambda k: (k[1], k[0])):
        four = [rows[key[0] * 2 + i, key[1] * 2 + j] for i in (0, 1) for j in (0, 1)]
        lines.append(f"{g.tile_name(*key)},{size[g.tile_name(*key)]}," + ",".join(str(round(sum(q[k] for q in four))) for k in ("houses", "wallPanels", "trees", "street m"))
                     + f",{max(q['wallPanels'] for q in four)}\n")
    g.replace_atomic(g.KOLKATA_GEO / "reports" / f"{name}.tiles.csv", "".join(lines))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
