"""The children's home: furniture mended and cared for, and the things that make each bed and cubby one child's own."""
import math

from mathutils import Matrix, Vector

from kit_shop import (BOOKS, TAU, Bulk, ball, book, cloth, drawer, folded, notebooks, panelled, planks, table_frame, tin, wob)
from kit_shop_b import bedding, pillow
from kit_shop_d import ledger, pen_cup
from pwkit import piece


# ------------------------------------------------------------ belongings
def football(b, x, y, z, r=0.105):
    """A stitched ball: a dark pentagon at each of the twelve corners of an icosahedron, seams running between them."""
    g, c = (1 + math.sqrt(5)) / 2, Vector((x, y, z + r))
    turn = Matrix.Rotation(0.5, 3, "X") @ Matrix.Rotation(0.4, 3, "Y")
    dirs = [turn @ Vector(q).normalized() for s in (-1, 1) for t in (-1, 1) for q in ((0, s, t * g), (s, t * g, 0), (t * g, 0, s))]
    ball(b, x, y, z, r, "shop_cloth_white", 32)
    for i, d in enumerate(dirs):
        near = sorted((q for q in dirs if q is not d), key=lambda q: -d.dot(q))[:5]
        u = (near[0] - d * d.dot(near[0])).normalized()
        v = d.cross(u)
        near.sort(key=lambda q: math.atan2(q.dot(v), q.dot(u)))
        corner = [(d + (q - d) * 0.335).normalized() for q in near]
        out = [(corner[k] + (corner[(k + 1) % 5] - corner[k]) * t / 3).normalized() for k in range(5) for t in range(3)]
        b.loft([[c + q * r * 0.985 for q in out], [c + q * r * 1.004 for q in out], [c + (d + (q - d) * 0.55).normalized() * r * 1.006 for q in out], [c + (d + (q - d) * 0.05).normalized() * r * 1.006 for q in out]], "plastic_black")
        for q in near:  # the seam from this patch to its neighbour, drawn once
            if dirs.index(q) > i:
                b.rod([c + (d + (q - d) * t).normalized() * r * 1.0 for t in (0.335, 0.42, 0.5, 0.58, 0.665)], 0.0009, "shop_ink", 5)


def sole(q, k=1.0, n=24):
    """Outline of a child's shoe, toe to -Y: broad rounded toe, waist, round heel. q is +1 for the wearer's left."""
    out = []
    for i in range(n):
        c, s = math.cos(TAU * i / n), math.sin(TAU * i / n)
        half = 0.034 - 0.006 * s - 0.0035 * math.exp(-((s - 0.15) / 0.35) ** 2)
        out.append((k * (math.copysign(abs(c) ** 0.72, c) * half - q * 0.004 * max(0, -s)), k * 0.105 * math.copysign(abs(s) ** 0.90, s)))
    return out


def satchel(b, x, y, z, w, d, h, body, trim, rz=0.0, lean=0.0):
    """A cloth school bag standing up: rounded body, a buckled flap to -Y, a front pocket, two shoulder straps behind."""
    old = b.m
    b.at(x, y, z, lean, 0, rz)
    b.m = old @ b.m
    rings = []
    for t, k, e in ((0, 0.90, 0.80), (0.03, 0.98, 0.96), (0.25, 1.0, 1.06), (0.55, 1.0, 1.0), (0.85, 0.96, 0.80), (0.95, 0.90, 0.60), (1.0, 0.78, 0.36)):
        ring = []
        for i in range(28):
            c, s = math.cos(TAU * i / 28), math.sin(TAU * i / 28)
            q = (abs(c) ** 4 + abs(s) ** 4) ** -0.25
            ring.append((c * q * w / 2 * k, s * q * d / 2 * e + 0.004 * wob(c + t * 3, s, x, 2), h * t))
        rings.append(ring)
    b.loft(rings, body)
    n, flap = 12, []
    for i in range(n + 1):  # the flap wraps from the back edge over the top and down the front
        t = i / n
        if t < 0.35:
            q = t / 0.35
            yy, zz = d * 0.30 * (1 - q) - d * 0.33 * q, h * (0.985 + 0.05 * math.sin(math.pi * q))
        else:
            q = (t - 0.35) / 0.65
            yy, zz = -d * 0.33 - d * 0.23 * min(1, q * 2.2), h * (0.985 - 0.46 * q)
        ww = w * (0.46 - 0.03 * max(0, t - 0.8) * 5)
        flap.append([(-ww, yy, zz), (ww, yy, zz), (ww, yy - 0.003 * (1 if t > 0.35 else 0), zz + (0.004 if t <= 0.35 else 0)), (-ww, yy - 0.003 * (1 if t > 0.35 else 0), zz + (0.004 if t <= 0.35 else 0))])
    b.loft(flap, trim)
    b.box((-w * 0.36, -d * 0.60, h * 0.07), (w * 0.36, -d * 0.46, h * 0.42), body, 0.010)
    for s in (-1, 1):
        b.box((s * w * 0.24 - 0.009, -d * 0.63, h * 0.34), (s * w * 0.24 + 0.009, -d * 0.555, h * 0.62), "shop_book_brown", 0.001)
        b.box((s * w * 0.24 - 0.013, -d * 0.645, h * 0.415), (s * w * 0.24 + 0.013, -d * 0.60, h * 0.475), "brass", 0.001)
        b.rod([(s * w * 0.22, d * 0.36, h * 0.92), (s * w * 0.25, d * 0.62, h * 0.80), (s * w * 0.27, d * 0.66, h * 0.45), (s * w * 0.27, d * 0.46, h * 0.08)], 0.007, trim, 8)
    b.rod([(-0.035, d * 0.10, h * 1.0), (-0.03, d * 0.10, h * 1.09), (0.03, d * 0.10, h * 1.09), (0.035, d * 0.10, h * 1.0)], 0.006, trim, 8)
    b.m = old


def rag_doll(b, x, y, z, rz, dress="shop_cloth_red", s=1.0, sit=True):
    """A hand-sewn doll: cloth face, wool hair in two plaits, a printed frock, stitched arms and legs."""
    old = b.m
    b.at(x, y, z, 0, 0, rz, s)
    b.m = old @ b.m
    skin = "shop_cloth_doll"
    prof = [(0, 0), (0.062, 0.0), (0.066, 0.006), (0.052, 0.045), (0.036, 0.085), (0.030, 0.115), (0.036, 0.135), (0.026, 0.150), (0, 0.152)]
    b.rev((0, 0, 0), prof, dress, 28, squash=0.85)
    b.rev((0, 0, 0), [(0.0655, 0.0035), (0.068, 0.005), (0.0645, 0.014), (0.062, 0.013)], "shop_cloth_white", 28, squash=0.85)
    ball(b, 0, -0.002, 0.140, 0.040, skin, 24, 0.98)
    b.rev((0, 0.007, 0.146), [(0.020, -0.004), (0.041, 0.018), (0.0445, 0.040), (0.040, 0.060), (0.026, 0.074), (0, 0.080)], "plastic_black", 24)
    for q in (-1, 1):
        b.rev((q * 0.013, -0.0405, 0.182), [(0.0032, 0), (0.0025, 0.0016), (0, 0.002)], "plastic_black", 10, axis=(0, -1, 0.05))
        for k in range(5):
            ball(b, q * (0.044 + 0.002 * k), 0.004 - 0.002 * k, 0.160 - k * 0.0135, 0.0095 - 0.0006 * k, "plastic_black", 10)
        b.box((q * 0.053 - 0.011, -0.012, 0.0965), (q * 0.053 + 0.011, 0.004, 0.1045), "shop_cloth_mustard", 0.003, (0, q * 25, 0))
        b.rod([(q * 0.030, 0, 0.125), (q * 0.056, -0.012, 0.100), (q * 0.066, -0.034, 0.070)], 0.0105, skin, 10)
        if sit:
            b.rod([(q * 0.025, -0.03, 0.014), (q * 0.030, -0.075, 0.014), (q * 0.034, -0.118, 0.013)], 0.0125, skin, 10)
            b.rod([(q * 0.034, -0.113, 0.013), (q * 0.036, -0.124, 0.020), (q * 0.036, -0.127, 0.034)], 0.0130, "shop_book_blue", 10)
    b.rod([(-0.010, -0.0385, 0.166), (0, -0.0395, 0.1635), (0.010, -0.0385, 0.166)], 0.0011, "shop_cloth_red", 5)
    b.m = old


def elephant(b, x, y, z, rz, s=1.0):
    """A stuffed elephant of orange cotton with patched ears and button eyes, sitting."""
    old = b.m
    b.at(x, y, z, 0, 0, rz, s)
    b.m = old @ b.m
    m = "shop_cloth_orange"
    b.rev((0, 0.02, 0), [(0, 0), (0.055, 0.004), (0.076, 0.030), (0.078, 0.060), (0.064, 0.098), (0.040, 0.124), (0, 0.130)], m, 26)
    ball(b, 0, -0.018, 0.105, 0.052, m, 26, 0.94)
    b.rod([(0, -0.055, 0.150), (0, -0.082, 0.140), (0, -0.098, 0.115), (0, -0.102, 0.085), (0, -0.112, 0.062), (0, -0.128, 0.056)], 0.022, m, 14, r_end=0.012)
    for q in (-1, 1):
        ear = [(q * 0.040, 0.000, 0.195), (q * 0.088, 0.014, 0.205), (q * 0.108, 0.020, 0.165), (q * 0.092, 0.014, 0.122), (q * 0.044, 0.000, 0.120)]
        c = Vector((q * 0.072, 0.008, 0.160))
        b.loft([[c + (Vector(e) - c) * k + Vector((0, o, 0)) for e in ear] for k, o in ((0.92, -0.007), (1.0, -0.002), (1.0, 0.003), (0.92, 0.007))], "shop_cloth_mustard" if q < 0 else "shop_cloth_pink")
        b.rev((q * 0.026, -0.0610, 0.166), [(0.0062, 0), (0.0062, 0.002), (0.004, 0.0035), (0, 0.0038)], "plastic_black", 14, axis=(q * 0.35, -1, 0.25))
        b.rod([(q * 0.045, -0.02, 0.028), (q * 0.062, -0.065, 0.024), (q * 0.066, -0.098, 0.024)], 0.024, m, 14)
        b.rev((q * 0.0665, -0.0965, 0.024), [(0.0235, 0), (0.022, 0.006), (0.012, 0.009), (0, 0.0095)], "shop_cloth_cream", 14, axis=(q * 0.12, -1, 0))
        b.rod([(q * 0.050, -0.005, 0.090), (q * 0.078, -0.035, 0.070), (q * 0.082, -0.060, 0.055)], 0.0185, m, 12)
    b.m = old


def toy_truck(b, x, y, z, rz, s=1.0):
    """A wooden lorry in worn nursery paint, a few blocks in its bed."""
    old = b.m
    b.at(x, y, z, 0, 0, rz, s)
    b.m = old @ b.m
    b.box((-0.13, -0.042, 0.026), (0.13, 0.042, 0.040), "shop_pine", 0.003)
    b.box((0.055, -0.040, 0.0405), (0.128, 0.040, 0.112), "shop_paint_red", 0.006)
    b.box((0.052, -0.042, 0.1115), (0.122, 0.042, 0.119), "shop_paint_yellow", 0.003)
    for q in (-1, 1):
        b.box((0.074, q * 0.0402 - 0.0008, 0.074), (0.112, q * 0.0402 + 0.0008, 0.102), "shop_ink", 0.0008)
        b.box((-0.128, q * 0.038 - 0.003, 0.0405), (0.048, q * 0.038 + 0.003, 0.078), "shop_paint_blue", 0.002)
        for xx in (-0.085, 0.085):
            b.rev((xx, q * 0.043, 0.0235), [(0, 0), (0.020, 0), (0.0235, 0.002), (0.0235, 0.012), (0.020, 0.014), (0.007, 0.0125), (0.006, 0.016), (0, 0.0165)], "shop_book_brown", 22, axis=(0, q, 0))
    b.box((0.1275, -0.032, 0.076), (0.1292, 0.032, 0.102), "shop_ink", 0.0008)
    b.box((-0.128, -0.0345, 0.0405), (-0.122, 0.0345, 0.0775), "shop_paint_blue", 0.002)
    for i, m in enumerate(("shop_plastic_yellow", "shop_plastic_green", "shop_plastic_red", "shop_pine")):
        b.box((-0.108 + i * 0.037, -0.018 + 0.006 * (i % 2), 0.0405), (-0.078 + i * 0.037, 0.012 + 0.006 * (i % 2), 0.0705), m, 0.0025, (0, 0, (8, -12, 20, -5)[i]))
    b.m = old


def cricket_bat(b, x, y, z, rz, tilt=0.0, s=1.0):
    """Lies along local +Y from the toe; the handle is wound with cord and a rubber grip."""
    old = b.m
    b.at(x, y, z, tilt, 0, rz, s)
    b.m = old @ b.m
    rings = []
    for yy, w, t in ((0, 0.044, 0.012), (0.008, 0.050, 0.020), (0.15, 0.052, 0.036), (0.35, 0.052, 0.030), (0.47, 0.050, 0.022), (0.51, 0.032, 0.022), (0.535, 0.017, 0.022)):
        rings.append([(-w, yy, 0.003), (-w * 0.7, yy, 0.0), (w * 0.7, yy, 0.0), (w, yy, 0.003), (w, yy, t * 0.45), (w * 0.25, yy, t), (-w * 0.25, yy, t), (-w, yy, t * 0.45)])
    b.loft(rings, "shop_boxwood")
    b.rev((0, 0.50, 0.0155), [(0, 0), (0.0145, 0.0), (0.0145, 0.04), (0.0165, 0.042), (0.0165, 0.27), (0.019, 0.276), (0.018, 0.288), (0, 0.290)], "shop_book_red", 18, axis=(0, 1, 0))
    for k in range(20):
        b.ring((0, 0.548 + k * 0.0115, 0.0155), 0.0164, 0.0016, "shop_book_red", axis=(0, 1, 0), n=5, m=16)
    b.box((-0.040, 0.30, -0.0004), (0.040, 0.40, 0.0006), "shop_book_blue", 0.0002)
    b.m = old


def sandals(b, x, y, z, rz, m, s=1.0):
    old = b.m
    for q in (-1, 1):
        b.at(x, y, z, 0, 0, rz + q * 4, s)
        b.m = old @ b.m @ Matrix.Translation((q * 0.050, q * 0.006, 0))
        b.loft([[(u * k, v * k, h) for u, v in sole(q)] for k, h in ((0.96, 0), (1.0, 0.004), (1.0, 0.015), (0.95, 0.018))], m)
        for yy, h, w in ((-0.045, 0.045, 0.012), (0.030, 0.050, 0.010)):
            arc = [(0.040 * math.cos(math.pi * k / 10), yy + 0.01 * math.sin(math.pi * k / 10), 0.010 + h * math.sin(math.pi * k / 10)) for k in range(11)]
            b.loft([[(u, v - w, t), (u, v + w, t), (u * 1.05, v + w, t + 0.003), (u * 1.05, v - w, t + 0.003)] for u, v, t in arc], "shop_book_brown" if m == "rubber" else m)
    b.m = old


def kite(b, x, y, z, rx, rz, s=1.0):
    """A square paper kite on its two split-bamboo bows, leaning point down."""
    old = b.m
    b.at(x, y, z, rx, 0, rz, s)
    b.m = old @ b.m
    k = 0.17
    c = Vector((0, 0, k))
    pts = [Vector((0, 0, 0)), Vector((k, 0, k)), Vector((0, 0, 2 * k)), Vector((-k, 0, k))]
    for i, m in enumerate(("shop_paper_pink", "shop_plastic_yellow", "shop_paper_pink", "shop_plastic_yellow")):
        t = [c, pts[i], pts[(i + 1) % 4]]
        b.loft([[q + Vector((0, -0.0004, 0)) for q in t], [q + Vector((0, 0.0004, 0)) for q in t]], m)
    b.rod([(0, 0.002, 0), (0, 0.002, 2 * k)], 0.0018, "shop_pine", 6)
    b.rod([(-k, 0.002, k), (-k * 0.5, 0.004, k * 1.26), (0, 0.004, k * 1.36), (k * 0.5, 0.004, k * 1.26), (k, 0.002, k)], 0.0016, "shop_pine", 6)
    b.m = old


# ------------------------------------------------------------ the home's furniture
@piece("kit.shop.staff_desk", replaces="care home entry desk")
def _(p):
    """130 x 60 x 76. Twin-pedestal desk; drawers and knee-hole to the front where the staff sit, a panelled back."""
    b, rng = Bulk(p), p.rng
    planks(b, -0.65, 0.65, -0.30, 0.30, 0.728, 0.760, 4, "teak", bev=0.006)
    b.box((-0.40, -0.205, 0.7595), (0.12, 0.165, 0.7625), "shop_book_green", 0.0012)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.24, s * 0.62))
        b.box((x0, -0.245, 0.055), (x1, 0.250, 0.7275), "wood_dark", 0.004, grain="z")
        b.box((x0 + 0.012, -0.225, 0.0), (x1 - 0.012, 0.235, 0.0545), "wood_dark", 0.003, grain="x")
        zs = ((0.585, 0.720), (0.425, 0.580), (0.070, 0.420)) if s > 0 else ((0.585, 0.720), (0.335, 0.580), (0.070, 0.330))
        for z0, z1 in zs:
            drawer(b, x0 + 0.010, x1 - 0.010, z0, z1, -0.245, "teak")
    b.box((-0.2395, -0.235, 0.640), (0.2395, 0.10, 0.7275), "wood_dark", 0.003, grain="x")
    drawer(b, -0.235, 0.235, 0.645, 0.722, -0.236, "teak", panel=False)
    b.at(0, 0, 0.055)
    panelled(b, -0.645, 0.645, 0.0, 0.672, 0.282, "teak", 3, face=1, rail=0.06, thick=0.030)
    b.at()
    for s in (-1, 1):
        b.rev((s * 0.19, -0.253, 0.700), [(0.006, 0), (0.0045, 0.002), (0, 0.0024)], "brass", 12, axis=(0, -1, 0))
    ledger(b, -0.17, -0.03, 0.7626)
    pen_cup(b, 0.42, 0.12, 0.760, "steel_green", 7, rng)
    b.rev((0.27, 0.10, 0.760), [(0, 0), (0.038, 0), (0.040, 0.004), (0.037, 0.010), (0.034, 0.012), (0.030, 0.027), (0.018, 0.039), (0.005, 0.043), (0.005, 0.049), (0.007, 0.052), (0.004, 0.056), (0, 0.057)], "brass", 28)
    notebooks(b, 0.42, -0.14, 0.7602, 0.21, 0.297, 3, ("shop_paper_blue", "shop_paper", "shop_paper_yellow"), t=0.004)
    b.done()


@piece("kit.shop.dining_table_long", replaces="care home dining table")
def _(p):
    """220 x 80 x 76. Seats eight: scrubbed boards with cleated ends, one board let in with bow-tie keys where it split."""
    b = Bulk(p)
    planks(b, -1.045, 1.045, -0.40, 0.40, 0.724, 0.760, 5, "teak", gap=0.0014, bev=0.004)
    for s in (-1, 1):
        a, c = sorted((s * 1.0465, s * 1.10))
        b.box((a, -0.4005, 0.7235), (c, 0.4005, 0.7604), "teak", 0.006, grain="y")
        for y in (-0.30, -0.10, 0.10, 0.30):
            b.rev((s * 1.073, y, 0.7592), [(0, 0), (0.006, 0), (0.006, 0.0014), (0, 0.0017)], "wood_dark", 12)
    for x in (0.34, 0.52, 0.70):  # the mend: dovetail keys across a closed crack
        out = [(x - 0.016, -0.030), (x + 0.016, -0.030), (x + 0.007, 0.0), (x + 0.016, 0.030), (x - 0.016, 0.030), (x - 0.007, 0.0)]
        p.extrude([(u, v - 0.115) for u, v in out], 0.0030, "wood_dark", plane="xy", at=0.7578, bevel=0.0004)
    b.box((0.26, -0.1156, 0.7592), (0.80, -0.1146, 0.7603), "wood_dark", 0.0002)
    table_frame(b, 2.10, 0.74, 0.724, 0.066, "wood_dark", inset=0.03, apron=0.105, stretch=0.15)
    for s in (-1, 1):
        b.box((s * 0.35 - 0.015, -0.30, 0.660), (s * 0.35 + 0.015, 0.30, 0.7235), "wood_dark", 0.003, grain="y")
    b.done()


@piece("kit.shop.bench_long", replaces="care home benches")
def _(p):
    """120 x 28 x 47. One wide board with rounded corners on two solid shaped ends, wedged stretcher between."""
    b = Bulk(p)
    out = []
    for cx, cy, a0 in ((0.57, 0.11, 0), (-0.57, 0.11, 1), (-0.57, -0.11, 2), (0.57, -0.11, 3)):
        out += [(cx + 0.03 * math.cos((a0 + k / 5) * math.pi / 2), cy + 0.03 * math.sin((a0 + k / 5) * math.pi / 2)) for k in range(6)]
    p.extrude(out, 0.034, "teak", plane="xy", at=0.436, bevel=0.006)
    for s in (-1, 1):
        side = [(-0.125, 0), (-0.070, 0), (-0.055, 0.045), (-0.020, 0.075), (0.020, 0.075), (0.055, 0.045), (0.070, 0), (0.125, 0), (0.118, 0.10), (0.092, 0.22), (0.098, 0.34), (0.118, 0.437), (-0.118, 0.437), (-0.098, 0.34), (-0.092, 0.22), (-0.118, 0.10)]
        p.extrude(side, 0.028, "wood_dark", plane="yz", at=s * 0.45 - 0.014, bevel=0.004)
        b.box((s * 0.482 - 0.007, -0.011, 0.215), (s * 0.482 + 0.007, 0.011, 0.300), "teak", 0.002, (0, s * 5, 0))
        b.box((-0.44, s * 0.112 - 0.008, 0.385), (0.44, s * 0.112 + 0.008, 0.4355), "wood_dark", 0.003, grain="x")
        for y in (-0.06, 0.06):
            b.rev((s * 0.45, y, 0.4692), [(0, 0), (0.0065, 0), (0.0065, 0.0009), (0, 0.0012)], "wood_dark", 12)
    b.box((-0.515, -0.013, 0.228), (0.515, 0.013, 0.286), "wood_dark", 0.004, grain="x")
    b.done()


@piece("kit.shop.cubby_rack", replaces="care home cubby rack and its goods")
def _(p):
    """130 x 36 x 160. Four children across, three high: a painted open rack, a coloured card over each place, and in every
    place something somebody chose. The second column's middle place holds the mustard bag and exercise books."""
    b, rng = Bulk(p), p.rng
    lv = ((0.080, 0.375), (0.400, 0.920), (0.945, 1.505))
    xs = [-0.65 + 0.020 + i * 0.315 for i in range(5)]
    for i, x in enumerate(xs):
        b.box((x - 0.010 - (0.010 if i in (0,) else 0), -0.170, 0.0), (x + 0.010 + (0.010 if i == 4 else 0), 0.168, 1.540), "teak", 0.003, grain="z")
    b.box((-0.650, -0.180, 1.541), (0.650, 0.180, 1.580), "teak", 0.007, grain="x")
    b.box((-0.650, 0.166, 1.5795), (0.650, 0.180, 1.600), "teak", 0.004, grain="x")
    b.box((-0.628, -0.150, 0.0), (0.628, -0.134, 0.055), "wood_dark", 0.003, grain="x")
    b.box((-0.630, 0.1685, 0.03), (0.630, 0.1775, 1.5405), "shop_paint_blue", 0.002, grain="z")
    cards = ("shop_paper_yellow", "shop_paper_pink", "shop_paper_blue", "shop_paper")
    for i in range(4):
        a, c = xs[i] + 0.0105, xs[i + 1] - 0.0105
        for j, (z0, z1) in enumerate(lv):
            b.box((a, -0.166, z0 - 0.022), (c, 0.168, z0), "teak", 0.002, grain="x")
            if j:
                b.box((a, -0.1715, z0 - 0.026), (c, -0.1665, z0 + 0.012), "teak", 0.002, grain="x")
        m = (a + c) / 2
        b.box((a, -0.1690, 1.480), (c, -0.1590, 1.5405), "teak", 0.002, grain="x")
        b.box((m - 0.050, -0.1702, 1.492), (m + 0.050, -0.1685, 1.528), cards[i], 0.0006)
        for q in (-1, 1):
            b.rev((m + q * 0.043, -0.1700, 1.510), [(0.003, 0), (0.0026, 0.0014), (0, 0.0018)], "brass", 10, axis=(0, -1, 0))
    mid = [(xs[i] + xs[i + 1]) / 2 for i in range(4)]
    z0, z1, z2 = lv[0][0], lv[1][0], lv[2][0]
    sandals(b, mid[0], -0.02, z0, 178, "shop_book_blue")
    sandals(b, mid[1], -0.03, z0, 183, "rubber")
    sandals(b, mid[2], -0.02, z0, 176, "shop_book_pink", 0.92)
    for q in (-1, 1):  # canvas games shoes in the last place
        x = mid[3] + q * 0.055
        rings = [[(x + u * w, -0.02 + v * l + o, z0 + h + lift * max(0.0, v / 0.105)) for u, v in sole(q)]
                 for w, l, h, o, lift in ((0.95, 0.97, 0, 0, 0), (1, 1, 0.004, 0, 0), (1, 1, 0.018, 0, 0), (0.95, 0.97, 0.021, 0, 0.004), (0.93, 0.93, 0.036, 0.003, 0.018), (0.80, 0.76, 0.046, 0.020, 0.022), (0.66, 0.56, 0.053, 0.040, 0.020), (0.60, 0.50, 0.052, 0.040, 0.020), (0.56, 0.46, 0.026, 0.040, 0.0))]
        b.loft(rings, "shop_cloth_white")
        b.loft([[(x + u * w, -0.02 + v * w, z0 + h) for u, v in sole(q)] for w, h in ((1.0, 0.006), (1.018, 0.007), (1.018, 0.015), (1.0, 0.016))], "rubber")
        for k in range(4):
            b.rod([(x - 0.018, -0.052 + k * 0.011, z0 + 0.042 + k * 0.0035), (x, -0.052 + k * 0.011, z0 + 0.0475 + k * 0.0035), (x + 0.018, -0.052 + k * 0.011, z0 + 0.042 + k * 0.0035)], 0.0017, "shop_cloth_cream", 5)
    # Child 1: clothes in a neat pile and a doll sitting on the shelf above.
    top = folded(b, mid[0], 0.0, z1, 0.25, 0.25, 6, ("shop_cloth_red", "shop_cloth_sky", "shop_cloth_mustard", "shop_cloth_white", "cloth_green", "shop_cloth_pink"), t=0.034, layers=2, fine=False)
    tin(b, mid[0] - 0.05, -0.02, top + 0.001, 0.052, 0.085, "shop_tin_red", None, n=24)
    rag_doll(b, mid[0], 0.0, z2, 8, "cloth_green", 1.25)
    # Child 2, the resident: the mustard bag, exercise books, a pencil tin; a shirt above.
    satchel(b, mid[1] - 0.005, 0.035, z1, 0.235, 0.125, 0.300, "shop_cloth_mustard", "shop_book_brown", rz=3)
    top = notebooks(b, mid[1], -0.02, z2, 0.165, 0.215, 7, ("shop_book_blue", "shop_book_yellow", "shop_book_red"))
    pen_cup(b, mid[1] + 0.06, -0.06, top, "shop_tin_blue", 6, rng, 0.030, 0.085)
    b.rod([(mid[1], 0.150, 1.440), (mid[1], 0.128, 1.436), (mid[1], 0.118, 1.452)], 0.004, "brass", 8)
    # Child 3: a kite and its reel, readers; a football above.
    kite(b, mid[2] - 0.01, 0.120, z1 + 0.012, -7, 4, 0.80)
    b.rev((mid[2] + 0.02, -0.085, z1 + 0.036), [(0, 0), (0.007, 0.0), (0.007, 0.035), (0.034, 0.036), (0.034, 0.041), (0.018, 0.043), (0.022, 0.065), (0.018, 0.087), (0.034, 0.089), (0.034, 0.094), (0.007, 0.095), (0.007, 0.13), (0, 0.13)], "shop_pine", 20, axis=(1, 0.15, 0))
    b.rev((mid[2] + 0.02 + 0.044, -0.0785, z1 + 0.036), [(0.0185, 0), (0.027, 0.006), (0.028, 0.020), (0.026, 0.036), (0.0185, 0.042)], "shop_cloth_red", 20, axis=(1, 0.15, 0))
    # Child 4: the lorry, a paint box and brushes; books above.
    toy_truck(b, mid[3], -0.045, z1, 14)
    b.box((mid[3] - 0.10, 0.06, z1), (mid[3] + 0.08, 0.15, z1 + 0.022), "steel_black", 0.003)
    b.rev((mid[3] + 0.10, 0.10, z1 + 0.0), [(0, 0), (0.030, 0), (0.030, 0.10), (0.028, 0.10), (0.028, 0.004), (0, 0.004)], "shop_glass_pale", 20)
    for k in range(4):
        a = k * 1.6
        b.strut((mid[3] + 0.10 + 0.008 * math.cos(a), 0.10 + 0.008 * math.sin(a), z1 + 0.006), (mid[3] + 0.10 + 0.030 * math.cos(a), 0.10 + 0.030 * math.sin(a), z1 + 0.185), 0.004, 0.004, BOOKS[k], 0.001)
    x = xs[3] + 0.016
    for t, h, m in ((0.022, 0.24, "shop_book_red"), (0.018, 0.21, "shop_book_yellow"), (0.026, 0.26, "shop_book_blue"), (0.016, 0.205, "shop_book_green"), (0.030, 0.25, "shop_book_brown"), (0.018, 0.22, "shop_book_pink")):
        x = book(b, x, -0.10, z2, t, h, 0.17, m)
    book(b, x + 0.050, -0.10, z2, 0.020, 0.215, 0.165, "shop_book_yellow", lean=-14)
    b.rev((xs[4] - 0.060, -0.06, z2), [(0, 0), (0.022, 0), (0.030, 0.012), (0.036, 0.040), (0.0375, 0.052), (0.0350, 0.052), (0.032, 0.044), (0, 0.040)], "shop_enamel_blue", 24)
    for k in range(17):  # a bowl of marbles
        a, q = k * 2.4, 0.030 * math.sqrt((k % 12 + 0.4) / 12)
        ball(b, xs[4] - 0.060 + q * math.cos(a), -0.06 + q * math.sin(a), z2 + 0.040 + 0.012 * (k // 12), 0.0078, ("shop_plastic_blue", "shop_plastic_green", "shop_plastic_red", "shop_glass_pale")[k % 4], 12)
    football(b, mid[2], -0.02, z2, 0.105)
    b.done()

    def shirt(u, v):  # the resident's school shirt on its hook
        w = 0.100 + 0.020 * (1 - v) + (0.028 if 0.70 < v < 0.94 else 0.0)
        a = (u - 0.5) * 2
        z = 1.435 - 0.265 * (1 - v) - 0.040 * abs(a) ** 1.6 * v
        return (mid[1] + a * w, 0.118 - 0.024 * (1 - a * a) ** 0.5 * (0.4 + 0.6 * v) + 0.007 * math.sin(a * 9 + 1) * (1 - v), z)
    cloth(p, shirt, 26, 22, (0.24, 0.28), ("shop_cloth_sky",), None, 0.004)


def tin_trunk(p, main, trim, stickers):
    """50 x 40 x 50. A child's painted sheet-steel trunk: pressed ribs, brass corners, hasp and padlock, handles at the ends."""
    b, rng = Bulk(p), p.rng
    w, d, zl = 0.243, 0.190, 0.375
    b.box((-w, -d, 0.012), (w, d, zl), main, 0.007, grain="x")
    b.box((-w - 0.005, -d - 0.005, zl + 0.001), (w + 0.005, d + 0.005, 0.484), main, 0.010, grain="x")
    b.box((-w - 0.0065, -d - 0.0065, zl + 0.004), (w + 0.0065, d + 0.0065, zl + 0.016), trim, 0.002, grain="x")
    b.box((-w - 0.0025, -d - 0.0025, 0.0125), (w + 0.0025, d + 0.0025, 0.030), trim, 0.002, grain="x")
    for z in (0.120, 0.265):
        b.box((-w - 0.003, -d - 0.003, z), (w + 0.003, d + 0.003, z + 0.010), main, 0.004, grain="x")
    for y in (-0.12, 0.0, 0.12):  # ribs across the lid, stiffening it
        b.box((-w + 0.02, y - 0.012, 0.481), (w - 0.02, y + 0.012, 0.490), main, 0.004, grain="x")
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * (w - 0.020) - 0.012, sy * (d - 0.020) - 0.012, 0), (sx * (w - 0.020) + 0.012, sy * (d - 0.020) + 0.012, 0.013), "steel_black", 0.003)
            for zz, k in ((0.0, 0.0), (zl + 0.062, 0.0055)):
                for lo, hi in (((w + k - 0.034, d + k + 0.0005, zz + 0.012), (w + k + 0.0025, d + k + 0.0030, zz + 0.048)), ((w + k + 0.0004, d + k - 0.034, zz + 0.012), (w + k + 0.0030, d + k + 0.0025, zz + 0.048))):
                    b.box((sx * lo[0], sy * lo[1], lo[2]), (sx * hi[0], sy * hi[1], hi[2]), "brass", 0.001)
        b.box((sx * (w + 0.0012) - 0.0022, -0.060, 0.215), (sx * (w + 0.0012) + 0.0022, 0.060, 0.250), "steel_bare", 0.001)
        b.rod([(sx * (w + 0.002), -0.045, 0.236), (sx * (w + 0.007), -0.048, 0.225), (sx * (w + 0.0072), -0.040, 0.195), (sx * (w + 0.0072), 0.040, 0.195), (sx * (w + 0.007), 0.048, 0.225), (sx * (w + 0.002), 0.045, 0.236)], 0.0042, "steel_bare", 8)
    b.box((-0.020, -d - 0.0095, 0.325), (0.020, -d - 0.0062, 0.440), "steel_bare", 0.0012)
    b.box((-0.030, -d - 0.0060, 0.298), (0.030, -d - 0.0030, 0.360), "steel_bare", 0.0012)
    b.rod([(-0.011, -d - 0.006, 0.340), (-0.011, -d - 0.018, 0.342), (0.011, -d - 0.018, 0.342), (0.011, -d - 0.006, 0.340)], 0.0030, "steel_bare", 8)
    b.rod([(-0.010, -d - 0.0150, 0.318), (-0.010, -d - 0.0150, 0.338), (0.0, -d - 0.0150, 0.347), (0.010, -d - 0.0150, 0.338), (0.010, -d - 0.0150, 0.318)], 0.0028, "steel_bare", 8)
    b.box((-0.0175, -d - 0.0205, 0.286), (0.0175, -d - 0.0095, 0.320), "brass", 0.003)
    stickers(b, d)
    b.done()


@piece("kit.shop.trunk_child_a", replaces="care home trunk, ShutterGreen (the resident's)")
def _(p):
    def paint(b, d):
        """A row of small flowers its owner painted along the front."""
        for i, x in enumerate((-0.19, -0.115, 0.095, 0.17)):
            z = 0.195 + 0.012 * (i % 2)
            for k in range(5):
                a = k * TAU / 5 + i
                b.rev((x + 0.0125 * math.cos(a), -d - 0.0004, z + 0.0125 * math.sin(a)), [(0.0090, 0), (0.0085, 0.0007), (0, 0.0009)], ("shop_paint_yellow", "shop_cloth_white")[i % 2], 12, axis=(0, -1, 0))
            b.rev((x, -d - 0.0008, z), [(0.0058, 0), (0.0052, 0.0008), (0, 0.001)], "shop_paint_red", 12, axis=(0, -1, 0))
        b.box((-0.20, -d - 0.0014, 0.312), (-0.09, -d - 0.0002, 0.350), "sign_face", 0.0006, (0, 1.5, 0))
    tin_trunk(p, "steel_green", "steel_yellow", paint)


@piece("kit.shop.trunk_child_b", replaces="care home trunk, ShutterSteel and ShutterBlue")
def _(p):
    def stick(b, d):
        """Paper stars, a boat and a round sun pasted on the front and lid."""
        def star(x, z, r, m, rot):
            pts = [(x + (r if k % 2 == 0 else r * 0.42) * math.sin(rot + k * math.pi / 5), z + (r if k % 2 == 0 else r * 0.42) * math.cos(rot + k * math.pi / 5)) for k in range(10)]
            p.extrude(pts, 0.0008, m, plane="xz", at=-d - 0.0010, bevel=0)
        star(-0.17, 0.200, 0.028, "shop_paper_yellow", 0.2); star(-0.10, 0.165, 0.018, "shop_paper", 0.7); star(0.185, 0.325, 0.020, "shop_paper_yellow", 0.4)
        p.extrude([(0.09, 0.178), (0.115, 0.158), (0.165, 0.158), (0.190, 0.178)], 0.0008, "shop_paper_pink", plane="xz", at=-d - 0.0010, bevel=0)
        p.extrude([(0.137, 0.182), (0.137, 0.232), (0.172, 0.182)], 0.0008, "shop_paper", plane="xz", at=-d - 0.0010, bevel=0)
        b.box((-0.20, -d - 0.0014, 0.312), (-0.09, -d - 0.0002, 0.350), "sign_face", 0.0006, (0, -1.5, 0))
    tin_trunk(p, "shop_tin_blue", "steel_cream", stick)


def child_bed(p, mats, pick, case, seed):
    """90 x 190, mattress top 48, head at +Y: the same teak bed for everyone, with a low railed head; bedding is the child's."""
    b = Bulk(p)
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = 0.400 if sy < 0 else 0.655
            b.box((sx * 0.420 - 0.026, sy * 0.920 - 0.026, 0), (sx * 0.420 + 0.026, sy * 0.920 + 0.026, top), "teak", 0.006, grain="z", foot=(0, 0, 0.8))
            if sy > 0:
                b.rev((sx * 0.420, 0.920, 0.653), [(0.020, 0), (0.014, 0.006), (0.024, 0.018), (0.024, 0.028), (0.014, 0.040), (0, 0.043)], "teak", 20)
        b.box((sx * 0.432 - 0.012, -0.893, 0.275), (sx * 0.432 + 0.012, 0.893, 0.385), "teak", 0.005, grain="y")
    for y in (-0.932, 0.932):
        b.box((-0.393, y - 0.012, 0.275), (0.393, y + 0.012, 0.385), "teak", 0.005, grain="x")
    b.box((-0.394, 0.908, 0.585), (0.394, 0.932, 0.640), "teak", 0.006, grain="x")
    for x in (-0.28, -0.14, 0, 0.14, 0.28):
        b.box((x - 0.016, 0.914, 0.384), (x + 0.016, 0.926, 0.586), "teak", 0.003, grain="z")
    for i in range(9):
        y = -0.84 + i * 0.21
        b.box((-0.419, y - 0.045, 0.358), (0.419, y + 0.045, 0.376), "wood_dark", 0.002, grain="x")
    b.done()
    bedding(p, 0.450, 0.905, 0.377, 0.480, mats, pick, seed=seed, hang=0.115, nu=72, nv=120)
    pillow(p, 0.0 + 0.012 * math.sin(seed), 0.715, 0.476, 0.62, 0.33, 0.105, case, rz=3 * math.cos(seed * 2), seed=seed)


@piece("kit.shop.bed_child_a", replaces="care home bed 1")
def _(p):
    """A red and cream checked spread, a mustard blanket, a home-made elephant propped on the pillow, a picture book open."""
    child_bed(p, ("shop_cloth_cream", "shop_cloth_red", "shop_cloth_check_red"), lambda i, j: (1 if (i % 10 < 4 and j % 10 < 4) else 2 if (i % 10 < 4 or j % 10 < 4) else 0), "shop_cloth_white", 1.0)
    b = Bulk(p)
    elephant(b, -0.12, 0.735, 0.560, 14, 0.95)
    folded(b, 0.0, -0.700, 0.478, 0.74, 0.32, 1, ("shop_cloth_mustard",), t=0.055, layers=2)
    b.at(0.16, 0.18, 0.4745, 0, 0, -22)
    for s in (-1, 1):
        b.box((s * 0.001, -0.10, 0), (s * 0.150, 0.10, 0.0025), "shop_book_blue", 0.0008, (0, s * -4, 0), (0, 0, 0))
        b.box((s * 0.001, -0.097, 0.0028), (s * 0.146, 0.097, 0.0085), "shop_paper", 0.0015, (0, s * -4, 0), (0, 0, 0))
        b.box((s * 0.025, -0.05, 0.0084), (s * 0.125, 0.06, 0.0090), ("shop_paper_yellow", "shop_paper_blue")[s > 0], 0.0002, (0, s * -4, 0), (0, 0, 0))
    b.done()


@piece("kit.shop.bed_child_b", replaces="care home bed 2 (the resident's) or 4")
def _(p):
    """A patchwork quilt stitched from old cotton, a school shirt folded ready, a book of stories, spectacles, a torch."""
    pal = ("cloth_blue", "shop_cloth_mustard", "shop_cloth_pink", "cloth_green", "shop_cloth_cream", "shop_cloth_maroon", "shop_cloth_teal", "shop_cloth_sky", "shop_cloth_orange", "shop_cloth_white")

    def patch(i, j):
        a, c = i // 8, j // 8
        n = (a * 7 + c * 11 + (a * c) % 5) % 9
        if i % 8 in (3, 4) and j % 8 in (3, 4) and (a + c) % 2 == 0:
            return (n + 4) % 9
        return n
    child_bed(p, pal, patch, "shop_cloth_sky", 2.3)
    b = Bulk(p)
    top = folded(b, 0.17, -0.62, 0.476, 0.27, 0.30, 1, ("shop_cloth_white",), t=0.036, layers=2)
    top = folded(b, 0.17, -0.62, top, 0.265, 0.29, 1, ("shop_cloth_indigo",), t=0.030, layers=2)
    b.box((0.15, -0.773, top - 0.001), (0.19, -0.50, top + 0.004), "shop_cloth_red", 0.0015, (0, 0, 3))
    b.at(0.09, 0.28, 0.4735, 0, 0, 24)
    b.box((-0.070, -0.10, 0), (0.070, 0.10, 0.003), "shop_book_green", 0.001)
    b.box((-0.066, -0.097, 0.003), (0.067, 0.097, 0.024), "shop_paper", 0.0015)
    b.box((-0.070, -0.10, 0.024), (0.070, 0.10, 0.027), "shop_book_green", 0.001)
    b.box((-0.0712, -0.10, 0.0), (-0.0665, 0.10, 0.027), "shop_book_green", 0.0015)
    b.box((-0.045, 0.02, 0.0268), (0.045, 0.07, 0.0276), "shop_paper_yellow", 0.0003)
    b.at(-0.17, 0.25, 0.4740, 0, 0, -30)
    b.rev((0, -0.08, 0.017), [(0, 0), (0.014, 0.001), (0.0145, 0.105), (0.020, 0.122), (0.0205, 0.146), (0.018, 0.147), (0, 0.144)], "steel_bare", 24, axis=(0, 1, 0))
    b.box((-0.004, -0.02, 0.030), (0.004, 0.004, 0.0345), "shop_plastic_red", 0.0015)
    b.at()
    b.done()


@piece("kit.shop.bed_child_c", replaces="care home bed 3 or 5")
def _(p):
    """Broad indigo and sky stripes across the bed, a cricket bat and ball, a cap on the pillow, a school bag at the foot."""
    child_bed(p, ("shop_cloth_indigo", "shop_cloth_white", "shop_cloth_sky"), lambda i, j: (0, 0, 0, 0, 1, 2, 2, 2, 2, 1)[j % 10], "shop_cloth_mustard", 4.1)
    b = Bulk(p)
    cricket_bat(b, -0.215, -0.48, 0.475, -7)
    ball(b, 0.02, -0.28, 0.474, 0.036, "shop_carrom_red", 28)
    b.ring((0.02, -0.28, 0.510), 0.0362, 0.0012, "shop_cloth_cream", axis=(0.3, 0.6, 0.7), n=5, m=36)
    satchel(b, 0.20, -0.66, 0.475, 0.28, 0.145, 0.32, "shop_cloth_red", "shop_cloth_indigo", rz=-14)
    # The cap: six gores, a button, a stiff peak.
    b.at(0.08, 0.66, 0.566, -6, 4, 25)
    rings = []
    for k in range(9):
        a = k / 8 * math.pi / 2
        r, h = 0.088 * math.cos(a) ** 0.75 if k < 8 else 0.004, 0.012 + 0.088 * math.sin(a)
        rings.append([(r * (1 - 0.022 * (1 if i % 6 == 0 else 0)) * math.cos(TAU * i / 36), r * 1.08 * (1 - 0.022 * (1 if i % 6 == 0 else 0)) * math.sin(TAU * i / 36), h) for i in range(36)])
    b.loft([[(q[0] * 0.98, q[1] * 0.98, 0.0) for q in rings[0]]] + rings, "cloth_green")
    ball(b, 0, 0, 0.096, 0.007, "shop_cloth_mustard", 12)
    peak = []
    for k in range(9):
        a = math.pi * (1.08 + 0.84 * k / 8)
        x0, y0 = 0.085 * math.cos(a), 0.092 * math.sin(a)
        out = 0.068 * math.sin(math.pi * k / 8) ** 0.55
        peak.append([(x0, y0, 0.010), (x0 * 1.02, y0 - out, 0.002 - 0.012 * abs(k - 4) / 4), (x0 * 1.02, y0 - out, 0.006 - 0.012 * abs(k - 4) / 4), (x0, y0, 0.015)])
    b.loft(peak, "shop_cloth_mustard")
    b.at()
    b.done()


@piece("kit.shop.blackboard_small", replaces="care home blackboard")
def _(p):
    """130 x 80, wall piece: bottom centre on the wall. Slate-black face in a teak frame, chalk ledge, duster, and a drawing of a
    house, a sun and a kite that nobody has wiped off."""
    b, rng = Bulk(p), p.rng
    b.box((-0.615, -0.022, 0.035), (0.615, 0.0, 0.765), "shop_chalkboard", 0.001, grain="x")
    for s in (-1, 1):
        b.box((s * 0.627 - 0.023, -0.036, 0.0), (s * 0.627 + 0.023, -0.0005, 0.800), "teak", 0.005, grain="z")
        b.box((-0.6035, -0.0355, 0.400 + s * 0.377 - 0.023), (0.6035, -0.0005, 0.400 + s * 0.377 + 0.023), "teak", 0.005, grain="x")
    b.box((-0.560, -0.082, 0.008), (0.560, -0.0355, 0.020), "teak", 0.003, grain="x")
    b.box((-0.560, -0.086, 0.008), (0.560, -0.079, 0.030), "teak", 0.003, grain="x")
    for i, m in enumerate(("shop_chalk", "shop_chalk", "shop_paper_yellow", "shop_paper_pink", "shop_chalk")):
        b.rev((-0.42 + i * 0.075, -0.060 + 0.004 * (i % 2), 0.0252), [(0, 0), (0.0045, 0.0004), (0.0050, 0.03 + 0.008 * (i % 3)), (0, 0.031 + 0.008 * (i % 3))], m, 12, axis=(1, 0.12 * (i - 2), 0))
    b.box((0.30, -0.076, 0.0202), (0.42, -0.040, 0.034), "shop_cloth_cream", 0.004)
    b.box((0.30, -0.075, 0.034), (0.42, -0.041, 0.056), "teak", 0.006, grain="x")
    y = -0.0222

    def line(pts, m="shop_chalk", r=0.0021):
        out = []
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(x1 - x0, z1 - z0) / 0.025))
            out += [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n) for k in range(n)]
        out.append(pts[-1])
        b.rod([(x + 0.0022 * wob(i * 0.4, z), y + 0.0010, z + 0.0022 * wob(z, i * 0.5)) for i, (x, z) in enumerate(out)], r, m, 5)
    circle = lambda cx, cz, r, n=26, t0=0.0, t1=1.03: [(cx + r * math.cos(TAU * (t0 + (t1 - t0) * k / n)), cz + r * math.sin(TAU * (t0 + (t1 - t0) * k / n))) for k in range(n + 1)]
    line([(-0.40, 0.16), (-0.40, 0.36), (-0.12, 0.36), (-0.12, 0.155), (-0.41, 0.16)])
    line([(-0.43, 0.355), (-0.26, 0.50), (-0.085, 0.36)], "shop_paper_pink")
    line([(-0.29, 0.16), (-0.29, 0.28), (-0.225, 0.28), (-0.225, 0.16)])
    line([(-0.375, 0.27), (-0.375, 0.325), (-0.32, 0.325), (-0.32, 0.27), (-0.375, 0.27)], "shop_paper_yellow")
    line([(-0.19, 0.27), (-0.19, 0.325), (-0.14, 0.325), (-0.14, 0.27), (-0.19, 0.27)], "shop_paper_yellow")
    line([(-0.56, 0.155), (-0.41, 0.16)]); line([(-0.115, 0.155), (0.10, 0.165), (0.30, 0.15), (0.55, 0.16)])
    line(circle(0.40, 0.60, 0.062), "shop_paper_yellow", 0.0026)
    for k in range(9):
        a = TAU * k / 9 + 0.1
        line([(0.40 + 0.080 * math.cos(a), 0.60 + 0.080 * math.sin(a)), (0.40 + 0.115 * math.cos(a), 0.60 + 0.115 * math.sin(a))], "shop_paper_yellow")
    line([(0.05, 0.50), (0.12, 0.60), (0.19, 0.51), (0.12, 0.42), (0.05, 0.50), (0.19, 0.51)], "shop_paper_blue"); line([(0.12, 0.42), (0.12, 0.60)], "shop_paper_blue")
    line([(0.12, 0.42), (0.14, 0.37), (0.10, 0.33), (0.13, 0.28), (0.11, 0.24)])
    for cx, h, m in ((0.02, 0.0, "shop_chalk"), (0.20, -0.02, "shop_paper_pink"), (0.30, -0.035, "shop_chalk")):  # three children, holding hands
        line(circle(cx, 0.255 + h, 0.019, 14), m, 0.0017)
        line([(cx, 0.236 + h), (cx, 0.195 + h * 0.5), (cx - 0.018, 0.165)], m, 0.0017); line([(cx, 0.195 + h * 0.5), (cx + 0.018, 0.165)], m, 0.0017)
    line([(0.02, 0.222), (0.11, 0.205), (0.20, 0.203), (0.30, 0.195)], "shop_chalk", 0.0017)
    b.done()


@piece("kit.shop.toy_box", replaces="new: common room toy box")
def _(p):
    """60 x 40 x 42. A painted wooden chest, open and full: a ball, building bricks, a lorry, a doll, a top, a skipping rope."""
    b, rng = Bulk(p), p.rng
    cols = ("shop_paint_red", "shop_paint_yellow", "shop_paint_blue")
    for i in range(3):
        z0, z1 = 0.030 + 0.118 * i, 0.030 + 0.118 * (i + 1)
        for s in (-1, 1):
            b.box((-0.292, s * 0.189 - 0.008, z0 + 0.0008), (0.292, s * 0.189 + 0.008, z1 - 0.0008), cols[i], 0.004, grain="x")
            b.box((s * 0.284 - 0.008, -0.1805, z0 + 0.0008), (s * 0.284 + 0.008, 0.1805, z1 - 0.0008), cols[(i + 1) % 3], 0.004, grain="y")
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((sx * 0.268 - 0.032, sy * 0.1985 - 0.0065 * 0.2, 0.0), (sx * 0.268 + 0.032, sy * 0.1985 + 0.0015, 0.392), "teak", 0.0012, grain="z")
            b.box((sx * 0.2935 - 0.0015, sy * 0.168 - 0.0305, 0.0), (sx * 0.2935 + 0.0065, sy * 0.168 + 0.0305, 0.392), "teak", 0.003, grain="z")
        b.rod([(sx * 0.293, -0.055, 0.305), (sx * 0.304, -0.05, 0.285), (sx * 0.305, 0.0, 0.272), (sx * 0.304, 0.05, 0.285), (sx * 0.293, 0.055, 0.305)], 0.0075, "shop_jute", 10)
    b.box((-0.276, -0.181, 0.018), (0.276, 0.181, 0.032), "wood_dark", 0.002)
    b.box((-0.276, -0.181, 0.180), (0.276, 0.181, 0.200), "wood_dark", 0.002)  # out of sight: the toys rest on it
    b.at(0.13, -0.085, 0.250, 12, -9, 0)
    toy_truck(b, 0, 0, 0, 192, 1.05)
    b.at(-0.03, 0.115, 0.232, -14, 6, 0)
    rag_doll(b, 0, 0, 0, 10, "shop_cloth_teal", 1.05)
    b.at()
    for i in range(34):
        s = 0.021
        x, y = rng.uniform(-0.24, 0.24), rng.uniform(-0.15, 0.15)
        z = 0.222 + rng.uniform(0, 0.055)
        b.box((x - s, y - s, z - s), (x + s, y + s, z + s), ("shop_plastic_red", "shop_plastic_yellow", "shop_plastic_blue", "shop_plastic_green", "shop_pine")[i % 5], 0.003, (rng.uniform(-50, 50), rng.uniform(-50, 50), rng.uniform(0, 90)))
    for i in range(10):
        x, y, a = rng.uniform(-0.21, 0.21), rng.uniform(-0.12, 0.12), rng.uniform(0, 180)
        b.box((x - 0.045, y - 0.012, 0.268), (x + 0.045, y + 0.012, 0.292), ("shop_pine", "shop_paint_red", "shop_plastic_yellow")[i % 3], 0.003, (rng.uniform(-25, 25), rng.uniform(-25, 25), a))
    b.rev((0.215, 0.110, 0.285), [(0, 0), (0.0025, 0.002), (0.004, 0.016), (0.030, 0.042), (0.040, 0.060), (0.034, 0.074), (0.012, 0.080), (0.008, 0.094), (0, 0.096)], "shop_plastic_orange", 28, axis=(0.45, -0.3, 0.84))
    b.rev((0.215 + 0.45 * 0.044, 0.110 - 0.3 * 0.044, 0.285 + 0.84 * 0.044), [(0.0325, 0), (0.0385, 0.008), (0.0365, 0.009)], "shop_paint_yellow", 28, axis=(0.45, -0.3, 0.84))
    rope = [(-0.08 + 0.30 * t, -0.150 - 0.030 * math.sin(t * 9) * (1 - t), 0.300 + 0.030 * math.sin(t * 5)) for t in (k / 24 for k in range(25))]
    b.rod(rope, 0.0042, "shop_cloth_cream", 8)
    football(b, -0.165, -0.040, 0.268, 0.095)
    b.done()
