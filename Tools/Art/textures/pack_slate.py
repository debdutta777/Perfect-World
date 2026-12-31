"""T_renew_slate: clean Welsh-type roof slates, painted from nothing but numbers. python pack_slate.py D:\\PWWork\\artlab\\tex

Two metres square, eight slates across and twelve courses up, broken joints. BC grey (the row's tint colours it), N, ORMH as every other set.
"""
import json
import sys

import numpy as np
from PIL import Image

N, ACROSS, UP = 2048, 8, 12
folder, rng = sys.argv[1], np.random.default_rng(11)
x, y = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N)
row = np.floor(y * UP).astype(int)
w = x * ACROSS + .5 * (row % 2)
col = np.floor(w).astype(int) % ACROSS
u, v = w - np.floor(w), y * UP - row                         # v runs down the slope; the lower edge lies on the next course
gap = np.minimum(u, 1 - u) * 2.0 / ACROSS                    # metres to the joint
tail = (1 - v) * 2.0 / UP
height = .30 + .45 * v - .45 * np.exp(-(gap / .0035) ** 2) - .30 * np.exp(-(tail / .004) ** 2)


def noise(cells):
    g = rng.standard_normal((cells, cells))
    g = np.pad(g, (0, 1), mode="wrap")
    a, b = x * cells, y * cells
    i, j = a.astype(int), b.astype(int)
    f, h = a - i, b - j
    f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
    return (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - h) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * h


fine = noise(256) * .5 + noise(96) * .3 + noise(24) * .3
flake = noise(40) * .6 + noise(110) * .4
each = rng.normal(0, 1, (UP, ACROSS))[row, col]
height += fine * .012 + flake * .035 + .05 * each * (v - .4)
shade = .74 + .05 * each + .03 * fine + .03 * flake - .26 * np.exp(-(gap / .004) ** 2) - .30 * np.exp(-((v - .02) / .05) ** 2)
hue = rng.normal(0, 1, (UP, ACROSS))[row, col]
bc = np.clip(np.stack([shade * (1 + .012 * hue), shade, shade * (1 - .015 * hue), np.ones_like(shade)], -1), 0, 1)
Image.fromarray((bc * 255 + .5).astype(np.uint8), "RGBA").save(f"{folder}/T_renew_slate_BC.png")
depth = height * .014 * N / 2.0                                  # 1.4 cm of relief in texels
gx, gy = (np.roll(depth, -1, 1) - np.roll(depth, 1, 1)) / 2, (np.roll(depth, -1, 0) - np.roll(depth, 1, 0)) / 2
n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8), "RGB").save(f"{folder}/T_renew_slate_N.png")
ao = np.clip(.55 + .65 * height, 0, 1)
orm = np.stack([ao, np.clip(.62 + .05 * fine + .05 * each, 0, 1), np.zeros_like(ao), np.clip(height, 0, 1)], -1)
Image.fromarray((orm * 255 + .5).astype(np.uint8), "RGBA").save(f"{folder}/T_renew_slate_ORMH.png")
lin = np.where(bc[..., :3] <= .04045, bc[..., :3] / 12.92, ((bc[..., :3] + .055) / 1.055) ** 2.4).mean((0, 1))
json.dump(dict(tile_m=2.0, mean_linear=[round(float(c), 4) for c in lin]), open(f"{folder}/T_renew_slate.json", "w"))
print("OK", lin)
