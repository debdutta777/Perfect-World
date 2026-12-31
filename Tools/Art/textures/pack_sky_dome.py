r"""Turns three CC0 Poly Haven skies into skies one can look at: everything that stood on their horizon is taken out, 2048 x 1024, 1 lux.

    <blender>\5.3\python\bin\python.exe Tools/Art/textures/pack_sky_dome.py <blender>\5.3\datafiles\studiolights\world D:\PWWork\artlab\renew\hdri

pack_hdri.py makes the light of the same skies; these are for the dome of a place (PerfectWorldPlaceMood.cpp), which also lights it, so what lights and
what is seen are the same picture. Houses, trees and pylons are found as whatever breaks the smooth sky of its column and filled from the sky beside
and above them. The night loses its stars: it stands for a sky full of rain cloud with the town's light under it. Below the horizon lies the colour
of the horizon, darkened. Writes T_dome_{day,golden,night}.hdr and dome.json (where the sun stood).
"""
import json
import os
import sys

import numpy as np
import OpenImageIO as oiio

SKIES = {"day": "sunrise.exr", "golden": "sunset.exr", "night": "night.exr"}   # spruit_sunrise, venice_sunset, moonless_golf
LUMA = np.array([0.2126, 0.7152, 0.0722])


def blur(a, down, along):
    """Gaussian by repeated boxes; round the horizon the picture closes, up and down it ends."""
    for _ in range(3):
        if along:
            k = 2 * along + 1
            c = np.cumsum(np.concatenate([a[:, -along - 1:], a, a[:, :along]], 1), 1)
            a = (c[:, k:] - c[:, :-k]) / k
        if down:
            k = 2 * down + 1
            c = np.cumsum(np.concatenate([np.repeat(a[:1], down + 1, 0), a, np.repeat(a[-1:], down, 0)]), 0)
            a = (c[k:] - c[:-k]) / k
    return a


def clean(sky, night):
    h, w, _ = sky.shape
    top = np.log(sky[: h // 2].clip(0) + 1e-4)
    if night:                                                     # stars: nothing smaller than half a degree is left
        top = np.median(np.stack([np.roll(np.roll(top, dy, 0), dx, 1) for dy in range(-4, 5, 2) for dx in range(-4, 5, 2)]), 0)
    light = top @ LUMA
    rough = np.abs(light - blur(light[..., None], 2, 2)[..., 0]) + np.abs(np.diff(light, axis=0, prepend=light[:1]))
    limit = 0.10 if night else 0.055
    bad = np.zeros_like(light, bool)
    first = int(h * (0.30 if not night else 0.33))                # nothing on the ground reaches higher than 36 degrees except the pylons' neighbour
    for x in range(w):
        hits = np.nonzero(rough[first:, x] > limit)[0]
        if len(hits):
            bad[first + hits[0]:, x] = True
    wide = bad.copy()
    for dx in range(-10, 11):
        wide |= np.roll(bad, dx, 1)
    bad = np.zeros_like(wide)
    bad[:-8] |= wide[8:]
    bad |= wide
    bad[h // 2 - 5:] = True                                       # the horizon itself is haze over land
    good = (~bad)[..., None].astype(float)
    filled, weight = np.zeros_like(top), np.zeros_like(good)
    for down, along in ((3, 6), (4, 25), (10, 60), (24, 120)):    # what is near first, then from farther away
        part, share = blur(top * good, down, along), blur(good, down, along)
        new = np.clip(share * 8.0, 0, 1) * (1 - weight)
        filled += new * part / np.maximum(share, 1e-6)
        weight += new
    filled /= np.maximum(weight, 1e-6)
    soft = blur(good, 2, 3)
    return np.exp(top * soft + filled * (1 - soft))


def main():
    source, dest = sys.argv[1:3]
    rows = {}
    for name, file in SKIES.items():
        sky = oiio.ImageBuf(os.path.join(source, file)).get_pixels(oiio.FLOAT)[..., :3].astype(np.float64)
        h, w, _ = sky.shape
        light = sky[: h // 2] @ LUMA
        row, left = np.unravel_index(light.argmax(), light.shape)
        cap = np.percentile(light, 98.5)
        sky *= np.minimum(1.0, cap / np.maximum(sky @ LUMA, 1e-9))[..., None]
        top = clean(sky, name == "night")
        if name == "day":                                         # its sun stood on the horizon, the day's stands high: most of that glow goes
            top = np.exp(0.8 * np.log(np.median(top, 1, keepdims=True)) + 0.2 * np.log(top))
        ground = np.repeat(blur(top[-1:], 0, 60), h // 2, 0) * np.linspace(0.55, 0.22, h // 2)[:, None, None]
        whole = np.concatenate([top, ground])
        polar = (np.arange(h) + 0.5) / h * np.pi
        solid = np.sin(polar)[:, None] * (np.pi / h) * (2 * np.pi / w)
        lux = (whole * (solid * np.cos(polar).clip(0)[:, None])[..., None]).sum((0, 1)) @ LUMA
        whole /= lux
        big = np.repeat(np.repeat(whole, 2, 0), 2, 1)
        big = blur(big, 1, 1)
        out = oiio.ImageBuf(oiio.ImageSpec(w * 2, h * 2, 3, oiio.FLOAT))
        out.set_pixels(oiio.ROI(0, w * 2, 0, h * 2, 0, 1, 0, 3), big.astype(np.float32))
        path = os.path.join(dest, f"T_dome_{name}.hdr")
        if not out.write(path, oiio.FLOAT):
            raise SystemExit(out.geterror())
        rows[name] = dict(file=file, licence="CC0", sun_u=round((left + 0.5) / w, 4), sun_height=round(90 - 180 * (row + 0.5) / h, 1), zenith=[round(float(c), 3) for c in whole[: h // 20].mean((0, 1))],
                          horizon=[round(float(c), 3) for c in whole[int(h * .46)].mean(0)])
        print(name, rows[name])
    with open(os.path.join(dest, "dome.json"), "w", encoding="utf-8") as handle:
        json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main()
