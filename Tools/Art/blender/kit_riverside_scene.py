"""Assembles 60 m of Hooghly bank from the riverside pieces and renders it. A preview tool: it registers no pieces.

  1. blender -b -t 2 --factory-startup --python kit_riverside_scene.py -- build <cache.blend> <module,module>   (adds pieces to the cache)
  2. blender -b -t 2 --factory-startup --python kit_riverside_scene.py -- shot <cache.blend> <view+view> <out_%s.png> [samples]
  3. blender -b -t 2 --factory-startup --python kit_riverside_scene.py -- list <placement.json>

Each piece is stored once; the bank is instances, and the same list is written out for the game (metres, Z up, river to -Y,
rotation in degrees about Z, then pitch about the piece's own X). Water level and sky are preview stand-ins."""
import glob
import importlib
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
K = "kit.riverside."
WATER = -4.40  # about mean low water; the piers' lower caps are then well under
VIEWS = {  # camera, target, lens; add ":x,y,z>x,y,z:lens" on the command line for a one-off
    "water": ((-21, -50, WATER + 1.75), (3.5, 0, 1.2), 25),
    "hero": ((-23.0, -27, WATER + 2.1), (-1.0, 3.0, 1.9), 26),
    "steps_up": ((-8.9, -10.5, -3.6 + 1.6), (1.5, 6, 1.3), 24),
    "steps_down": ((-8.6, -4.9, -1.8 + 1.6), (7.0, -21, -4.0), 26),
    "far": ((-70, -190, WATER + 6), (0, 0, 1.0), 85),
    "gate": ((-9.5, 1.6, 1.6), (0.5, 13, 3.3), 24),
    "quay": ((-12.6, 3.2, 1.6), (-24, 8.5, 2.2), 24),
    "rear": ((44, 34, 1.6), (14, 16, 3.6), 26),
    "crane": ((-13.5, 1.6, 1.6), (-21.0, 4.0, 4.0), 20),
    "end": ((-41, 9, 1.6), (-28, 19, 4.6), 22),
    "step2m": ((-4.6, -4.2, -1.8 + 1.6), (-3.4, -1.2, -1.0), 30),
    "tide": ((-6.5, -7.4, -1.9), (-1.0, -10.4, -4.0), 26),
    "column": ((-4.6, -.6, .45 + 1.5), (-3.0, 2.6, 1.55), 30),
    "wall": ((-19.5, -5.6, -4.6 + 1.6), (-22.5, 0, -1.8), 24),
    "banyan": ((25.6, 2.6, 1.6), (27.0, 6.5, 2.4), 22),
    "banyan_all": ((22.4, -1.4, 1.6), (27.0, 6.5, 2.9), 26),
    "wheel": ((19.2, -31.4, WATER + .92 + 1.6), (16.0, -28.0, WATER + 2.2), 24),
    "wheel_in": ((14.25, -28.95, WATER + 1.0 + 1.6), (16.3, -28.1, WATER + 1.95), 18),
    "hood": ((-7.9, -18.9, WATER + 1.7), (-5.2, -16.8, WATER + 1.0), 26),
    "hood_in": ((-3.2, -16.4, WATER + 1.15), (-6.2, -17.0, WATER + .75), 22),
    "jute_loose": ((-12.6, 5.4, 1.6), (-11.8, 8.0, .35), 32),
    "jute": ((-13.6, 6.6, 1.6), (-15.6, 9.0, .9), 30),
    "jute2m": ((6.0, 8.5, 1.25), (6.9, 9.8, .3), 35),
    "plate": ((-10.4, 8.9, 1.6), (-9.6, 13, 3.6), 30),
}


def placement():
    out = []

    def put(name, x, y, z=0.0, rot=0.0, pitch=0.0):
        out.append(dict(piece=K + name, at=[round(x, 3), round(y, 3), round(z, 3)], rot_z=rot, pitch_x=pitch))
    rows = [["ghat_flight", "ghat_flight_c"] * 2, ["ghat_flight_d", "ghat_flight_b"] * 2,
            ["ghat_flight_tidal", "ghat_flight_tidal", "ghat_flight_broken", "ghat_flight_tidal"], ["ghat_flight_silted"] * 4]
    for i, row in enumerate(rows):
        y, z = -5.6 * i, -1.8 * i
        for x, name in zip((-8, -4, 0, 4), row):
            put(name, x, y, z)
            if i < 3:
                put("ghat_landing_tidal" if i else "ghat_landing_ring" if x in (-8, 0) else "ghat_landing_b", x, y - 4.2, z - 1.8)
        for x in (-10.36, 6.36):
            put(("ghat_cheek", "ghat_cheek_b", "ghat_cheek_tidal", "ghat_cheek_tidal")[i], x, y, z)
            if i < 3:
                put("ghat_pier_tidal" if i else "ghat_pier_b", x, y - 4.2, z - 1.8)
    for x in (-8, -4, 0, 4):
        put("ghat_landing", x, 1.4)
    for x in (-10.36, 6.36):
        put("ghat_pier", x, 1.4)
    left, right = [-12.72 - 4 * k for k in range(5)], [8.72 + 4 * k for k in range(6)]
    for k, x in enumerate(left + right):
        put(("river_wall", "river_wall_b", "river_wall_c", "river_wall_b")[k % 4], x, 0)
        if x not in (left[2], right[1]):
            put("river_railing", x, .28, .16)
    for x in [q - 2 for q in left] + [q + 2 for q in right[:-1]]:
        put("river_wall_buttress", x, 0)
    for x in (-15, -23, -27, 11.2, 19.0, 26.8):
        put("mud_bank", x, -.32, -4.05 if x < 0 else -4.15)
    for x, y in ((-13.0, 1.0), (-17.0, 1.0), (11.2, 1.0), (18.6, 1.0), (24.5, 1.0)):
        put("bollard", x, y, 0, rot=x * 37 % 360)
    for x, z in ((-14.0, -1.4), (-18.1, -1.4), (22.1, -1.4)):
        put("wall_ring", x, .082 * z - .01, z)
    put("pavilion_plinth", -2, 5.2)
    from kit_riverside_pav import COLUMNS, PLINTH
    for k, (x, y) in enumerate(COLUMNS):
        put("pavilion_column" + ("", "_worn", "_b", "", "_worn_b", "_b", "_worn", "_b", "", "_worn_b", "", "_b", "_worn_b", "")[k], x - 2, y + 5.2, PLINTH, rot=(k * 67) % 360 // 90 * 90)
    put("pavilion_roof", -2, 5.2)
    drop = .16 - (WATER + .90 + .02)
    put("gangway", 12.72, -.1, .16, pitch=math.degrees(math.asin(drop / 20.0)))
    put("pontoon", 12.72, -22.4, WATER)
    put("waiting_shed", 18.8, 3.8)
    put("ferry", 11.6, -28.75, WATER)
    put("country_boat", -5.6, -16.9, WATER, rot=12)
    put("country_boat", 1.8, -18.6, WATER, rot=196)
    put("country_boat", -25, -30, WATER, rot=-8)
    put("dock_crane", -20.72, 3.0, rot=-8)
    Y = 13.0
    bays = ["door", "window", "blind", "window_b", "door_b"]

    def bay(kind, x, y, z=0.0, rot=0.0):
        a, _, v = kind.partition("_")
        put(f"warehouse_{a}_bay" + ("_" + v if v else ""), x, y, z, rot)
    for k, x in enumerate((-27.5, -22.5, -17.5, -12.5, -7.5)):
        bay(bays[k], x, Y)
        bay(("upper", "upper_b", "upper_c", "upper", "upper_b")[k], x, Y, 5)
        put("warehouse_cornice", x, Y, 10)
        bay(("rear", "rear_c", "rear_b", "rear", "rear_c")[k], x, Y + 12.9, 0, 180)
        bay(("rear_b", "rear", "rear_c", "rear_c", "rear_b")[k], x, Y + 12.9, 5, 180)
        put("warehouse_cornice", x, Y + 12.9, 10, 180)
        if k:
            put("warehouse_buttress", x - 2.5, Y)
        for d in range(2):
            put("warehouse_roof_sawtooth", x, Y + .35 + 6 * d, 10)
    for d in range(2):
        put("warehouse_side_saw_l", -30.03, Y + 3.35 + 6 * d, 0, -90)
        put("warehouse_side_saw", -4.97, Y + 3.35 + 6 * d, 0, 90)
    for x in (-29.8, -5.2):
        for y in (Y + .25, Y + 12.65):
            put("warehouse_corner", x, y)
    put("warehouse_gate", -1.42, Y)
    for k, x in enumerate((4.6, 9.6, 14.6, 19.6, 24.6, 29.6)):
        bay(["window_b", "door", "blind_b", "window", "door_b", "blind"][k], x, Y)
        bay(("rear_c", "rear_b", "rear", "rear_c", "rear", "rear_b")[k], x, Y + 6.2, 0, 180)
        put("warehouse_roof_pitched", x, Y + .1, 5)
        if k:
            put("warehouse_buttress_low", x - 2.5, Y)
    put("warehouse_gable", 32.13, Y + 3.1, 0, 90)
    put("warehouse_gable", 2.07, Y + 3.1, 0, -90)
    for x in (2.35, 31.85):
        for y in (Y + .25, Y + 5.95):
            put("warehouse_corner_low", x, y)
    put("jute_stack", -25.5, 8.8, rot=4)
    put("jute_stack", -15.6, 9.6, rot=-3)
    put("jute_bales_loose", -11.8, 8.2, rot=20)
    put("jute_bales_loose", -21.2, 9.4, rot=-15)
    put("jute_bale", 6.9, 9.8, rot=30)
    put("banyan_wall", 27.0, 6.5, rot=-6)
    return out


def materials(textures, size=1024):
    """Like build_kit's preview, but the tint is divided by the texture's mean exactly as the Unreal material does."""
    rows = []
    for path in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)["surfaces"]
    table = {r["id"]: r for r in rows}
    cache = {}

    def image(path, data):
        if path not in cache:
            im = bpy.data.images.load(path)
            im.colorspace_settings.name = "Non-Color" if data else "sRGB"
            im.alpha_mode = "CHANNEL_PACKED"
            if im.size[0] > size:
                im.scale(size, size)
            cache[path] = im
        return cache[path]
    for mat in bpy.data.materials:
        row = table.get(mat.name)
        if row is None:
            print("PROBLEM no surface", mat.name)
            continue
        nt = mat.node_tree
        nt.nodes.clear()
        out, bsdf = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs[0], out.inputs[0])
        lin = [((c / 255 + 0.055) / 1.055) ** 2.4 for c in row.get("tint", [255, 255, 255])]
        kind, inp = row.get("kind", "surface"), bsdf.inputs
        if kind not in ("surface", "prop"):
            inp["Base Color"].default_value = (*lin, 1)
            inp["Roughness"].default_value = row.get("roughness", .0 if kind == "glass" else .5)
            inp["Metallic"].default_value = row.get("metallic", 0.0)
            if kind == "glass":
                inp["Transmission Weight"].default_value = .8
            if kind == "emissive":
                inp["Emission Color"].default_value = (*lin, 1)
                inp["Emission Strength"].default_value = row.get("strength", 4)
            if "gloss" in mat.name or "varnish" in mat.name:
                inp["Coat Weight"].default_value = .8
                inp["Coat Roughness"].default_value = .05
            continue
        base = os.path.join(textures, f"T_{row['set']}_")
        if not os.path.exists(base + "ORMH.png"):
            inp["Base Color"].default_value = (*lin, 1)
            continue
        uv, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / row["tile_m"],) * 3
        nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
        tex = []
        for suffix, data in (("BC", False), ("ORMH", True), ("N", True)):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = image(base + suffix + ".png", data)
            nt.links.new(mp.outputs[0], t.inputs[0])
            tex.append(t)
        colour = tex[0].outputs["Color"]
        if kind == "prop":  # a scanned leaf sheet: plain multiply, cut-out alpha, a little light through the leaf
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
            mix.inputs[0].default_value = 1
            sockets = [q for q in mix.inputs if q.type == "RGBA"]
            sockets[1].default_value = (*lin, 1)
            nt.links.new(colour, sockets[0])
            colour = [q for q in mix.outputs if q.type == "RGBA"][0]
            glow, add = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
            add.inputs[0].default_value = .35
            nt.links.new(colour, glow.inputs[0])
            nt.links.new(bsdf.outputs[0], add.inputs[1])
            nt.links.new(glow.outputs[0], add.inputs[2])
            nt.links.new(add.outputs[0], out.inputs[0])
        elif "tint" in row:
            with open(base[:-1] + ".json", encoding="utf-8") as f:
                mean = json.load(f)["mean_linear"]
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type, mix.blend_type, mix.clamp_result = "RGBA", "MULTIPLY", False
            sockets = [s for s in mix.inputs if s.type == "RGBA"]
            sockets[1].default_value = (*[c / max(m, .02) for c, m in zip(lin, mean)], 1)
            nt.links.new(colour, sockets[0])
            nt.links.new(tex[0].outputs["Alpha"], mix.inputs[0])
            colour = [s for s in mix.outputs if s.type == "RGBA"][0]
        nt.links.new(colour, inp["Base Color"])
        split = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(tex[1].outputs["Color"], split.inputs[0])
        nt.links.new(split.outputs[1], inp["Roughness"])
        nt.links.new(split.outputs[2], inp["Metallic"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        if hasattr(nm, "convention"):
            nm.convention = "DIRECTX"
        nt.links.new(tex[2].outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], inp["Normal"])


def flat(name, x0, x1, y0, y1, z, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    lay = me.uv_layers.new(name="UVMap")
    for li, (u, v) in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
        lay.data[li].uv = (u, v)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)


def named(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    m.use_nodes = True
    return m


def river_material():
    m = bpy.data.materials.new("preview_river")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.105, .085, .052, 1)
    b.inputs["Roughness"].default_value = .07
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    last = None
    for scale, stretch, amount in ((.35, 1.8, .16), (1.7, 1.5, .055), (6.5, 1.2, .012)):
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale * stretch, 1)
        nt.links.new(geo.outputs["Position"], mp.inputs[0])
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Detail"].default_value = 3
        nt.links.new(mp.outputs[0], n.inputs[0])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = amount
        bump.inputs["Strength"].default_value = .55
        nt.links.new(n.outputs[0], bump.inputs["Height"])
        if last:
            nt.links.new(last.outputs[0], bump.inputs["Normal"])
        last = bump
    nt.links.new(last.outputs[0], b.inputs["Normal"])
    return m


def shot(cache, views, path, samples):
    bpy.ops.wm.open_mainfile(filepath=cache)
    sc = bpy.context.scene
    stock = {ob.name: ob for ob in sc.objects}
    for ob in stock.values():
        ob.hide_render = True
    total = 0
    for row in placement():
        name = "SM_" + "_".join(row["piece"].split(".")[1:])
        src = stock.get(name)
        if src is None:
            print("absent", name)
            continue
        ob = bpy.data.objects.new(name + "_i", src.data)
        sc.collection.objects.link(ob)
        ob.matrix_world = (Matrix.Translation(row["at"]) @ Matrix.Rotation(math.radians(row["rot_z"]), 4, "Z") @ Matrix.Rotation(math.radians(row["pitch_x"]), 4, "X"))
        total += len(src.data.polygons)
    print("INSTANCED polygons", total, "pieces", len(placement()))
    flat("strand", -200, 200, .52, 260, -.004, named("packed_earth"))
    flat("yard_floor", -30, 32, 13.5, 26, .01, named("stone_setts"))
    flat("bed", -400, 400, -500, 2, WATER - 1.6, named("riverside_silt_wet"))
    materials(r"D:\PWWork\artlab\tex")
    flat("river", -900, 900, -1200, -.5, WATER, river_material())
    for x0, x1 in ((-400, -30.7), (30.7, 400)):  # plain bank either side of the 60 m
        me = bpy.data.meshes.new("beyond")
        me.from_pydata([(x0, -.4, WATER - 2), (x1, -.4, WATER - 2), (x1, .55, 0), (x0, .55, 0)], [], [(0, 1, 2, 3)])
        lay = me.uv_layers.new(name="UVMap")
        for li, (u, v) in enumerate(((x0, 0), (x1, 0), (x1, 6.7), (x0, 6.7))):
            lay.data[li].uv = (u / 3, v / 3)
        me.materials.append(named("riverside_brick_wall_2"))
        sc.collection.objects.link(bpy.data.objects.new("beyond", me))
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    kinds = [e.identifier for e in sky.bl_rna.properties["sky_type"].enum_items]
    sky.sky_type = next(k for k in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING") if k in kinds)
    sky.sun_elevation, sky.sun_rotation, sky.sun_intensity = math.radians(27), math.radians(222), .45
    for name, val in (("aerosol_density", 2.6), ("dust_density", 2.6)):
        if hasattr(sky, name):
            setattr(sky, name, val)
    nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = .09
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1760, 960
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = samples, True, 6
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.use_persistent_data = True
    for view in views.split("+"):
        name, _, own = view.partition(":")
        if own:
            ends, lens = own.split(":")
            at, to = [tuple(float(q) for q in e.split(",")) for e in ends.split(">")]
        else:
            at, to, lens = VIEWS[name]
        cam.location = at
        cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens, cam.data.clip_end = float(lens), 3000
        cam.data.clip_start = .05
        sc.render.filepath = path.replace("%s", name)
        bpy.ops.render.render(write_still=True)
        print("SHEET", sc.render.filepath, flush=True)


def pwkit_info(i):
    return i["tris"], [round(b - a, 1) for a, b in zip(i["min_cm"], i["max_cm"])]


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "build":
        import pwkit
        if os.path.exists(a[1]):
            bpy.ops.wm.open_mainfile(filepath=a[1])
        else:
            pwkit.reset()
        only = a[3].split(",") if len(a) > 3 and a[3] else None
        for name in a[2].split(","):
            importlib.import_module(name)
        for pid, (fn, _info) in list(pwkit.PIECES.items()):
            if fn.__module__ not in a[2].split(",") or only and pid[len(K):] not in only:
                continue
            before = {o.name for o in bpy.data.objects} - {pwkit.asset_name(pid)}
            old = bpy.data.objects.get(pwkit.asset_name(pid))
            if old:
                me = old.data
                bpy.data.objects.remove(old)
                bpy.data.meshes.remove(me)
            try:
                print("PIECE", pid, *pwkit_info(pwkit.build(pid)[1]), flush=True)
            except Exception:
                import traceback
                traceback.print_exc()
                print("PROBLEM", pid, flush=True)
                for ob in [o for o in bpy.data.objects if o.name.startswith(pwkit.asset_name(pid)) and o.name not in before]:
                    bpy.data.objects.remove(ob)
        for me in [m for m in bpy.data.meshes if not m.users]:
            bpy.data.meshes.remove(me)
        for m in bpy.data.materials:
            m.use_fake_user = True
        bpy.ops.wm.save_as_mainfile(filepath=a[1])
        if len(a) > 6:  # and straight on to pictures: ... <only or ""> <views> <out_%s.png> <samples>
            shot(a[1], a[4], a[5], int(a[6]))
    elif a[0] == "list":
        with open(a[1], "w", encoding="utf-8") as f:
            json.dump(dict(water_z_m=WATER, axes="metres, Z up, river to -Y", pieces=placement()), f, indent=1)
        print("LIST", len(placement()))
    else:
        shot(a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 32)


main()
