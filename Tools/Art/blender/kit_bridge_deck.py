"""Howrah Bridge at street level: road and footway bays, parapet, guard rail, hanger casings, joints, mends and lamps.

Registered through kit_bridge_b (which imports this file). Sources and estimates are in kit_bridge_lib.py. Bay lengths:
c = 42 ft, d = 36 ft (cantilever arms), s = 35.25 ft (suspended span), a = 40.625 ft (over the anchor arms).
Variants: deck_<bay>_1..3, rail_<bay>_1..2, guard_<bay>_1..2, hanger_foot_1..3. The bays that meet a tower are deck_ct / deck_at and
guard_ct / guard_at: they START at the tower and leave an opening for its post.
Pivot: start of the bay at the height of the road beside the kerb, mid-road (deck) or on their own line; they run along +X.
Wheel tracks, oil and kerb dust are slots of their own. The road also carries a colour attribute "Wear" for a later material
(red = wheel track, green = oil, blue = kerb dust); the present surface material does not read it.
"""
import math

import bmesh
import bpy
import numpy as np

from kit_bridge import FOOT_Z, half_x
from kit_bridge_lib import AGED, BAY, DUST, FOOT_OUT, KERB, PAINT, RAIL, STONE, T, Bulk, splat
from pwkit import piece, slot

CROWN = KERB / 48
crown = lambda y: CROWN * (1 - abs(y) / KERB)
RAIL_Y, FENCE_Y, GUARD_Y, FASCIA_Y = FOOT_OUT - 0.42, FOOT_OUT - 0.16, KERB + 0.53, FOOT_OUT - 0.04
FOOT_TOP = 0.20
ROAD_PAINT = "bridge_road_paint"
LANES = (1.80, 5.41, 8.88)
GULLY_Y = (KERB - 0.38, KERB - 0.09)
POST_X = half_x(FOOT_Z) + 0.012         # the tower post at footway level: half size along the bridge, then its two faces across
POST_Y = (T - 0.762, T + 0.762)
GAP = 0.035
HOLE = (0.0, POST_X + GAP, POST_Y[0] - GAP, POST_Y[1] + GAP)


def i_beam(k, x0, x1, y, top, depth, flange, mat=PAINT):
    m, h = (x0 + x1) / 2, (x1 - x0) / 2
    k.boxes((m, y, top - 0.011), (h, flange / 2, 0.011), mat)
    k.boxes((m, y, top - depth + 0.011), (h, flange / 2, 0.011), mat)
    k.boxes((m, y, top - depth / 2), (h, 0.007, depth / 2 - 0.021), mat)


def less(x0, x1, y0, y1, hole, least=0.05):
    """The rectangle minus the hole, as up to four rectangles."""
    if hole is None or hole[0] >= x1 or hole[1] <= x0 or hole[2] >= y1 or hole[3] <= y0:
        return [(x0, x1, y0, y1)]
    a, b = max(x0, hole[0]), min(x1, hole[1])
    rects = [(x0, a, y0, y1), (b, x1, y0, y1), (a, b, y0, max(y0, hole[2])), (a, b, min(y1, hole[3]), y1)]
    return [r for r in rects if r[1] - r[0] > least and r[3] - r[2] > least]


class Road:
    """The asphalt of one bay as a grid whose lines follow wheel tracks, oil and kerb dust, wandering a little within the bay."""

    def __init__(self, p, length, gullies, tower):
        self.len, g = length, p.rng
        xs = list(np.linspace(0, length, round(length / 0.27) + 1))
        for x0, x1, _ in gullies:
            xs = [x for x in xs if abs(x - x0) > 0.1 and abs(x - x1) > 0.1] + [x0, x1]
        if tower:
            xs = [x for x in xs if abs(x - HOLE[1]) > 0.1] + [HOLE[1], HOLE[1] + 0.02]
        self.xs = np.array(sorted(xs))
        fade = np.sin(np.pi * np.clip(self.xs / length, 0, 1)) ** 0.5   # neighbours meet at the same place
        self.z, self.y = {}, {}

        def wander(amp, low=0.7):
            w = sum(math.pow(0.7, i) * np.sin(self.xs * (low + 1.13 * i) + g.uniform(0, 6.28)) for i in range(4))
            return amp * fade * w / 1.8

        def blob(lo, hi, end, speed):
            w = 0.5 + 0.5 * np.sin(self.xs * speed + g.uniform(0, 6.28)) * np.sin(self.xs * speed * 0.43 + g.uniform(0, 6.28))
            return end * (1 - fade) + fade * (lo + (hi - lo) * w)
        A, W, O, D = "bridge_road", "bridge_road_worn", "bridge_road_oil", "bridge_road_dust"
        for s in (-1, 1):
            rows = [(np.zeros_like(self.xs), 0, A, (0, 0, 0))]     # y line, depth, slot outside it, mask
            for c in LANES:
                left, right = wander(0.05), wander(0.05)
                w = blob(0.05, 0.36, 0.22, 1.3)
                deep = 0.007 + wander(0.004)
                rows += [(c - 1.18 + wander(0.06, 2.0), 0, W, (0.2, 0, 0)), (c - 0.88 + left, deep, W, (1, 0, 0)), (c - 0.58 + wander(0.06, 2.0), 0, A, (0.2, 0, 0)),
                         (c - w, 0, O, (0, 0.2, 0)), (c + wander(0.04), 0, O, (0, 1, 0)), (c + w, 0, A, (0, 0.2, 0)),
                         (c + 0.58 + wander(0.06, 2.0), 0, W, (0.2, 0, 0)), (c + 0.88 + right, deep, W, (1, 0, 0)), (c + 1.18 + wander(0.06, 2.0), 0, A, (0.2, 0, 0))]
            rows += [(KERB - blob(0.40, 0.66, 0.46, 1.9), 0, D, (0, 0, 0.2)), (np.full_like(self.xs, GULLY_Y[0]), 0, D, (0, 0, 0.8)), (np.full_like(self.xs, GULLY_Y[1]), 0, D, (0, 0, 1))]
            edge = np.full_like(self.xs, KERB)
            if tower:
                edge[self.xs <= HOLE[1] + 1e-6] = HOLE[2]
            rows += [(edge, 0, D, (0, 0, 1))]
            self.y[s] = np.stack([r[0] for r in rows]); self.z[s] = np.stack([crown(r[0]) - r[1] for r in rows])
            self.rows = [(r[2], r[3]) for r in rows]
        self.build(p, gullies)

    def at(self, x, y):
        s, i = (1 if y >= 0 else -1), int(np.abs(self.xs - x).argmin())
        return float(np.interp(abs(y), self.y[s][:, i], self.z[s][:, i]))

    def build(self, p, gullies):
        me = bpy.data.meshes.new(p.name)
        n, m = len(self.rows), len(self.xs)
        verts, faces, mats, mask, names = [], [], [], [], ["bridge_road", "bridge_road_worn", "bridge_road_oil", "bridge_road_dust"]
        for s in (-1, 1):
            base = len(verts)
            for j in range(n):
                verts += [(self.xs[i], s * self.y[s][j, i], self.z[s][j, i]) for i in range(m)]
                mask += [self.rows[j][1]] * m
            for j in range(n - 1):
                for i in range(m - 1):
                    xm = (self.xs[i] + self.xs[i + 1]) / 2
                    if j == n - 3 and any(a < xm < b and q == s for a, b, q in gullies):
                        continue
                    f = [base + j * m + i, base + j * m + i + 1, base + (j + 1) * m + i + 1, base + (j + 1) * m + i]
                    faces.append(f if s > 0 else f[::-1]); mats.append(names.index(self.rows[j][0]))
            for i, flip in ((0, s > 0), (m - 1, s < 0)):   # cut ends, 5 cm deep
                b2 = len(verts)
                verts += [(self.xs[i], s * self.y[s][j, i], self.z[s][j, i] - 0.05) for j in range(n)]; mask += [(0, 0, 0)] * n
                for j in range(n - 1):
                    f = [base + j * m + i, base + (j + 1) * m + i, b2 + j + 1, b2 + j]
                    faces.append(f if flip else f[::-1]); mats.append(0)
        me.from_pydata(verts, [], faces)
        for q in names:
            me.materials.append(slot(q))
        me.polygons.foreach_set("material_index", mats)
        uv = me.uv_layers.new(name="UVMap")
        vi = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", vi)
        v = np.array(verts); du, dv = p.rng.random() * 3, p.rng.random() * 3
        uv.data.foreach_set("uv", np.stack([v[vi, 1] + du, v[vi, 0] + dv + v[vi, 2] * 0], 1).astype(np.float32).ravel())
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40))
        col = me.color_attributes.new("Wear", "BYTE_COLOR", "CORNER")
        c = np.concatenate([np.array(mask, float), np.ones((len(mask), 1))], 1)[vi]
        col.data.foreach_set("color_srgb", c.astype(np.float32).ravel())
        ob = bpy.data.objects.new(p.name, me); bpy.context.scene.collection.objects.link(ob)
        p.objects.append(ob)


def no_wear(p):
    """Everything that is not asphalt gets an empty mask, so joining never invents one."""
    for ob in p.objects:
        if "Wear" not in ob.data.color_attributes:
            col = ob.data.color_attributes.new("Wear", "BYTE_COLOR", "CORNER")
            col.data.foreach_set("color_srgb", np.tile(np.array((0, 0, 0, 1), np.float32), len(col.data)))


def worn_line(k, road, x0, x1, y, width, wear, gaps=()):
    """Road paint as it survives: thin flakes in ten rows with slanted, uneven ends, thinner where tyres cross it."""
    g, rows, cell = k.rng, 10, 0.022
    n = max(3, int((x1 - x0) / cell))
    xs = np.linspace(x0, x1, n + 1)
    f1, f2, f3, f4 = g.uniform(0, 6.28, 4)
    quads = []
    for r in range(rows):
        q = r / rows * 3.0
        field = 0.5 + 0.17 * np.sin(xs[:-1] * 1.7 + f1) + 0.13 * np.sin(xs[:-1] * 5.1 + q + f2) + 0.12 * np.sin(xs[:-1] * 17 + 1.7 * q + f3) + 0.10 * np.sin(xs[:-1] * 41 - 2.3 * q + f4)
        lose = 0.85 * field + 0.15 * g.random(n) < wear + (0.09 if r in (0, rows - 1) else 0.0)
        for a, b in gaps:
            lose |= (xs[1:] > a) & (xs[:-1] < b)
        y0, y1 = y + width * (r / rows - 0.5), y + width * ((r + 1) / rows - 0.5)
        i = 0
        while i < n:
            if lose[i]:
                i += 1; continue
            j = i
            while j < n and not lose[j]:
                j += 1
            e = g.uniform(-0.016, 0.016, 4)
            a, b = (xs[i], xs[j])
            c = [(a + e[0], y0), (b + e[1], y0), (b + e[2], y1), (a + e[3], y1)]
            quads.append([(min(max(u, 0.004), road.len - 0.004), v, crown(v) + 0.0022) for u, v in c])
            i = j
    if quads:
        v = np.array(quads)
        k._push(v, [[0, 1, 2, 3]], v[:, :, [1, 0]], ROAD_PAINT)


def tar_line(k, road, pts, width):
    """A poured crack seal wandering over the road."""
    pts = np.array(pts); w = width * k.rng.uniform(0.6, 1.3, len(pts)) / 2
    d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    row = lambda q: np.array([(x, y, road.at(x, y) + 0.003) for x, y in q])
    a, b = row(pts - nrm * w[:, None]), row(pts + nrm * w[:, None])
    v = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1)
    k._push(v, [[0, 1, 2, 3]], v[:, :, [1, 0]], "bridge_tar")


def crack(k, road, x0, y0, x1, y1, width=0.022):
    n = max(6, int(math.hypot(x1 - x0, y1 - y0) / 0.09))
    t = np.linspace(0, 1, n)
    off = np.cumsum(k.rng.normal(0, 0.026, n)); off -= t * off[-1]
    L = math.hypot(x1 - x0, y1 - y0)
    tar_line(k, road, np.stack([x0 + (x1 - x0) * t - (y1 - y0) / L * off, y0 + (y1 - y0) * t + (x1 - x0) / L * off], 1), width)


def gully(k, x0, x1, s):
    """A cast grating flush in the channel over a shallow pit, a few bars clogged with silt."""
    y0, y1 = GULLY_Y; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; z = crown(ym)
    k.boxes((xm, s * ym, -0.045), ((x1 - x0) / 2, (y1 - y0) / 2, 0.004), "bridge_tar")
    for y in (y0 + 0.012, y1 - 0.012):
        k.boxes((xm, s * y, z - 0.021), ((x1 - x0) / 2 - 0.001, 0.011, 0.021), "iron_dark")
    for x in (x0 + 0.012, x1 - 0.012, xm):
        k.boxes((x, s * ym, z - 0.022), (0.011, (y1 - y0) / 2 - 0.024, 0.021), "iron_dark")
    n = 11
    for i in range(n):
        x = x0 + 0.024 + (x1 - x0 - 0.048) * (i + 0.5) / n
        k.boxes((x, s * ym, z - 0.018), (0.0085, (y1 - y0) / 2 - 0.022, 0.017), "iron_dark", chamfer=0.003)
    a = k.rng.uniform(x0 + 0.08, xm - 0.05)
    k.boxes((a + 0.06, s * (y1 - 0.09), z - 0.026), (0.055, 0.06, 0.018), "bridge_road_dust", chamfer=0.012)


def deck_piece(p, length, variant=1, tower=False):
    """One bay of road and both footways: worn asphalt on a slab over pressed-steel troughing, six stringers, kerbs, slabs, fascia girders."""
    k, x1, g = Bulk(p), length - 0.003, p.rng
    hole = HOLE if tower else None
    gullies = [(length * f - 0.26, length * f + 0.26, s) for s, f in ((-1, 0.62 + 0.05 * variant), (1, 0.40 + 0.09 * variant))]
    road = Road(p, x1, gullies, tower)
    p.extrude([(-KERB + 0.06, -0.053), (0, CROWN - 0.062), (KERB - 0.06, -0.053), (KERB - 0.06, -0.21), (-KERB + 0.06, -0.21)], x1, "bridge_concrete", plane="yz", bevel=0.0)
    n = round(length / 0.80)  # troughing
    s = x1 / n
    zig = []
    for i in range(n):
        zig += [(i * s, -0.212), (i * s + s * 0.32, -0.212), (i * s + s * 0.46, -0.352), (i * s + s * 0.86, -0.352)]
    zig = [(x + 0.002, z) for x, z in zig] + [(x1, -0.212)]
    p.extrude(zig + [(x, z - 0.012) for x, z in reversed(zig)], 2 * KERB - 0.14, PAINT, plane="xz", at=-KERB + 0.07, bevel=0.0)
    for y in (-9.4, -5.65, -1.9, 1.9, 5.65, 9.4):
        i_beam(k, 0.02, x1 - 0.02, y, -0.368, 0.74, 0.26, k.coat(PAINT, 0.12))
        xs = np.arange(0.4, x1 - 0.2, 0.32)
        k.light = True   # seen only from boats
        for q in (-1, 1):
            k.rivets([(x, y + q * 0.007, z) for x in xs for z in (-0.44, -1.04)], (0, q, 0), 0.017)
        k.light = False
    wear = (0.24, 0.36, 0.47)[variant - 1]
    for y in (-0.11, 0.11):
        worn_line(k, road, 0.004, x1 - 0.004, y, 0.10, wear)
    for y in (-7.17, -3.61, 3.61, 7.17):
        for i in range(2):
            a = x1 * (i + 0.28) / 2
            worn_line(k, road, a, min(a + 2.7, x1 - 0.01), y, 0.10, wear + g.uniform(-0.06, 0.12))
    for s in (-1, 1):
        worn_line(k, road, 0.004, x1 - 0.004, s * (KERB - 0.50), 0.09, wear + 0.10)
    for a, b, s in gullies:
        gully(k, a, b, s)
    for _ in range(variant - 1 if not tower else 1):  # crack seals: along a slab joint, or wandering down a wheel track
        s, c = g.choice((-1, 1)), g.choice(LANES)
        if g.random() < 0.45:
            x = g.uniform(0.25, 0.75) * length
            crack(k, road, x, s * 0.3, x + g.uniform(-0.6, 0.6), s * (KERB - 0.7))
        else:
            a = g.uniform(0.4, length * 0.4)
            crack(k, road, a, s * (c + 0.6), a + g.uniform(3.0, length * 0.5), s * (c + g.uniform(0.4, 1.0)))
    for s in (-1, 1):
        def put(rects, z, hz, mat, chamfer, trim=0.0, tilt=0.0):
            for a, b, c, d in rects:
                f = None
                if tilt:
                    u, v = g.uniform(-tilt, tilt), g.uniform(-tilt, tilt)
                    f = np.array([[1, 0, -u], [0, 1, -v], [u, v, 1.0]])
                k.boxes(((a + b) / 2, s * (c + d) / 2, z), ((b - a) / 2 - trim, (d - c) / 2 - trim, hz), mat, f, chamfer=chamfer)
        m = max(2, round(length / 0.92)); w = x1 / m
        low = g.randrange(1, m)
        for i in range(m):   # kerb stones; one has sunk and leans
            sunk = i == low
            put(less(w * i, w * (i + 1), KERB, KERB + 0.20, hole), FOOT_TOP / 2 - 0.045 - (0.018 if sunk else 0) + g.uniform(-0.004, 0.003), FOOT_TOP / 2 + 0.05,
                STONE if g.random() < 0.8 else "bridge_stone_pale", g.uniform(0.012, 0.034), 0.003, 0.012 if sunk else 0.002)
        put(less(0, x1, KERB + 0.205, KERB + 1.315, hole), 0.075, 0.118, "bridge_concrete", 0.006)
        m = round(length / 1.35); w = x1 / m
        inner, outer = KERB + 1.32, FOOT_OUT - 0.10
        for r in range(2):
            a, b = inner + (outer - inner) * r / 2, inner + (outer - inner) * (r + 1) / 2
            for i in range(m):
                new = g.random() < 0.06
                put(less(w * i, w * (i + 1), a, b, hole), FOOT_TOP - 0.055 + g.uniform(-0.006, 0.002), 0.05, "bridge_concrete" if new else "footpath", 0.007, 0.004, 0.0035)
        put(less(0, x1, KERB + 1.33, KERB + 4.57, hole), 0.03, 0.06, "bridge_concrete", 0.004)
        for y in (KERB + 1.9, KERB + 3.3):
            i_beam(k, 0.02, x1 - 0.02, s * y, -0.033, 0.36, 0.18)
        if tower:   # the opening round the post: an upright skirt, a lapped angle on the paving, and what is left of the sealant
            x, ya, yb = HOLE[1], HOLE[2], HOLE[3]
            z = FOOT_TOP
            k.boxes((x + 0.005, s * (ya + yb) / 2, z - 0.09), (0.005, (yb - ya) / 2, 0.115), AGED, chamfer=0.003)
            k.boxes((x / 2, s * (yb + 0.005), z - 0.09), (x / 2, 0.005, 0.115), AGED, chamfer=0.003)
            k.boxes((x + 0.052, s * (KERB + 0.01 + yb + 0.10) / 2, z + 0.004), (0.050, (yb + 0.10 - KERB - 0.01) / 2, 0.006), AGED, chamfer=0.003)
            k.boxes((x / 2, s * (yb + 0.052), z + 0.004), (x / 2, 0.050, 0.006), AGED, chamfer=0.003)
            k.rivets([(x + 0.06, s * v, z + 0.010) for v in np.linspace(KERB + 0.12, yb - 0.02, 7)] + [(v, s * (yb + 0.06), z + 0.010) for v in np.linspace(0.12, x - 0.05, 8)], (0, 0, 1), 0.015, AGED, fine=True)
            k.boxes((x / 2, s * (ya - 0.022), crown(ya) - 0.006), (x / 2, 0.020, 0.010), AGED, chamfer=0.003)
            for a, b in ((0.05, 0.60), (0.74, 1.50)):
                k.boxes(((a + b) / 2, s * (yb - 0.018), z - 0.030), ((b - a) / 2, 0.015, 0.016), "rubber", chamfer=0.006)
            for a, b in ((0.10, 0.52), (0.60, 1.35)):
                k.boxes((x - 0.018, s * (ya + (a + b) / 2), z - 0.034), (0.015, (b - a) / 2, 0.016), "rubber", chamfer=0.006)
        # fascia girder: web, flange angles, stiffeners, rivets close enough to read from a ferry
        y, coat = FASCIA_Y, k.coat(PAINT, 0.0)
        k.boxes((x1 / 2, s * y, -0.50), (x1 / 2, 0.010, 0.70), coat)
        for z in (0.185, -1.185):
            k.boxes((x1 / 2, s * (y - 0.055), z), (x1 / 2, 0.10, 0.012))
            q = math.copysign(0.075, z)
            k.boxes((x1 / 2, s * (y + 0.016), z - q), (x1 / 2, 0.006, 0.075), chamfer=0.003)
            k.rivets([(x, s * (y + 0.022), z - q) for x in np.arange(0.08, x1, 0.16)], (0, s, 0), 0.018)
        for i in range(6):
            x = x1 * (i + 0.5) / 6
            k.boxes((x, s * (y + 0.016), -0.50), (0.075, 0.006, 0.53), chamfer=0.003)
            k.boxes((x, s * (y + 0.060), -0.50), (0.006, 0.040, 0.53), chamfer=0.003)
            k.rivets([(x - 0.04, s * (y + 0.022), z) for z in np.arange(-0.95, 0.0, 0.15)], (0, s, 0), 0.018)
        p.cylinder((0.0, s * (y - 0.45), -0.62), (x1, s * (y - 0.45), -0.62), 0.11, AGED, sides=20, bevel=0.0)
        for f in (0.25, 0.75):
            k.boxes((x1 * f, s * (y - 0.24), -0.76), (0.03, 0.24, 0.02), AGED)
    k.flush()
    no_wear(p)


def rail_piece(p, length, variant=1):
    """The parapet: stout posts, a round top rail and close uprights in rust-brown paint. Variant 2 has a mended panel and a lost cap."""
    k, n, g = Bulk(p), 5, p.rng
    w, z0 = length / n, FOOT_TOP - 0.01
    lost, new = (3, 1) if variant == 2 else (-1, -1)
    for i in range(n):
        x = w * (i + 0.5)
        k.boxes((x, 0, z0 + 0.55), (0.055, 0.055, 0.55), RAIL, chamfer=0.012)
        if i == lost:   # the cap is gone: an open box end with silt in it
            k.boxes((x, 0, z0 + 1.0995), (0.045, 0.045, 0.003), "rubber")
        else:
            k.boxes((x, 0, z0 + 1.125), (0.075, 0.075, 0.025), RAIL, chamfer=0.012)
        k.boxes((x, 0, z0 + 0.015), (0.13, 0.11, 0.016), RAIL, chamfer=0.005)
        k.rivets([(x + a, b, z0 + 0.031) for a in (-0.1, 0.1) for b in (-0.08, 0.08)], (0, 0, 1), 0.016, RAIL, fine=True)
    dent = length * (0.37 if variant == 2 else 0.71)
    pts = [(x, 0.0, z0 + 1.02 - 0.018 * math.exp(-((x - dent) / 0.22) ** 2)) for x in sorted({0.0, length, *np.linspace(dent - 0.6, dent + 0.6, 13)})]
    p.tube(pts, 0.042, RAIL, sides=20)
    for z in (0.86, 0.14):
        k.boxes((length / 2, 0, z0 + z), (length / 2, 0.022, 0.012), RAIL)
    m = round(length / 0.135)
    xs = (np.arange(m) + 0.5) * length / m
    bent = {g.randrange(4, m - 4): g.uniform(-0.05, 0.05) for _ in range(2 if variant == 1 else 4)}
    gone = {g.randrange(4, m - 4)} if variant == 2 else set()
    a, b = w * (new + 0.5) + 0.06, w * (new + 1.5) - 0.06
    if new >= 0:   # a later repair: plain flat bars in another paint, welded in a frame
        k.bar((a, 0.004, z0 + 0.20), (b, 0.004, z0 + 0.20), 0.012, 0.04, "bridge_guard"); k.bar((a, 0.004, z0 + 0.80), (b, 0.004, z0 + 0.80), 0.012, 0.04, "bridge_guard")
        c = round((b - a) / 0.155)
        k.boxes([(a + (b - a) * (i + 0.5) / c, -0.006, z0 + 0.50) for i in range(c)], (0.0125, 0.004, 0.335), "bridge_guard", chamfer=0.002)
    for i, x in enumerate(xs):
        if min(abs(x - w * (j + 0.5)) for j in range(n)) < 0.07 or i in gone or (new >= 0 and a < x < b):
            continue
        if i in bent:
            pts = [(x + bent[i] * math.sin(math.pi * t), 0.03 * math.sin(math.pi * t), z0 + 0.14 + 0.72 * t) for t in np.linspace(0, 1, 7)]
            for q, r in zip(pts, pts[1:]):
                k.bar(q, r, 0.018, 0.018, RAIL, up=(0, 1, 0))
        else:
            k.boxes((x, 0, z0 + 0.50), (0.009, 0.009, 0.36), RAIL, chamfer=0.003)
    k.flush()


def guard_piece(p, length, variant=1, tower=False):
    """Guard rail on the kerb between two hangers: round posts with domed caps and three pipes. By a tower it stops short of the post."""
    k, g = Bulk(p), p.rng
    a, b, z0 = (HOLE[1] + 0.16 if tower else 0.62), length - 0.62, FOOT_TOP - 0.012
    n = 6
    mat = "bridge_guard"
    for i in range(n):
        x = a + (0.22 if tower and i == 0 else 0.08) + (b - a - (0.30 if tower else 0.16)) * i / (n - 1)
        lean = 0.055 if variant == 2 and i == 2 else g.uniform(-0.008, 0.008)
        p.cylinder((x, 0, z0), (x + lean, 0, z0 + 1.02), 0.057, mat, sides=22, bevel=0.004)
        if variant == 2 and i == 4:   # the cap has gone
            p.cylinder((x + lean, 0, z0 + 1.012), (x + lean, 0, z0 + 1.0215), 0.050, "rubber", sides=22, bevel=0.0)
        else:
            p.lathe([(0.066, 0), (0.068, 0.02), (0.050, 0.055), (0.0, 0.070)], mat, sides=22, origin=(x + lean, 0, z0 + 1.02))
        k.boxes((x, 0, z0 + 0.012), (0.11, 0.11, 0.010), mat)
        k.rivets([(x + u, v, z0 + 0.022) for u in (-0.085, 0.085) for v in (-0.085, 0.085)], (0, 0, 1), 0.013, mat, fine=True)
        for z in (0.38, 0.65, 0.92):   # a collar where each pipe goes through
            xx = x + lean * z / 1.02
            p.cylinder((xx - 0.068, 0, z0 + z), (xx + 0.068, 0, z0 + z), 0.030, mat, sides=14, bevel=0.003)
    a += 0.145 if tower else 0.0   # by a tower the pipes end in a short cap just past their own last post
    for i, z in enumerate((0.38, 0.65, 0.92)):
        dip = -0.03 if variant == 2 and i == 2 else g.uniform(-0.006, 0.004)
        m = a + (b - a) * (0.30 if variant == 2 else 0.6)
        p.tube([(a, 0, z0 + z), (a + 0.01, 0, z0 + z)] + [(m + d, 0, z0 + z + dip * math.exp(-(d / 0.35) ** 2)) for d in np.linspace(-0.9, 0.9, 9)] + [(b - 0.01, 0, z0 + z), (b, 0, z0 + z)], 0.024, mat, sides=16)
    k.flush()


for _b, _len in BAY.items():
    for _name, _fn, _count, _piv in (("deck", deck_piece, 3, "bay start, mid-road, kerb-line road level"), ("rail", rail_piece, 2, "bay start, parapet line, road level"),
                                     ("guard", guard_piece, 2, "bay start, hanger line, road level")):
        for _v in range(1, _count + 1):
            @piece(f"kit.bridge.{_name}_{_b}_{_v}", replaces="new", length_cm=round(_len * 100, 1), pivot=_piv)
            def _(p, fn=_fn, length=_len, v=_v):
                fn(p, length, v)
for _b in "ca":
    for _name, _fn in (("deck", deck_piece), ("guard", guard_piece)):
        @piece(f"kit.bridge.{_name}_{_b}t", replaces="new", length_cm=round(BAY[_b] * 100, 1), pivot="tower end of the bay; runs away from the tower")
        def _(p, fn=_fn, length=BAY[_b]):
            fn(p, length, 1 if fn is guard_piece else 2, True)


# ------------------------------------------------------------------ hanger casings
def scuff(k, at, u, v, reach):
    """A rubbed place: a loose bundle of hair-thin broken scratches that share a direction, from a barrow, a crate or a tyre."""
    g, at, u, v = k.rng, np.asarray(at, float), np.asarray(u, float), np.asarray(v, float)
    lean = g.normal(0, 0.16)
    for _ in range(int(g.integers(5, 13))):
        long, a = reach * g.uniform(0.12, 1.0), lean + g.normal(0, 0.05)
        d, n = math.cos(a) * u + math.sin(a) * v, -math.sin(a) * u + math.cos(a) * v
        o = at + u * g.normal(0, reach * 0.35) + v * g.normal(0, 0.018)
        t = np.linspace(-0.5, 0.5, 9)
        w = g.uniform(0.0004, 0.0022) * (1 - (2 * t) ** 2) ** 0.6 * g.uniform(0.35, 1.3, 9)
        c = o + (t * long)[:, None] * d + (np.cumsum(g.normal(0, 0.0007, 9)))[:, None] * n
        lo, hi = c - w[:, None] * n, c + w[:, None] * n
        quad = np.stack([lo[:-1], lo[1:], hi[1:], hi[:-1]], 1)[g.random(8) > 0.16]
        if np.cross(u, v) @ (at * (0, 1, 0)) < 0:
            quad = quad[:, ::-1]
        if len(quad):
            k._push(quad, [[0, 1, 2, 3]], np.stack([quad @ u, quad @ v], -1), "bridge_casing_scrape")


def silt(k, hx, hy, r):
    """What brooms leave: a low uneven bank of dust where a casing or post stands on the paving."""
    g, pts = k.rng, []
    for cx, cy, a0 in ((hx - r, hy - r, 0.0), (r - hx, hy - r, 0.5), (r - hx, r - hy, 1.0), (hx - r, r - hy, 1.5)):
        for t in np.linspace(a0, a0 + 0.5, 5) * math.pi:
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t), math.cos(t), math.sin(t)))
        x, y, nx, ny = pts[-1]
        far = (2 * (hx - r)) if abs(ny) > 0.5 else (2 * (hy - r))
        m = 9
        pts += [(x - ny * far * i / m, y + nx * far * i / m, nx, ny) for i in range(1, m)]
    q = np.array(pts); n = len(q)
    f, w = np.arange(n) * 2 * math.pi / n, g.uniform(0, 6.28, 4)
    wave = 0.5 + 0.22 * np.sin(2 * f + w[0]) + 0.18 * np.sin(5 * f + w[1]) + 0.12 * np.sin(11 * f + w[2]) + g.uniform(-0.12, 0.12, n)
    wave = np.clip(wave, 0.05, 1.0)
    ring = lambda out, z: np.concatenate([q[:, :2] + q[:, 2:] * np.reshape(out, (-1, 1)), np.broadcast_to(np.reshape(z, (-1, 1)), (n, 1))], 1)
    rows = [ring(-0.004, 0.012 + 0.034 * wave), ring(0.010 + 0.012 * wave, 0.012 + 0.014 * wave), ring(0.018 + 0.060 * wave, 0.0)]
    for a, b in zip(rows, rows[1:]):
        quad = np.stack([b, np.roll(b, -1, 0), np.roll(a, -1, 0), a], 1)
        k._push(quad, [[0, 1, 2, 3]], quad[:, :, :2] + quad[:, :, 2:], DUST)


def foot_piece(p, variant):
    """Washable fibreglass hood round a hanger's foot: grey to head height, a flared maroon shoe. 1 sound, 2 scraped and patched, 3 old and split."""
    k, g = Bulk(p), p.rng
    upper = "bridge_casing" if variant != 3 else "bridge_casing_old"
    r, hx, hy = 0.050, 0.385, 0.435   # one half shell seen from above: half an end, a round corner, a side, a round corner, half an end
    path = [(hx, y) for y in np.linspace(0, hy - r, 5)[:-1]] + [(hx - r + r * math.cos(t), hy - r + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)]
    path += [(x, hy) for x in np.linspace(hx - r, 0, 10)[1:]]
    path = np.array(path + [(-x, y) for x, y in path[-2::-1]])
    nu = len(path) - 1
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])

    def swell(x, z, q):   # how far the hand-laid laminate stands off its mould line
        v, flat = (z - 0.40) / 1.72, max(0.0, 1 - (x / (hx - r)) ** 2)
        dent = 0.022 * math.exp(-((x - 0.10) / 0.12) ** 2 - ((v - 0.28) / 0.07) ** 2) if variant == 2 and q < 0 else 0.0
        return 0.006 * flat * math.sin(math.pi * v) - dent
    for q in (-1, 1):   # two half shells meet at a flanged seam on the narrow faces
        def half(u, v, q=q):
            x, y = path[round(u * nu)]
            z = 0.40 + 1.72 * v
            return x, q * (y + (swell(x, z, q) if y > hy - 1e-6 else 0.0)), z
        ob = p.sheet(half, nu, 30, upper, (1.0, 1.72), 0.008, smooth=60)
        for loop in ob.data.uv_layers["UVMap"].data:   # the columns are not evenly spaced, so put the true distance back into the UVs
            loop.uv.x = run[min(nu, max(0, round(loop.uv.x * nu)))] + 2 * (q + 1)
        k.boxes((q * 0.402, 0, 1.27), (0.016, 0.006, 0.84), upper, chamfer=0.003)
        for z in np.linspace(0.62, 1.95, 6):
            if variant == 3 and q > 0 and z > 1.7:
                continue
            p.cylinder((q * 0.404, -0.014, z), (q * 0.404, 0.014, z), 0.012, "steel_bare", sides=6, bevel=0.002)
    k.boxes((0, 0, 2.125), (0.41, 0.46, 0.018), upper, chamfer=0.012)
    k.flush()
    rings = [(0.50, 0.55, 0.0), (0.50, 0.55, 0.12), (0.43, 0.475, 0.34), (0.405, 0.45, 0.42)]
    bm = bmesh.new()
    vs = [[bm.verts.new(c) for c in ((-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z))] for a, b, z in rings]
    for lo, hi in zip(vs, vs[1:]):
        for i in range(4):
            bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
    bm.faces.new(vs[-1]); bm.faces.new(vs[0][::-1])
    p._add(bm, "bridge_casing_maroon" if variant != 3 else "bridge_casing_maroon_old", 0.040, 5, 40, "box", "z", None, 0.0)
    k = Bulk(p)
    for s in (-1, 1):   # what walkers and tyres leave: scrapes to the bare laminate, betel spit
        slope = lambda z: 0.55 - (z - 0.12) * 0.075 / 0.22
        tilt = np.array((0, -s * 0.323, 0.946))
        for _ in range((2, 5, 8)[variant - 1]):
            z = g.uniform(0.16, 0.30)
            scuff(k, (g.uniform(-0.30, 0.30), s * (slope(z) + 0.0010), z), (1, 0, 0), tilt, 0.13)
        for _ in range((3, 6, 9)[variant - 1]):
            z = 0.45 + abs(g.gauss(0, 0.22))
            x, z = g.uniform(-0.28, 0.28), max(z, 0.47) + 0.03
            splat(k, (x, s * (hy + 0.0048 + swell(x, z, s)), z), (1, 0, 0), (0, 0, 1), g.uniform(0.008, 0.026), "bridge_betel", g.randrange(0, 3))
    silt(k, 0.50, 0.55, 0.040)
    if variant == 2:   # a bolted-on repair sheet
        k.boxes((-0.08, 0.447, 1.05), (0.20, 0.004, 0.26), "bridge_casing_old", chamfer=0.003)
        k.rivets([(-0.08 + a, 0.451, 1.05 + b) for a in (-0.17, 0, 0.17) for b in (-0.23, 0, 0.23) if a or b], (0, 1, 0), 0.010, "steel_bare", fine=True)
    if variant == 3:   # a split in the laminate, held by two bolted steel straps
        zs = np.linspace(0.86, 1.52, 15)
        xs = 0.04 + np.cumsum([g.uniform(-0.013, 0.013) for _ in zs])
        w = 0.0028 * np.sin(np.linspace(0.08, math.pi - 0.08, 15))
        face = [-(hy + 0.0050 + swell(x, z, -1)) for x, z in zip(xs, zs)]
        lo, hi = np.stack([xs - w, face, zs], 1), np.stack([xs + w, face, zs], 1)
        quad = np.stack([lo[:-1], hi[:-1], hi[1:], lo[1:]], 1)
        k._push(quad, [[0, 1, 2, 3]], quad[:, :, [0, 2]], "rubber")
        for z, tilt in ((1.02, 0.008), (1.33, -0.012)):
            x = float(np.interp(z, zs, xs)); y = -(hy + 0.0075 + swell(x, z, -1))
            k.bar((x - 0.085, y, z - tilt), (x + 0.085, y, z + tilt), 0.004, 0.034, AGED, chamfer=0.001)
            k.rivets([(x + d, y - 0.002, z + tilt * d / 0.085) for d in (-0.065, -0.035, 0.035, 0.065)], (0, -1, 0), 0.007, "steel_bare", fine=True)
    k.flush()


for _v in (1, 2, 3):
    @piece(f"kit.bridge.hanger_foot_{_v}", replaces="new", pivot="kerb-line road level, hanger centre")
    def _(p, v=_v):
        foot_piece(p, v)


# ------------------------------------------------------------------ joints, mends, lamp
def joint_piece(p, tower=False):
    """Expansion joint: interlocking steel fingers across the road, lapped cover plates on the footways; by a tower the plates stop at the post's collar."""
    k, tilt = Bulk(p), 1 / 48
    edge = (HOLE[2] - 0.045 if tower else KERB)
    for s in (-1, 1):
        f = np.array([[1, 0, 0], [0, 1, s * tilt], [0, -s * tilt, 1.0]])
        mid = lambda y: crown(y) + 0.004
        for q in (-1, 1):
            k.boxes((q * 0.29, s * (edge - 0.02) / 2, mid((edge - 0.02) / 2)), (0.15, (edge - 0.02) / 2, 0.009), "bridge_iron_worn", f)
            ys = np.arange(0.12, edge - 0.1, 0.13) + (0.065 if q > 0 else 0)
            k.boxes([(q * 0.055, s * y, mid(y)) for y in ys], (0.090, 0.024, 0.008), "bridge_iron_worn", f)
            k.rivets([(q * 0.36, s * y, mid(y) + 0.008) for y in np.arange(0.3, edge - 0.1, 0.42)], (0, 0, 1), 0.02, "bridge_iron_worn", fine=True)
        k.boxes((0, s * edge / 2, crown(edge / 2) - 0.05), (0.14, edge / 2, 0.012), "rubber", f)
        spans = [(HOLE[3] + 0.115, FOOT_OUT - 0.10)] if tower else [(KERB + 0.22, KERB + 1.30), (KERB + 1.34, FOOT_OUT - 0.10)]
        for a, b in spans:   # chequered plates, each lapped 6 cm over the next
            n = max(1, round((b - a) / 1.1)); w = (b - a) / n
            for i in range(n):
                y0, y1 = a + w * i - (0.06 if i else 0), a + w * (i + 1)
                z = FOOT_TOP + 0.004 + 0.006 * (i % 2)
                k.boxes((0, s * (y0 + y1) / 2, z), (0.26, (y1 - y0) / 2, 0.0035), "bridge_plate", chamfer=0.003)
                k.rivets([(q * 0.215, s * y, z + 0.0035) for q in (-1, 1) for y in np.linspace(y0 + 0.10, y1 - 0.12, 4)], (0, 0, 1), 0.013, "steel_bare", fine=True)
    k.flush()


@piece("kit.bridge.joint", replaces="new", pivot="station, mid-road, kerb-line road level")
def _(p):
    joint_piece(p)


@piece("kit.bridge.joint_tower", replaces="new", pivot="station at a tower, mid-road, kerb-line road level")
def _(p):
    joint_piece(p, True)


def mend_piece(p, half, square):
    """A mended patch: a hand-cut ragged edge, 3 mm proud, sealed with tar. It leans with the crossfall for the +Y half; turn it 180 degrees for the other."""
    k, a, g = Bulk(p), 1 / 48, p.rng
    v = np.array((0, 1, -a)) / math.hypot(1, a)
    n = 44
    t = (np.arange(n) + 0.5) * 2 * math.pi / n
    e = 0.30 if square else 0.62   # superellipse: nearly square, or a rounded blob
    pts = np.stack([half[0] * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e, half[1] * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e], 1)
    rough = np.array([g.uniform(-0.035, 0.035) for _ in range(n)]) + 0.05 * np.sin(3 * t + g.uniform(0, 6))
    pts *= (1 + rough / np.linalg.norm(pts, axis=1))[:, None]
    k.plate(pts, (0, 0, -0.005), (1, 0, 0), v, 0.016, "bridge_road_mend", 0.003)
    c = np.concatenate([pts, pts[:1]])
    w = np.array([g.uniform(0.012, 0.030) for _ in range(n)]); w = np.append(w, w[0])
    d = c / np.linalg.norm(c, axis=1, keepdims=True)
    put = lambda q: np.stack([q[:, 0], q[:, 1], -q[:, 1] * a + 0.0042], 1)
    i, o = put(c - d * w[:, None]), put(c + d * w[:, None])
    quad = np.stack([i[:-1], o[:-1], o[1:], i[1:]], 1)
    k._push(quad, [[0, 1, 2, 3]], quad[:, :, [1, 0]], "bridge_tar")
    k.flush()


@piece("kit.bridge.road_mend_a", replaces="new", pivot="road surface, patch centre")
def _(p):
    mend_piece(p, (1.10, 0.72), False)


@piece("kit.bridge.road_mend_b", replaces="new", pivot="road surface, patch centre")
def _(p):
    mend_piece(p, (0.55, 1.36), True)


def turned(p, profile, mat, sides, origin=(0, 0, 0)):
    """pwkit's lathe with each band unwrapped at its own radius, so a slim post under a wide lid keeps metre-scale texture."""
    ob = p.lathe(profile, mat, sides=sides, origin=origin)
    me, wide = ob.data, max(r for r, _ in profile)
    uv = me.uv_layers["UVMap"].data
    for f in me.polygons:
        r = np.mean([math.hypot(me.vertices[i].co.x - origin[0], me.vertices[i].co.y - origin[1]) for i in f.vertices])
        for li in f.loop_indices:
            uv[li].uv.x *= max(r, 0.004) / wide
    return ob


@piece("kit.bridge.lamp", replaces="new", pivot="footway surface, post centre")
def _(p):
    """Footway lamp: a cast base, a slim tapered post and a funnel lantern with a flat lid. The lens is its own light-giving slot."""
    turned(p, [(0.0, 0.0), (0.17, 0), (0.17, 0.05), (0.135, 0.09), (0.125, 0.50), (0.145, 0.54), (0.145, 0.59), (0.085, 0.68), (0.066, 0.80),
               (0.045, 3.55), (0.060, 3.57), (0.060, 3.64), (0.034, 3.68), (0.034, 3.80), (0.0, 3.80)], AGED, 28)
    turned(p, [(0.0, 3.78), (0.075, 3.79), (0.085, 3.83), (0.215, 4.22), (0.205, 4.225), (0.0, 4.20)], "bridge_lamp", 32)
    turned(p, [(0.0, 4.33), (0.09, 4.325), (0.235, 4.275), (0.250, 4.255), (0.250, 4.215), (0.236, 4.212), (0.236, 4.240), (0.0, 4.250)][::-1], AGED, 32)
    turned(p, [(0.0, 4.40), (0.022, 4.39), (0.030, 4.365), (0.018, 4.335), (0.03, 4.32)][::-1], AGED, 16)
    for i in range(6):
        a = i * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        p.tube([(0.088 * c, 0.088 * s, 3.82), (0.221 * c, 0.221 * s, 4.225)], 0.0065, AGED, sides=8)
    k = Bulk(p)
    k.boxes((0.130, 0, 0.30), (0.010, 0.055, 0.12), AGED)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        p.cylinder((0.148 * math.cos(a), 0.148 * math.sin(a), 0.045), (0.148 * math.cos(a), 0.148 * math.sin(a), 0.075), 0.014, "steel_bare", sides=6, bevel=0.002)
    k.flush()
