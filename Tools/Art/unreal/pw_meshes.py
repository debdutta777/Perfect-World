"""Imports the Blender kit into /Game/PW/Kit, assigns surfaces by slot name and turns Nanite on."""
import json
import os

import unreal

import pw_materials as pm

EAL = unreal.EditorAssetLibrary


def surface_asset(slot):
    """A slot is a surfaces.json id. MI_<id> covers every kind; a missing one is reported, never guessed."""
    path = f"{pm.ROOT}/Surfaces/MI_{slot}"
    return EAL.load_asset(path) if EAL.does_asset_exist(path) else None


def fbx_options():
    ui = unreal.FbxImportUI()
    for key, value in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False,
                           import_animations=False, automated_import_should_detect_type=False,
                           mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items():
        ui.set_editor_property(key, value)
    data = ui.get_editor_property("static_mesh_import_data")
    for key, value in dict(combine_meshes=True, auto_generate_collision=False, generate_lightmap_u_vs=False,
                           normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
                           convert_scene=True, convert_scene_unit=False, force_front_x_axis=False).items():
        data.set_editor_property(key, value)
    return ui


def enable_nanite(mesh, subsystem, wanted):
    """The editor subsystem exists only in a full editor; a commandlet edits the property and rebuilds instead."""
    nanite = mesh.get_editor_property("nanite_settings")
    nanite.set_editor_property("enabled", wanted)
    if subsystem is not None:
        subsystem.set_nanite_settings(mesh, nanite, True)
        return
    mesh.modify()
    mesh.set_editor_property("nanite_settings", nanite)  # notifies the change, which rebuilds the render data


def import_kit(folder, dest=f"{pm.ROOT}/Kit"):
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(".fbx"))
    tasks = []
    for name in files:
        t = unreal.AssetImportTask()
        t.filename, t.destination_path = os.path.join(folder, name), dest
        t.destination_name = os.path.splitext(name)[0]
        t.automated = t.replace_existing = True
        t.save = False
        t.options = fbx_options()
        tasks.append(t)
    pm.TOOLS.import_asset_tasks(tasks)
    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    problems, done = [], []
    for name in files:
        stem = os.path.splitext(name)[0]
        mesh = EAL.load_asset(f"{dest}/{stem}")
        if not isinstance(mesh, unreal.StaticMesh):
            problems.append(f"{stem}: import produced {type(mesh).__name__}")
            continue
        slots = list(mesh.get_editor_property("static_materials"))
        translucent = False
        for i, s in enumerate(slots):
            slot = str(s.get_editor_property("material_slot_name"))
            mat = surface_asset(slot)
            if mat is None:
                problems.append(f"{stem}: no surface for slot '{slot}'")
            else:
                mesh.set_material(i, mat)
                translucent |= mat.get_base_material().get_editor_property("blend_mode") == unreal.BlendMode.BLEND_TRANSLUCENT
        enable_nanite(mesh, ses, not translucent)
        if ses is not None:
            ses.remove_collisions(mesh)
        EAL.save_loaded_asset(mesh)
        box = mesh.get_bounding_box()
        done.append(dict(asset=stem, min=[round(getattr(box.min, a), 1) for a in "xyz"], max=[round(getattr(box.max, a), 1) for a in "xyz"],
                         tris=mesh.get_num_triangles(0), slots=[str(s.get_editor_property("material_slot_name")) for s in slots]))
    for d in done:
        pm.log("mesh", json.dumps(d))
    for p in problems:
        unreal.log_error("PWART " + p)
    return done, problems
