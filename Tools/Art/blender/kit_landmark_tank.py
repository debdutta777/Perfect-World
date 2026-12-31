"""Lal Dighi: the steps, the coping, the railing, two landing stages and the lamps round the tank. Pivot: middle of the mapped water, at
pavement level. The mapped outline is the water's edge; the stone stands outside it. The water sheet itself is not here: its top
belongs 95 cm under the pavement (WATER), so that five steps show above it as in the owner's picture; the city's tile still has it at 30."""
import math

from kit_landmark_lib import along, lerp, op, outline
from kit_landmark_parts import IRON, TRIM, bar_rail, lamp, make, plinth, rail, urn
from kit_landmark_tower import lerp2

STEP, COPE = "renew_sandstone_cut", "renew_granite"
WATER = -.95
STAGE_W = 9.0
STAGE_NORTH = 26.0       # the broad steps before the secretariat, as in the owner's picture


def post():
    def near(b):
        b.box((-.09, -.09, 0), (.09, .09, .10), IRON, .01)
        b.lathe([(.055, .1), (.075, .14), (.05, .2), (.045, .9), (.065, .95), (.065, 1.0), (.045, 1.04), (.05, 1.12), (.075, 1.2), (.06, 1.27), (.001, 1.33)], IRON, 12)
    return make("rail_post_tank", near)


def fence(w, x0, x1, y):
    """The white balustrade of the owner's picture; iron_fence() is the older railing."""
    rail(w, [(x0, y), (x1, y)], .12, 1.0, TRIM, .30, 3.4, .13)


def iron_fence(w, x0, x1, y):
    n = max(1, round((x1 - x0) / 2.0))
    s = (x1 - x0) / n
    panel = bar_rail(round(s - .1, 1), 1.0, IRON, True, .125)
    for i in range(n):
        w.put(panel, x0 + (i + .5) * s, y, .12, scale=((s - .1) / round(s - .1, 1), 1, 1))
    for i in range(n + 1):
        w.put(post(), x0 + i * s, y, .12)


def build_tank(w):
    ring = outline("tank")[::-1]                                  # clockwise: the right hand side of the path is the water
    w.section("steps")
    b = .02
    steps = [(1.8, -1.5), (.82, -1.3), (.80, -.65 - b), (.80 - b, -.65), (.4, -.65), (.4, -.5 - b), (.4 - b, -.5), (0, -.5), (0, -.35 - b), (-b, -.35), (-.4, -.35), (-.4, -.2 - b), (-.4 - b, -.2), (-.8, -.2), (-.8, -.05 - b), (-.8 - b, -.05), (-1.22, -.05)]
    w.sweep(ring, steps, STEP, True)
    w.sweep(ring, [(-1.20, -.06), (-1.20, .10), (-1.225, .12), (-1.775, .12), (-1.80, .10), (-1.80, -.06)], COPE, True)
    sides = list(zip(ring, ring[1:] + ring[:1]))
    north = max(range(4), key=lambda i: sides[i][0][1] + sides[i][1][1])
    longest = sorted(range(4), key=lambda i: -math.dist(*sides[i]))[:2]
    for i, (p, q) in enumerate(sides):
        w.section(f"side{i + 1}")
        with w.front(p, q) as L:
            # the fence stands on the coping; the corners of the outline are not square, so each run stops short and a pier closes it
            a, c = 1.3, L - 1.3
            if i in longest:
                wide = STAGE_NORTH if i == north else STAGE_W
                stage(w, L / 2, wide)
                m0, m1 = L / 2 - wide / 2, L / 2 + wide / 2
                fence(w, a, m0 - .35, 1.5)
                fence(w, m1 + .35, c, 1.5)
            else:
                fence(w, a, c, 1.5)
            n = round((c - a) / 18)
            for k in range(n + 1):
                x = lerp(a + 1.0, c - 1.0, k / n)
                if i in longest and abs(x - L / 2) < wide / 2 + 2.6:
                    continue
                lamp(w, x, 2.35, 0, 3.9)
    w.section("steps")
    for (p, q), (_, r) in zip(sides, sides[1:] + sides[:1]):      # corner piers with an urn
        d0, d1 = lerp2(q, p, 1 / math.dist(p, q)), lerp2(q, r, 1 / math.dist(q, r))
        x, y = 3 * q[0] - d0[0] - d1[0], 3 * q[1] - d0[1] - d1[1]
        size = math.dist((x, y), q)
        x, y = q[0] + (x - q[0]) / size * 2.15, q[1] + (y - q[1]) / size * 2.15
        with w.at(x, y, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))):
            pier(w, 0, 0, .42)


def pier(w, x, y, a):
    w.box((x - a - .06, y - a - .06, 0), (x + a + .06, y + a + .06, .22), COPE, .02)
    w.box((x - a, y - a, .22), (x + a, y + a, 1.25), TRIM, .025)
    w.box((x - a - .08, y - a - .08, 1.25), (x + a + .08, y + a + .08, 1.40), TRIM, .03)
    w.put(urn(.8), x, y, 1.40)


def stage(w, m, wide=STAGE_W):
    """A landing stage: the steps run out wider and deeper between two low walls, with stone seats and a lamp on each side."""
    h = wide / 2
    for k, (z, reach) in enumerate(((-.05, 1.2), (-.20, .7), (-.35, .2), (-.50, -.3), (-.65, -.8), (-.80, -1.3))):
        # each step reaches half a metre further out than the one above it; the last one is a landing just over the water
        w.box((m - h, reach - .5 if k < 5 else -2.6, z - .6), (m + h, 1.25, z + .012), STEP, .02, ("-z",))
    for s in (-1, 1):
        x = m + s * (h + .28)
        w.box((x - .28, -2.8, -1.4), (x + .28, 1.9, .30), COPE, .025, ("-z",))
        w.box((x - .33, -2.85, .30), (x + .33, 1.95, .42), TRIM, .03)
        pier(w, x, 1.6, .34)
        w.box((x - .40, -2.95, -1.4), (x + .40, -2.15, .95), TRIM, .03, ("-z",))
        w.box((x - .47, -3.02, .95), (x + .47, -2.08, 1.08), TRIM, .03)
        w.put(urn(.75), x, -2.55, 1.08)
        lamp(w, m + s * (h + 1.5), 2.35, 0, 3.9)
        w.box((m + s * (h - .3) - .7 - (.35 if s > 0 else -.35), 1.65, 0), (m + s * (h - .3) + .7 - (.35 if s > 0 else -.35), 2.1, .45), "renew_oxide_floor", .03)
    if wide < 12:
        fence(w, m - 1.0, m + 1.0, 1.5)                           # one panel in the middle; the ways down are beside it


build = build_tank
VIEWS = {
    "stage": dict(cam=(13, 45, 1.9), look=(18.5, 60, .3), lens=26, sun=(235, 32)),
    "along": dict(cam=(-86, 45.5, 1.65), look=(40, 78, 1.6), lens=30, sun=(235, 32)),
    "night": dict(cam=(-86, 45.5, 1.65), look=(40, 78, 1.6), lens=30, night=True),
    "all": dict(cam=(-150, -150, 110), look=(0, 0, 0), lens=34, sun=(235, 40)),
}
PEOPLE = {"tank": [(-70, 51), (-60, 53)]}
