"""Contact sheet of exported props: reads the FBX files back, so it shows what Unreal will get, leaves cut out and all.

  blender -b --factory-startup --python prop_sheet.py -- --fbx <dir> --textures <dir> --out sheet.png
          --only brass_pot_01,tea_cup [--samples 32] [--columns 6] [--view 0.3,-1,0.45]

Each piece stands on the floor with its id, size in centimetres and triangle count in front of it.
"""
import argparse
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from surface_sheet import label, linear, surface_material, use_gpu  # noqa: E402


def material(name, row, textures):
    if row is None:
        m = bpy.data.materials.new("missing")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 0, 1, 1)
        return m
    if row.get("kind") == "prop":
        m = surface_material("m_" + name, textures, row["set"], 1.0, None)
        if row.get("masked"):
            nt = m.node_tree
            image = [n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image.name.split(".")[0].endswith("_BC")][0]
            cut = nt.nodes.new("ShaderNodeMath")
            cut.operation = "GREATER_THAN"
            cut.inputs[1].default_value = 0.4
            nt.links.new(image.outputs["Alpha"], cut.inputs[0])
            nt.links.new(cut.outputs[0], nt.nodes["Principled BSDF"].inputs["Alpha"])
        return m
    m = bpy.data.materials.new("m_" + name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*linear(row.get("tint", [200, 200, 200])), 1)
    if row.get("kind") == "emissive":
        b.inputs["Emission Color"].default_value = (*linear(row["tint"]), 1)
        b.inputs["Emission Strength"].default_value = 3
    return m


def main():
    ap = argparse.ArgumentParser()
    for name in ("--fbx", "--textures", "--out", "--only"):
        ap.add_argument(name, required=True)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--columns", type=int, default=6)
    ap.add_argument("--view", default="0.3,-1,0.45")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    rows = {}
    for path in glob.glob(os.path.join(HERE, "..", "surfaces*.json")):
        with open(path, encoding="utf-8") as f:
            rows.update({r["id"]: r for r in json.load(f)["surfaces"]})
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    made, objects = {}, []
    for piece in a.only.split(","):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(a.fbx, f"SM_scan_{piece}.fbx"))
        ob = [o for o in bpy.data.objects if o not in before][0]
        for i, m in enumerate(ob.data.materials):
            name = m.name.split(".")[0]
            if name not in made:
                made[name] = material(name, rows.get(name), a.textures)
            ob.data.materials[i] = made[name]
        ob["piece"] = piece
        objects.append(ob)
    bpy.context.view_layer.update()
    sizes = []
    for ob in objects:
        corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        lo, hi = (Vector([f(c[i] for c in corners) for i in range(3)]) for f in (min, max))
        sizes.append((lo, hi))
    biggest = max(max(hi - lo) for lo, hi in sizes)
    gap, points, y = biggest * 0.16, [], 0.0
    for start in range(0, len(objects), a.columns):
        x, line = 0.0, list(range(start, min(start + a.columns, len(objects))))
        deep = max(sizes[i][1].y - sizes[i][0].y for i in line)
        y -= (deep + max(gap * 2.2, 0.55 * max(sizes[i][1].z - sizes[i][0].z for i in line))) if start else 0
        for i in line:
            lo, hi = sizes[i]
            wide = max(hi.x - lo.x, biggest * 0.34)
            objects[i].location += Vector((x + wide / 2 - (lo.x + hi.x) / 2, y - lo.y, -lo.z))
            tris = sum(len(p.vertices) - 2 for p in objects[i].data.polygons)
            text = f"{objects[i]['piece']}\n{(hi.x - lo.x) * 100:.0f} x {(hi.y - lo.y) * 100:.0f} x {(hi.z - lo.z) * 100:.0f}  z {lo.z * 100:.0f}  {tris}"
            to = label(text, biggest * 0.026, (x, y - gap * 0.3, 0.002))
            to.rotation_euler = (0, 0, 0)
            points += [Vector((x, y - gap * 0.6, 0)), Vector((x + wide, y + hi.y - lo.y, hi.z - lo.z))]
            x += wide + gap
    bpy.ops.mesh.primitive_plane_add(size=300)
    floor = bpy.data.materials.new("floor")
    floor.use_nodes = True
    floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.16, 0.17, 1)
    bpy.context.object.data.materials.append(floor)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 3.6, math.radians(1.2), (1.0, 0.94, 0.85)
    sun.rotation_euler = Vector((0.6, 0.75, -0.9)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(sun)
    w = bpy.data.worlds.new("w")
    sc.world, w.use_nodes = w, True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.70, 0.78, 0.92, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens, cam.data.clip_end = 70, 2000
    view = Vector([float(v) for v in a.view.split(",")]).normalized()
    cam.rotation_euler = (-view).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 2000, 1300
    bpy.context.view_layer.update()
    cam.location, _ = cam.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in points for c in p])
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.transparent_max_bounces = a.samples, True, 24
    use_gpu(sc)
    sc.view_settings.view_transform = "AgX"
    sc.render.filepath = a.out
    bpy.ops.render.render(write_still=True)
    print("SHEET", a.out, flush=True)


if __name__ == "__main__":
    main()
