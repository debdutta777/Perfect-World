r"""Packs the textures of downloaded glTF props (Poly Haven, CC0) for Unreal, and describes them for the material step.

    D:\Tools\venvs\render\Scripts\python.exe -I Tools/Art/textures/pack_props.py ^
        --src D:\PWWork\cc0\polyhaven\models --out D:\PWWork\artlab\tex --rows Tools/Art/surfaces_scan.json

One texture set per material that kit_scanned.py keeps; `prop_name` below and the function of the same name there must
agree. Files:

  T_prop_<id>_BC.png    base colour (sRGB); alpha is OPACITY for masked sets (leaves, crate slots) and 1 for the rest.
                        This differs from the surface sets, where alpha is the tint mask.
  T_prop_<id>_N.png     normal, turned from OpenGL to DirectX (green flipped)
  T_prop_<id>_ORMH.png  R ambient occlusion, G roughness, B metallic, A unused (1)
  T_prop_<id>.json      mean_linear of the opaque part; written last, so a set that has it is finished

The glTF downloads carry no opacity map. Leaves were photographed on black, so opacity is keyed from brightness inside the
leaf outlines the mesh itself uses; the fern is keyed from its roughness map. Colour is then grown outwards from every
leaf edge, so smaller mip levels do not fringe black.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import glob
import json
import os
import re
import sys
import time

import cv2
import numpy as np

SKIP_MODELS = {"ornate_war_hammer", "kite_shield"}
SKIP_MATERIALS = re.compile(r"graffiti|_glass$|_bulb$|_light$", re.I)  # removed, or drawn with a lamp surface
# Material -> how its opacity is found. Shrub meshes follow the leaf outline closely enough to need none.
MASKED = {"jacaranda_tree_leaves": "black", "island_tree_02_leaves": "black", "tree_small_02_leaves": "black",
          "potted_plant_01_leaves": "black", "potted_plant_02_leaves": "black", "weed_plant_02": "black",
          "nettle_plant": "black", "grass_medium_01": "black", "fern_02": "rough", "plastic_crate_02": "slots"}
FOLIAGE = set(MASKED) - {"plastic_crate_02"} | {"shrub_02", "shrub_03"}


def prop_name(model, material, materials):
    """The slot and texture id of a material: the model's id when it has one real material, else the material's name."""
    kept = {m for m in materials if not SKIP_MATERIALS.search(m)}
    name = model if len(kept) == 1 else material
    return "prop_" + re.sub(r"[^a-z0-9_]", "_", name.lower())


def materials_of(path):
    with open(path, encoding="utf-8") as handle:
        doc = json.load(handle)

    def image(slot):
        if slot is None:
            return None
        uri = doc["images"][doc["textures"][slot["index"]]["source"]]["uri"]
        full = os.path.normpath(os.path.join(os.path.dirname(path), uri))
        if not full.startswith(os.path.normpath(os.path.dirname(path)) + os.sep):  # downloaded file: stay in its folder
            raise RuntimeError(f"{path}: texture outside the model folder: {uri}")
        return full
    names = [m["name"] for m in doc["materials"]]
    done = set()
    for m in doc["materials"]:
        if SKIP_MATERIALS.search(m["name"]) or m["name"] in done:
            continue
        done.add(m["name"])
        pbr = m["pbrMetallicRoughness"]
        yield dict(material=m["name"], bc=image(pbr.get("baseColorTexture")), orm=image(pbr.get("metallicRoughnessTexture")),
                   n=image(m.get("normalTexture")), factor=pbr.get("baseColorFactor", [1, 1, 1, 1])[:3],
                   metal=pbr.get("metallicFactor", 1), names=names)


def opacity(how, bc, orm):
    if how == "rough":
        return 1 - np.clip((orm[..., 1] - 0.72) / 0.16, 0, 1)
    top = cv2.GaussianBlur(bc.max(2), (0, 0), 0.7)
    lo, hi = (0.10, 0.22) if how == "slots" else (0.055, 0.14)
    return np.clip((top - lo) / (hi - lo), 0, 1)


def grow_colour(bc, alpha):
    """Every transparent pixel takes the colour of the nearest solid one."""
    hole = (alpha < 0.75).astype(np.uint8)
    _, label = cv2.distanceTransformWithLabels(hole, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(hole == 0)
    lut = np.zeros((label.max() + 1, 3), np.float32)
    lut[label[ys, xs]] = bc[ys, xs]
    return np.where(hole[..., None] > 0, lut[label], bc)


def pack(job):
    name, spec, out = job
    cv2.setNumThreads(1)
    read = lambda p: cv2.cvtColor(cv2.imread(p, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    bc, orm, n = read(spec["bc"]), read(spec["orm"]), read(spec["n"])
    if "_rough" in os.path.basename(spec["orm"]):  # a grey roughness map: no occlusion was baked
        orm = np.dstack([np.ones_like(orm[..., 0]), orm[..., 1], np.zeros_like(orm[..., 0])])
    if spec["metal"] == 0:
        orm[..., 2] = 0
    if spec["factor"] != [1, 1, 1]:
        bc = (bc ** 2.2 * np.float32(spec["factor"])) ** (1 / 2.2)
    alpha = np.ones(bc.shape[:2], np.float32)
    how = MASKED.get(spec["material"])
    if how:
        alpha = opacity(how, read(spec["bc"]), orm)
        bc = grow_colour(bc, alpha)
    n[..., 1] = 1 - n[..., 1]
    to8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
    stem = os.path.join(out, f"T_{name}")
    files = {"BC": np.dstack([to8(bc[..., ::-1]), to8(alpha)]), "N": to8(n[..., ::-1]),
             "ORMH": np.dstack([to8(orm[..., 2]), to8(orm[..., 1]), to8(orm[..., 0]), np.full(alpha.shape, 255, np.uint8)])}
    for suffix, image in files.items():
        part = f"{stem}_{suffix}.part.png"
        if not cv2.imwrite(part, image, [cv2.IMWRITE_PNG_COMPRESSION, 3]):
            raise RuntimeError(f"cannot write {part}")
        os.replace(part, f"{stem}_{suffix}.png")
    solid = alpha[::4, ::4] > 0.5
    mean = (bc[::4, ::4] ** 2.2)[solid].mean(0)
    with open(stem + ".json", "w", encoding="utf-8") as handle:
        json.dump(dict(tile_m=1.0, mean_linear=[round(float(c), 4) for c in mean]), handle)
    return name, float(alpha.mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rows", required=True)
    ap.add_argument("--jobs", type=int, default=5)
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jobs, rows = [], []
    for model in sorted(os.listdir(a.src), key=str.lower):
        found = glob.glob(os.path.join(a.src, model, "*.gltf"))
        if model in SKIP_MODELS or len(found) != 1:
            continue
        for spec in materials_of(found[0]):
            name = prop_name(model, spec["material"], spec["names"])
            row = dict(id=name, kind="prop", set=name, tile_m=1.0)
            if spec["material"] in MASKED:
                row.update(masked=True, two_sided=True)
            elif spec["material"] in FOLIAGE:
                row.update(two_sided=True)
            if spec["material"] in FOLIAGE:
                row.update(foliage=True)
            rows.append(row)
            finished = os.path.exists(os.path.join(a.out, f"T_{name}.json"))
            if (a.force or not finished) and (not a.only or name in a.only.split(",")):
                jobs.append((name, spec, a.out))
    with open(a.rows, "w", encoding="utf-8", newline="\n") as handle:
        handle.write('{\n "about": "Texture sets of the scanned props, written by textures/pack_props.py. Mesh UV 0..1. masked: BC alpha is '
                     'opacity. two_sided: thin leaves seen from both sides. foliage: light passes through.",\n "surfaces": [\n')
        handle.write(",\n".join("  " + json.dumps(r) for r in rows) + "\n ]\n}\n")
    print(f"{len(rows)} rows, {len(jobs)} sets to pack", flush=True)
    failed, started = 0, time.time()
    with cf.ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for job in cf.as_completed([pool.submit(pack, j) for j in jobs]):
            try:
                name, share = job.result()
                if share < 0.999:
                    print(f"{name}: {share * 100:.0f}% opaque", flush=True)
            except Exception as error:
                failed += 1
                print("PROBLEM", error, flush=True)
    print(f"done in {time.time() - started:.0f} s, {failed} failed", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
