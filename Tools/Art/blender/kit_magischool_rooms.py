"""Rooms of the 2042 schools: a classroom with the lesson in the air, the living library and the practice arena (54 by 34 m, the same
in every school)."""
import math
import random

import numpy as np

import kit_magischool as S
from kit_magischool_lib import TAU, Kit, T, bezier, offset, place, smooth, walk


def desk():
    """A single curved desk, 0.74 m high: bamboo top like a leaf, one ceramic foot, a thin work light in the edge."""
    k = Kit()
    a = np.linspace(0, TAU, 49)[:-1]
    r = 1 + .16 * np.cos(2 * a) + .07 * np.cos(3 * a)
    q = np.c_[.44 * r * np.cos(a), .30 * r * np.sin(a) - .10 * np.cos(a) ** 2]
    k.plate(q, .705, .74, "ms_bamboo", "ms_timber", "ms_timber", [(-.008, 0), (0, .3), (0, .7), (-.02, 1)])
    k.tube(np.c_[offset(q, .003), np.full(48, .712)], .005, "ms_teal", 6, True)
    k.sweep(bezier([(0, .05, .70), (0, .10, .40), (0, .02, .03)], 14), [(-.07, -.03), (.07, -.03), (.07, .03), (-.07, .03)], "ms_ceramic_edge", up=(0, 1, 0), scale=np.linspace(1.3, .9, 14))
    k.lathe([(.27, 0), (.27, .015), (.10, .035)], "ms_ceramic_edge", (0, .02, 0), 32)
    return k


def leaf_book():
    """What is on a desk: a paper notebook, a pen and a low tilted projection."""
    k = Kit()
    k.box((-.16, -.03, .748), (.20, .27, .012), "ms_cloth_rust", .15, .003)
    k.box((-.16, -.03, .756), (.185, .255, .006), "ms_line", .15, .002)
    k.tube([(-.02, -.12, .748), (.06, .03, .748)], .005, "ms_bronze", 6)
    P = [[(.17 + u * .17, .06 + v * .09, .80 + (v + 1) * .11) for u in (-1, 1)] for v in np.linspace(-1, 1, 5)]
    k.grid(P, "ms_holo")
    for i in range(4):
        z = .84 + i * .045
        k.tube([(.05, .06 + (z - .91) * .8, z), (.05 + (.22, .14, .19, .10)[i], .06 + (z - .91) * .8, z)], .003, "ms_core", 4)
    return k


def chair():
    k = Kit()
    P = []
    for v in np.linspace(0, 1, 16):
        q = bezier([(-.02, .23, .46), (0, -.20, .42), (0, -.24, .55), (0, -.30, .86)], 16)[int(v * 15)]
        P.append([(u * (.22 + .02 * math.sin(v * 3)), q[1], q[2] + .035 * u * u) for u in np.linspace(-1, 1, 11)])
    k.shell(P, .014, "ms_bamboo_pale", "ms_timber", "ms_timber")
    for s in (-1, 1):
        k.tube(bezier([(s * .19, .20, 0), (s * .17, .12, .40), (s * .17, -.12, .40), (s * .19, -.22, 0)], 18), .013, "ms_bronze", 8)
    return k


def truss(k, L=5.2, h=1.25, w=.85, at=(0, 0, 0), mat="ms_core", thin=.013):
    """The lesson: a glowing arch bridge, taken apart in the air. Loads run down its hangers."""
    n = 14
    X = np.linspace(-L / 2, L / 2, n + 1)
    arch = lambda x: h * (1 - (2 * x / L) ** 2)
    P = lambda x, y, z: (at[0] + x, at[1] + y, at[2] + z)
    for s in (-1, 1):
        k.tube([P(x, s * w / 2, arch(x)) for x in np.linspace(-L / 2, L / 2, 40)], thin * 2.1, mat, 8)
        k.tube([P(x, s * w / 2, arch(x) - .16 * (1 - (2 * x / L) ** 4)) for x in np.linspace(-L / 2, L / 2, 40)], thin * 1.1, mat, 6)
        k.tube([P(x, s * w / 2, .30) for x in X], thin * 1.6, mat, 6)
        for i, x in enumerate(X[1:-1]):
            if arch(x) > .34:
                k.tube([P(x, s * w / 2, .30), P(x, s * w / 2, arch(x))], thin * .7, "ms_warm" if i % 3 == 1 else mat, 6)
                k.ball(P(x, s * w / 2, .30 + (arch(x) - .3) * ((i * .37) % 1)), .028, "ms_warm", 8)
    for x in X:
        k.tube([P(x, -w / 2, .30), P(x, w / 2, .30)], thin, mat, 6)
        if arch(x) > .7:
            k.tube([P(x, -w / 2, arch(x)), P(x, w / 2, arch(x))], thin, mat, 6)
    k.grid([[P(x, y, .31) for x in X] for y in (-w / 2, w / 2)], "ms_holo")
    for s in (-1, 1):  # piers, exploded a little
        for d in (-1, 1):
            k.tube([P(s * L / 2, d * w / 2, -.05), P(s * L / 2 * 1.02, d * w / 2, -.55)], thin * 2, mat, 6)
        k.tube([P(s * L * .52, -w * .7, -.58), P(s * L * .52, w * .7, -.58)], thin * 2, mat, 6)
    t = np.linspace(-L * .62, L * .62, 60)
    for j in range(5):
        k.tube([P(x, -.8 + j * .4, -.72 + .03 * math.sin(x * 4 + j * 1.3)) for x in t], thin * .6, "ms_teal_soft", 4)


def classroom(W=11.4, D=8.4, H=3.6):
    """X along the garden glass (at y = 0, open to a planted deck); the class faces +X. Room 0 to W, 0 to D."""
    k = Kit(3)
    k.plate([(0, 0), (W, 0), (W, D), (0, D)], -.2, 0, "ms_floor", "ms_ceramic_edge", "ms_ceramic")
    k.plate([(-4, -3.2), (W + 4, -3.2), (W + 4, -.05), (-4, -.05)], -.35, -.03, "ms_timber", "ms_ceramic_edge", "ms_bamboo", [(-.05, 0), (0, .2), (0, .7), (-.2, 1)])
    # Ceiling: bamboo ribs in one slow wave, the lamp lines lie between them
    k.band([(-.2, 0), (W + .2, 0)], H + .40, H + .55, "ms_ceramic")
    k.flat([(-4, -3.6), (-4, D + .2), (W + 4, D + .2), (W + 4, -3.6)], H + .62, "ms_wall")
    y = np.linspace(-2.9, D, 60)
    for i in range(58):
        x = .10 + i * (W - .2) / 57
        z = H - .12 + .24 * np.sin(y * .62 + x * .55) + .10 * np.sin(x * .8)
        k.bar(np.c_[np.full(60, x), y, z], .045, .26, "ms_bamboo_pale" if i % 9 else "ms_timber", bev=.008)
        if i % 14 == 7:
            k.bar(np.c_[np.full(60, x + .09), y, z - .06], .035, .035, "ms_day")
    # Back and front walls
    for x, s in ((0, 1), (W, -1)):
        k.box((x - s * .1, D / 2, H / 2), (.2, D, H + .6), "ms_wall", bev=.01)
    k.box((W / 2, D + .1, H / 2), (W, .2, H + .6), "ms_wall", bev=.01)
    for i in range(int(D / .30)):  # front wall: bamboo relief behind the light board
        k.box((W - .05, .15 + i * .30, H / 2), (.05 + .05 * math.sin(i * .55) ** 2, .24, H + .2), "ms_bamboo_v", bev=.015)
    # Side wall: shelves with paper books, pots and models, in curved bays
    for i in range(4):
        x0 = .5 + i * 2.65
        k.box((x0 + 1.2, D - .19, .42), (2.45, .38, .84), "ms_timber", bev=.02)
        k.box((x0 + 1.2, D - .20, .87), (2.5, .42, .045), "ms_bamboo", bev=.01)
        for z in (1.45, 2.05):
            k.box((x0 + 1.2, D - .14, z), (2.3, .28, .035), "ms_bamboo", bev=.008)
        r = random.Random(i)
        for z in (1.47, 2.07):
            x = x0 + .12
            while x < x0 + (1.5 if (i + int(z)) % 2 else 2.1):
                t, h = r.uniform(.022, .05), r.uniform(.20, .30)
                k.box((x, D - .15, z + h / 2), (t * .92, .19, h), r.choice(("ms_cloth_rust", "ms_cloth_teal", "ms_ochre", "ms_line", "ms_terracotta", "ms_timber")), bev=.004)
                x += t
        place(S.plant("fern"), T(x0 + 1.95, D - .20, 2.09 if i % 2 else 1.47, i, .42))
        k.lathe([(.07, 0), (.10, .14), (.095, .15)], "ms_terracotta", (x0 + 1.95, D - .20, 2.07 if i % 2 else 1.47), 20)
    # The garden side: tall pivot frames, half of them open, and lattice in front of the deck
    for i in range(6):
        x = i * W / 5
        k.tube([(x, 0, 0), (x, 0, H + .4)], .055, "ms_bronze", 12)
    for i in (0, 2, 4):
        x = i * W / 5
        k.band([(x + .06, 0), (x + W / 5 - .06, 0)], .05, H, "ms_glass")
        for z in (.05, H - .6):
            k.box((x + W / 10, 0, z), (W / 5 - .1, .05, .06), "ms_bronze", bev=.01)
    for i in range(6):
        if i in (0, 5):
            place(S.once("screen_lotus", lambda: S.screen("lotus")), T(-1.6 + i * 3.02, -2.95, .0, 0, (1, 1, 1.02)))
        for d in (-.8, .7):
            place(S.plant(("shrub", "flower", "fern", "shrub2")[(i * 2 + (d > 0)) % 4]), T(-1.6 + i * 3.02 + d, -2.25, .30, i, .72))
    k.box((W / 2, -2.25, .13), (W + 6, .62, .36), "ms_ceramic_edge", bev=.06)
    for i in range(6):
        place(S.plant("vine"), T(-1.4 + i * 3.0, -3.0, H + .45, 0, (1.2, 1, .28 + (i * 3 % 4) * .09)))
    # The light board: lines in the air in front of the bamboo
    bx = W - .55
    k.grid([[(bx, yy, z) for yy in np.linspace(1.7, 6.9, 10)] for z in (1.05, 2.95)], "ms_holo_soft")
    edge = [(bx, 1.7, 1.05), (bx, 6.9, 1.05), (bx, 6.9, 2.95), (bx, 1.7, 2.95)]
    k.tube(edge, .008, "ms_teal", 6, True)
    X = np.linspace(2.1, 6.5, 40)
    k.tube([(bx, q, 1.55 + .85 * (1 - ((q - 4.3) / 2.2) ** 2)) for q in X], .014, "ms_core", 6)
    k.tube([(bx, 2.0, 1.55), (bx, 6.6, 1.55)], .010, "ms_core", 6)
    for q in np.linspace(2.6, 6.0, 8):
        z = 1.55 + .85 * (1 - ((q - 4.3) / 2.2) ** 2)
        k.tube([(bx, q, 1.55), (bx, q, z)], .006, "ms_teal", 6)
        k.tube([(bx, q, 1.50), (bx, q, 1.28)], .010, "ms_warm", 6)
        k.tube([(bx, q - .05, 1.34), (bx, q, 1.27), (bx, q + .05, 1.34)], .010, "ms_warm", 6)
    k.put("SM_magischool_classroom")
    # The projection dish in the floor and the bridge above it
    p = Kit(4)
    p.lathe([(1.05, 0), (1.05, .05), (.95, .09), (.55, .10), (.50, .06), (.001, .06)], "ms_bronze", (7.1, 4.3, 0), 64)
    p.lathe([(.93, .092), (.88, .097)], "ms_teal", (7.1, 4.3, 0), 64)
    p.lathe([(.46, .065), (.001, .068)], "ms_core", (7.1, 4.3, 0), 48)
    truss(p, 3.9, 1.0, .75, (7.1, 4.3, 1.85))
    p.put("SM_magischool_lesson_bridge")


def shelf():
    """A living-library stack: bamboo case 2.4 m wide, five boards, real paper books, front -Y."""
    k, r = Kit(6), random.Random(6)
    k.box((0, .17, 1.2), (2.4, .03, 2.4), "ms_timber", bev=.005)
    for x in (-1.2, 0, 1.2):
        k.box((x, 0, 1.2), (.05, .36, 2.4), "ms_bamboo", bev=.012)
    for i in range(6):
        z = .08 + i * .46
        k.box((0, 0, z), (2.4, .36, .035), "ms_bamboo", bev=.008)
        if i == 5:
            break
        for x0 in (-1.17, .03):
            x = x0
            while x < x0 + 1.08:
                t, h = r.uniform(.02, .055), r.uniform(.22, .37)
                if r.random() < .06:
                    x += .10
                    continue
                k.box((x + t / 2, -.02, z + .018 + h / 2), (t * .94, r.uniform(.20, .27), h), r.choice(("ms_cloth_rust", "ms_cloth_teal", "ms_ochre", "ms_line", "ms_terracotta", "ms_timber", "ms_terracotta_deep", "ms_ceramic")), bev=.004)
                x += t
    k.bar([(-1.15, -.19, 2.36), (1.15, -.19, 2.36)], .03, .02, "ms_warm_soft", bev=.004)
    return k


def float_deck(r=2.6):
    """A quiet reading deck that hangs in the hall: a round sofa, a lamp, a rail."""
    k = Kit()
    k.lathe([(r * .25, -.62), (r * .7, -.50), (r * .97, -.18), (r, -.06), (r, 0), (.001, 0)], "ms_bamboo_pale", sides=56)
    k.lathe([(r * .30, -.63), (r * .52, -.575)], "ms_core", sides=48)
    k.lathe([(r - .05, .005), (.001, .012)], "ms_cloth_teal", sides=48)
    a = np.linspace(.35, TAU - .35, 50)
    k.band(np.c_[np.cos(a) * (r - .10), np.sin(a) * (r - .10)], 0, 1.0, "ms_glass_rail")
    k.tube(np.c_[np.cos(a) * (r - .10), np.sin(a) * (r - .10), np.full(50, 1.02)], .024, "ms_bronze", 8)
    a = np.linspace(1.1, TAU - 1.1, 40)
    k.sweep(np.c_[np.cos(a) * (r - .62), np.sin(a) * (r - .62), np.full(40, .24)], [(-.38, -.22), (.38, -.22), (.38, .16), (-.38, .20)], "ms_cloth_rust")
    k.sweep(np.c_[np.cos(a) * (r - .30), np.sin(a) * (r - .30), np.full(40, .58)], [(-.09, -.3), (.09, -.3), (.07, .26), (-.05, .26)], "ms_cloth_rust")
    k.lathe([(.36, .40), (.38, .44), (.001, .44)], "ms_bamboo", sides=32)
    k.lathe([(.05, 0), (.05, .40)], "ms_bronze", sides=12)
    k.lathe([(.10, .46), (.13, .66), (.08, .80), (.001, .82)], "ms_warm_soft", sides=20)
    return k


def carrier():
    """A gliding book carrier: a small ceramic boat with a row of books."""
    k = Kit(8)
    u = np.linspace(-1, 1, 25)
    P = [[(x * .55, v * .20 * (1 - abs(x) ** 3) + 0, -.16 * (1 - v * v) * (1 - x * x * .7) + .02 * x * x) for x in u] for v in np.linspace(-1, 1, 11)]
    k.shell(P, .02, "ms_bamboo_pale", "ms_white_edge", "ms_bronze")
    r = random.Random(4)
    x = -.34
    while x < .32:
        t, h = r.uniform(.03, .06), r.uniform(.22, .32)
        k.box((x, 0, h / 2 - .06), (t * .92, .22, h), r.choice(("ms_cloth_rust", "ms_cloth_teal", "ms_ochre", "ms_line", "ms_terracotta")), bev=.004)
        x += t
    k.lathe([(.10, -.205), (.07, -.19)], "ms_teal", sides=20)
    return k


def library(R=19.0, void=9.0, floors=4, fh=4.0):
    k = Kit(9)
    a = np.arange(120) / 120 * TAU
    ring = lambda r: np.c_[np.cos(a) * r, np.sin(a) * r]
    k.plate(ring(R), -.4, 0, "ms_floor", "ms_ceramic_edge", "ms_ceramic")
    for r0, r1, m in ((8.4, 8.8, "ms_bronze"), (5.0, 5.2, "ms_bronze")):
        k.grid(np.stack([np.c_[ring(r1), np.full(120, .004)], np.c_[ring(r0), np.full(120, .004)]]), m, cu=True)
    for f in range(1, floors + 1):
        z = f * fh
        swell = void + .9 * np.sin(2 * a + f * 1.2) + .35 * np.sin(3 * a - f)
        hole = np.c_[np.cos(a) * swell, np.sin(a) * swell]
        if f < floors:
            k.plate(ring(R), z - .42, z, "ms_floor", "ms_ceramic_edge", "ms_bamboo_pale", [(0, 0), (0, 1)], hole)
            k.bar(np.c_[offset(hole, -.02), np.full(120, z - .21)], .10, .46, "ms_ceramic_edge", closed=True, bev=.04)
            k.bar(np.c_[offset(hole, -.08), np.full(120, z - .30)], .02, .03, "ms_teal" if f == 2 else "ms_gold", closed=True)
            e = offset(hole, .16)
            k.band(e, z, z + 1.05, "ms_glass_rail", closed=True)
            k.bar(np.c_[e, np.full(120, z + 1.08)], .09, .05, "ms_bamboo", closed=True, bev=.02)
        for rr in (12.4, 16.2):
            k.bar(np.c_[ring(rr), np.full(120, z - .47)], .12, .04, "ms_day", closed=True)
    k.lathe([(R, 0), (R, floors * fh)], "ms_glass", sides=96)
    for i in range(48):
        b = TAU * i / 48
        k.box((math.cos(b) * (R - .06), math.sin(b) * (R - .06), floors * fh / 2), (.16, .07, floors * fh), "ms_bronze", b, .01)
    for i in range(16):  # ribs grow from the floor and carry the roof like an upturned leaf
        b = TAU * i / 16
        q = bezier([(13.8, 0, 0), (12.6, 0, 9), (15.2, 0, 15), (9.5, 0, 19.0), (1.6, 0, 20.2)], 40)
        q[:, :2] = S.rot(q[:, :2], b)
        k.sweep(q, [(-.13, -.22), (.13, -.22), (.13, .22), (-.13, .22)], "ms_bamboo", scale=np.linspace(1.15, .7, 40))
    Rr, A = np.linspace(.10, 1, 14), np.arange(97) / 96 * TAU
    P = [[(math.cos(b) * r * 20, math.sin(b) * r * 20, 20.6 - 4.2 * r ** 2.2 + .25 * math.cos(16 * b) * r) for b in A] for r in Rr]
    k.shell(P, .3, "ms_ceramic", "ms_bamboo_pale", "ms_ceramic_edge")
    k.lathe([(2.05, 20.55), (1.9, 21.6), (.01, 22.3)], "ms_glass", sides=40)
    k.lathe([(2.0, 20.3), (2.15, 20.5)], "ms_gold", sides=48)
    for i in range(24):  # long skylights between the ribs
        b = TAU * (i + .5) / 24
        k.bar([(math.cos(b) * r * 20, math.sin(b) * r * 20, 20.28 - 4.2 * r ** 2.2 + .25 * math.cos(16 * b) * r) for r in np.linspace(.22, .80, 14)], .30, .05, "ms_sky_soft")
    # Stacks on every floor, turned like petals
    me = S.once("shelf", shelf)
    for f in range(floors):
        for i in range(30):
            b = TAU * (i + .5 * (f % 2)) / 30
            if f == 0 and math.sin(b) < -.72:
                continue
            place(me, T(math.cos(b) * 17.55, math.sin(b) * 17.55, f * fh + .01, b - math.pi / 2, (1.0, 1, 1.18)))
        for i in range(20):
            b = TAU * (i + .5) / 20 + f * .2
            if (i * 3 + f) % 4 == 0 or (f == 0 and i % 2):
                continue
            place(me, T(math.cos(b) * 13.6, math.sin(b) * 13.6, f * fh + .01, b + .25, (1.0, 1, .72)))
    # Reading tables on the ground floor: a ring round the tree
    for r0, n in ((6.9, 7),):
        for i in range(n):
            b0 = TAU * i / n
            t = np.linspace(b0 + .12, b0 + .74, 16)
            k.bar(np.c_[np.cos(t) * r0, np.sin(t) * r0, np.full(16, .73)], .95, .05, "ms_bamboo", bev=.02)
            for q in (t[2], t[13]):
                k.lathe([(.16, 0), (.07, .1), (.06, .70)], "ms_bronze", (math.cos(q) * r0, math.sin(q) * r0, 0), 16)
            for q in (t[4], t[11]):
                k.lathe([(.05, .76), (.015, .80), (.015, 1.05)], "ms_bronze", (math.cos(q) * r0, math.sin(q) * r0, 0), 10)
                k.lathe([(.13, 1.02), (.09, 1.14), (.001, 1.16)], "ms_warm_soft", (math.cos(q) * r0, math.sin(q) * r0, 0), 18)
                k.box((math.cos(q + .06) * r0, math.sin(q + .06) * r0, .775), (.24, .32, .03), "ms_cloth_rust", q, .006)
                k.box((math.cos(q + .06) * r0, math.sin(q + .06) * r0, .797), (.22, .30, .016), "ms_line", q, .004)
            for q in np.linspace(t[1], t[-2], 4):
                for rr, turn in ((r0 + .85, math.pi / 2), (r0 - .85, -math.pi / 2)):
                    place(S.once("chair", chair), T(math.cos(q) * rr, math.sin(q) * rr, 0, q + turn))
    k.lathe([(2.6, 0), (2.7, .5), (2.45, .55), (2.4, .42), (.001, .42)], "ms_ceramic_edge", sides=56)
    k.lathe([(2.38, .43), (.001, .45)], "ms_turf", sides=40)
    k.put("SM_magischool_library_hall")
    S.tree("krishnachura", 8.2, (0, 0, .42), 11)
    for i in range(22):
        b = i * 2.4
        rr = .8 + 1.4 * ((i * .37) % 1)
        place(S.plant(("fern", "shrub", "flower")[i % 3]), T(math.cos(b) * rr, math.sin(b) * rr, .43, b, .55))
    for f in range(1, floors):  # planting along the balcony edges
        for i in range(26):
            b = TAU * i / 26 + f
            rr = void + .9 * math.sin(2 * b + f * 1.2) + .35 * math.sin(3 * b - f) - .02
            if math.sin(b * 3 + f) > .45 and abs((math.degrees(b) + 144.7 + 180) % 360 - 180) > 38:
                place(S.plant("vine"), T(math.cos(b) * (rr - .05), math.sin(b) * (rr - .05), f * fh - .02, b + math.pi / 2 + math.pi, (.55, .7, .28 + .2 * (i % 3))))
    for x, y, z, r in ((-3.9, 4.3, 5.9, 2.5), (4.4, 3.0, 9.6, 2.3), (-.8, -4.6, 11.4, 2.2)):
        place(S.once(f"float_deck_{r}", lambda: float_deck(r)), T(x, y, z, x))
    rnd = random.Random(2)
    for i in range(11):
        b, z = TAU * i / 11, 2.6 + (i * 5 % 11) * 1.15
        place(S.once("carrier", carrier), T(math.cos(b) * 7.4, math.sin(b) * 7.4, z, b + math.pi / 2 + rnd.uniform(-.2, .2), 1.25))


def beast(at=(0, 0, 0), turn=0.0, size=2.9):
    """A practice projection: a great tiger in light. It is only light, and it says so: you can see through it. Own shape, from soft
    balls along the bones; 0.95 m high at the shoulder before size."""
    import bpy
    ball = []

    def chain(points, step=.045):
        P = np.array(points, float)
        for a, b in zip(P, P[1:]):
            n = max(1, int(np.linalg.norm(b[:3] - a[:3]) / step))
            ball.extend(a + (b - a) * q / n for q in range(n))
        ball.append(P[-1])
    chain([(-.88, 0, .80, .15), (-.62, 0, .83, .185), (-.25, 0, .77, .175), (.10, 0, .76, .195), (.42, 0, .81, .215), (.66, 0, .88, .185), (.88, 0, .95, .145), (1.04, 0, .99, .145), (1.14, 0, .98, .125), (1.24, 0, .93, .082), (1.33, 0, .915, .062)])
    chain([(1.10, 0, .88, .06), (1.24, 0, .835, .042), (1.31, 0, .835, .034)])
    chain([(-.96, 0, .84, .055), (-1.18, .03, .62, .042), (-1.42, .06, .42, .038), (-1.68, .02, .42, .036), (-1.84, -.05, .60, .036)])
    for s, front, back in ((1, .13, -.16), (-1, -.10, .12)):
        chain([(1.05, s * .085, .95, .075), (1.02, s * .115, .93, .06)])
        chain([(1.02, s * .085, 1.10, .035), (1.00, s * .105, 1.17, .024)])
        chain([(-.74, s * .09, .74, .15), (-.70 + back * .3, s * .125, .52, .105), (-.60 + back * .7, s * .13, .40, .07), (-.80 + back, s * .13, .24, .042), (-.76 + back, s * .13, .08, .038), (-.66 + back, s * .13, .045, .050)])
        chain([(.46, s * .10, .78, .14), (.50 + front * .3, s * .13, .56, .090), (.43 + front * .6, s * .135, .42, .064), (.50 + front, s * .135, .24, .046), (.50 + front, s * .135, .08, .042), (.58 + front, s * .135, .045, .054)])
    mb = bpy.data.metaballs.new("beast")
    mb.resolution = mb.render_resolution = .034
    mb.threshold = .5
    for x, y, z, r in ball:
        e = mb.elements.new()
        e.co, e.radius = (x, y, z), r * 1.22
    ob = bpy.data.objects.new("beast", mb)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    me.name = "SM_magischool_projected_tiger"
    me.materials.clear()
    for m in ("ms_beast", "ms_beast_stripe", "ms_core", "ms_warm"):
        me.materials.append(S.slot(m))
    for p in me.polygons:
        p.use_smooth = True
        x, y, z = p.center
        w = math.sin(x * 34 + 3.2 * math.sin(z * 9 + abs(y) * 6) + (2.2 if y > 0 else 0))
        limb = z < .52
        if (w > .42 and z > .60 - .08 * math.sin(x * 9) and x < 1.12) or (limb and math.sin(z * 52) > .55 and z > .12) or (x < -1.0 and math.sin(x * 40) > .2):
            p.material_index = 1
    k = Kit(12)
    M = T(*at, turn, size)
    place(me, M)
    wire = bpy.data.objects.new("SM_magischool_tiger_net", me.copy())
    bpy.context.scene.collection.objects.link(wire)
    wire.matrix_world = M
    d = wire.modifiers.new("d", "DECIMATE")
    d.ratio = .16
    q = wire.modifiers.new("w", "WIREFRAME")
    q.thickness, q.use_replace, q.material_offset = .0042, True, 0
    wire.data.materials.clear()
    wire.data.materials.append(S.slot("ms_teal"))
    for p in wire.data.polygons:
        p.material_index = 0
    put = lambda q: (np.c_[np.atleast_2d(q), np.ones(len(np.atleast_2d(q)))] @ np.array(M).T)[:, :3]
    for s in (-1, 1):
        k.ball(put((1.215, s * .072, 1.012))[0], .020 * size, "ms_warm", 10)
        k.tube(put(bezier([(1.315, s * .030, .885), (1.318, s * .031, .850), (1.305, s * .030, .822)], 6)), .009 * size, "ms_core", 5, scale=np.linspace(1, .2, 6))
        for h in range(3):
            k.tube(put(bezier([(1.31, s * .05, .905 - h * .014), (1.33, s * .15, .91 - h * .03), (1.29, s * .25, .88 - h * .05)], 8)), .0022 * size, "ms_core", 4)
    k.put("SM_magischool_tiger_light")


def arena():
    """54 by 34 m, 12 m high. Tiles of 1.5 m rise into ground; the viewing ring runs round at 4.6 m."""
    k = Kit(10)
    W, D, H = 54.0, 34.0, 12.0
    h = lambda x, y: max(0.0, 2.5 * math.exp(-((x + 9) ** 2 + (y - 5) ** 2) / 26) + 1.7 * math.exp(-((x - 13) ** 2 + (y + 4) ** 2) / 14) + 1.3 * math.exp(-((x - 5) ** 2 + (y - 9) ** 2) / 10) - .22) * (0 if math.hypot(x - 3.2, y - 2.2) < 5.4 else 1)
    n = 0
    for i in range(-13, 14):
        for j in range(-8, 9):
            x, y = i * 1.5, (j + .5 * (i % 2)) * 1.732
            z = round(h(x, y) / .25) * .25
            if (i in (3, 4) and j in (-5, -4)) or (i == 8 and 1 <= j <= 4):
                z = 1.25 if i != 8 else 2.0
            lit = z > 0 and (i * 7 + j * 3) % 4 == 0
            hx = np.array([(x + .985 * math.cos(b), y + .985 * math.sin(b)) for b in np.radians(np.arange(0, 360, 60))])
            top = ("ms_stone_tile", "ms_stone_warm", "ms_stone_tile", "ms_stone_deep")[(i * 5 + j * 3 + (i * j) % 3) % 4]
            k.plate(hx, -.3, z, top, "ms_ceramic_edge" if lit else "ms_stone_side", "ms_timber", [(-.05, 0), (0, .04), (0, 1)])
            if z > .3:
                k.bar(np.c_[offset(hx, .012, True), np.full(6, z - .16)], .03, .05, "ms_bronze", closed=True, bev=.008)
            if z > 0:
                q = offset(hx, -.09, True)
                k.bar([(*p, z + .004) for p in q], .025, .012, "ms_teal" if lit else "ms_bronze", closed=True, bev=.003)
            n += 1
    k.flat([(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)], -.03, "ms_timber")
    e = np.array([(-20.6, -13.1), (20.6, -13.1), (20.6, 13.1), (-20.6, 13.1)])
    k.bar(np.c_[e, np.full(4, .02)], .18, .05, "ms_teal", closed=True)
    # Outer wall: bamboo below, a glass band with lattice above
    out = np.array([(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)])
    k.band(out, 0, 4.4, "ms_bamboo_v", closed=True)
    k.band(out, 4.4, H, "ms_glass", closed=True)
    for p, a, s in walk(out, 1.0, True):
        k.box((*(p + np.array([-math.sin(a), math.cos(a)]) * .06), 2.2), (.07, .16, 4.4), "ms_timber", a, .015)
    for p, a, s in walk(out, 3.05, True):
        place(S.once("screen_kantha", lambda: S.screen("kantha")), T(*(p + np.array([-math.sin(a), math.cos(a)]) * .35), 5.9, a + math.pi, (1, 1, 1.35)))
    # Viewing ring
    r0, r1 = offset(out, -.2), offset(out, -4.4)
    fine = lambda q: np.vstack([q[i] + (q[(i + 1) % 4] - q[i]) * t for i in range(4) for t in np.linspace(0, 1, 20, endpoint=False)])
    # rounded inner edge: people see round the corners
    a = np.linspace(0, TAU, 161)[:-1]
    sq = lambda x, y, p: np.c_[np.sign(np.cos(a)) * np.abs(np.cos(a)) ** p * x, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** p * y]
    outer, inner = sq(W / 2 - .1, D / 2 - .1, .28), sq(W / 2 - 4.3, D / 2 - 2.9, .42)
    k.plate(outer, 4.15, 4.6, "ms_floor", "ms_bronze", "ms_bamboo_pale", [(0, 0), (0, 1)], inner)
    k.bar(np.c_[inner, np.full(160, 4.36)], .14, .56, "ms_ceramic_edge", closed=True, bev=.05)
    k.bar(np.c_[offset(inner, -.09), np.full(160, 4.22)], .03, .04, "ms_teal", closed=True)
    g = offset(inner, .2)
    k.band(g, 4.6, 5.7, "ms_glass_rail", closed=True)
    k.bar(np.c_[g, np.full(160, 5.72)], .09, .05, "ms_bamboo", closed=True, bev=.02)
    k.bar(np.c_[offset(inner, 1.0), np.full(160, 4.10)], .16, .05, "ms_day", closed=True)
    for p, ang, _ in walk(offset(inner, .5), 6.2, True):
        k.tube(bezier([(*(p * 1.03), 0), (*(p * 1.03), 2.4), (*p, 4.15)], 12), .20, "ms_bronze", 12, scale=np.linspace(1.15, .75, 12))
    # Roof: crossing bamboo leaves with daylight between them
    for i in range(12):
        x = -W / 2 + 2.2 + i * (W - 4.4) / 11
        for s in (-1, 1):
            q = bezier([(x, -s * D / 2, 8.6), (x + 2.6, -s * D / 4, 12.6), (x + 3.4, s * D / 4, 12.6), (x + 1.0, s * D / 2, 8.6)], 34)
            k.bar(q, .28, .62, "ms_bamboo", bev=.05)
    U, V = np.linspace(-1, 1, 30), np.linspace(-1, 1, 16)
    P = [[(u * (W / 2 + 1), v * (D / 2 + 1), 13.3 - 4.0 * v * v) for u in U] for v in V]
    k.shell(P, .2, "ms_ceramic", "ms_bamboo_pale", "ms_ceramic_edge")
    for i in range(9):
        x = -W / 2 + 5 + i * (W - 10) / 8
        k.bar([(x, v * D / 2, 13.02 - 4.0 * v * v) for v in np.linspace(-.72, .72, 16)], 1.1, .05, "ms_sky_soft")
    # Shield walls: a curved field on a low emitter
    for x, y, t, w in ((-.4, -4.9, .1, 3.2), (-6.4, -5.2, -.2, 2.6), (10.6, -9.2, .5, 3.0)):
        b = np.linspace(-.55, .55, 20)
        q = S.rot(np.c_[np.sin(b) * w * 1.1, np.cos(b) * w * 1.1 - w * 1.1], t) + (x, y)
        k.bar(np.c_[q, np.full(20, .16)], .22, .22, "ms_bronze", bev=.05)
        k.bar(np.c_[q, np.full(20, .285)], .07, .02, "ms_core", bev=.004)
        k.grid(np.stack([np.c_[q, np.full(20, z)] for z in (.28, 1.2, 2.1)]), "ms_shield")
        k.tube(np.c_[q, np.full(20, 2.1)], .014, "ms_teal", 6)
    beast((2.6, 1.6, .06), 3.5, 3.9)
    k.lathe([(4.6, .03), (4.72, .05)], "ms_teal", (3.2, 2.2, 0), 72)
    k.put("SM_magischool_practice_arena_hall")
