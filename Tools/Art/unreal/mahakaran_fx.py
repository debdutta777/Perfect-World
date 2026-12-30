"""Leaves and mist for the Mahakaran level, and real relief on its brick, paving and setts.

Runs renew_effects.py for the stages PW_FX_STAGE names (particles, relief), then imports the quads of build_fxquads.py from PW_QUADS.
Commandlet with -AllowCommandletRendering; the last line is MAHAKARAN_FX_OK or MAHAKARAN_FX_FAIL.
"""
import os
import sys
import traceback

import unreal

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.environ["PW_ART"], "unreal"))
import pw_materials as pm  # noqa: E402
import renew_effects as fx  # noqa: E402

FX = f"{pm.ROOT}/Fx"
BOX = {"leaf": (3500.0, 2600.0, 600.0), "mist": (9000.0, 6000.0, 400.0)}


def quads(name):
    path = f"{FX}/SM_fxquads_{name}"
    if pm.EAL.does_asset_exist(path):
        pm.EAL.delete_asset(path)
    ui = unreal.FbxImportUI()
    ui.set_editor_properties(dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, automated_import_should_detect_type=False,
                                  mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH, override_full_name=True))
    ui.get_editor_property("static_mesh_import_data").set_editor_properties(dict(
        convert_scene=True, convert_scene_unit=True, combine_meshes=True, auto_generate_collision=False, generate_lightmap_u_vs=False, build_nanite=False,
        remove_degenerates=False, distance_field_resolution_scale=0.0))
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = f"{os.environ['PW_QUADS']}/SM_fxquads_{name}.fbx", FX, f"SM_fxquads_{name}"
    task.automated = task.replace_existing = True
    task.save, task.factory, task.options = False, unreal.FbxFactory(), ui
    pm.TOOLS.import_asset_tasks([task])
    mesh = pm.EAL.load_asset(path)
    tools = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    build = tools.get_lod_build_settings(mesh, 0)
    build.set_editor_properties(dict(use_full_precision_u_vs=True, remove_degenerates=False, recompute_normals=False, distance_field_resolution_scale=0.0))
    tools.set_lod_build_settings(mesh, 0, build)
    half = BOX[name]
    mesh.set_editor_properties(dict(positive_bounds_extension=unreal.Vector(*half), negative_bounds_extension=unreal.Vector(*half)))
    mi = pm.ensure(f"MI_fx_{name}", FX, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    pm.MEL.set_material_instance_parent(mi, pm.EAL.load_asset(f"{FX}/M_PW_Fx{name.title()}"))
    pm.MEL.set_material_instance_vector_parameter_value(mi, "HalfBox", unreal.LinearColor(*half, 0))
    pm.MEL.update_material_instance(mi)
    pm.save(mi)
    mesh.set_material(0, mi)
    pm.save(mesh)
    if mesh.get_num_uv_channels(0) != 4 or mesh.get_num_triangles(0) < 100:
        raise RuntimeError(f"{path}: {mesh.get_num_uv_channels(0)} UV channels, {mesh.get_num_triangles(0)} triangles")
    pm.log("quads", name, mesh.get_num_triangles(0))


try:
    fx.main()
    for each in BOX:
        quads(each)
    unreal.log("MAHAKARAN_FX_OK")
except Exception:
    unreal.log_error("MAHAKARAN_FX_FAIL " + traceback.format_exc().replace("\n", " | "))
    raise
