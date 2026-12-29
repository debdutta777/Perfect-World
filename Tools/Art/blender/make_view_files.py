"""Makes one self-contained .blend per whole model, so a person can open it and look round. Built from the exported FBX files.

  blender -b -t 2 --factory-startup --python make_view_files.py -- <house|gate|tram> <out folder>

Writes <out>/<name>.blend with its textures packed at 1024 px, and <out>/<name>.png as proof that it draws."""
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FBX = r"D:\PWWork\artlab\fbx"
TEX = r"D:\PWWork\artlab\tex"
MODELS = {  # file name, camera, target, lens
    "house": ("corner_house", (9.0, -15.0, 4.0), (-2.6, 1.0, 6.2), 26.0),
    "gate": ("gate_tower_small", (24.0, -52.0, 20.0), (0.0, 0.0, 15.0), 32.0),
    "tram": ("tram", (13.0, -13.0, 4.5), (0.0, 0.0, 1.6), 32.0),
}


def rows(kind):
    """(asset, matrix) for every placed piece."""
    if kind == "gate":
        with open(os.path.join(FBX, "gatetower", "placement_gatetower_rank_f.json"), encoding="utf-8") as f:
            return [(i["asset"], Matrix.Translation(i["at"]) @ Euler([math.radians(r) for r in i["rot"]], "XYZ").to_matrix().to_4x4()
                     @ Matrix.Diagonal((*i["scale"], 1))) for i in json.load(f)["items"]]
    if kind == "house":
        with open(os.path.join(FBX, "northfacade", "corner_house_placements.json"), encoding="utf-8") as f:
            return [("SM_" + p["piece"].split(".", 1)[1].replace(".", "_"), Matrix.Translation(p["at"])
                     @ Matrix.Rotation(math.radians(p["yaw"]), 4, "Z") @ Matrix.Diagonal((*p["scale"], 1))) for p in json.load(f)["pieces"]]
    return [("SM_transit_tram_static", Matrix.Identity(4))]


def main():
    kind, out = sys.argv[sys.argv.index("--") + 1:][:2]
    name, eye, target, lens = MODELS[kind]
    os.makedirs(out, exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    sc = bpy.context.scene
    placed = rows(kind)
    files = {os.path.splitext(os.path.basename(p))[0]: p for p in glob.glob(os.path.join(FBX, "*", "SM_*.fbx"))}
    missing = sorted({a for a, _ in placed if a not in files})
    mesh, base = {}, {}
    for asset in sorted({a for a, _ in placed} - set(missing)):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=files[asset])
        new = set(bpy.data.objects) - before
        ob = next(o for o in new if o.type == "MESH" and not o.name.startswith("UCX_"))
        mesh[asset], base[asset] = ob.data, ob.matrix_world.copy()
        for o in new:
            bpy.data.objects.remove(o)
    for m in list(bpy.data.materials):  # the importer numbers repeated slots: merge them by name
        root = bpy.data.materials.get(m.name.split(".")[0])
        if root and root is not m:
            m.user_remap(root)
            bpy.data.materials.remove(m)
    for asset, at in placed:
        if asset in mesh:
            ob = bpy.data.objects.new(asset, mesh[asset])
            sc.collection.objects.link(ob)
            ob.matrix_world = at @ base[asset]

    path = os.path.join(HERE, "build_kit.py")
    with open(path, encoding="utf-8") as f:
        text = f.read().rsplit("\nmain()", 1)[0]
    ns = {"__file__": path, "__name__": "build_kit_part"}
    exec(compile(text, path, "exec"), ns)
    surfaces = []
    for q in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(q, encoding="utf-8") as f:
            surfaces += json.load(f)["surfaces"]
    unknown = sorted({m.name for m in bpy.data.materials} - {r["id"] for r in surfaces})
    ns["paint_preview_materials"](TEX, surfaces)

    ground = bpy.data.materials.new("view_ground")
    ground.use_nodes = True
    ground.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.12, 0.12, 1)
    me = bpy.data.meshes.new("view_ground")
    me.from_pydata([(-150, -150, -0.2), (150, -150, -0.2), (150, 150, -0.2), (-150, 150, -0.2)], [], [(0, 1, 2, 3)])
    me.materials.append(ground)
    sc.collection.objects.link(bpy.data.objects.new("view_ground", me))
    for im in bpy.data.images:
        if im.source == "FILE" and im.size[0]:
            if im.size[0] > 1024:
                im.scale(1024, 1024)
            im.pack()

    world = bpy.data.worlds.new("view_sky")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.65, 0.80, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 4.0, math.radians(1.0), (1.0, 0.91, 0.78)
    sun.rotation_euler = Vector((-0.6, 0.6, -0.8)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location, cam.data.lens, cam.data.clip_end = eye, lens, 2000
    turn = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y")
    cam.rotation_euler = turn.to_euler()
    for screen in bpy.data.screens:  # open in full colour, already looking at the model
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.shading.type, space.clip_end = "MATERIAL", 2000
                    space.shading.use_scene_lights = space.shading.use_scene_world = True
                    r = space.region_3d
                    r.view_perspective, r.view_rotation, r.view_location = "PERSP", turn, target
                    r.view_distance = (Vector(target) - Vector(eye)).length
    blend = os.path.join(out, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    print(f"VIEWFILE {blend} {os.path.getsize(blend) / 1e6:.0f} MB pieces={len(sc.collection.objects)} missing={missing} unknown_slots={unknown}", flush=True)

    bpy.ops.wm.open_mainfile(filepath=blend)  # the proof picture comes from the saved file
    sc = bpy.context.scene
    engines = [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items]
    sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in engines)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = 1400, 1000, os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("PROOF", sc.render.filepath, flush=True)


main()
