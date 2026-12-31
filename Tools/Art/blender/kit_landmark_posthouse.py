"""The domed post office, "The Domed Post House" (RENEWED_CITY.md 8.2). Pivot: axis of the dome, at pavement level.

From the map: the outline (94 x 84 m) with its rounded corner to the south-east. Documented: 67 m to the top of the finial. Everything else
comes from the proportions of the reference photos, good to about 15 percent: columns 16 m, parapet 25, ring 31, drum 44, dome 60.
"""
import math

from mathutils import Matrix

from kit_landmark_lib import PI, along, arc, lerp, op, outline
from kit_landmark_parts import (IRON, WHITE, architrave, band, bar_rail, ceiling_lamp, column, cornice, dentils, dome, hang, lamp, modillion, pilaster,
                                put_clock, rail)

DARK, ROOF, PAINT = "landmark_stone_dark", "landmark_roof_terrace", "renew_paint_white"
STEP, CAPS, ENT, PARA = 1.5, 17.5, 21.2, 25.0
AXIS, HALF = -39.0, 50.0            # the round corner looks this way (degrees, anticlockwise from east) and turns through 100 degrees
R_COL, R_WALL = 15.6, 12.7


def entablature(w, path, closed=False, brackets=True, scale=1.0):
    w.sweep(path, [(-.10, CAPS), (.06, CAPS), (.06, CAPS + .42), (.12, CAPS + .46), (.12, CAPS + .9), (.24, CAPS + 1.0), (.24, CAPS + 1.12), (.03, CAPS + 1.16), (.03, CAPS + 2.1)], WHITE, closed)
    w.sweep(path, cornice(CAPS + 2.1, ENT - CAPS - 2.1, 1.35 * scale), WHITE, closed)
    dentils(w, path, CAPS + 2.18, .24, .30, .30, .48, WHITE)
    if brackets and not w.far:
        for x, y, yaw in along(path, 1.2, .6):
            w.put(modillion(.26, .30, .95 * scale, WHITE), x, y, CAPS + 2.30, yaw)


def parapet(w, path, closed=False):
    """A solid blocking course with long sunk panels, as in the photos."""
    w.sweep(path, [(-.1, ENT), (-.1, ENT + .5), (-.25, ENT + .6), (-.25, PARA - .6), (-.12, PARA - .5), (-.12, PARA - .15), (-.2, PARA), (-1.1, PARA), (-1.1, ENT)], WHITE, closed)


def big_window(w, x, y, width=2.3, z=2.4, lit=.75):
    """Nearly the full height of the columns: a door-height window, a louvred panel, an upper window."""
    return [op(x, width, z, 6.2, 0), op(x, width * .92, z + 8.0, 4.2, width * .30)]


def tall_bay(w, x0, x1, y, lit=.7, deep=.45):
    x = (x0 + x1) / 2
    lo, hi = big_window(w, x, y)
    for z0, z1, o in ((STEP - .3, 9.6, lo), (9.6, CAPS + .1, hi)):
        w.wall(x0, x1, z0, z1, [o], WHITE, deep, WHITE, y=y)
        with w.at(0, y):
            w.trim(o, architrave(.30, .12), WHITE)
            hang(w, o, deep, lit, wood=PAINT, bars=5 if o is lo else 3)
            if not w.far:
                w.box((x - o["w"] / 2 - .4, -.30, o["z"] - .28), (x + o["w"] / 2 + .4, .02, o["z"]), WHITE, .03, ("+y",))
    if not w.far:
        with w.at(0, y):
            w.box((x - 1.5, -.42, 8.75), (x + 1.5, .02, 9.02), WHITE, .04, ("+y",))
            for s in (-1, 1):
                w.put(modillion(.22, .5, .32, WHITE), x + s * 1.3, 0, 8.2)


def pylon(w, x0, x1, y0, y1):
    """The banded square block at each end of the curve, standing 3.5 m above the parapet."""
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    w.sweep(ring, [(.35, 0), (.35, 1.2), (.2, 1.4), (0, STEP)], WHITE, True)
    n = 26
    for i in range(n):                                             # channelled courses all the way up
        z = lerp(STEP, CAPS, i / n)
        h = (CAPS - STEP) / n
        w.sweep(ring, [(-.05, z), (-.05, z + .03), (0, z + .06), (0, z + h - .03), (-.05, z + h)], WHITE, True)
    entablature(w, ring, True)
    top = PARA + 3.5
    w.sweep(ring, [(-.25, ENT), (-.25, ENT + 1.1), (-.4, ENT + 1.25), (-.4, top - 1.6)], WHITE, True)
    w.sweep(ring, [(o - .4, z) for o, z in cornice(top - 1.6, 1.0, .95)], WHITE, True)
    w.sweep(ring, [(-.5, top - .6), (-.5, top), (-.9, top + .1)], WHITE, True)
    w.poly([(x0 + .85, y0 + .85, top + .1), (x1 - .85, y0 + .85, top + .1), (x1 - .85, y1 - .85, top + .1), (x0 + .85, y1 - .85, top + .1)], ROOF, (0, 1))
    if not w.far:
        for px, py, yaw, half in ((( x0 + x1) / 2, y0, 0, (x1 - x0) / 2), (x1, (y0 + y1) / 2, 90, (y1 - y0) / 2), (x0, (y0 + y1) / 2, -90, (y1 - y0) / 2)):
            with w.at(px, py, 0, yaw):
                w.trim(op(0, 1.1, 11.4, 2.2, .55), architrave(.25, .14), WHITE)
                w.poly([(-.55, .012 - .03, 11.4), (.55, -.018, 11.4), (.55, -.018, 13.6), (.39, -.018, 13.99), (0, -.018, 14.15), (-.39, -.018, 13.99), (-.55, -.018, 13.6)], "renew_lime_stone")
                w.trim(op(0, 2.4, 3.0, 5.4, 0), [(0, 0), (0, .06), (.12, .09), (.12, 0)], WHITE)


def corner(w):
    a0, a1 = AXIS - HALF, AXIS + HALF
    n = 9
    b0, b1 = a0 - 6, a1 + 10                                       # walls and mouldings run on into the two pylons
    w.section("corner")
    # six wide steps of dark stone round the curve, the walk behind the columns in pale marble
    for i in range(6):
        r, z = R_COL + 1.25 + (5 - i) * .36, STEP * (i + 1) / 6
        ring = arc(0, 0, r, b0, b1, 54)
        w.sweep(ring, [(0, z - STEP / 6), (0, z - .02), (-.02, z), (-.40, z)], DARK)
    walk = arc(0, 0, R_COL + .86, b0, b1, 54)
    inner = arc(0, 0, R_WALL - .3, b0, b1, 54)
    brow = arc(0, 0, R_COL + .60, b0, b1, 54)
    us = [i * .5 for i in range(55)]
    w.grid([[(x, y, STEP) for x, y in walk], [(x, y, STEP) for x, y in inner]], "renew_marble_white", us, [0, 3.8])
    w.grid([[(x, y, CAPS) for x, y in inner], [(x, y, CAPS) for x, y in brow]], WHITE, us, [0, 3.8])
    step = (a1 - a0) / n
    for i in range(n):
        u0, u1 = (math.radians(a0 + step * (i + d)) for d in (0, 1))
        with w.front((R_WALL * math.cos(u0), R_WALL * math.sin(u0)), (R_WALL * math.cos(u1), R_WALL * math.sin(u1))) as L:
            tall_bay(w, 0, L, 0, .9)
            if not w.far:
                pilaster(w, 0, .8, STEP, CAPS, .18, WHITE, "corinth", WHITE)
                if i == n - 1:
                    pilaster(w, L, .8, STEP, CAPS, .18, WHITE, "corinth", WHITE)
                if i % 2 == 0:
                    ceiling_lamp(w, L / 2, -1.6, CAPS, 7.5, lumens=2600)
    for u in ((b0, a0), (a1, b1)):
        p, q = ((R_WALL * math.cos(math.radians(v)), R_WALL * math.sin(math.radians(v))) for v in u)
        with w.front(p, q) as L:
            w.wall(0, L, STEP - .3, CAPS + .1, [], WHITE)
    col = column(1.4, CAPS - STEP, "corinth", 0, WHITE)
    for i in range(n + 1):
        a = math.radians(a0 + step * i)
        w.put(col, R_COL * math.cos(a), R_COL * math.sin(a), STEP, math.degrees(a) + 90)
        for k in (-.5, .5):
            if 0 < k <= n - i:
                b = math.radians(a0 + step * (i + k))
                r = R_COL + 1.0
                w.light("graze", r * math.cos(b), r * math.sin(b), STEP + .1, 5200, 2700, (-.12 * math.cos(b), -.12 * math.sin(b), 1), 34, 24, "graze")
    edge = arc(0, 0, R_COL + .62, b0, b1, 54)
    entablature(w, edge)
    parapet(w, edge)
    for s in (a0 + 12, a1 - 12):                                   # two lamps at the steps
        a = math.radians(s)
        lamp(w, (R_COL + 4.2) * math.cos(a), (R_COL + 4.2) * math.sin(a), h=4.5)
    # the clock hangs out from the parapet, right of the axis as one looks at it
    a = AXIS + 17
    with w.at(yaw=a + 90):
        r = R_COL + .62
        if not w.far:
            for x in (-1.0, 1.0):
                w.put(modillion(.4, 1.5, 1.9, WHITE), x, -r + .1, PARA - 3.6)
        w.box((-1.7, -r - 2.2, PARA - 1.9), (1.7, -r + .9, PARA + .4), WHITE, .05)
        w.box((-1.9, -r - 2.4, PARA + .4), (1.9, -r + .9, PARA + .65), WHITE, .05)
        with w.at(0, -r - .75, PARA + 2.05):
            with w.at(m=Matrix.Rotation(PI / 2, 4, "X")):
                w.lathe([(1.1, -.61), (1.32, -.62), (1.36, -.5), (1.36, .5), (1.32, .62), (1.1, .61)], WHITE, 40)
        put_clock(w, 1.3, 0, -r - 1.40, PARA + 2.05)
        put_clock(w, 1.3, 0, -r - .10, PARA + 2.05, 180)


def drum(w):
    w.section("dome")
    n = 64
    w.lathe([(14.9, PARA - 4), (14.9, PARA + 1.6), (15.3, PARA + 1.7), (15.35, PARA + 2.1), (14.3, PARA + 2.15), (14.3, PARA + 4.6), (14.6, PARA + 4.75), (14.6, PARA + 5.2), (13.9, PARA + 5.3), (13.9, 31), (12.6, 31.01)], WHITE, n)
    bays, r = 20, 13.1
    for i in range(bays):
        u0, u1 = 2 * PI * i / bays, 2 * PI * (i + 1) / bays
        with w.front((r * math.cos(u0), r * math.sin(u0)), (r * math.cos(u1), r * math.sin(u1))) as L:
            o = op(L / 2, 1.55, 33.2, 3.9, .775)
            w.wall(0, L, 31, 41.4, [o], WHITE, .5, WHITE)
            w.trim(o, architrave(.26, .11), WHITE)
            hang(w, o, .5, .8, wood=PAINT, bars=4)
            if not w.far:
                w.box((L / 2 - 1.05, -.22, 32.95), (L / 2 + 1.05, .02, 33.2), WHITE, .03, ("+y",))
                for x in (.42, L - .42):
                    pilaster(w, x, .46, 31.6, 41.0, .30, WHITE, None, WHITE)
                    w.box((x - .33, -.42, 40.55), (x + .33, .02, 41.0), WHITE, .04, ("+y",))
    ring = arc(0, 0, 13.0, 0, 360, n)[:-1]
    w.sweep(ring, [(.42, 31), (.42, 31.45), (.3, 31.6), (.1, 31.62)], WHITE, True)
    w.sweep(ring, [(.0, 41.0), (.42, 41.0), (.42, 41.5), (.5, 41.55), (.5, 41.9), (.36, 41.95), (.36, 42.5)], WHITE, True)
    w.sweep(ring, [(o + .34, z) for o, z in cornice(42.5, 1.5, 1.75)], WHITE, True)
    if not w.far:
        for x, y, yaw in along(ring + ring[:1], .98, .3):
            w.put(modillion(.28, .42, 1.15, WHITE), x + .36 * math.sin(math.radians(yaw)), y - .36 * math.cos(math.radians(yaw)), 42.55, yaw)
    w.lathe([(14.6, 43.98), (13.9, 44.0), (13.9, 44.5), (13.6, 44.6), (13.35, 44.65)], WHITE, n)
    dome(w, 13.35, 44.6, 15.2, "landmark_dome", 24, "landmark_dome", .16, 2.12, 96)
    w.lathe([(2.1, 59.35), (2.1, 60.1), (2.35, 60.2), (2.35, 60.5), (1.5, 60.7), (1.2, 61.4), (1.25, 61.9), (1.6, 62.1), (1.55, 62.4), (.9, 63.2), (.42, 64.2), (.30, 64.9), (.46, 65.2), (.50, 65.45), (.3, 65.75), (.12, 65.9), (.07, 66.5), (.001, 67.0)], WHITE, 28)


def flank(w, p, q, bay=4.7, columns=True, first=0.0, last=0.0):
    """A straight side: engaged giant columns over a stepped foot, two tiers of windows."""
    with w.front(p, q) as L:
        x0, x1 = first, L - last
        n = max(1, round((x1 - x0) / bay))
        s = (x1 - x0) / n
        deep = 1.15 if columns else .0
        for i in range(n):
            tall_bay(w, x0 + i * s, x0 + (i + 1) * s, deep, .6)
        path = [(x0, 0), (x1, 0)]
        w.sweep(path, [(.0, 0), (.0, STEP - .32), (-.06, STEP - .28), (-deep - .1, STEP - .26)], WHITE)
        if columns:
            for x, yaw, y in ((x0, -90, deep + .02),)[:not first] + ((x1, 90, 0),)[:not last]:   # the wall's end, where no pylon closes it
                with w.at(x, y, 0, yaw):
                    w.wall(0, deep + .02, CAPS - .02, PARA, [], WHITE)
            for free, a, b in ((first, x0, x0 + .22), (last, x1 - .22, x1)):   # an open end gets a narrow pier
                if not free:
                    w.box((a, 0, 0), (b, deep + .2, CAPS + .1), WHITE, .02)
            col = column(1.4, CAPS - STEP + .28, "corinth", 0, WHITE)
            for i in range(n + 1):
                x = min(max(x0 + i * s, x0 + .95), x1 - .95)
                w.put(col, x, .96, STEP - .28)
                w.light("graze", x + (s / 2 if i < n else -s / 2), .1, STEP, 4200, 2700, (0, .10, 1), 34, 22, "graze")
            w.poly([(x0, deep + .1, CAPS + .01), (x1, deep + .1, CAPS + .01), (x1, 0, CAPS + .01), (x0, 0, CAPS + .01)], WHITE, (0, 1))
        entablature(w, path, brackets=columns, scale=1 if columns else .7)
        parapet(w, path)


def plain(w, p, q):
    with w.front(p, q) as L:
        n = max(1, round(L / 4.6))
        s = L / n
        for z0, z1, h in ((0, 9.6, 3.6), (9.6, ENT, 4.6)):
            ops = [op((i + .5) * s, 1.6, z0 + 2.6, h, 0) for i in range(n)] if L > 3 else []
            w.wall(0, L, z0, z1, ops, WHITE, .3)
            for o in ops:
                w.trim(o, architrave(.2, .07), WHITE)
                hang(w, o, .3, .3, wood=PAINT, bars=4)
        w.sweep([(0, 0), (L, 0)], band(9.4, .4, .16), WHITE)
        w.sweep([(0, 0), (L, 0)], cornice(ENT - 1.0, 1.0, .6), WHITE)
        parapet(w, [(0, 0), (L, 0)])


def build(w):
    ring = outline("posthouse")
    near = lambda x, y: min(range(len(ring)), key=lambda i: math.dist(ring[i], (x, y)))
    a, b = near(.37, -21.41), near(21.02, 4.08)                    # the two ends of the round corner
    ring = ring[a:] + ring[:a]
    b = near(21.02, 4.08)
    corner(w)
    drum(w)
    south, east = ring[0], ring[b]
    w.section("pylons")
    before, after = ring[-1], ring[b + 1]
    # each pylon stands on its corner of the outline, turned with the straight side beside it
    size = 6.4
    with w.front(before, south) as L:
        pylon(w, L - size, L, 0, size)
    with w.front(east, after) as L:
        pylon(w, 0, size, 0, size)
    def middle(p, q, at):
        l = math.dist(p, q)
        d = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
        return (p[0] + d[0] * at - d[1] * size / 2, p[1] + d[1] * at + d[0] * size / 2)
    end = [(R_WALL * math.cos(math.radians(v)), R_WALL * math.sin(math.radians(v))) for v in (AXIS - HALF, AXIS + HALF)]
    for p, q in ((end[1], middle(east, after, size / 2)), (middle(before, south, math.dist(before, south) - size / 2), end[0])):
        with w.front(p, q) as L:                                   # closes the walk between the curved wall and the pylons
            w.wall(0, L, STEP - .3, CAPS + .1, [], WHITE)
    w.section("east")
    flank(w, east, after, first=size, last=5.0)
    with w.front(east, after) as L:
        pylon(w, L - 5.0, L, 0, 5.0)
    w.section("southwest")
    flank(w, before, south, last=size)
    loop = ring[b + 1:]
    w.section("back")
    for p, q in zip(loop, loop[1:]):
        long_front = math.dist(p, q) > 40 and p[1] < 20
        if long_front:
            flank(w, p, q)
        else:
            plain(w, p, q)
    w.section("roof")
    path = ring[b:] + [ring[0]] + arc(0, 0, R_COL, a0r(), a1r(), 24)
    w.poly([(x, y, ENT + .3) for x, y in path], ROOF, (0, 1))
    # a low grey roof behind the parapet of the long east wing, as in the photos, now with solar tiles on its sunny slope
    with w.front(east, after) as L:
        x0, x1, y0, y1, z, up = size + 3, L - 8, 4.0, 17.0, PARA - 1.2, 3.4
        m = (y0 + y1) / 2
        w.poly([(x0, y0, z), (x1, y0, z), (x1 - 5, m, z + up), (x0 + 5, m, z + up)], "renew_solar_tile", (0, 1))
        w.poly([(x1, y1, z), (x0, y1, z), (x0 + 5, m, z + up), (x1 - 5, m, z + up)], "renew_zinc", (0, 1))
        w.poly([(x0, y1, z), (x0, y0, z), (x0 + 5, m, z + up)], "renew_zinc", (0, 1))
        w.poly([(x1, y0, z), (x1, y1, z), (x1 - 5, m, z + up)], "renew_zinc", (0, 1))
        w.sweep([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(-.3, ENT), (-.3, z - .1), (.3, z - .05), (.3, z + .1), (0, z + .1)], WHITE, True)


def a0r():
    return AXIS - HALF - 6


def a1r():
    return AXIS + HALF + 10


def _p(bearing, dist, z=1.65):
    a = math.radians(bearing)
    return (dist * math.cos(a), dist * math.sin(a), z)


VIEWS = {
    "corner": dict(cam=_p(AXIS - 12, 88), look=(0, 0, 31), lens=40, tall=True, sun=(150, 42)),
    "walk": dict(cam=_p(AXIS + 24, 25), look=_p(AXIS - 14, 12, 8), lens=20, sun=(120, 38)),
    "dome": dict(cam=_p(AXIS + 20, 95, 40), look=(0, 0, 45), lens=62, sun=(120, 40)),
    "east": dict(cam=(66, 8, 1.65), look=(28, 26, 14), lens=22, sun=(120, 38)),
    "night": dict(cam=_p(AXIS - 12, 88), look=(0, 0, 31), lens=40, tall=True, night=True),
    "far": dict(cam=_p(AXIS - 12, 88), look=(0, 0, 31), lens=40, tall=True, sun=(150, 42)),
    "air": dict(cam=(90, -90, 95), look=(-15, 20, 18), lens=34, sun=(150, 42)),
}
PEOPLE = {"posthouse": [_p(AXIS, 21)[:2], _p(AXIS + 10, 23)[:2], _p(AXIS - 22, 20)[:2], (30, 5), (31, 5.5), _p(AXIS - 40, 26)[:2]]}
