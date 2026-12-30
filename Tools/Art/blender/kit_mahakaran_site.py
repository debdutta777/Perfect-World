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
import kit_renew_lib as rl
from kit_landmark_lib import lerp, op
from kit_landmark_parts import TRIM, lamp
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
    return dict(stage=mid, bank=along, garden=garden, front=(a, b))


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
    m.poly([(x, y, ROAD) for x, y in far], "mahakaran_tar", (0, 1), [[(x, y, ROAD) for x, y in tank_ring(1.6)]])
    a, b = P["front"]
    paths = [north(l["ring"]) for l in MAP["land"] if l["kind"] in (12, 13)]
    m = out("ground_paths")
    for ring in paths:
        slab(m, ring, 0, "renew_sandstone_flag")
    slab(m, west_ring(3.4), .008, "renew_sandstone_flag")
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
    m.poly([(p.x, p.y, ROAD + .01) for p in c], "mahakaran_tar", (0, 1))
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
    slab(m, g, 0, "renew_turf", [tank_ring(1.6)])
    f = m
    walk = tank_ring(6.2)
    f.poly([(x, y, .03) for x, y in walk], "renew_sandstone_flag", (0, 1), [[(x, y, .03) for x, y in tank_ring(1.7)]])
    f.sweep(walk, [(.16, -.05), (.16, .06), (.0, .06), (.0, .02)], KERB, True)
    w = [a + n * -.3, a + n * -5.0, b + n * -5.0, b + n * -.3]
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
    m = out("water")
    m.poly([(x, y, WATER) for x, y in tank_ring(-.9)], "mahakaran_water", (0, 1))
    return P


def neighbours(out, reach=330.0):
    """Plain cream neighbours from the map, so that the place does not stand in nothing: walls, flat windows, a cornice, a roof."""
    colours = ("renew_lime_white", "renew_lime_stone", "renew_lime_straw", "renew_lime_pale")
    rng = random.Random(4)
    for b in MAP["buildings"]:
        ring = north(b["ring"])
        c = [sum(p[i] for p in ring) / len(ring) for i in (0, 1)]
        if math.hypot(c[0] + 20, c[1] + 70) > reach or b["h"] < 5:
            continue
        m, wall, h = out("near_" + ("east" if c[0] > 20 else "west") + ("_n" if c[1] > -60 else "_s")), rng.choice(colours), b["h"]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            L = math.dist(p, q)
            if L < .3:
                continue
            with m.at(p[0], p[1], 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))):
                floors, bays = max(1, round(h / 3.9)), int(L / 3.4)
                s = h / floors
                ops = [op((i + .5) * L / bays, 1.3, k * s + (.9 if k else .3), s * .52) for k in range(floors) for i in range(bays)] if L > 3 else []
                m.wall(0, L, -.2, h, ops, wall, .24)
                for o in ops:
                    x, z, a = o["x"], o["z"], o["w"] / 2
                    m.poly([(x - a, .20, z), (x + a, .20, z), (x + a, .20, z + o["h"]), (x - a, .20, z + o["h"])], "renew_glass_old")
                    m.box((x - .03, .14, z), (x + .03, .21, z + o["h"]), "renew_shutter_teak", 0, ("+y", "-z", "+z"))
                    m.box((x - a, .14, z + o["h"] * .66), (x + a, .21, z + o["h"] * .66 + .06), "renew_shutter_teak", 0, ("+y", "-x", "+x"))
                    m.box((x - a - .12, -.12, z - .14), (x + a + .12, .02, z), TRIM, 0, ("+y",))
                    m.box((x - a - .12, -.09, z + o["h"]), (x + a + .12, .02, z + o["h"] + .20), TRIM, 0, ("+y",))
                m.sweep([(0, 0), (L, 0)], [(.0, h - .7), (.35, h - .35), (.35, h), (0, h)], TRIM)
                m.sweep([(0, 0), (L, 0)], [(.0, s - .1), (.16, s), (.16, s + .2), (0, s + .22)], TRIM)
                m.sweep([(0, 0), (L, 0)], [(0, h), (0, h + .9), (-.25, h + .9), (-.25, h)], wall)
        m.poly([(x, y, h + .01) for x, y in ring], "landmark_roof_terrace", (0, 1))


# ------------------------------------------------------------ planting: each function fills a pwkit.Part
def bush(p, r, h, n, mat, size):
    """A clipped round shrub, r wide and h high, foot at z = 0."""
    rows = []
    for i in range(n):
        z = 1 - (i + .5) / n
        a = i * 2.39996
        q = math.sqrt(1 - z * z)
        o = Vector((math.cos(a) * q, math.sin(a) * q, max(.08, z)))
        at = Vector((o.x * r, o.y * r, o.z * h)) * p.rng.uniform(.80, .96)
        lean = (Vector((0, 0, 1)) + o * .9 + Vector((p.rng.gauss(0, .3), p.rng.gauss(0, .3), 0)))
        s = size * p.rng.uniform(.8, 1.2)
        rows.append((at - lean.normalized() * s * .5, lean, s, p.rng.choice("abc"), o))
    rl.leaves(p, rows, mat, .6)


def hedge(p, L=2.0, w=.7, h=.85, mat="renew_leaf_neem"):
    """A clipped hedge, L long on X, tileable."""
    rows, n = [], 460
    for i in range(n):
        x, k = (i + .5) / n * L - L / 2, p.rng.random()
        if k < .36:
            at, face = Vector((x, p.rng.uniform(-w / 2, w / 2), h)), Vector((0, 0, 1))
            along = Vector((p.rng.gauss(0, 1), p.rng.gauss(0, 1), .25))
        else:
            s = 1 if k < .68 else -1
            at, face = Vector((x, s * w / 2, p.rng.uniform(.02, h))), Vector((0, s, .1))
            along = Vector((p.rng.gauss(0, .5), s * .15, 1))
        if i % 9 == 0:                                         # the two ends, seen where a hedge stops
            s = 1 if i % 2 else -1
            at, face = Vector((s * (L / 2 - .02), p.rng.uniform(-w / 2 + .04, w / 2 - .04), p.rng.uniform(.04, h))), Vector((s, 0, .1))
            along = Vector((s * .15, p.rng.gauss(0, .5), 1))
        size = p.rng.uniform(.20, .30)
        rows.append((at - along.normalized() * size * .5 - face * .04, along, size, p.rng.choice("abc"), face))
    rl.leaves(p, rows, mat, .15)
    p.box((-L / 2 + .12, -w / 2 + .12, 0), (L / 2 - .12, w / 2 - .12, h - .14), "mahakaran_hedge_dark", 0)


def street(ident):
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
    for k in range(int(L / .42)):
        x = -L / 2 + .42 + k * (L - .84) / (int(L / .42) - 1)
        for y in (-.30, .02, .32):
            tall = .30 if y < 0 else .42 if y < .1 else .62
            mat = ("renew_leaf_bougain", "renew_leaf_herb", "renew_leaf_herb")[(k // 2) % 3] if y < 0 else ("renew_leaf_neem", "renew_leaf_herb")[(k // 3) % 2] if y < .1 else "renew_leaf_neem"
            rl.tuft(p, x + p.rng.uniform(-.08, .08), y + p.rng.uniform(-.05, .05), h - .07, .24, tall * p.rng.uniform(.8, 1.25), 15, mat, .24)


PLANTS = {
    "bed": bed,
    "bench": street("kit.renewstreet.bench_180"),
    "bin": street("kit.renewstreet.bin_pair"),
    "pot": street("kit.renewstreet.planter_pot"),
    "bollard": street("kit.renewstreet.bollard"),
    "bush_round": lambda p: bush(p, .75, .95, 420, "renew_leaf_neem", .30),
    "bush_low": lambda p: bush(p, .60, .55, 300, "renew_leaf_herb", .26),
    "bush_flower": lambda p: bush(p, .70, .80, 380, "renew_leaf_bougain", .28),
    "hedge": hedge,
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

    def put(what, p, yaw=None, s=1.0, z=.0):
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
    # trees stand where the map has them; before the front only slim ones, so that the facade is seen as in the owner's picture
    pick = {"slim": "SM_renewtrees_debdaru_l0", "rain": "SM_renewtrees_rain_tree_l0", "neem": "SM_renewtrees_neem_l0", "radha": "SM_renewtrees_radhachura_l0"}
    for x, y in MAP["trees"]:
        p = Vector((x, -y))
        if any(_inside(p, north(q["ring"])) for q in MAP["buildings"]) or _inside(p, tank_ring(6.5)) or _inside(p, lib.outline("secretariat")) or _inside(p, west_ring(15.0)) or _rear(p):
            continue
        u, v = (p - Vector((0, 0))).dot(Vector((.9334, -.3588))), p.dot(OUT)
        if abs((p - top).dot(side)) < 13 and 20 < v < 115:
            continue
        before = abs(u) < 116 and 0 < v < 118
        if v < a.dot(OUT) + 7 and before:
            continue                                           # nothing stands between the front and its road, as in the owner's picture
        if before:                                             # the garden rises from the middle outwards: shrubs, small trees, shade trees
            if abs(u) < 62:
                put("bush_round", p, None, rng.uniform(1.5, 2.0))
            elif abs(u) < 92:
                put(pick["radha"], p, None, rng.uniform(.42, .56), -.02)
            else:
                put(pick[rng.choice(("neem", "radha", "neem"))], p, None, rng.uniform(.75, .98), -.02)
            continue
        put(pick[rng.choice(("rain", "neem", "radha", "rain"))], p, None, rng.uniform(.9, 1.15), -.02)
    # a rain tree at each end of the garden frames the view over the water; two small flowering trees stand nearer the walk
    e = Vector((.9334, -.3588))
    for u, v, kind, s in ((-104, 92, "rain", 1.0), (101, 88, "rain", 1.05), (-118, 60, "rain", 1.1), (117, 52, "neem", 1.1), (-54, 47, "radha", .50), (57, 47, "radha", .54), (-80, 46, "radha", .62), (82, 46, "radha", .60)):
        q = e * u + OUT * v
        if not _inside(q, tank_ring(6.5)):
            put(pick[kind], q, None, s, -.02)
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
        put("bush_low", e * u + OUT * 1.7, None, .55, .52)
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
            put(pick["radha"], c + ax * (f * 6.2), None, .34, .0)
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
    """Street lamps on both kerbs of the front road and beside the broad walk."""
    a, b = P["front"]
    d = (b - a).normalized()
    n = Vector((-d.y, d.x))
    top, stage, side = P["walk"]
    for i in range(8):
        p = a + d * (12 + i * ((b - a).length - 24) / 7) - n * 1.0
        if abs((p - top).dot(d)) > 9.5:
            lamp(w, p.x, p.y, .03, 4.2)
    e = Vector((.9334, -.3588))
    for i in range(12):                                        # the footpath before the front: one every 18 m
        q = e * (-99 + i * 18) + OUT * 8.2
        lamp(w, q.x, q.y, 0, 4.2)
    out = (stage - top).normalized()
    for s in (-1, 1):
        for k in range(3):
            p = top + out * (10 + k * 16) + side * s * -(lerp(9, 11, (10 + k * 16) / (stage - top).length) - .7)
            lamp(w, p.x, p.y, .045, 4.2)
