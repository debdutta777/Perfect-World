"""Texture sets made for the import, beside the old ones, and the measurement of every set's own colour.

  python pw_sets.py --out <packed textures> [--size 2048] [--only steel_weathered]     makes the sets below
  python pw_sets.py --out <packed textures> --measure                                  writes set_colours.json beside this file

Needs numpy and OpenCV (D:\\TOOLS\\venvs\\render). The tools, the file names and the channels are those of ../textures/pw_surfaces.py.

set_colours.json holds, for each set whose tint mask is not all white, the share of the mask, the mean linear colour of the paint and that of
what lies under the mask (rust, wood, mortar). The material needs it: a texel that is half paint and half rust, as every small mip has round every chip, must tint only its
paint half. Without it the pale, untinted paint shows as a light ring round each chip.
"""
import argparse
import glob
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "..", "textures"))
from pw_surfaces import Kit, finish, flat, mix, rgb, smooth, write  # noqa: E402

COLOURS = os.path.join(HERE, "set_colours.json")


def _knocks(k, tile_m):
    """Paint knocked off where things hit the sheet: a few glancing blows, each a loose line of splinters 1 to 9 mm long that thins out at
    its ends, and nothing at all between the blows."""
    n, canvas = k.n, np.zeros((k.n, k.n), np.float32)
    px = n / (tile_m * 1000.0)
    for _ in range(9):
        at, reach, lean = k.rng.random(2) * n, k.rng.uniform(40, 260) * px, k.rng.normal(0, 0.28)
        along, across = np.array([np.cos(lean), np.sin(lean)]), np.array([-np.sin(lean), np.cos(lean)])
        for _k in range(int(k.rng.integers(5, 26))):
            t = float(np.clip(k.rng.normal(0, 0.42), -1.2, 1.2))
            centre = at + along * t * reach + across * k.rng.normal(0, 7) * px
            size = (1.0 + 8.0 * k.rng.random() ** 3) * (1.15 - 0.75 * abs(t)) * px
            turn = np.sort(k.rng.random(9)) * 2 * np.pi
            ring = size * 0.5 * k.rng.uniform(0.35, 1.2, 9)
            shape = np.outer(np.cos(turn) * ring * k.rng.uniform(1.0, 2.8), along) + np.outer(np.sin(turn) * ring, across) + centre
            for ox in (-n, 0, n):
                for oy in (-n, 0, n):
                    points = shape + (ox, oy)
                    if points.max() > 0 and points.min() < n:
                        cv2.fillPoly(canvas, [np.round(points * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
    return canvas


def steel_weathered(k):
    """Painted sheet steel that has stood in Kolkata's weather and is still kept: sound chalky paint, faint rain washes, knocks in lines,
    and rust only in a few places, each with a ragged edge and a soft stain. Rust along edges, seams and the bottom of a sheet is not in
    here, because a tile cannot know where those are: it is modelled on the mesh and added by LowWear in the material. Tile 3 m, down is
    down. The paint darkens before it breaks, so a chip has no pale ring even in a program that tints it simply."""
    tile_m, n = 3.0, k.n
    px = n / (tile_m * 1000.0)
    peel, tone, grain = k.fbm(150, 560, 0.5), k.fbm(2, 12, 1.5), k.fbm(200, 1000, 0.4)
    knocks = _knocks(k, tile_m) * smooth(0.30, 0.42, k.fbm(140, 900, 0.5) + 0.05)
    # Rust starts in few places: a slow field opens small windows, ragged noise at four scales decides inside them.
    window = smooth(0.70, 0.88, k.warp(k.fbm(6, 22, 0.7), 0.02, 6, 40)) * smooth(0.60, 0.72, k.fbm(1.5, 4, 0.8))
    ragged = k.warp(k.fbm(14, 120, 0.9), 0.012, 20, 160) * 0.62 + k.fbm(90, 800, 0.6) * 0.38
    field = ragged - 0.30 * (1 - window)
    rust = smooth(0.585, 0.607, field)
    creep = smooth(0.500, 0.585, field) * (1 - rust)     # paint lifting and stained round it
    bare = np.maximum(rust, knocks)
    wide = np.clip(k.blur(bare, 2.6 * px) * 1.5, 0, 1) * (1 - bare)
    run, reach = np.zeros_like(rust), int(170 * px)      # rain carries a little rust straight down
    source = k.blur(rust, 1.5 * px)
    for step in range(0, reach, 2):
        run += np.roll(source, step, 0) * (1 - step / reach) ** 1.6
    run = np.clip(k.blur(run / (reach / 2) * 2.4, 1.2 * px) * (0.35 + 1.3 * k.fbm(40, 320, 0.7, aspect=22)), 0, 0.85) * (1 - bare)
    wash = smooth(0.30, 0.95, k.warp(k.fbm(4, 260, 1.15, aspect=26), 0.003, 3, 10)) * smooth(0.25, 0.80, k.fbm(2, 6, 1.2))
    chalk = smooth(0.46, 0.80, k.warp(k.fbm(3, 40, 1.4), 0.02))
    iron = mix(flat(k, rgb(38, 27, 22)), flat(k, rgb(112, 62, 36)), smooth(0.32, 0.72, k.fbm(24, 700, 0.75)))
    primer = flat(k, rgb(74, 50, 42)) * (0.8 + 0.4 * grain)[..., None]
    paint = flat(k, rgb(224, 224, 221)) * (0.955 + 0.10 * (tone - 0.5) + 0.045 * chalk + 0.03 * (grain - 0.5))[..., None]
    paint = paint * (1 - wash[..., None] * rgb(34, 40, 50)) * (1 - run[..., None] * rgb(95, 150, 182))
    paint = paint * (1 - creep[..., None] * rgb(70, 112, 140)) * (1 - 0.62 * wide)[..., None]
    colour = mix(paint, mix(iron, primer, knocks * (1 - rust)), bare)
    height = 0.60 + 0.05 * (peel - 0.5) + 0.05 * creep - 0.13 * bare + 0.20 * rust * (k.fbm(120, 900, 0.4) - 0.5)
    rough = 0.44 + 0.12 * (tone - 0.5) + 0.12 * chalk + 0.06 * wash + 0.10 * run + 0.14 * creep
    rough = rough * (1 - bare) + bare * (0.80 + 0.14 * (grain - 0.5))
    return finish(k, colour, 1 - bare, height, rough, depth_mm=1.1, tile_m=tile_m)



def rust_bare(k):
    """Rusted sheet, for the modelled rust runs, chips and mends, which are centimetres wide: dark scale, brown rust and a little fresh
    orange in ragged patches, never one flat colour. Everything is under the tint mask. Tile 0.6 m."""
    tile_m, n = 0.6, k.n
    patch, fine, grain = k.warp(k.fbm(4, 60, 0.9), 0.02, 8, 80), k.fbm(30, 500, 0.7), k.fbm(200, 1000, 0.4)
    scale, fresh = smooth(0.48, 0.80, patch * 0.55 + fine * 0.45), smooth(0.54, 0.80, k.warp(k.fbm(7, 160, 0.9), 0.02, 10, 90))
    colour = mix(flat(k, rgb(146, 92, 66)), flat(k, rgb(84, 56, 46)), scale)
    colour = mix(colour, flat(k, rgb(182, 112, 70)), fresh * (1 - scale) * 0.6) * (0.86 + 0.28 * grain)[..., None]
    height = 0.45 + 0.30 * scale * (0.6 + 0.4 * fine) + 0.12 * (grain - 0.5)
    return finish(k, colour, np.ones((n, n), np.float32), height, 0.86 + 0.10 * (grain - 0.5) - 0.06 * scale, depth_mm=0.8, tile_m=tile_m)


def cement_calm(k):
    """Plain grey cement and concrete, for everything that is tinted: faint clouds from the float, fine sand grain, a few pin holes and
    thin water marks, nothing coloured. cement_render has green algae in it, and dividing by its mean colour turns that into a white and
    green camouflage. Tile 3 m."""
    cloud, lumps, grain = k.warp(k.fbm(2, 24, 1.5), 0.03), k.fbm(18, 120, 1.1), k.fbm(200, 1000, 0.45)
    float_marks = k.warp(k.fbm(8, 160, 1.1, aspect=0.25), 0.02)
    water = smooth(0.50, 0.85, k.warp(k.fbm(3, 60, 1.35), 0.03))
    pins = smooth(0.78, 0.86, k.fbm(170, 520, 0.4))
    tone = 0.92 + 0.13 * (cloud - 0.5) + 0.10 * (lumps - 0.5) + 0.12 * (grain - 0.5) + 0.05 * (float_marks - 0.5) - 0.10 * water - 0.16 * pins
    colour = flat(k, rgb(176, 173, 167)) * tone[..., None]
    height = 0.56 + 0.14 * (float_marks - 0.5) + 0.12 * (lumps - 0.5) + 0.09 * (grain - 0.5) - 0.20 * pins
    return finish(k, colour, 1.0, height, 0.86 + 0.08 * (grain - 0.5) - 0.05 * water, depth_mm=3.0, tile_m=3.0)


def weather_noise(k):
    """The slow noise behind all weathering: only its height channel is read, stretched over 0.4 to 17 m. Clouds at many sizes with a mean
    of 0.5 and a deviation of 0.21, and no pits: the pits of cement_render, which did this job first, stood on every steel sheet and wall
    as evenly spread dots of 1 to 4 cm."""
    clouds = k.warp(k.fbm(2, 220, 1.25), 0.012, 3, 30)
    clouds = np.clip(0.5 + (clouds - clouds.mean()) * 0.21 / clouds.std(), 0, 1)
    out = finish(k, flat(k, rgb(128, 128, 128)), 1.0, clouds, 0.8, depth_mm=0.5, tile_m=3.0)
    return dict(out, h=clouds)


SETS = {"steel_weathered": steel_weathered, "rust_bare": rust_bare, "cement_calm": cement_calm, "weather_noise": weather_noise}


def measure(folder):
    """share: how much of the set takes the tint. own: mean colour under the mask. paint: mean colour of what takes the tint, worked out as
    COLOUR in pw_shaders.py does it, so that paint x tint / paint is exactly the tint. bytes: size of the picture that was measured."""
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "T_*_BC.png"))):
        name = os.path.basename(path)[2:-7]
        image = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if image.ndim != 3 or image.shape[2] != 4 or name.startswith("prop_"):  # a prop's alpha is opacity
            continue
        image = cv2.resize(image, (1024, 1024), interpolation=cv2.INTER_NEAREST).astype(np.float32) / 255.0
        share, c = image[..., 3], image[..., 2::-1]
        own = 1.0 - share
        if own.mean() < 0.0005:
            continue
        linear = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        sure = own * (own > 0.9)      # the middle of the bare places, not their mixed edges
        weight = sure if sure.sum() > 200 else own
        under = (linear * weight[..., None]).sum((0, 1)) / weight.sum()
        paint = np.clip(linear - under * own[..., None], 0, share[..., None] * 1.2).sum((0, 1)) / max(float(share.sum()), 1e-6)
        out[name] = dict(share=round(float(share.mean()), 4), own=[round(float(v), 4) for v in under], paint=[round(float(v), 4) for v in paint], bytes=os.path.getsize(path))
    with open(COLOURS, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("{\n" + ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in out.items()) + "\n}\n")
    print("MEASURED", len(out), "sets with bare parts;", sum(v["share"] < 0.35 for v in out.values()), "have an empty mask")


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--out", required=True)
    ask.add_argument("--size", type=int, default=2048)
    ask.add_argument("--only", default="")
    ask.add_argument("--measure", action="store_true")
    a = ask.parse_args()
    if a.measure:
        return measure(a.out)
    for name in [x for x in a.only.split(",") if x] or list(SETS):
        k = Kit(a.size, seed=sum(ord(c) * (i + 7) for i, c in enumerate(name)))
        write(SETS[name](k), name, a.out)
        print("SET", name, flush=True)


if __name__ == "__main__":
    main()
