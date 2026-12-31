"""People for the square: a school student (the player's body in third person) and the passers-by, on the skeleton of the engine's own mannequin.

Bodies and heads are the template meshes of the MetaHuman Character plug-in that ships with Unreal (exported by export_people_base.py, Epic's licence,
for use in Unreal games only). Everything one sees over them is made here: the proportions, the cloth (cut on the body, then hung by Blender's cloth
solver, so the folds are real), hair out of single locks, shoes, bags, and the painted skin. No picture of a person is used and nobody is portrayed.

  blender -b --factory-startup --python kit_people.py -- --base D:\\PWWork\\mahakaran\\s8\\mh --out D:\\PWWork\\artlab\\fbx\\people [--only student,saree] [--look D:\\..\\look]

Writes SK_people_<name>.fbx (metres, facing -Y in Blender, X forward in Unreal after the usual -90 degrees) and T_people_skin_<name>.png.
"""
import argparse
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.append(os.environ.get("PW_PIL", r"D:\TOOLS\venvs\geo\Lib\site-packages"))  # Pillow; Blender brings numpy, not this
SKIP = ("correctiveRoot", "_bck_", "_fwd_", "_in_", "_out_", "twistCor", "tricep", "bicep", "scap", "latissimus", "pec_", "wrist_", "ankle_", "knee", "toe", "FACIAL", "half", "Bulge", "_mcp", "_pip", "_dip", "_side", "_palm")
FINGERS = ("thumb", "index", "middle", "ring", "pinky")


def smooth(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------ the base
class Soup:
    """Vertices in metres, triangles with a surface each, UVs per corner, weights per vertex {bone: w}."""

    def __init__(self, v=(), f=(), m=(), uv=(), w=()):
        self.v, self.f, self.m, self.uv, self.w = np.array(v, float).reshape(-1, 3), list(f), list(m), list(uv), list(w)

    def add(self, other):
        n = len(self.v)
        self.v = np.concatenate([self.v, other.v]) if n else other.v.copy()
        self.f += [tuple(i + n for i in f) for f in other.f]
        self.m += other.m
        self.uv += other.uv
        self.w += other.w

    def part(self, keep_face):
        """The faces a test accepts, with their own vertices."""
        ids = [i for i in range(len(self.f)) if keep_face(i)]
        used = sorted({j for i in ids for j in self.f[i]})
        new = {j: k for k, j in enumerate(used)}
        return Soup(self.v[used], [tuple(new[j] for j in self.f[i]) for i in ids], [self.m[i] for i in ids], [self.uv[i] for i in ids], [self.w[j] for j in used])

    def object(self, name, surfaces=None, parts=None, join=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        names = surfaces or sorted(set(self.m))
        for n in names:
            me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        at = {n: i for i, n in enumerate(names)}
        layer = me.uv_layers.new(name="UVMap")
        ids = me.uv_layers.new(name="Part") if parts else None
        k = 0
        for p, m, uv in zip(me.polygons, self.m, self.uv):
            p.material_index, p.use_smooth = at[(join or {}).get(m, m)], True
            for c in uv:
                layer.data[k].uv = c
                if parts:
                    ids.data[k].uv = ((parts.get(m, 0) + .5) / 16, .5)
                k += 1
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        groups = {}
        for i, w in enumerate(self.w):
            for b, x in w.items():
                if x > .002:
                    if b not in groups:
                        groups[b] = ob.vertex_groups.new(name=b)
                    groups[b].add([i], x, "REPLACE")
        return ob


def load(base):
    """(armature object of the body, body soup, head soup). Extra bones are folded into the mannequin's."""
    def bring(name, lod):
        old = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(base, name + ".fbx"))
        bpy.context.view_layer.update()
        new = [o for o in bpy.data.objects if o not in old]
        rig = next(o for o in new if o.type == "ARMATURE")
        mesh = next(o for o in new if o.type == "MESH" and o.name.endswith(f"LOD{lod}"))
        return rig, mesh, new

    def fold(rig):
        table = {}
        for b in rig.data.bones:
            t = b
            while t.parent and any(s in t.name for s in SKIP):
                t = t.parent
            table[b.name] = t.name
        return table

    def soup(rig, mesh):
        table, M = fold(rig), mesh.matrix_world
        names = {g.index: table.get(g.name, "head") for g in mesh.vertex_groups}
        w = []
        for v in mesh.data.vertices:
            d = {}
            for g in v.groups:
                d[names[g.group]] = d.get(names[g.group], 0) + g.weight
            s = sum(d.values()) or 1
            w.append({k: x / s for k, x in d.items()})
        uv = mesh.data.uv_layers[0].data
        mats = [m.name.split("_")[0] for m in mesh.data.materials]
        return Soup([M @ v.co for v in mesh.data.vertices], [tuple(p.vertices) for p in mesh.data.polygons], [mats[p.material_index] for p in mesh.data.polygons],
                    [[tuple(uv[i].uv) for i in p.loop_indices] for p in mesh.data.polygons], w)
    rig, mesh, new = bring("SKM_Body", 1)
    body = soup(rig, mesh)
    where = rig.matrix_world.copy()                                 # the exporter hangs everything under an empty of one hundredth
    rig.parent, rig.matrix_world = None, where
    for o in new:
        if o is not rig:
            bpy.data.objects.remove(o)
    frig, fmesh, fnew = bring("SKM_Face", 1)
    neck = [rig.matrix_world @ rig.data.bones[n].head_local for n in ("neck_01", "head")]
    fneck = [frig.matrix_world @ frig.data.bones[n].head_local for n in ("neck_01", "head")]
    head = soup(frig, fmesh)
    head = head.part(lambda i: head.m[i] not in ("teeth", "saliva", "eyeshell", "eyelashes", "eyeEdge"))
    for w in head.w:                                                # the bust hangs on neck, shoulders and spine; the face is one piece
        pass
    head.v += np.array(neck[0] - fneck[0])
    for o in fnew:
        bpy.data.objects.remove(o)
    return rig, body, head


def bind_rim(body, head):
    """Draws the rim of the bust onto the opening of the body, so that the shoulders are one skin."""
    def rim(s):
        count = {}
        for f in s.f:
            for a, b in zip(f, f[1:] + f[:1]):
                count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + 1
        return sorted({i for e, n in count.items() if n == 1 for i in e})
    # vertices are split along UV seams: join by place first
    def welded(s):
        key, new, first = {}, [], []
        for i, p in enumerate(np.round(s.v, 5)):
            k = tuple(p)
            if k not in key:
                key[k] = len(first)
                first.append(i)
            new.append(key[k])
        return Soup(s.v[first], [tuple(new[i] for i in f) for f in s.f], s.m, s.uv, [s.w[i] for i in first])
    B, H = welded(body), welded(head)
    top = [i for i in rim(B) if B.v[i][2] > 1.1]
    low = [i for i in rim(H) if H.v[i][2] < 1.33 and H.m]
    low = [i for i in low if H.v[i][2] < np.percentile(H.v[low][:, 2], 96)]
    ang = lambda p: math.atan2(p[0], -(p[1] - .01))
    T = sorted((ang(B.v[i]), i) for i in top)
    ta = np.array([t[0] for t in T])
    move = np.zeros((len(low), 3))
    for k, i in enumerate(low):
        a = ang(H.v[i])
        j = np.searchsorted(ta, a) % len(T)
        p, q = T[j - 1], T[j]
        span = (q[0] - p[0]) % (2 * math.pi) or 1
        t = ((a - p[0]) % (2 * math.pi)) / span
        move[k] = B.v[p[1]] * (1 - t) + B.v[q[1]] * t - H.v[i]
    kd = KDTree(len(low))
    for k, i in enumerate(low):
        kd.insert(H.v[i], k)
    kd.balance()
    for i, p in enumerate(H.v):
        if p[2] > 1.40:
            continue
        near = kd.find_n(p, 6)
        far = near[0][2]
        fade = (1 - smooth(0.0, .125, far)) * (1 - smooth(1.33, 1.40, p[2]))
        if fade > 0:
            ws = [1 / (d + .002) ** 2 for _, _, d in near]
            H.v[i] = p + fade * sum(w * move[k] for w, (_, k, _) in zip(ws, near)) / sum(ws)
    # stitch: every point of the bust's rim takes the place of the nearest point of the opening, and the other way round for those left over
    kb = KDTree(len(top))
    for k, i in enumerate(top):
        kb.insert(B.v[i], k)
    kb.balance()
    used = set()
    for i in low:
        _, k, d = kb.find(H.v[i])
        if d < .02:
            H.v[i] = B.v[top[k]]
            used.add(k)
    kd = KDTree(len(low))
    for k, i in enumerate(low):
        kd.insert(H.v[i], k)
    kd.balance()
    for k, i in enumerate(top):
        if k not in used:
            q, _, d = kd.find(B.v[i])
            if d < .02:
                B.v[i] = np.array(q)
    print("BUST rim", len(low), "opening", len(top), "met", len(used), flush=True)
    return B, H


def weld(s, eps=4):
    """One vertex for every place."""
    key, new, first = {}, [], []
    for i, p in enumerate(np.round(s.v, eps)):
        k = tuple(p)
        if k not in key:
            key[k] = len(first)
            first.append(i)
        new.append(key[k])
    keep = [i for i, f in enumerate(s.f) if len({new[j] for j in f}) == len(f)]
    return Soup(s.v[first], [tuple(new[j] for j in s.f[i]) for i in keep], [s.m[i] for i in keep], [s.uv[i] for i in keep], [s.w[i] for i in first])


# ------------------------------------------------------------ proportions
def warp(p, k):
    """The build of one person, for skin and joints alike. k: tall (factor), shoulder (cm a side), hip, chest, belly (cm), arms."""
    p = np.array(p, float).reshape(-1, 3).copy()
    x, y, z = p[:, 0].copy(), p[:, 1].copy(), p[:, 2].copy()
    ax, side = np.abs(x), np.sign(x)
    arm = smooth(.155, .215, ax) * smooth(.80, .84, z + ax * .0)
    arm = np.where((z < 1.0) & (ax < .24), 0, arm)
    trunk = np.clip(ax / .145, 0, 1)
    up = smooth(1.02, 1.24, z) * (1 - smooth(1.34, 1.42, z) * .85)
    p[:, 0] += side * k.get("shoulder", 0) * .01 * np.maximum(arm, trunk * up)
    hips = smooth(.70, .84, z) * (1 - smooth(.90, 1.04, z)) * (1 - arm)
    p[:, 0] += side * trunk * k.get("hip", 0) * .01 * hips
    waist = smooth(.93, 1.0, z) * (1 - smooth(1.06, 1.16, z)) * (1 - arm)
    p[:, 0] += side * trunk * k.get("waist", 0) * .01 * waist
    front = smooth(.02, .09, -y)
    flat = k.get("chest", 0)                                       # 1: a man's chest
    bust = smooth(1.05, 1.12, z) * (1 - smooth(1.22, 1.30, z)) * (1 - arm)
    limit = -.098
    p[:, 1] = np.where(p[:, 1] < limit, p[:, 1] + (limit - p[:, 1]) * .82 * flat * bust, p[:, 1])
    belly = np.exp(-((z - 1.0) / .085) ** 2) * front * (1 - arm) * (1 - smooth(.10, .17, ax))
    p[:, 1] -= belly * k.get("belly", 0) * .01
    seat = np.exp(-((z - .83) / .07) ** 2) * smooth(.02, .08, y) * (1 - arm)
    p[:, 1] -= seat * k.get("seat", 0) * .01
    return p * k.get("tall", 1.0)


def face_shape(v, k, eyes):
    """Small changes of a head in metres before the build is applied: jaw, nose, cheeks, lips, age."""
    v = v.copy()
    c = eyes
    x, y, z = v[:, 0], v[:, 1] - c[1], v[:, 2] - c[2]
    ax = np.abs(x)
    g = lambda X, Y, Z, r: np.exp(-(((ax - X) / r[0]) ** 2 + ((y - Y) / r[1]) ** 2 + ((z - Z) / r[2]) ** 2))
    side = np.sign(x)
    v[:, 0] += side * k.get("jaw", 0) * .001 * g(.055, .03, -.075, (.03, .05, .035))
    v[:, 2] -= k.get("chin", 0) * .001 * g(0, -.01, -.115, (.035, .05, .03))
    v[:, 0] += side * k.get("cheek", 0) * .001 * g(.045, -.005, -.045, (.025, .04, .03))
    v[:, 0] += side * k.get("nose", 0) * .001 * g(.014, -.035, -.045, (.011, .025, .014))
    v[:, 1] -= k.get("nose_long", 0) * .001 * g(0, -.045, -.035, (.012, .03, .020))
    v[:, 1] -= k.get("lips", 0) * .001 * g(0, -.03, -.082, (.022, .03, .012))
    v[:, 1] -= k.get("brow", 0) * .001 * g(.02, -.01, .025, (.03, .03, .012))
    return v


# ------------------------------------------------------------ cloth
def normals(v, f):
    n = np.zeros_like(v)
    tri = np.array([t for q in f for t in ((q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1))])
    c = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
    for i in range(3):
        np.add.at(n, tri[:, i], c)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]


def relax(s, rounds, share=.5, keep=None):
    ring = [set() for _ in s.v]
    for f in s.f:
        for a, b in zip(f, f[1:] + f[:1]):
            ring[a].add(b)
            ring[b].add(a)
    A = np.array([i for i, r in enumerate(ring) for _ in r])
    B = np.array([j for r in ring for j in r])
    n = np.maximum(np.bincount(A, minlength=len(s.v)), 1)[:, None]
    for _ in range(rounds):
        m = np.zeros_like(s.v)
        np.add.at(m, A, s.v[B])
        d = (m / n - s.v) * share
        s.v = s.v + (d if keep is None else d * (1 - keep[:, None]))


def loops(s):
    """The open edges as closed rings of vertices."""
    count = {}
    for f in s.f:
        for a, b in zip(f, f[1:] + f[:1]):
            count[(a, b)] = count.get((a, b), 0) + 1
    nxt = {b: a for (a, b), n in count.items() if (b, a) not in count}
    out = []
    while nxt:
        a, b = next(iter(nxt.items()))
        ring = [a]
        del nxt[a]
        while b != ring[0] and b in nxt:
            ring.append(b)
            b = nxt.pop(b)
        out.append(ring)
    return out


def cut(body, test, surface):
    """A piece of cloth cut along the body: faces with all corners accepted. UVs are laid out afterwards."""
    ok = test(body.v)
    s = body.part(lambda i: all(ok[j] for j in body.f[i]))
    s.m = [surface] * len(s.f)
    return s


def even_edge(s, ring, z=None, plane=None):
    """Straightens a cut edge: to a height, or onto a plane (point, normal)."""
    for i in ring:
        if z is not None:
            s.v[i][2] = z
        else:
            p, n = np.array(plane[0]), np.array(plane[1])
            s.v[i] = s.v[i] - n * np.dot(s.v[i] - p, n)


def lengthen(s, ring, rows):
    """More cloth below an edge: rows is [(height, factor of width in x, in y)] seen from the middle of the ring."""
    pts = s.v[ring]
    mid = pts.mean(0)
    prev = list(ring)
    for z, fx, fy in rows:
        new = []
        for i in ring:
            p = s.v[i]
            new.append(len(s.v) + len(new))
        add = np.stack([mid[0] + (pts[:, 0] - mid[0]) * fx, mid[1] + (pts[:, 1] - mid[1]) * fy, np.full(len(ring), z)], 1)
        s.v = np.concatenate([s.v, add])
        s.w += [{} for _ in ring]
        n = len(ring)
        for k in range(n):
            a, b = prev[k], prev[(k + 1) % n]
            s.f.append((a, b, new[(k + 1) % n], new[k]))
            s.m.append(s.m[0])
            s.uv.append([(0, 0)] * 4)
        prev = new
    return prev


def hang(name, s, collider, pin, frames=34, extra=.05, stiff=12, bend=.6, gap=.004, subdivide=0, seed=1):
    """Lets Blender's cloth solver hang the piece on the body. pin: 0..1 per vertex. Returns the soup with new places."""
    ob = s.object("cloth_" + name)
    g = ob.vertex_groups.get("PIN") or ob.vertex_groups.new(name="PIN")
    for i, w in enumerate(pin):
        if w > 0:
            g.add([i], float(w), "REPLACE")
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new("Cloth", "CLOTH")
    c = m.settings
    c.quality, c.mass, c.air_damping = 7, .25, 1.5
    c.tension_stiffness = c.compression_stiffness = stiff
    c.shear_stiffness, c.bending_stiffness = stiff * .4, bend
    c.tension_damping = c.compression_damping = 12
    c.vertex_group_mass = "PIN"
    c.shrink_min = -extra
    m.collision_settings.use_self_collision = False
    m.collision_settings.distance_min = gap
    m.collision_settings.collision_quality = 3
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    s.v = np.array([v.co for v in me.vertices])
    e.to_mesh_clear()
    bpy.data.objects.remove(ob)
    sc.frame_set(1)
    return s


def push_out(s, tree, gap):
    """No cloth inside the skin."""
    for i, p in enumerate(s.v):
        q, n, _, d = tree.find_nearest(Vector(p))
        if q is None or d > .12:
            continue
        side = (Vector(p) - q).dot(n)
        if side < gap:
            s.v[i] = np.array(q + n * gap) if d < .06 else s.v[i]


def follow(s, body, only=None):
    """Weights of the skin under each point of the cloth, eased."""
    kd = KDTree(len(body.v))
    for i, p in enumerate(body.v):
        kd.insert(p, i)
    kd.balance()
    for i, p in enumerate(s.v):
        if only is not None and not only[i]:
            continue
        d = {}
        for _, j, r in kd.find_n(p, 8):
            k = 1 / (r + .008) ** 2
            for b, w in body.w[j].items():
                d[b] = d.get(b, 0) + w * k
        t = sum(d.values())
        s.w[i] = {b: w / t for b, w in d.items()}


def swing(p, hip, knee, strength=1.0):
    """Weights of a hanging skirt between the legs: the hips above, each leg on its own side, both in the middle."""
    x, _, z = p
    down = float(1 - smooth(knee, hip, z))
    left = float(smooth(-.13, .13, x))
    leg = min(.92, .10 + .85 * down) * strength
    calf = float(1 - smooth(knee - .22, knee + .03, z)) * .55
    w = {"pelvis": 1 - leg}
    for side, share in (("l", left), ("r", 1 - left)):
        w["thigh_" + side] = leg * share * (1 - calf)
        w["calf_" + side] = leg * share * calf
    return w


def limit(w, n=4):
    top = sorted(w.items(), key=lambda t: -t[1])[:n]
    t = sum(x for _, x in top) or 1
    return {b: x / t for b, x in top}


def lay_uv(s, metre=1.0, about=None):
    """Cloth UVs in metres, wrapped round the upright axis of what the point belongs to (trunk, arm or leg)."""
    n = normals(s.v, s.f)
    for i, f in enumerate(s.f):
        c = s.v[list(f)].mean(0)
        m = n[list(f)].mean(0)
        ax = abs(c[0])
        arm = about == "arms" and ax > .22 * 1.0
        if arm:
            side = np.sign(c[0])
            a = np.array([side * .66, -.10, -.74])
            u = np.cross(a, [0, 1, 0])
            u /= np.linalg.norm(u)
            w = np.cross(a, u)
            s.uv[i] = [((float(np.dot(s.v[j], u if abs(m @ w) > abs(m @ u) else w)) + side) * metre, float(np.dot(s.v[j], a)) * metre) for j in f]
        else:
            flat = abs(m[1]) >= abs(m[0])
            s.uv[i] = [(float(s.v[j][0] if flat else s.v[j][1] + 3) * metre, float(s.v[j][2]) * metre) for j in f]


# ------------------------------------------------------------ solids
def tube(points, radii, sides, surface, weights, cap=True, flat=1.0):
    """A round body along a line; radii one number or (across, along the second axis)."""
    s, pts = Soup(), [Vector(p) for p in points]
    v, w = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized()
        b = d.cross(a)
        r = radii[i] if isinstance(radii[i], (tuple, list)) else (radii[i], radii[i] * flat)
        for k in range(sides):
            t = 2 * math.pi * k / sides
            v.append(p + a * math.cos(t) * r[0] + b * math.sin(t) * r[1])
            w.append(weights[i] if isinstance(weights, list) else dict(weights))
    f, uv = [], []
    for i in range(len(pts) - 1):
        for k in range(sides):
            q = (i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k)
            f.append(q)
            uv.append([(k / sides * .3, i * .05), ((k + 1) / sides * .3, i * .05), ((k + 1) / sides * .3, i * .05 + .05), (k / sides * .3, i * .05 + .05)])
    if cap:
        f += [tuple(range(sides))[::-1], tuple((len(pts) - 1) * sides + k for k in range(sides))]
        uv += [[(math.cos(k) * .02, math.sin(k) * .02) for k in range(sides)]] * 2
    s.v, s.f, s.uv, s.w, s.m = np.array(v), f, uv, w, [surface] * len(f)
    s.f = outward(s)
    return s


def outward(s):
    c = s.v.mean(0)
    n = 0
    for f in s.f:
        a, b, d = s.v[f[0]], s.v[f[1]], s.v[f[2]]
        n += np.dot(np.cross(b - a, d - a), a - c)
    return s.f if n >= 0 else [tuple(reversed(f)) for f in s.f]


def ball(c, r, surface, w, n=12, m=8, uv=.1):
    pts, f = [], []
    for i in range(m + 1):
        t = math.pi * i / m
        for k in range(n):
            a = 2 * math.pi * k / n
            pts.append((c[0] + r[0] * math.sin(t) * math.cos(a), c[1] + r[1] * math.sin(t) * math.sin(a), c[2] + r[2] * math.cos(t)))
    for i in range(m):
        for k in range(n):
            f.append((i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n))
    s = Soup(pts, f, [surface] * len(f), [[(0, 0), (0, uv), (uv, uv), (uv, 0)]] * len(f), [dict(w) for _ in pts])
    s.f = outward(s)
    return s


def boxy(lo, hi, surface, w, round_=.02):
    """A soft box: a bag."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector([(a + b) / 2 + c * (b - a) for a, b, c in zip(lo, hi, v.co)])
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=round_, segments=3, profile=.6, affect="EDGES")
    bm.verts.index_update()
    s = Soup([v.co[:] for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces])
    s.m, s.w = [surface] * len(s.f), [dict(w) for _ in s.v]
    s.uv = [[(s.v[j][0], s.v[j][2]) for j in f] for f in s.f]
    bm.free()
    return s


# ------------------------------------------------------------ hair
def scalp_test(head, regions, eyes):
    """Which vertices of the head grow hair: the pale crown of Epic's own region map."""
    h, w, _ = regions.shape
    grow = np.zeros(len(head.v), bool)
    face = np.zeros(len(head.v), bool)
    for f, uv, m in zip(head.f, head.uv, head.m):
        if m != "head":
            continue
        for i, (u, t) in zip(f, uv):
            c = regions[int((1 - t % 1) * h) % h, int(u % 1 * w) % w]
            pale = c.min() > .54 and c.max() - c.min() < .09 and c[2] >= c[0]
            grow[i] |= pale
            face[i] |= not pale
    x, y, z = head.v[:, 0], head.v[:, 1] - eyes[1], head.v[:, 2] - eyes[2]
    behind = y > .098
    ear = (np.abs(x) > .055) & (z < .016) & (y > .045) & (y < .128)
    temple = (y > .030) & (z > .040 - .35 * np.clip(y - .030, 0, .06)) & (np.abs(x) > .05)
    return ((grow & ~face) & ((y > .050) | (z > .035)) | behind | temple) & ~ear


def locks(roots, way, tree, surface, w, rng, long, wide, lift, parts=4, up=.0):
    """Hair out of single flat locks. way(point, normal) -> direction to comb; each lock follows the head at a rising distance."""
    s = Soup()
    V, F, UV = [], [], []
    for p, n in roots:
        L = long(p) * rng.uniform(.75, 1.2)
        if L <= .002:
            continue
        q, d = Vector(p), Vector(n)
        h = lift(p) * rng.uniform(.55, 1.15)
        width = wide * rng.uniform(.7, 1.25)
        line = []
        for k in range(parts + 1):
            t = k / parts
            hit, m, _, _ = tree.find_nearest(q)
            base = hit + m * (.002 + h * math.sin(min(1, t * 1.25) * math.pi * .62))
            line.append((base, m))
            go = Vector(way(hit, m))
            go += Vector((rng.gauss(0, .16), rng.gauss(0, .16), rng.gauss(0, .16)))
            go -= m * go.dot(m)
            q = hit + go.normalized() * (L / parts)
        k0 = len(V)
        u = rng.random()
        for k, (c, m) in enumerate(line):
            a = line[min(k + 1, parts)][0] - line[max(k - 1, 0)][0]
            side = a.cross(m).normalized() * width * (1 - .85 * (k / parts) ** 2.2) * .5
            V += [c - side, c + side]
        for k in range(parts):
            a = k0 + 2 * k
            F.append((a, a + 1, a + 3, a + 2))
            UV.append([(u, k / parts), (u + .06, k / parts), (u + .06, (k + 1) / parts), (u, (k + 1) / parts)])
    s.v, s.f, s.uv, s.m = np.array([tuple(p) for p in V]), F, UV, [surface] * len(F)
    s.w = [dict(w) for _ in V]
    return s


def hair(head, grow, eyes, style, rng):
    """style: short, neat, bun, plait. Returns a soup on the head bone (the plait on the back)."""
    tree = BVHTree.FromPolygons([tuple(p) for p in head.v], [f for f, m in zip(head.f, head.m) if m == "head"])
    n = normals(head.v, [f for f, m in zip(head.f, head.m) if m == "head"])
    on = {"head": 1.0}
    top = head.v[grow][:, 2].max()
    back = head.v[grow][:, 1].max()
    centre = np.array([0, (eyes[1] + back) / 2, eyes[2] + .035])
    nape = eyes[2] - .055
    ids = np.where(grow & (head.v[:, 2] > nape))[0]
    cap = head.part(lambda i: head.m[i] == "head" and all(grow[j] and head.v[j][2] > nape - .005 for j in head.f[i]))
    cn = normals(cap.v, cap.f)
    long_hair = style in ("bun", "plait")
    cap.v += cn * (.0035 if style != "bald" else .0012)
    cap.m, cap.w = ["hair"] * len(cap.f), [dict(on) for _ in cap.v]
    cap.uv = [[(j * .37 % 1, .3) for j in f] for f in cap.f]
    out = cap
    faces = [f for f, m in zip(head.f, head.m) if m == "head" and all(grow[j] and head.v[j][2] > nape for j in f)]
    area = np.array([np.linalg.norm(np.cross(head.v[f[1]] - head.v[f[0]], head.v[f[2]] - head.v[f[0]])) for f in faces])
    pick = np.random.default_rng(rng.randrange(9999))
    count = dict(short=3000, neat=2700, bun=2100, plait=2100)[style]
    roots = []
    for i in pick.choice(len(faces), count, p=area / area.sum()):
        a, b = sorted(pick.uniform(0, 1, 2))
        f = faces[i]
        k = (a, b - a, 1 - b)
        roots.append((sum(x * head.v[j] for x, j in zip(k, f)), sum(x * n[j] for x, j in zip(k, f))))
    part = .022

    def way(p, m):
        q = np.array(p) - centre
        if style == "short":                                       # up and to the front on top, down at the sides and the back
            high = float(smooth(.02, .085, q[2]))
            return (np.sign(q[0]) * .15 + .35 * high, -1.0 * high - .1, -1.0 * (1 - high))
        if style == "neat":                                        # a parting on the left
            s = 1 if q[0] > part else -1
            high = float(smooth(.0, .08, q[2]))
            return (s * .9 * high, -.35 * high + .25 * (1 - high), -.9 * (1 - high) - .1)
        s = 1 if q[0] > 0 else -1                                   # pulled back from a middle parting
        goal = np.array([0, back + .01, eyes[2] - .01])
        d = goal - np.array(p)
        d = d / (np.linalg.norm(d) + 1e-6)
        first = float(smooth(.05, .0, abs(q[0]))) * float(smooth(.03, .09, q[2]))
        return (d[0] * (1 - first) + s * .8 * first, d[1], d[2] * (1 - .3 * first))

    def long(p):
        q = p - centre
        if long_hair:
            return .062
        high = float(smooth(.0, .075, q[2]))
        return (.016 + .036 * high) if style == "short" else (.022 + .034 * high)

    def lift(p):
        q = p - centre
        high = float(smooth(.0, .085, q[2]))
        if long_hair:
            return .004 + .004 * high
        return (.003 + .015 * high) if style == "short" else (.004 + .011 * high)
    out.add(locks(roots, way, tree, "hair", on, rng, long, .0085 if long_hair else .0070, lift))
    if long_hair:
        c = Vector((0, back + .018, eyes[2] - .012))
        if style == "bun":
            turns = []
            for i in range(150):                                    # the knot: a coil of locks
                a = i * .42
                r = .030 - .012 * abs(math.sin(i * .021 * math.pi))
                turns.append(c + Vector((math.cos(a) * r, .012 * math.sin(i * .9) + (i / 150 - .5) * .030, math.sin(a) * r)))
            out.add(tube(turns, [.0105] * len(turns), 6, "hair", on))
        else:
            line, rad, ws = [], [], []
            for i in range(46):
                t = i / 45
                line.append((c.x + .004 * math.sin(i * 1.05), c.y - .012 + .050 * math.sin(min(1, t * 2.2) * 1.3) - .012 * t, c.z - .010 - .40 * t))
                rad.append((.018 - .009 * t) * (1 + .22 * math.sin(i * 1.05 * 2)))
                k = float(smooth(.10, .5, t))
                ws.append({"head": 1 - k, "spine_05": k * (1 - float(smooth(.5, 1, t))), "spine_04": k * float(smooth(.5, 1, t))} if k > 0 else {"head": 1.0})
            out.add(tube(line, rad, 8, "hair", ws))
            out.add(ball(line[-3], (.013, .013, .012), "accent", ws[-1], 8, 6))
    return out


def moustache(head, eyes, rng, tree):
    s = []
    for i in range(150):
        x = rng.uniform(-.026, .026)
        p = Vector((x, eyes[1] - .10, eyes[2] - .0665 - abs(x) * .20 + rng.gauss(0, .0022)))
        hit, n, _, _ = tree.ray_cast(p, Vector((0, 1, 0)))
        if hit:
            s.append((np.array(hit), np.array(n)))
    return locks(s, lambda p, m: (np.sign(p[0]) * 1.0, 0, -.75), tree, "hair", {"head": 1.0}, rng, lambda p: .012, .0032, lambda p: .0035, 2)


# ------------------------------------------------------------ skin
def paint_skin(head, eyes, regions, path, tone, man, seed, size=2048):
    """The colour of a face, painted over the places of the head itself: warm where the blood is near, darker lids, lips, brows and, for a man, the beard's shadow."""
    from PIL import Image, ImageDraw
    n = 1024
    pos = np.zeros((n, n, 3), np.float32)
    got = np.zeros((n, n), bool)
    for f, uv, m in zip(head.f, head.uv, head.m):
        if m != "head":
            continue
        P = np.array([(u * n, (1 - t) * n) for u, t in uv])
        lo, hi = np.floor(P.min(0)).astype(int) - 1, np.ceil(P.max(0)).astype(int) + 1
        lo, hi = np.maximum(lo, 0), np.minimum(hi, n - 1)
        if (hi <= lo).any() or ((hi - lo) > 200).any():
            continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + .5, np.arange(lo[1], hi[1] + 1) + .5)
        a, b, c = P
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-9:
            continue
        k0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / den
        k1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / den
        k2 = 1 - k0 - k1
        ok = (k0 > -.15) & (k1 > -.15) & (k2 > -.15)
        yy, xx = np.where(ok)
        pos[yy + lo[1], xx + lo[0]] = k0[ok][:, None] * head.v[f[0]] + k1[ok][:, None] * head.v[f[1]] + k2[ok][:, None] * head.v[f[2]]
        got[yy + lo[1], xx + lo[0]] = True
    rng = np.random.default_rng(seed)

    def cloud(cells):
        g = rng.uniform(0, 1, (cells, cells)).astype(np.float32)
        return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255 - .5
    base = np.array(tone, np.float32) / 255
    col = np.ones((n, n, 3), np.float32) * base
    col *= (1 + .10 * cloud(14) + .07 * cloud(60) + .06 * cloud(300) + .05 * cloud(700))[..., None]
    x, y, z = pos[..., 0], pos[..., 1] - eyes[1], pos[..., 2] - eyes[2]
    ax = np.abs(x)
    g = lambda X, Z, rx, rz: np.exp(-((ax - X) / rx) ** 2 - ((z - Z) / rz) ** 2) * (y < .03)

    def tint(mask, c, k):
        nonlocal col
        m = (np.clip(mask, 0, 1) * k)[..., None]
        col = col * (1 - m) + col * np.array(c, np.float32) * m
    tint(g(.043, -.040, .020, .018), (1.10, .86, .80), .7)           # cheeks
    tint(g(0, -.043, .012, .014), (1.08, .88, .82), .6)              # nose
    tint(g(.032, -.002, .018, .013), (.70, .62, .62), .75)           # round the eyes
    tint(g(.032, -.013, .015, .006), (.80, .72, .72), .5)
    tint(np.exp(-((z + .125) / .03) ** 2) * (y > -.01), (.86, .84, .82), .6)  # under the chin
    reg = np.asarray(Image.fromarray((regions * 255).astype(np.uint8)).resize((n, n), Image.BILINEAR), np.float32) / 255
    # the lips: the red and brown rings of the region map lie on them; what is drawn uses their places
    lip = np.clip(1 - ((ax / .0265) ** 2 + ((z + .0815 + .0 * ax) / .0112) ** 2), 0, 1) * (y < -.004)
    lip = np.clip(lip * 3.0, 0, 1)
    tint(lip, (.86, .55, .55) if man else (.98, .46, .46), .85)
    seam = np.exp(-((z + .0812 + .03 * ax) / .0011) ** 2) * (ax < .024) * (y < -.004)
    tint(seam, (.45, .32, .32), .8)
    if man:
        beard = np.clip(smooth(-.045, -.075, z) * (1 - .0), 0, 1) * (1 - smooth(-.155, -.175, -z * -1)) * smooth(.062, .035, y + .0) * (1 - lip)
        beard = np.where(z > -.045, 0, beard) * (z > -.15)
        tint(beard, (.74, .76, .80), .55 if man > .5 else .22)
    # brows and lids: single strokes, painted large
    big = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    draw = ImageDraw.Draw(big, "RGBA")
    yy, xx = np.where(got & (y < .02) & (ax < .075) & (np.abs(z) < .06))
    P3 = pos[yy, xx]
    kd = KDTree(len(P3))
    for i, p in enumerate(P3):
        kd.insert((p[0], 0, p[2]), i)
    kd.balance()

    def pixel(px, pz):
        _, i, d = kd.find((px, 0, pz))
        return (xx[i] + .5) * size / n, (yy[i] + .5) * size / n
    r = random.Random(seed)
    for side in (-1, 1):
        for i in range(620 if man else 340):
            t = r.random()
            bx = .0125 + .040 * t
            bz = .0205 + .0065 * math.sin(min(1, t * 1.5) * 1.5) - .010 * max(0, t - .62) / .38
            thick = (.0052 if man else .0030) * (1 - .7 * t)
            bz += r.uniform(-thick, thick)
            l = r.uniform(.004, .007)
            a = pixel(side * bx, eyes[2] + bz)
            b = pixel(side * (bx + l * (.6 + .4 * t)), eyes[2] + bz + l * (.55 - .85 * t))
            if abs(a[0] - b[0]) < 60 and abs(a[1] - b[1]) < 60:
                draw.line([a, b], fill=(22, 15, 12, r.randint(90, 190)), width=2)
        # the dark root of the lashes round the opening of the eye
        lids = lash_line(head, eyes, side)
        for a, b in ((a, b) for a, b in zip(lids, lids[1:]) if abs(a[0] - b[0]) + abs(a[1] - b[1]) < .020):
            draw.line([(a[0] * size, (1 - a[1]) * size), (b[0] * size, (1 - b[1]) * size)], fill=(18, 12, 10, 225 if not man else 170), width=7 if not man else 5)
    big.save(path)


def paint_eye(path, size=512):
    """White with a little red in the corners, a dark brown iris with a darker rim."""
    from PIL import Image
    y, x = np.mgrid[0:size, 0:size] / size - .5
    r, a = np.hypot(x, y), np.arctan2(y, x)
    rng = np.random.default_rng(4)
    rays = np.interp((a + math.pi) / (2 * math.pi) * 180, np.arange(181), rng.uniform(.6, 1.35, 181))
    col = np.array([.80, .755, .72]) * (1 - .35 * smooth(.20, .5, r))[..., None] * np.array([1, .97, .95])
    iris = np.array([.215, .105, .050])[None, None] * (rays * (1.25 - .7 * smooth(.085, .155, r)))[..., None]
    k = (1 - smooth(.150, .164, r))[..., None]
    col = col * (1 - k) + iris * k
    k = (1 - smooth(.062, .070, r))[..., None]
    col = col * (1 - k) + .006 * k
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(path)


def lash_line(head, eyes, side):
    """UV places of the open edge of the lids."""
    count, uvs = {}, {}
    for f, uv, m in zip(head.f, head.uv, head.m):
        if m != "head":
            continue
        for k in range(3):
            a, b = f[k], f[(k + 1) % 3]
            e = (min(a, b), max(a, b))
            count[e] = count.get(e, 0) + 1
            uvs[a], uvs[b] = uv[k], uv[(k + 1) % 3]
    pts = []
    c = np.array([side * abs(eyes[0]), eyes[1], eyes[2]])
    near = [i for i in uvs if np.linalg.norm((head.v[i] - c)[[0, 2]]) < .021 and abs(head.v[i][2] - c[2]) < .009]
    # the lid's front edge: the points that lie farthest out towards the viewer at each bearing within the slit
    rows = {}
    for i in near:
        d = head.v[i] - c
        a = int((math.atan2(d[2] * 2.2, d[0]) + math.pi) / (2 * math.pi) * 28)
        r = np.linalg.norm(np.array([d[0], d[2] * 2.2]))
        if .010 < r < .0165 and (a not in rows or r < rows[a][0]):
            rows[a] = (r, uvs[i])
    pts = [rows[a][1] for a in sorted(rows)]
    return [p for p, q in zip(pts, pts[1:]) if abs(p[0] - q[0]) + abs(p[1] - q[1]) < .012]


# ------------------------------------------------------------ the wardrobe
def waist_of(person):
    return .93


class Person:
    def __init__(self, name, base, build, face, seed):
        self.name, self.seed, self.rng, self.k = name, seed, random.Random(seed), build
        rig, body, head = base
        self.rig = rig
        irises = np.array([head.v[j] for f, m in zip(head.f, head.m) if m == "eyeLeft" for j in f])
        eye = irises.mean(0)
        self.eyes0 = np.array([abs(eye[0]), eye[1], eye[2]])
        h = Soup(face_shape(head.v, face, self.eyes0), head.f, head.m, head.uv, head.w)
        grow = build.get("head", 1.0)                               # the head keeps nearly its own size while the body is scaled
        pivot = np.array([0, .01, 1.33])
        fade = smooth(1.33, 1.42, h.v[:, 2])[:, None]
        h.v = h.v * (1 - fade) + (pivot + (h.v - pivot) * grow) * fade
        self.head = Soup(warp(h.v, build), h.f, h.m, h.uv, [limit(w) for w in h.w])
        self.body = Soup(warp(body.v, build), body.f, ["skin"] * len(body.f), body.uv, [limit(w) for w in body.w])
        e = pivot + (self.eyes0 - pivot) * grow
        self.eyes = warp(e, build)[0]
        self.t = build.get("tall", 1.0)
        self.joints = {b.name: warp(np.array(rig.matrix_world @ b.head_local), build)[0] for b in rig.data.bones}
        self.all = Soup()                                            # the closed skin, for the cloth to lie on
        self.all.add(self.body)
        self.all.add(self.head.part(lambda i: self.head.m[i] == "head"))
        self.all = weld(self.all)
        self.tree = BVHTree.FromPolygons([tuple(p) for p in self.all.v], self.all.f)
        self.skin = Soup()
        self.cloth = Soup()
        self.hide = []
        self.collider = self.all.part(lambda i: True).object("body_" + name)
        c = self.collider.modifiers.new("Collision", "COLLISION")
        self.collider.collision.thickness_outer = .003
        self.collider.collision.cloth_friction = 12

    def z(self, x):
        return x * self.t

    def over(self):
        """The body with what it already wears."""
        return BVHTree.FromPolygons([tuple(p) for p in self.all.v] + [tuple(p) for p in self.cloth.v], self.all.f + [tuple(i + len(self.all.v) for i in f) for f in self.cloth.f])

    def trim(self, piece, above):
        """Cloth that another piece hides is not kept: it would only shine through."""
        s = self.cloth
        n, m = piece
        gone = [n <= i < m and min(s.v[j][2] for j in f) > self.z(above) for i, f in enumerate(s.f)]
        self.cloth = s.part(lambda i: not gone[i])

    def seat(self, piece, below, gap=.013):
        """The lower edge of what was put on last lies over the trousers and moves with them, or they come through it at every step."""
        s = self.cloth
        n, m = piece
        faces = s.f[n:m]
        used = sorted({j for f in faces for j in f})
        at = {j: k for k, j in enumerate(used)}
        under = BVHTree.FromPolygons([tuple(s.v[j]) for j in used], [tuple(at[j] for j in f) for f in faces])
        rim = {}
        for face in s.f[m:]:
            for i, j in zip(face, list(face[1:]) + [face[0]]):
                rim[(min(i, j), max(i, j))] = rim.get((min(i, j), max(i, j)), 0) + 1
        hem = sorted({i for e, c in rim.items() if c == 1 for i in e if s.v[i][2] < self.z(below) and self.arm_share(s.v[i][None])[0] < 0})
        s.v[hem, 2] = s.v[hem, 2].mean() - .004                     # a sewn edge is level
        for i in sorted({j for face in s.f[m:] for j in face}):
            p = s.v[i]
            if p[2] > self.z(below) or self.arm_share(p[None])[0] >= 0:
                continue
            k = float(smooth(below, below - .05, p[2] / self.t))
            q, n_, face, d = under.find_nearest(Vector(p))
            if q is None or d > .08:
                continue
            out = (Vector(p) - q).dot(n_)
            if out < gap * k:
                s.v[i] = np.array(Vector(p) + n_ * (gap * k - out))
            near = min(faces[face], key=lambda j: np.linalg.norm(s.v[j] - p))
            a, b = s.w[near] or {}, s.w[i] or {}
            if a and b:
                s.w[i] = {b_: a.get(b_, 0) * k + b.get(b_, 0) * (1 - k) for b_ in {*a, *b}}

    def arm_share(self, v):
        """How far down an arm a point lies: 0 at the shoulder, 1 at the elbow, 2 at the wrist; -1 on the trunk."""
        out = np.full(len(v), -1.0)
        for s in "lr":
            a, b, c = (self.joints[n + s] for n in ("upperarm_", "lowerarm_", "hand_"))
            side = v[:, 0] * (1 if s == "l" else -1) > abs(a[0]) - .012
            u, w = b - a, c - b
            t = ((v - a) @ u) / (u @ u)
            r = ((v - b) @ w) / (w @ w)
            down = np.where(t < 1, t, 1 + np.clip(r, 0, 3))
            near = np.linalg.norm(v - (a + np.outer(np.clip(t, 0, 1), u)), axis=1)
            far = np.linalg.norm(v - (b + np.outer(np.clip(r, 0, 1.4), w)), axis=1)
            out = np.where(side & (np.minimum(near, far) < .11 * self.t), np.maximum(down, 0), out)
        return out

    def upper(self, name, surface, hem, sleeve, neck, ease=.012, below=None, extra=.05, sim=True, open_front=.0, frames=30, sleeve_wide=.0):
        """A shirt, blouse or tunic: trunk and sleeves to a share of the arm, neck line at a height; below = rows of longer cloth."""
        B = self.all
        share = self.arm_share(B.v)
        n = normals(B.v, B.f)

        def ok(v):
            deep = np.exp(-(v[:, 0] / (.070 * self.t)) ** 4) * open_front * (v[:, 1] < 0)
            line = self.z(neck) - deep + .045 * self.t * smooth(-.02, .06, v[:, 1])
            return (v[:, 2] > self.z(hem)) & (share < sleeve) & (v[:, 2] < line) | ((share > .0) & (share < sleeve))
        s = cut(B, ok, surface)
        nn = normals(s.v, s.f)
        sh = self.arm_share(s.v)
        s.v = s.v + nn * (ease + sleeve_wide * smooth(.1, .8, sh))[:, None]
        # the trunk hangs from the chest instead of clinging to the waist
        relax(s, 26, .5, np.clip((sh > 0) * .6, 0, 1))
        rings = loops(s)
        low = max(rings, key=lambda r: -s.v[r][:, 2].mean() if len(r) > 20 else -9)
        even_edge(s, low, z=self.z(hem))
        if below:
            low = lengthen(s, low, [(self.z(z), a, b) for z, a, b in below])
        push_out(s, self.tree, ease * .7)
        top = max((r for r in rings if len(r) > 16), key=lambda r: s.v[r][:, 2].mean())
        pin = np.zeros(len(s.v))
        pin[top] = 1
        sh = np.concatenate([sh, np.full(len(s.v) - len(sh), -1)])
        pin = np.maximum(pin, (s.v[:, 2] > self.z(1.285)) * .5)
        if sim:
            hang(self.name + name, s, self.collider, pin, extra=extra, frames=frames)
            push_out(s, self.tree, .004)
        if self.cloth.f:                                            # over the trousers, not through them
            under = BVHTree.FromPolygons([tuple(p) for p in self.cloth.v], self.cloth.f)
            for _ in range(2):
                for i, p in enumerate(s.v):
                    if p[2] < self.z(waist_of(self)):
                        q, n, _, d = under.find_nearest(Vector(p))
                        if q is not None and d < .05 and (Vector(p) - q).dot(n) < .006:
                            s.v[i] = np.array(q + n * .006)
                relax(s, 1, .3)
        if sim:
            relax(s, 1, .25)
        follow(s, B, s.v[:, 2] > self.z(hem) - .001)
        for i, p in enumerate(s.v):
            if p[2] < self.z(.93) and sh[i] < 0:
                a = swing(p / self.t, .88, .45)
                k = float(smooth(.93, .84, p[2] / self.t))
                b = s.w[i] or a
                s.w[i] = {q: a.get(q, 0) * k + b.get(q, 0) * (1 - k) for q in {*a, *b}}
        lay_uv(s, 1.0, "arms")
        self.cloth.add(s)
        self.hide.append((name, hem if not below else .93, sleeve, neck))
        return s, top, rings

    def legs(self, name, surface, waist, ankle, wide=(.092, .098), ease=.012, extra=.03, sim=True):
        """Trousers: straight from the knee; wide = radius at knee and hem."""
        B = self.body
        share = self.arm_share(B.v)
        s = cut(B, lambda v: (v[:, 2] < self.z(waist)) & (v[:, 2] > self.z(ankle)) & (share < 0), surface)
        nn = normals(s.v, s.f)
        s.v = s.v + nn * ease
        relax(s, 8, .4)
        for side in "lr":
            hip, knee, foot = (self.joints[n + side] for n in ("thigh_", "calf_", "foot_"))
            sgn = 1 if side == "l" else -1
            m = (s.v[:, 0] * sgn > 0) & (s.v[:, 2] < hip[2] - .10 * self.t)
            z = s.v[m][:, 2]
            t = np.clip((hip[2] - z) / (hip[2] - foot[2]), 0, 1)
            up = np.clip((hip[2] - z) / (hip[2] - knee[2]), 0, 1)
            lo = np.clip((knee[2] - z) / (knee[2] - foot[2]), 0, 1)
            axis = np.where((z > knee[2])[:, None], hip + np.outer(up, knee - hip), knee + np.outer(lo, foot - knee))
            axis[:, 1] -= .006 * lo
            d = s.v[m][:, :2] - axis[:, :2]
            r = np.linalg.norm(d, axis=1)
            want = np.interp(t, [0, .22, .40, .56, 1], [0, wide[0] * .75, wide[0] * .97, wide[0], wide[1]]) * self.t
            k = np.maximum(want, r) / np.maximum(r, 1e-4)
            inner = np.abs(axis[:, 0]) - .008                       # the legs stay two
            q = s.v[m].copy()
            q[:, :2] = axis[:, :2] + d * k[:, None]
            q[:, 0] = np.where(q[:, 0] * sgn < .008, .008 * sgn, q[:, 0])
            s.v[m] = q
        for r in loops(s):
            z = s.v[r][:, 2].mean()
            even_edge(s, r, z=self.z(waist if z > self.z(.6) else ankle))
        pin = (s.v[:, 2] > self.z(waist - .03)).astype(float)
        if sim:
            hang(self.name + name, s, self.collider, pin, extra=extra, frames=26, stiff=14, bend=1.0)
            push_out(s, self.tree, .004)
            relax(s, 1, .25)
        follow(s, B)
        lay_uv(s)
        self.low = (len(self.cloth.f), len(self.cloth.f) + len(s.f))
        self.cloth.add(s)
        self.hide.append((name, ankle, -9, waist - .02))
        return s

    def skirt(self, name, surface, waist, hem, foot=(1.12, 1.15), folds=0.0, extra=.02, sim=True, rows=22):
        """Cloth round the hips down to a hem: the wrapped part of a saree, with its pleats in front."""
        B = self.body
        ring = []
        hips = B.v[(self.arm_share(B.v) < 0)]
        n = 120
        s = Soup()
        zs = [self.z(waist + (hem - waist) * i / rows) for i in range(rows + 1)]
        prof = []
        for z in zs:
            near = hips[np.abs(hips[:, 2] - z) < .02]
            if len(near) < 8:
                prof.append(prof[-1])
                continue
            c = np.array([0, .5 * (near[:, 1].min() + near[:, 1].max())])
            a = np.arctan2(near[:, 0], -(near[:, 1] - c[1]))
            r = np.linalg.norm(near[:, :2] - c, axis=1)
            row = np.zeros(n)
            for k in range(n):
                t = -math.pi + 2 * math.pi * k / n
                d = (a - t + math.pi) % (2 * math.pi) - math.pi
                w = np.cos(np.clip(d * 1.0, -1.5, 1.5)) * r         # the support line: cloth spans hollows
                row[k] = w.max()
            prof.append(np.concatenate([row, c]))
        prof = np.array(prof)
        peak = np.maximum.accumulate(prof[:, :n], axis=0)
        v = []
        for i, z in enumerate(zs):
            t = i / rows
            row = prof[i][:n] * (1 - .75 * smooth(.25, .6, t)) + peak[i] * .75 * smooth(.25, .6, t)
            row = row * (1 + (foot[0] - 1) * smooth(.45, 1, t)) + .010
            for k in range(n):
                a = -math.pi + 2 * math.pi * k / n
                front = math.exp(-((a - .12) / .42) ** 2)
                wave = folds * (front * math.cos(a * 34) * 1.0 + .35 * (1 - front) * math.cos(a * 9 + 1.2 * z * 6)) * smooth(.05, .4, t)
                r = row[k] + wave + folds * 1.2 * front * smooth(.2, 1, t)
                v.append((math.sin(a) * r, prof[i][n + 1] - math.cos(a) * r, z))
        s.v = np.array(v)
        for i in range(rows):
            for k in range(n):
                s.f.append((i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n))
                s.m.append(surface)
                s.uv.append([(k * .012, zs[i]), (k * .012, zs[i + 1]), ((k + 1) * .012, zs[i + 1]), ((k + 1) * .012, zs[i])])
        s.w = [{} for _ in s.v]
        s.f = outward(s)
        if sim:
            pin = (s.v[:, 2] > self.z(waist - .06)).astype(float)
            hang(self.name + name, s, self.collider, pin, extra=extra, frames=22, stiff=16, bend=1.5)
            push_out(s, self.tree, .005)
            push_out(s, self.over(), .006)
            relax(s, 1, .3)
        for i, p in enumerate(s.v):
            a = swing(p / self.t, .86, .44)
            s.w[i] = a if p[2] < self.z(.93) else {"pelvis": .6, "spine_01": .4}
        self.cloth.add(s)
        self.hide.append((name, hem, -9, waist - .02))
        return s

    def band(self, name, surface, way, width, thick=.016, across=9, folds=.006, sim=None, border=None):
        """A long cloth laid over the body along a line of points: the end of a saree, a scarf, a strap. way: [(x, y, z, width factor)]."""
        pts = [np.array(p[:3]) * self.t for p in way]
        ks = [p[3] if len(p) > 3 else 1.0 for p in way]
        line, wk = [], []
        for i in range(len(pts) - 1):
            a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
            m = max(2, int(np.linalg.norm(c - b) / .022))
            for j in range(m):
                t = j / m
                line.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
                wk.append(ks[i] * (1 - t) + ks[i + 1] * t)
        line.append(pts[-1])
        wk.append(ks[-1])
        s, v = Soup(), []
        prev, tree = None, self.over()
        for i, p in enumerate(line):
            d = Vector(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
            hit, n, _, far = tree.find_nearest(Vector(p))
            skin, sn, _, _ = self.tree.find_nearest(Vector(p))
            n = Vector(n) if n.dot(sn) > 0 else -Vector(n)
            out = (Vector(p) - hit)
            if far > .03:
                n = out.normalized() if out.dot(n) > 0 else n
            side = d.cross(n).normalized()
            if prev is not None and side.dot(prev) < 0:
                side = -side
            prev = side if prev is None else (prev * .4 + side * .6).normalized()
            side = prev
            for k in range(across):
                t = k / (across - 1) - .5
                q = Vector(p) + side * t * width * wk[i] * self.t
                h, m, _, dd = self.tree.find_nearest(q)
                over = tree.ray_cast(h + m * .11, -m, .11)[0]
                h = over if over and dd < .10 else h
                lay = thick + folds * math.cos(t * 19 + i * .05) + folds * .5
                if dd < .10:
                    r = (q - h).dot(m)
                    q = q if r > lay * 1.6 else h + m * lay
                v.append(tuple(q))
        s.v = np.array(v)
        for i in range(len(line) - 1):
            for k in range(across - 1):
                a = i * across + k
                s.f.append((a, a + 1, a + across + 1, a + across))
                edge = border and k in (0, across - 2)
                s.m.append(border if edge else surface)
                s.uv.append([(k * .05, i * .022), ((k + 1) * .05, i * .022), ((k + 1) * .05, (i + 1) * .022), (k * .05, (i + 1) * .022)])
        s.w = [{} for _ in s.v]
        relax(s, 4, .4)
        push_out(s, self.tree, thick * .6)
        follow(s, self.all)
        self.cloth.add(s)
        return s

    def shoes(self, kind="shoe", surface="leather"):
        """Shoes round the foot itself: its skin pushed out and evened, with a sole; or sandals: a sole and two straps."""
        for side in "lr":
            sgn = 1 if side == "l" else -1
            foot = self.body.part(lambda i: all(self.body.v[j][0] * sgn > 0 and self.body.v[j][2] < self.z(.085) for j in self.body.f[i]))
            v = foot.v
            lo, hi = v.min(0), v.max(0)
            b = {"foot_" + side: 1.0}
            toe = self.joints["ball_" + side][1]
            w = lambda y: {"ball_" + side: float(smooth(toe + .02, toe - .02, y)), "foot_" + side: 1 - float(smooth(toe + .02, toe - .02, y))}
            # the outline of the foot, as a sole
            ys = np.linspace(lo[1] - .010, hi[1] + .008, 16)
            left, right = [], []
            for y in ys:
                near = v[np.abs(v[:, 1] - y) < .016]
                a, c = near[:, 0].min() - .006, near[:, 0].max() + .006
                end = min(y - ys[0], ys[-1] - y)
                pinch = max(0, 1 - end / .035) ** 2 * (c - a) * .30
                left.append((a + pinch, y))
                right.append((c - pinch, y))
            ring = left + right[::-1]
            high = .020 if kind == "shoe" else .014
            P = [(x, y, 0.001) for x, y in ring] + [(x, y, high) for x, y in ring]
            n = len(ring)
            f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]
            s = Soup(P, f, ["sole"] * len(f), [[(0, 0)] * len(q) for q in f], [w(p[1]) for p in P])
            s.f = outward(s)
            self.cloth.add(s)
            if kind == "shoe":
                m, V, F, UV = 14, [], [], []
                tops = np.array([v[np.abs(v[:, 1] - y) < .018][:, 2].max() for y in ys])
                tops = np.minimum(np.maximum.accumulate(tops), self.z(.085))
                tops = np.convolve(np.pad(tops, 2, mode="edge"), np.ones(5) / 5, "valid") + .010
                for i, y in enumerate(ys):
                    lx, rx = left[i][0] + .002, right[i][0] - .002
                    c, r = (lx + rx) / 2, (rx - lx) / 2
                    end = min(1.0, (min(i, len(ys) - 1 - i) + .35) / 2.2)
                    h = high + (tops[i] - high) * math.sqrt(1 - (1 - end) ** 2)
                    for k in range(m + 1):
                        t = math.pi * k / m
                        cs, sn = math.cos(t), math.sin(t)
                        V.append((c + r * np.sign(cs) * abs(cs) ** .62, y, high - .002 + (h - high) * sn ** .80))
                for i in range(len(ys) - 1):
                    for k in range(m):
                        q = i * (m + 1) + k
                        F.append((q, q + 1, q + m + 2, q + m + 1))
                        UV.append([(k * .02, i * .02), (k * .02 + .02, i * .02), (k * .02 + .02, i * .02 + .02), (k * .02, i * .02 + .02)])
                for i in (0, len(ys) - 1):
                    F.append(tuple(i * (m + 1) + k for k in range(m + 1)))
                    UV.append([(0, 0)] * (m + 1))
                u = Soup(V, F, [surface] * len(F), UV, [w(p[1]) for p in V])
                u.f = outward(u)
                self.cloth.add(u)
            else:
                mid = v[np.abs(v[:, 1] - (toe + .012)) < .02]
                c = [mid[:, 0].min() - .004, mid[:, 0].max() + .004]
                top = mid[:, 2].max() + .010
                for y0, h in ((toe + .010, top), (toe + .060, top + .022)):
                    pts = [(c[0], y0, .012), (c[0] + .002, y0, h * .72), ((c[0] + c[1]) / 2, y0, h), (c[1] - .002, y0, h * .72), (c[1], y0, .012)]
                    self.cloth.add(tube(pts, [(.012, .002)] * 5, 6, surface, w(y0)))
        self.hide.append(("shoes" if kind == "shoe" else "sandals", 0, -9, .078 if kind == "shoe" else -1))

    def collar(self, surface="cloth_top", neck=1.33, open_=.03):
        """A shirt collar, a button strip and buttons, a breast pocket."""
        n = 40
        s, v = Soup(), []
        z0 = self.z(neck) + .034
        ring = self.head.v[(np.abs(self.head.v[:, 2] - z0) < .010) & (np.abs(self.head.v[:, 0]) < .10)]
        mid = (ring.min(0) + ring.max(0)) / 2
        half = (ring.max(0) - ring.min(0)) / 2 + .007
        # stand and fall: (width, height over the seam); the seam dips to the front
        for j, (r, z) in enumerate(((1.06, -.004), (1.03, .014), (1.04, .034), (1.10, .030), (1.20, .008), (1.27, -.012))):
            for k in range(n + 1):
                a = (.16 + (2 * math.pi - .32) * k / n)             # begins and ends in front
                dx, dy = math.sin(a), -math.cos(a)
                f = max(0, -dy)
                tip = .016 * max(0, 1 - min(k, n - k) / 6) if j >= 4 else 0
                v.append((mid[0] + dx * half[0] * r, mid[1] + dy * half[1] * r - .004 * f * (j >= 3), self.z(neck) + .012 + z - .022 * f ** 1.5 + .012 * max(0, dy) - tip))
        s.v = np.array(v)
        for j in range(5):
            for k in range(n):
                q = j * (n + 1) + k
                s.f.append((q, q + 1, q + n + 2, q + n + 1))
                s.m.append(surface)
                s.uv.append([(k * .01, j * .02), ((k + 1) * .01, j * .02), ((k + 1) * .01, j * .02 + .02), (k * .01, j * .02 + .02)])
        s.w = [{"neck_01": .45, "spine_05": .55} for _ in s.v]
        self.cloth.add(s)

    def front(self, z0, z1, surface="cloth_top", pocket=True, buttons=6):
        """Button strip on the cloth itself."""
        tree = BVHTree.FromPolygons([tuple(p) for p in self.cloth.v], self.cloth.f)

        def on(x, z, off):
            hit, n, _, _ = tree.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))
            return (hit + Vector((0, -off, 0))) if hit else None
        s = Soup()
        rows = []
        for i in range(26):
            z = self.z(z0 + (z1 - z0) * i / 25)
            p = [on(x, z, .0022) for x in (-.013, 0, .013)]
            if all(p):
                rows.append(p)
        v = [tuple(q) for r in rows for q in r]
        s.v = np.array(v)
        for i in range(len(rows) - 1):
            for k in range(2):
                a = i * 3 + k
                s.f.append((a, a + 1, a + 4, a + 3))
                s.m.append(surface)
                s.uv.append([(k * .013, i * .02), (k * .013 + .013, i * .02), (k * .013 + .013, i * .02 + .02), (k * .013, i * .02 + .02)])
        s.w = [{} for _ in v]
        follow(s, self.all)
        self.cloth.add(s)
        for i in range(buttons):
            q = on(0, self.z(z0 + (z1 - z0) * (i + .4) / buttons), .0035)
            if q:
                b = ball(q, (.0052, .0020, .0052), "button", {}, 8, 4)
                follow(b, self.all)
                self.cloth.add(b)
        if pocket:
            v = []
            for j in range(6):
                for k in range(6):
                    q = on(self.t * (.045 + .075 * k / 5), self.z(1.085 + .085 * j / 5), .0022)
                    if q:
                        v.append(tuple(q))
            if len(v) == 36:
                p = Soup(v, [(j * 6 + k, j * 6 + k + 1, j * 6 + k + 7, j * 6 + k + 6) for j in range(5) for k in range(5)], [surface] * 25,
                         [[(k * .02, j * .02), (k * .02 + .02, j * .02), (k * .02 + .02, j * .02 + .02), (k * .02, j * .02 + .02)] for j in range(5) for k in range(5)], [{} for _ in v])
                follow(p, self.all)
                self.cloth.add(p)

    def belt(self, waist, surface="leather"):
        B = np.concatenate([self.cloth.v])
        near = B[(np.abs(B[:, 2] - self.z(waist)) < .02) & (np.abs(B[:, 0]) < .22)]
        c = near[:, 1].mean()
        n, v = 48, []
        for j, z in enumerate((-.017, .017)):
            for k in range(n):
                a = 2 * math.pi * k / n
                d = np.array([math.sin(a), -math.cos(a)])
                r = ((near[:, 0] * d[0] + (near[:, 1] - c) * d[1])).max() + .004
                v.append((d[0] * r, c + d[1] * r, self.z(waist) + z))
        s = Soup(v, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], [surface] * n, [[(0, 0), (.02, 0), (.02, .03), (0, .03)]] * n, [{"pelvis": .5, "spine_01": .5} for _ in v])
        s.f = outward(s)
        self.cloth.add(s)
        self.cloth.add(boxy((-.018, v[0][1] - .008, self.z(waist) - .017), (.018, v[0][1] + .004, self.z(waist) + .017), "metal", {"pelvis": .5, "spine_01": .5}, .003))

    def finish(self, out, look=None, tone=(150, 100, 70), man=0.0, hair_style="short", regions=None, tash=False, glasses=False):
        """Joins what is seen, puts it on the skeleton and writes it."""
        # skin that no cloth covers
        share = self.arm_share(self.body.v)
        v = self.body.v
        gone = np.zeros(len(v), bool)
        for name, low, sleeve, high in self.hide:
            if sleeve > -5:
                gone |= (v[:, 2] > self.z(low + .02)) & (v[:, 2] < self.z(high - .05)) & (share < 0)
                gone |= (share >= 0) & (share < sleeve - .16)
            else:
                gone |= (v[:, 2] > self.z(low) + .02) & (v[:, 2] < self.z(high)) & (share < 0) if name != "shoes" else (v[:, 2] < self.z(high - .012))
        skin = self.body.part(lambda i: not all(gone[j] for j in self.body.f[i]))
        S = Soup()
        S.add(skin)
        h = self.head
        if self.bare_bust is False:
            hh = h.part(lambda i: h.m[i] != "head" or max(h.v[j][2] for j in h.f[i]) > self.z(self.bust))
        else:
            hh = h.part(lambda i: True)
        names = dict(head="face", eyeLeft="eye", eyeRight="eye", cartilage="inner")
        hh.m = [names.get(m, "face") for m in hh.m]
        S.add(hh)
        H = Soup(self.head.v, self.head.f, self.head.m, self.head.uv, self.head.w)
        grow = scalp_test(H, regions, self.eyes)
        S.add(hair(H, grow, self.eyes, hair_style, self.rng))
        tree = BVHTree.FromPolygons([tuple(p) for p in H.v], [f for f, m in zip(H.f, H.m) if m == "head"])
        if tash:
            S.add(moustache(H, self.eyes, self.rng, tree))
        if glasses:
            on = {"head": 1.0}
            e = self.eyes
            for s in (-1, 1):
                ring = [(s * e[0] + .0215 * math.cos(a), e[1] - .030 + .004 * abs(math.cos(a)) * (1 if math.cos(a) * s > 0 else 0), e[2] - .003 + .0165 * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(21)]]
                S.add(tube(ring, [.0011] * 21, 5, "metal", on))
                S.add(tube([(s * (e[0] + .0215), e[1] - .026, e[2]), (s * .070, e[1] - .008, e[2] + .003), (s * .074, e[1] + .070, e[2] + .004)], [.0011] * 3, 5, "metal", on))
            S.add(tube([(-.0105, e[1] - .030, e[2]), (0, e[1] - .034, e[2] + .003), (.0105, e[1] - .030, e[2])], [.0011] * 3, 5, "metal", on))
        S.add(self.cloth)
        S.w = [limit(w) or {"pelvis": 1.0} for w in S.w]
        if min(len(w) for w in S.w) == 0:
            S.w = [w or {"pelvis": 1.0} for w in S.w]
        paint_skin(self.head, self.eyes, regions, os.path.join(out, f"T_people_skin_{self.name}.png"), tone, man, self.seed)
        order = ["face", "skin", "eye", "inner", "hair", "cloth_top", "cloth_low", "border", "accent", "leather", "sole", "button", "metal", "bag"]
        ob = S.object("SK_people_" + self.name, ["face", "eye", "hair", "wear"] if not look else [m for m in order if m in set(S.m)], PARTS, None if look else JOIN)
        extra = set(S.m) - set(order)
        if extra:
            raise RuntimeError(f"unknown surfaces {extra}")
        rig = self.skeleton()
        ob.parent = rig
        ob.matrix_parent_inverse = rig.matrix_world.inverted()
        m = ob.modifiers.new("Armature", "ARMATURE")
        m.object = rig
        bpy.data.objects.remove(self.collider)
        if not look:
            export(rig, ob, os.path.join(out, f"SK_people_{self.name}.fbx"))
        print("PERSON", self.name, "vertices", len(S.v), "triangles", sum(len(f) - 2 for f in S.f), "surfaces", [x.name for x in ob.data.materials],
              "height", round(float(S.v[:, 2].max()), 3), flush=True)
        if look:
            picture(ob, os.path.join(look, self.name), os.path.join(out, f"T_people_skin_{self.name}.png"), tone, self.eyes)
        bpy.data.objects.remove(ob)
        bpy.data.objects.remove(rig)

    bare_bust, bust = True, 0.0

    def skeleton(self):
        """The mannequin's bones at this person's joints; the turn of every bone stays Epic's."""
        rig = self.rig.copy()
        rig.data = self.rig.data.copy()
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        for o in bpy.context.selected_objects:
            o.select_set(False)
        rig.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        inv = rig.matrix_world.inverted()
        eb = rig.data.edit_bones
        for b in list(eb):
            if any(s in b.name for s in SKIP):
                eb.remove(b)
        for b in eb:
            b.use_connect = False
        place = {b.name: inv @ Vector(self.joints[b.name]) for b in eb}
        for b in eb:
            d = place[b.name] - b.head
            m = b.matrix.copy()
            L = b.length
            m.translation = place[b.name]
            b.matrix = m
            b.length = L
        bpy.ops.object.mode_set(mode="OBJECT")
        rig.name = "root"
        return rig


def export(rig, ob, path):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    rig.select_set(True)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = rig
    old = bpy.data.objects.get("root")
    if old and old is not rig:
        old.name = "root_base"
    rig.name = "root"
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE",
                             primary_bone_axis="Y", secondary_bone_axis="X", apply_scale_options="FBX_SCALE_NONE", use_tspace=False, path_mode="STRIP")


# ------------------------------------------------------------ a look at the result
def picture(ob, stem, skin, tone, eyes):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 40, True
    sc.view_settings.view_transform = "AgX"
    colours = dict(skin=tone, eye=(230, 226, 220), inner=(170, 90, 80), hair=(14, 11, 10), cloth_top=(214, 216, 220), cloth_low=(44, 52, 74), border=(190, 140, 40), accent=(150, 30, 40),
                   leather=(24, 20, 18), sole=(16, 15, 15), button=(230, 228, 220), metal=(170, 150, 90), bag=(34, 60, 96))
    for i, m in enumerate(ob.data.materials):
        n = m.copy()
        n.use_nodes = True
        ob.data.materials[i] = n
        b = n.node_tree.nodes["Principled BSDF"]
        base = m.name.split(".")[0]
        b.inputs["Roughness"].default_value = dict(eye=.1, face=.48, skin=.5, hair=.38, leather=.35).get(base, .85)
        if base in ("face", "eye"):
            t = n.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(skin if base == "face" else os.path.join(os.path.dirname(skin), "T_people_eye.png"))
            n.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        else:
            c = colours[base]
            b.inputs["Base Color"].default_value = (*[(x / 255) ** 2.2 for x in c], 1)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .82, .95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .8
    made = []
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.5, .05
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(-32))
    sc.collection.objects.link(sun)
    made.append(sun)
    top = max(v.co.z for v in ob.data.vertices)

    def shot(n, at, to, w_, h_, lens):
        c = bpy.data.objects.new(n, bpy.data.cameras.new(n))
        c.data.lens = lens
        sc.collection.objects.link(c)
        c.matrix_world = Matrix.Translation(at) @ (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.camera = c
        sc.render.resolution_x, sc.render.resolution_y = w_, h_
        sc.render.filepath = f"{stem}_{n}.png"
        bpy.ops.render.render(write_still=True)
        made.append(c)
    shot("a", (-.9, -3.1, 1.25), (0, 0, top * .5), 520, 900, 58)
    shot("b", (1.0, 3.1, 1.45), (0, 0, top * .5), 520, 900, 58)
    shot("c", (-.32, -.72, float(eyes[2]) + .03), (0, -.02, float(eyes[2]) - .03), 720, 900, 62)
    for o in made:
        bpy.data.objects.remove(o)


# ------------------------------------------------------------ who
# bake_people.py reads the part of "wear" from the second UV set, in this order
PARTS = {n: i for i, n in enumerate(("skin", "inner", "cloth_top", "cloth_low", "border", "accent", "leather", "sole", "button", "metal", "bag"))}
JOIN = {n: "wear" for n in PARTS}
MAN = dict(tall=1.095, shoulder=2.6, hip=-1.4, waist=1.0, chest=1.0, seat=2.0, head=.985)
WOMAN = dict(tall=1.02, head=.97)


def student(P):
    P.legs("trousers", "cloth_low", .985, .055, (.070, .073))
    P.upper("shirt", "cloth_top", .84, .62, 1.345, ease=.014, extra=.05, sleeve_wide=.012)
    P.seat(P.low, .94)
    P.trim(P.low, .885)
    P.collar(neck=1.335)
    P.front(.85, 1.30)
    P.shoes()
    for s in (-1, 1):
        P.band(f"strap{s}", "bag", [(s * .085, .10, 1.02), (s * .085, .115, 1.20), (s * .088, .06, 1.335), (s * .092, -.03, 1.33), (s * .098, -.105, 1.22), (s * .118, -.09, 1.09), (s * .150, .0, 1.00), (s * .12, .10, .97)], .040, .020, 4, 0)
    t = P.t
    back = max(p[1] for p in P.cloth.v if abs(p[0]) < .05 and 1.1 * t < p[2] < 1.25 * t)
    P.cloth.add(boxy((-.145 * t, back - .004, .93 * t), (.145 * t, back + .115, 1.30 * t), "bag", {"spine_04": .7, "spine_03": .3}, .035))
    P.cloth.add(boxy((-.115 * t, back + .085, .95 * t), (.115 * t, back + .150, 1.12 * t), "bag", {"spine_04": .6, "spine_03": .4}, .025))


def office(P):
    P.legs("trousers", "cloth_low", .990, .05, (.076, .078))
    P.upper("shirt", "cloth_top", .982, .70, 1.345, ease=.014, extra=.06, sleeve_wide=.012)
    P.collar(neck=1.335)
    P.front(1.0, 1.30)
    P.belt(.976)
    P.shoes()


def kurta(P):
    P.legs("pyjama", "cloth_low", .95, .06, (.092, .070), extra=.05)
    P.upper("kurta", "cloth_top", .86, 1.72, 1.36, ease=.017, below=[(.80, 1.02, 1.04), (.74, 1.05, 1.10), (.68, 1.08, 1.16), (.62, 1.10, 1.22), (.56, 1.12, 1.27), (.50, 1.14, 1.32)], extra=.06, sleeve_wide=.020)
    P.trim(P.low, .60)
    P.front(1.10, 1.32, pocket=False, buttons=3)
    P.shoes("sandal")


def casual(P):
    P.legs("trousers", "cloth_low", .975, .05, (.072, .075))
    P.upper("shirt", "cloth_top", .82, .66, 1.345, ease=.018, extra=.07, sleeve_wide=.016)
    P.seat(P.low, .94)
    P.trim(P.low, .865)
    P.collar(neck=1.335)
    P.front(.83, 1.29)
    P.shoes("sandal")


def saree(P):
    P.upper("blouse", "accent", 1.075, .50, 1.33, ease=.006, sim=False, open_front=.085)
    P.shoes("sandal")
    P.skirt("wrap", "cloth_top", .985, .030, (1.22, 1.3), .009)
    P.band("fall", "cloth_top", [(.165, -.02, .93, .8), (.05, -.125, .955, 1.0), (-.045, -.150, 1.03, 1.05), (-.02, -.165, 1.13, 1.05), (.045, -.135, 1.225, .85), (.092, -.045, 1.315, .62), (.098, .045, 1.31, .62), (.095, .115, 1.19, .75), (.085, .135, 1.0, .95), (.085, .175, .82, 1.1), (.088, .19, .62, 1.15)],
           .23, .017, 13, .007, border="border")


def salwar(P):
    P.legs("salwar", "cloth_low", .95, .06, (.090, .058), extra=.05)
    P.upper("kameez", "cloth_top", .86, 1.05, 1.315, ease=.010, below=[(.80, 1.02, 1.03), (.73, 1.06, 1.08), (.66, 1.10, 1.14), (.59, 1.14, 1.20), (.52, 1.18, 1.27), (.46, 1.22, 1.33)], extra=.04, sleeve_wide=.008, open_front=.012)
    P.trim(P.low, .56)
    P.band("scarf_l", "accent", [(.10, .19, .78, 1.2), (.105, .15, 1.0, 1.0), (.105, .115, 1.2, .8), (.095, .02, 1.325, .6), (.080, -.075, 1.275, .6), (.03, -.150, 1.185, .8), (-.03, -.150, 1.185, .8), (-.080, -.075, 1.275, .6), (-.095, .02, 1.325, .6), (-.105, .115, 1.2, .8), (-.105, .15, 1.0, 1.0), (-.10, .19, .78, 1.2)],
           .15, .016, 9, .006, border="border")
    P.shoes("sandal")


def schoolgirl(P):
    P.upper("blouse", "cloth_top", .955, .60, 1.335, ease=.010, extra=.05, sleeve_wide=.010)
    P.collar(neck=1.33)
    P.front(1.0, 1.28, pocket=False)
    P.skirt("skirt", "cloth_low", .985, .46, (1.30, 1.3), .008, rows=12)
    P.belt(.972, "cloth_low")
    P.shoes()
    for side in "lr":
        k, f = P.joints["calf_" + side], P.joints["foot_" + side]
        near = P.body.v[(np.abs(P.body.v[:, 0] - k[0]) < .10) & (P.body.v[:, 2] < P.z(.36)) & (P.body.v[:, 2] > P.z(.06))]
        pts, rad = [], []
        for i in range(9):
            z = P.z(.07) + P.z(.24) * i / 8
            q = near[np.abs(near[:, 2] - z) < .015]
            c = (q.min(0) + q.max(0)) / 2
            pts.append((c[0], c[1], z))
            rad.append(((q[:, 0].max() - q[:, 0].min()) / 2 + .005, (q[:, 1].max() - q[:, 1].min()) / 2 + .005))
        P.cloth.add(tube(pts, rad, 16, "button", {"calf_" + side: 1.0}, False))


CAST = {  # name: (build, face, dress, finish)
    "student": (dict(MAN, tall=1.052, shoulder=1.5, waist=.2, hip=-1.2), dict(jaw=1.5, nose=1, brow=1), student, dict(tone=(152, 104, 74), man=.3, hair_style="short")),
    "office": (dict(MAN, tall=1.10, belly=3.5, waist=2.0), dict(jaw=5, cheek=3, nose=3, nose_long=2, brow=2, chin=2), office, dict(tone=(134, 90, 62), man=1.0, hair_style="neat", tash=True, glasses=True)),
    "kurta": (dict(MAN, tall=1.085, belly=5.0, waist=2.4), dict(jaw=6, cheek=5, nose=3.5, nose_long=1, brow=2), kurta, dict(tone=(142, 98, 70), man=.9, hair_style="neat", tash=True)),
    "casual": (dict(MAN, tall=1.115, shoulder=2.8), dict(jaw=3, cheek=-2, nose=2, brow=2.5, chin=3), casual, dict(tone=(112, 74, 52), man=1.0, hair_style="short")),
    "saree": (dict(WOMAN, tall=1.0, waist=1.2, belly=1.5), dict(cheek=2.5, nose=1, lips=1), saree, dict(tone=(150, 102, 72), man=0, hair_style="bun")),
    "salwar": (dict(WOMAN, tall=1.03), dict(cheek=-1, nose=.5, lips=1.5, chin=-1), salwar, dict(tone=(164, 114, 82), man=0, hair_style="plait")),
    "schoolgirl": (dict(WOMAN, tall=.985, hip=-.8), dict(cheek=1, nose=0, lips=.5, chin=-3), schoolgirl, dict(tone=(146, 99, 70), man=0, hair_style="plait")),
}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--base", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--only", default="")
    a.add_argument("--look", default="")
    a = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
    os.makedirs(a.out, exist_ok=True)
    if a.look:
        os.makedirs(a.look, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from PIL import Image
    regions = np.asarray(Image.open(os.path.join(a.base, "T_Gray_Head_D.tga")).convert("RGB"), np.float32) / 255
    rig, body, head = load(a.base)
    body, head = bind_rim(body, head)
    paint_eye(os.path.join(a.out, "T_people_eye.png"))
    for i, (name, (build, face, dress, last)) in enumerate(CAST.items()):
        if a.only and name not in a.only.split(","):
            continue
        P = Person(name, (rig, body, head), build, face, 11 + i * 7)
        dress(P)
        P.finish(a.out, a.look, regions=regions, **last)
    print("PEOPLE_DONE", flush=True)


if __name__ == "__main__":
    main()
