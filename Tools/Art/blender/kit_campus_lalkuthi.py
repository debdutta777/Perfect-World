"""Lalkuthi Government School as a place to walk in: the shapes of kit_magischool_lalkuthi.py opened up, furnished and made solid. Positions come from
the core's campus plan (D:/PWWork/schools/s2/plans.tsv, written by pwcampus).

  blender -b --factory-startup -P kit_campus_lalkuthi.py -- [--only part,part]    exports meshes whose name holds one of the parts; the plan is always whole
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_campus as C  # noqa: E402
import kit_magischool as S  # noqa: E402
import kit_magischool_lalkuthi as L  # noqa: E402
import kit_magischool_rooms as R  # noqa: E402
from kit_magischool_lib import TAU, Kit, T, bezier, offset, place, smooth, walk  # noqa: E402

PLANS = "D:/PWWork/schools/s2/plans.tsv"
FBX = "D:/PWWork/artlab/fbx/campus"
OUT = os.path.join(HERE, "..", "landmarks", "lalkuthi_place.json")
A, B, CX, CY, Z0, FH, FLOORS, N = 34.0, 22.0, 150.0, 156.0, .30, 4.0, 8, 240
LIFTS = (-2.8, 2.8)
LIFT_Y = 143.2
SOUTH, NORTH = -math.pi / 2, math.pi / 2
ROOMS = [(side, i, *sorted((SOUTH + side * (.40 + .524 * i), SOUTH + side * (.40 + .524 * (i + 1))))) for side in (1, -1) for i in range(5)]
TEACH = {1: ("Class XI, room {n}", "Class XI meets in the room by the lift."), 2: ("Class IX, room {n}", "Class IX is out on the field."), 3: ("Class X, room {n}", "Class X is at assembly."),
         4: ("Studio {n}", "The studios open after the first bell."), 5: ("Workshop {n}", "A teacher opens the workshops."), 6: ("Language room {n}", "The language rooms open at ten."), 7: ("Staff room {n}", "For teachers.")}

site = C.Site()


def P(share, b):
    return np.array([CX + A * share * math.cos(b), CY + B * share * math.sin(b)])


def arc(share, b0, b1, n=24):
    return np.array([P(share, b) for b in np.linspace(b0, b1, n)])


def deck_line(f):
    """The edge of one deck: it swells and turns from floor to floor and opens in the south cleft for the lifts."""
    a = np.arange(N) / N * TAU
    r = np.maximum(1.03 + .075 * np.sin(2 * a + f * .62 + .5) + .035 * np.sin(3 * a - f * .8) - .010 * f, .945)
    gap = np.abs((a - 1.5 * math.pi + math.pi) % TAU - math.pi)
    r = r + (.50 - r) * (1 - smooth(.22 * .78, .22 * 1.32, gap))
    return np.c_[CX + A * r * np.cos(a), CY + B * r * np.sin(a)]


def wave(f, b):
    return math.sin(2 * b + f * .62 + .5)


def angle(p):
    return math.atan2((p[1] - CY) / B, (p[0] - CX) / A)


def near(a, b):
    return abs((a - b + math.pi) % TAU - math.pi)


ring_walk = C.round_curve(CX, CY, 7.75, 4.55, math.radians(200), 1)
VOID = lambda grow=0.0: np.array([(CX + (8.58 + grow) * math.cos(a), CY + (5.38 + grow) * math.sin(a)) for a in np.arange(N) / N * TAU])
BRIDGES = {2: [((150, 176), (150, 186))], 3: [((104, 134), (122, 146)), ((196, 134), (178, 146))]}


def shoulder(f, y=138.6):
    """Where the line y crosses the two shoulders of the cleft."""
    q = [p for p in deck_line(f) if abs(p[1] - y) < .7]
    left, right = max(p[0] for p in q if p[0] < CX), min(p[0] for p in q if p[0] > CX)
    return left, right


def tower():
    spots = []
    st = Kit(3)
    spots = C.ribbon(site, st, "tower_stair", ring_walk, 0.0, FLOORS, Z0, FH)
    st.put("SM_campus_tower_stair")
    rnd = random.Random(5)
    for f in range(FLOORS + 1):
        k, g = Kit(20 + f), Kit(40 + f)        # the building; the glass of its rooms
        z, zone, top = Z0 + f * FH, f"tower_{f}", Z0 + (f + 1) * FH - .55
        if f == 0:
            line = np.array([P(1.07, b) for b in np.arange(N) / N * TAU])
            k.plate(offset(line, .9), 0, .15, "ms_paving_dark", "ms_ceramic_edge", "ms_lime")
            k.plate(line, 0, Z0, "ms_paving", "ms_ceramic_edge", "ms_lime")
            site.floor(zone, offset(line, .9), .15)
            site.floor(zone, line, Z0)
            ground_floor(k)
        else:
            line = deck_line(f)
            hole = VOID()
            k.plate(line, z - .55, z, "ms_floor", "ms_ceramic_edge", "ms_bamboo", [(-.14, 0), (0, .10), (.05, .45), (-.12, .78), (-.9, 1)], hole)
            k.bar(np.c_[hole, np.full(N, z - .27)], .14, .60, "ms_ceramic_edge", closed=True, bev=.05)
            k.bar(np.c_[offset(hole, -.10), np.full(N, z - .36)], .03, .04, "ms_teal", closed=True)
            k.bar(np.c_[offset(line, .055), np.full(N, z - .36)], .03, .05, "ms_teal" if f in (2, 5, 8) else "ms_bronze", closed=True)
            site.floor(zone, line, z, hole, .5)
            # what opens: lift gates, stairs, bridges
            gates = [(CX + dx, 145.1, .82) for dx in LIFTS]
            cuts = list(gates)
            if f in (2, 4, 6):
                x0, x1 = shoulder(f)
                cuts += [(x0 - 1.0, 138.6, 1.75), (x1 + 1.0, 138.6, 1.75)]
                m = S.bridge((x0 - 2.2, 138.6), (x1 + 2.2, 138.6), z - .04, 2.5, .22)
                m.put(f"SM_campus_cleft_bridge_{f}")
                walk_way(f"cleft_{f}", (x0 - 2.2, 138.6), (x1 + 2.2, 138.6), z, 2.5, .22, 2.3)
            for a, b in BRIDGES.get(f, ()):
                end = min((a, b), key=lambda q: math.hypot((q[0] - CX) / A, (q[1] - CY) / B))
                cuts.append((*toward(end, f), 2.15))
            rail = offset(line, -1.55)
            lip = offset(line, -1.5)
            in_cleft = lambda p: near(angle(p), SOUTH) < .31
            inner = np.array([p if not in_cleft(p) else q for p, q in zip(rail, offset(line, -.12))])
            site.rail(k, zone, inner, z, cuts)
            site.rail(k, zone, offset(hole, .12), z, [(*spots[f - 1][0], .80)])
            for dx in LIFTS:
                k.box((CX + dx, 145.02, z - .10), (1.7, .5, .16), "ms_bronze", bev=.03)
                site.block(zone, (CX + dx, 145.02, z - .15), (1.7, .6, .30))
            # planted troughs and the sun side between rail and edge
            for run in C.runs(offset(line, -.78), [c if c[2] > 1 else (c[0], c[1], 1.4) for c in cuts] + [(CX, 145.0, 7.4)]):
                if len(run) < 3:
                    continue
                k.sweep(np.c_[run, np.full(len(run), z + .18)], [(-.62, -.18), (.62, -.18), (.64, .20), (.55, .20), (.53, .10), (-.53, .10), (-.55, .20), (-.64, .20)], "ms_ceramic_edge")
                k.grid(np.stack([np.c_[offset(run, .54, False), np.full(len(run), z + .29)], np.c_[offset(run, -.54, False), np.full(len(run), z + .29)]]), "ms_soil")
                k.bar(np.c_[offset(run, -.66, False), np.full(len(run), z + .03)], .03, .03, "ms_warm_soft")
                for p, ang, s in walk(run, 1.45):
                    w = wave(f, angle(p))
                    if f < FLOORS and w < .0:
                        for q in (-.36, .36):
                            e = p + np.array([math.cos(ang), math.sin(ang)]) * q + np.array([math.sin(ang), -math.cos(ang)]) * .30
                            place(S.once("fin", S.fin), T(*e, z + .30, ang + math.pi / 2 - .55, (1, 1, .9)))
                        place(C.plant("gold" if rnd.random() < .5 else "fern"), T(*(p - np.array([math.sin(ang), -math.cos(ang)]) * .30), z + .22, rnd.random() * 6, rnd.uniform(.5, .7)))
                    else:
                        place(C.plant(rnd.choice(("shrub", "flower", "fern", "shrub2", "flower", "gold"))), T(*p, z + .24, rnd.random() * 6, rnd.uniform(.72, 1.15)))
                        if rnd.random() < .62:
                            e = p + np.array([math.sin(ang), -math.cos(ang)]) * .72
                            place(C.plant("vine" if rnd.random() < .78 else "vine_flower"), T(*e, z + .18, ang, (.62, 1, rnd.uniform(.45, 1.15))))
                    if f < FLOORS and .0 <= w < .30 and rnd.random() < .5:
                        e = p + np.array([math.sin(ang), -math.cos(ang)]) * .55
                        place(S.once("screen_lotus", lambda: S.screen("lotus")), T(*e, z + .05, ang, (.48, 1, .98)))
            if f < FLOORS:
                for b in np.arange(8) / 8 * TAU + .3 + f * .31:   # small trees where a deck swells
                    w = wave(f, b)
                    if w > .55 and near(b, SOUTH) > .5 and near(b, NORTH) > .3:
                        i = int((b % TAU) / TAU * N)
                        C.tree("small", 3.4, (*offset(line, -.85)[i], z + .25), i)
        if f < FLOORS:
            if f:
                storey(k, g, f, z, top, zone)
                for b in (-1.05, -.35, .35, 1.0):    # the decks glow after dark: that is what one sees of a school in the evening
                    for side in (0, 1):
                        site.lamp(*P(.93, math.pi - b if side else b), top - .35, 2600, 2900, 10)
                g.put(f"SM_campus_tower_panes_{f}")
            core(k, f, z, top, zone)
        else:
            roof(k, z, zone)
        k.put(f"SM_campus_tower_{f}")
    c = Kit(9)
    L.Z0, L.FH, L.FLOORS = Z0, FH, FLOORS
    L.crown(c)
    c.put("SM_campus_tower_crown")
    lifts()


def toward(end, f):
    """The place on a deck's edge where a bridge from outside lands."""
    q = deck_line(f)
    d = np.array(end, float)
    out = offset(q, -1.0)
    i = np.linalg.norm(q - d, axis=1).argmin()
    return out[i]


def walk_way(zone, a, b, z, w, sag, guard=2.4):
    """The body's floor and sides of a floating bridge."""
    a, b = np.array(a, float), np.array(b, float)
    n = max(12, int(np.linalg.norm(b - a)))
    t = np.linspace(0, 1, n)
    c, zz = a + (b - a) * t[:, None], z + .03 + sag * np.sin(math.pi * t)
    l, r = offset(c, -w / 2, False), offset(c, w / 2, False)
    k = site.zone("bridge_" + zone)
    k.grid(np.stack([np.c_[r, zz], np.c_[l, zz], np.c_[l, zz - .3], np.c_[r, zz - .3]]), "ms_dark", cv=True)
    for e, d in ((l, -1), (r, 1)):
        i, o = offset(c, d * (w / 2 - .12), False), offset(c, d * (w / 2 + .05), False)
        m = slice(1, n - 1)
        k.grid(np.stack([np.c_[i, zz - .2][m], np.c_[i, zz + guard][m], np.c_[o, zz + guard][m], np.c_[o, zz - .2][m]]), "ms_dark", cv=True)


def core(k, f, z, top, zone):
    """The round middle: bamboo walls round the hanging stair, open to the lift lobby and to the north gallery."""
    doors = [SOUTH, NORTH] + ([0.0, math.pi] if f == 0 else [])
    cuts = [(*P(.40, b), 1.75) for b in doors]
    line = arc(.40, 0, TAU, N + 1)[:-1]
    for run in C.runs(line, cuts):
        k.band(run, z, top, "ms_wall", thick=.24)
        site.wall(zone, run, z, top, thick=.26)
        for q in (-.14, .14):
            for p, ang, s in walk(offset(run, q, False), .30):
                k.box((*p, (z + top) / 2), (.22, .05 + .05 * math.sin(s * 60) ** 2, top - z - .04), "ms_bamboo_v", ang, .014)
        for e, d in ((run[0], run[1] - run[0]), (run[-1], run[-1] - run[-2])):
            k.box((*e, (z + top) / 2), (.16, .42, top - z), "ms_bronze", math.atan2(d[1], d[0]), .03)
    for s, m in ((.45, "ms_warm_soft"), (.335, "ms_warm_soft")):
        k.bar(np.c_[arc(s, 0, TAU, N + 1)[:-1], np.full(N, top - .03)], .16, .05, m, closed=True)
    for b in doors[:2]:
        p = P(.40, b)
        k.box((*p, top - .25), (3.2, .44, .30), "ms_bronze", 0, .04)
    site.lamp(CX - 11, CY, top - .3, 1500, 3000, 9, "always")
    site.lamp(CX + 11, CY, top - .3, 1500, 3000, 9, "always")


def inside_poly(q, p, m=0.0):
    q = offset(q, -m) if m else q
    return S.inside(q, p[0], p[1])


def storey(k, g, f, z, top, zone):
    """Ten rooms round the core, glass towards the decks."""
    for side in (1, -1):  # the lobby's side walls and the gallery's
        for b in (SOUTH + side * .40, NORTH - side * .12):
            radial(k, zone, b, z, top, "ms_bamboo_v")
    num, line = 0, deck_line(f)
    for side, i, b0, b1 in ROOMS:
        num += 1
        main, lab = f == 1 and side == 1 and i == 0, f == 1 and side == -1 and i == 0
        if i < 4:
            radial(k, zone, b1 if side == 1 else b0, z, top, "ms_wall" if (i + f) % 2 else "ms_bamboo_v")
        out, mid = arc(.77, b0, b1, 30), (b0 + b1) / 2
        d = P(.77, mid)
        t = P(.77, mid + .01) - P(.77, mid - .01)
        turn = math.atan2(t[1], t[0])
        cut = [(*d, 1.24)]
        for run in C.runs(out, cut, False):
            g.band(run, z + .42, top, "ms_glass_line" if (f + i) % 3 == 1 else "ms_glass")
            k.band(run, z, z + .42, "ms_ceramic_edge", thick=.20)
            for q in (.44, 2.55, top - z - .05):
                k.bar(np.c_[run, np.full(len(run), z + q)], .09, .08, "ms_bronze", bev=.015)
            for p, ang, _ in walk(run, 1.55):
                k.box((*p, (z + top) / 2 + .2), (.05, .15, top - z - .4), "ms_bronze", ang, .012)
            site.wall(zone, run, z, top, thick=.16)
        C.portal(k, *d, z, turn, top=top - z)
        site.wall(zone, [d - t / np.linalg.norm(t) * 1.25, d + t / np.linalg.norm(t) * 1.25], z + 2.5, top)
        poly = np.vstack([out, arc(.412, b0, b1, 14)[::-1]])
        room(k, f, side, i, poly, b0, b1, z, top, main, lab)
        name, why = TEACH[f]
        if main or lab:
            site.door("door.lalkuthi." + ("class_xi" if main else "laboratory"), *d, z, turn)
        else:
            site.shut(*d, z, turn, f"{name.format(n=f'{f}{num:02d}')} is locked. {why}")
        for p, ang, _ in walk(arc(.885, b0, b1, 8), 7.5):
            k.tube([(*p, z), (*p, z + FH - .5)], .15, "ms_ceramic_edge", 14, scale=[1.1, .9])
            site.post(zone, *p, .17, z, z + 3.2)
        k.bar(np.c_[arc(.86, b0, b1, 24), np.full(24, top + .0)], .14, .05, "ms_warm_soft")
        for e, what in ((-.155, "bench"), (.155, "planter" if (i + f) % 2 else "bench")):   # somewhere to sit in the shade before the glass, leaves between
            q, h = P(.800, mid + e), P(.800, mid + e + .01) - P(.800, mid + e - .01)
            a = math.atan2(h[1], h[0])
            if np.linalg.norm(line - q, axis=1).min() < 3.5:      # the deck is narrow here: the way stays free
                continue
            if what == "bench":
                place(S.once("bench", S.bench), T(*q, z, a, (.62, .8, 1)))
                site.block(zone, (*q, z + .24), (2.7, .5, .48), a)
                if f < 3 and (i + f) % 2 == 0:
                    site.seat(*q, z, a - math.pi / 2)
            else:
                place(S.once("planter", C.planter), T(*q, z, a, (.8, .8, 1)))
                site.block(zone, (*q, z + .25), (2.4, .74, .5), a)
                for j in range(3):
                    place(C.plant(("fern", "gold", "shrub2", "flower")[(i + f + j) % 4]), T(q[0] + (j - 1) * .7 * math.cos(a), q[1] + (j - 1) * .7 * math.sin(a), z + .45, j + f, .7))
    site.lamp(CX, 145.9, top - .2, 1800, 3000, 9, "always")
    site.lamp(CX, CY + B * .62, top - .2, 1500, 3000, 9, "always")
    for s in (-1, 1):       # the lobby: a pot of leaves close to the core's wall, so that the way round the lifts to the decks is free; the floor's number in light
        place(S.once("planter", C.planter), T(CX + s * 4.05, 146.95, z, .10 * s, (.36, .74, 1)))
        place(C.plant(("fern", "shrub2", "gold")[f % 3]), T(CX + s * 4.05, 146.95, z + .45, f, .62))
        site.block(zone, (CX + s * 4.05, 146.98, z + .25), (1.1, .62, .5), .10 * s)
        tally(k, CX + s * 2.6, 147.0 - .05, z + 1.95, f)


def tally(k, x, y, z, n):
    """A floor's number as petals of light in a bronze ring: n of eight burn."""
    a = np.linspace(0, TAU, 33)[:-1]
    k.tube(np.c_[x + np.cos(a) * .32, np.full(32, y - .08), z + np.sin(a) * .32], .018, "ms_bronze", 8, True)
    for i in range(8):
        b = NORTH - TAU * i / 8
        k.ball((x + math.cos(b) * .21, y - .09, z + math.sin(b) * .21), .045, "ms_core" if i < n else "ms_bronze", 10)


def radial(k, zone, b, z, top, mat):
    p0, p1 = P(.408, b), P(.775, b)
    c, d = (p0 + p1) / 2, p1 - p0
    ang = math.atan2(d[1], d[0])
    k.box((*c, (z + top) / 2), (np.linalg.norm(d), .20, top - z), "ms_wall", ang, .02)
    if mat != "ms_wall":
        for q in (-.12, .12):
            for p, a, s in walk(offset([p0, p1], q, False), .30):
                k.box((*p, (z + top) / 2), (.22, .05 + .05 * math.sin(s * 30) ** 2, top - z - .04), "ms_bamboo_v", a, .014)
    site.wall(zone, [p0, p1], z, top, thick=.30)


def chords(poly, n, dist):
    """Cuts a room's outline with the line n.p = dist: the two outer crossings."""
    m = np.array([-n[1], n[0]])
    hit = []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        u, v = a @ n - dist, b @ n - dist
        if (u > 0) != (v > 0):
            hit.append((a + (b - a) * u / (u - v)) @ m)
    return (min(hit), max(hit)) if len(hit) > 1 else None


def room(k, f, side, i, poly, b0, b1, z, top, main, lab):
    """One room. The class looks at the wall away from the lifts, where the light board stands."""
    wall = b1 if side == 1 else b0
    p0, p1 = P(.43, wall), P(.75, wall)
    along = (p1 - p0) / np.linalg.norm(p1 - p0)
    n = np.array([-along[1], along[0]])
    c = (p0 + p1) / 2
    if (poly.mean(0) - c) @ n < 0:
        n = -n
    face = math.atan2(-n[1], -n[0]) - math.pi / 2         # the turn of a thing whose front is +Y towards the wall
    at = lambda u, v, h=0.0: (*(c + along * u + n * v), z + h)
    half = np.linalg.norm(p1 - p0) / 2
    free = [p for p in poly]
    if not lab:
        place(S.once(f"light_board_{(i + f) % 4}", lambda: C.light_board(kind=(i + f) % 4)), T(*at(-.2, .62), face, (min(1.0, (half * 2 - 1.4) / 5.2), 1, 1)))
    # the ceiling: laths in one slow wave
    lo, hi = min(q @ n for q in poly), max(q @ n for q in poly)
    m = np.array([-n[1], n[0]])
    step = .22 if main or lab else .62
    for j in range(int((hi - lo) / step)):
        v = lo + (j + .5) * step
        hit = chords(offset(poly, -.16), n, v)
        if hit is None or hit[1] - hit[0] < .8:
            continue
        u = np.linspace(*hit, 26 if main or lab else 12)
        h = top - .16 + .10 * np.sin(u * .62 + v * .5) + .05 * np.sin(v * .8)
        k.bar(np.c_[np.outer(np.full(len(u), v), n) + np.outer(u, m), h], .05 if step < .3 else .14, .20, "ms_bamboo_pale" if j % 7 else "ms_timber", bev=.008)
        if j % (11 if step < .3 else 4) == 2:
            k.bar(np.c_[np.outer(np.full(len(u), v + step / 2), n) + np.outer(u, m), h - .02], .06, .04, "ms_day")
    if lab:
        return laboratory(k, poly, at, face, z, top, half)
    # desks in easy rows, all with a clear way to the door
    d = P(.77, (b0 + b1) / 2)
    rows = 0
    for v in np.arange(2.95 if not main else 4.9, hi - lo, 1.55):
        for u in np.arange(-half + 1.0, half - .6, 1.55):
            p = np.array(at(u + (.3 if rows % 2 else 0), v)[:2])
            if not inside_poly(poly, p, 1.0) or np.linalg.norm(p - d) < 2.6 or (main and np.linalg.norm(p - np.array(at(.2, 2.9)[:2])) < 2.2):
                continue
            turn = face + .10 * math.sin(u * 2 + v)
            place(S.once("desk", R.desk), T(*p, z, turn))
            place(S.once("leaf_book", R.leaf_book), T(*p, z, turn + math.pi))
            q = p + np.array([math.sin(turn), -math.cos(turn)]) * .58
            place(S.once("chair", R.chair), T(*q, z, turn + .2 * math.sin(v * 7 + u)))
            site.block(f"tower_{f}", (*p, z + .37), (.86, .56, .74), turn)
            if main or (f == 1 and (len(site.sit) % 2 == 0) and side == 1 and i < 3):
                site.seat(*q, z, turn + math.pi / 2)
        rows += 1
    if main:
        lesson(k, poly, at, face, z, top, half)
    site.look(*at(0, 5.2)[:2], z + 1.7, (half + 1.0, 5.6, 1.9), face, (8.6, 11.0, .3)) if main else None


PAPERS = ("leaf", "sun", "bridge", "waves", "moon", "fish")


def pupils_work(kind):
    """A sheet a pupil made, in a thin frame: cut paper on card, front -Y, middle at the origin."""
    k = Kit(60 + kind)
    w, h = (.62, .84) if kind % 2 else (.92, .66)
    k.box((0, 0, 0), (w, .03, h), "ms_bamboo_pale", bev=.008)
    k.box((0, -.016, 0), (w - .06, .008, h - .06), "ms_line", bev=.001)
    def up(q, d, m):
        q = np.array(q, float)
        if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0:    # every sheet of paper faces the room
            q = q[::-1]
        k.add(np.c_[np.array(q)[:, 0], np.full(len(q), -.021 - d * .002), np.array(q)[:, 1]], [list(range(len(q)))], m)
    a = np.linspace(0, TAU, 33)[:-1]
    disc = lambda x, z, r, d, m: up(np.c_[x + np.cos(a) * r, z + np.sin(a) * r], d, m)
    if kind == 0:
        for i in range(7):
            b = -1.2 + i * .4
            q = S.rot(S.petal(0, .26, .09, 8), b + math.pi / 2) + (0, -.16)
            up(q, i, ("ms_hedge", "ms_cloth_teal")[i % 2])
    elif kind == 1:
        disc(0, .02, .17, 0, "ms_ochre")
        for i in range(12):
            up(S.rot(S.petal(.18, .26, .05, 6), TAU * i / 12) + (0, .02), 1, "ms_cloth_rust")
        disc(0, .02, .09, 2, "ms_terracotta")
    elif kind == 2:
        u = np.linspace(0, math.pi, 21)
        up(np.r_[np.c_[-np.cos(u) * .36, np.sin(u) * .20 - .10], np.c_[np.cos(u) * .32, np.sin(u) * .15 - .10]][::-1], 0, "ms_cloth_rust")
        up([(-.40, -.14), (.40, -.14), (.40, -.10), (-.40, -.10)], 1, "ms_timber")
        disc(.24, .18, .06, 1, "ms_ochre")
    elif kind == 3:
        u = np.linspace(-.25, .25, 25)
        for i in range(5):
            y = .28 - i * .13
            up(np.r_[np.c_[u, y + .03 * np.sin(u * 22 + i)], np.c_[u[::-1], y - .06 + .03 * np.sin(u[::-1] * 22 + i)]][::-1], 0, ("ms_cloth_teal", "ms_court")[i % 2])
    elif kind == 4:
        up([(-.42, -.29), (.42, -.29), (.42, .29), (-.42, .29)], 0, "ms_solar")
        disc(-.12, .05, .15, 1, "ms_line")
        disc(-.06, .08, .13, 2, "ms_solar")
        for x, z in ((.2, .15), (.3, -.05), (.1, -.15), (.24, .0)):
            disc(x, z, .012, 1, "ms_ochre")
    else:
        for x, z, m in ((-.04, .18, "ms_cloth_rust"), (.05, -.05, "ms_ochre"), (-.05, -.24, "ms_cloth_teal")):
            up(S.petal(-.16, .12, .07, 12) + (x, z), 0, m)
            up([(x + .09, z), (x + .18, z + .07), (x + .18, z - .07)][::-1], 1, m)
    return k


def hang_work(at, face, half, free, first=0):
    """The wall tells whose room it is: two rows of sheets on a slim rail on both sides of the board."""
    n = first
    for u in np.arange(-half + .75, half - .5, 1.06):
        if not free(u):
            continue
        for h in (1.28, 2.16):
            place(S.once(f"pupil_{n % 6}", lambda: pupils_work(n % 6)), T(*at(u, .13, h), face))
            n += 1


def globe():
    """A globe of light lines in a bronze ring, on a foot of bamboo."""
    k = Kit(70)
    k.lathe([(.001, 0), (.26, 0), (.25, .03), (.05, .07), (.035, .55), (.001, .55)], "ms_bamboo", sides=32)
    a = np.linspace(0, TAU, 49)[:-1]
    k.tube(np.c_[np.cos(a) * .36, np.zeros(48), .92 + np.sin(a) * .36], .014, "ms_bronze", 8, True)
    k.ball((0, 0, .92), .30, "ms_solar", 24)
    for t in np.linspace(0, math.pi, 7)[:-1]:
        k.tube(np.c_[np.cos(a) * .303 * math.cos(t), np.cos(a) * .303 * math.sin(t), .92 + np.sin(a) * .303], .003, "ms_teal", 5, True)
    for h in (-.15, 0, .15):
        r = math.sqrt(.303 ** 2 - h * h)
        k.tube(np.c_[np.cos(a) * r, np.sin(a) * r, np.full(48, .92 + h)], .003, "ms_teal", 5, True)
    return k


def lesson(k, poly, at, face, z, top, half):
    """The main classroom of Class XI: the lesson turns over a dish in the floor, shelves of real books stand along the core."""
    dish = Kit(4)
    dish.lathe([(1.05, 0), (1.05, .05), (.95, .09), (.55, .10), (.50, .06), (.001, .06)], "ms_bronze", sides=64)
    dish.lathe([(.93, .092), (.88, .097)], "ms_teal", sides=64)
    dish.lathe([(.46, .065), (.001, .068)], "ms_core", sides=48)
    place(dish.mesh("SM_campus_lesson_dish"), T(*at(.2, 2.9)))
    b = Kit(5)
    R.truss(b, 2.7, .85, .55, (0, 0, 0), thin=.011)
    site.mover(b.mesh("SM_campus_lesson_bridge"), *at(.2, 2.9, 1.75), "spin", face, .70, speed=7, lift=.05)
    hang_work(at, face, half, lambda u: abs(u + .2) > 2.75)
    place(S.once("globe", globe), T(*at(half - 1.0, .75), face))
    site.block("tower_1", (*at(half - 1.0, .75)[:2], z + .6), (.6, .6, 1.2), face)
    for i in range(5):                                    # the long low shelf along the inner wall
        v = 2.6 + i * 2.1
        p = np.array(at(-half + .25, v)[:2])
        # the core's wall bends away, so every case stands on it by itself
        b_ = angle(p)
        q = P(.445, b_)
        t = P(.445, b_ + .01) - q
        if not inside_poly(poly, P(.50, b_), .6):
            continue
        place(S.once("book_bay", book_bay), T(*q, z, math.atan2(t[1], t[0]) + math.pi))
        site.block("tower_1", (*q, z + .5), (2.0, .6, 1.0), math.atan2(t[1], t[0]))
    site.lamp(*at(-.5, 3.0, 2.9), 2600, 3500, 9, "always", shadow=True)
    site.lamp(*at(.5, 7.0, 2.9), 2200, 3500, 9, "always")
    site.stand.append(site.at(*at(-1.6, 1.6), face - math.pi / 2) + ["teacher"])


def book_bay():
    """A case 2 m wide: closed below, two boards of books and a pot above. Front -Y."""
    k, r = Kit(6), random.Random(4)
    k.box((0, .02, .42), (2.0, .38, .84), "ms_timber", bev=.02)
    k.box((0, 0, .87), (2.06, .44, .045), "ms_bamboo", bev=.01)
    for i in range(3):
        k.box((-.66 + i * .66, -.178, .44), (.60, .02, .70), "ms_bamboo", bev=.008)
        k.tube([(-.50 + i * .66, -.20, .50), (-.50 + i * .66, -.20, .66)], .008, "ms_bronze", 6)
    for z in (1.42, 1.98):
        k.box((0, .06, z), (1.96, .28, .035), "ms_bamboo", bev=.008)
        x = -.9
        while x < .62:
            t, h = r.uniform(.022, .05), r.uniform(.20, .30)
            k.box((x + t / 2, .05, z + .018 + h / 2), (t * .92, .19, h), r.choice(("ms_cloth_rust", "ms_cloth_teal", "ms_ochre", "ms_line", "ms_terracotta", "ms_timber")), bev=.004)
            x += t + (.12 if r.random() < .05 else 0)
        k.lathe([(.07, .018), (.10, .15), (.095, .16), (.001, .14)], "ms_terracotta", (.80, .05, z), 20)
    k.bar([(-.95, -.08, 1.40), (.95, -.08, 1.40)], .025, .012, "ms_warm_soft", bev=.003)
    return k


LAB_BOARD, LAB_PUPILS = 1, False


def laboratory(k, poly, at, face, z, top, half):
    """The rune and science laboratory: benches for four, a safe ring for the demonstration, cupboards under lock."""
    for v in (2.9, 5.4, 7.9):
        for u in (-half + 2.2, half - 2.4):
            p = np.array(at(u, v)[:2])
            if not inside_poly(poly, p, 1.3):
                continue
            place(S.once("lab_bench", C.lab_bench), T(*p, z, face))
            site.block("tower_1", (*p, z + .5), (2.6, 1.0, 1.0), face)
            for d in (-.7, .1, .9):
                for s in (-1,):
                    q = p + np.array([math.cos(face), math.sin(face)]) * d + np.array([math.sin(face), -math.cos(face)]) * .85
                    place(S.once("stool", C.stool), T(*q, z))
                    if LAB_PUPILS and round(d * 10 + v * 10 + u) % 3:
                        q = q + np.array([math.cos(face), math.sin(face)]) * .34
                        site.stand.append(site.at(*q, z, face + math.pi / 2) + ["pupil:talk" if d > 0 else "pupil:stand"])
    if LAB_PUPILS:
        site.stand.append(site.at(*at(1.6, 1.3), face - math.pi / 2) + ["teacher"])
    hang_work(at, face, half, lambda u: u > -half + 4.5, 3)
    me = Kit(8)                                            # the demonstration: a caged flame inside three rings of light
    me.lathe([(1.0, 0), (1.0, .12), (.9, .20), (.3, .24), (.26, .8), (.34, .86), (.001, .86)], "ms_bronze", sides=56)
    me.lathe([(.94, .17), (.90, .205)], "ms_teal", sides=56)
    me.lathe([(.86, .21), (.86, 2.5)], "ms_field", sides=56)
    me.lathe([(.90, 2.5), (.92, 2.56), (.84, 2.56)], "ms_bronze", sides=56)
    place(me.mesh("SM_campus_lab_ring"), T(*at(0, 1.55)))
    site.block("tower_1", (*at(0, 1.55)[:2], z + .7), (1.7, 1.7, 1.4), face + .4)
    for i, (rr, sp, ti) in enumerate(((.52, 40, (18, 0)), (.40, -55, (-24, 20)), (.28, 80, (30, -35)))):
        q = Kit(i)
        a = np.linspace(0, TAU, 49)[:-1]
        q.bar(np.c_[np.cos(a) * rr, np.sin(a) * rr, np.zeros(48)], .025, .05, "ms_core" if i == 1 else "ms_teal", closed=True, bev=.006)
        for j in range(8):
            b = TAU * j / 8
            q.ball((math.cos(b) * rr, math.sin(b) * rr, 0), .026, "ms_warm", 8)
        site.mover(q.mesh(f"SM_campus_lab_orbit_{i}"), *at(0, 1.55, 1.55), "spin", 0, 1.0, speed=sp, tilt=ti)
    place(S.once("light_board_1", lambda: C.light_board(kind=LAB_BOARD)), T(*at(-half + 2.6, .55), face, (.62, 1, 1)))
    site.lamp(*at(0, 2.2, 2.9), 2600, 4200, 9, "always", shadow=True)
    site.lamp(*at(0, 6.4, 2.9), 2200, 4200, 9, "always")
    site.look(*at(0, 5.2)[:2], z + 1.7, (half + 1.0, 5.6, 1.9), face, (8.6, 11.0, .3))


def ground_floor(k):
    """The open hall under the tower: branching columns, seats, water, news, and the city seen on all sides."""
    z = Z0
    for i in range(22):
        b = TAU * (i + .5) / 22
        if near(b, SOUTH) < .26:
            continue
        p = P(.86, b)
        for d in (-.055, .055):
            q = P(.90, b + d)
            k.tube(bezier([(*p, z), (*p, z + 1.7), (*q, z + FH - .5)], 11), .20, "ms_bronze", 14, scale=np.linspace(1.25, .75, 11))
        k.lathe([(.42, 0), (.42, .05), (.26, .14)], "ms_marble", (*p, z), 28)
        site.post("tower_0", *p, .30, z, z + 3.4)
    for i in range(12):
        b = TAU * (i + .5) / 12
        q = P(.70, b)
        k.lathe([(.05, 3.45), (.05, 2.95), (.02, 2.95)], "ms_bronze", (*q, z), 10)
        k.ball((*q, z + 2.75), .22, "ms_warm_soft")
        if i % 2 == 0:
            site.lamp(*q, z + 2.5, 1500, 2900, 10, "always")
    for r, m, w in ((.55, "ms_bronze", .05), (.72, "ms_paving_dark", .6), (.96, "ms_bronze", .05)):
        k.bar(np.c_[arc(r, 0, TAU, N + 1)[:-1], np.full(N, z + .003)], w, .012, m, closed=True, bev=.002)
    S.alpona(k, (CX, 138.0), ((1.2, 10, .5, 1.5, "ms_terracotta"), (3.0, 20, .55, 1.6, "ms_paving_dark")), z + .004)
    for b in (-.95, -.35, .35, 1.0, math.pi + .95, math.pi + .35, math.pi - .35, math.pi - 1.0):
        q = P(.63, b)
        place(S.once("sofa_ring", C.sofa_ring), T(*q, z, b * 2))
        C.tree("small", 2.9, (*q, z + .45), int(b * 10))
        for j in range(5):
            place(C.plant(("fern", "gold")[j % 2]), T(q[0] + .55 * math.cos(j * 1.25), q[1] + .55 * math.sin(j * 1.25), z + .42, j, .42))
        site.wall("tower_0", [(q[0] + 1.85 * math.cos(t), q[1] + 1.85 * math.sin(t)) for t in np.linspace(0, TAU, 25)[:-1]], z, z + .5, True, .9)
        for t in (1.2, 2.3, 3.4, 4.6):
            a = b * 2 + t
            site.seat(q[0] + 1.72 * math.cos(a), q[1] + 1.72 * math.sin(a), z, a)
    for s, y in ((-1, 147.0), (1, 147.0)):
        place(S.once("notice_board", C.notice_board), T(CX + s * 8.4, 144.6, z, s * .25))
        site.block("tower_0", (CX + s * 8.4, 144.7, z + 1.2), (2.4, .3, 2.4), s * .25)
        place(S.once("tap_trough", C.tap_trough), T(CX + s * 12.6, 151.5, z, -s * 1.0))
        site.block("tower_0", (CX + s * 12.6, 151.5, z + .8), (3.2, .8, 1.6), -s * 1.0)
    # the foot of the light column in the middle of the stair
    c = Kit(2)
    c.lathe([(1.55, 0), (1.6, .45), (1.45, .52), (1.42, .40), (.001, .40)], "ms_marble", sides=48)
    c.lathe([(1.41, .42), (.001, .43)], "ms_soil", sides=40)
    for h0, h1 in ((.4, FLOORS * FH + 2.2),):
        c.tube([(0, 0, h0), (0, 0, h1)], .09, "ms_core", 12)
        c.lathe([(.34, h0), (.34, h1)], "ms_glass_dense", sides=28)
        for q in np.arange(1.2, h1, 1.35):
            c.lathe([(.345, q - .04), (.39, q), (.345, q + .04)], "ms_bronze", sides=28)
        for s in range(3):
            t = np.linspace(0, 1, 240)
            a = TAU * (s / 3 + t * 9)
            c.tube(np.c_[np.cos(a) * .46, np.sin(a) * .46, h0 + t * (h1 - h0)], .016, "ms_bronze" if s else "ms_teal", 6)
    place(c.mesh("SM_campus_light_column"), T(CX, CY, z))
    for j in range(9):
        place(C.plant(("fern", "gold", "shrub2")[j % 3]), T(CX + 1.0 * math.cos(j * .7), CY + 1.0 * math.sin(j * .7), z + .38, j, .5))
    site.post("tower_0", CX, CY, 1.55, z, z + 2.2)


def roof(k, z, zone):
    """The garden on the roof: a glass lantern over the stair, beds, and the city under two bamboo leaves."""
    line = arc(.40, 0, TAU, N + 1)[:-1]
    cuts = [(*P(.40, b), 1.5) for b in (SOUTH, NORTH)]
    for run in C.runs(line, cuts):
        k.band(run, z, z + 3.3, "ms_glass")
        k.band(run, z, z + .3, "ms_ceramic_edge", thick=.2)
        k.bar(np.c_[run, np.full(len(run), z + 2.55)], .08, .10, "ms_bronze")
        for p, ang, _ in walk(run, 1.5):
            k.box((*p, z + 1.65), (.06, .16, 3.3), "ms_bronze", ang, .012)
        site.wall(zone, run, z, z + 3.3)
    U = np.linspace(0, TAU, 65)
    Q = [[(CX + math.cos(b) * r * (A * .40 + 1.6), CY + math.sin(b) * r * (B * .40 + 1.6), z + 3.35 + 1.5 * (1 - r ** 2.2) + .22 * math.sin(8 * b) * r) for b in U] for r in np.linspace(.03, 1, 12)]
    k.shell(Q, .22, "ms_ceramic", "ms_bamboo_pale", "ms_ceramic_edge")
    r = random.Random(8)
    for side in (-1, 1):
        for b in (.15, .55, .95, -.35, -.75):
            q = P(.66, math.pi / 2 - side * (math.pi / 2 - b))
            place(S.once("planter", C.planter), T(*q, z, b + .8 * side, (1.25, 1.6, 1)))
            site.block(zone, (*q, z + .25), (3.7, 1.4, .5), b + .8 * side)
            for j in range(5):
                place(C.plant(r.choice(("shrub", "flower", "fern", "gold"))), T(q[0] + (j - 2) * .6 * math.cos(b + .8 * side), q[1] + (j - 2) * .6 * math.sin(b + .8 * side), z + .45, j, r.uniform(.6, .9)))
            a = P(.80, math.pi / 2 - side * (math.pi / 2 - b) + .1)
            ang = math.atan2(a[1] - CY, a[0] - CX)
            place(S.once("bench", S.bench), T(*a, z, ang - math.pi / 2))
            site.block(zone, (*a, z + .24), (4.3, .6, .48), ang - math.pi / 2)
            site.seat(a[0], a[1], z, ang)


def lifts():
    """Two shafts of light guides in the cleft; the discs themselves are actors (PerfectWorldCampusDevices.cpp)."""
    k = Kit(6)
    top = Z0 + FLOORS * FH
    for dx in LIFTS:
        x = CX + dx
        for q in range(5):
            b = NORTH + TAU * (q + .5) / 5
            k.tube([(x + 1.84 * math.cos(b), LIFT_Y + 1.84 * math.sin(b), Z0), (x + 1.84 * math.cos(b), LIFT_Y + 1.84 * math.sin(b), top + 3.2)], .035, "ms_teal", 6)
            k.lathe([(.11, 0), (.11, .10), (.05, .14)], "ms_bronze", (x + 1.84 * math.cos(b), LIFT_Y + 1.84 * math.sin(b), Z0), 14)
        a = np.linspace(0, TAU, 49)[:-1]
        for z in [Z0 + f * FH - .3 for f in range(1, FLOORS + 1)] + [top + 3.2]:
            k.tube(np.c_[x + np.cos(a) * 1.86, LIFT_Y + np.sin(a) * 1.86, np.full(48, z)], .04, "ms_bronze", 8, True)
        open_ = np.linspace(NORTH + .46, NORTH + TAU - .46, 40)
        line = np.c_[x + np.cos(open_) * 1.92, LIFT_Y + np.sin(open_) * 1.92]
        site.rail(k, "lift_foot", line, Z0, closed=False, high=1.9, guard=2.6)
        k.lathe([(1.78, .004), (1.70, .012), (1.66, .004)], "ms_teal", (x, LIFT_Y, Z0), 48)
        site.lifts.append(dict(at=site.at(x, LIFT_Y, Z0, NORTH), stops=[round((Z0 + f * FH) * 100, 1) for f in range(FLOORS + 1)], radius=170.0, gate=site.at(x, 145.02, Z0)[:2], wide=170.0, start=0 if dx < 0 else 3))
    k.put("SM_campus_lift_guides")
    S.once("lift_disc", S.disc_lift)
    site.movers_disc = S.MESH["lift_disc"]


# ------------------------------------------------------------------ the library
def library(bridge=True):
    x, y, GR, VR = 150.0, 202.0, 16.3, 7.25
    a = np.arange(N) / N * TAU
    ring = lambda r: np.c_[x + np.cos(a) * r, y + np.sin(a) * r]
    curve = C.round_curve(x, y, 6.40, 6.40, math.radians(-65), 1)
    st = Kit(4)
    spots = C.ribbon(site, st, "library_stair", curve, 0.0, 3, Z0, FH, 1.55)
    st.put("SM_campus_library_stair")
    for f in range(5):
        k, g = Kit(50 + f), Kit(60 + f)
        z, zone, top = Z0 + f * FH, f"library_{f}", Z0 + f * FH + 3.5
        r = 19.4 if f == 0 else 18.7 - .35 * f + (.7 if f % 2 else 0)
        if f == 0:
            k.plate(ring(r + .9), 0, .15, "ms_paving_dark", "ms_ceramic_edge", "ms_lime")
            k.plate(ring(r), 0, z, "ms_floor", "ms_ceramic_edge", "ms_lime")
            site.floor(zone, ring(r + .9), .15)
            site.floor(zone, ring(r), z)
            for r0, w in ((GR, .10), (8.6, .07), (5.0, .07)):
                k.bar(np.c_[ring(r0), np.full(N, z + .004)], w, .012, "ms_bronze", closed=True, bev=.002)
        elif f < 4:
            k.plate(ring(r), z - .5, z, "ms_floor", "ms_ceramic_edge", "ms_bamboo_pale", [(-.1, 0), (.02, .3), (-.1, .8), (-.7, 1)], ring(VR))
            k.bar(np.c_[ring(VR), np.full(N, z - .25)], .16, .56, "ms_ceramic_edge", closed=True, bev=.05)
            k.bar(np.c_[ring(VR - .1), np.full(N, z - .34)], .03, .04, "ms_teal", closed=True)
            k.bar(np.c_[ring(r + .03), np.full(N, z - .3)], .03, .05, "ms_teal" if f == 2 else "ms_bronze", closed=True)
            site.floor(zone, ring(r), z, ring(VR), .45)
            site.rail(k, zone, ring(VR + .14), z, [(*spots[f - 1][0], .80)])
            cuts = [(150, y - r + .6, 2.1)] if f == 2 and bridge else []
            site.rail(k, zone, ring(r - .4), z, cuts)
        else:
            k.plate(ring(r), z - .5, z, "ms_ceramic", "ms_ceramic_edge", "ms_bamboo", [(-.1, 0), (.02, .3), (-.1, .8), (-.7, 1)])
        if f < 4:
            cuts = [(x, y - GR, 1.25), (x, y + GR, 1.25)] if f == 0 else [(x, y - GR, 1.25)] if f == 2 and bridge else []
            for run in C.runs(ring(GR), cuts):
                whole = not cuts
                p = run[:-1] if whole else run
                g.band(p, z + .3, top, "ms_glass_line" if f % 2 else "ms_glass", closed=whole)
                k.band(p, z, z + .3, "ms_ceramic_edge", closed=whole, thick=.2)
                for q in (.32, 2.55, 3.44):
                    k.bar(np.c_[p, np.full(len(p), z + q)], .09, .09, "ms_bronze", closed=whole)
                for e, ang, _ in walk(p, 1.5, whole):
                    k.box((*e, z + 1.9), (.06, .16, 3.2), "ms_bronze", ang, .012)
                site.wall(zone, p, z, top, whole)
            for cx, cy, _ in cuts:
                C.portal(k, cx, cy, z, 0, top=3.5)
                site.wall(zone, [(cx - 1.3, cy), (cx + 1.3, cy)], z + 2.5, top)
            g.put(f"SM_campus_library_panes_{f}")
            for p, ang, s in walk(ring(r - .9 if f else GR + 1.7), 1.3, True):
                b = math.atan2(p[1] - y, p[0] - x)
                if f and (int(s * 88) + f * 5) % 9 < 6 and not (f == 2 and near(b, SOUTH) < .2):
                    place(S.once("fin", S.fin), T(*(p + (p - (x, y)) / np.linalg.norm(p - (x, y)) * .55), z, ang + .4))
            for rr in (9.6, 13.2):
                k.bar(np.c_[ring(rr), np.full(N, top - .02)], .14, .05, "ms_day", closed=True)
            stacks(k, f, z, zone, x, y, GR, VR)
        k.put(f"SM_campus_library_{f}")
    site.door("door.lalkuthi.library_south", x, y - GR, Z0, 0)
    site.door("door.lalkuthi.library_north", x, y + GR, Z0, 0)
    if bridge:
        site.door("door.lalkuthi.library_bridge", x, y - GR, Z0 + 2 * FH, 0)
    k = Kit(70)   # the roof: an upturned lotus leaf with daylight between its veins
    R_, A_ = np.linspace(.10, 1, 16), np.arange(97) / 96 * TAU
    lift = lambda r, b: 16.95 + 3.6 * (1 - r * r) + 1.5 * r ** 5 + .3 * math.sin(8 * b) * r
    k.shell([[(x + math.cos(b) * r * 21 * (1 + .05 * math.sin(8 * b) * r), y + math.sin(b) * r * 21 * (1 + .05 * math.sin(8 * b) * r), lift(r, b)) for b in A_] for r in R_], .32, "ms_ceramic", "ms_bamboo_pale", "ms_ceramic_edge")
    for b in np.arange(16) / 16 * TAU:
        k.bar([(x + math.cos(b) * r * 20, y + math.sin(b) * r * 20, lift(r, b) + .08) for r in np.linspace(.15, .98, 12)], .22, .16, "ms_bronze")
        q = bezier([(13.9, 0, Z0 + 12), (13.2, 0, 15), (11, 0, 18.3), (2.2, 0, 20.0)], 22)
        q[:, :2] = S.rot(q[:, :2], b + .19) + (x, y)
        k.sweep(q, [(-.12, -.20), (.12, -.20), (.12, .20), (-.12, .20)], "ms_bamboo", scale=np.linspace(1.1, .6, 22))
    k.lathe([(2.1, 20.35), (1.9, 21.4), (.01, 22.0)], "ms_glass_dense", (x, y, 0), 40)
    k.lathe([(2.0, 20.1), (2.2, 20.35), (2.05, 20.45)], "ms_gold", (x, y, 0), 48)
    k.put("SM_campus_library_roof")
    for f in range(4):
        for b in (.4, 2.5, 4.4):
            site.lamp(x + 11.2 * math.cos(b + f), y + 11.2 * math.sin(b + f), Z0 + f * FH + 3.1, 4600, 3100, 13, "always", shadow=f == 0 and b < 1)
    site.look(x, y, Z0 + 8, (12.4, 12.4, 8.4), math.pi / 4, (8.3, 11.0, .3))
    for i, (px, py, z, r) in enumerate(((-1.9, 1.8, 7.4, 1.9), (2.0, -1.2, 11.6, 1.9))):
        site.mover(S.once("float_deck", lambda: R.float_deck(1.9)), x + px, y + py, z, "bob", i * 2.0, 1.0, speed=2.0, lift=.18, phase=i * 2.1)
    for i in range(7):
        site.mover(S.once("carrier", R.carrier), x, y, 3.2 + i * 1.75, "circle", 0, 1.25, radius=4.3 + (i % 2) * .5, speed=.9 + .2 * (i % 3), lift=.12, phase=i * .9)


def stacks(k, f, z, zone, x, y, GR, VR):
    shelf, r = S.once("shelf", R.shelf), random.Random(f)
    for i in range(36):       # books along the glass, with windows left free
        b = TAU * (i + .5) / 36
        if i % 4 == 3 or near(b, SOUTH) < .22 or (f == 0 and near(b, NORTH) < .22):
            continue
        place(shelf, T(x + math.cos(b) * (GR - .55), y + math.sin(b) * (GR - .55), z, b - math.pi / 2, (.98, 1, .95)))
        site.block(zone, (x + math.cos(b) * (GR - .5), y + math.sin(b) * (GR - .5), z + 1.2), (2.4, .5, 2.4), b - math.pi / 2)
    for i in range(9):        # reading tables between books and hall
        b = TAU * (i + .5) / 9 + (0 if f % 2 == 0 else .35)
        if near(b, SOUTH) < .30 or (f == 0 and near(b, NORTH) < .30):
            continue
        t = np.linspace(b - .15, b + .15, 12)
        r0 = 11.0
        k.bar(np.c_[x + np.cos(t) * r0, y + np.sin(t) * r0, np.full(12, z + .73)], 1.0, .05, "ms_bamboo", bev=.02)
        k.bar(np.c_[x + np.cos(t) * r0, y + np.sin(t) * r0, np.full(12, z + .69)], .9, .03, "ms_timber", bev=.01)
        for q in (t[2], t[9]):
            k.lathe([(.18, 0), (.08, .08), (.06, .69)], "ms_bronze", (x + math.cos(q) * r0, y + math.sin(q) * r0, z), 18)
        for q in (t[3], t[8]):
            k.lathe([(.05, .76), (.015, .80), (.015, 1.05)], "ms_bronze", (x + math.cos(q) * r0, y + math.sin(q) * r0, z), 10)
            k.lathe([(.13, 1.02), (.09, 1.14), (.001, 1.16)], "ms_warm_soft", (x + math.cos(q) * r0, y + math.sin(q) * r0, z), 18)
            for d, rr in ((.06, .22), (-.05, -.25)):
                k.box((x + math.cos(q + d) * (r0 + rr), y + math.sin(q + d) * (r0 + rr), z + .775), (.24, .32, .03), r.choice(("ms_cloth_rust", "ms_cloth_teal", "ms_ochre")), q + d, .006)
                k.box((x + math.cos(q + d) * (r0 + rr), y + math.sin(q + d) * (r0 + rr), z + .797), (.22, .30, .016), "ms_line", q + d, .004)
        site.block(zone, (x + math.cos(b) * r0, y + math.sin(b) * r0, z + .38), (1.1, 3.4, .76), b)
        for q in (t[2], t[9]):
            for rr, turn in ((r0 + .95, math.pi / 2), (r0 - .95, -math.pi / 2)):
                p = (x + math.cos(q) * rr, y + math.sin(q) * rr)
                place(S.once("chair", R.chair), T(*p, z, q + turn))
                if (i + f + int(rr)) % 3 == 0:
                    site.seat(*p, z, q + turn + math.pi / 2)
    if f == 0:
        k.lathe([(2.6, 0), (2.7, .45), (2.45, .50), (2.4, .38), (.001, .38)], "ms_ceramic_edge", (x, y, z), 56)
        k.lathe([(2.38, .39), (.001, .41)], "ms_soil", (x, y, z), 40)
        C.tree("krishnachura", 6.4, (x, y, z + .38), 11)
        site.post(zone, x, y, 2.6, z, z + .48)
        for i in range(20):
            b, rr = i * 2.4, .9 + 1.2 * ((i * .37) % 1)
            place(C.plant(("fern", "gold", "flower")[i % 3]), T(x + math.cos(b) * rr, y + math.sin(b) * rr, z + .38, b, .5))
        desk = Kit(12)        # the loans desk by the door
        t = np.linspace(-.9, .9, 30)
        q = np.c_[np.sin(t) * 1.7, -np.cos(t) * 1.7 + .6]
        desk.band(q, 0, .98, "ms_timber", thick=.10)
        for p, ang, s in walk(offset(q, .07, False), .12):
            desk.box((*p, .5), (.09, .04 + .03 * math.sin(s * 25), .94), "ms_bamboo_v", ang, .01)
        desk.bar(np.c_[q, np.full(30, 1.0)], .55, .05, "ms_marble", bev=.015)
        desk.grid([[(u * .5, -.95 + v * .1, 1.08 + v * .4) for u in (-1, 1)] for v in (0, 1)], "ms_holo")
        place(desk.mesh("SM_campus_loans_desk"), T(x + 6.4, y - 12.3, z, .35))
        site.block(zone, (x + 6.4, y - 12.9, z + .5), (2.9, 1.0, 1.0), .35)
        site.stand.append(site.at(x + 6.6, y - 11.6, z, SOUTH + .35) + ["librarian"])
    for i in range(12):
        b = TAU * i / 12 + f
        if f and math.sin(b * 3 + f) > .2 and near(b, math.radians(-65) + f * 1.57) > .5:
            place(C.plant("vine"), T(x + math.cos(b) * (VR - .05), y + math.sin(b) * (VR - .05), z - .15, b + math.pi * 1.5, (.55, .7, .5)))


# ------------------------------------------------------------------ the big halls
def assembly():
    """A raised stage under a sail of bamboo, seats in two bows, the day's picture in light."""
    def inner(k):
        q = np.array([(-20.6, -9.5), (-14.6, -9.5), (-13.0, -5), (-12.5, 0), (-13.0, 5), (-14.6, 9.5), (-20.6, 9.5)])
        k.plate(q, .14, .94, "ms_floor", "ms_bamboo_v", "ms_timber", [(-.03, 0), (0, .04), (0, .96), (-.06, 1)])
        k.bar(np.c_[offset(q, .02), np.full(7, .80)], .03, .03, "ms_warm_soft", closed=True)
        for i in range(4):    # steps at the middle of the stage's bow
            k.box((-12.4 + .32 * (3 - i) + .16 - .32, 0, .14 + .1 * (i + 1)), (.34 + .32 * 0, 3.2, .2 * (i + 1)), "ms_bamboo", bev=.01)
        for v in np.linspace(-1, 1, 15):  # bamboo sails behind the stage
            P = [(-20.2 + .9 * abs(v) ** 2, v * 9.4 + .3 * math.sin(t * 5), .94 + t * 7.0) for t in np.linspace(0, 1, 12)]
            k.bar(P, .42, .10, "ms_bamboo" if int(v * 7) % 2 else "ms_bamboo_pale", bev=.02, up=(1, 0, 0))
        k.grid([[(-18.6, y, z) for y in np.linspace(-4.6, 4.6, 8)] for z in (1.9, 5.6)], "ms_holo_soft")
        k.tube([(-18.6, -4.6, 1.9), (-18.6, 4.6, 1.9), (-18.6, 4.6, 5.6), (-18.6, -4.6, 5.6)], .012, "ms_teal", 6, True)
        for i in range(8):    # the emblem in light: eight petals
            p = S.rot(S.petal(.35, 1.55, .36, 16), TAU * i / 8)
            k.tube(np.c_[np.full(len(p), -18.58), p[:, 0], p[:, 1] + 3.75], .016, "ms_core" if i % 2 else "ms_warm", 6, True)
        k.box((-15.0, 3.6, 1.52), (.55, .75, 1.15), "ms_bamboo_v", -.2, .05)
        k.box((-14.95, 3.6, 2.12), (.65, .85, .05), "ms_marble", -.2, .01)
        for s in (-1, 1):
            k.band([(-9.0, s * 1.35), (19, s * 1.35)], .142, .146, "ms_bronze", thick=.06)
        for i in range(7):    # hanging acoustic leaves
            x = -11 + i * 4.6
            for s in (-1, 1):
                P = [[(x + u * 1.7, s * (5.2 + v * 3.6), 6.9 + .7 * (1 - v * v) + .2 * u * u) for u in np.linspace(-1, 1, 7)] for v in np.linspace(-1, 1, 11)]
                k.shell(P, .05, "ms_ceramic", "ms_bamboo_pale", "ms_bronze")
    z = C.hall(site, "assembly_hall", 36, 75, 44, 30, 11, [(-1, 0, "door.lalkuthi.assembly_south", ""), (1, 0, "door.lalkuthi.assembly_north", "")], "lotus", inner=inner)
    zone, cx, cy = "hall_assembly_hall", 36, 75
    site.floor(zone, [(cx - 20.6, cy - 9.5), (cx - 14.6, cy - 9.5), (cx - 13, cy - 5), (cx - 12.5, cy), (cx - 13, cy + 5), (cx - 14.6, cy + 9.5), (cx - 20.6, cy + 9.5)], .94, thick=.8)
    for i in range(4):
        site.block(zone, (cx - 12.4 + .32 * (3 - i) - .16, cy, .14 + .1 * (i + 1)), (.34, 3.2, .2 * (i + 1)))
    site.block(zone, (cx - 15, cy + 3.6, 1.5), (.6, .8, 1.2), -.2)
    seat, n = S.once("hall_seat", C.hall_seat), 0
    for r in range(13):
        for j in range(-16, 17):
            if abs(j) < 1:
                continue
            y = (abs(j) * .62 + 1.25) * (1 if j > 0 else -1)
            x = -8.4 + r * 1.12 + .008 * y * y
            if abs(x) < 1.55:
                continue
            place(seat, T(cx + x, cy + y, z, math.pi / 2 + .035 * y))
            n += 1
            if r in (1, 2, 4) and (j * 7 + r) % 5 == 0:
                site.seat(cx + x, cy + y, z, math.pi + .035 * y)
    for r in range(13):
        x = -8.4 + r * 1.12
        for s in (-1, 1):
            if abs(x + .5) > 1.55 and abs(x) > 1.0:
                site.block(zone, (cx + x + .45, cy + s * 6.55, z + .45), (.34, 9.9, .9), -s * .10)
    for x in (-14, -5, 5, 14):
        site.lamp(cx + x, cy, 7.6, 5200, 3200, 15, "always", shadow=x == -14)
    site.look(cx, cy, 4.6, (20.6, 13.6, 4.6), 0, (8.6, 11.2, .3))
    site.stand.append(site.at(cx - 15.6, cy + 3.6, .94, 0) + ["teacher"])
    print("assembly seats", n)


def canteen(L=40.0, D=20.0):
    """The dining hall; L by D metres, serving line at the east end."""
    X = L / 2
    def inner(k):
        for s in (-1, 1):
            for i in range(int(L / 4) - 1):
                x = -X + 4 + i * 4
                q = bezier([(x, s * D * .38, 6.2), (x, s * D * .15, 5.2), (x + .5, 0, 5.6)], 12)
                k.bar(q, .10, .24, "ms_bamboo", bev=.02)
        k.box((X - 1.4, 0, 1.9), (.10, 9.4, 3.4), "ms_ceramic_edge", bev=.02)
        for i in range(3):    # the menu in light
            y = -3.1 + i * 3.1
            k.grid([[(X - 1.6, yy, z) for yy in np.linspace(y - 1.2, y + 1.2, 5)] for z in (1.9, 3.1)], "ms_holo_soft")
            k.tube([(X - 1.6, y - 1.2, 1.9), (X - 1.6, y + 1.2, 1.9), (X - 1.6, y + 1.2, 3.1), (X - 1.6, y - 1.2, 3.1)], .008, "ms_teal", 6, True)
            for j in range(5):
                k.tube([(X - 1.62, y - 1.0, 2.92 - j * .2), (X - 1.62, y - 1.0 + (1.5, 1.1, 1.7, .9, 1.3)[j], 2.92 - j * .2)], .012, "ms_core" if j else "ms_warm", 5)
    z = C.hall(site, "canteen", 36, 116, L, D, 8, [(-1, 0, "door.lalkuthi.canteen_south", ""), (1, 0, "door.lalkuthi.canteen_north", "")], "kantha", inner=inner)
    cx, cy, zone = 36, 116, "hall_canteen"
    place(S.once("counter", C.counter), T(cx + X - 4.8, cy, z, -math.pi / 2, (1.35, 1, 1)))
    site.block(zone, (cx + X - 4.8, cy, z + .7), (1.0, 12.3, 1.5))
    site.stand.append(site.at(cx + X - 3.7, cy - 2, z, math.pi) + ["cook"])
    site.stand.append(site.at(cx + X - 3.7, cy + 2.6, z, math.pi) + ["cook"])
    rows = 3 if D < 26 else 5
    for i in range(int((L - 4) / 4.3) - 1):
        for j in range(rows):
            x, y = -X + 3.6 + i * 4.3, (j - (rows - 1) / 2) * (5.2 if D < 24 else D * .22 if D < 26 else 5.1)
            if abs(x) < 2.0 and j != rows // 2 or x > X - 8 or abs(x) < 1.2:
                continue
            place(S.once("dining_table", C.dining_table), T(cx + x, cy + y, z, i + j))
            site.post(zone, cx + x, cy + y, .86, z, z + .78)
            for q in range(6):
                b = TAU * q / 6 + i
                place(S.once("stool", C.stool), T(cx + x + 1.12 * math.cos(b), cy + y + 1.12 * math.sin(b), z, b))
                if (i * 5 + j * 3 + q * 2) % 5 == 0:
                    site.seat(cx + x + 1.12 * math.cos(b), cy + y + 1.12 * math.sin(b), z, b + math.pi)
    for s in (-1, 1):
        place(S.once("tap_trough", C.tap_trough), T(cx - X + 1.7, cy + s * 4, z, math.pi / 2))
        site.block(zone, (cx - X + 1.6, cy + s * 4, z + .8), (.9, 3.2, 1.6))
        place(S.once("bin_pair", C.bin_pair), T(cx + 9.5, cy + s * (D / 2 - 1.6), z))
        site.block(zone, (cx + 9.5, cy + s * (D / 2 - 1.6), z + .4), (1.1, .5, .85))
    for x in (-L * .325, 0, L * .325):
        site.lamp(cx + x, cy, 5.0, 4200, 2900, 13, "always", shadow=x == 0)
    site.look(cx, cy, 3.6, (X - 1.2, D / 2 - 1.1, 3.6), 0, (8.6, 11.2, .3))


def sports():
    def inner(k):
        F = .146
        for x, y in ((14, 7.5),):
            for m in ([(-x, -y), (x, -y), (x, y), (-x, y)], [(0, -y), (.001, y)]):
                k.bar(np.c_[np.array(m), np.full(len(m), F)], .06, .008, "ms_line", closed=len(m) > 2, bev=.001)
            a = np.linspace(0, TAU, 49)[:-1]
            k.bar(np.c_[np.cos(a) * 1.8, np.sin(a) * 1.8, np.full(48, F)], .06, .008, "ms_teal", closed=True, bev=.001)
            for s in (-1, 1):
                k.flat([(s * x, -2.45), (s * (x - 5.8), -2.45), (s * (x - 5.8), 2.45), (s * x, 2.45)][::s], F - .001, "ms_court")
                b = np.linspace(-math.pi / 2, math.pi / 2, 25)
                k.bar(np.c_[s * (x - 5.8) - s * np.cos(b) * 1.8, np.sin(b) * 1.8, np.full(25, F)], .06, .008, "ms_line", bev=.001)
                c = np.linspace(-1.18, 1.18, 31)
                k.bar(np.c_[s * (x - 1.57) - s * np.cos(c) * 6.75, np.sin(c) * 6.75, np.full(31, F)], .06, .008, "ms_line", bev=.001)
        for x in (-21.5, 21.5):
            for y in (-9.6, 9.6):
                k.bar(np.c_[np.array([(x - 3.05, y - 6.7), (x + 3.05, y - 6.7), (x + 3.05, y + 6.7), (x - 3.05, y + 6.7)]), np.full(4, F)], .04, .008, "ms_teal", closed=True, bev=.001)
    z = C.hall(site, "sports_hall", 266, 79, 56, 38, 12, [(-1, -14, "door.lalkuthi.sports_south_west", ""), (-1, 14, None, "This door of the sports hall opens for matches."), (1, -14, "door.lalkuthi.sports_north_west", ""),
                                                            (1, 14, None, "This door of the sports hall opens for matches.")], "kantha", inner=inner)
    cx, cy, zone = 266, 79, "hall_sports_hall"
    for s in (-1, 1):
        place(S.once("hoop", C.hoop), T(cx + s * 12.9, cy, z, -s * math.pi / 2))
        site.post(zone, cx + s * 13.9, cy, .2, z, z + 3)
        for y in (-9.6, 9.6):
            place(S.once("court_net", C.court_net), T(cx + s * 21.5, cy + y, z))
            site.block(zone, (cx + s * 21.5, cy + y, z + .8), (6.1, .12, 1.6))
    wall = S.once("climbing_wall", C.climbing_wall)
    place(wall, T(cx, cy + 17.2, z))
    site.block(zone, (cx, cy + 17.2, 2.6), (9.2, .9, 5.0))
    site.block(zone, (cx, cy + 15.9, z + .12), (9.0, 2.4, .24))
    for x in (-7.5, -2.5, 2.5, 7.5):
        place(S.once("bench", S.bench), T(cx + x, cy - 15.6, z, math.pi))
        site.block(zone, (cx + x, cy - 15.6, z + .24), (4.3, .6, .48))
        site.seat(cx + x - .8, cy - 15.6, z, NORTH)
    for x in (-18, 0, 18):
        for y in (-8, 8):
            site.lamp(cx + x, cy + y, 8.5, 6500, 4300, 17, "always", shadow=x == 0 and y < 0)
    site.look(cx, cy, 5.2, (26.9, 17.9, 5.2), 0, (8.8, 11.4, .3))


def arena():
    """The practice hall, 54 by 34 m in every school: tiles that rise into ground, shields, a ring to watch from, a beast of light."""
    cx, cy, W, D = 35, 157, 54.0, 34.0
    zone = "hall_arena"
    h = lambda x, y: max(0.0, 2.2 * math.exp(-((x + 9) ** 2 + (y - 4) ** 2) / 24) + 1.6 * math.exp(-((x - 13) ** 2 + (y + 4) ** 2) / 14) + 1.2 * math.exp(-((x - 5) ** 2 + (y - 8) ** 2) / 10) - .22) * (0 if math.hypot(x - 1.5, y + 1.0) < 6.4 else 1)
    lift = []

    def inner(k):
        zs = site.zone(zone)
        k.plate([(-20.4, -12.7), (20.4, -12.7), (20.4, 12.7), (-20.4, 12.7)], .10, .150, "ms_dark", "ms_bronze", "ms_dark")
        for i in range(-13, 14):
            for j in range(-7, 8):
                x, y = i * 1.5, (j + .5 * (i % 2)) * 1.732
                if abs(y) > 11.9:
                    continue
                z = round(h(x, y) / .25) * .25
                lit = z > 0 and (i * 7 + j * 3) % 4 == 0
                hx = np.array([(x + .985 * math.cos(b), y + .985 * math.sin(b)) for b in np.radians(np.arange(0, 360, 60))])
                top = ("ms_stone_tile", "ms_stone_warm", "ms_stone_tile", "ms_stone_deep")[(i * 5 + j * 3 + (i * j) % 3) % 4]
                if z == 0 and math.hypot(x - 1.5, y + 1.0) < 5.4 and (i + 2 * j) % 3 == 0:
                    lift.append((x, y, top))
                    continue
                k.plate(hx, .12, .19 + z, top, "ms_ceramic_edge" if lit else "ms_stone_side", "ms_timber", [(-.05, 0), (0, .04), (0, 1)])
                zs.plate(hx * 1.0 + (cx, cy), 0, .19 + z, "ms_dark", "ms_dark", "ms_dark", [(.0, 0), (0, 1)])
                if z > 0:
                    q = offset(hx, -.09, True)
                    k.bar([(*p, .19 + z + .004) for p in q], .025, .012, "ms_teal" if lit else "ms_bronze", closed=True, bev=.003)
                if z > .3:
                    k.bar(np.c_[offset(hx, .012, True), np.full(6, z + .05)], .03, .05, "ms_bronze", closed=True, bev=.008)
        e = np.array([(-20.6, -12.9), (20.6, -12.9), (20.6, 12.9), (-20.6, 12.9)])
        k.bar(np.c_[e, np.full(4, .17)], .18, .05, "ms_teal", closed=True)
        for s in (-1, 1):       # shield walls on low emitters
            for x, y, t, w in ((-4.4, -7.6, .1, 3.0), (11.6, 7.2, .5, 2.8)):
                b = np.linspace(-.55, .55, 20)
                q = S.rot(np.c_[np.sin(b) * w * 1.1, np.cos(b) * w * 1.1 - w * 1.1], t) + (x * s, y * s)
                k.bar(np.c_[q, np.full(20, .30)], .22, .22, "ms_bronze", bev=.05)
                k.bar(np.c_[q, np.full(20, .425)], .07, .02, "ms_core", bev=.004)
                k.grid(np.stack([np.c_[q, np.full(20, z)] for z in (.42, 1.3, 2.3)]), "ms_shield")
                k.tube(np.c_[q, np.full(20, 2.3)], .014, "ms_teal", 6)
                site.wall(zone, q + (cx, cy), 0, 2.4, thick=.24)
        # the ring one watches from
        a = np.linspace(0, TAU, 161)[:-1]
        sq = lambda x, y, p: np.c_[np.sign(np.cos(a)) * np.abs(np.cos(a)) ** p * x, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** p * y]
        outer, edge = sq(W / 2 - 1.1, D / 2 - 1.1, .22), sq(W / 2 - 4.4, D / 2 - 3.3, .36)
        k.plate(outer, 4.25, 4.7, "ms_floor", "ms_bronze", "ms_bamboo_pale", [(0, 0), (0, 1)], edge)
        k.bar(np.c_[edge, np.full(160, 4.46)], .14, .56, "ms_ceramic_edge", closed=True, bev=.05)
        k.bar(np.c_[offset(edge, -.09), np.full(160, 4.32)], .03, .04, "ms_teal", closed=True)
        k.bar(np.c_[offset(edge, 1.0), np.full(160, 4.20)], .16, .05, "ms_day", closed=True)
        site.floor(zone, outer + (cx, cy), 4.7, edge + (cx, cy), .4)
        # two straight flights inside the ring
        cuts = []
        for s in (-1, 1):
            y0, x0, x1 = s * (D / 2 - 3.3 - .95), s * 17.6, s * 9.0
            for i in range(27):
                u = (i + .5) / 27
                k.box((x0 + (x1 - x0) * u, y0, .14 + 4.56 * (i + 1) / 27 - .035), (.36, 1.5, .07), "ms_bamboo", bev=.012)
            for q in (-.78, .78):
                line = np.array([(x0, y0 + q, .10), (x1, y0 + q, 4.64)])
                k.bar(line, .06, .40, "ms_bronze")
                if q * s < 0 or True:
                    r = np.linspace(line[0], line[1], 12)
                    k.grid(np.stack([r + (0, 0, .2), r + (0, 0, 1.15)]), "ms_glass_rail")
                    k.tube(r + (0, 0, 1.18), .026, "ms_bronze", 8)
                zs.grid(np.stack([[line[0] + (cx, cy, -.3), line[1] + (cx, cy, -.3)], [line[0] + (cx, cy, 2.3), line[1] + (cx, cy, 2.3)],
                                  [line[0] + (cx, cy + math.copysign(.1, q), 2.3), line[1] + (cx, cy + math.copysign(.1, q), 2.3)], [line[0] + (cx, cy + math.copysign(.1, q), -.3), line[1] + (cx, cy + math.copysign(.1, q), -.3)]]), "ms_dark", cv=True)
            c = [(x0 + cx, y0 + cy, .14), (x1 + cx, y0 + cy, 4.7)]
            zs.grid([[(p[0], p[1] + d, p[2] + e) for p in c] for d, e in ((-.85, 0), (.85, 0), (.85, -.3), (-.85, -.3))], "ms_dark", cv=True)
            land = [(x1, y0 - .95), (x1 - s * 1.9, y0 - .95), (x1 - s * 1.9, y0 + .95), (x1, y0 + .95)][::s]
            k.plate(land, 4.3, 4.7, "ms_floor", "ms_bronze", "ms_bamboo_pale", [(0, 0), (0, 1)])
            site.floor(zone, np.array(land) + (cx, cy), 4.7)
            for p in ([(x1 - s * 1.85, y0 - .95), (x1 - s * 1.85, y0 + .95)], [(x1, y0 - s * .9), (x1 - s * 1.85, y0 - s * .9)]):
                site_rail(k, zone, np.array(p), 4.7, cx, cy)
            cuts.append((x1 - s * .95, y0 + s * .95, .88))
            k.tube([(x1 - s * 1.5, y0, .14), (x1 - s * 1.5, y0, 4.3)], .12, "ms_bronze", 12)
            site.post(zone, x1 - s * 1.5 + cx, y0 + cy, .14, 0, 4.3)
        for run in C.runs(offset(edge, .16), cuts):
            site_rail(k, zone, run, 4.7, cx, cy)
        for p, ang, _ in walk(offset(edge, .6), 6.2, True):
            k.tube(bezier([(*(p * 1.03), .14), (*(p * 1.03), 2.4), (*p, 4.25)], 12), .20, "ms_bronze", 12, scale=np.linspace(1.15, .75, 12))
            site.post(zone, *(p * 1.03 + (cx, cy)), .22, 0, 4.3)
        for i in range(12):     # the roof: crossing bamboo leaves
            x = -W / 2 + 3 + i * (W - 6) / 11
            for s in (-1, 1):
                k.bar(bezier([(x, -s * (D / 2 - 1), 8.6), (x + 2.0, -s * D / 4, 11.2), (x + 2.4, s * D / 4, 11.2), (x + .8, s * (D / 2 - 1), 8.6)], 24), .24, .46, "ms_bamboo", bev=.05)
    doors = [(-1, -13.5, "door.lalkuthi.arena_south_west", ""), (-1, 13.5, "door.lalkuthi.arena_south_east", ""), (1, -13.5, None, "This door of the practice hall is for the medical team."),
             (1, 13.5, None, "This door of the practice hall is for the medical team.")]
    C.hall(site, "arena", cx, cy, W, D, 13, doors, "fins", inner=inner)
    for i, (x, y, top) in enumerate(lift):
        t = Kit(i)
        hx = np.array([(.985 * math.cos(b), .985 * math.sin(b)) for b in np.radians(np.arange(0, 360, 60))])
        t.plate(hx, -.5, 0, top, "ms_ceramic_edge", "ms_timber", [(-.05, 0), (0, .03), (0, 1)])
        q = offset(hx, -.09, True)
        t.bar([(*p, .004) for p in q], .025, .012, "ms_teal", closed=True, bev=.003)
        t.bar(np.c_[offset(hx, .012, True), np.full(6, -.14)], .03, .05, "ms_teal", closed=True, bev=.008)
        site.mover(S.once("arena_tile_" + top[9:], lambda: t), cx + x, cy + y, .33, "bob", 0, 1.0, speed=5.5, lift=.14, phase=math.hypot(x, y) * .55, solid=True)
    before = set(bpy.data.objects)
    R.beast((0, 0, 0), 0, 2.6)
    for ob in [o for o in bpy.data.objects if o not in before]:
        me = ob.data.copy()
        if ob.modifiers:
            bpy.context.view_layer.update()
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.transform(ob.matrix_world)
        me.name = ob.name.split(".")[0].replace("SM_magischool", "SM_campus")
        bpy.data.objects.remove(ob)
        site.mover(me, cx + 1.5, cy - 1.0, .42, "circle", 0, 1.0, radius=3.4, speed=1.15, lift=.03)
    for x in (-17, 0, 17):
        site.lamp(cx + x, cy, 9.0, 9500, 3800, 20, "always", shadow=x == 0)
    site.look(cx, cy, 5.6, (25.9, 15.9, 5.6), 0, (8.4, 11.0, .3))


def site_rail(k, zone, line, z, cx, cy):
    """A rail drawn in a hall's own metres; its solid stands in the campus."""
    k.band(line, z + .04, z + 1.08, "ms_glass_rail")
    k.tube(np.c_[line, np.full(len(line), z + 1.1)], .028, "ms_bronze", 8)
    site.wall(zone, np.asarray(line) + (cx, cy), z - .05, z + 2.4, thick=.10)


# ------------------------------------------------------------------ everything outside
def pool():
    """A raised swimming garden, so the basin needs no hole: water 1.05 m deep, broad steps in and out at both ends."""
    x0, x1, y0, y1, z = 222.5, 279.5, 222.5, 253.5, 1.10
    bx0, bx1, by0, by1 = 229.0, 273.0, 228.5, 247.5
    k = Kit(5)
    box = lambda a, b, c, d: np.array([(a, c), (b, c), (b, d), (a, d)], float)
    for a, b, c, d in ((x0, x1, y0, by0), (x0, x1, by1, y1), (x0, bx0, by0, by1), (bx1, x1, by0, by1)):
        k.flat(box(a, b, c, d), z, "ms_marble")
        site.floor("pool", box(a, b, c, d), z, thick=1.1)
    k.band(box(x0, x1, y0, y1), 0, z, "ms_lime", closed=True)
    k.bar(np.c_[box(x0, x1, y0, y1), np.full(4, z - .05)], .30, .14, "ms_ceramic_edge", closed=True)
    k.bar(np.c_[box(x0, x1, y0, y1), np.full(4, z - .30)], .32, .03, "ms_warm_soft", closed=True)
    inner = box(bx0, bx1, by0, by1)
    k.band(inner[::-1], .04, z, "ms_pool_tile", closed=True)
    k.flat(inner, .05, "ms_pool_tile")
    k.bar(np.c_[inner, np.full(4, z + .02)], .36, .07, "ms_ceramic_edge", closed=True)
    site.floor("pool", inner, .05, thick=.2)
    for s, x in ((1, bx0), (-1, bx1)):
        for i in range(4):
            k.box((x + s * (.25 + i * .42), (by0 + by1) / 2, (z - .22 * (i + 1)) / 2 + .02), (.5, by1 - by0, z - .22 * (i + 1)), "ms_pool_tile", bev=.02)
            site.block("pool", (x + s * (.25 + i * .42), (by0 + by1) / 2, (z - .22 * (i + 1)) / 2), (.5, by1 - by0, z - .22 * (i + 1)))
        for i in range(5):       # steps from the walk up to the terrace
            k.box((x0 - .2 - (4 - i) * .36 if s > 0 else x1 + .2 + (4 - i) * .36, 238, .11 * (i + 1)), (.40, 7, .22 * (i + 1)), "ms_paving", bev=.02)
            site.block("pool", (x0 - .2 - (4 - i) * .36 if s > 0 else x1 + .2 + (4 - i) * .36, 238, .11 * (i + 1)), (.40, 7, .22 * (i + 1)))
    for i in range(1, 7):        # lane lines on the floor and floating ropes
        y = by0 + (by1 - by0) * i / 7
        k.box(((bx0 + bx1) / 2, y - 1.35, .055), (36, .25, .012), "ms_dark", bev=.002)
        for x in np.arange(bx0 + 3, bx1 - 2.5, .42):
            k.lathe([(.001, -.06), (.055, -.05), (.055, .05), (.001, .06)], "ms_line" if int(x) % 3 else "ms_cloth_rust", (x, y, .93), 8)
    for i in range(7):
        y = by0 + (by1 - by0) * (i + .5) / 7
        k.box((bx0 - 1.0, y, z + .25), (.7, .62, .5), "ms_ceramic_edge", bev=.06)
        k.box((bx0 - .63, y, z + .35), (.02, .4, .12), "ms_teal", bev=.004)
        site.block("pool", (bx0 - 1.0, y, z + .25), (.7, .62, .5))
    k.put("SM_campus_pool")
    w = Kit(6)
    w.flat(inner, .94, "ms_pool")
    w.put("SM_campus_water_pool")
    for i in range(8):
        x = 233 + i * 5.1
        place(S.once("pool_lounger", C.pool_lounger), T(x, 251.3, z, math.pi))
        site.block("pool", (x, 251.3, z + .25), (.66, 2.0, .5))
    for i in range(12):
        for y, turn in ((224.3, 0), (252.9, math.pi)):
            if i % 2 == (y > 240):
                place(S.once("planter", C.planter), T(226 + i * 4.6, y if y < 240 else 252.7, z, turn, (1, .8, 1)))
                site.block("pool", (226 + i * 4.6, y if y < 240 else 252.7, z + .25), (3, .75, .5))
                for q in (-.9, 0, .9):
                    place(C.plant(("flower", "fern", "palm")[(i + int(q * 2)) % 3]), T(226 + i * 4.6 + q, y if y < 240 else 252.7, z + .45, i, .6))


def water_gardens(plan):
    """The lotus pool round the spire and the north pond: shallow, so a slip costs wet shoes only."""
    k = Kit(4)
    a = np.linspace(0, TAU, 97)[:-1]
    k.flat(np.c_[150 + np.cos(a) * 14.6, 92 + np.sin(a) * 14.6], .29, "ms_water_still")
    k.put("SM_campus_water_spire")
    site.floor("court", np.c_[150 + np.cos(a) * 14.6, 92 + np.sin(a) * 14.6], .11, thick=.1)
    site.wall("court", np.c_[150 + np.cos(a) * 14.9, 92 + np.sin(a) * 14.9], 0, .49, True, .8)
    site.post("court", 150, 92, 3.9, 0, 5)
    for i in range(4):
        b = math.pi / 2 * i + math.pi / 4
        for r in np.arange(4.6, 14.2, 1.5):
            site.post("court", 150 + math.cos(b) * r, 92 + math.sin(b) * r, .62, 0, .47)
            site.floor("court", [(150 + math.cos(b) * r + .6 * math.cos(t), 92 + math.sin(b) * r + .6 * math.sin(t)) for t in np.arange(8) / 8 * TAU], .47, thick=.3)
    pond = next(g for g in plan["ground"] if g["id"] == "pond")["line"]
    k = Kit(5)
    k.flat(pond, .26, "ms_water")
    k.put("SM_campus_water_pond")
    k = Kit(6)
    k.bar(np.c_[pond, np.full(len(pond), .22)], .7, .40, "ms_marble", closed=True, bev=.08)
    rng = random.Random(9)
    lo, hi = pond.min(0), pond.max(0)

    def spot(r):
        x, y = r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1])
        return x, y, S.inside(offset(pond, -1.2), x, y) and math.sin(x * .35) + math.cos(y * .4) > .2
    S.lotus_pads(k, spot, 260, .25, rng)
    k.put("SM_campus_pond_edge")
    site.wall("court", pond, 0, .42, True, .7)
    site.floor("court", pond, .06, thick=.05)


def grounds(plan):
    want = {"forecourt": ("forecourt", "assembly_ground", "pod_stop"), "sport": ("running_track", "football_ground", "cricket_ground", "courts", "hover_court"), "garden": ("garden", "kitchen_garden", "lawn")}
    all_ids = [g["id"] for g in plan["ground"]]
    sheet = Kit(1)
    b = plan["boundary"]
    for i in range(6):          # the lawn in pieces, for light that is measured near by
        for j in range(8):
            x0, x1, y0, y1 = b[:, 0].min() + i * 50, b[:, 0].min() + (i + 1) * 50, b[:, 1].min() + j * 47.5, b[:, 1].min() + (j + 1) * 47.5
            sheet.flat([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .0, "ms_turf")
    sheet.put("SM_campus_lawn")
    flat = S.Kit.flat
    for name, uses in want.items():
        sub = dict(plan, path=[], ground=[g for g in plan["ground"] if g["use"] in uses])
        S.Kit.flat = lambda self, line, z, mat: self if mat == "ms_turf" and z < 0 else flat(self, line, z, mat)
        before = set(bpy.data.objects)
        S.grounds(sub)
        for ob in set(bpy.data.objects) - before:
            ob.data.name = "SM_campus_ground_" + name
    S.Kit.flat = lambda self, line, z, mat: self if mat == "ms_turf" and z < 0 else flat(self, line, z, mat)
    before = set(bpy.data.objects)
    ways = []
    for p in plan["path"]:                                 # a small way begins under the floor it leaves, not in the grass beside it
        q = np.array(p["line"], float)
        if p["id"].startswith("link") and len(q) > 1:
            a, b = q[0] - q[1], q[-1] - q[-2]
            q = np.vstack([q[:1] + a / np.linalg.norm(a) * 1.5, q, q[-1:] + b / np.linalg.norm(b) * .6])
        ways.append(dict(p, line=q))
    S.grounds(dict(plan, ground=[], path=ways), skip=("court_ring",))
    for ob in set(bpy.data.objects) - before:
        ob.data.name = "SM_campus_ground_paths"
    S.Kit.flat = flat
    edge = np.array([(-60, -44), (360, -44), (360, 400), (-60, 400)], float)
    site.floor("ground", edge, .02, thick=1.0)
    for g in plan["ground"]:
        if g["use"] in ("forecourt", "assembly_ground", "pod_stop", "courts", "hover_court"):
            site.floor("ground", g["line"], .06, thick=.3)
    # a way out of the school is not built yet: the walk ends at soft walls beyond the footpath
    site.wall("ground", [(84, 1.2), (84, -12.6), (292, -12.6), (292, 1.2)], 0, 4)


def fence(plan):
    """The boundary: a low ceramic wall with lotus lattice, a hedge inside it. Open at the main gate and the pod gate."""
    b = plan["boundary"]
    open_ = [(150, 0, 34.0), (268, 0, 7.0)]
    low = S.once("fence_bay", fence_bay)
    for run in C.runs(b, open_):
        site.wall("fence", run, 0, 3.6, thick=.4)
        for p, ang, _ in walk(run, 3.1):
            place(low, T(*p, 0, ang))
            q = p + np.array([-math.sin(ang), math.cos(ang)]) * 1.0
            if 2 < q[0] < 298:
                place(C.plant("hedge"), T(*q, 0, ang, (1.5, 1.0, 1.25)))
    site.wall("fence", [(182, 1.0), (190, 1.0)], 0, 3)
    k = Kit(7)                   # pod gate: a bar of light between two ceramic fins
    for s in (-1, 1):
        k.lathe([(.5, 0), (.5, .3), (.3, .5), (.22, 2.2), (.12, 2.6), (.001, 2.65)], "ms_ceramic_edge", (268 + s * 6.4, .6, 0), 28)
        k.box((268 + s * 6.4, .36, 1.4), (.05, .05, 1.2), "ms_teal", bev=.01)
    for z in (.55, 1.0, 1.45):
        k.tube([(261.8, .6, z), (274.2, .6, z)], .02, "ms_teal", 6)
    k.grid([[(x, .6, z) for x in np.linspace(261.8, 274.2, 6)] for z in (.3, 1.6)], "ms_field")
    k.put("SM_campus_pod_gate")
    site.wall("fence", [(261, .6), (275, .6)], 0, 3.4)
    site.locked.append(dict(at=site.at(268, .9, 1.2, 0), message="The pod gate opens for pods only. Walk in through the main gate."))


def fence_bay():
    k = Kit()
    k.box((0, 0, .28), (3.1, .42, .56), "ms_ceramic_edge", bev=.05)
    k.bar([(-1.55, -.22, .40), (1.55, -.22, .40)], .02, .03, "ms_warm_soft", bev=.004)
    k.box((-1.55, 0, 1.25), (.16, .22, 2.5), "ms_bronze", bev=.03)
    c = (0, 1.45)
    for i in range(8):
        q = S.rot(S.petal(.22, .80, .22, 12), TAU * i / 8) + c
        k.bar([(x, 0, z) for x, z in q], .05, .09, "ms_terracotta", closed=True, up=(0, 1, 0))
    for s in (-1, 1):
        for i in range(3):
            x = s * (.95 + i * .17)
            k.bar([(x, 0, .56), (x + s * .05 * math.sin(i), 0, 1.4), (x, 0, 2.35)], .045, .09, "ms_terracotta", up=(0, 1, 0))
    k.bar([(-1.5, 0, 2.38), (1.5, 0, 2.38)], .10, .14, "ms_bronze")
    return k


def sport_gear(plan):
    z = .03
    for s in (-1, 1):
        place(S.once("goal", C.goal), T(94.5 + s * 50, 320.5, .07, -s * math.pi / 2))
        for y in (-3.66, 3.66):
            site.post("sport", 94.5 + s * 50, 320.5 + y, .08, 0, 2.5)
        site.wall("sport", [(94.5 + s * 51.9, 316.8), (94.5 + s * 51.9, 324.2)], 0, .6)
    place(S.once("cricket_net", C.cricket_net), T(196.5, 358, 0, -math.pi / 2, 1))
    for i in range(4):
        y = 358 - (i - 1.5) * 3.6
        site.wall("sport", [(196.5, y), (196.5 + 13.6, y)], 0, 3.6)
    site.wall("sport", [(196.5, 352.6), (196.5, 363.4)], 0, 3.6)
    k = Kit(12)                 # the courts' own colours and lines: two for basketball, two for volleyball and badminton
    flat = lambda a, b, c, d, h, m: k.flat([(a, c), (b, c), (b, d), (a, d)], h, m)
    rule = lambda q, closed=False: k.bar(np.c_[np.array(q, float), np.full(len(q), .0735)], .055, .008, "ms_line", closed=closed, bev=.001)
    for i in range(4):
        x, y = 14 + 72 * (i + .5) / 4, 241
        if i % 2 == 0:
            flat(x - 7.5, x + 7.5, y - 14, y + 14, .067, "ms_track")
            rule([(x - 7.5, y - 14), (x + 7.5, y - 14), (x + 7.5, y + 14), (x - 7.5, y + 14)], True)
            rule([(x - 7.5, y), (x + 7.5, y)])
            a = np.linspace(0, TAU, 49)[:-1]
            rule(np.c_[x + np.cos(a) * 1.8, y + np.sin(a) * 1.8], True)
            for s in (-1, 1):
                flat(x - 2.45, x + 2.45, *sorted((y + s * 14, y + s * 8.2)), .070, "ms_court")
                rule([(x - 2.45, y + s * 14), (x - 2.45, y + s * 8.2), (x + 2.45, y + s * 8.2), (x + 2.45, y + s * 14)])
                b = np.linspace(0, math.pi, 25)
                rule(np.c_[x + np.cos(b) * 1.8, y + s * (8.2 - np.sin(b) * 1.8)])
                c = np.linspace(-1.35, 1.35, 31)
                rule(np.c_[x + np.sin(c) * 6.75, y + s * (12.4 - np.cos(c) * 6.75)])
        else:
            flat(x - 5.6, x + 5.6, y - 9, y + 9, .067, "ms_ochre")
            for h in (-9, -3, 3, 9):
                rule([(x - 4.5, y + h), (x + 4.5, y + h)])
            for h in (-4.5, 4.5):
                rule([(x + h, y - 9), (x + h, y + 9)])
    k.put("SM_campus_ground_courts")
    for x, y in ((14, 222.6), (32, 222.6), (68, 222.6), (23, 259.4), (41, 259.4), (59, 259.4), (77, 259.4)):   # seats at the edge, in the shade of small trees
        t = 0 if y > 241 else math.pi
        place(S.once("bench", S.bench), T(x, y, .02, t))
        site.block("sport", (x, y, .25), (4.3, .7, .48), t)
        C.tree("neem", 6.0, (x + 4.0, y, 0), int(x))
    for i in range(4):          # courts: two for basketball, two with nets
        x = 14 + 72 * (i + .5) / 4
        if i % 2 == 0:
            for s in (-1, 1):
                place(S.once("hoop", C.hoop), T(x, 241 + s * 14.0, .06, math.pi if s < 0 else 0))
                site.post("sport", x, 241 + s * 14.95, .2, 0, 3)
        else:
            place(S.once("court_net", C.court_net), T(x, 241, .06, 0, (1.9, 1, .75)))
            site.block("sport", (x, 241, .6), (11.6, .12, 1.2))
    for x, y, turn in ((94, 268.5, 0), (110, 268.5, 0), (78, 268.5, 0), (62, 268.5, 0), (150, 268.5, 0), (166, 268.5, 0)):
        place(S.once("stand", stand_bay), T(x, y, 0, turn))
        for i in range(4):
            site.block("sport", (x, y - .45 + .0 - i * .85 + 1.3, .2 * (i + 1)), (14.8, .85, .4 * (i + 1)))
        site.seat(x - 3, y + .05, .80 - .44, NORTH)
        site.seat(x + 2, y + .9, .36, NORTH)
    for x, y in ((186, 262), (60, 262)):
        place(S.once("tap_trough", C.tap_trough), T(x, y, 0))
        site.block("sport", (x, y, .8), (3.2, .8, 1.6))


def stand_bay():
    """Four steps of bamboo to watch from, a leaf of shade above, 15 m long. The crowd looks to +Y."""
    k = Kit()
    for i in range(4):
        y = .85 - i * .85
        k.box((0, y, .2 * (i + 1)), (14.8, .85, .4 * (i + 1) - .02), "ms_ceramic_edge", bev=.03)
        k.box((0, y + .05, .4 * (i + 1) + .02), (14.6, .62, .05), "ms_bamboo", bev=.015)
    for x in (-6, -2, 2, 6):
        k.tube(bezier([(x, -2.3, 0), (x, -2.5, 2.4), (x, -1.2, 4.1)], 12), .11, "ms_bronze", 10)
    P = [[(u * 8, -3.0 + v * 5.4, 3.7 + .9 * v - .5 * v * v + .5 * abs(u) ** 2.4) for u in np.linspace(-1, 1, 25)] for v in np.linspace(0, 1, 9)]
    k.shell(P, .14, "ms_ceramic", "ms_bamboo", "ms_ceramic_edge")
    k.bar([(-7, -.6, 4.0), (7, -.6, 4.0)], .08, .04, "ms_warm_soft")
    return k


def outdoors(plan, plants):
    L.gate()
    L.gatehouse()
    site.block("gate", (117.5, 32.5, 3.6), (7.3, 9.3, 7.2))
    site.block("gate", (132.5, 32.5, 3.6), (7.3, 9.3, 7.2))
    site.block("gate", (121.35, 32.5, 1.3), (1, 9.6, 2.6))
    site.block("gate", (128.65, 32.5, 1.3), (1, 9.6, 2.6))
    site.locked.append(dict(at=site.at(121.95, 36.0, 1.2, NORTH), message="The old gatehouse, now the memory room. It opens when the archive is ready."))
    for s in (-1, 1):
        site.post("gate", 150 + s * 25, 2, 1.7, 0, 3)
        site.wall("gate", [(150 + s * 26.5, 1.2), (150 + s * 48.3, 1.2)], 0, 3.2, thick=.7)
    for x in (-6, -2, 2, 6):
        site.block("gate", (150 + x, 3, .6), (.24, .52, 1.2))
    L.court()
    for ob in list(bpy.data.objects):        # the lotus pool stands higher than in the pictures
        if ob.type == "MESH" and ob.data.name.startswith("SM_magischool_lalkuthi_court"):
            for v in ob.data.vertices:
                if math.hypot(v.co.x - 150, v.co.y - 92) < 14.45 and v.co.z < .5:
                    v.co.z += .22
        if ob.type == "MESH" and ob.data.name == "SM_magischool_spire":
            bpy.data.objects.remove(ob)
    S.MESH.pop("spire")
    place(S.spire(rings=False).mesh("SM_campus_spire"), T(150, 92, .05))
    for i, q in enumerate(np.linspace(5.2, 24.8, 6)):
        site.mover(S.gauge_ring(i).mesh(f"SM_campus_spire_ring_{i}"), 150, 92, .05 + q, "spin", 0, 1.0, speed=(7, -9, 8, -10, 9, -12)[i], lift=.16, phase=i * 1.1, tilt=((-7, 5, -4, 6, -5, 4)[i], 0))
    for i, b in enumerate(np.radians((14, 44, 136, 164, 197, 226, 326))):
        t = np.linspace(b - .17, b + .17, 14)
        o, n = np.c_[150 + 44.5 * np.cos(t), 89 + 37.5 * np.sin(t)], np.c_[150 + 37.5 * np.cos(t), 89 + 31 * np.sin(t)]
        site.floor("court", np.vstack([o, n[::-1]]), .48, thick=.5)
        for q in (3, 7, 10):
            if (i + q) % 3:
                p = offset(n, -.16, False)[q]
                site.seat(*p, .07, math.atan2(92 - p[1], 150 - p[0]))
    wings_open()
    for kind, x, y, lng, dep, hi, wal, msg in (("rune_workshop", 264, 121, 48, 18, 9, "fins", "The rune workshop opens with a teacher."), ("glasshouse", 261, 154, 42, 16, 9, "fins", "The glasshouse is warm and shut: the seedlings are asleep.")):
        C.hall(site, kind, x, y, lng, dep, hi, [(-1, 0, None, msg), (1, 0, None, msg)], wal, top="ms_glass_dense" if kind == "glasshouse" else "ms_ceramic", inner=(growing if kind == "glasshouse" else making))
    for name, x, y, ln, D, fl in (("hostel", 35, 197, 58, 13, 4), ("boarders", 264, 191, 52, 13, 3)):
        k, more = Kit(81), []
        line = np.c_[np.linspace(x - ln / 2, x + ln / 2, 40), y + 2.0 * np.sin(np.linspace(0, math.pi, 40))]
        S.decks(k, line, D, fl, [(0, 1)] * fl, setback=1.1, plants=more, inset=2.0)
        k.put("SM_campus_" + name)
        r = Kit(82)
        S.leaf_roof(r, ln - 4, D - 1, .35 + fl * 4 + 2.6)
        r.put("SM_campus_" + name + "_roof", (x, y, 0))
        for i, (p, g) in enumerate(more):
            place(C.plant(("shrub", "fern", "flower")[i % 3]), T(*p, i * 1.7, .85))
        site.wall("homes", offset(np.vstack([offset(line, D / 2, False), offset(line, -D / 2, False)[::-1]]), .3), 0, 5, True)
        site.locked.append(dict(at=site.at(x, y + (-D / 2 - .4 if y < 195 else -D / 2 + 1.6), 1.2, 0), message="The " + ("hostel" if name == "hostel" else "boarders' house") + " is a home: only its residents and their wardens go in."))
    for d in plan["device"]:
        if d["kind"] == "floating_bridge":
            z = Z0 + d["floor"] * 4
            a, b = np.array(d["a"], float), np.array(d["b"], float)
            if d["id"] == "bridge_3":
                a, b = np.array((150, 174.2)), np.array((150, 185.2))
            else:
                a, b = a + (a - b) / np.linalg.norm(a - b) * 2.6, np.array(toward(b, 3)) + (np.array((CX, CY)) - toward(b, 3)) * .03
            S.bridge(a, b, z - .04, 3.6, .30).put("SM_campus_" + d["id"])
            walk_way(d["id"], a, b, z, 3.6, .30)
    S.scatter(plan, keep=lambda t: not (128 < t["at"][0] < 172 and t["at"][1] < 62) and not (222 < t["at"][0] < 280 and 220 < t["at"][1] < 256))
    S.verges(plan, trees=46, share=.40)
    S.street(-60, 360)
    for g in plan["ground"]:
        if g["use"] == "running_track":
            S.veil_masts(g["line"], 18).put("SM_campus_veil_masts_field")
        elif g["use"] == "assembly_ground":
            S.veil_masts(g["line"] * .99 + np.array([150, 89]) * .01, 9, 9.0).put("SM_campus_veil_masts_court")
    veil(150, 89, 49, 44, 9.0, "court", False)
    veil(94.5, 320.5, 90, 48, 11.0, "field", True)
    for s in (-1, 1):
        k = Kit()
        line = np.array([(150 + s * (14 + 16 * u), 6.5 + 9 * v) for u, v in ((0, .1), (.5, 0), (1, .1), (1.04, .55), (.8, .9), (.35, 1), (-.02, .7))])
        line = line if s > 0 else line[::-1]
        k.plate(line, 0, .5, "ms_turf", "ms_ceramic_edge", "ms_lime")
        k.put("SM_campus_gate_bed_" + "we"[s > 0])
        site.floor("gate", line, .46, thick=.5)
        r = random.Random(3 + s)
        for j in range(46):
            x, y = 150 + s * r.uniform(14, 30), r.uniform(6.8, 15)
            if S.inside(offset(line, -.5), x, y):
                place(C.plant(r.choice(("shrub", "fern", "flower", "shrub2", "gold"))), T(x, y, .46, r.random() * 6, r.uniform(.7, 1.05)))
        for x, y in ((18, 11), (26, 10)):
            C.tree("krishnachura" if s > 0 or x == 26 else "radhachura", 8.2, (150 + s * x, y, .4), x)
    gate_floor()
    k = Kit()
    S.alpona(k, (150, 15.6), ((2.2, 8, .9, 2.6, "ms_terracotta"), (5.4, 16, 1.0, 3.0, "ms_paving_dark"), (9.0, 24, 1.1, 3.2, "ms_terracotta")))
    k.put("SM_campus_gate_alpona")
    for i in range(3):
        place(S.once("pod", S.pod), T(240 + i * 12, 27, .06, .1 * i))
        site.block("gate", (240 + i * 12, 27, 1.1), (5.2, 2.1, 2.2), .1 * i)
    for i in range(4):           # pods glide along the street on their light lines
        site.mover(S.MESH["pod"], 150, -17.2 - (i % 2) * 8.6, .25, "line", 0 if i % 2 else math.pi, 1.0, radius=170, speed=7.5 + i * .6, phase=i * .27)
    for i, (x, y, z, r) in enumerate(((150, 110, 15, 26), (150, 60, 11, 20), (60, 180, 13, 24), (230, 180, 14, 22), (100, 320, 12, 50))):
        site.mover(S.once("drone", S.drone), x, y, z, "circle", 0, 1.0, radius=r, speed=2.2, lift=.5, phase=i * 1.3)
    k = Kit()
    S.leaf_roof(k, 46, 9, 4.0, 1.2, 1.2, 1.5)
    for x in np.linspace(-18, 18, 5):
        for s in (-1, 1):
            k.tube(bezier([(x, 0, 0), (x, 0, 2.5), (x, s * 2.5, 4.4)], 10), .14, "ms_bronze", 8)
        site.post("gate", 258 + x, 34, .18, 0, 3)
    k.put("SM_campus_pod_stop", (258, 34, 0))
    for x in (-14, -5, 5, 14):
        place(S.once("bench", S.bench), T(258 + x, 35.2, .06, math.pi))
        site.block("gate", (258 + x, 35.2, .3), (4.3, .6, .48))
    lamps(plan)
    small_things()


def gate_floor():
    """The broad walk before the gate: bands of darker stone, a border of petals, and a warm stone apron from the forecourt to the court."""
    k = Kit(8)
    k.plate([(118, 1.9), (182, 1.9), (182, 4.3), (118, 4.3)], -.02, .0562, "ms_paving", "ms_ceramic_edge", "ms_lime")
    k.plate([(137, 27.6), (163, 27.6), (160.5, 50), (139.5, 50)], -.02, .019, "ms_paving_warm", "ms_ceramic_edge", "ms_lime", [(-.02, 0), (0, .3), (0, 1)])
    for s in (-1, 1):
        for i in range(4):                                # beds of leaves beside the avenue
            x, y = 150 + s * 6.4, 31 + i * 4.6
            k.plate(np.array([(x - .9, y - 1.7), (x + .9, y - 1.7), (x + .9, y + 1.7), (x - .9, y + 1.7)]), 0, .42, "ms_soil", "ms_ceramic_edge", "ms_lime", [(.06, 0), (0, .9), (-.10, 1)])
            site.block("gate", (x, y, .21), (1.9, 3.5, .42))
            for j in range(5):
                place(C.plant(("shrub", "gold", "flower", "fern", "shrub2")[(i + j) % 5]), T(x + .25 * (-1) ** j, y - 1.3 + j * .65, .38, i + j, .62))
    z = .0592
    for i in range(-8, 9):
        k.box((150 + i * 5.2, -5.3, z), (.34, 15.0, .006), "ms_paving_dark", bev=.001)
    for y, w in ((-11.6, .5), (-10.5, .14), (1.0, .34)):
        k.box((150, y, z + .001), (90, w, .006), "ms_paving_dark" if w > .2 else "ms_bronze", bev=.001)
    for i in range(-20, 21):
        q = S.petal(.0, 1.5, .48, 14)
        for turn in (math.pi / 2, -math.pi / 2):
            p = S.rot(q, turn) + (150 + i * 2.1 + (1.05 if turn < 0 else 0), -8.8 if turn > 0 else -7.0)
            k.flat(p, z + .004, "ms_terracotta" if turn > 0 else "ms_paving_warm")
    k.put("SM_campus_gate_floor")
    for s in (-1, 1):                                      # somewhere to wait for a friend
        for x in (15, 24, 33):
            place(S.once("bench", S.bench), T(150 + s * x, -2.6, .06, 0))
            site.block("gate", (150 + s * x, -2.6, .3), (4.3, .7, .48))
            site.seat(150 + s * (x + .7), -2.6, .06, SOUTH)
            place(S.once("planter", C.planter), T(150 + s * (x + 4.4), -2.6, .06, 0, (1.0, 1.5, 1)))
            site.block("gate", (150 + s * (x + 4.4), -2.6, .31), (3.0, 1.3, .5))
            for j in range(4):
                place(C.plant(("shrub2", "gold", "fern", "flower")[j]), T(150 + s * (x + 4.4) + (j - 1.5) * .65, -2.6, .50, j, .7))


def clear_gate():
    """No shrub grows out of the paving before the gate."""
    for ob in list(bpy.data.objects):
        if ob.type == "MESH" and ob.data.name.startswith(C.EXT) and "green" in ob.data.name:
            x, y, z = ob.matrix_world.translation
            if z < .2 and (116 < x < 184 and -14 < y < 5 or 136 < x < 164 and 27 < y < 51):
                bpy.data.objects.remove(ob)


def wings_open():
    """The two curved classroom wings: seen through, reached over the bridges, rooms still shut."""
    plants, before = [], set(bpy.data.objects)
    L.wings(plants)
    r = random.Random(4)
    for i, (p, g, big) in enumerate(plants):
        place(C.plant(r.choice(("shrub", "shrub2", "fern", "flower"))), T(*p, r.random() * TAU, r.uniform(.8, 1.2)))
        if i % 2 == 0:
            place(C.plant("vine" if r.random() < .8 else "vine_flower"), T(p[0] + math.sin(g) * .98, p[1] - math.cos(g) * .98, p[2], g, (1.0, 1.0, r.uniform(.5, 1.0))))
    for s in (-1, 1):
        a = np.radians(np.linspace(137, 224, 70)) if s < 0 else np.radians(np.linspace(43, -44, 70))
        line = np.c_[150 + 66 * np.cos(a), 92 + 66 * np.sin(a)]
        front = 1 if s < 0 else -1
        zone = "wing_" + "we"[s > 0]
        foot = np.vstack([offset(line, front * 5.6, False), offset(line, -front * 6.7, False)[::-1]])
        site.wall(zone, foot, 0, 4, True)
        for f, share in ((0, 1.0), (1, .86), (2, .72)):
            for u in np.linspace(.06, share - .05, 6 - f):
                j = int(u * 69)
                site.lamp(*(offset(line, front * (6.2 - 1.2 * f), False)[j]), .35 + f * 4 + 3.0, 3000, 2900, 11)
        q = np.stack([np.interp(np.linspace(0, .56, 40), np.linspace(0, 1, 70), line[:, i]) for i in (0, 1)], 1)
        z = .35 + 12
        edge = np.vstack([offset(q, front * (8 - 1.35 * 3 - .3), False), offset(q, -front * 7.8, False)[::-1]])
        site.floor(zone, edge if np.sum(edge[:, 0] * np.roll(edge[:, 1], -1) - np.roll(edge[:, 0], -1) * edge[:, 1]) > 0 else edge[::-1], z)
        end = np.array((104, 134) if s < 0 else (196, 134), float)
        for run in C.runs(edge, [(*end, 3.3)]):
            site.wall(zone, run, z, z + 2.4)
        glass = np.vstack([offset(q, front * (8 - 1.35 * 3 - 2.3), False)[2:-2], offset(q, -front * 6.7, False)[2:-2][::-1]])
        site.wall(zone, glass, z, z + 3.4, True)
        side = "west" if s < 0 else "east"
        mid = offset(line, front * 5.7, False)
        for i in (14, 35, 56):
            t = line[i + 1] - line[i - 1]
            site.locked.append(dict(at=site.at(*(offset(line, front * 6.1, False)[i]), 1.2, math.atan2(t[1], t[0])), message=f"The {side} wing: lessons are on behind this glass. Its rooms open in a later part of the game."))
        p = offset(q, front * 1.85, False)[3]
        t = q[4] - q[2]
        site.locked.append(dict(at=site.at(*p, z + 1.2, math.atan2(t[1], t[0])), message=f"The {side} wing's upper rooms are not open yet."))
        k = Kit(5)
        for f, share in enumerate((1.0, .86, .72, .56)):       # desks that are seen through the glass
            m = np.stack([np.interp(np.linspace(.03, share - .03, int(60 * share)), np.linspace(0, 1, 70), line[:, i]) for i in (0, 1)], 1)
            for j, (pp, ang, _) in enumerate(walk(offset(m, front * (-1.0 - .6 * f), False), 2.1)):
                if j % 4 < 3:
                    for d in (-1.6, .6):
                        e = pp + np.array([-math.sin(ang), math.cos(ang)]) * d
                        place(S.once("desk", R.desk), T(*e, .35 + f * 4, ang))
                        place(S.once("chair", R.chair), T(e[0] + math.sin(ang) * .6, e[1] - math.cos(ang) * .6, .35 + f * 4, ang))


def growing(k):
    """Beds of seedlings under rune light."""
    for y in (-4.6, 0, 4.6):
        for x in np.arange(-17, 18, 4.2):
            k.box((x, y, .52), (3.6, 1.3, .7), "ms_bamboo_v", bev=.03)
            k.box((x, y, .88), (3.4, 1.1, .06), "ms_soil", bev=.01)
            k.bar([(x - 1.7, y, 2.3), (x + 1.7, y, 2.3)], .10, .05, "ms_warm_soft")
            for i in range(3):
                place(C.plant(("fern", "gold", "flower")[(i + int(x)) % 3]), T(261 + x - 1.1 + i * 1.1, 154 + y, .9, i, .6))


def making(k):
    for y in (-4.8, 4.8):
        for x in np.arange(-19, 20, 4.8):
            if abs(x) < 2.5:
                continue
            place(S.once("lab_bench", C.lab_bench), T(264 + x, 121 + y, .14, 0))
    for x in (-12, 12):
        k.lathe([(1.2, .14), (1.2, .6), (.9, .7), (.001, .7)], "ms_bronze", (x, 0, 0), 40)
        k.lathe([(1.0, .71), (.9, .73)], "ms_warm", (x, 0, 0), 40)
        k.lathe([(.95, .72), (.95, 2.6)], "ms_field", (x, 0, 0), 40)


def veil(cx, cy, a, b, h, name, stadium):
    """The rain veil: one thin curved sheet from mast to mast. Its picture wakes with the rain (M_MS_Veil)."""
    k = Kit()
    U = np.linspace(0, TAU, 73)
    if stadium:
        ring = S.stadium(a * 2, b * 2, 36)
        ring = np.vstack([ring, ring[:1]])
    else:
        ring = np.c_[np.cos(U) * a, np.sin(U) * b]
    k.grid([[(cx + p[0] * r, cy + p[1] * r, h + 7.5 * (1 - r * r)) for p in ring] for r in np.linspace(.02, 1, 14)], "ms_veil", flip=True)
    k.put("SM_campus_veil_" + name)


def lamps(plan):
    me, light = S.once("lamp", S.lamp), 0
    for p in plan["path"]:
        if p["w"] < 3.0 or p["id"] == "court_ring" or p["kind"] == "road" or p["kind"] == "deck":
            continue
        for i, (q, ang, _) in enumerate(walk(p["line"], 15.0)):
            s = 1 if i % 2 else -1
            d = p["w"] / 2 + .7
            e = q + np.array([math.sin(ang), -math.cos(ang)]) * s * d
            if any(S.inside(w["line"], *e) for w in plan["wing"]) or math.hypot(e[0] - 150, e[1] - 92) < 46:
                continue
            turn = ang + (-math.pi / 2 if s > 0 else math.pi / 2) + math.pi
            place(me, T(*e, 0, turn))
            site.post("ground", *e, .10, 0, 3)
            site.lamp(e[0] - .9 * math.cos(turn), e[1] - .9 * math.sin(turn), 3.5, 2400, 2900, 11)
            light += 1
    for b in np.radians((30, 75, 105, 150, 210, 250, 290, 330)):
        e = (150 + 47 * math.cos(b), 89 + 42 * math.sin(b))
        place(me, T(*e, .05, b))
        site.post("ground", *e, .10, 0, 3)
        site.lamp(e[0] - .9 * math.cos(b), e[1] - .9 * math.sin(b), 3.5, 2600, 2900, 12)
    site.lamp(150, 92, 6.0, 9000, 8800, 26)
    site.lamp(150, 92, 17.0, 9000, 8800, 30)
    for s in (-1, 1):
        site.lamp(150 + s * 21, 7, 2.0, 4200, 2900, 14, cone=55, aim=(-s * .4, .3, 1))
        site.lamp(150 + s * 9, 8, 9.5, 3200, 3000, 14, cone=60)
    for b in np.radians((200, 235, 305, 340, 20, 60, 120, 160)):
        p = P(1.16, b)
        site.lamp(*p, .5, 3000, 2900, 16, cone=50, aim=(CX - p[0], CY - p[1], 26))
    print("path lamps", light)


def small_things():
    bike = C.external("SM_street_bicycle")
    r = random.Random(2)
    for x, y, turn in ((132, 15, math.pi / 2), (132, 21, math.pi / 2), (168, 15, -math.pi / 2), (168, 21, -math.pi / 2), (100, 104, .9), (200, 104, -.9)):
        place(S.once("cycle_rack", C.cycle_rack), T(x, y, .05, turn))
        for i in range(6):
            if r.random() < .72:
                o = -2.0 + i * .8 + .16
                place(bike, T(x + o * math.cos(turn), y + o * math.sin(turn), .06, turn + math.pi / 2 + (math.pi if r.random() < .5 else 0)))
        site.block("gate", (x, y, .5), (4.6, 1.5, 1.0), turn)
    for x, y, turn in ((139, 40, .5), (161, 40, -.5), (120, 64, .9), (180, 64, -.9), (72.6, 92, -math.pi / 2), (227.4, 96, math.pi / 2), (128, 216, 0), (172, 216, 0)):
        place(S.once("notice_board", C.notice_board), T(x, y, .05, turn))
        site.block("gate", (x, y, 1.2), (2.4, .35, 2.4), turn)
    for x, y, turn in ((67, 104, math.pi / 2), (67, 140, math.pi / 2), (233, 104, -math.pi / 2), (233, 140, -math.pi / 2), (134, 220, 0)):
        place(S.once("tap_trough", C.tap_trough), T(x, y, .02, turn))
        site.block("gate", (x, y, .8), (3.2, .8, 1.6), turn)
    for x, y, turn in ((74, 84, math.pi / 2), (74, 120, math.pi / 2), (74, 150, math.pi / 2), (226, 84, -math.pi / 2), (226, 150, -math.pi / 2), (226, 168, -math.pi / 2), (120, 211, 0), (180, 211, 0), (100, 211, 0), (205, 211, 0),
                       (20, 30, 0), (52, 30, 0), (36, 14, 0), (36, 44, math.pi)):
        place(S.once("bench", S.bench), T(x, y, .02, turn))
        site.block("gate", (x, y, .25), (4.3, .7, .48), turn)
        site.seat(x + .6 * math.cos(turn), y + .6 * math.sin(turn), .02, turn + NORTH)
        place(S.once("bin_pair", C.bin_pair), T(x + 2.9 * math.cos(turn), y + 2.9 * math.sin(turn), .02, turn))
        site.block("gate", (x + 2.9 * math.cos(turn), y + 2.9 * math.sin(turn), .4), (1.1, .5, .85), turn)
    place(S.once("bell_flag", C.bell_flag), T(150, 133.6, 0))
    site.post("gate", 150, 133.6, .55, 0, 3)


def trees_solid():
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.data.name.startswith(C.EXT) and ("_tree_" in ob.data.name or "renewtrees" in ob.data.name):
            x, y, z = ob.matrix_world.translation
            s = ob.matrix_world.to_scale().x
            rr = (.75 if "rain" in ob.data.name else .9 if "fig" in ob.data.name else .17 if "small" in ob.data.name or "debdaru" in ob.data.name else .26) * s
            site.post("trees", x, y, max(.10, rr), z - .1, z + 3)


def city():
    before = set(bpy.data.objects)
    L_TREE = S.tree
    far = C.external("SM_trees_rain_tree_l2"), C.external("SM_trees_krishnachura_l2"), C.external("SM_trees_banyan_l2")
    S.tree = lambda name, h, at, seed=0: place(far[seed % 3], T(at[0], at[1], 0, seed, h / 11))
    S.city((-62, -46, 362, 402), 900, trees=900)
    S.tree = L_TREE


def routes(plan):
    """Where people walk. Each way is a line on open ground or on a deck; the game measures its height."""
    w = lambda name, pts, body="pupil": site.walks.append(dict(name=name, body=body, at=[site.at(*p)[:2] for p in pts], z=round((pts[0][2] if len(pts[0]) > 2 else 0) * 100)))
    oval = lambda r1, r2, n=40, a0=0.0, a1=TAU: [(150 + r1 * math.cos(t), 91 + r2 * math.sin(t), 0) for t in np.linspace(a0, a1, n)]
    w("avenue_west", [(146.6, -6, 0), (146.6, 20, 0), (146.5, 44, 0), (137, 62, 0), (131, 76, 0)])
    w("avenue_east", [(153.4, -6, 0), (153.4, 20, 0), (153.5, 44, 0), (163, 62, 0), (169, 76, 0)])
    w("gate_in_a", [(128, -5, 0), (141, -4, 0), (148, 1, 0), (148.2, 24, 0), (148.2, 46, 0)])
    w("gate_in_b", [(172, -5, 0), (159, -4, 0), (152, 1, 0), (151.8, 24, 0), (151.8, 46, 0)])
    a = np.radians(np.linspace(-80, 260, 60))
    w("track_lap", [(94.5 + math.copysign(42, math.cos(b)) + 43 * math.cos(b), 320.5 + 43 * math.sin(b), 0) for b in a])
    w("footpath", [(112, -9.5, 0), (150, -9.9, 0), (188, -9.5, 0)])
    w("court_a", oval(22, 19))
    w("court_b", oval(33, 28))
    w("court_c", oval(27, 23.5, a0=math.pi, a1=3 * math.pi))
    w("tower_front", [(131, 120, 0), (136, 130, 0), (150, 128.4, 0), (164, 130, 0), (169, 120, 0)])
    w("tower_hall", [(*P(.78, t), Z0) for t in np.linspace(-.2, math.pi + .2, 30)])
    w("west_walk", [(70, 48, 0), (70, 120, 0), (70, 206, 0)])
    w("east_walk", [(230, 50, 0), (230, 120, 0), (230, 206, 0)])
    w("north_walk", [(76, 214, 0), (128, 213.2, 0), (172, 213.2, 0), (224, 214, 0)])
    w("middle_walk", [(74, 180, 0), (104, 180, 0), (122, 180, 0)])
    w("forecourt", [(120, 12, 0), (140, 24, 0), (160, 24, 0), (180, 12, 0)])
    w("track", [(94.5 + x, 320.5 + y, 0) for x, y in S.stadium(177 - 6, 93 - 6, 24)], "runner")
    for f in (1, 2):
        w(f"deck_{f}_east", [(*P(.835, t), Z0 + f * FH) for t in np.linspace(-1.02, .95, 26)])
        w(f"deck_{f}_west", [(*P(.835, t), Z0 + f * FH) for t in np.linspace(math.pi + 1.02, math.pi - .95, 26)])
    w("library", [(150 + 8.7 * math.cos(t), 202 + 8.7 * math.sin(t), Z0) for t in np.linspace(.2, TAU - .5, 30)])
    st = site.stand
    G = lambda x, y, yaw, who="pupil", z=0.0: st.append(site.at(x, y, z, math.radians(yaw)) + [who])
    G(141.6, 2.6, -60, "guard")
    G(158.4, 2.6, -120, "guard")
    for x, y, n in ((139, 74, 3), (168, 78, 3), (126, 98, 2), (176, 101, 3), (158, 126.0, 3), (134, 24, 2), (143.5, 9, 3), (158.5, 13, 3), (131, 6, 2), (168, 8, 2), (73.6, 101, 2), (205, 180, 2), (150, 215.6, 3), (104, 273, 3), (60, 306, 3), (100, 337, 3), (126, 331, 2), (231, 312, 2), (23, 236, 2), (59, 247, 3)):
        for i in range(n):
            b = TAU * i / n + x
            G(x + .62 * math.cos(b), y + .62 * math.sin(b), math.degrees(b) + 180)
    G(137.5, 84, 20, "teacher")
    G(162, 120, 200, "teacher")
    for i in range(3):
        b = TAU * i / 3
        p = P(.55, NORTH + .02)
        G(p[0] + .6 * math.cos(b), p[1] + .9 + .6 * math.sin(b), math.degrees(b) + 180, "pupil", Z0 + FH)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = args[args.index("--only") + 1].split(",") if "--only" in args else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.HOME[0] = None
    plan = S.read_plan(PLANS, "lalkuthi_government")
    if plan["boundary"] is None:
        raise SystemExit("the plan has no Lalkuthi")
    tower()
    library()
    assembly()
    canteen()
    sports()
    arena()
    outdoors(plan, [])
    grounds(plan)
    water_gardens(plan)
    pool()
    fence(plan)
    sport_gear(plan)
    clear_gate()
    trees_solid()
    city()
    routes(plan)
    site.disc = site.movers_disc
    for l in site.lifts:
        l["disc"] = ["SM_campus_lift_disc", "SM_campus_lift_disc_glass"]
    place(site.disc, T(0, 0, -500))          # exported with the rest, drawn only by the lifts
    site.write(FBX, OUT, only)


if __name__ == "__main__":
    main()
