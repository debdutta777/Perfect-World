"""Builds the level of the first finished place, the old secretariat (Mahakaran) with its road, garden and Lal Dighi, and photographs it.

Runs in the full editor (Scripts: D:\\PWWork\\mahakaran\\ue.ps1 -What level). The level is /Game/_Staging/Mahakaran/L_Mahakaran. Its origin is
the secretariat's pivot, game position (-203594, 412718) of tile t26_23; X east, Y south, as in the city, so one offset moves it there.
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
LEVEL, WATER = "/Game/_Staging/Mahakaran/L_Mahakaran", "/Game/_Staging/Mahakaran/M_Mahakaran_Water"
SETTLE, LONGEST = float(os.environ.get("PW_SETTLE", "10")), 1500.0
EAL, MP = unreal.EditorAssetLibrary, unreal.MaterialProperty
PROBLEMS = []
TUNE = [x for x in os.environ.get("PW_TUNE", "").split("|") if x]
DAY = {"room_lit": "landmark_room", "room_dim": "landmark_room", "lamp_glow": "renew_marble_white"}  # by day no room or lamp glows
SUN = dict(pitch=-38.0, yaw=-22.0)                            # afternoon, from the south-west, raking along the front


def at(along, out, z):
    """A point before the front: metres along it (east is +) and out from it, as a game position in cm."""
    x, y = .9334 * along - .3588 * out, -.3588 * along - .9334 * out
    return (x * 100, -y * 100, z * 100)


CAMERAS = {  # name: (place, point looked at, horizontal field of view)
    "1_across_the_water": (at(9, 150, 2.2), at(2, 0, 10.5), 74),
    "2_across_the_water_centre": (at(9, 150, 2.2), at(1, 0, 9.0), 46),
    "3_footpath": (at(58, 9.5, 1.7), at(-6, 1, 9.0), 78),
    "4_wall_2m": (at(33.2, .4, 1.7), at(30.3, -1.6, 2.9), 72),
    "5_front_walk": (at(-3, 44, 1.75), at(0, 0, 10.5), 74),
}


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
    m = pm.ensure("M_Mahakaran_Water", "/Game/_Staging/Mahakaran", unreal.Material, unreal.MaterialFactoryNew())
    pm.MEL.delete_all_material_expressions(m)
    m.set_editor_properties(dict(tangent_space_normal=False, two_sided=False))
    g = pm.Graph(m)
    pos, cam, clock = g.node(unreal.MaterialExpressionWorldPosition, -1200, 0), g.node(unreal.MaterialExpressionCameraPositionWS, -1200, 200), g.node(unreal.MaterialExpressionTime, -1200, 400)
    waves = ((.9, .43, 5.1, 1.0), (-.55, .83, 3.3, 1.3), (.2, .98, 1.9, 1.9), (.97, -.24, 1.15, 2.4), (-.8, -.6, .71, 3.1), (.45, -.89, .43, 4.0))
    code = "float2 Q = P.xy * 0.01; float D = length(P - Cam) * 0.01;\nfloat2 G = float2(0, 0);\nQ += 0.35 * float2(sin(Q.y * 0.31), sin(Q.x * 0.27 + 1.7));\n"
    for x, y, long, speed in waves:
        k = 2 * math.pi / long
        code += f"G += float2({x}, {y}) * cos(dot(Q, float2({x}, {y})) * {k:.4f} - T * {speed}) * {0.0034 * long ** .15:.5f} * saturate({long * 60:.1f} / max(D, 1.0));\n"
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
    g.to(g.node(unreal.MaterialExpressionConstant3Vector, -500, -100, constant=unreal.LinearColor(0.016, 0.028, 0.017, 1)), "", MP.MP_BASE_COLOR)
    g.to(g.scalar("Roughness", 0.03, -500, 380), "", MP.MP_ROUGHNESS)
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

    def spawn(self, cls, label, place=(0, 0, 0), rot=None):
        actor = self.actors.spawn_actor_from_class(cls, vec(place), rot or unreal.Rotator(0, 0, 0))
        if actor is None:
            raise RuntimeError(f"cannot place {label}")
        actor.set_actor_label(label)
        return actor

    def light(self):
        lamp = self.spawn(unreal.DirectionalLight, "Sun", (0, 0, 9000), turn(SUN["pitch"], SUN["yaw"])).get_component_by_class(unreal.DirectionalLightComponent)
        lamp.set_mobility(unreal.ComponentMobility.MOVABLE)
        lamp.set_editor_properties(dict(intensity=105000.0, light_source_angle=0.6, atmosphere_sun_light=True, dynamic_shadow_distance_movable_light=40000.0))
        sky = self.spawn(unreal.SkyLight, "SkyLight").get_component_by_class(unreal.SkyLightComponent)
        sky.set_mobility(unreal.ComponentMobility.MOVABLE)
        sky.set_editor_property("real_time_capture", True)
        self.spawn(unreal.SkyAtmosphere, "Atmosphere")
        self.spawn(unreal.VolumetricCloud, "Clouds")
        fog = self.spawn(unreal.ExponentialHeightFog, "Haze").get_component_by_class(unreal.ExponentialHeightFogComponent)
        fog.set_editor_properties(dict(fog_density=0.004, fog_height_falloff=0.12, start_distance=3000.0, fog_max_opacity=0.8,
                                       sky_atmosphere_ambient_contribution_color_scale=unreal.LinearColor(4.6, 3.2, 2.1, 1.0)))
        grade = self.spawn(unreal.PostProcessVolume, "Look")
        grade.set_editor_property("unbound", True)
        look = grade.get_editor_property("settings").copy()
        for name, value in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_speed_up=20.0, auto_exposure_speed_down=20.0,
                                auto_exposure_min_brightness=7.0, auto_exposure_max_brightness=16.5, auto_exposure_bias=-0.25,
                                lumen_final_gather_quality=2.0, lumen_scene_detail=2.0, lumen_scene_view_distance=40000.0, lumen_max_trace_distance=40000.0,
                                # Screen hits come back black here and turned the front's reflection in the tank into a dark mass; the Lumen scene has it right.
                                lumen_reflections_screen_traces=False,
                                lumen_reflection_quality=2.0, local_exposure_highlight_contrast_scale=0.75, local_exposure_shadow_contrast_scale=0.80,
                                bloom_intensity=0.30, vignette_intensity=0.12, motion_blur_amount=0.0).items():
            look.set_editor_property("override_" + name, True)
            look.set_editor_property(name, value)
        grade.set_editor_property("settings", look)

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
                for word, surface in DAY.items():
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
        for name, (place, look, fov) in CAMERAS.items():
            d = [b - a for a, b in zip(place, look)]
            rot = turn(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0])))
            cam = self.spawn(unreal.CameraActor, "Shot_" + name, place, rot)
            cam.get_component_by_class(unreal.CameraComponent).set_editor_properties(dict(field_of_view=fov, aspect_ratio=16 / 9, constrain_aspect_ratio=True))
        place, look, _ = CAMERAS["5_front_walk"]
        self.spawn(unreal.PlayerStart, "Start", place, turn(0.0, math.degrees(math.atan2(look[1] - place[1], look[0] - place[0]))))
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        world.get_world_settings().set_editor_property("default_game_mode", unreal.GameModeBase)  # Play here means flying round, not the game's own start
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
        self.task = unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, self.file, self.cameras["Shot_" + name])
        if not self.task.is_valid_task():
            raise RuntimeError("the picture was refused")


def main():
    os.makedirs(SHOTS, exist_ok=True)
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
