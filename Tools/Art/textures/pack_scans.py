r"""Turns downloaded Poly Haven texture sets (CC0) into the packed files the Unreal import step understands.

    D:\Tools\venvs\render\Scripts\python.exe -I Tools/Art/textures/pack_scans.py ^
        --src D:\PWWork\cc0\polyhaven\textures --out D:\PWWork\artlab\tex [--only id,id] [--force] [--jobs 6]

For each set it writes, exactly like pw_surfaces.py does for the procedural ones:

  T_scan_<id>_BC.png    base colour (sRGB); alpha is the tint mask (1 = paint that may change colour, 0 = rust, brick,
                        bare wood, dirt, moss: keeps its own colour)
  T_scan_<id>_N.png     tangent-space normal, DirectX convention
  T_scan_<id>_ORMH.png  linear: R ambient occlusion, G roughness, B metallic, A height (1st..99th percentile = 0..1)
  T_scan_<id>.json      tile_m (real width of one tile) and mean_linear of the tintable part. Written last: a set with
                        a json newer than its sources is finished and is skipped.

The sources are untrusted downloads: run with -I, and nothing here ever writes beside them.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import glob
import json
import os
import sys
import time

import cv2
import numpy as np

# id: (tile_m, output size, tint mask, options)
#   tile_m  measured from things of known size in the scan: brick courses 7.5 cm, shutter slats 7.5 cm, corrugations
#           7.6 cm, floor tiles 20 or 30 cm, fallen leaves 3-4 cm, thread counts.
#   mask    "all" / "none", or a list of paint colours (sRGB); anything unlike them keeps its own colour
#   near/far  Lab distance where the mask starts to fall and where it reaches 0
#   bare    colours of what shows where paint is gone; a pixel closer to one of these than to the paint is left alone
#   calm    0..1: how much hue noise inside the paint is removed, so another tint does not turn blotchy
#   turn    True turns the set a quarter, for wood scanned with its grain across: the kit wants grain along V
WALL, REST = 4096, 2048
SETS = {
    "yellow_plaster": (3.0, WALL, [(150, 130, 78), (120, 105, 66)], dict(near=16, far=30, calm=0.6, light=0.8, bare=[(92, 92, 78)])),
    "red_plaster_weathered": (3.0, WALL, [(160, 92, 82), (168, 116, 98)], dict(near=16, far=30, calm=0.7)),
    "blue_plaster_weathered": (3.0, WALL, [(112, 166, 165), (128, 168, 166)], dict(near=26, far=44, calm=0.75, light=0.9)),
    "peeling_painted_wall": (2.4, WALL, [(160, 104, 92)], dict(near=14, far=26, calm=0.5, bare=[(150, 135, 115), (112, 102, 92), (128, 116, 100)])),
    "damaged_plaster": (2.2, WALL, [(172, 162, 148), (140, 136, 126)], dict(near=16, far=30, calm=0.5, bare=[(140, 85, 60), (122, 92, 74), (96, 66, 50)])),
    "worn_plaster_wall": (3.0, WALL, [(140, 134, 118), (116, 112, 98)], dict(near=16, far=30, calm=0.5, light=0.9, bare=[(95, 82, 64), (120, 102, 76), (72, 66, 56)])),
    "worn_mossy_plasterwall": (2.5, WALL, [(156, 150, 142), (128, 122, 114)], dict(near=14, far=28, calm=0.4, light=0.8, bare=[(100, 100, 66), (84, 80, 68), (62, 60, 50)])),
    "white_plaster_rough_01": (2.0, REST, "all", dict(calm=0.5)),
    "plastered_wall_04": (2.5, REST, "all", dict(calm=0.8)),
    "plaster_brick_01": (3.0, WALL, "none", {}),
    "red_brick_plaster_patch_02": (1.8, WALL, "none", {}),
    "brick_wall_006": (3.0, REST, "none", {}),
    "concrete_wall_004": (0.8, REST, "all", {}),
    "concrete_floor_worn_001": (2.0, REST, "all", dict(calm=0.5)),
    "dirty_concrete": (2.0, REST, [(150, 148, 138), (170, 168, 160)], dict(near=14, far=28, light=0.8, bare=[(105, 95, 80), (80, 70, 58)])),
    "asphalt_04": (3.0, WALL, "all", {}),
    "worn_asphalt": (2.5, WALL, "all", {}),
    "concrete_pavement_02": (1.8, REST, "all", {}),
    "pavement_03": (2.0, REST, "all", {}),
    "floor_pattern_01": (1.6, REST, "all", {}),
    "floor_pattern_02": (2.0, REST, "all", {}),
    "brown_mud_leaves_01": (2.0, REST, "none", {}),
    "dirt_floor": (2.0, REST, "all", {}),
    "corrugated_iron_02": (2.2, REST, "all", {}),
    "painted_metal_shutter": (2.3, WALL, [(130, 133, 137)], dict(near=14, far=26, light=0.25, calm=0.6)),
    "rusty_metal_shutter": (2.25, WALL, [(150, 135, 114)], dict(near=12, far=24, light=0.3, calm=0.5, bare=[(130, 80, 40)])),
    "rusty_painted_metal": (1.5, REST, [(142, 72, 52), (120, 60, 45)], dict(near=12, far=24, calm=0.4, bare=[(52, 42, 38), (82, 52, 42)])),
    "green_metal_rust": (1.0, REST, [(62, 78, 50), (76, 92, 62)], dict(near=12, far=24, calm=0.5)),
    "rusty_metal_02": (1.0, REST, [(180, 182, 172)], dict(near=14, far=30)),
    "metal_plate": (0.7, REST, "none", {}),
    "distressed_painted_planks": (1.4, REST, [(126, 126, 110)], dict(near=12, far=22, calm=0.5)),
    "wood_peeling_paint_weathered": (0.8, REST, [(44, 60, 68), (62, 72, 74)], dict(near=10, far=20, turn=True, calm=0.5)),
    "dark_wood": (1.0, REST, "all", dict(turn=True, calm=0.3)),
    "kitchen_wood": (0.8, REST, "all", {}),
    "oak_veneer_01": (1.2, REST, "all", {}),
    "plywood": (1.2, REST, "all", dict(turn=True)),
    "dirty_tiles": (2.0, REST, "none", {}),
    "floor_tiles_06": (1.2, REST, "none", {}),
    "granite_tile": (1.5, REST, "all", {}),
    "cotton_jersey": (0.25, REST, "all", dict(calm=0.8)),
    "rough_linen": (0.25, REST, "all", dict(calm=0.8)),
    "hessian_230": (0.40, REST, "all", {}),
    "denim_fabric": (0.38, REST, "all", {}),
    "bark_brown_02": (1.0, REST, "none", {}),
}


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def read(folder, kind, size):
    """One map as a square float image, RGB or single channel, 0..1. Sources are not always square or single channel."""
    found = [p for p in glob.glob(os.path.join(folder, f"*_{kind}_*")) if p.lower().endswith((".jpg", ".png"))]
    if len(found) != 1:
        raise RuntimeError(f"{folder}: expected one '{kind}' map, found {len(found)}")
    im = cv2.imread(found[0], cv2.IMREAD_UNCHANGED if kind == "disp" else cv2.IMREAD_COLOR)
    if im is None:
        raise RuntimeError(f"cannot read {found[0]}")
    top = 65535.0 if im.dtype == np.uint16 else 255.0
    if im.shape[0] != size or im.shape[1] != size:
        im = cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA if im.shape[0] > size else cv2.INTER_CUBIC)
    if kind == "disp":
        im = im if im.ndim == 2 else im[..., 1]
        return im.astype(np.float32) / top
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / top


def tint_mask(rgb, colours, near, far, light=0.55, bare=(), soft=3.0):
    """1 where a pixel looks like one of the paint colours. Lightness counts less than hue: shade is not damage."""
    size = rgb.shape[0]
    small = cv2.resize(rgb, (2048, 2048), interpolation=cv2.INTER_AREA) if size > 2048 else rgb  # paint edges are soft anyway
    lab = cv2.cvtColor(cv2.GaussianBlur(small, (0, 0), 0.8), cv2.COLOR_RGB2LAB)

    def nearest(refs):
        best = None
        for c in refs:
            ref = cv2.cvtColor(np.float32([[c]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]
            d = (lab[..., 0] - ref[0]) * light
            d = np.sqrt(d * d + (lab[..., 1] - ref[1]) ** 2 + (lab[..., 2] - ref[2]) ** 2)
            best = d if best is None else np.minimum(best, d)
        return best
    paint = nearest(colours)
    mask = 1 - smooth(near, far, paint)
    if bare:
        mask = mask * smooth(-soft, soft, nearest(bare) - paint)
    return cv2.resize(mask, (size, size), interpolation=cv2.INTER_LINEAR) if size > 2048 else mask


def calm_hue(rgb, mask, amount):
    """Pulls each paint pixel's hue towards the paint's own mean hue, keeping its brightness."""
    lin = np.maximum(rgb, 1e-4) ** 2.2
    weight = mask[::8, ::8, None]
    mean = (lin[::8, ::8] * weight).sum((0, 1)) / max(float(weight.sum()), 1.0)
    luma = np.float32([0.2126, 0.7152, 0.0722])
    even = (lin @ luma)[..., None] / float(mean @ luma) * mean
    t = (mask * amount)[..., None]
    return np.clip(lin * (1 - t) + even * t, 0, 1).astype(np.float32) ** (1 / 2.2)


def pack(job):
    ident, src, out = job
    cv2.setNumThreads(1)
    started = time.time()
    tile_m, size, colours, opt = SETS[ident]
    folder = os.path.join(src, ident)
    bc, nor, arm, height = (read(folder, kind, size) for kind in ("diff", "nor_dx", "arm", "disp"))
    if colours == "all":
        mask = np.ones((size, size), np.float32)
    elif colours == "none":
        mask = np.zeros((size, size), np.float32)
    else:
        mask = tint_mask(bc, colours, **{k: opt[k] for k in ("near", "far", "light", "bare", "soft") if k in opt}).astype(np.float32)
    if opt.get("calm"):
        bc = calm_hue(bc, mask, opt["calm"])
    lo, hi = np.percentile(height[::4, ::4], (1, 99))
    height = np.clip((height - lo) / max(hi - lo, 1e-4), 0, 1)
    n = nor * 2 - 1
    if opt.get("turn"):
        # A quarter turn anticlockwise: image x becomes the old y, so the normal's two axes swap and one flips.
        bc, arm, height, mask = (np.rot90(x) for x in (bc, arm, height, mask))
        n = np.rot90(n)
        n = np.dstack([n[..., 1], -n[..., 0], n[..., 2]])
    n = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-4)

    solid = mask[::4, ::4] > 0.5
    linear = np.clip(bc[::4, ::4], 0, 1) ** 2.2
    mean = linear[solid].mean(0) if solid.mean() > 0.02 else linear.reshape(-1, 3).mean(0)

    to8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
    stem, fast = os.path.join(out, f"T_scan_{ident}"), [cv2.IMWRITE_PNG_COMPRESSION, 2]
    files = {"BC": np.dstack([to8(bc[..., ::-1]), to8(mask)]), "N": to8(n[..., ::-1] * 0.5 + 0.5),
             "ORMH": np.dstack([to8(arm[..., 2]), to8(arm[..., 1]), to8(arm[..., 0]), to8(height)])}
    for suffix, image in files.items():
        part = f"{stem}_{suffix}.part.png"
        if not cv2.imwrite(part, image, fast):
            raise RuntimeError(f"cannot write {part}")
        os.replace(part, f"{stem}_{suffix}.png")
    with open(stem + ".json", "w", encoding="utf-8") as handle:
        json.dump(dict(tile_m=tile_m, mean_linear=[round(float(c), 4) for c in mean]), handle)
    return ident, size, float(mask.mean()), time.time() - started


def finished(ident, src, out):
    done = os.path.join(out, f"T_scan_{ident}.json")
    if not os.path.exists(done) or not all(os.path.exists(os.path.join(out, f"T_scan_{ident}_{s}.png")) for s in ("BC", "N", "ORMH")):
        return False
    newest = max(os.path.getmtime(p) for p in glob.glob(os.path.join(src, ident, "*")))
    return os.path.getmtime(done) >= newest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--force", action="store_true", help="rebuild finished sets too (needed after editing SETS)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    names = [x for x in a.only.split(",") if x] or list(SETS)
    unknown = [n for n in names if n not in SETS]
    if unknown:
        sys.exit(f"unknown sets: {unknown}")
    todo = [n for n in names if a.force or not finished(n, a.src, a.out)]
    print(f"{len(names) - len(todo)} finished already, {len(todo)} to pack", flush=True)
    todo.sort(key=lambda n: -SETS[n][1])  # the big ones first, so the last worker is not left with one
    failed, started = 0, time.time()
    with cf.ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for job in cf.as_completed([pool.submit(pack, (n, a.src, a.out)) for n in todo]):
            try:
                ident, size, share, seconds = job.result()
                print(f"{ident}: {size} px, {share * 100:.0f}% tintable, {seconds:.1f} s", flush=True)
            except Exception as error:  # report every bad set, then fail the run
                failed += 1
                print("PROBLEM", error, flush=True)
    print(f"done in {time.time() - started:.0f} s, {failed} failed", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
