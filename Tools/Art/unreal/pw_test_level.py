"""Builds one test level from the corner house, the rank F gate tower and the tram, and photographs it from three fixed cameras.

Started by Scripts/pipeline/import_art.ps1 in the full editor (not a commandlet: pictures need a viewport). The level is
/Game/_Staging/PWArtTest/L_PWArtTest: git ignores that folder and, unlike /Game/PW, it is not in the always-cook list. Environment:
  PW_ART, PW_FBX     as for bake_kit.py          PW_SHOTS   folder for the pictures      PW_REPORT  where to write the JSON report
  PW_LEVEL           "build" (default) or "keep" to photograph the level as it is        PW_SETTLE  seconds to wait at each camera
The pictures are 1920 x 1080. Their middle 1512 x 1080 pixels frame what make_view_files.py shows in 1400 x 1000.
Light, fog and exposure are those of PerfectWorldSky.cpp by day. The last line is SHOTS_OK or SHOTS_BAD.
"""
import os
import sys
import time
import traceback

import unreal

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.environ["PW_ART"], "unreal"))
import pw_plan as plan  # noqa: E402
import pw_scene as scene  # noqa: E402

FBX, SHOTS = os.environ["PW_FBX"], os.environ["PW_SHOTS"].replace("\\", "/")
LEVEL = "/Game/_Staging/PWArtTest/L_PWArtTest"
SETTLE = float(os.environ.get("PW_SETTLE", "12"))
NO_VIEWPORT = 120.0  # seconds to wait for the editor to open its viewport
LONGEST = 1500.0  # seconds for one picture; the first one waits for every shader
EAL = unreal.EditorAssetLibrary
PROBLEMS = []


def log(*parts):
    unreal.log("PWART " + " ".join(str(p) for p in parts))


def problem(text):
    PROBLEMS.append(text)
    unreal.log_error("PWART " + text)


def vector(p):
    return unreal.Vector(float(p[0]), float(p[1]), float(p[2]))


def rotator(pitch, yaw):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


class Builder:
    def __init__(self):
        self.actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        self.loaded = {}

    def spawn(self, cls, label, at=(0, 0, 0), turn=None):
        actor = self.actors.spawn_actor_from_class(cls, vector(at), turn or unreal.Rotator(0, 0, 0))
        if actor is None:
            raise RuntimeError(f"cannot place {label}")
        actor.set_actor_label(label)
        return actor

    def asset(self, path):
        if path not in self.loaded:
            self.loaded[path] = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
            if self.loaded[path] is None:
                problem(f"{path} is not in the project")
        return self.loaded[path]

    def light(self):
        sun = scene.sun()
        lamp = self.spawn(unreal.DirectionalLight, "Sun", (0, 0, 5000), rotator(sun["pitch"], sun["yaw"]))
        light = lamp.get_component_by_class(unreal.DirectionalLightComponent)
        light.set_mobility(unreal.ComponentMobility.MOVABLE)
        light.set_editor_properties(dict(intensity=105000.0, light_source_angle=0.75, atmosphere_sun_light=True, volumetric_scattering_intensity=1.0))
        sky = self.spawn(unreal.SkyLight, "SkyLight").get_component_by_class(unreal.SkyLightComponent)
        sky.set_mobility(unreal.ComponentMobility.MOVABLE)
        sky.set_editor_property("real_time_capture", True)
        self.spawn(unreal.SkyAtmosphere, "Atmosphere")
        self.spawn(unreal.VolumetricCloud, "Clouds")
        fog = self.spawn(unreal.ExponentialHeightFog, "Haze", (0, 0, 100 * scene.GROUND_Z)).get_component_by_class(unreal.ExponentialHeightFogComponent)
        fog.set_editor_properties(dict(fog_density=0.008, fog_height_falloff=0.12, start_distance=300.0, fog_max_opacity=0.9, enable_volumetric_fog=True,
                                       volumetric_fog_distance=9000.0, volumetric_fog_scattering_distribution=0.45))
        grade = self.spawn(unreal.PostProcessVolume, "Exposure")
        grade.set_editor_property("unbound", True)
        look = grade.get_editor_property("settings").copy()
        for name, value in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_min_brightness=7.0,
                                auto_exposure_max_brightness=14.5, auto_exposure_speed_up=3.0, auto_exposure_speed_down=1.6,
                                local_exposure_highlight_contrast_scale=0.75, local_exposure_shadow_contrast_scale=0.80,
                                bloom_intensity=0.30, vignette_intensity=0.18, motion_blur_amount=0.0).items():
            look.set_editor_property("override_" + name, True)
            look.set_editor_property(name, value)
        grade.set_editor_property("settings", look)

    def ground(self):
        for name, (origin, *_rest) in scene.PARTS.items():
            actor = self.spawn(unreal.StaticMeshActor, f"Ground_{name}", scene.to_unreal((origin[0], origin[1], scene.GROUND_Z)))
            shape = actor.get_component_by_class(unreal.StaticMeshComponent)
            shape.set_static_mesh(self.asset("/Engine/BasicShapes/Plane"))
            shape.set_material(0, self.asset(f"{plan.ROOT}/Surfaces/MI_concrete"))
            actor.set_actor_scale3d(unreal.Vector(300.0, 300.0, 1.0))

    def pieces(self):
        """Places every piece, then compares the bounds Unreal reports with the ones worked out from the Blender listing."""
        listed, worst, count = {}, 0.0, 0
        for family in plan.families(FBX):
            listed.update(plan.manifest(FBX, family))
        for number, row in enumerate(scene.placements(FBX)):
            mesh = self.asset(f"{plan.ROOT}/Kit/{row['asset']}")
            if mesh is None:
                continue
            x, y, z, w = row["quat"]
            actor = self.spawn(unreal.StaticMeshActor, f"{row['part']}_{number:03d}_{row['asset'][3:]}", row["location"], unreal.Quat(x, y, z, w).rotator())
            actor.set_actor_scale3d(vector(row["scale"]))
            shape = actor.get_component_by_class(unreal.StaticMeshComponent)
            shape.set_static_mesh(mesh)
            shape.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            if row["skin"]:
                index = shape.get_material_index("wall_cream")
                if index >= 0:
                    shape.set_material(index, self.asset(f"{plan.ROOT}/Surfaces/MI_{row['skin']}"))
            actor.set_folder_path(row["part"] + ("/Neighbours" if row["context"] else ""))
            middle, half = actor.get_actor_bounds(False)
            want = plan.expected_bounds(listed[row["asset"]])
            low, high = scene.box_after(row, [w0 for w0, _ in want], [w1 for _, w1 in want])
            off = max(max(abs(getattr(middle, a) - getattr(half, a) - low[k]), abs(getattr(middle, a) + getattr(half, a) - high[k])) for k, a in enumerate("xyz"))
            worst, count = max(worst, off), count + 1
            if off > 2.0:
                problem(f"{actor.get_actor_label()}: stands {off:.1f} cm away from where Blender has it")
        log("PLACED", count, "pieces; largest difference from Blender", round(worst, 2), "cm")
        return dict(pieces=count, worst_cm=worst)

    def cameras(self):
        for name, cam in scene.cameras().items():
            actor = self.spawn(unreal.CameraActor, f"Shot_{name}", cam["location"], rotator(cam["pitch"], cam["yaw"]))
            actor.get_component_by_class(unreal.CameraComponent).set_editor_properties(dict(
                field_of_view=cam["fov"], aspect_ratio=scene.WIDTH / scene.HEIGHT, constrain_aspect_ratio=True))

    def level(self):
        if os.environ.get("PW_LEVEL") == "keep":
            if not self.levels.load_level(LEVEL):
                raise RuntimeError(f"cannot open {LEVEL}")
            return {}
        if EAL.does_asset_exist(LEVEL):
            if not EAL.delete_asset(LEVEL):
                raise RuntimeError(f"cannot replace {LEVEL}")
        if not self.levels.new_level(LEVEL):
            raise RuntimeError(f"cannot make {LEVEL}")
        self.light()
        self.ground()
        facts = self.pieces()
        self.cameras()
        if not self.levels.save_current_level():
            problem("the level could not be saved")
        return facts


class Photographer:
    """Runs on editor ticks. Each camera gets one throw-away picture, which finishes shaders and textures, a pause for Lumen and the
    exposure to settle, and then the real picture."""

    def __init__(self, builder, facts):
        self.builder, self.facts, self.started = builder, facts, time.time()
        self.cameras = {a.get_actor_label(): a for a in builder.actors.get_all_level_actors() if isinstance(a, unreal.CameraActor)}
        self.jobs = [(name, real) for name in scene.PARTS for real in (False, True)]
        self.task = self.file = None
        self.since = self.not_before = time.time()
        self.done = []
        self.viewport, self.blind = False, None  # blind: since when the editor has had no viewport
        # A high-resolution picture is a new view: give it 64 frames (default 4) for temporal smoothing, Lumen and virtual shadows.
        unreal.SystemLibrary.execute_console_command(None, "r.HighResScreenshotDelay 64")
        self.handle = unreal.register_slate_post_tick_callback(self.tick)

    def finish(self):
        unreal.unregister_slate_post_tick_callback(self.handle)
        report = dict(self.facts, ok=not PROBLEMS, pictures=self.done, problems=PROBLEMS, seconds=round(time.time() - self.started))
        try:
            if os.environ.get("PW_REPORT"):
                plan.write_json(os.environ["PW_REPORT"], report)
            log("SHOTS_BAD" if PROBLEMS else "SHOTS_OK", len(self.done), "pictures,", len(PROBLEMS), "problems,", report["seconds"], "s")
        finally:  # or the editor would stay open until the time limit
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
                self.task, self.not_before = None, now + (2.0 if real else SETTLE)
            elif now - self.since > LONGEST:
                problem(f"no picture {self.file} after {LONGEST:.0f} s")
                self.finish()
            return
        if not self.jobs:
            self.finish()
            return
        if now < self.not_before:
            return
        # take_high_res_screenshot uses the active viewport without looking whether there is one: without it the editor crashes.
        if str(self.builder.levels.get_active_viewport_config_key()) == "None":
            self.blind = self.blind or now
            if now - self.blind > NO_VIEWPORT:
                problem("the editor has no active level viewport, so no picture was tried; run -Stage level -KeepLevel -ShowWindow")
                self.finish()
            return
        self.blind = None
        if not self.viewport:
            self.viewport = True
            self.builder.levels.editor_set_viewport_realtime(True)
        name, real = self.jobs[0]
        self.file = f"{SHOTS}/{name if real else 'warm_up_' + name}.png"
        if os.path.exists(self.file):
            os.remove(self.file)
        self.since = now
        self.task = unreal.AutomationLibrary.take_high_res_screenshot(scene.WIDTH, scene.HEIGHT, self.file, self.cameras[f"Shot_{name}"])
        if not self.task.is_valid_task():
            raise RuntimeError("the picture was refused: the LevelEditor module is not loaded or the picture is too large for this renderer")


def main():
    os.makedirs(SHOTS, exist_ok=True)
    unreal.EditorPythonScripting.set_keep_python_script_alive(True)
    builder = Builder()
    facts = builder.level()
    return Photographer(builder, facts)


try:
    KEEP = main()  # the callback needs the object to stay alive
except Exception:
    plan.write_failure(os.environ.get("PW_REPORT"), traceback.format_exc(), pictures=[])
    unreal.log_error("PWART SHOTS_FAIL " + traceback.format_exc().replace("\n", " | ")[-1800:])
    unreal.EditorPythonScripting.set_keep_python_script_alive(False)
    raise
