"""A piece of renewed street put together from the kit.renew* pieces, to judge them side by side. A picture for review, never game geometry.

  blender -b -t 3 --factory-startup --python view_renew_street.py -- <out folder> [day,dusk,arcade,shop,corner,balcony] [samples]

North side: an arcaded house with a bookshop, then houses of the mansion street. South side: plain city houses. Rails in setts, kerbs, lamps, trees.
Colours come from Data/Content/city_style/city_style.kolkata_renewed.json.draft through the same hash as RenewStyle.cpp."""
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
import kit_renewhouse  # noqa: E402,F401
import kit_renewshop  # noqa: E402,F401
import kit_renewstreet  # noqa: E402,F401
import kit_renewtrees  # noqa: E402,F401
import view_renew_looks as looks  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, VIEWS, SAMPLES = ARGS[0], (ARGS[1] if len(ARGS) > 1 else "day,dusk,arcade,shop").split(","), int(ARGS[2]) if len(ARGS) > 2 else 64
ART = os.path.join(HERE, "..")
SIGNS = "D:/PWWork/artlab/renew/signs"
STYLE = json.load(open(os.path.join(HERE, "../../../Data/Content/city_style/city_style.kolkata_renewed.json.draft"), encoding="utf-8"))
PAL = {p["id"]: p for p in STYLE["palettes"]}
MESH, LIGHTS = {}, []
for _ob in list(bpy.data.objects):
    bpy.data.objects.remove(_ob)


def mix(seed, a, b=0):
    h = (seed ^ (a * 0x9E3779B1) ^ (b * 0x85EBCA77)) & 0xFFFFFFFF
    h ^= h >> 16
    h = h * 0x7FEB352D & 0xFFFFFFFF
    h ^= h >> 15
    h = h * 0x846CA68B & 0xFFFFFFFF
    return h ^ (h >> 16)


def pick(rows, r):
    r %= sum(q["weight"] for q in rows)
    for q in rows:
        if r < q["weight"]:
            return q["surface"]
        r -= q["weight"]


def mesh(pid):
    if pid not in MESH:
        ob, _info = pwkit.build(pid)
        MESH[pid] = ob.data
        bpy.data.objects.remove(ob)
    return MESH[pid]


def put(pid, m, swap=None, sx=1.0):
    ob = bpy.data.objects.new(pid, mesh(pid))
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = m @ Matrix.Diagonal((sx, 1, 1, 1))
    for s in ob.material_slots:
        if swap and s.material.name in swap:
            new = pwkit.slot(swap[s.material.name])
            s.link = "OBJECT"
            s.material = new
    return ob


def slab(lo, hi, mat):
    p = pwkit.Part("slab", 3)
    ob = p.box(lo, hi, mat, bevel=0.0, grain="x")
    return ob


class House:
    """bays of 2.4 m. at: matrix of its left foot corner seen from the street, front toward -Y."""

    def __init__(self, at, seed, palette, bays, floors, wall=None):
        self.at, self.seed, self.pal, self.bays, self.floors = at, seed, PAL[palette], bays, floors
        self.wall = wall or pick(self.pal["walls"], mix(seed, 1))
        self.trim, self.shutter, self.iron = (pick(self.pal[k], mix(seed, i)) for k, i in (("trims", 2), ("shutters", 3), ("irons", 4)))
        self.rail = pick(self.pal["rails"], mix(seed, 5))
        self.swap = {"renew_lime_cream": self.wall, "renew_stucco_trim": self.trim, "renew_shutter_green": self.shutter, "renew_iron_paint": self.iron,
                     "renew_lime_foot": self.pal["foot"] or self.wall}
        self.w = bays * 2.4

    def put(self, pid, x, z, y=0.0, sx=1.0, more=None):
        return put(pid, self.at @ Matrix.Translation((x, y, z)), {**self.swap, **(more or {})}, sx)

    def solid(self, x0, x1, z0, z1, y0=0.0, y1=0.30, mat=None):
        ob = slab((x0, y0, z0), (x1, y1, z1), mat or self.wall)
        ob.matrix_world = self.at @ ob.matrix_world

    def upper(self, z, kinds, balconies=(), planters=(), y=0.0):
        for i in range(self.bays):
            x = 1.2 + 2.4 * i
            kind = kinds[i % len(kinds)]
            self.put("kit.renewhouse.wall_bay_240_" + kind[0], x, z, y)
            sill = {"tall": 0, "fan": 0.55, "window": 0.75, "paired": 0.50}.get(kind[0], 0)
            if kind[1]:
                self.put("kit.renewhouse." + kind[1], x, z + sill, y)
            if i in balconies:
                self.put("kit.renewhouse.balcony_" + self.rail, x, z, y)
                if i in planters:
                    self.put("kit.renewhouse.bougainvillea_balcony" if (i + self.seed) % 3 == 0 else "kit.renewhouse.rail_planter", x, z, y)
        self.solid(0, self.w, z, z + 3.35, y + 1.2, y + 1.3, "northfacade_room_back")

    def across(self, pid, z, y=0.0, unit=2.0):
        n = max(1, round(self.w / unit))
        for i in range(n):
            self.put(pid, self.w * (i + 0.5) / n, z, y, sx=self.w / n / unit)

    def crown(self, z, cornice, parapet, y=0.0):
        self.across("kit.renewhouse." + cornice, z, y)
        self.solid(0, self.w, z, z + 0.5, y + 0.0, y + 0.3)
        self.across("kit.renewhouse." + parapet, z + 0.46, y + 0.05)
        self.solid(0.0, self.w, z + 0.2, z + 0.3, y + 0.1, y + 9.0, "renew_oxide_floor")
        self.solid(0.0, 0.2, 0, z + 0.4, y + 0.3, y + 9.0)
        self.solid(self.w - 0.2, self.w, 0, z + 0.4, y + 0.3, y + 9.0)

    def shops(self, kinds, y=0.0, signs=(), z=0.0, awn=()):
        n = len(kinds)
        for i, kind in enumerate(kinds):
            x = self.w * (i + 0.5) / n
            if kind == "door":
                self.put("kit.renewhouse.house_door_double", x, z + 0.15, y)
            elif kind == "shut":
                self.put("kit.renewhouse.shutter_closed_a", x, z, y)
            else:
                self.put("kit.renewshop.front_" + kind, x, z, y)
                LIGHTS.append((self.at @ Vector((x, y - 0.24, z + 1.95)), 16, (1.0, 0.72, 0.42), 0.30, "shop"))
                board = next((k for k, s in enumerate(STYLE["signs"]) if k in signs and s["shop"] == kind), None)
                if board is not None:
                    s = STYLE["signs"][board]
                    ob = self.put(s["board"], x, z + 2.52, y - 0.02, sx=2.5 / 3.0)
                    lettered(ob, os.path.join(SIGNS, f"{board:02d}_{s['shop']}.png"), 2.89, 0.052, 0.346)
                    for d in (-0.8, 0.0, 0.8):
                        LIGHTS.append((self.at @ Vector((x + d, y - 0.24, z + 2.93)), 5, (1.0, 0.76, 0.48), 0.05, "sign"))
            if i in awn:
                self.put("kit.renewshop.awning_260", x, z + 0.10, y - 0.30, more={"renew_canvas_indigo": pick(self.pal["awnings"], mix(self.seed, 6, i))})


def lettered(ob, png, w, z0, h):
    for s in ob.material_slots:
        if s.material.name != "sign_face" or not os.path.exists(png):
            continue
        m = bpy.data.materials.new("lettering")
        m.use_nodes = True
        nt = m.node_tree
        co, mp, im = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexImage")
        im.image, im.projection, im.extension = bpy.data.images.load(png, check_existing=True), "FLAT", "EXTEND"
        sep, com = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(co.outputs["Object"], sep.inputs[0])
        nt.links.new(sep.outputs[0], com.inputs[0])
        nt.links.new(sep.outputs[2], com.inputs[1])
        mp.inputs["Scale"].default_value = (1 / w, 1 / h, 1)
        mp.inputs["Location"].default_value = (0.5, -z0 / h, 0)
        nt.links.new(com.outputs[0], mp.inputs[0])
        nt.links.new(mp.outputs[0], im.inputs[0])
        b = nt.nodes["Principled BSDF"]
        nt.links.new(im.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.35
        s.link = "OBJECT"
        s.material = m


T = Matrix.Translation
NORTH = T((0, 0, 0.17))
ROAD0, ROAD1, SOUTH_Y = -3.6, -15.0, -18.6


def street():
    # ground: road, two tracks in setts, kerbs, footpaths
    for y0, y1 in ((ROAD1, -10.75), (-8.05, -7.95), (-5.25, ROAD0)):
        slab((-14, y0, -0.2), (62, y1, 0.0), "renew_asphalt")
    for y in (-9.4, -6.6):
        for i in range(37):
            put("kit.renewstreet.track_sett_straight", T((-14 + 2 * i, y, 0)))
    for i in range(37):
        put("kit.renewstreet.kerb_200", T((-13 + 2 * i, ROAD0, 0)))
        put("kit.renewstreet.kerb_200", T((-13 + 2 * i, ROAD1, 0)) @ Matrix.Rotation(math.pi, 4, "Z"))
    slab((-14, ROAD0 + 0.055, 0.0), (62, 1.5, 0.168), "renew_sandstone_flag")
    slab((-14, SOUTH_Y - 1.5, 0.0), (62, ROAD1 - 0.055, 0.168), "renew_sandstone_flag")

    # north side, 1: the arcaded corner house with the bookshop
    a = House(NORTH @ T((0, 0, 0)), 11, "books_street", 7, 3, "renew_lime_cream")
    n = 4
    for i in range(n + 1):
        a.put("kit.renewhouse.arcade_pier" if i in (0, n) else "kit.renewhouse.arcade_column", a.w * i / n, 0, -3.0)
        LIGHTS.append((a.at @ Vector((a.w * (min(i, n - 1) + 0.5) / n, -1.6, 3.25)), 22, (1.0, 0.70, 0.40), 0.12, "arcade"))
    for i in range(n):
        a.put("kit.renewhouse.arcade_arch_420", a.w * (i + 0.5) / n, 2.35, -3.23, sx=a.w / n / 4.2)
    a.solid(0, a.w, 0, 3.72, 0.0, 0.3)
    a.solid(0, a.w, 3.60, 3.72, -3.2, 0.3, "renew_paint_cream")
    a.shops(["book", "book", "paper", "door", "tea"], 0.0, (6, 4, 0))
    kinds = (("tall", "window_louvred_tall"), ("tall", "window_louvred_tall_closed"), ("tall", "window_louvred_tall_open"))
    a.upper(3.72, kinds, (1, 3, 5), (1, 5), -3.23)
    a.across("kit.renewhouse.floor_band_200", 7.02, -3.23)
    a.upper(7.07, (("fan", "window_half_louvre_fan"),), (), (), -3.23)
    a.crown(10.42, "cornice_bracketed_200", "parapet_balustrade_200", -3.23)

    # north side, 2 to 5
    x = a.w + 0.02
    for k, (seed, bays, floors, wall, shops, signs, awn) in enumerate((
            (23, 4, 3, "renew_lime_rose", ["sweets", "door", "tea"], (9, 1), (0,)), (5, 5, 2, "renew_lime_white", ["door", "clock", "paper", "shut"], (2, 5), (2,)),
            (37, 4, 3, "renew_lime_ochre", ["tea", "door", "book"], (0, 8), ()), (41, 5, 3, "renew_lime_sage", ["shut", "sweets", "door", "clock"], (10, 3), (1,)))):
        h = House(NORTH @ T((x, 0, 0)), seed, "mansion_street", bays, floors, wall)
        h.solid(0, h.w, 0, 3.55, 0.0, 0.3)
        h.solid(0, h.w, 0, 0.62, -0.012, 0.0, "renew_lime_foot")
        h.shops(shops, 0.0, signs, 0.0, awn)
        h.across("kit.renewhouse.floor_band_200", 3.45)
        z = 3.55
        for f in range(floors - 1):
            style = kinds if (f + k) % 2 == 0 else ((("fan", "window_half_louvre_fan"), ("tall", "window_louvred_tall")) if k % 2 else (("paired", "window_paired_arched"), ("tall", "window_louvred_tall_closed")))
            tall = [i for i in range(bays) if style[i % len(style)][0] == "tall"]
            some = [i for i in tall if mix(seed, 40 + f, i) % 100 < 62]
            h.upper(z, style, some, [i for i in some if mix(seed, 60 + f, i) % 100 < 55])
            z += 3.35
            if f < floors - 2:
                h.across("kit.renewhouse.floor_band_200", z - 0.06)
        h.crown(z, ("cornice_dentil_200", "cornice_bracketed_200")[k % 2], ("parapet_pierced_200", "parapet_balustrade_200")[k % 2])
        if k == 1:
            h.put("kit.renewhouse.roof_pavilion", h.w * 0.5, z + 0.3, 3.2)
        x += h.w + 0.02

    # south side, seen from the back of the picture and across the street
    x = 60.0
    for k, (seed, bays, wall) in enumerate(((51, 5, "renew_lime_straw"), (61, 5, "renew_brick_front"), (67, 4, "renew_lime_white"), (71, 5, "renew_lime_sage"), (83, 5, "renew_lime_cream"))):
        h = House(T((x, SOUTH_Y, 0.17)) @ Matrix.Rotation(math.pi, 4, "Z"), seed, "plain_city", bays, 3, wall)
        h.solid(0, h.w, 0, 3.55, 0.0, 0.3)
        h.solid(0, h.w, 0, 0.62, -0.012, 0.0, "renew_lime_foot" if "brick" not in wall else "renew_granite")
        h.shops((["paper", "door", "sweets"], ["tea", "shut", "door", "clock"])[k % 2], 0.0, (5, 10) if k % 2 == 0 else (1, 3), 0.0, (0,))
        h.across("kit.renewhouse.floor_band_200", 3.45)
        h.upper(3.55, kinds, (1, 3), (1,))
        h.upper(6.90, (("fan", "window_half_louvre_fan"), ("tall", "window_louvred_tall")), (1, 3), (3,))
        h.crown(10.25, "cornice_dentil_200", "parapet_balustrade_200")
        x -= h.w + 0.02

    # street furniture
    for i, xx in enumerate((-9.0, 3.2, 15.4, 27.6, 39.8, 52.0)):
        for s, y in ((1, ROAD0 + 0.62), (-1, ROAD1 - 0.62)):
            m = T((xx + (6 if s < 0 else 0), y, 0.17)) @ (Matrix() if s > 0 else Matrix.Rotation(math.pi, 4, "Z"))
            put("kit.renewstreet.lamp_street", m)
            LIGHTS.append((m @ Vector((0, -0.90, 5.36)), 120, (1.0, 0.66, 0.34), 0.10, "lamp"))
    trees = [(21.4, "neem_l0"), (33.6, "radhachura_l0"), (46.0, "neem_l0")]
    for xx, kind in trees:
        put("kit.renewstreet.tree_grille_150", T((xx, ROAD0 + 0.95, 0.17)))
        put("kit.renewtrees." + kind, T((xx, ROAD0 + 0.95, 0.17)) @ Matrix.Rotation(xx, 4, "Z"))
    for xx, kind in ((9.0, "radhachura_l0"), (21.0, "neem_l0"), (34.0, "krishnachura_l0"), (-4.0, "neem_l0")):
        put("kit.renewstreet.tree_grille_150", T((xx, ROAD1 - 0.95, 0.17)))
        put("kit.renewtrees." + kind, T((xx, ROAD1 - 0.95, 0.17)) @ Matrix.Rotation(xx, 4, "Z"))
    turned = Matrix.Rotation(math.pi, 4, "Z")
    put("kit.renewstreet.planter_long_200", T((25.0, ROAD0 + 0.62, 0.17)))
    put("kit.renewstreet.bench_180", T((29.6, ROAD0 + 0.55, 0.17)) @ turned)
    put("kit.renewstreet.planter_long_200", T((37.0, ROAD0 + 0.62, 0.17)))
    put("kit.renewstreet.bin_pair", T((19.0, ROAD0 + 0.5, 0.17)))
    put("kit.renewstreet.water_tap", T((13.0, ROAD1 - 1.0, 0.17)))
    put("kit.renewstreet.bench_180", T((5.0, ROAD1 - 0.6, 0.17)))
    put("kit.renewshop.shop_bench_plants", T((19.9, 0.0, 0.17)))
    for xx in (17.5, 26.6, 38.6):
        put("kit.renewstreet.planter_pot", T((xx, -0.42, 0.17)))
    for i in range(3):
        put("kit.renewstreet.cycle_hoop", T((41.0 + i * 0.8, ROAD0 + 0.6, 0.17)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    guests()


def guests():
    """The tram and the taxi are pieces of other families; they show scale and colour."""
    for path, m in (("D:/PWWork/artlab/fbx/transit/SM_transit_tram_static.fbx", T((27, -6.6, 0)) @ Matrix.Rotation(math.pi, 4, "Z")),
                    ("D:/PWWork/artlab/fbx/transit/review/SM_vehicle_taxi_static.fbx", T((12.5, -12.7, 0)))):
        if not os.path.exists(path):
            continue
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=path)
        for ob in set(bpy.data.objects) - before:
            ob.matrix_world = m @ ob.matrix_world


def lamps(kinds, k):
    for at, watts, colour, r, kind in LIGHTS:
        if kind not in kinds:
            continue
        d = bpy.data.lights.new("l", "POINT")
        d.energy, d.color, d.shadow_soft_size = watts * k, colour, r
        ob = bpy.data.objects.new("l", d)
        ob.location = at
        bpy.context.scene.collection.objects.link(ob)


def sky(day):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt, bg = w.node_tree, w.node_tree.nodes["Background"]
    if day:
        t = nt.nodes.new("ShaderNodeTexSky")
        kinds = [e.identifier for e in t.bl_rna.properties["sky_type"].enum_items]
        t.sky_type = "NISHITA" if "NISHITA" in kinds else "MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in kinds else kinds[0]
        t.sun_elevation, t.sun_rotation, t.sun_disc = math.radians(38), math.radians(205), False
        nt.links.new(t.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.13
        s = bpy.data.lights.new("sun", "SUN")
        s.energy, s.angle, s.color = 3.4, math.radians(0.7), (1.0, 0.92, 0.80)
        o = bpy.data.objects.new("sun", s)
        o.rotation_euler = (math.radians(50), 0, math.radians(-32))
        sc.collection.objects.link(o)
    else:
        g, c, mp, r = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB"))
        nt.links.new(g.outputs["Generated"], c.inputs[0])
        nt.links.new(c.outputs[2], r.inputs[0])
        e = r.color_ramp.elements
        e[0].position, e[0].color = 0.0, (0.30, 0.27, 0.36, 1)
        e[1].position, e[1].color = 0.55, (0.030, 0.070, 0.20, 1)
        m = e.new(0.16)
        m.color = (0.11, 0.17, 0.36, 1)
        nt.links.new(r.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.55


CAMERAS = {  # place, target, lens, night
    "day": ((-6.0, -12.6, 1.72), (24.0, -4.6, 3.9), 26, False), "dusk": ((-6.0, -12.6, 1.72), (24.0, -4.6, 3.6), 26, True),
    "arcade": ((1.4, -1.9, 1.65), (14.0, -1.3, 1.75), 24, True), "shop": ((21.8, -4.4, 1.65), (18.9, 0.0, 1.62), 30, True),
    "corner": ((17.0, -13.6, 1.8), (28.0, 0.0, 5.4), 24, False), "balcony": ((22.0, -8.4, 6.2), (27.5, 0.0, 5.4), 32, False),
    "south": ((26.0, -4.4, 1.7), (12.0, -18.0, 4.2), 24, False)}


def shoot(name, rows):
    sc = bpy.context.scene
    at, to, lens, night = CAMERAS[name]
    for ob in list(bpy.data.objects):
        if ob.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(ob)
    looks.fix(rows, glow=2.5 if night else 0.35, wet=0.72 if night else 0.0)
    sky(not night)
    if night:
        lamps(("lamp", "arcade", "shop", "sign"), 1.0)
    else:
        lamps(("shop", "arcade"), 0.9)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens, cam.location = lens, at
    cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = SAMPLES, True
    sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 6, 24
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
    sc.view_settings.exposure = 0.9 if night else 0.15
    sc.render.filepath = os.path.join(OUT, f"renew_scene_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("VIEW", name, flush=True)


street()
_table = []
for _f in sorted(os.listdir(ART)):
    if _f.startswith("surfaces") and _f.endswith(".json"):
        _table += json.load(open(os.path.join(ART, _f), encoding="utf-8"))["surfaces"]
print("BUILT", len(MESH), "pieces,", len(bpy.data.objects), "objects", flush=True)
for _v in VIEWS:
    shoot(_v, _table)
