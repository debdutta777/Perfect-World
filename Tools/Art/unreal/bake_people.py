"""Brings the people of Tools/Art/blender/kit_people.py into /Game/PW/People: skin and eye pictures, four materials, the bodies on the engine mannequin's
skeleton with their levels of detail, an umbrella, and DA_people_moves with the facts of the engine's own walking clips (Content/Characters/Mannequins, a
copy of the engine's template content). Runs as a python commandlet with EditorScriptingUtilities. PW_FBX_PEOPLE: folder of the FBX files.
Colours of cloth come from custom primitive data: 0..2 upper cloth and 3 its pattern, 4..6 lower cloth, 8..10 accent (PerfectWorldPlaceLife.cpp).
"""
import math
import os
import re
import sys
import traceback

import unreal

ART = os.environ["PW_ART"]
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ART, "unreal"))
import pw_materials as pm  # noqa: E402

FBX = os.environ.get("PW_FBX_PEOPLE", "D:/PWWork/artlab/fbx/people").replace("\\", "/")
HOME = "/Game/PW/People"
MAN = "/Game/Characters/Mannequins"
EAL, MEL, MP, ST = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.MaterialProperty, unreal.MaterialSamplerType
KINDS = unreal.CustomMaterialOutputType
KIT = open(os.path.join(ART, "blender", "kit_people.py"), encoding="utf-8").read()
CAST = {n: tuple((int(c) / 255) ** 2.2 for c in tone) for n, *tone in re.findall(r'^    "(\w+)": \(dict.*?tone=\((\d+), (\d+), (\d+)\)', KIT, re.M)}


def picture(stem, colour=True):
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = f"{FBX}/{stem}.png", HOME, stem
    task.automated = task.replace_existing = True
    task.save = False
    task.factory = unreal.TextureFactory()
    pm.TOOLS.import_asset_tasks([task])
    tex = EAL.load_asset(f"{HOME}/{stem}")
    tex.set_editor_properties(dict(srgb=colour, compression_settings=unreal.TextureCompressionSettings.TC_BC7, lod_group=unreal.TextureGroup.TEXTUREGROUP_CHARACTER))
    pm.save(tex)
    return tex


def code(g, title, text, size, inputs, x, y):
    n = g.node(unreal.MaterialExpressionCustom, x, y, description=title, code=text, output_type={1: KINDS.CMOT_FLOAT1, 3: KINDS.CMOT_FLOAT3, 4: KINDS.CMOT_FLOAT4}[size])
    rows = []
    for name in inputs:
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", name)
        rows.append(pin)
    n.set_editor_property("inputs", rows)
    for name, (src, out) in inputs.items():
        g.wire(src, out, n, name)
    return n


def material(name, graph, model=unreal.MaterialShadingModel.MSM_DEFAULT_LIT, two_sided=False):
    m = pm.ensure(name, HOME, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    m.set_editor_properties(dict(used_with_skeletal_mesh=True, used_with_nanite=True, shading_model=model, two_sided=two_sided))
    graph(pm.Graph(m))
    errors = list(MEL.recompile_material(m) or [])
    if errors:
        raise RuntimeError(f"{name}: {errors[:3]}")
    pm.save(m)
    return m


WEAR = """
int Part = (int)floor(UV1.x * 16.0);
float3 C = Skin.rgb; float R = .52; float M = 0;
float2 U = UV0;
float Wide = max(length(ddx(U)), length(ddy(U)));
if (Part == 1) { C = float3(.30, .10, .08); R = .5; }
else if (Part == 2) {
  C = Top.rgb; R = .86;
  float Kind = Top.a;
  float3 Other = lerp(C * .42, float3(.72, .70, .66), dot(C, .333) < .25 ? .55 : 0);
  if (Kind > .5 && Kind < 1.5) { float S = smoothstep(.62, .74, abs(frac(U.x / .018) * 2 - 1)); C = lerp(C, Other, S * .8 * saturate(1.4 - Wide / .009)); }
  else if (Kind > 1.5 && Kind < 2.5) { float2 S = smoothstep(.55, .70, abs(frac(U / .052) * 2 - 1)); C = lerp(C, Other, (S.x + S.y) * .36 * saturate(1.5 - Wide / .026)); }
  else if (Kind > 2.5) { float2 Q = U / .064; Q.x += .5 * fmod(floor(Q.y), 2); float2 F = frac(Q) - .5; float A = atan2(F.y, F.x), L = length(F);
      float P = smoothstep(.03, 0, L - .20 - .07 * cos(5 * A)); C = lerp(C, lerp(Other, Accent.rgb, step(L, .09)), P * saturate(1.5 - Wide / .03)); }
}
else if (Part == 3) { C = Low.rgb; R = .84; }
else if (Part == 4) { C = float3(.50, .31, .07); R = .46; M = .25; }
else if (Part == 5) { C = Accent.rgb; R = .80; }
else if (Part == 6) { C = float3(.022, .015, .012); R = .38; }
else if (Part == 7) { C = float3(.030, .026, .024); R = .8; }
else if (Part == 8) { C = float3(.66, .65, .62); R = .55; }
else if (Part == 9) { C = float3(.46, .40, .26); R = .30; M = 1; }
else if (Part == 10) { C = Accent.rgb; R = .72; }
if (Part == 2 || Part == 3 || Part == 5 || Part == 10) {
  // threads and the soft unevenness of washed cloth
  float2 T = sin(U * 6.2832 / .0016); C *= 1 + .07 * T.x * T.y * saturate(1 - Wide / .0007);
  C *= .93 + .14 * (.5 + .25 * sin(U.x * 31 + 3 * sin(U.y * 17)) + .25 * sin(U.y * 43 + 2 * sin(U.x * 23)));
}
return float4(C, Part == 9 || Part == 4 ? -R - .001 : R);
"""


def wear(g):
    uv0, uv1 = g.node(unreal.MaterialExpressionTextureCoordinate, -1200, 0), g.node(unreal.MaterialExpressionTextureCoordinate, -1200, 100, coordinate_index=1)
    colours = {}
    for i, (name, value) in enumerate((("Top", (.7, .7, .7, 0)), ("Low", (.04, .05, .1, 1)), ("Accent", (.4, .05, .06, 1)))):
        p = g.vector(name, value, -1200, 220 + 130 * i)
        p.set_editor_properties(dict(use_custom_primitive_data=True, primitive_data_index=4 * i))
        join = g.node(unreal.MaterialExpressionAppendVector, -900, 220 + 130 * i)
        g.wire(p, "", join, "A")
        g.wire(p, "A", join, "B")
        colours[name] = (join, "")
    out = code(g, "Wear", WEAR, 4, {"UV0": (uv0, ""), "UV1": (uv1, ""), **colours, "Skin": (g.vector("Skin", (.25, .13, .07, 1), -1200, 620), "")}, -600, 100)
    g.to(code(g, "Cloth", "return W.rgb;", 3, {"W": (out, "")}, -300, 0), "", MP.MP_BASE_COLOR)
    g.to(code(g, "Rough", "return abs(W.a) * (1 - .35 * Wet * step(.6, abs(W.a)));", 1, {"W": (out, ""), "Wet": (g.weather(pm.build_weather_collection(), "Wetness", -600, 420), "")}, -300, 150), "", MP.MP_ROUGHNESS)
    g.to(code(g, "Metal", "return W.a < 0 ? .85 : 0;", 1, {"W": (out, "")}, -300, 300), "", MP.MP_METALLIC)
    g.to(g.node(unreal.MaterialExpressionConstant, -300, 420, r=.32), "", MP.MP_SPECULAR)


def skin(g):
    uv = g.node(unreal.MaterialExpressionTextureCoordinate, -1000, 0)
    t = g.texture("Skin", EAL.load_asset(f"{HOME}/T_people_skin_student"), ST.SAMPLERTYPE_COLOR, -800, 0)
    g.wire(uv, "", t, "UVs")
    g.to(t, "RGB", MP.MP_BASE_COLOR)
    g.to(code(g, "SkinShine", "float2 T = sin(UV * 1700) ; return .47 + .05 * T.x * T.y;", 1, {"UV": (uv, "")}, -500, 200), "", MP.MP_ROUGHNESS)
    g.to(g.node(unreal.MaterialExpressionConstant, -300, 300, r=.38), "", MP.MP_SPECULAR)


def eye(g):
    t = g.texture("Eye", EAL.load_asset(f"{HOME}/T_people_eye"), ST.SAMPLERTYPE_COLOR, -800, 0)
    g.to(t, "RGB", MP.MP_BASE_COLOR)
    g.to(g.node(unreal.MaterialExpressionConstant, -300, 200, r=.09), "", MP.MP_ROUGHNESS)


def hair(g):
    uv = g.node(unreal.MaterialExpressionTextureCoordinate, -1000, 0)
    g.to(code(g, "Strands", "float S = frac(sin(floor(UV.x * 1400) * 12.9898) * 43758.5); return float3(.011, .0085, .0075) * (.6 + S);", 3, {"UV": (uv, "")}, -500, 0), "", MP.MP_BASE_COLOR)
    g.to(g.node(unreal.MaterialExpressionConstant, -300, 200, r=.46), "", MP.MP_ROUGHNESS)
    g.to(g.node(unreal.MaterialExpressionConstant, -300, 300, r=.30), "", MP.MP_SPECULAR)


def child(name, parent, vectors=None, textures=None):
    mi = pm.ensure(name, HOME, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.clear_all_material_instance_parameters(mi)
    MEL.set_material_instance_parent(mi, parent)
    for k, v in (vectors or {}).items():
        MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1))
    for k, v in (textures or {}).items():
        MEL.set_material_instance_texture_parameter_value(mi, k, v)
    MEL.update_material_instance(mi)
    pm.save(mi)
    return mi


def model(stem, skeletal):
    asset = f"{HOME}/{stem}"
    if EAL.does_asset_exist(asset) and not EAL.delete_asset(asset):
        raise RuntimeError(f"cannot replace {asset}")
    ui = unreal.FbxImportUI()
    ui.set_editor_properties(dict(import_mesh=True, import_as_skeletal=skeletal, import_materials=False, import_textures=False, import_animations=False, automated_import_should_detect_type=False, override_full_name=True,
                                  create_physics_asset=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else unreal.FBXImportType.FBXIT_STATIC_MESH))
    if skeletal:
        ui.set_editor_property("skeleton", EAL.load_asset(f"{MAN}/Meshes/SK_Mannequin"))
        data = ui.get_editor_property("skeletal_mesh_import_data")
        data.set_editor_properties(dict(convert_scene=True, convert_scene_unit=True, force_front_x_axis=False, import_morph_targets=False, update_skeleton_reference_pose=False, use_t0_as_ref_pose=False,
                                        preserve_smoothing_groups=True, import_meshes_in_bone_hierarchy=True, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS))
    else:
        data = ui.get_editor_property("static_mesh_import_data")
        data.set_editor_properties(dict(convert_scene=True, convert_scene_unit=True, force_front_x_axis=False, combine_meshes=True, auto_generate_collision=False, generate_lightmap_u_vs=False, build_nanite=False,
                                        normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS))
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = f"{FBX}/{stem}.fbx", HOME, stem
    task.automated = task.replace_existing = True
    task.save = False
    task.factory, task.options = unreal.FbxFactory(), ui
    pm.TOOLS.import_asset_tasks([task])
    mesh = EAL.load_asset(asset) if EAL.does_asset_exist(asset) else None
    if not isinstance(mesh, unreal.SkeletalMesh if skeletal else unreal.StaticMesh):
        raise RuntimeError(f"{stem} was not imported")
    return mesh


def bodies(masters):
    for name, tone in CAST.items():
        own = {"face": child(f"MI_people_face_{name}", masters["skin"], textures={"Skin": picture(f"T_people_skin_{name}")}), "wear": child(f"MI_people_wear_{name}", masters["wear"], {"Skin": tone}),
               "eye": masters["eye"], "hair": masters["hair"]}
        mesh = model(f"SK_people_{name}", True)
        rows = []
        for entry in mesh.get_editor_property("materials"):
            slot = str(entry.get_editor_property("material_slot_name"))
            entry.set_editor_property("material_interface", own[slot.split(".")[0]])
            rows.append(entry)
        mesh.set_editor_property("materials", rows)
        tools = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
        made = tools.regenerate_lod(mesh, 4, True, False)
        box = mesh.get_bounds()
        pm.save(mesh)
        unreal.log(f"PWART PERSON {name} height {box.box_extent.z * 2:.1f} low {box.origin.z - box.box_extent.z:.1f} lods {made} {[tools.get_num_verts(mesh, i) for i in range(tools.get_lod_count(mesh))]} slots {[str(r.get_editor_property('material_slot_name')) for r in rows]}")
    mesh = model("SM_people_umbrella", False)
    mesh.set_material(0, child("MI_people_umbrella", masters["wear"]))
    pm.save(mesh)
    unreal.log(f"PWART UMBRELLA {mesh.get_bounding_box()}")


WAYS = ("Fwd", "Fwd_Right", "Right", "Bwd_Right", "Bwd", "Bwd_Left", "Left", "Fwd_Left")   # clockwise from above


def facts(clip):
    """(double steps, when the left foot is highest in the first of them, length of one)."""
    tools, space = unreal.AnimPoseExtensions, unreal.AnimPoseSpaces.WORLD
    long, n = unreal.AnimationLibrary.get_sequence_length(clip), 96
    rows = []
    for i in range(n + 1):
        pose = tools.get_anim_pose_at_time(clip, min(long * i / n, long - 1e-4), unreal.AnimPoseEvaluationOptions())
        rows.append([tools.get_bone_pose(pose, b, space).translation for b in ("root", "foot_l", "foot_r")])
    way = math.hypot(rows[-1][0].x - rows[0][0].x, rows[-1][0].y - rows[0][0].y)
    lift = [r[1].z - r[2].z for r in rows[:-1]]                      # left over right: one wave for each double step
    power = {k: abs(sum(v * complex(math.cos(2 * math.pi * k * i / n), -math.sin(2 * math.pi * k * i / n)) for i, v in enumerate(lift))) for k in (1, 2, 3)}
    k = max(power, key=power.get)
    wave = sum(v * complex(math.cos(2 * math.pi * k * i / n), -math.sin(2 * math.pi * k * i / n)) for i, v in enumerate(lift))
    top = (-math.atan2(wave.imag, wave.real) / (2 * math.pi)) % 1.0
    unreal.log(f"PWART CLIP {clip.get_name()} long {long:.2f} double steps {k} left up at {top:.2f} step {way / k:.0f} cm")
    return unreal.Vector(k, top, way / k)


def moves():
    path = f"{HOME}/DA_people_moves"
    data = EAL.load_asset(path) if EAL.does_asset_exist(path) else None
    if data is None:
        factory = unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class", unreal.PWPersonMoves)
        data = pm.TOOLS.create_asset("DA_people_moves", HOME, unreal.PWPersonMoves, factory)
    load = lambda n: EAL.load_asset(f"{MAN}/Anims/Unarmed/{n}")
    walk, jog = ([load(f"{g}/MF_Unarmed_{g}_{w}") for w in WAYS] for g in ("Walk", "Jog"))
    data.set_editor_properties(dict(stand=load("MM_Idle"), jump=load("Jump/MM_Jump"), fall=load("Jump/MM_Fall_Loop"), walk=walk, jog=jog, walk_facts=[facts(c) for c in walk], jog_facts=[facts(c) for c in jog]))
    pm.save(data)


try:
    picture("T_people_eye")
    picture("T_people_skin_student")
    MASTERS = dict(skin=material("M_people_skin", skin), wear=material("M_people_wear", wear, two_sided=True), eye=material("M_people_eye", eye), hair=material("M_people_hair", hair, two_sided=True))
    moves()
    bodies(MASTERS)
    unreal.log("PWART PEOPLE_OK")
except Exception:
    unreal.log_error("PWART PEOPLE_FAIL " + traceback.format_exc().replace("\n", " | ")[-1800:])
    raise
