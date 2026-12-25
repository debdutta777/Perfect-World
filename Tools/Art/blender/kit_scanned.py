"""Turns downloaded glTF scans (Poly Haven, CC0) into kit pieces: real size, KIT_RULES pivots and facing, one mesh each.

  blender -b --factory-startup --python build_kit.py -- --modules kit_scanned --out D:\\PWWork\\artlab\\fbx\\scan
          [--only kit.scan.brass_pot_01,...]

The models are read from PW_SCANS (default D:\\PWWork\\cc0\\polyhaven\\models). Nothing here is hand-modelled: the table
below says which nodes of a file form a piece, how it stands and how far a dense mesh is reduced. Slots are prop_<id>, whose
textures and surfaces_scan.json rows come from textures/pack_props.py.
"""
import glob
import math
import os
import random
import re

import bpy
import numpy as np
from mathutils import Matrix, Vector

from pwkit import PIECES, slot

SOURCE = os.environ.get("PW_SCANS", r"D:\PWWork\cc0\polyhaven\models")
GLASS, LAMP, UNUSED = re.compile(r"_glass$", re.I), re.compile(r"_(bulb|light)$", re.I), re.compile(r"graffiti", re.I)


def prop_name(model, material, materials):
    """Must agree with the function of the same name in textures/pack_props.py."""
    kept = {m for m in materials if not (GLASS.search(m) or LAMP.search(m) or UNUSED.search(m))}
    name = model if len(kept) == 1 else material
    return "prop_" + re.sub(r"[^a-z0-9_]", "_", name.lower())


# ------------------------------------------------------------------ reading a model
_loaded = {"model": None, "nodes": {}, "materials": []}


def load(model):
    """Imports a file once and keeps it hidden from the pieces until another model is asked for."""
    if _loaded["model"] == model:
        return _loaded["nodes"]
    for ob in _loaded["nodes"].values():
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    for im in [i for i in bpy.data.images if i.users == 0 or i.get("scan")]:
        bpy.data.images.remove(im)
    before = set(bpy.data.objects)
    path = glob.glob(os.path.join(SOURCE, model, "*.gltf"))[0]
    bpy.ops.import_scene.gltf(filepath=path, import_shading="NORMALS", merge_vertices=False)
    bpy.context.view_layer.update()
    nodes, names = {}, set()
    for ob in [o for o in bpy.data.objects if o not in before]:
        if ob.type != "MESH":
            continue
        ob["world"] = [v for row in ob.matrix_world for v in row]
        nodes[ob.name] = ob
        names |= {m.name for m in ob.data.materials}
    for ob in [o for o in bpy.data.objects if o not in before]:
        if ob.type == "MESH":
            for c in list(ob.users_collection):
                c.objects.unlink(ob)
        else:
            bpy.data.objects.remove(ob)
    for im in bpy.data.images:
        im["scan"] = True
    _loaded.update(model=model, nodes=nodes, materials=sorted(re.sub(r"\.\d{3}$", "", n) if n != "Material.008" else n for n in names))
    return nodes


def pick(model, pattern=None):
    """The nodes whose names match, never the graffiti versions (readable writing) and never a level of detail twice."""
    nodes = load(model)
    found = [o for n, o in nodes.items() if (pattern is None or re.fullmatch(pattern, n)) and not UNUSED.search(n)]
    if not found:
        raise RuntimeError(f"{model}: nothing matches {pattern}; it holds {sorted(nodes)}")
    return found


# ------------------------------------------------------------------ one node -> one clean mesh object
def lamp_faces(model, me):
    """Faces that glow in the scan's emissive map: they become a lamp surface the game can switch."""
    found = glob.glob(os.path.join(SOURCE, model, "textures", "*_emissive_*"))
    if not found or model == "ceiling_fan":
        return np.zeros(len(me.polygons), bool)
    im = bpy.data.images.load(found[0])
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    px = px.reshape(h, w, 4)[..., :3].max(2)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    start = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_start", start)
    centre = (uv[start] + uv[start + 1] + uv[start + 2]) / 3 % 1.0
    return px[(centre[:, 1] * h).astype(int) % h, (centre[:, 0] * w).astype(int) % w] > 0.4


def take(part, model, ob, move=None):
    """Copies a node into the piece with its place in the file baked in, its glass removed and its slots renamed."""
    me = ob.data.copy()
    me.name = part.name
    world = Matrix([ob["world"][i:i + 4] for i in range(0, 16, 4)])
    world = (move or Matrix.Identity(4)) @ world
    normals = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", normals)
    turn = np.array(world.to_3x3().normalized().inverted().transposed(), np.float32)
    normals = normals.reshape(-1, 3) @ turn.T
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-6)
    me.transform(world)
    if world.is_negative:
        me.flip_normals()
    for layer in list(me.uv_layers)[1:]:
        me.uv_layers.remove(layer)
    me.uv_layers[0].name = "UVMap"
    for attribute in [a.name for a in me.color_attributes]:
        me.color_attributes.remove(me.color_attributes[attribute])
    if len(me.loops) < 3_000_000:
        me.normals_split_custom_set(normals)
    out = bpy.data.objects.new(part.name, me)
    bpy.context.scene.collection.objects.link(out)

    names = [re.sub(r"\.\d{3}$", "", m.name) if m.name != "Material.008" else m.name for m in me.materials]
    glass = [i for i, n in enumerate(names) if GLASS.search(n)]
    glow = lamp_faces(model, me)
    wanted = ["lamp_warm" if LAMP.search(n) else prop_name(model, n, _loaded["materials"]) for n in names]
    index = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", index)
    slots = sorted({w for i, w in enumerate(wanted) if i not in glass}) + (["lamp_warm"] if glow.any() else [])
    slots = list(dict.fromkeys(slots))
    table = np.array([slots.index(w) if w in slots else 0 for w in wanted], np.int32)
    drop = np.isin(index, glass)
    index = np.where(glow, slots.index("lamp_warm") if glow.any() else 0, table[index]).astype(np.int32)
    me.materials.clear()
    for name in slots:
        me.materials.append(slot(name))
    me.polygons.foreach_set("material_index", index)
    if drop.any():
        me.polygons.foreach_set("select", drop)
        remove_selected(out)
    me.update()
    part.objects.append(out)
    return out


def remove_selected(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.select], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def reduce(part, ob, ratio):
    if ratio >= 1:
        return ob
    mod = ob.modifiers.new("reduce", "DECIMATE")
    mod.ratio, mod.use_collapse_triangulate = ratio, True
    part._apply(ob)
    return ob


# ------------------------------------------------------------------ standing it up
def bounds(objects):
    lo, hi = np.full(3, 9e9), np.full(3, -9e9)
    for ob in objects:
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        lo, hi = np.minimum(lo, co.min(0)), np.maximum(hi, co.max(0))
    return lo, hi


def stand(part, place="floor", turn=0.0, scale=1.0, tip=None, sink=0.0):
    """floor: centred on its footprint, on z = 0. wall: back at y = 0, bottom at z = 0. ceiling: hangs from z = 0.
    ground: flat covers, top 5 mm above z = 0. trunk: x and y stay at the root, for trees. centre: spins about itself."""
    m = Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(scale, 4)
    if tip:
        m = m @ Matrix.Rotation(math.radians(tip[0]), 4, tip[1])
    if m != Matrix.Identity(4):
        for ob in part.objects:
            keep = np.empty(len(ob.data.loops) * 3, np.float32)
            ob.data.corner_normals.foreach_get("vector", keep)
            ob.data.transform(m)
            if len(ob.data.loops) < 3_000_000:
                turnm = np.array(m.to_3x3().normalized(), np.float32)
                ob.data.normals_split_custom_set(keep.reshape(-1, 3) @ turnm.T)
    lo, hi = bounds(part.objects)
    mid = (lo + hi) / 2
    shift = {"floor": (-mid[0], -mid[1], -lo[2]), "wall": (-mid[0], -hi[1], -lo[2]), "ceiling": (-mid[0], -mid[1], -hi[2]),
             "ground": (-mid[0], -mid[1], 0.005 - hi[2]), "trunk": (0, 0, 0), "keep": (0, 0, 0),
             "hinge_left": (-lo[0], -mid[1], -lo[2]), "hinge_right": (-hi[0], -mid[1], -lo[2])}[place]
    for ob in part.objects:
        ob.data.transform(Matrix.Translation(Vector(shift) - Vector((0, 0, sink))))


def scan(piece_id, model, nodes=None, thin=None, info=None, **place):
    """Registers kit.scan.<piece_id>. thin maps a node pattern to the share of triangles it keeps."""
    def build(part):
        for ob in pick(model, nodes):
            new = take(part, model, ob)
            for pattern, ratio in (thin or {}).items():
                if re.fullmatch(pattern, ob.name):
                    reduce(part, new, ratio)
        stand(part, **place)
    PIECES["kit.scan." + piece_id] = (build, dict(source=model, place=place.get("place", "floor"), **(info or {})))


# ------------------------------------------------------------------ furniture and household
for name in ("SchoolChair_01", "SchoolDesk_01", "WoodenChair_01", "WoodenTable_01", "metal_office_desk", "drawer_cabinet",
             "plastic_monobloc_chair_01", "old_bed_frame", "painted_wooden_bench", "painted_wooden_cabinet",
             "painted_wooden_stool", "metal_stool_01", "metal_stool_02", "wooden_bookshelf_worn", "Television_01",
             "television_02", "alarm_clock_01", "desk_lamp_arm_01", "electric_stove", "vintage_electric_kettle",
             "propane_tank", "brass_pan_01", "brass_pot_01", "brass_pot_02", "wooden_bowl_01", "wicker_basket_01",
             "wooden_bucket_01", "cardboard_box_01", "plastic_crate_01", "plastic_crate_02", "plastic_crate_03", "barrel_03",
             "trashbag", "metal_toolbox", "planter_box_01", "planter_pot_clay", "utility_box_01", "utility_box_02"):
    scan(name.lower(), name)
for name in ("wall_clock", "vintage_telephone_wall_clock", "power_box_01", "industrial_wall_lamp", "rollershutter_door",
             "rollershutter_window_01"):
    scan(name, name, place="wall")
scan("concrete_road_barrier", "concrete_road_barrier", thin={".*": 0.35})
scan("street_lamp_01", "street_lamp_01")
scan("street_lamp_02", "street_lamp_02", place="wall")

scan("hanging_industrial_lamp", "hanging_industrial_lamp", place="ceiling")
scan("ceiling_fan", "ceiling_fan", place="ceiling")
scan("binder_notebook_open", "binder_notebook", "binder_notebook")
scan("binder_notebook_closed", "binder_notebook", "binder_notebook_closed")
scan("pot_enamel_01", "pot_enamel_01")
scan("pot_enamel_01_open", "pot_enamel_01", "pot_enamel_01_base")
scan("wooden_crate_01", "wooden_crate_01")
scan("wooden_crate_02", "wooden_crate_02", turn=90)
scan("wooden_crate_02_open", "wooden_crate_02", "wooden_crate_02_crate", turn=90)
scan("wicker_basket_02", "wicker_basket_02")
scan("wicker_basket_02_open", "wicker_basket_02", "wicker_basket_02_base")
scan("metal_trash_can", "metal_trash_can", "metal_trash_can(_(lid|handle_.*))?")
scan("metal_trash_can_rust", "metal_trash_can", "metal_trash_can_rust(_(lid|handle_.*))?")
scan("fire_hydrant", "fire_hydrant", "fire_hydrant(_(cap_0\\d|chain))?", thin={".*": 0.5})
scan("fire_hydrant_aged", "fire_hydrant", "fire_hydrant.*_aged", thin={".*": 0.5})
scan("large_iron_gate", "large_iron_gate")
scan("large_iron_gate_leaf_left", "large_iron_gate", "large_iron_gate_left_door", place="hinge_left")
scan("large_iron_gate_leaf_right", "large_iron_gate", "large_iron_gate_right_door", place="hinge_right")

# ------------------------------------------------------------------ books, tea things, food
scan("book_set", "book_encyclopedia_set_01", ".*book(0\\d|10)", thin={".*": 0.4})
for k, n in enumerate(("01", "02", "07", "13")):
    scan("book_" + "abcd"[k], "book_encyclopedia_set_01", f".*book{n}")
for piece_id, nodes in (("tea_teapot", "teapot_01(_lid)?"), ("tea_cup", "cup_small_01"), ("tea_saucer", "saucer_circular_04"),
                        ("tea_sugar_bowl", "sugar_cup_01(_lid)?"), ("tea_plate_round", "plate_large_circular_03"),
                        ("tea_plate_square", "plate_large_square_01")):
    scan(piece_id, "tea_set_01", "tea_set_01_" + nodes)


def cup_on_saucer(part):
    """In the file they stand side by side. The cup's foot is centred on the saucer and rests in its well."""
    cup, saucer = (take(part, "tea_set_01", pick("tea_set_01", "tea_set_01_" + n)[0]) for n in ("cup_small_01", "saucer_circular_04"))

    def points(ob):
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", co)
        return co.reshape(-1, 3)
    c, s = points(cup), points(saucer)
    foot = c[c[:, 2] < c[:, 2].min() + 0.003]
    foot = (foot.min(0) + foot.max(0)) / 2
    middle = (s.min(0) + s.max(0)) / 2
    saucer.data.transform(Matrix.Translation((-middle[0], -middle[1], -s[:, 2].min())))
    s = points(saucer)
    well = s[(np.hypot(s[:, 0], s[:, 1]) < 0.025) & (s[:, 2] > 0.002)]
    cup.data.transform(Matrix.Translation((-foot[0], -foot[1], float(well[:, 2].max()) - c[:, 2].min())))


PIECES["kit.scan.tea_cup_and_saucer"] = (cup_on_saucer, dict(source="tea_set_01", place="floor"))
scan("bananas_bunch", "bananas", "bananas_bunch", thin={".*": 0.5})
for letter in "abcd":
    scan("banana_" + letter, "bananas", "bananas_" + letter)
for name in ("food_apple_01", "food_lychee_01", "food_pomegranate_01", "yellow_onion"):
    scan(name, name)
for name in ("lemon", "sweet_potato"):  # scanned standing on end
    scan(name, name, tip=(90, "Y"))

# ------------------------------------------------------------------ plants
scan("potted_plant_01", "potted_plant_01", thin={".*pebbles": 0.2, ".*leaves": 0.45})
scan("potted_plant_01_pot", "potted_plant_01", "potted_plant_01_(pot|pebbles)", thin={".*pebbles": 0.2})
scan("potted_plant_02", "potted_plant_02", thin={".*dirt": 0.12})
scan("potted_plant_02_pot", "potted_plant_02", "potted_plant_02_(pot|dirt)", thin={".*dirt": 0.12})
scan("potted_plant_04", "potted_plant_04")
for letter in "abcd":
    scan("fern_" + letter, "fern_02", "fern_02_" + letter, place="floor")
    scan("shrub_tall_" + letter, "shrub_02", "shrub_02_" + letter)
    scan("shrub_herb_" + letter, "shrub_03", "shrub_03_" + letter)
for letter in "abcde":
    scan("weed_" + letter, "weed_plant_02", f"weed_plant_02_{letter}_LOD0")
for nodes in ("tall_a", "tall_b", "medium_a", "medium_b", "small_a", "small_b"):
    scan("nettle_" + nodes, "nettle_plant", f"nettle_plant_{nodes}_LOD0")
for nodes in ("large_a", "large_b", "large_c", "mid_a", "mid_b", "mid_c", "small_a", "small_b", "tall_a", "tall_b", "tall_c"):
    scan("grass_" + nodes, "grass_medium_01", f"grass_medium_01_{nodes}_LOD0")


# ------------------------------------------------------------------ trees
def islands(me):
    """Labels each connected patch of a mesh by its position-welded vertices. Returns one label per triangle."""
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    _, weld = np.unique(np.round(co.reshape(-1, 3) * 2e4).astype(np.int64), axis=0, return_inverse=True)
    tri = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", tri)
    tri = weld.ravel()[tri].reshape(-1, 3)
    label = np.arange(tri.max() + 1)
    while True:
        least = label[tri].min(1)
        fresh = label.copy()
        np.minimum.at(fresh, tri.ravel(), np.repeat(least, 3))
        fresh = fresh[fresh]
        if (fresh == label).all():
            return np.unique(label[tri[:, 0]], return_inverse=True)[1].ravel()
        label = fresh


def thin_out(ob, keep, grow, smaller_than=None, seed=7):
    """Removes whole leaves or twigs at random and enlarges the rest a little about their own middle, so the crown keeps
    its cover. Patches with more triangles than smaller_than are always kept."""
    me = ob.data
    which = islands(me)
    count = np.bincount(which)
    rng = np.random.default_rng(seed)
    stay = rng.random(len(count)) < keep
    if smaller_than:
        stay |= count > smaller_than
    tri = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", tri)
    owner = np.zeros(len(me.vertices), np.int64)
    owner[tri] = np.repeat(which, 3)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    n = np.maximum(np.bincount(owner, minlength=len(count)), 1)
    middle = np.stack([np.bincount(owner, co[:, a], len(count)) / n for a in range(3)], 1)[owner]
    scale = np.where((count > smaller_than)[owner], 1.0, grow) if smaller_than else np.full(len(co), grow)
    me.vertices.foreach_set("co", (middle + (co - middle) * scale[:, None]).astype(np.float32).ravel())
    me.polygons.foreach_set("select", ~stay[which])
    remove_selected(ob)
    return int(stay.sum()), len(count)


def separate_by_slot(part, ob):
    """One object per material, so leaves, twigs and trunk can be reduced differently."""
    out = []
    for i, material in enumerate(ob.data.materials):
        new = bpy.data.objects.new(part.name, ob.data.copy())
        bpy.context.scene.collection.objects.link(new)
        index = np.empty(len(new.data.polygons), np.int32)
        new.data.polygons.foreach_get("material_index", index)
        new.data.polygons.foreach_set("select", index != i)
        remove_selected(new)
        index = np.zeros(len(new.data.polygons), np.int32)
        new.data.materials.clear()
        new.data.materials.append(material)
        new.data.polygons.foreach_set("material_index", index)
        out.append(new)
    part.objects.remove(ob)
    me = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def tree(piece_id, model, plan, budget=400_000):
    """plan: slot ending -> (share of patches kept, enlargement, patches larger than this always stay, target triangles)."""
    def build(part):
        whole = take(part, model, pick(model)[0])
        for ob in separate_by_slot(part, whole):
            name = ob.data.materials[0].name
            before = len(ob.data.polygons)
            for ending, (keep, grow, always, target) in plan.items():
                if name.endswith(ending):
                    if keep < 1:
                        thin_out(ob, keep, grow, always)
                    if len(ob.data.polygons) > target:
                        reduce(part, ob, target / len(ob.data.polygons))
                    break
            else:
                raise RuntimeError(f"{model}: no plan for slot {name}")
            print(f"TREE {piece_id} {name}: {before} -> {len(ob.data.polygons)} triangles", flush=True)
            part.objects.append(ob)
        total = sum(len(o.data.polygons) for o in part.objects)
        if total > budget:
            raise RuntimeError(f"{piece_id}: {total} triangles is over the budget")
        stand(part, place="trunk")
    PIECES["kit.scan." + piece_id] = (build, dict(source=model, place="trunk", foliage=True))


tree("tree_small_02", "tree_small_02", {"_leaves": (0.55, 1.28, None, 270_000), "_branches": (1, 1, None, 60_000), "_trunk": (1, 1, None, 22_000)})
tree("island_tree_02", "island_tree_02", {"_leaves": (0.6, 1.25, None, 230_000), "_branches": (0.7, 1, None, 90_000), "_02": (1, 1, None, 22_000)})
tree("jacaranda_tree", "jacaranda_tree", {"_leaves": (0.5, 1.32, None, 240_000), "_branches": (0.4, 1.0, 1000, 95_000), "_trunk": (1, 1, None, 40_000)})


# ------------------------------------------------------------------ electricity poles
POLES = "modular_electricity_poles"


def pole(piece_id, nodes, axis=None, floor=False):
    """A pole, or a part to add to one. Every part keeps x = y = 0 on the axis of the pole it is bolted to; its own fixing
    height is z = 0, unless it stands on the floor. Insulators and fuse boxes face -Y."""
    def build(part):
        at = pick(POLES, axis or nodes)[0]["world"]
        home = Matrix.Translation((-at[3], -at[7], 0.0 if floor else -at[11]))
        for ob in pick(POLES, nodes):
            take(part, POLES, ob, home)
        if floor:
            low = float(bounds(part.objects)[0][2])
            for ob in part.objects:
                ob.data.transform(Matrix.Translation((0, 0, -low)))
    PIECES["kit.scan." + piece_id] = (build, dict(source=POLES, place="pole axis, foot at z = 0" if floor else "pole axis, fixing height at z = 0"))


for piece_id, k in (("pole_fuses_and_stay", 1), ("pole_two_arms", 2), ("pole_corner", 3)):
    pole(piece_id, f"preset_0{k}_.*", f"preset_0{k}_pole", floor=True)
for piece_id, node in (("pole_bare_5m", "pole_small"), ("pole_bare_6m", "pole"), ("pole_bare_7m", "pole_large")):
    pole(piece_id, node, floor=True)
for piece_id, node in (("pole_arm_large_double", "connection_large_01"), ("pole_arm_large", "connection_large_02"),
                       ("pole_arm_offset", "connection_large_offset_02"), ("pole_arm_small_double", "connection_small_01"),
                       ("pole_arm_small", "connection_small_02"), ("pole_insulators_large", "insulators_large"),
                       ("pole_insulator", "insulator_01"), ("pole_wall_insulator", "connection_single_01"),
                       ("pole_fuses_small", "fuse_01"), ("pole_fuses_large", "fuse_02"), ("pole_junction_box", "transformer_01"),
                       ("pole_cap", "cap")):
    pole(piece_id, node)


# ------------------------------------------------------------------ manhole cover without its raised word
def manhole(part):
    """The cover carries five raised letters, each its own small patch of mesh; they come off."""
    for ob in pick("water_manhole_cover"):
        new = take(part, "water_manhole_cover", ob)
        which = islands(new.data)
        count = np.bincount(which)
        if len(count) > 1:
            new.data.polygons.foreach_set("select", (count < 300)[which])
            remove_selected(new)
    stand(part, place="ground")


PIECES["kit.scan.water_manhole_cover"] = (manhole, dict(source="water_manhole_cover", place="ground"))
