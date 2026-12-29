"""Gate containment towers, part 3: the rift itself, and the foot of the tower: plaza, inspection hall, cordon, watch post, rank plate.

The rift is always its own mesh, so the game can move, hide or replace it. It is told by shape first (stacked, repeating blades round a torn
fold), then by its two reserved colours: teal in the fold, violet only on the edges of the blades. It is never a flat glowing sheet.
Sources and estimates: see kit_gatetower.py; every size in this file is estimated.
Pivots: rift: foot of the tear, centred. Cordon pieces: ground, centred on the wall line, outside to -Y. Plaza tile: top at Z 0.12."""
import math

from mathutils import Matrix, Vector, noise

from kit_gatetower_lib import (AMBER, CON, CON_D, CON_N, FORGED, GALV, GREY, HAZ, OXIDE, SEAL, TREAD, angle, beams, cast_slab, channel, chevrons, cubes, discs,
                               grating, handrail, hexes, ibeam, ladder, lamp_bulkhead, prisms, rect, rods)
from kit_tower_lib import frame
from pwkit import piece

MEM, CORE, EDGE, SHARD = "gatetower_rift_membrane", "gatetower_rift_core", "gatetower_rift_edge", "gatetower_rift_shard"
FRONT, UP = (0, -1, 0), (0, 0, 1)
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


# ------------------------------------------------------------ the rift
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def blade(p, rng_len, rng_w):
    L, w = p.rng.uniform(*rng_len), p.rng.uniform(*rng_w)
    return L, [(-w * 0.5, -L * p.rng.uniform(0.30, 0.42)), (w * p.rng.uniform(-0.1, 0.3), -L * 0.5), (w * 0.5, -L * p.rng.uniform(0.18, 0.34)), (w * p.rng.uniform(0.35, 0.5), L * p.rng.uniform(0.15, 0.30)),
               (w * p.rng.uniform(-0.2, 0.1), L * 0.5), (-w * p.rng.uniform(0.38, 0.5), L * p.rng.uniform(0.05, 0.25))]


def shards(p, spots, big=1.0):
    """Blades in runs: each run repeats one outline three to five times, stepping out, turning and shrinking. spots: (point, outward, tangent)."""
    dark, glow = [], []
    for at, out, tan in spots:
        out, tan = Vector(out).normalized(), Vector(tan).normalized()
        L, o = blade(p, (0.7 * big, 3.6 * big), (0.18 * big, 0.66 * big))
        t = 0.045 * big
        n = p.rng.randint(2, 5)
        step, turn, sc = p.rng.uniform(0.20, 0.36) * big, math.radians(p.rng.uniform(4, 13) * p.rng.choice((-1, 1))), p.rng.uniform(0.78, 0.90)
        tilt = Matrix.Rotation(math.radians(p.rng.uniform(-24, 24)), 4, "Y") @ Matrix.Rotation(math.radians(p.rng.uniform(25, 75)), 4, "X" if p.rng.random() < 0.5 else "Y")
        base = frame(at, out, tan)
        for k in range(n):
            s = sc ** k
            m = base @ Matrix.Translation((0.05 * k * big, 0.16 * k * big, step * k)) @ Matrix.Rotation(turn * k, 4, "Z") @ tilt
            q = [(a * s, b * s) for a, b in o]
            dark += [(m, q, t), (m @ Matrix.Translation((0, 0, t * 1.45)), q, t)]
            glow.append((m @ Matrix.Translation((0, 0, t * 0.9)), [(a * 1.035, b * 1.012) for a, b in q], t * 0.65))
    prisms(p, SHARD, dark, 0.006 * big)
    prisms(p, EDGE, glow, 0)


def rift(p, H, width, count, big=1.0, sway=0.35, path=lambda t: 0.0):
    """A torn fold H metres tall. width(t) gives the opening at height t = 0..1, path(t) shifts it sideways."""
    sd = p.rng.random() * 60

    def mid(t, layer=0.0):
        z = t * H
        return Vector((path(t) + sway * (math.sin(z * 0.23 + sd) + 0.5 * math.sin(z * 0.61 + sd * 2)), 0.30 * math.sin(z * 0.31 + layer * 1.7), z))

    def half(t, side, layer):
        z = t * H
        w = 0.5 * width(t) * min(1.0, (t / 0.10) ** 0.7, ((1 - t) / 0.16) ** 0.8 if t < 1 else 0)
        tear = abs(noise.noise(Vector((z * 0.75, side * 5 + layer * 3, sd)))) * 0.55 + abs(noise.noise(Vector((z * 2.9, side * 7 + layer, sd)))) * 0.25
        return max(0.015, w * (1.12 - layer * 0.16 - tear))
    nv = int(H * 5)
    for layer, (mat, dy) in enumerate(((MEM, 0.55), (MEM, 0.10), (MEM, -0.42))):
        def skin(u, v, layer=layer, dy=dy):
            c = mid(v, layer)
            h = half(v, 1 if u > 0.5 else -1, layer) * (2 * u - 1)
            z = v * H
            fold = 0.34 * math.sin(h * 2.4 + z * 0.42 + layer * 2.1) + 0.16 * noise.noise(Vector((h * 1.1, z * 0.7, sd + layer * 9)))
            return c.x + h, c.y + dy + fold * big ** 0.5, z
        p.sheet(skin, 22, nv, "gatetower_rift_deep", (3, H), thickness=0.02, smooth=60)
        # The fold itself is deep and dark. Lit tongues run up through it, each with its own soft outline, so it never reads as one flat sheet.
        for k in range(4 if layer else 2):
            def tongue(u, v, k=k, layer=layer, skin=skin):
                z = v * H
                c = 0.5 + 0.36 * noise.noise(Vector((z * 0.11, k * 7.7, sd + layer * 3))) + (k - 1.5) * 0.17 + 0.05 * noise.noise(Vector((z * 0.8, k * 3.1, sd)))
                w = max(0.0, 0.30 * noise.noise(Vector((z * 0.27, k * 5.3 + 40, sd + layer))) + 0.10 + 0.05 * noise.noise(Vector((z * 1.9, k, sd))))
                q = skin(max(0.02, min(0.98, c + w * (u - 0.5))), v)
                return q[0], q[1] - 0.05 - 0.01 * k, q[2]
            p.sheet(tongue, 6, nv, mat, (1, H), thickness=0.01, smooth=60)
    # The bright seam: a narrow ribbon that turns over itself, never wider than a hand's breadth or three.
    for k in range(3):
        def seam(u, v, k=k):
            c = mid(v, k)
            z = v * H
            a = z * (0.33 + 0.07 * k) + k * 2.1
            o = 0.28 * width(v) * math.sin(z * 0.27 + k * 2.2) * min(1, (1 - v) / 0.12, v / 0.08)
            w = (0.05 + 0.13 * abs(noise.noise(Vector((z * 0.6, k * 9, sd))))) * big ** 0.5 * (2 * u - 1) * min(1, (1 - v) / 0.05 + 0.05)
            return c.x + o + w * math.cos(a), c.y - 0.78 + 0.25 * math.sin(z * 0.5 + k) + w * math.sin(a), z
        p.sheet(seam, 3, nv, CORE, (0.3, H), thickness=0.012)
    # Fine violet threads run where the layers tear.
    for side in (-1, 1):
        for layer in range(3):
            pts = []
            for i in range(int(H * 4) + 1):
                v = 0.02 + 0.96 * i / int(H * 4)
                c = mid(v, layer)
                pts.append((c.x + side * half(v, side, layer), c.y + (0.55, 0.10, -0.42)[layer] + 0.30 * math.sin(side * half(v, side, layer) * 2.4 + v * H * 0.42 + layer * 2.1), v * H))
            p.tube(pts, 0.018 * big ** 0.5, EDGE, sides=8)
    spots = []
    for i in range(count):
        t = 0.03 + 0.94 * (i + p.rng.random() * 0.8) / count
        side = 1 if i % 2 else -1
        c = mid(t)
        y = p.rng.uniform(-0.8, 0.6)
        o = Vector((side * p.rng.uniform(0.7, 1.0), p.rng.uniform(-0.8, 0.35), p.rng.uniform(0.0, 0.5)))
        spots.append((c + Vector((side * (half(t, side, 1) + 0.05), y, 0)), o, (side * 0.15, 0, 1)))
    for i in range(count // 4):
        t = 0.05 + 0.9 * (i + 0.5) / max(1, count // 4)
        spots.append((mid(t) + Vector((p.rng.uniform(-0.3, 0.3) * width(t), -1.0, 0)), (p.rng.uniform(-0.4, 0.4), -1, 0.2), (0, 0, 1)))
    shards(p, spots, big)


@piece("kit.gatetower.rift_small")
def _(p):
    """For the 8-sided shaft of a rank F tower: 24 m tall."""
    rift(p, 24.0, lambda t: 3.6 - 0.8 * t, 44)


@piece("kit.gatetower.rift_large")
def _(p):
    """For the stepped shaft of a rank D tower: 70 m tall, about 9 m wide low down, 4 m higher up. It bends to follow the shaft's set-back axis."""
    rift(p, 70.0, lambda t: 9.0 if t < 0.28 else 9.0 - 4.4 * min(1.0, (t - 0.28) / 0.10) - 1.2 * max(0.0, t - 0.5), 100, 1.5, 0.45,
         lambda t: -1.99 * ease((t - 0.27) / 0.12) - 2.04 * ease((t - 0.66) / 0.12))


@piece("kit.gatetower.rift_leak")
def _(p):
    """What a sealed Gate still does: blades growing out through one seam between two plates. 9 m tall. Pivot on the wall plane, foot of the seam."""
    spots = []
    for i in range(15):
        z = 0.7 + 7.8 * (i + p.rng.random() * 0.7) / 15
        s = p.rng.choice((-1, 1))
        spots.append(((s * 0.10, -0.02, z), (s * p.rng.uniform(0.2, 0.9), -1, p.rng.uniform(-0.2, 0.5)), (0.2 * s, 0, 1)))
    shards(p, spots, 0.95)
    for k in range(2):
        def seam(u, v, k=k):
            z = 9.0 * v
            w = 0.13 * min(1, v / 0.1, (1 - v) / 0.1) * (0.5 + abs(noise.noise(Vector((z * 1.3, k * 7, 3)))))
            return (2 * u - 1) * w + 0.05 * math.sin(z * 1.7 + k), -0.24 - 0.10 * k + 0.05 * math.sin(z * 2.3 + k * 2 + u), z
        p.sheet(seam, 3, 70, MEM if k else CORE, (0.3, 9), thickness=0.01)


@piece("kit.gatetower.rift_echo")
def _(p):
    """City fabric caught in the pull: one short stair flight and its brick wall, repeated upwards, each copy turned a little further round and
    a little smaller. Same steps, same window, five times: that repetition is what tells you it is wrong. 7.5 m tall."""
    z, ang, s, x = 0.0, 0.0, 1.0, 0.0
    for k in range(5):
        first = len(p.objects)
        cubes(p, CON_N, [((-0.55, 0.28 * i, 0.17 * i), (0.55, 0.28 * i + 0.30, 0.17 * i + 0.17)) for i in range(6)], 0.012)
        prisms(p, CON, [(Matrix.Translation((-0.52, 0, 0)) @ SIDE, [(0.0, -0.16), (0.0, 0.02), (1.68, 1.03), (1.68, 0.80)], 1.04)], 0.010)
        n = {"gatetower_brick": [], "gatetower_brick_dark": []}
        for c in range(17):
            for i in range(7):
                y = -0.05 + (i + 0.5 * (c % 2)) * 0.25
                edge = 0.7 + 0.5 * noise.noise(Vector((i * 0.7, c * 0.5, 4)))
                hole = 0.45 < y + 0.12 < 1.20 and 0.60 < c * 0.081 < 1.18
                if not hole and c * 0.081 < 1.05 + edge * 0.5 - 0.10 * abs(i - 3):
                    n["gatetower_brick_dark" if (i * 7 + c * 5) % 4 == 0 else "gatetower_brick"].append(((0.60, y, c * 0.081 - 0.25), (0.71, y + 0.24, c * 0.081 - 0.18)))
        for m, v in n.items():
            cubes(p, m, v, 0.005)
        cubes(p, "paint_shutter", [((0.61, 0.46, 0.36), (0.70, 0.50, 0.93)), ((0.61, 1.16, 0.36), (0.70, 1.20, 0.93)), ((0.61, 0.50, 0.36), (0.70, 1.16, 0.40)), ((0.61, 0.50, 0.89), (0.70, 1.16, 0.93)), ((0.63, 0.81, 0.40), (0.68, 0.85, 0.89))], 0.004)
        rods(p, FORGED, [((-0.50, 0.14 + 0.28 * i, 0.17 * i + 0.15), (-0.50, 0.14 + 0.28 * i, 0.17 * i + 0.85)) for i in range(0, 6, 2)] + [((-0.50, 0.05, 0.80), (-0.50, 1.62, 1.75))], 0.012, 8)
        m = Matrix.Translation((x, 0, z + 0.3)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(-0.10 * k, 4, "Y") @ Matrix.Scale(s, 4) @ Matrix.Translation((0, -0.8, 0))
        for ob in p.objects[first:]:
            ob.data.transform(m)
        z += 1.62 * s
        ang += math.radians(31)
        x += 0.14
        s *= 0.90


# ------------------------------------------------------------ plaza
def flags(p, band):
    """4 x 4 m of cast flags on sand, laid by hand: small lips, two or three newer mends; 'band' adds a red row along the front edge."""
    n = 6
    a = 4.0 / n
    lots = {"gatetower_paving": [], "gatetower_paving_red": [], CON_N: []}
    for i in range(n):
        for k in range(n):
            x, y = -2 + a * i, -2 + a * k
            h = 0.12 + p.rng.uniform(-0.004, 0.003)
            m = "gatetower_paving_red" if band and k == 0 else CON_N if p.rng.random() < 0.06 else "gatetower_paving"
            lots[m].append(((x + 0.005, y + 0.005, 0.02), (x + a - 0.005, y + a - 0.005, h)))
    for m, v in lots.items():
        if v:
            cubes(p, m, v, 0.006, 2)
    cubes(p, "packed_earth", [((-2, -2, 0), (2, 2, 0.098))], 0)


@piece("kit.gatetower.plaza_tile")
def _(p):
    flags(p, False)


@piece("kit.gatetower.plaza_tile_band")
def _(p):
    flags(p, True)


@piece("kit.gatetower.plaza_step")
def _(p):
    """4 m of three steps at the plaza edge, 0.15 x 0.35. Top at Z 0.45, back edge on the pivot line."""
    for i in range(3):
        cubes(p, "gatetower_paving", [((-2 + 1.0 * k + 0.004, -0.35 * (3 - i), 0.15 * i - (0.1 if i == 0 else 0)), (-2 + 1.0 * (k + 1) - 0.004, 0.0, 0.15 * (i + 1))) for k in range(4)], 0.012, 2)


@piece("kit.gatetower.floodlight")
def _(p):
    """A 12 m floodlight mast with a ladder, a head frame and four lamps to -Y."""
    p.lathe([(0, 0), (0.21, 0), (0.20, 4.0), (0.165, 4.05), (0.155, 8.0), (0.12, 8.05), (0.11, 12.0), (0, 12.0)], GALV, sides=20, origin=(0, 0, 0.05), smooth=30)
    cubes(p, CON, [((-0.55, -0.55, -0.1), (0.55, 0.55, 0.10))], 0.03, 2)
    hexes(p, FORGED, [((i * 0.28, j * 0.28, 0.10), UP) for i in (-1, 1) for j in (-1, 1)], 0.03, 0.03)
    prisms(p, GALV, [(Matrix.Translation((0, 0, 0.10)), [(0.36, 0.36), (-0.36, 0.36), (-0.36, -0.36), (0.36, -0.36)], 0.025)], 0.003)
    beams(p, GALV, [((-1.2, -0.10, 11.6), (1.2, -0.10, 11.6), channel(0.12, 0.05)), ((-1.2, -0.10, 11.0), (1.2, -0.10, 11.0), channel(0.12, 0.05))]
          + [((s * 1.15, -0.10, 11.0), (s * 1.15, -0.10, 11.6), rect(0.05, 0.05)) for s in (-1, 1)]
          + [((s * 1.15, -0.10, 11.0), (s * 0.12, -0.10, 11.6), rect(0.03, 0.04)) for s in (-1, 1)], 0.002)
    for i, x in enumerate((-0.95, -0.32, 0.32, 0.95)):
        yaw, z = (x * 14), 11.75
        p.box((x - 0.24, -0.42, z), (x + 0.24, -0.20, z + 0.42), GREY, bevel=0.02, segments=2, rot=(32, 0, yaw), pivot=(x, -0.2, z))
        p.box((x - 0.21, -0.428, z + 0.03), (x + 0.21, -0.417, z + 0.39), "lamp_cool", bevel=0, rot=(32, 0, yaw), pivot=(x, -0.2, z))
        rods(p, GALV, [((x, -0.1, 11.6), (x, -0.2, z + 0.1))], 0.02, 8)
    ladder(p, 0, 0.33, 2.6, 11.6, cage=False, width=0.32)
    rods(p, GALV, [((0, 0.1, z), (0, 0.33, z)) for z in (3.2, 5.6, 8.0, 10.4)], 0.015, 8)
    cubes(p, GREY, [((-0.17, -0.36, 0.9), (0.17, -0.19, 1.45))], 0.01, 2)


@piece("kit.gatetower.rank_plate")
def _(p):
    """A blank board where the game sets the rank. The board's outline is a clipped shield so the kind of sign reads without colour. 2.4 wide, 4.2 high."""
    o = [(-1.0, 1.35), (1.0, 1.35), (1.2, 1.55), (1.2, 3.75), (0.85, 4.10), (-0.85, 4.10), (-1.2, 3.75), (-1.2, 1.55)]
    c = (0, 2.72)

    def grow(f):
        return [((a - c[0]) * f + c[0], (b - c[1]) * f + c[1]) for a, b in o]
    front = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    prisms(p, GREY, [(front @ Matrix.Translation((0, 0, 0.0)), grow(1.0), 0.07)], 0.008)
    p.extrude(grow(1.0), 0.05, HAZ, at=-0.12, bevel=0.006, holes=[grow(0.90)])
    prisms(p, "sign_face", [(front @ Matrix.Translation((0, 0, 0.066)), grow(0.89), 0.012)], 0.002)
    beams(p, OXIDE, [((x, 0.10, 0.0), (x, 0.10, 3.95), ibeam(0.16, 0.12, 0.009, 0.012), (0, 1, 0)) for x in (-0.75, 0.75)] + [((x, 0.10, 1.9), (x, 1.05, 0.12), rect(0.08, 0.08)) for x in (-0.75, 0.75)], 0.003)
    cubes(p, CON, [((x - 0.3, -0.22, -0.1), (x + 0.3, 1.3, 0.12)) for x in (-0.75, 0.75)], 0.02, 2)
    hexes(p, FORGED, [((a * 0.945, -0.12, (b - c[1]) * 0.95 + c[1]), FRONT) for a, b in o], 0.018)
    beams(p, GALV, [((-1.0, -0.42, 4.28), (1.0, -0.42, 4.28), rect(0.12, 0.05)), ((-0.75, 0.10, 3.9), (-0.75, -0.42, 4.28), rect(0.03, 0.03)), ((0.75, 0.10, 3.9), (0.75, -0.42, 4.28), rect(0.03, 0.03))], 0.004)
    cubes(p, "lamp_cool", [((-0.95, -0.46, 4.245), (0.95, -0.38, 4.256))], 0)


# ------------------------------------------------------------ cordon
def wire_coil(p, x0, x1, y, z, r=0.24, turns=13):
    n = turns * 12
    p.tube([(x0 + (x1 - x0) * i / n, y + r * math.cos(math.tau * i / 12), z + r * math.sin(math.tau * i / 12)) for i in range(n + 1)], 0.0035, GALV, sides=8)
    m = Matrix.Identity(4)
    prisms(p, GALV, [(Matrix.Translation((x0 + (x1 - x0) * i / n, y + r * math.cos(math.tau * i / 12), z + r * math.sin(math.tau * i / 12))) @ Matrix.Rotation(i * 1.3, 4, "X") @ m, [(-0.03, 0), (0, 0.008), (0.03, 0), (0, -0.008)], 0.0015) for i in range(0, n, 2)], 0)


@piece("kit.gatetower.cordon_wall")
def _(p):
    """4 m of cordon: precast posts and planks to 2.4 m, welded mesh above, coiled wire on raked arms to 3.9 m."""
    for x in (-2.0, 0.0):
        prisms(p, CON, [(Matrix.Translation((x, 0, -0.1)), [(-0.10, -0.12), (0.10, -0.12), (0.10, 0.12), (-0.10, 0.12)], 2.60)], 0.010)
        beams(p, OXIDE, [((x, 0, 2.4), (x, 0, 3.45), rect(0.07, 0.07)), ((x, 0, 3.42), (x, -0.36, 3.80), rect(0.05, 0.05))], 0.003)
    for k in range(6):
        for x in (-2.0, 0.0):
            cubes(p, CON if (k + int(x)) % 3 else CON_N, [((x + 0.105, -0.035 + p.rng.uniform(-0.006, 0.006), 0.02 + 0.40 * k), (x + 1.895, 0.045, 0.02 + 0.40 * k + 0.392))], 0.008, 2)
    cubes(p, CON_D, [((-2.0, -0.20, -0.1), (2.0, 0.20, 0.06))], 0.015, 2)
    for x in (-1.96, 0.04):
        beams(p, GALV, [((x, 0, z), (x + 1.92, 0, z), rect(0.035, 0.035)) for z in (2.46, 3.40)], 0.002)
        rods(p, GALV, [((x + 0.075 * i, -0.02, 2.44), (x + 0.075 * i, -0.02, 3.42)) for i in range(26)] + [((x, -0.026, 2.5 + 0.15 * i), (x + 1.92, -0.026, 2.5 + 0.15 * i)) for i in range(7)], 0.0028, 6)
    rods(p, GALV, [((-2.0, -0.12 * k - 0.05, 3.50 + 0.12 * k), (2.0, -0.12 * k - 0.05, 3.50 + 0.12 * k)) for k in range(3)], 0.0025, 6)
    wire_coil(p, -2.0, 2.0, -0.18, 3.72)
    cubes(p, "sign_face", [((0.62, -0.055, 1.35), (1.38, -0.040, 1.87))], 0.003)


@piece("kit.gatetower.cordon_gate")
def _(p):
    """An 8 m sliding vehicle gate between two concrete piers, shut. Clear opening 6.4 x 2.7."""
    for s in (-1, 1):
        cast_slab(p, s * 3.6 - 0.4, s * 3.6 + 0.4, -0.05, 3.5, -0.40, 0.80, CON, (), (1.2, 2.4))
        cubes(p, CON_N, [((s * 3.6 - 0.47, -0.47, 3.49), (s * 3.6 + 0.47, 0.47, 3.60))], 0.02, 2)
        lamp_bulkhead(p, (s * 3.6, -0.40, 2.75), AMBER, 0.10)
        chevrons(p, s * 3.6 - 0.36, s * 3.6 + 0.36, 0.35, 0.75, -0.402, 0.3)
    y = 0.0
    beams(p, OXIDE, [((-3.18, y, z), (3.18, y, z), rect(0.10, 0.10)) for z in (0.17, 1.45, 2.75)] + [((x, y, 0.17), (x, y, 2.75), rect(0.09, 0.08)) for x in (-3.13, -1.6, 0.0, 1.6, 3.13)], 0.004)
    beams(p, OXIDE, [((x, y, a), (x + 1.55, y, b), rect(0.03, 0.05)) for x, a, b in ((-3.13, 0.2, 1.42), (-1.58, 1.42, 0.2), (0.02, 0.2, 1.42), (1.58, 1.42, 0.2))], 0.002)
    cubes(p, GREY, [((-3.10 + 0.155 * i, 0.055, 0.22), (-3.10 + 0.155 * i + 0.13, 0.063, 1.42)) for i in range(40)], 0.002)
    rods(p, GALV, [((-3.05 + 0.115 * i, y, 1.5), (-3.05 + 0.115 * i, y, 3.02)) for i in range(54)], 0.010, 8)
    cubes(p, GALV, [((-3.4, -0.05, 0.0), (3.4, 0.05, 0.025))], 0.003)
    rods(p, FORGED, [((x, -0.03, 0.09), (x, 0.03, 0.09)) for x in (-2.7, 2.7)], 0.075, 24)
    cubes(p, "sign_face", [((-0.55, -0.075, 1.62), (0.55, -0.055, 2.30))], 0.004)
    beams(p, GALV, [((-3.6, 0.0, 3.6), (-3.6, 0.0, 4.6), rect(0.05, 0.05))], 0.003)
    p.box((-3.72, -0.42, 4.42), (-3.48, 0.02, 4.60), "steel_cream", bevel=0.012, segments=2, rot=(-16, 0, 12))


@piece("kit.gatetower.cordon_turnstile")
def _(p):
    """A two-lane full-height turnstile for staff and visitors, 3.0 x 1.6 x 2.5."""
    for x in (-0.75, 0.75):
        rods(p, GALV, [((x, 0, 0.02), (x, 0, 2.3), 0.05)], 0.05, 18)
        for a in range(4):
            t = math.pi / 4 + math.pi / 2 * a + 0.1
            rods(p, GALV, [((x, 0, 0.30 + 0.17 * i), (x + 0.62 * math.cos(t), 0.62 * math.sin(t), 0.30 + 0.17 * i)) for i in range(11)], 0.017, 8)
        q = [(x + 0.70 * math.cos(math.radians(d)), 0.70 * math.sin(math.radians(d))) for d in range(-38, 39, 11)]
        rods(p, GREY, [((*c, 0.05), (*c, 2.28)) for c in q], 0.017, 8)
        beams(p, GREY, [((*a, z), (*b, z), rect(0.04, 0.05)) for z in (0.08, 1.15, 2.25) for a, b in zip(q, q[1:])], 0.002)
        cubes(p, "glass_dark", [((x - 0.62, -0.79, 1.18), (x - 0.50, -0.778, 1.34))], 0)
        cubes(p, GREY, [((x - 0.66, -0.78, 0.0), (x - 0.46, -0.60, 1.40))], 0.012, 2)
        lamp_bulkhead(p, (x, -0.795, 2.42), AMBER, 0.055)
    cubes(p, GREY, [((-1.5, -0.80, 2.30), (1.5, 0.80, 2.52))], 0.02, 2)
    cubes(p, TREAD, [((-1.5, -0.80, 0.0), (1.5, 0.80, 0.02))], 0.003)
    cubes(p, GREY, [((s - 0.05, -0.78, 0.0), (s + 0.05, 0.78, 2.32)) for s in (-1.45, 0.0, 1.45)], 0.008)


@piece("kit.gatetower.barricade")
def _(p):
    """A movable steel barricade on angle feet, 2.0 x 0.6 x 1.15, dented and repainted."""
    p.tube([(-0.98, 0, 0.12), (-0.98, 0, 1.08), (-0.94, 0, 1.13), (0.94, 0, 1.13), (0.98, 0, 1.08), (0.98, 0, 0.12)], 0.024, HAZ, sides=12)
    beams(p, HAZ, [((-0.97, 0, z), (0.97, 0, z), rect(0.03, 0.04)) for z in (0.22, 0.42)], 0.002)
    p.sheet(lambda u, v: (-0.96 + 1.92 * u, 0.012 * math.sin(u * 7) * math.sin(v * 4 + 1) + 0.02 * math.exp(-((u - 0.7) ** 2 + (v - 0.4) ** 2) * 40), 0.52 + 0.56 * v), 30, 10, HAZ, (1.92, 0.56), thickness=0.004)
    chevrons(p, -0.94, 0.94, 0.66, 0.90, -0.022, 0.36)
    beams(p, OXIDE, [((s * 0.98, -0.30, 0.03), (s * 0.98, 0.30, 0.03), angle(0.05, 0.006)) for s in (-1, 1)] + [((s * 0.98, y, 0.04), (s * 0.98, 0, 0.45), rect(0.03, 0.01)) for s in (-1, 1) for y in (-0.27, 0.27)], 0.001)


@piece("kit.gatetower.watch_post")
def _(p):
    """A guard cabin on four braced legs: floor at 5.0 m, tin roof, sliding windows on all sides, a caged ladder, two spotlights. 3.6 x 3.6 x 8.4."""
    q = [(-1.45, -1.45), (1.45, -1.45), (1.45, 1.45), (-1.45, 1.45)]
    z1 = 4.8
    foot = [Vector((a * 1.28, b * 1.28, 0.1)) for a, b in q]
    head = [Vector((a, b, z1)) for a, b in q]
    beams(p, OXIDE, [(a, b, angle(0.13, 0.012, -1 if a.x > 0 else 1, -1 if a.y > 0 else 1), (0, 1, 0)) for a, b in zip(foot, head)], 0.002)
    br = []
    for i in range(4):
        a, b, c, d = foot[i], foot[(i + 1) % 4], head[(i + 1) % 4], head[i]
        for t0, t1 in ((0.03, 0.5), (0.5, 0.97)):
            br += [(a.lerp(d, t0), b.lerp(c, t1), angle(0.065, 0.007)), (b.lerp(c, t0), a.lerp(d, t1), angle(0.065, 0.007, -1))]
        br += [(a.lerp(d, 0.5), b.lerp(c, 0.5), angle(0.075, 0.008))]
    beams(p, OXIDE, br, 0.001)
    cubes(p, CON, [((f.x - 0.32, f.y - 0.32, -0.1), (f.x + 0.32, f.y + 0.32, 0.12)) for f in foot], 0.02, 2)
    beams(p, OXIDE, [((-1.8, y, 4.87), (1.8, y, 4.87), ibeam(0.16, 0.10, 0.008, 0.01)) for y in (-1.45, 1.45)] + [((x, -1.8, 4.87), (x, 1.8, 4.87), ibeam(0.15, 0.10, 0.008, 0.01)) for x in (-1.45, 0, 1.45)], 0.002)
    cubes(p, TREAD, [((-1.8, -1.8, 4.955), (1.8, 1.8, 4.975))], 0.003)
    handrail(p, [(-1.76, -1.76, 4.975), (1.76, -1.76, 4.975), (1.76, 1.76, 4.975), (-1.76, 1.76, 4.975), (-1.76, -1.76, 4.975)])
    zf, w = 4.98, 1.12
    for k in range(4):
        first = len(p.objects)
        cubes(p, "steel_blue", [((-w, -w, zf), (w, -w + 0.05, zf + 0.95)), ((-w, -w, zf + 2.0), (w, -w + 0.05, zf + 2.30)), ((-w, -w, zf + 0.95), (-w + 0.09, -w + 0.05, zf + 2.0))], 0.004)
        cubes(p, "steel_blue", [((-w + 0.16 + 0.24 * i, -w - 0.012, zf + 0.08), (-w + 0.28 + 0.24 * i, -w + 0.01, zf + 0.88)) for i in range(9)], 0.005)
        cubes(p, "plastic_white", [((x - 0.02, -w + 0.01, zf + 0.95), (x + 0.02, -w + 0.045, zf + 2.0)) for x in (-0.35, 0.36)] + [((-w + 0.09, -w - 0.005, zf + 0.93), (w, -w + 0.05, zf + 0.97))], 0.003)
        cubes(p, "glass_window", [((-w + 0.09, -w + 0.022, zf + 0.96), (w - 0.02, -w + 0.028, zf + 2.0))], 0)
        for ob in p.objects[first:]:
            ob.data.transform(Matrix.Rotation(math.pi / 2 * k, 4, "Z"))
    cubes(p, "plywood", [((-w + 0.05, -w + 0.05, zf + 2.26), (w - 0.05, w - 0.05, zf + 2.29))], 0.002)
    cubes(p, "lamp_warm", [((-0.35, -0.03, zf + 2.22), (0.35, 0.03, zf + 2.25))], 0.004)
    cubes(p, "wood_grey", [((-0.9, 0.35, zf + 0.72), (0.9, 0.95, zf + 0.75))], 0.004)
    p.sheet(lambda u, v: ((u - 0.5) * 3.3, (v - 0.5) * 3.5, zf + 2.40 + 0.30 * (1 - v) + 0.018 * math.cos(u * 3.3 / 0.15 * math.tau)), 170, 8, "corrugated_iron", (3.3, 3.5), thickness=0.004)
    beams(p, OXIDE, [((x, -1.7, zf + 2.66), (x, 1.7, zf + 2.36), rect(0.05, 0.07)) for x in (-1.1, 0, 1.1)], 0.002)
    ladder(p, 0.0, 2.10, 0.0, 6.0)
    for x in (-1.6, 1.6):
        rods(p, GREY, [((x, -1.76, 6.05), (x, -1.76, 6.30), 0.02), ((x, -1.70, 6.42), (x, -2.02, 6.34), 0.15)], 0.02, 20)
        rods(p, "lamp_cool", [((x, -2.015, 6.342), (x, -2.03, 6.338))], 0.135, 20)
