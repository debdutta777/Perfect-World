"""Texture sets of the metro family: what painted sheet, moulded lining, brushed rail and sheet flooring look like in a car that is
washed every night. Same files and channels as textures/pw_surfaces.py; made from code, nothing is downloaded. Only new set names.

  <python with cv2> kit_metro_tex.py --out <dir> [--only name,name] [--preview <folder>]"""
import argparse
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures"))
from pw_surfaces import Kit, _scratches, finish, flat, preview, rgb, smooth, write  # noqa: E402


def metro_lacquer(k):
    """Car body paint: the pull of the spray, a dried film of wash water, hair scratches from the brushes. No chips. Tile 1.5 m."""
    peel, film, wash = k.fbm(90, 260, 0.6), k.fbm(2, 10, 1.6), k.fbm(8, 120, 1.0, aspect=9)
    hair = _scratches(k, 60, 0.30, 1.5) * 0.5
    colour = flat(k, rgb(230, 230, 229)) * (0.975 + 0.045 * (film - 0.5) - 0.018 * smooth(0.55, 0.95, wash) + 0.02 * hair)[..., None]
    rough = 0.36 + 0.10 * (film - 0.5) + 0.07 * smooth(0.5, 0.95, wash) + 0.05 * hair
    return finish(k, colour, 1.0, 0.5 + 0.10 * (peel - 0.5), rough, depth_mm=0.5, tile_m=1.5)


def metro_panel(k):
    """Moulded lining and powder-coated sheet: a fine pebble grain, wiped smears, a few pale rubs from bags. Tile 1.5 m."""
    grain, smear, cloud = k.fbm(200, 480, 0.3), k.warp(k.fbm(4, 40, 1.2, aspect=0.4), 0.03), k.fbm(2, 9, 1.6)
    rub = k.blur(_scratches(k, 90, 0.12, 1.5, 2), 0.8) * smooth(0.45, 0.75, cloud)
    colour = flat(k, rgb(229, 228, 224)) * (0.975 + 0.05 * (cloud - 0.5) - 0.05 * rub)[..., None]
    rough = 0.46 + 0.14 * (smear - 0.5) + 0.06 * (grain - 0.5) - 0.10 * rub
    return finish(k, colour, 1.0, 0.5 + 0.22 * (grain - 0.5) - 0.04 * rub, rough, depth_mm=0.45, tile_m=1.5)


def metro_brushed(k):
    """Brushed stainless steel: satin lines along v, short breaks, finger marks that dull it. Tile 0.6 m."""
    line, broad, touch = k.fbm(160, 512, 0.2, aspect=90), k.fbm(6, 60, 0.8, aspect=40), k.fbm(2, 14, 1.8)
    mark = smooth(0.50, 0.95, touch)
    colour = flat(k, rgb(226, 225, 222)) * (0.97 + 0.035 * (line - 0.5) + 0.02 * (broad - 0.5) - 0.03 * mark)[..., None]
    rough = 0.29 + 0.09 * (line - 0.5) + 0.05 * (broad - 0.5) + 0.08 * mark
    return finish(k, colour, 1.0, 0.5 + 0.20 * (line - 0.5), rough, metal=1.0, depth_mm=0.02, tile_m=0.6)


def metro_vinyl(k):
    """Sheet flooring: pressed flecks in three greys, a fine grip, heel marks, dirt trodden into the grip. Tile 1.6 m."""
    d1, _d2, who = k.cells(230)
    d3, _d4, wha = k.cells(120)
    grip, dirt, tread = k.fbm(260, 700, 0.3), k.warp(k.fbm(2, 24, 1.3), 0.03), k.fbm(30, 300, 0.8)
    tone = 0.86 + 0.0 * d1
    tone = np.where((who > 0.72) & (d1 < 0.46), 1.06, tone)
    tone = np.where((who < 0.24) & (d1 < 0.44), 0.62, tone)
    tone = np.where((wha > 0.90) & (d3 < 0.30), 1.22, tone)
    tone = k.blur(tone.astype(np.float32), 0.7)
    heel = k.blur(_scratches(k, 70, 0.10, 1.6, 3), 1.0) * smooth(0.35, 0.65, tread)
    worn = smooth(0.35, 0.95, dirt)
    colour = flat(k, rgb(190, 190, 188)) * np.clip(tone * (1 - 0.09 * worn * (0.5 + tread)) - 0.30 * heel, 0.1, 1.3)[..., None]
    rough = 0.50 + 0.10 * (grip - 0.5) + 0.12 * worn - 0.10 * heel
    return finish(k, colour, 1.0, 0.5 + 0.30 * (grip - 0.5) - 0.1 * heel, rough, depth_mm=0.5, tile_m=1.6)


def metro_satin(k):
    """Satin stainless steel as rails, doors and benches are made of: hair-fine lines along v that vanish at arm's length, a slow change of
    sheen, a few finger marks. It replaces metro_brushed, whose broad lines looked like bleached wood on a bench. Tile 0.6 m."""
    line, sheen, touch = k.fbm(300, 512, 0.0, aspect=60), k.fbm(1, 5, 1.6), k.fbm(3, 20, 1.6)
    mark, hair = smooth(0.62, 0.95, touch), k.blur(_scratches(k, 14, 0.10, 1.0, 1), 0.6)
    colour = flat(k, rgb(226, 226, 224)) * (0.985 + 0.012 * (line - 0.5) + 0.012 * (sheen - 0.5) - 0.012 * mark)[..., None]
    rough = 0.27 + 0.045 * (line - 0.5) + 0.05 * (sheen - 0.5) + 0.05 * mark + 0.06 * hair
    return finish(k, colour, 1.0, 0.5 + 0.12 * (line - 0.5) - 0.05 * hair, rough, metal=1.0, depth_mm=0.012, tile_m=0.6)


def metro_sheet(k):
    """Sheet flooring of a car: dense small flecks in close greys under a hard clear layer. Even all over, so that it reads as flooring and
    not as carpet; dirt is a slow change of sheen, with short black heel marks. Tile 1.6 m."""
    d1, _d2, who = k.cells(330)
    d3, _d4, wha = k.cells(170)
    grip, sheen = k.fbm(260, 700, 0.3), k.fbm(1, 5, 1.6)
    tone = np.full_like(d1, 0.86)
    tone = np.where((who > 0.66) & (d1 < 0.44), 0.98, tone)
    tone = np.where((who < 0.26) & (d1 < 0.42), 0.68, tone)
    tone = np.where((wha > 0.93) & (d3 < 0.28), 1.12, tone)
    tone = k.blur(tone.astype(np.float32), 0.8)
    heel = k.blur(_scratches(k, 26, 0.045, 1.8, 3), 1.0)
    colour = flat(k, rgb(192, 193, 193)) * np.clip(tone * (1 + 0.025 * (sheen - 0.5)) - 0.34 * heel, 0.1, 1.3)[..., None]
    rough = 0.40 + 0.06 * (grip - 0.5) + 0.16 * (sheen - 0.5) + 0.08 * heel
    return finish(k, colour, 1.0, 0.5 + 0.22 * (grip - 0.5), rough, depth_mm=0.28, tile_m=1.6)


def metro_terrazzo(k):
    """Ground and polished terrazzo of a station floor: marble chips of 5 to 18 mm close together in a pale ground, pinholes, a slow change of
    sheen where people walk. No joints: the slabs are modelled, and a second set of lines beside theirs looked wrong. Tile 1.6 m."""
    colour = flat(k, rgb(206, 199, 182)) * (0.96 + 0.08 * k.fbm(3, 40, 1.2))[..., None]
    used = np.zeros((k.n, k.n), np.float32)
    chips = [rgb(236, 231, 219), rgb(222, 214, 197), rgb(158, 104, 84), rgb(92, 94, 90), rgb(190, 168, 130), rgb(126, 136, 118), rgb(240, 236, 226)]
    for count, keep, radius in ((66, 0.60, 0.42), (112, 0.62, 0.43), (210, 0.55, 0.44)):
        d1, _d2, who = k.cells(count, 0.95)
        shape = d1 + 0.15 * (k.fbm(count * 0.8, count * 2.6, 0.9) - 0.5) * 2
        inside = smooth(radius, radius - 0.07, shape) * (who < keep) * (1 - used)
        index = np.minimum((who / keep * len(chips)).astype(int), len(chips) - 1)
        tone = np.stack(chips)[index] * (0.92 + 0.15 * k.fbm(50, 300, 0.8))[..., None]
        colour += (tone - colour) * inside[..., None]
        used = np.maximum(used, inside)
    hole = smooth(0.80, 0.90, k.fbm(160, 500, 0.2)) * (1 - used)
    sheen = k.fbm(1, 6, 1.6)
    colour = colour * ((1 - 0.35 * hole) * (0.985 + 0.03 * (sheen - 0.5)))[..., None]
    rough = 0.27 + 0.16 * (sheen - 0.5) + 0.05 * (1 - used) + 0.3 * hole
    return finish(k, colour, 1.0, 0.6 + 0.03 * used - 0.3 * hole, rough, depth_mm=0.3, tile_m=1.6)


SETS = {"metro_lacquer": (metro_lacquer, 1024), "metro_panel": (metro_panel, 1024), "metro_brushed": (metro_brushed, 1024), "metro_vinyl": (metro_vinyl, 2048),
        "metro_satin": (metro_satin, 1024), "metro_sheet": (metro_sheet, 2048), "metro_terrazzo": (metro_terrazzo, 2048)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--preview", default="")
    a = ap.parse_args()
    cv2.setNumThreads(2)
    for name in [x for x in a.only.split(",") if x] or list(SETS):
        fn, size = SETS[name]
        out = {q: (v.astype(np.float32) if isinstance(v, np.ndarray) else v) for q, v in fn(Kit(size, seed=sum(ord(c) * (i + 7) for i, c in enumerate(name)))).items()}
        write(out, name, a.out)
        if a.preview:
            cv2.imwrite(os.path.join(a.preview, f"tex_{name}.png"), preview(out, 700))
        print(name, size, "px, tile", out["tile_m"], "m", flush=True)


if __name__ == "__main__":
    main()
