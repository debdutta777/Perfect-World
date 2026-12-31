"""What a body meets in the Mahakaran level: the invisible collision set, kept apart from the drawn models so that both can be right.

Three steps, all without the network:
  build_mahakaran.py --solid       (Blender)  writes solid_raw.npz: every triangle of the models between ankle and head, and the simple shapes
  kit_mahakaran_solid.py plan      (geo venv) turns the triangles into the plan of what stands in the way, exactly where it is drawn
  build_mahakaran.py --only solid  (Blender)  writes SM_mahakaran_solid_*.fbx: ground, building, tank, planting, neighbours
The plan is drawn on a grid of 4 cm. Gaps a person cannot enter are closed and nooks narrower than a body are rounded, so nobody can be caught
in one. Everything lower than a knee is left to the ground meshes, which are the drawn ones triangle for triangle.
"""
import json
import math
import sys

CELL, BODY = .04, .31                                            # metres; the player's capsule is .34 in radius
LOW, HIGH = .40, 1.95                                            # the band that counts, above the pavement


def plan(src, dst):
    import numpy as np
    from PIL import Image, ImageDraw
    from rasterio import features
    from rasterio.transform import Affine
    from scipy import ndimage
    from shapely.geometry import Polygon, box, shape
    from shapely.ops import unary_union

    raw = np.load(src, allow_pickle=True)
    meta = json.loads(str(raw["meta"]))
    out = dict(meta["keep"])
    for name in ("building", "tank"):
        t = raw[name]                                             # n x 3 x 3
        lo, hi = t[:, :, 2].min(1), t[:, :, 2].max(1)
        band = meta["bands"][name]
        t = t[(hi > band[0]) & (lo < band[1])]
        x0, y0 = t[:, :, 0].min() - 3, t[:, :, 1].min() - 3
        w, h = int((t[:, :, 0].max() + 3 - x0) / CELL), int((t[:, :, 1].max() + 3 - y0) / CELL)
        img = Image.new("1", (w, h))
        draw = ImageDraw.Draw(img)
        for tri in t:
            pts = []                                              # the part of the triangle inside the band
            for a, b in zip(tri, np.roll(tri, -1, 0)):
                inside = [band[0] <= p[2] <= band[1] for p in (a, b)]
                if inside[0]:
                    pts.append(a[:2])
                cuts = []
                for z in band:
                    if (a[2] - z) * (b[2] - z) < 0:
                        k = (z - a[2]) / (b[2] - a[2])
                        cuts.append((k, a[:2] + (b[:2] - a[:2]) * k))
                pts += [c[1] for c in sorted(cuts, key=lambda c: c[0])]
            q = [((p[0] - x0) / CELL, (p[1] - y0) / CELL) for p in pts]
            if len(q) > 2:
                draw.polygon(q, fill=1, outline=1)
            elif len(q) == 2:
                draw.line(q, fill=1)
        full = np.array(img, dtype=bool)
        for ring in meta["open"].get(name, []):                   # doorways are cut clean: the frame is there, the leaves are actors
            m = Image.new("1", (w, h))
            ImageDraw.Draw(m).polygon([((p[0] - x0) / CELL, (p[1] - y0) / CELL) for p in ring], fill=1)
            full &= ~np.array(m, dtype=bool)
        far = ndimage.distance_transform_edt(~full) * CELL
        label, _ = ndimage.label(far > BODY)
        seeds = {label[2, 2]} | {label[int((p[1] - y0) / CELL), int((p[0] - x0) / CELL)] for p in meta["seeds"].get(name, [])}
        reach = np.isin(label, [s for s in seeds if s])
        free = ndimage.distance_transform_edt(~reach) * CELL <= BODY
        # hollow parts (walls seen from one side only) are full; the fine shape of a wall is kept where a body can touch it
        solid = ~free
        print(name, "triangles", len(t), "grid", w, h, "drawn", int(full.sum()), "solid", int(solid.sum()), "connected", label[2, 2] in seeds, len(seeds), flush=True)
        turn = Affine(CELL, 0, x0, 0, CELL, y0)
        shapes = [shape(g) for g, v in features.shapes(solid.astype("uint8"), mask=solid, transform=turn) if v]
        body = unary_union(shapes).buffer(-.01, join_style=2).simplify(.035)
        clean = [Polygon(r) for r in meta["open"].get(name, [])]
        body = body.difference(unary_union(clean)) if clean else body
        rows = []
        for g in getattr(body, "geoms", [body]):
            if g.area > .004:
                rows.append(dict(ring=[list(p) for p in g.exterior.coords[:-1]], holes=[[list(p) for p in i.coords[:-1]] for i in g.interiors if Polygon(i).area > .02]))
        out[name] = rows
        print(name, "pieces", len(rows), "corners", sum(len(r["ring"]) + sum(map(len, r["holes"])) for r in rows), flush=True)
        p = np.where(free, 235, 60).astype("uint8")
        p[full] = 0
        Image.fromarray(p[::-1]).save(dst.replace(".json", f"_{name}.png"))
    json.dump(out, open(dst, "w"))


if __name__ == "__main__" and "bpy" not in sys.modules and len(sys.argv) > 2 and sys.argv[1] == "plan":
    plan(*sys.argv[2:4])


# ------------------------------------------------------------ the Blender side
def prism(m, ring, z0, z1, holes=()):
    """A closed upright solid on a plan polygon."""
    area = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))
    ring = [tuple(p) for p in ring]
    ring = ring if area(ring) > 0 else ring[::-1]
    holes = [[tuple(p) for p in h] for h in holes]
    holes = [h[::-1] if area(h) > 0 else h for h in holes]
    m.poly([(x, y, z1) for x, y in ring], "mahakaran_line", (0, 1), [[(x, y, z1) for x, y in h] for h in holes])
    for loop in [ring] + holes:
        for a, b in zip(loop, loop[1:] + loop[:1]):
            m.add([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2, 3)], "mahakaran_line", [[(0, 0), (1, 0), (1, 1), (0, 1)]])


def triangles(meshes, items, parts):
    """n x 3 x 3 of the meshes and the instanced pieces."""
    import numpy as np
    from mathutils import Vector
    rows, tri = [], {}

    def of(m):
        v = np.array(m.v, dtype=float).reshape(-1, 3)
        f = [(p[0], p[i], p[i + 1]) for p in m.f for i in range(1, len(p) - 1)]
        return v[np.array(f, dtype=int)] if f else np.zeros((0, 3, 3))
    for m in meshes:
        rows.append(of(m))
    for name, t, _ in items:
        if name not in tri:
            tri[name] = of(parts(name))
        a = np.array([list(r) for r in t])
        rows.append(tri[name] @ a[:3, :3].T + a[:3, 3])
    return np.concatenate(rows)


def trunk(path, z=1.3):
    """Radius and middle of a tree's trunk between knee and head height at scale 1."""
    import bpy
    import pwkit
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    pts = [o.matrix_world @ v.co for o in new for v in o.data.vertices if any("bark" in m.name for m in o.data.materials)]
    near = sorted((math.hypot(p.x, p.y), p) for p in pts if .5 < p.z < 2.2 and math.hypot(p.x, p.y) < 1.2)
    for o in new:
        bpy.data.objects.remove(o)
    return near[int(len(near) * .85)][0] if near else .35


SIZES = {  # simple shapes of the planting and street pieces: (kind, half sizes or radius, height)
    "bed": ("box", (3.06, .81), 1.02), "green_hedge": ("box", (1.0, .30), 1.02), "green_dark": ("disc", .50, 1.0), "green_croton": ("disc", .36, .9), "green_bougain": ("disc", .75, 1.2),
    "green_areca": ("disc", .40, 1.2), "green_pot_yellow": ("disc", .15, .5), "green_pot_purple": ("disc", .15, .5), "green_pot_white": ("disc", .15, .5), "green_pot_rust": ("disc", .15, .5),
    "pot": ("disc", .33, .95), "bollard": ("disc", .10, .95), "bin": ("box", (.50, .24), 1.05), "bench": ("bench", (.92, .24), .45),
}
