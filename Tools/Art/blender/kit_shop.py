"""Shops, club hall and children's home: shared builders for small goods, joinery and cloth.

Sizes come from the core's furniture rows ("asset.lane.furniture.<id>"); each builder's docstring gives them in centimetres.
kit_shop_b.py holds the hall and household furniture, kit_shop_c.py the shop fittings, kit_shop_d.py the workshop and the
stationer, kit_shop_e.py the tea shop, kit_shop_f.py the children's home. Importing this module registers them all."""
import math

import bpy
from mathutils import Euler, Matrix, Vector, noise

from pwkit import piece, slot

TAU = 2 * math.pi


# ------------------------------------------------------------ many small solids in one shell per slot
def _box_template():
    """Chamfered cube topology: vertex id = corner * 3 + axis. Faces wound outward."""
    corners = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    vid = lambda c, a: corners.index(c) * 3 + a
    pos = lambda v: Vector([corners[v // 3][i] * (1.0 if i == v % 3 else 0.8) for i in range(3)])
    faces = []
    for a in range(3):
        o = [i for i in range(3) if i != a]
        for s in (-1, 1):
            ring = []
            for q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = [0, 0, 0]
                c[a], c[o[0]], c[o[1]] = s, q[0], q[1]
                ring.append(vid(tuple(c), a))
            faces.append(ring)
    for c_axis in range(3):
        a, b = [i for i in range(3) if i != c_axis]
        for sa in (-1, 1):
            for sb in (-1, 1):
                lo, hi = [0, 0, 0], [0, 0, 0]
                lo[c_axis], hi[c_axis] = -1, 1
                lo[a] = hi[a] = sa
                lo[b] = hi[b] = sb
                faces.append([vid(tuple(lo), a), vid(tuple(hi), a), vid(tuple(hi), b), vid(tuple(lo), b)])
    for c in corners:
        faces.append([vid(c, 0), vid(c, 1), vid(c, 2)])
    out = []
    for f in faces:
        n = (pos(f[1]) - pos(f[0])).cross(pos(f[2]) - pos(f[0]))
        out.append(f if n.dot(sum((pos(v) for v in f), Vector())) > 0 else f[::-1])
    return corners, out


CORNERS, BOX_FACES = _box_template()
CUBE = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
CUBE_FACES = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]


class Bulk:
    """Collects boxes, turned shapes, lofts and rods, then makes one shell per slot. Far quicker than one object each."""

    def __init__(self, p):
        self.p, self.parts, self.m = p, {}, Matrix.Identity(4)

    def at(self, x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0, s=1.0):
        """Sets the frame every following shape is built in. Call with nothing to go back to the piece's own axes."""
        self.m = Matrix.Translation((x, y, z)) @ Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
        return self

    def raw(self, mat, verts, faces, uvs):
        vs, fs, us = self.parts.setdefault(mat, ([], [], []))
        base = len(vs)
        vs.extend(self.m @ Vector(v) for v in verts)
        fs.extend([base + i for i in f] for f in faces)
        us.extend(uvs)

    def box(self, lo, hi, mat, b=0.002, rot=None, pivot=None, grain=None, foot=None):
        """Chamfered box; paper-thin edges (0.6 mm or less) stay square, as nobody can see them. foot=(dx, dy, scale) moves and
        scales the lower end: splayed or tapered legs."""
        lo, hi = Vector(map(min, lo, hi)), Vector(map(max, lo, hi))
        size, mid = hi - lo, (hi + lo) / 2
        b = min(b, min(size) * 0.42)
        verts, box_faces = [], CUBE_FACES if b <= 0.0006 else BOX_FACES
        if box_faces is CUBE_FACES:
            verts = [Vector([c[i] * size[i] / 2 for i in range(3)]) for c in CUBE]
        else:
            for c in CORNERS:
                for a in range(3):
                    verts.append(Vector([c[i] * (size[i] / 2 - (0 if i == a else b)) for i in range(3)]))
        g = {"x": 0, "y": 1, "z": 2}.get(grain, max(range(3), key=lambda i: size[i]))
        du, dv = self.p.rng.random(), self.p.rng.random()
        uvs = []
        for f in box_faces:
            n = (verts[f[1]] - verts[f[0]]).cross(verts[f[2]] - verts[f[0]])
            axis = max(range(3), key=lambda i: abs(n[i]))
            o = [i for i in range(3) if i != axis]
            v_axis = g if g in o else o[1]
            u_axis = o[0] if o[1] == v_axis else o[1]
            uvs.extend((verts[i][u_axis] + du, verts[i][v_axis] + dv) for i in f)
        if foot:
            for v in verts:
                t = 0.5 - v.z / size.z
                k = 1 + (foot[2] - 1) * t
                v.x, v.y = v.x * k + foot[0] * t, v.y * k + foot[1] * t
        if rot:
            r = Euler([math.radians(a) for a in rot]).to_matrix()
            pv = Vector(pivot) if pivot else mid
            verts = [pv + r @ (v + mid - pv) for v in verts]
        else:
            verts = [v + mid for v in verts]
        self.raw(mat, verts, box_faces, uvs)

    def loft(self, rings, mat, caps=(True, True), closed=False):
        """Skins rings of equal length, each counter-clockwise when seen from the end of the loft."""
        n, verts, faces, uvs = len(rings[0]), [], [], []
        rings = [[Vector(q) for q in r] for r in rings]
        for r in rings:
            verts.extend(r)
        lengths = [sum((r[(i + 1) % n] - r[i]).length for i in range(n)) for r in rings]
        wide = rings[lengths.index(max(lengths))]
        us = [0.0]
        for i in range(n):
            us.append(us[-1] + (wide[(i + 1) % n] - wide[i]).length)
        off, vs = self.p.rng.random(), [0.0]
        loop = rings + [rings[0]] if closed else rings
        for a, b in zip(loop, loop[1:]):
            vs.append(vs[-1] + sum((b[i] - a[i]).length for i in range(0, n, max(1, n // 4))) / len(range(0, n, max(1, n // 4))))
        count = len(rings)
        for j in range(count if closed else count - 1):
            jj = (j + 1) % count
            for i in range(n):
                k = (i + 1) % n
                faces.append([j * n + i, j * n + k, jj * n + k, jj * n + i])
                uvs.extend(((us[i] + off, vs[j]), (us[i + 1] + off, vs[j]), (us[i + 1] + off, vs[j + 1]), (us[i] + off, vs[j + 1])))
        if not closed:
            for want, ring, start in ((caps[0], range(n - 1, -1, -1), 0), (caps[1], range(n), (count - 1) * n)):
                if want:
                    f = [start + i for i in ring]
                    faces.append(f)
                    c = [verts[i] for i in f]
                    nrm = (c[n // 3] - c[0]).cross(c[2 * n // 3] - c[0])
                    axis = max(range(3), key=lambda i: abs(nrm[i]))
                    o = [i for i in range(3) if i != axis]
                    uvs.extend((q[o[0]], q[o[1]]) for q in c)
        if closed or all(caps):  # wind outward whichever way round the caller listed the section
            c0, start, vol = verts[0], 0, 0.0
            for f in faces:
                for i in range(1, len(f) - 1):
                    vol += (verts[f[0]] - c0).dot((verts[f[i]] - c0).cross(verts[f[i + 1]] - c0))
            if vol < 0:
                flipped = []
                for f in faces:
                    flipped.extend(uvs[start:start + len(f)][::-1])
                    start += len(f)
                faces, uvs = [f[::-1] for f in faces], flipped
        self.raw(mat, verts, faces, uvs)

    def rev(self, base, profile, mat, n=20, axis=(0, 0, 1), squash=1.0):
        """Turns [(radius, distance along axis), ...] about an axis through base."""
        q = Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix()
        base = Vector(base)
        rings = [[base + q @ Vector((max(r, 6e-4) * math.cos(TAU * i / n), max(r, 6e-4) * math.sin(TAU * i / n) * squash, h)) for i in range(n)]
                 for r, h in profile]
        self.loft(rings, mat)

    def rod(self, points, r, mat, n=8, closed=False, r_end=None):
        """A round bar through points: handles, wires, string, rails."""
        pts = [Vector(q) for q in points]
        m = len(pts)
        tang = []
        for i in range(m):
            a = pts[(i - 1) % m] if closed or i else pts[0]
            c = pts[(i + 1) % m] if closed or i < m - 1 else pts[-1]
            tang.append((c - a).normalized())
        up = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
        side = tang[0].cross(up).normalized()
        rings = []
        for i in range(m):
            if i:
                side = tang[i - 1].rotation_difference(tang[i]) @ side
            side = (side - tang[i] * side.dot(tang[i])).normalized()
            other = tang[i].cross(side)
            rr = r if r_end is None else r + (r_end - r) * i / (m - 1)
            rings.append([pts[i] + (side * math.cos(TAU * k / n) + other * math.sin(TAU * k / n)) * rr for k in range(n)])
        self.loft(rings, mat, closed=closed)

    def strut(self, a, c, w, t, mat, bev=0.003, side=(0, 1, 0)):
        """A flat bar w x t from point a to point c; its t side faces the direction given."""
        a, c = Vector(a), Vector(c)
        z = (c - a).normalized()
        y = (Vector(side) - z * z.dot(Vector(side))).normalized()
        old, ln = self.m, (c - a).length
        self.m = old @ Matrix.Translation((a + c) / 2) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()
        self.box((-w / 2, -t / 2, -ln / 2), (w / 2, t / 2, ln / 2), mat, bev, grain="z")
        self.m = old

    def ring(self, centre, radius, r, mat, axis=(0, 0, 1), n=8, m=24):
        q = Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix()
        self.rod([Vector(centre) + q @ Vector((radius * math.cos(TAU * i / m), radius * math.sin(TAU * i / m), 0)) for i in range(m)], r, mat, n, True)

    def grains(self, fn, count, mat, size, long=1.4, lift=0.3):
        """Loose grains resting on the surface fn(u, v)."""
        rng = self.p.rng
        for _ in range(count):
            c = Vector(fn(rng.random(), rng.random())) + Vector((0, 0, size * lift))
            r = Euler((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, TAU))).to_matrix()
            v = [c + r @ Vector(q) * size for q in ((long, 0, 0), (0, 1, 0), (-long, 0, 0), (0, -1, 0), (0, 0, 0.8), (0, 0, -0.8))]
            f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
            self.raw(mat, v, f, [(0, 0), (0.01, 0), (0, 0.01)] * 8)

    def done(self, smooth=50):
        for mat, (vs, fs, us) in self.parts.items():
            me = bpy.data.meshes.new(self.p.name)
            me.from_pydata(vs, [], fs)
            layer = me.uv_layers.new(name="UVMap")
            layer.data.foreach_set("uv", [c for uv in us for c in uv])
            me.materials.append(slot(mat))
            ob = bpy.data.objects.new(self.p.name, me)
            bpy.context.scene.collection.objects.link(ob)
            self.p._shade(ob, smooth)
            self.p.objects.append(ob)
        self.parts = {}


def cloth(p, fn, nu, nv, size, mats, pick=None, thick=0.003):
    """A cloth surface fn(u, v) whose pattern is woven from several slots: pick(i, j) gives the index into mats for one cell."""
    verts = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    faces, uvs, idx = [], [], []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
            uvs += [(c / nu * size[0], d / nv * size[1]) for c, d in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            idx.append(pick(i, j) if pick else 0)
    me = bpy.data.meshes.new(p.name)
    me.from_pydata(verts, [], faces)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for uv in uvs for c in uv])
    for m in mats:
        me.materials.append(slot(m))
    me.polygons.foreach_set("material_index", idx)
    ob = bpy.data.objects.new(p.name, me)
    bpy.context.scene.collection.objects.link(ob)
    if thick:
        mod = ob.modifiers.new("solid", "SOLIDIFY")
        mod.thickness, mod.offset = thick, 1
        p._apply(ob)
    p._shade(ob, 80)
    p.objects.append(ob)
    return ob


def wob(x, y=0.0, z=0.0, f=4.0):
    """Smooth noise in -1..1, for sag, lumps and creases."""
    return noise.noise(Vector((x * f + 7.3, y * f - 2.1, z * f + 4.4)))


# ------------------------------------------------------------ joinery
def planks(b, x0, x1, y0, y1, z0, z1, n, mat, gap=0.002, along="x", mended=None, mend="wood_pale", bev=0.003):
    """A boarded top: n boards side by side with a hair of a gap, each its own width, height and grain."""
    rng = b.p.rng
    cuts = [0.0] + [(i + rng.uniform(-0.10, 0.10)) / n for i in range(1, n)] + [1.0]
    for i in range(n):
        lo, hi = cuts[i], cuts[i + 1]
        dz = rng.uniform(-0.0008, 0.0) if i % 2 else 0.0
        end = rng.uniform(0, 0.002)
        m = mend if i == mended else mat
        if along == "x":
            b.box((x0 + end, y0 + (y1 - y0) * lo + gap / 2, z0), (x1 - end, y0 + (y1 - y0) * hi - gap / 2, z1 + dz), m, bev, grain="x")
        else:
            b.box((x0 + (x1 - x0) * lo + gap / 2, y0 + end, z0), (x0 + (x1 - x0) * hi - gap / 2, y1 - end, z1 + dz), m, bev, grain="y")


def table_frame(b, w, d, z_top, leg, mat, inset=0.03, apron=0.09, stretch=0.16, taper=0.72, centre=True):
    """Four tapered legs, aprons and an H stretcher under a top whose underside is z_top."""
    hx, hy = w / 2 - inset - leg / 2, d / 2 - inset - leg / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * hx - leg / 2, sy * hy - leg / 2, 0), (sx * hx + leg / 2, sy * hy + leg / 2, z_top), mat, 0.004, grain="z", foot=(sx * leg * 0.12, sy * leg * 0.12, taper))
    t = 0.022
    for s in (-1, 1):
        if apron:
            b.box((-hx + leg / 2, s * (hy + leg / 2 - 0.006) - t / 2 - s * t / 2, z_top - apron), (hx - leg / 2, s * (hy + leg / 2 - 0.006) + t / 2 - s * t / 2, z_top), mat, 0.002, grain="x")
            b.box((s * (hx + leg / 2 - 0.006) - t / 2 - s * t / 2, -hy + leg / 2, z_top - apron), (s * (hx + leg / 2 - 0.006) + t / 2 - s * t / 2, hy - leg / 2, z_top), mat, 0.002, grain="y")
        if stretch:
            b.box((s * hx - 0.011, -hy + leg * 0.3, stretch - 0.02), (s * hx + 0.011, hy - leg * 0.3, stretch + 0.02), mat, 0.003, grain="y")
    if stretch and centre:
        b.box((-hx + 0.008, -0.018, stretch - 0.012), (hx - 0.008, 0.018, stretch + 0.012), mat, 0.003, grain="x")


def drawer(b, x0, x1, z0, z1, y, mat, pull="brass", face=-1, panel=True):
    """A drawer or door front standing 14 mm proud of the plane y, with a shadow gap, a raised field and a knob."""
    a, c = sorted((y, y + face * 0.016))
    b.box((x0 + 0.003, a, z0 + 0.003), (x1 - 0.003, c, z1 - 0.003), mat, 0.003, grain="x")
    if panel and z1 - z0 > 0.10 and x1 - x0 > 0.14:
        a, c = sorted((y + face * 0.014, y + face * 0.021))
        b.box((x0 + 0.030, a, z0 + 0.030), (x1 - 0.030, c, z1 - 0.030), mat, 0.004, grain="x")
    if pull:
        k = y + face * 0.018
        b.rev(((x0 + x1) / 2, k, (z0 + z1) / 2), [(0.004, 0), (0.0045, 0.012), (0.011, 0.018), (0.013, 0.024), (0.009, 0.030), (0, 0.032)], pull, 14, axis=(0, face, 0))


def panelled(b, x0, x1, z0, z1, y, mat, bays, face=-1, field=None, rail=0.06, thick=0.022):
    """A framed and panelled wall of joinery on the plane y (outer face), fields set back 10 mm."""
    a, c = sorted((y, y - face * thick))
    for lo, hi in ((z0, z0 + rail * 1.3), (z1 - rail, z1)):
        b.box((x0, a, lo), (x1, c, hi), mat, 0.003, grain="x")
    w = (x1 - x0) / bays
    for i in range(bays + 1):
        xm = x0 + i * w
        lo, hi = max(x0, xm - rail / 2), min(x1, xm + rail / 2)
        b.box((lo, a, z0 + rail * 1.3), (hi, c, z1 - rail), mat, 0.003, grain="z")
    for i in range(bays):
        l, r = x0 + i * w + (rail / 2 if i else rail / 2), x0 + (i + 1) * w - rail / 2
        a2, c2 = sorted((y - face * 0.010, y - face * 0.018))
        b.box((l - 0.004, a2, z0 + rail * 1.3 - 0.004), (r + 0.004, c2, z1 - rail + 0.004), field or mat, 0.001, grain="z")
        a2, c2 = sorted((y - face * 0.003, y - face * 0.013))
        b.box((l + 0.035, a2, z0 + rail * 1.3 + 0.035), (r - 0.035, c2, z1 - rail - 0.035), field or mat, 0.006, grain="z")


# ------------------------------------------------------------ small goods
BOOKS = ("shop_book_red", "shop_book_blue", "shop_book_green", "shop_book_yellow", "shop_book_brown", "shop_book_pink")
TINS = ("steel_yellow", "shop_tin_red", "shop_tin_blue", "steel_cream", "steel_green")


def book(b, x, y, z, t, h, d, cover, lean=0.0):
    """A bound book standing with its spine to -Y; x is its left side, y the spine plane. Returns the next free x."""
    piv = (x, y, z)
    r = (0, lean, 0) if lean else None
    for lo in (0.0, t - 0.0022):
        b.box((x + lo, y + 0.002, z), (x + lo + 0.0022, y + d, z + h), cover, 0.0006, r, piv, grain="z")
    b.box((x, y, z), (x + t, y + 0.0035, z + h), cover, 0.0014, r, piv, grain="z")
    b.box((x + 0.0018, y + 0.003, z + 0.003), (x + t - 0.0018, y + d - 0.003, z + h - 0.003), "shop_paper", 0.0004, r, piv, grain="z")
    return x + t + 0.0006


def notebooks(b, x, y, z, w, d, count, cover, t=0.007, jog=0.004, lite=False):
    """A pile of soft-covered exercise books, centred on x, y. Returns the height of the pile's top."""
    rng = b.p.rng
    for i in range(count):
        c = cover if isinstance(cover, str) else cover[i % len(cover)]
        dx, dy, rz = rng.uniform(-jog, jog), rng.uniform(-jog, jog), rng.uniform(-1.6, 1.6)
        lo, hi = (x - w / 2 + dx, y - d / 2 + dy, z), (x + w / 2 + dx, y + d / 2 + dy, z + t)
        b.box((lo[0] + 0.001, lo[1] + 0.001, z + 0.0008), (hi[0] - 0.0015, hi[1] - 0.001, z + t - 0.0008), "shop_paper", 0.0004, (0, 0, rz), (x, y, z))
        for q in ((t - 0.0009,) if lite else (0.0, t - 0.0009)):
            b.box((lo[0], lo[1], z + q), (hi[0], hi[1], z + q + 0.0009), c, 0.0003, (0, 0, rz), (x, y, z))
        if not lite:
            b.box((lo[0] - 0.0004, lo[1] + 0.0002, z + 0.0002), (lo[0] + 0.0012, hi[1] - 0.0002, z + t - 0.0002), c, 0.0004, (0, 0, rz), (x, y, z))
        z += t + 0.0002
    return z


LABELS = ("shop_paper", "shop_paper", "shop_paper_yellow", "shop_paper_pink", "shop_paper_blue")


def label(b, x0, x1, z0, z1, y, rot=None, pivot=None):
    """A printed label with no words on it: a tinted ground, a colour band, a round device or two bars. Faces -Y at the plane y."""
    rng = b.p.rng
    ink, w, h = rng.choice(BOOKS), x1 - x0, z1 - z0
    b.box((x0, y - 0.0010, z0), (x1, y + 0.0012, z1), rng.choice(LABELS), 0.0004, rot, pivot)
    if h > 0.026:
        b.box((x0 + 0.0008, y - 0.0014, z1 - h * 0.30), (x1 - 0.0008, y, z1 - h * 0.08), ink, 0.0003, rot, pivot)
        if rot is None and rng.random() < 0.6:
            b.rev(((x0 + x1) / 2, y - 0.0008, z0 + h * 0.36), [(min(w, h) * 0.24, 0), (min(w, h) * 0.235, 0.0007), (0, 0.0008)], rng.choice(BOOKS), 16, axis=(0, -1, 0))
        else:
            for k in (0.18, 0.38):
                b.box((x0 + w * 0.14, y - 0.0013, z0 + h * k), (x1 - w * (0.14 + k * 0.6), y, z0 + h * (k + 0.07)), "shop_ink", 0.0002, rot, pivot)


def tin(b, x, y, z, r, h, mat, band="shop_paper", n=14):
    """A lidded tin with rolled rims and a plain paper band."""
    b.rev((x, y, z), [(0, 0.001), (r * 0.94, 0.001), (r, 0.003), (r, 0.006), (r * 0.975, 0.008), (r * 0.975, h * 0.80), (r * 1.01, h * 0.80 + 0.002), (r * 1.01, h - 0.004),
                      (r * 0.97, h), (r * 0.90, h - 0.003), (0, h - 0.003)], mat, n)
    if band:
        b.rev((x, y, z), [(r * 0.978, h * 0.18), (r * 0.992, h * 0.18 + 0.0006), (r * 0.992, h * 0.68), (r * 0.978, h * 0.68 + 0.0006)], band if band != "shop_paper" else b.p.rng.choice(LABELS), n)
        ink, k = b.p.rng.choice(BOOKS), b.p.rng.choice((0.50, 0.24))
        b.rev((x, y, z), [(r * 0.990, h * k), (r * 0.9965, h * k + 0.0004), (r * 0.9965, h * (k + 0.13)), (r * 0.990, h * (k + 0.13) + 0.0004)], ink, n)


def jar(b, x, y, z, r, h, inside, lid="shop_tin_red", level=0.72, n=20):
    """A glass jar with a screw lid. The kit's glass is opaque in the engine, so a stocked jar is drawn as its contents behind a
    gloss: contents up to the fill line, pale glass above. inside=None gives only foot, shoulder and lid round real contents;
    jar_glass adds the missing wall in a separate piece."""
    fill = max(0.03, 0.78 * level) * h
    if inside:
        b.rev((x, y, z), [(0, 0.0), (r * 0.90, 0.0), (r, 0.008), (r, fill), (r * 0.985, fill + 0.0004), (0, fill + 0.0004)], inside, n)
        b.rev((x, y, z), [(0, fill - 0.002), (r * 0.985, fill - 0.002), (r * 0.985, h * 0.785), (r * 0.80, h * 0.87), (r * 0.80, h * 0.93), (0, h * 0.93)], "shop_glass_pale", n)
    else:
        b.rev((x, y, z), [(0, 0.0), (r * 0.90, 0.0), (r, 0.006), (r, 0.009), (r * 0.93, 0.0095), (r * 0.88, 0.004), (0, 0.004)], "shop_glass_pale", n)
        b.rev((x, y, z), [(r * 0.985, h * 0.80), (r * 0.985, h * 0.805), (r * 0.80, h * 0.875), (r * 0.80, h * 0.93), (0, h * 0.93), (0, h * 0.915), (r * 0.76, h * 0.915), (r * 0.76, h * 0.87), (r * 0.96, h * 0.80)], "shop_glass_pale", n)
    b.rev((x, y, z + h * 0.885), [(r * 0.81, 0), (r * 0.86, 0.0), (r * 0.87, 0.002), (r * 0.87, h * 0.10), (r * 0.83, h * 0.115), (0, h * 0.115)], lid, n)


def jar_glass(b, x, y, z, r, h, n=40):
    b.rev((x, y, z), [(r * 0.997, 0.0092), (r, 0.0095), (r, h * 0.80), (r * 0.997, h * 0.8003), (r * 0.965, h * 0.80), (r * 0.965, 0.0097), (r * 0.997, 0.0092)], "shop_glass", n)


def bottle(b, x, y, z, r, h, mat, cap="shop_tin_red", band="shop_paper", n=16):
    b.rev((x, y, z), [(0, 0.002), (r * 0.8, 0), (r, 0.005), (r, h * 0.60), (r * 0.80, h * 0.70), (r * 0.36, h * 0.80), (r * 0.33, h * 0.92), (0, h * 0.92)], mat, n)
    b.rev((x, y, z + h * 0.90), [(0, 0), (r * 0.42, 0), (r * 0.42, h * 0.09), (r * 0.36, h * 0.10), (0, h * 0.10)], cap, n)
    if band:
        b.rev((x, y, z), [(r * 0.99, h * 0.16), (r * 1.015, h * 0.16 + 0.0005), (r * 1.015, h * 0.48), (r * 0.99, h * 0.48 + 0.0005)], band, n)


def packet(b, x, y, z, w, d, h, mat, rz=0.0, n=20):
    """A filled pouch: soft body, pinched and folded top seam, pale label patch. x, y is its centre."""
    rings = []
    old = b.m
    b.m = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    for t, k, e in ((0, 0.93, 0.86), (0.03, 1.0, 1.0), (0.35, 1.0, 1.0), (0.70, 1.0, 0.86), (0.88, 1.0, 0.36), (0.93, 1.0, 0.08), (1.0, 1.0, 0.07)):
        ring = []
        for i in range(n):
            c, s = math.cos(TAU * i / n), math.sin(TAU * i / n)
            f = 5.0
            q = (abs(c) ** f + abs(s) ** f) ** (-1 / f)
            ring.append((c * q * w / 2 * k, s * q * d / 2 * e, h * t))
        rings.append(ring)
    b.loft(rings, mat)
    if n > 8:
        label(b, -w * 0.34, w * 0.34, h * 0.16, h * 0.60, -d / 2 - 0.0004)
    b.m = old


def carton(b, x0, y0, z0, w, d, h, tape=True, printed=True, rz=0.0):
    """A shut corrugated carton: four flaps meeting at a slot, brown tape over it, a blank label. x0, y0 is a corner."""
    old = b.m
    b.m = old @ Matrix.Translation((x0 + w / 2, y0 + d / 2, z0)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h - 0.004), "shop_kraft", 0.003)
    for s in (-1, 1):
        y = sorted((s * 0.0012, s * (d / 2 - 0.0005)))
        b.box((-w / 2 + 0.001, y[0], h - 0.0045), (w / 2 - 0.001, y[1], h), "shop_kraft", 0.0015, (s * -0.5, 0, 0))
    if tape:
        b.box((-w / 2 - 0.0008, -0.024, h - 0.001), (w / 2 + 0.0008, 0.024, h + 0.0006), "shop_tape", 0.0003)
        for s in (-1, 1):
            b.box((s * (w / 2 - 0.0002) - 0.0007, -0.024, h - 0.065), (s * (w / 2 - 0.0002) + 0.0007, 0.024, h), "shop_tape", 0.0003)
    if printed:
        lx = b.p.rng.uniform(-0.2, 0.2) * w
        if b.p.rng.random() < 0.6:
            label(b, lx - w * 0.16, lx + w * 0.16, h * 0.34, h * 0.68, -d / 2)
        else:  # printed straight on the board: a band and two handling marks
            b.box((-w / 2 + 0.001, -d / 2 - 0.0003, h * 0.16), (w / 2 - 0.001, -d / 2 + 0.001, h * 0.21), "shop_book_brown", 0.0002)
            for q in (0.0, 0.05):
                b.box((w * 0.24 + q * w, -d / 2 - 0.0003, h * 0.52), (w * 0.27 + q * w, -d / 2 + 0.001, h * 0.78), "shop_book_brown", 0.0002)
    b.m = old


def pot(b, x, y, z, r, h, mat="shop_aluminium", lid=True, ears=True, n=32):
    """A rolled-rim degchi: straight sides, round bottom corner, flat rim, optional lid."""
    t = 0.0025
    b.rev((x, y, z), [(0, 0), (r * 0.78, 0), (r * 0.93, h * 0.06), (r * 0.99, h * 0.18), (r, h * 0.45), (r * 0.965, h * 0.86), (r * 0.965, h * 0.95), (r * 1.08, h * 0.985), (r * 1.09, h),
                      (r * 0.955, h), (r * 0.955 - t, h * 0.94), (r * 0.955 - t, h * 0.3), (r * 0.8, h * 0.06), (0, h * 0.05)], mat, n)
    if ears:
        for s in (-1, 1):
            b.rod([(x + s * r * 0.98, y - 0.035, z + h * 0.70), (x + s * (r + 0.022), y - 0.03, z + h * 0.73), (x + s * (r + 0.022), y + 0.03, z + h * 0.73), (x + s * r * 0.98, y + 0.035, z + h * 0.70)], 0.0042, mat)
    if lid:
        b.rev((x, y, z + h + 0.0005), [(0, 0.0), (r * 1.06, 0), (r * 1.07, 0.004), (r * 0.94, 0.008), (r * 0.5, 0.016), (0.012, 0.019), (0.008, 0.028), (0.016, 0.036), (0.012, 0.043), (0, 0.044)], mat, n)


def tumbler(b, x, y, z, r=0.034, h=0.10, mat="steel_bare", down=False, n=20):
    prof = [(0, 0.0), (r * 0.80, 0), (r * 0.82, 0.003), (r, h - 0.003), (r * 1.03, h - 0.0015), (r * 1.0, h), (r * 0.95, h - 0.002), (r * 0.78, 0.006), (0, 0.006)]
    if down:
        prof = [(q, h - v) for q, v in reversed(prof)]
    b.rev((x, y, z), prof, mat, n)


def sack(b, x, y, z, w, d, h, mat="shop_jute", rz=0.0, seed=0.0, n=36, m=22, stripe=None):
    """A full sack lying on its side: flat where it rests, slumped, creased towards sewn ends with corner ears."""
    old = b.m
    b.m = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    rings = []
    for j in range(m + 1):
        t = j / m * 2 - 1
        e = (1 - abs(t) ** 4.2) ** (1 / 2.6)
        flat = max(0.020, e)  # the sewn end stays a thin lip
        ring = []
        for i in range(n):
            a = TAU * i / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** 3.0 + abs(s) ** 3.0) ** (-1 / 3.0)
            px = t * w / 2 * (1 - 0.035 * abs(s))
            py = c * q * d / 2 * (0.80 + 0.20 * e + (0.05 if abs(t) > 0.97 else 0))
            pz = s * q * h / 2 * flat
            crease = 0.006 * math.sin(a * 9 + seed) * max(0.0, abs(t) - 0.55) / 0.45 * (1 if abs(t) < 0.97 else 0.2)
            bulge = wob(px + seed, py, pz, 7.0) * 0.010 + wob(px + seed * 2, py, pz, 19.0) * 0.003
            pz += (bulge + crease) * (1 if s > -0.4 else 0.25)
            py += bulge * 0.6
            ring.append((px, py, max(pz + h / 2 * (1 - (1 - e) * 0.42) * 1.0, 0.001) if s < 0 else pz + h / 2 * (1 - (1 - e) * 0.42)))
        rings.append(ring)
    # Rings run along +X, so the section must turn counter-clockwise seen from +X.
    b.loft(rings, mat)
    for s in (-1, 1):
        zc = h / 2 * 0.60
        b.rod([(s * (w / 2 - 0.006), -d * 0.40 + d * 0.80 * k / 14, zc + (0.0035 if k % 2 else -0.0035)) for k in range(15)], 0.0017, "shop_cloth_cream", 6)
    if stripe:
        k = [r for r in rings if abs(r[0][0]) < w * 0.05]
        if len(k) > 1:
            grow = [[(q[0], q[1] * 1.004, h / 2 + (q[2] - h / 2) * 1.012 + 0.0005) for q in r] for r in k]
            b.loft(grow, stripe, caps=(False, False))
    b.m = old


def fill_shelf(b, x0, x1, y0, y1, z, room, kinds):
    """Stocks one shelf the way a shopkeeper does: runs of the same thing, faced up to the front, with the odd gap."""
    rng, x = b.p.rng, x0
    depth = y1 - y0
    last = None
    while x < x1 - 0.05:
        kind = rng.choice([k for k in kinds if k != last] or kinds)
        last = kind
        left = x1 - x
        rows = 2 if depth > 0.24 else 1
        if kind == "tin":
            r, h, m = rng.uniform(0.038, 0.056), min(room * 0.8, rng.uniform(0.12, 0.20)), rng.choice(TINS)
            for _ in range(min(rng.randint(2, 4), int(left / (2 * r + 0.004)))):
                x += r
                for k in range(rows):
                    tin(b, x, y0 + r + 0.012 + k * (2 * r + 0.006) + rng.uniform(0, 0.006), z, r, h, m, None if k else "shop_paper", 9 if k else 14)
                x += r + 0.004
        elif kind == "jar":
            r, h, m = rng.uniform(0.046, 0.058), min(room * 0.85, rng.uniform(0.16, 0.21)), rng.choice(("shop_lentil", "shop_gram", "shop_rice", "shop_mung", "shop_biscuit"))
            lid = rng.choice(("shop_tin_red", "steel_bare", "shop_tin_blue"))
            for _ in range(min(rng.randint(2, 3), int(left / (2 * r + 0.006)))):
                x += r
                jar(b, x, y0 + r + 0.015, z, r, h, m, lid, rng.uniform(0.5, 0.95))
                x += r + 0.006
        elif kind == "bottle":
            r, h, m = rng.uniform(0.030, 0.038), min(room * 0.92, rng.uniform(0.22, 0.27)), rng.choice(("shop_book_green", "shop_book_brown", "shop_plastic_yellow"))
            for _ in range(min(rng.randint(3, 6), int(left / (2 * r + 0.004)))):
                x += r
                for k in range(rows):
                    bottle(b, x, y0 + r + 0.012 + k * (2 * r + 0.008), z, r, h, m, band=None if k else "shop_paper", n=8 if k else 14)
                x += r + 0.004
        elif kind == "packet":
            w, h, d, m = rng.uniform(0.09, 0.13), min(room * 0.85, rng.uniform(0.15, 0.21)), rng.uniform(0.045, 0.06), rng.choice(BOOKS[:4] + ("shop_plastic_yellow", "shop_plastic_red"))
            for _ in range(min(rng.randint(2, 4), int(left / (w + 0.004)))):
                x += w / 2
                for k in range(int((depth - 0.01) / (d + 0.008))):
                    packet(b, x, y0 + d / 2 + 0.010 + k * (d + 0.006), z, w, d, h, m, rng.uniform(-4, 4), 8 if k else 16)
                x += w / 2 + 0.004
        elif kind == "box":
            w, h, d, m = rng.uniform(0.09, 0.17), rng.uniform(0.045, 0.085), depth * 0.82, rng.choice(BOOKS + ("shop_paper",))
            if left > w + 0.01:
                for k in range(max(1, int(room * rng.uniform(0.5, 0.9) / h))):
                    rz = rng.uniform(-1.5, 1.5)
                    c = (x + w / 2, y0 + 0.012 + d / 2, 0)
                    b.box((x, y0 + 0.012, z + k * h), (x + w, y0 + 0.012 + d, z + (k + 1) * h - 0.0008), m, 0.0018, (0, 0, rz), c)
                    label(b, x + w * 0.15, x + w * 0.85, z + k * h + h * 0.18, z + k * h + h * 0.82, y0 + 0.0122, (0, 0, rz), c)
                x += w + 0.012
            else:
                x += 0.03
        elif kind == "carton":
            w, h = min(left - 0.004, rng.uniform(0.24, 0.40)), room * rng.uniform(0.62, 0.9)
            if w > 0.16:
                carton(b, x, y0 + 0.01, z, w, depth - 0.02, h, rz=rng.uniform(-1.2, 1.2))
                x += w + 0.018
            else:
                x += 0.04
        elif kind == "cloth":
            w, m = min(left, rng.uniform(0.22, 0.30)), rng.sample(("shop_cloth_red", "cloth_blue", "cloth_green", "shop_cloth_mustard", "shop_cloth_pink", "shop_cloth_indigo", "shop_cloth_cream"), 4)
            if w > 0.16:
                folded(b, x + w / 2, y0 + depth / 2, z, w - 0.01, depth * 0.88, rng.randint(4, 6), m, layers=2, fine=False)
            x += w + 0.01
        elif kind == "book":
            while x < x1 - 0.03 and rng.random() > 0.05:
                x = book(b, x, y0 + rng.uniform(0.006, 0.02), z, rng.uniform(0.014, 0.036), min(room * 0.93, rng.uniform(0.18, 0.255)), min(depth - 0.03, 0.17), rng.choice(BOOKS))
        elif kind == "notebook":
            w = min(left, 0.17)
            if w > 0.15:
                notebooks(b, x + w / 2, y0 + 0.125, z, 0.155, 0.21, int(room * rng.uniform(0.45, 0.85) / 0.0072), rng.choice(BOOKS), jog=0.002, lite=True)
            x += w + 0.012
        x += rng.choice((0.003, 0.006, 0.03))


def folded(b, x, y, z, w, d, count, mats, t=0.030, layers=3, fine=True):
    """Folded cloth in a pile, soft rounded folds to the front, puffed between. Returns the pile's top."""
    rng = b.p.rng
    for i in range(count):
        m, ww, h = mats[i % len(mats)], w * rng.uniform(0.94, 1.0), t * rng.uniform(0.85, 1.12)
        hh, dx = h / layers, rng.uniform(-0.004, 0.004)
        for k in range(layers):
            back, r, inset = d / 2 - rng.uniform(0, 0.012), hh * 0.5, rng.uniform(0, 0.004)
            prof = [(back - 0.004, 0.06), (back, 0.5), (back - 0.004, 0.94)]
            arc, mid = (8, (1, 2, 3)) if fine else (4, (2,))
            prof += [(-d / 2 + r + (back + d / 2 - r) * q / 4, 1.0) for q in mid[::-1]]
            prof += [(-d / 2 + inset + r - r * math.sin(math.pi * q / arc), 0.5 + 0.5 * math.cos(math.pi * q / arc)) for q in range(arc + 1)]
            prof += [(-d / 2 + r + (back + d / 2 - r) * q / 4, 0.0) for q in mid]
            rings = []
            stops = (0, 0.004, 0.012, ww * 0.3, ww * 0.7, ww - 0.012, ww - 0.004, ww)
            for e in stops if not fine else (0, 0.0015, 0.005, 0.012, ww * 0.18, ww * 0.34, ww * 0.5, ww * 0.66, ww * 0.82, ww - 0.012, ww - 0.005, ww - 0.0015, ww):
                q = min(e, ww - e) / 0.012
                s = 0.30 + 0.70 * math.sqrt(max(0.0, 1 - (1 - min(1.0, q)) ** 2))
                ring = []
                for py, pz in prof:
                    puff = wob(x + e + i * 3, y + py, z + k, 6) * min(0.10 * hh + 0.0012, 0.0035) * min(1.0, q)
                    ring.append((x - ww / 2 + dx + e, y + py, z + k * hh + hh * (0.5 + (pz - 0.5) * s) + puff * (1 if pz > 0.4 else 0.3)))
                rings.append(ring)
            b.loft(rings, m)
        z += h
    return z


def cup_bhar(b, x, y, z, r=0.038, h=0.078, down=False, tea=False, n=22):
    """A hand-thrown clay cup: thick lip, turning ridges."""
    prof = [(0, 0.0), (r * 0.60, 0.0), (r * 0.62, 0.004)]
    for k in range(1, 7):
        t = k / 7
        prof.append((r * (0.62 + 0.36 * t ** 0.8) + (0.0006 if k % 2 else -0.0004), h * t))
    prof += [(r * 1.0, h * 0.97), (r * 0.985, h), (r * 0.91, h * 0.985), (r * 0.80, h * 0.55), (r * 0.52, 0.008), (0, 0.007)]
    if down:
        prof = [(q, h - v) for q, v in reversed(prof)]
    b.rev((x, y, z), prof, "terracotta", n)
    if tea:
        b.rev((x, y, z), [(0, h * 0.70), (r * 0.845, h * 0.70), (r * 0.845, h * 0.78), (0, h * 0.785)], "shop_tea", n)


def ball(b, x, y, z, r, mat, n=24, squash=1.0):
    b.rev((x, y, z), [(r * math.sin(math.pi * k / 14), r * squash * (1 - math.cos(math.pi * k / 14))) for k in range(15)], mat, n)


def scissors(b, x, y, z, rz, s=1.0):
    old = b.m
    b.m = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(s, 4)
    for k in (-1, 1):
        b.box((-0.006, 0.0, 0.0015 + k * 0.0012), (0.006, 0.11, 0.0035 + k * 0.0012), "steel_bare", 0.0008, (0, 0, k * 9), (0, 0, 0))
        c = Vector((k * 0.021, -0.070, 0.004))
        b.rod([c + Vector((0.017 * math.cos(TAU * i / 16), 0.024 * math.sin(TAU * i / 16), 0)) for i in range(16)], 0.0036, "plastic_black", 8, True)
        b.box((-0.004, -0.052, 0.0016), (0.004, 0.004, 0.0062), "steel_bare", 0.001, (0, 0, k * -14), (0, 0, 0))
    b.rev((0, 0, 0), [(0, 0), (0.005, 0), (0.005, 0.007), (0, 0.0075)], "brass", 10)
    b.m = old


def orb(p, c, r, mats, pick=None, nu=40, nv=20, squash=1.0, tilt=(0, 0, 0)):
    """A ball coloured cell by cell: pick(direction) gives the index into mats."""
    m = Euler([math.radians(a) for a in tilt]).to_matrix()

    def way(u, v):
        a, e = u * TAU, (0.004 + 0.992 * v) * math.pi - math.pi / 2
        return Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    fn = lambda u, v: tuple(Vector(c) + m @ (way(u, v) * r * Vector((1, 1, squash))))
    cloth(p, fn, nu, nv, (TAU * r, math.pi * r), mats, (lambda i, j: pick(way((i + 0.5) / nu, (j + 0.5) / nv))) if pick else None, 0.0)


import kit_shop_b  # noqa: E402,F401  (hall and household furniture)
import kit_shop_c  # noqa: E402,F401  (counters, shelves, loose stock)
import kit_shop_d  # noqa: E402,F401  (workshop, packing desk, stationer)
import kit_shop_e  # noqa: E402,F401  (tea shop)
import kit_shop_f  # noqa: E402,F401  (children's home)
