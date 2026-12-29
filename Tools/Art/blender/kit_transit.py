"""Kolkata's articulated tram at full size, in separate parts so that it can bend on a curve, and once as a single mesh.

SOURCED
  * Length 57 ft (17.37 m) and width 7 ft (2.13 m), two articulated carriages, 61 seats, almost 18 tons: Calcutta Tramways car 204
    of 1940, https://artsandculture.google.com/story/-QWBdcFu2z5tJA
  * Six axles under two bodies, 550 V overhead line, trolley pole, 1,435 mm gauge: https://en.wikipedia.org/wiki/Trams_in_Kolkata
ESTIMATED (no drawing found)
  * Floor 0.86 m, two steps of 0.40 and 0.63 m, waist 1.42 m, roof 2.92 m, wheel 0.66 m, bogie wheelbase 1.50 m, bogies at x = +-6.10
    and one shared bogie under the joint, contact wire 6.00 m (the height the older kit tram already uses).
The body is an original design: four-pane nose, dipping waistband, slatted drop shutters. It copies no builder's car.

Faces +X, rail head at z = 0. Doors are on the left (+Y), the kerb side in India. The car parts pivot on the joint, so the game turns
each body about (0, 0) and each bogie about its own centre."""
import math

from mathutils import Vector

from kit_transit_lib import (BLACK, Body, GLASS, LINING, RUBBER, STEEL, boxes, compact, dents, fan, flip_x, grab, repeat, shift, slats)
from kit_vehicle_lib import Shell, circle, cushion, dense, ease, loft, panel, pill, place, ribbon, ring_round, rounded, rrect, sweep, turn
from kit_vehicle_fit import round_lamp, wiper
from pwkit import piece

LOWER, UPPER, BAND, PATCH = "transit_coat_tram_lower", "transit_coat_tram_upper", "transit_coat_tram_band", "transit_coat_tram_patch"
ROOF = "transit_coat_tram_roof"
HALF, MID = 4.1675, 4.4675          # half length of one body and the distance of its centre from the joint
Z0, BELT, SILL, HEAD, Z1, FLOOR = 0.52, 1.42, 1.47, 2.17, 2.50, 0.86
WHEEL_R, GAUGE = 0.33, 0.7175
BOGIE_X, POLE_AT, WIRE = 6.10, (3.55, 0.0, 3.13), 6.0


# ------------------------------------------------------------ bogie
def bogie(p, cx=0.0):
    for dx in (-0.75, 0.75):
        for s in (-1, 1):
            turn(p, [(0, 0.070), (0.055, 0.070), (0.065, 0.055), (0.095, 0.028), (0.14, 0.012), (0.24, 0.012), (0.262, 0.036), (0.276, 0.048), (0.312, 0.050), (WHEEL_R - 0.004, 0.046)], "iron_dark", (cx + dx, s * GAUGE, WHEEL_R), 64, s)
            # The running face is polished by the rail; the flange runs in the groove below the rail head.
            turn(p, [(WHEEL_R - 0.004, 0.046), (WHEEL_R, 0.036), (WHEEL_R + 0.001, -0.004), (WHEEL_R + 0.004, -0.010), (WHEEL_R + 0.016, -0.016), (WHEEL_R + 0.018, -0.024), (WHEEL_R + 0.010, -0.032)], STEEL, (cx + dx, s * GAUGE, WHEEL_R), 64, s)
            turn(p, [(WHEEL_R + 0.010, -0.032), (0.29, -0.034), (0.24, -0.02), (0.08, -0.03), (0, -0.05)], "iron_dark", (cx + dx, s * GAUGE, WHEEL_R), 64, s)
            p.box((cx + dx - 0.095, s * 0.90 - 0.060, WHEEL_R - 0.095), (cx + dx + 0.095, s * 0.90 + 0.060, WHEEL_R + 0.095), BLACK, bevel=0.018, segments=3)
            p.box((cx + dx - 0.060, s * 0.962 - 0.006, WHEEL_R - 0.060), (cx + dx + 0.060, s * 0.962 + 0.006, WHEEL_R + 0.060), "iron_dark", bevel=0.004)
            for a in (-0.044, 0.044):
                for b in (-0.044, 0.044):
                    p.cylinder((cx + dx + a, s * 0.966, WHEEL_R + b), (cx + dx + a, s * 0.978, WHEEL_R + b), 0.010, STEEL, sides=6)
            for g in (-1, 1):  # pedestal guides
                p.box((cx + dx + g * 0.112 - 0.014, s * 0.90 - 0.045, 0.20), (cx + dx + g * 0.112 + 0.014, s * 0.90 + 0.045, 0.56), BLACK, bevel=0.005)
            for g in (-1, 1):  # brake shoe and hanger on each side of the tread
                pts = [((WHEEL_R + r) * math.cos(a), (WHEEL_R + r) * math.sin(a)) for r, aa in ((0.006, (-0.35, 0, 0.35)), (0.045, (0.35, 0, -0.35))) for a in aa]
                ob = p.extrude(pts, 0.075, "iron_dark", plane="xz", at=-0.0375, bevel=0.004)
                place(ob, (0, 0, 0), (0, 0 if g > 0 else 180, 0))
                place(ob, (cx + dx, s * GAUGE, WHEEL_R))
                p.box((cx + dx + g * (WHEEL_R + 0.030) - 0.010, s * GAUGE - 0.010, WHEEL_R - 0.03), (cx + dx + g * (WHEEL_R + 0.030) + 0.010, s * GAUGE + 0.010, 0.60), BLACK, bevel=0.002)
        p.cylinder((cx + dx, -0.88, WHEEL_R), (cx + dx, 0.88, WHEEL_R), 0.055, "iron_dark", sides=20)
        p.cylinder((cx + dx * 0.72, -0.26, WHEEL_R + 0.02), (cx + dx * 0.72, 0.30, WHEEL_R + 0.02), 0.150, BLACK, sides=32, bevel=0.03)
        p.cylinder((cx + dx, 0.34, WHEEL_R), (cx + dx, 0.47, WHEEL_R), 0.215, "iron_dark", sides=40, bevel=0.015)
    for s in (-1, 1):
        beam = rounded([(cx - 1.02, 0.46), (cx - 0.56, 0.46), (cx - 0.42, 0.24), (cx + 0.42, 0.24), (cx + 0.56, 0.46), (cx + 1.02, 0.46), (cx + 1.02, 0.55), (cx - 1.02, 0.55)], 0.04, 5)
        p.extrude(beam, 0.030, BLACK, plane="xz", at=s * 0.90 - 0.015, bevel=0.005)
        # Bolster springs: two nested coils between the frame and the bolster.
        for dx in (-0.16, 0.16):
            coil = [(cx + dx + 0.058 * math.cos(t), s * 0.90 + 0.058 * math.sin(t), 0.27 + 0.27 * t / (2 * math.pi * 5)) for t in (k * math.pi / 8 for k in range(81))]
            p.tube(coil, 0.013, "iron_dark", sides=10)
        for k in range(5):
            p.box((cx - 0.40 + k * 0.05, s * 0.90 - 0.040, 0.585 - k * 0.016), (cx + 0.40 - k * 0.05, s * 0.90 + 0.040, 0.599 - k * 0.016), "iron_dark", bevel=0.002)
        p.box((cx - 0.21, s * GAUGE - 0.032, 0.055), (cx + 0.21, s * GAUGE + 0.032, 0.115), "iron_dark", bevel=0.012)  # magnetic track brake
        for dx in (-0.13, 0.13):
            p.cylinder((cx + dx, s * GAUGE, 0.11), (cx + dx, s * GAUGE, 0.30), 0.012, STEEL, sides=10)
    p.box((cx - 0.16, -0.93, 0.545), (cx + 0.16, 0.93, 0.66), BLACK, bevel=0.02)
    p.lathe([(0, 0.0), (0.24, 0.0), (0.24, 0.03), (0.10, 0.045), (0.06, 0.07), (0, 0.07)], "iron_dark", sides=40, origin=(cx, 0, 0.655))
    for dx in (-0.99, 0.99):
        p.box((cx + dx - 0.03, -0.90, 0.48), (cx + dx + 0.03, 0.90, 0.54), BLACK, bevel=0.006)


# ------------------------------------------------------------ one body, built about its own centre with the nose at +X
DOORS = [(3.62, 2.72), (-2.42, -3.32)]      # the rear door clears the axle boxes of the shared bogie


def nose_belt(u, uf):
    return BELT - 0.19 * (1 - ease(0.0, uf * 0.92, abs(u)))


def tram_car(p, tail, variant):
    first = len(p.objects)
    S = Shell(ring_round(HALF, 1.042, 0.30, 0.10, 8, 0.5), Z0, Z1, lambda z: (HALF - 0.13 * ease(1.30, 2.7, z), -HALF, 1.042 - 0.022 * ease(1.4, 2.5, z)),
              lambda x, y: 2.90 - 0.05 * max(0, x / HALF) ** 4, lambda x, y: (3.4, 2.1), dents(variant, 0.0020), ref=(3.4, 2.1), half=1.0, rise=0.40, grid=(300, 40))
    c = Body(p, S, LOWER, UPPER)
    u, L = c.u, c.L
    w = (2.72 + 2.42) / 6
    left = [(2.72 - w * k, 2.72 - w * (k + 1)) for k in range(6)] + [(-3.32, -3.88)]
    right = [(3.62 - 0.9375 * k, 3.62 - 0.9375 * (k + 1)) for k in range(8)]
    drop = {1: [0.45, 0.0, 1.0, 0.62, 0.30, 0.78], 2: [0.0, 0.55, 0.35, 1.0, 0.0, 0.5]}[variant] + [0.4, 0.0, 0.7, 1.0, 0.25, 0.0, 0.55, 0.85]
    k = 0
    for s, bays in ((1, left), (-1, right)):
        for a, b in bays:
            lo, hi = c.span(a, b, s)
            c.skin(lo, hi, Z0 + 0.004, 0.94, LOWER)
            c.skin(lo, hi, 0.94, BELT, LOWER)
            hole = rrect(lo + 0.060, hi - 0.060, SILL - Z0, HEAD - Z0, 0.035, 5)
            c.skin(lo, hi, BELT, Z1, UPPER, [dense(hole, 0.05)], fold=0.012, hole_fold=0.040)
            c.cuts[s].append(rrect(lo + 0.068, hi - 0.068, SILL - Z0 + 0.008, HEAD - Z0 - 0.008, 0.035, 5))
            ribbon(p, S, dense(hole, 0.05), 0.030, 0.008, UPPER)
            for zz, mat in ((0.575, LOWER), (0.915, LOWER), (0.966, LOWER), (BELT - 0.05, LOWER), (Z1 - 0.09, UPPER)):
                c.rivet((lo + 0.03, zz - Z0), (hi - 0.03, zz - Z0), 12, mat)
            for uu in (lo + 0.020, hi - 0.020):
                c.rivet((uu, SILL - Z0), (uu, HEAD - Z0), 8, UPPER)
            # The shutter runs in a channel behind the skin; three guard bars cross the opening inside it.
            f = drop[k % len(drop)]
            k += 1
            x0, x1 = b + 0.056, a - 0.056
            y = s * 0.992
            if f > 0.02:
                slats(p, x0, x1, y, HEAD + 0.005 - f * (HEAD - SILL + 0.005), HEAD + 0.010, "transit_coat_tram_upper" if k % 5 else "teak", side=s)
            else:
                p.box((x0, y - 0.011, HEAD - 0.035), (x1, y + 0.011, HEAD + 0.010), "teak", bevel=0.003)
            for j in range(3):
                z = SILL + 0.10 + 0.115 * j
                p.tube([(x0 - 0.03, s * 0.962, z), (x1 + 0.03, s * 0.962, z)], 0.0075, STEEL, sides=8)
            p.box((x0 - 0.01, s * 0.985 - 0.045, SILL - 0.030), (x1 + 0.01, s * 0.985 + 0.045, SILL - 0.004), "teak", bevel=0.005)
    compact(p, first)
    # A repair plate riveted over an old scrape, one per car.
    a, b = c.span(0.55, -0.35, -1)
    c.skin(a, b, 0.60, 0.88, PATCH, lift=0.003, fold=0.003, gap=0)
    for zz in (0.62, 0.86):
        c.rivet((a + 0.02, zz - Z0 + 0.0), (b - 0.02, zz - Z0), 9, PATCH, 0.008)
    # ---- doorways: a header, hardwood posts, two steps in a sheet-steel well, brass grab poles
    for a, b in DOORS:
        lo, hi = c.span(a, b, 1)
        c.skin(lo, hi, 2.28, Z1, UPPER, fold=0.05, step=(0.08, 0.08))
        for e in (lo, hi):
            ribbon(p, S, dense([(e, 0.0), (e, 2.28 - Z0)], 0.1, False), 0.046, 0.016, "teak", closed=False, lift=-0.006)
        ribbon(p, S, dense([(lo - 0.04, 2.31 - Z0), (hi + 0.04, 2.31 - Z0)], 0.1, False), 0.030, 0.022, UPPER, closed=False)
        x0, x1 = b + 0.022, a - 0.022
        for z, y0, y1 in ((0.40, 0.88, 1.06), (0.63, 0.80, 0.93)):
            p.box((x0, y0, z - 0.028), (x1, y1, z - 0.004), "teak", bevel=0.005, grain="x")
            boxes(p, [((x, (y0 + y1) / 2, z - 0.002), (0.012, y1 - y0 - 0.02, 0.005)) for x in [x0 + 0.05 + 0.05 * j for j in range(int((x1 - x0 - 0.08) / 0.05) + 1)]], STEEL, 0.001)
            p.box((x0, y1 - 0.006, z - 0.034), (x1, y1 + 0.006, z + 0.003), "brass", bevel=0.002)
        p.box((x0, 0.79, 0.40), (x1, 0.802, FLOOR - 0.03), "steel_green", bevel=0.003)
        for x in (x0 - 0.004, x1 + 0.004):
            p.box((x - 0.004, 0.79, 0.372), (x + 0.004, 1.02, FLOOR + 0.02), "steel_green", bevel=0.002)
        for x in (x0 + 0.045, x1 - 0.045):
            p.tube([(x, 0.99, 0.95), (x, 1.058, 0.99), (x, 1.058, 2.02), (x, 0.99, 2.06)], 0.0145, "brass", sides=12)
            for z in (0.95, 2.06):
                p.cylinder((x, 0.975, z), (x, 0.992, z), 0.028, "brass", sides=20)
        p.tube([((x0 + x1) / 2, 0.86, 0.63), ((x0 + x1) / 2, 0.86, 2.44)], 0.0165, "brass", sides=14)
    compact(p, first)
    nose(p, c, S, tail)
    compact(p, first)
    # ---- the inner end: a flat bulkhead with the gangway opening
    uj = u(-3.88, 1)
    gate = rrect(L - 0.50, L + 0.50, FLOOR - Z0, 2.24 - Z0, 0.06, 5)
    for a, b in ((uj, L - 0.50), (L + 0.50, 2 * L - uj)):
        c.skin(a, b, Z0 + 0.004, BELT, LOWER, step=(0.025, 0.12), fold=0.045)
        c.skin(a, b, BELT, Z1, UPPER, step=(0.025, 0.12), fold=0.045)
        ribbon(p, S, dense([(a, BELT - Z0 + 0.018), (b, BELT - Z0 + 0.018)], 0.02, False), 0.046, 0.012, BAND, closed=False)
    c.skin(L - 0.50, L + 0.50, Z0 + 0.004, FLOOR - 0.045, LOWER)
    c.skin(L - 0.50, L + 0.50, 2.24, Z1, UPPER, fold=0.045)
    panel(p, S, dense([(uj, FLOOR - Z0), (2 * L - uj, FLOOR - Z0), (2 * L - uj, Z1 - Z0 + 0.02), (uj, Z1 - Z0 + 0.02)], 0.08), LINING, [dense(gate, 0.05)], (0.04, 0.12), 0.0, lift=-0.045, flip=True)
    for a, b, e in ((2.72, -2.42, 1), (-3.32, -3.88, 1), (3.62, -3.88, -1)):
        ribbon(p, S, dense([(u(a, e), BELT - Z0 + 0.018), (u(b, e), BELT - Z0 + 0.018)], 0.1, False), 0.046, 0.012, BAND, closed=False)
    c.flush_rivets()
    roof(p, c, S, tail)
    compact(p, first)
    saloon(p, c, S, tail, variant)
    compact(p, first)
    # ---- underframe between the bogies, with resistor grids, an air tank and a battery box
    p.box((-3.95, -0.985, 0.60), (3.55, -0.905, 0.80), BLACK, bevel=0.006)
    p.box((-2.40, 0.905, 0.60), (2.70, 0.985, 0.80), BLACK, bevel=0.006)
    p.box((-4.05, -0.90, 0.735), (3.72, 0.78, 0.80), BLACK, bevel=0.006)
    p.cylinder((-1.9, 0.60, 0.50), (-0.9, 0.60, 0.50), 0.15, BLACK, sides=32, bevel=0.04)
    p.box((-0.75, -0.97, 0.30), (0.15, -0.55, 0.60), "steel_grey", bevel=0.012)
    boxes(p, [((-0.68 + 0.04 * j, -0.975, 0.45), (0.008, 0.012, 0.22)) for j in range(20)], "iron_dark", 0.001)
    p.box((-0.60, 0.62, 0.32), (0.10, 0.97, 0.60), "steel_black", bevel=0.012)
    for x in (-0.42, -0.08):
        p.box((x - 0.012, 0.968, 0.40), (x + 0.012, 0.984, 0.52), STEEL, bevel=0.002)
    p.tube([(-3.9, -0.80, 0.56), (-1.0, -0.82, 0.52), (3.2, -0.82, 0.56)], 0.016, BLACK, sides=8)


def nose(p, c, S, tail):
    uf = c.u(3.62, 1)
    arc = [(-uf + 2 * uf * k / 48, nose_belt(-uf + 2 * uf * k / 48, uf) - Z0) for k in range(49)]
    lamp = circle(0, 0.995 - Z0, 0.134, n=36)
    c.skin(-uf, uf, 0, 0, LOWER, [lamp], step=(0.05, 0.07), notch=[(uf, 0.004), *arc[::-1], (-uf, 0.004)][::-1])
    deck = FLOOR - Z0  # the cab is lined in green sheet below the screens
    panel(p, S, dense([(-uf, deck), (uf, deck), *[(a, b - 0.02) for a, b in arc[::-1]]], 0.06), "steel_green", [], (0.05, 0.07), 0.0, lift=-0.045 if tail else -0.095, flip=True)
    panes = [dense(rrect(*sorted((s * a, s * b)), 1.50 - Z0, 2.14 - Z0, 0.05, 6), 0.04) for s in (-1, 1) for a, b in ((0.032, 0.660), (0.730, uf - 0.075))]
    route = dense(rrect(-0.46, 0.46, 2.215 - Z0, 2.405 - Z0, 0.02, 3), 0.05)
    c.skin(-uf, uf, 0, 0, UPPER, [*panes, route], step=(0.05, 0.07), hole_fold=0.030, notch=[*arc, (uf, Z1 - Z0), (-uf, Z1 - Z0)])
    for q in panes:
        panel(p, S, q, GLASS, [], 0.10, lift=-0.012, thick=0.005)
        ribbon(p, S, q, 0.028, 0.010, RUBBER)
    panel(p, S, route, "sign_face", [], 0.10, 0.003, lift=-0.022)
    ribbon(p, S, route, 0.022, 0.010, UPPER)
    ribbon(p, S, [(a, b + 0.018 * (0.4 + 0.6 * ease(0, uf, abs(a)))) for a, b in arc], 0.046, 0.012, BAND, closed=False)
    ribbon(p, S, [(a, b - 0.075) for a, b in arc[1:-1]], 0.014, 0.006, UPPER, closed=False)
    q, n = S.both(0, 0.995 - Z0)
    round_lamp(p, q + n * 0.012, 0.124, "vehicle_lamp_tail" if tail else "vehicle_lamp_head", depth=0.09, sides=56)
    for s in (-1, 1):
        q, n = S.both(s * 0.80, 0.80 - Z0)
        round_lamp(p, q + n * 0.004, 0.046, "vehicle_lamp_tail" if tail else "vehicle_lamp_amber", 0.03, bulb=False, sides=28, yaw=math.degrees(math.atan2(n.y, n.x)))
        q, n = S.both(s * 0.62, 0.80 - Z0)
        round_lamp(p, q + n * 0.004, 0.034, "vehicle_reflector", 0.03, bulb=False, sides=24, yaw=math.degrees(math.atan2(n.y, n.x)))
        for zz in (0.575, 0.68):
            c.rivet((s * 0.10, zz - Z0), (s * (uf - 0.03), zz - Z0), 14, LOWER)
        a, b = S.both(s * 0.12, 1.45 - Z0), S.both(s * 0.36, 1.90 - Z0)
        wiper(p, a[0], b[0] + b[1] * 0.003, a[1])
    # Fender, coupling, number plate panel and the slatted lifeguard tray that hangs ahead of the wheels.
    pts, nn = S.path(dense([(-uf + 0.04, 0.60 - Z0), (uf - 0.04, 0.60 - Z0)], 0.05, False), 0.006)
    sweep(p, pts, nn, [(-0.060, -0.01), (0.060, -0.01), (0.060, 0.012), (0.035, 0.019), (-0.035, 0.019), (-0.060, 0.012)], BLACK)
    p.cylinder((3.70, 0, 0.44), (4.10, 0, 0.44), 0.045, BLACK, sides=20)
    p.cylinder((4.10, 0, 0.44), (4.185, 0, 0.44), 0.088, "iron_dark", sides=28, bevel=0.012)
    p.tube([(4.15, 0.05, 0.42), (4.12, 0.12, 0.33), (4.02, 0.14, 0.37)], 0.012, STEEL, sides=8)
    boxes(p, [((3.86, -0.84 + j * 0.14, 0.135), (0.42, 0.055, 0.022), (0, 6, 0)) for j in range(13)], "wood_grey", 0.004, grain="x")
    for x, z in ((3.70, 0.125), (4.04, 0.095)):
        p.tube([(x, -0.88, z), (x, 0.88, z)], 0.014, BLACK, sides=10)
    for y in (-0.86, 0.86):
        p.tube([(4.04, y, 0.095), (4.03, y, 0.34), (3.95, y, 0.62)], 0.013, BLACK, sides=10)
        p.tube([(3.70, y, 0.125), (3.74, y, 0.62)], 0.013, BLACK, sides=10)
    # Driver's place: controller drum with a brass crank, brake column and stool.
    p.cylinder((3.62, -0.30, FLOOR), (3.62, -0.30, 1.42), 0.135, "steel_black", sides=36, bevel=0.012)
    p.lathe([(0, 0.05), (0.03, 0.045), (0.12, 0.02), (0.14, 0.0)], "brass", sides=36, origin=(3.62, -0.30, 1.42))
    p.tube([(3.62, -0.30, 1.485), (3.50, -0.36, 1.490), (3.50, -0.36, 1.565)], 0.011, "brass", sides=10)
    p.tube([(3.58, 0.22, FLOOR), (3.58, 0.22, 1.36)], 0.022, BLACK, sides=14)
    place(p.tube([(0.18 * math.cos(j * math.pi / 14), 0.18 * math.sin(j * math.pi / 14), 0) for j in range(28)], 0.011, "brass", sides=10, closed=True), (3.58, 0.22, 1.37))
    for j in range(3):
        a = j * math.pi / 3
        p.tube([(3.58 - 0.175 * math.cos(a), 0.22 - 0.175 * math.sin(a), 1.37), (3.58 + 0.175 * math.cos(a), 0.22 + 0.175 * math.sin(a), 1.37)], 0.007, "brass", sides=8)
    p.lathe([(0, 0.05), (0.15, 0.045), (0.17, 0.025), (0.16, 0.0), (0, 0)], "teak", sides=32, origin=(3.18, -0.30, FLOOR + 0.62))
    p.cylinder((3.18, -0.30, FLOOR), (3.18, -0.30, FLOOR + 0.62), 0.022, BLACK, sides=14)


def roof(p, c, S, tail):
    L = c.L
    c.roof(ROOF, 0.80, (0.12, 0.05))
    pts, nn = S.path([(2 * L * k / 240, S.h - 0.004) for k in range(240)])
    sweep(p, pts, nn, [(-0.016, -0.003), (0.016, -0.003), (0.020, 0.024), (0.012, 0.026), (0.006, 0.010), (-0.016, 0.006)], UPPER, closed=True)
    for k in range(8):  # roof straps over the panel joints
        x = -3.7 + k * 1.02
        q = [(x, 0.93 * (i / 14 - 1), 0) for i in range(29)]
        sweep(p, [(x, y, S.lid(x, y) + 0.001) for x, y, _z in q], Vector((0, 0, 1)), pill(0.034, 0.006, 3, -0.003), ROOF)
    for s in (-1, 1):  # the plank walk and its bearers
        for j in range(2):
            y = s * (0.30 + 0.115 * j)
            p.box((-3.4, y - 0.05, 2.955), (2.9, y + 0.05, 2.977), "wood_grey", bevel=0.005, grain="x")
        for k in range(7):
            x = -3.19 + k
            p.box((x - 0.02, s * 0.36 - 0.13, 2.86), (x + 0.02, s * 0.36 + 0.13, 2.956), "transit_coat_tram_upper", bevel=0.004)
        for k in range(4):  # ventilator cowls
            x = -2.62 + k * 1.9
            sec = [[(x + dx, s * 0.70 + 0.075 * r * math.cos(a), S.lid(x, 0.70) - 0.02 + 0.105 * r * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]] for dx, r in ((-0.21, 0.25), (-0.17, 0.85), (-0.10, 1.0), (0.10, 1.0), (0.17, 0.85), (0.21, 0.25))]
            loft(p, sec, ROOF, smooth=60)
    if not tail:
        x = POLE_AT[0] - MID
        p.box((x - 0.55, -0.24, 2.965), (x + 0.50, 0.24, 2.990), "teak", bevel=0.006)
        for dx in (-0.45, 0.40):
            p.box((x + dx - 0.03, -0.24, 2.87), (x + dx + 0.03, 0.24, 2.966), BLACK, bevel=0.004)
        p.lathe([(0, 0.0), (0.19, 0.0), (0.19, 0.022), (0.09, 0.032), (0.07, 0.060), (0, 0.060)], BLACK, sides=36, origin=(x, 0, 2.989))
        for s in (-1, 1):
            p.box((x - 0.08, s * 0.055 - 0.008, 3.04), (x + 0.08, s * 0.055 + 0.008, 3.155), BLACK, bevel=0.006)
            coil = [(x + 0.06 + 0.38 * t / (2 * math.pi * 14), s * 0.10 + 0.024 * math.cos(t), 3.055 + 0.024 * math.sin(t)) for t in (k * math.pi / 5 for k in range(141))]
            p.tube(coil, 0.0048, STEEL, sides=6)
        p.box((x + 0.42, -0.13, 2.988), (x + 0.45, 0.13, 3.09), BLACK, bevel=0.006)
        p.cylinder((x, -0.075, 3.13), (x, 0.075, 3.13), 0.014, STEEL, sides=16)
        p.tube([(x + 0.42, 0.10, 3.0), (x + 0.9, 0.16, 2.93), (x + 1.4, 0.16, 2.92)], 0.012, "plastic_black", sides=8)
        # Resistor grids breathe through a louvred box ahead of the pole.
        p.box((1.15, -0.26, 2.98), (2.25, 0.26, 3.00), BLACK, bevel=0.004)
        for s in (-1, 1):
            slats(p, 1.17, 2.23, s * 0.25, 3.0, 3.17, "transit_coat_tram_upper", 0.028, 0.026, 45, s)
        for x in (1.16, 2.24):
            p.box((x - 0.006, -0.262, 3.0), (x + 0.006, 0.262, 3.17), UPPER, bevel=0.002)
        p.box((1.12, -0.29, 3.170), (2.28, 0.29, 3.182), UPPER, bevel=0.004)
    else:
        p.tube([(-2.4, -0.05, 2.90), (-2.4, -0.05, 3.10), (-2.4, 0.05, 3.10), (-2.4, 0.05, 2.90)], 0.010, BLACK, sides=8)


def saloon(p, c, S, tail, variant):
    first = len(p.objects)
    u, L = c.u, c.L
    fl, t, top = FLOOR - Z0, 2.28 - Z0, Z1 - Z0 + 0.02
    lin = LINING
    d = [u(x, 1) for x in (2.72, -2.42, -3.32)]
    c.side_lining([(d[0], fl), (d[1], fl), (d[1], t), (d[2], t), (d[2], fl), (u(-3.88, 1), fl), (u(-3.88, 1), top), (u(3.62, 1), top), (u(3.62, 1), t), (d[0], t)], 1, lin)
    c.side_lining([(u(3.62, -1), fl), (u(-3.88, -1), fl), (u(-3.88, -1), top), (u(3.62, -1), top)], -1, lin)
    v1 = S.v_at(0.93)
    for k in (0, 1):
        panel(p, S, dense([(k * L, S.h - 0.02), ((k + 1) * L, S.h - 0.02), ((k + 1) * L, v1), (k * L, v1)], 0.10), lin, [], (0.2, 0.08), 0.0, lift=-0.035, flip=True)
    z = 2.60
    p.box((-3.72, -0.93, z), (3.62, 0.93, z + 0.012), lin, bevel=0.003)
    boxes(p, [((0, y, z - 0.004), (7.3, 0.030, 0.010)) for y in (-0.62, -0.31, 0, 0.31, 0.62)], "teak", 0.002)
    plan = [(3.95, 0.60), (3.62, 0.79), (-3.90, 0.79), (-3.98, 0.70), (-3.98, -0.985), (3.62, -0.985), (3.95, -0.60)]
    p.extrude(plan, 0.045, "teak", plane="xy", at=FLOOR - 0.045, bevel=0.004)
    boxes(p, [((-0.13, -0.54 + 0.135 * k, FLOOR + 0.004), (7.4, 0.030, 0.010)) for k in range(9)], "wood_grey", 0.002, grain="x")
    for a, b in ((-2.40, 2.69), (-3.90, -3.34)):
        p.box((a, 0.78, FLOOR - 0.045), (b, 0.99, FLOOR), "teak", bevel=0.004)
    # Lengthwise benches of varnished slats. The rear car keeps the plain second-class bench, the front one has cushions.
    for s, xa, xb in ((1, -2.30, 2.60), (-1, -3.78, 2.72)):
        n = 7
        for k in range(n):
            y = s * (0.575 + 0.057 * k)
            p.box((xa, y - 0.023, FLOOR + 0.405), (xb, y + 0.023, FLOOR + 0.427), "teak" if k % 3 else "wood_pale", bevel=0.005, grain="x")
        for k in range(5):
            z0 = FLOOR + 0.455 + 0.034 * k * 1.6
            if z0 + 0.04 < SILL + 0.13:
                p.box((xa, s * (0.956 + 0.002 * k) - 0.010, z0), (xb, s * (0.956 + 0.002 * k) + 0.010, z0 + 0.040), "teak", bevel=0.004, grain="x")
        if not tail:
            m = 6
            w = (xb - xa) / m
            for k in range(m):
                cushion(p, (0.37, w - 0.02, 0.05), "vehicle_vinyl_green", 0.022, 0.010, 0, 0, (0, 0, 0), (0, 0, 0), seg=(5, 12, 3), dent=0.008)
                place(p.objects[-1], (xa + (k + 0.5) * w, s * 0.75, FLOOR + 0.428), (0, 0, 90))
        for k in range(7):
            x = xa + 0.06 + (xb - xa - 0.12) * k / 6
            p.tube([(x, s * 0.59, FLOOR), (x, s * 0.60, FLOOR + 0.39), (x, s * 0.95, FLOOR + 0.39)], 0.014, "iron_dark", sides=8)
        for x in (xa, (xa + xb) / 2, xb):
            p.tube([(x, s * 0.56, FLOOR), (x, s * 0.56, z)], 0.0165, "brass", sides=12)
            p.cylinder((x, s * 0.56, FLOOR), (x, s * 0.56, FLOOR + 0.012), 0.034, "brass", sides=20)
        p.tube([(xa, s * 0.56, 2.30), (xb, s * 0.56, 2.30)], 0.0165, "brass", sides=12)
        for k in range(9):
            grab(p, xa + 0.3 + (xb - xa - 0.6) * k / 8, s * 0.56, 2.285)
        for x in (xa - 0.012, xb + 0.012):  # draught screens by the doors
            p.box((x - 0.012, s * 0.76 - 0.19, FLOOR + 0.02), (x + 0.012, s * 0.76 + 0.19, FLOOR + 0.92), "teak", bevel=0.004)
    compact(p, first)
    for k, x in enumerate((-2.6, -0.2, 2.2)):
        s = 1 if k % 2 else -1
        fan(p, x, s * 0.60, z, -s)
    for x in (-3.2, -1.4, 1.0, 3.1):
        p.lathe([(0, 0.0), (0.05, -0.002), (0.085, -0.018), (0.095, -0.036), (0.05, -0.058), (0, -0.064)], "vehicle_lamp_sign", sides=28, origin=(x, 0.15, z - 0.008))
        p.lathe([(0.075, 0.004), (0.112, 0.0), (0.110, -0.014), (0.092, -0.022)], "brass", sides=28, origin=(x, 0.15, z - 0.006))
    # Bulkhead behind the driver.
    for y in (-0.93, -0.02):
        p.box((2.86, y - 0.02, FLOOR), (2.90, y + 0.02, z), "teak", bevel=0.004)
    p.box((2.865, -0.92, FLOOR + 0.02), (2.895, -0.03, FLOOR + 0.80), "teak", bevel=0.004)
    p.tube([(2.88, -0.92, 1.95), (2.88, -0.03, 1.95)], 0.012, "brass", sides=10)


# ------------------------------------------------------------ joint and pole
def gangway(p):
    out = rounded([(-0.62, 0.80), (0.62, 0.80), (0.62, 2.34), (-0.62, 2.34)], 0.10, 6)
    out = dense(out, 0.12)
    rings, n = [], 26
    for i in range(n + 1):
        x = -0.335 + 0.67 * i / n
        k = 0.035 if i % 2 else 0.0
        rings.append([(x, y * (1 + k / 0.62), 1.57 + (z - 1.57) * (1 + k / 0.77)) for y, z in out])
    loft(p, rings, "transit_bellows", caps=False, smooth=20)
    rings2 = [[(x, y * 0.985, 1.57 + (z - 1.57) * 0.985) for x, y, z in r] for r in rings]
    loft(p, [r[::-1] for r in rings2], "transit_bellows", caps=False, smooth=20)
    p.lathe([(0, 0.0), (0.46, 0.0), (0.46, 0.012), (0, 0.012)], "steel_tread", sides=56, origin=(0, 0, FLOOR - 0.004))
    p.box((-0.34, -0.10, 0.74), (0.34, 0.10, 0.80), "iron_dark", bevel=0.012)
    p.cylinder((0, 0, 0.70), (0, 0, 0.86), 0.11, "iron_dark", sides=32)
    for s in (-1, 1):  # jumper cables loop between the bodies
        p.tube([(-0.34, s * 0.80, 0.70), (-0.18, s * 0.83, 0.52), (0.0, s * 0.84, 0.47), (0.18, s * 0.83, 0.52), (0.34, s * 0.80, 0.70)], 0.017, "plastic_black", sides=10)


def pole(p):
    """The trolley pole raised to the wire, hinge at the origin, trailing toward -X, with a grooved wheel and its rope."""
    length = 5.10
    a = math.asin((WIRE - 0.030 - POLE_AT[2]) / length)
    d, up = Vector((-math.cos(a), 0, math.sin(a))), Vector((math.sin(a), 0, math.cos(a)))
    bend = lambda t: d * (length * t) - up * (0.07 * math.sin(math.pi * t))  # a long pole bows a little under its spring
    pts = [bend(k / 12) for k in range(13)]
    for k in range(12):
        r = 0.026 - 0.013 * k / 12
        p.cylinder(pts[k], pts[k + 1], r, "steel_black", radius_top=r - 0.013 / 12, sides=16, bevel=0.0)
    p.cylinder(-d * 0.16, d * 0.30, 0.034, "iron_dark", sides=18)
    tip = d * length
    for s in (-1, 1):
        sweep(p, [tip - d * 0.03 + Vector((0, s * 0.012, 0)), tip + d * 0.02 + Vector((0, s * 0.024, 0)), tip + d * 0.02 + up * 0.03 + Vector((0, s * 0.024, 0))], up, [(-0.003, -0.012), (0.003, -0.012), (0.003, 0.012), (-0.003, 0.012)], STEEL)
    w = turn(p, [(0, 0.018), (0.034, 0.018), (0.037, 0.011), (0.024, 0.0), (0.037, -0.011), (0.034, -0.018), (0, -0.018)], "brass", (0, 0, 0), 32)
    place(w, tip + d * 0.012)
    rope = [bend(0.93)]
    end = Vector((-6.10, 0.0, -0.62))
    rope += [bend(0.93).lerp(end, t) - Vector((0, 0, 0.30 * math.sin(math.pi * t))) for t in [k / 12 for k in range(1, 13)]]
    p.tube(rope, 0.005, "jute", sides=6)


def front_car(p):
    k = len(p.objects)
    tram_car(p, False, 1)
    compact(p, k)
    shift(p, k, (MID, 0, 0))


def rear_car(p):
    k = len(p.objects)
    tram_car(p, True, 2)
    compact(p, k)
    shift(p, k, (MID, 0, 0))
    flip_x(p, k)


ASSEMBLY = [("kit.transit.tram_car_front", 0, 0, 0), ("kit.transit.tram_car_rear", 0, 0, 0), ("kit.transit.tram_gangway", 0, 0, 0), ("kit.transit.tram_bogie", 610, 0, 0),
            ("kit.transit.tram_bogie", 0, 0, 0), ("kit.transit.tram_bogie", -610, 0, 0), ("kit.transit.tram_trolley_pole", 355, 0, 313)]


@piece("kit.transit.tram_car_front", pivot="the joint between the cars, at rail level", assembly_cm=ASSEMBLY, envelope_cm=[1737, 213])
def _(p):
    front_car(p)


@piece("kit.transit.tram_car_rear", pivot="the joint between the cars, at rail level")
def _(p):
    rear_car(p)


@piece("kit.transit.tram_bogie", pivot="turning centre at rail level", wheel_radius_cm=33, wheelbase_cm=150, gauge_cm=143.5)
def _(p):
    bogie(p)


@piece("kit.transit.tram_gangway", pivot="the joint between the cars, at rail level")
def _(p):
    gangway(p)


@piece("kit.transit.tram_trolley_pole", pivot="pole hinge; touches the contact wire 600 above the rail", hinge_cm=[355, 0, 313])
def _(p):
    pole(p)


@piece("kit.transit.tram_static", replaces="kit.vehicle.tram_car pairs in parked and distant trams", envelope_cm=[1737, 213])
def _(p):
    front_car(p)
    rear_car(p)
    gangway(p)
    k = len(p.objects)
    bogie(p)
    compact(p, k)
    for x in (BOGIE_X, -BOGIE_X):
        repeat(p, k, (x, 0, 0))
    k = len(p.objects)
    pole(p)
    shift(p, k, POLE_AT)
