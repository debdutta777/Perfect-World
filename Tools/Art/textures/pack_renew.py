"""Texture sets of the renewed city (Docs/Kolkata/RENEWED_CITY.md, 4.1 and 5.2): sound, freshly mended versions of Kolkata's old surfaces.

  python pack_renew.py --out <packed textures> [--size 2048] [--only renew_lime,...] [--preview sheet.png]

Same tools, file names and channels as pw_surfaces.py, and as there everything is made from code: no photograph or scan. "Clean" here is
hand made, not factory made: trowel waves, bricks that differ, a stone replaced now and then; no stains, algae, cracks or peeling.
Rows of ../surfaces_renew.json colour these sets. The tint mask leaves joints and stone chips in their own colour.
Needs numpy and OpenCV (D:\\TOOLS\\venvs\\render).
"""
import argparse
import os
import sys

import cv2
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw_surfaces import Kit, finish, flat, mix, preview, rgb, smooth, write  # noqa: E402

SETS = {}


def made(fn):
    SETS[fn.__name__] = fn
    return fn


# ------------------------------------------------------------------ walls
@made
def renew_lime(k):
    """Fresh lime wash on lime plaster: long flat trowel waves, crossed brush strokes, chalk. Tile 3 m."""
    wave = k.warp(k.fbm(4, 8, 1.2, aspect=0.6), 0.02)          # 0.4 to 0.8 m
    lumps, grain = k.fbm(18, 90, 1.2), k.fbm(200, 900, 0.5)
    brush = 0.6 * k.warp(k.fbm(24, 300, 1.0, aspect=0.10), 0.006) + 0.4 * k.warp(k.fbm(24, 300, 1.0, aspect=9.0), 0.006)
    colour = flat(k, rgb(236, 233, 226)) * (0.955 + 0.050 * brush + 0.045 * (wave - 0.5) + 0.020 * (grain - 0.5))[..., None]
    height = 0.5 + 0.46 * (wave - 0.5) + 0.16 * (lumps - 0.5) + 0.05 * (grain - 0.5) + 0.05 * (brush - 0.5)
    return finish(k, colour, 1.0, height, 0.89 + 0.05 * (brush - 0.5), depth_mm=3.4, tile_m=3.0)


@made
def renew_stucco(k):
    """Fine-sanded stucco of cornices and window dressings, drawn along the length with a template. Tile 2 m, grain along V."""
    grain, drawn, lumps = k.fbm(260, 1000, 0.35), k.fbm(30, 420, 1.0, aspect=14.0), k.fbm(6, 40, 1.4)
    colour = flat(k, rgb(234, 231, 222)) * (0.975 + 0.035 * (lumps - 0.5) + 0.030 * (drawn - 0.5) + 0.03 * (grain - 0.5))[..., None]
    height = 0.5 + 0.24 * (lumps - 0.5) + 0.12 * (drawn - 0.5) + 0.10 * (grain - 0.5)
    return finish(k, colour, 1.0, height, 0.80 + 0.05 * (grain - 0.5), depth_mm=1.5, tile_m=2.0)


def _brick_face(k, pick, lumps, grain, base, spread):
    tone = base[None, None] * (1 - spread / 2 + spread * pick[..., :1]) + (pick[..., 1:2] - 0.5) * rgb(20, 13, 8)
    return tone * (0.90 + 0.14 * lumps + 0.12 * (grain - 0.5))[..., None]


@made
def renew_brick(k):
    """Thin old Bengal brick, 230 x 50 mm, cleaned and repointed in lime, English bond: a course of long sides, a course of ends. Tile 1.9 m."""
    rows, tile = 34, 1900.0
    y = k.v * rows + (k.fbm(4, 40, 1.4) - 0.5) * 0.10
    row = np.floor(y).astype(int)
    ends = row % 2 == 1
    cols = np.where(ends, 16, 8)
    x = k.u * cols + np.where(ends, 0.5, 0.0) + 0.25 * ends + (k.fbm(4, 40, 1.4) - 0.5) * 0.05 * cols / 8
    col = np.floor(x).astype(int)
    fx, fy = x - col, y - row
    edge = np.minimum(np.minimum(fx, 1 - fx) * tile / cols, np.minimum(fy, 1 - fy) * tile / rows)
    lumps, grain = k.fbm(20, 160, 1.1), k.fbm(240, 1000, 0.5)
    brick = smooth(2.0, 4.6, edge + (lumps - 0.5) * 2.6)
    pick = k.rng.random((rows, 16, 3)).astype(np.float32)[np.mod(row, rows), np.mod(col, cols)]
    face = _brick_face(k, pick, lumps, grain, rgb(168, 84, 62), 0.30)
    mortar = flat(k, rgb(190, 176, 152)) * (0.93 + 0.12 * grain)[..., None]
    height = brick * (0.70 + 0.14 * (pick[..., 2] - 0.5) + 0.10 * (lumps - 0.5)) + (1 - brick) * (0.30 + 0.08 * grain) + 0.04 * (grain - 0.5)
    return finish(k, mix(mortar, face, brick), brick, height, 0.83 + 0.06 * (1 - brick), depth_mm=6, tile_m=tile / 1000)


# ------------------------------------------------------------------ paint, floors
@made
def renew_paint(k):
    """Oil paint laid on wood or iron by hand: fine brush lines along V, a soft orange-peel, no chip. Tile 1 m."""
    lines, sag, grain = k.fbm(60, 520, 0.7, aspect=22.0), k.fbm(3, 14, 1.3), k.fbm(200, 700, 0.3)
    colour = flat(k, rgb(236, 236, 234)) * (0.97 + 0.045 * (lines - 0.5) + 0.03 * (sag - 0.5))[..., None]
    height = 0.5 + 0.42 * (lines - 0.5) + 0.10 * (sag - 0.5) + 0.06 * (grain - 0.5)
    return finish(k, colour, 1.0, height, 0.38 + 0.09 * (lines - 0.5) + 0.05 * (sag - 0.5), depth_mm=0.34, tile_m=1.0, ao_strength=0.4)


@made
def renew_oxide(k):
    """Red oxide cement floor, burnished with a steel trowel: cloudy, dense, paler where feet pass. Tile 2 m."""
    cloud, fine, swirl = k.warp(k.fbm(2, 14, 1.5), 0.05), k.fbm(40, 400, 0.8), k.warp(k.fbm(10, 120, 1.0, aspect=3.0), 0.05)
    colour = flat(k, rgb(226, 224, 220)) * (0.92 + 0.14 * (cloud - 0.5) + 0.07 * (swirl - 0.5) + 0.05 * (fine - 0.5))[..., None]
    height = 0.5 + 0.30 * (cloud - 0.5) + 0.12 * (swirl - 0.5) + 0.05 * (fine - 0.5)
    return finish(k, colour, 1.0, height, 0.35 + 0.13 * (cloud - 0.5) + 0.07 * (swirl - 0.5), depth_mm=0.9, tile_m=2.0, ao_strength=0.4)


@made
def renew_terrazzo(k):
    """Ground terrazzo of the 1950s to 80s flats: marble chips 3 to 9 mm in cement. Tile 1.2 m. Chips keep their own colour."""
    colour, fine = flat(k, rgb(206, 202, 192)), k.fbm(300, 1000, 0.3)
    colour *= (0.96 + 0.06 * (k.fbm(3, 20, 1.4) - 0.5) + 0.04 * (fine - 0.5))[..., None]
    chips = np.zeros((k.n, k.n), np.float32)
    for count, reach in ((150, 0.36), (230, 0.33)):
        d1, d2, who = k.cells(count)
        chip = smooth(0.05, 0.11, d2 - d1) * (d1 < reach + 0.20 * who) * (who > 0.42)
        tone = np.digitize(who, (0.62, 0.78, 0.90))
        shade = np.stack([rgb(232, 226, 210), rgb(96, 88, 78), rgb(158, 92, 70), rgb(190, 164, 120)])[tone] * (0.90 + 0.18 * who)[..., None]
        colour = mix(colour, shade, chip.astype(np.float32))
        chips = np.maximum(chips, chip.astype(np.float32))
    return finish(k, colour, 1 - chips, 0.5 + 0.05 * chips, 0.30 - 0.05 * chips + 0.05 * (fine - 0.5), depth_mm=0.4, tile_m=1.2, ao_strength=0.3)


# ------------------------------------------------------------------ streets
def _stones(k, cols, rows, tile_m, shift, joint_mm, round_mm, wobble):
    """Rows of cut stone. Returns stone mask, random triple per stone, distance to the joint in mm."""
    y = k.v * rows + (k.fbm(3, 30, 1.4) - 0.5) * wobble
    row = np.floor(y).astype(int)
    x = k.u * cols + shift[np.mod(row, rows)] + (k.fbm(3, 30, 1.4) - 0.5) * wobble
    col = np.floor(x).astype(int)
    fx, fy = x - col, y - row
    ax, ay = np.minimum(fx, 1 - fx) * tile_m * 1000 / cols, np.minimum(fy, 1 - fy) * tile_m * 1000 / rows
    q = np.maximum(round_mm - np.stack([ax, ay]), 0)
    edge = np.where((ax < round_mm) & (ay < round_mm), round_mm - np.hypot(q[0], q[1]), np.minimum(ax, ay))
    pick = k.rng.random((rows, cols, 3)).astype(np.float32)[np.mod(row, rows), np.mod(col, cols)]
    return edge - joint_mm / 2, pick


@made
def renew_flag(k):
    """Sawn and hammered sandstone flags, 600 x 400 mm, broken joints of 5 mm. One in 25 was replaced and is paler. Tile 2.4 m."""
    shift = np.array([0.0, 0.5, 0.22, 0.70, 0.36, 0.84])
    edge, pick = _stones(k, 4, 6, 2.4, shift, 5, 10, 0.010)
    lumps, grain, bed = k.fbm(14, 90, 1.1), k.fbm(180, 1000, 0.4), k.warp(k.fbm(3, 60, 1.3, aspect=0.12), 0.02)
    stone = smooth(-1.2, 1.4, edge + (grain - 0.5) * 2.0)
    new = (pick[..., 2] > 0.955) * 0.10
    tone = rgb(212, 203, 186)[None, None] * (0.88 + 0.17 * pick[..., :1]) + (pick[..., 1:2] - 0.5) * rgb(14, 7, -6)
    face = tone * (0.95 + new + 0.09 * (bed - 0.5) + 0.08 * (lumps - 0.5) + 0.07 * (grain - 0.5))[..., None]
    sand = flat(k, rgb(150, 138, 116)) * (0.86 + 0.24 * grain)[..., None]
    height = stone * (0.66 + 0.10 * (pick[..., 1] - 0.5) + 0.20 * (lumps - 0.5) + 0.12 * (grain - 0.5) + 0.10 * smooth(0, 12, edge)) + (1 - stone) * 0.24
    return finish(k, mix(sand, face, stone), stone, height, 0.74 + 0.10 * (1 - stone) + 0.05 * (grain - 0.5), depth_mm=4.5, tile_m=2.4)


@made
def renew_sett(k):
    """Granite setts, 100 x 100 mm, worn round by wheels and shoes, sand joints. Tile 1.6 m."""
    shift = np.tile([0.0, 0.5], 8) + k.rng.uniform(-0.08, 0.08, 16)
    edge, pick = _stones(k, 16, 16, 1.6, shift, 8, 18, 0.10)
    lumps, grain = k.fbm(30, 140, 1.0), k.fbm(240, 1000, 0.3)
    stone = smooth(-1.0, 2.2, edge + (lumps - 0.5) * 2.0)
    speck = smooth(0.60, 0.70, grain) * 0.16 - smooth(0.62, 0.72, k.fbm(240, 1000, 0.3)) * 0.26
    tone = rgb(206, 200, 190)[None, None] * (0.84 + 0.22 * pick[..., :1]) + (pick[..., 1:2] - 0.5) * rgb(16, 6, -10)
    face = tone * (0.96 + speck + 0.08 * (lumps - 0.5))[..., None]
    sand = flat(k, rgb(150, 138, 116)) * (0.84 + 0.26 * grain)[..., None]
    dome = smooth(-2, 30, edge)
    height = stone * (0.42 + 0.40 * dome + 0.16 * (pick[..., 2] - 0.5) + 0.10 * (lumps - 0.5)) + (1 - stone) * (0.16 + 0.08 * grain)
    return finish(k, mix(sand, face, stone), stone, height, 0.72 - 0.10 * dome * stone + 0.12 * (1 - stone), depth_mm=9, tile_m=1.6)


@made
def renew_brickedge(k):
    """Brick on edge laid in herringbone, 225 x 75 mm, sand joints: the shared streets of the north. Tile 1.8 m."""
    units, tile = 24, 1800.0
    x, y = k.u * units, k.v * units
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    phase = np.mod(i - j, 6)
    lying = phase < 3
    along = np.where(lying, x - i + phase, y - j + (5 - phase))       # 0..3 units along the brick
    across = np.where(lying, y - j, x - i)
    first_i, first_j = np.where(lying, i - phase, i), np.where(lying, j, j - (5 - phase))
    unit = tile / units
    lumps, grain = k.fbm(20, 160, 1.1), k.fbm(240, 1000, 0.4)
    edge = np.minimum(np.minimum(along, 3 - along), np.minimum(across, 1 - across)) * unit - 2.5 + (lumps - 0.5) * 2.4
    brick = smooth(-0.8, 2.0, edge)
    pick = k.rng.random((units, units, 2, 3)).astype(np.float32)[np.mod(first_j, units), np.mod(first_i, units), lying.astype(int)]
    face = _brick_face(k, pick, lumps, grain, rgb(170, 100, 78), 0.30)
    sand = flat(k, rgb(156, 142, 118)) * (0.86 + 0.24 * grain)[..., None]
    height = brick * (0.62 + 0.12 * (pick[..., 2] - 0.5) + 0.12 * (lumps - 0.5) + 0.14 * smooth(0, 10, edge)) + (1 - brick) * 0.22 + 0.04 * (grain - 0.5)
    return finish(k, mix(sand, face, brick), brick, height, 0.82 + 0.05 * (1 - brick) + 0.05 * (grain - 0.5), depth_mm=6, tile_m=tile / 1000)


@made
def renew_asphalt(k):
    """New fine asphalt, rolled: small dark stones that begin to show, no patch, no oil. Tile 3 m."""
    d1, _, who = k.cells(300)
    roll, grain = k.fbm(2, 20, 1.3), k.fbm(200, 1000, 0.3)
    stone = smooth(0.46, 0.26, d1) * (who > 0.25)
    base = flat(k, rgb(186, 184, 180)) * (0.92 + 0.08 * (roll - 0.5) + 0.14 * (grain - 0.5))[..., None]
    colour = mix(base, flat(k, rgb(222, 218, 210)) * (0.82 + 0.30 * who)[..., None], stone * 0.55)
    height = 0.40 + 0.34 * stone * (0.6 + 0.5 * who) + 0.10 * (roll - 0.5) + 0.12 * (grain - 0.5)
    return finish(k, colour, 1.0, height, 0.86 - 0.08 * stone, depth_mm=2.6, tile_m=3.0, ao_strength=0.7)


@made
def renew_turf(k):
    """Short mown grass seen from above, blades 25 to 45 mm: tram grass and small verges. Tile 1.5 m."""
    n, tile = k.n, 1500.0
    px, rng = n / tile, k.rng
    order = 46000
    colour, high = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    colour[:] = rgb(46, 44, 24)
    root, turn, long = rng.random((order, 2)) * n, rng.random(order) * 2 * np.pi, rng.uniform(25, 45, order) * px
    kind, light = rng.random(order), rng.normal(1.0, 0.13, order)
    dry, fresh, plain = np.array(rgb(128, 122, 62)), np.array(rgb(88, 122, 44)), np.array(rgb(62, 98, 36))
    for i in range(order):
        t = (i / order)
        c = dry if kind[i] < 0.05 else fresh if kind[i] < 0.40 else plain
        d, e = np.array([np.cos(turn[i]), np.sin(turn[i])]), np.array([-np.sin(turn[i]), np.cos(turn[i])])
        w, bend = 1.5 * px * rng.uniform(0.8, 1.3), rng.uniform(-0.25, 0.25) * long[i]
        a = root[i]
        blade = np.array([a - e * w, a + d * long[i] * 0.55 - e * w * 0.8 + e * bend * 0.4, a + d * long[i] + e * bend, a + d * long[i] * 0.55 + e * w * 0.8 + e * bend * 0.4, a + e * w])
        tone = tuple(float(v) for v in c * light[i] * (0.62 + 0.45 * t))
        for ox in ({0, n, -n} if (blade[:, 0].min() < 0 or blade[:, 0].max() >= n) else {0}):
            for oy in ({0, n, -n} if (blade[:, 1].min() < 0 or blade[:, 1].max() >= n) else {0}):
                q = np.round((blade + [ox, oy]) * 16).astype(np.int32)
                cv2.fillPoly(colour, [q], tone, cv2.LINE_AA, 4)
                cv2.fillPoly(high, [q], 0.25 + 0.70 * t, cv2.LINE_AA, 4)
    lumps = k.fbm(5, 40, 1.1)
    colour *= (0.88 + 0.24 * lumps)[..., None]
    return finish(k, np.clip(colour, 0, 1), np.clip(high * 1.4, 0, 1), high * 0.85 + 0.12 * lumps, np.full((n, n), 0.78, np.float32), depth_mm=16, tile_m=tile / 1000)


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
        card = cv2.copyMakeBorder(preview(result, 520), 4, 26, 4, 4, cv2.BORDER_CONSTANT, value=(24, 24, 24))
        cv2.putText(card, f"{name}  {result['tile_m']} m", (8, card.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (230, 230, 230), 1, cv2.LINE_AA)
        cards.append(card)
        print("SET", name, result["tile_m"], flush=True)
    if a.preview:
        cards += [np.full_like(cards[0], 24)] * (-len(cards) % 4)
        cv2.imwrite(a.preview, np.vstack([np.hstack(cards[i:i + 4]) for i in range(0, len(cards), 4)]))


if __name__ == "__main__":
    main()
