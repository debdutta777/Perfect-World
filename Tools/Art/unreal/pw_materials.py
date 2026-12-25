"""Editor-side builder for Perfect World's surface materials. Run inside Unreal's Python.

What it makes, all under /Game/PW:
  Materials/M_PW_Surface      opaque master: real-scale texture sets, tint, weathering, wetness
  Materials/M_PW_Glass        thin translucent-looking glass done opaque-masked for cost (see build_glass)
  Materials/M_PW_Emissive     lamps, lit windows, signs
  Materials/M_PW_Prop         scanned props with their own unwrapped textures; M_PW_PropMasked adds cut-out holes and
                              M_PW_Foliage adds cut-out leaves that light shines through
  Materials/MPC_PW_Weather    Wetness, RainStreaks, GroundZ, TimeOfDay: one place for the game to drive the look
  Surfaces/MI_<id>            one instance per row of surfaces.json

Two ways to map a texture, chosen per instance by the UseMeshUV switch:
  off  the surface is projected from world space along the face's dominant axis, so any scaled box shows bricks and
       plaster at true size with one texture sample per map (boxes are axis aligned, so nothing needs blending)
  on   the mesh's own UV0, authored in metres
"""
import json
import os

import unreal

ROOT = "/Game/PW"
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty


def log(*parts):
    unreal.log("PWART " + " ".join(str(p) for p in parts))


def fresh(name, folder, cls, factory):
    path = f"{folder}/{name}"
    if EAL.does_asset_exist(path):
        EAL.delete_asset(path)
    asset = TOOLS.create_asset(name, folder, cls, factory)
    if asset is None:
        raise RuntimeError(f"could not create {path}")
    return asset


# ------------------------------------------------------------------ textures
def import_textures(folder, dest=f"{ROOT}/Textures", names=None):
    """Imports T_<id>_{BC,N,ORMH}.png with the right colour space and compression. Returns {id: {suffix: texture}}."""
    tasks, found = [], {}
    for file in sorted(os.listdir(folder)):
        stem, ext = os.path.splitext(file)
        if ext.lower() != ".png" or not stem.startswith("T_"):
            continue
        ident, suffix = stem[2:].rsplit("_", 1)
        if suffix not in ("BC", "N", "ORMH") or (names and ident not in names):
            continue
        task = unreal.AssetImportTask()
        task.filename, task.destination_path, task.destination_name = os.path.join(folder, file), dest, stem
        task.automated = task.replace_existing = task.save = True
        tasks.append((task, ident, suffix, f"{dest}/{stem}"))
    TOOLS.import_asset_tasks([t[0] for t in tasks])
    for _, ident, suffix, path in tasks:
        tex = EAL.load_asset(path)
        if tex is None:
            raise RuntimeError(f"import failed: {path}")
        if suffix == "N":
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property("srgb", False)
            tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
        else:
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)
            tex.set_editor_property("srgb", suffix == "BC")
        tex.set_editor_property("virtual_texture_streaming", False)
        EAL.save_loaded_asset(tex)
        found.setdefault(ident, {})[suffix] = tex
    log("textures", len(tasks))
    return found


# ------------------------------------------------------------------ small graph helpers
class Graph:
    def __init__(self, material):
        self.m = material

    def node(self, cls, x, y, **props):
        n = MEL.create_material_expression(self.m, cls, x, y)
        for key, value in props.items():
            n.set_editor_property(key, value)
        return n

    def scalar(self, name, value, x, y, group="Surface", lo=0.0, hi=1.0):
        return self.node(unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=value,
                         group=group, slider_min=lo, slider_max=hi)

    def vector(self, name, colour, x, y, group="Surface"):
        return self.node(unreal.MaterialExpressionVectorParameter, x, y, parameter_name=name,
                         default_value=unreal.LinearColor(*colour), group=group)

    def texture(self, name, tex, kind, x, y):
        return self.node(unreal.MaterialExpressionTextureSampleParameter2D, x, y, parameter_name=name, texture=tex,
                         sampler_type=kind, group="Textures")

    def custom(self, title, code, output, inputs, x, y):
        n = self.node(unreal.MaterialExpressionCustom, x, y, description=title, code=code, output_type=output)
        pins = []
        for name in inputs:
            pin = unreal.CustomInput()
            pin.set_editor_property("input_name", name)
            pins.append(pin)
        n.set_editor_property("inputs", pins)
        for name, (src, out) in inputs.items():
            self.wire(src, out, n, name)
        return n

    def wire(self, src, out, dst, pin):
        if not MEL.connect_material_expressions(src, out, dst, pin):
            raise RuntimeError(f"cannot connect {src.get_name()}.{out} -> {dst.get_name()}.{pin}")

    def to(self, src, out, prop):
        if not MEL.connect_material_property(src, out, prop):
            raise RuntimeError(f"cannot connect {src.get_name()}.{out} -> {prop}")


F1, F2, F3, F4 = (unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT2,
                  unreal.CustomMaterialOutputType.CMOT_FLOAT3, unreal.CustomMaterialOutputType.CMOT_FLOAT4)

# Which world plane a face lies in. X-facing faces read (Y, -Z), Y-facing (X, -Z), flat ones (X, Y); -Z keeps
# image-down pointing at the ground so streaks and brick courses are upright.
PROJECT = """
float3 A = abs(N);
float2 UV = (A.z > A.x && A.z > A.y) ? P.xy : (A.x > A.y ? float2(P.y * sign(N.x), -P.z) : float2(-P.x * sign(N.y), -P.z));
return lerp(UV / 100.0, MeshUV, UseMesh) / max(Tile, 0.01);
"""

# Turns the sampled tangent normal into world space for the same choice of plane.
TO_WORLD = """
float3 T = float3(S.xy * Strength, S.z);
float3 A = abs(N);
float3 W;
if (A.z > A.x && A.z > A.y)      W = float3(T.x, T.y, T.z * sign(N.z));
else if (A.x > A.y)              W = float3(T.z * sign(N.x), T.x * sign(N.x), -T.y);
else                             W = float3(-T.x * sign(N.y), T.z * sign(N.y), -T.y);
return normalize(W);
"""

# Rain streaks fall from the top of a wall, dirt splashes up from the ground, and everything varies slowly over metres.
WEATHER = """
float3 A = abs(N);
float Wall = 1.0 - saturate((A.z - 0.35) * 4.0);
float2 M = P.xy / 100.0 + P.z / 260.0;
float Slow = Noise0.r * 0.6 + Noise1.r * 0.4;
float Streak = saturate((StreakTex.g - 0.42) * 3.2) * Wall * Streaks;
float Up = saturate(1.0 - (P.z - GroundZ) / 75.0);
float Splash = Wall * Splashes * saturate(Up * 1.5 - 0.5 + (Slow - 0.5) * 1.4);
float Macro = 1.0 + (Slow - 0.5) * 2.0 * MacroAmount;
return float4(Macro, Streak, Splash, Wall);
"""

COLOUR = """
float3 C = lerp(BC.rgb, BC.rgb * Tint * TintNorm, BC.a * TintAmount);
C *= W.x;
C = lerp(C, C * float3(0.42, 0.40, 0.36), W.y * 0.75);
C = lerp(C, C * float3(0.50, 0.46, 0.38), W.z * 0.80);
float Porous = saturate(Rough * 1.25 - 0.2);
return C * lerp(1.0, lerp(0.92, 0.58, Porous), Wet);
"""

ROUGH = """
float R = saturate(ORMH.g + Bias + W.y * 0.06 + W.z * 0.05);
float Flat = 1.0 - W.w;
float Puddle = Flat * saturate((Wet - 0.45) * 2.2) * saturate((0.52 - ORMH.a) * 6.0);
return lerp(lerp(R, R * 0.55, Wet), 0.06, Puddle);
"""


def build_weather_collection():
    path = f"{ROOT}/Materials/MPC_PW_Weather"
    if EAL.does_asset_exist(path):
        return EAL.load_asset(path)
    mpc = TOOLS.create_asset("MPC_PW_Weather", f"{ROOT}/Materials", unreal.MaterialParameterCollection,
                             unreal.MaterialParameterCollectionFactoryNew())
    rows = []
    for name, value in (("Wetness", 0.0), ("RainStreaks", 1.0), ("GroundZ", -200.0), ("TimeOfDay", 0.5)):
        row = unreal.CollectionScalarParameter()
        row.set_editor_property("parameter_name", name)
        row.set_editor_property("default_value", value)
        rows.append(row)
    mpc.set_editor_property("scalar_parameters", rows)
    EAL.save_loaded_asset(mpc)
    return mpc


def build_surface_master(default_set, noise):
    """default_set is {'BC','N','ORMH'} textures; noise is a tileable greyscale-ish texture reused for weathering."""
    mpc = build_weather_collection()
    m = fresh("M_PW_Surface", f"{ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("tangent_space_normal", False)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("used_with_nanite", True)
    g = Graph(m)
    ST = unreal.MaterialSamplerType

    pos = g.node(unreal.MaterialExpressionWorldPosition, -2600, 0)
    nrm = g.node(unreal.MaterialExpressionVertexNormalWS, -2600, 160)
    uv0 = g.node(unreal.MaterialExpressionTextureCoordinate, -2600, 300)
    use = g.scalar("UseMeshUV", 0.0, -2600, 420)
    tile = g.scalar("TileMetres", 3.0, -2600, 520, lo=0.1, hi=8.0)
    uv = g.custom("Project", PROJECT, F2, {"P": (pos, ""), "N": (nrm, ""), "MeshUV": (uv0, ""), "UseMesh": (use, ""),
                                           "Tile": (tile, "")}, -2200, 100)

    bc = g.texture("BaseColour", default_set["BC"], ST.SAMPLERTYPE_COLOR, -1800, -300)
    no = g.texture("Normal", default_set["N"], ST.SAMPLERTYPE_NORMAL, -1800, 0)
    orm = g.texture("ORMH", default_set["ORMH"], ST.SAMPLERTYPE_LINEAR_COLOR, -1800, 300)
    for t in (bc, no, orm):
        g.wire(uv, "", t, "UVs")

    # Weathering reads one shared noise texture at three scales; no extra textures per surface.
    def noise_at(metres_u, metres_v, x, y):
        code = ("float3 A = abs(N); float2 UV = (A.z > A.x && A.z > A.y) ? P.xy : (A.x > A.y ? float2(P.y, -P.z) : float2(P.x, -P.z));"
                f"return UV / float2({metres_u * 100.0:.1f}, {metres_v * 100.0:.1f});")
        where = g.custom(f"Noise {metres_u}x{metres_v}", code, F2, {"P": (pos, ""), "N": (nrm, "")}, x - 340, y)
        sample = g.node(unreal.MaterialExpressionTextureSample, x, y, texture=noise, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
        g.wire(where, "", sample, "UVs")
        return sample

    n0, n1, n2 = noise_at(11.0, 11.0, -1800, 700), noise_at(3.7, 3.7, -1800, 960), noise_at(1.6, 17.0, -1800, 1220)

    def weather_param(name, x, y):
        n = g.node(unreal.MaterialExpressionCollectionParameter, x, y, collection=mpc)
        n.set_editor_property("parameter_name", name)
        return n

    ground, wet_g, streak_g = (weather_param("GroundZ", -1500, 1300), weather_param("Wetness", -1500, 1400),
                               weather_param("RainStreaks", -1500, 1500))
    wet_r = g.scalar("WetResponse", 1.0, -1500, 1600, "Weather")
    wet = g.node(unreal.MaterialExpressionMultiply, -1250, 1450)
    g.wire(wet_g, "", wet, "A"); g.wire(wet_r, "", wet, "B")
    streaks = g.node(unreal.MaterialExpressionMultiply, -1250, 1580)
    g.wire(streak_g, "", streaks, "A"); g.wire(g.scalar("Streaks", 0.35, -1500, 1700, "Weather"), "", streaks, "B")
    weather = g.custom("Weather", WEATHER, F4, {
        "P": (pos, ""), "N": (nrm, ""), "Noise0": (n0, ""), "Noise1": (n1, ""), "StreakTex": (n2, ""),
        "Streaks": (streaks, ""), "Splashes": (g.scalar("GroundSplash", 0.5, -1500, 1800, "Weather"), ""),
        "MacroAmount": (g.scalar("MacroVariation", 0.10, -1500, 1900, "Weather"), ""), "GroundZ": (ground, "")}, -1000, 900)

    tint = g.vector("Tint", (1.0, 1.0, 1.0, 1.0), -1400, -520)
    # An instance can carry its own colour in custom data 0..2 (all zero means "use the material's tint").
    inst = g.node(unreal.MaterialExpressionPerInstanceCustomData3Vector, -1400, -700)
    inst.set_editor_property("data_index", 0)
    inst.set_editor_property("const_default_value", unreal.LinearColor(0, 0, 0, 0))
    pick = g.custom("InstanceTint", "return dot(I, float3(1, 1, 1)) > 0.001 ? I : T;", F3,
                    {"I": (inst, ""), "T": (tint, "")}, -1100, -620)
    colour = g.custom("Colour", COLOUR, F3, {
        "BC": (bc, "RGBA"), "Tint": (pick, ""), "TintNorm": (g.vector("TintNorm", (1.0, 1.0, 1.0, 1.0), -1400, -420), ""),
        "TintAmount": (g.scalar("TintAmount", 0.0, -1400, -340), ""), "W": (weather, ""), "Wet": (wet, ""),
        "Rough": (orm, "G")}, -600, -300)
    rough = g.custom("Roughness", ROUGH, F1, {
        "ORMH": (orm, "RGBA"), "W": (weather, ""), "Wet": (wet, ""),
        "Bias": (g.scalar("RoughnessBias", 0.0, -1000, 420, lo=-0.5, hi=0.5), "")}, -600, 300)
    world_n = g.custom("WorldNormal", TO_WORLD, F3, {
        "S": (no, "RGB"), "N": (nrm, ""), "Strength": (g.scalar("NormalStrength", 1.0, -1400, 120, hi=3.0), "")}, -600, 0)

    g.to(colour, "", MP.MP_BASE_COLOR)
    g.to(world_n, "", MP.MP_NORMAL)
    g.to(rough, "", MP.MP_ROUGHNESS)
    g.to(orm, "B", MP.MP_METALLIC)
    g.to(orm, "R", MP.MP_AMBIENT_OCCLUSION)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    log("master M_PW_Surface saved")
    return m


def srgb_to_linear(value):
    c = value / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def build_instances(rows, textures, master, texture_dir):
    """rows come from surfaces.json: id, set, tile_m, optional tint [r,g,b] in sRGB 0..255 and scalar overrides.
    The texture's own mean colour is divided out, so a tinted surface averages exactly the colour asked for."""
    count = 0
    for row in rows:
        if row.get("kind", "surface") != "surface":
            continue
        mi = fresh(f"MI_{row['id']}", f"{ROOT}/Surfaces", unreal.MaterialInstanceConstant,
                   unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, master)
        maps = textures[row["set"]]
        for param, suffix in (("BaseColour", "BC"), ("Normal", "N"), ("ORMH", "ORMH")):
            MEL.set_material_instance_texture_parameter_value(mi, param, maps[suffix])
        MEL.set_material_instance_scalar_parameter_value(mi, "TileMetres", float(row["tile_m"]))
        if "tint" in row:
            with open(os.path.join(texture_dir, f"T_{row['set']}.json"), encoding="utf-8") as handle:
                mean = json.load(handle)["mean_linear"]
            MEL.set_material_instance_vector_parameter_value(
                mi, "TintNorm", unreal.LinearColor(*[1.0 / max(c, 0.02) for c in mean], 1.0))
            MEL.set_material_instance_scalar_parameter_value(mi, "TintAmount", 1.0)
            MEL.set_material_instance_vector_parameter_value(
                mi, "Tint", unreal.LinearColor(*[srgb_to_linear(c) for c in row["tint"]], 1.0))
        for name, value in row.get("scalars", {}).items():
            MEL.set_material_instance_scalar_parameter_value(mi, name, float(value))
        MEL.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
        count += 1
    log("instances", count)


def load_rows(path):
    """Reads surfaces.json and every surfaces_<family>.json beside it. A repeated id is an error, never a silent win."""
    rows, folder = [], os.path.dirname(os.path.abspath(path))
    for name in sorted(os.listdir(folder)):
        if name.startswith("surfaces") and name.endswith(".json"):
            with open(os.path.join(folder, name), encoding="utf-8") as handle:
                rows += json.load(handle)["surfaces"]
    ids = [r["id"] for r in rows]
    twice = sorted({i for i in ids if ids.count(i) > 1})
    if twice:
        raise RuntimeError(f"surface ids defined twice: {twice}")
    return rows


# ------------------------------------------------------------------ the simpler kinds
def _simple_master(name, build, **props):
    m = fresh(name, f"{ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("used_with_nanite", True)
    for key, value in props.items():
        m.set_editor_property(key, value)
    build(Graph(m))
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def build_plain_master():
    def graph(g):
        g.to(g.vector("Tint", (0.5, 0.5, 0.5, 1), -500, 0), "", MP.MP_BASE_COLOR)
        g.to(g.scalar("Roughness", 0.5, -500, 200), "", MP.MP_ROUGHNESS)
        g.to(g.scalar("Metallic", 0.0, -500, 300), "", MP.MP_METALLIC)
    return _simple_master("M_PW_Plain", graph)


def build_emissive_master():
    def graph(g):
        tint, strength = g.vector("Tint", (1, 0.8, 0.55, 1), -700, 0), g.scalar("Strength", 4.0, -700, 200, hi=50.0)
        mul = g.node(unreal.MaterialExpressionMultiply, -400, 50)
        g.wire(tint, "", mul, "A"); g.wire(strength, "", mul, "B")
        g.to(mul, "", MP.MP_EMISSIVE_COLOR)
        g.to(tint, "", MP.MP_BASE_COLOR)
        g.to(g.scalar("Roughness", 0.35, -500, 320), "", MP.MP_ROUGHNESS)
    return _simple_master("M_PW_Emissive", graph)


# Looks through the pane into an imagined room: intersects the view ray with a box behind the glass, then shades its
# walls, floor and ceiling. Costs a few instructions, needs no geometry, and gives every window depth and parallax.
ROOM = """
float3 V = normalize(P - Cam);
float3 A = abs(N);
float3 U = A.x > A.y ? float3(0, sign(N.x), 0) : float3(-sign(N.y), 0, 0);
float2 Q = float2(dot(P, U), P.z) / float2(320.0, 300.0);
float2 Cell = floor(Q), F = frac(Q);
float3 D = float3(dot(V, U) / 320.0, V.z / 300.0, max(-dot(V, N), 0.02) / 380.0);
float3 Far = float3(((D.xy > 0 ? 1.0 : 0.0) - F) / (abs(D.xy) < 1e-5 ? 1e-5 : D.xy), 1.0 / D.z);
float T = min(min(Far.x, Far.y), Far.z);
float3 Hit = float3(F + D.xy * T, D.z * T);
float R = frac(sin(dot(Cell + floor(dot(P, abs(N)) / 900.0), float2(12.9898, 78.233))) * 43758.5453);
float3 Wall = lerp(float3(0.42, 0.36, 0.26), float3(0.24, 0.33, 0.31), R);
float3 C = Far.z <= min(Far.x, Far.y) ? Wall : (Far.x < Far.y ? Wall * 0.8 : (D.y > 0 ? 0.62 : float3(0.20, 0.08, 0.06)));
float Cupboard = step(0.52 + 0.2 * R, Hit.x) * step(Hit.x, 0.80 + 0.12 * R) * step(Hit.y, 0.62) * step(0.93, Hit.z);
C = lerp(C, float3(0.09, 0.05, 0.03), Cupboard);
float Curtain = smoothstep(0.30 + 0.14 * R, 0.24 + 0.14 * R, abs(F.x - (R > 0.5 ? 0.10 : 0.90)));
float Fold = 0.72 + 0.28 * sin(Q.x * 190.0 + sin(Q.y * 5.0) * 1.4);
float3 Cloth = lerp(float3(0.42, 0.13, 0.09), float3(0.50, 0.42, 0.22), frac(R * 7.0)) * Fold;
float Fall = saturate(1.15 - 0.75 * Hit.z);
return lerp(C * Fall, Cloth, Curtain * step(0.35, frac(R * 3.0)));
"""


def build_glass_master():
    """Window glass is opaque: reflections in front, an imagined room behind. Lamplight inside is one parameter."""
    def graph(g):
        pos, nrm, cam = (g.node(unreal.MaterialExpressionWorldPosition, -1500, 0), g.node(unreal.MaterialExpressionVertexNormalWS, -1500, 150),
                         g.node(unreal.MaterialExpressionCameraPositionWS, -1500, 300))
        room = g.custom("Room", ROOM, F3, {"P": (pos, ""), "N": (nrm, ""), "Cam": (cam, "")}, -1100, 80)
        lamp = g.vector("Tint", (1.0, 0.72, 0.40, 1), -1100, 300)
        lit = g.scalar("Lit", 0.0, -1100, 460, hi=20.0)
        day = g.scalar("DayFill", 0.10, -1100, 560)
        glow = g.custom("Glow", "return Room * (Lamp * Lit + Day);", F3,
                        {"Room": (room, ""), "Lamp": (lamp, ""), "Lit": (lit, ""), "Day": (day, "")}, -700, 150)
        g.to(glow, "", MP.MP_EMISSIVE_COLOR)
        dark = g.node(unreal.MaterialExpressionConstant3Vector, -500, -100, constant=unreal.LinearColor(0.012, 0.014, 0.015, 1))
        g.to(dark, "", MP.MP_BASE_COLOR)
        g.to(g.scalar("Roughness", 0.07, -500, 380), "", MP.MP_ROUGHNESS)
        g.to(g.scalar("Specular", 0.55, -500, 480), "", MP.MP_SPECULAR)
    return _simple_master("M_PW_Glass", graph)


def build_simple_instances(rows):
    masters = {"plain": build_plain_master(), "emissive": build_emissive_master(), "glass": build_glass_master()}
    for row in rows:
        master = masters.get(row.get("kind", "surface"))
        if master is None:
            continue
        lit_glass = row["id"] == "glass_lit"
        mi = fresh(f"MI_{row['id']}", f"{ROOT}/Surfaces", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, masters["glass"] if lit_glass else master)
        if row["kind"] != "glass":
            MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*[srgb_to_linear(c) for c in row["tint"]], 1.0))
        if lit_glass:
            MEL.set_material_instance_scalar_parameter_value(mi, "Lit", 5.0)
        elif row["kind"] == "emissive":
            MEL.set_material_instance_scalar_parameter_value(mi, "Strength", float(row.get("strength", 4)))
        elif row["kind"] == "plain":
            MEL.set_material_instance_scalar_parameter_value(mi, "Roughness", row["roughness"])
            MEL.set_material_instance_scalar_parameter_value(mi, "Metallic", row["metallic"])
        MEL.update_material_instance(mi)
        EAL.save_loaded_asset(mi)


# ------------------------------------------------------------------ scanned props
# A prop's texture set is unwrapped for that prop, so it is read straight through UV0 with no tiling, no world projection and
# no streaks or splash. It still gets wet with everything else. BC alpha is opacity here, not a tint mask.
PROP_COLOUR = """
float3 C = BC.rgb * Tint;
float Porous = saturate(Rough * 1.25 - 0.2) * (1.0 - Metal);
return C * lerp(1.0, lerp(0.95, 0.62, Porous), Wet);
"""

PROP_ROUGH = "float R = saturate(Rough + Bias); return lerp(R, max(R * 0.55, 0.08), Wet);"

# Leaves lose a little brightness to the light they pass on; the glow keeps the leaf's own colour, shifted towards yellow.
LEAF_GLOW = "return saturate(BC.rgb * float3(1.25, 1.35, 0.55) * Amount);"

PROP_VARIANTS = {"M_PW_Prop": (False, False), "M_PW_PropMasked": (True, False), "M_PW_Foliage": (True, True)}


def build_prop_master(default_set, masked=False, foliage=False):
    """The opaque prop master, or its masked two-sided version, or the masked two-sided foliage version. foliage needs
    masked. default_set is {'BC','N','ORMH'} textures; every instance replaces them."""
    if foliage and not masked:
        raise ValueError("the foliage master is a masked master")
    mpc = build_weather_collection()
    ST = unreal.MaterialSamplerType

    def graph(g):
        bc = g.texture("BaseColour", default_set["BC"], ST.SAMPLERTYPE_COLOR, -1500, -300)
        no = g.texture("Normal", default_set["N"], ST.SAMPLERTYPE_NORMAL, -1500, 0)
        orm = g.texture("ORMH", default_set["ORMH"], ST.SAMPLERTYPE_LINEAR_COLOR, -1500, 300)
        level = g.node(unreal.MaterialExpressionCollectionParameter, -1500, 640, collection=mpc)
        level.set_editor_property("parameter_name", "Wetness")
        wet = g.node(unreal.MaterialExpressionMultiply, -1150, 640)
        g.wire(level, "", wet, "A")
        g.wire(g.scalar("WetResponse", 1.0, -1500, 760, "Weather"), "", wet, "B")
        colour = g.custom("PropColour", PROP_COLOUR, F3, {
            "BC": (bc, "RGBA"), "Tint": (g.vector("Tint", (1.0, 1.0, 1.0, 1.0), -1500, -520), ""), "Rough": (orm, "G"),
            "Metal": (orm, "B"), "Wet": (wet, "")}, -700, -300)
        rough = g.custom("PropRoughness", PROP_ROUGH, F1, {
            "Rough": (orm, "G"), "Wet": (wet, ""),
            "Bias": (g.scalar("RoughnessBias", 0.0, -1500, 540, lo=-0.5, hi=0.5), "")}, -700, 300)
        g.to(colour, "", MP.MP_BASE_COLOR)
        g.to(no, "RGB", MP.MP_NORMAL)
        g.to(rough, "", MP.MP_ROUGHNESS)
        g.to(orm, "B", MP.MP_METALLIC)
        g.to(orm, "R", MP.MP_AMBIENT_OCCLUSION)
        if masked:
            g.to(bc, "A", MP.MP_OPACITY_MASK)
        if foliage:
            glow = g.custom("LeafGlow", LEAF_GLOW, F3, {
                "BC": (bc, "RGBA"), "Amount": (g.scalar("Translucency", 0.55, -1500, 880), "")}, -700, 560)
            g.to(glow, "", MP.MP_SUBSURFACE_COLOR)

    props = {}
    if masked:
        props.update(blend_mode=unreal.BlendMode.BLEND_MASKED, two_sided=True, opacity_mask_clip_value=0.4)
    if foliage:
        props.update(shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    name = [n for n, kind in PROP_VARIANTS.items() if kind == (masked, foliage)][0]
    return _simple_master(name, graph, **props)


def build_prop_instances(rows, textures):
    """One MI_<id> for each row of kind 'prop' (surfaces_scan.json). Row flags choose the master: foliage (leaves), masked
    (holes), neither (solid). Optional: tint [r,g,b] in sRGB multiplies the scan's colour; scalars as for other surfaces."""
    rows = [r for r in rows if r.get("kind") == "prop"]
    missing = [r["set"] for r in rows if set(textures.get(r["set"], {})) != {"BC", "N", "ORMH"}]
    if missing:
        raise RuntimeError(f"prop texture sets not imported: {missing}")
    masters, count = {}, 0
    for row in rows:
        foliage = bool(row.get("foliage"))
        key = (foliage or bool(row.get("masked")), foliage)
        maps = textures[row["set"]]
        if key not in masters:
            masters[key] = build_prop_master(maps, *key)
        mi = fresh(f"MI_{row['id']}", f"{ROOT}/Surfaces", unreal.MaterialInstanceConstant,
                   unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, masters[key])
        for param, suffix in (("BaseColour", "BC"), ("Normal", "N"), ("ORMH", "ORMH")):
            MEL.set_material_instance_texture_parameter_value(mi, param, maps[suffix])
        if "tint" in row:
            MEL.set_material_instance_vector_parameter_value(
                mi, "Tint", unreal.LinearColor(*[srgb_to_linear(c) for c in row["tint"]], 1.0))
        for name, value in row.get("scalars", {}).items():
            MEL.set_material_instance_scalar_parameter_value(mi, name, float(value))
        MEL.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
        count += 1
    log("prop instances", count, "masters", len(masters))
    return count
