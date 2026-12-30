"""Makes what PerfectWorldCityEffects.cpp drives, under /Game/PW/Fx, and adds it to the finished city materials.

  MPC_PW_CityFx            one collection for every effect value the game writes
  RT_PW_Mirror             the picture of the one planar reflection
  T_sky_{noon,low,dusk,night}   measured CC0 skies without their sun, 1 lux on level ground (Tools/Art/textures/pack_hdri.py)
  M_PW_Fx{Rain,Splash,Leaf,Dust,Mist,Steam,Mote}   the particles; every quad is placed by the vertex shader
  Materials/M_PW_SurfaceDisp    M_PW_Surface with real relief (Nanite); brick, setts, paving and bark move to it

Added to masters that other scripts build: the mirror in M_PW_CityWater, deep joints in M_PW_CityGround, a distance limit on the lacquer of the
*Coat masters, softer lamps in M_PW_CityFacade. RUN THIS AFTER bake_city.py AND bake_kit.py: they rebuild those masters without it. Every added node
carries a description that starts with "PWFX", and its first input is what stood there before, so a second run replaces it and never stacks.

Runs like bake_city.py, in a commandlet with -AllowCommandletRendering. PW_HDRI names the folder of the skies; without it finished ones are kept.
The last line is RENEW_FX_OK or RENEW_FX_FAIL.
"""
import os
import sys
import traceback
import types

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import pw_materials as pm  # noqa: E402
import pw_shaders  # noqa: E402

MP, ST = unreal.MaterialProperty, unreal.MaterialSamplerType
EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
FX = f"{pm.ROOT}/Fx"
MARK = "PWFX"
NOISE = f"{pm.ROOT}/Textures/T_cement_render_ORMH"
SKIES = ("noon", "low", "dusk", "night")
SCALARS = {"Relief": 1.0, "ReliefReach": 1200.0, "Coat": 1.0, "CoatReach": 6000.0, "Mirror": 0.0, "LampScale": 0.45}
VECTORS = {"MirrorPlace": (0.0, 0.0, 0.0, 0.0)}
# Families whose relief a hand would feel. The amount is the share of 0.8 cm that a joint is deep.
RELIEF = (("setts", 1.0), ("_sett", 1.0), ("cobble", 1.0), ("paving", 0.5), ("bark", 1.0), ("brick", 0.6), ("sandstone", 0.35))
NO_RELIEF = ("leaf", "far", "card")


# ------------------------------------------------------------------ HLSL
# C is the middle of a quad from the emitter's own place, X and Y are its half sides. A quad that is not wanted stays a point.
WRAP = """
float3 Box = Half * 2.0;
float3 Own = float3(SeedA.x, SeedA.y, SeedB.x);
"""
OUT = "return C + X * (Corner.x * 2.0 - 1.0) + Y * (Corner.y * 2.0 - 1.0);"
FACING = """
float3 V = normalize(Cam - (Obj + C));
float3 X = normalize(cross(V, float3(0.0, 0.0, 1.0)) + float3(0.0001, 0.0, 0.0));
float3 Y = cross(X, V);
"""

RAIN = WRAP + """
if (Rank.x > Share) return float3(0.0, 0.0, 0.0);
float3 Way = float3(110.0, 55.0, -820.0) * (0.92 + 0.16 * SeedB.y);
float3 C = (frac(Own + frac(Way / Box * Time) - frac(Obj / Box)) - 0.5) * Box;
float3 To = Cam - (Obj + C);
float Far = length(To);
if (Far < Clear || Obj.z + C.z < Ground) return float3(0.0, 0.0, 0.0);
float3 Y = normalize(Way);
float3 X = normalize(cross(Y, To / Far)) * max(0.10, Far * 0.00055);
Y *= 7.0 + 5.0 * SeedB.y;
""" + OUT

SPLASH = WRAP + """
if (Rank.x > Share) return float3(0.0, 0.0, 0.0);
float Beat = Time * (3.0 + SeedB.y) + SeedB.x * 7.0;
float Age = frac(Beat), Turn = fmod(floor(Beat), 512.0);
float2 Fall = frac(SeedA + Turn * float2(0.7548777, 0.5698403));
float3 C = float3((frac(Fall - frac(Obj.xy / Box.xy)) - 0.5) * Box.xy, 0.8);
float Size = 0.7 + 3.6 * sqrt(Age);
float3 X = float3(Size, 0.0, 0.0), Y = float3(0.0, Size, 0.0);
""" + OUT

LEAF = WRAP + """
if (Rank.x > Share) return float3(0.0, 0.0, 0.0);
float3 Way = float3(45.0, 20.0, -55.0) * (0.7 + 0.6 * SeedB.y);
float3 C = (frac(Own + frac(Way / Box * Time) - frac(Obj / Box)) - 0.5) * Box;
float Swing = Time * (1.6 + 1.5 * SeedB.y) + SeedB.x * 40.0;
C += float3(sin(Swing), cos(Swing * 0.8), 0.0) * 22.0;
if (Obj.z + C.z < Ground + 2.0) return float3(0.0, 0.0, 0.0);
float3 A = normalize(float3(cos(Swing * 1.3), sin(Swing * 1.1), 0.8 * sin(Swing)));
float3 X = normalize(cross(A, float3(0.13, 0.2, 1.0))) * 1.7;
float3 Y = A * (3.0 + 2.0 * SeedB.y);
""" + OUT

DUST = WRAP + """
if (Rank.x > Share) return float3(0.0, 0.0, 0.0);
float3 Way = float3(5.0, 3.0, 1.5) * (0.4 + SeedB.y);
float3 C = (frac(Own + frac(Way / Box * Time) - frac(Obj / Box)) - 0.5) * Box;
C += sin(Time * float3(0.7, 0.5, 0.6) + SeedB.x * 40.0) * 5.0;
""" + FACING + """
float Size = max(0.07, length(Cam - (Obj + C)) * 0.0007);
X *= Size; Y *= Size;
""" + OUT

MIST = WRAP + """
if (Rank.x > Share) return float3(0.0, 0.0, 0.0);
float2 Way = float2(38.0, 16.0) * (0.5 + SeedB.y);
float3 C = float3((frac(SeedA + frac(Way / Box.xy * Time)) - 0.5) * Box.xy, 0.0);
float High = 130.0 + 170.0 * SeedB.x;
C.z = High * 0.7;
""" + FACING + """
float2 Edge = saturate((1.0 - abs(C.xy) / Half.xy) * 4.0);
X *= (1300.0 + 1400.0 * SeedB.y) * min(Edge.x, Edge.y);
Y = float3(0.0, 0.0, High);
""" + OUT

STEAM = WRAP + """
if (Rank.x > Share) return float3(0.0, 0.0, 0.0);
float Age = frac(Time * 0.32 + Rank.x + SeedB.x * 0.05);
float3 C = float3(14.0 * Age * Age + 5.0 * sin(Time * 1.1 + SeedA.x * 6.0) * Age, 6.0 * sin(Time * 0.9 + SeedA.y * 6.0) * Age, 130.0 * Age);
""" + FACING + """
float Size = 4.0 + 24.0 * Age;
X *= Size; Y *= Size;
""" + OUT

MOTE = WRAP + """
if (Rank.x > Share) return float3(0.0, 0.0, 0.0);
float3 Way = float3(0.0, 0.0, 90.0) * (0.4 + SeedB.y);
float3 C = (frac(Own + float3(0.0, 0.0, frac(Way.z / Box.z * Time))) - 0.5) * Box;
C.xy *= 0.55 + 0.45 * sin(Time * 0.4 + SeedB.x * 40.0);
if (Obj.z + C.z < Ground + 10.0) return float3(0.0, 0.0, 0.0);
""" + FACING + """
float Size = max(1.6, length(Cam - (Obj + C)) * 0.0010) * (0.6 + 0.8 * SeedB.y);
X *= Size; Y *= Size;
""" + OUT

PLACES = dict(Corner=2, SeedA=2, SeedB=2, Rank=2, Time=1, Half=3, Share=1, Ground=1, Clear=1, Obj=3, Cam=3)
SOFT = "float R = length(Corner * 2.0 - 1.0); return pow(saturate(1.0 - R * R), 2.0)"

# Slopes of the wave normal bend the picture; a slope along the view stretches it down the water, as on a real tank after a breeze.
MIRROR = """
float2 Slope = -W.xy / max(W.z, 0.2);
float2 Ahead = -V.xy / max(length(V.xy), 0.001);
float Low = saturate(V.z);
float2 Bend = float2(dot(Slope, float2(-Ahead.y, Ahead.x)) * max(Low, 0.04), dot(Slope, Ahead)) * float2(View.ViewToClip[0][0], View.ViewToClip[1][1]);
float2 At = float2(Uv.x, 1.0 - Uv.y) + clamp(Bend, -0.12, 0.12);
float3 Sum = float3(0.0, 0.0, 0.0);
for (int I = -2; I <= 2; ++I)
{
    float2 Tap = clamp(At + float2(0.0, I * Rough * 0.05), 0.002, 0.998);
    Sum += min(Picture.SampleLevel(PictureSampler, Tap, 0).rgb, 60000.0) * (I == 0 ? 0.28 : 0.18);
}
float Fresnel = 0.02 + 0.98 * pow(1.0 - saturate(dot(V, W)), 5.0);
return Before + Sum * Fresnel * Mask;
"""
MIRROR_MASK = "return On * saturate((30.0 - abs(P.z - Place.z)) / 10.0) * saturate((Place.w - distance(P.xy, Place.xy)) / 1500.0);"

# Parallax with a sliding search on the height channel; only on flat ground near the eye.
PARALLAX = pw_shaders.FRAME + """
float Far = length(Cam - P);
float Fade = Relief * saturate((Reach - Far) / (Reach * 0.4)) * step(0.9, N.z);
if (Fade < 0.01) return Uv;
float2 Along = float2(dot(V, T), dot(V, B)) / max(dot(V, N), 0.22);
float2 Whole = -Along * Depth * Fade * 0.01 / max(Tile, 0.01);
float2 Dx = ddx(Uv), Dy = ddy(Uv);
float Last = 0.0, LastGap = 0.0;
for (int I = 0; I <= 14; ++I)
{
    float Down = I / 14.0;
    float Hole = 1.0 - Height.SampleGrad(HeightSampler, Uv + Whole * Down, Dx, Dy).a;
    float Gap = Down - Hole;
    if (Gap >= 0.0)
    {
        return Uv + Whole * lerp(Last, Down, I == 0 ? 0.0 : saturate(-LastGap / max(Gap - LastGap, 0.0001)));
    }
    Last = Down; LastGap = Gap;
}
return Uv + Whole;
"""

NODES = dict(pw_shaders.NODES)
NODES.update({f"{MARK} {name}": (code, 3, PLACES) for name, code in (("Rain", RAIN), ("Splash", SPLASH), ("Leaf", LEAF), ("Dust", DUST), ("Mist", MIST), ("Steam", STEAM), ("Mote", MOTE))})
NODES.update({
    f"{MARK} Streak": ("return saturate(1.0 - abs(Corner.x * 2.0 - 1.0)) * saturate(1.0 - pow(abs(Corner.y * 2.0 - 1.0), 4.0)) * 0.30;", 1, dict(Corner=2)),
    f"{MARK} Ring": ("float R = length(Corner * 2.0 - 1.0); float Age = frac(Time * (3.0 + SeedB.y) + SeedB.x * 7.0);\n"
                     "return saturate(1.0 - abs(R - 0.78) / 0.20) * (1.0 - Age) * 0.42;", 1, dict(Corner=2, SeedB=2, Time=1)),
    f"{MARK} LeafShape": ("float2 Q = Corner * 2.0 - 1.0; return 1.0 - abs(Q.x) / max(0.02, 0.95 * (1.0 - Q.y * Q.y) * (0.75 - 0.25 * Q.y));", 1, dict(Corner=2)),
    f"{MARK} LeafColour": ("float3 Tone = lerp(float3(0.16, 0.13, 0.035), float3(0.075, 0.10, 0.026), step(0.55, SeedB.y));\n"
                           "return Tone * (1.0 - 0.35 * saturate(1.0 - abs(Corner.x - 0.5) * 22.0));", 3, dict(Corner=2, SeedB=2)),
    f"{MARK} Speck": (SOFT + " * 0.55;", 1, dict(Corner=2)),
    f"{MARK} Fog": ("float2 Q = float2(Corner.x * 2.0 - 1.0, Corner.y);\n"
                    "float Shape = pow(saturate(1.0 - Q.x * Q.x), 1.5) * smoothstep(0.0, 0.22, Q.y) * pow(saturate(1.0 - Q.y), 1.3);\n"
                    "return Shape * saturate((Noise - 0.533) * 4.0 + 0.62) * saturate(Far / 900.0 - 0.25) * 0.30;", 1, dict(Corner=2, Noise=1, Far=1)),
    f"{MARK} Puff": ("float R = length(Corner * 2.0 - 1.0); float Age = frac(Time * 0.32 + Rank.x + SeedB.x * 0.05);\n"
                     "return pow(saturate(1.0 - R * R), 1.5) * saturate((Noise - 0.533) * 4.0 + 0.6) * saturate(Age * 8.0) * pow(1.0 - Age, 1.4) * 0.34;", 1,
                     dict(Corner=2, SeedB=2, Rank=2, Time=1, Noise=1)),
    f"{MARK} Ember": ("float R = length(Corner * 2.0 - 1.0); float Beat = 0.65 + 0.35 * sin(Time * (1.0 + 2.0 * SeedB.y) + SeedB.x * 50.0);\n"
                      "return Colour * Strength * Beat * (0.35 * pow(saturate(1.0 - R), 2.0) + pow(saturate(1.0 - R * 2.2), 2.0));", 3, dict(Corner=2, SeedB=2, Time=1, Colour=3, Strength=1)),
    f"{MARK} MirrorMask": (MIRROR_MASK, 1, dict(P=3, On=1, Place=4)),
    f"{MARK} Mirror": (MIRROR, 3, dict(Before=3, Picture=0, Uv=2, V=3, W=3, Rough=1, Mask=1)),
    f"{MARK} Keep": ("return Before * (1.0 - Mask);", 1, dict(Before=1, Mask=1)),
    f"{MARK} Joints": (PARALLAX, 2, dict(Uv=2, Height=0, P=3, N=3, V=3, Cam=3, Tile=1, Depth=1, Relief=1, Reach=1)),
    f"{MARK} CoatReach": ("return Before * On * saturate((Reach - distance(P, Cam)) / max(Reach * 0.3, 1.0));", 1, dict(Before=1, P=3, Cam=3, On=1, Reach=1)),
    f"{MARK} Lamps": ("return Before * Scale;", 3, dict(Before=3, Scale=1)),
    f"{MARK} Deep": ("return lerp(1.0, saturate(ORMH.a), Amount);", 1, dict(ORMH=4, Amount=1)),
})


# ------------------------------------------------------------------ small helpers
def load(path):
    return EAL.load_asset(path) if EAL.does_asset_exist(path) else None


def shared(g, mpc, name, x, y):
    n = g.node(unreal.MaterialExpressionCollectionParameter, x, y, collection=mpc)
    n.set_editor_property("parameter_name", name)
    return n


def channel(g, src, keep, x, y):
    n = g.node(unreal.MaterialExpressionComponentMask, x, y, **{c: c in keep for c in "rgba"})
    g.wire(src, "", n, "")
    return n


def compiled(m):
    errors = list(MEL.recompile_material(m) or [])
    if errors:
        raise RuntimeError(f"{m.get_name()} does not compile: {[str(e)[:400] for e in errors[:3]]}")
    pm.save(m)
    pm.log("fx", m.get_name())


def is_mine(node):
    return isinstance(node, unreal.MaterialExpressionCustom) and str(node.get_editor_property("description")).startswith(MARK)


def before(m, prop):
    """What fed a material's pin before this script: (expression, output) or None."""
    node, out = MEL.get_material_property_input_node(m, prop), MEL.get_material_property_input_node_output_name(m, prop)
    if node is not None and is_mine(node):
        inputs = [n for n in MEL.get_inputs_for_material_expression(m, node)]
        first = inputs[0] if inputs else None
        return (first, "") if first is not None and not isinstance(first, unreal.MaterialExpressionConstant3Vector) else None
    return (node, str(out)) if node is not None else None


# ------------------------------------------------------------------ assets
def collection():
    mpc = pm.ensure("MPC_PW_CityFx", FX, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    scalars = {str(r.get_editor_property("parameter_name")) for r in mpc.get_editor_property("scalar_parameters")}
    if scalars == set(SCALARS):
        return mpc
    rows = []
    for name, value in SCALARS.items():
        row = unreal.CollectionScalarParameter()
        row.set_editor_property("parameter_name", name)
        row.set_editor_property("default_value", value)
        rows.append(row)
    mpc.set_editor_property("scalar_parameters", rows)
    rows = []
    for name, value in VECTORS.items():
        row = unreal.CollectionVectorParameter()
        row.set_editor_property("parameter_name", name)
        row.set_editor_property("default_value", unreal.LinearColor(*value))
        rows.append(row)
    mpc.set_editor_property("vector_parameters", rows)
    pm.save(mpc)
    return mpc


def mirror_target():
    rt = pm.ensure("RT_PW_Mirror", FX, unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
    rt.set_editor_properties(dict(size_x=960, size_y=540, render_target_format=unreal.TextureRenderTargetFormat.RTF_RGBA16F,
                                  address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP))
    pm.save(rt)
    return rt


def skies():
    folder = os.environ.get("PW_HDRI", "")
    for name in SKIES:
        path = f"{FX}/T_sky_{name}"
        file = os.path.join(folder, f"T_sky_{name}.hdr")
        if folder and os.path.exists(file) and load(path) is None:
            task = unreal.AssetImportTask()
            task.filename, task.destination_path, task.destination_name = file.replace("\\", "/"), FX, f"T_sky_{name}"
            task.automated = task.replace_existing = True
            task.save = False
            task.factory = unreal.TextureFactory()
            pm.TOOLS.import_asset_tasks([task])
        tex = load(path)
        if not isinstance(tex, unreal.TextureCube):
            raise RuntimeError(f"{path} is missing or no cube: set PW_HDRI to the folder pack_hdri.py wrote")
        pm.save(tex)
        pm.log("fx sky", name)


def particle(name, noise, lit=True):
    m = pm.ensure(f"M_PW_Fx{name}", FX, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    solid = name == "Leaf"
    m.set_editor_properties(dict(
        blend_mode=unreal.BlendMode.BLEND_MASKED if solid else unreal.BlendMode.BLEND_ADDITIVE if name == "Mote" else unreal.BlendMode.BLEND_TRANSLUCENT,
        shading_model=unreal.MaterialShadingModel.MSM_DEFAULT_LIT if lit else unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True, tangent_space_normal=True,
        translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL, enable_responsive_aa=name in ("Rain", "Splash", "Dust")))
    g = pm.Graph(m)
    uvs = [g.node(unreal.MaterialExpressionTextureCoordinate, -1800, 120 * i, coordinate_index=i) for i in range(4)]
    time = g.node(unreal.MaterialExpressionTime, -1800, 520)
    half = g.vector("HalfBox", (100.0, 100.0, 100.0, 0.0), -1800, 620, "Fx")
    obj, cam = g.node(unreal.MaterialExpressionObjectPositionWS, -1800, 980), g.node(unreal.MaterialExpressionCameraPositionWS, -1800, 1080)
    place = g.custom(f"{MARK} {name}", {
        "Corner": (uvs[0], ""), "SeedA": (uvs[1], ""), "SeedB": (uvs[2], ""), "Rank": (uvs[3], ""), "Time": (time, ""), "Half": (half, ""),
        "Share": (g.scalar("Share", 1.0, -1800, 740, "Fx"), ""), "Ground": (g.scalar("Ground", -100000.0, -1800, 820, "Fx"), ""),
        "Clear": (g.scalar("Clear", 40.0, -1800, 900, "Fx"), ""), "Obj": (obj, ""), "Cam": (cam, "")}, -1300, 500)
    g.to(place, "", MP.MP_WORLD_POSITION_OFFSET)

    def spots(metres):
        """The shared noise, another part of it for every quad."""
        where = g.node(unreal.MaterialExpressionAdd, -1300, 1300)
        g.wire(g.times(uvs[0], g.node(unreal.MaterialExpressionConstant, -1700, 1300, r=metres), -1500, 1300), "", where, "A")
        g.wire(uvs[1], "", where, "B")
        slide = g.node(unreal.MaterialExpressionPanner, -1150, 1300, speed_x=0.012, speed_y=-0.02)
        g.wire(where, "", slide, "Coordinate")
        n = g.node(unreal.MaterialExpressionTextureSample, -950, 1300, texture=noise, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
        g.wire(slide, "", n, "UVs")
        return n

    def colour(r, gr, b):
        g.to(g.node(unreal.MaterialExpressionConstant3Vector, -500, -200, constant=unreal.LinearColor(r, gr, b, 1)), "", MP.MP_BASE_COLOR)

    def soft(opacity, distance):
        fade = g.node(unreal.MaterialExpressionDepthFade, -300, 200, fade_distance_default=distance)
        g.wire(opacity, "", fade, "InOpacity")
        g.to(fade, "", MP.MP_OPACITY)

    corner, seed, clock = (uvs[0], ""), (uvs[2], ""), (time, "")
    if name == "Rain":
        colour(0.80, 0.85, 0.90)
        g.to(g.custom(f"{MARK} Streak", {"Corner": corner}, -600, 200), "", MP.MP_OPACITY)
    elif name == "Splash":
        colour(0.80, 0.85, 0.90)
        g.to(g.custom(f"{MARK} Ring", {"Corner": corner, "SeedB": seed, "Time": clock}, -600, 200), "", MP.MP_OPACITY)
    elif name == "Leaf":
        g.to(g.custom(f"{MARK} LeafColour", {"Corner": corner, "SeedB": seed}, -600, -200), "", MP.MP_BASE_COLOR)
        g.to(g.custom(f"{MARK} LeafShape", {"Corner": corner}, -600, 200), "", MP.MP_OPACITY_MASK)
        g.to(g.node(unreal.MaterialExpressionConstant, -500, 300, r=0.75), "", MP.MP_ROUGHNESS)
    elif name == "Dust":
        colour(0.75, 0.68, 0.55)
        g.to(g.custom(f"{MARK} Speck", {"Corner": corner}, -600, 200), "", MP.MP_OPACITY)
    elif name == "Mist":
        colour(0.82, 0.84, 0.86)
        far = g.node(unreal.MaterialExpressionPixelDepth, -900, 400)
        soft(g.custom(f"{MARK} Fog", {"Corner": corner, "Noise": (spots(1.7), "A"), "Far": (far, "")}, -600, 200), 250.0)
    elif name == "Steam":
        colour(0.88, 0.88, 0.88)
        soft(g.custom(f"{MARK} Puff", {"Corner": corner, "SeedB": seed, "Rank": (uvs[3], ""), "Time": clock, "Noise": (spots(0.6), "A")}, -600, 200), 12.0)
    else:
        g.to(g.custom(f"{MARK} Ember", {
            "Corner": corner, "SeedB": seed, "Time": clock, "Colour": (g.vector("Colour", (0.254, 0.078, 0.745, 1.0), -1000, 0, "Fx"), ""),
            "Strength": (g.scalar("Strength", 350.0, -1000, 200, "Fx", hi=5000.0), "")}, -600, 0), "", MP.MP_EMISSIVE_COLOR)
    compiled(m)


# ------------------------------------------------------------------ additions to finished masters
def finished(name):
    m = load(f"{pm.ROOT}/Materials/{name}")
    if not isinstance(m, unreal.Material):
        raise RuntimeError(f"{name} is missing: run bake_city.py and bake_kit.py first")
    return m


def sweep(m, used):
    """Nodes of an earlier run that nothing reads any more."""
    MEL.delete_unused_expressions(m)
    left = [n for n in MEL.get_material_expressions(m) if is_mine(n)]
    if len(left) != used:
        raise RuntimeError(f"{m.get_name()}: {len(left)} added nodes, expected {used}")


def water(mpc, picture):
    m = finished("M_PW_CityWater")
    g = pm.Graph(m)
    old = {p: before(m, p) for p in (MP.MP_EMISSIVE_COLOR, MP.MP_SPECULAR)}
    wave, rough = before(m, MP.MP_NORMAL), before(m, MP.MP_ROUGHNESS)
    none = g.node(unreal.MaterialExpressionConstant3Vector, 0, 1100, constant=unreal.LinearColor(0, 0, 0, 0))
    pos = g.node(unreal.MaterialExpressionWorldPosition, 0, 1200)
    place = shared(g, mpc, "MirrorPlace", 0, 1300)
    place4 = g.node(unreal.MaterialExpressionAppendVector, 250, 1300)
    g.wire(channel(g, place, "rgb", 120, 1260), "", place4, "A")
    g.wire(channel(g, place, "a", 120, 1360), "", place4, "B")
    mask = g.custom(f"{MARK} MirrorMask", {"P": (pos, ""), "On": (shared(g, mpc, "Mirror", 0, 1450), ""), "Place": (place4, "")}, 450, 1250)
    tex = g.node(unreal.MaterialExpressionTextureObject, 0, 1600, texture=picture, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
    uv = g.node(unreal.MaterialExpressionScreenPosition, 0, 1700)
    eye = g.node(unreal.MaterialExpressionCameraVectorWS, 0, 1800)
    glow = g.custom(f"{MARK} Mirror", {"Before": old[MP.MP_EMISSIVE_COLOR] or (none, ""), "Picture": (tex, ""), "Uv": (uv, "ViewportUV"), "V": (eye, ""), "W": wave,
                                       "Rough": rough, "Mask": (mask, "")}, 700, 1500)
    g.to(glow, "", MP.MP_EMISSIVE_COLOR)
    g.to(g.custom(f"{MARK} Keep", {"Before": old[MP.MP_SPECULAR], "Mask": (mask, "")}, 700, 1250), "", MP.MP_SPECULAR)
    sweep(m, 3)
    compiled(m)


def ground(mpc):
    m = finished("M_PW_CityGround")
    g = pm.Graph(m)
    nodes = list(MEL.get_material_expressions(m))
    readers = [n for n in nodes if isinstance(n, unreal.MaterialExpressionTextureSampleParameter2D) and str(n.get_editor_property("parameter_name")) in ("BaseColour", "Normal")]
    tile = next(n for n in nodes if isinstance(n, unreal.MaterialExpressionScalarParameter) and str(n.get_editor_property("parameter_name")) == "TileMetres")
    source = next(n for n in MEL.get_inputs_for_material_expression(m, readers[0]) if n is not None)
    if is_mine(source):
        source = MEL.get_inputs_for_material_expression(m, source)[0]
    height = g.node(unreal.MaterialExpressionTextureObjectParameter, -3000, 200, parameter_name="Height", group="Textures",
                    texture=load(f"{pm.ROOT}/Textures/T_scan_dirt_floor_ORMH"), sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
    deep = g.custom(f"{MARK} Joints", {
        "Uv": (source, ""), "Height": (height, ""), "P": (g.node(unreal.MaterialExpressionWorldPosition, -3000, 300), ""),
        "N": (g.node(unreal.MaterialExpressionVertexNormalWS, -3000, 400), ""), "V": (g.node(unreal.MaterialExpressionCameraVectorWS, -3000, 500), ""),
        "Cam": (g.node(unreal.MaterialExpressionCameraPositionWS, -3000, 600), ""), "Tile": (tile, ""),
        "Depth": (g.scalar("JointDepth", 1.2, -3000, 700, "Fx", hi=5.0), ""),
        "Relief": (shared(g, mpc, "Relief", -3000, 800), ""), "Reach": (shared(g, mpc, "ReliefReach", -3000, 900), "")}, -2500, 300)
    for n in readers:
        g.wire(deep, "", n, "UVs")
    sweep(m, 1)
    compiled(m)
    for ident, texture, depth in (("city_soil", "scan_dirt_floor", 1.6), ("city_road", "scan_asphalt_04", 0.8), ("city_footpath", "scan_concrete_pavement_02", 1.6), ("city_concrete", "scan_dirty_concrete", 0.6)):
        mi, tex = load(f"{pm.ROOT}/Surfaces/MI_{ident}"), load(f"{pm.ROOT}/Textures/T_{texture}_ORMH")
        if mi is None or tex is None:
            raise RuntimeError(f"MI_{ident} or its height picture is missing")
        MEL.set_material_instance_texture_parameter_value(mi, "Height", tex)
        MEL.set_material_instance_scalar_parameter_value(mi, "JointDepth", depth)
        MEL.update_material_instance(mi)
        pm.save(mi)


def coats(mpc):
    for name in ("M_PW_SurfaceCoat", "M_PW_PlainCoat", "M_PW_SurfaceWornCoat"):
        m = load(f"{pm.ROOT}/Materials/{name}")
        if m is None:
            pm.log("fx: no", name)
            continue
        g = pm.Graph(m)
        old = before(m, MP.MP_CUSTOM_DATA0)
        keep = g.custom(f"{MARK} CoatReach", {
            "Before": old, "P": (g.node(unreal.MaterialExpressionWorldPosition, -500, 1000), ""), "Cam": (g.node(unreal.MaterialExpressionCameraPositionWS, -500, 1100), ""),
            "On": (shared(g, mpc, "Coat", -500, 1200), ""), "Reach": (shared(g, mpc, "CoatReach", -500, 1300), "")}, -100, 1000)
        g.to(keep, "", MP.MP_CUSTOM_DATA0)
        sweep(m, 1)
        compiled(m)


def facade(mpc):
    m = finished("M_PW_CityFacade")
    g = pm.Graph(m)
    old = before(m, MP.MP_EMISSIVE_COLOR)
    g.to(g.custom(f"{MARK} Lamps", {"Before": old, "Scale": (shared(g, mpc, "LampScale", -300, 1300), "")}, 0, 1200), "", MP.MP_EMISSIVE_COLOR)
    sweep(m, 1)
    compiled(m)


def relief(noise):
    """Only joints go down (the centre of the height is 1), so a wall never leaves its collision and pieces that touch still touch."""
    maps = {s: load(f"{pm.ROOT}/Textures/T_brick_{s}") or load(f"{pm.ROOT}/Textures/T_scan_brick_wall_006_{s}") for s in ("BC", "N", "ORMH")}
    m = pm.build_master("M_PW_SurfaceDisp", maps, noise)
    g = pm.Graph(m)
    orm = next(n for n in MEL.get_material_expressions(m) if isinstance(n, unreal.MaterialExpressionTextureSampleParameter2D) and str(n.get_editor_property("parameter_name")) == "ORMH")
    deep = g.custom(f"{MARK} Deep", {"ORMH": (orm, "RGBA"), "Amount": (g.scalar("ReliefAmount", 0.6, -600, 800, "Fx"), "")}, -300, 800)
    g.to(deep, "", MP.MP_DISPLACEMENT)
    size = unreal.DisplacementScaling()
    size.set_editor_properties(dict(magnitude=0.8, center=1.0))
    m.set_editor_properties(dict(enable_tessellation=True, displacement_scaling=size, enable_displacement_fade=True))
    compiled(m)
    plain, moved = load(f"{pm.ROOT}/Materials/M_PW_Surface"), []
    for path in EAL.list_assets(f"{pm.ROOT}/Surfaces", recursive=False):
        name = path.rsplit(".", 1)[-1].lower()
        amount = next((a for key, a in RELIEF if key in name), None)
        if amount is None or any(word in name for word in NO_RELIEF):
            continue
        mi = load(path.rsplit(".", 1)[0])
        if not isinstance(mi, unreal.MaterialInstanceConstant) or mi.get_editor_property("parent") not in (plain, m):
            continue
        MEL.set_material_instance_parent(mi, m)  # its textures and values stay
        MEL.set_material_instance_scalar_parameter_value(mi, "ReliefAmount", amount)
        MEL.update_material_instance(mi)
        pm.save(mi)
        moved.append(name)
    pm.log("fx relief on", len(moved), ", ".join(sorted(moved)))


def main():
    pm.sh = types.SimpleNamespace(NODES=NODES)  # Graph.custom looks its HLSL up here; Unreal runs a script without a module of its own
    only = [s for s in os.environ.get("PW_FX_STAGE", "").split(",") if s]
    noise = load(NOISE)
    if noise is None:
        raise RuntimeError(f"{NOISE} is missing: run bake_kit.py first")
    mpc, picture = collection(), mirror_target()
    stages = {"skies": skies, "water": lambda: water(mpc, picture), "ground": lambda: ground(mpc), "coats": lambda: coats(mpc), "facade": lambda: facade(mpc), "relief": lambda: relief(noise),
              "particles": lambda: [particle(n, noise, n != "Mote") for n in ("Rain", "Splash", "Leaf", "Dust", "Mist", "Steam", "Mote")]}
    for name, stage in stages.items():
        if not only or name in only:
            stage()


if __name__ == "__main__":
    try:
        main()
        unreal.log("RENEW_FX_OK")
    except Exception:  # a commandlet hides a Python traceback unless it is logged
        unreal.log_error("RENEW_FX_FAIL " + traceback.format_exc())
        raise
