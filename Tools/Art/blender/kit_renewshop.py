"""Tidy small shops: timber fronts with clear glass and things to look at behind it, awnings, sign boards, plates.

    blender -b --factory-startup --python build_kit.py -- --modules kit_renewshop --out D:\\PWWork\\artlab\\fbx\\renewshop

Each shop comes twice, 260 wide and 235 high as the rolling shutter it replaces:
  front_<kind>       stands on a solid wall and comes 34 cm forward (less than the door step already does); the room behind the glass is
                     drawn in 30 cm with narrowing walls, so it reads as a few metres when you walk past.
  front_<kind>_deep  needs the wall cut open 260 x 235 and 160 deep; same front, real shelves.
Words are never modelled: sign_face stays blank and the game sets the shop's invented name on it (Data/Content/city_style/city_style.kolkata_renewed.json.draft)."""
import math

import kit_renew_lib as rl
from kit_renew_lib import IRON, SHUTTER, adopt, nf, tuft
from pwkit import piece

BOOKS = ["renew_paint_book", "renew_paint_red", "renew_paint_cobalt", "renew_paint_cream", "renew_paint_marigold", "renew_paint_white", "renew_shutter_oxide", "renew_shutter_indigo"]
TEAK = "renew_teak_oiled"
L, R, TOP = -1.30, 1.30, 2.35


class Room:
    """The space behind the glass: x and z shrink toward the back wall when the room is only suggested."""

    def __init__(self, p, y0, depth, squeeze):
        self.p, self.y0, self.y1, self.k = p, y0, y0 + depth, squeeze
        self.deep = depth > 1.0
        k = squeeze
        a, lo, hi = 1.15, 0.03, 2.24
        b, zl, zh = a * k, lo + (1 - k) * 1.1, hi - (1 - k) * 0.55
        F, B = [(-a, y0, lo), (a, y0, lo), (a, y0, hi), (-a, y0, hi)], [(-b, self.y1, zl), (b, self.y1, zl), (b, self.y1, zh), (-b, self.y1, zh)]
        for i, mat in enumerate(("renew_oxide_waxed", "northfacade_room_wall", "northfacade_room_ceiling", "northfacade_room_wall")):
            j = (i + 1) % 4
            self.quad(F[i], F[j], B[j], B[i], mat)
        self.quad(*B, "northfacade_room_back")
        self.b, self.zl, self.zh = b, zl, zh

    def quad(self, a, b, c, d, mat):
        def fn(u, v):
            return tuple((a[i] * (1 - u) + b[i] * u) * (1 - v) + (d[i] * (1 - u) + c[i] * u) * v for i in range(3))
        self.p.sheet(fn, 1, 1, mat, (1, 1), thickness=0.008)

    def shelves(self, x0, x1, rows, fill, foot=0.0):
        """A case of shelves on the back wall between x0 and x1 (shares of the wall); fill(x, y, z, width, height, depth) puts things on one."""
        p, d = self.p, 0.26 if self.deep else 0.055
        a, b = -self.b + 2 * self.b * x0, -self.b + 2 * self.b * x1
        lo, hi = self.zl + 0.02 + foot, self.zh - 0.16
        y1 = self.y1 - 0.004
        t = 0.018 if self.deep else 0.010
        for x in (a, b - t):
            p.box((x, y1 - d, self.zl), (x + t, y1, hi + t), TEAK, bevel=0.002, segments=1, grain="z")
        for i in range(rows + 1):
            z = lo + (hi - lo) * i / rows
            p.box((a, y1 - d, z), (b, y1, z + t), TEAK, bevel=0.002, segments=1, grain="x")
            if i < rows:
                fill(a + t, b - t, y1 - d + 0.004, z + t, (hi - lo) / rows - t, d - 0.008)

    def lamp(self, x, z, r=0.05):
        p, y = self.p, self.y0 + (self.y1 - self.y0) * (0.45 if not self.deep else 0.35)
        p.lathe([(0.0, -r), (r * 0.72, -r * 0.7), (r, 0.0), (r * 0.72, r * 0.7), (r * 0.3, r), (0.0, r)], "renew_lamp_warm", sides=20, origin=(x, y, z))
        p.cylinder((x, y, z + r), (x, y, 2.20), 0.003, IRON, sides=6, bevel=0.0)


def books(p, x0, x1, y, z, h, d):
    x = x0 + 0.006
    while x < x1 - 0.03:
        if p.rng.random() < 0.07:
            x += p.rng.uniform(0.02, 0.07)
            continue
        run, mat = p.rng.randrange(1, 5), p.rng.choice(BOOKS)
        w, tall = p.rng.uniform(0.014, 0.034), h * p.rng.uniform(0.62, 0.90)
        for _i in range(run):
            if x + w > x1:
                return
            p.box((x, y + 0.002 * p.rng.random(), z), (x + w - 0.0012, y + d, z + tall * p.rng.uniform(0.97, 1.0)), mat, bevel=0.0012, segments=1)
            x += w


def jars(p, x0, x1, y, z, h, d):
    n = max(3, int((x1 - x0) / max(0.07, h * 0.62)))
    for i in range(n):
        r = min(d * 0.48, (x1 - x0) / n * 0.42, h * 0.30)
        x, tall = x0 + (x1 - x0) * (i + 0.5) / n, h * p.rng.uniform(0.62, 0.78)
        kind = p.rng.choice(["goods_orange", "goods_yellow", "renew_teak_oiled", "renew_paint_cream", "renew_terracotta"])
        p.lathe([(0.0, 0.0), (r * 0.95, 0.0), (r, tall * 0.08), (r, tall * 0.72), (r * 0.7, tall * 0.84), (0.0, tall * 0.84)], kind, sides=14, origin=(x, y + d / 2, z))
        p.lathe([(0.0, tall * 0.84), (r * 0.74, tall * 0.84), (r * 0.74, tall * 0.97), (0.0, tall)], "renew_brass_hand", sides=14, origin=(x, y + d / 2, z))


def boxes(p, x0, x1, y, z, h, d):
    x = x0 + 0.01
    while x < x1 - 0.08:
        w = p.rng.uniform(0.07, 0.15)
        if x + w > x1:
            break
        z0, mat = z, p.rng.choice(BOOKS)
        while z0 < z + h * 0.62:
            t = h * p.rng.uniform(0.16, 0.30)
            p.box((x, y, z0), (x + w - 0.006, y + d, z0 + t - 0.001), mat, bevel=0.0015, segments=1)
            z0 += t
            mat = p.rng.choice(BOOKS) if p.rng.random() < 0.5 else mat
        x += w


def clock(p, x, y, z, r, mat=TEAK, hour=10, minute=9):
    """A round clock on the plane y, facing -Y. No numerals: twelve marks."""
    from mathutils import Matrix
    first = len(p.objects)
    p.lathe([(0.0, 0.0), (r, 0.0), (r, 0.012), (r * 0.98, 0.022), (r * 0.86, 0.024), (r * 0.84, 0.012), (0.0, 0.012)], mat, sides=32)
    p.lathe([(0.0, 0.0125), (r * 0.84, 0.0125)], "renew_paint_white", sides=32)
    nf.turn(p, p.objects[first:], Matrix.Rotation(math.pi / 2, 4, "X"))
    for i in range(12):
        a = math.tau * i / 12
        nf.bar(p, (r * 0.68 * math.sin(a), -0.0135, r * 0.68 * math.cos(a)), (r * 0.79 * math.sin(a), -0.0135, r * 0.79 * math.cos(a)), r * 0.04, 0.001, IRON, bevel=0.0)
    for a, n, w in ((math.tau * (hour + minute / 60) / 12, 0.45, 0.055), (math.tau * minute / 60, 0.68, 0.035)):
        nf.bar(p, (0, -0.0155, 0), (r * n * math.sin(a), -0.0155, r * n * math.cos(a)), r * w, 0.0015, IRON, bevel=0.0)
    nf.turn(p, p.objects[first:], Matrix.Translation((x, y, z)))


# ------------------------------------------------------------ what each shop shows: (room, front plane y of the window shelf, its depth)
def fill_book(s, y, d, z):
    p = s.p
    s.shelves(0.02, 0.98, 6, lambda *a: books(p, *a))
    x = -1.08
    while x < 0.10:                                           # new books stand open-faced on small rests, some lie in piles
        w = p.rng.uniform(0.12, 0.17)
        if p.rng.random() < 0.68:
            p.box((x, y + 0.02, z), (x + w, y + 0.034, z + w * 1.42), p.rng.choice(BOOKS), bevel=0.0015, segments=1, rot=(-12, 0, 0))
            p.box((x + w * 0.16, y + 0.0165, z + w * 0.95), (x + w * 0.84, y + 0.0185, z + w * 1.12), "renew_paint_cream", bevel=0.0, rot=(-12, 0, 0), pivot=(x, y + 0.027, z + w * 0.71))
        else:
            q = z
            for _k in range(p.rng.randrange(3, 7)):
                t = p.rng.uniform(0.014, 0.03)
                e = p.rng.uniform(-0.008, 0.008)
                p.box((x + e, y + 0.015, q), (x + w + e, y + 0.015 + min(d * 0.8, 0.17), q + t - 0.001), p.rng.choice(BOOKS), bevel=0.0012, segments=1)
                q += t
        x += w + p.rng.uniform(0.02, 0.05)


def cup(p, x, y, z, r=0.028):
    p.lathe([(0.0, 0.0), (r * 0.62, 0.0), (r * 0.9, r * 1.5), (r, r * 2.1), (r * 0.90, r * 2.1), (r * 0.78, r * 1.4), (0.0, r * 0.5)], "renew_terracotta", sides=16, origin=(x, y, z))


def fill_tea(s, y, d, z):
    p = s.p
    s.shelves(0.02, 0.62, 4, lambda *a: jars(p, *a), foot=0.55)
    for i in range(11):
        cup(p, -1.06 + i * 0.062, y + 0.035, z)
        if i % 2:
            cup(p, -1.06 + i * 0.062, y + 0.092, z)
    jars(p, -0.36, 0.16, y + 0.02, z, 0.33, min(d, 0.13))
    kx, ky = -0.72, y + min(0.10, d * 0.5)                     # the big kettle, on its trivet above the cups
    p.box((kx - 0.17, ky - 0.03, z + 0.115), (kx + 0.17, ky + 0.06, z + 0.13), TEAK, bevel=0.003, grain="x")
    r = 0.095
    p.lathe([(0.0, 0.0), (r * 0.8, 0.0), (r, 0.03), (r, 0.075), (r * 0.72, 0.125), (r * 0.42, 0.142), (r * 0.42, 0.150), (r * 0.12, 0.165), (0.016, 0.185), (0.0, 0.19)], "renew_brass_hand", sides=32, origin=(kx, ky + 0.02, z + 0.13))
    p.tube([(kx + r * 0.9, ky + 0.02, z + 0.175), (kx + r * 1.35, ky + 0.02, z + 0.215), (kx + r * 1.55, ky + 0.02, z + 0.27)], 0.012, "renew_brass_hand", sides=10)
    p.tube([(kx - r * 0.7, ky + 0.02, z + 0.26), (kx - r * 0.5, ky + 0.02, z + 0.36), (kx + r * 0.5, ky + 0.02, z + 0.36), (kx + r * 0.7, ky + 0.02, z + 0.26)], 0.007, IRON, sides=8)


def fill_clock(s, y, d, z):
    p = s.p
    k, b = s.k, s.b
    spots = [(-0.72, 1.62, 0.15), (-0.36, 1.72, 0.10), (-0.02, 1.58, 0.17), (0.36, 1.72, 0.11), (0.70, 1.60, 0.14), (-0.55, 1.28, 0.10), (-0.22, 1.27, 0.13), (0.14, 1.22, 0.09), (0.46, 1.28, 0.13), (0.78, 1.25, 0.08)]
    for i, (x, h, r) in enumerate(spots):
        clock(p, x * b, s.y1 - 0.010, h, r * k, (TEAK, "renew_brass_hand", SHUTTER)[i % 3], p.rng.randrange(12), p.rng.randrange(60))
    s.shelves(0.05, 0.95, 1, lambda *a: boxes(p, a[0], a[1], a[2], a[3], 0.22, a[5])) if s.deep else None
    for i in range(5):                                        # table clocks and a tray of small parts in the window
        x, r = -0.98 + i * 0.27, (0.085, 0.060, 0.075, 0.055, 0.080)[i]
        p.box((x - r * 1.15, y + 0.03, z), (x + r * 1.15, y + 0.075, z + 0.022), TEAK, bevel=0.003)
        p.box((x - r * 1.05, y + 0.038, z + 0.02), (x + r * 1.05, y + 0.072, z + 0.02 + r * 2.2), TEAK, bevel=0.012, segments=3)
        clock(p, x, y + 0.038, z + 0.02 + r * 1.12, r * 0.92, "renew_brass_hand", p.rng.randrange(12), p.rng.randrange(60))


def fill_paper(s, y, d, z):
    p = s.p
    s.shelves(0.02, 0.98, 6, lambda *a: (boxes if p.rng.random() < 0.6 else books)(p, *a))
    for i in range(6):                                        # pots of pens and brushes
        x, r = -1.05 + i * 0.13, 0.032
        p.lathe([(0.0, 0.0), (r, 0.0), (r, 0.09), (r * 0.9, 0.09), (r * 0.9, 0.02), (0.0, 0.02)], p.rng.choice(BOOKS), sides=16, origin=(x, y + 0.05, z))
        for _k in range(6):
            a, e = p.rng.uniform(0, 6.28), p.rng.uniform(0.4, 0.9)
            p.cylinder((x, y + 0.05, z + 0.02), (x + math.cos(a) * r * e, y + 0.05 + math.sin(a) * r * e, z + p.rng.uniform(0.14, 0.18)), 0.0033, p.rng.choice(BOOKS), sides=6, bevel=0.0)
    for i in range(7):                                        # rolls of paper, standing
        x = -0.22 + i * 0.052
        p.cylinder((x, y + 0.06, z), (x + 0.004, y + 0.065, z + p.rng.uniform(0.30, 0.44)), 0.021, p.rng.choice(BOOKS), sides=14, bevel=0.001)
    for i in range(5):                                        # paper kites hang in the light
        x, h = -0.98 + i * 0.27, 1.42 + 0.10 * (i % 2)
        p.extrude([(x, h - 0.13), (x + 0.11, h), (x, h + 0.11), (x - 0.11, h)], 0.002, ("renew_paint_marigold", "renew_paint_red", "renew_paint_cream", "renew_paint_book", "renew_paint_cobalt")[i], at=y + 0.05, bevel=0.0)
        p.cylinder((x, y + 0.051, h + 0.10), (x, y + 0.051, 1.92), 0.0015, IRON, sides=6, bevel=0.0)


def fill_sweets(s, y, d, z):
    p = s.p
    s.shelves(0.02, 0.62, 4, lambda *a: jars(p, *a), foot=0.55)
    deep = min(d * 0.85, 0.30)
    for i in range(5):
        x0 = -1.10 + i * 0.255
        p.box((x0, y + 0.02, z), (x0 + 0.235, y + 0.02 + deep, z + 0.016), "renew_zinc", bevel=0.004)
        kind = ("goods_orange", "renew_paint_cream", "renew_terracotta", "goods_yellow", "renew_paint_white")[i]
        for a in range(5):
            for b in range(max(1, int(deep / 0.046))):
                q = (x0 + 0.028 + a * 0.045, y + 0.045 + b * 0.046, z + 0.016)
                if kind == "renew_terracotta":
                    cup(p, *q, 0.019)
                elif kind == "goods_yellow":
                    p.box((q[0] - 0.017, q[1] - 0.017, q[2]), (q[0] + 0.017, q[1] + 0.017, q[2] + 0.022), kind, bevel=0.004)
                else:
                    p.lathe([(0.0, 0.0), (0.012, 0.0), (0.020, 0.012), (0.020, 0.020), (0.012, 0.032), (0.0, 0.036)], kind, sides=12, origin=q)
    p.box((-1.12, y + 0.03, z + 0.26), (0.18, y + 0.03 + deep * 0.75, z + 0.268), "renew_glass_shop", bevel=0.0)
    for i in range(6):
        cup(p, -1.0 + i * 0.21, y + 0.03 + deep * 0.36, z + 0.268, 0.042)


KINDS = {"book": fill_book, "tea": fill_tea, "clock": fill_clock, "paper": fill_paper, "sweets": fill_sweets}


def shop(p, kind, deep):
    y = 0.04 if deep else -0.30                               # plane of the glass
    back = 1.55 if deep else -0.012
    face, s = y - 0.035, SHUTTER
    flip = kind in ("tea", "paper")
    room = Room(p, y + 0.02, back - y - 0.02, 1.0 if deep else 0.80)
    # Ends: panelled pilasters with a foot and a cap.
    for e in (-1, 1):
        x0, x1 = sorted((e * 1.30, e * 1.15))
        p.box((x0, face, 0.0), (x1, back if deep else 0.0, 2.27), s, bevel=0.004, grain="z")
        p.box((x0 + 0.030, face - 0.010, 0.62), (x1 - 0.030, face + 0.005, 2.02), s, bevel=0.006, grain="z")
        for z0, z1, o in ((0.0, 0.17, 0.014), (0.17, 0.19, 0.008), (2.10, 2.13, 0.010), (2.13, 2.20, 0.016)):
            p.box((x0 - 0.0, face - o, z0), (x1 + 0.0, face + 0.01, z1), s if z0 else "renew_sandstone_cut", bevel=0.004)
    if not deep:                                              # closed cheeks and lid between the front and the wall
        p.box((-1.30, face, 2.24), (1.30, 0.0, 2.27), s, bevel=0.0, grain="x")
    nf.sweep(p, [(-1.30, 0.0), (-1.30, face), (1.30, face), (1.30, 0.0)], [(-0.02, 2.26), (0.010, 2.26), (0.014, 2.272), (0.020, 2.290), (0.040, 2.306), (0.044, 2.322), (0.044, 2.338), (0.030, 2.345), (-0.02, 2.350)], s)
    # Window side: panelled riser, a deep sill board, clear glass in slim bars.
    wx0, wx1, dx0, dx1 = -1.15, 0.20, 0.27, 1.15
    zs, zt, zh = 0.52, 1.93, 2.24
    first = len(p.objects)
    p.box((wx0, face + 0.012, 0.0), (wx1, y + 0.02, zs - 0.03), s, bevel=0.0, grain="x")
    p.box((wx0, face, 0.0), (wx1, face + 0.02, 0.10), "renew_sandstone_cut", bevel=0.003, grain="x")
    n = 3
    for i in range(n):
        a, b = wx0 + (wx1 - wx0) * i / n + 0.035, wx0 + (wx1 - wx0) * (i + 1) / n - 0.035
        p.box((a, face - 0.002, 0.15), (b, face + 0.02, zs - 0.075), s, bevel=0.009, segments=1, grain="x")
    p.box((wx0, face - 0.022, zs - 0.032), (wx1, back - 0.02 if not deep else y + 0.52, zs), TEAK, bevel=0.004, grain="x")
    for x in (wx0 + 0.02, (wx0 + wx1) / 2, wx1 - 0.02):
        p.box((x - 0.018, face, zs), (x + 0.018, y + 0.018, zt), s, bevel=0.004, grain="z")
    for a, b in ((wx0 + 0.03, (wx0 + wx1) / 2), ((wx0 + wx1) / 2, wx1 - 0.03)):
        p.box((a, y - 0.003, zs), (b, y + 0.003, zt), "renew_glass_shop", bevel=0.0)
    # Transom and small top lights, the outer ones coloured.
    p.box((-1.15, face - 0.006, zt), (1.15, y + 0.022, zt + 0.045), s, bevel=0.004, grain="x")
    p.box((-1.15, face, zh - 0.03), (1.15, y + 0.022, zh + 0.03), s, bevel=0.0, grain="x")
    m = 10
    for i in range(m):
        a, b = -1.15 + 2.30 * i / m, -1.15 + 2.30 * (i + 1) / m
        c = {0: "renew_fanlight_amber", 9: "renew_fanlight_amber", 1: "renew_fanlight_leaf", 8: "renew_fanlight_leaf"}.get(i, "renew_glass_old")
        p.box((a, y - 0.002, zt + 0.04), (b, y + 0.002, zh - 0.025), c, bevel=0.0)
        if i:
            p.box((a - 0.009, face + 0.008, zt + 0.04), (a + 0.009, y + 0.014, zh - 0.025), s, bevel=0.002, grain="z")
    # The door: glass above, a panel and a brass kick plate below, brass pull, a stone step.
    p.box((wx1 - 0.002, face, 0.0), (dx0, y + 0.03, zt), s, bevel=0.004, grain="z")
    a, b, q = dx0 + 0.012, dx1 - 0.012, y - 0.005
    for lo, hi in (((a, 0.05), (a + 0.085, zt - 0.012)), ((b - 0.085, 0.05), (b, zt - 0.012)), ((a, 0.05), (b, 0.24)), ((a, 0.74), (b, 0.84)), ((a, zt - 0.11), (b, zt - 0.012))):
        p.box((lo[0], q - 0.022, lo[1]), (hi[0], q + 0.022, hi[1]), s, bevel=0.004)
    p.box((a + 0.08, q - 0.008, 0.23), (b - 0.08, q + 0.008, 0.75), s, bevel=0.0)
    p.box((a + 0.125, q - 0.017, 0.29), (b - 0.125, q + 0.012, 0.69), s, bevel=0.009, segments=1)
    p.box((a + 0.02, q - 0.025, 0.07), (b - 0.02, q - 0.020, 0.21), "renew_brass_hand", bevel=0.001)
    p.box((a + 0.08, q - 0.003, 0.83), (b - 0.08, q + 0.003, zt - 0.10), "renew_glass_shop", bevel=0.0)
    p.tube([(a + 0.045, q - 0.022, 0.95), (a + 0.045, q - 0.060, 0.97), (a + 0.045, q - 0.060, 1.21), (a + 0.045, q - 0.022, 1.23)], 0.009, "renew_brass_hand", sides=12)
    p.box((dx0 - 0.03, face - 0.055, 0.0), (dx1 + 0.02, y + 0.03, 0.045), "renew_marble_white", bevel=0.006, segments=3)
    KINDS[kind](room, y + 0.012, (back - 0.03 if not deep else y + 0.50) - y - 0.02, zs)
    room.lamp(-0.62, 1.70 if kind != "paper" else 1.78, 0.055)
    room.lamp(0.68, 1.70, 0.050)
    p.box((wx0 + 0.04, y + 0.030, zt - 0.012), (wx1 - 0.04, y + 0.045, zt + 0.002), "renew_lamp_shop", bevel=0.0)      # a strip behind the transom lights the shelf
    if flip:                                                  # tea and paper have the door on the left, so a row does not repeat
        for ob in p.objects:
            for v in ob.data.vertices:
                v.co.x = -v.co.x
            ob.data.flip_normals()


for _kind in KINDS:
    for _deep in (False, True):
        @piece(f"kit.renewshop.front_{_kind}" + ("_deep" if _deep else ""), restores="kit.facade.shutter_closed_a", **(dict(opening=[260, 235, "rect"], recess_cm=165) if _deep else {}))
        def _(p, kind=_kind, deep=_deep):
            shop(p, kind, deep)

# ------------------------------------------------------------ awnings: plain weave, faded colours that sit beside limewash
for _w, _c, _old in ((220, "rust", "cloth_red"), (260, "indigo", "cloth_blue"), (300, "leaf", "cloth_green")):
    for _name, _mat in (("", "renew_canvas_" + _c), ("_cream", "renew_canvas_cream")):
        adopt(f"kit.facade.awning_canvas_{_w}", f"kit.renewshop.awning_{_w}{_name}",
              {**{k: _mat for k in ("cloth_red", "cloth_blue", "cloth_green", "facade_steel_red", "facade_steel_blue", "facade_steel_green")}, "cloth": "renew_canvas_cream", "steel_bare": "renew_brass_hand"})


# ------------------------------------------------------------ signs
def board(p, w, h, mat, lamps, plate=False):
    """A sign face in a moulded frame; two or three swan lamps light it from above."""
    a = w / 2
    p.box((-a + 0.03, -0.045, 0.03), (a - 0.03, 0.0, h - 0.03), mat, bevel=0.0)
    p.box((-a + 0.052, -0.052, 0.052), (a - 0.052, -0.040, h - 0.052), "sign_face", bevel=0.0)
    prof = [(0.0, 0.0), (0.0, 0.052), (0.010, 0.066), (0.022, 0.070), (0.034, 0.060), (0.046, 0.058), (0.056, 0.050), (0.056, 0.030)]
    nf.sweep(p, [(-a, 0.0), (-a, h), (a, h), (a, 0.0)], [(-o, d) for o, d in prof][::-1], mat, plane="xz", side=-1, closed=True, bevel=0.0)
    for x in lamps:
        p.tube([(x, -0.03, h - 0.012), (x, -0.050, h + 0.055), (x, -0.105, h + 0.060), (x, -0.135, h + 0.028)], 0.006, IRON, sides=10)
        p.lathe([(0.0, 0.030), (0.016, 0.030), (0.020, 0.018), (0.052, -0.010), (0.056, -0.018), (0.050, -0.018), (0.016, 0.010), (0.0, 0.010)], IRON, sides=24, origin=(x, -0.142, h + 0.012))
        p.lathe([(0.0, 0.006), (0.018, 0.002), (0.022, -0.010), (0.012, -0.020), (0.0, -0.023)], "renew_lamp_shop", sides=14, origin=(x, -0.142, h + 0.012))


for _c in ("teak", "green", "cobalt", "red", "cream"):
    @piece(f"kit.renewshop.sign_300_{_c}", restores="kit.facade.sign_board_300", face_cm=[289, 34])
    def _(p, c=_c):
        board(p, 3.00, 0.45, "renew_board_" + c, (-1.0, 0.0, 1.0))


@piece("kit.renewshop.sign_144", restores="kit.facade.sign_board_144", face_cm=[133, 30])
def _(p):
    board(p, 1.44, 0.41, "renew_board_teak", (0.0,))


@piece("kit.renewshop.blade_sign", restores="kit.facade.blade_sign", face_cm=[54, 34], note="square to the wall, two faces, a hood lamp each side")
def _(p):
    p.box((-0.016, -0.630, 0.03), (0.016, -0.075, 0.38), "sign_face", bevel=0.0)
    for y0, z0, y1, z1 in ((-0.65, 0.01, -0.055, 0.035), (-0.65, 0.375, -0.055, 0.40), (-0.65, 0.03, -0.625, 0.38), (-0.08, 0.03, -0.055, 0.38)):
        p.box((-0.024, y0, z0), (0.024, y1, z1), "renew_board_teak", bevel=0.005, segments=2)
    p.box((-0.030, -0.010, 0.02), (0.030, 0.0, 0.47), IRON, bevel=0.003)
    p.tube([(0, 0, 0.445), (0, -0.66, 0.445)], 0.009, IRON, sides=12)
    p.lathe([(0.0, -0.016), (0.016, 0.0), (0.0, 0.016)], IRON, sides=12, origin=(0, -0.665, 0.445))
    for y in (-0.56, -0.15):
        p.cylinder((0, y, 0.40), (0, y, 0.445), 0.005, IRON, sides=8)
    p.tube([(0, -a, b) for a, b in nf.spiral(0.085, 0.36 - 0.0, 0.060, 0.012, 160, 1.3, 22)], 0.0055, IRON, sides=8)


@piece("kit.renewshop.street_plate", face_cm=[84, 20], note="enamel street name, 90 x 26, white border; fix it 260 to 320 up on a corner")
def _(p):
    p.box((-0.45, -0.012, 0.0), (0.45, 0.0, 0.26), "renew_board_cobalt", bevel=0.004, segments=3)
    p.box((-0.435, -0.0132, 0.015), (0.435, -0.010, 0.245), "renew_paint_white", bevel=0.0)
    p.box((-0.425, -0.0144, 0.025), (0.425, -0.010, 0.235), "renew_board_cobalt", bevel=0.0)
    p.box((-0.415, -0.0152, 0.035), (0.415, -0.010, 0.225), "sign_face", bevel=0.0)
    for x in (-0.432, 0.432):
        p.cylinder((x, -0.012, 0.13), (x, -0.017, 0.13), 0.006, "renew_brass_hand", sides=12, bevel=0.001)


@piece("kit.renewshop.shop_bench_plants", note="stands beside a shop door: a short bench and two pots, 120 wide, 40 deep")
def _(p):
    for x in (-0.38, 0.12):
        p.box((x - 0.025, -0.36, 0.0), (x + 0.025, -0.08, 0.41), TEAK, bevel=0.005, grain="z")
    p.box((-0.48, -0.39, 0.41), (0.24, -0.05, 0.45), TEAK, bevel=0.007, segments=3, grain="x")
    for x, r, h in ((0.42, 0.14, 0.30), (0.66, 0.10, 0.20)):
        rl.pot(p, x, -0.22, r, h)
        tuft(p, x, -0.22, h * 0.9, r * 0.8, 0.42 if r > 0.12 else 0.26, 16, size=0.26)
