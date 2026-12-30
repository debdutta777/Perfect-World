"""Assembles one four-storey corner house from the north facade kit and photographs it. Registers no pieces.

  blender -b -t 2 --factory-startup --python kit_northfacade_house.py -- build  <scene.blend> <placements.json> <piece cache.blend> [pieces to model again]
      (stops after 80 seconds with the pieces so far in the cache and prints MORE; run it again until it prints HOUSE)
  blender -b -t 2 --factory-startup --python kit_northfacade_house.py -- render <scene.blend> <textures> <out prefix> eye,far,close [samples]
      (the view name "file" also saves <out prefix>.blend with its pictures packed, for a person to open)

The placement list is what a game-side layout would hold: piece id, position in metres, yaw in degrees, scale. Rows marked "context" are
neighbours and street dressing for the pictures only."""
import json
import math
import os
import random
import sys
import time

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pwkit  # noqa: E402

ROWS, BLOCKS = [], []
N = "kit.northfacade."


def put(pid, x, y, z, yaw=0.0, scale=(1, 1, 1), side=False, context=False, skin=None, trim=None, swap=None):
    """side=True: x runs along the side street wall from the corner, y is the distance behind its face."""
    from kit_northfacade_d import TURN
    if side:
        v = Matrix.Rotation(math.radians(TURN), 4, "Z") @ Vector((x, y, z))
        x, y, z, yaw = v.x, v.y, v.z, yaw + TURN
    ROWS.append(dict(piece=pid if pid.startswith("kit.") else N + pid, at=[round(x, 4), round(y, 4), round(z, 4)], yaw=round(yaw, 3), scale=list(scale), context=context, **(dict(skin=skin) if skin else {}), **(dict(trim=trim) if trim else {}), **(dict(swap=swap) if swap else {})))


def run(pid, x0, x1, z, side=False, unit=2.0, y=0.0, worn=()):
    """Fills a length with whole tiles, stretched or squeezed by at most about 15 percent; tiles numbered in `worn` use the broken version."""
    n = max(1, round((x1 - x0) / unit))
    w = (x1 - x0) / n
    for i in range(n):
        put(pid + ("_worn" if i in worn else ""), x0 + w * (i + 0.5), y, z, scale=(w / unit, 1, 1), side=side)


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
        put("arcade_arch_240_plain", x, 0, 2.65)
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
    put("veranda_left_240", -6.10, 0, F1)                    # columns and brackets on the arcade's own lines: -7.25, -4.90, -2.56
    put("veranda_right_240", -3.70, 0, F1)
    put("balcony_cast_iron", -1.38, 0, F2)
    put("balcony_rusted_repaired", -3.75, 0, F3)
    put("balcony_enclosed_louvred", 1.50, 0, F1, side=True)
    put("balcony_masonry", 1.50, 0, F3, side=True)
    # Storey bands, quoins, cornice, parapets
    for z in (F1, F2, F3):
        run("kit.facade.floor_band_200", -2.4 if z == F1 else -FRONT, -0.45, z - 0.16)
        run("kit.facade.floor_band_200", 0.45, SIDE, z - 0.16, side=True)
    for i in range(22):
        kind = {1: "_c", 4: "_b", 7: "_b", 9: "_c", 13: "_b", 16: "_c", 19: "_b", 2: "_d", 5: "_d", 8: "_d", 11: "_d", 14: "_d", 17: "_d", 20: "_d"}.get(i, "")
        put("quoin_75_060" + kind, 0, 0, i * 0.623, scale=(1, 1, 1.038))
    put("cornice_dentil_corner_75", 0, 0, ROOF - 0.42)
    run("cornice_dentil_200", -FRONT, -0.5, ROOF - 0.42, worn=(1,))
    run("cornice_dentil_200", 0.5, SIDE, ROOF - 0.42, side=True)
    put("parapet_balustrade_corner_75", 0, 0, ROOF)
    run("parapet_balustrade_200", -FRONT + 0.28, -0.5, ROOF, worn=(2,))
    put("parapet_balustrade_end_left", -FRONT, 0, ROOF)
    run("parapet_pierced_200", 0.5, SIDE - 0.28, ROOF, side=True)
    put("parapet_pierced_end_right", SIDE, 0, ROOF, side=True)
    # Services
    put("ac_split_outdoor", -2.44, 0, F3 - 0.10)             # between balcony and box grille; its pipes enter below the sill
    put("ac_split_outdoor", 4.73, 0, F1 + 0.02, side=True)
    put("dish_aerial", -5.934, -0.022, ROOF + 0.47)          # bolted to the solid post in the middle of the first parapet length
    for z in (0.75, 3.75, 6.75, 9.75):
        put("kit.facade.drain_pipe_300", 5.50, 0, z, side=True)
    put("kit.facade.drain_pipe_foot", 5.50, 0, 0, side=True)
    put("kit.facade.meter_board", 2.62, 0, 1.45, side=True)
    # What people added
    put("grille_pot", -1.70, -0.055, F3 + 0.801)
    put("pots_b", 1.95, -0.40, F3 + 0.002, side=True)
    put("pots_a", -1.80, -0.62, F2 + 0.002)
    put("balcony_cloth_sheet", -5.55, -1.045, F1 + 1.0)
    put("balcony_cloth_small", -3.66, -0.95, F3 + 0.978)
    # The open shop
    put("kit.street.jar_row_60", -4.42, 2.40, 1.2145, yaw=2)
    put("kit.street.jar_row_60", -3.79, 2.42, 1.2145, yaw=-3)
    put("kit.street.goods_sack_open", -4.40, 1.64, 0.30, yaw=4)
    put("kit.street.goods_sack_open", -3.86, 1.60, 0.30, yaw=-9)
    # Roof
    put("kit.facade.roof_stair_room", -5.4, 4.2, ROOF)
    put("roof_shed", -2.6, 4.1, ROOF, yaw=8)
    put("tank_poly_1000", -1.15, 1.55, ROOF, yaw=12)
    put("tank_riveted_steel", -4.0, 1.6, ROOF, yaw=-4)
    put("kit.facade.roof_aerial", -6.7, 1.2, ROOF)


FITS = dict(fan=("window_half_louvre_fan", 0.55), window=("window_broken_mended", 0.75), tall=("window_louvred_tall", 0.0), paired=("window_paired_arched", 0.50),
            stair=("window_stair_small", 0.90), slide=("window_modern_sliding", 0.75), brick=("window_bricked_up", 0.75))
MIX = dict(tall=("window_louvred_tall_closed", "window_louvred_tall", "window_louvred_tall_open", "window_louvred_tall_slats_lost"), window=("window_broken_mended", "window_broken_mended_b"))
BALCONIES = ("balcony_plain_slab", "balcony_cast_iron", "balcony_masonry", "balcony_rusted_repaired")
RAIL = dict(balcony_plain_slab=(-0.955, 0.998), balcony_cast_iron=(-0.945, 1.0), balcony_rusted_repaired=(-0.95, 0.978))
COUNT, SHOPS, BILLS = [0], [0], [0]
# What hangs over a shop, dealt out in turn: a tarpaulin, an old tin hood, or canvas that has seen some summers. Never the same twice running.
SHADES = [("canopy_tarp_240", {}), ("kit.facade.shop_canopy_tin_260", {"facade_galvanised": "riverside_tin_rust"}), ("kit.facade.awning_canvas_220", {"cloth_red": "home_cover_olive", "cloth": "shop_cloth_khaki"}),
          ("canopy_tarp_240", {"riverside_tarp_blue": "vehicle_canvas_black"}), ("kit.facade.shop_canopy_tin_260", {}), (None, {}), ("kit.facade.awning_canvas_220", {"cloth_red": "home_cotton_madder", "cloth": "home_cotton"})]
SHUTTERS = [{"facade_steel_red": "steel_worn_blue"}, {"facade_steel_blue": "steel_worn_grey", "facade_steel_red": "steel_worn_grey"}, {"facade_steel_blue": "steel_worn_green", "facade_steel_red": "steel_worn_green"}, {}, {"facade_steel_red": "northfacade_iron_rust", "facade_steel_blue": "steel_worn_blue"}]
LEAVES = [{}, {"paint_shutter": "northfacade_paint_brown", "teak": "northfacade_paint_brown"}, {"paint_shutter": "northfacade_paint_blue", "teak": "northfacade_paint_blue"}, {"teak": "paint_weathered", "paint_shutter": "wood_grey"}]


def terrace(x0, y0, yaw, z0, rows, skin, ground, top="cornice_chajja_200", parapet=None, trim=None, wet="l", walk=True):
    """A stand-in house for the pictures: bays run along +X of its own frame from the left end; rows go from the first floor up.
    The rain pipe is at the end `wet`; the bays beside it, and some under the cornice, are the ones that lost their plaster.
    Variants are dealt out in turn, so that no two neighbours in a row are alike."""
    turn = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    n, rng = len(rows[0]), random.Random(int(abs(x0) * 100) + len(rows))
    dice, by_pipe = random.Random(int(abs(x0) * 77 + abs(y0) * 31)), 0 if wet == "l" else len(rows[0]) - 1

    def at(pid, x, y, z, **more):
        v = turn @ Vector((x, y, z))
        put(pid, v.x, v.y, v.z, yaw=yaw, context=True, trim=trim, **more)
    for i in range(n):
        x = 1.2 + 2.4 * i
        at("wall_bay_240_ground" + (("_b" if wet == "l" else "_c") if i == by_pipe else dice.choice(("", "_d", "_d"))), x, 0, z0 - 3.35, skin=skin)
        kind = ground[i % len(ground)]
        SHOPS[0] += 1
        if kind.startswith("shutter"):
            at("kit.facade." + kind, x, 0, 0.004, scale=(0.84 if kind.endswith("_a") else 0.94, 1, 1), swap=SHUTTERS[SHOPS[0] % len(SHUTTERS)])
            shade, dye = SHADES[SHOPS[0] % len(SHADES)]
            if not walk:                                      # the builders' poles stand there
                shade = None
            if shade:
                at(shade, x, 0, 0.0, swap=dye, scale=(0.86, 1, 1) if "tin" in shade else (1, 1, 1))
            if walk and (not shade or dice.random() < 0.35):
                at("kit.facade.sign_board_144", x, 0, 2.86 if shade else 2.55)
        else:
            at("kit.facade." + kind, x, 0, 0.05, swap=LEAVES[SHOPS[0] % len(LEAVES)])
            for side in (-1, 1):
                if dice.random() < 0.75 and not (i == by_pipe and side == (-1 if wet == "l" else 1)):       # clear of the door case and of the rain pipe
                    BILLS[0] += 1
                    at("handbills_" + "abcbac"[BILLS[0] % 6], x + side * 0.955, 0, dice.uniform(1.45, 1.80), swap=({}, {"street_paper_pink": "shop_paper_blue", "street_paper_yellow": "street_paper_white", "shop_book_red": "shop_book_green"}, {"street_paper_white": "shop_paper_yellow", "shop_book_blue": "shop_book_red"})[BILLS[0] % 3])
        for j, row in enumerate(rows):
            name, z = row[i], z0 + 3.35 * j
            COUNT[0] += 1
            c = COUNT[0]
            luck = dice.random()
            if i == by_pipe:
                hurt = ("_worn" if wet == "l" else "_worn_b") if luck < 0.72 else ""
            else:
                hurt = "_worn_b" if name in ("window", "slide", "brick", "paired") and luck < 0.40 else ""      # these two lose plaster inside the bay, not at its seam
            at("wall_bay_240_" + (name if name not in ("slide", "brick") else "window") + hurt, x, 0, z, skin=skin)
            at(MIX[name][(c + j) % len(MIX[name])] if name in MIX else FITS[name][0], x, 0, z + FITS[name][1])
            if name == "slide" and c % 2:
                at("grille_pot", x + rng.uniform(-0.5, 0.5), -0.055, z + 0.801)
            if name == "tall":
                b = BALCONIES[c % 4]
                at(b, x, 0, z)
                if b in RAIL and rng.random() < 0.6:
                    y, h = RAIL[b]
                    what = rng.choice(("balcony_cloth_sheet", "balcony_cloth_quilt", "balcony_cloth_small"))
                    dye = rng.choice(({}, {"home_cotton_madder": "home_cotton_ochre", "home_cotton_indigo": "home_cover_maroon"}, {"home_cotton_madder": "home_cotton_leaf", "home_cotton_indigo": "shop_cloth_teal"}, {"home_cotton_madder": "home_cotton", "home_cotton_indigo": "home_cover_slate"}))
                    at(what, x + rng.uniform(-0.2, 0.15), y, z + h, swap=dye)
                if rng.random() < 0.6:
                    at(rng.choice(("pots_a", "pots_b")), x + rng.choice((-0.45, 0.45)), -0.55, z + 0.004)
            at("kit.facade.floor_band_200", x, 0, z - 0.16, scale=(1.2, 1, 1))      # also over the seam above the ground floor
        head = z0 + 3.35 * len(rows)
        broken = "_worn" if i % 3 == 1 else ""
        at(top + broken, x, 0, head, scale=(1.2, 1, 1))
        if parapet:
            at(parapet + (broken if "balustrade" in parapet else ""), x, 0, head + (0.45 if "dentil" in top else 0.5 if "bracket" in top else 0.2), scale=(1.2, 1, 1))
    px, lengths = 0.045 if wet == "l" else 2.4 * n - 0.045, round((head - 0.75) / 3)
    at("kit.facade.drain_pipe_foot", px, 0, 0)
    for k in range(lengths):
        at("kit.facade.drain_pipe_300", px, 0, 0.75 + k * (head - 0.75) / lengths, scale=(1, 1, (head - 0.75) / lengths / 3))
    BLOCKS.append((turn, 2.4 * n, z0 + 3.35 * len(rows)))


def neighbours():
    from kit_northfacade_d import SIDE, TURN
    white, ochre = "northfacade_trim_white", "northfacade_trim_ochre"
    terrace(-14.52, 0.12, 0, 3.6, [["window", "tall", "fan"], ["fan", "paired", "window"]], "northfacade_lime_ochre", ["shutter_closed_b", "house_door_single", "shutter_closed_a"], "cornice_bracketed_200", "parapet_pierced_200")
    terrace(-21.76, 0.0, 0, 3.5, [["slide", "tall", "fan"], ["fan", "tall", "stair"], ["window", "slide", "slide"]], "northfacade_lime_blue", ["shutter_closed_a", "shutter_closed_b", "house_door_double"], "cornice_dentil_200", "parapet_balustrade_200", white)
    terrace(-31.4, 0.15, 0, 3.4, [["fan", "slide", "tall", "window"], ["brick", "slide", "tall", "fan"]], "northfacade_lime_cream", ["shutter_closed_b", "house_door_single"], "cornice_bracketed_200", trim=ochre)
    d = Matrix.Rotation(math.radians(TURN), 4, "Z") @ Vector((SIDE + 0.05, 0.05, 0))                                  # beyond the house on the side street
    terrace(d.x, d.y, TURN, 3.6, [["fan", "tall", "window"], ["slide", "tall", "fan"]], "northfacade_lime_cream", ["shutter_closed_a", "house_door_double", "shutter_closed_b"], "cornice_chajja_200", None, ochre, wet="r", walk=False)
    terrace(-9.6, 19.5, 0, 3.5, [["tall", "fan", "slide", "tall"], ["tall", "paired", "slide", "stair"], ["slide", "tall", "window", "fan"]], "northfacade_lime_green", ["shutter_closed_a", "house_door_double"], "cornice_dentil_200", "parapet_pierced_200", white, wet="r")
    terrace(5.60, 15.2, -90, 3.6, [["fan", "tall", "slide"], ["slide", "tall", "stair"]], "northfacade_lime_rose", ["shutter_closed_b", "house_door_double"], "cornice_bracketed_200", "parapet_balustrade_200")
    terrace(5.60, 7.75, -90, 3.65, [["slide", "tall", "stair"], ["window", "fan", "slide"]], "northfacade_lime_bare", ["shutter_closed_b", "house_door_single"], "cornice_chajja_200", None, white)
    terrace(5.62, 0.30, 0, 3.65, [["window", "tall", "fan"], ["fan", "slide", "tall"]], "northfacade_lime_bare", ["shutter_closed_a", "house_door_double"], "cornice_chajja_200", None, white, wet="r")
    terrace(12.95, 0.2, 0, 3.5, [["slide", "tall", "fan", "tall"], ["fan", "tall", "slide", "brick"], ["fan", "stair", "slide", "tall"]], "northfacade_lime_rose", ["shutter_closed_a", "house_door_single"], "cornice_dentil_200", None, ochre, wet="r")
    c = dict(context=True)
    put("scaffold_bay_240", 11.45, 0.0, 0.0, side=True, **c)
    put("scaffold_bay_240", 11.45, 0.0, 3.6, side=True, **c)
    put("scaffold_end", 12.65, 0.0, 0.0, side=True, **c)          # clear of the door step and its balcony
    put("kit.street.lamp_post", -15.4, -1.05, 0, **c)
    put("kit.street.vendor_cart", -11.6, -1.75, 0, yaw=4, **c)
    put("kit.street.pole_power", 5.05, 12.6, 0, yaw=90, **c)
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
    def slab(x0, x1, y0, y1, name="footpath", turn=None, top=0.0, bevel=0.0):
        q = p.box((x0, y0, -0.3), (x1, y1, top), name, bevel=bevel, segments=3, grain="x" if x1 - x0 > y1 - y0 else "y")
        if turn:
            q.data.transform(Matrix.Rotation(math.radians(turn), 4, "Z"))

    def kerb(x0, x1, y, turn=None):                           # stones about a metre long, each settled its own way
        n = max(1, round((x1 - x0) / 0.95))
        w = (x1 - x0) / n
        for i in range(n):
            o = p.rng.uniform(-0.008, 0.010)
            slab(x0 + w * i + 0.003, x0 + w * (i + 1) - 0.003, y - 0.15 + o, y + o, "concrete_stained", turn, 0.006 + p.rng.uniform(-0.006, 0.010), 0.014)
    slab(-40, 1.12, -1.12, 0.5)
    kerb(-40, 1.12, -1.12)
    slab(-1.15, 14, -1.00, 0.3, turn=105, top=-0.004)
    kerb(-0.90, 14, -1.00, turn=105)
    p.cylinder((1.14, -0.97, -0.3), (1.14, -0.97, 0.012), 0.30, "concrete_stained", sides=40, bevel=0.012)          # the corner stone, worn round by cart wheels
    slab(5.05, 45, -0.95, 0.6)                                # across the side street
    kerb(5.05, 45, -0.95)
    slab(4.95, 5.7, -0.93, 16)
    kerb(-16, 0.93, 4.95, turn=-90)
    p.box((-45, -1.26, -0.30), (45, 45, -0.055), "asphalt", bevel=0.0)
    p.box((-45, -45, -0.4), (45, -8.9, -0.05), "footpath", bevel=0.0)
    kerb(-40, 40, -8.75)
    for cx, cy, r in ((-3.4, -3.3, 0.9), (4.2, -4.9, 1.3), (-9.5, -5.6, 1.1), (1.6, -2.2, 0.45), (-14.5, -3.0, 0.8), (2.6, 3.4, 0.7), (9.0, -3.0, 1.0)):       # mended places in the road, laid a little proud
        s = p.rng.random() * 40

        def patch(u, v, cx=cx, cy=cy, r=r, s=s):
            a = 2 * math.pi * u
            k = r * v * (1 + 0.45 * noise.noise((math.cos(a) * 0.9 + s, math.sin(a) * 0.9, 0)) + 0.14 * noise.noise((math.cos(a) * 4 + s, math.sin(a) * 4, 1)))
            x, y = cx + 1.5 * k * math.cos(a), cy + k * math.sin(a)
            base = road((x + 40) / 60, (y + 9.0) / 7.75)[2] if y < -1.4 else -0.055
            return x, y, base + (0.010 + 0.004 * noise.noise((x * 5, y * 5, 2)) if v < 0.97 else -0.012)
        p.sheet(patch, 90, 24, "road_patch", (6 * r, r))
    ends = [(-8.7, -1.15, 8.1), (-2.2, -0.12, 7.80), (-7.1, -0.12, 9.9), (16.0, -1.4, 8.0), (16.0, -1.3, 7.4), (-30, -1.2, 8.2), (-30, -1.1, 7.6)]
    for a, b, sag, r in ((0, 1, 0.16, 0.007), (0, 2, 0.12, 0.007), (0, 3, 1.1, 0.010), (0, 4, 1.3, 0.008), (0, 3, 1.35, 0.006), (0, 5, 0.9, 0.010), (0, 6, 1.1, 0.008), (0, 3, 0.95, 0.006)):
        A, B = Vector(ends[a]), Vector(ends[b])
        off = p.rng.uniform(-0.25, 0.15)
        p.tube([tuple(A.lerp(B, t) + Vector((0, 0, off * (1 - t) - sag * 4 * t * (1 - t)))) for t in [i / 30 for i in range(31)]], r, "wire_black", sides=6)
    skins = ("brick", "wall_mossy", "northfacade_lime_bare", "wall_patched")
    for k, (turn, width, height) in enumerate(BLOCKS):        # bodies behind the stand-in fronts, hollow just behind the windows; blind sides in brick or old render
        side = skins[k % 4]
        for lo, hi in (((0.02, 0.29, 0.0), (0.22, 6.0, height)), ((width - 0.22, 0.29, 0.0), (width - 0.02, 6.0, height)), ((0.22, 1.10, 0.0), (width - 0.22, 6.0, height)), ((0.22, 0.29, height - 0.15), (width - 0.22, 1.10, height))):
            p.box(lo, hi, side, bevel=0.0, grain="z").data.transform(turn)
        p.box((0.0, 0.01, -0.2), (width, 0.35, 0.34), "brick" if side == "brick" else "northfacade_dado", bevel=0.0, grain="z").data.transform(turn)   # the foot, up behind the plaster
        p.box((0.0, 0.06, height), (width, 6.02, height + 0.10), "concrete_stained", bevel=0.01, grain="x").data.transform(turn)
        p.box((0.01, 5.80, height + 0.10), (width - 0.01, 6.0, height + 0.85), "brick", bevel=0.01, grain="z").data.transform(turn)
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
        for m in dst.meshes:
            m.use_fake_user = True                            # loading drops the mark, and the next save would drop the mesh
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
        if "skin" in r or "trim" in r or "swap" in r:         # neighbours painted another colour
            swap = {"wall_cream": r.get("skin"), "northfacade_stucco": r.get("trim"), **r.get("swap", {})}
            key = (r["piece"], *sorted(swap.items(), key=str))
            if key not in skins:
                skins[key] = me.copy()
                for i, m in enumerate(skins[key].materials):
                    if swap.get(m.name):
                        skins[key].materials[i] = pwkit.slot(swap[m.name])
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
    "eye": ((3.05, -5.75, 1.60), (-1.75, 0.0, 5.0), 18.0),
    "hero": ((5.5, -9.6, 1.60), (-2.9, 0.4, 7.4), 20.0),
    "arcade": ((-2.6, -5.4, 1.60), (-4.6, 0.6, 2.35), 24.0),
    "close": ((1.0, -2.9, 1.60), (-1.55, 0.0, 1.95), 26.0),
    "side": ((4.9, -0.6, 1.60), (0.0, 2.7, 3.6), 18.0),
    "file": ((9.0, -13.5, 1.75), (-2.9, 1.0, 7.2), 19.0),
    "far": ((21.0, -31.0, 1.60), (-2.6, 1.0, 7.0), 42.0),
    "roof": ((7.5, -10.5, 20.0), (-2.9, 2.0, 13.4), 34.0),
    "up": ((-0.2, -3.6, 1.60), (-3.3, 0.0, 7.6), 24.0),
    # The nine places an art review complained about, from 2 m or from eye height.
    "2m_broken": ((-5.3, -2.2, 12.35), (-5.6, 0.0, 12.0), 26.0),
    "2m_ac": ((-2.0, -2.2, 11.3), (-2.4, 0.0, 10.7), 22.0),
    "2m_dish": ((-5.0, -2.2, 15.6), (-5.9, 0.0, 14.65), 24.0),
    "2m_bay": ((3.0, 2.0, 6.4), (-0.5, 1.5, 6.0), 20.0),
    "2m_quoin": ((0.9, -1.9, 1.6), (-0.1, 0.2, 1.0), 24.0),
    "2m_gate": ((1.10, 3.61, 1.6), (-0.78, 2.90, 1.35), 20.0),
    "2m_tank": ((-5.9, 0.35, 15.75), (-3.6, 2.1, 14.95), 22.0),
    "veranda": ((-8.6, -2.6, 1.60), (-6.6, 0.0, 4.2), 24.0),
    "row": ((-7.0, -7.0, 1.60), (-15.5, 0.0, 4.6), 22.0),
}


LEVEL = {"hero", "file", "far", "eye", "row", "side"}


def weather(rows):
    """Two things the shared preview leaves out: tints divided by the texture's own mean colour, as M_PW_Surface does, and the weather colour."""
    table = {r["id"]: r for r in rows}
    for mat in bpy.data.materials:
        row, nt = table.get(mat.name, {}), mat.node_tree
        mix = next((n for n in nt.nodes if n.type == "MIX"), None)
        if not mix or "set" not in row:
            continue
        info = os.path.join(TEXTURES[0], f"T_{row['set']}.json")
        if "tint" in row and os.path.exists(info):
            with open(info, encoding="utf-8") as f:
                mean = json.load(f)["mean_linear"]
            mix.inputs["B"].default_value = (*[min(3.0, (((c / 255 + 0.055) / 1.055) ** 2.4) / max(0.02, q)) for c, q in zip(row["tint"], mean)], 1)
            mix.clamp_result = False
        if not mat.name.startswith(("northfacade", "wall_", "concrete", "trim_")):
            continue
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        new, link = nt.nodes.new, nt.links.new
        attr, split, geo, stretch, fine = new("ShaderNodeAttribute"), new("ShaderNodeSeparateColor"), new("ShaderNodeNewGeometry"), new("ShaderNodeMapping"), new("ShaderNodeTexNoise")
        attr.attribute_name = "weather"
        link(attr.outputs["Color"], split.inputs[0])
        stretch.inputs["Scale"].default_value = (22, 22, 2.6)
        fine.inputs["Detail"].default_value, fine.inputs["Scale"].default_value = 5.0, 1.0
        link(geo.outputs["Position"], stretch.inputs[0])
        link(stretch.outputs[0], fine.inputs["Vector"])

        def math_node(op, a, b, clamp=True):
            n = new("ShaderNodeMath")
            n.operation, n.use_clamp = op, clamp
            for i, q in enumerate((a, b)):
                if isinstance(q, (int, float)):
                    n.inputs[i].default_value = q
                else:
                    link(q, n.inputs[i])
            return n.outputs[0]
        colour = mix.outputs["Result"]
        grain = math_node("ADD", math_node("MULTIPLY", math_node("SUBTRACT", fine.outputs[0], 0.5, False), 3.6, False), 0.85, False)
        for k, (tone, most) in enumerate((((0.030, 0.031, 0.026), 0.88), ((0.085, 0.072, 0.052), 0.62), ((0.52, 0.47, 0.38), 0.30))):
            amount = math_node("MULTIPLY", math_node("SUBTRACT", 1.0, split.outputs[k]), attr.outputs["Alpha"])
            amount = math_node("MULTIPLY", math_node("MULTIPLY", amount, grain), most)
            layer = new("ShaderNodeMix")
            layer.data_type = "RGBA"
            layer.inputs["B"].default_value = (*tone, 1)
            link(amount, layer.inputs["Factor"])
            link(colour, layer.inputs["A"])
            colour = layer.outputs["Result"]
        link(colour, bsdf.inputs["Base Color"])


TEXTURES = [""]


def view_file(sc, path):
    """Saves the painted scene as one file that carries its pictures, already looking at the house in full colour."""
    for im in bpy.data.images:
        if im.source == "FILE" and im.size[0]:
            im.pack()
    cam = sc.camera
    for screen in bpy.data.screens:
        for space in [s for a in screen.areas for s in a.spaces if s.type == "VIEW_3D"]:
            space.shading.type, space.clip_end = "MATERIAL", 2000
            space.shading.use_scene_lights = space.shading.use_scene_world = True
            r = space.region_3d
            r.view_perspective, r.view_rotation, r.view_location, r.view_distance = "PERSP", cam.rotation_euler.to_quaternion(), VIEWS["file"][1], (Vector(VIEWS["file"][1]) - Vector(VIEWS["file"][0])).length
    bpy.ops.wm.save_as_mainfile(filepath=path + ".new.blend", compress=True, copy=True)
    os.replace(path + ".new.blend", path)
    print("VIEWFILE", path, os.path.getsize(path) // 1000000, "MB", flush=True)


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
    TEXTURES[0] = textures
    weather(rows)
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
    sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", 0.35
    for name in views:
        at, to, lens = VIEWS[name]
        cam.location = at
        d = Vector(to) - Vector(at)
        cam.data.shift_y = 0.0
        if name in LEVEL:                                     # upright walls, as an architect's lens gives them
            cam.data.shift_y = d.z / math.hypot(d.x, d.y) * lens / 36
            d.z = 0.0
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        portrait = name in ("eye", "up", "side", "hero")
        sc.render.resolution_x, sc.render.resolution_y = (1200, 1500) if portrait else (1700, 1100)
        sc.render.filepath = f"{prefix}{name}.png"
        if name == "file":                                    # the openable copy: <prefix>.blend and <prefix>.png
            sc.render.filepath = prefix + ".png"
            view_file(sc, prefix + ".blend")
        bpy.ops.render.render(write_still=True)
        print("VIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    if args[0] == "build":
        build(args[1], args[2], args[3], args[4].split(",") if len(args) > 4 else ())
    else:
        render(args[1], args[2], args[3], args[4].split(","), int(args[5]) if len(args) > 5 else 32)
