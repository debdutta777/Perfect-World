"""Pictures of the 2042 schools. A review tool, never game geometry.

  blender -b --factory-startup --python view_magischool.py -- <views, comma separated> [samples] [width] [out folder]"""
import math
import os
import random
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
ARGS = sys.argv[sys.argv.index("--") + 1:]
VIEWS = ARGS[0].split(",")
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 64
WIDE = int(ARGS[2]) if len(ARGS) > 2 else 960
OUT = ARGS[3] if len(ARGS) > 3 else "D:/PWWork/schools/s2/r"
PLANS = "D:/PWWork/schools/s2/plans.tsv"
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit_magischool_lib as L  # noqa: E402
import kit_magischool as S  # noqa: E402

LALKUTHI = ((244, 241, 232), (154, 59, 44))
RAJHANSA = ((246, 240, 223), (24, 33, 63))


def sky(sun=(38, 215), strength=1.0, mood="day", clouds=.55):
    """Sky from the sun's height with soft clouds after rain; sun: (height, compass degrees)."""
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    n = lambda k, **q: (lambda x: ([setattr(x, a, b) for a, b in q.items()], x)[1])(t.nodes.new("ShaderNode" + k))
    out, bg, geo, sep = n("OutputWorld"), n("Background"), n("TexCoord"), n("SeparateXYZ")
    t.links.new(geo.outputs["Generated"], sep.inputs[0])
    ramp = n("ValToRGB")
    e = ramp.color_ramp.elements
    tone = {"day": [(0, (.50, .62, .72)), (.06, (.56, .72, .86)), (.25, (.24, .46, .76)), (1, (.07, .20, .50))],
            "dusk": [(0, (.55, .30, .20)), (.05, (.80, .42, .24)), (.18, (.36, .28, .40)), (.5, (.08, .11, .26)), (1, (.025, .045, .13))]}[mood]
    while len(e) < len(tone):
        e.new(.5)
    for q, (p, c) in zip(e, tone):
        q.position, q.color = p, (*c, 1)
    t.links.new(sep.outputs[2], ramp.inputs[0])
    # Clouds lie on a flat layer: divide by height so they shrink towards the horizon.
    dv, add = n("VectorMath", operation="DIVIDE"), n("Math", operation="ADD")
    add.inputs[1].default_value = .12
    cb = n("CombineXYZ")
    t.links.new(sep.outputs[2], add.inputs[0])
    for i in range(3):
        t.links.new(add.outputs[0], cb.inputs[i])
    t.links.new(geo.outputs["Generated"], dv.inputs[0])
    t.links.new(cb.outputs[0], dv.inputs[1])
    a, b = n("TexNoise"), n("TexNoise")
    a.inputs["Scale"].default_value, a.inputs["Detail"].default_value, a.inputs["Roughness"].default_value = 1.15, 9, .56
    b.inputs["Scale"].default_value, b.inputs["Detail"].default_value = 3.0, 6
    for q in (a, b):
        t.links.new(dv.outputs[0], q.inputs["Vector"])
    m = n("MapRange", interpolation_type="SMOOTHSTEP")
    m.inputs[1].default_value, m.inputs[2].default_value = clouds, clouds + .20
    t.links.new(a.outputs[0], m.inputs[0])
    fade = n("MapRange")
    fade.inputs[1].default_value, fade.inputs[2].default_value = .0, .10
    t.links.new(sep.outputs[2], fade.inputs[0])
    mul = n("Math", operation="MULTIPLY")
    t.links.new(m.outputs[0], mul.inputs[0])
    t.links.new(fade.outputs[0], mul.inputs[1])
    shade = n("Mix", data_type="RGBA")
    lit, dark = ((1.0, .98, .94), (.50, .56, .64)) if mood == "day" else ((.95, .42, .24), (.16, .13, .20))
    shade.inputs[6].default_value, shade.inputs[7].default_value = (*dark, 1), (*lit, 1)
    t.links.new(b.outputs[0], shade.inputs[0])
    mx = n("Mix", data_type="RGBA")
    t.links.new(mul.outputs[0], mx.inputs[0])
    t.links.new(ramp.outputs[0], mx.inputs[6])
    t.links.new(shade.outputs[2], mx.inputs[7])
    t.links.new(mx.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = strength
    t.links.new(bg.outputs[0], out.inputs[0])
    s = bpy.data.lights.new("sun", "SUN")
    s.energy, s.color, s.angle = (5.4, (1.0, .88, .70), .012) if mood == "day" else (.30, (1.0, .45, .22), .05)
    o = bpy.data.objects.new("sun", s)
    bpy.context.scene.collection.objects.link(o)
    h, c = math.radians(sun[0]), math.radians(sun[1])
    d = Vector((math.sin(c) * math.cos(h), math.cos(c) * math.cos(h), math.sin(h)))
    o.matrix_world = Matrix.Translation(d * 500) @ (-d).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def shoot(name, eye, to, lens=28, expose=0.0, shift=0.0, bounce=8, high=None, look="AgX - Medium High Contrast", stop=0):
    sc = bpy.context.scene
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    c.data.lens, c.data.clip_end, c.data.shift_y = lens, 6000, shift
    if stop:
        c.data.dof.use_dof, c.data.dof.focus_distance, c.data.dof.aperture_fstop = True, stop[0], stop[1]
    sc.collection.objects.link(c)
    c.matrix_world = Matrix.Translation(eye) @ (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    sc.camera = c
    r = sc.render
    r.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    k = sc.cycles
    k.device, k.samples, k.use_denoising, k.denoiser = "GPU", SAMPLES, True, "OPENIMAGEDENOISE"
    k.use_adaptive_sampling, k.adaptive_threshold = True, .015
    k.max_bounces, k.transparent_max_bounces, k.diffuse_bounces, k.glossy_bounces, k.transmission_bounces = bounce, 24, 4, 4, 6
    k.sample_clamp_indirect, k.caustics_reflective, k.caustics_refractive = 6, False, False
    r.resolution_x, r.resolution_y, r.resolution_percentage = WIDE, WIDE * 9 // 16, 100
    r.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except TypeError:
        pass
    sc.view_settings.exposure = expose
    r.image_settings.file_format = "PNG"
    os.makedirs(OUT, exist_ok=True)
    r.filepath = f"{OUT}/{name}.png"
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("SHOT", name, round(time.time() - t0), "s", flush=True)


def near_grass(x0, x1, y0, y1, n, ok=None, seed=3):
    r = random.Random(seed)
    me = S.once("grass", S.grass)
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if ok is None or ok(x, y):
            L.place(me, L.T(x, y, 0, r.random() * 6.3, r.uniform(.8, 1.5)))


def shrub_line(points, seed=1, kinds=("shrub", "shrub2", "fern", "flower"), s=1.0):
    r = random.Random(seed)
    for x, y in points:
        L.place(S.plant(r.choice(kinds)), L.T(x, y, 0, r.random() * 6.3, s * r.uniform(.75, 1.25)))


def walkers(way, n, spread, seed, both=.25):
    """People on a way: list of (x, y) points."""
    r = random.Random(seed)
    out = []
    spots = L.walk(np.array(way, float), 1.0)
    for _ in range(n * 6):
        p, a, _s = r.choice(spots)
        d = r.uniform(-spread, spread)
        q = (p[0] - math.sin(a) * d, p[1] + math.cos(a) * d)
        if all((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 > .8 for o in out):
            out.append((*q, .06, a + (math.pi if r.random() < both else 0) + r.uniform(-.12, .12), None))
        if len(out) == n:
            break
    return out


def groups(spots, seed):
    r = random.Random(seed)
    out = []
    for x, y, z in spots:
        n = r.choice((2, 3, 3, 4))
        for i in range(n):
            a = i / n * 6.283 + r.random()
            out.append((x + math.cos(a) * .62, y + math.sin(a) * .62, z, a + math.pi, r.choice(("talk", "stand", "stand", "point"))))
    return out


def far_field(cx, cy, box):
    k = L.Kit()
    a = np.arange(64) / 64 * L.TAU
    k.flat(np.c_[cx + np.cos(a) * 5000, cy + np.sin(a) * 5000], -.12, "ms_far_ground")
    k.put("far")
    S.city(box)


def lalkuthi(mood):
    import kit_magischool_lalkuthi as K
    plan = S.read_plan(PLANS, "lalkuthi_government")
    K.build(plan)
    far_field(150, 190, (-10, -46, 310, 390))
    top, low = LALKUTHI
    way = [(150, -14), (150, 58)]
    S.crowd(walkers(way, 46, 9, 3, .12), top, low, 3)
    S.crowd(walkers([(126, 62), (117, 90), (128, 122), (150, 128), (174, 122), (183, 90), (172, 62)], 34, 5, 5, .5), top, low, 5)
    S.crowd(groups([(140, 20, .06), (163, 27, .06), (133, 62, .06), (170, 70, .06), (128, 104, .06), (178, 108, .06), (139, 128, .06), (163, 52, .06), (121, 78, .06)], 4), top, low, 7)
    S.crowd([(156.5, -12, .03, 1.75, "walk_a"), (158.0, -11.6, .03, 1.7, "walk_c"), (152.2, -9, .03, 1.5, "walk_b"), (166, -8.5, .03, 2.2, "walk_a"), (146, -12.5, .03, 1.3, "walk_c")], top, low, 11)
    r = random.Random(12)
    for f in range(1, 6):  # people on the decks
        ring = L.offset(K.ring(f, deck=True), -1.9)
        S.crowd([(*p, K.Z0 + f * 4, a + r.choice((0, math.pi)), r.choice(("stand", "talk", "walk_a"))) for p, a, _ in L.walk(ring, 11, True) if r.random() < .7], top, low, f)
    shrub_line([(150 + s * (9 + i % 3 * 1.4), 33 + i * 1.5) for s in (1,) for i in range(9)] + [(110 - i * 1.6, 27 + (i % 3) * 1.2) for i in range(12)] + [(140 + (i % 2) * 1.2, 33 + i) for i in range(6)], 2)
    for x, y, z in ((139, 70, 6.5), (166, 84, 9), (158, 40, 5.2), (120, 120, 12)):
        L.place(S.once("drone", S.drone), L.T(x, y, z, x))


def main():
    t0 = time.time()
    dusk = any(v.endswith("_dusk") for v in VIEWS)
    if dusk:
        L.GLOW.update(teal=1.3, warm=1.6)
        L.HAZE.update(colour=(.30, .24, .30), strength=.8)
    L.looks()
    L.cast("ms_far_ground", (0.16, 0.20, 0.11), .9, None, .3, 0)
    what = VIEWS[0].split("_")[0]
    if what == "lalkuthi":
        lalkuthi("dusk" if dusk else "day")
        sky((2, 262), 1.0, "dusk") if dusk else sky((42, 235), 1.0)
        # The core stands 27 m: lift the eye a little so the whole of it shows.
        V = {"lalkuthi_gate": dict(eye=(160.5, -21, 1.9), to=(149, 92, 19.5), lens=27, expose=.3),
             "lalkuthi_court": dict(eye=(183, 58, 2.3), to=(146, 112, 14.5), lens=20, expose=.3),
             "lalkuthi_bird": dict(eye=(262, -66, 96), to=(150, 118, 0), lens=26, expose=.3),
             "lalkuthi_court_dusk": dict(eye=(176, 50, 2.6), to=(143, 116, 13.5), lens=20, expose=1.0)}
    elif what == "rajhansa":
        import view_magischool_more as M
        V = M.rajhansa(sky, dusk, sys.modules[__name__])
    else:
        import view_magischool_more as M
        V = M.room(what, sky, sys.modules[__name__])
    print("BUILT", round(time.time() - t0), "s", len(bpy.data.objects), "objects", sum(len(m.polygons) for m in bpy.data.meshes), "faces", flush=True)
    for v in VIEWS:
        shoot(v, **V[v])


if __name__ == "__main__":
    main()
