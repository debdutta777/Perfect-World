"""Mesh and surface tools for the 2042 magitech schools (Docs/SCHOOLS_2042_LOOK.md).

Everything is authored in metres, Z up, UV0 in metres, slots named after rows of Tools/Art/surfaces_magischool.json, so the
same meshes can be exported for Unreal with pwkit.export_fbx. Shapes are swept, lofted and cut from curves: no plain boxes as
buildings. Also holds the look of each surface for Blender pictures (`look`)."""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

TAU = math.tau
TEX = "D:/PWWork/artlab/tex"


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bezier(p, n):
    p = np.asarray(p, float)
    t = np.linspace(0, 1, n)[:, None]
    k = len(p) - 1
    return sum(math.comb(k, i) * (1 - t) ** (k - i) * t ** i * p[i] for i in range(k + 1))


def offset(line, d, closed=True):
    """A plan line moved to its right by d (outwards for a counter-clockwise outline)."""
    q = np.asarray(line, float)[:, :2]
    if closed:
        t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    else:
        t = np.gradient(q, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    return q + np.stack([t[:, 1], -t[:, 0]], 1) * (np.asarray(d, float).reshape(-1, 1) if np.ndim(d) else d)


def walk(line, step, closed=False, start=0.5):
    """Even places along a plan line: (point, angle of travel, index share)."""
    q = np.asarray(line, float)[:, :2]
    if closed:
        q = np.vstack([q, q[:1]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    n = max(1, int(round(d[-1] / step)))
    out = []
    for i in range(n):
        s = (i + start) / n * d[-1]
        k = min(len(d) - 2, int(np.searchsorted(d, s, "right") - 1))
        a = q[k] + (q[k + 1] - q[k]) * (s - d[k]) / max(d[k + 1] - d[k], 1e-9)
        t = q[k + 1] - q[k]
        out.append((a, math.atan2(t[1], t[0]), s / d[-1]))
    return out


class Kit:
    """One mesh: numpy shells with a slot each."""

    def __init__(self, seed=1):
        self.v, self.f, self.m, self.n, self.names = [], [], [], 0, []
        self.rng = random.Random(seed)

    def add(self, verts, faces, mat, matrix=None):
        v = np.asarray(verts, float).reshape(-1, 3)
        if matrix is not None:
            M = np.array(matrix)
            v = v @ M[:3, :3].T + M[:3, 3]
        if mat not in self.names:
            self.names.append(mat)
        k = self.names.index(mat)
        self.v.append(v)
        self.f += [[i + self.n for i in f] for f in faces]
        self.m += [k] * len(faces)
        self.n += len(v)
        return self

    # ---- surfaces
    def grid(self, P, mat, cu=False, cv=False, flip=False, where=None):
        """P[rows, cols, 3]; cu joins the last column to the first, cv the last row. where(i, j) keeps a face."""
        P = np.asarray(P, float)
        r, c = P.shape[:2]
        faces = []
        for i in range(r if cv else r - 1):
            for j in range(c if cu else c - 1):
                if where is not None and not where(i, j):
                    continue
                q = [i * c + j, i * c + (j + 1) % c, ((i + 1) % r) * c + (j + 1) % c, ((i + 1) % r) * c + j]
                faces.append(q[::-1] if flip else q)
        return self.add(P.reshape(-1, 3), faces, mat)

    def shell(self, P, thick, top, under, edge, taper=None):
        """A curved sheet of real thickness: a roof, a leaf, a hull. Rows by columns; the normal side is the top."""
        P = np.asarray(P, float)
        du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
        n = np.cross(du, dv)
        n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
        if n[..., 2].mean() < 0:
            n = -n
        th = thick if taper is None else thick * np.asarray(taper)[..., None]
        Q = P - n * th
        up = np.cross(du, dv)[..., 2].mean() > 0
        self.grid(P, top, flip=not up)
        self.grid(Q, under, flip=up)
        rim = lambda A, B: self.grid(np.stack([A, (A + B) / 2 + (A - (A + B) / 2) * 0, B]), edge)
        for a, b, w in ((P[0], Q[0], up), (P[-1], Q[-1], not up), (P[:, 0], Q[:, 0], not up), (P[:, -1], Q[:, -1], up)):
            self.grid(np.stack([a, b]), edge, flip=w)
        return self

    def plate(self, line, z0, z1, top, side, under, edge=None, hole=None):
        """A floor plate with a shaped edge. edge: (outwards, share of height from the top) points, top to bottom."""
        q = np.asarray(line, float)[:, :2]
        n = len(q)
        edge = edge or [(-0.10, 0.0), (0.0, 0.16), (0.0, 0.72), (-0.22, 1.0)]
        rows = []
        for out, s in edge:
            p = offset(q, out)
            rows.append(np.c_[p, np.full(n, z1 + (z0 - z1) * s)])
        self.grid(np.stack(rows[::-1]), side, cu=True)
        for row, mat, flip in ((rows[0], top, False), (rows[-1], under, True)):
            if hole is None:
                self.add(row, [list(range(n))[::-1] if flip else list(range(n))], mat)
            else:
                h = np.c_[np.asarray(hole, float)[:, :2], np.full(n, row[0, 2])]
                self.grid(np.stack([row, h]), mat, cu=True, flip=flip)
        if hole is not None:
            h = np.asarray(hole, float)[:, :2]
            self.grid(np.stack([np.c_[h, np.full(n, z1)], np.c_[h, np.full(n, z0)]]), side, cu=True)
        return self

    def band(self, line, z0, z1, mat, closed=False, thick=0.0, flip=False):
        """A standing sheet along a plan line; with thick, a wall."""
        q = np.asarray(line, float)[:, :2]
        n = len(q)
        z0, z1 = np.broadcast_to(z0, n), np.broadcast_to(z1, n)
        if not thick:
            return self.grid(np.stack([np.c_[q, z0], np.c_[q, z1]]), mat, cu=closed, flip=flip)
        a, b = offset(q, thick / 2, closed), offset(q, -thick / 2, closed)
        ring = np.stack([np.c_[a, z0], np.c_[a, z1], np.c_[b, z1], np.c_[b, z0]])
        self.grid(ring, mat, cu=closed, cv=True)
        if not closed:
            for j, w in ((0, False), (n - 1, True)):
                self.add(ring[:, j], [[0, 1, 2, 3] if w else [3, 2, 1, 0]], mat)
        return self

    def sweep(self, path, prof, mat, closed=False, up=(0, 0, 1), scale=None, caps=True):
        """prof: (side, up) points, counter-clockwise looking along the path."""
        p = np.asarray(path, float)
        t = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        u0 = np.broadcast_to(np.asarray(up, float), t.shape)
        s = np.cross(t, u0)
        bad = np.linalg.norm(s, axis=1) < 1e-3
        s[bad] = np.cross(t[bad], (1, 0, 0.01))
        s /= np.linalg.norm(s, axis=1, keepdims=True)
        w = np.cross(s, t)
        k = np.ones(len(p)) if scale is None else np.asarray(scale, float)
        prof = np.asarray(prof, float)
        P = p[:, None] + s[:, None] * prof[None, :, :1] * k[:, None, None] + w[:, None] * prof[None, :, 1:] * k[:, None, None]
        self.grid(P, mat, cu=True, cv=closed, flip=True)
        if caps and not closed:
            m = len(prof)
            self.add(P[0], [list(range(m))], mat)
            self.add(P[-1], [list(range(m))[::-1]], mat)
        return self

    def tube(self, path, r, mat, sides=8, closed=False, scale=None):
        a = np.arange(sides) / sides * TAU
        return self.sweep(path, np.c_[np.cos(a), np.sin(a)] * r, mat, closed, scale=scale)

    def bar(self, path, w, h, mat, closed=False, bev=None, up=(0, 0, 1)):
        """A strip with eased corners: w across, h high, centred on the path."""
        b = bev if bev is not None else min(w, h) * 0.2
        x, y = w / 2, h / 2
        prof = [(-x + b, -y), (x - b, -y), (x, -y + b), (x, y - b), (x - b, y), (-x + b, y), (-x, y - b), (-x, -y + b)]
        return self.sweep(path, prof, mat, closed, up)

    def box(self, c, size, mat, turn=0.0, bev=0.02, matrix=None):
        x, y, z = (s / 2 for s in size)
        b = min(bev, x * 0.45, y * 0.45, z * 0.45)
        loop = [(-x + b, -y), (x - b, -y), (x, -y + b), (x, y - b), (x - b, y), (-x + b, y), (-x, y - b), (-x, -y + b)]
        ins = [(px * (x - b) / x, py * (y - b) / y) for px, py in loop]
        P = [[(*p, -z) for p in ins], [(*p, -z + b) for p in loop], [(*p, z - b) for p in loop], [(*p, z) for p in ins]]
        k = Kit()
        k.grid(P, mat, cu=True)
        k.add(P[3], [list(range(8))], mat)
        k.add(P[0], [list(range(8))[::-1]], mat)
        M = Matrix.Translation(c) @ Matrix.Rotation(turn, 4, "Z") if matrix is None else matrix
        return self.add(np.vstack(k.v), k.f, mat, M)

    def lathe(self, prof, mat, at=(0, 0, 0), sides=48, stretch=(1, 1)):
        """prof: (radius, z) from the bottom up."""
        a = np.arange(sides) / sides * TAU
        P = np.array([[(r * math.cos(q) * stretch[0] + at[0], r * math.sin(q) * stretch[1] + at[1], z + at[2]) for q in a] for r, z in prof])
        return self.grid(P, mat, cu=True)

    def disc(self, at, r, mat, sides=48, down=False):
        a = np.arange(sides) / sides * TAU
        v = [(at[0] + r * math.cos(q), at[1] + r * math.sin(q), at[2]) for q in a]
        return self.add(v, [list(range(sides))[::-1] if down else list(range(sides))], mat)

    def ball(self, c, r, mat, n=16, squash=1.0):
        q = np.linspace(-math.pi / 2, math.pi / 2, n // 2 + 1)
        return self.lathe([(max(1e-4, r * math.cos(a)), r * math.sin(a) * squash) for a in q], mat, c, n)

    def flat(self, line, z, mat):
        """A flat polygon, any simple outline."""
        q = np.asarray(line, float)[:, :2]
        return self.add(np.c_[q, np.full(len(q), z)], [list(range(len(q)))], mat)

    # ---- the end
    def mesh(self, name, sharp=38):
        me = bpy.data.meshes.new(name)
        v = np.vstack(self.v)
        me.from_pydata(v.tolist(), [], self.f)
        for n in self.names:
            me.materials.append(slot(n))
        me.polygons.foreach_set("material_index", np.array(self.m, np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(self.f), bool))
        me.update()
        # UV0 in metres, projected on the face's strongest side.
        nl = len(me.loops)
        vi, pl = np.empty(nl, np.int32), np.repeat(np.arange(len(self.f)), [len(f) for f in self.f])
        me.loops.foreach_get("vertex_index", vi)
        nr = np.empty(len(self.f) * 3)
        me.polygons.foreach_get("normal", nr)
        nr = np.abs(nr.reshape(-1, 3))[pl]
        c = v[vi]
        side = nr.argmax(1)
        uv = np.where((side == 0)[:, None], c[:, [1, 2]], np.where((side == 1)[:, None], c[:, [0, 2]], c[:, [0, 1]]))
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype("f").ravel())
        me.set_sharp_from_angle(angle=math.radians(sharp))
        return me

    def put(self, name, at=None, sharp=38):
        return place(self.mesh(name, sharp), at)


def slot(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    return m


HOME = [None]


def place(me, at=None, name=None):
    ob = bpy.data.objects.new(name or me.name, me)
    (HOME[0] or bpy.context.scene.collection).objects.link(ob)
    if at is not None:
        ob.matrix_world = at if isinstance(at, Matrix) else Matrix.Translation(at)
    return ob


def T(x, y, z=0.0, turn=0.0, s=1.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((*((s, s, s) if np.isscalar(s) else s), 1))


# ----------------------------------------------------------------- what surfaces look like in a picture
HAZE = dict(colour=(0.66, 0.76, 0.86), far=6500.0, strength=0.90)


class Nodes:
    def __init__(self, mat):
        self.mat = mat
        mat.use_nodes = True
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.out = self.n("OutputMaterial")
        self.geo = self.n("NewGeometry")

    def n(self, kind, **k):
        node = self.t.nodes.new("ShaderNode" + kind)
        for a, b in k.items():
            setattr(node, a, b)
        return node

    def link(self, a, b):
        self.t.links.new(a, b)

    def math(self, op, a, b=None, c=None):
        m = self.n("Math", operation=op)
        for i, q in enumerate((a, b, c)):
            if q is None:
                continue
            if isinstance(q, (int, float)):
                m.inputs[i].default_value = q
            else:
                self.link(q, m.inputs[i])
        return m.outputs[0]

    def noise(self, scale, detail=3, vec=None, stretch=None):
        x = self.n("TexNoise")
        x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = scale, detail
        v = vec or self.geo.outputs["Position"]
        if stretch:
            m = self.n("Mapping")
            m.inputs["Scale"].default_value = stretch
            self.link(v, m.inputs[0])
            v = m.outputs[0]
        self.link(v, x.inputs["Vector"])
        return x.outputs[0]

    def ramp(self, x, lo, hi, a=0.0, b=1.0):
        m = self.n("MapRange")
        for i, q in ((1, lo), (2, hi), (3, a), (4, b)):
            m.inputs[i].default_value = q
        self.link(x, m.inputs[0])
        return m.outputs[0]

    def mix(self, f, a, b, mode="MIX"):
        m = self.n("Mix", data_type="RGBA", blend_type=mode)
        for name, q in (("A", a), ("B", b)):
            i = m.inputs[6 if name == "A" else 7]
            if isinstance(q, (tuple, list)):
                i.default_value = (*q[:3], 1)
            else:
                self.link(q, i)
        if isinstance(f, (int, float)):
            m.inputs[0].default_value = f
        else:
            self.link(f, m.inputs[0])
        return m.outputs[2]

    def uv(self):
        return self.n("TexCoord").outputs["UV"]

    def bump(self, h, strength=0.3, dist=0.01):
        b = self.n("Bump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, dist
        self.link(h, b.inputs["Height"])
        return b.outputs[0]

    def bsdf(self, colour, rough, metal=0.0, normal=None, coat=0.0, spec=None):
        b = self.n("BsdfPrincipled")
        for name, q in (("Base Color", colour), ("Roughness", rough), ("Metallic", metal)):
            if isinstance(q, (tuple, list)):
                b.inputs[name].default_value = (*q[:3], 1)
            elif isinstance(q, (int, float)):
                b.inputs[name].default_value = q
            else:
                self.link(q, b.inputs[name])
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.12
        if normal is not None:
            self.link(normal, b.inputs["Normal"])
        return b

    def finish(self, shader):
        self.link(shader, self.out.inputs[0])
        haze(self.mat)


def haze(mat):
    """Air between the eye and the thing, for camera rays only."""
    if HAZE["strength"] <= 0 or not mat.use_nodes:
        return
    t = mat.node_tree
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    if not out.inputs[0].links or out.inputs[0].links[0].from_node.label == "haze":
        return
    sock = out.inputs[0]
    # Air belongs to what is seen, not to the clear part of a leaf card or a pane: step past mixes that start transparent.
    while sock.links[0].from_node.type == "MIX_SHADER":
        a, b = sock.links[0].from_node.inputs[1:3]
        if a.links and a.links[0].from_node.type == "BSDF_TRANSPARENT":
            sock = b
            break
        if a.links and a.links[0].from_node.type == "MIX_SHADER" and a.links[0].from_node.inputs[1].links[0].from_node.type == "BSDF_TRANSPARENT":
            sock = a.links[0].from_node.inputs[2]
            break
        break
    src = sock.links[0].from_socket
    cam, ray = t.nodes.new("ShaderNodeCameraData"), t.nodes.new("ShaderNodeLightPath")
    e, mx = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeMixShader")
    mx.label = "haze"
    a, b, c = (t.nodes.new("ShaderNodeMath") for _ in range(3))
    a.operation, b.operation, c.operation = "DIVIDE", "EXPONENT", "MULTIPLY_ADD"
    a.inputs[1].default_value = -HAZE["far"]
    t.links.new(cam.outputs["View Distance"], a.inputs[0])
    t.links.new(a.outputs[0], b.inputs[0])
    c.inputs[1].default_value, c.inputs[2].default_value = -HAZE["strength"], HAZE["strength"]
    t.links.new(b.outputs[0], c.inputs[0])
    d = t.nodes.new("ShaderNodeMath")
    d.operation = "MULTIPLY"
    t.links.new(c.outputs[0], d.inputs[0])
    t.links.new(ray.outputs["Is Camera Ray"], d.inputs[1])
    e.inputs[0].default_value = (*HAZE["colour"], 1)
    t.links.new(d.outputs[0], mx.inputs[0])
    t.links.new(src, mx.inputs[1])
    t.links.new(e.outputs[0], mx.inputs[2])
    t.links.new(mx.outputs[0], sock)


GLOW = dict(teal=1.0, warm=1.0)
TEAL = (0.02, 0.62, 0.56)


def cast(n, colour, rough, joint=None, vary=0.10, wear=0.25, coat=0.0, metal=0.0, grain=0.0, wet=0.0):
    """Ceramic, lime, stone, bronze: broad cloudiness, fine speckle, joints and rain marks."""
    x = Nodes(slot(n))
    big, fine = x.noise(0.35, 4), x.noise(26, 3)
    rain = x.noise(1.6, 4, stretch=(1, 1, 0.07))
    dark = tuple(c * (1 - vary * 2.2) for c in colour)
    c = x.mix(x.ramp(big, 0.35, 0.7), dark, colour)
    c = x.mix(x.math("MULTIPLY", x.ramp(rain, 0.52, 0.75), wear), c, tuple(q * 0.62 for q in colour))
    c = x.mix(x.math("MULTIPLY", x.ramp(fine, 0.4, 0.7), 0.10), c, tuple(min(1, q * 1.25) for q in colour))
    h = x.math("MULTIPLY", fine, 0.35 + grain)
    if joint:
        b = x.n("TexBrick")
        b.offset, b.squash = joint[2] if len(joint) > 2 else 0.5, 1.0
        b.inputs["Color1"].default_value = b.inputs["Color2"].default_value = (1, 1, 1, 1)
        b.inputs["Color2"].default_value = (0.86, 0.86, 0.86, 1)
        b.inputs["Mortar"].default_value = (0.25, 0.25, 0.25, 1)
        b.inputs["Scale"].default_value = 1
        b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = joint[0], joint[1]
        b.inputs["Mortar Size"].default_value, b.inputs["Mortar Smooth"].default_value = 0.008, 0.3
        x.link(x.uv(), b.inputs["Vector"])
        c = x.mix(0.75, c, b.outputs["Color"], "MULTIPLY")
        h = x.math("SUBTRACT", h, x.math("MULTIPLY", b.outputs["Fac"], 1.5))
    r = x.ramp(x.noise(3.0, 4), 0.3, 0.7, max(0.03, rough - 0.10), min(1, rough + 0.12))
    if wet:  # damp patches after rain
        q = x.math("MULTIPLY", x.ramp(x.noise(0.22, 5), 0.50, 0.60), wet)
        r = x.math("MULTIPLY", r, x.math("SUBTRACT", 1.0, x.math("MULTIPLY", q, 0.88)))
        c = x.mix(x.math("MULTIPLY", q, 0.42), c, tuple(v * 0.45 for v in colour))
    x.finish(x.bsdf(c, r, metal, x.bump(h, 0.35, 0.006), coat).outputs[0])


def houses(n, colour, lit=0.0):
    """Distant city walls: rows of real-size windows, some lit in the evening."""
    x = Nodes(slot(n))
    b = x.n("TexBrick")
    b.offset = 0.0
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value = (0, 0, 0, 1), (1, 1, 1, 1)
    b.inputs["Scale"].default_value, b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = 1, 3.1, 3.5
    b.inputs["Mortar Size"].default_value, b.inputs["Mortar Smooth"].default_value = 0.62, 0.0
    x.link(x.uv(), b.inputs["Vector"])
    big = x.ramp(x.noise(0.03, 2), 0.35, 0.65, 0.75, 1.15)
    wall = x.mix(1.0, x.mix(x.ramp(x.noise(0.5, 4), .4, .8), colour, tuple(q * .7 for q in colour)), big, "MULTIPLY")
    p = x.bsdf(x.mix(b.outputs["Fac"], (0.03, 0.05, 0.06), wall), x.ramp(b.outputs["Fac"], 0, 1, .08, .75))
    if lit:
        on = x.math("MULTIPLY", x.math("GREATER_THAN", b.outputs["Color"], 0.55), x.math("SUBTRACT", 1.0, b.outputs["Fac"]))
        p.inputs["Emission Color"].default_value = (1.0, 0.60, 0.30, 1)
        x.link(x.math("MULTIPLY", on, lit), p.inputs["Emission Strength"])
    x.finish(p.outputs[0])


def wood(n, light, dark, rough=0.38, strip=0.09, along="u"):
    x = Nodes(slot(n))
    u = x.uv()
    b = x.n("TexBrick")
    b.offset = 0.37
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value = (*light, 1), (*dark, 1)
    b.inputs["Mortar"].default_value = (*(c * 0.35 for c in dark), 1)
    b.inputs["Scale"].default_value, b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = 1, 2.4, strip
    b.inputs["Mortar Size"].default_value = 0.0025
    m = x.n("Mapping")
    if along == "v":
        m.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
    x.link(u, m.inputs[0])
    x.link(m.outputs[0], b.inputs["Vector"])
    g = x.noise(9, 5, m.outputs[0], (0.35, 9, 1))
    c = x.mix(x.math("MULTIPLY", x.ramp(g, 0.35, 0.75), 0.45), b.outputs["Color"], tuple(q * 0.55 for q in dark))
    x.finish(x.bsdf(c, x.ramp(g, 0.3, 0.8, rough - 0.08, rough + 0.14), 0, x.bump(g, 0.15, 0.003), 0.15).outputs[0])


def pane(n, tint=(0.80, 0.93, 0.92), lines=None, body=0.12, rough=0.02):
    """Facade glass: clear with a clean reflection. lines = (metres apart, thickness): fine energy lines set inside it."""
    x = Nodes(slot(n))
    tr, gl, mx = x.n("BsdfTransparent"), x.n("BsdfGlossy"), x.n("MixShader")
    tr.inputs[0].default_value = (*tint, 1)
    gl.inputs[0].default_value, gl.inputs["Roughness"].default_value = (1, 1, 1, 1), rough
    fr = x.n("Fresnel")
    fr.inputs[0].default_value = 1.55
    wob = x.noise(0.5, 1)
    x.link(x.bump(wob, 0.06, 0.05), gl.inputs["Normal"])
    x.link(x.math("ADD", x.math("MULTIPLY", fr.outputs[0], 1.0), body), mx.inputs[0])
    x.link(tr.outputs[0], mx.inputs[1])
    x.link(gl.outputs[0], mx.inputs[2])
    s = mx.outputs[0]
    if lines:
        sep = x.n("SeparateXYZ")
        x.link(x.uv(), sep.inputs[0])
        u, v = sep.outputs[0], sep.outputs[1]
        bend = x.math("MULTIPLY", x.math("SINE", x.math("MULTIPLY", v, 1.7)), 0.16)
        a = x.math("ABSOLUTE", x.math("SUBTRACT", x.math("FRACT", x.math("DIVIDE", x.math("ADD", u, bend), lines[0])), 0.5))
        on = x.math("LESS_THAN", a, lines[1] / lines[0] / 2)
        em, m2 = x.n("Emission"), x.n("MixShader")
        em.inputs[0].default_value, em.inputs[1].default_value = (*TEAL, 1), 1.5 * GLOW["teal"]
        x.link(x.math("MULTIPLY", on, 0.85), m2.inputs[0])
        x.link(s, m2.inputs[1])
        x.link(em.outputs[0], m2.inputs[2])
        s = m2.outputs[0]
    x.finish(s)


def light(n, colour, power):
    x = Nodes(slot(n))
    e = x.n("Emission")
    e.inputs[0].default_value, e.inputs[1].default_value = (*colour, 1), power
    x.finish(e.outputs[0])


def field(n, power=1.2, solid=0.03, cell=0.0):
    """A shaped energy field: seen at its edge, nearly clear face on."""
    x = Nodes(slot(n))
    tr, em, mx = x.n("BsdfTransparent"), x.n("Emission"), x.n("MixShader")
    em.inputs[0].default_value, em.inputs[1].default_value = (*TEAL, 1), power * GLOW["teal"]
    lw = x.n("LayerWeight")
    lw.inputs[0].default_value = 0.25
    f = x.math("ADD", x.math("MULTIPLY", x.math("POWER", lw.outputs["Facing"], 3.0), 0.42), solid)
    if cell:
        w = x.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
        w.inputs["Scale"].default_value = 1 / cell
        w.inputs["Randomness"].default_value = 0.15
        x.link(x.geo.outputs["Position"], w.inputs["Vector"])
        f = x.math("ADD", f, x.math("MULTIPLY", x.math("LESS_THAN", w.outputs["Distance"], 0.02), 0.28))
    x.link(f, mx.inputs[0])
    x.link(tr.outputs[0], mx.inputs[1])
    x.link(em.outputs[0], mx.inputs[2])
    x.finish(mx.outputs[0])


def water(n, deep=(0.012, 0.045, 0.045), scale=1.0, still=0.05):
    x = Nodes(slot(n))
    a, b = x.noise(0.9 * scale, 3), x.noise(4.5 * scale, 2)
    h = x.math("ADD", a, x.math("MULTIPLY", b, 0.35))
    p = x.bsdf(deep, 0.03, 0, x.bump(h, still, 0.10))
    p.inputs["IOR"].default_value = 1.4
    p.inputs["Specular IOR Level"].default_value = 0.75
    x.finish(p.outputs[0])


def turf(n, a=(0.10, 0.17, 0.035), b=(0.17, 0.24, 0.06), stripe=0.0):
    x = Nodes(slot(n))
    c = x.mix(x.ramp(x.noise(0.12, 4), 0.35, 0.65), a, b)
    c = x.mix(x.math("MULTIPLY", x.ramp(x.noise(14, 4), 0.35, 0.7), 0.5), c, tuple(q * 0.5 for q in a))
    if stripe:
        s = x.n("SeparateXYZ")
        x.link(x.geo.outputs["Position"], s.inputs[0])
        on = x.math("GREATER_THAN", x.math("FRACT", x.math("DIVIDE", s.outputs[0], stripe * 2)), 0.5)
        c = x.mix(x.math("MULTIPLY", on, 0.35), c, tuple(q * 1.5 for q in b))
    x.finish(x.bsdf(c, 0.9, 0, x.bump(x.noise(40, 3), 0.7, 0.03)).outputs[0])


def looks():
    """Every surface of the kit. Colours are linear."""
    cast("ms_ceramic", (0.66, 0.62, 0.54), 0.34, (2.4, 1.2, 0.0), 0.05, 0.16, 0.15)
    cast("ms_ceramic_edge", (0.70, 0.66, 0.58), 0.28, None, 0.05, 0.14, 0.25)
    cast("ms_white", (0.78, 0.77, 0.73), 0.24, (3.0, 1.5, 0.0), 0.035, 0.10, 0.35)
    cast("ms_white_edge", (0.80, 0.79, 0.75), 0.20, None, 0.03, 0.08, 0.4)
    cast("ms_lime", (0.55, 0.51, 0.43), 0.68, (1.8, 0.9), 0.08, 0.25)
    cast("ms_terracotta", (0.46, 0.155, 0.072), 0.46, None, 0.12, 0.18, 0.12)
    cast("ms_terracotta_deep", (0.30, 0.085, 0.042), 0.5, None, 0.12, 0.2, 0.08)
    cast("ms_ochre", (0.55, 0.33, 0.10), 0.42, None, 0.1, 0.15, 0.1)
    cast("ms_bronze", (0.36, 0.215, 0.105), 0.34, None, 0.10, 0.2, 0, 1.0)
    cast("ms_gold", (0.72, 0.50, 0.22), 0.26, None, 0.05, 0.08, 0, 1.0)
    cast("ms_steel", (0.32, 0.34, 0.35), 0.36, None, 0.06, 0.1, 0, 1.0)
    cast("ms_paving", (0.50, 0.455, 0.38), 0.46, (1.2, 0.6), 0.09, 0.0, wet=1.0)
    cast("ms_paving_dark", (0.17, 0.155, 0.14), 0.42, (0.6, 0.6), 0.1, 0.0, wet=1.0)
    cast("ms_paving_warm", (0.42, 0.235, 0.14), 0.52, (0.9, 0.3), 0.12, 0.0, wet=0.8)
    cast("ms_marble", (0.74, 0.72, 0.68), 0.12, (1.8, 1.8, 0.0), 0.05, 0.0, 0.3)
    cast("ms_road", (0.11, 0.11, 0.115), 0.6, None, 0.1, 0.0, wet=1.0)
    cast("ms_brick", (0.36, 0.105, 0.06), 0.78, (0.25, 0.08), 0.14, 0.3)
    cast("ms_track", (0.42, 0.115, 0.07), 0.78, None, 0.06, 0.0)
    cast("ms_court", (0.045, 0.17, 0.22), 0.6, None, 0.05, 0.0)
    cast("ms_line", (0.80, 0.80, 0.76), 0.6, None, 0.05, 0.0)
    cast("ms_soil", (0.085, 0.055, 0.035), 0.95, None, 0.2, 0.0)
    cast("ms_wall", (0.66, 0.60, 0.50), 0.6, None, 0.03, 0.0)
    cast("ms_dark", (0.03, 0.032, 0.035), 0.4, None, 0.05, 0.0)
    cast("ms_solar", (0.018, 0.035, 0.055), 0.14, (1.6, 1.0, 0.0), 0.1, 0.0, 0.5)
    cast("ms_cloth_teal", (0.03, 0.16, 0.16), 0.9, None, 0.05, 0.0)
    cast("ms_cloth_rust", (0.30, 0.09, 0.04), 0.9, None, 0.05, 0.0)
    wood("ms_bamboo", (0.62, 0.42, 0.20), (0.50, 0.31, 0.13), 0.36, 0.07)
    wood("ms_bamboo_pale", (0.74, 0.55, 0.31), (0.64, 0.44, 0.22), 0.42, 0.10)
    wood("ms_bamboo_v", (0.62, 0.42, 0.20), (0.50, 0.31, 0.13), 0.36, 0.07, "v")
    wood("ms_timber", (0.20, 0.105, 0.052), (0.125, 0.062, 0.03), 0.4, 0.14)
    wood("ms_floor", (0.40, 0.25, 0.125), (0.31, 0.18, 0.085), 0.30, 0.13)
    pane("ms_glass")
    pane("ms_glass_line", lines=(4.8, 0.022))
    pane("ms_glass_dense", (0.70, 0.90, 0.88), None, 0.14)
    pane("ms_glass_rail", (0.88, 0.96, 0.95), None, 0.04)
    light("ms_teal", TEAL, 5.0 * GLOW["teal"])
    light("ms_teal_soft", TEAL, 1.4 * GLOW["teal"])
    light("ms_core", (0.18, 0.92, 0.84), 9.0 * GLOW["teal"])
    light("ms_warm", (1.0, 0.62, 0.30), 7.0 * GLOW["warm"])
    light("ms_warm_soft", (1.0, 0.66, 0.36), 2.2 * GLOW["warm"])
    light("ms_day", (1.0, 0.92, 0.80), 6.0 * GLOW["warm"])
    field("ms_field")
    field("ms_veil", 0.6, 0.012, 5.0)
    field("ms_holo", 2.2, 0.10)
    water("ms_water")
    water("ms_water_still", (0.010, 0.030, 0.034), 0.5, 0.014)
    water("ms_pool", (0.02, 0.24, 0.28), 1.4, 0.05)
    pane("ms_far_glass", (0.05, 0.08, 0.10), None, 0.22, 0.08)
    for q, c in zip("abcd", ((.62, .56, .46), (.55, .36, .24), (.66, .62, .55), (.50, .44, .32))):
        houses("ms_far_" + q, c, .9 * GLOW["warm"] if HAZE["colour"][0] < .5 else 0)
    turf("ms_turf")
    turf("ms_pitch", (0.10, 0.20, 0.035), (0.14, 0.26, 0.05), 6.0)
    turf("ms_hedge", (0.045, 0.10, 0.022), (0.08, 0.15, 0.03))
    turf("ms_lily", (0.05, 0.14, 0.05), (0.09, 0.20, 0.07))
    cast("ms_lotus", (0.75, 0.28, 0.38), 0.5, None, 0.1, 0.0)
