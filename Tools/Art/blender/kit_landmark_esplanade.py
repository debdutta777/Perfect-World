"""The domed corner store of Dharmatala, "Dipantar House" (RENEWED_CITY.md 8.4). Pivot: middle of the mapped round corner.

The corner points SOUTH-WEST on the map (row 6 of outlines.json): the 39 m front looks west over Chowringhee, the 91 m front south.
Heights: 18.5 m to the parapet is mapped; 34, 29 and 26 m for the three domes are read from photos and are estimates.
"""
import math

from kit_landmark_lib import PI, along, op, outline
from kit_landmark_parts import (TEAK, TRIM, architrave, band, bar_rail, column, cornice, dentils, hang, keystone, modillion, pilaster, rail, rustic, urn, wall_lamp)
from kit_landmark_tower import balcony, belfry, circle, round_floor, tuck

WALL, STONE, ROOF, ROOM = "renew_lime_cream", "landmark_stone_red", "landmark_roof_terrace", "landmark_room_lit"
G, A0, B0, E0, TOP = 5.2, 5.8, 11.2, 16.4, 18.5
MID, RAD = (2.6, -.3), 4.4


def shop(w, x0, x1, deep=1.1):
    """A shop front set back behind the stone arch: teak frame, glass down to a low sill, warm room behind."""
    x, wide = (x0 + x1) / 2, x1 - x0
    w.poly([(x0, 0, .16), (x1, 0, .16), (x1, deep, .16), (x0, deep, .16)], "renew_terrazzo", (0, 1))
    o = op(x, wide, .16, 3.9)
    if w.far:
        return
    w.poly([(x0 - .05, deep + .14, .1), (x1 + .05, deep + .14, .1), (x1 + .05, deep + .14, 3.9), (x0 - .05, deep + .14, 3.9)], "landmark_room_lit")
    for side in (-1, 1):                                          # two show windows, a door between them
        a = op(x + side * wide * .32, wide * .34, .62, 3.0)
        hang(w, a, deep + .12, 1.0, wood=TEAK, bars=1)
        w.box((a["x"] - a["w"] / 2, deep - .06, .16), (a["x"] + a["w"] / 2, deep + .1, .62), TEAK, .012)
    d = op(x, wide * .30, .16, 3.46)
    hang(w, d, deep + .12, 1.0, wood=TEAK, bars=2)
    w.box((x0, deep - .1, 3.62), (x1, deep + .12, 4.1), "renew_board_teak", .012)
    w.poly([(x0 - .1, deep + .02, 3.9), (x1 + .1, deep + .02, 3.9), (x1 + .1, deep + .02, G), (x0 - .1, deep + .02, G)], STONE)
    w.light("point", x, .4, 3.6, 900, 2900, (0, 0, -1), 170, 6, "shop")


def bays(w, L, plan, s, ends=(0, 0)):
    """One straight front. plan: a string, b for an ordinary bay, P for a pedimented bay of twice the width."""
    x, centres = 0.0, []
    for c in plan:
        wide = s if c == "b" else 2 * s
        centres.append((c, x, x + wide))
        x += wide
    assert abs(x - L) < .02, (x, L)
    for c, x0, x1 in centres:
        m, y = (x0 + x1) / 2, 0.0
        if c == "b":
            g = [op(m, s - 1.15, .16, 3.95, .55)]
            first = [op(m, 1.75, 6.55, 2.45, .875)]
            loggia = [op(m, s - 1.25, 11.95, 1.95, (s - 1.25) / 2)]
        else:
            y = -.45
            g = [op(m + q * s * .5, s - 1.3, .16, 3.95, .55) for q in (-1, 1)]
            first = [op(m, 2.4, 6.5, 3.3, 0), op(m - s * .68, 1.0, 6.5, 2.9, 0), op(m + s * .68, 1.0, 6.5, 2.9, 0)]
            loggia = [op(m, 2.4, 11.95, 2.4, 1.2), op(m - s * .68, 1.0, 11.95, 2.9, 0), op(m + s * .68, 1.0, 11.95, 2.9, 0)]
        with w.at(0, y):
            w.wall(x0, x1, 0, G, g, STONE, 1.1, STONE)
            for o in g:
                keystone(w, o, .5, .36, .14, STONE)
                shop(w, o["x"] - o["w"] / 2, o["x"] + o["w"] / 2)
            for x in {round(o["x"] + q * s / 2, 3) for o in g for q in (-1, 1)}:
                x = min(max(x, x0 + .28), x1 - .28)
                rustic(w, x - .30, x + .30, .5, G - .5, STONE, .5, .07)
            w.wall(x0, x1, G, B0, first, WALL, .4, TRIM)
            for o in first:
                w.trim(o, architrave(.24, .11), TRIM)
                if o["rise"]:
                    keystone(w, o, .5, .3)
                hang(w, o, .4, .45, style="sash", bars=2, wood="renew_paint_white")
            if not w.far:
                for o in first:
                    w.box((o["x"] - o["w"] / 2 - .3, -.25, o["z"] - .24), (o["x"] + o["w"] / 2 + .3, .02, o["z"]), TRIM, .03, ("+y",))
            w.wall(x0, x1, B0, E0 + .05, loggia, WALL, .5, TRIM)
            for o in loggia:
                w.trim(op(o["x"], o["w"], o["z"] + o["h"] - .1, .1, o["rise"]) if o["rise"] else o, architrave(.22, .10), TRIM)
                if o["rise"]:
                    keystone(w, o, .42, .28)
                rail(w, [(o["x"] - o["w"] / 2, .22), (o["x"] + o["w"] / 2, .22)], B0 + .75, .95, TRIM, .27, 9, .11, piers=False)
            yd = 3.0 - y                                         # the loggia's back wall runs straight behind the forward bays
            w.poly([(x0, .5, B0 + .7), (x1, .5, B0 + .7), (x1, yd, B0 + .7), (x0, yd, B0 + .7)], "renew_oxide_floor", (0, 1))
            w.poly([(x0, yd, E0 - .1), (x1, yd, E0 - .1), (x1, .5, E0 - .1), (x0, .5, E0 - .1)], WALL, (0, 1))
            door = [op(m + q, 1.3, B0 + .72, 2.7) for q in ((0,) if c == "b" else (-s * .5, s * .5))]
            w.wall(x0, x1, B0 + .7, E0 - .1, door, WALL, .25, TRIM, y=yd)
            for o in door:
                hang(w, o, yd + .25, .6, style="louvre", leaves=w.pick.choice(((0, 0), (0, 0), (80, 80))), bars=2, wood="renew_paint_white")
            if c == "b":
                w.light("point", m, 1.8, E0 - .8, 800, 2700, (0, 0, -1), 170, 7, "room")
                for q in (-1, 1):                                  # slim paired columns carry the loggia arch
                    if not w.far:
                        w.put(column(.26, 2.0, "corinth", 0, TRIM), m + q * ((s - 1.25) / 2 + .20), -.10, 11.95)
            else:
                for z, h in ((A0 + .55, 4.6), (B0 + .75, E0 - B0 - .85)):
                    for q in (-1, 1):
                        for k in (.0, .62):
                            if not w.far:
                                w.box((m + q * (s * .97 - k) - .28, -.38, z - .55), (m + q * (s * .97 - k) + .28, .02, z), TRIM, .03, ("+y",))
                            w.put(column(.42, h, "corinth", 0, TRIM), m + q * (s * .97 - k), -.16, z)
            w.light("graze", m, -.35, A0 + .15, 1300, 2700, (0, .10, 1), 42, 16, "graze")
    for x, yaw, y in ((.005, 90, .4), (L - .005, -90, 3.0)):       # end walls of the loggia
        with w.at(x, y, 0, yaw):
            w.wall(0, 2.6, B0 + .6, E0, [], WALL)
    for x, yaw, y in ((0, -90, 1.3), (L, 90, 0)):                  # the ends of the front, seen in the angle beside the towers
        with w.at(x, y, 0, yaw):
            w.wall(0, 1.3, 0, G, [], STONE)
            w.wall(0, 1.3, G, TOP, [], WALL)
    path = [(0, 0)]
    for c, x0, x1 in centres:
        if c == "P":
            path += [(x0, 0), (x0, -.45), (x1, -.45), (x1, 0)]
    path = [p for i, p in enumerate(path + [(L, 0)]) if i == 0 or p != path[i - 1]]
    lines(w, path)
    for c, x0, x1 in centres:                                     # jambs of the forward bays, pilasters between the others
        if c == "P":
            for px, yaw, py in ((x0, -90, 0), (x1, 90, -.45)):
                with w.at(px, py, 0, yaw):
                    w.wall(0, .45, 0, G, [], STONE)
                    w.wall(0, .45, G, TOP, [], WALL)
            gable(w, x0 + .1, x1 - .1, TOP + .05, 2.1, -.45)
        else:
            if not w.far:
                for x in (x0, x1):
                    pilaster(w, min(max(x, .3), L - .3), .5, A0 + .05, B0 - .1, .14, WALL, "corinth")
                    pilaster(w, min(max(x, .3), L - .3), .5, B0 + .35, E0, .16, WALL, "corinth")
    run = []
    for c, x0, x1 in centres:
        if c == "b":
            run = run + [(x0, .25)] if not run else run
            end = (x1, .25)
        if c == "P" or x1 > L - .01:
            if run:
                rail(w, [run[0], end], TOP + .02, 1.15, TRIM, .30, s)
                for x, y, _ in along([run[0], end], s, 0):
                    w.put(urn(.95), x, y, TOP + 1.22)
            run = []


def lines(w, path, tuck=lambda p: p):
    w.sweep(path, tuck([(.30, 0), (.30, .15), (0, .16)]), "renew_granite")
    w.sweep(path, tuck(band(G - .05, A0 - G + .1, .34)), TRIM)
    w.sweep(path, tuck(band(B0 - .15, .5, .26)), TRIM)
    w.sweep(path, tuck([(0, E0), (.09, E0 + .03), (.09, E0 + .5), (.18, E0 + .56), (.18, E0 + .64), (.04, E0 + .66), (.04, E0 + 1.05)]), TRIM)
    w.sweep(path, cornice(E0 + 1.05, TOP - E0 - 1.05, .85), TRIM)
    dentils(w, path, E0 + 1.09, .12, .15, .18, .25, TRIM)
    if not w.far:
        for x, y, yaw in along(path, .84, .42):
            w.put(modillion(.17, .28, .55), x, y, E0 + 1.10, yaw)


def gable(w, x0, x1, z, rise, y):
    from kit_landmark_secretariat import pediment
    pediment(w, x0, x1, z, rise, y, field=WALL)
    if not w.far:                                                 # a new crest: a rising sun over water, plain relief
        m, zz = (x0 + x1) / 2, z + rise * .30
        w.tube([(m + .42 * math.cos(PI * i / 12), y - .05, zz + .42 * math.sin(PI * i / 12)) for i in range(13)], .05, TRIM, 6)
        for i in range(1, 6):
            a = PI * i / 6
            w.tube([(m + .55 * math.cos(a), y - .04, zz + .55 * math.sin(a)), (m + .85 * math.cos(a), y - .04, zz + .85 * math.sin(a))], .035, TRIM, 5)
        for k in range(2):
            w.tube([(m - 1.1 + 2.2 * i / 16, y - .04, zz - .16 - .2 * k + .05 * math.sin(i * 1.2)) for i in range(17)], .035, TRIM, 5)
    with w.at((x0 + x1) / 2, y + .4):
        w.box((-.4, -.4, z + rise + .15), (.4, .4, z + rise + .85), TRIM, .04)
        w.put(urn(1.4), 0, 0, z + rise + .85)


def build_store(w):
    ring = outline("store")
    find = lambda x, y: min(range(len(ring)), key=lambda i: math.dist(ring[i], (x, y)))
    w.section("west")
    nw, sw = (7.06, 43.14), (.71, 4.33)
    with w.front(nw, sw) as L:
        bays(w, L, "bbbPbbb", L / 8)
    w.section("south")
    a, b = (6.36, -2.39), (91.6, -34.36)
    with w.front(a, b) as L:
        bays(w, L, "bbbbbPbbbbbPbbbbb", L / 19)
    # the round corner: three storeys of windows between columns, then the great dome
    w.section("corner")
    cx, cy = MID
    ring3 = circle(cx, cy, RAD)
    hidden = [i for i in range(10) if math.cos(math.radians(36 * i + 18 - 225)) < -.45]
    round_floor(w, cx, cy, RAD, 0, G, 10, op(0, 1.7, .3, 2.9, .85), STONE, STONE, solid=hidden, lit=1, deep=.4)
    round_floor(w, cx, cy, RAD, G, B0, 10, op(0, 1.35, 6.6, 3.0, .675), WALL, solid=hidden, deep=.4)
    round_floor(w, cx, cy, RAD, B0, E0 + .05, 10, op(0, 1.35, 12.0, 2.5, .675), WALL, solid=hidden, deep=.4)
    lines(w, ring3 + ring3[:1], tuck)
    for i in range(10):
        a = math.radians(36 * i)
        if i in hidden and (i - 1) % 10 in hidden:
            continue
        for z, h in ((A0 + .05, B0 - A0 - .15), (B0 + .35, E0 - B0 - .35)):
            w.put(column(.40, h, "corinth", 0, TRIM), cx + (RAD + .06) * math.cos(a), cy + (RAD + .06) * math.sin(a), z, 36 * i + 90)
    face = [(cx + (RAD + .05) * math.cos(math.radians(t)), cy + (RAD + .05) * math.sin(math.radians(t))) for t in range(135, 316, 9)]
    balcony(w, face, B0 + .36, .95, 1.0, brackets=1.4)
    w.sweep(ring3, [(-.1, TOP), (-.1, TOP + 1.1), (.05, TOP + 1.15), (.05, TOP + 1.35), (-.6, TOP + 1.4)], TRIM, True)
    tip = belfry(w, cx, cy, TOP + 1.3, 3.75, 6.2, 3.75, 8, clocks=(225, 135, 315, 45), ribs=16)
    for t in (165, 225, 285):
        u = math.radians(t)
        w.light("graze", cx + 6.2 * math.cos(u), cy + 6.2 * math.sin(u), .2, 5200, 2700, (-.10 * math.cos(u), -.10 * math.sin(u), 1), 26, 34, "graze")
        w.light("graze", cx + 4.6 * math.cos(u), cy + 4.6 * math.sin(u), TOP + 1.5, 1500, 2700, (-.12 * math.cos(u), -.12 * math.sin(u), 1), 40, 16, "graze")
    # north tower, over the mapped square block at the end of the west front
    w.section("north")
    sq = [(4.03, 44.24), (6.09, 51.09), (13.13, 48.9), (11.19, 43.55)][::-1]
    order = sq if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(sq, sq[1:] + sq[:1])) > 0 else sq[::-1]
    tower(w, order, 2.75, 3.6, 4.0, 2.55)
    w.section("eastend")
    sq = [(91.6, -34.36), (94.22, -26.13), (87.2, -23.4), (84.4, -31.66)]
    order = sq if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(sq, sq[1:] + sq[:1])) > 0 else sq[::-1]
    c = (sum(p[0] for p in order) / 4, sum(p[1] for p in order) / 4)
    belfry(w, *c, TOP + .2, 2.2, 3.1, 2.0, 8, ribs=12)
    # the plain sides at the back, on the mapped outline
    w.section("back")
    i0 = find(91.6, -34.36)
    path = ring[i0:] + ring[:i0]
    end = min(range(len(path)), key=lambda i: math.dist(path[i], (11.19, 43.55)))
    for p, q in zip(path[:end], path[1:end + 1]):
        with w.front(p, q) as L:
            n = max(1, round(L / 4.4))
            for z0, z1, h in ((0, G, 2.6), (G, B0, 2.8), (B0, E0 + 1.1, 2.6)):
                ops = [op((k + .5) * L / n, 1.4, z0 + 1.5, h, 0) for k in range(n)] if L > 3 else []
                w.wall(0, L, z0, z1, ops, STONE if z0 == 0 else WALL, .3, TRIM)
                for o in ops:
                    w.trim(o, architrave(.18, .06), TRIM)
                    hang(w, o, .3, .35, style="louvre", leaves=w.pick.choice(((0, 0), (0, 0), (80, 80))), bars=2, wood="renew_paint_white")
            for z in (G, B0 - .1):
                w.sweep([(0, 0), (L, 0)], band(z, .4, .16), TRIM)
            w.sweep([(0, 0), (L, 0)], cornice(E0 + 1.05, TOP - E0 - 1.05, .5), TRIM)
            w.sweep([(0, 0), (L, 0)], [(-.1, TOP), (-.1, TOP + 1.1), (-.5, TOP + 1.1), (-.5, TOP)], WALL)
    w.section("roof")
    w.poly([(x, y, TOP + .01) for x, y in ring], ROOF, (0, 1))


def tower(w, ring, r, stage, open_h, dome_h):
    """A square tower to the cornice like the fronts, one closed stage with louvred bells' openings above it, then an open belfry."""
    n = len(ring)
    for p, q in zip(ring, ring[1:] + ring[:1]):
        with w.front(p, q) as L:
            m = L / 2
            for z0, z1, o, mat in ((0, G, op(m, 2.6, .16, 3.0, 1.0), STONE), (G, B0, op(m, 1.7, 6.5, 2.5, .85), WALL), (B0, E0 + .05, op(m, 1.7, 12.0, 2.3, .85), WALL)):
                w.wall(0, L, z0, z1, [o], mat, .4, TRIM if z0 else STONE)
                w.trim(o, architrave(.24, .1), TRIM if z0 else STONE)
                keystone(w, o, .45, .3, .14, TRIM if z0 else STONE)
                hang(w, o, .4, .5, bars=2, wood="renew_paint_white" if z0 else TEAK)
            for x in (.5, L - .5):
                for z0, z1 in ((A0 + .05, B0 - .1), (B0 + .35, E0)):
                    if not w.far:
                        pilaster(w, x, .62, z0, z1, .16, WALL, "corinth")
                rustic(w, x - .42, x + .42, .5, G - .1, STONE, .5, .07)
            z = TOP + .1
            o = op(m, 1.5, z + .9, 1.3, .75)
            w.wall(.55, L - .55, z, z + stage, [o], WALL, .35, TRIM, y=.55)
            with w.at(0, .55):
                w.trim(o, architrave(.2, .09), TRIM)
                hang(w, o, .35, .3, style="louvre", leaves=(0, 0), bars=1)
                if not w.far:
                    for x in (.95, L - .95):
                        pilaster(w, x, .42, z + .1, z + stage - .2, .12, WALL, None)
    path = list(ring)
    lines(w, path + path[:1])
    z = TOP + .1 + stage
    inner = [(p[0] + (sum(q[0] for q in ring) / n - p[0]) * .16, p[1] + (sum(q[1] for q in ring) / n - p[1]) * .16) for p in ring]
    w.sweep(inner, cornice(z - .3, .55, .5), TRIM, True)
    w.poly([(x, y, z + .2) for x, y in inner], ROOF, (0, 1))
    rail(w, inner, z + .2, .85, TRIM, .27, 9, .10, closed=True, piers=False)
    for x, y in inner:
        w.put(urn(1.1), x, y, z + .2)
    cx, cy = sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n
    return belfry(w, cx, cy, z + .2, r, open_h * .62, dome_h, 8, ribs=12)


build = build_store
VIEWS = {
    "corner": dict(cam=(-38, -40, 1.65), look=(8, 4, 15), lens=22, sun=(235, 30)),
    "dome": dict(cam=(-26, -22, 14), look=(3, 0, 25), lens=50, sun=(235, 35)),
    "west": dict(cam=(-42, 24, 1.65), look=(4, 24, 12), lens=26, sun=(250, 32)),
    "shops": dict(cam=(14, -20, 1.65), look=(30, -11, 5.5), lens=24, sun=(200, 45)),
    "night": dict(cam=(-38, -40, 1.65), look=(8, 4, 15), lens=22, night=True),
    "far": dict(cam=(-38, -40, 1.65), look=(8, 4, 15), lens=22, sun=(235, 30)),
}
PEOPLE = {"store": [(-6, -8), (-7, -7), (12, -12), (22, -17), (-4, 20), (30, -22)]}
