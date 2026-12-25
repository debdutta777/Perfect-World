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

# Writing and brand names, which the kit rules forbid. Fractions of the texture, x to the right and y down.
#   ("clone", x0, y0, x1, y1, dx, dy)   covers the box with the clean paint found dx, dy away
#   ("fill", x0, y0, x1, y1)            grows the surroundings over the box
#   ("ink", x0, y0, x1, y1, size, sign) removes only strokes narrower than size pixels; sign 1 light, -1 dark, 0 both
#   ("line", x0, y0, x1, y1, half, size, sign)  the same along a slanted line of text, half its width
ERASE = {
    "electric_stove": [("fill", .660, .966, .670, .991)],
    "Television_01": [("fill", .373, .6935, .456, .7125), ("fill", .500, .742, .521, .828), ("ink", .8335, .053, .857, .1125, 41, -1),
                      ("fill", .73, .30, .80, .328), ("ink", .638, .732, .767, .824, 25, -1)],
    "television_02": [("fill", .271, .449, .2835, .521)],
    "vintage_electric_kettle": [("ink", .732, .186, .828, .2105, 21, -1)],
    "propane_tank": [("clone", .276, .50, .386, .582, 0, .09), ("clone", .408, .516, .456, .584, 0, .09)],
    "metal_toolbox": [("fill", .202, .057, .235, .082)],
    "plastic_crate_01": [("ink", .630, .288, .673, .382, 41, 1), ("ink", .645, .951, .736, .997, 41, 1)],
    "cardboard_box_01": [("line", .190, .3415, .318, .218, .012, 21, -1), ("line", .2655, .3124, .3935, .189, .012, 21, -1),
                         ("line", .253, .448, .3595, .353, .012, 21, -1)],
    "power_box_01": [("clone", .493, .507, .615, .541, 0, -.04), ("clone", .084, .5165, .168, .602, .1, 0),
                     ("ink", .4185, .619, .4775, .682, 31, -1)],
    "utility_box_01": [("clone", .268, .554, .323, .5815, .055, 0), ("clone", .6925, .549, .748, .5748, -.055, 0),
                       ("clone", .373, .880, .449, .959, -.085, 0)],
    "utility_box_02": [("clone", .408, .681, .472, .743, .1, 0), ("clone", .709, .6375, .7305, .6845, 0, .048),
                       ("clone", .3402, .9325, .362, .979, 0, -.05)],
    "water_manhole_cover": [("fill", .070, .195, .130, .345), ("fill", .485, .195, .550, .345)],
    "wall_clock": [("clone", .246, .597, .300, .646, .06, 0)],
    "vintage_telephone_wall_clock": [("line", .2239, .1794, .2417, .2202, .011, 21, -1), ("line", .1841, .2069, .1963, .2355, .009, 21, -1)],
    "binder_notebook": [("clone", .186, .270, .263, .347, 0, -.085)],
    "wooden_crate_02": [("ink", .02, .72, .145, .84, 41, -1), ("ink", .235, .73, .365, .85, 41, -1)],
    "book_encyclopedia_set_01_cover": [("ink", .585, .027, 1, .097, 31, 1), ("ink", .585, .106, 1, .1235, 31, 1),
                                       ("ink", .585, .1305, 1, .1405, 31, 1)],
}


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


def erase(material, bc, orm, n):
    """Takes writing off all three maps, so no letter is left behind in the relief or the gloss."""
    h, w = bc.shape[:2]
    maps = [np.clip(np.round(m * 255), 0, 255).astype(np.uint8) for m in (bc, orm, n)]
    for how, x0, y0, x1, y1, *more in ERASE.get(material, []):
        area = np.zeros((h, w), np.uint8)
        a, b = (int(x0 * w), int(y0 * h)), (int(x1 * w) - 1, int(y1 * h) - 1)
        if how == "line":
            half, *more = more
            cv2.line(area, a, b, 255, int(half * 2 * w))
        else:
            cv2.rectangle(area, a, b, 255, -1)
        if how == "clone":
            soft = cv2.GaussianBlur(cv2.erode(area, np.ones((5, 5), np.uint8)), (0, 0), 1.5)[..., None] / 255.0
            shift = np.float32([[1, 0, -more[0] * w], [0, 1, -more[1] * h]])
            for i, m in enumerate(maps):
                moved = cv2.warpAffine(m, shift, (w, h)).astype(np.float32)
                if i == 0:  # match the paint around the box, which may be a little lighter or darker
                    rim = (cv2.dilate(area, np.ones((25, 25), np.uint8)) > 0) & (area == 0)
                    moved += np.clip(np.median(m[rim], 0) - np.median(moved[area > 0], 0), -20, 20)
                maps[i] = np.clip(m * (1 - soft) + moved * soft, 0, 255).astype(np.uint8)
            continue
        if how != "fill":
            size, sign = more
            grey = cv2.cvtColor(maps[0], cv2.COLOR_RGB2GRAY)
            step = grey.astype(np.int16) - cv2.medianBlur(grey, size)
            step = np.abs(step) if sign == 0 else step * sign
            area = cv2.dilate(((step > 9) & (area > 0)).astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
        maps = [cv2.inpaint(m, area, 4, cv2.INPAINT_TELEA) for m in maps]
    return [m.astype(np.float32) / 255 for m in maps]


def pack(job):
    name, spec, out = job
    cv2.setNumThreads(1)
    read = lambda p: cv2.cvtColor(cv2.imread(p, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    bc, orm, n = read(spec["bc"]), read(spec["orm"]), read(spec["n"])
    if spec["material"] in ERASE:
        bc, orm, n = erase(spec["material"], bc, orm, n)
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
    with open(a.rows + ".part", "w", encoding="utf-8", newline="\n") as handle:  # other tools read this file at any moment
        handle.write('{\n "about": "Texture sets of the scanned props, written by textures/pack_props.py. Mesh UV 0..1. masked: BC alpha is '
                     'opacity. two_sided: thin leaves seen from both sides. foliage: light passes through.",\n "surfaces": [\n')
        handle.write(",\n".join("  " + json.dumps(r) for r in rows) + "\n ]\n}\n")
    os.replace(a.rows + ".part", a.rows)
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
