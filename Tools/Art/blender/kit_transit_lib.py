"""Shared coachwork for the transit family. No pieces are registered here."""
import importlib
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

import pwkit
from pwkit import slot
from kit_vehicle_fit import round_lamp
from kit_vehicle_lib import circle, cushion, dense, disc, loft, panel, place, raw, ribbon, rrect, spline, turn


def borrow(name):
    """Imports another kit for its helpers only: its pieces stay unregistered unless that kit is asked for by itself."""
    if name in sys.modules:
        return sys.modules[name]
    before = dict(pwkit.PIECES)
    module = importlib.import_module(name)
    pwkit.PIECES.clear()
    pwkit.PIECES.update(before)
    del sys.modules[name]
    return module


_coach = borrow("kit_vehicle_c")
grab = _coach.grab
BLACK, STEEL, RUBBER, LINING, GLASS = "vehicle_chassis_black", "steel_bare", "rubber", "vehicle_lining_cream", "vehicle_glass"


def dents(seed, amount=0.0016, size=1.6, knocks=()):
    """Sheet steel is never flat: a millimetre or two of slow waviness, which is what breaks up a clear-coat reflection.
    knocks are real dents, (x, side, z, radius, depth)."""
    off = Vector((seed * 7.3, seed * 1.7, seed * 3.1))

    def bulge(q):
        out = math.tanh(q.y * 3) * (noise.noise(q * size + off) + noise.noise(q * size * 3.1 + off) * 0.35) * amount
        for x, side, z, r, depth in knocks:
            d = ((q.x - x) ** 2 + ((q.z - z) * 1.5) ** 2) / (r * r)
            if d < 6 and q.y * side > 0:
                out -= side * depth * (math.exp(-d * 1.6) - 0.22 * math.exp(-(math.sqrt(d) - 1.25) ** 2 * 9))
        return Vector((0, out, 0))
    return bulge


# ------------------------------------------------------------ which way a surface faces
def rebuild(p, ob, co, no, reverse=True):
    """Remakes one shell with mapped points and normals and, by default, reversed faces. UVs and slots are kept."""
    me = ob.data
    order = [list(reversed(f.loop_indices)) if reverse else list(f.loop_indices) for f in me.polygons]
    new = bpy.data.meshes.new(p.name)
    new.from_pydata([co(v.co) for v in me.vertices], [], [tuple(me.loops[i].vertex_index for i in f) for f in order])
    new.shade_smooth()
    layer = new.uv_layers.new(name="UVMap").data
    for k, i in enumerate(i for f in order for i in f):
        layer[k].uv = me.uv_layers[0].data[i].uv
    new.normals_split_custom_set([no(me.corner_normals[i].vector) for f in order for i in f])
    for m in me.materials:
        new.materials.append(m)
    new.polygons.foreach_set("material_index", [f.material_index for f in me.polygons])
    ob.data = new


def flip_x(p, first=0):
    """Mirrors every shell made since index 'first' in x (a car's other end); doors stay on the same side."""
    for ob in p.objects[first:]:
        rebuild(p, ob, lambda v: (-v.x, v.y, v.z), lambda n: Vector((-n.x, n.y, n.z)))


def flip_y(p, first=0):
    """Mirrors every shell in y: the right-hand switch."""
    for ob in p.objects[first:]:
        rebuild(p, ob, lambda v: (v.x, -v.y, v.z), lambda n: Vector((n.x, -n.y, n.z)))


def face(p, obs, out):
    """Turns open shells so that they look toward 'out'. The game's materials are one-sided: a shell that looks away is not drawn."""
    out = Vector(out)
    for ob in obs:
        if sum(f.area * f.normal.dot(out) for f in ob.data.polygons) < 0:
            rebuild(p, ob, lambda v: v.copy(), lambda n: -n)


def lamp(p, at, r, lens="vehicle_lamp_head", depth=0.07, bulb=True, sides=32, yaw=0.0, **kw):
    """The shared round lamp with its bowl (or solid lens) turned to face outward."""
    first = len(p.objects)
    round_lamp(p, at, r, lens, depth, bulb=bulb, sides=sides, yaw=yaw, **kw)
    a = math.radians(yaw)
    face(p, p.objects[first + 1:first + 2], (math.cos(a), math.sin(a), 0))


# ------------------------------------------------------------ paint that has been used
WORN = ("transit_coat_",)
# Where the rust lies in the set steel_worn: (column, row, share) on a 40 x 40 grid over one tile, row 0 at the bottom.
RUST = [
    (5, 0, 0.19), (6, 0, 0.65), (28, 0, 0.68), (6, 1, 0.23), (12, 2, 0.43), (13, 2, 0.81), (30, 2, 0.3), (12, 3, 0.62), (13, 3, 0.58), (14, 3, 0.38), (29, 3, 0.14), (30, 3, 0.1),
    (13, 4, 0.4), (14, 4, 0.85), (15, 4, 0.56), (16, 4, 0.24), (28, 4, 0.13), (29, 4, 0.88), (30, 4, 0.21), (16, 5, 0.11), (10, 8, 0.22), (10, 9, 0.24), (18, 11, 0.2), (19, 11, 0.12),
    (38, 12, 0.21), (12, 13, 0.15), (13, 13, 0.19), (14, 13, 0.4), (15, 13, 0.11), (32, 13, 0.18), (12, 14, 0.28), (13, 14, 0.73), (14, 14, 1), (15, 14, 0.77), (13, 15, 0.29), (14, 15, 0.7),
    (15, 15, 0.36), (32, 15, 0.12), (39, 16, 0.3), (4, 17, 0.1), (25, 18, 0.29), (15, 19, 0.49), (13, 20, 0.14), (13, 21, 0.4), (3, 22, 0.11), (4, 23, 0.14), (4, 24, 0.41), (15, 24, 0.13),
    (0, 25, 0.1), (12, 25, 0.12), (15, 25, 0.37), (0, 26, 0.32), (12, 29, 0.13), (13, 29, 0.37), (23, 29, 0.17), (24, 29, 0.2), (21, 30, 0.22), (38, 31, 0.21), (0, 37, 0.11), (39, 37, 0.11),
    (39, 38, 0.38), (5, 39, 0.22), (17, 39, 0.29)]


def aim(p, ob, tile, used, tries=70):
    """Lays the paint of one panel upright and slides the texture until its rust falls on the edges, above all the lower one."""
    me = ob.data
    X = [v.co.x for v in me.vertices]
    front = sum(f.normal.x * f.area for f in me.polygons) >= 0
    x0 = max(X) if front else min(X)
    if front:
        run = lambda q: q.y + math.copysign(x0 - q.x, q.y)
    else:
        run = lambda q: -q.y - math.copysign(q.x - x0, q.y)
    P = [(run(v.co), v.co.z) for v in me.vertices]
    a0, a1, b0, b1 = min(q[0] for q in P), max(q[0] for q in P), min(q[1] for q in P), max(q[1] for q in P)
    cell, best = tile / 40, None
    for _t in range(tries):
        m, da, db = p.rng.choice((-1, 1)), p.rng.random() * tile, p.rng.random() * tile
        lo, score, hit = min(m * a0, m * a1) + da, p.rng.random() * 0.4, []
        for i, j, w in RUST:
            a = ((i + 0.5) * cell - lo) % tile
            b = ((j + 0.5) * cell - b0 - db) % tile
            while a < a1 - a0:
                bb = b
                while bb < b1 - b0:
                    side = min(a, a1 - a0 - a)
                    score += w * (1.0 if bb < 0.075 else 0.5 if side < 0.06 else 0.15 if b1 - b0 - bb < 0.05 else -1.5) - 0.35 * used.get((i // 3, j // 3), 0) * w
                    hit.append((i // 3, j // 3))
                    bb += tile
                a += tile
        if best is None or score > best[0]:
            best = (score, m, da, db, hit)
    _s, m, da, db, hit = best
    for k in set(hit):
        used[k] = used.get(k, 0) + 1
    layer = me.uv_layers[0].data
    for lp in me.loops:
        a, b = P[lp.vertex_index]
        layer[lp.index].uv = (m * a + da, b + db)


class Body(_coach.Coach):
    """Coach plus collected rivets, inner linings, panels whose paint wears at the edges, and marks of use."""

    def __init__(self, p, shell, lower, upper, seam=0.0016, knocks=(), tile=2.0):
        super().__init__(p, shell, lower, upper, seam)
        self._rv, self._marks, self.used, self.tile = {}, {}, {}, tile
        self.cuts = {1: [], -1: []}
        self.knocks = [(self.u(x, s), z - shell.z0, r) for x, s, z, r, _d in knocks]

    def skin(self, u0, u1, z0, z1, mat, holes=(), step=(0.22, 0.17), fold=0.018, hole_fold=0.02, notch=None, lift=0.0, gap=None):
        a, b, lo, hi = min(u0, u1), max(u0, u1), z0 - self.S.z0, z1 - self.S.z0
        if notch:
            a, b, lo, hi = min(q[0] for q in notch), max(q[0] for q in notch), min(q[1] for q in notch), max(q[1] for q in notch)
        for u, v, r in self.knocks:
            if a - r < u < b + r and lo - r < v < hi + r:
                step = (min(step[0], r / 2.6), min(step[1], r / 2.6))
        if getattr(self.p, "lite", False):
            step = (0.34, 0.24) if min(step) >= 0.1 else (step[0] * 1.7, max(step[1], 0.2))
        out = notch or [(a, lo), (b, lo), (b, hi), (a, hi)]
        panel(self.p, self.S, out, mat, list(holes), step, fold, hole_fold, gap=self.seam if gap is None else gap, lift=lift)
        if mat.startswith(WORN):
            aim(self.p, self.p.objects[-1], self.tile, self.used)

    def window(self, u0, u1, z0, z1, open_=0.0, frame="vehicle_rim_silver"):
        """Aluminium-framed sliding pair behind a rubber gasket; open_ slides one pane over the other."""
        p, S, z = self.p, self.S, self.S.z0
        ribbon(p, S, dense(rrect(u0, u1, z0 - z, z1 - z, 0.045, 3), 0.4), 0.024, 0.007, RUBBER)
        ribbon(p, S, dense(rrect(u0 + 0.012, u1 - 0.012, z0 - z + 0.012, z1 - z - 0.012, 0.035, 2), 0.4), 0.026, 0.014, frame, lift=-0.026)
        mid = (u0 + u1) / 2
        for a, b, lift in ((u0 + 0.014, mid + 0.018, -0.020), (mid - 0.018, u1 - 0.014, -0.030)):
            if lift < -0.025:
                a, b = a - (mid - u0 - 0.03) * open_, b - (mid - u0 - 0.03) * open_
            panel(p, S, [(a, z0 - z + 0.018), (b, z0 - z + 0.018), (b, z1 - z - 0.018), (a, z1 - z - 0.018)], GLASS, [], 0.30, lift=lift, thick=0.004)
            for e in (a, b):
                ribbon(p, S, [(e, z0 - z + 0.02), (e, (z0 + z1) / 2 - z), (e, z1 - z - 0.02)], 0.020, 0.010, frame, closed=False, lift=lift - 0.003)

    def roof(self, mat, rho=0.86, step=(0.20, 0.07), n=120, m=8):
        """The cove above the gutter in two long panels, and the crown between them as one sheet."""
        S, L = self.S, self.L
        v1 = S.v_at(rho)
        for s in (0, 1):
            panel(self.p, S, dense([(s * L, S.h), ((s + 1) * L, S.h), ((s + 1) * L, v1), (s * L, v1)], 0.08), mat, [], step, 0.0)
        rim = [S.pos(2 * L * k / n, v1) for k in range(n)]

        def at(x, y, r):
            pw, q = S.power(x, y)
            return Vector((x, y, S.z1 + (S.top(x, y) - S.z1) * max(0.0, 1 - max(r, 1e-3) ** pw) ** (1 / q)))
        P = [at(S.xm + (q.x - S.xm) * (1 - j / m), q.y * (1 - j / m), rho * (1 - j / m)) for j in range(m + 1) for q in rim]
        N = []
        for j in range(m + 1):
            for k in range(n):
                if j == 0:
                    N.append(S.normal(2 * L * k / n, v1))
                elif j == m:
                    N.append(Vector((0, 0, 1)))
                else:
                    N.append((P[j * n + (k + 1) % n] - P[j * n + k - 1 + (n if k == 0 else 0)]).cross(P[(j + 1) * n + k] - P[(j - 1) * n + k]).normalized())
        raw(self.p, P, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(m) for k in range(n)], mat, N)

    def rivet(self, a, b, n, mat, r=0.006):
        """A row of domed rivet heads: six facets each, rounded by their normals."""
        V, F, N = self._rv.setdefault(mat, ([], [], []))
        for k in range(n):
            t = (k + 0.5) / n
            q, nn = self.S.both(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            t1 = nn.orthogonal().normalized()
            t2 = nn.cross(t1)
            m = len(V)
            for i in range(6):
                d = t1 * math.cos(math.pi * i / 3) + t2 * math.sin(math.pi * i / 3)
                V.append(q + d * r - nn * 0.0004)
                N.append((d + nn * 0.55).normalized())
            V.append(q + nn * 0.0030)
            N.append(nn)
            F += [(m + i, m + (i + 1) % 6, m + 6) for i in range(6)]

    def flush_rivets(self):
        for mat, (v, f, n) in ({} if getattr(self.p, "lite", False) else self._rv).items():
            raw(self.p, v, f, mat, n)
        for mat, (v, f, n) in self._marks.items():
            raw(self.p, v, f, mat, n)
        self._rv, self._marks = {}, {}

    # ---- marks of use, each a thin ragged film just proud of the paint
    def _film(self, mat, ring, centre=None, lift=0.0010):
        V, F, N = self._marks.setdefault(mat, ([], [], []))
        m, k = len(V), len(ring)
        for u, v in ring + ([centre] if centre else []):
            q, n = self.S.both(u, v)
            V.append(q + n * lift)
            N.append(n)
        F.extend([(m + i, m + (i + 1) % k, m + k) for i in range(k)] if centre else [(m, m + i, m + i + 1) for i in range(1, k - 1)])

    def flake(self, u, v, ru, rv, mat, lift=0.0010):
        rng = self.p.rng
        n = 8 if ru + rv < 0.03 else 14
        r = [rng.uniform(0.55, 1.25) for _k in range(n)]
        r = [(r[k - 1] + 2 * r[k] + r[(k + 1) % n]) / 4 * rng.uniform(0.86, 1.14) for k in range(n)]
        self._film(mat, [(u + ru * r[k] * math.cos(2 * math.pi * k / n), max(0.006, v + rv * r[k] * math.sin(2 * math.pi * k / n))) for k in range(n)], (u, max(0.007, v)), lift)

    def chips(self, u, v, ru, rv, n, mat, main=True):
        """Paint broken away: one ragged patch and a scatter of small flakes about it."""
        rng = self.p.rng
        n = n // 3 if getattr(self.p, "lite", False) else n
        if main:
            self.flake(u, v, ru * 0.62, rv * 0.62, mat)
        for _k in range(n):
            a, d, r = rng.uniform(0, 2 * math.pi), rng.uniform(0.5, 1.45), rng.uniform(0.0018, 0.0075)
            self.flake(u + ru * d * math.cos(a), max(0.01, v + rv * d * math.sin(a)), r * rng.uniform(0.8, 1.7), r, mat, 0.0008)

    def run(self, u, v, length, w, mat):
        """A rust stain that ran down from (u, v) and died away."""
        rng = self.p.rng
        drift, left, right = 0.0, [], []
        for k in range(6):
            t = k / 5
            half = w / 2 * (1 - t) ** 0.7 * rng.uniform(0.7, 1.2)
            drift += rng.uniform(-0.0012, 0.0012)
            left.append((u + drift - half, max(0.006, v - length * t)))
            right.append((u + drift + half, max(0.006, v - length * t)))
        for a, b, c, d in zip(left, left[1:], right[1:], right):
            self._film(mat, [a, b, c, d], None, 0.0007)

    def scrape(self, u, v, length, n, mat, slope=0.0, band=0.03):
        """Long horizontal scratches from a passing kerb, cart or bus."""
        rng = self.p.rng
        for _k in range(n):
            a, h, ln, w = u + rng.uniform(-0.3, 0.3) * length, v + rng.uniform(-1, 1) * band, length * rng.uniform(0.25, 0.8), rng.uniform(0.0008, 0.0032)
            self._film(mat, [(a - ln / 2, h - slope * ln / 2), (a, h - w), (a + ln / 2, h + slope * ln / 2), (a + ln * 0.1, h + w)], None, 0.0011)

    def spatter(self, u0, u1, n, mat, fall=0.16, low=0.012, clear=lambda u, v: True, size=1.0):
        """Road mud thrown up by the wheels: dense at the bottom edge, thinning out upward."""
        rng = self.p.rng
        V, F, N = self._marks.setdefault(mat, ([], [], []))
        for _k in range(n):
            u, v = rng.uniform(u0, u1), low + 0.012 + rng.expovariate(1 / fall)
            if v > self.S.h * 0.55 or not clear(u, v):
                continue
            q, nn = self.S.both(u, v)
            t1 = Vector((0, 0, 1)).cross(nn).normalized()
            t2 = nn.cross(t1)
            r = min(0.011, rng.lognormvariate(math.log(0.0019), 0.55)) * size
            m, tall, a0 = len(V), min(rng.uniform(1.0, 1.9), v / (r * 1.3)), rng.uniform(0, 6)
            for i in range(5):
                a, k = a0 + 2 * math.pi * i / 5, r * rng.uniform(0.7, 1.2)
                V.append(q + t1 * (k * math.cos(a)) + t2 * (k * tall * math.sin(a)) + nn * 0.0009)
                N.append(nn)
            F += [(m, m + 1, m + 2), (m, m + 2, m + 3), (m, m + 3, m + 4)]

    def span(self, a, b, s):
        return tuple(sorted((self.u(a, s), self.u(b, s))))

    def side_lining(self, outer, s, mat, lift=-0.045, step=(0.2, 0.14)):
        panel(self.p, self.S, dense(outer, 0.08), mat, [dense(q, 0.08) for q in self.cuts[s]], step, 0.0, lift=lift, flip=True)

    def end_lining(self, u0, u1, v0, v1, holes, mat, lift=-0.045, step=(0.04, 0.14)):
        """Closes the inside of a nose or a tail, corner pillars included."""
        panel(self.p, self.S, dense([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 0.05), mat, [dense(q, 0.05) for q in holes], step, 0.0, lift=lift, flip=True)


def wider(loop, by=0.002):
    """An opening grown by a hair about its middle: linings are cut a little larger than the skin, so no raw edge shows outside."""
    u = (min(q[0] for q in loop) + max(q[0] for q in loop)) / 2
    v = (min(q[1] for q in loop) + max(q[1] for q in loop)) / 2
    return [(a + math.copysign(by, a - u), b + math.copysign(by, b - v)) for a, b in loop]


def arch_rubber(p, S, u, s, cx, cz, r, z0, mat=RUBBER):
    """The rubber lip of a wheel opening. It follows the same five-degree steps as the panel's cut and laps over its edge."""
    low = z0 + 0.002 - cz
    g = [t for t in range(-20, 201, 5) if r * math.sin(math.radians(t)) > low]
    end = math.degrees(math.asin(low / r))
    if g[0] - end > 1.5:
        g.insert(0, end)
    if 180 - end - g[-1] > 1.5:
        g.append(180 - end)
    rings = []
    for t in g:
        c, d = math.cos(math.radians(t)), math.sin(math.radians(t))
        q, n = S.both(u(cx + r * c, s), cz + r * d - z0)
        radial = Vector((c, 0, d))
        rings.append([q + radial * a + n * b for a, b in ((-0.007, -0.070), (-0.007, 0.006), (-0.001, 0.0115), (0.012, 0.0115), (0.020, 0.005), (0.020, -0.003), (-0.002, -0.003), (-0.002, -0.070))])
    loft(p, rings, mat, smooth=50)


def tread(p, R, rim, width, side, mat=RUBBER, ribs=True):
    """A ribbed bus tyre: round shoulders and two grooves running round it, so its outline is a clean circle."""
    w, h = width / 2, R - rim
    half = [(rim - 0.004, w * 0.72), (rim + h * 0.12, w * 0.88), (rim + h * 0.45, w), (rim + h * 0.74, w * 0.985), (R - 0.012, w * 0.91), (R - 0.002, w * 0.79)]
    if ribs:
        half += [(R - 0.001, w * 0.42), (R - 0.012, w * 0.40), (R - 0.012, w * 0.35), (R - 0.001, w * 0.33)]
    return turn(p, half + [(r, -y) for r, y in reversed(half)], mat, sides=44, side=side)


def wheel(p, at, side, R, width):
    """A steel disc wheel: ten studs, eight hand holes, deep dish and a lorry tyre. Modelled at 0.48 m radius, then scaled."""
    first = len(p.objects)
    k = R / 0.48
    tread(p, 0.48, 0.270, width / k, side)
    rim, y = "vehicle_rim_silver", spline([(0.10, 0.030), (0.150, 0.032), (0.185, 0.050), (0.232, 0.085)])
    out = (0, side, 0)
    dish = [turn(p, [(0.228, 0.074), (0.240, 0.100), (0.256, 0.112), (0.272, 0.120), (0.285, 0.118), (0.287, 0.106), (0.262, 0.100)], rim, sides=44, side=side)]
    dish += disc(p, y, 0.088, 0.234, 8, lambda a: circle(a, 0.194, 0.024 / 0.194, 0.018, 12), rim, side=side, step=0.045)
    face(p, dish, out)
    face(p, [turn(p, [(0, 0.105), (0.055, 0.103), (0.078, 0.092), (0.086, 0.060), (0.092, 0.026)], BLACK, sides=24, side=side),
             turn(p, [(0.284, 0.095), (0.235, 0.000), (0.20, -0.012), (0, -0.012)], BLACK, sides=20, side=side)], out)  # the hub and the drum seen through the holes
    turn(p, [(0.285, -0.112), (0.262, -0.10), (0.262, 0.035)], BLACK, sides=32, side=side)
    nuts = []
    for j in range(10):
        a = 2 * math.pi * j / 10
        for r, y0, y1 in ((0.0150, 0.022, 0.049), (0.0080, 0.045, 0.063)):
            nuts.append(p.cylinder((0.128 * math.cos(a), side * y0, 0.128 * math.sin(a)), (0.128 * math.cos(a), side * y1, 0.128 * math.sin(a)), r, STEEL, sides=6, bevel=0.0))
    for ob in p.objects[first:]:
        ob.data.transform(Matrix.Translation(Vector(at)) @ Matrix.Scale(k, 4))
        for q in ob.data.uv_layers[0].data:
            q.uv *= k


# ------------------------------------------------------------ keeping a mesh affordable
def slim(p, level):
    """Caps the density of small parts. 1: fine bevels get one facet and thin bars fewer sides. 2: for a parked or distant copy."""
    box, tube, cylinder, lathe = p.box, p.tube, p.cylinder, p.lathe
    p.lite = level > 1

    def _box(lo, hi, mat, bevel=0.003, segments=2, **kw):
        return box(lo, hi, mat, bevel=bevel, segments=segments if bevel >= 0.018 and level < 2 else 1, **kw)

    def _tube(points, radius, mat, sides=12, **kw):
        return tube(points, radius, mat, sides=min(sides, 8 if radius < 0.015 or level > 1 else 12), **kw)

    def _cylinder(base, top, radius, mat, sides=24, bevel=0.002, **kw):
        n = min(sides, max(6, int(10 + radius * 160)))
        return cylinder(base, top, radius, mat, sides=n if level < 2 else max(6, n * 2 // 3), bevel=bevel if radius > 0.03 and level < 2 else 0.0, **kw)

    def _lathe(profile, mat, sides=40, **kw):
        r = max(q[0] for q in profile)
        n = min(sides, max(8, int(14 + r * 90)))
        return lathe(profile, mat, sides=sides if sides <= 6 else n if level < 2 else max(8, n * 2 // 3), **kw)
    p.box, p.tube, p.cylinder, p.lathe = _box, _tube, _cylinder, _lathe


def merge(p, table):
    """Folds minor slots into their nearest neighbour, so that one vehicle needs few draw calls."""
    for ob in p.objects:
        me = ob.data
        names = [table.get(m.name, m.name) for m in me.materials]
        kept = list(dict.fromkeys(names))
        index = [kept.index(names[f.material_index]) for f in me.polygons]
        me.materials.clear()
        for n in kept:
            me.materials.append(slot(n))
        me.polygons.foreach_set("material_index", index)


def boxes(p, items, mat, bevel=0.002, segments=1, grain=None, smooth=40):
    """Many small boxes as one mesh: items are (centre, size[, (rx, ry, rz) degrees]). Far quicker than one shell each."""
    bm = bmesh.new()
    for it in items:
        c, size = Vector(it[0]), Vector(it[1])
        r = it[2] if len(it) > 2 else (0, 0, 0)
        m = Matrix.Translation(c) @ Matrix.Rotation(math.radians(r[2]), 4, "Z") @ Matrix.Rotation(math.radians(r[1]), 4, "Y") @ Matrix.Rotation(math.radians(r[0]), 4, "X") @ Matrix.Diagonal((*size, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    return p._add(bm, mat, bevel, segments, smooth, "box", grain, None, 0.0)


def slats(p, x0, x1, y, z0, z1, mat, pitch=0.042, depth=0.030, lean=38, side=1):
    """A louvred shutter filling x0..x1, z0..z1 in the plane y: two stiles, a bottom rail and leaning slats."""
    if getattr(p, "lite", False):
        pitch, depth = pitch * 1.35, depth * 1.3
    n = max(1, int((z1 - z0 - 0.03) / pitch))
    items = [(((x0 + x1) / 2, y, z0 + 0.012), (x1 - x0, 0.022, 0.030))]
    for x in (x0 + 0.012, x1 - 0.012):
        items.append(((x, y, (z0 + z1) / 2), (0.024, 0.024, z1 - z0)))
    for k in range(n):
        z = z0 + 0.036 + (k + 0.5) * (z1 - z0 - 0.036) / n
        items.append((((x0 + x1) / 2, y, z), (x1 - x0 - 0.040, depth, 0.005), (-side * (lean + p.rng.uniform(-3, 3)), 0, 0)))
    return boxes(p, items, mat, 0.0 if getattr(p, "lite", False) else 0.0012, 1, "x")


def fan(p, x, y, z, side):
    """A caged saloon fan on the ceiling corner, a fixture of every old tram and bus in the city."""
    obs = [p.lathe([(0, 0.055), (0.045, 0.050), (0.060, 0.020), (0.055, -0.030), (0, -0.045)], "transit_fan_grey", sides=24)]
    for r, h in ((0.165, 0.0), (0.150, 0.045), (0.150, -0.045), (0.085, 0.066), (0.085, -0.066)):
        obs.append(p.tube([(r * math.cos(a * math.pi / 16), r * math.sin(a * math.pi / 16), h) for a in range(0, 32, 2)], 0.0022, STEEL, sides=6, closed=True))
    for k in range(10):
        a = math.pi * k / 5
        c, s = math.cos(a), math.sin(a)
        obs.append(p.tube([(q * c, q * s, h) for q, h in ((0.04, 0.066), (0.150, 0.045), (0.165, 0), (0.150, -0.045), (0.04, -0.066))], 0.0016, STEEL, sides=4))
    for k in range(4):
        obs.append(p.box((0.035, -0.035, -0.004), (0.145, 0.035, -0.001), "transit_fan_grey", bevel=0.001, rot=(24, 0, 0)))
        place(obs[-1], (0, 0, 0), (0, 0, k * 90 + 20))
    place(obs, (0, 0, -0.13), (side * 38, 0, 0))
    obs.append(p.cylinder((0, 0, -0.10), (0, 0, 0.05), 0.012, "transit_fan_grey", sides=12))
    place(obs, (x, y, z))


def bench_seat(p, x, y, z, w, mat, frame=STEEL, pitch_back=100, foot=lambda x, y: None):
    """A two-place bench facing +X: cushion top 0.45 above z, tubular frame, grab rail along the back."""
    cushion(p, (0.42, w, 0.075), mat, 0.03, 0.012, 0, 0, (x, y, z + 0.365), (0, -3, 0), seg=(3, 6, 1), dent=0.008)
    cushion(p, (0.46, w, 0.060), mat, 0.028, 0.010, 0, 0, (x - 0.20, y, z + 0.64), (0, -pitch_back, 0), seg=(3, 5, 1))
    for sy in (-1, 1):
        yy = y + sy * (w / 2 - 0.035)
        base = foot(x, yy)
        base = z if base is None else base
        p.tube([(x + 0.17, yy, base), (x + 0.16, yy, z + 0.36), (x - 0.18, yy, z + 0.36)], 0.012, frame, sides=8)
        p.tube([(x - 0.20, yy, base), (x - 0.20, yy, z + 0.38), (x - 0.275, yy, z + 0.90)], 0.012, frame, sides=8)
    p.tube([(x - 0.275, y - w / 2 + 0.035, z + 0.90), (x - 0.285, y - w / 2 + 0.06, z + 0.935), (x - 0.285, y + w / 2 - 0.06, z + 0.935), (x - 0.275, y + w / 2 - 0.035, z + 0.90)], 0.013, frame, sides=10)


def compact(p, first=0):
    """Joins the shells made so far into one object. Blender re-evaluates every object for each bevel, so fewer is much faster."""
    obs = p.objects[first:]
    if len(obs) < 2:
        return
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    p.objects[first:] = [bpy.context.view_layer.objects.active]


def repeat(p, index, offset):
    """A copy of one finished object, moved: the second and third bogie."""
    ob = bpy.data.objects.new(p.name, p.objects[index].data.copy())
    ob.data.transform(Matrix.Translation(Vector(offset)))
    bpy.context.scene.collection.objects.link(ob)
    p.objects.append(ob)


def shift(p, first, offset, yaw=0.0):
    m = Matrix.Translation(Vector(offset)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    for ob in p.objects[first:]:
        ob.data.transform(m)


__all__ = ["BLACK", "Body", "GLASS", "LINING", "RUBBER", "STEEL", "arch_rubber", "bench_seat", "borrow", "boxes", "compact", "dents", "face", "fan", "flip_x", "flip_y", "grab", "lamp",
           "merge", "rebuild", "repeat", "rrect", "shift", "slats", "slim", "tread", "wheel", "wider"]
