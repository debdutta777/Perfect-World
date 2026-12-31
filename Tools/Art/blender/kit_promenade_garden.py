"""Planting of the riverfront: border beds, clipped hedges, lawn, royal palm, fan palm. Frame and helpers: kit_promenade_lib.py.

Leaves are the painted cards of the renewed city (renew_leaf_*, trees_palm_leaf) and one plain leaf blade of our own for the fan palm. Heights
[E]: hedge 0.45 m, shrubs to 1.1 m, royal palm 13 m, fan palm 8 m, both common on Kolkata's park walks.
"""
import math

from mathutils import Vector

from kit_landmark_lib import PI, lerp, make
from kit_promenade_lib import BOUGAIN, HERB, SOIL, UP, WHITE, blade, bush, card, hedge, soft, solid

BED = 2.4


def bed(b, seed, tall=True, long=6.0):
    """A border bed along the promenade: low white kerb, clipped hedge in front, flowers, shrubs behind. Its front is y = 0."""
    b.rng.seed(seed)
    h = long / 2
    for y in (0, BED - .14):
        b.box((-h, y, -.06), (h, y + .14, .20), WHITE, .018, ("-z", "-x", "+x"))
    b.poly([(-h, .1, .14), (h, .1, .14), (h, BED - .1, .14), (-h, BED - .1, .14)], SOIL, (0, 1))
    hedge(b, -h, h, .22, .66, .52, .10)
    n = round(long / .62)
    for i in range(n):                                    # a ribbon of flowers in drifts, never one plant like the next
        x = -h + (i + .5) * long / n
        drift = math.sin((x + seed) * 1.05)
        kind = BOUGAIN if drift > .15 else "prom_leaf_gold" if drift > -.45 else HERB
        bush(b, (x + b.rng.uniform(-.08, .08), 1.02 + b.rng.uniform(-.06, .08), .12), (.36, .30, .44 + b.rng.uniform(0, .14)), 30, kind, .22)
    x = -h + .5
    while x < h - .3:
        r = b.rng.uniform(.42, .66)
        up = (b.rng.uniform(.8, 1.15) if tall else b.rng.uniform(.5, .68))
        bush(b, (min(x, h - r * .7), 1.70 + b.rng.uniform(-.08, .1), .10), (r, .50, up), int(46 + 60 * r * up), b.rng.choice((HERB, HERB, "prom_leaf_gold", "renew_leaf_neem")), .30)
        x += r * 1.65


for _n, _s, _t in (("a", 3, True), ("b", 8, True), ("c", 12, False), ("d", 19, False)):
    solid(make("bed_" + _n, lambda b, s=_s, t=_t: bed(b, s, t), lambda b, s=_s, t=_t: bed(b, s, t)), ("box", (-3, 0, 0), (3, BED, .6)))


def hedge_piece(b):
    hedge(b, -1.5, 1.5, -.25, .25, .62)


solid(make("hedge_300", hedge_piece, hedge_piece), ("box", (-1.5, -.25, 0), (1.5, .25, .62)))


def lawn(b):
    """6 x 6 m of turf, a hand's breadth crowned so that rain runs off, with real blades along the edge that people see."""
    n = 6
    z = lambda x, y: .02 + .03 * math.cos(x / 3 * PI / 2) * math.cos((y - 3) / 3 * PI / 2) if not b.far else .02
    b.grid([[(lerp(-3, 3, i / n), lerp(0, 6, j / n), z(lerp(-3, 3, i / n), lerp(0, 6, j / n))) for i in range(n + 1)] for j in range(n + 1)], "renew_turf", [i for i in range(n + 1)], [j for j in range(n + 1)])


solid(make("lawn_600", lawn, lawn), ("box", (-3, 0, -.3), (3, 6, .03)))


def grass(b):
    """1.5 x 1.5 m of standing blades; instanced over the first metres of a lawn."""
    n0 = len(b.v)
    for i in range(760):
        x, y = ((i * .754877) % 1 - .5) * 1.5, ((i * .569840) % 1 - .5) * 1.5
        blade(b, x + b.rng.uniform(-.03, .03), y + b.rng.uniform(-.03, .03), 0, b.rng.uniform(.035, .075), b.rng.choice(("prom_grass_a", "prom_grass_a", "prom_grass_b")))
    soft(b, n0, (0, 0, -9), 1.0)


make("grass_patch", grass)


# ------------------------------------------------------------------ palms
def frond(b, top, turn, rise, length, mat="trees_palm_leaf", steps=10, wide=.27, plume=0.0):
    """A feather leaf along a drooping line: two halves folded up from the rib, and for a royal palm a second pair at another angle."""
    out = Vector((math.cos(turn), math.sin(turn), 0))
    p, pitch, line = Vector(top), rise, []
    for i in range(steps + 1):
        line.append((Vector(tuple(p)), pitch))
        p = p + (out * math.cos(pitch) + UP * math.sin(pitch)) * (length / steps)
        pitch -= (.62 + .85 * max(0, math.cos(rise))) / steps * (1.0 + .9 * i / steps)
    side = out.cross(UP).normalized()
    for fold in ((.30, plume) if plume else (.30,)):
        n0, pts, uv, faces = len(b.v), [], [], []
        for i, (q, a) in enumerate(line):
            t = i / steps
            up = UP * math.cos(a) - out * math.sin(a)
            for s in (-1, 0, 1):
                w = length * wide * abs(s)
                pts.append(tuple(q + side * (s * w * math.cos(fold)) + up * (w * math.sin(fold) * (1 - .8 * t)) - UP * (w * .55 * t)))
                uv.append((.25 + s * .246, .01 + .98 * t))
        for i in range(steps):
            for j in range(2):
                k = i * 3 + j
                faces.append((k, k + 3, k + 4, k + 1))
        b.add(pts, faces, mat, [[uv[i] for i in f] for f in faces])
        soft(b, n0, tuple(Vector(top) - UP * 1.6), .8)
    b.tube([tuple(q - UP * .012) for q, _ in line[:7]], [lerp(.034, .008, i / 6) for i in range(7)], "prom_palm_sheath", 6)


def royal_palm(b):
    """Roystonea: a smooth pale trunk with a soft bulge, a green crownshaft, arching plumes. The palm of formal avenues."""
    tall = 9.2
    rad = lambda t: .235 - .03 * t + .045 * math.sin(PI * min(1, t * 1.25)) ** 2 + .10 * math.exp(-t * tall / .30) - .05 * max(0, t - .8) / .2
    rows = [(rad(i / 60) + (.0035 if i % 3 == 0 else 0), -.3 + (tall + .3) * i / 60) for i in range(61)]
    b.lathe(rows, "prom_palm_trunk", 28)
    b.lathe([(rad(1), tall), (.185, tall + .03), (.195, tall + .25), (.165, tall + .8), (.115, tall + 1.3), (.07, tall + 1.7), (.001, tall + 1.9)], "prom_palm_sheath", 20)
    n = 7 if b.far else 19
    for i in range(n):
        t = i / (n - 1)
        frond(b, (0, 0, tall + 1.25 + .45 * (1 - t)), i * 2.39996 + b.rng.gauss(0, .08), 1.35 - 1.55 * t + b.rng.gauss(0, .05), 3.7 * (.82 + .22 * math.sin(PI * min(1, t + .3))), steps=4 if b.far else 10, plume=0 if b.far else .85)
    if not b.far:
        frond(b, (0, 0, tall + 1.7), 1.0, 1.50, 1.9, steps=5, wide=.05)      # the closed spear leaf


solid(make("royal_palm", royal_palm, royal_palm), ("box", (-.28, -.28, 0), (.28, .28, 9)))


def fan_leaf(b, top, turn, rise, stalk, r):
    """A round pleated leaf on a long stalk, its fingers free in the outer half and hanging at the tips."""
    out = Vector((math.cos(turn), math.sin(turn), 0))
    way = out * math.cos(rise) + UP * math.sin(rise)
    hub = Vector(top) + way * stalk
    b.tube([top, tuple(Vector(top) + way * stalk * .5 + UP * .05), tuple(hub)], [.026, .018, .012], "prom_palm_sheath", 5)
    side = out.cross(UP).normalized()
    ahead = way * .92 - UP * .38
    n0, n = len(b.v), 7 if b.far else 26
    for k in range(n):
        a = lerp(-2.35, 2.35, k / (n - 1))
        d = ahead * math.cos(a) + side * math.sin(a)
        w = side * math.cos(a) - ahead * math.sin(a)
        lift = d.cross(w).normalized()
        lift = lift if lift.z > 0 else -lift
        half = r * (2.35 / (n - 1)) * 1.04
        long = r * (.80 + .20 * math.cos(a * .8)) * b.rng.uniform(.94, 1.05)
        rib = lambda t, s: tuple(hub + d * (long * t) + w * (s * half * (t / .55 if t < .55 else (1 - t) / .45 * .96 + .02)) - lift * (abs(s) * .024 * min(1, t * 2)) - UP * (long * .55 * max(0, t - .5) ** 1.6))
        ts = (.02, .28, .55, .78, 1.0)
        rows = [[rib(t, s) for s in (-1, 0, 1)] for t in ts]
        us, vs = [0, .03, .06], [t * long for t in ts]
        b.grid(rows, "prom_fan_leaf", us, vs)
        b.grid([q[::-1] for q in rows], "prom_fan_leaf", us, vs)
    soft(b, n0, tuple(hub - UP * 1.2), .5)


def fan_palm(b):
    """Livistona, the fan palm of the gardens: ringed brown trunk, old leaf bases, a round head."""
    tall = 6.3
    rows = [(.150 + .10 * math.exp(-max(0, i / 70 * tall - .1) / .35) + (.010 if i % 2 else 0) - .02 * i / 70, -.3 + (tall + .3) * i / 70) for i in range(71)]
    b.lathe(rows, "trees_palm_bark", 20)
    b.lathe([(.13, tall), (.21, tall + .12), (.20, tall + .5), (.08, tall + .8), (.001, tall + .85)], "prom_palm_husk", 16)
    n = 9 if b.far else 30
    for i in range(n):
        t = i / (n - 1)
        fan_leaf(b, (0, 0, tall + .35 + .35 * (1 - t)), i * 2.39996 + b.rng.gauss(0, .1), 1.35 - 1.95 * t + b.rng.gauss(0, .05), lerp(.85, 1.25, t), lerp(.80, .92, math.sin(PI * t)))


solid(make("fan_palm", fan_palm, fan_palm), ("box", (-.2, -.2, 0), (.2, .2, 6)))
