"""Texture sets for the classroom and the practice mock-ups. Same files and channels as pw_surfaces.py; nothing is downloaded.

Several sets are atlases: a mesh with UseMeshUV puts a part of its UV0 on a known place of the tile, so wear sits where hands, feet
and dusters really touch. v runs up the picture and all numbers are metres.

  schoolroom_board  tile 4.8  three sheets of 2.333 x 1.58 at v 0, 1.6, 3.2; u 0 in use, u 2.4 wiped clean
  schoolroom_desk   tile 2.0  cells of 0.5 (u, across) x 1.0 (v, along): v 1..2 four desk tops, v 0..1 two bench seats, two old planks
  schoolroom_wall   tile 4.0  v 0..3.3 is the wall from floor to ceiling, with the dado to 1.0; v 3.3..4 is plain limewash
  schoolroom_wall_b, practice_slate_b  the same places, calmer; these two are the ones the surface tables use
  schoolroom_floor  tile 4.0  four panels of 2 x 2: plain, stained, chalk dust, walked on
  practice_slate, practice_slate_edge, practice_chalk  ordinary tiles
  practice_drum     tile 4.4  v 0..1.8 the drum's skin (u once round), v 1.9..3.3 the two end discs at u 0..1.4 and 1.5..2.9

  python pw_schoolroom.py --out <dir> [--scans <dir>] [--only name,name] [--preview sheet.png]
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw_surfaces import Kit, finish, preview, rgb, smooth, write  # noqa: E402

SETS = {}
SCANS = ""


def texture(size):
    def wrap(fn):
        SETS[fn.__name__] = (fn, size)
        return fn
    return wrap


def scan_grey(name, tile_px, n):
    """The brightness of a scanned set, mean 0.5, at tile_px texels a tile, repeated over an n x n picture."""
    im = cv2.imread(os.path.join(SCANS, f"T_{name}_BC.png"), cv2.IMREAD_UNCHANGED)[..., :3].astype(np.float32).mean(2) / 255
    im = cv2.resize(im, (tile_px, tile_px), interpolation=cv2.INTER_AREA if tile_px < im.shape[0] else cv2.INTER_CUBIC)
    r = n // tile_px + 1
    im = np.tile(im, (r, r))[:n, :n]
    return np.clip(0.5 + (im - im.mean()) / (im.std() * 6), 0, 1)


def lay(base, colour, mask):
    """Paints a colour over a picture, in place, row block by row block to keep memory low."""
    c = np.asarray(colour, np.float32)
    for i in range(3):
        base[..., i] += (c[i] - base[..., i]) * mask
    return base


class Pen:
    """Draws anti-aliased strokes on a mask, in metres; v up."""

    def __init__(self, w_m, h_m, px, rng):
        self.px, self.h, self.rng = px, h_m, rng
        self.m = np.zeros((int(round(h_m * px)), int(round(w_m * px))), np.float32)

    def line(self, pts, width_m, a=1.0):
        q = np.array([[x * self.px * 16, (self.h - y) * self.px * 16] for x, y in pts], np.float32)
        lo, hi = q.min(0) / 16 - 4, q.max(0) / 16 + 4
        t = max(1, int(round(width_m * self.px)))
        x0, y0 = max(0, int(lo[0]) - t), max(0, int(lo[1]) - t)
        x1, y1 = min(self.m.shape[1], int(hi[0]) + t), min(self.m.shape[0], int(hi[1]) + t)
        if x1 <= x0 or y1 <= y0:
            return
        tmp = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.polylines(tmp, [np.round(q - [x0 * 16, y0 * 16]).astype(np.int32)], False, int(255 * min(1, a)), t, cv2.LINE_AA, 4)
        np.maximum(self.m[y0:y1, x0:x1], tmp.astype(np.float32) / 255, out=self.m[y0:y1, x0:x1])

    def words(self, x, y, length, size, width, a=1.0):
        """A line of handwriting that says nothing: hooked strokes hung from a head line, with word gaps."""
        r, end = self.rng, x + length
        while x < end:
            w = r.uniform(1.2, 4.2) * size
            tilt = r.uniform(-0.02, 0.02)
            self.line([(x, y + r.uniform(-.03, .03) * size), (x + w * 0.96, y + w * tilt)], width, a * r.uniform(0.7, 1))
            u = x + size * 0.2
            while u < x + w - size * 0.3:
                s, k = size * r.uniform(0.45, 0.85), r.uniform(-0.5, 0.5)
                pts, ph = [], r.uniform(0, 6.28)
                for i in range(12):
                    t = i / 11
                    pts.append((u + s * (0.30 * math.sin(ph + t * (4 + 3 * k)) + 0.12 * t), y - s * t * r.uniform(0.96, 1.04)))
                self.line(pts, width, a * r.uniform(0.6, 1))
                if r.random() < 0.4:
                    self.line([(u - s * 0.2, y - s * 0.6), (u + s * 0.35, y - s * r.uniform(0.2, 0.5))], width, a * 0.8)
                u += size * r.uniform(0.45, 0.8)
            x += w + size * r.uniform(0.35, 0.8)

    def arc(self, cx, cy, r, a0, a1, width, a=1.0, wob=0.01):
        p, n = self.rng.uniform(0, 6), max(8, int(abs(a1 - a0) * 14))
        self.line([(cx + r * (1 + wob * math.sin(p + 3 * t)) * math.cos(t), cy + r * (1 + wob * math.cos(p + 2 * t)) * math.sin(t))
                   for t in np.linspace(a0, a1, n)], width, a)

    def stroke(self, a, b, width, k=1.0, wob=0.003):
        p = self.rng.uniform(0, 6)
        d = (b[0] - a[0], b[1] - a[1])
        self.line([(a[0] + d[0] * t + wob * math.sin(p + 4 * t), a[1] + d[1] * t + wob * math.cos(p + 5 * t)) for t in np.linspace(0, 1, 12)], width, k)


# ------------------------------------------------------------ classroom
def duster(pen_shape, px, rng, passes, area):
    """Felt duster passes: (how much is wiped off, the dust it leaves in streaks)."""
    h, w = pen_shape
    off, left = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for _ in range(passes):
        x, y = rng.uniform(area[0], area[2]), rng.uniform(area[1], area[3])
        long, wide = rng.uniform(0.6, 2.2), rng.uniform(0.09, 0.14)
        turn, bend = rng.uniform(-0.35, 0.35) + (math.pi / 2 if rng.random() < 0.06 else 0), rng.uniform(-0.5, 0.5)
        n = 26
        spine = []
        for t in np.linspace(-0.5, 0.5, n):
            a = turn + bend * t
            spine.append((x + long * t * math.cos(a), y + long * t * math.sin(a)))
        spine = np.array(spine)
        nor = np.array([-math.sin(turn), math.cos(turn)])
        k = 30
        for j in range(k):
            o = (j / (k - 1) - 0.5) * wide
            q = np.round((spine + nor * o) * px * 16).astype(np.int32)
            edge = 1.5 if j in (0, k - 1) else 1.0
            tmp_v = rng.uniform(0.02, 0.36) ** 1.4 * edge
            cv2.polylines(left, [q], False, float(min(0.5, tmp_v)), max(1, int(wide * px / k) + 1), cv2.LINE_AA, 4)
        cv2.polylines(off, [np.round(spine * px * 16).astype(np.int32)], False, float(rng.uniform(0.75, 0.96)), int(wide * px), cv2.LINE_AA, 4)
    return off, left


def board_canvas(k: Kit, used, px, W=7.0, H=1.58):
    r = k.rng
    h, w = int(round(H * px)), int(round(W * px))
    cols = np.arange(w) % k.n
    grain = k.fbm(260, 1400, 0.3)[:h][:, cols]
    cloud = k.fbm(1, 9, 1.4)[:h][:, cols]
    film = np.full((h, w), 0.07, np.float32) + 0.16 * cloud
    for lesson in range(3 if used else 2):                       # earlier lessons, each wiped but never washed
        pen = Pen(W, H, px, r)
        for col in range(5):
            x0 = 0.2 + col * 1.36
            for line in range(9):
                if r.random() < 0.7:
                    pen.words(x0, H - 0.16 - line * 0.155, r.uniform(0.5, 1.15), 0.075, 0.006, 0.8)
        film = np.maximum(film, cv2.GaussianBlur(pen.m, (0, 0), 2.2) * (0.35 + 0.4 * grain))
        off, left = duster((h, w), px, r, 95, (0, 0, W, H))
        off, left = cv2.GaussianBlur(off, (0, 0), 16), cv2.GaussianBlur(left, (0, 0), 3.0)
        film = film * (1 - off * 0.80) + left * (0.55 + 0.5 * grain) * (0.75 if used else 0.45)
    yy = np.linspace(1, 0, h, dtype=np.float32)[:, None]         # dust slides to the tray and lies in the corners
    film += (0.16 * np.exp(-yy / 0.05) + 0.05 * np.exp(-yy / 0.25)) * (0.6 + 0.8 * cloud)
    fresh = np.zeros((h, w), np.float32)
    if used:
        pen = Pen(W, H, px, r)
        c = 0.0058
        ln = lambda a, b, q=c: pen.stroke(a, b, q, r.uniform(0.85, 1))
        # Left: a water tank with a pipe in and a pipe out, and the level marked.
        ln((0.35, 1.18), (0.35, 0.36)); ln((0.35, 0.36), (1.25, 0.355)); ln((1.25, 0.355), (1.255, 1.19))
        for i in range(9):
            pen.line([(0.37 + 0.098 * i + 0.022 * t, 0.86 + 0.012 * math.sin(t * 3.1)) for t in (0, 1, 2, 3)], c, 0.9)
        for a, b in (((0.10, 1.32), (0.52, 1.32)), ((0.10, 1.25), (0.45, 1.25)), ((0.52, 1.32), (0.52, 1.10)), ((0.45, 1.25), (0.45, 1.10)),
                     ((1.25, 0.50), (1.62, 0.50)), ((1.25, 0.43), (1.62, 0.43)), ((0.485, 1.06), (0.485, 0.93)), ((1.68, 0.465), (1.86, 0.465))):
            ln(a, b)
        for q in ((0.485, 0.93, 0.03, 0.05), (1.86, 0.465, -0.05, 0.03)):
            ln((q[0], q[1]), (q[0] + q[2], q[1] + q[3])); ln((q[0], q[1]), (q[0] - (q[2] if q[3] > 0.04 else -q[2]), q[1] + (q[3] if q[3] > 0.04 else -q[3])))
        for i in range(6):
            pen.words(1.48, 1.28 - 0.12 * i, r.uniform(0.45, 0.85), 0.066, c, 0.95)
        # Middle: a circle theorem and two lines of working.
        cx, cy, rr = 3.02, 0.80, 0.36
        pen.arc(cx, cy, rr, 0.3, 0.3 + math.tau * 1.03, c, 1, 0.012)
        tri = [(cx + rr * math.cos(a), cy + rr * math.sin(a)) for a in (1.95, 3.55, 5.80)]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            ln(tri[a], tri[b])
        ln((cx, cy), tri[1]); ln((cx, cy), tri[2]); pen.arc(cx, cy, 0.06, 3.6, 5.8, c)
        for i in range(5):
            pen.words(3.62, 1.33 - 0.135 * i, r.uniform(0.6, 1.0), 0.07, c, 0.95)
        ln((3.62, 0.60), (4.30, 0.605))
        pen.arc(3.92, 0.52, 0.10, 0, math.tau * 1.05, c * 0.9, 0.9, 0.05)
        # Right: axes, a curve and the area hatched under it.
        ox, oy = 5.15, 0.38
        ln((ox - 0.1, oy), (ox + 1.45, oy + 0.01)); ln((ox, oy - 0.1), (ox - 0.01, oy + 0.95))
        f = lambda t: 0.10 + 0.70 * math.exp(-((t - 0.72) / 0.36) ** 2)
        pen.line([(ox + t, oy + f(t) + 0.003 * math.sin(t * 40)) for t in np.linspace(0.03, 1.38, 60)], c, 1)
        for i in range(15):
            t = 0.42 + 0.042 * i
            pen.stroke((ox + t, oy + 0.012), (ox + t + 0.03, oy + f(t + 0.03) - 0.015), c * 0.7, 0.7)
        for i in range(1, 7):
            ln((ox + 0.2 * i, oy - 0.016), (ox + 0.2 * i, oy + 0.018))
        for i in range(3):
            pen.words(5.30, 1.40 - 0.09 * i, r.uniform(0.5, 1.1), 0.055, c * 0.8, 0.8)
        skip = k.fbm(300, 1600, 0.2)[1500:1500 + h][:, cols]     # chalk only takes on the high spots of the paint
        fresh = cv2.GaussianBlur(pen.m, (0, 0), 0.8) * smooth(0.30, 0.52, skip + 0.10)
        halo = cv2.GaussianBlur(pen.m, (0, 0), 9) * 0.10
        film += halo
    return np.clip(film, 0, 0.62), np.clip(fresh, 0, 1), grain, cloud


@texture(4096)
def schoolroom_board(k: Kit):
    """Green-black board paint under years of chalk."""
    n, tile = k.n, 4.8
    px = n / tile
    film, fresh = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    sheet = int(round(7.0 / 3 * px))
    for side, used in ((0.0, True), (2.4, False)):
        a, b, _, _ = board_canvas(k, used, px)
        x = int(round(side * px))
        for i in range(3):
            top = n - int(round((1.6 * i + 1.58) * px))
            piece_a, piece_b = a[:, i * sheet:(i + 1) * sheet], b[:, i * sheet:(i + 1) * sheet]
            film[top:top + a.shape[0], x:x + piece_a.shape[1]] = piece_a
            fresh[top:top + a.shape[0], x:x + piece_b.shape[1]] = piece_b
    roll, grain = k.fbm(60, 420, 0.8, aspect=0.6), k.fbm(300, 1500, 0.3)
    tone = k.fbm(1, 8, 1.4)
    colour = np.empty((n, n, 3), np.float32)
    colour[:] = rgb(41, 54, 48)
    colour *= (0.82 + 0.36 * tone)[..., None]
    chalk = np.clip(film * (0.75 + 0.5 * grain) + fresh * 0.86, 0, 0.94)
    lay(colour, rgb(222, 224, 214), chalk)
    return finish(k, colour, 0.0, 0.4 + 0.3 * (roll - 0.5) + 0.14 * grain + 0.18 * fresh, 0.70 + 0.26 * np.clip(chalk * 1.8, 0, 1), depth_mm=0.45, tile_m=tile, ao_strength=0.4)


@texture(4096)
def schoolroom_desk(k: Kit):
    """Thirty-year-old teak desk tops and seats: varnish gone where arms rest, ink, pen scores, compass work."""
    n, tile, r = k.n, 2.0, k.rng
    px = n / tile
    wood = scan_grey("scan_oak_veneer_01", int(1.2 * px), n)
    fine = k.fbm(90, 1500, 0.8, aspect=7.0)
    tone = np.clip(0.55 * wood + 0.45 * fine, 0, 1)
    U, V = k.u * tile, (1 - k.v) * tile
    cu, cv_ = np.minimum((U / 0.5).astype(int), 3), np.minimum(V.astype(int), 1)
    u, v = U - cu * 0.5, V - cv_
    cloud, blot = k.fbm(4, 40, 1.3), k.fbm(16, 200, 1.0)
    wear, grime = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    shine = np.zeros((n, n), np.float32)
    g = lambda x, c, s: np.exp(-(((x - c) / s) ** 2))
    for c in range(4):
        m = (cu == c) & (cv_ == 1)
        dv = [0.25 + r.uniform(-.03, .03), 0.75 + r.uniform(-.03, .03)]
        arms = sum(g(v[m], q, 0.17) for q in dv) * g(u[m], 0.37, 0.15)
        wear[m] = arms * r.uniform(0.85, 1.1) + 0.40 * g(u[m], 0.452, 0.018)
        shine[m] = g(u[m], 0.44, 0.03) * 0.8
        grime[m] = 0.8 * g(u[m], 0.0, 0.05) + 0.30 * (1 - arms) + 0.6 * (g(v[m], 0, 0.03) + g(v[m], 1, 0.03))
    for c in range(2):
        m = (cu == c) & (cv_ == 0)
        seat = (g(v[m], 0.26, 0.19) + g(v[m], 0.74, 0.19)) * g(u[m], 0.15, 0.13)
        wear[m] = 0.50 * seat + 0.35 * g(u[m], 0.285, 0.020) + 0.3 * g(u[m], 0.0, 0.015)
        shine[m] = seat * 1.0
        grime[m] = 0.5 * (1 - seat)
    m = (cu >= 2) & (cv_ == 0)
    wear[m] = 0.10 + 0.35 * (g(v[m], 0, 0.04) + g(v[m], 1, 0.04))
    grime[m] = 0.35
    bare = 0.80 * smooth(0.22, 0.86, wear * 0.95 + (cloud - 0.5) * 0.55 + (fine - 0.5) * 0.75 + (blot - 0.5) * 0.35)
    dark, light, raw = rgb(64, 37, 21), rgb(150, 98, 58), rgb(178, 134, 92)
    colour = np.empty((n, n, 3), np.float32)
    for i in range(3):
        varnish = dark[i] + (light[i] - dark[i]) * tone
        worn = raw[i] * (0.62 + 0.62 * tone)
        colour[..., i] = varnish + (worn - varnish) * bare * 0.85
    dirt = np.clip(grime * (0.35 + 0.9 * cloud) + 0.35 * smooth(0.55, 0.8, blot) * bare, 0, 1)
    lay(colour, rgb(38, 30, 24), dirt * 0.55)
    # Marks. Dark ink soaks along the grain, scores show pale wood, carving is cut and filled with dirt.
    ink, score, cut = Pen(tile, tile, px, r), Pen(tile, tile, px, r), Pen(tile, tile, px, r)
    for c in range(4):
        x0 = 0.5 * c
        for _ in range(26):
            a = r.uniform(0, math.pi)
            x, y, l = x0 + r.uniform(0.06, 0.42), 1 + r.uniform(0.05, 0.95), r.uniform(0.02, 0.16)
            score.stroke((x, y), (min(x0 + 0.445, max(x0 + 0.01, x + l * math.cos(a))), min(1.99, y + l * math.sin(a))), r.uniform(0.0004, 0.0011), r.uniform(0.3, 0.9), 0.001)
        for _ in range(7):
            x, y, s = x0 + r.uniform(0.08, 0.40), 1 + r.uniform(0.08, 0.92), r.uniform(0.010, 0.024)
            kind = r.integers(0, 6)
            pen, q = (cut, 0.0015) if r.random() < 0.6 else (ink, 0.0008)
            if kind == 0:
                for i in range(5):
                    pen.stroke((x + s * 0.4 * i, y), (x + s * 0.4 * i + 0.002, y + s * 1.6), q, 1, 0.0005)
                pen.stroke((x - s * 0.3, y + s * 0.3), (x + s * 2, y + s * 1.3), q, 1, 0.0005)
            elif kind == 1:
                for i in range(6):
                    a = i * math.pi / 3
                    pen.arc(x + s * math.cos(a), y + s * math.sin(a), s, a + 2.09, a + 4.19, q * 0.6, 0.9, 0)
                pen.arc(x, y, s, 0, 6.4, q * 0.6, 0.9, 0)
            elif kind == 2:
                for d in (-0.35, 0.35):
                    pen.stroke((x + d * s * 2, y - s), (x + d * s * 2, y + s), q, 1, 0.0005); pen.stroke((x - s, y + d * s * 2), (x + s, y + d * s * 2), q, 1, 0.0005)
            elif kind == 3:
                p5 = [(x + s * math.cos(1.57 + i * 2.513), y + s * math.sin(1.57 + i * 2.513)) for i in range(6)]
                pen.line(p5, q, 1)
            elif kind == 4:
                pen.line([(x + s * 0.08 * t * math.cos(t), y + s * 0.08 * t * math.sin(t)) for t in np.linspace(0, 14, 60)], q * 0.7, 0.9)
            else:
                for i in range(12):
                    cut.arc(x + r.uniform(-.03, .03), y + r.uniform(-.03, .03), 0.0006, 0, 6.3, 0.0011, 1, 0)
        for _ in range(3):                                        # a tea ring, a blot, a smear
            ink.arc(x0 + r.uniform(0.10, 0.36), 1 + r.uniform(0.1, 0.9), 0.036, r.uniform(0, 3), r.uniform(4, 7), 0.0016, 0.20, 0.02)
        for _ in range(4):
            x, y = x0 + r.uniform(0.04, 0.40), 1 + r.uniform(0.05, 0.95)
            for i in range(int(r.integers(1, 5))):
                a = r.uniform(0.002, 0.007)
                ink.arc(x + r.uniform(-.02, .02), y + r.uniform(-.02, .02), a * 0.5, 0, 6.3, a, r.uniform(0.5, 0.9), 0.2)
    for c in range(4):
        for _ in range(30):
            x, y = 0.5 * c + r.uniform(0.02, 0.28), r.uniform(0.03, 0.97)
            score.stroke((x, y), (x + r.uniform(-.02, .02), y + r.uniform(0.02, 0.10)), r.uniform(0.0004, 0.001), r.uniform(0.2, 0.7), 0.001)
    soak = cv2.GaussianBlur(ink.m, (0, 0), sigmaX=1.0, sigmaY=5.0) * (0.55 + 0.7 * fine)
    lay(colour, rgb(28, 32, 62), np.clip(soak * 0.9 + ink.m * 0.35, 0, 0.88))
    lay(colour, rgb(196, 164, 124), score.m * 0.55)
    cutm = cv2.GaussianBlur(cut.m, (0, 0), 0.8)
    lay(colour, rgb(26, 18, 13), np.clip(cutm * 1.1, 0, 0.9))
    rough = np.clip(0.42 + 0.34 * bare - 0.24 * shine * (0.6 + 0.6 * cloud) + 0.10 * dirt + 0.08 * (fine - 0.5), 0.22, 0.95)
    height = 0.55 + 0.20 * (tone - 0.5) - 0.10 * bare - 0.30 * score.m - 0.52 * cutm
    return finish(k, colour, 0.0, height, rough, depth_mm=1.3, tile_m=tile, ao_strength=0.7)


def cracks(pen, r, x, y, a, length, width, fork=0.10):
    pts = [(x, y)]
    for _ in range(int(length / 0.012)):
        a += r.normal(0, 0.30)
        x, y = x + 0.012 * math.cos(a), y + 0.012 * math.sin(a)
        pts.append((x, y))
        if r.random() < fork and length > 0.12:
            cracks(pen, r, x, y, a + r.choice([-1, 1]) * r.uniform(0.5, 1.2), length * 0.35, width * 0.8, fork * 0.5)
    for d in (-pen.w, 0, pen.w):
        pen.line([(p + d, q) for p, q in pts], width, 0.9)


@texture(4096)
def schoolroom_wall(k: Kit):
    return wall_picture(k, 0.2, 1.0, 0.0, 1.0)


@texture(4096)
def schoolroom_wall_b(k: Kit):
    """The wall in use now: rounder brush marks and a dado that is chipped at desk height and by the floor, not all over."""
    return wall_picture(k, 0.75, 0.45, 0.075, 0.6)


def wall_picture(k: Kit, aspect, brushed, kept, spread):
    """Cream limewash above a green enamel dado, as one picture of the whole height of the wall. kept: paint that still holds; spread: how patchy the chips are."""
    n, tile, r = k.n, 4.0, k.rng
    px = n / tile
    Z = ((1 - k.v) * tile).astype(np.float32)
    brush, grain = k.warp(k.fbm(20, 300, 1.0, aspect=aspect), 0.004), k.fbm(200, 1500, 0.45)
    lumps, cloud = k.fbm(8, 60, 1.3), k.fbm(4, 26, 1.2)
    edge = 1.0 + 0.0022 * (k.fbm(10, 300, 0.7) - 0.5) * 4            # the painter's line wanders by a hair
    dado = smooth(-0.0012, 0.0012, edge - Z)
    colour = np.empty((n, n, 3), np.float32)
    lime, green = rgb(224, 210, 176), rgb(92, 128, 104)
    for i in range(3):
        upper = lime[i] * (0.93 + 0.05 * (1 - brushed) + 0.10 * brushed * brush + 0.05 * (cloud - 0.5))
        lower = green[i] * (0.86 + 0.16 * lumps + 0.10 * brushed * (brush - 0.5))
        colour[..., i] = upper + (lower - upper) * dado
    rough = 0.90 - 0.44 * dado + 0.10 * (grain - 0.5)
    height = 0.55 + 0.30 * (lumps - 0.5) + 0.16 * brushed * (brush - 0.5) + 0.10 * (grain - 0.5) * (1 - 0.6 * dado) + 0.05 * dado
    # Dark line that finishes the dado.
    line = smooth(-0.0010, 0.0010, 0.016 - np.abs(Z - 0.992))
    lay(colour, rgb(60, 84, 70), line * 0.85)
    # Above the dado: hands, shoulders, old tape, nails, a filled hole, hairline cracks, a faint tide mark under the ceiling.
    reach = np.exp(-(((Z - 1.18) / 0.26) ** 2)) * (1 - dado)
    lay(colour, rgb(150, 132, 104), reach * np.clip((cloud - 0.36) * 1.5, 0, 0.6) * 0.34)
    tide = 3.16 + 0.10 * (k.fbm(2, 12, 1.4) - 0.5) * 2
    lay(colour, rgb(170, 138, 90), 0.40 * np.exp(-(((Z - tide) / 0.012) ** 2)) * smooth(0.45, 0.7, cloud) + 0.10 * smooth(0.0, 0.1, Z - tide) * (Z < 3.32))
    marks, crack, nail, tape = (Pen(tile, tile, px, r) for _ in range(4))
    for q in (marks, crack, nail, tape):
        q.w = tile
    for x, y, a, l in ((0.62, 3.28, -1.5, 0.75), (2.55, 3.26, -1.9, 0.5), (3.30, 1.03, 1.2, 0.55), (1.55, 2.2, 0.4, 0.45), (2.9, 1.9, -0.4, 0.3)):
        cracks(crack, r, x, y, a, l, 0.0010)
    for x, y in ((0.35, 1.92), (0.98, 1.90), (1.62, 2.36), (2.33, 1.88), (2.86, 2.41), (3.62, 1.90), (3.65, 1.42)):
        nail.arc(x, y, 0.0014, 0, 6.3, 0.0030, 1, 0)
        marks.stroke((x, y - 0.004), (x + r.uniform(-.004, .004), y - r.uniform(0.05, 0.16)), 0.0035, 0.34, 0.001)
    for x, y, t in ((0.30, 1.52, 0.1), (0.72, 1.53, -0.2), (1.30, 1.70, 1.4), (2.62, 1.48, 0.0), (3.02, 1.47, 0.3), (2.64, 1.86, -0.1)):
        for d in np.linspace(-0.007, 0.007, 14):
            tape.stroke((x - 0.022 * math.cos(t) - d * math.sin(t), y - 0.022 * math.sin(t) + d * math.cos(t)), (x + 0.022 * math.cos(t) - d * math.sin(t), y + 0.022 * math.sin(t) + d * math.cos(t)), 0.0016, 1, 0.0002)
    lay(colour, rgb(196, 168, 108), tape.m * (0.35 + 0.3 * grain))
    lay(colour, rgb(120, 82, 52), cv2.GaussianBlur(marks.m, (0, 0), 1.6))
    lay(colour, rgb(120, 106, 86), crack.m * 0.8)
    lay(colour, rgb(52, 36, 28), nail.m)
    for x, y, a, b in ((1.12, 1.62, 0.10, 0.07), (2.18, 2.62, 0.16, 0.10), (3.42, 2.30, 0.07, 0.09)):      # filler that never took the same paint
        d = np.sqrt((((k.u * tile) - x) / a) ** 2 + ((Z - y) / b) ** 2) + (cloud - 0.5) * 2.2 + (lumps - 0.5) * 1.6 + (grain - 0.5) * 0.3
        f = smooth(1.12, 0.90, d)
        lay(colour, rgb(232, 224, 200), f * 0.45)
        height += f * 0.10
    # The dado takes the beating: chips to the older cream and to grey plaster, shoe rubber, a mop line, and a rubbed band at desk height.
    chips = k.fbm(26, 420, 1.0)
    where = k.fbm(5, 40, 1.1) - 0.5
    want = -0.03 - kept + 0.13 * np.exp(-Z / 0.10) + 0.10 * np.exp(-(((Z - 0.74) / 0.05) ** 2)) + 0.05 * np.exp(-(((Z - 0.44) / 0.05) ** 2))
    first = dado * smooth(0.0, 0.012, want - 0.10 + (chips - 0.70) * 0.55 + 0.50 * spread * where)
    deep = dado * smooth(0.0, 0.012, want - 0.15 + (chips - 0.76) * 0.55 + 0.50 * spread * where)
    lay(colour, rgb(206, 196, 166), first)
    lay(colour, rgb(150, 142, 130), deep)
    rub = Pen(tile, tile, px, r)
    for _ in range(170):
        x, y, l = r.uniform(0, tile), abs(r.normal(0, 0.16)) + 0.05, r.uniform(0.02, 0.13)
        a = r.choice([0, math.pi]) + r.normal(0, 0.35)
        rub.stroke((x, y), (x + l * math.cos(a), max(0.02, y + l * math.sin(a))), r.uniform(0.001, 0.005), r.uniform(0.2, 0.8), 0.003)
    for _ in range(60):
        x, y = r.uniform(0, tile), r.normal(0.74, 0.05)
        rub.stroke((x, y), (x + r.uniform(-.12, .12), y + r.normal(0, 0.006)), r.uniform(0.001, 0.004), r.uniform(0.2, 0.6), 0.002)
    lay(colour, rgb(38, 38, 36), cv2.GaussianBlur(rub.m, (0, 0), 1.2) * dado * (0.35 + 0.6 * grain) * 0.8)
    mop = np.exp(-Z / 0.045) * (0.55 + 0.7 * cloud) + 0.5 * np.exp(-Z / 0.20) * smooth(0.45, 0.75, cloud)
    lay(colour, rgb(66, 60, 50), np.clip(mop * 0.62, 0, 0.6))
    rough = np.clip(rough + 0.36 * np.maximum(first, deep) + 0.10 * np.clip(mop, 0, 1) + 0.12 * dado * (cloud - 0.5), 0.30, 0.97)
    height = height - 0.10 * first - 0.22 * deep - 0.5 * crack.m - 0.5 * nail.m + 0.03 * tape.m
    return finish(k, colour, 0.0, height, rough, depth_mm=2.6, tile_m=tile, ao_strength=0.8)


@texture(4096)
def schoolroom_floor(k: Kit):
    """Steel-trowelled cement laid in 2 m panels, worn dull and bright."""
    n, tile, r = k.n, 4.0, k.rng
    px = n / tile
    U, V = k.u * tile, (1 - k.v) * tile
    pu, pv = (U >= 2).astype(int), (V >= 2).astype(int)
    pid = pu + 2 * pv                                             # 0 plain, 1 stained, 2 chalk dust, 3 walked on
    u, v = U - 2 * pu, V - 2 * pv
    base = scan_grey("scan_concrete_floor_worn_001", 2048, n)
    swirl, cloud, grain, spots = k.warp(k.fbm(10, 120, 1.3), 0.03), k.fbm(3, 22, 1.3), k.fbm(250, 1500, 0.4), k.fbm(40, 300, 0.8)
    tone = np.array([0.0, -0.05, 0.02, 0.05])[pid]
    lum = np.clip(0.50 + tone + 0.20 * (base - 0.5) + 0.22 * (swirl - 0.5) + 0.30 * (cloud - 0.5) + 0.06 * (grain - 0.5), 0, 1).astype(np.float32)
    colour = np.empty((n, n, 3), np.float32)
    lo, hi = rgb(98, 92, 82), rgb(188, 178, 160)
    for i in range(3):
        colour[..., i] = lo[i] + (hi[i] - lo[i]) * lum
    scratch, crack, foot = (Pen(tile, tile, px, r) for _ in range(3))
    crack.w = 100.0
    for _ in range(420):                                          # desk feet dragged a little each day
        x, y = r.uniform(0, tile), r.uniform(0, tile)
        a, l = r.normal(0, 0.5) + (math.pi / 2 if r.random() < 0.6 else 0), r.uniform(0.02, 0.22)
        scratch.stroke((x, y), (x + l * math.cos(a), y + l * math.sin(a)), r.uniform(0.0006, 0.0022), r.uniform(0.15, 0.7), 0.004)
    cracks(crack, r, 2.1, 0.02, 1.1, 1.5, 0.0013, 0.05); cracks(crack, r, 0.4, 2.02, 0.5, 0.6, 0.0011, 0.05); cracks(crack, r, 3.98, 3.2, 2.9, 0.8, 0.0012, 0.05)
    inside = (np.minimum(np.minimum(u, 2 - u), np.minimum(v, 2 - v)) > 0.006).astype(np.float32)
    lay(colour, rgb(190, 182, 168), scratch.m * 0.45 * inside)
    lay(colour, rgb(48, 43, 37), crack.m * 0.85 * inside)
    stain = (pid == 1) * smooth(0.60, 0.74, cloud + 0.10 * (spots - 0.5))
    lay(colour, rgb(66, 58, 48), stain * 0.45)
    rim = np.exp(-np.minimum(np.minimum(u, 2 - u), np.minimum(v, 2 - v)) / 0.02)
    lay(colour, rgb(58, 52, 44), np.clip(rim * (0.35 + 0.5 * swirl), 0, 0.7))
    lay(colour, rgb(46, 40, 36), smooth(0.86, 0.94, spots) * 0.45)
    # Panel 2 lies before the blackboard: fallen chalk, trodden into shoe prints. Panel 3 is the aisle, polished by feet.
    for _ in range(46):
        x, y, a, s = r.uniform(0.1, 1.9), 2 + r.uniform(0.1, 1.9), r.normal(0, 0.9), r.choice([-1, 1])
        c0, s0 = math.cos(a), math.sin(a)
        for part, (cy, ln, wd) in enumerate(((0.045, 0.150, 0.088), (-0.085, 0.060, 0.064))):
            for t in np.linspace(-ln / 2, ln / 2, 9 if part == 0 else 5):
                half = wd / 2 * math.sqrt(max(0.05, 1 - (t / (ln / 2 + 0.01)) ** 2))
                px0, py0 = (0.006 * s + -half), cy + t
                foot.line([(x + px0 * c0 - py0 * s0, y + px0 * s0 + py0 * c0), (x + (px0 + 2 * half) * c0 - py0 * s0, y + (px0 + 2 * half) * s0 + py0 * c0)], 0.018, 0.35 + 0.3 * r.random())
    dust = (pid == 2) * (0.12 + 0.20 * smooth(0.35, 0.75, cloud) * (0.5 + swirl))
    dust = np.clip(dust * (1 - 0.7 * foot.m) + 0.34 * cv2.GaussianBlur(foot.m, (0, 0), 1.5) * (swirl > 0.52) * (pid == 2), 0, 0.7) * (0.55 + 0.9 * grain)
    lay(colour, rgb(226, 224, 214), dust)
    walked = (pid == 3) * np.exp(-(((u - 1.0) / 0.52) ** 2)) * (0.6 + 0.8 * swirl)
    lay(colour, rgb(150, 140, 124), walked * 0.35)
    rough = np.clip(0.60 + 0.18 * (cloud - 0.5) + 0.22 * (base - 0.5) - 0.26 * walked + 0.35 * dust + 0.12 * stain + 0.10 * scratch.m - 0.10 * smooth(0.55, 0.8, swirl), 0.26, 0.97)
    height = 0.6 + 0.25 * (swirl - 0.5) + 0.20 * (base - 0.5) + 0.06 * (grain - 0.5) - 0.25 * scratch.m * inside - 0.5 * crack.m * inside
    return finish(k, colour, 0.0, height, rough, depth_mm=2.0, tile_m=tile, ao_strength=0.7)


# ------------------------------------------------------------ practice mock-ups
@texture(2048)
def practice_slate(k: Kit):
    return slate_picture(k, 6, 0.55, 0.60, (52, 58, 66))


@texture(2048)
def practice_slate_b(k: Kit):
    """The slate in use now: three broad clefts instead of many contour lines, less chalk in them, greyer stone."""
    return slate_picture(k, 3, 0.20, 0.20, (60, 62, 65))


def slate_picture(k: Kit, clefts, pale_rim, dusty, stone):
    """Riven roofing slate: flat clefts that step down flake by flake, chalk in every ledge and a wiped lesson on the face. Tile 1.5 m."""
    n, tile, r = k.n, 1.5, k.rng
    px = n / tile
    a, b, fine, grain = k.warp(k.fbm(1.5, 14, 2.1), 0.012, 6, 60), k.warp(k.fbm(4, 30, 2.0), 0.006, 10, 90), k.fbm(60, 500, 1.2), k.fbm(200, 1000, 0.4)
    steps = np.zeros((n, n), np.float32)
    for i, t in enumerate(np.linspace(0.26, 0.76, clefts) if clefts > 3 else (0.34, 0.50, 0.66)):
        steps += smooth(t - 0.006, t + 0.006, a + 0.025 * (fine - 0.5)) / clefts
    small = np.zeros((n, n), np.float32)
    for t in (0.36, 0.64):
        small += smooth(t - 0.01, t + 0.01, b + 0.03 * (fine - 0.5)) / 2
    height = np.clip(0.70 * steps + 0.18 * small + 0.10 * (a - 0.5) + 0.025 * fine + 0.012 * grain, 0, 1)
    ledge = np.clip((k.blur(height, 5) - height) * 9, 0, 1)
    rim = np.clip((height - k.blur(height, 3)) * 12, 0, 1)
    colour = np.empty((n, n, 3), np.float32)
    colour[:] = rgb(*stone)
    colour *= (0.72 + 0.45 * a + 0.22 * (fine - 0.5))[..., None]
    lay(colour, rgb(104, 112, 118), rim * pale_rim)
    lay(colour, rgb(112, 78, 52), smooth(0.62, 0.8, b) * smooth(0.5, 0.7, a) * 0.35)
    pen, scr = Pen(tile, tile, px, r), Pen(tile, tile, px, r)
    for _ in range(9):
        pen.words(r.uniform(0.02, 0.8), r.uniform(0.12, 1.45), r.uniform(0.3, 0.65), r.uniform(0.045, 0.08), 0.0045, 0.8)
    for _ in range(4):
        pen.arc(r.uniform(0.3, 1.2), r.uniform(0.3, 1.2), r.uniform(0.08, 0.22), 0, r.uniform(3, 6.5), 0.0045, 0.8)
        x, y = r.uniform(0.2, 1.3), r.uniform(0.2, 1.3)
        pen.stroke((x, y), (x + r.uniform(-.3, .3), y + r.uniform(-.3, .3)), 0.0045, 0.8)
    for _ in range(150):
        x, y, t, l = r.uniform(0, 1.5), r.uniform(0, 1.5), r.normal(0.6, 0.5), r.uniform(0.02, 0.24)
        scr.stroke((x, y), (x + l * math.cos(t), y + l * math.sin(t)), r.uniform(0.0008, 0.002), r.uniform(0.2, 0.9), 0.002)
    ghost = cv2.GaussianBlur(pen.m, (0, 0), 1.4) * smooth(0.32, 0.62, a) * (0.3 + 0.8 * grain)
    chalk = np.clip(ledge * dusty * (0.4 + b) + ghost * 0.62 + 0.10 * smooth(0.5, 0.8, k.fbm(2, 14, 1.2)) * (0.5 + grain), 0, 0.85)
    lay(colour, rgb(150, 156, 158), scr.m * 0.5)
    lay(colour, rgb(222, 224, 218), chalk)
    return finish(k, colour, 0.0, np.clip(height - 0.10 * scr.m, 0, 1), np.clip(0.48 + 0.18 * fine + 0.34 * chalk + 0.10 * (1 - rim), 0.3, 0.97), depth_mm=11.0, tile_m=tile, ao_strength=1.0)


@texture(2048)
def practice_slate_edge(k: Kit):
    """The broken edge of a slate block: thin leaves of stone, lying along u. Tile 0.8 m."""
    leaf, thin, brk, grain = k.warp(k.fbm(4, 34, 0.9, aspect=0.03), 0.004), k.warp(k.fbm(40, 300, 0.8, aspect=0.025), 0.003), k.fbm(4, 40, 1.3), k.fbm(150, 1000, 0.5)
    lum = 0.55 * leaf + 0.45 * thin
    split = smooth(0.40, 0.30, leaf) * 0.7 + smooth(0.38, 0.28, thin) * 0.5
    height = np.clip(0.55 * leaf + 0.30 * thin + 0.25 * brk + 0.06 * grain - 0.25 * split, 0, 1)
    colour = np.empty((k.n, k.n, 3), np.float32)
    colour[:] = rgb(88, 96, 104)
    colour *= (0.45 + 0.95 * lum)[..., None]
    lay(colour, rgb(24, 27, 31), np.clip(split, 0, 0.9))
    lay(colour, rgb(214, 216, 210), np.clip(smooth(0.55, 0.8, brk) * smooth(0.45, 0.65, thin) * 0.55, 0, 1))
    return finish(k, colour, 0.0, height, 0.62 + 0.22 * grain, depth_mm=9.0, tile_m=0.8, ao_strength=1.1)


@texture(2048)
def practice_chalk(k: Kit):
    """Pressed chalk: soft scrapes, bruises, small bubbles, dust packed back on. Tile 0.8 m."""
    r, px = k.rng, k.n / 0.8
    soft, mid, grain, long = k.warp(k.fbm(3, 30, 1.4), 0.03), k.fbm(30, 260, 0.9), k.fbm(150, 1000, 0.4), k.fbm(20, 400, 0.8, aspect=9.0)
    d1, _, ident = k.cells(70)
    pit = smooth(0.22, 0.10, d1) * (ident > 0.90)
    pen = Pen(0.8, 0.8, px, r)
    for _ in range(90):
        x, y, a, l = r.uniform(0, .8), r.uniform(0, .8), r.normal(1.4, 0.5), r.uniform(0.01, 0.12)
        pen.stroke((x, y), (x + l * math.cos(a), y + l * math.sin(a)), r.uniform(0.0008, 0.003), r.uniform(0.3, 1), 0.002)
    height = np.clip(0.55 + 0.45 * (soft - 0.5) + 0.25 * (mid - 0.5) + 0.12 * (long - 0.5) + 0.05 * grain - 0.35 * pit - 0.18 * pen.m, 0, 1)
    colour = np.empty((k.n, k.n, 3), np.float32)
    colour[:] = rgb(224, 221, 210)
    colour *= (0.86 + 0.16 * soft + 0.08 * (mid - 0.5))[..., None]
    lay(colour, rgb(120, 122, 122), np.clip(smooth(0.60, 0.80, soft) * 0.30 + pit * 0.45 + pen.m * 0.38 + smooth(0.62, 0.8, mid) * 0.16, 0, 0.8))
    return finish(k, colour, 0.0, height, 0.88 + 0.10 * grain, depth_mm=2.6, tile_m=0.8, ao_strength=0.9)


@texture(4096)
def practice_drum(k: Kit):
    """The Old Roller's cast-iron skin: polished by the pitch along its middle, rust in the pits, packed clay, a crust of chalk."""
    n, tile, r = k.n, 4.4, k.rng
    px = n / tile
    U, V = (k.u * tile).astype(np.float32), ((1 - k.v) * tile).astype(np.float32)
    pits, mid, cloud, grain = k.fbm(60, 700, 0.9), k.warp(k.fbm(14, 150, 1.2), 0.012), k.warp(k.fbm(3, 28, 1.3), 0.03), k.fbm(300, 1500, 0.4)
    round_ = k.fbm(30, 900, 0.6, aspect=0.04)                      # scores left by stones, running round the drum
    skin = (V < 1.85).astype(np.float32)
    edge = np.maximum(np.exp(-V / 0.05), np.exp(-np.abs(1.8 - V) / 0.05)) * skin
    rust = np.clip(0.20 + 0.9 * (cloud - 0.35) + 0.7 * (mid - 0.5), 0, 1)
    colour = np.empty((n, n, 3), np.float32)
    iron, r1, r2 = rgb(78, 76, 74), rgb(112, 66, 40), rgb(62, 38, 28)
    for i in range(3):
        rusty = r2[i] + (r1[i] - r2[i]) * mid
        colour[..., i] = iron[i] * (0.75 + 0.5 * round_) * (1 - rust * 0.85) + rusty * rust * 0.85
    bright = np.clip(smooth(0.50, 0.72, round_ + 0.35 * (0.6 - cloud)) * 0.8 + edge * 0.9, 0, 1) * smooth(0.35, 0.5, pits + 0.1)
    bright *= 0.25 + 0.75 * skin
    lay(colour, rgb(168, 164, 158), bright * 0.65)
    clay = smooth(0.62, 0.74, cloud * 0.6 + mid * 0.5 + 0.10 * (round_ - 0.5)) * (0.35 + 0.65 * skin)
    lay(colour, rgb(104, 80, 57), clay * (0.62 + 0.3 * grain))
    chalk = np.clip(smooth(0.42, 0.95, k.fbm(3, 60, 1.0) + 0.55 * (round_ - 0.5) + 0.25 * (pits - 0.5)) * 0.95 + 0.10 * mid, 0, 0.75)
    lay(colour, rgb(218, 216, 206), chalk * (0.55 + 0.6 * grain))
    holes = smooth(0.30, 0.22, pits) * (1 - clay)
    height = np.clip(0.50 + 0.22 * (mid - 0.5) + 0.12 * (pits - 0.5) + 0.05 * (round_ - 0.5) + 0.20 * clay * (0.6 + 0.6 * mid) + 0.06 * chalk - 0.18 * holes, 0, 1)
    metal = np.clip(0.95 - 1.1 * rust - clay - chalk + 0.9 * bright, 0, 1)
    # End discs: rings from the casting pattern, rust that ran down from the hub, bright rims.
    for cx in (0.7, 2.2):
        d = np.sqrt((U - cx) ** 2 + (V - 2.6) ** 2)
        m = smooth(0.715, 0.70, d)
        a = np.arctan2(V - 2.6, U - cx)
        run = np.exp(-((np.abs(a + math.pi / 2)) / 0.35) ** 2) * smooth(0.12, 0.2, d) * (0.4 + 0.9 * round_)
        lay(colour, rgb(70, 40, 26), m * np.clip(run * 0.7 + 0.5 * np.exp(-((d - 0.17) / 0.05) ** 2), 0, 0.85))
        lay(colour, rgb(150, 146, 140), m * np.exp(-((d - 0.695) / 0.012) ** 2) * 0.7)
        height = np.clip(height + m * 0.05 * np.sin(d * 260) * (pits > 0.35), 0, 1)
    rough = np.clip(0.36 + 0.42 * rust + 0.45 * clay + 0.45 * chalk - 0.14 * bright + 0.12 * (pits - 0.5), 0.2, 0.97)
    return finish(k, colour, 0.0, height, rough, metal=metal, depth_mm=8.0, tile_m=tile, ao_strength=0.9)


def main():
    global SCANS
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scans", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--preview", default="", help="folder for one lit picture of each set")
    a = ap.parse_args()
    SCANS = a.scans or a.out
    cv2.setNumThreads(2)
    for name in [x for x in a.only.split(",") if x] or list(SETS):
        t = time.time()
        fn, size = SETS[name]
        out = fn(Kit(size, seed=sum(ord(c) * (i + 7) for i, c in enumerate(name))))
        out = {q: (v.astype(np.float32) if isinstance(v, np.ndarray) else v) for q, v in out.items()}
        write(out, name, a.out)
        if a.preview:
            cv2.imwrite(os.path.join(a.preview, f"tex_{name}.png"), preview(out, 1400))
        print(f"{name}: {size} px, tile {out['tile_m']} m, {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    main()
