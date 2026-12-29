"""Shapes shared by the riverside kit files. Registers no pieces.

Batch gathers many small shells (stones, bricks, planks, roots, leaves) into one mesh and writes UVs itself in metres with the
grain along V, so a piece with hundreds of parts stays quick to build."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from pwkit import Part, slot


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
        self.stain = self.bm.faces.layers.float.new("stain")  # how much darker a face is than its height says; read by grade()
        self.tone = 0.0

    # ------------------------------------------------ a rounded box, optionally subdivided so it can be worn
    def block(self, lo, hi, b=0.004, step=None, grain=None, rot=None, pivot=None, rough=0.0, freq=6.0, warp=None, m=None, skip=()):
        # skip names sides nobody can see, for example ("-z",)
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
                if ("+" if end else "-") + "xyz"[axis] in skip:
                    continue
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
                        rim = sum(abs(abs(x[1][axis]) - h[axis]) > b * .3 for x in ring) > 0
                        foot = axis != 2 and sum(x[1].z for x in ring) / 4 < -h.z + .035
                        f[self.stain] = self.tone + (1.15 if rim else 0) + (.55 if foot else 0)
                        for loop, x in zip(f.loops, ring):
                            loop[self.uv].uv = (x[1][u_axis] + du, x[1][v_axis] + dv)

    def brick(self, lo, hi, b=0.006, rough=0.003, rot=None, m=None, skip=()):
        """A brick with plain chamfers: 44 triangles. skip names hidden sides, for example ("+y",)."""
        lo, hi = Vector(lo), Vector(hi)
        h, mid = (hi - lo) / 2, (lo + hi) / 2
        t = Matrix.Translation(mid) @ (euler(rot) if rot else Matrix.Identity(4))
        t = m @ t if m is not None else t
        r = self.p.rng
        du, dv = r.random() * 3, r.random() * 3
        g = max(range(3), key=lambda i: h[i])
        c = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    s = (sx, sy, sz)
                    j = Vector([r.uniform(-rough, rough) for _ in range(3)])
                    for a in range(3):
                        q = Vector([s[i] * (h[i] - (0 if i == a else b)) for i in range(3)]) + j
                        c[s, a] = (self.bm.verts.new(t @ q), q)

        def face(ring, a):
            f = self.bm.faces.new([x[0] for x in ring])
            f[self.stain] = self.tone
            o = [i for i in range(3) if i != a]
            v = g if g in o else o[1]
            u = o[0] if o[1] == v else o[1]
            for loop, x in zip(f.loops, ring):
                loop[self.uv].uv = (x[1][u] + du, x[1][v] + dv)

        def at(a, sa, o0, s0, o1, s1):
            s = [0, 0, 0]
            s[a], s[o0], s[o1] = sa, s0, s1
            return tuple(s)
        for a in range(3):
            o0, o1 = [i for i in range(3) if i != a]
            for sa in (-1, 1):
                if ("-" if sa < 0 else "+") + "xyz"[a] in skip:
                    continue
                face([c[at(a, sa, o0, i, o1, j), a] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], a)
            for i in (-1, 1):  # the four long chamfers parallel to a
                for j in (-1, 1):
                    p, q = at(a, -1, o0, i, o1, j), at(a, 1, o0, i, o1, j)
                    face([c[p, o0], c[q, o0], c[q, o1], c[p, o1]], o0)
        for s in {k[0] for k in c}:
            face([c[s, 0], c[s, 1], c[s, 2]], 2)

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

    def leaf(self, at, along, size, width=0.55, fold=0.25, atlas=None, up=None):
        """One leaf cut to the outline of a scanned leaf: 8 triangles, mapped on the 0..1 sheet of its surface."""
        r = self.p.rng
        d = Vector(along).normalized()
        s = d.cross(Vector(up) if up else Vector((r.uniform(-.6, .6), r.uniform(-.6, .6), 1)))
        s = s.normalized() if s.length > 1e-6 else d.orthogonal().normalized()
        n = s.cross(d)
        at = Vector(at)
        cx, tip, base, half, shape = r.choice(atlas or OVAL)
        droop = r.uniform(.05, .28)
        rows = []
        for t, w in shape:
            mid = at + d * size * t - n * size * droop * t * t
            v = (440 - (base + (tip - base) * t)) / 440
            if w == 0:
                rows.append([(self.bm.verts.new(mid), (cx / 440, v))])
                continue
            e = size * width * .5 * w
            rows.append([(self.bm.verts.new(mid + s * k * e + n * abs(k) * e * fold), ((cx + k * half * .93 * w) / 440, v)) for k in (-1, 0, 1)])
        for a, b in zip(rows, rows[1:]):
            if len(a) == 1 or len(b) == 1:
                one, three = (a[0], b) if len(a) == 1 else (b[0], a)
                quads = [(one, three[0], three[1]), (one, three[1], three[2])]
                if len(b) == 1:
                    quads = [tuple(reversed(q)) for q in quads]
            else:
                quads = [(a[0], b[0], b[1], a[1]), (a[1], b[1], b[2], a[2])]
            for q in quads:
                f = self.bm.faces.new([x[0] for x in q])
                for loop, x in zip(f.loops, q):
                    loop[self.uv].uv = x[1]

    def blade(self, at, along, size, width=.005, atlas=None):
        """A grass blade that arches over: 5 triangles, coloured from the middle of a scanned leaf."""
        d, z = Vector(along).normalized(), Vector((0, 0, -1))
        s = d.cross(z)
        s = s.normalized() if s.length > 1e-6 else Vector((1, 0, 0))
        cx, tip, base, half, _ = self.p.rng.choice(atlas or OVAL)
        u0, prev = cx + half * self.p.rng.uniform(-.5, .2), None
        for t, w in ((0, 1), (.4, .9), (.75, .55), (1, 0)):
            q = Vector(at) + d * size * t + z * size * .55 * t * t
            v = (440 - lerp(base - 20, tip + 25, t)) / 440
            ring = [(self.bm.verts.new(q + s * k * width * w / 2), ((u0 + k * 3 * w) / 440, v)) for k in ((-1, 1) if w else (0,))]
            if prev:
                loopv = [prev[0], prev[1]] + list(reversed(ring))
                f = self.bm.faces.new([x[0] for x in loopv])
                for loop, x in zip(f.loops, loopv):
                    loop[self.uv].uv = x[1]
            prev = ring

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


# Single leaves on two scanned sheets, measured in 440ths of the sheet: midrib x, tip y, base y, half width, outline.
_OV = ((0, .10), (.28, .80), (.60, 1.0), (.85, .55), (1, 0))
_HT = ((0, 0), (.13, .92), (.34, 1.0), (.66, .52), (1, 0))
OVAL = [(36, 14, 168, 26, _OV), (111, 14, 165, 37, _OV), (257, 24, 153, 27, _OV), (333, 16, 172, 25, _OV), (125, 262, 422, 28, _OV), (216, 272, 425, 28, _OV)]
HEART = [(75, 144, 262, 57, _HT), (272, 276, 396, 52, _HT), (182, 63, 152, 38, _HT), (231, 171, 249, 25, _HT)]


class Bins:
    """A Batch per surface, made on first use: bins["riverside_stone"].block(...)."""

    def __init__(self, part, smooth=40):
        self.p, self.smooth, self.made = part, smooth, {}

    def __getitem__(self, mat):
        if mat not in self.made:
            self.made[mat] = Batch(self.p, mat, self.smooth)
        return self.made[mat]

    def done(self):
        return [b.done(closed=not b.mat.startswith("riverside_leaf")) for b in self.made.values() if len(b.bm.faces)]


def paint_faces(ob, mats, choose):
    """Gives faces a slot by position: choose(centre) returns an index into mats (index 0 is what the object has)."""
    for m in mats[1:]:
        ob.data.materials.append(slot(m))
    for f in ob.data.polygons:
        f.material_index = choose(f.center)
    return ob


def scan_uv(ob, tile=3.0, shift=0.0):
    """The scanned brick is a "prop" surface: its material does not divide by a tile size, so the mesh UVs do. Call once per shell."""
    for q in ob.data.uv_layers[0].data:
        q.uv = ((q.uv[0] + shift) / tile, q.uv[1] / tile)
    return ob


def grade(ob, mats, value, dither=.30):
    """Stains a surface by position. mats run from clean to darkest on one texture, in small steps, so they read as a blend;
    value(point, normal) is a place in that list, the face's own "stain" is added and fine noise breaks up the edges. The mesh is
    cut along each step, so a stain has a wandering edge and never a stair of faces. Scanned brick is left uncut."""
    me = ob.data
    brick = mats[0] in ("riverside_brick_wall", "riverside_brick_ware")
    bm = bmesh.new()
    bm.from_mesh(me)
    own = bm.faces.layers.float.get("stain")

    def at(c, n):
        fine = nz(c.x * 23, c.y * 23, c.z * 23) if brick else 0  # finer than the stone's mesh: it would cut angular chips
        return value(c, n) + dither * (1.6 * nz(c.x * (9 if brick else 4.5), c.y * (9 if brick else 4.5), c.z * (9 if brick else 4.5)) + fine)
    if brick:
        for f in bm.faces:
            f.material_index = int(clamp(round(at(f.calc_center_median(), f.normal)), 0, len(mats) - 1))
    else:
        val = {v: at(v.co, v.normal) + (sum(f[own] for f in v.link_faces) / len(v.link_faces) if own and v.link_faces else 0) for v in bm.verts}
        for k in range(len(mats) - 1):
            step, new = k + .5, set()
            for e in list(bm.edges):
                a, b = e.verts
                if (val[a] - step) * (val[b] - step) < 0:
                    _, v = bmesh.utils.edge_split(e, a, clamp((step - val[a]) / (val[b] - val[a]), .06, .94))
                    val[v] = step
                    new.add(v)
            for f in list(bm.faces):
                on = [v for v in f.verts if v in new]
                if len(on) in (2, 4) and not bm.edges.get(on[:2]):
                    bmesh.utils.face_split(f, on[0], on[1])
        for f in bm.faces:
            f.material_index = int(clamp(round(sum(val[v] for v in f.verts) / len(f.verts)), 0, len(mats) - 1))
    if own:
        bm.faces.layers.float.remove(own)
    bm.to_mesh(me)
    bm.free()
    chosen = [f.material_index for f in me.polygons]
    me.materials.clear()  # this also resets every face to slot 0
    for m in mats:
        me.materials.append(slot(m))
    me.polygons.foreach_set("material_index", chosen)
    if brick:
        scan_uv(ob, shift=len(me.polygons) % 97 * .031)  # another stretch of the scan for every shell; courses stay level
    else:
        Part._shade(Part("shade"), ob, 40)
    return ob


def cells(p, ob, *cuts):
    """Slices a big flat shell on a grid so grade() has faces to work on: cuts are (axis 0..2, step)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for axis, step in cuts:
        lo, hi = min(v.co[axis] for v in bm.verts), max(v.co[axis] for v in bm.verts)
        n = max(1, round((hi - lo) / step))
        no = Vector([1.0 if i == axis else 0.0 for i in range(3)])
        for k in range(1, n):
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=no * (lo + (hi - lo) * k / n + .0007), plane_no=no, dist=.0004)
    bm.to_mesh(ob.data)
    bm.free()
    p._shade(ob, 40)
    return ob


def spalled(p, fn, nu, nv, size_m, mat, lost, thickness=0.02, out=(0, -1, 0), wrap=False, scratch="riverside_scratch_coat", cracks=0, stain=None):
    """A plaster skin with pieces broken off. fn(u, v) is the wall surface it is bedded on and out its outward direction (a vector or
    a function of the point). Lost faces leave angular edges; the skin varies in thickness, thins at the broken lip and turns down
    into the masonry, and a rough undercoat shows a hand's width beyond it. stain is (list of slots, value) for grade()."""
    r = p.rng
    out = out if callable(out) else (lambda c, o=Vector(out): o)
    seed = r.random() * 60

    def swell(c):
        return 1 + .45 * nz(c.x * 1.7 + seed, c.y * 1.7, c.z * 1.7) + .16 * nz(c.x * 8, c.y * 8 + seed, c.z * 8)

    def layer(limit, thick, name, keep=None, lip=.42):
        bm = bmesh.new()
        lay = bm.loops.layers.uv.new("UVMap")
        grid = {}

        def vert(i, j):
            i = i % nu if wrap else i
            if (i, j) not in grid:
                ju = 0 if (i in (0, nu) and not wrap) else .36 * r.uniform(-1, 1)
                jv = 0 if j in (0, nv) else .36 * r.uniform(-1, 1)
                u, v = (i + ju) / nu, (j + jv) / nv
                grid[i, j] = (bm.verts.new(fn(u, v)), u, v)
            return grid[i, j]
        for j in range(nv):
            for i in range(nu):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                for tri in ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3)):
                    w = [vert(*q[k]) for k in tri]
                    um = [x[1] + (1 if wrap and q[k][0] == nu else 0) for x, k in zip(w, tri)]
                    mu, mv = sum(um) / 3 % 1.0001, sum(x[2] for x in w) / 3
                    val = lost(mu, mv)
                    if val > limit or keep and keep(val):
                        continue
                    f = bm.faces.new([x[0] for x in w])
                    for loop, a, x in zip(f.loops, um, w):
                        loop[lay].uv = (a * size_m[0], x[2] * size_m[1])
        for _ in range(3):  # no lone teeth: a triangle hanging on by one side falls too
            loose = [f for f in bm.faces if sum(e.is_boundary for e in f.edges) >= 2]
            bmesh.ops.delete(bm, geom=loose, context="FACES_ONLY")
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        rim = {v[0] for (i, j), v in grid.items() if v[0].is_valid and (j in (0, nv) or not wrap and i in (0, nu))}
        edges = [e for e in bm.edges if e.is_boundary]
        broken = {v for e in edges for v in e.verts} - rim
        ease = {}
        for v in broken:
            near = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(near) == 2:
                ease[v] = v.co.lerp((near[0] + near[1]) / 2, r.uniform(.15, .6))
        for v, c in ease.items():
            v.co = c
        foot = {}
        for v in list(bm.verts):
            n = Vector(out(v.co)).normalized()
            t = thick * swell(v.co)
            foot[v] = v.co - n * .006
            v.co += n * t * (r.uniform(lip * .6, lip * 1.5) if v in broken else 1)
        low = {}
        for e in edges:  # the broken edge turns down into the masonry
            f = e.link_faces[0]
            a, c = e.verts
            for loop in f.loops:
                if loop.edge == e:
                    a, c = loop.vert, loop.link_loop_next.vert
            for v in (a, c):
                if v not in low:
                    low[v] = bm.verts.new(foot[v])
            g = bm.faces.new((c, a, low[a], low[c]))
            for loop, src, drop in zip(g.loops, (c, a, a, c), (0, 0, .02, .02)):
                loop[lay].uv = next(x for x in src.link_loops if x.face == f)[lay].uv + Vector((0, drop))
        me = bpy.data.meshes.new(p.name)
        bm.normal_update()
        up = [f for f in bm.faces if len(f.verts) == 3]
        if up and sum(f.normal.dot(Vector(out(f.calc_center_median()))) for f in up[:50]) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(p.name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(slot(name))
        p._shade(ob, 38)
        p.objects.append(ob)
        return ob
    ob = layer(0, thickness, mat)
    if stain and len(ob.data.polygons):
        grade(ob, *stain)
    if scratch:
        layer(.075, thickness * .22, scratch, keep=lambda v: v < -.16, lip=.3)
    if cracks:
        crack_lines(p, fn, out, lost, cracks, size_m, lambda c: thickness * swell(c) + .0008)
    return ob


def crack_lines(p, fn, out, lost, n, size_m, lift):
    """Hairline cracks: dark ribbons one to three millimetres wide that wander over sound plaster and fork."""
    b, r = Batch(p, "riverside_crack"), p.rng
    todo = []
    for _ in range(n * 30):
        if len(todo) >= n:
            break
        u, v = r.random(), r.random()
        if -.22 < lost(u, v) < -.02:
            todo.append((u, v, r.uniform(0, 2 * math.pi), r.uniform(.0014, .0030), r.randrange(8, 24)))
    while todo:
        u, v, a, w, steps = todo.pop()
        prev = None
        for k in range(steps + 1):
            if not (.01 < u < .99 and .01 < v < .99) or lost(u, v) > -.015:
                break
            c = Vector(fn(u, v))
            o = Vector(out(c)).normalized()
            q = Vector(fn(clamp(u + .004 * math.cos(a) / size_m[0] * 3), clamp(v + .004 * math.sin(a) / size_m[1] * 3))) - c
            side = q.cross(o)
            if side.length < 1e-7:
                break
            side = side.normalized() * w * (1 - k / (steps + 1)) / 2
            t = lift(c)
            ring = (b.bm.verts.new(c + o * t + side), b.bm.verts.new(c + o * t - side))
            if prev:
                b.bm.faces.new((prev[0], ring[0], ring[1], prev[1]))
            prev = ring
            a += r.uniform(-.75, .75)
            u, v = u + .032 * math.cos(a) / size_m[0], v + .032 * math.sin(a) / size_m[1]
            if r.random() < .06 and k > 3:
                todo.append((u, v, a + r.choice((-1, 1)) * r.uniform(.6, 1.3), w * .7, r.randrange(4, 10)))
    if len(b.bm.faces):
        b.done(closed=False)
    else:
        b.bm.free()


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
        if ob.data.materials[0].name in ("riverside_brick_core",):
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
