"""Vehicles of Nabapara: the yellow taxi. Original designs without badges. The other vehicles are imported at the foot of this file.

Every vehicle faces +X with its pivot on the ground at the centre; the driver sits on the right (-Y), as in India.
<name>_static carries its wheels, <name>_body leaves them out, and wheels_cm in the build report gives each wheel centre."""
import math

from mathutils import Vector

from kit_vehicle_lib import (FRONT, SIDE, TOP, Shell, Surf, circle, cushion, dense, disc, ease, loft, mirrored, panel, pill, place, raw, ribbon,
                             ring_super, rounded, rrect, spline, sweep, turn, tyre)
from kit_vehicle_fit import BLACK, CHROME, GLASS, plate, round_lamp, steering_wheel, wing_mirror, wiper
from pwkit import piece

YELLOW = "vehicle_paint_yellow"


# ------------------------------------------------------------ the taxi
T_AXLE, T_TRACK, T_R = 1.18, 0.70, 0.31
LAMP_Y, LAMP_Z = 0.600, 0.672
T_RING = (6.5, 4.5)
_bonnet = spline([(0.6, 0.965), (0.95, 0.958), (1.3, 0.945), (1.7, 0.912), (1.95, 0.868), (2.12, 0.810)])
_boot = spline([(-2.12, 0.735), (-1.95, 0.822), (-1.7, 0.882), (-1.4, 0.920), (-1.0, 0.94), (0.0, 0.95)])
_crest = spline([(-2.12, 0.690), (-1.95, 0.782), (-1.6, 0.852), (-1.2, 0.895), (-0.7, 0.93), (0.5, 0.93), (0.95, 0.920), (1.4, 0.900), (1.75, 0.876), (1.98, 0.838), (2.12, 0.79)])


def taxi_body():
    def prof(z):
        d = max(0.0, (0.56 - z) / 0.34) ** 2
        return 2.085 - 0.07 * d, -2.095 + 0.08 * d, 0.800 - 0.040 * d

    def top(x, y):
        c = _bonnet(x) if x > 0.3 else _boot(x)
        k = ease(0.36, 0.55, abs(y))
        return c + (_crest(x) - c) * k + 0.018 * max(0.0, 1 - (y / 0.42) ** 2) * ease(0.7, 1.1, x)

    def power(x, y):
        e, f = max(ease(0.9, 1.7, x), ease(-0.9, -1.7, x)), ease(0.9, 1.7, x)
        return 13 - (6 * ease(0.25, 0.60, abs(y)) + 1.5) * e + 3.0 * f, 3.2 - 0.6 * e

    def bulge(q):
        fwd = 0.0
        if q.x > 1.55:  # the lamp pods grow out of the wings
            d = math.hypot(abs(q.y) - LAMP_Y, q.z - LAMP_Z)
            fwd = max(0.0, 2.045 - q.x) * (1 - ease(0.095, 0.21, d)) * ease(1.62, 1.86, q.x)
        if abs(q.y) < 0.6:
            return Vector((fwd, 0, 0))
        s = 1 if q.y > 0 else -1
        k = ease(0.60, 0.74, abs(q.y))
        out = 0.0
        for cx in (-T_AXLE, T_AXLE):
            d = math.hypot(q.x - cx, q.z - T_R)
            out += 0.011 * math.exp(-((d - 0.375) / 0.030) ** 2) + 0.010 * math.exp(-((d - 0.36) / 0.20) ** 2)
        return Vector((fwd, s * out * k, 0))
    return Shell(ring_super(2.09, 0.80, T_RING), 0.22, 0.56, prof, top, power, bulge, ref=(11, 3), half=0.80, rise=0.37, grid=(260, 90))


def taxi_cabin():
    def prof(z):
        t = (z - 0.90) / 0.520
        return 0.905 - 0.33 * t - 0.03 * t * t, -1.37 + 0.36 * t + 0.05 * t * t, 0.735 - 0.076 * t - 0.030 * t * t

    def top(x, y):
        return 1.552 - 0.030 * ((x + 0.22) / 0.8) ** 2
    return Shell(ring_super(1.135, 0.735, 5.0), 0.86, 1.420, prof, top, lambda x, y: (3.6, 2.2), None, ref=(3.6, 2.2), half=0.63, rise=0.130, xm=-0.23, grid=(200, 60))


def arch(cx, r, a0, a1, n=44, cz=T_R):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def taxi_wheel(p, at=(0, 0, 0), side=1):
    """15-inch steel wheel: treaded tyre, pressed cream centre with slots, chrome nave plate."""
    tyre(p, T_R, 0.190, 0.165, at=at, side=side, lugs=30, per=3)
    turn(p, [(0.172, 0.040), (0.180, 0.052), (0.186, 0.066), (0.197, 0.070), (0.199, 0.064), (0.190, 0.058), (0.188, 0.030), (0.172, 0.010), (0.170, -0.030), (0.186, -0.050), (0.197, -0.066), (0.199, -0.060)],
         "vehicle_paint_cream", at, 64, side)
    y = spline([(0.05, 0.050), (0.085, 0.056), (0.115, 0.050), (0.140, 0.030), (0.160, 0.026), (0.175, 0.034)])
    disc(p, y, 0.055, 0.174, 10, lambda a: [(a + q[0] / 0.152, 0.152 + q[1]) for q in rrect(-0.016, 0.016, -0.0065, 0.0065, 0.006, 4)], "vehicle_paint_cream", at, side)
    turn(p, [(0.0, 0.086), (0.030, 0.084), (0.062, 0.076), (0.088, 0.064), (0.100, 0.054), (0.104, 0.050), (0.100, 0.046)], CHROME, at, 64, side)
    turn(p, [(0.0, 0.092), (0.020, 0.090), (0.026, 0.085)], YELLOW, at, 32, side)
    turn(p, [(0.170, -0.03), (0.150, -0.045), (0.0, -0.045)], BLACK, at, 24, side)
    place(p.tube([(0.193, 0.066, 0.0), (0.176, 0.078, 0.0)], 0.0035, "rubber", sides=8), at if side > 0 else (at[0], at[1], at[2]), (0, 0, 0 if side > 0 else 180))


def taxi(p, wheels):
    B, C = taxi_body(), taxi_cabin()
    half = B.total / 2
    seam = 0.0022
    door_f, door_m, door_r = 0.645, -0.225, -1.03
    # ---- wings, doors, sills, quarters (drawn once in side view, then mirrored)
    (un, vn), vb = B.inv(1.955, 0.480, TOP), 0.012
    ur = B.inv(-1.985, 0.505, TOP)[0] % B.total

    def over(x, z):
        """From the flank at height z over the shoulder until the panel is hidden under the cabin."""
        y = B.pos(*B.inv(x, z, SIDE)).y - 0.003
        return [(x, y), (x, 0.715)]
    wing = B.mix(("side", [(door_f, 0.225), (door_f, 0.84)]), ("top", over(door_f, 0.84) + [(0.885, 0.60), (1.3, 0.555), (1.7, 0.515), (1.955, 0.480)]),
                 ("uv", [(un, vn), (un, vb)]), ("uv", [(un, vb), (B.inv(1.545, 0.235, SIDE)[0], vb)]), ("side", arch(T_AXLE, 0.365, -8, 188)))
    lamp_z, lamp_y = LAMP_Z, LAMP_Y
    lamp_hole = B.draw(circle(lamp_y, lamp_z, 0.090, n=40), FRONT, 1, 0.01)
    side_lamp = B.draw(circle(0.600, 0.505, 0.034, n=24), FRONT, 1, 0.01)
    panel(p, B, wing, YELLOW, [lamp_hole, side_lamp], (0.045, 0.024), 0.016, 0.02, gap=seam, mirror=True)
    d1 = B.mix(("side", rounded([(door_m, 0.84, 0), (door_m, 0.300), (door_f, 0.300), (door_f, 0.84, 0)], 0.018)), ("top", over(door_f, 0.84) + over(door_m, 0.84)[::-1]))
    d2 = B.mix(("side", rounded([(door_r, 0.74, 0), (door_m, 0.84, 0), (door_m, 0.300), (-0.74, 0.300, 0)], 0.018)[1:]), ("side", arch(-T_AXLE, 0.445, 4, 72) + [(door_r, 0.74), (door_r, 0.81)]),
               ("top", over(door_r, 0.81) + over(door_m, 0.84)[::-1]))
    for d in (d1, d2):
        panel(p, B, d, YELLOW, [], (0.045, 0.024), 0.020, gap=seam, mirror=True)
    sill = B.draw([(door_f - 0.002, 0.225), (door_f - 0.002, 0.297), (-0.795, 0.297), (-0.810, 0.260), (-0.814, 0.225)], SIDE, 1)
    panel(p, B, sill, YELLOW, [], 0.03, 0.02, mirror=True)
    boot_top = [(-1.985, 0.505), (-1.75, 0.532), (-1.455, 0.545)]
    quarter = B.mix(("side", arch(-T_AXLE, 0.365, 188, 128)), ("side", arch(-T_AXLE, 0.365, 128, 50)[1:]), ("side", arch(-T_AXLE, 0.365, 50, 0)[1:]),
                    ("side", [(-0.815, 0.301), (-0.742, 0.301)] + arch(-T_AXLE, 0.445, 4, 72)), ("side", [(door_r, 0.74), (door_r, 0.81)]), ("top", over(door_r, 0.81) + [(-1.30, 0.60), (-1.455, 0.545)]),
                    ("top", boot_top[::-1]), ("uv", [(ur, B.inv(-1.985, 0.505, TOP)[1]), (ur, vb)]), ("uv", [(ur, vb), (B.inv(-1.545, 0.235, SIDE)[0], vb)]))
    tail = B.draw(rrect(0.585, 0.675, 0.520, 0.700, 0.044, 8), FRONT, -1, 0.012)
    panel(p, B, quarter, YELLOW, [tail], (0.045, 0.024), 0.016, 0.02, gap=seam, mirror=True)
    # ---- bonnet, boot lid, cowl, nose and tail panels
    K = B.crown(T_RING)
    bonnet = rounded([(0.955, 0.0, 0), (0.945, 0.35, 0.3), (0.885, 0.600, 0.02), (1.3, 0.555, 0.3), (1.7, 0.515, 0.3), (1.955, 0.480, 0.0), (2.005, 0.25, 0.3), (2.015, 0.0, 0), (2.005, -0.25, 0.3),
                      (1.955, -0.480, 0.0), (1.7, -0.515, 0.3), (1.3, -0.555, 0.3), (0.885, -0.600, 0.02), (0.945, -0.35, 0.3)])

    def bonnet_crease(q, n, x, y):
        return q + n * (0.010 * math.exp(-(y / 0.022) ** 2) * ease(0.95, 1.05, x) * (1 - ease(1.94, 2.01, x))), Surf(lambda a, b: K.pos(a, b) + K.normal(a, b) * (
            0.010 * math.exp(-(b / 0.022) ** 2) * ease(0.95, 1.05, a) * (1 - ease(1.94, 2.01, a)))).normal(x, y)
    panel(p, K, bonnet, YELLOW, [], (0.050, 0.011), 0.022, gap=seam, shape=bonnet_crease)
    cowl = rounded([(0.645, -0.715, 0.0), (0.885, -0.600, 0.02), (0.945, -0.35, 0.3), (0.955, 0.0, 0), (0.945, 0.35, 0.3), (0.885, 0.600, 0.02), (0.645, 0.715, 0)])
    slots = [rrect(0.915, 0.930, y - 0.045, y + 0.045, 0.006, 3) for y in (-0.36, -0.24, -0.12, 0.0, 0.12, 0.24, 0.36)]
    panel(p, K, cowl, YELLOW, slots, 0.03, 0.02, 0.010, gap=seam * 0.7)
    lid = rounded([(-1.445, 0.0, 0), (-1.455, 0.545, 0.02), (-1.75, 0.532, 0.3), (-1.985, 0.505, 0.0), (-2.035, 0.30, 0.3), (-2.045, 0, 0), (-2.035, -0.30, 0.3), (-1.985, -0.505, 0.0), (-1.75, -0.532, 0.3), (-1.455, -0.545, 0.02)])
    panel(p, K, lid, YELLOW, [], 0.036, 0.022, gap=seam)
    deck = rounded([(-1.03, 0.715, 0), (-1.30, 0.600, 0), (-1.455, 0.545, 0.01), (-1.445, 0.0, 0), (-1.455, -0.545, 0.01), (-1.30, -0.600, 0), (-1.03, -0.715, 0)])
    panel(p, K, deck, YELLOW, [], 0.03, 0.02)
    front_top = [B.inv(x, y, TOP) for x, y in dense([(1.955, -0.480), (2.005, -0.25), (2.015, 0.0), (2.005, 0.25), (1.955, 0.480)], 0.03, False)]
    grille = B.draw(rounded([(-0.30, 0.470), (0.30, 0.470), (0.405, 0.575), (0.330, 0.700), (-0.330, 0.700), (-0.405, 0.575)], 0.06, 8), FRONT, 1, 0.015)
    panel(p, B, [(-un, vb), (un, vb), *reversed(front_top)], YELLOW, [grille], (0.04, 0.024), 0.018, 0.035, gap=seam)
    rear_top = [B.inv(x, y, TOP) for x, y in dense([(-1.985, 0.505), (-2.035, 0.30), (-2.045, 0), (-2.035, -0.30), (-1.985, -0.505)], 0.03, False)]
    rear_top = [(u % B.total, v) for u, v in rear_top]
    panel(p, B, [(ur, vb), (2 * half - ur, vb), *reversed(rear_top)], YELLOW, [], (0.04, 0.024), 0.018, gap=seam)
    ribbon(p, B, grille, 0.020, 0.010, CHROME)
    for i in range(7):
        z = 0.497 + i * 0.0293
        w = 0.310 + 0.092 * (z - 0.470) / 0.105 if z < 0.575 else 0.402 - 0.070 * (z - 0.575) / 0.125
        pts, nn = B.path([B.inv(-w + 2 * w * k / 24, z, FRONT) for k in range(25)], -0.012)
        sweep(p, pts, nn, pill(0.011, 0.016, 3, -0.004), CHROME)
    for y in (-0.135, 0.135):
        pts, nn = B.path([B.inv(y, 0.476 + 0.218 * k / 8, FRONT) for k in range(9)], -0.022)
        sweep(p, pts, nn, pill(0.010, 0.010, 2, -0.004), BLACK)
    p.box((1.90, -0.45, 0.36), (1.92, 0.45, 0.74), BLACK, bevel=0.004)
    # ---- trim: rolled arch lips, spear, waist band, handles, lamps
    for cx in (-T_AXLE, T_AXLE):
        mirrored(p, ribbon(p, B, B.draw(arch(cx, 0.371, 2, 178, 40), SIDE, 1, 0.03, False), 0.015, 0.006, YELLOW, closed=False))
    for a, b in ((door_f + 0.012, 1.46), (door_m + 0.012, door_f - 0.012), (-0.94, door_m - 0.012)):
        k = max(8, int((b - a) / 0.03))
        line = [B.inv(a + (b - a) * i / k, 0.700, SIDE) for i in range(k + 1)]
        mirrored(p, sweep(p, *B.path(line), pill(0.017, 0.007, 3, -0.004), CHROME, taper=lambda t, far=abs(b) > 0.9: 1.0 if not far else 0.12 + 0.88 * min(1.0, 7 * ((1 - t) if b > 0 else t))))
    for a, b in ((door_f + 0.008, 1.50), (door_m + 0.008, door_f - 0.008), (door_r + 0.008, door_m - 0.008), (-1.60, door_r - 0.008)):
        z0, z1 = (lambda x: 0.775 - 0.012 * ease(0.8, 1.5, x) - 0.012 * ease(-0.9, -1.6, x)), 0.034
        k = max(6, int((b - a) / 0.04))
        xs = [a + (b - a) * i / k for i in range(k + 1)]
        tip = lambda x: z1 / 2 * (1 - max(ease(1.22, 1.50, x), ease(-1.32, -1.60, x)) * 0.93)
        band = B.draw([(x, z0(x) + z1 / 2 - tip(x)) for x in xs] + [(x, z0(x) + z1 / 2 + tip(x)) for x in reversed(xs)], SIDE, 1)
        panel(p, B, band, "vehicle_paint_blue", [], 0.02, 0.0, lift=0.0014, mirror=True)
    for x in (door_m + 0.115, door_r + 0.115):
        y = B.pos(*B.inv(x, 0.855, SIDE)).y
        obs = [p.lathe([(0, 0.004), (0.016, 0.003), (0.020, -0.004)], CHROME, sides=24)]
        place(obs, (0, 0, 0), (-90, 0, 0))
        place(obs, (x + 0.03, y, 0.852))
        obs.append(p.tube([(x + 0.03, y, 0.852), (x + 0.03, y + 0.022, 0.852), (x + 0.01, y + 0.028, 0.853), (x - 0.055, y + 0.028, 0.852), (x - 0.075, y + 0.018, 0.852)], 0.0068, CHROME, sides=12))
        obs.append(place(place(p.lathe([(0, 0.003), (0.008, 0.003), (0.010, -0.002)], CHROME, sides=20), (0, 0, 0), (-90, 0, 0)), (x + 0.03, y - 0.002, 0.815)))
        mirrored(p, obs)
    lx = B.pos(*B.inv(lamp_y, lamp_z, FRONT)).x
    for sy in (-1, 1):
        round_lamp(p, (lx + 0.022, sy * lamp_y, lamp_z), 0.086, depth=0.075)
        q = B.pos(*B.inv(0.600, 0.505, FRONT)).x
        round_lamp(p, (q + 0.006, sy * 0.600, 0.505), 0.032, "vehicle_lamp_amber", 0.03, bulb=False, sides=28, yaw=sy * 20)
    lens = B.draw(rrect(0.589, 0.671, 0.594, 0.696, 0.040, 8), FRONT, -1, 0.012)
    low = B.draw(rrect(0.589, 0.671, 0.524, 0.590, 0.036, 8), FRONT, -1, 0.012)
    panel(p, B, lens, "vehicle_lamp_tail", [], 0.012, 0.015, lift=0.010, mirror=True)
    panel(p, B, low, "vehicle_lamp_amber", [], 0.012, 0.015, lift=0.010, mirror=True)
    mirrored(p, ribbon(p, B, tail, 0.013, 0.014, CHROME))
    bar = B.draw([(0.586, 0.592), (0.674, 0.592)], FRONT, -1, 0.02, False)
    mirrored(p, ribbon(p, B, bar, 0.007, 0.014, CHROME, closed=False))
    # ---- bumpers with overriders, plates
    blade = [(-0.062, -0.004), (-0.055, 0.008), (-0.034, 0.019), (0.0, 0.024), (0.034, 0.019), (0.055, 0.008), (0.062, -0.004), (0.050, -0.002), (0.030, 0.008), (0, 0.012), (-0.030, 0.008), (-0.050, -0.002)]
    for s, n in ((1, 6.2), (-1, 4.4)):
        ring, pts = ring_super(2.142, 0.826, n)[1], []
        for i in range(65):
            x, y = ring(-1.24 + 2.48 * i / 64)
            pts.append(Vector((s * x * 2.142, y * 0.826, 0.385)))
        ups = [Vector((s * abs(q.x / 2.142) ** (n - 1) / 2.142, math.copysign(abs(q.y / 0.826) ** (n - 1) / 0.826, q.y), 0)).normalized() for q in pts]
        sweep(p, pts, ups, blade, CHROME, smooth=60)
        for y in (-0.40, 0.40):
            x = s * 2.142 * (1 - abs(y / 0.826) ** n) ** (1 / n)
            rings = []
            for z, w, d in ((0.290, 0.012, 0.018), (0.300, 0.024, 0.030), (0.350, 0.028, 0.036), (0.420, 0.027, 0.036), (0.475, 0.022, 0.030), (0.492, 0.010, 0.016)):
                rings.append([(x + s * (d * math.cos(a) * (1 if math.cos(a) > 0 else 0.2) - 0.002), y + w * math.sin(a), z) for a in [2 * math.pi * k / 16 for k in range(16)]])
            loft(p, rings, CHROME)
            p.box((min(x - s * 0.20, x - s * 0.01), y - 0.02, 0.355), (max(x - s * 0.20, x - s * 0.01), y + 0.02, 0.415), BLACK, bevel=0.004)
    plate(p, (2.170, 0, 0.318), (0.46, 0.105), 1)
    plate(p, (-2.108, 0, 0.500), (0.46, 0.115), -1, tilt=8)
    p.box((-2.135, -0.10, 0.620), (-2.085, 0.10, 0.642), CHROME, bevel=0.007, segments=3)
    p.box((-2.128, -0.07, 0.6165), (-2.10, 0.07, 0.6205), "vehicle_lamp_head", bevel=0.001)
    p.tube([(-2.055, -0.05, 0.735), (-2.075, -0.05, 0.732), (-2.075, 0.05, 0.732), (-2.055, 0.05, 0.735)], 0.007, CHROME, sides=10)
    taxi_cabin_parts(p, C, B, seam, door_f, door_m, door_r)
    taxi_interior(p, B, C)
    # ---- arches, underbody, exhaust
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = sx * T_AXLE
            pts = arch(cx, 0.369, -14, 194, 28)
            v = [(x, sy * y, z) for x, z in pts for y in (0.44, 0.794)]
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if sy > 0 else (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)]
            raw(p, v, f, BLACK)
            face = [(x, sy * 0.44, z) for x, z in pts]
            raw(p, face, [tuple(range(len(face))) if sy > 0 else tuple(reversed(range(len(face))))], BLACK)
        p.cylinder((sx * T_AXLE, -0.60, T_R), (sx * T_AXLE, 0.60, T_R), 0.032, BLACK, sides=16)
    p.box((-0.80, -0.70, 0.205), (0.80, 0.70, 0.235), BLACK, bevel=0.01)
    p.box((-2.0, -0.44, 0.235), (2.0, 0.44, 0.265), BLACK, bevel=0.01)
    p.lathe([(0, 0.10), (0.06, 0.09), (0.10, 0.05), (0.11, 0), (0.10, -0.05), (0.06, -0.09), (0, -0.10)], BLACK, sides=24, origin=(-T_AXLE, 0, T_R))
    p.tube([(0.7, 0.22, 0.195), (-0.9, 0.24, 0.195), (-1.35, 0.36, 0.215), (-2.12, 0.36, 0.215)], 0.019, "iron_dark", sides=12)
    p.cylinder((-0.2, 0.225, 0.19), (-0.75, 0.235, 0.19), 0.062, "iron_dark", sides=24, bevel=0.012)
    if wheels:
        for sx in (-1, 1):
            for sy in (-1, 1):
                taxi_wheel(p, (sx * T_AXLE, sy * T_TRACK, T_R), sy)


def taxi_cabin_parts(p, C, B, seam, door_f, door_m, door_r):
    """Pillars, door frames, roof, glass, gaskets, drip rail, wipers, mirrors and the roof sign."""
    L, h = C.total / 2, C.h
    at = lambda x, z=0.93: C.inv(x, z, SIDE)[0]
    ua, um, uc = at(door_f), at(door_m), at(door_r)
    hd = h - 0.022
    uw = C.inv(0.640, 0.95, FRONT)[0]
    urw = C.inv(0.52, 0.95, FRONT, -1)[0]
    ws = lambda m: rounded([(-uw + m, 0.092 + m), (uw - m, 0.092 + m), (uw - m, h - 0.036 - m, 0.075), (-uw + m, h - 0.036 - m, 0.075)], 0.055 - m * 0.5, 8)
    rw = lambda m: rounded([(urw + m, 0.135 + m), (2 * L - urw - m, 0.135 + m), (2 * L - urw - m, h - 0.045 - m), (urw + m, h - 0.045 - m)], 0.10 - m * 0.5, 9)
    right = lambda loop, u0: [q for q in loop if q[0] >= u0]
    left = lambda loop, u0: [q for q in loop if q[0] <= u0]
    w, r = ws(0), rw(0)
    # Half frame: up the screen pillar, over the door openings, round the rear quarter; its two ends meet the mirror copy.
    w_half = right(w, 0.0)
    i = max(range(len(w_half)), key=lambda k: w_half[k][1] - w_half[k][0] * 1e-3)
    w_path = sorted(w_half, key=lambda q: math.atan2(q[1] - h / 2, q[0]), reverse=True)
    r_path = sorted(left(r, L), key=lambda q: math.atan2(q[1] - h / 2, q[0] - L) % (2 * math.pi), reverse=False)
    r_path = sorted(left(r, L), key=lambda q: math.atan2(q[1] - h / 2, L - q[0]))
    frame = [(0, 0), (ua, 0), (ua, hd - 0.05), (ua - 0.0, hd), (uc, hd), (uc, 0), (L, 0), (L, 0.135), *r_path, (L, h - 0.045), (L, h + 0.012), (0, h + 0.012), (0, h - 0.036), *w_path, (0, 0.092)]
    frame = [q for k, q in enumerate(frame) if math.dist(q, frame[k - 1]) > 1e-4]
    panel(p, C, dense(frame, 0.02), YELLOW, [], (0.04, 0.03), 0.016, open_edge=lambda u, v: u < 1e-3 or u > L - 1e-3 or v > h + 0.01, mirror=True)
    # Roof skin: a crown chart in the middle and a param strip down to the drip rail.
    K, strip = C.crown(5.0), C.v_at(0.93)
    ring = [C.pos(u, strip) for u in [2 * L * k / 240 for k in range(240)]]
    for s in (0, 1):
        panel(p, C, dense([(s * L, h + 0.012), ((s + 1) * L, h + 0.012), ((s + 1) * L, strip), (s * L, strip)], 0.02), YELLOW, [], (0.036, 0.014), 0.0)
    panel(p, K, [(q.x, q.y) for q in ring], YELLOW, [], 0.045, 0.0)
    rail = [(2 * L * k / 200, h + 0.004) for k in range(200)]
    pts, nn = C.path(rail)
    sweep(p, pts, nn, [(-0.008, -0.003), (0.007, -0.003), (0.008, 0.014), (0.004, 0.017), (0.001, 0.008), (-0.008, 0.006)], YELLOW, closed=True)
    # Door frames with their glass, the front one split by a quarter-light bar.
    for a, b, split in ((ua, um, True), (um, uc, False)):
        fr = 0.034
        hole = rounded([(a + fr + (0.012 if split else 0), 0.115), (b - fr - (0 if split else 0.012), 0.115), (b - fr - (0 if split else 0.030), hd - 0.042, 0.03 if split else 0.10), (a + fr + (0.020 if split else 0), hd - 0.042, 0.075 if split else 0.03)], 0.022, 7)
        panel(p, C, rounded([(a, 0.0, 0), (b, 0.0, 0), (b, hd), (a, hd)], 0.02), YELLOW, [dense(hole, 0.02)], (0.035, 0.03), 0.020, 0.024, gap=seam, mirror=True)
        inner = rounded([(q0 + (0.004 if q0 < (a + b) / 2 else -0.004), q1 + (0.004 if q1 < h / 2 else -0.004)) for q0, q1 in hole], 0)
        panel(p, C, dense(inner, 0.02), GLASS, [], 0.05, lift=-0.016, thick=0.004, mirror=True)
        mirrored(p, ribbon(p, C, dense(hole, 0.02), 0.011, 0.006, BLACK))
        if split:
            mirrored(p, ribbon(p, C, dense([(a + 0.20, 0.118), (a + 0.185, hd - 0.045)], 0.03, False), 0.013, 0.012, CHROME, closed=False, lift=-0.014))
    for loop in (ws, rw):
        panel(p, C, dense(loop(0.004), 0.02), GLASS, [], 0.05, lift=-0.006, thick=0.005)
        ribbon(p, C, dense(loop(0), 0.02), 0.024, 0.009, "rubber")
        ribbon(p, C, dense(loop(-0.002), 0.02), 0.007, 0.0125, CHROME)
    belt, ups, deck = [], [], B.crown(T_RING)
    for k in range(220):
        u, lo, hi = 2 * L * k / 220, 0.0, 0.16
        for _i in range(14):
            v = (lo + hi) / 2
            q = C.pos(u, v)
            lo, hi = (v, hi) if q.z < deck.pos(q.x, q.y).z else (lo, v)
        belt.append(q)
        ups.append((C.normal(u, v) + deck.normal(q.x, q.y)).normalized())
    sweep(p, belt, ups, [(0.010 * math.cos(t), 0.008 * math.sin(t) + 0.001) for t in [2 * math.pi * k / 8 for k in range(8)]], "rubber", closed=True, smooth=60)
    for y in (0.22, -0.34):
        a, b = C.pos(y, 0.085), C.pos(y + 0.17, 0.25)
        wiper(p, a + C.normal(y, 0.085) * 0.004, b, C.normal(y + 0.1, 0.14), CHROME)
    for sy in (-1, 1):
        f = B.crown(T_RING).pos(1.02, 0.655)
        wing_mirror(p, (f.x, sy * f.y, f.z), (f.x - 0.01, sy * 0.715, 1.075), (0.078, 0.058))
    p.tube([(0.86, 0.66, 0.90), (0.62, 0.700, 1.57)], 0.0022, "steel_bare", sides=6)
    # The roof sign: a lit box on two feet with blank faces fore and aft.
    for x in (-0.055, 0.055):
        p.box((-0.10 + x - 0.012, -0.20, 1.540), (-0.10 + x + 0.012, 0.20, 1.560), BLACK, bevel=0.004)
    prof = rounded([(-0.17, 1.557), (-0.03, 1.557), (-0.055, 1.648), (-0.145, 1.648)], 0.012, 4)
    p.extrude([(x, z) for x, z in prof], 0.46, "vehicle_paint_white", plane="xz", at=-0.23, bevel=0.004)
    for s in (-1, 1):
        q = p.box((0, -0.205, -0.034), (0.003, 0.205, 0.034), "sign_face", bevel=0.001)
        place(q, (-0.10 + s * 0.0592, 0, 1.6015), (0, -s * 15.4 if s > 0 else -15.4 + 0, 0) if s > 0 else (0, 15.4, 180))


def taxi_interior(p, B, C):
    """Bench seats, cards, headliner, dash with fare meter, column and pedals: what the glass shows."""
    vinyl, lining = "vehicle_vinyl_tan", "vehicle_lining_cream"
    L, h = C.total / 2, C.h
    ua, uc = C.inv(0.645, 0.93, SIDE)[0], C.inv(-1.03, 0.93, SIDE)[0]
    um = C.inv(-0.225, 0.93, SIDE)[0]
    holes = [rrect(ua + 0.05, um - 0.034, 0.12, h - 0.066, 0.03), rrect(um + 0.034, uc - 0.055, 0.12, h - 0.066, 0.03)]
    uw, ur = C.inv(0.625, 0.95, FRONT)[0], C.inv(0.50, 0.95, FRONT, -1)[0]
    panel(p, C, dense([(uw, 0.0), (ur, 0.0), (ur, h), (uw, h)], 0.03), lining, holes, 0.04, 0.0, lift=-0.026, flip=True, mirror=True)
    ring = [C.pos(u, C.v_at(0.985)) for u in [2 * L * k / 90 for k in range(90)]]
    panel(p, C.crown(5.0), [(q.x, q.y) for q in ring], lining, [], 0.06, 0.0, lift=-0.022, flip=True)
    card = B.draw([(0.64, 0.28), (0.64, 0.90), (-1.05, 0.90), (-1.05, 0.72), (-0.80, 0.55), (-0.72, 0.28)], SIDE, 1, 0.03)
    panel(p, B, card, vinyl, [], 0.05, 0.0, lift=-0.045, flip=True, mirror=True)
    p.box((-1.00, -0.72, 0.245), (0.86, 0.72, 0.275), "vehicle_carpet", bevel=0.004)
    p.box((-0.95, -0.10, 0.27), (0.80, 0.10, 0.36), "vehicle_carpet", bevel=0.03, segments=3)
    p.box((0.84, -0.66, 0.27), (0.865, 0.66, 0.90), BLACK, bevel=0.004)
    for x, w in ((-0.02, 1.24), (-0.86, 0.85)):  # the rear bench sits between the wheel housings
        cushion(p, (0.50, w, 0.15), vinyl, 0.045, 0.022, 9, 0.006, (x, 0, 0.42), (0, -5, 0), dent=0.010, piping="vehicle_lining_cream")
        cushion(p, (0.50, w, 0.13), vinyl, 0.045, 0.018, 9, 0.006, (x - 0.20, 0, 0.55), (0, -101, 0), dent=0.004, piping="vehicle_lining_cream")
        p.box((x - 0.24, 0.02 - w / 2, 0.27), (x + 0.22, w / 2 - 0.02, 0.42), BLACK, bevel=0.01)
    for s in (-1, 1):
        cushion(p, (0.115, 0.185, 0.13), vinyl, 0.035, 0.010, 0, 0, (-1.090, s * 0.527, 0.747), (0, -101, 0), piping="vehicle_lining_cream")
    rim = [C.pos(2 * L * k / 120, 0.055) for k in range(120)]
    p.extrude([(-1.04, 0.66)] + [(q.x + 0.03, q.y * 0.95) for q in rim if q.x < -1.04] + [(-1.04, -0.66)], 0.016, "vehicle_carpet", plane="xy", at=0.905, bevel=0.003)
    front = [(q.x, q.y) for q in (C.pos(C.total * (k / 160 - 0.5), 0.10) for k in range(161)) if q.x > 0.55]
    def reach(y):
        return min(front, key=lambda q: abs(q[1] - y))[0] - 0.035
    for mat, y1, sec in ((YELLOW, 0.630, [(0.56, 0.72), (0.52, 0.80), (0.53, 0.895), (0.57, 0.935), (0.64, 0.950), (9, 0.950), (9, 0.72)]),
                         ("vehicle_vinyl_black", 0.625, [(0.542, 0.925), (0.56, 0.950), (0.60, 0.966), (9, 0.966), (9, 0.938), (0.60, 0.935)])):
        rings = [[(min(x, max(0.66 if x < 9 else 0.70, reach(y))), y, z) for x, z in rounded([q if q[0] < 9 else (9, q[1], 0) for q in sec], 0.02, 4)] for y in [y1 * (k / 14 - 1) for k in range(29)]]
        loft(p, rings, mat, smooth=40)
    for y, r in ((-0.40, 0.052), (-0.27, 0.036), (-0.53, 0.036)):
        obs = [p.lathe([(r * 1.12, -0.01), (r * 1.12, 0.006), (r, 0.009), (r * 0.96, 0.002)], CHROME, sides=36), p.lathe([(0, 0.003), (r * 0.98, 0.003), (r * 0.98, 0)], "vehicle_dial_face", sides=36),
               p.box((-0.0015, -r * 0.1, 0.0035), (0.0015, r * 0.75, 0.005), "vehicle_paint_red", bevel=0)]
        place(obs, (0, 0, 0), (0, -82, 0))
        place(obs, (0.524, y, 0.850))
    p.box((0.515, 0.14, 0.785), (0.535, 0.54, 0.885), "vehicle_vinyl_black", bevel=0.008)
    p.tube([(0.512, 0.29, 0.862), (0.498, 0.30, 0.862), (0.498, 0.38, 0.862), (0.512, 0.39, 0.862)], 0.005, CHROME, sides=8)
    # The fare meter stands on the dash left of the driver.
    p.box((0.56, -0.02, 0.975), (0.68, 0.17, 1.065), "steel_black", bevel=0.010, segments=3)
    p.box((0.5575, 0.00, 0.995), (0.5605, 0.15, 1.045), "vehicle_lamp_sign", bevel=0.001)
    p.lathe([(0, 0.02), (0.018, 0.018), (0.02, 0)], CHROME, sides=20, origin=(0.62, 0.05, 1.065))
    steering_wheel(p, (0.40, -0.36, 0.875), 0.205, 58)
    p.tube([(0.50, -0.36, 0.80), (0.46, -0.24, 0.84), (0.44, -0.16, 0.86)], 0.006, CHROME, sides=8)
    for y in (-0.50, -0.40, -0.27):
        p.box((0.70, y - 0.03, 0.40), (0.715, y + 0.03, 0.47), "rubber", bevel=0.004, rot=(0, -30, 0))
        p.tube([(0.715, y, 0.44), (0.80, y, 0.62)], 0.007, BLACK, sides=8)
    p.tube([(0.70, 0.0, 1.36), (0.62, 0.0, 1.335)], 0.005, CHROME, sides=8)
    p.box((0.600, -0.105, 1.290), (0.618, 0.105, 1.345), CHROME, bevel=0.007, segments=3)
    p.box((0.5975, -0.098, 1.297), (0.6005, 0.098, 1.338), "steel_bare", bevel=0.001)


WHEELS_TAXI = [(118, 70, 31), (118, -70, 31), (-118, 70, 31), (-118, -70, 31)]


@piece("kit.vehicle.taxi_static", replaces="AddTaxi and traffic YellowTaxi", wheels_cm=WHEELS_TAXI)
def _(p):
    taxi(p, True)


@piece("kit.vehicle.taxi_body", replaces="AddTaxi without wheels", wheel="kit.vehicle.wheel_taxi", wheels_cm=WHEELS_TAXI)
def _(p):
    taxi(p, False)


@piece("kit.vehicle.wheel_taxi", pivot="wheel centre, axle along Y, outer face toward +Y; turn 180 about Z for the right side", radius_cm=31, width_cm=16.5)
def _(p):
    taxi_wheel(p)


import kit_vehicle_b  # noqa: E402,F401  the rest of the family registers itself
import kit_vehicle_c  # noqa: E402,F401
import kit_vehicle_d  # noqa: E402,F401
import kit_vehicle_e  # noqa: E402,F401
