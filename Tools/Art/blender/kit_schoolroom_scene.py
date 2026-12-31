"""The assembled classroom for forty: pictures at eye height, the placement list, a size check against the game, and one file to open.

  blender -b -t 2 --factory-startup --python kit_schoolroom_scene.py -- [--shots a,b|none] [--samples 32] [--blend]

Room frame: x to the side, y = 0 the door wall's inner face, the board wall at y = -10.40, floor z = 0. In the game: X = 7500 + 100 x,
Y = 6530 - 100 y. kit_practice_scene.py uses the helpers at the top of this file."""
import argparse
import glob
import importlib
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pwkit  # noqa: E402

LAB = "D:/PWWork/artlab"


# ------------------------------------------------------------ helpers for any scene of this kit
class Stage:
    def __init__(self, modules):
        pwkit.reset()
        self.meshes, self.info, self.placed = {}, {}, []
        for m in modules:
            importlib.import_module(m)

    def mesh(self, pid):
        if pid not in self.meshes:
            ob, self.info[pid] = pwkit.build(pid)
            self.meshes[pid] = ob.data
            bpy.data.objects.remove(ob)
        return self.meshes[pid]

    def put(self, pid, x=0.0, y=0.0, z=0.0, rz=0.0, parent=None, m=None, tag=None):
        me = self.mesh(pid)
        w = (parent or Matrix.Identity(4)) @ (m if m is not None else Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z"))
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = w
        self.placed.append((pid, w.copy(), ob, tag))
        return ob

    def box_of(self, *tags):
        lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
        for pid, w, ob, tag in self.placed:
            if tag in tags:
                for v in ob.data.vertices:
                    q = w @ v.co
                    lo, hi = Vector(map(min, lo, q)), Vector(map(max, hi, q))
        return lo, hi

    def listing(self, path, **extra):
        rows = [dict(piece=pid, asset=pwkit.asset_name(pid), at=[round(c, 4) for c in w.translation], rot=[round(math.degrees(a), 3) for a in w.to_euler("XYZ")], scale=[round(c, 4) for c in w.to_scale()]) for pid, w, _, _ in self.placed]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dict(**extra, pieces=rows), f, indent=1)
        print(f"PLACEMENT {path} {len(rows)} pieces, {len(self.meshes)} meshes", flush=True)


def paint():
    path = os.path.join(HERE, "build_kit.py")
    with open(path, encoding="utf-8") as f:
        text = f.read().rsplit("\nmain()", 1)[0]
    ns = {"__file__": path, "__name__": "build_kit_part"}
    exec(compile(text, path, "exec"), ns)
    rows = []
    for q in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(q, encoding="utf-8") as f:
            rows += json.load(f)["surfaces"]
    ns["paint_preview_materials"](LAB + "/tex", rows)
    print("UNKNOWN_SLOTS", sorted({m.name for m in bpy.data.materials} - {r["id"] for r in rows}), flush=True)


def plain(name, rgb, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def slab(name, lo, hi, mat):
    me = bpy.data.meshes.new(name)
    v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def light(name, kind, energy, colour, at=(0, 0, 0), to=None, size=None, angle=1.0):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, colour
    if kind == "AREA":
        d.shape, d.size, d.size_y = "RECTANGLE", size[0], size[1]
    elif kind == "SUN":
        d.angle = math.radians(angle)
    elif size:
        d.shadow_soft_size = size
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    if to is not None:
        ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    return ob


def sky(rgb, strength):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*rgb, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = strength


def camera(eye, target, lens, dof=None):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
    cam.location, cam.data.lens, cam.data.clip_start = eye, lens, 0.02
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = bool(dof)
    if dof:
        cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = dof
    return cam


def engine(samples, res=(1600, 950)):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = samples, True
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.transparent_max_bounces = 8, 5, 8
    sc.cycles.sample_clamp_indirect = 6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"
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


def shoot(path, exposure=0.0):
    sc = bpy.context.scene
    sc.view_settings.exposure = exposure
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("SHOT", path, flush=True)


def save_view(name, eye, target, lens, exposure=0.0, px=1024, ambient=1.0):
    """One .blend with its textures inside, open in full colour at the given view; then a proof picture from the saved file."""
    for im in bpy.data.images:
        if im.source == "FILE" and im.size[0]:
            if im.size[0] > px:
                im.scale(px, px)
            im.pack()
    camera(eye, target, lens)
    turn = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y")
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.shading.type, space.clip_end, space.lens = "MATERIAL", 500, lens
                    space.shading.use_scene_lights = space.shading.use_scene_world = True
                    r = space.region_3d
                    r.view_perspective, r.view_rotation, r.view_location, r.view_distance = "PERSP", turn, target, (Vector(target) - Vector(eye)).length
    e = bpy.context.scene.eevee                                                    # the live view has no true bounce light: ray traced corners, and less sky through the walls
    for key, value in (("use_raytracing", True), ("use_fast_gi", True), ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_distance", 0.0), ("use_shadows", True)):
        if hasattr(e, key):
            setattr(e, key, value)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value *= ambient
    bpy.context.scene.view_settings.exposure = exposure
    os.makedirs(LAB + "/view", exist_ok=True)
    blend = f"{LAB}/view/{name}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    print(f"VIEWFILE {blend} {os.path.getsize(blend) / 1e6:.0f} MB objects={len(bpy.context.scene.objects)}", flush=True)
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    names = [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items]
    sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in names)
    sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    shoot(f"{LAB}/view/{name}.png", exposure)


def arguments():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--blend", action="store_true")
    ap.add_argument("--set", default="")
    return ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


# ------------------------------------------------------------ the classroom
K = "kit.schoolroom."
FANS = [(sx * 2.5, -d) for sx in (-1, 1) for d in (3.3, 7.3)]
TUBES = [(-2.5, -4.3), (2.5, -4.3)]


def shell(s):
    p = s.put
    for n, x in (("wall_130", -4.05), ("wall_window_200", -2.4), ("wall_040", -1.2), ("wall_door_200", 0.0), ("wall_040", 1.2), ("wall_window_200", 2.4), ("wall_130", 4.05)):
        p(K + n, x, tag="front")
    for i, (n, d) in enumerate((("wall_200_a", 1.0), ("wall_200_b", 3.0), ("wall_200_a", 5.0), ("wall_window_140", 6.7), ("wall_200_b", 8.4), ("wall_100", 9.9))):
        p(K + n, 4.7, -d, 0, -90, tag="east")
    for n, x in (("wall_200_b", -3.7), ("wall_200_a", -1.7), ("wall_200_b", 0.3), ("wall_200_a", 2.3), ("wall_140", 4.0)):
        p(K + n, x, -10.4, 0, 180, tag="back")
    for n, d in (("wall_200_b", 1.0), ("wall_200_a", 3.0), ("wall_200_b", 5.0), ("wall_200_a", 7.0), ("wall_200_b", 9.0), ("wall_040", 10.2)):
        p(K + n, -4.7, -d, 0, 90, tag="west")
    for r in range(5):
        for c, x in enumerate((-3.7, -1.7, 0.3, 2.3)):
            kind = "floor_200_chalk" if r == 4 and c in (1, 2) else "floor_200_aisle" if c == 2 and r < 4 else ("floor_200_a", "floor_200_b")[(r + c) % 2]
            p(K + kind, x, -1.0 - 2.0 * r, tag="floor")
        p(K + "floor_140x200", 4.0, -1.0 - 2.0 * r, tag="floor")
    for x in (-3.7, -1.7, 0.3, 2.3):
        p(K + "floor_200x040", x, -10.2, tag="floor")
    p(K + "floor_140x040", 4.0, -10.2, tag="floor")
    for r in range(6):
        for c in range(5):
            sx, sy = (1.4 / 2.0 if c == 4 else 1.0), (0.4 / 2.0 if r == 5 else 1.0)
            x, d = (4.0 if c == 4 else -3.7 + 2.0 * c), (10.2 if r == 5 else 1.0 + 2.0 * r)
            ob = p(K + "ceiling_200", m=Matrix.Translation((x, -d, 3.30)) @ Matrix.Diagonal((sx, sy, 1, 1)), tag="ceiling")
            ob.data = ob.data.copy()                                           # the game projects this surface from the world; do the same here
            uv = ob.data.uv_layers.active.data
            for loop in ob.data.loops:
                q = ob.data.vertices[loop.vertex_index].co
                uv[loop.index].uv = (x + q.x * sx, -d + q.y * sy)
    for d in (1.6, 5.3, 9.0):
        p(K + "beam_940", 0, -d, 3.30, tag="beam")
    for x in (-2.4, 2.4):
        p(K + "window_200", x, 0, 1.0, tag="window")
        p(K + "shutter_95_l", x - 0.97, 0.314, 1.0, 172 if x < 0 else 165, tag="shutter")
        p(K + "shutter_95_r", x + 0.97, 0.314, 1.0, -172, tag="shutter")
    e = Matrix.Translation((4.7, -6.7, 1.0)) @ Matrix.Rotation(math.radians(-90), 4, "Z")
    p(K + "window_140", parent=e, tag="window")
    p(K + "shutter_65_l", -0.67, 0.314, 0, 172, parent=e, tag="shutter")
    p(K + "shutter_65_r", 0.67, 0.314, 0, -140, parent=e, tag="shutter")
    p(K + "door_frame", tag="door")
    p(K + "door_leaf", -0.634, -0.052, 0, -176, tag="leaf")                    # folded back, just clear of the window sill


def furniture(s, rng):
    p = s.put
    kinds = ["desk_a", "desk_d", "desk_b", "desk_c"]
    seats = []
    for r in range(5):
        for c, left in enumerate((-3.0, -1.6, 0.6, 2.0)):
            x, d = left + 0.5, 0.735 + 1.5 * r
            kind = kinds[(r * 3 + c * 2 + r // 2) % 4]
            jx, jr = rng.uniform(-0.012, 0.012), rng.uniform(-0.7, 0.7)
            p(K + kind, x + jx, -d, 0, jr, tag=f"desk{r}{c}")
            seats += [(x - 0.25, d), (x + 0.25, d)]
    for i, (x, d) in enumerate(seats):                                         # what twenty of the forty have left on the desks
        k = rng.random()
        top = 0.7605
        if k < 0.40:
            p(K + "pupil_book_open", x + rng.uniform(-.02, .02), -d - 0.115 + rng.uniform(-.01, .01), top, 180 + rng.uniform(-7, 7), tag="item")
        elif k < 0.50:
            p(K + "pupil_tablet", x, -d - 0.12, top, rng.uniform(-12, 12), tag="item")
        elif k < 0.58:
            p(K + "pupil_tiffin", x + 0.03, -d - 0.13, top, rng.uniform(-30, 30), tag="item")
        if rng.random() < 0.26:
            p(K + rng.choice(("pupil_bottle", "pupil_bottle_b", "pupil_bottle_b", "pupil_bottle_c", "pupil_bottle_d")), x + rng.uniform(0.02, 0.10), -d - 0.295, top, rng.uniform(0, 360), tag="item")
    for r, c, a in ((1, 0, 0), (3, 3, 0)):                                     # umbrellas hooked over a desk's end
        x = (-3.0, -1.6, 0.6, 2.0)[c] - 0.045
        p(K + "pupil_umbrella", x, -(0.735 + 1.5 * r) + 0.1, 0.0, 90, tag="item")
    p(K + "dais_720", 0, -9.0, 0, 180, tag="dais")
    p(K + "dais_back_720", 0, -10.05, 0, 180, tag="dais")
    p(K + "teacher_table", 0, -8.85, 0.15, 180, tag="table")
    p(K + "teacher_chair", 0.012, -9.425, 0.15, 178, tag="chair")
    p(K + "blackboard", 0, -10.4, 0.84, 180, tag="board")
    p(K + "smart_board_rail", 0, -10.4, 2.56, 180, tag="rail")
    p(K + "smart_board", -2.1, -10.4, 1.37, 180, tag="smart")
    p(K + "smart_board_lesson", -2.1, -10.4, 1.37, 180, tag="lesson")
    p(K + "clock_30", 0, -10.4, 2.87, 180, tag="clock")
    p(K + "cupboard", 4.335, -9.575, 0, 0, tag="cupboard")
    p(K + "notice_board_120", -4.7, -3.4, 1.20, 90, tag="notice")
    p(K + "chart_100", -4.7, -5.1, 1.25, 90, tag="chart")
    p(K + "chart_100_b", -4.7, -6.7, 1.25, 90, tag="chart")
    p(K + "chart_100_c", -4.7, -8.25, 1.25, 90, tag="chart")
    p(K + "chart_100_d", 4.7, -3.6, 1.25, -90, tag="chart")
    p(K + "switch_board", 1.05, 0, 1.25, 0, tag="switch")
    for i, (x, y) in enumerate(FANS):
        p(K + "fan_body", x, y, 3.30, tag="fan")
        p(K + "fan_blades", x, y, 3.30, 20 + 41 * i, tag="fan")
    for x, y in TUBES:
        p(K + "tube_light_120", x, y, 3.30, tag="tube")


GAME = {  # tag: (lo, hi) of the game's boxes, in this frame; the dais lifts what stands on it by 15
    "table": ((-1.40, -9.20, 0.15), (1.40, -8.50, 0.93)), "chair": ((-0.22, -9.65, 0.15), (0.22, -9.20, 1.07)), "board": ((-3.56, -10.4, 0.84), (3.56, -10.30, 2.56)),
    "clock": ((-0.15, -10.4, 2.72), (0.15, -10.35, 3.02)), "cupboard": ((3.98, -10.25, 0.0), (4.685, -8.90, 1.80)),
    "notice": ((-4.7, -4.0, 1.20), (-4.67, -2.8, 2.00)),
}


def check(s):
    """Compares with the game's boxes and looks for things that touch what they must not."""
    ok = True
    for r in range(5):
        for c, left in enumerate((-3.0, -1.6, 0.6, 2.0)):
            GAME[f"desk{r}{c}"] = ((left, -(1.15 + 1.5 * r), 0.0), (left + 1.0, -(0.32 + 1.5 * r), 0.76))
    for tag, (lo, hi) in GAME.items():
        a, b = s.box_of(tag)
        off = max(max(abs(u - v) for u, v in zip(a, lo)), max(abs(u - v) for u, v in zip(b, hi))) * 100
        flag = "" if off <= 3.05 else "  OVER_3_CM"
        if not tag.startswith("desk") or flag:
            print(f"SIZE {tag}: worst side {off:.1f} cm off the game's box{flag}", flush=True)
    for side, axis, face, sign in (("front", 1, 0.0, 1), ("back", 1, -10.4, -1), ("east", 0, 4.7, 1), ("west", 0, -4.7, -1)):
        a, b = s.box_of(side)
        inner = a[axis] if sign > 0 else b[axis]
        print(f"WALL {side}: inner side {abs(inner - face) * 100:.1f} cm from the game's plaster, top {b.z:.3f}", flush=True)
    a, b = s.box_of("fan")
    print(f"CLEAR fans end {a.z:.2f} above the floor; beams {s.box_of('beam')[0].z:.2f}; rail top {s.box_of('rail')[1].z:.2f}; clock foot {s.box_of('clock')[0].z:.2f}", flush=True)
    from mathutils.bvhtree import BVHTree
    trees = {}

    def tree(i):
        if i not in trees:
            pid, w, ob, tag = s.placed[i]
            trees[i] = BVHTree.FromPolygons([w @ v.co for v in ob.data.vertices], [tuple(q.vertices) for q in ob.data.polygons])
        return trees[i]
    boxes = []
    for pid, w, ob, tag in s.placed:
        q = [w @ Vector(c) for c in ob.bound_box]
        boxes.append((Vector(map(min, *q)), Vector(map(max, *q))))
    allowed = {frozenset(q) for q in (("front", "window"), ("east", "window"), ("front", "door"), ("window", "shutter"), ("beam", "ceiling"), ("beam", "east"), ("beam", "west"), ("fan", "fan"), ("smart", "lesson"), ("smart", "rail"))}
    solid = {"front", "back", "east", "west", "floor", "ceiling"}
    n, flush = 0, set()
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            ti, tj = s.placed[i][3], s.placed[j][3]
            if (ti in solid and tj in solid) or frozenset((ti, tj)) in allowed:
                continue
            if all(boxes[i][0][k] < boxes[j][1][k] - 0.002 and boxes[j][0][k] < boxes[i][1][k] - 0.002 for k in range(3)):
                hits = tree(i).overlap(tree(j))
                walls = {"front": (1, 1), "back": (1, -1), "east": (0, 1), "west": (0, -1)}
                w, o = (i, j) if ti in walls else (j, i)
                wall_ = walls.get(s.placed[w][3])
                if hits and wall_:                                              # things fixed to a wall may sit against it: how deep do they go?
                    ax, sg = wall_
                    face = {"front": 0.0, "back": -10.4, "east": 4.7, "west": -4.7}[s.placed[w][3]]
                    deep = sg * ((boxes[o][1] if sg > 0 else boxes[o][0])[ax] - face)
                    if deep < 0.004:
                        flush.add((s.placed[o][3], round(deep * 1000, 1)))
                        continue
                if hits:
                    n += 1
                    print(f"TOUCH {s.placed[i][0]} ({ti}) and {s.placed[j][0]} ({tj}): {len(hits)} triangle pairs", flush=True)
    print(f"AGAINST_THE_WALL (mm into the plaster) {sorted(flush)}", flush=True)
    print(f"TOUCH_TOTAL {n}", flush=True)


def outside():
    slab("ground", (-40, 0.31, -0.62), (40, 60, -0.60), plain("yard", (0.33, 0.27, 0.20)))
    slab("verandah", (-6, 0.30, -0.20), (6, 2.9, -0.04), plain("verandah", (0.36, 0.34, 0.31)))
    slab("side_ground", (5.01, -40, -0.62), (60, 0.31, -0.60), plain("grass", (0.10, 0.16, 0.05)))
    slab("block", (-30, 24, -0.6), (18, 30, 8.5), plain("block", (0.62, 0.50, 0.30)))
    import random
    r = random.Random(4)
    leaf = plain("leaf", (0.045, 0.10, 0.025))
    bark, vs, fs = plain("bark", (0.09, 0.065, 0.045)), [], []
    for i in range(40):                                                        # trees of loose leaves behind the bars; not part of the kit
        side = i % 2
        c = (r.uniform(-14, 14), r.uniform(12, 19), r.uniform(0.5, 6)) if side else (r.uniform(12, 20), r.uniform(-16, 2), r.uniform(0.2, 6))
        big = r.uniform(0.9, 1.9)
        slab("trunk", (c[0] - 0.09, c[1] - 0.09, -0.6), (c[0] + 0.09, c[1] + 0.09, c[2]), bark)
        for _ in range(2600):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            lump = 1 + 0.28 * math.sin(d.x * 5 + i) * math.sin(d.y * 6 + d.z * 4)
            q = Vector(c) + d * big * lump * r.uniform(0.62, 1.0)
            u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            w = u.cross(d).normalized() * r.uniform(0.03, 0.055)
            u = u * r.uniform(0.07, 0.13)
            n = len(vs)
            vs += [q - u, q + w, q + u, q - w]
            fs.append((n, n + 1, n + 2, n + 3))
    me = bpy.data.meshes.new("leaves")
    me.from_pydata(vs, [], fs)
    me.materials.append(leaf)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("leaves", me))


def mood(s, name):
    for ob in [o for o in bpy.context.scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(ob)
    on = name != "noon"
    for pid, w, ob, tag in s.placed:
        if tag == "lesson":
            ob.hide_render = ob.hide_viewport = not on
    tube = bpy.data.materials["schoolroom_tube"].node_tree.nodes
    b = next(n for n in tube if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.8, 0.8, 0.78, 1)
    b.inputs["Emission Strength"].default_value = 9.0 if on else 0.0
    k, col = {"noon": (520, (1.0, 0.97, 0.92)), "storm": (75, (0.70, 0.80, 0.95)), "dusk": (22, (0.55, 0.62, 0.95))}[name]
    for x, w in ((-2.4, 1.8), (2.4, 1.8)):
        light("window", "AREA", k * 0.55, col, (x, 0.42, 1.65), (x, -2.0, 1.2), (w, 1.2))
    light("window_e", "AREA", k * 0.42, col, (5.12, -6.7, 1.65), (2.0, -6.7, 1.1), (1.25, 1.2))
    light("doorway", "AREA", k * 0.45, col, (0, 0.42, 1.2), (0, -2.0, 0.8), (1.2, 2.1))
    if name == "noon":
        light("sun", "SUN", 5.5, (1.0, 0.91, 0.78), (0, 0, 9), (-2.2, -4.2, 5.2), angle=0.6)
        sky((0.62, 0.74, 0.92), 0.95)
    elif name == "storm":
        sky((0.36, 0.44, 0.52), 0.42)
    else:
        sky((0.12, 0.17, 0.36), 0.35)
    if on:
        for x, y in TUBES:
            light("tube", "AREA", 34, (0.90, 0.97, 1.0), (x, y, 3.17), (x, y, 0), (1.1, 0.06))
        light("screen", "AREA", 14, (0.55, 0.82, 1.0), (-2.1, -10.18, 2.05), (-2.0, -5.0, 1.2), (1.8, 1.0))


SHOTS = {  # mood, eye, target, lens, exposure
    "door": ("noon", (0.05, -0.35, 1.60), (-0.05, -10.0, 1.30), 20, 0.55),
    "front": ("noon", (-1.55, -8.05, 1.62), (0.9, -0.6, 0.85), 21, 0.75),
    "seat": ("noon", (-1.35, -2.02, 1.16), (-0.9, -10.4, 1.35), 24, 0.6),
    "desk": ("noon", (-3.55, -2.05, 1.38), (-2.35, -3.95, 0.68), 32, 0.7),
    "board": ("noon", (1.0, -7.55, 1.60), (2.2, -10.4, 1.35), 30, 0.7),
    "corner": ("noon", (2.1, -7.0, 1.60), (4.6, -9.6, 1.25), 24, 0.8),
    "window": ("noon", (-0.75, -2.5, 1.60), (-2.7, 0.0, 1.45), 28, 0.5),
    "notice": ("noon", (-2.55, -4.15, 1.60), (-4.7, -4.35, 1.50), 26, 0.8),
    "switch": ("noon", (1.35, -1.35, 1.55), (0.75, 0.0, 1.35), 30, 0.8),
    "storm": ("storm", (1.0, -1.35, 1.60), (-0.6, -10.0, 1.45), 21, 1.3),
    "dusk": ("dusk", (3.85, -8.25, 1.60), (-2.6, -2.6, 1.0), 20, 1.3),
}


def main():
    import random
    a = arguments()
    s = Stage(["kit_schoolroom", "kit_schoolroom_b"])
    shell(s)
    furniture(s, random.Random(20))
    tris = sum(s.info[pid]["tris"] for pid, *_ in s.placed)
    print(f"ROOM {len(s.placed)} pieces, {len(s.meshes)} meshes, {tris} triangles drawn, {sum(i['tris'] for i in s.info.values())} stored", flush=True)
    check(s)
    s.listing(LAB + "/fbx/schoolroom/placement_schoolroom.json", frame="metres; x side, y = 0 door wall, -10.4 board wall, z up. Game X = 7500 + 100 x, Y = 6530 - 100 y, yaw = -rot z",
              notes=["ceiling_200 is scaled at the edges", "smart_board_lesson only while the board is on", "fan_blades spin about Z"])
    paint()
    outside()
    engine(a.samples)
    for name in [n for n in (a.shots.split(",") if a.shots else SHOTS) if n != "none"]:
        m, eye, target, lens, ev = SHOTS[name]
        mood(s, m)
        camera(eye, target, lens)
        shoot(f"{LAB}/sheets/schoolroom_eye_{name}.png", ev)
    if a.blend:
        mood(s, "noon")
        save_view("classroom", (1.0, -1.35, 1.60), (-0.6, -10.0, 1.35), 21, 1.0, ambient=0.4)


if __name__ == "__main__":
    main()
