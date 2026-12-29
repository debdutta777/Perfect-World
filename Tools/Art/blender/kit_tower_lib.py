"""Shapes shared by the tower and opponent families. Registers no piece."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import pwkit

TAU = math.tau


# ------------------------------------------------------------ small helpers
def frame(at, normal, up=(0, 0, 1)):
    """A matrix whose +Z is the normal and whose +Y leans to 'up': for things that sit on a surface."""
    z = Vector(normal).normalized()
    u = Vector(up)
    if abs(z.dot(u.normalized())) > 0.98:
        u = Vector((0, 1, 0)) if abs(z.y) < 0.9 else Vector((1, 0, 0))
    x = u.cross(z).normalized()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(at)
    return m


def batch(p, mat, items, bevel=0.0, segments=1, grain=None):
    """Many small boxes in one mesh. items: (matrix, (sx, sy, sz))."""
    bm = bmesh.new()
    for m, s in items:
        bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((*s, 1)))
    return p._add(bm, mat, bevel, segments, 40, "box", grain, None, 0.0)


def bolts(p, mat, places, r=0.006, h=0.004, sides=6):
    """Many hexagon bolt heads in one mesh. places: (point, axis)."""
    bm = bmesh.new()
    for at, axis in places:
        m = frame(at, axis) @ Matrix.Translation((0, 0, h / 2 - 0.0008))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r * 0.9, depth=h, matrix=m)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=r * 1.45, radius2=r * 1.35, depth=h * 0.35, matrix=frame(at, axis))
    return p._add(bm, mat, 0.0005, 1, 30, "box", None, None, 0.0)


def turn(p, profile, mat, axis=(0, 0, 1), origin=(0, 0, 0), sides=48, smooth=40, bevel=0.0):
    """A lathe about any axis: profile heights run along 'axis' from 'origin'."""
    ob = p.lathe(profile, mat, sides=sides, smooth=smooth, bevel=bevel)
    ob.data.transform(Matrix.Translation(Vector(origin)) @ Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix().to_4x4())
    return ob


def section(w, d, r, n=4, cx=0.0, cy=0.0, bow=0.0):
    """A rounded rectangle, counter-clockwise from above. bow pushes the four sides outwards a little."""
    r = min(r, w * 0.499, d * 0.499)
    out = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            a = (k + i / n) * math.pi / 2
            out.append((sx * (w / 2 - r) + r * math.cos(a), sy * (d / 2 - r) + r * math.sin(a)))
    if bow:
        out = [(x * (1 + bow * (1 - (2 * y / d) ** 2)), y * (1 + bow * (1 - (2 * x / w) ** 2))) for x, y in out]
    return [(x + cx, y + cy) for x, y in out]


def loft(p, rings, mat, bevel=0.002, smooth=36, caps=True, segments=2):
    """A solid through rings of equal point count (3D points), capped at both ends. UV: perimeter by length, in metres."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    rings = [[Vector(q) for q in r] for r in rings]
    n = len(rings[0])
    around = [0.0]
    big = max(rings, key=lambda r: sum((r[i] - r[i - 1]).length for i in range(n)))
    for i in range(n):
        around.append(around[-1] + (big[(i + 1) % n] - big[i]).length)
    run = [0.0]
    for a, b in zip(rings, rings[1:]):
        run.append(run[-1] + sum((b[i] - a[i]).length for i in range(n)) / n)
    vs = [[bm.verts.new(q) for q in r] for r in rings]
    off = p.rng.random()
    for j in range(len(vs) - 1):
        for i in range(n):
            k = (i + 1) % n
            f = bm.faces.new((vs[j][i], vs[j][k], vs[j + 1][k], vs[j + 1][i]))
            for loop, uv in zip(f.loops, ((around[i], run[j]), (around[i + 1], run[j]), (around[i + 1], run[j + 1]), (around[i], run[j + 1]))):
                loop[layer].uv = (uv[0] + off, uv[1] + off)
    if caps:
        for r in (vs[0], vs[-1]):
            f = bm.faces.new(r)
            f.normal_update()
            fr = frame((0, 0, 0), f.normal).inverted()
            for loop in f.loops:
                q = fr @ loop.vert.co
                loop[layer].uv = (q.x, q.y)
    return p._add(bm, mat, bevel, segments, smooth, None, None, None, 0.0)


def limb(p, stations, mat, r=0.35, bevel=0.0025, n=4, bow=0.0, axis="z"):
    """A limb shell along an axis. stations: (t, width, depth, offset across, offset deep); r is the corner radius as a share of the depth."""
    rings = []
    for s in stations:
        t, w, d = s[:3]
        ox, oy = (*s[3:], 0, 0)[:2]
        pts = section(w, d, min(w, d) * r, n, ox, oy, bow)
        rings.append([(a, b, t) if axis == "z" else (t, a, b) if axis == "x" else (a, t, b) for a, b in pts])
    return loft(p, rings, mat, bevel=bevel)


def arc_shell(p, profile, a0, a1, thick, mat, n=24, bevel=0.002):
    """A turned shell covering only the angles a0..a1 (degrees), with real thickness: armour panels with open gaps between them."""
    outer = [Vector((r, z)) for r, z in profile]
    inner = []
    for i, q in enumerate(outer):
        t = (outer[min(i + 1, len(outer) - 1)] - outer[max(i - 1, 0)]).normalized()
        inner.append(q + Vector((-abs(t.y) if t.y else -0.0, t.x if t.y >= 0 else -t.x)) * thick)
    loop2d = outer + inner[::-1]
    bm = bmesh.new()
    cols = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        cols.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in loop2d])
    m = len(loop2d)
    for a, b in zip(cols, cols[1:]):
        for i in range(m):
            k = (i + 1) % m
            bm.faces.new((a[i], b[i], b[k], a[k]))
    # End walls as a strip of quads, so a curved profile stays flat and clean.
    h = len(outer)
    for col in (cols[0], cols[-1]):
        for i in range(h - 1):
            bm.faces.new((col[i], col[i + 1], col[m - 2 - i], col[m - 1 - i]))
    return p._add(bm, mat, bevel, 2, 36, "box", "z", None, 0.0)


def marks(p, ob, rays, mat="tower_ink", proud=0.0005):
    """Engraved lines filled with ink, laid on the real surface of ob. rays: (origin, direction, up, width, length)."""
    tree = BVHTree.FromPolygons([v.co for v in ob.data.vertices], [q.vertices for q in ob.data.polygons])
    items = []
    for o, d, up, w, l in rays:
        hit, normal, _, _ = tree.ray_cast(Vector(o), Vector(d).normalized())
        if hit is None:
            continue
        if normal.dot(Vector(d)) > 0:
            normal = -normal
        items.append((frame(hit, normal, up), (w, l, proud * 2)))
    return batch(p, mat, items) if items else None


def scale_marks(p, ob, start, end, direction, up, n, short=0.010, long=0.020, w=0.0018, every=5, shift=(0, 0, 0), mat="tower_ink"):
    """A ruler along a straight line: every fifth mark is longer, and all marks share one end."""
    a, b, u = Vector(start), Vector(end), Vector(up).normalized()
    rays = []
    for i in range(n):
        l = long if i % every == 0 else short
        rays.append((a.lerp(b, i / (n - 1)) + u * l / 2 + Vector(shift), direction, up, w, l))
    return marks(p, ob, rays, mat)


def ring_marks(p, ob, z, n, reach=1.0, short=0.010, long=0.020, w=0.0018, every=5, a0=0.0, a1=360.0, mat="tower_ink", centre=(0, 0)):
    """Degree marks round a turned part."""
    rays = []
    full = abs(a1 - a0 - 360) < 1e-6
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n if full else n - 1))
        l = long if i % every == 0 else short
        c = Vector((math.cos(a), math.sin(a), 0))
        rays.append((Vector((*centre, z + l / 2)) + c * reach, -c, (0, 0, 1), w, l))
    return marks(p, ob, rays, mat)


def dial_marks(p, centre, normal, up, r, n, a0=0.0, a1=360.0, short=0.012, long=0.024, w=0.002, every=5, mat="tower_ink", thick=0.0012):
    """Degree marks on a flat face, pointing at the centre."""
    base = frame(centre, normal, up)
    items = []
    full = abs(a1 - a0 - 360) < 1e-6
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n if full else n - 1))
        l = long if i % every == 0 else short
        items.append((base @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, r - l / 2, 0)), (w, l, thick)))
    return batch(p, mat, items)


def place(p, first, matrix):
    """Moves every shell added since p.objects had 'first' entries."""
    for ob in p.objects[first:]:
        ob.data.transform(matrix)


def finish_raw(p, bm, mats, smooth):
    """Like Part._add, for open or many-material surfaces whose winding is already right."""
    me = bpy.data.meshes.new(p.name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(p.name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(pwkit.slot(m))
    p._shade(ob, smooth)
    p.objects.append(ob)
    return ob


# ------------------------------------------------------------ stone
def stone(p, lo, hi, mat, bevel=0.010, rough=0.004, cuts=3, grain="x", rot=None):
    """A dressed block: straight enough to be masonry, uneven enough to have been cut by a chisel."""
    size = [b - a for a, b in zip(lo, hi)]
    return p.box(lo, hi, mat, bevel=min(bevel, min(size) * 0.2), segments=3, grain=grain, jitter=rough, cuts=cuts, rot=rot, smooth=30)


def relief(p, base, us, vs, depth, mats, skirt=0.05, smooth=50):
    """A carved surface: base(u, v) gives the outer plane (metres), depth(u, v, point) -> (metres inwards, material index).
    dP/du x dP/dv points out. A skirt folds the rim back so no edge shows a gap."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    e = 1e-3
    grid, idx = [], []
    for v in vs:
        row, ids = [], []
        for u in us:
            q = Vector(base(u, v))
            nrm = (Vector(base(u + e, v)) - Vector(base(u - e, v))).cross(Vector(base(u, v + e)) - Vector(base(u, v - e))).normalized()
            d, m = depth(u, v, q)
            row.append((q - nrm * d, q - nrm * skirt))
            ids.append(m)
        grid.append(row)
        idx.append(ids)
    nu, nv = len(us), len(vs)
    vs3 = [[bm.verts.new(grid[j][i][0]) for i in range(nu)] for j in range(nv)]
    for j in range(nv - 1):
        for i in range(nu - 1):
            f = bm.faces.new((vs3[j][i], vs3[j][i + 1], vs3[j + 1][i + 1], vs3[j + 1][i]))
            uc, vc = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            f.material_index = depth(uc, vc, Vector(base(uc, vc)))[1]
            for loop, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[layer].uv = (us[a], vs[b])
    if skirt:
        rim = [(0, i) for i in range(nu)] + [(j, nu - 1) for j in range(1, nv)] + [(nv - 1, i) for i in range(nu - 2, -1, -1)] + [(j, 0) for j in range(nv - 2, 0, -1)]
        back = [bm.verts.new(grid[j][i][1]) for j, i in rim]
        for a in range(len(rim)):
            b = (a + 1) % len(rim)
            (ja, ia), (jb, ib) = rim[a], rim[b]
            f = bm.faces.new((vs3[jb][ib], vs3[ja][ia], back[a], back[b]))
            f.material_index = idx[min(ja, nv - 2)][min(ia, nu - 2)]
            for loop, uv in zip(f.loops, ((us[ib], vs[jb]), (us[ia], vs[ja]), (us[ia], vs[ja] - skirt), (us[ib], vs[jb] - skirt))):
                loop[layer].uv = uv
    return finish_raw(p, bm, mats, smooth)


def lines(a, b, pitch, inner, edge=(0.006, 0.017)):
    """Grid lines from a to b that crowd round every joint at multiples of 'pitch'."""
    out = []
    for k in range(round((b - a) / pitch)):
        s = a + k * pitch
        out += [s] + [s + e for e in edge]
        lo, hi = edge[-1], pitch - edge[-1]
        out += [s + lo + (hi - lo) * i / inner for i in range(1, inner)]
        out += [s + pitch - e for e in edge[::-1]]
    return out + [b]


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def laterite(course=0.20, length=0.40, seed=0.0, fade=None, wet=None, pit=0.014, out=0.007, joint=0.020):
    """Depth rule for coursed laterite: open joints, blocks standing in and out by millimetres, and the pores of the stone.
    fade: |u| at which the relief must vanish so a neighbour continues it. wet: height below which the stone is dark."""
    def rule(u, v, q):
        c = math.floor(v / course + 1e-6)
        shift = length / 2 * (c % 2)
        b = math.floor((u + shift) / length + 1e-6)
        du, dv = (u + shift) - b * length, v - c * course
        d = min(du, length - du, dv, course - dv)
        h = noise.cell(Vector((b * 1.7 + seed, c * 2.3, 0.5)))
        h2 = noise.cell(Vector((b * 2.9 + seed + 40, c * 1.3, 7.5)))
        fine = noise.noise(q * 14 + Vector((seed, 0, 0)))
        groove = joint * (1 - smoothstep(0.0, 0.016 + 0.008 * fine, d))
        depth = groove + out * (0.5 + 0.5 * h)
        d1 = noise.voronoi(q * 21 + Vector((seed, 3, 0)))[0][0]
        d2 = noise.voronoi(q * 11 + Vector((0, seed, 9)))[0][0]
        many = smoothstep(-0.30, 0.35, noise.noise(q * 3.1 + Vector((0, seed, 4))))
        depth += pit * many * (1 - smoothstep(0.12, 0.46, d1)) + pit * 1.2 * many * (1 - smoothstep(0.05, 0.34, d2))
        depth += 0.0025 * (1 + fine)
        if fade is not None:
            k = smoothstep(0.0, 0.03, fade - abs(u))
            depth = depth * k + (groove if d == min(dv, course - dv) else 0.004) * (1 - k)
        # The waterline follows the joints: a course is wet up to 'wet', and here and there one block more has drawn water up.
        m = 3 if wet and (c + 0.5) * course + 0.55 * course * h2 < wet else (1 if h > 0.45 else 2 if h < -0.55 else 0)
        return depth, m
    return rule


LATERITE = ("tower_laterite", "tower_laterite_deep", "tower_laterite_pale", "tower_laterite_wet")


class HexField:
    """Columnar basalt in plan: a hexagon grid whose centres wander, so every cell is an uneven hexagon that still fits its neighbours."""

    def __init__(self, rng, w, h, wobble, nx=None, ny=None, origin=(0, 0)):
        self.rng, self.w, self.h, self.wobble, self.nx, self.ny, self.o = rng, w, h, wobble, nx, ny, origin
        self.j = {}

    def key(self, i, j):
        return (i % self.nx if self.nx else i, j % self.ny if self.ny else j)

    def centre(self, i, j):
        k = self.key(i, j)
        if k not in self.j:
            self.j[k] = (self.rng.uniform(-1, 1) * self.wobble, self.rng.uniform(-1, 1) * self.wobble)
        return Vector((self.o[0] + (i + 0.5 * (j % 2)) * self.w + self.j[k][0], self.o[1] + j * self.h + self.j[k][1]))

    def cell(self, i, j):
        o = j % 2
        around = [(i + 1, j), (i + o, j + 1), (i + o - 1, j + 1), (i - 1, j), (i + o - 1, j - 1), (i + o, j - 1)]
        c = self.centre(i, j)
        n = [self.centre(*a) for a in around]
        return c, [(c + n[k] + n[(k + 1) % 6]) / 3 for k in range(6)]


def column(corners, z0, z1, seed, joints=(), gap=0.004, lean=(0.0, 0.0), tilt=(0.0, 0.0), rough=0.006, chip=0.014, step=0.16, open_joint=0.007):
    """One basalt column as a closed solid in its own bmesh: worn corners, cross joints, chipped rim, a slightly dished top at or below z1."""
    c = sum(corners, Vector((0, 0))) / len(corners)
    s = Vector((seed * 7.13 % 91, seed * 3.7 % 57, seed * 1.9 % 33))
    outline = []
    for k, q in enumerate(corners):
        a, b = corners[k - 1], corners[(k + 1) % len(corners)]
        da, db = (a - q).normalized(), (b - q).normalized()
        r = 0.018
        outline += [q + da * r, q + (da + db) * r * 0.30, q + db * r]
        run = b - db * -0.0 - q
        outline += [q + run * 0.36, q + run * 0.64]
    ap = min((q - c).length for q in outline)
    n = len(outline)
    perim = [0.0]
    for i in range(n):
        perim.append(perim[-1] + (outline[(i + 1) % n] - outline[i]).length)

    def ring(inset, z, chips=0.0):
        out = []
        for q in outline:
            local = q - c
            nv = noise.noise_vector(Vector((local.x * 5, local.y * 5, z * 2.2)) + s)
            k = 0.0
            if chips:
                f = noise.noise(Vector((local.x * 11, local.y * 11, z * 5)) + s)
                k = chips * smoothstep(0.12, 0.42, f)
            r = local * (1 - (gap + inset + k + rough * (0.5 + 0.5 * nv.z)) / ap)
            out.append((c + r + Vector((nv.x, nv.y)) * rough * 0.35, z - k * 0.8))
        return out
    prof = [ring(0, z0)]
    zs = sorted(j for j in joints if z0 + 0.10 < j < z1 - 0.10)
    last = z0
    for j in [*zs, None]:
        end = (j if j is not None else z1) - 0.018
        m = max(1, round((end - last) / step))
        prof += [ring(0, last + (end - last) * i / m) for i in range(1, m + 1)]
        if j is not None:
            prof += [ring(open_joint * 0.8, j - 0.003, chip * 0.7), ring(open_joint * 1.3, j + 0.002), ring(0, j + 0.017, chip * 0.7)]
            last = j + 0.017
    prof += [ring(0.005, z1 - 0.006, chip), ring(0.015, z1 - 0.0005, chip)]
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    ou, ov = (seed * 0.37) % 1.0, (seed * 0.61) % 1.0

    def lift(q, z):
        t = min(0.0, (q - c).x * tilt[0] + (q - c).y * tilt[1] - (abs(tilt[0]) + abs(tilt[1])) * ap) if z > z1 - 0.05 else 0.0
        zz = z + t
        return bm.verts.new((q.x + lean[0] * (zz - z0), q.y + lean[1] * (zz - z0), zz))
    rows = [[lift(q, z) for q, z in r] for r in prof]
    bm.faces.new(rows[0][::-1])
    for j in range(len(rows) - 1):
        for i in range(n):
            k = (i + 1) % n
            f = bm.faces.new((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]))
            for loop, (uu, vv) in zip(f.loops, ((perim[i], prof[j][i][1]), (perim[i + 1], prof[j][k][1]), (perim[i + 1], prof[j + 1][k][1]), (perim[i], prof[j + 1][i][1]))):
                loop[layer].uv = (uu + ou, vv + ov)
    top = [q for q, _ in prof[-1]]
    prev = rows[-1]
    for frac in (0.80, 0.52, 0.24):
        cur = []
        for q in top:
            r = c + (q - c) * frac
            dish = 0.0005 + 0.0065 * (0.5 + 0.5 * noise.noise(Vector((*(r - c) * 7, 0)) + s)) * (1 - frac * 0.5)
            cur.append(lift(r, z1 - dish))
        for i in range(n):
            k = (i + 1) % n
            bm.faces.new((prev[i], prev[k], cur[k], cur[i]))
        prev = cur
    mid = lift(c, z1 - 0.004)
    for i in range(n):
        bm.faces.new((prev[i], prev[(i + 1) % n], mid))
    for f in bm.faces:
        f.normal_update()
        if abs(f.normal.z) > 0.8:
            for loop in f.loops:
                loop[layer].uv = (loop.vert.co.x + ou, loop.vert.co.y + ov)
    return bm


def cut(bm, at, outward):
    """Cuts a closed solid flat at a tile edge and closes the cut."""
    layer = bm.loops.layers.uv.active
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-6, plane_co=at, plane_no=outward, clear_outer=True)
    rim = [e for e in bm.edges if e.is_boundary]
    if rim:
        made = bmesh.ops.holes_fill(bm, edges=rim, sides=0)
        for f in made["faces"]:
            for loop in f.loops:
                co = loop.vert.co
                loop[layer].uv = (co.x + co.y, co.z)
    return bm


def gather(p, solids, mat, smooth=34):
    """Joins many bmesh solids of one material into one shell."""
    bm = bmesh.new()
    tmp = bpy.data.meshes.new("tmp")
    for s in solids:
        if len(s.faces):
            s.to_mesh(tmp)
            bm.from_mesh(tmp)
        s.free()
    bpy.data.meshes.remove(tmp)
    return p._add(bm, mat, 0, 1, smooth, None, None, None, 0.0)


def pitted_cap(p, outline, z0, z1, mat, seed, pit=0.011, step=0.022, bevel=0.018):
    """A coping stone of any plan: worn arris, pores on the sides and the top. outline runs counter-clockwise."""
    pts = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        a, b = Vector(a), Vector(b)
        k = max(1, round((b - a).length / step))
        pts += [a.lerp(b, i / k) for i in range(k)]
    n = len(pts)
    c = sum(pts, Vector((0, 0))) / n
    nr = [Vector(((pts[(i + 2) % n] - pts[i - 2]).y, -(pts[(i + 2) % n] - pts[i - 2]).x)).normalized() for i in range(n)]
    ap = min((q - c).length for q in pts)

    def pore(q):
        many = 0.3 + 0.7 * max(0.0, noise.noise(q * 3.1 + Vector((0, seed, 4))) + 0.5)
        return pit * many * (1 - smoothstep(0.10, 0.46, noise.voronoi(q * 21 + Vector((seed, 3, 0)))[0][0])) + 0.002 * (1 + noise.noise(q * 14 + Vector((seed, 0, 0))))
    rings = [[(q.x, q.y, z0) for q in ((a - m * bevel * 0.6) for a, m in zip(pts, nr))]]
    k = max(2, round((z1 - z0 - 2 * bevel) / step))
    for j in range(k + 1):
        z = z0 + bevel * 0.6 + (z1 - z0 - bevel * 1.6) * j / k
        rings.append([(*(a - m * pore(Vector((a.x, a.y, z)))), z) for a, m in zip(pts, nr)])
    m3 = max(4, round(ap / step))
    for j in range(m3):
        f = j / m3
        row = []
        for a, m in zip(pts, nr):
            q = (a - m * bevel * 0.7) * (1 - f) + c * f
            row.append((q.x, q.y, z1 - pore(Vector((q.x, q.y, z1))) * min(1.0, 0.3 + f * 6)))
        rings.append(row)
    return loft(p, rings, mat, bevel=0.0, smooth=50)


def pores(p, ob, per_m2=420, mat="tower_laterite_pore", lo=0.0025, hi=0.0095, keep=None):
    """The open worm holes of laterite: small dark uneven flecks that lie on the faces of ob. keep(point, normal) can refuse a place."""
    me, rng = ob.data, p.rng
    bm = bmesh.new()
    for poly in me.polygons:
        want = poly.area * per_m2
        for _ in range(int(want) + (rng.random() < want % 1)):
            q = [me.vertices[i].co for i in poly.vertices]
            a, b = rng.random(), rng.random()
            at = (q[0] * (1 - a) + q[1] * a) * (1 - b) + (q[-1] * (1 - a) + q[min(2, len(q) - 1)] * a) * b
            if keep and not keep(at, poly.normal):
                continue
            r = lo + (hi - lo) * rng.random() ** 2.2
            m = frame(at + poly.normal * 0.0009, poly.normal) @ Matrix.Rotation(rng.random() * TAU, 4, "Z")
            long = rng.uniform(1.0, 2.1)
            vs = [bm.verts.new(m @ Vector((r * long * k * math.cos(t), r * k * math.sin(t), -0.0006))) for t, k in ((TAU * i / 7, rng.uniform(0.65, 1.15)) for i in range(7))]
            bm.faces.new(vs)
    layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for loop in f.loops:
            loop[layer].uv = (loop.vert.co.x + loop.vert.co.y, loop.vert.co.z)
    return finish_raw(p, bm, [mat], 60)


def slab(p, lo, hi, seed, mats, cell=0.018, bevel=0.012, pit=0.013):
    """One pitted laterite block with a worn arris: five relief faces share the same rounded box, so the corners meet."""
    lo, hi = Vector(lo), Vector(hi)
    size = hi - lo
    n = [max(3, round(s / cell)) for s in size]
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    seen = {}

    def vert(q):
        k = tuple(round(c, 5) for c in q)
        if k not in seen:
            r = Vector(q)
            inner = Vector([min(max(r[a], lo[a] + bevel), hi[a] - bevel) for a in range(3)])
            d = r - inner
            nrm = d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))
            r = inner + nrm * min(d.length, bevel)
            s = r * 21 + Vector((seed, 3, 0))
            many = 0.35 + 0.65 * max(0.0, noise.noise(r * 3.1 + Vector((0, seed, 4))) + 0.5)
            d1 = noise.voronoi(s)[0][0]
            dep = pit * many * max(0.0, 1 - (d1 / 0.44) ** 2) + 0.0025 * (1 + noise.noise(r * 14 + Vector((seed, 0, 0))))
            seen[k] = bm.verts.new(r - nrm * dep)
        return seen[k]
    for ax in range(3):
        b, c = (ax + 1) % 3, (ax + 2) % 3
        for side in (0, 1):
            for i in range(n[b]):
                for j in range(n[c]):
                    quad, uv = [], []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)) if side else ((0, 0), (0, 1), (1, 1), (1, 0)):
                        q = [0, 0, 0]
                        q[ax] = hi[ax] if side else lo[ax]
                        q[b] = lo[b] + size[b] * (i + di) / n[b]
                        q[c] = lo[c] + size[c] * (j + dj) / n[c]
                        quad.append(vert(q))
                        uv.append((q[b] + seed * 0.13, q[c] + seed * 0.07))
                    f = bm.faces.new(quad)
                    for loop, w in zip(f.loops, uv):
                        loop[layer].uv = w
    ob = p._add(bm, mats, 0, 1, 50, None, None, None, 0.0)
    ob["pores"] = 1
    return ob


def pore_all(p, first, per_m2=420, keep=None):
    """Pores for every block added since 'first', once their shape is final."""
    for ob in [o for o in p.objects[first:] if o.get("pores")]:
        pores(p, ob, per_m2, keep=keep)
