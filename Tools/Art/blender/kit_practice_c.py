"""The Old Roller: a two-tonne garden roller that has woken up. ROLLER is its joint table; its root is the drum's axle.

The drum turns about X. The draw-bar by which people once pulled it now stands up over its back like a scorpion's tail, and the scraper bar in
front has grown teeth. Before a charge the claws at the rear dig in, the tail rises and the drum grinds on the spot."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from kit_practice_lib import (BRASS, CHALK, GLOW, IRON, POLISH, ROPE, RUST, X, Y, Z, assemble, at, bar, bolts, chalk, hoop, joints, lash, pin, place, slate, strands, turn)
from kit_practice_b import XZ, YZ, oct_
from kit_tower_lib import finish_raw
from pwkit import piece

DRUM, R, W = "practice_drum", 0.70, 1.80
SIDE = 0.985                                                                     # the frame's side beams


def roller_drum(p):
    """Cast iron, dented and gouged, 1.40 across and 1.80 wide. The skin uses the atlas once round."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    n, m = 160, 40
    seed = Vector((p.rng.uniform(0, 50),) * 3)
    dents = [(p.rng.uniform(0, math.tau), p.rng.uniform(-0.75, 0.75), p.rng.uniform(0.07, 0.17), p.rng.uniform(0.004, 0.013)) for _ in range(22)]

    def radius(a, x):
        r = R - 0.0025 - 0.0025 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, x * 2)) + seed)
        for da, dx, w, d in dents:
            g = (a - da + math.pi) % math.tau - math.pi
            q = (g * R) ** 2 + (x - dx) ** 2
            if q < 9 * w * w:
                r -= d * math.exp(-2.2 * q / w / w)
        e = W / 2 - abs(x)
        return min(r, R) - (0.012 * (1 - e / 0.030) ** 2 if e < 0.030 else 0.0)
    xs = [-W / 2, -W / 2 + 0.006, -W / 2 + 0.016, -W / 2 + 0.030] + [-W / 2 + 0.030 + (W - 0.06) * i / m for i in range(1, m)] + [W / 2 - 0.030, W / 2 - 0.016, W / 2 - 0.006, W / 2]
    grid = [[bm.verts.new((x, radius(math.tau * k / n, x) * math.sin(math.tau * k / n), radius(math.tau * k / n, x) * math.cos(math.tau * k / n))) for k in range(n)] for x in xs]
    for i in range(len(xs) - 1):
        for k in range(n):
            j = (k + 1) % n
            f = bm.faces.new((grid[i][k], grid[i][j], grid[i + 1][j], grid[i + 1][k]))
            for loop, uv in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                loop[layer].uv = (4.4 * uv[0] / n, xs[uv[1]] + 0.9)
    # End discs: dished, with six openings between spokes and a deep rim.
    for s, uc in ((-1, 0.7), (1, 2.2)):
        rings = [grid[0] if s < 0 else grid[-1]]
        for r, x in ((0.655, 0.0), (0.640, -0.010), (0.620, -0.040), (0.40, -0.052), (0.235, -0.046), (0.200, -0.020), (0.150, -0.012), (0.0, -0.012)):
            rings.append([bm.verts.new((s * (W / 2 + x), r * math.sin(math.tau * k / n), r * math.cos(math.tau * k / n))) for k in range(n)] if r else [bm.verts.new((s * (W / 2 + x), 0, 0))])
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                j = (k + 1) % n
                q = (a[k], a[j], b[j], b[k]) if len(b) > 1 else (a[k], a[j], b[0])
                f = bm.faces.new(q if s > 0 else q[::-1])
                for loop in f.loops:
                    loop[layer].uv = (uc + loop.vert.co.y, 2.6 + loop.vert.co.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish_raw(p, bm, [DRUM], 38)
    # Six ribs and a ring of rivets on each end, so the turning can be seen in any light.
    for s in (-1, 1):
        for i in range(6):
            a = math.tau * i / 6 + 0.2
            d = Vector((0, math.sin(a), math.cos(a)))
            x = s * (W / 2 - 0.030)
            bar(p, [d * 0.19 + X * x, d * 0.42 + X * (x - s * 0.006), d * 0.630 + X * (x + s * 0.004)], 0.075, 0.040, IRON, up=d.cross(X), taper=0.7)
            bolts(p, IRON, [(d * r + X * (x + s * 0.018), X * s) for r in (0.25, 0.55)], r=0.016, h=0.013)
        bolts(p, RUST, [(Vector((s * (W / 2 - 0.0005), 0.676 * math.sin(a), 0.676 * math.cos(a))), X * s) for a in [math.tau * (i + 0.5) / 24 for i in range(24)]], r=0.013, h=0.010)
    # Stones caught by the skin: two old wedges of slate still jammed in cracks.
    for a, x, yaw in ((0.9, 0.46, 20), (3.7, -0.52, -35)):
        q = at(x, 0, 0) @ Matrix.Rotation(-a, 4, "X") @ at(0, 0, R - 0.004, 0, 0, yaw)
        slate(p, [(-0.055, -0.020), (0.050, -0.026), (0.066, 0.012), (-0.02, 0.026)], 0.016, q, bite=0.004, flakes=0, step=0.010)


def roller_frame(p):
    """Two riveted side beams that carry the axle, cross beams, and the armour of slates over the back."""
    for s in (-1, 1):
        x = s * SIDE
        for dz in (-0.075, 0.075):                                             # each beam: two flat bars with a gap, like a crane arm
            bar(p, [(x, -0.98, 0.02 + dz * 0.55), (x, -0.55, 0.02 + dz), (x, 0.0, dz * 1.2), (x, 0.60, 0.06 + dz), (x, 1.02, 0.20 + dz * 0.8)], 0.062, 0.040, up=(0, 0, 1))
        for y, z in ((-0.90, 0.02), (-0.42, 0.01), (0.42, 0.045), (0.92, 0.17)):
            p.box((x - 0.026, y - 0.050, z - 0.125), (x + 0.026, y + 0.050, z + 0.125), IRON, bevel=0.004)
            bolts(p, RUST, [(Vector((x + s * 0.027, y + dy, z + dz)), X * s) for dy in (-0.026, 0.026) for dz in (-0.080, 0.080)], r=0.013, h=0.011)
        # Axle box with its brass cap: the weak point, bright on purpose.
        p.box((x - 0.048, -0.135, -0.135), (x + 0.048, 0.135, 0.135), IRON, bevel=0.016, segments=3)
        turn(p, [(0.0, 0.046), (0.128, 0.046), (0.132, 0.054), (0.120, 0.078), (0.088, 0.088), (0.080, 0.108), (0.030, 0.122), (0.0, 0.122)], BRASS, axis=X * s, origin=(x, 0, 0), sides=40, smooth=40)
        bolts(p, IRON, [(Vector((x + s * 0.049, 0.108 * a, 0.108 * b)), X * s) for a in (-1, 1) for b in (-1, 1)], r=0.017, h=0.016)
        turn(p, [(0.0, 0.0), (0.058, 0.0), (0.058, 0.120), (0.0, 0.120)], POLISH, axis=X * -s, origin=(x - s * 0.040, 0, 0), sides=28)
    for y, z, r in ((-0.955, 0.02, 0.040), (0.92, 0.17, 0.046)):
        turn(p, [(0.0, -SIDE + 0.02), (r, -SIDE + 0.02), (r, SIDE - 0.02), (0.0, SIDE - 0.02)], IRON, axis=X, origin=(0, y, z), sides=28)
    # Ribs over the drum, from the front beam to the rear one.
    ribs = (-0.72, -0.24, 0.24, 0.72)
    arc = lambda x, k=0.0: [(x, -0.955 + 0.0 * k, 0.03)] + [(x, -(0.80 + k) * math.cos(a) * 1.02, 0.06 + (0.79 + k) * math.sin(a)) for a in [math.radians(28 + 12.5 * i) for i in range(10)]] + [(x, 0.92, 0.20)]
    for x in ribs:
        bar(p, arc(x), 0.070, 0.026, up=(1, 0, 0))
        for y, z in ((-0.955, 0.02), (0.92, 0.17)):
            hoop(p, (x, y, z), 0.044, 0.044, 0.085, 0.012, IRON, n=24, normal=(1, 0, 0))
    # Slates like the plates of a beetle, five rows from the front edge to the back, broken and shifted.
    for i, a in enumerate((30, 58, 86, 114, 142)):
        g = math.radians(a)
        y, z = -0.845 * math.cos(g) * 1.02, 0.060 + 0.835 * math.sin(g)
        tall = 0.47
        edges = [-0.93, -0.33 + p.rng.uniform(-0.07, 0.07), 0.30 + p.rng.uniform(-0.07, 0.07), 0.93]
        for a0, a1 in zip(edges, edges[1:]):
            w = a1 - a0 - 0.012
            pts = [(-w / 2, -tall / 2), (-w * 0.18, -tall / 2 - 0.018), (w * 0.20, -tall / 2 + 0.012), (w / 2, -tall / 2 - 0.006), (w / 2, tall * 0.42), (w * 0.10, tall / 2), (-w / 2, tall * 0.46)]
            m = at((a0 + a1) / 2, y, z) @ at(0, 0, 0, 90 - a - 9, 0, 0) @ at(0, 0, 0.012 + 0.006 * (i % 2), 0, p.rng.uniform(-1.5, 1.5), 0)
            slate(p, pts, 0.036, m, bite=0.018, flakes=2, step=0.022)
            bolts(p, IRON, [(m @ Vector((x, tall * 0.20, 0.019)), m.to_3x3() @ Z) for x in (-w * 0.30, w * 0.30)], r=0.017, h=0.014)
        if i in (1, 2, 3):                                                      # a comb of slates on edge between the rows
            for x in (-0.62, 0.0, 0.62) if i != 2 else (-0.34, 0.34):
                k = p.rng.uniform(0.85, 1.15)
                slate(p, [(-0.13 * k, -0.03), (0.13 * k, -0.03), (0.17 * k, 0.09), (0.10 * k, 0.21 * k), (0.02, 0.11), (-0.09 * k, 0.05)], 0.034, at(x, y, z + 0.01) @ at(0, 0, 0, 90 - a, 0, 0) @ YZ, bite=0.011, flakes=1)
    # A bar of light inside, seen through the gaps as it comes.
    turn(p, [(0.0, -0.78), (0.013, -0.78), (0.013, 0.78), (0.0, 0.78)], GLOW, axis=X, origin=(0, -0.755, 0.300), sides=10)
    for s in (-1, 1):
        bar(p, [(s * SIDE, -0.955, 0.03), (s * 0.930, -0.80, 0.27), (s * 0.79, -0.755, 0.300)], 0.045, 0.018, up=(0, 0, 1))
        # Hinge blocks: scraper in front, claws and tail behind.
        turn(p, [(0.0, -0.045), (0.058, -0.045), (0.064, -0.036), (0.064, 0.036), (0.058, 0.045), (0.0, 0.045)], IRON, axis=X, origin=(s * 0.955, -0.985, 0.060), sides=18, smooth=30)
        bar(p, [(s * 0.115, 0.92, 0.17), (s * 0.115, 1.00, 0.25), (s * 0.115, 1.020, 0.330)], 0.110, 0.034, up=(0, 0, 1))
    lash(p, (0.30, 0.92, 0.17), (0.52, 0.92, 0.17), 0.048, cord=0.008)


def roller_scraper(p):
    """The bar that once scraped mud from the drum. Its lower edge is a row of broken iron and slate teeth; it lifts before a charge."""
    for s in (-1, 1):
        bar(p, [(s * 0.905, 0.0, 0.0), (s * 0.905, -0.095, -0.065), (s * 0.890, -0.135, -0.205)], 0.066, 0.036, up=(0, 0, 1))
        turn(p, [(0.0, -0.022), (0.060, -0.022), (0.060, 0.022), (0.0, 0.022)], IRON, axis=X, origin=(s * 0.905, 0, 0), sides=20)
        turn(p, [(0.0, -0.10), (0.024, -0.10), (0.024, 0.10), (0.0, 0.10)], POLISH, axis=X, origin=(s * 0.955, 0, 0), sides=20)
    p.box((-0.930, -0.168, -0.262), (0.930, -0.126, -0.128), IRON, bevel=0.008, segments=3, grain="x", jitter=0.0015, cuts=12)
    p.box((-0.925, -0.183, -0.222), (0.925, -0.166, -0.172), RUST, bevel=0.004, grain="x")
    bolts(p, IRON, [(Vector((-0.84 + 0.12 * i, -0.183, -0.197)), -Y) for i in range(15)], r=0.014, h=0.012)
    n = 13
    for i in range(n):
        x = -0.850 + 1.70 * i / (n - 1)
        long = (0.215, 0.150, 0.185, 0.120)[(i * 5 + 1) % 4] * p.rng.uniform(0.9, 1.1)
        w = 0.105
        if i % 3 == 1:                                                         # iron
            bar(p, [(x, -0.140, -0.215), (x, -0.165, -0.29), (x + p.rng.uniform(-0.01, 0.01), -0.225, -0.235 - long)], 0.080, 0.028, up=(1, 0, 0), taper=0.12)
        else:                                                                  # slate
            pts = [(-w / 2, 0.0), (w / 2, 0.0), (w * 0.42, -long * 0.5), (w * p.rng.uniform(-0.15, 0.15), -long), (-w * 0.40, -long * 0.45)]
            slate(p, pts, 0.034, at(x, -0.128, -0.215, -20, 0, p.rng.uniform(-6, 6)) @ XZ, bite=0.007, flakes=1, step=0.013)
    # Chalk has collected in the angle.
    for i in range(9):
        x = -0.78 + 0.195 * i + p.rng.uniform(-0.04, 0.04)
        chalk(p, (x - 0.05, -0.148, -0.112), (x + 0.05, -0.150 + p.rng.uniform(-0.015, 0.015), -0.110), 0.017, 0.015, "broken", sides=9)


def _tail_a():
    return [(0, 0.05 + 0.34 * math.sin(t * 1.15), 1.02 * t - 0.06 * t * t) for t in [i / 8 for i in range(9)]]


def roller_drawbar_a(p):
    """Lower half of the draw-bar: an A of two bars, bound in the middle. Hinge along X at the rear beam."""
    tail = _tail_a()
    for s in (-1, 1):
        bar(p, [(s * (0.072 + 0.10 * (1 - i / 8) ** 1.5 * 0.0), y, z) for i, (_, y, z) in enumerate(tail)], 0.082, 0.032, up=(0, 1, 0))
    pin(p, 0.170, 0.036, (0, 0, 0), POLISH, IRON)
    for i in (0,):
        for s in (-1, 1):
            turn(p, [(0.036, -0.018), (0.074, -0.018), (0.074, 0.018), (0.036, 0.018)], IRON, axis=X, origin=(s * 0.072, 0.012, 0.0), sides=20)
    for i in (2, 4, 6):
        q, d = Vector(tail[i]), Vector(tail[i + 1]) - Vector(tail[i - 1])
        a = -math.degrees(math.atan2(d.y, d.z))
        n = len(p.objects)
        p.box((-0.100, -0.052, -0.045), (0.100, 0.052, 0.045), IRON, bevel=0.006)
        bolts(p, RUST, [(Vector((x, 0.052 * s, 0)), Y * s) for x in (-0.065, 0.065) for s in (-1, 1)], r=0.013, h=0.011)
        place(p, n, Matrix.Translation(q) @ at(0, 0, 0, a, 0, 0))
        slate(p, [(-0.105, -0.10), (0.105, -0.10), (0.125, 0.03), (0.03, 0.155), (-0.08, 0.12), (-0.125, 0.02)], 0.032, Matrix.Translation(q) @ at(0, 0, 0, a + 14, 0, 0) @ at(0, 0.080, 0.02) @ XZ, bite=0.012, flakes=1)
    pin(p, 0.110, 0.030, tail[-1], POLISH, BRASS)


def roller_drawbar_b(p):
    """Upper half: it bends forward over the back and ends in the pulling hook, sharpened by dragging, with a slab of slate as a hammer."""
    path = [(0, -0.030 - 0.62 * math.sin(1.45 * t) * t ** 0.35, 0.60 * math.sin(math.pi * 0.72 * t) + 0.02 * t) for t in [i / 9 for i in range(10)]]
    bar(p, [(0, 0, -0.035)] + path, 0.090, 0.056, up=(1, 0, 0), taper=0.80)
    turn(p, [(0.030, -0.050), (0.064, -0.050), (0.070, -0.042), (0.070, 0.042), (0.064, 0.050), (0.030, 0.050)], IRON, axis=X, sides=20)
    e = Vector(path[-1])
    hook = [e + Vector((0, 0.05, 0.03)), e, e + Vector((0, -0.105, -0.050)), e + Vector((0, -0.165, -0.150)), e + Vector((0, -0.150, -0.265)), e + Vector((0, -0.075, -0.345)), e + Vector((0, 0.020, -0.365))]
    fine = []
    for i in range(len(hook) - 1):
        a, b, c, d = hook[max(0, i - 1)], hook[i], hook[i + 1], hook[min(len(hook) - 1, i + 2)]
        fine += [0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (0, 0.25, 0.5, 0.75)]
    bar(p, fine + [hook[-1]], 0.070, 0.062, up=(1, 0, 0), taper=0.18)
    # The hammer: slabs on both sides of the bar where it turns over, held by a clamp.
    q = Vector(path[7])
    for s in (-1, 1):
        for k, w in enumerate((1.0, 0.72)):
            slate(p, [(-0.19 * w, -0.13 * w), (0.12 * w, -0.17 * w), (0.22 * w, 0.0), (0.13 * w, 0.16 * w), (-0.12 * w, 0.17 * w), (-0.23 * w, 0.04)], 0.050 - 0.008 * k,
                  at(s * (0.075 + 0.045 * k), q.y, q.z, p.rng.uniform(-10, 10)) @ YZ, bite=0.014, flakes=2, step=0.018)
    turn(p, [(0.0, -0.175), (0.020, -0.175), (0.020, 0.175), (0.0, 0.175)], POLISH, axis=X, origin=q, sides=16)
    bolts(p, IRON, [(q + X * s * 0.142, X * s) for s in (-1, 1)], r=0.034, h=0.028)
    for i in (2, 4):
        d = (Vector(path[i + 1]) - Vector(path[i - 1])).normalized()
        lash(p, Vector(path[i]) - d * 0.040, Vector(path[i]) + d * 0.040, 0.056, cord=0.007)


def roller_claw(p):
    """A brake shoe turned into a claw: it folds under the rear beam and digs in to hold the drum back. Hangs to -Z, 86 long."""
    turn(p, [(0.0, -0.050), (0.060, -0.050), (0.066, -0.042), (0.066, 0.042), (0.060, 0.050), (0.0, 0.050)], IRON, axis=X, sides=20)
    turn(p, [(0.046, -0.075), (0.078, -0.075), (0.078, 0.075), (0.046, 0.075)], POLISH, axis=X, sides=24)
    for s in (-1, 1):
        bar(p, [(s * 0.042, 0.0, -0.04), (s * 0.046, 0.075, -0.26), (s * 0.040, 0.055, -0.50), (s * 0.026, -0.020, -0.66)], 0.076, 0.026, up=(0, 1, 0))
    for z, y in ((-0.22, 0.066), (-0.46, 0.060)):
        p.box((-0.060, y - 0.045, z - 0.032), (0.060, y + 0.045, z + 0.032), IRON, bevel=0.005)
        bolts(p, RUST, [(Vector((s * 0.060, y, z)), X * s) for s in (-1, 1)], r=0.016, h=0.014)
    for x, yaw in ((-0.070, -10), (0.0, 0), (0.070, 10)):
        c = [(x * 0.5, 0.010, -0.60), (x, -0.030, -0.69), (x * 1.25, -0.095, -0.785), (x * 1.45, -0.185, -0.860)]
        bar(p, c, 0.062, 0.050, IRON, up=(1, 0, 0), taper=0.16)
    slate(p, [(-0.10, 0.02), (0.10, 0.02), (0.115, -0.22), (0.045, -0.42), (-0.06, -0.40), (-0.12, -0.20)], 0.036, at(0, 0.125, -0.10, 6, 0, 0) @ XZ, bite=0.012, flakes=1)


ROLLER = {
    "root": (None, None, (0, 0, 0), (0, 0, 0)),
    "frame": ("roller_frame", "root", (0, 0, R), (0, 0, 0)),
    "drum": ("roller_drum", "frame", (0, 0, 0), (0, 0, 0)),
    "scraper": ("roller_scraper", "frame", (0, -0.985, 0.060), (0, 0, 0)),
    "tail_a": ("roller_drawbar_a", "frame", (0, 1.020, 0.330), (0, 0, 0)),
    "tail_b": ("roller_drawbar_b", "tail_a", _tail_a()[-1], (0, 0, 0)),
    "claw_l": ("roller_claw", "frame", (0.70, 0.92, 0.17), (22, 0, 0)),
    "claw_r": ("roller_claw", "frame", (-0.70, 0.92, 0.17), (22, 0, 0)),
}
ROLLER_PARTS = dict(roller_frame=roller_frame, roller_drum=roller_drum, roller_scraper=roller_scraper, roller_drawbar_a=roller_drawbar_a, roller_drawbar_b=roller_drawbar_b, roller_claw=roller_claw)
PIVOTS = {
    "roller_frame": "the axle, 70 above the floor", "roller_drum": "middle of the axle; spins about X, one turn = 4.40 m of floor", "roller_scraper": "hinge along X in front; negative rx lifts it",
    "roller_drawbar_a": "hinge along X behind; positive rx leans it forward over the back", "roller_drawbar_b": "elbow of the tail; positive rx folds it forward",
    "roller_claw": "hinge along X at the rear beam; hangs to -Z; both sides",
}
for _n, _f in ROLLER_PARTS.items():
    piece("kit.practice." + _n, front="-Y", pivot=PIVOTS[_n])(_f)


@piece("kit.practice.roller_assembled", front="-Y", pivot="floor under the axle", preview_only=True, joints=joints(ROLLER),
       axes="Blender space, right-handed, Z up, front -Y; Unreal flips Y. Rotations are XYZ Euler in degrees in the parent's frame")
def _(p):
    assemble(p, ROLLER, ROLLER_PARTS)
