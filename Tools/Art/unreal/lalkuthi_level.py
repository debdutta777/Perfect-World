"""Builds the level of Lalkuthi Government School, /Game/_Staging/Schools/L_Lalkuthi, and photographs it.

Runs in the full editor (Scripts/pipeline/schools/campus/step.ps1 level). Everything stands where ../landmarks/lalkuthi_place.json says (written by
../blender/kit_campus_lalkuthi.py); X east, Y south, the south-west corner of the grounds is the origin. Light, water and weather come from the builder of the first place
(mahakaran_level.py) and its mood actor. Environment: as there, and PW_PLACE must not be "mahakaran".
"""
import math
import os
import sys
import traceback

os.environ["PW_PLACE"] = "lalkuthi"
import unreal  # noqa: E402

ART = os.environ["PW_ART"]
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ART, "unreal"))
import mahakaran_level as base  # noqa: E402
import pw_materials as pm  # noqa: E402
import pw_plan as plan  # noqa: E402
from mahakaran_level import EAL, log, problem, turn, vec  # noqa: E402

LEVEL = "/Game/_Staging/Schools/L_Lalkuthi"
KIT = f"{plan.ROOT}/Kit"
M = lambda x, y, z: (x * 100, -y * 100, z * 100)
# Where people see the school from: metres in the plan, X east, Y north. The first six stand where the pictures of results/schools/look2042 were taken.
CAMERAS = {
    "01_gate": (M(149.0, -9.5, 1.65), M(150.5, 60, 11.5), 84),
    "02_court": (M(128, 74, 1.7), M(150, 118, 14), 90),
    "03_tower": (M(150, 62, 1.7), M(150, 156, 17), 78),
    "04_deck": (M(170.5, 139.6, 5.9), M(180.5, 158, 5.5), 88),
    "05_lobby": (M(150, 139.2, 9.9), M(150, 160, 9.4), 88),
    "06_stairwell": (M(150, 148.0, 1.9), M(150, 158, 9.5), 94),
    "07_class_xi": (M(160.9, 141.9, 5.95), M(165.0, 148.3, 5.6), 96),
    "08_laboratory": (M(138.9, 142.3, 5.95), M(134.0, 148.5, 5.5), 96),
    "09_library": (M(141, 189.5, 1.95), M(152, 205, 6.4), 94),
    "10_library_upper": (M(158.5, 196.5, 9.9), M(146, 206, 6.5), 92),
    "11_arena": (M(13.5, 146.5, 6.4), M(42, 160, 1.2), 88),
    "12_assembly": (M(55, 78, 1.8), M(18, 74.5, 3.6), 84),
    "13_canteen": (M(19, 110.5, 1.75), M(48, 118.5, 1.6), 88),
    "14_sports_hall": (M(241, 64, 1.8), M(276, 86, 3.4), 88),
    "15_pool": (M(224, 223.6, 2.8), M(258, 242, .6), 84),
    "16_field": (M(66, 262, 3.0), M(112, 326, 1.0), 80),
    "17_roof_garden": (M(150, 133.5, 34.1), M(152, 160, 34.8), 92),
    "18_bridge": (M(120.5, 144.6, 14.1), M(104, 131, 12.6), 84),
    "19_from_above": (M(38, -58, 88), M(160, 150, 4), 62),
    "20_garden_walk": (M(70.5, 46, 1.7), M(72, 110, 4.5), 80),
    "21_pond": (M(128, 223, 1.7), M(160, 250, 2.0), 80),
    "22_ground_hall": (M(128, 149.5, 1.9), M(152, 156, 2.4), 90),
    "23_cricket": (M(188, 352, 1.7), M(212, 361, 1.6), 78),
    "24_forecourt": (M(167, 9, 1.7), M(128, 30, 4.0), 84),
}
IVORY, RUST, TEAL = (.800, .765, .690), (.300, .052, .032), (.035, .165, .165)
# Who sits where: box in metres (x0, x1, y0, y1), lowest and highest floor in metres, how many of the seats are taken
SEATED = (((155, 176, 133, 152), 3, 6, 14), ((130, 170, 184, 220), 0, 3, 9), ((130, 170, 184, 220), 3.5, 13, 9), ((15, 57, 105, 127), 0, 1, 11), ((14, 58, 60, 90), 0, 1, 9), ((237, 295, 60, 98), 0, 1, 4),
          ((116, 184, 134, 178), 0, 1, 9), ((100, 200, 40, 133), 0, 1, 7), ((0, 300, 200, 380), 0, 1, 6), ((60, 80, 60, 210), 0, 1, 2), ((220, 236, 60, 210), 0, 1, 2), ((0, 64, 0, 50), 0, 1, 2), ((116, 184, 134, 178), 30, 36, 3))


class Campus(base.Builder):
    def __init__(self):
        super().__init__()
        self.data = plan.read_json(os.path.join(ART, "landmarks", "lalkuthi_place.json"))

    def need(self, name):
        path = name if name.startswith("/") else f"{KIT}/{name}"
        asset = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
        if asset is None:
            problem(f"{name} is not in the project")
        return asset

    @staticmethod
    def far(shape, far):
        if isinstance(shape, unreal.InstancedStaticMeshComponent):
            shape.set_cull_distances(int(far * .9), far)
        else:
            shape.set_cull_distance(far)

    def quiet(self, name, shape):
        """Distances at which small and hidden things stop being drawn, and what need not throw a shadow."""
        small = name[10:] if name.startswith("SM_campus_") else ""
        far = 0
        if name.endswith("_glass"):
            shape.set_editor_property("cast_shadow", False)
        if any(w in name for w in ("_field", "veil_", "_water_", "holo")) and "mast" not in name:
            shape.set_editor_property("cast_shadow", False)
            shape.set_editor_property("affect_distance_field_lighting", False)
        if small in ("desk", "chair", "leaf_book", "stool", "dining_table", "book_bay", "lab_bench", "hall_seat", "stool_glass", "dining_table_glass", "leaf_book_glass", "lab_bench_glass"):
            far = 6000
        elif small.startswith(("light_board", "shelf", "sofa", "planter", "counter", "loans", "lab_", "lesson", "notice", "tap", "bin", "pool_lounger")):
            far = 9000
        if far:
            self.far(shape, far)
            shape.set_editor_property("affect_distance_field_lighting", small.startswith("shelf"))
        if name.startswith("SM_campus_green_vine"):
            shape.set_editor_property("world_position_offset_disable_distance", 1800)
            shape.set_editor_property("shadow_cache_invalidation_behavior", unreal.ShadowCacheInvalidationBehavior.STATIC)
        if isinstance(shape, unreal.InstancedStaticMeshComponent):
            self.sway(name, shape)

    def piece(self, item):
        name, rows = item["asset"], [r for r in item["at"] if r[2] > -20000]
        mesh = self.need(name)
        if mesh is None or not rows:
            return 0, 0
        if len(rows) == 1:
            r = rows[0]
            actor = self.spawn(unreal.StaticMeshActor, name[3:], r[:3], turn(0.0, r[3]))
            actor.set_actor_scale3d(vec(r[4:7]))
            shape = actor.get_component_by_class(unreal.StaticMeshComponent)
            shape.set_static_mesh(mesh)
            shape.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            self.quiet(name, shape)
            folder = "buildings"
            actor.set_folder_path(folder)
        else:
            # Instances in squares of 64 m, so that what lies behind the eye is left out at once.
            cells = {}
            size = 6400 if len(rows) > 60 else 1e9
            for r in rows:
                cells.setdefault((int(r[0] // size), int(r[1] // size)), []).append(r)
            for i, part in enumerate(cells.values()):
                actor = self.instanced(f"{name[3:]}_{i}", mesh, part)
                self.quiet(name, actor.get_component_by_class(unreal.StaticMeshComponent))
                actor.set_folder_path("pieces")
                if name.endswith(("green_lawn", "green_fallen")):
                    actor.set_editor_property("tags", ["PWScatter"])
        return len(rows), max(mesh.get_num_nanite_triangles(), mesh.get_num_triangles(0))

    def solids(self):
        for name in self.data["solids"]:
            mesh = self.need(name)
            if mesh is None:
                continue
            actor = self.spawn(unreal.StaticMeshActor, name[3:])
            actor.set_folder_path("solid")
            shape = actor.get_component_by_class(unreal.StaticMeshComponent)
            shape.set_static_mesh(mesh)
            shape.set_collision_profile_name("BlockAll")
            shape.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_BLOCK)
            shape.set_walkable_slope_override(unreal.WalkableSlopeOverride(walkable_slope_behavior=unreal.WalkableSlopeBehavior.WALKABLE_SLOPE_INCREASE, walkable_slope_angle=50.0))
            shape.set_editor_properties(dict(visible=False, hidden_in_game=True, cast_shadow=False, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False))
        return len(self.data["solids"])

    def doors(self):
        for d in self.data["doors"]:
            r = d["at"]
            actor = self.spawn(unreal.PWDoorActor, d["id"].replace(".", "_"), r[:3], turn(0.0, r[3]))
            actor.set_folder_path("doors")
            actor.set_editor_properties(dict(door_id=d["id"], two_way=True, double=True, leaf_width_cm=d["leaf"], leaf_height_cm=d["high"], leaf_thickness_cm=d["thick"], leaf_art=self.need(d["art"])))
        for i, d in enumerate(self.data["locked"]):
            actor = self.spawn(unreal.PWLockedDoorActor, f"Locked_{i}", d["at"][:3], turn(0.0, d["at"][3]))
            actor.set_editor_property("message", d["message"])
            actor.set_folder_path("doors")
        return dict(doors=len(self.data["doors"]), locked=len(self.data["locked"]))

    def devices(self):
        """What moves (PerfectWorldCampusDevices.cpp)."""
        field = EAL.load_asset(f"{plan.ROOT}/Surfaces/MI_ms_field")
        for i, m in enumerate(self.data["movers"]):
            actor = self.spawn(unreal.PWCampusMover, f"Mover_{i}_{m['art'][0][10:]}", m["at"][:3], turn(0.0, m["at"][3]))
            actor.set_actor_scale3d(vec([m["s"]] * 3))
            inside = any(w in m["art"][0] for w in ("lesson", "lab_", "float_deck", "carrier", "arena", "tiger", "beast"))
            tilt = m["tilt"] if isinstance(m["tilt"], (list, tuple)) else (m["tilt"], 0)
            actor.set_editor_properties(dict(art=[a for a in map(self.need, m["art"]) if a], kind=m["kind"], radius=float(m["radius"]), speed=float(m["speed"]), lift=float(m["lift"]), phase=float(m["phase"]),
                                             tilt=unreal.Vector2D(float(tilt[0]), float(tilt[1])), solid=bool(m["solid"]), seen_cm=7000.0 if inside else 0.0))
            actor.set_folder_path("devices")
        for i, l in enumerate(self.data["lifts"]):
            actor = self.spawn(unreal.PWCampusLift, f"Lift_{i}", l["at"][:3])
            actor.set_editor_properties(dict(art=[a for a in map(self.need, l["disc"]) if a], stops=l["stops"], radius=l["radius"], gate=unreal.Vector2D(*l["gate"]), gate_wide=l["wide"], start=l["start"], field=field))
            actor.set_folder_path("devices")
        return dict(movers=len(self.data["movers"]), lifts=len(self.data["lifts"]))

    def life(self):
        text = []
        for w in self.data["walks"]:
            text.append(f"walk {w['name']} " + " ".join(f"{p[0]} {p[1]} 0" for p in w["at"]))
            text.append(f"way {w['name']} {w['z'] + 40} {w['body']}")
        for x, y, z, yaw, who in self.data["stand"]:
            talk = who == "pupil" or who == "librarian"
            text.append(f"stay {who} {'talk' if talk else 'stand'} {x} {y} {z + 40} {(yaw + 180) % 360 - 180:.1f}")
        used, seated = set(), 0
        for (x0, x1, y0, y1), low, high, count in SEATED:
            free = [i for i, s in enumerate(self.data["sit"]) if i not in used and x0 <= s[0] / 100 <= x1 and y0 <= -s[1] / 100 <= y1 and low <= s[2] / 100 <= high]
            for i in free[::max(1, len(free) // count)][:count]:
                used.add(i)
                x, y, z, yaw = self.data["sit"][i]
                text.append(f"stay pupil sit {x} {y} {z} {yaw}")
                seated += 1
        people = f"{plan.ROOT}/People"
        actor = self.spawn(unreal.PWPlaceLife, "Life")
        colour = lambda c: unreal.LinearColor(*c, 1)
        actor.set_editor_properties(dict(plan="\n".join(text), moves=self.need(f"{people}/DA_people_moves"), road_z=0.0, uniform=True, uniform_top=colour(IVORY), uniform_low=colour(RUST), uniform_accent=colour(TEAL), walkers=64,
                                         bodies=[self.need(f"{people}/SK_people_{n}") for n in ("student", "office", "kurta", "casual", "saree", "salwar", "schoolgirl")], umbrella=self.need(f"{people}/SM_people_umbrella")))
        return dict(walks=len(self.data["walks"]), stand=len(self.data["stand"]), seated=seated)

    def indoors(self):
        for i, l in enumerate(self.data["looks"]):
            x, y, z, yaw = l["at"]
            box = self.spawn(unreal.PostProcessVolume, f"Look_{i}", (x, y, z), turn(0.0, yaw))
            box.set_actor_scale3d(vec([h / 100 for h in l["half"]]))
            box.set_editor_properties(dict(unbound=False, priority=2.0, blend_radius=150.0))
            look = box.get_editor_property("settings").copy()
            for key, value in dict(auto_exposure_min_brightness=l["ev"][0], auto_exposure_max_brightness=l["ev"][1], auto_exposure_bias=l["ev"][2], auto_exposure_speed_up=4.0, auto_exposure_speed_down=3.0).items():
                look.set_editor_property("override_" + key, True)
                look.set_editor_property(key, value)
            box.set_editor_property("settings", look)

    def lamps(self):
        for i, l in enumerate(self.data["lights"]):
            spot = l["cone"] > 0
            d = [l["aim"][0], -l["aim"][1], l["aim"][2]] if spot else (0, 0, -1)
            rot = turn(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0])))
            actor = self.spawn(unreal.SpotLight if spot else unreal.PointLight, f"Lamp_{i}", l["at"], rot)
            actor.set_folder_path("lamps")
            c = actor.get_component_by_class(unreal.SpotLightComponent if spot else unreal.PointLightComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            inside = l["group"] == "always"
            actor.set_editor_property("tags", ["PWDay"] if inside else [])
            c.set_editor_properties(dict(intensity_units=unreal.LightUnits.LUMENS, intensity=float(l["lumens"]) * (3.0 if inside else 1.7), use_temperature=True, temperature=float(l["kelvin"]), attenuation_radius=l["reach"] * 100.0, source_radius=14.0,
                                         cast_shadows=bool(l["shadow"]), volumetric_scattering_intensity=.3 if inside else .9, max_draw_distance=7000.0 if inside else 12000.0, max_distance_fade_range=1200.0))
            if spot:
                c.set_editor_properties(dict(outer_cone_angle=float(l["cone"]), inner_cone_angle=l["cone"] * .3))
        return len(self.data["lights"])

    def mood(self, skies, paint):
        dome = self.spawn(unreal.StaticMeshActor, "Dome", (15000, -19000, 0))
        dome.set_editor_property("tags", ["PWDome"])
        shape = dome.get_component_by_class(unreal.StaticMeshComponent)
        shape.set_mobility(unreal.ComponentMobility.MOVABLE)
        shape.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Sphere"))
        dome.set_actor_scale3d(vec((3600, 3600, 3600)))
        shape.set_material(0, paint)
        shape.set_collision_profile_name("NoCollision")
        shape.set_editor_properties(dict(cast_shadow=False, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False))
        box = lambda x, y, a, b: unreal.Vector4(x * 100, -y * 100, a * 100, b * 100)
        roofs = [box(150, 156, 29, 16), box(150, 156, 19, 21), box(150, 202, 15.5, 15.5), box(36, 75, 23, 16), box(36, 116, 21, 11), box(35, 157, 28, 18), box(266, 79, 29, 20), box(264, 121, 25, 10), box(261, 154, 22, 9), box(258, 34, 22, 4)]
        actor = self.spawn(unreal.PWPlaceMood, "Mood")
        actor.set_editor_properties(dict(rooms=roofs, veils=[box(150, 89, 47, 42), box(94.5, 320.5, 88, 46)], room_turn=0.0, room_top=3300.0, water=vec(M(152, 243, .26)), water_radius=0.0, skies=skies,
                                         effects=EAL.load_asset(f"{plan.ROOT}/Fx/MPC_PW_CityFx"), weather=pm.build_weather_collection()))

    def build(self):
        skies = [EAL.load_asset(f"{plan.ROOT}/Fx/T_dome_{n}") for n in base.SKIES]
        if None in skies:
            raise RuntimeError("the sky pictures are missing")
        paint = base.sky_material(skies)
        if EAL.does_asset_exist(LEVEL) and not EAL.delete_asset(LEVEL):
            raise RuntimeError(f"cannot replace {LEVEL}")
        if not self.levels.new_level(LEVEL):
            raise RuntimeError(f"cannot make {LEVEL}")
        self.light()
        facts = dict(instances=0, triangles=0, drawn_triangles=0)
        for item in self.data["items"]:
            count, tris = self.piece(item)
            facts["instances"] += count
            facts["triangles"] += tris
            facts["drawn_triangles"] += tris * count
        log("PLACED", facts)
        facts["lamps"] = self.lamps()
        self.mood(skies, paint)
        facts["solids"] = self.solids()
        facts.update(self.doors())
        facts.update(self.devices())
        facts["life"] = self.life()
        self.indoors()
        for name, (place, look, fov, *_) in CAMERAS.items():
            d = [b - a for a, b in zip(place, look)]
            cam = self.spawn(unreal.CameraActor, "Shot_" + name, place, turn(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0]))))
            cam.get_component_by_class(unreal.CameraComponent).set_editor_properties(dict(field_of_view=fov, aspect_ratio=16 / 9, constrain_aspect_ratio=True))
        self.spawn(unreal.PlayerStart, "Start", M(150, -7.5, 1.0), turn(0.0, -90.0))
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        world.get_world_settings().set_editor_property("default_game_mode", unreal.PWPlaceGameMode)
        if not self.levels.save_current_level():
            problem("the level could not be saved")
        return facts


base.LEVEL, base.CAMERAS, base.Builder = LEVEL, CAMERAS, Campus
try:
    KEEP = base.main()
except Exception:
    plan.write_failure(os.environ.get("PW_REPORT"), traceback.format_exc(), pictures=[])
    unreal.log_error("PWART SHOTS_FAIL " + traceback.format_exc().replace("\n", " | ")[-1800:])
    unreal.EditorPythonScripting.set_keep_python_script_alive(False)
    raise
