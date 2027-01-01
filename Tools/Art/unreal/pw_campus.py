"""Masters of the 2042 campuses that the older city did not need: glass with energy lines, lines of light that keep their strength on the screen by day
and by night, shaped fields, the rain veil, shallow water and the far city. Used by pw_materials.build_master for surfaces of kind "campus"."""
import unreal

MP, MEL = unreal.MaterialProperty, unreal.MaterialEditingLibrary
KINDS = unreal.CustomMaterialOutputType

# name: (scalars with their defaults, drawn through)
MASTERS = {
    "M_PW_CampusGlass": (dict(Gap=0.0, Line=0.022, Glow=1.3, Roughness=0.03, Specular=1.0), True),
    "M_PW_CampusGlow": (dict(Day=1.0, Night=1.0, Roughness=0.3), False),
    "M_PW_CampusField": (dict(Glow=0.5, Base=0.03, Edge=0.6, Cell=0.0, Scan=0.0), True),
    "M_PW_CampusVeil": (dict(Glow=0.5, Rest=0.10, Cell=3.0), True),
    "M_PW_CampusWater": (dict(Waves=1.0, Roughness=0.02, Deep=1.0), True),
    "M_PW_CampusFar": (dict(Lit=9.0), False),
}


def scalars():
    return {name: set(values) for name, (values, _) in MASTERS.items()}


def coded(g, title, code, size, inputs, x, y):
    n = g.node(unreal.MaterialExpressionCustom, x, y, description=title, code=code, output_type={1: KINDS.CMOT_FLOAT1, 3: KINDS.CMOT_FLOAT3}[size])
    pins = []
    for name in inputs:
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", name)
        pins.append(pin)
    n.set_editor_property("inputs", pins)
    for name, (src, out) in inputs.items():
        g.wire(src, out, n, name)
    return n


def seen(g, src, x, y):
    """A brightness that stays the same on the screen whatever the eye is used to: 1 is as bright as white paper there."""
    n = g.node(unreal.MaterialExpressionEyeAdaptationInverse, x, y)
    g.wire(src, "", n, "LightValue")
    g.wire(g.node(unreal.MaterialExpressionConstant, x - 150, y + 90, r=1.0), "", n, "Alpha")
    return n


HEX = """
float2 R = float2(1.0, 1.7320508);
float2 Q = (abs(N.z) > 0.6 ? P.xy : float2(P.x * abs(N.y) + P.y * abs(N.x), P.z)) * 0.01 / max(Cell, 0.01);
float2 A = fmod(abs(Q), R) - R * 0.5, B = fmod(abs(Q + R * 0.5), R) - R * 0.5;
float2 C = dot(A, A) < dot(B, B) ? A : B;
C = abs(C);
float Wall = 0.5 - max(dot(C, normalize(R)), C.x);
float W = fwidth(Wall);
float Hexes = Cell > 0.0 ? 1.0 - smoothstep(0.012, 0.012 + max(W * 1.5, 0.008), Wall) : 0.0;
"""


def inputs(g):
    nodes = {"P": g.node(unreal.MaterialExpressionWorldPosition, -1500, 0), "N": g.node(unreal.MaterialExpressionVertexNormalWS, -1500, 120),
             "V": g.node(unreal.MaterialExpressionCameraVectorWS, -1500, 240), "T": g.node(unreal.MaterialExpressionTime, -1500, 360), "UV": g.node(unreal.MaterialExpressionTextureCoordinate, -1500, 480)}
    return {k: (v, "") for k, v in nodes.items()}


def build(name, m, g, pm):
    values, _ = MASTERS[name]
    see = inputs(g)
    num = {k: (g.scalar(k, v, -1500, 700 + 90 * i, "Campus", -10.0, 100.0), "") for i, (k, v) in enumerate(values.items())}
    tint = g.vector("Tint", (0.05, 0.62, 0.56, 1), -1500, -200, "Campus")
    mode, model = unreal.BlendMode, unreal.MaterialShadingModel
    weather = lambda which, y: (g.weather(pm.build_effects_collection(), which, -1500, y), "")
    if name == "M_PW_CampusGlass":
        m.set_editor_properties(dict(blend_mode=mode.BLEND_TRANSLUCENT, shading_model=model.MSM_THIN_TRANSLUCENT, two_sided=True, used_with_nanite=False, tangent_space_normal=True,
                                     translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING, screen_space_reflections=True))
        line = coded(g, "EnergyLine", """
if (Gap <= 0.0) return 0.0;
float X = UV.x + 0.16 * sin(UV.y * 1.7);
float D = abs(frac(X / Gap) - 0.5) * Gap;
float W = fwidth(X) * 0.75;
float On = smoothstep(Line * 0.5 + W, Line * 0.5 - W * 0.2, D) * saturate(Line / max(W * 2.0, Line));
return On * (0.55 + 0.45 * sin(UV.y * 2.2 - T * 1.4));
""", 1, {"UV": see["UV"], "T": see["T"], "Gap": num["Gap"], "Line": num["Line"]}, -900, 0)
        g.to(seen(g, coded(g, "LineLight", "return float3(0.05, 0.80, 0.72) * On * Glow;", 3, {"On": (line, ""), "Glow": num["Glow"]}, -600, 0), -300, 0), "", MP.MP_EMISSIVE_COLOR)
        g.to(coded(g, "Cover", "return saturate(0.012 + On);", 1, {"On": (line, "")}, -600, 200), "", MP.MP_OPACITY)
        g.to(g.node(unreal.MaterialExpressionConstant3Vector, -500, -150, constant=unreal.LinearColor(0.2, 0.21, 0.2, 1)), "", MP.MP_BASE_COLOR)
        g.to(num["Roughness"][0], "", MP.MP_ROUGHNESS)
        g.to(num["Specular"][0], "", MP.MP_SPECULAR)
        out = g.node(unreal.MaterialExpressionThinTranslucentMaterialOutput, -300, 700)
        g.wire(tint, "", out, "TransmittanceColor")
    elif name == "M_PW_CampusGlow":
        m.set_editor_properties(dict(blend_mode=mode.BLEND_OPAQUE, shading_model=model.MSM_DEFAULT_LIT, used_with_nanite=True, two_sided=False))
        light = coded(g, "Shine", "return Tint * lerp(Day, After, Night);", 3, {"Tint": (tint, ""), "Day": num["Day"], "After": num["Night"], "Night": weather("Night", 1100)}, -900, 0)
        g.to(seen(g, light, -500, 0), "", MP.MP_EMISSIVE_COLOR)
        g.to(coded(g, "Body", "return Tint * 0.35 + 0.08;", 3, {"Tint": (tint, "")}, -600, -150), "", MP.MP_BASE_COLOR)
        g.to(num["Roughness"][0], "", MP.MP_ROUGHNESS)
    elif name in ("M_PW_CampusField", "M_PW_CampusVeil"):
        m.set_editor_properties(dict(blend_mode=mode.BLEND_ADDITIVE, shading_model=model.MSM_UNLIT, two_sided=True, used_with_nanite=False))
        if name == "M_PW_CampusField":
            code = HEX + """
float F = pow(1.0 - abs(dot(N, V)), 3.0);
float Lines = Scan > 0.0 ? 0.75 + 0.25 * sin(P.z * 0.9 * Scan - T * 2.5) : 1.0;
float Slow = 0.9 + 0.1 * sin(T * 1.3 + P.x * 0.01);
return Tint * Glow * (Base + Edge * F + 0.5 * Hexes) * Lines * Slow;
"""
            pins = {k: see[k] for k in ("P", "N", "V", "T")} | {k: num[k] for k in ("Glow", "Base", "Edge", "Cell", "Scan")}
        else:
            code = HEX + """
float F = pow(1.0 - abs(dot(N, V)), 2.5);
float Ring = 0.0;
for (int I = 0; I < 2; ++I)
{
    float2 C = floor(Q * 1.7 + I * 0.37), L = frac(Q * 1.7 + I * 0.37) - 0.5;
    float H = frac(sin(dot(C, float2(12.9898, 78.233)) + I) * 43758.5453);
    float Age = frac(T * 0.9 + H);
    Ring += smoothstep(0.05, 0.0, abs(length(L) - Age * 0.45)) * (1.0 - Age);
}
return Tint * Glow * lerp(Rest, 1.0, Rain) * (0.02 + 0.30 * F + 0.34 * Hexes * (0.5 + 0.5 * sin(T * 0.8 + P.x * 0.002)) + 0.8 * Ring * Rain);
"""
            pins = {k: see[k] for k in ("P", "N", "V", "T")} | {k: num[k] for k in ("Glow", "Rest", "Cell")} | {"Rain": weather("Rain", 1100)}
        g.to(seen(g, coded(g, "Field", code, 3, {"Tint": (tint, "")} | pins, -900, 0), -400, 0), "", MP.MP_EMISSIVE_COLOR)
    elif name == "M_PW_CampusWater":
        m.set_editor_properties(dict(blend_mode=mode.BLEND_OPAQUE, shading_model=model.MSM_SINGLE_LAYER_WATER, two_sided=False, used_with_nanite=False, tangent_space_normal=False))
        wave = coded(g, "Ripples", """
float2 Q = P.xy * 0.01;
float2 S = float2(0.0, 0.0);
Q += 0.3 * float2(sin(Q.y * 0.7), sin(Q.x * 0.6 + 1.7));
S += float2(0.9, 0.43) * cos(dot(Q, float2(0.9, 0.43)) * 2.1 - T * 1.1) * 0.010;
S += float2(-0.55, 0.83) * cos(dot(Q, float2(-0.55, 0.83)) * 3.7 - T * 1.6) * 0.009;
S += float2(0.2, 0.98) * cos(dot(Q, float2(0.2, 0.98)) * 7.3 - T * 2.4) * 0.007;
S += float2(0.97, -0.24) * cos(dot(Q, float2(0.97, -0.24)) * 12.0 - T * 3.3) * 0.005;
for (int I = 0; I < 3; ++I)
{
    float2 C = floor(Q * 2.2 + I * 0.37), L = frac(Q * 2.2 + I * 0.37) - 0.5;
    float H = frac(sin(dot(C, float2(12.9898, 78.233)) + I) * 43758.5453);
    float Age = frac(T * 1.1 + H), D = length(L);
    S += L / max(D, 0.02) * sin((D - Age * 0.5) * 60.0) * smoothstep(0.08, 0.0, abs(D - Age * 0.5)) * (1.0 - Age) * 0.25 * Rain;
}
return normalize(float3(-S * Waves, 1.0));
""", 3, {"P": see["P"], "T": see["T"], "Waves": num["Waves"], "Rain": weather("Rain", 1100)}, -900, 100)
        g.to(wave, "", MP.MP_NORMAL)
        g.to(g.node(unreal.MaterialExpressionConstant3Vector, -500, -150, constant=unreal.LinearColor(0, 0, 0, 1)), "", MP.MP_BASE_COLOR)
        g.to(num["Roughness"][0], "", MP.MP_ROUGHNESS)
        g.to(g.node(unreal.MaterialExpressionConstant, -500, 300, r=0.3), "", MP.MP_SPECULAR)
        g.to(g.node(unreal.MaterialExpressionConstant, -500, 380, r=0.0), "", MP.MP_OPACITY)
        out = g.node(unreal.MaterialExpressionSingleLayerWaterMaterialOutput, -300, 700)
        g.wire(coded(g, "Scatter", "return Tint * 0.0032 * Deep;", 3, {"Tint": (tint, ""), "Deep": num["Deep"]}, -700, 600), "", out, "ScatteringCoefficients")
        g.wire(coded(g, "Absorb", "return (1.0 - Tint) * 0.0075 * Deep;", 3, {"Tint": (tint, ""), "Deep": num["Deep"]}, -700, 800), "", out, "AbsorptionCoefficients")
    elif name == "M_PW_CampusFar":
        m.set_editor_properties(dict(blend_mode=mode.BLEND_OPAQUE, shading_model=model.MSM_DEFAULT_LIT, used_with_nanite=True, two_sided=False, tangent_space_normal=True))
        code = """
float2 Q = float2(abs(N.y) > abs(N.x) ? P.x : P.y, P.z) * 0.01 / float2(3.1, 3.5);
float2 C = floor(Q), F = frac(Q);
float2 W = fwidth(Q);
float Pane = smoothstep(0.24 - W.x, 0.24 + W.x, F.x) * smoothstep(0.76 + W.x, 0.76 - W.x, F.x) * smoothstep(0.28 - W.y, 0.28 + W.y, F.y) * smoothstep(0.80 + W.y, 0.80 - W.y, F.y) * step(abs(N.z), 0.5);
Pane = lerp(Pane, 0.27 * step(abs(N.z), 0.5), saturate(max(W.x, W.y) * 1.6));
float H = frac(sin(dot(C, float2(12.9898, 78.233))) * 43758.5453);
"""
        pins = {"P": see["P"], "N": see["N"]}
        g.to(coded(g, "Wall", code + """
float Ledge = smoothstep(0.06, 0.02, abs(F.y - 0.04));
float Stain = 0.86 + 0.14 * sin(P.x * 0.003 + P.y * 0.004) + 0.06 * sin(P.z * 0.02 + P.x * 0.01);
return lerp(Tint * Stain * (1.0 - 0.25 * Ledge), float3(0.05, 0.065, 0.07) + 0.10 * H * Tint, Pane);
""", 3, pins | {"Tint": (tint, "")}, -900, 0), "", MP.MP_BASE_COLOR)
        g.to(coded(g, "Sheen", code + "return lerp(0.8, 0.12, Pane);", 1, pins, -900, 200), "", MP.MP_ROUGHNESS)
        g.to(coded(g, "Evening", code + "return lerp(float3(1.0, 0.62, 0.32), float3(0.85, 0.85, 0.75), step(0.8, frac(H * 7.0))) * Pane * step(0.62, H) * Lit * Night;", 3, pins | {"Lit": num["Lit"], "Night": weather("Night", 1100)}, -900, 400),
             "", MP.MP_EMISSIVE_COLOR)
