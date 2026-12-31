"""Builds the level of the first finished place, the old secretariat (Mahakaran) with its road, garden and Lal Dighi, and photographs it.

Runs in the full editor (Scripts: D:\\PWWork\\mahakaran\\ue.ps1 -What level). The level is /Game/_Staging/Mahakaran/L_Mahakaran. Its origin is
the secretariat's pivot, game position (-203594, 412718) of tile t26_23; X east, Y south, as in the city, so one offset moves it there.
PW_HOUR=dusk builds L_Mahakaran_Dusk instead: the same place after sunset, wet paving, lamps and windows lit.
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

SHOTS = os.environ.get("PW_SHOTS", "D:/PWWork/results/mahakaran").replace("\\", "/")
STAGING = "/Game/_Staging/Mahakaran"
DUSK = os.environ.get("PW_HOUR", "day") == "dusk"
LEVEL = f"{STAGING}/L_Mahakaran" + ("_Dusk" if DUSK else "")
SIZE = int(os.environ.get("PW_SIZE", "2"))                         # editor pictures have one sample a pixel: taken twice as large, shrunk later
SETTLE, LONGEST = float(os.environ.get("PW_SETTLE", "10")), 1500.0
EAL, MP = unreal.EditorAssetLibrary, unreal.MaterialProperty
PROBLEMS = []
HALL_GAIN = float(os.environ.get("PW_HALL_GAIN", "2.0"))
INSIDE_EV = tuple(float(x) for x in os.environ.get("PW_INSIDE_EV", "8.0,10.5,0.3").split(","))
LAMP_GAIN, GRAZE_GAIN = (float(x) for x in os.environ.get("PW_LAMP_GAIN", "1.6,1.0").split(","))
PHOTO = os.environ.get("PW_PHOTO", "") == "1"                       # twice the rays for a still picture; the level that is played has the usual number
TUNE = [x for x in os.environ.get("PW_TUNE", "").split("|") if x]
DAY = {"room_lit": "landmark_room", "room_dim": "landmark_room", "lamp_glow": "renew_marble_white"}  # by day no room or lamp glows
# afternoon from the south-west; after sunset the sun stands under the horizon in the west and only lights the air
SUN = dict(pitch=3.2, yaw=-12.0) if DUSK else dict(pitch=-41.0, yaw=-36.0)
GLOW = {"landmark_lamp_globe": 260.0, "landmark_room_lit": 14.0, "landmark_room_dim": 5.0}  # candela a square metre, for an eye at dusk
# after the rain: surface -> (how much darker, roughness taken off, share of the bumps left)
WET = {"renew_sandstone_flag": (.46, .56, .30), "renew_sett": (.42, .52, .55), "renew_asphalt": (.45, .55, .40), "mahakaran_tar": (.62, .55, .40), "mahakaran_line": (.75, .45, .5), "renew_granite": (.55, .45, .5), "renew_sandstone_cut": (.62, .40, .6)}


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


def water_material():
    """Calm tank water: green-brown, clear reflections, ripples of a few millimetres that fade with distance instead of sparkling."""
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
    code += "return normalize(float3(-G, 1.0));"
    n = g.node(unreal.MaterialExpressionCustom, -700, 100, description="Ripples", code=code, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    pins = []
    for name in ("P", "Cam", "T"):
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", name)
        pins.append(pin)
    n.set_editor_property("inputs", pins)
    for name, src in (("P", pos), ("Cam", cam), ("T", clock)):
        g.wire(src, "", n, name)
    g.to(n, "", MP.MP_NORMAL)
    g.to(g.node(unreal.MaterialExpressionConstant3Vector, -500, -100, constant=unreal.LinearColor(0.030, 0.036, 0.018, 1)), "", MP.MP_BASE_COLOR)
    g.to(g.scalar("Roughness", 0.0, -500, 380), "", MP.MP_ROUGHNESS)
    g.to(g.scalar("Specular", 0.255, -500, 480), "", MP.MP_SPECULAR)
    errors = list(pm.MEL.recompile_material(m) or [])
    if errors:
        raise RuntimeError(f"water does not compile: {errors[:3]}")
    pm.save(m)
    return m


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
        hdri = os.environ.get("PW_HDRI_LUX", "")
        if hdri:                                                  # a measured CC0 sky, 1 lux on level ground, times the light wanted
            sky.set_editor_properties(dict(source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP, intensity=float(hdri),
                                           cubemap=EAL.load_asset(f"{plan.ROOT}/Fx/T_sky_" + ("dusk" if DUSK else "noon"))))
        else:
            sky.set_editor_properties(dict(real_time_capture=True, intensity=3.0 if DUSK else 1.35))
        air = self.spawn(unreal.SkyAtmosphere, "Atmosphere").get_component_by_class(unreal.SkyAtmosphereComponent)
        if DUSK:
            air.set_editor_properties(dict(mie_scattering_scale=0.006))
        else:                                                     # the pale, slightly hazy blue of a dry month over the plain
            air.set_editor_properties(dict(mie_scattering_scale=0.014, mie_absorption_scale=0.0006, mie_anisotropy=0.72, rayleigh_scattering_scale=0.040,
                                           sky_luminance_factor=unreal.LinearColor(1.45, 1.42, 1.38, 1.0)))
        clouds = self.spawn(unreal.VolumetricCloud, "Clouds").get_component_by_class(unreal.VolumetricCloudComponent)
        clouds.set_editor_properties(dict(layer_bottom_altitude=3.2 if DUSK else 2.4, layer_height=7.0 if DUSK else 6.0))
        fog = self.spawn(unreal.ExponentialHeightFog, "Haze", (0, 0, -100)).get_component_by_class(unreal.ExponentialHeightFogComponent)
        fog.set_editor_properties(dict(fog_density=0.012 if DUSK else 0.004, fog_height_falloff=0.10, start_distance=0.0, fog_max_opacity=0.8,
                                       enable_volumetric_fog=True, volumetric_fog_distance=16000.0, volumetric_fog_extinction_scale=1.6 if DUSK else 0.7,
                                       volumetric_fog_scattering_distribution=0.35,
                                       sky_atmosphere_ambient_contribution_color_scale=unreal.LinearColor(1.0, 1.0, 1.0, 1.0)))
        grade = self.spawn(unreal.PostProcessVolume, "Look")
        grade.set_editor_property("unbound", True)
        look = grade.get_editor_property("settings").copy()
        ev = (3.2, 6.0, 0.35) if DUSK else (12.5, 14.2, 0.55)
        for name, value in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_speed_up=20.0, auto_exposure_speed_down=20.0,
                                auto_exposure_min_brightness=ev[0], auto_exposure_max_brightness=ev[1], auto_exposure_bias=ev[2],
                                lumen_final_gather_quality=2.0 if PHOTO else 1.0, lumen_scene_detail=2.0 if PHOTO else 1.0, lumen_scene_view_distance=40000.0, lumen_max_trace_distance=40000.0,
                                # Screen hits come back black here and turned the front's reflection in the tank into a dark mass; the Lumen scene has it right.
                                lumen_reflections_screen_traces=False,
                                lumen_reflection_quality=2.0 if PHOTO else 1.0, local_exposure_highlight_contrast_scale=0.70, local_exposure_shadow_contrast_scale=0.72,
                                ambient_occlusion_intensity=0.55, ambient_occlusion_radius=90.0,
                                film_slope=0.82, film_toe=0.48, white_temp=6500.0 if DUSK else 6250.0,
                                color_saturation=unreal.Vector4(1, 1, 1, 1.0 if DUSK else 0.93), color_contrast=unreal.Vector4(1, 1, 1, 1.04),
                                # Soft blur while something moves. r.MotionBlurQuality 0 and r.DepthOfFieldQuality 0 (pw.Fx.MotionBlur, pw.Fx.DepthOfField in the game) switch both off.
                                bloom_intensity=0.65 if DUSK else 0.30, vignette_intensity=0.18, motion_blur_amount=0.22, motion_blur_max=2.0).items():
            look.set_editor_property("override_" + name, True)
            look.set_editor_property(name, value)
        if DUSK:                                                  # hundreds of small lamps, each with a shadow, at the price of one pass
            look.set_editor_property("override_mega_lights", True)
            look.set_editor_property("mega_lights", True)
        grade.set_editor_property("settings", look)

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

    def lamps(self, only=None):
        """The lamps the models ask for: lanterns, veranda bowls and the soft light that grazes the front. By day only those indoors (only="hall")."""
        made = 0
        for part in ("secretariat", "tank", "site"):
            for i, l in enumerate(plan.read_json(os.path.join(ART, "landmarks", f"mahakaran_place_{part}.json")).get("lights", [])):
                if only and l["group"] != only:
                    continue
                indoors = l["group"] == "hall"
                spot = l["kind"] == "graze"
                d = l["aim"]
                rot = turn(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0])))
                actor = self.spawn(unreal.SpotLight if spot else unreal.PointLight, f"Lamp_{part}_{i}", l["at"], rot)
                actor.set_folder_path("lamps")
                c = actor.get_component_by_class(unreal.SpotLightComponent if spot else unreal.PointLightComponent)
                c.set_mobility(unreal.ComponentMobility.MOVABLE)
                street = not spot and l["lumens"] == 2400
                c.set_editor_properties(dict(intensity_units=unreal.LightUnits.LUMENS, intensity=l["lumens"] * (HALL_GAIN if indoors else LAMP_GAIN if not spot else GRAZE_GAIN), use_temperature=True,
                                             temperature=float(l["kelvin"]), attenuation_radius=l["reach_m"] * (130.0 if street else 100.0), source_radius=9.0 if not spot else 6.0,
                                             cast_shadows=not indoors or l["lumens"] > 5000, volumetric_scattering_intensity=1.2 if street else 0.4))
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
        """MI_<ident> of the kit; at dusk its glowing or rain-wet child in the staging folder."""
        base = EAL.load_asset(f"{plan.ROOT}/Surfaces/MI_{ident}")
        if not DUSK or (ident not in WET and ident not in GLOW and ident != "renew_glass_old"):
            return base
        name = f"MI_dusk_{ident}"
        if name in self.children:
            return self.children[name]
        mi = pm.ensure(name, STAGING, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        pm.MEL.clear_all_material_instance_parameters(mi)
        pm.MEL.set_material_instance_parent(mi, base)
        put = pm.MEL.set_material_instance_scalar_parameter_value
        if ident in WET:
            dark, smooth, bumps = WET[ident]
            tint = pm.MEL.get_material_instance_vector_parameter_value(base, "Tint")
            pm.MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(tint.r * dark, tint.g * dark, tint.b * dark, 1))
            put(mi, "RoughnessBias", pm.MEL.get_material_instance_scalar_parameter_value(base, "RoughnessBias") - smooth)
            put(mi, "NormalStrength", bumps)
        elif ident in GLOW:
            put(mi, "Strength", GLOW[ident])
        else:
            put(mi, "Lit", 11.0)
        pm.MEL.update_material_instance(mi)
        pm.save(mi)
        self.children[name] = mi
        return mi

    def dress(self, part, mesh, lit=False):
        """At dusk: wet stone, burning lamps; panes of glass only where somebody still works."""
        for i, entry in enumerate(mesh.get_editor_property("static_materials")):
            face = entry.get_editor_property("material_interface")
            ident = face.get_name()[3:] if face else ""
            if ident in WET or ident in GLOW or (lit and ident == "renew_glass_old"):
                part.set_material(i, self.surface(ident))

    def place(self, water):
        facts = dict(meshes=0, instances=0, triangles=0, drawn_triangles=0, by_part={})
        for part in ("secretariat", "tank", "site"):
            drawn = 0
            for item in plan.read_json(os.path.join(ART, "landmarks", f"mahakaran_place_{part}.json"))["items"]:
                name, rows = item["asset"], item["at"]
                path = f"{plan.ROOT}/Kit/{name}"
                mesh = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
                if mesh is None:
                    problem(f"{name} is not in the project")
                    continue
                if DUSK and "_glass_" in name and "court" not in name:      # two of five windows are lit, always the same ones
                    lit = [r for r in rows if int(r[0] * 7.1 + r[2] * 3.3) % 5 < 2]
                    if lit:
                        self.dress(self.instanced(name[3:] + "_lit", mesh, lit).get_component_by_class(unreal.StaticMeshComponent), mesh, True)
                    rows = [r for r in rows if r not in lit]
                    if not rows:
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
                else:
                    actor = self.instanced(name[3:], mesh, rows)
                actor.set_folder_path(part)
                if DUSK:
                    self.dress(actor.get_component_by_class(unreal.StaticMeshComponent), mesh)
                for word, surface in ({} if DUSK else DAY).items():
                    if word in name:
                        actor.get_component_by_class(unreal.StaticMeshComponent).set_material(0, EAL.load_asset(f"{plan.ROOT}/Surfaces/MI_{surface}"))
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
        water = water_material()
        if EAL.does_asset_exist(LEVEL) and not EAL.delete_asset(LEVEL):
            raise RuntimeError(f"cannot replace {LEVEL}")
        if not self.levels.new_level(LEVEL):
            raise RuntimeError(f"cannot make {LEVEL}")
        self.light()
        facts = self.place(water)
        facts["lamps"] = self.lamps(None if DUSK else "hall")
        facts["solids"] = self.solids()
        facts.update(self.doors())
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
        self.file, self.since = f"{SHOTS}/{'' if real else 'warm_up_'}{'dusk_' if DUSK else ''}{name}.png", now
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


try:
    KEEP = main()
except Exception:
    plan.write_failure(os.environ.get("PW_REPORT"), traceback.format_exc(), pictures=[])
    unreal.log_error("PWART SHOTS_FAIL " + traceback.format_exc().replace("\n", " | ")[-1800:])
    unreal.EditorPythonScripting.set_keep_python_script_alive(False)
    raise
