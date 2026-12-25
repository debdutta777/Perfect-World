"""Shared modelling kit for Perfect World's meshes. Runs inside headless Blender 5.x.

Conventions every piece follows
  * Author in metres, Z up. The FRONT of a piece faces -Y; +X is to the right of a person looking at the front.
    After FBX import Unreal sees centimetres, +X still right, and the front facing +Y.
  * Pivot: wall pieces (windows, doors, shutters) sit at the bottom centre of the opening, on the outer wall plane
    (y = 0; recessed parts go to +Y, projecting parts to -Y). Free-standing pieces sit at the floor, centred.
  * UV0 is in metres (one UV unit is one metre), grain and long members run along V. The Unreal material divides by the
    surface's tile size, so nothing here needs to know texture resolution.
  * Material slots are named after a row id in surfaces.json (for example "teak", "paint_shutter", "brass").
  * No real edge is perfectly sharp: every hard edge gets a small bevel, so it catches light.
"""
from __future__ import annotations

import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

PIECES = {}


def piece(name, **info):
    """Registers a builder: @piece("kit.window.louvre", size=(1.2, 0.2, 1.4)). The function receives a Part."""
    def wrap(fn):
        PIECES[name] = (fn, info)
        return fn
    return wrap


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"


def slot(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    return m


class Part:
    """One mesh under construction. Shapes are appended as separate shells, each with its own slot, UVs and bevel."""

    def __init__(self, name, seed=1):
        self.name = name
        self.objects = []
        self.rng = random.Random(seed)

    # -------------------------------------------------------- finishing one shell
    def _add(self, bm, mat, bevel, segments, smooth_angle, uv, grain, matrix, jitter):
        if jitter:
            for v in bm.verts:
                v.co += noise.noise_vector(v.co * 3.1 + Vector((self.rng.random() * 9, 0, 0))) * jitter
        if matrix is not None:
            bm.transform(matrix)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(slot(mat))
        if bevel > 0:
            mod = ob.modifiers.new("bevel", "BEVEL")
            mod.width, mod.segments, mod.limit_method = bevel, segments, "ANGLE"
            mod.angle_limit = math.radians(32)
            mod.harden_normals = False
            self._apply(ob)
        self._shade(ob, smooth_angle)
        if uv == "box":
            self._box_uv(ob, grain)
        self.objects.append(ob)
        return ob

    def _apply(self, ob):
        bpy.context.view_layer.objects.active = ob
        for mod in list(ob.modifiers):
            with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
                bpy.ops.object.modifier_apply(modifier=mod.name)

    def _shade(self, ob, angle):
        me = ob.data
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(angle))
        mod = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        mod.keep_sharp, mod.weight = True, 60
        self._apply(ob)

    def _box_uv(self, ob, grain):
        """Projects each face along its dominant axis, in metres, with the grain axis along V and a random offset."""
        me = ob.data
        layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
        size = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
        g = {"x": 0, "y": 1, "z": 2}.get(grain, size.index(max(size)))
        du, dv = self.rng.random(), self.rng.random()
        for poly in me.polygons:
            n = poly.normal
            axis = max(range(3), key=lambda i: abs(n[i]))
            others = [i for i in range(3) if i != axis]
            v_axis = g if g in others else others[1]
            u_axis = others[0] if others[1] == v_axis else others[1]
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                layer.data[li].uv = (co[u_axis] + du, co[v_axis] + dv)

    # -------------------------------------------------------- shapes
    def box(self, lo, hi, mat, bevel=0.003, segments=2, grain=None, rot=None, pivot=None, jitter=0.0, cuts=0, smooth=40):
        """Axis-aligned box between two corners; rot is (x, y, z) degrees about pivot (default: its centre)."""
        lo, hi = Vector(lo), Vector(hi)
        size, mid = hi - lo, (hi + lo) / 2
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if cuts:
            bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=cuts, use_grid_fill=True)
        bevel = min(bevel, min(size) * 0.45)
        # UVs must follow the un-rotated member, so rotate after projecting.
        ob = self._add(bm, mat, bevel, segments, smooth, "box", grain, None, jitter)
        m = Matrix.Translation(mid)
        if rot:
            r = Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ Matrix.Rotation(math.radians(rot[0]), 4, "X")
            p = Vector(pivot) if pivot else mid
            m = Matrix.Translation(p) @ r @ Matrix.Translation(mid - p)
        ob.data.transform(m)
        return ob

    def cylinder(self, base, top, radius, mat, radius_top=None, sides=24, bevel=0.002, caps=True, smooth=40):
        base, top = Vector(base), Vector(top)
        axis = top - base
        length = axis.length
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=caps, segments=sides, radius1=radius,
                              radius2=radius if radius_top is None else radius_top, depth=length)
        ob = self._add(bm, mat, bevel, 2, smooth, None, None, None, 0.0)
        self._tube_uv(ob, radius)
        ob.data.transform(Matrix.Translation((base + top) / 2) @ Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4())
        return ob

    def _tube_uv(self, ob, radius):
        me = ob.data
        layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
        around = 2 * math.pi * max(radius, 0.004)
        off = self.rng.random()
        for poly in me.polygons:
            flat_cap = abs(poly.normal.z) > 0.9
            angles = [math.atan2(me.vertices[me.loops[i].vertex_index].co.y, me.vertices[me.loops[i].vertex_index].co.x) for i in poly.loop_indices]
            wrap = max(angles) - min(angles) > math.pi
            for li, a in zip(poly.loop_indices, angles):
                co = me.vertices[me.loops[li].vertex_index].co
                if flat_cap:
                    layer.data[li].uv = (co.x + off, co.y)
                else:
                    a = a + 2 * math.pi if wrap and a < 0 else a
                    layer.data[li].uv = (a / (2 * math.pi) * around + off, co.z)

    def lathe(self, profile, mat, sides=40, origin=(0, 0, 0), smooth=50, bevel=0.0):
        """Turns [(radius, z), ...] round the Z axis: pots, balusters, bowls, lamp shades, wheels (then rotate)."""
        bm = bmesh.new()
        rings = []
        for r, z in profile:
            rings.append([bm.verts.new((max(r, 1e-5) * math.cos(2 * math.pi * i / sides), max(r, 1e-5) * math.sin(2 * math.pi * i / sides), z)) for i in range(sides)])
        layer = bm.loops.layers.uv.new("UVMap")
        run = [0.0]
        for a, b in zip(profile, profile[1:]):
            run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        widest = max(r for r, _ in profile)
        for j in range(len(rings) - 1):
            for i in range(sides):
                k = (i + 1) % sides
                f = bm.faces.new((rings[j][i], rings[j][k], rings[j + 1][k], rings[j + 1][i]))
                for loop, (cu, cv) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    loop[layer].uv = (cu / sides * 2 * math.pi * widest, run[cv])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        return self._add(bm, mat, bevel, 2, smooth, None, None, Matrix.Translation(Vector(origin)), 0.0)

    def tube(self, points, radius, mat, sides=12, closed=False, smooth=60):
        """A round bar or cable through points: grilles, handles, pipes, wires, cane."""
        cu = bpy.data.curves.new(self.name, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", radius, max(1, sides // 4 - 1)
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        sp.points.add(len(points) - 1)
        for p, co in zip(sp.points, points):
            p.co = (*co, 1.0)
        sp.use_cyclic_u = closed
        tmp = bpy.data.objects.new(self.name, cu)
        bpy.context.scene.collection.objects.link(tmp)
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.clear()
        me.materials.append(slot(mat))
        for poly in me.polygons:
            poly.material_index = 0
        self._shade(ob, smooth)
        self._box_uv(ob, None)
        self.objects.append(ob)
        return ob

    def extrude(self, outline, depth, mat, plane="xz", at=0.0, bevel=0.002, smooth=40, holes=()):
        """Extrudes a closed 2D outline by depth. plane 'xz' (a front elevation, depth along +Y), 'xy' or 'yz'."""
        bm = bmesh.new()
        lift = {"xz": lambda a, b, d: (a, d, b), "xy": lambda a, b, d: (a, b, d), "yz": lambda a, b, d: (d, a, b)}[plane]
        edges = []
        for loop in (outline, *holes):
            vs = [bm.verts.new(lift(a, b, at)) for a, b in loop]
            edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=edges)
        grown = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
        push = Vector(lift(0, 0, depth))
        bmesh.ops.translate(bm, vec=push, verts=[g for g in grown["geom"] if isinstance(g, bmesh.types.BMVert)])
        return self._add(bm, mat, bevel, 2, smooth, "box", None, None, 0.0)

    def sheet(self, fn, nu, nv, mat, size_m, thickness=0.0, smooth=80):
        """A free-form surface: fn(u, v) -> (x, y, z) for u, v in 0..1. Cloth, awnings, tarpaulin, leaves."""
        bm = bmesh.new()
        grid = [[bm.verts.new(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
        layer = bm.loops.layers.uv.new("UVMap")
        for j in range(nv):
            for i in range(nu):
                f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                for loop, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    loop[layer].uv = (a / nu * size_m[0], b / nv * size_m[1])
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(slot(mat))
        if thickness:
            mod = ob.modifiers.new("solid", "SOLIDIFY")
            mod.thickness, mod.offset = thickness, 0
            self._apply(ob)
        self._shade(ob, smooth)
        self.objects.append(ob)
        return ob

    # -------------------------------------------------------- whole-part operations
    def move(self, objects, offset=(0, 0, 0), rot_z=0.0, scale=1.0):
        m = Matrix.Translation(Vector(offset)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(scale, 4)
        for ob in objects if isinstance(objects, (list, tuple)) else [objects]:
            ob.data.transform(m)

    def join(self):
        bpy.ops.object.select_all(action="DESELECT")
        for ob in self.objects:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = self.objects[0]
        bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = ob.data.name = self.name
        self.objects = [ob]
        return ob


def asset_name(piece_id):
    """kit.window.louvre -> SM_window_louvre"""
    return "SM_" + "_".join(piece_id.split(".")[1:])


def build(piece_id):
    fn, info = PIECES[piece_id]
    part = Part(asset_name(piece_id), seed=sum(map(ord, piece_id)))
    fn(part)
    ob = part.join()
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    lo = [min(v.co[i] for v in ob.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in ob.data.vertices) for i in range(3)]
    return ob, dict(id=piece_id, asset=ob.name, tris=tris, slots=[m.name for m in ob.data.materials],
                    min_cm=[round(x * 100, 1) for x in lo], max_cm=[round(x * 100, 1) for x in hi], **info)


def export_fbx(ob, folder):
    os.makedirs(folder, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    path = os.path.join(folder, ob.name + ".fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
                             mesh_smooth_type="OFF", use_tspace=False, add_leaf_bones=False, bake_anim=False,
                             axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             path_mode="STRIP")
    return path
