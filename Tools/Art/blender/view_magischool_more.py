"""Rajhansa House and the rooms, for view_magischool.py."""
import math
import random

import bpy
import numpy as np

import kit_magischool as S
import kit_magischool_lib as L


def extra():
    L.field("ms_holo_soft", .8, .035)
    L.field("ms_beast", .75, .30)
    L.field("ms_beast_stripe", 2.4, .80)
    L.field("ms_shield", 1.3, .10, .55)
    L.cast("ms_teal_stone", (0.10, 0.25, 0.25), .35, None, .1, 0, wet=.6)
    L.light("ms_sky_soft", (.80, .90, 1.0), 4.5)
    L.cast("ms_stone_tile", (0.42, 0.38, 0.31), .42, None, .08, 0)
    L.cast("ms_stone_warm", (0.46, 0.27, 0.16), .45, None, .08, 0)
    L.cast("ms_stone_deep", (0.13, 0.17, 0.17), .35, None, .08, 0)
    L.cast("ms_stone_side", (0.24, 0.215, 0.18), .5, None, .08, 0)


def rajhansa(sky, dusk, view):
    import kit_magischool_rajhansa as K
    extra()
    plan = S.read_plan(view.PLANS, "rajhansa_house")
    L.cast("ms_paving", (0.40, 0.355, 0.29), .44, (1.2, .6), .10, 0, wet=1.0)
    K.build(plan)
    view.far_field(250, 280, (-10, -46, 510, 570))
    top, low = view.RAJHANSA
    bag = (92, 70, 44)
    S.crowd(view.walkers([(250, -10), (250, 56)], 12, 6, 3, .2), top, low, 3, bag)
    S.crowd([(*q[:2], .62, q[3], q[4]) for q in view.groups([(240, 216, 0), (262, 214, 0), (236, 232, 0), (267, 230, 0), (252, 250, 0), (229, 215, 0)], 4)], top, low, 7, bag)
    S.crowd([(*q[:2], .62, *q[3:]) for q in view.walkers([(250, 208), (238, 222), (240, 240), (250, 262)], 9, 3, 8, .4)], top, low, 8, bag)
    S.crowd(view.groups([(236, 199.5, 0), (262, 199, 0)], 6) + [(222, 199.6, .06, .1, "walk_a")], top, low, 21, bag)
    S.crowd([(240, -11, .06, 1.6, "walk_a"), (244.4, -9.5, .06, 1.5, "walk_c"), (255, -10, .06, 1.5, "walk_b"), (241, -9, .06, 1.7, "walk_a"), (258, -8.5, .06, 1.4, "talk")], top, low, 22, bag)
    L.place(S.once("pod", S.pod), L.T(266, -17.5, .3, math.pi))
    r = random.Random(4)
    for s in (-1, 1):
        for f in range(4):
            u = np.linspace(.05, .9, 14)
            for t in u:
                if r.random() < .45:
                    p = K.arc(t, K.END[f], s, -(float(K.half(t)) - 1.7))
                    S.crowd([(*p, K.Z0 + f * K.FH, r.random() * 6.3, r.choice(("stand", "talk", "walk_a")))], top, low, int(t * 100) + f, bag)
    for x, y, z in ((238, 120, 4.5), (262, 190, 6), (232, 224, 7), (268, 222, 9)):
        L.place(S.once("drone", S.drone), L.T(x, y, z, x))
    sky((2.5, 262), 1.0, "dusk", .5) if dusk else sky((40, 222), 1.0, "day", .52)
    return {"rajhansa_gate": dict(eye=(246, -37, 4.2), to=(250, 200, 34), lens=31, expose=.1),
            "rajhansa_court": dict(eye=(181, 203, 2.4), to=(268, 252, 11.5), lens=22, expose=.05),
            "rajhansa_bird": dict(eye=(216, 6, 114), to=(254, 218, -6), lens=27, expose=.1),
            "rajhansa_court_dusk": dict(eye=(211, 199.3, 2.5), to=(272, 251, 11.0), lens=23, expose=1.1),
            "rajhansa_lake_dusk": dict(eye=(181, 203, 2.2), to=(268, 252, 11.0), lens=22, expose=1.1)}


def room(what, sky, view):
    import kit_magischool_rooms as R
    extra()
    L.HAZE["strength"] = 0
    for m, q in (("ms_core", 1.6), ("ms_teal", .55), ("ms_teal_soft", .4)):  # near lines: seen, not a lamp
        L.light(m, (.16, .85, .78) if m != "ms_core" else (.35, .95, .88), q)
    top, low = view.LALKUTHI
    teacher = ((36, 88, 96), (232, 224, 205))
    if what == "classroom":
        L.light("ms_day", (1.0, .90, .76), 9.0)
        R.classroom()
        lawn = L.Kit()
        lawn.flat([(-90, -120), (110, -120), (110, -6), (-90, -6)], -8.0, "ms_turf")
        lawn.put("lawn")
        for i in range(26):
            S.tree(("neem", "krishnachura", "rain_tree")[i % 3], 13 + i % 4, (-22 + (i * 17) % 62, -22 - (i * 7) % 44, -8.0), i)
        seats = [(3.9, 1.5), (3.9, 3.1), (3.9, 4.9), (3.9, 6.6), (2.4, 2.2), (2.4, 4.0), (2.4, 5.8), (9.0, 1.4), (9.0, 7.0)]
        for i, (x, y) in enumerate(seats):
            a = math.atan2(4.3 - y, 7.1 - x)
            L.place(S.once("desk", R.desk), L.T(x, y, 0, a - math.pi / 2))
            L.place(S.once("leaf_book", R.leaf_book), L.T(x, y, 0, a - math.pi / 2))
            L.place(S.once("chair", R.chair), L.T(x - math.cos(a) * .62, y - math.sin(a) * .62, 0, a - math.pi / 2))
        who = []
        for i, b in enumerate((150, 178, 206, 118, 238, 92, 268)):
            b = math.radians(b)
            who.append((7.1 + math.cos(b) * (2.55 if i % 2 else 2.15), 4.3 + math.sin(b) * 2.3, 0, b + math.pi, ("stand", "point", "talk", "stand", "talk", "stand", "point")[i]))
        S.crowd(who, top, low, 5)
        L.place(S.person("salwar", "talk", *teacher), L.T(9.75, 3.55, 0, math.radians(172) + math.pi / 2))
        sky((38, 212), 2.6)
        return {"classroom": dict(eye=(.85, 6.95, 1.72), to=(8.2, 3.35, 1.72), lens=19, expose=1.15)}
    if what == "library":
        L.light("ms_day", (1.0, .84, .62), 7.0)
        R.library()
        r = random.Random(8)
        for i in range(14):
            b, rr = r.random() * 6.283, r.uniform(9.3, 11.5)
            S.crowd([(math.cos(b) * rr, math.sin(b) * rr, 4.0 * (i % 4), r.random() * 6.3, r.choice(("stand", "talk", "walk_a", "walk_c")))], top, low, i)
        S.crowd([(6.4, 3.6, 9.62, 2.4, "stand"), (-3.6, 4.0, 5.92, -1.2, "talk")], top, low, 77)
        g = L.Kit()
        g.flat([(-200, -200), (200, -200), (200, 200), (-200, 200)], -.5, "ms_turf")
        g.put("lawn")
        for i in range(30):
            b = i * .67
            S.tree(("neem", "krishnachura")[i % 2], 11, (math.cos(b) * (31 + i % 5 * 4), math.sin(b) * (31 + i % 5 * 4), -.5), i)
        sky((48, 215), 2.4)
        return {"library": dict(eye=(-8.9, -6.3, 5.75), to=(4.6, 5.2, 7.0), lens=18, expose=1.25)}
    if what == "arena":
        L.light("ms_day", (1.0, .88, .70), 9.0)
        R.arena()
        sport = ((236, 233, 224), (44, 62, 66))
        S.crowd([(-.9, -6.5, 0, 1.35, "point"), (.7, -6.8, 0, 1.45, "stand"), (-6.2, -6.9, 0, .8, "stand"), (6.4, -7.0, 0, 1.9, "point"), (9.4, -10.6, 0, 2.1, "talk"), (-2.0, -10.2, 0, 1.2, "walk_a")], *sport, 3, (60, 60, 60))
        L.place(S.person("office", "point", (44, 92, 98), (52, 54, 58)), L.T(2.9, -8.2, 0, 1.6 + math.pi / 2))
        r = random.Random(3)
        spots = []
        for x in np.arange(-21, 22, 1.05):
            if r.random() < .72:
                spots.append((x, 14.75 + r.uniform(0, .8), 4.6, -math.pi / 2 + r.uniform(-.4, .4), r.choice(("stand", "talk", "stand", "point"))))
        for y in np.arange(-10, 11, 1.2):
            for s in (-1, 1):
                if r.random() < .6:
                    spots.append((s * 23.6, y, 4.6, math.pi if s > 0 else 0, "stand"))
        S.crowd(spots, *sport, 9, (60, 60, 60))
        g = L.Kit()
        g.flat([(-200, -200), (200, -200), (200, 200), (-200, 200)], -.5, "ms_turf")
        g.put("lawn")
        for i in range(34):
            b = i * .59
            S.tree(("neem", "krishnachura")[i % 2], 12, (math.cos(b) * (42 + i % 4 * 4), math.sin(b) * (32 + i % 4 * 4), -.5), i)
        sky((38, 215), 2.4)
        return {"arena": dict(eye=(-9.2, -11.8, 2.5), to=(1.6, 2.2, 3.2), lens=20, expose=1.0)}
    raise SystemExit("no view " + what)
