"""Rajhansa House as a place to walk in: two white wings over a still lake at the end of a long avenue (the shapes of kit_magischool_rajhansa.py, opened up).

  blender -b --factory-startup -P kit_campus_rajhansa.py -- [--only part,part]"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_campus as C  # noqa: E402
import kit_campus_any as A  # noqa: E402
import kit_campus_lalkuthi as Q  # noqa: E402
import kit_campus_rajhansa_b as F  # noqa: E402
import kit_magischool as S  # noqa: E402
import kit_magischool_rajhansa as W  # noqa: E402
import kit_magischool_rooms as R  # noqa: E402
from kit_magischool_lib import TAU, Kit, T, bezier, offset, place, smooth, walk  # noqa: E402

HALF, CX, CY, RAD, Z0 = math.pi / 2, W.CX, W.CY, W.R, W.Z0
SLOTS = {"ms_bronze": "ms_champagne", "ms_gold": "ms_champagne", "ms_terracotta": "ms_white_edge", "ms_terracotta_deep": "ms_white_edge", "ms_ceramic": "ms_white", "ms_ceramic_edge": "ms_white_edge", "ms_cloth_rust": "ms_cloth_navy",
         "ms_paving": "ms_paving_pale", "ms_paving_warm": "ms_paving_cream", "ms_court": "ms_court_navy", "ms_track": "ms_track", "ms_glaze_accent": "ms_white_edge", "ms_lime": "ms_white", "ms_bamboo": "ms_bamboo_pale", "ms_marble": "ms_pearl", "ms_floor": "ms_floor_walnut", "ms_bamboo_v": "ms_wall_navy"}
camp = A.Campus("rajhansa", "rajhansa_house", SLOTS, dict(roof="feather", walls="lotus", back="white", edge="trough", top="ms_white", under="ms_bamboo_pale", fence="white"))
site = camp.site
camp.look.update(lesson="wing", ceiling="feather", board=4)
Q.LAB_BOARD, Q.LAB_PUPILS, Q.hang_work = 5, True, F.works


# ------------------------------------------------------------------ the two wings
class Wing(A.Block):
    """A hall of four floors that narrows to a free white tip; every floor reaches farther than the one below it."""

    def __init__(self, s, kinds):
        self.s_ = s
        a = np.linspace(W.ROOT, W.END[3], 200)
        pts = np.c_[CX + s * RAD * np.cos(np.radians(a)), CY + RAD * np.sin(np.radians(a))]
        whole = math.radians(W.ROOT - W.END[3]) * RAD
        self.whole = whole
        place_ = lambda d: d / whole if s > 0 else 1 - d / whole
        u = lambda q, f: np.clip((q if s > 0 else whole - q) / self.long(f), 0, 1.2)
        rooms = (1.2, 56.5) if s > 0 else (whole - 56.5, whole - 1.2)
        super().__init__(camp, "wing_" + "we"[s > 0], pts if s > 0 else pts[::-1], 19.0, 4, kinds, z0=Z0, stair=place_(13.0), lift_at=place_(24.5), front=lambda q, f: float(W.half(u(q, f))), back=lambda q, f: -float(W.half(u(q, f))),
                         gallery=3.3, roof=None, back_deck=1.5, rail0=True, rooms_to=rooms, foot=.0)
        root = self.l.at(0.0 if s > 0 else self.l.L, 0)
        self.cuts[0].append((*root, 6.6))
        self.cuts[2].append((*root, 2.9))

    def long(self, f):
        return math.radians(W.ROOT - W.END[min(f, 3)]) * RAD

    def span(self, f):
        return (0.0, min(self.l.L, self.long(f))) if self.s_ > 0 else (max(0.0, self.l.L - self.long(f)), self.l.L)

    def column(self, k, p, ang, z, h):
        for d in (-1, 1):       # paired slender stays, a V under each deck
            k.tube([(*p, z), (p[0] + math.cos(ang) * d * 1.25, p[1] + math.sin(ang) * d * 1.25, z + h + .05)], .085, "ms_white_edge", 10, scale=[1.1, .7])


def wings():
    both = []
    for s in (-1, 1):
        kinds = ["medical", "office", "office", "staff", "staff", "class", "main" if s > 0 else "lab"] + (["computer", "seminar", "class"] if s > 0 else ["lab2", "lab2", "lab2"])
        b = Wing(s, kinds)
        both.append(b)
        # the causeway from the shore arrives at the back of the open terrace
        th = math.asin((262 - CY) / 112.0)
        back = np.array([CX + s * 112.0 * math.cos(th), 262.0])
        b.cuts[0].append((*back, 2.7))
        b.build()
        terrace(b, s)
        k = Kit(12 + s)
        u, V = np.linspace(-.02, 1.0, 60), np.linspace(-1, 1, 15)          # the hull, and the coils that hold it over the water
        P = np.stack([np.c_[W.arc(u, W.END[0], s, W.half(u) * v * .98), Z0 - .35 - .62 * (1 - abs(v) ** 2.4) * (1 - .7 * u ** 3)] for v in V])
        k.grid(P if s < 0 else P[::-1], "ms_white")
        for t in np.linspace(.05, .92, 9):
            c, w = W.arc(t, W.END[0], s), float(W.half(t))
            k.lathe([(w * .50, Z0 - .98), (w * .42, Z0 - .92)], "ms_teal", (*c, 0), 40)
            k.lathe([(.55, .1), (.42, Z0 - .9)], "ms_steel", (*c, 0), 16)
        z = Z0 + 4 * A.FH
        k.plate(b.outline(3), z - .40, z, "ms_white", "ms_white_edge", "ms_bamboo_pale", [(0, 0), (0, .6), (-.5, 1)])
        for f in range(5):
            for side in (-1, 1):
                if f < 4:
                    W.feather(k, s, W.END[f], side, Z0 + f * A.FH, (3.2, 4.4, 5.6, 7.2)[f] * (1.0 if side < 0 else .8), 1.09 + .02 * f)
        W.roof(k, s)
        k.put("SM_campus_feathers_" + "we"[s > 0])
        for t in (.1, .3, .5, .7):
            p = W.arc(t, 25, s, -11.5)
            site.lamp(*p, .8, 3600, 3000, 22, cone=58, aim=(*(W.arc(t, 25, s, 0) - p), 14))
    k = S.bridge((231.5, 283.6), (268.5, 283.6), Z0 + 8 - .04, 5.0, .5)
    k.put("SM_campus_swan_bridge")
    Q.walk_way("swan", (231.5, 283.6), (268.5, 283.6), Z0 + 8, 5.0, .5)
    return both


def terrace(b, s):
    """Beyond the last room every floor ends as an open garden over the lake."""
    l, rnd, k = b.l, random.Random(4), Kit(48)
    for f in range(4):
        z = Z0 + f * A.FH
        for d in np.arange(61, b.long(f) * .86, 7.5):
            q = d if s > 0 else l.L - d
            p, ang, w = l.at(q, 0), l.ang(q), b.F(q, f)
            if w < 2.5:
                continue
            p = l.at(q, -w + 1.5)
            if f == 0 and any(math.dist(p, c[:2]) < c[2] + 3 for c in b.cuts[0]):
                continue
            place(S.once("planter", C.planter), T(*p, z, ang, (1.25, 1.1, 1)))
            site.block("terrace", (*p, z + .25), (3.7, 1.0, .5), ang)
            for j in range(6):
                place(C.plant(("shrub", "flower", "gold", "fern", "shrub2", "flower")[(j + f) % 6]), T(p[0] + (j - 2.5) * .55 * math.cos(ang), p[1] + (j - 2.5) * .55 * math.sin(ang), z + .45, j, rnd.uniform(.55, .8)))
            if int(d) % 2:
                C.tree("small", 3.0, (*p, z + .4), int(d))
            i = int(round((d - 61) / 7.5))
            p = l.at(q + 3.6, -.4 if i % 2 == 0 and w > 4.6 else w * .25)
            clear = f or not any(math.dist(p, c[:2]) < c[2] + 3 for c in b.cuts[0])
            if i % 2 == 0 and w > 4.6 and clear:          # a round sofa under a small tree, a rug, and friends beside it
                k.lathe([(3.1, z), (3.1, z + .014), (.001, z + .014)], "ms_drape", (*p, 0), 48)
                k.lathe([(2.96, z + .015), (2.90, z + .018), (2.84, z + .015)], "ms_linen", (*p, 0), 48)
                A.sofa(camp, *p, z, ang, "terrace")
                for j in range(2 + (i // 2 + f) % 2):
                    t = ang + 2.2 + j * .9 + f
                    site.stand.append(site.at(p[0] + 2.75 * math.cos(t), p[1] + 2.75 * math.sin(t), z, t + math.pi) + ["pupil:" + ("talk" if j % 2 == 0 else "stand")])
            elif clear:
                place(S.once("bench", S.bench), T(*p, z, ang, (.8, 1, 1)))
                site.block("terrace", (*p, z + .24), (3.4, .6, .48), ang)
                site.seat(*p, z, ang - HALF)
            site.lamp(*l.at(q, 0), z + 2.9, 1800, 2900, 10)
    k.put("SM_campus_terrace_rugs")


# ------------------------------------------------------------------ lake, island, causeways
def deck(a, b, z, w):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    place(S.bridge(a, b, z, w, .0).mesh("SM_campus_deck"))
    n = np.array([d[1], -d[0]]) * w / 2
    site.floor("deck", np.array([a + n, b + n, b - n, a - n]) if np.cross(np.r_[b - a, 0], np.r_[-n, 0])[2] > 0 else np.array([a - n, b - n, b + n, a + n]), z + .05, thick=.3)
    for e in (-1, 1):
        q = [a + n * e * .97 + d * .5, b + n * e * .97 - d * .5]
        site.wall("deck", q, z, z + 1.3, thick=.1)


def island():
    old = set(bpy.data.objects)
    W.island()
    for ob in set(bpy.data.objects) - old:
        n = ob.data.name
        if any(w in n for w in ("_spire", "landing", "swan", "_deck", "lotus")) and "screen" not in n or n.endswith("_bench"):
            bpy.data.objects.remove(ob)
    S.MESH.pop("spire", None)
    a = np.arange(96) / 96 * TAU
    el = lambda x, y: np.c_[CX + np.cos(a) * x, 235 + np.sin(a) * y]
    site.floor("island", el(46, 29), .62, thick=.6)
    for s in (-1, 1):
        t = np.linspace(-.95, .95, 24)
        o = np.c_[CX + s * 43.5 * np.cos(t), 235 + 26.5 * np.sin(t)]
        n = np.c_[CX + s * (19 + 9 * np.abs(np.sin(t)) ** 1.5), 235 + 24 * np.sin(t)]
        line = np.vstack([o, n[::-1]])
        site.floor("island", line if s > 0 else line[::-1], 1.02, thick=.5)
        for y in (226, 235, 244):
            x = CX + s * (17.4 if y == 235 else 18.6)
            place(S.once("bench", S.bench), T(x, y, .62, -s * HALF))
            site.block("island", (x, y, .86), (.7, 4.3, .48))
            site.seat(x, y, .62, math.pi if s > 0 else 0)
    k = Kit(4)
    k.bar(np.c_[el(45.5, 28.5), np.full(96, .66)], .34, .12, "ms_white_edge", closed=True, bev=.03)
    k.put("SM_campus_island_edge")
    F.swan(camp, CX, 228, .62)
    lake = camp.ground("mirror_lake")
    A.water(camp, lake, still=True, rim="ms_white_edge", avoid=lambda x, y: ((x - CX) / 50) ** 2 + ((y - 235) / 33) ** 2 < 1 or abs(x - CX) < 12 or abs(y - 262) < 7 or abs(math.hypot(x - CX, y - CY) - RAD) < 13 and y > CY)
    k = Kit(34)
    k.plate(np.c_[CX + np.cos(a) * 21, 284 + np.sin(a) * 9.5], .2, Z0 - .006, "ms_marble", "ms_white_edge", "ms_white", [(-.1, 0), (0, .1), (0, .5), (-.6, 1)])
    S.alpona(k, (CX, 284), ((1.4, 8, .6, 2.2, "ms_paving_warm"), (4.1, 16, .75, 2.6, "ms_teal_stone")), Z0 + .002, edge="ms_gold")
    ring = np.c_[CX + np.cos(a) * 20.7, 284 + np.sin(a) * 9.2]
    site.floor("island", np.c_[CX + np.cos(a) * 21, 284 + np.sin(a) * 9.5], Z0, thick=.5)
    site.rail(k, "island", ring, Z0, [(CX + 20.5, 284, 8.6), (CX - 20.5, 284, 8.6), (CX, 274.9, 3.3), (CX, 293.2, 3.3)])
    A.steps(camp, k, CX, 273.0, HALF, 6.2, .56, Z0, "island")
    A.steps(camp, k, CX, 295.1, -HALF, 6.2, .56, Z0, "island")
    A.steps(camp, k, CX, 197.9, HALF, 8.4, .03, .58, "island")
    A.steps(camp, k, CX, 341.3, -HALF, 6.4, .03, .58, "island")
    deck((CX, 199), (CX, 207.5), .55, 8.6)
    deck((CX, 262.3), (CX, 275.5), .55, 6.5)
    deck((CX, 292.5), (CX, 340.1), .55, 6.5)
    for s in (-1, 1):
        x0, x1 = CX + s * 131.2, CX + s * 77.5
        deck((x0, 262), (x1, 262), .55, 4.6)
        A.steps(camp, k, CX + s * 132.5, 262, 0 if s < 0 else math.pi, 4.4, .03, .58, "island")
        A.steps(camp, k, CX + s * 80.2, 262, 0 if s < 0 else math.pi, 4.4, .56, Z0, "island")
        for q in (-.35, .15, .6):
            site.lamp(CX + s * (105 + q * 26), 262 + 1.9, 1.5, 900, 2900, 8)
    k.put("SM_campus_landing")
    A.rim_wall(camp, lake["line"], [(CX, 202, 4.6), (CX, 336, 3.6), (122, 262, 2.6), (378, 262, 2.6)])
    # two round pavilions float on the lake, one before each wing's tip: a place to read over the water
    for s in (-1, 1):
        x, y = CX + s * 106, 217.0
        b = Kit(50)
        b.lathe([(2.4, .05), (5.6, .30), (6.0, .52), (5.9, .60), (.001, .60)], "ms_white_edge", sides=64)
        b.lathe([(5.95, .36), (5.99, .42)], "ms_teal", sides=64)
        b.lathe([(5.5, .601), (.001, .604)], "ms_floor", sides=56)
        U = np.linspace(0, TAU, 65)
        b.shell([[(math.cos(t) * q * 6.4 * (1 + .10 * math.cos(5 * t) * q), math.sin(t) * q * 6.4 * (1 + .10 * math.cos(5 * t) * q), 4.1 + 1.3 * (1 - q * q) + .5 * q ** 5) for t in U] for q in np.linspace(.03, 1, 10)], .14, "ms_white", "ms_bamboo_pale", "ms_white_edge")
        for i in range(5):
            t = TAU * (i + .5) / 5
            b.tube(bezier([(5.1 * math.cos(t), 5.1 * math.sin(t), .6), (4.9 * math.cos(t), 4.9 * math.sin(t), 2.6), (3.2 * math.cos(t), 3.2 * math.sin(t), 4.9)], 12), .10, "ms_white_edge", 10, scale=np.linspace(1.2, .7, 12))
            site.post("island", x + 5.1 * math.cos(t), y + 5.1 * math.sin(t), .14, .6, 3.5)
        b.ball((0, 0, 4.2), .22, "ms_warm_soft")
        place(b.mesh("SM_campus_pavilion"), T(x, y))
        site.floor("island", np.c_[x + np.cos(a) * 6, y + np.sin(a) * 6], .60, thick=.5)
        A.sofa(camp, x, y, .61, HALF if s < 0 else HALF, "island")
        k = Kit(3)
        site.rail(k, "island", np.c_[x + np.cos(a) * 5.7, y + np.sin(a) * 5.7], .6, [(x, y - 5.7, 1.5)], high=.95, guard=1.3)
        k.put("SM_campus_pavilion_rail")
        deck((x, 199.2), (x, y - 5.6), .55, 2.8)
        k = Kit(3)
        A.steps(camp, k, x, 198.1, HALF, 2.6, .03, .58, "island")
        k.put("SM_campus_pavilion_steps")
        site.lamp(x, y, 3.9, 2400, 2900, 12)
        camp.dry.append((x, y, 5.6, 5.6))
    camp.cam("lake", (181, 198.6, 1.75), (268, 252, 11.5), 84)
    camp.cam("court", (236, 211, 2.3), (262, 262, 12), 88)


# ------------------------------------------------------------------ the great library
def library():
    x, y, L, D, z0, n = 250.0, 361.0, 48.0, 26.0, .30, 160
    a = np.arange(n) / n * TAU
    sq = lambda u, v, p: np.c_[x + np.sign(np.cos(a)) * np.abs(np.cos(a)) ** p * u, y + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** p * v]
    wall, hole = sq(L / 2 - 1.9, D / 2 - 1.9, .28), sq(14.0, 4.7, .30)
    with camp.frame(0, 0):
        gaps = A.helix(camp, "library", x - 8.5, y - 4.7 - .14 + .30 + 2.8, -HALF, 3, z0, .30, roof=None, stone=False)
    shelf = S.once("shelf", R.shelf)
    for f in range(4):
        k, g, z, top, zone = Kit(50 + f), Kit(60 + f), z0 + f * 4.0, z0 + f * 4.0 + 3.5, "great_library"
        slab = sq(L / 2 + (.4 if f % 2 else -.2), D / 2 + (.4 if f % 2 else -.2), .30)
        if f == 0:
            k.plate(offset(slab, .8), 0, .15, "ms_paving_dark", "ms_ceramic_edge", "ms_lime")
            k.plate(slab, 0, z, "ms_floor", "ms_ceramic_edge", "ms_lime")
            site.floor(zone, offset(slab, .8), .15)
            site.floor(zone, slab, z)
        else:
            k.plate(slab, z - .5, z, "ms_floor", "ms_ceramic_edge", "ms_bamboo_pale", [(-.1, 0), (.02, .3), (-.1, .8), (-.7, 1)], hole)
            k.bar(np.c_[hole, np.full(n, z - .25)], .16, .56, "ms_ceramic_edge", closed=True, bev=.05)
            k.bar(np.c_[offset(hole, -.10), np.full(n, z - .34)], .03, .04, "ms_warm_soft", closed=True)
            site.floor(zone, slab, z, hole, .45)
            site.rail(k, zone, offset(hole, .14), z, [(gaps[f - 1][0], gaps[f - 1][1], 1.05)])
        doors = [(x, y - D / 2 + 1.9), (x, y + D / 2 - 1.9)] if f == 0 else []
        for run in C.runs(wall, [(*d, 1.25) for d in doors]):
            whole = not doors
            p = run[:-1] if whole else run
            g.band(p, z + .3, top + .5, "ms_glass_line" if f == 1 else "ms_glass", closed=whole)
            k.band(p, z, z + .3, "ms_ceramic_edge", closed=whole, thick=.2)
            for q in (.32, 2.55, 3.44):
                k.bar(np.c_[p, np.full(len(p), z + q)], .09, .09, "ms_bronze", closed=whole)
            for e, ang, _ in walk(p, 1.5, whole):
                k.box((*e, z + 1.9), (.06, .16, 3.2), "ms_bronze", ang, .012)
            site.wall(zone, p, z, top, whole)
        for d in doors:
            C.portal(k, *d, z, 0, top=3.5)
            site.wall(zone, [(d[0] - 1.3, d[1]), (d[0] + 1.3, d[1])], z + 2.5, top)
        for p, ang, s in walk(offset(slab, -.45), 1.15, True):        # white blades, deep and shallow, like the barbs of a feather
            if f or min(math.dist(p, d) for d in doors) > 3.4:
                k.box((*p, z + 1.77), (.07, .36 + .34 * math.sin(s * 38 + f) ** 2, 3.5), "ms_white_edge", ang + .3 * math.sin(s * 19), .02)
        near = lambda p, r: any(math.dist(p, d) < r for d in doors) or f and math.dist(p, gaps[f - 1][:2]) < 2.6
        for p, ang, s in walk(offset(wall, -.55), 2.7, True):         # books along the glass, windows between
            if int(s * 200) % 4 and not near(p, 2.8):
                place(shelf, T(*p, z, ang, (.98, 1, .95)))
                site.block(zone, (*p, z + 1.2), (2.4, .5, 2.4), ang)
        i = 0
        for s in (-1, 1):
            for u in np.arange(-19, 19.5, 3.2):
                p = (x + u, y + s * 8.1)
                if near(p, 4.6) or abs(u) > 17:
                    continue
                i += 1
                if i % 3 == 0:                # a stack across the gallery, books on both faces
                    for e in (-1, 1):
                        place(shelf, T(p[0] + e * .19, p[1], z, e * HALF, (.9, 1, .80)))
                    site.block(zone, (*p, z + 1), (.8, 2.3, 2.0))
                    continue
                place(S.once("read_table", A.read_table), T(*p, z, 0))
                site.block(zone, (*p, z + .38), (1.9, 1.0, .76))
                for q, w in ((-.5, .85), (.5, .85), (-.5, -.85), (.5, -.85)):
                    place(S.once("chair", R.chair), T(p[0] + q, p[1] + w, z, math.pi if w > 0 else 0))
                    if (i + int(q * 2)) % 2:
                        site.seat(p[0] + q, p[1] + w, z, -HALF if w > 0 else HALF)
        for e in (-1, 1):                     # round corners for quiet talk at both ends
            p = (x + e * 18.0, y)
            if f % 2 == 0:
                A.sofa(camp, *p, z, 0 if e < 0 else math.pi, zone)
            else:
                place(S.once("globe", Q.globe), T(*p, z, 0, 1.7))
                site.post(zone, *p, .7, z, z + 2)
            site.lamp(*p, z + 3.0, 3600, 3000, 11, "always")
            for u in (-9, 3, 12):
                site.lamp(x + u, y + e * 8.2, z + 3.0, 3600, 3100, 11, "always", shadow=f == 0 and u == 3 and e > 0)
        rim, far = offset(hole, .5), offset(wall, -.5)            # fine ribs run from the great opening to the glass, a small lamp on every third
        for i in range(0, n, 4):
            e, o = rim[i], far[i]
            if np.linalg.norm(o - e) > 2:
                k.bar([(*(e + (o - e) * t), top - .07 - .05 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 8)], .07, .20, "ms_timber_dark", bev=.01)
                if i % 12 == 0:
                    c = e + (o - e) * .55
                    k.tube([(*c, top - .1), (*c, top - .62)], .008, "ms_bronze", 4)
                    k.lathe([(.03, .16), (.20, 0), (.18, 0), (.02, .14)], "ms_bronze", (*c, top - .78), 20)
                    k.lathe([(.16, .02), (.001, .03)], "ms_warm", (*c, top - .78), 16)
        for q in (7.6, 9.6):
            k.bar(np.c_[sq(14 + q - 4.7, q, .3), np.full(n, top - .02)], .14, .05, "ms_day", closed=True)
        g.put(f"SM_campus_great_library_panes_{f}")
        k.put(f"SM_campus_great_library_{f}")
    k = Kit(70)
    k.plate(sq(3.6, 3.2, .6) + (7.5, 0), z0, z0 + .5, "ms_soil", "ms_white_edge", "ms_lime", [(-.10, .10), (-.08, 0), (0, 0), (.02, .15), (-.10, .95), (-.10, 1)])
    site.floor("great_library", sq(3.6, 3.2, .6) + (7.5, 0), z0 + .5, thick=.5)
    C.tree("rain_tree", 8.2, (x + 7.5, y, z0 + .45), 5)
    for i in range(34):
        b, r = i * 2.4, .8 + 2.1 * ((i * .37) % 1)
        place(C.plant(("fern", "gold", "flower", "shrub2")[i % 4]), T(x + 7.5 + math.cos(b) * r, y + math.sin(b) * r, z0 + .46, b, .55))
    top = A.ROOFS["feather"](k, lambda s, d, h: (x + s, y + d, h), L, D, z0 + 16.1, "ms_white", "ms_bamboo_pale")
    g = Kit(71)
    for run in (offset(wall, .0),):
        g.grid([[(*p, z0 + 15.4) for p in np.vstack([run, run[:1]])], [(*p, max(z0 + 15.5, top(p[0] - x, p[1] - y))) for p in np.vstack([run, run[:1]])]], "ms_glass")
    g.put("SM_campus_great_library_crown")
    k.put("SM_campus_great_library_roof")
    site.door(camp.door("library_south"), x, y - D / 2 + 1.9, z0, 0)
    site.door(camp.door("library_north"), x, y + D / 2 - 1.9, z0, 0)
    site.look(x, y, z0 + 8, (L / 2 - 2, D / 2 - 2, 8.4), 0, (8.3, 11.0, .3))
    for i in range(6):
        site.mover(S.once("carrier", R.carrier), x, y, 3.4 + i * 1.9, "circle", 0, 1.25, radius=2.6 + (i % 2) * .6, speed=.7 + .2 * (i % 3), lift=.12, phase=i * .9)
    camp.shelter(x, y, L - 3, D - 3)
    camp.keep.append((x, y, 14))
    site.stand.append(site.at(x + 3, y - 8.9, z0, HALF) + ["librarian"])
    site.walks.append(dict(name="library", body="pupil", at=[site.at(x + math.copysign(abs(math.cos(t)) ** .4 * 15.4, math.cos(t)), y + math.copysign(abs(math.sin(t)) ** .4 * 5.7, math.sin(t)), 0)[:2] for t in np.linspace(0, TAU, 33)], z=30))
    camp.cam("library", (x - 15.5, y - 6.2, 1.95), (x + 6, y + 1.5, 5.2), 94)
    camp.cam("library_upper", (x + 15.6, y + 6.0, 9.9), (x - 6, y - 2.5, 6.6), 92)


# ------------------------------------------------------------------ the arena's jewel, the water hall, the stables
def jewel():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    k, r, gx, gy = Kit(44), random.Random(3), 357.0, 167.0
    M = {v.index: np.array((gx + v.co.x * 43 * (1 + r.uniform(-.03, .03)), gy + v.co.y * 31.5 * (1 + r.uniform(-.03, .03)), max(.05, v.co.z * 27.5 * (1 + r.uniform(-.04, .04))))) for v in bm.verts}
    way = lambda c: abs(c[0] - gx) < 21 and abs(c[1] - gy) > 14 and c[2] < 5.4
    open_ = set()
    for f in bm.faces:
        if f.calc_center_median().z < .02:
            continue
        P = [M[v.index] for v in f.verts]
        if way(np.mean(P, 0)):
            open_.add(f.index)
            continue
        k.add(P, [[0, 1, 2]], "ms_glass_dense" if r.random() < .7 else "ms_glass_line")
    for e in bm.edges:
        a, b = (M[v.index] for v in e.verts)
        if (a[2] > .2 or b[2] > .2) and not (all(f.index in open_ or f.calc_center_median().z < .02 for f in e.link_faces) and min(a[2], b[2]) < 1):
            k.tube([a, b], .13, "ms_gold", 6)
    bm.free()
    k.put("SM_campus_jewel", sharp=5)
    for s in (-1, 1):
        t = np.linspace(-.95, .95, 30)
        site.wall("jewel", np.c_[gx + s * 42 * np.cos(t), gy + 30.5 * np.sin(t)], 0, 3.5)
        g = Kit(3)
        o, i = np.c_[gx + s * 40.5 * np.cos(t * .8), gy + 29 * np.sin(t * .8)], np.c_[gx + s * 36.6 * np.cos(t * .8), gy + 25.5 * np.sin(t * .8)]
        line = np.vstack([o, i[::-1]])
        line = line if s > 0 else line[::-1]
        g.plate(line, 0, .45, "ms_turf", "ms_white_edge", "ms_lime")
        g.put("SM_campus_jewel_bed")
        rr = random.Random(7)
        for _ in range(60):
            q = rr.uniform(-.72, .72)
            d = rr.uniform(37.5, 39.7) / 40.5
            place(C.plant(rr.choice(("shrub", "fern", "palm", "flower", "gold"))), T(gx + s * 40.5 * d * math.cos(q), gy + 29 * d * math.sin(q), .42, q * 9, rr.uniform(.7, 1.1)))
        for q in (-.5, .2, .6):
            site.lamp(gx + s * 37 * math.cos(q), gy + 27 * math.sin(q), 1.0, 5200, 3600, 20)
    camp.dry.append((gx, gy, 38, 26))
    camp.cam("jewel", (306, 141, 1.75), (352, 164, 8.5), 84)


def water_hall():
    """The aquatic centre: the swimming garden under white ribs and glass, open to the air at both ends."""
    g = camp.ground("swimming_pool")
    A.pool(camp, dict(size=(64, 38), at=g["at"], turn=0))
    x, y = g["at"]
    k, n = Kit(45), 7
    t = np.linspace(0, math.pi, 41)
    for i in range(n):
        c = x - 30 + 60 * i / (n - 1)
        wide = 3.4
        hi = 12.5 + 1.8 * math.sin(math.pi * i / (n - 1)) + (.7 if i % 2 else 0)
        P = [[(c + v * wide * (.35 + .65 * math.sin(a)) + 1.5 * math.sin(a), y - 24.0 * math.cos(a) * (1 + .0 * i), .3 + hi * math.sin(a) ** .86 - .35 * v * v) for a in t] for v in np.linspace(-1, 1, 9)]
        k.shell(P, .24, "ms_white", "ms_bamboo_pale", "ms_white_edge")
        k.sweep(np.array(P[4]) + (0, 0, .12), np.array([(-.07, -.05), (.07, -.05), (.05, .08), (-.05, .08)]), "ms_gold")
        for s in (-1, 1):
            k.lathe([(1.5, 0), (1.5, .35), (1.0, .7)], "ms_marble", (c, y + s * 24.0, 0), 32)
            site.post("aqua", c, y + s * 24.0, 1.4, 0, 3.5)
            site.lamp(c, y + s * 20.5, 1.5, 3000, 3000, 15, cone=60, aim=(0, -s * .5, 1))
        if i < n - 1:
            G = [[(c + u * 10 + 1.5 * math.sin(a), y - 23.4 * math.cos(a), .2 + (hi - .9) * math.sin(a) ** .86) for a in t[5:-5]] for u in np.linspace(.12, .88, 4)]
            k.grid(G, "ms_glass_line")
    k.put("SM_campus_aquatic_roof")
    camp.dry.append((x, y, 32, 21))
    camp.cam("aquatic", (93.5, 150.5, 2.9), (132, 170, 4.4), 90)


def riding():
    for g in camp.plan["ground"]:
        L, D = A.size_of(g)
        x, y = g["at"]
        box = lambda m: np.array([(x - L / 2 + m, y - D / 2 + m), (x + L / 2 - m, y - D / 2 + m), (x + L / 2 - m, y + D / 2 - m), (x - L / 2 + m, y + D / 2 - m)])
        if g["use"] == "riding_ground":
            k = Kit(3)
            k.flat(box(0), .03, "ms_sand")
            for run in C.runs(box(.2), [(x + L / 2, y - D / 4, 3)]):
                for z in (.55, 1.05):
                    k.tube(np.c_[run, np.full(len(run), z)], .05, "ms_white_edge", 8)
                for p, _, _ in walk(run, 3.0):
                    k.tube([(*p, 0), (*p, 1.15)], .06, "ms_white_edge", 8)
                site.wall("sport", run, 0, 1.3)
            for i, (u, v) in enumerate(((-30, 8), (-14, -9), (4, 10), (22, -6), (34, 9))):       # jumps
                for z in (.4, .7, 1.0)[:2 + i % 2]:
                    k.tube([(x + u, y + v - 1.9, z), (x + u, y + v + 1.9, z)], .05, ("ms_line", "ms_cloth_navy", "ms_ochre")[i % 3], 8)
                for s in (-1, 1):
                    k.box((x + u, y + v + s * 2.1, .65), (.5, .12, 1.3), "ms_white_edge", bev=.04)
                site.block("sport", (x + u, y + v, .5), (.3, 4.4, 1.0))
            k.put("SM_campus_riding")
        elif g["use"] == "hockey_ground":
            k = Kit(3)
            k.flat(box(0), .04, "ms_court")
            rule = lambda q, c=False: k.bar(np.c_[np.array(q, float), np.full(len(q), .046)], .08, .01, "ms_line", closed=c, bev=.002)
            rule(box(3.5), True)
            for u in (-.25, 0, .25):
                rule([(x + u * (L - 7), y - D / 2 + 3.5), (x + u * (L - 7), y + D / 2 - 3.5)])
            for s in (-1, 1):
                t = np.linspace(-HALF, HALF, 31)
                rule(np.c_[x + s * (L / 2 - 3.5) - s * np.cos(t) * 14.6, y + np.sin(t) * 14.6])
                place(S.once("goal_small", lambda: C.goal(3.66, 2.14, 1.2)), T(x + s * (L / 2 - 3.5), y, .04, -s * HALF))
                site.wall("sport", [(x + s * (L / 2 - 2.4), y - 1.8), (x + s * (L / 2 - 2.4), y + 1.8)], 0, 1)
            k.put("SM_campus_hockey")
    for w in camp.wings("stable"):
        with camp.frame(*w["at"]):
            C.hall(site, "stable", 0, 0, w["L"], w["D"], 8, [(-1, 0, None, "The stables are quiet: the horses have been fed and the groom is out."), (1, 0, None, "The stables are quiet: the horses have been fed and the groom is out.")], "kantha")


def terraces():
    """Three steps of flowers and clipped green on both shores, with a seat in front of each."""
    r = random.Random(12)
    for s in (-1, 1):
        for y in (214, 240, 284, 310):
            x = CX + s * 137.5
            k = Kit(6)
            for j in range(3):
                q = np.array([(x - 2.6, y - 9 + j * 1.2), (x + 2.6, y - 9 + j * 1.2), (x + 2.6, y + 9 - j * 1.2), (x - 2.6, y + 9 - j * 1.2)])
                e = np.array([(s * j * 1.55, 0)])
                q = np.clip(q + e, [min(x - 2.6, x + 2.6), -1e9], [max(x - 2.6, x + 2.6), 1e9])
                h = .40 * (j + 1)
                k.plate(q, 0, h, "ms_turf", "ms_white_edge", "ms_white", [(-.08, .03), (-.06, 0), (0, 0), (0, 1)])
                site.floor("terrace", q, h - .02, thick=h)
                for _ in range(22):
                    u, v = x - s * 2.6 + s * (j * 1.55 + r.uniform(.3, 1.2)), y + r.uniform(-8 + j * 1.2, 8 - j * 1.2)
                    place(C.plant(r.choice(("flower", "flower", "shrub", "fern", "gold", "shrub2"))), T(u, v, h - .05, r.random() * 6, r.uniform(.5, .85)))
            k.bar([(x - s * 2.72, y - 8.6, .08), (x - s * 2.72, y + 8.6, .08)], .03, .03, "ms_warm_soft")
            k.put("SM_campus_garden_terrace")
            C.tree("krishnachura" if y % 4 else "neem", 7.5, (x + s * 1.6, y, 1.1), y)
            camp.keep.append((x, y, 4))


def approach():
    """The gate, the avenue with its mirror pool, clipped edges and raised gardens under the white wings."""
    W.gate(25.0)
    for s in (-1, 1):
        site.post("gate", CX + s * 24, 29, 1.9, 0, 3)
        site.wall("gate", [(CX + s * 25, 1.0), (CX + s * 53.5, 1.0)], 0, 3.2, thick=.7)
        site.lamp(CX + s * 27, 33, 1.2, 5200, 3000, 24, cone=55, aim=(-s * .25, -.1, 1))
        site.lamp(CX + s * 15, 33, 9.5, 3200, 3000, 16, cone=60)
    A.fence(camp, "white", (250, 0), 53.0, 0, 53.0)
    A.street(camp, (250, 0), 0, 320)
    pond = camp.ground("pond")
    A.water(camp, pond, still=True, pads=False, rim="ms_white_edge")
    A.rim_wall(camp, pond["line"])
    k = Kit(61)
    S.alpona(k, (CX, 21), ((2.6, 8, 1.0, 3.0, "ms_paving_warm"), (6.2, 16, 1.15, 3.6, "ms_teal_stone"), (10.4, 26, 1.2, 4.0, "ms_paving_warm")), edge="ms_gold", z=.068)
    for i in range(7):                          # low rings of water rise along the middle of the pool
        y = 84 + i * 14.6
        k.lathe([(1.15, .20), (1.25, .30), (1.15, .36), (1.0, .30)], "ms_white_edge", (CX, y, 0), 40)
        for j in range(9):
            b = TAU * j / 9
            k.tube(bezier([(CX + math.cos(b) * 1.05, y + math.sin(b) * 1.05, .3), (CX + math.cos(b) * .8, y + math.sin(b) * .8, 2.3), (CX + math.cos(b) * .12, y + math.sin(b) * .12, .5)], 12), .022, "ms_glass_dense", 5)
        site.lamp(CX, y, .6, 900, 5200, 6)
    k.put("SM_campus_alpona")
    hedge = random.Random(3)
    for s in (-1, 1):
        k = Kit()
        t = np.linspace(0, TAU, 41)[:-1]
        line = np.c_[CX + s * 31 + np.cos(t) * 13.5, 17 + np.sin(t) * (5.6 + 1.2 * np.cos(2 * t))]
        k.plate(line, 0, .55, "ms_turf", "ms_white_edge", "ms_white", [(-.1, 0), (0, .15), (0, 1)])
        k.put("SM_campus_gate_bed")
        site.floor("gate", line, .53, thick=.5)
        for _ in range(420):
            x, y = CX + s * 31 + hedge.uniform(-14, 14), 17 + hedge.uniform(-6, 6)
            if S.inside(offset(line, -.7), x, y) and hedge.random() < .30:
                place(C.plant(hedge.choice(("shrub", "fern", "flower", "flower", "shrub2"))), T(x, y, .5, hedge.random() * 6, hedge.uniform(.7, 1.15)))
        for x, y, h, kind in ((24, 17, 7.5, "krishnachura"), (34, 19, 9, "neem"), (41, 16, 7, "krishnachura")):
            C.tree(kind, h, (CX + s * x, y, .5), x)
        for y in (62, 104, 146, 184):
            C.tree("krishnachura", 8.5, (CX + s * 31, y), y)
        for y in np.arange(75, 181, 1.25):
            place(C.plant("fern" if hedge.random() < .7 else "flower"), T(CX + s * 13.0, y, 0, hedge.random() * 6, .7))
        for y in range(28, 190, 17):
            place(S.once("lamp", S.lamp), T(CX + s * 20.2, y, 0, 0 if s > 0 else math.pi))
            site.post("ground", CX + s * 20.2, y, .1, 0, 3)
            site.lamp(CX + s * 19.3, y, 3.5, 2600, 2900, 12)
        for y in (88, 122, 156):
            x = CX + s * 20.0
            place(S.once("bench", S.bench), T(x, y + 5, .02, -s * HALF))
            site.block("gate", (x, y + 5, .25), (.7, 4.3, .48))
            site.seat(x, y + 5, .02, math.pi if s > 0 else 0)
    for i, (x, y, a) in enumerate(((225, 66, HALF), (275, 120, -HALF), (36, 212, 0), (24, 206, 0))):
        if x > 200:
            site.mover(S.once("pod", S.pod), x, 126, .22, "line", HALF if x < 250 else -HALF, 1.0, radius=60, speed=3.2, phase=i * .4)
    for i, t in enumerate(t for t in camp.plan["tree"] if t["kind"] == "debdaru" and 9 < abs(t["at"][0] - CX) < 45):
        C.tree("debdaru", 5.6, t["at"], i)        # kept low: the wings must show over them
    camp.cam("avenue", (239.6, 69, 1.7), (256, 240, 13), 64)


def main():
    wings()
    island()
    library()
    plain = F.soft_halls(camp)
    camp.halls(kinds=dict(practice_hall="flat"))
    C.hall = plain
    F.theatre_more(camp)
    F.practice_class(camp)
    F.company(camp)
    F.reading_hall(camp)
    F.games(camp)
    jewel()
    water_hall()
    w = camp.wings("arts_house")[0]
    x, y = w["at"]
    A.Block(camp, "arts_house", [(x - w["L"] / 2, y), (x + w["L"] / 2, y)], w["D"], 2, ["art", "music", "art", "music", "art", "art", "music", "art", "music", "studio"], stair=.5, bay=10).build()
    for i in (1, 2, 3, 4):
        camp.homes(f"house_{i}")
    riding()
    terraces()
    approach()
    A.grounds(camp, skip=("assembly_ground", "mirror_lake", "pond", "pond_lawn"))
    F.grandstand(camp)
    A.sport(camp)
    A.pod_stop(camp)
    veil = camp.ground("assembly_ground")
    S.veil_masts(veil["line"] * .9 + np.array([CX, 235]) * .1, 8, 9.0).put("SM_campus_veil_masts_court")
    Q.veil(CX, 235, 47, 31, 9.6, "court", False)
    camp.veils.append((CX, 235, 44, 28))
    A.extras(camp, boards=((238, 52, .5), (262, 52, -.5), (236, 190, .4), (264, 190, -.4), (228, 343, 0), (272, 343, 0)), taps=((112, 190, 0), (388, 190, 0), (245, 389, math.pi)), racks=((30, 226, 0), (36, 226, 0)), flag=(250, 62.5))
    F.gardens(camp)
    A.planting(camp, trees=90, share=.40, keep=lambda t: not t["great"] and not (t["kind"] == "debdaru" and abs(t["at"][0] - CX) < 45) and not (abs(t["at"][0] - 128) < 36 and abs(t["at"][1] - 165) < 28))
    A.lamps(camp, skip=lambda x, y: abs(x - CX) < 23 and y < 192)
    camp.look["drones"] = ((250, 235, 14, 30), (250, 90, 10, 24), (150, 165, 12, 30), (340, 330, 12, 34), (110, 80, 13, 50))
    A.life(camp, crowd=((244, 31, 3), (263, 38, 3), (238, 193.5, 3), (262, 214, 3), (240, 246, 2), (246.5, 284, 3), (254, 281, 2), (300, 193, 2), (178.3, 342.6, 3), (314.3, 342.6, 3), (246.6, 345, 2), (339.6, 146.4, 2), (70, 204, 2), (150, 419, 3)))
    camp.cam("wing_tip", (160, 258.5, 9.9), (236, 262, 10.5), 88)
    camp.cam("above", (226, -58, 96), (252, 205, 0), 62)
    camp.cam("houses", (82, 300, 1.7), (40, 318, 5), 84)
    for i in range(len(site.cams)):                      # the picture of the gate stands a little back: the avenue is long
        if site.cams[i][0] == "gate":
            site.cams[i] = ["gate", 247.5, -11.6, 1.65, 250, 120, 21, 88]
        if site.cams[i][0] == "courts":
            site.cams[i] = ["courts", 400.5, 148.5, 1.75, 440, 172, 1.4, 82]
    for look in site.looks:                              # glass rooms in full sun: the eye closes enough to see the wood
        look["ev"] = (look["ev"][0] + .4, 13.2, -.15)
    F.full_house(camp)
    F.edge_of_the_city(camp)
    camp.finish(A.only(), city=False)


if __name__ == "__main__":
    main()
