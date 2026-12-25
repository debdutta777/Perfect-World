"""The pedal cycle-rickshaw: a bicycle front half, a painted passenger body between two spoked wheels, and a folding hood."""
import math

from mathutils import Vector

from kit_vehicle_lib import Surf, cushion, dense, panel, pill, place, raw, ribbon, rounded, rrect, sweep, turn, tyre
from kit_vehicle_fit import BLACK, CHROME, round_lamp
from kit_vehicle_b import mudguard, spring
from pwkit import piece

R_R, R_FRONT, R_REAR, R_TRACK = 0.335, 1.335, -1.08, 0.412
STEEL, BLUE, RED, GOLD = "steel_bare", "vehicle_paint_blue", "vehicle_paint_red", "vehicle_paint_yellow"


def rods(p, segs, r, mat, n=5):
    """Many thin straight rods as one mesh: spokes and chain links."""
    V, F = [], []
    for a, b in segs:
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        s = d.orthogonal().normalized()
        t = d.cross(s)
        k = len(V)
        for q in (a, b):
            V += [q + (s * math.cos(2 * math.pi * i / n) + t * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
        F += [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
    return raw(p, V, F, mat, smooth=80)


def spoked_wheel(p, at, spokes=36):
    """A 28-inch roadster wheel: chromed rim, crossed spokes in two dishes, barrel hub with flanges."""
    tyre(p, R_R, 0.306, 0.042, at=at, lugs=48, groove=0.0016, per=3, ribs=2)
    turn(p, [(0.293, 0.0), (0.294, 0.010), (0.300, 0.0165), (0.311, 0.0175), (0.312, 0.0155), (0.304, 0.0125), (0.304, -0.0125), (0.312, -0.0155), (0.311, -0.0175), (0.300, -0.0165), (0.294, -0.010), (0.293, 0.0)], CHROME, at, 96)
    turn(p, [(0, 0.055), (0.006, 0.055), (0.012, 0.050), (0.013, 0.036), (0.026, 0.034), (0.026, 0.030), (0.014, 0.028), (0.014, -0.028), (0.026, -0.030), (0.026, -0.034), (0.013, -0.036), (0.012, -0.050), (0, -0.055)], CHROME, at, 28)
    segs, nip = [], []
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        y = 0.032 if i % 2 else -0.032
        lean = 0.62 if (i // 2) % 2 else -0.62
        hub = Vector((0.0235 * math.cos(a + lean), y, 0.0235 * math.sin(a + lean)))
        rim = Vector((0.2945 * math.cos(a), 0, 0.2945 * math.sin(a)))
        segs.append((hub, rim))
        nip.append((rim.lerp(hub, 0.055), rim))
    place([rods(p, segs, 0.0011, STEEL), rods(p, nip, 0.0022, "brass")], at)


def sprocket(p, at, r, teeth, mat=STEEL):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        pts.append((r * (1.05 if i % 4 in (1, 2) else 0.97) * math.cos(a), r * (1.05 if i % 4 in (1, 2) else 0.97) * math.sin(a)))
    holes = []
    if r > 0.06:
        for k in range(5):
            c = 2 * math.pi * (k + 0.5) / 5
            holes.append([(r * 0.60 * math.cos(c) + r * 0.20 * math.cos(t), r * 0.60 * math.sin(c) + r * 0.20 * math.sin(t)) for t in [2 * math.pi * j / 14 for j in range(14)]])
    place(p.extrude(pts, 0.004, mat, plane="xz", at=-0.002, bevel=0.0006, holes=holes), at)


@piece("kit.vehicle.cycle_rickshaw", replaces="NsRickshaw and traffic CycleRickshaw", wheels_cm=[(133.5, 0, 33.5), (-108, 41.2, 33.5), (-108, -41.2, 33.5)])
def _(p):
    bb = Vector((0.60, 0, 0.295))
    crown, head = Vector((1.105, 0, 0.700)), Vector((1.045, 0, 0.900))
    axle = Vector((R_FRONT, 0, R_R))
    # ---- bicycle frame: lugged tubes, fork, bars
    def tube(a, b, r=0.0145, mat=BLACK):
        p.tube([a, b], r, mat, sides=14)
    p.cylinder(crown.lerp(head, -0.05), crown.lerp(head, 1.05), 0.0195, BLACK, sides=22, bevel=0.003)
    for t in (0.02, 0.96):
        p.cylinder(crown.lerp(head, t - 0.035), crown.lerp(head, t + 0.035), 0.0230, CHROME, sides=22, bevel=0.003)
    seat_top = Vector((0.505, 0, 0.700))
    tube(bb, seat_top)
    tube(crown.lerp(head, 0.18), bb, 0.0165)
    for y in (-0.028, 0.028):  # twin top tubes carry the load
        tube(crown.lerp(head, 0.80) + Vector((0, y * 0.4, 0)), seat_top + Vector((0.01, y, -0.05)), 0.0115)
    p.cylinder(bb + Vector((0, -0.040, 0)), bb + Vector((0, 0.040, 0)), 0.026, BLACK, sides=24, bevel=0.004)
    for s in (-1, 1):
        p.tube([crown + Vector((0.0, s * 0.012, -0.012)), crown + Vector((0.006, s * 0.040, -0.022)), crown + Vector((0.060, s * 0.044, -0.130)), axle + Vector((-0.050, s * 0.046, 0.085)), axle + Vector((0, s * 0.046, 0))], 0.0115, BLACK, sides=12)
        p.cylinder(axle + Vector((0, s * 0.040, 0)), axle + Vector((0, s * 0.064, 0)), 0.010, STEEL, sides=6, bevel=0.0015)
        tube(crown + Vector((0.012, s * 0.030, -0.012)), axle + Vector((0.006, s * 0.056, 0.0)), 0.0055, CHROME)
    stem = Vector((1.020, 0, 0.985))
    p.cylinder(head, stem, 0.0125, CHROME, sides=16)
    p.tube([stem, stem + Vector((0.055, 0, 0.012))], 0.0135, CHROME, sides=14)
    bar = [stem + Vector(q) for q in ((-0.255, -0.285, 0.045), (-0.120, -0.280, 0.055), (-0.010, -0.225, 0.040), (0.050, -0.110, 0.014), (0.055, 0, 0.012), (0.050, 0.110, 0.014), (-0.010, 0.225, 0.040), (-0.120, 0.280, 0.055), (-0.255, 0.285, 0.045))]
    p.tube(bar, 0.0110, CHROME, sides=14)
    for s in (-1, 1):
        a, b = stem + Vector((-0.262, s * 0.285, 0.0445)), stem + Vector((-0.150, s * 0.281, 0.0525))
        p.cylinder(a, b, 0.0165, "plastic_black", sides=20, bevel=0.004)
        p.tube([stem + Vector((-0.02, s * 0.215, 0.030)), stem + Vector((-0.10, s * 0.262, 0.022)), stem + Vector((-0.230, s * 0.268, 0.018))], 0.0040, STEEL, sides=8)
    bell = [p.lathe([(0, 0.026), (0.012, 0.0245), (0.022, 0.018), (0.027, 0.006), (0.0275, 0.0), (0.025, 0.0)], CHROME, sides=32), p.cylinder((0, 0, -0.010), (0, 0, 0.002), 0.018, BLACK, sides=20)]
    place(bell, stem + Vector((0.030, 0.125, 0.035)), (12, 0, 0))
    round_lamp(p, crown.lerp(head, 0.85) + Vector((0.085, 0, 0.0)), 0.038, depth=0.05, sides=36)
    p.box((1.055, -0.012, 0.858), (1.110, 0.012, 0.868), BLACK, bevel=0.002)
    mudguard(p, axle, R_R + 0.024, 0.066, 22, 172, BLUE, 0.016, 26)
    for s in (-1, 1):
        for a in (30, 165):
            q = axle + Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) * (R_R + 0.018)
            tube(axle + Vector((0, s * 0.052, 0)), q + Vector((0, s * 0.028, 0)), 0.0026, CHROME)
    # ---- drive: chainwheel, cranks, pedals, the long chain to the back axle
    y = -0.052
    sprocket(p, bb + Vector((0, y, 0)), 0.094, 44)
    rear = Vector((R_REAR, 0, R_R))
    sprocket(p, rear + Vector((0, y, 0)), 0.044, 20)
    links = []
    for s, r0, r1 in ((1, 0.094, 0.044), (-1, 0.094, 0.044)):
        a, b = bb + Vector((0, y, s * r0)), rear + Vector((0, y, s * r1))
        n = 74
        for i in range(n):
            sag = lambda t: Vector((0, 0, -0.016 * math.sin(math.pi * t) if s < 0 else 0))
            q0, q1 = a.lerp(b, i / n) + sag(i / n), a.lerp(b, (i + 0.72) / n) + sag((i + 0.72) / n)
            links += [(q0 + Vector((0, dy, 0)), q1 + Vector((0, dy, 0))) for dy in (-0.0035, 0.0035)]
    rods(p, links, 0.0030, "iron_dark", 5)
    for s, ang in ((-1, -35), (1, 145)):
        a = bb + Vector((0, s * 0.066, 0))
        d = Vector((math.cos(math.radians(ang)), 0, math.sin(math.radians(ang))))
        b = a + d * 0.165 + Vector((0, s * 0.012, 0))
        sweep(p, [a, b], Vector((0, s, 0)), [(-0.011, -0.006), (0.011, -0.006), (0.011, 0.006), (-0.011, 0.006)], CHROME, taper=lambda t: 1.0 - 0.25 * t, bevel=0.002)
        p.cylinder(b, b + Vector((0, s * 0.090, 0)), 0.006, STEEL, sides=12)
        for dx in (-0.034, 0.034):
            p.box((b.x + dx - 0.013, b.y + s * 0.052 - 0.040, b.z - 0.011), (b.x + dx + 0.013, b.y + s * 0.052 + 0.040, b.z + 0.011), "rubber", bevel=0.004)
    # ---- sprung leather saddle
    p.cylinder(seat_top, (0.490, 0, 0.752), 0.0125, CHROME, sides=16)
    def saddle(u, v):
        t = (v + 1) / 2
        w = 0.112 * max(0.0, 1 - t) ** 0.55 * (1 - 0.35 * math.sin(math.pi * t)) + 0.021
        x = 0.350 + 0.290 * t
        z = 0.815 + 0.012 * (2 * t - 1) ** 2 - 0.020 * abs(u) ** 2.4 - 0.030 * max(0.0, abs(u) - 0.75) * 4 * (0.4 + t)
        return Vector((x + 0.020 * (1 - u * u) * (-1 if t < 0.5 else 1) * abs(2 * t - 1) ** 3, -w * u, z))
    S = Surf(lambda u, v: Vector(saddle(u, v)), (-1, 1), (-1, 1))
    if S.normal(0, 0).z < 0:
        S = Surf(lambda u, v: Vector(saddle(-u, v)), (-1, 1), (-1, 1))
    panel(p, S, dense([(-1, -1), (1, -1), (1, 1), (-1, 1)], 0.08), "vehicle_leather_brown", [], (0.12, 0.08), thick=0.006)
    for s in (-1, 1):
        spring(p, (0.392, s * 0.062, 0.745), (0.380, s * 0.066, 0.800), 0.017, 0.0032, 4, STEEL)
        p.tube([(0.392, s * 0.062, 0.742), (0.480, s * 0.020, 0.748), (0.625, s * 0.010, 0.806)], 0.0045, STEEL, sides=8)
    # ---- rear chassis: rails, cross members, leaf springs, axle
    for s in (-1, 1):
        p.tube([bb + Vector((-0.02, s * 0.026, 0.0)), (0.30, s * 0.120, 0.330), (0.02, s * 0.235, 0.385), (-1.52, s * 0.235, 0.400)], 0.0155, BLACK, sides=14)
        p.tube([seat_top + Vector((0.0, s * 0.018, -0.03)), (0.26, s * 0.10, 0.560), (0.03, s * 0.225, 0.415)], 0.0125, BLACK, sides=12)
        for k in range(4):
            w = 0.30 - 0.055 * k
            p.tube([(R_REAR - w, s * 0.235, 0.398 - 0.007 * k), (R_REAR, s * 0.235, 0.362 - 0.007 * k), (R_REAR + w, s * 0.235, 0.398 - 0.007 * k)], 0.0055, "iron_dark", sides=6)
        p.box((R_REAR - 0.03, s * 0.235 - 0.022, 0.312), (R_REAR + 0.03, s * 0.235 + 0.022, 0.372), BLACK, bevel=0.006)
    p.cylinder((R_REAR, -0.355, R_R), (R_REAR, 0.355, R_R), 0.0135, STEEL, sides=16)
    for x in (0.0, -0.45, -0.85, -1.50):
        tube(Vector((x, -0.235, 0.392)), Vector((x, 0.235, 0.392)), 0.012)
    for s in (-1, 1):
        spoked_wheel(p, (R_REAR, s * R_TRACK, R_R))
        mudguard(p, (R_REAR, s * R_TRACK, R_R), R_R + 0.030, 0.086, 8, 172, BLUE, 0.018, 28)
        for a in (12, 90, 168):
            q = Vector((R_REAR + (R_R + 0.024) * math.cos(math.radians(a)), s * R_TRACK, R_R + (R_R + 0.024) * math.sin(math.radians(a))))
            tube(q + Vector((0, -s * 0.030, 0)), Vector((R_REAR + 0.36 * math.cos(math.radians(a)), s * 0.340, 0.455 + 0.20 * math.sin(math.radians(a)))), 0.004, STEEL)
    spoked_wheel(p, tuple(axle))
    # ---- passenger body: footboard, painted seat box, padded bench, armrests
    for k in range(9):
        yy = -0.40 + 0.10 * k
        x1 = 0.060 if abs(yy) < 0.35 else 0.0
        p.box((-0.675, yy - 0.046, 0.418), (x1, yy + 0.046, 0.440), "wood_pale", bevel=0.004, grain="x")
    p.box((-0.68, -0.452, 0.396), (-0.64, 0.452, 0.418), BLACK, bevel=0.004)
    p.box((-0.02, -0.40, 0.396), (0.02, 0.40, 0.418), BLACK, bevel=0.004)
    p.tube([(0.03, -0.42, 0.44), (0.09, -0.40, 0.56), (0.09, 0.40, 0.56), (0.03, 0.42, 0.44)], 0.011, CHROME, sides=12)
    side = rounded([(-0.70, 0.415, 0.02), (-0.655, 0.70, 0.05), (-0.77, 0.90, 0.07), (-1.10, 0.945, 0.15), (-1.40, 1.13, 0.10), (-1.52, 1.15, 0.05), (-1.60, 0.90, 0.2), (-1.56, 0.415, 0.02)], 0.03, 7)
    for s in (-1, 1):
        a = s * 0.348 - 0.011
        p.extrude(side, 0.022, RED, plane="xz", at=a, bevel=0.005)
        rim = [(x, s * 0.360, z) for x, z in side]
        p.tube(rim, 0.0075, GOLD, sides=8, closed=True)
        for (cx, cz, k) in ((-1.02, 0.80, 1.0), (-0.80, 0.80, 0.62), (-1.26, 0.86, 0.72)):  # hand-painted lozenges
            q = [(cx + 0.075 * k * math.cos(t), cz + 0.050 * k * math.sin(t)) for t in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
            p.extrude(q, 0.0016, GOLD, plane="xz", at=s * 0.3595 - 0.0008, bevel=0.0)
            p.extrude([(cx + (x - cx) * 0.55, cz + (z - cz) * 0.55) for x, z in q], 0.0022, BLUE, plane="xz", at=s * 0.3595 - 0.0011, bevel=0.0)
    p.box((-0.725, -0.337, 0.415), (-0.705, 0.337, 0.690), BLUE, bevel=0.004)
    for yy in (-0.22, 0.0, 0.22):
        p.box((-0.704, yy - 0.085, 0.470), (-0.7005, yy + 0.085, 0.630), GOLD, bevel=0.0015)
        p.box((-0.7015, yy - 0.070, 0.485), (-0.6985, yy + 0.070, 0.615), RED, bevel=0.001)
    p.box((-1.54, -0.337, 0.415), (-0.705, 0.337, 0.437), "wood_pale", bevel=0.003)
    p.box((-1.50, -0.337, 0.670), (-0.700, 0.337, 0.695), "wood_pale", bevel=0.005)
    cushion(p, (0.52, 0.665, 0.100), "vehicle_vinyl_red", 0.040, 0.010, 8, 0.006, (-0.945, 0, 0.690), (0, -2, 0), piping=GOLD)
    cushion(p, (0.42, 0.655, 0.085), "vehicle_vinyl_red", 0.036, 0.014, 8, 0.006, (-1.235, 0, 0.965), (0, -103, 0), piping=GOLD)
    back = [(-1.565, 0.44), (-1.545, 0.44), (-1.505, 0.92), (-1.415, 1.165), (-1.435, 1.175), (-1.526, 0.925)]
    p.extrude(back, 0.674, BLUE, plane="xz", at=-0.337, bevel=0.003)
    for s in (-1, 1):
        lens = p.lathe([(0, 0.010), (0.020, 0.007), (0.026, 0.0)], "vehicle_lamp_tail", sides=24)
        place(lens, (0, 0, 0), (0, -90, 0))
        place(lens, (-1.560, s * 0.26, 0.60))
    p.box((-1.578, -0.15, 0.500), (-1.562, 0.15, 0.580), "sign_face", bevel=0.002)
    # ---- folding hood: canvas over four bows hinged at the armrest, a little slack between them
    hinge, reach, wide = Vector((-1.120, 0, 1.010)), 0.468, 0.372
    bows = [38, 76, 116, 158]

    def hood(u, v):
        a = math.radians(v)
        i = max(0, min(2, sum(v > b for b in bows[1:])))
        f = (v - bows[i]) / (bows[i + 1] - bows[i])
        c, s = math.cos(u), max(0.0, math.sin(u))
        slack = 1 - 0.045 * math.sin(math.pi * min(1.0, max(0.0, f))) ** 2 * s
        r = reach * s ** 0.42 * slack * (1.10 if v > 120 else 1.10 - 0.10 * math.cos(math.radians((v - 76) * 1.2)) ** 2)
        return hinge + Vector((math.cos(a) * r, wide * math.copysign(abs(c) ** 0.42, c), math.sin(a) * r))
    H = Surf(hood, (0.0, math.pi), (38, 158))
    if H.normal(math.pi / 2, 90).z < 0:
        H = Surf(lambda u, v: hood(math.pi - u, v), (0.0, math.pi), (38, 158))
    e = 0.045
    ring = [(e + (math.pi - 2 * e) * i / 60, 38.0) for i in range(61)] + [(math.pi - e, 38 + 120 * i / 30) for i in range(1, 31)] + [(math.pi - e - (math.pi - 2 * e) * i / 60, 158.0) for i in range(1, 61)] + [(e, 158 - 120 * i / 30) for i in range(1, 30)]
    panel(p, H, ring, "vehicle_canvas_blue", [], (0.055, 4.0), thick=0.003)
    for v in bows:
        line = [(0.02 + (math.pi - 0.04) * i / 48, v) for i in range(49)]
        pts, nn = H.path(line, -0.011)
        ends = [hinge + Vector((0, math.copysign(0.366, q.y), 0)) for q in (pts[0], pts[-1])]  # every bow folds about the hinge
        p.tube([ends[0], *pts, ends[1]], 0.0075, CHROME, sides=10)
        pts, nn = H.path(line[1:-1], 0.002)
        sweep(p, pts, nn, pill(0.026, 0.0025, 3, -0.001), GOLD)
    pts, nn = H.path([(0.05 + (math.pi - 0.10) * i / 60, 38.0) for i in range(61)])
    fringe = []
    for i in range(20):  # scalloped fringe along the front hem
        a, b = pts[3 * i], pts[min(60, 3 * i + 3)]
        m = (a + b) / 2 + (hinge - (a + b) / 2).normalized() * 0.036
        fringe += [a, b, m]
    n = len(fringe)
    off = Vector((0.002, 0, 0.001))
    raw(p, fringe + [q - off for q in fringe], [(i, i + 1, i + 2) for i in range(0, n, 3)] + [(n + i + 2, n + i + 1, n + i) for i in range(0, n, 3)], RED, smooth=10)
    for s in (-1, 1):
        q = hinge + Vector((0, s * 0.368, 0))
        p.cylinder(q - Vector((0, 0.012, 0)), q + Vector((0, 0.012, 0)), 0.026, CHROME, sides=24, bevel=0.003)
        p.tube([(-1.120, s * 0.362, 0.80), tuple(q)], 0.009, CHROME, sides=10)
        p.tube([(-0.775, s * 0.348, 0.870), (-0.785, s * 0.348, 0.945), (-0.845, s * 0.350, 0.990), (-1.12, s * 0.356, 1.005)], 0.0125, CHROME, sides=12)
