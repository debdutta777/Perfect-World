"""T_renew_rooftile: clean red clay pantiles, painted from nothing but numbers. python pack_rooftile.py D:\\PWWork\\artlab\\tex

Two metres square, ten tiles across and six courses up. BC grey (the row's tint colours it), N, ORMH as every other set.
"""
import json
import sys

import numpy as np
from PIL import Image

N, ACROSS, UP = 2048, 10, 6
folder, rng = sys.argv[1], np.random.default_rng(7)
x, y = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N)
col, row = np.floor(x * ACROSS).astype(int), np.floor(y * UP).astype(int)
u, v = x * ACROSS - col, y * UP - row                        # v runs down the slope; the lower end lies on the next course
roll = np.where(u < .62, np.sin(np.pi * u / .62), -.35 * np.sin(np.pi * (u - .62) / .38))
height = .45 + .36 * roll + .16 * (v - .5) - .10 * np.exp(-((1 - v) / .018) ** 2) - .06 * np.exp(-(v / .02) ** 2)


def noise(cells):
    g = rng.standard_normal((cells, cells))
    g = np.pad(g, (0, 1), mode="wrap")
    a, b = x * cells, y * cells
    i, j = a.astype(int), b.astype(int)
    f, h = a - i, b - j
    f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
    return (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - h) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * h


fine = noise(256) * .5 + noise(96) * .3 + noise(24) * .3
height += fine * .010
each = rng.normal(0, 1, (UP, ACROSS))[row, col]
shade = .80 + .055 * each + .035 * fine - .16 * np.exp(-((v - .03) / .035) ** 2) - .10 * (roll < -.2)
bc = np.clip(np.stack([shade, shade * (1 - .012 * each), shade * (1 - .02 * each), np.ones_like(shade)], -1), 0, 1)
Image.fromarray((bc * 255 + .5).astype(np.uint8), "RGBA").save(f"{folder}/T_renew_rooftile_BC.png")
depth = height * .035 * N / 2.0                                  # 3.5 cm of relief in texels
gx, gy = (np.roll(depth, -1, 1) - np.roll(depth, 1, 1)) / 2, (np.roll(depth, -1, 0) - np.roll(depth, 1, 0)) / 2
n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8), "RGB").save(f"{folder}/T_renew_rooftile_N.png")
ao = np.clip(.55 + .65 * height, 0, 1)
orm = np.stack([ao, np.clip(.78 + .05 * fine, 0, 1), np.zeros_like(ao), np.clip(height, 0, 1)], -1)
Image.fromarray((orm * 255 + .5).astype(np.uint8), "RGBA").save(f"{folder}/T_renew_rooftile_ORMH.png")
lin = np.where(bc[..., :3] <= .04045, bc[..., :3] / 12.92, ((bc[..., :3] + .055) / 1.055) ** 2.4).mean((0, 1))
json.dump(dict(tile_m=2.0, mean_linear=[round(float(c), 4) for c in lin]), open(f"{folder}/T_renew_rooftile.json", "w"))
print("OK", lin)
