"""Howrah Bridge, shared by the bridge kit files: a fast batch mesher, riveted steel members, and the bridge's measured layout.

SOURCED numbers
  main span 1,500 ft, anchor arms 325 ft, cantilever arms 468 ft, suspended span 564 ft, towers 280 ft above the monoliths, 39 pairs of
  hangers, six rows of stringers, road gradient 1 in 40 with a 4,000 ft radius crest, 1 in 48 crossfall, main monolith 55.31 x 24.8 m,
  anchorage caissons 16.4 x 8.2 m, river clearance 8.8 m, head room 5.8 m ....... https://en.wikipedia.org/wiki/Howrah_Bridge
  second source: 457 / 171 / 142 / 99 m spans, main trusses 23.2 m apart (76 ft), K trusses in the arms and N in the suspended span,
  tower posts with three webs and K bracing between them, 130 mm deck .......... https://theconstructor.org/case-study/howrah-bridge-construction/183059/
  third source: 39 hanger pairs, 71 ft deck with two 15 ft footpaths ........... https://bbjconst.com/howrah-bridge.html
CONFLICT: some pages say 71 ft INCLUDES the footways. Trusses 76 ft apart with footways outside them (seen in the pictures on the first
  page) and that page's "30 m" width fit only 71 + 15 + 15 = 101 ft (30.8 m), which is what is built here.
HANGER CASINGS: washable fibreglass hoods in grey and maroon at the foot of the hangers, put there against betel spit .....................
  https://gulfnews.com/world/asia/india/west-bengals-iconic-howrah-bridge-to-get-fibre-glass-casings-1.1189640 (height and shape estimated)
PARAPET HEIGHT: estimated (1.15 m). A 2018 report says planned nets would raise the barrier "to nearly 4 feet"; not confirmed as fitted
  https://www.millenniumpost.in/kolkata/kopt-looks-to-remove-suicide-point-status-of-howrah-bridge-314015
NOT CONFIRMED by any page found, so built but NOT placed by default: the tall fence outside the parapet and the wind frame at the ends.
ESTIMATED, by eye, from the small elevation drawing and the photographs on the first page: which panels exist, truss heights at each
  node, member sizes, rivet spacing, cross-girder depth, railing, lamps, bearings. Panels were then fitted to the sourced spans:
  3 x 84 ft + 3 x 72 ft = 468, 8 x 70.5 ft = 564, 4 x 81.25 ft = 325; halving them gives 40 bays, hence exactly 39 hangers a side.
  Simplified: the lower chord is level (the real one is slightly cambered).
Heights: z = 0 is high water; x runs along the bridge from mid-river; y is across it.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

from pwkit import slot

FT = 0.3048
PAINT, AGED, RAIL, STONE = "bridge_paint", "bridge_paint_aged", "bridge_rail", "bridge_stone"
DULL, DUST = "bridge_paint_dull", "bridge_paint_dust"   # an older coat of the same grey; dust settled on upward faces
X_TOWER, X_ANCHOR = 750 * FT, 1075 * FT
T = 38 * FT                 # half the distance between the trusses
KERB, FOOT_OUT = 35.5 * FT, 50.5 * FT
Z_CHORD, Z_KERB_MID = 17.9, 10.9
Z_MONOLITH = 2.4
Z_TOP = Z_MONOLITH + 280 * FT
H_TOWER = 67.7              # upper chord pin above the lower chord


# ------------------------------------------------------------------ batch mesher
def _box_template():
    """A box with one chamfer: 24 corners, faces wound outward. Returns sign/offset arrays and per-face UV axis."""
    sg, off = [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for a in range(3):  # vertex a lies on the face of axis a, pulled in along the other two
                    sg.append((sx, sy, sz)); off.append([0 if k == a else 1 for k in range(3)])
    sg, off = np.array(sg, float), np.array(off, float)
    idx = lambda s, a: ((s[0] > 0) * 4 + (s[1] > 0) * 2 + (s[2] > 0)) * 3 + a
    pts = sg * (1 - 0.2 * off)
    faces, axes = [], []

    def put(f, ax):
        q = pts[f]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        faces.append(f if n @ q.mean(0) > 0 else f[::-1]); axes.append(ax)
    for a in range(3):
        o = [k for k in range(3) if k != a]
        for s in (-1, 1):
            ring = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = [0, 0, 0]; c[a], c[o[0]], c[o[1]] = s, u, v
                ring.append(idx(c, a))
            put(ring, a)
    for a in range(3):  # edges along axis a
        o = [k for k in range(3) if k != a]
        for u in (-1, 1):
            for v in (-1, 1):
                c, d = [0, 0, 0], [0, 0, 0]
                c[a], d[a] = -1, 1
                for q in (c, d):
                    q[o[0]], q[o[1]] = u, v
                put([idx(c, o[0]), idx(d, o[0]), idx(d, o[1]), idx(c, o[1])], o[0])
    for i in range(8):
        put([i * 3, i * 3 + 1, i * 3 + 2], 0)
    return sg, off, faces, axes


_BOX = _box_template()
_PLAIN = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]


class Bulk:
    """Collects tens of thousands of simple solids as arrays, then turns them into one mesh object of a pwkit Part."""

    def __init__(self, p):
        self.p, self.verts, self.loops, self.sizes, self.uvs, self.mats = p, [], [], [], [], []
        self.n, self.names = 0, []
        self.light = False   # True high above the footway: four-sided rivets and unbevelled thin bars
        self.rng = np.random.default_rng(p.rng.randrange(1 << 30))

    def coat(self, mat=PAINT, aged=0.10):
        """Which coat of paint a whole part got: the bridge is repainted in patches, never all at once."""
        q = self.rng.random()
        return mat if mat != PAINT else AGED if q < aged else DULL if q < aged + 0.30 else PAINT

    def _push(self, v, faces, uv, mat):
        """v (N, k, 3); faces: index lists in one template; uv (N, total loops, 2)."""
        count, k = v.shape[0], v.shape[1]
        flat = np.concatenate([np.asarray(f) for f in faces])
        base = self.n + np.arange(count)[:, None] * k
        self.verts.append(v.reshape(-1, 3))
        self.loops.append((base + flat[None]).ravel())
        self.sizes.append(np.tile([len(f) for f in faces], count))
        self.uvs.append(uv.reshape(-1, 2))
        if mat not in self.names:
            self.names.append(mat)
        self.mats.append(np.full(count * len(faces), self.names.index(mat)))
        self.n += count * k

    def boxes(self, centre, half, mat=PAINT, frame=None, chamfer=0.004, plain=False):
        c = np.atleast_2d(np.asarray(centre, float))
        h = np.broadcast_to(np.asarray(half, float), c.shape)
        f = np.eye(3) if frame is None else np.asarray(frame, float)
        f = np.broadcast_to(f, (len(c), 3, 3))
        if plain or (self.light and np.ndim(chamfer) == 0 and chamfer <= 0.0031):
            sg = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
            local, faces, axes = sg[None] * h[:, None], _PLAIN, [0, 0, 1, 1, 2, 2]
        else:
            sg, off, faces, axes = _BOX
            e = np.minimum(chamfer, h.min(1) * 0.45)[:, None, None]
            local = sg[None] * (h[:, None] - off[None] * e)
        flat = np.concatenate([np.asarray(q) for q in faces])
        ax = np.concatenate([[a] * len(q) for a, q in zip(axes, faces)])
        lo = local[:, flat]
        grain = h.argmax(1)
        uv = np.empty((len(c), len(flat), 2))
        for a in range(3):
            o = [k for k in range(3) if k != a]
            for g in range(3):
                rows = np.where(grain == g)[0]
                if not len(rows):
                    continue
                va = g if g in o else o[1]
                ua = o[0] if o[1] == va else o[1]
                cols = np.where(ax == a)[0]
                uv[np.ix_(rows, cols, [0])] = lo[np.ix_(rows, cols, [ua])]
                uv[np.ix_(rows, cols, [1])] = lo[np.ix_(rows, cols, [va])]
        uv += self.rng.random((len(c), 1, 2)) * 3
        self._push(c[:, None] + np.einsum("nij,nkj->nki", f, local), faces, uv, mat)

    def bar(self, a, b, w, h, mat=PAINT, up=(0, 0, 1), **kw):
        """One box from a to b; w across, h along 'up'."""
        f, length, mid = frame(a, b, up)
        self.boxes(mid, (length / 2, w / 2, h / 2), mat, f, **kw)

    def rivets(self, at, normal, r=0.017, mat=PAINT, sides=6, fine=False):
        at = np.asarray(at, float).reshape(-1, 3)
        if not len(at):
            return
        n = np.asarray(normal, float); n = n / np.linalg.norm(n)
        u = np.cross(n, (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)); u /= np.linalg.norm(u)
        v = np.cross(n, u)
        if self.light and not fine:
            ang = np.arange(4) * math.pi / 2
            t = np.concatenate([1.1 * r * (np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * v), n[None] * r * 0.62])
            faces = [[i, (i + 1) % 4, 4] for i in range(4)]
            flat = np.concatenate([np.asarray(f) for f in faces])
            uv = np.stack([t[flat] @ u, t[flat] @ v], -1)[None] + self.rng.random((len(at), 1, 2)) * 3
            return self._push(at[:, None] + t[None], faces, uv, mat)
        rings = [(1.0, 0.0), (0.80, 0.42), (0.42, 0.62)] if fine else [(1.0, 0.0), (0.62, 0.52)]
        sides = 10 if fine else sides
        ang = np.arange(sides) * 2 * math.pi / sides
        t = np.concatenate([r * (np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * v) * k + n * r * z for k, z in rings])
        faces = []
        for j in range(len(rings) - 1):
            faces += [[j * sides + i, j * sides + (i + 1) % sides, (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i] for i in range(sides)]
        faces.append([(len(rings) - 1) * sides + i for i in range(sides)])
        flat = np.concatenate([np.asarray(f) for f in faces])
        uv = np.stack([t[flat] @ u, t[flat] @ v], -1)[None] + self.rng.random((len(at), 1, 2)) * 3
        self._push(at[:, None] + t[None], faces, uv, mat)

    def plate(self, outline, origin, u, v, thick, mat=PAINT, chamfer=0.004):
        """A convex plate: 2D outline in the (u, v) plane through origin, centred on it."""
        q = np.asarray(outline, float)
        area = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
        q = q if area > 0 else q[::-1]
        u, v = np.asarray(u, float), np.asarray(v, float)
        n, k = np.cross(u, v), len(q)
        mid = q.mean(0); d = q - mid
        inner = mid + d * (1 - chamfer * 1.5 / np.linalg.norm(d, axis=1, keepdims=True))
        ring = lambda s, z: np.asarray(origin, float) + s[:, :1] * u + s[:, 1:] * v + n * z
        t = thick / 2; e = min(chamfer, t * 0.6)
        vs = np.concatenate([ring(inner, -t), ring(q, -t + e), ring(q, t - e), ring(inner, t)])
        uv2 = np.concatenate([inner, q, q, inner])
        faces = [list(range(k))[::-1], [3 * k + i for i in range(k)]]
        for j in range(3):
            faces += [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for i in range(k)]
        uv = uv2[np.concatenate([np.asarray(f) for f in faces])]
        self._push(vs[None], faces, uv[None], mat)

    def flush(self, smooth=50, weighted=True):
        me = bpy.data.meshes.new(self.p.name)
        v, l, s = np.concatenate(self.verts), np.concatenate(self.loops), np.concatenate(self.sizes)
        me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        me.loops.add(len(l)); me.loops.foreach_set("vertex_index", l.astype(np.int32))
        me.polygons.add(len(s)); me.polygons.foreach_set("loop_start", (np.cumsum(s) - s).astype(np.int32))
        for name in self.names:
            me.materials.append(slot(name))
        me.polygons.foreach_set("material_index", np.concatenate(self.mats).astype(np.int32))
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate(self.uvs).astype(np.float32).ravel())
        me.update(calc_edges=True)
        if weighted and {PAINT, DULL} & set(self.names):  # dust lies on every upward face of painted steel
            nz, area, mi = np.empty(len(s) * 3), np.empty(len(s)), np.concatenate(self.mats).astype(np.int32)
            me.polygons.foreach_get("normal", nz); me.polygons.foreach_get("area", area)
            up = (nz[2::3] > 0.80) & (area > 0.012) & np.isin(mi, [self.names.index(m) for m in (PAINT, DULL) if m in self.names])
            if up.any():
                me.materials.append(slot(DUST)); mi[up] = len(self.names)
                me.polygons.foreach_set("material_index", mi)
        ob = bpy.data.objects.new(self.p.name, me)
        bpy.context.scene.collection.objects.link(ob)
        if weighted:
            self.p._shade(ob, smooth)
        else:
            me.shade_flat()
        self.p.objects.append(ob)
        return ob


def frame(a, b, side_or_up=(0, 0, 1), side=False):
    """Axes (along, across, up) as columns for a member from a to b. With side=True the vector given is 'across'."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a; length = float(np.linalg.norm(t)); t = t / length
    r = np.asarray(side_or_up, float)
    if side:
        s = r - t * (r @ t); s /= np.linalg.norm(s)
        n = np.cross(t, s)
    else:
        if abs(r @ t) > 0.98:
            r = np.array((1.0, 0.0, 0.0))
        s = np.cross(r, t); s /= np.linalg.norm(s)
        n = np.cross(t, s)
    return np.stack([t, s, n], 1), length, (a + b) / 2


# ------------------------------------------------------------------ steel members
def lace(k, org, f, x0, x1, half, lift, out, step, wide=0.075, rivet=True, mat=PAINT):
    """Zigzag lacing bars on one face of a member. f columns: along, across the face, outward."""
    n = max(2, round((x1 - x0) / step))
    xs = np.linspace(x0, x1, n + 1)
    sg = np.where(np.arange(n + 1) % 2 == 0, -1.0, 1.0)
    a = np.stack([xs[:-1], sg[:-1] * half], 1); b = np.stack([xs[1:], sg[1:] * half], 1)
    d = b - a; ln = np.linalg.norm(d, axis=1); d /= ln[:, None]
    z = lift + np.where(np.arange(n) % 2 == 0, 0.006, 0.0185)
    mid = (a + b) / 2
    c = org + mid[:, :1] * f[:, 0] + mid[:, 1:] * f[:, 1] + z[:, None] * f[:, 2]
    along = d[:, :1] * f[:, 0] + d[:, 1:] * f[:, 1]
    across = -d[:, 1:] * f[:, 0] + d[:, :1] * f[:, 1]
    fr = np.stack([along, across, np.broadcast_to(f[:, 2], along.shape)], 2)
    k.boxes(c, np.stack([ln / 2 + wide * 0.42, np.full(n, wide / 2), np.full(n, 0.006)], 1), mat, fr, chamfer=0.003)
    if rivet:
        q = org + xs[:, None] * f[:, 0] + (sg * half)[:, None] * f[:, 1] + (lift + 0.024) * f[:, 2]
        k.rivets(q, f[:, 2], 0.017)


def member(k, a, b, d, w, side=(0, 1, 0), trim=(0, 0), step=0.55, pitch=0.30, fine=False, laced=(1, 1), mat=PAINT, wide=0.075):
    """A riveted box member: two solid webs (faces across 'side'), four flange angles, lacing on the other two faces."""
    f, length, _ = frame(a, b, side, side=True)
    org = np.asarray(a, float) + f[:, 0] * trim[0]
    length -= trim[0] + trim[1]
    t, s, n = f[:, 0], f[:, 1], f[:, 2]
    mid = org + t * length / 2
    bars = k.coat(mat, 0.14)
    mat = k.coat(mat, 0.05)
    for q in (-1, 1):
        k.boxes(mid + s * q * (w / 2 - 0.012), (length / 2, 0.012, d / 2 - 0.016), mat, f)
        for r in (-1, 1):  # flange angle: one leg on the face, one leg lapped on the web outside
            k.boxes(mid + s * q * (w / 2 - 0.07) + n * r * (d / 2 - 0.008), (length / 2, 0.070, 0.008), mat, f)
            k.boxes(mid + s * q * (w / 2 + 0.006) + n * r * (d / 2 - 0.058), (length / 2, 0.006, 0.058), mat, f, chamfer=0.003)
            m = max(2, int((length - 0.2) / pitch))
            xs = 0.1 + (np.arange(m) + 0.5) * (length - 0.2) / m
            k.rivets(org + xs[:, None] * t + s * q * (w / 2 + 0.012) + n * r * (d / 2 - 0.055), s * q, 0.017, mat, fine=fine)
    end = min(0.75, length * 0.12)
    for r, on in zip((-1, 1), laced):
        g = np.stack([t, s * r, n * r], 1)
        if on:
            for x in (end / 2, length - end / 2):  # batten plates close the ends
                k.boxes(org + t * x + n * r * (d / 2 + 0.006), (end / 2 - 0.01, w / 2 - 0.012, 0.006), mat, g, chamfer=0.003)
                for y in (-1, 1):
                    xs = x + np.linspace(-0.36, 0.36, 4) * end
                    k.rivets(org + xs[:, None] * t + s * y * (w / 2 - 0.06) + n * r * (d / 2 + 0.012), n * r, 0.017, mat)
            lace(k, org, g, end, length - end, w / 2 - 0.07, d / 2, r, step, wide, mat=bars)
        else:
            k.boxes(mid + n * r * (d / 2 + 0.006), (length / 2, w / 2, 0.006), mat, f, chamfer=0.003)


def strut(k, a, b, h, w, up=(0, 0, 1), trim=(0, 0), step=0.65, faces=(1, 1), rivet=False, mat=PAINT):
    """A light brace: four corner angles laced on its two tall faces, and on top and bottom when asked."""
    f, length, _ = frame(a, b, up)
    org = np.asarray(a, float) + f[:, 0] * trim[0]
    length -= trim[0] + trim[1]
    t, s, n = f[:, 0], f[:, 1], f[:, 2]
    mid = org + t * length / 2
    bars, mat = k.coat(mat, 0.14), k.coat(mat, 0.06)
    c = [(mid + s * i * (w / 2 - 0.007) + n * j * (h / 2 - 0.07), 0) for i in (-1, 1) for j in (-1, 1)]
    k.boxes([q for q, _ in c], (length / 2, 0.007, 0.070), mat, f, chamfer=0.003)
    k.boxes([mid + s * i * (w / 2 - 0.084) + n * j * (h / 2 - 0.007) for i in (-1, 1) for j in (-1, 1)], (length / 2, 0.069, 0.007), mat, f, chamfer=0.003)
    end = min(0.45, length * 0.1)
    for r in (-1, 1):
        if faces[0]:
            g = np.stack([t, -n * r, s * r], 1)
            for x in (end / 2, length - end / 2):
                k.boxes(org + t * x + s * r * (w / 2 + 0.006), (end / 2, h / 2 - 0.006, 0.006), mat, g, chamfer=0.003)
            lace(k, org, g, end, length - end, h / 2 - 0.06, w / 2, r, step, 0.065, rivet, bars)
        if faces[1]:
            g = np.stack([t, s * r, n * r], 1)
            lace(k, org, g, end, length - end, w / 2 - 0.06, h / 2, r, step, 0.065, False, bars)


def hull(pts):
    pts = sorted({(round(x, 4), round(y, 4)) for x, y in pts})
    half = []
    for seq in (pts, pts[::-1]):
        h = []
        for q in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 1e-9:
                h.pop()
            h.append(q)
        half.append(h[:-1])
    return half[0] + half[1]


def gusset_shape(arms, reach=1.0):
    big = max(d for _, d in arms)
    pts, r = [], reach * (0.55 + 0.75 * big)
    for (dx, dz), d in arms:
        far = r + 0.25 * d
        pts += [(dx * far - dz * e * d / 2, dz * far + dx * e * d / 2) for e in (-1.04, 1.04)] + [(-dx * d * 0.56, -dz * d * 0.56)]
    return hull(pts), big, r


def gusset(k, at, arms, y=0.4885, thick=0.020, reach=1.0, fine=False, mat=PAINT):
    """Twin node plates in the truss plane. arms: [((dx, dz) unit, member depth)]; plates are the hull of the member ends."""
    shape, big, r = gusset_shape(arms, reach)
    gap = 0.17 if fine else 0.21
    for q in (-1, 1):
        mat = k.coat(PAINT, 0.40)
        o = np.array((at[0], at[1] + q * y, at[2]))
        k.plate(shape, o, (1, 0, 0), (0, 0, 1), thick, mat, 0.005)
        dots = []
        for (dx, dz), d in arms:
            far = r + 0.25 * d
            for s in np.arange(0.62 * big, far - 0.05, gap):
                for e in np.linspace(-0.40, 0.40, max(3, round(d / 0.22))):
                    dots.append((dx * s - dz * e * d, dz * s + dx * e * d))
        keep = {}
        for a, b in dots:
            keep.setdefault((round(a / 0.13), round(b / 0.13)), (a, b))
        k.rivets([o + (a, q * thick / 2, b) for a, b in keep.values()], (0, q, 0), 0.019, mat, fine=fine)


# ------------------------------------------------------------------ the layout
C_X = np.cumsum([84, 84, 84, 72, 72, 72]) * FT            # cantilever nodes, from the tower towards mid-river
S_X = np.arange(1, 5) * 70.5 * FT                         # suspended span nodes, on from there to mid-river
A_X = np.arange(1, 5) * 81.25 * FT                        # anchor arm nodes, from the tower to the bank
C_H, C_K = (58.4, 50.0, 42.3, 36.0, 30.8, 27.3), (31.0, 26.6, 21.4, 19.7, 19.0)
S_H = (25.5, 24.6, 24.1, 24.0)
A_H, A_K = (54.0, 40.4, 26.6, 12.7), (28.2, 21.9, 17.3)
DEPTH = dict(top=1.10, low=1.10, post=0.80, diag=0.85, sub=0.52)
WIDTH = dict(top=0.95, low=0.95, post=0.90, diag=0.90, sub=0.84)


def truss():
    """Half a main truss (x > 0). Returns nodes {name: (x, z above chord)} and members [(a, b, kind, owner panel)]; owners[node] = panel."""
    N, M, own = {"T": (X_TOWER, H_TOWER), "B": (X_TOWER, 0.0)}, [], {"T": "tower", "B": "tower"}
    mid = lambda a, b: ((N[a][0] + N[b][0]) / 2, (N[a][1] + N[b][1]) / 2)

    def panel(pid, top0, bot0, k0, x, h, k, kind):
        t, b, m, s, lo = (f"{pid}{q}" for q in ("t", "b", "m", "s", "h"))
        N[t], N[b], N[lo] = (x, h), (x, 0.0), ((N[bot0][0] + x) / 2, 0.0)
        M.extend([(bot0, lo, "low", pid), (lo, b, "low", pid)])
        if kind == "K":
            N[m] = (x, k); N[s] = mid(m, bot0)
            M.extend([(top0, t, "top", pid), (b, m, "post", pid), (m, t, "post", pid), (top0, m, "diag", pid), (m, s, "diag", pid),
                      (s, bot0, "diag", pid), (s, lo, "sub", pid), (s, b, "sub", pid)])
        elif kind == "end":  # one long diagonal from the foot of the inner post to the head of the outer one
            N[s] = mid(bot0, t)
            M.extend([(top0, t, "top", pid), (b, t, "post", pid), (bot0, s, "diag", pid), (s, t, "diag", pid), (s, lo, "sub", pid), (s, b, "sub", pid)])
            if k0:
                M.append((k0, s, "sub", pid))
        else:  # N panel with a full half-way post
            u = f"{pid}u"
            N[s], N[u] = mid(top0, b), mid(top0, t)
            M.extend([(top0, u, "top", pid), (u, t, "top", pid), (top0, s, "diag", pid), (s, b, "diag", pid), (u, s, "sub", pid), (s, lo, "sub", pid), (s, bot0, "sub", pid)])
            if pid != "s4":
                N[m] = (x, N[s][1])
                M.extend([(b, m, "post", pid), (m, t, "post", pid), (s, m, "sub", pid)])
        for q in (t, b, m, s, lo, f"{pid}u"):
            if q in N:
                own[q] = pid
        return t, b, (m if m in N else None)
    t, b, k = "T", "B", None
    for i in range(6):
        t, b, k = panel(f"c{i + 1}", t, b, k, X_TOWER - C_X[i], C_H[i], C_K[i] if i < 5 else 0, "K" if i < 5 else "end")
    base = X_TOWER - C_X[5]
    for i in range(4):
        t, b, k = panel(f"s{i + 1}", t, b, None, base - S_X[i], S_H[i], 0, "end" if i == 0 else "N")
    own["s4t"] = own["s4b"] = "mid"
    M.append(("s4b", "s4t", "post", "mid"))
    t, b, k = "T", "B", None
    for i in range(4):
        t, b, k = panel(f"a{i + 1}", t, b, k, X_TOWER + A_X[i], A_H[i], A_K[i] if i < 3 else 0, "K" if i < 3 else "end")
    return N, M, own


PANELS = [f"c{i}" for i in range(1, 7)] + [f"s{i}" for i in range(1, 5)] + [f"a{i}" for i in range(1, 5)]
INNER = {p: ("tower" if p in ("c1", "a1") else "c6" if p == "s1" else f"{p[0]}{int(p[1]) - 1}") for p in PANELS}


def node_x(panel):
    return X_TOWER if panel == "tower" else truss()[0][f"{panel}b"][0]


def bays():
    """Road bays on the x > 0 half, as (x nearer mid-river, length, kind)."""
    out = []
    for pid in PANELS:
        a, b = sorted((node_x(pid), node_x(INNER[pid])))
        kind = {"s": "s", "a": "a"}.get(pid[0], "c" if int(pid[1]) <= 3 else "d")
        out += [(a, (b - a) / 2, kind, pid), ((a + b) / 2, (b - a) / 2, kind, pid)]
    return sorted(out)


BAY = {"s": 35.25 * FT, "c": 42 * FT, "d": 36 * FT, "a": 40.625 * FT}


def road_z(x):
    """Kerb-line road height: 1 in 40 up from each end, rounded over the crest at 4,000 ft radius."""
    r, x = 4000 * FT, abs(x)
    flat = r / 40
    return Z_KERB_MID - (x * x / (2 * r) if x < flat else flat * flat / (2 * r) + (x - flat) / 40)


def splat(k, at, u, v, r, mat, drips=0, thick=0.0018, wide=1.0):
    """A ragged stain a millimetre proud of a face; u, v span the face, v up. Drips run down from it."""
    g = k.rng
    t = np.linspace(0, 2 * math.pi, 26, endpoint=False)
    rad = r * (0.72 + 0.14 * np.sin(2 * t + g.uniform(0, 6)) + 0.09 * np.sin(3 * t + g.uniform(0, 6)) + 0.05 * np.sin(5 * t + g.uniform(0, 6)))
    k.plate(np.stack([np.cos(t) * rad * wide, np.sin(t) * rad * g.uniform(0.7, 1.2)], 1), at, u, v, thick, mat, 0.001)
    for _ in range(3 if wide == 1.0 else 0):   # droplets
        a, d, q = g.uniform(0, 6.28), r * g.uniform(1.1, 2.2), r * g.uniform(0.06, 0.18)
        k.plate([(d * math.cos(a) + q * math.cos(b), d * math.sin(a) + q * math.sin(b)) for b in np.linspace(0, 6.28, 8, endpoint=False)], at, u, v, thick * 0.9, mat, 0.0004)
    for _ in range(drips):
        x, long, w = g.uniform(-0.5, 0.5) * r, g.uniform(1.5, 5.0) * r, g.uniform(0.05, 0.12) * r + 0.0015
        k.plate([(x - w, 0), (x - w * 0.8, -long * 0.6), (x - w * 0.9, -long * 0.96), (x, -long), (x + w * 0.8, -long * 0.95), (x + w * 0.6, -long * 0.5), (x + w, 0)], at, u, v, thick * 0.9, mat, 0.0005)


def sway(h, k):
    """Bracing between the two trusses at one main node: [(a, b, height, width, part)], y and z only, z above the chord."""
    y, out = T - 0.42, []
    levels = [0.9, h] if h < 14 else [0.9, k or h * 0.52, h]
    for z in levels[1:]:
        out.append(((-y, z - 0.1), (y, z - 0.1), 0.85, 0.55, "strut"))
    for a, b in zip(levels, levels[1:]):
        out.append(((-y, a + 0.3), (y, b - 0.8), 0.50, 0.42, "cross"))
        out.append(((y, a + 0.3), (-y, b - 0.8), 0.50, 0.42, "cross_cut"))
    return out
