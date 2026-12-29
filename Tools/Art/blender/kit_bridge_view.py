"""Assembles the whole Howrah Bridge from its kit pieces: writes the placement list and renders check pictures.

  blender -b -t 2 --factory-startup --python kit_bridge_view.py -- --out <fbx dir> --textures <tex dir> --cache <file.blend>
          [--shots footway,road,...] [--sheets <dir>] [--samples 32]

The first run builds every piece into the cache file; later runs reuse it (delete it after changing a piece).
Without --shots only the placement list is written.
"""
import argparse
import json
import math
import os
import sys
from collections import Counter

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_bridge  # noqa: E402
import kit_bridge_b as deck  # noqa: E402
import pwkit  # noqa: E402
from kit_bridge_lib import BAY, FOOT_OUT, FT, INNER, PANELS, T, X_ANCHOR, X_TOWER, Z_CHORD, Z_MONOLITH, bays, node_x, road_z  # noqa: E402


def placements():
    """[(piece id, (x, y, z) metres, yaw degrees, climb degrees)]; climb lifts the piece's own +X end."""
    out = []
    put = lambda name, x, y, z, yaw=0.0, climb=0.0: out.append((f"kit.bridge.{name}", (x, y, z), yaw, climb))

    def lay(name, xa, xb, y):  # a bay-long piece from station xa towards xb
        za, zb = road_z(xa), road_z(xb)
        put(name, xa, y, za, 0.0 if xb > xa else 180.0, math.degrees(math.atan2(zb - za, abs(xb - xa))))
    for e in (1, -1):
        yaw = 0.0 if e > 0 else 180.0
        for pid in PANELS:
            x = e * node_x(INNER[pid])
            for s in (-1, 1):
                put(f"truss_{pid}", x, s * T, Z_CHORD, yaw)
            put(f"brace_{pid}", x, 0, Z_CHORD, yaw)
        for i, (x, length, kind, pid) in enumerate(bays()):
            far, anchor = x + length, kind == "a"
            lay(f"deck_{kind}", e * x, e * far, 0)
            for s in (-1, 1):
                a, b = sorted((e * x, e * far), reverse=s < 0)
                lay(f"rail_{kind}", a, b, s * deck.RAIL_Y)
                lay(f"fence_{kind}", a, b, s * deck.FENCE_Y)
                lay(f"guard_{kind}", a, b, s * (deck.KERB + 0.53))
                if i % 2 == 0:
                    m = e * (x + length / 2)
                    put("lamp", m, s * (deck.RAIL_Y - 0.32), road_z(m) + deck.FOOT_TOP - 0.012, 90.0 * s)
            # lower laterals: all the V's of the main span point to -x, those of the anchor arms point to the bank
            if anchor:
                put(f"lateral_{kind}", e * x, 0, Z_CHORD, yaw)
            else:
                put(f"lateral_{kind}", max(e * x, e * far), 0, Z_CHORD, 180.0)
            if (i * 7 + (3 if e > 0 else 0)) % 5 < 2:  # mended road, spread by a fixed rule
                za, zb, f = road_z(x), road_z(far), 0.2 + 0.13 * (i % 5)
                s = 1 if i % 2 else -1
                y, rise = s * (3.2 + 1.45 * (i % 4)), math.degrees(math.atan2(zb - za, length)) * e
                put("road_mend_b" if i % 3 == 0 else "road_mend_a", e * (x + f * length), y, za + f * (zb - za) + deck.crown(y), 0.0 if s > 0 else 180.0, rise * s)
            station = far if anchor else x
            if not (e < 0 and station < 0.01):
                put("cross_girder", e * station, 0, road_z(station))
                if anchor:
                    put("trestle", e * station, 0, road_z(station))
                else:
                    need = Z_CHORD - road_z(station) + 0.45
                    size = next(j for j, d in enumerate(kit_bridge.HANGERS) if d >= need) + 1
                    for s in (-1, 1):
                        put(f"hanger_{size}", e * station, s * T, Z_CHORD)
                        put("hanger_foot", e * station, s * T, road_z(station) + deck.FOOT_TOP - 0.012)
            if kind == "c" and abs(X_TOWER - far - 168 * FT) < 0.1 or station < 0.01:
                name, start, turn = ("hanger_brace_c", far, 180.0 - yaw) if kind == "c" else ("hanger_brace_s", 0.0, yaw)
                for s in (-1, 1):
                    put(name, e * start, s * T, Z_CHORD, turn)
        put("cross_girder", e * X_TOWER, 0, road_z(X_TOWER))
        for x in (X_TOWER - 468 * FT, X_TOWER, X_ANCHOR):
            put("joint", e * x, 0, road_z(x), yaw, -math.degrees(math.atan(1 / 40)))
        for s in (-1, 1):
            put("tower_leg", e * X_TOWER, s * T, Z_MONOLITH, yaw)
        put("tower_frame", e * X_TOWER, 0, Z_MONOLITH, yaw)
        put("tower_base", e * X_TOWER, 0, Z_MONOLITH, yaw)
        put("anchorage", e * X_ANCHOR, 0, Z_CHORD, yaw)
        put("wind_frame", e * X_ANCHOR, 0, Z_CHORD, yaw)
    for s in (-1, 1):
        put("truss_mid", 0, s * T, Z_CHORD)
    put("brace_mid", 0, 0, Z_CHORD)
    return out


def write_list(rows, folder, tris):
    use = Counter(r[0] for r in rows)
    data = dict(
        about="Every piece of the near Howrah Bridge. blender: metres, Z up, yaw then climb (climb lifts the piece's own +X end). unreal: "
              "centimetres and degrees for a component of one actor; the FBX import mirrors Y, which these numbers already allow for.",
        origin="mid-river, mid-road, high water level; x along the bridge",
        far=dict(asset="SM_bridge_far", location_cm=[0, 0, 0], replaces="every piece below, beyond about 600 m"),
        ends=dict(road_kerb_z_m=round(road_z(X_ANCHOR), 3), x_m=round(X_ANCHOR, 3), note="join the approach roads here"),
        optional=["kit.bridge.wind_frame", "kit.bridge.fence_a", "kit.bridge.fence_c", "kit.bridge.fence_d", "kit.bridge.fence_s"],
        instances=len(rows), hangers=sum(n for k, n in use.items() if k[:-1] == "kit.bridge.hanger_"),
        placed_triangles=sum(tris.get(k, 0) * n for k, n in use.items()),
        pieces={k: dict(asset=pwkit.asset_name(k), count=n, tris=tris.get(k)) for k, n in sorted(use.items())},
        placements=[dict(piece=k, asset=pwkit.asset_name(k), blender=dict(location_m=[round(v, 4) for v in at], yaw=yaw, climb=round(climb, 4)),
                         unreal=dict(location_cm=[round(at[0] * 100, 2), round(-at[1] * 100, 2), round(at[2] * 100, 2)],
                                     rotation=dict(pitch=round(climb, 4), yaw=-yaw + 0.0, roll=0.0))) for k, at, yaw, climb in rows])
    with open(os.path.join(folder, "bridge_placement.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("PLACEMENT", len(rows), "instances,", data["hangers"], "hangers,", data["placed_triangles"], "triangles placed", flush=True)


SHOTS = {  # name: (camera, target, lens in mm, use the far mesh)
    "footway": ((92.0, -(FOOT_OUT - 2.4), None), (30.0, -11.2, 12.4), 22, False),
    "road": ((205.0, 3.2, None), (120.0, -1.5, 17.0), 20, False),
    "rivets": ((87.6, -(FOOT_OUT - 2.0), None), (85.95, -11.58, 12.0), 30, False),
    "tower_foot": ((205.0, -(FOOT_OUT - 1.8), None), (231.0, -9.0, 20.0), 20, False),
    "ferry": ((150.0, -130.0, 3.2), (165.0, 0.0, 34.0), 20, False),
    "bank": ((395.0, -95.0, 5.2), (235.0, 0.0, 38.0), 24, False),
    "mend": ((73.0, -4.0, None), (58.0, -4.9, 9.7), 26, False),
    "under": ((20.0, -34.0, 2.6), (70.0, 6.0, 12.0), 24, False),
    "wide": ((60.0, -900.0, 24.0), (0.0, 0.0, 34.0), 44, False),
    "wide_far": ((60.0, -900.0, 24.0), (0.0, 0.0, 34.0), 44, True),
    "tower_top": ((190.0, -60.0, 78.0), (228.0, 0.0, 74.0), 30, False),
}


def world():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.70, 0.82, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 3.4, math.radians(1.0), (1.0, 0.92, 0.80)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    for name, x0, x1, z, colour, rough in (("water", -230, 230, 0.0, (0.055, 0.065, 0.050), 0.12), ("bank_e", 230, 1800, 1.1, (0.13, 0.115, 0.085), 0.9), ("bank_w", -1800, -230, 1.1, (0.13, 0.115, 0.085), 0.9)):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x0, -2500, z), (x1, -2500, z), (x1, 2500, z), (x0, 2500, z)], [], [(0, 1, 2, 3)])
        m = bpy.data.materials.new("view_" + name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*colour, 1), rough
        me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(name, me))


def main():
    ap = argparse.ArgumentParser()
    for flag, default in (("out", ""), ("textures", ""), ("cache", ""), ("shots", ""), ("sheets", "")):
        ap.add_argument("--" + flag, default=default)
    ap.add_argument("--samples", type=int, default=32)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    rows = placements()
    with open(os.path.join(a.out, "kit_bridge_kit_bridge_b.json"), encoding="utf-8") as f:
        tris = {r["id"]: r["tris"] for r in json.load(f)}
    lost = sorted({r[0] for r in rows} - set(tris))
    if lost:
        print("PROBLEM not built yet:", lost)
    write_list(rows, a.out, tris)
    if not a.shots:
        return
    if os.path.exists(a.cache):
        bpy.ops.wm.open_mainfile(filepath=a.cache)
    else:
        pwkit.reset()
        for pid in [k for k in pwkit.PIECES if k.startswith("kit.bridge.")]:
            ob, _ = pwkit.build(pid)
            ob.data.use_fake_user = True
            bpy.data.objects.remove(ob)
        bpy.ops.wm.save_as_mainfile(filepath=a.cache)
    src = open(os.path.join(HERE, "build_kit.py"), encoding="utf-8").read().rsplit("main()", 1)[0]
    lib = {"__file__": os.path.join(HERE, "build_kit.py"), "__name__": "build_kit"}
    exec(compile(src, "build_kit", "exec"), lib)
    surf = []
    for path in sorted(lib["glob"].glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(path, encoding="utf-8") as f:
            surf += json.load(f)["surfaces"]
    lib["paint_preview_materials"](a.textures, surf)
    sc = bpy.context.scene
    near = bpy.data.collections.new("near"); sc.collection.children.link(near)
    for pid, at, yaw, climb in rows:
        ob = bpy.data.objects.new(pid, bpy.data.meshes[pwkit.asset_name(pid)])
        ob.matrix_world = Matrix.Translation(at) @ Euler((0, math.radians(-climb), math.radians(yaw)), "XYZ").to_matrix().to_4x4()
        near.objects.link(ob)
    far = bpy.data.objects.new("far", bpy.data.meshes["SM_bridge_far"]); sc.collection.objects.link(far)
    world()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_end = 6000
    sc.render.engine, sc.render.resolution_x, sc.render.resolution_y = "CYCLES", 1600, 900
    sc.cycles.samples, sc.cycles.use_denoising = a.samples, True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
        except Exception:
            continue
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            break
    sc.view_settings.view_transform = "AgX"
    for name in a.shots.split(","):
        at, to, lens, use_far = SHOTS[name]
        z = at[2] if at[2] is not None else road_z(at[0]) + 1.6 + (deck.FOOT_TOP if abs(at[1]) > deck.KERB else deck.crown(at[1]))
        cam.location = (at[0], at[1], z); cam.data.lens = lens
        cam.rotation_euler = (Vector(to) - cam.location).to_track_quat("-Z", "Y").to_euler()
        near.hide_render, far.hide_render = use_far, not use_far
        sc.render.filepath = os.path.join(a.sheets, f"bridge_view_{name}.png")
        bpy.ops.render.render(write_still=True)
        print("SHEET", sc.render.filepath, flush=True)


main()
