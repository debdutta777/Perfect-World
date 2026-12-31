"""The rest of the opening homes: kitchen shelf and vessels, the children's home's hall and common room, floor cloths, towels, and
the things that better-off households have.

    blender -b --factory-startup --python build_kit.py -- --modules kit_homemore --out D:\\PWWork\\artlab\\fbx\\homeroom

Pieces belong to the family kit.homeroom (kit_homeroom.py). Sizes follow the boxes of PerfectWorldLaneHomeFurniture.cpp and of the
table in PerfectWorldLaneCareInterior.h. Fronts look to -Y; wall pieces have the wall plane at y = 0."""
import math

from mathutils import Matrix, Vector

import pwkit

_before = dict(pwkit.PIECES)
import kit_homeroom as R  # noqa: E402
pwkit.PIECES.clear()
pwkit.PIECES.update(_before)

import kit_home as H  # noqa: E402
from kit_home_lib import bend, cloth, ease, lerp, piece, rounded, rrect, spin, sweep, turned, wob  # noqa: E402
from kit_homeroom import basket, clay_pot, fringe, leaf, pothos, scale_uv  # noqa: E402
from kit_homeroom_b import book_row, jar_of_pencils, picture  # noqa: E402

DARK, STEEL, BRASS = "wood_dark", "steel_bare", "homeroom_brass"


def group(p, fn, at, rot=0.0):
    """Runs fn and moves everything it made."""
    n = len(p.objects)
    fn()
    p.move(list(p.objects)[n:], at, rot_z=rot)


def blob(p, at, r, mat, squash=0.8, seed=0.0, stem=None):
    x, y, z = at
    n = 9
    prof = [(0, 0)] + [(r * math.sin(math.pi * k / n) * (1 + 0.05 * math.sin(k * 1.7 + seed)), r * squash * (1 - math.cos(math.pi * k / n))) for k in range(1, n)] + [(0, 2 * r * squash)]
    p.lathe(prof, mat, sides=20, origin=(x, y, z))
    if stem:
        p.cylinder((x, y, z + 2 * r * squash - 0.002), (x + 0.003, y, z + 2 * r * squash + 0.012), 0.0025, stem, sides=8)


def tin(p, x, y, z, r, h, mat=STEEL):
    """A round steel storage tin with a rolled rim and a domed lid."""
    p.lathe([(0, 0), (r * 0.97, 0), (r, 0.003), (r, h * 0.80), (r * 1.025, h * 0.805), (r * 1.025, h * 0.93), (r * 0.98, h * 0.955), (r * 0.5, h * 0.985), (0, h * 0.99)], mat, sides=36, origin=(x, y, z))
    p.lathe([(0, 0), (0.007, 0), (0.005, 0.006), (0.010, 0.012), (0.008, 0.018), (0, 0.020)], mat, sides=16, origin=(x, y, z + h * 0.985))


def glass_jar(p, x, y, z, r, h, fill, lid="home_plastic_red"):
    p.lathe([(0, 0.004), (r * 0.93, 0.004), (r * 0.93, h * 0.62), (0, h * 0.64)], fill, sides=28, origin=(x, y, z))
    p.lathe([(0, 0), (r, 0), (r, h * 0.76), (r * 0.72, h * 0.84), (r * 0.72, h * 0.90)], "homeroom_glass", sides=32, origin=(x, y, z))
    p.lathe([(0, 0), (r * 0.80, 0), (r * 0.82, 0.002), (r * 0.82, h * 0.13), (r * 0.76, h * 0.15), (0, h * 0.15)], lid, sides=28, origin=(x, y, z + h * 0.86))


@piece("kit.homeroom.kitchen_shelf", pivot="wall plane, underside of the board, middle", contact="300 wide, 15 deep, board 0 to 3")
def _(p):
    """A long teak board on iron brackets: steel tins from large to small, jars of rice and lentils, cups on hooks, ladles below."""
    w = 1.50
    p.box((-w, -0.150, 0.0), (w, -0.002, 0.030), "teak", bevel=0.004, segments=3, grain="x")
    p.box((-w, -0.012, 0.0302), (w, -0.001, 0.055), "teak", bevel=0.002, grain="x")
    for x in (-1.30, -0.43, 0.43, 1.30):
        p.box((x - 0.013, -0.006, -0.150), (x + 0.013, 0.0, 0.0), "iron_dark", bevel=0.001)
        p.box((x - 0.013, -0.138, -0.0055), (x + 0.013, 0.0, -0.0004), "iron_dark", bevel=0.001)
        sweep(p, bend([(x, -0.004, -0.135), (x, -0.120, -0.006)], 0.01, 2), rrect(0.013, 0.006, 0.002, 2), "iron_dark", up=(1, 0, 0))
    z = 0.0304
    x = -1.42
    for r, h in ((0.064, 0.190), (0.060, 0.172), (0.055, 0.150), (0.050, 0.132), (0.045, 0.112)):
        tin(p, x + r, -0.082, z, r, h)
        x += 2 * r + 0.012
    for k, (fill, lid) in enumerate((("homeroom_rice", "home_plastic_red"), ("homeroom_lentil", "home_plastic_red"), ("homeroom_mango", "home_aluminium"), ("homeroom_lime", "home_aluminium"))):
        glass_jar(p, -0.700 + 0.128 * k, -0.080, z, 0.050, 0.165 if k < 2 else 0.140, fill, lid)
    basket(p, (-0.070, -0.080, z), 0.22, 0.115, 0.105)
    for k, (dx, m) in enumerate(((-0.05, "homeroom_onion"), (0.0, "homeroom_potato"), (0.05, "homeroom_onion"))):
        blob(p, (-0.070 + dx, -0.080 + 0.01 * (k % 2), z + 0.068), 0.030, m, 0.85, k)
    clay_pot(p, (0.180, -0.080, z), 0.058, 0.100)
    pothos(p, (0.180, -0.080, z + 0.086), [[(0.03, -0.04, 0.04), (0.07, -0.085, 0.01), (0.09, -0.095, -0.12), (0.07, -0.09, -0.36)], [(-0.02, -0.04, 0.04), (-0.05, -0.085, 0.0), (-0.04, -0.09, -0.20)]], crown=22, r=0.08)
    for k in range(6):                                             # plates standing in a wire rack
        px = 0.36 + 0.030 * k
        ob = p.lathe([(0, 0.0), (0.062, 0.0), (0.084, 0.012), (0.088, 0.013), (0.088, 0.015), (0.082, 0.0145), (0.061, 0.0022), (0, 0.0022)], STEEL if k % 3 else "home_enamel", sides=36)
        spin(p, ob, (0, 0, 0), "Y", 82)
        p.move(ob, (px, -0.078, z + 0.094))
    for y in (-0.125, -0.030):
        p.tube([(0.335, y, z + 0.004), (0.555, y, z + 0.004)], 0.0025, STEEL, sides=8)
        p.tube([(0.335, y, z + 0.052), (0.555, y, z + 0.052)], 0.0022, STEEL, sides=8)
        for q in (0.335, 0.445, 0.555):
            p.tube([(q, y, z + 0.002), (q, y, z + 0.053)], 0.0022, STEEL, sides=8)
    tin(p, 0.665, -0.080, z, 0.058, 0.150, "home_enamel_blue")
    tin(p, 0.790, -0.080, z, 0.050, 0.128, "home_enamel_blue")
    # The round spice box, and small jars in front of nothing in particular.
    p.lathe([(0, 0), (0.066, 0), (0.068, 0.002), (0.068, 0.045), (0.070, 0.046), (0.070, 0.060), (0.060, 0.066), (0, 0.068)], STEEL, sides=40, origin=(0.930, -0.080, z))
    for k, f in enumerate(("homeroom_mango", "homeroom_lentil", "home_leather", "homeroom_rice")):
        glass_jar(p, 1.050 + 0.074 * k, -0.072 - 0.012 * (k % 2), z, 0.030, 0.094, f, "home_aluminium")
    book_row(p, 1.335, 1.455, -0.145, z, 0.205, 5)
    # Hooks under the board: cups at one end, ladles, a slotted spoon and a sieve at the other.
    for k in range(5):
        x = -1.18 + 0.105 * k
        p.tube(bend([(x, -0.085, 0.001), (x, -0.085, -0.012), (x, -0.105, -0.022), (x, -0.105, -0.006)], 0.007, 4), 0.0016, BRASS, sides=6)
        c = ("home_enamel", "home_enamel_blue", "home_enamel", "terracotta", "home_enamel")[k]
        n = len(p.objects)
        p.lathe([(0, 0), (0.030, 0), (0.033, 0.004), (0.037, 0.070), (0.0355, 0.071), (0.0315, 0.007), (0, 0.006)], c, sides=28)
        p.tube(bend([(0.0355, 0, 0.056), (0.063, 0, 0.052), (0.061, 0, 0.020), (0.034, 0, 0.014)], 0.016, 5), 0.0036, c, sides=8)
        obs = list(p.objects)[n:]
        spin(p, obs, (0, 0, 0), "Y", -98)
        p.move(obs, (x + 0.036, -0.105, -0.088), rot_z=p.rng.uniform(-16, 16))
    for k, x in enumerate((0.62, 0.72, 0.82, 0.95)):
        y = -0.030
        p.tube(bend([(x, y, 0.001), (x, y, -0.010), (x, y - 0.018, -0.020), (x, y - 0.018, -0.004)], 0.006, 4), 0.0016, BRASS, sides=6)
        ln = (0.27, 0.25, 0.28, 0.22)[k]
        t = p.rng.uniform(-2, 2)
        n = len(p.objects)
        sweep(p, [(0, 0, 0.0), (0, 0.001, -ln * 0.5), (0, 0.004, -ln)], rrect(0.012, 0.0022, 0.001, 2), STEEL, up=(0, -1, 0))
        if k == 3:
            p.tube([(0.052 * math.cos(math.tau * i / 28), 0.004, -ln - 0.050 + 0.052 * math.sin(math.tau * i / 28)) for i in range(28)], 0.003, STEEL, sides=8, closed=True)
            for i in range(-4, 5):
                q = 0.050 * math.sqrt(max(0, 1 - (i / 4.6) ** 2))
                p.tube([(i * 0.011, 0.004, -ln - 0.050 - q), (i * 0.011, -0.012, -ln - 0.050), (i * 0.011, 0.004, -ln - 0.050 + q)], 0.0007, STEEL, sides=4)
                p.tube([(-q, 0.004, -ln - 0.050 + i * 0.011), (0, -0.012, -ln - 0.050 + i * 0.011), (q, 0.004, -ln - 0.050 + i * 0.011)], 0.0007, STEEL, sides=4)
        else:
            r = (0.040, 0.044, 0.036)[k]
            ob = p.lathe([(0, 0), (r * 0.6, 0.005), (r * 0.92, 0.016), (r, 0.028), (r * 0.97, 0.028), (r * 0.88, 0.017), (r * 0.56, 0.0075), (0, 0.003)], STEEL, sides=28)
            spin(p, ob, (0, 0, 0), "X", 78)
            p.move(ob, (0, 0.012, -ln - r * 0.9))
        obs = list(p.objects)[n:]
        for o in obs:
            o.data.transform(Matrix.Translation((x, y - 0.018, -0.018)) @ Matrix.Rotation(math.radians(t), 4, "Y"))


@piece("kit.homeroom.kettle_brass", pivot="base centre", contact="22 across, 24 high with its handle")
def _(p):
    p.lathe([(0, 0), (0.070, 0), (0.078, 0.004), (0.094, 0.040), (0.096, 0.072), (0.082, 0.108), (0.055, 0.128), (0.046, 0.131), (0.046, 0.136), (0, 0.136)], BRASS, sides=48)
    p.lathe([(0, 0), (0.048, 0), (0.049, 0.003), (0.040, 0.012), (0.016, 0.021), (0.007, 0.024), (0.006, 0.030), (0.013, 0.037), (0.011, 0.046), (0, 0.049)], BRASS, sides=36, origin=(0, 0, 0.1355))
    sweep(p, bend([(0.080, 0, 0.050), (0.120, 0, 0.066), (0.142, 0, 0.128)], 0.05, 8), [(0.017 * math.cos(math.tau * i / 14), 0.017 * math.sin(math.tau * i / 14)) for i in range(14)], BRASS, up=(0, 1, 0), grow=lambda t: 1.0 - 0.52 * t)
    p.tube(bend([(-0.066, 0, 0.118), (-0.084, 0, 0.205), (0.0, 0, 0.250), (0.084, 0, 0.205), (0.066, 0, 0.118)], 0.06, 8), 0.0052, BRASS, sides=12)
    p.tube(bend([(-0.046, 0, 0.236), (0.0, 0, 0.252), (0.046, 0, 0.236)], 0.05, 6), 0.0115, DARK, sides=16)


@piece("kit.homeroom.veg_basket", pivot="base centre", contact="46 x 32, 20 high")
def _(p):
    """A shallow reed basket of the morning's shopping: aubergines, potatoes, onions, limes and a gourd."""
    basket(p, (0, 0, 0), 0.44, 0.30, 0.095)
    rng = p.rng
    for k in range(9):
        blob(p, (-0.150 + 0.050 * (k % 3) + rng.uniform(-0.008, 0.008), -0.075 + 0.060 * (k // 3), 0.045 + 0.020 * (k % 2)), rng.uniform(0.026, 0.033), "homeroom_potato", 0.82, k)
    for k in range(7):
        blob(p, (0.010 + 0.056 * (k % 3) + rng.uniform(-0.006, 0.006), -0.090 + 0.056 * (k // 3), 0.045 + 0.018 * (k % 2)), rng.uniform(0.027, 0.032), "homeroom_onion", 0.88, k, "home_cotton")
    for k in range(5):
        blob(p, (0.155 + 0.020 * (k % 2), -0.095 + 0.042 * k, 0.060), 0.021, "homeroom_lime", 0.95, k)
    for k, (x, y, a) in enumerate(((-0.02, 0.085, 10), (0.03, 0.050, -14), (0.05, 0.105, 4))):
        n = len(p.objects)
        ob = p.lathe([(0, 0), (0.018, 0.004), (0.034, 0.030), (0.037, 0.060), (0.030, 0.110), (0.021, 0.150), (0.016, 0.168), (0, 0.172)], "homeroom_aubergine", sides=24)
        p.lathe([(0.019, 0.158), (0.021, 0.166), (0.010, 0.178), (0.005, 0.200), (0, 0.202)], "homeroom_lime", sides=10)
        obs = list(p.objects)[n:]
        spin(p, obs, (0, 0, 0), "Y", 84)
        p.move(obs, (x - 0.08, y, 0.105 + 0.012 * k), rot_z=a)
        del ob


def floor_cloth(p, w, d, mat, uv, tassel=0.0, thick=0.007):
    """A flat-woven cloth on the floor: it lies truly flat but for soft edges, so nothing standing on it floats."""
    def fn(u, v):
        x, y = lerp(-w / 2, w / 2, u), lerp(-d / 2, d / 2, v)
        x += 0.006 * wob(y, f=2.2, seed=4) * (abs(u - 0.5) * 2) ** 6
        y += 0.006 * wob(x, f=1.8, seed=9) * (abs(v - 0.5) * 2) ** 6
        lift = 0.0030 * max(0.0, wob(x, y, f=1.6, seed=2)) * (1 - (abs(u - 0.5) * 2) ** 4)
        return (x, y, thick * 0.5 + 0.0006 + lift)
    nu, nv = max(8, int(w / 0.05)), max(8, int(d / 0.05))
    cloth(p, fn, nu, nv, mat, uv, thick)
    if tassel:
        for s in (0, 1):
            for i in range(int(d / 0.013)):
                q = Vector(fn(s, (i + 0.5) / int(d / 0.013)))
                q.z = 0.003
                e = p.rng.uniform(-0.006, 0.006)
                k = -1 if s == 0 else 1
                p.tube([q, q + Vector((k * tassel * 0.5, e * 0.4, 0)), q + Vector((k * tassel * p.rng.uniform(0.85, 1.05), e, -0.0012))], 0.0016, "home_cotton", sides=4)


@piece("kit.homeroom.durrie_hall", pivot="floor centre", contact="290 x 180 (long side across), 0.8 high")
def _(p):
    floor_cloth(p, 2.82, 1.78, "homeroom_durrie", (1.0, 1.0), tassel=0.035)


@piece("kit.homeroom.durrie_dining", pivot="floor centre", contact="240 x 180, 0.8 high")
def _(p):
    floor_cloth(p, 2.32, 1.78, "homeroom_durrie", (1.0, 1.0), tassel=0.035)


@piece("kit.homeroom.rug_jute", pivot="floor centre", contact="300 x 200, 1.2 high")
def _(p):
    floor_cloth(p, 3.0, 2.0, "homeroom_rug", (1.0, 1.0), thick=0.011)


@piece("kit.homeroom.towel_rail", pivot="wall plane, middle of the rail; the rail is at 0", contact="180 wide, 10 deep, towels hang 50")
def _(p):
    """Four pegs' worth of rail, a towel for each child who shares the washroom, every one of its own cloth."""
    p.box((-0.90, -0.018, -0.030), (0.90, 0.0, 0.030), "teak", bevel=0.004, segments=3, grain="x")
    p.cylinder((-0.87, -0.062, 0.0), (0.87, -0.062, 0.0), 0.009, STEEL, sides=20)
    for x in (-0.87, -0.29, 0.29, 0.87):
        p.cylinder((x, -0.017, 0.0), (x, -0.071, 0.0), 0.007, STEEL, sides=16)
        p.cylinder((x, -0.017, 0.0), (x, -0.023, 0.0), 0.019, STEEL, sides=20)
    mats = (("homeroom_gamcha", (1.0, 1.0)), ("home_cotton_indigo", (0.5, 1.0)), ("homeroom_linen", (1.0, 1.0)), ("home_cotton_ochre", (0.5, 1.0)))
    for k, (m, uv) in enumerate(mats):
        cx = -0.605 + 0.403 * k
        long_f, long_b = 0.50 - 0.03 * (k % 2), 0.36 + 0.04 * (k % 3)
        total, r = long_f + long_b + 0.045, 0.0135

        def fn(u, v, cx=cx, long_b=long_b, total=total, k=k):
            s = v * total - long_b
            x = cx + (u - 0.5) * 0.31 * (1 - 0.06 * min(1, abs(s) * 2)) + 0.006 * wob(s * 3, seed=k)
            a = s / r
            if 0 <= a <= math.pi:
                return (x, -0.062 + r * math.cos(a), r * math.sin(a))
            front = a > math.pi
            dd = s - r * math.pi if front else -s
            fold = (0.010 * math.sin(u * 14 + k + wob(dd * 3, seed=k)) + 0.006) * min(1.0, dd / 0.12)
            return (x, (-0.062 - r - fold) if front else min(-0.022, -0.062 + r + fold * 0.6), -dd)
        cloth(p, fn, 30, 70, m, uv, 0.0024)
        fringe(p, [Vector(fn(i / 24, 1.0)) for i in range(25)], 0.022)


@piece("kit.homeroom.tumbler_brush", pivot="base centre", contact="9 across, 18 high")
def _(p):
    p.lathe([(0, 0), (0.031, 0), (0.033, 0.002), (0.037, 0.098), (0.0355, 0.099), (0.0315, 0.005), (0, 0.005)], "home_enamel_blue", sides=32)
    for a, m in ((0.5, "home_plastic_red"), (2.4, "home_plastic_blue")):
        q0 = Vector((-0.018 * math.cos(a), -0.018 * math.sin(a), 0.008))
        q1 = Vector((0.040 * math.cos(a), 0.040 * math.sin(a), 0.172))
        d = (q1 - q0).normalized()
        p.tube([q0, q0.lerp(q1, 0.6), q1], 0.0032, m, sides=8)
        for i in range(5):
            q = q1 - d * (0.004 + 0.0055 * i)
            p.cylinder(q, q + Vector((math.cos(a + 1.5), math.sin(a + 1.5), 0)) * 0.013, 0.0024, "home_cotton", sides=6, bevel=0)


@piece("kit.homeroom.soap_dish", pivot="base centre", contact="13 x 9, 4 high")
def _(p):
    p.lathe([(0, 0), (0.034, 0), (0.052, 0.012), (0.054, 0.015), (0.050, 0.014), (0.032, 0.004), (0, 0.004)], "ceramic", sides=32)
    rounded(p, (0.034, 0.022, 0.011), 0.010, "homeroom_flower", at=(0, 0, 0.0175), step=0.01)


import kit_homemore_b  # noqa: E402,F401
