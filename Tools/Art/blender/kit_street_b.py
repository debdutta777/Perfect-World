"""Street family, part two: tea stall, vegetable stall, vendor's cart, handcart, sacks and snack jars.

Scanned models already cover fruit, vegetables, pots, pans and crates, so trays, stove and decks are left clear for them; the
notes on each piece say where they go. Imported by kit_street."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from kit_street import aim, bamboo, bar, bolt, corrugated, flex, lashing, loft, put, rect_tube_frame, settle, weather
from kit_street_d import sack
from pwkit import piece


# ------------------------------------------------------------ goods
def pellets(p, spots, mat, kind="ico", size=(0.006, 0.006, 0.006)):
    """Many small loose things in one shell: grains, sweets, biscuits. spots are (x, y, z); each is tumbled by the part's rng."""
    bm = bmesh.new()
    for q in spots:
        r = p.rng.uniform
        tilt = {"disc": 0.45, "cube": 0.8}.get(kind, 3.1)
        m = Matrix.Translation(Vector(q)) @ Matrix.Rotation(r(0, 6.28), 4, "Z") @ Matrix.Rotation(r(-tilt, tilt), 4, "X") @ Matrix.Rotation(r(-tilt, tilt), 4, "Y")
        m = m @ Matrix.Diagonal((*[s * r(0.88, 1.1) for s in size], 1.0))
        if kind == "ico":
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=m)
        elif kind == "disc":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.0, radius2=0.86, depth=1.0, matrix=m)
        else:
            bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    return p._add(bm, mat, 0.0, 1, 50 if kind != "cube" else 30, "box", None, None, 0.0)


def packed(p, reach, pitch):
    """Points on a slightly disturbed honeycomb: how small round things lie in a heap."""
    n = int(reach / pitch) + 1
    j = pitch * 0.22
    return [(pitch * (a + 0.5 * (b % 2)) + p.rng.uniform(-j, j), pitch * 0.866 * b + p.rng.uniform(-j, j)) for b in range(-n - 2, n + 3) for a in range(-n, n + 1)]


def jar(p, x, y, z, r, h, goods, lid="street_plastic_red", density=1.0):
    """A blown glass jar with a wide neck, screw lid and something to eat inside."""
    t = 0.0028
    outer = [(0.0, 0.004), (r * 0.80, 0.0), (r * 0.94, 0.005), (r, 0.018), (r, h * 0.70), (r * 0.985, h * 0.755), (r * 0.90, h * 0.815), (r * 0.80, h * 0.845), (r * 0.78, h * 0.90)]
    inner = [(max(0.0, a - t), max(b, 0.007) if i < 3 else b) for i, (a, b) in enumerate(outer)]
    p.lathe(outer + inner[::-1], "street_clear_glass", sides=22, origin=(x, y, z), smooth=60)
    top = h * 0.865
    p.lathe([(r * 0.80, top), (r * 0.865, top + 0.001), (r * 0.875, top + 0.006), (r * 0.875, h - 0.006), (r * 0.85, h - 0.001), (r * 0.70, h), (r * 0.66, h - 0.0025), (0.0, h - 0.0025)], lid, sides=26, origin=(x, y, z), smooth=40)
    fill = h * p.rng.uniform(0.56, 0.68)
    R = r * 0.90
    kinds = {"biscuit": ("street_biscuit", "disc", (0.021, 0.021, 0.0075)), "toffee": ("street_toffee_red", "ico", (0.010, 0.010, 0.0085)),
             "lozenge": ("street_toffee_yellow", "ico", (0.0095, 0.0095, 0.0095)), "rusk": ("street_biscuit", "cube", (0.042, 0.017, 0.014)), "nut": ("street_grain", "ico", (0.0075, 0.0055, 0.0055))}
    mat, shape, size = kinds[goods]
    step = {"disc": 0.0105, "cube": 0.014, "ico": size[0] * 1.55}[shape]
    spots, zz = [], z + (0.024 if shape == "cube" else 0.012)
    reach = R - max(size[0], size[1]) * (1.0 if shape != "cube" else 0.52)
    around = {"disc": 6, "cube": 9, "ico": max(8, int(2 * math.pi * reach / (size[0] * 1.9)))}[shape]
    while zz < z + fill:  # the outside layer is what shows; a few in the middle close the top
        a0 = p.rng.uniform(0, 6.28)
        n = int(around * density)
        for k in range(n):
            a = a0 + 2 * math.pi * k / n + p.rng.uniform(-0.12, 0.12)
            rr = reach * p.rng.uniform(0.90, 1.0)
            spots.append((x + rr * math.cos(a), y + rr * math.sin(a), zz + p.rng.uniform(-0.002, 0.002)))
        zz += step
    for k in range(int(around * 2 * density)):
        a, rr = p.rng.uniform(0, 6.28), reach * math.sqrt(p.rng.random())
        spots.append((x + rr * math.cos(a), y + rr * math.sin(a), z + fill + 0.004 * (1 - rr / reach) + p.rng.uniform(-0.003, 0.004)))
    pellets(p, spots, mat, shape, size)
    settle(p)
    p.lathe([(0.0, 0.010), (reach * 0.80, 0.010), (reach * 0.86, 0.014), (reach * 0.86, fill * 0.94), (0.0, fill)], mat, sides=20, origin=(x, y, z))


def clay_cups(p, x, y, z, count, r=0.034):
    """A nested stack of unglazed clay tea cups: whole cups at the two ends, only the rims that show between them."""
    h = 0.062
    full = [(0.0, 0.0), (r * 0.70, 0.0), (r * 0.90, h * 0.55), (r, h - 0.002), (r * 0.965, h), (r * 0.84, h * 0.55), (r * 0.62, 0.006), (0.0, 0.006)]
    band = [(r * 0.88, h * 0.50), (r, h - 0.002), (r * 0.965, h), (r * 0.86, h * 0.72)]
    for k in range(count):
        p.lathe(full if k in (0, count - 1) else band, "terracotta", sides=13, origin=(x + p.rng.uniform(-0.0015, 0.0015), y + p.rng.uniform(-0.0015, 0.0015), z + k * 0.019), smooth=55)
    settle(p)


def sachets(p, x, y, z, count, mat):
    """A hanging strip of little sealed packets, blank."""
    p.tube([(x, y, z + 0.035), (x, y, z - 0.002)], 0.0012, "street_jute", sides=6)
    swing = p.rng.uniform(-0.02, 0.02)
    for k in range(count):
        z1 = z - k * 0.070
        def at(u, v, front=1, z1=z1, k=k):
            belly = 0.0085 * (math.sin(math.pi * u) * math.sin(math.pi * min(1, max(0, (v - 0.10) / 0.80)))) ** 0.6 if 0.10 < v < 0.90 else 0.0
            return (x + (u - 0.5) * 0.052 + swing * (k + v) * 0.10, y - front * belly + 0.004 * math.sin(k * 1.3), z1 - v * 0.0695)
        p.sheet(lambda u, v: at(u, v, 1), 4, 6, mat, (0.05, 0.07), smooth=70)
        p.sheet(lambda u, v: at(1 - u, v, -1), 4, 6, mat, (0.05, 0.07), smooth=70)
    settle(p)


def hung_cloth(p, x0, x1, y, top, drop, mat, folds=5, amp=0.022, thick=0.0016, nu=60, nv=22, phase=0.0, hem=True):
    """Cloth or tarpaulin hanging from ties along a line: folds deepen toward the free edge and the ties scallop the top."""
    def at(u, v):
        s = phase + u * folds * 2 * math.pi
        deep = amp * (0.25 + 0.75 * v ** 0.7)
        yy = y + deep * (math.sin(s) + 0.35 * math.sin(2.3 * s + 1.1) + 0.5 * noise.noise(Vector((u * 5, v * 2.2, phase))))
        return (x0 + (x1 - x0) * u + 0.006 * math.cos(s) * v, yy, top - drop * v - 0.016 * abs(math.sin(u * math.pi * folds)) * (1 - v) + 0.010 * math.sin(s * 0.5) * v)
    p.sheet(at, nu, nv, mat, (abs(x1 - x0) * 1.15, drop), thickness=thick)
    if hem:
        p.tube([at(k / nu, 1.0) for k in range(nu + 1)], 0.0032, mat, sides=8)
    return at


# ------------------------------------------------------------ stalls
@piece("kit.street.tea_stall", note="counter top 90, stove top 74 at (-60, 32) for a kettle, bench seat 45 in front, roof front edge 230; seller stands at (35, 30)")
def _(p):
    roof = lambda x, y: 2.288 - 0.20 * (y + 0.62)
    # Bamboo frame.
    for x in (-0.93, 0.93):
        bamboo(p, (x, -0.50, 0.0), (x + p.rng.uniform(-0.01, 0.01), -0.50, 2.235), 0.036)
        bamboo(p, (x, 0.50, 0.0), (x, 0.50, 2.035), 0.036)
        lashing(p, (x, -0.522, 2.185), (0, 0, 1), 0.058, turns=6)
        lashing(p, (x, 0.478, 1.985), (0, 0, 1), 0.058, turns=6)
    bamboo(p, (-1.06, -0.558, 2.185), (1.06, -0.558, 2.190), 0.024)
    bamboo(p, (-1.05, 0.442, 1.985), (1.06, 0.442, 1.988), 0.024)
    for x in (-0.99, -0.34, 0.33, 0.99):
        y0, y1 = -0.63, 0.60
        bamboo(p, (x, y0, roof(0, y0) - 0.031), (x, y1, roof(0, y1) - 0.031), 0.019, bend=0.003)
    # Three overlapping tin sheets, one a newer replacement, held by hook bolts.
    corrugated(p, -1.09, -0.32, -0.66, 0.62, lambda x, y: roof(x, y) + 0.001, "street_galvanised", rows=3)
    corrugated(p, -0.40, 0.44, -0.68, 0.61, lambda x, y: roof(x, y) + 0.004 + 0.004 * (x + 0.4), "street_galvanised", rows=3)
    corrugated(p, 0.36, 1.10, -0.65, 0.63, lambda x, y: roof(x, y) + 0.0115, "steel_grey", rows=3)
    for x in (-0.99, -0.34, 0.33, 0.99):
        for y in (-0.56, 0.44):
            p.lathe([(0.012, 0.0), (0.011, 0.004), (0.005, 0.006), (0.005, 0.014), (0.0, 0.015)], "steel_bare", sides=12, origin=(x, y, roof(0, y) + 0.016))
    # Blank signboard under the front edge.
    rect_tube_frame(p, -0.80, 0.80, 1.925, 2.165, -0.622, -0.596, 0.022, "street_wood_red", bevel=0.003)
    p.box((-0.782, -0.616, 1.943), (0.782, -0.600, 2.147), "sign_face", bevel=0.001)
    for x in (-0.55, 0.55):
        p.tube([(x, -0.610, 2.160), (x + 0.004, -0.600, 2.205), (x, -0.565, 2.214)], 0.003, "iron_dark", sides=6)
    settle(p)
    # Counter: three thick planks on a boarded frame.
    for i, (y, w, dz) in enumerate(((-0.285, 0.128, 0.0), (-0.152, 0.121, -0.002), (-0.026, 0.126, 0.0))):
        p.box((-0.885 + 0.006 * (i % 2), y, 0.862 + dz), (0.885 - 0.009 * ((i + 1) % 2), y + w, 0.900 + dz), "street_wood_worn", bevel=0.005, segments=3, grain="x")
        for x in (-0.80, 0.0, 0.80):
            p.cylinder((x, y + w / 2, 0.8985 + dz), (x, y + w / 2, 0.9012 + dz), 0.006, "iron_dark", sides=10, bevel=0.0008)
    for x in (-0.80, 0.0, 0.80):
        for y in (-0.232, 0.055):
            p.box((x - 0.026, y - 0.026, 0.0), (x + 0.026, y + 0.026, 0.862), "street_wood_worn", bevel=0.004, grain="z")
        p.box((x - 0.020, -0.205, 0.790), (x + 0.020, 0.030, 0.860), "street_wood_worn", bevel=0.003, grain="y")
    for i in range(5):
        z = 0.115 + i * 0.148
        p.box((-0.850 + p.rng.uniform(-0.01, 0.01), -0.276, z), (0.850 + p.rng.uniform(-0.01, 0.01), -0.259, z + 0.141), "street_wood_red", bevel=0.003, grain="x", rot=(0, p.rng.uniform(-0.25, 0.25), 0))
    p.box((-0.82, -0.190, 0.36), (0.82, 0.030, 0.382), "street_wood_worn", bevel=0.003, grain="x")
    # Customers' bench along the counter.
    p.box((-0.78, -0.560, 0.412), (0.78, -0.322, 0.450), "street_wood_worn", bevel=0.007, segments=3, grain="x")
    for x in (-0.60, 0.60):
        for y, lean in ((-0.525, -0.03), (-0.357, 0.03)):
            bar(p, (x, y + lean, 0.0), (x, y - lean * 0.2, 0.415), 0.052, 0.034, "street_wood_worn", bevel=0.004)
        p.box((x - 0.018, -0.520, 0.350), (x + 0.018, -0.362, 0.410), "street_wood_worn", bevel=0.003, grain="y")
        p.box((x - 0.014, -0.530, 0.135), (x + 0.014, -0.352, 0.170), "street_wood_worn", bevel=0.003, grain="y")
    p.box((-0.60, -0.452, 0.140), (0.60, -0.430, 0.166), "street_wood_worn", bevel=0.003, grain="x")
    settle(p)
    # Brick and clay stove with two fire rings; the feed hole faces the seller.
    for row in range(4):
        z = row * 0.076
        cuts = (-0.880, -0.700, -0.522, -0.350) if row % 2 else (-0.880, -0.792, -0.612, -0.436, -0.350)
        for x0, x1 in zip(cuts, cuts[1:]):
            for y in (0.135, 0.390):
                p.box((x0, y, z), (x1 - 0.007, y + 0.110, z + 0.070), "brick", bevel=0.006, segments=1, grain="x", rot=(0, 0, p.rng.uniform(-0.8, 0.8)))
        for x0 in (-0.880, -0.459):  # headers close the two ends
            p.box((x0, 0.252, z), (x0 + 0.102, 0.383, z + 0.070), "brick", bevel=0.006, segments=1, grain="y", rot=(0, 0, p.rng.uniform(-0.8, 0.8)))
    p.box((-0.872, 0.143, 0.004), (-0.365, 0.492, 0.302), "street_clay_stove", bevel=0.004)
    body = p.box((-0.885, 0.128, 0.300), (-0.345, 0.508, 0.690), "street_clay_stove", bevel=0.045, segments=4, cuts=7, grain="z")
    weather(p, body, 0.012, 7.0, smooth=60)
    for x, r in ((-0.735, 0.105), (-0.490, 0.098)):
        ring = p.lathe([(r * 0.70, 0.40), (r * 0.72, 0.700), (r * 0.80, 0.728), (r * 0.95, 0.736), (r * 1.08, 0.722), (r * 1.20, 0.690), (r * 1.26, 0.660)], "street_clay_stove", sides=36, origin=(x, 0.318, 0), smooth=70)
        weather(p, ring, 0.005, 12.0, smooth=70)
        p.lathe([(0.0, 0.600), (r * 0.71, 0.600), (r * 0.718, 0.726)], "street_soot", sides=28, origin=(x, 0.318, 0))
        for k in range(3):
            a = k * 2.094 + 0.4
            p.box((x + r * 0.95 * math.cos(a) - 0.016, 0.318 + r * 0.95 * math.sin(a) - 0.014, 0.722), (x + r * 0.95 * math.cos(a) + 0.016, 0.318 + r * 0.95 * math.sin(a) + 0.014, 0.752), "street_clay_stove", bevel=0.008, segments=3)
        spots = [(x + 0.055 * math.sqrt(p.rng.random()) * math.cos(a), 0.318 + 0.055 * math.sqrt(p.rng.random()) * math.sin(a), 0.612 + p.rng.uniform(0, 0.02)) for a in [p.rng.uniform(0, 6.28) for _ in range(26)]]
        pellets(p, spots, "street_soot", "ico", (0.016, 0.013, 0.012))
    arch = [(0.255, 0.355), (0.385, 0.355), (0.385, 0.455)] + [(0.320 + 0.065 * math.cos(a), 0.455 + 0.065 * math.sin(a)) for a in [k * math.pi / 10 for k in range(1, 10)]] + [(0.255, 0.455)]
    p.extrude(arch, 0.012, "street_soot", plane="yz", at=-0.350, bevel=0.0)
    p.extrude([(0.225, 0.330), (0.415, 0.330), (0.415, 0.460)] + [(0.320 + 0.095 * math.cos(a), 0.460 + 0.090 * math.sin(a)) for a in [k * math.pi / 10 for k in range(1, 10)]] + [(0.225, 0.460)], 0.030, "street_clay_stove", plane="yz", at=-0.366, bevel=0.007, holes=(arch,))
    settle(p)
    # Shelves on the back posts with jars, cups and storage tins.
    for z in (1.300, 1.620):
        bamboo(p, (-1.00, 0.445, z - 0.045), (1.00, 0.445, z - 0.045), 0.020, bend=0.003)
        p.box((-0.95, 0.300, z - 0.024), (0.95, 0.455, z), "street_wood_worn", bevel=0.004, grain="x")
        for x in (-0.90, 0.90):
            p.tube([(x, 0.315, z - 0.026), (x, 0.40, z + 0.16), (x, 0.468, z + 0.30)], 0.0035, "street_jute", sides=8)
            p.tube([(x, 0.315, z - 0.026), (x, 0.445, z - 0.070)], 0.0035, "street_jute", sides=8)
    for i, (x, goods) in enumerate(((-0.10, "biscuit"), (0.05, "toffee"), (0.20, "rusk"), (0.35, "lozenge"))):
        jar(p, x, 0.375, 1.300, 0.060, 0.200, goods, lid="street_plastic_red" if i % 2 else "steel_bare", density=0.6)
    for i, x in enumerate((0.56, 0.72)):
        p.lathe([(0.0, 0.0), (0.062, 0.0), (0.064, 0.003), (0.064, 0.150), (0.062, 0.152), (0.066, 0.153), (0.066, 0.176), (0.062, 0.180), (0.0, 0.180)], "steel_bare", sides=40, origin=(x, 0.375, 1.300), smooth=35)
    for x in (-0.84, -0.76, -0.68, -0.60, -0.52, -0.44, -0.36):
        clay_cups(p, x, 0.345, 1.300, p.rng.randint(5, 9))
    for x in (-0.80, -0.62, -0.46):
        clay_cups(p, x, 0.420, 1.300, p.rng.randint(6, 9))
    for x in (-0.80, -0.70, -0.60, 0.42, 0.52, 0.62, 0.72, 0.82):
        clay_cups(p, x, 0.370, 1.620, p.rng.randint(4, 7), r=0.041)
    for i, (x, w, h, mat) in enumerate(((-0.42, 0.20, 0.15, "steel_yellow"), (-0.18, 0.16, 0.19, "street_sign_blue"), (0.08, 0.22, 0.13, "steel_cream"))):
        p.box((x, 0.315, 1.620), (x + w, 0.440, 1.620 + h), mat, bevel=0.008, segments=3)
        p.box((x - 0.003, 0.312, 1.620 + h - 0.028), (x + w + 0.003, 0.443, 1.624 + h), mat, bevel=0.005, segments=3)
    # The counter keeps its left half clear for the serving kettle and scanned cups.
    for i, (x, goods) in enumerate(((0.42, "biscuit"), (0.58, "nut"), (0.74, "rusk"))):
        jar(p, x, -0.10, 0.900, 0.066, 0.215, goods, lid=("steel_bare", "street_plastic_red", "street_plastic_blue")[i], density=0.8)
    for i in range(3):
        for j in range(2):
            clay_cups(p, 0.07 + i * 0.080, -0.055 - j * 0.085, 0.900, (4, 6, 5, 3, 5, 4)[i * 2 + j])
    settle(p)
    # Tarpaulin wind-break, packet strips, a bulb and a dish-cloth on its nail.
    hung_cloth(p, -0.98, 0.98, 0.575, 1.99, 1.30, "street_tarp", folds=6, amp=0.012, nu=60, nv=12)
    for i, x in enumerate((0.30, 0.38, 0.46, 0.54, 0.62, 0.70)):
        sachets(p, x, -0.500, 2.10 - 0.012 * (i % 2), 5 + (i * 3) % 3, ("street_foil", "street_toffee_red", "cloth_blue", "street_toffee_yellow", "cloth_green", "street_foil")[i])
    p.tube([(0.26, -0.500, 2.137), (0.74, -0.500, 2.137)], 0.004, "iron_dark", sides=8)
    for x in (0.27, 0.73):
        p.tube([(x, -0.500, 2.137), (x, -0.545, 2.17)], 0.003, "iron_dark", sides=6)
    p.tube(flex([(-0.92, 0.46, 1.94), (-0.60, 0.30, 2.02), (-0.20, 0.02, 2.06), (-0.12, 0.0, 2.02), (-0.12, 0.0, 1.88)]), 0.0032, "plastic_black", sides=8)
    p.lathe([(0.0, 0.0), (0.010, 0.0), (0.017, -0.010), (0.018, -0.045), (0.0, -0.045)], "plastic_black", sides=20, origin=(-0.12, 0.0, 1.885))
    p.lathe([(0.013, 0.0), (0.014, -0.012), (0.027, -0.034), (0.030, -0.052), (0.026, -0.070), (0.012, -0.081), (0.0, -0.083)], "lamp_warm", sides=28, origin=(-0.12, 0.0, 1.840), smooth=80)
    p.lathe([(0.018, 0.010), (0.045, -0.002), (0.095, -0.030), (0.097, -0.033), (0.094, -0.033), (0.044, -0.005), (0.018, 0.006)], "steel_green", sides=36, origin=(-0.12, 0.0, 1.875), smooth=60)
    hung_cloth(p, 0.955, 0.965, -0.46, 1.28, 0.42, "cloth_red", folds=1, amp=0.006, nu=6, nv=10, hem=False)


@piece("kit.street.vendor_stall", replaces="NsVendorStall", note="eight empty lined trays for scanned vegetables: centres x -72 -24 24 72, y -33 (z 66) and y 6 (z 84), tilted 11 degrees")
def _(p):
    # Tarpaulin roof on four bamboo posts, tied at the corners, sagging where rain has pooled.
    F, B = 2.130, 1.950
    for x in (-0.95, 0.95):
        bamboo(p, (x, -0.50, 0.0), (x + p.rng.uniform(-0.015, 0.015), -0.50, F + 0.05), 0.034)
        bamboo(p, (x, 0.50, 0.0), (x, 0.50, B + 0.05), 0.034)
        lashing(p, (x, -0.52, F - 0.02), (0, 0, 1), 0.054, turns=6)
        lashing(p, (x, 0.48, B - 0.02), (0, 0, 1), 0.054, turns=6)
        bamboo(p, (x * 1.045, -0.62, F - 0.055), (x * 1.045, 0.60, B - 0.055), 0.018, bend=0.004)
    bamboo(p, (-1.08, -0.552, F - 0.020), (1.08, -0.552, F - 0.015), 0.022)
    bamboo(p, (-1.08, 0.448, B - 0.020), (1.08, 0.448, B - 0.020), 0.022)
    def tarp(u, v):
        x, y = -1.12 + 2.24 * u, -0.60 + 1.18 * v
        z = F + 0.022 - (F - B) * (y + 0.552) - 0.020 * 0
        sag = 0.085 * (math.sin(math.pi * min(1, max(0, v))) ** 1.2) * (0.55 + 0.45 * math.sin(math.pi * u))
        edge = min(u, 1 - u)
        ridge = 0.010 * math.sin((u - 0.5) * 46 + 3 * v) * math.exp(-8 * edge) + 0.008 * noise.noise(Vector((u * 7, v * 5, 1.0)))
        if edge < 0.05:
            z -= (0.05 - edge) * 1.1
        return (x, y, z - sag + ridge)
    p.sheet(tarp, 56, 22, "street_tarp", (2.24, 1.2), thickness=0.0018)
    def flap(u, v):  # the front edge folds down over its pole
        x, y, z = tarp(u, 0.0)
        t = min(1.0, v * 3)
        wave = 0.012 * math.sin(u * 31) + 0.010 * math.sin(u * 13 + 1)
        return (x, y - 0.028 * math.sin(t * math.pi / 2) - wave * v, z - 0.028 * (1 - math.cos(t * math.pi / 2)) - max(0.0, v - 0.33) * (0.215 + 0.018 * math.sin(u * 19)))
    p.sheet(flap, 56, 9, "street_tarp", (2.24, 0.2), thickness=0.0018)
    p.tube([flap(k / 72, 1.0) for k in range(73)], 0.0045, "street_tarp", sides=8)
    for u in (0.0, 1.0):
        p.tube([tarp(u, k / 24) for k in range(25)], 0.0045, "street_tarp", sides=8)
        s = -1 if u == 0 else 1
        for v, y in ((0.02, -0.50), (0.98, 0.50)):
            q = tarp(u, v)
            p.lathe([(0.006, 0.0), (0.012, 0.0008), (0.012, 0.003), (0.006, 0.0038)], "steel_bare", sides=16, origin=(q[0] - s * 0.02, q[1] + (0.02 if y < 0 else -0.02), q[2] + 0.018))
            p.tube(flex([q, (s * 1.03, (q[1] + y) / 2, q[2] - 0.09), (s * 0.985, y, 1.80 if y < 0 else 1.66)]), 0.003, "street_jute", sides=8)
            lashing(p, (s * 0.95, y, 1.80 if y < 0 else 1.66), (0, 0, 1), 0.036, turns=3)
    settle(p)
    # Stepped trestle.
    for x in (-0.93, -0.31, 0.31, 0.93):
        for y, h in ((-0.46, 0.530), (-0.10, 0.700), (0.26, 0.772)):
            p.box((x - 0.024, y - 0.022, 0.0), (x + 0.024, y + 0.022, h), "street_wood_worn", bevel=0.004, grain="z")
        for a, c in (((-0.505, 0.520), (-0.145, 0.590)), ((-0.125, 0.698), (0.275, 0.776))):  # a bearer under each tray row
            bar(p, (x + 0.036, *a), (x + 0.036, *c), 0.024, 0.050, "street_wood_worn", bevel=0.003)
        p.box((x - 0.012, -0.44, 0.18), (x + 0.012, 0.24, 0.225), "street_wood_worn", bevel=0.003, grain="y")
    for y, z in ((-0.46, 0.22), (0.26, 0.22), (0.26, 0.60)):
        p.box((-0.95, y + 0.022, z), (0.95, y + 0.040, z + 0.055), "street_wood_worn", bevel=0.003, grain="x")
    # Two rows of trays, tilted to the street, lined with sacking.
    for row, (yc, zc) in enumerate(((-0.330, 0.632), (0.060, 0.812))):
        for i in range(4):
            xc = -0.72 + i * 0.48
            w, d, h, t = 0.466, 0.372, 0.092 + 0.004 * (i % 2), 0.013
            m = "street_wood_worn" if (i + row) % 3 else "wood_pale"
            made = [p.box((-w / 2, -d / 2, 0), (w / 2, -d / 2 + t, h * 0.86), m, bevel=0.003, grain="x"), p.box((-w / 2, d / 2 - t, 0), (w / 2, d / 2, h), m, bevel=0.003, grain="x")]
            for s in (-1, 1):
                a, b = sorted((s * w / 2, s * (w / 2 - t)))
                made.append(p.box((a, -d / 2 + t, 0.0), (b, d / 2 - t, h * 0.93), m, bevel=0.003, grain="y"))
                made.append(p.box((s * (w / 2 - t - 0.018) - 0.016, -d / 2 + t, 0.004), (s * (w / 2 - t - 0.018) + 0.016, -d / 2 + t + 0.018, h * 0.80), m, bevel=0.002, grain="z"))
            for k in range(4):
                y = -d / 2 + t + 0.002 + k * 0.0865
                made.append(p.box((-w / 2 + t, y, 0.002), (w / 2 - t, y + 0.080, 0.012), m, bevel=0.002, grain="x"))
            seed = p.rng.uniform(0, 20)
            def lining(u, v, w=w, d=d, h=h, seed=seed):
                a, b = 2 * u - 1, 2 * v - 1
                wall = max(abs(a), abs(b)) ** 9
                q = noise.noise(Vector((u * 6 + seed, v * 6, 0))) * 0.010
                over = 0.010 * noise.noise(Vector((math.atan2(b, a) * 2.4, seed, 3)))
                return (a * (w / 2 - t - 0.006), b * (d / 2 - t - 0.006), 0.018 + q * (1 - wall) + wall * (h - 0.014 + over))
            made.append(p.sheet(lining, 20, 16, "street_jute", (w, d), thickness=0.0015))
            put(made, Matrix.Translation((xc, yc, zc)) @ Matrix.Rotation(math.radians(p.rng.uniform(-0.7, 0.7)), 4, "Z") @ Matrix.Rotation(math.radians(11), 4, "X") @ Matrix.Translation((0, 0, -h / 2)))
            settle(p)
            # A blank price card on a split cane.
            if (i + row) % 2 == 0:
                top = Vector((xc + 0.15, yc + 0.165, zc + 0.20))
                p.tube([(top.x, top.y, zc + 0.03), tuple(top)], 0.0028, "street_bamboo", sides=6)
                p.box((top.x - 0.050, top.y - 0.0045, top.z - 0.045), (top.x + 0.050, top.y - 0.0025, top.z + 0.025), "sign_face", bevel=0.0005, rot=(-8, p.rng.uniform(-6, 6), 0))
    settle(p)
    # Sacking skirt, tacked under the front trays.
    hung_cloth(p, -0.955, 0.955, -0.520, 0.530, 0.460, "street_jute", folds=11, amp=0.014, nu=88, nv=8)
    p.box((-0.965, -0.512, 0.500), (0.965, -0.488, 0.540), "street_wood_worn", bevel=0.003, grain="x")
    # Beam balance hanging from the front pole.
    cx, cy, zb = 0.60, -0.44, 1.60
    p.tube([(cx, -0.552, F - 0.04), (cx, -0.50, 1.95), (cx, cy, 1.70)], 0.003, "street_jute", sides=8)
    p.extrude([(cx - 0.012, zb), (cx + 0.012, zb), (cx + 0.006, zb + 0.10), (cx - 0.006, zb + 0.10)], 0.012, "iron_dark", at=cy - 0.006, bevel=0.002)
    beam = [(-0.19, 0.006), (-0.17, 0.014), (0.0, 0.022), (0.17, 0.014), (0.19, 0.006), (0.19, -0.002), (0.0, -0.010), (-0.19, -0.002)]
    p.extrude([(cx + a, zb + b) for a, b in beam], 0.010, "iron_dark", at=cy - 0.005, bevel=0.002)
    for s in (-1, 1):
        hook = Vector((cx + s * 0.183, cy, zb))
        zp = 1.235 + s * 0.004
        for k in range(3):
            a = math.radians(90 + 120 * k)
            p.tube([tuple(hook), (hook.x + 0.095 * math.cos(a), cy + 0.095 * math.sin(a), zp + 0.018)], 0.0016, "steel_bare", sides=6)
        p.lathe([(0.0, 0.0), (0.050, 0.002), (0.085, 0.011), (0.100, 0.020), (0.102, 0.020), (0.087, 0.008), (0.050, -0.001), (0.0, -0.003)], "brass", sides=40, origin=(hook.x, cy, zp), smooth=70)
    for k, (r, h) in enumerate(((0.020, 0.032), (0.016, 0.025), (0.012, 0.019))):
        p.lathe([(0.0, 0.0), (r, 0.0), (r * 1.02, h * 0.1), (r * 0.98, h * 0.8), (r * 0.6, h * 0.88), (r * 0.5, h), (0.0, h)], "iron_dark", sides=20, origin=(cx - 0.183 + 0.034 * math.cos(k * 2.1), cy + 0.034 * math.sin(k * 2.1), 1.234))
    # Carrier bags on the post, a rolled mat and a folded sack for sitting.
    p.tube(flex([(-0.95, -0.542, 1.52), (-0.97, -0.565, 1.44), (-0.95, -0.575, 1.36)]), 0.003, "street_jute", sides=8)
    for k in range(3):
        hung_cloth(p, -1.03 + 0.012 * k, -0.86 + 0.010 * k, -0.572 - 0.013 * k, 1.38 - 0.01 * k, 0.36, ("cloth", "street_jute", "cloth_blue")[k], folds=1.5, amp=0.010, nu=16, nv=12, phase=k)


# ------------------------------------------------------------ carts
def spoked_wheel(p, centre, radius, width, spokes, wood, tyre="iron_dark", hub=0.055):
    """A wooden cart wheel turning about Y: felloe rim in segments, turned spokes, banded hub, shrunk-on iron tyre."""
    made = []
    rim = [(radius - 0.050, -width / 2 + 0.004), (radius - 0.010, -width / 2), (radius - 0.0095, width / 2), (radius - 0.050, width / 2 - 0.004), (radius - 0.050, -width / 2 + 0.004)]
    made.append(p.lathe(rim, wood, sides=48, smooth=35))
    made.append(p.lathe([(radius - 0.010, -width / 2 - 0.002), (radius - 0.001, -width / 2 - 0.002), (radius, -width / 2 + 0.002), (radius, width / 2 - 0.002), (radius - 0.001, width / 2 + 0.002), (radius - 0.010, width / 2 + 0.002), (radius - 0.010, -width / 2 - 0.002)], tyre, sides=64, smooth=35))
    made.append(p.lathe([(0.0, -0.062), (0.022, -0.062), (0.024, -0.058), (hub * 0.74, -0.056), (hub * 0.80, -0.045), (hub, -0.026), (hub, 0.026), (hub * 0.80, 0.045), (hub * 0.74, 0.056), (0.0, 0.056)], wood, sides=32, smooth=40))
    for z in (-0.049, 0.043):
        made.append(p.lathe([(hub * 0.76, z), (hub * 0.86, z + 0.001), (hub * 0.86, z + 0.010), (hub * 0.76, z + 0.012)], tyre, sides=32))
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        x, y = math.cos(a), math.sin(a)
        r0, r1 = hub * 0.92, radius - 0.046
        ob = p.lathe([(0.013, 0.0), (0.0145, 0.03), (0.011, (r1 - r0) * 0.5), (0.0125, (r1 - r0) * 0.86), (0.012, r1 - r0)], wood, sides=10, smooth=60)
        made.append(put(ob, aim((x * r0, y * r0, 0), (x * r1, y * r1, 0))))
    for k in range(spokes // 2):  # felloe joints
        a = 2 * math.pi * (k + 0.5) / (spokes // 2)
        ob = p.box((radius - 0.049, -0.0012, -width / 2 - 0.0002), (radius - 0.011, 0.0012, width / 2 + 0.0002), "street_soot", bevel=0.0)
        made.append(put(ob, Matrix.Rotation(a, 4, "Z")))
    return put(made, Matrix.Translation(Vector(centre)) @ Matrix.Rotation(math.radians(90), 4, "X"))


@piece("kit.street.handcart", replaces="AddHandcart", note="pivot under the deck centre as the emitter: x -150 to +90; deck top 60 left clear for crates")
def _(p):
    wood, worn = "street_wood_blue", "street_wood_worn"
    # Deck planks with gaps, uneven ends, one unpainted replacement.
    y = -0.450
    for i in range(8):
        w = 0.1085
        a, b = -0.895 + p.rng.uniform(-0.004, 0.012), 0.895 + p.rng.uniform(-0.012, 0.004)
        p.box((a, y, 0.570), (b, y + w, 0.600 - (0.002 if i % 3 == 1 else 0.0)), worn if i == 5 else wood, bevel=0.004, segments=3, grain="x")
        for x in (-0.76, -0.26, 0.26, 0.76):
            for dy in (0.03, 0.078):
                p.cylinder((x + p.rng.uniform(-0.004, 0.004), y + dy, 0.5975), (x, y + dy, 0.6008), 0.0055, "iron_dark", sides=10, bevel=0.0008)
        y += w + 0.0046
    for x in (-0.76, -0.26, 0.26, 0.76):
        p.box((x - 0.035, -0.440, 0.512), (x + 0.035, 0.440, 0.569), worn, bevel=0.005, grain="y")
    for x in (-0.905, 0.893):
        p.box((x, -0.450, 0.520), (x + 0.012, 0.450, 0.594), "iron_dark", bevel=0.002, grain="y")
    settle(p)
    # Long shafts under the deck that become the pulling handles.
    for s in (-1, 1):
        rings = []
        for k in range(33):
            x = 0.86 - 2.36 * k / 32
            grip = max(0.0, min(1.0, (-0.92 - x) / 0.22))
            z = 0.478 + 0.112 * max(0.0, min(1.0, (-0.70 - x) / 0.75)) ** 1.5
            hy, hz = 0.030 - 0.009 * grip, 0.034 - 0.013 * grip
            n = 0.30 + 0.70 * grip
            rings.append([(x, s * 0.27 + hy * math.copysign(abs(math.cos(a)) ** n, math.cos(a)), z + hz * math.copysign(abs(math.sin(a)) ** n, math.sin(a))) for a in [2 * math.pi * (i + 0.5) / 16 for i in range(16)]])
        loft(p, rings, worn, caps=(True, True), smooth=40)
        for x in (-0.76, -0.26, 0.26, 0.76):
            p.cylinder((x, s * 0.27, 0.436), (x, s * 0.27, 0.448), 0.012, "steel_bare", sides=6)
    p.cylinder((-1.30, -0.275, 0.560), (-1.30, 0.275, 0.560), 0.017, worn, sides=20)
    for s in (-1, 1):
        lashing(p, (-1.30, s * 0.262, 0.560), (0, 1, 0.0), 0.020, turns=4)
        put(lashing(p, (-1.41, s * 0.27, 0.578), (1, 0, -0.12), 0.022, turns=9, rope=0.0032, pitch=2.05), Matrix.Identity(4))
    # Axle, its bolster and iron clips; wheels 60 across.
    p.box((-0.050, -0.415, 0.345), (0.050, 0.415, 0.444), worn, bevel=0.007, segments=3, grain="y")
    p.cylinder((0, -0.522, 0.302), (0, 0.522, 0.302), 0.019, "iron_dark", sides=20)
    for s in (-1, 1):
        p.box((-0.036, s * 0.30 - 0.022, 0.276), (0.036, s * 0.30 + 0.022, 0.348), "iron_dark", bevel=0.005)
        for x in (-0.027, 0.027):
            p.cylinder((x, s * 0.36, 0.33), (x, s * 0.36, 0.47), 0.007, "steel_bare", sides=8)
        settle(p)
        spoked_wheel(p, (0, s * 0.470, 0.300), 0.300, 0.046, 12, wood)
        p.cylinder((0, s * 0.512, 0.302), (0, s * 0.520, 0.302), 0.030, "steel_bare", sides=6, bevel=0.002)
        bar(p, (0.045, s * 0.20, 0.37), (0.62, s * 0.20, 0.512), 0.030, 0.022, "iron_dark")
        bar(p, (-0.045, s * 0.20, 0.37), (-0.62, s * 0.20, 0.512), 0.030, 0.022, "iron_dark")
    settle(p)
    # Hinged prop leg that keeps the deck level when parked, and a rope hung under the tail.
    for s in (-1, 1):
        bar(p, (-0.80, s * 0.20, 0.0), (-0.70, s * 0.20, 0.50), 0.042, 0.032, worn, bevel=0.004)
    p.box((-0.795, -0.20, 0.17), (-0.755, 0.20, 0.20), worn, bevel=0.004, grain="y")
    p.cylinder((-0.702, -0.24, 0.492), (-0.702, 0.24, 0.492), 0.007, "steel_bare", sides=10)
    for k in range(4):
        pts = [(0.70 + 0.012 * k, 0.10 * math.cos(t) + 0.02 * k, 0.40 - 0.10 * (1 - math.sin(t)) * 1.0 + 0.012 * k) for t in [j * math.pi / 14 for j in range(28)]]
        p.tube(pts, 0.006, "street_jute", sides=8, closed=True)
    lashing(p, (0.72, 0.03, 0.50), (1, 0, 0), 0.030, turns=3, rope=0.005)


@piece("kit.street.vendor_cart", replaces="PerfectWorldVendorCart parts", note="90 x 124 x 84 collision box; the seller stands on the +Y side at the rail, wheels roll along X")
def _(p):
    """A puffed-rice snack cart: tray of tins and jars on a small four-wheeled frame."""
    wood, worn = "steel_green", "street_wood_worn"
    for x in (-0.395, 0.395):
        for y in (-0.255, 0.255):
            p.box((x - 0.021, y - 0.021, 0.105), (x + 0.021, y + 0.021, 0.640), worn, bevel=0.004, grain="z")
            p.box((x - 0.025, y - 0.027, 0.105), (x + 0.025, y + 0.027, 0.185), "iron_dark", bevel=0.003)
        p.box((x - 0.016, -0.234, 0.560), (x + 0.016, 0.234, 0.636), worn, bevel=0.003, grain="y")
        p.box((x - 0.014, -0.234, 0.225), (x + 0.014, 0.234, 0.265), worn, bevel=0.003, grain="y")
    for y in (-0.255, 0.255):
        p.box((-0.374, y - 0.014, 0.225), (0.374, y + 0.014, 0.265), worn, bevel=0.003, grain="x")
        p.box((-0.374, y - 0.015, 0.545), (0.374, y + 0.015, 0.637), "paint_shutter", bevel=0.004, grain="x")
        bar(p, (-0.37, y, 0.28), (-0.14, y, 0.545), 0.026, 0.014, worn)
        bar(p, (0.37, y, 0.28), (0.14, y, 0.545), 0.026, 0.014, worn)
    for i in range(5):
        y = -0.225 + i * 0.092
        p.box((-0.41, y, 0.266), (0.41, y + 0.080, 0.280), worn, bevel=0.003, grain="x")
    for s in (-1, 1):
        for x in (-0.285, 0.285):
            settle(p)
            spoked_wheel(p, (x, s * 0.305, 0.150), 0.150, 0.030, 8, "paint_shutter", tyre="rubber", hub=0.034)
            p.cylinder((x, s * 0.262, 0.150), (x, s * 0.355, 0.150), 0.009, "steel_bare", sides=12)
        p.box((-0.415, s * 0.255 - 0.012, 0.128), (0.415, s * 0.255 + 0.012, 0.172), "iron_dark", bevel=0.003, grain="x")
    settle(p)
    # Deck and tray with a lip.
    for i in range(6):
        y = -0.325 + i * 0.1092
        p.box((-0.445, y, 0.640), (0.445, y + 0.104, 0.664), worn, bevel=0.004, grain="x")
    for y0, y1 in ((-0.332, -0.316), (0.316, 0.332)):
        p.box((-0.450, y0, 0.640), (0.450, y1, 0.728), "paint_shutter", bevel=0.004, grain="x")
    for x0, x1 in ((-0.450, -0.434), (0.434, 0.450)):
        p.box((x0, -0.316, 0.641), (x1, 0.316, 0.727), "paint_shutter", bevel=0.004, grain="y")
    # Push rail on the seller's side.
    rail = [(-0.36, 0.30, 0.60)] + flex([(-0.36, 0.36, 0.61), (-0.36, 0.52, 0.70), (-0.355, 0.585, 0.775), (-0.33, 0.600, 0.800), (-0.28, 0.602, 0.803)])
    rail += [(-x, y, z) for x, y, z in rail[::-1]]
    p.tube(rail, 0.013, "steel_bare", sides=16)
    p.tube([(-0.20, 0.602, 0.803), (0.20, 0.602, 0.803)], 0.0175, "rubber", sides=16)
    settle(p)
    # Central tin of puffed rice under a rolled cloth edge, six jars, a mixing tin, paper cones.
    p.lathe([(0.0, 0.664), (0.145, 0.664), (0.150, 0.668), (0.156, 0.795), (0.160, 0.800), (0.160, 0.804), (0.153, 0.803), (0.146, 0.672), (0.0, 0.670)], "steel_bare", sides=48, origin=(-0.06, 0.02, 0), smooth=40)
    mound = lambda x, y: 0.790 + 0.052 * max(0.0, 1 - (math.hypot(x, y) / 0.150) ** 2) + 0.006 * noise.noise(Vector((x * 30, y * 30, 2)))
    p.lathe([(0.150, 0.786), (0.120, 0.803), (0.085, 0.820), (0.045, 0.834), (0.0, 0.838)], "street_grain", sides=28, origin=(-0.06, 0.02, 0), smooth=80)
    spots = [(x - 0.06, y + 0.02, mound(x, y) + p.rng.uniform(0.0, 0.004)) for x, y in packed(p, 0.147, 0.0125) if math.hypot(x, y) < 0.146]
    pellets(p, spots, "street_paper_white", "ico", (0.0100, 0.0056, 0.0054))
    for i, (x, y, goods) in enumerate(((-0.375, -0.24, "nut"), (-0.265, -0.245, "lozenge"), (-0.155, -0.250, "nut"), (-0.375, -0.12, "rusk"), (-0.375, 0.0, "toffee"), (-0.375, 0.12, "nut"))):
        jar(p, x, y, 0.664, 0.048, 0.150, goods, lid=("street_plastic_red", "steel_bare", "street_plastic_blue")[i % 3])
    p.lathe([(0.0, 0.664), (0.060, 0.664), (0.066, 0.668), (0.070, 0.775), (0.072, 0.778), (0.068, 0.776), (0.063, 0.671), (0.0, 0.669)], "steel_bare", sides=36, origin=(0.225, 0.13, 0), smooth=40)
    p.tube([(0.20, 0.10, 0.690), (0.262, 0.175, 0.835)], 0.0045, "steel_bare", sides=10)
    for i in range(7):  # paper cones laid in a nest on their side
        x = 0.16 + 0.021 * i
        cone = p.lathe([(0.004, 0.0), (0.030, 0.105), (0.0295, 0.105), (0.003, 0.002)], ("street_paper_yellow", "street_paper_white")[i % 2], sides=18, smooth=70)
        put(cone, aim((x, -0.135, 0.690 + 0.001 * i), (x + 0.075, -0.145, 0.697 + 0.001 * i)))
    p.box((0.130, -0.275, 0.664), (0.330, -0.205, 0.690), "steel_cream", bevel=0.006, segments=3)
    p.box((0.15, 0.225, 0.664), (0.40, 0.300, 0.684), "cloth_red", bevel=0.008, segments=4)
    p.box((0.16, 0.228, 0.6845), (0.395, 0.296, 0.700), "cloth_red", bevel=0.007, segments=4)
    settle(p)
    # Water bottle crate and a folded sack on the lower shelf, blank name board on the street side.
    put(sack(p, 0.44, 0.31, 0.13, seed=2), Matrix.Translation((-0.13, 0.0, 0.281)))
    for i in range(3):
        p.lathe([(0.0, 0.0), (0.034, 0.0), (0.038, 0.006), (0.038, 0.130), (0.034, 0.142), (0.038, 0.154), (0.030, 0.190), (0.014, 0.206), (0.014, 0.214), (0.0, 0.214)], "plastic_white", sides=28, origin=(0.20 + 0.075 * i, -0.11 + 0.05 * (i % 2), 0.281), smooth=50)
        p.lathe([(0.0, 0.232), (0.016, 0.232), (0.017, 0.229), (0.017, 0.212), (0.0, 0.212)], "street_plastic_blue", sides=20, origin=(0.20 + 0.075 * i, -0.11 + 0.05 * (i % 2), 0.281))
    p.box((-0.33, -0.285, 0.440), (0.33, -0.271, 0.630), "sign_face", bevel=0.003)
    for x in (-0.31, 0.31):
        for z in (0.46, 0.61):
            bolt(p, (x, -0.285, z), "-y", r=0.006, h=0.004)


# ------------------------------------------------------------ sacks and jars
def outline(a, b, power, n, off=0.0):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        x, y = a * math.copysign(abs(c) ** (2 / power), c), b * math.copysign(abs(s) ** (2 / power), s)
        k = 1 + off / max(1e-6, math.hypot(x, y))
        out.append((x * k, y * k))
    return out


@piece("kit.street.goods_sack_open")
def _(p):
    """An open jute sack, rim rolled down twice, heaped with chick-peas. 60 x 40 x 30."""
    n, rings = 96, []
    levels = [(0.0, 0.78), (0.005, 0.90), (0.020, 0.965), (0.045, 0.995), (0.070, 1.0), (0.095, 0.998), (0.120, 0.985), (0.145, 0.965), (0.165, 0.945), (0.185, 0.930), (0.205, 0.918), (0.222, 0.91)]
    def crease(x, y, z):
        """Slack cloth: soft bulges low down, vertical pleats gathered under the rolled rim, a horizontal ruck or two."""
        a, up = math.atan2(y / 0.19, x / 0.29), z / 0.225
        pleat = 0.0075 * up ** 1.3 * (math.sin(13 * a + 2.0 * math.sin(3 * a)) * 0.7 + math.sin(23 * a + 1.0) * 0.4)
        belly = 0.013 * noise.noise(Vector((x * 8, y * 8, z * 9)))
        ruck = 0.006 * math.sin(z * 95 + 2.4 * math.sin(2 * a + 1)) * max(0.0, noise.noise(Vector((x * 6, y * 6, 5.0))) + 0.25)
        return pleat + belly + ruck
    wobble = lambda x, y: 0.012 * noise.noise(Vector((x * 5.5, y * 5.5, 4)))
    for z, k in levels:
        ring = []
        for x, y in outline(0.284 * k, 0.186 * k, 2.7, n):
            f = 1 + (crease(x, y, z) if z > 0.003 else 0) / math.hypot(x, y)
            ring.append((x * f, y * f, max(0.0, z + wobble(x, y) * (z / 0.225) ** 2)))
        rings.append(ring)
    # Roll: up, out, down and back under itself, tighter in some places than others.
    for k in range(1, 15):
        t = math.radians(k * 24)
        ring = []
        for x, y in outline(0.284 * 0.91, 0.186 * 0.91, 2.7, n):
            w = 1 + 0.42 * noise.noise(Vector((x * 9, y * 9, 8.0))) + 0.10 * math.sin(31 * math.atan2(y, x) + 1.5 * k / 14)
            rr = (0.0195 - 0.0007 * k) * w
            f = 1 + (0.0175 - rr * math.cos(t) + crease(x, y, 0.222) * 0.7) / math.hypot(x, y)
            ring.append((x * f, y * f, 0.232 + rr * math.sin(t) + wobble(x, y)))
        rings.append(ring)
    loft(p, rings, "street_jute", caps=(True, False), thick=0.0022, smooth=75)
    # Sewn side seams.
    for s in (-1, 1):
        seam = []
        for z, k in levels[2:-1]:
            x = s * 0.284 * k
            seam.append((x + s * (crease(x, 0.0, z) + 0.0015), 0.004 * math.sin(z * 60), z + wobble(x, 0.0) * (z / 0.225) ** 2))
        p.tube(flex(seam, 4), 0.0032, "street_jute", sides=8)
    # The heap.
    def top(x, y):
        k = min(1.0, (abs(x / 0.258) ** 3 + abs(y / 0.165) ** 3) ** (1 / 3))
        return 0.232 + 0.060 * (1 - k ** 2.2) + 0.004 * noise.noise(Vector((x * 14, y * 14, 0)))
    skin = [[(x * k, y * k, top(x * k, y * k) - 0.004) for x, y in outline(0.258, 0.162, 3.0, 40)] for k in (1.0, 0.85, 0.68, 0.5, 0.32, 0.15, 0.03)]
    loft(p, skin, "street_biscuit", caps=(False, True), smooth=80)
    spots = [(x, y, top(x, y) + p.rng.uniform(-0.002, 0.002)) for x, y in packed(p, 0.262, 0.0138) if (abs(x / 0.255) ** 3 + abs(y / 0.162) ** 3) < 1]
    pellets(p, spots, "street_grain", "ico", (0.0078, 0.0072, 0.0068))


@piece("kit.street.goods_sack_stack", replaces="asset.lane.furniture.sack_stack", note="60 x 50 x 70, as the interior kit's footprint")
def _(p):
    """Four full sacks laid flat, each settled into the one below."""
    z = 0.0
    for k, (yaw, dx, dy) in enumerate(((1.0, 0.0, 0.0), (-2.0, 0.006, -0.006), (1.6, -0.006, 0.006), (-3.0, 0.004, 0.002))):
        put(sack(p, 0.590, 0.470 - 0.006 * k, 0.196, seed=1 + k % 2, turn=k > 1), Matrix.Translation((dx, dy, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z"))
        settle(p)
        z += 0.168


@piece("kit.street.jar_row_60")
def _(p):
    """Four snack jars in a row, 62 x 14 x 24."""
    lids = ("street_plastic_red", "steel_bare", "street_plastic_blue", "street_plastic_red")
    for i, goods in enumerate(("biscuit", "toffee", "rusk", "lozenge")):
        jar(p, -0.240 + i * 0.160, 0.0, 0.0, 0.069, 0.238, goods, lid=lids[i])
