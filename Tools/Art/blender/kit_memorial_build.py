"""Builds the marble memorial: modules, shared pieces, one far version, collision boxes, where everything stands, and test pictures.

  D:\\TOOLS\\blender\\blender.exe -b --factory-startup -t 2 --python kit_memorial_build.py -- [--only front,tower] [--views target,steps | none]
          [--samples 40] [--scale 60] [--no-export] [--out D:\\PWWork\\artlab\\fbx\\memorial] [--sheets D:\\PWWork\\artlab\\sheets]

Writes SM_memorial_<module>_<section>.fbx, SM_memorialpart_<piece>.fbx, SM_memorial_far.fbx, SM_memorial_collision.fbx and
../landmarks/memorial.json (game axes: X east, Y south, centimetres, yaw as Unreal turns; relative to pivot_game_cm).
Magenta in a picture: a face seen from behind, or a slot without a row. Exit code 1 on a fault. Pieces of other families are only named."""
import argparse
import glob
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import pwkit  # noqa: E402
import kit_landmark_lib as lib  # noqa: E402
import kit_memorial_lib as ml  # noqa: E402
import kit_memorial_front as front  # noqa: E402
import kit_memorial_dome as dome  # noqa: E402
import kit_memorial_garden as garden  # noqa: E402

TX, TY = ml.TOWER_X, ml.TOWER_Y
CX, CY = 12.1, 23.6
MODULES = {                                                     # name: (builder, places [(x, y, z, yaw)], part of the far version)
    "terrace": (dome.build_terrace, [(0, 0, 0, 0)], True),
    "front": (front.build_front, [(0, 0, 0, 0), (0, 0, 0, 180)], True),
    "side": (front.build_side, [(0, 0, 0, 90), (0, 0, 0, 270)], True),
    "tower": (front.build_tower, [(-TX, -TY, 0, 0), (TX, -TY, 0, 0), (TX, TY, 0, 180), (-TX, TY, 0, 180)], True),
    "cupola": (front.build_cupola, [(-CX, -CY, 0, 0), (CX, -CY, 0, 0), (CX, CY, 0, 0), (-CX, CY, 0, 0)], True),
    "dome": (dome.build_dome, [(0, 0, 0, 0)], True),
    "victory": (dome.build_victory, [(0, 0, dome.TOP, 0)], True),
    "forecourt": (garden.build_forecourt, [(0, 0, 0, 0)], False),
    "pool": (garden.build_pool, [(0, 0, 0, 0)], False),
    "ponds": (garden.build_ponds, [(0, 0, 0, 0)], False),
    "lawn": (garden.build_lawn, [(0, 0, 0, 0)], False),
}
VIEWS = {
    "target": dict(cam=(0, -204.5, 4.3), look=(0, 0, 4.3), lens=26.8, shift=.046),
    "target_near": dict(cam=(0, -204.5, 4.3), look=(0, 0, 4.3), lens=62, shift=.19),
    "steps": dict(cam=(9.5, -50.0, 1.7), look=(-2.5, -34, 9.5), lens=22),
    "porch": dict(cam=(3.0, -40.2, 3.45), look=(-7.0, -34.4, 6.4), lens=24),
    "touch": dict(cam=(15.9, -37.0, 3.45), look=(10.5, -34.6, 4.0), lens=30),
    "walk": dict(cam=(-22.6, -196.0, 1.7), look=(-17.5, -120, 5.4), lens=26),
    "side": dict(cam=(92, -16, 1.7), look=(40, 2.0, 19.0), lens=26),
    "tower": dict(cam=(-66, -62, 1.7), look=(-46, -28, 18.5), lens=26, tall=True),
    "crown": dict(cam=(-28, -88, 33), look=(0, 0, 38.0), lens=52),
    "figure": dict(cam=(-9, -20, 57.0), look=(0, 0, 58.2), lens=70, tall=True),
    "air": dict(cam=(-95, -185, 95), look=(0, -40, 5), lens=32),
    "night": dict(cam=(0, -204.5, 4.3), look=(0, 0, 4.3), lens=26.8, shift=.046, night=True),
    "far_target": dict(cam=(0, -204.5, 4.3), look=(0, 0, 4.3), lens=26.8, shift=.046),
}


# ------------------------------------------------------------------ materials
def rows():
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(path, encoding="utf-8") as f:
            for r in json.load(f)["surfaces"]:
                out[r["id"]] = r
    return out


def lin(c):
    return [((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 3294 for v in c]


def paint(textures, table, night):
    """The texture sets and tints Unreal will use, with its slow change of tone; two-sided leaves; water with small ripples."""
    for mat in bpy.data.materials:
        if mat.name.startswith("scene_"):
            continue
        row, nt = table.get(mat.name), mat.node_tree
        nt.nodes.clear()
        new, link = nt.nodes.new, nt.links.new
        out = new("ShaderNodeOutputMaterial")
        if row is None:
            e = new("ShaderNodeEmission")
            e.inputs[0].default_value = (1, 0, 1, 1)
            link(e.outputs[0], out.inputs[0])
            continue
        kind, tint = row.get("kind", "surface"), (*lin(row.get("tint", [255, 255, 255])), 1)
        if kind == "glass":
            glossy, clear, mix, fres = new("ShaderNodeBsdfGlossy"), new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader"), new("ShaderNodeFresnel")
            glossy.inputs["Roughness"].default_value = .04
            clear.inputs[0].default_value = tint
            link(fres.outputs[0], mix.inputs[0]); link(clear.outputs[0], mix.inputs[1]); link(glossy.outputs[0], mix.inputs[2]); link(mix.outputs[0], out.inputs[0])
            continue
        b = new("ShaderNodeBsdfPrincipled")
        b.inputs["Base Color"].default_value = tint
        b.inputs["Roughness"].default_value = row.get("roughness", .8)
        b.inputs["Metallic"].default_value = row.get("metallic", 0)
        b.inputs["Coat Weight"].default_value = row.get("clear_coat", 0)
        b.inputs["Coat Roughness"].default_value = row.get("clear_coat_roughness", .2)
        shader = b.outputs[0]
        if mat.name == ml.WATER:
            b.inputs["IOR"].default_value = 1.33
            geo, h = new("ShaderNodeNewGeometry"), None
            for size, amount, stretch in ((1.1, .55, 2.2), (4.5, .30, 1.4)):
                m, n = new("ShaderNodeMapping"), new("ShaderNodeTexNoise")
                m.inputs["Scale"].default_value = (size / stretch, size, 1)
                n.inputs["Detail"].default_value = 3
                link(geo.outputs["Position"], m.inputs[0]); link(m.outputs[0], n.inputs[0])
                k = new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = amount
                link(n.outputs[0], k.inputs[0])
                if h:
                    link(h, k.inputs[2])
                else:
                    k.inputs[2].default_value = 0
                h = k.outputs[0]
            bump = new("ShaderNodeBump")
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 1.0, .012
            link(h, bump.inputs["Height"]); link(bump.outputs[0], b.inputs["Normal"])
            link(shader, out.inputs[0])
            continue
        if kind == "emissive":
            b.inputs["Base Color"].default_value = (.03, .025, .02, 1) if "room" in mat.name else (.75, .72, .66, 1)
            b.inputs["Emission Color"].default_value = tint
            b.inputs["Emission Strength"].default_value = row.get("strength", 4) * (1.0 if night else .01)
        base = os.path.join(textures, f"T_{row.get('set')}_")
        if kind in ("surface", "prop") and os.path.exists(base + "BC.png"):
            uv, scale = new("ShaderNodeTexCoord"), new("ShaderNodeMapping")
            scale.inputs["Scale"].default_value = (1 / row["tile_m"],) * 3
            link(uv.outputs["UV"], scale.inputs["Vector"])

            def tex(suffix, data):
                t = new("ShaderNodeTexImage")
                t.image = bpy.data.images.load(base + suffix + ".png", check_existing=True)
                t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
                link(scale.outputs[0], t.inputs[0])
                return t
            bc, orm, nrm = tex("BC", False), tex("ORMH", True), tex("N", True)
            colour = bc.outputs["Color"]
            if kind == "surface":
                bc.image.alpha_mode = "CHANNEL_PACKED"
                m = new("ShaderNodeMix"); m.data_type, m.blend_type = "RGBA", "MULTIPLY"
                m.inputs["B"].default_value = (*[min(1.0, c * 1.2) for c in tint[:3]], 1)
                link(colour, m.inputs["A"]); link(bc.outputs["Alpha"], m.inputs["Factor"])
                pos, slow, ramp, m2 = new("ShaderNodeNewGeometry"), new("ShaderNodeTexNoise"), new("ShaderNodeMapRange"), new("ShaderNodeMix")
                slow.inputs["Scale"].default_value, slow.inputs["Detail"].default_value = (.35 if "lawn" in mat.name else .16), 5
                v = row.get("scalars", {}).get("MacroVariation", .05) * 1.6
                ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = .3, .7
                ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = 1 - v, 1 + v * .6
                m2.data_type, m2.blend_type = "RGBA", "MULTIPLY"
                m2.inputs["Factor"].default_value = 1
                link(pos.outputs["Position"], slow.inputs[0]); link(slow.outputs[0], ramp.inputs[0])
                link(m.outputs["Result"], m2.inputs["A"]); link(ramp.outputs[0], m2.inputs["B"])
                colour = m2.outputs["Result"]
            link(colour, b.inputs["Base Color"])
            split = new("ShaderNodeSeparateColor")
            link(orm.outputs["Color"], split.inputs[0]); link(split.outputs[1], b.inputs["Roughness"])
            nm = new("ShaderNodeNormalMap")
            if hasattr(nm, "convention"):
                nm.convention = "DIRECTX"
            link(nrm.outputs["Color"], nm.inputs["Color"]); link(nm.outputs[0], b.inputs["Normal"])
            if row.get("masked"):
                thin, add, clear, cut = new("ShaderNodeBsdfTranslucent"), new("ShaderNodeMixShader"), new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader")
                add.inputs[0].default_value = .32
                link(colour, thin.inputs[0]); link(b.outputs[0], add.inputs[1]); link(thin.outputs[0], add.inputs[2])
                step = new("ShaderNodeMath"); step.operation = "GREATER_THAN"; step.inputs[1].default_value = .4
                link(bc.outputs["Alpha"], step.inputs[0]); link(step.outputs[0], cut.inputs[0]); link(clear.outputs[0], cut.inputs[1]); link(add.outputs[0], cut.inputs[2])
                shader = cut.outputs[0]
        if row.get("two_sided"):
            link(shader, out.inputs[0])
            continue
        geo, mix, bad, path, both = new("ShaderNodeNewGeometry"), new("ShaderNodeMixShader"), new("ShaderNodeEmission"), new("ShaderNodeLightPath"), new("ShaderNodeMath")
        bad.inputs[0].default_value = (1, 0, 1, 1)
        both.operation = "MULTIPLY"
        link(geo.outputs["Backfacing"], both.inputs[0]); link(path.outputs["Is Camera Ray"], both.inputs[1])
        link(both.outputs[0], mix.inputs[0]); link(shader, mix.inputs[1]); link(bad.outputs[0], mix.inputs[2]); link(mix.outputs[0], out.inputs[0])


def scene_mat(name, colour, rough=.8):
    m = bpy.data.materials.get("scene_" + name) or bpy.data.materials.new("scene_" + name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(colour), 1)
    b.inputs["Roughness"].default_value = rough
    return m


# ------------------------------------------------------------------ pictures only: people, distant trees, sky
CLOTHES = ((214, 208, 196), (172, 60, 48), (46, 66, 104), (206, 150, 52), (120, 60, 96), (88, 110, 82), (226, 222, 214), (70, 66, 70))


def visitor(rng, x, y, z, yaw):
    top, low, tall = rng.choice(CLOTHES), rng.choice(CLOTHES), rng.uniform(.93, 1.05)
    b = lib.Mesh()
    sari = rng.random() < .4
    with b.at(x, y, z, yaw, tall):
        if sari:
            b.lathe([(.20, .02), (.22, .1), (.17, .6), (.18, .88), (.13, 1.08), (.17, 1.28), (.12, 1.42)], "scene_low", 16, wave=lambda a, h: 1 + .05 * math.sin(9 * a))
        else:
            for s in (-1, 1):
                b.tube([(s * .085, -.10 * s, .03), (s * .085, -.05 * s, .45), (s * .08, 0, .88)], [.055, .07, .09], "scene_low", 10)
            with b.at(scale=(1, .62, 1)):
                b.lathe([(.17, .80), (.18, .95), (.16, 1.1), (.21, 1.32), (.17, 1.43), (.06, 1.48)], "scene_top", 16)
        for s in (-1, 1):
            b.tube([(s * .19, 0, 1.38), (s * .24, .04 * s, 1.12), (s * .22, -.08 * s, .88)], [.05, .042, .034], "scene_top" if not sari else "scene_skin", 8)
        b.lathe([(.045, 1.40), (.05, 1.50), (.078, 1.56), (.085, 1.64), (.06, 1.73), (.001, 1.755)], "scene_skin", 14)
        with b.at(0, .02, 0):
            b.lathe([(.075, 1.60), (.094, 1.66), (.07, 1.755), (.001, 1.78)], "scene_hair", 14)
    ob = b.object("visitor")
    for i, m in enumerate(ob.data.materials):
        ob.data.materials[i] = dict(scene_low=scene_mat(f"c{low}", low), scene_top=scene_mat(f"c{top}", top), scene_skin=scene_mat("skin", (128, 88, 64), .55), scene_hair=scene_mat("hair", (24, 20, 18), .5))[m.name]


def crowd():
    rng = random.Random(4)
    spots = [(-20.0, -150, 0), (-20.9, -150.5, 0), (-22.6, -149, 0), (-23.3, -149.4, 0), (19.8, -168, 0), (20.7, -168.4, 0), (22.0, -120, 0), (21.2, -121, 0), (-21.5, -108, 0), (-20.6, -107, 0), (21.8, -140, 0)]
    spots += [(rng.uniform(-11, 11), rng.uniform(-37.9, -37.2), 1.8) for _ in range(7)] + [(rng.uniform(-3, 3), rng.uniform(-35.5, -33), 1.8) for _ in range(6)]
    spots += [(rng.uniform(-30, 30), rng.uniform(-48, -43.8), 0) for _ in range(14)] + [(rng.uniform(-24, 24), -119.8 + rng.uniform(-1, 1), 0) for _ in range(3)]
    for x, y, z in spots:
        visitor(rng, x, y, z + .03, rng.uniform(0, 360))


def mapped_trees(place):
    """The trees the map knows, round the garden: three levels of detail by distance from the picture's viewpoint."""
    path = "D:/PWWork/artlab/memorial/map.json"
    if not os.path.exists(path):
        return
    with open(path) as f:
        data = json.load(f)
    a, rng = math.radians(ml.TURN), random.Random(9)
    c, s = math.cos(a), math.sin(a)
    spots = []
    for o in data["items"]:
        if o["k"] == "tree":
            ex, ny = o["rings"][0][0]
            spots.append((ex * c + ny * s - 4.09, -ex * s + ny * c - 7.34, o["h"]))
    for i in range(150):                                        # the wood beyond the edge of the map cut
        t = rng.uniform(0, 2 * math.pi)
        spots.append((260 * math.cos(t) * rng.uniform(1.0, 1.35), 270 * math.sin(t) * rng.uniform(1.0, 1.3), rng.uniform(12, 20)))
    for x, y, h in spots:
        if abs(x) < 58 and -122 < y < 60 or abs(x) < 70 and -222 < y < -118:
            continue
        near = math.dist((x, y), (0, -120)) < 95
        kind, tall = ("rain_tree", 12.5) if h > 14 else rng.choice((("neem", 10.0), ("radhachura", 9.6), ("rain_tree", 12.5))) if h > 9 else ("neem", 10.0)
        place(f"kit.renewtrees.{kind}_l{0 if near else 1}", x, y, rng.uniform(0, 360), max(.6, h / tall) * rng.uniform(.92, 1.08))


def sky(sc, night, sun_at):
    world = bpy.data.worlds.get("w") or bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    new, link = nt.nodes.new, nt.links.new
    out, bg = new("ShaderNodeOutputWorld"), new("ShaderNodeBackground")
    link(bg.outputs[0], out.inputs[0])
    for ob in [o for o in sc.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(ob)
    if night:
        bg.inputs[0].default_value, bg.inputs[1].default_value = (.10, .16, .34, 1), .10
        return
    # clear air: pale at the horizon, deep above, with a few thin clouds drawn out by the wind
    geo, sep, ramp = new("ShaderNodeTexCoord"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeValToRGB")
    link(geo.outputs["Generated"], sep.inputs[0]); link(sep.outputs[2], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (.60, .74, .88, 1)
    e[1].position, e[1].color = .75, (.055, .17, .50, 1)
    for p, c in ((.10, (.40, .60, .87, 1)), (.30, (.17, .37, .75, 1))):
        k = e.new(p); k.color = c
    div, comb, n1, r1, mix = new("ShaderNodeVectorMath"), new("ShaderNodeCombineXYZ"), new("ShaderNodeTexNoise"), new("ShaderNodeValToRGB"), new("ShaderNodeMix")
    high = new("ShaderNodeMath"); high.operation = "ADD"; high.inputs[1].default_value = .12
    link(sep.outputs[2], high.inputs[0])
    for i in range(3):
        link(high.outputs[0], comb.inputs[i])
    div.operation = "DIVIDE"
    link(geo.outputs["Generated"], div.inputs[0]); link(comb.outputs[0], div.inputs[1])
    mp = new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value, mp.inputs["Location"].default_value = (.34, 1.25, 0), (0, 0, .22), (2.3, .7, 0)
    link(div.outputs[0], mp.inputs[0]); link(mp.outputs[0], n1.inputs[0])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value, n1.inputs["Distortion"].default_value = 1.15, 9, .62, .5
    r1.color_ramp.elements[0].position, r1.color_ramp.elements[1].position = .55, .82
    r1.color_ramp.elements[1].color = (.62, .62, .62, 1)
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (.92, .93, .95, 1)
    link(n1.outputs[0], r1.inputs[0]); link(r1.outputs[0], mix.inputs["Factor"]); link(ramp.outputs[0], mix.inputs["A"]); link(mix.outputs["Result"], bg.inputs[0])
    bg.inputs[1].default_value = 1.0
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 4.0, math.radians(.8), (1, .90, .76)
    az, el = (math.radians(v) for v in sun_at)
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def night_lights(sc, lights):
    for i, (l, m) in enumerate(lights):
        spot = l["kind"] == "graze"
        data = bpy.data.lights.new(f"n{i}", "SPOT" if spot else "POINT")
        data.energy, data.color, data.shadow_soft_size = l["lumens"] * (.05 if spot else .014), (1, .74, .46), .08
        if spot:
            data.spot_size, data.spot_blend = math.radians(min(170, l["cone"] * 2)), .8
        ob = bpy.data.objects.new(f"n{i}", data)
        sc.collection.objects.link(ob)
        ob.location = m @ Vector(l["at"])
        ob.rotation_euler = (m.to_3x3() @ Vector(l["aim"])).to_track_quat("-Z", "Y").to_euler()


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


# ------------------------------------------------------------------ build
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


def collision():
    """Boxes (x, y, z lowest corner, x, y, z highest corner) in the building's axes, and a ramp for each flight so that nobody trips on 12 steps."""
    X, Y = ml.TERRACE
    b = [(-X, -Y, -.5, X, Y, 1.8)]
    for s in (-1, 1):
        lo, hi = sorted((s * 38.6, s * (Y + 3.63)))
        for t in (-1, 1):
            a, c = sorted((t * 12.4, t * 14.1))
            b += [(a, min(s * (Y + 1.9), s * (Y - .6)), 0, c, max(s * (Y + 1.9), s * (Y - .6)), 2.6), (a, min(s * (Y + 4.4), s * (Y + 1.9)), 0, c, max(s * (Y + 4.4), s * (Y + 1.9)), 1.15)]
            a, c = sorted((t * 14.1, t * X))
            b.append((a, min(s * Y, s * (Y - .4)), 1.8, c, max(s * Y, s * (Y - .4)), 2.25))              # kerb
            a, c = sorted((t * 13.5, t * 42.1))
            b.append((a, min(s * 9.6, s * 28.75), 1.8, c, max(s * 9.6, s * 28.75), 18.4))
            a, c = sorted((t * 4.4, t * 13.5))
            b.append((a, min(s * 9.6, s * 34.9), 1.8, c, max(s * 9.6, s * 34.9), 18.4))
            a, c = sorted((t * 4.4, t * 6.9))
            b.append((a, min(s * 34.4, s * 37.0), 1.8, c, max(s * 34.4, s * 37.0), 18.4))
            b.append((t * TX - 4.8, s * TY - 4.8, 1.8, t * TX + 4.8, s * TY + 4.8, 24.3))
        b.append((-4.4, min(s * 9.6, s * 31.2), 1.8, 4.4, max(s * 9.6, s * 31.2), 18.4))
        b.append((-7.0, min(s * 30, s * 36.6), 15.5, 7.0, max(s * 30, s * 36.6), 22.2))
        b.append((s * X - .4 if s > 0 else -X, -Y, 1.8, X if s > 0 else -X + .4, Y, 2.25))
        a, c = sorted((s * 16.0, s * 35.5))
        b.append((a, -9.7, 1.8, c, 9.7, 9.3))
    b.append((-16, -9.6, 1.8, 16, 9.6, 18.4))
    b.append((-13, -13, 17.0, 13, 13, 39.0))
    ramps = [dict(low=[-12.4, s * (Y + 3.63), 0], high=[12.4, s * Y, 1.8]) for s in (-1, 1)]
    return [x for x in b if x], ramps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default="D:/PWWork/artlab/fbx/memorial")
    ap.add_argument("--textures", default="D:/PWWork/artlab/tex")
    ap.add_argument("--sheets", default="D:/PWWork/artlab/sheets")
    ap.add_argument("--views", default="none")
    ap.add_argument("--samples", type=int, default=40)
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--tag", default="")
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    pwkit.reset()
    known, bad = rows(), []
    names = [n for n in a.only.split(",") if n] or list(MODULES)
    views = [] if a.views == "none" else list(VIEWS) if a.views == "all" else a.views.split(",")
    works, objects, used = {}, {}, set()
    for n in names:
        w = lib.Work("memorial_" + n)
        MODULES[n][0](w)
        works[n] = w
        objects[n] = [(s, m.object(f"SM_memorial_{n}_{s}")) for s, m in w.sections.items() if m.f]
        used |= set(w.used())
        print("MODULE", n, {s: tris(o.data) for s, o in objects[n]}, "placed", len(w.items), "lights", len(w.lights), flush=True)
    far = lib.Work("memorial_far", far=True)
    for n in names:
        fn, places, in_far = MODULES[n]
        if in_far:
            for x, y, z, yaw in places:
                with far.at(x, y, z, yaw):
                    fn(far)
    far_ob = far.sections["far"].object("SM_memorial_far", 30) if far.sections["far"].f else None

    foreign = {n for n in used if lib.PARTS[n] is None}
    pieces = {}

    def fetch(pid):
        if pid not in pieces:
            for mod in ("kit_renewstreet", "kit_renewtrees", "kit_trees"):
                if pid not in pwkit.PIECES:
                    kept = dict(pwkit.PIECES)
                    __import__(mod)
                    pwkit.PIECES.update({**sys.modules[mod].__dict__.get("PIECES", {}), **kept})
            pieces[pid], _ = pwkit.build(pid)
        return pieces[pid]
    for n in sorted(used):
        if n in foreign:
            fetch(n)
        else:
            m = lib.Mesh()
            lib.PARTS[n](m)
            pieces[n] = m.object(f"SM_memorialpart_{n}")
    asset = lambda n: pieces[n].name if n in foreign else f"SM_memorialpart_{n}"
    mine = [n for n in used if n not in foreign or n.startswith("kit.memorial.")]
    owned = [o for n in names for _, o in objects[n]] + ([far_ob] if far_ob else []) + [pieces[n] for n in mine]
    for ob in owned:
        bad += [f"{ob.name}: no surface row for {m.name}" for m in ob.data.materials if m.name not in known]

    turn = Matrix.Rotation(math.radians(ml.TURN), 4, "Z")
    spot = lambda p: Matrix.Translation(p[:3]) @ Matrix.Rotation(math.radians(p[3]), 4, "Z")
    placed, lights, own, total = {}, [], 0, 0
    sections = []
    for n in names:
        for s, o in objects[n]:
            t = tris(o.data)
            own += t
            total += t * len(MODULES[n][1])
            sections.append(dict(asset=o.name, module=n, tris=t, slots=[m.name for m in o.data.materials], at=[game(turn @ spot(p)) for p in MODULES[n][1]]))
        for p in MODULES[n][1]:
            for name, m, group in works[n].items:
                try:
                    placed.setdefault(name, dict(group=group, at=[]))["at"].append(game(turn @ spot(p) @ m))
                except ValueError as e:
                    bad.append(f"{n}/{name}: {e}")
            lights += [(l, spot(p)) for l in works[n].lights]
    parts = [dict(asset=asset(n), family="memorial" if n in mine else n.split(".")[1], group=p["group"], tris=tris(pieces[n].data), at=p["at"]) for n, p in sorted(placed.items())]
    built = [o for n in names if MODULES[n][2] for _, o in objects[n]]
    placed_tris = sum(p["tris"] * len(p["at"]) for p in parts)
    high = max((spot(p) @ v.co).z for n in names if MODULES[n][2] for p in MODULES[n][1][:1] for _, o in objects[n] for v in o.data.vertices) if built else 0
    print(f"MEMORIAL own={own} sections_placed={total} pieces={len(parts)} placed={sum(len(p['at']) for p in parts)} placed_tris={placed_tris} far={tris(far_ob.data) if far_ob else 0} lights={len(lights)} stone_top={high:.2f}", flush=True)
    if not a.no_export:
        for ob in owned:
            pwkit.export_fbx(ob, a.out)
        if not a.only:
            boxes, ramps = collision()
            b = lib.Mesh(far=True)
            for x0, y0, z0, x1, y1, z1 in boxes:
                b.box((x0, y0, z0), (x1, y1, z1), "landmark_room", 0)
            for r in ramps:
                (x0, y0, z0), (x1, y1, z1) = r["low"], r["high"]
                b.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)] if y0 < y1 else [(x0, y1, z1), (x1, y1, z1), (x1, y0, z0), (x0, y0, z0)], "landmark_room", (0, 1))
            pwkit.export_fbx(b.object("SM_memorial_collision"), a.out)
            data = dict(landmark="memorial", tile=ml.MAP_TILE, replaces_hash=ml.MAP_HASH, pivot_game_cm=ml.PIVOT_GAME_CM, yaw=0, turned_deg=-ml.TURN,
                        note="Every 'at' already contains the turn of 9.86 degrees. Leave out module 'pool' to keep the garden exactly as mapped. 'lawn' may be replaced by the terrain; groups grass and hedge should be culled with distance.",
                        sections=sections, far=dict(asset="SM_memorial_far", tris=tris(far_ob.data), at=[game(turn)]), collision=dict(asset="SM_memorial_collision", at=[game(turn)]), pieces=parts,
                        lights=[dict(kind=l["kind"], group=l["group"], at_cm=game(turn @ m @ Matrix.Translation(l["at"]))[:3], aim=[round(q, 3) for q in (lambda v: (v.x, -v.y, v.z))((turn @ m).to_3x3() @ Vector(l["aim"]))], lumens=l["lumens"], kelvin=l["kelvin"], cone=l["cone"], reach_m=l["reach_m"]) for l, m in lights])
            with open(os.path.join(HERE, "..", "landmarks", "memorial.json"), "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(data, separators=(",", ":")).replace('{"asset"', '\n{"asset"').replace('{"kind"', '\n{"kind"') + "\n")
            print("PLACED landmarks/memorial.json", flush=True)
    if views:
        pictures(a, names, works, objects, pieces, far_ob, spot, lights, fetch, known, views)
    for line in sorted(set(bad)):
        print("PROBLEM", line, flush=True)
    sys.stdout.flush()
    os._exit(1 if bad else 0)


def pictures(a, names, works, objects, pieces, far_ob, spot, lights, fetch, known, views):
    sc = bpy.context.scene
    link = sc.collection.objects.link

    def copy(data, m, group):
        o = bpy.data.objects.new("i", data)
        o.matrix_world = m
        link(o)
        groups.setdefault(group, []).append(o)
    groups = {}
    for n in names:
        kind = "house" if MODULES[n][2] else "garden"
        for p in MODULES[n][1]:
            for _, o in objects[n]:
                copy(o.data, spot(p), kind)
            for name, m, _ in works[n].items:
                copy(pieces[name].data, spot(p) @ m, kind)
    whole = "lawn" in names
    if whole:
        mapped_trees(lambda pid, x, y, yaw, k: copy(fetch(pid).data, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(k, 4), "garden"))
        crowd()
    for ob in [o for v in objects.values() for _, o in v] + list(pieces.values()):
        sc.collection.objects.unlink(ob)
    b = lib.Mesh()
    b.poly([(-900, -900, -.05), (900, -900, -.05), (900, 900, -.05), (-900, 900, -.05)], ml.LAWN, (0, 1), [[(x, y, -.05) for x, y in garden.clockwise([(-90, -217), (90, -217), (90, -40), (-90, -40)])]] if whole else [])
    b.object("stage")
    gpu()
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = a.samples, True
    sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 5, 24
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    link(cam)
    sc.camera = cam
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    for view in views:
        v = VIEWS[view]
        is_far, night = view.startswith("far"), v.get("night", False)
        far_ob.hide_render = not is_far
        for o in groups.get("house", []):
            o.hide_render = is_far
        cam.location = v["cam"]
        cam.rotation_euler = (Vector(v["look"]) - Vector(v["cam"])).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens, cam.data.clip_end, cam.data.shift_y = v.get("lens", 35), 3000, v.get("shift", 0)
        sc.render.resolution_x, sc.render.resolution_y = (1080, 1440) if v.get("tall") else (1920, 1080)
        sc.render.resolution_percentage = a.scale
        sky(sc, night, v.get("sun", (222, 36)))
        if night:
            night_lights(sc, lights)
        paint(a.textures, known, night)
        sc.view_settings.exposure = v.get("exposure", .8 if night else -.35)
        sc.render.filepath = os.path.join(a.sheets, f"memorial_{view}{a.tag}.png")
        bpy.ops.render.render(write_still=True)
        print("SHEET", sc.render.filepath, flush=True)


main()
