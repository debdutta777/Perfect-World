"""Materials near to what Unreal computes: tint is the finished mean colour; leaves are cut out by alpha."""
import json, os, bpy
TEX = "D:/PWWork/artlab/tex"
lin1 = lambda c: ((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 3294


def paint(mat, row, glow=1.0, wet=0.0):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out, b = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    if row is None:
        b.inputs["Base Color"].default_value = (1, 0, 1, 1); return
    kind = row.get("kind", "surface")
    lin = [lin1(c) for c in (row.get("tint") or [255, 255, 255])]
    b.inputs["Coat Weight"].default_value = row.get("clear_coat", 0) or 0
    b.inputs["Coat Roughness"].default_value = row.get("clear_coat_roughness", 0.2) or 0.2
    if kind == "glass":
        b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = 0.03
        b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.12 if row.get("see_through") else 1.3
        return
    if kind == "emissive":
        b.inputs["Base Color"].default_value = (*lin, 1)
        b.inputs["Emission Color"].default_value = (*lin, 1); b.inputs["Emission Strength"].default_value = row.get("strength", 4) * glow; return
    if kind == "plain" or not row.get("set") or not os.path.exists(f"{TEX}/T_{row['set']}_BC.png"):
        b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = row.get("roughness", 0.6); b.inputs["Metallic"].default_value = row.get("metallic", 0.0); return
    base = f"{TEX}/T_{row['set']}_"
    uv, sc = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    sc.inputs["Scale"].default_value = (1 / (row.get("tile_m") or 1),) * 3; nt.links.new(uv.outputs["UV"], sc.inputs[0])

    def tex(s, data):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(base + s + ".png", check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; t.image.alpha_mode = "CHANNEL_PACKED"; nt.links.new(sc.outputs[0], t.inputs[0]); return t
    bc, orm, n = tex("BC", False), tex("ORMH", True), tex("N", True)
    colour = bc.outputs["Color"]
    if row.get("tint"):
        mean = json.load(open(base[:-1] + ".json"))["mean_linear"] if os.path.exists(base[:-1] + ".json") else [0.5] * 3
        m = nt.nodes.new("ShaderNodeMix"); m.data_type, m.blend_type, m.clamp_result = "RGBA", "MULTIPLY", False
        m.inputs["B"].default_value = (*[a / max(q, 0.01) for a, q in zip(lin, mean)], 1)
        nt.links.new(colour, m.inputs["A"]); m.inputs["Factor"].default_value = row.get("scalars", {}).get("TintAmount", 1.0)
        if kind != "prop": nt.links.new(bc.outputs["Alpha"], m.inputs["Factor"])
        colour = m.outputs["Result"]
    nt.links.new(colour, b.inputs["Base Color"])
    s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(orm.outputs["Color"], s.inputs[0])
    if wet and mat.name in WET:
        r = nt.nodes.new("ShaderNodeMath"); r.operation = "MULTIPLY"; r.inputs[1].default_value = 1 - wet
        nt.links.new(s.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"])
    else:
        nt.links.new(s.outputs[1], b.inputs["Roughness"])
    if kind != "prop": nt.links.new(s.outputs[2], b.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = row.get("scalars", {}).get("NormalStrength", 1.0)
    f = nt.nodes.new("ShaderNodeSeparateColor"); g = nt.nodes.new("ShaderNodeCombineColor"); i = nt.nodes.new("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1
    nt.links.new(n.outputs[0], f.inputs[0]); nt.links.new(f.outputs[1], i.inputs[1]); nt.links.new(f.outputs[0], g.inputs[0]); nt.links.new(i.outputs[0], g.inputs[1]); nt.links.new(f.outputs[2], g.inputs[2])
    nt.links.new(g.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if kind == "prop":
        nt.links.new(bc.outputs["Alpha"], b.inputs["Alpha"]) if row.get("masked") or row.get("foliage") else None
        if row.get("foliage"):
            t, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); m2 = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(colour, t.inputs[0]); mx.inputs[0].default_value = 0.3
            b.inputs["Alpha"].default_value = 1
            for l in list(nt.links):
                if l.to_socket == b.inputs["Alpha"]: nt.links.remove(l)
            nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2])
            c = nt.nodes.new("ShaderNodeMath"); c.operation = "GREATER_THAN"; c.inputs[1].default_value = 0.4; nt.links.new(bc.outputs["Alpha"], c.inputs[0])
            nt.links.new(c.outputs[0], m2.inputs[0]); nt.links.new(tr.outputs[0], m2.inputs[1]); nt.links.new(mx.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], out.inputs[0])


WET = {"renew_asphalt", "renew_sandstone_flag", "renew_sett_mesh", "renew_granite", "renew_sandstone_grey"}


def fix(rows, **k):
    table = {r["id"]: r for r in rows}
    for mat in bpy.data.materials:
        if mat.name.split('.')[0] in table or mat.name.startswith(("renew_", "northfacade_")): paint(mat, table.get(mat.name.split('.')[0]), **k)
