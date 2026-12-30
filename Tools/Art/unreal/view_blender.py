"""The tram, the house or the gate tower in Blender, with the materials worked out as Unreal works them out, for a fair comparison.

  blender -b -t 2 --factory-startup --python view_blender.py -- <house|gate|tram> <out folder>

It runs ../blender/make_view_files.py and repaints what build_kit.paint_preview_materials painted. That preview differs from the material
in Unreal in three ways: it multiplies by 1.15 x tint without dividing by the texture's own mean (so a dark texture darkens the
colour twice), it leaves out clear coat, and it lets the untinted paint round a chip show. It also knows nothing of "slots".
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
    colour, share = paint.outputs["Color"], paint.outputs["Alpha"]
    own = sum_of("MULTIPLY", wanted["vectors"].get("Own", [0, 0, 0]), sum_of("SUBTRACT", (1, 1, 1), share))
    part = sum_of("MINIMUM", sum_of("MAXIMUM", sum_of("SUBTRACT", colour, own), (0, 0, 0)), sum_of("MULTIPLY", share, (1.2, 1.2, 1.2)))
    tint = [a * b for a, b in zip(wanted["vectors"]["Tint"], wanted["vectors"]["TintNorm"])]
    nt.links.new(sum_of("ADD", sum_of("MULTIPLY", part, tint), sum_of("SUBTRACT", colour, part)), bsdf.inputs["Base Color"])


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
