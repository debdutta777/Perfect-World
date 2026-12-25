"""Shapes the home family needs beyond pwkit: swept strips, lofts, soft bodies, cloth with woven patterns and folded cloth.

Every helper takes the Part first, appends one shell to it and returns the Blender object, exactly like the methods of
pwkit.Part. Numbers are metres."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

import pwkit
from pwkit import slot

TAU = 2 * math.pi


class _Parked(list):
    """Finished shells leave the scene until the piece is joined. Applying a modifier re-evaluates everything still in the
    scene, so without this a shelf of eighty books takes minutes instead of seconds."""
    def append(self, ob):
        super().append(ob)
        bpy.context.scene.collection.objects.unlink(ob)


def piece(name, **info):
    """pwkit.piece for pieces made of many small shells."""
    def wrap(fn):
        def run(p):
            p.objects = _Parked()
            fn(p)
            for ob in p.objects:
                bpy.context.scene.collection.objects.link(ob)
        return pwkit.piece(name, **info)(run)
    return wrap


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def wob(*co, f=1.0, seed=0.0):
    """Smooth noise in about -1..1 at frequency f (cycles per metre)."""
    v = [c * f for c in co] + [0.0] * (3 - len(co))
    return noise.noise(Vector((v[0] + seed * 7.31, v[1] - seed * 3.17, v[2] + seed)))


# ------------------------------------------------------------ outlines and paths
def rrect(w, h, r, k=4, cx=0.0, cy=0.0):
    """A rounded rectangle as a counter-clockwise list of points."""
    r = min(r, w / 2 - 1e-5, h / 2 - 1e-5)
    out = []
    for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k)
            out.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)))
    return out


def ring(r, n=16, ry=None):
    return [(r * math.cos(TAU * i / n), (r if ry is None else ry) * math.sin(TAU * i / n)) for i in range(n)]


def bend(points, r, k=6):
    """Rounds the corners of a 3D polyline: bent pipe, bent rod, a fold line."""
    pts = [Vector(q) for q in points]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = (a - b), (c - b)
        cut = min(r, u.length * 0.49, v.length * 0.49)
        p0, p1 = b + u.normalized() * cut, b + v.normalized() * cut
        out += [(p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t) for t in (i / k for i in range(k + 1))]
    return out + [pts[-1]]


def along(points):
    """Arc-length parameterisation of a polyline: returns f(t in 0..1) -> Vector, and the length."""
    pts = [Vector(q) for q in points]
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + (b - a).length)

    def f(t):
        s = max(0.0, min(1.0, t)) * run[-1]
        for i in range(1, len(run)):
            if s <= run[i] or i == len(run) - 1:
                seg = run[i] - run[i - 1]
                return pts[i - 1].lerp(pts[i], (s - run[i - 1]) / seg if seg > 1e-9 else 0.0)
    return f, run[-1]


# ------------------------------------------------------------ shells
def _paint(ob, mats, index):
    """Gives polygon i the slot mats[index[i]]. Only valid when no bevel changed the polygon order."""
    if len(mats) > 1:
        for m in mats[1:]:
            ob.data.materials.append(slot(m))
        ob.data.polygons.foreach_set("material_index", index)


def loft(p, rings, mat, caps=(True, True), closed=False, smooth=50, pick=None, bevel=0.0):
    """Skins equal-count rings of points. pick(i, j) -> slot name for the face at ring step j, segment i."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    rows = [[bm.verts.new(q) for q in r] for r in rings]
    n, mats, index = len(rows[0]), [], []

    def name(i, j):
        m = pick(i, j) if pick else mat
        if m not in mats:
            mats.append(m)
        return mats.index(m)
    if pick:
        mats.append(mat)
    big = max(rings, key=lambda r: sum((Vector(a) - Vector(b)).length for a, b in zip(r, r[1:])))
    us = [0.0]
    for i in range(n):
        us.append(us[-1] + (Vector(big[i]) - Vector(big[(i + 1) % n])).length)
    vs = [0.0]
    for a, b in zip(rings, rings[1:] + [rings[0]]):
        vs.append(vs[-1] + sum((Vector(a[i]) - Vector(b[i])).length for i in range(0, n, max(1, n // 6))) / len(range(0, n, max(1, n // 6))))
    for j in range(len(rows) if closed else len(rows) - 1):
        for i in range(n):
            a, b = rows[j], rows[(j + 1) % len(rows)]
            f = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            for loop, uv in zip(f.loops, ((us[i], vs[j]), (us[i + 1], vs[j]), (us[i + 1], vs[j + 1]), (us[i], vs[j + 1]))):
                loop[layer].uv = uv
            index.append(name(i, j))
    if not closed:
        for on, row in ((caps[0], rows[0]), (caps[1], rows[-1])):
            if on:
                f = bm.faces.new(row)
                nrm = f.normal if f.normal.length else Vector((0, 0, 1))
                f.normal_update()
                ax = max(range(3), key=lambda k: abs(f.normal[k]))
                o = [k for k in range(3) if k != ax]
                for loop in f.loops:
                    loop[layer].uv = (loop.vert.co[o[0]], loop.vert.co[o[1]])
                index.append(name(0, 0 if row is rows[0] else len(rows) - 2))
    ob = p._add(bm, mats[0] if mats else mat, bevel, 2, smooth, None, None, None, 0.0)
    if pick:
        _paint(ob, mats, index)
    return ob


def sweep(p, points, profile, mat, up=(0, 0, 1), closed=False, smooth=40, mitre=False, grow=None, caps=(True, True), pick=None):
    """Sweeps a 2D profile [(side, up), ...] along points. up is a vector, or a function of the point index.
    grow(t) -> scale of the profile, for tapers."""
    pts = [Vector(q) for q in points]
    n, rings = len(pts), []
    side = Vector((1, 0, 0))
    for i, q in enumerate(pts):
        prev = pts[i - 1] if (i or closed) else None
        nxt = pts[(i + 1) % n] if (i < n - 1 or closed) else None
        a = (q - prev).normalized() if prev is not None else None
        b = (nxt - q).normalized() if nxt is not None else None
        t = (a + b).normalized() if a is not None and b is not None and (a + b).length > 1e-6 else (b or a)
        u = Vector(up(i) if callable(up) else up)
        s = t.cross(u)
        side = s.normalized() if s.length > 1e-5 else side
        nn = side.cross(t).normalized()
        k = 1.0
        if mitre and a is not None and b is not None:
            k = 1.0 / max(0.35, math.cos(a.angle(b) / 2))
        g = grow(i / max(1, n - 1)) if grow else 1.0
        rings.append([q + side * (x * k * g) + nn * (y * g) for x, y in profile])
    return loft(p, rings, mat, caps=caps, closed=closed, smooth=smooth, pick=pick)


def ribbon(p, points, width, thick, mat, up=(0, 0, 1), **kw):
    """A flat strap with softened edges."""
    return sweep(p, points, rrect(width, thick, thick * 0.48, 2), mat, up=up, **kw)


def member(p, a, b, s0, s1, mat, bevel=0.003, segments=2, grain="z", face=0.0):
    """A straight, optionally tapered timber from a to b. s0 and s1 are (width, depth) at each end; face turns it about its axis."""
    a, b = Vector(a), Vector(b)
    length = (b - a).length
    bm = bmesh.new()
    vs = [bm.verts.new((sx * s[0] / 2, sy * s[1] / 2, z)) for z, s in ((0, s0), (length, s1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])
    ob = p._add(bm, mat, bevel, segments, 40, "box", grain, None, 0.0)
    q = Vector((0, 0, 1)).rotation_difference(b - a).to_matrix().to_4x4()
    ob.data.transform(Matrix.Translation(a) @ q @ Matrix.Rotation(math.radians(face), 4, "Z"))
    return ob


def rounded(p, half, r, mat, at=(0, 0, 0), step=0.03, k=3, shape=None, pick=None, smooth=80, rot=None, grain=None):
    """A box with truly rounded edges and enough points to be dented: mattress, bag, cushion, moulded plastic.
    step is the point spacing, one number or one per axis; shape(Vector) -> Vector edits it in local space; pick(centre, normal) -> slot name colours it."""
    r = min(r, min(half) * 0.999)
    axes = []
    steps = step if isinstance(step, tuple) else (step,) * 3
    for h, st in zip(half, steps):
        q = r
        core = 2 * (h - q)
        n = max(1, round(core / st))
        axes.append([-h + q * i / k for i in range(k)] + [-(h - q) + core * i / n for i in range(n + 1)] + [h - q + q * (i + 1) / k for i in range(k)])
    bm = bmesh.new()
    verts, faces_info = {}, []

    def vert(i, j, l):
        key = (i, j, l)
        if key not in verts:
            q = Vector((axes[0][i], axes[1][j], axes[2][l]))
            inner = Vector([max(-(h - r), min(h - r, c)) for h, c in zip(half, q)])
            if (q - inner).length > 1e-9:
                q = inner + (q - inner).normalized() * r
            verts[key] = (bm.verts.new(q), q.copy())
        return verts[key]
    n = [len(a) - 1 for a in axes]
    for ax in range(3):
        b, c = (ax + 1) % 3, (ax + 2) % 3
        for end in (0, n[ax]):
            for i in range(n[b]):
                for j in range(n[c]):
                    quad = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        key = [0, 0, 0]
                        key[ax], key[b], key[c] = end, i + di, j + dj
                        quad.append(vert(*key))
                    f = bm.faces.new([q[0] for q in quad])
                    f.normal_update()
                    nn = Vector((0, 0, 0))
                    nn[ax] = 1 if end else -1
                    faces_info.append((sum((q[1] for q in quad), Vector()) / 4, nn))
    if shape:
        for v, q in verts.values():
            v.co = shape(q)
    mats = [mat]
    index = []
    if pick:
        for c, nn in faces_info:
            m = pick(c, nn)
            if m not in mats:
                mats.append(m)
            index.append(mats.index(m))
    ob = p._add(bm, mat, 0.0, 2, smooth, "box", grain, None, 0.0)
    if pick:
        _paint(ob, mats, index)
    m = Matrix.Translation(Vector(at))
    if rot:
        m = m @ Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ Matrix.Rotation(math.radians(rot[0]), 4, "X")
    ob.data.transform(m)
    return ob


def cloth(p, fn, nu, nv, mat, size, thickness=0.002, pick=None, keep=None, smooth=80):
    """A free surface with thickness. pick(x, y) in metres along the cloth -> slot name, so stripes and motifs are woven
    into the mesh; keep(u, v) -> False cuts a hole."""
    bm = bmesh.new()
    grid = [[bm.verts.new(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    layer = bm.loops.layers.uv.new("UVMap")
    mats = [mat]
    for j in range(nv):
        for i in range(nu):
            u, v = (i + 0.5) / nu, (j + 0.5) / nv
            if keep and not keep(u, v):
                continue
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for loop, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[layer].uv = (a / nu * size[0], b / nv * size[1])
            if pick:
                m = pick(u * size[0], v * size[1])
                if m not in mats:
                    mats.append(m)
                f.material_index = mats.index(m)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    me = bpy.data.meshes.new(p.name)
    for m in mats:
        me.materials.append(slot(m))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(p.name, me)
    bpy.context.scene.collection.objects.link(ob)
    if thickness:
        mod = ob.modifiers.new("solid", "SOLIDIFY")
        mod.thickness, mod.offset = thickness, 0
        p._apply(ob)
    p._shade(ob, smooth)
    p.objects.append(ob)
    return ob


def folded(p, w, d, layers, pitch, mat, at=(0, 0, 0), rot=0.0, pick=None, nx=26, fill=0.8, seed=0.0, sag=0.003):
    """Cloth folded back and forth into a flat stack; the fold loops show at the front and back. pitch is the layer height.
    No layer lies exactly on the one below: each is shifted and turned a little, and the pile slumps toward its corners."""
    path, layer_of = [], []
    y0, y1 = -d / 2 + pitch / 2, d / 2 - pitch / 2
    for i in range(layers):
        z = pitch * (i + 0.5)
        a, b = (y0, y1) if i % 2 == 0 else (y1, y0)
        slip = 0.006 * wob(i * 0.77, 0.3, seed=seed + 11)
        a, b = a - abs(slip) * (1 if a > 0 else -1), b - abs(0.7 * slip + 0.002) * (1 if b > 0 else -1)
        path += [Vector((0, lerp(a, b, t / 8), z)) for t in range(9)]
        layer_of += [i] * 9
        if i < layers - 1:
            s = 1 if i % 2 == 0 else -1
            path += [Vector((0, b + s * pitch * 0.62 * math.sin(math.pi * t / 8), z + pitch / 2 - pitch / 2 * math.cos(math.pi * t / 8))) for t in range(1, 8)]
            layer_of += [i + t / 8 for t in range(1, 8)]
    n = len(path) - 1
    _, length = along(path)
    top = layers * pitch

    def fn(u, v):
        k = v * n
        i = min(n - 1, int(k))
        q = path[i].lerp(path[i + 1], k - i)
        lay = lerp(layer_of[i], layer_of[i + 1], k - i)
        a = 2 * (u - 0.5)
        b = 2 * q.y / d
        x = a * w / 2 * (1 - 0.016 * (0.5 + 0.5 * wob(lay * 0.9, seed=seed + 5))) + 0.005 * wob(lay * 0.7, seed=seed + 7)
        slump = 1 - 0.13 * abs(a) ** 5 - 0.07 * abs(b) ** 6 * abs(a) ** 2
        z = q.z * slump - sag * (q.z / top) * (0.8 + wob(x, q.y, f=6, seed=seed + 1)) + 0.10 * pitch * wob(x, q.y, lay * 0.05, f=16, seed=seed + 2)
        y = q.y + 0.0045 * wob(x, lay * 0.05, f=9, seed=seed + 3) * abs(b)
        return (x + 0.0014 * wob(q.y, lay * 0.1, f=24, seed=seed), y, max(pitch * fill * 0.5, z))
    ob = cloth(p, fn, nx, n, mat, (w, length), pitch * fill, pick=pick)
    p.move(ob, at, rot_z=rot)
    return ob


def grommet_screw(p, at, axis, r=0.004, mat="steel_bare"):
    """A domed screw head with its axis pointing out of the surface."""
    a, d = Vector(at), Vector(axis).normalized()
    return p.cylinder(a - d * 0.001, a + d * r * 0.55, r, mat, radius_top=r * 0.62, sides=12, bevel=0.0004)


def turned(p, a, b, profile, mat, sides=20, smooth=50):
    """A lathe-turned member between two points. profile is [(radius, t in 0..1), ...]."""
    a, b = Vector(a), Vector(b)
    length = (b - a).length
    ob = p.lathe([(0.0001, 0.0)] + [(r, t * length) for r, t in profile] + [(0.0001, length)], mat, sides=sides, smooth=smooth)
    ob.data.transform(Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(b - a).to_matrix().to_4x4())
    return ob


def spin(p, obs, at, axis="X", deg=90):
    """Turns finished shells about a world axis through a point."""
    m = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-Vector(at))
    for ob in obs if isinstance(obs, (list, tuple)) else [obs]:
        ob.data.transform(m)


# ------------------------------------------------------------ woven patterns, all pick(x, y) functions
def stripes(bands, base):
    """bands: [(start, end, slot), ...] in metres across the cloth, repeated by the caller if wanted."""
    def pick(x, _y):
        for a, b, m in bands:
            if a <= x < b:
                return m
        return base
    return pick


def booti(size, cells, base, border, motif, heart, pitch=(10, 7)):
    """A block-print bedcover: two border lines and staggered small four-leaf sprigs. cells is the cloth's (nu, nv), so every
    motif falls on whole quads and prints crisply."""
    nx, ny = cells

    def pick(x, y):
        i, j = int(x / size[0] * nx), int(y / size[1] * ny)
        e = min(i, nx - 1 - i, j, ny - 1 - j)
        if e in (1, 3, 4):
            return border
        if e < 7:
            return base
        row = j // pitch[1]
        a = (i + (pitch[0] // 2 if row % 2 else 0)) % pitch[0] - pitch[0] // 2
        b = j % pitch[1] - pitch[1] // 2
        if a == 0 and b == 0:
            return heart
        return motif if abs(a) == 1 and abs(b) == 1 else base
    return pick
