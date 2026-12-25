"""Bakes surfaces and mesh families into /Game/PW, then reopens every mesh and checks it against its Blender manifest.

Runs in a commandlet. Settings come from the environment, so that a long bake can be split and resumed:
  PW_ART    Tools/Art folder            PW_TEX  packed textures          PW_FBX  folder with one subfolder per family
  PW_STAGE  comma list of: surfaces, meshes, verify   (default: all)
  PW_FAMILY comma list of subfolders of PW_FBX        (default: all; "." is the top folder)
  PW_REPORT where to write the JSON report
A problem is logged as "PWART ..." at error level and listed in the report; the last line is BAKE_OK or BAKE_BAD.
"""
import hashlib
import importlib
import json
import os
import sys
import time
import traceback

import unreal

ART = os.environ["PW_ART"]
sys.path.insert(0, os.path.join(ART, "unreal"))
import pw_materials as pm  # noqa: E402
import pw_meshes as pk  # noqa: E402

importlib.reload(pm)
importlib.reload(pk)

TEX, FBX = os.environ["PW_TEX"], os.environ["PW_FBX"]
EAL = unreal.EditorAssetLibrary
KIT = f"{pm.ROOT}/Kit"
TOLERANCE_CM = 0.6


def chosen(name, everything):
    asked = [x.strip() for x in os.environ.get(name, "").split(",") if x.strip()]
    unknown = [x for x in asked if x not in everything]
    if unknown:
        raise RuntimeError(f"{name}: unknown {unknown}; known {everything}")
    return asked or everything


def families():
    found = ["."] if any(f.lower().endswith(".fbx") for f in os.listdir(FBX)) else []
    return found + sorted(d for d in os.listdir(FBX) if os.path.isdir(os.path.join(FBX, d)))


def fbx_files(family):
    folder = os.path.join(FBX, family)
    return [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.lower().endswith(".fbx")]


def manifest(family):
    """asset -> row. Several listings may name one asset; the newest listing wins."""
    folder, rows = os.path.join(FBX, family), {}
    listings = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".json")]
    for path in sorted(listings, key=os.path.getmtime):
        with open(path, encoding="utf-8") as handle:
            for row in json.load(handle):
                rows[row["asset"]] = row
    return rows


def use_fbx_importer():
    """UE 5.8 may route FBX through Interchange, which ignores FbxImportUI. Choose the importer whose options we set."""
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")


def bake_surfaces():
    rows = pm.load_rows(os.path.join(ART, "surfaces.json"))
    textures = pm.import_textures(TEX)
    wanted = {r["set"] for r in rows if r.get("set")}
    absent = sorted(wanted - set(textures))
    if absent:
        raise RuntimeError(f"texture sets not packed: {absent}")
    master = pm.build_surface_master(textures["limewash_aged"], textures["cement_render"]["ORMH"])
    pm.build_instances(rows, textures, master, TEX)
    pm.build_simple_instances(rows)
    pm.build_prop_instances(rows, textures)
    return [f"surface {r['id']} was not made" for r in rows if not EAL.does_asset_exist(f"{pm.ROOT}/Surfaces/MI_{r['id']}")]


def bounds_problem(box, row):
    """Blender's +Y becomes Unreal's -Y, so the expected Y range is mirrored. A mesh that matches only unmirrored is named as such."""
    got = [(getattr(box.min, a), getattr(box.max, a)) for a in "xyz"]
    low, high = row["min_cm"], row["max_cm"]
    plain = list(zip(low, high))
    turned = [plain[0], (-high[1], -low[1]), plain[2]]

    def off(want):
        return max(max(abs(g[0] - w[0]), abs(g[1] - w[1])) for g, w in zip(got, want))

    if off(turned) <= TOLERANCE_CM:
        return None
    if off(plain) <= TOLERANCE_CM:
        return "Y is not mirrored as expected: its front faces the wrong way"
    return f"bounds {[[round(v, 1) for v in g] for g in got]} differ from {[[round(v, 1) for v in w] for w in turned]}"


def verify(family):
    problems, rows, listed = [], [], manifest(family)
    for path in fbx_files(family):
        stem = os.path.splitext(os.path.basename(path))[0]
        mesh = EAL.load_asset(f"{KIT}/{stem}")
        if not isinstance(mesh, unreal.StaticMesh):
            problems.append(f"{stem}: not in the project")
            continue
        source = mesh.get_editor_property("asset_import_data")
        if not isinstance(source, unreal.FbxStaticMeshImportData):
            problems.append(f"{stem}: imported by {type(source).__name__}, not by the FBX importer")
        slots, translucent = [], False
        for entry in mesh.get_editor_property("static_materials"):
            slot = str(entry.get_editor_property("material_slot_name"))
            material = entry.get_editor_property("material_interface")
            slots.append(slot)
            if material is None or material.get_name() != f"MI_{slot}":
                problems.append(f"{stem}: slot {slot} shows {material.get_name() if material else 'nothing'}")
            else:
                translucent |= material.get_base_material().get_editor_property("blend_mode") == unreal.BlendMode.BLEND_TRANSLUCENT
        nanite = bool(mesh.get_editor_property("nanite_settings").get_editor_property("enabled"))
        if nanite == translucent:
            problems.append(f"{stem}: Nanite is {nanite} although translucent is {translucent}")
        row = listed.get(stem)
        if row is None:
            problems.append(f"{stem}: no manifest row, so its size is unchecked")
        else:
            wrong = bounds_problem(mesh.get_bounding_box(), row)
            if wrong:
                problems.append(f"{stem}: {wrong}")
            if set(slots) != set(row["slots"]):
                problems.append(f"{stem}: slots {slots} differ from {row['slots']}")
        rows.append(dict(asset=stem, family=family, slots=slots, nanite=nanite, triangles=mesh.get_num_triangles(0)))
    return rows, problems


def source_stamp(folders):
    """One hash over every script, table and FBX used, so that a package can tell which sources its art came from."""
    total = hashlib.sha256()
    paths = [p for f in folders for p in fbx_files(f)]
    for root, _, names in os.walk(ART):
        paths += [os.path.join(root, n) for n in names if n.endswith((".py", ".json"))]
    for path in sorted(paths):
        with open(path, "rb") as handle:
            total.update(os.path.basename(path).encode() + hashlib.sha256(handle.read()).digest())
    return total.hexdigest()


def main():
    started = time.time()
    stages = chosen("PW_STAGE", ["surfaces", "meshes", "verify"])
    folders = chosen("PW_FAMILY", families())
    stems = [os.path.basename(p).lower() for f in folders for p in fbx_files(f)]
    twice = sorted({s for s in stems if stems.count(s) > 1})
    problems = [f"{s}: exported by two families" for s in twice]
    meshes = []
    if "surfaces" in stages:
        problems += bake_surfaces()
        pm.log("SURFACES", round(time.time() - started), "s")
    if "meshes" in stages:
        use_fbx_importer()
        for family in folders:
            _, found = pk.import_kit(os.path.join(FBX, family), KIT)
            problems += found
            unreal.SystemLibrary.collect_garbage()
            pm.log("FAMILY", family, "at", round(time.time() - started), "s")
    if "verify" in stages:
        for family in folders:
            rows, found = verify(family)
            meshes += rows
            problems += found
    problems = list(dict.fromkeys(problems))
    report = dict(stages=stages, families=folders, seconds=round(time.time() - started), stamp=source_stamp(folders),
                  meshes=meshes, problems=problems)
    path = os.environ.get("PW_REPORT")
    if path:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=1)
    for line in problems:
        unreal.log_error("PWART " + line)
    pm.log("BAKE_BAD" if problems else "BAKE_OK", len(meshes), "meshes,", len(problems), "problems,", report["seconds"], "s")


try:
    main()
except Exception:
    unreal.log_error("PWART BAKE_FAIL " + traceback.format_exc().replace("\n", " | ")[:1800])
    raise
