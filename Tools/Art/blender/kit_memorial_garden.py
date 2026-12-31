"""The marble memorial's garden as renewed for 2042. Same axes and origin as the building (kit_memorial_lib.py); the entrance axis runs to -Y.

FROM THE MAP: every pond outline, the D-shaped walk before the south steps, the cross walk at y = -75. NEW IN 2042 (our invention): the two
narrow footways of the south axis stand 42 m apart instead of 21 m, and a third pool, 25 x 84 m, lies between them, level with the two mapped
ones. It is a module of its own (pool): leave it out and the mapped garden is unchanged. Hedges, beds, lamps and benches are estimates."""
import math

from mathutils import Vector

from kit_landmark_parts import bar_rail, make, scroll_rail, urn  # noqa: F401
from kit_memorial_lib import EDGE, FLOOR, LAWN, MAR, PARK, PATH, PI, TERRACE, WATER, borrow, figure, flat, lerp, sheet
from kit_renew_lib import leaves
from pwkit import piece

LEVEL = -.72                                                    # water under the lawn
POOL = [(-12.5, -124.5), (12.5, -124.5), (12.5, -208.5), (-12.5, -208.5)]
PONDS = dict(
    south_west=[(-64.8, -124.9), (-31.7, -124.6), (-30.9, -211.5), (-64.0, -211.9)],
    south_east=[(32.2, -123.9), (65.7, -123.4), (67.0, -210.2), (33.5, -210.8)],
    north_west=[(-106.7, 145.6), (-106.2, 199.2), (-125.5, 198.2), (-128.2, 206.9), (-130.7, 210.2), (-135.0, 212.8), (-138.3, 213.3), (-143.3, 212.9), (-147.7, 210.5), (-150.9, 207.0), (-152.5, 202.8), (-152.8, 198.7), (-175.2, 198.5), (-174.7, 67.7), (-153.1, 67.3), (-152.7, 60.5), (-148.2, 53.1), (-140.0, 51.7), (-131.9, 53.1), (-128.5, 59.0), (-128.2, 65.9), (-102.8, 65.8), (-101.8, 109.1), (-11.6, 109.3), (-11.4, 144.7)],
    north_east=[(20.0, 144.3), (111.9, 142.9), (112.2, 190.2), (113.6, 195.5), (148.7, 194.6), (149.4, 196.2), (150.5, 199.9), (151.2, 202.6), (153.2, 206.1), (155.4, 208.7), (162.8, 214.1), (167.7, 214.8), (174.4, 213.3), (179.6, 212.1), (182.8, 208.3), (185.7, 205.8), (188.7, 202.2), (190.1, 196.8), (190.8, 194.1), (229.0, 192.6), (228.7, 58.4), (191.9, 59.8), (188.0, 50.1), (183.4, 44.6), (178.2, 40.7), (172.4, 38.9), (166.9, 39.5), (161.6, 40.2), (158.0, 41.8), (155.0, 45.2), (152.7, 47.4), (149.7, 53.1), (149.3, 57.8), (149.2, 62.0), (111.6, 63.3), (112.1, 110.2), (20.3, 111.2)],
    west_round=[(-142.0 + 13.9 * math.cos(2 * PI * i / 40), -4.6 + 13.9 * math.sin(2 * PI * i / 40)) for i in range(40)],
    east_round=[(165.5 + 13.9 * math.cos(2 * PI * i / 40), -5.0 + 13.9 * math.sin(2 * PI * i / 40)) for i in range(40)])
WALK, WALK_W = 21.2, 5.6                                        # middle and width of the two long walks
FENCE_X = 24.75
D_WALK = [(0, -93.2), (10.5, -90.5), (18.8, -85.5), (28.0, -75.3), (30.5, -63.5), (30.5, -50.0)]


# ------------------------------------------------------------------ plants
def _shell(p, spots, size, n_jitter=.5, mat="renew_leaf_herb"):
    """Twigs that lie on a clipped surface: spots are (point, outward)."""
    rows = []
    for q, out in spots:
        out = Vector(out).normalized()
        side = out.orthogonal().normalized()
        turn = p.rng.uniform(0, 2 * math.pi)
        lie = side * math.cos(turn) + out.cross(side) * math.sin(turn)
        s = size * p.rng.uniform(.8, 1.2)
        along = lie * .8 + out * p.rng.uniform(.25, .75) + Vector((0, 0, .35))
        foot = Vector(q) - out * s * .42 - lie * s * .3
        rows.append((foot, along, s, p.rng.choice("abc"), out + Vector([p.rng.gauss(0, n_jitter * .5) for _ in range(3)])))
    return leaves(p, rows, mat, .55)


@piece("kit.memorial.hedge_200", tile_x=200, note="clipped hedge, 200 long, 62 wide, 60 high; pivot at the ground, middle")
@piece("kit.memorial.hedge_200_l1", tile_x=200, note="the same with few cards, from 25 m on")
def hedge_200(p):
    far = p.name.endswith("l1")
    p.box((-1.0, -.24, 0), (1.0, .24, .52), "memorial_hedge_core", .04)
    spots = []
    for i in range(170 if far else 640):
        x, t = p.rng.uniform(-.97, .97), p.rng.random()
        if t < .40:
            spots.append(((x, p.rng.uniform(-.27, .27), .57), (0, 0, 1)))
        else:
            s = -1 if t < .70 else 1
            spots.append(((x, s * .28, p.rng.uniform(.04, .56)), (0, s, .15)))
    _shell(p, spots, .26 if far else .145, .4)


@piece("kit.memorial.shrub_ball", note="clipped ball, 120 wide, 115 high")
def shrub_ball(p):
    p.lathe([(0, .02), (.36, .12), (.47, .55), (.34, .93), (0, 1.04)], "memorial_hedge_core", 18)
    spots = []
    for i in range(720):
        z, a = p.rng.uniform(-.92, 1), p.rng.uniform(0, 2 * math.pi)
        q = math.sqrt(1 - z * z)
        o = (q * math.cos(a), q * math.sin(a), z)
        spots.append(((o[0] * .55, o[1] * .55, .58 + o[2] * .54), o))
    _shell(p, spots, .155, .4)


@piece("kit.memorial.shrub_cone", note="clipped cone, 100 wide, 210 high")
def shrub_cone(p):
    p.lathe([(0, .02), (.36, .08), (.38, .4), (.02, 1.95)], "memorial_hedge_core", 16)
    spots = []
    for i in range(850):
        t, a = 1 - math.sqrt(p.rng.random()), p.rng.uniform(0, 2 * math.pi)
        r = .47 * (1 - t) + .03
        spots.append(((r * math.cos(a), r * math.sin(a), .10 + 1.95 * t), (math.cos(a), math.sin(a), .25)))
    _shell(p, spots, .16, .35)


@piece("kit.memorial.flowers_100", tile_x=100, note="a metre of low flowers for the edge of a bed, 45 wide, 35 high")
def flowers_100(p):
    rows = []
    for i in range(150):
        x, y = p.rng.uniform(-.48, .48), p.rng.gauss(0, .11)
        out = Vector((x * .3, y * 3, 1))
        rows.append(((x, y, p.rng.uniform(0, .12)), out + Vector((p.rng.gauss(0, .3), p.rng.gauss(0, .3), 0)), p.rng.uniform(.18, .26), p.rng.choice("abc"), out))
    leaves(p, rows, "renew_leaf_bougain", .5)


@piece("kit.memorial.grass_100", tile_x=100, note="one square metre of mown grass, blades 25 to 55 mm; only near the player")
def grass_100(p):
    import bpy
    from pwkit import slot
    pts, faces, uvs = [], [], []
    for i in range(1500):
        x, y, a, h = p.rng.uniform(-.5, .5), p.rng.uniform(-.5, .5), p.rng.uniform(0, 2 * math.pi), p.rng.uniform(.025, .055)
        c, s, wide, lean = math.cos(a), math.sin(a), .0022, p.rng.uniform(.2, .9) * h
        k = len(pts)
        pts += [(x - s * wide, y + c * wide, 0), (x + s * wide, y - c * wide, 0), (x + c * lean * .4 + s * wide * .8, y + s * lean * .4 - c * wide * .8, h * .6), (x + c * lean * .4 - s * wide * .8, y + s * lean * .4 + c * wide * .8, h * .6), (x + c * lean, y + s * lean, h)]
        faces += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    me = bpy.data.meshes.new(p.name)
    me.from_pydata(pts, [], faces)
    me.uv_layers.new(name="UVMap")
    me.materials.append(slot("memorial_grass_blade"))
    me.normals_split_custom_set_from_vertices([(.0, .0, 1.0)] * len(pts))
    ob = bpy.data.objects.new(p.name, me)
    bpy.context.scene.collection.objects.link(ob)
    p.objects.append(ob)


HEDGE, BALL, CONE, FLOWERS, GRASS = (borrow("kit.memorial." + n) for n in ("hedge_200", "shrub_ball", "shrub_cone", "flowers_100", "grass_100"))
LAMP, BENCH = borrow("kit.renewstreet.lamp_lantern"), borrow("kit.renewstreet.bench_180")
FLAME, BANYAN = borrow("kit.trees.krishnachura_l0"), borrow("kit.trees.banyan_l0")


def hedge(w, p, q):
    d = math.dist(p, q)
    n, yaw = max(1, round(d / 2.0)), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    for i in range(n):
        t = (i + .5) / n
        w.put(HEDGE, lerp(p[0], q[0], t), lerp(p[1], q[1], t), 0, yaw + (180 if w.pick.random() < .5 else 0), (d / n / 2.0, 1, w.pick.uniform(.96, 1.04)), group="hedge")


def lamp(w, x, y, z=0.0):
    w.put(LAMP, x, y, z, 0, group="lamps")
    w.light("point", x, y, z + 4.16, 2400, 2700, (0, 0, -1), 160, 14, "lamp")


# ------------------------------------------------------------------ pools
def clockwise(ring):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
    return ring if area < 0 else ring[::-1]


def basin(w, ring_, section):
    """A pool with a sloped stone edge. ring_ is the line of the water; the stone rises 1.6 m wide outside it."""
    ring_ = clockwise(ring_)
    w.section(section)
    w.sweep(ring_, [(.85, LEVEL - .70), (0, LEVEL), (-.93, .02), (-.95, .06), (-.96, .13), (-.985, .155), (-1.44, .155), (-1.465, .13), (-1.465, -.15)], EDGE, True)
    w.section(section + "_water")
    n = len(ring_)
    grown = []
    for i in range(n):                                          # the sheet reaches a hand's breadth under the stone
        a, b, c = (Vector(ring_[(i + k) % n]) for k in (-1, 0, 1))
        d0, d1 = (b - a).normalized(), (c - b).normalized()
        m = (Vector((-d0.y, d0.x)) + Vector((-d1.y, d1.x))).normalized()
        grown.append(tuple(b + m * .06))
    flat(w, grown, LEVEL, WATER)


def build_pool(w):
    """The new long pool with everything that belongs to its two sides."""
    basin(w, POOL, "edge")
    w.section("walks")
    for s in (-1, 1):
        x = s * WALK
        ribbon(w, [(x, -82.0), (x, -214.0)], WALK_W, .035)
        hedge(w, (s * 17.95, -122.0), (s * 17.95, -212.0))
        fence(w, s * FENCE_X, -122.0, -212.0)
        for i in range(6):
            lamp(w, s * 16.55, -128.0 - 16.0 * i)
        for i in range(5):
            w.put(BENCH, s * 19.0, -136.0 - 16.0 * i, .05, 90 if s > 0 else -90, group="benches")
        for i in range(3):
            for j in range(86):
                w.put(GRASS, s * (14.5 + i + .02), -124.0 - j, 0, 90 * w.pick.randrange(4), group="grass")
        for y, k in ((-134.0, 1.0), (-154.5, .92), (-176.0, 1.06), (-197.5, .98)):
            w.put(FLAME, s * 28.2, y, 0, w.pick.uniform(0, 360), k * 1.12, group="trees")
    ribbon(w, [(-WALK + 2.6, -119.8), (WALK - 2.6, -119.8)], 3.4, .032)


def build_ponds(w):
    for name, line in PONDS.items():
        basin(w, line, name)


def ribbon(w, path, wide, z=.035, edging=True):
    """A paved walk with a stone edge on both sides."""
    h = wide / 2
    k = .14 if edging else 0
    w.sweep(path, [(h - k, z), (-h + k, z)], PATH, caps=False)
    if edging:
        for a, b in ((h, h - .14), (-h + .14, -h)):
            w.sweep(path, [(a, -.10), (a, z + .012), (a - .012, z + .022), (b + .012, z + .022), (b, z + .012), (b, -.10)], EDGE, caps=False)


def fence(w, x, y0, y1):
    """Low piers of marble with panels of wrought iron between them."""
    n = max(1, round(abs(y1 - y0) / 3.0))
    s = (y1 - y0) / n
    panel = scroll_rail(2.40, .74, PARK, .011)
    lo, hi = sorted((y0, y1))
    w.sweep([(x, hi), (x, lo)], [(.17, -.15), (.17, .20), (.14, .23), (-.14, .23), (-.17, .20), (-.17, -.15)], MAR)
    post = make("garden_pier", lambda b: (b.box((-.27, -.27, -.1), (.27, .27, .16), MAR, .015, ("-z",)), b.box((-.23, -.23, .16), (.23, .23, .98), MAR, .015), b.box((-.175, -.245, .34), (.175, .245, .84), MAR, .012), b.box((-.245, -.175, .34), (.245, .175, .84), MAR, .012), b.box((-.30, -.30, .98), (.30, .30, 1.08), MAR, .02), b.box((-.24, -.24, 1.08), (.24, .24, 1.14), MAR, .02)), lambda b: b.box((-.25, -.25, 0), (.25, .25, 1.1), MAR))
    for i in range(n + 1):
        w.put(post, x, y0 + i * s, 0)
        if i < n:
            w.put(panel, x, y0 + (i + .5) * s, .23, 90, ((abs(s) - .48) / 2.40, 1, 1))


# ------------------------------------------------------------------ before the steps
def build_forecourt(w):
    """The D-shaped walk of the map, lawns and clipped hedges inside it, a plain figure where the map shows a statue, the beds down to the pool."""
    w.section("walks")
    X, Y = TERRACE
    ribbon(w, [(-34.0, -45.6), (34.0, -45.6)], 7.0, .030)
    whole = [(-x, y) for x, y in D_WALK[::-1]] + D_WALK[1:]
    ribbon(w, whole, 4.0, .040)
    for s in (-1, 1):
        ribbon(w, [(s * 29.5, -75.2), (s * 86.0, -75.2)], 3.0, .033)
        ribbon(w, [(s * (X + 3.5), 36.0), (s * (X + 3.5), -45.6), (s * 34.0, -45.6)], 3.0, .026)
    w.section("beds")
    for s in (-1, 1):
        for y in (-52.5, -62.5):                                # hedges across the D
            hedge(w, (s * 3.0, y), (s * 26.5, y))
            w.put(CONE, s * 2.2, y, 0, 40 * s, group="shrubs")
            w.put(BALL, s * 27.4, y, 0, 70 * s, group="shrubs")
        hedge(w, (s * 7.5, -84.5), (s * 23.0, -73.5))
        for a, b in (((3.2, -97.5), (15.8, -97.5)), ((3.2, -116.0), (15.8, -116.0)), ((3.0, -98.0), (3.0, -115.6)), ((16.0, -98.0), (16.0, -115.6))):
            hedge(w, (s * a[0], a[1]), (s * b[0], b[1]))
        for x, y in ((3.0, -97.4), (16.0, -97.4), (3.0, -116.1), (16.0, -116.1)):
            w.put(CONE, s * x, y, 0, x * 31 + y, group="shrubs")
        for i in range(10):
            w.put(FLOWERS, s * (5.0 + i), -99.4, 0, 180 * (i % 2), group="flowers")
            w.put(FLOWERS, s * (5.0 + i), -114.2, 0, 180 * (i % 2), group="flowers")
        w.put(BALL, s * 9.5, -106.8, 0, 12, 1.25, group="shrubs")
        for i, x in enumerate((17.5, 21, 25, 29, 33, 37.5, 42, 46.5, 51)):      # along the foot of the terrace
            w.put(CONE if i % 3 == 1 else BALL, s * x, -Y - 1.55, 0, x * 40, w.pick.uniform(.85, 1.15), group="shrubs")
        hedge(w, (s * 40.0, -49.6), (s * 57.0, -49.6))
        for x, y in ((33.8, -50.2), (33.8, -72.4), (20.0, -88.6), (8.5, -95.4), (47.0, -43.4), (16.6, -43.0)):
            lamp(w, s * x, y)
        for y in (-55.0, -60.0, -67.0):
            w.put(BENCH, s * 27.9, y, .05, -90 if s > 0 else 90, group="benches")
        w.put(BANYAN, s * 47.5, -100.5, 0, 30 if s < 0 else 200, 1.42 if s < 0 else 1.30, group="trees")
    # the figure
    w.box((-1.9, -74.6, -.1), (1.9, -70.8, .30), FLOOR, .03, ("-z",))
    w.box((-1.4, -74.1, .30), (1.4, -71.3, .60), MAR, .03, ("-z",))
    w.box((-1.0, -73.7, .60), (1.0, -71.7, 2.35), MAR, .03)
    w.box((-.80, -73.76, .85), (.80, -71.64, 2.1), MAR, .025)
    w.box((-1.15, -73.85, 2.35), (1.15, -71.55, 2.60), MAR, .04)
    w.put(figure("boatwoman", MAR), 0, -72.7, 2.60, 0, 1.0)


def build_lawn(w):
    """The lawn sheet with the pools cut out. In the game the terrain can take its place."""
    hole = lambda r: [(x, y, 0) for x, y in clockwise(grow(r, 1.40))]
    outer = [(-92, -219), (92, -219), (92, -38), (-92, -38)]
    w.poly([(x, y, 0) for x, y in outer], LAWN, (0, 1), [hole(POOL), hole(PONDS["south_west"]), hole(PONDS["south_east"])])


def grow(ring_, d):
    c = (sum(x for x, _ in ring_) / len(ring_), sum(y for _, y in ring_) / len(ring_))
    return [(x + math.copysign(d, x - c[0]), y + math.copysign(d, y - c[1])) for x, y in ring_]
