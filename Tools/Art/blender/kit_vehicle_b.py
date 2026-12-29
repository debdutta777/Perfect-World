"""Three-wheelers and two-wheelers: the green and yellow auto-rickshaw and the scooter. See kit_vehicle.py for the conventions."""
import math

from mathutils import Vector

from kit_vehicle_lib import (FRONT, SIDE, Shell, Surf, circle, cushion, dense, disc, ease, loft, mirrored, panel, pill, place, raw, ribbon, ring_super, rounded, rrect, spline, sweep, turn, tyre)
from kit_vehicle_fit import BLACK, CHROME, GLASS, plate, round_lamp, wing_mirror, wiper
from pwkit import piece

GREEN, CANVAS = "vehicle_paint_green", "vehicle_canvas_yellow"


def spring(p, a, b, radius, wire, turns, mat):
    """A coil spring between two points."""
    a, b = Vector(a), Vector(b)
    ax = (b - a).normalized()
    s = ax.orthogonal().normalized()
    t = ax.cross(s)
    n = turns * 14
    return p.tube([a.lerp(b, i / n) + (s * math.cos(i * 2 * math.pi / 14) + t * math.sin(i * 2 * math.pi / 14)) * radius for i in range(n + 1)], wire, mat, sides=8)


def mudguard(p, centre, r, width, a0, a1, mat, drop=0.035, n=26):
    """A curved guard round a wheel, rolled at its edges; angles in degrees from +X toward +Z."""
    cx, cy, cz = centre
    out = [(-width / 2 + width * k / 10, -drop * (abs(k / 5 - 1) ** 3)) for k in range(11)]
    prof = out + [(a * 0.97, b - 0.004) for a, b in reversed(out)]
    pts, ups = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + r * math.cos(a), cy, cz + r * math.sin(a)))
        ups.append(Vector((math.cos(a), 0, math.sin(a))))
    return sweep(p, pts, ups, prof, mat, smooth=50)


# ------------------------------------------------------------ auto-rickshaw
A_R, A_FRONT, A_REAR, A_TRACK = 0.205, 1.075, -0.82, 0.520


def auto_wheel(p, at=(0, 0, 0), side=1):
    """An 8-inch split-rim wheel: five studs, a small dust cap and a chunky narrow tyre."""
    tyre(p, A_R, 0.108, 0.098, at=at, side=side, lugs=30, groove=0.005, ribs=3)
    turn(p, [(0.095, 0.018), (0.102, 0.030), (0.108, 0.039), (0.115, 0.041), (0.116, 0.036), (0.108, 0.030), (0.106, -0.030), (0.108, -0.036), (0.116, -0.040), (0.112, -0.043), (0.095, -0.03)], "vehicle_rim_silver", at, 56, side)
    y = spline([(0.03, 0.030), (0.055, 0.030), (0.070, 0.022), (0.098, 0.016)])
    disc(p, y, 0.030, 0.098, 5, lambda a: circle(a, 0.080, 0.011 / 0.080, 0.011, 16), "vehicle_rim_silver", at, side, 0.010)
    turn(p, [(0, 0.052), (0.018, 0.050), (0.026, 0.040), (0.030, 0.028)], CHROME, at, 32, side)
    turn(p, [(0.098, -0.035), (0.090, -0.045), (0, -0.045)], BLACK, at, 32, side)
    for k in range(5):
        a = 2 * math.pi * k / 5
        nut = p.cylinder((0, 0.028, 0), (0, 0.040, 0), 0.0075, "steel_bare", sides=6, bevel=0.001)
        place(nut, (0.046 * math.cos(a), 0, 0.046 * math.sin(a)))
        place(nut, at, (0, 0, 0 if side > 0 else 180))


def auto_shells():
    crest = spline([(-1.32, 1.600), (-1.0, 1.662), (-0.4, 1.690), (0.2, 1.684), (0.85, 1.640)])
    bows = (-0.92, -0.38, 0.16, 0.72)

    def sag(x):
        for a, b in zip(bows, bows[1:]):
            if a < x < b:
                return 0.011 * math.sin(math.pi * (x - a) / (b - a)) ** 2
        return 0.0
    hood = Shell(ring_super(1.05, 0.605, (9, 6)), 0.90, 1.42, lambda z: (0.82, -1.292 + 0.115 * ease(0.95, 1.55, z) * 1.6 * (z - 0.9), 0.612 - 0.055 * (z - 0.9)),
                 lambda x, y: crest(x) - sag(x), lambda x, y: (4.2, 2.3), None, ref=(4.2, 2.3), half=0.585, rise=0.26, xm=-0.215, grid=(180, 60))

    def flare(q):
        d = math.hypot(q.x - A_REAR, q.z - A_R)
        return Vector((0, math.copysign(0.009 * math.exp(-((d - 0.262) / 0.040) ** 2), q.y) if abs(q.y) > 0.45 else 0, 0))
    tub = Shell(ring_super(1.05, 0.605, (9, 6)), 0.27, 0.93, lambda z: (0.85, -1.285 + 0.06 * max(0, (0.5 - z) / 0.23) ** 2, 0.606 - 0.045 * max(0, (0.60 - z) / 0.33) ** 2),
                lambda x, y: 1.2, bulge=flare, xm=-0.215, grid=(200, 40))
    nose = Shell(ring_super(0.55, 0.590, (2.7, 5)), 0.27, 1.56, lambda z: (1.155 - 0.02 * max(0, (0.55 - z) / 0.28) ** 2 - 0.10 * ease(0.62, 1.0, z) - 0.20 * max(0, z - 0.92) * 1.05,
                                                                          0.0, 0.592 - 0.10 * max(0, (0.72 - z) / 0.45) ** 2 - 0.012 * max(0, z - 0.9)),
                 lambda x, y: 1.7, xm=0.52, grid=(180, 70))
    return hood, tub, nose


def auto(p, wheels):
    H, T, N = auto_shells()
    seam = 0.002
    # ---- nose: leg shield, windscreen frame and glass
    us = N.inv(0.70, 0.9, SIDE)[0]
    cut = 0.655
    shield = rounded([(-us, 0.0, 0.01), (-0.30, 0.0, 0.05), (-0.17, 0.235, 0.09), (0.17, 0.235, 0.09), (0.30, 0.0, 0.05), (us, 0.0, 0.01), (us, cut, 0.02), (-us, cut, 0.02)], 0.02)
    lz, r = 0.46, 0.082
    lamp = N.draw(circle(0, 0.27 + lz, r + 0.004, n=40), FRONT, 1, 0.01)
    grillz = [rrect(-0.115, 0.115, 0.285 + k * 0.022, 0.296 + k * 0.022, 0.005, 3) for k in range(3)]
    panel(p, N, dense(shield, 0.02), GREEN, [lamp, *grillz], (0.03, 0.03), 0.016, 0.012, mirror=False)
    panel(p, N, dense(shield, 0.03), GREEN, [], 0.05, 0.0, lift=-0.020, flip=True)
    top = N.h - 0.03
    frame = rounded([(-us, cut, 0.015), (us, cut, 0.015), (us, top, 0.03), (-us, top, 0.03)], 0.02)
    m = 0.042
    hole = lambda e: dense(rounded([(-us + m + e, cut + 0.04 + e), (us - m - e, cut + 0.04 + e), (us - m - e, top - 0.035 - e), (-us + m + e, top - 0.035 - e)], 0.055, 8), 0.02)
    panel(p, N, dense(frame, 0.02), GREEN, [hole(0)], 0.03, 0.022, 0.022, gap=seam)
    panel(p, N, dense(frame, 0.03), BLACK, [hole(-0.004)], 0.05, 0.0, lift=-0.0215, flip=True)
    panel(p, N, hole(0.004), GLASS, [], 0.05, lift=-0.008, thick=0.004)
    ribbon(p, N, hole(0), 0.020, 0.008, "rubber")
    ribbon(p, N, dense([(-us + 0.03, cut - 0.055), (us - 0.03, cut - 0.055)], 0.03, False), 0.030, 0.0025, "vehicle_paint_yellow", closed=False)
    a = N.normal(-0.10, cut + 0.05)
    wiper(p, N.pos(-0.10, cut + 0.045), N.pos(0.10, cut + 0.27), a, BLACK)
    round_lamp(p, (N.pos(0, lz).x + 0.018, 0, 0.27 + lz), r, depth=0.10)
    for sy in (-1, 1):
        q = N.pos(sy * 0.32, 0.47)
        round_lamp(p, (q.x + 0.012, q.y, q.z), 0.034, "vehicle_lamp_amber", 0.03, bulb=False, sides=28, yaw=math.degrees(math.atan2(N.normal(sy * 0.32, 0.47).y, N.normal(sy * 0.32, 0.47).x)), rim=BLACK)
        wing_mirror(p, N.pos(sy * (us - 0.012), 0.86), (0.745, sy * 0.580, 1.235), (0.050, 0.075))
    plate(p, (N.pos(0, 0.56).x + 0.010, 0, 0.27 + 0.572), (0.30, 0.062), 1, tilt=8)
    # ---- hood: one piece of canvas over four bows, open in front of the passenger bench
    L, h = H.total / 2, H.h
    strip = H.v_at(0.90)
    drop = h - 0.015
    uq = H.inv(-0.64, 1.1, SIDE)[0]
    ub = H.inv(-0.50, 1.40, SIDE)[0]
    lip = H.inv(0.62, 1.40, SIDE)[0]
    edge = [(0.0, h + 0.095), (lip - 0.03, h + 0.095, 0.02), (lip + 0.02, drop, 0.03), (ub - 0.05, drop, 0.10), (uq, h - 0.16, 0.15), (uq + 0.02, 0.0, 0.01), (L, 0.0, 0)]
    low = edge + [(2 * L - a[0], *a[1:]) for a in reversed(edge[:-1])]
    out = rounded(low + [(2 * L, strip, 0), (0, strip, 0)], 0.03)
    win = rrect(L - 0.27, L + 0.27, 0.255, 0.42, 0.05, 7)
    join = lambda u, v: u < 1e-3 or u > 2 * L - 1e-3 or v > strip - 1e-3
    panel(p, H, dense(out, 0.02), CANVAS, [dense(win, 0.02)], (0.035, 0.022), thick=0.004, open_edge=join)
    K = H.crown((9, 6))
    ring = [(q.x, q.y) for q in (H.pos(2 * L * k / 180, strip - 0.004) for k in range(180))]
    panel(p, K, ring, CANVAS, [], 0.034, thick=0.004)
    hem = dense(rounded([(a[0] + (0.012 if a[0] > uq else 0), a[1] + 0.012, *a[2:]) for a in low], 0.03), 0.02, False)
    ribbon(p, H, hem, 0.012, 0.004, CANVAS, closed=False, lift=0.002)
    panel(p, H, dense(rrect(L - 0.262, L + 0.262, 0.263, 0.412, 0.045, 7), 0.02), GLASS, [], 0.05, lift=-0.001, thick=0.002)
    ribbon(p, H, dense(win, 0.02), 0.022, 0.004, BLACK)
    for k, u0 in enumerate((uq + 0.03, 2 * L - uq - 0.03)):
        for i in range(9):  # turn-button studs hold the skirt to the tub
            u = u0 + (1 if k == 0 else -1) * (L - uq - 0.10) * i / 9
            q, n = H.pos(u, 0.048), H.normal(u, 0.048)
            p.cylinder(q, q + n * 0.007, 0.0075, CHROME, sides=14, bevel=0.002)
    # Bows and the frame posts.
    for x in (-0.92, -0.38, 0.16):
        pts = []
        for i in range(25):
            y = 0.562 * math.sin(math.pi / 2 * (i / 12 - 1))
            z = K.pos(x, y * 0.992).z - 0.018 if abs(y) < 0.53 else 1.44
            pts.append((x, y, z))
        z0 = 0.92 if x < -0.5 else 1.40
        p.tube([(x, -0.562, z0), *pts[1:-1], (x, 0.562, z0)], 0.0105, BLACK, sides=10)
    for sy in (-1, 1):
        p.tube([(0.690, sy * 0.562, 1.412), (0.16, sy * 0.568, 1.425), (-0.38, sy * 0.568, 1.425), (-0.66, sy * 0.560, 1.420)], 0.0125, BLACK, sides=12)
        p.tube([(-0.38, sy * 0.568, 1.42), (-0.40, sy * 0.578, 0.95), (-0.38, sy * 0.578, 0.90)], 0.0125, BLACK, sides=12)
        p.tube([(0.02, sy * 0.568, 1.42), (0.03, sy * 0.570, 0.80), (0.03, sy * 0.555, 0.31)], 0.0125, BLACK, sides=12)
    for z in (0.62, 0.80):  # the far side is barred: passengers board from the kerb
        p.tube([(0.03, -0.570, z), (-0.18, -0.588, z), (-0.39, -0.588, z)], 0.0095, "steel_bare", sides=10)
    # ---- tub: sides with wheel arch, rear with louvred engine door
    ut = T.inv(-0.33, 0.6, SIDE)[0]
    side = T.mix(("uv", [(ut, 0.012), (ut, 0.45)]), ("uv", rounded([(ut, 0.45, 0), (ut, 0.655, 0.10), (ut + 0.2, 0.655, 0)], 0.1)), ("uv", [(ut + 0.2, 0.655), (L - 0.42, 0.655), (L - 0.42, 0.012)]),
                 ("uv", [(L - 0.42, 0.012), (T.inv(A_REAR - 0.26, 0.30, SIDE)[0], 0.012)]), ("side", [(A_REAR + 0.252 * math.cos(math.radians(d)), A_R + 0.252 * math.sin(math.radians(d))) for d in range(162, 17, -6)]))
    panel(p, T, side, GREEN, [], (0.035, 0.026), 0.018, 0.02, gap=seam, mirror=True)
    slots = [rrect(L + s * 0.16 - 0.10, L + s * 0.16 + 0.10, 0.20 + k * 0.030, 0.212 + k * 0.030, 0.005, 3) for s in (-1, 1) for k in range(6)]
    door = [(L - 0.42, 0.012), (L + 0.42, 0.012), (L + 0.42, 0.655), (L - 0.42, 0.655)]
    tl = [rrect(L + s * 0.35 - 0.035, L + s * 0.35 + 0.035, 0.40, 0.55, 0.028, 6) for s in (-1, 1)]
    panel(p, T, dense(door, 0.02), GREEN, slots + tl, (0.04, 0.03), 0.018, 0.012, gap=seam)
    p.box((-1.235, -0.42, 0.30), (-1.22, 0.42, 0.84), BLACK, bevel=0.002)
    for loop in tl:
        c = sum(q[0] for q in loop) / len(loop)
        panel(p, T, rrect(c - 0.032, c + 0.032, 0.480, 0.547, 0.024, 6), "vehicle_lamp_tail", [], 0.014, 0.012, lift=0.008)
        panel(p, T, rrect(c - 0.032, c + 0.032, 0.403, 0.474, 0.024, 6), "vehicle_lamp_amber", [], 0.014, 0.012, lift=0.008)
        ribbon(p, T, dense(loop, 0.012), 0.012, 0.011, BLACK)
    band = lambda a, b: dense([(a, 0.560), (b, 0.560), (b, 0.612), (a, 0.612)], 0.02)
    panel(p, T, band(ut + 0.030, L - 0.428), "vehicle_paint_yellow", [], (0.035, 0.03), 0.0, lift=0.0014, mirror=True)
    rim = [(ut + 0.02 + (2 * L - 2 * ut - 0.04) * k / 120, 0.657) for k in range(121)]
    ribbon(p, T, rim, 0.030, 0.007, BLACK, closed=False, lift=0.009)
    plate(p, (-1.302, 0, 0.700), (0.34, 0.16), -1)
    p.tube([(-1.22, -0.50, 0.40), (-1.315, -0.48, 0.40), (-1.322, 0.0, 0.40), (-1.315, 0.48, 0.40), (-1.22, 0.50, 0.40)], 0.017, "steel_bare", sides=14)
    inner = T.mix(("uv", [(ut, 0.03), (ut, 0.55), (ut + 0.1, 0.65), (L, 0.65), (L, 0.03)]))
    panel(p, T, inner, "vehicle_vinyl_black", [], 0.06, 0.0, lift=-0.022, flip=True, mirror=True)
    # ---- floor, sills, bench boxes
    plan = [(0.98, 0.30), (0.74, 0.50), (0.66, 0.555), (-0.36, 0.560), (-0.548, 0.560), (-0.548, 0.432), (-1.20, 0.432)]  # stepped in to clear the back wheels
    plan = plan + [(x, -y) for x, y in reversed(plan)]
    p.extrude(rounded(plan, 0.025), 0.030, GREEN, plane="xy", at=0.270, bevel=0.008)
    mat = [(0.72, 0.44), (0.60, 0.515), (-0.40, 0.515)]
    p.extrude(rounded(mat + [(x, -y) for x, y in reversed(mat)], 0.03), 0.006, "rubber", plane="xy", at=0.300, bevel=0.002)
    for k in range(-9, 10):
        p.box((-0.39, k * 0.053 - 0.006, 0.305), (0.60, k * 0.053 + 0.006, 0.3095), "rubber", bevel=0.0015, segments=1)
    p.box((-1.18, -0.43, 0.20), (-0.55, 0.43, 0.272), BLACK, bevel=0.01)
    p.box((-0.98, -0.43, 0.30), (-0.42, 0.43, 0.60), GREEN, bevel=0.012)
    p.box((-0.98, -0.57, 0.46), (-0.42, 0.57, 0.60), GREEN, bevel=0.010)
    cushion(p, (0.56, 1.13, 0.13), "vehicle_vinyl_black", 0.045, 0.022, 9, 0.006, (-0.70, 0, 0.595), (0, -4, 0), dent=0.010, piping="vehicle_paint_yellow")
    cushion(p, (0.52, 1.10, 0.11), "vehicle_vinyl_black", 0.045, 0.016, 9, 0.006, (-1.00, 0, 0.70), (0, -101, 0), piping="vehicle_paint_yellow")
    p.box((0.05, -0.36, 0.30), (0.32, 0.36, 0.56), GREEN, bevel=0.018, segments=3)
    p.box((0.319, -0.22, 0.34), (0.326, 0.22, 0.52), BLACK, bevel=0.003)
    cushion(p, (0.34, 0.80, 0.11), "vehicle_vinyl_black", 0.045, 0.018, 6, 0.005, (0.19, 0, 0.555), (0, -2, 0), dent=0.010, piping="vehicle_paint_yellow")
    cushion(p, (0.20, 0.70, 0.06), "vehicle_vinyl_black", 0.028, 0.010, 0, 0, (0.030, 0, 0.86), (0, -98, 0))
    for y in (-0.30, 0.30):
        p.tube([(0.05, y, 0.55), (-0.005, y, 0.80), (-0.015, y, 1.06)], 0.010, BLACK, sides=10)
    p.tube([(-0.015, -0.565, 1.06), (-0.015, 0.565, 1.06)], 0.0125, "steel_bare", sides=12)
    # ---- driver's controls: handlebar on its column, meter, instrument cowl
    hb = Vector((0.52, 0, 1.00))
    p.tube([(0.98, 0, 0.42), (0.80, 0, 0.72), hb], 0.024, BLACK, sides=16)
    p.tube([hb + Vector((-0.09, -0.31, 0.03)), hb + Vector((-0.03, -0.20, 0.02)), hb + Vector((0, -0.08, 0)), hb + Vector((0, 0.08, 0)), hb + Vector((-0.03, 0.20, 0.02)), hb + Vector((-0.09, 0.31, 0.03))], 0.0125, CHROME, sides=14)
    for s in (-1, 1):
        p.cylinder(hb + Vector((-0.0935, s * 0.322, 0.0305)), hb + Vector((-0.040, s * 0.215, 0.021)), 0.0175, "rubber", sides=20, bevel=0.004)
        p.tube([hb + Vector((0.0, s * 0.17, 0.018)), hb + Vector((0.02, s * 0.19, 0.012)), hb + Vector((-0.03, s * 0.31, 0.010))], 0.0052, "steel_bare", sides=8)
    pod = [[(x, w * math.cos(a), z + hh * math.sin(a)) for a in [2 * math.pi * k / 24 for k in range(24)]] for x, w, hh, z in
           ((0.46, 0.055, 0.030, 1.015), (0.47, 0.090, 0.046, 1.020), (0.56, 0.098, 0.052, 1.018), (0.64, 0.070, 0.036, 1.005), (0.67, 0.030, 0.016, 1.0))]
    loft(p, pod, BLACK)
    dial = [p.lathe([(0.036, 0.0), (0.036, 0.006), (0.031, 0.007), (0.030, 0.001)], CHROME, sides=32), p.lathe([(0, 0.0015), (0.0305, 0.0015)], "vehicle_dial_face", sides=32)]
    place(place(dial, (0, 0, 0), (0, -72, 0)), (0.4585, 0, 1.022))
    p.box((0.60, 0.25, 0.86), (0.72, 0.40, 1.00), "steel_grey", bevel=0.012, segments=3)
    p.box((0.5975, 0.268, 0.93), (0.6005, 0.382, 0.975), "vehicle_lamp_sign", bevel=0.001)
    p.tube([(0.66, 0.325, 0.88), (0.80, 0.33, 0.70)], 0.010, BLACK, sides=8)
    shelf = [(q.x - 0.03, q.y * 0.96) for q in (N.pos(-us + 2 * us * k / 40, 0.60) for k in range(41))]
    p.extrude([(0.67, -0.555), *shelf, (0.67, 0.555)], 0.012, BLACK, plane="xy", at=0.855, bevel=0.003)
    p.box((0.62, -0.12, 0.306), (0.74, -0.05, 0.335), "rubber", bevel=0.006, rot=(0, -18, 0))
    # ---- running gear: trailing-link front end, guard, rear arms, exhaust
    c = Vector((A_FRONT, 0, A_R))
    mudguard(p, c, 0.236, 0.150, -8, 172, GREEN, 0.040)
    for s in (-1, 1):
        p.tube([c + Vector((0, s * 0.070, 0)), c + Vector((-0.10, s * 0.075, 0.03)), c + Vector((-0.155, s * 0.060, 0.14)), c + Vector((-0.12, s * 0.030, 0.255))], 0.0135, BLACK, sides=12)
        p.cylinder(c + Vector((0, s * 0.052, 0)), c + Vector((0, s * 0.084, 0)), 0.018, "steel_bare", sides=18)
        spring(p, c + Vector((-0.05, s * 0.088, 0.03)), c + Vector((-0.10, s * 0.080, 0.235)), 0.022, 0.0042, 8, "vehicle_paint_yellow")
        p.cylinder(c + Vector((-0.05, s * 0.088, 0.02)), c + Vector((-0.10, s * 0.080, 0.25)), 0.010, "steel_bare", sides=12)
        p.tube([(-0.52, s * 0.36, 0.25), (A_REAR, s * 0.43, A_R)], 0.026, BLACK, sides=12)
        p.cylinder((A_REAR, s * 0.18, A_R + 0.02), (A_REAR, s * 0.50, A_R), 0.020, BLACK, sides=14)
        arch = [(A_REAR + 0.262 * math.cos(math.radians(a)), A_R + 0.262 * math.sin(math.radians(a))) for a in range(-4, 185, 9)]
        v = [(x, s * y, z) for x, z in arch for y in (0.435, 0.592)]
        raw(p, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if s > 0 else (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(arch) - 1)], BLACK)
        wall = [(x, s * 0.435, z) for x, z in arch]
        raw(p, wall, [tuple(range(len(wall))) if s > 0 else tuple(reversed(range(len(wall))))], BLACK)
    p.box((-1.10, -0.20, 0.13), (-0.66, 0.20, 0.30), "iron_dark", bevel=0.03, segments=3)
    p.cylinder((-1.20, -0.26, 0.225), (-1.20, 0.10, 0.225), 0.050, "iron_dark", sides=24, bevel=0.012)
    p.tube([(-1.20, 0.10, 0.225), (-1.24, 0.17, 0.215), (-1.31, 0.18, 0.210)], 0.015, "iron_dark", sides=12)
    if wheels:
        auto_wheel(p, tuple(c), 1)
        for s in (-1, 1):
            auto_wheel(p, (A_REAR, s * A_TRACK, A_R), s)


WHEELS_AUTO = [(107.5, 0, 20.5), (-82, 52, 20.5), (-82, -52, 20.5)]


@piece("kit.vehicle.auto_rickshaw_static", replaces="NsAuto and traffic SharedAuto", wheels_cm=WHEELS_AUTO)
def _(p):
    auto(p, True)


@piece("kit.vehicle.auto_rickshaw_body", replaces="NsAuto without wheels", wheel="kit.vehicle.wheel_auto", wheels_cm=WHEELS_AUTO)
def _(p):
    auto(p, False)


@piece("kit.vehicle.wheel_auto", pivot="wheel centre, axle along Y, outer face toward +Y; turn 180 about Z for the right side", radius_cm=20.5, width_cm=9.8)
def _(p):
    auto_wheel(p)


# ------------------------------------------------------------ scooter
S_AXLE, S_R = 0.665, 0.25


def scooter_wheel(p, x, front):
    """12-inch alloy: five twin spokes, a drilled disc in front and a finned drum behind."""
    tyre(p, S_R, 0.158, 0.098, at=(x, 0, S_R), lugs=40, groove=0.0026, ribs=3)
    at = (x, 0, S_R)
    turn(p, [(0.142, 0.030), (0.148, 0.037), (0.158, 0.040), (0.163, 0.037), (0.156, 0.030), (0.150, 0.018), (0.150, -0.018), (0.156, -0.030), (0.163, -0.037), (0.158, -0.040), (0.148, -0.037), (0.142, -0.030), (0.141, 0.0), (0.142, 0.030)],
         "vehicle_chassis_black", at, 72)
    turn(p, [(0, 0.034), (0.016, 0.034), (0.026, 0.030), (0.040, 0.026), (0.044, 0.014), (0.044, -0.014), (0.040, -0.026), (0.026, -0.030), (0, -0.034)], BLACK, at, 36)
    for k in range(5):
        for d in (-9, 9):
            a0, a1 = math.radians(k * 72 + d * 0.6), math.radians(k * 72 + d * 1.5)
            rings = []
            for t in (0.0, 0.3, 0.7, 1.0):
                rr, a = 0.036 + 0.112 * t, a0 + (a1 - a0) * t
                w, h = 0.0085 - 0.002 * math.sin(math.pi * t), 0.018 - 0.004 * t
                c = Vector((rr * math.cos(a), 0, rr * math.sin(a)))
                s = Vector((-math.sin(a), 0, math.cos(a)))
                rings.append([c + s * (w * q[0]) + Vector((0, h * q[1], 0)) for q in ((-1, -0.7), (-0.6, -1), (0.6, -1), (1, -0.7), (1, 0.7), (0.6, 1), (-0.6, 1), (-1, 0.7))])
            place(loft(p, rings, BLACK, smooth=40), at)
    if front:
        disc(p, lambda r: 0.050, 0.055, 0.105, 12, lambda a: circle(a, 0.083, 0.007 / 0.083, 0.007, 10), "steel_bare", at, 1, 0.010)
        disc(p, lambda r: 0.046, 0.055, 0.105, 12, lambda a: circle(a, 0.083, 0.007 / 0.083, 0.007, 10), "steel_bare", at, -1, 0.010)
        turn(p, [(0.030, 0.046), (0.060, 0.047), (0.060, 0.044), (0.030, 0.040)], BLACK, at, 32)
        p.extrude(rounded([(x - 0.115, 0.255), (x - 0.045, 0.300), (x - 0.060, 0.350), (x - 0.125, 0.330)], 0.018), 0.034, "vehicle_rim_silver", plane="xz", at=0.032, bevel=0.006)
    else:
        turn(p, [(0.0, -0.052), (0.050, -0.052), (0.070, -0.046), (0.074, -0.030), (0.074, 0.02)], "vehicle_rim_silver", at, 40)


def scooter(p, paint):
    seam = 0.0015
    # ---- the tail: one lofted skin, cut into side covers, tail piece and belly
    top = spline([(-0.875, 0.700), (-0.80, 0.722), (-0.60, 0.724), (-0.35, 0.700), (-0.15, 0.672), (-0.02, 0.640), (0.03, 0.600)])
    bot = spline([(-0.875, 0.640), (-0.80, 0.592), (-0.665, 0.545), (-0.50, 0.470), (-0.33, 0.395), (-0.18, 0.330), (-0.02, 0.312), (0.03, 0.330)])
    wid = spline([(-0.875, 0.040), (-0.84, 0.080), (-0.74, 0.128), (-0.55, 0.168), (-0.33, 0.182), (-0.15, 0.170), (-0.02, 0.140), (0.03, 0.105)])

    def tail(u, v):
        t, b, w = top(v), bot(v), wid(v)
        c, s = math.cos(u), math.sin(u)
        n = 2.0 / 2.9
        y, z = math.copysign(abs(c) ** n, c), math.copysign(abs(s) ** n, s)
        return Vector((v, w * y * (1 - 0.18 * max(0.0, -z)), (t + b) / 2 + (t - b) / 2 * z))
    S = Surf(tail, (-math.pi, math.pi), (-0.875, 0.03), (120, 60))
    for a, b, mat in ((-0.86, -0.70, "a"), (-0.70, 0.028, "b")):
        n = 26
        line = [a + (b - a) * i / n for i in range(n + 1)]
        up = [(math.pi / 2 - 0.42, v) for v in line] if mat == "b" else [(math.pi / 2, v) for v in line]
        dn = [(-0.62 if v < -0.33 else -0.62 - 0.6 * ease(-0.33, -0.1, v), v) for v in line]
        panel(p, S, dn + up[::-1], paint, [], (0.10, 0.026), 0.012, gap=seam, mirror=True, open_edge=(lambda u, v: u > math.pi / 2 - 1e-3) if mat == "a" else None)
    under = [-0.84 + 0.86 * i / 24 for i in range(25)]
    lower = [(-0.60 if v < -0.33 else -0.60 - 0.6 * ease(-0.33, -0.1, v), v) for v in under]
    panel(p, S, [(-math.pi / 2, v) for v in under] + lower[::-1], "plastic_black", [], (0.10, 0.03), 0.0, lift=-0.006, mirror=True, open_edge=lambda u, v: True)
    panel(p, S, [(math.pi / 2 - 0.46, v) for v in under] + [(math.pi / 2 + 0.46, v) for v in under[::-1]], "plastic_black", [], (0.10, 0.03), 0.0, lift=-0.004)
    zz = spline([(-0.80, 0.684), (-0.66, 0.668), (-0.48, 0.606), (-0.30, 0.528), (-0.10, 0.486)])
    line = [S.inv(x, zz(x), SIDE) for x in [-0.80 + 0.70 * i / 40 for i in range(41)]]
    front = [S.pos(2 * math.pi * k / 40, 0.024) for k in range(40)]
    raw(p, [Vector((0.040, 0, 0.47)), *front], [(0, 1 + k, 1 + (k + 1) % 40) for k in range(40)], "plastic_black", smooth=60)
    pts, nn = S.path(line)
    mirrored(p, sweep(p, pts, nn, pill(0.010, 0.0035, 3, -0.002), CHROME, taper=lambda t: 0.25 + 0.75 * min(1, 5 * t, 5 * (1 - t))))
    # ---- saddle: two-level vinyl with a stitched welt
    stop = spline([(-0.72, 0.752), (-0.62, 0.765), (-0.50, 0.762), (-0.42, 0.748), (-0.30, 0.740), (-0.12, 0.742), (-0.01, 0.728), (0.02, 0.710)])
    sw = spline([(-0.72, 0.085), (-0.66, 0.122), (-0.50, 0.142), (-0.36, 0.146), (-0.22, 0.130), (-0.08, 0.098), (0.0, 0.072), (0.02, 0.05)])
    rings, welt = [], []
    for i in range(31):
        x = -0.725 + 0.745 * i / 30
        w, z1, z0 = sw(x), stop(x), top(x) - 0.012
        k = 1 - 0.75 * max(0.0, 1 - i / 2.0) ** 2 - 0.55 * max(0.0, 1 - (30 - i) / 2.0) ** 2
        w *= k
        zz = z0 + (z1 - z0) * (0.55 + 0.45 * k)
        rings.append([(x, w * a, z0 + (zz - z0) * b) for a, b in ((-0.96, 0), (-1.0, 0.25), (-1.0, 0.55), (-0.93, 0.80), (-0.78, 0.94), (-0.45, 1.0), (0, 1.0), (0.45, 1.0), (0.78, 0.94), (0.93, 0.80), (1.0, 0.55), (1.0, 0.25), (0.96, 0))])
        welt.append((x, w * 0.945, z0 + (zz - z0) * 0.79))
    loft(p, rings, "vehicle_vinyl_black", smooth=60)
    for s in (-1, 1):
        p.tube([(x, s * (y + 0.001), z) for x, y, z in welt[1:-1]], 0.0028, "vehicle_vinyl_tan", sides=6)
    # ---- grab rail, tail lamp, rear guard and plate
    p.tube([(-0.56, -0.158, 0.690), (-0.66, -0.158, 0.728), (-0.78, -0.140, 0.748), (-0.855, -0.090, 0.752), (-0.872, 0.0, 0.752), (-0.855, 0.090, 0.752), (-0.78, 0.140, 0.748), (-0.66, 0.158, 0.728), (-0.56, 0.158, 0.690)], 0.0095, "vehicle_rim_silver", sides=14)
    lampz = [[(x, w * math.cos(a), 0.668 + h * math.sin(a)) for a in [2 * math.pi * k / 20 for k in range(20)]] for x, w, h in ((-0.835, 0.062, 0.026), (-0.880, 0.060, 0.025), (-0.893, 0.045, 0.018), (-0.897, 0.020, 0.008))]
    loft(p, lampz, "vehicle_lamp_tail")
    for s in (-1, 1):
        ind = [[(x, s * 0.095 + w * math.cos(a), 0.665 + h * math.sin(a)) for a in [2 * math.pi * k / 16 for k in range(16)]] for x, w, h in ((-0.80, 0.030, 0.017), (-0.858, 0.027, 0.016), (-0.868, 0.012, 0.008))]
        loft(p, ind, "vehicle_lamp_amber")
    mudguard(p, (-S_AXLE, 0, S_R), 0.286, 0.126, 60, 146, "plastic_black", 0.03, 18)
    sweep(p, [(-0.80, 0, 0.610), (-0.875, 0, 0.540), (-0.895, 0, 0.440), (-0.900, 0, 0.350)], Vector((-1, 0, 0.3)).normalized(), [(-0.065, 0), (0.065, 0), (0.062, 0.006), (-0.062, 0.006)], "plastic_black")
    plate(p, (-0.893, 0, 0.462), (0.200, 0.095), -1, tilt=10)
    # ---- footboard with rubber ribs
    deck = [(-0.06, 0.150), (0.02, 0.172), (0.20, 0.178), (0.34, 0.160)]
    out = rounded(deck + [(x, -y) for x, y in reversed(deck)], 0.03)
    p.extrude(out, 0.030, paint, plane="xy", at=0.292, bevel=0.010)
    p.extrude([(x * 0.94 + 0.006, y * 0.90) for x, y in out], 0.004, "rubber", plane="xy", at=0.321, bevel=0.0015)
    for k in range(-6, 7):
        p.box((0.0, k * 0.0235 - 0.004, 0.323), (0.30, k * 0.0235 + 0.004, 0.328), "rubber", bevel=0.0015, segments=1)
    p.extrude(rounded([(-0.10, 0.10), (0.30, 0.12), (0.30, -0.12), (-0.10, -0.10)], 0.03), 0.06, BLACK, plane="xy", at=0.235, bevel=0.012)
    # ---- apron: bowed front skin, knee shield behind, joined by a black welt
    aw = spline([(0.300, 0.150), (0.40, 0.182), (0.55, 0.208), (0.72, 0.212), (0.85, 0.185), (0.945, 0.110)])
    ax = spline([(0.300, 0.335), (0.45, 0.372), (0.70, 0.418), (0.945, 0.440)])
    keel = spline([(0.300, 0.050), (0.45, 0.066), (0.53, 0.112), (0.60, 0.160), (0.72, 0.176), (0.82, 0.150), (0.945, 0.090)])
    A = Surf(lambda u, v: Vector((ax(v) + keel(v) * (1 - abs(u) ** 1.9), aw(v) * u, v)), (-1, 1), (0.300, 0.945), (60, 60))
    B = Surf(lambda u, v: Vector((ax(v) - 0.022 - 0.030 * (1 - u * u) * ease(0.35, 0.5, v), -aw(v) * u, v)), (-1, 1), (0.300, 0.945), (60, 60))
    rim = [(-1 + 2 * i / 20, 0.302) for i in range(21)] + [(1, 0.302 + 0.638 * i / 26) for i in range(1, 27)] + [(1 - 2 * i / 20, 0.940) for i in range(1, 21)] + [(-1, 0.940 - 0.638 * i / 26) for i in range(1, 26)]
    vent = [rounded([(s * 0.40, 0.470 + k * 0.024), (s * 0.82, 0.500 + k * 0.024), (s * 0.82, 0.511 + k * 0.024), (s * 0.40, 0.484 + k * 0.024)], 0.004, 3) for s in (-1, 1) for k in range(3)]
    panel(p, A, rim, paint, vent, (0.08, 0.016), 0.012, 0.008)
    panel(p, B, rim, paint, [], (0.09, 0.03), 0.010)
    p.tube([(ax(v) - 0.009, aw(v) * 1.004, v) for v in [0.305 + 0.63 * i / 40 for i in range(41)]] + [(ax(0.94) + keel(0.94) * (1 - u ** 1.9) * 0.5 - 0.008, aw(0.94) * u, 0.942) for u in (0.8, 0.5, 0.2)] +
           [(ax(0.94) + keel(0.94) * (1 - u ** 1.9) * 0.5 - 0.008, -aw(0.94) * u, 0.942) for u in (0.2, 0.5, 0.8)] + [(ax(v) - 0.009, -aw(v) * 1.004, v) for v in [0.935 - 0.63 * i / 40 for i in range(41)]], 0.0085, BLACK, sides=10)
    for s in (-1, 1):  # daytime light bars in the apron and a glovebox hook
        bar = [(s * (0.42 + 0.42 * i / 14), 0.640 + 0.055 * i / 14) for i in range(15)]
        ribbon(p, A, bar, 0.010, 0.0055, "vehicle_lamp_head", closed=False)
        ribbon(p, A, bar, 0.024, 0.0035, BLACK, closed=False)
    p.box((0.350, -0.085, 0.640), (0.372, 0.085, 0.760), BLACK, bevel=0.012, segments=3, rot=(0, 8, 0))
    p.tube([(0.392, 0, 0.815), (0.345, 0, 0.808), (0.340, 0, 0.835)], 0.0055, CHROME, sides=10)
    p.cylinder((0.400, -0.060, 0.835), (0.372, -0.060, 0.838), 0.013, CHROME, sides=20)
    # ---- fork, guard, wheels
    wheel = Vector((S_AXLE, 0, S_R))
    head = Vector((0.455, 0, 0.93))
    rake = (head - wheel).normalized()
    for s in (-1, 1):
        o = Vector((0, s * 0.072, 0))
        p.cylinder(wheel + o - rake * 0.02, wheel + o + rake * 0.21, 0.0195, "vehicle_rim_silver", sides=20, bevel=0.004)
        p.cylinder(wheel + o + rake * 0.21, wheel + o + rake * 0.36, 0.0135, CHROME, sides=18)
        p.cylinder(wheel + o + rake * 0.205, wheel + o + rake * 0.225, 0.0215, "rubber", sides=20, bevel=0.003)
        p.cylinder((S_AXLE, s * 0.060, S_R), (S_AXLE, s * 0.100, S_R), 0.010, "steel_bare", sides=6, bevel=0.002)
    c = wheel + rake * 0.330
    p.box((c.x - 0.022, -0.090, c.z - 0.013), (c.x + 0.022, 0.090, c.z + 0.013), BLACK, bevel=0.010, segments=3, rot=(0, -17, 0))
    p.cylinder(c, head + rake * 0.05, 0.022, BLACK, sides=20)
    mudguard(p, wheel, 0.283, 0.118, 28, 168, paint, 0.034, 24)
    # ---- handlebar, nacelle with headlamp, instruments, mirrors
    nac = []
    for x, w, h, z in ((0.420, 0.080, 0.022, 1.000), (0.428, 0.125, 0.040, 0.998), (0.455, 0.138, 0.054, 0.993), (0.500, 0.130, 0.060, 0.985), (0.545, 0.108, 0.056, 0.978), (0.572, 0.090, 0.049, 0.974), (0.578, 0.084, 0.045, 0.973)):
        nac.append([(x, w * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), z + h * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) for a in [2 * math.pi * k / 32 for k in range(32)]])
    loft(p, nac, paint, smooth=60)

    def oval(xw, mat):
        return loft(p, [[(x, 0.084 * k * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 0.973 + 0.045 * k * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) for a in [2 * math.pi * i / 32 for i in range(32)]] for x, k in xw], mat, smooth=60)
    oval(((0.574, 1.05), (0.584, 1.04), (0.588, 0.98), (0.584, 0.93)), CHROME)
    oval(((0.582, 0.90), (0.5835, 0.88)), "vehicle_reflector")
    oval(((0.584, 0.42), (0.590, 0.36), (0.592, 0.15)), "vehicle_lamp_head")
    oval(((0.586, 0.97), (0.598, 0.90), (0.606, 0.70), (0.611, 0.35), (0.6095, 0.34), (0.6045, 0.68), (0.596, 0.88), (0.585, 0.95)), GLASS)
    dash = p.box((-0.040, -0.090, 0), (0.040, 0.090, 0.006), BLACK, bevel=0.012, segments=3)
    face = p.box((-0.030, -0.076, 0.006), (0.030, 0.076, 0.0075), "vehicle_glass_dark_edge", bevel=0.0005, segments=1)
    place([dash, face], (0, 0, 0), (0, -38, 0))
    place([dash, face], (0.428, 0, 1.032))
    bar = [(0.375, -0.300, 1.012), (0.420, -0.200, 1.008), (0.455, -0.110, 0.998), (0.460, 0, 0.995), (0.455, 0.110, 0.998), (0.420, 0.200, 1.008), (0.375, 0.300, 1.012)]
    p.tube(bar, 0.0115, BLACK, sides=14)
    for s in (-1, 1):
        a, b = Vector((0.4185, s * 0.205, 1.008)), Vector((0.362, s * 0.330, 1.013))
        p.cylinder(a, b, 0.0165, "rubber", sides=20, bevel=0.004)
        for k in range(7):
            q = a.lerp(b, 0.18 + 0.10 * k)
            p.cylinder(q, q + (b - a).normalized() * 0.005, 0.0180, "rubber", sides=20, bevel=0.0015)
        p.box((0.404, s * 0.172 - 0.022, 0.990), (0.446, s * 0.172 + 0.022, 1.030), "plastic_black", bevel=0.009, segments=3)
        p.tube([(0.440, s * 0.180, 1.004), (0.458, s * 0.205, 1.000), (0.425, s * 0.290, 0.998), (0.408, s * 0.328, 0.998)], 0.0050, "steel_bare", sides=10)
        wing_mirror(p, (0.428, s * 0.172, 1.030), (0.440, s * 0.283, 1.088), (0.054, 0.040))
        ind = [[(x, s * w0 + w * math.cos(a), 0.968 + h * math.sin(a)) for a in [2 * math.pi * k / 16 for k in range(16)]] for x, w0, w, h in ((0.500, 0.125, 0.024, 0.018), (0.552, 0.118, 0.022, 0.016), (0.562, 0.114, 0.012, 0.009))]
        loft(p, ind, "vehicle_lamp_amber")
        p.tube([(0.445, s * 0.150, 1.0), (0.475, s * 0.085, 0.965), (0.460, s * 0.040, 0.90)], 0.0035, "rubber", sides=8)
    # ---- engine, transmission case, exhaust, stand
    case = rounded([(-0.735, 0.205), (-0.66, 0.178), (-0.30, 0.205), (-0.215, 0.255), (-0.225, 0.345), (-0.32, 0.370), (-0.62, 0.335), (-0.735, 0.300)], 0.045, 6)
    p.extrude(case, 0.050, "vehicle_rim_silver", plane="xz", at=0.072, bevel=0.012)
    p.extrude([(-0.475 + (x + 0.475) * 0.86, 0.272 + (z - 0.272) * 0.78) for x, z in case], 0.012, BLACK, plane="xz", at=0.120, bevel=0.005)
    for x, z in ((-0.70, 0.235), (-0.60, 0.200), (-0.40, 0.205), (-0.26, 0.262), (-0.30, 0.345), (-0.46, 0.345), (-0.66, 0.315)):
        p.cylinder((x, 0.121, z), (x, 0.127, z), 0.006, "steel_bare", sides=6, bevel=0.001)
    p.tube([(-0.40, 0.130, 0.270), (-0.40, 0.150, 0.270), (-0.52, 0.152, 0.215), (-0.55, 0.156, 0.212)], 0.008, "steel_bare", sides=10)
    p.cylinder((-0.548, 0.140, 0.212), (-0.548, 0.182, 0.212), 0.011, "rubber", sides=16, bevel=0.003)
    p.box((-0.42, -0.085, 0.235), (-0.16, 0.075, 0.385), BLACK, bevel=0.025, segments=3)
    for k in range(6):
        p.box((-0.150 + k * 0.014, -0.075, 0.250), (-0.145 + k * 0.014, 0.065, 0.350), "vehicle_rim_silver", bevel=0.0015, segments=1)
    p.tube([(-0.10, -0.03, 0.255), (-0.14, -0.080, 0.215), (-0.30, -0.115, 0.205), (-0.42, -0.128, 0.225)], 0.014, "steel_bare", sides=12)
    muff = p.lathe([(0.0, 0.0), (0.014, 0.0), (0.020, 0.02), (0.046, 0.06), (0.050, 0.10), (0.050, 0.34), (0.044, 0.375), (0.022, 0.385), (0.020, 0.40), (0.012, 0.40), (0.012, 0.37), (0, 0.37)], BLACK, sides=32, smooth=40)
    place(muff, (0, 0, 0), (0, -80, 0))
    place(muff, (-0.42, -0.128, 0.225))
    p.extrude(rounded([(-0.75, 0.262), (-0.53, 0.225), (-0.52, 0.275), (-0.74, 0.318)], 0.014), 0.004, CHROME, plane="xz", at=-0.186, bevel=0.0015)
    for s in (-1, 1):
        spring(p, (-0.655, s * 0.092, 0.300), (-0.560, s * 0.100, 0.520), 0.0215, 0.0040, 9, paint)
        p.cylinder((-0.662, s * 0.092, 0.285), (-0.552, s * 0.100, 0.540), 0.0095, "steel_bare", sides=14)
        p.tube([(-0.30, s * 0.085, 0.235), (-0.345, s * 0.118, 0.090), (-0.352, s * 0.135, 0.008)], 0.011, BLACK, sides=12)
        p.box((-0.375, s * 0.137 - 0.020, 0.0), (-0.330, s * 0.137 + 0.020, 0.008), BLACK, bevel=0.003)
    p.tube([(-0.338, -0.112, 0.115), (-0.338, 0.112, 0.115)], 0.009, BLACK, sides=12)
    p.tube([(-0.345, 0.118, 0.095), (-0.42, 0.150, 0.105), (-0.455, 0.165, 0.112)], 0.0075, BLACK, sides=10)
    for s in (-1, 1):  # pillion pegs, folded
        p.box((-0.32, s * 0.176 - 0.012, 0.335), (-0.25, s * 0.176 + 0.012, 0.352), "rubber", bevel=0.005)
    scooter_wheel(p, S_AXLE, True)
    scooter_wheel(p, -S_AXLE, False)


@piece("kit.vehicle.scooter", replaces="AddScooter (red)", wheels_cm=[(66.5, 0, 25), (-66.5, 0, 25)])
def _(p):
    scooter(p, "vehicle_paint_red")


@piece("kit.vehicle.scooter_teal", replaces="AddScooter (second colour)", wheels_cm=[(66.5, 0, 25), (-66.5, 0, 25)])
def _(p):
    scooter(p, "vehicle_paint_teal")
