"""Procedural, tileable PBR surfaces for Perfect World.

Every surface here is synthesised from code: no photographs, scans or third-party images, so there is nothing to
license. Each one writes three PNG files that the Unreal import step understands:

  T_<name>_BC.png    base colour (sRGB); alpha is the tint mask (1 = takes the wall colour, 0 = keeps its own)
  T_<name>_N.png     tangent-space normal, DirectX convention (green points down)
  T_<name>_ORMH.png  linear: R ambient occlusion, G roughness, B metallic, A height

Textures wrap in both directions. Usage:
  python pw_surfaces.py --out <dir> [--size 2048] [--only name,name] [--preview sheet.png]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import cv2
import numpy as np

SURFACES = {}


def surface(fn):
    SURFACES[fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- tileable building blocks
class Kit:
    def __init__(self, size: int, seed: int):
        self.n = size
        self.rng = np.random.default_rng(seed)
        axis = (np.arange(size, dtype=np.float32) + 0.5) / size
        self.u, self.v = np.meshgrid(axis, axis)

    def fbm(self, lo: float, hi: float, slope: float = 1.6, aspect: float = 1.0) -> np.ndarray:
        """Band-limited noise from filtered white noise; the FFT makes it wrap. Values are roughly 0..1, mean 0.5.
        lo and hi are cycles per tile. aspect > 1 makes features long along v (grain, streaks); below 1, along u."""
        n = self.n
        white = self.rng.standard_normal((n, n)).astype(np.float32)
        fx = np.fft.rfftfreq(n, 1.0 / n)[None, :]
        fy = np.fft.fftfreq(n, 1.0 / n)[:, None] * aspect
        f = np.sqrt(fx * fx + fy * fy)
        amp = np.where((f >= lo) & (f <= hi), np.maximum(f, 1e-6) ** -slope, 0.0)
        out = np.fft.irfft2(np.fft.rfft2(white) * amp, s=(n, n)).astype(np.float32)
        return np.clip(0.5 + out / (out.std() * 6.0 + 1e-9), 0.0, 1.0)

    def warp(self, image: np.ndarray, amount: float, lo: float = 3, hi: float = 24) -> np.ndarray:
        n = self.n
        dx = (self.fbm(lo, hi) - 0.5) * 2 * amount * n
        dy = (self.fbm(lo, hi) - 0.5) * 2 * amount * n
        mx = np.mod(np.arange(n, dtype=np.float32)[None, :] + dx, n).astype(np.float32)
        my = np.mod(np.arange(n, dtype=np.float32)[:, None] + dy, n).astype(np.float32)
        padded = cv2.copyMakeBorder(image, 0, 1, 0, 1, cv2.BORDER_WRAP)
        return cv2.remap(padded, mx, my, cv2.INTER_LINEAR)

    def cells(self, count: int, jitter: float = 1.0):
        """Wrapping Worley cells on a jittered grid: distance to nearest, to second nearest, and a random id per cell."""
        n, g = self.n, count
        px = (np.arange(g)[None, :] + 0.5 + (self.rng.random((g, g)) - 0.5) * jitter) / g
        py = (np.arange(g)[:, None] + 0.5 + (self.rng.random((g, g)) - 0.5) * jitter) / g
        ident = self.rng.random((g, g)).astype(np.float32)
        cx = np.minimum((self.u * g).astype(np.int32), g - 1)
        cy = np.minimum((self.v * g).astype(np.int32), g - 1)
        d1 = np.full((n, n), 9.0, np.float32)
        d2 = np.full((n, n), 9.0, np.float32)
        who = np.zeros((n, n), np.float32)
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                gx, gy = (cx + ox) % g, (cy + oy) % g
                dx = np.abs(self.u - px[gy, gx]); dx = np.minimum(dx, 1 - dx)
                dy = np.abs(self.v - py[gy, gx]); dy = np.minimum(dy, 1 - dy)
                d = np.sqrt(dx * dx + dy * dy).astype(np.float32) * g
                closer = d < d1
                d2 = np.where(closer, d1, np.minimum(d2, d))
                who = np.where(closer, ident[gy, gx], who)
                d1 = np.where(closer, d, d1)
        return d1, d2, who

    def blur(self, image: np.ndarray, sigma: float) -> np.ndarray:
        pad = int(min(self.n - 1, max(2, round(sigma * 3))))
        big = cv2.copyMakeBorder(image, pad, pad, pad, pad, cv2.BORDER_WRAP)
        return cv2.GaussianBlur(big, (0, 0), sigma)[pad:-pad, pad:-pad]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 and np.ndim(a) != 2 or np.ndim(t) == 2 and np.ndim(b) == 3 else t
    return a * (1 - t) + b * t


def rgb(r, g, b):
    return np.array([r, g, b], np.float32) / 255.0


def flat(k: Kit, colour):
    return np.broadcast_to(np.asarray(colour, np.float32), (k.n, k.n, 3)).copy()


def finish(k: Kit, colour, tint, height, rough, metal=0.0, depth_mm=3.0, tile_m=2.0, ao_strength=1.0):
    """Height is 0..1 and spans depth_mm; the normal strength follows from the real size of the tile."""
    n = k.n
    texel_mm = tile_m * 1000.0 / n
    h = height.astype(np.float32) * depth_mm
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * texel_mm)
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * texel_mm)
    nrm = np.dstack([-gx, -gy, np.ones_like(gx)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    occlusion = np.zeros_like(h)
    for radius_mm, weight in ((4, 0.5), (16, 0.3), (60, 0.2)):
        s = max(1.0, radius_mm / texel_mm)
        occlusion += weight * np.clip((k.blur(h, s) - h) / (radius_mm * 0.35), 0, 1)
    ao = np.clip(1 - occlusion * ao_strength, 0.25, 1)
    full = lambda x: np.broadcast_to(np.asarray(x, np.float32), (n, n))
    return dict(bc=np.clip(colour, 0, 1), tint=np.clip(full(tint), 0, 1), n=nrm, ao=ao,
                rough=np.clip(full(rough), 0.04, 1), metal=full(metal), h=np.clip(height, 0, 1), tile_m=tile_m)


# ---------------------------------------------------------------- walls
def _plaster_base(k: Kit):
    trowel = k.warp(k.fbm(2, 14, 1.8, aspect=0.45), 0.02)
    grain = k.fbm(140, 900, 0.55)
    lumps = k.fbm(18, 90, 1.2)
    return trowel, grain, lumps


@surface
def limewash_aged(k: Kit):
    """Lime wash over lime plaster: brushed coats, chalking, hairline cracks, paint lost where damp sits. Tile 3 m."""
    trowel, grain, lumps = _plaster_base(k)
    brush = k.warp(k.fbm(20, 260, 1.0, aspect=0.12), 0.006)
    d1, d2, _ = k.cells(9)
    crack_line = k.warp(np.clip(1 - (d2 - d1) * 26, 0, 1), 0.022, 4, 60)
    cracks = crack_line * smooth(0.52, 0.66, k.fbm(2, 6))
    damp = k.warp(k.fbm(2, 9, 1.7), 0.03, 6, 40)
    loss = smooth(0.625, 0.655, damp + (lumps - 0.5) * 0.16 + (grain - 0.5) * 0.10)
    rim = np.clip(k.blur(loss, k.n / 340) - loss, 0, 1)
    old_coat = smooth(0.575, 0.60, damp + (lumps - 0.5) * 0.2) * (1 - loss)
    coat = flat(k, rgb(232, 228, 218)) * (0.90 + 0.13 * brush + 0.06 * (trowel - 0.5))[..., None]
    coat = mix(coat, flat(k, rgb(214, 210, 202)), old_coat * 0.55)
    under = flat(k, rgb(168, 154, 134)) * (0.78 + 0.34 * lumps + 0.18 * (grain - 0.5))[..., None]
    grime = smooth(0.50, 0.80, k.fbm(3, 30, 1.4)) * 0.16
    colour = mix(coat, under, loss) * (1 - grime)[..., None]
    colour *= (1 - 0.55 * cracks)[..., None]
    height = 0.55 + 0.16 * (trowel - 0.5) + 0.09 * (lumps - 0.5) + 0.05 * (grain - 0.5) + 0.03 * (brush - 0.5)
    height = height - 0.22 * loss - 0.02 * old_coat + 0.10 * rim - 0.20 * cracks
    rough = 0.86 + 0.06 * (grain - 0.5) + 0.05 * loss
    return finish(k, colour, (1 - loss) * (1 - 0.35 * old_coat), height, rough, depth_mm=7, tile_m=3.0)


@surface
def plaster_painted(k: Kit):
    """Sound exterior emulsion on cement plaster, slightly soiled. Tile 3 m."""
    trowel, grain, lumps = _plaster_base(k)
    colour = flat(k, rgb(236, 233, 226)) * (0.95 + 0.07 * (trowel - 0.5) + 0.05 * (grain - 0.5))[..., None]
    soil = smooth(0.35, 0.95, k.warp(k.fbm(2, 90, 1.2), 0.015)) * 0.20
    colour *= (1 - soil)[..., None]
    height = 0.5 + 0.22 * (trowel - 0.5) + 0.12 * (lumps - 0.5) + 0.10 * (grain - 0.5)
    return finish(k, colour, 1.0, height, 0.74 + 0.10 * (grain - 0.5), depth_mm=3.2, tile_m=3.0)


@surface
def plaster_interior(k: Kit):
    """Interior distemper: soft roller stipple, faint patches. Tile 2.5 m."""
    trowel, _, lumps = _plaster_base(k)
    stipple = k.fbm(220, 620, 0.2)
    colour = flat(k, rgb(238, 235, 228)) * (0.97 + 0.05 * (trowel - 0.5) + 0.03 * (lumps - 0.5))[..., None]
    height = 0.5 + 0.16 * (trowel - 0.5) + 0.22 * (stipple - 0.5)
    return finish(k, colour, 1.0, height, 0.82 + 0.06 * (stipple - 0.5), depth_mm=1.3, tile_m=2.5)


@surface
def brick_exposed(k: Kit):
    """Old hand-made brick in lime mortar, English-bond rhythm simplified to stretchers. Tile 2 m: 8 x 26 bricks."""
    cols, rows = 8, 26
    wobble = lambda s: (k.fbm(4, 40, 1.4) - 0.5) * s
    y = k.v * rows + wobble(0.16)
    row = np.floor(y).astype(int)
    x = k.u * cols + 0.5 * (row % 2) + wobble(0.10)
    col = np.floor(x).astype(int)
    fx, fy = x - col, y - row
    edge = np.minimum(np.minimum(fx, 1 - fx) * (2000 / cols), np.minimum(fy, 1 - fy) * (2000 / rows))
    lumps, grain = k.fbm(20, 160, 1.1), k.fbm(200, 900, 0.5)
    brick = smooth(3.5, 8.5, edge + (lumps - 0.5) * 7)
    lut = k.rng.random((rows, cols, 3)).astype(np.float32)
    pick = lut[np.mod(row, rows), np.mod(col, cols)]
    tone = rgb(158, 78, 56)[None, None] * (0.72 + 0.50 * pick[..., :1]) + (pick[..., 1:2] - 0.5) * rgb(34, 22, 12)
    face = tone * (0.80 + 0.42 * lumps + 0.20 * (grain - 0.5))[..., None]
    mortar = flat(k, rgb(172, 160, 140)) * (0.78 + 0.36 * grain)[..., None]
    soot = smooth(0.40, 0.95, k.fbm(2, 60, 1.3)) * 0.45
    colour = mix(mortar, face, brick) * (1 - soot)[..., None]
    spall = smooth(0.70, 0.78, lumps * 0.7 + pick[..., 2] * 0.45) * brick
    height = 0.30 + brick * (0.44 + 0.12 * (pick[..., 0] - 0.5)) + 0.16 * (lumps - 0.5) + 0.05 * (grain - 0.5) - 0.16 * spall
    return finish(k, colour, brick, height, 0.88 + 0.08 * (grain - 0.5), depth_mm=12, tile_m=2.0)


@surface
def cement_render(k: Kit):
    """Bare grey cement render with algae shadowing, used on parapets, tanks and back walls. Tile 3 m."""
    trowel, grain, lumps = _plaster_base(k)
    colour = flat(k, rgb(142, 138, 130)) * (0.84 + 0.22 * (trowel - 0.5) + 0.16 * (lumps - 0.5) + 0.14 * (grain - 0.5) + 0.08)[..., None]
    algae = smooth(0.40, 0.92, k.warp(k.fbm(2, 60, 1.25), 0.03)) * (0.45 + 0.9 * k.fbm(30, 400, 0.8))
    colour = mix(colour, colour * rgb(112, 116, 96) * 1.35, np.clip(algae * 1.1, 0, 1))
    pits = smooth(0.70, 0.78, k.fbm(120, 420, 0.4))
    height = 0.55 + 0.20 * (trowel - 0.5) + 0.16 * (lumps - 0.5) + 0.10 * (grain - 0.5) - 0.22 * pits
    return finish(k, colour, 1.0, height, 0.90 - 0.05 * algae, depth_mm=5, tile_m=3.0)


# ---------------------------------------------------------------- floors and ground
@surface
def mosaic_floor(k: Kit):
    """Cast 'mosaic' (terrazzo) flooring of Kolkata homes: marble chips in a cream cement ground, 30 cm tiles. Tile 1.2 m."""
    ground = flat(k, rgb(206, 196, 172)) * (0.94 + 0.12 * k.fbm(3, 40, 1.2))[..., None]
    colour, chip_mask = ground, np.zeros((k.n, k.n), np.float32)
    chips = [rgb(236, 230, 216), rgb(150, 92, 70), rgb(82, 84, 80), rgb(186, 160, 118), rgb(112, 124, 104)]
    for count, keep, radius in ((34, 0.62, 0.40), (62, 0.55, 0.42), (120, 0.42, 0.44)):
        d1, d2, who = k.cells(count, 0.95)
        shape = d1 + 0.16 * (k.fbm(count * 0.8, count * 2.6, 0.9) - 0.5) * 2
        inside = smooth(radius, radius - 0.06, shape) * (who < keep) * (1 - chip_mask)
        index = np.minimum((who / keep * len(chips)).astype(int), len(chips) - 1)
        tone = np.stack(chips)[index] * (0.86 + 0.26 * k.fbm(40, 300, 0.8))[..., None]
        colour = mix(colour, tone, inside)
        chip_mask = np.maximum(chip_mask, inside)
    fx, fy = np.mod(k.u * 4, 1), np.mod(k.v * 4, 1)
    joint = 1 - smooth(1.0, 2.1, np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * 300)
    wear = k.fbm(2, 10, 1.5)
    colour = mix(colour, flat(k, rgb(96, 88, 76)), joint * 0.8) * (0.93 + 0.12 * (wear - 0.5) + 0.03)[..., None]
    height = 0.8 - 0.35 * joint + 0.02 * chip_mask
    rough = 0.34 + 0.20 * (wear - 0.35) + 0.4 * joint + 0.05 * (1 - chip_mask)
    return finish(k, colour, 0.0, height, rough, depth_mm=1.6, tile_m=1.2)


@surface
def red_oxide_floor(k: Kit):
    """Polished red-oxide cement floor: cloudy pigment, trowel burnish, crazing, worn paths. Tile 2.4 m."""
    cloud, fine = k.warp(k.fbm(2, 26, 1.4), 0.03), k.fbm(60, 500, 0.7)
    d1, d2, _ = k.cells(16)
    craze = k.warp(np.clip(1 - (d2 - d1) * 44, 0, 1), 0.012, 6, 70) * smooth(0.45, 0.62, k.fbm(2, 8))
    colour = mix(flat(k, rgb(112, 36, 28)), flat(k, rgb(152, 62, 46)), cloud) * (0.92 + 0.16 * fine)[..., None]
    wear = smooth(0.55, 0.78, k.fbm(2, 7, 1.6))
    colour = mix(colour, flat(k, rgb(158, 92, 74)), wear * 0.45) * (1 - 0.45 * craze)[..., None]
    height = 0.7 + 0.12 * (cloud - 0.5) + 0.05 * (fine - 0.5) - 0.35 * craze
    rough = 0.28 + 0.16 * wear + 0.10 * (fine - 0.5) + 0.25 * craze
    return finish(k, colour, 1.0, height, rough, depth_mm=1.2, tile_m=2.4)


@surface
def asphalt_lane(k: Kit):
    """Patched lane asphalt: exposed aggregate, tar seams, dust in the hollows. Tile 3 m."""
    d1, d2, who = k.cells(230, 0.95)
    stone = smooth(0.62, 0.30, d1)
    polish = k.fbm(2, 12, 1.6)
    bitumen = flat(k, rgb(52, 51, 50)) * (0.86 + 0.3 * k.fbm(20, 300, 0.8))[..., None]
    grit = flat(k, rgb(116, 111, 104)) * (0.62 + 0.62 * who)[..., None]
    colour = mix(bitumen, grit, stone * (0.35 + 0.5 * polish))
    e1, e2, _ = k.cells(5)
    seam = k.warp(np.clip(1 - (e2 - e1) * 34, 0, 1), 0.03, 4, 70) * smooth(0.46, 0.60, k.fbm(2, 5))
    dust = smooth(0.50, 0.78, k.warp(k.fbm(2, 20, 1.5), 0.03)) * (1 - 0.6 * stone)
    colour = mix(colour, flat(k, rgb(138, 122, 98)), dust * 0.55)
    colour = mix(colour, flat(k, rgb(30, 29, 29)), seam * 0.85)
    dips = k.fbm(2, 8, 1.8)
    height = 0.45 + 0.24 * (dips - 0.5) + 0.20 * stone * (0.6 + 0.4 * who) - 0.22 * seam
    rough = 0.88 - 0.12 * polish * stone + 0.06 * dust - 0.18 * seam
    return finish(k, colour, 1.0, height, rough, depth_mm=9, tile_m=3.0)


@surface
def footpath_slab(k: Kit):
    """Pressed-concrete footpath slabs, 30 cm, uneven and stained. Tile 2.4 m."""
    g = 8
    gx, gy = np.floor(k.u * g).astype(int), np.floor(k.v * g).astype(int)
    fx, fy = k.u * g - gx, k.v * g - gy
    rnd = k.rng.random((g, g, 4)).astype(np.float32)[gy, gx]
    lumps, grain = k.fbm(16, 140, 1.1), k.fbm(200, 900, 0.5)
    edge = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * 300 + (lumps - 0.5) * 6
    slab = smooth(2.5, 7.0, edge)
    groove = smooth(0.40, 0.48, np.maximum(np.abs(np.mod(fx * 6, 1) - 0.5), np.abs(np.mod(fy * 6, 1) - 0.5))) * slab
    base = mix(flat(k, rgb(150, 143, 130)), flat(k, rgb(164, 122, 100)), (rnd[..., 0] > 0.72) * 0.55)
    colour = base * (0.76 + 0.26 * rnd[..., 1] + 0.16 * (lumps - 0.5) + 0.14 * (grain - 0.5))[..., None]
    stain = smooth(0.42, 0.95, k.warp(k.fbm(2, 70, 1.25), 0.02)) * 0.14  # swept: stronger marks read as fallen shadows
    colour = mix(flat(k, rgb(78, 72, 60)), colour * (1 - stain)[..., None], slab)
    tilt = (rnd[..., 2] - 0.5) * (fx - 0.5) + (rnd[..., 3] - 0.5) * (fy - 0.5)
    height = 0.28 + 0.50 * slab + 0.20 * tilt * slab + 0.08 * (lumps - 0.5) + 0.04 * (grain - 0.5) - 0.12 * groove
    return finish(k, colour, slab, height, 0.84 + 0.08 * (grain - 0.5), depth_mm=10, tile_m=2.4)


@surface
def tile_glazed(k: Kit):
    """Glazed ceramic wall tile of a Kolkata kitchen or washroom: 20 cm, hand-set, cement grout. Tintable. Tile 1.2 m."""
    g = 6
    gx, gy = np.floor(k.u * g).astype(int), np.floor(k.v * g).astype(int)
    fx, fy = k.u * g - gx, k.v * g - gy
    rnd = k.rng.random((g, g, 5)).astype(np.float32)[gy, gx]
    # Each tile sits a millimetre off its neighbours, so the joint is never a perfect grid.
    ex = np.minimum(fx + (rnd[..., 3] - 0.5) * 0.008, 1 - fx) * 200
    ey = np.minimum(fy + (rnd[..., 4] - 0.5) * 0.008, 1 - fy) * 200
    corner = np.hypot(np.maximum(4 - ex, 0), np.maximum(4 - ey, 0))
    glaze = smooth(3.0, 1.8, corner)
    ripple, stain = k.fbm(8, 40, 1.4), k.warp(k.fbm(3, 40, 1.3), 0.02)
    colour = flat(k, rgb(234, 233, 228)) * (0.93 + 0.07 * rnd[..., 0] + 0.03 * (ripple - 0.5))[..., None]
    grout = flat(k, rgb(150, 144, 132)) * (0.62 + 0.55 * stain)[..., None]
    film = smooth(0.30, 0.95, stain) * 0.04
    colour = mix(grout, colour * (1 - film)[..., None], glaze)
    tilt = ((rnd[..., 1] - 0.5) * (fx - 0.5) + (rnd[..., 2] - 0.5) * (fy - 0.5)) * 0.5
    height = 0.25 + glaze * (0.5 + tilt + 0.05 * (ripple - 0.5))
    rough = 0.85 - glaze * (0.70 - 0.6 * film - 0.05 * (ripple - 0.5))
    return finish(k, colour, glaze, height, rough, depth_mm=1.6, tile_m=1.2)


@surface
def foliage_mass(k: Kit):
    """A dense crown seen from outside: overlapping leaves over dark gaps. For distant or block-built greenery only;
    near trees are meshes. Tintable. Tile 1.5 m, leaves about 7 cm."""
    n = k.n
    colour, height = np.zeros((n, n), np.float32) + 0.10, np.zeros((n, n), np.float32)
    lean = np.zeros((n, n), np.float32)
    along = np.linspace(0, 1, 9)
    edge = np.sin(np.pi * along ** 0.8) * 0.28
    leaf = np.concatenate([np.stack([along - 0.5, edge], 1), np.stack([along[::-1] - 0.5, -edge[::-1]], 1)])
    total = 5200
    for i in range(total):
        depth = i / total
        size = (0.045 + 0.045 * k.rng.random()) / 1.5 * n
        angle = np.pi / 2 + k.rng.normal(0, 0.8)
        turn = np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])
        centre, tone = k.rng.random(2) * n, (0.16 + 0.70 * depth ** 1.4) * (0.72 + 0.5 * k.rng.random())
        shape = (leaf * size) @ turn
        vein = (np.array([[-0.5, 0], [0.45, 0]]) * size) @ turn
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                at = centre + (ox, oy)
                if -size < at[0] < n + size and -size < at[1] < n + size:
                    pts = np.round((shape + at) * 16).astype(np.int32)
                    cv2.fillPoly(colour, [pts], float(tone), cv2.LINE_AA, 4)
                    cv2.fillPoly(height, [pts], float(0.15 + 0.8 * depth), cv2.LINE_AA, 4)
                    cv2.fillPoly(lean, [pts], float(k.rng.random()), cv2.LINE_AA, 4)
                    a, b = np.round((vein + at) * 16).astype(int)
                    cv2.line(colour, tuple(map(int, a)), tuple(map(int, b)), float(tone * 1.25), 1, cv2.LINE_AA, 4)
    base = mix(flat(k, rgb(118, 138, 84)), flat(k, rgb(150, 156, 92)), lean)
    shade = np.clip(colour * (0.9 + 0.2 * k.fbm(40, 300, 0.8)), 0, 1.15)[..., None]
    tilt = height + 0.05 * (lean - 0.5)
    return finish(k, base * shade, 1.0, tilt, 0.52 + 0.18 * lean, depth_mm=22, tile_m=1.5, ao_strength=1.6)


# ---------------------------------------------------------------- wood, metal, cloth
@surface
def shutter_paint(k: Kit):
    """Oil paint on old teak, kept up by its owner: brush marks, hairline checks along the grain, a few slim chips.
    Tile 1 m."""
    fibre = k.warp(k.fbm(30, 700, 0.8, aspect=18), 0.004)
    brush, coat = k.fbm(60, 500, 0.9, aspect=14), k.fbm(4, 60, 1.3)
    checks = smooth(0.80, 0.90, k.warp(k.fbm(40, 420, 0.7, aspect=26), 0.003))
    # Paint lets go along the open grain, so a chip is a narrow sliver and never a round patch. Slivers gather in a few
    # weak places and leave most of the metre clean, so the tile does not read as a pattern.
    weak = smooth(0.62, 0.74, k.fbm(2, 5, 1.0))
    chips = smooth(0.835, 0.850, k.warp(k.fbm(22, 160, 0.9, aspect=7), 0.004, 20, 120) + (fibre - 0.5) * 0.16 - 0.30 * (1 - weak))
    paint = flat(k, rgb(226, 226, 222)) * (0.93 + 0.07 * coat + 0.08 * (brush - 0.5))[..., None]
    wood = flat(k, rgb(92, 72, 54)) * (0.62 + 0.62 * fibre)[..., None]
    colour = mix(paint, wood, chips) * (1 - 0.30 * checks)[..., None]
    height = 0.6 + 0.08 * (brush - 0.5) + 0.05 * (fibre - 0.5) + 0.05 * (coat - 0.5) - 0.18 * chips - 0.12 * checks
    return finish(k, colour, 1 - chips, height, 0.44 + 0.36 * chips + 0.14 * (coat - 0.5) + 0.10 * checks, depth_mm=1.2, tile_m=1.0)


@surface
def teak_oiled(k: Kit):
    """Furniture teak: long figure, dark latewood lines, hand-polish. Tile 1.2 m, grain runs along v."""
    warpx = (k.fbm(1, 9, 1.7, aspect=5) - 0.5) * 2.6 + (k.fbm(8, 60, 1.2, aspect=12) - 0.5) * 0.35
    # 17 whole rings per tile plus a periodic warp keeps the figure tileable; latewood is a thin dark line, not a sine
    phase = np.mod(k.u * 17 + warpx, 1.0)
    rings = np.clip(phase ** 2.2 - smooth(0.93, 1.0, phase) * 1.0, 0, 1)
    fibre = k.fbm(60, 900, 0.7, aspect=30)
    pores = smooth(0.70, 0.84, k.fbm(160, 900, 0.4, aspect=16))
    tone = np.clip(0.85 - 0.62 * rings + 0.55 * (fibre - 0.5) + 0.35 * (k.fbm(2, 12, 1.4, aspect=6) - 0.5), 0, 1)
    colour = mix(flat(k, rgb(84, 50, 30)), flat(k, rgb(150, 100, 60)), tone) * (1 - 0.35 * pores)[..., None]
    polish = k.fbm(2, 14, 1.5)
    height = 0.6 + 0.10 * (fibre - 0.5) - 0.25 * pores
    return finish(k, colour, 1.0, height, 0.40 + 0.16 * (polish - 0.5) + 0.18 * pores, depth_mm=0.7, tile_m=1.2)


def _scratches(k: Kit, count, longest_m, tile_m, width_px=1):
    """Thin straight scuffs at random angles, mostly shallow slopes, that wrap round the tile. Returns 0..1."""
    n, canvas = k.n, np.zeros((k.n, k.n), np.float32)
    for _ in range(count):
        x, y = k.rng.random(2) * n
        length = (0.15 + 0.85 * k.rng.random() ** 2) * longest_m / tile_m * n
        angle = k.rng.normal(0, 0.5) + (np.pi / 2 if k.rng.random() < 0.3 else 0)
        dx, dy = np.cos(angle) * length, np.sin(angle) * length
        level = float(0.25 + 0.75 * k.rng.random())
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                cv2.line(canvas, (int(x + ox), int(y + oy)), (int(x + dx + ox), int(y + dy + oy)), level, width_px, cv2.LINE_AA)
    return canvas


def _chips(k: Kit, count, small_mm, large_mm, tile_m):
    """Irregular paint chips of a given real size, scattered and wrapping. Returns a signed-ish 0..1 mask."""
    n, canvas = k.n, np.zeros((k.n, k.n), np.float32)
    for _ in range(count):
        centre = k.rng.random(2) * n
        radius = (small_mm + (large_mm - small_mm) * k.rng.random() ** 2.5) / 2000 / tile_m * n
        turn = np.linspace(0, 2 * np.pi, 11)[:-1]
        spread = radius * (0.55 + 0.6 * k.rng.random(10))
        shape = np.stack([np.cos(turn) * spread * (0.7 + 0.6 * k.rng.random()), np.sin(turn) * spread], 1)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                points = shape + centre + (ox, oy)
                if points.max() > 0 and points.min() < n:
                    cv2.fillPoly(canvas, [np.round(points * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
    return canvas


@surface
def steel_painted(k: Kit):
    """Maintained enamel on sheet steel (almirahs, desks, grilles, vehicles): tintable, slight orange peel, fine
    scuffs, a few 2 to 8 mm chips down to dark primer. Tile 1.5 m."""
    peel, tone = k.fbm(110, 340, 0.5), k.fbm(2, 14, 1.5)
    scuff, chip = _scratches(k, 170, 0.16, 1.5), _chips(k, 26, 2, 8, 1.5)
    chip = chip * smooth(0.25, 0.45, k.fbm(120, 700, 0.5) + 0.12)
    primer = flat(k, rgb(70, 54, 46)) * (0.8 + 0.4 * k.fbm(80, 600, 0.6))[..., None]
    paint = flat(k, rgb(228, 228, 226)) * (0.965 + 0.05 * (tone - 0.5) + 0.05 * scuff)[..., None]
    colour = mix(paint, primer, chip)
    height = 0.6 + 0.06 * (peel - 0.5) - 0.05 * scuff - 0.16 * chip
    rough = 0.34 + 0.10 * (tone - 0.5) + 0.04 * (peel - 0.5) + 0.14 * scuff + 0.34 * chip
    return finish(k, colour, 1 - chip, height, rough, depth_mm=0.8, tile_m=1.5)


@surface
def steel_worn(k: Kit):
    """The same enamel after twenty monsoons: roller shutters, old gates, roof tanks. Chalked paint, sparse dark rust
    with a thin run below it, most of the sheet still sound. Tile 2 m; image down is down."""
    peel, tone = k.fbm(140, 450, 0.5), k.fbm(2, 18, 1.4)
    scuff = _scratches(k, 220, 0.22, 2.0)
    field = k.warp(k.fbm(3, 26, 1.0), 0.02, 6, 60) + (k.fbm(60, 420, 0.7) - 0.5) * 0.22
    rust = np.maximum(smooth(0.865, 0.89, field), _chips(k, 60, 3, 14, 2.0) * smooth(0.30, 0.5, k.fbm(90, 600, 0.5) + 0.1))
    # Rain carries a little of each spot straight down: average the mask over the rows above.
    run, reach = np.zeros_like(rust), int(0.14 / 2.0 * k.n)
    for step in range(0, reach, 4):
        run += np.roll(rust, step, 0) * (1 - step / reach) ** 2
    run = np.clip(k.blur(run / (reach / 4) * 2.6 - 0.9 * k.fbm(50, 300, 0.6, aspect=25) + 0.25, 1.0), 0, 0.8) * (1 - rust)
    iron = mix(flat(k, rgb(46, 30, 23)), flat(k, rgb(94, 54, 34)), k.fbm(30, 500, 0.7))
    paint = flat(k, rgb(222, 222, 218)) * (0.94 + 0.14 * (tone - 0.5) + 0.05 * scuff)[..., None]
    # The run stays under the tint mask, so it is a darker, browner version of whatever the sheet is painted.
    colour = mix(paint * (1 - run[..., None] * rgb(70, 105, 130)), iron, rust)
    height = 0.6 + 0.07 * (peel - 0.5) - 0.05 * scuff - 0.12 * rust + 0.16 * rust * (k.fbm(120, 700, 0.4) - 0.5)
    rough = 0.52 + 0.14 * (tone - 0.5) + 0.08 * scuff + 0.36 * rust + 0.10 * run
    return finish(k, colour, 1 - rust, height, rough, depth_mm=1.1, tile_m=2.0)


@surface
def cotton_weave(k: Kit):
    """Plain-weave cotton for clothing, bedding and awnings: tintable. Tile 0.25 m, 160 threads."""
    t = 160
    wx, wy = np.sin(k.u * t * np.pi) ** 2, np.sin(k.v * t * np.pi) ** 2
    over = (np.floor(k.u * t).astype(int) + np.floor(k.v * t).astype(int)) % 2
    thread = np.where(over == 0, wx * (0.55 + 0.45 * wy), wy * (0.55 + 0.45 * wx)).astype(np.float32)
    slub = k.fbm(30, 260, 0.7, aspect=0.2) * 0.5 + k.fbm(30, 260, 0.7, aspect=5) * 0.5
    colour = flat(k, rgb(232, 230, 226)) * (0.72 + 0.26 * thread + 0.16 * (slub - 0.5))[..., None]
    return finish(k, colour, 1.0, 0.3 + 0.6 * thread * (0.8 + 0.4 * slub), 0.90, depth_mm=0.35, tile_m=0.25, ao_strength=0.7)


# ---------------------------------------------------------------- output
def write(result, name, out):
    to8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
    bgr = lambda x: x[..., ::-1]
    cv2.imwrite(os.path.join(out, f"T_{name}_BC.png"), np.dstack([to8(bgr(result["bc"])), to8(result["tint"])]))
    cv2.imwrite(os.path.join(out, f"T_{name}_N.png"), to8(bgr(result["n"] * 0.5 + 0.5)))
    cv2.imwrite(os.path.join(out, f"T_{name}_ORMH.png"),
                np.dstack([to8(result["metal"]), to8(result["rough"]), to8(result["ao"]), to8(result["h"])]))
    # The mean linear colour of the tintable part lets the material hit a requested palette colour exactly.
    mask = result["tint"] > 0.5
    linear = np.clip(result["bc"], 0, 1) ** 2.2
    mean = linear[mask].mean(0) if mask.mean() > 0.02 else linear.reshape(-1, 3).mean(0)
    with open(os.path.join(out, f"T_{name}.json"), "w", encoding="utf-8") as handle:
        json.dump(dict(tile_m=result["tile_m"], mean_linear=[round(float(c), 4) for c in mean]), handle)


def preview(result, size=420):
    """A quick lit swatch (one low sun, a little sky) so a person can judge the surface without opening Unreal."""
    n = result["n"]
    sun = np.array([-0.55, -0.45, 0.70]); sun /= np.linalg.norm(sun)
    half = sun + np.array([0, 0, 1.0]); half /= np.linalg.norm(half)
    diffuse = np.clip((n * sun).sum(2), 0, 1)
    gloss = 2 / np.clip(result["rough"], 0.05, 1) ** 4 - 2
    spec = np.clip((n * half).sum(2), 0, 1) ** np.clip(gloss, 1, 4000) * (gloss + 8) / 90 * 0.04
    lin = np.clip(result["bc"], 0, 1) ** 2.2
    lit = lin * (diffuse * 1.05 + 0.20 * result["ao"])[..., None] + np.clip(spec, 0, 2)[..., None] * 0.35
    img = np.clip(lit / (1 + 0.25 * lit), 0, 1) ** (1 / 2.2)
    return cv2.resize(np.round(img * 255).astype(np.uint8)[..., ::-1], (size, size), interpolation=cv2.INTER_AREA)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", type=int, default=2048)
    ap.add_argument("--only", default="")
    ap.add_argument("--preview", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    names = [x for x in a.only.split(",") if x] or list(SURFACES)
    unknown = [x for x in names if x not in SURFACES]
    if unknown:
        sys.exit(f"unknown surface: {', '.join(unknown)}")
    tiles = []
    for name in names:
        t = time.time()
        k = Kit(a.size, seed=sum(ord(c) * (i + 7) for i, c in enumerate(name)))
        r = SURFACES[name](k)
        write(r, name, a.out)
        tiles.append((name, preview(r)))
        print(f"{name}: tile {r['tile_m']} m, {time.time() - t:.1f} s", flush=True)
    if a.preview:
        per_row = 5
        rows = []
        for i in range(0, len(tiles), per_row):
            strip = []
            for name, img in tiles[i:i + per_row]:
                card = cv2.copyMakeBorder(img, 6, 30, 6, 6, cv2.BORDER_CONSTANT, value=(24, 24, 24))
                cv2.putText(card, name, (10, card.shape[0] - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (230, 230, 230), 1, cv2.LINE_AA)
                strip.append(card)
            while len(strip) < per_row:
                strip.append(np.full_like(strip[0], 24))
            rows.append(np.hstack(strip))
        cv2.imwrite(a.preview, np.vstack(rows))


if __name__ == "__main__":
    main()
