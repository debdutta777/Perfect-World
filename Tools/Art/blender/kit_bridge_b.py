"""Howrah Bridge deck, parapets, lamps, supports and the one-piece far version.

Sources, estimates and the layout are in kit_bridge_lib.py. Deck, rail, fence and guard pieces come in four bay lengths:
c = 42 ft, d = 36 ft (cantilever arms), s = 35.25 ft (suspended span), a = 40.625 ft (over the anchor arms).
Pivot of deck_*, guard_*, rail_*, fence_*: start of the bay at the height of the road beside the kerb, mid-road (deck) or on their own line;
they run along +X. Lay each on the chord between two stations: the road climbs 1 in 40.
"""
import math

import numpy as np

from kit_bridge import FRAME_LEVELS, MEMBERS, NODES, half_x, tower_frame
from kit_bridge_lib import (AGED, BAY, DEPTH, FOOT_OUT, FT, INNER, KERB, PAINT, PANELS, RAIL, STONE, T, WIDTH, X_ANCHOR, X_TOWER, Z_CHORD,
                            Z_MONOLITH, Z_TOP, Bulk, bays, member, node_x, road_z, strut, sway)
from pwkit import piece

CROWN = KERB / 48
crown = lambda y: CROWN * (1 - abs(y) / KERB)
RAIL_Y, FENCE_Y, GUARD_Y, FASCIA_Y = FOOT_OUT - 0.42, FOOT_OUT - 0.16, KERB + 0.42, FOOT_OUT - 0.04
FOOT_TOP = 0.20


def i_beam(k, x0, x1, y, top, depth, flange, mat=PAINT):
    m, h = (x0 + x1) / 2, (x1 - x0) / 2
    k.boxes((m, y, top - 0.011), (h, flange / 2, 0.011), mat)
    k.boxes((m, y, top - depth + 0.011), (h, flange / 2, 0.011), mat)
    k.boxes((m, y, top - depth / 2), (h, 0.007, depth / 2 - 0.021), mat)


def deck_piece(p, length):
    """One bay of road and both footways: asphalt on a slab over pressed-steel troughing, six stringers, kerbs, slabs, fascia girders."""
    k, x1 = Bulk(p), length - 0.003
    ys = np.linspace(-KERB, KERB, 13)
    top = [(y, crown(y)) for y in ys]
    p.extrude(top + [(KERB, -0.05), (0, CROWN - 0.05), (-KERB, -0.05)], x1, "asphalt", plane="yz", bevel=0.0)
    p.extrude([(-KERB + 0.01, -0.052), (0, CROWN - 0.052), (KERB - 0.01, -0.052), (KERB - 0.01, -0.21), (-KERB + 0.01, -0.21)], x1, "concrete", plane="yz", bevel=0.0)
    n = round(length / 0.80)  # troughing
    s = x1 / n
    zig = []
    for i in range(n):
        zig += [(i * s, -0.212), (i * s + s * 0.32, -0.212), (i * s + s * 0.46, -0.352), (i * s + s * 0.86, -0.352)]
    zig = [(x + 0.002, z) for x, z in zig] + [(x1, -0.212)]
    p.move(p.extrude(zig + [(x, z - 0.012) for x, z in reversed(zig)], 2 * KERB - 0.1, PAINT, plane="xz", at=-KERB + 0.05, bevel=0.0), (0, 0, 0))
    for y in (-9.4, -5.65, -1.9, 1.9, 5.65, 9.4):
        i_beam(k, 0.02, x1 - 0.02, y, -0.368, 0.74, 0.26)
        xs = np.arange(0.4, x1 - 0.2, 0.32)
        for q in (-1, 1):
            k.rivets([(x, y + q * 0.007, z) for x in xs for z in (-0.44, -1.04)], (0, q, 0), 0.017)
    # lane paint: a double centre line and dashes for three lanes each way, thin and a little broken
    wear = lambda: 1 - 0.10 * p.rng.random()
    tilt = lambda y: np.array([[1, 0, 0], [0, 1, math.copysign(1 / 48, y)], [0, -math.copysign(1 / 48, y), 1]])
    paint = "bridge_road_paint"
    for y in (-0.11, 0.11):
        k.boxes((x1 / 2, y, crown(y) + 0.0012), (x1 / 2 - 0.004, 0.05, 0.0018), paint, tilt(y), chamfer=0.001)
    for y in (-7.21, -3.61, 3.61, 7.21):
        cells = 2
        for i in range(cells):
            a = x1 * (i + 0.28) / cells
            k.boxes((a + 1.35, y, crown(y) + 0.0012), (1.35 * wear(), 0.05, 0.0018), paint, tilt(y), chamfer=0.001)
    for s in (-1, 1):
        y = s * (KERB - 0.28)
        k.boxes((x1 / 2, y, crown(y) + 0.0012), (x1 / 2 - 0.004, 0.05, 0.0018), paint, tilt(y), chamfer=0.001)
        # kerb stones, then the strip the hangers stand in, then two rows of footway slabs
        m = max(2, round(length / 0.92)); w = x1 / m
        k.boxes([(w * (i + 0.5), s * (KERB + 0.10), FOOT_TOP / 2 - 0.045 + p.rng.uniform(-0.003, 0.003)) for i in range(m)], (w / 2 - 0.003, 0.098, FOOT_TOP / 2 + 0.05), STONE, chamfer=0.016)
        k.boxes((x1 / 2, s * (KERB + 0.76), 0.075), (x1 / 2, 0.555, 0.118), "concrete", chamfer=0.006)
        m = round(length / 1.35); w = x1 / m
        inner, outer = KERB + 1.32, FOOT_OUT - 0.10
        for r in range(2):
            a, b = inner + (outer - inner) * r / 2, inner + (outer - inner) * (r + 1) / 2
            for i in range(m):
                k.boxes((w * (i + 0.5), s * (a + b) / 2, FOOT_TOP - 0.055 + p.rng.uniform(-0.003, 0.002)), (w / 2 - 0.004, (b - a) / 2 - 0.004, 0.05), "footpath", chamfer=0.007)
        k.boxes((x1 / 2, s * (KERB + 2.95), 0.03), (x1 / 2, 1.62, 0.06), "concrete")
        for y in (KERB + 1.9, KERB + 3.3):
            i_beam(k, 0.02, x1 - 0.02, s * y, -0.033, 0.36, 0.18)
        # fascia girder: web, flange angles, stiffeners, rivets close enough to read from a ferry
        y = FASCIA_Y
        k.boxes((x1 / 2, s * y, -0.50), (x1 / 2, 0.010, 0.70))
        for z in (0.185, -1.185):
            k.boxes((x1 / 2, s * (y - 0.055), z), (x1 / 2, 0.10, 0.012))
            q = math.copysign(0.075, z)
            k.boxes((x1 / 2, s * (y + 0.016), z - q), (x1 / 2, 0.006, 0.075), chamfer=0.003)
            xs = np.arange(0.08, x1, 0.16)
            k.rivets([(x, s * (y + 0.022), z - q) for x in xs], (0, s, 0), 0.018)
        for i in range(6):
            x = x1 * (i + 0.5) / 6
            k.boxes((x, s * (y + 0.016), -0.50), (0.075, 0.006, 0.53), chamfer=0.003)
            k.boxes((x, s * (y + 0.060), -0.50), (0.006, 0.040, 0.53), chamfer=0.003)
            k.rivets([(x - 0.04, s * (y + 0.022), z) for z in np.arange(-0.95, 0.0, 0.15)], (0, s, 0), 0.018)
        p.cylinder((0.0, s * (y - 0.45), -0.62), (x1, s * (y - 0.45), -0.62), 0.11, AGED, sides=20, bevel=0.0)
        for f in (0.25, 0.75):
            k.boxes((x1 * f, s * (y - 0.24), -0.76), (0.03, 0.24, 0.02), AGED)
        for f in (0.17, 0.67):  # scupper grating beside the kerb
            k.boxes([(x1 * f + i * 0.045, s * (KERB - 0.13), crown(KERB - 0.13) + 0.003) for i in range(10)], (0.012, 0.11, 0.006), "iron_dark", chamfer=0.002)
    k.flush()


def rail_piece(p, length):
    """The parapet: stout posts, a round top rail and close uprights in rust-brown paint. Two uprights are bent."""
    k, n = Bulk(p), 5
    w, z0 = length / n, FOOT_TOP - 0.01
    for i in range(n):
        x = w * (i + 0.5)
        k.boxes((x, 0, z0 + 0.55), (0.055, 0.055, 0.55), RAIL, chamfer=0.012)
        k.boxes((x, 0, z0 + 1.125), (0.075, 0.075, 0.025), RAIL, chamfer=0.012)
        k.boxes((x, 0, z0 + 0.015), (0.13, 0.11, 0.016), RAIL, chamfer=0.005)
        k.rivets([(x + a, b, z0 + 0.031) for a in (-0.1, 0.1) for b in (-0.08, 0.08)], (0, 0, 1), 0.016, RAIL, fine=True)
    p.cylinder((0, 0, z0 + 1.02), (length, 0, z0 + 1.02), 0.042, RAIL, sides=18, bevel=0.0)
    for z in (0.86, 0.14):
        k.boxes((length / 2, 0, z0 + z), (length / 2, 0.022, 0.012), RAIL)
    m = round(length / 0.135)
    xs = (np.arange(m) + 0.5) * length / m
    bent = {p.rng.randrange(4, m - 4): p.rng.uniform(-0.05, 0.05) for _ in range(2)}
    for i, x in enumerate(xs):
        if min(abs(x - w * (j + 0.5)) for j in range(n)) < 0.07:
            continue
        if i in bent:
            pts = [(x + bent[i] * math.sin(math.pi * t), 0.03 * math.sin(math.pi * t), z0 + 0.14 + 0.72 * t) for t in np.linspace(0, 1, 7)]
            for a, b in zip(pts, pts[1:]):
                k.bar(a, b, 0.018, 0.018, RAIL, up=(0, 1, 0))
        else:
            k.boxes((x, 0, z0 + 0.50), (0.009, 0.009, 0.36), RAIL, chamfer=0.003)
    k.flush()


def fence_piece(p, length):
    """The newer security fence outside the parapet: tall flat pales on two rails, with a coil of wire along the top."""
    k, z0 = Bulk(p), FOOT_TOP
    m = round(length / 0.17)
    xs = (np.arange(m) + 0.5) * length / m
    k.boxes([(x, 0, z0 + 1.20) for x in xs], (0.0125, 0.004, 1.18), "bridge_wire", chamfer=0.002)
    for z in (0.35, 1.95):
        k.boxes((length / 2, -0.022, z0 + z), (length / 2, 0.018, 0.022), AGED)
    for i in range(4):
        x = length * (i + 0.5) / 4
        k.boxes((x, -0.07, z0 + 1.25), (0.03, 0.03, 1.26), AGED, chamfer=0.006)
        k.bar((x, -0.07, z0 + 2.45), (x, 0.06, z0 + 2.86), 0.035, 0.012, AGED, up=(1, 0, 0))
    turns = round(length / 0.30)
    t = np.linspace(0, turns, turns * 20 + 1)
    p.tube([(length * a / turns, 0.21 * math.cos(2 * math.pi * a), z0 + 2.66 + 0.21 * math.sin(2 * math.pi * a)) for a in t], 0.0032, "bridge_wire", sides=4)
    barb = t[::5]
    k.boxes([(length * a / turns, 0.21 * math.cos(2 * math.pi * a), z0 + 2.66 + 0.21 * math.sin(2 * math.pi * a)) for a in barb], (0.018, 0.0012, 0.007), "bridge_wire", chamfer=0.0005)
    k.flush()


def guard_piece(p, length):
    """Guard rail on the kerb between two hangers: round posts with domed caps and three pipes."""
    k = Bulk(p)
    a, b, z0 = 0.62, length - 0.62, FOOT_TOP - 0.012
    n = 6
    for i in range(n):
        x = a + 0.08 + (b - a - 0.16) * i / (n - 1)
        lean = p.rng.uniform(-0.006, 0.006)
        p.cylinder((x, 0, z0), (x + lean, 0, z0 + 1.02), 0.057, "bridge_guard", sides=22, bevel=0.004)
        p.lathe([(0.066, 0), (0.068, 0.02), (0.050, 0.055), (0.0, 0.070)], "bridge_guard", sides=22, origin=(x + lean, 0, z0 + 1.02))
        k.boxes((x, 0, z0 + 0.012), (0.11, 0.11, 0.010), "bridge_guard")
        k.rivets([(x + u, v, z0 + 0.022) for u in (-0.085, 0.085) for v in (-0.085, 0.085)], (0, 0, 1), 0.013, "bridge_guard", fine=True)
    for z in (0.38, 0.65, 0.92):
        p.cylinder((a, 0, z0 + z), (b, 0, z0 + z), 0.024, "bridge_guard", sides=14, bevel=0.003)
    k.flush()


for _b, _len in BAY.items():
    for _name, _fn, _piv in (("deck", deck_piece, "bay start, mid-road, kerb-line road level"), ("rail", rail_piece, "bay start, parapet line, road level"),
                             ("fence", fence_piece, "bay start, fence line, road level, outside is +Y"), ("guard", guard_piece, "bay start, hanger line, road level")):
        @piece(f"kit.bridge.{_name}_{_b}", replaces="new", length_cm=round(_len * 100, 1), pivot=_piv)
        def _(p, fn=_fn, length=_len):
            fn(p, length)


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
            k.boxes((q * 0.335, s * T, -1.15), (0.016, 0.50, 0.55))
            p.cylinder((q * 0.34, s * T, -1.15), (q * 0.42, s * T, -1.15), 0.13, AGED, sides=28, bevel=0.012)
    k.flush()


@piece("kit.bridge.joint", replaces="new", pivot="station, mid-road, kerb-line road level")
def _(p):
    """Expansion joint: interlocking steel fingers across the road, with cover plates on the footways."""
    k, tilt = Bulk(p), 1 / 48
    for s in (-1, 1):
        f = np.array([[1, 0, 0], [0, 1, s * tilt], [0, -s * tilt, 1.0]])
        mid = lambda y: crown(y) + 0.004
        for q in (-1, 1):
            k.boxes((q * 0.29, s * KERB / 2, mid(KERB / 2)), (0.15, KERB / 2 - 0.02, 0.009), "iron_dark", f)
            ys = np.arange(0.12, KERB - 0.1, 0.13) + (0.065 if q > 0 else 0)
            k.boxes([(q * 0.055, s * y, mid(y)) for y in ys], (0.090, 0.024, 0.008), "iron_dark", f)
            ys = np.arange(0.3, KERB - 0.1, 0.42)
            k.rivets([(q * 0.36, s * y, mid(y) + 0.008) for y in ys], (0, 0, 1), 0.02, "iron_dark", fine=True)
        k.boxes((0, s * KERB / 2, crown(KERB / 2) - 0.05), (0.14, KERB / 2, 0.012), "rubber", f)
        k.boxes((0, s * (KERB + 0.76), FOOT_TOP + 0.001), (0.24, 0.54, 0.006), "iron_dark")
        k.boxes((0, s * (KERB + 2.92), FOOT_TOP + 0.005), (0.26, 1.58, 0.007), "iron_dark")
        k.rivets([(q * 0.2, s * y, FOOT_TOP + 0.011) for q in (-1, 1) for y in np.arange(KERB + 1.45, FOOT_OUT - 0.3, 0.38)], (0, 0, 1), 0.016, "iron_dark", fine=True)
    k.flush()


def mend_piece(p, outline, square):
    """A mended patch of road, raised 5 mm. It leans with the crossfall for the +Y half; turn it 180 degrees for the other half."""
    k, a = Bulk(p), 1 / 48
    v = np.array((0, 1, -a)) / math.hypot(1, a)
    k.plate(outline, (0, 0, -0.003), (1, 0, 0), v, 0.016, "bridge_road_mend", 0.004)
    if square:  # tar seal along a saw-cut trench
        lo, hi = np.min(outline, 0), np.max(outline, 0)
        for y in (lo[1], hi[1]):
            k.bar((lo[0], y, -y * a + 0.002), (hi[0], y, -y * a + 0.002), 0.045, 0.012, "rubber", chamfer=0.004)
    k.flush()


@piece("kit.bridge.road_mend_a", replaces="new", pivot="road surface, patch centre")
def _(p):
    mend_piece(p, [(1.15 * math.copysign(abs(math.cos(t)) ** 0.55, math.cos(t)) + 0.12 * math.sin(t), 0.80 * math.copysign(abs(math.sin(t)) ** 0.62, math.sin(t))) for t in np.linspace(0.05, 2 * math.pi + 0.05, 36, endpoint=False)], False)


@piece("kit.bridge.road_mend_b", replaces="new", pivot="road surface, patch centre")
def _(p):
    mend_piece(p, [(-0.42, -1.70), (0.40, -1.70), (0.44, 1.62), (-0.40, 1.66)], True)


@piece("kit.bridge.lamp", replaces="new", pivot="footway surface, post centre")
def _(p):
    """Footway lamp: a cast base, a slim tapered post and a funnel lantern with a flat lid. The lens is its own light-giving slot."""
    for r in ([(0.17, 0), (0.17, 0.05), (0.135, 0.09), (0.125, 0.50), (0.145, 0.54), (0.145, 0.59), (0.085, 0.68), (0.066, 0.80)],):
        p.lathe([(0.0, 0.0)] + r + [(0.045, 3.55), (0.060, 3.57), (0.060, 3.64), (0.034, 3.68), (0.034, 3.80), (0.0, 3.80)], AGED, sides=28)
    p.lathe([(0.0, 3.78), (0.075, 3.79), (0.085, 3.83), (0.215, 4.22), (0.205, 4.225), (0.0, 4.20)], "bridge_lamp", sides=32)
    p.lathe([(0.0, 4.33), (0.09, 4.325), (0.235, 4.275), (0.250, 4.255), (0.250, 4.215), (0.236, 4.212), (0.236, 4.240), (0.0, 4.250)], AGED, sides=32)
    p.lathe([(0.0, 4.40), (0.022, 4.39), (0.030, 4.365), (0.018, 4.335), (0.03, 4.32)], AGED, sides=16)
    for i in range(6):
        a = i * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        p.tube([(0.088 * c, 0.088 * s, 3.82), (0.221 * c, 0.221 * s, 4.225)], 0.0065, AGED, sides=8)
    k = Bulk(p)
    k.boxes((0.130, 0, 0.30), (0.010, 0.055, 0.12), AGED)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        p.cylinder((0.148 * math.cos(a), 0.148 * math.sin(a), 0.045), (0.148 * math.cos(a), 0.148 * math.sin(a), 0.075), 0.014, "steel_bare", sides=6, bevel=0.002)
    k.flush()


# ------------------------------------------------------------------ supports
def ashlar(k, x, y, z0, z1, batter=0.0, course=0.62, block=1.35, core=True):
    """A stone block faced in courses. x, y are half sizes at the top; the face leans out by 'batter' per metre downwards."""
    n = max(1, round((z1 - z0) / course)); h = (z1 - z0) / n
    for i in range(n):
        z = z0 + h * (i + 0.5)
        hx, hy = x + batter * (z1 - z), y + batter * (z1 - z)
        for along, half, off in ((0, hx, hy), (1, hy, hx)):
            m = max(1, round(2 * half / block)); w = 2 * half / m
            u = -half + w * (np.arange(m + 1) if i % 2 else np.arange(m) + 0.5)
            hw = np.where((u < -half + 0.01) | (u > half - 0.01), w / 4, w / 2)
            u = np.clip(u, -half + w / 4, half - w / 4) if i % 2 else u
            for s in (-1, 1):
                d = np.full(len(u), s * (off - 0.20)) + k.rng.uniform(-0.006, 0.006, len(u))
                c = np.stack([u, d, np.full(len(u), z)], 1) if along == 0 else np.stack([d, u, np.full(len(u), z)], 1)
                ha = np.stack([hw - 0.005, np.full(len(u), 0.20), np.full(len(u), h / 2 - 0.005)], 1)
                k.boxes(c, ha if along == 0 else ha[:, [1, 0, 2]], STONE, chamfer=0.018)
    if core:
        k.boxes((0, 0, (z0 + z1) / 2 - 0.02), (x - 0.03, y - 0.03, (z1 - z0) / 2 - 0.02), STONE)


@piece("kit.bridge.tower_base", replaces="new", pivot="top of the monolith (post seats), mid-road")
def _(p):
    """The main pier under one tower: the 55.31 x 24.8 m monolith head in coursed stone, a paved top and two stepped post seats."""
    k = Bulk(p)
    ashlar(k, 12.40 - 0.35, 27.655 - 0.35, -8.4, -2.0, batter=0.055, course=0.80, block=1.9)
    nx, ny = 10, 22  # paving, slab by slab, so no texture repeat shows across the top
    k.boxes([(-12.25 + 24.5 * (i + 0.5) / nx, -27.5 + 55.0 * (j + 0.5) / ny, -1.80 + k.rng.uniform(-0.008, 0.0)) for i in range(nx) for j in range(ny)],
            (12.25 / nx - 0.006, 27.5 / ny - 0.006, 0.21), STONE, chamfer=0.03)
    seats = Bulk(p)
    for s in (-1, 1):
        before = len(seats.verts)
        ashlar(seats, 4.10, 3.30, -1.60, -0.55, batter=0.03, course=0.52, block=1.2)
        seats.boxes((0, 0, -0.50), (4.25, 3.45, 0.09), STONE, chamfer=0.03)
        seats.boxes((0, 0, -0.205), (3.35, 2.25, 0.205), STONE, chamfer=0.05)
        for i in range(before, len(seats.verts)):
            seats.verts[i] = seats.verts[i] + np.array((0, s * T, 0))
    for y in (-27.2, 27.2):  # mooring bollards on the river edges
        for x in (-8, 0, 8):
            p.lathe([(0.0, -1.10), (0.20, -1.12), (0.26, -1.20), (0.24, -1.28), (0.16, -1.34), (0.16, -1.52), (0.27, -1.59), (0.27, -1.62)][::-1], "iron_dark", sides=24, origin=(x, y * 0.975, 0))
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
        ashlar(q, 2.5, 1.75, foot - 6.2, foot - 0.32, batter=0.05, course=0.65, block=1.25)
        q.boxes((0, 0, foot - 0.16), (2.65, 1.90, 0.16), STONE, chamfer=0.04)
        for i in range(len(q.verts)):
            q.verts[i] = q.verts[i] + np.array((0, s * T, 0))
        q.flush()
    k.boxes((0, 0, foot - 4.6), (1.1, T - 1.6, 0.8), "concrete_stained", chamfer=0.05)
    k.flush()


@piece("kit.bridge.wind_frame", replaces="new", optional=True, pivot="lower chord line at the end post, mid-road")
def _(p):
    """A braced A-frame on the centre line that holds the truss ends against wind, standing on a narrow island in the road."""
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
@piece("kit.bridge.far", replaces="new", pivot="mid-river, mid-road, high water", use="beyond about 600 m, instead of every other piece")
def _(p):
    """The whole bridge as one light mesh with the same outline: solid bars for the laced members, slightly thinned to keep the same tone."""
    k = Bulk(p)
    bar = lambda a, b, w, h, m=PAINT, up=(0, 0, 1): k.bar(a, b, w, h, m, up=up, plain=True)
    box = lambda c, h, m=PAINT: k.boxes(c, h, m, plain=True)
    zm = Z_MONOLITH
    for e in (-1, 1):
        for s in (-1, 1):
            for a, b, kind, own in MEMBERS:
                if own == "mid" and e < 0:
                    continue
                slim = 1.0 if kind != "sub" else 0.9
                bar((e * NODES[a][0], s * T, Z_CHORD + NODES[a][1]), (e * NODES[b][0], s * T, Z_CHORD + NODES[b][1]), WIDTH[kind] * slim, DEPTH[kind] * slim, up=(0.001, 0, 1))
            for z0, z1 in zip(np.linspace(0, Z_TOP - zm, 5), np.linspace(0, Z_TOP - zm, 5)[1:]):
                box((e * X_TOWER, s * T, zm + (z0 + z1) / 2), (half_x((z0 + z1) / 2), 0.75, (z1 - z0) / 2))
            bar((e * X_ANCHOR, s * T, Z_CHORD), (e * X_ANCHOR, s * T, zm), 0.7, 1.2)
            box((e * X_ANCHOR, s * T, zm - 3.1), (2.7, 1.95, 3.1), STONE)
            box((e * X_TOWER, s * T, zm - 0.8), (4.2, 3.4, 0.8), STONE)
        box((e * X_TOWER, 0, zm - 5.0), (12.4, 27.65, 3.4), STONE)
        for (ya, za), (yb, zb), h, w in tower_frame():
            if h > 0.4:
                bar((e * X_TOWER, ya, zm + za), (e * X_TOWER, yb, zm + zb), w * 0.8, h * 0.8)
        for pid in PANELS:
            x, h = node_x(pid), NODES[f"{pid}t"][1]
            if pid == "s4" and e < 0:
                continue
            for (ya, za), (yb, zb), d, w, _part in sway(h, NODES.get(f"{pid}m", (0, None))[1]):
                bar((e * x, ya, Z_CHORD + za), (e * x, yb, Z_CHORD + zb), w * 0.8, d * 0.8)
        for pid in PANELS:
            x0 = node_x(INNER[pid]); h0 = NODES["T"][1] if INNER[pid] == "tower" else NODES[INNER[pid] + "t"][1]
            for s in (-1, 1):
                bar((e * x0, -s * T, Z_CHORD + h0), (e * node_x(pid), s * T, Z_CHORD + NODES[f"{pid}t"][1]), 0.32, 0.32)
        for i, (x, length, kind, pid) in enumerate(bays()):
            a, b = np.array((e * x, 0, road_z(x))), np.array((e * (x + length), 0, road_z(x + length)))
            up = np.array((0, 0, 1.0))
            bar(a + up * 0.0, b + up * 0.0, 2 * KERB, 0.36, "asphalt")
            for s in (-1, 1):
                q = np.array((0, s * (KERB + FOOT_OUT) / 2, 0.05))
                bar(a + q, b + q, FOOT_OUT - KERB, 0.30, "footpath")
                q = np.array((0, s * FASCIA_Y, -0.50)); bar(a + q, b + q, 0.12, 1.40)
                q = np.array((0, s * RAIL_Y, 0.70)); bar(a + q, b + q, 0.05, 0.30, RAIL)
                q = np.array((0, s * RAIL_Y, 1.20)); bar(a + q, b + q, 0.09, 0.09, AGED)
                m = (a + b) / 2 + np.array((0, s * RAIL_Y, 0))
                if i % 2 == 0:
                    bar(m + up * 0.2, m + up * 4.0, 0.09, 0.09, AGED); box(m + up * 4.2, (0.20, 0.20, 0.18), "bridge_lamp")
                bar((e * x, -s * T, Z_CHORD), (e * (x + length), 0, Z_CHORD), 0.40, 0.55)
            box((a + b) / 2 - up * 0.75, (length / 2, 9.4, 0.35))
            if x > X_TOWER - 1:
                box((e * x, 0, road_z(x) - 2.4), (0.6, 13.5, 0.4), "concrete_stained")
                for y in (-11.6, 0, 11.6):
                    bar((e * x, y, road_z(x) - 2.8), (e * x, y, road_z(x) - 7), 0.9, 0.9, "concrete_stained")
        for x in sorted({b[0] for b in bays()} | {X_ANCHOR}):
            if x < 0.01 and e < 0:
                continue
            bar((e * x, -T, Z_CHORD), (e * x, T, Z_CHORD), 0.45, 0.62)
            if x < X_TOWER - 1:
                box((e * x, 0, road_z(x) - 1.3), (0.2, 13.5, 0.8))
                for s in (-1, 1):
                    bar((e * x, s * T, Z_CHORD), (e * x, s * T, road_z(x) - 1), 0.62, 0.55)
                    box((e * x, s * T, road_z(x) + 0.2), (0.5, 0.55, 0.2), "bridge_band_red")
    k.flush(weighted=False)
