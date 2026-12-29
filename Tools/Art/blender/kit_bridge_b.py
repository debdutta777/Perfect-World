"""Howrah Bridge below and beside the deck: cross girders, piers, anchorages, trestles, two optional parts, and the one-piece far version.

Sources, estimates and the layout are in kit_bridge_lib.py. The street-level pieces are in kit_bridge_deck.py, registered through this file.
fence_* and wind_frame are optional: no page confirms them, so the placement list leaves them out."""
import math

import numpy as np

from kit_bridge import FRAME_LEVELS, MEMBERS, NODES, arms, half_x, tower_frame
from kit_bridge_lib import (AGED, BAY, DEPTH, FOOT_OUT, FT, INNER, KERB, PAINT, PANELS, RAIL, STONE, T, WIDTH, X_ANCHOR, X_TOWER, Z_CHORD,
                            Z_MONOLITH, Z_TOP, Bulk, bays, gusset_shape, member, node_x, road_z, strut, sway)
from kit_bridge_deck import FASCIA_Y, FENCE_Y, FOOT_TOP, GUARD_Y, POST_X, RAIL_Y, crown  # noqa: F401  (also registers the street-level pieces)
from pwkit import piece

def fence_piece(p, length):
    """The newer security fence outside the parapet: tall flat pales on two rails, a few of them bent. Optional."""
    k, z0 = Bulk(p), FOOT_TOP
    m = round(length / 0.17)
    xs = (np.arange(m) + 0.5) * length / m
    bent = k.rng.random(m) < 0.05
    k.boxes([(x, 0, z0 + 1.20) for x in xs[~bent]], (0.0125, 0.004, 1.18), "bridge_wire", chamfer=0.002)
    for x in xs[bent]:
        pts = [(x + 0.05 * math.sin(math.pi * t), -0.04 * math.sin(math.pi * t), z0 + 0.02 + 2.36 * t) for t in np.linspace(0, 1, 7)]
        for a, b in zip(pts, pts[1:]):
            k.bar(a, b, 0.025, 0.008, "bridge_wire", up=(0, 1, 0), chamfer=0.002)
    for z in (0.35, 1.95):
        k.boxes((length / 2, -0.022, z0 + z), (length / 2, 0.018, 0.022), AGED)
    for i in range(4):
        x = length * (i + 0.5) / 4
        k.boxes((x, -0.07, z0 + 1.25), (0.03, 0.03, 1.26), AGED, chamfer=0.006)
    k.flush()


for _b, _len in BAY.items():
    @piece(f"kit.bridge.fence_{_b}", replaces="new", optional=True, length_cm=round(_len * 100, 1), pivot="bay start, fence line, road level, outside is +Y")
    def _(p, length=_len):
        fence_piece(p, length)


@piece("kit.bridge.cross_girder", replaces="new", pivot="station, mid-road, kerb-line road level")
def _(p):
    """The plate girder under each hanger pair, tapering to the footway edges; a pin plate where each hanger comes through."""
    k, e, top = Bulk(p), FOOT_OUT - 0.10, -0.42
    k.plate([(-e, top), (e, top), (e, -1.18), (KERB + 1.6, -1.50), (KERB - 1.2, -2.10), (-KERB + 1.2, -2.10), (-KERB - 1.6, -1.50), (-e, -1.18)], (0, 0, 0), (0, 1, 0), (0, 0, 1), 0.020)
    k.boxes((0, 0, top - 0.012), (0.23, e, 0.012))
    low = [(-e, -1.18), (-KERB - 1.6, -1.50), (-KERB + 1.2, -2.10), (KERB - 1.2, -2.10), (KERB + 1.6, -1.50), (e, -1.18)]
    for (ya, za), (yb, zb) in zip(low, low[1:]):
        k.bar((0, ya, za - 0.012), (0, yb, zb - 0.012), 0.46, 0.024)
    under = lambda y: np.interp(abs(y), [KERB - 1.2, KERB + 1.6, e], [-2.10, -1.50, -1.18])
    for y in np.linspace(-e + 0.3, e - 0.3, 25):
        z = under(y)
        for q in (-1, 1):
            k.boxes((q * 0.065, y, (top + z) / 2 - 0.01), (0.055, 0.007, (top - z) / 2 - 0.04), chamfer=0.003)
            k.rivets([(q * 0.010, y + 0.05, a) for a in np.arange(z + 0.15, top - 0.1, 0.17)], (q, 0, 0), 0.018)
    ys = np.arange(-e + 0.1, e, 0.16)
    for q in (-1, 1):
        k.rivets([(q * 0.010, y, top - 0.09) for y in ys] + [(q * 0.010, y, under(y) + 0.09) for y in ys], (q, 0, 0), 0.018)
        for s in (-1, 1):
            k.boxes((q * 0.335, s * T, -1.13), (0.016, 0.50, 0.50))
            p.cylinder((q * 0.34, s * T, -1.15), (q * 0.42, s * T, -1.15), 0.13, AGED, sides=28, bevel=0.012)
    k.flush()


# ------------------------------------------------------------------ supports
def by_level(water):
    """Stone by height: dry above the splash, damp at high water, a green tide band about a metre and a half deep, silt below it."""
    def pick(z, g):
        z = z - water + g.uniform(-0.18, 0.18)
        return ("bridge_stone" if g.random() < 0.6 else "bridge_stone_pale") if z > 0.72 else "bridge_stone_damp" if z > -0.15 else "bridge_stone_tide" if z > -1.7 else "bridge_stone_silt"
    return pick


def ashlar(k, x, y, z0, z1, batter=0.0, course=0.62, block=1.35, core=True, stone=None):
    """A stone block faced in courses of uneven height; some corners are knocked off. x, y are half sizes at the top; the face leans out
    by 'batter' per metre downwards. stone(z, rng) names the slot of a block at height z."""
    g = k.rng
    stone = stone or (lambda z, g: STONE)
    n = max(1, round((z1 - z0) / course))
    cut = np.concatenate([[z0], z0 + (z1 - z0) * np.cumsum(g.uniform(0.8, 1.2, n))]) if n > 1 else np.array([z0, z1])
    cut[1:] = z0 + (cut[1:] - z0) * (z1 - z0) / (cut[-1] - z0)
    for i in range(n):
        z, h = (cut[i] + cut[i + 1]) / 2, cut[i + 1] - cut[i]
        hx, hy = x + batter * (z1 - z), y + batter * (z1 - z)
        for along, half, off in ((0, hx, hy), (1, hy, hx)):
            m = max(1, round(2 * half / block)); w = 2 * half / m
            u = -half + w * (np.arange(m + 1) if i % 2 else np.arange(m) + 0.5)
            hw = np.where((u < -half + 0.01) | (u > half - 0.01), w / 4, w / 2)
            u = np.clip(u, -half + w / 4, half - w / 4) if i % 2 else u
            for s in (-1, 1):
                rough = g.random(len(u)) ** 5   # few blocks are badly worn
                for a, b, q in zip(u, hw, rough):
                    d = s * (off - 0.20 - 0.022 * q + g.uniform(-0.006, 0.004))
                    c, e = (a, d, z), (b - 0.005, 0.20, h / 2 - 0.005 - 0.006 * q)
                    k.boxes(c if along == 0 else (d, a, z), e if along == 0 else (0.20, b - 0.005, e[2]), stone(z, g), chamfer=np.array([0.014 + 0.060 * q]))
    if core:
        k.boxes((0, 0, (z0 + z1) / 2 - 0.02), (x - 0.03, y - 0.03, (z1 - z0) / 2 - 0.02), "bridge_stone_damp")


def stained(k, x, y, z, u, down, width, long, count):
    """Rust run-off: thin tapering streaks that start along an edge at (x, y, z), spread along u, and fall along 'down'."""
    for _ in range(count):
        t, w, n = k.rng.uniform(-width, width), k.rng.uniform(0.010, 0.045), long * k.rng.uniform(0.35, 1.0)
        o = np.array((x, y, z)) + np.asarray(u, float) * t
        k.plate([(-w, 0), (-w * 0.7, -n * 0.5), (-w * 0.2, -n), (w * 0.25, -n * 0.97), (w * 0.6, -n * 0.55), (w, 0)], o, u, -np.asarray(down, float), 0.003, "bridge_rust_run", 0.001)


@piece("kit.bridge.tower_base", replaces="new", pivot="top of the monolith (post seats), mid-road")
def _(p):
    """The main pier under one tower: the 55.31 x 24.8 m monolith head in coursed stone with its tide bands, a paved top, two stepped post seats,
    an iron ladder and timber fenders. High water is 2.4 m below the pivot. Local -X is the river side."""
    k, water = Bulk(p), -Z_MONOLITH
    ashlar(k, 12.40 - 0.35, 27.655 - 0.35, -8.4, -2.0, batter=0.055, course=0.80, block=1.9, stone=by_level(water))
    g = k.rng
    ys = np.concatenate([[-27.5], -27.5 + 55.0 * np.cumsum(g.uniform(0.75, 1.25, 26)) / 26]); ys[1:] = -27.5 + (ys[1:] + 27.5) * 55.0 / (ys[-1] + 27.5)
    for a, b in zip(ys, ys[1:]):   # paving in courses of uneven width, broken joints, so nothing repeats across the top
        n = int(g.integers(8, 13)); xs = np.concatenate([[0], np.cumsum(g.uniform(0.7, 1.3, n))]); xs = -12.25 + 24.5 * xs / xs[-1]
        for c, d in zip(xs, xs[1:]):
            q = g.random() ** 6
            mat = ("bridge_stone", "bridge_stone_pale", "bridge_stone_damp")[int(np.searchsorted((0.46, 0.84), g.random()))]
            k.boxes(((c + d) / 2, (a + b) / 2, -1.80 + g.uniform(-0.012, 0.0) - 0.02 * q), ((d - c) / 2 - 0.006, (b - a) / 2 - 0.006, 0.21), mat, chamfer=np.array([0.022 + 0.05 * q]))
    seats = Bulk(p)
    for s in (-1, 1):
        before = len(seats.verts)
        pale = lambda z, g: "bridge_stone" if g.random() < 0.6 else "bridge_stone_pale"
        ashlar(seats, 4.10, 3.30, -1.60, -0.55, batter=0.03, course=0.52, block=1.2, stone=pale)
        seats.boxes((0, 0, -0.50), (4.25, 3.45, 0.09), "bridge_stone_pale", chamfer=0.03)
        seats.boxes((0, 0, -0.205), (3.35, 2.25, 0.205), STONE, chamfer=0.05)
        seats.boxes((0, 0, 0.012), (3.02, 1.92, 0.040), "bridge_concrete", chamfer=0.030)   # grout bed the shoe is set in
        for q in (-1, 1):   # rust washed off the shoe
            stained(seats, 0, q * 2.2525, -0.045, (1, 0, 0), (0, 0, -1), 2.7, 0.34, 26)
            stained(seats, q * 3.3525, 0, -0.045, (0, 1, 0), (0, 0, -1), 1.7, 0.34, 16)
            stained(seats, 0, q * 3.4525, -0.44, (1, 0, 0), (0, 0, -1), 2.6, 0.14, 9)
        for i in range(before, len(seats.verts)):
            seats.verts[i] = seats.verts[i] + np.array((0, s * T, 0))
    for y in (-26.5, 26.5):  # mooring bollards near the river edges, bolted down
        for x in (-8, 0, 8):
            p.lathe([(0.0, -1.10), (0.20, -1.12), (0.26, -1.20), (0.24, -1.28), (0.16, -1.34), (0.16, -1.52), (0.27, -1.59), (0.27, -1.60)][::-1], "bridge_iron_worn", sides=24, origin=(x, y, 0))
            k.boxes((x, y, -1.586), (0.36, 0.36, 0.012), "bridge_iron_worn")
            k.rivets([(x + a, y + b, -1.574) for a in (-0.3, 0.3) for b in (-0.3, 0.3)], (0, 0, 1), 0.026, "steel_bare", fine=True)
    lean = lambda z: 0.055 * (-2.0 - z)
    for y in (-19.0, 4.0):   # ladders down the river face
        for q in (-0.22, 0.22):
            k.bar((-12.44 - lean(-7.4), y + q, -7.4), (-12.44, y + q, -0.75), 0.012, 0.065, "bridge_iron_worn", up=(1, 0, 0))
            p.tube([(-12.44, y + q, -0.80), (-12.40, y + q, -0.66), (-12.25, y + q, -0.60), (-12.02, y + q, -0.70), (-11.98, y + q, -1.60)], 0.020, "bridge_iron_worn", sides=10)
        k.boxes([(-12.44 - lean(z), y, z) for z in np.arange(-7.2, -1.7, 0.30)], (0.011, 0.215, 0.011), "bridge_iron_worn", chamfer=0.003)
        k.boxes([(-12.33 - lean(z), y + q, z) for z in np.arange(-6.9, -2.2, 1.5) for q in (-0.22, 0.22)], (0.11, 0.008, 0.025), "bridge_iron_worn", chamfer=0.003)
    posts = [(-12.60, y, 1, 0) for y in (-25.5, -22.0, -15.5, -12.0, -8.0, -4.0, 0.5, 7.5, 11.5, 15.5, 19.5, 23.5)] + [(x, q * 27.86, 0, q) for x in (-10.5, -5.0, 5.0) for q in (-1, 1)]
    for x, y, river, q in posts:   # greenheart fenders, spiked to walings, their heads bruised by boats
        top = -1.42 + g.uniform(-0.12, 0.10)
        a = lean(-7.6)
        rot = (0, math.degrees(math.atan(0.055)), 0) if river else (q * math.degrees(math.atan(0.055)), 0, 0)
        mat = "bridge_timber"
        lo, hi = (x - 0.14, y - 0.14, -2.9), (x + 0.14, y + 0.14, top)
        p.box(lo, hi, mat, bevel=0.030, segments=2, grain="z", rot=rot, pivot=(x, y, -2.0), jitter=0.012, cuts=2)
        p.box((x - 0.141, y - 0.141, -7.6), (x + 0.141, y + 0.141, -2.9), "bridge_timber_wet", bevel=0.030, segments=2, grain="z", rot=rot, pivot=(x, y, -2.0))
        for z in (-1.8, -2.7):
            c = (x - 0.14 - lean(z), y, z) if river else (x, y + q * (0.14 + lean(z)), z)
            d = (c[0] - 0.02, c[1], z) if river else (x, c[1] + q * 0.02, z)
            p.cylinder(c, d, 0.034, "bridge_iron_worn", sides=6, bevel=0.004)
    k.flush(); seats.flush()


@piece("kit.bridge.anchorage", replaces="new", pivot="lower chord line above the end post, mid-road")
def _(p):
    """The landward end of the trusses: two laced legs down to stone blocks on the anchor caissons, tied by a beam."""
    k = Bulk(p)
    foot = Z_MONOLITH - Z_CHORD
    for s in (-1, 1):
        member(k, (0, s * T, -0.60), (0, s * T, foot + 0.16), 1.35, 0.72, step=0.62, pitch=0.16, fine=True, wide=0.11)
        k.boxes((0, s * T, foot + 0.08), (1.10, 0.75, 0.07), AGED, chamfer=0.01)
        k.boxes((0, s * T, foot + 0.20), (0.90, 0.60, 0.05), AGED, chamfer=0.01)
        for q in (-1, 1):
            k.plate([(-1.25, -0.64), (1.25, -0.64), (1.25, -1.0), (0.70, -2.5), (-0.70, -2.5), (-1.25, -1.0)], (0, s * T + q * 0.392, 0), (1, 0, 0), (0, 0, 1), 0.020)
            k.rivets([(a * (0.62 + 0.5 * (z + 2.4) / 1.6), s * T + q * 0.402, z) for a in np.linspace(-1, 1, 7) for z in np.arange(-2.35, -0.7, 0.18)], (0, q, 0), 0.019, fine=True)
            for x in (-0.55, 0, 0.55):
                k.plate([(0, 0), (0.30, 0), (0.30, 0.12), (0.05, 0.80), (0, 0.80)], (x, s * T + q * 0.374, foot + 0.25), (0, q, 0), (0, 0, 1), 0.022, AGED)
        for x in (-0.95, 0.95):
            for y in (-0.6, 0.6):
                p.cylinder((x, s * T + y, foot + 0.15), (x, s * T + y, foot + 0.30), 0.05, "steel_bare", sides=6, bevel=0.004)
        q = Bulk(p)
        ashlar(q, 2.5, 1.75, foot - 6.2, foot - 0.32, batter=0.05, course=0.65, block=1.25, stone=by_level(-Z_CHORD))
        q.boxes((0, 0, foot - 0.16), (2.65, 1.90, 0.16), STONE, chamfer=0.04)
        q.boxes((0, 0, foot + 0.005), (1.24, 0.89, 0.030), "bridge_concrete", chamfer=0.022)
        for i in range(len(q.verts)):
            q.verts[i] = q.verts[i] + np.array((0, s * T, 0))
        q.flush()
    k.boxes((0, 0, foot - 4.6), (1.1, T - 1.6, 0.8), "concrete_stained", chamfer=0.05)
    k.flush()


@piece("kit.bridge.wind_frame", replaces="new", optional=True, pivot="lower chord line at the end post, mid-road")
def _(p):
    """A braced A-frame on the centre line that holds the truss ends against wind. OPTIONAL and unconfirmed: size and form are guesses."""
    k, foot = Bulk(p), road_z(X_ANCHOR) - Z_CHORD
    for x in (-1.6, 1.6):
        for s in (-1, 1):
            strut(k, (x, s * 0.45, -0.45), (x, s * 2.05, foot + 0.55), 0.62, 0.50, up=(0, 1, 0), step=0.6, rivet=True)
        for z in (-5.2, -9.6):
            y = 0.45 + 1.60 * (z + 0.45) / (foot + 1.0)
            strut(k, (x, -y + 0.2, z), (x, y - 0.2, z), 0.36, 0.34, step=0.42)
    for s in (-1, 1):
        for a, b in ((-1.0, -5.0), (-5.4, -9.4)):
            ya, yb = (0.45 + 1.60 * (z + 0.45) / (foot + 1.0) for z in (a, b))
            strut(k, (-1.4, s * ya, a), (1.4, s * yb, b), 0.30, 0.24, step=0.42)
    k.boxes((0, 0, -0.38), (2.1, 0.85, 0.16)); k.boxes((0, 0, foot + 0.28), (2.6, 2.60, 0.50), STONE, chamfer=0.06)
    k.rivets([(x, s * 0.85, z) for x in np.linspace(-1.95, 1.95, 16) for z in (-0.46, -0.30) for s in (1,)], (0, 1, 0), 0.019)
    k.rivets([(x, -0.85, z) for x in np.linspace(-1.95, 1.95, 16) for z in (-0.46, -0.30)], (0, -1, 0), 0.019)
    for i in range(12):  # warning blocks round the island edge
        y = -2.4 + i * 4.8 / 11
        for x in (-2.605, 2.605):
            k.boxes((x, y, foot + 0.55), (0.012, 0.19, 0.12), "bridge_road_paint" if i % 2 else "rubber")
    k.flush()


@piece("kit.bridge.trestle", replaces="new", pivot="station, mid-road, kerb-line road level")
def _(p):
    """Ground support of the road beyond the towers: five round columns under a cap beam. The feet go 2 m into the bank."""
    k = Bulk(p)
    k.boxes((0, 0, -2.48), (0.62, 13.6, 0.35), "concrete_stained", chamfer=0.03)
    for y in (-11.6, -5.8, 0, 5.8, 11.6):
        p.cylinder((0, y, -7.0), (0, y, -2.80), 0.50, "concrete_stained", sides=36, bevel=0.0)
        k.boxes((0, y, -2.115), (0.30, 0.34, 0.022), "rubber")
    k.flush()


def x_brace_piece(p, length, drop):
    """Longitudinal sway bracing between two hangers under the lower chord, seen in three bays each half of the bridge."""
    k = Bulk(p)
    a, b = (0.45, 0, -0.75), (length - 0.45, 0, -drop + 1.1)
    c, d = (0.45, 0, -drop + 1.1), (length - 0.45, 0, -0.75)
    m = tuple((np.array(a) + np.array(b)) / 2)
    side = (0, 1, 0)
    member(k, a, b, 0.42, 0.40, side, step=0.5, pitch=0.2, fine=True)
    member(k, c, m, 0.42, 0.40, side, (0, 0.24), step=0.5, pitch=0.2, fine=True)
    member(k, m, d, 0.42, 0.40, side, (0.24, 0), step=0.5, pitch=0.2, fine=True)
    for q in (-1, 1):
        k.plate([(-0.7, -0.3), (-0.4, -0.5), (0.4, -0.5), (0.7, -0.3), (0.7, 0.3), (0.4, 0.5), (-0.4, 0.5), (-0.7, 0.3)], (m[0], q * 0.226, m[2]), (1, 0, 0), (0, 0, 1), 0.016)
        k.rivets([(m[0] + u, q * 0.234, m[2] + v) for u in (-0.5, -0.25, 0, 0.25, 0.5) for v in (-0.32, 0, 0.32)], (0, q, 0), 0.018, fine=True)
    k.flush()


@piece("kit.bridge.hanger_brace_c", replaces="new", pivot="lower chord line, bay start, truss plane")
def _(p):
    x_brace_piece(p, BAY["c"], Z_CHORD - road_z(X_TOWER - 168 * FT))


@piece("kit.bridge.hanger_brace_s", replaces="new", pivot="lower chord line, bay start, truss plane")
def _(p):
    x_brace_piece(p, BAY["s"], Z_CHORD - road_z(6.0))


# ------------------------------------------------------------------ the far version
FAR, FAR_FAT, FAR_BRACE = "bridge_far_steel", 1.12, 1.10


@piece("kit.bridge.far", replaces="new", pivot="mid-river, mid-road, high water", use="beyond about 600 m, instead of every other piece")
def _(p):
    """The whole bridge as one light mesh with the same outline: solid bars as wide as the laced members look from afar, in the average tone of the near pieces."""
    k = Bulk(p)
    bar = lambda a, b, w, h, m=FAR, up=(0, 0, 1): k.bar(a, b, w, h, m, up=up, plain=True)
    box = lambda c, h, m=FAR: k.boxes(c, h, m, plain=True)
    zm = Z_MONOLITH
    for e in (-1, 1):
        for s in (-1, 1):
            for a, b, kind, own in MEMBERS:
                if own == "mid" and e < 0:
                    continue
                slim = FAR_FAT
                bar((e * NODES[a][0], s * T, Z_CHORD + NODES[a][1]), (e * NODES[b][0], s * T, Z_CHORD + NODES[b][1]), WIDTH[kind] * slim, DEPTH[kind] * slim, up=(0.001, 0, 1))
            for n, (x, z) in NODES.items():   # node plates with the outline of the near ones
                if x > 0.1 or e > 0:
                    shape, _, _ = gusset_shape(arms(n), {"B": 2.35, "T": 2.0}.get(n, 1.0))
                    k.plate([(a * 1.12, b * 1.12) for a, b in shape], (e * x, s * T, Z_CHORD + z), (e, 0, 0), (0, 0, 1), 0.997, FAR)
            for z0, z1 in zip(np.linspace(0, Z_TOP - zm, 5), np.linspace(0, Z_TOP - zm, 5)[1:]):
                box((e * X_TOWER, s * T, zm + (z0 + z1) / 2), (half_x((z0 + z1) / 2), 0.75, (z1 - z0) / 2))
            bar((e * X_ANCHOR, s * T, Z_CHORD), (e * X_ANCHOR, s * T, zm), 0.7, 1.2)
            box((e * X_ANCHOR, s * T, zm - 3.1), (2.7, 1.95, 3.1), STONE)
            box((e * X_TOWER, s * T, zm - 0.8), (4.2, 3.4, 0.8), STONE)
        box((e * X_TOWER, 0, zm - 5.0), (12.4, 27.65, 3.4), STONE)
        for (ya, za), (yb, zb), h, w in tower_frame():
            if h > 0.4:
                bar((e * X_TOWER, ya, zm + za), (e * X_TOWER, yb, zm + zb), w * FAR_BRACE, h * FAR_BRACE)
        for pid in PANELS:
            x, h = node_x(pid), NODES[f"{pid}t"][1]
            if pid == "s4" and e < 0:
                continue
            for (ya, za), (yb, zb), d, w, _part in sway(h, NODES.get(f"{pid}m", (0, None))[1]):
                bar((e * x, ya, Z_CHORD + za), (e * x, yb, Z_CHORD + zb), w * FAR_BRACE, d * FAR_BRACE)
        for pid in PANELS:
            x0 = node_x(INNER[pid]); h0 = NODES["T"][1] if INNER[pid] == "tower" else NODES[INNER[pid] + "t"][1]
            for s in (-1, 1):
                bar((e * x0, -s * T, Z_CHORD + h0), (e * node_x(pid), s * T, Z_CHORD + NODES[f"{pid}t"][1]), 0.44, 0.44)
        for i, (x, length, kind, pid) in enumerate(bays()):
            a, b = np.array((e * x, 0, road_z(x))), np.array((e * (x + length), 0, road_z(x + length)))
            up = np.array((0, 0, 1.0))
            bar(a + up * 0.0, b + up * 0.0, 2 * KERB, 0.36, "bridge_road")
            for s in (-1, 1):
                q = np.array((0, s * (KERB + FOOT_OUT) / 2, 0.05))
                bar(a + q, b + q, FOOT_OUT - KERB, 0.30, "footpath")
                q = np.array((0, s * FASCIA_Y, -0.50)); bar(a + q, b + q, 0.12, 1.40)
                q = np.array((0, s * RAIL_Y, 0.62)); bar(a + q, b + q, 0.05, 0.24, RAIL)
                q = np.array((0, s * RAIL_Y, 1.20)); bar(a + q, b + q, 0.09, 0.10, RAIL)
                m = (a + b) / 2 + np.array((0, s * RAIL_Y, 0))
                if i % 2 == 0:
                    bar(m + up * 0.2, m + up * 4.0, 0.09, 0.09, AGED); box(m + up * 4.2, (0.20, 0.20, 0.18), "bridge_lamp")
                bar((e * x, -s * T, Z_CHORD), (e * (x + length), 0, Z_CHORD), 0.52, 0.66)
            box((a + b) / 2 - up * 0.75, (length / 2, 9.4, 0.35))
            if x > X_TOWER - 1:
                box((e * x, 0, road_z(x) - 2.4), (0.6, 13.5, 0.4), "concrete_stained")
                for y in (-11.6, 0, 11.6):
                    bar((e * x, y, road_z(x) - 2.8), (e * x, y, road_z(x) - 7), 0.9, 0.9, "concrete_stained")
        for x in sorted({b[0] for b in bays()} | {X_ANCHOR}):
            if x < 0.01 and e < 0:
                continue
            bar((e * x, -T, Z_CHORD), (e * x, T, Z_CHORD), 0.55, 0.72)
            if x < X_TOWER - 1:
                box((e * x, 0, road_z(x) - 1.3), (0.2, 13.5, 0.8))
                for s in (-1, 1):
                    bar((e * x, s * T, Z_CHORD), (e * x, s * T, road_z(x) - 1), 0.78, 0.70)
                    k.plate([(-0.80, -0.55), (0.80, -0.55), (0.80, -0.80), (0.33, -2.05), (-0.33, -2.05), (-0.80, -0.80)], (e * x, s * T, Z_CHORD), (1, 0, 0), (0, 0, 1), 0.79, FAR)
                    box((e * x, s * T, road_z(x) + 0.2), (0.5, 0.55, 0.2), "bridge_casing_maroon")
    ends = [(e * a, e * b) for e in (-1, 1) for a, b in ((0.0, BAY["s"]), (X_TOWER - 168 * FT, X_TOWER - 168 * FT - BAY["c"]))]
    for x0, x1 in ends:   # crossed bracing between hangers
        for s in (-1, 1):
            for a, b in ((x0, x1), (x1, x0)):
                bar((a, s * T, Z_CHORD - 0.75), (b, s * T, road_z(b) + 1.1), 0.40, 0.42)
    k.flush(weighted=False)
