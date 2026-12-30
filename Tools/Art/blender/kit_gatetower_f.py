"""Gate containment towers, part 6: services and scaffold bolted on over the years: riser, coolers, instruments, bamboo and nets.

Sources and estimates: see kit_gatetower.py. Pivot: wall plane, bottom centre. Racks are hung at least 2.3 m above a walk so that a person
can pass below. The debris net is real strands (22 mm mesh), so it needs no opacity mask."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from kit_gatetower import LANE
from kit_gatetower_lib import (FORGED, GALV, GREY, HAZ, OXIDE, ROPE, arc, bamboo, beams, cubes, discs, hexes, ibeam, ladder, lashings, prisms, rect, ringpts, rods)
from kit_tower_lib import finish_raw, place
from kit_gatetower_lib import piece

FRONT, UP = (0, -1, 0), (0, 0, 1)
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
WIRE, WHITE = "wire_black", "plastic_white"


def cable(p, pts, r=0.009, mat=WIRE, sag=0.0):
    """A soft cable through points: rounded by Chaikin's cutting, with an optional drip loop's worth of sag in the middle."""
    q = [Vector(v) for v in pts]
    if sag:
        for i in range(1, len(q) - 1):
            q[i].z -= sag
    for _ in range(3):
        q = [q[0]] + [a.lerp(b, t) for a, b in zip(q, q[1:]) for t in (0.25, 0.75)] + [q[-1]]
    p.tube([tuple(v) for v in q], r, mat, sides=8)


def ubolt(p, c, r, along, out):
    """A U-bolt round a pipe of radius r at c. 'along' is the pipe's direction, 'out' points to the nuts."""
    c, a, o = Vector(c), Vector(along).normalized(), Vector(out).normalized()
    s = a.cross(o)
    k = r + 0.006
    pts = [c + s * k + o * (r + 0.035)] + [c + s * k * math.cos(t) - o * k * math.sin(t) for t in [math.pi * i / 10 for i in range(11)]] + [c - s * k + o * (r + 0.035)]
    p.tube([tuple(v) for v in pts], 0.005, FORGED, sides=8)
    hexes(p, FORGED, [(c + s * e * k + o * (r + 0.008), o) for e in (-1, 1)], 0.009, 0.008)


def gland(p, at, down=(0, 0, -1), r=0.011):
    at, d = Vector(at), Vector(down)
    rods(p, "plastic_black", [(at, at + d * 0.028, r), (at + d * 0.006, at + d * 0.016, r * 1.35)], r, 10)
    return at + d * 0.028


# ------------------------------------------------------------ riser
def riser(p, lane, landing):
    """One lift of the service riser, 2.9 x 1.35 x 4.00: two coolant mains and a cable tray against the wall, and a caged ladder that stands
    out in front of the collar girders. landing: the cage only starts 2.2 m up, so that a person can step in."""
    x, y = LANE[lane], -0.58
    ladder(p, x, y, 0.0, 3.98, start=2.2 if landing else 0.0)
    beams(p, GALV, [((x + s * 0.21, 0.02, z), (x + s * 0.21, y, z), rect(0.05, 0.010)) for s in (-1, 1) for z in (0.45, 1.75, 2.80)] + [((x - 0.21, -0.30, z), (x + 0.21, -0.30, z), rect(0.010, 0.05)) for z in (0.45, 1.75, 2.80)], 0.001)
    cubes(p, GALV, [((x + s * 0.21 - 0.05, -0.012, z - 0.06), (x + s * 0.21 + 0.05, 0.006, z + 0.06)) for s in (-1, 1) for z in (0.45, 1.75, 2.80)], 0.002)
    if landing:
        cubes(p, GALV, [((x - 0.24, y - 0.05, -0.002), (x + 0.24, y + 0.05, 0.012))], 0.002)
    for cx, r, m, zj in ((0.05, 0.11, GREY, 1.62), (0.42, 0.085, "steel_blue", 2.02)):
        rods(p, m, [((cx, -0.19, 0.0), (cx, -0.19, 4.0))], r, 24)
        rods(p, m, [((cx, -0.19, zj + d), (cx, -0.19, zj + d + 0.030)) for d in (0.0, 0.036)], r * 1.55, 26)
        rods(p, "rubber", [((cx, -0.19, zj + 0.030), (cx, -0.19, zj + 0.036))], r * 1.35, 24)
        hexes(p, FORGED, [((cx + r * 1.3 * math.cos(t), -0.19 + r * 1.3 * math.sin(t), zj + 0.066), UP) for t in [math.tau * i / 8 for i in range(8)]], 0.012)
        for z in (0.95, 2.95):  # saddle: a bracket off the wall and a strap round the pipe
            cubes(p, OXIDE, [((cx - r - 0.03, -0.19, z - 0.03), (cx + r + 0.03, 0.0, z + 0.03))], 0.004)
            p.tube([(cx + (r + 0.004) * math.cos(t), -0.19 - (r + 0.004) * math.sin(t), z) for t in [math.pi * i / 14 for i in range(15)]], 0.008, GALV, sides=8)
            hexes(p, FORGED, [((cx + s * (r + 0.004), -0.19, z), (0, 0, 1)) for s in (-1, 1)], 0.010)
    cubes(p, GALV, [((0.78, -0.16, 0.0), (0.785, -0.06, 4.0)), ((1.20, -0.16, 0.0), (1.205, -0.06, 4.0))] + [((0.78, -0.075, 0.1 + 0.25 * i), (1.205, -0.06, 0.14 + 0.25 * i)) for i in range(16)] + [((0.76, -0.07, z), (1.225, 0.0, z + 0.05)) for z in (0.6, 2.2, 3.4)], 0.001)
    runs = [[(0.84 + 0.055 * i + 0.008 * noise.noise(Vector((i, z * 1.1, 1))) * (0 if z in (0.0, 4.0) else 1), -0.10 - 0.012 * (i % 2), z) for z in [0.5 * k for k in range(9)]] for i in range(6)]
    for i, q in enumerate(runs):
        p.tube(q, 0.020 + 0.004 * (i % 3), WIRE, sides=8)
    if landing:
        cubes(p, GREY, [((1.02, -0.34, 1.35), (1.42, -0.165, 1.95)), ((1.03, -0.356, 1.36), (1.41, -0.342, 1.94))], 0.008, 2)
        cubes(p, FORGED, [((1.395, -0.366, 1.62), (1.408, -0.350, 1.70)), ((1.022, -0.362, 1.45), (1.034, -0.345, 1.53)), ((1.022, -0.362, 1.77), (1.034, -0.345, 1.85))], 0.002)
        cubes(p, "sign_face", [((1.12, -0.3585, 1.72), (1.32, -0.355, 1.84))], 0.001)
        for i in range(3):
            q = gland(p, (1.10 + 0.09 * i, -0.25, 1.35))
            cable(p, [q, (1.10 + 0.09 * i, -0.25, 1.12), (1.02 + 0.05 * i, -0.20, 1.0), (0.98 + 0.055 * i, -0.13, 0.85)], 0.012)


for _l in ("a", "b"):
    for _n, _f in (("riser_" + _l, False), ("riser_" + _l + "_landing", True)):
        piece("kit.gatetower." + _n)(lambda p, k=_l, f=_f: riser(p, k, f))


# ------------------------------------------------------------ coolers
def cooler(p, wide):
    """Fans on a finned coil in a folded steel case with louvred cheeks and screwed access doors, on brackets. 3.5 or 1.8 x 1.3 x 2.75."""
    w, y0, y1, h = (1.72 if wide else 0.88), -1.10, -0.35, 2.55
    fans = (-0.87, 0.87) if wide else (0.0,)
    cubes(p, GALV, [((-w, y0, h), (w, y1, h + 0.05)), ((-w, y0, 0.07), (w, y1, 0.12)), ((-w, y0, 1.31), (w, y1, 1.36))] + ([((-0.03, y0, 0.12), (0.03, y1, h))] if wide else [])
          + [((s * w - (0.05 if s > 0 else 0), y, 0.12), (s * w + (0.05 if s < 0 else 0), y + 0.05, h)) for s in (-1, 1) for y in (y0, y1 - 0.05)], 0.004)
    # Cheeks: louvres above, a screwed door below.
    for s in (-1, 1):
        beams(p, GALV, [((s * (w - 0.022), y0 + 0.05, 1.42 + 0.062 * i), (s * (w - 0.022), y1 - 0.05, 1.42 + 0.062 * i), rect(0.050, 0.0025), (s * 0.55, 0, 0.84)) for i in range(18)], 0)
        cubes(p, "plastic_black", [((s * (w - 0.075) - 0.004, y0 + 0.05, 1.36), (s * (w - 0.075) + 0.004, y1 - 0.05, h))], 0)
        cubes(p, GALV, [((s * (w - 0.012) - 0.010, y0 + 0.052, 0.13), (s * (w - 0.012) + 0.010, y1 - 0.052, 1.30))], 0.004)
        cubes(p, GALV, [((s * w - 0.006, y0 + 0.10, 0.20), (s * w + 0.006, y1 - 0.10, 1.22))], 0.006, 2)
        hexes(p, FORGED, [((s * (w + 0.006), y, z), (s, 0, 0)) for y in (y0 + 0.125, y1 - 0.125) for z in (0.24, 0.71, 1.18)], 0.007, 0.006)
        rods(p, FORGED, [((s * (w + 0.005), y1 - 0.18, 0.71), (s * (w + 0.030), y1 - 0.18, 0.71), 0.016)], 0.016, 14)
        cubes(p, FORGED, [((s * (w + 0.030) - 0.006, y1 - 0.190, 0.64), (s * (w + 0.030) + 0.006, y1 - 0.170, 0.73))], 0.002)
    n = round((2 * w - 0.1) / 0.030)
    cubes(p, "steel_bare", [((-w + 0.05 + i * 0.030, y1 - 0.16, 0.13), (-w + 0.054 + i * 0.030, y1 - 0.01, h - 0.01)) for i in range(n)], 0)
    arms = (-1.4, 0, 1.4) if wide else (-0.62, 0.62)
    beams(p, OXIDE, [((x, 0.0, 0.0), (x, y0 - 0.05, 0.0), ibeam(0.14, 0.12, 0.008, 0.012)) for x in arms] + [((x, 0.0, h), (x, y1, h), rect(0.08, 0.08)) for x in arms[::len(arms) - 1]], 0.003)
    prisms(p, OXIDE, [(Matrix.Translation((x - 0.008, 0, 0)) @ SIDE, [(-0.02, -0.07), (-0.95, -0.07), (-0.02, -0.72)], 0.016) for x in arms], 0.002)
    cubes(p, OXIDE, [((x - 0.11, -0.022, -0.80), (x + 0.11, 0.0, 0.14)) for x in arms], 0.003)
    hexes(p, FORGED, [((x + i * 0.075, -0.022, z), FRONT) for x in arms for i in (-1, 1) for z in (-0.72, -0.45, 0.06)], 0.018)
    screws = []
    for cx in fans:
        for cz in (0.715, 1.955):
            q = (cx, y0, cz)
            ob = p.lathe([(0.55, 0.02), (0.55, -0.02), (0.50, -0.12), (0.485, -0.12), (0.485, 0.02)], GREY, sides=40)
            ob.data.transform(Matrix.Translation(q) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
            front = Matrix(((1, 0, 0, cx), (0, 0, -1, y0), (0, 1, 0, cz), (0, 0, 0, 1)))
            hole = [(0.535 * math.cos(math.tau * i / 36), 0.535 * math.sin(math.tau * i / 36)) for i in range(36)]
            pl = p.extrude([(-0.82, -0.59), (0.82, -0.59), (0.82, 0.59), (-0.82, 0.59)], 0.008, GALV, bevel=0, holes=[hole])
            pl.data.transform(Matrix.Translation((cx, y0 + 0.004, cz)))
            screws += [((cx + a, y0 + 0.004, cz + b), FRONT) for a in (-0.78, 0, 0.78) for b in (-0.555, 0.555)] + [((cx + a, y0 + 0.004, cz), FRONT) for a in (-0.78, 0.78)]
            t0 = p.rng.uniform(0, 1)
            for b in range(7):
                a = t0 + math.tau * b / 7

                def blade(u, v, a=a):
                    rr, tt = 0.11 + 0.35 * u, a + (v - 0.5) * 0.62
                    return tuple(front @ Vector((rr * math.cos(tt), rr * math.sin(tt), 0.02 + (v - 0.5) * 0.13)))
                p.sheet(blade, 4, 4, "plastic_black", (0.3, 0.2), thickness=0.008)
            rods(p, GREY, [((cx, y0 - 0.05, cz), (cx, y0 + 0.2, cz))], 0.115, 20)
            for r in (0.12, 0.165, 0.21, 0.255, 0.30, 0.345, 0.39, 0.435, 0.48):
                p.tube(ringpts((cx, y0 - 0.125, cz), r, 28), 0.0028, GALV, sides=8, closed=True)
            rods(p, GALV, [((cx, y0 - 0.128, cz), (cx + 0.5 * math.cos(t), y0 - 0.12, cz + 0.5 * math.sin(t))) for t in [math.tau * i / 6 for i in range(6)]], 0.005, 6)
    hexes(p, FORGED, screws, 0.007, 0.005)
    # Flow and return stubs with flanged joints, lagging bands, and a drain with a wet end.
    e = w - 0.22
    for x, r, m in ((e, 0.045, GREY), (e - 0.22, 0.045, "steel_blue")):
        p.tube([(x, -0.62, h + 0.05), (x, -0.62, h + 0.16), (x, -0.56, h + 0.22), (x, -0.20, h + 0.22), (x, -0.13, h + 0.15), (x, -0.13, -0.7)], r, m, sides=16)
        rods(p, m, [((x, -0.62, h + 0.075), (x, -0.62, h + 0.095)), ((x, -0.62, h + 0.100), (x, -0.62, h + 0.120)), ((x, -0.13, 1.40), (x, -0.13, 1.42)), ((x, -0.13, 1.425), (x, -0.13, 1.445))], 0.085, 20)
        hexes(p, FORGED, [((x + 0.068 * math.cos(t), y + 0.068 * math.sin(t), z), UP) for y, z in ((-0.62, h + 0.12), (-0.13, 1.445)) for t in [math.tau * i / 6 for i in range(6)]], 0.008)
    p.tube([(-e, -0.70, 0.07), (-e, -0.70, -0.10), (-e, -0.62, -0.16), (-e, -0.12, -0.20), (-e, -0.07, -0.28), (-e, -0.07, -0.75)], 0.016, WHITE, sides=10)
    cubes(p, GREY, [((w - 0.42, y0 - 0.16, 0.2), (w - 0.10, y0 - 0.012, 0.42)), ((w - 0.41, y0 - 0.168, 0.21), (w - 0.11, y0 - 0.158, 0.41))], 0.006, 2)
    q = gland(p, (w - 0.26, y0 - 0.09, 0.20))
    cable(p, [q, (w - 0.26, y0 - 0.09, 0.02), (w - 0.20, y0 + 0.10, -0.06), (w - 0.18, -0.40, 0.08), (w - 0.14, -0.05, 0.02)], 0.011)


piece("kit.gatetower.cooling_rack")(lambda p: cooler(p, True))
piece("kit.gatetower.cooling_rack_single")(lambda p: cooler(p, False))


# ------------------------------------------------------------ instruments
PIPE = 0.030


def rack(p, x0, x1, levels, y=-0.55, top=2.75):
    """A pipe frame held off the wall: uprights, cross pipes in U-bolts, wall plates with bolts, a cable tray along the foot."""
    ups = (x0 + 0.2, x1 - 0.2)
    rods(p, GALV, [((x, y, 0.0), (x, y, top)) for x in ups] + [((x0, y - 2 * PIPE - 0.004, z), (x1, y - 2 * PIPE - 0.004, z)) for z in levels] + [((x, 0, z), (x, y, z)) for x in ups for z in (0.35, 2.45)] + [((x, 0, 2.40), (x, y, 1.45)) for x in ups], PIPE, 14)
    rods(p, "plastic_black", [((x, y, z), (x, y, z + d)) for x in ups for z, d in ((0, -0.006), (top, 0.006))], PIPE * 1.04, 14)
    for x in ups:
        for z in levels:
            ubolt(p, (x, y, z), PIPE, UP, (0, -1, 0))
            cubes(p, GALV, [((x - 0.055, y - PIPE - 0.006, z - 0.055), (x + 0.055, y - PIPE, z + 0.055))], 0.002)
    cubes(p, OXIDE, [((x - 0.13, -0.022, z - 0.13), (x + 0.13, 0.0, z + 0.13)) for x in ups for z in (0.35, 2.45)], 0.004)
    hexes(p, FORGED, [((x + a, -0.022, z + b), FRONT) for x in ups for z in (0.35, 2.45) for a in (-0.09, 0.09) for b in (-0.09, 0.09)], 0.013)
    t = 0.16
    cubes(p, GALV, [((x0 + 0.1, -0.30, t), (x1 - 0.1, -0.12, t + 0.003)), ((x0 + 0.1, -0.303, t), (x1 - 0.1, -0.30, t + 0.05)), ((x0 + 0.1, -0.12, t), (x1 - 0.1, -0.117, t + 0.05))], 0)
    rods(p, WIRE, [((x0 + 0.12, -0.28 + 0.032 * i, t + 0.016), (x1 - 0.12, -0.28 + 0.032 * i, t + 0.016)) for i in range(5)], 0.011, 8)
    rods(p, GALV, [((x, 0, t - 0.012), (x, -0.31, t - 0.012)) for x in ups], 0.014, 10)


def to_tray(p, at, dx=0.0, r=0.008):
    """From a gland under an instrument: down into a drip loop, up, and over into the tray."""
    q = gland(p, at)
    z = min(q.z - 0.10, 0.34)
    cable(p, [q, q + Vector((0, 0.01, -0.10)), (q.x + dx * 0.4, q.y + 0.10, z - 0.12), (q.x + dx * 0.8, -0.36, z - 0.02), (q.x + dx, -0.24, 0.24), (q.x + dx + 0.06, -0.21, 0.185)], r)


def radome(p, x, y, z):
    o = (x, y, z)
    p.lathe([(0, 0.0), (0.34, 0.0), (0.345, 0.012), (0.345, 0.028), (0.335, 0.036), (0, 0.036)], GREY, sides=40, origin=o, bevel=0)
    prof = [(0.300, 0.034), (0.318, 0.040), (0.322, 0.060), (0.322, 0.330), (0.329, 0.334), (0.329, 0.352), (0.322, 0.356)] + [(0.322 * math.cos(t), 0.40 + 0.36 * math.sin(t)) for t in [math.pi / 2 * i / 11 for i in range(12)]]
    p.lathe(prof, WHITE, sides=44, origin=o)
    hexes(p, FORGED, [((x + 0.333 * math.cos(t), y + 0.333 * math.sin(t), z + 0.028), UP) for t in [math.tau * i / 12 for i in range(12)]], 0.007, 0.006)
    for a in range(6):  # segmented lightning strips over the skin
        t = math.tau * a / 6 + 0.2
        cubes_at = [(Vector((x + 0.322 * math.cos(b) * math.cos(t), y + 0.322 * math.cos(b) * math.sin(t), z + 0.40 + 0.36 * math.sin(b))), Vector((math.cos(b) * math.cos(t), math.cos(b) * math.sin(t), math.sin(b)))) for b in [0.1 + 1.25 * i / 9 for i in range(10)]]
        discs(p, "steel_bare", cubes_at, 0.009, 0.002, 8, 0.9)
    discs(p, "plastic_black", [((x + 0.27 * math.cos(t), y + 0.27 * math.sin(t), z), (0, 0, -1)) for t in (0.4, 2.5, 4.6)], 0.008, 0.002, 10)
    rods(p, GREY, [((x, y, z - 0.10), (x, y, z), 0.085)], 0.08, 20)


def array(p, x, z, yaw, tilt, y=-0.61):
    """A flat antenna: a skinned face in a tray with cooling fins, on a slotted tilt bracket."""
    first = len(p.objects)
    p.box((-0.23, -0.085, -0.42), (0.23, -0.055, 0.42), WHITE, bevel=0.018, segments=3)
    p.box((-0.238, -0.058, -0.428), (0.238, 0.0, 0.428), "steel_cream", bevel=0.006)
    cubes(p, "steel_cream", [((-0.20 + 0.04 * i, 0.0, -0.36), (-0.195 + 0.04 * i, 0.045, 0.36)) for i in range(11)], 0)
    hexes(p, FORGED, [((s * 0.222, -0.0855, v), FRONT) for s in (-1, 1) for v in (-0.39, -0.13, 0.13, 0.39)], 0.0045, 0.003)
    cubes(p, "sign_face", [((0.08, -0.0865, -0.375), (0.18, -0.0848, -0.325))], 0)
    ports = [(-0.12, -0.02, -0.428), (0.02, -0.02, -0.428)]
    m = Matrix.Translation((x, y - 0.11, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
    place(p, first, m)
    # Two forked brackets: one carries, the other has a curved slot for the tilt.
    for h in (-0.26, 0.26):
        a = m @ Vector((0, 0.045, h))
        cubes(p, GALV, [((a.x + s * 0.05 - 0.004, min(a.y, y - 0.01) - 0.01, a.z - 0.045), (a.x + s * 0.05 + 0.004, y + 0.035, a.z + 0.045)) for s in (-1, 1)], 0.002)
        rods(p, FORGED, [((a.x - 0.07, a.y + 0.015, a.z), (a.x + 0.07, a.y + 0.015, a.z))], 0.008, 10)
    return [m @ Vector(q) for q in ports]


def camera(p, x, z, yaw, tilt, y=-0.61):
    """A sealed camera: hood, a recessed lens behind glass, a wiper, on a pan and tilt head."""
    first = len(p.objects)
    p.box((-0.115, -0.30, -0.10), (0.115, 0.20, 0.10), "steel_cream", bevel=0.012, segments=2)
    p.box((-0.130, -0.40, 0.100), (0.130, 0.16, 0.106), "steel_cream", bevel=0.002)                       # sun hood
    cubes(p, "steel_cream", [((s * 0.127 - 0.003, -0.38, 0.0), (s * 0.127 + 0.003, 0.14, 0.103)) for s in (-1, 1)], 0.001)
    ring = [(0.088, 0.0), (0.088, 0.030), (0.080, 0.034), (0.070, 0.030), (0.066, 0.004), (0.058, -0.030), (0.034, -0.050), (0.0, -0.050)]
    ob = p.lathe(ring, "plastic_black", sides=36)
    ob.data.transform(Matrix.Translation((0, -0.30, -0.005)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    ob = p.lathe([(0, 0.008), (0.020, 0.0065), (0.040, 0.0), (0.058, -0.012)], "glass_dark", sides=32)
    ob.data.transform(Matrix.Translation((0, -0.30, -0.005)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    rods(p, FORGED, [((0.075, -0.325, -0.085), (0.075, -0.335, -0.085), 0.010), ((0.075, -0.334, -0.085), (0.005, -0.334, -0.045), 0.0035)], 0.004, 8)
    cubes(p, "rubber", [((-0.045, -0.338, -0.060), (0.045, -0.332, -0.052))], 0.001)
    hexes(p, FORGED, [((u * 0.098, 0.20, v * 0.084), (0, 1, 0)) for u in (-1, 1) for v in (-1, 1)], 0.006, 0.004)
    m = Matrix.Translation((x, y - 0.20, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
    place(p, first, m)
    c = m @ Vector((0, 0, -0.10))
    p.lathe([(0, -0.17), (0.060, -0.17), (0.070, -0.16), (0.070, -0.07), (0.052, -0.055), (0.040, 0.01), (0, 0.01)], GREY, sides=24, origin=tuple(c))
    beams(p, GALV, [((c.x, c.y, c.z - 0.185), (c.x, y + 0.03, c.z - 0.185), rect(0.10, 0.030)), ((c.x, y - 0.012, c.z - 0.20), (c.x, y - 0.012, c.z + 0.02), rect(0.10, 0.012))], 0.002)
    return [m @ Vector((0.06, 0.12, -0.10)), m @ Vector((-0.06, 0.12, -0.10))]


def box_unit(p, x, z, w=0.42, h=0.62, y=-0.59):
    """A gasketed control box: door with a rolled edge, hinges, two locks, a data plate, a lamp, cooling hood, gland plate."""
    a, b = x - w / 2, x + w / 2
    cubes(p, GREY, [((a, y - 0.20, z), (b, y, z + h))], 0.008, 2)
    cubes(p, "rubber", [((a + 0.012, y - 0.207, z + 0.012), (b - 0.012, y - 0.198, z + h - 0.012))], 0)
    cubes(p, GREY, [((a + 0.004, y - 0.226, z + 0.004), (b - 0.004, y - 0.206, z + h - 0.004))], 0.007, 3)
    cubes(p, GREY, [((a - 0.015, y - 0.25, z + h), (b + 0.015, y + 0.01, z + h + 0.012))], 0.003)
    rods(p, FORGED, [((a, y - 0.214, z + v), (a, y - 0.214, z + v + 0.07)) for v in (0.07, h - 0.14)], 0.009, 10)
    rods(p, FORGED, [((b - 0.035, y - 0.225, z + v), (b - 0.035, y - 0.236, z + v)) for v in (0.14, h - 0.14)], 0.012, 14)
    cubes(p, "sign_face", [((x - 0.09, y - 0.2285, z + h - 0.20), (x + 0.06, y - 0.2255, z + h - 0.10))], 0.0006)
    discs(p, "gatetower_lamp_amber", [((b - 0.10, y - 0.226, z + h - 0.07), FRONT)], 0.010, 0.008, 12)
    cubes(p, GALV, [((a + 0.04, y - 0.17, z - 0.006), (b - 0.04, y - 0.03, z))], 0.001)
    cubes(p, GALV, [((a - 0.02, y, z + v), (b + 0.02, y + 0.012, z + v + 0.05)) for v in (0.08, h - 0.13)], 0.002)
    return [(a + 0.07 + 0.075 * i, y - 0.10, z - 0.006) for i in range(int((w - 0.08) / 0.075))]


def horn(p, x, z, y=-0.61):
    """A flared feed horn with flanges and a bent waveguide back to the frame."""
    first = len(p.objects)
    beams(p, "steel_bare", [((0, 0.10, 0), (0, -0.05, 0), rect(0.075, 0.045)), ((0, -0.050, 0), (0, -0.062, 0), rect(0.13, 0.10)), ((0, -0.064, 0), (0, -0.076, 0), rect(0.13, 0.10))], 0.002)
    hexes(p, FORGED, [((u * 0.052, -0.076, v * 0.038), FRONT) for u in (-1, 1) for v in (-1, 1)], 0.006, 0.005)

    def flare(u, v):  # an open pyramid with a rolled lip
        side = int(min(3, u * 4))
        f = u * 4 - side
        w, h, d = 0.040 + 0.13 * v, 0.024 + 0.10 * v, -0.076 - 0.34 * v
        c = [(-w, -h), (w, -h), (w, h), (-w, h)]
        a, b = c[side], c[(side + 1) % 4]
        return a[0] + (b[0] - a[0]) * f, d, a[1] + (b[1] - a[1]) * f
    p.sheet(flare, 24, 10, "steel_bare", (1.0, 0.34), thickness=0.004, smooth=30)
    p.tube([(-0.17, -0.416, -0.124), (0.17, -0.416, -0.124), (0.17, -0.416, 0.124), (-0.17, -0.416, 0.124)], 0.006, "steel_bare", sides=8, closed=True)
    place(p, first, Matrix.Translation((x, y - 0.12, z)) @ Matrix.Rotation(math.radians(8), 4, "X"))
    beams(p, GALV, [((x, y - 0.10, z - 0.06), (x, y + 0.02, z - 0.06), rect(0.12, 0.030))], 0.002)
    return [(x, y - 0.03, z - 0.075)]


def coil(p, x, z, r=0.42, y=-0.66):
    """A big pick-up ring wound with tape, held on three ribbed insulators: it feels the rift's field."""
    n = 60
    p.tube([(x + r * math.cos(math.tau * i / n), y - 0.16, z + r * math.sin(math.tau * i / n)) for i in range(n)], 0.036, "gatetower_cable", sides=16, closed=True)
    for i in range(48):  # tape turns, seen as low ridges
        t = math.tau * i / 48
        c = Vector((x + r * math.cos(t), y - 0.16, z + r * math.sin(t)))
        e = Vector((-math.sin(t), 0, math.cos(t)))
        rods(p, "plastic_black", [(c - e * 0.010, c + e * 0.010)], 0.0385, 14)
    for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        c = (x + r * math.cos(t), z + r * math.sin(t))
        prof = [(0, 0.0)]
        for i in range(5):
            prof += [(0.022, 0.004 + 0.024 * i), (0.042, 0.014 + 0.024 * i), (0.022, 0.024 + 0.024 * i)]
        ob = p.lathe(prof + [(0, 0.125)], "ceramic", sides=24)
        ob.data.transform(Matrix.Translation((c[0], y, c[1])) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    beams(p, GALV, [((x + r * math.cos(math.pi * 7 / 6) - 0.05, y + 0.012, z + r * math.sin(math.pi * 7 / 6)), (x + r * math.cos(math.pi * 11 / 6) + 0.05, y + 0.012, z + r * math.sin(math.pi * 11 / 6)), rect(0.024, 0.06)),
                    ((x, y + 0.012, z - r * 0.5), (x, y + 0.012, z + r + 0.05), rect(0.06, 0.024), FRONT)], 0.002)
    return [(x - 0.10, y - 0.16, z - r - 0.03), (x + 0.10, y - 0.16, z - r - 0.03)]


def whips(p, x0, x1):
    rods(p, GALV, [((x1 - 0.2, -0.55, 2.7), (x1 - 0.2, -0.55, 4.0), 0.012), ((x0 + 0.2, -0.55, 2.7), (x0 + 0.2, -0.55, 3.3), 0.012)], 0.012, 8)
    p.lathe([(0, 0), (0.028, 0.01), (0.028, 0.05), (0.013, 0.07), (0, 0.07)], GREY, sides=14, origin=(x1 - 0.2, -0.55, 2.75))


@piece("kit.gatetower.sensor_rack")
def _(p):
    """Rack A, 2.7 wide: radome, two flat arrays, a camera and a control box."""
    rack(p, -1.35, 1.35, (0.62, 1.45, 2.45))
    radome(p, -0.66, -0.98, 1.60)
    beams(p, GALV, [((-0.66 + s * 0.12, -0.62, 1.485), (-0.66 + s * 0.12, -1.22, 1.485), rect(0.05, 0.03)) for s in (-1, 1)], 0.002)
    out = [(-0.60, -0.92, 1.49)] + array(p, 0.30, 1.96, -13, 7) + array(p, 0.90, 1.90, 11, 9) + camera(p, -0.72, 1.06, -18, 12) + box_unit(p, 0.88, 0.55)[:4]
    for i, q in enumerate(out):
        to_tray(p, q, 0.10 * math.sin(i * 2.1))
    whips(p, -1.35, 1.35)


@piece("kit.gatetower.sensor_rack_b")
def _(p):
    """Rack B, 2.4 wide: the field ring, two horns, a camera and a wide box."""
    rack(p, -1.2, 1.2, (0.62, 1.45, 2.45))
    out = coil(p, -0.42, 1.95) + horn(p, 0.55, 2.12) + horn(p, 0.88, 2.12) + camera(p, 0.72, 1.40, 20, 16) + box_unit(p, -0.45, 0.62, 0.66, 0.52)[:6]
    for i, q in enumerate(out):
        to_tray(p, q, 0.08 * math.sin(i * 1.7))
    whips(p, -1.2, 1.2)


@piece("kit.gatetower.sensor_rack_c")
def _(p):
    """Rack C, 1.6 wide, for narrow facets: three probe tubes in clamps, a small box, a cup anemometer and a vane."""
    rack(p, -0.8, 0.8, (0.62, 1.45, 2.45))
    ports = []
    for i, x in enumerate((-0.36, -0.02, 0.32)):
        L = 1.25 + 0.18 * (i % 2)
        p.lathe([(0, 0), (0.030, 0.0), (0.052, 0.03), (0.052, L * 0.62), (0.058, L * 0.625), (0.058, L * 0.66), (0.046, L * 0.665), (0.046, L), (0.036, L + 0.03), (0, L + 0.03)], WHITE if i != 1 else "steel_cream", sides=26, origin=(x, -0.70, 1.28))
        rods(p, GREY, [((x, -0.70, 1.28 + v), (x, -0.70, 1.33 + v)) for v in (0.13, 1.13)], 0.058, 22)
        ports.append((x, -0.70, 1.28))
    ports += box_unit(p, 0.02, 0.58, 0.50, 0.46)[:5]
    for i, q in enumerate(ports):
        to_tray(p, q, 0.07 * math.sin(i * 1.9))
    whips(p, -0.8, 0.8)
    rods(p, GALV, [((-0.6, -0.55, 3.3), (-0.6 + 0.16 * math.cos(t), -0.55 + 0.16 * math.sin(t), 3.3)) for t in (0.3, 2.4, 4.5)], 0.005, 8)
    for t in (0.3, 2.4, 4.5):
        ob = p.lathe([(0.0, -0.040), (0.028, -0.028), (0.040, 0.0), (0.037, 0.0), (0.026, -0.025), (0.0, -0.036)], "plastic_black", sides=18)
        ob.data.transform(Matrix.Translation((-0.6 + 0.18 * math.cos(t), -0.55 + 0.18 * math.sin(t), 3.3)) @ Matrix.Rotation(t, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"))


# ------------------------------------------------------------ the repair crew's bamboo
def strands(p, mat, lines, r):
    """Thin three-sided cords through points, all in one mesh."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    for pts in lines:
        d = (pts[-1] - pts[0]).normalized()
        a = d.cross(Vector((0, 1, 0))).normalized()
        b = Vector((0, 1, 0))
        ring = [a * r, (a * -0.5 + b * 0.6) * r, (a * -0.5 - b * 0.6) * r]
        rows = [[bm.verts.new(q + o) for o in ring] for q in pts]
        run = 0.0
        for i in range(len(rows) - 1):
            L = (pts[i + 1] - pts[i]).length
            for k in range(3):
                j = (k + 1) % 3
                f = bm.faces.new((rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]))
                for loop, uv in zip(f.loops, ((k, run), (k + 1, run), (k + 1, run + L), (k, run + L))):
                    loop[layer].uv = (uv[0] * r, uv[1])
            run += L
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish_raw(p, bm, [mat], 80)


def net(p, x0, x1, z0, z1, y, droop=0.0, tear=None, mesh=0.022):
    """A hemmed debris net tied to the poles: it bellies between its ties, and one corner can hang loose. tear: (x, z, radius)."""
    sd = p.rng.random() * 50
    w, h = x1 - x0, z1 - z0

    def at(u, v):
        x, z = x0 + w * u, z0 + h * v
        belly = abs(math.sin(math.pi * u * round(w / 0.65))) * abs(math.sin(math.pi * v * 4))
        loose = droop * max(0.0, u - 0.45) ** 1.5 * max(0.0, v - 0.3)
        return Vector((x - loose * 0.5 + 0.012 * noise.noise(Vector((x, z * 2, sd))), y - 0.018 - 0.055 * belly - 0.05 * noise.noise(Vector((x * 0.9, z * 0.8, sd))) - loose * 0.35,
                       z - 0.045 * abs(math.sin(math.pi * u * round(w / 0.65))) * v - loose * 1.3))

    def gone(q):
        if tear is None:
            return False
        d = math.hypot((q.x - tear[0]) * 1.5, q.z - tear[1]) / tear[2]
        return d < 1 + 0.45 * noise.noise(Vector((q.x * 6, q.z * 6, sd)))
    lines = []
    nu, nv = round(w / mesh), round(h / mesh)
    for n, k, f in ((nu, 26, lambda i, t: at(i / nu, t)), (nv, 24, lambda i, t: at(t, i / nv))):
        for i in range(1, n):
            run = []
            for j in range(k + 1):
                q = f(i, j / k)
                if gone(q):
                    if len(run) > 1:
                        lines.append(run)
                    run = []
                else:
                    run.append(q)
            if len(run) > 1:
                lines.append(run)
    strands(p, "gatetower_net", lines, 0.0026)
    hem = [at(i / 40, 0) for i in range(41)] + [at(1, i / 40) for i in range(1, 41)] + [at(1 - i / 40, 1) for i in range(1, 41)] + [at(0, 1 - i / 40) for i in range(1, 40)]
    p.tube([tuple(q) for q in hem], 0.007, "gatetower_net", sides=8, closed=True)
    eyes = [(u, v) for u in [i / round(w / 0.65) for i in range(round(w / 0.65) + 1)] for v in (0, 0.25, 0.5, 0.75, 1) if u in (0, 1) or v in (0, 1)]
    for u, v in eyes:
        q = at(min(0.985, max(0.015, u)), min(0.99, max(0.01, v)))
        p.tube(ringpts(tuple(q + Vector((0, -0.004, 0))), 0.013, 12), 0.0035, "brass", sides=8, closed=True)
        if droop and u > 0.6 and v > 0.7:
            cable(p, [q, q + Vector((0.02, -0.02, -0.12)), q + Vector((-0.03, 0.0, -0.30))], 0.003, ROPE)
        else:
            cable(p, [q, q + Vector((0.012, 0.03, 0.025)), q + Vector((0.0, 0.09, 0.03)), q + Vector((-0.016, 0.085, -0.01)), q + Vector((-0.008, 0.02, -0.03)), q + Vector((0.004, -0.01, -0.07))], 0.003, ROPE)


def bay(p, cover):
    """One bay of bamboo scaffold, 4.0 wide, 1.25 deep, 4.0 high: two rows of standards, tied with jute, planked at 2 m.
    Bays stack and stand side by side; the pole ends overlap on purpose. The poles are old, greyed and never two alike."""
    rng = p.rng
    ys, xs = (-0.22, -1.12), (-1.95, -0.65, 0.65, 1.95)
    poles, ties = [], []
    for x in xs:
        for y in ys:
            e = rng.uniform(-0.05, 0.05)
            poles.append(((x + e, y, -0.10 - rng.uniform(0, 0.25)), (x - e, y + rng.uniform(-0.03, 0.03), 4.0 + rng.uniform(0.05, 0.75)), rng.uniform(0.040, 0.052)))
    for z in (0.12, 1.95, 3.78):
        for y in ys:
            s = -0.07 if y < -0.6 else 0.07
            a, b = rng.uniform(2.02, 2.42), rng.uniform(2.02, 2.42)
            poles.append(((-a, y + s, z + rng.uniform(-0.05, 0.05)), (b, y + s, z + rng.uniform(-0.05, 0.05)), rng.uniform(0.031, 0.040)))
            ties += [(x, y + s * 0.5, z) for x in xs]
        for x in xs:
            poles.append(((x + 0.09, -1.28 - rng.uniform(0, 0.25), z + 0.07), (x + 0.09, -0.02, z + 0.07), rng.uniform(0.028, 0.036)))
    poles += [((-1.95, -1.24, 2.95 + rng.uniform(-0.05, 0.05)), (1.95 + rng.uniform(0, 0.3), -1.24, 2.98), 0.032), ((-1.9, -1.27, 0.15), (1.9, -1.27, 3.75), 0.036)]
    lots = {"gatetower_bamboo": [], "gatetower_bamboo_grey": [], "gatetower_bamboo_dark": []}
    for q in poles:
        lots[rng.choice(("gatetower_bamboo", "gatetower_bamboo_grey", "gatetower_bamboo_grey", "gatetower_bamboo_dark"))].append(q)
    for m, v in lots.items():
        if v:
            bamboo(p, v, m)
    lashings(p, ties)
    for i in range(4):
        y = -1.02 + i * 0.225
        p.box((-2.05 + rng.uniform(-0.15, 0.05), y, 2.055), (2.0 + rng.uniform(-0.05, 0.2), y + 0.205, 2.090), "wood_grey", bevel=0.004, grain="x", rot=(0, rng.uniform(-0.3, 0.3), rng.uniform(-0.8, 0.8)), jitter=0.004, cuts=2)
    Y = -1.30
    if cover == 1:  # two sheets with a lap
        net(p, -1.95, 0.08, 0.30, 3.75, Y)
        net(p, -0.08, 1.95, 0.22, 3.68, Y - 0.05)
    elif cover == 2:  # one sheet, torn, with its corner down
        net(p, -1.95, 0.70, 0.10, 3.72, Y, droop=0.9, tear=(-0.35, 1.55, 0.42))
    elif cover == 3:  # a low sheet only, and one offcut tied over the rail
        net(p, -1.30, 1.95, 0.06, 2.02, Y)
        net(p, -1.95, -0.65, 2.30, 3.72, Y - 0.02, droop=0.5)


for _i, _s in enumerate(("_bare", "", "_b", "_c")):
    piece("kit.gatetower.scaffold" + _s)(lambda p, k=_i: bay(p, k))
