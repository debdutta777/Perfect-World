"""Texture sets of the marble memorial, made from code only (no photograph, no scan). Runs outside Blender:

  D:\\TOOLS\\venvs\\render\\Scripts\\python kit_memorial_textures.py --out D:\\PWWork\\artlab\\tex [--size 2048] [--only memorial_ashlar] [--preview x.png]

memorial_ashlar   washed white marble in courses of 600 mm, blocks 900 to 1500 mm, a 22 mm sunk bed joint. Tile 3.6 m
memorial_marble   the same stone without joints, for mouldings, columns, balusters. Tile 2.4 m
memorial_slab     terrace and pool-edge slabs, honed, 900 x 600 mm, thin joints. Tile 3.6 m
"""
import argparse
import os
import sys

import cv2
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures"))
from pw_surfaces import Kit, finish, flat, mix, preview, rgb, smooth, write  # noqa: E402


def stone(k, pick=None):
    """Marble: a warm white ground, broad grey clouds, thin grey-gold veins that run slantwise. pick: one random triple for each block."""
    cloud, fine, grain = k.warp(k.fbm(1, 9, 1.5), 0.05), k.fbm(12, 120, 1.3), k.fbm(300, 1000, 0.4)
    vein, hair = np.zeros_like(cloud), np.zeros_like(cloud)
    for a, b, bend, wide, out in ((2, 3, 1.1, 0.020, vein), (3, 2, 1.5, 0.012, vein), (5, 9, 1.8, 0.022, hair), (-4, 7, 1.6, 0.018, hair)):   # slanting seams, bent and broken
        phase = a * k.u + b * k.v + bend * (k.fbm(1, 12, 1.5) - 0.5) + 0.30 * (k.fbm(10, 90, 1.4) - 0.5)
        line = np.abs(phase - np.round(phase))
        out[:] = np.maximum(out, smooth(wide, 0.0, line) * smooth(0.46, 0.74, k.fbm(2, 9)))
    white, grey, honey = rgb(234, 230, 221), rgb(206, 204, 197), rgb(230, 218, 197)
    if pick is None:
        cool, warm, tone = smooth(0.46, 0.80, cloud) * 0.55, smooth(0.5, 0.85, 1 - cloud) * 0.45, 1.0
    else:
        cool = np.clip(smooth(0.62, 1.0, pick[..., 0]) * 0.62 + smooth(0.55, 0.85, cloud) * 0.30, 0, 1)
        warm = np.clip(smooth(0.55, 1.0, pick[..., 1]) * 0.70 + smooth(0.6, 0.9, 1 - cloud) * 0.25, 0, 1)
        tone = 0.925 + 0.105 * pick[..., 2]
    face = mix(mix(flat(k, white), flat(k, honey), warm), flat(k, grey), cool)
    face = mix(face, flat(k, rgb(166, 161, 151)), np.clip(vein * 0.62 + hair * 0.34, 0, 1))
    face *= (tone * (0.985 + 0.045 * (fine - 0.5) + 0.03 * (grain - 0.5)))[..., None] if np.ndim(tone) else (0.985 + 0.045 * (fine - 0.5) + 0.03 * (grain - 0.5))[..., None]
    return face, fine, grain, vein


def blocks(k, rows, widths, tile_mm, bed_mm, end_mm):
    """Courses whose blocks have the given widths (mm) in a shuffled order. Returns distance to the edge in mm (bed, end) and random triples."""
    y = k.v * rows
    row = np.minimum(np.floor(y).astype(int), rows - 1)
    bed = np.minimum(y - row, 1 - (y - row)) * tile_mm / rows
    end, ident = np.zeros((k.n, k.n), np.float32), np.zeros((k.n, k.n), int)
    count = 0
    for r in range(rows):
        cuts = np.cumsum([0] + list(k.rng.permutation(widths))).astype(float)
        cuts = np.mod(cuts[:-1] + k.rng.uniform(0, tile_mm), tile_mm)
        cuts.sort()
        here = row == r
        x = k.u[here] * tile_mm
        i = np.searchsorted(cuts, x) % len(cuts)
        gap = np.abs(x[:, None] - cuts[None, :])
        gap = np.minimum(gap, tile_mm - gap).min(1)
        end[here], ident[here] = gap, count + i
        count += len(cuts)
    pick = k.rng.random((count, 3)).astype(np.float32)[ident]
    return bed.astype(np.float32), end, pick


def memorial_ashlar(k):
    bed, end, pick = blocks(k, 6, [900, 1200, 1500], 3600.0, 22, 4)
    face, fine, grain, vein = stone(k, pick)
    wob = (fine - 0.5) * 1.6
    sunk = smooth(5.0, 12.0, bed + wob)                         # the channel: a flat bottom 10 mm wide, bevelled up to 24 mm
    seam = smooth(1.0, 3.2, end + wob * 0.6)
    joint = sunk * seam
    colour = face * (0.60 + 0.40 * sunk)[..., None] * (0.80 + 0.20 * seam)[..., None]
    height = 0.10 + 0.72 * sunk * (0.55 + 0.45 * seam) + 0.10 * (pick[..., 2] - 0.5) * joint + 0.03 * (fine - 0.5)
    return finish(k, colour, 1.0, height, 0.42 + 0.12 * (1 - joint) + 0.07 * (fine - 0.5) - 0.04 * vein, depth_mm=14, tile_m=3.6, ao_strength=1.0)


def memorial_marble(k):
    face, fine, grain, vein = stone(k)
    height = 0.5 + 0.10 * (fine - 0.5) + 0.05 * (grain - 0.5) - 0.05 * vein
    return finish(k, face, 1.0, height, 0.38 + 0.08 * (fine - 0.5) - 0.04 * vein, depth_mm=1.2, tile_m=2.4)


def memorial_slab(k):
    bed, end, pick = blocks(k, 6, [900, 900, 900, 900], 3600.0, 5, 5)
    face, fine, grain, vein = stone(k, pick)
    edge = np.minimum(bed, end) + (fine - 0.5) * 1.6
    joint = smooth(1.2, 3.6, edge)
    rain = smooth(0.45, 0.80, k.warp(k.fbm(2, 40, 1.2), 0.02))
    face = face * (0.93 - 0.06 * rain + 0.06 * (pick[..., 0] - 0.5))[..., None]
    colour = mix(flat(k, rgb(150, 140, 122)) * (0.9 + 0.2 * grain)[..., None], face, joint)
    height = joint * (0.62 + 0.14 * (pick[..., 1] - 0.5) + 0.12 * (fine - 0.5) + 0.12 * smooth(0, 14, edge)) + (1 - joint) * 0.25
    return finish(k, colour, joint, height, 0.52 + 0.14 * (1 - joint) + 0.10 * (fine - 0.5) + 0.05 * rain, depth_mm=4, tile_m=3.6)


SETS = dict(memorial_ashlar=memorial_ashlar, memorial_marble=memorial_marble, memorial_slab=memorial_slab)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--out", required=True)
    ask.add_argument("--size", type=int, default=2048)
    ask.add_argument("--only", default="")
    ask.add_argument("--preview", default="")
    a = ask.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cards = []
    for name in [n for n in a.only.split(",") if n] or list(SETS):
        k = Kit(a.size, seed=sum(ord(c) * (i + 7) for i, c in enumerate(name)))
        result = SETS[name](k)
        write(result, name, a.out)
        cards.append(cv2.copyMakeBorder(preview(result, 700), 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(24, 24, 24)))
        print("SET", name, result["tile_m"], flush=True)
    if a.preview:
        cv2.imwrite(a.preview, np.hstack(cards))


if __name__ == "__main__":
    main()
