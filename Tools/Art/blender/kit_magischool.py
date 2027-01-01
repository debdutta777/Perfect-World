"""The shared pieces of the twelve 2042 schools: screens, decks, rain-shell roofs, heart spire, lift discs, bridges, pods, fields,
planting and people. Buildings of one school are in kit_magischool_<school>.py; rooms in kit_magischool_rooms.py."""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_magischool_lib import (HOME, TAU, TEX, Kit, Nodes, T, bezier, haze, light, offset, place, slot, smooth, walk)  # noqa: E402

FBX = "D:/PWWork/artlab/fbx"
MESH = {}


def once(name, make, sharp=38):
    if name not in MESH:
        k = make()
        MESH[name] = k.mesh("SM_magischool_" + name, sharp) if isinstance(k, Kit) else k
    return MESH[name]


def rot(p, a):
    p = np.asarray(p, float)
    c, s = math.cos(a), math.sin(a)
    return np.c_[p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c]


# ------------------------------------------------------------------ screens: alpona and kantha
def petal(r0, r1, w, n=18, sharp=1.35):
    t = np.linspace(0, 1, n)
    side = w * np.sin(math.pi * t ** 0.8) ** sharp
    r = r0 + (r1 - r0) * t
    return np.vstack([np.c_[r, side], np.c_[r, -side][::-1][1:-1]])


def screen(kind="lotus", w=3.0, h=3.4, mat="ms_terracotta", depth=0.09, rib=0.05):
    """A cast ceramic lattice 3.0 m wide in a slim frame, front to -Y, pivot at the bottom middle."""
    k = Kit(3)
    put = lambda q, close=True, r=rib: k.bar([(x, 0, z) for x, z in q], r, depth, mat, closed=close, up=(0, 1, 0))
    c = np.array([0, h / 2])
    if kind == "lotus":
        for i in range(8):
            put(rot(petal(0.30, 1.32, 0.33), TAU * i / 8) + c)
            put(rot(petal(0.42, 0.98, 0.15), TAU * i / 8) + c, r=rib * 0.7)
            put(rot(petal(0.72, 1.50, 0.17), TAU * (i + .5) / 8) + c, r=rib * 0.8)
        for r in (0.28, 0.16):
            a = np.linspace(0, TAU, 25)[:-1]
            put(np.c_[np.cos(a), np.sin(a)] * r + c)
        for sx in (-1, 1):
            for sz in (0, 1):
                o = np.array([sx * w / 2, sz * h])
                turn = math.atan2((h / 2 - o[1]), -o[0])
                a0 = 0 if (sx < 0 and sz == 0) else math.pi / 2 if (sx > 0 and sz == 0) else math.pi if sx > 0 else -math.pi / 2
                for r in (0.50, 0.92):
                    a = np.linspace(a0, a0 + math.pi / 2, 14)
                    put(np.c_[np.cos(a), np.sin(a)] * r + o, False)
                for d in (-0.5, 0, 0.5):
                    put(rot(petal(0.12, 0.90, 0.13), turn + d) + o, r=rib * 0.75)
        for sx in (-1, 1):  # the vine at each side
            z = np.linspace(0.9, h - 0.9, 26)
            put(np.c_[sx * (w / 2 - 0.16) + 0.09 * np.sin(z * 7), z], False, rib * 0.8)
    else:  # kantha: rows of running stitches on thin rods, bending round two leaves
        for i in range(7):
            x = -w / 2 + (i + .5) * w / 7
            k.tube([(x, 0.02, 0), (x, 0.02, h)], 0.011, "ms_bronze", 6)
        rows = int(h / 0.17)
        for j in range(rows):
            z0 = (j + .5) * h / rows
            x, on = -w / 2 + 0.06 + (j % 2) * 0.15, True
            while x < w / 2 - 0.2:
                q = np.linspace(x, x + 0.22, 4)
                bend = 0.13 * np.sin(q * 2.2 + j * 0.55) * np.sin(math.pi * z0 / h)
                put(np.c_[q, z0 + bend], False, 0.052)
                x += 0.30
    f = [(-w / 2 + .03, .03), (w / 2 - .03, .03), (w / 2 - .03, h - .03), (-w / 2 + .03, h - .03)]
    k.bar([(x, 0, z) for x, z in f], 0.06, depth * 1.3, "ms_bronze" if kind != "lotus" else mat, closed=True, up=(0, 1, 0))
    return k


def fin(h=3.4, mat="ms_terracotta", d=0.62, twist=0.5):
    """A blade of extruded ceramic, twisted a little, on bronze shoes. Front -Y."""
    k = Kit()
    z = np.linspace(0, h, 9)
    P = []
    for q in z:
        a = twist * (q / h - .5)
        prof = np.array([(-.035, -d / 2), (.035, -d / 2 + .03), (.055, 0), (.03, d / 2), (-.03, d / 2), (-.055, 0)])
        P.append(np.c_[rot(prof, a), np.full(6, q)])
    k.grid(np.stack(P), mat, cu=True)
    for q in (0.02, h - 0.02):
        k.box((0, 0, q), (0.16, 0.30, 0.05), "ms_bronze", bev=0.008)
    return k


# ------------------------------------------------------------------ energy machines
def RING_TILT(i):
    return Matrix.Rotation(math.radians((-7, 5, -4, 6, -5, 4)[i]), 4, (1, i % 2, 0)) if i else Matrix()


def gauge_ring(i):
    """One of the six slow rings of the spire, lying flat round its own middle."""
    rr, g = 3.35 - .23 * i, Kit()
    a = np.linspace(0, TAU, 97)[:-1]
    c = np.c_[np.cos(a) * rr, np.sin(a) * rr, np.zeros(96)]
    g.bar(c, .16, .40, "ms_bronze", closed=True)
    for dz in (-.13, .13):
        g.bar(np.c_[c[:, :2] * (1 + .085 / rr), np.full(96, dz)], .012, .035, "ms_teal", closed=True)
    for j in range(48):
        if (j * 7 + i * 5) % 11 < 6:
            b = TAU * j / 48
            g.box((math.cos(b) * (rr + .085), math.sin(b) * (rr + .085), 0), (.02, .06 if j % 4 else .14, .12), "ms_core", b, .004)
    return g


def spire(h=27.0, r=2.0, rings=True):
    """The heart spire: glass shaft, woven core, slow gauge rings carried by three ribs, lotus foot. Radius with kerb 4 m."""
    k = Kit(5)
    k.lathe([(3.9, 0), (3.95, .12), (3.7, .42), (3.3, .5), (3.2, .62), (2.6, .72), (2.5, 1.3), (r + .12, 1.5), (r + .1, 1.75), (r, 1.8)], "ms_marble", sides=72)
    for ring, (n, tip, up) in enumerate(((12, 3.75, 1.55), (12, 3.05, 2.6))):
        for i in range(n):
            a = TAU * (i + ring * .5) / n
            P = []
            for v in np.linspace(-1, 1, 9):
                row = []
                for u in np.linspace(0, 1, 12):
                    w = .80 * (1 - .25 * ring) * math.sin(math.pi * min(.985, u * .86 + .14)) ** .8
                    rad = r + .25 + (tip - r - .25) * math.sin(u * math.pi / 2) ** 1.4 - .22 * v * v * math.sin(math.pi * u)
                    row.append((rad, v * w, .62 + up * u ** 1.6 + .16 * v * v))
                P.append(row)
            P = np.array(P)
            q = P.reshape(-1, 3)
            q[:, :2] = rot(q[:, :2], a)
            k.shell(q.reshape(P.shape), .06, "ms_white_edge" if ring else "ms_terracotta", "ms_ceramic_edge", "ms_gold")
    top = h
    z = np.linspace(1.75, top, 40)
    rad = r * (1 - .42 * smooth(4, top, z))
    k.lathe(list(zip(rad, z)), "ms_glass_dense", sides=48)
    for q in np.linspace(3.5, top - 1.5, 9):
        rr = float(np.interp(q, z, rad))
        a = np.linspace(0, TAU, 41)[:-1]
        k.tube(np.c_[np.cos(a) * rr, np.sin(a) * rr, np.full(40, q)], .045, "ms_bronze", 6, True)
    k.tube([(0, 0, 1.6), (0, 0, top - .5)], .20, "ms_core", 12)
    for s in range(4):
        t = np.linspace(0, 1, 110)
        a = TAU * (s / 4 + t * 3.0)
        rr = np.interp(1.8 + t * (top - 2.4), z, rad) * (.42 + .16 * np.sin(t * 19 + s))
        k.tube(np.c_[np.cos(a) * rr, np.sin(a) * rr, 1.8 + t * (top - 2.4)], .06, "ms_teal" if s % 2 else "ms_core", 6)
    for i in range(3):  # ribs that carry the rings
        a = TAU * i / 3 + math.pi / 2
        q = bezier([(3.0, 0, .5), (3.9, 0, top * .35), (2.6, 0, top * .8), (.25, 0, top + 3.0)], 40)
        q[:, :2] = rot(q[:, :2], a)
        k.sweep(q, np.array([(-.10, -.20), (.10, -.20), (.14, 0), (.06, .22), (-.06, .22), (-.14, 0)]), "ms_bronze", scale=np.linspace(1.25, .5, 40))
    for i, q in enumerate(np.linspace(5.2, top - 2.2, 6) if rings else ()):
        g = gauge_ring(i)
        k.add(np.vstack(g.v), g.f, "ms_bronze", Matrix.Translation((0, 0, q)) @ RING_TILT(i))
        for n in g.names:
            if n not in k.names:
                k.names.append(n)
        k.m[-len(g.f):] = [k.names.index(g.names[m]) for m in g.m]
    k.lathe([(.55, top - .6), (.75, top), (.62, top + .9), (.30, top + 1.9), (.10, top + 2.8), (.03, top + 4.6)], "ms_gold", sides=24)
    k.ball((0, 0, top + 3.0), .26, "ms_core")
    return k


def disc_lift(r=1.7):
    """A lift disc: no cable, a waist rail, a visible safety field and an open side that the field closes."""
    k = Kit()
    k.lathe([(r * .30, -.36), (r * .72, -.30), (r * .96, -.14), (r, -.06), (r, 0), (r - .06, .02), (0.001, .02)], "ms_white_edge", sides=48)
    k.lathe([(r * .45, -.37), (r * .66, -.335)], "ms_core", sides=48)
    a = np.linspace(.35, TAU - .35, 44)
    for z, w in ((1.02, .035), (.56, .016)):
        k.tube(np.c_[np.cos(a) * (r - .08), np.sin(a) * (r - .08), np.full(44, z)], w, "ms_bronze", 8)
    for b in np.linspace(.35, TAU - .35, 9):
        k.tube([(math.cos(b) * (r - .08), math.sin(b) * (r - .08), 0), (math.cos(b) * (r - .08), math.sin(b) * (r - .08), 1.02)], .018, "ms_bronze", 6)
    k.lathe([(r - .03, .03), (r - .03, 1.15)], "ms_field", sides=48)
    k.lathe([(r - .02, .03), (r - .02, .055)], "ms_teal", sides=48)
    return k


def bridge(a, b, z, w=3.4, sag=0.55, glassy=True):
    """A floating bridge between two plan points: a thin boat-shaped hull, clear sides, bamboo deck and field coils below."""
    k = Kit()
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    n = max(12, int(L))
    t = np.linspace(0, 1, n)
    c = np.c_[a + (b - a) * t[:, None], z + sag * np.sin(math.pi * t)]
    hull = np.array([(-w / 2, 0), (-w / 2 + .1, -.18), (-w * .28, -.50), (0, -.62), (w * .28, -.50), (w / 2 - .1, -.18), (w / 2, 0)])
    k.sweep(c, hull, "ms_white_edge")
    k.sweep(c + (0, 0, .03), np.array([(-w / 2 + .12, -.02), (w / 2 - .12, -.02), (w / 2 - .12, .02), (-w / 2 + .12, .02)]), "ms_bamboo")
    d = (b - a) / L
    s = np.array([d[1], -d[0]])
    for q in (-1, 1):
        e = c + np.r_[s * q * (w / 2 - .06), 0]
        k.grid(np.stack([e + (0, 0, .02), e + (0, 0, 1.12)]), "ms_glass_rail")
        k.tube(e + (0, 0, 1.14), .035, "ms_bronze", 8)
        k.tube(e + (s[0] * q * .07, s[1] * q * .07, -.05), .022, "ms_teal", 6)
    for i in range(2, n - 2, 4):
        k.lathe([(.55, -.70), (.42, -.64)], "ms_teal_soft", c[i], 20)
    return k


def pod():
    """A quiet school pod: 5.2 m, one curved glass body on a ceramic tray, no wheels in view, front +X."""
    k = Kit()
    L, W, H = 5.2, 2.15, 2.25
    u = np.linspace(-1, 1, 33)
    for part, (v0, v1, mat, grow) in {"glass": (.10, .80, "ms_glass_dense", 0), "roof": (.80, 1.0, "ms_white_edge", .01), "low": (-.42, .10, "ms_white_edge", .012)}.items():
        P = []
        for v in np.linspace(v0, v1, 12):
            row = []
            for q in np.linspace(0, TAU, 49)[:-1]:
                ring = max(0.02, math.cos(v * math.pi / 2)) ** .55
                x = math.copysign(abs(math.cos(q)) ** .72, math.cos(q)) * (L / 2) * ring * (1 + grow)
                y = math.copysign(abs(math.sin(q)) ** .62, math.sin(q)) * (W / 2) * ring * (1 + grow)
                row.append((x, y, .72 + (H - .72) * math.sin(max(v, -.42) * math.pi / 2) if v > 0 else .72 + .55 * math.sin(v * math.pi / 2)))
            P.append(row)
        k.grid(P, mat, cu=True)
    k.box((0, 0, .38), (4.0, 1.7, .12), "ms_dark", bev=.05)
    a = np.linspace(0, TAU, 49)[:-1]
    e = np.c_[np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72 * L * .455, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .62 * W * .455, np.full(48, .42)]
    k.tube(e, .03, "ms_teal", 6, True)
    for x in (-1.1, .2, 1.3):
        k.box((x, 0, .95), (.5, 1.5, .12), "ms_cloth_rust", bev=.05)
        k.box((x - .25, 0, 1.25), (.12, 1.5, .55), "ms_cloth_rust", bev=.05)
    k.box((0, 0, .85), (3.6, 1.5, .05), "ms_bamboo")
    return k


def drone():
    k = Kit()
    k.ball((0, 0, 0), .24, "ms_white_edge", 20, .62)
    k.lathe([(.245, -.03), (.255, 0), (.245, .03)], "ms_teal", sides=28)
    a = np.linspace(0, TAU, 33)[:-1]
    k.tube(np.c_[np.cos(a) * .42, np.sin(a) * .42, np.full(32, .02)], .025, "ms_bronze", 6, True)
    for b in range(3):
        c = TAU * b / 3
        k.tube([(math.cos(c) * .2, math.sin(c) * .2, .02), (math.cos(c) * .42, math.sin(c) * .42, .02)], .015, "ms_bronze", 6)
    k.lathe([(.10, -.34), (.16, -.20)], "ms_terracotta", sides=16)
    return k


def lamp():
    """A path lamp shaped like a folded leaf, 3.6 m."""
    k = Kit()
    q = bezier([(0, 0, 0), (0, 0, 2.2), (0, 0, 3.7), (-.9, 0, 3.75)], 20)
    k.tube(q, .05, "ms_bronze", 8, scale=np.linspace(1.3, .6, 20))
    P = [[(-.35 - u * 1.0, v * .24 * math.sin(math.pi * min(.97, u + .06)), 3.72 + .07 * u - .10 * abs(v)) for u in np.linspace(0, 1, 10)] for v in np.linspace(-1, 1, 7)]
    k.shell(P, .03, "ms_ceramic_edge", "ms_warm_soft", "ms_bronze")
    k.lathe([(.18, 0), (.18, .06), (.07, .12)], "ms_bronze", sides=20)
    return k


def bench(n=1):
    k = Kit()
    a = np.linspace(-.55, .55, 24)
    q = np.c_[np.sin(a) * 4.2, 4.2 - np.cos(a) * 4.2, np.full(24, .43)]
    k.bar(q, .52, .07, "ms_bamboo", bev=.03)
    for i in (3, 12, 20):
        k.box((q[i][0], q[i][1], .20), (.10, .40, .40), "ms_terracotta", a[i], .03)
    k.tube(q + (0, 0, -.06), .012, "ms_warm_soft", 6)
    return k


# ------------------------------------------------------------------ roofs and small halls
def leaf_roof(k, L, D, z, rise=2.6, lift=2.0, over=2.2, under="ms_bamboo", top="ms_ceramic", solar=True, tip=.42, skew=0.0, thick=.38):
    """A rain-shell: one thin leaf, arched across and lifted at both ends, with its stem line open to daylight."""
    U, V = np.linspace(-1, 1, 41), np.linspace(-1, 1, 21)

    def at(u, v, up=0.0):
        half = (D / 2 + over) * (1 - tip * abs(u) ** 3.4)
        return ((L / 2 + over) * u, half * v + skew * u * D * .12, z + up + rise * (1 - v * v) * (1 - .25 * abs(u) ** 2) + lift * abs(u) ** 2.6 + .5 * abs(v) ** 3)
    k.shell([[at(u, v) for u in U] for v in V], thick, top, under, "ms_ceramic_edge", taper=np.array([[1 - .65 * abs(v) ** 2 for _ in U] for v in V]))
    k.bar([at(u, 0, .06) for u in U], .9, .10, "ms_glass_line", bev=.02)
    for s in (-1, 1):
        k.bar([at(u, s * .055, .10) for u in U], .10, .16, "ms_bronze")
        if solar:
            for a, b in ((.18, .42), (.48, .70)):
                k.shell([[at(u, s * v, .09) for u in np.linspace(-.72, .72, 25)] for v in np.linspace(a, b, 6)], .05, "ms_solar", "ms_dark", "ms_bronze")
    for u in np.linspace(-.82, .82, max(5, int(L / 4))):
        k.bar([np.array(at(u, v)) - (0, 0, thick + .12) for v in np.linspace(-.93, .93, 15)], .16, .30, under)
    return at


def hall(name, L, D, H=9.0, walls="lotus", under="ms_bamboo", fins="ms_terracotta", glow="ms_warm_soft", top="ms_ceramic"):
    """A single tall room under a leaf roof: sports hall, canteen, assembly hall, workshop. Returns a mesh; centred, length on X."""
    k = Kit(len(name))
    x, y = L / 2, D / 2
    k.plate([(-x, -y), (x, -y), (x, y), (-x, y)], 0, .14, "ms_floor", "ms_lime", "ms_lime")
    k.plate([(-x - 1.6, -y - 1.8), (x + 1.6, -y - 1.8), (x + 1.6, y + 1.8), (-x - 1.6, y + 1.8)], -.02, .08, "ms_paving", "ms_lime", "ms_lime")
    leaf_roof(k, L, D, H - 2.2, top=top)
    wall = H - 1.2
    for s in (-1, 1):
        k.band([(-x + .9, s * (y - .9)), (x - .9, s * (y - .9))], .14, wall + .9, "ms_glass_line")
        k.band([(s * (x - .9), -y + .9), (s * (x - .9), y - .9)], .14, wall + 1.6, "ms_glass_line")
        n = max(3, int(L / 5))
        for i in range(n + 1):
            px = -x + .6 + i * (L - 1.2) / n
            for d in (-1, 1):
                k.tube([(px, s * (y - .25), .1), (px + d * L / n * .30, s * (y - .1), wall + .55)], .13, "ms_bronze", 8, scale=[1.0, .6])
        k.box((0, s * (y - .9), 4.2), (L - 1.8, .14, .22), "ms_bronze")
        for i in range(int(L / 1.4)):
            px = -x + .9 + (i + .5) * (L - 1.8) / int(L / 1.4)
            if abs(px) > 3.4 and walls == "fins":
                k.box((px, s * (y - .30), 5.9), (.09, .46, 3.2), fins, s * .35, .02)
            k.box((px, s * (y - .9), wall / 2), (.05, .10, wall), "ms_bronze", bev=.01)
    if walls != "fins":
        k.screens = [(px, s * (y - .35), 4.4, 0 if s < 0 else math.pi) for s in (-1, 1) for px in np.arange(-x + 2.6, x - 2.0, 3.05) if abs(px) > 1.4]
    for px in np.linspace(-x + 3, x - 3, max(2, int(L / 7))):
        k.box((px, 0, H - 2.0), (.16, D * .62, .08), glow, bev=.01)
    return k


def rect(x, y, turn, L, D, z=0.0):
    return T(x, y, z, math.radians(turn))


def put_hall(name, x, y, turn, L, D, H=9.0, walls="lotus", **how):
    def make():
        k = hall(name, L, D, H, walls, **how)
        MESH[name + ".s"] = getattr(k, "screens", [])
        return k
    me = once(name, make)
    M = T(x, y, 0, math.radians(turn))
    place(me, M)
    for px, py, pz, a in MESH[name + ".s"]:
        place(once("screen_" + walls, lambda: screen(walls)), M @ T(px, py, pz, a))


def decks(k, line, depth, floors, spans, front=1, z0=.35, fh=4.0, setback=1.7, out="ms_ceramic_edge", soffit="ms_bamboo", glass="ms_glass_line", fins="ms_terracotta",
          fin_side=True, glow="ms_warm_soft", top="ms_paving", roof=True, plants=None, inset=2.3, rail=True, core="ms_bamboo_v"):
    """A long building on a plan line: planted decks that step back on the front side, a glass skin well behind them and ceramic fins
    on the other. spans: (start, end) share of the line for each floor. Returns the top outline's (outer, inner) lines."""
    line = np.asarray(line, float)
    n = len(line)
    s = np.linspace(0, 1, n)
    last = None
    for f in range(floors + (1 if roof else 0)):
        a, b = spans[min(f, floors - 1)]
        q = np.stack([np.interp(np.linspace(a, b, n), s, line[:, i]) for i in (0, 1)], 1)
        back, fore = offset(q, -front * depth / 2, False), offset(q, front * (depth / 2 - setback * min(f, floors - 1)), False)
        z = z0 + f * fh
        # Rounded ends: the outline swings round both ends of the line.
        ends = []
        for i, sgn in ((-1, 1), (0, -1)):
            t = (q[-1] - q[-2]) if i == -1 else (q[0] - q[1])
            t /= np.linalg.norm(t)
            A, B = (fore[-1], back[-1]) if i == -1 else (back[0], fore[0])
            c, h = (A + B) / 2, (A - B) / 2
            ends.append([c + h * math.cos(g) + t * np.linalg.norm(h) * .62 * math.sin(g) for g in np.linspace(0, math.pi, 13)[1:-1]])
        ring = np.vstack([fore, ends[0], back[::-1], ends[1]])
        area = np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1])
        ring = ring if area > 0 else ring[::-1]
        k.plate(ring, z - .42, z, top if f else "ms_paving", out, soffit, [(-.12, 0), (0, .12), (.02, .5), (-.10, .8), (-.55, 1)])
        lip = offset(ring, .03)
        k.bar(np.c_[lip, np.full(len(ring), z - .30)], .03, .035, "ms_teal" if f % 2 else "ms_bronze", closed=True)
        if f == floors:
            last = (back, fore, ring)
            break
        gf, gb = offset(q, front * (depth / 2 - setback * f - inset), False), offset(q, -front * (depth / 2 - 1.3), False)
        trim = slice(2, n - 2)
        gl = np.vstack([gf[trim], gb[trim][::-1]])
        k.band(gl, z, z + fh - .42, glass if f % 2 == 0 else "ms_glass", closed=True)
        for p, ang, _ in walk(gl, 1.5, True):
            k.box((*p, z + (fh - .42) / 2), (.05, .13, fh - .44), "ms_bronze", ang, .01)
        k.bar(np.c_[gl, np.full(len(gl), z + 2.6)], .07, .09, "ms_bronze", closed=True)
        for p, ang, _ in walk(q[trim], 8.4, start=.5):  # party walls, seen warm through the glass
            w = depth - setback * f - inset - 1.6
            c = p + (offset(q, front * (-setback * f - inset + 1.3) / 2, False)[0] - q[0]) * 0
            k.box((*c, z + 1.7), (.18, w, 3.3), core, ang, .02)
        mid = offset(q, front * (1.3 - setback * f - inset) / 2, False)[trim]
        for d in (-2.6, 2.6):
            k.bar(np.c_[offset(mid, d, False), np.full(len(mid), z + fh - .50)], .16, .05, glow)
        k.band(mid[::1], z + .75, z + .80, "ms_bamboo", thick=2.6)
        for p, ang, _ in walk(fore, 6.5):  # slim posts behind the deck edge
            p2 = p + np.array([-math.sin(ang), math.cos(ang)]) * (.9 * front)
            k.tube([(*p2, z), (*p2, z + fh - .4)], .11, "ms_bronze", 10, scale=[1.0, .7])
        if rail and f:
            e = offset(ring, -.30)
            k.band(e, z, z + 1.08, "ms_glass_rail", closed=True)
            k.tube(np.c_[e, np.full(len(e), z + 1.10)], .028, "ms_bronze", 6, True)
        if fin_side:
            for p, ang, _ in walk(offset(q, -front * (depth / 2 - .42), False), 1.5):
                place(once("fin", fin) if (int(_ * 90) + f * 3) % 7 else once("fin_ochre", lambda: fin(mat="ms_ochre")), T(*p, z, ang + math.pi / 2 - .5 + .25 * math.sin(_ * 40)))
        if plants is not None and f:
            plants += [((*p, z), ang + (math.pi if front < 0 else 0)) for p, ang, _ in walk(offset(fore, -front * .95, False), 2.4)]
    return last


# ------------------------------------------------------------------ planting and people
ROWS = {}


def rows():
    if not ROWS:
        for f in ("surfaces.json", "surfaces_renew.json", "surfaces_trees.json", "surfaces_mahakaran.json"):
            d = json.load(open(os.path.join(HERE, "..", f), encoding="utf-8"))
            for r in d["surfaces"] if isinstance(d, dict) else d:
                ROWS.setdefault(r["id"], r)
    return ROWS


def dress(me):
    import view_renew_looks as looks
    for m in me.materials:
        n = m.name.split(".")[0]
        if not n.startswith("ms_") and not m.get("done"):
            looks.paint(m, rows().get(n))
            m["done"] = True
            haze(m)


TREES = {"rain_tree": ("renewtrees/SM_renewtrees_rain_tree_l0", 12.7), "neem": ("renewtrees/SM_renewtrees_neem_l0", 10.1), "radhachura": ("renewtrees/SM_renewtrees_radhachura_l0", 9.9),
         "debdaru": ("renewtrees/SM_renewtrees_debdaru_l0", 12.0), "krishnachura": ("trees/SM_trees_krishnachura_l0", 9.1), "palm": ("trees/SM_trees_coconut_palm_l0", 13.2)}
STAND = {"banyan": "rain_tree", "sal": "neem", "mango": "neem", "jarul": "krishnachura"}


def bring(path):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f"{FBX}/{path}.fbx")
    return [o for o in bpy.data.objects if o not in old]


def tree(name, height, at, seed=0):
    name = STAND.get(name, name)
    path, own = TREES[name]
    if name not in MESH:
        ob = next(o for o in bring(path) if o.type == "MESH")
        me = ob.data
        me.transform(ob.matrix_world)
        bpy.data.objects.remove(ob)
        dress(me)
        MESH[name] = me
    r = random.Random(seed * 7919 + int(at[0] * 13 + at[1] * 31))
    s = height / own
    return place(MESH[name], T(*at[:3] if len(at) > 2 else (*at, 0), r.random() * TAU, (s * r.uniform(.94, 1.06), s * r.uniform(.94, 1.06), s)))


def plant(kind):
    """Small planting built from the leaf cards of the renewed trees: shrub, flower, vine (a hanging curtain 2.4 m wide), grass."""
    def make():
        import kit_renew_lib as R
        import pwkit
        p = pwkit.Part("plant_" + kind, sum(map(ord, kind)))
        if kind.startswith("shrub"):
            R.tuft(p, 0, 0, 0, .75, 1.05, 70, size=.46)
        elif kind == "fern":
            R.tuft(p, 0, 0, 0, .40, .55, 34, size=.40, lean=1.4)
        elif kind == "flower":
            R.tuft(p, 0, 0, 0, .70, .85, 60, "renew_leaf_bougain", size=.40)
        elif kind == "vine":
            R.trailing(p, ((-1.25, 0, .15), (1.25, 0, .15)), 1.9, 26, size=.38)
        elif kind == "vine_flower":
            R.trailing(p, ((-1.25, 0, .15), (1.25, 0, .15)), 1.5, 22, "renew_leaf_bougain", size=.36)
        elif kind == "hedge":
            for i in range(6):
                R.tuft(p, -1 + i * .4, 0, 0, .34, .85, 20, size=.34)
        ob = p.join()
        me = ob.data
        bpy.data.objects.remove(ob)
        dress(me)
        return me
    return once("plant_" + kind, make)


def grass():
    k = Kit(9)
    for i in range(150):
        a, r = k.rng.random() * TAU, math.sqrt(k.rng.random()) * .55
        x, y, b, h, l = math.cos(a) * r, math.sin(a) * r, k.rng.random() * TAU, k.rng.uniform(.05, .13), k.rng.uniform(.02, .06)
        w = .004
        k.add([(x - w * math.sin(b), y + w * math.cos(b), 0), (x + w * math.sin(b), y - w * math.cos(b), 0), (x + math.cos(b) * l, y + math.sin(b) * l, h)], [[0, 1, 2]], "ms_turf")
    return k


def lotus_pads(k, inside, n, z, rng, flowers=.18):
    """Round lotus leaves with a notch, and a few open flowers. inside(x, y) says where."""
    done = 0
    tries = 0
    while done < n and tries < n * 30:
        tries += 1
        x, y, ok = inside(rng)
        if not ok:
            continue
        done += 1
        r, a0 = rng.uniform(.22, .55), rng.random() * TAU
        a = np.linspace(.12, TAU - .12, 18) + a0
        k.add(np.vstack([[(x, y, z + .02)], np.c_[x + np.cos(a) * r, y + np.sin(a) * r, np.full(18, z + .035) + .03 * np.sin(a * 3)]]), [[0, i + 1, i + 2] for i in range(17)], "ms_lily")
        if rng.random() < flowers:
            for ring, (m, rr, up) in enumerate(((8, .24, .16), (6, .15, .24))):
                for i in range(m):
                    b = TAU * (i + ring * .5) / m
                    d, s = np.array([math.cos(b), math.sin(b)]), np.array([-math.sin(b), math.cos(b)])
                    c = np.array([x, y])
                    P = [np.r_[c + d * .02, z + .08], np.r_[c + d * rr * .6 + s * .065, z + .08 + up * .6], np.r_[c + d * rr, z + .08 + up], np.r_[c + d * rr * .6 - s * .065, z + .08 + up * .6]]
                    k.add(P, [[0, 1, 2, 3]], "ms_lotus")


POSES = {  # share of a stride for each leg and arm; elbow; head turn
    "walk_a": (24, -20, -22, 24, 18), "walk_b": (-18, 25, 20, -20, 12), "stand": (2, -3, 4, -2, 6), "talk": (4, -5, 6, -58, 34), "point": (3, -3, 2, -88, 4), "walk_c": (15, -13, -12, 15, 10)}


def person(kind, pose, top, low, bag=(34, 60, 96)):
    """A clothed figure of kit_people in a still pose. Colours are 0 to 255."""
    key = f"p_{kind}_{pose}_{top}_{low}"

    def make():
        new = bring(f"people/SK_people_{kind}")
        rig, ob = next(o for o in new if o.type == "ARMATURE"), next(o for o in new if o.type == "MESH")
        bpy.context.view_layer.update()

        def turn(bone, axis, deg):
            b = rig.pose.bones[bone]
            h = b.head.copy()
            b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h) @ b.matrix
            bpy.context.view_layer.update()
        ll, lr, al, ar, el = POSES[pose]
        girl = kind in ("schoolgirl", "salwar", "saree")
        k = .55 if girl else 1.0
        for side, s, leg, arm in (("l", 1, ll, al), ("r", -1, lr, ar)):
            turn("upperarm_" + side, "Y", 36 * s)
            turn("upperarm_" + side, "X", arm)
            turn("lowerarm_" + side, "X", -(el if arm > -40 else 20))
            turn("thigh_" + side, "X", -leg * k)
            if leg < 0:
                turn("calf_" + side, "X", 26 * k)
        turn("head", "Z", {"talk": 20, "walk_a": -8, "walk_c": 14}.get(pose, 0))
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
        me.transform(ob.matrix_world)
        lowest = min(v.co.z for v in me.vertices)
        me.transform(Matrix.Translation((0, 0, -lowest)))
        for o in new:
            bpy.data.objects.remove(o)
        lin = lambda c: tuple((x / 255) ** 2.2 for x in c)
        tone = {"student": (152, 104, 74), "schoolgirl": (146, 99, 70), "salwar": (164, 114, 82), "office": (134, 90, 62), "saree": (150, 102, 72)}.get(kind, (140, 96, 70))
        parts = [tone, (170, 90, 80), top, low, (190, 140, 40), top, (24, 20, 18), (16, 15, 15), (230, 228, 220), (170, 150, 90), bag]
        for i, m in enumerate(me.materials):
            base = m.name.split(".")[0]
            n = bpy.data.materials.new(f"ms_person_{base}")
            x = Nodes(n)
            if base in ("face", "eye"):
                t = x.n("TexImage")
                t.image = bpy.data.images.load(f"{FBX}/people/" + ("T_people_eye.png" if base == "eye" else f"T_people_skin_{kind}.png"), check_existing=True)
                c = t.outputs[0]
            elif base == "hair":
                c = (.012, .009, .008)
            else:
                uv = x.n("UVMap")
                uv.uv_map = "Part"
                sp, r = x.n("SeparateXYZ"), x.n("ValToRGB")
                x.link(uv.outputs[0], sp.inputs[0])
                x.link(sp.outputs[0], r.inputs[0])
                r.color_ramp.interpolation = "CONSTANT"
                e = r.color_ramp.elements
                e[0].position, e[0].color = 0, (*lin(parts[0]), 1)
                e[1].position, e[1].color = 1 / 16, (*lin(parts[1]), 1)
                for j in range(2, 11):
                    e.new(j / 16).color = (*lin(parts[j]), 1)
                c = r.outputs[0]
            x.finish(x.bsdf(c, {"eye": .1, "face": .5, "hair": .4}.get(base, .82)).outputs[0])
            me.materials[i] = n
        return me
    return once(key, make)


def crowd(spots, top, low, seed=1, bag=(34, 60, 96)):
    """spots: (x, y, z, heading in radians, pose or None)."""
    r = random.Random(seed)
    for i, (x, y, z, a, pose) in enumerate(spots):
        kind = "schoolgirl" if (i + seed) % 2 else "student"
        pose = pose or r.choice(("walk_a", "walk_b", "walk_c"))
        s = r.uniform(.96, 1.04)
        place(person(kind, pose, top, low, bag), T(x, y, z, a + math.pi / 2, s))


# ------------------------------------------------------------------ a whole campus from the core's plan
def read_plan(path, school):
    out, on = dict(ground=[], path=[], wing=[], tree=[], gate=[], device=[], boundary=None), False
    P = lambda a: np.array([float(v) / 100 for v in a]).reshape(-1, 2)
    for line in open(path, encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if c[0] == "school":
            on = c[2] == "institution." + school
        elif on and c[0] == "boundary":
            out["boundary"] = P(c[1:])
        elif on and c[0] == "ground":
            out["ground"].append(dict(id=c[1], use=c[2], at=(int(c[3]) / 100, int(c[4]) / 100), turn=int(c[5]), line=P(c[6:])))
        elif on and c[0] == "path":
            out["path"].append(dict(id=c[1], kind=c[2], w=int(c[3]) / 100, line=P(c[4:])))
        elif on and c[0] == "wing":
            out["wing"].append(dict(id=c[1], floors=int(c[3]), arcade=c[4] == "1", at=(int(c[5]) / 100, int(c[6]) / 100), turn=int(c[7]), L=int(c[8]) / 100, D=int(c[9]) / 100, line=P(c[10:])))
        elif on and c[0] == "tree":
            out["tree"].append(dict(kind=c[1], at=(int(c[2]) / 100, int(c[3]) / 100), r=int(c[4]) / 100, great=c[5] == "1"))
        elif on and c[0] == "gate":
            out["gate"].append(dict(role=c[1], at=(int(c[2]) / 100, int(c[3]) / 100), w=int(c[4]) / 100))
        elif on and c[0] == "device":
            out["device"].append(dict(id=c[1], kind=c[2], at=(int(c[3]) / 100, int(c[4]) / 100), floor=int(c[6]), a=(int(c[8]) / 100, int(c[9]) / 100), b=(int(c[10]) / 100, int(c[11]) / 100)))
    return out


def stadium(L, W, n=24):
    r, h = W / 2, L / 2 - W / 2
    a = np.linspace(-math.pi / 2, math.pi / 2, n)
    return np.vstack([np.c_[h + r * np.cos(a), r * np.sin(a)], np.c_[-h - r * np.cos(a), -r * np.sin(a)]])


def grounds(plan, skip=(), lawn_z=0.0):
    """Lawns, paths, courts, track, pool, ponds: thin shaped layers with kerbs, at the plan's exact places."""
    k = Kit(11)
    b = plan["boundary"]
    k.flat(b, lawn_z - .02, "ms_turf")
    z = .02
    for i, p in enumerate(sorted(plan["path"], key=lambda q: q["w"])):
        q, w = p["line"], p["w"]
        keep = [q[0]]
        for v in q[1:]:
            if np.linalg.norm(v - keep[-1]) > .3:
                keep.append(v)
        q = np.array(keep)
        if len(q) < 2 or p["id"] in skip or p["kind"] == "deck":
            continue
        fine = [q[0]]
        for u, v in zip(q, q[1:]):  # corners eased by sampling and smoothing
            m = max(2, int(np.linalg.norm(v - u) / .8))
            fine += [u + (v - u) * t for t in np.linspace(0, 1, m + 1)[1:]]
        f = np.array(fine)
        for _ in range(6 if len(f) > 8 else 0):
            f[1:-1] = (f[:-2] + 2 * f[1:-1] + f[2:]) / 4
        zz = z + i * .0007
        mat = "ms_road" if p["kind"] == "road" else "ms_paving" if w > 3.5 else "ms_paving_warm"
        A, B = offset(f, w / 2, False), offset(f, -w / 2, False)
        k.grid(np.stack([np.c_[A, np.full(len(f), zz)], np.c_[B, np.full(len(f), zz)]]), mat)
        for e in (A, B):
            k.bar(np.c_[e, np.full(len(f), zz + .005)], .14, .05, "ms_ceramic_edge", bev=.012)
    for g in plan["ground"]:
        use, line, (cx, cy), turn = g["use"], g["line"], g["at"], math.radians(g["turn"])
        if g["id"] in skip:
            continue
        M = T(cx, cy, 0, turn)
        loc = lambda q: rot(q, turn) + (cx, cy)
        L = max(np.linalg.norm(line[1] - line[0]), .1)
        if use in ("forecourt", "assembly_ground", "pod_stop"):
            k.plate(line, -.02, .055, "ms_paving", "ms_ceramic_edge", "ms_lime", [(-.02, 0), (0, .3), (0, 1)])
        elif use == "running_track":
            k.plate(loc(stadium(177, 93, 40)), -.03, .05, "ms_track", "ms_lime", "ms_lime")
            for i in range(9):
                r = stadium(177 - 2.6 - i * 2.44, 93 - 2.6 - i * 2.44, 40)
                k.bar(np.c_[loc(r), np.full(80, .056)], .06, .012, "ms_line", closed=True, bev=.002)
            k.flat(loc(stadium(177 - 23, 93 - 23, 40)), .062, "ms_turf")
        elif use == "football_ground":
            k.flat(line, .068, "ms_pitch")
            x, y = 50, 32
            marks = [[(-x, -y), (x, -y), (x, y), (-x, y)], [(-x, -20), (-x + 16.5, -20), (-x + 16.5, 20), (-x, 20)], [(x, -20), (x, 20), (x - 16.5, 20), (x - 16.5, -20)], [(0, -y), (.001, y)]]
            a = np.linspace(0, TAU, 49)[:-1]
            marks.append(np.c_[np.cos(a), np.sin(a)] * 9.15)
            for m in marks:
                k.bar(np.c_[loc(np.array(m)), np.full(len(m), .072)], .12, .01, "ms_line", closed=len(m) > 2, bev=.002)
        elif use == "cricket_ground":
            k.flat(line, .03, "ms_pitch")
            k.box((cx, cy, .035), (3, 22, .02), "ms_ochre", turn, .004)
        elif use in ("courts", "hover_court"):
            k.plate(line, -.02, .06, "ms_court" if use == "courts" else "ms_paving_dark", "ms_ceramic_edge", "ms_lime")
            D = np.linalg.norm(line[2] - line[1])
            n = max(1, round(L / 19)) if use == "courts" else 1
            for i in range(n):
                u = (i + .5) * L / n - L / 2
                a, h = min(7.5, L / n / 2 - 1), min(D / 2 - 2, 14)
                k.bar(np.c_[loc(np.array([(u - a, -h), (u + a, -h), (u + a, h), (u - a, h)])), np.full(4, .064)], .08, .01, "ms_line" if use == "courts" else "ms_teal", closed=True, bev=.002)
            if use == "hover_court":
                for i in range(9):
                    px, py = ((i * 7) % 9 / 8 - .5) * L * .72, ((i * 4) % 9 / 8 - .5) * D * .62
                    c = loc(np.array([(px, py)]))[0]
                    k.lathe([(.5, .55 + i % 3 * .35), (1.35, .72 + i % 3 * .35), (1.4, .82 + i % 3 * .35), (.001, .84 + i % 3 * .35)], "ms_white_edge", (*c, 0), 28)
                    k.lathe([(.7, .50 + i % 3 * .35), (1.0, .60 + i % 3 * .35)], "ms_teal", (*c, 0), 28)
        elif use == "swimming_pool":
            k.plate(line, -.02, .12, "ms_marble", "ms_ceramic_edge", "ms_lime")
            D = np.linalg.norm(line[2] - line[1])
            a, h = L / 2 - 4, D / 2 - 4
            k.flat(loc(np.array([(-a, -h), (a, -h), (a, h), (-a, h)])), .125, "ms_pool")
            for i in range(1, 8):
                v = -h + i * 2 * h / 8
                k.bar(np.c_[loc(np.array([(-a, v), (a, v)])), (.14, .14)], .10, .04, "ms_line")
        elif use in ("pond", "lake"):
            k.plate(offset(line, .5), -.02, .16, "ms_marble", "ms_ceramic_edge", "ms_lime", hole=offset(line, -.15))
            k.flat(line, .03, "ms_water" if use == "pond" else "ms_water_still")
        elif use in ("garden", "kitchen_garden", "lawn"):
            for i in range(3 if use != "lawn" else 0):
                r = (i + 1) / 4
                q = line.mean(0) + (line - line.mean(0)) * r
                k.bar(np.c_[q, np.full(len(q), .06)], .9, .10, "ms_soil" if i % 2 else "ms_paving_warm", closed=True)
    k.put("SM_magischool_grounds")


def street(x0, x1, y=0.0, seed=5):
    """The city street in front of a gate: broad footpath, planted strip, pod lanes with thin guide lines."""
    k = Kit(seed)
    P = lambda a, b, z, m: k.flat([(x0, a), (x1, a), (x1, b), (x0, b)], z, m)
    P(y - 13, y + 2.4, .058, "ms_paving")
    k.bar([(x0, y + 2.4, .05), (x1, y + 2.4, .05)], .30, .06, "ms_bronze", bev=.01)
    P(y - 30, y - 13, .0, "ms_road")
    P(y - 44, y - 30, .03, "ms_paving")
    for yy, m, w in ((y - 13, "ms_ceramic_edge", .3), (y - 30, "ms_ceramic_edge", .3), (y - 21.5, "ms_line", .12), (y - 17.2, "ms_teal_soft", .06), (y - 25.8, "ms_teal_soft", .06)):
        k.bar([(x0, yy, .03), (x1, yy, .03)], w, .10 if w > .2 else .02, m, bev=.01)
    k.put("SM_magischool_street")


def inside(poly, x, y):
    q, on = poly, False
    for i in range(len(q)):
        (x0, y0), (x1, y1) = q[i - 1], q[i]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            on = not on
    return on


def open_lawn(plan, grow=1.0, soft=("garden", "kitchen_garden", "lawn")):
    """A test: is this point on free grass? Used for planting only."""
    from kit_magischool_lib import offset as off
    solid = [off(w["line"], grow) for w in plan["wing"]] + [off(g["line"], grow * .6) for g in plan["ground"] if g["use"] not in soft]
    lines = []
    for p in plan["path"]:
        lines += [(a, b, p["w"] / 2 + .35) for a, b in zip(p["line"], p["line"][1:]) if np.linalg.norm(b - a) > .05]
    A, B, W = (np.array([l[i] for l in lines]) for i in range(3))
    D = B - A
    LL = (D ** 2).sum(1)

    def ok(x, y):
        t = np.clip(((x - A[:, 0]) * D[:, 0] + (y - A[:, 1]) * D[:, 1]) / LL, 0, 1)
        if (np.hypot(A[:, 0] + D[:, 0] * t - x, A[:, 1] + D[:, 1] * t - y) < W).any():
            return False
        return inside(plan["boundary"], x, y) and not any(inside(s, x, y) for s in solid)
    return ok


def verges(plan, seed=6, trees=90, share=.62, kinds=("shrub", "fern", "flower", "shrub2", "fern")):
    """Planted edges beside the walks, clumps on the lawns and extra shade trees where nothing else stands."""
    r, ok = random.Random(seed), open_lawn(plan)
    for p in plan["path"]:
        if p["kind"] == "deck" or len(p["line"]) < 2:
            continue
        for s in (-1, 1):
            for q, a, _ in walk(p["line"], 1.35):
                if r.random() > share:
                    continue
                d = s * (p["w"] / 2 + .95 + r.random() * .7)
                x, y = q[0] + math.sin(a) * d, q[1] - math.cos(a) * d
                if ok(x, y):
                    place(plant(r.choice(kinds)), T(x, y, 0, r.random() * TAU, r.uniform(.65, 1.15)))
    b = plan["boundary"]
    lo, hi = b.min(0), b.max(0)
    far = open_lawn(plan, 5.0, ())
    n = 0
    for _ in range(trees * 40):
        if n >= trees:
            break
        x, y = r.uniform(*[lo[0] + 6, hi[0] - 6]), r.uniform(lo[1] + 8, hi[1] - 6)
        if far(x, y) and all(math.dist((x, y), t["at"]) > 6 for t in plan["tree"]):
            tree(r.choice(("neem", "krishnachura", "rain_tree", "neem", "neem")), r.uniform(6.5, 11), (x, y), n)
            plan["tree"].append(dict(kind="neem", at=(x, y), r=4, great=False))
            n += 1


def alpona(k, at, rings, z=.062, edge="ms_bronze", light="ms_marble"):
    """A floor drawing in stone: rings of lotus petals. rings: (radius, petals, half width, length, stone)."""
    for r, n, w, length, m in rings:
        for i in range(n):
            q = rot(petal(r, r + length, w, 14), TAU * (i + .5 * (n % 3 == 0)) / n) + at
            k.flat(q, z, m)
            c = q.mean(0)
            k.flat(c + (q - c) * .5, z + .014, light)
            k.bar(np.c_[q, np.full(len(q), z + .008)], .10, .022, edge, closed=True, bev=.002)
        a = np.arange(97)[:-1] / 96 * TAU
        k.bar(np.c_[at[0] + np.cos(a) * (r - .35), at[1] + np.sin(a) * (r - .35), np.full(96, z)], .14, .022, edge, closed=True, bev=.002)


def veil_masts(line, n, h=11.0):
    """The rain veil's emitters: thin bronze stems that lean in, with a slow light at the tip."""
    k = Kit()
    q = offset(line, 3.0)
    c = q.mean(0)
    for p, a, _ in walk(q, 1e9 if n < 1 else np.sum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1)) / n, True):
        d = (c - p) / np.linalg.norm(c - p)
        w = bezier([(*p, 0), (*p, h * .6), (*(p + d * 2.4), h)], 16)
        k.tube(w, .17, "ms_bronze", 10, scale=np.linspace(1.2, .35, 16))
        k.ball(w[-1], .20, "ms_teal", 12)
        k.lathe([(.55, 0), (.55, .3), (.3, .5)], "ms_ceramic_edge", (*p, 0), 20)
    return k


def scatter(plan, seed=4, trees=True, height=1.0, keep=None):
    kinds = {"rain_tree": 17.0, "banyan": 15, "neem": 10.5, "krishnachura": 9.0, "debdaru": 12.5, "sal": 14, "mango": 9.5, "palm": 12.5, "jarul": 8.5}
    for i, t in enumerate(plan["tree"]):
        if keep and not keep(t):
            continue
        tree(t["kind"], kinds[t["kind"]] * height * (1 if t["great"] else random.Random(i + seed).uniform(.85, 1.12)), t["at"], i)


def city(box, reach=1100, seed=2, trees=1500):
    """Kolkata round the campus: a street grid of three to seven floor houses with roof gardens and sun roofs, small parks and a few
    towers. box: the campus with its street, kept free."""
    k = Kit(seed)
    r = k.rng
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    bx, by = 74, 58
    me = []
    for i in range(-int(reach / bx), int(reach / bx) + 1):
        for j in range(-int(reach / by), int(reach / by) + 1):
            x0, y0 = cx + i * bx, cy + j * by
            d = math.hypot(x0 - cx, y0 - cy)
            if d > reach or (box[0] - bx / 2 < x0 < box[2] + bx / 2 and box[1] - by / 2 < y0 < box[3] + by / 2):
                continue
            k.flat([(x0 - bx / 2 + 6, y0 - by / 2 + 6), (x0 + bx / 2 - 6, y0 - by / 2 + 6), (x0 + bx / 2 - 6, y0 + by / 2 - 6), (x0 - bx / 2 + 6, y0 + by / 2 - 6)], -.06, "ms_turf" if r.random() < .3 else "ms_lime")
            park = r.random() < .10
            for a in range(3):
                for b in range(2):
                    x, y = x0 + (a - 1) * 20.5 + r.uniform(-1, 1), y0 + (b - .5) * 23 + r.uniform(-1, 1)
                    if park or r.random() < .16:
                        me.append((x, y))
                        continue
                    tall = r.random() * (.99 if d < 520 else 1) * (.93 if d < 330 else 1)
                    h = r.uniform(10, 25) if tall < .93 else r.uniform(30, 48) if tall < .985 else r.uniform(60, 105)
                    h = round(h / 3.5) * 3.5
                    w, l = r.uniform(12, 18.5), r.uniform(14, 20)
                    q = rot(np.array([(-w, -l), (w, -l), (w, l), (-w, l)]) / 2, r.uniform(-.05, .05)) + (x, y)
                    m = "ms_far_" + r.choice("aabcd")
                    steps = 1 if h < 30 else 3
                    for s in range(steps):
                        qq = offset(q, -s * 1.9)
                        z0, z1 = h * s / steps, h * (s + 1) / steps
                        k.band(qq, z0, z1, m, closed=True)
                        k.plate(offset(qq, .5), z1 - .3, z1 + .5, r.choice(("ms_turf", "ms_lime", "ms_terracotta", "ms_solar", "ms_lime")), "ms_ceramic_edge", "ms_lime", [(0, 0), (0, 1)])
                    if r.random() < .6:
                        k.box((x + r.uniform(-3, 3), y + r.uniform(-3, 3), h + 1.6), (4, 5, 2.6), "ms_lime", bev=.1)
                    if r.random() < .35:
                        me.append((x + 9.5, y + 11.5))
    k.put("SM_magischool_city")
    r.shuffle(me)
    for i, p in enumerate(me[:trees]):
        tree("neem" if i % 4 else "krishnachura", r.uniform(7, 13), p, i)
