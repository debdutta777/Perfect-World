"""Gate containment towers, part 3: the foot of the tower: plaza, cordon, watch post, rank plate; and the repeating stair caught in the pull.

The rift is in kit_gatetower_rift.py, the inspection hall in _d, the things people leave on the plaza in _g.
Sources and estimates: see kit_gatetower.py; every size in this file is estimated.
Pivots: cordon pieces: ground, centred on the wall line, outside to -Y. Plaza tile: top at Z 0.12."""
import math

from mathutils import Matrix, Vector, noise

from kit_gatetower_lib import (AMBER, CON, CON_D, CON_N, FORGED, GALV, GREY, HAZ, OXIDE, SEAL, TREAD, angle, beams, cast_slab, channel, chevrons, cubes, discs,
                               grating, handrail, hexes, ibeam, ladder, lamp_bulkhead, prisms, rect, rods)
from kit_gatetower_lib import piece

FRONT, UP = (0, -1, 0), (0, 0, 1)
CON, CON_N = "bridge_concrete", "bridge_stone_pale"  # small castings: calm cement. The dirty concrete scan carries leaf litter, which cannot lie on an upright face
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


# ------------------------------------------------------------ what the pull does to the city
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
def flags(p, band, mends=False):
    """4 x 4 m of cast flags on sand, laid by hand: small lips; mends: a few newer flags and one broken across; 'band' adds a red row along the front edge."""
    n = 6
    a = 4.0 / n
    lots = {"gatetower_paving": [], "gatetower_paving_red": [], CON_N: [], CON: []}
    for i in range(n):
        for k in range(n):
            x, y = -2 + a * i, -2 + a * k
            h = 0.12 + p.rng.uniform(-0.006, 0.003)
            m = "gatetower_paving_red" if band and k == 0 else CON_N if mends and p.rng.random() < 0.07 else CON if noise.noise(Vector((i * 3.7, k * 5.3, 2 + band + 2 * mends))) > 0.24 else CON_N if p.rng.random() < 0.5 else "gatetower_paving"  # flags from several castings; only some hold litter
            if mends and (i, k) == (3, 2):  # broken in three, the pieces have settled
                for q, dz in (([(0.005, 0.005), (a - 0.005, 0.005), (a - 0.005, 0.22), (0.30, 0.31), (0.005, 0.18)], 0.0), ([(0.005, 0.19), (0.295, 0.32), (0.36, a - 0.005), (0.005, a - 0.005)], -0.012), ([(a - 0.005, 0.23), (a - 0.005, a - 0.005), (0.37, a - 0.005), (0.305, 0.325)], -0.006)):
                    prisms(p, m, [(Matrix.Translation((x, y, 0.02)), q, h - 0.02 + dz)], 0.004)
                continue
            lots[m].append(((x + 0.007, y + 0.007, 0.02), (x + a - 0.007, y + a - 0.007, h)))
    for m, v in lots.items():
        if v:
            cubes(p, m, v, 0.006, 2)
    cubes(p, "gatetower_soil", [((-2, -2, 0), (2, 2, 0.098))], 0)


@piece("kit.gatetower.plaza_tile")
def _(p):
    flags(p, False)


@piece("kit.gatetower.plaza_tile_b")
def _(p):
    flags(p, False, True)


@piece("kit.gatetower.plaza_tile_band")
def _(p):
    flags(p, True)


@piece("kit.gatetower.plaza_step")
def _(p):
    """4 m of three steps at the plaza edge, 0.15 x 0.35. Top at Z 0.45, back edge on the pivot line."""
    for i in range(3):
        cubes(p, CON_N, [((-2 + 1.0 * k + 0.004, -0.35 * (3 - i), 0.15 * i - (0.1 if i == 0 else 0)), (-2 + 1.0 * (k + 1) - 0.004, 0.0, 0.15 * (i + 1))) for k in range(4)], 0.012, 2)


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


def cordon(p, kind):
    """4 m of cordon: precast posts and rebated planks to 2.4 m, welded mesh above, coiled wire on raked arms to 3.9 m.
    kind 1 has been mended: a plank of brick-red primer steel, a cable crossing, a notice board and a weep pipe."""
    for x in (-2.0, 0.0):
        prisms(p, CON, [(Matrix.Translation((x, 0, -0.1)), [(-0.10, -0.12), (0.10, -0.12), (0.10, 0.12), (-0.10, 0.12)], 2.60)], 0.010)
        beams(p, OXIDE, [((x, 0, 2.4), (x, 0, 3.45), rect(0.07, 0.07)), ((x, 0, 3.42), (x, -0.36, 3.80), rect(0.05, 0.05))], 0.003)
        cubes(p, OXIDE, [((x - 0.07, -0.07, 2.498), (x + 0.07, 0.07, 2.510))], 0.002)
    for x in (-2.0, 0.0):
        cubes(p, CON_D, [((x + 0.06, 0.004, 0.0), (x + 1.94, 0.034, 2.40))], 0)      # the tongues, one dark core behind every joint
        for k in range(6):
            if kind and (x, k) == (0.0, 3):
                continue
            y = p.rng.uniform(-0.006, 0.006)
            lo, hi = 0.02 + 0.40 * k, 0.02 + 0.40 * k + 0.390
            m = CON_N if p.rng.random() < 0.2 else CON
            prisms(p, m, [(Matrix.Translation((x + 0.06, y, 0)) @ SIDE, [(0.036, lo), (-0.026, lo), (-0.040, lo + 0.014), (-0.040, hi - 0.014), (-0.026, hi), (0.036, hi)], 1.88)], 0.003, jitter=0.003)
            cubes(p, m, [((x + 0.06, 0.030, lo), (x + 1.94, 0.050 + y, hi))], 0.004)
    cubes(p, CON_D, [((-2.0, -0.20, -0.1), (2.0, 0.20, 0.06))], 0.015, 2)
    for x in (-1.96, 0.04):
        beams(p, GALV, [((x, 0, z), (x + 1.92, 0, z), rect(0.035, 0.035)) for z in (2.46, 3.40)], 0.002)
        rods(p, GALV, [((x + 0.075 * i, -0.02, 2.44), (x + 0.075 * i, -0.02, 3.42)) for i in range(26)] + [((x, -0.026, 2.5 + 0.15 * i), (x + 1.92, -0.026, 2.5 + 0.15 * i)) for i in range(7)], 0.0028, 6)
    rods(p, GALV, [((-2.0, -0.12 * k - 0.05, 3.50 + 0.12 * k), (2.0, -0.12 * k - 0.05, 3.50 + 0.12 * k)) for k in range(3)], 0.0025, 6)
    wire_coil(p, -2.0, 2.0, -0.18, 3.72)
    if kind:
        p.sheet(lambda u, v: (0.07 + 1.86 * u, -0.030 + 0.012 * math.sin(v * math.pi * 6), 1.215 + 0.40 * v), 4, 36, "sheet_rusted", (1.9, 0.4), thickness=0.003)
        hexes(p, FORGED, [((x, -0.042, z), FRONT) for x in (0.14, 0.72, 1.28, 1.86) for z in (1.25, 1.58)], 0.010)
        cubes(p, GREY, [((0.55, -0.072, 1.68), (1.45, -0.060, 2.24))], 0.003)
        cubes(p, "sign_face", [((0.58, -0.0745, 1.71), (1.42, -0.071, 2.21))], 0.001)
        hexes(p, FORGED, [((x, -0.0745, z), FRONT) for x in (0.61, 1.39) for z in (1.74, 2.18)], 0.008, 0.005)
        rods(p, GALV, [((-1.72, -0.075, 0.0), (-1.72, -0.075, 2.44), 0.021)], 0.021, 12)
        cubes(p, GALV, [((-1.765, -0.10, z), (-1.675, -0.036, z + 0.03)) for z in (0.5, 1.3, 2.1)], 0.002)
        rods(p, "plastic_white", [((-0.9, 0.05, 0.27), (-0.9, -0.11, 0.255), 0.038)], 0.038, 18)
        rods(p, "plastic_black", [((-0.9, -0.09, 0.257), (-0.9, -0.1115, 0.2549), 0.031)], 0.03, 18)
    else:
        grass = []
        for _ in range(60):  # couch grass in the shelter of the plinth
            c = p.rng.choice((-1.5, -0.35, 0.9)) + p.rng.gauss(0, 0.13)
            grass.append((c, p.rng.uniform(0.06, 0.24), p.rng.uniform(-0.09, 0.09), p.rng.uniform(-0.13, -0.01)))
        for m, pick in (("leaf_dark", 0), ("leaf_light", 1)):
            beams(p, m, [((c, -0.205, 0.0), (c + dx * 0.4, -0.215 + dy * 0.3, h * 0.65), rect(0.007, 0.0016), (0, 1, 0)) for c, h, dx, dy in grass[pick::2]]
                  + [((c + dx * 0.4, -0.215 + dy * 0.3, h * 0.65), (c + dx, -0.215 + dy, h), rect(0.004, 0.0014), (0, 1, 0)) for c, h, dx, dy in grass[pick::2]], 0)


piece("kit.gatetower.cordon_wall")(lambda p: cordon(p, 0))
piece("kit.gatetower.cordon_wall_b")(lambda p: cordon(p, 1))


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
