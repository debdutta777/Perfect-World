"""Renders an assembled Gate tower from the exported FBX files and its placement list, so the picture tests what the game will receive.

  blender -b -t 2 --factory-startup --python kit_gatetower_scene.py -- --fbx <dir> --rank f --shot plaza --out picture.png [--samples 32]

Shots: plaza (eye 1.6 m at the cordon), door (1.6 m, near the portal), wall (2 m from the shaft), whole (from a rooftop), skyline (2 km)."""
import argparse
import glob
import json
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def paint(textures):
    """Uses build_kit's preview materials, then stops lamps and the rift from also reflecting daylight as white paint."""
    path = os.path.join(HERE, "build_kit.py")
    with open(path, encoding="utf-8") as f:
        src = f.read().rsplit("\nmain()", 1)[0]
    ns = {"__file__": path, "__name__": "build_kit_part"}
    exec(compile(src, path, "exec"), ns)
    rows = []
    for q in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(q, encoding="utf-8") as f:
            rows += json.load(f)["surfaces"]
    ns["paint_preview_materials"](textures, rows)
    for r in rows:
        m = bpy.data.materials.get(r["id"])
        b = m and next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b and r.get("kind") == "emissive":
            b.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
        if b and (r["id"] in ("gatetower_seal_clearcoat", "gatetower_hazard_yellow", "gatetower_rift_shard")):
            b.inputs["Coat Weight"].default_value = 1.0
            b.inputs["Coat Roughness"].default_value = 0.06


def flat(name, rgb, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def box(lo, hi, mat):
    lo, hi = Vector(lo), Vector(hi)
    me = bpy.data.meshes.new("box")
    v = [(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat)
    ob = bpy.data.objects.new("box", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def person(x, y, z, rgb):
    """A 1.7 m stand-in, only so that the eye has a scale."""
    m = flat("p", rgb, 0.8)
    for r, h, zz in ((0.20, 0.62, 1.12), (0.15, 0.82, 0.41), (0.105, 0.24, 1.58)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, y, z + zz), segments=20, ring_count=12)
        o = bpy.context.object
        o.scale = (r, r * 0.75, h / 2 * 1.08)
        o.data.materials.append(m)
        bpy.ops.object.shade_smooth()


def city(seed, near, far):
    """Grey blocks for a far view; not an asset."""
    rng = random.Random(seed)
    mats = [flat("c%d" % i, c) for i, c in enumerate(((0.32, 0.30, 0.27), (0.24, 0.23, 0.22), (0.36, 0.31, 0.25), (0.20, 0.22, 0.20)))]
    for _ in range(900):
        x, y = rng.uniform(-900, 900), rng.uniform(near, far)
        if abs(x) < 60 and abs(y) < 70:
            continue
        if abs(x) < 80 and y < 0:
            continue
        w, d, h = rng.uniform(10, 26), rng.uniform(10, 24), rng.choice((7, 10, 10, 13, 13, 16, 19, 28)) * rng.uniform(0.9, 1.15)
        box((x, y, 0), (x + w, y + d, h), mats[rng.randrange(4)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fbx", required=True)
    ap.add_argument("--rank", required=True)
    ap.add_argument("--shot", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--textures", default=r"D:\PWWork\artlab\tex")
    ap.add_argument("--samples", type=int, default=32)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    with open(os.path.join(a.fbx, f"placement_gatetower_rank_{a.rank}.json"), encoding="utf-8") as f:
        items = json.load(f)["items"]
    mesh, base = {}, {}
    for asset in sorted({i["asset"] for i in items}):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(a.fbx, asset + ".fbx"))
        ob = next(o for o in set(bpy.data.objects) - before if o.type == "MESH")
        mesh[asset], base[asset] = ob.data, ob.matrix_world.copy()
        bpy.data.objects.remove(ob)
    for m in list(bpy.data.materials):  # one material per slot name, whatever the importer called the copies
        root = m.name.split(".")[0]
        if root != m.name and root in bpy.data.materials:
            m.user_remap(bpy.data.materials[root])
    total, top = 0, 0.0
    tris = {k: sum(len(q.vertices) - 2 for q in v.polygons) for k, v in mesh.items()}
    height = {k: max((base[k] @ v.co).z for v in me.vertices) for k, me in mesh.items()}
    for i in items:
        ob = bpy.data.objects.new(i["asset"], mesh[i["asset"]])
        sc.collection.objects.link(ob)
        ob.matrix_world = Matrix.Translation(i["at"]) @ Euler([math.radians(r) for r in i["rot"]], "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((*i["scale"], 1)) @ base[i["asset"]]
        total += tris[i["asset"]]
        if i["rot"][0] == i["rot"][1] == 0:
            top = max(top, i["at"][2] + height[i["asset"]])
    print(f"ASSEMBLED rank={a.rank} items={len(items)} unique_tris={sum(tris.values())} placed_tris={total} top_m={top:.1f}", flush=True)
    paint(a.textures)

    big = {"f": (20, -32, 36), "d": (28, -44, 93), "b": (40, -48, 180)}[a.rank]
    ground = flat("ground", (0.13, 0.12, 0.11), 0.95)
    box((-4000, -4000, -1), (4000, 4000, -0.02), ground)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_end = 9000
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    sky, strength = ((0.55, 0.62, 0.72, 1), 0.75)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 3.4, math.radians(1.5), (1.0, 0.88, 0.70)
    sun.rotation_euler = (math.radians(56), 0, math.radians(-42))
    H, fy = big[2], big[1]
    sc.render.resolution_x, sc.render.resolution_y = 1100, 1500
    if a.shot == "plaza":
        eye, at, lens = ({"f": -3.0, "d": 5.8, "b": 7.0}[a.rank], fy + 3.0, 1.6), (-0.5, 0, H * (0.31 if a.rank == "b" else 0.40)), {"f": 19, "d": 15, "b": 13}[a.rank]
        for x, y, c in ((-3.6, fy + 8.5, (0.25, 0.05, 0.04)), (-2.7, fy + 8.9, (0.05, 0.10, 0.22)), (5.0, fy + 13, (0.35, 0.28, 0.12))):
            person(x, y, 0, c)
    elif a.shot == "door":
        r = {"f": 4.83, "d": 10.05, "b": 15.2}[a.rank]
        eye, at, lens = (2.6, -r - 7.5, 1.6), (-0.6, -r, 5.2), 20
        person(-1.9, -r - 1.7, 0, (0.10, 0.12, 0.25))
    elif a.shot == "wall":
        r = {"f": 4.83, "d": 10.05, "b": 15.2}[a.rank]
        eye, at, lens = (-r * 0.62 - 1.2, -r * 0.92 - 2.1, 5.7), (-r * 0.55, -r * 0.62, 6.1), 20
    elif a.shot == "whole":
        eye, at, lens = (H * 0.75 + 14, -H * 1.45 - 26, H * 0.36 + 8), (0, -4, H * 0.46), 50
    else:
        city(5, -900, 1200)
        eye, at, lens = (0, -2000, 26), (0, 0, 78), 170
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        sky, strength = (0.90, 0.55, 0.33, 1), 0.9
        sun.rotation_euler = (math.radians(83), 0, math.radians(200))
        sun.data.energy = 1.2
    w.node_tree.nodes["Background"].inputs[0].default_value = sky
    w.node_tree.nodes["Background"].inputs[1].default_value = strength
    cam.location, cam.data.lens = eye, lens
    cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = a.samples, True
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "OPTIX"
    pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
    sc.view_settings.view_transform = "AgX"
    sc.render.filepath = a.out
    bpy.ops.render.render(write_still=True)
    print("SHOT", a.out, flush=True)


main()
