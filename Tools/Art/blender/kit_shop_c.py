"""Shop fittings: counters, stocked shelves and racks, weighing and storage."""
import math

from mathutils import Vector

from kit_shop import (BOOKS, TAU, Bulk, bottle, carton, cloth, drawer, fill_shelf, folded, notebooks, packet, panelled, planks, sack, scissors,
                      table_frame, tin, wob)
from pwkit import piece

GOODS = ("tin", "jar", "bottle", "packet", "box", "packet", "tin", "cloth")


# ------------------------------------------------------------ counters
def counter(b, w, d, h, bays, top="teak", overhang=0.03, stock=("box", "tin", "packet", "notebook")):
    """A joiner's counter: framed and panelled towards the customer, shelves and drawers towards the keeper (+Y)."""
    x, yf, yb = w / 2 - overhang, -d / 2 + overhang, d / 2 - 0.02
    b.box((-x + 0.02, yf + 0.035, 0.0), (x - 0.02, yb - 0.02, 0.070), "wood_dark", 0.004, grain="x")
    b.at(0, 0, 0.066)
    panelled(b, -x, x, 0.0, h - 0.040 - 0.066, yf, "teak", bays, rail=0.055)
    b.at()
    for s in (-1, 1):
        x0, x1 = sorted((s * x, s * (x - 0.022)))
        b.box((x0, yf + 0.0225, 0.066), (x1, yb, h - 0.040), "teak", 0.003, grain="z")
    b.box((-x + 0.022, yf + 0.022, 0.066), (x - 0.022, yb - 0.004, 0.088), "wood_dark", 0.002, grain="x")
    planks(b, -w / 2, w / 2, -d / 2, d / 2, h - 0.040, h, 3, top, gap=0.0014, bev=0.006)
    for s in (-1, 1):  # brass strips let into the customer's edge
        b.box((-w / 2 + 0.03, -d / 2 - 0.0012, h - 0.012), (w / 2 - 0.03, -d / 2 + 0.004, h - 0.0085), "brass", 0.0008, grain="x") if s > 0 else None
    n = max(3, round((2 * x) / 0.88))
    cw = (2 * x - 0.044) / n
    for i in range(n):
        x0 = -x + 0.022 + i * cw
        if i:
            b.box((x0 - 0.010, yf + 0.022, 0.088), (x0 + 0.010, yb - 0.002, h - 0.040), "wood_dark", 0.002, grain="z")
        a, c = x0 + 0.012, x0 + cw - 0.012
        if i % 3 == 1:
            for z0, z1 in ((h - 0.20, h - 0.05), (h - 0.38, h - 0.21)):
                b.box((a, yf + 0.03, z0 + 0.01), (c, yb - 0.01, z1 - 0.01), "wood_dark", 0.002)
                m = (a + c) / 2
                drawer(b, a, m - 0.002, z0, z1, yb - 0.012, "teak", face=1)
                drawer(b, m + 0.002, c, z0, z1, yb - 0.012, "teak", face=1)
            b.at(0, 0, 0, 0, 0, 180)
            fill_shelf(b, -c + 0.02, -a - 0.02, -yb + 0.03, -yf - 0.05, 0.089, h - 0.50, stock)
            b.at()
        else:
            z = 0.088 + (h - 0.13) * 0.50
            b.box((a - 0.002, yf + 0.022, z - 0.020), (c + 0.002, yb - 0.02, z), "wood_dark", 0.002, grain="x")
            b.at(0, 0, 0, 0, 0, 180)
            for zz, room in ((0.089, z - 0.13), (z + 0.001, h - 0.06 - z)):
                fill_shelf(b, -c + 0.02, -a - 0.02 - b.p.rng.uniform(0, 0.3), -yb + 0.04, -yf - 0.05, zz, room, stock)
            b.at()


@piece("kit.shop.counter_shop", replaces="asset.lane.furniture.counter_shop")
def _(p):
    """530 x 60 x 90, the length in a 7 m shop (430 to 1030 occur: scale along X). The keeper's side is stocked."""
    b = Bulk(p)
    counter(b, 5.30, 0.60, 0.90, 7)
    b.done()


@piece("kit.shop.counter_shop_market", replaces="asset.lane.furniture.counter_shop in the market hall")
def _(p):
    """300 x 80 x 95."""
    b = Bulk(p)
    counter(b, 3.00, 0.80, 0.95, 4, stock=("tin", "carton", "packet", "box"))
    b.done()


@piece("kit.shop.display_table", replaces="asset.lane.furniture.display_table in the market hall")
def _(p):
    """420 x 80 x 75. A market stall table: boards on trestles, a lipped front, a cotton valance, sacks and cartons stored below."""
    b, rng = Bulk(p), p.rng
    planks(b, -2.10, 2.10, -0.385, 0.40, 0.722, 0.750, 5, "teak", gap=0.004, mended=1, mend="wood_dark", bev=0.004)
    b.box((-2.10, -0.400, 0.690), (2.10, -0.386, 0.762), "wood_dark", 0.004, grain="x")
    for i in range(4):
        x = -1.92 + i * 1.28
        b.box((x - 0.03, -0.36, 0.665), (x + 0.03, 0.37, 0.722), "wood_dark", 0.004, grain="y")
        for s in (-1, 1):
            b.box((x - 0.028, s * 0.30 - 0.028, 0), (x + 0.028, s * 0.30 + 0.028, 0.666), "wood_dark", 0.004, grain="z", foot=(0, s * 0.03, 0.92))
        b.box((x - 0.012, -0.318, 0.185), (x + 0.012, 0.318, 0.230), "wood_dark", 0.003, grain="y")
        if i < 3:
            b.strut((x + 0.02, 0.325, 0.25), (x + 0.42, 0.325, 0.70), 0.040, 0.018, "wood_dark")
    for y in (-0.24, -0.11, 0.02, 0.15, 0.28):
        b.box((-2.02, y - 0.045, 0.2305), (2.02, y + 0.045, 0.2465), "teak", 0.003, grain="x")
    x = -1.84
    for i, (kind, w) in enumerate((("sack", 0.56), ("carton", 0.42), ("carton", 0.36), ("sack", 0.58), ("sack", 0.52), ("carton", 0.46))):
        if kind == "sack":
            sack(b, x + w / 2, 0.05, 0.247, w, 0.42, 0.20, seed=i * 3.1, rz=rng.uniform(-4, 4), stripe="cloth_blue" if i else "shop_cloth_red")
        else:
            carton(b, x, -0.12, 0.247, w, 0.36, rng.uniform(0.22, 0.30), rz=rng.uniform(-3, 3))
        x += w + rng.uniform(0.06, 0.12)
    b.done()

    def valance(u, v):
        a = u * 4.16 * TAU / 0.21
        s = abs(math.sin(u * 4.16 * math.pi / 0.30))
        z0 = 0.565 - 0.030 * s
        return (-2.08 + 4.16 * u, -0.407 - 0.006 * (1 - v) - 0.007 * math.sin(a) * (1 - v * 0.8), z0 + (0.742 - z0) * v)
    cloth(p, valance, 416, 8, (4.4, 0.19), ("shop_cloth_red", "shop_cloth_cream"), lambda i, j: 1 if j in (1,) or i % 32 in (0, 1) else 0, 0.002)


@piece("kit.shop.display_table_small", replaces="asset.lane.furniture.display_table in the shops")
def _(p):
    """80 x 50, top 70. A shop's little show table, bare: the game lays its samples on it."""
    b = Bulk(p)
    planks(b, -0.40, 0.40, -0.25, 0.25, 0.675, 0.700, 3, "teak", bev=0.004)
    table_frame(b, 0.78, 0.48, 0.675, 0.042, "wood_dark", inset=0.02, apron=0.07, stretch=0.0)
    for s in (-1, 1):
        b.box((s * 0.343 - 0.010, -0.19, 0.195), (s * 0.343 + 0.010, 0.19, 0.225), "wood_dark", 0.003, grain="y")
        b.box((-0.35, s * 0.193 - 0.010, 0.195), (0.35, s * 0.193 + 0.010, 0.225), "wood_dark", 0.003, grain="x")
    for i in range(5):
        b.box((-0.345, -0.176 + i * 0.0725, 0.2255), (0.345, -0.114 + i * 0.0725, 0.2375), "teak", 0.002, grain="x")
    for k, (x, m) in enumerate(((-0.20, "shop_book_blue"), (0.0, "shop_book_green"), (0.21, ("shop_book_yellow", "shop_book_red")))):
        notebooks(b, x, 0.02, 0.238, 0.16, 0.21, 9 + 3 * k, m)
    b.done()


# ------------------------------------------------------------ shelves and racks
@piece("kit.shop.shelf_wall", replaces="asset.lane.furniture.shelf_wall")
def _(p):
    """150 x 30 x 180, stocked. Teak uprights, five shelves with a lipped edge, boarded back, a plain cornice."""
    b = Bulk(p)
    wall_shelf(b)
    zs = shelf_levels()
    kinds = (("carton", "tin", "bottle"), ("jar", "packet", "tin"), ("tin", "box", "jar"), ("packet", "jar", "box"), ("box", "cloth", "tin"))
    for i, z in enumerate(zs):
        room = (zs[i + 1] if i + 1 < len(zs) else 1.765) - z - 0.035
        for k in range(2):
            x0 = -0.715 + k * 0.722
            fill_shelf(b, x0, x0 + 0.70, -0.128, 0.128, z, room, kinds[(i + k) % 5])
    b.done()


def shelf_levels():
    return (0.105, 0.455, 0.785, 1.110, 1.430)


def wall_shelf(b, back="wood_dark"):
    for s in (-1, 1):
        b.box((s * 0.738 - 0.012, -0.142, 0), (s * 0.738 + 0.012, 0.150, 1.775), "teak", 0.003, grain="z")
        b.box((s * 0.738 - 0.018, -0.150, 0), (s * 0.738 + 0.018, -0.141, 1.75), "teak", 0.003, grain="z")
    b.box((-0.004 - 0.008, -0.139, 0.10), (0.012, 0.136, 1.755), "teak", 0.002, grain="z")
    b.box((-0.750, -0.150, 1.752), (0.750, 0.150, 1.800), "teak", 0.008, grain="x")
    b.box((-0.726, -0.120, 0.0), (0.726, -0.104, 0.085), "wood_dark", 0.003, grain="x")
    n = 10
    for i in range(n):
        x0 = -0.727 + 1.454 * i / n
        b.box((x0 + 0.0008, 0.1365, 0.02), (x0 + 1.454 / n - 0.0008, 0.1465, 1.756), back, 0.002, grain="z")
    b.box((-0.725, 0.1467, 0.022), (0.725, 0.1492, 1.754), back, 0.0006, grain="z")  # closes the hair gaps between the boards
    for z in shelf_levels():
        b.box((-0.7265, -0.134, z - 0.020), (0.7265, 0.137, z - 0.0005), "teak", 0.002, grain="x")
        b.box((-0.7265, -0.1445, z - 0.026), (0.7265, -0.1345, z + 0.006), "teak", 0.003, grain="x")


def steel_rack(b, w, d, h, bays, levels, deck="steel_grey"):
    """Slotted-angle racking: folded L posts with punched slots, gusset plates, folded shelf pans."""
    xs = [-w / 2 + 0.02 + (w - 0.04) * i / bays for i in range(bays + 1)]
    for i, x in enumerate(xs):
        for s in (-1, 1):
            y = s * (d / 2)
            sx = -1 if i == bays else 1
            lo, hi = sorted((y, y - s * 0.0025))
            b.box((min(x - sx * 0.018, x + sx * 0.018), lo, 0), (max(x - sx * 0.018, x + sx * 0.018), hi, h), "steel_grey", 0.0008, grain="z")
            lo, hi = sorted((y - s * 0.0026, y - s * 0.036))
            b.box((x - sx * 0.018 - 0.0002, lo, 0), (x - sx * 0.018 + sx * 0.0024, hi, h) if sx > 0 else (x + 0.018, hi, h), "steel_grey", 0.0008, grain="z") if sx > 0 else \
                b.box((x + 0.0155, lo, 0), (x + 0.0180, hi, h), "steel_grey", 0.0008, grain="z")
            if s < 0:
                for k in range(int(h / 0.075)):
                    b.box((x - 0.0045, y - 0.0005, 0.045 + k * 0.075), (x + 0.0045, y + 0.0005, 0.072 + k * 0.075), "plastic_black", 0.0002)
            b.box((x - 0.022, y - s * 0.019 - 0.021, 0), (x + 0.022, y - s * 0.019 + 0.021, 0.006), "steel_grey", 0.001)
    for z in levels:
        for i in range(bays):
            x0, x1 = xs[i] + 0.0005, xs[i + 1] - 0.0005
            sag = 0.004 if (i + round(z * 7)) % 3 == 0 else 0.0
            b.box((x0, -d / 2 + 0.004, z - 0.003 - sag), (x1, d / 2 - 0.004, z - sag), deck, 0.0008, grain="x")
            for s in (-1, 1):
                y = s * (d / 2 - 0.0042)
                b.box((x0, y - 0.0016, z - 0.034 - sag), (x1, y + 0.0016, z - 0.001 - sag), deck, 0.0008, grain="x")
                for e in (x0 + 0.03, x1 - 0.03):
                    if s < 0:
                        b.rev((e, y - 0.0012, z - 0.019), [(0.0065, 0), (0.0065, 0.003), (0.004, 0.005), (0, 0.005)], "steel_bare", 6, axis=(0, -1, 0))
    for i in range(0, bays, 2):  # flat-bar cross braces at the back
        b.strut((xs[i], d / 2 - 0.006, 0.08), (xs[i + 1], d / 2 - 0.006, h - 0.08), 0.022, 0.0025, "steel_grey", 0.0006)
        b.strut((xs[i + 1], d / 2 - 0.0095, 0.08), (xs[i], d / 2 - 0.0095, h - 0.08), 0.022, 0.0025, "steel_grey", 0.0006)
    return xs


@piece("kit.shop.rack_steel", replaces="asset.lane.furniture.rack_steel")
def _(p):
    """650 x 40 x 180, the width of a 7 m shop's back wall (550 to 1150 occur: scale along X). Five bays of stock-room goods."""
    b, rng = Bulk(p), p.rng
    levels = (0.10, 0.56, 1.00, 1.42)
    xs = steel_rack(b, 6.50, 0.40, 1.80, 5, levels)
    for k, z in enumerate(levels):
        room = (levels[k + 1] if k + 1 < len(levels) else 1.79) - z - 0.05
        for i in range(5):
            x0, x1 = xs[i] + 0.03, xs[i + 1] - 0.03
            if (i * 2 + k) % 7 == 3 and k < 2:
                x = x0
                for q in range(2):
                    sack(b, x + 0.29, 0, z, 0.56, 0.35, 0.19, seed=i * 2 + q, rz=rng.uniform(-2, 2), stripe="shop_cloth_red" if i % 2 else None)
                    x += 0.60
            else:
                fill_shelf(b, x0, x1 - rng.uniform(0, 0.12), -0.185, 0.175, z, room, ("carton", "carton", "tin", "box") if k != 2 else ("cloth", "box", "packet", "carton"))
    b.done()


@piece("kit.shop.table_weigh", replaces="asset.lane.furniture.table_weigh")
def _(p):
    """100 x 60, top 85. The weighing table: a brass beam scale on its own case, iron weights, paper bags, twine and a scoop."""
    b, rng = Bulk(p), p.rng
    planks(b, -0.50, 0.50, -0.30, 0.30, 0.820, 0.850, 4, "teak", bev=0.005)
    table_frame(b, 0.96, 0.56, 0.820, 0.055, "wood_dark", inset=0.02, apron=0.11, stretch=0.0)
    drawer(b, -0.36, -0.01, 0.722, 0.812, -0.251, "teak", panel=False)
    drawer(b, 0.01, 0.36, 0.722, 0.812, -0.251, "teak", panel=False)
    for i in range(4):
        b.box((-0.42, -0.235 + i * 0.12, 0.205), (0.42, -0.125 + i * 0.12, 0.222), "teak", 0.003, grain="x")
    for s in (-1, 1):
        b.box((s * 0.427 - 0.011, -0.23, 0.165), (s * 0.427 + 0.011, 0.23, 0.205), "wood_dark", 0.003, grain="y")
    sack(b, -0.17, 0.0, 0.223, 0.46, 0.36, 0.17, seed=4)
    carton(b, 0.12, -0.15, 0.223, 0.28, 0.30, 0.24, rz=3)
    beam_scale(b, 0.02, 0.05, 0.850)
    x = -0.43
    for r, h in ((0.030, 0.052), (0.024, 0.042), (0.019, 0.034), (0.015, 0.027), (0.0115, 0.021)):
        b.rev((x, -0.235, 0.850), [(0, 0), (r * 0.94, 0), (r, 0.003), (r, h * 0.62), (r * 0.9, h * 0.68), (r * 0.36, h * 0.72), (r * 0.34, h * 0.82), (r * 0.50, h * 0.90), (r * 0.42, h), (0, h)], "iron_dark", 24)
        x += 2 * r + 0.012
    for i in range(14):
        b.box((0.32, -0.27, 0.8505 + i * 0.0011), (0.47, -0.05, 0.8513 + i * 0.0011), "shop_kraft", 0.0002, (0, 0, rng.uniform(-3, 3)))
    b.rev((0.42, 0.18, 0.850), [(0, 0), (0.030, 0.001), (0.036, 0.012), (0.037, 0.045), (0.033, 0.068), (0.012, 0.074), (0, 0.072)], "shop_jute", 20)
    b.done()


def beam_scale(b, x, y, z):
    """A brass balance in a shopkeeper's case: column, knife-edge beam with a pointer, two pans on chains. A little rice lies in one."""
    b.at(x, y, z)
    b.box((-0.16, -0.075, 0.0), (0.16, 0.075, 0.045), "wood_dark", 0.005, grain="x")
    b.box((-0.17, -0.085, 0.0), (0.17, 0.085, 0.012), "wood_dark", 0.004, grain="x")
    b.rev((0, 0, 0.045), [(0.042, 0), (0.042, 0.005), (0.030, 0.012), (0.016, 0.022), (0.011, 0.040), (0.0095, 0.19), (0.012, 0.20), (0.0095, 0.21), (0.0095, 0.375), (0.015, 0.385), (0.017, 0.395),
                          (0.010, 0.402), (0.0085, 0.425), (0, 0.430)], "brass", 28)
    b.at(x, y, z + 0.445, 0, 3.2, 0)
    n, rings = 16, []
    for i in range(n + 1):
        t = i / n * 2 - 1
        h = 0.0045 + 0.013 * (1 - abs(t)) ** 0.8
        zc = 0.012 * (1 - t * t)
        rings.append([(t * 0.205, yy, zc + zz * h) for yy, zz in ((-0.003, -1), (0.003, -1), (0.003, 1), (-0.003, 1))])
    b.loft([[(q[0], q[1], q[2]) for q in r] for r in rings], "brass")
    b.rev((0, -0.012, 0.004), [(0, 0), (0.008, 0), (0.008, 0.024), (0, 0.024)], "steel_bare", 14, axis=(0, 1, 0))
    b.box((-0.0022, -0.0052, -0.115), (0.0022, -0.0036, 0.0), "steel_bare", 0.0006, foot=(0, 0, 0.3))
    b.at(x, y, z)
    for s in (-1, 1):
        ex, ez = s * 0.2025, 0.445 - s * 0.0113
        b.ring((ex, 0, ez - 0.007), 0.0075, 0.0014, "steel_bare", axis=(1, 0, 0), n=6, m=14)
        top, pan = ez - 0.018, ez - 0.318
        r = 0.112
        for k in range(3):
            a = k * TAU / 3 + 0.5
            end = Vector((ex + r * 0.98 * math.cos(a), r * 0.98 * math.sin(a), pan + 0.026))
            st = Vector((ex, 0, top + 0.006))
            links = 22
            for q in range(links):
                c = st.lerp(end, (q + 0.5) / links)
                d = (end - st).normalized()
                side = d.cross(Vector((0, 0, 1))).normalized()
                if q % 2:
                    side = d.cross(side)
                b.rod([c + d * 0.0085 * math.cos(TAU * j / 8) + side * 0.0030 * math.sin(TAU * j / 8) for j in range(8)], 0.0008, "brass", 4, True)
        b.rev((ex, 0, pan), [(0, 0), (r * 0.45, 0.001), (r * 0.8, 0.010), (r * 0.98, 0.025), (r * 1.01, 0.027), (r * 0.98, 0.028), (r * 0.79, 0.0125), (r * 0.44, 0.003), (0, 0.002)], "brass", 40)
        if s > 0:
            fn = lambda u, v: (ex + 0.075 * math.sqrt(v) * math.cos(TAU * u), 0.075 * math.sqrt(v) * math.sin(TAU * u), pan + 0.004 + 0.032 * (1 - v) + 0.006 * v)
            b.rev((ex, 0, pan), [(0, 0.0035), (0.055, 0.0045), (0.080, 0.012), (0.060, 0.017), (0.035, 0.027), (0.012, 0.035), (0, 0.036)], "shop_rice", 24)
            b.grains(fn, 420, "shop_rice", 0.0022, 1.8)
        else:
            b.rev((ex, 0.0, pan + 0.0022), [(0, 0), (0.026, 0), (0.028, 0.003), (0.028, 0.030), (0.010, 0.034), (0.010, 0.040), (0.014, 0.044), (0.012, 0.049), (0, 0.049)], "iron_dark", 24)
    b.at()


# ------------------------------------------------------------ loose stock
@piece("kit.shop.bin_grain", replaces="asset.lane.furniture.bin_grain")
def _(p):
    """80 along the wall x 50 x 70 (the core lists it 50 x 80 because it stands on a side wall). Two grain bays under a sloping
    front, heaped, each with a scoop and a blank price card."""
    b = Bulk(p)
    front, back = 0.545, 0.700
    side = [(-0.245, 0.03), (0.245, 0.03), (0.245, back), (0.10, back), (-0.245, front)]
    for x in (-0.400, -0.011, 0.378):
        p.extrude(side, 0.022, "teak", plane="yz", at=x, bevel=0.003)
    for i in range(4):
        z0, z1 = 0.035 + (front - 0.040) * i / 4, 0.035 + (front - 0.040) * (i + 1) / 4
        b.box((-0.3775, -0.240, z0 + 0.0008), (0.3775, -0.220, z1 - 0.0008), "teak", 0.003, grain="x")
    b.box((-0.3775, 0.222, 0.035), (0.3775, 0.240, back - 0.004), "wood_dark", 0.003, grain="x")
    b.box((-0.392, -0.248, front - 0.012), (0.392, -0.205, front + 0.004), "teak", 0.005, (24, 0, 0), grain="x")
    for x in (-0.36, 0.36):
        for y in (-0.21, 0.21):
            b.box((x - 0.025, y - 0.025, 0), (x + 0.025, y + 0.025, 0.036), "wood_dark", 0.003)
    b.done()
    for cx, m, seed in ((-0.1945, "shop_lentil", 1.0), (0.1945, "shop_rice", 6.0)):
        def heap(u, v, cx=cx, seed=seed):
            x, y = (u - 0.5) * 0.366, -0.2195 + v * 0.44
            rim = front - 0.035 + (back - front) * v * 0.86
            r = math.hypot((u - 0.52) * 1.9, (v - 0.46) * 1.9)
            z = rim + 0.075 * max(0.0, 1 - r) ** 0.9 + 0.006 * wob(x + seed, y, f=14)
            dx, dy = x + 0.05, y + 0.06  # where the scoop has been
            return (cx + x, y, z - 0.034 * math.exp(-(dx * dx + dy * dy) / 0.0035))
        cloth(p, heap, 44, 48, (0.37, 0.44), (m,), None, 0.0)
        b = Bulk(p)
        b.grains(heap, 900, m, 0.0030 if seed < 5 else 0.0026, 1.15 if seed < 5 else 2.0)
        b.at(cx - 0.040, -0.075, heap(0.38, 0.36)[2] + 0.020, 24, 0, 158 if seed < 5 else 205)
        scoop(b)
        b.at(cx + 0.10, 0.12, heap(0.77, 0.78)[2] - 0.02, -8, 0, 4)
        b.box((-0.0015, -0.002, 0), (0.0015, 0.001, 0.13), "shop_pine", 0.0006)
        b.box((-0.055, -0.0035, 0.10), (0.055, -0.002, 0.165), "sign_face", 0.0005, (0, 0, 0))
        b.at()
        b.done()


def scoop(b, mat="shop_aluminium"):
    """A grocer's scoop lying with its mouth to -Y."""
    n, rings = 20, []
    for outer in (1, 0):
        for k in range(8):
            t = k / 7 if outer else 1 - k / 7
            y = -0.10 + 0.155 * t
            r = 0.040 * (0.86 + 0.14 * (1 - t)) - (0 if outer else 0.0014)
            cut = math.pi * (0.62 + 0.38 * t)  # the mouth is open on top, the heel closed
            rings.append([(r * math.sin(-cut + 2 * cut * i / (n - 1)), y if outer else y + 0.0006, -r * math.cos(-cut + 2 * cut * i / (n - 1)) + 0.018) for i in range(n)])
    verts = [q for r in rings for q in r]
    faces = [[(j * n + i), ((j + 1) % 16) * n + i, ((j + 1) % 16) * n + i + 1, j * n + i + 1] for j in range(16) for i in range(n - 1)]
    for e in (0, n - 1):
        for j in range(7):
            f = [j * n + e, (j + 1) * n + e, (14 - j) * n + e, (15 - j) * n + e]
            faces.append(f[::-1] if e == 0 else f)
    b.raw(mat, verts, faces, [(0.0, 0.0)] * sum(len(f) for f in faces))
    b.rev((0, 0.0535, 0.018), [(0, 0), (0.0345, 0), (0.0345, 0.003), (0.012, 0.005), (0.0085, 0.015), (0.010, 0.05), (0.0125, 0.085), (0.008, 0.095), (0, 0.096)], mat, 20, axis=(0, 1, 0))


@piece("kit.shop.sack_stack", replaces="asset.lane.furniture.sack_stack")
def _(p):
    """60 x 50 x 70. Four full jute sacks laid flat, each settled into the one below, on a slatted pallet."""
    b, rng = Bulk(p), p.rng
    for y in (-0.19, 0.0, 0.19):
        b.box((-0.27, y - 0.02, 0), (0.27, y + 0.02, 0.028), "wood_dark", 0.003, grain="x")
    for i in range(5):
        x = -0.24 + i * 0.12
        b.box((x - 0.042, -0.235, 0.0285), (x + 0.042, 0.235, 0.043), "teak", 0.003, grain="y")
    z = 0.042
    for i, (w, d, h, dx, rz) in enumerate(((0.585, 0.485, 0.185, 0.0, 1), (0.575, 0.47, 0.180, 0.006, -2.5), (0.58, 0.475, 0.175, -0.005, 2), (0.55, 0.455, 0.180, 0.004, -3))):
        sack(b, dx, 0, z, w, d, h, seed=i * 5.3 + 1, rz=rz, stripe=("cloth_blue", "shop_cloth_red", "cloth_blue", "cloth_green")[i])
        z += h * 0.905
    b.done()


@piece("kit.shop.carton_stack", replaces="asset.lane.furniture.carton_stack")
def _(p):
    """60 x 50 x 70. One wide carton, two on it, a third half open with paper-wrapped stock showing."""
    b, rng = Bulk(p), p.rng
    carton(b, -0.295, -0.235, 0.0, 0.59, 0.47, 0.27)
    b.at(0, 0, 0.271)
    carton(b, -0.290, -0.215, 0, 0.30, 0.42, 0.215, rz=-2)
    b.at(0, 0, 0.271)
    w, d, h, cx, cy, t = 0.255, 0.38, 0.29, 0.158, 0.0, 0.005
    for s in (-1, 1):
        b.box((cx - w / 2, cy + s * (d / 2 - t / 2) - t / 2, 0), (cx + w / 2, cy + s * (d / 2 - t / 2) + t / 2, h), "shop_kraft", 0.0012)
        b.box((cx + s * (w / 2 - t / 2) - t / 2, cy - d / 2 + t + 0.0002, 0), (cx + s * (w / 2 - t / 2) + t / 2, cy + d / 2 - t - 0.0002, h - 0.001), "shop_kraft", 0.0012)
    b.box((cx - w / 2 + 0.004, cy - d / 2 + 0.004, 0.0005), (cx + w / 2 - 0.004, cy + d / 2 - 0.004, 0.02), "shop_kraft", 0.001)
    # Flaps: the long pair stands half up, the short pair is folded out flat against the sides.
    b.box((cx - w / 2 + 0.002, cy + d / 2 - 0.0045, h - 0.001), (cx + w / 2 - 0.002, cy + d / 2 - 0.0005, h + 0.115), "shop_kraft", 0.001, (-24, 0, 0), (cx, cy + d / 2, h))
    b.box((cx + w / 2 - 0.0045, cy - d / 2 + 0.008, h - 0.001), (cx + w / 2 - 0.0005, cy + d / 2 - 0.008, h + 0.09), "shop_kraft", 0.001, (0, 9, 0), (cx + w / 2, cy, h))
    b.box((cx - w / 2 + 0.0005, cy - d / 2 + 0.008, h - 0.001), (cx - w / 2 + 0.0045, cy + d / 2 - 0.008, h + 0.09), "shop_kraft", 0.001, (0, -12, 0), (cx - w / 2, cy, h))
    b.box((cx - w / 2 + 0.002, cy - d / 2 + 0.0005, h - 0.10), (cx + w / 2 - 0.002, cy - d / 2 - 0.0035, h + 0.002), "shop_kraft", 0.001, (-4, 0, 0), (cx, cy - d / 2, h))
    for i in range(2):
        for k in range(3):
            b.box((cx - 0.118 + i * 0.119, cy - 0.178 + k * 0.119, 0.02), (cx - 0.002 + i * 0.119, cy - 0.062 + k * 0.119, h - 0.035 + rng.uniform(-0.008, 0.012)), ("shop_paper_blue", "shop_paper")[(i + k) % 2], 0.005, (0, 0, rng.uniform(-2, 2)))
    b.at(0, 0, 0.4865)
    carton(b, -0.268, -0.18, 0, 0.255, 0.36, 0.205, rz=4)
    for y in (-0.06, 0.09):  # tied with jute twine
        b.at(-0.1405, 0, 0.4865, 0, 0, 4)
        b.rod([(-0.129, y, 0.0), (0.129, y, 0.0), (0.129, y, 0.2065), (-0.129, y, 0.2065)], 0.0016, "shop_jute", 6, True)
    b.at()
    b.done()


@piece("kit.shop.bolts_cloth", replaces="asset.lane.furniture.bolts_cloth")
def _(p):
    """60 x 50 x 70. Rolled bolts standing in a low teak tray, each on a card tube with its loose end showing."""
    b, rng = Bulk(p), p.rng
    for s in (-1, 1):
        b.box((-0.298, s * 0.239 - 0.009, 0.012), (0.298, s * 0.239 + 0.009, 0.165), "teak", 0.004, grain="x")
        b.box((s * 0.289 - 0.009, -0.2295, 0.012), (s * 0.289 + 0.009, 0.2295, 0.164), "teak", 0.004, grain="y")
        b.box((s * 0.24 - 0.02, -0.23, 0), (s * 0.24 + 0.02, 0.23, 0.013), "wood_dark", 0.003, grain="y")
    b.box((-0.2795, -0.2295, 0.0135), (0.2795, 0.2295, 0.026), "wood_dark", 0.001, grain="x")
    mats = ["shop_cloth_red", "shop_cloth_teal", "shop_cloth_mustard", "shop_cloth_indigo", "shop_cloth_cream", "cloth_green", "shop_cloth_pink", "cloth_blue", "shop_cloth_maroon", "shop_cloth_orange", "shop_cloth_white"]
    spots = [(-0.205, -0.155), (-0.068, -0.150), (0.070, -0.156), (0.208, -0.150), (-0.140, -0.028), (0.0, -0.022), (0.138, -0.030), (-0.208, 0.095), (-0.070, 0.105), (0.072, 0.100), (0.208, 0.098)]
    for i, (x, y) in enumerate(spots):
        r, h, m = rng.uniform(0.056, 0.064), rng.uniform(0.50, 0.655), mats[i]
        lean = (rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6))
        b.at(x, y, 0.027, lean[0], lean[1], rng.uniform(-50, 50) - 90)
        n = 40
        spiral = [(r - 0.0035 * (i2 / n)) for i2 in range(n)]
        ring = lambda z, k: [(k * spiral[q] * math.cos(TAU * q / n), k * spiral[q] * math.sin(TAU * q / n), z + 0.0015 * math.sin(q * 0.7)) for q in range(n)]
        b.loft([ring(0, 0.97), ring(0.004, 1.0)] + [ring(h * t, 1.0 + 0.012 * wob(x, t * 3, i)) for t in (0.2, 0.4, 0.6, 0.8)] + [ring(h - 0.005, 1.0), ring(h, 0.975), ring(h - 0.002, 0.90), ring(h - 0.007, 0.86), ring(h - 0.003, 0.80),
                ring(h - 0.007, 0.74), ring(h - 0.002, 0.66), ring(h - 0.007, 0.60), ring(h - 0.003, 0.52), ring(h - 0.007, 0.46), ring(h - 0.004, 0.38)], m)
        b.rev((0, 0, h - 0.02), [(0, 0), (0.0205, 0), (0.0205, 0.026), (0.0175, 0.026), (0.0175, 0.006), (0, 0.006)], "shop_kraft", 18)
        flap = [(r * 1.004 * math.cos(a), r * 1.004 * math.sin(a)) for a in (-0.5, -0.35, -0.2, -0.05, 0.08)] + [(r * 1.03, 0.020), (r * 1.05, 0.034)]
        rings = [[(fx, fy, 0.004), (fx * 1.03, fy * 1.03 + 0.0004, 0.004), (fx * 1.03, fy * 1.03 + 0.0004, h - 0.005), (fx, fy, h - 0.005)] for fx, fy in flap]
        b.loft(rings, m)
    b.at()
    b.done()


@piece("kit.shop.bin_offcut", replaces="asset.lane.furniture.bin_offcut")
def _(p):
    """50 x 50 x 60. A slatted offcut bin: laths, board ends, dowels and rag ends worth keeping."""
    b, rng = Bulk(p), p.rng
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * 0.215 - 0.016, sy * 0.215 - 0.016, 0), (sx * 0.215 + 0.016, sy * 0.215 + 0.016, 0.515), "wood_dark", 0.003, grain="z")
    b.box((-0.23, -0.23, 0.03), (0.23, 0.23, 0.046), "wood_dark", 0.003)
    for i in range(5):
        z = 0.055 + i * 0.096
        for s in (-1, 1):
            b.box((-0.248, s * 0.2385 - 0.007, z), (0.248, s * 0.2385 + 0.007, z + 0.074), "teak" if i != 3 else "wood_dark", 0.003, (0, rng.uniform(-0.6, 0.6), 0), grain="x")
            b.box((s * 0.2385 - 0.007, -0.231, z), (s * 0.2385 + 0.007, 0.231, z + 0.074), "teak", 0.003, (rng.uniform(-0.6, 0.6), 0, 0), grain="y")
            for x in (-0.215, 0.215):
                b.rev((x, s * 0.2455, z + 0.037), [(0.004, 0), (0.0035, 0.001), (0, 0.0014)], "iron_dark", 8, axis=(0, s, 0))
    for i in range(30):
        x, y = rng.uniform(-0.16, 0.16), rng.uniform(-0.16, 0.16)
        w, t, ln = rng.uniform(0.018, 0.075), rng.uniform(0.008, 0.028), rng.uniform(0.40, 0.545)
        lean = (rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(0, 180))
        kind = i % 6
        if kind == 5:
            b.at(x, y, 0.05, lean[0], lean[1], 0)
            b.rev((0, 0, 0), [(0, 0), (0.011, 0), (0.012, 0.001), (0.012, ln - 0.001), (0.011, ln), (0, ln)], "shop_pine", 16)
        else:
            b.at(x, y, 0.05, *lean)
            b.box((-w / 2, -t / 2, 0), (w / 2, t / 2, ln), ("teak", "shop_pine", "wood_dark", "shop_ply", "teak")[kind], 0.0015, grain="z")
    b.at()
    b.done()
    for x, y, m, sd in ((0.10, -0.232, "shop_cloth_red", 1.0), (-0.12, -0.234, "shop_cloth_mustard", 4.0)):
        def rag(u, v, x=x, y=y, sd=sd):
            w = (u - 0.5) * 0.15 * (1 - 0.25 * v)
            if v < 0.55:
                t = v / 0.55
                return (x + w * (0.8 + 0.4 * (1 - t)), y - 0.018 - 0.004 * math.sin(u * 14 + sd), 0.36 + 0.175 * t + 0.012 * wob(u * 3, sd))
            t = (v - 0.55) / 0.45
            return (x + w, y - 0.018 + 0.13 * t, 0.535 + 0.022 * math.sin(t * math.pi * 0.8) - 0.05 * t * t + 0.008 * wob(u * 4, v * 3 + sd))
        cloth(p, rag, 16, 22, (0.15, 0.32), (m,), None, 0.0025)
