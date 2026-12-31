"""Builds the landmarks: near sections, the pieces they share, a far version of each, where everything goes, and test pictures.

  blender -b --factory-startup --python build_landmarks.py -- --names column,secretariat --out D:\\PWWork\\artlab\\fbx\\landmark
          [--textures D:\\PWWork\\artlab\\tex] [--views eye,night | all | none] [--sheets D:\\PWWork\\artlab\\sheets] [--samples 40] [--no-export] [--grey]

Writes SM_landmark_<name>_<section>.fbx, SM_landmark_<name>_far.fbx, SM_landmarkpart_<piece>.fbx and ../landmarks/<name>.json (placement in
game axes: X east, Y south, centimetres, yaw as Unreal turns). In a test picture magenta means a face seen from behind, or a slot without a row.
Exit code 1 on a missing slot, a tilted piece or a model outside its size.
"""
import argparse
import glob
import importlib
import json
import math
import os
import sys
import traceback

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import pwkit  # noqa: E402
import kit_landmark_lib as lib  # noqa: E402

MODULES = dict(column="kit_landmark_column", secretariat="kit_landmark_secretariat", posthouse="kit_landmark_posthouse", store="kit_landmark_esplanade",
               mansions="kit_landmark_esplanade_b", tank="kit_landmark_tank", terminus="kit_landmark_terminus", northmansion="kit_landmark_mansion")


def rows():
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(path, encoding="utf-8") as f:
            for r in json.load(f)["surfaces"]:
                out[r["id"]] = r
    return out


def lin(c):
    return [((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 3294 for v in c]


def paint(textures, table, night, grey):
    """The texture sets and tints Unreal will use. A face seen from behind glows magenta, as it would be a hole in Unreal."""
    for mat in bpy.data.materials:
        row, nt = table.get(mat.name), mat.node_tree
        if row is None:
            if not mat.name.startswith("scene_"):
                nt.nodes.clear()
                e, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
                e.inputs[0].default_value = (1, 0, 1, 1)
                nt.links.new(e.outputs[0], o.inputs[0])
            continue
        nt.nodes.clear()
        out, bsdf = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
        kind, tint = row.get("kind", "surface"), (*lin(row.get("tint", [255, 255, 255])), 1)
        bsdf.inputs["Base Color"].default_value = (.35, .35, .35, 1) if grey else tint
        bsdf.inputs["Roughness"].default_value = row.get("roughness", .8)
        bsdf.inputs["Metallic"].default_value = 0 if grey else row.get("metallic", 0)
        bsdf.inputs["Coat Weight"].default_value = row.get("clear_coat", 0)
        bsdf.inputs["Coat Roughness"].default_value = row.get("clear_coat_roughness", .2)
        shader = bsdf.outputs[0]
        if kind == "glass":
            glossy, clear, mix = nt.nodes.new("ShaderNodeBsdfGlossy"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
            fres = nt.nodes.new("ShaderNodeFresnel")
            glossy.inputs["Roughness"].default_value = .04
            clear.inputs[0].default_value = tint
            nt.links.new(fres.outputs[0], mix.inputs[0]); nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(glossy.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs[0])
            continue
        if kind == "emissive":
            bsdf.inputs["Base Color"].default_value = (.03, .025, .02, 1) if "room" in mat.name else (.75, .72, .66, 1)
            bsdf.inputs["Emission Color"].default_value = tint
            bsdf.inputs["Emission Strength"].default_value = row.get("strength", 4) * (1.0 if night else .01)
        base = os.path.join(textures, f"T_{row.get('set')}_")
        if kind == "surface" and not grey and os.path.exists(base + "BC.png"):
            uv, scale = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
            scale.inputs["Scale"].default_value = (1 / row["tile_m"],) * 3
            nt.links.new(uv.outputs["UV"], scale.inputs["Vector"])

            def tex(suffix, data):
                t = nt.nodes.new("ShaderNodeTexImage")
                t.image = bpy.data.images.load(base + suffix + ".png", check_existing=True)
                t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
                nt.links.new(scale.outputs[0], t.inputs[0])
                return t
            bc, orm, nrm = tex("BC", False), tex("ORMH", True), tex("N", True)
            bc.image.alpha_mode = "CHANNEL_PACKED"
            m = nt.nodes.new("ShaderNodeMix")
            m.data_type, m.blend_type = "RGBA", "MULTIPLY"
            m.inputs["B"].default_value = (*[min(1.0, c * 1.2) for c in tint[:3]], 1)
            nt.links.new(bc.outputs["Color"], m.inputs["A"]); nt.links.new(bc.outputs["Alpha"], m.inputs["Factor"])
            nt.links.new(m.outputs["Result"], bsdf.inputs["Base Color"])
            split = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(orm.outputs["Color"], split.inputs[0]); nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            if hasattr(nm, "convention"):
                nm.convention = "DIRECTX"
            nt.links.new(nrm.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
        geo, mix, bad = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeEmission")
        bad.inputs[0].default_value = (1, 0, 1, 1)
        path = nt.nodes.new("ShaderNodeLightPath")
        both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"
        nt.links.new(geo.outputs["Backfacing"], both.inputs[0]); nt.links.new(path.outputs["Is Camera Ray"], both.inputs[1])
        nt.links.new(both.outputs[0], mix.inputs[0]); nt.links.new(shader, mix.inputs[1]); nt.links.new(bad.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])


def gpu():
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if [d for d in prefs.devices if d.type == kind]:
                for d in prefs.devices:
                    d.use = d.type == kind
                bpy.context.scene.cycles.device = "GPU"
                return
        except Exception:
            continue


def scene_mat(name, colour, rough=.85, spec=.5):
    m = bpy.data.materials.new("scene_" + name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(colour), 1)
    b.inputs["Roughness"].default_value = rough
    return m


def stage(work, water):
    """Paving, a few people of 1.65 m for scale, and for the tank a sheet of water."""
    if not water:
        bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -.02))
        bpy.context.object.data.materials.append(scene_mat("ground", (112, 108, 100)))
        return
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.30))
    bpy.context.object.data.materials.append(scene_mat("water", (30, 40, 34), .06))
    paving, ring = lib.Mesh(), lib.outline("tank")
    paving.poly([(-450, -450, -.02), (450, -450, -.02), (450, 450, -.02), (-450, 450, -.02)], "scene_ground", (0, 1), [[(x * 1.018, y * 1.025, -.02) for x, y in ring[::-1]]])
    ob = paving.object("paving")
    ob.data.materials.clear()
    ob.data.materials.append(scene_mat("ground2", (112, 108, 100)))


def person(x, y, z=0.0):
    b = lib.Mesh()
    with b.at(x, y, z):
        b.lathe([(.14, 0), (.17, .5), (.2, .95), (.22, 1.3), (.12, 1.42), (.08, 1.45), (.11, 1.52), (.1, 1.62), (.001, 1.67)], "scene_person", 14)
    ob = b.object("person")
    ob.data.materials.clear()
    ob.data.materials.append(bpy.data.materials.get("scene_person2") or scene_mat("person2", (92, 84, 110)))


def light_rig(sc, night, sun_at):
    world = bpy.data.worlds.get("w") or bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (.10, .16, .34, 1) if night else (.52, .68, .95, 1)
    bg.inputs[1].default_value = .10 if night else .75
    for ob in [o for o in sc.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(ob)
    if not night:
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sc.collection.objects.link(sun)
        sun.data.energy, sun.data.angle, sun.data.color = 4.2, math.radians(.6), (1, .92, .80)
        az, el = (math.radians(v) for v in sun_at)
        d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
        sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def night_lights(sc, work):
    for i, l in enumerate(work.lights):
        kind = "SPOT" if l["kind"] == "graze" else "POINT"
        data = bpy.data.lights.new(f"n{i}", kind)
        data.energy = l["lumens"] * .012 * (min(20.0, 2 / (1 - math.cos(math.radians(min(85, l["cone"]))))) if kind == "SPOT" else 1)      # Unreal squeezes a spot's lumens into its cone
        data.color = (1, .60, .30) if l["kelvin"] < 2600 else (1, .66, .36)
        data.shadow_soft_size = .08
        if kind == "SPOT":
            data.spot_size, data.spot_blend = math.radians(min(170, l["cone"] * 2)), .8
        ob = bpy.data.objects.new(f"n{i}", data)
        sc.collection.objects.link(ob)
        ob.location = l["at"]
        ob.rotation_euler = Vector(l["aim"]).to_track_quat("-Z", "Y").to_euler()


def shoot(name, view, v, a, work):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = v["cam"]
    cam.rotation_euler = (Vector(v["look"]) - Vector(v["cam"])).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.clip_end, cam.data.shift_y = v.get("lens", 35), 2000, v.get("shift", 0)
    sc.render.resolution_x, sc.render.resolution_y = (1000, 1400) if v.get("tall") else (1700, 960)
    night = v.get("night", False)
    light_rig(sc, night, v.get("sun", (225, 38)))
    if night:
        night_lights(sc, work)
    paint(a.textures, rows(), night, a.grey)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = v.get("exposure", .6 if night else .25)
    path = os.path.join(a.sheets, f"landmark_{name}_{view}.png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("SHEET", path, flush=True)


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def game(m):
    """A Blender matrix as [x, y, z cm, yaw, scales] in game axes. A piece that is tilted cannot be written this way and is a fault."""
    loc, rot, sc = m.decompose()
    e = rot.to_euler("XYZ")
    if abs(e.x) > 1e-3 or abs(e.y) > 1e-3 or min(sc) <= 0:
        raise ValueError("tilted or mirrored piece")
    out = [round(loc.x * 100, 1), round(-loc.y * 100, 1), round(loc.z * 100, 1), round(-math.degrees(e.z), 2) + 0.0]
    return out + ([] if max(abs(s - 1) for s in sc) < 1e-4 else [round(s, 4) for s in sc])


def one(name, a, known):
    pwkit.reset()
    module = importlib.import_module(MODULES[name])
    fn, views = getattr(module, "build_" + name, None) or module.build, getattr(module, "VIEWS_" + name.upper(), None) or module.VIEWS
    work = lib.Work(name)
    fn(work)
    bad, report = [], dict(sections={}, parts={})
    sections = [(s, m.object(f"SM_landmark_{name}_{s}")) for s, m in work.sections.items() if m.f]
    far = lib.Work(name, far=True)
    fn(far)
    far_ob = far.sections["far"].object(f"SM_landmark_{name}_far", 30)
    pieces = {}
    for n in work.used():
        m = lib.Mesh()
        lib.PARTS[n](m)
        pieces[n] = m.object(f"SM_landmarkpart_{n}")
    for ob in [o for _, o in sections] + [far_ob] + list(pieces.values()):
        bad += [f"{ob.name}: no surface row for {m.name}" for m in ob.data.materials if m.name not in known]
    lo = [min((o.matrix_world @ v.co)[i] for _, o in sections for v in o.data.vertices) for i in range(3)]
    hi = [max((o.matrix_world @ v.co)[i] for _, o in sections for v in o.data.vertices) for i in range(3)]
    placed = {}
    for n, m, group in work.items:
        try:
            placed.setdefault(n, dict(group=group, at=[]))["at"].append(game(m))
        except ValueError as e:
            bad.append(f"{name}/{n}: {e}")
    unique, placed_tris = sum(tris(o.data) for _, o in sections), sum(tris(pieces[n].data) * len(p["at"]) for n, p in placed.items())
    src = lib.OUTLINES[name]
    data = dict(landmark=name, tile=src["tile"], replaces_hash=src["hash"], pivot_game_cm=src["pivot_game_cm"], yaw=0,
                size_m=dict(low=[round(v, 2) for v in lo], high=[round(v, 2) for v in hi]),
                sections=[dict(asset=o.name, tris=tris(o.data), slots=[m.name for m in o.data.materials]) for _, o in sections],
                far=dict(asset=far_ob.name, tris=tris(far_ob.data)),
                pieces=[dict(asset=f"SM_landmarkpart_{n}", group=p["group"], tris=tris(pieces[n].data), at=p["at"]) for n, p in sorted(placed.items())],
                lights=[dict(kind=l["kind"], group=l["group"], at_cm=[round(l["at"][0] * 100, 1), round(-l["at"][1] * 100, 1), round(l["at"][2] * 100, 1)], aim=[round(l["aim"][0], 3), round(-l["aim"][1], 3), round(l["aim"][2], 3)],
                             lumens=l["lumens"], kelvin=l["kelvin"], cone=l["cone"], reach_m=l["reach_m"]) for l in work.lights])
    print(f"LANDMARK {name} sections={len(sections)} own={unique} pieces={len(pieces)} placed={len(work.items)} all={unique + placed_tris} far={tris(far_ob.data)} lights={len(work.lights)} low={data['size_m']['low']} high={data['size_m']['high']}", flush=True)
    if not a.no_export:
        folder = os.path.join(HERE, "..", "landmarks")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, separators=(",", ":")).replace('{"asset"', '\n{"asset"').replace('{"kind"', '\n{"kind"') + "\n")
        for ob in [o for _, o in sections] + [far_ob] + list(pieces.values()):
            pwkit.export_fbx(ob, a.out)
    wanted = [] if a.views == "none" else list(views) if a.views == "all" else [v for v in a.views.split(",") if v in views]
    if wanted:
        for ob in list(pieces.values()):
            bpy.context.scene.collection.objects.unlink(ob)
        copies = []
        for n, m, _ in work.items:
            o = bpy.data.objects.new(n, pieces[n].data)
            o.matrix_world = m
            bpy.context.scene.collection.objects.link(o)
            copies.append(o)
        stage(work, name == "tank")
        for spot in getattr(module, "PEOPLE", {}).get(name, []) if isinstance(getattr(module, "PEOPLE", None), dict) else []:
            person(*spot)
        gpu()
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.samples, sc.cycles.use_denoising = a.samples, True
        sc.cycles.max_bounces = 5
        for view in wanted:
            far_view = view.startswith("far")
            far_ob.hide_render = not far_view
            for o in copies + [o for _, o in sections]:
                o.hide_render = far_view
            shoot(name, view, views[view], a, work)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--names", required=True)
    ap.add_argument("--out", default="D:/PWWork/artlab/fbx/landmark")
    ap.add_argument("--textures", default="D:/PWWork/artlab/tex")
    ap.add_argument("--sheets", default="D:/PWWork/artlab/sheets")
    ap.add_argument("--views", default="all")
    ap.add_argument("--samples", type=int, default=40)
    ap.add_argument("--no-export", action="store_true")
    ap.add_argument("--grey", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    known, bad = rows(), []
    for name in a.names.split(","):
        try:
            bad += one(name, a, known)
        except Exception as e:                                     # one broken landmark must not cost the others their turn
            traceback.print_exc()
            bad.append(f"{name}: {type(e).__name__}: {e}")
    for line in sorted(set(bad)):
        print("PROBLEM", line, flush=True)
    sys.stdout.flush()
    os._exit(1 if bad else 0)


main()
