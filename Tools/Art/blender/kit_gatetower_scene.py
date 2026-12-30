"""Renders an assembled Gate tower from the exported FBX files and its placement list, so the picture tests what the game will receive.

  blender -b -t 2 --factory-startup --python kit_gatetower_scene.py -- --fbx <dir> --rank f --shots plaza,rift --out <folder/prefix_> [--samples 32]

Every shot is a row of SHOTS: eye, target, lens, sun (degrees), size. Eye height is 1.6 m above whatever a person would stand on.
Concrete is mapped from world space with macro and run-off noise, as M_PW_Surface does it in Unreal; the rift's gate_glow vertex colour drives
its light, as surfaces_gatetower.json asks. The sky is Blender's own sky model, not an HDRI."""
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
    teal, violet = (47, 209, 196), (138, 79, 224)
    for r in rows:
        m = bpy.data.materials.get(r["id"])
        b = m and next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        if r.get("kind") == "emissive":
            b.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
        if r["id"] in ("gatetower_seal_clearcoat", "gatetower_hazard_yellow", "gatetower_rift_shard"):
            b.inputs["Coat Weight"].default_value = 1.0
            b.inputs["Coat Roughness"].default_value = 0.06
        if r["id"] == "gatetower_glass_clear":
            b.inputs["Base Color"].default_value = (0.93, 0.96, 0.95, 1)
            b.inputs["Transmission Weight"].default_value, b.inputs["Roughness"].default_value, b.inputs["IOR"].default_value = 1.0, 0.0, 1.22
        if r["id"].startswith("gatetower_rift_"):
            c, power, rim = {"membrane": (teal, 2.4, 0.30), "deep": (teal, 0.25, 0.05), "vein": (teal, 3.0, 0), "core": (teal, 7.0, 0), "edge": (violet, 5.0, 0),
                             "shard": (violet, 0.9, 0), "fracture": (violet, 0.9, 0)}[r["id"].rsplit("_", 1)[1]]
            rift_glow(m, r, c, power, rim)
        elif r.get("kind", "surface") == "surface" and not r.get("scalars", {}).get("UseMeshUV") and r["id"].startswith(("gatetower_", "concrete")):
            world_mapped(m, r)


def lin(c):
    return ((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 3294


def world_mapped(m, row):
    """Swaps a preview material's UVs for world space along the wall, and adds the macro and streak noise the Unreal master has."""
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    scale = next((n for n in nt.nodes if n.type == "MAPPING"), None)
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if scale is None:
        return
    geo = N("ShaderNodeNewGeometry")

    def vm(op, a, b=None, vec=None):
        n = N("ShaderNodeVectorMath")
        n.operation = op
        L(a, n.inputs[0])
        if b is not None:
            L(b, n.inputs[1])
        if vec is not None:
            n.inputs[1].default_value = vec
        return n
    along = vm("NORMALIZE", vm("CROSS_PRODUCT", geo.outputs["True Normal"], vec=(0, 0, 1)).outputs[0])
    u = vm("DOT_PRODUCT", geo.outputs["Position"], along.outputs[0])
    q, nq = N("ShaderNodeSeparateXYZ"), N("ShaderNodeSeparateXYZ")
    L(geo.outputs["Position"], q.inputs[0])
    L(geo.outputs["True Normal"], nq.inputs[0])
    wall = N("ShaderNodeCombineXYZ")
    L(u.outputs["Value"], wall.inputs[0])
    L(q.outputs[2], wall.inputs[1])
    level = N("ShaderNodeMath")
    level.operation = "ABSOLUTE"
    L(nq.outputs[2], level.inputs[0])
    flat_ = N("ShaderNodeMath")
    flat_.operation = "GREATER_THAN"
    flat_.inputs[1].default_value = 0.7
    L(level.outputs[0], flat_.inputs[0])
    mix = N("ShaderNodeMix")
    mix.data_type = "VECTOR"
    L(flat_.outputs[0], mix.inputs["Factor"])
    a, b = [next(i for i in mix.inputs if i.identifier == k) for k in ("A_Vector", "B_Vector")]
    L(wall.outputs[0], a)
    L(geo.outputs["Position"], b)
    out = next(o for o in mix.outputs if o.type == "VECTOR")
    for k in list(scale.inputs["Vector"].links):
        nt.links.remove(k)
    L(out, scale.inputs["Vector"])
    sc = row.get("scalars", {})
    src = bsdf.inputs["Base Color"].links[0].from_socket
    for stretch, detail, lo, amount in (((0.09, 0.09, 1), 3, 0.35, sc.get("MacroVariation", 0.1) * 1.6), ((1.1, 0.045, 1), 5, 0.48, sc.get("Streaks", 0.3) * 0.9)):
        mp, nz, ramp, mul = N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeMix")
        mp.inputs["Scale"].default_value = stretch
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.0, detail
        L(out, mp.inputs["Vector"])
        L(mp.outputs[0], nz.inputs["Vector"])
        ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = lo, lo + 0.25
        ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = 1.0, 1.0 - amount
        L(nz.outputs[0], ramp.inputs["Value"])
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        L(src, mul.inputs["A"])
        L(ramp.outputs[0], mul.inputs["B"])
        src = mul.outputs["Result"]
    L(src, bsdf.inputs["Base Color"])


def rift_glow(m, row, colour, strength, rim):
    """Emission from the red channel of gate_glow, with a rim that brightens where the skin turns away."""
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    vc, sep = N("ShaderNodeVertexColor"), N("ShaderNodeSeparateColor")
    vc.layer_name = "gate_glow"
    L(vc.outputs[0], sep.inputs[0])
    fr, add, mul = N("ShaderNodeLayerWeight"), N("ShaderNodeMath"), N("ShaderNodeMath")
    fr.inputs[0].default_value = 0.25
    k = N("ShaderNodeMath")
    k.operation, k.inputs[1].default_value = "MULTIPLY", rim
    L(fr.outputs["Facing"], k.inputs[0])
    add.operation = "ADD"
    L(sep.outputs[0], add.inputs[0])
    L(k.outputs[0], add.inputs[1])
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", strength
    pw = N("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 2.6
    L(add.outputs[0], pw.inputs[0])
    L(pw.outputs[0], mul.inputs[0])
    b.inputs["Emission Color"].default_value = (*[lin(c) for c in colour], 1)
    L(mul.outputs[0], b.inputs["Emission Strength"])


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
    """A 1.7 m cut-out board like the ones on an architect's model, only so that the eye has a scale. Not an asset."""
    half = [(0.0, 1.70), (0.06, 1.69), (0.09, 1.62), (0.085, 1.53), (0.05, 1.46), (0.06, 1.42), (0.17, 1.38), (0.22, 1.30), (0.25, 1.05), (0.26, 0.80), (0.21, 0.79), (0.19, 1.02), (0.165, 1.16),
            (0.16, 0.95), (0.175, 0.80), (0.16, 0.45), (0.14, 0.06), (0.17, 0.0), (0.05, 0.0), (0.045, 0.45), (0.0, 0.76)]
    ring = half + [(-u, v) for u, v in half[-2:0:-1]]
    n = len(ring)
    me = bpy.data.meshes.new("person")
    me.from_pydata([(u, d, v) for d in (-0.012, 0.012) for u, v in ring], [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    me.materials.append(flat("p", [0.12, 0.12, 0.13], 0.9))
    ob = bpy.data.objects.new("person", me)
    ob.location = (x, y, z)
    bpy.context.scene.collection.objects.link(ob)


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


HERO, NOON, SIDE_SUN, DUSK = (56, 0, -42), (30, 0, -30), (56, 0, -10), (83, 0, 200)
# name: (eye, target, lens, sun, (width, height))
SHOTS = {
    "f": {
        "hero": ((-4.4, -26.5, 1.6), (0.4, 0, 13.2), 19, HERO, (1200, 1500)),
        "plaza": ((-3.0, -29.0, 1.6), (0.5, 0, 14.4), 19, HERO, (1100, 1500)),
        "street": ((-7, -43, 1.6), (1, 0, 13), 20, HERO, (1300, 1100)),
        "gate_2m": ((2.2, -34.0, 1.6), (3.9, -32, 1.5), 22, HERO, (1300, 1100)),
        "walk_2m": ((-5.6, 3.6, 9.6), (-3.9, 4.0, 8.7), 20, (50, 0, -120), (1300, 1100)),
        "rift_2m": ((0.4, -6.2, 10.6), (0.0, -2.5, 11.6), 20, HERO, (1300, 1100)),
        "rift_eye": ((1.3, -10.5, 9.6), (0.0, 0, 12.0), 24, HERO, (1100, 1500)),
        "hall_2m": ((8.5, -25.7, 2.05), (7.5, -22.6, 1.62), 20, HERO, (1300, 1100)),
        "scaffold_2m": ((8.6, -0.6, 1.6), (6.6, 1.2, 2.2), 20, SIDE_SUN, (1300, 1100)),
        "sensor_2m": ((-5.2, -6.3, 17.6), (-3.9, -4.0, 17.9), 22, HERO, (1300, 1100)),
        "yard": ((-14, -16.0, 1.6), (6, -24, 1.2), 20, HERO, (1500, 1000)),
        "feeder_2m": ((-9.2, -21.6, 1.6), (-5.6, -13.5, 0.5), 20, HERO, (1300, 1100)),
        "skyline": ((0, -2000, 26), (0, 0, 78), 170, DUSK, (1600, 900)),
    },
    "d": {
        "hero": ((1.9, -40.6, 1.6), (-1.0, 0, 31.0), 17.5, HERO, (1300, 1600)),
        "plaza": ((1.9, -40.6, 1.6), (-1.2, 0, 34.0), 16, HERO, (1100, 1500)),
        "door": ((2.6, -17.5, 1.6), (-0.6, -10, 5.2), 20, HERO, (1100, 1500)),
        "riser_2m": ((-7.75, 8.0, 9.7), (-9.9, 3.6, 9.3), 20, (50, 0, -120), (1300, 1100)),
        "back": ((-16, 16, 1.6), (-6, 0, 14), 18, (50, 0, -120), (1300, 1100)),
        "whole": ((84, -161, 41), (0, -4, 43), 50, HERO, (1100, 1500)),
        "skyline": ((0, -2000, 26), (0, 0, 78), 170, DUSK, (1600, 900)),
    },
    "b": {
        "plaza": ((1.6, -44.0, 1.6), (-0.5, 0, 50.0), 13, HERO, (1100, 1500)),
        "foot_eye": ((17.5, -17.0, 1.6), (8, -10, 7), 18, SIDE_SUN, (1300, 1100)),
        "rear_eye": ((-34, 30, 1.6), (-4, 0, 60), 17, (50, 0, -150), (1300, 1100)),
        "lug_2m": ((-8.0, -15.8, 1.6), (-9.6, -13.2, 1.5), 22, HERO, (1300, 1100)),
        "leak_2m": ((5.3, -18.0, 15.2), (3.7, -14.4, 17.6), 20, HERO, (1100, 1400)),
        "rakerhead_2m": ((10.6, -8.6, 91.6), (5.4, -4.2, 94.4), 26, HERO, (1300, 1100)),
        "whole": ((149, -287, 73), (0, -4, 83), 50, HERO, (1100, 1500)),
        "skyline": ((0, -2000, 26), (0, 0, 78), 170, DUSK, (1600, 900)),
    },
    "all": {   # the three side by side; needs a placement list that joins them, 230 m apart
        "skyline": ((0, -2000, 26), (0, 0, 74), 118, DUSK, (1920, 1080)),
        "family": ((-70, -470, 60), (-20, 0, 72), 34, HERO, (1920, 1080)),
    },
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fbx", required=True)
    ap.add_argument("--rank", required=True)
    ap.add_argument("--shots", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--extra", default="", help="JSON file with more shots, same rows")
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

    shots = dict(SHOTS[a.rank])
    if a.extra:
        with open(a.extra, encoding="utf-8") as f:
            shots.update(json.load(f).get(a.rank, {}))
    box((-4000, -4000, -1), (4000, 4000, -0.13), flat("ground", (0.13, 0.12, 0.11), 0.95))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_end = 9000
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    sky = w.node_tree.nodes.new("ShaderNodeTexSky")
    sky.sky_type = next(t for t in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE") if t in sky.bl_rna.properties["sky_type"].enum_items.keys())
    if hasattr(sky, "sun_disc"):
        sky.sun_disc = False
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.angle = math.radians(1.0)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = a.samples, True
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "OPTIX"
    pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    people = False
    for name in a.shots.split(","):
        eye, at, lens, tilt, size = shots[name]
        low = tilt[0] > 75
        if low:
            city(5, -900, 1200)
        elif name == "plaza" and not people:
            people = True
            fy = {"f": -32, "d": -44, "b": -48, "all": 0}[a.rank]
            for x, y, c in ((-2.6, fy + 13.0, 0), (-1.9, fy + 13.4, 0), (3.2, fy + 14, 0)):
                person(x, y, 0, c)
        up = Euler([math.radians(v) for v in tilt], "XYZ").to_matrix() @ Vector((0, 0, 1))
        sky.sun_elevation, sky.sun_rotation = math.asin(max(0.03, up.z)), math.atan2(up.x, up.y)
        bg.inputs[0].default_value = (0.90, 0.55, 0.33, 1)
        if low:
            for k in list(bg.inputs[0].links):
                w.node_tree.links.remove(k)
        else:
            w.node_tree.links.new(sky.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.9 if low else 0.13
        sun.data.energy, sun.data.color = (1.2, (1.0, 0.7, 0.45)) if low else (3.6, (1.0, 0.90, 0.76))
        sun.rotation_euler = [math.radians(v) for v in tilt]
        cam.location, cam.data.lens = eye, lens
        cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = size
        sc.render.filepath = f"{a.out}{name}.png"
        bpy.ops.render.render(write_still=True)
        print("SHOT", sc.render.filepath, flush=True)


main()
