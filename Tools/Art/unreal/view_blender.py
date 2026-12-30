"""The tram, the house or the gate tower in Blender, with the materials worked out as Unreal works them out, for a fair comparison.

  blender -b -t 2 --factory-startup --python view_blender.py -- <house|gate|tram> <out folder>

It runs ../blender/make_view_files.py and repaints what build_kit.paint_preview_materials painted. That preview differs from the material
in Unreal in three ways: it multiplies by 1.15 x tint without dividing by the texture's own mean (so a dark texture darkens the
colour twice), it leaves out clear coat and LowWear, and it lets the untinted paint round a chip show. It also knows nothing of "slots".
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import pw_plan as plan  # noqa: E402

FAMILY = {"tram": "transit", "house": "facade", "gate": "gatetower"}[sys.argv[sys.argv.index("--") + 1]]


def repaint(mat, row, tex):
    """Rewires one tinted surface: the same sums as COLOUR in pw_shaders.py."""
    wanted = plan.surface_plan(row, tex)[0]
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if "ClearCoat" in wanted["scalars"]:
        bsdf.inputs["Coat Weight"].default_value = wanted["scalars"]["ClearCoat"]
        bsdf.inputs["Coat Roughness"].default_value = wanted["scalars"]["ClearCoatRoughness"]
    if not wanted["scalars"].get("TintAmount"):
        return
    paint = next(n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image.name.split(".")[0].endswith("_BC"))

    def sum_of(kind, *values):
        n = nt.nodes.new("ShaderNodeVectorMath")
        n.operation = kind
        for pin, value in zip(n.inputs, values):
            if isinstance(value, bpy.types.NodeSocket):
                nt.links.new(value, pin)
            else:
                pin.default_value = value
        return n.outputs["Vector"]
    colour, share = paint.outputs["Color"], 1.0 if wanted["scalars"].get("TintWhole") else paint.outputs["Alpha"]
    if wanted["scalars"].get("TintWhole"):  # only light and dark of the picture count
        grey = nt.nodes.new("ShaderNodeVectorMath")
        grey.operation = "DOT_PRODUCT"
        nt.links.new(colour, grey.inputs[0])
        grey.inputs[1].default_value = (0.2126, 0.7152, 0.0722)
        colour = grey.outputs["Value"]
    share = sum_of("ADD", (share,) * 3 if isinstance(share, float) else share, (0, 0, 0))
    own = sum_of("MULTIPLY", wanted["vectors"].get("Own", [0, 0, 0]), sum_of("SUBTRACT", (1, 1, 1), share))
    part = sum_of("MINIMUM", sum_of("MAXIMUM", sum_of("SUBTRACT", colour, own), (0, 0, 0)), sum_of("MULTIPLY", share, (1.2, 1.2, 1.2)))
    tint = [a * b for a, b in zip(wanted["vectors"]["Tint"], wanted["vectors"]["TintNorm"])]
    final = sum_of("ADD", sum_of("MULTIPLY", part, tint), sum_of("SUBTRACT", colour, part))
    if "LowWear" in wanted["scalars"]:
        final = low_wear(nt, bsdf, final, wanted["scalars"], tex, sum_of)
    nt.links.new(final, bsdf.inputs["Base Color"])


def low_wear(nt, bsdf, colour, scalars, tex, sum_of):
    """LOW_WEAR of pw_shaders.py: rust that climbs from the bottom edge of a sheet. Returns the colour with it and roughens the surface."""
    def calc(kind, *values, clamp=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = kind, clamp
        for pin, value in zip(n.inputs, values):
            if isinstance(value, bpy.types.NodeSocket):
                nt.links.new(value, pin)
            else:
                pin.default_value = value
        return n.outputs[0]

    def smoothstep(low, high, x):
        t = calc("DIVIDE", calc("SUBTRACT", x, low), calc("SUBTRACT", high, low), clamp=True)
        return calc("MULTIPLY", calc("MULTIPLY", t, t), calc("SUBTRACT", 3.0, calc("MULTIPLY", 2.0, t)))

    def z_of(node, output):
        split = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(nt.nodes.new(node).outputs[output], split.inputs[0])
        return split.outputs[2]
    noise = []
    for metres in (1.9, 0.37):  # the height channel of the noise set, as pw_materials reads it
        image = nt.nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(os.path.join(tex, "T_weather_noise_ORMH.png"), check_existing=True)
        image.image.colorspace_settings.name, image.image.alpha_mode = "Non-Color", "CHANNEL_PACKED"
        nt.links.new(sum_of("MULTIPLY", nt.nodes.new("ShaderNodeUVMap").outputs[0], (1 / metres,) * 3), image.inputs["Vector"])
        noise.append(image.outputs["Alpha"])
    height = calc("MULTIPLY", calc("SUBTRACT", z_of("ShaderNodeNewGeometry", "Position"), z_of("ShaderNodeObjectInfo", "Location")), 100.0)
    low = calc("SUBTRACT", 1.0, calc("DIVIDE", calc("SUBTRACT", height, scalars["LowWearBase"]), max(scalars["LowWearSpan"], 1.0)), clamp=True)
    gate = calc("SUBTRACT", 1.02, calc("MULTIPLY", 0.5 * scalars["LowWear"], calc("POWER", low, 1.5)))
    both = calc("ADD", calc("MULTIPLY", noise[0], 0.55 * 1.9), calc("ADD", calc("MULTIPLY", noise[1], 0.45 * 1.9), 0.5 - 0.5 * 1.9))
    here = calc("GREATER_THAN", low, 0.0)
    eaten = calc("MULTIPLY", smoothstep(gate, calc("ADD", gate, 0.05), both), here)
    stain = calc("MULTIPLY", calc("MULTIPLY", smoothstep(calc("SUBTRACT", gate, 0.16), gate, both), here), calc("SUBTRACT", 1.0, eaten))

    def blend(a, b, share):
        return sum_of("ADD", sum_of("MULTIPLY", a, sum_of("SUBTRACT", (1, 1, 1), share)), sum_of("MULTIPLY", b, share))
    colour = blend(colour, sum_of("MULTIPLY", colour, (0.55, 0.42, 0.34)), calc("MULTIPLY", stain, 0.8))
    old = bsdf.inputs["Roughness"]
    base = old.links[0].from_socket if old.links else old.default_value
    nt.links.new(calc("ADD", calc("MULTIPLY", base, calc("SUBTRACT", 1.0, eaten)), calc("MULTIPLY", 0.88, eaten)), old)
    return blend(colour, blend((0.022, 0.013, 0.009), (0.155, 0.060, 0.022), noise[1]), eaten)


def paint_as_unreal(original, swap):
    def paint(tex, surfaces):
        table = plan.surface_rows(plan.ART)
        original(tex, [dict(table[swap.get(r["id"], r["id"])], id=r["id"]) for r in surfaces if r["id"] in table])
        for mat in bpy.data.materials:
            row = table.get(swap.get(mat.name, mat.name))
            if row and row.get("kind", "surface") == "surface":
                repaint(mat, row, tex)
    return paint


path = os.path.join(HERE, "..", "blender", "make_view_files.py")
with open(path, encoding="utf-8") as handle:
    text = handle.read().replace('ns["paint_preview_materials"](TEX, surfaces)', 'REPAINT(ns["paint_preview_materials"])(TEX, surfaces)')
exec(compile(text, path, "exec"), {"__file__": os.path.abspath(path), "__name__": "make_view_files", "json": json,
                                   "REPAINT": lambda original: paint_as_unreal(original, plan.slot_rules()[0].get(FAMILY, {}))})
