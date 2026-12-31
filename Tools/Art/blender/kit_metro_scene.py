"""Puts the exported metro pieces together as a station with a train, writes the placement list, takes pictures and saves a file to open.

  blender -b -t 2 --factory-startup --python kit_metro_scene.py -- --shots eye,front,door,saloon,mural,stairs,gates,cab,bogie
          [--samples 32] [--scale 1.0] [--prefix metro_scene_] [--blend D:/PWWork/artlab/view/metro.blend] [--open 1.0]

It reads the FBX files, so a picture shows what Unreal will get. The station is 48 m of a 180 m platform with two and a half cars."""
import argparse
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_metro  # noqa: E402
from kit_metro_c import HEIGHT, TRACK_Y  # noqa: E402
from kit_metro_d import ESC_LEN  # noqa: E402

FBX, TEX, SHEETS = r"D:\PWWork\artlab\fbx\metro", r"D:\PWWork\artlab\tex", r"D:\PWWork\artlab\sheets"
CAR = 8.0                 # middle of the leading car
HALL = 6.0
GATE_X = -26.0


def layout(open_=1.0):
    """[(piece, (x, y, z), yaw)] in metres and degrees; z = 0 is the platform."""
    out, k = [], "kit.metro."
    put = lambda name, x=0.0, y=0.0, z=0.0, yaw=0: out.append((k + name if not name.startswith("kit.") else name, (x, y, z), yaw))
    murals = "abcd"
    for i, x in enumerate(range(-21, 24, 6)):
        put("platform_bay_600_stair" if x in (-15, -9, 9, 15) else "platform_bay_600", x)
        for s in (1, -1):
            put("track_bay_600", x, s * TRACK_Y, -HEIGHT, 0 if s > 0 else 180)
            put(f"tile_mural_{murals[(i + (0 if s > 0 else 2)) % 4]}", x, s * (TRACK_Y + 2.05), -HEIGHT + 1.35, 0 if s > 0 else 180)
    for e in (1, -1):
        put("platform_end_wall", e * 24.0, 0, 0, 0 if e > 0 else 180)
        for s in (1, -1):
            # the live rail lies on the outer side of both tracks: the far ends use the piece turned round, so its board changes side
            put("tunnel_portal", e * 24.0, s * TRACK_Y, -HEIGHT, 0 if e > 0 else 180)
            for j in range(6):
                put("tunnel_ring_600", e * (27.0 + 6 * j), s * TRACK_Y, -HEIGHT, 0 if s > 0 else 180)
            put("tunnel_end", e * 60.0, s * TRACK_Y, -HEIGHT, 0 if e > 0 else 180)
    for n, x in enumerate((CAR, CAR - 19.5, CAR - 39.0)):
        put("car_end" if n == 0 else "car_middle", x, TRACK_Y, -HEIGHT)
        put("car_end_glass" if n == 0 else "car_middle_glass", x, TRACK_Y, -HEIGHT)
        put("gangway", x - 9.75, TRACK_Y, -HEIGHT)
        for name, at, yaw in kit_metro.sockets():
            if "door" in name:      # only the platform side opens
                name_, at, yaw = [q for q in kit_metro.sockets(open_=open_ if at[1] < 0 else 0.0) if q[0] == name and abs(q[1][0] - at[0]) < 0.7 and q[1][1] * at[1] > 0][0]
            put(name, x + at[0], TRACK_Y + at[1], -HEIGHT + at[2], yaw)
    # one stair in two flights toward -X, two escalators toward +X
    put("stair_flight", -5.1, 0, 0, 90)
    put("landing", -10.8, 0, 3.0, 90)
    put("stair_flight", -12.3, 0, 3.0, 90)
    for y in (-0.80, 0.80):
        put("escalator", 18.0 - ESC_LEN, y, 0.01, -90)
        put("escalator_glass", 18.0 - ESC_LEN, y, 0.01, -90)
    for x in (-15, -9, 9, 15):
        put("well_600", x)
    put("well_foot", -6.0, yaw=180)
    put("well_foot", 6.0)
    put("well_head_stair", -18.0, 0, HALL, 180)
    put("well_head_escalator", 18.0, 0, HALL)
    for x in (-21, -27, -33, 21):
        put("hall_bay_600", x, 0, HALL)
        for s in (1, -1):
            for d in (-1.5, 1.5):
                put("wall_tiled_300", x + d, s * 4.0, HALL, 0 if s > 0 else 180)
    for y in (-2.5, 0.5, 3.5):
        put("wall_tiled_300", -36.0, y, HALL, 90)
        put("wall_tiled_300", 24.0, y, HALL, -90)
    y = -3.575                      # nine lanes from wall to wall, the wide one on the guiding strip
    for i in range(9):
        clear = 0.95 if i == 4 else 0.55
        fl = "gate_flap_wide" if i == 4 else "gate_flap"
        y += 0.10 + clear / 2      # from the last cabinet's middle to the lane's middle
        put("gate_wide" if i == 4 else "gate_lane", GATE_X, y, HALL, 90)
        swing = 88 if i in (4, 6) else 0      # two lanes stand open
        put(fl, GATE_X, y - clear / 2 + 0.0125, HALL, 90 + swing)
        put(fl, GATE_X, y + clear / 2 - 0.0125, HALL, -90 - swing)
        y += clear / 2 + 0.10
    put("gate_end", GATE_X, y, HALL, 90)
    put("sign_hanging", -23.4, 0.0, HALL + 3.4, 90)
    put("bench", -0.2, 0.0, 0, 180)
    put("bench", -0.2, 0.62, 0, 0)
    put("bench", -20.5, 1.3, 0, 180)
    put("sign_hanging", 1.6, 0.0, 4.2, 90)
    put("next_train_board", 2.6, 3.2, 4.2, 90)
    put("next_train_board", -20.0, 0.0, 4.2, 90)
    return out


TY, TZ = TRACK_Y, -HEIGHT
SHOTS = {  # eye, target, lens in mm for a 36 mm wide sensor, exposure
    "eye": ((23.6, 3.62, 1.62), (8.0, 4.9, 1.35), 22, 0.0),
    "front": ((19.6, 3.6, 1.60), (16.6, 6.3, 1.15), 24, 0.0),
    "door": ((4.4, 3.0, 1.62), (6.2, 6.3, 1.05), 22, 0.0),
    "side": ((-1.0, 3.3, 1.62), (9.5, 5.6, 1.1), 26, 0.0),
    "closed": ((3.6, 3.3, 1.62), (9.5, 6.0, 1.15), 22, 0.0),
    "saloon": ((CAR - 7.9, TY + 0.15, TZ + 1.13 + 1.62), (CAR + 3.0, TY - 0.25, TZ + 1.13 + 1.05), 20, 0.0),
    "seat": ((CAR - 1.3, TY + 0.5, TZ + 1.13 + 1.55), (CAR + 0.9, TY - 1.2, TZ + 1.13 + 0.62), 26, 0.0),
    "gangway": ((CAR - 7.0, TY + 0.1, TZ + 1.13 + 1.62), (CAR - 11.5, TY - 0.05, TZ + 1.13 + 1.2), 26, 0.0),
    "mural": ((-1.6, -1.5, 1.62), (3.5, -8.0, 0.9), 22, 0.0),
    "track": ((-14.0, -3.9, 1.62), (-20.5, -6.8, -0.6), 22, 0.0),
    "tunnel": ((18.0, -3.9, 1.62), (27.0, -6.6, 0.3), 26, 0.0),
    "stairs": ((1.5, -1.3, 1.62), (-9.0, 0.5, 2.0), 20, 0.0),
    "escalator": ((-0.9, -1.3, 1.62), (8.0, 0.3, 1.9), 22, 0.0),
    "gates": ((-22.2, -1.7, HALL + 1.62), (-26.6, 0.4, HALL + 0.8), 24, 0.0),
    "hall": ((-24.6, 1.9, HALL + 1.62), (-18.0, -0.5, HALL + 1.25), 22, 0.0),
    "well": ((-11.3, 0.45, 4.62), (-18.0, 0.0, 6.5), 20, 0.0),
    "under": ((21.5, -1.4, 1.62), (10.0, 0.2, 2.6), 22, 0.0),
    "bench": ((0.6, -2.7, 1.50), (-0.4, -0.1, 0.5), 30, 0.0),
    "far": ((-22.6, -2.9, 1.7), (10.0, 1.5, 1.6), 20, 0.0),
    "cab": ((CAR + 8.30, TY + 0.45, TZ + 1.13 + 1.62), (CAR + 9.3, TY - 0.55, TZ + 1.13 + 0.95), 16, 0.6),
    "nose": ((22.8, TY - 0.3, 0.9), (16.0, TY, 0.95), 30, 0.0),
    "bogie": ((CAR + 8.6, TY - 2.6, TZ + 0.9), (CAR + 6.2, TY - 1.0, TZ + 0.5), 28, 2.4),
}


def main():
    ap = argparse.ArgumentParser()
    for name, d in (("shots", ""), ("prefix", "metro_scene_"), ("blend", ""), ("hide", ""), ("extra", "")):
        ap.add_argument("--" + name, default=d)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--open", type=float, default=1.0)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if a.extra:      # more cameras from a file: {"name": [eye, target, lens, exposure]}
        with open(a.extra, encoding="utf-8") as f:
            SHOTS.update(json.load(f))
    rows = layout(a.open)
    with open(os.path.join(FBX, "placement_metro_station.json"), "w", encoding="utf-8") as f:
        json.dump(dict(about="Metres and degrees; z = 0 is the platform. Made by kit_metro_scene.py", pieces=[dict(piece=p, at=[round(q, 4) for q in at], yaw=yaw) for p, at, yaw in rows]), f, indent=1)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    mesh, base, missing = {}, {}, []
    for pid in sorted({r[0] for r in rows}):
        path = os.path.join(FBX, "SM_" + pid.split(".", 1)[1].replace(".", "_") + ".fbx")
        if not os.path.exists(path):
            missing.append(pid)
            continue
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=path)
        new = set(bpy.data.objects) - before
        ob = next(o for o in new if o.type == "MESH")
        mesh[pid], base[pid] = ob.data, ob.matrix_world.copy()
        for o in new:
            bpy.data.objects.remove(o)
    for m in list(bpy.data.materials):
        root = bpy.data.materials.get(m.name.split(".")[0])
        if root and root is not m:
            m.user_remap(root)
            bpy.data.materials.remove(m)
    leaves = []
    for (pid, at, yaw), shut in zip(rows, layout(0.0)):
        if pid in mesh:
            ob = bpy.data.objects.new(pid.split(".")[-1], mesh[pid])
            sc.collection.objects.link(ob)
            ob.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ base[pid]
            if "door_leaf" in pid:
                leaves.append((ob, Vector(at), Vector(shut[1])))
    path = os.path.join(HERE, "build_kit.py")
    with open(path, encoding="utf-8") as f:
        text = f.read().rsplit("\nmain()", 1)[0]
    ns = {"__file__": path, "__name__": "build_kit_part"}
    exec(compile(text, path, "exec"), ns)
    surf = []
    for q in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(q, encoding="utf-8") as f:
            surf += json.load(f)["surfaces"]
    ns["paint_preview_materials"](TEX, surf)
    for r in surf:       # the lacquer and the see-through glass, which the plain preview leaves out
        m = bpy.data.materials.get(r["id"])
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m else None
        if b and "clear_coat" in r:
            b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = r["clear_coat"], r["clear_coat_roughness"]
        if b and r.get("see_through"):
            b.inputs["Transmission Weight"].default_value, b.inputs["Roughness"].default_value, b.inputs["IOR"].default_value = 1.0, 0.0, 1.45
    m = bpy.data.materials.get("metro_lamp_tail")      # this train arrives: head lamps lit, tail lamps dark
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.10, 0.004, 0.003, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
    print(f"SCENE pieces={len(sc.collection.objects)} kinds={len(mesh)} missing={missing} unknown={sorted({m.name for m in bpy.data.materials} - {r['id'] for r in surf})}", flush=True)
    w = bpy.data.worlds.new("w")
    sc.world, w.use_nodes = w, True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.002, 0.002, 0.0024, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_start, cam.data.clip_end = 0.03, 400
    sc.render.engine, sc.render.resolution_x, sc.render.resolution_y = "CYCLES", int(1600 * a.scale), int(900 * a.scale)
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.transmission_bounces = a.samples, True, 10, 10
    sc.cycles.sample_clamp_indirect = 6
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
            sc.cycles.device = "GPU"
            break
    sc.view_settings.view_transform = "AgX"
    hidden = [h for h in a.hide.split(",") if h]
    for name in [s for s in a.shots.split(",") if s]:
        eye, to, lens, more = SHOTS[name]
        cam.location, cam.data.lens = eye, lens
        cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = 1.75 + more
        for ob, at, shut in leaves:
            ob.location = shut if name == "closed" else at
        for ob in sc.collection.objects:
            ob.hide_render = any(h in ob.name for h in hidden) or (name == "bogie" and "platform_bay" in ob.name)
        sc.render.filepath = os.path.join(SHEETS, f"{a.prefix}{name}.png")
        bpy.ops.render.render(write_still=True)
        print("SHEET", sc.render.filepath, flush=True)
    for ob, at, _shut in leaves:
        ob.location = at
    if a.blend:
        for im in bpy.data.images:
            if im.source == "FILE" and im.size[0]:
                if im.size[0] > 1024:
                    im.scale(1024, 1024)
                im.pack()
        for ob in sc.collection.objects:
            ob.hide_render = False
        for i, (x, y, z) in enumerate([(x, y, 3.9) for x in range(-20, 24, 8) for y in (-3.3, 3.3)] + [(x, TY, TZ + 3.1) for x in (-14, -8, 2, 8, 14)] + [(x, 0, HALL + 3.2) for x in (-15, -9, 9, 15, -21, -27, -33, 21)]):
            L = bpy.data.objects.new(f"lamp_{i}", bpy.data.lights.new(f"lamp_{i}", "POINT"))   # the quick view has no light from glowing surfaces
            sc.collection.objects.link(L)
            L.location, L.data.energy, L.data.shadow_soft_size = (x, y, z), 260 if abs(y) == 3.3 else 90, 0.3
            L.data.shadow_maximum_resolution = 0.01
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.055, 0.055, 0.060, 1)      # stands in for bounced light
        for r in surf:       # the quick view draws thin glass as a clear sheet
            m = bpy.data.materials.get(r["id"])
            if m and r.get("see_through"):
                m.surface_render_method = "BLENDED"
                b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                b.inputs["Transmission Weight"].default_value, b.inputs["Alpha"].default_value = 0.0, 0.16
        sc.view_settings.exposure = 0.9
        eye, to, lens, _m = SHOTS["eye"]
        cam.location, cam.data.lens = eye, lens
        look = (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y")
        cam.rotation_euler = look.to_euler()
        for screen in bpy.data.screens:
            for area in screen.areas:
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type, space.clip_start, space.clip_end, space.lens = "MATERIAL", 0.03, 400, 24
                        space.shading.use_scene_lights = space.shading.use_scene_world = True
                        r = space.region_3d
                        r.view_perspective, r.view_rotation, r.view_location = "PERSP", look, to
                        r.view_distance = (Vector(to) - Vector(eye)).length
        engines = [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items]
        sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in engines)
        sc.eevee.shadow_pool_size = "1024"      # many lamps: the default 512 MB drops shadows
        bpy.ops.wm.save_as_mainfile(filepath=a.blend, compress=True)
        print(f"VIEWFILE {a.blend} {os.path.getsize(a.blend) / 1e6:.0f} MB", flush=True)
        bpy.ops.wm.open_mainfile(filepath=a.blend)
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = 1400, 900, os.path.splitext(a.blend)[0] + ".png"
        bpy.ops.render.render(write_still=True)
        print("PROOF", sc.render.filepath, flush=True)


main()
