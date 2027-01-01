"""Editor-side builder of the Perfect World materials. Runs inside Unreal's Python; the decisions come from pw_plan, the HLSL from
pw_shaders. Everything is made under /Game/PW:
  Textures/T_<set>_{BC,N,ORMH}   Materials/M_PW_* (masters)   Materials/MPC_PW_Weather   Surfaces/MI_<surface id>
MPC_PW_Weather (Wetness, RainStreaks, GroundZ, TimeOfDay) is one place for the game to drive the look.

A master maps its texture in one of two ways, chosen per instance by UseMeshUV:
  0  from world space along the wall's own direction, at any angle, so that any scaled box shows bricks at true size
  1  the mesh's own UV0, authored in metres
Finished assets are changed in place, never deleted, because meshes point at them.
"""
import os
import sys

import unreal

import pw_campus
import pw_plan as plan
import pw_shaders as sh

ROOT = plan.ROOT
MEL, EAL = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
MP, ST = unreal.MaterialProperty, unreal.MaterialSamplerType
RELIEF_CM = 4.0


def log(*parts):
    unreal.log("PWART " + " ".join(str(p) for p in parts))


def ensure(name, folder, cls, factory):
    """The asset, made if it is not there yet."""
    path = f"{folder}/{name}"
    asset = EAL.load_asset(path) if EAL.does_asset_exist(path) else TOOLS.create_asset(name, folder, cls, factory)
    if not isinstance(asset, cls):
        raise RuntimeError(f"could not create {path}")
    return asset


def save(asset):
    if not EAL.save_loaded_asset(asset, False):
        raise RuntimeError(f"could not save {asset.get_path_name()}")


# ------------------------------------------------------------------ textures
def import_texture(file, dest, normal_map=None):
    """BC and ORMH are BC7, normals BC5; mips stream; no virtual textures (see pw_plan). With normal_map, the roughness in green grows in the
    small mips by what the bumps lose there: a grained surface stays dull far away and does not turn into a glittering mirror."""
    stem = os.path.splitext(os.path.basename(file))[0]
    suffix = stem.rsplit("_", 1)[1]
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = file.replace("\\", "/"), dest, stem
    task.automated = task.replace_existing = True
    task.save = False
    task.factory = unreal.TextureFactory()  # with a factory given, the import does not go through Interchange
    TOOLS.import_asset_tasks([task])
    path = f"{dest}/{stem}"
    tex = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
    if not isinstance(tex, unreal.Texture2D):
        raise RuntimeError(f"import failed: {path}")
    normal = suffix == "N"
    settings = dict(compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP if normal else unreal.TextureCompressionSettings.TC_BC7,
                    srgb=suffix == "BC", virtual_texture_streaming=False, max_texture_size=plan.MAX_TEXTURE,
                    lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if normal else unreal.TextureGroup.TEXTUREGROUP_WORLD)
    if normal_map:
        tex.set_editor_property("composite_texture", EAL.load_asset(normal_map))  # alone: the engine checks for it when the next one changes
        settings.update(composite_texture_mode=unreal.CompositeTextureMode.CTM_NORMAL_ROUGHNESS_TO_GREEN, composite_power=1.0)
    tex.set_editor_properties(settings)
    save(tex)
    return tex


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

    def custom(self, title, inputs, x, y):
        """One node of pw_shaders.NODES. inputs is {pin: (expression, output name)} and must name every pin."""
        code, size, pins = sh.NODES[title]
        if list(inputs) != list(pins):
            raise RuntimeError(f"{title}: pins {list(inputs)} differ from {list(pins)}")
        kinds = unreal.CustomMaterialOutputType
        n = self.node(unreal.MaterialExpressionCustom, x, y, description=title, code=code,
                      output_type={1: kinds.CMOT_FLOAT1, 2: kinds.CMOT_FLOAT2, 3: kinds.CMOT_FLOAT3, 4: kinds.CMOT_FLOAT4}[size])
        rows = []
        for name in inputs:
            pin = unreal.CustomInput()
            pin.set_editor_property("input_name", name)
            rows.append(pin)
        n.set_editor_property("inputs", rows)
        for name, (src, out) in inputs.items():
            self.wire(src, out, n, name)
        return n

    def weather(self, mpc, name, x, y):
        n = self.node(unreal.MaterialExpressionCollectionParameter, x, y, collection=mpc)
        n.set_editor_property("parameter_name", name)
        return n

    def times(self, a, b, x, y):
        n = self.node(unreal.MaterialExpressionMultiply, x, y)
        self.wire(a, "", n, "A")
        self.wire(b, "", n, "B")
        return n

    def wire(self, src, out, dst, pin):
        if not MEL.connect_material_expressions(src, out, dst, pin):
            raise RuntimeError(f"cannot connect {src.get_name()}.{out} -> {dst.get_name()}.{pin}")

    def to(self, src, out, prop):
        if not MEL.connect_material_property(src, out, prop):
            raise RuntimeError(f"cannot connect {src.get_name()}.{out} -> {prop}")


def build_weather_collection():
    path = f"{ROOT}/Materials/MPC_PW_Weather"
    if EAL.does_asset_exist(path):
        return EAL.load_asset(path)
    mpc = ensure("MPC_PW_Weather", f"{ROOT}/Materials", unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    rows = []
    for name, value in (("Wetness", 0.0), ("RainStreaks", 1.0), ("GroundZ", -200.0), ("TimeOfDay", 0.5)):
        row = unreal.CollectionScalarParameter()
        row.set_editor_property("parameter_name", name)
        row.set_editor_property("default_value", value)
        rows.append(row)
    mpc.set_editor_property("scalar_parameters", rows)
    save(mpc)
    return mpc


# What the game writes for its effects, one collection for every master (PerfectWorldCityEffects.cpp, PerfectWorldPlaceMood.cpp). The values here are those
# of a place where nothing drives them: everything on, a dry day.
EFFECTS = {"Relief": 1.0, "ReliefReach": 1200.0, "Coat": 1.0, "CoatReach": 6000.0, "Mirror": 0.0, "LampScale": 0.45,
           "Pbr": 1.0, "RoughDetail": 1.0, "Occlusion": 1.0, "Night": 0.0, "Rain": 0.0}
EFFECT_VECTORS = {"MirrorPlace": (0.0, 0.0, 0.0, 0.0), "DryA": (0.0, 0.0, 0.0, 0.0), "DryB": (0.0, 0.0, 0.0, 0.0), "DryC": (0.0, 0.0, 0.0, 0.0),
                  "DryD": (0.0, 0.0, 0.0, 0.0), "DryTurn": (1.0, 0.0, 0.0, 0.0)}


def build_effects_collection():
    """Finished rows are never made again: a material finds its value by the row's own number."""
    mpc = ensure("MPC_PW_CityFx", f"{ROOT}/Fx", unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    changed = False
    for prop, cls, table in (("scalar_parameters", unreal.CollectionScalarParameter, EFFECTS), ("vector_parameters", unreal.CollectionVectorParameter, EFFECT_VECTORS)):
        rows = list(mpc.get_editor_property(prop))
        known = {str(r.get_editor_property("parameter_name")) for r in rows}
        for name, value in table.items():
            if name not in known:
                row = cls()
                row.set_editor_property("parameter_name", name)
                row.set_editor_property("default_value", unreal.LinearColor(*value) if isinstance(value, tuple) else value)
                rows.append(row)
                changed = True
        mpc.set_editor_property(prop, rows)
    if changed:
        save(mpc)
    return mpc


# ------------------------------------------------------------------ masters
def coat_pins(g, rust=None):
    coat = g.times(g.scalar("ClearCoat", 1.0, -1300, 640), g.weather(build_effects_collection(), "Coat", -1300, 760), -1000, 640)
    if rust is not None:  # lacquer goes with the paint
        coat = g.custom("RustedCoat", {"Coat": (coat, ""), "Rust": (rust, "")}, -600, 640)
    g.to(coat, "", MP.MP_CUSTOM_DATA0)
    g.to(g.scalar("ClearCoatRoughness", 0.12, -1000, 740), "", MP.MP_CUSTOM_DATA1)


def surface_graph(maps, noise, coat, worn, relief=False):
    def graph(g):
        mpc, fx = build_weather_collection(), build_effects_collection()
        pbr = g.weather(fx, "Pbr", -2600, -500)
        cam, clock = g.node(unreal.MaterialExpressionCameraPositionWS, -2600, 640), g.node(unreal.MaterialExpressionTime, -2600, 740)

        def shared4(name, x, y):
            """A vector of the collection with its fourth part; the plain pin gives three."""
            whole, join = g.weather(fx, name, x, y), g.node(unreal.MaterialExpressionAppendVector, x + 260, y)
            for pin, keep in (("A", "rgb"), ("B", "a")):
                part = g.node(unreal.MaterialExpressionComponentMask, x + 130, y + (0 if pin == "A" else 60), **{c: c in keep for c in "rgba"})
                g.wire(whole, "", part, "")
                g.wire(part, "", join, pin)
            return join
        pos = g.node(unreal.MaterialExpressionWorldPosition, -2600, 0)
        nrm = g.node(unreal.MaterialExpressionVertexNormalWS, -2600, 160)
        uv0 = g.node(unreal.MaterialExpressionTextureCoordinate, -2600, 300)
        use = g.scalar("UseMeshUV", 0.0, -2600, 420)
        tile = g.scalar("TileMetres", 3.0, -2600, 520, lo=0.1, hi=8.0)
        pivot = g.node(unreal.MaterialExpressionTransformPosition, -3000, 620, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE,
                       transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
        g.wire(g.node(unreal.MaterialExpressionConstant3Vector, -3200, 620, constant=unreal.LinearColor(0, 0, 0, 0)), "", pivot, "")
        shift = g.custom("ObjectShift", {"Pivot": (pivot, ""), "Vary": (g.scalar("Vary", 0.0, -3000, 760), "")}, -2800, 620)
        uv0 = g.custom("ShiftUV", {"UV": (uv0, ""), "Shift": (shift, "")}, -2450, 300)
        uv = g.custom("Project", {"P": (pos, ""), "N": (nrm, ""), "MeshUV": (uv0, ""), "UseMesh": (use, ""), "Tile": (tile, "")}, -2200, 100)
        bc = g.texture("BaseColour", maps["BC"], ST.SAMPLERTYPE_COLOR, -1800, -300)
        no = g.texture("Normal", maps["N"], ST.SAMPLERTYPE_NORMAL, -1800, 0)
        orm = g.texture("ORMH", maps["ORMH"], ST.SAMPLERTYPE_LINEAR_COLOR, -1800, 300)
        blur = g.custom("Bias", {"On": (pbr, "")}, -2200, -500)          # without PBR every map shows only its own mean
        for t in (bc, no, orm):
            g.wire(uv, "", t, "UVs")
            t.set_editor_property("mip_value_mode", unreal.TextureMipValueMode.TMVM_MIP_BIAS)
            g.wire(blur, "", t, "MipBias")

        def noise_at(title, x, y):  # one shared noise texture at three scales; no extra textures per surface
            where = g.custom(title, {"P": (pos, ""), "N": (nrm, "")}, x - 340, y)
            sample = g.node(unreal.MaterialExpressionTextureSample, x, y, texture=noise, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
            g.wire(where, "", sample, "UVs")
            return sample

        n0, n1, n2 = noise_at("Noise11", -1800, 700), noise_at("Noise4", -1800, 960), noise_at("NoiseStreak", -1800, 1220)
        rain = g.times(g.weather(mpc, "Wetness", -1500, 1400), g.scalar("WetResponse", 1.0, -1500, 1600, "Weather"), -1250, 1450)
        wet = g.custom("Soak", {"P": (pos, ""), "Wet": (rain, ""), **{n: (shared4(n, -1900, 3000 + 160 * i), "") for i, n in enumerate(("DryA", "DryB", "DryC", "DryD", "DryTurn"))}}, -1100, 1450)
        streaks = g.times(g.weather(mpc, "RainStreaks", -1500, 1500), g.times(pbr, g.scalar("Streaks", 0.35, -1500, 1700, "Weather"), -1350, 1700), -1250, 1580)
        macro = g.times(pbr, g.scalar("MacroVariation", 0.10, -1500, 1900, "Weather"), -1250, 1900)
        pool = g.custom("Puddle", {"P": (pos, ""), "N": (nrm, ""), "Cam": (cam, ""), "T": (clock, ""), "Noise0": (n0, "A"), "Noise1": (n1, "A"), "High": (orm, "A"),
                                   "Wet": (wet, ""), "Rain": (g.weather(fx, "Rain", -1500, 2000), "")}, -900, 1450)
        weather = g.custom("Weather", {
            "P": (pos, ""), "N": (nrm, ""), "Noise0": (n0, "A"), "Noise1": (n1, "A"), "StreakTex": (n2, "A"), "Streaks": (streaks, ""),
            "Splashes": (g.times(pbr, g.scalar("GroundSplash", 0.5, -1500, 1800, "Weather"), -1250, 1800), ""),
            "MacroAmount": (macro, ""),
            "GroundZ": (g.weather(mpc, "GroundZ", -1500, 1300), "")}, -1000, 900)
        if worn:
            place = g.node(unreal.MaterialExpressionLocalPosition, -2600, 2000)
            height = g.node(unreal.MaterialExpressionComponentMask, -2350, 2000, r=False, g=False, b=True, a=False)
            g.wire(place, "", height, "")
            spots = []
            for step, metres in enumerate((1.9, 0.37)):
                where = g.times(uv0, g.node(unreal.MaterialExpressionConstant, -2400, 2150 + 200 * step, r=1.0 / metres), -2200, 2120 + 200 * step)
                sample = g.node(unreal.MaterialExpressionTextureSample, -1900, 2100 + 200 * step, texture=noise, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
                g.wire(where, "", sample, "UVs")
                spots.append(sample)
            rust = g.custom("LowWear", {
                "Height": (height, ""), "NoiseA": (spots[0], "A"), "NoiseB": (spots[1], "A"), "Amount": (g.scalar("LowWear", 0.6, -1900, 2500, "Weather"), ""),
                "Base": (g.scalar("LowWearBase", 0.0, -1900, 2600, "Weather", hi=200.0), ""),
                "Span": (g.scalar("LowWearSpan", 25.0, -1900, 2700, "Weather", hi=200.0), "")}, -1400, 2100)
        else:
            rust = g.custom("NoWear", {"Zero": (g.node(unreal.MaterialExpressionConstant, -1600, 2100, r=0.0), "")}, -1400, 2100)
        # An instance can carry its own colour in custom data 0..2 (all zero means "use the material's tint").
        inst = g.node(unreal.MaterialExpressionPerInstanceCustomData3Vector, -1400, -700, data_index=0,
                      const_default_value=unreal.LinearColor(0, 0, 0, 0))
        pick = g.custom("InstanceTint", {"I": (inst, ""), "T": (g.vector("Tint", (1.0, 1.0, 1.0, 1.0), -1400, -520), ""), "Shift": (shift, "")}, -1100, -620)
        colour = g.custom("Colour", {
            "BC": (bc, "RGBA"), "Tint": (pick, ""), "TintNorm": (g.vector("TintNorm", (1.0, 1.0, 1.0, 1.0), -1400, -420), ""),
            "Own": (g.vector("Own", (0.0, 0.0, 0.0, 1.0), -1400, -240), ""), "TintAmount": (g.scalar("TintAmount", 0.0, -1400, -340), ""),
            "Whole": (g.scalar("TintWhole", 0.0, -1400, -140), ""),
            "W": (weather, ""), "Wet": (wet, ""), "Rough": (orm, "G"), "Rust": (rust, "")}, -600, -300)
        rough = g.custom("Roughness", {
            "ORMH": (orm, "RGBA"), "W": (weather, ""), "Wet": (wet, ""),
            "Bias": (g.scalar("RoughnessBias", 0.0, -1000, 420, lo=-0.5, hi=0.5), ""), "Rust": (rust, ""),
            "Pool": (pool, ""), "Detail": (g.weather(fx, "RoughDetail", -1000, 520), ""), "MacroAmount": (macro, "")}, -600, 300)
        bend = g.custom("Bend", {"S": (no, "RGB"), "Strength": (g.scalar("NormalStrength", 1.0, -1700, 220, hi=3.0), ""), "Wet": (wet, ""), "Pool": (pool, "")}, -1300, 60)
        turned = g.node(unreal.MaterialExpressionTransform, -950, 120,
                        transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,
                        transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        g.wire(bend, "", turned, "")
        world_n = g.custom("WorldNormal", {"S": (bend, ""), "N": (nrm, ""), "MeshN": (turned, ""), "UseMesh": (use, "")}, -600, 0)
        g.to(colour, "", MP.MP_BASE_COLOR)
        g.to(world_n, "", MP.MP_NORMAL)
        g.to(rough, "", MP.MP_ROUGHNESS)
        g.to(orm, "B", MP.MP_METALLIC)
        g.to(g.custom("Hide", {"Occlusion": (orm, "R"), "On": (g.weather(fx, "Occlusion", -900, 560), "")}, -600, 480), "", MP.MP_AMBIENT_OCCLUSION)
        if relief:
            g.to(g.custom("Deep", {"High": (orm, "A"), "Gain": (g.scalar("ReliefGain", 1.3, -900, 660, "Fx", hi=3.0), ""),
                                   "Amount": (g.scalar("ReliefAmount", 1.0, -900, 760, "Fx"), ""), "On": (g.weather(fx, "Relief", -900, 860), "")}, -600, 660), "", MP.MP_DISPLACEMENT)
        if coat:
            coat_pins(g, rust if worn else None)
    return graph


def plain_graph(coat):
    def graph(g):
        g.to(g.vector("Tint", (0.5, 0.5, 0.5, 1), -500, 0), "", MP.MP_BASE_COLOR)
        g.to(g.scalar("Roughness", 0.5, -500, 200), "", MP.MP_ROUGHNESS)
        g.to(g.scalar("Metallic", 0.0, -500, 300), "", MP.MP_METALLIC)
        if coat:
            coat_pins(g)
    return graph


def emissive_graph(g):
    tint, only, night = g.vector("Tint", (1, 0.8, 0.55, 1), -900, 0), g.scalar("NightOnly", 0.0, -900, 300), g.weather(build_effects_collection(), "Night", -900, 400)
    g.to(g.custom("Burn", {"Tint": (tint, ""), "Strength": (g.scalar("Strength", 4.0, -900, 200, hi=50.0), ""), "NightOnly": (only, ""), "Night": (night, "")}, -400, 50),
         "", MP.MP_EMISSIVE_COLOR)
    g.to(g.custom("Unlit", {"Tint": (tint, ""), "DayTint": (g.vector("DayTint", (0.7, 0.68, 0.62, 1), -900, -150), ""), "NightOnly": (only, ""), "Night": (night, "")}, -400, -150),
         "", MP.MP_BASE_COLOR)
    g.to(g.scalar("Roughness", 0.35, -500, 320), "", MP.MP_ROUGHNESS)


def glass_graph(g):
    """Window glass is opaque: the sky in front, an imagined room behind. Lit is the lamplight inside, DayFill the share of the light outside
    that the room gives back, Pane the colour of the glass. Both faces of a pane reflect, which makes 8 %: Specular 1."""
    pos, nrm, cam = (g.node(unreal.MaterialExpressionWorldPosition, -1500, 0), g.node(unreal.MaterialExpressionVertexNormalWS, -1500, 150),
                     g.node(unreal.MaterialExpressionCameraPositionWS, -1500, 300))
    room = g.custom("Room", {"P": (pos, ""), "N": (nrm, ""), "Cam": (cam, "")}, -1100, 80)
    pane, night = g.vector("Pane", (1, 1, 1, 1), -1100, 200), g.weather(build_effects_collection(), "Night", -1100, 760)
    glow = g.custom("Glow", {"Room": (room, ""), "Pane": (pane, ""), "Lamp": (g.vector("Tint", (1.0, 0.72, 0.40, 1), -1100, 300), ""),
                             "Lit": (g.scalar("Lit", 0.0, -1100, 460, hi=20.0), ""), "NightLit": (g.scalar("NightLit", 0.0, -1100, 860, hi=40.0), ""), "Night": (night, "")}, -700, 150)
    day = g.custom("DayRoom", {"Room": (room, ""), "Pane": (pane, ""), "Day": (g.scalar("DayFill", 0.16, -1100, 560), "")}, -700, -100)
    wavy = g.custom("OldPane", {"P": (pos, ""), "N": (nrm, ""), "Amount": (g.scalar("Wave", 0.006, -1100, 660, hi=0.05), "")}, -700, 620)
    g.to(glow, "", MP.MP_EMISSIVE_COLOR)
    g.to(day, "", MP.MP_BASE_COLOR)
    g.to(wavy, "", MP.MP_NORMAL)
    g.to(g.scalar("Roughness", 0.05, -500, 380), "", MP.MP_ROUGHNESS)
    g.to(g.scalar("Specular", 1.0, -500, 480), "", MP.MP_SPECULAR)


def clear_glass_graph(noise):
    """Glass one looks through: vehicle windows, jars, shelter panes. Reflection and tint come from thin-translucent shading, and Opacity is
    only the dust on it. Nanite cannot draw it, so pw_plan switches Nanite off for the meshes that carry it."""
    def graph(g):
        uv0 = g.node(unreal.MaterialExpressionTextureCoordinate, -1500, 300, u_tiling=0.4, v_tiling=0.4)
        sample = g.node(unreal.MaterialExpressionTextureSample, -1200, 300, texture=noise, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
        g.wire(uv0, "", sample, "UVs")
        dust = g.custom("Dust", {"NoiseA": (sample, "A"), "Amount": (g.scalar("Dust", 0.025, -1200, 560), "")}, -700, 300)
        g.to(dust, "", MP.MP_OPACITY)
        g.to(g.node(unreal.MaterialExpressionConstant3Vector, -500, -100, constant=unreal.LinearColor(0.34, 0.33, 0.30, 1)), "", MP.MP_BASE_COLOR)
        g.to(g.scalar("Roughness", 0.03, -500, 480), "", MP.MP_ROUGHNESS)
        g.to(g.scalar("Specular", 1.0, -500, 580), "", MP.MP_SPECULAR)
        out = g.node(unreal.MaterialExpressionThinTranslucentMaterialOutput, -300, 700)
        g.wire(g.vector("Tint", (0.78, 0.84, 0.81, 1), -700, 700), "", out, "TransmittanceColor")
    return graph


def prop_graph(maps, masked, foliage):
    def graph(g):
        mpc = build_weather_collection()
        bc = g.texture("BaseColour", maps["BC"], ST.SAMPLERTYPE_COLOR, -1500, -300)
        no = g.texture("Normal", maps["N"], ST.SAMPLERTYPE_NORMAL, -1500, 0)
        orm = g.texture("ORMH", maps["ORMH"], ST.SAMPLERTYPE_LINEAR_COLOR, -1500, 300)
        wet = g.times(g.weather(mpc, "Wetness", -1500, 640), g.scalar("WetResponse", 1.0, -1500, 760, "Weather"), -1150, 640)
        colour = g.custom("PropColour", {
            "BC": (bc, "RGBA"), "Tint": (g.vector("Tint", (1.0, 1.0, 1.0, 1.0), -1500, -520), ""), "Rough": (orm, "G"),
            "Metal": (orm, "B"), "Wet": (wet, "")}, -700, -300)
        rough = g.custom("PropRoughness", {
            "Rough": (orm, "G"), "Bias": (g.scalar("RoughnessBias", 0.0, -1500, 540, lo=-0.5, hi=0.5), ""), "Wet": (wet, "")}, -700, 300)
        g.to(colour, "", MP.MP_BASE_COLOR)
        g.to(no, "RGB", MP.MP_NORMAL)
        g.to(rough, "", MP.MP_ROUGHNESS)
        g.to(orm, "B", MP.MP_METALLIC)
        g.to(orm, "R", MP.MP_AMBIENT_OCCLUSION)
        if masked:
            g.to(bc, "A", MP.MP_OPACITY_MASK)
        if foliage:
            glow = g.custom("LeafGlow", {"BC": (bc, "RGBA"), "Amount": (g.scalar("Translucency", 0.55, -1500, 880), "")}, -700, 560)
            g.to(glow, "", MP.MP_SUBSURFACE_COLOR)
    return graph


def leaf_graph(g):
    uv, nrm = g.node(unreal.MaterialExpressionTextureCoordinate, -1500, 0), g.node(unreal.MaterialExpressionVertexNormalWS, -1500, 500)
    pos = g.node(unreal.MaterialExpressionWorldPosition, -1500, 150, world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    tone = g.custom("LeafTone", {"UV": (uv, ""), "P": (pos, ""), "Old": (g.vector("Tint", (.05, .09, .02, 1), -1500, -300), ""),
                                 "Young": (g.vector("Young", (.12, .17, .04, 1), -1500, -200), "")}, -900, -100)
    g.to(tone, "", MP.MP_BASE_COLOR)
    g.to(g.custom("LeafLight", {"C": (tone, ""), "Amount": (g.scalar("Translucency", .5, -1200, 250), "")}, -600, 200), "", MP.MP_SUBSURFACE_COLOR)
    g.to(g.custom("WetLeaf", {"R": (g.scalar("Roughness", .55, -900, 350), ""), "Wet": (g.weather(build_weather_collection(), "Wetness", -900, 430), "")}, -500, 350), "", MP.MP_ROUGHNESS)
    g.to(g.node(unreal.MaterialExpressionConstant, -500, 430, r=.35), "", MP.MP_SPECULAR)
    g.to(g.custom("Wind", {"P": (pos, ""), "N": (nrm, ""), "T": (g.node(unreal.MaterialExpressionTime, -1500, 650), ""),
                           "Sway": (g.scalar("Sway", 2.0, -1500, 750, "Wind", hi=20.0), "")}, -700, 560), "", MP.MP_WORLD_POSITION_OFFSET)


def build_master(name, maps, noise):
    """Builds one master in place and compiles it. maps are default textures, which every instance replaces. Raises on a shader error."""
    if name.startswith("M_PW_Campus"):
        m = ensure(name, f"{ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew())
        MEL.delete_all_material_expressions(m)
        m.set_editor_property("used_with_instanced_static_meshes", True)
        pw_campus.build(name, m, Graph(m), sys.modules[__name__])
        errors = list(MEL.recompile_material(m) or [])
        if errors:
            raise RuntimeError(f"{name} does not compile: {errors[:4]}")
        save(m)
        log("master", name)
        return m
    models = unreal.MaterialShadingModel
    clear = name == "M_PW_GlassClear"
    coat, masked, foliage = name.endswith("Coat"), name in ("M_PW_PropMasked", "M_PW_Foliage"), name in ("M_PW_Foliage", "M_PW_Leaf")
    if name.startswith("M_PW_Surface"):
        graph = surface_graph(maps, noise, coat, "Worn" in name, name.endswith("Disp"))
    elif name.startswith("M_PW_Plain"):
        graph = plain_graph(coat)
    elif clear:
        graph = clear_glass_graph(noise)
    else:
        graph = {"M_PW_Emissive": emissive_graph, "M_PW_Glass": glass_graph, "M_PW_Leaf": leaf_graph}.get(name) or prop_graph(maps, masked, foliage)
    m = ensure(name, f"{ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    m.set_editor_properties(dict(
        used_with_instanced_static_meshes=True, used_with_nanite=not clear, tangent_space_normal=not name.startswith("M_PW_Surface") and name != "M_PW_Glass",
        normal_curvature_to_roughness=not clear,  # small round edges glitter when they are thinner than a pixel; they become duller instead
        shading_model=models.MSM_CLEAR_COAT if coat else models.MSM_TWO_SIDED_FOLIAGE if foliage else models.MSM_THIN_TRANSLUCENT if clear else models.MSM_DEFAULT_LIT,
        blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT if clear else unreal.BlendMode.BLEND_MASKED if masked else unreal.BlendMode.BLEND_OPAQUE, two_sided=masked or foliage, opacity_mask_clip_value=0.4 if masked else 0.3333))
    if clear:  # lit like a solid surface, so that sun, lamps and Lumen show in it
        m.set_editor_properties(dict(translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING, screen_space_reflections=True))
    if name.endswith("Disp"):                                    # 4 cm from the lowest point of the map to the face; gone where that is under 1.5 pixels, about 25 m away
        size, fade = unreal.DisplacementScaling(), unreal.DisplacementFadeRange()
        size.set_editor_properties(dict(magnitude=RELIEF_CM, center=1.0))
        fade.set_editor_properties(dict(start_size_pixels=4.0, end_size_pixels=1.5))
        m.set_editor_properties(dict(enable_tessellation=True, displacement_scaling=size, enable_displacement_fade=True, displacement_fade_range=fade))
    graph(Graph(m))
    errors = list(MEL.recompile_material(m) or [])
    if errors:
        raise RuntimeError(f"{name} does not compile: {errors[:4]}")
    save(m)
    log("master", name)
    return m


def build_instance(ident, wanted, master, maps):
    """MI_<id> exactly as pw_plan.surface_plan describes it; what an earlier run set is cleared first."""
    mi = ensure(f"MI_{ident}", f"{ROOT}/Surfaces", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.clear_all_material_instance_parameters(mi)
    MEL.set_material_instance_parent(mi, master)
    for param, suffix in (("BaseColour", "BC"), ("Normal", "N"), ("ORMH", "ORMH")) if wanted["set"] else ():
        MEL.set_material_instance_texture_parameter_value(mi, param, maps[suffix])
    for name, value in wanted["scalars"].items():
        MEL.set_material_instance_scalar_parameter_value(mi, name, value)
    for name, value in wanted["vectors"].items():
        MEL.set_material_instance_vector_parameter_value(mi, name, unreal.LinearColor(*value, 1.0))
    known = {str(n) for n in MEL.get_scalar_parameter_names(master)}
    lost = sorted(set(wanted["scalars"]) - known)
    if lost:
        raise RuntimeError(f"MI_{ident}: the master has no parameter {lost}")
    MEL.update_material_instance(mi)
    save(mi)
