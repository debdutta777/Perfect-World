"""Draws the cloths and pictures of the opening bedrooms: our own designs, made here from nothing but numbers.

    python pack_homeroom.py D:\\PWWork\\artlab\\tex [sheet.png]

Writes T_prop_homeroom_<name>_{BC,N,ORMH}.png (normal maps DirectX, ORMH = occlusion, roughness, metal, height):
  kantha   the quilted madder bedcover, one picture for the whole cloth       quilts   two folded covers, one above the other
  linen    the window cloth with woven red end bands                          gamcha   the thin checked towel
  mat      split-reed floor mat, tiles 0.5 m                                  art      four pictures: flower, dome, river, child's drawing
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
S = 2048
rng = np.random.default_rng(46)
rnd = random.Random(46)


def smooth_noise(cells, size=S, wrap=True):
    g = rng.random((cells, cells)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8))
    if wrap:
        im = Image.fromarray(np.tile(np.asarray(im), (3, 3)))
        big = im.resize((size * 3, size * 3), Image.BICUBIC).crop((size, size, 2 * size, 2 * size))
    else:
        big = im.resize((size, size), Image.BICUBIC)
    return np.asarray(big).astype(np.float32) / 255.0


def weave(count, size=S, depth=1.0):
    """A plain weave: threads going over and under, count threads across the picture."""
    a = np.arange(size) / size * count * math.pi
    x, y = np.meshgrid(a, a)
    over = np.sign(np.sin(x) * np.sin(y))
    return (0.5 + 0.5 * np.where(over > 0, np.abs(np.sin(x)), np.abs(np.sin(y)))).astype(np.float32) * depth


def write(name, colour, height, rough, strength, metal=None, occ=None):
    """colour: H x W x 3 in 0..1 (sRGB); height 0..1; strength: slope for a full step over one pixel."""
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    nz = 1.0 / np.sqrt(dx * dx + dy * dy + 1.0)
    n = np.stack([-dx * nz, -dy * nz, nz], -1) * 0.5 + 0.5
    h = height
    if occ is None:
        soft = np.asarray(Image.fromarray((h * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
        occ = np.clip(1.0 - np.clip(soft - h, 0, 1) * 1.6, 0.4, 1.0)
    r = np.full_like(h, rough) if np.isscalar(rough) else rough
    m = np.zeros_like(h) if metal is None else metal
    bc = np.clip(colour, 0, 1)
    stem = os.path.join(OUT, f"T_prop_homeroom_{name}_")
    alpha = np.ones_like(h)
    Image.fromarray((np.dstack([bc, alpha]) * 255 + 0.5).astype(np.uint8), "RGBA").save(stem + "BC.png")
    Image.fromarray((n * 255 + 0.5).astype(np.uint8), "RGB").save(stem + "N.png")
    Image.fromarray((np.clip(np.dstack([occ, r, m, h]), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(stem + "ORMH.png")
    lin = np.where(bc <= 0.04045, bc / 12.92, ((bc + 0.055) / 1.055) ** 2.4)
    with open(os.path.join(OUT, f"T_prop_homeroom_{name}.json"), "w", encoding="utf-8") as f:
        json.dump(dict(set=f"prop_homeroom_{name}", mean_linear=[float(c) for c in lin.reshape(-1, 3).mean(0)], source="own work, pack_homeroom.py"), f)
    print("SET", name, flush=True)


def rgb(*c):
    return np.array(c, np.float32) / 255.0


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def mask(draw, blur=0.0, size=(S, S), over=2):
    im = Image.new("L", (size[0] * over, size[1] * over), 0)
    draw(ImageDraw.Draw(im), over)
    im = im.resize(size, Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im).astype(np.float32) / 255.0


def petal(cx, cy, a, length, width, k=14):
    pts = []
    for i in range(k + 1):
        t = i / k
        pts.append((t * length, width * math.sin(math.pi * t ** 0.8)))
    pts += [(x, -y) for x, y in reversed(pts)]
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


# ------------------------------------------------------------------ kantha: U along the bed (2.06 m), V across it (1.42 m)
def kantha():
    long_m, wide_m = 2.06, 1.42
    px, py = S / long_m, S / wide_m
    madder, dark, cream = rgb(134, 30, 40), rgb(104, 22, 34), rgb(222, 205, 170)
    b = 0.17                                                             # the cream border

    flowers = []
    nx, ny = 8, 4
    for i in range(nx):
        for j in range(ny):
            fx = b + (long_m - 2 * b) * (i + 0.5) / nx
            fy = b + (wide_m - 2 * b) * (j + 0.5) / ny
            flowers.append((fx, fy, (i + j) % 2, rnd.uniform(-0.12, 0.12)))

    def ground(d, o):
        d.rectangle((b * px * o, b * py * o, (long_m - b) * px * o, (wide_m - b) * py * o), fill=255)
    inside = mask(ground)

    def blooms(d, o):
        for fx, fy, kind, turn in flowers:
            r = 0.062 if kind else 0.050
            for k in range(8):
                a = turn + k * math.pi / 4
                pts = petal(0, 0, a, r, r * (0.20 if kind else 0.17))
                d.polygon([((fx + x) * px * o, (fy + y) * py * o) for x, y in pts], fill=255)
            for k in range(8):                                           # small buds between the petals
                a = turn + (k + 0.5) * math.pi / 4
                x, y, q = fx + math.cos(a) * r * 1.05, fy + math.sin(a) * r * 1.05, 0.0055
                d.ellipse(((x - q) * px * o, (y - q) * py * o, (x + q) * px * o, (y + q) * py * o), fill=255)
    bloom = mask(blooms)

    def hearts(d, o):
        for fx, fy, kind, _ in flowers:
            q = 0.013
            d.ellipse(((fx - q) * px * o, (fy - q) * py * o, (fx + q) * px * o, (fy + q) * py * o), fill=255)
    heart = mask(hearts)

    def vine(d, o):                                                      # a leafy line round the cream border
        for side in range(4):
            length = long_m if side % 2 == 0 else wide_m
            n = int(length / 0.055)
            for i in range(n):
                s = (i + 0.5) / n * length
                w = b * 0.5 + 0.016 * math.sin(i * 1.05)
                x, y = {0: (s, w), 1: (long_m - w, s), 2: (s, wide_m - w), 3: (w, s)}[side]
                a = {0: 0, 1: math.pi / 2, 2: 0, 3: math.pi / 2}[side] + (0.9 if i % 2 else -0.9)
                d.polygon([(qx * px * o, qy * py * o) for qx, qy in petal(x, y, a, 0.030, 0.0075)], fill=255)
    leaves = mask(vine)

    def edge(d, o):                                                      # double seam where the border meets the field
        for q, w in ((b, 0.006), (b - 0.016, 0.0028), (0.012, 0.008)):
            d.rectangle((q * px * o, q * py * o, (long_m - q) * px * o, (wide_m - q) * py * o), outline=255, width=int(w * px * o))
    seam = mask(edge)

    # Running stitch: rows 9 mm apart along the bed, stitches of 6 mm with 4 mm between, every row by a hand that wanders a little.
    def stitches(d, o):
        rows = int(wide_m / 0.0095)
        for j in range(rows):
            y = (j + 0.5) * 0.0095
            x = rnd.uniform(0, 0.01)
            while x < long_m:
                ln = rnd.uniform(0.0048, 0.0072)
                yy = y + 0.0016 * math.sin(x * 9 + j) + rnd.uniform(-0.0006, 0.0006)
                d.line((x * px * o, yy * py * o, (x + ln) * px * o, (yy + rnd.uniform(-0.0005, 0.0005)) * py * o), fill=255, width=max(2, int(0.0016 * px * o)))
                x += ln + rnd.uniform(0.0034, 0.0050)
    stitch = mask(stitches)

    slow, fine = smooth_noise(7), smooth_noise(90)
    base = mix(np.broadcast_to(madder, (S, S, 3)), np.broadcast_to(dark, (S, S, 3)), np.clip(slow * 1.2 - 0.35, 0, 1) * 0.75)
    border = np.broadcast_to(cream, (S, S, 3)) * (0.93 + 0.10 * slow[..., None])
    c = mix(border, base, inside)
    pattern = np.maximum(bloom * inside, 0)
    c = mix(c, np.broadcast_to(cream * 0.98, (S, S, 3)), pattern * 0.93)
    c = mix(c, np.broadcast_to(rgb(176, 112, 44), (S, S, 3)), heart)
    c = mix(c, np.broadcast_to(rgb(150, 40, 46), (S, S, 3)), leaves * (1 - inside) * 0.9)
    c = mix(c, np.broadcast_to(madder, (S, S, 3)), seam * (1 - inside) * 0.9)
    on_field = stitch * inside
    c = mix(c, np.broadcast_to(cream, (S, S, 3)), on_field * (1 - pattern) * 0.80)
    c = mix(c, np.broadcast_to(rgb(160, 52, 54), (S, S, 3)), stitch * (1 - inside) * 0.62)
    c = mix(c, np.broadcast_to(rgb(168, 86, 70), (S, S, 3)), on_field * pattern * 0.35)
    c = c * (0.94 + 0.12 * fine[..., None])
    # The stitches pull the layers together: each row lies in a soft furrow, and the cloth puckers between them.
    soft = np.asarray(Image.fromarray((stitch * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3.2))).astype(np.float32) / 255
    h = 0.62 - 0.42 * soft + 0.20 * stitch + 0.12 * smooth_noise(150) + 0.05 * weave(700) + 0.05 * pattern
    write("kantha", c, np.clip(h, 0, 1), np.clip(0.84 + 0.06 * fine - 0.05 * pattern, 0, 1), 5.0)


# ------------------------------------------------------------------ two covers for folding: upper half cream with small red sprigs, lower half indigo print
def quilts():
    cream, red, indigo = rgb(216, 203, 176), rgb(140, 44, 48), rgb(46, 62, 92)
    top = np.arange(S)[:, None] < S // 2
    c = np.where(top[..., None], cream, indigo).astype(np.float32) * np.ones((S, S, 1), np.float32)

    def sprigs(d, o):
        for j in range(32):
            for i in range(32):
                x, y = (i + (0.5 if j % 2 else 0)) * 64 + 16, j * 64 + 32
                for a in (0.6, 2.2, 3.9, 5.4):
                    d.polygon([(qx * o, qy * o) for qx, qy in petal(x, y, a, 15, 4)], fill=255)
    m = mask(sprigs)
    c = np.where(top[..., None], mix(c, np.broadcast_to(red, (S, S, 3)), m), mix(c, np.broadcast_to(rgb(196, 190, 172), (S, S, 3)), m * 0.8))
    lines = (np.arange(S) % 32 < 3).astype(np.float32)[None, :] * (np.arange(S) % 14 < 8)[:, None]
    c = mix(c, c * 0.72, lines * 0.8)
    h = np.clip(0.6 - 0.3 * lines + 0.12 * smooth_noise(120) + 0.08 * weave(512), 0, 1)
    write("quilts", c * (0.95 + 0.1 * smooth_noise(60)[..., None]), h, 0.88, 3.5)


# ------------------------------------------------------------------ linen: U across the cloth, V up from the hem (hem at the bottom of the picture)
def linen():
    slub_x = np.repeat(rng.random(S)[None, :], S, 0).astype(np.float32)
    slub_y = np.repeat(rng.random(S)[:, None], S, 1).astype(np.float32)
    drift = smooth_noise(16)
    c = np.ones((S, S, 3), np.float32) * rgb(226, 212, 186)
    c *= (0.93 + 0.07 * slub_x + 0.06 * slub_y - 0.05 * drift)[..., None]
    v = 1 - np.arange(S) / S                                              # 0 at the hem
    band = np.zeros(S, np.float32)
    for lo, hi in ((0.050, 0.060), (0.066, 0.090), (0.096, 0.106)):
        band[(v >= lo) & (v < hi)] = 1
    c = mix(c, c * rgb(196, 74, 72) * 1.18, np.repeat(band[:, None], S, 1))
    h = np.clip(0.25 + 0.45 * weave(620) + 0.20 * slub_x + 0.18 * slub_y, 0, 1)
    write("linen", c, h, 0.9, 1.6)


# ------------------------------------------------------------------ gamcha: V along the towel; red border bands at both ends and a faint check
def gamcha():
    c = np.ones((S, S, 3), np.float32) * rgb(228, 214, 184)
    a = np.arange(S) / S
    line = ((a * 34) % 1 < 0.10).astype(np.float32)
    check = np.maximum(line[None, :], line[:, None])
    c = mix(c, np.broadcast_to(rgb(204, 168, 138), (S, S, 3)), check * 0.45)
    e = np.minimum(a, 1 - a)
    ends = np.zeros(S, np.float32)
    for lo, hi in ((0.020, 0.034), (0.042, 0.078), (0.086, 0.100)):
        ends[(e >= lo) & (e < hi)] = 1
    sides = (e < 0.035).astype(np.float32)
    c = mix(c, np.broadcast_to(rgb(166, 46, 48), (S, S, 3)), np.repeat(ends[:, None], S, 1) * 0.92)
    c = mix(c, np.broadcast_to(rgb(166, 46, 48), (S, S, 3)), np.repeat(sides[None, :], S, 0) * 0.55)
    c *= (0.93 + 0.12 * smooth_noise(24))[..., None]
    write("gamcha", c, np.clip(0.3 + 0.5 * weave(420) + 0.15 * smooth_noise(60), 0, 1), 0.92, 1.8)


# ------------------------------------------------------------------ mat: flat split reeds in a 2/2 twill, tiles every half metre
def mat():
    n = 40                                                                # reeds across half a metre, 12 mm each
    a = np.arange(S) / S * n
    i, f = np.floor(a).astype(int), a - np.floor(a)
    ix, iy = np.meshgrid(i, i)
    fx, fy = np.meshgrid(f, f)
    over = ((ix + iy) % 4) < 2
    tone = rng.random((n, n)).astype(np.float32)
    streak_u, streak_v = rng.random((n, 64)).astype(np.float32), rng.random((n, 64)).astype(np.float32)
    across = np.where(over, fy, fx)
    along = np.where(over, (ix + fx) % 4, (iy + fy) % 4)
    lane = np.where(over, iy, ix)
    fibre = np.where(over, streak_u[iy, (fy * 63).astype(int)], streak_v[ix, (fx * 63).astype(int)])
    dome = np.sqrt(np.clip(1 - (2 * across - 1) ** 2, 0, 1))
    h = 0.25 + 0.55 * dome ** 0.6 * (0.8 + 0.2 * np.sin(math.pi * np.clip(along / 2, 0, 1)))
    t = tone[lane, (lane * 7) % n]
    c = mix(np.broadcast_to(rgb(206, 170, 112), (S, S, 3)), np.broadcast_to(rgb(166, 122, 72), (S, S, 3)), t)
    c = c * (0.80 + 0.20 * dome[..., None]) * (0.88 + 0.20 * fibre[..., None]) * (0.95 + 0.10 * smooth_noise(6)[..., None])
    write("mat", c, np.clip(h + 0.06 * fibre, 0, 1), np.clip(0.62 + 0.16 * fibre, 0, 1), 7.0)


# ------------------------------------------------------------------ four pictures, each a quarter: 0 flower, 1 dome, 2 river, 3 a child's drawing
def art():
    q = S // 2
    o = 3
    paper = lambda c: Image.new("RGB", (q * o, q * o), c)

    def blob(cx, cy, r, k=60, wave=0.06, freq=7, squash=1.0, turn=0.0):
        ph = rnd.random() * 6
        pts = []
        for i in range(k):
            a = 2 * math.pi * i / k
            rr = r * (1 + wave * math.sin(a * freq + ph) + wave * 0.5 * math.sin(a * freq * 2.3 + ph))
            x, y = rr * math.cos(a), rr * math.sin(a) * squash
            pts.append(((cx + x * math.cos(turn) - y * math.sin(turn)) * o, (cy + x * math.sin(turn) + y * math.cos(turn)) * o))
        return pts

    # Hibiscus on aged paper.
    a = paper((226, 210, 176))
    d = ImageDraw.Draw(a)
    ink = (62, 52, 40)
    cx, cy = q * 0.53, q * 0.37
    stem = [(cx + 30 * math.sin(t * 2.2) - 60 * t, cy + t * q * 0.50) for t in (i / 30 for i in range(31))]
    d.line([(x * o, y * o) for x, y in stem], fill=(84, 98, 52), width=11 * o, joint="curve")

    def leaf_at(x, y, ang, ln, wd, col):
        d.polygon([(px_ * o, py_ * o) for px_, py_ in petal(x, y, ang, ln, wd, 24)], fill=col, outline=ink)
        c, s = math.cos(ang), math.sin(ang)
        d.line((x * o, y * o, (x + c * ln * 0.94) * o, (y + s * ln * 0.94) * o), fill=ink, width=2 * o)
        for k in range(2, 9):
            for side in (-1, 1):
                t = k / 10
                wx = wd * 0.72 * math.sin(math.pi * t ** 0.8)
                x0, y0 = x + c * ln * t, y + s * ln * t
                x1, y1 = x + c * ln * (t + 0.09) - s * wx * side, y + s * ln * (t + 0.09) + c * wx * side
                d.line((x0 * o, y0 * o, x1 * o, y1 * o), fill=(70, 86, 52), width=o)
    for x, y, ang, ln, col in ((stem[14][0], stem[14][1], 0.5, 210, (92, 116, 64)), (stem[17][0], stem[17][1], 2.7, 230, (78, 104, 58)), (stem[22][0], stem[22][1], 0.95, 180, (104, 124, 70)),
                               (stem[25][0], stem[25][1], 2.3, 170, (88, 110, 60)), (stem[9][0], stem[9][1], 2.95, 170, (96, 118, 66))):
        leaf_at(x, y, ang, ln, ln * 0.24, col)
    for k in range(5):
        ang = -math.pi / 2 + k * 2 * math.pi / 5 + 0.25
        px_, py_ = cx + math.cos(ang) * 98, cy + math.sin(ang) * 98
        d.polygon(blob(px_, py_, 112, 80, 0.045, 9, 0.78, ang), fill=(196 - 9 * (k % 2), 74 + 5 * k, 54), outline=(116, 34, 30))
        for v in range(-5, 6):
            aa = ang + v * 0.085
            d.line(((cx + math.cos(aa) * 34) * o, (cy + math.sin(aa) * 34) * o, (cx + math.cos(aa) * (190 - abs(v) * 9)) * o, (cy + math.sin(aa) * (190 - abs(v) * 9)) * o),
                   fill=(164, 48, 42), width=o)
    d.polygon(blob(cx, cy, 36, 40, 0.05), fill=(104, 24, 32))
    d.line((cx * o, cy * o, (cx + 86) * o, (cy - 100) * o), fill=(222, 170, 78), width=8 * o)
    for k in range(16):
        t = 0.5 + k / 32
        x, y = cx + 86 * t + rnd.uniform(-15, 15), cy - 100 * t + rnd.uniform(-15, 15)
        d.ellipse(((x - 5) * o, (y - 5) * o, (x + 5) * o, (y + 5) * o), fill=(232, 188, 66))

    # A domed hall in pen and wash: a building of our own, no real one.
    b = paper((224, 214, 190))
    d = ImageDraw.Draw(b)
    pen, wash, shade = (70, 64, 56), (196, 184, 158), (160, 148, 126)

    def box(x0, y0, x1, y1, fill=None, w=2):
        d.rectangle((x0 * o, y0 * o, x1 * o, y1 * o), fill=fill, outline=pen, width=w * o)

    def line(*p, w=2, col=pen):
        d.line([c * o for c in p], fill=col, width=w * o)
    gy = 760
    box(170, 480, 854, gy, wash)
    d.rectangle((170 * o, 480 * o, 420 * o, gy * o), fill=(208, 197, 172))
    box(170, 480, 854, gy)
    box(150, 462, 874, 482, (212, 202, 178))
    for i in range(9):
        x = 210 + i * 70
        if 3 <= i <= 5:
            continue
        for y0 in (506, 630):
            d.rectangle((x * o, (y0 + 18) * o, (x + 34) * o, (y0 + 84) * o), fill=shade, outline=pen, width=o)
            d.pieslice((x * o, y0 * o, (x + 34) * o, (y0 + 36) * o), 180, 360, fill=shade, outline=pen, width=o)
    box(390, 440, 634, gy, (214, 204, 180))
    d.polygon([(376 * o, 440 * o), (512 * o, 372 * o), (648 * o, 440 * o)], fill=(204, 193, 168), outline=pen)
    for i in range(6):
        x = 404 + i * 40
        box(x, 462, x + 15, gy, (226, 217, 194), 1)
        box(x - 4, 452, x + 19, 463, (226, 217, 194), 1)
    box(420, 330, 604, 382, (204, 193, 168))
    for i in range(8):
        box(428 + i * 22, 340, 440 + i * 22, 382, shade, 1)
    d.pieslice((412 * o, 196 * o, 612 * o, 462 * o), 180, 360, fill=(188, 176, 150), outline=pen, width=2 * o)
    for i in range(-4, 5):
        d.arc(((512 - abs(i) * 24 - 1) * o, 196 * o, (512 + abs(i) * 24 + 1) * o, 462 * o), 180 if i < 0 else 270, 270 if i < 0 else 360, fill=pen, width=o)
    box(494, 158, 530, 200, (204, 193, 168))
    d.pieslice((494 * o, 138 * o, 530 * o, 178 * o), 180, 360, fill=shade, outline=pen)
    line(512, 138, 512, 104)
    for x in (196, 828):
        box(x - 30, 414, x + 30, 464, wash)
        d.pieslice(((x - 30) * o, 372 * o, (x + 30) * o, 452 * o), 180, 360, fill=shade, outline=pen, width=o)
    for k in range(4):
        box(370 - k * 10, gy + k * 8, 654 + k * 10, gy + 8 + k * 8, (214, 204, 180), 1)
    line(60, gy + 34, 964, gy + 34)
    for x in (96, 140, 890, 930):
        for k in range(26):
            t = rnd.random() * 6.28
            r = rnd.random() * 44
            cx2, cy2 = x + r * math.cos(t), gy - 90 + r * math.sin(t) * 1.2
            d.arc(((cx2 - 15) * o, (cy2 - 12) * o, (cx2 + 15) * o, (cy2 + 12) * o), rnd.randint(0, 200), rnd.randint(210, 360), fill=(92, 92, 70), width=2 * o)
        line(x, gy - 60, x, gy + 32, w=4, col=(92, 82, 66))
    for k in range(60):
        x = rnd.uniform(80, 940)
        y = gy + rnd.uniform(44, 120)
        line(x, y, x + rnd.uniform(20, 70), y, w=1, col=(150, 140, 118))

    # A country boat on a wide evening river, in gouache.
    c = paper((232, 196, 142))
    d = ImageDraw.Draw(c)
    for y in range(q):
        t = y / q
        col = (int(236 - 40 * t), int(178 + 34 * math.sin(t * 3)), int(126 + 60 * t)) if t < 0.52 else (int(150 - 70 * (t - .52)), int(158 - 60 * (t - .52)), int(150 - 40 * (t - .52)))
        d.line((0, y * o, q * o, y * o), fill=col, width=o + 1)
    d.ellipse((640 * o, 300 * o, 760 * o, 420 * o), fill=(246, 214, 150))
    d.polygon([(0, 532 * o)] + [(x * 32 * o, (506 - 14 * math.sin(x * 0.7) - rnd.uniform(0, 16)) * o) for x in range(33)] + [(q * o, 532 * o)], fill=(98, 104, 88))
    for k in range(150):
        y = rnd.uniform(540, q)
        w = (y - 520) * 0.24
        x = rnd.uniform(-20, q)
        d.line((x * o, y * o, (x + w) * o, y * o), fill=rnd.choice([(206, 180, 140), (118, 132, 130), (176, 168, 142)]), width=int(2 + (y - 520) / 110) * o)
    hull = [(250, 690), (330, 736), (560, 750), (720, 716), (800, 650), (716, 690), (560, 706), (350, 698)]
    d.polygon([(x * o, y * o) for x, y in hull], fill=(62, 44, 36))
    d.polygon([(410 * o, 702 * o), (430 * o, 640 * o), (520 * o, 622 * o), (600 * o, 644 * o), (616 * o, 704 * o)], fill=(150, 108, 66))
    for k in range(7):
        d.arc(((418 + k * 4) * o, (626 + k) * o, (612 - k * 4) * o, 780 * o), 180, 360, fill=(108, 74, 46), width=2 * o)
    d.line((520 * o, 700 * o, 520 * o, 330 * o), fill=(74, 54, 40), width=7 * o)
    d.polygon([(524 * o, 340 * o), (720 * o, 420 * o), (690 * o, 610 * o), (524 * o, 640 * o)], fill=(182, 88, 58))
    d.polygon([(516 * o, 352 * o), (516 * o, 636 * o), (400 * o, 610 * o)], fill=(204, 118, 76))
    c = c.filter(ImageFilter.GaussianBlur(2))

    # A child's crayon drawing: a house, a tree, a sun and two kites.
    e = paper((240, 236, 224))
    d = ImageDraw.Draw(e)

    def crayon(pts, col, w=9):
        for _ in range(4):
            j = [((x + rnd.uniform(-3, 3)) * o, (y + rnd.uniform(-3, 3)) * o) for x, y in pts]
            d.line(j, fill=col, width=int(w * rnd.uniform(0.4, 0.8)) * o, joint="curve")

    def scribble(x0, y0, x1, y1, col, step=11):
        y = y0
        k = 0
        pts = []
        while y < y1:
            pts.append((x0 if k % 2 else x1, y))
            y += step * rnd.uniform(0.7, 1.2)
            k += 1
        crayon(pts, col, 8)
    scribble(40, 800, 984, 960, (92, 150, 74), 12)
    scribble(300, 500, 660, 800, (232, 156, 70), 13)
    crayon([(300, 500), (660, 500), (660, 800), (300, 800), (300, 500)], (120, 66, 40))
    scribble(300, 400, 660, 498, (196, 60, 54), 11)
    crayon([(270, 506), (480, 330), (690, 506), (270, 506)], (150, 40, 40), 12)
    crayon([(440, 800), (440, 640), (530, 640), (530, 800)], (54, 92, 150), 12)
    crayon([(560, 560), (625, 560), (625, 630), (560, 630), (560, 560), (625, 630)], (54, 92, 150))
    crayon([(330, 560), (395, 560), (395, 630), (330, 630), (330, 560)], (54, 92, 150))
    crayon([(824, 800), (820, 560)], (120, 76, 44), 26)
    for k in range(5):
        crayon([(820 + (70 + k * 9) * math.cos(t / 9), 500 + (76 + k * 8) * math.sin(t / 9)) for t in range(0, 57)], (64, 140, 74), 16)
    crayon([(150 + 62 * math.cos(t / 6), 170 + 62 * math.sin(t / 6)) for t in range(0, 40)], (240, 184, 40), 18)
    for k in range(10):
        an = k * math.pi / 5
        crayon([(150 + 84 * math.cos(an), 170 + 84 * math.sin(an)), (150 + 132 * math.cos(an), 170 + 132 * math.sin(an))], (240, 184, 40), 12)
    for kx, ky, col in ((560, 160, (204, 70, 120)), (780, 230, (70, 120, 200))):
        crayon([(kx, ky - 52), (kx + 44, ky), (kx, ky + 60), (kx - 44, ky), (kx, ky - 52), (kx, ky + 60)], col, 11)
        crayon([(kx, ky + 60), (kx - 20, ky + 110), (kx + 14, ky + 150), (kx - 16, ky + 200)], (110, 110, 110), 5)

    sheet = np.zeros((S, S, 3), np.float32)
    for im, (gx, gy2) in zip((a, b, c, e), ((0, 0), (1, 0), (0, 1), (1, 1))):
        sheet[gy2 * q:(gy2 + 1) * q, gx * q:(gx + 1) * q] = np.asarray(im.resize((q, q), Image.LANCZOS)).astype(np.float32) / 255
    fox = np.clip(smooth_noise(26) * smooth_noise(9) * 1.6 - 0.35, 0, 1)
    grain = smooth_noise(420)
    sheet = sheet * (0.95 + 0.07 * grain[..., None]) * (1 - 0.18 * fox[..., None] * np.array([0.6, 0.8, 1.2], np.float32))
    write("art", sheet, np.clip(0.5 + 0.2 * (grain - 0.5), 0, 1), 0.78, 1.2)


if __name__ == "__main__":
    todo = dict(kantha=kantha, quilts=quilts, linen=linen, gamcha=gamcha, mat=mat, art=art)
    for name, fn in todo.items():
        fn()
    if len(sys.argv) > 2:
        tile = 640
        sheet = Image.new("RGB", (tile * 3, tile * 2))
        for k, name in enumerate(todo):
            im = Image.open(os.path.join(OUT, f"T_prop_homeroom_{name}_BC.png")).convert("RGB").resize((tile, tile), Image.LANCZOS)
            sheet.paste(im, (k % 3 * tile, k // 3 * tile))
        sheet.save(sys.argv[2])
