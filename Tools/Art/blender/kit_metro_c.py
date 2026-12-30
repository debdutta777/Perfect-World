"""Underground platform set, one 6 m bay that repeats, for an island platform between two tracks.

SOURCED: 1.676 m gauge, 750 V live rail beside the track (Docs/SCHOOL_AND_TRANSPORT_3D.md section 14).
ESTIMATED, from section 6.1 of the same document: platform 9.0 m wide, edge 1.10 m above the rail, 4.2 m clear, tunnel 5.2 m inside.
Which side of the live rail the shoe touches is not sourced; here it touches from below, under a cover.

Placing: platform pieces have their pivot at platform level, on the platform's centre line, and run along X. Track pieces have theirs at rail
level on the track's centre line, wall toward +Y. For a platform at the origin the tracks lie at y = +/-TRACK_Y, z = -1.10, and the one
at -Y is turned by 180 degrees. Wall pieces stand on y = 0 and look toward -Y."""
import math

import numpy as np

from kit_metro_lib import (AMBER, BRICK, FLIP_X, FLIP_Y, GLASS, LIGHT, LINING, MASK, PRIORITY, RUBBER, SIGN, STEEL, UNDER, Kit, arc, at, bead, fillet, finish, grow,
                           path3, ring, rrect, turn, unit)
from pwkit import piece

EDGE, HEIGHT, CLEAR, BAY, GAP = 4.5, 1.10, 4.20, 6.0, 1.45      # GAP: platform edge to track centre
TRACK_Y, COLUMN_Y, COLUMN_R = EDGE + GAP, 2.40, 1 / math.pi      # the column's girth is exactly 2.0 m: ten tiles
TERRAZZO, GRANITE, TILE, CONCRETE, CEILING = "metro_terrazzo", "metro_granite", "metro_tile_white", "metro_tunnel_concrete", "metro_ceiling"
TACTILE, HEAD, DUST = "metro_tactile", "metro_rail_head", "metro_brake_dust"
WALL_Y, BED = 2.05, -0.42
GLAZE = ["metro_glaze_white", "metro_glaze_deep", "metro_glaze_blue", "metro_glaze_ochre", "metro_glaze_red", "metro_glaze_green"]


def slabs(K, x0, x1, y0, y1, nx, ny, z=0.0, mat=TERRAZZO, thick=0.03, joint=0.0025):
    """Laid floor slabs. Each lies a fraction of a millimetre off level, so that reflections break at the joints."""
    X, Y = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)
    cx, cy = np.meshgrid((X[1:] + X[:-1]) / 2, (Y[1:] + Y[:-1]) / 2)
    n = cx.size
    c = np.stack([cx.ravel(), cy.ravel(), np.full(n, z - thick / 2) + K.rng.uniform(-0.0004, 0.0, n)], 1)
    tx, ty = K.rng.normal(0, 0.0008, n), K.rng.normal(0, 0.0008, n)
    F = np.tile(np.eye(3), (n, 1, 1))
    F[:, 2, 0], F[:, 2, 1], F[:, 0, 2], F[:, 1, 2] = tx, ty, -tx, -ty
    K.boxes(c, ((X[1] - X[0] - joint) / 2, (Y[1] - Y[0] - joint) / 2, thick / 2), mat, F, chamfer=0.0015)


def tactile(K, side):
    """Warning strip: 0.30 m tiles with rows of flat-topped domes, a few worn low."""
    y0, y1 = side * (EDGE - 0.68), side * (EDGE - 0.38)
    slabs(K, -3, 3, min(y0, y1), max(y0, y1), 20, 1, 0.0008, TACTILE)
    a = np.array([(-3 + 0.03 + 0.06 * i, side * (EDGE - 0.68 + 0.03 + 0.06 * j), 0.0006) for i in range(100) for j in range(5)])
    K.rivets(a, (0, 0, 1), 0.0150, TACTILE, 7)


def column(K, x, y, top=CLEAR):
    """A round column in glazed tile between a steel shoe and a shadow gap, with one coloured course at hand height."""
    r = COLUMN_R
    o = (x, y, 0)
    K.lathe([(r + 0.004, 0.16), (r, 0.165), (r, 1.20)], TILE, o, sides=40)
    K.lathe([(r - 0.002, 1.20), (r + 0.004, 1.203), (r + 0.004, 1.397), (r - 0.002, 1.40)], GLAZE[4], o, sides=40)
    K.lathe([(r, 1.40), (r, top - 0.10)], TILE, o, sides=40)
    K.lathe([(r - 0.01, 0.0), (r + 0.020, 0.0), (r + 0.020, 0.150), (r + 0.012, 0.162), (r - 0.01, 0.162), (r - 0.01, 0.0)], STEEL, o, sides=40)
    K.lathe([(r - 0.03, top - 0.102), (r + 0.010, top - 0.102), (r + 0.012, top - 0.075), (r - 0.03, top - 0.075), (r - 0.03, top - 0.102)], STEEL, o, sides=40)
    K.lathe([(r - 0.03, top - 0.09), (r - 0.03, top + 0.06)], MASK, o, sides=40)
    # tape-worn patch and shoe marks on the steel foot
    for _ in range(5):
        a = K.rng.uniform(0, 6.28)
        n = np.array([math.cos(a), math.sin(a), 0])
        K.scratch(np.array(o) + n * (r + 0.0212) + (0, 0, K.rng.uniform(0.03, 0.12)), np.cross((0, 0, 1.0), n), (0, 0, 1), K.rng.uniform(0.02, 0.06), 0.002, "metro_scuff")


def ceiling_planks(K, spans, z, x0=-3.0, x1=3.0, lamps=()):
    """Aluminium planks with open joints under a black void. lamps: lines of light between two planks."""
    items = []
    for y0, y1 in spans:
        cuts = sorted([y0, y1] + [q for l in lamps for q in (l - 0.075, l + 0.075) if y0 < l < y1])
        for a, b in zip(cuts[::2], cuts[1::2]):
            n = max(1, round((b - a) / 0.20))
            for k in range(n):
                ya, yb = a + (b - a) * k / n + 0.008, a + (b - a) * (k + 1) / n - 0.008
                items.append(((x0 + 0.001, ya, z), (x1 - 0.001, yb, z + 0.030)))
        K.bx((x0, y0, z + 0.075), (x1, y1, z + 0.085), MASK, 0)
    K.many(items, CEILING, 0.004)
    for l in lamps:
        if any(a < l < b for a, b in spans):
            for s in (-1, 1):
                K.bx((x0, l + s * 0.070 - 0.006, z - 0.004), (x1, l + s * 0.070 + 0.006, z + 0.05), CEILING, 0.002)
            K.prism(np.array([(l - 0.063, z + 0.012), (l - 0.03, z + 0.006), (l + 0.03, z + 0.006), (l + 0.063, z + 0.012), (l + 0.063, z + 0.03), (l - 0.063, z + 0.03)]), "x", x0 + 0.01, x1 - 0.01, LIGHT, c=0.002)


def fitting(K, x, y, z, kind):
    if kind == "speaker":
        K.lathe([(0, 0.0), (0.085, 0.0), (0.105, 0.004), (0.110, 0.012), (0, 0.012)], CEILING, (x, y, z), (0, 0, -1), 24)
        for r in (0.02, 0.04, 0.06):
            K.lathe([(r, -0.001), (r + 0.006, -0.001), (r + 0.006, 0.0015), (r, 0.0015), (r, -0.001)], MASK, (x, y, z - 0.0125), (0, 0, -1), 20)
    elif kind == "camera":
        K.lathe([(0, 0), (0.060, 0), (0.064, 0.02), (0.056, 0.03), (0, 0.03)], LINING, (x, y, z), (0, 0, -1), 20)
        K.lathe([(0.050, 0.028), (0.044, 0.050), (0.026, 0.066), (0, 0.072)], MASK, (x, y, z), (0, 0, -1), 20)
    else:   # sprinkler
        K.lathe([(0, 0), (0.035, 0), (0.030, 0.006), (0.010, 0.008), (0.009, 0.035), (0.020, 0.037), (0.020, 0.040), (0, 0.040)], STEEL, (x, y, z), (0, 0, -1), 14)


def platform_bay(K, stair=False):
    for s in (-1, 1):
        # granite coping with a rounded nose, laid in 1.2 m stones
        nose = fillet([(EDGE - 0.378, 0.0), (EDGE - 0.378, -0.10), (EDGE, -0.10, 0.006), (EDGE, 0.0, 0.022)], 0.0, 5) * [[s, 1]]
        for i in range(5):
            K.prism(nose, "x", -3 + 1.2 * i + 0.0015, -3 + 1.2 * (i + 1) - 0.0015, GRANITE, c=0.003)
        K.many([((-3, s * (EDGE - 0.10 - 0.012 * j - 0.005), -0.001), (3, s * (EDGE - 0.10 - 0.012 * j), 0.0022)) for j in range(4)], RUBBER, 0.001)
        tactile(K, s)
        K.bx((-3, s * (EDGE - 0.06), -0.26), (3, s * (EDGE - 1.2), -0.101), CONCRETE, 0.012)
        K.bx((-3, s * (EDGE - 0.42), BED - HEIGHT), (3, s * (EDGE - 0.60), -0.255), CONCRETE, 0)
        for x in (-2.0, 0.0, 2.0):    # brackets under the overhang
            K.prism(fillet([(s * (EDGE - 0.43), -0.255), (s * (EDGE - 0.10), -0.255), (s * (EDGE - 0.10), -0.31), (s * (EDGE - 0.43), -0.62)], 0.01, 2), "x", x - 0.09, x + 0.09, CONCRETE, c=0.006)
        K.tube([(-3, s * (EDGE - 0.405), -0.80), (3, s * (EDGE - 0.405), -0.80)], 0.022, UNDER, 8)
        K.tube([(-3, s * (EDGE - 0.405), -0.88), (3, s * (EDGE - 0.405), -0.88)], 0.014, UNDER, 8)
        column(K, 0.0, s * COLUMN_Y)
    slabs(K, -3, 3, -(EDGE - 0.68), EDGE - 0.68, 10, 12)
    K.bx((-3, -(EDGE - 0.4), -0.09), (3, EDGE - 0.4, -0.028), CONCRETE, 0)
    # a drain line and an inspection cover, part of every real platform
    K.bx((1.51, -0.29, -0.02), (2.09, 0.29, 0.0012), STEEL, 0.002)
    K.bx((1.525, -0.275, -0.02), (2.075, 0.275, 0.0018), TERRAZZO, 0.001)
    lamps = (-3.35, -1.05, 1.05, 3.35)
    spans = [(-EDGE + 0.12, -2.10), (2.10, EDGE - 0.12)] if stair else [(-EDGE + 0.12, EDGE - 0.12)]
    ceiling_planks(K, spans, CLEAR, lamps=lamps)
    for s in (-1, 1):    # fascia over the platform edge, which also hides the smoke barrier
        K.prism(fillet([(s * (EDGE - 0.115), CLEAR - 0.18), (s * (EDGE - 0.02), CLEAR - 0.18), (s * (EDGE - 0.02), CLEAR + 0.20), (s * (EDGE - 0.115), CLEAR + 0.20)], 0.012, 3), "x", -2.999, 2.999, GLAZE[4], c=0.002)
        fitting(K, -1.8, s * 2.7, CLEAR, "speaker")
        fitting(K, 1.5, s * 2.8, CLEAR, "sprinkler")
        fitting(K, -1.5, s * 2.8, CLEAR, "sprinkler")
        if stair:
            K.bx((-3, s * 2.096, CLEAR - 0.012), (3, s * 2.16, CLEAR + 0.738), CEILING, 0.004)
            K.bx((-3, s * 2.085, CLEAR - 0.018), (3, s * 2.165, CLEAR + 0.004), STEEL, 0.002)
        else:
            fitting(K, 0.0, s * 0.55, CLEAR, "sprinkler")
    if not stair:
        fitting(K, 2.4, 0.0, CLEAR, "camera")
    # polish worn dull where people queue, a dropped-gum darkness here and there
    for i in range(9):
        s = K.rng.choice([-1, 1])
        K.film((K.rng.uniform(-2.6, 2.6), s * K.rng.uniform(0.3, 3.5), 0.0006 + 0.00005 * i), (1, 0, 0), (0, 1, 0), K.rng.uniform(0.006, 0.018), K.rng.uniform(0.005, 0.014), "metro_scuff", 9, 0.4)


@piece("kit.metro.platform_bay_600", pivot="platform level, centre line, middle of the bay", edge_y_cm=[-450, 450], edge_above_rail_cm=110, clear_cm=420, columns_cm=[[0, -240], [0, 240]])
def _(p):
    K = Kit(p)
    platform_bay(K)
    finish(K)


@piece("kit.metro.platform_bay_600_stair", pivot="as kit.metro.platform_bay_600", opening_y_cm=[-210, 210], use="under stairs and escalators: the ceiling is open between the columns")
def _(p):
    K = Kit(p)
    platform_bay(K, True)
    finish(K)


# ------------------------------------------------------------ track
RAIL = fillet([(-0.075, -0.172), (0.075, -0.172), (0.075, -0.160), (0.020, -0.146, 0.012), (0.0085, -0.128, 0.02), (0.0085, -0.052, 0.012), (0.0365, -0.040, 0.004), (0.036, -0.004, 0.012), (0.030, 0.0, 0.004), (-0.030, 0.0, 0.004), (-0.036, -0.004, 0.012), (-0.0365, -0.040, 0.004),
               (-0.0085, -0.052, 0.012), (-0.0085, -0.128, 0.02), (-0.020, -0.146, 0.012), (-0.075, -0.160)], 0.002, 3)


def track(K, x0=-3.0, x1=3.0, live=True, bed=True):
    """Two rails on resilient plates, fixed to concrete plinths; the live rail stands on the +Y side."""
    L = x1 - x0
    for s in (-1, 1):
        y = s * (0.838 + 0.036)
        K.prism(RAIL + [[y, 0]], "x", x0, x1, DUST, c=0)
        K.prism(np.array([(y - 0.027, -0.002), (y + 0.027, -0.002), (y + 0.029, 0.0006), (y - 0.029, 0.0006)]), "x", x0, x1, HEAD, c=0)
        if bed:
            K.prism(fillet([(y - 0.30, BED), (y + 0.30, BED), (y + 0.27, -0.212), (y - 0.27, -0.212)], 0.02, 3), "x", x0, x1, CONCRETE, c=0)
        n = round(L / 0.6)
        m = K.mark()
        K.bx((-0.10, -0.19, -0.214), (0.10, 0.19, -0.196), RUBBER, 0.003)
        K.bx((-0.085, -0.175, -0.197), (0.085, 0.175, -0.180), DUST, 0.004)
        K.bx((-0.08, -0.08, -0.181), (0.08, 0.08, -0.171), RUBBER, 0.002)
        for t in (-1, 1):
            K.bx((-0.045, t * 0.078, -0.181), (0.045, t * 0.100, -0.150), DUST, 0.004)
            K.tube([(-0.055, t * 0.125, -0.152), (-0.052, t * 0.062, -0.151), (-0.030, t * 0.055, -0.150), (-0.020, t * 0.110, -0.140), (0.020, t * 0.110, -0.140), (0.030, t * 0.055, -0.150), (0.052, t * 0.062, -0.151), (0.055, t * 0.125, -0.152)], 0.008, UNDER, 6)
            K.cyl((0, t * 0.145, -0.182), (0, t * 0.145, -0.135), 0.014, UNDER, 6, 0)
            K.cyl((0, t * 0.145, -0.182), (0, t * 0.145, -0.170), 0.028, UNDER, 12, 0.002)
        K.spread(m, [at(x0 + 0.3 + 0.6 * i, y) for i in range(n)])
    if live:
        y = 1.375
        K.prism(np.array([(y - 0.045, 0.278), (y + 0.045, 0.278), (y + 0.045, 0.300), (y + 0.010, 0.312), (y + 0.010, 0.350), (y + 0.035, 0.356), (y + 0.035, 0.372), (y - 0.035, 0.372), (y - 0.035, 0.356), (y - 0.010, 0.350), (y - 0.010, 0.312), (y - 0.045, 0.300)]), "x", x0, x1, DUST, c=0)
        K.prism(np.array([(y - 0.040, 0.2765), (y + 0.040, 0.2765), (y + 0.040, 0.279), (y - 0.040, 0.279)]), "x", x0, x1, HEAD, c=0)
        cover = [(y - 0.075, 0.305), (y - 0.070, 0.305), (y - 0.060, 0.398), (y + 0.060, 0.398), (y + 0.095, 0.250), (y + 0.101, 0.250), (y + 0.066, 0.404), (y - 0.064, 0.404)]
        K.prism(np.array(cover), "x", x0, x1, "metro_insulator", c=0)
        for x in np.arange(x0 + 0.75, x1, 1.5):
            K.prism(fillet([(y + 0.16, BED), (y + 0.24, BED), (y + 0.21, 0.44), (y - 0.02, 0.44), (y - 0.02, 0.408), (y + 0.13, 0.408)], 0.02, 3), "x", x - 0.035, x + 0.035, UNDER, c=0.004)
            K.bx((x - 0.05, y - 0.045, 0.368), (x + 0.05, y + 0.045, 0.412), "metro_insulator", 0.004)
            K.bx((x - 0.09, y + 0.12, BED), (x + 0.09, y + 0.28, BED + 0.018), UNDER, 0.004)
    if bed:
        for i in range(10):    # oil and brake dust between the rails
            K.film((K.rng.uniform(x0 + 0.5, x1 - 0.5), K.rng.normal(0, 0.18), BED + 0.0010 + 0.0002 * i), (1, 0, 0), (0, 1, 0), K.rng.uniform(0.15, 0.45), K.rng.uniform(0.06, 0.2), "metro_track_grime", 18, 0.5)


def cables(K, y, z, x0, x1, n=4):
    """A bracket ladder with sagging cables on a wall that faces -Y."""
    for x in np.arange(x0 + 0.5, x1, 1.0):
        K.bx((x - 0.02, y - 0.018, z - 0.05), (x + 0.02, y, z + 0.10 * n), UNDER, 0.003)
        K.many([((x - 0.015, y - 0.13, z + 0.10 * j), (x + 0.015, y - 0.01, z + 0.012 + 0.10 * j)) for j in range(n)], UNDER, 0.002)
    X = np.arange(x0, x1 + 0.01, 0.25)
    for j in range(n):
        for k in range(3 if j % 2 else 2):
            r = (0.024, 0.016, 0.012)[(j + k) % 3]
            sag = K.rng.uniform(0.006, 0.016)
            K.tube([(x, y - 0.040 - 0.036 * k, z + 0.012 + 0.10 * j + r - sag * math.sin(math.pi * ((x - x0 - 0.5) % 1.0)) ** 2) for x in X], r, RUBBER, 6)


@piece("kit.metro.track_bay_600", pivot="rail level, track centre, middle of the bay; tiled wall toward +Y", gauge_cm=167.6, wall_y_cm=205, platform_edge_y_cm=-145, mural_bottom_cm=135)
def _(p):
    K = Kit(p)
    track(K)
    K.bx((-3, -2.05, BED - 0.12), (3, WALL_Y + 0.06, BED), CONCRETE, 0)
    # middle channel with a grating at one end
    K.many([((-3, s * 0.20 - 0.03, BED - 0.002), (3, s * 0.20 + 0.03, BED + 0.022)) for s in (-1, 1)], CONCRETE, 0.005)
    K.many([((-2.9 + 0.035 * i, -0.17, BED + 0.002), (-2.885 + 0.035 * i, 0.17, BED + 0.020)) for i in range(16)], UNDER, 0.002)
    # wall: concrete foot, ledge, tiles, sign strip, painted top
    K.prism(np.array([(WALL_Y - 0.03, BED), (WALL_Y + 0.12, BED), (WALL_Y + 0.12, 1.02), (WALL_Y - 0.03, 1.02)]), "x", -3, 3, CONCRETE, c=0)
    K.prism(fillet([(WALL_Y - 0.055, 1.015), (WALL_Y + 0.05, 1.015), (WALL_Y + 0.05, 1.062), (WALL_Y - 0.045, 1.058)], 0.006, 3), "x", -2.999, 2.999, GRANITE, c=0.003)
    K.bx((-3, WALL_Y + 0.010, 1.05), (3, WALL_Y + 0.12, 5.32), "metro_grout", 0)
    nx, nz = 10, 10
    z0, z1 = 1.066, 4.21
    n = nx * nz
    cx, cz = np.meshgrid(-3 + (np.arange(nx) + 0.5) * 6 / nx, z0 + (np.arange(nz) + 0.5) * (z1 - z0) / nz)
    tx, tz = K.rng.normal(0, 0.0016, n), K.rng.normal(0, 0.0016, n)
    F = np.tile(np.eye(3), (n, 1, 1))
    F[:, 1, 0], F[:, 0, 1], F[:, 1, 2], F[:, 2, 1] = tx, -tx, tz, -tz
    K.boxes(np.stack([cx.ravel(), np.full(n, WALL_Y + 0.006) + K.rng.uniform(-0.0006, 0.0006, n), cz.ravel()], 1), (0.3 - 0.0015, 0.006, (z1 - z0) / nz / 2 - 0.0015), GLAZE[0], F, chamfer=0.0014)
    K.bx((-3, WALL_Y - 0.012, 4.212), (3, WALL_Y + 0.02, 4.236), STEEL, 0.003)
    K.bx((-3, WALL_Y - 0.004, 4.236), (3, WALL_Y + 0.02, 5.31), CONCRETE, 0)
    K.bx((-1.10, WALL_Y - 0.030, 3.84), (1.10, WALL_Y + 0.002, 4.14), MASK, 0.005)
    K.bx((-1.075, WALL_Y - 0.033, 3.865), (1.075, WALL_Y - 0.028, 4.115), SIGN, 0.001)
    cables(K, WALL_Y - 0.03, 0.30, -3, 3, 4)
    # wall washer above the tiles, soffit, duct and the red fire main over the track
    K.prism(fillet([(WALL_Y - 0.34, 4.42), (WALL_Y - 0.10, 4.42), (WALL_Y - 0.10, 4.56), (WALL_Y - 0.34, 4.56)], 0.02, 3), "x", -2.95, 2.95, CEILING, c=0.004)
    K.prism(np.array([(WALL_Y - 0.31, 4.412), (WALL_Y - 0.13, 4.412), (WALL_Y - 0.13, 4.43), (WALL_Y - 0.31, 4.43)]), "x", -2.92, 2.92, LIGHT, c=0.003)
    for x in (-2.0, 0.0, 2.0):
        K.many([((x - 0.015, WALL_Y - 0.12, 4.46), (x + 0.015, WALL_Y, 4.50)), ((x - 0.004, WALL_Y - 0.225, 4.55), (x + 0.004, WALL_Y - 0.215, 5.31))], UNDER, 0.002)
    K.bx((-3, -1.47, 5.30), (3, WALL_Y + 0.12, 5.42), "metro_soffit", 0)
    K.bx((-3, -1.10, 4.86), (3, -0.20, 5.16), UNDER, 0.006)
    for x in (-1.5, 1.5):
        K.bx((x - 0.02, -1.14, 4.835), (x + 0.02, -0.16, 5.18), UNDER, 0.003)
        K.many([((x - 0.006, y - 0.006, 5.17), (x + 0.006, y + 0.006, 5.31)) for y in (-1.12, -0.18)], UNDER, 0)
        K.bx((x - 0.02, 0.44, 4.96), (x + 0.02, 0.60, 5.31), UNDER, 0.003)
    K.tube([(-3, 0.52, 5.04), (3, 0.52, 5.04)], 0.055, BRICK, 14)
    K.lathe([(0.055, -0.05), (0.078, -0.05), (0.078, 0.05), (0.055, 0.05), (0.055, -0.05)], BRICK, (0.6, 0.52, 5.04), (1, 0, 0), 16)
    # water marks below the ledge, soot on the lower tiles
    for i in range(7):
        x = K.rng.uniform(-2.8, 2.8)
        h = K.rng.uniform(0.25, 0.8)
        K.film((x, WALL_Y - 0.0308 - 0.0001 * i, 1.0 - h * 0.72), (1, 0, 0), (0, 0, 1), K.rng.uniform(0.012, 0.035), h / 2, "metro_track_grime", 22, 0.7)
    finish(K)


# ------------------------------------------------------------ tunnel
RING_R, RING_Z = 2.60, 1.90


def tunnel(K, x0, x1):
    """Segment rings of 1.2 m with joints, bolt pockets, a side walkway, cables and one lamp."""
    n = round((x1 - x0) / 1.2)
    seg = 6
    K.loft([path3(ring(0, RING_Z, RING_R + 0.045, 60), "x", x) for x in (x0, x1)], "metro_soffit", ("to", np.array([(x0 + x1) / 2, 0, RING_Z])))      # packing behind the joints
    f = lambda u, v: np.stack([u, RING_R * np.cos(v / RING_R), RING_Z + RING_R * np.sin(v / RING_R)], 1)      # v in metres along the ring
    for i in range(n):
        a0, twist = x0 + 1.2 * i, 0.0 if i % 2 else 30.0
        for k in range(seg):
            t0, t1 = twist + 60 * k + 0.13, twist + 60 * (k + 1) - 0.13
            K.skin(f, (a0, a0 + 1.2), (math.radians(t0) * RING_R, math.radians(t1) * RING_R), CONCRETE, lambda P: np.stack([np.zeros(len(P)), -P[:, 1], RING_Z - P[:, 2]], 1), du=1.3, dv=0.30, fold=0.05, r=0.006, gap=0.002)
            for t in (t0 + 7, t1 - 7, (t0 + t1) / 2):
                r = math.radians(t)
                n_ = np.array([0, -math.cos(r), -math.sin(r)])
                for x in (a0 + 0.14, a0 + 1.06):
                    p = np.array([x, RING_R * math.cos(r), RING_Z + RING_R * math.sin(r)])
                    if p[2] < -0.3:
                        continue
                    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (1, 0, 0), np.cross(n_, (1.0, 0, 0)), n_, p
                    m = K.mark()
                    K.prism(rrect(-0.06, 0.06, -0.045, 0.045, 0.010, 1), "z", 0.0008, 0.0014, "metro_soffit", c=0)
                    K.cyl((0.02, 0, 0.0014), (0.02, 0, 0.016), 0.014, UNDER, 6, 0)
                    K.move(m, M)
    b = math.sqrt(RING_R ** 2 - (RING_Z - BED) ** 2) + 0.02
    K.bx((x0, -b, BED - 0.12), (x1, b, BED), CONCRETE, 0)
    track(K, x0, x1)
    # walkway on the side away from the live rail
    K.prism(fillet([(-2.56, 0.78), (-1.80, 0.78), (-1.80, 0.93, 0.012), (-2.50, 0.93)], 0.004, 2), "x", x0, x1, CONCRETE, c=0)
    for x in np.arange(x0 + 0.6, x1, 1.2):
        K.prism(fillet([(-2.50, 0.30), (-2.42, 0.36), (-1.88, 0.78), (-2.56, 0.78)], 0.01, 2), "x", x - 0.05, x + 0.05, CONCRETE, c=0.005)
        K.tube([(x, -2.42, 1.98), (x, -2.33, 1.98), (x, -2.31, 1.96), (x, -2.31, 1.93)], 0.010, STEEL, 6)
    K.tube([(x0, -2.31, 1.93), (x1, -2.31, 1.93)], 0.019, STEEL, 10)
    # cables follow the ring on the other side
    for j in range(5):
        r = math.radians(-6 + 11 * j)
        y, z = 2.50 * math.cos(r), RING_Z + 2.50 * math.sin(r)
        q = (0.026, 0.020, 0.026, 0.016, 0.012)[j]
        K.tube([(x, y, z - 0.012 * math.sin(math.pi * ((x - x0) % 1.2) / 1.2) ** 2) for x in np.arange(x0, x1 + 0.01, 0.3)], q, RUBBER, 6)
        K.many([((x - 0.02, y - 0.03, z - 0.04), (x + 0.02, y + 0.12 + 0.02 * j, z - 0.022)) for x in np.arange(x0, x1 + 0.01, 1.2)[1:-1]], UNDER, 0.002)
    x = (x0 + x1) / 2 + 0.6
    m = K.mark()
    K.prism(rrect(-0.62, 0.62, -0.055, 0.055, 0.03, 4), "z", 0.0, 0.045, CEILING, c=0.006)
    K.prism(rrect(-0.59, 0.59, -0.040, 0.040, 0.025, 4), "z", 0.040, 0.062, LIGHT, c=0.008)
    r = math.radians(142)
    n_ = np.array([0, -math.cos(r), -math.sin(r)])
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (1, 0, 0), np.cross(n_, (1.0, 0, 0)), n_, (x, (RING_R - 0.02) * math.cos(r), RING_Z + (RING_R - 0.02) * math.sin(r))
    K.move(m, M)


@piece("kit.metro.tunnel_ring_600", pivot="rail level, track centre, middle of the piece", inside_cm=520)
def _(p):
    K = Kit(p)
    tunnel(K, -3.0, 3.0)
    finish(K)


@piece("kit.metro.tunnel_end", pivot="rail level, track centre, at the open end of the last ring; it looks toward -X", inside_cm=520, use="closes the last ring where the line is not built further: without it the sky shows as a pale disc")
def _(p):
    K = Kit(p)
    K.prism(ring(0, RING_Z, RING_R + 0.03, 40), "x", 0.0, 0.05, "metro_void", c=0)
    K.prism(np.array([(-1.9, BED - 0.12), (1.9, BED - 0.12), (1.9, BED + 0.1), (-1.9, BED + 0.1)]), "x", 0.001, 0.049, "metro_void", c=0)
    finish(K)


@piece("kit.metro.tunnel_portal", pivot="rail level, track centre, on the face of the wall; it looks toward -X and the tunnel's first ring starts on the same line, so that the rails meet", inside_cm=520)
def _(p):
    """The wall where the station box ends: a round mouth with a stone lining, a signal and a blank marker board."""
    K = Kit(p)
    c = ring(0, RING_Z, RING_R + 0.02, 64)
    lo = hi = 3.0      # the same on both sides: the piece is turned round at the far end
    K.prism(np.array([(-lo, BED - 0.80), (hi, BED - 0.80), (hi, 5.42), (-lo, 5.42)]), "x", -0.004, 0.25, CONCRETE, [c], c=0.01)
    a = np.radians(np.linspace(-62, 242, 60))
    K.sweep(np.stack([np.zeros(60), (RING_R + 0.10) * np.cos(a), RING_Z + (RING_R + 0.10) * np.sin(a)], 1), fillet([(-0.10, -0.02), (0.10, -0.02), (0.10, 0.045), (-0.10, 0.045)], 0.012, 2), GRANITE, (-1, 0, 0))
    K.bx((-0.30, 1.62, 1.30), (-0.10, 1.84, 2.00), MASK, 0.012)
    K.many([((-0.12, 1.70, z), (0.01, 1.76, z + 0.05)) for z in (1.42, 1.86)], UNDER, 0.003)
    for z, mat in ((1.80, "metro_lamp_tail"), (1.50, "metro_lamp_off")):
        K.lathe([(0, 0.004), (0.060, 0.003), (0.075, 0.0), (0, 0.0)], mat, (-0.301, 1.73, z), (-1, 0, 0), 24)
        K.lathe([(0.076, 0.0), (0.084, 0.0), (0.090, 0.12), (0.086, 0.12), (0.076, 0.0)], MASK, (-0.300, 1.73, z), (-1, 0, 0.0), 24)
    K.many([((-0.06, y, 0.22), (0.34, y + 0.46, 0.84)) for y in (1.76, -2.22)], UNDER, 0.008)      # the wall cables end in this box
    K.bx((-0.022, -2.55, 2.90), (0.0, -2.05, 3.20), SIGN, 0.002)
    finish(K)


# ------------------------------------------------------------ murals
def _mural(name):
    """48 rows by 120 columns of colour numbers; row 0 is at the bottom."""
    H, N = 48, 120
    v, u = np.mgrid[0:H, 0:N].astype(float)
    a = np.zeros((H, N), int)
    if name == "a":      # river: bands of current, two boats, a low sun and its path on the water
        a[:] = 0
        a[(v > 30) & ((v - 31) ** 2 + (u - 88) ** 2 < 95)] = 3
        a[(v > 30) & (np.abs((v - 31) ** 2 + (u - 88) ** 2 - 150) < 18) & ((u + v) % 3 < 2)] = 3
        bank = 30.5 + 2.2 * np.sin(u / 11) + 1.1 * np.sin(u / 4.3 + 1)
        a[(v >= 30) & (v < bank)] = 5
        for k in range(8):
            top = 30 - 3.8 * k + 1.5 * np.sin(u / (7.5 + 0.9 * k) + 1.7 * k)
            a[v < top] = (2, 1, 2, 0, 1, 2, 1, 1)[k]
        a[(v < 29) & (np.abs(u - 88) < 9 - (29 - v) * 0.12) & ((v.astype(int) % 4) < 1)] = 3
        for cx, cy, s in ((34, 18, 1.0), (70, 24, 0.55)):
            x, y = (u - cx) / s, (v - cy) / s
            hull = (y > -2.6 + 0.018 * x ** 2) & (y < 0.6 + 0.012 * x ** 2) & (np.abs(x) < 15)
            sail = (y > 2) & (y < 21) & (x > -7.5 + 0.02 * (y - 11) ** 2) & (x < 6.5 - 0.016 * (y - 10) ** 2)
            a[hull] = 4
            a[sail] = 3
            a[sail & (y.astype(int) % 5 == 0)] = 4
            a[(np.abs(x) < 0.7) & (y > 0) & (y < 23)] = 1
    elif name == "b":    # loom: warp stripes at both ends, a field of stepped diamonds, borders
        a[:] = 0
        du, dv = np.abs((u + 0.5) % 24 - 12), np.abs((v + 0.5) % 16 - 8)
        d = np.floor(du / 1.0) + np.floor(dv * 1.5)
        a[d < 11.5] = 4; a[d < 8.5] = 0; a[d < 6.5] = 3; a[d < 3.5] = 1
        a[(d > 14.5)] = 5
        for lo, hi, c in ((0, 2, 1), (2, 4, 3), (4, 5, 4), (43, 44, 4), (44, 46, 3), (46, 48, 1)):
            a[(v >= lo) & (v < hi)] = c
        tooth = (v >= 5) & (v < 8) & (np.abs((u % 6) - 2.5) < 8 - v); a[tooth] = 4
        tooth = (v >= 40) & (v < 43) & (np.abs((u % 6) - 2.5) < v - 39); a[tooth] = 4
        ends = (u < 12) | (u >= 108)
        a[ends] = np.array([1, 1, 3, 1, 4, 4, 1, 0, 1, 3, 1, 1])[(u[ends].astype(int)) % 12]
        a[ends & ((v.astype(int) // 2 + u.astype(int)) % 7 == 0)] = 0
    elif name == "c":    # kites over rooftops
        a[:] = 2
        a[(v + 3 * np.sin(u / 13)) > 36] = 1
        cloud = np.sin(u / 9 + 1) * 3 + np.sin(u / 4 + 2)
        a[np.abs(v - 26 - cloud) < 1.1] = 0
        step = np.array([9, 6, 11, 7, 13, 8, 5, 10, 7, 12, 6, 9])[(u // 10).astype(int)]
        a[v < step] = 1
        win = (v < step - 2) & (v > 1) & (u % 5 >= 2) & (u % 5 < 4) & (v % 4 >= 1) & (v % 4 < 3)
        a[win] = 3
        a[(np.abs(v - step) < 0.6)] = 4
        for cx, cy, s, c, e in ((18, 33, 7, 4, 3), (47, 38, 6, 3, 4), (74, 28, 9, 0, 4), (101, 36, 7, 5, 0)):
            x, y = u - cx, v - cy
            r = np.abs(x) + np.abs(y)
            t = np.arange(0, 60)
            for k in t:   # string and tail
                px, py = cx - 0.12 * k + 2.2 * math.sin(k / 6 + cx) - 2.2 * math.sin(cx), cy - s - 0.42 * k
                i, j = int(round(py)), int(round(px))
                if 12 < i < H and 0 <= j < N:
                    a[i, j] = 0 if k % 3 else e
            a[r <= s] = c
            a[(r <= s) & (np.abs(x) < 0.8)] = e
            a[(r <= s) & (r > s - 1.2)] = e
            a[(r <= s) & (y < 0) & (np.abs(x) <= 0.5 * np.abs(y + s))] = e
    else:                # numbers: the triangle of sums coloured by remainder, squares that grow, a counting row of dots
        a[:] = 0
        row = [1]
        for n in range(22):
            for k, q in enumerate(row):
                x = 40 + (2 * k - n) * 1.5
                c = (1, 4, 3)[q % 3]
                a[(np.abs(v - (44.5 - 1.85 * n)) < 1.0) & (np.abs(u + 0.5 - x) < 1.5)] = c
            row = [1] + [x + y for x, y in zip(row, row[1:])] + [1]
        x0, y0 = 83.0, 14.75      # squares of 1, 1, 2, 3, 5, 8, 13 laid in a turn
        X0, X1, Y0, Y1, d = x0, x0, y0, y0, 0
        fib = [1, 1, 2, 3, 5, 8, 13]
        for i, f in enumerate(fib):
            f *= 1.75
            if i == 0:
                bx = (X0, X0 + f, Y0, Y0 + f)
            else:
                bx = [(X1, X1 + f, Y0, Y0 + f), (X1 - f, X1, Y1, Y1 + f), (X0 - f, X0, Y1 - f, Y1), (X0, X0 + f, Y0 - f, Y0)][(i - 1) % 4]
            q = (u + 0.5 >= bx[0]) & (u + 0.5 < bx[1]) & (v + 0.5 >= bx[2]) & (v + 0.5 < bx[3])
            a[q] = (3, 4, 2, 5, 1, 3, 2)[i]
            a[q & ((u + 0.5 < bx[0] + 1) | (v + 0.5 < bx[2] + 1))] = 0
            X0, X1, Y0, Y1 = min(X0, bx[0]), max(X1, bx[1]), min(Y0, bx[2]), max(Y1, bx[3])
        a[(v < 3)] = 1
        a[(v == 1) & (np.floor((np.sqrt(8 * u + 1) - 1) / 2) * (np.floor((np.sqrt(8 * u + 1) - 1) / 2) + 1) / 2 != u)] = 3
        a[(u < 2) | (u >= 118) | (v >= 46)] = 1
    return a


def mural(name):
    def make(p):
        K = Kit(p)
        a = _mural(name)
        H, N = a.shape
        t = 0.05
        K.bx((-3.0, -0.022, 0.0), (3.0, 0.0, 2.4), "metro_grout", 0)
        v, u = np.mgrid[0:H, 0:N]
        c = np.stack([-3 + (u.ravel() + 0.5) * t, np.full(H * N, -0.0240), (v.ravel() + 0.5) * t], 1)
        tilt = K.rng.normal(0, 0.012, (H * N, 2))
        h = t / 2 - 0.0016
        corner = np.array([(-h, -h), (h, -h), (h, h), (-h, h)])
        P = np.empty((H * N, 4, 3))
        for i, (dx, dz) in enumerate(corner):
            P[:, i, 0], P[:, i, 2] = c[:, 0] + dx, c[:, 2] + dz
            P[:, i, 1] = c[:, 1] + tilt[:, 0] * dx + tilt[:, 1] * dz + K.rng.normal(0, 0.0002, H * N)
        for k, mat in enumerate(GLAZE):
            q = P[a.ravel() == k]
            if len(q):
                uv = np.tile(corner[None], (len(q), 1, 1)) + K.rng.random((len(q), 1, 2)) * 3
                K._push(q, [[0, 1, 2, 3]], uv, mat)
        for lo, hi in (((-3.0, -0.030, -0.018), (3.0, 0.0, 0.002)), ((-3.0, -0.030, 2.398), (3.0, 0.0, 2.418))):
            K.bx(lo, hi, STEEL, 0.003)
        finish(K, 30)
    return make


for _k, _t in (("a", "river"), ("b", "loom"), ("c", "kites over roofs"), ("d", "number patterns")):
    piece(f"kit.metro.tile_mural_{_k}", pivot="bottom centre on the wall plane, looks toward -Y; fits kit.metro.track_bay_600 at mural_bottom_cm", theme=_t)(mural(_k))
