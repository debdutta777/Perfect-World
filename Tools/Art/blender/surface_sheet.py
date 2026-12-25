"""Renders surfaces as wall-sized panels side by side, lit by a low sun, to choose between them by eye.

  blender -b --factory-startup --python surface_sheet.py -- --textures <dir> --out sheet.png
          --cards "limewash_aged:3:204,160,92;scan_yellow_plaster:3:204,160,92;id=plinth" [--size 3] [--samples 32] [--columns 4]

A card is set:tile_m[:r,g,b] or id=<surface id from surfaces.json>. Panels stand upright, --size metres square, with
real tiling.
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


def linear(rgb):
    return [((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 3294 for c in rgb]


def surface_material(name, textures, base, tile_m, tint):
    """The same maths as M_PW_Surface: the paint part of the texture is divided by its own mean, then multiplied by the tint."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    uv, scale = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    scale.inputs["Scale"].default_value = (1 / tile_m,) * 3
    nt.links.new(uv.outputs["UV"], scale.inputs["Vector"])
    tex = {}
    for suffix in ("BC", "N", "ORMH"):
        t = tex[suffix] = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(textures, f"T_{base}_{suffix}.png"), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if suffix == "BC" else "Non-Color"
        t.image.alpha_mode = "CHANNEL_PACKED"
        nt.links.new(scale.outputs[0], t.inputs[0])
    colour = tex["BC"].outputs["Color"]
    if tint:
        with open(os.path.join(textures, f"T_{base}.json"), encoding="utf-8") as f:
            mean = json.load(f)["mean_linear"]
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type, mix.clamp_result = "RGBA", "MULTIPLY", False
        by = [s for s in mix.inputs if s.name == "B" and s.type == "RGBA"][0]
        by.default_value = (*[t / max(c, 0.02) for t, c in zip(linear(tint), mean)], 1)
        nt.links.new(colour, [s for s in mix.inputs if s.name == "A" and s.type == "RGBA"][0])
        nt.links.new(tex["BC"].outputs["Alpha"], mix.inputs[0])
        colour = [s for s in mix.outputs if s.type == "RGBA"][0]
    nt.links.new(colour, bsdf.inputs["Base Color"])
    split = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex["ORMH"].outputs["Color"], split.inputs[0])
    nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
    nt.links.new(split.outputs[2], bsdf.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.convention = "DIRECTX"
    nt.links.new(tex["N"].outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    return m


def use_gpu(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
        except Exception:
            continue
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            return


def light_and_render(out, samples):
    """A low warm sun from the upper left and a blue sky. The camera must already be set."""
    sc = bpy.context.scene
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 4.2, math.radians(1.0), (1.0, 0.94, 0.85)
    sun.rotation_euler = Vector((0.75, 0.55, -0.62)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(sun)
    w = bpy.data.worlds.new("w")
    sc.world, w.use_nodes = w, True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.72, 0.90, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = samples, True
    sc.render.use_simplify, sc.cycles.texture_limit_render = True, "2048"  # seven people share the card
    use_gpu(sc)
    sc.view_settings.view_transform = "AgX"
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("SHEET", out, flush=True)


def label(text, size, location):
    curve = bpy.data.curves.new("label", "FONT")
    curve.body, curve.size = text, size
    ink = bpy.data.materials.get("ink") or bpy.data.materials.new("ink")
    ink.use_nodes = True
    ink.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
    ink.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.0
    curve.materials.append(ink)
    ob = bpy.data.objects.new("label", curve)
    ob.location, ob.rotation_euler = location, (math.radians(90), 0, 0)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--textures", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--size", type=float, default=3.0)
    ap.add_argument("--columns", type=int, default=4)
    ap.add_argument("--samples", type=int, default=32)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    rows = {}
    for path in glob.glob(os.path.join(HERE, "..", "surfaces*.json")):
        with open(path, encoding="utf-8") as f:
            rows.update({r["id"]: r for r in json.load(f)["surfaces"]})
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    cards = [c for c in a.cards.split(";") if c]
    pitch, high = a.size * 1.06, a.size * 1.14
    for i, card in enumerate(cards):
        if card.startswith("id="):
            r = rows[card[3:]]
            base, tile, tint, name = r["set"], r["tile_m"], r.get("tint"), card[3:]
        else:
            part = card.split(":")
            base, tile = part[0], float(part[1])
            tint = [int(x) for x in part[2].split(",")] if len(part) > 2 else None
            name = f"{base} {tile:g} m"
        x, z = (i % a.columns) * pitch, -(i // a.columns) * high
        bpy.ops.mesh.primitive_plane_add(size=a.size, location=(x, 0, z), rotation=(math.radians(90), 0, 0))
        ob = bpy.context.object
        for loop in ob.data.uv_layers[0].data:
            loop.uv = (loop.uv[0] * a.size, loop.uv[1] * a.size)
        ob.data.materials.append(surface_material(f"card{i}", a.textures, base, tile, tint))
        label(name, a.size * 0.055, (x - a.size / 2, 0, z - a.size * 0.555))
    across, down = min(len(cards), a.columns), math.ceil(len(cards) / a.columns)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    wide, tall = across * pitch, down * high
    cam.location = ((across - 1) * pitch / 2, -20, -(down - 1) * high / 2 - a.size * 0.04)
    cam.rotation_euler = (math.radians(90), 0, 0)
    cam.data.type, cam.data.sensor_fit, cam.data.ortho_scale = "ORTHO", "HORIZONTAL", wide
    sc.render.resolution_x, sc.render.resolution_y = 2200, int(2200 * tall / wide)
    light_and_render(a.out, a.samples)


if __name__ == "__main__":
    main()
