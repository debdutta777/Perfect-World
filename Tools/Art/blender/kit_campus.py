"""Shared tools for the 2042 campuses one can walk in: a record of everything that stands, moves, opens, blocks or shines, and the parts that
the picture kit (kit_magischool*.py) did not need: rails with gaps, ribbon stairs, halls with doors, furniture and sports gear.

Authored in metres, X east, Y north, Z up, like kit_magischool_lib. `Site.write` exports one FBX for each mesh, the listing for
Tools/Art/unreal/bake_kit.py and the plan that lalkuthi_level.py reads (centimetres, Unreal's axes: Y turned round)."""
import json
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

import kit_magischool as S
from kit_magischool_lib import TAU, Kit, T, bezier, offset, place, smooth, walk

GLASS = {"ms_glass", "ms_glass_line", "ms_glass_dense", "ms_glass_rail", "ms_field", "ms_veil", "ms_holo", "ms_holo_soft", "ms_shield", "ms_beast", "ms_beast_stripe"}
EXT = "EXT:"


def external(name):
    """A mesh of an older kit, by its game name: only its place is written down."""
    key = EXT + name
    if key not in S.MESH:
        me = bpy.data.meshes.new(key)
        S.MESH[key] = me
    return S.MESH[key]


GREEN = {"shrub": ("SM_mahakaran_green_dark", .85), "shrub2": ("SM_mahakaran_green_croton", .95), "fern": ("SM_mahakaran_green_areca_low", .62), "flower": ("SM_mahakaran_green_bougain", .42),
         "gold": ("SM_mahakaran_green_gold", .8), "hedge": ("SM_mahakaran_green_hedge", 1.0), "palm": ("SM_mahakaran_green_areca", .8)}
TREE = {"rain_tree": (("SM_mahakaran_tree_rain_a", 15.7), ("SM_mahakaran_tree_rain_b", 12.9)), "neem": (("SM_mahakaran_tree_neem", 12.9), ("SM_mahakaran_tree_front_c", 14.0)),
        "krishnachura": (("SM_mahakaran_tree_krishna", 9.9),), "radhachura": (("SM_mahakaran_tree_radha", 11.5),), "debdaru": (("SM_renewtrees_debdaru_l0", 12.0),),
        "palm": (("SM_mahakaran_tree_palm_a", 13.9), ("SM_mahakaran_tree_palm_b", 11.5), ("SM_mahakaran_tree_palm_c", 16.3)), "small": (("SM_mahakaran_tree_small", 5.7),),
        "fig": (("SM_mahakaran_tree_fig", 13.7),)}


def vine(flowers=False):
    """A curtain of real leaves, 2.4 m wide, that hangs 1.9 m from its own height. Each leaf is a face; U holds its number (pw_shaders.LEAF_TONE)."""
    r = random.Random(7 + flowers)
    V, F, U, M = [], [], [], []

    def leaf(p, way, size, mat):
        n = len(U) // 4
        d = np.array(way, float)
        d /= np.linalg.norm(d)
        s = np.cross(d, (r.uniform(-.5, .5), -1, r.uniform(-.3, .3)))
        s /= np.linalg.norm(s)
        b = len(V)
        V.extend([p, p + d * size * .5 + s * size * .32, p + d * size, p + d * size * .5 - s * size * .32])
        F.append([b, b + 1, b + 2, b + 3])
        U.extend([(n + .5, 0), (n + .98, .5), (n + .5, 1), (n + .02, .5)])
        M.append(mat)
    for i in range(34):
        x, L = -1.25 + 2.5 * (i + r.random()) / 34, r.uniform(.5, 1.9)
        y, sway = r.uniform(-.10, .06), r.uniform(-.12, .12)
        for j in range(int(L / .065)):
            z = .15 - j * .065
            p = np.array([x + sway * (j * .065 / L) ** 2 + r.uniform(-.06, .06), y - .03 * math.sin(j), z])
            leaf(p, (r.uniform(-1, 1), r.uniform(-.9, -.1), r.uniform(-1.2, -.2)), r.uniform(.07, .13), 1 if flowers and r.random() < .33 else 0)
    me = bpy.data.meshes.new("SM_campus_green_vine" + ("_flower" if flowers else ""))
    me.from_pydata([tuple(v) for v in V], [], F)
    for n in ("mahakaran_leaf_herb", "mahakaran_petal_magenta")[:1 + flowers]:
        me.materials.append(S.slot(n))
    me.polygons.foreach_set("material_index", np.array(M, np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(U, "f").ravel())
    me.update()
    return me


def plant(kind):
    if kind.startswith("vine"):
        return S.once("plant_" + kind, lambda: vine(kind == "vine_flower"))
    name, s = GREEN[kind]
    me = external(name)
    me["own"] = s
    return me


def tree(name, height, at, seed=0):
    r = random.Random(seed * 7919 + int(at[0] * 13 + at[1] * 31))
    name = S.STAND.get(name, name)
    kinds = TREE["small"] if height < 4.5 else TREE[name]
    mesh, own = kinds[0] if name == "rain_tree" and height > 14 else r.choice(kinds)
    s = height / own
    return place(external(mesh), T(*(at if len(at) > 2 else (*at, 0)), r.random() * TAU, s * r.uniform(.94, 1.06)))


S.plant, S.tree = plant, tree
S.TREES.update(small=None, fig=None)


# ------------------------------------------------------------------ plan lines
def runs(line, cuts=(), closed=True):
    """The parts of a line that lie outside all circles (x, y, radius)."""
    q = np.asarray(line, float)[:, :2]
    if closed:
        q = np.vstack([q, q[:1]])
    if not len(cuts):
        return [q]
    out, now = [], []
    bad = lambda p: any((p[0] - x) ** 2 + (p[1] - y) ** 2 < r * r for x, y, r in cuts)
    for a, b in zip(q, q[1:]):
        m = max(1, int(np.linalg.norm(b - a) / .06))
        for i in range(m):
            p = a + (b - a) * i / m
            if bad(p):
                if len(now) > 1:
                    out.append(np.array(now))
                now = []
            elif not now or i == 0:
                now.append(p)
            else:
                last = p
                if i == m - 1 or bad(a + (b - a) * (i + 1) / m):
                    now.append(last)
    if not bad(q[-1]):
        now.append(q[-1])
    if len(now) > 1:
        out.append(np.array(now))
    if closed and len(out) > 1 and np.linalg.norm(out[0][0] - out[-1][-1]) < .1:
        out[0] = np.vstack([out.pop(), out[0][1:]])
    return [o for o in out if np.linalg.norm(np.diff(o, axis=0), axis=1).sum() > .15]


class Site:
    def __init__(self):
        self.solid, self.doors, self.locked, self.lights, self.looks = {}, [], [], [], []
        self.movers, self.lifts, self.sit, self.stand, self.walks, self.tags = [], [], [], [], [], {}

    # ---- what a body meets
    def zone(self, name):
        return self.solid.setdefault(name, Kit())

    def floor(self, zone, line, z, hole=None, thick=.30):
        self.zone(zone).plate(line, z - thick, z, "ms_dark", "ms_dark", "ms_dark", [(0, 0), (0, 1)], hole)

    def wall(self, zone, line, z0, z1, closed=False, thick=.16):
        self.zone(zone).band(line, z0, z1, "ms_dark", closed, thick)

    def block(self, zone, c, size, turn=0.0):
        self.zone(zone).box(c, size, "ms_dark", turn, .0005)

    def post(self, zone, x, y, r, z0=0.0, z1=3.0):
        a = np.arange(8) / 8 * TAU
        self.wall(zone, np.c_[x + np.cos(a) * r, y + np.sin(a) * r], z0, z1, True, .04)

    def rail(self, k, zone, line, z, cuts=(), closed=True, high=1.08, guard=2.4, glass="ms_glass_rail"):
        """A glass rail with a bronze hand line; above it the safety field keeps a body in, so nobody falls from a deck."""
        for run in runs(line, cuts, closed):
            whole = closed and not len(cuts)
            p = run[:-1] if whole else run
            k.band(p, z + .04, z + high, glass, closed=whole)
            k.tube(np.c_[p, np.full(len(p), z + high + .02)], .028, "ms_bronze", 8, whole)
            k.bar(np.c_[p, np.full(len(p), z + .03)], .07, .05, "ms_bronze", closed=whole)
            self.wall(zone, p, z - .05, z + guard, whole, .10)

    # ---- things to use
    def door(self, ident, x, y, z, turn, art="SM_campus_door", leaf=1.1, high=2.4):
        """A pair of leaves; x, y is the middle of the opening and turn runs along the wall."""
        h = (x - math.cos(turn) * leaf, y - math.sin(turn) * leaf, z)
        self.doors.append(dict(id=ident, at=self.at(*h, turn), art=art, leaf=leaf * 100 - 1, high=high * 100, thick=5.0))

    def shut(self, x, y, z, turn, message, leaves=True):
        """A door that stays shut and says why."""
        self.locked.append(dict(at=self.at(x, y, z + 1.1, turn), message=message))
        if leaves:
            for s in (0, 1):
                a = turn + math.pi * s
                place(S.once("door", door_leaf), T(x - math.cos(a) * 1.1, y - math.sin(a) * 1.1, z + .01, a))
        self.zone("locked").box((x, y, z + 1.3), (2.3, .12, 2.7), "ms_dark", turn, .0005)

    def lamp(self, x, y, z, lumens=1600, kelvin=3000, reach=9.0, group="night", cone=0, aim=(0, 0, -1), shadow=False):
        self.lights.append(dict(at=self.at(x, y, z), lumens=lumens, kelvin=kelvin, reach=reach, group=group, cone=cone, aim=[aim[0], -aim[1], aim[2]], shadow=shadow))

    def look(self, x, y, z, half, turn=0.0, ev=(8.5, 11.0, .3)):
        """A room: the eye opens up in it and no rain falls there."""
        self.looks.append(dict(at=self.at(x, y, z, turn), half=[h * 100 for h in half], ev=ev))

    def mover(self, me, x, y, z, kind, turn=0.0, s=1.0, radius=0.0, speed=0.0, lift=0.0, phase=0.0, tilt=(0, 0), solid=False):
        """kind: spin (degrees a second), circle (metres a second round x, y), line (metres a second along turn, radius to both sides), bob. lift: metres up and down."""
        self.movers.append(dict(mesh=me, at=self.at(x, y, z, turn), s=s, kind=kind, radius=radius * 100, speed=speed * (100 if kind in ("circle", "line") else 1), lift=lift * 100, phase=phase, tilt=list(tilt), solid=solid))

    @staticmethod
    def at(x, y, z, turn=None):
        p = [round(x * 100, 2), round(-y * 100, 2), round(z * 100, 2)]
        return p if turn is None else p + [round(-math.degrees(turn), 3)]

    def seat(self, x, y, z, turn):
        """A place to sit: turn is where the sitter looks."""
        self.sit.append(self.at(x, y, z, turn))

    # ---- the end
    def write(self, fbx, plan, only=None, key=None, slots=None, shared=(), extra=None):
        """key: the school whose own meshes get its name; slots: its colours for the kit's; shared: meshes of the first campus that are used as they are."""
        import pwkit
        os.makedirs(fbx, exist_ok=True)
        rows, listing, meshes = {}, [], {}
        for ob in list(bpy.context.scene.objects):
            if ob.type != "MESH":
                continue
            bpy.context.view_layer.update()
            loc, rot, s = ob.matrix_world.decompose()
            name = ob.data.name
            own = ob.data.get("own", 1.0)
            if name.startswith(EXT):
                name = name[len(EXT):]
            elif name not in meshes:
                meshes[name] = ob.data
            rows.setdefault(name, []).append([*self.at(*loc, rot.to_euler().z), *(round(v * own, 4) for v in s)])
        for name, k in self.solid.items():
            meshes["SM_campus_solid_" + name] = k.mesh("SM_campus_solid_" + name)
        for m in self.movers:
            meshes.setdefault(m["mesh"].name, m["mesh"])
        for ob in list(bpy.data.objects):  # a name still in use would be exported with a number behind it
            bpy.data.objects.remove(ob)
        pieces, names, slots = {}, {}, slots or {}
        for name, me in meshes.items():
            new = name.replace("SM_magischool_", "SM_campus_").replace(".", "_")
            if key:
                same = me in S.MESH.values() and new in shared and not any(m.name.split(".")[0] in slots for m in me.materials)
                if same:
                    names[name] = [new] + ([new + "_glass"] if new + "_glass" in shared else [])
                    continue
                for i, m in enumerate(me.materials):
                    me.materials[i] = S.slot(slots.get(m.name.split(".")[0], m.name.split(".")[0]))
                new = new.replace("SM_campus_", f"SM_campus_{key}_", 1)
            used = {me.materials[i].name.split(".")[0] for i in {p.material_index for p in me.polygons}}
            clear = used & GLASS
            parts = [(new, None)] if not clear or clear == used else [(new, False), (new + "_glass", True)]
            names[name] = [p for p, _ in parts]
            for p, want in parts:
                pieces[p] = part(me, p, want)
        for p, me in pieces.items():
            if only and not any(o in p for o in only):
                pass
            listing.append(describe(me, p))
            if not only or any(o in p for o in only):
                ob = bpy.data.objects.new(p, me)
                bpy.context.scene.collection.objects.link(ob)
                pwkit.export_fbx(ob, fbx)
                bpy.data.objects.remove(ob)
        json.dump(listing, open(f"{fbx}/kit_campus{'_' + key if key else ''}.json", "w"), indent=0)
        items = []
        for name, r in sorted(rows.items()):
            for p in names.get(name, [name]):
                items.append(dict(asset=p, at=r))
        for m in self.movers:
            m["art"] = names[m.pop("mesh").name]
        out = dict(about="Written by Tools/Art/blender/kit_campus.py. Centimetres, Unreal axes.", items=items, solids=[f"SM_campus_{key + '_' if key else ''}solid_" + n for n in self.solid], doors=self.doors, locked=self.locked,
                   lights=self.lights, looks=self.looks, movers=self.movers, lifts=self.lifts, sit=self.sit, stand=self.stand, walks=self.walks)
        out.update(extra or {})
        with open(plan, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(out).replace('}, {', '},\n{'))
        tris = {r["asset"]: r["tris"] for r in listing}
        drawn = sum(tris.get(i["asset"], 0) * len(i["at"]) for i in items)
        print("SITE", len(pieces), "meshes", sum(tris.values()), "triangles,", drawn, "drawn,", sum(len(i["at"]) for i in items), "instances,", len(self.doors), "doors,", len(self.locked), "locked")
        for n, t in sorted(tris.items(), key=lambda q: -q[1])[:14]:
            print("   ", n, t)


def part(me, name, want):
    """A copy of a mesh with only its solid or only its see-through faces, its own origin kept."""
    bm = bmesh.new()
    bm.from_mesh(me)
    slots = [m.name.split(".")[0] for m in me.materials]
    if want is not None:
        gone = [f for f in bm.faces if (slots[f.material_index] in GLASS) != want]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    looks = list(dict.fromkeys(slots[i] for i in sorted({f.material_index for f in bm.faces})))      # one slot for each look, also when two slots got the same one
    for f in bm.faces:
        f.material_index = looks.index(slots[f.material_index])
    new = bpy.data.meshes.new(name)
    bm.to_mesh(new)
    bm.free()
    for n in looks:
        new.materials.append(S.slot(n))
    new.name = name
    return new


def describe(me, name):
    v = np.empty(len(me.vertices) * 3, "f")
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) * 100
    return dict(asset=name, slots=[m.name.split(".")[0] for m in me.materials], tris=int(sum(len(p.vertices) - 2 for p in me.polygons)), min_cm=[round(float(c), 2) for c in v.min(0)], max_cm=[round(float(c), 2) for c in v.max(0)])


# ------------------------------------------------------------------ stairs
def ribbon(site, k, zone, curve, s0, floors, z0, fh, w=1.6, run=8.2, flat=1.9, side=1):
    """A stair like a hanging ribbon: 24 steps a floor, then a flat part that touches the floor. curve(s) gives the plan place at s metres; side 1
    when the floors lie to the right of the way up. Returns the middle of every flat part."""
    per, steps = run + flat, 24
    spots, P, zs = [], [], []
    S_ = np.linspace(s0, s0 + floors * per, int(floors * per / .17))
    for s in S_:
        f = min(floors - 1, int((s - s0) / per))
        P.append(curve(s))
        zs.append(z0 + f * fh + fh * min(1.0, (s - s0 - f * per) / run))
    P, zs = np.array(P), np.array(zs)
    c = np.c_[P, zs]
    hull = np.array([(-w / 2 - .03, -.02), (-w / 2, -.16), (-w * .30, -.36), (w * .30, -.36), (w / 2, -.16), (w / 2 + .03, -.02)])
    k.sweep(c - (0, 0, .12), hull, "ms_white_edge")
    for q in (-1, 1):
        e = np.c_[offset(P, q * (w / 2 - .02), False), zs]
        k.bar(e - (0, 0, .02), .05, .42, "ms_bronze")
        k.bar(e - (0, 0, .26), .03, .03, "ms_teal")
    for f in range(floors):
        for i in range(steps):
            s = s0 + f * per + (i + .5) * run / steps
            a, b = curve(s - .01), curve(s + .01)
            k.box((*curve(s), z0 + f * fh + (i + 1) * fh / steps - .035), (run / steps + .06, w - .08, .07), "ms_bamboo", math.atan2(b[1] - a[1], b[0] - a[0]), .012)
        m = np.linspace(s0 + f * per + run - .05, s0 + (f + 1) * per, 10)
        k.bar(np.c_[np.array([curve(s) for s in m]), np.full(10, z0 + (f + 1) * fh - .03)], w - .08, .06, "ms_bamboo", bev=.01)
        mid = curve(s0 + f * per + run + flat / 2)
        a, b = curve(s0 + f * per + run), curve(s0 + (f + 1) * per)
        d = (b - a) / np.linalg.norm(b - a)
        spots.append((mid + np.array([d[1], -d[0]]) * side * w / 2, mid, math.atan2(d[1], d[0])))
    # Hand rails: none where a flat part meets its floor.
    z = site.zone(zone)
    for q in (-1, 1):
        e = offset(P, q * (w / 2 - .05), False)
        keep = np.ones(len(e), bool)
        if q == side:
            for f in range(floors):
                u = S_ - (s0 + f * per + run)
                keep &= ~((u > .16) & (u < flat - .16))
        i = 0
        while i < len(e):
            j = i
            while j < len(e) and keep[j]:
                j += 1
            if j - i > 2:
                r = np.c_[e[i:j], zs[i:j]]
                k.grid(np.stack([r + (0, 0, .06), r + (0, 0, 1.0)]), "ms_glass_rail")
                k.tube(r + (0, 0, 1.03), .026, "ms_bronze", 8)
                out = offset(r, q * .08, False)
                z.grid(np.stack([r + (0, 0, -.3), r + (0, 0, 2.3), np.c_[out, r[:, 2] + 2.3], np.c_[out, r[:, 2] - .3]]), "ms_dark", cv=True)
            i = max(j, i + 1)
    a, b = offset(P, w / 2 + .03, False), offset(P, -w / 2 - .03, False)
    z.grid(np.stack([np.c_[a, zs], np.c_[b, zs], np.c_[b, zs - .28], np.c_[a, zs - .28]]), "ms_dark", cv=True)
    end = c[-1]
    d = P[-1] - P[-3]
    d /= np.linalg.norm(d)
    n = np.array([d[1], -d[0]]) * (w / 2)
    site.rail(k, zone, [end[:2] - n, end[:2] + n], end[2], closed=False)
    return spots


def round_curve(cx, cy, a, b, start=0.0, way=1):
    """An ellipse as a function of its length in metres."""
    t = np.linspace(0, TAU, 721)
    x, y = cx + a * np.cos(start + way * t), cy + b * np.sin(start + way * t)
    d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    return lambda s: np.array([np.interp(s % d[-1], d, x), np.interp(s % d[-1], d, y)])


# ------------------------------------------------------------------ parts of a hall
def door_leaf(w=1.1, h=2.4):
    """One leaf: laminated bamboo round a tall frosted light, a bronze pull and a thin line of light that is teal when the door is free."""
    k = Kit()
    w -= .01
    for x in (.065, w - .065):
        k.box((x, 0, h / 2), (.13, .05, h - .02), "ms_bamboo", bev=.008)
    for z, q in ((.10, .20), (h - .08, .14), (1.02, .10)):
        k.box((w / 2, 0, z), (w - .24, .048, q), "ms_bamboo", bev=.008)
    for z0, z1 in ((.20, .97), (1.07, h - .15)):
        k.box((w / 2, 0, (z0 + z1) / 2), (w - .26, .022, z1 - z0), "ms_frost", bev=.004)
        for i in range(5):  # a lattice of fine ribs over the light
            x = .13 + (w - .26) * (i + .5) / 5
            for s in (-1, 1):
                k.box((x, s * .017, (z0 + z1) / 2), (.022, .014, z1 - z0), "ms_timber", bev=.004)
    for s in (-1, 1):
        k.tube([(w - .09, s * .03, .78), (w - .09, s * .085, .82), (w - .09, s * .085, 1.34), (w - .09, s * .03, 1.38)], .014, "ms_bronze", 10)
        k.box((w - .025, s * .026, h / 2), (.012, .006, h - .5), "ms_teal", bev=.001)
    return k


def portal(k, x, y, z, turn, w=2.3, h=2.45, deep=.34, top=None):
    """The frame round a pair of leaves."""
    M = T(x, y, z, turn)
    for s in (-1, 1):
        k.box((0, 0, 0), (.14, deep, h + .14), "ms_bronze", bev=.02, matrix=M @ Matrix.Translation((s * (w / 2 + .07), 0, (h + .14) / 2)))
        for e in (-1, 1):
            k.box((0, 0, 0), (.022, .012, h - .3), "ms_teal_soft", bev=.003, matrix=M @ Matrix.Translation((s * (w / 2 + .07), e * deep / 2, h / 2)))
    k.box((0, 0, 0), (w + .28, deep, .14), "ms_bronze", bev=.02, matrix=M @ Matrix.Translation((0, 0, h + .07)))
    k.box((0, 0, 0), (w, deep * .7, .02), "ms_bronze", bev=.004, matrix=M @ Matrix.Translation((0, 0, .008)))
    if top and top > h + .3:
        k.box((0, 0, 0), (w + .28, .10, top - h - .14), "ms_bamboo_v", bev=.01, matrix=M @ Matrix.Translation((0, 0, (top + h + .14) / 2)))


def hall(site, name, cx, cy, L, D, H, doors, walls="lotus", top="ms_ceramic", low="ms_bamboo_v", inner=None, roof=None):
    """A tall room under a leaf roof, hollow, with working or shut doors in its long sides. doors: (side, x, id or None, message)."""
    k = Kit(len(name))
    x, y, F = L / 2, D / 2, .14
    k.plate([(-x, -y), (x, -y), (x, y), (-x, y)], 0, F, "ms_floor", "ms_lime", "ms_lime")
    k.plate([(-x - 1.6, -y - 1.8), (x + 1.6, -y - 1.8), (x + 1.6, y + 1.8), (-x - 1.6, y + 1.8)], -.02, .08, "ms_paving", "ms_lime", "ms_lime")
    (roof or S.leaf_roof)(k, L, D, H - 2.2, top=top)
    zone, wall, wy, wx = "hall_" + name, H - 1.2, y - .9, x - .9
    site.floor(zone, [(cx - x - 1.6, cy - y - 1.8), (cx + x + 1.6, cy - y - 1.8), (cx + x + 1.6, cy + y + 1.8), (cx - x - 1.6, cy + y + 1.8)], .08)
    site.floor(zone, [(cx - x, cy - y), (cx + x, cy - y), (cx + x, cy + y), (cx - x, cy + y)], F)
    for s in (-1, 1):
        gaps = sorted(d[1] for d in doors if d[0] == s)
        edges = [-wx] + [v for g in gaps for v in (g - 1.29, g + 1.29)] + [wx]
        for a, b in zip(edges[::2], edges[1::2]):
            k.band([(a, s * wy), (b, s * wy)], F, wall + .9, "ms_glass_line" if (a + b) % 3 < 1.5 else "ms_glass")
            k.box(((a + b) / 2, s * wy, F + .22), (b - a, .16, .44), "ms_ceramic_edge", bev=.03)
            k.box(((a + b) / 2, s * wy, 2.75), (b - a, .12, .12), "ms_bronze", bev=.02)
            site.wall(zone, [(cx + a, cy + s * wy), (cx + b, cy + s * wy)], 0, 5)
        for g in gaps:
            k.band([(g - 1.29, s * wy), (g + 1.29, s * wy)], F + 2.6, wall + .9, "ms_glass")
            portal(k, g, s * wy, F, 0)
            # a small leaf of ceramic keeps the rain off the door
            P = [[(g + u * (2.5 - .5 * v * v), s * (wy + .1 + v * 2.2), 3.05 + .35 * v * v - .18 * u * u) for u in np.linspace(-1, 1, 11)] for v in np.linspace(0, 1, 7)]
            k.shell(P, .07, "ms_ceramic", "ms_bamboo_pale", "ms_bronze")
            k.bar([(g - 1.1, s * (wy + .35), 2.94), (g + 1.1, s * (wy + .35), 2.94)], .05, .03, "ms_warm_soft")
            site.wall(zone, [(cx + g - 1.3, cy + s * wy), (cx + g + 1.3, cy + s * wy)], F + 2.55, 5)
            site.lamp(cx + g, cy + s * (wy + 1.0), 2.8, 900, 3000, 6)
        # the short ends: slatted bamboo, glass above
        k.box((s * wx, 0, 1.9), (.18, 2 * wy, 3.6), "ms_wall", bev=.02)
        for i in range(int(2 * wy / .32)):
            q = -wy + (i + .5) * .32
            k.box((s * (wx + .11), q, 1.85), (.05 + .06 * math.sin(i * .5) ** 2, .22, 3.5), low, bev=.015)
            k.box((s * (wx - .11), q, 1.85), (.05 + .06 * math.sin(i * .5 + 1) ** 2, .22, 3.5), low, bev=.015)
        k.band([(s * wx, -wy), (s * wx, wy)], 3.7, wall + 1.6, "ms_glass")
        site.wall(zone, [(cx + s * wx, cy - wy), (cx + s * wx, cy + wy)], 0, 5, thick=.34)
        n = max(3, int(L / 5))
        posts = []
        for i in range(n + 1):                             # no column stands before a door: it moves to the side of it
            px = -x + .6 + i * (L - 1.2) / n
            g = min(gaps, key=lambda v: abs(v - px), default=99)
            posts += [px] if abs(px - g) >= 2.1 else [g - 2.2, g + 2.2] if abs(px - g) < .6 else [g + math.copysign(2.2, px - g)]
        for px in posts:
            for d in (-1, 1):
                k.tube(bezier([(px, s * (y - .25), .1), (px, s * (y - .2), wall * .5), (px + d * L / n * .30, s * (y - .1), wall + .55)], 9), .13, "ms_bronze", 10, scale=np.linspace(1.1, .6, 9))
            site.post(zone, cx + px, cy + s * (y - .25), .14)
        k.box((0, s * wy, 4.2), (L - 1.8, .14, .22), "ms_bronze")
        m = int(L / 1.4)
        for i in range(m + 1):
            px = -wx + i * 2 * wx / m
            if all(abs(px - g) > 1.3 for g in gaps):
                k.box((px, s * wy, wall / 2), (.05, .10, wall), "ms_bronze", bev=.01)
            else:
                k.box((px, s * wy, (wall + 2.9) / 2 + .2), (.05, .10, wall - 2.9), "ms_bronze", bev=.01)
        if walls == "fins":
            for i in range(m):
                px = -wx + (i + .5) * 2 * wx / m
                k.box((px, s * (y - .30), 5.9), (.09, .46, 3.2), "ms_terracotta", s * .35, .02)
        else:
            for px in np.arange(-x + 2.6, x - 2.0, 3.05):
                place(S.once("screen_" + walls, lambda: S.screen(walls)), T(cx + px, cy + s * (y - .35), 4.4, 0 if s < 0 else math.pi))
    for px in np.linspace(-x + 3, x - 3, max(2, int(L / 7))):
        if name != "arena":
            P = np.c_[np.full(15, px), np.linspace(-D * .33, D * .33, 15), H - 2.25 + .35 * np.cos(np.linspace(-1.4, 1.4, 15))]
            k.bar(P, .22, .07, "ms_bronze", bev=.02)
            k.bar(P - (0, 0, .045), .14, .03, "ms_day", bev=.008)
    if inner:
        inner(k)
    k.put(f"SM_campus_hall_{name}", (cx, cy, 0))
    for s, g, ident, message in doors:
        if ident:
            site.door(ident, cx + g, cy + s * wy, F, 0)
        else:
            site.shut(cx + g, cy + s * wy, F, 0, message)
    return F


# ------------------------------------------------------------------ furniture and gear, pivots on the floor
def light_board(w=5.0, h=1.95, kind=0):
    """Lines of light in front of a slim bronze sill: a lesson that is still there from the last class."""
    k = Kit(kind + 1)
    k.box((0, 0, .98), (w + .2, .14, .07), "ms_bronze", bev=.02)
    k.box((0, -.02, 1.02), (w, .03, .012), "ms_core", bev=.002)
    k.grid([[(x, 0, z) for x in np.linspace(-w / 2, w / 2, 8)] for z in (1.06, 1.06 + h)], "ms_holo_soft")
    k.tube([(-w / 2, 0, 1.06), (w / 2, 0, 1.06), (w / 2, 0, 1.06 + h), (-w / 2, 0, 1.06 + h)], .007, "ms_teal", 6, True)
    for s in (-1, 1):
        k.box((s * w * .42, .03, .47), (.10, .10, .95), "ms_bronze", bev=.02)
    X = np.linspace(-w * .42, w * .42, 60)
    if kind == 0:    # a bridge and its forces
        arch = lambda x: 1.45 + .95 * (1 - (x / (w * .40)) ** 2)
        k.tube([(x, 0, arch(x)) for x in np.linspace(-w * .40, w * .40, 40)], .013, "ms_core", 6)
        k.tube([(-w * .44, 0, 1.45), (w * .44, 0, 1.45)], .010, "ms_core", 6)
        for x in np.linspace(-w * .32, w * .32, 9):
            k.tube([(x, 0, 1.45), (x, 0, arch(x))], .005, "ms_teal", 5)
            k.tube([(x, 0, 1.40), (x, 0, 1.20)], .008, "ms_warm", 5)
            k.tube([(x - .04, 0, 1.25), (x, 0, 1.19), (x + .04, 0, 1.25)], .008, "ms_warm", 5)
    elif kind == 1:  # waves
        for a, f, m in ((.35, 3.0, "ms_core"), (.20, 6.0, "ms_teal"), (.26, 4.4, "ms_warm")):
            k.tube([(x, 0, 2.0 + a * math.sin(x * f)) for x in X], .010, m, 5)
        k.tube([(-w * .44, 0, 2.0), (w * .44, 0, 2.0)], .005, "ms_teal", 5)
        k.tube([(-w * .44, 0, 1.2), (-w * .44, 0, 2.85)], .005, "ms_teal", 5)
    elif kind == 2:  # a ring of eight petals, drawn with its circles
        for q in range(8):
            p = S.rot(S.petal(.10, .72, .17, 14), TAU * q / 8)
            k.tube(np.c_[p[:, 0] - w * .2, np.zeros(len(p)), p[:, 1] + 2.0], .007, "ms_core" if q % 2 else "ms_warm", 5, True)
        a = np.linspace(0, TAU, 49)[:-1]
        for r in (.10, .42, .75):
            k.tube(np.c_[np.cos(a) * r - w * .2, np.zeros(48), np.sin(a) * r + 2.0], .005, "ms_teal", 5, True)
        for i in range(7):
            k.tube([(w * .08, 0, 2.7 - i * .2), (w * (.40 - .07 * (i * 5 % 3)), 0, 2.7 - i * .2)], .006, "ms_core" if i % 3 else "ms_warm", 5)
    elif kind in (4, 6):  # a wing in the wind: its section, the streams over it, the forces
        for h in np.linspace(-.62, .78, 9):
            k.tube([(x, 0, 2.0 + h + .46 * math.exp(-(x / 1.0) ** 2) * (1 - .7 * abs(h)) * (1 if h > -.05 else -.35)) for x in X], .007, "ms_core" if h > 0 else "ms_teal", 5)
        t = np.linspace(0, 1, 30)
        up = np.c_[-1.1 + 2.3 * t, 2.0 + .62 * np.sqrt(t) * (1 - t) ** .9 + .05 * (1 - t)]
        low = np.c_[-1.1 + 2.3 * t, 2.0 - .10 * np.sin(math.pi * t) + .05 * (1 - t)]
        k.tube([(x, -.01, z) for x, z in np.vstack([up, low[::-1]])], .014, "ms_warm", 6, True)
        for x, d in ((-.35, .62), (.1, .44), (.55, .26)):
            k.tube([(x, -.02, 2.3), (x, -.02, 2.3 + d)], .010, "ms_warm", 5)
            k.tube([(x - .05, -.02, 2.22 + d), (x, -.02, 2.31 + d), (x + .05, -.02, 2.22 + d)], .010, "ms_warm", 5)
    elif kind in (5, 7):  # a crystal of the Tower's stone: its cells and how light runs through them
        P = [(i * .62 + (j % 2) * .31 - 1.5, 1.32 + j * .42) for j in range(4) for i in range(6)]
        for i, p in enumerate(P):
            k.ball((p[0], 0, p[1]), .05 if i % 5 else .08, "ms_warm" if i % 5 == 0 else "ms_core", 8)
            for q in P[i + 1:]:
                if math.dist(p, q) < .64:
                    k.tube([(p[0], 0, p[1]), (q[0], 0, q[1])], .005, "ms_teal", 5)
    else:            # a map of water: the river and its branches
        for s, r in ((0, .020), (1, .010), (-1, .010), (2, .007), (-2, .007)):
            k.tube([(x, 0, 2.0 + .22 * math.sin(x * 1.7) + s * .22 * max(0, (x + .6)) ** .8) for x in X if s == 0 or x > -.6], r, "ms_core" if s == 0 else "ms_teal", 5)
        for x, z in ((-1.5, 2.45), (-.4, 1.5), (1.2, 2.7), (1.9, 1.35)):
            k.ball((x, 0, z), .035, "ms_warm", 10)
    return k


def notice_board():
    """Out of doors: a leaf of ceramic over a pane of moving news."""
    k = Kit()
    for s in (-1, 1):
        k.tube(bezier([(s * 1.15, .12, 0), (s * 1.2, .12, 1.2), (s * .9, .0, 2.45)], 10), .045, "ms_bronze", 10)
    k.grid([[(x, 0, z) for x in np.linspace(-1.05, 1.05, 6)] for z in (.85, 2.15)], "ms_holo")
    k.box((0, .03, 1.5), (2.14, .03, 1.36), "ms_dark", bev=.02)
    for i in range(3):
        x = -.68 + i * .68
        k.box((x, .005, 1.86), (.56, .012, .44), ("ms_teal_soft", "ms_warm_soft", "ms_teal_soft")[i], bev=.01)
        for j in range(4):
            k.box((x - .05 * (j % 2), .002, 1.52 - j * .12), (.50 - .10 * (j % 2), .012, .025), "ms_core" if j == 0 else "ms_teal", bev=.003)
    P = [[(u * 1.5, -.35 + v * .9, 2.45 + .16 * (1 - u * u) + .12 * v) for u in np.linspace(-1, 1, 13)] for v in np.linspace(0, 1, 5)]
    k.shell(P, .05, "ms_ceramic", "ms_bamboo_pale", "ms_bronze")
    return k


def tap_trough():
    """Drinking water: a long marble basin under four bronze spouts, a lotus screen behind and a small cooling rune for each tap."""
    k = Kit()
    u = np.linspace(-1, 1, 21)
    for s in (-1, 1):
        k.box((s * 1.1, 0, .36), (.22, .42, .72), "ms_terracotta", bev=.04)
    P = [[(x * 1.55, y * .30, .86 - .15 * (1 - y ** 4) * (1 - x ** 8)) for x in u] for y in np.linspace(-1, 1, 11)]
    k.shell(P, .05, "ms_marble", "ms_marble", "ms_marble")
    k.box((0, .34, 1.15), (3.2, .10, .95), "ms_ceramic_edge", bev=.04)
    for i in range(4):
        x = -1.1 + i * .733
        k.tube(bezier([(x, .30, 1.16), (x, .05, 1.20), (x, .05, 1.04)], 10), .018, "ms_bronze", 10)
        k.lathe([(.045, -.02), (.045, .02), (.001, .02)], "ms_bronze", (x, .28, 1.30), 20)
        a = np.linspace(0, TAU, 25)[:-1]
        k.tube(np.c_[x + np.cos(a) * .07, np.full(24, .285), 1.45 + np.sin(a) * .07], .005, "ms_teal", 5, True)
    k.grid([[(x, y, .735) for x in (-1.35, 1.35)] for y in (-.18, .18)], "ms_water_still")
    return k


def cycle_rack():
    k = Kit()
    k.box((0, 0, .03), (4.4, .16, .06), "ms_bronze", bev=.02)
    for i in range(6):
        x = -2.0 + i * .8
        k.tube(bezier([(x, -.05, .05), (x + .02, -.05, .95), (x + .30, .05, .95), (x + .32, .05, .05)], 18), .022, "ms_bronze", 8)
        k.box((x + .16, .0, .07), (.20, .05, .02), "ms_teal", bev=.004)
    return k


def bin_pair():
    k = Kit()
    for s, m in ((-1, "ms_terracotta"), (1, "ms_bamboo_v")):
        k.lathe([(.20, 0), (.24, .1), (.25, .75), (.22, .82), (.16, .80), (.15, .6), (.001, .6)], m, (s * .30, 0, 0), 28)
        k.lathe([(.252, .66), (.256, .68), (.252, .70)], "ms_bronze", (s * .30, 0, 0), 28)
    return k


def hall_seat():
    """One seat of the assembly hall: a folded shell of bamboo on a thin foot, rust cushion. The sitter looks to +Y."""
    k = Kit()
    P = [[(u * (.26 - .02 * v), *bezier([(.22, .45), (-.16, .41), (-.22, .52), (-.30, .98)], 14)[int(v * 13)] + np.array([0, .05 * u * u])) for u in np.linspace(-1, 1, 9)] for v in np.linspace(0, 1, 14)]
    k.shell(P, .022, "ms_bamboo_pale", "ms_timber", "ms_timber")
    k.box((0, .03, .465), (.44, .40, .05), "ms_cloth_rust", bev=.022)
    k.box((0, -.245, .74), (.42, .05, .36), "ms_cloth_rust", bev=.022)
    k.tube(bezier([(0, -.06, 0), (0, -.02, .2), (0, 0, .42)], 8), .035, "ms_bronze", 10)
    k.lathe([(.13, 0), (.13, .012), (.04, .03)], "ms_bronze", (0, -.06, 0), 20)
    return k


def dining_table():
    """Round table for six with a still ring that keeps the food warm."""
    k = Kit()
    k.lathe([(.001, .70), (.80, .70), (.86, .715), (.86, .735), (.82, .75), (.001, .75)], "ms_bamboo", sides=56)
    k.lathe([(.30, .751), (.32, .757), (.34, .751)], "ms_warm_soft", sides=40)
    k.lathe([(.001, .0), (.36, 0), (.34, .03), (.07, .10), (.055, .5), (.16, .70)], "ms_bronze", sides=32)
    r = random.Random(3)
    for i in range(4):
        b = TAU * i / 6 + .3
        x, y = math.cos(b) * .60, math.sin(b) * .60
        k.lathe([(.001, .756), (.13, .756), (.145, .775), (.135, .775), (.12, .764), (.001, .764)], "ms_steel", (x, y, 0), 28)
        k.lathe([(.001, .775), (.05, .79), (.001, .81)], ("ms_ochre", "ms_line", "ms_cloth_rust", "ms_ochre")[i], (x + .02, y, 0), 14)
        k.lathe([(.03, .756), (.035, .85), (.031, .85), (.027, .765), (.001, .765)], "ms_steel", (x + r.uniform(-.05, .05) + math.cos(b + .5) * .2, y + math.sin(b + .5) * .2, 0), 16)
    return k


def stool():
    k = Kit()
    k.lathe([(.001, .43), (.16, .43), (.185, .445), (.18, .465), (.10, .46), (.001, .455)], "ms_terracotta", sides=32)
    for i in range(3):
        b = TAU * i / 3
        k.tube(bezier([(math.cos(b) * .19, math.sin(b) * .19, 0), (math.cos(b) * .10, math.sin(b) * .10, .2), (math.cos(b) * .12, math.sin(b) * .12, .435)], 8), .014, "ms_bronze", 8)
    return k


def counter(L=9.0):
    """The serving line of the canteen: marble on bamboo, pots on warming runes, glass guard."""
    k = Kit(4)
    for i in range(int(L / .16)):
        x = -L / 2 + (i + .5) * .16
        k.box((x, -.36 - .05 * math.sin(i * .35) ** 2, .46), (.12, .10, .86), "ms_bamboo_v", bev=.015)
    k.box((0, 0, .46), (L, .66, .88), "ms_timber", bev=.02)
    k.box((0, -.05, .93), (L + .16, .92, .06), "ms_marble", bev=.02)
    k.bar([(-L / 2, -.46, .88), (L / 2, -.46, .88)], .02, .03, "ms_warm_soft", bev=.005)
    for i in range(7):
        x = -L / 2 + .8 + i * (L - 1.6) / 6
        k.lathe([(.30, .962), (.31, .968), (.27, .968)], "ms_teal" if i % 3 else "ms_warm", (x, .05, 0), 36)
        k.lathe([(.001, .97), (.18, .97), (.24, 1.02), (.25, 1.20), (.27, 1.22), (.255, 1.225), (.235, 1.20), (.001, 1.17)], "ms_bronze" if i % 2 else "ms_steel", (x, .05, 0), 36)
        k.lathe([(.23, 1.185), (.12, 1.21), (.001, 1.215)], ("ms_ochre", "ms_line", "ms_hedge", "ms_cloth_rust")[i % 4], (x, .05, 0), 24)
    k.grid([[(x, -.40, 1.0), (x, -.30, 1.42), (x, .0, 1.50)] for x in np.linspace(-L / 2 + .2, L / 2 - .2, 12)], "ms_glass_rail")
    k.tube([(-L / 2 + .2, 0, 1.51), (L / 2 - .2, 0, 1.51)], .02, "ms_bronze", 8)
    for x in np.linspace(-L / 2 + .3, L / 2 - .3, 6):
        k.tube([(x, 0, .95), (x, 0, 1.51)], .014, "ms_bronze", 8)
    return k


def lab_bench(w=2.6):
    """A bench for four: dark stone, a sink, a ring field over a small specimen, glass on a rack."""
    k = Kit(6)
    for s in (-1, 1):
        k.box((s * (w / 2 - .45), 0, .43), (.62, .78, .82), "ms_bamboo", bev=.02)
        for z in (.25, .50, .72):
            k.box((s * (w / 2 - .45), -.40, z), (.54, .015, .20), "ms_bamboo_pale", bev=.005)
            k.box((s * (w / 2 - .45), -.415, z + .05), (.18, .02, .016), "ms_bronze", bev=.004)
    k.box((0, 0, .875), (w, .95, .05), "ms_solar", bev=.012)
    k.bar([(-w / 2, -.47, .84), (w / 2, -.47, .84)], .012, .02, "ms_teal", bev=.003)
    k.lathe([(.13, .901), (.15, .915), (.11, .915)], "ms_bronze", (.15, .05, 0), 32)
    k.lathe([(.11, .905), (.001, .905)], "ms_core", (.15, .05, 0), 24)
    q = np.array([(0, .10), (.06, .05), (.045, -.07), (-.05, -.06), (-.055, .05)])
    k.grid([np.c_[q * s + (.15, .05), np.full(5, z)] for s, z in ((.05, 1.04), (1, 1.12), (.85, 1.26), (.05, 1.36))], "ms_warm", cu=True)
    k.lathe([(.20, .91), (.20, 1.45)], "ms_field", (.15, .05, 0), 32)
    a = np.linspace(0, TAU, 33)[:-1]
    k.tube(np.c_[.15 + np.cos(a) * .2, .05 + np.sin(a) * .2, np.full(32, 1.45)], .008, "ms_bronze", 6, True)
    k.box((.95, .18, 1.0), (.42, .12, .02), "ms_bamboo", bev=.004)
    for s in (-1, 1):
        k.box((.95 + s * .2, .18, .95), (.02, .12, .12), "ms_bamboo", bev=.004)
    for i in range(5):
        x = .79 + i * .08
        k.lathe([(.001, .92), (.018, .93), (.018, 1.10), (.021, 1.105)], "ms_glass_dense", (x, .18, 0), 14)
        k.lathe([(.001, .922), (.016, .93), (.016, .99 + .02 * (i % 3)), (.001, .99 + .02 * (i % 3))], ("ms_teal_soft", "ms_warm_soft", "ms_ochre")[i % 3], (x, .18, 0), 12)
    k.lathe([(.001, .902), (.10, .91), (.11, .94), (.03, 1.06), (.03, 1.14), (.036, 1.145)], "ms_glass_dense", (-.55, .18, 0), 24)
    k.lathe([(.001, .906), (.095, .913), (.102, .94), (.075, .975), (.001, .975)], "ms_teal_soft", (-.55, .18, 0), 24)
    k.box((-.95, 0, .895), (.46, .36, .012), "ms_steel", bev=.004)
    k.box((-.95, 0, .902), (.40, .30, .004), "ms_dark", bev=.001)
    k.tube(bezier([(-.95, .24, .90), (-.95, .24, 1.22), (-.95, .04, 1.22), (-.95, .04, 1.10)], 14), .014, "ms_bronze", 10)
    k.box((.55, -.22, .908), (.24, .31, .014), "ms_cloth_teal", .2, .003)
    k.box((.55, -.22, .917), (.22, .29, .006), "ms_line", .2, .002)
    return k


def hoop(h=3.05):
    k = Kit()
    k.tube(bezier([(0, .9, 0), (0, 1.1, 2.4), (0, .8, 3.3), (0, .05, 3.35)], 20), .10, "ms_bronze", 12, scale=np.linspace(1.2, .7, 20))
    k.box((0, 0, 3.45), (1.8, .04, 1.05), "ms_glass_dense", bev=.01)
    k.bar([(-.9, 0, 2.93), (.9, 0, 2.93), (.9, 0, 3.97), (-.9, 0, 3.97)], .05, .06, "ms_bronze", closed=True, up=(0, 1, 0))
    a = np.linspace(0, TAU, 33)[:-1]
    k.tube(np.c_[np.cos(a) * .23, np.sin(a) * .23 - .28, np.full(32, h)], .012, "ms_warm", 8, True)
    for i in range(12):
        b = TAU * i / 12
        for d in (-.5, .5):
            k.tube([(math.cos(b) * .23, math.sin(b) * .23 - .28, h), (math.cos(b + d) * .14, math.sin(b + d) * .14 - .28, h - .42)], .004, "ms_line", 4)
    k.lathe([(.32, 0), (.32, .05), (.14, .10)], "ms_bronze", (0, .9, 0), 24)
    return k


def court_net(w=6.1, h=1.55, low=.79):
    k = Kit()
    for s in (-1, 1):
        k.tube([(s * w / 2, 0, 0), (s * w / 2, 0, h)], .025, "ms_bronze", 10)
        k.lathe([(.16, 0), (.16, .03), (.05, .06)], "ms_bronze", (s * w / 2, 0, 0), 20)
    for z in np.linspace(low, h - .07, 12):
        k.tube([(-w / 2, 0, z), (w / 2, 0, z)], .0025, "ms_dark", 4)
    for x in np.linspace(-w / 2, w / 2, int(w / .09)):
        k.tube([(x, 0, low), (x, 0, h - .05)], .0025, "ms_dark", 4)
    k.box((0, 0, h - .035), (w, .012, .07), "ms_line", bev=.003)
    return k


def goal(w=7.32, h=2.44, deep=1.9):
    k = Kit()
    k.tube([(-w / 2, 0, 0), (-w / 2, 0, h), (w / 2, 0, h), (w / 2, 0, 0)], .06, "ms_line", 12)
    for s in (-1, 1):
        k.tube([(s * w / 2, 0, h), (s * w / 2, .7, h), (s * w / 2, deep, 0), (s * w / 2, 0, .03)], .025, "ms_steel", 8)
    f = lambda v: (.7 * v * 2, h) if v < .5 else (.7 + (deep - .7) * (v - .5) * 2, h * (1 - (v - .5) * 2))
    for v in np.linspace(.05, 1, 22):
        y, z = f(v)
        k.tube([(-w / 2, y, z), (w / 2, y, z)], .004, "ms_line", 4)
    for x in np.linspace(-w / 2, w / 2, 50):
        k.tube([(x, *f(v)) for v in (0, .5, 1)], .004, "ms_line", 4)
    return k


def cricket_net(n=3, L=22.0, w=3.6, h=3.6):
    """Practice lanes: bronze hoops, fine net, a mat and wickets in each. Batsman's end at y = 0."""
    k = Kit()
    for i in range(n + 1):
        x = (i - n / 2) * w
        for y in np.linspace(0, L * .62, 5):
            k.tube([(x, y, 0), (x, y, h)], .035, "ms_bronze", 8)
        for z in np.arange(.1, h, .28):
            k.tube([(x, 0, z), (x, L * .62, z)], .003, "ms_dark", 4)
        for y in np.arange(0, L * .62, .28):
            k.tube([(x, y, 0), (x, y, h)], .003, "ms_dark", 4)
        k.tube([(x, 0, h), (x, L * .62, h)], .025, "ms_bronze", 8)
    for z in np.arange(.1, h, .28):
        k.tube([(-n * w / 2, 0, z), (n * w / 2, 0, z)], .003, "ms_dark", 4)
    for x in np.arange(-n * w / 2, n * w / 2, .28):
        k.tube([(x, 0, 0), (x, 0, h)], .003, "ms_dark", 4)
    k.tube([(-n * w / 2, 0, h), (n * w / 2, 0, h)], .025, "ms_bronze", 8)
    for i in range(n):
        x = (i + .5 - n / 2) * w
        k.box((x, L / 2 + .6, .015), (2.4, L, .03), "ms_court" if i % 2 else "ms_hedge", bev=.008)
        for y in (1.2, 1.2 + 20.1):
            for d in (-.11, 0, .11):
                k.tube([(x + d, y, 0), (x + d, y, .71)], .018, "ms_bamboo_pale", 8)
            k.box((x, y, .72), (.24, .022, .02), "ms_bamboo_pale", bev=.004)
        for y in (2.42, 20.1):
            k.box((x, y, .032), (2.2, .05, .006), "ms_line", bev=.001)
    return k


def planter(L=3.0, D=.9, H=.5):
    k = Kit()
    a = np.linspace(0, TAU, 41)[:-1]
    q = np.c_[np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .35 * L / 2, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * D / 2]
    k.plate(q, 0, H, "ms_soil", "ms_ceramic_edge", "ms_lime", [(-.10, .10), (-.08, 0), (0, 0), (.02, .15), (-.10, .95), (-.10, 1)])
    k.bar(np.c_[offset(q, -.09), np.full(40, .03)], .03, .03, "ms_warm_soft", closed=True)
    return k


def bell_flag():
    """The assembly mast: a slim bronze stem with the school's leaf."""
    k = Kit()
    k.lathe([(.8, 0), (.8, .15), (.5, .2), (.5, .35), (.12, .4)], "ms_marble", sides=40)
    k.tube([(0, 0, .3), (0, 0, 11)], .06, "ms_bronze", 12, scale=[1.2, .5])
    P = [[(.06 + u * 2.3, .16 * math.sin(u * 5) * u, 9.3 + v * .72 + .05 * math.sin(u * 4)) for u in np.linspace(0, 1, 20)] for v in np.linspace(-1, 1, 7)]
    k.shell(P, .01, "ms_cloth_rust", "ms_cloth_rust", "ms_line")
    return k


def pool_lounger():
    k = Kit()
    q = bezier([(0, -.95, .42), (0, -.3, .36), (0, .35, .36), (0, .95, .78)], 20)
    k.bar(q, .62, .05, "ms_bamboo_pale", bev=.015, up=(0, 0, 1))
    for y in (-.6, .45):
        for s in (-1, 1):
            k.tube([(s * .27, y - .05, 0), (s * .24, y, .36)], .02, "ms_bronze", 8)
    return k


def sofa_ring(r=1.7):
    """A round seat with a small tree pot in the middle: for the open ground floor."""
    k = Kit()
    a = np.linspace(.45, TAU - .45, 48)
    k.sweep(np.c_[np.cos(a) * r, np.sin(a) * r, np.full(48, .24)], [(-.30, -.20), (.30, -.20), (.32, .16), (-.30, .20)], "ms_cloth_rust")
    k.sweep(np.c_[np.cos(a) * (r - .30), np.sin(a) * (r - .30), np.full(48, .58)], [(-.07, -.2), (.07, -.2), (.06, .22), (-.05, .22)], "ms_bamboo")
    k.lathe([(.9, 0), (1.0, .5), (.92, .55), (.90, .46), (.001, .46)], "ms_ceramic_edge", sides=40)
    k.lathe([(.90, .465), (.001, .47)], "ms_soil", sides=32)
    k.lathe([(r + .2, .02), (r + .22, .035), (r + .2, .05)], "ms_warm_soft", sides=56)
    return k


def climbing_wall(w=9.0, h=5.0):
    k = Kit(12)
    r = k.rng
    P = [[(x, -.25 * math.sin(x * .9) * math.sin(z * .8) - .1 * z, z) for x in np.linspace(-w / 2, w / 2, 19)] for z in np.linspace(.05, h, 11)]
    k.shell(P, .12, "ms_bamboo_pale", "ms_timber", "ms_bronze")
    for i in range(90):
        x, z = r.uniform(-w / 2 + .3, w / 2 - .3), r.uniform(.4, h - .3)
        y = -.25 * math.sin(x * .9) * math.sin(z * .8) - .1 * z
        k.ball((x, y - .03, z), r.uniform(.05, .11), r.choice(("ms_terracotta", "ms_ochre", "ms_cloth_teal", "ms_teal_soft")), 8, .8)
    k.box((0, -1.2, .12), (w, 2.4, .24), "ms_cloth_teal", bev=.05)
    return k
