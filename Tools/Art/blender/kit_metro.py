"""Metro car for Line A, outside and inside: a middle car and a driving car on one shared body.

SOURCED (Docs/SCHOOL_AND_TRANSPORT_3D.md sections 6.1, 9.2 and 14): 19.5 x 2.74 x 3.65 m, floor 1.13 m above the rail, 1.676 m gauge, 8 cars.
ESTIMATED: everything else. Four door pairs a side, 1.30 m clear, 4.875 m apart, so that the doors keep one even pitch along a whole
train; long side benches; sliding doors that run inside the wall.

Pivot: rail level, middle of the car; the car runs along X and the driving end faces +X. The coupled length is 19.5 m: the body is 18.9 m
and kit.metro.gangway (0.6 m) sits on each joint, at x = +/-9.75. Separate parts, placed by sockets() below:
  kit.metro.car_*_glass   same pivot as its car. All see-through panes in one mesh, so the body itself can stay opaque
  kit.metro.door_leaf_l/r floor level, on the closing edge; they slide along X by DOOR_TRAVEL into the wall
  kit.metro.bogie         rail level, middle; placed at x = +/-BOGIE_X
An original design: no maker's or operator's marks. Blank panels for the game's lettering use the slot sign_face."""
import math

import numpy as np

from kit_metro_lib import (AMBER, BRICK, CREAM, FLIP_X, FLIP_Y, FLOOR, GLASS, LIGHT, LINING, MASK, PEARL, PRIORITY, ROOF, RUBBER, SCUFF, SEAT, SIGN,
                           STEEL, UNDER, Kit, arc, at, bead, dense, fillet, finish, grow, path3, ring, rrect, turn, unit)
from pwkit import piece

LENGTH, W, Z0, ZW, RISE = 19.5, 1.360, 0.98, 3.10, 0.36     # coupled length; body half width, foot, top of the wall, crown
FLOOR_Z, DOOR_TOP, IN, LIN_TOP = 1.13, 3.03, 1.262, 3.06    # IN: half width between the linings
END, XM = 9.45, 8.75                                        # end of the body; where the driving end begins to bend
DOORS, HALF, LEAF_Y, DOOR_TRAVEL = (-7.3125, -2.4375, 2.4375, 7.3125), 0.65, 1.312, 0.66
WIN_LO, WIN_HI = 1.985, 2.865
BOGIE_X, BULKHEAD, RAIL_Y, RAIL_Z, SCREEN = 6.30, 8.05, 0.78, 3.00, 0.725
SEAT_PITCH = 0.47


# ------------------------------------------------------------ the body surface
def _section():
    a = np.linspace(0, math.pi / 2, 1500)
    y, z = W * np.cos(a) ** (2 / 3.4), ZW + RISE * np.sin(a) ** (2 / 2.2)
    run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(z)))])
    return np.concatenate([[0], run + ZW - Z0]), np.concatenate([[W], y]), np.concatenate([[Z0], z])


_S, _Y, _Z = _section()
S_MID = float(_S[-1])


def section(s):
    """Half cross-section by its own length, from the foot of the wall over the cantrail to the crown and down the other side."""
    s = np.asarray(s, float)
    m = np.where(s > S_MID, 2 * S_MID - s, s)
    return np.interp(m, _S, _Y) * np.where(s > S_MID, -1, 1), np.interp(m, _S, _Z)


def s_at(z):
    return float(np.interp(z, _Z, _S))


def ripple(x, z):
    """Welded sheet is never quite flat: about a millimetre, enough to bend a reflection in the lacquer."""
    return 0.0009 * (np.sin(2.1 * x + 1.3) * np.sin(1.7 * z + 0.4) + 0.6 * np.sin(4.7 * x + 2.0) * np.sin(3.3 * z + 1.0) + 0.35 * np.sin(9.1 * x + 0.7) * np.sin(5.9 * z))


def body(side):
    def f(x, s):
        y, z = section(s)
        return np.stack([x, side * (y + np.tanh(3 * y) * ripple(x + 40 * side, z)), z], 1)
    return f


def outward(P):
    return P - np.stack([np.minimum(P[:, 0], 8.9), np.zeros(len(P)), np.full(len(P), 2.2)], 1)


def wall(K, side, x0, x1, z0, z1, mat, hole=None, **kw):
    K.skin(body(side), (x0, x1), (s_at(z0), s_at(z1)), mat, outward, None if hole is None else hole - np.array([[0, Z0]]), **kw)


def lining(K, side, x0, x1, z0, z1, hole=None, mat=LINING, y=IN):
    K.skin(lambda x, z: np.stack([x, np.full(len(x), side * y), z], 1), (x0, x1), (z0, z1), mat, lambda P: np.array([[0, -side, 0.0]]) * np.ones((len(P), 1)), hole, du=0.8, dv=0.8, fold=0.018)


def spans(front):
    """Wall stretches between door openings; the driving car stops at its nose."""
    e = [-END] + [d + s * HALF for d in DOORS for s in (-1, 1)] + [XM if front else END]
    return list(zip(e[::2], e[1::2]))


# ------------------------------------------------------------ windows and doors
def window(K, G, side, x0, x1, z0=WIN_LO, z1=WIN_HI, r=0.09):
    """A sealed pane behind a rubber gasket, black border baked on the glass, moulded reveal and trim inside."""
    q = lambda d, seg=4: rrect(x0 - d, x1 + d, z0 - d, z1 + d, r + d, seg)
    y = lambda t: side * (W - t)
    K.sweep(path3(q(-0.004), "y", y(0.0)), bead(0.030, 0.0075, 2), RUBBER, (0, side, 0), closed=True)
    K.prism(q(0.004), "y", y(0.0165), y(0.0195), MASK, [q(-0.036)], c=0)
    G.prism(q(0.004), "y", y(0.008), y(0.0160), GLASS, c=0.0015)
    c = np.array([(x0 + x1) / 2, side * 1.30, (z0 + z1) / 2])
    K.loft([path3(q(d), "y", side * t) for d, t in ((-0.030, W - 0.0200), (-0.006, W - 0.045), (0.012, IN + 0.012), (0.020, IN - 0.001))], LINING, ("to", c))
    K.sweep(path3(q(0.030, 3), "y", side * IN), bead(0.030, 0.006, 2), LINING, (0, -side, 0), closed=True)
    return rrect(x0 - 0.022, x1 + 0.022, z0 - 0.022, z1 + 0.022, r + 0.022, 4)


def slope_frame(x, side):
    """Local axes on the sloping panel over a door: x along the car, y up the slope, z into the saloon."""
    a, b = np.array([1.245, 3.066]), np.array([1.055, 3.150])
    d, m = unit(b - a), np.eye(4)
    ey = np.array([0, d[0] * side, d[1]]); ez = np.array([0, -d[1] * side, d[0]])
    m[:3, 0], m[:3, 1], m[:3, 2] = np.cross(ey, ez), ey, ez
    m[:3, 3] = x, a[0] * side, a[1]
    return m


def doorway(K, side, x):
    """Opening, sill with guide groove, brush seals of the pocket, portal and the panel over the door."""
    y = lambda t: side * t
    for a in (-1, 1):
        j = x + a * HALF
        K.many([((j - a * 0.004, y(1.333), 1.12), (j + a * 0.030, y(1.345), 3.05)), ((j - a * 0.004, y(1.279), 1.12), (j + a * 0.030, y(1.291), 3.05))], RUBBER, 0)
    K.many([((x - HALF, y(1.333), 3.026), (x + HALF, y(1.345), 3.06)), ((x - HALF, y(1.279), 3.026), (x + HALF, y(1.291), 3.06))], RUBBER, 0)
    U = [(x - HALF, 1.112), (x - HALF, DOOR_TOP - 0.03), (x - HALF + 0.009, DOOR_TOP - 0.009), (x - HALF + 0.03, DOOR_TOP), (x + HALF - 0.03, DOOR_TOP), (x + HALF - 0.009, DOOR_TOP - 0.009), (x + HALF, DOOR_TOP - 0.03), (x + HALF, 1.112)]
    K.sweep(path3(U, "y", side * W), bead(0.018, 0.004, 2), STEEL, (0, side, 0))
    # sill: two ribbed plates with the groove between them
    K.many([((x - 0.655, y(1.336), 1.094), (x + 0.655, y(1.378), FLOOR_Z)), ((x - 0.655, y(1.195), 1.112), (x + 0.655, y(1.288), FLOOR_Z + 0.001))], STEEL, 0.003)
    K.bx((x - 0.655, y(1.28), 1.085), (x + 0.655, y(1.345), 1.100), UNDER, 0)
    K.many([((x - 0.645, y(t), FLOOR_Z), (x + 0.645, y(t + 0.006), FLOOR_Z + 0.0032)) for t in (1.342, 1.354, 1.366, 1.209, 1.229, 1.249, 1.269)], STEEL, 0)
    K.bx((x - 0.655, y(1.105), 1.120), (x + 0.655, y(1.195), FLOOR_Z + 0.0022), PRIORITY, 0.0015)
    # portal: one moulding with rounded upper corners
    o, h = HALF + 0.062, DOOR_TOP
    legs = [(x - o, 1.131), (x - HALF, 1.131), (x - HALF, h, 0.05), (x + HALF, h, 0.05), (x + HALF, 1.131), (x + o, 1.131), (x + o, 3.062, 0.02), (x - o, 3.062, 0.02)]
    K.prism(fillet(legs, 0.0, 3), "y", y(1.234), y(1.264), LINING, c=0.005)
    # the hinged cover over the door machine: line map, speaker and a warning lamp
    m = K.mark()
    K.prism(fillet([(-0.60, 0.0), (0.60, 0.0), (0.60, 0.200), (-0.60, 0.200)], 0.015), "z", -0.004, 0.016, LINING, c=0.003)
    K.bx((-0.50, 0.045, 0.014), (0.20, 0.155, 0.0185), SIGN, 0.001)
    K.sweep([(-0.505, 0.04, 0.0165), (0.205, 0.04, 0.0165), (0.205, 0.16, 0.0165), (-0.505, 0.16, 0.0165)], bead(0.010, 0.004, 2, -0.002), STEEL, closed=True)
    K.prism(rrect(0.255, 0.375, 0.05, 0.15, 0.012), "z", 0.014, 0.0175, MASK, c=0.001)
    K.many([((0.265, 0.060 + 0.012 * i, 0.017), (0.365, 0.065 + 0.012 * i, 0.0195)) for i in range(7)], MASK, 0)
    K.lathe([(0, 0.034), (0.016, 0.031), (0.026, 0.020), (0.026, 0.014), (0, 0.014)], AMBER, (0.47, 0.10, 0), sides=12)
    K.lathe([(0.026, 0.012), (0.036, 0.013), (0.036, 0.020), (0.030, 0.023), (0.026, 0.021), (0.026, 0.012)], STEEL, (0.47, 0.10, 0), sides=12)
    for a in (-0.57, 0.57):
        K.cyl((a, 0.10, 0.015), (a, 0.10, 0.0185), 0.008, STEEL, 8, 0)
    K.move(m, slope_frame(x, side))
    # outside, beside the head of the door: the lamp that lights while it is open
    K.lathe([(0, 0.016), (0.014, 0.014), (0.022, 0.006), (0.022, -0.004), (0, -0.004)], AMBER, (x + 0.76 * side, side * W, 2.945), (0, side, 0), 12)
    K.lathe([(0.022, -0.003), (0.032, -0.003), (0.032, 0.004), (0.027, 0.007), (0.022, 0.005), (0.022, -0.003)], RUBBER, (x + 0.76 * side, side * W, 2.945), (0, side, 0), 12)
    # inside, beside it: door release behind a small cover, and a help button
    bx = x - 0.80 * side
    K.bx((bx - 0.048, side * IN, 2.50), (bx + 0.048, side * (IN - 0.026), 2.66), LINING, 0.008)
    K.bx((bx - 0.036, side * (IN - 0.024), 2.515), (bx + 0.036, side * (IN - 0.0285), 2.60), BRICK, 0.003)
    K.tube([(bx - 0.022, side * (IN - 0.026), 2.578), (bx - 0.022, side * (IN - 0.045), 2.572), (bx + 0.022, side * (IN - 0.045), 2.572), (bx + 0.022, side * (IN - 0.026), 2.578)], 0.0042, STEEL, 6)
    K.lathe([(0, 0.006), (0.011, 0.005), (0.013, 0.0), (0, 0.0)], AMBER, (bx, side * (IN - 0.026), 2.632), (0, -side, 0), 14)


# ------------------------------------------------------------ seats
def _smooth(pts, times=2):
    q = np.array(pts, float)
    for _ in range(times):
        a = q[:-1] * 0.75 + q[1:] * 0.25; b = q[:-1] * 0.25 + q[1:] * 0.75
        q = np.concatenate([q[:1], np.stack([a, b], 1).reshape(-1, 2), q[-1:]])
    return q


def _resample(q, n):
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    t = np.linspace(0, run[-1], n)
    return np.stack([np.interp(t, run, q[:, 0]), np.interp(t, run, q[:, 1])], 1), run[-1]


SHELL = _smooth([(0.022, 0.870), (0.050, 0.868), (0.062, 0.840), (0.078, 0.660), (0.086, 0.520), (0.125, 0.432), (0.250, 0.412), (0.400, 0.426), (0.470, 0.436), (0.496, 0.420), (0.494, 0.372)])


_ROWS = np.array([0.0, 0.085, 0.100, 0.30, 0.40, 0.445, 0.49, 0.535, 0.59, 0.72, 0.885, 0.905, 0.955, 1.0])   # closest where the shell bends
_COLS = np.array([0.0, 0.055, 0.085, 0.27, 0.50, 0.73, 0.915, 0.945])      # of one place; the pad runs from the second to the last


def _bench_grid(x0, n, pad=None, proud=0.0):
    """Points of the seat surface; each place is a shallow dish. pad: only the cushion of that place, on grid lines of the shell,
    so that it stays 'proud' above it everywhere; its rim is tucked under the shell's face."""
    q, _l = _resample(SHELL, 200)
    prof = np.stack([np.interp(_ROWS, np.linspace(0, 1, 200), q[:, k]) for k in (0, 1)], 1)
    d = np.gradient(prof, _ROWS, axis=0)
    nn = unit(np.stack([-d[:, 1], d[:, 0]], 1))
    xs = np.append((np.arange(n)[:, None] + _COLS[[0, 1, 4, 7]][None]).ravel(), n) if pad is None else pad + _COLS[1:]
    dish = 0.5 - 0.5 * np.cos(2 * math.pi * xs)
    low = np.clip(np.minimum((_ROWS - 0.06) / 0.18, (0.93 - _ROWS) / 0.14), 0, 1)
    lift = -0.020 * dish[None] * low[:, None]
    P = np.stack([np.broadcast_to(x0 + xs * SEAT_PITCH, lift.shape), prof[:, :1] + nn[:, :1] * lift, prof[:, 1:] + nn[:, 1:] * lift], 2)
    if pad is None:
        return P
    P = P[1:12].copy()
    up = np.stack([np.zeros(11), nn[1:12, 0], nn[1:12, 1]], 1)[:, None]
    P[1:-1, 1:-1] += up[1:-1] * proud
    P[[0, -1]] -= up[[0, -1]] * 0.002
    P[1:-1, [0, -1]] -= up[1:-1] * 0.002
    for j, k in ((0, 1), (-1, -2)):      # soft corners
        for i, m in ((0, 1), (-1, -2)):
            P[j, i] = 0.45 * P[j, i] + 0.55 * (P[k, m] - up[k, 0] * (proud + 0.002))
    return P


def bench(K, side, x0, n, priority=(), tidy=False):
    """A cantilevered bench for n people along the wall, starting at x0. Places in 'priority' have ochre pads."""
    m = K.mark()
    look = (0, 0.3, 1.0)
    K.grid(_bench_grid(x0, n), LINING, look)
    pan = np.array([(0.484, 0.374), (0.470, 0.398), (0.110, 0.392), (0.070, 0.500), (0.050, 0.700), (0.024, 0.866)])      # its plain underside
    K.grid([[(x, a, b) for x in (x0 + 0.002, x0 + n * SEAT_PITCH - 0.002)] for a, b in pan], LINING, (0, -0.2, -1.0))
    K.bx((x0, 0.480, 0.3715), (x0 + n * SEAT_PITCH, 0.4945, 0.3745), LINING, 0)
    for i in range(n):
        K.grid(_bench_grid(x0, n, i, 0.009 + K.rng.random() * 0.0015), PRIORITY if i in priority else SEAT, look)
    side_ = np.concatenate([_resample(SHELL, 10)[0] + [[0.006, 0.006]], [(0.440, 0.330), (0.060, 0.300), (0.004, 0.300), (0.004, 0.876)]])
    for x in (x0 - 0.012, x0 + n * SEAT_PITCH):
        K.prism(side_[::-1], "x", x, x + 0.012, LINING, c=0.003)
    x1 = x0 + n * SEAT_PITCH
    K.many([((x0 + 0.01, 0.02, 0.350), (x1 - 0.01, 0.06, 0.390)), ((x0 + 0.01, 0.400, 0.372), (x1 - 0.01, 0.440, 0.396))], STEEL, 0.004)
    for k in range(max(2, n // 2 + 1)):
        x = x0 + 0.12 + (n * SEAT_PITCH - 0.24) * k / max(1, max(2, n // 2 + 1) - 1)
        K.prism([(0.004, 0.375), (0.004, 0.215), (0.045, 0.215), (0.435, 0.352), (0.435, 0.375)], "x", x - 0.005, x + 0.005, STEEL, c=0)
        K.bx((x - 0.035, 0.001, 0.205), (x + 0.035, 0.010, 0.385), STEEL, 0)
    # air return casing on the wall below, with slots
    K.bx((x0 + 0.02, 0.0, 0.055), (x1 - 0.02, 0.085, 0.200), LINING, 0.006)
    K.many([((x, 0.083, 0.086 + 0.026 * j), (x + 0.40, 0.0865, 0.098 + 0.026 * j)) for x in np.arange(x0 + 0.12, x1 - 0.42, 0.48) for j in range(4)], MASK, 0)
    M = np.eye(4)
    M[1, 1], M[1, 3], M[2, 3] = -side, side * IN, FLOOR_Z
    K.move(m, M)


# ------------------------------------------------------------ poles, screens and straps
def pole(K, x, y, z0=FLOOR_Z, z1=3.206, r=0.0175):
    K.tube([(x, y, z0), (x, y, z1)], r, STEEL, 12, caps=False)
    for z, s in ((z0, 1), (z1, -1)):
        K.lathe([(0.0, 0.0), (0.040, 0.0), (0.040, 0.004), (0.0195, 0.020), (0.0175, 0.020)], STEEL, (x, y, z), (0, 0, s), 12)


def draught_screen(K, G, x, side):
    """Between the bench and the doorway: a pole, a laminate panel, glass above it and a bent rail."""
    y = lambda t: side * t
    pole(K, x, y(RAIL_Y))
    K.lathe([(0.0, -0.028), (0.0235, -0.028), (0.0255, -0.022), (0.0255, 0.022), (0.0235, 0.028), (0.0, 0.028)], STEEL, (x, y(RAIL_Y), RAIL_Z), (0, 0, 1), 12)
    lo, mid, hi = FLOOR_Z + 0.24, FLOOR_Z + 0.86, FLOOR_Z + 1.36
    K.tube([(x, y(IN), hi), (x, y(0.86), hi), (x, y(0.815), hi - 0.012), (x, y(0.79), hi - 0.045), (x, y(0.781), hi - 0.09)], 0.0125, STEEL, 10)
    K.tube([(x, y(IN), lo), (x, y(RAIL_Y), lo)], 0.0125, STEEL, 10)
    K.lathe([(0.0125, 0), (0.030, 0), (0.030, 0.004), (0.0125, 0.010)], STEEL, (x, y(IN), hi), (0, -side, 0), 10)
    K.lathe([(0.0125, 0), (0.030, 0), (0.030, 0.004), (0.0125, 0.010)], STEEL, (x, y(IN), lo), (0, -side, 0), 10)
    K.bx((x - 0.007, y(0.800), lo + 0.012), (x + 0.007, y(IN - 0.004), mid), LINING, 0.003)
    K.bx((x - 0.009, y(0.798), mid - 0.004), (x + 0.009, y(IN - 0.002), mid + 0.014), STEEL, 0.002)
    G.prism(fillet([(y(0.802), mid + 0.010), (y(IN - 0.004), mid + 0.010), (y(IN - 0.004), hi - 0.014), (y(0.802), hi - 0.014, 0.05)], 0.0, 5), "x", x - 0.004, x + 0.004, GLASS, c=0.0015)
    for z in (lo + 0.12, mid - 0.12):
        K.bx((x - 0.013, y(0.776), z - 0.02), (x + 0.013, y(0.822), z + 0.02), STEEL, 0.004)


def strap(K):
    """One hanging handle, its loop round a rail at the origin. Webbing, a stitched seam and a moulded triangle."""
    w, r = 0.014, 0.0195
    loop = [(r * math.sin(a), r * math.cos(a)) for a in np.linspace(-2.3, 2.3, 6)]
    path = [(0.0026, -0.150), (0.0026, -0.045)] + loop[::-1] + [(-0.0026, -0.045), (-0.0026, -0.150)]
    K.sweep([(0, a, b) for a, b in path], [(-w, -0.0011), (w, -0.0011), (w, 0.0011), (-w, 0.0011)], RUBBER, [unit((0, a, b + 0.0001)) if b > -0.03 else (0, math.copysign(1, a), 0) for a, b in path])
    K.bx((-0.017, -0.0052, -0.086), (0.017, 0.0052, -0.062), RUBBER, 0)
    tri = fillet([(-0.062, -0.262), (0.062, -0.262), (0.0, -0.148)], 0.022, 2)
    K.tube([(a, 0, b) for a, b in tri], 0.0072, PRIORITY, 5, closed=True)
    K.bx((-0.020, -0.0085, -0.166), (0.020, 0.0085, -0.143), PRIORITY, 0.004)


def saloon_rails(K, x0, x1, skip=()):
    """The long rails over the bench fronts and their straps, which hang a degree or two apart."""
    for side in (-1, 1):
        K.tube([(x0, side * RAIL_Y, RAIL_Z), (x1, side * RAIL_Y, RAIL_Z)], 0.0165, STEEL, 12)
        for x in (x0, x1):
            K.lathe([(0, 0), (0.019, 0), (0.021, 0.006), (0.021, 0.024), (0, 0.024)], STEEL, (x, side * RAIL_Y, RAIL_Z), (1 if x == x0 else -1, 0, 0), 14)
    m = K.mark()
    strap(K)
    spots = []
    stretch = [(a + 0.10, b - 0.10) for a, b in zip([-8.95] + [d + SCREEN for d in DOORS], [d - SCREEN for d in DOORS] + [8.95])]
    for a, b in stretch:
        b = min(b, x1 - 0.1)
        n = int((b - a) / 0.47)
        spots += [(a + (b - a) * (k + 0.5) / n, s) for k in range(n) for s in (-1, 1)]
    moves = [at(x + K.rng.normal(0, 0.03), s * RAIL_Y, RAIL_Z) @ turn("x", K.rng.normal(0, 1.6)) @ turn("z", K.rng.normal(0, 5)) for x, s in spots]
    K.spread(m, moves)


# ------------------------------------------------------------ the saloon
def ceiling(K, x0, x1, n):
    """Repeated modules: a cove, a bright lens in a trough each side, a flat panel and the air slot down the middle."""
    L = (x1 - x0) / n
    m = K.mark()
    g = 0.0025
    for s in (-1, 1):
        a = K.mark()
        cove = [(1.264, 3.058), (1.05, 3.153), (0.80, 3.203), (0.760, 3.205)]
        K.prism(np.array(cove + [(y, z + 0.010) for y, z in cove[::-1]]), "x", g, L - g, LINING, c=0)
        for y in (0.622, 0.752):   # aluminium lips of the lamp trough
            K.prism(np.array([(y - 0.008, 3.200), (y + 0.008, 3.200), (y + 0.008, 3.232), (y - 0.008, 3.232)]), "x", g, L - g, STEEL, c=0)
        lens = [(0.630, 3.206), (0.660, 3.2015), (0.687, 3.200), (0.714, 3.2015), (0.744, 3.206), (0.744, 3.215), (0.630, 3.215)]
        K.prism(np.array(lens), "x", 0.006, L - 0.006, LIGHT, c=0.001)
        K.prism(np.array([(0.268, 3.210), (0.614, 3.210), (0.614, 3.222), (0.268, 3.222)]), "x", g, L - g, LINING, c=0)
        if s < 0:
            K.move(a, FLIP_Y)
    K.bx((g, -0.268, 3.226), (L - g, 0.268, 3.232), MASK, 0)
    K.many([((g, y - 0.0045, 3.205), (L - g, y + 0.0045, 3.228)) for y in np.linspace(-0.255, 0.255, 13)], LINING, 0)
    K.many([((x - 0.012, -0.268, 3.203), (x + 0.012, 0.268, 3.224)) for x in (0.02, L / 2, L - 0.02)], LINING, 0)
    K.spread(m, [at(x0 + L * i) for i in range(n)])


def floor(K, x0, x1):
    K.bx((x0, -IN - 0.002, 1.090), (x1, IN + 0.002, FLOOR_Z), FLOOR, 0)
    cove = np.array([(IN + 0.001, FLOOR_Z + 0.001), (IN - 0.055, FLOOR_Z + 0.001), (IN - 0.034, FLOOR_Z + 0.004), (IN - 0.016, FLOOR_Z + 0.013), (IN - 0.006, FLOOR_Z + 0.030), (IN - 0.003, FLOOR_Z + 0.055), (IN + 0.001, FLOOR_Z + 0.055)])
    edges = [x0] + [d + s * (HALF + 0.063) for d in DOORS for s in (-1, 1)] + [x1]
    for a, b in zip(edges[::2], edges[1::2]):
        for s in (-1, 1):
            K.prism(cove * [[s, 1]], "x", a, b, FLOOR, c=0)


def wear(K, x1):
    """Feet at the doors and along the aisle, shoes against the casing under the benches, hands on the walls beside the doors."""
    for d in DOORS:
        for k in range(5):      # each patch lies clearly above the one before it, or they would flicker
            K.film((d + K.rng.normal(0, 0.22), np.clip(K.rng.normal(0, 0.40), -0.62, 0.62), FLOOR_Z + 0.0005 + 0.0004 * k), (1, 0, 0), (0, 1, 0), 0.20 + 0.25 * K.rng.random(), 0.14 + 0.16 * K.rng.random(), SCUFF, 22, 0.42)
        for s in (-1, 1):
            for _ in range(7):
                z = K.rng.random() * 0.18 + 1.18
                K.scratch((d + HALF * (1 if K.rng.random() > .5 else -1) * 1.045, s * 1.2335, z), (0.35, 0, 1), (-s, 0, 0), 0.02 + 0.05 * K.rng.random(), 0.0016)


def end_wall(K, G, x, sx):
    """The gangway end: inner lining and outer plate, trimmed opening, a sign above, an extinguisher and a cupboard door beside."""
    m = K.mark()
    half = [(IN, 3.06), (1.05, 3.155), (0.80, 3.205), (0.30, 3.225)]
    inner = [(-IN, 1.131), (-0.55, 1.131), (-0.55, 3.03, 0.06), (0.55, 3.03, 0.06), (0.55, 1.131), (IN, 1.131)] + half + [(-y, z) for y, z in half[::-1]]
    K.prism(fillet(inner, 0.0, 5), "x", -0.050, -0.020, LINING, c=0.002)
    s = np.concatenate([np.linspace(0, s_at(ZW), 3), np.linspace(s_at(ZW), S_MID, 14)[1:]])
    y, z = section(s)
    shape = np.concatenate([np.stack([y - 0.003, z - 0.002], 1), np.stack([-(y - 0.003), z - 0.002], 1)[::-1][1:]])
    K.prism(shape, "x", -0.0215, 0.0, PEARL, [rrect(-0.552, 0.552, 1.06, 3.032, 0.06, 5)], c=0.003)
    U = [(-0.55, 1.131), (-0.55, 2.97), (-0.532, 3.012), (-0.49, 3.03), (0.49, 3.03), (0.532, 3.012), (0.55, 2.97), (0.55, 1.131)]
    K.sweep(path3(U, "x", -0.050), bead(0.034, 0.006, 2), STEEL, (-1, 0, 0))
    K.bx((-0.05, -0.55, 1.085), (0.0, 0.55, 1.132), STEEL, 0.002)
    K.bx((-0.082, -0.37, 3.066), (-0.048, 0.37, 3.176), MASK, 0.006)
    K.bx((-0.0845, -0.35, 3.082), (-0.0815, 0.35, 3.160), SIGN, 0.0008)
    # cupboard door flush in the lining, with a budget lock and a hinge; extinguisher in its cradle
    K.bx((-0.0545, 0.66, 1.42), (-0.049, 1.14, 2.76), LINING, 0.004)
    K.many([((-0.058, 0.652, z), (-0.049, 0.668, z + 0.07)) for z in (1.55, 2.09, 2.56)], STEEL, 0.002)
    K.cyl((-0.049, 1.10, 2.09), (-0.060, 1.10, 2.09), 0.014, STEEL, 14)
    K.bx((-0.062, 1.095, 2.082), (-0.0585, 1.105, 2.098), MASK, 0)
    e = (-0.130, -0.90)
    K.lathe([(0, 0.0), (0.060, 0.0), (0.066, 0.010), (0.066, 0.37), (0.055, 0.405), (0.024, 0.430), (0.020, 0.445), (0, 0.445)], BRICK, (*e, 1.42), sides=22)
    K.lathe([(0, 0), (0.017, 0), (0.017, 0.045), (0, 0.045)], MASK, (*e, 1.862), sides=12)
    K.tube([(e[0], e[1] + 0.012, 1.89), (e[0], e[1] + 0.06, 1.90), (e[0], e[1] + 0.082, 1.86), (e[0], e[1] + 0.078, 1.62)], 0.009, RUBBER, 8)
    K.many([((e[0] - 0.01, e[1] - 0.085, 1.900), (e[0] + 0.01, e[1] + 0.02, 1.908)), ((e[0] - 0.01, e[1] - 0.080, 1.920), (e[0] + 0.01, e[1] + 0.02, 1.928)), ((e[0] - 0.007, e[1] - 0.012, 1.906), (e[0] + 0.007, e[1] + 0.012, 1.922))], MASK, 0.002)
    for z in (1.50, 1.74):
        K.lathe([(0.0665, 0), (0.0685, 0), (0.0685, 0.022), (0.0665, 0.022), (0.0665, 0)], STEEL, (*e, z), sides=22)
        K.bx((-0.068, e[1] - 0.02, z), (-0.048, e[1] + 0.02, z + 0.022), STEEL, 0.001)
    K.bx((-0.20, e[1] - 0.05, 1.408), (-0.048, e[1] + 0.05, 1.420), STEEL, 0.002)
    K.bx((-0.0515, -1.10, 2.10), (-0.049, -0.72, 2.62), SIGN, 0.0008)
    K.sweep([(-0.050, -1.106, 2.094), (-0.050, -0.714, 2.094), (-0.050, -0.714, 2.626), (-0.050, -1.106, 2.626)], bead(0.014, 0.005, 2, -0.001), STEEL, (-1, 0, 0), closed=True)
    # camera dome under the ceiling
    K.lathe([(0, 0.0), (0.045, 0.0), (0.048, 0.006), (0.044, 0.014), (0.036, 0.016), (0.030, 0.030), (0.016, 0.040), (0, 0.043)], MASK, (-0.30, 0.44, 3.210), (0, 0, -1), 20)
    K.move(m, at(x) if sx > 0 else at(x) @ FLIP_X)


def wheelchair_place(K, side, x0, x1):
    """No seats: a padded rest against the wall, a low rail and a coloured floor field."""
    y = lambda t: side * t
    K.bx((x0 + 0.05, y(IN - 0.055), FLOOR_Z + 0.52), (x0 + 0.05 + 0.44, y(IN), FLOOR_Z + 1.32), SEAT, 0.02)
    for z in (FLOOR_Z + 0.86, FLOOR_Z + 0.52):
        a, b = x0 + 0.55, x1 - 0.06
        K.tube([(a, y(IN), z), (a, y(IN - 0.055), z), (a + 0.02, y(IN - 0.075), z), (b - 0.02, y(IN - 0.075), z), (b, y(IN - 0.055), z), (b, y(IN), z)], 0.0145, STEEL, 10)
        for x in (a, b):
            K.lathe([(0.0145, 0), (0.032, 0), (0.032, 0.004), (0.0145, 0.010), (0.0145, 0)], STEEL, (x, y(IN), z), (0, -side, 0), 14)
    K.bx((x0 + 0.02, y(0.52), FLOOR_Z - 0.01), (x1 - 0.02, y(IN - 0.06), FLOOR_Z + 0.0012), BRICK, 0.0008)
    K.bx((x0 + 0.05, y(0.55), FLOOR_Z - 0.01), (x1 - 0.05, y(IN - 0.09), FLOOR_Z + 0.0018), FLOOR, 0.0004)


# ------------------------------------------------------------ roof and underframe
def roof(K, x0, x1, n):
    f = body(1)
    s0 = s_at(ZW)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        K.skin(f, (a, b), (s0, 2 * S_MID - s0), ROOF, outward, du=1.2, dv=0.090, fold=0.012)
    for s in (-1, 1):   # rain gutter
        K.prism(np.array([(W - 0.004, ZW - 0.004), (W + 0.012, ZW - 0.001), (W + 0.013, ZW + 0.016), (W + 0.009, ZW + 0.016), (W + 0.008, ZW + 0.004), (W - 0.004, ZW + 0.004)]) * [[s, 1]], "x", x0, x1, PEARL, c=0)


def cooler(K, x):
    """Air-conditioning casing on the roof: a pressed lid, louvred sides and two fan grilles."""
    m = K.mark()
    loops = [path3(rrect(-1.35 + d, 1.35 - d, -0.86 + d, 0.86 - d, 0.16, 5), "z", z) for d, z in ((0.0, 3.31), (0.0, 3.555), (0.012, 3.590), (0.045, 3.606), (0.07, 3.609))]
    K.loft(loops, ROOF, caps=True)
    K.many([((a, s * 0.853, 3.45 + 0.022 * j), (a + 0.34, s * 0.866, 3.462 + 0.022 * j)) for a in (-1.12, -0.72, 0.38, 0.78) for s in (-1, 1) for j in range(4)], UNDER, 0)
    for a in (-0.62, 0.62):
        K.lathe([(0.30, 0.0), (0.34, 0.0), (0.34, 0.020), (0.325, 0.030), (0.30, 0.030), (0.30, 0.0)], ROOF, (a, 0, 3.607), sides=18)
        K.lathe([(0, 0.004), (0.31, 0.004), (0.31, 0.0), (0, 0.0)], UNDER, (a, 0, 3.606), sides=18)
        K.many([((a - math.sqrt(max(0, 0.092 - y * y)), y - 0.004, 3.618), (a + math.sqrt(max(0, 0.092 - y * y)), y + 0.004, 3.630)) for y in np.linspace(-0.26, 0.26, 9)], UNDER, 0)
    K.move(m, at(x))


def underframe(K, x0, x1):
    """Solebars, cross members and the equipment cases between the bogies."""
    K.bx((x0, -1.335, 0.955), (x1, 1.335, 0.985), UNDER, 0.003)
    for s in (-1, 1):
        K.prism(np.array([(1.245, 0.865), (1.330, 0.865), (1.330, 0.880), (1.262, 0.880), (1.262, 0.945), (1.330, 0.945), (1.330, 0.960), (1.245, 0.960)]) * [[s, 1]], "x", x0, x1, UNDER, c=0.003)
    K.many([((x - 0.05, -1.25, 0.86), (x + 0.05, 1.25, 0.956)) for x in np.arange(-9.0, min(x1, 9.1), 1.5)], UNDER, 0)
    cases = [(-4.35, -2.75, -1.24, -0.20, 0.34), (-4.35, -3.05, 0.22, 1.24, 0.42), (-2.45, -0.55, -1.24, 0.10, 0.36), (-2.75, -0.95, 0.40, 1.24, 0.38), (-0.25, 1.35, -1.24, -0.25, 0.42), (1.75, 4.30, -1.24, -0.15, 0.34), (2.90, 4.30, 0.24, 1.24, 0.40)]
    for a, b, c, d, z in cases:
        K.bx((a, c, z), (b, d, 0.868), UNDER, 0.012)
        face = c if abs(c) > abs(d) else d
        s = math.copysign(1, face)
        n = max(1, round((b - a) / 0.65))
        for k in range(n):
            u0, u1 = a + (b - a) * k / n + 0.03, a + (b - a) * (k + 1) / n - 0.03
            K.bx((u0, face - s * 0.004, z + 0.05), (u1, face + s * 0.010, 0.82), UNDER, 0.004)
            K.cyl((u0 + 0.05, face, 0.79), (u0 + 0.05, face + s * 0.022, 0.79), 0.012, STEEL, 6, 0)
            K.cyl((u1 - 0.05, face, 0.79), (u1 - 0.05, face + s * 0.022, 0.79), 0.012, STEEL, 6, 0)
            if k % 2:
                K.many([((u0 + 0.08, face + s * 0.008, z + 0.10 + 0.035 * j), (u1 - 0.08, face + s * 0.017, z + 0.118 + 0.035 * j)) for j in range(7)], UNDER, 0)
    for y, r in ((0.62, 0.15), (0.98, 0.15)):   # air reservoirs
        K.lathe([(0, 0), (r * 0.6, 0.012), (r * 0.92, 0.05), (r, 0.10), (r, 1.10), (r * 0.92, 1.15), (r * 0.6, 1.188), (0, 1.2)], UNDER, (1.45, y, 0.68), (1, 0, 0), 20)
        for x in (1.70, 2.40):
            K.bx((x - 0.02, y - r - 0.006, 0.67), (x + 0.02, y + r + 0.006, 0.958), UNDER, 0.004)
    for y, z in ((1.19, 0.835), (1.16, 0.80), (-1.19, 0.835)):
        K.tube([(max(x0, -9.2), y, z), (-4.5, y, z), (-4.4, y * 0.985, z + 0.01), (4.4, y * 0.985, z + 0.01), (4.5, y, z), (min(x1, 9.2), y, z)], 0.014, UNDER, 6)


# ------------------------------------------------------------ the shared coach
def coach(K, G, front):
    """Everything both cars share. front: the +X end is left open for the driving cab."""
    ins = spans(front)
    top = XM if front else END
    inner_end = BULKHEAD - 0.02 if front else END - 0.05
    for side in (-1, 1):
        for i, (a, b) in enumerate(ins):
            last = i == len(ins) - 1
            hole = None
            if 0 < i < 4:
                x0, x1 = (a + b) / 2 - 1.0, (a + b) / 2 + 1.0
            elif not (last and front):
                x0, x1 = (a + 0.17, a + 0.65) if i == 0 else (b - 0.65, b - 0.17)
            else:
                x0 = None
            if x0 is not None:
                hole = rrect(x0, x1, WIN_LO, WIN_HI, 0.09, 4)
            wall(K, side, a, b, 1.112, DOOR_TOP, PEARL, hole, du=0.65, dv=0.40, hole_fold=0.012)
            cut = window(K, G, side, x0, x1) if x0 is not None else None
            la, lb = max(a, -END + 0.045), min(b, inner_end + 0.004)
            lining(K, side, la, lb, FLOOR_Z + 0.004, LIN_TOP, cut)
        seams = [-END, -4.875, 0.0, 4.875, top]
        for a, b in zip(seams, seams[1:]):
            wall(K, side, a, b, Z0, 1.112, BRICK, du=0.4)
            wall(K, side, a, b, DOOR_TOP, ZW, CREAM, du=0.4)
        for d in DOORS:
            doorway(K, side, d)
            for s in (-1, 1):
                if not (front and d == DOORS[-1] and s > 0):   # there the cab wall stands
                    draught_screen(K, G, d + s * SCREEN, side)
        # benches: seven places between doors, two at the ends
        for i, (a, b) in enumerate(ins):
            if 0 < i < 4:
                bench(K, side, (a + b) / 2 - 3.5 * SEAT_PITCH, 7, (0,) if i == 1 else (6,) if i == 3 else ())
            elif i == 0:
                bench(K, side, b - 0.10 - 2 * SEAT_PITCH, 2, (0, 1))
            elif not front:
                if side < 0:
                    wheelchair_place(K, side, a + 0.10, b - 0.10)
                else:
                    bench(K, side, a + 0.10, 2, (0, 1))
        flank(K, side, ins, front)
        # blank number plate and a data plate outside
        K.bx((-0.62, side * (W - 0.002), 1.62), (-0.18, side * (W + 0.0035), 1.74), SIGN, 0.001)
        K.bx((4.02, side * (W - 0.002), 1.63), (4.20, side * (W + 0.003), 1.72), SIGN, 0.001)
    for d in DOORS:
        pole(K, d, 0.0, z1=3.204)
    saloon_rails(K, -9.30, inner_end - 0.06)
    n = 7 if front else 8
    ceiling(K, -END + 0.052, inner_end, n)
    floor(K, -END + 0.03, XM + 0.60 if front else END - 0.03)
    wear(K, inner_end)
    end_wall(K, G, -END, -1)
    if not front:
        end_wall(K, G, END, 1)
    roof(K, -END, top, 4)
    for x in (-4.2, 4.2):
        cooler(K, x)
    underframe(K, -END, top)


RIBS = (1.215, 1.300, 1.385, 1.470)


def flank(K, side, ins, front):
    """What breaks up the painted side: four pressed ribs that stiffen the sheet below the windows, the weld between two sheets, a dark
    destination window over the middle pane, a small release hatch beside each door and the lifting pads on the sill."""
    y = lambda t: side * (W + t)
    f = body(side)
    for i, (a, b) in enumerate(ins):
        x0, x1 = a + 0.075, b - (0.075 if not (front and i == len(ins) - 1) else 0.03)
        X = np.linspace(x0, x1, max(2, round((x1 - x0) / 0.5) + 1))
        for z in RIBS:
            w = np.full(len(X), 1.0)
            rows = [(-0.017, -0.0008), (-0.010, 0.0030), (0.0, 0.0050), (0.010, 0.0030), (0.017, -0.0008)]
            P = []
            for dz, h in rows:
                q = f(X, np.full(len(X), z + dz - Z0))
                q[:, 1] += side * h * w
                q[[0, -1], 1] = side * (W - 0.0025)      # the rib runs out into the sheet
                P.append(q)
            K.grid(P, PEARL, (0, side, 0))
        if 0 < i < 4:
            c = (a + b) / 2
            K.prism(rrect(c - 0.52, c + 0.52, 2.888, 3.004, 0.018, 3), "y", y(-0.003), y(0.0030), MASK, c=0.0015)
            K.bx((c - 0.485, y(0.0022), 2.908), (c + 0.485, y(0.0037), 2.984), SIGN, 0.0006)
    for d in DOORS:
        x = d - 0.79 * side      # hatch: a red-rimmed flap with a pull and a hinge
        if front and abs(x) > XM - 0.1:
            continue
        K.prism(rrect(x - 0.055, x + 0.055, 1.70, 1.84, 0.012, 3), "y", y(-0.003), y(0.0028), BRICK, c=0)
        K.prism(rrect(x - 0.045, x + 0.045, 1.71, 1.83, 0.008, 3), "y", y(0.0020), y(0.0044), PEARL, c=0.0010)
        K.bx((x - 0.016, y(0.0038), 1.722), (x + 0.016, y(0.0056), 1.738), MASK, 0)
        K.bx((x - 0.030, y(0.0038), 1.821), (x + 0.030, y(0.0062), 1.829), STEEL, 0)
    for x in (-5.0, 5.0):
        K.bx((x - 0.11, y(-0.003), 0.995), (x + 0.11, y(0.0040), 1.075), PRIORITY, 0.0015)
        K.bx((x - 0.085, y(0.002), 1.008), (x + 0.085, y(0.0052), 1.062), UNDER, 0.001)


def parts(p, front, glass):
    K, G = Kit(p), Kit(p)
    coach(K, G, front)
    if front:
        import kit_metro_b
        kit_metro_b.cab(K, G)
    finish(G if glass else K)


@piece("kit.metro.car_middle", pivot="rail level, middle of the car", floor_cm=113, coupled_cm=1950, door_x_cm=[-731.25, -243.75, 243.75, 731.25], door_clear_cm=[130, 190],
       leaf_y_cm=131.2, bogie_x_cm=[-630, 630])
def _(p):
    parts(p, False, False)


@piece("kit.metro.car_middle_glass", pivot="as kit.metro.car_middle", see_through=True)
def _(p):
    parts(p, False, True)


@piece("kit.metro.car_end", pivot="rail level, middle of the car; the cab faces +X", floor_cm=113, coupled_cm=1950, door_x_cm=[-731.25, -243.75, 243.75, 731.25], door_clear_cm=[130, 190],
       leaf_y_cm=131.2, bogie_x_cm=[-630, 630])
def _(p):
    parts(p, True, False)


@piece("kit.metro.car_end_glass", pivot="as kit.metro.car_end", see_through=True)
def _(p):
    parts(p, True, True)


def sockets(x=0.0, flip=False, open_=0.0):
    """[(piece, (x, y, z), yaw)] of the loose parts of one car whose middle is at x on the rail. open_ 0..1 moves the doors."""
    out = [("kit.metro.bogie", (x + s * BOGIE_X, 0, 0), 0) for s in (-1, 1)]
    for d in DOORS:
        for side in (-1, 1):
            yaw = 0 if side < 0 else 180
            for name, a in (("r", 1), ("l", -1)):
                out.append((f"kit.metro.door_leaf_{name}", (x + d + (a if side < 0 else -a) * DOOR_TRAVEL * open_, side * LEAF_Y, FLOOR_Z), yaw))
    return out
