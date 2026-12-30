r"""Paints the leaf cards of the four Kolkata trees by code: rain tree, krishnachura, banyan, coconut palm. No photograph, no download.

    D:\TOOLS\venvs\render\Scripts\python.exe -I Tools/Art/textures/pack_trees.py --out D:\PWWork\artlab\tex [--only rain,palm] [--size 1024]

Each set is T_prop_trees_<name>_{BC,N,ORMH}.png and .json, in the layout of pack_props.py (BC alpha is OPACITY, DirectX normals).
The square is cut in four cells, which kit_trees.py maps with the CELLS table below (u right, v UP, as in Blender):
  upper left   a: one spray      upper right  b: another spray (krishnachura: in flower)
  lower left   c: a thick twig   lower right  d: a clump seen from afar
The palm uses its square differently: the left half is one green frond, the right half an old one; the stalk end is at the bottom.
The same call always gives the same pixels.
"""
import argparse
import json
import math
import os
import sys

import cv2
import numpy as np

SS = 2  # painted at twice the size


class Canvas:
    """Colour, opacity, normal, thickness and shade of one cell, painted back to front. x right, y DOWN, in 0..1 of the cell."""

    def __init__(self, width, height, rng):
        self.w, self.h, self.rng = width, height, rng
        self.colour = np.zeros((height, width, 3), np.float32)
        self.cover = np.zeros((height, width), np.uint8)
        self.normal = np.zeros((height, width, 2), np.float32)
        self.shade = np.ones((height, width), np.float32)
        self.scale = min(width, height)

    def polygon(self, points, colour, tilt=(0.0, 0.0), shade=1.0):
        shape = np.round(np.asarray(points, np.float64) * self.scale * 16).astype(np.int32).reshape(-1, 1, 2)
        for image, value in ((self.colour, colour), (self.normal, tilt), (self.shade, float(shade)), (self.cover, 255)):
            cv2.fillPoly(image, [shape], value if isinstance(value, (tuple, float, int)) else tuple(value), cv2.LINE_8, 4)

    def stalk(self, a, b, wide_a, wide_b, colour, shade=0.9):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        length = math.hypot(*d) or 1e-6
        side = np.array([-d[1], d[0]]) / length
        self.polygon([a - side * wide_a, b - side * wide_b, b, a], colour, (-0.5 * side[0], -0.5 * side[1]), shade)
        self.polygon([a, b, b + side * wide_b, a + side * wide_a], colour, (0.5 * side[0], 0.5 * side[1]), shade)

    def leaf(self, foot, angle, length, width, colour, shade=1.0, tip=0.0, rib=0.0, wave=0.0, blunt=False):
        """A leaf from its stalk end, in two halves that tilt apart. tip: how long the drawn-out point is; blunt: a round-ended oval."""
        ca, sa = math.cos(angle), math.sin(angle)
        steps = 5 if width * self.scale < 9 else 11
        half = []
        for i in range(steps + 1):
            t = i / steps
            w = math.sin(math.pi * min(1.0, t / (1 - tip * 0.6)) ** 0.8) if t < 1 - tip * 0.6 else 0.0
            w = max(w, 0.10 * tip * (1 - t) / max(tip * 0.6, 1e-3) if t >= 1 - tip * 0.6 else 0.0)
            w = max(4 * t * (1 - t), 0.0) ** 0.62 if blunt else w
            half.append((t * length, w * width * 0.5 * (1 + wave * math.sin(t * 19))))

        def put(x, y):
            return foot[0] + ca * x - sa * y, foot[1] + sa * x + ca * y
        lean = self.rng.normal(0, 0.22, 2)
        spread = 0.30 + 0.12 * self.rng.random()
        for sign in (-1, 1):
            edge = [put(x, 0) for x, _ in half] + [put(x, sign * y) for x, y in reversed(half)]
            light = 1.0 + sign * 0.055
            self.polygon(edge, tuple(c * light for c in colour), (lean[0] + sign * -sa * spread, lean[1] + sign * ca * spread), shade)
        if rib:
            pale = tuple(min(1.0, c * 1.5 + 0.03) for c in colour)
            a, b = put(0, 0), put(length * 0.93, 0)
            self.stalk(a, b, rib, rib * 0.3, pale, shade)


def vary(rng, base, amount=0.16):
    light = 1.0 + rng.normal(0, amount)
    warm = rng.normal(0, amount * 0.5)
    return (max(0.002, base[0] * light * (1 + warm)), max(0.002, base[1] * light), max(0.001, base[2] * light * (1 - warm)))


def pinnate(c, foot, angle, length, pairs, leaflet, base, shade, fold=1.05, droop=0.0, stalk=0.0022):
    """A feather: leaflets in pairs along a stalk that bends. Returns where the tip ends."""
    x, y, a = foot[0], foot[1], angle
    step = length / pairs
    for i in range(pairs):
        nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
        c.stalk((x, y), (nx, ny), stalk, stalk * 0.85, tuple(v * 0.8 for v in base), shade)
        size = leaflet[0] * (0.55 + 0.45 * math.sin(math.pi * (0.15 + 0.8 * i / pairs)))
        for sign in (-1, 1):
            c.leaf((nx, ny), a + sign * fold * (1 + c.rng.normal(0, 0.06)), size, size * leaflet[1], vary(c.rng, base), shade)
        x, y, a = nx, ny, a + droop / pairs
    return x, y


def bipinnate(c, foot, angle, length, pinnae, pairs, reach, leaflet, base, shade, droop=0.0):
    """A feather of feathers: rain tree and krishnachura."""
    x, y, a = foot[0], foot[1], angle
    step = length / (pinnae + 0.6)
    for i in range(pinnae):
        nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
        c.stalk((x, y), (nx, ny), 0.0036, 0.0030, (0.10, 0.13, 0.035), shade)
        far = reach * (0.55 + 0.45 * math.sin(math.pi * (0.2 + 0.7 * i / pinnae)))
        for sign in (-1, 1):
            pinnate(c, (nx, ny), a + sign * (1.0 + c.rng.normal(0, 0.08)), far, pairs, leaflet, vary(c.rng, base, 0.10), shade * c.rng.uniform(0.88, 1.0),
                    droop=-sign * 0.35)
        x, y, a = nx, ny, a + droop / pinnae
    pinnate(c, (x, y), a, reach * 0.8, pairs, leaflet, base, shade)


def rain_spray(c, foot, angle, size, shade):
    # Samanea: few broad, blunt leaflets, deep green
    base = (0.050, 0.092, 0.020) if c.rng.random() > 0.2 else (0.085, 0.125, 0.026)
    bipinnate(c, foot, angle, size * 0.62, 4, 6, size * 0.34, (size * 0.082, 0.52), base, shade, c.rng.normal(0, 0.3))


def krishna_spray(c, foot, angle, size, shade):
    # Delonix: a fern of very small leaflets, light green
    base = (0.080, 0.150, 0.024) if c.rng.random() > 0.3 else (0.060, 0.115, 0.020)
    bipinnate(c, foot, angle, size * 0.80, 11, 13, size * 0.20, (size * 0.028, 0.42), base, shade, c.rng.normal(0, 0.45))


def krishna_flowers(c, at, size, shade):
    for _ in range(int(c.rng.integers(7, 12))):
        for _ in range(12):  # on the leaves, never in the air
            spot = (at[0] + c.rng.normal(0, size * 0.42), at[1] + c.rng.normal(0, size * 0.34))
            px, py = int(spot[0] * c.scale), int(spot[1] * c.scale)
            if 0.12 < spot[0] < 0.88 and 0.12 < spot[1] < 0.95 and c.cover[py, px]:
                break
        else:
            continue
        turn, wide = c.rng.uniform(0, 6.28), size * c.rng.uniform(0.20, 0.30)
        red = vary(c.rng, (0.56, 0.036, 0.012), 0.14)
        for k in range(5):
            a = turn + k * 2 * math.pi / 5
            c.leaf(spot, a, wide, wide * 0.72, red if k else vary(c.rng, (0.72, 0.30, 0.10), 0.1), shade, wave=0.10)
        c.leaf(spot, turn + 0.4, wide * 0.5, wide * 0.08, (0.55, 0.20, 0.03), shade)


def banyan_spray(c, foot, angle, size, shade):
    # Ficus benghalensis: large leathery ovals with pale ribs on a stout twig
    x, y, a = foot[0], foot[1], angle
    count = 12
    for i in range(count):
        step = size * 0.068
        nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
        c.stalk((x, y), (nx, ny), size * 0.011 * (1 - i / count * 0.6), size * 0.010 * (1 - i / count * 0.6), (0.12, 0.10, 0.07), shade)
        x, y, a = nx, ny, a + c.rng.normal(0, 0.07)
        sign = 1 if i % 2 else -1
        young = c.rng.random() < 0.10
        base = (0.085, 0.120, 0.030) if young else (0.034, 0.062, 0.018)
        long = size * c.rng.uniform(0.21, 0.29)
        c.leaf((x, y), a + sign * c.rng.uniform(0.55, 1.15), long, long * 0.60, vary(c.rng, base), shade * c.rng.uniform(0.85, 1.0), rib=size * 0.0030, blunt=True)
    c.leaf((x, y), a, size * 0.24, size * 0.14, vary(c.rng, (0.045, 0.080, 0.020)), shade, rib=size * 0.0030, blunt=True)


def clump(c, spray, count, size, spread, flowers=0):
    """Many sprays about the middle: dark ones deep inside first, light ones on top."""
    for i in range(count):
        t = i / max(count - 1, 1)
        a = c.rng.uniform(0, 2 * math.pi)
        r = spread * math.sqrt(c.rng.random()) * (1.0 - 0.25 * t)
        s = size * c.rng.uniform(0.8, 1.15)
        middle = (0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r * 0.86)
        out = a + c.rng.normal(0, 0.6)
        spray(c, (middle[0] - math.cos(out) * s * 0.35, middle[1] - math.sin(out) * s * 0.35), out, s, 0.48 + 0.52 * t)
        if flowers and i > count * 0.55 and c.rng.random() < flowers:
            krishna_flowers(c, (middle[0], middle[1]), size * 0.45, 0.75 + 0.25 * t)


def twig(c, spray, sprays, size, flowers=0):
    """A short branch from the bottom middle with sprays to both sides."""
    x, y, a = 0.5, 0.985, -math.pi / 2
    for i in range(sprays):
        step = 0.60 / sprays
        nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
        c.stalk((x, y), (nx, ny), 0.009 * (1 - 0.7 * i / sprays), 0.008 * (1 - 0.7 * i / sprays), (0.10, 0.075, 0.05), 0.8)
        x, y, a = nx, ny, a + c.rng.normal(0, 0.10) + (0.5 - x) * 0.5
        sign = 1 if i % 2 else -1
        spray(c, (x, y), a + sign * c.rng.uniform(0.55, 1.0), size * c.rng.uniform(0.85, 1.1), c.rng.uniform(0.72, 1.0))
    spray(c, (x, y), a, size, 1.0)
    for _ in range(flowers):
        krishna_flowers(c, (0.5 + c.rng.normal(0, 0.13), c.rng.uniform(0.12, 0.42)), 0.19, 1.0)


def frond(c, base, old):
    """One coconut frond from the bottom to the top of a cell twice as high as wide. c.scale is the width."""
    pairs = 78
    for i in range(pairs):
        t = i / pairs
        y = 1.94 - 1.80 * t
        x = 0.5 + 0.012 * math.sin(t * 9)
        c.stalk((x, y), (0.5 + 0.012 * math.sin((t + 1 / pairs) * 9), y - 1.80 / pairs), 0.020 * (1 - 0.8 * t), 0.020 * (1 - 0.8 * (t + 1 / pairs)),
                vary(c.rng, (0.22, 0.20, 0.06), 0.05), 0.95)
        if t < 0.10:
            continue
        long = 0.50 * math.sin(math.pi * (0.16 + 0.76 * (t - 0.10) / 0.90)) ** 0.75
        for sign in (-1, 1):
            if old and c.rng.random() < 0.22:
                continue
            a = -math.pi / 2 + sign * (1.22 - 0.62 * t + c.rng.normal(0, 0.05))
            reach = min(long * c.rng.uniform(0.90, 1.04), 0.485 / max(abs(math.cos(a)), 0.3))
            c.leaf((x, y), a, reach, 0.026 + 0.012 * (1 - t), vary(c.rng, base, 0.15), c.rng.uniform(0.8, 1.0), tip=0.5)
    c.leaf((0.5, 0.15), -math.pi / 2, 0.13, 0.02, base, 1.0, tip=0.5)


def fill_out(colour, mask):
    """Grows the leaf colours over the empty ground, so that smaller mips keep a green edge."""
    out, weight = colour * mask[..., None], mask.astype(np.float32)
    total, sums = weight.copy(), out.copy()
    for size in (5, 17, 65, 257):
        blur = cv2.GaussianBlur(sums, (size, size), 0)
        part = cv2.GaussianBlur(total, (size, size), 0)
        gap = weight < 0.5
        good = gap & (part > 1e-3)
        sums[good] = blur[good] / part[good][:, None]
        total[good] = 1.0
        weight = np.maximum(weight, good)
    mean = (colour * mask[..., None]).sum((0, 1)) / max(mask.sum(), 1)
    sums[weight < 0.5] = mean
    return sums


def write(folder, name, sheet):
    small = (sheet["cover"].shape[1] // SS, sheet["cover"].shape[0] // SS)
    solid = (sheet["cover"] > 0).astype(np.float32)
    colour = fill_out(sheet["colour"] * (0.62 + 0.38 * sheet["shade"][..., None]), solid)
    colour = cv2.resize(colour, small, interpolation=cv2.INTER_AREA)
    # A trace of thickening: thin leaflets lose cover in every mip.
    cover = cv2.resize(cv2.GaussianBlur(solid, (0, 0), 0.8), small, interpolation=cv2.INTER_AREA)
    cover = np.clip(cover * 1.25, 0, 1)
    tilt = cv2.resize(sheet["normal"], small, interpolation=cv2.INTER_AREA)
    normal = np.dstack([tilt[..., 0], tilt[..., 1], np.ones(tilt.shape[:2], np.float32)])  # y down is DirectX already
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    shade = cv2.resize(sheet["shade"], small, interpolation=cv2.INTER_AREA)
    srgb = np.where(colour <= 0.0031308, colour * 12.92, 1.055 * np.power(np.maximum(colour, 1e-6), 1 / 2.4) - 0.055)
    alpha = cover
    rough = 0.52 + 0.20 * (1 - shade)

    def save(suffix, channels):
        rgba = np.clip(np.dstack(channels) * 255 + 0.5, 0, 255).astype(np.uint8)
        order = [2, 1, 0] + ([3] if rgba.shape[2] == 4 else [])
        path = os.path.join(folder, f"T_prop_trees_{name}_{suffix}.png")
        ok, data = cv2.imencode(".png", rgba[..., order])
        if not ok:
            raise RuntimeError(path)
        with open(path + ".new", "wb") as handle:
            handle.write(data.tobytes())
        os.replace(path + ".new", path)
    save("BC", [srgb[..., 0], srgb[..., 1], srgb[..., 2], alpha])
    save("N", [normal[..., i] * 0.5 + 0.5 for i in range(3)])
    save("ORMH", [shade, rough, np.zeros_like(shade), np.ones_like(shade)])
    seen = alpha > 0.4
    mean = [round(float(colour[..., i][seen].mean()), 4) for i in range(3)]
    with open(os.path.join(folder, f"T_prop_trees_{name}.json"), "w", encoding="utf-8") as handle:
        json.dump({"tile_m": 1.0, "mean_linear": mean}, handle)
    print(f"SET prop_trees_{name} {small[0]} px, {100 * float(seen.mean()):.0f} % leaf, mean {mean}", flush=True)


def compose(size, cells):
    full = size * SS
    sheet = dict(colour=np.zeros((full, full, 3), np.float32), cover=np.zeros((full, full), np.uint8), normal=np.zeros((full, full, 2), np.float32),
                 shade=np.ones((full, full), np.float32))
    for canvas, x, y in cells:
        for key in sheet:
            part = getattr(canvas, key)
            border = max(2, canvas.w // 128)  # empty edge between the cells
            part[:border], part[-border:], part[:, :border], part[:, -border:] = [(0 if key != "shade" else 1)] * 4
            sheet[key][y:y + canvas.h, x:x + canvas.w] = part
    return sheet


def broadleaf(size, seed, spray, single, twig_count, twig_size, clump_count, clump_size, flowers=False):
    half = size * SS // 2
    cells = []
    for number, (x, y) in enumerate(((0, 0), (half, 0), (0, half), (half, half))):
        rng = np.random.default_rng(seed + number)
        c = Canvas(half, half, rng)
        if number < 2:
            twig(c, spray, single, twig_size * 1.15, 3 if flowers and number == 1 else 0)
        elif number == 2:
            twig(c, spray, twig_count, twig_size, 2 if flowers else 0)
        else:
            clump(c, spray, clump_count, clump_size, 0.34, 0.5 if flowers else 0)
        cells.append((c, x, y))
    return compose(size, cells)


def palm(size, seed):
    half = size * SS // 2
    cells = []
    for number, base in enumerate(((0.070, 0.115, 0.022), (0.20, 0.145, 0.050))):
        c = Canvas(half, half * 2, np.random.default_rng(seed + number))
        frond(c, base, number == 1)
        cells.append((c, number * half, 0))
    return compose(size, cells)


SETS = {
    "rain": lambda s: broadleaf(s, 100, rain_spray, 5, 9, 0.46, 34, 0.40),
    "krishna": lambda s: broadleaf(s, 200, krishna_spray, 5, 9, 0.47, 30, 0.42, True),
    "banyan": lambda s: broadleaf(s, 300, banyan_spray, 4, 8, 0.40, 30, 0.34),
    "palm": lambda s: palm(s, 400),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--size", type=int, default=1024)
    a = ap.parse_args()
    cv2.setNumThreads(2)
    for name in [n for n in a.only.split(",") if n] or list(SETS):
        write(a.out, name, SETS[name](a.size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
