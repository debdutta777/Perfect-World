"""Street family, part three: things hung on lines, the bicycle, and small props of rain and housework.

Lines have their pivot at the left end and run along +X. Umbrella and broom lean toward +Y on a wall plane at y = +0.20.
Imported by kit_street."""
import math

from mathutils import Matrix, Vector, noise

from kit_street import aim, bamboo, bar, flex, lashing, loft, put, settle
from pwkit import piece


def sag(x, length, depth):
    t = x / length
    return -4 * depth * t * (1 - t)


# ------------------------------------------------------------ lines
@piece("kit.street.bunting_line_300", note="pivot at the left end; the cord drops 11 cm at mid span and returns to z 0 at x 300")
def _(p):
    L, D = 3.0, 0.11
    p.tube([(L * k / 60, 0.0, sag(L * k / 60, L, D)) for k in range(61)], 0.0022, "street_jute", sides=8)
    cloths = ("cloth_red", "cloth_mustard", "cloth_blue")
    for i in range(10):
        xc = 0.15 + i * 0.30
        w, h = 0.205, 0.235
        twist, curl, blow = p.rng.uniform(-0.30, 0.30), p.rng.uniform(-0.022, 0.022), p.rng.uniform(-0.035, 0.035)
        slope = -4 * D * (1 - 2 * xc / L) / L
        z0 = sag(xc, L, D)
        def flag(u, v, xc=xc, twist=twist, curl=curl, blow=blow, slope=slope, z0=z0):
            """A pennant folded over the cord and glued; the fold is the first tenth of v."""
            half = w / 2 * (1.0 if v < 0.10 else 1.0 - 0.955 * (v - 0.10) / 0.90)
            a = (2 * u - 1) * half
            if v < 0.10:
                t = v / 0.10 * math.pi
                y, z = 0.0034 * math.cos(t), 0.0034 * math.sin(t)
                return (xc + a, y, z0 + slope * a + z)
            d = (v - 0.10) / 0.90
            y = -0.0034 + twist * a * d + curl * math.sin(math.pi * d) + blow * d * d + 0.35 * a * a * d * math.copysign(1, curl) * 4
            return (xc + a + 0.02 * twist * d, y, z0 + slope * a * (1 - d) - h * d)
        p.sheet(flag, 10, 18, cloths[i % 3], (w, h + 0.02), thickness=0.0007)
        # The short glued tab at the back of the fold.
        p.sheet(lambda u, v, xc=xc, slope=slope, z0=z0: (xc + (2 * u - 1) * w / 2 * (1 - 0.06 * v), 0.0034 + 0.0015 * v, z0 + slope * (2 * u - 1) * w / 2 - 0.022 * v), 10, 3, cloths[i % 3], (w, 0.02), thickness=0.0007)
    for x in (0.0, L):
        s = 1 if x == 0 else -1
        p.tube([(x + s * (0.03 + 0.022 * math.cos(t)), 0.0, sag(0.03, L, D) * 0.6 + 0.011 * math.sin(t)) for t in [k * math.pi / 8 for k in range(16)]], 0.0022, "street_jute", sides=6, closed=True)
        p.lathe([(0.0, -0.010), (0.006, -0.008), (0.0075, 0.0), (0.006, 0.008), (0.0, 0.010)], "street_jute", sides=12, origin=(x + s * 0.054, 0, sag(0.054, L, D)))


@piece("kit.street.wire_bundle_300", note="pivot at the left end; deepest cable drops 22 cm; ends meet x 0 and x 300 at z 0 for chaining")
def _(p):
    L = 3.0
    lines = [(0.0110, 0.120, 0.0, 0.0), (0.0075, 0.128, 0.014, 1.0), (0.0065, 0.135, -0.013, 2.1), (0.0060, 0.150, 0.004, 3.0), (0.0045, 0.170, -0.020, 4.2), (0.0050, 0.185, 0.020, 5.0), (0.0040, 0.215, 0.008, 0.6)]
    for r, d, off, ph in lines:
        pts = []
        for k in range(73):
            x = L * k / 72
            t = x / L
            gather = 0.45 + 0.55 * abs(math.sin(2 * math.pi * t * 1.5)) if d < 0.16 else 1.0  # pulled together at the ties
            wander = 0.006 * math.sin(5 * math.pi * t + ph) * math.sin(math.pi * t)
            pts.append((x, (off * gather + wander) * min(1.0, 8 * min(t, 1 - t) + 0.35), sag(x, L, d) + 0.010 * math.sin(ph) * math.sin(math.pi * t)))
        p.tube(pts, r, "plastic_black", sides=10)
    # One thin drop cable lashed round the bundle in a long spiral.
    p.tube([(L * k / 300, 0.0205 * math.cos(k * 0.3307), sag(L * k / 300, L, 0.126) + 0.0205 * math.sin(k * 0.3307)) for k in range(301)], 0.0028, "plastic_black", sides=6)
    for t in (0.167, 0.50, 0.833):
        x = L * t
        z = sag(x, L, 0.127)
        slope = -4 * 0.127 * (1 - 2 * t) / L
        ring = [(x + slope * 0.024 * math.sin(a) * -1, 0.0245 * math.cos(a), z + 0.0245 * math.sin(a)) for a in [k * math.pi / 12 for k in range(24)]]
        for dx in (-0.003, 0.0, 0.003):
            p.tube([(q[0] + dx, q[1], q[2]) for q in ring], 0.0022, "plastic_white", sides=6, closed=True)
        p.tube([(x, -0.0245, z), (x + 0.004, -0.038, z - 0.010), (x + 0.010, -0.046, z - 0.034)], 0.0016, "plastic_white", sides=6)
    # A spare loop tied up at a third of the span, and a small in-line joint box.
    x = 1.22
    z = sag(x, L, 0.19)
    loop = [(x + (0.074 + 0.004 * math.sin(a * 0.31)) * math.sin(a), 0.007 * math.sin(a * 0.4), z - 0.088 + (0.088 + 0.005 * math.sin(a * 0.43 + 1)) * math.cos(a)) for a in [k * math.pi / 14 for k in range(127)]]
    p.tube(loop, 0.0040, "plastic_black", sides=8)
    p.tube([(x + 0.004 * math.sin(3 * a), 0.017 * math.cos(a), z - 0.004 + 0.018 * math.sin(a)) for a in [k * math.pi / 10 for k in range(20)]], 0.0026, "plastic_white", sides=6, closed=True)
    xb = 2.10
    zb = sag(xb, L, 0.150)
    tilt = math.degrees(math.atan(4 * 0.150 * (1 - 2 * xb / L) / L))
    p.box((xb - 0.085, -0.034, zb - 0.045), (xb + 0.085, 0.020, zb + 0.020), "plastic_black", bevel=0.012, segments=4, rot=(0, tilt, 0))
    p.box((xb - 0.060, -0.038, zb - 0.030), (xb + 0.060, -0.032, zb + 0.004), "plastic_black", bevel=0.003, rot=(0, tilt, 0))


def draped(p, x0, x1, line, front, back, mat, folds, amp, border=None, seed=0.0, lean=0.0, thick=0.0013, border_w=0.10, nu=64, nv=60):
    """Cloth thrown over the line: down the front, up over the cord, down the back. Folds start at the cord and open downward.
    line(x) is the cord height; border names a second slot for a woven band at both ends of the cloth."""
    total = front + back
    def at(u, s):
        """s runs along the cloth from the front hem (0) over the cord (front) to the back hem (total)."""
        d = s - front
        side = -1 if d < 0 else 1
        depth = abs(d) / max(front, back)
        gather = 1 - 0.10 * depth ** 0.6 - 0.05 * math.sin(math.pi * u)
        x = (x0 + x1) / 2 + (u - 0.5) * (x1 - x0) * gather + lean * depth
        q = u * folds * 2 * math.pi + seed
        wave = math.sin(q + 0.5 * math.sin(q * 0.5)) + 0.45 * math.sin(1.73 * q + 2.0 + 0.6 * depth) + 0.25 * math.sin(3.1 * q + seed * 2)
        ruck = noise.noise(Vector((u * 4 + seed, d * 2.3, seed)))
        open_ = (0.10 + 0.90 * min(1.0, depth * 1.35) ** 0.8)
        y = amp * open_ * wave * 0.62 + 0.016 * ruck * depth + side * (0.004 + 0.030 * min(1.0, depth * 2.2) ** 0.7 + 0.010 * depth)
        r = 0.006
        if abs(d) < r * math.pi / 2:
            a = d / r
            z = line(x) + r * math.cos(a) - 0.002
            y = r * math.sin(a) + amp * 0.10 * wave * 0.62 * abs(math.sin(a))
        else:
            z = line(x) - (abs(d) - r * math.pi / 2) * (1 - 0.012 * wave * depth) - 0.002
        return (x, y, z)
    # Denser rows near the cord so the turn stays round.
    cuts = sorted(set([round(front * k / (nv // 2), 5) for k in range(nv // 2)] + [round(front + 0.0016 * k, 5) for k in range(-9, 10)] + [round(front + back * k / (nv // 2), 5) for k in range(1, nv // 2 + 1)]))
    bands = [(0.0, border_w, border), (border_w, total - border_w, mat), (total - border_w, total, border)] if border else [(0.0, total, mat)]
    for lo, hi, m in bands:
        rows = [lo] + [c for c in cuts if lo + 0.002 < c < hi - 0.002] + [hi]
        loft(p, [[at(k / nu, s) for k in range(nu + 1)] for s in rows], m, closed=False, thick=thick, smooth=85)
    for s in (0.0, total):
        p.tube([at(k / nu, s) for k in range(nu + 1)], 0.0021, border or mat, sides=6)
    return at


def peg(p, x, z, mat, yaw=0.0):
    """A two-legged spring clothes peg gripping the cord from above."""
    made = []
    for s in (-1, 1):
        made.append(p.extrude([(s * 0.0015, -0.036), (s * 0.0075, -0.034), (s * 0.0085, 0.004), (s * 0.0100, 0.030), (s * 0.0060, 0.032), (s * 0.0030, 0.004)], 0.010, mat, plane="yz", at=-0.005, bevel=0.001))
    made.append(p.cylinder((-0.0065, 0, 0.004), (0.0065, 0, 0.004), 0.0038, "steel_bare", sides=12))
    put(made, Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Y"))


@piece("kit.street.laundry_line_200", note="pivot at the left end; cord drops 6 cm; hems reach z -118")
def _(p):
    L, D = 2.0, 0.060
    line = lambda x: sag(max(0.0, min(L, x)), L, D)
    p.tube([(L * k / 48, 0.0, line(L * k / 48)) for k in range(49)], 0.0032, "street_jute", sides=8)
    draped(p, 0.10, 0.80, line, 1.10, 1.00, "cloth_mustard", 4.6, 0.030, border="cloth_red", seed=0.7, lean=0.012, border_w=0.085, nu=64, nv=26)
    draped(p, 1.52, 1.90, line, 0.56, 0.50, "cloth_red", 2.4, 0.016, border="cloth", seed=3.1, border_w=0.045, nu=34, nv=18)
    for x in (0.16, 0.74, 1.56, 1.86):
        peg(p, x, line(x) + 0.006, "wood_pale", p.rng.uniform(-8, 8))
    shirt(p, 1.165, line(1.165))


def shirt(p, cx, z0):
    """A half-sleeved shirt on a wire hanger: body, sleeves, collar, placket, buttons and a pocket, drying in soft folds."""
    hook = [(cx, 0.0, z0 - 0.060)] + [(cx + 0.0, 0.0, z0 - 0.045), (cx + 0.004, 0.0, z0 - 0.030)] + [(cx + 0.020 * math.sin(a), 0.0, z0 - 0.014 + 0.021 * -math.cos(a) * -1) for a in [k * math.pi / 8 for k in range(4, -6, -1)]]
    p.tube(flex(hook, 4), 0.0021, "steel_bare", sides=8)
    zs = z0 - 0.062
    p.tube([(cx, 0, zs), (cx - 0.05, 0, zs - 0.010), (cx - 0.200, 0, zs - 0.075), (cx - 0.205, 0, zs - 0.086), (cx + 0.205, 0, zs - 0.086), (cx + 0.200, 0, zs - 0.075), (cx + 0.05, 0, zs - 0.010)], 0.0021, "steel_bare", sides=8, closed=True)
    n = 72
    rings = []
    for j in range(39):
        t = j / 38                         # 0 at the neck, 1 at the hem
        drop = 0.72 * t
        if t < 0.16:                       # neck opening out over the shoulders
            q = t / 0.16
            half, thick = 0.068 + 0.155 * q ** 0.85, 0.046 - 0.004 * q
            fall = lambda c, q=q: 0.085 * q ** 0.9 * (0.2 + 0.8 * abs(c) ** 1.4)
            base = 0.0
        else:
            q = (t - 0.16) / 0.84
            half, thick = 0.223 + 0.012 * math.sin(math.pi * q) + 0.012 * q, 0.042 + 0.012 * q
            fall = lambda c, q=q: 0.085 * (0.2 + 0.8 * abs(c) ** 1.4) * (1 - q) ** 2
            base = drop - 0.72 * 0.16 + 0.018
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            x = half * math.copysign(abs(c) ** 0.86, c)
            fold = min(1.0, max(0.0, (t - 0.10) * 1.5))
            wave = 0.017 * fold * (math.sin(4.2 * math.pi * x / 0.24 + 0.8 + 1.1 * t) + 0.55 * math.sin(7.3 * math.pi * x / 0.24 + (0 if s < 0 else 1.4)))
            wave += 0.012 * fold * noise.noise(Vector((x * 9, t * 5, 2.0)))
            y = thick * math.copysign(abs(s) ** 0.62, s) + wave
            z = zs - 0.004 - base - fall(c) - (0.030 * math.cos(math.pi * abs(c)) * 0.5 + 0.015) * max(0.0, t - 0.9) * 10 * 0.5
            ring.append((cx + x, y, z))
        rings.append(ring)
    loft(p, rings, "cloth_blue", thick=0.0014, smooth=80)
    p.tube(rings[-1], 0.0022, "cloth_blue", sides=6, closed=True)
    # Sleeves: flattened tubes hanging from the shoulder.
    for s in (-1, 1):
        rs = []
        a0, a1 = Vector((cx + s * 0.196, 0.0, zs - 0.178)), Vector((cx + s * 0.288, 0.006, zs - 0.296))
        for j in range(17):
            t = j / 16
            mid = a0.lerp(a1, t) + Vector((s * 0.012 * math.sin(math.pi * t), 0, 0.004 * math.sin(math.pi * t)))
            wide, thin = 0.093 - 0.006 * t, 0.026 + 0.015 * min(1.0, 4 * t) - 0.014 * t
            turn = math.radians(92 - 50 * t ** 0.8)       # the ring turns from the upright armhole to the slanting cuff
            across = Vector((s * math.cos(turn), 0, math.sin(turn)))
            ring = []
            for i in range(40):
                a = 2 * math.pi * i / 40
                c_, s_ = math.cos(a), math.sin(a)
                ripple = 0.010 * t * math.sin(9 * c_ + 1.3 + s + 2 * t) + 0.004 * math.sin(16 * c_ + 5 * t)
                ring.append(tuple(mid + across * (wide * c_) + Vector((0, 1, 0)) * (thin * math.copysign(abs(s_) ** 0.75, s_) + ripple * (1 - abs(c_) ** 4))))
            rs.append(ring)
        loft(p, rs, "cloth_blue", thick=0.0014, smooth=80)
        p.tube(rs[-1], 0.0024, "cloth_blue", sides=6, closed=True)
        p.tube(rs[-3], 0.0011, "cloth_blue", sides=6, closed=True)
        p.tube(rs[3], 0.0016, "cloth_blue", sides=6, closed=True)
    # Collar: a stand and a turned-down leaf, open at the front.
    def leaf(u, v):
        a = math.radians(-90 + 22 + (360 - 44) * u)
        flare = 0.018 * v + (0.012 * v if u < 0.06 or u > 0.94 else 0)
        point = 0.020 * v * max(0.0, 1 - min(u, 1 - u) * 7)
        return (cx + (0.070 + flare) * math.cos(a), (0.049 + flare) * math.sin(a), zs + 0.022 - 0.034 * v - point - 0.016 * max(0, -math.sin(a)))
    p.sheet(leaf, 40, 6, "cloth_blue", (0.40, 0.045), thickness=0.0022)
    p.sheet(lambda u, v: (leaf(u, 0.0)[0] * 1.0, leaf(u, 0)[1], leaf(u, 0.0)[2] - 0.036 * v), 40, 3, "cloth_blue", (0.40, 0.035), thickness=0.0016)
    # Placket follows the front surface; buttons sit on it.
    front = [min((q for q in ring if q[1] < 0.02), key=lambda q: abs(q[0] - cx) + (10 if q[1] > sum(k[1] for k in ring) / n else 0)) for ring in rings[4:]]
    strip = [[(cx - 0.015 + 0.030 * k / 3, y - 0.0028 - 0.0008 * (k in (1, 2)), z) for k in range(4)] for _x, y, z in front]
    loft(p, strip, "cloth_blue", closed=False, thick=0.0016, smooth=70)
    for k in (2, 8, 14, 20, 26, 31):
        _x, y, z = front[k]
        p.cylinder((cx, y - 0.0035, z), (cx, y - 0.0060, z), 0.0052, "plastic_white", sides=16, bevel=0.0008)


# ------------------------------------------------------------ bicycle
def ring_y(p, centre, profile, mat, sides=72, smooth=60):
    return put(p.lathe(profile, mat, sides=sides, smooth=smooth), Matrix.Translation(Vector(centre)) @ Matrix.Rotation(math.radians(90), 4, "X"))


def bike_wheel(p, x, rear):
    c, R = (x, 0.0, 0.352), 0.352
    tr = 0.0185
    p_t = [(R - tr + tr * math.cos(a), tr * math.sin(a)) for a in [k * math.pi / 9 for k in range(-9, 10)]]
    ring_y(p, c, p_t, "rubber", sides=88)
    for s in (-1, 0, 1):  # tread ribs
        rr = R - tr + tr * math.cos(0.42 * s) - 0.0004
        ring_y(p, c, [(rr, tr * math.sin(0.42 * s) - 0.0022), (rr + 0.0016, tr * math.sin(0.42 * s)), (rr, tr * math.sin(0.42 * s) + 0.0022)], "rubber", sides=88)
    ri = R - 2 * tr
    ring_y(p, c, [(ri + 0.010, -0.0150), (ri + 0.002, -0.0160), (ri - 0.006, -0.0110), (ri - 0.010, 0.0), (ri - 0.006, 0.0110), (ri + 0.002, 0.0160), (ri + 0.010, 0.0150)], "steel_bare", sides=88)
    fl = 0.030
    ring_y(p, c, [(0.0, -0.048), (0.008, -0.048), (0.008, -fl - 0.004), (0.024, -fl - 0.002), (0.024, -fl + 0.002), (0.013, -fl + 0.006), (0.011, 0.0), (0.013, fl - 0.006), (0.024, fl - 0.002), (0.024, fl + 0.002), (0.008, fl + 0.004), (0.008, 0.048), (0.0, 0.048)], "steel_bare", sides=28)
    count = 36
    for k in range(count):
        a = 2 * math.pi * k / count
        side = -1 if k % 2 else 1
        lead = 1.12 * (1 if (k // 2) % 2 else -1)
        q0 = (c[0] + 0.021 * math.cos(a + lead), side * fl, c[2] + 0.021 * math.sin(a + lead))
        q1 = (c[0] + (ri - 0.006) * math.cos(a), side * 0.002, c[2] + (ri - 0.006) * math.sin(a))
        p.cylinder(q0, q1, 0.00115, "steel_bare", sides=6, bevel=0.0)
        d = (Vector(q0) - Vector(q1)).normalized() * 0.013
        p.cylinder(q1, tuple(Vector(q1) + d), 0.0020, "brass", sides=6, bevel=0.0)
        if k % 12 == 11:
            settle(p)
    # Mudguard with rolled edges, stays and a flap.
    a0, a1 = (-0.10, 0.76) if not rear else (0.06, 1.13)
    rings = []
    for k in range(45):
        a = math.pi * (a0 + (a1 - a0) * k / 44)
        a = a if rear else a + 0.0
        ux, uz = math.cos(a), math.sin(a)
        ring = []
        for j in range(11):
            b = -1 + 2 * j / 10
            r = R + 0.024 - 0.012 * b * b - (0.003 if abs(b) == 1 else 0)
            ring.append((c[0] + r * ux * 1.0, 0.029 * b, c[2] + r * uz))
        rings.append(ring)
    loft(p, rings, "steel_black", closed=False, thick=0.0014, smooth=70)
    for ang in ((0.30, 0.92) if rear else (0.02, 0.55)):
        a = math.pi * ang if not rear else math.pi * (0.25 + 0.75 * ang)
        for s in (-1, 1):
            q = (c[0] + (R + 0.010) * math.cos(a), s * 0.029, c[2] + (R + 0.010) * math.sin(a))
            p.tube([(c[0], s * 0.055, c[2]), q], 0.0025, "steel_bare", sides=6)
    a = math.pi * (a1 if rear else a0)
    ux, uz = math.cos(a), math.sin(a)
    tx, tz = (-uz, ux) if rear else (uz, -ux)
    p.sheet(lambda u, v: (c[0] + (R + 0.018) * ux + tx * 0.075 * v, (u - 0.5) * (0.052 + 0.012 * v), c[2] + (R + 0.018) * uz + tz * 0.075 * v), 4, 4, "rubber", (0.06, 0.07), thickness=0.003)


@piece("kit.street.bicycle", note="faces +X; 180 x 60 x 105; stands upright on its rear stand; seat top 93")
def _(p):
    """A black roadster with rod brakes, full chain case, spring saddle, carrier and double stand. No maker's marks."""
    rear, front = Vector((-0.535, 0, 0.352)), Vector((0.537, 0, 0.352))
    bb = Vector((-0.085, 0, 0.285))
    seat_top, seat_lug = Vector((-0.262, 0, 0.800)), Vector((-0.243, 0, 0.745))
    head_t, head_b = Vector((0.335, 0, 0.835)), Vector((0.385, 0, 0.675))
    paint = "steel_black"
    bike_wheel(p, rear.x, True)
    bike_wheel(p, front.x, False)
    # Frame: main triangle, lugs, stays.
    p.cylinder(bb, seat_top, 0.0145, paint, sides=20)
    p.cylinder(head_b - (head_t - head_b) * 0.10, head_t + (head_t - head_b) * 0.10, 0.0185, paint, sides=24)
    p.cylinder(seat_lug, head_t - (head_t - head_b) * 0.12, 0.0135, paint, sides=20)
    p.cylinder(bb, head_b + (head_t - head_b) * 0.14, 0.0148, paint, sides=20)
    for a, b, r in ((seat_lug, head_t - (head_t - head_b) * 0.12, 0.0165), (head_t - (head_t - head_b) * 0.12, seat_lug, 0.0165), (bb, seat_top, 0.018), (bb, head_b + (head_t - head_b) * 0.14, 0.018), (head_b + (head_t - head_b) * 0.14, bb, 0.018)):
        d = (b - a).normalized()
        p.cylinder(a, a + d * 0.055, r, paint, radius_top=r - 0.0022, sides=20)
    p.cylinder(bb + Vector((0, -0.036, 0)), bb + Vector((0, 0.036, 0)), 0.023, paint, sides=28)
    for t in (-0.10, 1.10):
        q = head_b.lerp(head_t, t)
        d = (head_t - head_b).normalized() * 0.008
        p.cylinder(q - d, q + d, 0.0225, "steel_bare", sides=28)
    for s in (-1, 1):
        p.tube([tuple(bb + Vector((-0.02, s * 0.022, 0))), (-0.20, s * 0.045, 0.300), tuple(rear + Vector((0.02, s * 0.056, -0.004)))], 0.0085, paint, sides=12)
        p.tube([tuple(seat_lug + Vector((0, s * 0.018, -0.01))), (-0.34, s * 0.045, 0.62), tuple(rear + Vector((0.01, s * 0.056, 0.012)))], 0.0070, paint, sides=12)
        p.extrude([(rear.x - 0.022, 0.335), (rear.x + 0.045, 0.340), (rear.x + 0.040, 0.362), (rear.x + 0.010, 0.385), (rear.x - 0.018, 0.372)], 0.005, paint, at=s * 0.056 - 0.0025, bevel=0.001)
        ax = [(front.x - 0.004 + 0.0, s * 0.052, front.z)]
        fork = flex([(0.402, s * 0.036, 0.628), (0.440, s * 0.048, 0.500), (0.486, s * 0.052, 0.400), tuple(ax[0])], 5)
        p.tube(fork, 0.0095, paint, sides=12)
        for w in (rear, front):
            y = 0.062 if w is rear else 0.055
            p.cylinder(w + Vector((0, s * y, 0)), w + Vector((0, s * (y + 0.008), 0)), 0.0095, "steel_bare", sides=6)
            p.cylinder(w + Vector((0, s * 0.045, 0)), w + Vector((0, s * (y + 0.013), 0)), 0.0045, "steel_bare", sides=10)
    p.box((0.384, -0.047, 0.628), (0.418, 0.047, 0.656), paint, bevel=0.009, segments=3, rot=(0, 17, 0))
    settle(p)
    # Stem, bars and rod brakes.
    top = head_b.lerp(head_t, 1.10)
    crown = head_b.lerp(head_t, 2.02)
    p.cylinder(top, crown, 0.0115, "steel_bare", sides=20)
    p.cylinder(crown + Vector((0, 0, -0.012)), crown + Vector((0, 0, 0.012)), 0.0155, "steel_bare", sides=20)
    clamp = crown + Vector((0.038, 0, 0.004))
    p.cylinder(crown, clamp, 0.0110, "steel_bare", sides=16)
    p.cylinder(clamp + Vector((0, -0.026, 0)), clamp + Vector((0, 0.026, 0)), 0.0165, "steel_bare", sides=20)
    for s in (-1, 1):
        q = [tuple(clamp), (clamp.x + 0.006, s * 0.09, clamp.z + 0.002), (clamp.x - 0.002, s * 0.19, clamp.z + 0.014), (clamp.x - 0.045, s * 0.262, clamp.z + 0.018), (clamp.x - 0.115, s * 0.278, clamp.z + 0.010), (clamp.x - 0.205, s * 0.272, clamp.z - 0.002)]
        path = flex(q, 6)
        p.tube(path, 0.0110, "steel_bare", sides=14)
        g0, g1 = Vector(q[4]), Vector(q[5])
        d = (g1 - g0).normalized()
        p.cylinder(g0 + d * 0.0, g1 + d * 0.006, 0.0152, "rubber", sides=18)
        for k in range(7):
            m = g0 + d * (0.012 + k * 0.0125)
            p.cylinder(m, m + d * 0.005, 0.0163, "rubber", sides=18)
        low = Vector((0, 0, -0.034))
        lever = flex([tuple(clamp + Vector((-0.012, s * 0.055, -0.020))), (q[2][0] - 0.004, q[2][1], q[2][2] - 0.024), (q[3][0], q[3][1] - s * 0.006, q[3][2] - 0.030), tuple(g0 + low), tuple(g0.lerp(g1, 0.85) + low)], 6)
        p.tube(lever, 0.0042, "steel_bare", sides=10)
        p.tube([(q[2][0], q[2][1], q[2][2]), (q[2][0] - 0.004, q[2][1], q[2][2] - 0.026)], 0.0045, "steel_bare", sides=8)
    p.tube([tuple(clamp + Vector((-0.012, -0.055, -0.020))), tuple(clamp + Vector((-0.012, 0.055, -0.020)))], 0.0045, "steel_bare", sides=8)
    # Front brake: a rod down to a stirrup that straddles the guard and carries two blocks under the rim.
    p.tube(flex([tuple(clamp + Vector((-0.010, 0.022, -0.020))), (0.425, 0.012, 0.830), (0.466, 0.0, 0.772), (0.468, 0.0, 0.750)], 5), 0.0030, "steel_bare", sides=8)
    p.tube(flex([(0.464, 0.028, 0.640), (0.467, 0.034, 0.715), (0.468, 0.022, 0.752), (0.468, -0.022, 0.752), (0.467, -0.034, 0.715), (0.464, -0.028, 0.640)], 5), 0.0036, "steel_bare", sides=8)
    for s in (-1, 1):
        p.tube(flex([(-0.262, s * 0.026, 0.496), (-0.232, s * 0.036, 0.400), (-0.170, s * 0.032, 0.318), (-0.110, s * 0.024, 0.300)], 5), 0.0034, "steel_bare", sides=8)
    p.tube([tuple(clamp + Vector((-0.010, -0.022, -0.020))), (0.372, -0.030, 0.770), (0.352, -0.026, 0.720), (-0.030, -0.030, 0.330)], 0.0030, "steel_bare", sides=8)
    for s in (-1, 1):
        for w, a in ((front, 104), (rear, 28)):
            r = 0.300
            c = (w.x + r * math.cos(math.radians(a)), s * 0.026, w.z + r * math.sin(math.radians(a)))
            p.box((c[0] - 0.024, c[1] - 0.006, c[2] - 0.007), (c[0] + 0.024, c[1] + 0.006, c[2] + 0.007), "rubber", bevel=0.002, rot=(0, 90 - a, 0))
    settle(p)
    # Bell and head lamp.
    bell = (clamp.x - 0.004, 0.095, clamp.z + 0.010)
    p.lathe([(0.0, 0.0), (0.025, 0.002), (0.0265, 0.006), (0.024, 0.017), (0.014, 0.0245), (0.0, 0.0265)], "steel_bare", sides=32, origin=bell, smooth=80)
    p.lathe([(0.0, 0.0), (0.004, 0.0), (0.004, 0.003), (0.0, 0.004)], "brass", sides=12, origin=(bell[0], bell[1], bell[2] + 0.026))
    lamp = Vector((0.452, 0.0, 0.862))
    ob = p.lathe([(0.0, -0.062), (0.018, -0.056), (0.030, -0.036), (0.036, -0.010), (0.038, 0.0), (0.0385, 0.005), (0.035, 0.007), (0.034, 0.004), (0.0, 0.003)], "steel_bare", sides=36, smooth=60)
    put(ob, Matrix.Translation(lamp) @ Matrix.Rotation(math.radians(94), 4, "Y"))
    ob = p.lathe([(0.0, 0.010), (0.020, 0.0085), (0.034, 0.0045), (0.034, 0.0025), (0.0, 0.0025)], "glass_window", sides=36, smooth=80)
    put(ob, Matrix.Translation(lamp) @ Matrix.Rotation(math.radians(94), 4, "Y"))
    p.tube([tuple(head_t + Vector((0.014, 0, 0.004))), (0.385, 0, 0.838), (0.418, 0, 0.836)], 0.0055, paint, sides=10)
    settle(p)
    # Chain case on the right-hand side (-Y), cranks and pedals.
    y0 = -0.064
    case = []
    for k in range(33):
        a = math.radians(-100 + 200 * k / 32)
        case.append((bb.x + 0.105 * math.cos(a), bb.z + 0.105 * math.sin(a)))
    for k in range(21):
        a = math.radians(96 + 168 * k / 20)
        case.append((rear.x + 0.052 * math.cos(a), rear.z + 0.052 * math.sin(a)))
    p.extrude(case, 0.030, paint, at=y0 - 0.015, bevel=0.007, smooth=50)
    ring_y(p, (bb.x, y0 - 0.0155, bb.z), [(0.072, 0.0), (0.078, 0.0025), (0.084, 0.0)], paint, sides=48)
    for s in (-1, 1):
        off = s * (0.088 if s < 0 else 0.052)
        d = Vector((math.cos(math.radians(-28)), 0, math.sin(math.radians(-28)))) * (0.168 if s < 0 else -0.168)
        a, b = bb + Vector((0, off, 0)), bb + Vector((0, off + s * 0.010, 0)) + d
        bar(p, a, b, 0.017, 0.011, "steel_bare", bevel=0.004)
        p.cylinder(bb + Vector((0, s * 0.03, 0)), bb + Vector((0, off + s * 0.010, 0)), 0.0125, "steel_bare", sides=20)
        p.cylinder(b, b + Vector((0, s * 0.092, 0)), 0.0045, "steel_bare", sides=12)
        for x in (-0.024, 0.024):
            p.box((b.x + x - 0.011, min(b.y + s * 0.014, b.y + s * 0.088), b.z - 0.0115), (b.x + x + 0.011, max(b.y + s * 0.014, b.y + s * 0.088), b.z + 0.0115), "rubber", bevel=0.004, segments=3)
        for y in (0.013, 0.089):
            p.box((b.x - 0.034, b.y + s * y - 0.0015, b.z - 0.007), (b.x + 0.034, b.y + s * y + 0.0015, b.z + 0.007), "steel_bare", bevel=0.001)
    settle(p)
    # Saddle on coil springs.
    rings = []
    for k in range(25):
        t = k / 24
        x = -0.385 + 0.275 * t
        half = 0.100 * (1 - t) ** 0.55 * (0.62 + 0.38 * (1 - t)) + 0.021 * min(1.0, t * 4) if t > 0.02 else 0.080
        half *= min(1.0, 0.62 + t * 7)
        z = 0.915 - 0.020 * math.sin(math.pi * min(1, t * 1.25)) + 0.010 * t
        ring = []
        for j in range(17):
            b = -1 + 2 * j / 16
            ring.append((x, half * math.sin(b * math.pi / 2), z + 0.012 * math.cos(b * math.pi / 2) - 0.052 * abs(b) ** 5 * (1 - 0.35 * t)))
        rings.append(ring)
    loft(p, rings, "street_leather", closed=False, thick=0.0045, smooth=75)
    for b in range(3):
        p.lathe([(0.0, 0.0), (0.0055, 0.0), (0.004, 0.0018), (0.0, 0.0022)], "brass", sides=12, origin=(-0.378 + 0.002 * b, -0.045 + 0.045 * b, 0.9285))
    p.cylinder(seat_top - Vector((-0.004, 0, 0.012)), (-0.284, 0, 0.872), 0.0125, "steel_bare", sides=20)
    p.cylinder((-0.284, -0.028, 0.868), (-0.284, 0.028, 0.868), 0.0135, "steel_bare", sides=16)
    for s in (-1, 1):
        p.tube([(-0.130, s * 0.010, 0.888), (-0.200, s * 0.020, 0.868), (-0.284, s * 0.024, 0.866), (-0.350, s * 0.045, 0.866)], 0.0035, "steel_bare", sides=8)
        p.tube([(-0.352 + 0.0125 * math.cos(k * 0.7), s * 0.050 + 0.0125 * math.sin(k * 0.7), 0.864 + 0.050 * k / 48) for k in range(49)], 0.0022, "steel_bare", sides=6)
    settle(p)
    # Carrier with a sprung clip.
    z = 0.768
    for s in (-1, 1):
        p.tube([(-0.280, s * 0.024, 0.700), (-0.352, s * 0.060, z), (-0.720, s * 0.066, z), (-0.755, s * 0.040, z), (-0.760, 0.0, z)], 0.0055, "steel_bare", sides=10)
        for x in (-0.50, -0.70):
            p.tube([(x, s * 0.066, z), (rear.x - 0.006, s * 0.066, rear.z + 0.005)], 0.0050, "steel_bare", sides=10)
        p.tube([(-0.39, s * 0.030, z + 0.016), (-0.70, s * 0.034, z + 0.013)], 0.0042, "steel_bare", sides=8)
    for x in (-0.36, -0.44, -0.53, -0.62, -0.71):
        p.tube([(x, -0.064, z), (x, 0.064, z)], 0.0045, "steel_bare", sides=8)
    for x in (-0.40, -0.55, -0.70):
        p.tube([(x, -0.034, z + 0.014), (x, 0.034, z + 0.014)], 0.0040, "steel_bare", sides=8)
    p.tube([(-0.385 + 0.0075 * math.cos(k * 0.8), -0.030 + 0.060 * k / 60, z + 0.006 + 0.0075 * math.sin(k * 0.8)) for k in range(61)], 0.0016, "steel_bare", sides=6)
    settle(p)
    # Tail reflector and a pale patch on the guard.
    a = math.radians(163)
    q = (rear.x + 0.378 * math.cos(a), 0, rear.z + 0.378 * math.sin(a))
    ob = p.lathe([(0.0, 0.0), (0.024, 0.0), (0.024, 0.006), (0.021, 0.009), (0.0, 0.011)], "street_reflector_red", sides=28)
    put(ob, Matrix.Translation(q) @ Matrix.Rotation(math.radians(-80), 4, "Y"))
    # Rear stand, ring lock.
    for s in (-1, 1):
        p.tube([(rear.x, s * 0.066, rear.z - 0.008), (rear.x - 0.030, s * 0.078, 0.20), (rear.x - 0.052, s * 0.108, 0.010)], 0.0075, "steel_bare", sides=10)
        p.tube([(rear.x - 0.052, s * 0.108, 0.0085), (rear.x + 0.016, s * 0.120, 0.0085)], 0.0085, "steel_bare", sides=10)
    p.tube([(rear.x - 0.030, -0.078, 0.200), (rear.x - 0.036, -0.079, 0.160), (rear.x - 0.036, 0.079, 0.160), (rear.x - 0.030, 0.078, 0.200)], 0.0055, "steel_bare", sides=8)


# ------------------------------------------------------------ rain and housework
@piece("kit.street.umbrella_folded", note="leans toward +Y; the handle touches a wall plane at y +20")
def _(p):
    """A long black umbrella, furled loosely with its strap undone, crook handle of bent wood."""
    made = [p.cylinder((0, 0, 0.0), (0, 0, 0.055), 0.0035, "steel_bare", radius_top=0.0055, sides=14), p.cylinder((0, 0, 0.05), (0, 0, 0.80), 0.0050, "steel_bare", sides=14)]
    # The canopy's eight folded gores, gathered loosely: a star section that swells near the open edge.
    n, rings = 96, []
    for j in range(37):
        t = j / 36
        z = 0.052 + 0.545 * t
        core = 0.0075 + 0.012 * t ** 0.8
        fin = (0.006 + 0.034 * math.sin(math.pi * min(1.0, t * 0.62)) ** 1.1) * (1.0 if t < 0.93 else 1 + (t - 0.93) * 2.0)
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            gore = (a * 8 / (2 * math.pi)) % 1.0
            swirl = 0.85 * t + 0.10 * math.sin(3 * a)
            uneven = 1 + 0.30 * math.sin(2.1 * a + 1.0) + 0.15 * math.sin(5 * a)
            r = core + fin * uneven * (1 - abs(2 * gore - 1)) ** 1.5
            ring.append((r * math.cos(a + swirl + 0.55 * (r - core) / 0.03), r * math.sin(a + swirl + 0.55 * (r - core) / 0.03), z + 0.018 * (1 - abs(2 * gore - 1)) * t - 0.010 * t))
        rings.append(ring)
    made.append(loft(p, rings, "street_cloth_black", thick=0.0009, smooth=65))
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.85 + 0.35
        made.append(p.tube([(0.012 * math.cos(a), 0.012 * math.sin(a), 0.60), (0.017 * math.cos(a), 0.017 * math.sin(a), 0.632)], 0.0016, "steel_bare", sides=6))
        made.append(p.lathe([(0.0, 0.0), (0.0028, 0.001), (0.0028, 0.006), (0.0, 0.007)], "steel_bare", sides=10, origin=(0.017 * math.cos(a), 0.017 * math.sin(a), 0.630)))
    made.append(p.lathe([(0.005, 0.640), (0.011, 0.642), (0.011, 0.668), (0.0075, 0.672), (0.0075, 0.700), (0.005, 0.702)], "steel_bare", sides=20))
    made.append(p.lathe([(0.016, 0.300), (0.0265, 0.303), (0.0285, 0.312), (0.0265, 0.321), (0.016, 0.324)], "street_cloth_black", sides=28))
    crook = [(0, 0, 0.78), (0, 0, 0.83), (0, 0, 0.862)] + [(0.0, 0.036 - 0.036 * math.cos(a), 0.866 + 0.036 * math.sin(a)) for a in [k * math.pi / 12 for k in range(1, 13)]] + [(0.0, 0.0725, 0.845)]
    made.append(p.tube(crook, 0.0095, "teak", sides=16))
    made.append(p.lathe([(0.009, 0.775), (0.0112, 0.777), (0.0112, 0.795), (0.009, 0.797)], "brass", sides=24))
    lean = math.degrees(math.asin((0.200 - 0.0095 - 0.0725) / 0.862))
    put(made, Matrix.Translation((0, 0, 0.003)) @ Matrix.Rotation(math.radians(-lean), 4, "X"))


@piece("kit.street.slippers_pair")
def _(p):
    """Rubber-strap sandals, left as they were stepped out of. 25 cm soles."""
    def one(side):
        made = []
        outline = []
        for k in range(48):  # a foot-shaped sole, longer at the big toe
            a = 2 * math.pi * k / 48
            y = -0.1275 * math.cos(a)                       # heel at +y, toes at -y
            t = (0.1275 - y) / 0.255
            half = 0.034 + 0.0135 * math.sin(math.pi * min(1.0, t * 0.86)) - 0.0065 * math.exp(-((t - 0.42) / 0.13) ** 2)
            bend = 0.010 * math.sin(math.pi * t) * side * -0.6 + 0.006 * side * max(0, t - 0.75) * 4 * -1
            x = half * math.copysign(abs(math.sin(a)) ** 0.62, math.sin(a)) + bend
            outline.append((x, y))
        for z0, z1, mat, grow in ((0.0, 0.0075, "street_plastic_blue", 1.0), (0.0073, 0.0185, "plastic_white", 0.993)):
            ob = p.extrude([(x * grow, y * grow) for x, y in outline], z1 - z0, mat, plane="xy", at=z0, bevel=0.0014)
            made.append(ob)
        for r in range(9):
            y = -0.095 + r * 0.024
            made.append(p.box((-0.026, y - 0.0012, 0.0178), (0.026, y + 0.0012, 0.0192), "plastic_white", bevel=0.0005, segments=1))
        toe = Vector((0.011 * side * -1, -0.076, 0.018))
        for s in (-1, 1):
            end = Vector((s * 0.0395, 0.022, 0.016))
            rings = []
            for k in range(17):
                t = k / 16
                q = toe.lerp(end, t) + Vector((s * 0.010 * math.sin(math.pi * t), 0, 0.012 + 0.032 * math.sin(math.pi * min(1.0, 0.24 + t * 0.76)) - 0.012 * t))
                if k == 16:
                    q = end
                wide, thin = 0.0048 + 0.0036 * math.sin(math.pi * t), 0.0021
                ahead = (end - toe).normalized()
                flat = Vector((0.55 * s, 0.25, -0.65 * (0.4 + t))).normalized()
                norm = flat.cross(ahead).normalized()
                rings.append([tuple(q + flat * (wide * math.cos(a)) + norm * (thin * math.sin(a))) for a in [j * math.pi / 6 for j in range(12)]])
            made.append(loft(p, rings, "street_plastic_blue", caps=(True, True), smooth=70))
            made.append(p.lathe([(0.0, 0.0155), (0.0085, 0.0165), (0.0070, 0.0205), (0.0045, 0.0225), (0.0, 0.0230)], "street_plastic_blue", sides=16, origin=(end.x, end.y, 0.001)))
        made.append(p.tube([tuple(toe + Vector((0, -0.001, -0.002))), tuple(toe + Vector((0, 0.000, 0.012))), tuple(toe + Vector((0, 0.003, 0.028)))], 0.0036, "street_plastic_blue", sides=10))
        made.append(p.lathe([(0.0, 0.0170), (0.0075, 0.0180), (0.006, 0.0205), (0.0, 0.0215)], "street_plastic_blue", sides=16, origin=(toe.x, toe.y, 0.001)))
        return made
    put(one(-1), Matrix.Translation((-0.062, 0.010, 0)) @ Matrix.Rotation(math.radians(6), 4, "Z"))
    put(one(1), Matrix.Translation((0.064, -0.022, 0)) @ Matrix.Rotation(math.radians(-15), 4, "Z"))


@piece("kit.street.broom", note="leans toward +Y; the handle touches a wall plane at y +20")
def _(p):
    """A yard broom of coconut-leaf ribs bound to a bamboo handle, bristles down."""
    bamboo(p, (0, 0, 0.42), (0, 0, 1.22), 0.0125, bend=0.006)
    for k in range(230):
        a, r = p.rng.uniform(0, 6.283), math.sqrt(p.rng.random())
        r0, r1 = 0.024 * r, (0.062 + 0.012 * p.rng.random()) * r
        c, s = math.cos(a), math.sin(a) * 0.62
        end = p.rng.uniform(0.0, 0.055) + 0.030 * r * r
        q0, q1 = (r0 * c, r0 * s, 0.56 + p.rng.uniform(-0.03, 0.02)), (r1 * c + p.rng.uniform(-0.008, 0.008), r1 * s + p.rng.uniform(-0.006, 0.006), end)
        mid = tuple((u + v) / 2 - w for u, v, w in zip(q0, q1, (0.010 * c * r, 0.008 * s * r, 0)))
        p.tube([q0, mid, q1], p.rng.uniform(0.0011, 0.0018), "street_straw", sides=4)
        if k % 25 == 24:
            settle(p)
    for z, r, turns in ((0.515, 0.0285, 8), (0.455, 0.0305, 6), (0.375, 0.034, 5)):
        wrap = lashing(p, (0, 0, z), (0, 0, 1), r, turns=turns, rope=0.0024, mat="cloth_red" if z == 0.455 else "street_jute")
        put(wrap, Matrix.Diagonal((1, 0.72, 1, 1)))
    p.tube([(0.012 * math.cos(a), 0.012 * math.sin(a) + 0.014, 1.205 + 0.028 * math.sin(a * 0.5)) for a in [k * math.pi / 8 for k in range(16)]], 0.0018, "street_jute", sides=6, closed=True)
    lean = math.degrees(math.asin((0.200 - 0.014) / 1.215))
    put(p.objects, Matrix.Translation((0, 0, 0.012)) @ Matrix.Rotation(math.radians(-lean), 4, "X"))


@piece("kit.street.bucket_plastic", note="30 across, 30 high to the rim; the mug hangs inside on the rim")
def _(p):
    """A ribbed plastic bucket with a wire bail, and a small mug hooked over its rim."""
    m = "street_plastic_blue"
    outer = [(0.0, 0.006), (0.090, 0.006), (0.094, 0.0), (0.103, 0.0), (0.107, 0.004), (0.109, 0.020), (0.1235, 0.170), (0.1265, 0.173), (0.1275, 0.182), (0.1255, 0.186), (0.1290, 0.225), (0.1320, 0.228), (0.1330, 0.237), (0.1310, 0.241), (0.1350, 0.282), (0.1440, 0.284), (0.1485, 0.288), (0.1490, 0.294), (0.1460, 0.299), (0.1400, 0.300), (0.1345, 0.297)]
    inner = [(0.1320, 0.285), (0.1200, 0.170), (0.1055, 0.022), (0.100, 0.011), (0.0, 0.010)]
    p.lathe(outer + inner, m, sides=72, smooth=42)
    for s in (-1, 1):
        p.box((s * 0.143 - 0.010, -0.017, 0.248), (s * 0.143 + 0.010, 0.017, 0.290), m, bevel=0.005, segments=3)
        p.cylinder((s * 0.140, 0, 0.268), (s * 0.158, 0, 0.268), 0.0055, "steel_bare", sides=14)
    lay = math.radians(16)  # the bail has fallen back onto the rim
    bail = [(0.154 * math.cos(a), 0.158 * math.sin(a) * math.cos(lay), 0.268 + 0.158 * math.sin(a) * math.sin(lay)) for a in [k * math.pi / 32 for k in range(33)]]
    p.tube(bail, 0.0024, "steel_bare", sides=10)
    grip = [q for q in bail if abs(q[0]) < 0.048]
    p.tube(grip, 0.0082, "plastic_white", sides=16)
    # Mug: handle hooked over the rim at the front right, body hanging inside.
    r, h = 0.046, 0.098
    mug = [p.lathe([(0.0, 0.003), (r * 0.80, 0.0), (r * 0.86, 0.003), (r, h - 0.006), (r * 1.05, h - 0.004), (r * 1.05, h), (r * 0.97, h), (r * 0.83, 0.007), (0.0, 0.006)], "street_plastic_red", sides=44, smooth=45)]
    mug.append(p.tube(flex([(r * 0.99, 0, h - 0.012), (r + 0.018, 0, h - 0.002), (r + 0.046, 0, h - 0.007), (r + 0.053, 0, h - 0.028), (r + 0.050, 0, h - 0.062)], 5), 0.0052, "street_plastic_red", sides=12))
    put(mug, Matrix.Translation((0.0735, -0.0185, 0.219)) @ Matrix.Rotation(math.radians(-14), 4, "Z") @ Matrix.Rotation(math.radians(5), 4, "Y"))
