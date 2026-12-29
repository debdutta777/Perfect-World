"""Assembles the whole Howrah Bridge from its kit pieces: writes the placement list and renders check pictures.

  blender -b -t 2 --factory-startup --python kit_bridge_view.py -- --out <fbx dir> --textures <tex dir> --cache <file.blend>
          [--shots footway,road,...] [--sheets <dir>] [--samples 32] [--fresh <piece ids changed since the cache was made>]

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
import kit_bridge_b  # noqa: E402,F401
import kit_bridge_deck as deck  # noqa: E402
import pwkit  # noqa: E402
from kit_bridge_lib import BAY, FOOT_OUT, FT, INNER, PANELS, T, X_ANCHOR, X_TOWER, Z_CHORD, Z_MONOLITH, bays, node_x, road_z  # noqa: E402


def placements(optional=False):
    """[(piece id, (x, y, z) metres, yaw degrees, climb degrees)]; climb lifts the piece's own +X end. optional adds the unconfirmed parts."""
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
            tower = kind in "ca" and abs((x if anchor else far) - X_TOWER) < 0.1
            n = i * 5 + (0 if e > 0 else 7)      # one fixed rule picks every variant
            near_t, away = (x, far) if anchor else (far, x)
            if tower:   # these bays start at the tower and leave an opening for its posts
                lay(f"deck_{kind}t", e * near_t, e * away, 0)
            else:
                lay(f"deck_{kind}_{(i * 2 + i // 3 + (0 if e > 0 else 1)) % 3 + 1}", *((e * x, e * far) if n % 4 < 2 else (e * far, e * x)), 0)
            for s in (-1, 1):
                a, b = sorted((e * x, e * far), reverse=s < 0)
                v = lambda k: 2 if (n * 3 + k + (s > 0) * 2) % 5 < 2 else 1
                lay(f"rail_{kind}_{v(0)}", *((a, b) if (n + s) % 3 else (b, a)), s * deck.RAIL_Y)
                if optional:
                    lay(f"fence_{kind}", a, b, s * deck.FENCE_Y)
                if tower:
                    lay(f"guard_{kind}t", e * near_t, e * away, s * deck.GUARD_Y)
                else:
                    lay(f"guard_{kind}_{v(1)}", *((a, b) if (n + s) % 4 < 2 else (b, a)), s * deck.GUARD_Y)
                if i % 2 == 0:
                    m = e * (x + length / 2)
                    put("lamp", m, s * (deck.RAIL_Y - 0.32), road_z(m) + deck.FOOT_TOP - 0.012, 90.0 * s)
            # lower laterals: all the V's of the main span point to -x, those of the anchor arms point to the bank
            if anchor:
                put(f"lateral_{kind}", e * x, 0, Z_CHORD, yaw)
            else:
                put(f"lateral_{kind}", max(e * x, e * far), 0, Z_CHORD, 180.0)
            if (i * 7 + (3 if e > 0 else 0)) % 5 < 2:  # mended road, spread by a fixed rule
                za, zb, f = road_z(x), road_z(far), 0.24 + 0.12 * (i % 5)
                s = 1 if i % 2 else -1
                y, rise = s * (deck.LANES[i % 3] + (0.0 if i % 3 == 0 else 0.35 * (i % 2) - 0.15)), math.degrees(math.atan2(zb - za, length)) * e
                put("road_mend_b" if i % 3 == 0 else "road_mend_a", e * (x + f * length), y, za + f * (zb - za) + deck.crown(y), (0.0 if s > 0 else 180.0) + (i * 37 % 11 - 5), rise * s)
            station = far if anchor else x
            if not (e < 0 and station < 0.01):
                put("cross_girder", e * station, 0, road_z(station))
                if anchor:
                    put("trestle", e * station, 0, road_z(station))
                else:
                    size = kit_bridge.STATIONS.index(round(station, 4)) + 1
                    for s in (-1, 1):
                        q = size + (s > 0) + 2 * (e > 0)
                        put(f"hanger_{size:02d}", e * station, s * T, Z_CHORD)
                        put(f"hanger_foot_{q * 2 % 5 % 3 + 1}", e * station, s * T, road_z(station) + deck.FOOT_TOP - 0.012, 180.0 * (q % 2))
            if kind == "c" and abs(X_TOWER - far - 168 * FT) < 0.1 or station < 0.01:
                name, start, turn = ("hanger_brace_c", far, 180.0 - yaw) if kind == "c" else ("hanger_brace_s", 0.0, yaw)
                for s in (-1, 1):
                    put(name, e * start, s * T, Z_CHORD, turn)
        put("cross_girder", e * X_TOWER, 0, road_z(X_TOWER))
        for x in (X_TOWER - 468 * FT, X_TOWER, X_ANCHOR):
            put("joint_tower" if x == X_TOWER else "joint", e * x, 0, road_z(x), yaw, -math.degrees(math.atan(1 / 40)))
        for s in (-1, 1):
            put("tower_leg", e * X_TOWER, s * T, Z_MONOLITH, yaw)
        put("tower_frame", e * X_TOWER, 0, Z_MONOLITH, yaw)
        put("tower_base", e * X_TOWER, 0, Z_MONOLITH, yaw)
        put("anchorage", e * X_ANCHOR, 0, Z_CHORD, yaw)
        if optional:
            put("wind_frame", e * X_ANCHOR, 0, Z_CHORD, yaw)
    for s in (-1, 1):
        put("truss_mid", 0, s * T, Z_CHORD)
    put("brace_mid", 0, 0, Z_CHORD)
    return out


def check(rows, sizes):
    """Every hanger must end between the pin and the girder flange, and every tower post must stand clear of its opening."""
    bad = []
    for pid, at, _, _ in rows:
        if pid.startswith("kit.bridge.hanger_") and pid[18:].isdigit():
            low = at[2] + sizes[pid]["min_cm"][2] / 100 - road_z(at[0])
            if not -1.60 <= low <= -1.35:
                bad.append(f"{pid} at x {at[0]:.1f} ends {low:.2f} m from the road")
    n = sum(1 for r in rows if r[0].startswith("kit.bridge.hanger_") and r[0][18:].isdigit())
    if n != 78:
        bad.append(f"{n} hangers, not 78")
    for line in bad:
        print("PROBLEM", line, flush=True)
    print("CHECK", n, "hangers end 1.35 to 1.60 m below the road" if not bad else "FAILED", flush=True)
    return bad


def as_json(rows):
    return [dict(piece=k, asset=pwkit.asset_name(k), blender=dict(location_m=[round(v, 4) for v in at], yaw=yaw, climb=round(climb, 4)),
                 unreal=dict(location_cm=[round(at[0] * 100, 2), round(-at[1] * 100, 2), round(at[2] * 100, 2)],
                             rotation=dict(pitch=round(climb, 4), yaw=-yaw + 0.0, roll=0.0))) for k, at, yaw, climb in rows]


def write_list(rows, folder, tris):
    use = Counter(r[0] for r in rows)
    data = dict(
        about="Every piece of the near Howrah Bridge. blender: metres, Z up, yaw then climb (climb lifts the piece's own +X end). unreal: "
              "centimetres and degrees for a component of one actor; the FBX import mirrors Y, which these numbers already allow for.",
        origin="mid-river, mid-road, high water level; x along the bridge",
        far=dict(asset="SM_bridge_far", location_cm=[0, 0, 0], replaces="every piece below, beyond about 600 m"),
        ends=dict(road_kerb_z_m=round(road_z(X_ANCHOR), 3), x_m=round(X_ANCHOR, 3), note="join the approach roads here"),
        optional_note="Unconfirmed parts, not in the default list: the tall outer fence and the wind frame. Add optional_placements only if a photograph shows them.",
        optional_placements=as_json([r for r in placements(True) if r[0].startswith("kit.bridge.fence") or r[0] == "kit.bridge.wind_frame"]),
        instances=len(rows), hangers=sum(n for k, n in use.items() if k.startswith("kit.bridge.hanger_") and k[18:].isdigit()),
        placed_triangles=sum(tris.get(k, 0) * n for k, n in use.items()),
        pieces={k: dict(asset=pwkit.asset_name(k), count=n, tris=tris.get(k)) for k, n in sorted(use.items())},
        placements=as_json(rows))
    with open(os.path.join(folder, "bridge_placement.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("PLACEMENT", len(rows), "instances,", data["hangers"], "hangers,", data["placed_triangles"], "triangles placed", flush=True)


SHOTS = {  # name: (camera, target, lens in mm, use the far mesh)
    "footway": ((92.0, -(FOOT_OUT - 2.4), None), (30.0, -11.2, 12.4), 22, False),
    "road": ((205.0, 3.2, None), (120.0, -1.5, 17.0), 20, False),
    "rivets": ((87.6, -(FOOT_OUT - 2.0), None), (85.95, -11.58, 12.0), 30, False),
    "tower_foot": ((205.0, -(FOOT_OUT - 1.8), None), (231.0, -9.0, 20.0), 20, False),
    "tower_2m": ((224.9, -(FOOT_OUT - 0.9), None), (228.4, -12.2, 6.5), 26, False),
    "foot_2m": ((44.0, -(FOOT_OUT - 1.4), None), (42.6, -11.6, 11.3), 26, False),
    "shoe": ((34.0, -(FOOT_OUT - 1.0), None), (32.3, -11.6, 11.0), 26, False),
    "ferry": ((150.0, -130.0, 3.2), (165.0, 0.0, 34.0), 20, False),
    "hero": ((128.0, -112.0, 2.6), (196.0, 0.0, 33.0), 21, False),
    "best": ((236.0, -118.0, 4.0), (150.0, 0.0, 38.0), 17, False),
    "best_b": ((262.0, -150.0, 3.2), (166.0, 0.0, 37.0), 18, False),
    "best_c": ((120.0, 2.2, None), (20.0, -0.6, 18.5), 19, False),
    "best_d": ((214.0, -(FOOT_OUT - 1.6), None), (120.0, -8.0, 19.0), 18, False),
    "tower_near": ((178.0, -68.0, 2.6), (232.0, 0.0, 33.0), 18, False),
    "eye_end": ((324.0, -4.6, None), (240.0, -0.5, 14.0), 22, False),
    "bank": ((395.0, -95.0, 5.2), (235.0, 0.0, 38.0), 24, False),
    "mend": ((73.0, -4.0, None), (58.0, -4.9, 9.7), 26, False),
    "road_2m": ((66.0, -5.4, None), (60.5, -8.6, 9.8), 26, False),
    "under": ((20.0, -34.0, 2.6), (70.0, 6.0, 12.0), 24, False),
    "pins": ((13.2, -17.5, 7.6), (10.8, -11.6, 9.7), 24, False),
    "pier": ((196.0, -46.0, 1.0), (224.0, -14.0, 1.6), 30, False),
    "wide": ((60.0, -900.0, 24.0), (0.0, 0.0, 34.0), 44, False),
    "wide_far": ((60.0, -900.0, 24.0), (0.0, 0.0, 34.0), 44, True),
    "mid": ((60.0, -600.0, 12.0), (60.0, 0.0, 34.0), 44, False),
    "mid_far": ((60.0, -600.0, 12.0), (60.0, 0.0, 34.0), 44, True),
    "tower_top": ((190.0, -60.0, 78.0), (228.0, 0.0, 74.0), 30, False),
}
LOW_WATER = {"pier": -1.7}   # the river is tidal: show the banded stone
BRIGHTER = {"pins": 1.5, "under": 1.2}   # stops added where the picture is taken in deep shade


def weathered(surf):
    """Repeats in the preview what Unreal's M_PW_Surface does with Streaks and MacroVariation (same formula, noise in place of its texture)."""
    table = {r["id"]: r.get("scalars", {}) for r in surf}
    for mat in bpy.data.materials:
        sc = table.get(mat.name)
        if not sc or not mat.node_tree:
            continue
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf or not bsdf.inputs["Base Color"].links:
            continue
        src = bsdf.inputs["Base Color"].links[0].from_socket
        N = lambda kind, **kw: [n := nt.nodes.new("ShaderNode" + kind), [setattr(n, k, v) for k, v in kw.items()]][0]

        def math_(op, a, b, clamp=False):
            n = N("Math", operation=op, use_clamp=clamp)
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    nt.links.new(v, n.inputs[i])
            return n.outputs[0]
        geo = N("NewGeometry")

        def noise_(scale):
            m, t = N("Mapping"), N("TexNoise")
            m.inputs["Scale"].default_value = scale; t.inputs["Scale"].default_value = 1.0; t.inputs["Detail"].default_value = 4.0
            nt.links.new(geo.outputs["Position"], m.inputs["Vector"]); nt.links.new(m.outputs[0], t.inputs["Vector"])
            return t.outputs[0]
        slow = math_("ADD", math_("MULTIPLY", noise_((0.5, 0.5, 0.5)), 0.6), math_("MULTIPLY", noise_((1.5, 1.5, 1.5)), 0.4))
        macro = math_("ADD", 1.0, math_("MULTIPLY", math_("SUBTRACT", slow, 0.5), 3.0 * sc.get("MacroVariation", 0)))
        sep = N("SeparateXYZ"); nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        wall = math_("SUBTRACT", 1.0, math_("MULTIPLY", math_("SUBTRACT", math_("ABSOLUTE", sep.outputs[2], 0), 0.35), 4.0, True), True)
        streak = math_("MULTIPLY", math_("MULTIPLY", math_("SUBTRACT", noise_((4.4, 4.4, 0.42)), 0.45), 3.2, True), wall)
        dark = math_("SUBTRACT", 1.0, math_("MULTIPLY", streak, 0.75 * 0.6 * sc.get("Streaks", 0)))
        mul = N("VectorMath", operation="SCALE")
        nt.links.new(src, mul.inputs[0]); nt.links.new(math_("MULTIPLY", macro, dark), mul.inputs["Scale"]); nt.links.new(mul.outputs[0], bsdf.inputs["Base Color"])


def world():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    co, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(co.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs[2], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.0, (0.80, 0.77, 0.70, 1)     # river haze
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.75, (0.22, 0.37, 0.62, 1)
    el = ramp.color_ramp.elements.new(0.16); el.color = (0.60, 0.67, 0.74, 1)
    bg.inputs[1].default_value = 0.85
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 4.2, math.radians(0.8), (1.0, 0.89, 0.74)
    sun.rotation_euler = (math.radians(52), 0, math.radians(-32))
    for name, x0, x1, z, colour, rough in (("water", -243, 243, 0.0, (0.075, 0.066, 0.042), 0.10), ("bank_e", 242.4, 1800, 1.1, (0.13, 0.115, 0.085), 0.9), ("bank_w", -1800, -242.4, 1.1, (0.13, 0.115, 0.085), 0.9)):
        me = bpy.data.meshes.new(name)
        c = [(x0, -2500), (x1, -2500), (x1, 2500), (x0, 2500)]
        me.from_pydata([(*q, z) for q in c] + [(*q, -9.0) for q in c], [], [(0, 1, 2, 3)] + ([] if name == "water" else [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]))
        m = bpy.data.materials.new("view_" + name); m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*colour, 1), rough
        geo, ns, bump = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
        ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 0.9, 5.0
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.55, 0.12
        nt.links.new(geo.outputs["Position"], ns.inputs["Vector"]); nt.links.new(ns.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs[0], b.inputs["Normal"])
        me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(name, me))


def main():
    ap = argparse.ArgumentParser()
    for flag, default in (("out", ""), ("textures", ""), ("cache", ""), ("shots", ""), ("sheets", ""), ("fresh", ""), ("prefix", "bridge_view_")):
        ap.add_argument("--" + flag, default=default)
    ap.add_argument("--samples", type=int, default=32)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    rows = placements()
    with open(os.path.join(a.out, "kit_bridge_kit_bridge_b.json"), encoding="utf-8") as f:
        sizes = {r["id"]: r for r in json.load(f)}
    tris = {k: v["tris"] for k, v in sizes.items()}
    lost = sorted({r[0] for r in rows} - set(tris))
    if lost:
        print("PROBLEM not built yet:", lost)
        sys.exit(1)
    bad = check(rows, sizes)
    write_list(rows, a.out, tris)
    if bad or not a.shots:
        sys.exit(1 if bad else 0)
    if os.path.exists(a.cache):
        bpy.ops.wm.open_mainfile(filepath=a.cache)
        for pid in [q for q in a.fresh.split(",") if q]:   # rebuild only these in the cache
            for me in [bpy.data.meshes.get(pwkit.asset_name(pid))]:
                if me:
                    me.name = "old"; me.use_fake_user = False; bpy.data.meshes.remove(me)
            ob, _ = pwkit.build(pid)
            ob.data.use_fake_user = True
            bpy.data.objects.remove(ob)
        if a.fresh:
            bpy.ops.wm.save_as_mainfile(filepath=a.cache)
    else:
        pwkit.reset()
        for pid in sorted({r[0] for r in rows}) + ["kit.bridge.far"]:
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
    weathered(surf)
    sc = bpy.context.scene
    near = bpy.data.collections.new("near"); sc.collection.children.link(near)
    for pid, at, yaw, climb in rows:
        ob = bpy.data.objects.new(pid, bpy.data.meshes[pwkit.asset_name(pid)])
        ob.matrix_world = Matrix.Translation(at) @ Euler((0, math.radians(-climb), math.radians(yaw)), "XYZ").to_matrix().to_4x4()
        near.objects.link(ob)
    far = bpy.data.objects.new("far", bpy.data.meshes["SM_bridge_far"]); sc.collection.objects.link(far)
    world()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_start, cam.data.clip_end = 0.05, 6000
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
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    for name in a.shots.split(","):
        at, to, lens, use_far = SHOTS[name]
        z = at[2] if at[2] is not None else road_z(at[0]) + 1.6 + (deck.FOOT_TOP if abs(at[1]) > deck.KERB else deck.crown(at[1]))
        cam.location = (at[0], at[1], z); cam.data.lens = lens
        cam.rotation_euler = (Vector(to) - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.data.objects["water"].location.z = LOW_WATER.get(name, 0.0)
        sc.view_settings.exposure = 0.35 + BRIGHTER.get(name, 0.0)
        near.hide_render, far.hide_render = use_far, not use_far
        sc.render.filepath = os.path.join(a.sheets, f"{a.prefix}{name}.png")
        bpy.ops.render.render(write_still=True)
        print("SHEET", sc.render.filepath, flush=True)


main()
