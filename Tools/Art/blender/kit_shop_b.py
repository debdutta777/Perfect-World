"""Club hall and household furniture: benches, tables, chairs, the carrom corner, the stage and its boards."""
import math

from mathutils import Matrix

from kit_shop import TAU, Bulk, ball, book, cloth, drawer, folded, notebooks, panelled, planks, scissors, table_frame, tumbler, wob
from pwkit import piece


@piece("kit.shop.bench_hall", replaces="asset.lane.furniture.bench_hall")
def _(p):
    """240 x 45, seat 45. Three boards on three splayed trestles, tied by one long stretcher."""
    b = Bulk(p)
    planks(b, -1.20, 1.20, -0.225, 0.225, 0.412, 0.450, 3, "teak", gap=0.007, bev=0.006, mended=2, mend="wood_pale")
    for x in (-1.0, 0.0, 1.0):
        b.box((x - 0.030, -0.205, 0.350), (x + 0.030, 0.205, 0.412), "wood_dark", 0.005, grain="y")
        for s in (-1, 1):
            b.box((x - 0.024, s * 0.150 - 0.026, 0), (x + 0.024, s * 0.150 + 0.026, 0.352), "wood_dark", 0.004, grain="z", foot=(0, s * 0.045, 0.9))
            for y in (0.055, 0.17):
                b.rev((x, s * y, 0.4485), [(0, 0), (0.008, 0), (0.0075, 0.0014), (0.004, 0.0024), (0, 0.0026)], "iron_dark", 12)
        b.box((x - 0.013, -0.170, 0.135), (x + 0.013, 0.170, 0.180), "wood_dark", 0.004, grain="y")
        b.box((x - 0.020, -0.022, 0.158), (x + 0.020, 0.022, 0.166), "wood_dark", 0.002)
    b.box((-1.10, -0.014, 0.137), (1.10, 0.014, 0.177), "wood_dark", 0.004, grain="x")
    for s in (-1, 1):
        b.box((s * 1.045 - 0.007, -0.0185, 0.128), (s * 1.045 + 0.007, 0.0185, 0.196), "teak", 0.002, (0, s * 5, 0))
        b.strut((s * 0.99, 0, 0.215), (s * 0.70, 0, 0.408), 0.034, 0.022, "wood_dark")
    b.done()


@piece("kit.shop.stool_wood", replaces="asset.lane.furniture.stool_wood")
def _(p):
    """40 x 40 x 48, the household size. Dished board seat, wedged tenons, two levels of rungs."""
    b = Bulk(p)
    planks(b, -0.20, 0.20, -0.20, 0.20, 0.448, 0.480, 2, "teak", gap=0.0012, bev=0.007)
    h = 0.132
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * h - 0.019, sy * h - 0.019, 0), (sx * h + 0.019, sy * h + 0.019, 0.449), "wood_dark", 0.004, grain="z", foot=(sx * 0.046, sy * 0.046, 0.82))
            b.box((sx * h - 0.013, sy * h - 0.013, 0.47), (sx * h + 0.013, sy * h + 0.013, 0.4808), "wood_dark", 0.001)
            b.box((sx * h - 0.0135, sy * h - 0.0012, 0.471), (sx * h + 0.0135, sy * h + 0.0012, 0.4812), "shop_pine", 0.0004)
    for s in (-1, 1):
        for z, q in ((0.135, 0.032), (0.300, 0.016)):
            y = s * (h + q)
            b.box((-h - q, y - 0.009, z - 0.016), (h + q, y + 0.009, z + 0.016), "wood_dark", 0.003, grain="x")
            z -= 0.045
            q += 0.004
            b.box((s * (h + q) - 0.009, -h - q, z - 0.016), (s * (h + q) + 0.009, h + q, z + 0.016), "wood_dark", 0.003, grain="y")
        b.box((-0.125, s * 0.128 - 0.010, 0.398), (0.125, s * 0.128 + 0.010, 0.449), "wood_dark", 0.003, grain="x")
        b.box((s * 0.128 - 0.010, -0.120, 0.398), (s * 0.128 + 0.010, 0.120, 0.449), "wood_dark", 0.003, grain="y")
    b.done()


@piece("kit.shop.table_wood", replaces="asset.lane.furniture.table_wood")
def _(p):
    """90 x 60 x 75, the household size. Boarded top with cleated ends, one drawer in the front apron."""
    b = Bulk(p)
    planks(b, -0.405, 0.405, -0.30, 0.30, 0.722, 0.750, 4, "teak", bev=0.004)
    for s in (-1, 1):
        lo, hi = sorted((s * 0.4065, s * 0.450))
        b.box((lo, -0.3005, 0.7215), (hi, 0.3005, 0.7505), "teak", 0.005, grain="y")
        for y in (-0.2, 0.0, 0.2):
            b.rev((s * 0.428, y, 0.7495), [(0, 0), (0.0045, 0), (0.0045, 0.0012), (0, 0.0014)], "wood_dark", 10)
    table_frame(b, 0.86, 0.56, 0.722, 0.050, "wood_dark", inset=0.02, apron=0.105)
    drawer(b, -0.19, 0.19, 0.628, 0.712, -0.251, "teak", panel=False)
    b.done()


@piece("kit.shop.chair_wood", replaces="asset.lane.furniture.chair_wood")
def _(p):
    """40 x 40, seat 46, back 88. A committee-room chair: woven cane seat in a frame, raked back with three splats."""
    b = Bulk(p)
    for sx in (-1, 1):
        x = sx * 0.172
        b.box((x - 0.017, -0.187, 0), (x + 0.017, -0.153, 0.436), "wood_dark", 0.004, grain="z", foot=(0, 0, 0.72))
        b.box((x - 0.016, 0.140, 0), (x + 0.016, 0.176, 0.46), "wood_dark", 0.004, grain="z", foot=(0, 0.018, 0.8))
        b.box((x - 0.015, 0.142, 0.455), (x + 0.015, 0.172, 0.875), "wood_dark", 0.005, (-3.2, 0, 0), (x, 0.157, 0.455), grain="z")
        b.box((x - 0.009, -0.160, 0.195), (x + 0.009, 0.165, 0.222), "wood_dark", 0.003, grain="y")
        b.box((x - 0.010, -0.160, 0.375), (x + 0.010, 0.150, 0.432), "wood_dark", 0.003, grain="y")
        lo, hi = sorted((sx * 0.136, sx * 0.199))
        b.box((lo, -0.199, 0.432), (hi, 0.186, 0.460), "teak", 0.007, grain="y")
    for lo, hi, m in ((-0.200, -0.140, "teak"), (0.128, 0.186, "teak")):
        b.box((-0.137, lo, 0.4322), (0.137, hi, 0.4602), m, 0.007, grain="x")
    b.box((-0.156, -0.182, 0.375), (0.156, -0.162, 0.432), "wood_dark", 0.003, grain="x")
    b.box((-0.165, 0.146, 0.375), (0.165, 0.164, 0.432), "wood_dark", 0.003, grain="x")
    b.box((-0.165, -0.009, 0.199), (0.165, 0.009, 0.219), "wood_dark", 0.003, grain="x")
    # Cane: a hexagonal feel from three directions of paired strands, over a pale underlay that keeps it opaque in the distance.
    sag = lambda x, y: 0.4545 - 0.009 * math.cos(min(1, abs(x) / 0.137) * math.pi / 2) * math.cos(min(1, abs(y + 0.006) / 0.134) * math.pi / 2)
    for i in range(23):
        t = -0.132 + i * 0.012
        b.rod([(t, -0.140 + k * 0.067, sag(t, -0.140 + k * 0.067)) for k in range(5)], 0.0013, "shop_mat", 5)
        b.rod([(-0.137 + k * 0.0685, t - 0.006, sag(-0.137 + k * 0.0685, t - 0.006) + 0.0018) for k in range(5)], 0.0013, "shop_mat", 5)
    for i in range(-12, 13):
        for d in (-1, 1):
            pts = [(q, d * q + i * 0.0215) for q in (-0.136 + 0.272 * k / 12 for k in range(13))]
            pts = [(x, y - 0.006) for x, y in pts if abs(y) < 0.134]
            if len(pts) > 1:
                b.rod([(x, y, sag(x, y) + 0.0035 + 0.0006 * d) for x, y in pts], 0.0011, "shop_mat", 4)
    # The back leans with the posts: work in their frame.
    b.at(0, 0.157, 0.455, -3.2)
    b.box((-0.160, -0.012, 0.335), (0.160, 0.012, 0.418), "teak", 0.008, grain="x")
    b.box((-0.158, -0.010, 0.095), (0.158, 0.010, 0.135), "wood_dark", 0.004, grain="x")
    for x in (-0.085, 0, 0.085):
        b.box((x - 0.022, -0.005, 0.13), (x + 0.022, 0.005, 0.34), "teak", 0.003, grain="z")
    b.at()
    b.done()


@piece("kit.shop.papers", replaces="asset.lane.furniture.papers")
def _(p):
    """120 x 50 x 3. The committee's papers: an open register, minute sheets, a tied file, a pen and spectacles."""
    b, rng = Bulk(p), p.rng
    b.box((-0.215, -0.165, 0), (0.215, 0.165, 0.0025), "shop_book_red", 0.001)
    for s in (-1, 1):
        rings = []
        for k in range(9):
            t = k / 8
            x = s * (0.003 + 0.200 * t)
            z = 0.003 + 0.017 * math.sin(min(1.0, t * 1.35 + 0.18) * math.pi) ** 0.8 * (1 - 0.35 * t) + 0.004
            ring = [(x, -0.155, 0.0025), (x, 0.155, 0.0025), (x, 0.155, z), (x, -0.155, z)]
            rings.append(ring)
        b.loft(rings if s > 0 else rings[::-1], "shop_paper")
        for i in range(10):  # ruled lines following the page's curve
            pts = [(r[2][0], 0.120 - i * 0.026, r[2][2] + 0.0002) for r in rings[1:8]]
            b.rod(pts, 0.0004, "shop_book_blue", 4)
    for i in range(7):
        m = ("shop_paper", "shop_paper", "shop_paper_blue", "shop_paper", "shop_paper_pink")[i % 5]
        cx, cy = -0.42 + rng.uniform(-0.05, 0.05), rng.uniform(-0.035, 0.035)
        b.box((cx - 0.105, cy - 0.1485, 0.0004 + i * 0.0012), (cx + 0.105, cy + 0.1485, 0.0011 + i * 0.0012), m, 0.0002, (0, 0, rng.uniform(-13, 13)))
    b.box((0.300, -0.15, 0), (0.555, 0.195, 0.002), "shop_kraft", 0.0008, (0, 0, -5))
    b.box((0.305, -0.145, 0.002), (0.548, 0.190, 0.020), "shop_paper", 0.002, (0, 0, -5))
    b.box((0.300, -0.15, 0.020), (0.555, 0.195, 0.0222), "shop_kraft", 0.0008, (0, 0, -5.4))
    for lo, hi in (((0.418, -0.152, -0.0002), (0.430, 0.197, 0.0232)), ((0.298, 0.010, -0.0002), (0.557, 0.022, 0.0232))):
        b.box(lo, hi, "shop_cloth_red", 0.0008, (0, 0, -5), (0.4275, 0.0225, 0.01))
    for s in (-1, 1):
        b.rod([(0.424 + s * (0.004 + 0.022 * math.sin(math.pi * k / 10)), 0.016 + s * 0.030 * math.sin(math.pi * k / 10) * math.cos(math.pi * k / 10) * 2, 0.0245) for k in range(11)], 0.0022, "shop_cloth_red", 6)
    b.rev((-0.20, -0.205, 0.006), [(0, 0), (0.003, 0.004), (0.0052, 0.02), (0.0055, 0.10), (0.0048, 0.138), (0, 0.140)], "shop_ink", 12, axis=(1, 0.12, 0))
    b.at(0.13, -0.212, 0, 0, 0, 8)
    for s in (-1, 1):
        b.rod([(s * 0.034 + 0.024 * math.cos(TAU * k / 20), 0.018 * math.sin(TAU * k / 20), 0.004) for k in range(20)], 0.0017, "plastic_black", 6, True)
        b.rod([(s * 0.057, 0.004, 0.004), (s * 0.060, 0.008, 0.007), (s * 0.030, 0.016, 0.0085), (-s * 0.045, 0.024, 0.008 + 0.0015 * s)], 0.0014, "plastic_black", 6)
    b.rod([(-0.012, 0.004, 0.004), (0, 0.008, 0.0065), (0.012, 0.004, 0.004)], 0.0016, "plastic_black", 6)
    b.at()
    b.done()


@piece("kit.shop.cupboard_steel", replaces="asset.lane.furniture.cupboard_steel")
def _(p):
    """90 x 45 x 180. A pressed-steel office cupboard: folded edges, two doors, louvred vents, a drop handle and lock."""
    b = Bulk(p)
    m = "steel_grey"
    y0, y1 = -0.205, 0.225
    for s in (-1, 1):
        lo, hi = sorted((s * 0.448, s * 0.450))
        b.box((lo, y0, 0.075), (hi, y1, 1.785), m, 0.0008, grain="z")
        lo, hi = sorted((s * 0.422, s * 0.449))
        b.box((lo, y0, 0.075), (hi, y0 + 0.022, 1.785), m, 0.002, grain="z")
        for y in (y0 + 0.03, y1 - 0.03):
            b.box((s * 0.415 - 0.026, y - 0.026, 0.0), (s * 0.415 + 0.026, y + 0.026, 0.078), "steel_black", 0.004, foot=(0, 0, 0.8))
    b.box((-0.4495, y0 + 0.02, 0.076), (0.4495, y1 - 0.001, 1.784), m, 0.002, grain="z")
    b.box((-0.450, -0.224, 1.780), (0.450, y1, 1.800), m, 0.006, grain="x")
    b.box((-0.446, -0.216, 0.070), (0.446, y1 - 0.004, 0.092), m, 0.004, grain="x")
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.002, s * 0.4195))
        b.box((x0, -0.2235, 0.097), (x1, -0.2025, 1.776), m, 0.004, grain="z")
        # A pressed field, a hand's breadth in from the edge.
        cx = (x0 + x1) / 2
        for lo, hi in (((x0 + 0.05, 1.40), (x1 - 0.05, 1.405)), ((x0 + 0.05, 0.45), (x1 - 0.05, 0.455))):
            b.box((lo[0], -0.2250, lo[1]), (hi[0], -0.222, hi[1] + 0.004), m, 0.002, grain="x")
        for q in (x0 + 0.05, x1 - 0.054):
            b.box((q, -0.2250, 0.450), (q + 0.008, -0.222, 1.409), m, 0.002, grain="z")
        for k in range(6):
            for z in (1.56, 0.20):
                b.box((cx - 0.075, -0.2275, z + k * 0.022), (cx + 0.075, -0.2225, z + k * 0.022 + 0.010), m, 0.002, (-24, 0, 0), grain="x")
                b.box((cx - 0.073, -0.2242, z + k * 0.022 - 0.0045), (cx + 0.073, -0.2228, z + k * 0.022 + 0.001), "plastic_black", 0.0003)
        for z in (0.24, 0.93, 1.62):
            b.rev((s * 0.421, -0.2255, z), [(0, 0), (0.0055, 0), (0.0055, 0.075), (0, 0.075)], "steel_bare", 10)
    b.box((0.030, -0.2285, 0.86), (0.066, -0.223, 1.00), "steel_bare", 0.002)
    b.rod([(0.048, -0.228, 0.965), (0.048, -0.247, 0.965), (0.048, -0.250, 0.955), (0.048, -0.250, 0.885), (0.048, -0.244, 0.878)], 0.006, "steel_bare", 10)
    b.rev((0.048, -0.228, 0.880), [(0.009, 0), (0.009, 0.003), (0.006, 0.004), (0, 0.004)], "brass", 14, axis=(0, -1, 0))
    b.box((-0.27, -0.2255, 1.462), (-0.15, -0.222, 1.512), "sign_face", 0.001)
    for q in ((-0.27, 1.460), (-0.27, 1.512)):
        b.box((q[0] - 0.003, -0.227, q[1] - 0.002), (q[0] + 0.123, -0.222, q[1] + 0.002), "steel_bare", 0.0008)
    b.done()


@piece("kit.shop.water_pot", replaces="asset.lane.furniture.water_pot")
def _(p):
    """50 x 50 x 85. A clay kalsi on a teak stand, steel lid, upturned tumbler, a cloth under the neck."""
    b = Bulk(p)
    hz = 0.44
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * 0.205 - 0.020, sy * 0.205 - 0.020, 0), (sx * 0.205 + 0.020, sy * 0.205 + 0.020, hz), "teak", 0.004, grain="z", foot=(sx * 0.016, sy * 0.016, 0.85))
    for s in (-1, 1):
        for z, r in ((hz - 0.045, 0.205), (0.14, 0.212)):
            b.box((-r, s * r - 0.010, z - 0.020), (r, s * r + 0.010, z + 0.020), "teak", 0.003, grain="x")
            b.box((s * r - 0.010, -r, z - 0.012), (s * r + 0.010, r, z + 0.028), "teak", 0.003, grain="y")
    b.box((-0.225, -0.225, hz - 0.001), (-0.150, 0.225, hz + 0.022), "teak", 0.004, grain="y")
    b.box((0.150, -0.225, hz - 0.001), (0.225, 0.225, hz + 0.022), "teak", 0.004, grain="y")
    b.box((-0.151, -0.225, hz - 0.001), (0.151, -0.150, hz + 0.0215), "teak", 0.004, grain="x")
    b.box((-0.151, 0.150, hz - 0.001), (0.151, 0.225, hz + 0.0215), "teak", 0.004, grain="x")
    for i in range(4):
        b.box((-0.19, -0.165 + i * 0.09, 0.160), (0.19, -0.105 + i * 0.09, 0.174), "teak", 0.003, grain="x")
    prof = [(0, 0.40)]
    for k in range(1, 27):  # the belly, sunk into the square opening
        a = math.pi * k / 30
        prof.append((0.198 * math.sin(a) ** 0.86, 0.400 + 0.155 * (1 - math.cos(a)) + (0.0006 if k % 2 else 0)))
    prof += [(0.093, 0.712), (0.088, 0.728), (0.094, 0.748), (0.116, 0.760), (0.120, 0.768), (0.114, 0.774), (0.098, 0.768), (0.080, 0.745), (0.078, 0.72), (0, 0.70)]
    b.rev((0, 0, 0), prof, "terracotta", 48)
    for z, r in ((0.655, 0.1535), (0.665, 0.1430)):
        b.ring((0, 0, z), r, 0.0022, "terracotta", m=40)
    b.rev((0, 0, 0.7745), [(0, 0), (0.122, 0), (0.128, 0.003), (0.127, 0.006), (0.10, 0.004), (0.02, 0.0035), (0, 0.004)], "steel_bare", 36)
    tumbler(b, 0.02, -0.01, 0.7785, 0.034, 0.072, down=True)
    b.rod([(0.128, 0.0, 0.775), (0.170, -0.02, 0.70), (0.205, -0.03, 0.60), (0.236, -0.03, 0.47)], 0.0022, "shop_cloth_red", 6)
    # A small ladle hangs from the string on the stand's side.
    b.done()


@piece("kit.shop.stage_dais", replaces="asset.lane.furniture.stage_dais")
def _(p):
    """700 x 220 x 40. A boarded platform on a boxed frame; the long front is tongue-and-groove between posts."""
    b, rng = Bulk(p), p.rng
    n = 15
    for i in range(n):
        y0, y1 = -1.10 + 2.20 * i / n, -1.10 + 2.20 * (i + 1) / n
        cuts = [-3.5, -3.5 + 7 * ((i * 0.37) % 0.4 + 0.25), 3.5] if i else [-3.5, 0.05, 3.5]
        for a, c in zip(cuts, cuts[1:]):
            dz = -rng.uniform(0, 0.0012)
            b.box((a + 0.0012, y0 + 0.0014, 0.366), (c - 0.0012, y1 - 0.0014, 0.400 + dz), "teak", 0.0025, grain="x")
            for x in (a + 0.03, c - 0.03):
                for y in (y0 + 0.04, y1 - 0.04):
                    b.rev((x, y, 0.3988 + dz), [(0, 0), (0.004, 0), (0.004, 0.0014), (0, 0.0015)], "iron_dark", 8)
    b.box((-3.50, -1.100, 0.318), (3.50, -1.074, 0.364), "wood_dark", 0.006, grain="x")
    for s in (-1, 1):
        b.box((s * 3.487 - 0.013, -1.072, 0.318), (s * 3.487 + 0.013, 1.10, 0.364), "wood_dark", 0.006, grain="y")
        b.box((s * 3.483 - 0.012, -1.06, 0.0), (s * 3.483 + 0.012, 1.10, 0.060), "wood_dark", 0.004, grain="y")
        for i in range(20):
            y = -1.05 + i * 0.1075
            b.box((s * 3.476 - 0.008, y + 0.0015, 0.058), (s * 3.476 + 0.008, y + 0.106, 0.320), "teak", 0.004, grain="z")
    b.box((-3.49, -1.095, 0.0), (3.49, -1.071, 0.060), "wood_dark", 0.004, grain="x")
    for i in range(8):
        x = -3.47 + i * 6.94 / 7
        b.box((x - 0.035, -1.098, 0.058), (x + 0.035, -1.072, 0.320), "wood_dark", 0.004, grain="z")
        if i < 7:
            w = 6.94 / 7 - 0.07
            for k in range(9):
                x0 = x + 0.035 + w * k / 9
                b.box((x0 + 0.0012, -1.084, 0.058), (x0 + w / 9 - 0.0012, -1.068, 0.320), "teak", 0.004, grain="z")
    b.box((-3.46, 1.06, 0.0), (3.46, 1.09, 0.366), "wood_dark", 0.004, grain="x")
    b.done()


@piece("kit.shop.curtain_stage", replaces="asset.lane.furniture.curtain_stage")
def _(p):
    """600 x 15 x 195, hung from its own rail; pivot at the stage floor. Two halves meeting off-centre, a pelmet, gold hems."""
    b, rng = Bulk(p), p.rng
    top, drop = 1.93, 1.905
    b.rev((-3.0, 0.02, 1.925), [(0, 0), (0.0125, 0), (0.0125, 6.0), (0, 6.0)], "steel_bare", 14, axis=(1, 0, 0))
    for x0, x1, phase, y in ((-2.98, 0.06, 0.0, 0.022), (-0.03, 2.98, 2.1, 0.030)):
        w = x1 - x0
        folds = round(w / 0.115)

        def fall(u, v, x0=x0, w=w, phase=phase, y=y, folds=folds):
            """u along the rail, v from hem to heading. Folds are deep at the hem and pinched at the top; they wander a little."""
            uu = u + 0.010 * wob(u * 4 + phase, v * 0.7, f=2.2) * (1 - v)
            a = uu * folds * TAU + phase + 0.8 * wob(u * 3 + phase, 0, f=3)
            deep = 0.034 * (1 - 0.45 * v) * (0.78 + 0.35 * wob(u * folds * 0.4, phase, f=1.0))
            shape = math.sin(a) + 0.28 * math.sin(2 * a + 0.6)
            return (x0 + w * u + 0.010 * math.cos(a) * (1 - v), y - deep * shape + 0.004 * wob(u * 20, v * 3), 0.012 + 0.004 * math.sin(a) + drop * v)
        n = folds * 10
        cloth(p, fall, n, 16, (w * 1.7, 1.9), ("shop_cloth_maroon", "shop_cloth_mustard"), lambda i, j: 1 if j == 1 else 0, 0.0025)
    def pelmet(u, v):
        s = 0.5 - 0.5 * math.cos(u * 15 * TAU)
        z0 = 1.700 - 0.045 * s
        a = u * 60 * TAU
        return (-3.0 + 6.0 * u, -0.045 + 0.012 * math.sin(a) * (1 - 0.5 * v), z0 + (1.948 - z0) * v)
    cloth(p, pelmet, 480, 6, (7.5, 0.25), ("shop_cloth_maroon", "shop_cloth_mustard"), lambda i, j: 1 if j == 0 else 0, 0.0025)
    b.box((-3.0, -0.030, 1.932), (3.0, 0.050, 1.950), "wood_dark", 0.004, grain="x")
    for i in range(int(6.0 / 0.115)):
        b.ring((-2.95 + i * 0.115 + rng.uniform(-0.01, 0.01), 0.02, 1.918), 0.018, 0.0018, "brass", axis=(1, 0.25, 0), n=6, m=14)
    b.done()


@piece("kit.shop.lectern", replaces="asset.lane.furniture.lectern")
def _(p):
    """80 x 40 x 85. Audience side to the front; the speaker's slope faces back, with a shelf under it."""
    b = Bulk(p)
    b.box((-0.38, -0.18, 0.0), (0.38, 0.18, 0.060), "wood_dark", 0.008, grain="x")
    b.at(0, 0, 0.055)
    panelled(b, -0.335, 0.335, 0.0, 0.70, -0.150, "teak", 1, rail=0.075, thick=0.026)
    b.at()
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.312, s * 0.336))
        p.extrude([(-0.123, 0.055), (0.150, 0.055), (0.150, 0.655), (-0.123, 0.756)], x1 - x0, "teak", plane="yz", at=x0, bevel=0.003)
        b.box((x0 - 0.005, -0.158, 0.055), (x1 + 0.005, -0.120, 0.12), "wood_dark", 0.004)
    b.box((-0.311, -0.120, 0.46), (0.311, 0.140, 0.48), "teak", 0.003, grain="x")
    b.box((-0.40, -0.198, 0.755), (0.40, 0.192, 0.781), "teak", 0.007, (-20.5, 0, 0), (0, -0.198, 0.80), grain="x")
    b.box((-0.36, 0.158, 0.672), (0.36, 0.176, 0.722), "wood_dark", 0.004, (-20.5, 0, 0), grain="x")
    b.box((-0.40, -0.200, 0.742), (0.40, -0.172, 0.850), "wood_dark", 0.008, grain="x")
    # A plain round boss on the front, and a loose sheaf of notes on the slope.
    b.rev((0, -0.152, 0.42), [(0.085, 0), (0.085, 0.006), (0.078, 0.011), (0.066, 0.009), (0.060, 0.005), (0, 0.007)], "brass", 40, axis=(0, -1, 0))
    b.at(0, -0.198, 0.802, -20.5)
    for i in range(3):
        b.box((-0.13 + i * 0.012, 0.10, 0.0012 * i - 0.019), (0.08 + i * 0.012, 0.345, 0.0012 * i - 0.018), "shop_paper", 0.0002, (0, 0, i * 3 - 3))
    b.at()
    notebooks(b, 0.12, 0.01, 0.481, 0.16, 0.21, 4, ("shop_book_blue", "shop_book_brown"))
    b.done()


@piece("kit.shop.notice_board", replaces="asset.lane.furniture.notice_board")
def _(p):
    """180 x 12 x 90, wall piece: bottom centre on the wall. Baize board in a deep teak case."""
    b, rng = Bulk(p), p.rng
    b.box((-0.89, -0.030, 0.012), (0.89, 0.0, 0.888), "wood_dark", 0.002, grain="x")
    b.box((-0.848, -0.036, 0.052), (0.848, -0.029, 0.848), "cloth_green", 0.001, grain="x")
    for s in (-1, 1):
        b.box((s * 0.875 - 0.025, -0.108, 0.0), (s * 0.875 + 0.025, -0.001, 0.90), "teak", 0.005, grain="z")
        b.box((-0.8495, -0.108, 0.450 + s * 0.425 - 0.025), (0.8495, -0.001, 0.450 + s * 0.425 + 0.025), "teak", 0.005, grain="x")
        b.box((-0.849, -0.098, 0.450 + s * 0.395 - 0.007), (0.849, -0.074, 0.450 + s * 0.395 + 0.007), "steel_bare", 0.002)
    b.box((-0.93, -0.120, 0.898), (0.93, 0.0, 0.918), "teak", 0.006, grain="x")
    b.box((-0.26, -0.043, 0.745), (0.26, -0.035, 0.822), "sign_face", 0.002)
    cards = [(-0.66, 0.50, 0.21, 0.297, "shop_paper"), (-0.41, 0.53, 0.21, 0.297, "shop_paper_yellow"), (-0.64, 0.20, 0.297, 0.21, "shop_paper"), (-0.30, 0.22, 0.148, 0.21, "shop_paper_pink"),
             (-0.10, 0.46, 0.297, 0.42, "shop_paper_blue"), (0.18, 0.56, 0.148, 0.21, "shop_paper"), (0.20, 0.26, 0.21, 0.297, "shop_paper"), (0.46, 0.48, 0.297, 0.42, "shop_paper"), (0.68, 0.20, 0.21, 0.15, "shop_paper_yellow"), (0.70, 0.60, 0.148, 0.21, "shop_paper_pink")]
    for i, (x, z, w, h, m) in enumerate(cards):
        z = min(z, 0.735 - h / 2) if abs(x) < 0.4 else z
        tilt, curl, y = rng.uniform(-2.5, 2.5), rng.uniform(0.004, 0.016), -0.0372 - 0.0006 * (i % 3)
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

        def sheet(u, v, x=x, z=z, w=w, h=h, y=y, curl=curl, c=c, s=s):
            a, e = (u - 0.5) * w, (v - 0.94) * h
            return (x + a * c - e * s, y - curl * (1 - v) ** 2.2 * (0.5 + 0.8 * abs(u - 0.3)), z + 0.44 * h + a * s + e * c)
        cloth(p, sheet, 6, 8, (w, h), (m,), None, 0.0005)
        for k in range(rng.randint(4, 7)):  # ruled lines stand in for writing: the game typesets the real text elsewhere
            pass
        b.rev((x, y - 0.0006, z + 0.44 * h), [(0.0035, 0), (0.0055, 0.001), (0.005, 0.004), (0.003, 0.007), (0, 0.0075)], ("shop_plastic_red", "brass", "shop_plastic_blue")[i % 3], 12, axis=(0, -1, 0))
    b.done()


def carrom_top(p, b, z0):
    """The 74 cm board alone, resting at z0; the frame's top is z0 + 3 cm and the playing face 7 mm lower."""
    o, i = 0.370, 0.322
    for s in (-1, 1):
        b.box((-o, s * (o + i) / 2 - (o - i) / 2, z0), (o, s * (o + i) / 2 + (o - i) / 2, z0 + 0.030), "wood_dark", 0.005, grain="x")
        b.box((s * (o + i) / 2 - (o - i) / 2, -i + 0.0004, z0), (s * (o + i) / 2 + (o - i) / 2, i - 0.0004, z0 + 0.0298), "wood_dark", 0.005, grain="y")
    r, c = 0.024, i - 0.026
    hole = lambda sx, sy: [(sx * c + r * math.cos(TAU * k / 24), sy * c + r * math.sin(TAU * k / 24)) for k in range(24)]
    p.extrude([(-i, -i), (i, -i), (i, i), (-i, i)], 0.008, "shop_ply", plane="xy", at=z0 + 0.015, bevel=0, holes=[hole(x, y) for x in (-1, 1) for y in (-1, 1)])
    top = z0 + 0.0231
    line = lambda x0, y0, x1, y1, w, m: b.box((min(x0, x1) - w, min(y0, y1) - w, top - 0.0004), (max(x0, x1) + w, max(y0, y1) + w, top + 0.0003), m, 0.0001)
    e, f, q = 0.227, 0.205, 0.205
    for s in (-1, 1):
        line(-q, s * e, q, s * e, 0.0011, "shop_ink"); line(-q, s * f, q, s * f, 0.0005, "shop_ink")
        line(s * e, -q, s * e, q, 0.0011, "shop_ink"); line(s * f, -q, s * f, q, 0.0005, "shop_ink")
        for t in (-1, 1):
            for cx, cy in ((s * q, t * (e + f) / 2), (t * (e + f) / 2, s * q)):
                b.rev((cx, cy, top - 0.0004), [(0, 0), (0.0108, 0), (0.0108, 0.0007), (0, 0.0007)], "shop_ink", 24)
                b.rev((cx, cy, top - 0.0004), [(0, 0), (0.0095, 0), (0.0095, 0.0010), (0, 0.0010)], "shop_carrom_red", 24)
            b.box((s * 0.215 - 0.052, t * 0.215 - 0.0006, top - 0.0004), (s * 0.215 + 0.052, t * 0.215 + 0.0006, top + 0.0003), "shop_ink", 0.0001, (0, 0, 45 * s * t))
            b.ring((s * 0.172, t * 0.172, top - 0.0004), 0.021, 0.0006, "shop_ink", n=4)
            b.rev((s * c, t * c, z0 - 0.026), [(0, 0), (0.017, 0.004), (0.0235, 0.022), (0.0236, 0.040), (0.0222, 0.040), (0.022, 0.022), (0.016, 0.006), (0, 0.0025)], "plastic_black", 20)
    b.ring((0, 0, top - 0.0004), 0.074, 0.0008, "shop_ink", n=4, m=48)
    b.ring((0, 0, top - 0.0004), 0.068, 0.0005, "shop_ink", n=4, m=48)
    b.rev((0, 0, top - 0.0004), [(0, 0), (0.0152, 0), (0.0152, 0.0007), (0, 0.0007)], "shop_carrom_red", 28)
    # A game under way: a loosened centre, a few strays, the striker on the near baseline.
    rng = p.rng
    coin = [(0, 0), (0.0142, 0), (0.0155, 0.0012), (0.0155, 0.0068), (0.0142, 0.008), (0.0115, 0.0076), (0.0105, 0.0070), (0, 0.0070)]
    spots = [(0.0, 0.0)] + [(0.032 * math.cos(k * TAU / 6 + 0.2), 0.032 * math.sin(k * TAU / 6 + 0.2)) for k in range(5)] + \
        [(0.062, 0.030), (-0.070, 0.055), (0.115, -0.06), (-0.135, -0.03), (0.05, 0.135), (-0.09, 0.16), (0.19, 0.10), (-0.24, 0.12), (0.03, -0.12), (0.255, -0.17)]
    for k, (x, y) in enumerate(spots):
        m = "shop_carrom_red" if k == 0 else ("shop_boxwood", "steel_black")[k % 2]
        b.rev((x + rng.uniform(-0.001, 0.001), y, top + 0.0002), coin, m, 24)
    b.rev((-0.06, -0.216, top + 0.0002), [(0, 0), (0.0195, 0), (0.0205, 0.0015), (0.0205, 0.0065), (0.019, 0.008), (0.012, 0.0074), (0, 0.0078)], "ceramic", 32)


@piece("kit.shop.carrom_board", replaces="asset.lane.furniture.carrom_board with the table under it")
def _(p):
    """Board 74 x 74 with its top at 78, on a folding cross-legged stand that stays inside the 90 x 90 table's footprint."""
    b = Bulk(p)
    carrom_top(p, b, 0.750)
    for s in (-1, 1):
        y = s * 0.262
        for d, yy in ((-1, y), (1, y + s * 0.030)):
            x0, x1 = -d * 0.33, d * 0.33
            ln = math.hypot(x1 - x0, 0.70)
            ang = math.degrees(math.atan2(x1 - x0, 0.70))
            b.box((-0.018, yy - 0.012, 0.366 - ln / 2), (0.018, yy + 0.012, 0.366 + ln / 2), "teak", 0.004, (0, ang, 0), grain="z")
        b.rev((0, y - s * 0.020, 0.366), [(0, 0), (0.011, 0), (0.011, 0.004), (0.006, 0.005), (0.006, 0.066), (0.010, 0.067), (0.010, 0.072), (0, 0.072)], "steel_bare", 12, axis=(0, s, 0))
        for d in (-1, 1):
            b.box((d * 0.33 - 0.022, -0.30, 0.716), (d * 0.33 + 0.022, 0.30, 0.7495), "teak", 0.004, grain="y") if s > 0 else None
            b.box((d * 0.325 - 0.020, -0.31, 0.0), (d * 0.325 + 0.020, 0.31, 0.030), "teak", 0.004, grain="y") if s > 0 else None
    b.box((-0.012, -0.25, 0.350), (0.012, 0.25, 0.382), "teak", 0.004, grain="y")
    b.done()


@piece("kit.shop.carrom_board_top", replaces="asset.lane.furniture.carrom_board where a table stays under it")
def _(p):
    """74 x 74 x 3: the board alone. The four pocket nets hang 26 mm below the pivot plane."""
    b = Bulk(p)
    carrom_top(p, b, 0.0)
    b.done()


@piece("kit.shop.bed_frame", replaces="asset.lane.furniture.bed_frame")
def _(p):
    """190 x 90, sleeping surface 50. A plank taktaposh with a cotton mattress, sheet, pillow and folded quilt; head at -X."""
    b = Bulk(p)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * 0.900 - 0.035, sy * 0.405 - 0.035, 0), (sx * 0.900 + 0.035, sy * 0.405 + 0.035, 0.385), "wood_dark", 0.006, grain="z", foot=(0, 0, 0.75))
            b.rev((sx * 0.900, sy * 0.405, 0.12), [(0.036, 0), (0.044, 0.010), (0.044, 0.022), (0.036, 0.032)], "wood_dark", 20)
    for s in (-1, 1):
        b.box((-0.94, s * 0.430 - 0.015, 0.285), (0.94, s * 0.430 + 0.015, 0.392), "teak", 0.005, grain="x")
        b.box((s * 0.930 - 0.015, -0.414, 0.285), (s * 0.930 + 0.015, 0.414, 0.391), "teak", 0.005, grain="y")
    planks(b, -0.914, 0.914, -0.414, 0.414, 0.372, 0.394, 6, "teak", gap=0.006)
    b.done()
    bedding(p, 0.95, 0.45, 0.394, 0.50, ("shop_cloth_cream", "cloth_blue"), lambda i, j: 1 if (j % 9 in (0, 2)) else 0, along="x")
    pillow(p, -0.70, 0.0, 0.497, 0.34, 0.62, 0.10, "shop_cloth_white")
    b = Bulk(p)
    b.at(0.72, 0.0, 0.0, 0, 0, 90)
    folded(b, 0, 0, 0.494, 0.66, 0.34, 2, ("shop_cloth_maroon", "shop_cloth_khaki"), t=0.052, layers=2)
    b.done()


def bedding(p, hx, hy, z0, z1, mats, pick, along="y", hang=0.10, seed=0.0, nu=64, nv=96, mattress="shop_cloth_cream", rumple=1.0):
    """A cotton mattress with a spread over it: tucked at the head, hanging a hand's breadth at the sides, dented where someone sleeps."""
    if along == "x":
        nu, nv = nv, nu
    b = Bulk(p)
    r = 0.030
    rings = []
    for z, k in ((z0, 0.012), (z0 + 0.012, 0.004), (z0 + 0.03, 0.0), (z1 - 0.062, 0.0), (z1 - 0.044, 0.004), (z1 - 0.036, 0.016)):
        ring = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
            for q in range(5):
                a = (a0 + q / 4) * math.pi / 2
                ring.append((sx * (hx - 0.022 - r - k) + r * math.cos(a), sy * (hy - 0.022 - r - k) + r * math.sin(a), z))
        rings.append(ring)
    b.loft(rings, mattress)
    b.done()

    def edge(q, h):
        """Maps a flat distance q from the centre to (offset, drop) round a soft edge at half-width h."""
        s, q = (1 if q >= 0 else -1), abs(q)
        flat = h - 0.030
        if q <= flat:
            return s * q, 0.0
        t = (q - flat) / 0.045
        if t < 1:
            return s * (flat + 0.026 * math.sin(t * math.pi / 2)), 0.028 * (1 - math.cos(t * math.pi / 2))
        return s * (flat + 0.026), 0.028 + (q - flat - 0.045)

    def fn(u, v):
        x, dx = edge((u - 0.5) * 2 * (hx + hang), hx)
        y, dy = edge((v - 0.5) * 2 * (hy + hang), hy)
        drop = max(dx, dy) if min(dx, dy) < 0.004 else math.hypot(dx, dy) * 0.86
        drop *= 1 - 0.42 * min(1.0, dx / 0.035) * min(1.0, dy / 0.035)  # gathered short at the corners, clear of the posts
        side = min(1.0, drop / 0.05)
        ripple = 0.006 * wob(x * 2.4 + seed, y * 2.4, f=3.0) + 0.0022 * wob(x + seed, y, f=17)
        dent = -0.010 * math.exp(-((x / (hx * 0.62)) ** 2 + (y / (hy * 0.62)) ** 2))
        out = 0.006 * side * (0.5 + 0.7 * math.sin((x + y) * 31 + seed) * (0.6 + 0.4 * wob(x, y, seed, 5)))
        x += (1 if x > 0 else -1) * (out if dx > dy else 0)
        y += (1 if y > 0 else -1) * (out if dy >= dx else 0)
        return (x, y, z1 + 0.001 - drop + (ripple * rumple + dent) * (1 - side) - 0.002)
    cloth(p, fn, nu, nv, (2 * (hx + hang), 2 * (hy + hang)), mats, pick, 0.004)


def pillow(p, x, y, z, w, d, h, mat, rz=0.0, seed=0.0):
    """w along X, d along Y. A cotton pillow: full middle, thin seamed edge, a head's dent."""
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    for top in (1, 0):
        def fn(u, v, top=top):
            a, e = (u - 0.5) * 2, (v - 0.5) * 2
            if not top:
                a = -a
            full = max(0.0, (1 - abs(a) ** 2.6) * (1 - abs(e) ** 2.6)) ** 0.42
            pinch = 1 - 0.035 * (1 - abs(e) ** 2) * abs(a) - 0.035 * (1 - abs(a) ** 2) * abs(e)
            px, py = a * w / 2 * pinch, e * d / 2 * pinch
            up = h * 0.66 * full * (1 - 0.16 * math.exp(-(a * a + e * e) * 3.5)) + 0.004 * wob(a + seed, e, f=3) * full if top else -h * 0.30 * full ** 0.6
            return (x + px * c - py * s, y + px * s + py * c, z + h * 0.32 + up)
        cloth(p, fn, 30, 30, (w, d), (mat,), None, 0.0)


@piece("kit.shop.trunk_wood", replaces="asset.lane.furniture.trunk_wood")
def _(p):
    """60 x 40 x 48. A boarded travelling trunk with iron straps, corner plates, a hasp and rope handles."""
    b = Bulk(p)
    z0, zs = 0.022, 0.385
    for i in range(4):
        a, c = z0 + (zs - z0) * i / 4, z0 + (zs - z0) * (i + 1) / 4
        for s in (-1, 1):
            b.box((-0.290, s * 0.184 - 0.009, a + 0.0008), (0.290, s * 0.184 + 0.009, c - 0.0008), "teak", 0.003, grain="x")
            b.box((s * 0.279 - 0.009, -0.1745, a + 0.0008), (s * 0.279 + 0.009, 0.1745, c - 0.0008), "teak", 0.003, grain="y")
    b.box((-0.283, -0.178, z0 - 0.004), (0.283, 0.178, z0 + 0.014), "teak", 0.002, grain="x")
    b.box((-0.268, -0.174, zs - 0.03), (0.268, 0.174, zs + 0.002), "wood_dark", 0.002)
    for s in (-1, 1):
        b.box((s * 0.21 - 0.03, -0.185, 0), (s * 0.21 + 0.03, 0.185, z0), "wood_dark", 0.004, grain="y")
    # The lid: a shallow box with a slightly crowned boarded top.
    for s in (-1, 1):
        b.box((-0.296, s * 0.189 - 0.009, zs + 0.004), (0.296, s * 0.189 + 0.009, zs + 0.066), "teak", 0.004, grain="x")
        b.box((s * 0.286 - 0.0095, -0.1795, zs + 0.004), (s * 0.286 + 0.0095, 0.1795, zs + 0.066), "teak", 0.004, grain="y")
    for i in range(5):
        y0, y1 = -0.199 + 0.398 * i / 5, -0.199 + 0.398 * (i + 1) / 5
        lift = (0.0, 0.007, 0.010, 0.007, 0.0)[i]
        b.box((-0.297, y0 + 0.0008, zs + 0.062 + lift), (0.297, y1 - 0.0008, zs + 0.080 + lift), "teak", 0.004, ((3.5, 2, 0, -2, -3.5)[i], 0, 0), grain="x")
    for x in (-0.20, 0.20):
        for y, z in ((-0.1955, 0.02), (0.1955, 0.02)):
            b.box((x - 0.017, y - 0.0018, z), (x + 0.017, y + 0.0018, zs - 0.004), "iron_dark", 0.001, grain="z")
        for y in (-0.2, 0.2):
            b.box((x - 0.017, y - 0.0018, zs + 0.008), (x + 0.017, y + 0.0018, zs + 0.083), "iron_dark", 0.001, grain="z")
        pts = [(-0.2005, 0.0815), (-0.12, 0.0905), (0, 0.0935), (0.12, 0.0905), (0.2005, 0.0815)]
        for (y0, z), (y1, zz) in zip(pts, pts[1:]):
            b.box((x - 0.017, y0, (z + zz) / 2 + zs - 0.0015), (x + 0.017, y1, (z + zz) / 2 + zs + 0.0015), "iron_dark", 0.0008, (math.degrees(math.atan2(zz - z, y1 - y0)), 0, 0), grain="y")
        for z in (0.05, 0.16, 0.27, 0.36, 0.42):
            b.rev((x, -0.1965 if z < 0.4 else -0.2015, z), [(0.0055, 0), (0.005, 0.002), (0.003, 0.0035), (0, 0.004)], "iron_dark", 10, axis=(0, -1, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * 0.2905 - 0.0022, sy * 0.172 - 0.0215, 0.022), (sx * 0.2905 + 0.0022, sy * 0.172 + 0.0215, 0.075), "iron_dark", 0.001)
            b.box((sx * 0.270 - 0.0215, sy * 0.1948 - 0.0018, 0.022), (sx * 0.270 + 0.0215, sy * 0.1948 + 0.0018, 0.075), "iron_dark", 0.001)
        for y in (-0.07, 0.07):
            b.rev((sx * 0.287, y, 0.265), [(0.014, 0), (0.013, 0.004), (0.006, 0.007), (0, 0.008)], "iron_dark", 14, axis=(sx, 0, 0))
        b.rod([(sx * 0.290, -0.07, 0.265), (sx * 0.302, -0.066, 0.250), (sx * 0.303, -0.045, 0.222), (sx * 0.303, 0.0, 0.210), (sx * 0.303, 0.045, 0.222), (sx * 0.302, 0.066, 0.250), (sx * 0.290, 0.07, 0.265)], 0.0085, "shop_jute", 10)
    b.box((-0.024, -0.2028, 0.355), (0.024, -0.1985, 0.448), "iron_dark", 0.001)
    b.box((-0.032, -0.1975, 0.300), (0.032, -0.193, 0.372), "iron_dark", 0.001)
    b.rod([(-0.010, -0.203, 0.352), (-0.010, -0.213, 0.358), (0.010, -0.213, 0.358), (0.010, -0.203, 0.352)], 0.003, "steel_bare", 8)
    b.box((-0.017, -0.2165, 0.318), (0.017, -0.2055, 0.352), "brass", 0.003)
    b.done()
