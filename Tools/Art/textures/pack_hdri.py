r"""Turns four CC0 Poly Haven skies into measured light for the city: Radiance files of 1024 x 512 and hdri.json with what was measured.

    <blender>\5.3\python\bin\python.exe Tools/Art/textures/pack_hdri.py <blender>\5.3\datafiles\studiolights\world D:\PWWork\artlab\renew\hdri

The skies come with Blender (license.txt beside them: CC0, Poly Haven). Needs OpenImageIO and numpy, which Blender's own Python has.
The sun is taken out, because the game's own sun shines, and every sky is scaled so that it lights level ground with exactly 1 lux. The game
multiplies by the light its live sky gives at that sun height (PerfectWorldCityEffects.cpp), so both skies light a scene equally strongly.
"""
import json
import os
import sys

import numpy as np
import OpenImageIO as oiio

# asset name: (file, original on polyhaven.com, what it stands for)
SKIES = {
    "noon": ("city.exr", "portland_landing_pad", "high sun, some cloud"),
    "low": ("sunrise.exr", "spruit_sunrise", "low sun, thin haze"),
    "dusk": ("sunset.exr", "venice_sunset", "sun on the horizon"),
    "night": ("night.exr", "moonless_golf", "town light on a dark sky"),
}
LUMA = np.array([0.2126, 0.7152, 0.0722])


def measure(sky):
    h, w, _ = sky.shape
    polar = (np.arange(h) + 0.5) / h * np.pi
    solid = np.sin(polar)[:, None] * (np.pi / h) * (2 * np.pi / w)
    return polar, (sky * (solid * np.cos(polar).clip(0)[:, None])[..., None]).sum((0, 1))


def main():
    source, dest = sys.argv[1:3]
    os.makedirs(dest, exist_ok=True)
    rows = {}
    for name, (file, original, use) in SKIES.items():
        sky = oiio.ImageBuf(os.path.join(source, file)).get_pixels(oiio.FLOAT)[..., :3].astype(np.float64)
        h, w, _ = sky.shape
        light = sky @ LUMA
        top, left = np.unravel_index(light[: h // 2].argmax(), (h // 2, w))
        polar, whole = measure(sky)
        cap = np.percentile(light[: h // 2], 99.0)  # the brightest hundredth of the sky is the sun and its rim
        calm = sky * np.minimum(1.0, cap / np.maximum(light, 1e-9))[..., None]
        _, soft = measure(calm)
        calm /= soft @ LUMA
        band = calm[int(h * 0.42): int(h * 0.49)].reshape(-1, 3)
        zenith = calm[: h // 10].reshape(-1, 3).mean(0)
        rows[name] = dict(
            file=file, original=original, licence="CC0", use=use, sun_height=round(90 - float(np.degrees(polar[top])), 1), sun_u=round((left + 0.5) / w, 4),
            sun_share=round(1 - float(soft @ LUMA / (whole @ LUMA)), 3), colour=[round(float(c), 3) for c in soft / (soft @ LUMA)],
            horizon_to_zenith=round(float(np.median(band @ LUMA) / (zenith @ LUMA)), 2))
        out = oiio.ImageBuf(oiio.ImageSpec(w, h, 3, oiio.FLOAT))
        out.set_pixels(oiio.ROI(0, w, 0, h, 0, 1, 0, 3), calm.astype(np.float32))
        path = os.path.join(dest, f"T_sky_{name}.hdr")
        if not out.write(path, oiio.FLOAT):
            raise SystemExit(out.geterror())
        print(name, rows[name])
    with open(os.path.join(dest, "hdri.json"), "w", encoding="utf-8") as handle:
        json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main()
