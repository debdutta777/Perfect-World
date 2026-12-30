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


SETS = {"metro_lacquer": (metro_lacquer, 1024), "metro_panel": (metro_panel, 1024), "metro_brushed": (metro_brushed, 1024), "metro_vinyl": (metro_vinyl, 2048)}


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
