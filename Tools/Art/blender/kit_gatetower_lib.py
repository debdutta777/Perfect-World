"""Shapes shared by the Gate containment tower family. Registers no piece.

Everything here builds many similar members in one mesh, because a riveted tower has thousands of them."""
import functools
import math

import bmesh
from mathutils import Matrix, Vector, noise

import pwkit
from kit_tower_lib import frame

TAU = math.tau
CON, CON_D, CON_N = "gatetower_concrete", "gatetower_concrete_dark", "gatetower_mortar"
OXIDE, GREY, GALV = "gatetower_oxide_steel", "gatetower_grey_steel", "gatetower_galvanised"
SEAL, FORGED, CABLE = "gatetower_seal_clearcoat", "gatetower_forged", "gatetower_cable"
HAZ, HAZ_K, TREAD = "gatetower_hazard_yellow", "gatetower_hazard_black", "steel_tread"
BEACON, AMBER = "gatetower_beacon_red", "gatetower_lamp_amber"
BAMBOO, ROPE = "gatetower_bamboo", "jute"


# ------------------------------------------------------------ clean meshes
def tidy(ob):
    """Merges slivers with no area and turns closed shells that are inside out. True if the mesh changed."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    size = len(bm.verts), len(bm.faces)
    if any(f.calc_area() < 2e-10 for f in bm.faces):
        for d in (1e-5, 5e-5, 2e-4):
            bmesh.ops.dissolve_degenerate(bm, dist=d, edges=bm.edges[:])
            thin = [f for f in bm.faces if f.calc_area() < 2e-10]
            if not thin:
                break
            bmesh.ops.dissolve_degenerate(bm, dist=d * 4, edges=list({e for f in thin for e in f.edges}))
    changed, seen = (len(bm.verts), len(bm.faces)) != size, set()
    for f0 in bm.faces:
        if f0 in seen:
            continue
        seen.add(f0)
        shell, todo, shut = [], [f0], True
        while todo:
            f = todo.pop()
            shell.append(f)
            for e in f.edges:
                shut = shut and len(e.link_faces) == 2
                for g in e.link_faces:
                    if g not in seen:
                        seen.add(g)
                        todo.append(g)
        c = f0.calc_center_median()
        if shut and sum((f.calc_center_median() - c).dot(f.normal) * f.calc_area() for f in shell) < 0:
            bmesh.ops.reverse_faces(bm, faces=shell)
            changed = True
    if changed:
        bm.to_mesh(ob.data)
    bm.free()
    return changed


def piece(name, **info):
    """pwkit's decorator, with every shell of the finished piece tidied and, where that changed it, shaded again at its own angle."""
    def wrap(fn):
        @functools.wraps(fn)
        def made(p, *a, **k):
            shade, angles = p._shade, {}

            def noted(ob, angle):
                angles[ob] = angle
                shade(ob, angle)
            p._shade = noted
            fn(p, *a, **k)
            for ob in p.objects:
                if tidy(ob):
                    shade(ob, angles.get(ob, 40))
        pwkit.piece(name, **info)(made)
        return fn
    return wrap


# ------------------------------------------------------------ profiles (u across, v along 'up')
def rect(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def ibeam(h, b, tw=0.012, tf=0.018):
    x, y, a = b / 2, h / 2, tw / 2
    return [(-x, -y), (x, -y), (x, -y + tf), (a, -y + tf), (a, y - tf), (x, y - tf), (x, y), (-x, y), (-x, y - tf), (-a, y - tf), (-a, -y + tf), (-x, -y + tf)]


def angle(a, t=0.010, su=1, sv=1):
    """An L section with its heel at the origin, legs along +u and +v (signs flip them)."""
    pts = [(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)]
    return [(u * su, v * sv) for u, v in pts]


def channel(h, b, t=0.010, s=1):
    pts = [(0, -h / 2), (b, -h / 2), (b, -h / 2 + t), (t, -h / 2 + t), (t, h / 2 - t), (b, h / 2 - t), (b, h / 2), (0, h / 2)]
    return [(u * s, v) for u, v in pts]


def ring2(r, n=10):
    return [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n)]


# ------------------------------------------------------------ many members, one mesh
def _solid(bm, layer, rows, closed_uv=True, off=0.0, dv=None):
    """Side quads and end caps through rows of equal point count; V runs along the member."""
    n = len(rows[0])
    vs = [[bm.verts.new(q) for q in r] for r in rows]
    around, run = [0.0], [0.0]
    for i in range(n):
        around.append(around[-1] + (rows[0][(i + 1) % n] - rows[0][i]).length)
    for a, b in zip(rows, rows[1:]):
        run.append(run[-1] + (sum(b, Vector()) / n - sum(a, Vector()) / n).length)
    for j in range(len(rows) - 1):
        for i in range(n):
            k = (i + 1) % n
            f = bm.faces.new((vs[j][i], vs[j][k], vs[j + 1][k], vs[j + 1][i]))
            for loop, uv in zip(f.loops, ((around[i], run[j]), (around[i + 1], run[j]), (around[i + 1], run[j + 1]), (around[i], run[j + 1]))):
                loop[layer].uv = (uv[0] + off, uv[1] + off * 1.7)
    for r in (vs[0], vs[-1]):
        f = bm.faces.new(r)
        f.normal_update()
        fr = frame((0, 0, 0), f.normal if f.normal.length > 0.5 else (0, 0, 1)).inverted()
        for loop in f.loops:
            q = fr @ loop.vert.co
            loop[layer].uv = (q.x + off, q.y)


def beams(p, mat, items, bevel=0.003, smooth=40):
    """Rolled members: items are (start, end, profile[, up]). UVs run along each member."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    for it in items:
        a, b, prof = Vector(it[0]), Vector(it[1]), it[2]
        up = it[3] if len(it) > 3 else (0, 0, 1)
        m = frame((0, 0, 0), b - a, up)
        _solid(bm, layer, [[m @ Vector((u, v, 0)) + e for u, v in prof] for e in (a, b)], off=p.rng.random())
    return p._add(bm, mat, bevel, 1, smooth, None, None, None, 0.0)


def rods(p, mat, items, r, n=10):
    """Round bars: items are (start, end) or (start, end, radius)."""
    return beams(p, mat, [(i[0], i[1], ring2(i[2] if len(i) > 2 else r, n)) for i in items], bevel=0, smooth=50)


def prisms(p, mat, items, bevel=0.003, smooth=35, jitter=0.0):
    """Plates of any outline: items are (matrix, outline, thickness). The outline lies in the matrix's XY plane, thickness along +Z."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    for m, outline, t in items:
        _solid(bm, layer, [[m @ Vector((u, v, z)) for u, v in outline] for z in (0, t)], off=p.rng.random())
    ob = p._add(bm, mat, bevel, 1, smooth, "box", None, None, jitter)
    return ob


def cubes(p, mat, items, bevel=0.003, segments=1):
    """Upright boxes in one mesh: items are (low corner, high corner)."""
    bm = bmesh.new()
    for lo, hi in items:
        lo, hi = Vector(lo), Vector(hi)
        s = hi - lo
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((*s, 1)))
    return p._add(bm, mat, bevel, segments, 40, "box", None, None, 0.0)


def discs(p, mat, places, r, h, n=14, top=0.86, bevel=0.0):
    """Low round plugs, washers and lamps: places are (point, axis)."""
    bm = bmesh.new()
    for at, axis in places:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r * top, depth=h, matrix=frame(at, axis) @ Matrix.Translation((0, 0, h / 2 - 0.001)))
    return p._add(bm, mat, bevel, 1, 35, "box", None, None, 0.0)


def rivets(p, mat, places, r=0.018):
    """Domed rivet heads, 24 triangles each."""
    bm = bmesh.new()
    for at, axis in places:
        m = frame(at, axis)
        rows = [[bm.verts.new(m @ Vector((rr * math.cos(TAU * i / 8), rr * math.sin(TAU * i / 8), z))) for i in range(8)] for rr, z in ((r, -0.002), (r * 0.72, r * 0.50))]
        tip = bm.verts.new(m @ Vector((0, 0, r * 0.70)))
        for i in range(8):
            k = (i + 1) % 8
            bm.faces.new((rows[0][i], rows[0][k], rows[1][k], rows[1][i]))
            bm.faces.new((rows[1][i], rows[1][k], tip))
        bm.faces.new(rows[0][::-1])
    return p._add(bm, mat, 0, 1, 60, "box", None, None, 0.0)


def hexes(p, mat, places, r=0.022, h=0.018):
    """Hexagon bolt heads on washers with a stub of thread."""
    bm = bmesh.new()
    for at, axis in places:
        m = frame(at, axis)
        for n, rr, a, b in ((10, r * 1.55, -0.002, 0.005), (6, r, 0.004, 0.004 + h), (7, r * 0.55, h, h * 1.7)):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=rr, radius2=rr * 0.95, depth=b - a, matrix=m @ Matrix.Translation((0, 0, (a + b) / 2)))
    return p._add(bm, mat, 0, 1, 30, "box", None, None, 0.0)


def row(a, b, n, axis):
    a, b = Vector(a), Vector(b)
    return [(a.lerp(b, i / max(1, n - 1)), axis) for i in range(n)]


def arc(c, r, a0, a1, n, plane="xz"):
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        u, v = r * math.cos(a), r * math.sin(a)
        out.append((c[0] + u, c[1], c[2] + v) if plane == "xz" else (c[0] + u, c[1] + v, c[2]) if plane == "xy" else (c[0], c[1] + u, c[2] + v))
    return out


def ringpts(c, r, n=24, plane="xz"):
    return arc(c, r, 0, 360, n + 1, plane)[:-1]


# ------------------------------------------------------------ concrete
def cast_slab(p, x0, x1, z0, z1, y, t, mat, joints_x=(), joints_z=(), openings=(), rough=0.005, step=0.27, groove=0.010, edge=0.014, back=0.0):
    """A cast wall: formwork joints as shallow grooves, a face that bulges by millimetres, softened edges, real openings (x0, x1, z0, z1)."""
    def axis(a, b, joints, cuts):
        s = {round(a, 4), round(b, 4), round(a + edge, 4), round(b - edge, 4)}
        for j in joints:
            if a + 0.05 < j < b - 0.05:
                s |= {round(j + e, 4) for e in (-0.016, -0.004, 0.004, 0.016)}
        fixed = sorted(s | {round(c, 4) for c in cuts})
        out = [fixed[0]]
        for b2 in fixed[1:]:
            a2 = out[-1]
            if b2 - a2 < 0.0015:
                continue
            n = max(1, round((b2 - a2) / step))
            out += [a2 + (b2 - a2) * i / n for i in range(1, n + 1)]
        return out
    xs = axis(x0, x1, joints_x, [c for o in openings for c in o[:2]])
    zs = axis(z0, z1, joints_z, [c for o in openings for c in o[2:]])
    sd = p.rng.random() * 90

    def dent(x, z):
        d = rough * (0.5 + 0.5 * noise.noise(Vector((x * 1.3 + sd, z * 1.3, 0.3)))) + rough * 0.3 * noise.noise(Vector((x * 7 + sd, z * 7, 2)))
        for v, js in ((x, joints_x), (z, joints_z)):
            for j in js:
                if abs(v - j) < 0.0045:
                    d += groove
        if min(x - x0, x1 - x, z - z0, z1 - z) < 0.002:
            d += edge
        return d
    bm = bmesh.new()
    nx, nz = len(xs), len(zs)

    def gone(i, k):
        cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
        return any(o[0] < cx < o[1] and o[2] < cz < o[3] for o in openings)
    keep = {(i, k) for i in range(nx - 1) for k in range(nz - 1) if not gone(i, k)}
    fr, bk = {}, {}

    def v(d, i, k, front):
        if (i, k) not in d:
            d[i, k] = bm.verts.new((xs[i], y + (dent(xs[i], zs[k]) if front else t - back), zs[k]))
        return d[i, k]
    for i, k in sorted(keep):
        c = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]
        bm.faces.new([v(fr, *q, True) for q in c])
        bm.faces.new([v(bk, *q, False) for q in c[::-1]])
        for (a, b), nb in zip(((c[0], c[1]), (c[1], c[2]), (c[2], c[3]), (c[3], c[0])), ((i, k - 1), (i + 1, k), (i, k + 1), (i - 1, k))):
            if nb not in keep:
                bm.faces.new((v(fr, *b, True), v(fr, *a, True), v(bk, *a, False), v(bk, *b, False)))
    return p._add(bm, mat, 0, 1, 28, "box", "z", None, 0.0)


# ------------------------------------------------------------ site pieces
def handrail(p, pts, mat=GALV, height=1.10, posts=None, toe=True, r=0.021):
    """Tube rail: top at 'height', middle rail, posts on flat feet and a toe plate. pts: deck-level corner points."""
    pts = [Vector(q) for q in pts]
    for z, rr in ((height - r, r), (height * 0.52, r * 0.8)):
        rods(p, mat, [(a + Vector((0, 0, z)), b + Vector((0, 0, z))) for a, b in zip(pts, pts[1:])], rr, 10)
    ups, feet = [], []
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((b - a).length / (posts or 1.35)))
        for i in range(n + 1):
            q = a.lerp(b, i / n)
            if not any((q - u[0]).length < 0.05 for u in ups):
                ups.append((q, q + Vector((0, 0, height - r))))
                feet.append((q - Vector((0.05, 0.05, 0)), q + Vector((0.05, 0.05, 0.010))))
    rods(p, mat, ups, r * 0.95, 10)
    cubes(p, mat, feet, 0.002)
    if toe:
        beams(p, mat, [(a + Vector((0, 0, 0.075)), b + Vector((0, 0, 0.075)), rect(0.006, 0.13)) for a, b in zip(pts, pts[1:])], 0.001)


def grating(p, x0, x1, y0, y1, z, mat=GALV, pitch=0.045, depth=0.035):
    """Open bar grating with its top at z."""
    n = max(2, round((y1 - y0) / pitch))
    cubes(p, mat, [((x0, y0 + (y1 - y0) * i / n - 0.0025, z - depth), (x1, y0 + (y1 - y0) * i / n + 0.0025, z)) for i in range(n + 1)], 0)
    m = max(2, round((x1 - x0) / 0.11))
    cubes(p, mat, [((x0 + (x1 - x0) * i / m - 0.004, y0, z - 0.010), (x0 + (x1 - x0) * i / m + 0.004, y1, z - 0.0015)) for i in range(m + 1)], 0)


def ladder(p, x, y, z0, z1, mat=GALV, cage=True, width=0.42, start=2.2):
    """A fixed ladder with a safety cage: rungs each 0.30, hoops 0.70 across, no more than 1.5 apart."""
    for s in (-1, 1):
        beams(p, mat, [((x + s * width / 2, y, z0), (x + s * width / 2, y, z1), rect(0.012, 0.055), (0, 1, 0))], 0.002)
    n = round((z1 - z0) / 0.30)
    rods(p, mat, [((x - width / 2, y, z0 + (i + 0.5) * 0.30), (x + width / 2, y, z0 + (i + 0.5) * 0.30)) for i in range(n)], 0.011, 8)
    if not cage:
        return
    base = max(z0 + 0.12, start)
    k = max(2, math.ceil((z1 - 0.12 - base) / 1.25) + 1)
    hoop = [(x + 0.35 * math.sin(math.radians(a)), y - 0.36 - 0.35 * math.cos(math.radians(a))) for a in range(-150, 151, 25)]
    hoop = [(x - width / 2, y)] + hoop + [(x + width / 2, y)]
    bars = []
    for i in range(k):
        z = base + (z1 - 0.12 - base) * i / (k - 1)
        bars += [((*a, z), (*b, z), rect(0.050, 0.006), (0, 0, 1)) for a, b in zip(hoop, hoop[1:])]
    beams(p, mat, [(a, b, [(v, u) for u, v in prof], up) for a, b, prof, up in bars], 0)
    beams(p, mat, [((*q, base - 0.03), (*q, z1 - 0.09), rect(0.035, 0.006), (q[0] - x, q[1] - y + 0.36, 0)) for q in hoop[2:-2:2]], 0)


def bamboo(p, items, mat=BAMBOO):
    """Bamboo poles with nodes, a taper and a slight natural bend: items are (start, end, radius)."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    for a, b, r in items:
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        m = frame((0, 0, 0), b - a, (0, 1, 0.1))
        bow = Vector((p.rng.uniform(-1, 1), p.rng.uniform(-1, 1), 0)) * 0.006 * L
        rows, s = [], 0.0
        nodes = [p.rng.uniform(0.05, 0.25)]
        while nodes[-1] < L - 0.2:
            nodes.append(nodes[-1] + p.rng.uniform(0.28, 0.42))
        cuts = [0.0] + [q + e for q in nodes for e in (-0.014, 0.0, 0.014) if 0.02 < q + e < L - 0.02] + [L]
        for s in cuts:
            on = any(abs(s - q) < 1e-6 for q in nodes)
            rr = r * (1.0 - 0.18 * s / L) * (1.13 if on else 1.0)
            c = a + (b - a) * (s / L) + (m @ bow) * math.sin(math.pi * s / L)
            rows.append([c + m @ Vector((rr * math.cos(TAU * i / 9), rr * math.sin(TAU * i / 9), 0)) for i in range(9)])
        _solid(bm, layer, rows, off=p.rng.random())
    return p._add(bm, mat, 0, 1, 50, None, None, None, 0.0)


def lashings(p, points, r=0.052, mat=ROPE):
    """Rope turns where two poles cross: three tilted loops each way."""
    for c in points:
        for k in range(3):
            t = (k - 1) * 0.016
            for tilt in (0.75, -0.75):
                p.tube([(c[0] + r * 1.25 * math.cos(TAU * i / 9), c[1] + r * 1.45 * math.sin(TAU * i / 9), c[2] + t + tilt * r * math.cos(TAU * i / 9)) for i in range(9)], 0.006, mat, sides=8, closed=True)


def chevrons(p, x0, x1, z0, z1, y, pitch=0.34, normal=(0, -1, 0), both=True):
    """A slanted warning band made as two flush paint films, yellow under black."""
    cubes(p, HAZ, [((x0, y - 0.003, z0), (x1, y + 0.003, z1))], 0)
    items, h, x = [], z1 - z0, x0
    m = Matrix(((1, 0, 0, 0), (0, 0, 1, y - 0.0045), (0, 1, 0, 0), (0, 0, 0, 1)))
    while x < x1 - 0.01:
        a, b = x, min(x + pitch / 2, x1)
        q = [(max(x0, min(x1, u)), v) for u, v in ((a, z0), (b, z0), (b + h * 0.6, z1), (a + h * 0.6, z1))]
        if q[2][0] - q[3][0] > 0.01:
            items.append((m, q, 0.004))
        x += pitch
    prisms(p, HAZ_K, items, 0)


def lamp_bulkhead(p, at, mat=AMBER, r=0.09, out=(0, -1, 0)):
    """A round caged bulkhead lamp on a wall."""
    c, o = Vector(at), Vector(out).normalized()
    discs(p, GREY, [(c, o)], r * 1.25, 0.045, 20, 0.95, 0.004)
    discs(p, mat, [(c + o * 0.040, o)], r, 0.085, 20, 0.72)
    fr = frame(c, o)
    for a in (0, math.pi / 2):
        pts = [fr @ Vector((r * 1.18 * math.cos(t) * math.cos(a), r * 1.18 * math.cos(t) * math.sin(a), 0.03 + 0.115 * math.sin(t))) for t in [math.pi * i / 10 for i in range(11)]]
        p.tube(pts, 0.005, GALV, sides=8)
    p.tube([fr @ Vector((r * 1.05 * math.cos(TAU * i / 18), r * 1.05 * math.sin(TAU * i / 18), 0.075)) for i in range(18)], 0.005, GALV, sides=8, closed=True)


def beacon_lamp(p, at, mat=BEACON, s=1.0):
    """A red obstacle light: base, ribbed lens, cap. Stands on 'at'."""
    x, y, z = at
    p.lathe([(0, 0), (0.12 * s, 0), (0.12 * s, 0.05 * s), (0.10 * s, 0.07 * s), (0, 0.07 * s)], GREY, sides=20, origin=(x, y, z), bevel=0.0)
    prof = [(0.0, 0.066 * s)]
    for i in range(6):
        prof += [(0.082 * s, (0.075 + i * 0.030) * s), (0.095 * s, (0.090 + i * 0.030) * s)]
    p.lathe(prof + [(0.0, 0.262 * s)], mat, sides=20, origin=(x, y, z))
    p.lathe([(0, 0.258 * s), (0.105 * s, 0.258 * s), (0.10 * s, 0.285 * s), (0.03 * s, 0.31 * s), (0, 0.31 * s)], GREY, sides=20, origin=(x, y, z))
