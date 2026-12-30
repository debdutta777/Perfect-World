"""Damage and dirt for the north facade family. Registers no pieces.

Broken places are cut into the mesh (chip, loss). Soft dirt cannot be cut, so it goes into a vertex colour called "weather" for the
material system; white means clean, which is also what a mesh without the colour gives:
  R  algae and soot run-off: 1 clean, 0 black streak      G  rising damp: 1 dry, 0 dark and wet      B  faded limewash: 1 fresh, 0 bleached
kit_northfacade_house.py shows how to use it: base colour towards near-black with 1 - R, darker with 1 - G, paler with 1 - B, each
broken up by a fine noise."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from pwkit import slot

RENDER, MOSSY = "northfacade_render", "northfacade_stucco_mossy"


# ------------------------------------------------------------ cutting
def lump(rng, at, r, flat=1.0, long=1.0):
    """A broken-off shape: an uneven faceted ball, stretched `long` times along x. Returns a bmesh in place."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3 if r > 0.034 else 2, radius=1.0)
    k = Vector((rng.uniform(0, 50), rng.uniform(0, 50), 0))
    s = (rng.uniform(0.75, 1.35) * long, rng.uniform(0.75, 1.1) * flat, rng.uniform(0.7, 1.25))
    for v in bm.verts:
        q = 1 + 0.40 * noise.noise(v.co * 1.3 + k) + 0.13 * noise.noise(v.co * 3.6 + k) + 0.07 * noise.noise(v.co * 8.0 + k)
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) * q * r + Vector(at)
    return bm


def cut(p, ob, lumps, mat=RENDER, least=0.45):
    """Takes the lumps out of a closed shell; the broken faces get `mat`."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    me = bpy.data.meshes.new("cutter")
    for one in lumps:
        one.to_mesh(me)
        one.free()
        bm.from_mesh(me)
    for f in bm.faces:
        n = f.normal
        a = max(range(3), key=lambda i: abs(n[i]))
        u, v = [i for i in range(3) if i != a]
        for loop in f.loops:
            loop[layer].uv = (loop.vert.co[u], loop.vert.co[v])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(slot(mat))
    tool = bpy.data.objects.new("cutter", me)
    bpy.context.scene.collection.objects.link(tool)
    before = volume(ob.data)
    mod = ob.modifiers.new("cut", "BOOLEAN")
    mod.operation, mod.object, mod.solver, mod.use_self, mod.material_mode = "DIFFERENCE", tool, "EXACT", True, "TRANSFER"
    p._apply(ob)
    bpy.data.objects.remove(tool)
    crumbs(ob)
    after = volume(ob.data)
    assert least * before < after <= before * 1.001, f"{p.name}: the cut went wrong ({before:.5f} to {after:.5f})"
    p._shade(ob, 32)
    return ob


def crumbs(ob, share=0.04):
    """Slivers that the cut left hanging in the air fall off."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    seen, groups = set(), []
    for start in bm.faces:
        if start in seen:
            continue
        group, todo = [], [start]
        seen.add(start)
        while todo:
            f = todo.pop()
            group.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen:
                        seen.add(g)
                        todo.append(g)
        groups.append(group)
    if len(groups) > 1:
        size = [sum(f.calc_area() for f in g) for g in groups]
        small = [f for g, a in zip(groups, size) if a < share * max(size) for f in g]
        if small:
            bmesh.ops.delete(bm, geom=small, context="FACES")
            bm.to_mesh(ob.data)
    bm.free()


def volume(me):
    total = 0.0
    for poly in me.polygons:
        vs = [me.vertices[i].co for i in poly.vertices]
        total += sum(vs[0].dot(vs[i].cross(vs[i + 1])) for i in range(1, len(vs) - 1)) / 6
    return abs(total)


def knock(p, ob, n, r=(0.012, 0.035), mat=RENDER, front=True, where=None):
    """n small breaks at random corners and edges of the visible side."""
    vs = [(v.co.copy(), v.normal.copy()) for v in ob.data.vertices]
    lo, hi = min(v.y for v, _n in vs), max(v.y for v, _n in vs)
    vs = [(v, u) for v, u in vs if (not front or v.y < lo + 0.45 * (hi - lo)) and (where is None or where(v))]
    if not vs or not n:
        return ob
    lumps = []
    for _i in range(n):                                       # the ball stands mostly outside, so the break is a shallow scoop, not a hole
        (v, u), q = p.rng.choice(vs), p.rng.uniform(*r)
        lumps.append(lump(p.rng, v + u * q * 0.62, q, long=p.rng.uniform(1.0, 2.4)))
    return cut(p, ob, lumps, mat)


def moss_top(ob, mat=MOSSY, up=0.55):
    """Faces that rain falls on get the mossy slot."""
    me = ob.data
    if me.materials[0].name == mat:
        return ob
    me.materials.append(slot(mat))
    k = len(me.materials) - 1
    for poly in me.polygons:
        if poly.normal.z > up:
            poly.material_index = k
    return ob


# ------------------------------------------------------------ outlines of lost plaster
def tidy(q, gap=0.0015):
    out = []
    for a in q:
        if not out or math.dist(a, out[-1]) > gap:
            out.append(a)
    while len(out) > 3 and math.dist(out[0], out[-1]) <= gap:
        out.pop()
    return out


def loss(rng, x, z, rx, rz, clip=None, grain=0.018):
    """Two outlines round (x, z): where the render came off the brick, and the wider ring where only the paint is gone.
    clip = (x0, x1, z0, z1[, a, b]): straight limits, for a loss that starts at a sill, a pipe or a corner. a and b are the ends of the
    sill that hides a straight top edge; beyond them the top falls away, so no ruled line is ever in sight."""
    k = [rng.uniform(0, 6.28) for _ in range(4)]
    s = Vector((rng.uniform(0, 90), rng.uniform(0, 90), 0))
    n = max(16, int(math.pi * (rx + rz) / grain))
    inner, outer = [], []
    snake = 0.22 * rx + 0.30 * min(rx, max(0.0, rz - rx))        # tall losses wander sideways like the water that caused them
    def bend(v):
        return snake * (1.5 * noise.noise((v * 2.6, s.x, 4.0)) + 0.6 * noise.noise((v * 8.0, s.y, 6.0)))
    mid = bend(z)
    def far(c, e):
        reach = [99.0]
        if clip and abs(c) > 1e-6:
            reach.append(((clip[1] if c > 0 else clip[0]) - x) / c)
        if clip and abs(e) > 1e-6:
            reach.append(((clip[3] if e > 0 else clip[2]) - z) / e)
        return min(reach)
    for i in range(n):
        a = 2 * math.pi * i / n
        c, e = math.cos(a), math.sin(a)
        w = Vector((c * rx, e * rz, 0))
        r = 0.90 + 0.18 * math.sin(2 * a + k[0]) + 0.13 * math.sin(3 * a + k[1]) + 0.08 * math.sin(5 * a + k[2]) + 0.42 * noise.noise(w * 5 + s) + 0.13 * noise.noise(w * 16 + s) + 0.05 * noise.noise(w * 60 + s)
        length = max(0.32, r) * math.hypot(w.x, w.y)
        ring = max(0.005, 0.010 + 0.080 * max(0.0, 0.42 + noise.noise(w * 5 - s) * 1.6) + 0.010 * noise.noise(w * 40 - s))
        d = w.normalized()
        most = max(0.004, far(d.x, d.y))                      # limits shorten the ray, so the outline can never fold back on itself
        for q, reach in ((inner, length), (outer, length + ring)):
            reach = min(reach, most)
            for _try in range(200):                           # walk back along the ray until the point is under the sloping top
                v = z + d.y * reach
                u = x + d.x * reach + bend(v) - mid
                over = max(0.0, clip[4] + 0.03 - u, u - clip[5] + 0.03) if clip and len(clip) > 4 else 0.0
                if clip and not clip[0] <= u <= clip[1]:
                    reach *= 0.985
                    continue
                if not over or v <= clip[3] - 0.75 * over - 0.05 * abs(noise.noise((u * 9, s.x, 0))) - 0.012:
                    break
                reach *= 0.985
            q.append((u, v))
    return tidy(inner), tidy(outer)


def area(q):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, [*q[1:], q[0]]))) / 2


def filled(ob, outline, holes):
    """The fill can take a hole for the wall; catch it here and not on a picture."""
    want = area(outline) - sum(area(q) for q in holes)
    got = max(sum(f.area for f in ob.data.polygons if f.normal.y * s > 0.9) for s in (-1, 1))
    assert abs(got - want) < 0.02 * want, f"{ob.name}: filled {got:.3f} m2 instead of {want:.3f}"
    return ob


def span(q):
    return min(v[0] for v in q), max(v[0] for v in q), min(v[1] for v in q), max(v[1] for v in q)


def apart(a, b, gap=0.006):
    return a[1] + gap < b[0] or a[0] > b[1] + gap or a[3] + gap < b[2] or a[2] > b[3] + gap


# ------------------------------------------------------------ the weather colour
def paint(p, fn=None, only=None):
    """fn(point, normal) -> (R, G, B). Every shell gets the layer, white where fn says nothing, because joining fills gaps with black."""
    for ob in p.objects:
        me = ob.data
        layer = me.color_attributes.get("weather") or me.color_attributes.new("weather", "BYTE_COLOR", "CORNER")
        use = fn is not None and (only is None or me.materials[0].name in only)
        values = []
        if use:
            seen = [(*fn(v.co, v.normal), 1.0) for v in me.vertices]
            for loop in me.loops:
                values += seen[loop.vertex_index]
        else:
            values = [1.0] * (4 * len(me.loops))
        layer.data.foreach_set("color", values)
        me.color_attributes.active_color = layer


def trim(p, k=0.5, scale=1.0, seed=None, only=None):
    """Mouldings: soot in run-off lines on upright faces, grime on tops and in the shadow underneath."""
    s = p.rng.random() * 40 if seed is None else seed

    def fn(c, n):
        run = max(0.0, 0.35 + 1.5 * noise.noise((c.x * 8 * scale + s, c.y * 8 * scale, c.z * 0.7)))
        spot = max(0.0, 0.25 + 1.2 * noise.noise((c.x * 3 + s, c.y * 3, c.z * 3)))
        dirt = k * (0.55 * run * (1 - abs(n.z)) + 0.8 * max(0.0, n.z) * (0.4 + spot) + 0.25 * max(0.0, -n.z))
        return 1 - min(0.9, dirt), 1.0, 1 - 0.7 * min(1.0, spot)
    paint(p, fn, only)


def drips(rows, seed, top=None, band=0.55):
    """rows: (x0, x1, z, length, strength), each a sill, balcony or cornice that sheds water. top(x): upper edge of the damp band."""
    def fn(c, _n=None):
        x, z, dirt = c.x, c.z, 0.0
        col = 0.5 + 0.9 * noise.noise((x * 9.0 + seed, 0.0, z * 0.25))
        fine = 0.5 + 0.8 * noise.noise((x * 23.0 + seed, 3.0, z * 0.4))
        for x0, x1, z0, length, k in rows:
            if z > z0 + 0.01 or x < x0 - 0.10 or x > x1 + 0.10:
                continue
            d = z0 - z
            inside = min(1.0, (x - x0 + 0.10) / 0.10, (x1 + 0.10 - x) / 0.10)
            reach = length * max(0.12, 0.25 + 1.1 * col)
            dirt += 1.35 * k * inside * max(0.0, 1 - d / reach) * (0.30 + 0.95 * fine) + 0.45 * k * inside * math.exp(-d / 0.07)
            for e in (x0, x1):                                # most water leaves at the ends
                dirt += k * 0.75 * math.exp(-((x - e) / 0.055) ** 2) * max(0.0, 1 - d / (length * 1.25))
        damp = 0.0
        if top:
            damp = max(0.0, 1 - max(0.0, z - top(x)) / (band * (0.7 + 0.8 * col))) ** 1.4
        fade = max(0.0, 0.30 + 1.3 * noise.noise((x * 0.9 + seed, 7.0, z * 0.9)))
        return 1 - min(0.93, max(0.0, dirt)), 1 - 0.85 * min(1.0, damp), 1 - 0.8 * min(1.0, fade)
    return fn


# ------------------------------------------------------------ painted skin
def coat(p, outline, holes, mat, thick, xs, zs):
    """A thin coat of paint with a real edge: front face on a grid (the weather colour needs corners to sit on), edges turned back."""
    bm = bmesh.new()
    edges = []
    for loop in (outline, *holes):
        vs = [bm.verts.new((a, 0.0, b)) for a, b in loop]
        edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=edges)
    for axis, rows in ((2, zs), (0, xs)):
        n = Vector((1, 0, 0)) if axis == 0 else Vector((0, 0, 1))
        for at in rows:
            bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=n * at, plane_no=n)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    rim = [e for e in bm.edges if len(e.link_faces) == 1]
    grown = bmesh.ops.extrude_edge_only(bm, edges=rim)
    bmesh.ops.translate(bm, vec=(0, thick, 0), verts=[g for g in grown["geom"] if isinstance(g, bmesh.types.BMVert)])
    ob = p._add(bm, mat, 0.0, 1, 30, "box", "z", None, 0.0)
    front = next(q for q in ob.data.polygons if abs(q.normal.y) > 0.9)
    if front.normal.y > 0:
        ob.data.flip_normals()
        p._shade(ob, 30)
    return filled(ob, outline, holes)


def steps(a, b, d, more=()):
    n = max(1, int((b - a) / d))
    out = sorted([a + (b - a) * i / n for i in range(1, n)] + [q for q in more if a < q < b])
    return [q for i, q in enumerate(out) if i == 0 or q - out[i - 1] > 0.012]
