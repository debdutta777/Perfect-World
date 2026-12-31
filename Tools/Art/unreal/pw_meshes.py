"""Imports the Blender kit into /Game/PW/Kit one mesh at a time and reads each one back. Runs inside Unreal's Python."""
import os

import unreal

import pw_fbx
import pw_materials as pm
import pw_plan as plan

EAL = unreal.EditorAssetLibrary
KIT = f"{plan.ROOT}/Kit"
QUIET = unreal.PropertyAccessChangeNotifyMode.NEVER
LOUD = unreal.PropertyAccessChangeNotifyMode.ALWAYS


def fbx_options(wanted):
    """Every option that Unreal would otherwise take from the user's last import dialog is set here."""
    ui = unreal.FbxImportUI()
    ui.set_editor_properties(dict(
        import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, import_animations=False,
        automated_import_should_detect_type=False, override_full_name=True, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH))
    data = ui.get_editor_property("static_mesh_import_data")
    data.set_editor_properties(dict(
        convert_scene=True, force_front_x_axis=False,
        convert_scene_unit=True,  # the files are in metres (UnitScaleFactor 100); without this every mesh is 100 times too small
        import_translation=unreal.Vector(0, 0, 0), import_rotation=unreal.Rotator(0, 0, 0), import_uniform_scale=1.0,
        transform_vertex_to_absolute=True, bake_pivot_in_vertex=False, import_mesh_lo_ds=False, combine_meshes=True,
        normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, reorder_material_to_fbx_order=True,
        auto_generate_collision=False, one_convex_hull_per_ucx=False, generate_lightmap_u_vs=False, build_nanite=wanted["nanite"],
        remove_degenerates=True, distance_field_resolution_scale=wanted["distance_field"], static_mesh_lod_group="None"))
    return ui


def import_mesh(path, row):
    """Imports one file from scratch and saves it. Returns the problems; an empty list means the asset is finished."""
    stem, wanted = os.path.splitext(os.path.basename(path))[0], plan.mesh_plan(row)
    asset = f"{KIT}/{stem}"
    if EAL.does_asset_exist(asset) and not EAL.delete_asset(asset):  # a re-import would keep the old asset's settings
        return [f"{stem}: the old asset could not be deleted"]
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = path.replace("\\", "/"), KIT, stem
    task.automated = task.replace_existing = True
    task.save = False
    task.factory = unreal.FbxFactory()  # with a factory given, the import does not go through Interchange, which ignores these options
    task.options = fbx_options(wanted)
    pm.TOOLS.import_asset_tasks([task])
    mesh = EAL.load_asset(asset) if EAL.does_asset_exist(asset) else None
    if not isinstance(mesh, unreal.StaticMesh):
        return [f"{stem}: the import produced {type(mesh).__name__}"]
    problems, slots, shown = [], [], dict(zip(row["slots"], wanted["slots"]))
    for entry in mesh.get_editor_property("static_materials"):
        surface = shown[str(entry.get_editor_property("material_slot_name"))]
        if EAL.does_asset_exist(surface):
            entry.set_editor_property("material_interface", EAL.load_asset(surface))
        else:
            problems.append(f"{stem}: no surface {surface}")
        slots.append(entry)
    # Three quiet changes and one loud one, so that the mesh is rebuilt once and not once for each slot.
    mesh.set_editor_property("static_materials", slots, notify_mode=QUIET)
    mesh.set_editor_property("light_map_resolution", wanted["lightmap"], notify_mode=QUIET)
    body = mesh.get_editor_property("body_setup")
    if wanted.get("solid"):  # the invisible set of a place: its triangles are what a body meets
        if body is None:
            problems.append(f"{stem}: no body setup")
        else:
            body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE, notify_mode=QUIET)
            body.set_editor_property("never_needs_cooked_collision_data", False, notify_mode=QUIET)
    elif body is not None:  # no shapes, and no triangle collision cooked: the game's boxes stay the only collision
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX, notify_mode=QUIET)
        body.set_editor_property("never_needs_cooked_collision_data", True, notify_mode=QUIET)
    if wanted.get("cards"):
        tools = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        build = tools.get_lod_build_settings(mesh, 0)
        build.set_editor_property("max_lumen_mesh_cards", wanted["cards"])
        build.set_editor_property("generate_distance_field_as_if_two_sided", bool(wanted.get("open_shell")))
        tools.set_lod_build_settings(mesh, 0, build)
    nanite = mesh.get_editor_property("nanite_settings").copy()  # the property itself is a live reference: an edit would rebuild
    nanite.set_editor_property("enabled", wanted["nanite"])
    if wanted.get("leaves"):
        nanite.set_editor_property("shape_preservation", getattr(unreal.NaniteShapePreservation, os.environ.get("PW_LEAVES", "PRESERVE_AREA")))
    mesh.set_editor_property("nanite_settings", nanite, notify_mode=LOUD)
    if wanted.get("lods"):
        steps = [unreal.StaticMeshReductionSettings(percent_triangles=share, screen_size=screen) for share, screen in wanted["lods"]]
        options = unreal.StaticMeshReductionOptions(auto_compute_lod_screen_size=False, reduction_settings=steps)
        made = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lods(mesh, options)
        if made != len(steps):
            problems.append(f"{stem}: {made} LODs were made, {len(steps)} are wanted")
    problems += check_mesh(mesh, path, row)[1]
    pm.save(mesh)
    return problems


def check_mesh(mesh, path, row):
    """(facts, problems) of a mesh as Unreal has it, against the listing Blender wrote. Unreal leaves out slots that no face uses."""
    stem, problems, slots, wanted = os.path.splitext(os.path.basename(path))[0], [], [], plan.mesh_plan(row)
    fbx = pw_fbx.Fbx(path)
    used = [slot for number, slot in enumerate(fbx.slots) if number in set(fbx.face_slots)]
    source = mesh.get_editor_property("asset_import_data")
    if not isinstance(source, unreal.FbxStaticMeshImportData):
        problems.append(f"{stem}: imported by {type(source).__name__}, not by the FBX importer")
    shown = {slot: name.rsplit("/", 1)[1] for slot, name in zip(row["slots"], wanted["slots"])}
    for entry in mesh.get_editor_property("static_materials"):
        slot, material = str(entry.get_editor_property("material_slot_name")), entry.get_editor_property("material_interface")
        slots.append(slot)
        if material is None or material.get_name() != shown.get(slot):
            problems.append(f"{stem}: slot {slot} shows {material.get_name() if material else 'nothing'}")
    if slots not in (row["slots"], used):
        problems.append(f"{stem}: slots {slots} differ from {used}")
    box = mesh.get_bounding_box()
    wrong = plan.bounds_problem([(getattr(box.min, a), getattr(box.max, a)) for a in "xyz"], row)
    if wrong:
        problems.append(f"{stem}: {wrong}")
    nanite = mesh.get_num_nanite_triangles()
    if wanted["nanite"] and not (mesh.has_valid_nanite_data() and 0.9 * row["tris"] <= nanite <= 1.01 * row["tris"]):
        problems.append(f"{stem}: Nanite has {nanite} triangles, Blender wrote {row['tris']}")
    if not wanted["nanite"] and (nanite or not 0.9 * row["tris"] <= mesh.get_num_triangles(0) <= 1.01 * row["tris"] or mesh.get_num_lods() != len(wanted["lods"])):
        problems.append(f"{stem}: {mesh.get_num_triangles(0)} triangles, {nanite} in Nanite and {mesh.get_num_lods()} LODs; {row['tris']}, 0 and {len(wanted['lods'])} are wanted")
    body = mesh.get_editor_property("body_setup")
    trace = unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE if wanted.get("solid") else unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX
    if (body is None and wanted.get("solid")) or (body is not None and body.get_editor_property("collision_trace_flag") != trace):
        problems.append(f"{stem}: triangle collision is {'off' if wanted.get('solid') else 'still on'}")
    return dict(asset=stem, slots=slots, nanite_triangles=nanite, fallback_triangles=mesh.get_num_triangles(0), source_triangles=row["tris"]), problems
