"""Builds kit pieces and optional contact sheets.

  blender -b --factory-startup --python build_kit.py -- --modules kit_openings,kit_home --out <fbx dir>
          [--only kit.window.louvre,...] [--sheet sheet.png] [--textures <dir of T_*.png>] [--samples 48]
"""
import argparse
import glob
import importlib
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pwkit  # noqa: E402


def paint_preview_materials(textures, rows):
    """Gives each slot a believable preview: the same texture sets and tints Unreal will use."""
    table = {r["id"]: r for r in rows}
    for mat in bpy.data.materials:
        row = table.get(mat.name)
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs[0], out.inputs[0])
        if row is None:
            bsdf.inputs["Base Color"].default_value = (1, 0, 1, 1)  # magenta: slot missing from surfaces.json
            continue
        kind = row.get("kind", "surface")
        lin = [((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 3294 for c in row.get("tint", [255, 255, 255])]
        if kind == "glass":
            bsdf.inputs["Base Color"].default_value = (*lin, 1)
            bsdf.inputs["Roughness"].default_value = 0.06
            bsdf.inputs["Transmission Weight"].default_value = 0.85
            continue
        if kind == "emissive":
            bsdf.inputs["Emission Color"].default_value = (*lin, 1)
            bsdf.inputs["Emission Strength"].default_value = row.get("strength", 4)
            continue
        if kind in ("plain", "leaf"):
            bsdf.inputs["Base Color"].default_value = (*lin, 1)
            bsdf.inputs["Roughness"].default_value = row.get("roughness", 0.5)
            bsdf.inputs["Metallic"].default_value = row.get("metallic", 0.0)
            continue
        base = os.path.join(textures, f"T_{row['set']}_")
        if not os.path.exists(base + "BC.png"):
            bsdf.inputs["Base Color"].default_value = (*lin, 1)
            bsdf.inputs["Roughness"].default_value = 0.7
            continue
        uv = nt.nodes.new("ShaderNodeTexCoord")
        scale = nt.nodes.new("ShaderNodeMapping")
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
        tint = nt.nodes.new("ShaderNodeMix"); tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
        tint.inputs["B"].default_value = (*[min(1.0, c * 1.15) for c in lin], 1)
        nt.links.new(bc.outputs["Color"], tint.inputs["A"]); nt.links.new(bc.outputs["Alpha"], tint.inputs["Factor"])
        nt.links.new(tint.outputs["Result"], bsdf.inputs["Base Color"])
        split = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(orm.outputs["Color"], split.inputs[0])
        nt.links.new(split.outputs[1], bsdf.inputs["Roughness"]); nt.links.new(split.outputs[2], bsdf.inputs["Metallic"])
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.convention = "DIRECTX" if hasattr(nm, "convention") else nm.space
        nt.links.new(nrm.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])


def contact_sheet(objects, path, samples):
    """Lays the pieces out on a floor in rows and renders them once, three-quarter view, with a person-height rule."""
    sc = bpy.context.scene
    x = y = row_depth = 0.0
    widest = 0.0
    per_row = math.ceil(math.sqrt(len(objects) * 1.7))
    for i, ob in enumerate(objects):
        lo = Vector([min(v.co[a] for v in ob.data.vertices) for a in range(3)])
        hi = Vector([max(v.co[a] for v in ob.data.vertices) for a in range(3)])
        if i % per_row == 0 and i:
            y += row_depth + 0.9; x = row_depth = 0.0
        ob.location = (x - lo.x, y - lo.y, max(0.0, -lo.z))
        x += hi.x - lo.x + 0.45
        widest, row_depth = max(widest, x), max(row_depth, hi.y - lo.y)
    depth = y + row_depth
    bpy.ops.mesh.primitive_plane_add(size=60, location=(widest / 2, depth / 2, 0))
    floor = bpy.context.object
    fm = bpy.data.materials.new("sheet_floor"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.20, 0.21, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    floor.data.materials.append(fm)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.72, 0.90, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 3.6, math.radians(1.2), (1.0, 0.93, 0.82)
    sun.rotation_euler = (math.radians(52), 0, math.radians(-38))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    # Frame every piece tightly from a three-quarter view, whatever the sheet holds.
    cam.data.lens = 55
    sc.render.resolution_x, sc.render.resolution_y = 1800, 1100
    view = Vector((0.30, -1.0, 0.52 if len(objects) > 4 else 0.34)).normalized()
    cam.rotation_euler = (-view).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    corners = []
    for ob in objects:
        for c in ob.bound_box:
            corners += list(ob.matrix_world @ Vector(c))
    cam.location, _ = cam.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), corners)
    cam.location += view * (cam.location - Vector((widest / 2, depth / 2, 0.5))).length * 0.04
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = samples, True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == kind]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == kind
                sc.cycles.device = "GPU"
                break
        except Exception:
            continue
    sc.view_settings.view_transform = "AgX"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--modules", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--sheet", default="")
    ap.add_argument("--textures", default="")
    ap.add_argument("--samples", type=int, default=48)
    a = ap.parse_args(argv)
    pwkit.reset()
    for name in a.modules.split(","):
        importlib.import_module(name)
    wanted = [p for p in a.only.split(",") if p] or list(pwkit.PIECES)
    rows = []
    for path in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):  # the base list, then each family's own
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)["surfaces"]
    known = {r["id"] for r in rows}
    report, objects, bad = [], [], []
    for pid in wanted:
        ob, info = pwkit.build(pid)
        missing = [s for s in info["slots"] if s not in known]
        if missing:
            bad.append(f"{pid}: slots not in surfaces.json: {missing}")
        pwkit.export_fbx(ob, a.out)
        report.append(info); objects.append(ob)
        print(f"PIECE {pid} tris={info['tris']} size_cm={[round(h - l, 1) for l, h in zip(info['min_cm'], info['max_cm'])]} slots={info['slots']}", flush=True)
    listing = os.path.join(a.out, "_".join(a.modules.split(",")) + ".json")
    if a.only and os.path.exists(listing):  # a partial build updates its own rows and keeps the others
        with open(listing, encoding="utf-8") as f:
            earlier = [r for r in json.load(f) if r["id"] in pwkit.PIECES and r["id"] not in wanted]
        report = earlier + report
    with open(listing, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1)
    if a.sheet:
        paint_preview_materials(a.textures, rows)
        contact_sheet(objects, a.sheet, a.samples)
        print("SHEET", a.sheet, flush=True)
    for line in bad:
        print("PROBLEM", line, flush=True)
    sys.exit(1 if bad else 0)


main()
