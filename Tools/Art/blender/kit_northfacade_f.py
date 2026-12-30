"""North facade family, part F: what people hang and stack at street level. A shopkeeper's tarpaulin on bamboo, old handbills, and the goods
of the open shop (a helper for house_shell_rest). Imported by kit_northfacade.py. Everything here is estimated by eye.

  canopy_tarp_240   pivot as kit.facade.awning_*: wall face, footpath level, centred. Its two props stand on the footpath 105 out; the
                    cloth leaves the wall at 2.78 and its hem hangs no lower than 2.02.
  handbills_a to _c pivot: middle of the patch on the wall face. Blank paper; no words."""
import math

from mathutils import Matrix, Vector, noise

import kit_northfacade_lib as nf
from kit_northfacade_c import bamboo, lash
from pwkit import piece

TARP = "riverside_tarp_blue"


@piece("kit.northfacade.canopy_tarp_240", replaces="kit.facade.awning_canvas_220 at one shop in three", tile_x=None)
def _(p):
    """A tarpaulin tied to three wall hooks and to a bamboo rail on two props. It sags where rain has lain, and its spare end is rolled back."""
    half, yb, zw, zb = 1.16, -1.05, 2.78, 2.30
    s0 = p.rng.random() * 40
    for x in (-1.06, 1.08):                                   # props, a little out of plumb, standing on the footpath
        bamboo(p, (x + p.rng.uniform(-0.03, 0.03), yb - 0.02, -0.02), (x, yb, zb + 0.030), 0.036, 0.030, 0.02)
        lash(p, (x, yb - 0.034, zb - 0.012), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.050, 0.070)
    bamboo(p, (-half - 0.12, yb - 0.066, zb - 0.02), (half + 0.16, yb - 0.066, zb + 0.005), 0.032, 0.027, 0.02)
    for x in (-0.62, 0.60):                                   # split battens under the cloth
        bamboo(p, (x, 0.015, zw - 0.085), (x + 0.02, yb - 0.045, zb + 0.030), 0.017, 0.014, 0.012)
    ties = (-half + 0.03, -0.38, 0.40, half - 0.03)

    def f(u, v):
        x, s = -half + 2 * half * u, v * 1.24
        pull = min(abs(x - t) for t in ties)
        ridge = 0.020 * noise.noise((x * 7.0 + s0, s * 1.1, 0)) + 0.008 * noise.noise((x * 21 + s0, s * 2.6, 3))
        k = min(1.0, s)
        rest = min(abs(x - q) for q in (-0.62, 0.61, -half, half))
        sag = 0.085 * math.sin(math.pi * k) ** 0.8 * min(1.0, rest / 0.30) ** 1.4
        if s <= 1.0:
            y, z = -0.02 + (yb - 0.06) * k, zw + (zb + 0.072 - zw) * k
            z += ridge * math.sin(math.pi * k) - sag - 0.030 * (1 - k) ** 6 * min(1.0, pull / 0.2)
            return x * (1 - 0.018 * math.sin(math.pi * k)), y, z
        d = (s - 1.0) / 0.24                                  # over the rail and down: a loose hem, never straight
        a = min(1.0, d / 0.22) * math.pi / 2
        drop = max(0.0, d - 0.15) * (0.21 + 0.035 * noise.noise((x * 1.7 + s0, 9, 0)) + 0.012 * noise.noise((x * 9 + s0, 5, 0)))
        fold = 0.020 * d * math.sin(x * 11 + 2.5 * noise.noise((x * 1.5, s0, 0))) + 0.014 * d * noise.noise((x * 16, s0, d))
        return x, yb - 0.08 - 0.038 * math.sin(a) - fold, zb + 0.072 - 0.036 * (1 - math.cos(a)) - drop
    p.sheet(f, 120, 62, TARP, (2 * half, 1.45), thickness=0.0016)
    x0, w = p.rng.uniform(-0.75, 0.35), 0.34                  # one mend, a piece of another sheet stitched over the hole

    def mend(u, v, up=0.0034):
        return Vector(f((x0 + w * u + 0.02 * v + half) / (2 * half), (0.34 + 0.30 * v - 0.02 * u) / 1.24)) + Vector((0, 0, up))
    p.sheet(mend, 16, 16, "home_cover_slate", (w, 0.34), thickness=0.0014)
    for i in range(18):
        for (u0, v0), (u1, v1) in (((0.04 + 0.05 * i, 0.04), (0.065 + 0.05 * i, 0.04)), ((0.04 + 0.05 * i, 0.96), (0.065 + 0.05 * i, 0.96)), ((0.04, 0.04 + 0.05 * i), (0.04, 0.065 + 0.05 * i)), ((0.96, 0.04 + 0.05 * i), (0.96, 0.065 + 0.05 * i))):
            p.tube([tuple(mend(u0, v0, 0.0048)), tuple(mend(u1, v1, 0.0048))], 0.0009, "home_cotton", sides=4)
    for v0 in (0.0, 1.0):                                     # doubled hems
        p.tube([tuple(Vector(f(i / 60, v0)) + Vector((0, 0, -0.001))) for i in range(61)], 0.0034, TARP, sides=6)
    for x in ties:                                            # rope through the hem to a hook, and round the rail
        u = (x + half) / (2 * half)
        q = Vector(f(u, 0.012))
        p.tube([(x, 0.01, zw + 0.045), (x, -0.030, zw + 0.045), (x, -0.036, zw + 0.060)], 0.004, "iron_dark", sides=8)
        p.tube([tuple(q + Vector((-0.010, -0.018, 0.006))), (x - 0.006, -0.026, zw + 0.052), (x + 0.006, -0.026, zw + 0.052), tuple(q + Vector((0.010, -0.018, 0.006))), tuple(q + Vector((0.0, -0.020, -0.012)))], 0.0032, "home_coir", sides=6, closed=True)
        q = Vector(f(u, 0.965))
        c = Vector((x, yb - 0.066, zb - 0.008))
        p.tube([tuple(c + Vector((0.010 * math.sin(a), -0.041 * math.cos(a), 0.041 * math.sin(a)))) for a in [i * math.pi / 8 for i in range(16)]], 0.0034, "home_coir", sides=6, closed=True)
        p.tube([tuple(c + Vector((0.0, -0.041, 0.0))), tuple(q + Vector((0, -0.006, 0.0))), tuple(q + Vector((0.02, -0.012, -0.07))), tuple(q + Vector((0.012, -0.010, -0.16)))], 0.0030, "home_coir", sides=6)


def sheet_of_paper(p, x, z, w, h, y, mat, lean=0.0, torn=0.0, lift=0.0):
    """One pasted bill. torn: how much of its foot and side is ripped away; lift: how far a corner has come off the wall."""
    s = p.rng.random() * 60
    left, right = p.rng.random() < 0.5, p.rng.random()

    def f(u, v):
        foot = torn * h * max(0.0, 0.30 + 0.55 * (u if left else 1 - u) + 0.30 * noise.noise((u * 1.8 + s, 0, 0)) + 0.12 * noise.noise((u * 8 + s, 1, 0)) + 0.07 * noise.noise((u * 25 + s, 2, 0)))
        side = torn * w * 0.4 * max(0.0, noise.noise((v * 2.5 + s, 4, 0)) + 0.3 * noise.noise((v * 11 + s, 5, 0)))
        a = side + (w - side) * u if left else (w - side) * u
        b = foot + (h - foot) * v
        k = max(0.0, (u if right > 0.5 else 1 - u) + v - 1.45) / 0.55
        ripple = 0.0014 * (noise.noise((u * 5 + s, v * 6, 0)) + 1.0) + 0.0007 * noise.noise((u * 16, v * 3 + s, 0))
        return a - w / 2, y - ripple - lift * k ** 1.8, b - h / 2
    ob = p.sheet(f, 26, 26, mat, (w, h), thickness=0.0004)
    ob.data.transform(Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(lean), 4, "Y"))
    return f, Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(lean), 4, "Y")


def printed(p, at, u0, u1, v0, v1, mat):
    """A block of printer's colour that follows the paper: shapes only."""
    f, m = at
    ob = p.sheet(lambda u, v: Vector(f(u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)) + Vector((0, -0.0006, 0)), 12, 12, mat, (u1 - u0, v1 - v0))
    if sum(q.normal.y * q.area for q in ob.data.polygons) > 0:
        ob.data.flip_normals()
    ob.data.transform(m)


@piece("kit.northfacade.handbills_a", replaces="none: add-on, paper on a street wall")
def _(p):
    """Old layers first, then two fresher bills over them."""
    sheet_of_paper(p, -0.10, 0.02, 0.34, 0.48, -0.0012, "home_newsprint", 1.5, torn=0.75)
    sheet_of_paper(p, 0.13, -0.10, 0.30, 0.42, -0.0024, "street_paper_pink", -2.0, torn=0.6, lift=0.02)
    a = sheet_of_paper(p, -0.02, 0.16, 0.29, 0.41, -0.0046, "street_paper_yellow", 0.8, torn=0.12, lift=0.03)
    printed(p, a, 0.10, 0.90, 0.72, 0.90, "shop_book_red")
    printed(p, a, 0.10, 0.52, 0.34, 0.66, "school_print")
    b = sheet_of_paper(p, 0.22, 0.24, 0.21, 0.30, -0.0070, "home_paper", -3.0, lift=0.025)
    printed(p, b, 0.12, 0.88, 0.62, 0.86, "shop_book_blue")


@piece("kit.northfacade.handbills_b", replaces="none: add-on, paper on a street wall")
def _(p):
    """Mostly gone: scraps held by their paste."""
    sheet_of_paper(p, 0.0, 0.05, 0.42, 0.55, -0.0012, "home_newsprint", -1.0, torn=0.9, lift=0.015)
    a = sheet_of_paper(p, -0.12, 0.10, 0.28, 0.40, -0.0034, "street_paper_white", 2.2, torn=0.7, lift=0.035)
    printed(p, a, 0.08, 0.92, 0.76, 0.92, "shop_book_green")
    sheet_of_paper(p, 0.17, -0.02, 0.22, 0.31, -0.0050, "street_paper_yellow", -1.5, torn=0.95)


@piece("kit.northfacade.handbills_c", replaces="none: add-on, paper on a street wall")
def _(p):
    """One bill pasted four times by a man in a hurry: two by two, never square, the lower ones picked at by passing hands."""
    sheet_of_paper(p, 0.02, -0.03, 0.40, 0.62, -0.0012, "home_newsprint", 1.0, torn=0.6)
    for i, (x, z, lean, torn) in enumerate(((-0.140, 0.190, 1.2, 0.05), (0.135, 0.175, -1.6, 0.10), (-0.128, -0.185, -0.8, 0.55), (0.142, -0.205, 2.0, 0.85))):
        a = sheet_of_paper(p, x, z, 0.262, 0.355, -0.0030 - 0.0014 * i, "street_paper_white", lean, torn=torn, lift=0.022 if i == 1 else 0.008)
        printed(p, a, 0.10, 0.90, 0.80, 0.92, "shop_book_blue")
        if torn < 0.5:
            printed(p, a, 0.12, 0.48, 0.42, 0.72, "school_print")
            for k in range(4):
                printed(p, a, 0.54, 0.88 - 0.08 * (k % 2), 0.45 + 0.07 * k, 0.475 + 0.07 * k, "school_print")


# ------------------------------------------------------------ the open shop
TINS = ("shop_tin_red", "shop_tin_blue", "shop_book_green", "shop_tin_worn", "shop_book_yellow", "shop_book_brown", "shop_aluminium")
CARTONS = ("shop_kraft", "shop_paper", "shop_book_red", "shop_book_blue", "shop_paper_yellow", "northfacade_board", "shop_book_green")


def tin(p, x, y, z, r, h, mat):
    """A lidded tin with a paper band round it."""
    p.lathe([(0, 0), (r - 0.002, 0), (r, 0.003), (r, h * 0.80), (r * 0.99, h * 0.81), (r * 1.025, h * 0.815), (r * 1.025, h * 0.985), (r * 0.99, h), (0, h - 0.002)], mat, sides=20, origin=(x, y, z), smooth=40)
    p.lathe([(r, h * 0.16), (r + 0.0008, h * 0.17), (r + 0.0008, h * 0.66), (r, h * 0.67)], "shop_paper", sides=20, origin=(x, y, z))


def goods_row(p, x0, x1, z, room, depth=0.24):
    """Fills one shelf from left to right with groups of the same thing, as a shopkeeper stocks it. Back of the shelf at y = 0, front to -Y."""
    x = x0 + 0.02
    while x < x1 - 0.10:
        kind, n = p.rng.choice(("tin", "tin", "carton", "carton", "packet", "bottle", "gap")), p.rng.randint(2, 4)
        if kind == "gap":
            x += 0.09
            continue
        r, h = p.rng.uniform(0.038, 0.060), min(room - 0.05, p.rng.uniform(0.13, 0.24))
        mat = p.rng.choice(TINS if kind == "tin" else CARTONS)
        for _i in range(n):
            if x + 2 * r > x1 - 0.02:
                return
            y = -depth + r + 0.02 + p.rng.uniform(0, 0.02)
            if kind == "tin":
                tin(p, x + r, y, z, r, h, mat)
            elif kind == "bottle":
                p.lathe([(0, 0), (r * 0.62, 0), (r * 0.66, 0.006), (r * 0.66, h * 0.62), (r * 0.30, h * 0.80), (r * 0.26, h * 0.92), (0, h * 0.925)], "northfacade_glass_amber", sides=18, origin=(x + r * 0.7, y, z))
                p.lathe([(0, h * 0.90), (r * 0.31, h * 0.90), (r * 0.31, h), (0, h)], "shop_tin_red", sides=16, origin=(x + r * 0.7, y, z))
                p.lathe([(r * 0.66, h * 0.2), (r * 0.67, h * 0.2), (r * 0.67, h * 0.5), (r * 0.66, h * 0.5)], "shop_paper", sides=18, origin=(x + r * 0.7, y, z))
                x -= 0.6 * r
            elif kind == "carton":
                p.box((x, y - r, z), (x + 1.9 * r, y + 0.10, z + h), mat, bevel=0.002, rot=(0, 0, p.rng.uniform(-4, 4)))
                p.box((x + 0.2 * r, y - r - 0.0015, z + h * 0.35), (x + 1.7 * r, y - r + 0.01, z + h * 0.75), p.rng.choice(("shop_paper", "shop_paper_yellow")), bevel=0.0005)
            else:                                             # soft packets, leaning on each other
                lean, tall, s = p.rng.uniform(-0.03, 0.03), h * 0.75, p.rng.random() * 30
                puff = lambda u, v, sg: (x + 1.8 * r * u + lean * v, y - sg * 0.030 * math.sin(math.pi * u) ** 0.6 * math.sin(math.pi * min(0.97, v + 0.03)) ** 0.6 + 0.002 * noise.noise((u * 8, v * 8, s)), z + tall * v)
                for sg in (-1, 1):
                    p.sheet(lambda u, v, sg=sg: puff(u, v, sg), 10, 10, mat, (1.8 * r, tall), thickness=0.0005)
            x += 2 * r + p.rng.uniform(0.002, 0.012)
        x += p.rng.uniform(0.0, 0.05)


def shelves(p, length, levels, depth=0.26, foot=0.10):
    """A plank rack: uprights, boards that dip a little, goods. Back on y = 0, from x = 0 to `length`."""
    top = levels[-1] + 0.34
    for x in (0.0, length - 0.022):
        p.box((x, -depth, foot), (x + 0.022, -0.002, top), "wood_grey", bevel=0.003, grain="z")
    for i, z in enumerate(levels):
        p.box((0.020, -depth + 0.004, z - 0.022), (length - 0.020, -0.004, z), "wood_grey", bevel=0.003, grain="x")
        room = (levels[i + 1] if i + 1 < len(levels) else top + 0.05) - z - 0.022
        goods_row(p, 0.03, length - 0.03, z + 0.0004, room, depth)


def sachets(p, x, y, z, n, mat, wide=0.062, tall=0.082):
    """A strip of little packets hung from a nail by its top one."""
    s = p.rng.random() * 30
    strip = lambda u, v: (x + wide * (u - 0.5) + 0.010 * noise.noise((v * 1.5, s, 0)), y - (0.0015 + 0.007 * abs(math.sin(math.pi * v * n)) ** 0.7 * math.sin(math.pi * u) ** 0.5) - 0.012 * noise.noise((v * 2.2, s, 4)), z - n * tall * v)
    p.sheet(strip, 6, n * 8, mat, (wide, n * tall), thickness=0.0004)
    p.sheet(lambda u, v: Vector(strip(0.12 + 0.76 * u, v)) + Vector((0, -0.0009 if 0.25 < (v * n) % 1 < 0.75 else 0.002, 0)), 4, n * 16, "shop_paper", (wide * 0.7, n * tall))


def shop_fittings(p, x0, x1, y0, y1, floor):
    """Back rack, side rack, counter with a glass-topped front, hanging strips. x0..x1 and y0..y1 are the inside faces of the room."""
    first = len(p.objects)
    shelves(p, x1 - x0 - 0.06, [floor + q for q in (0.22, 0.62, 1.00, 1.38, 1.76)])
    nf.turn(p, p.objects[first:], Matrix.Translation((x0 + 0.03, y1 - 0.006, 0)))
    first = len(p.objects)
    shelves(p, 1.05, [floor + q for q in (0.30, 0.72, 1.10, 1.48, 1.86)], depth=0.22)      # along the right wall, facing the room
    nf.turn(p, p.objects[first:], Matrix.Translation((x1 - 0.006, y1 - 0.36, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Z"))
    a, b, c, d, top = x0 + 0.08, x1 - 0.72, y0 + 0.12, y0 + 0.60, floor + 0.88
    for x in (a, b - 0.05):                                   # counter: framed boards, a kick space, a worn top
        for y in (c, d - 0.05):
            p.box((x, y, floor), (x + 0.05, y + 0.05, top), "northfacade_paint_blue", bevel=0.004, grain="z")
    for z in (floor + 0.10, top - 0.075):
        p.box((a + 0.048, c + 0.004, z), (b - 0.048, c + 0.040, z + 0.07), "northfacade_paint_blue", bevel=0.004, grain="x")
    n = 3
    w = (b - a - 0.10 - 0.05 * (n - 1)) / n
    for i in range(n):
        q = a + 0.05 + i * (w + 0.05)
        p.box((q - 0.004, c + 0.018, floor + 0.165), (q + w + 0.004, c + 0.030, top - 0.07), "northfacade_paint_blue", bevel=0.003, grain="z")
        if i:
            p.box((q - 0.05, c + 0.004, floor + 0.168), (q, c + 0.040, top - 0.073), "northfacade_paint_blue", bevel=0.004, grain="z")
    for x in (a, b - 0.03):
        p.box((x + 0.008, c + 0.048, floor + 0.12), (x + 0.022, d - 0.048, top - 0.01), "northfacade_paint_blue", bevel=0.002, grain="z")
    p.box((a - 0.03, c - 0.045, top), (b + 0.03, d + 0.03, top + 0.032), "wood_dark", bevel=0.007, segments=3, grain="x")
    mats = ("shop_tin_red", "shop_book_green", "shop_book_yellow", "shop_tin_blue", "shop_aluminium", "shop_book_red", "shop_paper_blue")
    z = floor + 2.24                                          # strips on a cord behind the lintel
    p.tube([(x0 - 0.012, y0 + 0.10, z + 0.034), *[(x0 + (x1 - x0) * t, y0 + 0.10, z + 0.03 - 0.05 * 4 * t * (1 - t)) for t in (0.2, 0.4, 0.6, 0.8)], (x1 + 0.012, y0 + 0.10, z + 0.034)], 0.002, "wire_black", sides=6)
    for i in range(11):
        t = (i + 0.6) / 12.5
        sachets(p, x0 + (x1 - x0) * t, y0 + 0.0985, z + 0.031 - 0.2 * t * (1 - t), p.rng.randint(4, 8), mats[i % 7])
