"""Gate containment towers, part 4: the inspection hall and the covered walk at the foot of a tower.

A plain public building of the kind a works department puts up: verandah, sun shades, grilles, a counter, a queue rail, tanks and coolers on
the roof. All sizes are estimated. Pivot of the hall: ground, centre of the footprint, public side to -Y. The blank band takes the name."""
import math

from kit_gatetower_lib import (CON, CON_N, FORGED, GALV, GREY, OXIDE, beams, cast_slab, cubes, discs, handrail, hexes, ibeam, prisms, rect, rods)
from mathutils import Matrix
from pwkit import piece

W, F, B, G, T = 8.0, -2.6, 4.0, 0.45, 4.05     # half width, front wall, back wall, floor, top of wall


def window(p, x0, x1, z0, z1, y):
    """Steel frame, bars, frosted light behind, a sun shade over it."""
    cubes(p, GREY, [((x0 - 0.03, y - 0.02, z0 - 0.03), (x0 + 0.05, y + 0.14, z1 + 0.03)), ((x1 - 0.05, y - 0.02, z0 - 0.03), (x1 + 0.03, y + 0.14, z1 + 0.03)),
                    ((x0 + 0.05, y - 0.018, z1 - 0.05), (x1 - 0.05, y + 0.14, z1 + 0.03)), ((x0 + 0.05, y - 0.018, z0 - 0.03), (x1 - 0.05, y + 0.14, z0 + 0.05)),
                    (((x0 + x1) / 2 - 0.025, y + 0.02, z0 + 0.05), ((x0 + x1) / 2 + 0.025, y + 0.10, z1 - 0.05)), ((x0 + 0.05, y + 0.025, z1 - 0.48), (x1 - 0.05, y + 0.095, z1 - 0.44))], 0.004)
    cubes(p, "glass_window", [((x0 + 0.03, y + 0.075, z0 + 0.03), (x1 - 0.03, y + 0.082, z1 - 0.03))], 0)
    cubes(p, "glass_lit", [((x0 - 0.1, y + 0.60, z0 - 0.1), (x1 + 0.1, y + 0.61, z1 + 0.1))], 0)
    n = round((x1 - x0 - 0.1) / 0.11)
    rods(p, GREY, [((x0 + 0.05 + (x1 - x0 - 0.1) * i / n, y + 0.01, z0 + 0.03), (x0 + 0.05 + (x1 - x0 - 0.1) * i / n, y + 0.01, z1 - 0.03)) for i in range(1, n)], 0.007, 8)
    beams(p, GREY, [((x0, y + 0.01, z), (x1, y + 0.01, z), rect(0.006, 0.03)) for z in (z0 + (z1 - z0) * 0.33, z0 + (z1 - z0) * 0.66)], 0.001)


def ac(p, x, y, z):
    """A split cooler's outdoor unit on two brackets."""
    cubes(p, "steel_cream", [((x - 0.42, y - 0.42, z), (x + 0.42, y - 0.10, z + 0.58))], 0.015, 2)
    discs(p, "plastic_black", [((x - 0.12, y - 0.418, z + 0.29), (0, -1, 0))], 0.235, 0.012, 28, 0.97)
    for r in (0.07, 0.13, 0.19, 0.24):
        p.tube([(x - 0.12 + r * math.cos(math.tau * i / 24), y - 0.436, z + 0.29 + r * math.sin(math.tau * i / 24)) for i in range(24)], 0.004, "steel_cream", sides=8, closed=True)
    beams(p, GREY, [((x + s * 0.3, y, z - 0.02), (x + s * 0.3, y - 0.45, z - 0.02), rect(0.04, 0.04)) for s in (-1, 1)] + [((x + s * 0.3, y, z - 0.35), (x + s * 0.3, y - 0.40, z - 0.04), rect(0.03, 0.03)) for s in (-1, 1)], 0.002)
    p.tube([(x + 0.40, y - 0.2, z + 0.15), (x + 0.52, y - 0.12, z + 0.05), (x + 0.52, y - 0.03, z - 0.8)], 0.02, "plastic_white", sides=10)


@piece("kit.gatetower.hall")
def _(p):
    """Inspection hall, 16 x 9.2 m with its verandah, 4.6 m to the parapet, 6.2 m to the tanks. Floor 0.45 above the plaza."""
    wall = "gatetower_hall_wall"
    cubes(p, CON, [((-W - 0.12, F - 2.6, -0.2), (W + 0.12, B + 0.12, G - 0.03))], 0.02, 2)
    cubes(p, "floor_oxide", [((-W - 0.10, F - 2.55, G - 0.032), (W + 0.10, B, G))], 0.006)
    cubes(p, CON, [((-2.6, F - 2.6 - 0.35 * (2 - i), -0.2), (2.6, F - 2.55, 0.15 * (i + 1))) for i in range(2)], 0.012, 2)
    # Accessible ramp with its rail, along the front to the right.
    prisms(p, CON, [(Matrix(((1, 0, 0, 0), (0, 0, -1, F - 2.62), (0, 1, 0, 0), (0, 0, 0, 1))), [(2.8, -0.1), (8.2, -0.1), (8.2, 0.02), (3.4, G), (2.8, G)], 1.3)], 0.008)
    rods(p, GALV, [((3.4, F - 3.86, G + 0.9), (8.1, F - 3.86, 0.95)), ((3.4, F - 3.86, G + 0.5), (8.1, F - 3.86, 0.55))] + [((x, F - 3.86, 0.0), (x, F - 3.86, G + 0.9 - max(0, x - 3.4) * 0.085)) for x in (3.4, 5.0, 6.6, 8.1)], 0.021, 10)
    # Walls with real openings: windows, a double door, and the counter hatch.
    win = [(-7.0, -5.2, 1.35, 2.85), (5.2, 7.0, 1.35, 2.85)]
    door, hatch = (-1.3, 1.3, G, 2.85), [(-4.4, -2.2, 1.45, 2.65), (2.2, 4.4, 1.45, 2.65)]
    cast_slab(p, -W, W, G, T, F, 0.25, wall, (), (3.2,), [*win, *hatch, door], rough=0.003, step=0.5)
    first = len(p.objects)
    cast_slab(p, -W, W, G, T, -B, 0.25, wall, (), (3.2,), [(-6.6, -5.0, 1.6, 2.8), (-0.8, 0.8, 1.6, 2.8), (5.0, 6.6, 1.6, 2.8)], rough=0.003, step=0.5)
    for a, b in ((-6.6, -5.0), (-0.8, 0.8), (5.0, 6.6)):
        window(p, a, b, 1.6, 2.8, -B)
    ac(p, -3.2, -B, 2.2)
    ac(p, 3.0, -B, 2.2)
    for ob in p.objects[first:]:
        ob.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
    for s in (-1, 1):
        first = len(p.objects)
        d = (B - F) / 2
        cast_slab(p, -d + 0.01, d - 0.01, G, T, -W, 0.25, wall, (), (3.2,), [(-0.9, 0.9, 1.35, 2.85)], rough=0.003, step=0.5)
        window(p, -0.9, 0.9, 1.35, 2.85, -W)
        cubes(p, CON_N, [((-1.25, -W - 0.45, 3.02), (1.25, -W + 0.02, 3.11))], 0.01, 2)
        for ob in p.objects[first:]:
            ob.data.transform(Matrix.Translation((0, (B + F) / 2, 0)) @ Matrix.Rotation(math.radians(90 * s), 4, "Z"))
    for w in win:
        window(p, *w, F)
    cubes(p, CON_N, [((-W - 0.03, F - 0.03, G), (-1.4, F + 0.02, 1.15)), ((1.4, F - 0.03, G), (W + 0.03, F + 0.02, 1.15))], 0.008)
    # Counter hatches: stone ledge, glass with a speaking hole, roller shutter box, lit room.
    for x0, x1, z0, z1 in hatch:
        cubes(p, "floor_slate", [((x0 - 0.12, F - 0.38, z0 - 0.05), (x1 + 0.12, F + 0.30, z0))], 0.008, 2)
        cubes(p, "glass_window", [((x0, F + 0.10, z0), (x1, F + 0.108, z1))], 0)
        cubes(p, GREY, [((x0 - 0.06, F - 0.20, z1), (x1 + 0.06, F + 0.02, z1 + 0.22)), (((x0 + x1) / 2 - 0.02, F + 0.08, z0), ((x0 + x1) / 2 + 0.02, F + 0.13, z1))], 0.008, 2)
        cubes(p, "glass_lit", [((x0 - 0.1, F + 0.9, z0 - 0.1), (x1 + 0.1, F + 0.91, z1 + 0.1))], 0)
        discs(p, "steel_bare", [(((x0 * 3 + x1) / 4, F + 0.10, z0 + 0.45), (0, -1, 0)), (((x0 + x1 * 3) / 4, F + 0.10, z0 + 0.45), (0, -1, 0))], 0.09, 0.008, 20)
        cubes(p, "sign_face", [((x0 + 0.2, F - 0.03, z1 + 0.30), (x1 - 0.2, F - 0.005, z1 + 0.58))], 0.004)
        rods(p, "steel_bare", [((x0 + 0.1, F - 1.0 - 0.6 * k, z), (x1 - 0.1, F - 1.0 - 0.6 * k, z)) for k in range(2) for z in (G + 0.95, G + 0.5)] + [((x, F - 1.0 - 0.6 * k, G), (x, F - 1.0 - 0.6 * k, G + 0.95)) for k in range(2) for x in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.1)], 0.022, 12)
    # The door stands open: two steel leaves folded back, light inside.
    cubes(p, OXIDE, [((-1.33, F - 0.03, G), (-1.22, F + 0.28, 2.88)), ((1.22, F - 0.03, G), (1.33, F + 0.28, 2.88)), ((-1.22, F - 0.028, 2.78), (1.22, F + 0.28, 2.88))], 0.004)
    for s in (-1, 1):
        a, b = sorted((s * 1.18, s * 1.22))
        cubes(p, "steel_green", [((a, F - 0.98, G + 0.02), (b, F + 0.10, 2.76))], 0.004)
        cubes(p, "steel_green", [((min(s * 1.155, s * 1.18), F - 0.90, z), (max(s * 1.155, s * 1.18), F + 0.02, z + 0.62)) for z in (G + 0.15, G + 0.88, G + 1.60)], 0.008)
    cubes(p, "glass_lit", [((-1.6, F + 2.2, G), (1.6, F + 2.21, 3.0))], 0)
    cubes(p, "wall_cream", [((-1.7, F + 0.25, G - 0.01), (-1.6, F + 2.25, 3.2)), ((1.6, F + 0.25, G - 0.01), (1.7, F + 2.25, 3.2)), ((-1.6, F + 0.25, 3.0), (1.6, F + 2.25, 3.1))], 0)
    # Roof slab, verandah beam and posts, parapet, chajja lip.
    cubes(p, CON, [((-W - 0.55, F - 2.75, T), (W + 0.55, B + 0.55, T + 0.16)), ((-W - 0.55, F - 2.75, T - 0.10), (W + 0.55, F - 2.63, T + 0.005))], 0.014, 2)
    cubes(p, CON, [((-W, F - 2.40, T - 0.38), (W, F - 2.14, T + 0.005))], 0.012, 2)
    cubes(p, CON, [((x - 0.16, F - 2.43, G), (x + 0.16, F - 2.11, T - 0.37)) for x in (-7.8, -3.9, 3.9, 7.8, -1.6, 1.6)], 0.018, 2)
    cubes(p, CON_N, [((x - 0.23, F - 2.50, G - 0.005), (x + 0.23, F - 2.04, G + 0.28)) for x in (-7.8, -3.9, 3.9, 7.8, -1.6, 1.6)], 0.014, 2)
    cubes(p, wall, [((-W - 0.30, F - 2.5, T + 0.155), (W + 0.30, F - 2.35, T + 0.85)), ((-W - 0.30, B + 0.15, T + 0.155), (W + 0.30, B + 0.30, T + 0.85)),
                    ((-W - 0.30, F - 2.35, T + 0.155), (-W - 0.15, B + 0.15, T + 0.85)), ((W + 0.15, F - 2.35, T + 0.155), (W + 0.30, B + 0.15, T + 0.85))], 0.01)
    cubes(p, CON_N, [((-W - 0.36, F - 2.56, T + 0.845), (W + 0.36, F - 2.29, T + 0.92)), ((-W - 0.36, B + 0.09, T + 0.845), (W + 0.36, B + 0.36, T + 0.92)),
                     ((-W - 0.36, F - 2.29, T + 0.848), (-W - 0.09, B + 0.09, T + 0.918)), ((W + 0.09, F - 2.29, T + 0.848), (W + 0.36, B + 0.09, T + 0.918))], 0.01, 2)
    cubes(p, "sign_face", [((-4.2, F - 2.585, T + 0.14), (4.2, F - 2.50, T + 0.80))], 0.006)
    rods(p, "lamp_cool", [((x - 0.55, F - 1.2, T - 0.07), (x + 0.55, F - 1.2, T - 0.07)) for x in (-6, -3, 0, 3, 6)], 0.018, 10)
    cubes(p, "plastic_white", [((x - 0.6, F - 1.23, T - 0.05), (x + 0.6, F - 1.17, T + 0.002)) for x in (-6, -3, 0, 3, 6)], 0.004)
    # On the roof: two tanks, the pipes, a dish, spare rods left for a storey that never came.
    for x in (5.4, 6.8):
        prof, z = [(0, T + 0.55), (0.50, T + 0.55)], T + 0.62
        for _i in range(5):
            prof += [(0.525, z), (0.548, z + 0.03), (0.548, z + 0.075), (0.525, z + 0.105)]
            z += 0.16
        p.lathe([(0, T + 0.55), *prof[1:], (0.49, z + 0.06), (0.23, z + 0.17), (0.22, z + 0.22), (0, z + 0.23)], "tank_black", sides=40, origin=(x, 2.2, 0))
        cubes(p, "brick", [((x + s * 0.35 - 0.12, 1.7, T + 0.15), (x + s * 0.35 + 0.12, 2.7, T + 0.45)) for s in (-1, 1)], 0.006)
        cubes(p, CON, [((x - 0.62, 1.6, T + 0.45), (x + 0.62, 2.8, T + 0.55))], 0.01)
    p.tube([(6.8, 1.65, T + 0.72), (6.8, 1.45, T + 0.72), (6.8, 1.45, T + 0.22), (8.45, 1.45, T + 0.22), (8.52, 1.45, T + 0.2), (8.52, 1.45, 0.4)], 0.022, "plastic_white", sides=10)
    rods(p, FORGED, [((x + a, y + b, T + 0.14), (x + a + p.rng.uniform(-0.05, 0.05), y + b, T + 0.95 + p.rng.uniform(0, 0.35))) for x in (-7.8, -3.9) for y in (3.6, 0.0) for a in (-0.08, 0.08) for b in (-0.08, 0.08)], 0.009, 6)
    rods(p, GREY, [((s * (W + 0.1), F + 0.6, 0.1), (s * (W + 0.1), F + 0.6, T)) for s in (-1, 1)], 0.05, 14)
    for x in (-6.1, 6.1):  # benches in the verandah
        cubes(p, GREY, [((x - 0.9, F - 0.62, G + 0.42), (x + 0.9, F - 0.18, G + 0.45)), ((x - 0.9, F - 0.19, G + 0.52), (x + 0.9, F - 0.16, G + 0.85))], 0.006, 2)
        rods(p, GREY, [((x + s * 0.75, F - 0.55, G), (x + s * 0.75, F - 0.55, G + 0.42)) for s in (-1, 1)] + [((x + s * 0.75, F - 0.18, G), (x + s * 0.75, F - 0.18, G + 0.8)) for s in (-1, 1)], 0.02, 10)


@piece("kit.gatetower.walkway")
def _(p):
    """4 m of covered walk from the hall to the portal: tube posts, a barrel sheet roof, rails each side. 3.0 wide, runs along Y."""
    for x in (-1.45, 1.45):
        beams(p, GREY, [((x, y, 0.0), (x, y, 2.75), rect(0.10, 0.10)) for y in (-1.9, 1.9)] + [((x, -2.0, 2.72), (x, 2.0, 2.72), ibeam(0.14, 0.09, 0.008, 0.010))], 0.004)
        cubes(p, GREY, [((x - 0.13, y - 0.13, 0.0), (x + 0.13, y + 0.13, 0.015)) for y in (-1.9, 1.9)], 0.003)
        hexes(p, FORGED, [((x + a, y + b, 0.015), (0, 0, 1)) for y in (-1.9, 1.9) for a in (-0.09, 0.09) for b in (-0.09, 0.09)], 0.014)
    handrail(p, [(-1.45, -1.85, 0), (-1.45, 1.85, 0)], posts=3, toe=False)
    handrail(p, [(1.45, -1.85, 0), (1.45, 1.85, 0)], posts=3, toe=False)
    for y in (-1.9, 0.0, 1.9):
        pts = [(-1.45 + 2.9 * i / 10, y, 2.80 + 0.42 * math.sin(math.pi * i / 10)) for i in range(11)]
        beams(p, GREY, [(a, b, rect(0.05, 0.06)) for a, b in zip(pts, pts[1:])], 0)
    beams(p, GREY, [((-1.45, y, 2.76), (1.45, y, 2.76), rect(0.04, 0.05)) for y in (-1.9, 1.9)], 0.002)
    p.sheet(lambda u, v: ((v - 0.5) * 3.5, (u - 0.5) * 4.06, 2.86 + 0.44 * math.sin(math.pi * v) + 0.017 * math.cos(u * 4.06 / 0.15 * math.tau)), 210, 16, "corrugated_iron", (4.06, 3.7), thickness=0.004)
    rods(p, "lamp_cool", [((0, -0.6, 2.70), (0, 0.6, 2.70))], 0.018, 10)
    cubes(p, "plastic_white", [((-0.03, -0.65, 2.715), (0.03, 0.65, 2.785))], 0.004)
