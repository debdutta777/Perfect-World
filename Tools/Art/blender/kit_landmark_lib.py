"""Modelling library of the landmark family (Docs/Kolkata/RENEWED_CITY.md section 8). Runs inside Blender.

Why not pwkit.Part alone: a 222 m front has tens of thousands of shapes, and one object with a bevel modifier for each is far too slow.
Mesh here writes vertices directly, with the chamfers built in, and becomes one object at the end. pwkit still names, checks and exports.

Frames
  * A landmark is modelled round its PIVOT, a point on the map, with X east, Y north, Z up, in metres, so it is placed with yaw 0.
  * Work.front(p, q) opens a front frame: X runs to the right of a person looking at the wall, Y goes INTO the building, Z is up.
    Outlines run anticlockwise seen from above, so p to q is left to right.
Every landmark is written once. Work(far=True) makes the same calls build the far version: flat windows, plain mouldings, few sides.
"""
import json
import math
import os
import random
from contextlib import contextmanager

import bpy
from mathutils import Matrix, Vector, geometry

import pwkit

PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
OUTLINES = json.load(open(os.path.join(HERE, "..", "landmarks", "outlines.json"), encoding="utf-8"))["landmarks"]


def outline(name, ring=0):
    """The mapped outline round the pivot, metres, X east, Y north, anticlockwise."""
    pts = [(x, -y) for x, y in OUTLINES[name]["rings"][ring]]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def lerp(a, b, t):
    return a + (b - a) * t


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(lerp(a0, a1, i / n))), cy + r * math.sin(math.radians(lerp(a0, a1, i / n)))) for i in range(n + 1)]


def op(x, w, z, h, rise=0.0, **more):
    """An opening in a wall: centre x, clear width, sill height, height of the straight part, rise of the arch (0 = flat head)."""
    return dict(x=x, w=w, z=z, h=h, rise=rise, **more)


def rim(o, grow=0.0, n=26, foot=0.0):
    """Outline of an opening from bottom left, over the head, to bottom right, as (x, z)."""
    a, top = o["w"] / 2 + grow, o["z"] + o["h"]
    pts = [(o["x"] - a, o["z"] - foot)]
    if o["rise"] <= 0:
        return pts + [(o["x"] - a, top + grow), (o["x"] + a, top + grow), (o["x"] + a, o["z"] - foot)]
    b = o["rise"] + grow
    pts += [(o["x"] - a * math.cos(PI * i / n), top + b * math.sin(PI * i / n)) for i in range(n + 1)]
    return pts + [(o["x"] + a, o["z"] - foot)]


class Mesh:
    """Vertices, faces and UVs in metres. Every call takes local coordinates and applies the matrix on top of the stack."""

    def __init__(self, far=False):
        self.v, self.f, self.uv, self.m, self.mats, self.far = [], [], [], [], [], far
        self.stack = [Matrix.Identity(4)]
        self.rng = random.Random(7)

    @contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, yaw=0.0, scale=1.0, m=None):
        s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
        t = m if m is not None else Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Diagonal((*s, 1))
        self.stack.append(self.stack[-1] @ t)
        try:
            yield self
        finally:
            self.stack.pop()

    def _mat(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def add(self, pts, faces, mat, uvs):
        """pts: local points. faces: index lists. uvs: one list of (u, v) for each face."""
        base, t, k = len(self.v), self.stack[-1], self._mat(mat)
        self.v += [tuple(t @ Vector(p)) for p in pts]
        flip = t.determinant() < 0
        for f, u in zip(faces, uvs):
            f = [base + i for i in f]
            self.f.append(f[::-1] if flip else f)
            self.uv.append(list(u)[::-1] if flip else list(u))
            self.m.append(k)

    # ------------------------------------------------------------ surfaces
    def grid(self, rows, mat, us, vs, closed=False):
        """A welded sheet through rows of points. Faces look to the right of the row direction when rows climb."""
        n, pts = len(rows[0]), [p for r in rows for p in r]
        faces, uvs, du, dv = [], [], self.rng.random(), self.rng.random()
        for j in range(len(rows) - 1):
            for i in range(n if closed else n - 1):
                k = (i + 1) % n
                faces.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
                a, b = us[i] + du, us[i + 1] + du
                uvs.append(((a, vs[j] + dv), (b, vs[j] + dv), (b, vs[j + 1] + dv), (a, vs[j + 1] + dv)))
        self.add(pts, faces, mat, uvs)

    def poly(self, pts, mat, axes=(0, 2), holes=()):
        """A flat polygon with holes, facing as its first loop turns (right hand)."""
        loops = [[Vector(p) for p in pts]] + [[Vector(p) for p in h] for h in holes]
        flat = [p for loop in loops for p in loop]
        n = Vector((0, 0, 0))
        for a, b in zip(loops[0], loops[0][1:] + loops[0][:1]):
            n += a.cross(b)
        faces = [list(f) for f in (geometry.tessellate_polygon(loops) if len(flat) > 4 or holes else [tuple(range(len(flat)))])]
        out = []
        for f in faces:
            c = (flat[f[1]] - flat[f[0]]).cross(flat[f[2]] - flat[f[0]])
            if c.length > 1e-9:
                out.append(f if c.dot(n) > 0 else f[::-1])
        self.add(flat, out, mat, [[(flat[i][axes[0]], flat[i][axes[1]]) for i in f] for f in out])

    def box(self, lo, hi, mat, ch=0.012, skip=()):
        """A box with chamfered edges. skip: sides left out because nobody can see them, as '-x', '+z' and so on."""
        lo, hi = Vector(lo), Vector(hi)
        ch = 0.0 if self.far else min(ch, min(hi - lo) * 0.3)
        gone = {("xyz".index(s[1]), s[0] == "+") for s in skip}
        pts, index = [], {}

        def vert(c, axis):  # corner c (three bools), pushed in along every axis but the one its face looks along
            key = (c, axis)
            if key not in index:
                index[key] = len(pts)
                pts.append([(hi[i] if c[i] else lo[i]) - (0 if i == axis or ch == 0 else (ch if c[i] else -ch)) for i in range(3)])
            return index[key]
        faces, uvs = [], []

        def put(ids, axis):
            a, b, c = (Vector(pts[i]) for i in ids[:3])
            mid = sum((Vector(pts[i]) for i in ids), Vector()) / len(ids)
            if (b - a).cross(c - a).dot(mid - (lo + hi) / 2) < 0:
                ids = ids[::-1]
            u, w = [i for i in range(3) if i != axis]
            faces.append(ids)
            uvs.append([(pts[i][u], pts[i][w]) for i in ids])
        for axis in range(3):
            u, w = [i for i in range(3) if i != axis]
            for side in (False, True):
                if (axis, side) in gone:
                    continue
                ring = []
                for a, b in ((False, False), (True, False), (True, True), (False, True)):
                    c = [False] * 3
                    c[axis], c[u], c[w] = side, a, b
                    ring.append(vert(tuple(c), axis))
                put(ring, axis)
        if ch:
            for a in range(3):          # the twelve edges run along axis a
                u, w = [i for i in range(3) if i != a]
                for su in (False, True):
                    for sw in (False, True):
                        if (u, su) in gone or (w, sw) in gone:
                            continue
                        c0, c1 = [False] * 3, [False] * 3
                        c0[u] = c1[u] = su
                        c0[w] = c1[w] = sw
                        c1[a] = True
                        c0, c1 = tuple(c0), tuple(c1)
                        put([vert(c0, u), vert(c1, u), vert(c1, w), vert(c0, w)], u)
            for n in range(8):
                c = (bool(n & 1), bool(n & 2), bool(n & 4))
                if not any((i, c[i]) in gone for i in range(3)):
                    put([vert(c, 0), vert(c, 1), vert(c, 2)], 2)
        self.add(pts, faces, mat, uvs)

    def sweep(self, path, profile, mat, closed=False, caps=True):
        """Runs a moulding along a plan path. profile: [(out, z)] from the bottom up; out is measured to the right of the path."""
        if self.far and len(profile) > 4:
            far = max(profile, key=lambda p: p[0])
            profile = [profile[0], (far[0], far[1]), profile[-1]]
        path = [Vector((p[0], p[1])) for p in path]
        n, sides = len(path), []
        for i in range(n):
            a = path[i - 1] if i or closed else None
            b = path[(i + 1) % n] if i < n - 1 or closed else None
            d0 = (path[i] - a).normalized() if a is not None else None
            d1 = (b - path[i]).normalized() if b is not None else None
            d0, d1 = d0 or d1, d1 or d0
            n0, n1 = Vector((d0.y, -d0.x)), Vector((d1.y, -d1.x))
            m = n0 + n1
            m = m.normalized() if m.length > 1e-6 else n0
            sides.append(m / max(0.35, m.dot(n0)))
        run = [0.0]
        for i in range(n if closed else n - 1):
            run.append(run[-1] + (path[(i + 1) % n] - path[i]).length)
        up = [0.0]
        for a, b in zip(profile, profile[1:]):
            up.append(up[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        rows = [[(p.x + s.x * o, p.y + s.y * o, z) for p, s in zip(path, sides)] for o, z in profile]
        self.grid(rows, mat, run, up, closed)
        if caps and not closed and not self.far:
            for i, rev in ((0, False), (n - 1, True)):
                flat = list(profile)
                if abs(profile[0][1] - profile[-1][1]) > 1e-4:
                    flat += [(0.0, profile[-1][1]), (0.0, profile[0][1])]
                pts = [(path[i].x + sides[i].x * o, path[i].y + sides[i].y * o, z) for o, z in flat]
                rev = rev != (sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(flat, flat[1:] + flat[:1])) > 0)
                pts = [p for k, p in enumerate(pts) if k == 0 or (Vector(p) - Vector(pts[k - 1])).length > 1e-4]
                if len(pts) > 2:
                    self.poly(pts if rev else pts[::-1], mat, (0, 2))

    def lathe(self, profile, mat, n=32, a0=0.0, a1=360.0, wave=None):
        """Turns [(r, z)] about the local Z axis. wave(angle in radians, z) scales the radius: flutes, ribs."""
        if self.far:
            n = max(8, int(n / 3))
            wave = None
            if len(profile) > 6:
                profile = [profile[0]] + [p for i, p in enumerate(profile[1:-1]) if i % 3 == 1] + [profile[-1]]
        full = a1 - a0 >= 359.99
        ang = [math.radians(lerp(a0, a1, i / n)) for i in range(n if full else n + 1)]
        r_max = max(r for r, _ in profile)
        us = [math.radians(a1 - a0) * r_max * i / n for i in range(n + 1)]
        vs = [0.0]
        for a, b in zip(profile, profile[1:]):
            vs.append(vs[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        rows = [[((r * (wave(a, z) if wave else 1)) * math.cos(a), (r * (wave(a, z) if wave else 1)) * math.sin(a), z) for a in ang] for r, z in ((max(r, 1e-4), z) for r, z in profile)]
        self.grid(rows, mat, us, vs, full)

    def tube(self, pts, r, mat, sides=8, closed=False, flat=None):
        """A bar through 3D points. r: radius or list of radii. flat = (half width, half depth) makes a flat bar whose width lies in the XZ plane."""
        if self.far:
            sides = 4
        pts = [Vector(p) for p in pts]
        n, rows = len(pts), []
        ref = None
        run = [0.0]
        for i, p in enumerate(pts):
            a, b = (pts[i - 1] if i or closed else p), (pts[(i + 1) % n] if i < n - 1 or closed else p)
            t = (b - a).normalized()
            if flat:
                side = Vector((0, 1, 0))
            elif ref is None:
                side = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
            else:
                side = (ref - t * ref.dot(t)).normalized()
            ref, other = side, t.cross(side).normalized()
            rad = r[i] if isinstance(r, (list, tuple)) else r
            if flat:
                w, d = flat
                ring = [p + other * w * x + side * d * y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            else:
                ring = [p + side * rad * math.cos(2 * PI * k / sides) + other * rad * math.sin(2 * PI * k / sides) for k in range(sides)]
            rows.append([tuple(q) for q in ring])
            run.append(run[-1] + ((b - p).length if b is not p else 0.0))
        k = len(rows[0])
        width = (4 * (flat[0] + flat[1]) if flat else 2 * PI * (max(r) if isinstance(r, (list, tuple)) else r))
        if closed:
            rows.append(rows[0])
        self.grid(rows, mat, [width * i / k for i in range(k + 1)], run[:len(rows)], True)
        if not closed:
            self.poly(rows[0][::-1], mat)
            self.poly(rows[-1], mat)

    def prism(self, pts, y0, y1, mat, holes=(), back=False):
        """A front elevation [(x, z)], anticlockwise as the viewer sees it, thickened from y0 (front) to y1."""
        self.poly([(x, y0, z) for x, z in pts], mat, (0, 2), [[(x, y0, z) for x, z in h] for h in holes])
        if back:
            self.poly([(x, y1, z) for x, z in pts][::-1], mat, (0, 2), [[(x, y1, z) for x, z in h] for h in holes])
        for loop, inside in [(pts, False)] + [(h, True) for h in holes]:
            m = len(loop)
            if inside == (sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1])) > 0):
                loop = loop[::-1]
            for i in range(m):
                a, b = loop[i], loop[(i + 1) % m]
                w = math.hypot(b[0] - a[0], b[1] - a[1])
                if w > 1e-5:
                    self.add([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], [(0, 1, 2, 3)], mat,
                             [[(0, 0), (y1 - y0, 0), (y1 - y0, w), (0, w)]])

    # ------------------------------------------------------------ walls
    def wall(self, x0, x1, z0, z1, ops, mat, deep=0.3, inner=None, ch=0.02, y=0.0, sill=True):
        """A wall at depth y with openings. The jambs run deep metres back in material inner. Cells share their corners, so nothing cracks."""
        inner = inner or mat
        if self.far:
            self.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat)
            for o in ops:
                pts = [(x, y - 0.04, z) for x, z in rim(o, n=4)]
                lit = len(self.f) * 7919 // 11 % 5 < 2                    # two of five windows glow at night, always the same ones
                self.poly(pts[::-1], o.get("far", "landmark_room_lit" if lit else "landmark_room"))
            return
        if any(o["rise"] > 0 for o in ops) and len({(o["z"], o["h"], o["rise"]) for o in ops}) > 1:     # one arch height for each strip
            ops = sorted(ops, key=lambda o: o["x"])
            cuts = [x0] + [(a["x"] + a["w"] / 2 + b["x"] - b["w"] / 2) / 2 for a, b in zip(ops, ops[1:])] + [x1]
            for o, a, b in zip(ops, cuts, cuts[1:]):
                self.wall(a, b, z0, z1, [o], mat, deep, inner, ch, y, sill)
            return
        mids = [o["x"] for o in ops if o["rise"] > 0]
        xs = sorted({round(v, 4) for v in [x0, x1] + [o["x"] + s * o["w"] / 2 for o in ops for s in (-1, 1)] + mids})
        zs = sorted({round(v, 4) for v in [z0, z1] + [v for o in ops for v in (o["z"], o["z"] + o["h"])] + [o["z"] + o["h"] + o["rise"] + 0.10 for o in ops if o["rise"] > 0]})
        pts, index, faces, uvs = [], {}, [], []

        def vert(x, z):
            key = (round(x, 4), round(z, 4))
            if key not in index:
                index[key] = len(pts)
                pts.append((x, y, z))
            return index[key]
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(zs, zs[1:]):
                mx, mz, poly = (a + b) / 2, (c + d) / 2, [(a, c), (b, c), (b, d), (a, d)]
                for o in ops:
                    if abs(mx - o["x"]) > o["w"] / 2 or mz < o["z"] or mz > o["z"] + o["h"] + (o["rise"] + 0.10 if o["rise"] > 0 else 0):
                        continue
                    if mz < o["z"] + o["h"]:
                        poly = None
                    else:
                        head = [p for p in rim(o)[1:-1]]
                        half = [p for p in head if (p[0] <= o["x"] + 1e-6 if mx < o["x"] else p[0] >= o["x"] - 1e-6)]
                        poly = [(a, d)] + half + [(b, d)] if mx < o["x"] else [(a, d)] + half + [(b, d)]
                        poly = poly[::-1]
                    break
                if poly:
                    ids = [vert(*p) for p in poly]
                    if len(ids) > 4:
                        for t in geometry.tessellate_polygon([[Vector(pts[i]) for i in ids]]):
                            t = [ids[i] for i in t]
                            p, q, r = (pts[i] for i in t)
                            if (q[0] - p[0]) * (r[2] - p[2]) - (q[2] - p[2]) * (r[0] - p[0]) < 0:
                                t = t[::-1]
                            faces.append(t)
                    else:
                        faces.append(ids)
        self.add(pts, faces, mat, [[(pts[i][0], pts[i][2]) for i in f] for f in faces])
        for o in ops:
            self.reveal(o, deep, inner, y, sill)

    def reveal(self, o, deep, mat, y=0.0, sill=True):
        """The sides, head and (with sill) floor of an opening, facing into it."""
        loop, run = rim(o), [0.0]
        ring = loop + ([loop[0]] if sill else [])
        for a, b in zip(ring, ring[1:]):
            run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        if "brick" in mat:                                         # courses stay level on the jambs and stand on end round the arch
            self.grid([[(x, y, z), (x, y + deep, z)] for x, z in ring], mat, [0, deep], run)
            return
        self.grid([[(x, yy, z) for x, z in loop] for yy in (y + deep, y)], mat, run, [0, deep], sill)

    def trim(self, o, profile, mat, y=0.0, grow=0.0, foot=0.0, gap=None):
        """A moulding round an opening. profile: [(away from the opening, forward of the wall)] from the opening outwards."""
        if self.far:
            return
        loop = rim(o, grow, foot=foot)
        n, rows = len(loop), []
        for away, ahead in profile:
            pts = rim(o, grow + away, foot=foot)
            rows.append([(x, y - ahead, z) for x, z in pts])
        run = [0.0]
        for a, b in zip(loop, loop[1:]):
            run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        up = [0.0]
        for a, b in zip(profile, profile[1:]):
            up.append(up[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.grid(rows, mat, run, up)
        for i, rev in ((0, True), (n - 1, False)):      # close the two feet
            pts = [r[i] for r in rows] + [(rows[-1][i][0], y, rows[-1][i][2]), (rows[0][i][0], y, rows[0][i][2])]
            self.poly(pts if rev else pts[::-1], mat, (0, 1))

    def object(self, name, sharp=38):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(pwkit.slot(m))
        me.polygons.foreach_set("material_index", self.m)
        layer = me.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", [c for face in self.uv for uv in face for c in uv])
        me.validate(clean_customdata=False)
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(sharp))
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        mod.keep_sharp, mod.weight = True, 60
        bpy.context.view_layer.objects.active = ob
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier="wn")
        return ob


# ---------------------------------------------------------------- pieces and placement
PARTS = {}      # name -> builder(Mesh); the near pieces, instanced
FAR = {}        # name -> builder(Mesh) of its simple stand-in, or missing: the far version leaves it out


def part(name, far=None):
    def wrap(fn):
        PARTS[name] = fn
        if far:
            FAR[name] = far
        return fn
    return wrap


class Work(Mesh):
    """One landmark: its own mesh in sections, plus the list of instanced pieces and lights."""

    def __init__(self, name, far=False):
        super().__init__(far)
        self.name, self.sections, self.items, self.lights = name, {}, [], []
        self.pick = random.Random(sum(map(ord, name)))
        self.section("body")

    def section(self, name):
        """Splits the landmark's own mesh, so that culling and Lumen cards stay fine. In the far version all sections are one mesh."""
        name = "far" if self.far else name
        s = self.sections.setdefault(name, Mesh(self.far))
        self.v, self.f, self.uv, self.m, self.mats = s.v, s.f, s.uv, s.m, s.mats

    @contextmanager
    def front(self, p, q, y=0.0):
        """Front frame on the outline edge p to q; y moves the wall plane into the building."""
        d = Vector((q[0] - p[0], q[1] - p[1]))
        length, yaw = d.length, math.degrees(math.atan2(d.y, d.x))
        with self.at(p[0], p[1], 0, yaw):
            with self.at(0, y, 0):
                yield length

    def put(self, name, x=0.0, y=0.0, z=0.0, yaw=0.0, scale=1.0, group=""):
        if self.far:
            if name in FAR:
                with self.at(x, y, z, yaw, scale):
                    FAR[name](self)
            return
        if name not in PARTS:
            raise KeyError(name)
        s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
        m = self.stack[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Diagonal((*s, 1))
        self.items.append((name, m, group))

    def light(self, kind, x, y, z, lumens, kelvin=2700, aim=(0, 0, 1), cone=60, reach=8.0, group="front"):
        t = self.stack[-1]
        a = (t.to_3x3() @ Vector(aim)).normalized()
        self.lights.append(dict(kind=kind, at=list(t @ Vector((x, y, z))), aim=list(a), lumens=lumens, kelvin=kelvin, cone=cone, reach_m=reach, group=group))

    def room(self, o, y, lit=0.35, name=None):
        """The card behind a window. A share of the rooms is lit at night; the glow is far too weak to see by day."""
        kind = name or ("room_lit" if self.pick.random() < lit else "room_dim" if self.pick.random() < 0.4 else "room_dark")
        self.put(kind, o["x"], y, o["z"], scale=(o["w"], 1, o["h"] + o["rise"]), group="room")

    def used(self):
        return sorted({n for n, _, _ in self.items})

    def brackets(self, x0, x1, step, fn, inset=0.0):
        """Calls fn(x) at even steps between x0 and x1, both ends included."""
        if self.far:
            return
        n = max(1, round((x1 - x0 - 2 * inset) / step))
        for i in range(n + 1):
            fn(lerp(x0 + inset, x1 - inset, i / n))


def _quad(mat):
    return lambda b: b.poly([(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1)], mat)


for _n, _m in (("room_lit", "landmark_room_lit"), ("room_dim", "landmark_room_dim"), ("room_dark", "landmark_room")):
    PARTS[_n] = _quad(_m)


def make(name, fn, far=None):
    """Registers a sized piece the first time it is asked for, and returns its name."""
    if name not in PARTS:
        PARTS[name] = fn
        if far:
            FAR[name] = far
    return name


def along(path, step, start=0.0):
    """[(x, y, yaw of a front standing there)] every step metres along a plan path."""
    out, left = [], start
    for a, b in zip(path, path[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        while left <= d and d > 0:
            t = left / d
            out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
            left += step
        left -= d
    return out
