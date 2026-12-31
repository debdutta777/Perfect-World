"""The practice mock-ups in a plain school hall: pictures at eye height, movement strips, checks, motion files and one file to open.

  blender -b -t 2 --factory-startup --python kit_practice_scene.py -- [--shots a,b|none] [--samples 32] [--blend]

Hall frame: x to the side, floor z = 0, the watcher looks to +Y and the beings, whose front is -Y, look back. The hall is a stage made of
schoolroom pieces, not a piece of this kit. In practice_monsters.blend every being is a tree of parts with its clips on the timeline: press Space."""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pwkit  # noqa: E402
from kit_practice_lib import local  # noqa: E402
from kit_schoolroom_scene import LAB, Stage, arguments, camera, engine, light, paint, save_view, shoot, sky, slab  # noqa: E402

P, S = "kit.practice.", "kit.schoolroom."


# ------------------------------------------------------------ posing
def being(s, motion, fam, clip, t, at=(0, 0, 0), yaw=0.0, group=None):
    """Places every part of a being as it stands t seconds into a clip."""
    table, clips = motion.CLIPS[fam]
    pose = clips[clip][0](t)[0] if clip else {}
    root = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    for name, row in table.items():
        if row[0]:
            ob = s.put(P + row[0], m=root @ motion.world(table, name, pose), tag=fam)
            ob["group"] = group or "hall"


def points(me):
    a = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def check(s, motion):
    """The lowest point of every being through every clip, and which parts run into each other at rest and at the moments that matter."""
    for fam, (table, clips) in motion.CLIPS.items():
        pts = {n: points(s.mesh(P + r[0])) for n, r in table.items() if r[0]}
        tris = sum(s.info[P + r[0]]["tris"] for r in table.values() if r[0])
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for n in pts:
            m = np.array(motion.world(table, n))
            q = pts[n] @ m[:3, :3].T + m[:3, 3]
            lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
        print(f"BEING {fam}: {len(pts)} moving parts, {len({r[0] for r in table.values() if r[0]})} meshes, {tris} triangles drawn, size {np.round((hi - lo) * 100, 1)} cm, foot at {lo[2] * 100:.1f}", flush=True)
        for clip, (fn, sec, *_r) in clips.items():
            worst, who, when, high = 1e9, "", 0.0, -1e9
            for i in range(round(sec * 20) + 1):
                t = min(sec - 1e-6, i / 20)
                pose = fn(t)[0]
                for n in pts:
                    m = np.array(motion.world(table, n, pose))
                    z = pts[n] @ m[2, :3] + m[2, 3]
                    if z.min() < worst:
                        worst, who, when = float(z.min()), n, t
                    high = max(high, float(z.max()))
            print(f"FLOOR {fam}.{clip}: lowest {worst * 100:+.1f} cm ({who} at {when:.2f} s), highest {high * 100:.0f}{'  THROUGH_THE_FLOOR' if worst < -0.025 else ''}", flush=True)
        moments = [("rest", None, 0.0)] + [(c, c, f * v[1]) for c, v in clips.items() for f in (0.25, 0.5, 0.8)]
        base = None
        for label, clip, t in moments:
            pose = clips[clip][0](t)[0] if clip else {}
            hit = {}
            trees, box = {}, {}
            for n, r in table.items():
                if r[0]:
                    m = motion.world(table, n, pose)
                    me = s.mesh(P + r[0])
                    vs = [m @ v.co for v in me.vertices]
                    trees[n] = BVHTree.FromPolygons(vs, [tuple(f.vertices) for f in me.polygons])
            names = list(trees)
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    if table[a][1] == b or table[b][1] == a:                     # joined at a pin: they are meant to meet there
                        continue
                    k = len(trees[a].overlap(trees[b]))
                    if k:
                        hit[f"{a}/{b}"] = k
            if base is None:
                base = set(hit)
                print(f"MEET {fam} at rest, parts that are not joined: {hit or 'none'}", flush=True)
            elif set(hit) - base:
                print(f"MEET {fam}.{label} at {t:.2f} s: { {k: v for k, v in hit.items() if k not in base} }", flush=True)


# ------------------------------------------------------------ the hall
def hall(s):
    r = random.Random(3)
    for i in range(-3, 3):
        x = 2.0 * i + 1.0
        s.put(S + f"wall_200_{'ab'[i % 2]}", x, 5.0, 0, 0, tag="hall")
        for j in range(-4, 3):
            s.put(S + f"floor_200_{'aisle' if i in (-1, 0) and j < 1 else 'ab'[(i + j) % 2]}", x, 2.0 * j, 0, r.choice((0, 180)), tag="hall")
    for j in range(-4, 3):
        for sx in (-1, 1):
            s.put(S + f"wall_200_{'ab'[j % 2]}", sx * 6.0, 2.0 * j, 0, -90 * sx, tag="hall")
    plaster, steel = pwkit.slot("ceiling_white"), pwkit.slot("schoolroom_fitting")
    slab("upper_back", (-6.3, 5.03, 3.30), (6.3, 5.30, 6.0), plaster)
    for sx in (-1, 1):
        slab("upper_side", (min(sx * 6.03, sx * 6.3), -9, 3.30), (max(sx * 6.03, sx * 6.3), 5.1, 6.0), plaster)
    for x in (-4.0, 0.0, 4.0):
        slab("lamp_shade", (x - 0.45, 0.4, 5.20), (x + 0.45, 1.0, 5.28), steel)


def dust(rng, spots):
    """Chalk dust and crumbs where a being has scraped or struck. Only for the pictures."""
    me = bpy.data.meshes.new("crumbs")
    v, f = [], []
    for cx, cy, rad, n in spots:
        for _ in range(n):
            a, d = rng.uniform(0, math.tau), rad * rng.random() ** 0.7
            x, y, k = cx + d * math.cos(a), cy + d * math.sin(a), rng.uniform(0.0008, 0.0050) * (1.3 - d / rad)
            b = len(v)
            v += [(x - k, y - k * .7, 0.0002), (x + k * .8, y - k, 0.0002), (x + k, y + k * .9, 0.0002), (x - k * .6, y + k, 0.0002), (x, y, k * rng.uniform(.6, 1.2))]
            f += [(b, b + 1, b + 4), (b + 1, b + 2, b + 4), (b + 2, b + 3, b + 4), (b + 3, b, b + 4)]
    me.from_pydata(v, [], f)
    me.materials.append(pwkit.slot("school_chalk"))
    ob = bpy.data.objects.new("crumbs", me)
    bpy.context.scene.collection.objects.link(ob)
    ob["group"] = "crumbs"


def mood(name):
    for ob in [o for o in bpy.context.scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(ob)
    if name == "hall":                                                          # high windows on the left, cool lamps above
        sky((0.55, 0.66, 0.82), 0.10)
        light("windows", "AREA", 620, (0.92, 0.96, 1.0), (-5.7, -1.0, 4.7), (0.5, 0.5, 0.6), (7.0, 1.3))
        for x in (-4.0, 0.0, 4.0):
            light("lamp", "AREA", 55, (0.86, 0.93, 1.0), (x, 0.7, 5.15), (x, 0.7, 0), (0.8, 0.5))
        light("rear", "AREA", 90, (0.80, 0.88, 1.0), (4.5, -6.5, 4.0), (0, 1, 0.8), (3.0, 2.0))
    else:                                                                       # a run: low red light, dust in the air
        sky((0.20, 0.10, 0.08), 0.06)
        light("red", "AREA", 420, (1.0, 0.36, 0.16), (5.4, 3.6, 1.5), (0, 0.8, 0.9), (1.6, 2.2))
        light("cold", "AREA", 170, (0.55, 0.74, 1.0), (-4.8, -3.0, 4.6), (0, 0.5, 0.8), (2.4, 1.6))
        light("top", "AREA", 60, (1.0, 0.72, 0.5), (0, 3.6, 5.2), (0, 0.6, 1.0), (2.5, 0.8))


SHOTS = {  # group shown, mood, eye, target, lens, exposure
    "runner": ("runner", "hall", (0.95, -2.75, 1.60), (0.02, 0.05, 0.68), 34, 0.9),
    "ram": ("ram", "hall", (-0.75, -3.05, 1.60), (0.0, -0.05, 0.74), 27, 0.9),
    "roller": ("roller", "hall", (1.75, -4.05, 1.62), (-0.05, 0.10, 1.15), 27, 0.9),
    "run_ram": ("ram", "run", (0.35, -2.75, 1.60), (0.02, 0.0, 0.76), 24, 1.0),
    "run_roller": ("roller", "run", (-1.05, -3.55, 1.60), (0.05, 0.2, 1.12), 24, 1.0),
    "all": ("all", "hall", (0.2, -5.6, 1.62), (0.05, 0.6, 1.0), 27, 0.9),
    "gear": ("gear", "hall", (0.16, -1.75, 1.60), (0.05, 0.02, 0.60), 40, 0.8),
    "lamp": ("gear", "hall", (-0.62, -0.95, 1.22), (-0.42, 0.0, 0.90), 48, 0.8),
    "move_runner": ("move_runner", "hall", (-0.1, -6.4, 1.62), (-0.1, 0.9, 0.62), 30, 0.9),
    "move_ram": ("move_ram", "hall", (0.0, -7.6, 1.62), (0.0, 0.9, 0.80), 25, 0.9),
    "move_roller": ("move_roller", "hall", (3.4, -7.4, 2.3), (-0.1, 0.9, 0.85), 29, 0.9),
}


def stands(s, motion):
    """Everything the pictures need, one group per picture."""
    being(s, motion, "runner", "tell", 0.62, yaw=-14, group="runner")
    being(s, motion, "ram", "tell_swing", 1.0, yaw=10, group="ram")
    being(s, motion, "roller", "tell", 0.75, yaw=14, group="roller")
    being(s, motion, "roller", "idle", 0.9, (1.55, 1.9, 0), 12, "all")
    being(s, motion, "ram", "walk", 0.30, (-0.75, 0.2, 0), -8, "all")
    being(s, motion, "runner", "run", 0.16, (-2.35, -0.6, 0), -20, "all")
    for i, (c, t) in enumerate((("idle", 0.6), ("tell", 0.60), ("charge", 0.10), ("skid", 0.22), ("break", 0.95))):
        being(s, motion, "runner", c, t, (-3.0 + 1.5 * i, 0.8, 0), -52, "move_runner")
    for i, (c, t) in enumerate((("walk", 0.25), ("tell_swing", 1.15), ("swing", 0.20), ("stagger", 0.14), ("break", 1.2))):
        being(s, motion, "ram", c, t, (-4.5 + 2.25 * i, 1.0, 0), -20, "move_ram")
    for i, (c, t) in enumerate((("tell", 0.9), ("brake", 0.38), ("wedged", 0.16))):
        being(s, motion, "roller", c, t, (-3.3 + 3.3 * i, 1.2, 0), -62, "move_roller")
    n = len(s.placed)
    s.put("kit.schoolroom.desk_a", 0, 0.15, 0, 0)
    s.put(P + "lens_lamp", -0.27, 0.06, 0.7605, -16)
    lamp = Matrix.Translation((-0.27, 0.06, 0.7605)) @ Matrix.Rotation(math.radians(-16), 4, "Z")
    s.put(P + "lens_lamp_shutter", m=lamp @ Matrix.Translation((0, -0.158, 0.282)) @ Matrix.Rotation(math.radians(-100), 4, "X"))
    s.put(P + "wedge", 0.95, -0.12, 0, 24)
    s.put(P + "padded_bamboo", m=Matrix.Translation((0.27, -0.02, 0.7912)) @ Matrix.Rotation(math.radians(9), 4, "Z") @ Matrix.Rotation(math.radians(91.4), 4, "Y"))  # lies on its short pad and its grip
    for _, _, ob, _ in s.placed[n:]:
        ob["group"] = "gear"
    s.put(P + "wedge", m=Matrix.Translation((3.3, 1.2, 0)) @ Matrix.Rotation(math.radians(-62), 4, "Z") @ Matrix.Translation((0, -0.76, 0)) @ Matrix.Rotation(math.radians(180), 4, "Z"))["group"] = "move_roller"
    dust(random.Random(8), [(0.0, -0.1, 1.1, 1500), (0.25, 0.3, 0.6, 700)])


def show(group):
    for ob in bpy.context.scene.objects:
        g = ob.get("group", "hall")
        ob.hide_render = not (g in ("hall", group) or (g == "crumbs" and group in ("runner", "ram", "roller")))


# ------------------------------------------------------------ the file to open
STORY = {"runner": ("idle", "tell", "charge", "charge", "charge", "skid", "idle", "stagger", "break"), "ram": ("walk", "walk", "tell_swing", "swing", "recover", "idle", "stagger", "break"),
         "roller": ("idle", "tell", "charge", "charge", "brake", "blinded", "wedged", "break")}


BLEND = 4                                                                       # frames


def animate(s, motion):
    """Real parent trees of the exported parts, every clip keyed at 30 frames a second; each being runs through its own story."""
    sc = bpy.context.scene
    end = 1
    for fam, x in (("runner", -3.2), ("ram", -0.6), ("roller", 2.6)):
        table, clips = motion.CLIPS[fam]
        obs = {}
        coll = bpy.data.collections.new(fam)
        sc.collection.children.link(coll)
        for n, r in table.items():
            ob = bpy.data.objects.new(f"{fam}.{n}", s.mesh(P + r[0]) if r[0] else None)
            coll.objects.link(ob)
            ob.parent = obs.get(r[1])
            ob.rotation_mode = "XYZ"
            obs[n] = ob
        frame, way, last, before = 1, 0.0, {}, None
        for clip in STORY[fam]:
            fn, sec, loop, speed, marks = clips[clip]
            count = round(sec * 30)
            if fam == "runner":
                sc.timeline_markers.new(f"runner {clip}", frame=frame)
            travel = marks.get("travel_m", 0.0)
            for i in range(count + (clip == STORY[fam][-1])):
                t = min(sec * i / count, sec - 1e-6)
                pose = fn(t)[0]
                if last and clip != before and i < BLEND:                                          # the short cross-fade the game makes between two clips
                    k = (i + 1) / (BLEND + 1)
                    pose = {c: tuple(a + ((b - a + 180) % 360 - 180 if c[-1] != "@" else b - a) * k for a, b in zip(last.get(c, (0, 0, 0)), pose.get(c, (0, 0, 0)))) for c in {**last, **pose}}
                go = way + speed * t
                if travel:
                    u = min(t, motion.BRAKE_TIME)
                    go = way + motion.BRAKE_FROM * (u - u * u / 2 / motion.BRAKE_TIME)
                for n, r in table.items():
                    m = local(r, pose.get(n, (0, 0, 0)), pose.get(n + "@", (0, 0, 0)))
                    ob = obs[n]
                    ob.location = m.translation if n != "root" else (x, 1.5 - go, 0)
                    ob.rotation_euler = [math.radians(a + b) for a, b in zip(r[3], pose.get(n, (0, 0, 0)))]
                    ob.keyframe_insert("rotation_euler", frame=frame + i)
                    if n == "root" or r[1] == "root":
                        ob.keyframe_insert("location", frame=frame + i)
            frame += count
            last, before = pose, clip
            way += travel or speed * sec
            if clip in ("skid", "brake", "recover"):
                way = 0.0                                                       # walks back out of sight: the next act starts at the mark
        end = max(end, frame)
    sc.frame_start, sc.frame_end, sc.render.fps = 1, end, 30
    print(f"TIMELINE {end} frames", flush=True)


def main():
    a = arguments()
    s = Stage(["kit_practice", "kit_practice_b", "kit_practice_c", "kit_practice_d", "kit_schoolroom", "kit_schoolroom_b"])
    import kit_practice_motion as motion
    for line in motion.report() + motion.joins():
        print(line, flush=True)
    if a.set != "nocheck":
        check(s, motion)
        motion.export(LAB + "/fbx/practice")
    names = [n for n in (a.shots.split(",") if a.shots else SHOTS) if n != "none"]
    if names:
        hall(s)
        stands(s, motion)
        paint()
        engine(a.samples)
        for n in names:
            group, m, eye, target, lens, ev = SHOTS[n]
            show(group)
            mood(m)
            camera(eye, target, lens)
            shoot(f"{LAB}/sheets/practice_eye_{n}.png", ev)
    if a.blend:
        for _, _, ob, _ in s.placed:
            bpy.data.objects.remove(ob)
        for ob in list(bpy.context.scene.objects):
            bpy.data.objects.remove(ob)
        s.placed.clear()
        hall(s)
        animate(s, motion)
        s.put(P + "lens_lamp", -4.9, -0.6, 0, 20)
        s.put(P + "wedge", -4.2, -0.5, 0, -10)
        s.put(P + "padded_bamboo", m=Matrix.Translation((-5.55, 0.9, 0.86)) @ Matrix.Rotation(math.radians(-14), 4, "Y"))
        if not names:
            paint()
        mood("hall")
        bpy.context.scene.frame_set(1 + round((2.4 + 0.62) * 30))
        save_view("practice_monsters", (-0.4, -6.2, 1.62), (-0.3, 1.4, 0.95), 24, 0.9)


if __name__ == "__main__":
    main()
