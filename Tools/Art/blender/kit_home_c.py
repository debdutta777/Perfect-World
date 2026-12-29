"""Soft goods and small things of the opening home: curtains, rugs, pictures, paper, kitchen vessels, folded cloth.
Loaded by kit_home. Hanging pieces have their pivot at the bottom centre on the wall plane and hang toward -Y."""
import math

from mathutils import Vector

from kit_home_lib import bend, cloth, ease, folded, lerp, loft, piece, ribbon, rounded, rrect, spin, sweep, turned, wob


# ------------------------------------------------------------ curtains
def rod(p, half, z, y, r=0.0080, mat="brass"):
    """A curtain rod on two brackets with turned ends."""
    p.cylinder((-half + 0.022, y, z), (half - 0.022, y, z), r, mat, sides=20)
    for s in (-1, 1):
        turned(p, (s * (half - 0.026), y, z), (s * half, y, z), [(r * 1.1, 0.0), (r * 1.1, 0.12), (r * 0.7, 0.2), (r * 1.55, 0.5), (r * 1.4, 0.75), (r * 0.6, 0.95)], mat, sides=20)
        x = s * (half - 0.045)
        ob = p.lathe([(0, 0.006), (0.012, 0.006), (0.019, 0.002), (0.019, 0.0), (0, 0.0)], mat, sides=24)
        spin(p, ob, (0, 0, 0), "X", 90)
        p.move(ob, (x, 0.0, z - 0.004))
        sweep(p, bend([(x, 0.0, z - 0.004), (x, y * 0.7, z - 0.016), (x, y - 0.002, z - r - 0.0030), (x, y - r - 0.004, z + 0.002)], 0.012, 5), rrect(0.012, 0.005, 0.0015, 2), mat, up=(1, 0, 0))


def hanging(p, x0, x1, z0, z1, y, folds, mat, pick, nu=100, nv=34, seed=0.0, depth=0.024, flare=0.0, waist=0.0, thickness=0.0014):
    """One hung cloth. Many small pleats on the rod melt into fewer, deeper folds lower down; the folds wander, differ in
    depth and the hem lifts and dips. waist draws the cloth in at mid height, flare lets the hem spread."""
    w, mid = x1 - x0, (x0 + x1) / 2
    size = (w * 1.7, z1 - z0)
    low = max(3.0, folds * 0.58)

    def fn(u, v):
        t = 1 - v                                  # 0 at the rod, 1 at the hem
        edge = math.sin(math.pi * u) ** 0.5
        m = 0.85 * ease((t - 0.03) / 0.55)
        a1 = 2 * math.pi * folds * (u + 0.035 * wob(u * 2.4, t * 0.4, seed=seed) * edge)
        a2 = 2 * math.pi * low * (u + 0.085 * wob(u * 1.9, t * 0.75, seed=seed + 3) * edge) + 0.7
        d1 = depth * (0.62 + 0.35 * wob(u * folds * 0.5, seed=seed + 5))
        d2 = depth * (1.12 + 1.10 * wob(u * low * 0.8, t * 0.9, seed=seed + 6)) * (0.8 + 0.4 * t)
        yy = y - (1 - m) * d1 * math.sin(a1) - m * d2 * (math.sin(a2) + 0.24 * math.sin(2 * a2 + 1.1 + 2 * wob(u * 3, t, seed=seed + 9)))
        yy += 0.010 * t * wob(u * 1.8, t * 1.3, seed=seed + 8) + 0.0022 * wob(u * 26, t * 9, seed=seed) * t
        x = (u - 0.5) * w * (1 + flare * t ** 3 - waist * math.sin(math.pi * min(1.0, t * 1.15)) ** 2)
        x += edge * ((1 - m) * d1 * 0.40 * math.cos(a1) + m * d2 * 0.62 * math.cos(a2)) + 0.012 * t * wob(t * 1.6, seed=seed + 4)
        z = lerp(z0, z1, v) + (0.012 * wob(u * 3.4, seed=seed + 2) + 0.006) * t ** 5 + 0.0040 * math.cos(a1) * (1 - ease(t * 14))
        return (mid + x, yy, z)
    return cloth(p, fn, nu, nv, mat, size, thickness, pick=pick(size) if pick else None)


def bands(main, *rows):
    """Horizontal woven bands. rows: (low, high, slot) measured up from the hem in metres."""
    def make(_size):
        def pick(_x, y):
            for a, b, m in rows:
                if a <= y < b:
                    return m
            return main
        return pick
    return make


@piece("kit.home.window_curtain_pair", pivot="wall plane, bottom centre of the cloth", contact="rod 142 above the pivot")
def _(p):
    y = -0.056
    rod(p, 0.650, 1.422, y)
    look = bands("home_cotton", (0.024, 0.048, "home_cotton_indigo"), (0.096, 0.120, "home_cotton_indigo"), (0.120, 0.144, "home_cotton_ochre"), (0.144, 0.168, "home_cotton_indigo"))
    hanging(p, -0.600, -0.175, 0.004, 1.444, y, 9, "home_cotton", look, nu=100, nv=60, seed=1.0, flare=0.05, waist=0.10, depth=0.022)
    hanging(p, 0.225, 0.600, 0.004, 1.444, y, 9, "home_cotton", look, nu=100, nv=60, seed=14.0, flare=0.14, waist=0.16, depth=0.022)


@piece("kit.home.door_curtain", pivot="floor level on the wall plane", contact="rod 203")
def _(p):
    rod(p, 0.500, 2.030, -0.050)
    look = bands("home_cotton_leaf", (0.000, 0.030, "home_cotton_ochre"), (0.075, 0.105, "home_cotton"), (0.120, 0.180, "home_cotton"), (0.195, 0.225, "home_cotton"), (0.255, 0.270, "home_cotton_ochre"))
    hanging(p, -0.452, 0.448, 0.035, 2.052, -0.050, 14, "home_cotton_leaf", look, nu=140, nv=67, seed=7.0, depth=0.019, flare=0.02, waist=0.045)


# ------------------------------------------------------------ floor cloths
@piece("kit.home.rug", pivot="floor centre", contact="1 high")
def _(p):
    """A flat-woven cotton dhurrie: stripes across, two rows of stepped diamonds, knotted fringe at both ends."""
    L, W, nu, nv = 1.860, 0.900, 132, 64
    cu, cv = L / nu, W / nv

    def pick(x, y):
        i, j = int(x / cu), int(y / cv)
        e = min(i, nu - 1 - i)
        if e in (3, 4, 9, 10, 40, 41, 56, 57):
            return "home_cotton"
        if e in (0, 1, 2, 11, 12, 13, 14, 15) or 58 <= e:
            return "home_cotton_indigo"
        if 42 <= e <= 55:
            d = abs(e - 48.5) + abs(j % 16 - 7.5)
            return "home_cotton" if d < 2.5 else ("home_cotton_ochre" if d < 6.5 else "home_cotton_madder")
        if e in (22, 23, 30, 31):
            return "home_cotton_ochre"
        return "home_cotton_madder"

    def fn(u, v):
        edge = min(1.0, min(u, 1 - u) * nu, min(v, 1 - v) * nv)
        lift = 0.0050 + 0.0030 * (0.5 + 0.5 * wob(u * 5, v * 2.4, seed=2)) + 0.0009 * math.cos(math.pi * v * nv)
        return ((u - 0.5) * L, (v - 0.5) * W * (1 - 0.006 * wob(u * 4, seed=5)), lift * edge + 0.0004)
    cloth(p, fn, nu, nv, "home_cotton_madder", (L, W), 0.0, pick=pick)
    for s in (-1, 1):
        for i in range(46):
            y = lerp(-0.440, 0.440, i / 45) + p.rng.uniform(-0.002, 0.002)
            sway, reach = p.rng.uniform(-0.010, 0.010), p.rng.uniform(0.055, 0.068)
            sweep(p, [(s * 0.928, y, 0.0040), (s * 0.938, y + sway * 0.1, 0.0050), (s * (0.945 + reach * 0.5 - 0.02), y + sway * 0.5, 0.0030), (s * (0.930 + reach), y + sway, 0.0026)], rrect(0.0062, 0.0040, 0.0018, 1), "home_cotton",
                  grow=lambda t: 0.7 + 0.5 * t)
            rounded(p, (0.0048, 0.0042, 0.0036), 0.0034, "home_cotton", at=(s * 0.940, y + sway * 0.12, 0.0050), step=0.01, k=2)


@piece("kit.home.doormat", pivot="floor centre", contact="1.5 high")
def _(p):
    """Plaited coir: fat over-and-under cords with a dyed line and a bound edge."""
    nu, nv, rows = 140, 100, 20

    def pick(x, y):
        e = min(x, 0.70 - x, y, 0.45 - y)
        return "home_cotton_madder" if 0.0675 < e < 0.0900 else "home_coir"

    def fn(u, v):
        e = min(1.0, min(u, 1 - u) * nu / 3, min(v, 1 - v) * nv / 3)
        r = v * rows
        q = (r % 1.0) * 2 - 1                      # -1..1 across one plait, whose strands meet in a chevron
        strand = math.cos(2 * math.pi * (u * nu / 5 + 0.42 * abs(q) + (0.5 if int(r) % 2 else 0)))
        lift = 0.0048 + 0.0040 * math.sqrt(max(0.0, 1 - q * q)) + 0.0021 * strand * (1 - 0.6 * q * q) + 0.0008 * wob(u * 40, v * 30)
        return ((u - 0.5) * 0.690 + 0.0012 * wob(v * 9, u, seed=3), (v - 0.5) * 0.440, 0.0004 + e * lift)
    cloth(p, fn, nu, nv, "home_coir", (0.70, 0.45), 0.0, pick=pick, smooth=60)
    f = rrect(0.692, 0.442, 0.020, 6)
    pts = []
    for a, b in zip(f, f[1:] + f[:1]):
        k = max(1, int((Vector(b) - Vector(a)).length / 0.018))
        pts += [(lerp(a[0], b[0], i / k), lerp(a[1], b[1], i / k)) for i in range(k)]
    for c in range(2):
        cord = []
        for i, (x, y) in enumerate(pts):
            q = 2 * math.pi * i / 6 + c * math.pi
            r = math.hypot(x, y)
            cord.append((x * (1 + 0.0026 * math.cos(q) / r), y * (1 + 0.0026 * math.cos(q) / r), 0.0070 + 0.0024 * math.sin(q)))
        p.tube(cord, 0.0046, "home_coir", closed=True, sides=8)


# ------------------------------------------------------------ on the walls and tables
@piece("kit.home.photo_frame", pivot="wall plane, bottom centre", contact="60 wide, 40 high; picture 43 x 23 in the slot sign_face")
def _(p):
    w, h = 0.300, 0.400
    prof = [(-0.018, 0.0), (0.018, 0.0), (0.018, 0.012), (0.014, 0.018), (0.008, 0.0185), (0.004, 0.0215), (-0.004, 0.0205), (-0.010, 0.0150), (-0.014, 0.0135), (-0.018, 0.0100)]
    k = 0.018
    sweep(p, [(-w + k, -0.002, k), (w - k, -0.002, k), (w - k, -0.002, h - k), (-w + k, -0.002, h - k)], prof, "wood_dark", up=(0, -1, 0), closed=True, mitre=True, smooth=30)
    bead = [(0.0022 * math.cos(2 * math.pi * i / 8), 0.0022 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
    q = 0.0365
    sweep(p, [(-w + q, -0.0118, q), (w - q, -0.0118, q), (w - q, -0.0118, h - q), (-w + q, -0.0118, h - q)], bead, "brass", up=(0, -1, 0), closed=True, mitre=True)
    p.box((-w + 0.012, -0.0060, 0.012), (w - 0.012, 0.0, h - 0.012), "wood_pale", bevel=0.001)
    # A bevel-cut mount round the picture.
    a, b, y = 0.215, 0.115, -0.0095
    def r(hw, hh, yy):
        return [(x, yy, z + h / 2) for x, z in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
    loft(p, [r(w - 0.030, h / 2 - 0.030, -0.004), r(w - 0.030, h / 2 - 0.030, y), r(a + 0.0018, b + 0.0018, y), r(a, b, y + 0.0018), r(a, b, -0.004)], "home_paper", caps=(False, False), closed=True, smooth=20)
    p.box((-a - 0.001, -0.0070, h / 2 - b - 0.001), (a + 0.001, -0.0050, h / 2 + b + 0.001), "sign_face", bevel=0.0)


@piece("kit.home.newspaper_folded", pivot="table surface, centre", contact="1.8 thick, 40 x 32; the front page (38 x 26) is the slot sign_face, its foot toward -Y")
def _(p):
    paper, n = "home_newsprint", 9
    for k in range(n):
        rr = 0.0008 + k * 0.00092                   # nested sheets, the outermost last
        w = 0.396 + p.rng.uniform(-0.003, 0.004)
        d = 0.296 + 0.0024 * ((k * 5) % 7) + p.rng.uniform(-0.002, 0.002)
        dx, skew = p.rng.uniform(-0.0035, 0.0035), p.rng.uniform(-0.5, 0.5) * (0 if k == n - 1 else 1)

        def fn(u, v, rr=rr, w=w, d=d, k=k):
            x = (u - 0.5) * w
            s = v * 2 - 1                          # -1 lower back edge, 0 the fold at the reader's side, 1 upper back edge
            flat = max(0.0, (abs(s) - 0.05) / 0.95)
            bend_ = abs(s) / 0.05 * math.pi / 2
            y = -0.150 + flat * d if flat > 0 else -0.150 - math.cos(bend_) * rr * 1.1
            z = 0.0086 + rr * (1 if s > 0 else -1) * (1.0 if flat > 0 else math.sin(bend_))
            loose = ease((flat * d - 0.139) / 0.169) * ease((abs(x) - 0.02) / 0.17)
            if s > 0:                              # pages settle at the open side and one corner lifts
                corner = ease((flat * d - 0.259) / 0.049) * ease((x - 0.105) / 0.09)
                z += -0.0024 * loose * (k / n) + 0.0006 * loose * wob(x * 6, flat * 2, seed=k) + corner * (0.0005 * k + 0.0014 * max(0, k - 4))
            else:
                z = max(0.0005, z)
            return (x, y, z)
        # The printed front page is part of the top sheet, so it follows the lifted corner.
        front = (lambda x, y, w=w, d=d: "sign_face" if 0.010 < x < w - 0.010 and 1.10 * d < y < 1.95 * d else paper) if k == n - 1 else None
        made = cloth(p, fn, *((44, 60) if front else (22, 40)), paper, (w, 2 * d), 0.0003, pick=front, smooth=60)
        p.move(made, (dx, 0, 0), rot_z=skew)


@piece("kit.home.calendar_wall", pivot="wall plane, bottom centre", contact="30 wide, 46 high with its cord")
def _(p):
    w, top = 0.150, 0.420
    p.box((-w, -0.0065, top - 0.010), (w, -0.0005, top + 0.008), "steel_bare", bevel=0.0012)
    for k in range(4):
        z0 = 0.004 + 0.0025 * (3 - k)
        def fn(u, v, k=k, z0=z0):
            t = 1 - v
            curl = 0.0016 * k + 0.013 * ease((t - 0.72) / 0.28) ** 1.6 * (0.4 + 0.2 * k) + 0.0015 * wob(u * 2, t * 3, seed=k) * t
            return ((u - 0.5) * 2 * (w - 0.003), -0.0016 - curl, lerp(z0, top, v) + 0.004 * ease((t - 0.9) / 0.1))
        cloth(p, fn, 16, 34, "home_paper", (2 * w, top), 0.0005)

    def front(z, x=0.0, lift=0.0):
        t = 1 - (z - 0.004) / (top - 0.004)
        return -0.0016 - (0.0048 + 0.013 * ease((t - 0.72) / 0.28) ** 1.6 * 1.0) - 0.0008 - lift
    p.box((-0.128, front(0.32) - 0.0002, 0.214), (0.128, front(0.32) + 0.0006, 0.396), "sign_face", bevel=0.0)
    p.box((-0.128, front(0.19) - 0.0002, 0.178), (0.128, front(0.19) + 0.0008, 0.204), "home_plastic_red", bevel=0.0)
    rows = [0.168 - 0.0245 * i for i in range(7)]
    line = "trim_dark"
    for z in rows:
        cloth(p, lambda u, v: (lerp(-0.128, 0.128, u), front(z + (v - 0.5) * 0.0011) - 0.0002, z + (v - 0.5) * 0.0011), 1, 1, line, (0.25, 0.001), 0.0)
    for i in range(8):
        x = lerp(-0.128, 0.128, i / 7)
        cloth(p, lambda u, v: (x + (u - 0.5) * 0.0010, front(lerp(rows[-1], rows[0], v)) - 0.0002, lerp(rows[-1], rows[0], v)), 1, 24, line, (0.001, 0.15), 0.0)
    p.tube(bend([(-0.10, -0.004, top + 0.006), (0.0, -0.010, top + 0.038), (0.10, -0.004, top + 0.006)], 0.004, 4), 0.0011, "home_cotton", sides=8)
    p.cylinder((0, 0.0, top + 0.037), (0, -0.016, top + 0.0385), 0.0017, "iron_dark", sides=10, bevel=0.0003)
    p.cylinder((0, -0.0155, top + 0.0385), (0, -0.0172, top + 0.0386), 0.0040, "iron_dark", sides=14, bevel=0.0005)


# ------------------------------------------------------------ belongings
@piece("kit.home.cricket_bat", pivot="toe centre, standing upright, face toward -Y; lean it in the scene", contact="85 long")
def _(p):
    def section(z, w, edge, spine, bow=0.0, grow=0.0):
        f = [lerp(-w / 2, w / 2, i / 10) for i in range(11)]
        front = [(x, -0.012 - grow - 0.0030 * (1 - (2 * x / w) ** 2) - bow, z) for x in f]
        back = [(x, -0.012 + grow + edge + (spine - edge) * (1 - abs(2 * x / w)) ** 1.25 - bow, z) for x in reversed(f)]
        soft = 0.0045
        front[0] = (front[0][0] + soft * 0.2, front[0][1] + soft * 0.5, z)
        front[-1] = (front[-1][0] - soft * 0.2, front[-1][1] + soft * 0.5, z)
        back[0] = (back[0][0] - soft * 0.5, back[0][1], z)
        back[-1] = (back[-1][0] + soft * 0.5, back[-1][1], z)
        return front + back
    keys = [(0.000, 0.088, 0.014, 0.016), (0.0035, 0.100, 0.022, 0.026), (0.014, 0.1065, 0.026, 0.036), (0.06, 0.108, 0.027, 0.046), (0.16, 0.108, 0.028, 0.056), (0.28, 0.1075, 0.027, 0.052), (0.42, 0.107, 0.024, 0.040),
            (0.525, 0.1065, 0.022, 0.030), (0.548, 0.100, 0.022, 0.028), (0.566, 0.076, 0.022, 0.027), (0.580, 0.052, 0.022, 0.027), (0.600, 0.036, 0.024, 0.028)]
    loft(p, [section(z, w, e, s, bow=0.006 * math.sin(math.pi * z / 0.85)) for z, w, e, s in keys], "home_willow", smooth=38)
    y = -0.004
    # Cane handle let into the shoulders as a long V, twine whipping, then the rubber grip.
    def splice(u, v):
        x, z = (u - 0.5) * 0.030 * v, lerp(0.440, 0.604, v)
        return (x, -0.0126 - 0.0030 * (1 - (2 * x / 0.105) ** 2) - 0.006 * math.sin(math.pi * z / 0.85), z)
    cloth(p, splice, 6, 24, "home_cane", (0.03, 0.16), 0.0008)
    p.lathe([(0, 0.0), (0.0165, 0.0), (0.0155, 0.10), (0.0155, 0.245), (0, 0.246)], "home_cane", sides=24, origin=(0, y, 0.592))
    for i in range(7):
        p.lathe([(0.0150, -0.0013), (0.0172, -0.0008), (0.0172, 0.0008), (0.0150, 0.0013), (0.0150, -0.0013)], "home_cotton_indigo", sides=24, origin=(0, y, 0.608 + i * 0.0026))
    grip = [(0.0150, 0.0)]
    for i in range(38):
        z = 0.002 + i * 0.0056
        grip += [(0.0178, z), (0.0184, z + 0.0018), (0.0184, z + 0.0034), (0.0176, z + 0.0050)]
    grip += [(0.0205, 0.2170), (0.0208, 0.2205), (0.0195, 0.2235), (0, 0.2245)]
    p.lathe(grip, "home_plastic_red", sides=28, origin=(0, y, 0.6255), smooth=45)
    # A strip of cotton tape where the toe was mended.
    for lo, hi in ((0.096, 0.118), (0.115, 0.137)):
        def at(z, g):
            for (z0, *a), (z1, *b) in zip(keys, keys[1:]):
                if z <= z1:
                    t = (z - z0) / (z1 - z0)
                    w, e, s = (lerp(q, r, t) for q, r in zip(a, b))
                    return section(z, w + 0.0022 + g * 2, e, s, bow=0.006 * math.sin(math.pi * z / 0.85), grow=0.0009 + g)
        loft(p, [at(lo, -0.0004), at(lo + 0.001, 0.0002), at(hi - 0.001, 0.0002), at(hi, -0.0004)], "home_cotton", smooth=40)


def tumbler(p, at=(0, 0, 0), h=0.105, r0=0.0275, r1=0.0365, mat="steel_bare"):
    """A plain steel drinking tumbler with a rolled rim."""
    return p.lathe([(0, 0.0030), (r0 - 0.005, 0.0030), (r0 - 0.003, 0.0), (r0 - 0.001, 0.0004), (r0, 0.003), (lerp(r0, r1, 0.55), h * 0.55), (r1 - 0.0004, h - 0.004), (r1 + 0.0010, h - 0.0026), (r1 + 0.0010, h - 0.0008), (r1, h), (r1 - 0.0014, h - 0.0010),
                    (r1 - 0.0016, h - 0.004), (lerp(r0, r1, 0.55) - 0.0012, h * 0.55), (r0 - 0.0016, 0.0062), (r0 - 0.004, 0.0044), (0, 0.0044)], mat, sides=56, origin=at, smooth=45)


@piece("kit.home.steel_tumbler", pivot="base centre", contact="10.5 high")
def _(p):
    tumbler(p)


@piece("kit.home.pressure_cooker", pivot="base centre, long handle to +X", contact="lid 17, weight 21")
def _(p):
    al, bk = "home_aluminium", "plastic_black"
    p.lathe([(0, 0.0), (0.092, 0.0), (0.098, 0.003), (0.1015, 0.010), (0.1025, 0.022), (0.1030, 0.125), (0.1065, 0.129), (0.1085, 0.133), (0.1085, 0.139), (0.1040, 0.141), (0.0, 0.140)], al, sides=72, smooth=45)
    p.lathe([(0.1015, 0.0085), (0.1036, 0.0095), (0.1036, 0.0165), (0.1018, 0.0175)], "steel_bare", sides=72)
    p.lathe([(0.0, 0.1400), (0.1000, 0.1400), (0.1055, 0.1420), (0.1060, 0.1450), (0.1000, 0.1490), (0.0800, 0.1555), (0.0500, 0.1620), (0.0200, 0.1650), (0.0, 0.1655)], al, sides=72, smooth=55)
    p.lathe([(0.1030, 0.1395), (0.1062, 0.1398), (0.1062, 0.1412), (0.1030, 0.1415), (0.1030, 0.1395)], "rubber", sides=72)
    # Vent pipe with its weight, and the safety plug.
    p.lathe([(0, 0.0), (0.0075, 0.0), (0.0075, 0.004), (0.0045, 0.006), (0.0045, 0.012), (0.0130, 0.0125), (0.0150, 0.0150), (0.0150, 0.0300), (0.0125, 0.0330), (0.0070, 0.0345), (0.0070, 0.0400), (0.0100, 0.0420), (0.0095, 0.0460), (0, 0.0475)], "steel_bare", sides=32, origin=(0, 0, 0.1645))
    p.lathe([(0, 0.0), (0.0085, 0.0), (0.0085, 0.0035), (0.0050, 0.0060), (0, 0.0062)], "brass", sides=20, origin=(-0.046, 0.020, 0.1600))
    # Handles: bakelite grips riveted to steel brackets, the lid's lying over the body's.
    def grip(z, x0, x1, th, w):
        pts = [(lerp(x0, x1, i / 12), 0.0, z + 0.004 * math.sin(math.pi * i / 12)) for i in range(13)]
        sweep(p, pts, rrect(w, th, th * 0.42, 4), bk, up=(0, 0, 1), smooth=60, grow=lambda t: 0.82 + 0.26 * ease(t * 1.2) - 0.30 * ease((t - 0.90) / 0.10))
    p.box((0.0980, -0.011, 0.108), (0.126, 0.011, 0.114), "steel_bare", bevel=0.0012)
    p.box((0.0700, -0.011, 0.1500), (0.126, 0.011, 0.1535), "steel_bare", bevel=0.0010, rot=(0, 5, 0))
    grip(0.1130, 0.108, 0.268, 0.017, 0.026)
    grip(0.1400, 0.112, 0.264, 0.018, 0.025)
    for x in (0.132, 0.170):
        p.cylinder((x, 0, 0.1480), (x, 0, 0.1535), 0.0040, "steel_bare", sides=14)
    p.box((0.222, -0.006, 0.1475), (0.240, 0.006, 0.1545), "home_plastic_red", bevel=0.002)
    p.box((-0.124, -0.010, 0.108), (-0.0980, 0.010, 0.114), "steel_bare", bevel=0.0012)
    sweep(p, bend([(-0.094, -0.036, 0.113), (-0.146, -0.034, 0.113), (-0.146, 0.034, 0.113), (-0.094, 0.036, 0.113)], 0.020, 6), rrect(0.017, 0.014, 0.005, 3), bk, up=(0, 0, 1), smooth=60)


@piece("kit.home.tiffin_box", pivot="base centre", contact="three tiers, 20 to the lid, 25 to the handle")
def _(p):
    st, r, h = "steel_bare", 0.0660, 0.0560
    p.lathe([(0, 0.0), (0.058, 0.0), (0.060, 0.003), (0.0, 0.0035)], st, sides=56)
    for k in range(3):
        z = 0.0030 + k * (h + 0.0020)
        p.lathe([(0, 0.0), (r - 0.010, 0.0), (r - 0.0030, 0.004), (r, 0.012), (r, h - 0.010), (r + 0.0016, h - 0.0085), (r + 0.0016, h - 0.0060), (r, h - 0.0045), (r, h), (0, h)], st, sides=64, origin=(0, 0, z), smooth=45)
    z = 0.0030 + 3 * (h + 0.0020)
    p.lathe([(0, -0.001), (r + 0.0012, -0.001), (r + 0.0018, 0.001), (r + 0.0018, 0.010), (r - 0.004, 0.0155), (r * 0.72, 0.0180), (r * 0.70, 0.0165), (0, 0.0185)], st, sides=64, origin=(0, 0, z), smooth=45)
    top = z + 0.0185
    for s in (-1, 1):
        x = s * (r + 0.0050)
        path = bend([(s * 0.030, 0, 0.0010), (x, 0, 0.0010), (x, 0, top - 0.008)], 0.006, 5)
        sweep(p, path, rrect(0.0016, 0.0150, 0.0007, 2), st, up=(0, 1, 0))
        # Over-centre clip: a short lever hinged on the strap, hooked over the carrying frame.
        p.cylinder((x, -0.0105, top - 0.010), (x, 0.0105, top - 0.010), 0.0028, st, sides=14)
        rounded(p, (0.0012, 0.0070, 0.0160), 0.0011, st, at=(x + s * 0.0032, 0, top - 0.026), step=0.008, rot=(0, -s * 7, 0))
    frame = bend([(-(r + 0.005), 0, top - 0.010), (-(r + 0.003), 0, top + 0.012), (-0.030, 0, top + 0.052), (0.030, 0, top + 0.052), (r + 0.003, 0, top + 0.012), (r + 0.005, 0, top - 0.010)], 0.018, 7)
    sweep(p, frame, rrect(0.0030, 0.0110, 0.0013, 3), st, up=(0, 1, 0), smooth=50)
    rounded(p, (0.030, 0.0080, 0.0058), 0.0056, "plastic_black", at=(0, 0, top + 0.0520), step=0.010)
    p.box((-(r + 0.004), -0.0055, top + 0.0005), (r + 0.004, 0.0055, top + 0.0022), st, bevel=0.0007)


@piece("kit.home.clothes_folded_stack", pivot="base centre", contact="about 21 high")
def _(p):
    """Six folded pieces: a towel, two shirts, a sari with a border, a checked gamcha and a petticoat length."""
    z = 0.0
    def check(a, b, n, m):
        def pick(x, y):
            i, j = int(x / 0.0125) % n, int(y / 0.0125) % n
            return b if (i < m) != (j < m) else a
        return pick
    def edge(a, b, lo, hi):
        return lambda x, y: b if lo < x < hi else a
    items = [("home_cotton_indigo", 5, 0.0090, 0.330, 0.255, 1.5, None), ("home_cotton", 4, 0.0085, 0.300, 0.240, -2.5, edge("home_cotton", "home_cotton_indigo", 0.030, 0.040)),
             ("home_cotton_leaf", 6, 0.0058, 0.315, 0.245, 2.0, edge("home_cotton_leaf", "home_cotton_ochre", 0.265, 0.292)), ("home_cotton_madder", 4, 0.0078, 0.290, 0.225, -1.0, check("home_cotton_madder", "home_cotton", 3, 1)),
             ("home_cotton_ochre", 4, 0.0085, 0.300, 0.235, 3.0, None), ("home_cotton", 3, 0.0105, 0.275, 0.215, -4.0, lambda x, y: "home_cotton_indigo" if int(x / 0.0106) % 4 == 0 else "home_cotton")]
    for k, (mat, n, t, w, d, rot, pick) in enumerate(items):
        folded(p, w, d, n, t, mat, at=(p.rng.uniform(-0.005, 0.005), p.rng.uniform(-0.004, 0.004), z), rot=rot, pick=pick, nx=26, fill=0.84, seed=k * 2.0, sag=0.006)
        z += n * t - 0.0050


@piece("kit.home.mosquito_net_rolled", pivot="base centre, length along X")
def _(p):
    """A cotton mosquito net rolled up for the day and tied with two tapes."""
    turns, half, ties = 6.0, 0.375, (-0.185, 0.190)

    def fn(u, v):
        x = (u - 0.5) * 2 * half
        a = 2 * math.pi * turns * v
        r = 0.010 + 0.066 * v ** 0.92
        pinch = sum(math.exp(-((x - t) / 0.040) ** 2) for t in ties)
        r *= 1 + (0.050 * math.sin(a * 1.0 + 3 * wob(x * 2, v * 3)) + 0.060 * wob(math.cos(a) * 1.4, math.sin(a) * 1.4, x * 6, seed=3) + 0.030 * wob(math.cos(a) * 4, math.sin(a) * 4, x * 9, seed=6)) * (1 - 0.6 * pinch)
        r *= 1 - 0.17 * pinch + 0.028 * math.sin(a * 9 + 5 * wob(x, seed=2)) * pinch
        z = r * math.sin(a)
        z = 0.074 + (z if z > -0.050 else -0.050 + (z + 0.050) * 0.30)
        end = (0.5 + 0.5 * wob(v * 9, seed=4)) * 0.020
        return (x * (1 - end / half) + 0.004 * wob(a, x * 3), r * 1.10 * math.cos(a), z)
    cloth(p, fn, 58, 170, "home_net", (0.75, 1.9), 0.0022, pick=lambda x, y: "home_cotton_indigo" if x < 0.026 or x > 0.724 else "home_net", smooth=70)
    for x in ties:
        n = 40
        pts = [(x + 0.002 * math.sin(3 * a), 0.0735 * math.cos(a), 0.0725 + (0.0690 * math.sin(a) if math.sin(a) > -0.72 else -0.0497 + (0.0690 * math.sin(a) + 0.0497) * 0.35)) for a in (2 * math.pi * i / n for i in range(n))]
        sweep(p, pts, rrect(0.0150, 0.0026, 0.0011, 2), "home_cotton", up=lambda i: (0, math.cos(2 * math.pi * i / 40), math.sin(2 * math.pi * i / 40)), closed=True, smooth=60)
        rounded(p, (0.0100, 0.0095, 0.0062), 0.0060, "home_cotton", at=(x, -0.012, 0.1455), step=0.008)
        for s in (-1, 1):
            loop = bend([(x, -0.012, 0.1470), (x + s * 0.030, -0.030, 0.1560), (x + s * 0.050, -0.034, 0.1430), (x + s * 0.028, -0.016, 0.1430), (x, -0.012, 0.1450)], 0.012, 5)
            ribbon(p, loop, 0.0120, 0.0016, "home_cotton", up=(0.0, 1.0, 0.35))
            tail = bend([(x, -0.012, 0.1460), (x + s * 0.014, -0.044, 0.1410), (x + s * 0.022, -0.068, 0.1110), (x + s * 0.020, -0.0770, 0.0800)], 0.020, 5)
            ribbon(p, tail, 0.0120, 0.0016, "home_cotton", up=(0.0, -0.6, 0.8))
    p.move(p.objects, (0, 0, -0.0148))
