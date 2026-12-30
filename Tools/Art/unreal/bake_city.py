"""Makes the materials of the real city, /Game/PW/Materials/M_PW_City*, and the ground instances /Game/PW/Surfaces/MI_city_*.

  M_PW_CityFacade      walls: windows, balconies, shops, plaster and brick, lamps after dark
  M_PW_CityGround      soil, grass, asphalt, footpath, concrete with scanned textures: MI_city_{soil,road,footpath,concrete}
  M_PW_CityGroundFar   the same ground without textures, for everything beyond the near tiles
  M_PW_CityWater       the river, the canal and the ponds

Runs inside Unreal's Python, in a commandlet that can compile shaders (one line; the project path is the worktree's):
  UnrealEditor-Cmd.exe "<project>.uproject" -run=pythonscript -script="<repo>/Tools/Art/unreal/bake_city.py" -AllowCommandletRendering
      -unattended -nosplash -nosound -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities
It needs the textures of bake_kit.py (/Game/PW/Textures). PW_ART may name another Tools/Art folder. Safe to run again.
The last line is CITY_BAKE_OK or CITY_BAKE_FAIL. Without these assets the city still runs: plain colours, no windows.
"""
import os
import sys
import traceback

import unreal

HERE = os.path.join(os.environ["PW_ART"], "unreal") if os.environ.get("PW_ART") else os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import city_shaders  # noqa: E402
import pw_materials as pm  # noqa: E402

MP = unreal.MaterialProperty
ST = unreal.MaterialSamplerType
TEXTURES = f"{pm.ROOT}/Textures"
PLASTER, BRICK, NOISE = "scan_worn_mossy_plasterwall", "scan_brick_wall_006", "cement_render"
# Ground instances: texture set and the size of one repeat in metres. PerfectWorldCityStreamer.cpp loads them by name.
GROUND = {
    "city_soil": ("scan_dirt_floor", 2.0),
    "city_road": ("scan_asphalt_04", 3.0),
    "city_footpath": ("scan_concrete_pavement_02", 1.8),
    "city_concrete": ("scan_dirty_concrete", 2.0),
}


def texture(name, suffix):
    path = f"{TEXTURES}/T_{name}_{suffix}"
    tex = unreal.EditorAssetLibrary.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if not isinstance(tex, unreal.Texture2D):
        raise RuntimeError(f"{path} is missing: copy Content/PW from the art bake or run bake_kit.py first")
    return tex


def uv(g, channel, y):
    return g.node(unreal.MaterialExpressionTextureCoordinate, -2200, y, coordinate_index=channel)


def sample(g, tex, kind, where, x, y):
    n = g.node(unreal.MaterialExpressionTextureSample, x, y, texture=tex, sampler_type=kind)
    g.wire(where, "", n, "UVs")
    return n


def one_channel(g, source, green, y):
    mask = g.node(unreal.MaterialExpressionComponentMask, -1900, y, r=not green, g=green, b=False, a=False)
    g.wire(source, "", mask, "")
    return mask


def facade(g):
    mpc = pm.build_weather_collection()
    along, house = uv(g, 0, 0), uv(g, 2, 240)

    def place(across, down, y):
        size = g.node(unreal.MaterialExpressionConstant2Vector, -1900, y, r=across, g=down)
        return g.custom("WallUv", {"Along": (along, ""), "House": (house, ""), "Metres": (size, "")}, -1650, y)

    plaster, brick = place(2.5, 2.5, 700), place(3.0, 3.0, 900)
    noise = [sample(g, texture(NOISE, "ORMH"), ST.SAMPLERTYPE_LINEAR_COLOR, place(across, down, 1300 + 260 * i), -1300, 1300 + 260 * i)
             for i, (across, down) in enumerate(((11.0, 11.0), (3.1, 3.1), (1.6, 17.0)))]
    pins = {
        "Along": (along, ""), "Limits": (uv(g, 1, 120), ""), "House": (house, ""), "Wall": (uv(g, 3, 360), ""),
        "Paint": (g.node(unreal.MaterialExpressionVertexColor, -2200, 480), ""),
        "N": (g.node(unreal.MaterialExpressionVertexNormalWS, -2200, 620), ""),
        "V": (g.node(unreal.MaterialExpressionCameraVectorWS, -2200, 740), ""),
        "Old3": (sample(g, texture(PLASTER, "BC"), ST.SAMPLERTYPE_COLOR, plaster, -1300, 300), "RGB"),
        "OldN": (sample(g, texture(PLASTER, "N"), ST.SAMPLERTYPE_NORMAL, plaster, -1300, 550), "RGB"),
        "Brick3": (sample(g, texture(BRICK, "BC"), ST.SAMPLERTYPE_COLOR, brick, -1300, 800), "RGB"),
        "BrickN": (sample(g, texture(BRICK, "N"), ST.SAMPLERTYPE_NORMAL, brick, -1300, 1050), "RGB"),
        "Noise": (g.custom("Join3", {"A": (noise[0], "A"), "B": (noise[1], "A"), "C": (noise[2], "A")}, -950, 1500), ""),
        "Day": (g.weather(mpc, "TimeOfDay", -2200, 2100), ""),
        "Wet": (g.weather(mpc, "Wetness", -2200, 2200), ""),
    }
    g.to(g.custom("FacadeColour", pins, -500, 0), "", MP.MP_BASE_COLOR)
    g.to(g.custom("FacadeNormal", pins, -500, 350), "", MP.MP_NORMAL)
    surface = g.custom("FacadeSurface", pins, -500, 700)
    for prop, keep, y in ((MP.MP_ROUGHNESS, "r", 700), (MP.MP_AMBIENT_OCCLUSION, "g", 800), (MP.MP_SPECULAR, "b", 900)):
        mask = g.node(unreal.MaterialExpressionComponentMask, -200, y, **{c: c == keep for c in "rgba"})
        g.wire(surface, "", mask, "")
        g.to(mask, "", prop)
    g.to(g.custom("FacadeLight", pins, -500, 1050), "", MP.MP_EMISSIVE_COLOR)


def ground(textured):
    def graph(g):
        mpc = pm.build_weather_collection()
        pos = g.node(unreal.MaterialExpressionWorldPosition, -2200, 0)
        nrm = g.node(unreal.MaterialExpressionVertexNormalWS, -2200, 140)
        paint = g.node(unreal.MaterialExpressionVertexColor, -2200, 280)
        street, length = uv(g, 1, 460), uv(g, 2, 580)
        if textured:
            name, metres = GROUND["city_soil"]
            tile = g.scalar("TileMetres", metres, -2200, 860, lo=0.1, hi=8.0)
            zero = g.node(unreal.MaterialExpressionConstant, -2200, 960, r=0.0)
            where = g.custom("Project", {"P": (pos, ""), "N": (nrm, ""), "MeshUV": (uv(g, 0, 1040), ""), "UseMesh": (zero, ""), "Tile": (tile, "")}, -1650, 800)
            colour = g.texture("BaseColour", texture(name, "BC"), ST.SAMPLERTYPE_COLOR, -1300, 600)
            bump = g.texture("Normal", texture(name, "N"), ST.SAMPLERTYPE_NORMAL, -1300, 850)
            g.wire(where, "", colour, "UVs")
            g.wire(where, "", bump, "UVs")
            tex, tex_n = (colour, "RGB"), (bump, "RGB")
            mean = (g.vector("Mean", (*city_shaders.MEANS[name], 1.0), -1300, 1100), "")
        else:
            tex = mean = (g.node(unreal.MaterialExpressionConstant3Vector, -1300, 600, constant=unreal.LinearColor(0.25, 0.25, 0.25, 0.0)), "")
            tex_n = (g.node(unreal.MaterialExpressionConstant3Vector, -1300, 850, constant=unreal.LinearColor(0.0, 0.0, 1.0, 0.0)), "")
        spots = []
        for i, metres in enumerate((11.0, 3.7, 1.3)):
            y = 1400 + 260 * i
            size = g.node(unreal.MaterialExpressionConstant, -1900, y, r=metres)
            spots.append(sample(g, texture(NOISE, "ORMH"), ST.SAMPLERTYPE_LINEAR_COLOR, g.custom("PlaneUv", {"P": (pos, ""), "Metres": (size, "")}, -1650, y), -1300, y))
        pins = {
            "P": (pos, ""), "N": (nrm, ""), "Paint": (paint, ""), "Kind01": (paint, "A"), "Street": (street, ""),
            "Length": (one_channel(g, length, False, 560), ""), "Mark": (one_channel(g, length, True, 640), ""),
            "Water": (one_channel(g, uv(g, 3, 700), False, 720), ""), "Tex": tex, "TexN": tex_n, "Mean": mean,
            "Noise": (g.custom("Join3", {"A": (spots[0], "A"), "B": (spots[1], "A"), "C": (spots[2], "A")}, -950, 1600), ""),
            "Wet": (g.weather(mpc, "Wetness", -2200, 2200), ""),
        }
        g.to(g.custom("GroundColour", pins, -500, 0), "", MP.MP_BASE_COLOR)
        g.to(g.custom("GroundNormal", pins, -500, 400), "", MP.MP_NORMAL)
        g.to(g.custom("GroundRough", pins, -500, 800), "", MP.MP_ROUGHNESS)
        g.to(g.scalar("Specular", 0.22, -500, 1000), "", MP.MP_SPECULAR)  # dust and tar are porous: a flat ground must not shine at a low angle
    return graph


def water(g):
    pos = g.node(unreal.MaterialExpressionWorldPosition, -2200, 0)
    spots = []
    for i, (metres, speed) in enumerate(((23.0, 0.01), (5.3, 0.02))):  # two layers of one noise that slide with the stream
        y = 400 + 300 * i
        size = g.node(unreal.MaterialExpressionConstant, -1900, y, r=metres)
        slide = g.node(unreal.MaterialExpressionPanner, -1450, y, speed_x=speed, speed_y=speed)
        g.wire(g.custom("PlaneUv", {"P": (pos, ""), "Metres": (size, "")}, -1650, y), "", slide, "Coordinate")
        spots.append(sample(g, texture(NOISE, "ORMH"), ST.SAMPLERTYPE_LINEAR_COLOR, slide, -1250, y))
    pins = {
        "P": (pos, ""), "Depth": (one_channel(g, uv(g, 3, 150), False, 150), ""),
        "Noise": (g.custom("Join2", {"A": (spots[0], "A"), "B": (spots[1], "A")}, -950, 500), ""),
        "Time": (g.node(unreal.MaterialExpressionTime, -2200, 1000), ""),
    }
    g.to(g.custom("WaterColour", pins, -500, 0), "", MP.MP_BASE_COLOR)
    g.to(g.custom("WaterNormal", pins, -500, 300), "", MP.MP_NORMAL)
    g.to(g.custom("WaterRough", pins, -500, 600), "", MP.MP_ROUGHNESS)
    g.to(g.scalar("Specular", 0.255, -500, 800), "", MP.MP_SPECULAR)  # water reflects 2 % straight on


def build(name, graph):
    m = pm.ensure(name, f"{pm.ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew())
    pm.MEL.delete_all_material_expressions(m)
    m.set_editor_properties(dict(tangent_space_normal=False, shading_model=unreal.MaterialShadingModel.MSM_DEFAULT_LIT,
                                 blend_mode=unreal.BlendMode.BLEND_OPAQUE, two_sided=False))
    graph(pm.Graph(m))
    errors = list(pm.MEL.recompile_material(m) or [])
    if errors:
        raise RuntimeError(f"{name} does not compile: {errors[:4]}")
    pm.save(m)
    pm.log("city master", name)
    return m


def main():
    pm.sh = city_shaders  # Graph.custom looks its HLSL up here; pw_shaders.py stays as it is
    build("M_PW_CityFacade", facade)
    master = build("M_PW_CityGround", ground(True))
    build("M_PW_CityGroundFar", ground(False))
    build("M_PW_CityWater", water)
    for ident, (name, metres) in GROUND.items():
        wanted = {"set": "", "scalars": {"TileMetres": metres}, "vectors": {"Mean": city_shaders.MEANS[name]}}
        pm.build_instance(ident, wanted, master, {})
        mi = unreal.EditorAssetLibrary.load_asset(f"{pm.ROOT}/Surfaces/MI_{ident}")
        for param, suffix in (("BaseColour", "BC"), ("Normal", "N")):  # this master has no ORMH
            if not pm.MEL.set_material_instance_texture_parameter_value(mi, param, texture(name, suffix)):
                raise RuntimeError(f"MI_{ident}: {param} was not taken")
        pm.MEL.update_material_instance(mi)
        pm.save(mi)
        pm.log("city ground", ident)


try:
    main()
    unreal.log("CITY_BAKE_OK")
except Exception:  # a commandlet hides a Python traceback unless it is logged
    unreal.log_error("CITY_BAKE_FAIL " + traceback.format_exc())
    raise
