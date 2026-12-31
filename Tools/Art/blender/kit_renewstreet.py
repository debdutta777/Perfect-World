"""Street floor and street furniture of the renewed centre: rails set in stone or grass, granite kerbs, lamps, benches, planters.

    blender -b --factory-startup --python build_kit.py -- --modules kit_renewstreet --out D:\\PWWork\\artlab\\fbx\\renewstreet

RAILS follow the joining rule of kit_transit_c.py (pivot on the centre line at one end, track leaves toward +X, end_cm is the next pose;
the road must be open 270 cm wide and 16 cm deep under them). Gauge 1,435 mm, head 58, groove 38 wide and 40 deep.
LAMPS carry the only energy element of this kit: a finger of still-glass in the neck, dark by day, one thin lit thread inside. It is the
colour of Gate energy because that is what it runs on; nothing else here may use it (slots renew_still_glass, renew_still_thread)."""
import math

from mathutils import Matrix, Vector, noise

import kit_renew_lib as rl
import kit_transit_c as tr
from kit_renew_lib import nf, pot, trailing, tuft
from kit_renewhouse import box_of_plants
from pwkit import PIECES, piece

for _id in [k for k in PIECES if k.startswith(("kit.transit.", "kit.vehicle."))]:
    del PIECES[_id]                                           # kit_transit_c registers its own; they are not ours

GRANITE, CUT, PARK = "renew_granite", "renew_sandstone_cut", "renew_iron_park"

# ------------------------------------------------------------ rails
RAIL = {"transit_rail_rust": "renew_rail_side", "transit_rail_polished": "renew_rail_head", "transit_groove_dirt": "renew_rail_side", "transit_sett_a": "renew_sett_mesh",
        "transit_sett_b": "renew_sett_mesh", "transit_sett_c": "renew_sett_mesh", "transit_sett_joint": "renew_asphalt", "transit_track_concrete": GRANITE}


def bedded(p, q, polys, least=0.0030):
    """A newly laid stone: level within 2 mm."""
    q = tr.tidy(q) if len(q) > 2 else []
    if q and tr.area(q) > least:
        polys.append((q, "transit_sett_a", -0.0030 - p.rng.random() * 0.002, (p.rng.gauss(0, 0.006), p.rng.gauss(0, 0.006))))


def in_setts(p, line):
    old, tr.stone = tr.stone, bedded
    try:
        tr.track(p, line, "cobble")
    finally:
        tr.stone = old
    rl.hand_over(p, RAIL)


def in_grass(p, line):
    """Rails between narrow granite edges; turf between and beside them stands level with the rail heads."""
    tr.rails(p, line)
    edge = 0.09
    for y0, y1 in ((tr.OUT + 0.002, tr.OUT + edge), (-tr.OUT - edge, -tr.OUT - 0.002), (tr.INN - edge, tr.INN - 0.002), (-tr.INN + 0.002, -tr.INN + edge)):
        tr.ribbon3(p, line, [(y1, -0.06), (y1, -0.008), (y1 - 0.004, -0.003), (y0 + 0.004, -0.003), (y0, -0.008), (y0, -0.06)], GRANITE)
    for y0, y1 in ((-tr.HALF, -tr.OUT - edge), (-tr.INN + edge, tr.INN - edge), (tr.OUT + edge, tr.HALF)):
        st, n = [line.length * k / 24 for k in range(25)], max(3, round((y1 - y0) / 0.08))
        V = [line.at(s, y1 + (y0 - y1) * j / n, 0.004 + 0.008 * noise.noise(Vector((s * 4 * (1 if 0 < k < 24 else 0), j * 0.5, y0)))) for k, s in enumerate(st) for j in range(n + 1)]
        m = n + 1
        tr.raw(p, V, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(24) for j in range(n)], "renew_turf", smooth=80)
    tr.skirts(p, line, "transit_track_concrete")
    rl.hand_over(p, RAIL)


for _kind, _lay in (("sett", in_setts), ("grass", in_grass)):
    _base = dict(pivot="centre line at one end, road level", cut_cm=270, gauge_cm=143.5)
    for _tail, _line, _r in [("straight", tr.STRAIGHT, None)] + [(f"curve_r{r}", c, r) for r, c in tr.CURVES.items()]:
        @piece(f"kit.renewstreet.track_{_kind}_{_tail}", restores=f"kit.transit.track_cobble_{_tail}", end_cm=tr.end_pose(_line), **({"radius_cm": _r * 100} if _r else {}), **_base)
        def _(p, lay=_lay, line=_line):
            lay(p, line)


# ------------------------------------------------------------ kerbs
def nose(drop=0.0, high=0.17):
    """Road side is +o (outward, -Y when the path runs along +X). 20 mm radius at the street edge."""
    z = high - drop
    r = 0.020
    return [(-0.06, -0.12), (0.06, -0.12), (0.06, z - r)] + [(0.06 - r + r * math.cos(a), z - r + r * math.sin(a)) for a in (0.39, 0.79, 1.18)] + [(0.06 - r, z), (-0.056, z), (-0.06, z - 0.004)]


@piece("kit.renewstreet.kerb_200", restores="kit.street.kerb_200", tile_x=200, note="road side -Y; 12 deep, 17 high, 12 below ground")
def _(p):
    for x0, x1 in ((-1.0, -0.003), (0.003, 1.0)):
        nf.sweep(p, [(x0, 0), (x1 - 0.003, 0)], nose(), GRANITE, bevel=0.002)


@piece("kit.renewstreet.kerb_corner_r3", radius_cm=300, note="quarter circle; pivot at the centre of the bend, the road is outside it")
def _(p):
    n = 5
    for i in range(n):
        a0, a1 = 90 * i / n + 0.05, 90 * (i + 1) / n - 0.05
        nf.sweep(p, [(3 * math.cos(math.radians(a)), 3 * math.sin(math.radians(a))) for a in [a0 + (a1 - a0) * k / 6 for k in range(7)]], nose(), GRANITE, smooth=40)


@piece("kit.renewstreet.kerb_drop_200", tile_x=200, note="a level crossing point: 2 cm lip, ramps at both ends, blister paving 60 cm deep behind it")
def _(p):
    prof = [nose(d) for d in (0.0, 0.15, 0.15, 0.0)]
    xs = (-1.0, -0.62, 0.62, 1.0)
    V, k = [(x, -o, z) for x, q in zip(xs, prof) for o, z in q], len(prof[0])
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(3) for j in range(k)] + [tuple(range(k))[::-1], tuple(3 * k + j for j in range(k))]
    nf.outward(p, tr.raw(p, V, F, GRANITE, smooth=30))
    slope = lambda x, y: 0.02 + 0.15 * min(1.0, max(0.0, (abs(x) - 0.62) / 0.38 if abs(x) > 0.62 else 0.0, (y - 0.06) / 1.1))
    p.sheet(lambda u, v: (-1 + 2 * u, 0.06 + 1.1 * v, slope(-1 + 2 * u, 0.06 + 1.1 * v)), 40, 22, "renew_sandstone_flag", (2, 1.1), smooth=20)
    p.sheet(lambda u, v: (-0.6 + 1.2 * u, 0.08 + 0.6 * v, slope(0, 0.08 + 0.6 * v) + 0.004), 4, 4, "renew_tactile", (1.2, 0.6), thickness=0.004)
    first = len(p.objects)
    p.lathe([(0.0, 0.0085), (0.009, 0.0085), (0.0125, 0.0065), (0.016, 0.0), (0.0, 0.0)], "renew_tactile", sides=8)
    dot = p.objects[first]
    for i in range(20):
        for j in range(10):
            x, y = -0.57 + i * 0.06, 0.11 + j * 0.06
            nf.clone(p, dot, (x, y, slope(0, y) + 0.004)) if (i or j) else None
    dot.data.transform(Matrix.Translation((-0.57, 0.11, slope(0, 0.11) + 0.004)))


# ------------------------------------------------------------ lamps
def flutes(p, ob, z0, z1, n=12, k=0.09):
    for v in ob.data.vertices:
        if z0 < v.co.z < z1:
            r = math.hypot(v.co.x, v.co.y)
            s = 1 - k * (0.5 + 0.5 * math.cos(n * math.atan2(v.co.y, v.co.x)))
            v.co.x, v.co.y = v.co.x * s, v.co.y * s
    p._shade(ob, 40)


def post(p, h, r=0.062, mat=PARK):
    """Cast-iron post on a granite foot: octagonal box base, collars, a fluted shaft to height h."""
    p.box((-0.21, -0.21, -0.10), (0.21, 0.21, 0.06), GRANITE, bevel=0.015, segments=3)
    base = [(0.0, 0.06), (0.185, 0.06), (0.185, 0.095), (0.165, 0.115), (0.158, 0.145), (0.150, 0.62), (0.166, 0.640), (0.166, 0.665), (0.128, 0.700), (0.098, 0.745), (0.0, 0.745)]
    p.lathe(base, mat, sides=8, smooth=20, bevel=0.002)
    for i in range(8):                                        # a sunk leaf panel on each face, one of them the inspection door
        a = math.radians(45 * i + 22.5)
        ob = p.box((-0.035, -0.006, 0.20), (0.035, 0.006, 0.56), mat, bevel=0.005, segments=2)
        ob.data.transform(Matrix.Rotation(a + math.pi / 2, 4, "Z") @ Matrix.Translation((0, -0.1425, 0)))
    rings = [(0.0, 0.74), (r * 1.55, 0.74), (r * 1.75, 0.765), (r * 1.55, 0.79), (r * 1.25, 0.82), (r * 1.16, 0.86)]
    m = 10
    rings += [(r * (1.10 - 0.30 * i / m), 0.90 + (h - 0.98) * i / m) for i in range(m + 1)]
    rings += [(r * 0.95, h - 0.06), (r * 1.20, h - 0.04), (r * 1.20, h - 0.015), (r * 0.85, h), (0.0, h)]
    ob = p.lathe(rings, mat, sides=48, smooth=40)
    flutes(p, p.objects[-1], 0.89, h - 0.07)
    p.lathe([(r * 0.9, h * 0.44), (r * 1.35, h * 0.44 + 0.02), (r * 1.35, h * 0.44 + 0.045), (r * 0.9, h * 0.44 + 0.065)], mat, sides=32)
    return ob


def still(p, z, h=0.18, r=0.022, mat=PARK):
    """The energy element: a glass finger held by four thin ribs between two collars."""
    for q in (z, z + h):
        p.lathe([(0.0, q - 0.012), (r + 0.020, q - 0.012), (r + 0.024, q), (r + 0.020, q + 0.012), (0.0, q + 0.012)], mat, sides=24)
    p.cylinder((0, 0, z + 0.010), (0, 0, z + h - 0.010), r, "renew_still_glass", sides=24, bevel=0.0)
    for i in range(3):                                        # a thread near the skin of the glass, seen from every side
        a = math.radians(120 * i + 30)
        x, y = math.cos(a) * r, math.sin(a) * r
        p.cylinder((x, y, z + 0.030), (x, y, z + h - 0.030), 0.0018, "renew_still_thread", sides=6, bevel=0.0)
    for i in range(4):
        a = math.radians(90 * i + 45)
        x, y = math.cos(a) * (r + 0.012), math.sin(a) * (r + 0.012)
        p.cylinder((x, y, z), (x, y, z + h), 0.0045, mat, sides=8, bevel=0.0)


def lantern(p, z, k=1.0, hang=False, mat=PARK):
    """Six-sided glazed lantern, foot at z (or hung with its top at z). A warm globe inside, glare shield above it."""
    first = len(p.objects)
    lo, hi, h = 0.115, 0.185, 0.36
    p.lathe([(0.0, 0.0), (0.050, 0.0), (0.060, 0.012), (lo + 0.012, 0.030), (lo + 0.012, 0.048), (0.0, 0.048)], mat, sides=6, smooth=20, bevel=0.0015)
    for i in range(6):
        a, b = math.radians(60 * i), math.radians(60 * i + 60)
        A, B, C, D = [Vector((r * math.cos(t), r * math.sin(t), q)) for r, t, q in ((lo, a, 0.048), (lo, b, 0.048), (hi, b, 0.048 + h), (hi, a, 0.048 + h))]
        nf.bar(p, A, D, 0.014, 0.014, mat)
        p.sheet(lambda u, v, A=A, B=B, C=C, D=D: tuple(A.lerp(B, u).lerp(D.lerp(C, u), v) * 1.0), 1, 1, "renew_glass_shop", (0.15, 0.36), thickness=0.002)
    top = 0.048 + h
    p.lathe([(0.0, top - 0.004), (hi + 0.020, top - 0.004), (hi + 0.026, top + 0.010), (hi + 0.020, top + 0.022), (0.150, top + 0.050), (0.085, top + 0.110), (0.070, top + 0.120), (0.070, top + 0.145),
             (0.090, top + 0.155), (0.050, top + 0.185), (0.018, top + 0.200), (0.012, top + 0.225), (0.022, top + 0.245), (0.012, top + 0.268), (0.0, top + 0.285)], mat, sides=6, smooth=20, bevel=0.0015)
    p.lathe([(0.0, 0.075), (0.030, 0.080), (0.032, 0.11), (0.066, 0.17), (0.075, 0.22), (0.060, 0.275), (0.026, 0.305), (0.0, 0.31)], "renew_lamp_warm", sides=20)
    p.lathe([(0.0, 0.33), (0.11, 0.345), (0.105, 0.352), (0.0, 0.340)], "renew_paint_white", sides=24)
    m = Matrix.Translation((0, 0, z)) @ Matrix.Scale(k, 4)
    if hang:
        m = m @ Matrix.Translation((0, 0, -(top + 0.20)))
    nf.turn(p, p.objects[first:], m)


@piece("kit.renewstreet.lamp_lantern", height_cm=450, light_cm=[0, 0, 416], note="lanes, squares, the lake edge; pivot centre of the post")
def _(p):
    post(p, 3.60)
    still(p, 3.625)
    p.lathe([(0.0, 3.815), (0.032, 3.815), (0.028, 3.86), (0.048, 3.895), (0.050, 3.915), (0.0, 3.915)], PARK, sides=24)
    lantern(p, 3.90, 0.94)
    p.tube([(-0.26, 0, 3.36), (0.26, 0, 3.36)], 0.011, PARK, sides=12)            # ladder bar
    for s in (-1, 1):
        p.lathe([(0.0, -0.02), (0.017, 0.0), (0.0, 0.02)], PARK, sides=12, origin=(s * 0.26, 0, 3.36))
        nf.ribbon(p, nf.spiral(s * 0.105, 3.285, 0.045, 0.012, 90, 1.1 * s, 18), 0.010, 0.012, PARK)


def swan(p, y, z, reach, rise, r, mat=PARK, to=-1):
    """The curved arm: from the post at height z up and over to `reach`, ending in a drop where the lantern hangs."""
    q = [(0, to * reach * (0.5 - 0.5 * math.cos(math.pi * t)) * 1.0, z + rise * math.sin(math.pi * min(1, t * 0.72 + 0.0)) ** 0.8) for t in [i / 18 for i in range(1, 19)]]
    p.tube([(0, 0, z - 0.05), *q], r, mat, sides=14)
    return q[-1]


@piece("kit.renewstreet.lamp_street", restores="kit.street.lamp_post", height_cm=600, light_cm=[0, -90, 545], note="same post line and reach as the old lamp: arm over the road at -Y")
def _(p):
    post(p, 4.95)
    still(p, 4.975)
    p.lathe([(0.0, 5.165), (0.046, 5.165), (0.050, 5.19), (0.036, 5.23), (0.034, 5.36), (0.0, 5.36)], PARK, sides=24)
    x, y, z = swan(p, 0, 5.33, 0.90, 0.56, 0.021)
    p.lathe([(0.0, 5.36), (0.026, 5.36), (0.014, 5.42), (0.024, 5.45), (0.0, 5.50)], PARK, sides=16)
    first = len(p.objects)
    lantern(p, z + 0.02, 0.92, hang=True)
    nf.turn(p, p.objects[first:], Matrix.Translation((0, y, 0)))
    for t, r0 in ((0.24, 0.13), (0.50, 0.08)):                # scrollwork in the plane of the arm
        q = [(0, -a, b) for a, b in nf.spiral(t, 5.52 - 0.10 * t, r0, 0.02, 200, 1.4, 24)]
        p.tube(q, 0.007, PARK, sides=8)


@piece("kit.renewstreet.lamp_avenue", height_cm=800, light_cm=[[0, -115, 700], [0, 115, 700]], note="Chowringhee and Red Road: two arms, along Y")
def _(p):
    post(p, 6.60, 0.078)
    still(p, 6.63, 0.18, 0.026)
    p.lathe([(0.0, 6.825), (0.058, 6.825), (0.062, 6.85), (0.044, 6.90), (0.040, 7.20), (0.055, 7.22), (0.055, 7.25), (0.030, 7.30), (0.016, 7.42), (0.026, 7.46), (0.012, 7.50), (0.0, 7.62)], PARK, sides=24)
    for s in (-1, 1):
        x, y, z = swan(p, 0, 7.05, 1.15, 0.62, 0.024, to=s)
        first = len(p.objects)
        lantern(p, z + 0.02, 1.08, hang=True)
        nf.turn(p, p.objects[first:], Matrix.Translation((0, y, 0)))
        for t, r0 in ((0.30, 0.16), (0.62, 0.10)):
            p.tube([(0, s * a, b) for a, b in nf.spiral(t, 7.26 - 0.10 * t, r0, 0.02, 200, 1.4, 26)], 0.008, PARK, sides=8)


# ------------------------------------------------------------ benches, planters, railings
@piece("kit.renewstreet.bench_180", restores="kit.street.bench_street", seat_cm=45, note="faces -Y; 180 wide")
def _(p):
    for x in (-0.80, 0.0, 0.80):                              # cast ends with a rolled arm
        line = [(0.18, 0.0), (0.155, 0.12), (0.135, 0.30), (0.120, 0.415), (0.165, 0.60), (0.20, 0.80), (0.205, 0.865)]
        for q in ([(x, a, b) for a, b in line], [(x, -0.20, 0.0), (x, -0.165, 0.10), (x, -0.185, 0.27), (x, -0.215, 0.40), (x, -0.20, 0.418), (x, 0.12, 0.412)]):
            p.tube(q, 0.016, PARK, sides=10)
        for y in (-0.20, 0.18):
            p.box((x - 0.035, y - 0.035, 0.0), (x + 0.035, y + 0.035, 0.018), PARK, bevel=0.005)
        if x:
            p.tube([(x, -0.20, 0.41), (x, -0.215, 0.55), (x, -0.19, 0.635), (x, -0.10, 0.655), (x, 0.17, 0.64)], 0.014, PARK, sides=10)
        nf.ribbon(p, nf.spiral(0, 0, 0.085, 0.015, 0, 1.3, 24), 0.010, 0.012, PARK)
        p.objects[-1].data.transform(Matrix.Translation((x, -0.02, 0.27)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    for i in range(6):
        y = -0.205 + i * 0.062
        p.box((-0.90, y, 0.425 - 0.010 * math.sin(math.pi * i / 5)), (0.90, y + 0.052, 0.450 - 0.010 * math.sin(math.pi * i / 5)), "renew_teak_oiled", bevel=0.006, segments=3, grain="x")
    for i in range(5):
        z = 0.535 + i * 0.066
        y = 0.140 + (z - 0.42) * 0.17
        p.box((-0.90, y - 0.025, z), (0.90, y - 0.002, z + 0.054), "renew_teak_oiled", bevel=0.006, segments=3, grain="x", rot=(-10, 0, 0))


@piece("kit.renewstreet.planter_long_200", tile_x=200, seat_cm=45, note="low brick planter whose stone edge is a seat; 90 deep")
def _(p):
    p.box((-0.96, -0.41, -0.10), (0.96, 0.41, 0.39), "renew_brick_edge", bevel=0.004, grain="x")
    path = [(-0.94, -0.39), (0.94, -0.39), (0.94, 0.39), (-0.94, 0.39)]
    nf.sweep(p, path, [(-0.20, 0.385), (0.05, 0.385), (0.06, 0.397), (0.06, 0.435), (0.045, 0.450), (-0.19, 0.450), (-0.20, 0.44)], CUT, closed=True, bevel=0.0)
    p.box((-0.78, -0.23, 0.36), (0.78, 0.23, 0.425), "renew_soil", bevel=0.0)
    for i in range(16):
        x, y = -0.68 + (i % 8) * 0.194 + p.rng.uniform(-0.04, 0.04), (-0.11 if i < 8 else 0.12) + p.rng.uniform(-0.03, 0.03)
        flower = i in (2, 6, 11)
        tuft(p, x, y, 0.42, 0.15, p.rng.uniform(0.35, 0.60) if i >= 8 else p.rng.uniform(0.22, 0.36), 15, "renew_leaf_bougain" if flower else "renew_leaf_herb", p.rng.uniform(0.24, 0.32), "abc")
    trailing(p, ((-0.75, -0.30, 0.46), (0.75, -0.30, 0.46)), 0.16, 20, size=0.20)


@piece("kit.renewstreet.planter_pot", note="a large clay pot for a corner or a shop door")
def _(p):
    p.lathe([(0.0, 0.0), (0.18, 0.0), (0.20, 0.02), (0.27, 0.20), (0.30, 0.36), (0.285, 0.44), (0.285, 0.46), (0.325, 0.475), (0.330, 0.50), (0.320, 0.515), (0.285, 0.515), (0.275, 0.47), (0.0, 0.47)],
            "renew_terracotta", sides=48)
    for z in (0.24, 0.255):
        p.lathe([(0.27 + (z - 0.20) * 0.19, z - 0.004), (0.283 + (z - 0.20) * 0.19, z), (0.27 + (z - 0.20) * 0.19, z + 0.004)], "renew_terracotta", sides=48)
    p.lathe([(0.0, 0.485), (0.28, 0.48)], "renew_soil", sides=32)
    tuft(p, 0, 0, 0.47, 0.24, 0.75, 42, size=0.33, cells="abcd")
    trailing(p, ((-0.24, -0.20, 0.52), (0.24, -0.20, 0.52)), 0.20, 9, size=0.20)


@piece("kit.renewstreet.tree_grille_150", note="150 x 150, 45 opening; level with the paving, 4 deep")
def _(p):
    a, r = 0.75, 0.24
    for s in (-1, 1):
        p.box((-a, s * a - (0.05 if s > 0 else 0), -0.04), (a, s * a + (0.05 if s < 0 else 0), 0.004), "renew_iron_worn", bevel=0.003, grain="x")
        p.box((s * a - (0.05 if s > 0 else 0), -a + 0.05, -0.04), (s * a + (0.05 if s < 0 else 0), a - 0.05, 0.004), "renew_iron_worn", bevel=0.003, grain="y")
    for q in (r, 0.42, 0.60):
        p.lathe([(q, -0.035), (q + 0.022, -0.035), (q + 0.022, 0.003), (q, 0.003)], "renew_iron_worn", sides=64, bevel=0.0)
    for i in range(48):
        t = math.tau * i / 48
        c, s = math.cos(t), math.sin(t)
        far = min(0.70 / max(abs(c), abs(s)), 0.98)
        start = r + 0.01 if i % 2 == 0 else 0.43
        nf.bar(p, (c * start, s * start, -0.012), (c * far, s * far, -0.012), 0.014, 0.028, "renew_iron_worn")
    p.lathe([(0.0, -0.045), (0.76, -0.045)], "renew_soil", sides=32)


@piece("kit.renewstreet.railing_200", tile_x=200, note="park and lake edge: 110 high, spear heads; add railing_post at the ends")
def _(p):
    iron = PARK
    for z, h in ((0.12, 0.014), (0.82, 0.014), (0.96, 0.014)):
        p.box((-1.0, -0.020, z), (1.0, 0.020, z + h), iron, bevel=0.002, grain="x")
    first = len(p.objects)
    p.box((-0.0075, -0.0075, 0.0), (0.0075, 0.0075, 1.02), iron, bevel=0.0015, segments=1, grain="z")
    p.lathe([(0.0, 1.000), (0.013, 1.004), (0.008, 1.020), (0.019, 1.045), (0.010, 1.085), (0.0, 1.115)], iron, sides=8, smooth=30)
    nf.place(p, first, [(-0.9375 + 0.125 * i, 0, 0) for i in range(16)])
    for i in range(16):
        nf.ribbon(p, nf.circle(-0.875 + 0.125 * i if i < 15 else -1.0 + 0.0002, 0.896, 0.052, 18), 0.008, 0.012, iron, closed=True)
    p.box((-0.022, -0.022, 0.0), (0.022, 0.022, 1.0), iron, bevel=0.003, grain="z")
    p.box((-1.0, -0.10, -0.12), (1.0, 0.10, 0.06), CUT, bevel=0.010, segments=3, grain="x")


@piece("kit.renewstreet.railing_post", note="ends and corners of railing_200")
def _(p):
    p.box((-0.10, -0.10, -0.12), (0.10, 0.10, 0.09), CUT, bevel=0.010, segments=3)
    p.lathe([(0.0, 0.09), (0.060, 0.09), (0.060, 0.12), (0.040, 0.15), (0.034, 0.18), (0.032, 1.05), (0.050, 1.07), (0.050, 1.09), (0.030, 1.11), (0.030, 1.13), (0.052, 1.17), (0.046, 1.215), (0.012, 1.24), (0.0, 1.27)], PARK, sides=24)


# ------------------------------------------------------------ small things
@piece("kit.renewstreet.bollard", restores="kit.street.bollard_stone")
def _(p):
    p.lathe([(0.0, -0.10), (0.095, -0.10), (0.095, 0.05), (0.080, 0.07), (0.070, 0.10), (0.058, 0.66), (0.074, 0.68), (0.074, 0.71), (0.058, 0.73), (0.070, 0.775), (0.050, 0.825), (0.0, 0.845)], PARK, sides=32)
    p.lathe([(0.0665, 0.555), (0.0672, 0.555), (0.0650, 0.615), (0.0640, 0.615)], "renew_paint_white", sides=32)


@piece("kit.renewstreet.bin_pair", note="wet and dry: two enamel drums in one iron frame, hooded against rain")
def _(p):
    for s, c in ((-1, "renew_paint_book"), (1, "renew_paint_marigold")):
        x = s * 0.24
        p.lathe([(0.0, 0.16), (0.170, 0.16), (0.178, 0.175), (0.195, 0.74), (0.203, 0.75), (0.203, 0.765), (0.185, 0.765), (0.180, 0.70), (0.0, 0.18)], c, sides=40, origin=(x, 0, 0))
        for z in (0.30, 0.60):
            p.lathe([(0.180 + (z - 0.175) * 0.03, z - 0.012), (0.190 + (z - 0.175) * 0.03, z), (0.180 + (z - 0.175) * 0.03, z + 0.012)], c, sides=40, origin=(x, 0, 0))
        p.lathe([(0.0, 1.02), (0.12, 1.00), (0.21, 0.955), (0.225, 0.935), (0.215, 0.932), (0.0, 1.00)], PARK, sides=40, origin=(x, 0, 0))
        for d in (-1, 1):
            p.cylinder((x + d * 0.19, 0, 0.74), (x + d * 0.17, 0, 0.965), 0.007, PARK, sides=8)
    for x in (-0.45, 0.0, 0.45):
        p.box((x - 0.015, -0.015, 0.0), (x + 0.015, 0.015, 0.80), PARK, bevel=0.003, grain="z")
    p.box((-0.46, -0.012, 0.12), (0.46, 0.012, 0.145), PARK, bevel=0.003, grain="x")


@piece("kit.renewstreet.water_tap", note="drinking water: stone pillar, two brass taps, a basin and a low bowl for birds and dogs; 90 wide")
def _(p):
    p.box((-0.24, 0.02, -0.10), (0.24, 0.30, 1.16), CUT, bevel=0.012, segments=3)
    p.extrude([(-0.29, 1.16), (0.29, 1.16), (0.29, 1.21), (0.0, 1.33), (-0.29, 1.21)], 0.36, CUT, at=-0.02, bevel=0.008)
    p.box((-0.19, 0.008, 0.86), (0.19, 0.03, 1.10), "sign_face", bevel=0.003)
    p.extrude([(-0.40, 0.62), (0.40, 0.62), (0.40, 0.74), (-0.40, 0.74)], 0.34, "renew_marble_white", at=-0.32, bevel=0.012)
    p.box((-0.34, -0.27, 0.715), (0.34, -0.03, 0.7415), "renew_water_bowl", bevel=0.0)
    p.box((-0.24, -0.22, -0.10), (0.24, 0.02, 0.62), CUT, bevel=0.010, segments=3)
    for x in (-0.12, 0.12):
        p.tube([(x, 0.02, 0.96 - 0.12), (x, -0.07, 0.84), (x, -0.105, 0.825), (x, -0.11, 0.79)], 0.011, "renew_brass_hand", sides=12)
        p.cylinder((x, -0.05, 0.84), (x, -0.05, 0.885), 0.006, "renew_brass_hand", sides=10)
        p.box((x - 0.032, -0.056, 0.882), (x + 0.032, -0.044, 0.892), "renew_brass_hand", bevel=0.003)
    p.lathe([(0.0, 0.0), (0.15, 0.0), (0.19, 0.03), (0.21, 0.10), (0.20, 0.115), (0.18, 0.10), (0.15, 0.06), (0.0, 0.05)], CUT, sides=40, origin=(0.50, -0.05, 0))
    p.lathe([(0.0, 0.082), (0.166, 0.082)], "renew_water_bowl", sides=32, origin=(0.50, -0.05, 0))


@piece("kit.renewstreet.cycle_hoop")
def _(p):
    p.tube([(-0.36, 0, -0.10), (-0.36, 0, 0.62), *[(-0.36 * math.cos(math.radians(a)), 0, 0.62 + 0.20 * math.sin(math.radians(a))) for a in range(15, 180, 15)], (0.36, 0, 0.62), (0.36, 0, -0.10)], 0.021, PARK, sides=16)
    p.tube([(-0.36, 0, 0.40), (0.36, 0, 0.40)], 0.013, PARK, sides=12)
    for x in (-0.36, 0.36):
        p.lathe([(0.0, 0.0), (0.055, 0.0), (0.055, 0.010), (0.024, 0.022)], PARK, sides=24, origin=(x, 0, 0))


@piece("kit.renewstreet.safety_disc", note="40 across, 4 mm above the paving; the ring of dark still-glass stays unlit unless the core reports a Gate near")
def _(p):
    p.lathe([(0.0, -0.05), (0.200, -0.05), (0.200, 0.000), (0.192, 0.004), (0.0, 0.004)], "renew_iron_worn", sides=64)
    p.lathe([(0.118, 0.004), (0.118, 0.0065), (0.132, 0.0065), (0.132, 0.004)], "renew_still_glass", sides=64)
    for i in range(24):
        t = math.tau * i / 24
        for r0, r1 in ((0.145, 0.182), (0.030, 0.105)):
            if r0 < 0.1 and i % 2:
                continue
            nf.bar(p, (math.cos(t) * r0, math.sin(t) * r0, 0.0045), (math.cos(t) * r1, math.sin(t) * r1, 0.0045), 0.011, 0.007, "renew_iron_worn")
