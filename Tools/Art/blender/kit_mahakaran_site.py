"""The ground round the old secretariat: footpaths, the setts of the front road, the garden down to Lal Dighi, planting, and plain
neighbours. Origin and axes are those of the secretariat model (kit_landmark_lib.py): metres, X east, Y north, pavement at z = 0.

From the map (KolkataGeo, OpenStreetMap, ODbL; ../landmarks/mahakaran_site.json): footpath blocks, garden, tram yard, roads, buildings with
their heights, the places of the trees. Ours: the broad walk from the front to the steps, hedges and beds, and which tree stands where.
"""
import json
import math
import os
import random

from mathutils import Vector

import kit_landmark_lib as lib
import kit_mahakaran_street as street
import kit_renew_lib as rl  # noqa: F401
from kit_landmark_lib import lerp
from kit_landmark_tank import WATER

MAP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "landmarks", "mahakaran_site.json"), encoding="utf-8"))
TANK_AT = (-45.91, -159.42)                                   # the tank's pivot seen from the secretariat's
ROAD, KERB = -.15, "renew_granite"
OUT = Vector((-.3588, -.9334))                                # straight out of the front


def north(ring):
    """A mapped ring (Y south) as an anticlockwise loop with Y north."""
    pts = [(x, -y) for x, y in ring]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def grown(ring, by):
    """An anticlockwise loop moved outwards."""
    out = []
    for i, p in enumerate(ring):
        a, b = Vector(ring[i - 1]), Vector(ring[(i + 1) % len(ring)])
        d0, d1 = (Vector(p) - a).normalized(), (b - Vector(p)).normalized()
        n0, n1 = Vector((d0.y, -d0.x)), Vector((d1.y, -d1.x))
        m = (n0 + n1).normalized()
        q = Vector(p) + m * by / max(.4, m.dot(n0))
        out.append((q.x, q.y))
    return out


def slab(m, ring, z, mat, holes=(), kerb=True):
    m.poly([(x, y, z) for x, y in ring], mat, (0, 1), [[(x, y, z) for x, y in h] for h in holes])
    if kerb:
        m.sweep(ring, [(.0, ROAD - .1), (.0, z - .01), (-.01, z + .004), (-.29, z + .004), (-.30, z - .01)], KERB, True)


def tank_ring(by):
    return [(x + TANK_AT[0], y + TANK_AT[1]) for x, y in grown(lib.outline("tank"), by)]


def places():
    """Named points of the plan."""
    ring = tank_ring(0)
    sides = list(zip(ring, ring[1:] + ring[:1]))
    p, q = max(sides, key=lambda s: s[0][1] + s[1][1])
    mid = Vector(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    along = (Vector(p) - Vector(q)).normalized()
    along = along if along.x > 0 else -along                  # west to east along the north bank
    garden = next(north(l["ring"]) for l in MAP["land"] if l["kind"] == 1)
    edge = sorted(zip(garden, garden[1:] + garden[:1]), key=lambda s: -(s[0][1] + s[1][1]) + abs(s[0][0] - s[1][0]) * -.5)[0]
    a, b = (Vector(e) for e in sorted(edge))
    side = street.track_side()
    garden = [(-199.2, -244.8), (side[0][0], -244.8), *side[1:], tuple(b), tuple(a), (-137.2, -56.1)]
    return dict(stage=mid, bank=along, garden=garden, front=(a, b), track_side=side)


def spot(x, y):
    """A point of the secretariat's front frame (x from its west end, y into the building) on the plan."""
    a, b = Vector((-103.61, 39.83)), Vector((103.6, -39.82))
    d = (b - a).normalized()
    return a + d * (x * (b - a).length / 222.0) + Vector((-d.y, d.x)) * y


def stripe(m, a, b, half, z, mat="mahakaran_line"):
    """A flat painted line on the ground from a to b."""
    d = (b - a).normalized()
    n = Vector((-d.y, d.x)) * half
    m.poly([(p.x, p.y, z) for p in (a - n, b - n, b + n, a + n)], mat, (0, 1))


def west_ring(by=0.0):
    """The eight-sided corner block on the plan, grown outwards."""
    import kit_landmark_mahakaran_west as west_end
    return grown([tuple(spot(*p)) for p in west_end.RING + [(0.0, 26.2)]], by)


def ground(out):
    P = places()
    m = out("ground_road")
    far = [(-420, -470), (420, -470), (420, 330), (-420, 330)]
    m.poly([(x, y, ROAD) for x, y in far], "mahakaran_tar_road", (0, 1), [[(x, y, ROAD) for x, y in tank_ring(1.6)]])
    a, b = P["front"]
    paths = [north(l["ring"]) for l in MAP["land"] if l["kind"] in (12, 13)]
    yard = paths[[l["kind"] for l in MAP["land"] if l["kind"] in (12, 13)].index(12)]    # the tram yard lies level with the road
    m = out("ground_paths")
    for ring in paths:
        slab(m, ring, 0 if ring is not yard else ROAD + .012, "mahakaran_footpath" if ring is not yard else "renew_sett", (), ring is not yard)
    slab(m, west_ring(3.4), .008, "renew_sandstone_flag")
    # a border of cut granite where the flags of the forecourt meet the footpath
    p, q = spot(-.9, -.65), spot(222.9, -.65)
    side = (q - p).normalized()
    side = Vector((-side.y, side.x)) * .24
    m.poly([(v.x, v.y, .017) for v in (p - side, q - side, q + side, p + side)], KERB, (0, 1))
    # the lane behind the building: tar laid level with the flags between two granite edges
    a0, b0 = spot(198, 80.0 + 3.6), spot(2, 54.88 + 3.6)
    lane = (b0 - a0).normalized()
    side = Vector((lane.y, -lane.x))
    side = side if side.y > 0 else -side
    m = out("ground_lane")
    stripe(m, a0 + side * 2.6, b0 + side * 2.6, 2.6, .012, "mahakaran_tar")
    for q in (-.12, 5.32):
        stripe(m, a0 + side * q, b0 + side * q, .15, .016, KERB)
    # the front road: tar with its lane marks, as in the photos y11 and y12
    m = out("ground_setts")
    d = (b - a).normalized()
    n = Vector((-d.y, d.x))
    c = [a - d * 2 + n * .2, b + d * 2 + n * .2, b + d * 2 + n * 30, a - d * 2 + n * 30]
    m.poly([(p.x, p.y, ROAD + .01) for p in c], "mahakaran_tar_road", (0, 1))
    wide = 18.0                                                # kerb to kerb at the middle of the front
    for q in (.35, wide - .35):
        stripe(m, a + d * 6 + n * q, b - d * 6 + n * q, .06, ROAD + .016)
    for k in range(int((b - a).length / 6) - 4):
        for q in (wide / 3, wide * 2 / 3):
            p = a + d * (14 + k * 6) + n * q
            stripe(m, p, p + d * 2.4, .07, ROAD + .016)
    for at in (a + d * 8, b - d * 11):                         # a zebra crossing at each end of the front
        for k in range(int(wide / 1.1) - 1):
            p = at + n * (1.2 + k * 1.1)
            stripe(m, p, p + d * 3.6, .27, ROAD + .018)
    # the garden with a flagged walk along the road and round the tank, and the broad walk to the steps
    m = out("ground_garden")
    g = P["garden"]
    slab(m, g, 0, "mahakaran_turf", [tank_ring(1.6)])
    f = m
    walk = tank_ring(6.2)
    f.poly([(x, y, .03) for x, y in walk], "renew_sandstone_flag", (0, 1), [[(x, y, .03) for x, y in tank_ring(1.7)]])
    f.sweep(walk, [(.16, -.05), (.16, .06), (.0, .06), (.0, .02)], KERB, True)
    w = [a + n * -.3, a + n * -5.0, b - d * 3 + n * -5.0, b - d * 3 + n * -.3]
    f.poly([(p.x, p.y, .03) for p in w], "renew_sandstone_flag", (0, 1))
    f.sweep([tuple(w[1]), tuple(w[2])], [(.16, -.05), (.16, .06), (0, .06), (0, .02)], KERB)
    s, t = P["stage"], P["bank"]
    top = Vector((s.x, s.y)) - OUT * 62
    top = top - OUT * ((top - a).dot(n) / OUT.dot(n))         # where the walk meets the road
    side = Vector((-OUT.y, OUT.x))
    q = [s + t * -11 - OUT * 2, s + t * 11 - OUT * 2, top + side * 9, top - side * 9]
    turns = sum(u.x * v.y - v.x * u.y for u, v in zip(q, q[1:] + q[:1]))
    f.poly([(p.x, p.y, .045) for p in (q if turns > 0 else q[::-1])], "renew_sandstone_flag", (0, 1))
    P["walk"] = (Vector((top.x, top.y)), Vector((s.x, s.y)), side)
    long = (s - top).length
    for k in range(7):
        c, h = top - OUT * -(4 + k * (long - 8) / 6.0) * 1.0, lerp(9, 11, (4 + k * (long - 8) / 6.0) / long) - .2
        ring = [c - side * h - OUT * .16, c + side * h - OUT * .16, c + side * h + OUT * .16, c - side * h + OUT * .16]
        turns = sum(u.x * v.y - v.x * u.y for u, v in zip(ring, ring[1:] + ring[:1]))
        f.poly([(p.x, p.y, .052) for p in (ring if turns > 0 else ring[::-1])], KERB, (0, 1))
    for u, v in ((q[1], q[2]), (q[3], q[0])):
        f.sweep([tuple(u), tuple(v)], [(.18, -.05), (.18, .09), (-.18, .09), (-.18, .02)], KERB)
    # the churchyard, the painted kerbs, the marks on the other roads, the tram track
    m = out("ground_church")
    slab(m, street.ISLAND, 0, "mahakaran_turf")
    import kit_mahakaran_around as around
    for q in ([(-7.6, -3.5), (7.6, -3.5), (7.6, 0), (-7.6, 0)],):
        m.poly([(x, y, .03) for x, y in around.church_frame(q)], "mahakaran_footpath", (0, 1))
    for q in (street.STALLS, street.SHOPWALK):
        m.poly([(x, y, .012) for x, y in q], "mahakaran_footpath", (0, 1))
        m.sweep(q, [(0, ROAD - .1), (0, .012)], KERB, True)
    m = out("kerb_paint")
    main = [r for r in paths if r is not yard]
    for ring in main + [g, street.ISLAND]:
        street.painted_kerb(m, [p for p in ring], .004, lambda p: not _inside(p, west_ring(3.3)))
    street.painted_kerb(m, west_ring(3.4), .012, lambda p: not any(_inside(p, r) for r in main))
    for q in (street.STALLS, street.SHOPWALK):
        street.painted_kerb(m, q, .014, lambda p: not any(_inside(p, r) for r in paths))
    street.marks(out("marks"), main + [g, street.ISLAND, street.STALLS, street.SHOPWALK])
    street.tracks(out("tram_track"))
    m = out("water")
    m.poly([(x, y, WATER) for x, y in tank_ring(-.9)], "mahakaran_water", (0, 1))
    return P


# ------------------------------------------------------------ planting: each function fills a pwkit.Part
def renewed(ident):
    """A piece of the renewed street kit under this family's name."""
    def fn(p):
        import pwkit
        import kit_renewstreet  # noqa: F401
        pwkit.PIECES[ident][0](p)
    return fn


def bed(p, L=6.0, w=1.5, h=.52):
    """A raised stone bed before the front, planted; a bench high edge."""
    for lo, hi in (((-L / 2, -w / 2, 0), (L / 2, -w / 2 + .20, h - .07)), ((-L / 2, w / 2 - .20, 0), (L / 2, w / 2, h - .07)), ((-L / 2, -w / 2 + .2, 0), (-L / 2 + .2, w / 2 - .2, h - .07)), ((L / 2 - .2, -w / 2 + .2, 0), (L / 2, w / 2 - .2, h - .07))):
        p.box(lo, hi, "renew_sandstone_cut", .012)
    e = .05
    for lo, hi in (((-L / 2 - e, -w / 2 - e, h - .07), (L / 2 + e, -w / 2 + .27, h)), ((-L / 2 - e, w / 2 - .27, h - .07), (L / 2 + e, w / 2 + e, h)), ((-L / 2 - e, -w / 2 + .27, h - .07), (-L / 2 + .27, w / 2 - .27, h)), ((L / 2 - .27, -w / 2 + .27, h - .07), (L / 2 + e, w / 2 - .27, h))):
        p.box(lo, hi, "renew_granite", .014)
    p.box((-L / 2 + .2, -w / 2 + .2, h - .2), (L / 2 - .2, w / 2 - .2, h - .06), "renew_soil", 0)
    import kit_mahakaran_trees as kt
    n = int(L / .62)
    for row, (y, r, mat, bloom) in enumerate(((-.34, .26, "mahakaran_leaf_gold", None), (.02, .30, "mahakaran_leaf_herb", ("mahakaran_petal_magenta", .35, .042, .75)), (.32, .34, "mahakaran_leaf_dark", None))):
        clouds = [(-L / 2 + .5 + k * (L - 1.0) / (n - 1) + p.rng.uniform(-.06, .06), y + p.rng.uniform(-.04, .04), h + .06 + .13 * row, r * p.rng.uniform(.85, 1.2), .95) for k in range(n)]
        kt.cushion(p, 40 + row, clouds, (.040, .052, .062)[row], .5, (2, 3, 3)[row], (.10, .16, .18)[row], (230, 170, 130)[row], mat, bloom, stems=False)


PLANTS = {
    "bed": bed,
    "bench": renewed("kit.renewstreet.bench_180"),
    "bin": renewed("kit.renewstreet.bin_pair"),
    "pot": renewed("kit.renewstreet.planter_pot"),
    "bollard": renewed("kit.renewstreet.bollard"),
}


def _rear(p):
    """Between the rear wall and the far side of its lane."""
    a, b = spot(206, 81.1), spot(-7, 53.8)
    d = (b - a).normalized()
    return 0 < (p - a).dot(d) < (b - a).length and abs((p - a).dot(Vector((-d.y, d.x)))) < 9.5


def layout(P, listed):
    """Instances: (asset, x, y, z, yaw in degrees as Blender turns, scale)."""
    rng, rows = random.Random(9), []
    e_side = Vector((.9334, -.3588))
    face_in = math.degrees(math.atan2(.9334, .3588))

    trees = {}
    plants = {"hedge": "green_hedge", "bush_low": "green_gold", "bush_flower": "green_croton", "bush_round": "green_dark"}

    def put(what, p, yaw=None, s=1.0, z=.0):
        what = plants.get(what, what)
        rows.append((what, round(p[0], 3), round(p[1], 3), z, round(rng.uniform(0, 360) if yaw is None else yaw, 1), round(s, 3)))
    a, b = P["front"]
    d = (b - a).normalized()
    n = Vector((-d.y, d.x))
    yaw = math.degrees(math.atan2(d.y, d.x))
    top, stage, side = P["walk"]
    out = (stage - top).normalized()
    # garden edge on the road: hedge and beds behind the flagged strip, open at the broad walk
    length = (b - a).length
    for i in range(int(length / 2) - 2):
        p = a + d * (2 * i + 3) - n * 5.7
        if abs((p - top).dot(d)) < 13:
            continue
        put("hedge", p, yaw)
        if i % 2 == 0:
            put(("bush_flower", "bush_low", "bush_round")[(i // 2) % 3], p - n * 1.35, None, rng.uniform(.8, 1.1))
        else:
            put("bush_low", p - n * 1.25, None, rng.uniform(.8, 1.1))
    # both sides of the broad walk: low flowers in front, round shrubs behind, a slim debdaru every 12 m
    reach = (stage - top).length
    turn = math.degrees(math.atan2(out.y, out.x))
    for s in (-1, 1):
        k = 7.0
        while k < reach - 8:
            half = lerp(9, 11, k / reach) + .9
            p = top + out * k + side * s * -half
            put("hedge", p, turn)
            put("bush_flower" if int(k / 2) % 2 else "bush_low", p - side * s * 1.2, None, rng.uniform(.8, 1.05))
            if int(k / 2) % 3 == 1:
                put("bush_round", p - side * s * 2.6, None, rng.uniform(1.0, 1.35))
            k += 2.0
    # behind the walk round the tank: a low border that leaves the front in sight
    t = P["bank"]
    inland = Vector((-t.y, t.x))
    for i in range(-24, 25):
        if abs(i * 2.1) < 13.5:
            continue
        p = stage + t * (i * 2.1) + inland * 7.6
        put("hedge" if i % 5 else "bush_round", p, math.degrees(math.atan2(t.y, t.x)))
        put(("bush_flower", "bush_low", "bush_round", "bush_low")[i % 4], p + inland * 1.4, None, rng.uniform(.85, 1.2))
        if i % 3 == 0:
            put("bush_round", p + inland * 3.4, None, rng.uniform(1.1, 1.5))
    # trees: where the map has them, the kind by the room there is; a dense row before the front, open in the middle, as in the photographs;
    # coconut palms round the water; small flowering ones on the lawns, so that the front is seen over the water between them
    e = Vector((.9334, -.3588))
    walls = [north(q["ring"]) for q in MAP["buildings"] if q["h"] > 2] + [lib.outline("secretariat"), west_ring(0)] + [[(x - 197.83, y - 71.09) for x, y in lib.outline("posthouse")]]

    blocks = [grown(q, -.9) for q in [north(l["ring"]) for l in MAP["land"] if l["kind"] == 13] + [P["garden"], street.ISLAND]]

    def room_at(p):
        """Distance from p to the nearest wall, 0 inside."""
        best = 99.0
        for ring in walls:
            if abs(ring[0][0] - p.x) + abs(ring[0][1] - p.y) > 260:
                continue
            if _inside(p, ring):
                return 0
            for q0, q1 in zip(ring, ring[1:] + ring[:1]):
                q0, q1 = Vector(q0), Vector(q1)
                t = max(0, min(1, (p - q0).dot(q1 - q0) / max((q1 - q0).length_squared, 1e-6)))
                best = min(best, (p - q0 - (q1 - q0) * t).length)
        return best

    def tree(kind, p, s=1.0, apart=4.0):
        p = Vector(p)
        if street.on_track(p) or (abs(p.x) < 200 and not any(_inside(p, q) for q in blocks)) or _inside(p, tank_ring(6.7)) or any(math.dist(p, q) < apart for q in trees):
            return False
        if abs((p - top).dot(side)) < 13 and 12 < p.dot(OUT) < 118:
            return False
        trees[(p.x, p.y)] = kind
        put("tree_" + kind, p, None, s * rng.uniform(.92, 1.08), -.02)
        return True
    for i, u in enumerate((-101, -92.5, -83, -73.5, -64, -55, -45.5, -36, -26, 27, 36.5, 46, 55.5, 65, 75, 84.5, 94)):
        if u < 60 and not -40 < u < 30:
            tree(("front_a", "front_b", "radha", "front_a", "neem", "front_b")[(i * 5 + i // 3) % 6], e * (u + rng.uniform(-1, 1)) + OUT * (10.9 + rng.uniform(-.4, .5)), rng.uniform(1.0, 1.2))
    # photo 12: before the east corner a wall of leaves up to the third floor, bougainvillea in it
    for u, v, kind, s in ((62.5, 11.0, "front_a", 1.1), (68.5, 11.0, "neem", .95), (74.5, 11.0, "front_d", 1.0), (79.6, 10.9, "front_c", .95), (84.6, 10.7, "front_d", 1.12), (89.6, 10.8, "front_c", 1.0), (97.8, 10.6, "front_d", 1.05), (103.2, 10.5, "front_a", 1.12), (108.5, 9.3, "front_c", 1.0)):
        tree(kind, e * u + OUT * v, s, 3.5)
    # photo 13: two tall palms before the portico and full trees close beside it
    for u, v, kind, s in ((-22.0, 11.0, "palm_a", 1.05), (-13.0, 11.0, "palm_c", .92), (12.2, 11.2, "front_a", .80), (16.8, 11.2, "front_c", .84), (22.4, 11.0, "front_d", 1.0), (30.0, 11.2, "front_a", 1.0), (-37.0, 11.2, "front_b", 1.05)):
        tree(kind, e * u + OUT * v, s, 3.4)
    # and what grows under them, close behind the railing
    under = random.Random(31)
    for i in range(int((108 + 101) / 1.45)):
        u = -101 + i * 1.45
        thick = u > 72
        if abs(u + 1) < 10.6 or any(abs(u - q) < 1.0 for q in range(-99, 118, 18)) or not thick and i % 9 in (6, 7, 8):
            continue
        what, s = under.choice((("green_bougain", 1.25), ("green_dark", 1.35), ("green_areca", .95), ("green_bougain", 1.0), ("green_croton", 1.3)) if thick else (("green_dark", 1.0), ("green_croton", 1.05), ("green_gold", 1.2), ("green_areca_low", .9), ("green_bougain", .8)))
        put(what, e * (u + under.uniform(-.3, .3)) + OUT * (12.45 - max(0, u - 40) * .012 + under.uniform(-.12, .10)), None, s * under.uniform(.88, 1.12))
    for x, y in MAP["trees"]:
        p = Vector((x, -y))
        r = room_at(p)
        u, v = p.dot(e), p.dot(OUT)
        if r < 2.2 or _rear(p) or _inside(p, west_ring(9.0)) or (abs(u) < 118 and -4 < v < 16) or street.kerb_from(p, Vector((1, 0)), [street.ISLAND], .8) < .7:
            continue
        lawns = abs(u) < 104 and 30 < v < 116
        if lawns:
            tree("small" if abs(u) < 58 else rng.choice(("radha", "krishna", "front_b")), p, rng.uniform(.8, 1.0))
        else:
            kinds = ["rain_a", "rain_b", "fig", "neem"] if r > 9.5 else ["rain_b", "krishna", "radha", "neem"] if r > 6.5 else ["neem", "radha", "front_a"] if r > 3.6 else ["front_b", "small"]
            tree(rng.choice(kinds), p, 1.0, 6.0)
    for u, v, kind in ((-108, 88, "rain_a"), (100, 60, "rain_b"), (-112, 52, "rain_b"), (-66, 40.5, "krishna"), (74, 38, "radha"), (-88, 44, "front_a"), (91, 41, "front_a"), (-31, 42, "small"), (34, 41, "small"), (52, 44, "krishna"),
                       (-50, 88, "radha"), (47, 86, "front_b"), (-74, 98, "fig"), (76, 100, "rain_b"),
                       (-24, 66, "small"), (-55, 65, "radha"), (-90, 71, "rain_b"), (-92, 104, "neem"), (-56, 105, "krishna"), (-30, 100, "small"), (24, 64, "small"), (54, 67, "front_a"), (92, 77, "rain_b"), (87, 98, "neem"), (28, 98, "small")):
        tree(kind, e * u + OUT * v, 1.0, 6.5)
    w0, w1 = Vector((-137.2, -56.1)), Vector((-199.2, -244.8))      # large old trees lean over the west road and its railing
    for i in range(9):
        q = Vector((-115.3, 10.7)).lerp(w0, .35 + i * .5) if i < 2 else w0.lerp(w1, (i - 1.6) / 7.2)
        tree(("rain_b", "neem", "rain_a", "radha", "rain_b", "fig", "rain_a", "krishna", "rain_b")[i], q + Vector((.95, -.31)) * 5.2, 1.0, 7.5)
    for q in ((131, -61.5), (150.5, -52), (160.5, -14), (163.2, 18), (152, 24), (127, -22), (141, 14)):   # the churchyard
        tree(("front_b", "neem", "front_a", "neem", "small", "small", "front_a")[int(q[0]) % 7], q, .9, 4.0) if q[1] > -60 else None
    ring = tank_ring(8.4)
    k = 0
    for q0, q1 in zip(ring, ring[1:] + ring[:1]):                  # the palms
        q0, q1 = Vector(q0), Vector(q1)
        n_ = int((q1 - q0).length / 8.5)
        for i in range(n_):
            p = q0.lerp(q1, (i + .5) / n_) + Vector((rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)))
            k += 1
            if k % 7 == 3 or abs((p - stage).dot(t)) < 15 and (p - stage).length < 22 or room_at(p) < 3:
                continue
            tree("palm_" + "abacbcab"[k % 8], p, rng.uniform(.85, 1.1), 3.2)
    # low palms, bougainvillea over the railing, leaves on the ground
    for i in range(-13, 14):
        q = e * (i * 8.2 + 3) + OUT * 0
        q = q + n * ((a - q).dot(n) - 2.6)
        if abs((q - top).dot(side)) > 13 and abs(i) < 13:
            put(("green_areca_low", "green_bougain", "green_areca")[i % 3], q, None, rng.uniform(.8, 1.05))
    for (x, y), kind in list(trees.items()):
        if kind in ("radha", "krishna", "front_b", "front_d") and abs(x) < 130:   # petals lie only under what flowers
            put("green_fallen", (x, y), None, 1.0, .0 if Vector((x, y)).dot(OUT) < 16 or _inside((x, y), P["garden"]) else 0)
    # pots of winter flowers between the walk and its hedge, in groups of one colour
    for s in (-1, 1):
        for i in range(int((reach - 16) / .62)):
            k = 7 + i * .62
            if i % 16 < 13:
                put("green_pot_" + ("yellow", "purple", "white", "rust")[(i // 16 + (s > 0)) % 4], top + out * k + side * s * -(lerp(9, 11, k / reach) + .40), None, rng.uniform(.85, 1.05))
    # two oval flower beds in each lawn, low at the rim and full in the middle
    for u, v, a0, b0 in ((-37, 56, 13, 4.2), (37, 55, 13, 4.2), (-37, 74, 10, 3.6), (35, 73, 9, 3.6), (-72, 62, 10, 4.0), (72, 60, 10, 4.0)):
        for ring, what, step in ((1.0, "bush_low", 1.15), (.70, "bush_flower", 1.35), (.34, "bush_round", 1.6)):
            count = max(4, int(2 * math.pi * ring * math.sqrt((a0 * a0 + b0 * b0) / 2) / step))
            for i in range(count):
                w = 2 * math.pi * i / count
                q = e * (u + a0 * ring * math.cos(w)) + OUT * (v + b0 * ring * math.sin(w))
                if not _inside(q, tank_ring(7.5)) and abs((q - top).dot(side)) > 13:
                    put(what, q, None, rng.uniform(.75, .95) if ring == 1 else rng.uniform(.85, 1.1))
    # raised beds on the footpath before the four ranges, pots beside the entrance
    face = math.degrees(math.atan2(e.y, e.x))
    for c in (-34.2, 34.2, -78.4, 78.4):
        for k in (-1, 0, 1):
            put("bed", e * (c + k * 8.6) + OUT * 4.6, face)
    for u in (-17.6, -6.9, 6.9, 17.6):
        put("pot", e * u + OUT * 1.7, None, 1.25)
        put("green_areca_low", e * u + OUT * 1.7, None, .62, .52)
    # behind the building: raised beds along the wall under the glass roof, round shrubs beside the carriage way
    p0, p1 = spot(205.76, 81.01), spot(-6.4, 53.82)
    back = (p1 - p0).normalized()
    out_n = Vector((back.y, -back.x))
    out_n = out_n if out_n.y > 0 else -out_n
    turned = math.degrees(math.atan2(back.y, back.x))
    s0 = 213.9 / 57
    for c in range(3, 54, 9):                                  # the straight parts between the blocks
        for k in (2.9, 4.9):
            put("bed", p0 + back * ((c + .5 + k) * s0) + out_n * 1.05, turned)
    for q in (-3.6, 3.6):
        put("pot", p0 + back * (21.5 * s0 + q) + out_n * 1.75, None, 1.1)
        put("bush_low", p0 + back * (21.5 * s0 + q) + out_n * 1.75, None, .5, .46)
    # the four courts: a planted square with a small tree at each end, benches round it
    for ring in range(1, 5):
        h = lib.outline("secretariat", ring)
        c = Vector((sum(q[0] for q in h) / len(h), sum(q[1] for q in h) / len(h)))
        ax = Vector((.3588, .9334))                            # into the building
        if ring == 4:
            c -= ax * 3
        for f in (-1, 1):
            put("tree_small", c + ax * (f * 6.2), None, .85, .0)
            for u in (-1, 1):
                put("bed", c + ax * (f * 5.0) + e_side * (u * 5.6), face_in)
                put("bush_flower", c + ax * (f * 9.3) + e_side * (u * 3.0), None, .9)
                put("bush_low", c + ax * (f * 9.6) + e_side * (u * 1.2), None, .9)
                put("bench", c + ax * (f * 1.9) + e_side * (u * 5.6), face_in + (0 if u < 0 else 180))
        for k in range(12):
            w = 2 * math.pi * k / 12
            put(("bush_low", "bush_flower", "bush_low")[k % 3], c + ax * (2.6 * math.sin(w)) + e_side * (2.6 * math.cos(w)), None, rng.uniform(.75, 1.0))
        put("bush_round", c, None, 1.4)
    # benches look at the water from the walk round the tank and stand along the broad walk; a pair of bins now and then
    for i in range(-3, 4):
        if i:
            put("bench", stage + t * (i * 15.5 + (4 if i > 0 else -4)) + inland * 5.3, math.degrees(math.atan2(t.y, t.x)))
    for s in (-1, 1):
        for k in range(3):
            half = lerp(9, 11, (18 + k * 16) / reach)
            put("bench", top + out * (18 + k * 16) + side * s * -(half - .8), turn + (90 if s > 0 else -90) + 90)
        put("bin", top + out * 26 + side * s * -8.6, turn)
    for k in range(-5, 6):
        put("bollard", top + d * (k * 1.7) - n * .75, None)
    return rows


def _inside(p, ring):
    hit = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            hit = not hit
    return hit


def lamps(w, P):
    """Lamps, railings, signals and tram poles (kit_mahakaran_street.py)."""
    import kit_mahakaran_around as around
    walls = [r for r, _ in around.footprints().values()] + [[(x + around.POST_AT[0], y + around.POST_AT[1]) for x, y in lib.outline("posthouse")]]

    def blocked(p, r):
        return any(_inside(p, grown(q, r)) for q in walls if abs(q[0][0] - p.x) + abs(q[0][1] - p.y) < 160)
    land = [north(l["ring"]) for l in MAP["land"] if l["kind"] == 13]
    return street.furnish(w, P, land, P["garden"], tank_ring, blocked)


def lawn(P, placed):
    """Where single blades of grass stand: every free square metre of the garden and the churchyard."""
    import kit_mahakaran_around as around
    a, b = P["front"]
    d = (b - a).normalized()
    n = Vector((-d.y, d.x))
    top, stage, side = P["walk"]
    tank, rng, rows = tank_ring(6.6), random.Random(2), []
    walls = [grown(r, .5) for r, _ in around.footprints().values()]
    beds = [Vector((x, y)) for what, x, y, z, yaw, s in placed if what in ("green_dark", "green_croton", "green_gold") and z < .1]
    grid = {}
    for q in beds:
        grid.setdefault((int(q.x), int(q.y)), []).append(q)
    for ring, inset in ((P["garden"], .8), (street.ISLAND, 1.3)):
        ring = grown(ring, -inset)
        near = [w for w in walls if any(_inside(p, grown(ring, 4)) for p in w)]
        x0, x1, y0, y1 = (f(p[i] for p in ring) for i in (0, 1) for f in (min, max))
        for i in range(int(x1 - x0)):
            for j in range(int(y1 - y0)):
                p = Vector((x0 + i + .5, y0 + j + .5))
                if not _inside(p, ring) or _inside(p, tank) or any(_inside(p, w) for w in near):
                    continue
                if inset < 1 and ((p - a).dot(n) > -5.7 or (abs((p - top).dot(side)) < 11.7 and (p - top).dot(OUT) > -2 and (p - stage).dot(OUT) < 2)):
                    continue
                if any((p - q).length < .5 for gx in (-1, 0, 1) for gy in (-1, 0, 1) for q in grid.get((int(p.x) + gx, int(p.y) + gy), ())):
                    continue
                rows.append(("green_lawn", round(p.x, 2), round(p.y, 2), .0, 90.0 * rng.randrange(4), round(rng.uniform(1.0, 1.15), 2)))
    return rows
