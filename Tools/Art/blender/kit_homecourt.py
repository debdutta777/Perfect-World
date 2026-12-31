"""What is seen from the back windows of the opening homes: old neighbour houses across a small garden court.

    blender -b --factory-startup --python build_kit.py -- --modules kit_homecourt --out D:\\PWWork\\artlab\\fbx\\homecourt

The houses are our own designs. Fronts face -Y with the wall plane at y = 0 and the pivot at the ground in the middle of the front.
"""
import math

from mathutils import Vector

import pwkit

_before = dict(pwkit.PIECES)
import kit_homeroom as R  # noqa: E402
pwkit.PIECES.clear()
pwkit.PIECES.update(_before)

from kit_home_lib import bend, piece, sweep, turned  # noqa: E402

GREEN, IRON, TRIM = "homeroom_green", "homeroom_iron", "trim_light"


def shutter_window(p, x, z, w, h, opened, seed=0):
    """Sash window with louvred shutters: frame, sill and a small sunshade. z is the sill."""
    a, b = x - w / 2, x + w / 2
    p.box((a - 0.09, -0.035, z - 0.09), (b + 0.09, 0.02, z + h + 0.09), TRIM, bevel=0.008)
    p.box((a, -0.040, z), (b, 0.0, z + h), "glass_dark", bevel=0.0)
    for q in (a, x - 0.022, b - 0.045):
        p.box((q, -0.058, z), (q + 0.045, -0.030, z + h), GREEN, bevel=0.004, grain="z")
    for q in (z, z + h * 0.66, z + h - 0.045):
        p.box((a, -0.056, q), (b, -0.030, q + 0.045), GREEN, bevel=0.004, grain="x")
    p.box((a - 0.14, -0.14, z - 0.13), (b + 0.14, 0.01, z - 0.06), TRIM, bevel=0.012)
    p.box((a - 0.24, -0.46, z + h + 0.14), (b + 0.24, 0.01, z + h + 0.21), TRIM, bevel=0.010)
    for s in (-0.8, 0.8):
        p.extrude([(-0.36, z + h + 0.14), (0.0, z + h + 0.14), (0.0, z + h - 0.12)], 0.05, TRIM, plane="yz", at=x + s * w * 0.55 - 0.025, bevel=0.006)
    leaf_w = w / 2
    for s in (-1, 1):
        n = len(p.objects)
        for q in (0.0, leaf_w - 0.055):
            p.box((q, -0.022, 0.0), (q + 0.055, 0.022, h), GREEN, bevel=0.004, grain="z")
        for q in (0.0, h * 0.48, h - 0.07):
            p.box((0.055, -0.020, q), (leaf_w - 0.055, 0.020, q + 0.07), GREEN, bevel=0.004, grain="x")
        k = int(h / 0.062)
        for i in range(k):
            zz = 0.09 + i * (h - 0.17) / k
            p.box((0.052, -0.017, zz), (leaf_w - 0.052, 0.017, zz + 0.009), GREEN, bevel=0.0, rot=(34, 0, 0), grain="x")
        obs = list(p.objects)[n:]
        turn = (168 if opened else 6) + p.rng.uniform(-9, 7)
        if s < 0:
            p.move(obs, (a, -0.068, z), rot_z=-turn)
        else:
            p.move(obs, (b, -0.068, z), rot_z=180 + turn)


def balcony(p, x, z, w, d=1.0):
    p.box((x - w / 2, -d, z - 0.14), (x + w / 2, 0.02, z), TRIM, bevel=0.014, segments=3)
    p.box((x - w / 2 - 0.04, -d - 0.04, z - 0.05), (x + w / 2 + 0.04, 0.02, z + 0.02), TRIM, bevel=0.012)
    for s in (-0.34, 0.34):
        sweep(p, bend([(x + s * w, 0, z - 0.75), (x + s * w, -0.12, z - 0.42), (x + s * w, -d * 0.8, z - 0.15)], 0.3, 8), [(-0.04, -0.05), (0.04, -0.05), (0.04, 0.05), (-0.04, 0.05)], TRIM, up=(1, 0, 0))
    rail = 0.98
    corners = [(x - w / 2 + 0.03, 0.0), (x - w / 2 + 0.03, -d + 0.03), (x + w / 2 - 0.03, -d + 0.03), (x + w / 2 - 0.03, 0.0)]
    for h, r in ((rail, 0.021), (rail - 0.12, 0.009), (0.10, 0.012)):
        p.tube([(a, b, z + h) for a, b in corners], r, IRON, sides=8)
    for (a0, b0), (a1, b1) in zip(corners, corners[1:]):
        n = max(2, round(math.hypot(a1 - a0, b1 - b0) / 0.115))
        for i in range(n + 1):
            a, b = a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * i / n
            p.tube([(a, b, z + 0.02), (a, b, z + rail)], 0.0075, IRON, sides=6)
            if i < n and i % 2 == 0:
                c, e = a0 + (a1 - a0) * (i + 0.5) / n, b0 + (b1 - b0) * (i + 0.5) / n
                ux, uy = (a1 - a0) / math.hypot(a1 - a0, b1 - b0), (b1 - b0) / math.hypot(a1 - a0, b1 - b0)
                p.tube([(c + ux * 0.045 * math.cos(math.tau * k / 14), e + uy * 0.045 * math.cos(math.tau * k / 14), z + 0.52 + 0.10 * math.sin(math.tau * k / 14)) for k in range(14)], 0.006, IRON, sides=6, closed=True)


def potted(p, x, y, z, size=1.0, n=26):
    R.clay_pot(p, (x, y, z), 0.13 * size, 0.22 * size)
    for k in range(n):
        a = p.rng.uniform(0, math.tau)
        out = Vector((math.cos(a), math.sin(a), 0))
        h = p.rng.uniform(0.05, 0.62) * size
        q = Vector((x, y, z + 0.2 * size)) + out * p.rng.uniform(0.02, 0.20) * size + Vector((0, 0, h))
        if k % 3 == 0:
            p.tube([(x, y, z + 0.18 * size), q], 0.005 * size, "homeroom_leaf", sides=4)
        R.leaf(p, q, out + Vector((0, 0, p.rng.uniform(-0.2, 0.9))), p.rng.uniform(0.10, 0.20) * size, p.rng.uniform(0.2, 0.8))


def house(p, width, storeys, wall, band, columns, plan):
    """plan[floor] is a string, one letter a column: w window open, c shutters closed, b balcony with a door, d the ground door, . blank."""
    h0, hs, deep = 0.55, 3.30, 5.0
    top = h0 + storeys * hs
    x0, x1 = -width / 2, width / 2
    p.box((x0, 0.0, 0.0), (x1, deep, top), wall, bevel=0.02)
    p.box((x0 - 0.04, -0.05, 0.0), (x1 + 0.04, 0.03, h0), "plinth", bevel=0.012)
    for s in (x0 + 0.02, x1 - 0.42):                               # corner pilasters
        p.box((s, -0.055, h0), (s + 0.40, 0.02, top - 0.1), band, bevel=0.012)
        for k in range(int((top - h0) / 0.5)):
            p.box((s - 0.015, -0.072, h0 + k * 0.5 + 0.06), (s + 0.415, 0.02, h0 + k * 0.5 + 0.42), band, bevel=0.012)
    for f in range(1, storeys):
        z = h0 + f * hs
        p.box((x0 - 0.03, -0.10, z - 0.16), (x1 + 0.03, 0.02, z - 0.02), band, bevel=0.014, segments=3)
        p.box((x0 - 0.02, -0.065, z - 0.26), (x1 + 0.02, 0.02, z - 0.16), band, bevel=0.012)
    for dz, out in ((-0.42, 0.08), (-0.26, 0.17), (-0.10, 0.30)):
        p.box((x0 - out, -out, top + dz), (x1 + out, 0.05, top + dz + 0.13), band, bevel=0.02, segments=3)
    n = int(width / 0.42)
    for i in range(n):                                             # dentils under the cornice
        x = x0 + (i + 0.5) * width / n
        p.box((x - 0.07, -0.16, top - 0.40), (x + 0.07, 0.0, top - 0.27), band, bevel=0.008)
    p.box((x0, -0.05, top + 0.03), (x1, 0.16, top + 0.85), wall, bevel=0.012)
    p.box((x0 - 0.05, -0.10, top + 0.85), (x1 + 0.05, 0.21, top + 0.95), band, bevel=0.014)
    step = width / columns
    for f, row in enumerate(plan):
        z = h0 + f * hs
        for c, what in enumerate(row):
            x = x0 + (c + 0.5) * step
            if what in "wc":
                shutter_window(p, x, z + 0.95, 1.05, 1.60, what == "w")
                if what == "w" and p.rng.random() < 0.5:
                    potted(p, x + p.rng.uniform(-0.3, 0.3), -0.10, z + 0.89, 0.42, 14)
            elif what in "bd":
                shutter_window(p, x, z + 0.06, 1.05, 2.40, what == "b")
                if what == "b":
                    balcony(p, x, z, min(step * 0.9, 2.5))
                    for q in (-0.85, -0.35, 0.8):
                        potted(p, x + q, -0.78, z, p.rng.uniform(0.5, 0.95), 24)
                else:
                    for k in range(3):
                        p.box((x - 0.9 - k * 0.12, -0.35 - k * 0.28, 0.0), (x + 0.9 + k * 0.12, 0.0, h0 - 0.02 - k * 0.18), "plinth", bevel=0.015)
    for x in (x0 + step, x1 - step * 1.02):                        # iron rain and waste pipes with their collars
        p.cylinder((x, -0.10, 0.05), (x, -0.10, top - 0.45), 0.052, IRON, sides=16)
        for k in range(int(top / 1.8)):
            p.cylinder((x, -0.10, 0.4 + k * 1.8), (x, -0.10, 0.52 + k * 1.8), 0.068, IRON, sides=16)
        p.tube(bend([(x, -0.10, h0 + hs + 0.55), (x + 0.5, -0.10, h0 + hs + 0.75), (x + 0.5, 0.0, h0 + hs + 0.75)], 0.1, 4), 0.032, IRON, sides=10)
    for z in (h0 + hs - 0.36, h0 + 2 * hs - 0.36):                 # cables stapled under the band
        if z < top:
            p.tube([(x0 + i * width / 24, -0.03, z - 0.03 * math.sin(i * 1.7) ** 2) for i in range(25)], 0.009, "plastic_black", sides=6)


@piece("kit.homecourt.house_ochre", pivot="ground, middle of the front")
def _(p):
    house(p, 12.0, 3, "wall_ochre", TRIM, 5, ["wcdww", "wbwbw", "cwbwc"])


@piece("kit.homecourt.house_rose", pivot="ground, middle of the front")
def _(p):
    house(p, 11.0, 3, "wall_pink", TRIM, 5, ["cwwdw", "wbwbw", "wwcbw"])


@piece("kit.homecourt.garden_wall", pivot="ground, middle", contact="500 long; a low brick plinth with a railing, 125 high")
def _(p):
    p.box((-2.5, -0.11, 0.0), (2.5, 0.11, 0.52), "wall_mossy", bevel=0.012)
    p.box((-2.53, -0.15, 0.52), (2.53, 0.15, 0.60), TRIM, bevel=0.014, segments=3)
    for x in (-2.4, 0.0, 2.4):
        p.box((x - 0.12, -0.13, 0.0), (x + 0.12, 0.13, 1.28), "wall_mossy", bevel=0.012)
        p.box((x - 0.17, -0.18, 1.28), (x + 0.17, 0.18, 1.36), TRIM, bevel=0.014)
    for z in (0.70, 1.14):
        p.tube([(-2.4, 0, z), (2.4, 0, z)], 0.012, IRON, sides=8)
    for i in range(41):
        x = -2.4 + i * 0.12
        p.tube([(x, 0, 0.6), (x, 0, 1.22)], 0.008, IRON, sides=6)


@piece("kit.homecourt.pots", pivot="ground, middle", contact="a row of five garden pots, 260 long")
def _(p):
    for x, s in ((-1.1, 1.15), (-0.55, 0.9), (0.0, 1.35), (0.6, 1.0), (1.12, 1.25)):
        potted(p, x, p.rng.uniform(-0.12, 0.12), 0.0, s, 40)
