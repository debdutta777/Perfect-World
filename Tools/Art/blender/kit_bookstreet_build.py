"""Builds the book street: writes the meshes and the placement lists, then takes test pictures of the whole street.

  blender -b -t 2 --factory-startup --python kit_bookstreet_build.py -- [--no-export] [--views target,stalls | none] [--samples 32] [--check] [--night]

Meshes: <out>/SM_bookstreet_<piece>.fbx (shared pieces), ..._<piece>_far.fbx, ..._<house>_<section>.fbx, ..._<house>_far.fbx.
Lists: ../bookstreet/street.json, college.json, gallery.json, quoins.json, arcade.json, in game axes: X east, Y south, centimetres, yaw as Unreal.
--check paints faces seen from behind and slots without a row magenta. Exit code 1 on a missing slot row or a tilted piece."""
import argparse
import glob
import json
import math
import os
import sys
import traceback

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import pwkit  # noqa: E402
import kit_landmark_lib as lib  # noqa: E402
import kit_bookstreet_college as college  # noqa: E402
import kit_bookstreet_mansions as mansions  # noqa: E402
import kit_bookstreet_stall as st  # noqa: E402
import kit_bookstreet_street as street  # noqa: E402
import view_renew_looks as looks  # noqa: E402

SIGNS = "D:/PWWork/artlab/bookstreet/signs/"
HOUSES = dict(college=college.build, gallery=mansions.build_gallery, quoins=mansions.build_quoins, arcade=mansions.build_arcade)
SHOW_TO_M = dict(book=45, lamp=60, glass=60, sign=140, garden=140, awning=140, stall=140, ground=400)       # from there on the far version stands alone


def rows():
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for r in data["surfaces"]:
            out[r["id"]] = r
    return out


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def game(m):
    loc, rot, sc = m.decompose()
    e = rot.to_euler("XYZ")
    if abs(e.x) > 1e-3 or abs(e.y) > 1e-3 or min(sc) <= 0:
        raise ValueError("tilted or mirrored piece")
    return [round(loc.x * 100, 1), round(-loc.y * 100, 1), round(loc.z * 100, 1), round(-math.degrees(e.z), 2) + 0.0] + ([] if max(abs(s - 1) for s in sc) < 1e-4 else [round(s, 4) for s in sc])


# ------------------------------------------------------------ simple boxes for walking against
def house_boxes(name):
    """[x0, y0, z0, x1, y1, z1, yaw] in metres of the house's own axes, front to -Y."""
    if name == "college":
        out, R = [], college.RING
        for i, (depth, top) in enumerate(((3.9, 17.2), *[(.6, 17.2)] * 7)):
            p, q = R[i], R[(i + 1) % 8]
            out.append(dict(edge=[[round(v, 2) for v in p], [round(v, 2) for v in q]], depth=depth, low=0 if i else 5.6, high=top))
        out.append(dict(edge=[[round(v, 2) for v in R[0]], [round(v, 2) for v in R[1]]], depth=3.75, low=0, high=.45, note="raised floor of the arcade; steps before the three middle doors"))
        out.append(dict(note="arcade piers: 1.09 m wide, 0.55 m deep, 3.45 m apart from 0.9 m on, six bays at each end; the wall behind stands 3.7 m from the front line", low=0, high=6.2))
        return out
    w = mansions.WIDTH[name]
    out = [dict(box=[0, 0 if name != "arcade" else 2.6, 0, w, 12, 12.6]), dict(box=[0, 0, 4.0, w, 12, 12.6])]
    if name == "gallery":
        out += [dict(box=[round(.12 + (w - .24) * i / 6 - .1, 2), -2.41, 0, round(.12 + (w - .24) * i / 6 + .1, 2), -2.21, 4]) for i in range(7)] + [dict(box=[0, -2.45, 4.0, w, 0, 4.2])]
    if name == "arcade":
        out += [dict(box=[a, 0, 0, b, .5, 4.0]) for a, b in ((0, .67), (3.23, 3.97), (6.53, 7.27), (9.83, 10.5))] + [dict(box=[0, -2.45, 4.0, w, 0, 4.2])]
    return out


STALL_BOXES = dict(open=[[-1.72, -.95, 0, 1.72, -.35, .92], [-1.80, -.9, 0, -1.45, .9, 2.56], [1.45, -.9, 0, 1.80, .9, 2.56], [-1.72, .45, 0, 1.72, .9, 2.56], [-2.1, -1.2, 2.56, 2.1, 1.2, 3.0]],
                   closed=[[-1.80, -.95, 0, 1.80, .9, 2.56], [-2.1, -1.2, 2.56, 2.1, 1.2, 3.0]], note="the narrow stall: the same with x times 0.45")


# ------------------------------------------------------------ building
class Lot:
    def __init__(self):
        self.pieces, self.houses, self.far, self.bad, self.report = {}, {}, {}, [], {}

    def piece(self, n):
        if n not in self.pieces:
            m = lib.Mesh()
            lib.PARTS[n](m)
            self.pieces[n] = m.object(f"SM_bookstreet_{n}")
        return self.pieces[n]


def list_pieces(lot, work):
    placed = {}
    for n, m, group in work.items:
        try:
            placed.setdefault(n, dict(group=group, at=[]))["at"].append(game(m))
        except ValueError as e:
            lot.bad.append(f"{work.name}/{n}: {e}")
    return [dict(asset=f"SM_bookstreet_{n}", far=f"SM_bookstreet_{n}_far" if n in lib.FAR else None, group=p["group"], show_to_m=SHOW_TO_M.get(p["group"], 160), tris=tris(lot.piece(n).data), at=p["at"]) for n, p in sorted(placed.items())]


def lights(work):
    return [dict(kind=q["kind"], group=q["group"], at_cm=[round(q["at"][0] * 100, 1), round(-q["at"][1] * 100, 1), round(q["at"][2] * 100, 1)], aim=[round(q["aim"][0], 3), round(-q["aim"][1], 3), round(q["aim"][2], 3)],
                 lumens=q["lumens"], kelvin=q["kelvin"], cone=q["cone"], reach_m=q["reach_m"]) for q in work.lights]


def build_all(known):
    lot = Lot()
    for name, fn in HOUSES.items():
        work = lib.Work(name); fn(work)
        near = [(s, m.object(f"SM_bookstreet_{name}_{s}")) for s, m in work.sections.items() if m.f]
        fw = lib.Work(name, far=True); fn(fw)
        far = fw.sections["far"].object(f"SM_bookstreet_{name}_far", 30)
        lot.houses[name] = (work, [o for _, o in near]); lot.far[name] = far
        listed = list_pieces(lot, work)
        own = sum(tris(o.data) for _, o in near)
        lot.report[name] = dict(house=name, sections=[dict(asset=o.name, tris=tris(o.data), slots=[m.name for m in o.data.materials]) for _, o in near], far=dict(asset=far.name, tris=tris(far.data), from_m=140),
                                tris=dict(own=own, placed=sum(p["tris"] * len(p["at"]) for p in listed)), pieces=listed, lights=lights(work), collision=house_boxes(name))
        if name == "college":
            lot.report[name].update(tile=college.TILE, replaces_hash=college.HASH, pivot_game_cm=[round(v * 100, 1) for v in college.PIVOT], yaw=0)
    work = lib.Work("street"); street.build(work)
    lot.houses["street"] = (work, [])
    listed = list_pieces(lot, work)
    stalls = [dict(at=game(Matrix.Translation((*street.local(s, t), street.PATH)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")), bays=bays, open=bool(o))
              for table, t, yaw in ((street.STALLS_WEST, 20.7, street.TO_EAST), (street.STALLS_EAST, -3.0, street.TO_WEST)) for s, bays, o in table]
    others = {}
    for pid, s, t, z, yaw in street.EXTRA:
        others.setdefault(pid, []).append(game(Matrix.Translation((*street.local(s, t), z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")))
    lot.report["street"] = dict(tile=college.TILE, also_tile="t29_22", pivot_game_cm=[round(v * 100, 1) for v in street.PIVOT], yaw=0,
                                section_t_m=dict(road=street.ROAD, tracks=street.TRACKS, east_stalls=[-3.9, -2.1], west_stalls=[19.8, 21.6]),
                                houses=[dict(house=n, at=[round(x * 100, 1), round(-y * 100, 1), z * 100, round(-yaw, 2)], wall=w, stands_for=q) for n, x, y, z, yaw, w, q in street.row_places()] + [dict(house="college", at=[round(street.college_place()[0] * 100, 1), round(-street.college_place()[1] * 100, 1), street.PATH * 100, 0], wall=None, stands_for=college.HASH)],
                                stalls=stalls, stall_collision_m=STALL_BOXES, tris=dict(placed=sum(p["tris"] * len(p["at"]) for p in listed)), pieces=listed, other_families=others, lights=lights(work))
    for ob in list(lot.pieces.values()) + list(lot.far.values()) + [o for _, s in lot.houses.values() for o in s]:
        lot.bad += [f"{ob.name}: no surface row for {m.name}" for m in ob.data.materials if m.name not in known]
    return lot


def export(lot, out):
    folder = os.path.join(HERE, "..", "bookstreet")
    os.makedirs(folder, exist_ok=True)
    for name, data in lot.report.items():
        with open(os.path.join(folder, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, separators=(",", ":")).replace('{"asset"', '\n{"asset"').replace('{"kind"', '\n{"kind"').replace('{"house"', '\n{"house"') + "\n")
    todo = [o for _, s in lot.houses.values() for o in s] + list(lot.far.values()) + list(lot.pieces.values())
    for n in lot.pieces:
        if n in lib.FAR:
            m = lib.Mesh(True)
            lib.FAR[n](m)
            todo.append(m.object(f"SM_bookstreet_{n}_far", 30))
    for ob in todo:
        pwkit.export_fbx(ob, out)
    print("EXPORTED", len(todo), out, flush=True)


# ------------------------------------------------------------ the picture
GUESTS = {}


def guest(pid):
    """A finished piece of another family: its FBX when there is one, else built by its own kit."""
    if pid in GUESTS:
        return GUESTS[pid]
    family = pid.split(".")[1]
    path = f"D:/PWWork/artlab/fbx/{family}/{pwkit.asset_name(pid)}.fbx"
    if os.path.exists(path):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=path)
        obs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
        me = obs[0].data
        me.transform(obs[0].matrix_world)
        for o in [o for o in bpy.data.objects if o not in before]:
            bpy.data.objects.remove(o)
    else:
        __import__(dict(renewstreet="kit_renewstreet", renewtrees="kit_renewtrees", transit="kit_transit_d")[family])
        ob, _ = pwkit.build(pid)
        me = ob.data
        bpy.data.objects.remove(ob)
    GUESTS[pid] = me
    return me


def show(me, m, swap=None):
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = m
    for s in ob.material_slots:
        base = s.material.name.split(".")[0]
        if swap and base in swap:
            new = swap[base]
            s.link = "OBJECT"
            s.material = new if not isinstance(new, str) else pwkit.slot(new)
    return ob


def lettering(png, x0, x1, z0, z1):
    """A review picture of the words on a sign_face, whose UVs are metres on the panel."""
    name = "scene_sign_" + png
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
        uv, mp, im = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexImage")
        im.image, im.extension = bpy.data.images.load(SIGNS + png + ".png", check_existing=True), "EXTEND"
        mp.vector_type = "POINT"
        mp.inputs["Scale"].default_value = (1 / (x1 - x0), 1 / (z1 - z0), 1)
        mp.inputs["Location"].default_value = (-x0 / (x1 - x0), -z0 / (z1 - z0), 0)
        nt.links.new(uv.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = .45
    return m


def assemble(lot, known):
    sc = bpy.context.scene
    for ob in list(sc.collection.objects):
        sc.collection.objects.unlink(ob)
    middle = math.dist(college.RING[0], college.RING[1]) / 2
    face = dict(college=lettering("college", middle - 1.85, middle + 1.85, 5.08, 5.64), gallery=lettering("shop_0", -1.6, 1.6, 2.51, 2.87), quoins=lettering("shop_1", -1.6, 1.6, 2.51, 2.87), arcade=lettering("shop_0", -1.6, 1.6, 2.51, 2.87))
    stalls = [lettering(f"stall_{i}", -.57, .57, .045, .395) for i in range(5)]
    count = [0]

    def lay(name, at, wall=None):
        work, sections = lot.houses[name]
        swap = {"sign_face": face.get(name)} if name in face else {}
        if wall:
            swap["bookstreet_lime_warm"] = wall
        for ob in sections:
            show(ob.data, at, swap)
        for n, m, _ in work.items:
            more = swap
            if n == "stall_sign":
                more = {"sign_face": stalls[count[0] % 5]}
                count[0] += 1
            elif n == "info_post":
                more = {"sign_face": "renew_glass_dark" if "renew_glass_dark" in known else "renew_iron_paint"}
            show(lot.piece(n).data, at @ m, more)
    place = lambda x, y, z, yaw: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    lay("street", Matrix.Identity(4))
    lay("college", place(*street.college_place(), 0))
    for n, x, y, z, yaw, wall, _ in street.row_places():
        lay(n, place(x, y, z, yaw), wall)
    for pid, s, t, z, yaw in street.EXTRA:
        show(guest(pid), place(*street.local(s, t), z, yaw))
    with open(os.path.join(HERE, "..", "surfaces_bookstreet.json"), encoding="utf-8") as f:
        livery = json.load(f)["tram_livery"]["slots"]
    show(guest("kit.transit.tram_static"), place(*street.local(*street.TRAM), 0, street.TO_WEST + 180), livery)
    # beyond the two blocks: far houses and trees so that the street does not end in the sky. For the picture only.
    for i, s in enumerate((118.0, 131.5, 141.0, 152.0, 165.0, 178.0, 192.0)):
        n = ("arcade", "quoins", "gallery")[i % 3]
        show(lot.far[n].data, place(*street.local(s + mansions.WIDTH[n], 24.4), .17, street.TO_EAST), {"bookstreet_lime_warm": ("renew_lime_straw", "renew_lime_white", "renew_lime_rose")[i % 3]})
        show(lot.far[n].data, place(*street.local(s + 22, -16.0), .17, street.TO_WEST), {"bookstreet_lime_warm": ("renew_lime_white", "renew_lime_rose", "renew_lime_straw")[i % 3]})
    for i in range(14):
        show(guest("kit.renewtrees." + ("neem_l0", "rain_tree_l0", "radhachura_l0")[i % 3]), place(*street.local(136 + 8.5 * i, (13.8, 1.5)[i % 2]), .1, 77 * i))
    plane = bpy.data.meshes.new("scene_ground")
    plane.from_pydata([(-500, -500, -.03), (500, -500, -.03), (500, 500, -.03), (-500, 500, -.03)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("scene_ground"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.13, .12, .10, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9
    plane.materials.append(m)
    show(plane, Matrix.Identity(4))
    print("SCENE", len(sc.collection.objects), "objects", flush=True)


def finish(known, night, check):
    """Unreal's colours through view_renew_looks, clear shop glass, and for --check magenta on every face seen from behind."""
    looks.fix(list(known.values()), glow=2.2 if night else .25)
    for mat in bpy.data.materials:
        base = mat.name.split(".")[0]
        row = known.get(base)
        if mat.name.startswith("scene_"):
            continue
        if row is None:
            looks.paint(mat, None if check else dict(kind="plain", tint=[70, 74, 70], roughness=.6))
            continue
        nt = mat.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        if row.get("kind") == "glass":
            for n in [n for n in nt.nodes if n != out]:
                nt.nodes.remove(n)
            gl, tr, mx, fr = (nt.nodes.new(k) for k in ("ShaderNodeBsdfGlossy", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeFresnel"))
            gl.inputs["Roughness"].default_value = .04
            tr.inputs[0].default_value = (.93, .96, .94, 1)
            nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
            continue
        if check and not row.get("foliage") and not row.get("two_sided") and base.startswith(("bookstreet_", "landmark_", "renew_")):
            src = out.inputs[0].links[0].from_socket
            geo, mx, e = (nt.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeMixShader", "ShaderNodeEmission"))
            e.inputs[0].default_value = (1, 0, 1, 1)
            nt.links.new(geo.outputs["Backfacing"], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])


def light(sun_at, night, lot):
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt, bg = w.node_tree, w.node_tree.nodes["Background"]
    if night:
        bg.inputs[0].default_value, bg.inputs[1].default_value = (.10, .15, .32, 1), .16
        put = lambda at, lumens, colour: (lambda o: (setattr(o, "location", at), sc.collection.objects.link(o)))(bpy.data.objects.new("l", (lambda d: (setattr(d, "energy", lumens * .016), setattr(d, "color", colour), setattr(d, "shadow_soft_size", .06), d)[-1])(bpy.data.lights.new("l", "POINT"))))
        for q in lot.houses["street"][0].lights:
            put(q["at"], q["lumens"], (1, .70, .42))
        for pid, s, t, z, _ in street.EXTRA:
            if "lamp_lantern" in pid:
                put((*street.local(s, t), 3.75), 2600, (1, .72, .44))
        x, y, z = street.college_place()
        for q in lot.houses["college"][0].lights:
            put((q["at"][0] + x, q["at"][1] + y, q["at"][2] + z), q["lumens"], (1, .70, .42))
        return
    t = nt.nodes.new("ShaderNodeTexSky")
    kinds = [e.identifier for e in t.bl_rna.properties["sky_type"].enum_items]
    t.sky_type = next((k for k in ("NISHITA", "MULTIPLE_SCATTERING") if k in kinds), kinds[0])
    t.sun_elevation, t.sun_rotation, t.sun_disc = math.radians(sun_at[1]), math.radians(sun_at[0]), False
    nt.links.new(t.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = .14
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.angle, d.color = 3.6, math.radians(.7), (1, .91, .78)
    o = bpy.data.objects.new("sun", d); sc.collection.objects.link(o)
    az, el = (math.radians(v) for v in sun_at)
    o.rotation_euler = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat("Z", "Y").to_euler()


def shoot(view, a, known, lot):
    sc, v = bpy.context.scene, street.VIEWS[view]
    cam = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    sc.camera, cam.location = cam, v["cam"]
    look = Vector(v["look"]) - Vector(v["cam"])
    if "shift" in v:                                          # keep the walls upright and move the picture instead
        look.z = 0
    cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.shift_y, cam.data.clip_end = v["lens"], v.get("shift", 0), 1500
    sc.render.resolution_x, sc.render.resolution_y = (1344, 756) if a.samples < 48 else (1792, 1008)
    finish(known, a.night, a.check)
    light(v["sun"], a.night, lot)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = a.samples, True, 6, 24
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
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.view_settings.exposure = 1.0 if a.night else .35
    path = os.path.join(a.sheets, f"bookstreet_{view}{'_night' if a.night else ''}{'_check' if a.check else ''}.png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("SHEET", path, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="D:/PWWork/artlab/fbx/bookstreet")
    ap.add_argument("--sheets", default="D:/PWWork/artlab/sheets")
    ap.add_argument("--views", default="target")
    ap.add_argument("--samples", type=int, default=32)
    for flag in ("--no-export", "--check", "--night"):
        ap.add_argument(flag, action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    code = 1
    try:
        pwkit.reset()
        known = rows()
        lot = build_all(known)
        for n, d in lot.report.items():
            print("PART", n, d["tris"], "far", d.get("far", {}).get("tris"), "lights", len(d["lights"]), flush=True)
        if a.views != "none":
            assemble(lot, known)
            for v in list(street.VIEWS) if a.views == "all" else a.views.split(","):
                shoot(v, a, known, lot)
        if not a.no_export:
            for ob in [o for _, s in lot.houses.values() for o in s] + list(lot.far.values()) + list(lot.pieces.values()):
                if ob.name not in bpy.context.scene.collection.objects:
                    bpy.context.scene.collection.objects.link(ob)
            export(lot, a.out)
        for line in sorted(set(lot.bad)):
            print("PROBLEM", line, flush=True)
        code = 1 if lot.bad else 0
    except Exception:
        traceback.print_exc()
    sys.stdout.flush()
    os._exit(code)


main()
