"""Kitchen, washroom and electrical fixtures of the opening home. Loaded by kit_home.

Fixtures with a set height (basin, shower) keep their pivot at floor level on the wall plane, so they drop in without an
offset. The ceiling fan is one whole piece and also two, body and blades, that share the pivot at the ceiling point."""
import math

from mathutils import Vector

from kit_home import drawer_front, knob, panel_leaf
from kit_home_lib import bend, cloth, ease, grommet_screw, lerp, loft, member, piece, ring, rounded, rrect, spin, sweep, wob

CHROME = "home_chrome"


def pipe(p, points, r, mat=CHROME, bend_r=0.03, sides=16, up=(0.31, 0.17, 0.9)):
    """A bent round pipe with smooth elbows."""
    return sweep(p, bend(points, bend_r, 8), ring(r, sides), mat, up=up, smooth=70)


def facing(p, ob, at):
    """Moves a piece lathed about +Z (its top toward the viewer) so that it faces -Y at the given point."""
    spin(p, ob, (0, 0, 0), "X", 90)
    p.move(ob, at)
    return ob


def tiles(p, x0, x1, z0, z1, nx, nz, y, mat="home_tile", gap=0.0028, axis="x"):
    """Glazed tiles standing 5 mm proud of their grout. axis 'y' lays them on an end wall whose plane is x = y."""
    for i in range(nx):
        for j in range(nz):
            a, b = lerp(x0, x1, i / nx) + gap / 2, lerp(x0, x1, (i + 1) / nx) - gap / 2
            c, d = lerp(z0, z1, j / nz) + gap / 2, lerp(z0, z1, (j + 1) / nz) - gap / 2
            e = p.rng.uniform(0, 0.0007)
            if axis == "x":
                p.box((a, y - 0.0055 - e, c), (b, y + 0.002, d), mat, bevel=0.0012, segments=2)
            else:
                s = 1 if y > 0 else -1
                q = sorted((y - s * 0.002, y + s * (0.0045 + e)))
                p.box((q[0], a, c), (q[1], b, d), mat, bevel=0.0012, segments=2)


# ------------------------------------------------------------ utility corner
@piece("kit.home.washing_machine", pivot="floor centre", contact="top 85")
def _(p):
    """A front-loading washing machine, 60 wide and 52 deep against its wall."""
    m = "home_enamel"
    p.box((-0.298, -0.244, 0.020), (0.298, 0.258, 0.818), m, bevel=0.012, segments=4)
    p.box((-0.300, -0.256, 0.822), (0.300, 0.260, 0.850), m, bevel=0.010, segments=4)
    p.box((-0.292, -0.240, 0.815), (0.292, 0.254, 0.825), "plastic_black", bevel=0.0)
    p.box((-0.296, -0.257, 0.700), (0.296, -0.238, 0.816), m, bevel=0.007, segments=4)
    p.box((-0.296, -0.252, 0.022), (0.296, -0.238, 0.112), m, bevel=0.006, segments=3)
    p.box((-0.296, -0.2515, 0.117), (0.296, -0.238, 0.695), m, bevel=0.007, segments=4)
    for x in (-0.25, 0.25):
        for y in (-0.20, 0.21):
            p.lathe([(0, 0), (0.022, 0), (0.022, 0.012), (0.010, 0.014), (0.010, 0.026), (0, 0.026)], "rubber", sides=16, origin=(x, y, 0))
    # Door: outer ring, gasket and a deep glass bowl.
    c = (0.0, -0.2510, 0.410)
    facing(p, p.lathe([(0.112, 0.004), (0.118, 0.018), (0.140, 0.026), (0.166, 0.021), (0.176, 0.010), (0.178, 0.0), (0.100, -0.002), (0.112, 0.004)], "plastic_white", sides=72), c)
    facing(p, p.lathe([(0.176, 0.0005), (0.1815, 0.0005), (0.1815, 0.003), (0.176, 0.003), (0.176, 0.0005)], "plastic_black", sides=72), c)
    facing(p, p.lathe([(0, 0.010), (0.05, 0.0105), (0.088, 0.013), (0.106, 0.018), (0.119, 0.0195), (0.119, 0.002), (0, 0.002)], "home_glass_dark", sides=64), c)
    facing(p, p.lathe([(0.1105, 0.0180), (0.1175, 0.0225), (0.1235, 0.0225), (0.1235, 0.018), (0.1105, 0.0180)], CHROME, sides=72), c)
    rounded(p, (0.011, 0.007, 0.034), 0.0065, CHROME, at=(0.1515, -0.2790, 0.410), step=0.010)
    # Controls: detergent drawer, programme dial, display and four keys.
    p.box((-0.278, -0.2615, 0.716), (-0.110, -0.250, 0.800), m, bevel=0.005, segments=3)
    rounded(p, (0.055, 0.0045, 0.0075), 0.0043, "plastic_black", at=(-0.194, -0.2600, 0.728), step=0.012)
    facing(p, p.lathe([(0.0, 0.021), (0.022, 0.021), (0.0245, 0.018), (0.0255, 0.003), (0.031, 0.002), (0.031, 0.0), (0, 0.0)], CHROME, sides=40), (0.010, -0.2565, 0.758))
    p.box((0.0088, -0.2790, 0.765), (0.0112, -0.2765, 0.7785), "plastic_black", bevel=0.0004)
    for k in range(12):
        a = math.radians(k * 30)
        x, z = 0.010 + 0.037 * math.sin(a), 0.758 + 0.037 * math.cos(a)
        p.box((x - 0.001, -0.2580, z - 0.001), (x + 0.001, -0.2560, z + 0.001), "plastic_black", bevel=0.0)
    p.box((0.085, -0.2590, 0.742), (0.185, -0.2550, 0.782), "home_glass_dark", bevel=0.0015)
    for i in range(4):
        rounded(p, (0.0095, 0.0025, 0.0055), 0.0024, "plastic_white", at=(0.204 + 0.021 * i, -0.2575, 0.762), step=0.006)
    facing(p, p.lathe([(0, 0.004), (0.028, 0.004), (0.031, 0.001), (0.031, 0), (0, 0)], m, sides=32), (0.225, -0.2518, 0.066))
    p.box((0.207, -0.2580, 0.0645), (0.243, -0.2550, 0.0675), "plastic_black", bevel=0.0006)
    pipe(p, [(-0.20, 0.245, 0.70), (-0.20, 0.262, 0.70), (-0.205, 0.264, 0.40), (-0.19, 0.262, 0.05)], 0.010, "plastic_black", bend_r=0.01, up=(1, 0, 0))


def dabba(p, x, y, z, r, h, mat="steel_bare"):
    """A straight-sided steel container with a fitted lid: the storage jar of every Bengali kitchen."""
    p.lathe([(0, 0), (r - 0.003, 0), (r, 0.003), (r, h * 0.80), (r - 0.002, h * 0.80)], mat, sides=48, origin=(x, y, z))
    p.lathe([(r - 0.002, h * 0.76), (r + 0.0018, h * 0.76), (r + 0.0018, h * 0.96), (r - 0.002, h * 0.985), (r * 0.80, h * 0.99), (r * 0.78, h), (0, h * 1.004)], mat, sides=48, origin=(x, y, z))
    p.lathe([(r - 0.0005, h * 0.29), (r + 0.0016, h * 0.31), (r - 0.0005, h * 0.33)], mat, sides=48, origin=(x, y, z))


@piece("kit.home.water_pot_stand", pivot="floor centre", contact="slab 85, pot rim 113")
def _(p):
    """A whitewashed masonry stand with a red oxide slab and a shelf; on it a clay water pot on a straw ring, its steel lid and a tumbler."""
    from kit_home_c import tumbler
    c = "trim_light"
    for x in (-0.262, 0.182):
        p.box((x, -0.196, 0.0), (x + 0.080, 0.200, 0.782), c, bevel=0.007, segments=3, grain="z")
    p.box((-0.250, 0.172, 0.0), (0.250, 0.198, 0.782), c, bevel=0.004, grain="z")
    p.box((-0.190, -0.170, 0.330), (0.190, 0.180, 0.372), c, bevel=0.006, segments=3, grain="x")
    p.box((-0.275, -0.210, 0.780), (0.275, 0.210, 0.850), "floor_oxide", bevel=0.010, segments=4, grain="x")
    # Straw ring: three strands twisted round each other.
    for k in range(3):
        pts = []
        for i in range(120):
            a = 2 * math.pi * i / 120
            q = a * 13 + k * 2 * math.pi / 3
            rr = 0.078 + 0.0085 * math.cos(q)
            pts.append((rr * math.cos(a), rr * math.sin(a), 0.868 + 0.0085 * math.sin(q)))
        p.tube(pts, 0.0095, "home_cane", closed=True, sides=8)
    prof = [(0, 0.868), (0.045, 0.8685), (0.085, 0.880), (0.120, 0.906), (0.142, 0.942), (0.149, 0.978), (0.144, 1.012), (0.126, 1.042), (0.098, 1.064), (0.074, 1.076), (0.0665, 1.086),
            (0.0655, 1.100), (0.072, 1.116), (0.083, 1.126), (0.086, 1.131), (0.083, 1.135), (0.075, 1.130), (0.064, 1.115), (0.057, 1.098), (0.060, 1.080), (0.09, 1.050), (0.11, 0.99), (0, 0.90)]
    pot = p.lathe(prof, "terracotta", sides=72, smooth=45)
    for v in pot.data.vertices:  # thrown by hand: a slightly uneven belly
        if v.co.z < 1.08:
            k = 1 + 0.010 * wob(v.co.x, v.co.y, v.co.z, f=7)
            v.co.x, v.co.y = v.co.x * k, v.co.y * k
    for z, r in ((1.034, 0.1330), (1.026, 0.1385), (0.930, 0.1375)):
        p.lathe([(r - 0.004, z - 0.0030), (r + 0.0012, z - 0.0012), (r + 0.0012, z + 0.0012), (r - 0.004, z + 0.0030), (r - 0.004, z - 0.0030)], "terracotta", sides=72)
    p.lathe([(0, 1.1340), (0.060, 1.1345), (0.088, 1.1390), (0.0895, 1.1405), (0.087, 1.1412), (0.060, 1.1375), (0.020, 1.1390), (0, 1.1395)], "steel_bare", sides=56)
    p.lathe([(0, 0), (0.005, 0), (0.0045, 0.006), (0.009, 0.010), (0.009, 0.013), (0, 0.015)], "steel_bare", sides=20, origin=(0, 0, 1.1385))
    tumbler(p, (0.208, -0.105, 0.850))
    dabba(p, -0.060, 0.010, 0.372, 0.080, 0.150)


# ------------------------------------------------------------ kitchen
def gas_stove(p, cx, cy, z):
    """A two-burner steel hob, 80 x 40; the pan rests are 8.5 above the counter."""
    steel, iron = "steel_bare", "iron_dark"
    for x in (-0.36, 0.36):
        for y in (-0.16, 0.16):
            p.cylinder((cx + x, cy + y, z), (cx + x, cy + y, z + 0.016), 0.014, "rubber", sides=16)
    body = [(-0.200, 0.014), (-0.196, 0.036), (-0.180, 0.056), (-0.168, 0.059), (0.196, 0.059), (0.200, 0.055), (0.200, 0.014)]
    p.extrude([(cy + a, z + b) for a, b in body], 0.800, steel, plane="yz", at=cx - 0.400, bevel=0.003)
    for s in (-1, 1):
        x = cx + s * 0.200
        o = Vector((x, cy + 0.012, z))
        p.lathe([(0, 0.0585), (0.098, 0.0585), (0.106, 0.0625), (0.109, 0.0625), (0.110, 0.0595), (0.0, 0.0570)], CHROME, sides=56, origin=o)
        p.lathe([(0, 0.058), (0.046, 0.058), (0.044, 0.066), (0.034, 0.068), (0, 0.068)], iron, sides=40, origin=o)
        p.lathe([(0, 0.066), (0.038, 0.066), (0.040, 0.069), (0.038, 0.0745), (0.030, 0.0770), (0.013, 0.0755), (0.012, 0.071), (0, 0.071)], "brass", sides=48, origin=o)
        for k in range(24):
            a = math.radians(15 * k)
            q = o + Vector((0.0395 * math.cos(a), 0.0395 * math.sin(a), 0.0712))
            p.box(q - Vector((0.001, 0.0022, 0.0022)), q + Vector((0.001, 0.0022, 0.0022)), iron, bevel=0.0, rot=(0, 0, 15 * k))
        p.lathe([(0.099, 0.0620), (0.104, 0.0620), (0.104, 0.0675), (0.099, 0.0675), (0.099, 0.0620)], iron, sides=48, origin=o)
        for k in range(5):
            a = math.radians(72 * k + 90)
            d, up = Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, 1))
            sweep(p, bend([o + d * 0.1015 + up * 0.064, o + d * 0.0985 + up * 0.0815, o + d * 0.050 + up * 0.0815, o + d * 0.047 + up * 0.0755], 0.008, 4),
                  rrect(0.0055, 0.007, 0.0015, 2), iron, up=(-d.y, d.x, 0))
        turn = [p.lathe([(0.0, 0.026), (0.012, 0.026), (0.0165, 0.022), (0.0185, 0.004), (0.023, 0.003), (0.023, 0.0), (0, 0)], "plastic_black", sides=32),
                p.box((-0.0035, -0.0175, 0.020), (0.0035, 0.0175, 0.034), "plastic_black", bevel=0.002)]
        spin(p, turn, (0, 0, 0), "X", 97)
        p.move(turn, (x, cy - 0.1985, z + 0.032))
    pipe(p, [(cx + 0.33, cy + 0.195, z + 0.034), (cx + 0.33, cy + 0.232, z + 0.034), (cx + 0.335, cy + 0.240, z - 0.02), (cx + 0.330, cy + 0.236, z - 0.30), (cx + 0.24, cy + 0.10, z - 0.36)], 0.0065, "home_plastic_red", bend_r=0.022)


def sink_bowl(p, cx, cy, z, w=0.60, d=0.40):
    """A pressed steel drop-in sink with a rolled rim, dished floor and strainer."""
    def r(a, b, rad, h):
        return [(x, y, z + h) for x, y in rrect(a, b, rad, 6, cx, cy)]
    loft(p, [r(0.44, 0.24, 0.05, -0.186), r(0.512, 0.312, 0.062, -0.166), r(0.546, 0.346, 0.052, -0.020), r(0.556, 0.356, 0.05, 0.0006), r(w, d, 0.036, 0.0006), r(w, d, 0.036, 0.0024),
             r(w - 0.008, d - 0.008, 0.034, 0.0042), r(0.560, 0.360, 0.050, 0.0036), r(0.544, 0.344, 0.050, -0.006), r(0.508, 0.308, 0.060, -0.158), r(0.474, 0.274, 0.055, -0.174),
             r(0.10, 0.10, 0.049, -0.180)], "steel_bare", smooth=60)
    p.lathe([(0.0, -0.0015), (0.034, -0.0015), (0.040, 0.0015), (0.043, 0.0015), (0.044, -0.001), (0.03, -0.006), (0.0, -0.006)], CHROME, sides=36, origin=(cx, cy, z - 0.1778))
    for k in range(8):
        x, y = cx + 0.020 * math.cos(math.pi / 4 * k), cy + 0.020 * math.sin(math.pi / 4 * k)
        p.cylinder((x, y, z - 0.1805), (x, y, z - 0.1789), 0.0042, "plastic_black", sides=10, bevel=0.0)


def swan_tap(p, x, y, z, height=0.25, reach=0.17):
    p.lathe([(0, 0), (0.028, 0), (0.028, 0.004), (0.021, 0.012), (0.018, 0.045), (0.020, 0.052), (0.016, 0.060), (0, 0.060)], CHROME, sides=32, origin=(x, y, z))
    n, r, top = 16, reach / 2, z + height - reach / 2 - 0.011
    pts = [(x, y, z + 0.05), (x, y, top - 0.01)] + [(x, y - r + r * math.cos(math.pi * i / n), top + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(x, y - reach, top - 0.034)]
    sweep(p, pts, ring(0.011, 18), CHROME, up=(1, 0, 0), smooth=70)
    p.lathe([(0, 0), (0.0125, 0), (0.0135, 0.004), (0.0135, 0.020), (0.0115, 0.022), (0, 0.022)], CHROME, sides=24, origin=(x, y - reach, top - 0.044))
    member(p, (x + 0.012, y, z + 0.034), (x + 0.040, y, z + 0.040), (0.010, 0.010), (0.013, 0.013), CHROME, bevel=0.004, segments=3)
    rounded(p, (0.005, 0.034, 0.0045), 0.0044, CHROME, at=(x + 0.041, y - 0.020, z + 0.048), step=0.01, rot=(-10, 0, 0))


@piece("kit.home.kitchen_counter", pivot="floor centre", contact="stone top 90, pan rests 98", note="stove on the right (+X), sink on the left, seen from the front")
def _(p):
    top, wood = "home_stone_black", "wood_pale"
    sink, hob, cy = -0.675, 0.675, 0.025
    ends = [(-1.640, -1.520), (-1.145, -1.045), (-0.305, -0.205), (0.205, 0.305), (1.045, 1.145), (1.520, 1.640)]
    # Masonry piers and back, the floor of each cupboard bay, then the tiles.
    p.box((-1.638, 0.282, 0.0), (1.638, 0.302, 0.866), "trim_light", bevel=0.002, grain="x")
    for a, b in ends:
        p.box((a, -0.276, 0.0), (b, 0.284, 0.866), "trim_light", bevel=0.003, grain="z")
        tiles(p, a, b, 0.092, 0.800, 1, 6, -0.276)
    for a, b in ((-1.640, -0.205), (-0.205, 0.305), (1.045, 1.640)):
        p.box((a + 0.003, -0.268, 0.0), (b - 0.003, 0.284, 0.088), "trim_light", bevel=0.003, grain="x")
        tiles(p, a, b, 0.004, 0.090, max(1, round((b - a) / 0.118)), 1, -0.2765, "home_tile_green")
    p.box((-1.638, -0.272, 0.802), (1.638, -0.200, 0.866), "trim_light", bevel=0.002, grain="x")
    tiles(p, -1.640, 1.640, 0.802, 0.864, 28, 1, -0.2765, "home_tile_green")
    for x in (-1.640, 1.640):
        tiles(p, -0.274, 0.302, 0.004, 0.864, 5, 7, x, axis="y")
    # Black stone: one long slab with a rounded nose, cut out for the sink, and a low upstand at the wall.
    p.extrude([(-1.645, -0.305), (1.645, -0.305), (1.645, 0.305), (-1.645, 0.305)], 0.034, top, plane="xy", at=0.866, bevel=0.007, holes=(list(reversed(rrect(0.572, 0.372, 0.045, 6, sink, cy))),))
    p.box((-1.643, 0.288, 0.898), (1.643, 0.304, 0.985), top, bevel=0.004, segments=3, grain="x")
    sink_bowl(p, sink, cy, 0.900)
    swan_tap(p, sink, 0.255, 0.900)
    pipe(p, [(sink, cy, 0.722), (sink, cy, 0.55), (sink, 0.27, 0.50)], 0.02, "plastic_white", bend_r=0.05)
    gas_stove(p, hob, cy, 0.900)
    # Doors under the sink and in the narrow bay, drawers at the far right, open shelves in the middle.
    y = -0.2800
    for x0, x1, hand in ((-1.0425, -0.6765, 1), (-0.6735, -0.3075, -1), (-1.5175, -1.1475, 1)):
        panel_leaf(p, x0, x1, 0.094, 0.799, y, wood, splits=(), stile=0.052, thick=0.020)
        knob(p, (x1 - 0.026 if hand > 0 else x0 + 0.026, y, 0.640), r=0.012, mat="steel_bare")
        for z in (0.20, 0.70):
            hx = x0 - 0.0005 if hand > 0 else x1 + 0.0005
            p.cylinder((hx, y + 0.002, z - 0.025), (hx, y + 0.002, z + 0.025), 0.0045, "steel_bare", sides=12)
    for z0, z1 in ((0.094, 0.366), (0.369, 0.601), (0.604, 0.799)):
        drawer_front(p, 1.1475, 1.5175, z0, z1, y, wood, knobs=1, hw="steel_bare")
        p.box((1.150, y + 0.018, z0), (1.515, 0.20, z0 + 0.006), wood, bevel=0.0)
    for z in (0.335, 0.572):
        p.box((-0.207, -0.262, z), (0.207, 0.283, z + 0.024), wood, bevel=0.002, grain="x")
    for x, yy, z, r, h in ((-0.115, -0.150, 0.359, 0.072, 0.150), (0.035, -0.145, 0.359, 0.060, 0.120), (0.140, -0.100, 0.359, 0.052, 0.180), (-0.125, -0.150, 0.596, 0.056, 0.095), (-0.005, -0.160, 0.596, 0.056, 0.095),
                           (0.115, -0.150, 0.596, 0.062, 0.140), (0.090, -0.125, 0.088, 0.090, 0.200)):
        dabba(p, x, yy, z, r, h)
    for i in range(6):  # a stack of steel plates on the cupboard floor
        p.lathe([(0, 0), (0.078, 0), (0.093, 0.012), (0.0955, 0.0125), (0.095, 0.0140), (0.092, 0.0135), (0.077, 0.0015), (0, 0.0015)], "steel_bare", sides=48, origin=(-0.105, -0.150, 0.089 + i * 0.0065))


@piece("kit.home.cabinet_low", pivot="floor centre", contact="top 90")
def _(p):
    wood = "wood_pale"
    p.box((-0.900, -0.240, 0.0), (0.900, 0.300, 0.092), "wood_dark", bevel=0.003, grain="x")
    for x in (-0.910, -0.465, -0.010, 0.445, 0.890):
        p.box((x, -0.278, 0.090), (x + 0.020, 0.302, 0.862), wood, bevel=0.002, grain="z")
    p.box((-0.908, 0.290, 0.090), (0.908, 0.304, 0.862), wood, bevel=0.001, grain="z")
    for z0, z1 in ((0.090, 0.110), (0.676, 0.694), (0.842, 0.862)):
        p.box((-0.900, -0.270, z0), (0.900, 0.295, z1), wood, bevel=0.001, grain="x")
    p.box((-0.920, -0.310, 0.864), (0.920, 0.310, 0.900), "home_stone_pale", bevel=0.007, segments=4, grain="x")
    y = -0.3000
    cuts = [-0.909, -0.4555, 0.000, 0.4555, 0.909]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        a, b, left = a + 0.0015, b - 0.0015, i % 2 == 0
        drawer_front(p, a, b, 0.688, 0.856, y, wood, knobs=1, hw="steel_bare")
        panel_leaf(p, a, b, 0.096, 0.684, y, wood, splits=(), stile=0.056, thick=0.020)
        knob(p, (b - 0.028 if left else a + 0.028, y, 0.560), r=0.012, mat="steel_bare")
        for z in (0.18, 0.60):
            p.cylinder((a if left else b, y + 0.003, z - 0.024), (a if left else b, y + 0.003, z + 0.024), 0.0042, "steel_bare", sides=12)


@piece("kit.home.fridge", pivot="floor centre", contact="top 175")
def _(p):
    """A wide single-door refrigerator with a bowed door, long bar handle and a condenser at the back."""
    m = "home_enamel_blue"

    def plan(front, back, bow, r):
        out = [((2 * i / 14 - 1) * (0.448 - r), front - bow * (1 - (2 * i / 14 - 1) ** 2)) for i in range(15)]
        side = [(0.448 - r + r * math.sin(a), front + r - r * math.cos(a)) for a in (math.pi / 2 * k / 5 for k in range(1, 6))] + [(0.448, back)]
        return out + side + [(-x, y) for x, y in reversed(side)]
    p.extrude(plan(-0.272, -0.222, 0.026, 0.026), 1.652, m, plane="xy", at=0.092, bevel=0.007, smooth=50)
    p.box((-0.446, -0.212, 0.045), (0.446, 0.288, 1.750), m, bevel=0.018, segments=4)
    p.box((-0.436, -0.224, 0.100), (0.436, -0.205, 1.735), "rubber", bevel=0.003)
    p.box((-0.430, -0.230, 0.018), (0.430, -0.150, 0.088), "plastic_black", bevel=0.005)
    for i in range(7):
        p.box((-0.40, -0.2345, 0.030 + i * 0.0075), (0.40, -0.228, 0.0335 + i * 0.0075), "plastic_black", bevel=0.001, segments=1)
    for x in (-0.39, 0.39):
        for y in (-0.17, 0.24):
            p.cylinder((x, y, 0.0), (x, y, 0.050), 0.020, "plastic_black", sides=20)
    p.box((0.370, -0.262, 1.742), (0.438, -0.190, 1.750), CHROME, bevel=0.002)
    # Bar handle on two turned stand-offs.
    x = -0.385
    for z in (0.96, 1.38):
        p.cylinder((x, -0.270, z), (x, -0.318, z), 0.0085, CHROME, sides=20)
        facing(p, p.lathe([(0, 0.004), (0.014, 0.004), (0.016, 0), (0, 0)], CHROME, sides=24), (x, -0.2765, z))
    sweep(p, [(x, -0.322, z) for z in (0.905, 0.915, 1.0, 1.17, 1.34, 1.425, 1.435)], rrect(0.022, 0.014, 0.006, 4), CHROME, up=(0, -1, 0), smooth=60, grow=lambda t: 1.0 if 0.1 < t < 0.9 else 0.72)
    p.box((-0.050, -0.3010, 1.600), (0.050, -0.2965, 1.612), CHROME, bevel=0.0018)
    # A note held by a magnet, a second magnet, and the coil behind.
    p.box((0.155, -0.2940, 1.255), (0.262, -0.2925, 1.395), "sign_face", bevel=0.0, rot=(0, 2.5, 3.6))
    for x, y, z, c in ((0.205, -0.2945, 1.382, "home_plastic_red"), (0.045, -0.2972, 1.300, "home_cotton_ochre")):
        facing(p, p.lathe([(0, 0.007), (0.010, 0.006), (0.0125, 0.003), (0.0125, -0.003), (0, -0.003)], c, sides=24), (x, y, z))
    coil = []
    for i in range(14):
        coil += [(s * 0.36 * (1 if i % 2 else -1), 0.300, 0.42 + i * 0.085) for s in (1, -1)]
    pipe(p, coil, 0.004, "plastic_black", bend_r=0.03, sides=8, up=(0, 1, 0))
    for x in (-0.30, -0.10, 0.10, 0.30):
        p.box((x - 0.004, 0.286, 0.40), (x + 0.004, 0.309, 1.55), "plastic_black", bevel=0.001)
    p.box((-0.34, 0.12, 0.05), (0.34, 0.300, 0.300), "plastic_black", bevel=0.012, segments=3)


# ------------------------------------------------------------ washroom
def dish(hw, yf, yb, z, n=48, back=0.5, front=1.0, split=0.55):
    """A D or egg outline: round toward the front (yf), squarer toward the back (yb)."""
    yc, out = lerp(yf, yb, split), []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        e = back if s > 0 else front
        x = hw * math.copysign(abs(c) ** (e if s > 0 else 0.92), c)
        y = yc + ((yb - yc) if s > 0 else (yc - yf)) * math.copysign(abs(s) ** e, s)
        out.append((x, y, z))
    return out


@piece("kit.home.basin_wall", pivot="floor level on the wall plane", contact="rim 90, mirror 120 to 165")
def _(p):
    c = "ceramic"
    loft(p, [dish(0.080, -0.235, -0.060, 0.748, back=0.6), dish(0.115, -0.280, -0.030, 0.768, back=0.55), dish(0.185, -0.340, -0.006, 0.812, back=0.42), dish(0.236, -0.370, -0.001, 0.858, back=0.32),
             dish(0.249, -0.380, -0.001, 0.882, back=0.28), dish(0.250, -0.380, -0.001, 0.893, back=0.28), dish(0.246, -0.376, -0.004, 0.8990, back=0.28), dish(0.238, -0.368, -0.010, 0.9000, back=0.28),
             dish(0.212, -0.342, -0.098, 0.8965, back=0.60), dish(0.204, -0.334, -0.106, 0.889, back=0.62), dish(0.188, -0.318, -0.116, 0.850, back=0.7), dish(0.150, -0.290, -0.128, 0.806, back=0.8),
             dish(0.085, -0.252, -0.150, 0.784, back=0.9), dish(0.024, -0.222, -0.174, 0.779, back=1.0)], c, smooth=70)
    loft(p, [dish(0.108, -0.248, -0.040, 0.0), dish(0.108, -0.248, -0.040, 0.030), dish(0.092, -0.232, -0.046, 0.052), dish(0.078, -0.216, -0.050, 0.20),
             dish(0.074, -0.212, -0.050, 0.50), dish(0.082, -0.224, -0.046, 0.68), dish(0.096, -0.244, -0.040, 0.765)], c, smooth=70)
    p.lathe([(0, 0.0), (0.014, 0.0), (0.018, 0.002), (0.022, 0.002), (0.023, -0.001), (0, -0.004)], CHROME, sides=32, origin=(0, -0.198, 0.7800))
    p.cylinder((0, -0.198, 0.7795), (0, -0.198, 0.7815), 0.0125, "plastic_black", sides=20, bevel=0.0)
    # Pillar tap with a cross head.
    x, y, z = 0.0, -0.050, 0.8985
    p.lathe([(0, 0), (0.024, 0), (0.024, 0.004), (0.017, 0.010), (0.015, 0.050), (0.018, 0.056), (0.018, 0.076), (0.012, 0.084), (0.0065, 0.088), (0.0065, 0.100), (0, 0.100)], CHROME, sides=32, origin=(x, y, z))
    sweep(p, bend([(x, y - 0.008, z + 0.060), (x, y - 0.090, z + 0.068), (x, y - 0.112, z + 0.040)], 0.030, 8), ring(0.0095, 16), CHROME, up=(1, 0, 0), smooth=70)
    for a in (22, 112):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * 0.026
        p.cylinder(Vector((x, y, z + 0.098)) - d, Vector((x, y, z + 0.098)) + d, 0.0052, CHROME, sides=14, bevel=0.002)
    p.lathe([(0, 0), (0.010, 0), (0.010, 0.006), (0.006, 0.010), (0, 0.0105)], CHROME, sides=20, origin=(x, y, z + 0.095))
    rounded(p, (0.030, 0.019, 0.010), 0.0095, "home_cotton_leaf", at=(0.165, -0.052, 0.9085), step=0.010, rot=(0, 0, 12))  # a bar of soap
    # Mirror in a slim chrome channel.
    p.box((-0.198, -0.0150, 1.202), (0.198, -0.0020, 1.648), "plastic_black", bevel=0.001)
    p.box((-0.196, -0.0165, 1.204), (0.196, -0.0120, 1.646), "home_mirror", bevel=0.0012)
    sweep(p, [(-0.196, -0.012, 1.204), (0.196, -0.012, 1.204), (0.196, -0.012, 1.646), (-0.196, -0.012, 1.646)], rrect(0.010, 0.014, 0.003, 3), CHROME, up=(0, -1, 0), closed=True, mitre=True)


@piece("kit.home.toilet", pivot="floor centre, cistern toward +Y", contact="closed lid 40, cistern top 95")
def _(p):
    c, w = "ceramic", "plastic_white"
    b = 0.45
    loft(p, [dish(0.112, -0.205, 0.300, 0.0, back=b), dish(0.112, -0.205, 0.300, 0.024, back=b), dish(0.100, -0.190, 0.292, 0.042, back=b), dish(0.094, -0.185, 0.285, 0.130, back=b), dish(0.106, -0.225, 0.270, 0.200, back=b),
             dish(0.132, -0.300, 0.245, 0.272), dish(0.147, -0.350, 0.235, 0.330), dish(0.150, -0.363, 0.230, 0.352), dish(0.148, -0.361, 0.228, 0.362), dish(0.142, -0.355, 0.222, 0.3645),
             dish(0.112, -0.320, 0.060, 0.3645, back=0.8), dish(0.108, -0.314, 0.054, 0.350, back=0.8), dish(0.096, -0.290, 0.040, 0.290, back=0.8), dish(0.055, -0.200, 0.010, 0.215, back=0.9), dish(0.040, -0.17, -0.02, 0.200, back=0.9)], c, smooth=70)

    def o(z, inset=0.0):
        return dish(0.151 - inset, -0.365 + inset, 0.090 - inset, z, back=0.55)
    loft(p, [o(0.3665, 0.004), o(0.3700), o(0.3790), o(0.3815, 0.004), dish(0.104, -0.312, 0.048, 0.3815, back=0.8), dish(0.100, -0.308, 0.044, 0.3665, back=0.8)], w, caps=(False, False), closed=True, smooth=60)
    loft(p, [o(0.3835, 0.006), o(0.3850, 0.001), o(0.3910, 0.001), o(0.3945, 0.005), o(0.3975, 0.030), o(0.3995, 0.075)], w, smooth=60)
    for x in (-0.062, 0.062):
        rounded(p, (0.017, 0.022, 0.013), 0.007, w, at=(x, 0.098, 0.381), step=0.02)
        p.cylinder((x * 1.62, 0.180, 0.030), (x * 1.62, 0.180, 0.0465), 0.010, w, sides=20)

    # Cistern, tapering toward its foot, with an overhanging lid and a two-part button.
    def tank(q):
        k = ease((q.z + 0.262) / 0.524 * 1.6)
        return Vector((q.x * (0.90 + 0.10 * k), q.y * (0.93 + 0.07 * k), q.z))
    rounded(p, (0.166, 0.094, 0.262), 0.026, c, at=(0, 0.263, 0.652), step=0.04, k=5, shape=tank)
    rounded(p, (0.171, 0.100, 0.018), 0.014, c, at=(0, 0.262, 0.930), step=0.05, k=5, shape=lambda q: Vector((q.x, q.y, q.z + (0.0018 * (1 - (q.x / 0.17) ** 2) if q.z > 0 else 0))))
    p.lathe([(0, 0.004), (0.019, 0.004), (0.022, 0.003), (0.0245, 0.0015), (0.0245, -0.004), (0, -0.004)], CHROME, sides=36, origin=(0, 0.255, 0.9490))
    p.box((-0.0006, 0.2365, 0.9525), (0.0006, 0.2735, 0.9534), "plastic_black", bevel=0.0)
    rounded(p, (0.112, 0.072, 0.034), 0.022, c, at=(0, 0.246, 0.376), step=0.03, k=4)
    pipe(p, [(-0.128, 0.265, 0.420), (-0.128, 0.265, 0.330), (-0.133, 0.330, 0.250), (-0.133, 0.362, 0.250)], 0.0055, CHROME, bend_r=0.03)
    facing(p, p.lathe([(0, 0.005), (0.016, 0.005), (0.020, 0), (0, 0)], CHROME, sides=24), (-0.133, 0.362, 0.250))
    p.cylinder((-0.133, 0.340, 0.250), (-0.133, 0.340, 0.278), 0.011, CHROME, sides=20)


@piece("kit.home.shower_set", pivot="floor level on the wall plane", contact="spout 72, taps 100, rose 200")
def _(p):
    """Exposed pipework: a bucket spout below, two tap heads, a riser and a wide rose."""
    y = -0.045

    def flange(x, z, r=0.026):
        facing(p, p.lathe([(0, 0.012), (r * 0.45, 0.012), (r * 0.75, 0.007), (r, 0.0025), (r, 0.0), (0, 0.0)], CHROME, sides=32), (x, 0.0, z))

    def head(x, z, colour):
        p.cylinder((x, 0.0, z), (x, y - 0.018, z), 0.0125, CHROME, sides=24)
        facing(p, p.lathe([(0, 0.0), (0.016, 0.0), (0.018, 0.006), (0.018, 0.016), (0.010, 0.020), (0.008, 0.034), (0, 0.034)], CHROME, sides=28), (x, y - 0.016, z))
        q = Vector((x, y - 0.054, z))
        for a in (18, 108):
            d = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) * 0.030
            p.cylinder(q - d, q + d, 0.0058, CHROME, sides=14, bevel=0.0025)
        facing(p, p.lathe([(0, 0.010), (0.009, 0.009), (0.012, 0.004), (0.012, -0.006), (0, -0.006)], CHROME, sides=24), q)
        facing(p, p.lathe([(0, 0.0012), (0.0065, 0.0008), (0.0065, -0.001), (0, -0.001)], colour, sides=20), (x, y - 0.064, z))
    for x, colour in ((-0.075, "home_plastic_red"), (0.075, "home_plastic_blue")):
        flange(x, 1.000)
        head(x, 1.000, colour)
    p.cylinder((-0.075, y, 1.000), (0.075, y, 1.000), 0.0125, CHROME, sides=24)
    p.lathe([(0, -0.022), (0.017, -0.022), (0.019, -0.018), (0.019, 0.018), (0.017, 0.022), (0, 0.022)], CHROME, sides=28, origin=(0, y, 1.000))
    sweep(p, bend([(0, y, 1.000), (0, y, 2.004), (0, -0.168, 2.012), (0, -0.172, 1.985)], 0.050, 8), ring(0.0105, 20), CHROME, up=(1, 0, 0), smooth=70)
    for z in (1.32, 1.78):
        flange(0.0, z, 0.020)
        p.cylinder((0, 0.0, z), (0, y, z), 0.0065, CHROME, sides=16)
        p.lathe([(0.0100, -0.010), (0.0150, -0.010), (0.0150, 0.010), (0.0100, 0.010), (0.0100, -0.010)], CHROME, sides=24, origin=(0, y, z))
    rose = [p.lathe([(0, 0.026), (0.012, 0.026), (0.014, 0.012), (0.030, 0.006), (0.066, -0.002), (0.069, -0.006), (0.067, -0.009), (0.0, -0.009)], CHROME, sides=48)]
    for r, n in ((0.012, 6), (0.026, 12), (0.040, 18), (0.054, 24)):
        for k in range(n):
            a = 2 * math.pi * k / n
            rose.append(p.cylinder((r * math.cos(a), r * math.sin(a), -0.0085), (r * math.cos(a), r * math.sin(a), -0.0105), 0.0019, "plastic_black", sides=6, bevel=0.0))
    spin(p, rose, (0, 0, 0), "X", -8)
    p.move(rose, (0, -0.172, 1.982))
    # Bucket spout low on the same wall.
    flange(0.0, 0.740)
    sweep(p, bend([(0, 0.0, 0.740), (0, -0.105, 0.740), (0, -0.122, 0.712)], 0.026, 8), ring(0.0115, 18), CHROME, up=(1, 0, 0), smooth=70)
    p.lathe([(0, 0), (0.0095, 0), (0.0095, 0.018), (0.006, 0.022), (0.006, 0.036), (0, 0.036)], CHROME, sides=20, origin=(0, -0.055, 0.748))
    rounded(p, (0.030, 0.0065, 0.0045), 0.0044, CHROME, at=(0.0, -0.055, 0.788), step=0.010)


@piece("kit.home.bucket_mug", pivot="floor centre", contact="rim 30")
def _(p):
    m, h = "home_plastic_blue", 0.300
    prof = [(0, 0.004), (0.098, 0.004), (0.100, 0.0), (0.106, 0.0), (0.108, 0.006), (0.114, 0.060), (0.1155, 0.063), (0.1165, 0.075), (0.1165, 0.079), (0.1365, 0.236), (0.139, 0.238), (0.1405, 0.252), (0.1385, 0.254),
            (0.1415, 0.284), (0.147, 0.286), (0.1495, 0.292), (0.1485, h), (0.1425, h), (0.1395, 0.294), (0.1340, 0.236), (0.1045, 0.012), (0, 0.010)]
    p.lathe(prof, m, sides=72, smooth=42)
    for s in (-1, 1):
        rounded(p, (0.005, 0.016, 0.016), 0.0045, m, at=(s * 0.1455, 0.0, 0.268), step=0.010)
    # Wire bail resting against the rim at the front, with a plastic grip.
    pts = [(0.147 * math.cos(math.pi * i / 28), -0.156 * math.sin(math.pi * i / 28) ** 0.9, 0.268 + 0.040 * math.sin(math.pi * i / 28)) for i in range(29)]
    p.tube(pts, 0.0022, "steel_bare", sides=10)
    sweep(p, pts[10:19], ring(0.0075, 14), "plastic_white", up=(0, 0, 1), smooth=60)
    # The mug hangs inside, its handle hooked over the rim.
    keep, r = len(p.objects), "home_plastic_red"
    p.lathe([(0, 0.003), (0.040, 0.0), (0.043, 0.003), (0.046, 0.030), (0.0495, 0.086), (0.0520, 0.088), (0.0520, 0.092), (0.0480, 0.0925), (0.0445, 0.034), (0.041, 0.006), (0, 0.006)], r, sides=48, smooth=45)
    sweep(p, bend([(0.0475, 0, 0.082), (0.076, 0, 0.084), (0.076, 0, 0.022), (0.069, 0, 0.018)], 0.012, 5), rrect(0.016, 0.006, 0.0026, 3), r, up=(0, 1, 0))
    mug = p.objects[keep:]
    spin(p, mug, (0, 0, 0), "Y", 7)
    p.move(mug, (0.070, 0.0, 0.222))
    p.move(mug, (0, 0, 0), rot_z=62)


# ------------------------------------------------------------ fan, lights and switches
def fan_body(p):
    m = "home_enamel"
    p.lathe([(0, 0.0), (0.062, 0.0), (0.066, -0.006), (0.060, -0.022), (0.042, -0.042), (0.022, -0.052), (0.013, -0.053), (0, -0.053)], m, sides=48)
    p.cylinder((0, 0, -0.050), (0, 0, -0.190), 0.0105, m, sides=24)
    p.lathe([(0.0100, -0.150), (0.024, -0.152), (0.040, -0.170), (0.046, -0.186), (0.044, -0.1885), (0, -0.1885)], m, sides=40)
    p.lathe([(0, -0.186), (0.052, -0.188), (0.092, -0.196), (0.120, -0.210), (0.132, -0.226), (0.134, -0.244), (0.134, -0.252), (0.128, -0.268), (0.112, -0.279), (0.080, -0.284), (0, -0.284)], m, sides=64)
    p.lathe([(0.1330, -0.236), (0.1362, -0.238), (0.1362, -0.246), (0.1330, -0.248), (0.1330, -0.236)], "brass", sides=64)
    for k in range(16):  # cooling slots in the shoulder of the motor
        a = math.radians(22.5 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        member(p, d * 0.070 + Vector((0, 0, -0.1890)), d * 0.104 + Vector((0, 0, -0.1995)), (0.005, 0.005), (0.005, 0.005), "plastic_black", bevel=0.001)
    p.lathe([(0, -0.340), (0.030, -0.338), (0.056, -0.328), (0.066, -0.312), (0.066, -0.302), (0, -0.302)], m, sides=48)
    p.lathe([(0.0650, -0.306), (0.0680, -0.307), (0.0680, -0.311), (0.0650, -0.312), (0.0650, -0.306)], "brass", sides=48)


def fan_blades(p):
    m, tilt = "home_enamel", math.tan(math.radians(11))
    p.lathe([(0.0, -0.2845), (0.108, -0.2845), (0.110, -0.287), (0.110, -0.297), (0.108, -0.3005), (0.0, -0.3015)], m, sides=48)

    def blade(u, v):
        r = lerp(0.182, 0.700, 1 - (1 - u) ** 1.7)          # rows crowd toward the rounded tip
        t = (r - 0.182) / 0.518
        chord = lerp(0.108, 0.140, ease(t * 1.6)) - 0.018 * ease((t - 0.6) / 0.4)
        tip = 0.40 + 0.60 * math.sqrt(max(0.0, 1 - max(0.0, (t - 0.93) / 0.07) ** 2.2))
        chord *= tip * (1 - 0.22 * max(0.0, 1 - t / 0.05) ** 2)
        y, pitch = (v - 0.5) * chord, math.radians(lerp(11.0, 8.0, t))
        return (r, y * math.cos(pitch) - 0.004 * t, -0.2862 + y * math.tan(pitch) + 0.006 * tip ** 2.4 * (1 - (2 * v - 1) ** 2) - 0.003 * t)   # the camber fades with the rounding
    side = [(0.070, 0.030), (0.120, 0.030), (0.150, 0.017), (0.165, 0.017), (0.200, 0.036), (0.238, 0.036)]
    for b in range(3):
        keep = len(p.objects)
        ob = p.extrude([(x, -y) for x, y in side] + [(x, y) for x, y in reversed(side)], 0.0035, "steel_bare", plane="xy", at=-0.3045, bevel=0.001)
        for v in ob.data.vertices:  # the arm steps up to the blade and takes its pitch
            v.co.z += ease((v.co.x - 0.115) / 0.08) * (0.013 + tilt * v.co.y)
        cloth(p, blade, 44, 14, m, (0.52, 0.14), 0.0024, smooth=60)
        for y in (-0.024, 0.024):
            for x in (0.198, 0.226):
                grommet_screw(p, (x, y, -0.2915 + tilt * y), (0, 0, -1), 0.0050)
        for y in (-0.016, 0.016):
            grommet_screw(p, (0.092, y, -0.3045), (0, 0, -1), 0.0050)
        p.move(p.objects[keep:], (0, 0, 0), rot_z=20 + 120 * b)


@piece("kit.home.ceiling_fan", pivot="ceiling point", contact="blades 29, lowest part 34 below the ceiling")
def _(p):
    fan_body(p)
    fan_blades(p)


@piece("kit.home.ceiling_fan_body", pivot="ceiling point, the same as the blades")
def _(p):
    fan_body(p)


@piece("kit.home.ceiling_fan_blades", pivot="ceiling point; spin about Z")
def _(p):
    fan_blades(p)


@piece("kit.home.ceiling_light_round", pivot="ceiling point", contact="hangs 8 below")
def _(p):
    p.lathe([(0, 0.0), (0.104, 0.0), (0.110, -0.005), (0.110, -0.026), (0.106, -0.030), (0, -0.030)], "home_enamel", sides=64)
    p.lathe([(0.0985, -0.029), (0.1055, -0.029), (0.1065, -0.033), (0.1040, -0.037), (0.0985, -0.037), (0.0985, -0.029)], "brass", sides=64)
    dome = [(0.0995 * math.cos(math.radians(7.5 * i)) ** 0.8, -0.036 - 0.044 * math.sin(math.radians(7.5 * i))) for i in range(12)]
    p.lathe([(0, -0.030), (0.0990, -0.030)] + dome + [(0.0, -0.080)], "lamp_warm", sides=64, smooth=70)
    for a in (30, 150, 270):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        grommet_screw(p, d * 0.1095 + Vector((0, 0, -0.016)), d, 0.0045, "brass")


@piece("kit.home.tube_light", pivot="wall plane, bottom centre; turn it 90 degrees about X for a ceiling")
def _(p):
    body = [(0.0, 0.004), (-0.004, 0.0), (-0.020, 0.0), (-0.030, 0.008), (-0.030, 0.042), (-0.020, 0.050), (-0.004, 0.050), (0.0, 0.046)]
    p.extrude(body, 1.140, "home_enamel", plane="yz", at=-0.570, bevel=0.0015)
    for s in (-1, 1):
        cap = [(0.0, 0.002), (-0.036, 0.002), (-0.052, 0.012), (-0.056, 0.025), (-0.052, 0.038), (-0.036, 0.048), (0.0, 0.048)]
        p.extrude(cap, 0.030, "plastic_white", plane="yz", at=0.570 if s > 0 else -0.600, bevel=0.004)
        p.cylinder((s * 0.572, -0.0385, 0.025), (s * 0.552, -0.0385, 0.025), 0.0142, "home_aluminium", sides=28, bevel=0.0015)
    p.cylinder((-0.553, -0.0385, 0.025), (0.553, -0.0385, 0.025), 0.0130, "lamp_cool", sides=28, bevel=0.0)


@piece("kit.home.switchboard", pivot="wall plane, bottom centre")
def _(p):
    """A surface box with a white plate: five rocker switches, one round-pin socket, a fan regulator and a pilot lamp."""
    w, dark = "plastic_white", "plastic_black"
    p.box((-0.090, -0.026, 0.0), (0.090, 0.0, 0.120), w, bevel=0.004, segments=3)
    p.box((-0.0885, -0.0315, 0.0015), (0.0885, -0.0245, 0.1185), "home_enamel", bevel=0.0028, segments=3)
    for x in (-0.0810, 0.0810):
        grommet_screw(p, (x, -0.0315, 0.060), (0, -1, 0), 0.0034)

    def rocker(cx, cz, on):
        p.box((cx - 0.0125, -0.0335, cz - 0.0225), (cx + 0.0125, -0.030, cz + 0.0225), dark, bevel=0.0008)
        p.box((cx - 0.0112, -0.0385, cz - 0.0212), (cx + 0.0112, -0.0305, cz + 0.0212), w, bevel=0.0014, segments=3, rot=(-7 if on else 7, 0, 0))
    for i, on in enumerate((False, True, False, False)):
        rocker(-0.0555 + i * 0.0285, 0.088, on)
    p.box((-0.0675, -0.0352, 0.0095), (-0.0215, -0.030, 0.0555), w, bevel=0.0024, segments=3)
    facing(p, p.lathe([(0, -0.0015), (0.0150, -0.0015), (0.0158, 0.0002), (0.0180, 0.0005), (0.0184, -0.001), (0, -0.003)], w, sides=32), (-0.0445, -0.0352, 0.0325))
    for dx, dz, r in ((-0.0065, -0.004, 0.0026), (0.0065, -0.004, 0.0026), (0.0, 0.0075, 0.0034)):
        p.cylinder((-0.0445 + dx, -0.0325, 0.0325 + dz), (-0.0445 + dx, -0.0354, 0.0325 + dz), r, dark, sides=14, bevel=0.0)
    rocker(-0.0005, 0.0325, False)
    facing(p, p.lathe([(0.0, 0.016), (0.0115, 0.016), (0.0135, 0.0135), (0.0150, 0.002), (0.0195, 0.0015), (0.0195, 0.0), (0, 0)], w, sides=36), (0.0445, -0.0315, 0.0325))
    p.box((0.0438, -0.0484, 0.036), (0.0452, -0.0465, 0.045), dark, bevel=0.0003)
    for k in range(5):
        a = math.radians(-120 + 60 * k)
        x, z = 0.0445 + 0.0225 * math.sin(a), 0.0325 + 0.0225 * math.cos(a)
        p.box((x - 0.0007, -0.0322, z - 0.0007), (x + 0.0007, -0.0312, z + 0.0007), dark, bevel=0.0)
    facing(p, p.lathe([(0, 0.004), (0.0030, 0.003), (0.0040, 0.0005), (0.0040, -0.001), (0, -0.001)], "home_plastic_red", sides=16), (0.0660, -0.0315, 0.088))


@piece("kit.home.skirting_200", pivot="wall plane, bottom centre", contact="10 high, 1.5 deep; ends meet flush")
def _(p):
    prof = [(0.0, 0.0), (-0.0140, 0.0), (-0.0150, 0.0010), (-0.0150, 0.070), (-0.0143, 0.074), (-0.0118, 0.077), (-0.0112, 0.080), (-0.0110, 0.086)]
    prof += [(-0.0110 + 0.0105 * (1 - math.cos(a)), 0.0885 + 0.0115 * math.sin(a)) for a in (math.pi / 2 * i / 6 for i in range(1, 7))] + [(0.0, 0.100)]
    p.extrude(prof, 2.000, "floor_oxide", plane="yz", at=-1.000, bevel=0.0, smooth=35)
