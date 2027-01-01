"""Rajhansa House, 2042: the most elite school. Two white halls spread like the wings of a swan and float over a still lake at the end
of one long avenue. Places come from the core's campus plan (halls on an arc of 105 m about (250, 180))."""
import math
import random

import bmesh
import bpy
import numpy as np

import kit_magischool as S
from kit_magischool_lib import TAU, Kit, T, bezier, offset, place, smooth, walk

CX, CY, R = 250.0, 180.0, 105.0
Z0, FH = 1.25, 4.0
END = (25.0, 21.0, 15.5, 9.5)  # where each floor's deck ends, in degrees: the upper floors reach further, like longer feathers
ROOT = 81.0


def arc(u, end, s, out=0.0):
    """A point on the wing: u 0 at the middle of the school, 1 at the deck's end; s is the side; out moves away from the court."""
    a = np.radians(ROOT + (end - ROOT) * np.asarray(u, float))
    r = R + out
    return np.stack([CX + s * r * np.cos(a), CY + r * np.sin(a)], -1)


def half(u):
    return 9.5 - 6.2 * np.clip(u, 0, 1.4) ** 2.3


def feather(k, s, end, side, z, rise, long=1.22, h=1.05, mat="ms_white_edge"):
    """The white blade along a deck's edge: it leaves the deck at the end and curls up as a free tip."""
    u = np.linspace(-.015, long, 90)
    q = arc(u, end, s, 0)
    d = side * (half(np.minimum(u, 1.0)) * np.where(u > 1, 1 - .8 * smooth(1, long, u), 1) + .12)
    q = arc(u, end, s, d)
    zz = z - .30 + rise * smooth(.72, long, u) ** 1.5
    grow = np.where(u < .8, 1.0, 1 - .52 * smooth(.8, long, u))
    prof = np.array([(-.16, -h * .42), (.10, -h * .5), (.26, -h * .1), (.30, h * .25), (.10, h * .5), (-.14, h * .45)])
    if side * s > 0:
        prof = np.c_[-prof[:, 0], prof[:, 1]][::-1]
    k.sweep(np.c_[q, zz], prof, mat, scale=grow)
    e = arc(u, end, s, d + side * .30)
    k.sweep(np.c_[e, zz - h * .16 * grow], np.array([(-.02, -.025), (.02, -.025), (.02, .025), (-.02, .025)]), "ms_gold", scale=grow)


def hall(s, plants):
    k = Kit(12 + s)
    # The floating hull: shaped like a boat, with field coils over the water.
    u, V = np.linspace(-.02, 1.0, 60), np.linspace(-1, 1, 15)
    P = np.stack([np.c_[arc(u, END[0], s, half(u) * v * .98), Z0 - .35 - .62 * (1 - abs(v) ** 2.4) * (1 - .7 * u ** 3)] for v in V])
    k.grid(P if s < 0 else P[::-1], "ms_white")
    for t in np.linspace(.05, .92, 9):
        c = arc(t, END[0], s)
        w = float(half(t))
        k.lathe([(w * .50, Z0 - 1.02), (w * .42, Z0 - .94)], "ms_teal", (*c, 0), 40)
        k.lathe([(.55, -.3), (.42, Z0 - .9)], "ms_steel", (*c, 0), 16)
    for f in range(5):
        z = Z0 + f * FH
        end = END[min(f, 3)]
        u = np.linspace(0, 1, 70)
        a, b = arc(u, end, s, -half(u)), arc(u, end, s, half(u))
        ring = np.vstack([a, b[::-1]])
        area = np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1])
        ring = ring if area > 0 else ring[::-1]
        k.plate(ring, z - .40, z, "ms_marble" if f < 4 else "ms_white", "ms_white_edge", "ms_bamboo_pale", [(0, 0), (0, .6), (-.5, 1)])
        if f == 4:
            break
        for side in (-1, 1):
            feather(k, s, end, side, z, (3.2, 4.4, 5.6, 7.2)[f] * (1.0 if side < 0 else .8), 1.09 + .02 * f)
        v = np.linspace(.015, .965, 66)
        front, back = arc(v, end, s, -(half(v) - 2.5 * (1 - .55 * v ** 2))), arc(v, end, s, half(v) - 1.5 * (1 - .5 * v ** 2))
        g = np.vstack([front, back[::-1]])
        k.band(g, z, z + FH - .4, "ms_glass_line" if f in (0, 2) else "ms_glass", closed=True)
        for p, ang, _ in walk(g, 1.9, True):
            k.box((*p, z + (FH - .4) / 2), (.045, .14, FH - .42), "ms_gold", ang, .01)
        for q in (.03, 2.75):
            k.bar(np.c_[g, np.full(len(g), z + q)], .06, .08, "ms_gold", closed=True)
        rail = arc(u, end, s, -(half(u) - .42))
        if f:
            k.band(rail, z, z + 1.08, "ms_glass_rail")
            k.tube(np.c_[rail, np.full(70, z + 1.11)], .028, "ms_gold", 6)
        for t in np.linspace(.07, .90, 9):  # warm rooms behind the glass
            p0, p1 = arc(t, end, s, -(half(t) - 2.8)), arc(t, end, s, half(t) - 1.7)
            c, d = (p0 + p1) / 2, p1 - p0
            k.box((*c, z + 1.75), (np.linalg.norm(d), .16, 3.4), "ms_bamboo_v", math.atan2(d[1], d[0]), .02)
        for q in (-.35, .30):
            k.bar(np.c_[arc(v, end, s, half(v) * q), np.full(66, z + FH - .46)], .22, .05, "ms_warm_soft")
        k.band(arc(v[4:-10], end, s, 0), z + .72, z + .77, "ms_bamboo", thick=3.0)
        for p, ang, _ in walk(arc(np.linspace(.02, .93, 60), end, s, -(half(np.linspace(.02, .93, 60)) - 1.15)), 7.0):
            for dd in (-1, 1):  # paired slender stays, a V under each deck
                k.tube([(*p, z), (p[0] + math.cos(ang) * dd * 1.25, p[1] + math.sin(ang) * dd * 1.25, z + FH - .4)], .085, "ms_white_edge", 10, scale=[1.1, .7])
        if f:
            for p, ang, w in walk(arc(np.linspace(.03, .97, 60), end, s, -(half(np.linspace(.03, .97, 60)) - .95)), 1.9):
                if math.sin(w * 21 + f * 2.1) > -.35:
                    plants.append(((*p, z), ang))
        # Pierced screens shade the west rooms
        for i, (p, ang, w) in enumerate(walk(arc(np.linspace(.06, .85, 60), end, s, half(np.linspace(.06, .85, 60)) - .55), 3.1)):
            if (i + f) % 3:
                place(S.once("screen_white", lambda: S.screen("lotus", mat="ms_white_edge")), T(*p, z, ang))
        for i, (p, ang, w) in enumerate(walk(arc(np.linspace(.06, .85, 60), end, s, -(half(np.linspace(.06, .85, 60)) - 2.0)), 3.1)):
            if (i * 2 + f) % 5 == 0:
                place(S.once("screen_white", lambda: S.screen("lotus", mat="ms_white_edge")), T(*p, z, ang + math.pi))
    roof(k, s)
    k.put(f"SM_magischool_rajhansa_hall_{'e' if s > 0 else 'w'}")


def roof(k, s):
    """Seven long feathers lie over one another; each runs further than the last and lifts at its tip."""
    n = 7
    for j in range(n):
        end = 28 - 5.2 * j
        c = 9.8 - 3.05 * j  # from the back edge to the leading edge over the court
        w = 2.55
        u, V = np.linspace(-.02, 1, 64), np.linspace(-1, 1, 9)
        P = []
        for v in V:
            wide = w * (1 - .88 * np.clip(u, 0, 1) ** 5)
            out = c * (1 - .42 * np.clip(u, 0, 1) ** 2.2) + v * wide
            z = Z0 + 4 * FH + .75 + .34 * j + 1.15 * (1 - v * v) + .35 * v * (-1) + (2.0 + 1.75 * j) * np.clip(u, 0, 1) ** 3.2 + 2.2 * np.exp(-((u - .12) / .22) ** 2)
            P.append(np.c_[arc(u, end, s, out), z])
        P = np.stack(P)
        k.shell(P, .26, "ms_white", "ms_bamboo_pale", "ms_white_edge", taper=np.stack([np.full(64, 1 - .55 * v * v) * (1 - .6 * np.clip(u, 0, 1) ** 4) for v in V]))
        k.sweep(P[4] + (0, 0, .05), np.array([(-.11, -.04), (.11, -.04), (.07, .09), (-.07, .09)]), "ms_gold", scale=1 - .7 * np.clip(u, 0, 1) ** 3)
        if j % 2 == 0:
            k.bar(P[6][6:46] + (0, 0, .06), .75, .05, "ms_glass_line")
        for i in range(3, 58, 4):
            k.bar(P[1:-1, i] - (0, 0, .34), .10, .20, "ms_timber")
    for t in np.linspace(.04, .80, 9):
        for q in (-.55, .15, .6):
            p = arc(t, 20, s, float(half(t)) * q)
            k.tube([(*p, Z0 + 4 * FH), (p[0] + .6 * s, p[1], Z0 + 4 * FH + 2.6 + (.5 if q < 0 else -.2))], .10, "ms_white_edge", 8)


def island():
    k = Kit(33)
    a = np.arange(128) / 128 * TAU
    el = lambda x, y: np.c_[CX + np.cos(a) * x, 235 + np.sin(a) * y]
    k.plate(el(46, 29), -.1, .62, "ms_marble", "ms_white_edge", "ms_white", [(-.12, 0), (0, .1), (0, .45), (-.5, 1)])
    k.bar(np.c_[el(45.4, 28.4), np.full(128, .30)], .03, .03, "ms_teal", closed=True)
    M = lambda q: q + (CX, 228)
    for r, n, w, m in ((6.2, 16, 1.0, "ms_paving_warm"), (11.2, 24, 1.25, "ms_teal_stone"), (16.6, 32, 1.45, "ms_paving_warm"), (22.2, 40, 1.55, "ms_paving_dark")):
        for i in range(n):
            q = M(S.rot(S.petal(r, r + 4.4, w * .8, 12), TAU * i / n))
            if all(((x - CX) / 44.5) ** 2 + ((y - 235) / 27.5) ** 2 < 1 for x, y in q):
                k.flat(q, .634, m)
                c = q.mean(0)
                k.flat(c + (q - c) * .5, .648, "ms_marble")
                k.bar(np.c_[q, np.full(len(q), .642)], .10, .022, "ms_gold", closed=True, bev=.002)
    for s in (-1, 1):  # gardens at both ends of the island, with the two great trees
        t = np.linspace(-.95, .95, 24)
        o = np.c_[CX + s * 43.5 * np.cos(t), 235 + 26.5 * np.sin(t)]
        n = np.c_[CX + s * (19 + 9 * np.abs(np.sin(t)) ** 1.5), 235 + 24 * np.sin(t)]
        line = np.vstack([o, n[::-1]])
        line = line if s > 0 else line[::-1]
        k.plate(line, .6, 1.02, "ms_turf", "ms_white_edge", "ms_white", [(-.3, .05), (-.28, 0), (0, 0), (0, 1)])
        r = random.Random(5 + s)
        done = 0
        while done < 110:
            x, y = CX + s * r.uniform(19, 43), 235 + r.uniform(-24, 24)
            if S.inside(offset(line, -.7), x, y):
                e = min(np.linalg.norm(line - (x, y), axis=1))
                if e < 3.6 or r.random() < .10:
                    place(S.plant(r.choice(("shrub", "fern", "flower", "shrub2", "fern"))), T(x, y, 1.0, r.random() * 6, r.uniform(.6, 1.15)))
                    done += 1
        S.tree("rain_tree", 12.5, (CX + s * 30, 242, 1.0), s + 3)
        for y in (222, 254):
            S.tree("krishnachura", 6.5, (CX + s * 27, y, 1.0), int(y))
    k.put("SM_magischool_rajhansa_island")
    place(S.once("spire", S.spire), T(CX, 228, .62))
    for i in range(8):
        b = TAU * (i + .5) / 8
        place(S.once("bench", S.bench), T(CX + 17.5 * math.cos(b), 228 + 17.5 * math.sin(b), .62, b + math.pi / 2))
    for a_, b_, z, w in (((CX, 199), (CX, 208), .55, 8.6), ((CX, 262.5), (CX, 276), .55, 6.5), ((CX, 292), (CX, 340), .55, 6.5), ((120, 262), (161, 262), .6, 4.6), ((380, 262), (339, 262), .6, 4.6)):
        place(S.bridge(a_, b_, z, w, .05).mesh("SM_magischool_deck"))
    p = Kit(34)
    p.plate(np.c_[CX + np.cos(a) * 21, 284 + np.sin(a) * 9.5], .2, .62 + .6, "ms_marble", "ms_white_edge", "ms_white", [(-.1, 0), (0, .1), (0, .5), (-.6, 1)])
    p.put("SM_magischool_rajhansa_landing")
    place(S.bridge((228, 283.5), (272, 283.5), Z0 + 2 * FH, 5.0, .9).mesh("SM_magischool_swan_bridge"))
    pads = Kit(35)
    rng = random.Random(4)

    def spot(r):
        x, y = r.uniform(126, 374), r.uniform(204, 332)
        far = ((x - CX) / 52) ** 2 + ((y - 235) / 34) ** 2
        return x, y, 1.0 < far < 1.55 and abs(x - CX) > 8 and math.sin(x * .16) + math.sin(y * .21) > .2
    S.lotus_pads(pads, spot, 420, .05, rng, .12)
    pads.put("SM_magischool_rajhansa_lotus")


def jewel():
    """The practice arena is the same hall as in every school; here a cut-glass shell stands round it."""
    S.put_hall("practice_arena", 357, 167, 0, 54, 34, 12, "fins", fins="ms_bronze", top="ms_white")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    k = Kit(44)
    r = random.Random(3)
    M = {v.index: np.array((357 + v.co.x * 42 * (1 + r.uniform(-.03, .03)), 167 + v.co.y * 30 * (1 + r.uniform(-.03, .03)), max(.1, v.co.z * 21 * (1 + r.uniform(-.04, .04))))) for v in bm.verts}
    for f in bm.faces:
        if f.calc_center_median().z < .02:
            continue
        k.add([M[v.index] for v in f.verts], [[0, 1, 2]], "ms_glass_dense" if r.random() < .7 else "ms_glass_line")
    for e in bm.edges:
        a, b = (M[v.index] for v in e.verts)
        if a[2] > .2 or b[2] > .2:
            k.tube([a, b], .13, "ms_gold", 6)
    bm.free()
    k.put("SM_magischool_rajhansa_jewel", sharp=5)


def gate(back=0.0):
    """Two white wings rise at the sides and lean over the avenue, four feathers each: they frame the lake and give the gate its shade."""
    k = Kit(55)
    for s in (-1, 1):
        for j in range(4):
            q = bezier([(CX + s * (23 + j * .7), 3 + j * .8, .6), (CX + s * (31 + j * 1.2), 4 + j, 9.0 - j * .8), (CX + s * (19 + j * 2.6), 5 + j * .8, 20.5 - 3.1 * j), (CX + s * (2.6 + j * 4.6), 4 + j * .4, 17.6 - 2.9 * j)], 50)
            q = q + (0, back, 0)
            u = np.linspace(0, 1, 50)
            w = 2.6 * np.sin(math.pi * np.clip(u * .97 + .025, 0, 1)) ** 1.1 + .06
            t = np.gradient(q, axis=0)
            t /= np.linalg.norm(t, axis=1, keepdims=True)
            side = np.tile((0.0, 1.0, 0.0), (50, 1))
            side -= t * np.sum(side * t, 1)[:, None]
            up = np.cross(t, side) * -s
            k.shell(np.stack([q + side * (w * v)[:, None] + up * (-(v * v) * .5 * w / 2.7)[:, None] for v in np.linspace(-1, 1, 11)]), .16, "ms_white", "ms_bamboo_pale", "ms_white_edge", taper=np.tile(1 - .75 * u ** 4, (11, 1)))
            k.sweep(q + up * .04, np.array([(-.06, -.05), (.06, -.05), (.06, .08), (-.06, .08)]), "ms_gold", scale=1 - .7 * u ** 3)
        k.lathe([(1.9, 0), (1.9, .5), (1.4, .75), (.8, 1.3)], "ms_marble", (CX + s * 24, 4 + back, 0), 40)
        for i in range(8):
            place(S.once("screen_white_low", lambda: S.screen("lotus", 3.0, 2.0, "ms_white_edge")), T(CX + s * (29.5 + i * 3.1), 1.0, .5))
        k.box((CX + s * 40.4, 1.0, .25), (25.2, .7, .5), "ms_marble", bev=.05)
    k.put("SM_magischool_rajhansa_gate")


def build(plan):
    plants = []
    S.grounds(plan, skip=("assembly_ground",))
    for s in (-1, 1):
        hall(s, plants)
    island()
    jewel()
    gate()
    r = random.Random(9)
    for i, (p, g) in enumerate(plants):
        place(S.plant(r.choice(("shrub", "fern", "flower", "fern"))), T(*p, r.random() * 6, r.uniform(.7, 1.1)))
        if i % 3 == 0:
            place(S.plant("vine"), T(p[0], p[1], p[2], g + math.pi * (g > 0), (1, 1, r.uniform(.4, .9))))
    white = dict(top="ms_white", fins="ms_gold", under="ms_bamboo_pale")
    for name, x, y, L, D, H, w in (("assembly_hall", 182, 361, 44, 30, 12, "lotus"), ("dining_hall", 318, 361, 44, 30, 11, "lotus"), ("sports_hall", 52, 165, 56, 38, 12, "kantha"), ("rune_workshop", 353, 432, 62, 20, 9, "fins"),
                                   ("stables", 203, 514, 34, 20, 8, "kantha"), ("glasshouse", 52, 449, 44, 18, 9, "fins")):
        S.put_hall(name, x, y, 0, L, D, H, w, **(dict(top="ms_glass_dense", glow="ms_teal_soft") if name == "glasshouse" else white))
    blocks = [("library", 250, 361, 48, 26, 0, 4), ("arts_house", 147, 432, 62, 16, 0, 2)]
    for i, (x, y) in enumerate(((37, 281), (37, 371), (463, 281), (463, 371))):
        blocks.append((f"house_{i}", x, y, 62, 14, 90, 3))
        for d in (-24.5, 24.5):
            blocks.append((f"house_{i}_{int(d)}", x + (20 if x < 250 else -20), y + d, 26, 13, 0, 3))
    for name, x, y, L, D, turn, fl in blocks:
        k, more = Kit(5), []
        u = np.linspace(-L / 2 + 1, L / 2 - 1, 36)
        line = S.rot(np.c_[u, 1.2 * np.cos(u / L * math.pi)], math.radians(turn)) + (x, y)
        S.decks(k, line, D - 1, fl, [(0, 1)] * fl, front=1 if (turn == 0 or x > 250) else -1, setback=1.0, out="ms_white_edge", soffit="ms_bamboo_pale", inset=1.9, plants=more, fin_side=False, top="ms_marble")
        k.put("SM_magischool_rajhansa_" + name)
        c = Kit(6)
        S.leaf_roof(c, L - 3, D - 1.5, .35 + fl * 4 + 2.4, top="ms_white", under="ms_bamboo_pale", over=1.6)
        for p in np.linspace(-L / 2 + 4, L / 2 - 4, max(3, int(L / 8))):
            for d in (-.25, .25):
                c.tube([(p, D * d, .35 + fl * 4), (p, D * d * 1.2, .35 + fl * 4 + 3.4)], .10, "ms_white_edge", 8)
        c.put("SM_magischool_rajhansa_roof_" + name, T(x, y, 0, math.radians(turn)))
        for i, (p, g) in enumerate(more):
            if i % 2:
                place(S.plant(("shrub", "fern", "flower")[i % 3]), T(*p, i * 1.7, .85))
    S.scatter(plan, keep=lambda t: not t["great"] and not (t["kind"] == "debdaru" and abs(t["at"][0] - CX) < 45))
    for i, t in enumerate(t for t in plan["tree"] if t["kind"] == "debdaru" and 9 < abs(t["at"][0] - CX) < 45):
        S.tree("debdaru", 5.6, t["at"], i)  # kept low: the wings must show over them
    k = Kit(61)
    S.alpona(k, (CX, 21), ((2.6, 8, 1.0, 3.0, "ms_paving_warm"), (6.2, 16, 1.15, 3.6, "ms_teal_stone"), (10.4, 26, 1.2, 4.0, "ms_paving_warm"), (15.2, 36, 1.25, 3.4, "ms_paving_dark")), edge="ms_gold", z=.068)
    k.put("SM_magischool_rajhansa_alpona")
    S.street(-60, 560)
    S.verges(plan, trees=150, share=.45)
    for x, y, a in ((225, 96, math.pi / 2), (225, 150, math.pi / 2), (275, 120, -math.pi / 2), (246, 30, math.pi / 2), (36, 206, 0), (24, 200, 0)):
        place(S.once("pod", S.pod), T(x, y, .06, a))
    hedge = random.Random(3)
    for s in (-1, 1):  # raised gardens at the gate, under the white wings
        k = Kit()
        t = np.linspace(0, TAU, 41)[:-1]
        line = np.c_[CX + s * 31 + np.cos(t) * 14.5, 17 + np.sin(t) * (5.6 + 1.2 * np.cos(2 * t))]
        k.plate(line, 0, .55, "ms_turf", "ms_white_edge", "ms_white", [(-.1, 0), (0, .15), (0, 1)])
        k.put("SM_magischool_rajhansa_gate_bed")
        for _ in range(420):
            x, y = CX + s * 31 + hedge.uniform(-14, 14), 17 + hedge.uniform(-6, 6)
            if S.inside(offset(line, -.7), x, y) and hedge.random() < .34:
                place(S.plant(hedge.choice(("shrub", "fern", "flower", "flower", "shrub2"))), T(x, y, .5, hedge.random() * 6, hedge.uniform(.7, 1.15)))
        for x, y, h, kind in ((22, 17, 7.5, "krishnachura"), (33, 19, 9, "neem"), (41, 16, 7, "krishnachura")):
            S.tree(kind, h, (CX + s * x, y, .5), x)
        for y in (62, 104, 146, 184):
            S.tree("krishnachura", 8.5, (CX + s * 31, y), y)
    for s in (-1, 1):  # clipped edges along the mirror pool
        for y in np.arange(75, 181, 1.25):
            place(S.plant("fern" if hedge.random() < .7 else "flower"), T(CX + s * 13.4, y, 0, hedge.random() * 6, .7))
        for y in range(20, 190, 17):
            place(S.once("lamp", S.lamp), T(CX + s * 17.2, y, 0, 0 if s < 0 else math.pi))
    for g in plan["ground"]:
        if g["use"] == "running_track":
            S.veil_masts(g["line"], 18).put("SM_magischool_veil_field")
        elif g["use"] == "assembly_ground":
            S.veil_masts(g["line"] * .9 + np.array([CX, 235]) * .1, 8, 9.0).put("SM_magischool_veil_court")
