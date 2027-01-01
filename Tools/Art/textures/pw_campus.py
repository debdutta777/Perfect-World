"""Procedural surfaces of the 2042 campuses, in the packing of pw_surfaces.py: laminated bamboo (lying and standing), glazed ceramic panels, pale
stone slabs, petal tiles for basins. No photographs. python pw_campus.py --out D:/PWWork/artlab/tex [--only bamboo]"""
import argparse
import json
import os

import cv2
import numpy as np

from pw_surfaces import Kit

N = 2048


def joints(k, nx, ny, width, shift=0.0):
    """Distance to the joints of an nx by ny running bond as 0 (in the joint) to 1, and a number for each piece."""
    v = k.v * ny
    row = np.floor(v)
    u = k.u * nx + np.mod(row * shift, 1.0)
    col = np.floor(u)
    fu, fv = np.abs(u - col - .5), np.abs(v - row - .5)
    d = np.minimum((.5 - fu) / nx, (.5 - fv) / ny)
    ident = np.mod(col, nx) + row * nx
    return np.clip(d / width, 0, 1), ident.astype(int)


def each(k, ident):
    table = k.rng.random(int(ident.max()) + 1).astype(np.float32)
    return table[ident]


def bamboo(k):
    """Strips 50 mm wide out of 2.4 m, 1.2 m long pieces, each with its own tone, fine fibre and the pale bar of a node now and then."""
    strips = 48
    d, ident = joints(k, 2, strips, .0011, .37)
    tone, kind = each(k, ident), each(k, ident)
    fibre = k.fbm(40, 900, .7, .035)
    slow = k.fbm(2, 10, 1.6, .2)
    nodes = np.zeros_like(k.u)
    place = each(k, ident)
    along = np.mod(k.u * 2 + np.mod(np.floor(k.v * strips) * .37, 1), 1)
    for shift in (.0, .33, .67):
        x = np.abs(np.mod(along - place - shift + .5, 1) - .5)
        nodes = np.maximum(nodes, np.exp(-(x / .0045) ** 2) * (kind > .25))
    base = np.array([206, 162, 104], np.float32) / 255
    dark = np.array([160, 112, 62], np.float32) / 255
    t = np.clip(.42 * (1 - tone) + .55 * (1 - fibre) + .18 * (.5 - slow), 0, 1)[..., None]
    c = base * (1 - t) + dark * t
    c = c * (1 - .22 * nodes[..., None]) + np.array([.04, .025, .01]) * nodes[..., None]
    c *= (.45 + .55 * np.minimum(1, d * 1.2))[..., None]
    high = .86 + .05 * fibre - .30 * (1 - d) + .05 * nodes + .03 * tone
    rough = .40 + .16 * (1 - fibre) + .12 * (1 - d) + .05 * tone
    return c, high, rough, np.minimum(1, .7 + .3 * d), np.zeros_like(rough), np.ones_like(rough), .8, 2.4


def bamboo_v(k):
    c, h, r, a, m, t, s, tile = bamboo(k)
    f = lambda x: np.ascontiguousarray(np.rot90(x))
    return f(c), f(h), f(r), f(a), f(m), f(t), s, tile


def ceramic(k):
    """Large cast panels, 1.2 by 0.6 m, with a soft eggshell glaze that pools at the edges and fine drying marks."""
    d, ident = joints(k, 2, 4, .0016, 0.0)
    far, _ = joints(k, 2, 4, .014, 0.0)
    cloud, fine, speck = k.fbm(2, 14, 1.8), k.fbm(30, 400, 1.0), k.fbm(200, 900, .3)
    tone = each(k, ident)
    c = np.ones((*k.u.shape, 3), np.float32) * np.array([212, 204, 188]) / 255
    c *= (.95 + .06 * tone + .05 * (cloud - .5) + .03 * (fine - .5))[..., None]
    c *= (1 - .22 * (speck > .77))[..., None]
    c *= (1 - .07 * (1 - far))[..., None] * (.38 + .62 * d)[..., None]
    return c, .80 + .03 * cloud + .015 * fine - .35 * (1 - d) - .05 * (1 - far), .30 + .12 * (cloud - .5) + .08 * fine + .35 * (1 - d), .55 + .45 * d, np.zeros_like(d), np.ones_like(d), .55, 2.4


def glaze(k):
    """Hand-glazed ceramic without joints: terracotta blades, rims, tiles of one piece."""
    cloud, fine, speck, run = k.fbm(2, 12, 1.8), k.fbm(30, 500, .9), k.fbm(150, 900, .4), k.fbm(3, 40, 1.5, 5.0)
    c = np.ones((*k.u.shape, 3), np.float32) * np.array([206, 198, 186]) / 255
    c *= (.94 + .13 * (cloud - .5) + .10 * (run - .5) + .05 * fine)[..., None] * (1 - .25 * (speck > .80))[..., None]
    return c, .8 + .06 * cloud + .03 * fine, .34 + .16 * (cloud - .5) + .12 * fine, np.ones_like(cloud), np.zeros_like(cloud), np.ones_like(cloud), .5, 1.2


def slab(k):
    """Pale sawn stone, 1.2 by 0.6 m, tight joints, mineral clouds and small pores. Made to shine when wet."""
    d, ident = joints(k, 2, 4, .0019, .5)
    tone, warm = each(k, ident), each(k, ident)
    cloud, vein, pore = k.warp(k.fbm(3, 40, 1.5), .02), k.fbm(5, 120, 1.3, .3), k.fbm(200, 900, .2)
    c = np.ones((*k.u.shape, 3), np.float32) * np.array([196, 187, 171]) / 255
    c *= (.90 + .11 * tone + .06 * (cloud - .5) + .03 * (vein - .5))[..., None]
    c *= np.stack([1 + .035 * (warm - .5), np.ones_like(d), 1 - .06 * (warm - .5)], -1)
    hole = (pore > .80).astype(np.float32)
    c *= (1 - .22 * hole)[..., None] * (.42 + .58 * d)[..., None]
    return c, .84 + .04 * (cloud - .5) - .05 * hole - .45 * (1 - d) + .02 * tone, .50 + .14 * (cloud - .5) + .10 * hole + .25 * (1 - d), .5 + .5 * d, np.zeros_like(d), np.ones_like(d), .7, 2.4


def petals(k):
    """Fish-scale tiles 10 cm wide for basins and pools, each glazed a little differently."""
    n = 12
    best, ident, dist = np.full(k.u.shape, -1.0, np.float32), np.zeros(k.u.shape, int), np.zeros(k.u.shape, np.float32)
    for row in range(-1, 2 * n + 2):
        cu = k.u * n + .5 * (row % 2)
        col = np.floor(cu)
        x, y = cu - col - .5, k.v * n - row * .5
        r = np.sqrt(x * x + y * y)
        take = (r < .5) & (row > best)
        best[take] = row
        ident[take] = (np.mod(col, n) + np.mod(row, 2 * n) * n)[take]
        dist[take] = (.5 - r)[take]
    d = np.clip(dist / .035, 0, 1)
    tone = each(k, ident)
    cloud = k.fbm(4, 60, 1.4)
    c = np.ones((*k.u.shape, 3), np.float32) * np.array([196, 206, 200]) / 255
    c *= (.72 + .32 * tone + .10 * (cloud - .5))[..., None] * (.55 + .45 * d)[..., None]
    return c, .62 + .22 * np.sqrt(np.clip(dist / .2, 0, 1)) * (d > 0), .16 + .10 * tone + .4 * (1 - d), .6 + .4 * d, np.zeros_like(d), np.ones_like(d), .8, 1.2


def write(out, name, made):
    c, h, r, ao, metal, mask, strength, tile = made
    c = np.clip(c, 0, 1)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N / tile * .004 * strength
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N / tile * .004 * strength
    n = np.stack([-gx, -gy, np.ones_like(h)], -1)          # DirectX: green points down the picture
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    byte = lambda a: np.clip(np.asarray(a) * 255 + .5, 0, 255).astype(np.uint8)
    put = lambda s, a: cv2.imwrite(os.path.join(out, f"T_campus_{name}_{s}.png"), a)
    put("BC", np.dstack([byte(c)[..., ::-1], byte(mask)]))
    put("N", byte(n * .5 + .5)[..., ::-1])
    o = np.dstack([byte(ao), byte(r), byte(metal), byte(h)])
    put("ORMH", o[..., [2, 1, 0, 3]])
    lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    json.dump(dict(tile_m=tile, mean_linear=[round(float(v), 4) for v in lin.reshape(-1, 3).mean(0)]), open(os.path.join(out, f"T_campus_{name}.json"), "w"))
    print(name, "done")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--out", required=True)
    a.add_argument("--only", default="")
    a = a.parse_args()
    for i, f in enumerate((bamboo, bamboo_v, ceramic, glaze, slab, petals)):
        if not a.only or f.__name__ in a.only.split(","):
            write(a.out, f.__name__, f(Kit(N, 420 + i)))
