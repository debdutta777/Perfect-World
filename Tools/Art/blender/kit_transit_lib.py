"""Shared coachwork for the transit family. No pieces are registered here."""
import importlib
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

import pwkit
from kit_vehicle_lib import cushion, dense, panel, place, raw, ribbon, rrect


def borrow(name):
    """Imports another kit for its helpers only: its pieces stay unregistered unless that kit is asked for by itself."""
    if name in sys.modules:
        return sys.modules[name]
    before = dict(pwkit.PIECES)
    module = importlib.import_module(name)
    pwkit.PIECES.clear()
    pwkit.PIECES.update(before)
    del sys.modules[name]
    return module


_coach = borrow("kit_vehicle_c")
grab, bus_wheel = _coach.grab, _coach.bus_wheel
BLACK, STEEL, RUBBER, LINING, GLASS = "vehicle_chassis_black", "steel_bare", "rubber", "vehicle_lining_cream", "vehicle_glass"


def dents(seed, amount=0.0016, size=1.6):
    """Sheet steel is never flat: a millimetre or two of slow waviness, which is what breaks up a clear-coat reflection."""
    off = Vector((seed * 7.3, seed * 1.7, seed * 3.1))
    return lambda q: Vector((0, math.tanh(q.y * 3), 0)) * (noise.noise(q * size + off) * amount + noise.noise(q * size * 3.1 + off) * amount * 0.35)


class Body(_coach.Coach):
    """Coach plus collected rivets, slatted shutters and an inner lining."""

    def __init__(self, p, shell, lower, upper, seam=0.0016):
        super().__init__(p, shell, lower, upper, seam)
        self._rv = {}
        self.cuts = {1: [], -1: []}

    def rivet(self, a, b, n, mat, r=0.006):
        v, f = self.rivets((a, b), n, r)
        V, F = self._rv.setdefault(mat, ([], []))
        k = len(V)
        V.extend(v)
        F.extend(tuple(i + k for i in q) for q in f)

    def flush_rivets(self):
        for mat, (v, f) in self._rv.items():
            raw(self.p, v, f, mat, smooth=60)

    def span(self, a, b, s):
        return tuple(sorted((self.u(a, s), self.u(b, s))))

    def side_lining(self, outer, s, mat, lift=-0.045, step=(0.2, 0.14)):
        panel(self.p, self.S, dense(outer, 0.08), mat, [dense(q, 0.08) for q in self.cuts[s]], step, 0.0, lift=lift, flip=True)


def boxes(p, items, mat, bevel=0.002, segments=1, grain=None, smooth=40):
    """Many small boxes as one mesh: items are (centre, size[, (rx, ry, rz) degrees]). Far quicker than one shell each."""
    bm = bmesh.new()
    for it in items:
        c, size = Vector(it[0]), Vector(it[1])
        r = it[2] if len(it) > 2 else (0, 0, 0)
        m = Matrix.Translation(c) @ Matrix.Rotation(math.radians(r[2]), 4, "Z") @ Matrix.Rotation(math.radians(r[1]), 4, "Y") @ Matrix.Rotation(math.radians(r[0]), 4, "X") @ Matrix.Diagonal((*size, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    return p._add(bm, mat, bevel, segments, smooth, "box", grain, None, 0.0)


def slats(p, x0, x1, y, z0, z1, mat, pitch=0.042, depth=0.030, lean=38, side=1):
    """A louvred shutter filling x0..x1, z0..z1 in the plane y: two stiles, a bottom rail and leaning slats."""
    n = max(1, int((z1 - z0 - 0.03) / pitch))
    items = [(((x0 + x1) / 2, y, z0 + 0.012), (x1 - x0, 0.022, 0.030))]
    for x in (x0 + 0.012, x1 - 0.012):
        items.append(((x, y, (z0 + z1) / 2), (0.024, 0.024, z1 - z0)))
    for k in range(n):
        z = z0 + 0.036 + (k + 0.5) * (z1 - z0 - 0.036) / n
        items.append((((x0 + x1) / 2, y, z), (x1 - x0 - 0.040, depth, 0.005), (-side * (lean + p.rng.uniform(-3, 3)), 0, 0)))
    return boxes(p, items, mat, 0.0012, 1, "x")


def fan(p, x, y, z, side):
    """A caged saloon fan on the ceiling corner, a fixture of every old tram and bus in the city."""
    obs = [p.lathe([(0, 0.055), (0.045, 0.050), (0.060, 0.020), (0.055, -0.030), (0, -0.045)], "transit_fan_grey", sides=24)]
    for r, h in ((0.165, 0.0), (0.150, 0.045), (0.150, -0.045), (0.085, 0.066), (0.085, -0.066)):
        obs.append(p.tube([(r * math.cos(a * math.pi / 16), r * math.sin(a * math.pi / 16), h) for a in range(32)], 0.0022, STEEL, sides=6, closed=True))
    for k in range(16):
        a = math.pi * k / 8
        c, s = math.cos(a), math.sin(a)
        obs.append(p.tube([(q * c, q * s, h) for q, h in ((0.04, 0.066), (0.085, 0.066), (0.150, 0.045), (0.165, 0), (0.150, -0.045), (0.085, -0.066), (0.04, -0.066))], 0.0016, STEEL, sides=4))
    for k in range(4):
        obs.append(p.box((0.035, -0.035, -0.004), (0.145, 0.035, -0.001), "transit_fan_grey", bevel=0.001, rot=(24, 0, 0)))
        place(obs[-1], (0, 0, 0), (0, 0, k * 90 + 20))
    place(obs, (0, 0, -0.13), (side * 38, 0, 0))
    obs.append(p.cylinder((0, 0, -0.10), (0, 0, 0.05), 0.012, "transit_fan_grey", sides=12))
    place(obs, (x, y, z))


def bench_seat(p, x, y, z, w, mat, frame=STEEL, pitch_back=100, foot=lambda x, y: None):
    """A two-place bench facing +X: cushion top 0.45 above z, tubular frame, grab rail along the back."""
    cushion(p, (0.42, w, 0.075), mat, 0.03, 0.012, 0, 0, (x, y, z + 0.365), (0, -3, 0), seg=(6, 10, 3), dent=0.008)
    cushion(p, (0.46, w, 0.060), mat, 0.028, 0.010, 0, 0, (x - 0.20, y, z + 0.64), (0, -pitch_back, 0), seg=(6, 10, 3))
    for sy in (-1, 1):
        yy = y + sy * (w / 2 - 0.035)
        base = foot(x, yy)
        base = z if base is None else base
        p.tube([(x + 0.17, yy, base), (x + 0.16, yy, z + 0.36), (x - 0.18, yy, z + 0.36)], 0.012, frame, sides=8)
        p.tube([(x - 0.20, yy, base), (x - 0.20, yy, z + 0.38), (x - 0.275, yy, z + 0.90)], 0.012, frame, sides=8)
    p.tube([(x - 0.275, y - w / 2 + 0.035, z + 0.90), (x - 0.285, y - w / 2 + 0.06, z + 0.935), (x - 0.285, y + w / 2 - 0.06, z + 0.935), (x - 0.275, y + w / 2 - 0.035, z + 0.90)], 0.013, frame, sides=10)


def flip_x(p, first):
    """Mirrors every shell made since index 'first' in x (a car's other end); doors stay on the same side."""
    for ob in p.objects[first:]:
        me = ob.data
        nn = [Vector((-c.vector.x, c.vector.y, c.vector.z)) for f in me.polygons for c in reversed([me.corner_normals[i] for i in f.loop_indices])]
        uv = [me.uv_layers[0].data[i].uv.copy() for f in me.polygons for i in reversed(f.loop_indices)]
        new = bpy.data.meshes.new(p.name)
        new.from_pydata([(-v.co.x, v.co.y, v.co.z) for v in me.vertices], [], [tuple(reversed(f.vertices)) for f in me.polygons])
        new.shade_smooth()
        layer = new.uv_layers.new(name="UVMap").data
        for k, q in enumerate(uv):
            layer[k].uv = q
        new.normals_split_custom_set(nn)
        for m in me.materials:
            new.materials.append(m)
        new.polygons.foreach_set("material_index", [f.material_index for f in me.polygons])
        ob.data = new


def compact(p, first=0):
    """Joins the shells made so far into one object. Blender re-evaluates every object for each bevel, so fewer is much faster."""
    obs = p.objects[first:]
    if len(obs) < 2:
        return
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    p.objects[first:] = [bpy.context.view_layer.objects.active]


def repeat(p, index, offset):
    """A copy of one finished object, moved: the second and third bogie."""
    ob = bpy.data.objects.new(p.name, p.objects[index].data.copy())
    ob.data.transform(Matrix.Translation(Vector(offset)))
    bpy.context.scene.collection.objects.link(ob)
    p.objects.append(ob)


def shift(p, first, offset, yaw=0.0):
    m = Matrix.Translation(Vector(offset)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    for ob in p.objects[first:]:
        ob.data.transform(m)


def frame_strip(p, S, loop, w, h, mat, lift=0.0, closed=True):
    ribbon(p, S, dense(loop, 0.05, closed), w, h, mat, closed=closed, lift=lift)


__all__ = ["BLACK", "Body", "GLASS", "LINING", "RUBBER", "STEEL", "bench_seat", "borrow", "boxes", "bus_wheel", "compact", "dents", "fan", "flip_x", "frame_strip", "grab", "repeat", "rrect", "shift", "slats"]
