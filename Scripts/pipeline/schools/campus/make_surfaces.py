"""Writes Tools/Art/surfaces_magischool.json: what every ms_* slot of the 2042 schools looks like in Unreal. Run again after a change here.
Tints are sRGB 0-255; the sets are made by Tools/Art/textures/pw_campus.py (T_campus_*) or were there before."""
import json
import os
import sys

ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "Tools", "Art"))
rows = []


def cover(ident, name, tile, tint, coat=None, macro=.10, **scalars):
    row = dict(id=ident, set=name, tile_m=tile, tint=list(tint), scalars=dict(UseMeshUV=1.0, Streaks=0.0, GroundSplash=0.0, MacroVariation=macro, **scalars))
    if coat:
        row["clear_coat"], row["clear_coat_roughness"] = coat
    rows.append(row)


def plain(ident, tint, rough, metal=0.0, coat=None):
    row = dict(id=ident, kind="plain", tint=list(tint), roughness=rough, metallic=metal)
    if coat:
        row["clear_coat"], row["clear_coat_roughness"] = coat
    rows.append(row)


def campus(ident, master, tint, see=False, **scalars):
    row = dict(id=ident, kind="campus", master="M_PW_Campus" + master, tint=list(tint), scalars=scalars)
    if see:
        row["see_through"] = True
    rows.append(row)


TEAL = (47, 209, 196)
# The other eleven schools' own colours (kit_campus_any.py puts them where Lalkuthi has terracotta and bronze)
plain("ms_champagne", (206, 194, 172), .30, 1.0)
cover("ms_paving_pale", "campus_slab", 2.4, (176, 169, 156), macro=.12)
cover("ms_pearl", "renew_terrazzo", 1.2, (184, 177, 164), macro=.10)
cover("ms_floor_walnut", "campus_bamboo", 2.4, (134, 94, 64), coat=(.45, .18), macro=.10)
cover("ms_walnut", "campus_bamboo_v", 1.2, (112, 76, 52), macro=.08)
cover("ms_wall_navy", "campus_bamboo_v", 1.2, (58, 76, 122), macro=.06)
plain("ms_drape", (34, 44, 82), .92)
plain("ms_linen", (206, 196, 176), .95)
cover("ms_paving_cream", "campus_slab", 1.8, (168, 146, 116), macro=.10)
cover("ms_teal_stone", "campus_slab", 1.2, (88, 126, 124), macro=.10)
cover("ms_sand", "campus_ceramic", 2.4, (196, 170, 128), macro=.20)
cover("ms_court_navy", "campus_glaze", 1.2, (52, 84, 128), macro=.12)
for name, tint in dict(navy=(38, 52, 92), green=(56, 96, 70), indigo=(62, 66, 128), mint=(132, 176, 150), graphite=(72, 78, 84), sky=(104, 146, 182), orange=(192, 92, 52)).items():
    plain("ms_cloth_" + name, tint, .9)
for name, tint in dict(green=(92, 132, 92), teal=(58, 124, 126), gold=(222, 172, 78), indigo=(74, 80, 142), graphite=(86, 94, 100), orange=(208, 98, 54), steel=(122, 144, 160), mint=(156, 194, 172), sky=(126, 166, 194), rose=(196, 112, 122), plum=(112, 74, 118)).items():
    cover("ms_glaze_" + name, "campus_glaze", 1.2, tint, macro=.12)
cover("ms_glaze_accent", "campus_glaze", 1.2, (196, 155, 89), macro=.12)
plain("ms_canvas", (236, 231, 219), .85)
cover("ms_timber_dark", "campus_bamboo", 2.4, (86, 62, 46), macro=.08)
cover("ms_timber_red", "campus_bamboo", 2.4, (150, 98, 64), macro=.08)
cover("ms_shingle", "campus_bamboo_v", 1.2, (104, 88, 72), macro=.16)
plain("ms_copper", (176, 112, 78), .38, 1.0)
plain("ms_gunmetal", (98, 104, 110), .40, 1.0)
cover("ms_ceramic", "campus_ceramic", 2.4, (214, 207, 192), Roughness=.9)
cover("ms_ceramic_edge", "campus_glaze", 1.2, (220, 213, 199), coat=(.6, .12))
cover("ms_white", "campus_ceramic", 2.4, (226, 223, 214))
cover("ms_white_edge", "campus_glaze", 1.2, (229, 226, 218), coat=(.6, .10))
cover("ms_lime", "campus_slab", 2.4, (198, 190, 174), macro=.16)
cover("ms_terracotta", "campus_glaze", 1.2, (178, 104, 70), macro=.14)
cover("ms_terracotta_deep", "campus_glaze", 1.2, (148, 80, 56), macro=.14)
cover("ms_ochre", "campus_glaze", 1.2, (196, 155, 89))
cover("ms_paving", "campus_slab", 2.4, (190, 180, 162), macro=.10)
cover("ms_paving_dark", "campus_slab", 1.2, (116, 111, 105), macro=.10)
cover("ms_paving_warm", "campus_slab", 1.8, (180, 136, 104), macro=.12)
cover("ms_marble", "renew_terrazzo", 1.2, (222, 218, 208), macro=.03)
cover("ms_stone_tile", "campus_slab", 2.4, (132, 136, 134))
cover("ms_stone_warm", "campus_slab", 2.4, (176, 160, 136))
cover("ms_stone_deep", "campus_slab", 2.4, (88, 94, 96))
cover("ms_stone_side", "campus_glaze", 1.2, (104, 104, 100))
cover("ms_pool_tile", "campus_petals", 1.2, (126, 196, 196), coat=(.5, .08), macro=.05)
plain("ms_wall", (219, 208, 187), .80)
cover("ms_bamboo", "campus_bamboo", 2.4, (196, 152, 98), macro=.06)
cover("ms_bamboo_pale", "campus_bamboo", 2.4, (216, 180, 128), macro=.06)
cover("ms_bamboo_v", "campus_bamboo_v", 2.4, (200, 156, 102), macro=.06)
cover("ms_timber", "campus_bamboo", 2.4, (122, 84, 56), macro=.08)
cover("ms_floor", "campus_bamboo", 2.4, (186, 142, 96), coat=(.35, .22), macro=.06)
plain("ms_bronze", (166, 130, 90), .36, 1.0)
plain("ms_gold", (221, 188, 129), .26, 1.0)
plain("ms_steel", (154, 158, 160), .36, 1.0)
plain("ms_line", (231, 231, 226), .6)
plain("ms_dark", (44, 46, 49), .45)
plain("ms_solar", (26, 40, 52), .2, 0.0, (1.0, .05))
cover("ms_court", "campus_glaze", 1.2, (66, 120, 134), macro=.12)
plain("ms_cloth_teal", (48, 111, 111), .9)
plain("ms_cloth_rust", (150, 84, 56), .9)
plain("ms_lily", (70, 108, 58), .5)
plain("ms_lotus", (226, 150, 172), .5)
plain("ms_hedge", (60, 89, 41), .9)
plain("ms_frost", (206, 226, 222), .5)
campus("ms_teal", "Glow", TEAL, Day=1.5, Night=3.2)
campus("ms_teal_soft", "Glow", TEAL, Day=.7, Night=1.3)
campus("ms_core", "Glow", (118, 246, 236), Day=3.2, Night=6.0)
campus("ms_warm", "Glow", (255, 204, 148), Day=2.2, Night=6.0)
campus("ms_warm_soft", "Glow", (255, 210, 158), Day=.9, Night=2.6)
campus("ms_lantern", "Glow", (255, 226, 178), Day=.62, Night=1.7)
campus("ms_day", "Glow", (255, 240, 218), Day=2.0, Night=3.0)
GLASS = (226, 242, 238)
campus("ms_glass", "Glass", GLASS, True)
campus("ms_glass_line", "Glass", GLASS, True, Gap=4.8, Line=.020, Glow=1.4)
campus("ms_glass_dense", "Glass", (196, 232, 226), True, Roughness=.08)
campus("ms_glass_rail", "Glass", (236, 246, 244), True)
campus("ms_field", "Field", TEAL, True, Glow=.55, Base=.05, Edge=.6, Cell=.0, Scan=.6)
campus("ms_shield", "Field", TEAL, True, Glow=.8, Base=.05, Edge=.6, Cell=.34)
campus("ms_holo", "Field", TEAL, True, Glow=1.1, Base=.42, Edge=.3, Scan=1.6)
campus("ms_holo_soft", "Field", TEAL, True, Glow=.5, Base=.20, Edge=.3, Scan=1.2)
campus("ms_beast", "Field", TEAL, True, Glow=1.0, Base=.16, Edge=1.5, Scan=.8)
campus("ms_beast_stripe", "Field", (190, 255, 246), True, Glow=2.2, Base=.5, Edge=.8)
campus("ms_veil", "Veil", TEAL, True, Glow=.17, Rest=.22, Cell=3.0)
campus("ms_water", "Water", (62, 84, 60), True, Waves=1.0, Deep=1.6)
campus("ms_water_still", "Water", (90, 150, 140), True, Waves=.5, Deep=1.0)
campus("ms_pool", "Water", (120, 214, 220), True, Waves=1.4, Deep=.8)
for q, c in zip("abcd", ((206, 196, 178), (194, 160, 130), (212, 206, 196), (188, 178, 152))):
    campus("ms_far_" + q, "Far", c, Lit=9.0)

def old(ident, like, **change):
    """The same look as a surface of another family under a name of ours."""
    for name in sorted(os.listdir(ART)):
        if name.startswith("surfaces") and name.endswith(".json") and "magischool" not in name:
            for r in json.load(open(os.path.join(ART, name), encoding="utf-8"))["surfaces"]:
                if r["id"] == like:
                    r = {k: v for k, v in r.items() if k not in ("note",)}
                    r.update(id=ident, **{k: v for k, v in change.items() if k != "scalars"})
                    r["scalars"] = {**r.get("scalars", {}), **change.get("scalars", {})}
                    rows.append(r)
                    return
    raise SystemExit(f"no surface {like}")


LIKE = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {"ms_turf": "renew_turf", "ms_pitch": "renew_turf", "ms_road": "mahakaran_tar_road", "ms_soil": "renew_soil", "ms_brick": "renew_brick_warm"}
for ident, like in LIKE.items():
    old(ident, like)
cover("ms_track", "campus_glaze", 1.2, (168, 84, 62), macro=.12)
with open(os.path.join(ART, "surfaces_magischool.json"), "w", encoding="utf-8", newline="\n") as f:
    f.write('{"about": "Magitech schools of 2042 (Docs/SCHOOLS_2042_LOOK.md). Written by Scripts/pipeline/schools/campus/make_surfaces.py; kind campus: Tools/Art/unreal/pw_campus.py.",\n"surfaces": [\n')
    f.write(",\n".join(json.dumps(r) for r in rows) + "\n]}\n")
print(len(rows), "surfaces")
