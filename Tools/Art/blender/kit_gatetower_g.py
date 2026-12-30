"""Gate containment towers, part 7: what makes the plaza a place where people work: drain, kerb and road apron, bollards, cable ramps, generator,
water point, a feeder pillar, a guard's corner, stacked barricades and planters.

All sizes are estimated. Pivot: floor, centred on the footprint, front to -Y. The drain replaces a plaza tile: top at Z 0.12. The apron's top is Z 0 at its back edge."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from kit_gatetower_f import cable
from kit_gatetower_lib import (CON, CON_D, CON_N, FORGED, GALV, GREY, HAZ, HAZ_K, OXIDE, TREAD, angle, arc, beams, cast_slab, chevrons, cubes, discs, grating,
                               hexes, ibeam, prisms, rect, ringpts, rods)
from kit_tower_lib import finish_raw, place
from kit_gatetower_lib import piece

FRONT, UP = (0, -1, 0), (0, 0, 1)
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
PAVE = "gatetower_paving"
CON, CON_N = "bridge_concrete", "bridge_stone_pale"  # small castings: calm cement. The dirty concrete scan carries leaf litter, which cannot lie on an upright face


@piece("kit.gatetower.plaza_drain")
def _(p):
    """4 x 4 m of plaza with a covered drain down the middle (along X): precast slotted lids, one lifted and set back badly, one steel grating."""
    n, a = 6, 4.0 / 6
    flags = []
    for i in range(n):
        for y0, y1 in ((-2.0, -2 + a), (-2 + a, -2 + 2 * a), (-2 + 2 * a, -0.31), (0.31, 2 - 2 * a), (2 - 2 * a, 2 - a), (2 - a, 2.0)):
            flags.append(((-2 + a * i + 0.005, y0 + 0.005, 0.02), (-2 + a * (i + 1) - 0.005, y1 - 0.005, 0.12 + p.rng.uniform(-0.004, 0.003))))
    for m, part in ((PAVE, [f for i, f in enumerate(flags) if i * 7 % 5 < 2]), (CON_N, [f for i, f in enumerate(flags) if i * 7 % 5 > 1])):
        cubes(p, m, part, 0.006, 2)
    cubes(p, "gatetower_soil", [((-2, s * 1.155 - 0.845, 0), (2, s * 1.155 + 0.845, 0.098)) for s in (-1, 1)], 0)
    cubes(p, CON, [((-2, s * 0.275 - 0.03, -0.35), (2, s * 0.275 + 0.03, 0.112)) for s in (-1, 1)], 0.006)
    cubes(p, "drain", [((-2, -0.246, -0.36), (2, 0.246, -0.30))], 0)
    for i in range(8):
        x0, x1 = -2 + 0.5 * i + 0.006, -2 + 0.5 * (i + 1) - 0.006
        if i == 5:
            grating(p, x0, x1, -0.24, 0.24, 0.116, GALV, 0.030, 0.035)
            continue
        first = len(p.objects)
        slots = [[(cx - 0.012, -0.13), (cx + 0.012, -0.13), (cx + 0.012, 0.13), (cx - 0.012, 0.13)] for cx in (x0 + 0.13, x0 + 0.244, x0 + 0.358)]
        p.extrude([(x0, -0.24), (x1, -0.24), (x1, 0.24), (x0, 0.24)], 0.07, CON_N if i in (1, 6) else CON, plane="xy", at=0.045, bevel=0.006, holes=slots)
        if i == 2:
            place(p, first, Matrix.Translation((-0.9, 0, 0.13)) @ Matrix.Rotation(0.05, 4, "X") @ Matrix.Rotation(0.06, 4, "Z") @ Matrix.Translation((0.88, 0, -0.115)))


@piece("kit.gatetower.plaza_gully")
def _(p):
    """A cast iron gully in a mended corner of the paving, 0.8 x 0.8. It lies on a tile: 15 mm proud of it."""
    prisms(p, CON_N, [(Matrix.Translation((0, 0, 0.0)), [(-0.42, -0.36), (0.38, -0.42), (0.43, 0.36), (0.1, 0.43), (-0.40, 0.38)], 0.128)], 0.006)
    cubes(p, "iron_dark", [((-0.26, -0.26, 0.10), (0.26, -0.21, 0.136)), ((-0.26, 0.21, 0.10), (0.26, 0.26, 0.136)), ((-0.26, -0.21, 0.10), (-0.21, 0.21, 0.136)), ((0.21, -0.21, 0.10), (0.26, 0.21, 0.136))]
          + [((-0.20 + 0.05 * i, -0.215, 0.105), (-0.176 + 0.05 * i, 0.215, 0.133)) for i in range(9)], 0.003)
    cubes(p, "plastic_black", [((-0.22, -0.22, 0.128), (0.22, 0.22, 0.1295))], 0)


@piece("kit.gatetower.road_apron")
def _(p):
    """The way in from the road, 8.0 wide and 6.0 deep, top falling from Z 0 at the gate (back edge, y = 0) to Z -0.13 at the road, 6 m out: ribbed concrete,
    dropped kerbs, two steel wheel strips, tyre-black, kerb returns each side."""
    def top(y):
        return 0.0 + 0.0 * y if y > -0.2 else -0.0225 * (-y - 0.2)
    for i in range(3):
        x0, x1 = -4 + 8 / 3 * i + 0.008, -4 + 8 / 3 * (i + 1) - 0.008
        for k in range(2):
            y0, y1 = -3 * (k + 1) + 0.008, -3 * k - 0.008
            nx, ny = 10, 34
            bm = bmesh.new()
            layer = bm.loops.layers.uv.new("UVMap")
            sd = p.rng.random() * 30
            grid = [[bm.verts.new((x0 + (x1 - x0) * a / nx, y0 + (y1 - y0) * b / ny, top(y0 + (y1 - y0) * b / ny) - 0.006 * (b % 2) - 0.012 * abs(noise.noise(Vector((a * 0.5 + sd, b * 0.2, 1)))))) for a in range(nx + 1)] for b in range(ny + 1)]
            for b in range(ny):
                for a in range(nx):
                    f = bm.faces.new((grid[b][a], grid[b][a + 1], grid[b + 1][a + 1], grid[b + 1][a]))
                    for loop in f.loops:
                        loop[layer].uv = loop.vert.co.xy
            rim = grid[0] + [r[-1] for r in grid[1:]] + grid[-1][-2::-1] + [r[0] for r in grid[-2:0:-1]]
            low = [bm.verts.new((v.co.x, v.co.y, -0.30)) for v in rim]
            for a in range(len(rim)):
                b = (a + 1) % len(rim)
                f = bm.faces.new((rim[b], rim[a], low[a], low[b]))
                for loop in f.loops:
                    loop[layer].uv = (loop.vert.co.x + loop.vert.co.y, loop.vert.co.z)
            finish_raw(p, bm, [CON_N if (i, k) == (2, 1) else CON], 30)
    for s in (-1, 1):  # tyre strips, set in the slab, and kerbs that drop towards the road
        beams(p, TREAD, [((s * 1.05, -5.9, top(-5.9) + 0.002), (s * 1.05, -0.25, 0.004), rect(0.55, 0.012), UP)], 0.002)
        for k in range(6):
            h0, h1 = 0.15 - 0.022 * k, 0.15 - 0.022 * (k + 1)
            y1, y0 = -k * 1.0 - 0.006, -(k + 1) * 1.0 + 0.006
            m = Matrix.Translation((s * 4.10 - 0.09, 0, 0)) @ SIDE
            prisms(p, CON_N if k % 2 else CON, [(m, [(y0, -0.30), (y1, -0.30), (y1, top(y1) + h0), (y0, top(y0) + h1)], 0.18)], 0.014)


@piece("kit.gatetower.kerb")
def _(p):
    """4 m of kerb and a strip of broken footpath outside the cordon: four kerb stones, 1.2 m deep, top at Z 0.12."""
    for i in range(4):
        z = 0.12 + p.rng.uniform(-0.012, 0.006)
        cubes(p, CON_N if i == 2 else CON, [((-2 + i + 0.006, -1.20, -0.25), (-1 + i - 0.006, -1.03, z))], 0.018, 3)
    slabs = []
    for i in range(8):
        for k in range(2):
            if (i, k) in ((3, 0), (6, 1)):
                continue
            slabs.append(((-2 + 0.5 * i + 0.006, -1.02 + 0.5 * k + 0.006, -0.02), (-2 + 0.5 * (i + 1) - 0.006, -1.02 + 0.5 * (k + 1) - 0.006, 0.105 + p.rng.uniform(-0.012, 0.010))))
    cubes(p, PAVE, slabs[::3], 0.007, 2)
    cubes(p, CON_N, slabs[1::3] + slabs[2::3], 0.007, 2)
    cubes(p, "gatetower_soil", [((-2, -1.03, -0.05), (2, 0.0, 0.075))], 0)


@piece("kit.gatetower.bollard")
def _(p):
    """A water-filled look is common, but these are steel pipe filled with concrete: 0.17 thick, 0.95 high, scraped by a van or two."""
    lean = Matrix.Rotation(math.radians(1.6), 4, "Y")
    first = len(p.objects)
    p.lathe([(0, -0.1), (0.084, -0.1), (0.084, 0.16)], HAZ_K, sides=28)
    p.lathe([(0.084, 0.16), (0.0845, 0.52)], HAZ, sides=28)
    p.lathe([(0.0845, 0.52), (0.084, 0.70)], HAZ_K, sides=28)
    p.lathe([(0.084, 0.70), (0.0835, 0.90), (0.074, 0.93), (0.05, 0.95), (0, 0.955)], HAZ, sides=28)
    p.lathe([(0.0855, 0.74), (0.0865, 0.745), (0.0865, 0.795), (0.0855, 0.80)], WHITE_BAND, sides=28)
    place(p, first, lean)
    p.lathe([(0, 0), (0.19, 0.0), (0.175, 0.030), (0.10, 0.045), (0, 0.045)], CON_N, sides=20)


WHITE_BAND = "steel_cream"
# The feeder: four cables side by side (offset, radius, slot). Mirrored, so that a run can be laid either way round.
FEED = ((-0.09, 0.017, "wire_black"), (-0.03, 0.013, "goods_orange"), (0.03, 0.013, "goods_orange"), (0.09, 0.017, "wire_black"))


@piece("kit.gatetower.cable_ramp")
def _(p):
    """Three lengths of rubber cable ramp with hinged lids, and the cables that run through and out at both ends. 3.2 x 0.6 x 0.075."""
    for i in range(3):
        x0 = -1.38 + 0.92 * i
        first = len(p.objects)
        prisms(p, "rubber", [(Matrix.Translation((x0 + 0.005, 0, 0)) @ SIDE, [(-0.29, 0), (0.29, 0), (0.29, 0.012), (0.145, 0.060), (-0.145, 0.060), (-0.29, 0.012)], 0.91)], 0.004)
        cubes(p, HAZ, [((x0 + 0.012, -0.13, 0.060), (x0 + 0.908, 0.13, 0.075))], 0.004)
        cubes(p, HAZ, [((x0 + 0.04 + 0.085 * k, -0.115, 0.074), (x0 + 0.075 + 0.085 * k, 0.115, 0.0785)) for k in range(10)], 0.001)
        beams(p, "rubber", [((x0 + 0.03 + 0.09 * k, s * 0.275, 0.021), (x0 + 0.03 + 0.09 * k, s * 0.155, 0.061), rect(0.03, 0.008), UP) for k in range(10) for s in (-1, 1)], 0.001)
        place(p, first, Matrix.Rotation(math.radians((i - 1) * 2.2), 4, "Z") @ Matrix.Translation((0, 0.02 * (i % 2), 0)))
    for y, r, m in FEED:
        for s in (-1, 1):
            cable(p, [(s * 1.30, y * 0.8, 0.03), (s * 1.50, y * 0.8, r), (s * 1.75, y * 1.1, r), (s * 1.95, y, r), (s * 2.2, y, r)], r, m)


def lay(p, line):
    """The four feeder cables, seam to seam. line(t) -> (point, sideways). They wander together, each a finger's width on its own so that none
    runs through its neighbour, and come back into file at both ends."""
    both = p.rng.uniform(0, 60)
    for k, (y, r, m) in enumerate(FEED):
        sd, pts = p.rng.uniform(0, 60), []
        for i in range(25):
            t = i / 24
            at, side = line(t)
            fade = math.sin(math.pi * t) ** 2
            w = y + fade * (0.13 * noise.noise(Vector((t * 2.6, both, 0.5))) + max(-0.014, min(0.014, 0.05 * noise.noise(Vector((t * 3.1, sd, k))))))
            pts.append((at[0] + side[0] * w, at[1] + side[1] * w, r + 0.0005))
        p.tube(pts, r, m, sides=10)


@piece("kit.gatetower.cable_run")
def _(p):
    """Two metres of the feeder: four loose cables along X. Both ends match the generator, the ramp, the bend and the pillar; lists stretch it to fit."""
    lay(p, lambda t: ((2 * t - 1, 0), (0, 1)))


@piece("kit.gatetower.cable_bend")
def _(p):
    """A quarter turn of the feeder, radius 1 m. It comes in along +X at the origin and leaves along +Y at (1, 1)."""
    lay(p, lambda t: ((math.sin(t * math.pi / 2), 1 - math.cos(t * math.pi / 2)), (-math.sin(t * math.pi / 2), math.cos(t * math.pi / 2))))


@piece("kit.gatetower.feeder_pillar")
def _(p):
    """The street-side power cabinet that the generators feed: folded steel on a cast plinth, two doors, louvres, a padlock. 0.95 x 0.60 x 1.62.
    Pivot: ground, centre of the plinth. The feeder comes in at (0, -1), along +Y."""
    m = GREY
    for a, b in (((-0.47, -0.30, -0.05), (-0.17, 0.30, 0.26)), ((0.17, -0.30, -0.05), (0.47, 0.30, 0.26)), ((-0.172, -0.06, -0.05), (0.172, 0.30, 0.26)), ((-0.172, -0.30, 0.13), (0.172, -0.05, 0.26))):
        cubes(p, CON, [(a, b)], 0.010, 2)
    cubes(p, "rubber", [((-0.171, -0.075, 0.0), (0.171, -0.055, 0.135))], 0)
    for y, r, c in FEED:
        cable(p, [(y, -1.0, r + 0.0005), (y, -0.70, r + 0.0005), (y * 1.1, -0.40, r + 0.0005), (y * 1.1, -0.22, r + 0.010), (y, -0.06, 0.055)], r, c)
        rods(p, "plastic_black", [((y, -0.080, 0.050), (y, -0.060, 0.055))], r * 1.7, 14)
    cubes(p, m, [((-0.43, -0.24, 0.255), (0.43, 0.24, 1.50))], 0.012, 3)
    prisms(p, m, [(Matrix.Translation((-0.475, 0, 0)) @ SIDE, [(-0.31, 1.495), (0.27, 1.495), (0.27, 1.535), (0.02, 1.60), (-0.02, 1.60), (-0.31, 1.525)], 0.95)], 0.006)
    for s in (-1, 1):
        a, b = sorted((s * 0.006, s * 0.405))
        cubes(p, m, [((a, -0.258, 0.31), (b, -0.238, 1.46))], 0.007, 2)
        cubes(p, "rubber", [((a - 0.006, -0.2420, 0.304), (b + 0.006, -0.2395, 1.466))], 0)
        cubes(p, "plastic_black", [((a + 0.07, -0.2595, z0), (b - 0.07, -0.2570, z0 + 0.17)) for z0 in (0.38, 1.22)], 0)
        beams(p, m, [((a + 0.06, -0.264, z0 + 0.012 + 0.029 * i), (b - 0.06, -0.264, z0 + 0.012 + 0.029 * i), rect(0.026, 0.0025), (0, -0.6, 0.8)) for z0 in (0.38, 1.22) for i in range(6)], 0)
        rods(p, FORGED, [((s * 0.409, -0.262, z), (s * 0.409, -0.262, z + 0.09)) for z in (0.42, 0.84, 1.26)], 0.009, 12)
        cubes(p, m, [((min(s * 0.4302, s * 0.434), -0.15, 1.16), (max(s * 0.4302, s * 0.434), 0.15, 1.40))], 0.001)
        beams(p, m, [((s * 0.438, -0.14, 1.18 + 0.032 * i), (s * 0.438, 0.14, 1.18 + 0.032 * i), rect(0.028, 0.0025), (s * 0.6, 0, 0.8)) for i in range(7)], 0)
    rods(p, GALV, [((0.045, -0.272, 0.80), (0.045, -0.272, 0.98))], 0.010, 14)
    discs(p, GALV, [((0.045, -0.257, z), FRONT) for z in (0.80, 0.98)], 0.013, 0.020, 14)
    cubes(p, GALV, [((-0.028, -0.268, 0.885), (0.034, -0.258, 0.915))], 0.002)
    p.tube(arc((-0.012, -0.274, 0.880), 0.014, 0, 180, 10), 0.0035, GALV, sides=8)
    cubes(p, "brass", [((-0.032, -0.281, 0.845), (0.008, -0.267, 0.882))], 0.003, 2)
    cubes(p, HAZ, [((-0.30, -0.2600, 0.98), (-0.12, -0.2575, 1.13))], 0.001)
    cubes(p, "sign_face", [((0.12, -0.2600, 1.02), (0.30, -0.2575, 1.13))], 0.001)
    hexes(p, FORGED, [((sx * 0.450, sy * 0.262, 0.262), UP) for sx in (-1, 1) for sy in (-1, 1)], 0.010, 0.010)
    rods(p, GALV, [((0.40, 0.262, -0.02), (0.40, 0.262, 1.30))], 0.008, 10)


@piece("kit.gatetower.generator")
def _(p):
    """A silenced diesel set on a skid, 2.6 x 1.1 x 1.75, on sleepers, with a drip tray, a day tank and its own fence chain gone."""
    x, y = 1.30, 0.55
    for s in (-1, 1):
        p.box((-1.35, s * 0.42 - 0.11, 0), (1.35, s * 0.42 + 0.11, 0.13), "wood_grey", bevel=0.012, grain="x", jitter=0.006, cuts=2)
    beams(p, GREY, [((-x, s * 0.44, 0.20), (x, s * 0.44, 0.20), ibeam(0.14, 0.09, 0.008, 0.010), UP) for s in (-1, 1)], 0.002)
    G = "gatetower_generator"
    cubes(p, G, [((-x, -y, 0.275), (x, y, 1.50))], 0.030, 3)
    cubes(p, G, [((-x + 0.05, -y + 0.05, 1.49), (x - 0.05, y - 0.05, 1.56))], 0.020, 2)
    doors = [(-1.18, -0.42), (-0.38, 0.38)]
    for s in (-1, 1):
        for a, b in doors:
            cubes(p, G, [((a, s * (y + 0.004) - 0.010, 0.36), (b, s * (y + 0.004) + 0.010, 1.42))], 0.007, 2)
            cubes(p, "rubber", [((a - 0.008, s * (y + 0.0005) - 0.002, 0.352), (b + 0.008, s * (y + 0.0005) + 0.002, 1.428))], 0)
            rods(p, FORGED, [((a, s * (y + 0.018), z), (a, s * (y + 0.018), z + 0.10)) for z in (0.45, 1.23)], 0.010, 10)
            cubes(p, "plastic_black", [((b - 0.11, s * (y + 0.018) - 0.006, 0.84), (b - 0.05, s * (y + 0.018) + 0.006, 0.96))], 0.004)
        cubes(p, "plastic_black", [((0.52, s * (y - 0.004) - 0.006, 0.42), (1.18, s * (y - 0.004) + 0.006, 1.34))], 0)
        beams(p, G, [((0.52, s * (y + 0.010), 0.46 + 0.062 * i), (1.18, s * (y + 0.010), 0.46 + 0.062 * i), rect(0.050, 0.003), (0, s * 0.62, 0.78)) for i in range(15)], 0)
        beams(p, G, [((0.50, s * (y + 0.008), z), (1.20, s * (y + 0.008), z), rect(0.030, 0.03)) for z in (0.40, 1.37)] + [((u, s * (y + 0.008), 0.39), (u, s * (y + 0.008), 1.38), rect(0.03, 0.03), (0, 1, 0)) for u in (0.505, 1.195)], 0.002)
    cubes(p, GREY, [((-x - 0.012, -0.36, 0.80), (-x + 0.01, 0.36, 1.34))], 0.004)
    cubes(p, "glass_dark", [((-x - 0.016, -0.28, 1.12), (-x - 0.011, 0.02, 1.27))], 0)
    discs(p, HAZ, [((-x - 0.012, 0.22, 1.20), (-1, 0, 0))], 0.045, 0.012, 24)
    discs(p, "goods_red", [((-x - 0.022, 0.22, 1.20), (-1, 0, 0))], 0.026, 0.026, 24, 0.95)
    hexes(p, FORGED, [((-x - 0.012, u, v), (-1, 0, 0)) for u in (-0.33, 0.33) for v in (0.83, 1.31)], 0.008, 0.006)
    p.tube([(0.62, 0.20, 1.54), (0.62, 0.20, 1.72), (0.62, 0.24, 1.80), (0.62, 0.40, 1.84)], 0.045, "gatetower_rebar", sides=16)
    p.lathe([(0.052, 1.55), (0.115, 1.55), (0.12, 1.565), (0.052, 1.58)], "gatetower_rebar", sides=24, origin=(0.62, 0.20, 0))
    p.lathe([(0, 1.555), (0.055, 1.555), (0.055, 1.60), (0.062, 1.605), (0.062, 1.625), (0, 1.63)], FORGED, sides=20, origin=(-0.8, -0.25, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.tube(arc((sx * 0.95, sy * 0.40, 1.58), 0.045, -30, 210, 12), 0.010, FORGED, sides=8)
    # Tray with an oil stain, a jerrycan, and the outgoing cables.
    cubes(p, GALV, [((-1.0, -0.40, 0.012), (1.0, 0.40, 0.020)), ((-1.0, -0.40, 0.012), (1.0, -0.395, 0.07)), ((-1.0, 0.395, 0.012), (1.0, 0.40, 0.07))], 0)
    for k, (v, r, m) in enumerate(FEED):
        u = -0.18 + 0.12 * k
        cable(p, [(-x + 0.02, u, 0.62), (-x - 0.10, u, 0.60), (-x - 0.16, u, 0.25), (-x - 0.20 - 0.03 * k, u * 0.9, r + 0.0005), (-x - 0.42, v * 1.2, r + 0.0005), (-x - 0.62, v, r + 0.0005), (-x - 0.80, v, r + 0.0005)], r, m)
    p.box((1.42, -0.42, 0.0), (1.60, -0.08, 0.44), "steel_green", bevel=0.035, segments=3)
    p.tube([(1.51, -0.34, 0.44), (1.51, -0.34, 0.475), (1.51, -0.17, 0.475), (1.51, -0.17, 0.44)], 0.010, "steel_green", sides=8)
    rods(p, FORGED, [((1.51, -0.39, 0.42), (1.51, -0.40, 0.475))], 0.026, 16)


@piece("kit.gatetower.water_point")
def _(p):
    """A tiled drinking water stand with a steel tank, three taps, a trough and two steel glasses on chains. 1.8 x 0.8 x 2.0."""
    cubes(p, CON_N, [((-0.95, -0.55, -0.05), (0.95, 0.45, 0.10))], 0.02, 2)
    cubes(p, "tile_wash", [((-0.85, -0.05, 0.09), (0.85, 0.38, 1.12)), ((-0.85, -0.42, 0.09), (0.85, -0.34, 0.52)), ((-0.85, -0.345, 0.09), (-0.77, -0.045, 0.52)), ((0.77, -0.345, 0.09), (0.85, -0.045, 0.52))], 0.008, 2)
    cubes(p, "floor_slate", [((-0.88, -0.45, 0.515), (0.88, -0.33, 0.545)), ((-0.89, -0.08, 1.115), (0.89, 0.41, 1.155))], 0.006, 2)
    cubes(p, CON_D, [((-0.775, -0.345, 0.09), (0.775, -0.045, 0.34))], 0)
    discs(p, "iron_dark", [((0.55, -0.2, 0.34), UP)], 0.045, 0.006, 20)
    cubes(p, "steel_bare", [((-0.62, 0.0, 1.20), (0.62, 0.36, 1.78))], 0.030, 3)
    cubes(p, "steel_bare", [((-0.40, 0.06, 1.775), (0.10, 0.30, 1.80))], 0.008, 2)
    cubes(p, GREY, [((s * 0.5 - 0.03, 0.02, 1.15), (s * 0.5 + 0.03, 0.34, 1.205)) for s in (-1, 1)], 0.003)
    for i, x in enumerate((-0.52, 0.0, 0.52)):
        rods(p, "brass", [((x, -0.04, 0.88), (x, -0.13, 0.88), 0.014), ((x, -0.13, 0.905), (x, -0.13, 0.835), 0.012), ((x, -0.115, 0.89), (x, -0.115, 0.935), 0.007)], 0.012, 14)
        t = 0.5 + 0.7 * i
        rods(p, "brass", [((x - 0.035 * math.cos(t), -0.115 - 0.035 * math.sin(t), 0.937), (x + 0.035 * math.cos(t), -0.115 + 0.035 * math.sin(t), 0.937))], 0.006, 10)
        discs(p, "steel_bare", [((x, -0.05, 0.88), FRONT)], 0.032, 0.006, 20)
    for x in (-0.28, 0.26):
        p.lathe([(0, 0.004), (0.028, 0.004), (0.030, 0.0), (0.038, 0.10), (0.040, 0.10), (0.036, 0.008), (0, 0.010)], "steel_bare", sides=24, origin=(x, -0.02, 1.155))
        cable(p, [(x + 0.04, -0.03, 1.20), (x + 0.08, -0.11, 1.12), (x + 0.10, -0.07, 0.98), (x + 0.10, -0.045, 1.05)], 0.003, "steel_bare")
    p.tube([(0.50, 0.40, 0.0), (0.50, 0.40, 1.5), (0.50, 0.40, 1.62), (0.45, 0.36, 1.66)], 0.013, GALV, sides=10)
    beams(p, GREY, [((s * 0.80, 0.30, 1.14), (s * 0.80, 0.30, 2.12), rect(0.04, 0.04), (0, 1, 0)) for s in (-1, 1)] + [((s * 0.80, 0.42, 2.10), (s * 0.80, -0.55, 2.22), rect(0.03, 0.03)) for s in (-1, 1)], 0.002)
    p.sheet(lambda u, v: ((u - 0.5) * 2.0, 0.50 - 1.15 * v, 2.12 + 0.125 * v + 0.016 * math.cos(u * 2.0 / 0.15 * math.tau)), 108, 4, "corrugated_iron", (2.0, 1.15), thickness=0.003)


@piece("kit.gatetower.guard_corner")
def _(p):
    """Where the guard really sits: a steel tube chair with a woven seat, a stool with a flask, a register on a clip board, a big faded umbrella
    in a concrete-filled tin. 2.6 across, 2.45 high."""
    first = len(p.objects)
    t = 0.0125
    for s in (-1, 1):
        p.tube([(s * 0.235, -0.24, 0.0), (s * 0.235, -0.24, 0.44), (s * 0.235, -0.20, 0.655), (s * 0.235, 0.0, 0.665), (s * 0.235, 0.22, 0.655)], t, "steel_blue", sides=12)
        p.tube([(s * 0.215, 0.26, 0.0), (s * 0.215, 0.20, 0.44), (s * 0.205, 0.27, 0.90), (s * 0.16, 0.285, 0.935), (0, 0.29, 0.945)], t, "steel_blue", sides=12)
        rods(p, "steel_blue", [((s * 0.232, -0.24, 0.20), (s * 0.217, 0.232, 0.20))], 0.009, 10)
        rods(p, "rubber", [((s * 0.235, -0.24, 0.0), (s * 0.235, -0.24, 0.025)), ((s * 0.215, 0.26, 0.0), (s * 0.215, 0.258, 0.025))], 0.017, 12)
    rods(p, "steel_blue", [((-0.235, y, 0.435), (0.235, y, 0.435)) for y in (-0.23, 0.20)] + [((s * 0.232, -0.23, 0.435), (s * 0.222, 0.20, 0.435)) for s in (-1, 1)] + [((-0.21, 0.223, 0.60), (0.21, 0.223, 0.60))], 0.011, 12)
    tape = []
    for i in range(12):
        x = -0.205 + 0.0373 * i
        tape.append([((x, -0.235 + 0.44 * k / 8, 0.448 - 0.024 * math.sin(math.pi * k / 8) + 0.004 * ((k + i) % 2)), (x, -0.235 + 0.44 * (k + 1) / 8, 0.448 - 0.024 * math.sin(math.pi * (k + 1) / 8) + 0.004 * ((k + 1 + i) % 2)), rect(0.034, 0.002)) for k in range(8)])
    for i in range(11):
        y = -0.215 + 0.040 * i
        z = 0.449 - 0.024 * math.sin(math.pi * (y + 0.235) / 0.44)
        tape.append([((-0.225 + 0.45 * k / 12, y, z + 0.004 * ((k + i + 1) % 2)), (-0.225 + 0.45 * (k + 1) / 12, y, z + 0.004 * ((k + i) % 2)), rect(0.036, 0.002)) for k in range(12)])
    for i in range(8):
        z = 0.635 + 0.037 * i
        y = 0.228 + 0.055 * (z - 0.6) / 0.33
        tape.append([((-0.21, y, z), (0.0, y + 0.018, z), rect(0.002, 0.033)), ((0.0, y + 0.018, z), (0.21, y, z), rect(0.002, 0.033))])
    beams(p, "cloth_green", [q for i, k in enumerate(tape) if i % 3 for q in k], 0)
    beams(p, "steel_cream", [q for i, k in enumerate(tape) if i % 3 == 0 for q in k], 0)
    place(p, first, Matrix.Translation((0.05, 0.05, 0)) @ Matrix.Rotation(math.radians(14), 4, "Z"))
    # Stool, flask, register.
    first = len(p.objects)
    p.box((-0.17, -0.15, 0.40), (0.17, 0.15, 0.425), "wood_grey", bevel=0.005, grain="x")
    for a in (-1, 1):
        for b in (-1, 1):
            p.box((a * 0.13 - 0.02, b * 0.11 - 0.02, 0), (a * 0.13 + 0.02, b * 0.11 + 0.02, 0.40), "wood_grey", bevel=0.004, grain="z")
        p.box((a * 0.13 - 0.012, -0.10, 0.16), (a * 0.13 + 0.012, 0.10, 0.195), "wood_grey", bevel=0.003, grain="y")
    p.lathe([(0, 0.425), (0.046, 0.425), (0.048, 0.435), (0.048, 0.62), (0.040, 0.635), (0.036, 0.645), (0.036, 0.70), (0.030, 0.71), (0, 0.71)], "goods_red", sides=26, origin=(0.09, 0.05, 0))
    p.lathe([(0.0485, 0.47), (0.0490, 0.475), (0.0490, 0.50), (0.0485, 0.505)], "steel_bare", sides=26, origin=(0.09, 0.05, 0))
    p.box((-0.14, -0.10, 0.426), (0.03, 0.12, 0.438), "sign_face", bevel=0.002, rot=(0, 0, 8))
    p.box((-0.145, -0.105, 0.438), (0.035, 0.125, 0.4405), "goods_green", bevel=0.001, rot=(0, 0, 8))
    place(p, first, Matrix.Translation((-0.55, -0.02, 0)) @ Matrix.Rotation(math.radians(-9), 4, "Z"))
    # Umbrella.
    c = Vector((0.55, 0.45, 0))
    p.lathe([(0, 0), (0.15, 0), (0.155, 0.01), (0.153, 0.32), (0.158, 0.325), (0.158, 0.335), (0.148, 0.335), (0.147, 0.29), (0, 0.29)], "gatetower_rebar", sides=32, origin=tuple(c))
    top = c + Vector((-0.16, -0.10, 2.32))
    rods(p, "wood_pale", [(c + Vector((0, 0, 0.25)), top)], 0.019, 14)
    ax = (top - c).normalized()
    m = Matrix.Translation(top) @ Vector((0, 0, 1)).rotation_difference(ax).to_matrix().to_4x4()
    R, n = 1.18, 8

    def canopy(u, v):
        t = math.tau * u
        f = abs((u * n) % 1 - 0.5) * 2            # 1 at a rib, 0 between two
        r = R * v * (0.955 + 0.045 * f)
        return tuple(m @ Vector((r * math.cos(t), r * math.sin(t), 0.06 - 0.36 * v ** 2.1 - 0.05 * (1 - f) * v ** 1.5)))
    for k in range(n):
        p.sheet(lambda u, v, k=k: canopy((k + u) / n, 0.02 + 0.98 * v), 10, 14, "gatetower_canopy" if k % 2 else "cloth", (0.9, 1.2), thickness=0.0016)
        p.sheet(lambda u, v, k=k: tuple(Vector(canopy((k + u) / n, 1.0)) - ax * (0.11 * v + 0.012 * v * math.sin(u * 19 + k)) - (m.to_3x3() @ Vector((math.cos(math.tau * (k + u) / n), math.sin(math.tau * (k + u) / n), 0))) * 0.012 * v), 10, 3, "cloth" if k % 2 else "gatetower_canopy", (0.9, 0.11), thickness=0.0016)
        t = math.tau * k / n
        p.tube([tuple(m @ Vector((r * math.cos(t), r * math.sin(t), 0.045 - 0.36 * (r / R) ** 2.1))) for r in [0.03 + (R - 0.02) * i / 8 for i in range(9)]], 0.004, "steel_bare", sides=8)
        q = 0.55
        rods(p, "steel_bare", [(m @ Vector((0.03 * math.cos(t), 0.03 * math.sin(t), -0.42)), m @ Vector((q * math.cos(t), q * math.sin(t), 0.035 - 0.36 * (q / R) ** 2.1)))], 0.0035, 8)
    rods(p, "plastic_black", [(top - ax * 0.45, top - ax * 0.39), (top + ax * 0.04, top + ax * 0.10)], 0.030, 16)


@piece("kit.gatetower.barricade_stack")
def _(p):
    """Six barricades leaning on each other, waiting: 2.1 x 1.2 x 1.2."""
    for i in range(6):
        first = len(p.objects)
        p.tube([(-0.98, 0, 0.02), (-0.98, 0, 1.03), (-0.94, 0, 1.08), (0.94, 0, 1.08), (0.98, 0, 1.03), (0.98, 0, 0.02)], 0.024, HAZ if i != 3 else OXIDE, sides=12)
        beams(p, HAZ if i != 3 else OXIDE, [((-0.97, 0, z), (0.97, 0, z), rect(0.03, 0.04)) for z in (0.17, 0.37)], 0.002)
        sd = i * 3.1
        p.sheet(lambda u, v, sd=sd: (-0.96 + 1.92 * u, 0.012 * math.sin(u * 7 + sd) * math.sin(v * 4 + 1) + 0.02 * math.exp(-((u - 0.4 - 0.1 * math.sin(sd)) ** 2 + (v - 0.4) ** 2) * 40), 0.47 + 0.56 * v), 26, 8, HAZ, (1.92, 0.56), thickness=0.004)
        if i in (0, 2):
            chevrons(p, -0.94, 0.94, 0.61, 0.85, -0.022, 0.36)
        beams(p, OXIDE, [((s * 0.98, -0.045, 0.02), (s * 0.98, 0.045, 0.02), angle(0.05, 0.006)) for s in (-1, 1)], 0.001)
        place(p, first, Matrix.Translation((p.rng.uniform(-0.06, 0.06), -0.40 + 0.115 * i, 0)) @ Matrix.Rotation(math.radians(p.rng.uniform(-2.5, 2.5)), 4, "Z") @ Matrix.Rotation(math.radians(-13 + 0.6 * i), 4, "X"))


@piece("kit.gatetower.planter")
def _(p):
    """A cast planter, 2.0 x 0.8 x 0.55, whitewashed at the rim, with dry earth and a tired hedge that somebody still waters."""
    w, d, h = 1.0, 0.40, 0.55
    for a, b in (((-w, -d, 0), (w, -d + 0.09, h)), ((-w, d - 0.09, 0), (w, d, h)), ((-w, -d + 0.09, 0), (-w + 0.09, d - 0.09, h)), ((w - 0.09, -d + 0.09, 0), (w, d - 0.09, h))):
        cubes(p, CON, [(a, b)], 0.018, 3)
    cubes(p, "wall_cream", [((-w - 0.006, -d - 0.006, h - 0.13), (w + 0.006, -d + 0.03, h + 0.004)), ((-w - 0.006, d - 0.03, h - 0.13), (w + 0.006, d + 0.006, h + 0.004)), ((-w - 0.006, -d + 0.03, h - 0.13), (-w + 0.03, d - 0.03, h + 0.004)), ((w - 0.03, -d + 0.03, h - 0.13), (w + 0.006, d - 0.03, h + 0.004))], 0.010, 2)
    p.sheet(lambda u, v: (-0.93 + 1.86 * u, -0.33 + 0.66 * v, h - 0.075 + 0.03 * noise.noise(Vector((u * 9, v * 4, 2)))), 30, 10, "gatetower_soil", (1.86, 0.66))
    stems, leaves = [], {"leaf_dark": [], "leaf_light": []}
    rng = p.rng
    for i in range(17):
        x, y = -0.84 + 0.105 * i + rng.uniform(-0.03, 0.03), rng.uniform(-0.16, 0.16)
        if i in (5, 6, 12):
            continue
        H = rng.uniform(0.32, 0.62)
        for _ in range(4):
            q = [Vector((x, y, h - 0.08))]
            dx, dy = rng.uniform(-0.16, 0.16), rng.uniform(-0.17, 0.17)
            for k in range(1, 5):
                q.append(Vector((x + dx * k / 4 + rng.uniform(-0.015, 0.015), y + dy * k / 4 + rng.uniform(-0.015, 0.015), h - 0.08 + H * k / 4)))
            stems.append(q)
            for _k in range(34):
                j = rng.randrange(1, 4)
                at = q[j].lerp(q[j + 1], rng.random())
                leaves["leaf_light" if rng.random() < 0.45 else "leaf_dark"].append((at, Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.9))).normalized(), rng.uniform(0.045, 0.085)))
    for q in stems:
        p.tube([tuple(v) for v in q], 0.0045, "bark", sides=8)
    for mat, items in leaves.items():
        bm = bmesh.new()
        layer = bm.loops.layers.uv.new("UVMap")
        for at, d, L in items:
            s = d.cross(Vector((0.2, 0.1, 1))).normalized() * L * 0.36
            n = s.cross(d).normalized() * L * 0.10
            v = [bm.verts.new(at + o) for o in (Vector(), d * L * 0.5 + s + n, d * L, d * L * 0.5 - s + n, d * L * 0.5 - n * 0.4)]
            for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 3), (2, 1, 3)):
                g = bm.faces.new([v[k] for k in f])
                for loop in g.loops:
                    loop[layer].uv = (loop.vert.co.x * 4, loop.vert.co.z * 4)
        finish_raw(p, bm, [mat], 60)


@piece("kit.gatetower.cable_drum")
def _(p):
    """A half used cable drum on chocks, 1.25 across, 0.85 wide."""
    first = len(p.objects)
    for s in (-1, 1):
        for i in range(8):  # boards sawn to the circle
            z = -0.625 + 0.157 * i
            zs = [max(-0.6245, z) + (min(0.6245, z + 0.153) - max(-0.6245, z)) * k / 5 for k in range(6)]
            e = [math.sqrt(0.625 ** 2 - v * v) for v in zs]
            p.extrude([(a, v) for a, v in zip(e, zs)] + [(-a, v) for a, v in zip(e[::-1], zs[::-1])], 0.040, "wood_grey" if (i + s) % 3 else "wood_dark", at=s * 0.40 - 0.02, bevel=0.003)
        p.tube(ringpts((0, s * 0.425, 0), 0.60, 44), 0.012, FORGED, sides=8, closed=True)
    rods(p, "wood_grey", [((0, -0.40, 0), (0, 0.40, 0))], 0.24, 32)
    turns = [((0.27 + 0.045 * L) * math.cos(t), -0.35 + 0.045 * (t / math.tau) % 0.70 if L % 2 == 0 else 0.35 - 0.045 * (t / math.tau) % 0.70, (0.27 + 0.045 * L) * math.sin(t)) for L in (3,) for t in [math.tau * i / 24 for i in range(24 * 15)]]
    rods(p, "wire_black", [((0, -0.375, 0), (0, 0.375, 0))], 0.385, 40)
    p.tube(turns, 0.022, "wire_black", sides=8)
    rods(p, FORGED, [((0.13 * math.cos(t), -0.44, 0.13 * math.sin(t)), (0.13 * math.cos(t), 0.44, 0.13 * math.sin(t))) for t in (0.3, 1.87, 3.44, 5.01)], 0.009, 8)
    place(p, first, Matrix.Translation((0, 0, 0.638)) @ Matrix.Rotation(0.5, 4, "Y"))
    for s in (-1, 1):
        for y in (-0.40, 0.40):
            prisms(p, "wood_pale", [(Matrix.Translation((0, y - 0.05, 0)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), [(s * 0.20, 0), (s * 0.42, 0), (s * 0.42, 0.13)], 0.10)], 0.004)


@piece("kit.gatetower.toolbox_pile")
def _(p):
    """The crew's corner: a steel site box, sacks, a coil of rope, spare couplers in a crate. 2.2 x 1.1 x 0.8."""
    cubes(p, "steel_worn_blue", [((-1.05, -0.35, 0.06), (0.05, 0.30, 0.62))], 0.010, 2)
    cubes(p, "steel_worn_blue", [((-1.075, -0.375, 0.60), (0.075, 0.325, 0.68))], 0.014, 2)
    cubes(p, GREY, [((x, -0.30, 0.0), (x + 0.08, 0.25, 0.062)) for x in (-0.95, -0.13)], 0.004)
    cubes(p, FORGED, [((-0.55, -0.392, 0.50), (-0.45, -0.374, 0.64)), ((-0.525, -0.410, 0.44), (-0.475, -0.388, 0.50))], 0.004)
    for x in (-1.056, 0.056):
        p.tube([(x, -0.12, 0.42), (x * 1.045, -0.12, 0.40), (x * 1.045, 0.08, 0.40), (x, 0.08, 0.42)], 0.008, FORGED, sides=8)
    for i, (x, y, z, r) in enumerate(((0.50, 0.05, 0.0, 4), (0.88, -0.02, 0.0, -12), (0.68, 0.03, 0.17, 8))):
        first = len(p.objects)

        def sack(u, v, i=i):
            a, b = math.tau * u, math.pi * v
            c = math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a))
            k = math.sin(b) ** 0.42
            w = 1 + 0.08 * noise.noise(Vector((a, b * 2, i * 5)))
            return -math.cos(b) * 0.36, c[0] * k * 0.20 * w, max(0.0, 0.095 + c[1] * k * 0.095 * w)
        p.sheet(sack, 32, 22, "jute", (0.8, 0.8), smooth=70)
        place(p, first, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r + 88), 4, "Z"))
    p.tube([(0.35 + (0.17 + 0.012 * math.sin(t * 0.37)) * math.cos(t), -0.48 + (0.17 + 0.012 * math.sin(t * 0.37)) * math.sin(t), 0.018 + 0.0125 * t / math.tau * (1 if t < 38 else 0.98)) for t in [i * 0.3 for i in range(168)]], 0.013, "jute", sides=8)


@piece("kit.gatetower.sandbag_row")
def _(p):
    """Eleven sandbags in two courses along a drain: 2.6 x 0.45 x 0.32."""
    for i in range(11):
        up = i >= 6
        x = -1.08 + 0.43 * (i - (5.5 if up else 0)) + (0.0 if not up else 0.0)
        first = len(p.objects)
        sd = p.rng.random() * 30

        def bag(u, v, sd=sd):
            a, b = math.tau * u, math.pi * v
            c = math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a))
            k = math.sin(b) ** 0.40
            w = 1 + 0.13 * noise.noise(Vector((a * 0.8, b * 1.8, sd)))
            crease = 0.006 * noise.noise(Vector((math.cos(b) * 2.2, a * 5.0, sd))) + 0.005 * noise.noise(Vector((math.cos(b) * 9, a * 3.0, sd + 7))) * abs(math.cos(b))
            return -math.cos(b) * 0.245, c[0] * (k * 0.165 * w + crease), 0.080 + c[1] * (k * 0.078 * w + crease * 0.6 * (c[1] > 0))
        p.sheet(bag, 26, 20, "gatetower_sandbag", (0.6, 0.6), smooth=70)
        for s in (-1, 1):  # the sewn end: a flat gathered ear with a line of twine through it
            def ear(u, v, s=s, sd=sd):
                w = 0.075 + 0.045 * v
                return s * (0.222 + 0.066 * v), (u - 0.5) * 2 * w, 0.078 - 0.020 * v * v + 0.007 * (0.4 + v) * math.sin(u * 19 + sd) + 0.012 * noise.noise(Vector((u * 3, v, sd)))
            p.sheet(ear, 14, 3, "gatetower_sandbag", (0.24, 0.07), thickness=0.005, smooth=60)
            p.tube([Vector(ear(k / 8, 0.45)) + Vector((0, 0, 0.006 if k % 2 else -0.002)) for k in range(9)], 0.0022, "jute", sides=4)
        place(p, first, Matrix.Translation((x, p.rng.uniform(-0.03, 0.03), 0.142 if up else 0.0)) @ Matrix.Rotation(math.radians(p.rng.uniform(-7, 7)), 4, "Z") @ Matrix.Rotation(math.radians(p.rng.uniform(-3, 3)), 4, "X"))
