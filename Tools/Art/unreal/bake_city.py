"""Makes the three materials of the real city: /Game/PW/Materials/M_PW_CityFacade, M_PW_CityGround and M_PW_CityWater.

Runs inside Unreal's Python, in a commandlet that can compile shaders (one line; the project path is the worktree's):
  UnrealEditor-Cmd.exe "<project>.uproject" -run=pythonscript -script="<repo>/Tools/Art/unreal/bake_city.py" -AllowCommandletRendering
      -unattended -nosplash -nosound -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities
PW_ART may name another Tools/Art folder. Safe to run again. The last line is CITY_BAKE_OK or CITY_BAKE_FAIL.
Without these assets the city still runs: plain colours, no windows.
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


def uv(g, channel, y):
    return g.node(unreal.MaterialExpressionTextureCoordinate, -1500, y, coordinate_index=channel)


def facade(g):
    mpc = pm.build_weather_collection()
    along, house = uv(g, 0, 0), uv(g, 2, 240)
    paint = g.node(unreal.MaterialExpressionVertexColor, -1500, 480)
    main = g.custom("Facade", {"Along": (along, ""), "Limits": (uv(g, 1, 120), ""), "House": (house, ""), "Wall": (uv(g, 3, 360), ""), "Paint": (paint, "")}, -1000, 100)
    rgb = g.node(unreal.MaterialExpressionComponentMask, -600, 0, r=True, g=True, b=True, a=False)
    g.wire(main, "", rgb, "")
    g.to(rgb, "", MP.MP_BASE_COLOR)
    g.to(g.custom("FacadeRough", {"F": (main, "")}, -600, 200), "", MP.MP_ROUGHNESS)
    light = g.custom("FacadeLight", {"F": (main, ""), "Along": (along, ""), "House": (house, ""), "Day": (g.weather(mpc, "TimeOfDay", -1500, 620), "")}, -600, 400)
    g.to(light, "", MP.MP_EMISSIVE_COLOR)


def ground(g):
    mpc = pm.build_weather_collection()
    wet = g.weather(mpc, "Wetness", -1200, 400)
    colour = g.custom("Ground", {"P": (g.node(unreal.MaterialExpressionWorldPosition, -1200, 0), ""),
                                 "Paint": (g.node(unreal.MaterialExpressionVertexColor, -1200, 200), ""), "Wet": (wet, "")}, -700, 100)
    g.to(colour, "", MP.MP_BASE_COLOR)
    g.to(g.custom("GroundRough", {"Wet": (wet, "")}, -700, 400), "", MP.MP_ROUGHNESS)


def water(g):
    place = g.node(unreal.MaterialExpressionWorldPosition, -1200, 0)
    camera = g.node(unreal.MaterialExpressionCameraPositionWS, -1200, 200)
    time = g.node(unreal.MaterialExpressionTime, -1200, 400)
    g.to(g.custom("WaterNormal", {"P": (place, ""), "Cam": (camera, ""), "T": (time, "")}, -700, 200), "", MP.MP_NORMAL)
    g.to(g.custom("WaterColour", {"P": (place, "")}, -700, 0), "", MP.MP_BASE_COLOR)
    g.to(g.scalar("Roughness", 0.09, -700, 420), "", MP.MP_ROUGHNESS)
    g.to(g.scalar("Specular", 0.45, -700, 520), "", MP.MP_SPECULAR)


def build(name, graph, world_normal):
    m = pm.ensure(name, f"{pm.ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew())
    pm.MEL.delete_all_material_expressions(m)
    m.set_editor_properties(dict(used_with_instanced_static_meshes=True, tangent_space_normal=not world_normal,
                                 shading_model=unreal.MaterialShadingModel.MSM_DEFAULT_LIT, blend_mode=unreal.BlendMode.BLEND_OPAQUE, two_sided=False))
    graph(pm.Graph(m))
    errors = list(pm.MEL.recompile_material(m) or [])
    if errors:
        raise RuntimeError(f"{name} does not compile: {errors[:4]}")
    pm.save(m)
    pm.log("city master", name)


def main():
    pm.sh = city_shaders  # Graph.custom looks its HLSL up here; pw_shaders.py stays as it is
    build("M_PW_CityFacade", facade, False)
    build("M_PW_CityGround", ground, False)
    build("M_PW_CityWater", water, True)


try:
    main()
    unreal.log("CITY_BAKE_OK")
except Exception:  # a commandlet hides a Python traceback unless it is logged
    unreal.log_error("CITY_BAKE_FAIL " + traceback.format_exc())
    raise
