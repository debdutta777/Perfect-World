"""The entry of the opening home: shoe rack with its shoes, hook rail and school bag. Loaded by kit_home."""
import math

from mathutils import Vector

from kit_home_lib import along, bend, cloth, ease, grommet_screw, lerp, piece, ribbon, ring, rounded, rrect, sweep, wob


FOOT = ((0.0, 0.010), (0.02, 0.020), (0.06, 0.027), (0.14, 0.0315), (0.30, 0.0300), (0.48, 0.0325), (0.66, 0.0410), (0.76, 0.0425), (0.86, 0.0385), (0.94, 0.0290), (0.98, 0.0185), (0.994, 0.0105), (1.0, 0.003))


def curve(keys, t):
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return lerp(x, y, ease((t - a) / (b - a)) * 0.5 + 0.5 * (t - a) / (b - a))
    return keys[-1][1]


def sole(p, length, scale, z0, z1, mat, side=1, bevel=0.002):
    ts = [0.5 - 0.5 * math.cos(math.pi * i / 40) for i in range(41)]
    bow = lambda t: side * 0.006 * math.sin(math.pi * t)
    left = [(-curve(FOOT, t) * scale + bow(t), (0.5 - t) * length) for t in ts]
    right = [(curve(FOOT, t) * scale + bow(t), (0.5 - t) * length) for t in reversed(ts)]
    return p.extrude(left + right, z1 - z0, mat, plane="xy", at=z0, bevel=bevel, smooth=50)


def shoe(p, at, rot, side, upper="home_leather_black", under="rubber", lining="home_leather", length=0.262, laces="home_leather_black", canvas=False):
    """A laced shoe, toe to -Y. The upper is one skin with a cut throat, so the lining shows inside."""
    top = ((0.0, 0.058), (0.06, 0.066), (0.28, 0.060), (0.46, 0.072), (0.60, 0.062), (0.76, 0.044), (0.90, 0.036), (0.965, 0.027), (0.99, 0.015), (1.0, 0.004))
    bow = lambda t: side * 0.006 * math.sin(math.pi * t)

    def fn(u, v):
        a = math.pi * u
        v = v + 0.10 * math.sin(math.pi * v) * (v - 0.5)          # closer rows at the heel and toe
        w = curve(FOOT, v) * 0.975
        c, s = math.cos(a), math.sin(a)
        x = -w * math.copysign(abs(c) ** 0.72, c)
        crease = 0.0012 * math.sin(v * 190) * math.exp(-((v - 0.70) / 0.035) ** 2) * s
        return (x * (1 - 0.16 * s) + bow(v), (0.5 - v) * length * 0.985, 0.016 + (curve(top, v) - 0.004) * s ** 0.62 + crease)
    hole = lambda u, v: ((v - 0.235) / 0.200) ** 2 + ((u - 0.5) / 0.300) ** 2 > 1
    made = [cloth(p, fn, 26, 40, upper, (0.18, length), 0.0024, keep=hole, smooth=60)]
    rim = []
    for i in range(36):
        a = 2 * math.pi * i / 36
        rim.append(fn(0.5 + 0.300 * math.cos(a), 0.235 + 0.200 * math.sin(a)))
    made.append(p.tube(rim, 0.0022, upper, closed=True, sides=8))
    made += [sole(p, length, 1.06, 0.0, 0.014, under, side, 0.003), sole(p, length, 0.93, 0.013, 0.0185, lining, side, 0.001)]
    if canvas:
        made.append(sole(p, length, 1.045, 0.013, 0.025, "plastic_white", side, 0.003))
    else:
        made.append(p.box((-0.031, 0.062, 0.0), (0.031, 0.130, 0.004), under, bevel=0.001))
    for i in range(4):
        v = 0.468 + i * 0.042
        pts = [Vector(fn(u, v + (0.012 if i % 2 else -0.012) * (u - 0.5) * 2)) + Vector((0, 0, 0.0018)) for u in (0.36, 0.41, 0.46, 0.5, 0.54, 0.59, 0.64)]
        made.append(p.tube(pts, 0.0017, laces, sides=8))
    q = Vector(fn(0.5, 0.468))
    for s in (-1, 1):
        made.append(p.tube(bend([q, q + Vector((s * 0.018, -0.002, 0.010)), q + Vector((s * 0.034, -0.010, -0.002)), q + Vector((s * 0.012, -0.016, -0.001))], 0.008, 4), 0.0015, laces, sides=8))
    p.move(made, at, rot_z=rot)


def sandal(p, at, rot, side, strap="home_leather", bed="home_leather", under="rubber", length=0.255, thong=False):
    """Open sandal: layered sole with either two broad crossing bands or a rubber thong."""
    made = [sole(p, length, 1.08, 0.0, 0.012, under, side, 0.002), sole(p, length, 1.05, 0.0115, 0.019, bed, side, 0.002)]
    bow = side * 0.005
    if thong:
        toe = (bow - side * 0.012, -0.085, 0.019)
        for s in (-1, 1):
            pts = bend([toe, (toe[0] + s * 0.004, -0.076, 0.040), (s * 0.028 + bow, -0.030, 0.050), (s * 0.038 + bow, 0.012, 0.016)], 0.030, 6)
            made.append(ribbon(p, pts, 0.012, 0.004, strap, up=(s * 0.6, -0.1, 0.8)))
    else:
        for y0, y1, h in ((-0.070, -0.040, 0.046), (-0.030, -0.066, 0.050)):
            pts = [(0.043 * math.cos(math.pi * (1 - i / 14)) + bow, lerp(y0, y1, i / 14), 0.012 + h * math.sin(math.pi * i / 14) ** 0.8) for i in range(15)]
            made.append(ribbon(p, pts, 0.030, 0.0026, strap, up=lambda i: (-math.cos(math.pi * i / 14), 0, math.sin(math.pi * i / 14) + 0.05)))
        pts = [(0.032 * math.cos(math.pi * (i / 16)) + bow, 0.050 + 0.062 * math.sin(math.pi * i / 16), 0.018 + 0.034 * min(1, 4 * min(i, 16 - i) / 16)) for i in range(17)]
        made.append(ribbon(p, pts, 0.012, 0.0024, strap, up=lambda i: (math.cos(math.pi * i / 16), math.sin(math.pi * i / 16), 0.05)))
        made.append(p.box((0.030 + bow, 0.046, 0.044), (0.037 + bow, 0.062, 0.056), "brass", bevel=0.001))
    p.move(made, at, rot_z=rot)


@piece("kit.home.shoe_rack", pivot="floor centre", contact="top 38")
def _(p):
    wood = "wood_pale"
    for x in (-0.450, 0.428):
        p.box((x, -0.168, 0.0), (x + 0.022, -0.128, 0.366), wood, bevel=0.003, grain="z")
        p.box((x, 0.128, 0.0), (x + 0.022, 0.168, 0.366), wood, bevel=0.003, grain="z")
        for z in (0.052, 0.204):
            p.box((x + 0.002, -0.129, z), (x + 0.020, 0.129, z + 0.030), wood, bevel=0.002, grain="y")
    for z, n in ((0.082, 5), (0.234, 5)):
        for i in range(n):
            y = lerp(-0.142, 0.142, i / (n - 1))
            p.box((-0.446, y - 0.019, z + p.rng.uniform(0, 0.001)), (0.446, y + 0.019, z + 0.012), wood, bevel=0.002, grain="x")
    for i in range(4):
        y = lerp(-0.1275, 0.1275, i / 3)
        p.box((-0.450, y - 0.0415, 0.366), (0.450, y + 0.0415, 0.380), wood, bevel=0.003, grain="x")
    low, mid = 0.0945, 0.2465
    def pair(maker, x, z, **kw):
        maker(p, (x - 0.047, -0.010 + p.rng.uniform(-0.010, 0.006), z), p.rng.uniform(-4, 3), 1, **kw)
        maker(p, (x + 0.047, -0.010 + p.rng.uniform(-0.010, 0.006), z), p.rng.uniform(-3, 5), -1, **kw)
    pair(shoe, -0.325, mid)
    pair(shoe, -0.105, mid, upper="home_cotton", under="plastic_white", lining="home_cotton", laces="plastic_white", canvas=True)
    pair(sandal, 0.120, mid)
    pair(sandal, 0.325, mid, strap="home_plastic_blue", bed="plastic_white", under="home_plastic_blue", thong=True)
    pair(shoe, -0.315, low, upper="home_leather", laces="home_leather", length=0.274)
    pair(sandal, -0.085, low, strap="home_leather_black", bed="home_leather")
    pair(sandal, 0.300, low, strap="home_plastic_red", bed="home_plastic_red", thong=True, length=0.225)


def school_bag(p, at=(0, 0, 0)):
    """A canvas school bag, 30 wide with its bottle, 15 deep, 45 high; back against y = 0, base at z = 0."""
    main, trim, dark = "home_cotton_indigo", "home_cotton_ochre", "plastic_black"
    keep = len(p.objects)

    def body(q):
        k = max(0.0, (q.z + 0.205) / 0.41)
        x = q.x * (1.0 - 0.10 * max(0, k - 0.55) ** 1.4 + 0.030 * math.sin(math.pi * k))
        y = q.y * (1.06 - 0.34 * k ** 1.7) - (0.012 * math.sin(math.pi * k) * (1 - (q.x / 0.13) ** 2) if q.y < 0 else -0.002)
        z = q.z - 0.010 * (1 - (q.x / 0.13) ** 2) * (1 if q.z < 0 else -0.6)
        wr = 0.0035 * wob(q.x, q.z, q.y, f=13, seed=5) + 0.002 * wob(q.x, q.z, f=30, seed=6)
        return Vector((x + wr, y + wr * 1.4, z))
    y0 = -0.058
    rounded(p, (0.124, 0.050, 0.205), 0.040, main, at=(-0.012, y0, 0.215), step=0.013, k=4, shape=body,
            pick=lambda c, n: "home_leather_black" if c.z < -0.168 else main)
    # Front pocket with a flap, piping round it, two webbing straps with buckles.
    def pocket(q):
        wr = 0.0025 * wob(q.x, q.z, f=16, seed=9)
        return Vector((q.x * (1 + 0.03 * (1 - q.z / 0.09)), q.y - 0.008 * (1 - (q.x / 0.1) ** 2) * (1 if q.y < 0 else 0) + wr, q.z - 0.006 * (1 - (q.x / 0.1) ** 2)))
    rounded(p, (0.098, 0.017, 0.092), 0.016, main, at=(-0.012, -0.128, 0.122), step=0.012, k=3, shape=pocket)
    flap = lambda u, v: (-0.012 + (u - 0.5) * 0.206 * (1 - 0.05 * v), -0.120 - 0.031 * math.sin(min(1.0, v * 2.4) * math.pi / 2) - 0.004 * math.sin(math.pi * u) + 0.007 * abs(2 * u - 1) ** 7 + 0.002 * wob(u, v, f=5),
                         0.226 - 0.074 * v ** 1.3 - 0.016 * v * (1 - (2 * u - 1) ** 2))
    cloth(p, flap, 30, 14, trim, (0.21, 0.09), 0.003)
    for x in (-0.066, 0.042):
        ribbon(p, bend([(x, -0.121, 0.232), (x, -0.158, 0.206), (x, -0.160, 0.110), (x, -0.153, 0.070)], 0.014, 5), 0.018, 0.0024, dark, up=(0, -1, 0.2))
        sweep(p, [(x + a, -0.1625, 0.120 + b) for a, b in rrect(0.026, 0.020, 0.003, 2)], ring(0.0016, 8), "home_chrome", up=(0, -1, 0), closed=True)
    # Piped seam round the front panel and the main zip just inside it, both laid on the skin of the bag.
    def skin(x, z, off):
        q = body(Vector((x, -0.050, z)))
        return Vector((q.x - 0.012, q.y + y0 - off, q.z + 0.215))
    hoop = bend([(-0.083, 0, -0.160), (-0.083, 0, 0.163), (0.083, 0, 0.163), (0.083, 0, -0.160)], 0.045, 10)
    f, length = along(hoop)
    line = [f(i / 90) for i in range(91)]
    p.tube([skin(q.x, q.z, 0.0006) for q in line], 0.0026, dark, sides=8)
    hoop = [q for q in ((r.x * 0.80, r.z * 0.90 + 0.004) for r in line) if q[1] > 0.030]
    path = [skin(a, b, 0.0004) for a, b in hoop]
    ribbon(p, path, 0.013, 0.0022, dark, up=(0, -1, 0.1))
    ribbon(p, [q - Vector((0, 0.0012, 0)) for q in path], 0.0030, 0.0018, "iron_dark", up=(0, -1, 0.1))
    q = path[len(path) * 3 // 4]
    p.box((q.x - 0.0035, q.y - 0.0060, q.z - 0.030), (q.x + 0.0035, q.y - 0.0035, q.z), "steel_bare", bevel=0.001)
    # Shoulder straps hang slack behind; the loop goes over the hook.
    for s in (-1, 1):
        x = -0.012 + s * 0.055
        pts = bend([(x, -0.018, 0.398), (x + s * 0.020, -0.006, 0.350), (x + s * 0.085, -0.010, 0.210), (x + s * 0.062, -0.016, 0.060), (x + s * 0.040, -0.024, 0.045)], 0.060, 7)
        ribbon(p, pts, 0.036, 0.008, main, up=(0, -1, 0))
        ribbon(p, [(q[0], q[1] - 0.0045, q[2]) for q in pts], 0.012, 0.0015, trim, up=(0, -1, 0))
    ribbon(p, bend([(-0.040, -0.040, 0.405), (-0.036, -0.040, 0.462), (0.012, -0.040, 0.462), (0.016, -0.040, 0.405)], 0.024, 6), 0.022, 0.004, dark, up=(0, -1, 0))
    # Bottle in the side pocket.
    cloth(p, lambda u, v: (0.125 + 0.037 * math.cos(2 * math.pi * u), -0.060 + 0.037 * math.sin(2 * math.pi * u), 0.020 + 0.125 * v), 28, 6, trim, (0.23, 0.125), 0.0025)
    p.lathe([(0, 0.0), (0.029, 0.0), (0.032, 0.004), (0.032, 0.070), (0.030, 0.078), (0.032, 0.086), (0.032, 0.150), (0.028, 0.164), (0.018, 0.172), (0.018, 0.176)], "home_enamel_blue", sides=32, origin=(0.125, -0.060, 0.024))
    p.lathe([(0, 0.206), (0.017, 0.206), (0.020, 0.203), (0.0205, 0.178), (0.018, 0.175), (0, 0.175)], "home_plastic_blue", sides=24, origin=(0.125, -0.060, 0.024))
    p.move(p.objects[keep:], at)


@piece("kit.home.bag_hook_rail", pivot="wall plane, bottom of the bag: the rail is 48 to 58 above the pivot")
def _(p):
    p.box((-0.325, -0.022, 0.480), (0.325, 0.0, 0.580), "wood_dark", bevel=0.005, segments=3, grain="x")
    for x in (-0.300, 0.300):
        grommet_screw(p, (x, -0.022, 0.530), (0, -1, 0), 0.005, "brass")
    for x in (-0.240, -0.120, 0.0, 0.120, 0.240):
        rounded(p, (0.010, 0.0018, 0.026), 0.0017, "brass", at=(x, -0.0235, 0.526), step=0.010)
        for z in (0.508, 0.545):
            grommet_screw(p, (x, -0.0250, z), (0, -1, 0), 0.0032, "brass")
        pts = bend([(x, -0.024, 0.520), (x, -0.062, 0.500), (x, -0.078, 0.512), (x, -0.080, 0.540)], 0.020, 6)
        sweep(p, pts, ring(0.0045, 12), "brass", up=(1, 0, 0), smooth=70, grow=lambda t: 1.15 - 0.3 * t)
        p.lathe([(0, -0.007), (0.005, -0.006), (0.0078, 0), (0.005, 0.006), (0, 0.007)], "brass", sides=16, origin=(x, -0.080, 0.543))
    school_bag(p, (0.012, -0.026, 0.047))


@piece("kit.home.school_bag", pivot="bottom centre of the back, wall side y = 0")
def _(p):
    school_bag(p)
