"""The small things of the opening bedrooms: shelf, plants, desk set, towel, lamp, bag, pictures, bedside table. Loaded by kit_homeroom."""
import math

from mathutils import Matrix, Vector

import kit_home as H
from kit_home_lib import bend, cloth, ease, lerp, piece, rounded, rrect, spin, sweep, turned, wob
from kit_homeroom import basket, clay_pot, fringe, leaf, pothos, scale_uv

DARK = "wood_dark"


def book_row(p, x, stop, y, z, clear, seed=0):
    last = None
    while x < stop:
        t = p.rng.choice((0.012, 0.016, 0.020, 0.026, 0.032, 0.040))
        h = min(clear, p.rng.choice((0.180, 0.200, 0.215, 0.235)) + p.rng.uniform(-0.004, 0.004))
        cover = p.rng.choice([c for c in H.COVERS if c != last])
        last = cover
        H.book(p, x, y + p.rng.uniform(-0.006, 0.010), z, t, h, 0.135, cover)
        x += t + p.rng.uniform(0.0003, 0.0010)
    return x


@piece("kit.homeroom.shelf_books", pivot="wall plane, underside of the lower board", contact="120 wide, 17 deep")
def _(p):
    """Two dark boards on iron brackets with books, a basket and a plant whose runners hang past the lower board."""
    w, d = 0.60, 0.170
    for z in (0.0, 0.370):
        p.box((-w, -d, z), (w, -0.004, z + 0.024), DARK, bevel=0.004, segments=3, grain="x")
        for s in (-0.48, 0.48):
            p.box((s - 0.014, -0.005, z - 0.16), (s + 0.014, 0.0, z + 0.0), "iron_dark", bevel=0.001)
            p.box((s - 0.014, -d + 0.015, z - 0.0055), (s + 0.014, 0.0, z - 0.0005), "iron_dark", bevel=0.001)
            sweep(p, bend([(s, -0.004, z - 0.145), (s, -d + 0.030, z - 0.008)], 0.01, 2), rrect(0.014, 0.006, 0.002, 2), "iron_dark", up=(1, 0, 0))
    z = 0.0242
    x = book_row(p, -0.200, 0.10, -0.150, z, 0.240)
    H.book(p, x + 0.055, -0.150, z + 0.0055, 0.016, 0.205, 0.130, "home_cotton_ochre", lean=-13.0)
    zz = z
    for j, (t, c) in enumerate(((0.030, "home_cover_navy"), (0.022, "home_paper"), (0.026, "home_cover_olive"), (0.018, "home_cover_maroon"), (0.014, "home_cover_tan"))):
        H.book(p, 0.255 + p.rng.uniform(-0.006, 0.006), -0.155, zz, t, 0.225 - 0.012 * (j % 3), 0.142, c, flat=True, rot=p.rng.uniform(-5, 5))
        zz += t + 0.0003
    clay_pot(p, (0.345, -0.085, zz), 0.036, 0.060)
    for k in range(9):
        a = k * 2.4
        leaf(p, Vector((0.345, -0.085, zz + 0.055)), (math.cos(a), math.sin(a), 0.9), 0.055, 0.25)
    basket(p, (-0.410, -0.085, z), 0.24, 0.14, 0.15)
    z = 0.3942
    clay_pot(p, (-0.330, -0.088, z), 0.078, 0.125)
    pothos(p, (-0.330, -0.088, z + 0.108), [[(0.02, -0.04, 0.05), (0.03, -0.115, 0.04), (0.05, -0.125, -0.15), (0.02, -0.13, -0.75)],
                                            [(-0.03, -0.03, 0.05), (-0.09, -0.110, 0.04), (-0.13, -0.120, -0.10), (-0.10, -0.125, -0.52)],
                                            [(0.05, -0.02, 0.05), (0.14, -0.100, 0.03), (0.17, -0.115, -0.08), (0.20, -0.12, -0.38)]], crown=20 + 14, r=0.11)
    x = book_row(p, 0.02, 0.27, -0.150, z, 0.240, 3)
    basket(p, (0.440, -0.085, z), 0.22, 0.14, 0.13, lid=True)


@piece("kit.homeroom.hanging_planter", pivot="ceiling point", contact="hangs 125")
def _(p):
    p.lathe([(0, 0.0), (0.020, 0.0), (0.020, -0.006), (0, -0.006)], "iron_dark", sides=20)
    p.tube(bend([(0, 0, -0.005), (0, 0, -0.030), (0.016, 0, -0.040), (0.010, 0, -0.060), (-0.006, 0, -0.056)], 0.012, 5), 0.0028, "iron_dark", sides=8)
    z = -0.78
    clay_pot(p, (0, 0, z), 0.088, 0.130)
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        c, s = math.cos(a), math.sin(a)
        p.tube([(0.004 * c, 0.004 * s, -0.052), (0.070 * c, 0.070 * s, -0.46), (0.092 * c, 0.092 * s, z + 0.128), (0.086 * c, 0.086 * s, z + 0.06), (0.020 * c, 0.020 * s, z - 0.012), (0, 0, z - 0.03)], 0.0026, "home_cotton", sides=6)
    rounded(p, (0.010, 0.010, 0.014), 0.009, "home_cotton", at=(0, 0, z - 0.035), step=0.01)
    fringe(p, [(-0.006, 0, z - 0.045), (0.006, 0, z - 0.045)], 0.07, every=0.002)
    pothos(p, (0, 0, z + 0.115), [[(0.05, 0.0, 0.05), (0.12, 0.02, 0.03), (0.135, 0.02, -0.15), (0.11, 0.02, -0.46)],
                                  [(-0.05, -0.02, 0.05), (-0.115, -0.05, 0.02), (-0.13, -0.05, -0.12), (-0.12, -0.05, -0.36)],
                                  [(0.0, -0.05, 0.05), (0.02, -0.120, 0.02), (0.03, -0.130, -0.16), (0.0, -0.12, -0.58)]], crown=20 + 14, r=0.12)


def jar_of_pencils(p, at, r, h, n):
    x, y, z = at
    p.lathe([(0, 0), (r, 0), (r, h * 0.86), (r * 0.86, h * 0.92), (r * 0.86, h), (r * 0.80, h), (r * 0.80, h * 0.92), (r * 0.93, h * 0.85), (r * 0.93, 0.006), (0, 0.006)], "home_enamel_blue" if n < 7 else "terracotta", sides=32, origin=at)
    for k in range(n):
        a = k * 2.399 + 0.5
        c, s = math.cos(a), math.sin(a)
        ln = p.rng.uniform(0.145, 0.180)
        q0 = Vector((x - r * 0.4 * c, y - r * 0.4 * s, z + 0.010))
        q1 = q0 + (Vector((r * 1.0 * c, r * 1.0 * s, h)).normalized() * ln)
        m = p.rng.choice(("home_cotton_ochre", "home_plastic_red", "home_plastic_blue", "wood_pale", "home_cover_navy", "home_cover_olive"))
        p.cylinder(q0, q1, 0.0037, m, sides=6, bevel=0.0)
        p.cylinder(q1, q1 + (q1 - q0).normalized() * 0.013, 0.0037, "wood_pale", radius_top=0.0007, sides=6, bevel=0.0)


@piece("kit.homeroom.desk_set", pivot="desk top, centre; the sitter at -Y")
def _(p):
    # A closed laptop a little askew, a notebook with a pencil on it.
    n = len(p.objects)
    rounded(p, (0.165, 0.115, 0.0062), 0.0055, "home_aluminium", at=(0, 0, 0.0070), step=(0.04, 0.04, 0.01), k=3)
    rounded(p, (0.165, 0.115, 0.0036), 0.0034, "home_aluminium", at=(0, 0, 0.0172), step=(0.04, 0.04, 0.01), k=3)
    p.move(list(p.objects)[n:], (0.02, -0.055, 0), rot_z=4)
    n = len(p.objects)
    p.box((-0.075, -0.105, 0.0), (0.075, 0.105, 0.0015), "home_cover_maroon", bevel=0.0006)
    p.box((-0.073, -0.103, 0.0015), (0.073, 0.103, 0.0125), "home_paper", bevel=0.0)
    p.box((-0.075, -0.105, 0.0125), (0.075, 0.105, 0.0142), "home_cover_maroon", bevel=0.0006)
    p.cylinder((-0.06, -0.05, 0.0180), (0.07, 0.04, 0.0180), 0.0037, "home_cotton_ochre", sides=6, bevel=0.0)
    p.move(list(p.objects)[n:], (-0.300, -0.080, 0), rot_z=-11)
    jar_of_pencils(p, (-0.585, 0.105, 0), 0.040, 0.105, 9)
    jar_of_pencils(p, (-0.490, 0.145, 0), 0.032, 0.090, 5)
    # A mug with a small painted flower, a steel bottle, a lidded basket and the alarm clock.
    prof = [(0, 0), (0.036, 0), (0.038, 0.003), (0.0385, 0.086), (0.0375, 0.088), (0.0360, 0.086), (0.0355, 0.006), (0, 0.006)]
    p.lathe(prof, "home_enamel", sides=36, origin=(-0.420, -0.175, 0))
    p.lathe([(0, 0.070), (0.0352, 0.070)], "home_leather", sides=28, origin=(-0.420, -0.175, 0))
    p.tube(bend([(-0.4555, -0.187, 0.070), (-0.487, -0.197, 0.066), (-0.487, -0.197, 0.026), (-0.4555, -0.187, 0.020)], 0.022, 6), 0.0046, "home_enamel", sides=10)
    for k in range(6):
        a = math.tau * k / 6
        cx, cz = -0.400 + 0.0125 * math.cos(a), 0.046 + 0.0125 * math.sin(a)
        ang = math.asin(max(-1, min(1, (cx + 0.420) / 0.0387)))
        q = Vector((-0.420 + 0.0389 * math.sin(ang), -0.175 - 0.0389 * math.cos(ang), cz))
        p.cylinder(q, q + Vector((math.sin(ang), -math.cos(ang), 0)) * 0.0006, 0.0062, "home_cover_navy", sides=12, bevel=0.0)
    p.lathe([(0, 0), (0.035, 0), (0.036, 0.003), (0.036, 0.195), (0.030, 0.212), (0.0235, 0.218), (0.0235, 0.226), (0.0265, 0.228), (0.0265, 0.262), (0.024, 0.266), (0, 0.267)], "steel_bare", sides=40, origin=(0.585, 0.060, 0))
    n = len(p.objects)
    r = 0.075
    for j in range(8):
        rr = r * (1 + 0.05 * math.sin(math.pi * j / 7))
        p.tube([(rr * math.cos(math.tau * i / 32), rr * math.sin(math.tau * i / 32), 0.006 + j * 0.0105 + 0.0016 * (1 if (i + j) % 2 else -1)) for i in range(32)], 0.0058, "homeroom_reed", sides=6, closed=True)
    p.cylinder((0, 0, 0.0), (0, 0, 0.084), r * 0.95, "homeroom_reed", sides=28)
    for j in range(7):
        rr = r * 1.06 * (1 - j / 7.2)
        p.tube([(rr * math.cos(math.tau * i / 32), rr * math.sin(math.tau * i / 32), 0.092 + 0.0022 * j) for i in range(32)], 0.0060, "homeroom_reed", sides=6, closed=True)
    p.move(list(p.objects)[n:], (0.420, 0.060, 0))
    n = len(p.objects)
    for s in (-1, 1):
        p.tube([(s * 0.020, 0.0, 0.012), (s * 0.030, 0.004, 0.0)], 0.003, "brass", sides=8)
    ob = p.lathe([(0, 0.018), (0.040, 0.018), (0.043, 0.014), (0.043, -0.012), (0.039, -0.017), (0.036, -0.0150), (0, -0.0150)], "homeroom_green", sides=40)
    spin(p, ob, (0, 0, 0), "X", 90)
    p.move(ob, (0, 0, 0.052))
    ob = p.lathe([(0, -0.0156), (0.0355, -0.0156), (0.0355, -0.0150), (0, -0.0150)], "sign_face", sides=36)
    spin(p, ob, (0, 0, 0), "X", 90)
    p.move(ob, (0, 0, 0.052))
    k = -0.0165 if True else 0
    y = 0.0163
    for a, ln in ((220, 0.018), (45, 0.027)):
        c, s = math.sin(math.radians(a)), math.cos(math.radians(a))
        for yy in (y, -y):
            p.tube([(0, yy, 0.052), (c * ln, yy, 0.052 + s * ln)], 0.0009, "iron_dark", sides=5)
    del k
    p.move(list(p.objects)[n:], (0.270, 0.150, 0), rot_z=188)


@piece("kit.homeroom.gamcha_chair", pivot="as kit.home.desk_chair", contact="over the back rail at 90")
def _(p):
    """The thin checked towel thrown over the chair's back (the back is at +Y)."""
    top, y = 0.905, 0.200

    def fn(u, v):
        s = (v - 0.52) * 0.98
        x = lerp(-0.120, 0.150, u) * (1 - 0.18 * min(1, abs(s) * 2)) + 0.015 * wob(s * 2.5, seed=3) + 0.05 * s
        r = 0.022
        fold = 0.011 * math.sin(u * 13 + 1.2 * wob(s * 2, seed=5)) * min(1.0, abs(s) / 0.12)
        if abs(s) < r * math.pi / 2:
            a = s / r
            return (x, y + (r + 0.004) * math.sin(a), top - r + (r + 0.006) * math.cos(a))
        side = 1 if s > 0 else -1
        d = abs(s) - r * math.pi / 2
        lean = 0.10 * d if side > 0 else -0.16 * d
        return (x, y + side * (r + 0.006) + fold * (1 if side > 0 else 0.8) + (lean if side > 0 else 0.02 * d), top - r - d)
    cloth(p, fn, 40, 90, "homeroom_gamcha", (1.0, 1.0), 0.0022)
    fringe(p, [Vector(fn(i / 28, 0.0)) for i in range(29)], 0.034)
    fringe(p, [Vector(fn(i / 28, 1.0)) for i in range(29)], 0.034)


@piece("kit.homeroom.wall_lamp", pivot="wall plane, middle of the lamp", contact="15 x 15, 7 deep")
def _(p):
    p.box((-0.060, -0.022, -0.060), (0.060, 0.0, 0.060), "plastic_white", bevel=0.006, segments=3)
    rounded(p, (0.078, 0.026, 0.078), 0.022, "homeroom_lamp", at=(0, -0.044, 0), step=0.02, k=5)


@piece("kit.homeroom.hooks_tote", pivot="wall plane, middle of the rail", contact="rail 40 wide; the bag hangs 75")
def _(p):
    p.box((-0.20, -0.018, -0.035), (0.20, 0.0, 0.035), DARK, bevel=0.005, segments=3, grain="x")
    for x in (-0.14, -0.045, 0.05, 0.145):
        p.tube(bend([(x, -0.016, 0.004), (x, -0.045, -0.006), (x, -0.062, 0.022)], 0.018, 6), 0.0036, "iron_dark", sides=8)
        rounded(p, (0.0055, 0.0055, 0.0055), 0.0054, "iron_dark", at=(x, -0.063, 0.024), step=0.004)
    # The tote: printed madder cloth, soft, its two leather straps over one hook.
    cx = 0.05

    def shape(q):
        t = (0.175 - q.z) / 0.35
        q.x *= 1 - 0.10 * (1 - t) + 0.012 * wob(q.z * 3, seed=2)
        q.y = q.y * (0.35 + 0.95 * ease(t)) + 0.008 * wob(q.x * 4, q.z * 4, seed=4)
        return q
    n = len(p.objects)
    rounded(p, (0.165, 0.050, 0.175), 0.028, "homeroom_kantha", at=(0, 0, 0), step=0.02, k=4, shape=shape)
    for o in list(p.objects)[n:]:
        scale_uv(o, 1.5, 1.7, 0.2, 0.2)
    p.move(list(p.objects)[n:], (cx, -0.062, -0.545))
    for s in (-1, 1):
        sweep(p, bend([(cx - 0.080, -0.062 + s * 0.026, -0.435), (cx - 0.055, -0.062 + s * 0.012, -0.22), (cx - 0.004, -0.055, -0.004), (cx + 0.004, -0.055, -0.004), (cx + 0.055, -0.062 + s * 0.012, -0.22), (cx + 0.080, -0.062 + s * 0.026, -0.435)], 0.03, 5),
              rrect(0.004, 0.022, 0.0015, 2), "home_leather", up=(0, -1, 0))


def picture(p, w, h, cell, crop=(0.0, 0.0, 1.0, 1.0), mat="wood_dark"):
    """A framed picture; cell is its quarter of the art sheet: column, row from the top."""
    k = 0.013
    a, b = w / 2, h
    prof = [(-0.013, 0.0), (0.013, 0.0), (0.013, 0.012), (0.009, 0.018), (0.002, 0.019), (-0.006, 0.013), (-0.013, 0.010)]
    sweep(p, [(-a + k, -0.002, k), (a - k, -0.002, k), (a - k, -0.002, b - k), (-a + k, -0.002, b - k)], prof, mat, up=(0, -1, 0), closed=True, mitre=True, smooth=30)
    p.box((-a + 0.010, -0.0050, 0.010), (a - 0.010, 0.0, b - 0.010), "wood_pale", bevel=0.001)
    m = 0.030 if w < 0.5 else 0.042
    for lo, hi in (((-a + 0.018, 0.018), (a - 0.018, m + 0.012)), ((-a + 0.018, b - m - 0.012), (a - 0.018, b - 0.018)), ((-a + 0.018, m + 0.012), (-a + m + 0.012, b - m - 0.012)), ((a - m - 0.012, m + 0.012), (a - 0.018, b - m - 0.012))):
        p.box((lo[0], -0.0085, lo[1]), (hi[0], -0.0045, hi[1]), "home_paper", bevel=0.0008)
    x0, x1, z0, z1 = -a + m + 0.010, a - m - 0.010, m + 0.010, b - m - 0.010
    ob = p.sheet(lambda u, v: (lerp(x0, x1, u), -0.0062, lerp(z0, z1, v)), 2, 2, "homeroom_art", (1, 1))
    c0, r0 = cell[0] * 0.5, 0.5 - cell[1] * 0.5
    scale_uv(ob, 0.5 * (crop[2] - crop[0]), 0.5 * (crop[3] - crop[1]), c0 + 0.5 * crop[0], r0 + 0.5 * crop[1])
    for poly in ob.data.polygons:
        if poly.normal.y > 0:
            ob.data.flip_normals()
            break


@piece("kit.homeroom.picture_flower", pivot="wall plane, bottom centre", contact="42 x 54")
def _(p):
    picture(p, 0.42, 0.54, (0, 0), (0.14, 0.02, 0.88, 0.98))


@piece("kit.homeroom.picture_dome", pivot="wall plane, bottom centre", contact="46 x 56")
def _(p):
    picture(p, 0.46, 0.56, (1, 0), (0.02, 0.02, 0.98, 0.98), mat="teak")


@piece("kit.homeroom.picture_river", pivot="wall plane, bottom centre", contact="62 x 46")
def _(p):
    picture(p, 0.62, 0.46, (0, 1), (0.0, 0.10, 1.0, 0.86))


@piece("kit.homeroom.picture_child", pivot="wall plane, bottom centre", contact="a sheet of paper 30 x 30 held by four pins")
def _(p):
    ob = p.sheet(lambda u, v: (lerp(-0.15, 0.15, u), -0.002 - 0.010 * max(0, v - 0.75) * 4 * u * u - 0.008 * max(0, 0.2 - v) * 5 * (1 - u) ** 2, lerp(0, 0.30, v)), 14, 14, "homeroom_art", (1, 1), thickness=0.0006)
    scale_uv(ob, 0.5, 0.5, 0.5, 0.0)
    for x, z, m in ((-0.138, 0.288, "home_plastic_red"), (0.10, 0.288, "home_plastic_blue"), (-0.10, 0.014, "home_plastic_red"), (0.138, 0.014, "home_plastic_blue")):
        p.cylinder((x, 0, z), (x, -0.009, z), 0.0055, m, sides=14, bevel=0.0015)


@piece("kit.homeroom.nightstand", pivot="floor centre", contact="28 x 32, top 50; a tin box and a photograph on it")
def _(p):
    w, d, h = 0.140, 0.160, 0.500
    for x in (-w, w - 0.018):
        p.box((x, -d + 0.008, 0.0), (x + 0.018, d, h - 0.018), "teak", bevel=0.003, grain="z")
    p.box((-w - 0.006, -d - 0.004, h - 0.020), (w + 0.006, d, h), "teak", bevel=0.005, segments=3, grain="x")
    p.box((-w + 0.018, d - 0.012, 0.05), (w - 0.018, d - 0.004, h - 0.02), "teak", bevel=0.001, grain="z")
    for z in (0.055, 0.285):
        p.box((-w + 0.018, -d + 0.012, z), (w - 0.018, d - 0.012, z + 0.014), "teak", bevel=0.002, grain="x")
    H.drawer_front(p, -w + 0.020, w - 0.020, 0.312, 0.474, -d + 0.004, "teak", knobs=1)
    zz = 0.0692
    for t, c in ((0.030, "home_cover_olive"), (0.022, "home_cover_maroon"), (0.026, "home_cover_tan")):
        H.book(p, -0.095, -0.120, zz, t, 0.190, 0.140, c, flat=True, rot=p.rng.uniform(-6, 6))
        zz += t + 0.0003
    # The tin box, its lid pressed with a border, and a small framed photograph turned to the bed.
    p.box((-0.115, -0.060, h), (0.015, 0.100, h + 0.062), "home_cover_maroon", bevel=0.007, segments=3)
    p.box((-0.118, -0.063, h + 0.056), (0.018, 0.103, h + 0.074), "home_plastic_red", bevel=0.006, segments=3)
    p.box((-0.095, -0.040, h + 0.0738), (-0.005, 0.080, h + 0.0765), "brass", bevel=0.001)
    n = len(p.objects)
    picture(p, 0.110, 0.145, (0, 1), (0.25, 0.2, 0.75, 0.9))
    for o in list(p.objects)[n:]:
        o.data.transform(Matrix.Translation((0.080, 0.045, h + 0.001)) @ Matrix.Rotation(math.radians(14), 4, "Z") @ Matrix.Rotation(math.radians(-9), 4, "X"))


@piece("kit.homeroom.basket_stool", pivot="floor centre", contact="42 across, 40 high")
def _(p):
    r, h = 0.200, 0.36
    n = 30
    for j in range(n):
        t = j / (n - 1)
        rr = r * (0.90 + 0.14 * math.sin(math.pi * (0.15 + 0.8 * t)))
        p.tube([(rr * math.cos(math.tau * i / 44), rr * math.sin(math.tau * i / 44), 0.008 + t * (h - 0.012) + 0.0022 * (1 if (i + j) % 2 else -1)) for i in range(44)], 0.0074, "homeroom_reed", sides=6, closed=True)
    p.cylinder((0, 0, 0), (0, 0, h), r * 0.93, "homeroom_reed", sides=36)
    for j in range(14):
        rr = r * 1.07 * (1 - j / 14.4)
        p.tube([(rr * math.cos(math.tau * i / 44), rr * math.sin(math.tau * i / 44), h + 0.012 + 0.0020 * j + 0.0016 * (1 if (i // 2 + j) % 2 else -1)) for i in range(44)], 0.0078, "homeroom_reed", sides=6, closed=True)
    p.tube(bend([(-0.05, 0, h + 0.036), (-0.04, 0, h + 0.075), (0.04, 0, h + 0.075), (0.05, 0, h + 0.036)], 0.03, 6), 0.006, "homeroom_reed", sides=8)


@piece("kit.homeroom.plant_pot", pivot="base centre", contact="36 high")
def _(p):
    clay_pot(p, (0, 0, 0), 0.080, 0.135)
    pothos(p, (0, 0, 0.116), [[(0.03, -0.03, 0.05), (0.09, -0.10, 0.02), (0.11, -0.115, -0.09)]], crown=22 + 14, r=0.13)
