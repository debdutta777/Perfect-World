"""Builds the level of the first finished place, the old secretariat (Mahakaran) with its road, garden and Lal Dighi, and photographs it.

Runs in the full editor (Scripts: D:\\PWWork\\mahakaran\\ue.ps1 -What level). The level is /Game/_Staging/Mahakaran/L_Mahakaran. Its origin is
the secretariat's pivot, game position (-203594, 412718) of tile t26_23; X east, Y south, as in the city, so one offset moves it there.
The light, the weather and the effects belong to one actor, PWPlaceMood: day, golden evening and rainy night are three states of this one level, so every
lamp, lit room and wet stone is in it already and only burns when the mood says so. The skies need PW_HDRI once (Tools/Art/textures/pack_sky_dome.py).
Environment: PW_ART; PW_SHOTS folder for the pictures; PW_REPORT; PW_CAMERAS comma list (default all); PW_LEVEL build | keep; PW_SETTLE seconds.
Every piece used more than once is one instanced component. Needs the meshes and surfaces of bake_kit.py, families mahakaran and renewtrees.
"""
import json
import math
import os
import sys
import time
import traceback

import unreal

ART = os.environ["PW_ART"]
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ART, "unreal"))
import pw_materials as pm  # noqa: E402
import pw_plan as plan  # noqa: E402
import renew_effects as fx  # noqa: E402

SHOTS = os.environ.get("PW_SHOTS", "D:/PWWork/results/mahakaran").replace("\\", "/")
STAGING = "/Game/_Staging/Mahakaran"
LEVEL = f"{STAGING}/L_Mahakaran"
SIZE = int(os.environ.get("PW_SIZE", "2"))                         # editor pictures have one sample a pixel: taken twice as large, shrunk later
SETTLE, LONGEST = float(os.environ.get("PW_SETTLE", "10")), 1500.0
EAL, MP = unreal.EditorAssetLibrary, unreal.MaterialProperty
PROBLEMS = []
PARTS = ("secretariat", "tank", "site", "around", "posthouse")
HALL_GAIN = float(os.environ.get("PW_HALL_GAIN", "2.0"))
INSIDE_EV = tuple(float(x) for x in os.environ.get("PW_INSIDE_EV", "8.0,10.5,0.3").split(","))
LAMP_GAIN, GRAZE_GAIN = (float(x) for x in os.environ.get("PW_LAMP_GAIN", "1.0,0.6").split(","))
PHOTO = os.environ.get("PW_PHOTO", "") == "1"                       # twice the rays for a still picture; the level that is played has the usual number
TUNE = [x for x in os.environ.get("PW_TUNE", "").split("|") if x]
SUN = dict(pitch=-41.0, yaw=-36.0)                                    # the day's; the moods turn it
# What burns after dark: surface -> (candela a square metre, its colour by day)
GLOW = {"landmark_lamp_globe": (260.0, (0.72, 0.70, 0.64)), "landmark_room_lit": (15.0, (0.025, 0.020, 0.016)), "landmark_room_dim": (5.0, (0.025, 0.020, 0.016))}
SKIES = ("day", "golden", "night")
# Rooms and gateways the rain does not reach, metres in the front's own frame (along, out): middle and half size
DRY = ((4.3, -7.2, 14.4, 6.3), (-13.5, -5.8, 3.6, 2.9), (15.6, -55.0, 3.2, 16.0))


def at(along, out, z):
    """A point before the front: metres along it (east is +) and out from it, as a game position in cm."""
    x, y = .9334 * along - .3588 * out, -.3588 * along - .9334 * out
    return (x * 100, -y * 100, z * 100)


CAMERAS = {  # name: (place, point looked at, horizontal field of view[, roll]). m*: the solved places of real photos, Docs/Kolkata/MAHAKARAN_STUDY.md
    "m1_corner_crossing": (at(128.16, 27.87, 1.60), at(113.987, 14.890, 7.136), 77.69, 1.27),
    "m2_centre_portico": (at(-42.15, 24.97, 1.59), at(-25.583, 15.005, 6.700), 60.30, 0.51),
    "m3_centre_below": (at(-29.12, 20.10, 1.60), at(-15.139, 7.441, 8.253), 79.23, 4.35),
    "m4_wing_balcony_height": (at(-81.08, -3.65, 12.98), at(-61.619, -8.124, 14.093), 97.05, -0.08),
    "m5_garden": (at(59.54, 74.85, 3.00), at(67.546, 56.529, 3.388), 57.48, 0.34),
    "m6_along_road": (at(137.83, 25.83, 1.61), at(119.021, 19.668, 4.475), 45.00, 0.19),
    "m7_west_corner": (at(-132.31, 28.87, 1.61), at(-122.863, 13.610, 10.434), 82.2, 0.55),
    "b1_rear_entrance": (at(26.0, -80.6, 1.7), at(12.0, -70.5, 5.2), 84),
    "b2_rear_corner": (at(88, -86.6, 1.8), at(50, -77, 7.5), 78),
    "b2_rear_street": (at(-60, -69.5, 1.8), at(14, -73.5, 7.5), 74),
    "b2_rear_passage": (at(15.0, -69.0, 1.65), at(16.0, -40, 3.2), 84),
    "b2_west_side": (at(-153, -14, 1.7), at(-121, -17, 12.5), 96),
    "b3_court": (at(16, -48, 1.7), at(30, -10, 10.0), 80),
    "b3_court_north": (at(20, -20, 1.7), at(10, -58, 8.0), 84),
    "b4_from_above": (at(150, -150, 75), at(5, -25, 5.0), 60),
    "b5_side": (at(121.99, 9.00, 1.7), at(111.49, -16.00, 9.5), 80),
    "1_across_the_water": (at(9, 150, 2.2), at(2, 0, 10.5), 74),
    "2_across_the_water_centre": (at(9, 150, 2.2), at(1, 0, 9.0), 46),
    "3_footpath": (at(58, 9.5, 1.7), at(-6, 1, 9.0), 78),
    "4_wall_2m": (at(33.2, .4, 1.7), at(30.3, -1.6, 2.9), 72),
    "5_front_walk": (at(-3, 44, 1.75), at(0, 0, 10.5), 74),
    "6_along_the_road": (at(62, 16.5, 1.7), at(-30, 5.5, 6.2), 70),
    "7_across_the_water_left": (at(-46, 140, 2.0), at(10, 0, 9.0), 62),
}
ROOM = lambda x, y, z: at(x - 111.0, -y, z)                       # a point inside, in the front frame of the model
CAMERAS.update({
    "i1_hall": (ROOM(111, 1.7, 1.75), ROOM(111, 8, 2.0), 88),
    "i2_hall_side": (ROOM(118.9, 7.4, 1.75), ROOM(103, 3.2, 1.9), 88),
    "i3_passage": (ROOM(103.2, 10.9, 1.75), ROOM(128, 10.7, 1.9), 86),
    "i4_reading": (ROOM(100.5, 3.6, 1.75), ROOM(94, 8.5, 1.4), 88),
    "i5_enquiry": (ROOM(121.5, 3.5, 1.75), ROOM(127, 8.5, 1.4), 88),
})
PLAN = lambda x, y, z: (x * 100, -y * 100, z * 100)                 # metres round the pivot, X east, Y north
CAMERAS.update({
    "n1_church": (PLAN(113, -88, 1.65), PLAN(133, -42, 14.0), 84),
    "n2_post_office": (PLAN(-147, -116, 1.7), PLAN(-195, -72, 22.0), 88),
    "n3_red_hall_and_tower": (PLAN(-119, -2, 1.7), PLAN(-172, 44, 23.0), 88),
    "n4_tram_yard": (PLAN(104, -90, 1.7), PLAN(68, -130, 3.0), 76),
    "n5_railing": (at(13.5, 25.0, 1.6), at(26, 28.6, 1.0), 70),
    "n6_garden_trees": (at(-34, 34.5, 1.7), at(-80, 52, 5.0), 80),
    "n7_south_bank": (PLAN(-28, -92, 2.2), PLAN(-70, -235, 13.0), 74),
    "n8_road_to_church": (at(-52, 22, 1.7), at(110, 26, 7.0), 60),
    "n9_lawn": (at(-20, 47, 1.65), at(-31, 54, .2), 72),
    "n10_from_above_west": (PLAN(70, -20, 85), PLAN(-90, -80, 0), 80),
    "n11_from_above_east": (PLAN(-150, -120, 80), PLAN(90, -70, 5), 80),
    "n12_west_road": (PLAN(-161, -78, 1.7), PLAN(-128, 30, 7.0), 74),
    "n13_palms": (PLAN(20, -108, 1.8), PLAN(-40, -92, 5.0), 80),
    "n14_tree_near": (at(-88, 13.4, 1.7), at(-83, 10.9, 4.6), 80),
    "n15_bank_corner": (PLAN(96, -160, 1.7), PLAN(112, -225, 20.0), 84),
})
SHARP = {"3_footpath": (4200.0, 2.0), "6_along_the_road": (3600.0, 2.0), "4_wall_2m": (320.0, 2.8)}  # focus in cm and f-number; the rest is sharp


def log(*parts):
    unreal.log("PWART " + " ".join(str(p) for p in parts))


def problem(text):
    PROBLEMS.append(text)
    unreal.log_error("PWART " + text)


def vec(p):
    return unreal.Vector(float(p[0]), float(p[1]), float(p[2]))


def turn(pitch, yaw):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def collection_value(g, mpc, name, x, y):
    n = g.node(unreal.MaterialExpressionCollectionParameter, x, y, collection=mpc)
    n.set_editor_property("parameter_name", name)
    return n


def whole(g, src, x, y):
    """All four parts of a vector of a collection; its plain pin gives three."""
    join = g.node(unreal.MaterialExpressionAppendVector, x + 260, y)
    for pin, keep in (("A", "rgb"), ("B", "a")):
        part = g.node(unreal.MaterialExpressionComponentMask, x + 130, y + (0 if pin == "A" else 60), **{c: c in keep for c in "rgba"})
        g.wire(src, "", part, "")
        g.wire(part, "", join, pin)
    return join


def coded(g, title, code, size, inputs, x, y):
    """A Custom node of this file: inputs is {pin: (expression, output name)}."""
    kinds = unreal.CustomMaterialOutputType
    n = g.node(unreal.MaterialExpressionCustom, x, y, description=title, code=code, output_type={1: kinds.CMOT_FLOAT1, 3: kinds.CMOT_FLOAT3}[size])
    pins = []
    for name in inputs:
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", name)
        pins.append(pin)
    n.set_editor_property("inputs", pins)
    for name, (src, out) in inputs.items():
        g.wire(src, out, n, name)
    return n


def finished(m):
    errors = list(pm.MEL.recompile_material(m) or [])
    if errors:
        raise RuntimeError(f"{m.get_name()} does not compile: {errors[:3]}")
    pm.save(m)
    return m


def water_material():
    """Calm tank water: green-brown, clear reflections, ripples of a few millimetres that fade with distance instead of sparkling, rings where rain falls.
    Its reflection is the planar mirror of the mood actor where that is drawn, else Lumen's."""
    mpc, picture = pm.build_effects_collection(), fx.mirror_target()
    m = pm.ensure("M_Mahakaran_Water", STAGING, unreal.Material, unreal.MaterialFactoryNew())
    pm.MEL.delete_all_material_expressions(m)
    m.set_editor_properties(dict(tangent_space_normal=False, two_sided=False, used_with_nanite=True))
    g = pm.Graph(m)
    pos, cam, clock = g.node(unreal.MaterialExpressionWorldPosition, -1200, 0), g.node(unreal.MaterialExpressionCameraPositionWS, -1200, 200), g.node(unreal.MaterialExpressionTime, -1200, 400)
    waves = ((.9, .43, 5.1, 1.0), (-.55, .83, 3.3, 1.3), (.2, .98, 1.9, 1.9), (.97, -.24, 1.15, 2.4), (-.8, -.6, .71, 3.1), (.45, -.89, .43, 4.0))
    code = "float2 Q = P.xy * 0.01; float D = length(P - Cam) * 0.01;\nfloat2 G = float2(0, 0);\nQ += 0.35 * float2(sin(Q.y * 0.31), sin(Q.x * 0.27 + 1.7));\n"
    for x, y, long, speed in waves:
        k = 2 * math.pi / long
        code += f"G += float2({x}, {y}) * cos(dot(Q, float2({x}, {y})) * {k:.4f} - T * {speed}) * {0.0052 * long ** .15:.5f} * saturate({long * 60:.1f} / max(D, 1.0));\n"
    code += "G -= Rings.yz * 0.5;\nreturn normalize(float3(-G, 1.0));"
    one, up = g.node(unreal.MaterialExpressionConstant, -1500, 600, r=1.0), g.node(unreal.MaterialExpressionConstant3Vector, -1500, 700, constant=unreal.LinearColor(0, 0, 1, 0))
    zero = g.node(unreal.MaterialExpressionConstant, -1500, 800, r=0.0)
    rings = g.custom("Puddle", {"P": (pos, ""), "N": (up, ""), "Cam": (cam, ""), "T": (clock, ""), "Noise0": (zero, ""), "Noise1": (zero, ""), "High": (zero, ""), "Wet": (one, ""),
                                "Rain": (collection_value(g, mpc, "Rain", -1500, 900), "")}, -1000, 600)
    wave = coded(g, "Ripples", code, 3, {"P": (pos, ""), "Cam": (cam, ""), "T": (clock, ""), "Rings": (rings, "")}, -700, 100)
    g.to(wave, "", MP.MP_NORMAL)
    g.to(g.node(unreal.MaterialExpressionConstant3Vector, -500, -100, constant=unreal.LinearColor(0.030, 0.036, 0.018, 1)), "", MP.MP_BASE_COLOR)
    rough = g.scalar("Roughness", 0.0, -500, 380)
    g.to(rough, "", MP.MP_ROUGHNESS)
    mask = coded(g, "MirrorMask", fx.MIRROR_MASK, 1, {"P": (pos, ""), "On": (collection_value(g, mpc, "Mirror", -1500, 1400), ""),
                                                      "Place": (whole(g, collection_value(g, mpc, "MirrorPlace", -1500, 1250), -1400, 1250), "")}, -900, 1250)
    tex = g.node(unreal.MaterialExpressionTextureObject, -1200, 1600, texture=picture, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    none = g.node(unreal.MaterialExpressionConstant3Vector, -1200, 1750, constant=unreal.LinearColor(0, 0, 0, 0))
    g.to(coded(g, "Mirror", fx.MIRROR, 3, {"Before": (none, ""), "Picture": (tex, ""), "Uv": (g.node(unreal.MaterialExpressionScreenPosition, -1200, 1850), "ViewportUV"),
                                           "V": (g.node(unreal.MaterialExpressionCameraVectorWS, -1200, 1950), ""), "W": (wave, ""), "Rough": (rough, ""), "Mask": (mask, "")}, -600, 1500),
         "", MP.MP_EMISSIVE_COLOR)
    g.to(coded(g, "Keep", "return Before * (1.0 - Mask);", 1, {"Before": (g.scalar("Specular", 0.255, -900, 480), ""), "Mask": (mask, "")}, -500, 480), "", MP.MP_SPECULAR)
    return finished(m)


# The sky one looks at: the measured picture, turned so that its glow lies where the sun is, the sun itself, and clouds that drift. Clouds are noise on a
# flat ceiling, thick where the noise is high, bright on the side of the sun, dark below; Clouded 0 leaves a few, 1 closes the sky.
SKY = """
struct FSky
{
    static float Hash(float2 Q) { return frac(sin(dot(Q, float2(127.1, 311.7))) * 43758.5453); }
    static float Noise(float2 Q)
    {
        float2 C = floor(Q), F = frac(Q);
        F = F * F * (3.0 - 2.0 * F);
        return lerp(lerp(Hash(C), Hash(C + float2(1, 0)), F.x), lerp(Hash(C + float2(0, 1)), Hash(C + float2(1, 1)), F.x), F.y);
    }
    static float Cloud(float2 Q)
    {
        float Sum = 0.0, Size = 0.5;
        for (int I = 0; I < 6; ++I)
        {
            Sum += Noise(Q) * Size;
            Q = float2(Q.x * 1.62 - Q.y * 1.21, Q.x * 1.21 + Q.y * 1.62) + 3.7;
            Size *= 0.5;
        }
        return Sum;
    }
};
float3 D = normalize(P - Cam);
float C = cos(Turn), S = sin(Turn);
float3 Own = float3(D.x * C - D.y * S, D.x * S + D.y * C, D.z);
float3 Air = Picture.SampleLevel(PictureSampler, Own, 0).rgb * SkyTint;
float Toward = saturate(dot(D, ToSun));
float3 SunColour = lerp(float3(1.0, 0.93, 0.80), float3(1.0, 0.42, 0.13), saturate(1.0 - ToSun.z * 3.0));
float High = saturate(D.z);
if (D.z > 0.015)
{
    float2 Q = D.xy / (D.z + 0.09) * 1.05 + T * float2(0.0035, 0.0014) + 7.0;
    float2 Step = ToSun.xy / max(length(ToSun.xy), 0.01) * 0.16;
    float Here = FSky::Cloud(Q), Next = FSky::Cloud(Q + Step);
    float Edge = lerp(0.545, 0.22, Clouded);
    float Thick = smoothstep(Edge, Edge + lerp(0.20, 0.42, Clouded), Here);
    float Lit = saturate(0.55 + (Here - Next) * 3.2);
    float Even = dot(Picture.SampleLevel(PictureSampler, float3(Own.xy, abs(Own.z) + 0.6), 6).rgb, 0.333);
    float3 Base = lerp(float3(0.62, 0.66, 0.74), float3(1.15, 1.13, 1.10), Lit) * Even * 2.1 * lerp(float3(1.0, 1.0, 1.0), SkyTint, 0.6);
    Base += SunColour * Even * Halo * (Lit * 1.3 + 3.0 * pow(Toward, 6.0));
    Base = lerp(Base, Air * lerp(0.45, 1.65, saturate(Here * 1.9 - 0.45)), Clouded);
    Air = lerp(Air, Base, Thick * saturate(D.z * 7.0) * lerp(0.86, 1.0, Clouded));
    Halo *= 1.0 - 0.6 * Thick;
}
Air += SunColour * Halo * (0.9 * pow(Toward, 900.0) + 0.10 * pow(Toward, 60.0));
float3 Out = Air * Lux;
Out += SunColour * Disc * smoothstep(0.999962, 0.999975, dot(D, ToSun));
return min(Out, 60000.0);
"""


def sky_material(skies):
    m = pm.ensure("M_Mahakaran_Sky", STAGING, unreal.Material, unreal.MaterialFactoryNew())
    pm.MEL.delete_all_material_expressions(m)
    m.set_editor_properties(dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True, is_sky=True))
    g = pm.Graph(m)
    tex = g.node(unreal.MaterialExpressionTextureObjectParameter, -900, 0, parameter_name="Sky", texture=skies[0], sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    tint, sun = g.vector("SkyTint", (1, 1, 1, 1), -900, 500), g.vector("ToSun", (0, 0, 1, 0), -900, 650)
    names = dict(Lux=13500.0, Turn=0.0, Disc=0.0, Halo=1.0, Clouded=0.0)
    values = {n: (g.node(unreal.MaterialExpressionScalarParameter, -900, 800 + 90 * i, parameter_name=n, default_value=v), "") for i, (n, v) in enumerate(names.items())}
    g.to(coded(g, "Sky", SKY, 3, {"P": (g.node(unreal.MaterialExpressionWorldPosition, -900, 150), ""), "Cam": (g.node(unreal.MaterialExpressionCameraPositionWS, -900, 250), ""),
                                  "T": (g.node(unreal.MaterialExpressionTime, -900, 350), ""), "Picture": (tex, ""), "SkyTint": (tint, ""), "ToSun": (sun, ""), **values}, -300, 200),
         "", MP.MP_EMISSIVE_COLOR)
    return finished(m)


def dome_pictures():
    """CC0 skies of Poly Haven (Greg Zaal), as they come with Blender; pack_sky_dome.py took the ground out of them."""
    found = []
    for name in SKIES:
        path, file = f"{plan.ROOT}/Fx/T_dome_{name}", os.path.join(os.environ.get("PW_HDRI", ""), f"T_dome_{name}.hdr")
        if os.environ.get("PW_HDRI") and os.path.exists(file):
            if EAL.does_asset_exist(path):
                EAL.delete_asset(path)
            task = unreal.AssetImportTask()
            task.filename, task.destination_path, task.destination_name = file.replace("\\", "/"), f"{plan.ROOT}/Fx", f"T_dome_{name}"
            task.automated = task.replace_existing = True
            task.save, task.factory = False, unreal.TextureFactory()
            pm.TOOLS.import_asset_tasks([task])
            pm.save(EAL.load_asset(path))
        tex = EAL.load_asset(path)
        if not isinstance(tex, unreal.TextureCube):
            raise RuntimeError(f"{path} is missing or no cube")
        found.append(tex)
    return found


class Builder:
    def __init__(self):
        self.actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        self.parts = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        self.children = {}

    def spawn(self, cls, label, place=(0, 0, 0), rot=None):
        actor = self.actors.spawn_actor_from_class(cls, vec(place), rot or unreal.Rotator(0, 0, 0))
        if actor is None:
            raise RuntimeError(f"cannot place {label}")
        actor.set_actor_label(label)
        return actor

    def light(self):
        lamp = self.spawn(unreal.DirectionalLight, "Sun", (0, 0, 9000), turn(SUN["pitch"], SUN["yaw"])).get_component_by_class(unreal.DirectionalLightComponent)
        lamp.set_mobility(unreal.ComponentMobility.MOVABLE)
        lamp.set_editor_properties(dict(intensity=95000.0, light_source_angle=0.8, atmosphere_sun_light=True, dynamic_shadow_distance_movable_light=40000.0,
                                        volumetric_scattering_intensity=1.0))
        sky = self.spawn(unreal.SkyLight, "SkyLight").get_component_by_class(unreal.SkyLightComponent)
        sky.set_mobility(unreal.ComponentMobility.MOVABLE)
        sky.set_editor_properties(dict(real_time_capture=True, intensity=1.35))
        air = self.spawn(unreal.SkyAtmosphere, "Atmosphere").get_component_by_class(unreal.SkyAtmosphereComponent)
        # the pale, slightly hazy blue of a dry month over the plain
        air.set_editor_properties(dict(mie_scattering_scale=0.014, mie_absorption_scale=0.0006, mie_anisotropy=0.72, rayleigh_scattering_scale=0.040,
                                       sky_luminance_factor=unreal.LinearColor(1.45, 1.42, 1.38, 1.0)))
        clouds = self.spawn(unreal.VolumetricCloud, "Clouds").get_component_by_class(unreal.VolumetricCloudComponent)
        clouds.set_editor_properties(dict(layer_bottom_altitude=2.4, layer_height=6.0))
        fog = self.spawn(unreal.ExponentialHeightFog, "Haze", (0, 0, -100)).get_component_by_class(unreal.ExponentialHeightFogComponent)
        fog.set_editor_properties(dict(fog_density=0.004, fog_height_falloff=0.10, start_distance=0.0, fog_max_opacity=0.8,
                                       enable_volumetric_fog=True, volumetric_fog_distance=16000.0, volumetric_fog_extinction_scale=0.7,
                                       volumetric_fog_scattering_distribution=0.35,
                                       sky_atmosphere_ambient_contribution_color_scale=unreal.LinearColor(1.0, 1.0, 1.0, 1.0)))
        grade = self.spawn(unreal.PostProcessVolume, "Look")
        grade.set_editor_property("unbound", True)
        look = grade.get_editor_property("settings").copy()
        ev = (12.5, 14.2, 0.55)
        for name, value in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_speed_up=20.0, auto_exposure_speed_down=20.0,
                                auto_exposure_min_brightness=ev[0], auto_exposure_max_brightness=ev[1], auto_exposure_bias=ev[2],
                                lumen_final_gather_quality=2.0 if PHOTO else 1.0, lumen_scene_detail=2.0 if PHOTO else 1.0, lumen_scene_view_distance=40000.0, lumen_max_trace_distance=40000.0,
                                # Screen hits come back black here and turned the front's reflection in the tank into a dark mass; the Lumen scene has it right.
                                lumen_reflections_screen_traces=False,
                                lumen_reflection_quality=2.0 if PHOTO else 1.0, local_exposure_highlight_contrast_scale=0.70, local_exposure_shadow_contrast_scale=0.72,
                                ambient_occlusion_intensity=0.55, ambient_occlusion_radius=90.0,
                                film_slope=0.82, film_toe=0.48, white_temp=6250.0,
                                color_saturation=unreal.Vector4(1, 1, 1, 0.93), color_contrast=unreal.Vector4(1, 1, 1, 1.04),
                                # Soft blur while something moves. r.MotionBlurQuality 0 and r.DepthOfFieldQuality 0 (pw.Fx.MotionBlur, pw.Fx.DepthOfField in the game) switch both off.
                                bloom_intensity=0.30, vignette_intensity=0.18, motion_blur_amount=0.22, motion_blur_max=2.0).items():
            look.set_editor_property("override_" + name, True)
            look.set_editor_property(name, value)
        grade.set_editor_property("settings", look)

    def mood(self, skies, sky_paint):
        """The sky one sees and the actor that turns day into evening and night (PerfectWorldPlaceMood.cpp)."""
        dome = self.spawn(unreal.StaticMeshActor, "Dome", (0, 9000, 0))
        dome.set_editor_property("tags", ["PWDome"])
        shape = dome.get_component_by_class(unreal.StaticMeshComponent)
        shape.set_mobility(unreal.ComponentMobility.MOVABLE)
        mesh = EAL.load_asset("/Engine/BasicShapes/Sphere")
        shape.set_static_mesh(mesh)
        dome.set_actor_scale3d(vec((2700, 2700, 2700)))         # 1350 m; the mirror's camera sees 1500 m
        shape.set_material(0, sky_paint)
        shape.set_collision_profile_name("NoCollision")         # the plain switch is lost again with the next property: the player was thrown out of the sphere
        shape.set_editor_properties(dict(cast_shadow=False, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False))
        box = EAL.load_asset(f"{plan.ROOT}/Kit/SM_mahakaran_water").get_bounding_box()
        middle = [(a + b) / 2 for a, b in ((box.min.x, box.max.x), (box.min.y, box.max.y), (box.min.z, box.max.z))]
        rooms = []
        for along, out, half_along, half_out in DRY:
            p = at(along, out, 0)
            rooms.append(unreal.Vector4(p[0], p[1], half_along * 100, half_out * 100))
        actor = self.spawn(unreal.PWPlaceMood, "Mood")
        actor.set_editor_properties(dict(rooms=rooms, room_turn=math.degrees(math.asin(.3588)), room_top=560.0, water=vec(middle),
                                         water_radius=math.hypot(box.max.x - box.min.x, box.max.y - box.min.y) / 2 + 1500.0, skies=skies,
                                         effects=EAL.load_asset(f"{plan.ROOT}/Fx/MPC_PW_CityFx"), weather=pm.build_weather_collection()))
        log("MOOD water", middle, "radius", actor.get_editor_property("water_radius"))

    def solids(self):
        """The invisible set a body meets (kit_mahakaran_solid.py)."""
        names = []
        for item in plan.read_json(os.path.join(ART, "landmarks", "mahakaran_place_solid.json"))["items"]:
            mesh = EAL.load_asset(f"{plan.ROOT}/Kit/{item['asset']}")
            if mesh is None:
                problem(f"{item['asset']} is not in the project")
                continue
            actor = self.spawn(unreal.StaticMeshActor, item["asset"][3:])
            actor.set_folder_path("solid")
            shape = actor.get_component_by_class(unreal.StaticMeshComponent)
            shape.set_static_mesh(mesh)
            shape.set_collision_profile_name("BlockAll")
            # The drawn steps have rounded edges of exactly 45 degrees. The game's limit is 44.8, so a slow foot was refused by the edge of a low step.
            shape.set_walkable_slope_override(unreal.WalkableSlopeOverride(walkable_slope_behavior=unreal.WalkableSlopeBehavior.WALKABLE_SLOPE_INCREASE, walkable_slope_angle=50.0))
            shape.set_editor_properties(dict(visible=False, hidden_in_game=True, cast_shadow=False, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False))
            names.append(item["asset"])
        return names

    def doors(self):
        """Doors that open and close are the game's own door actors; the others answer that they are locked."""
        data = plan.read_json(os.path.join(ART, "landmarks", "mahakaran_place_doors.json"))
        for d in data["doors"]:
            r = d["at"]
            actor = self.spawn(unreal.PWDoorActor, d["id"].replace(".", "_"), r[:3], turn(0.0, r[3]))
            actor.set_folder_path("doors")
            art = EAL.load_asset(f"{plan.ROOT}/Kit/{d['art']}")
            if art is None:
                problem(f"{d['art']} is not in the project")
            # The leaf runs along +X from the hinge in both programs. Unreal turns the other way round, which swaps the sides of the wall, not the jambs.
            actor.set_editor_properties(dict(door_id=d["id"], two_way=True, double=True, leaf_width_cm=d["leaf"], leaf_height_cm=d["high"], leaf_thickness_cm=d["thick"], leaf_art=art))
        for i, r in enumerate(data["locked"]):
            actor = self.spawn(unreal.PWLockedDoorActor, f"Locked_{i}", r[:3], turn(0.0, r[3]))
            actor.set_folder_path("doors")
        return dict(doors=len(data["doors"]), locked=len(data["locked"]))

    def life(self):
        """People and traffic (PerfectWorldPlaceLife.cpp): the plan of ../landmarks/mahakaran_life.py, the bodies of bake_people.py; the first body is the player's."""
        data = plan.read_json(os.path.join(ART, "landmarks", "mahakaran_life.json"))
        words = lambda rows: " ".join(str(v) for r in rows for v in r)
        text = [f"walk {w['name']} {words(w['at'])}" for w in data["walks"]]
        text += [f"{'tram' if l['tram'] else 'lane'} {l['name']} {words(l['at'])}" for l in data["lanes"]]
        text += [f"stand {words([s])}" for s in data["stand"]]

        def need(path):
            asset = EAL.load_asset(path)
            if asset is None:
                problem(f"{path} is not in the project")
            return asset
        people, kit = f"{plan.ROOT}/People", f"{plan.ROOT}/Kit"
        actor = self.spawn(unreal.PWPlaceLife, "Life")
        actor.set_editor_properties(dict(plan="\n".join(text), moves=need(f"{people}/DA_people_moves"), road_z=-15.0,
                                         bodies=[need(f"{people}/SK_people_{n}") for n in ("student", "office", "kurta", "casual", "saree", "salwar", "schoolgirl")],
                                         umbrella=need(f"{people}/SM_people_umbrella"), tram=need(f"{kit}/SM_transit_tram_static"),
                                         cars=[need(f"{kit}/SM_{n}") for n in ("vehicle_taxi_static", "transit_minibus", "vehicle_van_delivery", "vehicle_city_bus_static")]))
        return dict(walks=len(data["walks"]), lanes=len(data["lanes"]), stand=len(data["stand"]))

    def indoors(self):
        """An eye used to a room: the picture opens up when one steps in."""
        for name, a, b in (("Look_hall", (101.0, 1.0), (129.6, 13.4)), ("Look_reading", (94.0, 3.0), (101.0, 8.6))):
            c = ROOM((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.4)
            box = self.spawn(unreal.PostProcessVolume, name, c, turn(0.0, math.degrees(math.asin(.3588))))
            box.set_actor_scale3d(vec(((b[0] - a[0]) / 2, (b[1] - a[1]) / 2, 2.6)))
            box.set_editor_properties(dict(unbound=False, priority=2.0, blend_radius=120.0))
            look = box.get_editor_property("settings").copy()
            for key, value in dict(auto_exposure_min_brightness=INSIDE_EV[0], auto_exposure_max_brightness=INSIDE_EV[1], auto_exposure_bias=INSIDE_EV[2],
                                   auto_exposure_speed_up=4.0, auto_exposure_speed_down=3.0,
                                   lumen_reflections_screen_traces=True).items():  # polished skirtings showed the sky: the thin floor is missing in the Lumen scene, not on the screen
                look.set_editor_property("override_" + key, True)
                look.set_editor_property(key, value)
            box.set_editor_property("settings", look)

    def lamps(self):
        """The lamps the models ask for: lanterns, veranda bowls and the soft light that grazes the front. The mood lights them; those of the hall burn by day too."""
        made = 0
        for part in PARTS:
            for i, l in enumerate(plan.read_json(os.path.join(ART, "landmarks", f"mahakaran_place_{part}.json")).get("lights", [])):
                indoors = l["group"] == "hall"
                spot = l["kind"] == "graze"
                d = l["aim"]
                rot = turn(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0])))
                actor = self.spawn(unreal.SpotLight if spot else unreal.PointLight, f"Lamp_{part}_{i}", l["at"], rot)
                actor.set_folder_path("lamps")
                c = actor.get_component_by_class(unreal.SpotLightComponent if spot else unreal.PointLightComponent)
                c.set_mobility(unreal.ComponentMobility.MOVABLE)
                street = not spot and l["lumens"] == 2400
                actor.set_editor_property("tags", ["PWDay"] if indoors else ["PWStreet"] if street else [])
                c.set_editor_properties(dict(intensity_units=unreal.LightUnits.LUMENS, intensity=l["lumens"] * (HALL_GAIN if indoors else LAMP_GAIN if not spot else GRAZE_GAIN), use_temperature=True,
                                             temperature=float(l["kelvin"]), attenuation_radius=l["reach_m"] * (130.0 if street else 100.0), source_radius=9.0 if not spot else 6.0,
                                             cast_shadows=indoors and l["lumens"] > 5000, volumetric_scattering_intensity=1.2 if street else 0.4))
                if spot:
                    c.set_editor_properties(dict(outer_cone_angle=float(l["cone"]), inner_cone_angle=float(l["cone"]) * .3))
                made += 1
        return made

    def instanced(self, label, mesh, rows):
        """One actor with one instanced component."""
        actor = self.spawn(unreal.Actor, label)
        root = self.parts.k2_gather_subobject_data_for_instance(actor)[0]
        handle, why = self.parts.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
        part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle))
        if not isinstance(part, unreal.InstancedStaticMeshComponent):
            raise RuntimeError(f"{label}: no instanced component ({why})")
        part.set_static_mesh(mesh)
        part.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        part.add_instances([unreal.Transform(vec(r[:3]), turn(0.0, r[3]), vec(r[4:7])) for r in rows], False)
        if part.get_instance_count() != len(rows):
            problem(f"{label}: {part.get_instance_count()} instances of {len(rows)}")
        return actor

    def surface(self, ident):
        """A child of MI_<ident> that is dark by day and burns after nightfall."""
        name = f"MI_night_{ident}"
        if name in self.children:
            return self.children[name]
        mi = pm.ensure(name, STAGING, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        pm.MEL.clear_all_material_instance_parameters(mi)
        pm.MEL.set_material_instance_parent(mi, EAL.load_asset(f"{plan.ROOT}/Surfaces/MI_{ident}"))
        put = pm.MEL.set_material_instance_scalar_parameter_value
        if ident in GLOW:
            strength, by_day = GLOW[ident]
            put(mi, "Strength", strength)
            put(mi, "NightOnly", 1.0)
            pm.MEL.set_material_instance_vector_parameter_value(mi, "DayTint", unreal.LinearColor(*by_day, 1))
        else:                                                     # a pane: some rooms behind it are lit
            put(mi, "NightLit", 11.0)
        pm.MEL.update_material_instance(mi)
        pm.save(mi)
        self.children[name] = mi
        return mi

    def dress(self, part, mesh):
        for i, entry in enumerate(mesh.get_editor_property("static_materials")):
            face = entry.get_editor_property("material_interface")
            ident = face.get_name()[3:] if face else ""
            if ident in GLOW or ident == "renew_glass_old":
                part.set_material(i, self.surface(ident))

    def sway(self, name, shape):
        """Wind and blades of grass only near the eye: far away they cost much and nobody sees them. Shadows of trees stand still."""
        if not name.startswith(("SM_mahakaran_tree_", "SM_mahakaran_green_")):
            return
        shape.set_editor_property("world_position_offset_disable_distance", 4500 if "_tree_" in name else 1800)
        shape.set_editor_property("shadow_cache_invalidation_behavior", unreal.ShadowCacheInvalidationBehavior.STATIC)
        if name.endswith("green_lawn"):
            shape.set_cull_distances(3200, 4400)
            shape.set_editor_property("cast_shadow", False)
        elif "_pot_" in name or name.endswith("fallen"):
            shape.set_cull_distances(6000, 7500)

    def place(self, water):
        facts = dict(meshes=0, instances=0, triangles=0, drawn_triangles=0, by_part={})
        for part in PARTS:
            drawn = 0
            for item in plan.read_json(os.path.join(ART, "landmarks", f"mahakaran_place_{part}.json"))["items"]:
                name, rows = item["asset"], item["at"]
                path = f"{plan.ROOT}/Kit/{name}"
                mesh = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
                if mesh is None:
                    problem(f"{name} is not in the project")
                    continue
                if len(rows) == 1:
                    r = rows[0]
                    actor = self.spawn(unreal.StaticMeshActor, name[3:], r[:3], turn(0.0, r[3]))
                    actor.set_actor_scale3d(vec(r[4:7]))
                    shape = actor.get_component_by_class(unreal.StaticMeshComponent)
                    shape.set_static_mesh(mesh)
                    shape.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                    if name == "SM_mahakaran_water":
                        shape.set_material(0, water)
                        actor.set_editor_property("tags", ["PWWater"])
                else:
                    actor = self.instanced(name[3:], mesh, rows)
                actor.set_folder_path(part)
                self.sway(name, actor.get_component_by_class(unreal.StaticMeshComponent))
                self.dress(actor.get_component_by_class(unreal.StaticMeshComponent), mesh)
                if name.endswith(("green_lawn", "green_fallen")) or "_pot_" in name:
                    actor.set_editor_property("tags", ["PWScatter"])
                count = max(mesh.get_num_nanite_triangles(), mesh.get_num_triangles(0))
                facts["meshes"] += 1
                facts["instances"] += len(rows)
                facts["triangles"] += count
                drawn += count * len(rows)
            facts["by_part"][part] = drawn
            facts["drawn_triangles"] += drawn
        log("PLACED", facts)
        return facts

    def build(self):
        water, skies = water_material(), dome_pictures()
        sky = sky_material(skies)
        if EAL.does_asset_exist(LEVEL) and not EAL.delete_asset(LEVEL):
            raise RuntimeError(f"cannot replace {LEVEL}")
        if not self.levels.new_level(LEVEL):
            raise RuntimeError(f"cannot make {LEVEL}")
        self.light()
        facts = self.place(water)
        facts["lamps"] = self.lamps()
        self.mood(skies, sky)
        facts["solids"] = self.solids()
        facts.update(self.doors())
        facts["life"] = self.life()
        self.indoors()
        for name, (place, look, fov, *roll) in CAMERAS.items():
            d = [b - a for a, b in zip(place, look)]
            rot = turn(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0])))
            rot.set_editor_property("roll", roll[0] if roll else 0.0)
            cam = self.spawn(unreal.CameraActor, "Shot_" + name, place, rot)
            eye = cam.get_component_by_class(unreal.CameraComponent)
            eye.set_editor_properties(dict(field_of_view=fov, aspect_ratio=16 / 9, constrain_aspect_ratio=True))
            if name in SHARP:
                lens = eye.get_editor_property("post_process_settings").copy()
                for key, value in dict(depth_of_field_focal_distance=SHARP[name][0], depth_of_field_fstop=SHARP[name][1], depth_of_field_sensor_width=24.0).items():
                    lens.set_editor_property("override_" + key, True)
                    lens.set_editor_property(key, value)
                eye.set_editor_property("post_process_settings", lens)
        # On the garden walk between the tank and the road, looking at the front. A start inside a hedge is refused by the game.
        self.spawn(unreal.PlayerStart, "Start", (-597.0, 4471.0, 100.0), turn(0.0, -69.0))
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        world.get_world_settings().set_editor_property("default_game_mode", unreal.PWPlaceGameMode)  # the game's own player and doors, without a life or a title
        if not self.levels.save_current_level():
            problem("the level could not be saved")
        return facts


class Photographer:
    """On editor ticks. Each camera gets a throw-away picture first, which finishes shaders and textures, then a pause for Lumen."""

    def __init__(self, builder, facts):
        self.builder, self.facts, self.started = builder, facts, time.time()
        self.cameras = {a.get_actor_label(): a for a in builder.actors.get_all_level_actors() if isinstance(a, unreal.CameraActor)}
        only = [x for x in os.environ.get("PW_CAMERAS", "").split(",") if x]
        self.jobs = [(n, real) for n in CAMERAS if not only or any(n.startswith(o) for o in only) for real in (False, True)]
        self.task = self.file = None
        self.since = self.not_before = time.time()
        self.done, self.viewport = [], False
        for line in ("r.HighResScreenshotDelay 64", "r.Editor.Viewport.ScreenPercentageMode.RealTime 0", "r.Editor.Viewport.ScreenPercentageMode.NonRealTime 0",
                     "r.Editor.Viewport.ScreenPercentage 100", "r.Editor.Viewport.MinRenderingResolution 1080", "r.ScreenPercentage 100",
                     "r.Streaming.FullyLoadUsedTextures 1", "r.Streaming.PoolSize 3000", *TUNE):
            unreal.SystemLibrary.execute_console_command(None, line)
        self.handle = unreal.register_slate_post_tick_callback(self.tick)

    def finish(self):
        unreal.unregister_slate_post_tick_callback(self.handle)
        try:
            plan.write_json(os.environ["PW_REPORT"], dict(self.facts, ok=not PROBLEMS, pictures=self.done, problems=PROBLEMS, seconds=round(time.time() - self.started)))
            log("SHOTS_BAD" if PROBLEMS else "SHOTS_OK", len(self.done), "pictures")
        finally:
            unreal.EditorPythonScripting.set_keep_python_script_alive(False)

    def tick(self, _seconds):
        try:
            self.step()
        except Exception:
            problem("SHOTS_FAIL " + traceback.format_exc().replace("\n", " | ")[-1500:])
            self.finish()

    def step(self):
        now = time.time()
        if self.task is not None:
            if self.task.is_task_done() and os.path.exists(self.file) and os.path.getsize(self.file) > 0:
                name, real = self.jobs.pop(0)
                log("PICTURE", self.file, round(now - self.since), "s")
                if real:
                    self.done.append(self.file)
                else:
                    os.remove(self.file)
                self.task, self.not_before = None, now + (1.0 if real else SETTLE)
            elif now - self.since > LONGEST:
                problem(f"no picture {self.file}")
                self.finish()
            return
        if not self.jobs:
            return self.finish()
        if now < self.not_before:
            return
        if str(self.builder.levels.get_active_viewport_config_key()) == "None":
            if now - self.since > 180:
                problem("the editor has no viewport")
                self.finish()
            return
        if not self.viewport:
            self.viewport = True
            self.builder.levels.editor_set_viewport_realtime(True)
        name, real = self.jobs[0]
        self.file, self.since = f"{SHOTS}/{'' if real else 'warm_up_'}{name}.png", now
        if os.path.exists(self.file):
            os.remove(self.file)
        self.task = unreal.AutomationLibrary.take_high_res_screenshot(1920 * SIZE, 1080 * SIZE, self.file, self.cameras["Shot_" + name])
        if not self.task.is_valid_task():
            raise RuntimeError("the picture was refused")


def main():
    os.makedirs(SHOTS, exist_ok=True)
    # Over a remote desktop the editor's view stands still, and then has no temporal anti-aliasing: thin cornices came out as dashed lines.
    performance = unreal.get_default_object(unreal.load_class(None, "/Script/UnrealEd.EditorPerformanceSettings"))
    try:                                                       # the class is not exposed to Python, so only the C++ name can work; ue.ps1 also sets it on the command line
        performance.set_editor_property("bDisableRealtimeViewportsInRemoteSessions", False)
        unreal.log("PWART REMOTE_REALTIME allowed")
    except Exception as error:
        unreal.log_warning(f"PWART REMOTE_REALTIME not set from Python: {error}")
    unreal.EditorPythonScripting.set_keep_python_script_alive(True)
    builder = Builder()
    if os.environ.get("PW_LEVEL") == "keep":
        if not builder.levels.load_level(LEVEL):
            raise RuntimeError(f"cannot open {LEVEL}")
        facts = {}
    else:
        facts = builder.build()
    return Photographer(builder, facts)


if os.environ.get("PW_PLACE", "mahakaran") == "mahakaran":     # another place only borrows the builder (lalkuthi_level.py)
    try:
        KEEP = main()
    except Exception:
        plan.write_failure(os.environ.get("PW_REPORT"), traceback.format_exc(), pictures=[])
        unreal.log_error("PWART SHOTS_FAIL " + traceback.format_exc().replace("\n", " | ")[-1800:])
        unreal.EditorPythonScripting.set_keep_python_script_alive(False)
        raise
