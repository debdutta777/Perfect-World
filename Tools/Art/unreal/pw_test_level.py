"""Builds one test level from the corner house, the rank F gate tower and the tram on its track in a plain street, and photographs it
from the cameras of pw_scene.py: one for each part, as in Blender, one 2 m from the tram and one inside it.

Started by Scripts/pipeline/import_art.ps1 in the full editor (not a commandlet: pictures need a viewport). The level is
/Game/_Staging/PWArtTest/L_PWArtTest: git ignores that folder and, unlike /Game/PW, it is not in the always-cook list. Environment:
  PW_ART, PW_FBX     as for bake_kit.py          PW_SHOTS   folder for the pictures      PW_REPORT  where to write the JSON report
  PW_CAMERAS         comma list of cameras of pw_scene.py (default: all)
  PW_SCENE           "review" for the scene of pw_review.py instead            PW_BIG     size of the pictures, 2 for 3840 x 2160 (default 1)
  PW_LOOKS           JSON file {name: {part: {property: value}}} to try light settings; the parts are those of find_parts, and console. Each camera is
                     then taken once for every look, as <camera>@<name>.png
  PW_LEVEL           "build" (default) or "keep" to photograph the level as it is        PW_SETTLE  seconds to wait at each camera
The pictures are 1920 x 1080. Their middle 1512 x 1080 pixels frame what make_view_files.py shows in 1400 x 1000.
Light and fog start from PerfectWorldSky.cpp by day; EXPOSURE, HAZE and AIR are what this level adds, and the game should take them over. The last line is SHOTS_OK or SHOTS_BAD.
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

if os.environ.get("PW_SCENE") == "review":
    import pw_review  # noqa: E402
    pw_review.install()
FBX, SHOTS = os.environ["PW_FBX"], os.environ["PW_SHOTS"].replace("\\", "/")
LEVEL = "/Game/_Staging/PWArtTest/" + ("L_PWArtReview" if os.environ.get("PW_SCENE") == "review" else "L_PWArtTest")
BIG = int(os.environ.get("PW_BIG", "1"))
LOOKS = plan.read_json(os.environ["PW_LOOKS"]) if os.environ.get("PW_LOOKS") else {}
SETTLE = float(os.environ.get("PW_SETTLE", "12"))
NO_VIEWPORT = 120.0  # seconds to wait for the editor to open its viewport
LONGEST = 1500.0  # seconds for one picture; the first one waits for every shader
# The game's upper limit by day is EV 14.5, with Unreal's own +1 of compensation on top. A sunlit street under 105 000 lux needs about 16,
# so in the game everything in the sun is over-exposed by more than a stop: bright, flat and, for reds and oranges, glaring. The meter also
# lifts whatever it sees to 18 % grey, and a street of asphalt, shade and dark paint is half of that. The bias was measured at the tram: its
# cream roof must come out as its own colour (210, 201, 177 at +0.35 for a paint of 222, 208, 172; at -0.2 the whole picture was too dark).
# Local exposure opens the shade: at 0.80 wheels and seats were nearly pure black, at 0.65 one sees them.
EXPOSURE = dict(auto_exposure_min_brightness=7.0, auto_exposure_max_brightness=16.5, auto_exposure_bias=0.35,
                local_exposure_highlight_contrast_scale=0.65, local_exposure_shadow_contrast_scale=0.65)
# The fog takes only the mean colour of the sky, and no sunlight: at the horizon, where it is thickest, it stood as a dark blue band like a
# sea (without fog the band is gone, without clouds it stays). Haze in the sun is brighter and warmer than the sky above it, so the sky's
# share is raised until the fog is as bright as the bare sky at the horizon.
HAZE = unreal.LinearColor(3.4, 3.1, 2.6, 1.0)
# Dust and damp in the air over a big city: twelve times Unreal's clean mountain air (0.003996 and 0.000444). The sky is paler and lights the
# shade more; without it the sky was a heavy dark blue.
AIR = dict(mie_scattering_scale=0.05, mie_absorption_scale=0.005)
# Taking a picture first locks the viewport to the camera, and Unreal marks that as a camera cut until the viewport has ticked twice. All the
# frames of one picture are drawn inside a single tick, so without a delay each of them was a cut: nothing was ever smoothed over time,
# neither the edges (dashes, stairs, hairy rails) nor the light of Lumen (grain, blotches). Seconds to let the editor tick first.
AFTER_CUT = 1.5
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
        self.loaded, self.absent, self.parts, self.plain = {}, {}, {}, {}

    def find_parts(self):
        """The pieces of the light that a look may change, and what they were before."""
        for name, kind, part in (("sun", unreal.DirectionalLight, unreal.DirectionalLightComponent), ("sky", unreal.SkyLight, unreal.SkyLightComponent),
                                 ("air", unreal.SkyAtmosphere, unreal.SkyAtmosphereComponent), ("fog", unreal.ExponentialHeightFog, unreal.ExponentialHeightFogComponent),
                                 ("clouds", unreal.VolumetricCloud, unreal.VolumetricCloudComponent), ("grade", unreal.PostProcessVolume, None)):
            actor = next(a for a in self.actors.get_all_level_actors() if isinstance(a, kind))
            self.parts[name] = actor if part is None else actor.get_component_by_class(part)

    def look(self, name):
        for part, values in [*self.plain.items(), *LOOKS.get(name, {}).items()]:
            self.change(part, values, part not in self.plain or values is not self.plain[part])

    def change(self, part, values, remember=False):
        if part == "console":  # {"r.Some.Setting": number}
            for key, value in values.items():
                if remember:
                    self.plain.setdefault(part, {}).setdefault(key, unreal.SystemLibrary.get_console_variable_float_value(key))
                unreal.SystemLibrary.execute_console_command(None, f"{key} {value}")
            return
        target = self.parts[part]
        look = target.get_editor_property("settings").copy() if part == "grade" else target
        for key, value in values.items():
            if remember:
                self.plain.setdefault(part, {}).setdefault(key, look.get_editor_property(key))
            if isinstance(value, list):
                value = unreal.LinearColor(*value)
            if part == "grade":
                look.set_editor_property("override_" + key, True)
            look.set_editor_property(key, value)
        if part == "grade":
            target.set_editor_property("settings", look)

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
                self.absent.setdefault(path.rsplit("/", 1)[1].split("_")[1] if "/Kit/" in path else path, []).append(path)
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
        self.spawn(unreal.SkyAtmosphere, "Atmosphere").get_component_by_class(unreal.SkyAtmosphereComponent).set_editor_properties(AIR)
        self.spawn(unreal.VolumetricCloud, "Clouds")
        fog = self.spawn(unreal.ExponentialHeightFog, "Haze", (0, 0, 100 * scene.GROUND_Z)).get_component_by_class(unreal.ExponentialHeightFogComponent)
        fog.set_editor_properties(dict(fog_density=0.008, fog_height_falloff=0.12, start_distance=300.0, fog_max_opacity=0.9, enable_volumetric_fog=True,
                                       volumetric_fog_distance=9000.0, volumetric_fog_scattering_distribution=0.45,
                                       sky_atmosphere_ambient_contribution_color_scale=HAZE))
        grade = self.spawn(unreal.PostProcessVolume, "Exposure")
        grade.set_editor_property("unbound", True)
        look = grade.get_editor_property("settings").copy()
        for name, value in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_speed_up=20.0, auto_exposure_speed_down=20.0,
                                lumen_front_layer_translucency_reflections=True, **EXPOSURE,
                                lumen_final_gather_quality=2.0, lumen_scene_detail=2.0,  # the inside of the tram is one closed mesh: at 1 its ceiling is blotchy
                                bloom_intensity=0.30, vignette_intensity=0.18, motion_blur_amount=0.0).items():
            look.set_editor_property("override_" + name, True)
            look.set_editor_property(name, value)
        grade.set_editor_property("settings", look)

    def dressing(self):
        """The street and the town of pw_scene.dressing(): same axis rule as the pieces, F p."""
        shapes = {"cube": "/Engine/BasicShapes/Cube", "plane": "/Engine/BasicShapes/Plane"}
        rows = scene.dressing()
        for number, (label, mesh, surface, at, yaw, scale) in enumerate(rows):
            shape = self.asset(shapes.get(mesh) or f"{plan.ROOT}/Kit/{mesh}")
            if shape is None:
                continue
            actor = self.spawn(unreal.StaticMeshActor, f"{label.split('/')[1]}_{number:04d}", scene.to_unreal(at), rotator(0.0, -yaw))
            actor.set_actor_scale3d(vector(scale))
            part = actor.get_component_by_class(unreal.StaticMeshComponent)
            part.set_static_mesh(shape)
            part.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            if surface:
                part.set_material(0, self.asset(f"{plan.ROOT}/Surfaces/MI_{surface}"))
            actor.set_folder_path("Dressing/" + label.split("/")[0])
        log("DRESSED", len(rows), "background pieces")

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
        self.dressing()
        facts = self.pieces()
        self.cameras()
        weather = self.asset(f"{plan.ROOT}/Materials/MPC_PW_Weather")  # the game's street lies at -200 cm, this one at 0: dirt splashes up from here
        unreal.MaterialLibrary.set_scalar_parameter_value(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), weather, "GroundZ", 100.0 * scene.GROUND_Z)
        for name, paths in self.absent.items():
            problem(f"{name}: {len(paths)} of its assets are not in the project, so they are missing from the pictures (first: {paths[0]})")
        if not self.levels.save_current_level():
            problem("the level could not be saved")
        return facts


class Photographer:
    """Runs on editor ticks. Each camera gets one throw-away picture, which finishes shaders and textures, a pause for Lumen and the
    exposure to settle, and then the real picture."""

    def __init__(self, builder, facts):
        self.builder, self.facts, self.started = builder, facts, time.time()
        self.cameras = {a.get_actor_label(): a for a in builder.actors.get_all_level_actors() if isinstance(a, unreal.CameraActor)}
        only = [x for x in os.environ.get("PW_CAMERAS", "").split(",") if x]
        self.jobs = [(f"{name}@{look}" if look else name, real) for name in (only or scene.CAMERAS) for look in (LOOKS or [""]) for real in (False, True)]
        builder.find_parts()
        self.task = self.file = None
        self.since = self.not_before = time.time()
        self.done = []
        self.blind = None  # blind: since when the editor has had no viewport
        # A high-resolution picture is a new view: give it 64 frames (default 4) for temporal smoothing, Lumen and virtual shadows.
        # The editor draws its viewport below full size and lets textures stream in later: both make a picture coarser than the game. The first
        # pictures had the paint in low mips, which is half of why its chips looked like large soft spots.
        for line in ("r.HighResScreenshotDelay 64", "r.Editor.Viewport.ScreenPercentageMode.RealTime 0", "r.Editor.Viewport.ScreenPercentageMode.NonRealTime 0",
                     "r.Editor.Viewport.ScreenPercentage 100", "r.Editor.Viewport.MinRenderingResolution 1080", "r.ScreenPercentage 100",
                     "r.Streaming.FullyLoadUsedTextures 1", "r.Streaming.PoolSize 3000"):
            unreal.SystemLibrary.execute_console_command(None, line)
        self.keep_moving()
        self.handle = unreal.register_slate_post_tick_callback(self.tick)

    def keep_moving(self):
        """In a remote desktop session the editor holds every viewport still, and a still viewport gets plain edge blur (FXAA) in place of
        temporal smoothing, however long the picture waits: slats, seams and rails turned into dashes. editor_set_viewport_realtime(True) only
        takes back an earlier False. import_art.ps1 switches that habit off, and an open level sequence (empty, never saved) makes the
        viewport move in any case. The game needs none of this: its picture always moves."""
        self.sequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset("LS_KeepMoving", "/Game/_Staging/PWArtTest", unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
        if not self.sequence or not unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(self.sequence):
            problem("the viewport stands still: the pictures have jagged edges (no temporal smoothing)")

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
        name, real = self.jobs[0]
        self.file = f"{SHOTS}/{name if real else 'warm_up_' + name}.png"
        if os.path.exists(self.file):
            os.remove(self.file)
        self.since = now
        if not real:
            self.builder.look(name.partition("@")[2])
        self.task = unreal.AutomationLibrary.take_high_res_screenshot(BIG * scene.WIDTH, BIG * scene.HEIGHT, self.file, self.cameras[f"Shot_{name.partition('@')[0]}"], delay=AFTER_CUT)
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
