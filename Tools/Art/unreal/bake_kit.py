"""Bakes surfaces and mesh families into /Game/PW, then reopens every mesh and checks it against its Blender listing.

Started by Scripts/pipeline/import_art.ps1: surfaces in a commandlet, meshes in the full editor without a renderer. Safe to stop and to run again: each finished asset is written to a
state file with the hash of its sources, and only what is missing, changed or damaged is made again. Settings are in the environment:
  PW_ART     Tools/Art folder            PW_TEX  packed textures          PW_FBX  folder with one subfolder for each family
  PW_STAGE   comma list of: surfaces, meshes, verify    (default: all). "surfaces" compiles shaders and needs -AllowCommandletRendering
  PW_FAMILY  comma list of subfolders of PW_FBX         (default: all)
  PW_SURFACES "all" for every row of every table; the default is what the chosen families and the test scene use, and
             always every surface of the game's own boxes
  PW_FORCE   1 makes everything again                   PW_REPORT  where to write the JSON report
A problem is logged as "PWART ..." at error level and listed in the report; the last line is BAKE_OK, BAKE_BAD or BAKE_FAIL.
"""
import os
import sys
import time
import traceback

import unreal

ART, TEX, FBX = os.environ["PW_ART"], os.environ["PW_TEX"], os.environ["PW_FBX"]
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ART, "unreal"))
import pw_materials as pm  # noqa: E402
import pw_meshes as pk  # noqa: E402
import pw_plan as plan  # noqa: E402
import pw_scene  # noqa: E402

SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
STATE = plan.State(os.path.join(SAVED, "PWArt", "bake_state.json"), CONTENT)
FORCE = os.environ.get("PW_FORCE") == "1"
DEFAULT_SET, NOISE_SET = "limewash_aged", "weather_noise"
MASTER_SOURCES = [os.path.join(ART, "unreal", n) for n in ("pw_materials.py", "pw_shaders.py")]


def chosen(name, everything):
    asked = [x.strip() for x in os.environ.get(name, "").split(",") if x.strip()]
    unknown = [x for x in asked if x not in everything]
    if unknown:
        raise RuntimeError(f"{name}: unknown {unknown}; known {everything}")
    return asked or everything


def fresh(asset, mark):
    return not FORCE and STATE.current(asset, mark)


class Tidy:
    """Gives memory back after every few assets: a commandlet never collects by itself."""

    def __init__(self, every):
        self.every, self.count = every, 0

    def step(self):
        self.count += 1
        if self.count % self.every == 0:
            unreal.SystemLibrary.collect_garbage()


def wanted_surfaces(rows, folders):
    if os.environ.get("PW_SURFACES") == "all":
        return sorted(rows), []
    ids = plan.box_surfaces(ART)  # the test level is dressed with these too
    for family in folders:
        for row in plan.manifest(FBX, family).values():
            ids |= set(row["surfaces"])
    if "northfacade" in folders:
        ids |= {p["skin"] for p in pw_scene.placements(FBX) if p["skin"]}
    return sorted(ids & set(rows)), [f"surface {i} is in no table" for i in sorted(ids - set(rows))]


def bake_surfaces(folders):
    rows, tidy = plan.surface_rows(ART), Tidy(9)
    ids, problems = wanted_surfaces(rows, folders)
    plans = {i: plan.surface_plan(rows[i], TEX)[0] for i in ids}
    problems += [f"surface {i}: {wrong}" for i in ids for wrong in [plan.mask_problem(rows[i], TEX)] if wrong]

    def maps(name):
        out = {}
        for path, suffix in zip(plan.texture_files(TEX, name), plan.MAPS):
            stem = os.path.splitext(os.path.basename(path))[0]
            asset = f"{plan.ROOT}/Textures/{stem}"
            mark = plan.stamp("texture", plan.file_hash(path), plan.MAX_TEXTURE)
            if suffix == "ORMH":  # its roughness mips are made from the normal map
                mark = plan.stamp("rough mips", mark, plan.file_hash(plan.texture_files(TEX, name)[1]))
            if not fresh(asset, mark):
                pm.import_texture(path, f"{plan.ROOT}/Textures", out.get("N") if suffix == "ORMH" else None)
                STATE.finish(asset, mark)
                tidy.step()
            out[suffix] = asset
        return out

    def load(paths):
        return {suffix: unreal.EditorAssetLibrary.load_asset(path) for suffix, path in paths.items()}

    # The masters come first: a wrong name or a shader error then shows in minutes, not after all textures.
    master_mark = plan.stamp("master", [plan.file_hash(p) for p in MASTER_SOURCES])
    start, noise = maps(DEFAULT_SET), maps(NOISE_SET)
    masters = {}
    for name in sorted({p["master"] for p in plans.values()} | set(plan.SCALARS)):
        asset = f"{plan.ROOT}/Materials/{name}"
        if not fresh(asset, master_mark):
            pm.build_master(name, load(start), load(noise)["ORMH"])
            STATE.finish(asset, master_mark)
        masters[name] = asset
    pm.log("MASTERS ready", len(masters))
    made = 0
    sets = {name: maps(name) for name in sorted({p["set"] for p in plans.values() if p["set"]})}
    pm.log("TEXTURES ready", len(sets), "sets")
    for ident in ids:
        asset, mark = f"{plan.ROOT}/Surfaces/MI_{ident}", plan.stamp("surface", plans[ident])
        if fresh(asset, mark):
            continue
        pm.build_instance(ident, plans[ident], unreal.EditorAssetLibrary.load_asset(masters[plans[ident]["master"]]),
                          load(sets[plans[ident]["set"]]) if plans[ident]["set"] else {})
        STATE.finish(asset, mark)
        made += 1
        tidy.step()
    boxes = plan.box_surfaces(ART)
    gone = sorted(i for i in boxes if not unreal.EditorAssetLibrary.does_asset_exist(f"{plan.ROOT}/Surfaces/MI_{i}"))
    problems += [f"box surface {i} was not made: the game would mix textured and painted boxes" for i in gone]
    pm.log("SURFACES", len(ids), "wanted,", made, "made; of the game's box surfaces", len(boxes) - len(gone), "of", len(boxes), "are there")
    return problems


def bake_meshes(family, timing):
    listed, problems = plan.manifest(FBX, family), []
    made, tidy = 0, Tidy(8)
    for stem, path in plan.fbx_files(FBX, family).items():
        row = listed.get(stem)
        if row is None:
            problems.append(f"{stem}: no row in the kit_*.json listings, so it is not imported")
            continue
        asset, mark = f"{pk.KIT}/{stem}", plan.stamp("mesh", plan.file_hash(path), plan.mesh_plan(row), row["slots"], row["min_cm"], row["max_cm"])
        if fresh(asset, mark):
            continue
        began = time.time()
        found = pk.import_mesh(path, row)
        problems += found
        if not found:
            STATE.finish(asset, mark)
        timing[stem] = round(time.time() - began, 1)
        made += 1
        tidy.step()
    pm.log("FAMILY", family, len(listed), "listed,", made, "imported,", len(problems), "problems")
    return problems


def verify(family):
    listed, problems = plan.manifest(FBX, family), []
    rows, tidy = [], Tidy(20)
    for stem, path in plan.fbx_files(FBX, family).items():
        asset = f"{pk.KIT}/{stem}"
        mesh = unreal.EditorAssetLibrary.load_asset(asset) if unreal.EditorAssetLibrary.does_asset_exist(asset) else None
        if not isinstance(mesh, unreal.StaticMesh):
            problems.append(f"{stem}: not in the project")
        elif stem in listed:
            facts, found = pk.check_mesh(mesh, path, listed[stem])
            rows.append(dict(facts, family=family, bytes=os.path.getsize(STATE.file(asset))))
            problems += found
        tidy.step()
    return rows, problems


def main():
    started, timing, meshes, problems = time.time(), {}, [], []
    stages = chosen("PW_STAGE", ["surfaces", "meshes", "verify"])
    folders = chosen("PW_FAMILY", plan.families(FBX))
    # The mesh stages run in the full editor, which builds meshes in the background; a mesh must be whole before it is checked and saved.
    unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
    if "surfaces" in stages:
        problems += bake_surfaces(folders)
    for family in folders if "meshes" in stages else ():
        problems += bake_meshes(family, timing)
        unreal.SystemLibrary.collect_garbage()
    for family in folders if "verify" in stages else ():
        rows, found = verify(family)
        meshes += rows
        problems += found
    problems = list(dict.fromkeys(problems))
    report = dict(stages=stages, families=folders, seconds=round(time.time() - started), meshes=meshes, import_seconds=timing, problems=problems,
                  notes=sorted({f"{i}: {n}" for i, r in plan.surface_rows(ART).items() for n in plan.surface_plan(r, TEX)[1]}) if "surfaces" in stages else [])
    if os.environ.get("PW_REPORT"):
        plan.write_json(os.environ["PW_REPORT"], report)
    for line in problems:
        unreal.log_error("PWART " + line)
    pm.log("BAKE_BAD" if problems else "BAKE_OK", len(meshes), "meshes checked,", len(problems), "problems,", report["seconds"], "s")


try:
    main()
except Exception:
    plan.write_failure(os.environ.get("PW_REPORT"), traceback.format_exc())  # tells a script error from a crash, which leaves no report
    unreal.log_error("PWART BAKE_FAIL " + traceback.format_exc().replace("\n", " | ")[-1800:])
    raise
