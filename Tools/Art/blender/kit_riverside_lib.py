"""Shapes shared by the riverside kit files. Registers no pieces.

Batch gathers many small shells (stones, bricks, planks, roots, leaves) into one mesh and writes UVs itself in metres with the
grain along V, so a piece with hundreds of parts stays quick to build."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from pwkit import slot


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def nz(x, y, z=0.0):
    """Smooth noise, about -1..1."""
    return noise.noise(Vector((x, y, z)))


def euler(rot):
    return (Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y")
            @ Matrix.Rotation(math.radians(rot[0]), 4, "X"))


class Batch:
    def __init__(self, part, mat, smooth=40):
        self.p, self.mat, self.angle = part, mat, smooth
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    # ------------------------------------------------ a rounded box, optionally subdivided so it can be worn
    def block(self, lo, hi, b=0.004, step=None, grain=None, rot=None, pivot=None, rough=0.0, freq=6.0, warp=None, m=None):
        lo, hi = Vector(lo), Vector(hi)
        size, mid = hi - lo, (lo + hi) / 2
        h = size / 2
        b = min(b, min(size) * 0.45)
        axes = []
        for i in range(3):
            n = max(1, round((size[i] - 2 * b) / step)) if step else 1
            axes.append([-h[i]] + [lerp(-h[i] + b, h[i] - b, k / n) for k in range(n + 1)] + [h[i]])
        r = Matrix.Translation(mid)
        if rot:
            c = Vector(pivot) if pivot else mid
            r = Matrix.Translation(c) @ euler(rot) @ Matrix.Translation(mid - c)
        if m is not None:
            r = m @ r
        seed = Vector((self.p.rng.random() * 40, self.p.rng.random() * 40, 0))
        g = {"x": 0, "y": 1, "z": 2}.get(grain, max(range(3), key=lambda i: size[i]))
        du, dv = self.p.rng.random() * 3, self.p.rng.random() * 3
        verts = {}

        def vert(ix):
            if ix not in verts:
                q = Vector([axes[a][ix[a]] for a in range(3)])
                inner = Vector([clamp(q[a], -h[a] + b, h[a] - b) for a in range(3)])
                d = q - inner
                if d.length > 1e-9:
                    q = inner + d.normalized() * b
                w = r @ q
                if rough:
                    w += noise.noise_vector((q + seed) * freq) * rough
                if warp:
                    w = warp(w)
                verts[ix] = (self.bm.verts.new(w), q)
            return verts[ix]
        for axis in range(3):
            o = [a for a in range(3) if a != axis]
            v_axis = g if g in o else o[1]
            u_axis = o[0] if o[1] == v_axis else o[1]
            for end in (0, len(axes[axis]) - 1):
                for i in range(len(axes[o[0]]) - 1):
                    for j in range(len(axes[o[1]]) - 1):
                        ring = []
                        for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                            ix = [0, 0, 0]
                            ix[axis], ix[o[0]], ix[o[1]] = end, i + di, j + dj
                            ring.append(vert(tuple(ix)))
                        if len({x[0] for x in ring}) < 4:
                            continue
                        f = self.bm.faces.new([x[0] for x in ring])
                        for loop, x in zip(f.loops, ring):
                            loop[self.uv].uv = (x[1][u_axis] + du, x[1][v_axis] + dv)

    # ------------------------------------------------ round bars, roots and ropes with a changing radius
    def tube(self, pts, radii, sides=8, flat=None, cap=True):
        """radii is a number or one per point; flat(point) may return a normal to squash the bar against a wall."""
        pts = [Vector(q) for q in pts]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(pts)
        rings, run, n = [], 0.0, None
        off = self.p.rng.random()
        runs = []
        for i, q in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            d = d.normalized() if d.length > 1e-9 else Vector((0, 0, 1))
            if n is None:
                n = d.orthogonal().normalized()
            n = (n - d * n.dot(d)).normalized() if (n - d * n.dot(d)).length > 1e-6 else d.orthogonal().normalized()
            s = d.cross(n)
            if i:
                run += (q - pts[i - 1]).length
            runs.append(run)
            ring = []
            for k in range(sides):
                a = 2 * math.pi * k / sides
                w = (n * math.cos(a) + s * math.sin(a)) * radii[i]
                if flat is not None:
                    w -= flat * w.dot(flat) * 0.35
                ring.append(self.bm.verts.new(q + w))
            rings.append(ring)
        around = 2 * math.pi * max(radii)
        for i in range(len(rings) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                f = self.bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
                for loop, (a, v) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                    loop[self.uv].uv = (a / sides * around + off, runs[v])
        if cap:
            self.bm.faces.new(list(reversed(rings[0])))
            self.bm.faces.new(rings[-1])

    def rope(self, pts, r, lay=None, sides=6):
        """Three-strand laid rope."""
        pts = [Vector(q) for q in pts]
        lay = lay or r * 7
        fine = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            n = max(1, int((b - a).length / (lay / 7)))
            fine += [a.lerp(b, k / n) for k in range(1, n + 1)]
        for s in range(3):
            out, run, n = [], 0.0, None
            for i, q in enumerate(fine):
                d = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
                n = d.orthogonal() if n is None else n
                n = (n - d * n.dot(d)).normalized()
                run += (q - fine[i - 1]).length if i else 0
                a = 2 * math.pi * (run / lay + s / 3)
                out.append(q + (n * math.cos(a) + d.cross(n) * math.sin(a)) * r * 0.5)
            self.tube(out, r * 0.56, sides=sides)

    def rivet(self, at, normal, r=0.012):
        n = Vector(normal).normalized()
        s = n.orthogonal().normalized()
        t = n.cross(s)
        at = Vector(at)
        rings = [[self.bm.verts.new(at + (s * math.cos(k * math.pi / 3) + t * math.sin(k * math.pi / 3)) * r * c + n * r * h)
                  for k in range(6)] for c, h in ((1.0, -0.15), (0.75, 0.5))]
        for k in range(6):
            self.bm.faces.new((rings[0][k], rings[0][(k + 1) % 6], rings[1][(k + 1) % 6], rings[1][k]))
        self.bm.faces.new(rings[1])
        self.bm.faces.new(list(reversed(rings[0])))

    def leaf(self, at, along, size, width=0.62, fold=0.25):
        d = Vector(along).normalized()
        s = d.cross(Vector((self.p.rng.uniform(-.6, .6), self.p.rng.uniform(-.6, .6), 1)))
        s = s.normalized() if s.length > 1e-6 else d.orthogonal().normalized()
        up = s.cross(d)
        at = Vector(at)
        mid = [at + d * size * t + up * size * 0.10 * math.sin(t * 3) for t in (0, 0.35, 0.72, 1.0)]
        for side in (-1, 1):
            e = [mid[i] + (s * side * width / 2 + up * fold * 0.3) * size * w for i, w in ((1, 1.0), (2, 0.72))]
            v = [self.bm.verts.new(x) for x in (mid[0], e[0], e[1], mid[3], mid[2], mid[1])]
            self.bm.faces.new(v if side > 0 else list(reversed(v)))

    def done(self, closed=True):
        if closed:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.p.name)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(self.p.name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(slot(self.mat))
        self.p._shade(ob, self.angle)
        self.p.objects.append(ob)
        return ob


class Bins:
    """A Batch per surface, made on first use: bins["riverside_stone"].block(...)."""

    def __init__(self, part, smooth=40):
        self.p, self.smooth, self.made = part, smooth, {}

    def __getitem__(self, mat):
        if mat not in self.made:
            self.made[mat] = Batch(self.p, mat, self.smooth)
        return self.made[mat]

    def done(self):
        for b in self.made.values():
            b.done()


def paint_faces(ob, mats, choose):
    """Gives faces a slot by position: choose(centre) returns an index into mats (index 0 is what the object has)."""
    for m in mats[1:]:
        ob.data.materials.append(slot(m))
    for f in ob.data.polygons:
        f.material_index = choose(f.center)
    return ob


def spalled(p, fn, nu, nv, size_m, mat, lost, thickness=0.02):
    """A plaster skin with pieces fallen off: lost(u, v) > 0 removes that face. fn as for Part.sheet."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    grid = {}

    def vert(i, j):
        if (i, j) not in grid:
            u, v = i / nu, j / nv
            grid[(i, j)] = bm.verts.new(fn(u, v))
        return grid[(i, j)]
    for j in range(nv):
        for i in range(nu):
            if lost((i + 0.5) / nu, (j + 0.5) / nv) > 0:
                continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            f = bm.faces.new([vert(*c) for c in q])
            for loop, (a, b) in zip(f.loops, q):
                loop[layer].uv = (a / nu * size_m[0], b / nv * size_m[1])
    rim = {v for (i, j), v in grid.items() if i in (0, nu) or j in (0, nv)}
    edge = [v for v in bm.verts if v.is_boundary and v not in rim]
    for _ in range(3):  # round the stair-stepped broken edge, never the outline of the wall itself
        new = {}
        for v in edge:
            near = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(near) == 2:
                new[v] = v.co.lerp((near[0].co + near[1].co) / 2, 0.6)
        for v, c in new.items():
            v.co = c
    me = bpy.data.meshes.new(p.name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(p.name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(slot(mat))
    mod = ob.modifiers.new("solid", "SOLIDIFY")
    mod.thickness, mod.offset = thickness, 0
    p._apply(ob)
    p._shade(ob, 50)
    p.objects.append(ob)
    return ob


def tin_sheet(p, a, b, width_dir, width, mat, wave=0.076, depth=0.009, sag=0.0):
    """One corrugated sheet from eave point a to ridge point b, its width along width_dir."""
    a, b, w = Vector(a), Vector(b), Vector(width_dir).normalized()
    up = w.cross(b - a).normalized()
    if up.z < 0:
        up = -up
    n = max(8, round(width / wave * 6))
    tilt = p.rng.uniform(-0.004, 0.004)
    lift = p.rng.uniform(0, 0.004)

    def f(u, v):
        x = u * width
        return tuple(a.lerp(b, v) + w * (x + tilt * v) + up * (depth * math.sin(2 * math.pi * x / wave) + lift - sag * math.sin(math.pi * v)))
    return p.sheet(f, n, 4, mat, (width, (b - a).length), thickness=0.0012, smooth=80)


def tin_roof(p, x0, x1, eave, ridge, mats, sheet=0.80):
    """Lapped sheets across x0..x1; eave and ridge are (y, z). mats is a weighted list."""
    n = max(1, round((x1 - x0) / (sheet - 0.06)))
    w = (x1 - x0) / n
    for i in range(n):
        lift = 0.0025 * (i % 2)
        a = (x0 + i * w - 0.0, eave[0], eave[1] + lift)
        b = (x0 + i * w - 0.0, ridge[0], ridge[1] + lift)
        tin_sheet(p, a, b, (1, 0, 0), min(w + 0.06, x1 - x0 - i * w), p.rng.choice(mats))


def upright(ob):
    """Brick courses must lie level: V follows height on every standing face, whatever the piece's longest side is."""
    me = ob.data
    uv = me.uv_layers[0].data
    for f in me.polygons:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in f.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (c.x, c.y) if ax == 2 else (c.y, c.z) if ax == 0 else (c.x, c.z)
    return ob


def level_bricks(p):
    """Applies upright() to every flat-built shell in a brick surface. Call it last."""
    for ob in p.objects:
        if ob.data.materials[0].name in ("riverside_brick_wall", "riverside_brick_ware", "riverside_brick_core", "riverside_brick_tidal"):
            upright(ob)


def arc(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(lerp(a0, a1, k / n))), cz + r * math.sin(math.radians(lerp(a0, a1, k / n)))) for k in range(n + 1)]


def angle_iron(b, a, c, size=0.06, thick=0.008):
    """An L section between two points, made of two thin blocks. b is a Batch."""
    a, c = Vector(a), Vector(c)
    d = c - a
    m = Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    b.block((0, 0, 0), (size, thick, d.length), b=0.002, grain="z", m=m)
    b.block((0, thick, 0), (thick, size, d.length), b=0.002, grain="z", m=m)


def bar(b, a, c, w, h, bevel=0.003):
    """A straight rectangular member between two points; h is the size nearest vertical."""
    a, c = Vector(a), Vector(c)
    d = c - a
    y = d.normalized()
    x = y.cross(Vector((0, 0, 1)))
    x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0))
    z = x.cross(y)
    m = Matrix((( x.x, y.x, z.x, a.x), (x.y, y.y, z.y, a.y), (x.z, y.z, z.z, a.z), (0, 0, 0, 1)))
    b.block((-w / 2, 0, -h / 2), (w / 2, d.length, h / 2), b=bevel, grain="y", m=m)
