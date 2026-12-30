"""The floating stage of the ferry: a pontoon, its canopy, guide piles and the hinged gangway. Helpers: kit_promenade_lib.py.

Pontoon: pivot on the waterline, middle; its long side runs along X, boats lie on the -Y side. 24 x 7 m, deck 0.90 m above water [E]. It
rides up and down four piles with the tide. Gangway: pivot in its hinge on the quay, 20.4 m long to -Y, lying level; the game tips it by
asin((promenade - pontoon deck) / 20.4): 4.2 degrees at the game's river, 0.7 at spring high water up, 12.1 at spring low water.
"""
import math

from mathutils import Matrix

from kit_landmark_lib import PI, lerp, make
from kit_promenade_boat import cleat, rail
from kit_promenade_lib import IRON, TEAK, solid

LX, LY, TOP = 12.0, 3.5, .90
SPAN, CLEAR = 20.4, 2.2
STEEL, HULL, RUB = "prom_steel", "prom_hull_white", "prom_rubber"
DOCK = -3.0                                # where along X the ferry's door comes to lie


def _pontoon(b):
    e = .5
    out = [(-LX + e, -LY), (LX - e, -LY), (LX, -LY + e), (LX, LY - e), (LX - e, LY), (-LX + e, LY), (-LX, LY - e), (-LX, -LY + e)]
    b.sweep(out, [(-.25, -.60), (-.02, -.45), (0, -.40), (0, .06)], "prom_antifoul", True)
    b.sweep(out, [(0, .06), (0, .22)], "prom_hull_indigo", True)
    b.sweep(out, [(0, .22), (0, .84), (.02, .86), (.02, .90), (-.04, .915), (-.30, .915)], HULL, True)
    b.poly([(x, y, TOP - .02) for x, y in out], "prom_deck_grey", (0, 1))
    if b.far:
        return
    n = 60                                                                  # planks across, a dark grip strip along the boarding edge
    for i in range(n):
        x0, x1 = lerp(-LX + .32, LX - .32, i / n), lerp(-LX + .32, LX - .32, (i + 1) / n)
        b.box((x0 + .003, -LY + .74, TOP - .03), (x1 - .003, LY - .32, TOP + b.rng.uniform(-.0015, .0015)), "prom_sole", .004, ("-z",))
    b.box((-LX + .55, -LY + .31, TOP - .02), (LX - .55, -LY + .72, TOP + .004), "renew_tactile", .003, ("-z",))
    for i in range(28):
        x = -LX + .85 + i * .826
        b.box((x, -LY + .34, TOP + .002), (x + .60, -LY + .37, TOP + .009), "renew_tactile", .003, ("-z",))
        b.box((x, -LY + .50, TOP + .002), (x + .60, -LY + .53, TOP + .009), "renew_tactile", .003, ("-z",))
    b.sweep([(-LX + .7, -LY), (LX - .7, -LY)], [(-.01, .30), (.13, .33), (.17, .38), (.17, .72), (.13, .77), (-.01, .80)], RUB)
    for i in range(10):                                                     # upright rubbing blocks
        x = -LX + 1.2 + i * 2.4
        b.box((x - .13, -LY - .27, -.10), (x + .13, -LY - .15, .74), RUB, .035, ("+y",))
    for x in (-10.4, -6.2, 6.2, 10.4):
        cleat(b, x, -LY + .20, TOP + .015)
        cleat(b, x, LY - .20, TOP + .015)
    with b.at(0, 0, TOP + .012):                                            # rails: all round but the boarding edge, with a gap for the gangway
        rail(b, [(-LX + .25, -LY + .55), (-LX + .25, LY - .40), (-LX + .40, LY - .22), (-7.0, LY - .22)])
        rail(b, [(-4.2, LY - .22), (LX - .40, LY - .22), (LX - .25, LY - .40), (LX - .25, -LY + .55)])
        rail(b, [(-LX + .25, -LY + .55), (DOCK - 1.0, -LY + .55)])
        rail(b, [(DOCK + 1.0, -LY + .55), (LX - .25, -LY + .55)])


solid(make("pontoon", _pontoon, _pontoon), ("box", (-12, -3.5, -.6), (12, 3.5, .9)), ("box", (-12, -3.0, .9), (-4, -2.9, 1.95)), ("box", (-2, -3.0, .9), (12, -2.9, 1.95)),
      ("box", (-12, 3.2, .9), (-7, 3.3, 1.95)), ("box", (-4.2, 3.2, .9), (12, 3.3, 1.95)), ("box", (-11.8, -3, .9), (-11.7, 3.3, 1.95)), ("box", (11.7, -3, .9), (11.8, 3.3, 1.95)))


def _canopy(b):
    """A light vaulted roof on eight slim posts with curved arms; teak boards underneath. Its origin is the pontoon's."""
    x0, x1, half, z = -9.6, 9.6, 2.75, TOP + 2.75
    arc = [(half * math.sin(a), z + 1.0 * (math.cos(a) - math.cos(.95)) * 1.6) for a in [lerp(-.95, .95, i / (6 if b.far else 20)) for i in range(7 if b.far else 21)]]
    k = 1 / math.sin(.95)
    arc = [(y * k, zz) for y, zz in arc]
    over = [(y, zz + .07) for y, zz in arc]
    vs = [0]
    for p, q in zip(arc, arc[1:]):
        vs.append(vs[-1] + math.dist(p, q))
    b.grid([[(x0, y, zz), (x1, y, zz)] for y, zz in over], HULL, [x0, x1], vs)
    b.grid([[(x1, y, zz), (x0, y, zz)] for y, zz in arc], TEAK, [x1, x0], vs)
    for x, s in ((x0, -1), (x1, 1)):
        rows = [[(x, y, zz) for y, zz in arc], [(x, y, zz) for y, zz in over]]
        b.grid(rows if s > 0 else [r[::-1] for r in rows], HULL, vs, [0, .07])
    for s in (-1, 1):
        y, zz = arc[0 if s < 0 else -1]
        b.box((x0, min(y, y + s * .10), zz - .06), (x1, max(y, y + s * .10), zz + .10), HULL, .02)
    for i in range(4):
        x = lerp(x0 + 1.5, x1 - 1.5, i / 3)
        if not b.far:
            b.tube([(x, y, zz - .035) for y, zz in arc[::2]], .035, HULL, 8)
        for s in (-1, 1):
            y = s * 2.05
            b.tube([(x, y, TOP), (x, y, z + .1)], .055, HULL, 12)
            if b.far:
                continue
            b.box((x - .11, y - .11, TOP), (x + .11, y + .11, TOP + .02), HULL, .004, ("-z",))
            b.tube([(x, y, z - .35), (x, y + s * .20, z - .10), (x, y + s * .52, z - .01)], .028, HULL, 8)
            b.tube([(x, y, z - .45), (x, y - s * .30, z + .12), (x, y - s * .75, z + .44)], .028, HULL, 8)
    if b.far:
        return
    for x, s in ((x0, -1), (x1, 1)):                                        # a slatted fan of teak closes each end under the vault
        for y, zz in arc[2:-2:2]:
            b.box((x - .02 + s * -.12, y - .02, z + .05), (x + .02 + s * -.12, y + .02, zz), TEAK, .004)
        b.box((x - .025 - s * .12, -2.4, z + .0), (x + .025 - s * .12, 2.4, z + .06), HULL, .006)
    b.box((-2.2, -2.72, z - .42), (2.2, -2.64, z - .02), "prom_hull_indigo", .012)      # name board over the boarding edge, blank
    b.poly([(-2.12, -2.722, z - .37), (2.12, -2.722, z - .37), (2.12, -2.722, z - .07), (-2.12, -2.722, z - .07)], "sign_face")
    for x in (-1.6, 1.6):
        b.tube([(x, -2.68, z - .05), (x, -2.68, z + .08)], .014, STEEL, 6)


solid(make("pontoon_canopy", _canopy, _canopy), *[("box", (x - .08, y - .08, TOP), (x + .08, y + .08, TOP + 2.8)) for x in (-8.1, -2.7, 2.7, 8.1) for y in (-2.05, 2.05)])


def _canopy_lamps(b):
    for i in range(3):
        x = -5.4 + i * 5.4
        b.box((x - 1.1, -.05, TOP + 3.36), (x + 1.1, .05, TOP + 3.39), "prom_lamp_cabin", .004)


make("pontoon_lamps", _canopy_lamps)


def _pile(b):
    """A steel guide pile; its origin is promenade level. White above spring high water, tarred below, with a cone for a cap."""
    b.lathe([(.23, -11.5), (.23, -2.2)], "prom_antifoul", 24)
    b.lathe([(.23, -2.2), (.23, 2.0), (.27, 2.02), (.27, 2.10), (.001, 2.42)], HULL, 24)
    b.lathe([(.234, 1.35), (.234, 1.65)], "prom_hull_marigold", 24)


solid(make("guide_pile", _pile, _pile), ("box", (-.23, -.23, -11), (.23, .23, 2.4)))


def _collar(b):
    """The roller frame that holds the pontoon to a pile; origin the pile's centre at the pontoon's waterline."""
    for z in (.55, .84):
        b.sweep([(-.36, -.36), (.36, -.36), (.36, .36), (-.36, .36)], [(-.06, z), (.05, z), (.05, z + .07), (-.06, z + .07), (-.06, z)], STEEL, True)
    for a in range(4):
        with b.at(0, 0, .72, 90 * a):
            b.box((.245, -.10, -.05), (.32, .10, .05), RUB, .02)


make("pile_collar", _collar)


def _gangway(b):
    w = CLEAR / 2 + .07
    top = lambda t: 1.10 + .62 * math.sin(PI * t)
    n = 12
    for s in (-1, 1):
        x = s * w
        b.box((min(x - .05, x + .05), -SPAN, -.16), (max(x - .05, x + .05), -.05, .06), HULL, .012)
        line = [(x, -.12 - (SPAN - .24) * i / 24, top(i / 24)) for i in range(25)]
        b.tube([(x, -.12, .05)] + line + [(x, -SPAN + .12, .05)], .052, HULL, 12)
        for i in range(1, n):
            y = -.12 - (SPAN - .24) * i / n
            b.tube([(x, y, .05), (x, y, top(i / n))], .030, HULL, 8)
        if b.far:
            continue
        for i in range(n):                                                  # slim ties lean toward the middle
            y0, y1 = -.12 - (SPAN - .24) * i / n, -.12 - (SPAN - .24) * (i + 1) / n
            p, q = ((x, y0, top(i / n)), (x, y1, .06)) if i < n / 2 else ((x, y0, .06), (x, y1, top((i + 1) / n)))
            b.tube([p, q], .012, STEEL, 6)
        xi = s * (CLEAR / 2 - .05)                                          # hand rails at two heights, inside the truss, and a toe board
        for z, r in ((.92, .022), (.68, .016)):
            b.tube([(xi, -.10, z), (xi, -SPAN + .10, z)], r, TEAK if r > .02 else STEEL, 10)
        for i in range(1, n):
            y = -.12 - (SPAN - .24) * i / n
            b.box((min(x, xi), y - .008, .90), (max(x, xi), y + .008, .915), STEEL, 0)
            b.box((min(x, xi), y - .008, .665), (max(x, xi), y + .008, .675), STEEL, 0)
        for z in (.20, .36, .52):
            b.tube([(x - s * .055, -.12, z), (x - s * .055, -SPAN + .12, z)], .007, STEEL, 6)
        b.box((min(xi, xi + s * .02), -SPAN + .1, .0), (max(xi, xi + s * .02), -.1, .10), HULL, .004)
    b.box((-w, -SPAN, -.09), (w, -.02, -.04), "prom_deck_grey", 0)
    if b.far:
        return
    k = round(SPAN / .145)
    for i in range(k):                                                      # deck boards with a raised cleat on every fourth
        y0 = -.02 - i * SPAN / k
        b.box((-CLEAR / 2 + .02, y0 - SPAN / k + .006, -.045), (CLEAR / 2 - .02, y0, 0), "prom_sole", .004, ("-z",))
        if i % 4 == 3:
            b.box((-CLEAR / 2 + .10, y0 - .10, -.002), (CLEAR / 2 - .10, y0 - .06, .012), "prom_nonskid", .004, ("-z",))
    b.box((-CLEAR / 2, -SPAN - .75, -.03), (CLEAR / 2, -SPAN + .02, -.012), STEEL, .004)     # the flap that slides on the pontoon
    for s in (-1, 1):
        with b.at(s * .9, -SPAN + .25, -.17, 0):
            b.tube([(-.08, 0, 0), (.08, 0, 0)], .11, RUB, 16)
        b.tube([(s * .85, -.0, -.05), (s * 1.10, -.0, -.05)], .05, STEEL, 12)
    b.box((-CLEAR / 2, -.03, -.03), (CLEAR / 2, .36, -.004 + .012), STEEL, .004)


solid(make("gangway", _gangway, _gangway), ("box", (-1.15, -SPAN - .7, -.1), (1.15, .3, 0)), ("box", (-1.25, -SPAN, 0), (-1.08, 0, 1.2)), ("box", (1.08, -SPAN, 0), (1.25, 0, 1.2)))


def _gate(b):
    """The white gateway at the head of the gangway: two piers, a flat arch with a blank board, a lantern bracket on each side."""
    for s in (-1, 1):
        with b.at(s * 1.62, 0):
            b.box((-.27, -.27, 0), (.27, .27, .30), "prom_white", .015, ("-z",))
            b.box((-.22, -.22, .30), (.22, .22, 2.75), "prom_white", .012, ("-z",))
            sq = [(-.22, -.22), (.22, -.22), (.22, .22), (-.22, .22)]
            b.sweep(sq, [(0, 2.60), (.03, 2.62), (.03, 2.68), (.09, 2.75), (.11, 2.80), (.11, 2.90), (-.21, 2.93)], "prom_white", True)
            b.lathe([(.12, 2.92), (.12, 2.97), (.06, 3.01), (.15, 3.12), (.18, 3.22), (.13, 3.34), (.04, 3.42), (.02, 3.50), (.001, 3.52)], "prom_white", 24)
    if not b.far:
        for z0, z1 in ((2.28, 2.34), (2.72, 2.78)):
            b.box((-1.42, -.05, z0), (1.42, .05, z1), IRON, .01)
        b.box((-1.02, -.03, 2.35), (1.02, .03, 2.71), "renew_board_green", .008)
        for y, f in ((-.032, 1), (.032, -1)):
            q = [(-.98, y, 2.38), (.98, y, 2.38), (.98, y, 2.68), (-.98, y, 2.68)]
            b.poly(q[::f], "sign_face")
        for s in (-1, 1):
            for r in (.07, .12):
                b.tube([(s * 1.22 + r * math.cos(a), 0, 2.53 + r * math.sin(a)) for a in [2 * PI * i / 20 for i in range(20)]], .010, IRON, 6, closed=True)


solid(make("gangway_gate", _gate, _gate), ("box", (-1.9, -.27, 0), (-1.35, .27, 3)), ("box", (1.35, -.27, 0), (1.9, .27, 3)))


def tip(level):
    """Pitch of the gangway in degrees for a river level given in metres against the promenade."""
    return math.degrees(math.asin((level + TOP + .20) / SPAN))


def build_stage(w, level=-2.40, x=-29.0):
    """Pontoon, canopy, piles and gangway in the site's frame. The water stands at the given level."""
    y = -8.0 - 19.6 - LY
    w.section("stage")
    with w.at(x + 5.6, y, level):
        w.put("pontoon")
        w.put("pontoon_canopy")
        w.put("pontoon_lamps", group="lamps")
        for bx in (2.0, 6.0):
            w.put("hall_bench", bx, .2, TOP + .003)
        w.put("tub_shrub", -9.6, 2.4, TOP, scale=.9)
        w.put("tub_shrub", 9.6, 2.4, TOP, scale=.9)
        for px in (-9.6, 9.6):
            w.put("pile_collar", px, LY + .40)
            with w.at(px, LY + .40, -level):
                w.put("guide_pile")
        for px in (-LX - .42, LX + .42):
            w.put("pile_collar", px, 0)
            with w.at(px, 0, -level):
                w.put("guide_pile")
    with w.at(x, -8.02, .03):
        with w.at(m=Matrix.Rotation(-math.radians(tip(level)), 4, "X")):
            w.put("gangway")
    with w.at(x, -7.6):
        w.put("gangway_gate")
