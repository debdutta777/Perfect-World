"""A restored mansion of Shobhabazar with its court (RENEWED_CITY.md 9 D). Pivot: middle of the mapped street front, at pavement level.

From the map: the plot, 30.1 m wide and 54.7 m deep, front to bearing 202. From photos: giant plain columns with a balconied veranda behind,
green shutters on white lime, a red foot, a band of small red arches under the eaves, a rose-red court and a white hall of five lobed
arches with paired columns and curling brackets. Heights are estimates (13.4 m; the mapped 3 m is wrong). The family is invented. The hall
stands empty: no shrine, no figure.
"""
import math

from kit_landmark_lib import PI, along, lerp, make, op, outline
from kit_landmark_parts import (IRON, TEAK, architrave, band, bar_rail, ceiling_lamp, column, cornice, dentils, hang, keystone, modillion, rail, spiral, urn, wall_lamp)

LIME, FOOT, ROSE, TRIMW, ROOF = "renew_lime_white", "renew_lime_foot", "renew_lime_rose", "renew_stucco_trim", "landmark_roof_terrace"
OXIDE, MARBLE = "renew_oxide_floor", "renew_marble_white"
W, D = 30.12, 54.74
FRONT_D, HALL_Y = 9.2, 42.0
G0, F1, EAVE, TOP = .60, 5.6, 10.6, 13.0
PORCH = (8.2, 21.92)
SHUT = ((0, 0), (0, 0), (35, 35), (80, 80), (80, 80), (0, 80))


def arch_band(w, x0, x1, z, mat=FOOT, step=.72):
    """The row of small red-painted blind arches under the eaves, the signature of the photos."""
    if w.far:
        w.poly([(x0, -.02, z), (x1, -.02, z), (x1, -.02, z + .5), (x0, -.02, z + .5)], mat)
        return
    n = max(1, round((x1 - x0) / step))
    s = (x1 - x0) / n
    for i in range(n):
        x, a = x0 + (i + .5) * s, s * .34
        pts = [(x - a, z), (x + a, z)] + [(x + a * math.cos(PI * k / 8), z + .36 + a * math.sin(PI * k / 8)) for k in range(9)]
        w.poly([(p, -.012, q) for p, q in pts], mat)
        w.trim(op(x, 2 * a, z, .36, a), [(0, 0), (0, .05), (.06, .05), (.06, 0)], TRIMW)


def eaves(w, x0, x1, y=0.0, parapet=True):
    path = [(x0, y), (x1, y)]
    w.sweep(path, cornice(EAVE + .95, .55, .62), TRIMW)
    dentils(w, path, EAVE + .98, .09, .11, .12, .22, TRIMW)
    if parapet:
        w.sweep(path, [(-.06, EAVE + 1.5), (-.06, TOP - .25), (.04, TOP - .2), (.04, TOP - .03), (-.4, TOP), (-.4, EAVE + 1.5)], LIME)


def windows(w, xs, z, h=2.4, wide=1.1, wall=None, lit=.4, paint="renew_shutter_green", fan=True):
    out = [op(x, wide, z, h, .0) for x in xs]
    return out


def dress(w, o, lit=.4, paint="renew_shutter_green", hood=True, deep=.22):
    w.trim(o, architrave(.17, .07), TRIMW)
    hang(w, o, deep, lit, style="louvre", leaves=w.pick.choice(SHUT), bars=2, wood="renew_paint_white", paint=paint)
    if w.far:
        return
    a = o["w"] / 2 + .3
    w.box((o["x"] - a, -.16, o["z"] - .13), (o["x"] + a, .02, o["z"]), TRIMW, .02, ("+y",))
    if hood:
        z = o["z"] + o["h"] + .24
        w.box((o["x"] - a - .04, -.28, z), (o["x"] + a + .04, .02, z + .11), TRIMW, .02, ("+y",))
        for q in (-1, 1):
            w.put(modillion(.10, .26, .2, TRIMW), o["x"] + q * (a - .06), 0, z - .30)


def ledge(w, x0, x1):
    """The rowak: a red oxide seat along the street wall. Everybody's bench."""
    w.box((x0, -.62, 0), (x1, .02, .40), FOOT, .03, ("+y", "-z"))
    w.box((x0 - .03, -.66, .40), (x1 + .03, .02, .47), OXIDE, .02, ("+y",))


def street_front(w):
    w.section("front")
    for x0, x1, shops in ((0, PORCH[0], True), (PORCH[1], W, False)):
        n = 3
        s = (x1 - x0) / n
        xs = [x0 + (i + .5) * s for i in range(n)]
        if shops:                                                 # two little shops let into the plinth, one window between them
            low = [op(xs[0], 1.9, .47, 2.5), op(xs[1], 1.1, 1.7, 2.3), op(xs[2], 1.9, .47, 2.5)]
        else:
            low = [op(x, 1.1, 1.7, 2.3) for x in xs]
        w.wall(x0, x1, 0, F1, low, LIME, .22, TRIMW)
        for o in low:
            if o["w"] > 1.5:
                w.trim(o, architrave(.16, .08), "renew_teak_oiled")
                hang(w, o, .22, 1.0, wood=TEAK, bars=1)
                if not w.far:
                    w.box((o["x"] - 1.15, -.13, o["z"] + o["h"] + .22), (o["x"] + 1.15, -.02, o["z"] + o["h"] + .72), "sign_face", .012)
                w.light("point", o["x"], -.4, 2.9, 350, 2700, (0, 0, -1), 160, 4, "shop")
            else:
                dress(w, o)
        up = [op(x, 1.1, F1 + .55, 2.6) for x in xs]
        w.wall(x0, x1, F1, EAVE + 1.0, up, LIME, .22, TRIMW)
        for o in up:
            dress(w, o)
        w.sweep([(x0, 0), (x1, 0)], [(.05, 0), (.05, .56), (0, .62)], FOOT)
        w.sweep([(x0, 0), (x1, 0)], band(F1 - .05, .36, .2), TRIMW)
        with w.at():
            arch_band(w, x0 + .2, x1 - .2, EAVE)
        eaves(w, x0, x1)
        ledge(w, x0 + (.2 if shops else .5), x1 - (.5 if shops else .2))
        # one iron balcony on each side, on scrolled brackets
        bx = xs[1]
        w.box((bx - 1.7, -.85, F1 + .32), (bx + 1.7, .02, F1 + .42), OXIDE, .015, ("+y",))
        w.put(bar_rail(3.4, 1.0, IRON, False, .11), bx, -.80, F1 + .42)
        for q in (-1, 1):
            w.put(bar_rail(.8, 1.0, IRON, False, .11), bx + q * 1.68, -.42, F1 + .42, 90)
            for t in (.0, .62):
                w.put(iron_bracket(.82), bx + q * (1.55 - t * 1.5), 0, F1 + .32)
        w.light("graze", xs[0], -.35, F1 + .4, 800, 2700, (0, .10, 1), 45, 10, "graze")
        w.light("graze", xs[2], -.35, F1 + .4, 800, 2700, (0, .10, 1), 45, 10, "graze")
    porch(w)


def iron_bracket(reach):
    def near(b):
        with b.at(yaw=-90):                                       # local x runs out over the street
            curve = [(reach * (1 - math.cos(t)) , -.75 + .72 * math.sin(t)) for t in [PI / 2 * i / 10 for i in range(11)]]
            b.tube([(x, 0, z) for x, z in curve], .018, IRON, 6)
            b.tube([(0, 0, -.02), (reach, 0, -.02)], .016, IRON, 5)
            b.tube([(.015, 0, -.8), (.015, 0, 0)], .016, IRON, 5)
            for cx, cz, r, a, t in ((.24, -.22, .15, 0, 1.4), (.52, -.12, .085, PI, -1.2)):
                b.tube([(x, 0, z) for x, z in spiral(cx, cz, r, .02, a, t, 14)], .011, IRON, 5)
    return make(f"ironbracket_{int(reach * 100)}", near)


def porch(w):
    """Four giant columns; behind them a marble floor, a balcony on the first floor and the gate arch into the court."""
    x0, x1 = PORCH
    wide, yb, m = x1 - x0, 3.6, (x0 + x1) / 2
    w.section("porch")
    for i in range(3):                                            # three steps, inside the plot line
        w.box((x0 + .02, .0 + i * .34, 0), (x1 - .02, yb, .2 * (i + 1)), MARBLE if i == 2 else "renew_sandstone_cut", .02, ("-z", "+y"))
    for x, yaw, y in ((x0, 90, 0), (x1, -90, yb)):                # side walls of the porch
        with w.at(x, y, 0, yaw):
            o = op(yb / 2, 1.0, F1 + .55, 2.6)
            w.wall(0, yb, 0, F1, [], LIME)
            w.wall(0, yb, F1, EAVE + 1.0, [o], LIME, .22, TRIMW)
            dress(w, o, hood=False)
    gate = op(m, 3.4, G0, 2.9, 1.7)
    low = [op(m + q * 4.9, 1.2, G0 + .02, 2.9, .6) for q in (-1, 1)]
    w.wall(x0, x1, G0, F1, low[:1] + [gate] + low[1:], LIME, .5, TRIMW, y=yb)
    n = 5
    doors = [op(lerp(x0, x1, (i + .5) / n), 1.25, F1 + .06, 2.9) for i in range(n)]
    w.wall(x0, x1, F1, EAVE + 1.0, doors, LIME, .22, TRIMW, y=yb)
    with w.at(0, yb):
        w.trim(gate, architrave(.34, .12), TRIMW)
        keystone(w, gate, .55, .4, mat=TRIMW)
        for o in low:
            w.trim(o, architrave(.18, .08), TRIMW)
            hang(w, o, .5, .8, wood=TEAK, bars=2)
        for o in doors:
            dress(w, o, .6)
        for q in (-1, 1):
            wall_lamp(w, m + q * 2.75, -.02, 3.2, s=.34)
        # leaves of the gate stand open against the passage walls
        for q in (-1, 1):
            w.put(gate_leaf(), m + q * 1.68, .55, G0, 90 if q > 0 else 90)
    # first-floor veranda inside the porch
    w.box((x0, 1.55, F1 - .30), (x1, yb + .02, F1), TRIMW, .03, ("+y",))
    w.poly([(x0, 1.6, F1 + .005), (x1, 1.6, F1 + .005), (x1, yb, F1 + .005), (x0, yb, F1 + .005)], OXIDE, (0, 1))
    k = 5
    for i in range(k):
        g = wide / k - .06
        w.put(bar_rail(round(g, 1), 1.0, IRON, False, .11), lerp(x0, x1, (i + .5) / k), 1.68, F1, scale=(g / round(g, 1), 1, 1))
        for q in (0, 1):
            w.put(modillion(.20, .55, .9, TRIMW), lerp(x0, x1, (i + .25 + .5 * q) / k), yb, F1 - .86)
    # timber ceiling: dark joists on pale lime, as in the photo of the porch
    w.poly([(x0, yb, EAVE - .02), (x1, yb, EAVE - .02), (x1, .5, EAVE - .02), (x0, .5, EAVE - .02)], LIME, (0, 1))
    if not w.far:
        for i in range(24):
            x = lerp(x0 + .2, x1 - .2, i / 23)
            w.box((x - .05, .1, EAVE - .20), (x + .05, yb, EAVE - .02), "renew_shutter_oxide", .008, ("+z",))
    col = column(1.02, 9.0, "plain", 0, LIME, TRIMW, LIME)
    for i in range(4):
        x = lerp(x0 + .72, x1 - .72, i / 3)
        w.box((x - .72, .02, G0 - .02), (x + .72, 1.44, G0 + .38), FOOT, .03, ("-z",))
        w.put(col, x, .73, G0 + .38)
        w.light("graze", x, 1.75, G0 + .1, 1500, 2700, (0, -.06, 1), 36, 13, "graze")
    w.box((x0 - .02, .10, EAVE - .62), (x1 + .02, 1.36, EAVE + 1.0), LIME, .02)
    path = [(x0 - .02, .10), (x1 + .02, .10)]
    w.sweep(path, [(0, EAVE - .62), (.06, EAVE - .6), (.06, EAVE - .34), (0, EAVE - .3)], TRIMW)
    if not w.far:                                                 # a frieze of plain diamonds in relief
        for i in range(9):
            x = lerp(x0 + .9, x1 - .9, i / 8)
            w.prism([(x, EAVE - .10), (x + .55, EAVE + .24), (x, EAVE + .58), (x - .55, EAVE + .24)], .05, .11, TRIMW, [[(x, EAVE + .02), (x + .36, EAVE + .24), (x, EAVE + .46), (x - .36, EAVE + .24)]])
    with w.at(0, .10):
        eaves(w, x0 - .02, x1 + .02, 0, False)
        rail(w, [(x0, .2), (x1, .2)], EAVE + 1.5, 1.0, TRIMW, .28, 3.4)
        for i in (0, 2, 4):
            w.put(urn(1.0, TRIMW), min(lerp(x0, x1, i / 4), x1 - .2), .2, EAVE + 2.55)
    # the passage
    for q, yaw, y in ((-1, 90, yb + .5), (1, -90, FRONT_D)):
        with w.at(m + q * 1.7, y, 0, yaw):
            w.wall(0, FRONT_D - yb - .5, G0, F1 - .3, [], LIME)
    w.poly([(m - 1.7, yb, G0), (m + 1.7, yb, G0), (m + 1.7, FRONT_D, G0), (m - 1.7, FRONT_D, G0)], MARBLE, (0, 1))
    w.poly([(m - 1.7, FRONT_D, F1 - .35), (m + 1.7, FRONT_D, F1 - .35), (m + 1.7, yb + .4, F1 - .35), (m - 1.7, yb + .4, F1 - .35)], LIME, (0, 1))
    ceiling_lamp(w, m, 6.4, F1 - .35, .9)


def gate_leaf():
    def near(b):
        b.box((0, -.04, .02), (1.62, .04, 3.2), TEAK, .012)
        for i in range(2):
            for j in range(4):
                x, z = .12 + i * .75, .18 + j * .75
                b.box((x, -.065, z), (x + .62, .065, z + .62), TEAK, .02)
                b.box((x + .10, -.085, z + .10), (x + .52, .085, z + .52), TEAK, .03)
        for z in (1.6,):
            b.tube([(1.45 + .07 * math.cos(a), -.10, z + .07 * math.sin(a)) for a in [2 * PI * i / 12 for i in range(12)]], .012, "renew_brass_hand", 6, closed=True)
    return make("gateleaf", near)


def lobes(a, b, n=9, k=6):
    """The under edge of a lobed arch of half width a and rise b, from left to right."""
    pts = []
    for i in range(n * k + 1):
        t = PI * i / (n * k)
        r = .84 + .16 * abs(math.sin(n * t))
        pts.append((-a * r * math.cos(t) if 0 < i < n * k else (-a if i == 0 else a), b * r * math.sin(t)))
    return pts


def lobed(w, x, wide, z, rise, top, mat, deep=.35, y=0.0):
    """Fills the head of a square opening down to a lobed arch springing at z."""
    a = wide / 2
    edge = [(x + p, z + q) for p, q in lobes(a, rise, 9, 1 if w.far else 6)]
    w.prism(edge + [(x + a, top), (x - a, top)], y, y + deep, mat, back=True)
    if not w.far:
        w.tube([(p, y - .02, q) for p, q in edge], .045, TRIMW, 6)
        ring = [(x + 1.12 * p, z + 1.10 * q + .05) for p, q in lobes(a, rise, 9, 6)]
        w.tube([(p, y - .01, q) for p, q in ring if q > z + .1], .03, TRIMW, 5)


def court(w):
    w.section("court")
    x0, x1, y0, y1 = 5.2, W - 5.2, FRONT_D, HALL_Y
    floor = [(x0, y0, G0 - .12), (x1, y0, G0 - .12), (x1, y1, G0 - .12), (x0, y1, G0 - .12)]
    w.poly(floor, "renew_sandstone_flag", (0, 1))
    if not w.far:                                                 # a strip of grass-green would need care; a marble cross and planters do not
        w.box(((x0 + x1) / 2 - 1.2, y0, G0 - .13), ((x0 + x1) / 2 + 1.2, y1, G0 - .10), MARBLE, .004, ("-z",))
    # three walls round the court: the back of the front block and two wings, rose-red, arcaded below
    for p, q, gate in (((x1, y0), (x0, y0), True), ((x0, y0), (x0, y1), False), ((x1, y1), (x1, y0), False)):
        with w.front(p, q) as L:
            n = round(L / 3.3)
            n += (n % 2 == 0) if gate else 0
            s = L / n
            low = [op((i + .5) * s, 3.4 if gate and i == n // 2 else 1.9, G0 - .1, 3.3 if gate and i == n // 2 else 2.7, 1.1 if gate and i == n // 2 else .95) for i in range(n)]
            w.wall(0, L, G0 - .12, F1 - .3, low, ROSE, .4, TRIMW)
            for i, o in enumerate(low):
                w.trim(o, architrave(.18, .08), TRIMW)
                if gate and i == n // 2:
                    continue
                w.poly([(o["x"] - s / 2, 2.4, G0), (o["x"] + s / 2, 2.4, G0), (o["x"] + s / 2, 2.4, F1), (o["x"] - s / 2, 2.4, F1)], "renew_lime_cream")
                w.poly([(o["x"] - s / 2, .4, G0 + .1), (o["x"] + s / 2, .4, G0 + .1), (o["x"] + s / 2, 2.4, G0 + .1), (o["x"] - s / 2, 2.4, G0 + .1)], OXIDE, (0, 1))
                if i % 2 == 0:
                    ceiling_lamp(w, o["x"], 1.4, F1 - .4, .9)
            for x, yaw, y in ((.005, 90, .4), (L - .005, -90, 2.4)):
                with w.at(x, y, 0, yaw):
                    w.wall(0, 2.0, G0 - .12, F1 - .3, [], "renew_lime_cream")
            for a, b in ((0, L / 2 - 1.7), (L / 2 + 1.7, L)) if gate else ((0, L),):
                w.poly([(a, .4, G0 - .12), (b, .4, G0 - .12), (b, .4, G0 + .1), (a, .4, G0 + .1)], OXIDE)
            w.poly([(0, 2.4, F1 - .35), (L, 2.4, F1 - .35), (L, .3, F1 - .35), (0, .3, F1 - .35)], LIME, (0, 1))
            up = [op((i + .5) * s, 1.15, F1 + .5, 2.6) for i in range(n)]
            w.wall(0, L, F1 - .3, EAVE + 1.0, up, ROSE, .22, TRIMW)
            for o in up:
                dress(w, o, .45)
            w.sweep([(0, 0), (L, 0)], band(F1 - .3, .4, .24), TRIMW)
            w.sweep([(0, 0), (L, 0)], [(.05, G0 - .12), (.05, G0 + .06), (0, G0 + .1)], FOOT)
            with w.at():
                arch_band(w, .2, L - .2, EAVE, TRIMW)
            eaves(w, 0, L)
    hall(w, x0, x1)


def hall(w, x0, x1):
    """The court hall: a raised floor, five lobed arches between two latticed doors, paired columns, a balcony on curling brackets."""
    w.section("hall")
    y, floor, n = HALL_Y, G0 + .95, 7
    s = (x1 - x0) / n
    with w.at(0, y):
        w.box((x0, -2.2, 0), (x1, .02, floor), MARBLE, .03, ("-z", "+y"))
        w.sweep([(x0, -2.2), (x1, -2.2)], [(.03, G0 - .1), (.03, floor - .12), (.08, floor - .1), (.08, floor)], OXIDE)
        m = (x0 + x1) / 2
        for i in range(6):
            w.box((m - 2.2, -2.2 - .30 * (6 - i), 0), (m + 2.2, -2.15, G0 - .12 + (floor - G0 + .12) * (i + .5) / 6.0), MARBLE, .015, ("-z", "+y"))
        top, spring, wide = 5.9, floor + 2.75, s - 1.02
        ops = []
        for i in range(n):
            ops.append(op(x0 + (i + .5) * s, wide, floor, top - floor))
        w.wall(x0, x1, floor, top, ops, LIME, .45, LIME)
        for i, o in enumerate(ops):
            lobed(w, o["x"], wide, spring, 1.0, top, LIME, .35, .03)
            if i in (0, n - 1):                                   # the two outer bays: panelled doors under a pierced fan
                d = op(o["x"], wide, floor, spring - floor - .1)
                hang(w, d, .42, .7, wood=TEAK, bars=4)
                w.poly([(o["x"] - wide / 2, .40, spring - .1), (o["x"] + wide / 2, .40, spring - .1), (o["x"] + wide / 2, .40, top), (o["x"] - wide / 2, .40, top)], "landmark_room_dim")
                if not w.far:
                    for r in range(5):
                        for t in range(1, 8):
                            a = PI * t / 8
                            w.tube([(o["x"] + (.12 + .17 * r) * math.cos(a) + .08 * math.cos(b), .34, spring + (.12 + .17 * r) * math.sin(a) + .08 * math.sin(b)) for b in [2 * PI * c / 6 for c in range(6)]], .013, TRIMW, 4, closed=True)
        # the room behind: empty, clean, lit
        w.poly([(x0, 0, floor), (x1, 0, floor), (x1, 7.6, floor), (x0, 7.6, floor)], MARBLE, (0, 1))
        w.poly([(x0, 7.6, floor), (x1, 7.6, floor), (x1, 7.6, top + .4), (x0, 7.6, top + .4)], "renew_lime_cream")
        w.poly([(x0, 7.6, top + .3), (x1, 7.6, top + .3), (x1, .3, top + .3), (x0, .3, top + .3)], LIME, (0, 1))
        for x, a, b in ((x0 + .01, .45, 7.6), (x1 - .01, 7.6, .45)):
            w.poly([(x, a, floor), (x, b, floor), (x, b, top + .4), (x, a, top + .4)], "renew_lime_cream", (1, 2))
        for i in (1, 3, 5):
            ceiling_lamp(w, x0 + (i + .5) * s, 3.4, top + .3, 1.7, lumens=1800)
        col = column(.30, top - floor - .05, "plain", 0, LIME, TRIMW, LIME)
        for i in range(1, n):
            for q in (-.23, .23):
                w.put(col, x0 + i * s + q, -.20, floor)
        w.sweep([(x0, 0), (x1, 0)], [(0, top - .06), (.40, top - .05), (.44, top), (.44, top + .22), (.50, top + .26), (.50, top + .4), (0, top + .42)], TRIMW)
        # balcony above: lattice between posts, a deep eave on large curling brackets
        z = top + .42
        w.wall(x0, x1, z - .1, EAVE + 1.0, [op(x0 + (i + .5) * s, 1.0, z + .9, 1.5) for i in range(n)], LIME, .22, TRIMW)
        for i in range(n):
            o = op(x0 + (i + .5) * s, 1.0, z + .9, 1.5)
            w.trim(o, architrave(.14, .06), TRIMW)
            hang(w, o, .22, .4, style="louvre", leaves=(0, 0), bars=1, wood="renew_paint_white")
            w.put(lattice(s - .3), o["x"], -.40, z)
        big = modillion(.22, 1.35, .95, TRIMW)
        for i in range(1, n):
            for q in (-.18, .18):
                w.put(big, x0 + i * s + q, 0, z + 1.05)
        w.sweep([(x0, 0), (x1, 0)], [(0, z + 2.60), (.95, z + 2.62), (1.15, z + 2.64), (1.2, z + 2.78), (0, z + 3.1)], TRIMW)
        if not w.far:
            k = int((x1 - x0) / .17)
            for i in range(k):
                xx = lerp(x0, x1, (i + .5) / k)
                w.prism([(xx - .075, z + 2.66), (xx - .075, z + 2.50), (xx, z + 2.40), (xx + .075, z + 2.50), (xx + .075, z + 2.66)], -1.19, -1.16, TRIMW, back=True)
        eaves(w, x0 - .4, x1 + .4)
        w.light("graze", m - 3, -2.6, G0 + .1, 2200, 2700, (0, .25, 1), 60, 12, "graze")
        w.light("graze", m + 3, -2.6, G0 + .1, 2200, 2700, (0, .25, 1), 60, 12, "graze")


def lattice(wide):
    def near(b):
        b.box((-wide / 2, -.03, 0), (wide / 2, .03, .07), TRIMW, .008)
        b.box((-wide / 2, -.04, .78), (wide / 2, .04, .86), TRIMW, .01)
        n = round(wide / .30)
        for i in range(n):
            x, a = -wide / 2 + (i + .5) * wide / n, wide / n / 2
            for r in (.92, .5):
                b.tube([(x + a * r * math.cos(t), 0, .425 + .33 * r * math.sin(t)) for t in [2 * PI * c / 12 for c in range(12)]], .016, TRIMW, 5, closed=True)
    return make(f"lattice_{int(wide * 100)}", near)


def outside(w):
    """The two long sides and the back, plain lime with shuttered windows; the roofs."""
    w.section("sides")
    pts = [(W, 0), (W, D), (0, D), (0, 0)]
    for p, q in zip(pts, pts[1:]):
        with w.front(p, q) as L:
            n = round(L / 4.4)
            for z0, z1, z in ((0, F1, 1.7), (F1, EAVE + 1.0, F1 + .55)):
                ops = [op((i + .5) * L / n, 1.1, z, 2.3) for i in range(n)]
                w.wall(0, L, z0, z1, ops, LIME, .22, TRIMW)
                for o in ops:
                    dress(w, o, .3, hood=False)
            w.sweep([(0, 0), (L, 0)], [(.05, 0), (.05, .56), (0, .62)], FOOT)
            w.sweep([(0, 0), (L, 0)], band(F1 - .05, .36, .2), TRIMW)
            eaves(w, 0, L)
    w.section("roof")
    x0, x1, z = 5.2, W - 5.2, EAVE + 1.45
    for a, b, c, d in ((0, W, .45, FRONT_D), (0, x0, FRONT_D, HALL_Y), (x1, W, FRONT_D, HALL_Y), (0, W, HALL_Y, D)):
        w.poly([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], ROOF, (0, 1))
    # 2042: a teak and glass garden room with solar tiles over the hall block, 40 m from the street and hidden from it
    with w.at(W / 2, D - 6, z):
        for x in (-4.5, -1.5, 1.5, 4.5):
            for y in (-2, 2):
                w.box((x - .07, y - .07, 0), (x + .07, y + .07, 2.6), TEAK, .01)
        w.poly([(-5.2, -2.6, 2.6), (5.2, -2.6, 2.6), (5.2, 2.6, 3.1), (-5.2, 2.6, 3.1)], "renew_solar_tile", (0, 1))
        w.poly([(-5.2, 2.6, 3.0), (5.2, 2.6, 3.0), (5.2, -2.6, 2.5), (-5.2, -2.6, 2.5)], TEAK, (0, 1))
        w.box((-5.2, -2.66, 2.48), (5.2, -2.58, 2.64), TEAK, .01)


def build_northmansion(w):
    ring = outline("northmansion")
    p, q = (-13.98, 5.62), (13.97, -5.62)
    with w.front(p, q) as L:
        assert abs(L - W) < .02, L
        street_front(w)
        court(w)
        outside(w)


def _q(x, y, z=1.65):
    """Front frame (metres from the left end of the front, metres into the plot) to map frame."""
    d, n = (.9279, -.3730), (.3730, .9279)
    return (-13.98 + d[0] * x + n[0] * y, 5.62 + d[1] * x + n[1] * y, z)


build = build_northmansion
VIEWS = {
    "front": dict(cam=_q(7, -17), look=_q(16, 0, 6), lens=22, sun=(195, 48)),
    "porch": dict(cam=_q(11.5, -4.2), look=_q(16.5, 6, 5.0), lens=20, sun=(215, 38)),
    "court": dict(cam=_q(12, 12.5), look=_q(16, 42, 5.0), lens=22, sun=(200, 50)),
    "hall": dict(cam=_q(12, 34), look=_q(17, 43, 4.2), lens=24, sun=(200, 50)),
    "night": dict(cam=_q(7, -17), look=_q(16, 0, 6), lens=22, night=True),
    "far": dict(cam=_q(-8, -26, 14), look=_q(16, 10, 5), lens=26, sun=(195, 48)),
    "air": dict(cam=_q(-14, -30, 36), look=_q(15, 24, 3), lens=30, sun=(195, 55)),
}
PEOPLE = {"northmansion": [_q(5, -1.6)[:2], _q(13, -3)[:2], _q(14, -3.4)[:2], _q(17, 28)[:2], _q(24, -5)[:2]]}
