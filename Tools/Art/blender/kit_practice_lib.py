"""Shapes and joint tables shared by the practice mock-ups. Registers no pieces.

The mock-ups are objects made in a school: riven slate, pressed chalk, bamboo, canvas, rope and iron. slate() builds a plate as it splits
in the quarry: a core with thinner flakes on both faces, each with its own broken edge. chalk() builds a stick or a spike."""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

import pwkit

_before = set(pwkit.PIECES)
import kit_opponent_c as _gear  # noqa: E402
for _k in [k for k in pwkit.PIECES if k not in _before]:                        # importing helpers must not register that family's pieces
    pwkit.PIECES.pop(_k)
from kit_school_lib import bent, pipe, strands  # noqa: E402,F401
from kit_tower_lib import batch, bolts, finish_raw, frame, loft, place, section, turn  # noqa: E402,F401

bamboo_raw, wind, knot, padded_nose = _gear.bamboo, _gear.wind, _gear.knot, _gear.padded_nose
SLATE, EDGE, CHALK, IRON, RUST, POLISH = "practice_slate", "practice_slate_edge", "practice_chalk", "practice_iron", "practice_rust", "practice_polish"
BAMBOO, CANVAS, ROPE, LEATHER, BRASS, GLOW = "practice_bamboo", "practice_canvas", "practice_rope", "practice_leather", "practice_brass", "practice_glow"
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def rot(x=0, y=0, z=0):
    return Euler([math.radians(a) for a in (x, y, z)], "XYZ").to_matrix().to_4x4()


def at(x, y, z, rx=0, ry=0, rz=0):
    return Matrix.Translation((x, y, z)) @ rot(rx, ry, rz)


def clean(p):
    """Takes out faces with no area, which would give the game's normals nothing to stand on."""
    for ob in p.objects:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        if any(f.calc_area() < 1e-11 for f in bm.faces):
            bmesh.ops.dissolve_degenerate(bm, dist=2e-6, edges=bm.edges)
            bm.to_mesh(ob.data)
        bm.free()


# ------------------------------------------------------------ outlines
def area(q):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) / 2


def resample(q, step):
    out = []
    for a, b in zip(q, q[1:] + q[:1]):
        a, b = Vector(a), Vector(b)
        n = max(1, round((b - a).length / step))
        out += [a.lerp(b, i / n) for i in range(n)]
    return out


def broken(rng, pts, bite=0.010, inset=0.0, step=0.016):
    """An outline as stone breaks: straight runs, small bites, now and then a larger one. Thin places are bitten less."""
    q = [Vector((float(a), float(b))) for a, b in pts]
    if area(q) < 0:
        q = q[::-1]
    q = resample(q, step)
    n, s = len(q), Vector((rng.uniform(0, 90), rng.uniform(0, 90), 0))
    out = []
    for i, c in enumerate(q):
        t = (q[(i + 1) % n] - q[i - 1])
        nor = Vector((-t.y, t.x)).normalized() if t.length > 1e-9 else Vector((0, 0))
        gap = min(((c - d).length for j, d in enumerate(q) if min(abs(i - j), n - abs(i - j)) > 4 and (d - c).dot(nor) > 0.6 * (d - c).length), default=1.0)
        w = Vector((c.x, c.y, 0))
        k = bite * (0.5 + 0.6 * noise.noise(w * 9 + s)) + 2.4 * bite * max(0.0, noise.noise(w * 23 - s) - 0.22) + 0.35 * bite * noise.noise(w * 80 + s)
        out.append(c + nor * min(max(0.0, k + inset), gap * 0.30))
    return out


def clip(q, a, nor):
    """Keeps the side of a polygon that lies along nor from the point a."""
    out = []
    for i, c in enumerate(q):
        d = q[(i + 1) % len(q)]
        u, v = (c - a).dot(nor), (d - a).dot(nor)
        if u >= 0:
            out.append(c)
        if u * v < 0:
            out.append(c.lerp(d, u / (u - v)))
    return out


def plate(bm, layer, q, z0, z1, off):
    """One leaf of stone. Faces: material 0; broken edge: material 1."""
    n = len(q)
    lo, hi = [bm.verts.new((c.x, c.y, z0)) for c in q], [bm.verts.new((c.x, c.y, z1)) for c in q]
    for ring, flip in ((hi, False), (lo, True)):
        f = bm.faces.new(ring[::-1] if flip else ring)
        f.normal_update()
        for loop in f.loops:
            loop[layer].uv = (loop.vert.co.x + off[0], loop.vert.co.y + off[1])
        bmesh.ops.triangulate(bm, faces=[f], ngon_method="BEAUTY")
    run = off[1]
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        f.material_index = 1
        l = (q[j] - q[i]).length
        for loop, uv in zip(f.loops, ((run, z0), (run + l, z0), (run + l, z1), (run, z1))):
            loop[layer].uv = (uv[0], uv[1] + off[0])
        run += l


def knock(bm, layer, pts, thick, size):
    """Breaks corners off a plate with slanting cuts, so the stone's thickness shows. It only takes stone away and leaves the piece's own rng alone."""
    r = random.Random(round(sum(a * 7919 + b * 104729 for a, b in pts) * 1000) + round(thick * 1e5))
    for _ in range(2 + int(size > 0.14) + 2 * int(size > 0.22)):
        g, side = r.uniform(0, math.tau), r.choice((-1, 1))
        d = Vector((math.cos(g), math.sin(g)))
        far = max(v.co.x * d.x + v.co.y * d.y for v in bm.verts)
        lean = math.radians(r.uniform(28, 62))
        nor = Vector((d.x * math.cos(lean), d.y * math.cos(lean), side * math.sin(lean)))
        run = min(0.050, 0.17 * size) * r.uniform(0.35, 1.0)                    # how far the scar reaches in over the face
        co = Vector((d.x * (far - run), d.y * (far - run), side * thick / 2))
        got = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=nor, clear_outer=True)
        rim = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if not rim:
            continue
        for f in bmesh.ops.edgeloop_fill(bm, edges=rim, mat_nr=1)["faces"]:
            f.normal_update()
            if f.normal.dot(nor) < 0:
                f.normal_flip()
            along = Vector((-d.y, d.x, 0))
            up = nor.cross(along)
            for loop in f.loops:
                loop[layer].uv = (loop.vert.co.dot(along) + g, loop.vert.co.dot(up) + g)


def slate(p, pts, thick, m=None, bite=0.010, flakes=2, step=0.016, mats=(SLATE, EDGE), bevel=0.0014):
    """A riven plate in its own XY plane, centred on z = 0. flakes: thinner leaves on each face, cut off along random lines."""
    rng = p.rng
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    off = (rng.uniform(0, 1.5), rng.uniform(0, 1.5))
    share = 0.60 if flakes else 1.0
    core = thick * share / 2
    plate(bm, layer, broken(rng, pts, bite, 0.0, step), -core, core, off)
    span = [Vector(q) for q in pts]
    mid = sum(span, Vector((0, 0))) / len(span)
    size = max((q - mid).length for q in span)
    for side in (-1, 1):
        z = core
        for k in range(flakes):
            t = thick * (1 - share) / 2 / flakes
            q = broken(rng, pts, bite * 1.2, rng.uniform(0.002, 0.007) + 0.004 * k, step)
            a = rng.uniform(0, math.tau)
            nor = Vector((math.cos(a), math.sin(a)))
            q = clip(q, mid - nor * size * rng.uniform(-0.15, 0.62), nor)
            if len(q) < 6:
                continue
            keep = [q[0]]
            for c in q[1:]:
                if (c - keep[-1]).length > step * 0.35:
                    keep.append(c)
            q = broken(rng, keep, bite * 0.6, 0.0, step)
            if len(q) > 5 and area(q) > 1e-4:
                plate(bm, layer, q, *sorted((side * (z - 0.0006), side * (z + t))), (off[0] + 0.3 * k, off[1]))
                z += t
    if thick > 0.029:
        knock(bm, layer, pts, thick, size)
        bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges)           # hair-short edges left by a cut would hold the whole bevel at nothing
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index]
    if bevel:
        bmesh.ops.bevel(bm, geom=sharp, offset=min(bevel, thick * 0.09), segments=1, affect="EDGES", clamp_overlap=True, material=1)
        bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=bm.edges)
    if m is not None:
        bm.transform(m)
        if m.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return finish_raw(p, bm, list(mats), 24)


def block(p, w, d, h, m, leaf=0.055, bite=0.012, taper=0.0, step=0.022):
    """A thick block built of slabs lying on each other, so its sides show the bedding of the stone. Stands on z = 0."""
    n = max(1, round(h / leaf))
    z = 0.0
    for i in range(n):
        t = h / n * (1 + (p.rng.uniform(-0.22, 0.22) if i < n - 1 else 0))
        t = min(t, h - z)
        k = 1 - taper * (i + 0.5) / n
        a, b = w / 2 * k * p.rng.uniform(0.94, 1.0), d / 2 * k * p.rng.uniform(0.94, 1.0)
        c = min(a, b) * 0.22
        ox, oy = p.rng.uniform(-.012, .012), p.rng.uniform(-.012, .012)
        pts = [(ox - a + c, oy - b), (ox + a - c, oy - b), (ox + a, oy - b + c), (ox + a, oy + b - c), (ox + a - c, oy + b), (ox - a + c, oy + b), (ox - a, oy + b - c), (ox - a, oy - b + c)]
        slate(p, pts, t + 0.004, m @ Matrix.Translation((0, 0, z + t / 2)) @ rot(p.rng.uniform(-1.2, 1.2), p.rng.uniform(-1.2, 1.2), p.rng.uniform(-3, 3)), bite, 1, step)
        z += t


def chalk(p, a, b, r0, r1=None, tip="broken", sides=18, mat=CHALK):
    """A chalk stick from a to b. tip: broken, worn (rounded) or spike."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    r1 = r0 * 0.94 if r1 is None else r1
    m = frame(a, b - a)
    s = Vector((p.rng.uniform(0, 90), p.rng.uniform(0, 90), 0))
    n = max(3, round(L / 0.035))
    ts = [0.0, min(0.25, 0.10 * r0 / L * 2)] + [i / n for i in range(1, n)] + [1.0]
    rings = []
    for t in sorted(set(ts)):
        r = r0 + (r1 - r0) * (t ** 1.4 if tip == "spike" else t)
        if t == 0.0:
            r *= 0.88
        ring = []
        for k in range(sides):
            g = math.tau * k / sides
            w = Vector((math.cos(g) * 2, math.sin(g) * 2, t * L * 14)) + s
            q = r * (1 + 0.07 * noise.noise(w) + 0.016 * noise.noise(w * 2.3))
            z = t * L
            if t == 1.0 and tip == "broken":
                z -= r * (0.55 + 0.9 * noise.noise(Vector((math.cos(g) * 1.3, math.sin(g) * 1.3, 0)) + s))
            ring.append(m @ Vector((q * math.cos(g), q * math.sin(g), z)))
        rings.append(ring)
    if tip == "worn":
        for f, dz in ((0.86, 0.16), (0.55, 0.30), (0.2, 0.36)):
            rings.append([m @ Vector((r1 * f * math.cos(math.tau * k / sides), r1 * f * math.sin(math.tau * k / sides), L + r1 * dz)) for k in range(sides)])
    return loft(p, rings, mat, bevel=0.0, smooth=46)


# ------------------------------------------------------------ iron, bamboo, cloth
def bar(p, pts, w, t, mat=IRON, up=(1, 0, 0), taper=1.0, c=0.22):
    """A forged flat bar through points; w lies along up, t across it."""
    pts = [Vector(q) for q in pts]
    n, rings = len(pts), []
    for i, q in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = (Vector(up) - d * Vector(up).dot(d)).normalized()
        b = d.cross(a)
        k = 1 + (taper - 1) * i / (n - 1)
        h, g = w * k / 2, t * k / 2
        e = min(h, g) * c * 2
        rings.append([q + a * x + b * y for x, y in ((-h + e, -g), (h - e, -g), (h, -g + e), (h, g - e), (h - e, g), (-h + e, g), (-h, g - e), (-h, -g + e))])
    return loft(p, rings, mat, bevel=0.0, smooth=32)


def hoop(p, centre, rx, rz, w, t, mat=IRON, n=40, normal=(0, 1, 0), squash=1.0):
    """A closed flat ring standing across `normal`: rx sideways, rz up; w along the normal, t thick."""
    m = frame(centre, normal, (0, 0, 1))
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    prof = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, t), (-w / 2, t)]
    cols = []
    for i in range(n):
        g = math.tau * i / n
        e = abs(math.cos(g)) ** squash * (1 if math.cos(g) >= 0 else -1), abs(math.sin(g)) ** squash * (1 if math.sin(g) >= 0 else -1)
        nor = Vector((e[0] / max(rx, 1e-6), e[1] / max(rz, 1e-6))).normalized()
        cols.append([bm.verts.new(m @ Vector((e[0] * rx + nor.x * o, e[1] * rz + nor.y * o, z))) for z, o in prof])
    per = math.pi * (rx + rz)
    for i in range(n):
        a, b = cols[i], cols[(i + 1) % n]
        for k in range(4):
            j = (k + 1) % 4
            f = bm.faces.new((a[k], a[j], b[j], b[k]))
            for loop, uv in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                loop[layer].uv = (uv[0] * w * 0.5, uv[1] * per / n)
    return p._add(bm, mat, min(w, t) * 0.18, 2, 34, None, None, None, 0.0)


def bamboo(p, a, b, r, mat=BAMBOO, nodes=None, bend=0.0, sides=20, taper=0.94):
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    if nodes is None:
        nodes, z = [], p.rng.uniform(0.04, 0.12)
        while z < L - 0.03:
            nodes.append(z)
            z += p.rng.uniform(0.16, 0.24)
    ob = bamboo_raw(p, 0.0, L, r, nodes, mat, bend, sides, taper)
    ob.data.transform(frame(a, b - a))
    return ob


def coil(p, z0, z1, r, cord, mat=ROPE, seg=12):
    """Cord wound tight round a grip. Only the outer half of the cord is round, since its inner side is never seen: half the triangles of wind()."""
    pitch = cord * 2.02
    turns = (z1 - z0) / pitch
    n, bm, rows, ph = max(6, round(turns * seg)), bmesh.new(), [], p.rng.random() * 9
    layer = bm.loops.layers.uv.new("UVMap")
    for i in range(n + 1):
        t = i / n
        a = math.tau * turns * t
        z = z0 + cord + (z1 - z0 - 2 * cord) * t + pitch * 0.05 * math.sin(a * 0.17 + ph)
        k = r + 0.12 * cord * math.sin(a * 0.31 + ph)
        rows.append([bm.verts.new(((k + dr * cord) * math.cos(a), (k + dr * cord) * math.sin(a), z + dz * cord)) for dr, dz in ((-0.3, -0.96), (0.95, -0.52), (0.95, 0.52), (-0.3, 0.96))])
    step = (r + cord) * math.tau * turns / n
    for i in range(n):
        for j in range(4):
            q = (j + 1) % 4
            f = bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][q], rows[i][q]))
            for loop, uv in zip(f.loops, ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))):
                loop[layer].uv = (uv[0] * cord * 1.2, uv[1] * step)
    bm.faces.new(rows[0]), bm.faces.new(rows[-1][::-1])
    return p._add(bm, mat, 0, 1, 66, None, None, None, 0.0)


def lash(p, a, b, r, mat=ROPE, cord=0.0032):
    """Rope wound round a bundle between two points."""
    a, b = Vector(a), Vector(b)
    ob = wind(p, 0.0, (b - a).length, r, cord * 2.05, cord, mat, sides=6)
    ob.data.transform(frame(a, b - a))
    return ob


def pin(p, half, r, at_=(0, 0, 0), mat=IRON, cap=BRASS, axis=X):
    """A hinge pin with turned nuts; the shine shows where the joint moves."""
    c = Vector(at_)
    axis = Vector(axis)
    turn(p, [(0.0, -half), (r, -half), (r, half), (0.0, half)], mat, axis=axis, origin=c, sides=28)
    for s in (-1, 1):
        turn(p, [(r * 0.9, -0.004), (r * 1.55, -0.004), (r * 1.62, 0.002), (r * 1.55, 0.010), (r * 0.95, 0.013), (r * 0.62, 0.017), (0.0, 0.018)], cap, axis=axis * s, origin=c + axis * s * half, sides=6 if cap == IRON else 24)


def cloth(p, fn, nu, nv, size, mat=CANVAS, thick=0.0022):
    return p.sheet(fn, nu, nv, mat, size, thickness=thick)


def mirrored(fn):
    """Builds a left-hand part as the mirror image of a right-hand one. fn(p) makes the +X side."""
    def go(p):
        n = len(p.objects)
        fn(p)
        for ob in p.objects[n:]:
            ob.data.transform(Matrix.Diagonal((-1, 1, 1, 1)))
            ob.data.flip_normals()
    return go


# ------------------------------------------------------------ joints
def local(row, turn_=(0, 0, 0), shift=(0, 0, 0)):
    """The matrix of a joint in its parent: its place, then its rest rotation plus the pose's rotation (degrees, XYZ order)."""
    return Matrix.Translation(Vector(row[2]) + Vector(shift)) @ rot(*[a + b for a, b in zip(row[3], turn_)])


def world(table, name, pose=None):
    pose = pose or {}
    row = table[name]
    m = local(row, pose.get(name, (0, 0, 0)), pose.get(name + "@", (0, 0, 0)))
    return m if row[1] is None else world(table, row[1], pose) @ m


def joints(table, family="kit.practice."):
    out = {}
    for name, row in table.items():
        w = world(table, name).translation
        out[name] = dict(part=family + row[0] if row[0] else None, parent=row[1], in_parent_cm=[round(c * 100, 2) for c in row[2]],
                         rest_rot_deg=[round(c, 2) for c in row[3]], on_floor_frame_cm=[round(c * 100, 2) for c in w])
    return out


def assemble(p, table, parts, pose=None):
    for name, row in table.items():
        if row[0]:
            n = len(p.objects)
            parts[row[0]](p)
            place(p, n, world(table, name, pose))


def reach(hip, foot, a, b, forward=-1):
    """Two-bone leg in the Y-Z plane. Returns the X rotations (degrees) of the upper and lower bone, both of which hang along -Z.
    forward = -1 puts the middle joint towards -Y (a knee), +1 towards +Y (a hock or an elbow)."""
    dy, dz = foot[0] - hip[0], foot[1] - hip[1]
    d = min(a + b - 1e-4, max(abs(a - b) + 1e-4, math.hypot(dy, dz)))
    aim = math.atan2(dy, -dz)                                                   # 0 = straight down, + = towards +Y
    inner = math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))
    knee = math.pi - math.acos(max(-1, min(1, (a * a + b * b - d * d) / (2 * a * b))))
    return math.degrees(aim + forward * inner), math.degrees(-forward * knee)
