"""Draws the second set of cloths and pictures of the homes: our own designs, made from nothing but numbers.

    python pack_homemore.py D:\\PWWork\\artlab\\tex [sheet.png]

  textiles   four squares: a tree with two deer on madder, a woven abstract, a painted pond with palms, a week's chart in colours
  leafprint  cream curtain cotton printed with green sprigs, tiles 0.5 m       durrie  a flat-woven striped floor cloth, whole cloth
  rug        a jute rug with an indigo border, whole cloth (3.0 x 2.0 m)       papers  sheets of a pin board, without readable words
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import pack_homeroom as P
from pack_homeroom import S, mask, mix, petal, rgb, rnd, smooth_noise, weave, write


def flat(c):
    return np.broadcast_to(rgb(*c), (S, S, 3)).copy()


def branch(d, x, y, a, length, width, depth, leaves):
    x1, y1 = x + math.cos(a) * length, y - math.sin(a) * length
    d.line((x, y, x1, y1), fill=255, width=max(2, int(width)))
    d.ellipse((x1 - width / 2, y1 - width / 2, x1 + width / 2, y1 + width / 2), fill=255)
    if depth == 0:
        leaves.append((x1, y1, a))
        return
    for k, turn in enumerate((-0.62, -0.08, 0.55)):
        branch(d, x1, y1, a + turn + rnd.uniform(-0.12, 0.12), length * rnd.uniform(0.62, 0.78), width * 0.62, depth - 1, leaves)


def deer(d, x, y, s, f):
    """A small folk deer: body, neck, head, legs, antlers. f is the way it looks."""
    q = lambda a, b: (x + f * a * s, y - b * s)
    d.polygon([q(-50, 40), q(-46, 72), q(-10, 78), q(34, 74), q(46, 60), q(40, 40), q(0, 34)], fill=255)
    d.polygon([q(26, 70), q(46, 60), q(66, 104), q(52, 112)], fill=255)
    d.polygon([q(48, 112), q(62, 122), q(92, 106), q(88, 98), q(64, 98)], fill=255)
    for a in (-44, -32, 26, 38):
        d.polygon([q(a - 4, 42), q(a + 4, 42), q(a + 3, 0), q(a - 2, 0)], fill=255)
    for k in (0, 1):
        d.line([q(56 - k * 6, 120), q(50 - k * 10, 146), q(64 - k * 14, 160)], fill=255, width=max(3, int(4 * s)))
        d.line([q(51 - k * 9, 142), q(36 - k * 10, 154)], fill=255, width=max(3, int(4 * s)))
    d.polygon([q(-50, 70), q(-62, 78), q(-52, 58)], fill=255)


def tree_square(q):
    im = Image.new("L", (q * 2, q * 2), 0)
    d = ImageDraw.Draw(im)
    n = q * 2
    leaves = []
    branch(d, n * 0.5, n * 0.80, math.pi / 2, n * 0.16, n * 0.036, 4, leaves)
    for x, y, a in leaves:
        for k in range(5):
            b = a + (k - 2) * 0.55 + rnd.uniform(-0.15, 0.15)
            d.polygon(petal(x, y, -b, n * 0.034, n * 0.0085), fill=255)
        d.ellipse((x - n * 0.006, y - n * 0.006, x + n * 0.006, y + n * 0.006), fill=0)
    deer(d, n * 0.27, n * 0.845, n * 0.00125, 1)
    deer(d, n * 0.74, n * 0.845, n * 0.00125, -1)
    for i in range(26):
        x = n * (0.13 + 0.74 * i / 25)
        for k in (-0.5, 0, 0.5):
            d.polygon(petal(x, n * 0.862, -(math.pi / 2 + k), n * 0.020, n * 0.004), fill=255)
    w = int(n * 0.005)
    for e in (0.035, 0.050, 0.105, 0.115):
        d.rectangle((n * e, n * e, n * (1 - e), n * (1 - e)), outline=255, width=w)
    m = 22
    for i in range(m):
        t = n * (0.0775 + (1 - 0.155) * i / (m - 1))
        for x, y in ((t, n * 0.0775), (t, n * 0.9225), (n * 0.0775, t), (n * 0.9225, t)):
            r = n * 0.012
            d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=255)
    a = np.asarray(im.resize((q, q), Image.LANCZOS)).astype(np.float32) / 255
    return mix(np.broadcast_to(rgb(122, 26, 38), (q, q, 3)), np.broadcast_to(rgb(226, 206, 166), (q, q, 3)), a), a


def abstract_square(q):
    n = q * 2
    im = Image.new("RGB", (n, n), (206, 190, 158))
    d = ImageDraw.Draw(im)
    navy, red, dark = (34, 44, 78), (142, 28, 40), (52, 46, 52)
    d.ellipse((n * 0.30, n * -0.10, n * 0.86, n * 0.46), fill=navy)
    d.ellipse((n * 0.22, n * 0.42, n * 0.98, n * 1.18), fill=(214, 200, 170))
    d.pieslice((n * 0.02, n * 0.16, n * 0.92, n * 1.06), 20, 128, fill=red)
    d.ellipse((n * 0.40, n * 0.58, n * 0.80, n * 0.98), fill=(210, 194, 160))
    d.pieslice((n * 0.60, n * 0.30, n * 1.45, n * 1.15), 120, 252, fill=dark)
    for i in range(9):
        x = n * (0.012 + 0.021 * i)
        d.rectangle((x, 0, x + n * 0.011, n), fill=(navy, red, dark)[i % 3])
    a = np.asarray(im.resize((q, q), Image.LANCZOS)).astype(np.float32) / 255
    return a, np.zeros((q, q), np.float32)


def pond_square(q):
    n = q * 2
    ys = np.linspace(0, 1, n)[:, None, None]
    sky = rgb(238, 206, 160) * (ys / 0.45) + rgb(148, 184, 196) * (1 - ys / 0.45)
    water = rgb(112, 146, 140) * ((ys - 0.45) / 0.55) + rgb(222, 194, 152) * (1 - (ys - 0.45) / 0.55)
    im = Image.fromarray((np.clip(np.broadcast_to(np.where(ys < 0.45, sky, water), (n, n, 3)), 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(300):
        y = 0.47 + 0.5 * rnd.random() ** 1.6
        x, w = rnd.random(), 0.02 + 0.07 * (y - 0.45)
        c = rnd.choice(((236, 214, 170), (96, 128, 122), (150, 170, 156)))
        d.ellipse((n * (x - w), n * y, n * (x + w), n * (y + 0.004)), fill=c)
    for i in range(130):
        x = i / 129
        h = 0.05 + 0.05 * abs(math.sin(i * 0.31)) + rnd.uniform(0, 0.02)
        r = 0.022 + rnd.uniform(0, 0.012)
        g = rnd.choice(((54, 84, 56), (72, 104, 60), (42, 68, 52), (94, 118, 66)))
        d.ellipse((n * (x - r), n * (0.455 - h), n * (x + r), n * 0.462), fill=g)
        d.ellipse((n * (x - r), n * 0.462, n * (x + r), n * (0.462 + h * 0.55)), fill=tuple(int(v * 0.72 + 30) for v in g))
    for x0, lean, top in ((0.16, 0.05, 0.10), (0.24, -0.03, 0.17), (0.80, -0.06, 0.08), (0.88, 0.03, 0.20)):
        pts = [(n * (x0 + lean * (t / 12) ** 2), n * (0.47 - (0.47 - top) * t / 12)) for t in range(13)]
        d.line(pts, fill=(82, 66, 50), width=int(n * 0.009), joint="curve")
        tx, ty = pts[-1]
        for k in range(13):
            a = math.pi * (k / 12) * 1.25 - 0.4
            px = [(tx + math.cos(a) * n * 0.012 * j, ty - math.sin(a) * n * 0.012 * j + n * 0.0011 * j * j) for j in range(10)]
            d.line(px, fill=(56, 88, 48), width=int(n * 0.007), joint="curve")
            for j in range(2, 10):
                d.line((px[j][0], px[j][1], px[j][0] + n * 0.004, px[j][1] + n * 0.022), fill=(66, 98, 52), width=int(n * 0.003))
    d.rectangle((n * 0.40, n * 0.385, n * 0.58, n * 0.455), fill=(206, 170, 124))
    d.polygon([(n * 0.375, n * 0.39), (n * 0.605, n * 0.39), (n * 0.555, n * 0.33), (n * 0.425, n * 0.33)], fill=(158, 78, 54))
    d.rectangle((n * 0.47, n * 0.41, n * 0.505, n * 0.455), fill=(76, 58, 48))
    d.polygon([(n * 0.52, n * 0.60), (n * 0.76, n * 0.60), (n * 0.72, n * 0.635), (n * 0.56, n * 0.635)], fill=(86, 58, 42))
    im = im.filter(ImageFilter.GaussianBlur(n / 900))
    a = np.asarray(im.resize((q, q), Image.LANCZOS)).astype(np.float32) / 255
    return a, smooth_noise(200)[:q, :q]


def chart_square(q):
    """The week in seven columns of coloured cards with small drawn signs: sun, book, bowl, ball, moon. Nothing to read."""
    n = q * 2
    im = Image.new("RGB", (n, n), (238, 230, 208))
    d = ImageDraw.Draw(im)
    cols = ((226, 176, 74), (126, 166, 120), (206, 112, 88), (112, 152, 178), (190, 150, 186))
    d.rectangle((n * 0.03, n * 0.03, n * 0.97, n * 0.12), fill=(70, 104, 122))
    for i in range(7):
        x = n * (0.085 + 0.128 * i + 0.012)
        d.ellipse((x + n * 0.03, n * 0.055, x + n * 0.07, n * 0.095), fill=(244, 226, 176))
        for j in range(5):
            y = n * (0.15 + 0.165 * j)
            c = cols[(j + (1 if i == 6 and j == 1 else 0)) % 5]
            d.rounded_rectangle((x, y, x + n * 0.108, y + n * 0.142), n * 0.012, fill=c)
            cx, cy, r = x + n * 0.054, y + n * 0.071, n * 0.026
            w = (250, 244, 228)
            if j == 0:
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=w)
                for k in range(8):
                    a = k * math.pi / 4
                    d.line((cx + math.cos(a) * r * 1.2, cy + math.sin(a) * r * 1.2, cx + math.cos(a) * r * 1.6, cy + math.sin(a) * r * 1.6), fill=w, width=int(n * 0.005))
            elif j == 1:
                d.polygon([(cx, cy - r * 0.6), (cx - r * 1.4, cy - r), (cx - r * 1.4, cy + r * 0.7), (cx, cy + r), (cx + r * 1.4, cy + r * 0.7), (cx + r * 1.4, cy - r)], fill=w)
                d.line((cx, cy - r * 0.6, cx, cy + r), fill=c, width=int(n * 0.004))
            elif j == 2:
                d.pieslice((cx - r * 1.4, cy - r * 1.4, cx + r * 1.4, cy + r * 1.2), 0, 180, fill=w)
                d.line((cx - r * 0.4, cy - r * 0.5, cx - r * 0.2, cy - r * 1.3), fill=w, width=int(n * 0.005))
                d.line((cx + r * 0.4, cy - r * 0.5, cx + r * 0.6, cy - r * 1.3), fill=w, width=int(n * 0.005))
            elif j == 3:
                d.ellipse((cx - r * 1.1, cy - r * 1.1, cx + r * 1.1, cy + r * 1.1), outline=w, width=int(n * 0.007))
                d.arc((cx - r * 2.2, cy - r, cx, cy + r), -60, 60, fill=w, width=int(n * 0.005))
                d.arc((cx, cy - r, cx + r * 2.2, cy + r), 120, 240, fill=w, width=int(n * 0.005))
            else:
                d.ellipse((cx - r * 1.2, cy - r * 1.2, cx + r * 1.2, cy + r * 1.2), fill=w)
                d.ellipse((cx - r * 0.5, cy - r * 1.4, cx + r * 1.7, cy + r * 0.8), fill=c)
    a = np.asarray(im.resize((q, q), Image.LANCZOS)).astype(np.float32) / 255
    return a, np.zeros((q, q), np.float32)


def textiles():
    q = S // 2
    c, h = np.zeros((S, S, 3), np.float32), np.zeros((S, S), np.float32)
    wv = weave(520)
    for fn, gx, gy, cloth in ((tree_square, 0, 0, True), (abstract_square, 1, 0, True), (pond_square, 0, 1, False), (chart_square, 1, 1, False)):
        a, raised = fn(q)
        box = (slice(gy * q, (gy + 1) * q), slice(gx * q, (gx + 1) * q))
        if cloth:
            a = a * (0.80 + 0.26 * wv[box][..., None]) * (0.93 + 0.12 * smooth_noise(40)[box][..., None])
        c[box] = a
        h[box] = (0.35 + 0.4 * wv[box] + 0.2 * raised) if cloth else (0.5 + 0.05 * raised)
    write("textiles", c, np.clip(h, 0, 1), 0.86, 2.4)


def leafprint():
    def sprigs(d, o):
        for i in range(4):
            for j in range(4):
                x0 = (i + (0.5 if j % 2 else 0.0) + 0.25) * S / 4
                y0 = (j + 0.86) * S / 4
                for ox in (-S, 0, S):
                    for oy in (-S, 0, S):
                        x, y = x0 + ox, y0 + oy
                        bend = 1 if (i + j) % 2 else -1
                        last = None
                        for k in range(9):
                            t = k / 8
                            px, py = x + bend * S * 0.050 * math.sin(t * 2.4), y - t * S * 0.185
                            if last:
                                d.line((last[0] * o, last[1] * o, px * o, py * o), fill=255, width=int(5 * o))
                            last = (px, py)
                            if k:
                                for s in (-1, 1):
                                    d.polygon([(u * o, v * o) for u, v in petal(px, py, -(math.pi / 2 + s * (0.95 - 0.4 * t)), S * 0.040 * (1.1 - 0.5 * t), S * 0.0095)], fill=255)
    m = mask(sprigs)

    def buds(d, o):
        for i in range(4):
            for j in range(4):
                x = ((i + (0.5 if j % 2 else 0.0) + 0.75) % 4) * S / 4
                y = (j + 0.5) * S / 4
                for k in range(6):
                    d.polygon([(u * o, v * o) for u, v in petal(x, y, k * math.pi / 3, S * 0.017, S * 0.006)], fill=255)
    b = mask(buds)
    wv = weave(300)
    slub = smooth_noise(150)
    c = mix(flat((232, 224, 202)), flat((92, 128, 108)), m * 0.88)
    c = mix(c, flat((182, 116, 96)), b * 0.85) * (0.90 + 0.12 * wv[..., None]) * (0.96 + 0.07 * slub[..., None])
    write("leafprint", c, np.clip(0.4 + 0.4 * wv + 0.1 * slub, 0, 1), 0.9, 1.6)


def bands(edges, across):
    """across: 0..1 per pixel; edges: [(end, colour)]."""
    c = np.zeros((S, S, 3), np.float32)
    last = 0.0
    for end, col in edges:
        m = (across >= last) & (across < end)
        c[m] = rgb(*col)
        last = end
    return c


def durrie():
    u = np.broadcast_to(np.arange(S)[None, :] / S, (S, S)).astype(np.float32)
    v = u.T
    w = 0.5 - np.abs(u - 0.5)
    navy, cream, madder, ochre, sage = (52, 68, 104), (214, 200, 168), (140, 52, 48), (190, 140, 66), (126, 144, 116)
    c = bands([(0.016, navy), (0.030, cream), (0.062, madder), (0.070, cream), (0.086, navy), (0.128, cream), (0.140, ochre), (0.160, cream), (0.240, sage), (0.252, cream), (0.264, ochre), (0.300, cream), (0.316, navy), (0.326, cream), (0.352, madder), (0.362, cream), (0.376, navy), (0.470, cream), (0.484, madder), (1.0, cream)], w)
    zig = np.abs(((v * 26) % 1.0) - 0.5) * 2                               # a stepped zigzag in the wide pale bands
    for centre, half in ((0.107, 0.021), (0.423, 0.047)):
        q = np.abs(w - (centre + (np.floor(zig * 6) / 6 - 0.5) * half * 1.1))
        c[q < 0.0055] = rgb(*navy)
    rib = 0.5 + 0.5 * np.sin(np.arange(S)[:, None] / S * 330 * 2 * math.pi)
    warp = 0.5 + 0.5 * np.sin(np.arange(S)[None, :] / S * 420 * 2 * math.pi)
    h = np.clip(0.25 + 0.55 * rib * (0.75 + 0.25 * warp) + 0.12 * (smooth_noise(120) - 0.5), 0, 1).astype(np.float32)
    streak = np.asarray(Image.fromarray((P.rng.random((S, 1)) * 255).astype(np.uint8)).resize((S, S))).astype(np.float32) / 255
    c = c * (0.86 + 0.16 * h[..., None]) * (0.95 + 0.09 * streak[..., None]) * (0.95 + 0.08 * smooth_noise(6)[..., None])
    write("durrie", c, h, 0.93, 3.0)


def rug():
    u = np.broadcast_to(np.arange(S)[None, :] / S * 3.0, (S, S)).astype(np.float32)
    v = np.broadcast_to(np.arange(S)[:, None] / S * 2.0, (S, S)).astype(np.float32)
    e = np.minimum(np.minimum(u, 3.0 - u), np.minimum(v, 2.0 - v))
    jute, navy, pale = rgb(178, 148, 104), rgb(52, 66, 100), rgb(214, 196, 158)
    c = np.broadcast_to(jute, (S, S, 3)).copy()
    for a, b, col in ((0.05, 0.075, navy), (0.10, 0.27, pale), (0.295, 0.315, navy), (0.34, 0.352, navy)):
        c[(e >= a) & (e < b)] = col
    along = np.where((np.minimum(v, 2.0 - v) < np.minimum(u, 3.0 - u)), u, v)
    k = np.abs(((along / 0.17) % 1.0) - 0.5) * 2
    m = np.abs(e - 0.185) / 0.075
    dia = np.abs(k) + m
    c[((dia < 0.92) & (dia > 0.66)) | (dia < 0.34)] = navy
    knots = weave(230) * 0.8 + 0.2 * smooth_noise(200)
    c = c * (0.70 + 0.36 * knots[..., None]) * (0.92 + 0.14 * smooth_noise(70)[..., None])
    write("rug", c, np.clip(knots, 0, 1), 0.95, 4.5)


def papers():
    """A cork board seen square on (1.14 x 0.64 m): sheets with grey lines for writing, a drawing, a map of the lane, two photographs."""
    cork = smooth_noise(260) * 0.5 + smooth_noise(90) * 0.3 + 0.2 * P.rng.random((S, S)).astype(np.float32)
    c = mix(flat((150, 104, 62)), flat((206, 160, 108)), np.clip(cork * 1.5 - 0.3, 0, 1))
    h = cork * 0.35
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ax, ay = S / 1.14, S / 0.64

    def sheet(x, y, w, hh, turn, col, kind):
        n = Image.new("RGBA", (int(w * 2400), int(hh * 2400)), col + (255,))
        d = ImageDraw.Draw(n)
        W, H = n.size
        ink = (92, 96, 112, 255)
        if kind == "lines":
            d.rectangle((W * 0.12, H * 0.08, W * 0.62, H * 0.115), fill=(60, 84, 120, 255))
            y0 = 0.19
            while y0 < 0.86:
                d.rectangle((W * 0.12, H * y0, W * rnd.uniform(0.55, 0.88), H * (y0 + 0.010)), fill=ink)
                y0 += 0.052
        elif kind == "chart":
            for i in range(6):
                for j in range(5):
                    d.rectangle((W * (0.08 + 0.14 * i), H * (0.18 + 0.15 * j), W * (0.205 + 0.14 * i), H * (0.31 + 0.15 * j)), fill=rnd.choice(((226, 176, 74, 255), (126, 166, 120, 255), (206, 112, 88, 255), (236, 230, 210, 255))), outline=ink)
            d.rectangle((W * 0.08, H * 0.06, W * 0.7, H * 0.11), fill=(150, 52, 48, 255))
        elif kind == "kite":
            d.rectangle((0, 0, W, H * 0.7), fill=(170, 206, 224, 255))
            d.rectangle((0, H * 0.7, W, H), fill=(132, 170, 96, 255))
            for px, py, col2 in ((0.3, 0.3, (206, 70, 60, 255)), (0.66, 0.2, (232, 180, 50, 255))):
                d.polygon([(W * px, H * (py - 0.13)), (W * (px + 0.11), H * py), (W * px, H * (py + 0.15)), (W * (px - 0.11), H * py)], fill=col2)
                d.line((W * px, H * (py + 0.15), W * 0.5, H * 0.86), fill=(90, 90, 90, 255), width=6)
            d.ellipse((W * 0.46, H * 0.74, W * 0.54, H * 0.81), fill=(120, 78, 52, 255))
            d.rectangle((W * 0.465, H * 0.81, W * 0.535, H * 0.93), fill=(60, 96, 160, 255))
        else:
            d.rectangle((W * 0.05, H * 0.06, W * 0.95, H * 0.86), fill=(150, 168, 150, 255))
            for i in range(9):
                xx = 0.12 + 0.095 * i
                t = rnd.uniform(0.0, 0.1)
                shirt = rnd.choice(((196, 92, 76, 255), (74, 104, 150, 255), (222, 206, 176, 255), (210, 160, 70, 255)))
                d.rectangle((W * (xx - 0.035), H * (0.50 + t), W * (xx + 0.035), H * 0.86), fill=shirt)
                d.ellipse((W * (xx - 0.025), H * (0.40 + t), W * (xx + 0.025), H * (0.50 + t)), fill=(118, 80, 56, 255))
        r = n.resize((int(w * ax), int(hh * ay)), Image.LANCZOS)
        r = r.rotate(turn, expand=True, resample=Image.BICUBIC)
        shade = Image.new("RGBA", r.size, (30, 20, 10, 255))
        im.paste(shade, (int(x * ax) + 5, int(y * ay) + 9), r.getchannel("A").point(lambda v: v * 0.5))
        im.paste(r, (int(x * ax), int(y * ay)), r.getchannel("A"))
        px, py = x * ax + r.size[0] / 2, y * ay + 0.012 * ay
        ImageDraw.Draw(im).ellipse((px - 0.007 * ax, py - 0.007 * ay, px + 0.007 * ax, py + 0.007 * ay), fill=rnd.choice(((190, 40, 40, 255), (40, 90, 170, 255), (220, 170, 40, 255))))
    sheet(0.05, 0.07, 0.21, 0.297, 1.5, (244, 240, 228), "lines")
    sheet(0.30, 0.05, 0.297, 0.21, -1.2, (238, 232, 214), "chart")
    sheet(0.34, 0.31, 0.21, 0.28, 2.5, (240, 236, 220), "kite")
    sheet(0.63, 0.06, 0.18, 0.13, -3.0, (246, 244, 238), "photo")
    sheet(0.60, 0.25, 0.21, 0.297, -1.8, (232, 226, 236), "lines")
    sheet(0.86, 0.09, 0.20, 0.26, 2.0, (248, 228, 170), "lines")
    sheet(0.86, 0.40, 0.18, 0.13, -2.0, (246, 244, 238), "photo")
    sheet(0.09, 0.42, 0.18, 0.15, 3.0, (206, 226, 232), "chart")
    a = np.asarray(im).astype(np.float32) / 255
    c = c * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
    h = np.where(a[..., 3] > 0.5, 0.75, h).astype(np.float32)
    write("papers", c, np.clip(h, 0, 1), 0.88, 2.0)


todo = dict(textiles=textiles, leafprint=leafprint, durrie=durrie, rug=rug, papers=papers)
if __name__ == "__main__":
    for fn in todo.values():
        fn()
    if len(sys.argv) > 2:
        tile = 640
        out = Image.new("RGB", (tile * 3, tile * 2))
        for k, name in enumerate(todo):
            im = Image.open(os.path.join(P.OUT, f"T_prop_homeroom_{name}_BC.png")).convert("RGB").resize((tile, tile), Image.LANCZOS)
            out.paste(im, (k % 3 * tile, k // 3 * tile))
        out.save(sys.argv[2])
