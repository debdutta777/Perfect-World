"""The tram car and the delivery van. See kit_vehicle.py for the conventions."""
import math

from mathutils import Vector

from kit_vehicle_lib import (FRONT, SIDE, TOP, Shell, circle, cushion, dense, disc, ease, loft, mirrored, panel, pill, place, raw, ribbon, ring_round,
                             rounded, rrect, spline, sweep, turn, tyre)
from kit_vehicle_fit import BLACK, CHROME, GLASS, plate, round_lamp, steering_wheel, wing_mirror, wiper
from kit_vehicle_b import mudguard, spring
from kit_vehicle_c import CREAM, LINING, RUBBER, STEEL, Coach, grab
from pwkit import piece


# ------------------------------------------------------------ tram: one car of 534 x 240 x 290 on two bogies
TR_R, TR_GAUGE = 0.31, 0.7175


def tram_wheelset(p, x):
    for s in (-1, 1):
        turn(p, [(0, 0.075), (0.050, 0.075), (0.060, 0.060), (0.085, 0.030), (0.13, 0.012), (0.23, 0.012), (0.255, 0.040), (0.270, 0.050), (0.300, 0.052), (TR_R - 0.004, 0.048),
                 (TR_R, 0.030), (TR_R + 0.0, -0.030), (TR_R + 0.0, -0.034), (TR_R - 0.006, -0.055), (0.27, -0.055), (0.24, -0.02), (0.08, -0.03), (0, -0.05)], "steel_bare", (x, s * TR_GAUGE, TR_R), 56, s)
    p.cylinder((x, -0.90, TR_R), (x, 0.90, TR_R), 0.050, BLACK, sides=18)


def tram_bogie(p, cx):
    for dx in (-0.42, 0.42):
        tram_wheelset(p, cx + dx)
        for s in (-1, 1):
            p.box((cx + dx - 0.085, s * 0.905 - 0.055, TR_R - 0.085), (cx + dx + 0.085, s * 0.905 + 0.055, TR_R + 0.085), BLACK, bevel=0.018, segments=3)
            place(p.lathe([(0, 0.022), (0.045, 0.020), (0.055, 0.0)], "iron_dark", sides=24), (cx + dx, s * 0.960, TR_R), (-90 * s, 0, 0))
            spring(p, (cx + dx * 0.55, s * 0.905, 0.42), (cx + dx * 0.55, s * 0.905, 0.60), 0.042, 0.009, 5, "iron_dark")
    for s in (-1, 1):
        beam = rounded([(cx - 0.58, 0.360), (cx - 0.33, 0.360), (cx - 0.25, 0.220), (cx + 0.25, 0.220), (cx + 0.33, 0.360), (cx + 0.58, 0.360), (cx + 0.58, 0.430), (cx - 0.58, 0.430)], 0.03, 4)
        p.extrude(beam, 0.050, BLACK, plane="xz", at=s * 0.905 - 0.025, bevel=0.006)
        p.box((cx - 0.23, s * TR_GAUGE - 0.03, 0.075), (cx + 0.23, s * TR_GAUGE + 0.03, 0.130), "iron_dark", bevel=0.012)
        for dx in (-0.14, 0.14):
            p.cylinder((cx + dx, s * TR_GAUGE, 0.12), (cx + dx, s * TR_GAUGE, 0.30), 0.012, STEEL, sides=10)
    p.box((cx - 0.14, -0.88, 0.40), (cx + 0.14, 0.88, 0.56), BLACK, bevel=0.02)
    p.box((cx + 0.17, -0.40, 0.17), (cx + 0.36, 0.40, 0.42), "iron_dark", bevel=0.05, segments=3)


def tram(p, stowed):
    green, waist = "vehicle_paint_green", "vehicle_paint_yellow"
    z0, belt, sill, head, z1 = 0.60, 1.36, 1.42, 2.10, 2.40
    S = Shell(ring_round(2.55, 1.19, 0.42, 0.42, 9, 9), z0, z1, lambda z: (2.55 - 0.05 * ease(1.4, 2.4, z), -2.55 + 0.05 * ease(1.4, 2.4, z), 1.19 - 0.02 * ease(1.4, 2.4, z)),
              lambda x, y: 2.655 - 0.03 * (x / 2.5) ** 4, lambda x, y: (4.5, 2.2), None, ref=(4.5, 2.2), half=1.15, rise=0.25, grid=(240, 40))
    c = Coach(p, S, green, CREAM)
    u, L = c.u, c.L
    doors = [(2.02, 1.32), (-1.32, -2.02)]
    bays = {1: [(1.30, 0.433), (0.433, -0.433), (-0.433, -1.30)], -1: [(2.02, 1.212), (1.212, 0.404), (0.404, -0.404), (-0.404, -1.212), (-1.212, -2.02)]}
    cuts = {1: [], -1: []}
    rv, rf = [], []
    for s in (1, -1):
        for i, (a, b) in enumerate(bays[s]):
            lo, hi = sorted((u(a, s), u(b, s)))
            c.skin(lo, hi, z0 + 0.004, belt, green)
            hole = rrect(lo + 0.055, hi - 0.055, sill - z0 + 0.01, head - z0, 0.05, 6)
            c.skin(lo, hi, belt, z1, CREAM, [dense(hole, 0.05)], fold=0.012)
            cuts[s].append(rrect(lo + 0.065, hi - 0.065, sill - z0 + 0.02, head - z0 - 0.01, 0.05, 6))
            c.window(lo + 0.055, hi - 0.055, sill + 0.01, head, open_=[0.0, 0.7, 0.35, 0.0, 0.8][(i + (s > 0)) % 5], bars=2, frame="teak")
            for zz in (0.64, belt - 0.03):
                v, f = c.rivets(((lo + 0.03, zz - z0), (hi - 0.03, zz - z0)), 11)
                rf += [tuple(k + len(rv) for k in q) for q in f]
                rv += v
            for a1, b1 in ((lo + 0.10, hi - 0.10),):  # a pressed panel moulding under each window
                ribbon(p, S, dense(rrect(a1, b1, 0.12, belt - z0 - 0.12, 0.05, 5), 0.05), 0.016, 0.005, green)
        if s > 0:
            for a, b in doors:
                lo, hi = sorted((u(a, 1), u(b, 1)))
                c.skin(lo, hi, 2.18, z1, CREAM, fold=0.05, step=(0.08, 0.08))
                for e in (lo, hi):
                    ribbon(p, S, dense([(e, 0.0), (e, 2.18 - z0)], 0.1, False), 0.050, 0.018, "teak", closed=False, lift=-0.006)
                x0, x1 = min(a, b) + 0.03, max(a, b) - 0.03
                p.box((x0, 1.02, 0.355), (x1, 1.225, 0.390), "teak", bevel=0.006)
                p.box((x0, 0.985, 0.36), (x1, 1.02, 0.78), "steel_green", bevel=0.004)
                p.box((x0, 1.205, 0.352), (x1, 1.232, 0.394), waist, bevel=0.004)
                for x in (x0 + 0.04, x1 - 0.04):
                    p.box((x - 0.012, 1.05, 0.39), (x + 0.012, 1.075, 0.60), BLACK, bevel=0.003)
                    p.tube([(x, 1.150, 0.98), (x, 1.205, 1.02), (x, 1.205, 1.86), (x, 1.150, 1.90)], 0.0135, "brass", sides=12)
        ends = [(2.02, 1), (-2.02, -1)]
    raw(p, rv, rf, green, smooth=60)
    # ---- both ends: dash, three-light screen, lamp, route box, fender, coupling
    for e in (1, -1):
        off = 0.0 if e > 0 else L
        ue = u(2.02 * e, 1) if e > 0 else L - u(-2.02, 1)
        P = lambda k, z: (off + k, z - z0)
        panes = [dense(rrect(off - 0.40, off + 0.40, 1.46 - z0, 2.08 - z0, 0.05, 6), 0.05)] + [dense(rrect(*sorted((off + s * 0.46, off + s * (ue - 0.09))), 1.46 - z0, 2.08 - z0, 0.05, 6), 0.05) for s in (-1, 1)]
        route = dense(rrect(off - 0.44, off + 0.44, 2.165 - z0, 2.345 - z0, 0.02, 3), 0.05)
        c.skin(off - ue, off + ue, belt, z1, CREAM, [*panes, route], step=(0.05, 0.08), hole_fold=0.028)
        lamp = S.draw(circle(0, 1.02, 0.128, n=36), FRONT, e, 0.02)
        if e < 0:
            lamp = [(a % S.total, b) for a, b in lamp]
        c.skin(off - ue, off + ue, z0 + 0.004, belt, green, [lamp], step=(0.05, 0.08))
        for q in panes:
            panel(p, S, q, GLASS, [], 0.12, lift=-0.012, thick=0.005)
            ribbon(p, S, q, 0.026, 0.009, "teak")
            cuts.setdefault(0, []).append(q)
        panel(p, S, route, "sign_face", [], 0.10, 0.003, lift=-0.018)
        ribbon(p, S, route, 0.020, 0.008, "teak")
        q, n = S.both(off, 1.02 - z0)
        round_lamp(p, q + n * 0.012, 0.120, depth=0.09, yaw=0 if e > 0 else 180, sides=56)
        for s in (-1, 1):
            q, n = S.both(off + s * 0.62, 0.80 - z0)
            round_lamp(p, q + n * 0.004, 0.045, "vehicle_lamp_tail" if e < 0 else "vehicle_lamp_amber", 0.03, bulb=False, sides=28, yaw=math.degrees(math.atan2(n.y, n.x)))
        ribbon(p, S, dense([(off - ue, belt - z0 + 0.022), (off + ue, belt - z0 + 0.022)], 0.06, False), 0.050, 0.014, waist, closed=False)
        pts, nn = S.path(dense([(off - ue + 0.05, 0.66 - z0), (off + ue - 0.05, 0.66 - z0)], 0.05, False), 0.01)
        sweep(p, pts, nn, [(-0.055, -0.01), (0.055, -0.01), (0.055, 0.028), (0.030, 0.036), (-0.030, 0.036), (-0.055, 0.028)], BLACK)
        p.cylinder((e * 2.30, 0, 0.50), (e * 2.60, 0, 0.50), 0.045, BLACK, sides=20)
        p.cylinder((e * 2.60, 0, 0.50), (e * 2.665, 0, 0.50), 0.085, "iron_dark", sides=28, bevel=0.012)
        p.tube([(e * 2.63, 0.05, 0.47), (e * 2.60, 0.12, 0.38), (e * 2.50, 0.14, 0.42)], 0.012, STEEL, sides=8)
        for k in range(9):  # the lifeguard: a slatted tray ahead of the wheels
            y = -0.80 + k * 0.20
            p.box((min(e * 2.36, e * 2.48), y - 0.035, 0.13), (max(e * 2.36, e * 2.48), y + 0.035, 0.155), "teak", bevel=0.004)
        for zz, xx in ((0.17, 2.38), (0.34, 2.44)):
            p.tube([(e * xx, -0.86, zz), (e * xx, 0.86, zz)], 0.014, BLACK, sides=10)
        for y in (-0.84, 0.84):
            p.tube([(e * 2.38, y, 0.15), (e * 2.44, y, 0.34), (e * 2.40, y, 0.62)], 0.014, BLACK, sides=10)
        a, b = S.both(off + 0.05, 1.42 - z0), S.both(off + 0.26, 1.86 - z0)
        wiper(p, a[0], b[0] + b[1] * 0.002, a[1])
        # controller stand with a brass handle, seen through the screen
        p.cylinder((e * 2.16, -0.32, 0.84), (e * 2.16, -0.32, 1.52), 0.13, "steel_black", sides=32, bevel=0.012)
        p.lathe([(0, 0.05), (0.03, 0.045), (0.12, 0.02), (0.135, 0.0)], "brass", sides=32, origin=(e * 2.16, -0.32, 1.52))
        p.tube([(e * 2.16, -0.32, 1.585), (e * 2.05, -0.38, 1.590), (e * 2.05, -0.38, 1.665)], 0.011, "brass", sides=10)
        p.tube([(e * 2.12, 0.22, 0.84), (e * 2.12, 0.22, 1.42)], 0.020, BLACK, sides=12)
        place(p.tube([(0.17 * math.cos(k * math.pi / 14), 0.17 * math.sin(k * math.pi / 14), 0) for k in range(28)], 0.011, "brass", sides=10, closed=True), (e * 2.12, 0.22, 1.43))
    for s in (1, -1):
        spans = [(2.02, -2.02)] if s < 0 else [(1.30, -1.30)]
        for a, b in spans:
            ribbon(p, S, dense([(u(a, s), belt - z0 + 0.022), (u(b, s), belt - z0 + 0.022)], 0.1, False), 0.050, 0.014, waist, closed=False)
    # ---- roof with a clerestory, gutter, trolley base and pole
    c.roof(CREAM, 0.80, (0.12, 0.05))
    pts, nn = S.path([(2 * L * k / 200, S.h - 0.004) for k in range(200)])
    sweep(p, pts, nn, [(-0.016, -0.003), (0.016, -0.003), (0.018, 0.018), (0.011, 0.020), (0.006, 0.008), (-0.016, 0.006)], CREAM, closed=True)
    sec = rounded([(-0.46, 2.58), (0.46, 2.58), (0.44, 2.735, 0.03), (0.0, 2.775, 0.5), (-0.44, 2.735, 0.03)], 0.02, 6)
    rings = []
    for x, k in ((-1.95, 0.80), (-1.90, 0.94), (-1.80, 1.0), (1.80, 1.0), (1.90, 0.94), (1.95, 0.80)):
        rings.append([(x, y * (0.6 + 0.4 * k), 2.58 + (z - 2.58) * k) for y, z in sec])
    loft(p, rings, CREAM, smooth=35)
    for s in (-1, 1):
        for k in range(6):
            x = -1.45 + k * 0.58
            p.box((x - 0.22, s * 0.449 - 0.012, 2.632), (x + 0.22, s * 0.449 + 0.012, 2.712), "teak", bevel=0.004)
            p.box((x - 0.195, s * 0.4605 - 0.003, 2.650), (x + 0.195, s * 0.4605 + 0.003, 2.695), "vehicle_glass_dark_edge", bevel=0.001)
        p.box((-1.62, s * 0.62 - 0.05, 2.632), (1.62, s * 0.62 + 0.05, 2.652), "teak", bevel=0.005)
    trolley_base(p)
    if stowed:
        trolley_pole(p, Vector((-0.10, 0, 2.858)), 2.0, 2.05, 0.0)
        p.tube([(-2.02, -0.05, 2.62), (-2.02, -0.05, 2.875), (-2.02, 0.05, 2.875), (-2.02, 0.05, 2.62)], 0.009, BLACK, sides=8)
    # ---- inside
    for s in (1, -1):
        t = 2.18 - z0
        fl = 0.80 - z0
        ufe, ure = u(2.02, s), u(-2.02, s)
        if s > 0:
            d = [u(x, 1) for x in (1.30, -1.30)]
            outer = [(d[0], fl), (d[1], fl), (d[1], t), (ure, t), (ure, z1 - z0), (ufe, z1 - z0), (ufe, t), (d[0], t)]
        else:
            outer = [(ufe, fl), (ure, fl), (ure, z1 - z0), (ufe, z1 - z0)]
        panel(p, S, dense(outer, 0.08), "teak", [dense(q, 0.08) for q in cuts[s]], (0.2, 0.14), 0.0, lift=-0.045, flip=True)
    for i, e in enumerate((1, -1)):
        off, ue = (0.0, u(2.02, 1)) if e > 0 else (L, L - u(-2.02, 1))
        panel(p, S, dense([(off - ue, 0.2), (off + ue, 0.2), (off + ue, z1 - z0), (off - ue, z1 - z0)], 0.08), "teak", cuts[0][3 * i:3 * i + 3], (0.1, 0.12), 0.0, lift=-0.045, flip=True)
    p.extrude([(0.955 * q.x, 0.955 * q.y) for q in (S.pos(2 * L * k / 60, z1 - z0) for k in range(60))], 0.02, LINING, plane="xy", at=2.380, bevel=0.003)
    plan = [(2.44, 0.55), (2.10, 1.00), (-2.10, 1.00), (-2.44, 0.55), (-2.44, -0.55), (-2.10, -1.10), (2.10, -1.10), (2.44, -0.55)]
    p.extrude(rounded(plan, 0.05), 0.05, "teak", plane="xy", at=0.755, bevel=0.006)
    p.box((-1.28, 0.95, 0.755), (1.28, 1.14, 0.805), "teak", bevel=0.006)
    for s, xa, xb in ((1, -1.22, 1.22), (-1, -1.90, 1.90)):
        for k in range(7):  # slatted benches along the sides
            p.box((xa, s * (0.70 + 0.054 * k) - 0.022, 1.215), (xb, s * (0.70 + 0.054 * k) + 0.022, 1.238), "wood_pale", bevel=0.005, grain="x")
        for k in range(4):
            p.box((xa, s * (1.085 + 0.008 * k) - 0.011, 1.290 + 0.026 * k * 3 - 0.02 * k), (xb, s * (1.085 + 0.008 * k) + 0.011, 1.335 + 0.026 * k * 3 - 0.02 * k), "wood_pale", bevel=0.005, grain="x")
        n = 5 if s < 0 else 4
        for k in range(n):
            x = xa + 0.06 + (xb - xa - 0.12) * k / (n - 1)
            p.box((x - 0.02, s * 0.88 - 0.19, 0.80), (x + 0.02, s * 0.88 + 0.19, 1.215), "iron_dark", bevel=0.006)
        for x in (xa, 0.0, xb):
            p.tube([(x, s * 0.62, 0.80), (x, s * 0.62, 2.40)], 0.0155, "brass", sides=12)
        p.tube([(xa, s * 0.62, 2.12), (xb, s * 0.62, 2.12)], 0.0155, "brass", sides=12)
        for k in range(6):
            grab(p, xa + 0.25 + (xb - xa - 0.5) * k / 5, s * 0.62, 2.105)
    for x in (-1.1, 0.0, 1.1):
        p.lathe([(0, 0.0), (0.05, -0.002), (0.085, -0.018), (0.095, -0.036), (0.05, -0.058), (0, -0.064)], "vehicle_lamp_sign", sides=28, origin=(x, 0, 2.381))
        p.lathe([(0.075, 0.004), (0.11, 0.0), (0.108, -0.014), (0.090, -0.020)], "brass", sides=28, origin=(x, 0, 2.381))
    # ---- underframe
    p.box((-2.35, -0.98, 0.56), (2.35, 0.98, 0.755), BLACK, bevel=0.012)
    p.box((-0.62, 0.45, 0.26), (0.62, 0.95, 0.56), "steel_black", bevel=0.02)
    p.box((-0.50, -0.95, 0.30), (0.40, -0.50, 0.56), "steel_grey", bevel=0.02)
    p.cylinder((-0.55, 0.05, 0.42), (0.55, 0.05, 0.42), 0.12, BLACK, sides=28, bevel=0.03)
    for cx in (-1.62, 1.62):
        tram_bogie(p, cx)


def trolley_base(p):
    p.lathe([(0, 0.0), (0.20, 0.0), (0.20, 0.022), (0.09, 0.030), (0.07, 0.055), (0, 0.055)], BLACK, sides=36, origin=(-0.10, 0, 2.765))
    for s in (-1, 1):
        p.box((-0.18, s * 0.055 - 0.008, 2.81), (-0.02, s * 0.055 + 0.008, 2.875), BLACK, bevel=0.006)
        spring(p, (-0.02, s * 0.085, 2.840), (0.30, s * 0.085, 2.822), 0.020, 0.0042, 14, STEEL)
    p.cylinder((-0.10, -0.075, 2.858), (-0.10, 0.075, 2.858), 0.014, STEEL, sides=16)
    p.box((0.28, -0.11, 2.785), (0.31, 0.11, 2.850), BLACK, bevel=0.006)


def trolley_pole(p, at, reach, length, angle):
    """A tapering steel pole trailing backward (-X) and rising by angle, with a grooved wheel in a fork at its tip."""
    a = math.radians(angle)
    d = Vector((-math.cos(a), 0, math.sin(a)))
    up = Vector((math.sin(a), 0, math.cos(a)))
    tip = at + d * length
    p.cylinder(at - d * 0.10, at + d * length * 0.5, 0.021, "steel_black", radius_top=0.017, sides=16)
    p.cylinder(at + d * length * 0.5, tip, 0.017, "steel_black", radius_top=0.012, sides=16)
    for s in (-1, 1):
        sweep(p, [tip - d * 0.03 + Vector((0, s * 0.010, 0)), tip + d * 0.03 + Vector((0, s * 0.022, 0)), tip + d * 0.09 + Vector((0, s * 0.022, 0))], up, [(-0.003, -0.012), (0.003, -0.012), (0.003, 0.012), (-0.003, 0.012)], "steel_bare")
    wheel = turn(p, [(0, 0.016), (0.030, 0.016), (0.032, 0.010), (0.022, 0.0), (0.032, -0.010), (0.030, -0.016), (0, -0.016)], "brass", (0, 0, 0), 28)
    place(wheel, tip + d * 0.075 + up * 0.004)
    return tip


@piece("kit.vehicle.tram_car", replaces="one car of the traffic FictionalTram, LengthCm 1100 = two cars and a 32 gap", trolley_pivot_cm=(-10, 0, 285.8))
def _(p):
    tram(p, True)


@piece("kit.vehicle.tram_car_nopole", replaces="the same car with a bare trolley base; add kit.vehicle.tram_pole at trolley_pivot_cm", trolley_pivot_cm=(-10, 0, 285.8))
def _(p):
    tram(p, False)


@piece("kit.vehicle.tram_pole", pivot="pole hinge; raised to touch the contact wire 600 above the road when placed on tram_car_nopole")
def _(p):
    trolley_pole(p, Vector((0, 0, 0)), 0, 4.02, 50.0)
    tip = Vector((-math.cos(math.radians(50)) * 4.02, 0, math.sin(math.radians(50)) * 4.02))
    pts = []
    for i in range(15):
        t = i / 14
        a, b = tip + Vector((0.05, 0, -0.06)), Vector((-2.30, 0.10, -0.42))
        q = a.lerp(b, t)
        pts.append(q + Vector((0.10 * math.sin(math.pi * t), 0, 0)))
    p.tube(pts, 0.005, "wood_pale", sides=8)


# ------------------------------------------------------------ delivery van
V_R, V_FRONT, V_REAR, V_TRACK = 0.285, 1.20, -1.10, 0.685


def van_wheel(p, at, side):
    tyre(p, V_R, 0.172, 0.165, at=at, side=side, lugs=36, groove=0.005, ribs=3)
    turn(p, [(0.152, 0.040), (0.162, 0.056), (0.170, 0.068), (0.180, 0.071), (0.182, 0.064), (0.172, 0.055), (0.170, 0.02), (0.170, -0.05), (0.182, -0.068), (0.17, -0.07), (0.15, -0.05)], "vehicle_rim_silver", at, 64, side)
    y = spline([(0.04, 0.052), (0.070, 0.056), (0.100, 0.046), (0.125, 0.026), (0.155, 0.034)])
    disc(p, y, 0.040, 0.156, 8, lambda a: [(a + q[0] / 0.128, 0.126 + q[1]) for q in rrect(-0.017, 0.017, -0.010, 0.010, 0.008, 4)], "vehicle_rim_silver", at, side, 0.011)
    turn(p, [(0, 0.070), (0.030, 0.068), (0.042, 0.060), (0.045, 0.050)], BLACK, at, 36, side)
    turn(p, [(0.155, -0.03), (0.13, -0.045), (0, -0.045)], BLACK, at, 32, side)
    for k in range(5):
        a = 2 * math.pi * k / 5
        nut = place(p.cylinder((0, 0.05, 0), (0, 0.066, 0), 0.0085, STEEL, sides=6, bevel=0.0015), (0.062 * math.cos(a), 0, 0.062 * math.sin(a)))
        place(nut, at, (0, 0, 0 if side > 0 else 180))


def van(p):
    paint, dark = "vehicle_paint_white", "plastic_black"

    def prof(z):
        k = max(0.0, (z - 0.78) / 0.84)
        d = max(0.0, (0.50 - z) / 0.26) ** 2
        return 1.855 - 0.045 * d - 0.62 * k ** 1.25, -1.865 + 0.03 * ease(1.0, 1.7, z), 0.790 - 0.025 * d - 0.065 * ease(0.90, 1.70, z)

    def flare(q):
        if abs(q.y) < 0.6:
            return Vector()
        o = sum(0.010 * math.exp(-((math.hypot(q.x - cx, q.z - V_R) - 0.350) / 0.030) ** 2) for cx in (V_FRONT, V_REAR))
        return Vector((0, math.copysign(o, q.y), 0))
    S = Shell(ring_round(1.86, 0.79, 0.26, 0.09, 7, 1), 0.24, 1.62, prof, lambda x, y: 1.888 - 0.05 * max(0, (x - 0.2) / 1.0) ** 2 - 0.012 * (y / 0.7) ** 2, lambda x, y: (6.5, 2.3), flare,
              ref=(6.5, 2.3), half=0.72, rise=0.26, xm=0.0, grid=(240, 70))
    L, z0, h, seam = S.total / 2, S.z0, S.h, 0.002
    v1 = S.v_at(0.88)
    side = lambda x, z: S.inv(x, z, SIDE)
    arch = lambda cx, a0, a1: [(cx + 0.335 * math.cos(math.radians(a0 + (a1 - a0) * i / 30)), V_R + 0.335 * math.sin(math.radians(a0 + (a1 - a0) * i / 30))) for i in range(31)]
    df, dm, dr = 0.83, 0.05, -0.92
    uc = 0.52  # where the nose panel meets the corner panel
    ws_z = (1.00, 1.60)
    # Side: corner panel over the wheel, cab door, sliding door, load panel.
    corner = S.mix(("side", [(df, 0.25), (df, 0.985)]), ("uv", [side(df, 0.985), (uc, 0.985 - z0), (uc, 0.012)]), ("uv", [(uc, 0.012), (side(1.52, 0.26)[0], 0.012)]), ("side", arch(V_FRONT, -4, 184)))
    lamp = rounded([(uc + 0.035, 0.705 - z0), (uc + 0.26, 0.735 - z0), (uc + 0.24, 0.845 - z0), (uc + 0.035, 0.835 - z0)], 0.03, 6)
    panel(p, S, corner, paint, [dense(lamp, 0.02)], (0.04, 0.03), 0.018, 0.05, gap=seam, mirror=True)
    door = S.draw(rounded([(df, 0.300), (df, 0.985), (dm, 0.985), (dm, 0.300)], 0.03), SIDE)
    panel(p, S, door, paint, [], (0.07, 0.03), 0.022, gap=seam, mirror=True)
    step_ = [(dr, 0.655), (-0.80, 0.560), (-0.725, 0.440), (-0.720, 0.302)]
    slide = S.mix(("side", [(dr, 1.58), *step_, *rounded([(-0.720, 0.302, 0), (dm, 0.302), (dm, 1.58, 0)], 0.03)[1:-1], (dm, 1.58)]), ("uv", [(side(dm, 1.58)[0], h - 0.001), (side(dr, 1.58)[0], h - 0.001)]))
    panel(p, S, slide, paint, [], (0.08, 0.04), 0.022, gap=seam, mirror=True)
    load = S.mix(("side", arch(V_REAR, 184, 3)), ("side", step_[::-1] + [(dr, 1.58)]), ("uv", [(side(dr, 1.58)[0], h - 0.001), (L - 0.74, h - 0.001), (L - 0.74, 0.012)]), ("uv", [(L - 0.74, 0.012), (side(-1.42, 0.27)[0], 0.012)]))
    panel(p, S, load, paint, [], (0.06, 0.04), 0.018, gap=seam, mirror=True)
    panel(p, S, S.draw([(0.84, 0.25), (0.84, 0.297), (-0.72, 0.297), (-0.755, 0.25)], SIDE), dark, [], 0.05, 0.02, mirror=True)
    # Cab upper: windscreen and door glass in one frame, then roof.
    ua, um = side(0.90, 1.02)[0], side(dm, 1.02)[0]
    uw = 0.66
    screen = dense(rounded([(-uw, ws_z[0] - z0), (uw, ws_z[0] - z0), (uw - 0.015, ws_z[1] - z0), (-uw + 0.015, ws_z[1] - z0)], 0.07, 7), 0.02)
    w_side = [q for q in screen if q[0] >= 0]
    top = max(q[1] for q in w_side)
    w_path = sorted(w_side, key=lambda q: math.atan2(q[1] - (ws_z[0] + ws_z[1]) / 2 + z0, q[0]), reverse=True)
    frame = [(0, 0.985 - z0), (um, 0.985 - z0), (um, h + 0.01), (0, h + 0.01), (0, top), *w_path, (0, ws_z[0] - z0)]
    frame = [q for k, q in enumerate(frame) if math.dist(q, frame[k - 1]) > 1e-4]
    glass = dense(rounded([(ua - 0.005, 1.040 - z0), (um - 0.045, 1.040 - z0), (um - 0.045, 1.560 - z0), (ua + 0.030, 1.560 - z0, 0.09)], 0.045, 7), 0.02)
    quarter = dense(rounded([(ua - 0.46, 1.050 - z0), (ua - 0.075, 1.050 - z0), (ua - 0.050, 1.500 - z0, 0.05), (ua - 0.115, 1.500 - z0, 0.05)], 0.045, 7), 0.02)
    panel(p, S, quarter, GLASS, [], 0.07, lift=-0.012, thick=0.004, mirror=True)
    mirrored(p, ribbon(p, S, quarter, 0.018, 0.007, RUBBER))
    panel(p, S, dense(frame, 0.02), paint, [glass, quarter], (0.045, 0.035), 0.016, 0.022, gap=0.0, open_edge=lambda u, v: u < 1e-3 or v > h, mirror=True)
    panel(p, S, glass, GLASS, [], 0.07, lift=-0.012, thick=0.004, mirror=True)
    mirrored(p, ribbon(p, S, glass, 0.018, 0.007, RUBBER))
    mirrored(p, ribbon(p, S, dense([(ua + 0.17, 1.045 - z0), (ua + 0.19, 1.555 - z0)], 0.03, False), 0.016, 0.010, BLACK, closed=False, lift=-0.008))
    mirrored(p, ribbon(p, S, dense(rounded([(ua - 0.045, 0.985 - z0, 0), (ua + 0.012, 1.605 - z0, 0.07), (um - 0.004, 1.605 - z0, 0.01), (um - 0.004, 0.985 - z0, 0)], 0.02), 0.03, False), 0.005, 0.0012, BLACK, closed=False, lift=0.0))
    panel(p, S, screen, GLASS, [], 0.07, lift=-0.008, thick=0.005)
    ribbon(p, S, screen, 0.026, 0.008, RUBBER)
    for y in (-0.42, 0.12):
        a, b = S.both(y, 0.965 - z0), S.both(y + 0.27, 1.22 - z0)
        wiper(p, a[0] + a[1] * 0.004, b[0], b[1])
    # Nose, bumper mouldings, tail doors.
    slots = [rrect(-0.30, 0.30, 0.52 - z0 + k * 0.034, 0.538 - z0 + k * 0.034, 0.007, 3) for k in range(4)]
    panel(p, S, dense([(-uc, 0.012), (uc, 0.012), (uc, 0.985 - z0), (-uc, 0.985 - z0)], 0.02), paint, slots, (0.04, 0.03), 0.018, 0.02, gap=seam)
    p.box((1.76, -0.36, 0.48), (1.78, 0.36, 0.70), BLACK, bevel=0.004)
    ribbon(p, S, dense([(-uc + 0.03, 0.905 - z0), (uc - 0.03, 0.905 - z0)], 0.03, False), 0.006, 0.0015, BLACK, closed=False)
    panel(p, S, dense([(L - 0.74, 0.40 - z0), (L + 0.74, 0.40 - z0), (L + 0.74, 0.012), (L - 0.74, 0.012)], 0.02), paint, [], (0.05, 0.04), 0.018, gap=seam)
    for s in (-1, 1):
        lo, hi = sorted((L + s * 0.0015, L + s * 0.70))
        win = dense(rrect(lo + 0.10, hi - 0.10, 1.05 - z0, 1.45 - z0, 0.05, 6), 0.03)
        panel(p, S, dense(rounded([(lo, 0.40 - z0), (hi, 0.40 - z0), (hi, h - 0.001), (lo, h - 0.001)], 0.012), 0.03), paint, [win], (0.06, 0.04), 0.022, 0.02, gap=seam)
        panel(p, S, win, GLASS, [], 0.10, lift=-0.010, thick=0.004)
        ribbon(p, S, win, 0.022, 0.007, RUBBER)
        ribbon(p, S, dense(rrect(lo + 0.09, hi - 0.09, 0.55 - z0, 0.86 - z0, 0.03, 5), 0.03), 0.014, 0.004, paint)
        a, b = sorted((L + s * 0.706, L + s * 0.785))
        for z, slot in ((0.60, "vehicle_reflector"), (0.70, "vehicle_lamp_amber"), (0.80, "vehicle_lamp_tail"), (0.90, "vehicle_lamp_tail")):
            panel(p, S, dense(rrect(a, b, z - z0, z - z0 + 0.094, 0.010, 3), 0.015), slot, [], 0.02, 0.016, lift=0.012)
        for z in (0.62, 1.30):
            q = S.pos(L + s * 0.705, z - z0)
            p.cylinder(q + Vector((-0.004, 0, -0.035)), q + Vector((-0.004, 0, 0.035)), 0.0085, paint, sides=14)
        panel(p, S, dense([(L + s * 0.70, 0.40 - z0), (L + s * 0.74, 0.40 - z0), (L + s * 0.74, h), (L + s * 0.70, h)], 0.03), paint, [], (0.02, 0.04), 0.0)
    q = S.pos(L + 0.06, 0.93 - z0)
    p.box((q.x - 0.022, 0.035, 0.90), (q.x + 0.004, 0.155, 0.935), BLACK, bevel=0.006)
    plate(p, (-1.872, 0, 0.485), (0.44, 0.115), -1)
    for a, b, z, th in ((-0.98, 0.98, 0.385, 0.075), (L - 0.92, L + 0.92, 0.355, 0.060)):
        pts, nn = S.path(dense([(a, z - z0), (b, z - z0)], 0.03, False), 0.004)
        sweep(p, pts, nn, [(-th, -0.012), (th, -0.012), (th, 0.018), (th * 0.7, 0.036), (-th * 0.7, 0.036), (-th, 0.018)], dark, smooth=50, taper=lambda t: 0.35 + 0.65 * min(1.0, 14 * t, 14 * (1 - t)))
    plate(p, (1.893, 0, 0.335), (0.44, 0.10), 1)
    # Lamps: a flush pod with a round reflector, amber corner.
    bowl = dense(rounded([(q[0], q[1]) for q in lamp], 0), 0.02)
    for s in (-1, 1):
        lens = [(s * a, b) for a, b in bowl]
        panel(p, S, lens, "vehicle_reflector", [], 0.04, 0.0, lift=-0.045)
        panel(p, S, lens, GLASS, [], 0.05, lift=0.001, thick=0.004)
        ribbon(p, S, lens, 0.010, 0.004, BLACK)
        q, n = S.both(s * (uc + 0.10), 0.775 - z0)
        round_lamp(p, q - n * 0.022 + Vector((0.004, 0, 0)), 0.046, depth=0.03, sides=36, yaw=math.degrees(math.atan2(n.y, n.x)) * 0.5)
        panel(p, S, dense(rrect(*sorted((s * (uc + 0.185), s * (uc + 0.235))), 0.752 - z0, 0.822 - z0, 0.012, 4), 0.015), "vehicle_lamp_amber", [], 0.02, 0.006, lift=-0.018)
    # Trim: rub strips, handles, slide rail, blank livery panels, mirrors, roof.
    for a, b in ((df - 0.01, dm + 0.01), (dm - 0.01, dr + 0.01), (dr - 0.01, -1.72)):
        mirrored(p, ribbon(p, S, [side(a + (b - a) * k / 24, 0.700) for k in range(25)], 0.034, 0.010, dark, closed=False))
    rail = [side(dr - 0.02 - (1.72 + dr - 0.02) * k / 20, 1.02) for k in range(21)]
    mirrored(p, ribbon(p, S, rail, 0.022, 0.006, BLACK, closed=False))
    for x, z in ((dm + 0.11, 0.905), (dm - 0.11, 0.905)):
        y = S.pos(*side(x, z)).y
        obs = [p.box((x - 0.075, y - 0.004, z - 0.022), (x + 0.075, y + 0.006, z + 0.022), dark, bevel=0.006), p.tube([(x - 0.055, y + 0.004, z), (x - 0.05, y + 0.024, z), (x + 0.05, y + 0.024, z), (x + 0.055, y + 0.004, z)], 0.0075, dark, sides=10)]
        mirrored(p, obs)
    sign = S.draw(rrect(-0.84, -0.04, 1.10, 1.48, 0.03, 4), SIDE, 1, 0.03)
    panel(p, S, sign, "sign_face", [], 0.10, 0.0, lift=0.0016, mirror=True)
    for s in (-1, 1):
        q = S.pos(*side(0.86, 1.02))
        p.tube([(0.845, s * (q.y - 0.01), 1.03), (0.89, s * 0.775, 1.05), (0.89, s * 0.785, 1.10)], 0.010, dark, sides=10)
        p.box((0.865, s * 0.772 - 0.045, 1.07), (0.915, s * 0.772 + 0.045, 1.25), dark, bevel=0.018, segments=3)
        p.box((0.8625, s * 0.772 - 0.037, 1.08), (0.8655, s * 0.772 + 0.037, 1.24), CHROME, bevel=0.001)
    Coach(p, S, paint, paint).roof(paint, 0.88, (0.08, 0.03))
    for x in [-1.22 + 0.29 * k for k in range(7)]:
        zc = lambda y: S.z1 + (S.top(x, y) - S.z1) * (1 - abs(y / 0.725) ** 6.5) ** (1 / 2.3)
        sweep(p, [(x, 0.56 * (i / 10 - 1), zc(0.56 * (i / 10 - 1))) for i in range(21)], Vector((0, 0, 1)), pill(0.05, 0.006, 3, -0.004), paint)
    van_inside(p, S, [glass, quarter], screen, h, z0, L, um)
    gutter = [(um + (2 * L - 2 * um) * k / 120, h) for k in range(121)]
    ribbon(p, S, gutter, 0.020, 0.007, paint, closed=False)
    for cx in (V_FRONT, V_REAR):
        for s in (-1, 1):
            a = arch(cx, -14, 194)
            raw(p, [(x, s * y, z + 0.004) for x, z in a for y in (0.44, 0.782)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if s > 0 else (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(a) - 1)], BLACK)
            raw(p, [(x, s * 0.44, z + 0.004) for x, z in a], [tuple(range(len(a))) if s > 0 else tuple(reversed(range(len(a))))], BLACK)
            van_wheel(p, (cx, s * V_TRACK, V_R), s)
        p.cylinder((cx, -0.60, V_R), (cx, 0.60, V_R), 0.030, BLACK, sides=16)
    p.box((-1.78, -0.42, 0.22), (1.76, 0.42, 0.30), BLACK, bevel=0.02)
    p.box((-0.70, -0.70, 0.225), (0.80, 0.70, 0.26), BLACK, bevel=0.01)
    p.tube([(0.4, 0.30, 0.20), (-1.2, 0.34, 0.20), (-1.86, 0.40, 0.23)], 0.022, "iron_dark", sides=12)


def van_inside(p, S, panes, screen, h, z0, L, um):
    """Two seats, dash, wheel, a bulkhead with a mesh window and a plywood load floor."""
    half = [(0, 0.95 - z0), (um + 0.05, 0.95 - z0), (um + 0.05, h), (0, h)]
    ws = [q for q in screen if q[0] >= 0]
    mid = (max(q[1] for q in ws) + min(q[1] for q in ws)) / 2
    path = sorted(ws, key=lambda q: math.atan2(q[1] - mid, q[0]), reverse=True)
    out = [(0, 0.95 - z0), (um + 0.05, 0.95 - z0), (um + 0.05, h), (0, h), (0, max(q[1] for q in ws)), *path, (0, min(q[1] for q in ws))]
    out = [q for k, q in enumerate(out) if math.dist(q, out[k - 1]) > 1e-4]
    panel(p, S, dense(out, 0.04), LINING, panes, (0.1, 0.08), 0.0, lift=-0.024, flip=True, mirror=True)
    card = S.draw([(0.82, 0.30), (0.82, 0.98), (0.02, 0.98), (0.02, 0.30)], SIDE, 1, 0.05)
    panel(p, S, card, "vehicle_vinyl_black", [], 0.10, 0.0, lift=-0.040, flip=True, mirror=True)
    p.box((-1.74, -0.70, 0.40), (0.0, 0.70, 0.42), "wood_pale", bevel=0.004)
    p.box((0.0, -0.72, 0.30), (0.88, 0.72, 0.33), "rubber", bevel=0.004)
    p.box((0.88, -0.70, 0.30), (0.90, 0.70, 0.98), BLACK, bevel=0.004)
    p.box((-0.03, -0.71, 0.40), (0.0, 0.71, 1.20), "steel_grey", bevel=0.004)
    for y in [-0.66 + 0.11 * k for k in range(13)]:
        p.tube([(-0.015, y, 1.20), (-0.015, y, 1.66)], 0.004, BLACK, sides=6)
    p.box((-1.50, -0.60, 1.765), (0.60, 0.60, 1.780), LINING, bevel=0.003)
    for y in (-0.36, 0.36):
        p.box((0.10, y - 0.23, 0.33), (0.52, y + 0.23, 0.58), BLACK, bevel=0.02)
        cushion(p, (0.48, 0.50, 0.13), "vehicle_vinyl_black", 0.045, 0.018, 5, 0.005, (0.32, y, 0.575), (0, -5, 0), dent=0.0)
        cushion(p, (0.60, 0.48, 0.10), "vehicle_vinyl_black", 0.045, 0.014, 5, 0.005, (0.125, y, 0.92), (0, -98, 0))
        cushion(p, (0.17, 0.26, 0.07), "vehicle_vinyl_black", 0.03, 0.008, 0, 0, (0.075, y, 1.33), (0, -98, 0), seg=(6, 8, 3))
        p.tube([(0.10, y, 1.18), (0.085, y, 1.28)], 0.012, STEEL, sides=8)
    edge = [S.pos(-0.70 + 1.40 * k / 28, 1.00 - z0) for k in range(29)]
    rings = []
    for q in edge:
        y = q.y * 0.94
        x1 = max(0.95, q.x - 0.05)
        rings.append([(min(x, x1), y, z) for x, z in ((0.88, 0.66), (0.80, 0.72), (0.76, 0.86), (0.78, 0.96), (0.85, 0.995), (9, 0.985), (9, 0.66))])
    loft(p, rings, "vehicle_vinyl_black", smooth=40)
    p.box((0.755, -0.50, 0.965), (0.90, -0.22, 1.040), "vehicle_vinyl_black", bevel=0.025, segments=3)
    p.box((0.752, -0.47, 0.975), (0.757, -0.25, 1.020), "vehicle_glass_dark_edge", bevel=0.001)
    p.box((0.757, -0.08, 0.80), (0.765, 0.10, 0.90), "vehicle_glass_dark_edge", bevel=0.001)
    steering_wheel(p, (0.60, -0.36, 0.955), 0.185, 48)


@piece("kit.vehicle.van_delivery", replaces="new", wheels_cm=[(120, 68.5, 28.5), (120, -68.5, 28.5), (-110, 68.5, 28.5), (-110, -68.5, 28.5)])
def _(p):
    van(p)
