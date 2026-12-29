"""Assembles one four-storey corner house from the north facade kit and photographs it. Registers no pieces.

  blender -b -t 2 --factory-startup --python kit_northfacade_house.py -- build  <scene.blend> <placements.json> <piece cache.blend> [pieces to model again]
      (stops after 80 seconds with the pieces so far in the cache and prints MORE; run it again until it prints HOUSE)
  blender -b -t 2 --factory-startup --python kit_northfacade_house.py -- render <scene.blend> <textures> <out prefix> eye,far,close [samples]

The placement list is what a game-side layout would hold: piece id, position in metres, yaw in degrees, scale. Rows marked "context" are
neighbours and street dressing for the pictures only."""
import json
import math
import os
import sys
import time

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pwkit  # noqa: E402

ROWS, BLOCKS = [], []
N = "kit.northfacade."


def put(pid, x, y, z, yaw=0.0, scale=(1, 1, 1), side=False, context=False, skin=None):
    """side=True: x runs along the side street wall from the corner, y is the distance behind its face."""
    from kit_northfacade_d import TURN
    if side:
        v = Matrix.Rotation(math.radians(TURN), 4, "Z") @ Vector((x, y, z))
        x, y, z, yaw = v.x, v.y, v.z, yaw + TURN
    ROWS.append(dict(piece=pid if pid.startswith("kit.") else N + pid, at=[round(x, 4), round(y, 4), round(z, 4)], yaw=round(yaw, 3), scale=list(scale), context=context, **(dict(skin=skin) if skin else {})))


def run(pid, x0, x1, z, side=False, unit=2.0, y=0.0):
    """Fills a length with whole tiles, stretched or squeezed by at most about 15 percent."""
    n = max(1, round((x1 - x0) / unit))
    w = (x1 - x0) / n
    for i in range(n):
        put(pid, x0 + w * (i + 0.5), y, z, scale=(w / unit, 1, 1), side=side)


def house():
    from kit_northfacade_d import DOOR, F1, F2, F3, FRONT, FRONT_OPENINGS, GATE, ROOF, SIDE, SIDE_OPENINGS, TURN
    put("house_shell_front", 0, 0, 0)
    put("house_shell_side", 0, 0, 0, side=True)
    put("house_shell_rest", 0, 0, 0)
    for name, x, z, _a in FRONT_OPENINGS:
        put(name, x, 0, z)
    for name, x, z, _a in SIDE_OPENINGS:
        put(name, x, 0, z, side=True)
    # Arcade
    for x in (-6.10, -3.70):
        put("arcade_arch_240", x, 0, 2.65)
    put("arcade_column", -4.90, 0.23, 0.30)
    put("arcade_pier", -7.03, 0.23, 0.30)
    put("arcade_pier", -2.50, 0.23, 0.30)
    put("kit.facade.shutter_closed_b", -5.91, 1.90, 0.30)
    # Ledge, steps, door, gate
    put("rowak_end_left", -1.62, 0, 0)
    put("rowak_end_right", -0.70, 0, 0)
    put("rowak_steps", DOOR, 0, 0, side=True)
    put("kit.facade.house_door_double", DOOR, 0.10, 0.45, side=True)
    put("collapsible_gate_closed", GATE, 0.10, 0.16, side=True)
    # Balconies
    put("veranda_left_200", -5.90, 0, F1)
    put("veranda_right_200", -3.90, 0, F1)
    put("balcony_cast_iron", -1.38, 0, F2)
    put("balcony_rusted_repaired", -3.75, 0, F3)
    put("balcony_enclosed_louvred", 1.50, 0, F1, side=True)
    put("balcony_masonry", 1.50, 0, F3, side=True)
    # Storey bands, quoins, cornice, parapets
    for z in (F1, F2, F3):
        run("kit.facade.floor_band_200", -2.4 if z == F1 else -FRONT, -0.45, z - 0.16)
        run("kit.facade.floor_band_200", 0.45, SIDE, z - 0.16, side=True)
    for i in range(22):
        put("quoin_75_060", 0, 0, i * 0.623, scale=(1, 1, 1.038))
    put("cornice_dentil_corner_75", 0, 0, ROOF - 0.42)
    run("cornice_dentil_200", -FRONT, -0.5, ROOF - 0.42)
    run("cornice_dentil_200", 0.5, SIDE, ROOF - 0.42, side=True)
    put("parapet_balustrade_corner_75", 0, 0, ROOF)
    run("parapet_balustrade_200", -FRONT + 0.28, -0.5, ROOF)
    put("parapet_balustrade_end_left", -FRONT, 0, ROOF)
    run("parapet_pierced_200", 0.5, SIDE - 0.28, ROOF, side=True)
    put("parapet_pierced_end_right", SIDE, 0, ROOF, side=True)
    # Services
    put("ac_split_outdoor", -2.47, 0, F3 - 0.13)             # between balcony and box grille; its pipes enter below the sill
    put("ac_split_outdoor", 4.73, 0, F1 + 0.02, side=True)
    put("dish_aerial", -5.02, 0, ROOF + 0.50)
    for z in (0.75, 3.75, 6.75, 9.75):
        put("kit.facade.drain_pipe_300", 5.50, 0, z, side=True)
    put("kit.facade.drain_pipe_foot", 5.50, 0, 0, side=True)
    put("kit.facade.meter_board", 2.62, 0, 1.45, side=True)
    # Roof
    put("kit.facade.roof_stair_room", -5.4, 4.2, ROOF)
    put("roof_shed", -2.6, 4.1, ROOF, yaw=8)
    put("tank_poly_1000", -1.15, 1.55, ROOF, yaw=12)
    put("tank_riveted_steel", -4.0, 1.6, ROOF, yaw=-4)
    put("kit.facade.roof_aerial", -6.7, 1.2, ROOF)


FITS = dict(fan=("window_half_louvre_fan", 0.55), window=("window_broken_mended", 0.75), tall=("window_louvred_tall", 0.0), paired=("window_paired_arched", 0.50),
            stair=("window_stair_small", 0.90), slide=("window_modern_sliding", 0.75), brick=("window_bricked_up", 0.75))


def terrace(x0, y0, yaw, z0, rows, skin, ground, top="cornice_chajja_200", parapet=None):
    """A stand-in house for the pictures: bays run along +X of its own frame from the left end; rows go from the first floor up."""
    turn = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    n = len(rows[0])

    def at(pid, x, y, z, **more):
        v = turn @ Vector((x, y, z))
        put(pid, v.x, v.y, v.z, yaw=yaw, context=True, **more)
    for i in range(n):
        x = 1.2 + 2.4 * i
        at("wall_bay_240_blank", x, 0, z0 - 3.35, skin=skin)
        at("kit.facade." + ground[i % len(ground)], x, 0, 0.05)
        if ground[i % len(ground)].startswith("shutter"):
            at("kit.facade.sign_board_144" if i % 2 else "kit.facade.awning_canvas_220", x, 0, 2.55 if i % 2 else 0.0)
        for j, row in enumerate(rows):
            name, z = row[i], z0 + 3.35 * j
            at("wall_bay_240_" + (name if name not in ("slide", "brick") else "window"), x, 0, z, skin=skin)
            at(FITS[name][0], x, 0, z + FITS[name][1])
            if name == "tall":
                at(("balcony_plain_slab", "balcony_cast_iron", "balcony_masonry")[(i + j) % 3], x, 0, z)
        head = z0 + 3.35 * len(rows)
        at(top, x, 0, head, scale=(1.2, 1, 1))
        if parapet:
            at(parapet, x, 0, head + (0.45 if "dentil" in top else 0.5 if "bracket" in top else 0.2), scale=(1.2, 1, 1))
    BLOCKS.append((turn, 2.4 * n, z0 + 3.35 * len(rows)))


def neighbours():
    terrace(-23.35, 0.0, 0, 3.5, [["slide", "tall", "fan"], ["fan", "tall", "stair"], ["window", "slide", "slide"]], "wall_dusty_blue", ["shutter_closed_a", "shutter_half_open", "house_door_double"], "cornice_dentil_200", "parapet_balustrade_200")
    terrace(-33.1, 0.15, 0, 3.4, [["fan", "slide", "tall", "window"], ["brick", "slide", "tall", "fan"]], "wall_pink", ["shutter_closed_b", "house_door_single"], "cornice_bracketed_200")
    terrace(-9.6, 19.5, 0, 3.5, [["tall", "fan", "slide", "tall"], ["tall", "paired", "slide", "stair"], ["slide", "tall", "window", "fan"]], "wall_sage", ["shutter_closed_a", "house_door_double"], "cornice_dentil_200", "parapet_pierced_200")
    terrace(5.45, 15.6, -90, 3.6, [["fan", "tall", "slide"], ["slide", "tall", "stair"]], "wall_butter", ["shutter_closed_b", "house_door_double"], "cornice_bracketed_200", "parapet_balustrade_200")
    terrace(13.6, 0.2, 0, 3.5, [["slide", "tall", "fan", "tall"], ["fan", "tall", "slide", "brick"], ["fan", "stair", "slide", "tall"]], "wall_pink", ["shutter_closed_a", "house_door_single"], "cornice_dentil_200")
    put("kit.street.lamp_post", -15.4, -1.05, 0, context=True)
    put("kit.street.vendor_cart", -11.6, -1.75, 0, yaw=4, context=True)
    put("kit.street.pole_power", 5.05, 12.6, 0, yaw=90, context=True)
    c = dict(context=True)
    z0 = 3.6
    left = ["fan", "window", "tall"], ["window", "paired", "fan"], ["window", "stair", "window"]
    fits = dict(fan=("window_half_louvre_fan", 0.55), window=("window_broken_mended", 0.75), tall=("window_louvred_tall", 0.0), paired=("window_paired_arched", 0.50), stair=("window_stair_small", 0.90))
    for j, row in enumerate(left[:2]):
        for i, name in enumerate(row):
            x, z = -7.30 - 1.25 - 2.4 * i, z0 + 3.35 * j
            put("wall_bay_240_" + name, x, 0.12, z, **c)
            w, sill = fits[name]
            put("window_bricked_up" if (i, j) == (0, 1) and name == "window" else "window_modern_sliding" if name == "window" and j else w, x, 0.12, z + sill, **c)
            if name == "tall":
                put("balcony_plain_slab", x, 0.12, z, **c)
    for i in range(3):
        x = -7.30 - 1.25 - 2.4 * i
        put("wall_bay_240_blank", x, 0.12, 0.25, **c)
        put(("kit.facade.shutter_closed_a", "kit.facade.house_door_single", "kit.facade.shutter_closed_b")[i], x, 0.12, 0.05 if i != 1 else 0.15, **c)
        put("cornice_bracketed_200", x, 0.12, z0 + 6.7, scale=(1.2, 1, 1), **c)
        put("parapet_pierced_200", x, 0.12, z0 + 7.2, scale=(1.2, 1, 1), **c)
    for j in range(3):                                        # beyond the house on the side street
        for i, name in enumerate(("fan", "tall", "window")):
            s, z = 5.70 + 1.25 + 2.4 * i, 0.4 + 3.35 * j
            put("wall_bay_240_" + (name if j else "blank"), s, 0.05, z, side=True, **c)
            if j:
                w, sill = fits[name]
                put("window_modern_sliding" if name == "window" else w, s, 0.05, z + sill, side=True, **c)
                if name == "tall":
                    put("balcony_masonry" if j == 1 else "balcony_plain_slab", s, 0.05, z, side=True, **c)
            else:
                put("kit.facade.shutter_closed_a" if i != 1 else "kit.facade.house_door_double", s, 0.05, 0.1, side=True, **c)
            if j == 2:
                put("cornice_chajja_200", s, 0.05, z + 3.35, scale=(1.2, 1, 1), side=True, **c)
    for j in range(3):                                        # across the side street
        for i, name in enumerate(("window", "fan", "stair")):
            z = 0.3 + 3.35 * j
            for x, y, yaw in ((5.60, 6.25 - 2.4 * i, -90), (6.82 + 2.4 * i, 0.30, 0)):
                put("wall_bay_240_" + (name if j else "blank"), x, y, z, yaw=yaw, **c)
                if j:
                    w, sill = fits[name]
                    put("window_modern_sliding" if name == "window" else w, x, y, z + sill, yaw=yaw, **c)
                else:
                    put("kit.facade.shutter_closed_b", x, y, 0.05, yaw=yaw, **c)
                if j == 2:
                    put("cornice_chajja_200", x, y, z + 3.35, yaw=yaw, scale=(1.2, 1, 1), **c)
    put("scaffold_bay_240", 9.35, 0.05, 0.0, side=True, **c)
    put("scaffold_bay_240", 9.35, 0.05, 3.6, side=True, **c)
    put("scaffold_end", 10.55, 0.05, 0.0, side=True, **c)
    put("kit.street.pole_power", -8.7, -1.15, 0, yaw=0, **c)
    put("kit.street.bicycle", -1.35, -0.92, 0.02, yaw=3, **c)
    put("kit.street.goods_sack_stack", -5.1, 1.45, 0.30, yaw=15, **c)
    put("kit.street.bench_street", -6.35, 0.95, 0.30, yaw=0, **c)


def ground_and_wires():
    p = pwkit.Part("context_ground", seed=5)
    from mathutils import noise

    def road(u, v):
        x, y = -40 + 60 * u, -9.0 + 7.75 * v
        return x, y, -0.02 + 0.05 * (1 - ((y + 4.6) / 3.6) ** 2) + 0.012 * noise.noise((x * 0.7, y * 0.7, 3)) + 0.004 * noise.noise((x * 4, y * 4, 1))
    p.sheet(road, 220, 60, "asphalt", (60, 7.75))
    p.box((-40, -1.12, -0.3), (1.05, 0.5, 0.0), "footpath", bevel=0.0)
    p.box((-40, -1.27, -0.3), (1.10, -1.12, 0.012), "street_stone", bevel=0.012, segments=3, grain="x")
    p.box((-45, -1.26, -0.30), (45, 45, -0.045), "asphalt", bevel=0.0)
    p.box((-45, -45, -0.4), (45, -8.9, -0.05), "footpath", bevel=0.0)
    q = p.box((0.02, -0.55, -0.2), (13, 0.3, -0.012), "footpath", bevel=0.006)
    q.data.transform(Matrix.Rotation(math.radians(105), 4, "Z"))
    p.box((-16, 0.42, 0.0), (-7.32, 7, 10.2), "brick", bevel=0.0)
    q = p.box((5.75, 0.40, 0.0), (13.2, 6, 10.3), "brick", bevel=0.0)
    q.data.transform(Matrix.Rotation(math.radians(105), 4, "Z"))
    p.box((5.92, 0.6, 0.0), (12, 7.6, 10.4), "brick", bevel=0.0)
    ends = [(-8.7, -1.15, 8.1), (-2.3, -0.20, 6.9), (-7.1, -0.12, 9.9), (16.0, -1.4, 8.0), (16.0, -1.3, 7.4), (-30, -1.2, 8.2), (-30, -1.1, 7.6)]
    for a, b, sag, r in ((0, 1, 0.35, 0.007), (0, 2, 0.12, 0.007), (0, 3, 1.1, 0.010), (0, 4, 1.3, 0.008), (0, 3, 1.35, 0.006), (0, 5, 0.9, 0.010), (0, 6, 1.1, 0.008), (0, 3, 0.95, 0.006)):
        A, B = Vector(ends[a]), Vector(ends[b])
        off = p.rng.uniform(-0.25, 0.15)
        p.tube([tuple(A.lerp(B, t) + Vector((0, 0, off * (1 - t) - sag * 4 * t * (1 - t)))) for t in [i / 30 for i in range(31)]], r, "wire_black", sides=6)
    for turn, width, height in BLOCKS:                        # bodies behind the stand-in fronts
        p.box((0.02, 0.29, 0.0), (width - 0.02, 6.0, height), "brick", bevel=0.0).data.transform(turn)
    return p.join()


def keep(cache):
    bpy.ops.wm.save_as_mainfile(filepath=cache + ".new", copy=True)
    os.replace(cache + ".new", cache)


def build(blend, listing, cache, again=()):
    pwkit.reset()
    import kit_northfacade  # noqa: F401
    import kit_facade  # noqa: F401
    import kit_street  # noqa: F401
    house()
    neighbours()
    for name in ("kit_street_b", "kit_street_c", "kit_street_d"):
        __import__(name)
    base = bpy.context.scene.collection
    if os.path.exists(cache):
        with bpy.data.libraries.load(cache, link=False) as (src, dst):
            dst.meshes = [m for m in src.meshes if m not in {pwkit.asset_name(N + a) for a in again}]
        for m in list(bpy.data.materials):                    # slots arrive once per cached mesh: merge by name
            first = bpy.data.materials.get(m.name.split(".")[0])
            if first and first is not m:
                m.user_remap(first)
                bpy.data.materials.remove(m)
    meshes, tris, start = {}, {}, time.time()
    for pid in dict.fromkeys(r["piece"] for r in ROWS):
        me = bpy.data.meshes.get(pwkit.asset_name(pid))
        if me is None:
            if time.time() - start > 80:
                keep(cache)
                print("MORE", len(meshes), flush=True)
                return
            ob, _facts = pwkit.build(pid)
            me = ob.data
            me.use_fake_user = True
            base.objects.unlink(ob)
            bpy.data.objects.remove(ob)
        meshes[pid], tris[pid] = me, sum(len(q.vertices) - 2 for q in me.polygons)
    keep(cache)
    skins = {}
    for r in ROWS:
        me = meshes[r["piece"]]
        if "skin" in r:                                       # neighbours painted another colour
            key = (r["piece"], r["skin"])
            if key not in skins:
                skins[key] = me.copy()
                for i, m in enumerate(skins[key].materials):
                    if m.name == "wall_cream":
                        skins[key].materials[i] = pwkit.slot(r["skin"])
            me = skins[key]
        ob = bpy.data.objects.new(r["piece"], me)
        base.objects.link(ob)
        ob.location, ob.rotation_euler, ob.scale = r["at"], (0, 0, math.radians(r["yaw"])), r["scale"]
    ground_and_wires()
    mine = [r for r in ROWS if not r["context"]]
    total = sum(tris[r["piece"]] for r in mine)
    with open(listing, "w", encoding="utf-8") as f:
        json.dump(dict(note="metres, Z up, front -Y, yaw anticlockwise in degrees seen from above (Blender axes); origin is the street corner of the house at footpath level",
                       footprint_m=[[round(c, 3) for c in q] for q in sys.modules["kit_northfacade_d"].CORNERS], instances=len(mine), triangles=total, unique_pieces=len({r["piece"] for r in mine}), pieces=ROWS), f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print(f"HOUSE instances={len(mine)} unique={len({r['piece'] for r in mine})} triangles={total} all_rows={len(ROWS)}", flush=True)


VIEWS = {                                                     # camera, target, lens
    "eye": ((3.05, -5.75, 1.60), (-1.75, 0.0, 5.35), 17.0),
    "arcade": ((-2.6, -5.4, 1.60), (-4.6, 0.6, 2.35), 24.0),
    "close": ((1.0, -2.9, 1.60), (-1.55, 0.0, 1.95), 26.0),
    "side": ((4.9, -0.6, 1.60), (0.0, 2.7, 3.6), 18.0),
    "far": ((21.0, -31.0, 1.60), (-2.6, 1.0, 7.0), 42.0),
    "roof": ((7.5, -10.5, 20.0), (-2.9, 2.0, 13.4), 34.0),
    "up": ((-0.2, -3.6, 1.60), (-3.3, 0.0, 7.6), 24.0),
}


def render(blend, textures, prefix, views, samples):
    bpy.ops.wm.open_mainfile(filepath=blend)
    with open(os.path.join(HERE, "build_kit.py"), encoding="utf-8") as f:
        text = f.read().rsplit("main()", 1)[0]
    ns = {"__file__": os.path.join(HERE, "build_kit.py"), "__name__": "sheet_tools"}
    exec(compile(text, "build_kit.py", "exec"), ns)
    import glob
    rows = []
    for path in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)["surfaces"]
    known = {r["id"] for r in rows}
    for m in bpy.data.materials:
        if m.name not in known:
            print("PROBLEM slot without a surface row:", m.name, flush=True)
    ns["paint_preview_materials"](textures, rows)
    sc = bpy.context.scene
    for path in {i.filepath for i in bpy.data.images if i.size[0] > 1024}:   # keep the shared card free
        for im in [i for i in bpy.data.images if i.filepath == path]:
            im.scale(1024, 1024)
    w = bpy.data.worlds.new("sky")
    sc.world = w
    nt = w.node_tree or (setattr(w, "use_nodes", True) or w.node_tree)
    bg = nt.nodes["Background"]
    co, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(co.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (0.80, 0.82, 0.82, 1), (0.30, 0.47, 0.78, 1)
    ramp.color_ramp.elements[1].position = 0.7
    bg.inputs[1].default_value = 0.85
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 5.2, math.radians(0.9), (1.0, 0.91, 0.78)
    sun.rotation_euler = Vector((0.62, 0.55, -0.85)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", samples, True
    sc.cycles.max_bounces = 6
    sc.render.use_persistent_data = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                sc.cycles.device = "GPU"
                break
        except Exception:
            continue
    sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", 0.75
    for name in views:
        at, to, lens = VIEWS[name]
        cam.location = at
        d = Vector(to) - Vector(at)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        portrait = name in ("eye", "up", "side")
        sc.render.resolution_x, sc.render.resolution_y = (1200, 1500) if portrait else (1700, 1100)
        sc.render.filepath = f"{prefix}{name}.png"
        bpy.ops.render.render(write_still=True)
        print("VIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    if args[0] == "build":
        build(args[1], args[2], args[3], args[4].split(",") if len(args) > 4 else ())
    else:
        render(args[1], args[2], args[3], args[4].split(","), int(args[5]) if len(args) > 5 else 32)
