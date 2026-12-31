"""Hall, common room and better-off household pieces of kit.homeroom. Loaded by kit_homemore."""
import math

from mathutils import Matrix, Vector

import kit_home as H
from kit_home_lib import bend, cloth, ease, lerp, piece, rounded, rrect, spin, sweep, turned, wob
from kit_homemore import BRASS, DARK, STEEL, blob, group
from kit_homeroom import basket, clay_pot, fringe, leaf, pothos, scale_uv
from kit_homeroom_b import book_row, jar_of_pencils, picture

CORK_W, CORK_H = 1.14, 0.64


def quarter(ob, col, row, crop=(0.0, 0.0, 1.0, 1.0)):
    """A sheet's 0..1 UV put on one quarter of the textiles picture (row 0 on top)."""
    return scale_uv(ob, 0.5 * (crop[2] - crop[0]), 0.5 * (crop[3] - crop[1]), 0.5 * col + 0.5 * crop[0], 0.5 - 0.5 * row + 0.5 * crop[1])


def out_front(ob):
    for poly in ob.data.polygons:
        if poly.normal.y > 0:
            ob.data.flip_normals()
            break
    return ob


def frame(p, w, h, mat, k=0.018, d=0.024):
    a = w / 2
    prof = [(-k, 0.0), (k, 0.0), (k, d * 0.6), (k * 0.6, d), (-k * 0.3, d * 0.9), (-k, d * 0.45)]
    sweep(p, [(-a + k, -0.001, k), (a - k, -0.001, k), (a - k, -0.001, h - k), (-a + k, -0.001, h - k)], prof, mat, up=(0, -1, 0), closed=True, mitre=True, smooth=30)


@piece("kit.homeroom.board_cork", pivot="wall plane, bottom centre", contact="114 x 64, 3 deep")
def _(p):
    frame(p, CORK_W, CORK_H, "teak")
    ob = p.sheet(lambda u, v: (lerp(-0.553, 0.553, u), -0.0085, lerp(0.017, CORK_H - 0.017, v)), 2, 2, "homeroom_papers", (1, 1))
    out_front(ob)
    p.box((-0.556, -0.0075, 0.014), (0.556, 0.0, CORK_H - 0.014), "wood_pale", bevel=0.0)


@piece("kit.homeroom.week_chart", pivot="wall plane, bottom centre", contact="90 x 60, hung from a rod")
def _(p):
    def fn(u, v):
        return (lerp(-0.45, 0.45, u), -0.010 - 0.010 * ease((0.25 - v) / 0.25) * (0.6 + 0.4 * math.sin(u * 5)), lerp(0.0, 0.590, v))
    out_front(quarter(p.sheet(fn, 30, 24, "homeroom_textiles", (1, 1), thickness=0.0008), 1, 1))
    for z in (0.0, 0.592):
        p.cylinder((-0.462, -0.012, z), (0.462, -0.012, z), 0.009, "teak", sides=18)
    p.tube(bend([(-0.42, -0.012, 0.596), (0, -0.006, 0.655), (0.42, -0.012, 0.596)], 0.006, 4), 0.0014, "home_cotton", sides=6)
    p.cylinder((0, 0, 0.655), (0, -0.012, 0.655), 0.0035, "steel_bare", sides=10)


@piece("kit.homeroom.key_box", pivot="wall plane, bottom centre", contact="30 x 30, 4 deep")
def _(p):
    """A shallow glazed-less key cupboard with its door left open: a painted back and six hooks, four with keys on coloured tags."""
    m = "homeroom_green"
    p.box((-0.150, -0.008, 0.0), (0.150, 0.0, 0.300), "wood_pale", bevel=0.001)
    for lo, hi in (((-0.150, -0.038, 0.0), (-0.136, -0.0078, 0.300)), ((0.136, -0.038, 0.0), (0.150, -0.0078, 0.300)), ((-0.136, -0.0375, 0.0), (0.136, -0.0078, 0.014)), ((-0.136, -0.0375, 0.286), (0.136, -0.0078, 0.300))):
        p.box(lo, hi, m, bevel=0.002)
    tags = ("home_plastic_red", "home_plastic_blue", "homeroom_mango", "homeroom_lime")
    k = 0
    for j, z in enumerate((0.235, 0.120)):
        for i, x in enumerate((-0.085, 0.0, 0.085)):
            p.tube(bend([(x, -0.007, z), (x, -0.022, z - 0.002), (x, -0.026, z + 0.010)], 0.005, 4), 0.0018, BRASS, sides=8)
            if (i, j) in ((1, 1), (2, 0)):
                continue
            p.tube([(x + 0.008 * math.cos(math.tau * q / 16), -0.024, z - 0.007 + 0.008 * math.sin(math.tau * q / 16)) for q in range(16)], 0.0009, STEEL, sides=6, closed=True)
            p.box((x - 0.002, -0.025, z - 0.052), (x + 0.002, -0.0235, z - 0.014), STEEL, bevel=0.0004)
            p.cylinder((x, -0.0252, z - 0.020), (x, -0.0232, z - 0.020), 0.0075, STEEL, sides=16, bevel=0.0004)
            for q in (0.040, 0.048):
                p.box((x + 0.002, -0.025, z - q - 0.004), (x + 0.007, -0.0235, z - q), STEEL, bevel=0.0003)
            p.box((x - 0.013, -0.0285, z - 0.060), (x + 0.003, -0.0262, z - 0.026), tags[k], bevel=0.001)
            k += 1


@piece("kit.homeroom.clock_wall", pivot="wall plane, middle of the dial", contact="30 across, 4 deep")
def _(p):
    prof = [(0, 0.0), (0.146, 0.0), (0.150, 0.004), (0.150, 0.026), (0.144, 0.034), (0.136, 0.034), (0.131, 0.024), (0.129, 0.016)]
    ob = p.lathe(prof, "teak", sides=64)
    ob2 = p.lathe([(0, 0.0150), (0.130, 0.0150)], "home_enamel", sides=64)
    spin(p, [ob, ob2], (0, 0, 0), "X", 90)
    for i in range(60):
        a = math.tau * i / 60
        big = i % 5 == 0
        r0, r1, w = (0.098, 0.119, 0.0034 if i % 15 else 0.006) if big else (0.112, 0.119, 0.0012)
        c, s = math.sin(a), math.cos(a)
        t = Vector((s, 0, -c)) * (w / 2)
        o0, o1 = Vector((c * r0, -0.0156, s * r0)), Vector((c * r1, -0.0156, s * r1))
        p.box((-w / 2, -0.0160, r0), (w / 2, -0.0150, r1), "iron_dark", bevel=0.0, rot=(0, math.degrees(a), 0), pivot=(0, 0, 0))
        del t, o0, o1
    p.cylinder((0, -0.015, 0), (0, -0.0225, 0), 0.0052, BRASS, sides=20)


def hand(p, length, width, y):
    p.extrude([(-width * 0.5, -length * 0.16), (width * 0.5, -length * 0.16), (width * 0.62, length * 0.60), (0, length), (-width * 0.62, length * 0.60)], 0.0010, "iron_dark", at=y, bevel=0.0002)


@piece("kit.homeroom.clock_hour", pivot="as clock_wall; points to twelve")
def _(p):
    hand(p, 0.068, 0.0085, -0.0190)


@piece("kit.homeroom.clock_minute", pivot="as clock_wall; points to twelve")
def _(p):
    hand(p, 0.104, 0.0060, -0.0210)


def shoes(p, x, y, z, mat, sole, size=0.23, lace="home_cotton"):
    for s in (-1, 1):
        cx = x + s * 0.050
        out = []
        for i in range(24):
            a = math.tau * i / 24
            yy = math.sin(a) * size / 2
            w = 0.038 * (0.80 + 0.20 * math.cos((yy / size + 0.12) * 5))
            out.append((math.cos(a) * w, yy))
        for h0, h1, k, m in ((0.0, 0.014, 1.0, sole),):
            p.extrude([(cx + u * k, y + v * k) for u, v in out], h1 - h0, m, plane="xy", at=z + h0, bevel=0.003)
        rings = []
        for k in range(8):
            t = k / 7
            g = 0.96 - 0.34 * t ** 1.6
            rings.append([(cx + u * g, y + (v * (0.96 - 0.30 * t) + 0.055 * t), z + 0.013 + (0.052 + (0.014 if v > 0 else 0)) * math.sin(t * math.pi / 2)) for u, v in out])
        from kit_home_lib import loft
        loft(p, rings, mat, caps=(False, False), smooth=70)
        loft(p, [[(cx + u * 0.60, y + v * 0.64 + 0.055, z + 0.064 + (0.012 if v > 0 else 0)) for u, v in out], [(cx + u * 0.55, y + v * 0.60 + 0.05, z + 0.026) for u, v in out]], "home_cotton", caps=(False, True), smooth=60)
        for i in range(3):
            yy = y - 0.018 + 0.020 * i
            p.tube([(cx - 0.018, yy, z + 0.058 + 0.004 * i), (cx, yy - 0.003, z + 0.065 + 0.004 * i), (cx + 0.018, yy, z + 0.058 + 0.004 * i)], 0.0020, lace, sides=6)


@piece("kit.homeroom.shoe_rack_small", pivot="floor centre", contact="67 x 34, top 50; two pairs on it")
def _(p):
    w, d, h = 0.335, 0.170, 0.500
    for x in (-w, w - 0.026):
        for y in (-d, d - 0.026):
            p.box((x, y, 0.0), (x + 0.026, y + 0.026, h - 0.018), "teak", bevel=0.003, grain="z")
    p.box((-w - 0.002, -d - 0.002, h - 0.020), (w + 0.002, d, h), "teak", bevel=0.005, segments=3, grain="x")
    for z in (0.075, 0.275):
        for y in (-0.135, -0.075, -0.015, 0.045, 0.105):
            p.box((-w + 0.026, y, z), (w - 0.026, y + 0.034, z + 0.013), "teak", bevel=0.002, grain="x")
    shoes(p, -0.170, 0.0, h, "home_leather_black", "rubber")
    shoes(p, 0.120, 0.005, h, "home_cover_maroon", "home_cotton")
    shoes(p, -0.200, 0.0, 0.2882, "home_cotton_indigo", "home_cotton")
    shoes(p, 0.010, 0.0, 0.2882, "home_leather", "rubber", 0.21)
    shoes(p, 0.205, 0.0, 0.2882, "home_leather_black", "rubber", 0.20)
    shoes(p, -0.120, 0.0, 0.0882, "home_cotton", "home_plastic_blue", 0.22)
    shoes(p, 0.130, 0.0, 0.0882, "home_leather", "rubber", 0.24)


@piece("kit.homeroom.bookcase_tall", pivot="floor centre", contact="100 x 28 x 150")
def _(p):
    """The common room's bookcase: picture books and school books, a globe, a box of blocks, a game, a plant on top."""
    w, d, h = 0.500, 0.130, 1.500
    for x in (-w, w - 0.022):
        p.box((x, -d, 0.0), (x + 0.022, d, h - 0.018), "teak", bevel=0.003, grain="z")
    p.box((-w - 0.004, -d - 0.006, h - 0.022), (w + 0.004, d, h), "teak", bevel=0.005, segments=3, grain="x")
    p.box((-w + 0.021, d - 0.010, 0.050), (w - 0.021, d - 0.002, h - 0.02), "homeroom_teal_cloth", bevel=0.001)
    p.box((-w + 0.022, -d + 0.010, 0.0), (w - 0.022, -d + 0.024, 0.060), "teak", bevel=0.002, grain="x")
    zs = (0.060, 0.420, 0.780, 1.130)
    for z in zs:
        p.box((-w + 0.022, -d + 0.004, z), (w - 0.022, d - 0.011, z + 0.020), "teak", bevel=0.002, grain="x")
    f = -d + 0.016
    x = book_row(p, -0.472, -0.02, f, zs[3] + 0.0202, 0.250, 1)
    group(p, lambda: globe(p), (0.30, 0.0, zs[3] + 0.020))
    x = book_row(p, -0.472, 0.200, f, zs[2] + 0.0202, 0.250, 2)
    H.book(p, x + 0.052, f, zs[2] + 0.026, 0.020, 0.220, 0.140, "home_cotton_ochre", lean=-12)
    zz = zs[2] + 0.0202
    for t, c in ((0.030, "home_cover_navy"), (0.024, "home_cotton_madder"), (0.034, "home_cover_olive"), (0.018, "home_cotton_ochre")):
        H.book(p, 0.300, f, zz, t, 0.170, 0.150, c, flat=True, rot=p.rng.uniform(-6, 6))
        zz += t + 0.0004
    # A wooden box of building blocks, and board games lying flat.
    z = zs[1] + 0.020
    for lo, hi in (((-0.460, -0.105, z), (-0.120, -0.093, z + 0.120)), ((-0.460, 0.075, z), (-0.120, 0.087, z + 0.120)), ((-0.460, -0.0935, z), (-0.448, 0.0755, z + 0.120)), ((-0.132, -0.0935, z), (-0.120, 0.0755, z + 0.120)), ((-0.449, -0.094, z), (-0.131, 0.076, z + 0.010))):
        p.box(lo, hi, "wood_pale", bevel=0.002)
    cols = ("home_plastic_red", "home_plastic_blue", "homeroom_mango", "homeroom_lime", "wood_pale")
    for i in range(26):
        s = p.rng.uniform(0.018, 0.026)
        cx, cy = -0.425 + 0.052 * (i % 6) + p.rng.uniform(-0.008, 0.008), -0.065 + 0.038 * ((i // 6) % 4)
        p.box((cx - s, cy - s, z + 0.062 + 0.03 * (i % 3)), (cx + s, cy + s, z + 0.062 + 2 * s + 0.03 * (i % 3)), cols[i % 5], bevel=0.0025, rot=(p.rng.uniform(-20, 20), p.rng.uniform(-20, 20), p.rng.uniform(0, 90)), pivot=(cx, cy, z + 0.09))
    zz = z + 0.0003
    for t, bw, c in ((0.045, 0.20, "home_cover_navy"), (0.040, 0.19, "home_cotton_madder"), (0.035, 0.175, "homeroom_mango")):
        p.box((0.16 - bw / 2 + 0.02, -0.105, zz), (0.16 + bw / 2 + 0.02, 0.085, zz + t), c, bevel=0.003)
        p.box((0.16 - bw / 2 + 0.018, -0.107, zz + t * 0.45), (0.16 + bw / 2 + 0.022, 0.087, zz + t + 0.001), c, bevel=0.003)
        zz += t + 0.0015
    basket(p, (0.375, -0.008, z), 0.17, 0.17, 0.14)
    for k in range(5):
        blob(p, (0.340 + 0.036 * (k % 3), -0.04 + 0.05 * (k // 3), z + 0.105), 0.028, cols[(k * 2) % 4], 1.0, k)
    x = book_row(p, -0.472, 0.08, f, zs[0] + 0.0202, 0.270, 4)
    basket(p, (0.285, -0.008, zs[0] + 0.0202), 0.34, 0.19, 0.20, lid=True)
    clay_pot(p, (-0.30, 0.0, h), 0.075, 0.125)
    pothos(p, (-0.30, 0.0, h + 0.108), [[(0.03, -0.05, 0.05), (0.06, -0.135, 0.03), (0.08, -0.150, -0.12), (0.06, -0.150, -0.50)], [(-0.04, -0.04, 0.05), (-0.11, -0.130, 0.02), (-0.15, -0.150, -0.12), (-0.13, -0.150, -0.34)]], crown=30, r=0.12)


def globe(p):
    r = 0.088
    p.lathe([(0, 0), (0.060, 0), (0.062, 0.004), (0.050, 0.014), (0.012, 0.022), (0.008, 0.050), (0, 0.050)], DARK, sides=36)
    c = Vector((0, 0, 0.155))
    tilt = math.radians(23)

    def place(obs):
        for o in obs:
            o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(tilt, 4, "Y"))
    n = len(p.objects)
    k = 14
    p.lathe([(r * math.sin(math.pi * i / k), -r * math.cos(math.pi * i / k)) for i in range(k + 1)], "home_enamel_blue", sides=40)
    # Lands as raised patches: rough shapes of our own, only meant to be read as a globe across a room.
    for lon0, lat0, w, h2, seed in ((-95, 12, 42, 40, 1), (-60, -28, 22, 26, 2), (18, 4, 26, 44, 3), (85, 38, 60, 26, 4), (133, -26, 20, 14, 5), (10, 52, 24, 12, 6)):
        def land(u, v, lon0=lon0, lat0=lat0, w=w, h2=h2, seed=seed):
            a = u * math.tau
            q = v * (0.80 + 0.28 * wob(math.cos(a) * 1.4, math.sin(a) * 1.4, seed=seed) + 0.12 * wob(math.cos(a) * 5, math.sin(a) * 5, seed=seed))
            lon, lat = math.radians(lon0 + w * q * math.cos(a)), math.radians(lat0 + h2 * q * math.sin(a))
            rr = r + 0.0006
            return (rr * math.cos(lat) * math.cos(lon), rr * math.cos(lat) * math.sin(lon), rr * math.sin(lat))
        ob = p.sheet(land, 36, 7, "homeroom_lime" if seed % 2 else "home_cover_tan", (0.1, 0.1))
        bad = sum(1 for poly in ob.data.polygons if poly.normal.dot(poly.center) < 0)
        if bad > len(ob.data.polygons) / 2:
            ob.data.flip_normals()
    p.tube([(0, 0, -r - 0.012), (0, 0, r + 0.012)], 0.0028, BRASS, sides=8)
    p.tube([((r + 0.010) * math.sin(math.pi * i / 20), 0, -(r + 0.010) * math.cos(math.pi * i / 20)) for i in range(21)], 0.0032, BRASS, sides=8)
    place(list(p.objects)[n:])


@piece("kit.homeroom.water_stand_small", pivot="floor centre", contact="40 x 33, top 90, pot to 122")
def _(p):
    """A cement stand with a tiled top, a clay water jar with a tap, a cup hung on it and one upside down beside it."""
    p.box((-0.200, -0.165, 0.0), (0.200, 0.165, 0.860), "floor_cement", bevel=0.010, segments=3)
    p.box((-0.206, -0.171, 0.8595), (0.206, 0.165, 0.900), "tile_kitchen", bevel=0.005, segments=3)
    p.lathe([(0, 0), (0.060, 0), (0.105, 0.040), (0.122, 0.105), (0.108, 0.170), (0.066, 0.208), (0.058, 0.226), (0.072, 0.244), (0.069, 0.249), (0.054, 0.240), (0, 0.238)], "terracotta", sides=48, origin=(-0.040, 0.020, 0.900))
    p.lathe([(0, 0), (0.076, 0), (0.078, 0.003), (0.050, 0.014), (0.014, 0.020), (0.012, 0.030), (0.017, 0.040), (0, 0.044)], "terracotta", sides=36, origin=(-0.040, 0.020, 1.149))
    p.cylinder((-0.040, -0.085, 0.955), (-0.040, -0.135, 0.955), 0.0085, BRASS, sides=18)
    p.tube(bend([(-0.040, -0.128, 0.955), (-0.040, -0.148, 0.953), (-0.040, -0.150, 0.934)], 0.012, 5), 0.0068, BRASS, sides=14)
    p.box((-0.054, -0.1235, 0.967), (-0.026, -0.1175, 0.974), BRASS, bevel=0.0015)
    p.cylinder((-0.040, -0.1205, 0.960), (-0.040, -0.1205, 0.970), 0.0045, BRASS, sides=12)
    p.lathe([(0, 0.080), (0.026, 0.080), (0.028, 0.077), (0.034, 0.0), (0.0325, 0.0), (0.0265, 0.076), (0, 0.078)], STEEL, sides=32, origin=(0.125, -0.050, 0.9003))
    p.lathe([(0, 0.080), (0.026, 0.080), (0.028, 0.077), (0.034, 0.0), (0.0325, 0.0), (0.0265, 0.076), (0, 0.078)], STEEL, sides=32, origin=(0.135, 0.040, 0.9003))


def notebook(p, x, y, z, rot, cover, w=0.160, h=0.210, t=0.010):
    def make():
        p.box((-w / 2, -h / 2, 0), (w / 2, h / 2, 0.0012), cover, bevel=0.0005)
        p.box((-w / 2 + 0.002, -h / 2 + 0.002, 0.0012), (w / 2 - 0.002, h / 2 - 0.002, t - 0.0012), "home_paper", bevel=0.0)
        p.box((-w / 2, -h / 2, t - 0.0012), (w / 2, h / 2, t), cover, bevel=0.0005)
        p.box((-w / 2 + 0.030, h * 0.12, t), (w / 2 - 0.030, h * 0.32, t + 0.0004), "home_paper", bevel=0.0)
    group(p, make, (x, y, z), rot)


def open_book(p, x, y, z, rot, w=0.150, h=0.210):
    """An open exercise book: two soft page blocks and ruled lines of writing that nobody can read from here."""
    def make():
        p.box((-w - 0.004, -h / 2 - 0.003, 0.0), (w + 0.004, h / 2 + 0.003, 0.0015), "home_cotton_indigo", bevel=0.0005)
        for s in (-1, 1):
            def page(u, v, s=s):
                q = u * w
                return (s * q, lerp(-h / 2, h / 2, v), 0.0022 + 0.0095 * math.sin(math.pi * min(1.0, u * 1.08) ** 0.55) * (1 - 0.55 * u) + 0.002)
            ob = cloth(p, page, 18, 2, "home_paper", (w, h), 0.003)
            del ob
            for k in range(11):
                yy = h * 0.36 - k * h * 0.072
                e = p.rng.uniform(0.55, 0.92)
                pts = [Vector(page(t, 0.5 + yy / h)) + Vector((0, 0, 0.0018)) for t in (0.14, 0.32, 0.50, e if e > 0.55 else 0.6)]
                sweep(p, pts, [(-0.0006, 0), (0.0006, 0), (0.0006, 0.0002), (-0.0006, 0.0002)], "home_cover_navy", caps=(True, True))
        p.cylinder((0.03, -0.075, 0.0165), (0.135, 0.015, 0.0125), 0.0036, "homeroom_mango", sides=6, bevel=0.0)
    group(p, make, (x, y, z), rot)


@piece("kit.homeroom.study_things_1", pivot="table top, centre; the sitters at -Y", contact="within 100 x 50")
def _(p):
    open_book(p, 0.17, -0.03, 0.0, 4)                              # the exercise book that can be read (U 583, V 63)
    notebook(p, -0.13, 0.12, 0.0, -8, "home_cotton_madder")
    notebook(p, -0.125, 0.122, 0.0102, 5, "home_cover_navy")
    jar_of_pencils(p, (-0.02, 0.19, 0), 0.036, 0.095, 9)
    H.book(p, -0.36, -0.12, 0.0, 0.030, 0.215, 0.150, "home_cover_olive", flat=True, rot=7)
    blob(p, (0.37, 0.10, 0.0), 0.034, "homeroom_lime", 0.95, 2, "wood_dark")


@piece("kit.homeroom.study_things_2", pivot="table top, centre; the sitters at -Y", contact="within 100 x 50")
def _(p):
    open_book(p, 0.20, -0.06, 0.0, -6)
    n = 0.0
    for t, c in ((0.026, "home_cover_maroon"), (0.022, "home_cotton_ochre"), (0.030, "home_cover_slate"), (0.018, "home_cotton_leaf")):
        H.book(p, -0.30, 0.0, n, t, 0.220, 0.155, c, flat=True, rot=p.rng.uniform(-8, 8))
        n += t + 0.0004
    # A cardboard model house, half painted, with its brush and a jar of water.
    p.box((-0.075, 0.020, 0.0), (0.045, 0.110, 0.070), "home_cover_tan", bevel=0.001)
    p.extrude([(-0.090, 0.069), (0.060, 0.069), (-0.015, 0.122)], 0.106, "home_plastic_red", at=0.012, bevel=0.001)
    p.box((-0.030, 0.018, 0.0), (-0.002, 0.0205, 0.042), "home_plastic_blue", bevel=0.0004)
    p.lathe([(0, 0), (0.027, 0), (0.028, 0.002), (0.028, 0.070), (0.0265, 0.070), (0.0262, 0.004), (0, 0.004)], "homeroom_glass", sides=28, origin=(0.105, 0.150, 0))
    p.lathe([(0, 0.0045), (0.0255, 0.0045), (0.0255, 0.045), (0, 0.045)], "home_enamel_blue", sides=24, origin=(0.105, 0.150, 0))
    p.cylinder((0.100, 0.145, 0.006), (0.135, 0.165, 0.150), 0.0030, "homeroom_mango", sides=8, bevel=0.0)
    jar_of_pencils(p, (0.40, 0.15, 0), 0.036, 0.095, 8)


@piece("kit.homeroom.table_spread", pivot="table top, centre; along X", contact="within 190 x 60, jug 24 high")
def _(p):
    """A shared table a little before a meal: stacked steel plates, a bowl of fruit, a covered dish, a jug and tumblers."""
    for k in range(6):
        p.lathe([(0, 0), (0.095, 0), (0.118, 0.010), (0.128, 0.011), (0.128, 0.013), (0.116, 0.0125), (0.094, 0.0022), (0, 0.0022)], STEEL, sides=48, origin=(-0.70 + p.rng.uniform(-0.002, 0.002), -0.07 + p.rng.uniform(-0.002, 0.002), 0.0052 * k))
    for k in range(4):
        p.lathe([(0, 0), (0.034, 0), (0.052, 0.030), (0.054, 0.034), (0.052, 0.034), (0.033, 0.0025), (0, 0.0025)], STEEL, sides=36, origin=(-0.48, 0.09, 0.0085 * k))
    p.lathe([(0, 0), (0.052, 0), (0.056, 0.006), (0.050, 0.010), (0.110, 0.040), (0.136, 0.078), (0.139, 0.082), (0.133, 0.081), (0.106, 0.046), (0, 0.030)], "homeroom_reed", sides=48, origin=(-0.10, 0.0, 0))
    for k in range(7):
        a = k * 1.05
        r = 0.066 if k < 6 else 0.0
        blob(p, (-0.10 + r * math.cos(a), r * math.sin(a), 0.046 + (0.032 if k == 6 else 0)), 0.036, "homeroom_mango" if k % 3 else "homeroom_lime", 0.92, k, "wood_dark")
    for k in range(4):                                             # a hand of bananas lying over the rim
        pts = [Vector((-0.02 + 0.020 * k, -0.045 + 0.075 * math.sin(t), 0.098 + 0.034 * math.cos(t))) for t in (-1.3, -0.7, -0.1, 0.5, 1.1)]
        sweep(p, bend(pts, 0.02, 3), [(0.0145 * math.cos(math.tau * i / 9), 0.0145 * math.sin(math.tau * i / 9)) for i in range(9)], "homeroom_mango", up=(1, 0, 0), grow=lambda t: 0.25 + 0.85 * math.sin(math.pi * min(0.96, max(0.05, t))) ** 0.5)
    p.lathe([(0, 0), (0.095, 0), (0.105, 0.010), (0.108, 0.060), (0.112, 0.062), (0.112, 0.066), (0.095, 0.082), (0.040, 0.096), (0.012, 0.098), (0.010, 0.106), (0.018, 0.114), (0.014, 0.122), (0, 0.124)], "home_aluminium", sides=48, origin=(0.26, 0.04, 0))
    p.lathe([(0, 0), (0.050, 0), (0.060, 0.010), (0.068, 0.070), (0.056, 0.150), (0.044, 0.185), (0.050, 0.225), (0.054, 0.235), (0.051, 0.234), (0.041, 0.186), (0.052, 0.148), (0, 0.140)], STEEL, sides=48, origin=(0.58, 0.02, 0))
    p.tube(bend([(0.632, 0.02, 0.205), (0.690, 0.02, 0.195), (0.682, 0.02, 0.080), (0.646, 0.02, 0.062)], 0.035, 7), 0.0062, STEEL, sides=12)
    for k, (x, y) in enumerate(((0.76, 0.12), (0.80, -0.02), (0.72, -0.12), (0.86, 0.09))):
        p.lathe([(0, 0), (0.026, 0), (0.028, 0.003), (0.034, 0.080), (0.0325, 0.080), (0.0265, 0.005), (0, 0.005)], STEEL, sides=32, origin=(x, y, 0))


@piece("kit.homeroom.desk_lamp", pivot="base centre", contact="16 across, 40 high; the head looks to -Y")
def _(p):
    m = "homeroom_green"
    p.lathe([(0, 0), (0.078, 0), (0.080, 0.004), (0.074, 0.014), (0.020, 0.020), (0.012, 0.028), (0, 0.028)], m, sides=44)
    p.tube(bend([(0, 0, 0.024), (0, 0.010, 0.230), (0, -0.030, 0.335), (0, -0.090, 0.345)], 0.07, 8), 0.0065, BRASS, sides=14)
    n = len(p.objects)
    p.lathe([(0.018, 0.075), (0.024, 0.070), (0.030, 0.045), (0.075, -0.010), (0.082, -0.030), (0.080, -0.031), (0.072, -0.011), (0.027, 0.042), (0.016, 0.064)], m, sides=44)
    p.lathe([(0, 0.078), (0.016, 0.078), (0.020, 0.072), (0.019, 0.066)], BRASS, sides=24)
    p.lathe([(0, -0.012), (0.018, -0.006), (0.026, 0.012), (0.018, 0.034), (0.010, 0.046)], "homeroom_lamp", sides=24)
    obs = list(p.objects)[n:]
    spin(p, obs, (0, 0, 0), "X", 24)
    p.move(obs, (0, -0.110, 0.300))


# ------------------------------------------------------------ the street side
@piece("kit.homeroom.lamp_porch", pivot="wall plane, middle of the lamp", contact="16 x 18, 12 deep")
def _(p):
    p.lathe([(0, 0.0), (0.078, 0.0), (0.080, 0.004), (0.070, 0.016), (0, 0.016)], "iron_dark", sides=40)
    spin(p, list(p.objects), (0, 0, 0), "X", 90)
    p.move(list(p.objects), (0, -0.0002, 0))
    n = len(p.objects)
    p.lathe([(0, -0.072), (0.030, -0.070), (0.052, -0.050), (0.060, -0.010), (0.056, 0.034), (0.050, 0.046), (0, 0.048)], "homeroom_lamp", sides=36)
    p.lathe([(0.056, 0.040), (0.066, 0.042), (0.066, 0.052), (0.036, 0.070), (0.012, 0.074), (0, 0.075)], "iron_dark", sides=36)
    for k in range(6):
        a = math.tau * k / 6
        c, s = math.cos(a), math.sin(a)
        p.tube([(0.063 * c, 0.063 * s, 0.044), (0.0645 * c, 0.0645 * s, -0.010), (0.056 * c, 0.056 * s, -0.052), (0.0, 0.0, -0.079)], 0.0022, "iron_dark", sides=6)
    p.tube([(0.066 * math.cos(math.tau * i / 28), 0.066 * math.sin(math.tau * i / 28), -0.012) for i in range(28)], 0.0022, "iron_dark", sides=6, closed=True)
    p.move(list(p.objects)[n:], (0, -0.080, -0.010))
    p.tube(bend([(0, -0.010, 0.030), (0, -0.045, 0.085), (0, -0.080, 0.088), (0, -0.080, 0.062)], 0.025, 6), 0.0055, "iron_dark", sides=12)


@piece("kit.homeroom.board_children", pivot="wall plane, bottom centre", contact="220 x 36, 8 deep")
def _(p):
    """The board over the children's home door: blue enamel in a teak frame, a sun, kites and a row of paper birds. No words."""
    p.box((-1.085, -0.045, 0.015), (1.085, -0.002, 0.345), "sign_blue", bevel=0.003)
    k = 0.022
    sweep(p, [(-1.10 + k, -0.040, k), (1.10 - k, -0.040, k), (1.10 - k, -0.040, 0.36 - k), (-1.10 + k, -0.040, 0.36 - k)], [(-k, 0.0), (k, 0.0), (k, 0.020), (k * 0.3, 0.034), (-k, 0.016)], "teak", up=(0, -1, 0), closed=True, mitre=True, smooth=30)
    y = -0.0480
    cx, cz = 0.0, 0.180
    p.cylinder((cx, y + 0.004, cz), (cx, y, cz), 0.058, "homeroom_mango", sides=40, bevel=0.001)
    for i in range(16):
        a = math.tau * i / 16
        c, s = math.cos(a), math.sin(a)
        r0, r1, w = 0.072, 0.108 if i % 2 else 0.092, 0.008
        p.extrude([(cx + r0 * c - w * s, cz + r0 * s + w * c), (cx + r0 * c + w * s, cz + r0 * s - w * c), (cx + r1 * c, cz + r1 * s)], 0.004, "homeroom_mango", at=y, bevel=0.0006)
    for s in (-1, 1):
        for i, x in enumerate((0.26, 0.47, 0.68, 0.89)):
            q, z = s * x, 0.175 + 0.030 * (1 if i % 2 else -1)
            m = ("homeroom_flower", "home_plastic_red", "homeroom_flower", "homeroom_lime")[i]
            f = s
            # A folded paper bird: body, raised wing, tail.
            p.extrude([(q - 0.060 * f, z), (q + 0.058 * f, z + 0.026), (q + 0.018 * f, z - 0.034)][::int(f)], 0.004, m, at=y, bevel=0.0005)
            p.extrude([(q - 0.022 * f, z + 0.004), (q + 0.028 * f, z + 0.010), (q - 0.018 * f, z + 0.076)][::int(f)], 0.004, m, at=y - 0.0045, bevel=0.0005)
            p.extrude([(q - 0.052 * f, z + 0.002), (q - 0.092 * f, z + 0.034), (q - 0.084 * f, z - 0.012)][::int(f)], 0.004, m, at=y, bevel=0.0005)
        for x in (0.28, 0.62):
            p.box((s * x - 0.15, y - 0.0005, 0.058), (s * x + 0.15, y + 0.004, 0.066), "homeroom_flower", bevel=0.001)
    for x in (-1.0, 1.0):
        p.cylinder((x, -0.055, 0.320), (x, -0.062, 0.320), 0.008, BRASS, sides=16)


# ------------------------------------------------------------ what a better-off household has
@piece("kit.homeroom.pendant_cane", pivot="ceiling point", contact="44 across, hangs 86")
def _(p):
    """A woven cane bowl over the table on a dark cord, its bulb seen through the weave."""
    p.lathe([(0, 0.0), (0.045, 0.0), (0.045, -0.006), (0.020, -0.028), (0, -0.030)], "iron_dark", sides=32)
    p.cylinder((0, 0, -0.026), (0, 0, -0.590), 0.0032, "iron_dark", sides=10)
    p.lathe([(0, 0), (0.020, -0.004), (0.022, -0.050), (0.017, -0.062), (0, -0.062)], "iron_dark", sides=24, origin=(0, 0, -0.588))
    p.lathe([(0, 0), (0.015, -0.004), (0.034, -0.044), (0.036, -0.062), (0.024, -0.088), (0, -0.095)], "homeroom_lamp", sides=28, origin=(0, 0, -0.650))
    prof = [(0.028, -0.605), (0.085, -0.612), (0.145, -0.640), (0.190, -0.690), (0.213, -0.750), (0.220, -0.815)]

    def at(t):
        k = t * (len(prof) - 1)
        i = min(len(prof) - 2, int(k))
        return lerp(prof[i][0], prof[i + 1][0], k - i), lerp(prof[i][1], prof[i + 1][1], k - i)
    for s in (-1, 1):
        for i in range(44):
            a0 = math.tau * i / 44
            pts = []
            for j in range(15):
                t = j / 14
                r, z = at(t)
                a = a0 + s * 1.15 * t
                rr = r + s * 0.0016 * math.cos(j * math.pi)
                pts.append((rr * math.cos(a), rr * math.sin(a), z))
            p.tube(pts, 0.0021, "home_cane", sides=5)
    for t, q in ((0.0, 0.004), (0.45, 0.0032), (0.72, 0.0032), (1.0, 0.0065)):
        r, z = at(t)
        p.tube([(r * math.cos(math.tau * i / 60), r * math.sin(math.tau * i / 60), z) for i in range(60)], q, "home_cane", sides=8, closed=True)


@piece("kit.homeroom.sconce_globe", pivot="wall plane, middle of the rose", contact="16 wide, 22 deep, 30 high")
def _(p):
    ob = p.lathe([(0, 0), (0.046, 0), (0.048, 0.003), (0.040, 0.010), (0.020, 0.015), (0, 0.016)], BRASS, sides=40)
    spin(p, ob, (0, 0, 0), "X", 90)
    p.tube(bend([(0, -0.012, 0.0), (0, -0.070, -0.030), (0, -0.130, -0.010), (0, -0.130, 0.040)], 0.045, 8), 0.0062, BRASS, sides=14)
    p.lathe([(0, 0), (0.016, 0), (0.036, 0.016), (0.040, 0.026), (0.036, 0.027), (0, 0.020)], BRASS, sides=36, origin=(0, -0.130, 0.036))
    n = 16
    p.lathe([(0, 0)] + [(0.074 * math.sin(math.pi * k / n), 0.074 * (1 - math.cos(math.pi * k / n))) for k in range(1, n)] + [(0, 0.148)], "homeroom_lamp", sides=44, origin=(0, -0.130, 0.056))


def hanging(p, w, h, col, row, crop, rod=DARK):
    """A cloth hung from a rod by loops, moving a little away from the wall at its foot."""
    def fn(u, v):
        t = 1 - v
        return (lerp(-w / 2, w / 2, u) + 0.003 * wob(t * 3, u, seed=3), -0.016 - 0.012 * t * (0.6 + 0.4 * math.sin(u * 9 + 1)) - 0.004 * math.sin(u * 21) * (1 - t), lerp(0.030, h - 0.050, v))
    out_front(quarter(cloth(p, fn, 60, 50, "homeroom_textiles", (1, 1), 0.003), col, row, crop))
    p.cylinder((-w / 2 - 0.045, -0.020, h - 0.030), (w / 2 + 0.045, -0.020, h - 0.030), 0.0100, rod, sides=20)
    for s in (-1, 1):
        x = s * (w / 2 + 0.045)
        turned(p, (x, -0.020, h - 0.030), (x + s * 0.035, -0.020, h - 0.030), [(0.0105, 0), (0.016, 0.4), (0.012, 0.8), (0.004, 0.98)], BRASS, sides=20)
        p.cylinder((s * w * 0.42, 0, h - 0.030), (s * w * 0.42, -0.020, h - 0.030), 0.005, BRASS, sides=12)
    m = 9
    for i in range(m):
        x = -w / 2 + w * (i + 0.5) / m
        p.box((x - 0.018, -0.0325, h - 0.062), (x + 0.018, -0.0300, h - 0.018), "home_cotton", bevel=0.0008)
        p.box((x - 0.018, -0.0325, h - 0.0195), (x + 0.018, -0.0080, h - 0.0172), "home_cotton", bevel=0.0008)
    fringe(p, [Vector(fn(i / 40, 0.0)) for i in range(41)], 0.030)


@piece("kit.homeroom.textile_tree", pivot="wall plane, bottom centre", contact="100 x 104")
def _(p):
    hanging(p, 0.98, 1.04, 0, 0, (0.005, 0.005, 0.995, 0.995))


@piece("kit.homeroom.textile_abstract", pivot="wall plane, bottom centre", contact="130 x 134")
def _(p):
    hanging(p, 1.28, 1.34, 1, 0, (0.005, 0.005, 0.995, 0.995))


@piece("kit.homeroom.picture_pond", pivot="wall plane, bottom centre", contact="84 x 66")
def _(p):
    w, h = 0.84, 0.66
    frame(p, w, h, DARK, 0.022, 0.030)
    p.box((-w / 2 + 0.012, -0.009, 0.012), (w / 2 - 0.012, 0.0, h - 0.012), "wood_pale", bevel=0.0)
    out_front(quarter(p.sheet(lambda u, v: (lerp(-w / 2 + 0.030, w / 2 - 0.030, u), -0.0105, lerp(0.030, h - 0.030, v)), 2, 2, "homeroom_textiles", (1, 1)), 0, 1, (0.01, 0.12, 0.99, 0.90)))


@piece("kit.homeroom.vase_flowers", pivot="base centre", contact="brass 14 across, 48 high")
def _(p):
    p.lathe([(0, 0), (0.044, 0), (0.046, 0.004), (0.038, 0.012), (0.062, 0.050), (0.070, 0.084), (0.056, 0.122), (0.034, 0.146), (0.036, 0.160), (0.048, 0.172), (0.045, 0.173), (0.032, 0.160), (0, 0.150)], BRASS, sides=48)
    rng = p.rng
    for k in range(15):
        a = k * 2.399
        lean = rng.uniform(0.06, 0.17)
        tip = Vector((math.cos(a) * lean, math.sin(a) * lean, rng.uniform(0.335, 0.450)))
        root = Vector((math.cos(a) * 0.012, math.sin(a) * 0.012, 0.150))
        mid = root.lerp(tip, 0.55) + Vector((0, 0, 0.030))
        p.tube(bend([root, mid, tip], 0.05, 4), 0.0018, "homeroom_leaf", sides=5)
        for j in range(9):                                         # a spike of small white bells, larger at its foot
            t = 0.52 + 0.054 * j
            q = root.lerp(tip, t) + Vector((0, 0, 0.030 * math.sin(math.pi * t)))
            b = j * 2.4 + k
            r = 0.0125 * (1.15 - 0.09 * j)
            o = q + Vector((math.cos(b), math.sin(b), 0.2)) * 0.012
            p.lathe([(0, 0.0), (r * 0.5, r * 0.15), (r * 0.8, r * 0.8), (r * 1.1, r * 1.35), (r * 0.7, r * 0.9), (0, r * 0.5)], "homeroom_flower", sides=8, origin=o)
        if k % 2:
            leaf(p, root.lerp(tip, 0.35), (math.cos(a + 0.6), math.sin(a + 0.6), 0.7), 0.10, 0.6)


@piece("kit.homeroom.table_runner", pivot="table top, centre; along X", contact="120 x 34, the ends hang 16")
def _(p):
    def fn(u, v):
        s = (u - 0.5) * 1.55
        y = (v - 0.5) * 0.34 + 0.002 * wob(s * 3, seed=2)
        edge, r = 0.604, 0.008
        a = abs(s)
        k = 1 if s > 0 else -1
        if a < edge:
            return (s, y, 0.0022 + 0.0006 * wob(s * 3, v * 2, seed=5))
        d = a - edge
        q = min(1.0, d / (r * math.pi / 2))
        if q < 1:
            return (k * (edge + r * math.sin(q * math.pi / 2)), y, 0.0022 - r * (1 - math.cos(q * math.pi / 2)))
        d -= r * math.pi / 2
        return (k * (edge + r + 0.004 * math.sin(v * 11 + k) * min(1, d / 0.08)), y, 0.0022 - r - d)
    ob = cloth(p, fn, 120, 16, "homeroom_gamcha", (1.0, 1.0), 0.0022)
    scale_uv(ob, 1.0, 1.0)
    for e in (0.0, 1.0):
        fringe(p, [Vector(fn(e, i / 24)) for i in range(25)], 0.030)


@piece("kit.homeroom.cushions_divan", pivot="as kit.home.divan", contact="lie on the seat at 42, within its back")
def _(p):
    """Two printed cushions against the back rail and a fringed throw over the seat's near end."""
    for x, m, w, turn, seed in ((-0.30, "homeroom_leafprint", 0.42, 6, 3), (0.02, "home_cotton_ochre", 0.38, -8, 5), (0.33, "homeroom_leafprint", 0.42, -4, 8)):
        n = len(p.objects)
        H.pillow(p, (0, 0, 0), w, w, 0.14, m, seed=seed)
        for o in list(p.objects)[n:]:
            o.data.transform(Matrix.Translation((x, 0.150, 0.640)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(66), 4, "X") @ Matrix.Translation((0, 0, -0.06)))

    def throw(u, v):
        s = v * 1.02
        x = lerp(-0.60, -0.36, u) * 1.0 + 0.010 * wob(s * 3, seed=4)
        fold = 0.006 * math.sin(u * 16 + 2 * wob(s * 2, seed=6))
        if s < 0.52:
            return (x, 0.18 - s, 0.4345 + 0.004 + max(0, fold))
        d = s - 0.52
        k = min(1.0, d / 0.04)
        return (x, -0.340 - 0.018 * math.sin(k * math.pi / 2) - max(0, fold) * k, 0.4385 - 0.020 * (1 - math.cos(k * math.pi / 2)) - max(0.0, d - 0.04))
    cloth(p, throw, 30, 90, "homeroom_linen", (1.0, 1.0), 0.0035)
    fringe(p, [Vector(throw(i / 24, 1.0)) for i in range(25)], 0.036)


@piece("kit.homeroom.curtain_print", pivot="room face of the wall, centre of the window at its clear foot", contact="as kit.home.window_curtain_pair, to 40 below the sill")
def _(p):
    """A pair of printed cotton curtains on a brass rod, drawn back to either side."""
    y, z1, z0 = -0.080, 1.480, -0.42
    p.cylinder((-0.92, y, z1), (0.92, y, z1), 0.0110, BRASS, sides=24)
    for s in (-1, 1):
        turned(p, (s * 0.92, y, z1), (s * 0.985, y, z1), [(0.0115, 0), (0.0115, 0.12), (0.022, 0.5), (0.018, 0.75), (0.006, 0.98)], BRASS, sides=24)
        p.cylinder((s * 0.86, 0, z1), (s * 0.86, y, z1), 0.0065, BRASS, sides=16)
        p.cylinder((s * 0.86, 0, z1), (s * 0.86, -0.005, z1), 0.022, BRASS, sides=24)

        def fn(u, v, s=s):
            t = 1 - v
            a, b = 0.500 - 0.02 * math.sin(math.pi * t), 0.895
            f = math.tau * 7.0 * (u + 0.02 * wob(u * 2, t * 0.7, seed=3 + s))
            depth = 0.024 + 0.010 * t
            return (s * (lerp(a, b, u) + 0.008 * math.cos(f)), y - 0.004 - depth * (0.5 + 0.5 * math.sin(f)), lerp(z1 + 0.012, z0, t) + 0.006 * wob(u * 4, seed=7) * t)
        ob = cloth(p, fn, 112, 60, "homeroom_leafprint", (1.0, 1.0), 0.0018)
        scale_uv(ob, 1.7, 3.8)
        for i in range(8):
            x = s * lerp(0.50, 0.885, i / 7)
            p.tube([(x, y + 0.0175 * math.cos(math.tau * q / 18), z1 + 0.0175 * math.sin(math.tau * q / 18)) for q in range(18)], 0.0020, BRASS, sides=6, closed=True)


@piece("kit.homeroom.mirror_shelf", pivot="wall plane, bottom centre", contact="46 x 74, 12 deep")
def _(p):
    """A hall mirror over a narrow shelf with a comb and a small dish; three pegs below."""
    n = len(p.objects)
    frame(p, 0.44, 0.60, "teak", 0.020, 0.026)
    p.box((-0.205, -0.010, 0.015), (0.205, -0.004, 0.585), "home_mirror", bevel=0.0)
    p.box((-0.210, -0.004, 0.010), (0.210, 0.0, 0.590), "wood_pale", bevel=0.0)
    p.move(list(p.objects)[n:], (0, 0, 0.140))
    p.box((-0.230, -0.115, 0.095), (0.230, -0.001, 0.115), "teak", bevel=0.004, segments=3, grain="x")
    p.box((-0.215, -0.020, 0.020), (0.215, -0.001, 0.0948), "teak", bevel=0.003, segments=2, grain="x")
    for x in (-0.15, 0.0, 0.15):
        turned(p, (x, -0.018, 0.052), (x, -0.075, 0.066), [(0.007, 0), (0.0055, 0.5), (0.010, 0.75), (0.011, 0.9), (0.006, 0.99)], "teak", sides=16)
    p.lathe([(0, 0), (0.022, 0), (0.042, 0.014), (0.043, 0.017), (0.040, 0.016), (0.020, 0.003), (0, 0.003)], BRASS, sides=32, origin=(0.13, -0.060, 0.1152))
    p.box((-0.150, -0.078, 0.1152), (-0.020, -0.068, 0.1190), "home_leather", bevel=0.001)
    for i in range(24):
        x = -0.147 + 0.0053 * i
        p.box((x, -0.0680, 0.1156), (x + 0.0026, -0.0490, 0.1184), "home_leather", bevel=0.0)


# ------------------------------------------------------------ paint and floor of the better-off homes, one skin for each room
WIN = (0.62, 0.72, 2.13)                                           # half width, foot and head of a window's hole, behind its frame
DOOR = 0.50
SKINS = {
    "living": dict(room="trim_living", doors={"n": [2.0, 5.0], "e": [3.65]}, windows={"s": [1.70, 4.50]}, feature="w"),
    "sleeping": dict(room="trim_sleeping", doors={"s": [2.0]}, windows={"n": [3.0]}, feature="w"),
    "entry": dict(room="trim_entry", doors={"s": [7.0], "w": [3.65], "n": [8.6]}, windows={"s": [8.8]}, feature=""),
}


def skin(p, room, doors, windows, feature, wall, accent, floor):
    """Three millimetres of new plaster over each wall with every door and window left open, and a new floor of the same thickness."""
    from kit_homeroom import ROOMS
    r = ROOMS[room]
    cu, cv = (r["u0"] + r["u1"]) / 2, (r["v0"] + r["v1"]) / 2
    x0, x1, y0, y1 = r["u0"] - cu, r["u1"] - cu, r["v0"] - cv, r["v1"] - cv
    t, top = 0.003, 2.74
    for key, line, inward, a0, a1, mid in (("s", y0, 1, x0, x1, cu), ("n", y1, -1, x0, x1, cu), ("w", x0, 1, y0, y1, cv), ("e", x1, -1, y0, y1, cv)):
        mat = accent if key == feature else wall
        holes = [(c - DOOR, c + DOOR, 0.0, 2.150) for c in doors.get(key, [])] + [(c - WIN[0], c + WIN[0], WIN[1], WIN[2]) for c in windows.get(key, [])]
        rects, cursor = [], a0
        for a, b, z0, z1 in sorted(holes):
            a, b = a - mid, b - mid
            rects += [(cursor, a, 0.0, top), (a, b, z1, top)] + ([(a, b, 0.0, z0)] if z0 > 0 else [])
            cursor = b
        rects.append((cursor, a1, 0.0, top))
        for a, b, z0, z1 in rects:
            lo, hi = sorted((line, line + inward * t))
            if key in "sn":
                p.box((a, lo, z0), (b, hi, z1), mat, bevel=0.0)
            else:
                p.box((lo, a, z0), (hi, b, z1), mat, bevel=0.0)
    p.box((x0, y0, 0.0), (x1, y1, t), floor, bevel=0.0)


def _skin(name, spec, tier, mats):
    @piece("kit.homeroom.skin_%s_%d" % (name, tier), pivot="floor, middle of the room", contact="as " + spec["room"])
    def _(p):
        skin(p, wall=mats[0], accent=mats[1], floor=mats[2], **spec)


for _n, _s in SKINS.items():
    _skin(_n, _s, 3, ("homeroom_wall_cream", "homeroom_wall_teal", "homeroom_terrazzo"))
    _skin(_n, _s, 4, ("homeroom_wall_ivory", "homeroom_wall_ivory", "homeroom_marble"))
