"""The tea shop: tiled counter, snack case, benches and low tables, the stove platform, washing, vessels and clay cups."""
import math

from mathutils import Vector

from kit_shop import TAU, Bulk, ball, cloth, cup_bhar, fill_shelf, jar, jar_glass, planks, pot, sack, tin, tumbler, wob
from kit_shop_c import steel_rack
from pwkit import piece


def tiles(b, x0, x1, z0, z1, y, cell, face=-1, accent=(), odd=0.0, mat="shop_tile"):
    """Glazed wall tiles set by hand on a grout bed whose outer face is the plane y; tiles stand 5 mm proud of it."""
    rng = b.p.rng
    nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell))
    w, h = (x1 - x0) / nx, (z1 - z0) / nz
    for j in range(nz):
        for i in range(nx):
            m = "shop_tile_accent" if j in accent else mat
            if odd and rng.random() < odd:
                m = "ceramic"
            d = rng.uniform(0.0044, 0.0056)
            lo, hi = sorted((y + 0.001 * -face, y + face * d))
            b.box((x0 + i * w + 0.0013, lo, z0 + j * h + 0.0013), (x0 + (i + 1) * w - 0.0013, hi, z0 + (j + 1) * h - 0.0013), m, 0.0014, (rng.uniform(-0.25, 0.25), 0, rng.uniform(-0.25, 0.25)))


@piece("kit.shop.tea_counter", replaces="tea shop service counter, both blocks")
def _(p):
    """550 x 60, top 90. Masonry with a glazed tile front, a dark stone top, open shelves on the keeper's side."""
    b, rng = Bulk(p), p.rng
    x1 = 2.75
    b.box((-x1 + 0.02, -0.250, 0.0), (x1 - 0.02, 0.265, 0.080), "shop_plaster_dust", 0.004, grain="x")
    b.box((-x1 + 0.006, -0.274, 0.080), (x1 - 0.006, -0.200, 0.850), "shop_grout", 0.002, grain="x")
    tiles(b, -x1 + 0.006, x1 - 0.006, 0.082, 0.848, -0.274, 0.153, accent=(4,), odd=0.02)
    for s in (-1, 1):
        a, c = sorted((s * (x1 - 0.008), s * (x1 - 0.09)))
        b.box((a, -0.1995, 0.080), (c, 0.278, 0.850), "plaster_pale", 0.005, grain="z")
    b.box((-x1 + 0.09, -0.1995, 0.080), (x1 - 0.09, 0.270, 0.112), "concrete", 0.004, grain="x")
    n = 5
    w = (2 * x1 - 0.18) / n
    for i in range(1, n):
        x = -x1 + 0.09 + i * w
        b.box((x - 0.035, -0.1995, 0.1125), (x + 0.035, 0.268, 0.850), "plaster_pale", 0.005, grain="z")
    b.at(0, 0, 0, 0, 0, 180)
    kinds = (("tin", "jar"), ("packet", "tin"), ("jar", "packet"), ("box", "tin"), ("tin", "packet"))
    for i in range(n):
        a, c = -x1 + 0.09 + i * w + 0.037, -x1 + 0.09 + (i + 1) * w - 0.037
        b.box((a, -0.255, 0.460), (c, 0.198, 0.484), "teak", 0.003, grain="x")
        if i == 1:  # clean glasses upside down on a cloth
            b.box((a + 0.05, -0.235, 0.4842), (c - 0.05, 0.10, 0.4865), "shop_cloth_red", 0.001)
            for q in range(10):
                for r in range(4):
                    tumbler(b, a + 0.10 + q * 0.082 + rng.uniform(-0.003, 0.003), -0.20 + r * 0.082, 0.4867, 0.033, 0.095, "shop_glass_pale", True, 14)
        else:
            fill_shelf(b, a + 0.02, c - 0.05, -0.245, 0.03, 0.485, 0.30, kinds[i])
        if i in (0, 3):
            sack(b, a + 0.34, 0.0, 0.113, 0.58, 0.38, 0.20, seed=i + 2.0, stripe="cloth_green")
            tin(b, c - 0.17, -0.12, 0.113, 0.095, 0.27, "steel_cream", n=28)
        else:
            fill_shelf(b, a + 0.03, c - 0.03, -0.24, 0.03, 0.1125, 0.31, ("carton", "tin"))
    b.at()
    # The top: three slabs of dark stone with a worn round nose, joined with a hairline of cement.
    cuts = (-x1, -0.95, 0.90, x1)
    for a, c in zip(cuts, cuts[1:]):
        b.box((a + 0.001, -0.300, 0.852), (c - 0.001, 0.300, 0.900), "shop_stone", 0.011, grain="x")
    b.done()


def singara(b, x, y, z, s, rz):
    """A plump three-cornered fried pastry with a pinched seam."""
    old = b.m
    b.at(x, y, z, 0, 0, rz)
    b.m = old @ b.m
    rings = []
    for t, k in ((0, 0.55), (0.05, 0.86), (0.18, 1.0), (0.40, 0.86), (0.65, 0.58), (0.86, 0.27), (0.97, 0.10), (1.0, 0.03)):
        ring = []
        for i in range(18):
            a = TAU * i / 18
            tri = 1 / max(math.cos(((a + math.pi / 3) % (TAU / 3)) - math.pi / 3), 0.6) * 0.62
            r = s * k * (0.62 * tri + 0.38 * 0.8) * (1 + 0.05 * wob(math.cos(a) + rz, math.sin(a), t, 3))
            ring.append((r * math.cos(a), r * math.sin(a), s * 1.15 * t))
        rings.append(ring)
    b.loft(rings, "shop_pastry")
    b.m = old


def biscuit(b, x, y, z, r, tilt=(0, 0), mat="shop_biscuit", lite=False):
    old = b.m
    b.at(x, y, z, tilt[0], tilt[1], 0)
    b.m = old @ b.m
    if lite:  # one of a stack: only its edge shows
        b.rev((0, 0, 0), [(0, 0), (r * 0.94, 0), (r, 0.0025), (r * 0.95, 0.0074), (0, 0.0076)], mat, 12)
        b.m = old
        return
    b.rev((0, 0, 0), [(0, 0), (r * 0.94, 0), (r, 0.002), (r * 0.97, 0.006), (r * 0.80, 0.0078), (r * 0.76, 0.0070), (0, 0.0076)], mat, 18)
    b.m = old


def bun(b, x, y, z, r, n=20):
    b.rev((x, y, z), [(0, 0), (r * 0.86, 0), (r, r * 0.22), (r * 0.98, r * 0.42), (r * 0.82, r * 0.68), (r * 0.5, r * 0.86), (0, r * 0.93)], "shop_bread", n)


def tray(b, x, y, z, w, d, mat="steel_bare", rim=0.012):
    b.box((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + 0.0016), mat, 0.0005)
    pts = [(x + sx * (w / 2 - 0.004), y + sy * (d / 2 - 0.004), z + rim) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    b.rod(pts, 0.0022, mat, 6, True)
    for s in (-1, 1):
        b.box((x - w / 2 + 0.002, y + s * (d / 2 - 0.0045) - 0.0008, z), (x + w / 2 - 0.002, y + s * (d / 2 - 0.0045) + 0.0008, z + rim), mat, 0.0003)
        b.box((x + s * (w / 2 - 0.0045) - 0.0008, y - d / 2 + 0.002, z), (x + s * (w / 2 - 0.0045) + 0.0008, y + d / 2 - 0.002, z + rim), mat, 0.0003)


@piece("kit.shop.snack_case_glass", replaces="tea shop counter GlassDusk block")
def _(p):
    """120 x 33 x 38, stands on the counter. Teak frame, a glass floor between two shelves; its panes are the separate piece
    snack_case_panes, so the food shows even without a translucent material."""
    b, rng = Bulk(p), p.rng
    w, d, h = 1.20, 0.33, 0.38
    b.box((-w / 2, -d / 2, 0.0), (w / 2, d / 2, 0.032), "teak", 0.005, grain="x")
    b.box((-w / 2, -d / 2, h - 0.024), (w / 2, d / 2, h), "teak", 0.006, grain="x")
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * (w / 2 - 0.011) - 0.010, sy * (d / 2 - 0.011) - 0.010, 0.032), (sx * (w / 2 - 0.011) + 0.010, sy * (d / 2 - 0.011) + 0.010, h - 0.024), "teak", 0.003, grain="z")
        b.box((sx * (w / 2 - 0.027) - 0.005, -d / 2 + 0.025, 0.192), (sx * (w / 2 - 0.027) + 0.005, d / 2 - 0.03, 0.202), "teak", 0.002)
    b.box((-0.007, -d / 2 + 0.006, 0.032), (0.007, -d / 2 + 0.018, h - 0.024), "teak", 0.002, grain="z")
    b.box((-w / 2 + 0.023, -d / 2 + 0.022, 0.2025), (w / 2 - 0.023, d / 2 - 0.03, 0.2065), "shop_glass_pale", 0.0008)
    for x, z, ww in ((-0.29, 0.0325, 0.50), (0.29, 0.0325, 0.50), (-0.29, 0.207, 0.50), (0.29, 0.207, 0.50)):
        b.box((x - ww / 2 + 0.01, -0.118, z + 0.0018), (x + ww / 2 - 0.01, 0.112, z + 0.0026), "shop_paper", 0.0002, (0, 0, 0.6))
        tray(b, x, -0.003, z, ww, 0.25)
    for i in range(6):  # singara, two deep, a few already sold
        for j in range(3):
            singara(b, -0.49 + i * 0.080 + rng.uniform(-0.006, 0.006), -0.080 + j * 0.076 + rng.uniform(-0.005, 0.005), 0.0355, 0.050, rng.uniform(0, 360))
    for i in range(3):
        singara(b, -0.45 + i * 0.085, -0.038 + rng.uniform(-0.02, 0.02), 0.080, 0.046, rng.uniform(0, 360))
    for i in range(5):
        for j in range(3):
            if (i, j) != (4, 0):
                bun(b, 0.095 + i * 0.094, -0.080 + j * 0.080, 0.0355, 0.041)
    for i in range(6):
        for j in range(3):
            n = rng.randint(3, 8)
            for k in range(n):
                biscuit(b, -0.495 + i * 0.081 + rng.uniform(-0.002, 0.002), -0.080 + j * 0.077 + rng.uniform(-0.002, 0.002), 0.2102 + k * 0.0080, 0.034)
    for i in range(5):  # sliced tea cake in papers
        for j in range(2):
            x, y = 0.098 + i * 0.094, -0.062 + j * 0.115
            b.box((x - 0.036, y - 0.044, 0.2102), (x + 0.036, y + 0.044, 0.2115), "shop_paper", 0.0003, (0, 0, rng.uniform(-6, 6)))
            for k in range(3):
                b.box((x - 0.030, y - 0.037 + k * 0.025, 0.2115), (x + 0.030, y - 0.015 + k * 0.025, 0.2560), "shop_bread", 0.006, (rng.uniform(-3, 3), 0, rng.uniform(-3, 3)))
    b.done()


@piece("kit.shop.snack_case_panes", replaces="optional: the glass of snack_case_glass, same pivot; needs a translucent material")
def _(p):
    b = Bulk(p)
    w, d, h = 1.20, 0.33, 0.38
    for sx in (-1, 1):
        b.box((sx * (w / 2 - 0.012) - 0.0015, -d / 2 + 0.021, 0.032), (sx * (w / 2 - 0.012) + 0.0015, d / 2 - 0.021, h - 0.024), "shop_glass", 0.0003)
        b.box((min(0, sx * (w / 2 - 0.021)) + 0.0072 * (sx > 0), -d / 2 + 0.010, 0.032), (max(0, sx * (w / 2 - 0.021)) - 0.0072 * (sx < 0), -d / 2 + 0.0130, h - 0.024), "shop_glass", 0.0003)
    b.box((-w / 2 + 0.021, d / 2 - 0.018, 0.033), (0.02, d / 2 - 0.0155, h - 0.025), "shop_glass", 0.0003)
    b.box((0.06, d / 2 - 0.012, 0.033), (w / 2 - 0.10, d / 2 - 0.0095, h - 0.025), "shop_glass", 0.0003)
    b.done()


@piece("kit.shop.wall_bench", replaces="tea shop bench and top board")
def _(p):
    """184 x 40, seat 50. Two thick boards on three framed legs with a long stretcher; one board has been replaced."""
    b = Bulk(p)
    planks(b, -0.92, 0.92, -0.20, 0.20, 0.462, 0.500, 2, "teak", gap=0.006, bev=0.008, mended=0, mend="wood_pale")
    for x in (-0.74, 0.0, 0.74):
        for s in (-1, 1):
            b.box((x - 0.026, s * 0.150 - 0.026, 0), (x + 0.026, s * 0.150 + 0.026, 0.400), "wood_dark", 0.005, grain="z", foot=(0, s * 0.012, 0.85))
        b.box((x - 0.028, -0.185, 0.399), (x + 0.028, 0.185, 0.4615), "wood_dark", 0.005, grain="y")
        b.box((x - 0.013, -0.140, 0.120), (x + 0.013, 0.140, 0.165), "wood_dark", 0.003, grain="y")
        for y in (-0.13, -0.05, 0.05, 0.13):
            b.rev((x, y, 0.4985), [(0, 0), (0.0055, 0), (0.005, 0.0018), (0, 0.0022)], "iron_dark", 10)
    b.box((-0.78, -0.014, 0.166), (0.78, 0.014, 0.206), "wood_dark", 0.004, grain="x")
    for s in (-1, 1):
        b.box((-0.90, s * 0.160 - 0.009, 0.420), (0.90, s * 0.160 + 0.009, 0.4612), "teak", 0.003, grain="x")
    b.done()


@piece("kit.shop.low_table", replaces="tea shop low table, both blocks")
def _(p):
    """140 x 60, top 58. Boarded top with a zinc edge strip, sturdy legs, a slatted shelf for newspapers."""
    b, rng = Bulk(p), p.rng
    planks(b, -0.688, 0.688, -0.288, 0.288, 0.548, 0.5785, 4, "teak", gap=0.0015, bev=0.003, mended=2, mend="wood_dark")
    for s in (-1, 1):
        b.box((-0.700, s * 0.294 - 0.0055, 0.543), (0.700, s * 0.294 + 0.0055, 0.5800), "teak", 0.004, grain="x")
        b.box((s * 0.694 - 0.0055, -0.288, 0.543), (s * 0.694 + 0.0055, 0.288, 0.5798), "teak", 0.004, grain="y")
        for sy in (-1, 1):
            b.box((s * 0.545 - 0.027, sy * 0.195 - 0.027, 0), (s * 0.545 + 0.027, sy * 0.195 + 0.027, 0.548), "wood_dark", 0.005, grain="z", foot=(s * 0.03, sy * 0.02, 0.82))
        b.box((-0.520, s * 0.200 - 0.011, 0.468), (0.520, s * 0.200 + 0.011, 0.5478), "wood_dark", 0.003, grain="x")
        b.box((s * 0.550 - 0.011, -0.170, 0.468), (s * 0.550 + 0.011, 0.170, 0.5478), "wood_dark", 0.003, grain="y")
        b.box((s * 0.562 - 0.011, -0.185, 0.170), (s * 0.562 + 0.011, 0.185, 0.205), "wood_dark", 0.003, grain="y")
    for i in range(5):
        b.box((-0.585, -0.172 + i * 0.072, 0.2055), (0.585, -0.116 + i * 0.072, 0.218), "teak", 0.003, grain="x")
    z = 0.2185
    for i in range(3):  # folded newspapers
        rz = rng.uniform(-8, 8)
        for k in range(4):
            b.box((0.10, -0.12, z), (0.42 - 0.004 * k, 0.11, z + 0.0032), "shop_paper", 0.0014, (0, 0, rz), (0.26, 0, z))
            z += 0.0033
    b.done()


@piece("kit.shop.stove_platform", replaces="tea shop stove platform, slab and both hob blocks")
def _(p):
    """184 x 80, slab 82, burners at 86. A lime-washed brick platform: a coal hearth with its fire door on the left, a gas ring
    on the right. The slab and the brick above the fire door are black from years of tea."""
    b, rng = Bulk(p), p.rng
    # Front wall with the arched fire opening and an ash slot, drawn as one outline each.
    cx, half, spring = -0.36, 0.155, 0.470
    arch = [(cx - half, 0.300)] + [(cx + half, 0.300)] + [(cx + half * math.cos(a), spring + half * 0.86 * math.sin(a)) for a in [math.pi * k / 14 for k in range(15)]]
    ash = [(cx - 0.12, 0.085), (cx + 0.12, 0.085), (cx + 0.12, 0.215), (cx - 0.12, 0.215)]
    p.extrude([(-0.90, 0.0), (0.90, 0.0), (0.90, 0.779), (-0.90, 0.779)], 0.075, "plaster_pale", plane="xz", at=-0.382, bevel=0.004, holes=[arch, ash])
    for s in (-1, 1):
        b.box((s * 0.8625 - 0.0375, -0.3065, 0.0), (s * 0.8625 + 0.0375, 0.380, 0.778), "plaster_pale", 0.004, grain="z")
    b.box((-0.8245, 0.300, 0.0), (0.8245, 0.379, 0.778), "plaster_pale", 0.003, grain="x")
    # Brick lining of the hearth, soot-black, and the ring of bricks round the mouth.
    for s in (-1, 1):
        b.box((cx + s * 0.205 - 0.045, -0.306, 0.0), (cx + s * 0.205 + 0.045, 0.10, 0.776), "shop_brick_soot", 0.004)
    b.box((cx - 0.159, 0.06, 0.0), (cx + 0.159, 0.10, 0.776), "shop_brick_soot", 0.003)
    b.box((cx - 0.159, -0.306, 0.235), (cx + 0.159, 0.0595, 0.262), "iron_dark", 0.003)
    for i in range(11):  # voussoirs
        a = math.pi * (i + 0.5) / 11
        rr = 0.192
        c = (cx + rr * math.cos(a), -0.3865, spring + rr * 0.90 * math.sin(a))
        b.box((c[0] - 0.021, -0.392, c[2] - 0.034), (c[0] + 0.021, -0.378, c[2] + 0.034), "brick", 0.004, (0, 90 - math.degrees(a), 0))
    for s in (-1, 1):
        for k in range(2):
            b.box((cx + s * 0.192 - 0.034, -0.392, 0.302 + k * 0.080), (cx + s * 0.192 + 0.034, -0.378, 0.378 + k * 0.080), "brick", 0.004)
    fire(b, cx, -0.12, 0.262, 0.145, 60, rng)
    for i in range(90):  # ash and cinders below
        b.box(*(lambda x, y, s: ((x - s, y - s, 0.006), (x + s, y + s, 0.006 + 2 * s)))(cx + rng.uniform(-0.12, 0.12), rng.uniform(-0.36, -0.10), rng.uniform(0.004, 0.012)), ("shop_plaster_dust", "shop_coal")[i % 4 == 0], 0.002, (rng.uniform(0, 80), rng.uniform(0, 80), 0))
    # The iron fire door stands open on its hinge.
    b.at(cx + 0.160, -0.384, 0.310, 0, 0, 24)
    b.box((0.0, -0.008, 0.0), (0.235, 0.0, 0.275), "iron_dark", 0.004)
    for z in (0.04, 0.215):
        b.box((-0.012, -0.0125, z), (0.17, -0.0075, z + 0.024), "iron_dark", 0.002)
    b.rod([(0.205, -0.008, 0.115), (0.205, -0.034, 0.118), (0.205, -0.034, 0.165), (0.205, -0.008, 0.168)], 0.0045, "steel_bare", 8)
    b.at()
    # The slab: three stones, the hearth stone blackest.
    p.extrude([(-0.920, -0.400), (0.055, -0.400), (0.055, 0.400), (-0.920, 0.400)], 0.040, "shop_soot_stone", plane="xy", at=0.780, bevel=0.006,
              holes=[[(cx + 0.140 * math.cos(TAU * k / 32), -0.005 + 0.140 * math.sin(TAU * k / 32)) for k in range(32)]])
    b.box((0.0565, -0.400, 0.780), (0.920, 0.400, 0.820), "shop_stone", 0.006, grain="x")
    # The coal mouth: a hand-smoothed clay collar with three lugs that carry the pot.
    b.rev((cx, -0.005, 0.8195), [(0.126, -0.10), (0.170, -0.0005), (0.172, 0.012), (0.160, 0.024), (0.142, 0.027), (0.128, 0.020), (0.120, 0.0), (0.112, -0.10), (0.126, -0.10)], "shop_clay_burnt", 40)
    for k in range(3):
        a = k * TAU / 3 + 0.52
        c = Vector((cx + 0.146 * math.cos(a), -0.005 + 0.146 * math.sin(a), 0.840))
        b.rev(c, [(0.026, -0.004), (0.025, 0.008), (0.018, 0.0175), (0.009, 0.0205), (0, 0.0208)], "shop_clay_burnt", 16)
    fire(b, cx, -0.005, 0.728, 0.105, 80, rng)
    b.rev((cx, -0.005, 0.700), [(0, 0), (0.111, 0), (0.111, 0.012), (0, 0.012)], "iron_dark", 28)
    # The gas ring: a pressed-steel body, brass burner, cast pan support, tap and hose.
    gx, gy = 0.42, -0.005
    b.box((gx - 0.27, gy - 0.165, 0.8265), (gx + 0.27, gy + 0.165, 0.8385), "steel_bare", 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.rev((gx + sx * 0.245, gy + sy * 0.140, 0.8202), [(0, 0), (0.012, 0), (0.011, 0.0068), (0, 0.0068)], "rubber", 14)
    b.box((gx - 0.27, gy - 0.180, 0.8225), (gx + 0.27, gy - 0.1655, 0.8440), "steel_bare", 0.004)
    b.rev((gx, gy, 0.8385), [(0, 0), (0.050, 0), (0.052, 0.003), (0.052, 0.009), (0.045, 0.013), (0.014, 0.0135), (0.012, 0.010), (0, 0.010)], "brass", 32)
    for k in range(24):
        a = TAU * k / 24
        b.rev((gx + 0.0520 * math.cos(a), gy + 0.0520 * math.sin(a), 0.8455), [(0.0024, 0), (0.0024, 0.0009), (0, 0.0009)], "shop_soot", 6, axis=(math.cos(a), math.sin(a), 0))
    b.ring((gx, gy, 0.8415), 0.105, 0.0045, "iron_dark", m=36)
    for k in range(6):
        a = TAU * k / 6 + 0.3
        b.strut((gx + 0.058 * math.cos(a), gy + 0.058 * math.sin(a), 0.8545), (gx + 0.142 * math.cos(a), gy + 0.142 * math.sin(a), 0.8545), 0.011, 0.006, "iron_dark", 0.0015, side=(-math.sin(a), math.cos(a), 0))
        b.box((gx + 0.105 * math.cos(a) - 0.004, gy + 0.105 * math.sin(a) - 0.004, 0.8385), (gx + 0.105 * math.cos(a) + 0.004, gy + 0.105 * math.sin(a) + 0.004, 0.8510), "iron_dark", 0.001)
    for x in (-0.13, 0.13):
        b.rev((gx + x, gy - 0.180, 0.8335), [(0.012, 0), (0.0165, 0.001), (0.0165, 0.010), (0.013, 0.013), (0, 0.013)], "plastic_black", 20, axis=(0, -1, 0))
        b.box((gx + x - 0.003, gy - 0.200, 0.8225), (gx + x + 0.003, gy - 0.191, 0.8445), "plastic_black", 0.0015)
    b.rod([(gx + 0.270, gy + 0.08, 0.832), (gx + 0.33, gy + 0.09, 0.831), (gx + 0.40, gy + 0.13, 0.830), (gx + 0.455, gy + 0.22, 0.830), (gx + 0.482, gy + 0.32, 0.829), (gx + 0.488, gy + 0.36, 0.822), (gx + 0.496, gy + 0.388, 0.78), (gx + 0.4965, gy + 0.390, 0.30)], 0.0075, "shop_plastic_orange", 10)
    # Tongs, an iron poker and a folded pot cloth between the fires.
    b.rod([(0.085, -0.31, 0.8245), (0.080, 0.0, 0.8245), (0.075, 0.23, 0.8245), (0.060, 0.255, 0.8245), (0.045, 0.235, 0.8245), (0.050, 0.215, 0.8245)], 0.0042, "iron_dark", 8)
    b.box((0.70, -0.345, 0.8202), (0.86, -0.215, 0.8285), "shop_cloth_red", 0.004, (0, 0, 8))
    b.box((0.705, -0.340, 0.8283), (0.855, -0.222, 0.8360), "shop_cloth_red", 0.004, (0, 0, 11))
    b.done()


def fire(b, x, y, z, r, n, rng):
    """Live coals: dark lumps over a glowing bed."""
    b.rev((x, y, z), [(0, 0), (r * 0.98, 0), (r, 0.012), (r * 0.6, 0.026), (0, 0.032)], "shop_ember", 24)
    for i in range(n):
        a, q = i * 2.4, r * 0.93 * math.sqrt((i + 0.5) / n)
        s = rng.uniform(0.013, 0.024)
        c = (x + q * math.cos(a), y + q * math.sin(a), z + 0.022 + 0.014 * (1 - q / r) + rng.uniform(0, 0.012))
        b.box((c[0] - s, c[1] - s * 0.8, c[2] - s * 0.7), (c[0] + s, c[1] + s * 0.8, c[2] + s * 0.7), "shop_coal" if i % 6 else "shop_ember", s * 0.4, (rng.uniform(-60, 60), rng.uniform(-60, 60), rng.uniform(0, 180)))


@piece("kit.shop.big_kettle", replaces="tea shop kettle, body and spout")
def _(p):
    """43 with the spout x 23 x 38. A beaten aluminium tea-shop kettle, sooty below, cane-wrapped handle; spout to +X."""
    b = Bulk(p)
    x, r = -0.055, 0.115
    b.rev((x, 0, 0), [(0, 0.004), (r * 0.80, 0.0), (r * 0.90, 0.004), (r * 0.975, 0.018), (r * 0.998, 0.036)], "shop_soot", 48)
    b.rev((x, 0, 0), [(r * 0.985, 0.035), (r, 0.0365), (r * 1.0, 0.085), (r * 0.985, 0.120), (r * 0.93, 0.155), (r * 0.82, 0.183), (r * 0.66, 0.202), (r * 0.60, 0.206), (r * 0.60, 0.214), (r * 0.52, 0.214), (r * 0.52, 0.19), (0, 0.18)], "shop_aluminium", 48)
    b.rev((x, 0, 0.2095), [(r * 0.50, 0.0), (r * 0.655, 0.005), (r * 0.66, 0.009), (r * 0.60, 0.012), (r * 0.42, 0.024), (r * 0.14, 0.030), (0.008, 0.032), (0.008, 0.040), (0.016, 0.046), (0.017, 0.054), (0.010, 0.060), (0, 0.061)], "shop_aluminium", 40)
    b.rod([(x + 0.085, 0, 0.066), (x + 0.120, 0, 0.082), (x + 0.150, 0, 0.108), (x + 0.176, 0, 0.142), (x + 0.200, 0, 0.176), (x + 0.224, 0, 0.202), (x + 0.236, 0, 0.206)], 0.027, "shop_aluminium", 20, r_end=0.0115)
    b.rod([(x + 0.232, 0, 0.2045), (x + 0.2445, 0, 0.2065)], 0.0098, "shop_soot", 14)
    pts = [(x - 0.086, 0, 0.176), (x - 0.104, 0, 0.205)] + [(x - 0.010 - 0.100 * math.cos(a), 0, 0.236 + 0.134 * math.sin(a)) for a in [math.pi * k / 16 for k in range(17)]] + [(x + 0.084, 0, 0.205), (x + 0.078, 0, 0.186)]
    b.rod(pts, 0.0058, "shop_aluminium", 12)
    grip = pts[7:14]
    b.rod(grip, 0.0115, "shop_mat", 14)
    for i in range(1, len(grip)):
        for t in (0.0, 0.25, 0.5, 0.75):
            q = Vector(grip[i - 1]).lerp(Vector(grip[i]), t)
            b.ring(q, 0.0118, 0.0016, "shop_mat", axis=Vector(grip[i]) - Vector(grip[i - 1]), n=5, m=14)
    for s, px, pz in ((-1, x - 0.090, 0.180), (1, x + 0.080, 0.190)):
        for y in (-0.012, 0.012):
            b.rev((px, y, pz), [(0.007, -0.004), (0.006, 0.004), (0, 0.006)], "shop_aluminium", 10, axis=(s * 0.75, 0, 0.66))
        b.box((px - 0.004, -0.022, pz - 0.012), (px + 0.004, 0.022, pz + 0.012), "shop_aluminium", 0.002, (0, s * 40, 0))
    b.done()


@piece("kit.shop.clay_cup_group", replaces="tea shop clay cups (PotTerracotta blocks)")
def _(p):
    """46 x 30 x 16. Twelve bhar cups on a steel tray: three poured, the rest upright or stacked mouth down."""
    b, rng = Bulk(p), p.rng
    tray(b, 0, 0, 0, 0.46, 0.30, "steel_bare", 0.018)
    z = 0.0018
    spots = [(-0.170, -0.085), (-0.085, -0.090), (0.000, -0.088), (-0.172, 0.004), (-0.088, -0.004), (0.004, 0.002), (0.100, -0.080), (0.182, -0.070)]
    for i, (x, y) in enumerate(spots):
        cup_bhar(b, x + rng.uniform(-0.003, 0.003), y + rng.uniform(-0.003, 0.003), z, rng.uniform(0.0365, 0.0395), rng.uniform(0.073, 0.080), tea=i in (6, 7, 2), n=26)
    for x, y in ((-0.150, 0.092), (-0.060, 0.090)):
        cup_bhar(b, x, y, z, 0.038, 0.077, True, n=26)
        cup_bhar(b, x + 0.002, y - 0.001, z + 0.0772, 0.0375, 0.076, True, n=26)
    b.done()


@piece("kit.shop.basin_counter", replaces="tea shop washing counter, slab, basin, tap and glass rack")
def _(p):
    """144 x 87 (standing on a side wall) x 88. A masonry washing place: a steel sink in a terrazzo slab, a brass tap, glasses
    draining on a rack, a checked curtain across the opening."""
    b, rng = Bulk(p), p.rng
    for x0, x1 in ((-0.70, -0.56), (0.56, 0.70)):
        b.box((x0, -0.400, 0.0), (x1, 0.420, 0.820), "plaster_pale", 0.005, grain="z")
    b.box((-0.559, 0.34, 0.0), (0.559, 0.419, 0.820), "plaster_pale", 0.003)
    b.box((-0.559, -0.36, 0.0), (0.559, 0.339, 0.075), "concrete", 0.006)
    b.box((-0.559, -0.395, 0.700), (0.559, -0.330, 0.8195), "plaster_pale", 0.004, grain="x")
    tiles(b, -0.70, -0.56, 0.0, 0.818, -0.400, 0.136, accent=(5,))
    tiles(b, 0.56, 0.70, 0.0, 0.818, -0.400, 0.136, accent=(5,))
    tiles(b, -0.556, 0.556, 0.702, 0.818, -0.395, 0.139, mat="shop_tile_accent")
    sx, y0, y1, r = 0.40, -0.315, 0.235, 0.06

    def ring(k, z, n=6):
        out = []
        for cx, cy, a0 in ((sx - k, y1 - k, 0), (-sx + k, y1 - k, 1), (-sx + k, y0 + k, 2), (sx - k, y0 + k, 3)):
            q = max(0.012, r - k * 0.3)
            for i in range(n + 1):
                a = (a0 + i / n) * math.pi / 2
                out.append((cx - q * (1 if a0 in (0, 3) else -1) + q * math.cos(a), cy - q * (1 if a0 in (0, 1) else -1) + q * math.sin(a), z))
        return out
    p.extrude([(-0.72, -0.435), (0.72, -0.435), (0.72, 0.435), (-0.72, 0.435)], 0.058, "floor_mosaic", plane="xy", at=0.822, bevel=0.007, holes=[[(q[0], q[1]) for q in ring(0.012, 0)]])
    b.loft([ring(-0.012, 0.8803), ring(-0.012, 0.8835), ring(0.004, 0.8845), ring(0.016, 0.8790), ring(0.024, 0.855), ring(0.034, 0.700), ring(0.055, 0.684), ring(0.12, 0.680)] +
           [ring(0.12, 0.6785), ring(0.054, 0.6825), ring(0.0325, 0.699), ring(0.0225, 0.855), ring(0.013, 0.8780)], "steel_bare")
    b.rev((0.0, -0.04, 0.6795), [(0.034, 0), (0.034, 0.002), (0.026, 0.003), (0.024, 0.001), (0, 0.001)], "shop_tin_worn", 28)
    b.rev((0.0, -0.04, 0.30), [(0, 0), (0.020, 0), (0.020, 0.378), (0, 0.378)], "plastic_white", 16)
    b.rod([(0.0, -0.04, 0.34), (0.0, 0.03, 0.27), (0.02, 0.12, 0.29), (0.04, 0.30, 0.31), (0.04, 0.345, 0.31)], 0.019, "plastic_white", 14)
    # The tap rises from the slab behind the sink.
    ty = 0.325
    b.rev((0, ty, 0.879), [(0, 0), (0.024, 0), (0.024, 0.006), (0.013, 0.012), (0.0115, 0.10), (0.017, 0.108), (0.017, 0.150), (0.011, 0.158), (0.008, 0.180), (0, 0.181)], "brass", 24)
    b.rod([(0, ty, 1.008), (0, ty - 0.05, 1.020), (0, ty - 0.105, 1.022), (0, ty - 0.135, 1.008), (0, ty - 0.145, 0.985), (0, ty - 0.146, 0.968)], 0.0105, "brass", 14)
    b.rev((0, ty - 0.146, 0.955), [(0.0095, 0), (0.014, 0.001), (0.014, 0.018), (0.010, 0.020)], "brass", 18)
    b.box((-0.034, ty - 0.006, 1.056), (0.034, ty + 0.006, 1.067), "brass", 0.0045)
    # Draining rack to the right of the sink; three glasses in, one gap.
    b.box((0.445, -0.36, 0.8803), (0.690, 0.30, 0.8840), "steel_bare", 0.0015)
    for y in (-0.33, 0.27):
        b.rod([(0.460, y, 0.888), (0.460, y, 0.975), (0.675, y, 0.975), (0.675, y, 0.888)], 0.0032, "steel_bare", 8)
    for x in (0.460, 0.675):
        for z in (0.888, 0.972):
            b.rod([(x, -0.33, z), (x, 0.27, z)], 0.0028, "steel_bare", 8)
    for i in range(13):
        y = -0.31 + i * 0.047
        b.rod([(0.460, y, 0.9715), (0.460, y, 0.888), (0.675, y, 0.888), (0.675, y, 0.9715)], 0.0020, "steel_bare", 6)
    for i in range(7):
        for k in range(2):
            if (i, k) not in ((2, 1), (6, 0)):
                tumbler(b, 0.515 + k * 0.105, -0.285 + i * 0.088, 0.8905, 0.034, 0.105, "shop_glass_pale" if (i + k) % 3 else "steel_bare", True, 18)
    # On the left: soap, a coir scrubber, two steel mugs.
    b.box((-0.64, -0.33, 0.8803), (-0.52, -0.25, 0.8850), "steel_bare", 0.002)
    b.box((-0.625, -0.318, 0.8848), (-0.548, -0.268, 0.9060), "shop_plastic_yellow", 0.008)
    b.box((-0.66, -0.20, 0.8803), (-0.55, -0.11, 0.915), "shop_jute", 0.014, (0, 0, 20))
    for y in (0.06, 0.20):
        tumbler(b, -0.58, y, 0.8803, 0.046, 0.105)
        b.rod([(-0.625, y, 0.965), (-0.655, y, 0.960), (-0.660, y, 0.930), (-0.628, y, 0.905)], 0.0036, "steel_bare", 8)
    b.rev((-0.555, -0.318, 0.690), [(0, 0), (0.0035, 0), (0.0035, 1.11), (0, 1.11)], "steel_bare", 8, axis=(1, 0, 0))
    b.done()

    def curtain(u, v):
        a = u * 17 * TAU
        amp = 0.016 * (1 - 0.6 * v) * (0.8 + 0.5 * wob(u * 6, 0, f=1.5))
        return (-0.545 + 1.09 * u + 0.004 * math.cos(a), -0.318 - amp * math.sin(a), 0.10 + 0.006 * math.sin(a * 0.5) + 0.598 * v)
    cloth(p, curtain, 204, 44, (1.5, 0.6), ("shop_cloth_cream", "cloth_blue", "shop_cloth_sky"), lambda i, j: (1 if i % 8 < 2 and j % 8 < 2 else 2 if i % 8 < 2 or j % 8 < 2 else 0), 0.0018)


@piece("kit.shop.rack_vessels", replaces="tea shop steel rack")
def _(p):
    """230 x 38 x 180, filled. Slotted-angle rack: big pots below, kettles and pans, glasses in rows, tea and sugar tins."""
    b, rng = Bulk(p), p.rng
    lv = (0.10, 0.47, 0.91, 1.35)
    xs = steel_rack(b, 2.30, 0.38, 1.80, 2, lv)
    for x, r, h, m in ((-0.92, 0.155, 0.24, "shop_aluminium"), (-0.56, 0.165, 0.27, "shop_tin_worn"), (-0.19, 0.145, 0.21, "shop_aluminium")):
        pot(b, x, 0, lv[0], r, h, m)
    sack(b, 0.36, 0.0, lv[0], 0.60, 0.35, 0.22, seed=3.0, stripe="shop_cloth_red")
    pot(b, 0.88, 0, lv[0], 0.150, 0.25, "shop_copper")
    z = lv[1]
    pot(b, -0.95, 0, z, 0.130, 0.15, lid=False); pot(b, -0.95, 0, z + 0.045, 0.112, 0.14, lid=False); pot(b, -0.95, 0, z + 0.090, 0.095, 0.13, "shop_aluminium")
    frying(b, -0.58, -0.02, z)
    for i in range(6):  # steel plates on edge in a wire stand
        b.rev((-0.29 + i * 0.026, 0.0, z + 0.150), [(0, 0), (0.105, 0.0), (0.138, 0.008), (0.146, 0.010), (0.146, 0.012), (0.136, 0.011), (0.104, 0.0025), (0, 0.0025)], "steel_bare", 36, axis=(1, 0, 0.10))
    b.rod([(-0.32, -0.08, z + 0.006), (-0.10, -0.08, z + 0.006), (-0.10, 0.08, z + 0.006), (-0.32, 0.08, z + 0.006)], 0.003, "iron_dark", 6, True)
    for i in range(7):
        for k in range(3):
            if (i, k) != (4, 0):
                tumbler(b, 0.10 + i * 0.078, -0.120 + k * 0.080, z, 0.034, 0.095, "shop_glass_pale", True, 14)
    for q in range(2):
        for i in range(4):
            tumbler(b, 0.72 + i * 0.105, -0.05 + q * 0.11, z, 0.045, 0.125, "steel_bare", True, 20)
            tumbler(b, 0.72 + i * 0.105, -0.05 + q * 0.11, z + 0.040, 0.044, 0.125, "steel_bare", True, 20) if i < 3 else None
    z = lv[2]
    for i in range(5):
        m = ("steel_yellow", "shop_tin_red", "steel_yellow", "steel_cream", "shop_tin_blue")[i]
        tin(b, -1.03 + i * 0.205, -0.02, z, 0.085, 0.27 - 0.03 * (i % 2), m, n=28)
    for i, (m, l) in enumerate((("shop_gram", 0.8), ("shop_biscuit", 0.55), ("shop_rice", 0.9), ("shop_soot", 0.7), ("shop_rice", 0.35))):
        jar(b, 0.12 + i * 0.135, -0.05, z, 0.060, 0.215, m, ("shop_tin_red", "steel_bare")[i % 2], l)
    kettle_small(b, 0.95, 0.0, z)
    z = lv[3]
    pot(b, -0.90, 0, z, 0.160, 0.20); pot(b, -0.52, 0, z, 0.135, 0.17, "shop_tin_worn")
    b.box((-0.32, -0.15, z), (-0.04, 0.13, z + 0.15), "shop_kraft", 0.003, (0, 0, 3))
    b.box((-0.28, -0.1525, z + 0.04), (-0.10, -0.1445, z + 0.10), "shop_paper", 0.0005, (0, 0, 3), (-0.18, -0.01, z))
    for i in range(3):  # stacks of clay cups, mouth down
        for k in range(3):
            cup_bhar(b, 0.12 + i * 0.09, -0.06, z + 0.0775 * k, 0.038, 0.077, True, n=18)
            cup_bhar(b, 0.12 + i * 0.09, 0.03, z + 0.0775 * k, 0.038, 0.077, True, n=14)
    fill_shelf(b, 0.44, 1.08, -0.17, 0.12, z, 0.33, ("packet", "tin"))
    # Ladles, a strainer and a cloth hung from the front lip of the third shelf.
    for i, x in enumerate((-0.385, 0.0, 0.650)):
        b.rod([(x, -0.186, lv[2] - 0.012), (x, -0.192, lv[2] - 0.040), (x, -0.176, lv[2] - 0.045), (x, -0.166, lv[2] - 0.20 - 0.02 * i)], 0.0032, "steel_bare", 8) if i != 1 else None
        if i != 1:
            b.rev((x, -0.160, lv[2] - 0.22 - 0.02 * i), [(0, -0.018), (0.018, -0.013), (0.030, 0.003), (0.033, 0.016), (0.0315, 0.016), (0.017, -0.011), (0, -0.016)], "steel_bare", 20)
    b.done()


def frying(b, x, y, z):
    """A korai with ring handles, a slotted spoon resting in it."""
    b.rev((x, y, z), [(0, 0), (0.07, 0.004), (0.125, 0.035), (0.158, 0.090), (0.164, 0.092), (0.164, 0.096), (0.153, 0.094), (0.120, 0.041), (0.068, 0.010), (0, 0.007)], "iron_dark", 40)
    for s in (-1, 1):
        b.rod([(x + s * 0.155, y - 0.035, z + 0.082), (x + s * 0.185, y - 0.03, z + 0.098), (x + s * 0.185, y + 0.03, z + 0.098), (x + s * 0.155, y + 0.035, z + 0.082)], 0.0048, "iron_dark", 8)
    b.rod([(x + 0.03, y - 0.02, z + 0.045), (x - 0.06, y + 0.04, z + 0.125), (x - 0.13, y + 0.085, z + 0.19)], 0.0038, "steel_bare", 8)


def kettle_small(b, x, y, z):
    r = 0.095
    b.rev((x, y, z), [(0, 0.0), (r * 0.85, 0), (r * 0.98, 0.012), (r, 0.05), (r * 0.94, 0.10), (r * 0.72, 0.138), (r * 0.60, 0.144), (r * 0.60, 0.150), (r * 0.42, 0.160), (0.010, 0.166), (0.014, 0.182), (0, 0.186)], "shop_enamel_blue", 36)
    b.rod([(x - r * 0.8, y, z + 0.05), (x - r * 1.25, y, z + 0.085), (x - r * 1.55, y, z + 0.13)], 0.019, "shop_enamel_blue", 16, r_end=0.009)
    b.rod([(x + 0.075 * math.cos(math.pi * k / 12), y, z + 0.135 + 0.105 * math.sin(math.pi * k / 12)) for k in range(13)], 0.0045, "shop_enamel_blue", 10)


@piece("kit.shop.bread_and_biscuit_jars", replaces="tea shop counter jars (three Goods blocks)")
def _(p):
    """60 x 16 x 22. Three glass jars for the counter: round biscuits on edge, twice-baked toast, small buns."""
    b, rng = Bulk(p), p.rng
    for i, (x, h, lid) in enumerate(((-0.22, 0.22, "shop_tin_red"), (0.0, 0.22, "steel_bare"), (0.22, 0.18, "shop_tin_red"))):
        jar(b, x, 0, 0, 0.080, h, None, lid, n=40)
        # Without the panes the goods stand round a pale glass core, which reads as a full jar seen through its wall.
        b.rev((x, 0, 0), [(0, 0.0045), (0.054, 0.0045), (0.054, h * 0.802), (0, h * 0.802)], "shop_glass_pale", 32)
        if i == 0:  # seven stacks of round biscuits, nearly full
            for k in range(7):
                a = TAU * k / 7 + 0.2
                for j in range(rng.randint(17, 20)):
                    biscuit(b, x + 0.0480 * math.cos(a) + rng.uniform(-0.0012, 0.0012), 0.0480 * math.sin(a) + rng.uniform(-0.0012, 0.0012), 0.0050 + j * 0.0081, 0.0262, (rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)), lite=True)
        elif i == 1:  # slices of toast stood against the glass, two tiers
            for k in range(26):
                a = TAU * k / 13 + 0.24 * (k // 13)
                b.at(x, 0, 0.046 + 0.079 * (k // 13), 0, 0, math.degrees(a))
                b.box((0.030, -0.0072, -0.038), (0.0755, 0.0072, 0.038), ("shop_bread", "shop_biscuit", "shop_biscuit")[k % 3], 0.004, (rng.uniform(-7, 7), rng.uniform(-3, 3), 0))
            b.at()
        else:  # small round buns
            for k in range(30):
                a, lay = TAU * (k % 6) / 6 + (k // 6) * 0.52, k // 6
                bun(b, x + 0.0490 * math.cos(a), 0.0490 * math.sin(a), 0.005 + lay * 0.0265, 0.0265, 14)
    b.done()


@piece("kit.shop.bread_and_biscuit_jars_panes", replaces="optional: the glass walls of the three jars, same pivot; needs a translucent material")
def _(p):
    b = Bulk(p)
    for x, h in ((-0.22, 0.22), (0.0, 0.22), (0.22, 0.18)):
        jar_glass(b, x, 0, 0, 0.080, h)
    b.done()
