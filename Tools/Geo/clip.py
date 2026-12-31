"""Step 2, clip. Cuts the regional OSM file to the rectangle plus 500 m, with complete multipolygons.

Output (private, still holds every name, never released): work/clip.osm.pbf
Plain sets are used on purpose: osmium's own ID bitmaps grew past 3 GB on this file.
"""
import math, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import osmium
from osmium.osm import NODE, WAY, RELATION
import citygeo as g


def main():
    src = str(g.SRC / "osm/eastern-zone-260101.osm.pbf")
    out = g.WORK / "clip.osm.pbf"
    if out.exists():
        print("clip already done")
        return
    g.WORK.mkdir(parents=True, exist_ok=True)
    tmp = g.WORK / "clip.tmp.osm.pbf"
    tmp.unlink(missing_ok=True)
    start = time.time()
    dlat = g.MARGIN_M / 110700
    dlon = g.MARGIN_M / (111320 * math.cos(math.radians(22.55)))
    s, n = round((g.SOUTH - dlat) * 1e7), round((g.NORTH + dlat) * 1e7)
    w, e = round((g.WEST - dlon) * 1e7), round((g.EAST + dlon) * 1e7)
    need = set()
    for o in osmium.FileProcessor(src, NODE):
        loc = o.location
        if s <= loc.y <= n and w <= loc.x <= e:
            need.add(o.id)
    print("nodes in box", len(need), round(time.time() - start), "s", flush=True)
    ways = set()
    for o in osmium.FileProcessor(src, WAY):
        if any(r.ref in need for r in o.nodes):
            ways.add(o.id)
    relations, extra = set(), set()
    for o in osmium.FileProcessor(src, RELATION):
        if o.tags.get("type") == "multipolygon":
            members = [m.ref for m in o.members if m.type == "w"]
            if any(m in ways for m in members):
                relations.add(o.id)
                extra.update(members)
    ways |= extra
    for o in osmium.FileProcessor(src, WAY):
        if o.id in ways:
            need.update(r.ref for r in o.nodes)
    print("ways", len(ways), "relations", len(relations), "nodes", len(need), round(time.time() - start), "s", flush=True)
    with osmium.SimpleWriter(str(tmp)) as writer:
        for o in osmium.FileProcessor(src):
            if o.is_node():
                keep = o.id in need
            elif o.is_way():
                keep = o.id in ways
            else:
                keep = o.id in relations
            if keep:
                writer.add(o)
    os.replace(tmp, out)
    print("clip done", out.stat().st_size, "bytes", round(time.time() - start), "s")


if __name__ == "__main__":
    main()
