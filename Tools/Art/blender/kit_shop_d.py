"""The workshop (tool wall, bench, sewing table), the packing desk and the stationer's fittings."""
import math

from mathutils import Vector

from kit_shop import (BOOKS, TAU, Bulk, book, carton, cloth, drawer, fill_shelf, folded, jar, notebooks, orb, panelled, planks, scissors, tin, wob)
from kit_shop_c import counter, shelf_levels, steel_rack, wall_shelf
from pwkit import piece


# ------------------------------------------------------------ the workshop
def saw(b, s=1.0):
    """A hand saw hanging by its handle: blade down -Z, handle at the origin."""
    b.box((-0.055, -0.0012, -0.42), (0.055, 0.0012, -0.02), "steel_bare", 0.0005, foot=(0.022, 0, 0.45))
    pts = [(-0.045, 0.0), (0.050, 0.0), (0.060, 0.045), (0.045, 0.095), (0.0, 0.112), (-0.040, 0.098), (-0.056, 0.045)]
    b.rod([(x, 0, z - 0.012) for x, z in pts], 0.011, "teak", 10, True)


def hammer(b):
    b.box((-0.011, -0.008, -0.28), (0.011, 0.008, 0.0), "shop_pine", 0.004, grain="z", foot=(0, 0, 1.25))
    b.box((-0.045, -0.011, -0.012), (0.045, 0.011, 0.014), "iron_dark", 0.003)
    b.rev((0.045, 0, 0.001), [(0.010, 0), (0.0125, 0.003), (0.0125, 0.016), (0.011, 0.018), (0, 0.018)], "steel_bare", 16, axis=(1, 0, 0))
    b.box((-0.085, -0.009, -0.006), (-0.044, 0.009, 0.010), "iron_dark", 0.003, (0, -14, 0))


def spanner(b, ln):
    w = ln * 0.055
    b.box((-w, -0.0025, -ln), (w, 0.0025, 0), "steel_bare", 0.0015)
    for z, s in ((0.0, 1), (-ln, -1)):
        r = ln * 0.105
        pts = [(r * math.sin(a), 0, z + s * (r * 0.6 - r * math.cos(a) * 1.0) * -1) for a in [0.75 + (TAU - 1.5) * k / 8 for k in range(9)]]
        b.rod(pts, 0.0050, "steel_bare", 6)


def screwdriver(b, m):
    b.rev((0, 0, 0), [(0, 0), (0.010, 0.002), (0.013, 0.012), (0.012, 0.05), (0.0135, 0.08), (0.008, 0.092), (0, 0.092)], m, 12, axis=(0, 0, 1))
    b.rev((0, 0, -0.13), [(0, 0), (0.0032, 0.0), (0.0032, 0.131), (0, 0.131)], "steel_bare", 8)


@piece("kit.shop.rack_tools", replaces="asset.lane.furniture.rack_tools")
def _(p):
    """650 x 40 x 180, the width of a 7 m shop (850 also occurs: scale along X). Racking below, a boarded tool wall above."""
    b, rng = Bulk(p), p.rng
    xs = steel_rack(b, 6.50, 0.40, 1.80, 5, (0.10, 0.44, 0.76))
    n = 40
    for i in range(n):
        x0 = -3.24 + 6.48 * i / n
        b.box((x0 + 0.001, 0.150, 0.79), (x0 + 6.48 / n - 0.001, 0.166, 1.79), "teak", 0.003, grain="z")
    b.box((-3.238, 0.1662, 0.792), (3.238, 0.1690, 1.788), "teak", 0.0006, grain="z")  # closes the hair gaps between the boards
    for z in (1.72, 1.30):
        b.box((-3.23, 0.128, z), (3.23, 0.1495, z + 0.045), "teak", 0.004, grain="x")
    # Tools hang in families, biggest to smallest, with one empty peg where something is in use.
    x = -3.10
    layout = [("saw", 3, 0.17), ("hammer", 4, 0.13), ("spanner", 9, 0.062), ("driver", 8, 0.052), ("clamp", 4, 0.20), ("coil", 3, 0.24), ("spanner", 7, 0.066), ("square", 2, 0.24), ("saw", 2, 0.17), ("hammer", 2, 0.14), ("coil", 1, 0.24)]
    for fam, (kind, count, step) in enumerate(layout):
        for k in range(count):
            cx, zz = x + step / 2, 1.735
            if min(abs(cx - q) for q in xs) < 0.02:
                x += 0.03
                cx += 0.03
            b.at()
            b.rev((cx, 0.128, zz), [(0, 0), (0.005, 0), (0.005, 0.034), (0.0065, 0.036), (0.0065, 0.040), (0, 0.040)], "steel_bare", 10, axis=(0, -1, 0))
            tilt = rng.uniform(-3, 3)
            if not (fam == 2 and k == 5):
                if kind == "saw":
                    b.at(cx, 0.104, zz - 0.085, 0, tilt, 0)
                    saw(b)
                elif kind == "hammer":
                    b.at(cx, 0.106, zz - 0.004, 0, tilt, 0)
                    hammer(b)
                elif kind == "spanner":
                    b.at(cx, 0.110, zz - 0.012, 0, tilt, 0)
                    spanner(b, 0.31 - k * 0.022)
                elif kind == "driver":
                    b.at(cx, 0.106, zz - 0.075, 0, tilt, 0)
                    screwdriver(b, ("shop_plastic_red", "shop_plastic_yellow", "shop_plastic_blue")[k % 3])
                elif kind == "clamp":
                    b.at(cx, 0.100, zz + 0.0, 0, tilt, 0)
                    b.box((-0.006, -0.009, -0.42), (0.006, 0.009, 0.012), "iron_dark", 0.002)
                    b.box((-0.006, -0.009, -0.004), (0.100, 0.009, 0.018), "iron_dark", 0.004)
                    b.box((-0.012, -0.012, -0.24), (0.100, 0.012, -0.21), "iron_dark", 0.004)
                    b.rev((0.088, 0, -0.33), [(0, 0), (0.012, 0.002), (0.013, 0.06), (0.006, 0.07), (0.005, 0.19), (0.011, 0.192), (0.011, 0.20), (0, 0.2)], "steel_bare", 12)
                elif kind == "coil":
                    b.at(cx, 0.098, zz - 0.105, 0, tilt, 0)
                    m = ("shop_jute", "plastic_black", "shop_plastic_orange")[(fam + k) % 3]
                    for q in range(4):
                        b.ring((rng.uniform(-0.004, 0.004), -0.016 + q * 0.007, rng.uniform(-0.006, 0.004)), 0.092 + rng.uniform(-0.008, 0.006), 0.0045, m, axis=(rng.uniform(-0.1, 0.1), 1, rng.uniform(-0.1, 0.1)), n=5, m=24)
                    b.box((-0.012, -0.024, 0.070), (0.012, 0.022, 0.108), "shop_cloth_cream", 0.004)
                else:
                    b.at(cx - 0.06, 0.112, zz - 0.01, 0, tilt, 0)
                    b.box((-0.016, -0.006, -0.26), (0.016, 0.006, 0.02), "teak", 0.002)
                    b.box((0.015, -0.001, -0.26), (0.19, 0.001, -0.215), "steel_bare", 0.0005)
            x += step
        x += 0.05
    # Second row, on the lower rail: chisels, files and brushes.
    x = -3.12
    while x < 3.10:
        fam = rng.choice(("chisel", "file", "brush", "chisel"))
        for k in range(rng.randint(4, 7)):
            if min(abs(x - q) for q in xs) < 0.035 or x > 3.12:
                x += 0.05
                continue
            b.at()
            b.rev((x, 0.128, 1.325), [(0, 0), (0.0035, 0), (0.0035, 0.022), (0, 0.0225)], "steel_bare", 8, axis=(0, -1, 0))
            b.at(x, 0.112, 1.318, 0, rng.uniform(-3, 3), 0)
            if fam == "brush":
                w = 0.016 + 0.004 * k
                b.box((-0.008, -0.005, -0.12), (0.008, 0.005, 0.014), "shop_paint_red", 0.004)
                b.box((-w, -0.0065, -0.155), (w, 0.0065, -0.115), "steel_bare", 0.002)
                b.box((-w * 0.95, -0.0055, -0.205), (w * 0.95, 0.0055, -0.153), ("shop_book_brown", "shop_paper")[k % 2], 0.003)
            else:
                b.rev((0, 0, 0.012), [(0, 0), (0.009, 0.001), (0.0125, 0.012), (0.0105, 0.05), (0.0125, 0.095), (0.009, 0.108), (0, 0.108)], ("shop_pine", "teak")[fam == "file"], 12, axis=(0, 0, -1))
                w = 0.005 + 0.0018 * k
                b.box((-w, -0.002, -0.245 - 0.01 * (k % 3)), (w, 0.002, -0.095), ("steel_bare", "iron_dark")[fam == "file"], 0.0008)
            x += 0.052
        x += 0.10
    b.at()
    # A ledge of small tins under the tools, planes and boxes on the deck, bigger things beneath.
    for i in range(26):
        x = -3.05 + i * 0.236 + rng.uniform(-0.03, 0.03)
        if min(abs(x - q) for q in xs) > 0.07:
            tin(b, x, 0.085, 0.7605, 0.036, rng.uniform(0.08, 0.13), ("steel_yellow", "steel_cream", "shop_tin_blue", "shop_tin_red")[i % 4])
    for i, x in enumerate((-2.9, -2.45, -1.55, -0.55, 0.15, 0.95, 1.65, 2.4, 2.9)):
        if i % 3 == 0:
            b.at(x, -0.07, 0.761, 0, 0, rng.uniform(-14, 14))
            hand_plane(b)
        else:
            b.at()
            parts_box(b, x, -0.09, 0.761, 0.30, 0.17, 0.085, rng)
    b.at()
    for k, z in enumerate((0.10, 0.44)):
        for i in range(5):
            fill_shelf(b, xs[i] + 0.04, xs[i + 1] - 0.04 - rng.uniform(0, 0.2), -0.18, 0.17, z, 0.27, (("carton", "tin", "carton"), ("tin", "box", "carton"))[k])
    b.done()


def hand_plane(b):
    b.box((-0.125, -0.030, 0.0), (0.125, 0.030, 0.052), "shop_pine", 0.004, grain="x")
    b.box((0.010, -0.0245, 0.03), (0.017, 0.0245, 0.125), "steel_bare", 0.001, (0, 38, 0), (0.0135, 0, 0.03))
    b.box((0.022, -0.020, 0.045), (0.036, 0.020, 0.105), "teak", 0.003, (0, 38, 0), (0.0135, 0, 0.03))
    b.rod([(-0.085, 0, 0.050), (-0.092, 0, 0.085), (-0.080, 0, 0.112), (-0.060, 0, 0.118)], 0.011, "teak", 12)
    b.rev((0.092, 0, 0.051), [(0.010, 0), (0.009, 0.012), (0.016, 0.026), (0.015, 0.036), (0, 0.041)], "teak", 16)


def parts_box(b, x, y, z, w, d, h, rng):
    """An open tray of screws and fittings, divided in three."""
    for s in (-1, 1):
        b.box((x - w / 2, y + s * (d / 2 - 0.005) - 0.005, z), (x + w / 2, y + s * (d / 2 - 0.005) + 0.005, z + h), "shop_pine", 0.002, grain="x")
        b.box((x + s * (w / 2 - 0.005) - 0.005, y - d / 2 + 0.0101, z), (x + s * (w / 2 - 0.005) + 0.005, y + d / 2 - 0.0101, z + h - 0.001), "shop_pine", 0.002)
    b.box((x - w / 2 + 0.0101, y - d / 2 + 0.0101, z), (x + w / 2 - 0.0101, y + d / 2 - 0.0101, z + 0.008), "shop_pine", 0.001)
    for q in (-w / 6, w / 6):
        b.box((x + q - 0.003, y - d / 2 + 0.0101, z + 0.008), (x + q + 0.003, y + d / 2 - 0.0101, z + h - 0.010), "shop_pine", 0.001)
    for q, m in ((-w / 3, "steel_bare"), (0, "brass"), (w / 3, "iron_dark")):
        for _i in range(10):
            c = Vector((x + q + rng.uniform(-0.034, 0.034) * w / 0.3, y + rng.uniform(-0.055, 0.055) * d / 0.17, z + rng.uniform(0.012, 0.042)))
            a, e = rng.uniform(0, TAU), rng.uniform(-0.5, 0.5)
            v = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            b.rev(c, [(0.0045, 0.0), (0.0045, 0.002), (0.0018, 0.003), (0.0012, 0.026)], m, 6, axis=v)


@piece("kit.shop.bench_work", replaces="asset.lane.furniture.bench_work")
def _(p):
    """180 x 70, top 85. A joiner's bench: thick boards, tool well at the back, front vice, a shelf, work in progress."""
    b, rng = Bulk(p), p.rng
    planks(b, -0.90, 0.90, -0.275, 0.16, 0.785, 0.850, 3, "teak", gap=0.0016, bev=0.006, mended=0, mend="wood_pale")
    b.box((-0.90, 0.162, 0.775), (0.90, 0.332, 0.796), "wood_dark", 0.003, grain="x")
    b.box((-0.90, 0.330, 0.765), (0.90, 0.350, 0.850), "teak", 0.004, grain="x")
    for x in (-0.89, 0.89):
        b.box((x - 0.0098, 0.1605, 0.7965), (x + 0.0098, 0.3295, 0.849), "teak", 0.003, grain="y")
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * 0.72 - 0.045, (0.265 if sy > 0 else -0.195) - 0.045, 0), (sx * 0.72 + 0.045, (0.265 if sy > 0 else -0.195) + 0.045, 0.785), "wood_dark", 0.006, grain="z")
        b.box((sx * 0.72 - 0.022, -0.151, 0.16), (sx * 0.72 + 0.022, 0.221, 0.24), "wood_dark", 0.004, grain="y")
        b.box((sx * 0.72 - 0.022, -0.151, 0.68), (sx * 0.72 + 0.022, 0.221, 0.775), "wood_dark", 0.004, grain="y")
    for y in (-0.195, 0.265):
        b.box((-0.676, y - 0.020, 0.15), (0.676, y + 0.020, 0.235), "wood_dark", 0.004, grain="x")
        b.box((-0.676, y - 0.018, 0.69), (0.676, y + 0.018, 0.784), "wood_dark", 0.004, grain="x")
        for sx in (-1, 1):
            b.rev((sx * 0.72, y + (0.045 if y > 0 else -0.045), 0.195), [(0.011, 0), (0.011, 0.005), (0.007, 0.008), (0, 0.008)], "iron_dark", 6, axis=(0, 1 if y > 0 else -1, 0))
    for i in range(6):
        x0 = -0.67 + i * 1.34 / 6
        b.box((x0 + 0.002, -0.245, 0.2355), (x0 + 1.34 / 6 - 0.002, 0.245, 0.254), "teak", 0.003, grain="y")
    drawer(b, 0.02, 0.44, 0.60, 0.69, -0.216, "teak", panel=False)
    b.box((0.03, -0.212, 0.605), (0.43, 0.10, 0.685), "wood_dark", 0.002)
    # The front vice at the left end: a hardwood jaw, two guide bars and a screw with a sliding bar.
    b.box((-0.80, -0.338, 0.655), (-0.46, -0.299, 0.846), "shop_pine", 0.008, grain="x")
    for x in (-0.74, -0.52):
        b.rev((x, -0.285, 0.735), [(0, 0), (0.010, 0), (0.010, 0.11), (0, 0.11)], "steel_bare", 14, axis=(0, 1, 0))
    b.rev((-0.63, -0.25, 0.745), [(0, 0), (0.014, 0), (0.014, 0.073), (0.024, 0.074), (0.026, 0.080), (0.026, 0.104), (0.020, 0.110), (0, 0.112)], "iron_dark", 20, axis=(0, -1, 0))
    b.rev((-0.765, -0.3465, 0.700), [(0, 0), (0.010, 0.002), (0.010, 0.012), (0.0065, 0.014), (0.0065, 0.272), (0.010, 0.274), (0.010, 0.284), (0, 0.286)], "steel_bare", 12, axis=(0.94, 0, 0.34))
    b.box((-0.70, -0.2985, 0.72), (-0.56, -0.2765, 0.985), "shop_ply", 0.003, (0, 6, 0), grain="z")
    b.at(0.02, -0.12, 0.8505, 0, 0, 14)
    hand_plane(b)
    b.at(0.34, -0.10, 0.8505, 0, 0, -7)
    b.box((-0.30, -0.045, 0.0), (0.42, 0.045, 0.028), "shop_pine", 0.002, grain="x")
    b.at(0.60, 0.24, 0.8085, 90, 0, -76)
    hammer(b)
    for k, x in enumerate((-0.62, -0.56, -0.50, -0.44)):
        b.at(x, 0.2 + k * 0.01, 0.8105, -90, 0, 12 - k * 5)
        screwdriver(b, ("shop_plastic_red", "shop_plastic_yellow", "teak", "shop_plastic_blue")[k])
    b.at()
    parts_box(b, -0.14, 0.247, 0.7965, 0.30, 0.15, 0.06, rng)
    for i in range(16):  # curled shavings round the plane
        x, y, r, w = rng.uniform(-0.28, 0.16), rng.uniform(-0.31, 0.02), rng.uniform(0.008, 0.015), rng.uniform(0.010, 0.020)
        turns, m, a0 = rng.uniform(1.2, 1.9), 16, rng.uniform(0, 360)
        b.at(x, y, 0.8505 + r, 0, 0, a0)
        rings = []
        for q in range(m):
            a = q / (m - 1) * turns * TAU
            rr = r * (0.55 + 0.45 * q / (m - 1))
            rings.append([(e, k2 * math.cos(a), k2 * math.sin(a)) for e, k2 in ((-w / 2, rr), (-w / 2, rr - 0.0005), (w / 2, rr - 0.0005), (w / 2, rr))])
        b.loft([r2[::-1] for r2 in rings], "shop_ply")
    b.at()
    carton(b, -0.60, -0.21, 0.2545, 0.40, 0.38, 0.25, rz=4)
    for k, x in enumerate((-0.02, 0.09, 0.20)):
        tin(b, x, -0.10 + 0.05 * k, 0.2545, 0.052, 0.13 + 0.03 * (k % 2), ("steel_cream", "shop_tin_blue", "steel_yellow")[k])
    for k in range(4):
        b.box((0.30, 0.02 + k * 0.05, 0.2545), (0.66, 0.06 + k * 0.05, 0.2745 + 0.02 * (k % 2)), ("teak", "shop_pine")[k % 2], 0.002, (0, 0, rng.uniform(-3, 3)), grain="x")
    b.done()


@piece("kit.shop.table_finishing", replaces="asset.lane.furniture.table_finishing")
def _(p):
    """120 x 60, top 80. The finishing table: a treadle sewing machine at work on a blue cloth, threads, shears and a tape."""
    b, rng = Bulk(p), p.rng
    planks(b, -0.60, 0.60, -0.30, 0.30, 0.772, 0.800, 3, "teak", bev=0.005)
    b.box((-0.54, -0.255, 0.715), (0.54, 0.255, 0.771), "wood_dark", 0.004, grain="x")
    drawer(b, -0.50, -0.20, 0.706, 0.768, -0.257, "teak", panel=False)
    # Cast side frames: an open lattice of flat curves on rolling feet.
    for sx in (-1, 1):
        x = sx * 0.44
        for y in (-0.19, 0.19):
            b.strut((x, y, 0.045), (x, y * 0.62, 0.40), 0.030, 0.018, "iron_dark", side=(1, 0, 0))
            b.strut((x, y * 0.62, 0.39), (x, y * 1.12, 0.716), 0.030, 0.018, "iron_dark", side=(1, 0, 0))
            b.rev((x - 0.012, y * 1.05, 0.024), [(0, 0), (0.022, 0), (0.024, 0.003), (0.024, 0.021), (0.022, 0.024), (0, 0.024)], "iron_dark", 20, axis=(1, 0, 0))
            b.rod([(x, y * 0.30 + (0.055 - 0.0022 * k) * math.cos(k * 0.42), 0.565 + (0.055 - 0.0022 * k) * math.sin(k * 0.42)) for k in range(20)], 0.006, "iron_dark", 8)
            b.rod([(x, y * 0.33 + (0.045 - 0.0018 * k) * math.cos(-k * 0.42), 0.225 + (0.045 - 0.0018 * k) * math.sin(-k * 0.42)) for k in range(20)], 0.006, "iron_dark", 8)
        b.box((x - 0.0085, -0.205, 0.045), (x + 0.0085, 0.205, 0.072), "iron_dark", 0.004, grain="y")
        b.box((x - 0.0085, -0.125, 0.385), (x + 0.0085, 0.125, 0.412), "iron_dark", 0.004, grain="y")
    b.rev((-0.43, 0.19, 0.30), [(0, 0), (0.010, 0), (0.010, 0.86), (0, 0.86)], "iron_dark", 12, axis=(1, 0, 0))
    b.rev((-0.43, 0.0, 0.085), [(0, 0), (0.009, 0), (0.009, 0.86), (0, 0.86)], "iron_dark", 12, axis=(1, 0, 0))
    b.at(0.0, 0.0, 0.100, 9, 0, 0)
    for i in range(7):
        b.box((-0.19, -0.135 + i * 0.042, -0.005), (0.19, -0.115 + i * 0.042, 0.005), "iron_dark", 0.002)
    for x in (-0.19, 0.0, 0.19):
        b.box((x - 0.010, -0.150, -0.0065), (x + 0.010, 0.150, 0.0068), "iron_dark", 0.003)
    b.at(0.345, 0.12, 0.33)
    b.ring((0, 0, 0), 0.150, 0.010, "iron_dark", axis=(1, 0, 0), n=10, m=36)
    b.rev((-0.014, 0, 0), [(0, 0), (0.024, 0), (0.024, 0.028), (0, 0.028)], "iron_dark", 18, axis=(1, 0, 0))
    for k in range(5):
        a = k * TAU / 5 + 0.3
        b.strut((0, 0.022 * math.cos(a), 0.022 * math.sin(a)), (0, 0.143 * math.cos(a), 0.143 * math.sin(a)), 0.016, 0.009, "iron_dark", side=(1, 0, 0))
    b.strut((-0.022, 0.03, 0.05), (-0.12, -0.08, -0.215), 0.012, 0.008, "steel_bare")
    b.at()
    for dy in (-0.146, 0.146):  # the leather belt up to the machine's wheel
        b.strut((0.345, 0.12 + dy * 0.98, 0.35), (0.305, 0.06 + dy * 0.30, 0.955), 0.006, 0.005, "shop_book_brown", 0.001)
    sewing_machine(b, 0.10, 0.055, 0.800)
    for k, m in enumerate(("shop_cloth_red", "shop_cloth_mustard", "cloth_green", "shop_cloth_white", "shop_cloth_indigo")):
        x, y = 0.40 + (k % 3) * 0.055 + 0.02 * (k // 3), 0.215 - (k // 3) * 0.055
        b.rev((x, y, 0.800), [(0, 0), (0.017, 0), (0.018, 0.003), (0.008, 0.008), (0.008, 0.042), (0.018, 0.047), (0.017, 0.050), (0, 0.050)], "shop_pine", 18)
        b.rev((x, y, 0.800), [(0.0085, 0.0085), (0.0155, 0.012), (0.0165, 0.025), (0.0155, 0.038), (0.0085, 0.0415)], m, 18)
    scissors(b, -0.42, 0.19, 0.8005, 62, 1.15)
    tape = [(0.40 + 0.012 * math.sin(k * 0.5) + 0.004 * k, -0.24 + k * 0.012, 0.8016 + 0.003 * max(0, math.sin(k * 0.9))) for k in range(16)]
    b.loft([[(x - 0.007, y, z), (x - 0.007, y, z - 0.0008), (x + 0.007, y, z - 0.0008), (x + 0.007, y, z)][::-1] for x, y, z in tape], "shop_plastic_yellow")
    folded(b, -0.46, -0.03, 0.8005, 0.20, 0.24, 4, ("shop_cloth_pink", "shop_cloth_cream", "cloth_green", "shop_cloth_sky"), t=0.022, layers=2)
    b.done()

    def work(u, v):
        """The piece being sewn: flat under the needle, gathered towards the machine's pillar, falling over the front edge."""
        x = -0.33 + 0.56 * u + 0.012 * math.sin(v * 7)
        s = v * 0.62
        if s < 0.26:
            t = 0.26 - s
            y, z = -0.306 - 0.006 * math.sin(u * 22) * t / 0.26, 0.797 - t
            y -= 0.012 * t / 0.26
        else:
            y, z = -0.306 + (s - 0.26), 0.8035
            z += 0.007 * max(0.0, wob(u * 5, v * 6, f=1.6)) + 0.030 * max(0.0, (v - 0.80) / 0.2) * (0.5 + 0.5 * math.sin(u * 26)) * (1 if u < 0.42 or u > 0.72 else 0.1)
            if abs(x + 0.105) < 0.10 and y > -0.05:
                z = 0.8345 if y > -0.02 else 0.8035 + (y + 0.05) / 0.03 * 0.031
        return (x, y, z)
    cloth(p, work, 56, 60, (0.56, 0.62), ("cloth_blue", "shop_cloth_cream"), lambda i, j: 1 if j in (1, 2) else 0, 0.0018)


def sewing_machine(b, x, y, z):
    """An old black treadle head of no particular make: bed, pillar, arm, needle bar, hand wheel. The needle is at -X."""
    m = "shop_enamel_black"
    b.at(x, y, z)
    b.box((-0.215, -0.088, 0.0), (0.205, 0.088, 0.030), m, 0.008, grain="x")
    b.box((-0.205, -0.0895, 0.010), (0.195, -0.087, 0.0135), "brass", 0.0005)
    path = [((0.135, 0, 0.026), 0.044, 0.050), ((0.137, 0, 0.055), 0.034, 0.040), ((0.137, 0, 0.11), 0.029, 0.033), ((0.133, 0, 0.16), 0.031, 0.034), ((0.118, 0, 0.200), 0.036, 0.034),
            ((0.085, 0, 0.222), 0.032, 0.032), ((0.03, 0, 0.226), 0.026, 0.028), ((-0.06, 0, 0.222), 0.024, 0.026), ((-0.13, 0, 0.218), 0.027, 0.028), ((-0.165, 0, 0.214), 0.031, 0.029), ((-0.196, 0, 0.212), 0.030, 0.027)]
    rings, n = [], 24
    for i, (c, r, w) in enumerate(path):
        a, e = Vector(path[max(0, i - 1)][0]), Vector(path[min(len(path) - 1, i + 1)][0])
        t = (e - a).normalized()
        up = Vector((0, 1, 0)).cross(t) * -1
        side = t.cross(up)
        rings.append([Vector(c) + up * r * math.cos(TAU * k / n) + side * w * math.sin(TAU * k / n) for k in range(n)])
    b.loft(rings, m)
    b.rev((-0.1965, 0, 0.212), [(0.026, 0), (0.026, 0.004), (0.020, 0.006), (0, 0.006)], "steel_bare", 24, axis=(-1, 0, 0))
    b.box((-0.190, -0.017, 0.110), (-0.158, 0.017, 0.215), m, 0.007, grain="z")
    b.rev((-0.174, 0, 0.040), [(0, 0), (0.0009, 0.0), (0.0011, 0.034), (0.0045, 0.036), (0.0045, 0.205), (0.0065, 0.206), (0.0065, 0.212), (0, 0.213)], "steel_bare", 12)
    b.rev((-0.174, 0.013, 0.036), [(0, 0), (0.0036, 0.0), (0.0036, 0.208), (0.007, 0.209), (0.007, 0.218), (0, 0.219)], "steel_bare", 12)
    b.box((-0.187, -0.016, 0.0365), (-0.161, 0.016, 0.0395), "steel_bare", 0.001)
    b.box((-0.205, -0.050, 0.0300), (-0.145, 0.050, 0.0318), "steel_bare", 0.0008)
    b.rev((0.168, 0, 0.196), [(0, 0), (0.012, 0), (0.012, 0.012), (0.058, 0.013), (0.066, 0.016), (0.066, 0.030), (0.058, 0.033), (0.052, 0.024), (0.018, 0.024), (0.016, 0.040), (0, 0.041)], "steel_bare", 40, axis=(1, 0, 0))
    b.rev((0.05, 0, 0.246), [(0, 0), (0.0025, 0), (0.0025, 0.066), (0, 0.067)], "steel_bare", 8)
    b.rev((0.05, 0, 0.254), [(0, 0), (0.016, 0.0), (0.017, 0.003), (0.008, 0.007), (0.0145, 0.011), (0.0155, 0.024), (0.0145, 0.036), (0.008, 0.040), (0.017, 0.044), (0.016, 0.047), (0, 0.047)], "cloth_blue", 18)
    b.rod([(0.05, -0.014, 0.28), (-0.03, -0.012, 0.268), (-0.12, -0.020, 0.262), (-0.166, -0.022, 0.235), (-0.176, -0.006, 0.075)], 0.0005, "cloth_blue", 4)
    b.rev((-0.120, -0.027, 0.214), [(0.012, 0), (0.012, 0.004), (0.004, 0.005), (0.004, 0.014), (0.007, 0.015), (0.007, 0.019), (0, 0.020)], "steel_bare", 16, axis=(0, -1, 0))
    for x0, x1 in ((-0.09, 0.055),):
        b.box((x0, -0.0282, 0.2155), (x1, -0.0265, 0.2168), "brass", 0.0003)
        b.box((x0, -0.0282, 0.2305), (x1, -0.0265, 0.2318), "brass", 0.0003)
    b.at()


@piece("kit.shop.desk_packing", replaces="asset.lane.furniture.desk_packing")
def _(p):
    """160 x 60, top 78. The packing desk: a roll of brown paper on its cutter, two parcels tied with string, twine, tape, shears."""
    b, rng = Bulk(p), p.rng
    planks(b, -0.80, 0.80, -0.30, 0.30, 0.750, 0.780, 4, "teak", bev=0.005)
    b.box((0.33, -0.255, 0.07), (0.76, 0.265, 0.7495), "wood_dark", 0.004, grain="z")
    b.box((0.345, -0.235, 0.0), (0.745, 0.250, 0.0695), "wood_dark", 0.003)
    for z0, z1 in ((0.60, 0.735), (0.44, 0.595), (0.09, 0.435)):
        drawer(b, 0.345, 0.745, z0, z1, -0.255, "teak")
    for y in (-0.24, 0.245):
        b.box((-0.745, y - 0.025, 0), (-0.695, y + 0.025, 0.7495), "wood_dark", 0.004, grain="z", foot=(0, 0, 0.8))
    b.box((-0.73, -0.214, 0.12), (-0.71, 0.219, 0.16), "wood_dark", 0.003, grain="y")
    b.box((-0.694, 0.235, 0.52), (0.3295, 0.255, 0.7495), "teak", 0.003, grain="x")
    b.box((-0.694, -0.252, 0.665), (0.3295, -0.232, 0.7495), "wood_dark", 0.003, grain="x")
    b.box((-0.7095, 0.125, 0.13), (0.3295, 0.155, 0.15), "wood_dark", 0.003, grain="x")
    # Paper roll at the left, lying along Y on iron ears, its tongue pulled out across the desk.
    for y in (-0.215, 0.255):
        b.box((-0.765, y - 0.003, 0.7805), (-0.585, y + 0.003, 0.7875), "iron_dark", 0.001)
        b.strut((-0.675, y, 0.785), (-0.675, y, 0.885), 0.030, 0.006, "iron_dark")
    b.rev((-0.675, -0.225, 0.872), [(0, 0), (0.008, 0), (0.008, 0.49), (0, 0.49)], "steel_bare", 12, axis=(0, 1, 0))
    b.rev((-0.675, -0.19, 0.872), [(0.020, 0.0), (0.045, 0.001), (0.074, 0.0), (0.075, 0.001), (0.075, 0.419), (0.074, 0.42), (0.045, 0.419), (0.020, 0.42), (0.020, 0.0)], "shop_kraft", 40, axis=(0, 1, 0))
    tongue = [(-0.675 + 0.0755 * math.sin(a), 0.872 - 0.0755 * math.cos(a)) for a in (1.5, 1.2, 0.9, 0.6)] + [(-0.60, 0.7905), (-0.52, 0.7845), (-0.42, 0.7822), (-0.33, 0.7825), (-0.285, 0.790), (-0.265, 0.803)]
    b.loft([[(x, -0.19, z), (x, -0.19, z - 0.0006), (x, 0.23, z - 0.0006), (x, 0.23, z)] for x, z in tongue][::-1], "shop_kraft")
    b.box((-0.560, -0.21, 0.7865), (-0.548, 0.25, 0.7965), "steel_bare", 0.001, (0, 20, 0))
    parcels = ((-0.08, 0.10, 0.36, 0.24, 0.135, -8, "shop_kraft"), (-0.06, 0.09, 0.27, 0.19, 0.085, 5, "shop_paper_blue"), (0.36, 0.12, 0.30, 0.22, 0.10, 6, "shop_kraft"))
    for i, (x, y, w, d, h, rz, m) in enumerate(parcels):
        z = 0.7805 + (0.1365 if i == 1 else 0)
        b.at(x, y, z, 0, 0, rz)
        b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), m, 0.004)
        for s in (-1, 1):  # folded paper ends
            b.box((s * w / 2 - 0.0012, -d / 2 + 0.012, h * 0.32), (s * w / 2 + 0.0012, d / 2 - 0.012, h * 0.70), m, 0.0008, (0, s * 1.2, 0))
        b.rod([(-w / 2 - 0.0012, 0, 0), (-w / 2 - 0.0012, 0, h + 0.0012), (w / 2 + 0.0012, 0, h + 0.0012), (w / 2 + 0.0012, 0, 0)], 0.0014, "shop_jute", 6)
        b.rod([(0.01, -d / 2 - 0.0012, 0), (0.01, -d / 2 - 0.0012, h + 0.0014), (0.01, d / 2 + 0.0012, h + 0.0014), (0.01, d / 2 + 0.0012, 0)], 0.0014, "shop_jute", 6)
        for s in (-1, 1):
            b.rod([(0.01 + s * 0.026 * math.sin(math.pi * k / 10), s * 0.018 * math.sin(TAU * k / 10), h + 0.003) for k in range(11)], 0.0013, "shop_jute", 6)
        b.box((-w * 0.42, -d * 0.40, h - 0.0005), (-w * 0.05, -d * 0.08, h + 0.0006), "shop_paper", 0.0003)
    b.at(0.66, 0.17, 0.7805)
    ring_ball(b, 0.044)
    b.at(0.60, -0.05, 0.7805)
    b.rev((0, 0, 0), [(0.036, 0.0), (0.052, 0.0), (0.053, 0.001), (0.053, 0.047), (0.052, 0.048), (0.036, 0.048), (0.036, 0.0)], "shop_tape", 32)
    b.at()
    scissors(b, 0.42, -0.19, 0.7805, 74, 1.1)
    b.box((0.64, -0.24, 0.7805), (0.75, -0.15, 0.7965), "shop_tin_blue", 0.003)
    b.box((0.648, -0.232, 0.7960), (0.742, -0.158, 0.7985), "shop_ink", 0.001)
    b.rev((0.695, -0.115, 0.7805), [(0, 0), (0.016, 0), (0.016, 0.014), (0.009, 0.018), (0.008, 0.032), (0.014, 0.050), (0.011, 0.064), (0, 0.068)], "teak", 20)
    b.done()


def ring_ball(b, r):
    """A ball of jute twine, wound at a few angles."""
    b.rev((0, 0, 0), [(r * 0.97 * math.sin(math.pi * k / 12), r - r * 0.97 * math.cos(math.pi * k / 12)) for k in range(13)], "shop_jute", 24)
    for i in range(26):
        t = (i % 13 - 6) / 6.6
        a = 0.6 * (i // 13) + 0.3 * (i % 13)
        axis = Vector((math.sin(0.5 + (i // 13) * 1.4) * math.cos(0.4), math.sin(a * 0.05), math.cos(0.5 + (i // 13) * 1.4)))
        axis.normalize()
        b.ring(Vector((0, 0, r)) + axis * r * t * 0.9, r * math.sqrt(max(0.05, 1 - (t * 0.9) ** 2)) * 0.985, 0.0014, "shop_jute", axis=axis, n=5, m=24)


# ------------------------------------------------------------ the stationer
PENS = ("shop_plastic_blue", "shop_plastic_red", "plastic_black", "shop_plastic_green", "shop_plastic_orange")


def pen(b, x, y, z, ln, m, lean, rz):
    """A capped pen or pencil standing in a cup, foot at x, y, z."""
    old = b.m
    b.at(x, y, z, 0, lean, rz)
    b.m = old @ b.m
    r = 0.0042
    b.rev((0, 0, 0), [(0, 0), (0.0012, 0.0), (r, 0.018), (r, ln * 0.62), (r * 1.25, ln * 0.62 + 0.0006), (r * 1.2, ln - 0.004), (r * 0.8, ln), (0, ln)], m, 8)
    b.m = old


def pen_cup(b, x, y, z, mat, count, rng, r=0.036, h=0.10):
    b.rev((x, y, z), [(0, 0), (r, 0), (r, h), (r - 0.0022, h), (r - 0.0022, 0.004), (0, 0.004)], mat, 24)
    for i in range(count):
        a = i * 2.4
        q = r * 0.62 * math.sqrt((i + 0.5) / count)
        pen(b, x + q * math.cos(a), y + q * math.sin(a), z + 0.0045, rng.uniform(0.135, 0.165), PENS[i % 5] if count > 6 else "shop_plastic_yellow", 8 * q / r + rng.uniform(1, 6), math.degrees(a))


def geometry_box(b, x, y, z, rz, mat, opened=False):
    """A shallow pressed-tin instrument box, 17 x 7.5 x 1.8; opened, it shows compasses, a set square, a rule and a pencil."""
    old = b.m
    b.at(x, y, z, 0, 0, rz)
    b.m = old @ b.m
    w, d = 0.17, 0.075
    if not opened:
        b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, 0.010), mat, 0.003)
        b.box((-w / 2 - 0.0008, -d / 2 - 0.0008, 0.0085), (w / 2 + 0.0008, d / 2 + 0.0008, 0.018), mat, 0.004)
        b.box((-w * 0.30, -d * 0.24, 0.0177), (w * 0.30, d * 0.24, 0.0186), "shop_paper_yellow", 0.0004)
    else:
        for s in (-1, 1):
            b.box((-w / 2, s * (d / 2 - 0.0007) - 0.0007, 0), (w / 2, s * (d / 2 - 0.0007) + 0.0007, 0.011), mat, 0.0005)
            b.box((s * (w / 2 - 0.0007) - 0.0007, -d / 2 + 0.0015, 0), (s * (w / 2 - 0.0007) + 0.0007, d / 2 - 0.0015, 0.011), mat, 0.0005)
        b.box((-w / 2 + 0.0015, -d / 2 + 0.0015, 0.0003), (w / 2 - 0.0015, d / 2 - 0.0015, 0.0015), "steel_bare", 0.0003)
        b.box((-w / 2, d / 2 - 0.0002, 0.010), (w / 2, d / 2 + 0.0085, 0.010 + d), mat, 0.003, (-16, 0, 0), (0, d / 2, 0.010))
        b.box((-0.078, 0.018, 0.002), (0.074, 0.032, 0.0036), "shop_plastic_yellow", 0.0004)
        pts = [(0.010, -0.030), (0.074, -0.030), (0.074, 0.010)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            b.strut((x0, y0, 0.0035), (x1, y1, 0.0035), 0.006, 0.0016, "shop_plastic_green", 0.0003, side=(0, 0, 1))
        b.strut((-0.070, -0.026, 0.005), (-0.012, -0.006, 0.005), 0.0045, 0.004, "steel_bare", 0.0008)
        b.strut((-0.070, 0.006, 0.005), (-0.012, -0.004, 0.005), 0.0045, 0.004, "steel_bare", 0.0008)
        b.rev((-0.016, -0.005, 0.005), [(0, 0), (0.0035, 0), (0.0045, 0.004), (0.0035, 0.014), (0, 0.015)], "brass", 12, axis=(1, 0.05, 0))
    b.m = old


def globe(p, b, x, y, z, r=0.105):
    """A school globe on a turned stand, tilted, with a brass meridian. The land is invented by noise: no real map."""
    b.rev((x, y, z), [(0, 0), (0.072, 0), (0.075, 0.004), (0.072, 0.012), (0.045, 0.018), (0.016, 0.026), (0.010, 0.040), (0.013, 0.052), (0.008, 0.062), (0, 0.064)], "wood_dark", 32)
    c = Vector((x, y, z + 0.068 + r + 0.012))
    t = math.radians(23)
    arc = []
    for k in range(21):
        a = -math.pi / 2 - math.pi * k / 20
        q = Vector((math.cos(a), 0, math.sin(a))) * (r + 0.010)
        arc.append(c + Vector((q.x * math.cos(t) + q.z * math.sin(t), 0, -q.x * math.sin(t) + q.z * math.cos(t))))
    b.rod(arc, 0.0032, "brass", 8)
    ax = Vector((math.sin(t), 0, math.cos(t)))
    b.rev(c - ax * (r + 0.013), [(0, 0), (0.0035, 0), (0.0035, 2 * r + 0.026), (0, 2 * r + 0.026)], "brass", 10, axis=ax)
    b.strut((x, y, z + 0.058), tuple(arc[0] + Vector((0.004, 0, 0))), 0.010, 0.008, "brass", 0.002)
    orb(p, c, r, ("shop_sea", "shop_land"), lambda d: 1 if wob(d.x + 1.5, d.y, d.z * 0.9, 1.7) + 0.4 * wob(d.x, d.y + 3, d.z, 4.5) > 0.12 else 0, 96, 48, tilt=(0, 23, 0))


@piece("kit.shop.shelf_stationery", replaces="asset.lane.furniture.shelf_wall in the stationery shop")
def _(p):
    """150 x 30 x 180, stocked for school: ledgers and box files, exercise books in bundles, readers, inks, chalk, chart rolls."""
    b, rng = Bulk(p), p.rng
    wall_shelf(b, back="teak")
    z = shelf_levels()
    bays = ((-0.720, -0.016), (0.016, 0.720))
    for k, (x0, x1) in enumerate(bays):  # box files and big ledgers at the foot
        x = x0 + 0.01
        for i in range(8 if k == 0 else 6):
            m = ("shop_book_green", "shop_book_brown", "shop_book_red")[(i // 3 + k) % 3]
            nx = book(b, x, -0.105, z[0], 0.074 if k == 0 else 0.060, 0.305, 0.225, m)
            b.box((x + 0.012, -0.1062, z[0] + 0.19), (nx - 0.012, -0.1035, z[0] + 0.26), "shop_paper", 0.0004)
            b.ring(((x + nx) / 2, -0.1065, z[0] + 0.07), 0.010, 0.0018, "steel_bare", axis=(0, 1, 0), n=6, m=14) if k == 0 else None
            x = nx + 0.002
        if k:
            for i in range(3):
                b.box((x + 0.02, -0.11, z[0] + i * 0.052), (x + 0.26, 0.10, z[0] + i * 0.052 + 0.050), "shop_book_blue", 0.003, (0, 0, rng.uniform(-2, 2)))
                b.box((x + 0.022, -0.1115, z[0] + i * 0.052 + 0.006), (x + 0.258, -0.108, z[0] + i * 0.052 + 0.044), "shop_paper", 0.001) if i < 0 else None
    for k, (x0, x1) in enumerate(bays):  # exercise books, tied by the dozen
        for i in range(4):
            x = x0 + 0.095 + i * 0.172
            zz = z[1]
            for j in range(rng.randint(2, 3)):
                m = ("shop_book_blue", "shop_book_yellow", "shop_book_pink", "shop_book_green", "shop_book_red")[(i + j // 2 + 2 * k) % 5]
                top = notebooks(b, x, -0.012, zz, 0.155, 0.205, 11, m, jog=0.0015, lite=True)
                b.rod([(x - 0.0785, -0.012, zz), (x + 0.0785, -0.012, zz), (x + 0.0785, -0.012, top + 0.001), (x - 0.0785, -0.012, top + 0.001)], 0.0011, "shop_jute", 5, True)
                zz = top + 0.002
    for k, (x0, x1) in enumerate(bays):  # readers, spines out, one leaning where a copy has been sold
        x = x0 + 0.008
        run = 0
        while x < x1 - (0.10 if k else 0.045):
            if run == 0:
                m, t, h, run = rng.choice(BOOKS), rng.uniform(0.012, 0.028), rng.uniform(0.19, 0.265), rng.randint(3, 6)
            x = book(b, x, -0.118 + rng.uniform(0, 0.006), z[2], t, h, 0.165, m)
            run -= 1
        if k:
            book(b, x + 0.052, -0.118, z[2], 0.018, 0.22, 0.165, "shop_book_yellow", lean=-13)
    x = -0.70
    for i in range(9):  # inks and gum
        for q in range(2):
            m = ("shop_ink", "shop_ink", "shop_book_blue", "shop_carrom_red")[i % 4]
            b.rev((x + 0.026, -0.100 + q * 0.060, z[3]), [(0, 0), (0.021, 0), (0.024, 0.004), (0.024, 0.040), (0.013, 0.048), (0.013, 0.053), (0, 0.053)], m, 16)
            b.rev((x + 0.026, -0.100 + q * 0.060, z[3] + 0.0525), [(0, 0), (0.0155, 0), (0.0155, 0.014), (0.0135, 0.016), (0, 0.016)], "plastic_black", 16)
            b.rev((x + 0.026, -0.100 + q * 0.060, z[3]), [(0.0235, 0.010), (0.0246, 0.0105), (0.0246, 0.034), (0.0235, 0.0345)], "shop_paper", 16)
        x += 0.053
    for q in range(3):
        geometry_box(b, -0.125, -0.07, z[3] + q * 0.0187, rng.uniform(-3, 3), ("steel_yellow", "shop_tin_blue", "steel_yellow")[q])
    for i in range(4):  # chalk and pencils by the box, the front ones open
        for q in range(4):
            m = ("shop_book_green", "shop_book_yellow", "shop_book_red", "shop_paper_blue")[i]
            b.box((0.03 + i * 0.105, -0.125, z[3] + q * 0.047), (0.13 + i * 0.105, 0.03, z[3] + q * 0.047 + 0.046), m, 0.0015, (0, 0, rng.uniform(-1, 1)))
            b.box((0.045 + i * 0.105, -0.1262, z[3] + q * 0.047 + 0.012), (0.115 + i * 0.105, -0.1235, z[3] + q * 0.047 + 0.034), "shop_paper", 0.0004)
    pen_cup(b, 0.51, -0.075, z[3], "steel_cream", 11, rng)
    pen_cup(b, 0.60, -0.075, z[3], "shop_tin_red", 11, rng)
    for q, (yy, zz) in enumerate(((-0.075, 0.0), (0.0, 0.0), (0.075, 0.0), (-0.038, 0.062), (0.038, 0.062), (0.0, 0.124))):  # chart paper rolls, end on
        m = ("shop_paper", "shop_paper_blue", "shop_paper_pink", "shop_paper_yellow", "shop_paper", "shop_paper_blue")[q]
        b.rev((-0.70, yy, z[4] + 0.0365 + zz), [(0.030, 0), (0.0355, 0.001), (0.036, 0.002), (0.036, 0.56 + 0.02 * (q % 3)), (0.030, 0.56 + 0.02 * (q % 3)), (0.024, 0.55), (0.024, 0.004), (0.030, 0.0)], m, 20, axis=(1, 0, 0))
    fill_shelf(b, 0.03, 0.40, -0.125, 0.12, z[4], 0.30, ("box", "notebook"))
    b.done()
    b = Bulk(p)
    globe(p, b, 0.56, -0.005, z[4], 0.098)
    b.done()


@piece("kit.shop.counter_stationery", replaces="the stationery shop's counter with its case and counter-top goods")
def _(p):
    """530 x 60 x 90. A glazed show counter: teak base, glass front with two display shelves, goods on top kept clear of the
    serving place (x -65 to 40)."""
    b, rng = Bulk(p), p.rng
    w, x1, yf, yb = 5.30, 2.62, -0.270, 0.280
    b.box((-x1 + 0.02, yf + 0.035, 0), (x1 - 0.02, yb - 0.02, 0.07), "wood_dark", 0.004, grain="x")
    b.at(0, 0, 0.066)
    panelled(b, -x1, x1, 0.0, 0.274, yf, "teak", 8, rail=0.045)
    b.at()
    b.box((-x1 + 0.022, yf + 0.0225, 0.3385), (x1 - 0.022, yb, 0.360), "teak", 0.003, grain="x")
    b.box((-x1 - 0.004, yf - 0.008, 0.340), (x1 + 0.004, yf + 0.022, 0.366), "teak", 0.005, grain="x")
    for s in (-1, 1):
        b.box((s * (x1 - 0.011) - 0.011, yf + 0.0225, 0.066), (s * (x1 - 0.011) + 0.011, yb, 0.3380), "teak", 0.003, grain="z")
        b.box((s * (x1 - 0.013) - 0.012, yf + 0.0285, 0.361), (s * (x1 - 0.013) + 0.012, yb, 0.8505), "teak", 0.003, grain="z")
    planks(b, -w / 2, w / 2, -0.30, 0.30, 0.852, 0.900, 3, "teak", gap=0.0014, bev=0.007)
    b.box((-1.15, -0.20, 0.8995), (-0.02 + 0.40, 0.14, 0.9022), "rubber", 0.001)
    bays = 6
    pw = (2 * x1) / bays
    for i in range(bays + 1):
        x = -x1 + i * pw
        lo, hi = max(-x1, x - 0.015), min(x1, x + 0.015)
        b.box((lo, yf, 0.366), (hi, yf + 0.028, 0.8515), "teak", 0.003, grain="z")
        if 0 < i < bays:
            b.box((x - 0.009, yf + 0.0285, 0.361), (x + 0.009, yb - 0.004, 0.8515), "wood_dark", 0.002, grain="z")
        if i < bays:
            b.box((x + 0.012, yf + 0.06, 0.612), (x + pw - 0.012, yb - 0.07, 0.618), "shop_glass_pale", 0.0015)
            for y in (yf + 0.075, yb - 0.09):
                b.box((x + 0.010, y, 0.602), (x + pw - 0.010, y + 0.012, 0.6115), "wood_dark", 0.002, grain="x")
    for i in range(3):  # sliding backs, one pushed open
        a = -x1 + 0.03 + i * 1.735 - (0.45 if i == 1 else 0)
        b.box((a, yb - 0.024 + 0.012 * (i % 2), 0.3602), (a + 1.75, yb - 0.014 + 0.012 * (i % 2), 0.8505), "teak", 0.002, grain="x")
    fronts = -0.205
    for i in range(bays):  # what each window shows: lower floor, then the glass shelf
        x0 = -x1 + i * pw + 0.045
        for zz, kind in ((0.3605, i % 3), (0.6185, (i + 1) % 3)):
            x = x0
            if kind == 0:
                for q in range(4):
                    m = ("shop_book_blue", "shop_book_pink", "shop_book_yellow", "shop_book_green", "shop_book_red")[(q + i) % 5]
                    notebooks(b, x + 0.085, fronts + 0.14, zz, 0.155, 0.21, 6 + 4 * (q % 2), m, jog=0.002, lite=True)
                    x += 0.192
            elif kind == 1:
                for q in range(4):
                    for r2 in range(2):
                        for t in range(1 + (q + r2) % 3):
                            geometry_box(b, x + 0.09, fronts + 0.05 + r2 * 0.12, zz + t * 0.0187, rng.uniform(-3, 3), ("steel_yellow", "shop_tin_blue", "shop_tin_red", "steel_cream")[(q + i) % 4], q == 1 and r2 == 0)
                    x += 0.196
            else:
                for q in range(2):  # pens laid in a stepped card tray
                    b.box((x, fronts, zz), (x + 0.36, fronts + 0.20, zz + 0.016), "shop_paper", 0.002)
                    for t in range(24):
                        b.rev((x + 0.016 + t * 0.0143, fronts + 0.02, zz + 0.0205), [(0, 0), (0.0045, 0.014), (0.0047, 0.09), (0.0056, 0.091), (0.0054, 0.144), (0, 0.146)], PENS[(t // 5 + q + i) % 5], 8, axis=(0, 1, 0))
                    x += 0.39
    z = 0.9002
    for k, (x, m) in enumerate(((-1.62, "shop_book_yellow"), (-1.42, "shop_book_blue"), (-1.62, None))):
        if m:
            notebooks(b, x, 0.04, z, 0.165, 0.215, 14 - 5 * k, (m, "shop_book_red") if k else m)
    for i, (x, m, n) in enumerate(((-2.30, "steel_cream", 12), (-2.19, "shop_tin_blue", 12), (-2.08, "steel_yellow", 6), (-2.25, "shop_tin_red", 11))):
        pen_cup(b, x, -0.09 + (0.11 if i == 3 else 0.0), z, m, n, rng)
    for q in range(4):
        geometry_box(b, -1.88, 0.05, z + q * 0.0187, rng.uniform(-6, 6), ("shop_tin_blue", "steel_yellow")[q % 2])
    geometry_box(b, -1.88, -0.12, z, -9, "steel_yellow", True)
    b.at()
    ledger(b, 0.62, 0.05, z)
    # Glass case of better pens, the bell, a jar of erasers, paper bags on a hook-over clip.
    b.box((1.02, -0.17, z), (1.66, 0.17, z + 0.016), "wood_dark", 0.003, grain="x")
    for t in range(12):
        b.rev((1.075 + t * 0.048, -0.06, z + 0.026), [(0, 0), (0.0052, 0.016), (0.0055, 0.075), (0.0066, 0.076), (0.0062, 0.128), (0, 0.130)], ("shop_ink", "shop_carrom_red", "brass", "plastic_black")[t % 4], 12, axis=(0, 1, 0.05))
    b.box((1.045, -0.145, z + 0.0155), (1.635, 0.145, z + 0.0185), "shop_cloth_red", 0.001)
    for s in (-1, 1):
        b.box((1.02, s * 0.166 - 0.005, z + 0.130), (1.66, s * 0.166 + 0.005, z + 0.139), "brass", 0.001)
        b.box((1.34 + s * 0.3165 - 0.005, -0.161, z + 0.130), (1.34 + s * 0.3165 + 0.005, 0.161, z + 0.1388), "brass", 0.001)
        for y in (-0.166, 0.166):  # corner posts carry the frame
            b.box((1.34 + s * 0.3155 - 0.0045, y - 0.0045, z + 0.0155), (1.34 + s * 0.3155 + 0.0045, y + 0.0045, z + 0.1305), "brass", 0.001)
    b.rev((0.47, -0.17, z), [(0, 0), (0.036, 0), (0.038, 0.004), (0.036, 0.010), (0.034, 0.012), (0.030, 0.026), (0.018, 0.037), (0.005, 0.041), (0.005, 0.047), (0.007, 0.049), (0.005, 0.053), (0, 0.054)], "brass", 28)
    jar(b, 1.86, -0.05, z, 0.060, 0.17, None, "shop_tin_red")
    b.rev((1.86, -0.05, z), [(0, 0.0045), (0.039, 0.0045), (0.039, 0.138), (0, 0.138)], "shop_glass_pale", 24)
    for i in range(80):  # rubbers heaped against the glass, round the pale core
        a, q = i * TAU / 10 + (i // 10) * 0.31, 0.0455
        c = (1.86 + q * math.cos(a), -0.05 + q * math.sin(a), z + 0.0135 + 0.0155 * (i // 10) + rng.uniform(-0.002, 0.002))
        b.box((c[0] - 0.007, c[1] - 0.012, c[2] - 0.0065), (c[0] + 0.007, c[1] + 0.012, c[2] + 0.0065), ("shop_paper", "shop_book_pink", "shop_paper_blue")[(i * 7 // 3) % 3], 0.0015, (rng.uniform(-28, 28), rng.uniform(-18, 18), math.degrees(a)))
    globe(p, b, 2.28, 0.04, z)
    b.done()


@piece("kit.shop.counter_stationery_panes", replaces="optional: the glass of counter_stationery, same pivot; needs a translucent material")
def _(p):
    b = Bulk(p)
    x1, yf, pw, z = 2.62, -0.270, 5.24 / 6, 0.9002
    for s in (-1, 1):
        b.box((1.026, s * 0.164 - 0.0015, z + 0.0165), (1.654, s * 0.164 + 0.0015, z + 0.130), "shop_glass", 0.0004)
        b.box((1.34 + s * 0.314 - 0.0015, -0.1615, z + 0.0165), (1.34 + s * 0.314 + 0.0015, 0.1615, z + 0.130), "shop_glass", 0.0004)
    b.box((1.026, -0.161, z + 0.1335), (1.654, 0.161, z + 0.1370), "shop_glass", 0.0004)
    for i in range(6):
        x = -x1 + i * pw
        b.box((x + 0.0155, yf + 0.010, 0.3665), (x + pw - 0.0155, yf + 0.014, 0.8515), "shop_glass", 0.0004)
    b.done()


def ledger(b, x, y, z):
    """The shop's account book, shut, with a pencil on it."""
    b.box((x - 0.115, y - 0.165, z), (x + 0.115, y + 0.165, z + 0.003), "shop_book_red", 0.001, (0, 0, 7), (x, y, z))
    b.box((x - 0.110, y - 0.160, z + 0.003), (x + 0.109, y + 0.160, z + 0.028), "shop_paper", 0.0015, (0, 0, 7), (x, y, z))
    b.box((x - 0.115, y - 0.165, z + 0.028), (x + 0.115, y + 0.165, z + 0.031), "shop_book_red", 0.001, (0, 0, 7), (x, y, z))
    b.box((x - 0.1165, y - 0.165, z), (x - 0.112, y + 0.165, z + 0.031), "shop_book_brown", 0.0015, (0, 0, 7), (x, y, z))
    b.box((x - 0.05, y + 0.04, z + 0.0308), (x + 0.06, y + 0.10, z + 0.0316), "shop_paper", 0.0003, (0, 0, 7), (x, y, z))
    b.rev((x - 0.06, y - 0.07, z + 0.0352), [(0, 0), (0.0038, 0.012), (0.0038, 0.15), (0.0034, 0.155), (0, 0.155)], "shop_plastic_yellow", 6, axis=(1, 0.45, 0))
