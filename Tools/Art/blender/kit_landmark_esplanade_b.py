"""The curved mansions of Dharmatala (RENEWED_CITY.md 8.4). Pivot: mean of the mapped outline points, at pavement level.

The plan follows the mapped outline: a round tower that looks west-south-west, a turret on each side of it, two hollow curved wings and a
round bay at the end of each wing. Heights come from one good photo and are estimates: wings 20 m, core 24 m, tower with its dome 36 m.
"""
import math

from kit_landmark_lib import PI, op, outline
from kit_landmark_parts import (IRON, TRIM, architrave, band, cornice, dentils, hang, keystone, modillion, rail, rustic, urn, wall_lamp)
from kit_landmark_tower import balcony, belfry, circle, round_floor, tuck

WALL, TRIMW, OCHRE, ROOF = "renew_lime_white", "landmark_white", "landmark_ochre", "landmark_roof_terrace"
GROUND, FLOOR_H, WING, CORE = 5.0, 3.75, 20.0, 23.75
TOWER, T_RAD = (-25.1, -12.2), 6.3
TURRETS, U_RAD = ((-22.7, 1.6), (-14.0, -19.8)), 3.1
ENDS, E_RAD = ((-15.2, 30.0), (16.7, -30.0)), 2.75
NORTH = [(-16.9, 27.93), (-14.82, 26.44), (-12.31, 21.83), (-11.89, 18.85), (-12.83, 14.46), (-14.56, 10.28), (-17.68, 8.38), (-20.74, 5.98), (-22.6, 5.4), (-23.2, 3.8)]
SOUTH = [(-13.4, -21.8), (-11.7, -22.9), (-7.51, -21.11), (-5.9, -19.54), (-3.82, -18.52), (-.38, -17.43), (4.26, -18.19), (6.93, -20.02), (9.29, -21.67), (10.76, -22.78), (13.25, -26.8), (13.6, -28.6), (15.0, -29.3)]
BACK = [(18.6, -29.6), (22.7, -22.5), (23.6, -15.4), (25.0, -10.0), (23.6, -5.4), (17.5, -1.25), (8.5, -3.5), (1.75, -2.9), (-6.0, -6.2), (-8.5, -1.3), (-9.0, 7.2), (-2.6, 3.0), (2.5, 9.8), (4.4, 13.4), (9.8, 18.6), (9.0, 22.4), (6.7, 26.9), (-2.3, 29.4), (-8.5, 31.5), (-14.2, 31.7)]
KEEP = [(-18.5, 7.4), (-24.2, 3.0), (-26.0, -6.0), (-20.0, -18.0), (-13.4, -21.4), (-9.0, -20.0), (-8.0, -8.0), (-10.0, 3.0)]
SHUT = ((0, 0), (0, 0), (35, 35), (80, 80), (80, 0))


def spread(path, step=2.9):
    """The path cut into nearly equal chords, so the bays march evenly round a curve."""
    lens = [math.dist(a, b) for a, b in zip(path, path[1:])]
    total = sum(lens)
    n, out, i, gone = max(1, round(total / step)), [path[0]], 0, 0.0
    for k in range(1, n):
        want = total * k / n
        while gone + lens[i] < want:
            gone += lens[i]
            i += 1
        t = (want - gone) / lens[i]
        a, b = path[i], path[i + 1]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out + [path[-1]]


def hood(w, o, kind):
    """What stands over a window: a small gable, a curved hood or a flat shelf, changing from floor to floor."""
    if w.far:
        return
    a, z = o["w"] / 2 + .28, o["z"] + o["h"] + o["rise"] + .24
    w.box((o["x"] - a, -.26, z), (o["x"] + a, .02, z + .12), TRIMW, .02, ("+y",))
    if kind == 0:
        w.prism([(o["x"] - a, z + .12), (o["x"] + a, z + .12), (o["x"], z + .52)], -.22, 0, TRIMW)
    elif kind == 1:
        w.prism([(o["x"] - a, z + .12), (o["x"] + a, z + .12)] + [(o["x"] + a * math.cos(PI * i / 10), z + .12 + .38 * math.sin(PI * i / 10)) for i in range(1, 10)], -.22, 0, TRIMW)


def wing(w, path, top, front=True):
    pts = spread(path) if front else path
    floors = int(round((top - GROUND) / FLOOR_H))
    for p, q in zip(pts, pts[1:]):
        with w.front(p, q) as L:
            n = 1 if front else max(1, round(L / 3.4))
            if L < 1.6:
                n = 0
            xs = [(i + .5) * L / max(1, n) for i in range(n)]
            arch = [op(x, min(1.9, L / max(1, n) - .8), .2, 2.9, min(1.9, L / max(1, n) - .8) / 2) for x in xs]
            w.wall(0, L, 0, GROUND, arch, OCHRE, .9 if front else .3, OCHRE)
            for o in arch:
                w.trim(o, architrave(.2, .08), "renew_stucco_trim_ochre")
                keystone(w, o, .4, .28, .14, "renew_stucco_trim_ochre")
                hang(w, o, .9 if front else .3, .9 if front else .3, bars=2)
                if front and not w.far:
                    w.light("point", o["x"], .3, 3.6, 500, 2700, (0, 0, -1), 170, 5, "shop")
            if front:
                rustic(w, 0, .36, .5, GROUND - .35, OCHRE, .5, .05)
                rustic(w, L - .36, L, .5, GROUND - .35, OCHRE, .5, .05)
            for f in range(floors):
                z = GROUND + f * FLOOR_H
                ops = [op(x, 1.15, z + .95, 2.0, .22 if f % 2 else 0) for x in xs]
                w.wall(0, L, z, z + FLOOR_H, ops, WALL, .3, TRIMW)
                for o in ops:
                    w.trim(o, architrave(.16, .07), TRIMW)
                    if front:
                        hood(w, o, f % 3)
                    hang(w, o, .3, .42, style="louvre", leaves=w.pick.choice(SHUT), bars=2, wood="renew_paint_white")
                    if not w.far:
                        w.box((o["x"] - .82, -.18, o["z"] - .14), (o["x"] + .82, .02, o["z"]), TRIMW, .02, ("+y",))
    path = pts
    w.sweep(path, [(.10, 0), (.10, .17), (0, .2)], "renew_granite")
    w.sweep(path, band(GROUND - .2, .5, .30), TRIMW)
    for f in range(1, floors):
        w.sweep(path, band(GROUND + f * FLOOR_H - .1, .34, .20), TRIMW)
    w.sweep(path, cornice(top - .55, .75, .62), TRIMW)
    if front:
        dentils(w, path, top - .50, .10, .13, .16, .24, TRIMW)
        rail(w, [(x, y) for x, y in inset(path, .25)], top + .2, 1.05, TRIMW, .28, 2.95)
        for f in (1, 3):
            cut = len(pts) // 3                                    # the balconies run along the middle of the curve
            balcony(w, pts[cut:-cut], GROUND + f * FLOOR_H + .28, .85, 1.0, TRIMW, brackets=1.5)
        for p, q in list(zip(pts, pts[1:]))[::2]:
            with w.front(p, q) as L:
                w.light("graze", L / 2, -.4, GROUND + .35, 1000, 2700, (0, .10, 1), 40, 16, "graze")
    else:
        w.sweep(path, [(-.1, top + .1), (-.1, top + 1.1), (-.45, top + 1.1), (-.45, top + .1)], WALL)


def inset(path, d):
    out = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        l = math.dist(a, b)
        out.append((p[0] - (b[1] - a[1]) / l * d, p[1] + (b[0] - a[0]) / l * d))
    return out


def seen(cx, cy, n, out, spread_deg):
    """Panels of a round tower that look away from the building are open; the others are plain wall."""
    return [i for i in range(n) if math.cos(math.radians(360 * (i + .5) / n - out)) < math.cos(math.radians(spread_deg))]


def round_tower(w, c, r, n, out, spread_deg, floors, balconies, rail_h=1.0):
    cx, cy = c
    hidden = seen(cx, cy, n, out, spread_deg)
    wide = 2 * PI * r / n
    round_floor(w, cx, cy, r, 0, GROUND, n, op(0, min(1.9, wide * .6), .2, 2.8, min(1.9, wide * .6) / 2), OCHRE, "renew_stucco_trim_ochre", solid=hidden, lit=.9, deep=.4)
    for f in range(floors):
        z = GROUND + f * FLOOR_H
        round_floor(w, cx, cy, r, z, z + FLOOR_H, n, op(0, min(1.2, wide * .5), z + (.45 if f in balconies else .95), 2.5 if f in balconies else 2.0, 0 if f % 2 else .24), WALL, TRIMW,
                    solid=hidden, paint="renew_shutter_leaf", style="louvre", deep=.3, strips=.34)
    ring = circle(cx, cy, r)
    w.sweep(ring, tuck([(.12, 0), (.12, .17), (0, .2)]), "renew_granite", True)
    w.sweep(ring, tuck(band(GROUND - .2, .5, .34)), TRIMW, True)
    for f in range(1, floors):
        w.sweep(ring, tuck(band(GROUND + f * FLOOR_H - .1, .34, .20)), TRIMW, True)
    for f in balconies:
        a0, a1 = out - spread_deg * .80, out + spread_deg * .80
        k = 14
        arc = [(cx + (r + .02) * math.cos(math.radians(a0 + (a1 - a0) * i / k)), cy + (r + .02) * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
        balcony(w, arc, GROUND + f * FLOOR_H + .28, .95, rail_h, TRIMW, brackets=1.35)
    top = GROUND + floors * FLOOR_H
    w.poly([(x, y, top + .21) for x, y in ring], ROOF, (0, 1))
    w.sweep(ring, tuck(cornice(top - .5, .75, .7)), TRIMW, True)
    dentils(w, ring + ring[:1], top - .45, .10, .13, .16, .24, TRIMW)
    return top


def build_mansions(w):
    w.section("north")
    wing(w, NORTH, WING)
    w.section("south")
    wing(w, SOUTH, WING)
    w.section("tower")
    out = 207.0                                                   # west-south-west, anticlockwise from east
    top = round_tower(w, TOWER, T_RAD, 14, out, 112, 6, (0, 1, 2, 3, 4, 5))
    rail(w, circle(*TOWER, T_RAD - .1, 40), top + .22, .95, TRIMW, .30, 9, .11, closed=True, piers=False)
    tip = belfry(w, *TOWER, top + .2, 4.5, 3.0, 3.2, 10, TRIMW, "landmark_dome", None, 20, False)
    for t in (out - 45, out, out + 45):
        a = math.radians(t)
        w.light("graze", TOWER[0] + 9.2 * math.cos(a), TOWER[1] + 9.2 * math.sin(a), .2, 5200, 2700, (-.10 * math.cos(a), -.10 * math.sin(a), 1), 26, 34, "graze")
    w.section("turrets")
    for c, aim in zip(TURRETS, (150.0, 265.0)):
        t = round_tower(w, c, U_RAD, 8, aim, 118, 5, (1, 3))
        belfry(w, *c, t + .2, 2.5, 2.9, 1.9, 8, TRIMW, "landmark_dome", None, 12, False)
    w.section("ends")
    for c, aim in zip(ENDS, (170.0, 270.0)):
        t = round_tower(w, c, E_RAD, 8, aim, 130, 4, (0, 2))
        belfry(w, *c, t + .1, 2.2, 2.4, 1.7, 8, TRIMW, "landmark_dome", None, 12, False)
    w.section("back")
    wing(w, BACK, WING, False)
    for p, q in zip(KEEP, KEEP[1:] + KEEP[:1]):
        with w.front(p, q) as L:
            w.wall(0, L, WING, CORE, [op(L * k, 1.1, WING + 1.3, 1.7) for k in ((.5,) if L < 5 else (.27, .73))], WALL, .25, TRIMW)
            if (p[0] + q[0]) / 2 < -15:                           # the front of the core shows between the tower and its turrets
                w.wall(0, L, 0, GROUND, [], OCHRE)
                w.wall(0, L, GROUND, WING, [], WALL)
                for f in range(5):
                    w.sweep([(0, 0), (L, 0)], band(GROUND + f * FLOOR_H - .1, .34, .12), TRIMW)
            for k in ((.5,) if L < 5 else (.27, .73)):
                o = op(L * k, 1.1, WING + 1.3, 1.7)
                w.trim(o, architrave(.14, .06), TRIMW)
                hang(w, o, .25, .3, style="louvre", leaves=(0, 0), bars=2, wood="renew_paint_white")
    w.sweep(KEEP, cornice(CORE - .4, .6, .5), TRIMW, True)
    w.sweep(KEEP, [(-.1, CORE + .1), (-.1, CORE + 1.0), (-.4, CORE + 1.0), (-.4, CORE + .1)], WALL, True)
    w.section("roof")
    w.poly([(x, y, CORE + .15) for x, y in KEEP], ROOF, (0, 1))
    ring = [ENDS[0]] + NORTH + [TURRETS[0], TOWER, TURRETS[1]] + SOUTH + [ENDS[1]] + BACK
    w.poly([(x, y, WING + .12) for x, y in ring], ROOF, (0, 1))
    # 2042: a light timber room with solar tiles on the roof, set back out of sight of the street, and planters
    with w.at(1.0, 21.5, WING + .12, -25):
        for x in (-4, 0, 4):
            for y in (-2.4, 2.4):
                w.box((x - .09, y - .09, 0), (x + .09, y + .09, 2.7), "renew_teak_oiled", .01)
        w.poly([(-4.8, -3.1, 2.7), (4.8, -3.1, 2.7), (4.8, 3.1, 3.2), (-4.8, 3.1, 3.2)], "renew_solar_tile", (0, 1))
        w.poly([(-4.8, 3.1, 3.12), (4.8, 3.1, 3.12), (4.8, -3.1, 2.62), (-4.8, -3.1, 2.62)], "renew_teak_oiled", (0, 1))
        w.box((-4.8, -3.16, 2.58), (4.8, -3.08, 2.74), "renew_teak_oiled", .01)


build = build_mansions
VIEWS = {
    "front": dict(cam=(-78, -38, 1.65), look=(-14, -4, 17), lens=25, sun=(225, 38)),
    "tower": dict(cam=(-46, -30, 1.65), look=(-24, -10, 17), lens=26, sun=(225, 42), tall=True),
    "street": dict(cam=(-36, 20, 1.65), look=(-16, 10, 8), lens=24, sun=(240, 38)),
    "night": dict(cam=(-78, -38, 1.65), look=(-14, -4, 17), lens=25, night=True),
    "far": dict(cam=(-78, -38, 1.65), look=(-14, -4, 17), lens=25, sun=(225, 38)),
    "air": dict(cam=(-60, -70, 70), look=(0, 0, 8), lens=30, sun=(225, 42)),
}
PEOPLE = {"mansions": [(-38, -18), (-36, -19), (-30, 8), (-22, 16), (-4, -28), (-34, -4)]}
