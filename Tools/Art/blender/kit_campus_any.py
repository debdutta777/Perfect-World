"""What every campus of 2042 is built from after Lalkuthi: open buildings on a straight or curved line, round houses, halls with a roof of their own,
grounds, gates, water, sport, lamps and life, all at the places of the core's campus plan.

A school's script (kit_campus_rajhansa.py, kit_campus_schools.py) makes one `Campus`, adds its buildings and calls `finish`. Metres, X east, Y north.
The rooms of Lalkuthi (kit_campus_lalkuthi.py) are used again where they suit; `frame` moves them to their place in another school."""
import contextlib
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_campus as C  # noqa: E402
import kit_campus_lalkuthi as Q  # noqa: E402
import kit_magischool as S  # noqa: E402
import kit_magischool_rooms as R  # noqa: E402
from kit_magischool_lib import TAU, Kit, T, bezier, offset, place, smooth, walk  # noqa: E402

PLANS = "D:/PWWork/schools/s2/plans.tsv"
FBX = "D:/PWWork/artlab/fbx"
MARKS = os.path.join(HERE, "..", "landmarks")
SOLIDS = "D:/PWWork/schools/campus"
HALF = math.pi / 2
FH = 4.0
WHY = {"class": ("Class {c}, room {n}", ("Class IX is out on the field.", "Class X is at assembly.", "Class XI meets in the open room.", "Class XII is in its study hour.")),
       "art": ("Art room {n}", ("The art rooms open after the first bell.",)), "music": ("Music room {n}", ("Somebody is practising; please wait outside.",)),
       "office": ("Office {n}", ("The office opens at ten.",)), "staff": ("Staff room {n}", ("For teachers.",)), "computer": ("Computer room {n}", ("A teacher opens the computer rooms.",)),
       "medical": ("Medical room", ("The nurse is on her round. In an emergency, press the light beside the door.",)), "library": ("Library", ("The library opens at ten.",)),
       "lab2": ("Laboratory {n}", ("A teacher opens the laboratories.",)), "seminar": ("Seminar room {n}", ("A seminar is being prepared.",)), "studio": ("Studio {n}", ("The studios open after the first bell.",))}


# ------------------------------------------------------------------ one school
class Campus:
    def __init__(self, key, folder, slots=None, style=None):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        S.HOME[0] = None
        self.key, self.slots, self.site = key, slots or {}, C.Site()
        self.style = dict(walls="lotus", roof=None, back="fin", edge="trough", fence="lotus", top="ms_ceramic", under="ms_bamboo")
        self.style.update(style or {})
        self.plan = S.read_plan(PLANS, folder)
        if self.plan["boundary"] is None:
            raise SystemExit(f"the plan has no {folder}")
        self.site.cams, self.dry, self.keep, self.veils, self.look = [], [], [], [], {}
        self.folder, self.start, self.decks = folder, None, {}
        Q.site = self.site
        plain = C.__dict__.setdefault("plain_hall", C.hall)
        st = self.style

        def hall(site, name, cx, cy, L, D, H, doors, walls="lotus", top="ms_ceramic", low="ms_bamboo_v", inner=None, roof=None):
            return plain(site, name, cx, cy, L, D, H, doors, st["walls"] if walls != "fins" else walls, st["top"] if top == "ms_ceramic" else top, low, inner, roof or self.hall_roof())
        C.hall = hall

    def hall_roof(self, kind=None):
        kind = kind or self.style["roof"]
        if kind is None:
            return None

        def put(k, L, D, z, top="ms_ceramic"):
            e = z + 1.95
            h = ROOFS[kind](k, lambda s, d, q: (s, d, q), L, D, e, top if top != "ms_ceramic" else self.style["top"], self.style["under"])
            wx, wy = L / 2 - .9, D / 2 - .9
            for s in (-1, 1):          # glass closes the space between walls and roof
                for line in ([(s * wx, y) for y in np.linspace(-wy, wy, 41)], [(x, s * wy) for x in np.linspace(-wx, wx, 61)]):
                    k.grid([[(x, y, e - .3) for x, y in line], [(x, y, max(e - .25, h(x, y) + .05)) for x, y in line]], "ms_glass")
        return put

    # ---- places
    def ground(self, ident):
        return next(g for g in self.plan["ground"] if g["id"] == ident)

    def wings(self, ident):
        return [w for w in self.plan["wing"] if w["id"] == ident or w["id"].startswith(ident + ".") or w["id"].startswith(ident + "#")]

    def door(self, suffix):
        return f"door.{self.key}.{suffix}"

    def cam(self, name, place_, look, fov=84):
        self.site.cams.append([name, *place_, *look, fov])

    @contextlib.contextmanager
    def frame(self, x, y, turn=0.0, about=(0.0, 0.0), sx=1.0, sy=1.0, ids=None, rise=0.0):
        """What is built inside moves: `about` goes to (x, y), turned and stretched. ids: a word in door ids that gets replaced."""
        s = self.site
        M = T(x, y, rise, turn) @ Matrix.Diagonal((sx, sy, 1, 1)) @ Matrix.Translation((-about[0], -about[1], 0))
        N = np.array(M)
        lists = ("doors", "locked", "lights", "looks", "movers", "lifts", "sit", "stand", "walks", "cams")
        old, count = set(bpy.data.objects), {n: len(getattr(s, n)) for n in lists}
        zones = {n: len(k.v) for n, k in s.solid.items()}
        yield
        bpy.context.view_layer.update()
        common = set(S.MESH.values())
        for ob in set(bpy.data.objects) - old:
            if ob.type != "MESH":
                continue
            if ob.data in common:
                p, q, z = ob.matrix_world.decompose()
                ob.matrix_world = Matrix.Translation(M @ p) @ Matrix.Rotation(turn, 4, "Z") @ q.to_matrix().to_4x4() @ Matrix.Diagonal((*z, 1))
            else:
                ob.matrix_world = M @ ob.matrix_world
        for n, k in s.solid.items():
            for i in range(zones.get(n, 0), len(k.v)):
                k.v[i] = k.v[i] @ N[:3, :3].T + N[:3, 3]

        def point(a):
            p = N @ np.array([a[0] / 100, -a[1] / 100, (a[2] / 100 if len(a) > 2 else 0), 1.0])
            return [round(p[0] * 100, 2), round(-p[1] * 100, 2), round(p[2] * 100, 2)]
        spun = lambda a: [*point(a), round(a[3] - math.degrees(turn), 3), *a[4:]]
        c_, s_ = math.cos(turn), math.sin(turn)
        for n in lists:
            rows = getattr(s, n)
            for i in range(count[n], len(rows)):
                r = rows[i]
                if n in ("sit", "stand"):
                    rows[i] = spun(r)
                elif n == "cams":
                    a, b = N @ np.array([*r[1:4], 1]), N @ np.array([*r[4:7], 1])
                    rows[i] = [r[0], *a[:3], *b[:3], r[7]]
                elif n == "walks":
                    r["at"] = [point(p)[:2] for p in r["at"]]
                    r["z"] += round(rise * 100)
                else:
                    r["at"] = spun(r["at"]) if len(r["at"]) > 3 else point(r["at"])
                    if n == "lights":
                        x_, y_, z_ = r["aim"]
                        r["aim"] = [x_ * c_ + y_ * s_, -x_ * s_ + y_ * c_, z_]
                    elif n == "looks":
                        r["half"] = [r["half"][0] * sx, r["half"][1] * sy, r["half"][2]]
                    elif n == "lifts":
                        r["gate"] = point(r["gate"])[:2]
                        r["stops"] = [v + rise * 100 for v in r["stops"]]
                    elif n == "doors" and ids:
                        r["id"] = r["id"].replace(*ids)

    # ---- the halls that every school has
    def halls(self, library=False, kinds=None):
        """The big rooms at their planned places, with the furniture of the first campus."""
        ids = (".lalkuthi.", f".{self.key}.")
        kinds = kinds or {}
        old = dict(self.style)
        for name, make, about, cams in (("auditorium", Q.assembly, (36, 75), (("assembly", (55, 78, 1.8), (18, 74.5, 3.6), 84),)),
                                        ("canteen", Q.canteen, (36, 116), (("dining", (19, 110.5, 1.75), (48, 118.5, 1.6), 88),)),
                                        ("sports_hall", Q.sports, (266, 79), (("sports_hall", (241, 64, 1.8), (276, 86, 3.4), 88),)),
                                        ("practice_hall", Q.arena, (35, 157), (("arena", (13.5, 146.5, 6.4), (42, 160, 1.2), 88),))):
            for w in self.wings(name):
                size = dict(auditorium=(44, 30), canteen=(w["L"], w["D"]), sports_hall=(56, 38), practice_hall=(54, 34))[name]
                self.style["roof"] = kinds.get(name, old["roof"])
                with self.frame(*w["at"], math.radians(w["turn"]), about, ids=ids):
                    make(*(size if name == "canteen" else ()))
                    for c in cams:
                        self.cam(*c)
                self.style["roof"] = old["roof"]
                self.shelter(*w["at"], *size, math.radians(w["turn"]))
        for name, inner, msg in (("workshop", making, "The rune workshop opens with a teacher."), ("glasshouse", growing, "The glasshouse is warm and shut: the seedlings are asleep.")):
            for w in self.wings(name):
                self.style["roof"] = kinds.get(name, old["roof"] if name == "workshop" else "vault")
                with self.frame(*w["at"], math.radians(w["turn"])):
                    C.hall(self.site, name, 0, 0, w["L"], w["D"], 9, [(-1, 0, None, msg), (1, 0, None, msg)], "fins", top="ms_glass_dense" if name == "glasshouse" else "ms_ceramic", inner=lambda k: inner(k, w["L"], w["D"]))
                self.style["roof"] = old["roof"]
                self.shelter(*w["at"], w["L"], w["D"], math.radians(w["turn"]))

    def round_library(self, x, y, turn=0.0, s=1.0):
        with self.frame(x, y, turn, (150, 202), s, s, ids=(".lalkuthi.", f".{self.key}.")):
            Q.library(False)
            self.cam("library", (141, 189.5, 1.95), (152, 205, 6.4), 94)
        self.shelter(x, y, 34 * s, 34 * s, 0)
        self.keep.append((x, y, 22 * s))

    def homes(self, *names, floors=None, style=None, bow=2.0):
        """Hostels: closed houses with lit, planted decks."""
        for name in names:
            for w in self.wings(name):
                k, more, turn = Kit(81), [], math.radians(w["turn"])
                L_, D_ = w["L"], w["D"]
                line = S.rot(np.c_[np.linspace(-L_ / 2 + 2, L_ / 2 - 2, 40), bow * np.sin(np.linspace(0, math.pi, 40)) - bow / 2], turn) + w["at"]
                fl = floors or w["floors"]
                S.decks(k, line, D_ - 1, fl, [(0, 1)] * fl, setback=1.1, plants=more, inset=2.0, fins="ms_terracotta")
                n = w["id"].replace(".", "_").replace("#", "_")
                k.put("SM_campus_home_" + n)
                top = Kit(82)
                X = lambda s, d, z: (*(S.rot([(s, d)], turn)[0] + w["at"]), z)
                (ROOFS[self.style["roof"]](top, X, L_ - 4, D_ - 1, .35 + fl * 4 + 2.9, self.style["top"], self.style["under"]) if self.style["roof"] else S.leaf_roof(top, L_ - 4, D_ - 1, .35 + fl * 4 + 2.6, top=self.style["top"]))
                for p in np.linspace(-L_ / 2 + 5, L_ / 2 - 5, max(3, int(L_ / 9))):
                    for d in (-.26, .26):
                        a = X(p, D_ * d, 0)
                        top.tube([(a[0], a[1], .35 + fl * 4), (a[0], a[1], .35 + fl * 4 + 3.2)], .10, "ms_bronze", 8)
                top.put("SM_campus_home_roof_" + n, T(*w["at"], 0, turn) if not self.style["roof"] else None)
                for i, (p, g) in enumerate(more):
                    place(C.plant(("shrub", "fern", "flower")[i % 3]), T(*p, i * 1.7, .85))
                ring = np.vstack([offset(line, D_ / 2, False), offset(line, -D_ / 2, False)[::-1]])
                self.site.wall("homes", offset(ring, .3), 0, 5, True)
                a = X(0, -D_ / 2 - .5, 0)
                self.site.locked.append(dict(at=self.site.at(a[0], a[1], 1.2, turn), message="The hostel is a home: only its residents and their wardens go in."))
                for q in np.linspace(-L_ * .36, L_ * .36, 4):
                    a = X(q, -D_ / 2 - .2, 0)
                    self.site.lamp(a[0], a[1], 3.2, 2600, 2900, 11)
                self.shelter(*w["at"], L_, D_, turn)

    def shelter(self, x, y, L, D, turn=0.0, size=11.0):
        """No rain falls here: squares that lie along the building."""
        if abs(math.sin(2 * turn)) < .02:
            a, b = (L, D) if abs(math.cos(turn)) > .7 else (D, L)
            self.dry.append((x, y, a / 2, b / 2))
            return
        n, m = max(1, round(L / size)), max(1, round(D / size))
        for i in range(n):
            for j in range(m):
                p = S.rot([((i + .5) / n * L - L / 2, (j + .5) / m * D - D / 2)], turn)[0]
                self.dry.append((x + p[0], y + p[1], L / n * .55, L / n * .55))

    # ---- the end
    def finish(self, only=None, city=True, extra=None):
        s = self.site
        clear(self.keep)
        Q.trees_solid()
        if city:
            b = self.plan["boundary"]
            far = [C.external(n) for n in ("SM_trees_rain_tree_l2", "SM_trees_krishnachura_l2", "SM_trees_banyan_l2")]
            keep, S.tree = S.tree, lambda name, h, at, seed=0: place(far[seed % 3], T(at[0], at[1], 0, seed, h / 11))
            S.city((b[:, 0].min() - 62, b[:, 1].min() - 46, b[:, 0].max() + 62, b[:, 1].max() + 30), 900, trees=800)
            S.tree = keep
        for l in s.lifts:
            l["disc"] = ["SM_campus_lift_disc", "SM_campus_lift_disc_glass"]
        listing = json.load(open(f"{FBX}/campus/kit_campus.json"))
        tri = {}
        for n, k in s.solid.items():
            me = k.mesh("nav_" + n)
            me.calc_loop_triangles()
            v = np.empty(len(me.vertices) * 3, "f")
            me.vertices.foreach_get("co", v)
            t = np.empty(len(me.loop_triangles) * 3, np.int32)
            me.loop_triangles.foreach_get("vertices", t)
            tri[n] = v.reshape(-1, 3)[t.reshape(-1, 3)]
        np.savez_compressed(f"{SOLIDS}/{self.key}_solids.npz", **tri)
        profile = next(p for p in (json.load(open(f, encoding="utf-8")) for f in school_files()) if p["institution"] == "institution." + self.folder)
        level = dict(school=self.folder, cameras=s.cams, roofs=self.dry, veils=self.veils, start=self.start, uniform=profile["uniform"], box=[float(v) for v in (*self.plan["boundary"].min(0), *self.plan["boundary"].max(0))], **self.look)
        s.write(f"{FBX}/campus_{self.key}", os.path.join(MARKS, f"{self.key}_place.json"), only, self.key, self.slots, {r["asset"] for r in listing}, dict(level=level, **(extra or {})))


def growing(k, L, D):
    """Beds of seedlings under rune light."""
    for y in np.linspace(-D / 2 + 3.4, D / 2 - 3.4, max(2, int(D / 5))):
        for x in np.arange(-L / 2 + 4, L / 2 - 3, 4.2):
            if abs(x) < 2.2:
                continue
            k.box((x, y, .52), (3.4, 1.3, .7), "ms_bamboo_v", bev=.03)
            k.box((x, y, .88), (3.2, 1.1, .06), "ms_soil", bev=.01)
            k.bar([(x - 1.6, y, 2.3), (x + 1.6, y, 2.3)], .10, .05, "ms_warm_soft")
            for i in range(3):
                place(C.plant(("fern", "gold", "flower")[(i + int(x)) % 3]), T(x - 1.1 + i * 1.1, y, .9, i, .6))


def making(k, L, D):
    for y in (-D / 2 + 4, D / 2 - 4):
        for x in np.arange(-L / 2 + 4, L / 2 - 3, 4.8):
            if abs(x) > 2.5:
                place(S.once("lab_bench", C.lab_bench), T(x, y, .14, 0))
    for x in (-L * .25, L * .25):
        k.lathe([(1.2, .14), (1.2, .6), (.9, .7), (.001, .7)], "ms_bronze", (x, 0, 0), 40)
        k.lathe([(1.0, .71), (.9, .73)], "ms_warm", (x, 0, 0), 40)
        k.lathe([(.95, .72), (.95, 2.6)], "ms_field", (x, 0, 0), 40)


def school_files():
    d = os.path.join(HERE, "..", "..", "..", "Data", "Content", "school_profile")
    return [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith(".json")]


def clear(keep):
    """Nothing grows out of a stair, a gate or a door step. keep: (x, y, radius)."""
    for ob in list(bpy.data.objects):
        if ob.type == "MESH" and ob.data.name.startswith(C.EXT) and ("green" in ob.data.name or "tree" in ob.data.name):
            p = ob.matrix_world.translation
            if p.z < .2 and any((p.x - x) ** 2 + (p.y - y) ** 2 < r * r for x, y, r in keep):
                bpy.data.objects.remove(ob)


# ------------------------------------------------------------------ roofs: (k, X, length, depth, height of the eaves, top, under) -> height of the underside at (s, d)
def lid(k, X, U, V, h, thick, top, under, edge="ms_ceramic_edge", taper=None):
    k.shell([[X(s, d, h(s, d)) for s in U] for d in V], thick, top, under, edge, taper)
    return lambda s, d: h(s, d) - thick


def ribs(k, X, L, W, h, n, w=.16, t=.28, mat="ms_bamboo", drop=.30, m=13):
    for s in np.linspace(-L / 2, L / 2, n):
        k.bar([X(s, d, h(s, d) - drop) for d in np.linspace(-W / 2, W / 2, m)], w, t, mat)


def roof_vault(k, X, L, W, z, top, under, rise=None, over=1.7):
    """One calm barrel with sun cells and a daylight stripe."""
    a, b = L / 2 + over, W / 2 + over
    r = rise or W * .13
    h = lambda s, d: z + .30 + r * (1 - (d / b) ** 2) + .5 * (abs(s) / a) ** 4
    low = lid(k, X, np.linspace(-a, a, 41), np.linspace(-b, b, 19), h, .30, top, under)
    for q in (-1, 1):
        k.shell([[X(s, q * d, h(s, d) + .07) for s in np.linspace(-a * .86, a * .86, 31)] for d in np.linspace(b * .14, b * .62, 6)], .05, "ms_solar", "ms_dark", "ms_bronze")
    k.bar([X(s, 0, h(s, 0) + .06) for s in np.linspace(-a * .9, a * .9, 31)], .9, .10, "ms_glass_line", bev=.02)
    ribs(k, X, L, W, h, max(5, int(L / 4)), mat=under)
    return low


def roof_saw(k, X, L, W, z, top, under, over=1.3):
    """North lights: every bay of the roof is a sun sheet that ends in a tall strip of glass."""
    n = max(3, round(L / 7.5))
    w, b = (L + 2 * over) / n, W / 2 + over
    x0 = -L / 2 - over
    f = lambda t: 2.3 * t ** 1.25
    h = lambda s, d: z + .25 + f(min(.999, max(0, ((s - x0) / w) % 1 if s < L / 2 + over - .01 else 1)))
    for i in range(n):
        U = np.linspace(0, 1, 9)
        k.shell([[X(x0 + (i + u) * w, d, z + .25 + f(u)) for u in U] for d in np.linspace(-b, b, 7)], .22, top, under, "ms_ceramic_edge")
        k.shell([[X(x0 + (i + u) * w, d, z + .32 + f(u)) for u in np.linspace(.14, .86, 7)] for d in np.linspace(-b * .88, b * .88, 7)], .05, "ms_solar", "ms_dark", "ms_bronze")
        x = x0 + (i + 1) * w - .06
        k.grid([[X(x, d, q) for d in np.linspace(-b, b, 9)] for q in (z + .1, z + .25 + f(1) - .2)], "ms_glass_line")
        for d in np.linspace(-b, b, max(4, int(W / 3))):
            k.bar([X(x, d, z), X(x, d, z + .2 + f(1))], .07, .12, "ms_bronze", up=(0, 1, 0))
        k.bar([X(x0 + (i + u) * w, 0, z - .02 + f(u)) for u in U], .16, .30, under)
    return lambda s, d: h(s, d) - .22


def roof_fold(k, X, L, W, z, top, under, over=1.6):
    """Folded plates, sharp as paper; a line of light lies in every valley."""
    n = max(3, round(L / 6.0))
    w, a, b = (L + 2 * over) / n, L / 2 + over, W / 2 + over
    amp = lambda i, d: (1.9 + .7 * math.sin(i * 1.9)) * (1 - .38 * (d / b) ** 2)
    def h(s, d):
        q = min(n - 1e-6, max(0, (s + a) / w))
        i, t = int(q), q % 1
        return z + .35 + amp(i, d) * (1 - abs(2 * t - 1))
    for i in range(n):
        for lo, hi in ((0, .5), (.5, 1)):
            U = [-a + (i + lo) * w, -a + (i + hi) * w]
            P = [[X(s, d, z + .35 + (amp(i, d) if (s == U[1]) == (lo == 0) else 0)) for s in U] for d in np.linspace(-b, b, 9)]
            k.shell(P, .20, top if (i + (lo > 0)) % 2 else "ms_glaze_accent", under, "ms_ceramic_edge")
        if i:
            k.bar([X(-a + i * w, d, z + .44) for d in np.linspace(-b * .96, b * .96, 9)], .12, .05, "ms_warm_soft", bev=.01)
    return lambda s, d: h(s, d) - .20


def roof_gable(k, X, L, W, z, top, under, over=2.0):
    """A steep timber roof with deep eaves and a glass ridge, as in a wood."""
    a, b = L / 2 + over, W / 2 + over
    r = W * .26
    h = lambda s, d: z + .2 + r * (1 - abs(d) / b) ** 1.12 + .35 * (abs(s) / a) ** 3
    for q in (-1, 1):
        k.shell([[X(s, q * d, h(s, d)) for s in np.linspace(-a, a, 31)] for d in np.linspace(.5, b, 10)], .26, top, under, "ms_timber")
        k.shell([[X(s, q * d, h(s, d) + .08) for s in np.linspace(-a * .8, a * .8, 21)] for d in np.linspace(b * .2, b * .55, 5)], .05, "ms_solar", "ms_dark", "ms_bronze")
    k.bar([X(s, 0, h(s, .4) + .05) for s in np.linspace(-a, a, 31)], 1.15, .10, "ms_glass_line", bev=.02)
    for s in np.linspace(-L / 2, L / 2, max(5, int(L / 3.2))):
        for q in (-1, 1):
            k.bar([X(s, q * d, h(s, d) - .42) for d in np.linspace(.0, b - .3, 8)], .16, .34, "ms_timber")
        k.bar([X(s, d, h(s, b * .55) - .5) for d in (-b * .55, b * .55)], .12, .22, "ms_timber")
    return lambda s, d: h(s, d) - .3


def roof_petal(k, X, L, W, z, top, under, over=2.0):
    """Petals of a sunflower lie over one another and open to the light between them."""
    n = max(4, round(L / 7.0))
    b = W / 2 + over
    h = lambda s, d: z + .25 + 2.6 * (1 - (d / b) ** 2)
    for i in range(n):
        c = -L / 2 + (i + .5) * L / n
        half = L / n * .62
        P = []
        for d in np.linspace(-1, 1, 17):
            wd = half * (1 - .86 * abs(d) ** 3.2)
            P.append([X(c + u * wd + .5 * u, d * b * (1.08 if i % 2 else 1.0), z + .25 + 2.6 * (1 - d * d) + .55 * (i % 2) - .5 * u * u + .9 * abs(d) ** 5) for u in np.linspace(-1, 1, 9)])
        k.shell(P, .20, top if i % 2 == 0 else "ms_glaze_accent", under, "ms_ceramic_edge")
        k.bar([P[j][4] + np.array([0, 0, .06]) for j in range(2, 15)], .30, .10, "ms_glass_line" if i % 2 else "ms_bronze", bev=.02)
        k.bar([X(c, d * b, h(0, d * b) - .32) for d in np.linspace(-.93, .93, 13)], .14, .24, under)
    return lambda s, d: h(s, d) - .55


def roof_flat(k, X, L, W, z, top, under, over=2.1):
    """A thin floating disc of a roof: sun cells, round eyes of daylight, a fine line of light under the edge."""
    a, b = L / 2 + over, W / 2 + over
    h = lambda s, d: z + .75 + .25 * (1 - (d / b) ** 2)
    low = lid(k, X, np.linspace(-a, a, 25), np.linspace(-b, b, 11), h, .42, top, under, taper=np.array([[1 - .7 * max(abs(d), abs(s)) ** 6 for s in np.linspace(-1, 1, 25)] for d in np.linspace(-1, 1, 11)]))
    for q in (-1, 1):
        k.shell([[X(s, q * d, h(s, d) + .07) for s in np.linspace(-a * .9, a * .9, 21)] for d in np.linspace(b * .30, b * .84, 4)], .05, "ms_solar", "ms_dark", "ms_bronze")
        k.bar([X(s, q * b * .985, z + .50) for s in np.linspace(-a * .98, a * .98, 21)], .05, .05, "ms_teal", bev=.01)
    n = max(2, int(L / 7))
    for i in range(n):
        c = X(-L / 2 + (i + .5) * L / n, 0, h(0, 0) - .05)
        k.lathe([(1.25, 0), (1.25, .35), (1.0, .55), (.001, .62)], "ms_glass_dense", c, 28)
        k.lathe([(1.32, -.02), (1.38, .20), (1.30, .30)], "ms_bronze", c, 28)
    ribs(k, X, L, W, h, max(4, int(L / 5)), .14, .22, under, .50, 5)
    return low


def roof_green(k, X, L, W, z, top, under, over=1.4):
    """A meadow on a shallow hill of a roof."""
    a, b = L / 2 + over, W / 2 + over
    h = lambda s, d: z + .55 + 1.15 * (1 - (d / b) ** 2) * (1 - .5 * (s / a) ** 2)
    low = lid(k, X, np.linspace(-a, a, 33), np.linspace(-b, b, 15), h, .45, "ms_turf", under)
    for q in (-1, 1):
        k.bar([X(s, q * b, h(s, b) + .06) for s in np.linspace(-a, a, 21)], .34, .26, "ms_ceramic_edge", bev=.05)
        k.bar([X(q * a, d, h(a, d) + .06) for d in np.linspace(-b, b, 11)], .34, .26, "ms_ceramic_edge", bev=.05)
    r = random.Random(int(L * 7 + W))
    for _ in range(int(L * W / 16)):
        s, d = r.uniform(-a * .92, a * .92), r.uniform(-b * .9, b * .9)
        place(C.plant(r.choice(("fern", "shrub", "flower", "shrub2", "gold"))), T(*X(s, d, h(s, d) - .04), r.random() * 6, r.uniform(.5, .9)))
    for i in range(max(2, int(L / 9))):
        c = X(-L / 2 + (i + .5) * L / max(2, int(L / 9)), 0, h(0, 0) - .15)
        k.lathe([(1.15, 0), (1.15, .5), (.9, .7), (.001, .78)], "ms_glass_dense", c, 28)
        k.lathe([(1.2, 0), (1.3, .30), (1.2, .42)], "ms_ceramic_edge", c, 28)
    ribs(k, X, L, W, h, max(4, int(L / 4)), mat=under, drop=.55, m=7)
    return low


def roof_feather(k, X, L, W, z, top, under, over=2.0):
    """White feathers lie along the building, each a little higher than the last, with slow tips."""
    a, b = L / 2 + over, W / 2 + over
    n = max(3, round(W / 5.5))
    base = lambda s, d: z + .25 + .9 * (1 - (d / b) ** 2) + 2.2 * (abs(s) / a) ** 3.4
    for i in range(n):
        c = -b + (i + .5) * 2 * b / n
        U, V = np.linspace(-1, 1, 41), np.linspace(-1, 1, 9)
        P = [[X(u * a * (1.0 + .05 * (i % 2)), c + v * b / n * 1.25 * (1 - .8 * abs(u) ** 6), base(u * a, c) + .16 * i % .5 + .55 * (1 - v * v) + .25 * v) for u in U] for v in V]
        k.shell(P, .22, top, under, "ms_white_edge", taper=np.array([[1 - .6 * v * v for _ in U] for v in V]))
        if i < n - 1:
            k.bar([np.array(P[8][j]) + (0, 0, -.05) for j in range(4, 37)], .10, .06, "ms_warm_soft", bev=.01)
    ribs(k, X, L, W, base, max(5, int(L / 4)), .12, .22, under, .05)
    return lambda s, d: base(s, d) - .1


def roof_lantern(k, X, L, W, z, top, under, over=1.0):
    """Paper between bamboo hoops: daylight in, lamp light out."""
    a, b = L / 2 + over, W / 2 + over
    r = W * .20
    h = lambda s, d: z + .15 + r * (1 - abs(d / b) ** 2.3) * (1 - .35 * (abs(s) / a) ** 4)
    low = lid(k, X, np.linspace(-a, a, 41), np.linspace(-b, b, 21), h, .10, "ms_lantern", "ms_lantern", "ms_bamboo")
    for s in np.linspace(-a, a, max(7, int(L / 2.2))):
        k.bar([X(s, d, h(s, d) + .07) for d in np.linspace(-b, b, 21)], .14, .20, "ms_bamboo", bev=.03)
    for d in np.linspace(-b * .8, b * .8, 5):
        k.bar([X(s, d, h(s, d) + .05) for s in np.linspace(-a, a, 31)], .09, .12, "ms_bamboo", bev=.02)
    k.bar([X(s, 0, h(s, 0) + .30) for s in np.linspace(-a * .96, a * .96, 21)], 1.5, .14, "ms_solar", bev=.03)
    return low


def roof_sail(k, X, L, W, z, top, under, over=2.6):
    """Cloth pulled tight over bronze masts."""
    n = max(2, round(L / 12))
    a, b = L / 2 + over, W / 2 + over
    h = lambda s, d: z + .35 + 2.6 * abs(math.cos(math.pi * (s + a) / (2 * a) * n)) ** 1.6 * (1 - .55 * (d / b) ** 2) + .7 * (abs(d) / b) ** 3
    low = lid(k, X, np.linspace(-a, a, 14 * n + 1), np.linspace(-b, b, 17), h, .07, "ms_canvas", "ms_canvas", "ms_glaze_accent")
    for i in range(n + 1):
        s = -a + 2 * a * i / n
        k.tube([X(s, 0, z - .4), X(s, 0, h(s, 0) + 1.6)], .14, "ms_bronze", 10)
        for q in (-1, 1):
            k.tube([X(s, 0, h(s, 0) + 1.5), X(s, q * b, h(s, b) + .1)], .03, "ms_bronze", 6)
            k.bar([X(s, q * d, h(s, d) + .05) for d in np.linspace(0, b, 9)], .30, .05, "ms_glaze_accent", bev=.01)
    return low


ROOFS = dict(vault=roof_vault, saw=roof_saw, fold=roof_fold, gable=roof_gable, petal=roof_petal, flat=roof_flat, green=roof_green, feather=roof_feather, lantern=roof_lantern, sail=roof_sail)


# ------------------------------------------------------------------ lines, stairs, lifts
class Line:
    """A plan line by its length: at(s, d) is s metres on and d metres to its right, which is a building's front."""

    def __init__(self, pts):
        q = np.asarray(pts, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        self.L = d[-1]
        t = np.linspace(0, self.L, max(8, int(self.L / .5)))
        p = np.stack([np.interp(t, d, q[:, i]) for i in (0, 1)], 1)
        if len(q) > 2:
            for _ in range(4):
                p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
        a, b = p[0] - p[1], p[-1] - p[-2]
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        self.p = np.vstack([[p[0] + a * 30], p, [p[-1] + b * 30]])
        self.s = np.r_[-30, t, self.L + 30]
        g = np.gradient(p, t, axis=0)
        g = np.vstack([[-a], g, [b]])
        self.g = g / np.linalg.norm(g, axis=1, keepdims=True)

    def dir(self, s):
        g = np.stack([np.interp(s, self.s, self.g[:, i]) for i in (0, 1)], -1)
        return g / np.linalg.norm(g, axis=-1, keepdims=True)

    def at(self, s, d=0.0):
        p = np.stack([np.interp(s, self.s, self.p[:, i]) for i in (0, 1)], -1)
        g = self.dir(s)
        return p + np.stack([g[..., 1], -g[..., 0]], -1) * (np.asarray(d, float)[..., None] if np.ndim(d) else d)

    def ang(self, s):
        g = self.dir(s)
        return math.atan2(g[1], g[0])


def helix(camp, name, x, y, toward, floors, z0, tongue=.35, roof="leaf", edge=None, mast=True, foot=0.0, stone=True):
    """A ribbon stair that hangs beside a building: one turn for each floor. toward: the angle from its middle to the building. tongue(f): how far the floor
    is from the stair. Returns the places (x, y, radius) where the building's rail opens, one for each floor from 1."""
    site, k, r, zone = camp.site, Kit(3), 2.0, "stairs"
    curve = C.round_curve(x, y, r, r, toward + .54, 1)
    C.ribbon(site, k, zone, curve, 0.0, floors, z0, FH, 1.6, 10.40, TAU * r - 10.40)
    a = np.arange(48) / 48 * TAU
    disc = lambda q: np.c_[x + np.cos(a) * q, y + np.sin(a) * q]
    if z0 - foot > .2:
        k.plate(disc(4.3), foot, foot + (z0 - foot) / 2, "ms_paving", "ms_ceramic_edge", "ms_lime")
        site.floor(zone, disc(4.3), foot + (z0 - foot) / 2, thick=.4)
    if stone:                                    # not where the stair stands on a floor of its building
        k.plate(disc(3.7), foot, z0, "ms_paving", "ms_ceramic_edge", "ms_lime")
    site.floor(zone, disc(3.7), z0, thick=.4)
    top = z0 + floors * FH
    if mast:
        k.lathe([(.95, 0), (.98, .42), (.85, .5), (.80, .40), (.001, .40)], "ms_marble", (x, y, z0), 36)
        k.tube([(x, y, z0), (x, y, top + 3.6)], .16, "ms_bronze", 12)
        for q in range(3):
            t = np.linspace(0, 1, 120)
            b = TAU * (q / 3 + t * floors)
            k.tube(np.c_[x + np.cos(b) * .34, y + np.sin(b) * .34, z0 + .5 + t * (top - z0 + 2.2)], .018, "ms_teal" if q == 0 else "ms_bronze", 6)
        for i in range(floors * 6):        # fine arms carry the steps
            b = toward + .54 + TAU * (i + .5) / 6
            z = z0 + FH * min(1, ((i % 6) + .5) / 6 * TAU * r / 10.4) + (i // 6) * FH - .25
            k.tube([(x, y, z + .5), (x + 1.3 * math.cos(b), y + 1.3 * math.sin(b), z)], .03, "ms_bronze", 6)
        site.post(zone, x, y, .95, z0, z0 + .5)
        site.post(zone, x, y, .3, z0, top + 2)
        for j in range(7):
            place(C.plant(("fern", "gold")[j % 2]), T(x + .6 * math.cos(j * .9), y + .6 * math.sin(j * .9), z0 + .4, j, .36))
    if roof:
        U = np.linspace(0, TAU, 49)
        k.shell([[(x + math.cos(b) * q * 3.7 * (1 + .05 * math.cos(6 * b)), y + math.sin(b) * q * 3.7 * (1 + .05 * math.cos(6 * b)), top + 3.0 + 1.0 * (1 - q) ** 1.2 + .25 * q ** 4) for b in U] for q in np.linspace(.04, 1, 8)], .14, camp.style["top"], camp.style["under"], "ms_ceramic_edge")
    n = np.array([math.cos(toward), math.sin(toward)])
    t_ = np.array([-n[1], n[0]])
    gaps = []
    for f in range(1, floors + 1):
        long = tongue(f) if callable(tongue) else tongue
        z = z0 + f * FH
        c = np.array((x, y)) + n * (r + .80)
        A, B = c - n * .16, c + n * (long + .55)
        q = np.array([A - t_ * .98, A + t_ * .98, B + t_ * .98, B - t_ * .98])[::-1]
        if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0:
            q = q[::-1]
        k.plate(q, z - .24, z - .002, "ms_bamboo", "ms_bronze", "ms_bamboo", [(0, 0), (0, 1)])
        site.floor(zone, q, z, thick=.35)
        if long > .8:
            for e in (-1, 1):
                site.rail(k, zone, [A + t_ * e * .93 + n * .3, B + t_ * e * .93 - n * .55], z, closed=False)
        gaps.append((*(c + n * long), 1.02))
        site.lamp(x + .6 * n[0], y + .6 * n[1], z + 2.6, 1500, 3000, 8)
    k.put("SM_campus_stair_" + name)
    camp.keep.append((x, y, 5.2))
    return gaps


def lift(camp, name, x, y, toward, floors, z0, reach=.25, foot=0.0, start=0):
    """A disc in a shaft of light guides beside a building. Returns the openings of the rails (x, y, radius) for floors 1 and up."""
    site, k = camp.site, Kit(6)
    top = z0 + floors * FH
    n = np.array([math.cos(toward), math.sin(toward)])
    for q in range(5):
        b = toward + TAU * (q + .5) / 5
        k.tube([(x + 1.84 * math.cos(b), y + 1.84 * math.sin(b), z0), (x + 1.84 * math.cos(b), y + 1.84 * math.sin(b), top + 3.2)], .035, "ms_teal", 6)
        k.lathe([(.11, 0), (.11, .10), (.05, .14)], "ms_bronze", (x + 1.84 * math.cos(b), y + 1.84 * math.sin(b), z0), 14)
    a = np.linspace(0, TAU, 49)[:-1]
    for z in [z0 + f * FH - .3 for f in range(1, floors + 1)] + [top + 3.2]:
        k.tube(np.c_[x + np.cos(a) * 1.86, y + np.sin(a) * 1.86, np.full(48, z)], .04, "ms_bronze", 8, True)
    k.lathe([(1.9, 3.2), (1.5, 3.55), (.001, 3.7)], "ms_glass_dense", (x, y, top), 48)
    plate = np.c_[x + np.cos(a) * 2.5, y + np.sin(a) * 2.5]
    if z0 - foot > .2:
        k.plate(np.c_[x + np.cos(a) * 3.0, y + np.sin(a) * 3.0], foot, foot + (z0 - foot) / 2, "ms_paving", "ms_ceramic_edge", "ms_lime")
        site.floor("stairs", np.c_[x + np.cos(a) * 3.0, y + np.sin(a) * 3.0], foot + (z0 - foot) / 2, thick=.4)
    k.plate(plate, foot, z0, "ms_paving", "ms_ceramic_edge", "ms_lime")
    site.floor("stairs", plate, z0, thick=.4)
    gate = np.array((x, y)) + n * 1.84
    t_ = np.array([-n[1], n[0]])
    gaps = []
    for f in range(1, floors + 1):
        z = z0 + f * FH
        long = reach(f) if callable(reach) else reach
        A, B = gate - n * .06, gate + n * (long + .6)
        q = np.array([A - t_ * .95, B - t_ * .95, B + t_ * .95, A + t_ * .95])
        k.plate(q, z - .24, z - .002, "ms_bamboo", "ms_bronze", "ms_bamboo", [(0, 0), (0, 1)])
        site.floor("stairs", q, z, thick=.35)
        if long > .8:
            for e in (-1, 1):
                site.rail(k, "stairs", [A + t_ * e * .9, B + t_ * e * .9 - n * .5], z, closed=False)
        gaps.append((*(gate + n * long), .98))
    open_ = np.linspace(toward + .5, toward + TAU - .5, 40)
    site.rail(k, "lift_foot", np.c_[x + np.cos(open_) * 1.92, y + np.sin(open_) * 1.92], z0, closed=False, high=1.9, guard=2.6)
    k.lathe([(1.78, .004), (1.70, .012), (1.66, .004)], "ms_teal", (x, y, z0), 48)
    k.put("SM_campus_lift_guides_" + name)
    site.lifts.append(dict(at=site.at(x, y, z0, toward), stops=[round((z0 + f * FH) * 100, 1) for f in range(floors + 1)], radius=170.0, gate=site.at(*gate, z0)[:2], wide=170.0, start=start, top="the top floor"))
    camp.keep.append((x, y, 4.0))
    return gaps


def steps(camp, k, x, y, turn, w, z0, z1, zone="ground", mat="ms_marble", deep=.42):
    """Broad steps up along turn, which begin at (x, y)."""
    n = max(1, round((z1 - z0) / .165))
    h = (z1 - z0) / n
    for i in range(n):
        d = (i + .5) * deep
        c = (x + math.cos(turn) * d, y + math.sin(turn) * d)
        k.box((*c, (z0 + h * (i + 1)) / 2), (deep + .03, w, z0 + h * (i + 1)), mat, turn, .015)
        camp.site.block(zone, (*c, (z0 + h * (i + 1)) / 2), (deep + .03, w, z0 + h * (i + 1)), turn)
    return n * deep


# ------------------------------------------------------------------ rooms
def teach(camp, k, zone, poly, p0, p1, door, z, top, kind, seed=0, step_=1.55):
    """One room. The class looks at the wall from p0 to p1. kind: main (Class XI, open), lab, library (both open) or a shut room that is furnished all the same."""
    site = camp.site
    p0, p1, poly = np.array(p0, float), np.array(p1, float), np.asarray(poly, float)
    if np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1]) < 0:
        poly = poly[::-1]
    along = (p1 - p0) / np.linalg.norm(p1 - p0)
    n = np.array([-along[1], along[0]])
    c = (p0 + p1) / 2
    if (poly.mean(0) - c) @ n < 0:
        n = -n
    face = math.atan2(-n[1], -n[0]) - HALF
    at = lambda u, v, h=0.0: (*(c + along * u + n * v), z + h)
    half = np.linalg.norm(p1 - p0) / 2
    main, lab = kind == "main", kind == "lab"
    deep = max(q @ n for q in poly) - c @ n
    wide = max(abs((q - c) @ along) for q in poly)
    m = np.array([-n[1], n[0]])
    lo, hi = min(q @ n for q in poly), max(q @ n for q in poly)
    fine = kind in ("main", "lab", "library")
    step = .22 if fine else .62
    barbs = camp.look.get("ceiling") == "feather"
    if barbs:                                    # the ceiling as the inside of a wing: broad white barbs that fall to both sides of a pale metal quill
        for j in range(int((hi - lo) / .46)):
            v = lo + (j + .5) * .46
            hit = Q.chords(offset(poly, -.16), n, v)
            if hit is None or hit[1] - hit[0] < .8:
                continue
            u = np.linspace(*hit, 16)
            q = (u - (hit[0] + hit[1]) / 2) / (hit[1] - hit[0]) * 2
            line = lambda w, h: np.c_[np.outer(np.full(len(u), v + w), n) + np.outer(u, m), top - .12 - .30 * np.abs(q) ** 1.8 + h]
            k.bar(line(.10 * 0, 0), .37, .05, "ms_white", bev=.012)
            if j % 5 == 2:
                k.bar(line(.23, .03), .05, .04, "ms_day")
            elif j % 5 == 4:
                k.bar(line(.23, .0), .03, .09, "ms_bronze")
        a = [Q.chords(offset(poly, -.16), n, v) for v in (lo + .7, hi - .7)]
        if all(a):
            k.bar([(*(n * v + m * (h[0] + h[1]) / 2), top - .19) for v, h in zip((lo + .7, hi - .7), a)], .16, .07, "ms_bronze", bev=.02)
    for j in [] if barbs else range(int((hi - lo) / step)):       # the ceiling: laths in one slow wave
        v = lo + (j + .5) * step
        hit = Q.chords(offset(poly, -.16), n, v)
        if hit is None or hit[1] - hit[0] < .8:
            continue
        u = np.linspace(*hit, 22 if fine else 10)
        h = top - .16 + .10 * np.sin(u * .62 + v * .5) + .05 * np.sin(v * .8)
        k.bar(np.c_[np.outer(np.full(len(u), v), n) + np.outer(u, m), h], .05 if step < .3 else .14, .20, "ms_bamboo_pale" if j % 7 else "ms_timber", bev=.008)
        if j % (11 if step < .3 else 4) == 2:
            k.bar(np.c_[np.outer(np.full(len(u), v + step / 2), n) + np.outer(u, m), h - .02], .06, .04, "ms_day")
    d = np.array(door[:2], float)
    look = lambda: site.look(*at(0, deep / 2)[:2], z + 1.7, (wide + .6, deep / 2 + .4, 1.9), face, (8.6, 11.0, .3))
    if lab:
        look_ = len(site.looks)
        Q.laboratory(k, poly, at, face, z, top, half)
        del site.looks[look_:]
        look()
        camp.cam("laboratory", at(-half * .55, deep - 1.3, 1.65), at(half * .3, 1.2, 1.2), 94)
        return
    if kind == "library":
        for v in np.arange(1.0, deep - .8, 2.5):
            for s in (-1, 1):
                p = np.array(at(s * (half - .25), v)[:2])
                if np.linalg.norm(p - d) < 2.2 or not Q.inside_poly(poly, p, .1):
                    continue
                turn = math.atan2(*(s * along)[::-1]) - HALF
                place(S.once("shelf", R.shelf), T(*p, z, turn, (.98, 1, .95)))
                site.block(zone, (*p, z + 1.2), (2.4, .5, 2.4), turn)
        i = 0
        for v in np.arange(2.2, deep - 2.0, 3.0):
            for u in np.arange(-half + 2.4, half - 2.0, 3.1):
                p = np.array(at(u, v)[:2])
                if np.linalg.norm(p - d) < 2.9 or not Q.inside_poly(poly, p, 1.5):
                    continue
                place(S.once("read_table", read_table), T(*p, z, face))
                site.block(zone, (*p, z + .38), (1.9, 1.0, .76), face)
                for q, w in ((-.5, .85), (.5, .85), (-.5, -.85), (.5, -.85)):
                    e = np.array(at(u + q, v + w)[:2])
                    turn = face + (math.pi if w < 0 else 0)
                    place(S.once("chair", R.chair), T(*e, z, turn + .1 * q))
                    i += 1
                    if i % 2:
                        site.seat(*e, z, turn + HALF)
        place(S.once(f"light_board_{seed % 4}", lambda: C.light_board(kind=seed % 4 + camp.look.get("board", 0))), T(*at(-.2, .62), face, (min(1.0, (half * 2 - 1.4) / 5.2), 1, 1)))
        for v in np.arange(2, deep, 4.5):
            site.lamp(*at(0, v, 2.9), 2600, 3200, 9, "always")
        look()
        camp.cam("library", at(half * .6, deep - 1.2, 1.65), at(-half * .5, 1.5, 1.2), 92)
        return
    place(S.once(f"light_board_{seed % 4}", lambda: C.light_board(kind=seed % 4 + camp.look.get("board", 0))), T(*at(-.2, .62), face, (min(1.0, (half * 2 - 1.4) / 5.2), 1, 1)))
    if kind in ("lab2", "computer"):
        for v in np.arange(3.0, deep - 1.0, 2.6):
            for u in (-half * .5, half * .5):
                p = np.array(at(u, v)[:2])
                if Q.inside_poly(poly, p, 1.3) and np.linalg.norm(p - d) > 2:
                    place(S.once("lab_bench", C.lab_bench), T(*p, z, face))
        return
    if kind in ("staff", "office", "medical", "seminar"):
        for v, u in ((deep * .45, 0), (deep * .78, -half * .4)):
            p = np.array(at(u, v)[:2])
            if Q.inside_poly(poly, p, 1.6):
                place(S.once("dining_table", C.dining_table), T(*p, z, u))
                for q in range(5):
                    b = TAU * q / 5
                    place(S.once("chair", R.chair), T(p[0] + 1.25 * math.cos(b), p[1] + 1.25 * math.sin(b), z, b + HALF))
        return
    rows = 0
    for v in np.arange(2.95 if not main else 4.6, hi - lo, step_):
        for u in np.arange(-half + 1.0, half - .6, step_):
            p = np.array(at(u + (.3 if rows % 2 else 0), v)[:2])
            if not Q.inside_poly(poly, p, 1.0) or np.linalg.norm(p - d) < 2.5 or (main and np.linalg.norm(p - np.array(at(.2, 2.7)[:2])) < 1.9):
                continue
            turn = face + .10 * math.sin(u * 2 + v)
            place(S.once("desk", R.desk), T(*p, z, turn))
            place(S.once("leaf_book", R.leaf_book), T(*p, z, turn + math.pi))
            q = p + np.array([math.sin(turn), -math.cos(turn)]) * .58
            place(S.once("chair", R.chair), T(*q, z, turn + .2 * math.sin(v * 7 + u)))
            if main:
                site.block(zone, (*p, z + .37), (.86, .56, .74), turn)
                site.seat(*q, z, turn + HALF)
        rows += 1
    if not main:
        return
    dish = Kit(4)
    dish.lathe([(1.05, 0), (1.05, .05), (.95, .09), (.55, .10), (.50, .06), (.001, .06)], "ms_bronze", sides=64)
    dish.lathe([(.93, .092), (.88, .097)], "ms_teal", sides=64)
    dish.lathe([(.46, .065), (.001, .068)], "ms_core", sides=48)
    place(dish.mesh("SM_campus_lesson_dish"), T(*at(.2, 2.7)))
    me = lesson_shape(camp.look.get("lesson", "bridge"))
    site.mover(me.mesh("SM_campus_lesson_light"), *at(.2, 2.7, 1.75), "spin", face, .70, speed=7, lift=.05)
    Q.hang_work(at, face, half, lambda u: abs(u + .2) > min(2.75, half - 1.0))
    place(S.once("globe", Q.globe), T(*at(half - .8, .75), face))
    site.block(zone, (*at(half - .8, .75)[:2], z + .6), (.6, .6, 1.2), face)
    for v in np.arange(2.4, deep - 1.2, 2.1):       # a long low shelf on the side away from the door
        s = -1 if (d - c) @ along > 0 else 1
        p = np.array(at(s * (half - .28), v)[:2])
        if Q.inside_poly(poly, np.array(at(s * (half - .7), v)[:2]), .2) and np.linalg.norm(p - d) > 2.2:
            turn = math.atan2(*(s * along)[::-1]) - HALF
            place(S.once("book_bay", Q.book_bay), T(*p, z, turn))
            site.block(zone, (*p, z + .5), (2.0, .6, 1.0), turn)
    site.lamp(*at(-.5, 2.8, 2.9), 2600, 3500, 9, "always", shadow=True)
    site.lamp(*at(.5, deep - 3, 2.9), 2200, 3500, 9, "always")
    site.stand.append(site.at(*at(-1.5, 1.5), face - HALF) + ["teacher"])
    look()
    camp.cam("class_xi", at(half * .62, deep - 1.1, 1.65), at(-half * .35, 1.0, 1.35), 94)


def read_table():
    """A table for four readers with two lamps."""
    k, r = Kit(5), random.Random(5)
    k.box((0, 0, .735), (1.9, 1.0, .045), "ms_bamboo", bev=.02)
    k.box((0, 0, .69), (1.7, .8, .04), "ms_timber", bev=.01)
    for s in (-1, 1):
        k.box((s * .7, 0, .34), (.08, .62, .68), "ms_bronze", bev=.03)
        k.lathe([(.05, .76), (.015, .80), (.015, 1.05)], "ms_bronze", (s * .45, 0, 0), 10)
        k.lathe([(.13, 1.02), (.09, 1.14), (.001, 1.16)], "ms_warm_soft", (s * .45, 0, 0), 18)
        for y in (-.27, .27):
            k.box((s * .5 + .05 * y, y, .775), (.24, .32, .03), r.choice(("ms_cloth_rust", "ms_cloth_teal", "ms_ochre")), y, .006)
            k.box((s * .5 + .05 * y, y, .797), (.22, .30, .016), "ms_line", y, .004)
    return k


def lesson_shape(kind):
    """What turns over the dish in the Class XI room: each school thinks of something else."""
    b, a = Kit(5), np.linspace(0, TAU, 65)[:-1]
    if kind == "bridge":
        R.truss(b, 2.7, .85, .55, (0, 0, 0), thin=.011)
    elif kind == "atom":
        for i in range(4):
            M = np.array(Matrix.Rotation(i * TAU / 8, 3, "Z") @ Matrix.Rotation(1.1, 3, "X"))
            P = np.c_[np.cos(a) * 1.1, np.sin(a) * .62, np.zeros(64)] @ M.T
            b.tube(P, .012, "ms_core" if i % 2 else "ms_teal", 6, True)
            b.ball(P[i * 11 % 64], .05, "ms_warm", 10)
        b.ball((0, 0, 0), .16, "ms_warm", 16)
    elif kind == "flower":
        for r0, n, m in ((.95, 12, "ms_warm"), (.6, 8, "ms_core")):
            for i in range(n):
                q = S.rot(S.petal(.12, r0, .16, 12), TAU * i / n)
                b.tube(np.c_[q, .25 - .45 * np.hypot(q[:, 0], q[:, 1]) ** 2], .010, m, 5, True)
        b.ball((0, 0, .2), .12, "ms_warm_soft", 12)
    elif kind == "wing":
        for s in (-1, 1):
            for i in range(7):
                q = bezier([(0, 0, 0), (s * (.5 + i * .05), .2 - i * .04, .5), (s * (1.35 - i * .13), .1 - i * .16, .35 - i * .10)], 20)
                b.tube(q, .011, "ms_core" if i % 2 else "ms_teal", 5)
        b.tube([(0, .55, .05), (0, -.6, -.05)], .03, "ms_warm", 8)
    elif kind == "gear":
        for x, y, r0, n in ((-.5, 0, .55, 16), (.42, .12, .36, 10)):
            b.tube([(x + math.cos(t) * r0 * (1.0 + .10 * (int(j * n * 2 / 128) % 2)), 0, y + math.sin(t) * r0 * (1.0 + .10 * (int(j * n * 2 / 128) % 2))) for j, t in enumerate(np.linspace(0, TAU, 129)[:-1])], .011, "ms_core", 5, True)
            b.tube([(x + math.cos(t) * .09, 0, y + math.sin(t) * .09) for t in a], .014, "ms_warm", 6, True)
            for i in range(5):
                t = TAU * i / 5
                b.tube([(x + .1 * math.cos(t), 0, y + .1 * math.sin(t)), (x + r0 * .9 * math.cos(t), 0, y + r0 * .9 * math.sin(t))], .008, "ms_teal", 5)
    elif kind == "wave":
        t = np.linspace(-1.4, 1.4, 60)
        for j in range(7):
            b.tube(np.c_[t, np.full(60, -.6 + j * .2), .22 * np.sin(t * 4 + j * .7)], .009, "ms_core" if j % 2 else "ms_teal", 5)
        for i in range(0, 60, 6):
            b.tube([(t[i], -.6 + j * .2, .22 * math.sin(t[i] * 4 + j * .7)) for j in range(7)], .006, "ms_warm", 5)
    else:                     # a tree of numbers
        def grow(p, d, L_, n):
            q = p + d * L_
            b.tube([p, q], .006 + .004 * n, "ms_core" if n % 2 else "ms_teal", 5)
            if n:
                for s in (-1, 1):
                    M = np.array(Matrix.Rotation(s * .48, 3, "Y") @ Matrix.Rotation(.6 * s, 3, "Z"))
                    grow(q, M @ d, L_ * .74, n - 1)
            else:
                b.ball(q, .025, "ms_warm", 6)
        grow(np.array([0, 0, -.7]), np.array([0, 0, 1.0]), .5, 5)
    return b


def finish_wall(camp, k, line, z, h, kind, seed=0):
    """What shades a side: blades, screens, slats or white fins, at a plan line."""
    n = 0
    for p, ang, s in walk(line, {"fin": 1.5, "screen": 3.05, "slat": .55, "white": 1.15, "fold": 2.2}.get(kind, 3)):
        n += 1
        if kind == "fin":
            if (n + seed * 3) % 7 < 5:
                place(S.once("fin", S.fin), T(*p, z, ang + HALF - .5 + .25 * math.sin(s * 40), (1, 1, h / 3.5)))
        elif kind == "screen":
            if (n + seed) % 3:
                w = camp.style["walls"]
                place(S.once("screen_" + w, lambda: S.screen(w)), T(*p, z, ang, (1, 1, h / 3.5)))
        elif kind == "slat":
            w = .22 + .12 * math.sin(s * 30 + seed)
            k.box((*p, z + h / 2), (.07, w, h - .1), "ms_timber" if n % 5 else "ms_bamboo", ang, .012)
        elif kind == "white":
            w = .34 + .22 * math.sin(s * 17 + seed * .9)
            k.box((*p, z + h / 2), (.07, w, h - .04), "ms_white_edge", ang + .25, .02)
        elif kind == "fold":
            a = np.array([math.cos(ang), math.sin(ang)])
            b = np.array([a[1], -a[0]])
            q = [p - a * 1.1, p + b * (.55 if (n + seed) % 2 else .3), p + a * 1.1]
            k.band(q, z + .1, z + h - .05, "ms_glaze_accent" if (n * 2 + seed) % 5 == 0 else "ms_ceramic", thick=.05)


# ------------------------------------------------------------------ a building on a line
class Block:
    """Open decks in front, rooms behind glass, a stair and a lift disc that hang beside the front. The front lies on the line's right."""

    def __init__(self, camp, name, pts, depth, floors, kinds=(), z0=.30, stair=.5, lift_at=None, step=0.0, front=None, back=None, gallery=None, open0=False, roof="same", bay=9.6, back_deck=None, side="bamboo",
                 passes=(), rail0=False, rooms_to=None, foot=0.0, wave=0.0, sofa=True, walk_=True):
        self.c, self.name, self.l, self.D, self.n, self.z0 = camp, name, pts if isinstance(pts, Line) else Line(pts), depth, floors, z0
        self.kinds, self.step, self.open0, self.bay, self.rail0, self.foot = list(kinds), step, open0, bay, rail0, foot
        self.F = front or (lambda s, f: depth / 2 - step * f + wave * math.sin(s * .16 + f * 1.3))
        self.B = back or (lambda s, f: -depth / 2)
        self.g = gallery or min(3.7, max(2.9, depth * .21))
        self.b = back_deck if back_deck is not None else (1.0 if depth < 15.5 else 1.8)
        self.roof = camp.style["roof"] if roof == "same" else roof
        self.cuts = {f: [] for f in range(floors + 1)}
        self.passes, self.side, self.sofa, self.walk_ = passes, side, sofa, walk_
        L = self.l.L
        self.from_, self.to = (.9, L - .9) if rooms_to is None else rooms_to
        camp.decks[name] = self
        if floors > 1 and stair is not None:
            self.at_stair = stair * L
            self.hang(stair * L, "helix")
        if floors > 1 and lift_at is not None:
            self.hang(lift_at * L, "lift")

    def hang(self, s, what):
        camp, l = self.c, self.l
        edge = lambda f: self.F(s, f) - .35
        out = max(edge(f) for f in range(0, self.n))
        ang = l.ang(s) + HALF
        r = 2.8 if what == "helix" else 1.84
        p = l.at(s, out + r + .30)
        gap = lambda f: out + .30 - edge(f)
        camp.look.setdefault("nav", []).append(dict(block=self.name, what=what, x=round(float(p[0]), 3), y=round(float(p[1]), 3), ang=round(ang, 4), gaps=[round(float(gap(f)), 3) for f in range(self.n)], z0=self.z0))
        fn = helix if what == "helix" else lift
        for f, q in enumerate(fn(camp, self.name, *p, ang, self.n - 1, self.z0, gap, foot=self.foot), 1):
            self.cuts[f].append(q)
        if self.rail0:
            self.cuts[0].append((*l.at(s, edge(0)), 1.3))
            k = Kit(9)
            q = np.array([l.at(s - 1.1, self.F(s, 0) - .2), l.at(s - 1.1, out + 1.0), l.at(s + 1.1, out + 1.0), l.at(s + 1.1, self.F(s, 0) - .2)])
            q = q if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) > 0 else q[::-1]
            k.plate(q, self.z0 - .3, self.z0 - .002, "ms_marble", "ms_ceramic_edge", "ms_lime")
            k.put(f"SM_campus_{what}_foot_{self.name}")
            camp.site.floor("stairs", q, self.z0, thick=.3)

    def span(self, f):
        """Where a floor begins and ends on the line."""
        return 0.0, self.l.L

    def outline(self, f, grow=0.0):
        (o, L), r = self.span(f), min(1.7, self.D * .2)
        S_ = np.linspace(o + r, L - r, max(6, int((L - o) / 1.1)))
        front = self.l.at(S_, np.array([self.F(s, f) for s in S_]))
        back = self.l.at(S_[::-1], np.array([self.B(s, f) for s in S_[::-1]]))
        ends = []
        for e, s0, a0 in ((L, L - r, 0), (o, o + r, 1)):
            d0, d1 = self.F(s0, f), self.B(s0, f)
            c = [(s0, d0), (e, d0), (e, d1), (s0, d1)] if a0 == 0 else [(s0, d1), (e, d1), (e, d0), (s0, d0)]
            w = []
            for i, (p, q, v) in enumerate(((c[0], c[1], c[2]), (c[1], c[2], c[3]))):
                p, q, v = map(np.array, (p, q, v))
                k_ = min(.98, r * .9 / np.linalg.norm((v - q) if i == 0 else (q - p)))
                A, M_, B_ = (p, q, q + (v - q) * k_) if i == 0 else (q + (p - q) * k_, q, v)
                w += [(1 - t) ** 2 * A + 2 * t * (1 - t) * M_ + t * t * B_ for t in np.linspace(.12, .88, 5)]
            ends.append(np.array([self.l.at(q[0], q[1]) for q in w]))
        ring = np.vstack([front, ends[0], back, ends[1]])
        return offset(ring, grow) if grow else ring

    def nearest(self, p, f):
        q = self.outline(f)
        i = np.linalg.norm(q - np.array(p), axis=1).argmin()
        return q[i], offset(q, -1.2)[i]

    def build(self):
        c, l, site, st = self.c, self.l, self.c.site, self.c.style
        zone, L = "b_" + self.name, l.L
        tot = self.to - self.from_
        rooms = max(1, round(tot / self.bay))
        w = tot / rooms
        rnd, used = random.Random(len(self.name) * 7 + int(L)), list(self.kinds)
        cls = 0
        for f in range(self.n):
            k, g = Kit(20 + f), Kit(40 + f)
            z, top = self.z0 + f * FH, self.z0 + (f + 1) * FH - .5
            ring = self.outline(f)
            if f == 0 and not self.rail0:
                k.plate(offset(ring, .55), self.foot, self.foot + .15, "ms_paving_dark", "ms_ceramic_edge", "ms_lime")
                k.plate(ring, self.foot, z, "ms_paving" if self.open0 else "ms_floor", "ms_ceramic_edge", "ms_lime")
                site.floor(zone, offset(ring, .55), self.foot + .15)
            else:
                k.plate(ring, z - .5, z, "ms_floor", "ms_ceramic_edge", st["under"], [(-.14, 0), (0, .10), (.05, .45), (-.10, .78), (-.55, 1)])
                k.bar(np.c_[offset(ring, .055), np.full(len(ring), z - .32)], .03, .05, "ms_teal" if f == 1 else "ms_bronze", closed=True)
            site.floor(zone, ring, z, thick=.45)
            if f or self.rail0:
                inner = offset(ring, -.35)
                site.rail(k, zone, inner, z, self.cuts[f])
                if st["edge"] == "trough" and f:
                    self.green(k, f, z, rnd)
            S_ = np.linspace(self.from_, self.to, max(8, int(tot / .9)))
            fg = lambda s: self.F(s, f) - self.g
            bg = lambda s: self.B(s, f) + self.b
            for i, s in enumerate(np.arange(self.from_ + w / 2 if self.open0 and f == 0 else self.from_, self.to + .1, w / (1 if self.D < 12 else 1))):       # columns on the deck's edge
                for d in ([self.F(s, f) - .75] + ([self.B(s, f) + .6, (self.F(s, f) + self.B(s, f)) / 2] if f == 0 and self.open0 else [])):
                    p = l.at(s, d)
                    if any(math.hypot(p[0] - x, p[1] - y) < r + .35 for x, y, r in self.cuts[max(f, min(1, self.n - 1))]):
                        continue
                    self.column(k, p, l.ang(s), z, FH - .45)
                    site.post(zone, *p, .17, z, z + 3.2)
            if f == 0 and self.open0:
                self.under(k, z, rnd)
                k.put(f"SM_campus_{self.name}_{f}")
                continue
            for i in range(rooms):
                s0, s1 = self.from_ + i * w, self.from_ + (i + 1) * w
                mid = (s0 + s1) / 2
                if (f, i) in self.passes or (0, i) in self.passes and f == 0:      # a breezeway through the building
                    for s in (s0, s1):
                        self.party(k, zone, s, f, z, top)
                    site.lamp(*l.at(mid, (fg(mid) + bg(mid)) / 2), top - .3, 1500, 3000, 9, "always")
                    continue
                front = l.at(np.linspace(s0 + .1, s1 - .1, 20), np.array([fg(s) for s in np.linspace(s0 + .1, s1 - .1, 20)]))
                rear = l.at(np.linspace(s0 + .1, s1 - .1, 20), np.array([bg(s) for s in np.linspace(s0 + .1, s1 - .1, 20)]))
                d = l.at(mid, fg(mid))
                turn = l.ang(mid)
                for run in C.runs(front, [(*d, 1.24)], False):
                    self.pane(k, g, zone, run, z, top, "ms_glass_line" if (f + i) % 3 == 1 else "ms_glass")
                self.pane(k, g, zone, rear, z, top, "ms_glass", sill=.9)
                C.portal(k, *d, z, turn, top=top - z)
                t = np.array([math.cos(turn), math.sin(turn)]) * 1.25
                site.wall(zone, [d - t, d + t], z + 2.5, top)
                self.party(k, zone, s0, f, z, top)
                if i == rooms - 1 or (f, i + 1) in self.passes or (0, i + 1) in self.passes and f == 0:
                    self.party(k, zone, s1, f, z, top, skin=i == rooms - 1)
                kind = used.pop(0) if used else "class"
                a, b = l.at(s0 + .15, fg(s0) - .25), l.at(s0 + .15, bg(s0) + .25)
                teach(c, k, zone, np.vstack([front, rear[::-1]]), a, b, d, z, top, kind, i + f)
                if kind in ("main", "lab", "library"):
                    site.door(c.door(dict(main="class_xi", lab="laboratory", library="library")[kind]), *d, z, turn)
                    c.look["class_floor"] = f if kind == "main" else c.look.get("class_floor", f)
                else:
                    label, why = WHY[kind]
                    cls += 1
                    site.shut(*d, z, turn, f"{label.format(n=f'{f}{i + 1:02d}', c=('IX', 'X', 'XI', 'XII')[cls % 4])} is locked. {why[cls % len(why)]}")
                if i % 2 == 0 and self.g > 2.8 and self.sofa:       # somewhere to sit on the deck, against the glass
                    q = l.at(s0 + w * .22, fg(s0 + w * .22) + .55)
                    place(S.once("bench", S.bench), T(*q, z, turn, (.5, .8, 1)))
                    site.block(zone, (*q, z + .24), (2.2, .5, .48), turn)
                    site.seat(*q, z, turn - HALF)
                k.bar(np.c_[l.at(np.linspace(s0, s1, 8), np.array([self.F(s, f) - self.g * .45 for s in np.linspace(s0, s1, 8)])), np.full(8, top - .02)], .14, .05, "ms_warm_soft")
                if i % 2 == 0:
                    site.lamp(*l.at(mid, self.F(mid, f) - self.g * .45), top - .35, 2400, 2900, 10)
            o, e = self.span(f)
            finish_wall(c, k, l.at(S_[::-1], np.array([self.B(s, f) + .42 for s in S_[::-1]])), z, FH - .5, st["back"], f)
            if self.walk_ and f < 3:
                q = np.linspace(o + 2, e - 2, max(4, int((e - o) / 6)))
                p = l.at(q, np.array([self.F(s, f) - self.g * .48 for s in q]))
                site.walks.append(dict(name=f"deck_{self.name}_{f}", body="pupil", at=[site.at(*e, 0)[:2] for e in p], z=round(z * 100)))
            g.put(f"SM_campus_{self.name}_panes_{f}")
            k.put(f"SM_campus_{self.name}_{f}")
        if self.roof:
            k = Kit(70)
            f = self.n - 1
            z = self.z0 + self.n * FH + .15
            mid = lambda s: (self.F(s, f) + self.B(s, f)) / 2
            X = lambda s, d, h: (*l.at(s + L / 2, d + mid(s + L / 2)), h)
            depth = self.F(L / 2, f) - self.B(L / 2, f)
            (ROOFS[self.roof] if isinstance(self.roof, str) else self.roof)(k, X, L, depth, z, st["top"], st["under"])
            k.bar(np.c_[self.outline(f, -1.0), np.full(len(ring), z - .35)], .25, .22, "ms_bronze", closed=True)
            k.put(f"SM_campus_{self.name}_roof")
        for s in np.arange(self.from_ + 4, self.to + 3, 9.5):
            p = l.at(s, (self.F(s, 0) + self.B(s, 0)) / 2)
            c.dry.append((*p, max(5.0, self.D * .52), max(5.0, self.D * .52)))
        if self.n > 1:
            s = self.at_stair if hasattr(self, "at_stair") else L / 2
            a = l.at(min(L - 3, s + 9), self.F(s, 1) - 1.2)
            b = l.at(max(2, s - 8), self.F(s, 1) + 3.0)
            c.cam("deck_" + self.name, (*a, self.z0 + FH + 1.65), (*b, self.z0 + FH + 1.2), 90)

    def column(self, k, p, ang, z, h):
        k.tube([(*p, z), (*p, z + h)], .14, "ms_bronze", 12, scale=[1.1, .85])
        k.lathe([(.24, 0), (.24, .04), (.15, .09)], "ms_marble", (*p, z), 20)
        for s in (-1, 1):
            k.tube(bezier([(*p, z + h - 1.2), (*p, z + h - .5), (p[0] + math.cos(ang) * s * 1.1, p[1] + math.sin(ang) * s * 1.1, z + h + .05)], 8), .07, "ms_bronze", 8)

    def pane(self, k, g, zone, run, z, top, glass, sill=.42):
        g.band(run, z + sill, top, glass)
        k.band(run, z, z + sill, "ms_ceramic_edge" if sill < .5 else "ms_bamboo_v", thick=.20)
        for q in (sill + .02, 2.55, top - z - .05):
            k.bar(np.c_[run, np.full(len(run), z + q)], .09, .08, "ms_bronze", bev=.015)
        for p, ang, _ in walk(run, 1.55):
            k.box((*p, (z + sill + top) / 2), (.05, .15, top - z - sill), "ms_bronze", ang, .012)
        self.c.site.wall(zone, run, z, top, thick=.16)

    def party(self, k, zone, s, f, z, top, skin=False):
        p0, p1 = self.l.at(s, self.F(s, f) - self.g + .05), self.l.at(s, self.B(s, f) + self.b - .05)
        c, d = (p0 + p1) / 2, p1 - p0
        ang = math.atan2(d[1], d[0])
        k.box((*c, (z + top) / 2), (np.linalg.norm(d), .20, top - z), "ms_wall", ang, .02)
        for q in (-.12, .12):
            for p, a, t in walk(offset([p0, p1], q, False), .30):
                k.box((*p, (z + top) / 2), (.22, .05 + .05 * math.sin(t * 30) ** 2, top - z - .04), "ms_bamboo_v", a, .014)
        self.c.site.wall(zone, [p0, p1], z, top, thick=.30)

    def green(self, k, f, z, rnd):
        """Troughs of flowers outside the rail, leaves over the edge."""
        cuts = [(x, y, r + .5) for x, y, r in self.cuts[f]]
        o, L = self.span(f)
        s = np.linspace(o + 1.5, L - 1.5, max(6, int((L - o) / 1.2)))
        for run in C.runs(self.l.at(s, np.array([self.F(q, f) - .06 for q in s])), cuts, False):
            k.sweep(np.c_[run, np.full(len(run), z + .14)], [(-.24, -.16), (.24, -.16), (.28, .22), (.21, .22), (.19, .12), (-.19, .12), (-.21, .22), (-.28, .22)], "ms_ceramic_edge")
            k.bar(np.c_[run, np.full(len(run), z + .24)], .40, .04, "ms_soil", bev=.005)
            for p, ang, t in walk(run, 1.15):
                place(C.plant(rnd.choice(("shrub", "flower", "fern", "shrub2", "gold"))), T(*p, z + .22, rnd.random() * 6, rnd.uniform(.45, .7)))
                if rnd.random() < .55:
                    e = p + np.array([math.sin(ang), -math.cos(ang)]) * .30
                    place(C.plant("vine" if rnd.random() < .8 else "vine_flower"), T(*e, z + .18, ang, (.5, .8, rnd.uniform(.35, .95))))

    def under(self, k, z, rnd):
        """An open ground floor: seats, news, water, and the garden on both sides."""
        l, site, zone, L = self.l, self.c.site, "b_" + self.name, self.l.L
        for i, s in enumerate(np.arange(6, L - 5, 9.6)):
            d = (self.F(s, 0) + self.B(s, 0)) / 2 + (1.6 if i % 2 else -1.6)
            q, ang = l.at(s, d), l.ang(s)
            if i % 3 == 1:
                place(S.once("notice_board", C.notice_board), T(*q, z, ang))
                site.block(zone, (*q, z + 1.2), (2.4, .35, 2.4), ang)
            elif i % 3 == 2:
                place(S.once("tap_trough", C.tap_trough), T(*q, z, ang))
                site.block(zone, (*q, z + .8), (3.2, .8, 1.6), ang)
            else:
                sofa(self.c, *q, z, ang, zone)
            site.lamp(*l.at(s, 0), z + 3.0, 1700, 2900, 11, "always")
            k.bar([(*l.at(s + e, 0), z + FH - .52) for e in (-3.5, 3.5)], .16, .05, "ms_warm_soft")


def sofa(camp, x, y, z, ang, zone):
    site = camp.site
    place(S.once("sofa_ring", C.sofa_ring), T(x, y, z, ang))
    C.tree("small", 2.9, (x, y, z + .45), int(x))
    for j in range(5):
        place(C.plant(("fern", "gold")[j % 2]), T(x + .55 * math.cos(j * 1.25), y + .55 * math.sin(j * 1.25), z + .42, j, .42))
    site.wall(zone, [(x + 1.85 * math.cos(t), y + 1.85 * math.sin(t)) for t in np.linspace(0, TAU, 25)[:-1]], z, z + .5, True, .9)
    for t in (1.2, 2.3, 3.4, 4.6):
        a = ang + t
        site.seat(x + 1.72 * math.cos(a), y + 1.72 * math.sin(a), z, a)


# ------------------------------------------------------------------ a round house
class Drum:
    """A round house: a deck all round, rooms like slices of a cake behind glass, one stair that hangs at its side."""

    def __init__(self, camp, name, x, y, R_, floors, kinds=(), face=-HALF, z0=.30, sectors=3, open0=False, roof=None, lift_at=None, deck=2.5, stair=True, foot=0.0, back="fin", slope=0.0):
        self.c, self.name, self.x, self.y, self.R, self.n, self.z0, self.face = camp, name, x, y, R_, floors, z0, face
        self.kinds, self.sec, self.open0, self.roof, self.deck, self.back, self.slope, self.foot = list(kinds), sectors, open0, roof, deck, back, slope, foot
        self.cuts = {f: [] for f in range(floors + 1)}
        camp.decks[name] = self
        for what, a, on in (("helix", face, stair), ("lift", lift_at, lift_at is not None)):
            if on and floors > 1:
                r = 2.8 if what == "helix" else 1.84
                out = max(self.rad(f) for f in range(floors)) - .35
                p = (x + math.cos(a) * (out + r + .30), y + math.sin(a) * (out + r + .30))
                for f, q in enumerate((helix if what == "helix" else lift)(camp, name, *p, a + math.pi, floors - 1, z0, lambda f: out + .30 - (self.rad(f) - .35), foot=foot), 1):
                    self.cuts[f].append(q)

    def rad(self, f):
        return self.R + self.slope * (f - (self.n - 1))

    def circle(self, r, n=96):
        a = np.arange(n) / n * TAU
        return np.c_[self.x + np.cos(a) * r, self.y + np.sin(a) * r]

    def outline(self, f):
        return self.circle(self.rad(f))

    def nearest(self, p, f):
        d = np.array(p, float) - (self.x, self.y)
        d /= np.linalg.norm(d)
        return np.array((self.x, self.y)) + d * self.rad(f), np.array((self.x, self.y)) + d * (self.rad(f) - 1.2)

    def build(self):
        c, site, st, x, y = self.c, self.c.site, self.c.style, self.x, self.y
        zone, used, cls = "r_" + self.name, list(self.kinds), 0
        P = lambda r, b: np.array([x + r * math.cos(b), y + r * math.sin(b)])
        for f in range(self.n):
            k, g = Kit(20 + f), Kit(40 + f)
            z, top, R_ = self.z0 + f * FH, self.z0 + (f + 1) * FH - .5, self.rad(f)
            ring = self.outline(f)
            if f == 0:
                k.plate(offset(ring, .5), self.foot, self.foot + .15, "ms_paving_dark", "ms_ceramic_edge", "ms_lime")
                k.plate(ring, self.foot, z, "ms_paving" if self.open0 else "ms_floor", "ms_ceramic_edge", "ms_lime")
                site.floor(zone, offset(ring, .5), self.foot + .15)
            else:
                k.plate(ring, z - .5, z, "ms_floor", "ms_ceramic_edge", st["under"], [(-.14, 0), (0, .10), (.05, .45), (-.10, .78), (-.55, 1)])
                k.bar(np.c_[offset(ring, .055), np.full(len(ring), z - .32)], .03, .05, "ms_teal" if f == 1 else "ms_bronze", closed=True)
                site.rail(k, zone, offset(ring, -.35), z, self.cuts[f])
            site.floor(zone, ring, z, thick=.45)
            n = max(8, round(R_ * .9))
            for i in range(n):
                b = self.face + TAU * (i + .5) / n
                p = P(R_ - .75, b)
                if any(math.hypot(p[0] - u, p[1] - v) < r + .3 for u, v, r in self.cuts[max(f, min(1, self.n - 1))]):
                    continue
                if f == 0 and self.open0:
                    for d in (-.07, .07):
                        k.tube(bezier([(*p, z), (*p, z + 1.7), (*P(R_ - .5, b + d), z + FH - .5)], 9), .17, "ms_timber", 12, scale=np.linspace(1.2, .7, 9))
                else:
                    k.tube([(*p, z), (*p, z + FH - .45)], .13, "ms_bronze", 12, scale=[1.1, .85])
                site.post(zone, *p, .2, z, z + 3.2)
            rc, rg = (2.0 if self.sec > 1 else 0), R_ - self.deck
            if rc:
                k.band(self.circle(rc, 48), z, top, "ms_bamboo_v", closed=True, thick=.3)
                site.wall(zone, self.circle(rc, 24), z, top, True, .3)
            if f == 0 and self.open0:
                for i in range(3):
                    p = P(R_ * .55, self.face + .9 + TAU * i / 3)
                    (sofa(c, *p, z, i, zone) if i != 1 else (place(S.once("notice_board", C.notice_board), T(*p, z, self.face)), site.block(zone, (*p, z + 1.2), (2.4, .35, 2.4), self.face)))
                    site.lamp(*P(R_ * .6, self.face + TAU * i / 3), z + 3.0, 1700, 2900, 11, "always")
                k.put(f"SM_campus_{self.name}_{f}")
                continue
            for i in range(self.sec):
                b0, b1 = self.face - math.pi / self.sec + TAU * i / self.sec, self.face - math.pi / self.sec + TAU * (i + 1) / self.sec
                mid = (b0 + b1) / 2 + (.62 if f and i == 0 and self.sec > 1 else 0)
                if self.sec == 1:
                    mid = self.face
                d = P(rg, mid)
                turn = mid + HALF
                arc = np.array([P(rg, b) for b in np.linspace(b0, b1, 30 if self.sec > 1 else 73)])
                for run in C.runs(arc, [(*d, 1.24)], False):
                    Block.pane(self, k, g, zone, run[::-1], z, top, "ms_glass_line" if (f + i) % 3 == 1 else "ms_glass")
                C.portal(k, *d, z, turn, top=top - z)
                t = np.array([math.cos(turn), math.sin(turn)]) * 1.25
                site.wall(zone, [d - t, d + t], z + 2.5, top)
                if self.sec > 1:
                    wall = (P(rc + .1, b0), P(rg, b0))
                    self.radial(k, zone, *wall, z, top)
                    poly = np.vstack([arc, [P(rc + .2, b) for b in np.linspace(b1, b0, 8)]])
                    u = np.array([math.cos(b0 + HALF), math.sin(b0 + HALF)]) * .15
                    a, b = wall[1] + u, wall[0] + u
                else:
                    poly = arc[:-1]
                    back = self.face + math.pi
                    a, b = P(rg, back - .62), P(rg, back + .62)
                    self.radial(k, zone, a, b, z, top)
                kind = used.pop(0) if used else "class"
                teach(c, k, zone, poly, a, b, d, z, top, kind, i + f)
                if kind in ("main", "lab", "library"):
                    site.door(c.door(dict(main="class_xi", lab="laboratory", library="library")[kind]), *d, z, turn)
                else:
                    label, why = WHY[kind]
                    cls += 1
                    site.shut(*d, z, turn, f"{label.format(n=f'{f}{i + 1:02d}', c=('IX', 'X', 'XI', 'XII')[cls % 4])} is locked. {why[cls % len(why)]}")
                site.lamp(*P(R_ - self.deck * .5, (b0 + b1) / 2), top - .3, 2200, 2900, 10)
            k.bar(np.c_[self.circle(R_ - self.deck * .48, 64), np.full(64, top - .02)], .14, .05, "ms_warm_soft", closed=True)
            g.put(f"SM_campus_{self.name}_panes_{f}")
            if st["edge"] == "trough" and f:
                self.green(k, f, z)
            if f:
                finish_wall(c, k, np.array([P(R_ - .12, b) for b in np.linspace(self.face + 1.5, self.face + TAU - 1.5, 50)]), z, FH - .5, self.back, f)
            a = np.linspace(0, TAU, 25)
            site.walks.append(dict(name=f"deck_{self.name}_{f}", body="pupil", at=[site.at(*P(R_ - self.deck * .5, b), 0)[:2] for b in a], z=round(z * 100)))
            k.put(f"SM_campus_{self.name}_{f}")
        k = Kit(70)
        (self.roof or dome_roof)(k, c, x, y, self.rad(self.n - 1), self.z0 + self.n * FH)
        k.put(f"SM_campus_{self.name}_roof")
        c.dry.append((x, y, self.R * .9, self.R * .9))

    def green(self, k, f, z):
        r = random.Random(f)
        for run in C.runs(self.circle(self.rad(f) - .05), [(u, v, q + .4) for u, v, q in self.cuts[f]]):
            for p, ang, t in walk(run, 1.5):
                if math.sin(t * 19 + f) > -.2:
                    place(C.plant(r.choice(("vine", "vine", "vine_flower"))), T(*p, z + .05, ang, (.6, .8, r.uniform(.3, .8))))

    def radial(self, k, zone, p0, p1, z, top):
        c, d = (p0 + p1) / 2, p1 - p0
        ang = math.atan2(d[1], d[0])
        k.box((*c, (z + top) / 2), (np.linalg.norm(d), .20, top - z), "ms_wall", ang, .02)
        for q in (-.12, .12):
            for p, a, t in walk(offset([p0, p1], q, False), .30):
                k.box((*p, (z + top) / 2), (.22, .05 + .05 * math.sin(t * 30) ** 2, top - z - .04), "ms_bamboo_v", a, .014)
        self.c.site.wall(zone, [p0, p1], z, top, thick=.30)


def dome_roof(k, camp, x, y, R_, z):
    U = np.linspace(0, TAU, 65)
    k.shell([[(x + math.cos(b) * q * (R_ + 1.2), y + math.sin(b) * q * (R_ + 1.2), z + .1 + 2.6 * (1 - q * q) + .25 * q ** 6) for b in U] for q in np.linspace(.03, 1, 12)], .28, camp.style["top"], camp.style["under"], "ms_ceramic_edge")


def lantern_roof(k, camp, x, y, R_, z):
    """A paper lantern as tall as a floor, held by bamboo hoops."""
    prof = lambda q: ((R_ + .7) * (1 - q ** 2.4) ** .62 if q < 1 else 0.01, z + .05 + 5.4 * q)
    Q_ = np.r_[np.linspace(0, .9, 12), .95, .985, 1.0]
    U = np.linspace(0, TAU, 73)
    k.grid([[(x + math.cos(b) * prof(q)[0], y + math.sin(b) * prof(q)[0], prof(q)[1]) for b in U] for q in Q_], "ms_lantern")
    k.grid([[(x + math.cos(b) * prof(q)[0] * .985, y + math.sin(b) * prof(q)[0] * .985, prof(q)[1] - .04) for b in U] for q in Q_], "ms_lantern", flip=True)
    for i in range(20):
        b = TAU * i / 20
        k.bar([(x + math.cos(b) * (prof(q)[0] + .06), y + math.sin(b) * (prof(q)[0] + .06), prof(q)[1]) for q in Q_], .16, .12, "ms_bamboo", bev=.03, up=(math.cos(b), math.sin(b), .01))
    for q in (0, .22, .44, .64, .82):
        a = np.arange(72) / 72 * TAU
        k.tube(np.c_[x + np.cos(a) * (prof(q)[0] + .05), y + np.sin(a) * (prof(q)[0] + .05), np.full(72, prof(q)[1])], .07, "ms_bamboo", 8, True)
    k.lathe([(1.4, 0), (1.5, .3), (.5, .8), (.12, 1.9), (.001, 2.0)], "ms_bronze", (x, y, z + 5.2), 32)
    k.ball((x, y, z + 7.3), .16, "ms_teal", 12)


def tree_roof(k, camp, x, y, R_, z):
    """A steep round timber roof with a glass eye: a tree-house's hat."""
    U = np.linspace(0, TAU, 65)
    h = lambda q: z + .2 + R_ * .52 * (1 - q) ** 1.15 + .3 * q ** 5
    k.shell([[(x + math.cos(b) * q * (R_ + 1.9), y + math.sin(b) * q * (R_ + 1.9), h(q)) for b in U] for q in np.linspace(.14, 1, 10)], .22, camp.style["top"], camp.style["under"], "ms_timber")
    for i in range(24):
        b = TAU * i / 24
        k.bar([(x + math.cos(b) * q * (R_ + 1.8), y + math.sin(b) * q * (R_ + 1.8), h(q) - .36) for q in np.linspace(.14, 1, 8)], .14, .28, "ms_timber")
    k.lathe([(.16 * (R_ + 1.9), h(.14) - .05), (.10 * R_, h(.14) + .8), (.001, h(.14) + 1.5)], "ms_glass_dense", (x, y, 0), 32)
    k.lathe([(.16 * (R_ + 1.9), h(.14) - .1), (.17 * (R_ + 1.9), h(.14) + .12)], "ms_bronze", (x, y, 0), 40)
    for s in range(6):
        b = TAU * s / 6
        k.shell([[(x + math.cos(b + e) * q * (R_ + 1.9), y + math.sin(b + e) * q * (R_ + 1.9), h(q) + .07) for e in np.linspace(-.3, .3, 7)] for q in np.linspace(.32, .72, 5)], .05, "ms_solar", "ms_dark", "ms_bronze")


# ------------------------------------------------------------------ bridges
def bridge(camp, a, b, pa, pb, floor, w=3.0, sag=.25, rows=None):
    """From building a to building b (names in camp.decks) near the plan's two points, with both rails open."""
    A, B = camp.decks[a], camp.decks[b]
    (ea, ia), (eb, ib) = A.nearest(pa, floor), B.nearest(pb, floor)
    z = A.z0 + floor * FH
    d = (eb - ea) / max(.1, np.linalg.norm(eb - ea))
    p, q = ea - d * .55, eb + d * .55
    for o, e, n in ((A, ea, a), (B, eb, b)):
        o.cuts[floor].append((*(e - (d if o is A else -d) * .2), w / 2 + .30))
    if rows is None:
        S.bridge(p, q, z - .04, w, sag).put(f"SM_campus_bridge_{a}_{b}")
    Q.walk_way(f"{a}_{b}", p, q, z, w, sag)
    for t in (.25, .75):
        camp.site.lamp(*(p + (q - p) * t), z + 2.6, 1400, 2900, 9)
    return p, q


# ------------------------------------------------------------------ grounds
def grounds(camp, skip=(), lake=(), no_paths=()):
    """Lawn, walks, courts, track, water: the plan's shapes with kerbs, and what a body stands on."""
    plan, site, b = camp.plan, camp.site, camp.plan["boundary"]
    sheet, n = Kit(1), 50.0
    lo, hi = b.min(0), b.max(0)
    for i in range(int(math.ceil((hi[0] - lo[0]) / n))):
        for j in range(int(math.ceil((hi[1] - lo[1]) / n))):
            x0, y0 = lo[0] + i * n, lo[1] + j * n
            x1, y1 = min(hi[0], x0 + n), min(hi[1], y0 + n)
            sheet.flat([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.0, "ms_turf")
    sheet.put("SM_campus_lawn")
    flat = S.Kit.flat
    S.Kit.flat = lambda self, line, z, mat: self if mat == "ms_turf" and z < 0 else flat(self, line, z, mat)
    want = {"forecourt": ("forecourt", "assembly_ground", "pod_stop"), "sport": ("running_track", "football_ground", "cricket_ground", "hockey_ground", "riding_ground", "courts", "hover_court"), "garden": ("garden", "kitchen_garden", "lawn")}
    drop = set(skip) | {g["id"] for g in plan["ground"] if g["use"] in ("swimming_pool", "pond", "lake")}
    for name, uses in want.items():
        old = set(bpy.data.objects)
        S.grounds(dict(plan, path=[], ground=[g for g in plan["ground"] if g["use"] in uses and g["id"] not in drop]))
        for ob in set(bpy.data.objects) - old:
            ob.data.name = "SM_campus_ground_" + name
    ways, old = [], set(bpy.data.objects)
    for p in plan["path"]:
        q = np.array(p["line"], float)
        if p["id"].startswith("link") and len(q) > 1:
            u, v = q[0] - q[1], q[-1] - q[-2]
            q = np.vstack([q[:1] + u / max(1e-6, np.linalg.norm(u)) * 1.2, q, q[-1:] + v / max(1e-6, np.linalg.norm(v)) * .6])
        ways.append(dict(p, line=q))
    S.grounds(dict(plan, ground=[], path=ways), skip=no_paths)
    for ob in set(bpy.data.objects) - old:
        ob.data.name = "SM_campus_ground_paths"
    S.Kit.flat = flat
    m = 80
    site.floor("ground", [(lo[0] - m, lo[1] - m), (hi[0] + m, lo[1] - m), (hi[0] + m, hi[1] + m), (lo[0] - m, hi[1] + m)], .02, thick=1.0)
    for g in plan["ground"]:
        if g["use"] in ("forecourt", "assembly_ground", "pod_stop", "courts", "hover_court") and g["id"] not in drop:
            site.floor("ground", g["line"], .06, thick=.3)
        if g["use"] in ("pond", "lake") and g["id"] not in skip:
            water(camp, g, still=g["use"] == "lake")


def water(camp, g, still=False, pads=True, rim="ms_marble", avoid=None):
    """A basin with a low rim: shallow, so a slip costs wet shoes only."""
    line, site = np.array(g["line"], float), camp.site
    k = Kit(5)
    k.flat(line, .26, "ms_water_still" if still else "ms_water")
    k.put("SM_campus_water_" + g["id"])
    k = Kit(6)
    k.bar(np.c_[line, np.full(len(line), .22)], .7, .40, rim, closed=True, bev=.08)
    k.bar(np.c_[offset(line, -.36), np.full(len(line), .31)], .03, .03, "ms_warm_soft", closed=True)
    if pads:
        rng = random.Random(9)
        lo, hi = line.min(0), line.max(0)

        def spot(r):
            x, y = r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1])
            return x, y, S.inside(offset(line, -1.2), x, y) and math.sin(x * .35) + math.cos(y * .4) > (.2 if not still else .9) and not (avoid and avoid(x, y))
        S.lotus_pads(k, spot, min(420, int((hi[0] - lo[0]) * (hi[1] - lo[1]) / (7 if not still else 60))), .25, rng)
    k.put("SM_campus_pond_edge_" + g["id"])
    site.floor("court", line, .06, thick=.05)
    return line


def rim_wall(camp, line, cuts=()):
    for run in C.runs(line, cuts):
        camp.site.wall("court", run, 0, .42, False, .7)


def spire(camp, x, y, scale=1.0, base=.05, pool=0.0, bed=True):
    """The heart spire of a school: what the campus needs of light and lifts comes from here, and it hums over a ring of water or flowers."""
    site = camp.site
    with camp.frame(x, y, 0, rise=base):
        place(S.spire(h=27.0 * scale, rings=False).mesh("SM_campus_spire"), T(0, 0, 0))
        n = max(3, int(6 * scale))
        for i, q in enumerate(np.linspace(5.2 * scale, 24.8 * scale, n)):
            site.mover(S.gauge_ring(i).mesh(f"SM_campus_spire_ring_{i}"), 0, 0, q, "spin", 0, 1.0, speed=(7, -9, 8, -10, 9, -12)[i % 6], lift=.16, phase=i * 1.1, tilt=((-7, 5, -4, 6, -5, 4)[i % 6], 0))
        site.post("court", 0, 0, 3.9, 0, 5)
        k, a = Kit(5), np.arange(96) / 96 * TAU
        ring = lambda r: np.c_[np.cos(a) * r, np.sin(a) * r]
        if pool:
            k.flat(ring(pool), .24, "ms_water_still")
            k.bar(np.c_[ring(pool + .3), np.full(96, .22)], .8, .44, "ms_marble", closed=True, bev=.08)
            S.lotus_pads(k, lambda r: (lambda b, q: (math.cos(b) * q, math.sin(b) * q, math.sin(3 * b) > -.2))(r.random() * TAU, 4.6 + (pool - 5.6) * math.sqrt(r.random())), int(pool * 7), .23, random.Random(8))
            site.wall("court", ring(pool + .3), 0, .44, True, .8)
        elif bed:
            k.plate(ring(5.6), 0, .42, "ms_soil", "ms_ceramic_edge", "ms_lime", [(-.12, .10), (-.10, 0), (0, 0), (.02, .2), (-.06, 1)], ring(3.6))
            k.bar(np.c_[ring(5.75), np.full(96, .05)], .03, .03, "ms_warm_soft", closed=True)
            site.wall("court", ring(5.5), 0, .44, True, .3)
            for i in range(44):
                b = TAU * i / 44
                place(C.plant(("flower", "fern", "gold", "shrub2")[i % 4]), T(4.6 * math.cos(b) + .4 * math.sin(i), 4.6 * math.sin(b), .38, i, .6))
        k.put("SM_campus_spire_ring_base")
        for i in range(6):
            b = TAU * (i + .5) / 6
            r = (pool or 5.6) + 1.9
            place(S.once("bench", S.bench), T(r * math.cos(b), r * math.sin(b), .01, b + HALF))
            site.block("court", (r * math.cos(b), r * math.sin(b), .25), (4.3, .7, .48), b + HALF)
            site.seat(r * math.cos(b), r * math.sin(b), .01, b)
        site.lamp(0, 0, 6.0, 7000, 8800, 24)
        site.lamp(0, 0, 17.0 * scale, 7000, 8800, 28)
    camp.keep.append((x, y, (pool or 5.6) + 3.5))


def court_paving(camp, x, y, r, stones=("ms_paving_warm", "ms_paving_dark", "ms_terracotta"), rx=1.0, edge="ms_bronze"):
    """Alpona in stone round the heart of the assembly ground."""
    k, a = Kit(71), np.arange(121) / 120 * TAU
    for i, q in enumerate(np.arange(8.6, r - 3, 5.4)):
        for j in range(int(q * 1.6)):
            p = S.rot(S.petal(q, q + 4.2, 1.15, 12), TAU * j / int(q * 1.6))
            p = np.c_[p[:, 0] * rx, p[:, 1]] + (x, y)
            k.flat(p, .060, stones[(j + i) % len(stones)])
            m = p.mean(0)
            k.flat(m + (p - m) * .52, .064, "ms_marble" if j % 2 else "ms_paving")
            k.bar(np.c_[p, np.full(len(p), .064)], .08, .012, edge, closed=True, bev=.002)
        k.bar(np.c_[x + np.cos(a[:-1]) * (q - .5) * rx, y + np.sin(a[:-1]) * (q - .5), np.full(120, .063)], .16, .014, edge, closed=True, bev=.003)
    k.put("SM_campus_court")


def street(camp, gate=(0, 0), turn=0.0, reach=230):
    """The city street before the main gate, its pods, and the soft end of the walk."""
    site = camp.site
    with camp.frame(*gate, turn):
        S.street(-reach, reach)
        for i in range(4):
            S.once("pod", S.pod)
            site.mover(S.MESH["pod"], 0, -17.2 - (i % 2) * 8.6, .25, "line", 0 if i % 2 else math.pi, 1.0, radius=170, speed=7.5 + i * .6, phase=i * .27)
        site.wall("ground", [(-66, 1.2), (-66, -12.6), (66, -12.6), (66, 1.2)], 0, 4)
        k, z = Kit(8), .0592
        for i in range(-8, 9):
            k.box((i * 5.2, -5.3, z), (.34, 15.0, .006), "ms_paving_dark", bev=.001)
        for y, w in ((-11.6, .5), (-10.5, .14), (1.0, .34)):
            k.box((0, y, z + .001), (90, w, .006), "ms_paving_dark" if w > .2 else "ms_bronze", bev=.001)
        for i in range(-20, 21):
            for t in (HALF, -HALF):
                p = S.rot(S.petal(.0, 1.5, .48, 14), t) + (i * 2.1 + (1.05 if t < 0 else 0), -8.8 if t > 0 else -7.0)
                k.flat(p, z + .004, "ms_terracotta" if t > 0 else "ms_paving_warm")
        k.put("SM_campus_gate_floor")
        for s in (-1, 1):
            for x in (17, 26, 35):
                place(S.once("bench", S.bench), T(s * x, -2.9, .06, 0))
                site.block("gate", (s * x, -2.9, .3), (4.3, .7, .48))
                site.seat(s * (x + .7), -2.9, .06, -HALF)
                place(S.once("planter", C.planter), T(s * (x + 4.4), -2.9, .06, 0, (1.0, 1.5, 1)))
                site.block("gate", (s * (x + 4.4), -2.9, .31), (3.0, 1.3, .5))
                for j in range(4):
                    place(C.plant(("shrub2", "gold", "fern", "flower")[j]), T(s * (x + 4.4) + (j - 1.5) * .65, -2.9, .50, j, .7))
        for x in (-6, -2, 2, 6):           # quiet posts read the wrist band; nobody queues
            place(S.once("gate_post", gate_post), T(x, 3, .05))
            site.block("gate", (x, 3, .6), (.24, .52, 1.2))
        for x, y in ((-8.4, 2.6), (8.4, 2.6)):
            site.stand.append(site.at(x, y, 0, math.radians(-60 if x < 0 else -120)) + ["guard"])
        site.walks.append(dict(name="footpath", body="pupil", at=[site.at(*p, 0)[:2] for p in ((-40, -9.5), (0, -9.9), (40, -9.5))], z=0))
        for s in (-1, 1):
            site.walks.append(dict(name=f"gate_in_{'we'[s > 0]}", body="pupil", at=[site.at(*p, 0)[:2] for p in ((s * 22, -5), (s * 9, -4), (s * 3.9, .6), (s * 3.9, 14), (s * 3.9, 24))], z=0))
        camp.cam("gate", (-1.0, -9.8, 1.65), (.5, 60, 11.5), 84)
        camp.keep.append((*gate, 15.0))
        for i in range(4):                 # friends who wait for each other
            x, y = (-13, -5.5, 12, 6)[i], (-5.5, 8.5, -6, 12)[i]
            for j in range(2 + i % 2):
                b = TAU * j / (2 + i % 2) + x
                site.stand.append(site.at(x + .62 * math.cos(b), y + .62 * math.sin(b), 0, b + math.pi) + ["pupil"])
    p = np.array(T(*gate, 0, turn) @ Vector((0, -7.5, 1.0)))
    camp.start = [float(p[0]), float(p[1]), 1.0, math.degrees(turn) + 90]


def gate_post():
    k = Kit()
    k.box((0, 0, .5), (.22, .5, 1.1), "ms_ceramic_edge", bev=.09)
    k.box((0, -.26, .90), (.12, .02, .12), "ms_teal", bev=.01)
    return k


def fence(camp, kind, gate=(0, 0), reach=34.0, turn=0.0, way=12.0, pod=True):
    """The boundary of a school, each in its own hand, open at the main gate; a bar of light shuts the pod gate."""
    site, b = camp.site, camp.plan["boundary"]
    pods = next((g for g in camp.plan["gate"] if g["role"] == "pod"), None)
    open_ = [(*gate, reach)] + ([(*pods["at"], 7.0)] if pods else [])
    bay = S.once("fence_" + kind if kind != "lotus" else "fence_bay", lambda: fence_bay(kind) if kind != "lotus" else Q.fence_bay())
    c = b.mean(0)
    for run in C.runs(b, open_):
        site.wall("fence", run, 0, 3.6, thick=.4)
        for p, ang, _ in walk(run, 3.1):
            place(bay, T(*p, 0, ang))
            q = p + np.array([-math.sin(ang), math.cos(ang)]) * 1.0
            if math.dist(q, gate) > reach + 1:
                place(C.plant("hedge"), T(*q, 0, ang, (1.5, 1.0, 1.25)))
    with camp.frame(*gate, turn):
        for s in (-1, 1):
            for p, ang, _ in walk([(s * way, .6), (s * reach, .6)], 3.1):
                place(bay, T(*p, 0, 0, (1, 1, .8)))
            site.wall("fence", [(s * way, .6), (s * (reach + .3), .6)], 0, 3.4, thick=.5)
    if pods:
        g = pods["at"]
        i = np.linalg.norm(offset(b, 0) - g, axis=1).argmin()
        d = min(((np.cross(np.r_[v - u, 0], np.r_[np.array(g) - u, 0])[2] / np.linalg.norm(v - u)) ** 2 + (0 if np.dot(np.array(g) - u, v - u) >= 0 and np.dot(np.array(g) - v, u - v) >= 0 else 1e6), i, math.atan2(*(v - u)[::-1])) for i, (u, v) in enumerate(zip(b, np.roll(b, -1, 0))))
        with camp.frame(*g, d[2]):
            k = Kit(7)
            for s in (-1, 1):
                k.lathe([(.5, 0), (.5, .3), (.3, .5), (.22, 2.2), (.12, 2.6), (.001, 2.65)], "ms_ceramic_edge", (s * 6.4, .6, 0), 28)
                k.box((s * 6.4, .36, 1.4), (.05, .05, 1.2), "ms_teal", bev=.01)
            for z in (.55, 1.0, 1.45):
                k.tube([(-6.2, .6, z), (6.2, .6, z)], .02, "ms_teal", 6)
            k.grid([[(x, .6, z) for x in np.linspace(-6.2, 6.2, 6)] for z in (.3, 1.6)], "ms_field")
            k.put("SM_campus_pod_gate")
            site.wall("fence", [(-7, .6), (7, .6)], 0, 3.4)
            site.locked.append(dict(at=site.at(0, .9, 1.2, 0), message="The pod gate opens for pods only. Walk in through the main gate."))


def fence_bay(kind):
    k = Kit()
    k.box((0, 0, .25), (3.1, .42, .50), "ms_ceramic_edge", bev=.05)
    k.bar([(-1.55, -.22, .36), (1.55, -.22, .36)], .02, .03, "ms_warm_soft", bev=.004)
    X = np.linspace(-1.45, 1.45, 16)
    if kind == "reed":          # bamboo canes of uneven height
        for i, x in enumerate(X):
            h = 2.0 + .35 * math.sin(i * 2.1) + .15 * math.sin(i * 5)
            k.tube([(x, .05 * math.sin(i), .45), (x + .03 * math.sin(i * 3), .05 * math.sin(i), h)], .05, "ms_bamboo" if i % 3 else "ms_bamboo_pale", 8)
        for z in (.95, 1.75):
            k.bar([(-1.55, 0, z), (1.55, 0, z)], .06, .05, "ms_bronze")
    elif kind == "fin":         # leaning ceramic blades
        for i, x in enumerate(X[::2]):
            k.box((x, 0, 1.3), (.08, .36, 1.75), "ms_terracotta" if i % 4 else "ms_glaze_accent", .55 * math.sin(i * .9), .03)
        k.bar([(-1.55, 0, 2.2), (1.55, 0, 2.2)], .14, .08, "ms_bronze")
    elif kind == "glass":       # a wave of glass with a white hand line
        q = np.c_[np.linspace(-1.55, 1.55, 24), .12 * np.sin(np.linspace(0, TAU, 24))]
        k.band(q, .5, 2.2, "ms_glass_dense")
        k.tube(np.c_[q, np.full(24, 2.22)], .045, "ms_white_edge", 10)
        for i in (0, 12):
            k.box((*q[i], 1.3), (.05, .14, 1.7), "ms_bronze", bev=.015)
    elif kind == "hoop":        # overlapping rings
        for c in (-1.03, 0, 1.03):
            a = np.linspace(0, TAU, 41)[:-1]
            k.bar(np.c_[c + np.cos(a) * .84, np.full(40, .05 * (1 if c else -1)), 1.32 + np.sin(a) * .84], .07, .05, "ms_bronze", closed=True, up=(0, 1, 0))
        k.bar([(-1.55, 0, 2.2), (1.55, 0, 2.2)], .09, .07, "ms_ceramic_edge")
        k.box((-1.55, 0, 1.25), (.10, .16, 1.95), "ms_ceramic_edge", bev=.03)
    elif kind == "fold":        # a strip of folded paper
        q = np.array([(-1.55 + i * .62, .22 if i % 2 else -.22) for i in range(6)])
        k.band(q, .5, 2.15, "ms_ceramic", thick=.05)
        k.bar(np.c_[q, np.full(6, 2.18)], .09, .05, "ms_glaze_accent")
    elif kind == "white":       # low marble, clipped green above, three thin lines
        k.box((0, 0, .68), (3.1, .34, .40), "ms_white_edge", bev=.05)
        for z in (1.15, 1.5, 1.85, 2.2):
            k.tube([(-1.55, 0, z), (1.55, 0, z)], .018, "ms_gold", 8)
        for x in (-1.5,):
            k.bar(bezier([(x, 0, .8), (x + .05, -.25, 1.6), (x + .12, .1, 2.35)], 12), .14, .10, "ms_white_edge", up=(1, 0, 0))
    else:                       # timber slats
        for i, x in enumerate(X):
            k.box((x, 0, 1.35), (.09, .05 + .12 * (i % 2), 1.8 + .25 * math.sin(i * .8)), "ms_timber" if i % 4 else "ms_bamboo", bev=.015)
        k.bar([(-1.55, 0, .9), (1.55, 0, .9)], .07, .05, "ms_bronze")
    return k


def pool(camp, w, cover=None, ident="swimming_pool"):
    """The raised swimming garden of the first campus at the plan's size."""
    L, D = w["size"]
    turn = math.radians(w["turn"])
    with camp.frame(*w["at"], turn, (251, 238), L / 60.5, D / 31.5):
        Q.pool()
        camp.cam("pool", (224, 223.6, 2.8), (258, 242, .6), 84)
    camp.keep.append((*w["at"], max(L, D) * .55))


def size_of(g):
    """A rectangle of the plan: its two sides, the first along its turn."""
    q = S.rot(np.array(g["line"]) - g["at"], -math.radians(g["turn"]))
    return q.max(0) - q.min(0)


def sport(camp):
    """Goals, nets, hoops, lines, stands and water at the plan's grounds."""
    site, plan = camp.site, camp.plan
    for g in plan["ground"]:
        x, y, turn = *g["at"], math.radians(g["turn"])
        if g["use"] == "running_track":
            with camp.frame(x, y, turn):
                for s in (-1, 1):
                    place(S.once("goal", C.goal), T(s * 50, 0, .07, -s * HALF))
                    for v in (-3.66, 3.66):
                        site.post("sport", s * 50, v, .08, 0, 2.5)
                    site.wall("sport", [(s * 51.9, -3.7), (s * 51.9, 3.7)], 0, .6)
                for i, u in enumerate((-32, -16, 0, 16, 32)):
                    place(S.once("stand", Q.stand_bay), T(u, -52, 0, 0))
                    for j in range(4):
                        site.block("sport", (u, -52 + .85 - j * .85, .2 * (j + 1)), (14.8, .85, .4 * (j + 1)))
                    site.seat(u - 3, -51.95, .36, HALF)
                    site.seat(u + 2, -51.1, -.04, HALF)
                site.walks.append(dict(name="track", body="runner", at=[site.at(*p, 0)[:2] for p in S.stadium(177 - 6, 93 - 6, 24)], z=0))
                for b in (-.9, .3, 1.6, 2.9):
                    site.stand.append(site.at(24 * math.cos(b), 18 * math.sin(b), 0, b + math.pi) + ["pupil"])
                camp.cam("field", (-26, -49.5, 2.6), (18, 6, 1.0), 80)
            camp.veils.append((x, y, 90 if abs(math.cos(turn)) > .7 else 48, 48 if abs(math.cos(turn)) > .7 else 90))
            S.veil_masts(g["line"], 18).put("SM_campus_veil_masts_field")
            with camp.frame(x, y, turn):
                Q.veil(0, 0, 90, 48, 11.0, "field", True)
        elif g["use"] == "courts":
            courts(camp, g)
        elif g["use"] == "cricket_ground":
            a = math.atan2(*(plan["boundary"].mean(0) - g["at"])[::-1])
            r = size_of(g)[0] / 2
            with camp.frame(x - math.cos(a + .5) * (r - 21), y - math.sin(a + .5) * (r - 21), a + .5 - HALF):
                place(S.once("cricket_net", C.cricket_net), T(0, 0, 0, 0, 1))
                for i in range(4):
                    u = (i - 1.5) * 3.6
                    site.wall("sport", [(u, 0), (u, 13.6)], 0, 3.6)
                site.wall("sport", [(-5.4, 0), (5.4, 0)], 0, 3.6)
                camp.cam("cricket", (-7.5, 25, 1.7), (1.5, 8, 1.4), 78)


def courts(camp, g):
    site, (L, D) = camp.site, size_of(g)
    n = max(1, round(L / 19))
    with camp.frame(*g["at"], math.radians(g["turn"])):
        k = Kit(12)
        flat = lambda a, b, c, d, h, m: k.flat([(a, c), (b, c), (b, d), (a, d)], h, m)
        rule = lambda q, closed=False: k.bar(np.c_[np.array(q, float), np.full(len(q), .0735)], .055, .008, "ms_line", closed=closed, bev=.001)
        H = min(14, D / 2 - 2.2)
        for i in range(n):
            x = L * ((i + .5) / n - .5)
            if i % 2 == 0:
                flat(x - 7.5, x + 7.5, -H, H, .067, "ms_track")
                rule([(x - 7.5, -H), (x + 7.5, -H), (x + 7.5, H), (x - 7.5, H)], True)
                rule([(x - 7.5, 0), (x + 7.5, 0)])
                a = np.linspace(0, TAU, 49)[:-1]
                rule(np.c_[x + np.cos(a) * 1.8, np.sin(a) * 1.8], True)
                for s in (-1, 1):
                    flat(x - 2.45, x + 2.45, *sorted((s * H, s * (H - 5.8))), .070, "ms_court")
                    rule([(x - 2.45, s * H), (x - 2.45, s * (H - 5.8)), (x + 2.45, s * (H - 5.8)), (x + 2.45, s * H)])
                    b = np.linspace(0, math.pi, 25)
                    rule(np.c_[x + np.cos(b) * 1.8, s * (H - 5.8 - np.sin(b) * 1.8)])
                    c = np.linspace(-1.35, 1.35, 31)
                    rule(np.c_[x + np.sin(c) * 6.75, s * (H - 1.6 - np.cos(c) * 6.75)])
                    place(S.once("hoop", C.hoop), T(x, s * H, .06, math.pi if s < 0 else 0))
                    site.post("sport", x, s * (H + .95), .2, 0, 3)
            else:
                flat(x - 5.6, x + 5.6, -9, 9, .067, "ms_ochre")
                for h in (-9, -3, 3, 9):
                    rule([(x - 4.5, h), (x + 4.5, h)])
                for h in (-4.5, 4.5):
                    rule([(x + h, -9), (x + h, 9)])
                place(S.once("court_net", C.court_net), T(x, 0, .06, 0, (1.9, 1, .75)))
                site.block("sport", (x, 0, .6), (11.6, .12, 1.2))
        k.put("SM_campus_ground_courts")
        for i in range(n):
            x = L * ((i + .5) / n - .5) + 5
            place(S.once("bench", S.bench), T(x, D / 2 + 1.6, .02, 0))
            site.block("sport", (x, D / 2 + 1.6, .25), (4.3, .7, .48))
            site.seat(x, D / 2 + 1.6, .02, -HALF)
        site.stand.append(site.at(-L * .2, 4, 0, .4) + ["pupil"])
        site.stand.append(site.at(-L * .2 + 1.4, 5.2, 0, 3.6) + ["pupil"])
        camp.cam("courts", (-L / 2 - 2, -D / 2 - 2, 1.9), (L * .2, D * .2, .8), 82)


def pod_stop(camp, kind="leaf"):
    for g in camp.plan["ground"]:
        if g["use"] != "pod_stop":
            continue
        L, D = size_of(g)
        turn = math.radians(g["turn"]) + (HALF if D > L else 0)
        L, D = max(L, D), min(L, D)
        with camp.frame(*g["at"], turn):
            k = Kit()
            w, y = min(44, L * .72), D * .26
            if camp.style["roof"]:
                ROOFS[camp.style["roof"]](k, lambda s, d, h: (s, d + y, h), w, 6.5, 3.6, camp.style["top"], camp.style["under"])
            else:
                with_ = Kit()
                S.leaf_roof(with_, w, 7, 4.0, 1.2, 1.2, 1.5)
                with_.put("SM_campus_pod_roof", (0, y, 0))
            for x in np.linspace(-w * .4, w * .4, max(3, int(w / 8))):
                for s in (-1, 1):
                    k.tube(bezier([(x, y, 0), (x, y, 2.3), (x, y + s * 1.9, 3.75)], 10), .12, "ms_bronze", 8)
                camp.site.post("gate", x, y, .18, 0, 3)
            k.put("SM_campus_pod_stop")
            for x in (-w * .27, w * .27):
                place(S.once("bench", S.bench), T(x, y + 1.2, .06, math.pi))
                camp.site.block("gate", (x, y + 1.2, .3), (4.3, .6, .48))
                camp.site.seat(x, y + 1.1, .06, -HALF)
            for i, x in enumerate((-w * .32, 0, w * .32)):
                place(S.once("pod", S.pod), T(x, -D * .18, .06, .08 * i))
                camp.site.block("gate", (x, -D * .18, 1.1), (5.2, 2.1, 2.2), .08 * i)
        camp.keep.append((*g["at"], L * .45))


def planting(camp, seed=6, trees=60, share=.42, keep=None, height=1.0):
    ok = lambda t: not any(math.dist(t["at"], (x, y)) < r for x, y, r in camp.keep) and (keep is None or keep(t))
    S.scatter(camp.plan, keep=ok, height=height)
    S.verges(camp.plan, seed, trees=trees, share=share)


def lamps(camp, every=15.0, skip=None):
    """Lamps beside the walks, and somewhere to sit between them."""
    site, me, n = camp.site, S.once("lamp", S.lamp), 0
    solid = [offset(w["line"], 1.0) for w in camp.plan["wing"]] + [g["line"] for g in camp.plan["ground"] if g["use"] in ("pond", "lake", "swimming_pool", "courts")]
    free = lambda e, m=0: not any(S.inside(q, *e) for q in solid) and not any(math.dist(e, (x, y)) < r for x, y, r in camp.keep) and not (skip and skip(*e))
    for p in camp.plan["path"]:
        if p["w"] < 3.0 or p["kind"] in ("road", "deck"):
            continue
        for i, (q, ang, _) in enumerate(walk(p["line"], every)):
            s = 1 if i % 2 else -1
            e = q + np.array([math.sin(ang), -math.cos(ang)]) * s * (p["w"] / 2 + .7)
            if free(e) and not near_path(camp, e, .45):
                turn = ang + (-HALF if s > 0 else HALF) + math.pi
                place(me, T(*e, 0, turn))
                site.post("ground", *e, .10, 0, 3)
                site.lamp(e[0] - .9 * math.cos(turn), e[1] - .9 * math.sin(turn), 3.5, 2400, 2900, 11)
                n += 1
            e = q - np.array([math.sin(ang), -math.cos(ang)]) * s * (p["w"] / 2 + .8) + np.array([math.cos(ang), math.sin(ang)]) * 5
            if i % 3 == 1 and free(e) and not near_path(camp, e, .6):
                turn = ang + (0 if s < 0 else math.pi)
                place(S.once("bench", S.bench), T(*e, .02, turn + math.pi))
                site.block("gate", (*e, .25), (4.3, .7, .48), turn)
                site.seat(*e, .02, turn + HALF)
                camp.keep.append((*e, 1.6))
    print("path lamps", n)


def near_path(camp, e, m):
    for p in camp.plan["path"]:
        if p["kind"] == "deck":
            continue
        for a, b in zip(p["line"], p["line"][1:]):
            d = b - a
            L = d @ d
            if L < 1e-6:
                continue
            t = min(1, max(0, (np.array(e) - a) @ d / L))
            if np.linalg.norm(a + d * t - e) < p["w"] / 2 + m:
                return True
    return False


def life(camp, crowd=()):
    """Pupils on the walks, in groups on the squares, one of them always on a round of the track. crowd: (x, y, how many)."""
    site, r = camp.site, random.Random(3)
    done = 0
    for p in sorted(camp.plan["path"], key=lambda q: -q["w"]):
        n = np.linalg.norm(np.diff(p["line"], axis=0), axis=1).sum()
        if p["w"] < 2.4 or n < 22 or p["kind"] in ("deck", "road") or done > 26:
            continue
        side = (.9 if done % 2 else -.9) if p["w"] > 3.2 else 0
        q = offset(np.array(p["line"]), side, False)
        site.walks.append(dict(name="way_" + p["id"].replace(".", "_"), body="pupil", at=[site.at(*e, 0)[:2] for e in q], z=0))
        done += 1
    for x, y, n in crowd:
        for i in range(n):
            b = TAU * i / n + x
            site.stand.append(site.at(x + .62 * math.cos(b), y + .62 * math.sin(b), 0, b + math.pi) + ["pupil" if r.random() < .92 else "teacher"])
    for i, (x, y, z, q) in enumerate(camp.look.pop("drones", ())):
        site.mover(S.once("drone", S.drone), x, y, z, "circle", 0, 1.0, radius=q, speed=2.2, lift=.5, phase=i * 1.3)


def extras(camp, boards=(), taps=(), racks=(), flag=None):
    """Notice boards, drinking water, cycle racks, the mast: (x, y, turn)."""
    site = camp.site
    for x, y, t in boards:
        place(S.once("notice_board", C.notice_board), T(x, y, .05, t))
        site.block("gate", (x, y, 1.2), (2.4, .35, 2.4), t)
    for x, y, t in taps:
        place(S.once("tap_trough", C.tap_trough), T(x, y, .02, t))
        site.block("gate", (x, y, .8), (3.2, .8, 1.6), t)
    bike, r = C.external("SM_street_bicycle"), random.Random(2)
    for x, y, t in racks:
        place(S.once("cycle_rack", C.cycle_rack), T(x, y, .05, t))
        for i in range(6):
            if r.random() < .72:
                o = -2.0 + i * .8 + .16
                place(bike, T(x + o * math.cos(t), y + o * math.sin(t), .06, t + HALF + (math.pi if r.random() < .5 else 0)))
        site.block("gate", (x, y, .5), (4.6, 1.5, 1.0), t)
    if flag:
        place(S.once("bell_flag", C.bell_flag), T(*flag, .02))
        site.post("gate", *flag, .55, 0, 3)
    camp.keep += [(x, y, 2.6) for x, y, _ in (*boards, *taps, *racks)]


def only():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return args[args.index("--only") + 1].split(",") if "--only" in args else None
