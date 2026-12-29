"""Helpers for the north facade family. Registers no pieces.

How the recess works (all window pieces): y = 0 is the wall face. The clear opening is width x height. The wall needs a hole
2 cm larger on each side; the piece brings its own plaster reveal, joinery set 18 cm back, and a dark room behind it."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

STUCCO, MOSSY = "northfacade_stucco", "northfacade_stucco_mossy"
IRON, RUST = "northfacade_iron_enamel", "northfacade_iron_rust"
DARK = "northfacade_room_dark"
RECESS, REVEAL_BACK = 0.18, 0.25


# ------------------------------------------------------------ sweeps
def sweep(p, path, prof, mat, plane="xy", side=1, closed=False, at=0.0, smooth=35, wear=0.0, bevel=0.0, step=0.12, scale=None, fade=True):
    """Runs a closed profile along a 2D path with true mitres.
    plane 'xy': path is a plan line, profile is (outward, z); walking +X the outward side is -Y.
    plane 'xz': path is drawn on the elevation, profile is (sideways, towards the viewer); side=-1 turns the sideways direction.
    `wear` moves points by a slow noise, fading to nothing at open ends so modules still meet."""
    pts = [Vector(q) for q in path]
    n = len(pts)
    segs = [(pts[(i + 1) % n] - pts[i]).normalized() for i in range(n if closed else n - 1)]
    nor = [Vector((d.y, -d.x)) * side for d in segs]
    stations = []                                            # (point, mitre vector, distance along)
    dist = 0.0
    for i in range(n):
        a = nor[i - 1] if (closed or i > 0) else nor[0]
        b = nor[i] if i < len(nor) else nor[-1]
        m = (a + b) / max(0.25, 1 + a.dot(b))
        stations.append((pts[i], m, dist))
        if i < len(segs):
            q = pts[(i + 1) % n]
            length = (q - pts[i]).length
            cuts = int(length / step) if wear else 0
            for k in range(1, cuts):
                stations.append((pts[i].lerp(q, k / cuts), nor[i], dist + length * k / cuts))
            dist += length
    total = dist
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    run, off, along, phase = [0.0], p.rng.random(), p.rng.random(), p.rng.random() * 40
    k = len(prof)
    for i in range(k):
        run.append(run[-1] + math.dist(prof[i], prof[(i + 1) % k]))
    rings = []
    for q, m, s in stations:
        f = 1.0 if closed or not fade else min(1.0, s / 0.10, (total - s) / 0.10)
        r = scale(s / total) if scale else 1.0
        ring = []
        for o, h in prof:
            if wear and f > 0:
                v = noise.noise_vector((s * 2.7 + phase, o * 7, h * 7)) * wear * f + noise.noise_vector((s * 17 + phase, o * 21, h * 21)) * wear * 0.35 * f
                o, h = o + v.x, h + v.y
            w = q + m * o * r
            ring.append(bm.verts.new((w.x, w.y, at + h * r) if plane == "xy" else (w.x, at - h * r, w.y)))
        rings.append((ring, s))
    if closed:
        rings.append((rings[0][0], total))
    for (ra, sa), (rb, sb) in zip(rings, rings[1:]):
        for i in range(k):
            j = (i + 1) % k
            f = bm.faces.new((ra[i], ra[j], rb[j], rb[i]))
            for loop, uv in zip(f.loops, ((run[i], sa), (run[i + 1], sa), (run[i + 1], sb), (run[i], sb))):
                loop[layer].uv = (uv[0] + off, uv[1] + along)
    if not closed:
        for ring, _ in (rings[0], rings[-1]):
            f = bm.faces.new(ring)
            for loop, q in zip(f.loops, prof):
                loop[layer].uv = q
            f.normal_update()                                 # without it a hollow outline is filled straight across
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return outward(p, p._add(bm, mat, bevel, 2, smooth, None, None, None, 0.0), smooth)


def outward(p, ob, smooth=35):
    me, vol = ob.data, 0.0
    for poly in me.polygons:
        vs = [me.vertices[i].co for i in poly.vertices]
        vol += sum(vs[0].dot(vs[i].cross(vs[i + 1])) for i in range(1, len(vs) - 1))
    if vol < 0:
        me.flip_normals()
        p._shade(ob, smooth)
    return ob


def ribbon(p, pts, width, thick, mat, y=0.0, closed=False, taper=None):
    """A flat cast or forged bar bent on the elevation: scrolls, rings, hearts."""
    w, t, c = width / 2, thick / 2, min(width, thick) * 0.24
    prof = [(-w + c, -t), (w - c, -t), (w, -t + c), (w, t - c), (w - c, t), (-w + c, t), (-w, t - c), (-w, -t + c)]
    return sweep(p, pts, prof, mat, plane="xz", at=y, closed=closed, smooth=50, scale=taper)


def spiral(cx, cz, r0, r1, a0, turns, n=26):
    out = []
    for i in range(n + 1):
        t = i / n
        a, r = math.radians(a0) + turns * 2 * math.pi * t, r0 + (r1 - r0) * t ** 0.8
        out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def circle(cx, cz, r, n=22):
    return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def clone(p, obs, offset=(0, 0, 0), matrix=None):
    """Copies finished shells: repeated slats, balusters and bricks cost nothing to model again."""
    m = matrix if matrix is not None else Matrix.Translation(Vector(offset))
    made = []
    for ob in obs if isinstance(obs, (list, tuple)) else [obs]:
        me = ob.data.copy()
        me.transform(m)
        new = bpy.data.objects.new(p.name, me)
        bpy.context.scene.collection.objects.link(new)
        p.objects.append(new)
        made.append(new)
    return made


def turn(p, obs, m):
    for ob in obs if isinstance(obs, (list, tuple)) else [obs]:
        ob.data.transform(m)


def rot(axis, deg, pivot=(0, 0, 0)):
    v = Vector(pivot)
    return Matrix.Translation(v) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-v)


def bar(p, a, b, w, t, mat, bevel=0.0012):
    """A flat bar between two points, width w across, thickness t towards the viewer."""
    a, b = Vector(a), Vector(b)
    d = b - a
    ob = p.box((-w / 2, -t / 2, 0), (w / 2, t / 2, d.length), mat, bevel=bevel, segments=1, grain="z")
    x = Vector((0, 1, 0)).cross(d.normalized())
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    z = d.normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    ob.data.transform(Matrix.Translation(a) @ m)
    return ob


def bolt(p, at, r=0.007, h=0.005, mat="iron_dark", axis=(0, -1, 0)):
    a = Vector(at)
    return p.cylinder(a, a + Vector(axis) * h, r, mat, sides=10, bevel=0.001)


# ------------------------------------------------------------ openings
def opening(w, h, kind="rect", rise=0.0, x=0.0, z=0.0, n=20):
    """Outline from the left foot over the head to the right foot. Heights include the arch."""
    a = w / 2
    if kind == "rect":
        q = [(-a, 0), (-a, h), (a, h), (a, 0)]
    else:
        rise = a if kind == "round" else rise
        r = (a * a + rise * rise) / (2 * rise)
        t = math.degrees(math.asin(min(1.0, a / r)))
        q = [(-a, 0)] + arc(0, h - r, r, 90 + t, 90 - t, n) + [(a, 0)]
    return [(x + u, z + v) for u, v in q]


def down(path, by=0.034):
    """Lets the plaster run into the sloping sill instead of stopping at z = 0."""
    return [(path[0][0], path[0][1] - by), *path[1:-1], (path[-1][0], path[-1][1] - by)]


def reveal(p, path, mat=STUCCO, proud=False):
    """The plaster lining of the hole, 4 cm thick, from the wall face to the back of the frame."""
    f = 0.004 if proud else -0.005
    return sweep(p, down(path), [(0.0, -REVEAL_BACK), (0.0, f - 0.008), (0.006, f), (0.040, f), (0.040, -REVEAL_BACK)], mat, plane="xz", side=-1, wear=0.0022, fade=False, smooth=30)


def frame_on(p, path, mat, width=0.055, y0=RECESS, y1=REVEAL_BACK - 0.004, foot=0.0):
    """A joinery frame that follows the opening: rebated, with a small bead on the outer edge. foot > 0 adds the bottom rail."""
    e = 0.001
    prof = [(-e, -y1), (-width, -y1), (-width, -y0 - 0.026), (-width + 0.012, -y0 - 0.026), (-width + 0.012, -y0 - 0.006), (-width + 0.018, -y0), (-e, -y0)]
    sweep(p, path, prof, mat, plane="xz", side=-1, smooth=30, bevel=0.0015)
    if foot:
        xs = [q[0] for q in path]
        p.box((min(xs) + width, y0 + 0.001, path[0][1] + 0.001), (max(xs) - width, y1 - 0.001, path[0][1] + foot), mat, bevel=0.003, grain="x")


def room(p, w, h, z0=0.0, x=0.0, depth=0.42, back=DARK, curtain=None):
    """A shallow dark box behind the glass, so nobody sees through the house."""
    y0, y1, a, t = REVEAL_BACK - 0.002, REVEAL_BACK + depth, w / 2 + 0.004, 0.012
    p.box((x - a - t, y1, z0 - t), (x + a + t, y1 + t, z0 + h + t), back, bevel=0.0)
    p.box((x - a - t, y0, z0 - t), (x - a, y1 - 0.0005, z0 + h + t), DARK, bevel=0.0)
    p.box((x + a, y0, z0 - t), (x + a + t, y1 - 0.0005, z0 + h + t), DARK, bevel=0.0)
    p.box((x - a, y0, z0 + h), (x + a, y1 - 0.0005, z0 + h + t), DARK, bevel=0.0)
    p.box((x - a, y0, z0 - t), (x + a, y1 - 0.0005, z0), DARK, bevel=0.0)
    if curtain:
        mat, x0, x1, top, bottom = curtain
        drape(p, x0, x1, top, bottom, y0 + 0.10, mat)


def drape(p, x0, x1, top, bottom, y, mat, folds=None, depth=0.028):
    folds = folds or max(3, round((x1 - x0) / 0.085))
    ph = p.rng.random() * 6

    def f(u, v):
        s = math.sin(u * folds * 2 * math.pi + ph + 0.5 * math.sin(v * 3 + ph))
        return (x0 + (x1 - x0) * u + 0.006 * math.sin(v * 5 + u * 9), y + depth * s * (0.55 + 0.45 * v), top + (bottom - top) * v + 0.006 * s * v)
    p.sheet(f, folds * 10, 10, mat, (abs(x1 - x0) * 1.5, abs(top - bottom)), thickness=0.0018)
    p.tube([(x0 - 0.03, y, top + 0.004), (x1 + 0.03, y, top + 0.004)], 0.006, "iron_dark", sides=8)


def sill(p, w, project=0.115, drop=0.085, mat=STUCCO, horn=0.09, wear=0.003):
    """Weathered sill: falls outwards, rounded nose, drip groove below. Its top meets z = 0 at the frame."""
    a = w / 2 + horn
    prof = [(-REVEAL_BACK, -drop), (-0.002, -drop), (project - 0.045, -drop + 0.012), (project - 0.040, -drop + 0.022), (project - 0.026, -drop + 0.022), (project - 0.022, -drop + 0.012),
            (project - 0.006, -drop + 0.012), (project, -drop + 0.020), (project, -0.036), (project - 0.008, -0.026), (0.0, -0.014), (-RECESS, 0.002), (-REVEAL_BACK, 0.002)]
    sweep(p, [(-a, 0), (a, 0)], prof, mat, wear=wear, fade=False, smooth=30, bevel=0.003)


def architrave(p, path, mat=STUCCO, width=0.13, proud=0.055, wear=0.002):
    prof = [(0.004, -0.03), (0.004, proud * 0.55), (0.010, proud * 0.68), (width * 0.38, proud * 0.68), (width * 0.42, proud * 0.80), (width * 0.62, proud * 0.80), (width * 0.68, proud * 0.95),
            (width * 0.80, proud), (width * 0.92, proud * 0.95), (width, proud * 0.72), (width, -0.03)]
    return sweep(p, down(path), prof, mat, plane="xz", side=-1, wear=wear, smooth=30)


HOOD = [(-0.03, 0.0), (0.022, 0.0), (0.026, 0.006), (0.026, 0.030), (0.034, 0.036), (0.040, 0.050), (0.056, 0.066), (0.082, 0.074), (0.150, 0.076), (0.150, 0.070), (0.162, 0.070), (0.166, 0.076),
        (0.166, 0.112), (0.172, 0.118), (0.182, 0.132), (0.196, 0.146), (0.200, 0.158), (0.200, 0.166), (0.192, 0.172), (-0.03, 0.200)]


def hood(p, w, z, mat=STUCCO, prof=HOOD, k=1.0):
    """A moulded shelf over the opening, with its ends returned to the wall."""
    a = w / 2
    sweep(p, [(-a, 0.03), (-a, 0), (a, 0), (a, 0.03)], [(o * k if o > 0 else o, h * k) for o, h in prof], mat, at=z, wear=0.0022, fade=False, smooth=32)


def console(p, x, z, mat=STUCCO, reach=0.15, drop=0.30, width=0.09):
    """A scrolled bracket: S-shaped side, two raised fillets on its face."""
    pts = [(0.03, 0.0), (-reach, 0.0)]
    pts += [(-reach + 0.012 - 0.045 * math.sin(math.pi * t) + reach * 0.62 * t ** 1.4, -drop * 0.52 * t) for t in [i / 10 for i in range(1, 11)]]
    x1 = pts[-1][0]
    pts += [(x1 - 0.022 * math.sin(math.pi * t) * 1.2 + (-0.02 - x1) * t ** 2, -drop * (0.52 + 0.48 * t)) for t in [i / 8 for i in range(1, 9)]]
    pts.append((0.03, -drop))
    out = [(a, z + b) for a, b in pts]
    p.extrude(out, width, mat, plane="yz", at=x - width / 2, bevel=0.005, smooth=35)
    for s in (-1, 1):
        p.extrude([(a - (0.008 if a < 0.02 else 0), b) for a, b in out], 0.012, mat, plane="yz", at=x + s * width * 0.32 - 0.006, bevel=0.003, smooth=35)


def leaf(p, x, y, z0, z1, w, parts, mat, yaw=0.0, hinge="left", lean=0.0, missing=(), thick=0.034, tilt=38, glass="glass_window"):
    """One shutter or casement leaf hinged at (x, y). parts, bottom to top: ('l' louvres | 'p' panel | 'g' glass | 'o' empty, share)."""
    first = len(p.objects)
    s = 1 if hinge == "left" else -1
    a, b = (0.0, w) if s > 0 else (-w, 0.0)
    st, rail, t = min(0.055, w * 0.15), 0.062, thick / 2
    for lo in (a, b - st):
        p.box((lo, -t, z0), (lo + st, t, z1), mat, bevel=0.003, grain="z")
    share = sum(q for _, q in parts)
    room_h = z1 - z0 - rail * 1.3 - rail * len(parts)
    p.box((a + st - 0.001, -t + 0.002, z0), (b - st + 0.001, t - 0.002, z0 + rail * 1.3), mat, bevel=0.0025, grain="x")
    z, count = z0 + rail * 1.3, 0
    for kind, q in parts:
        lo, hi = z, z + room_h * q / share
        p.box((a + st - 0.001, -t + 0.002, hi), (b - st + 0.001, t - 0.002, hi + rail), mat, bevel=0.0025, grain="x")
        if kind == "l":
            n = max(3, round((hi - lo) / 0.036))
            slat = None
            for i in range(n):
                zc = lo + (i + 0.5) * (hi - lo) / n
                count += 1
                if count in missing:
                    continue
                m = Matrix.Translation(((a + b) / 2, 0, zc)) @ Matrix.Rotation(math.radians(tilt + p.rng.uniform(-3.5, 3.5)), 4, "X") @ Matrix.Rotation(math.radians(p.rng.uniform(-0.35, 0.35)), 4, "Y")
                if slat is None:
                    slat = p.box((-(b - a) / 2 + st - 0.005, -0.025, -0.0036), ((b - a) / 2 - st + 0.005, 0.025, 0.0036), mat, bevel=0.0018, segments=1, grain="x")
                    base = slat.data.copy()
                    slat.data.transform(m)
                else:
                    me = base.copy()
                    me.transform(m)
                    ob = bpy.data.objects.new(p.name, me)
                    bpy.context.scene.collection.objects.link(ob)
                    p.objects.append(ob)
            p.box(((a + b) / 2 - 0.007, -t - 0.010, lo + 0.015), ((a + b) / 2 + 0.007, -t - 0.001, hi - 0.015), mat, bevel=0.002, segments=1, grain="z")
        elif kind == "p":
            p.box((a + st - 0.004, -0.006, lo - 0.004), (b - st + 0.004, 0.006, hi + 0.004), mat, bevel=0.0, grain="z")
            m = min(0.045, (b - a - 2 * st) * 0.2)
            p.box((a + st + m, -0.014, lo + m), (b - st - m, 0.0145, hi - m), mat, bevel=0.007, segments=1, grain="z")
        elif kind == "g":
            n = max(1, round((hi - lo) / 0.34))
            for i in range(n):
                q0, q1 = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
                p.box((a + st - 0.004, 0.002, q0), (b - st + 0.004, 0.005, q1), glass, bevel=0.0, rot=(p.rng.uniform(-0.4, 0.4), 0, p.rng.uniform(-0.3, 0.3)))
                if i:
                    p.box((a + st - 0.001, -0.013, q0 - 0.010), (b - st + 0.001, 0.013, q0 + 0.010), mat, bevel=0.002, grain="x")
        z = hi + rail
    made = p.objects[first:]
    m = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    if lean:
        m = m @ rot("Y", lean, (0, 0, z1))
    turn(p, made, m)
    for zz in (z0 + 0.14, z1 - 0.14):                         # strap hinges
        p.cylinder((x, y - 0.002, zz - 0.04), (x, y - 0.002, zz + 0.04), 0.0075, "iron_dark", sides=12, bevel=0.001)
    return made


def baluster_row(p, make, xs, at_y=0.0, z=0.0):
    """make(p) builds one baluster at the origin; it is copied to each x."""
    first = len(p.objects)
    make(p)
    base = p.objects[first:]
    for x in xs[1:]:
        clone(p, base, (x, at_y, z))
    turn(p, base, Matrix.Translation((xs[0], at_y, z)))


def along(path, pitch, margin=0.0, phase=0.5):
    """Points on a plan line for dentils, brackets and balusters: (x, y, yaw degrees) with the front turned outwards."""
    out = []
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        length = math.hypot(bx - ax, by - ay)
        n = max(1, round((length - 2 * margin) / pitch))
        for i in range(n):
            s = margin + (length - 2 * margin) * (i + phase) / n
            out.append((ax + (bx - ax) * s / length, ay + (by - ay) * s / length, math.degrees(math.atan2(by - ay, bx - ax))))
    return out


def place(p, first, spots, z=0.0):
    """Copies everything made since index `first` to each (x, y, yaw); the original goes to the first spot."""
    base = p.objects[first:]
    ms = [Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") for x, y, a in spots]
    for m in ms[1:]:
        clone(p, base, matrix=m)
    turn(p, base, ms[0])
