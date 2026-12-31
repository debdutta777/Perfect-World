"""Metro car, second file: the driving end with its cab, the door leaves, the bogie and the gangway.

All sizes here are ESTIMATED except the wheel gauge (1.676 m, SOURCED). The front is an original design: a black glass mask with a middle
door for walking out in an emergency, a raked screen each side of it, and a brick-red wave that rises from the sill line."""
import math

import numpy as np

from kit_metro import BULKHEAD, IN, S_MID, W, XM, Z0, ZW, ripple, s_at, section
from kit_metro_lib import (AMBER, BRICK, CREAM, FLOOR, FLIP_X, FLIP_Y, GLASS, LIGHT, LINING, MASK, PEARL, PRIORITY, ROOF, RUBBER, SCUFF, SEAT, SIGN, STEEL,
                           UNDER, Kit, arc, at, bead, fillet, finish, grow, path3, ring, rrect, turn, unit)
from pwkit import piece

HEAD, TAIL, DUST = "metro_lamp_head", "metro_lamp_tail", "metro_brake_dust"
XF, BOW, RF = 9.725, 0.10, 0.40


# ------------------------------------------------------------ the shape of the nose
def _plan():
    """Half plan of the front by its own length, from the middle of the front to the flat side at XM."""
    yc = W - RF
    y = np.linspace(0, yc, 40)
    front = np.stack([XF - BOW * (y / yc) ** 2, y], 1)
    tilt = math.degrees(math.atan2(2 * BOW, yc))
    c = (front[-1][0] - RF * math.cos(math.radians(tilt)), yc - RF * math.sin(math.radians(tilt)) * 0)
    bend = arc(c[0], c[1], RF, tilt, 90, 40)
    bend[:, 1] = np.interp(np.linspace(0, 1, 41), [0, 1], [0, 0]) + bend[:, 1] - (bend[0, 1] - yc) * np.linspace(1, 0, 41)
    p = np.concatenate([front, bend[1:], [[XM, W]]])
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return run, p


_Q, _P = _plan()
LQ = float(_Q[-1])                       # length from the middle of the front back to XM
Q_SIDE = float(_Q[-2])                   # where the corner has become the flat side
DEEP = XF - XM


def nose(q, s):
    q, s = np.asarray(q, float), np.asarray(s, float)
    y, z = section(np.minimum(s, S_MID))
    rho = y / W
    a = np.abs(q)
    px, py = np.interp(a, _Q, _P[:, 0]), np.interp(a, _Q, _P[:, 1])
    t = np.clip((px - XM) / DEEP, 0, 1)
    w = t * t * (3 - 2 * t)
    rake = 0.30 * np.clip((z - 1.88) / 1.25, 0, 1.4) ** 1.2 + 0.10 * np.clip((1.40 - z) / 0.42, 0, 1) ** 2
    x = XM + (px - XM) * rho * (1 - rake * w / DEEP)
    return np.stack([x, np.sign(q) * (py * rho + ripple(px + 3, z) * np.clip(a / 0.5, 0, 1)), z], 1)


def out(P):
    return P - np.stack([np.full(len(P), XM - 0.2), np.zeros(len(P)), np.full(len(P), 2.1)], 1)


def wave(q):
    """The painted wave: sill height at the side, a swell toward the corner, highest at the middle."""
    t = np.clip(np.abs(q) / LQ, 0, 1)
    return 1.112 + 0.44 * (0.5 + 0.5 * np.cos(math.pi * t)) ** 1.15 + 0.045 * np.sin(math.pi * t) * np.sin(3 * math.pi * t + 0.4)


def between(lo, hi):
    """The nose surface with its height measured from curve lo (0) to curve hi (1)."""
    return lambda q, t: nose(q, lo(q) + (hi(q) - lo(q)) * t - Z0)


def on(loop, lift=0.0):
    """A loop drawn in (q, z) carried onto the nose; returns points and outward normals."""
    q, s = loop[:, 0], loop[:, 1] - Z0
    P, e = nose(q, s), 1e-3
    n = unit(np.cross(nose(q + e, s) - nose(q - e, s), nose(q, s + e) - nose(q, s - e)))
    n = n * np.where(np.sum(n * out(P), 1) < 0, -1, 1)[:, None]
    return P + n * lift, n


def panel(K, q0, q1, z0, z1, mat, hole=None, **kw):
    kw = {**dict(du=0.14, dv=0.16, fold=0.014, hole_fold=0.010), **kw}
    K.skin(nose, (q0, q1), (z0 - Z0, z1 - Z0), mat, out, None if hole is None else hole - np.array([[0, Z0]]), **kw)


def glazed(K, G, q0, q1, z0, z1, hole, mat, r=0.06):
    """A panel with one window: gasket outside, pane, moulded reveal and the inner lining of the cab."""
    H = lambda d: np.concatenate([c for c in [rrect(hole[0] - d, hole[1] + d, hole[2] - d, hole[3] + d, r + d, 5)]])

    def fine(d):   # straight runs need points of their own on a curved surface
        h, o, base = H(d), [], H(0.0)
        for a, b, c0, c1 in zip(h, np.roll(h, -1, 0), base, np.roll(base, -1, 0)):
            n = max(1, int(np.linalg.norm(c1 - c0) / 0.12))   # the same count for every d, so that loops can be joined
            o += [a + (b - a) * k / n for k in range(n)]
        return np.array(o)
    panel(K, q0, q1, z0, z1, mat, H(0))
    P, n = on(fine(-0.003))
    K.sweep(P, bead(0.024, 0.006, 2), RUBBER, n, closed=True)
    G.skin(nose, (hole[0] - 0.012, hole[1] + 0.012), (hole[2] - 0.012 - Z0, hole[3] + 0.012 - Z0), GLASS, out, du=0.14, dv=0.2, lift=-0.0095, thick=0.006)
    c = on(np.array([[(hole[0] + hole[1]) / 2, (hole[2] + hole[3]) / 2]]), -0.04)[0][0]
    K.loft([on(fine(d), -t)[0] for d, t in ((0.010, 0.0160), (-0.034, 0.0160), (-0.034, 0.0180))], MASK, ("off", c))      # the border baked on the glass
    K.loft([on(fine(d), -t)[0] for d, t in ((0.0, 0.0182), (-0.034, 0.0182))], MASK, ("to", c))      # and its back, seen from the cab
    K.loft([on(fine(d), -t)[0] for d, t in ((-0.022, 0.0170), (-0.004, 0.030), (0.010, 0.062))], LINING, ("to", c))
    K.skin(nose, (q0, q1), (z0 - Z0, z1 - Z0), LINING, lambda P: -out(P), H(0.012) - np.array([[0, Z0]]), du=0.15, dv=0.40, lift=0.060, fold=0.0, hole_fold=0.004, gap=-0.0035)


# ------------------------------------------------------------ outside of the driving end
def front(K, G):
    d, top = 0.355, 3.03
    mask = 1.24
    glazed(K, G, -d, d, 1.90, top, (-0.265, 0.265, 2.02, 2.80), MASK)
    for s in (-1, 1):
        a, b = sorted((s * d, s * mask))
        c0, c1 = sorted((s * (d + 0.075), s * (mask - 0.085)))
        glazed(K, G, a, b, 1.90, top, (c0, c1, 2.00, 2.80), MASK)
        flank = Q_SIDE - 0.02        # the round corner is one plain panel, the flat flank carries the side window
        a, b = sorted((s * mask, s * flank))
        panel(K, a, b, 1.90, top, PEARL, du=0.06, dv=0.12)
        K.skin(nose, (a, b), (1.90 - Z0, top - Z0), LINING, lambda P: -out(P), du=0.10, dv=0.25, lift=0.060, fold=0.0, gap=-0.0035)
        a, b = sorted((s * flank, s * LQ))
        c0, c1 = sorted((s * (LQ - 0.40), s * (LQ - 0.07)))
        glazed(K, G, a, b, 1.90, top, (c0, c1, 2.06, 2.80), PEARL)
    flat = lambda z: (lambda q: np.full(np.shape(q), z))
    cuts = [-LQ, -d, d, LQ]
    for a, b in zip(cuts, cuts[1:]):
        K.skin(between(flat(Z0), wave), (a, b), (0, 1), BRICK, out, du=0.09, dv=0.34, fold=0.014, gap=0.0008, r=0.0018)
        K.skin(between(wave, flat(1.90)), (a, b), (0, 1), PEARL, out, du=0.09, dv=0.34, fold=0.014, gap=0.0008, r=0.0018)
        panel(K, a, b, top, ZW, CREAM, du=0.09)
    K.skin(nose, (-LQ, LQ), (s_at(ZW), S_MID - 0.02), ROOF, out, du=0.14, dv=0.105, fold=0.0)
    q = np.linspace(-LQ, LQ, 61)
    P, n = on(np.stack([q, np.full(61, ZW - 0.002)], 1))
    K.sweep(P, [(-0.006, -0.004), (0.004, -0.004), (0.006, 0.012), (-0.014, 0.013), (-0.014, 0.009), (-0.006, 0.008)], PEARL, n)
    # the middle door: rubber seal down both sides and across, hinges, a grab rail each side
    for s in (-1, 1):
        z = np.linspace(1.03, 3.02, 34)
        P, n = on(np.stack([np.full(34, s * d), z], 1))
        K.sweep(P, bead(0.020, 0.007, 2), RUBBER, n)
        P, n = on(np.array([[s * 0.475, 1.26], [s * 0.475, 1.30], [s * 0.475, 1.55], [s * 0.475, 1.80], [s * 0.475, 1.84]]))
        P = P + n * np.array([[0.0], [0.050], [0.055], [0.050], [0.0]])
        K.tube(P, 0.0115, STEEL, 10)
        for k in (0, 4):
            K.lathe([(0, 0), (0.024, 0), (0.024, 0.004), (0.014, 0.009), (0, 0.009)], STEEL, P[k], n[k], 14)
    for z in (1.18, 1.72):
        P, n = on(np.array([[-d - 0.02, z]]))
        K.lathe([(0, -0.045), (0.013, -0.045), (0.015, -0.040), (0.015, 0.040), (0.013, 0.045), (0, 0.045)], STEEL, P[0] + n[0] * 0.010, (0, 0, 1), 12)
    P, n = on(np.stack([np.linspace(-d, d, 9), np.full(9, 1.03)], 1))
    K.sweep(P, bead(0.018, 0.006, 2), RUBBER, n)
    # destination and train number: blank faces behind a thin rim
    for q0, q1, z0, z1 in ((-0.235, 0.235, 2.875, 2.985), (0.62, 1.02, 2.885, 2.985)):
        panel(K, q0, q1, z0, z1, SIGN, lift=0.0030, fold=0.004, du=0.12)
    panel(K, -0.24, 0.24, 1.30, 1.40, SIGN, lift=0.0030, fold=0.004, du=0.12)
    # lamps: one dark lens a side that wraps round the corner; two white lamps and a red bar in it
    for s in (-1, 1):
        a, b = sorted((s * 0.60, s * 1.30))
        panel(K, a, b, 1.655, 1.845, MASK, lift=0.0075, fold=0.012, r=0.005, du=0.07, dv=0.07)
        for q0 in (0.70, 0.86):
            P, n = on(np.array([[s * q0, 1.752]]), 0.0075)
            K.lathe([(0.054, -0.002), (0.064, -0.002), (0.066, 0.004), (0.062, 0.008), (0.055, 0.005), (0.054, -0.002)], STEEL, P[0], n[0], 20)
            K.lathe([(0, 0.0065), (0.024, 0.006), (0.044, 0.0035), (0.054, 0.0005)], HEAD, P[0], n[0], 20)
        a, b = sorted((s * 0.965, s * 1.25))
        panel(K, a, b, 1.725, 1.782, TAIL, lift=0.0105, fold=0.004, r=0.002, du=0.05)
    # wipers parked on the two outer screens
    for s in (-1, 1):
        foot, tip = np.array([s * 0.80, 1.945]), np.array([s * 0.53, 2.50])
        P, n = on(np.array([foot, foot + (tip - foot) * 0.35, foot + (tip - foot) * 0.7, tip]))
        K.lathe([(0, -0.004), (0.020, -0.004), (0.020, 0.012), (0.012, 0.024), (0, 0.024)], MASK, P[0], n[0], 14)
        K.tube(P + n * np.array([[0.018], [0.030], [0.026], [0.012]]), 0.0055, MASK, 7)
        B, m = on(np.stack([np.linspace(tip[0] - 0.012, tip[0] + 0.012, 8), np.linspace(2.18, 2.74, 8)], 1))
        K.sweep(B, [(-0.002, -0.003), (0.002, -0.003), (0.006, 0.006), (0.006, 0.011), (-0.006, 0.011), (-0.006, 0.006)], RUBBER, m)
    # beam, coupler, hoses and the deflector below
    q = np.linspace(-LQ, LQ, 49)
    plan = on(np.stack([q, np.full(49, 1.0)], 1))[0][:, :2]
    plan = np.concatenate([(plan - [XM, 0]) * [0.93, 0.955] + [XM, 0], [[XM - 0.02, W * 0.955], [XM - 0.02, -W * 0.955]]])
    K.prism(plan, "z", 0.80, 0.986, UNDER, c=0.010)
    lip = on(np.stack([q, np.full(49, 1.0)], 1), -0.006)[0][:, :2]
    K.prism(np.concatenate([lip, [[XM - 0.02, W - 0.006], [XM - 0.02, -W + 0.006]]]), "z", 0.9815, 0.990, UNDER, c=0)      # closes the skirt from below
    for z in (0.835, 0.885, 0.935):
        w = plan[6:-8:2]
        K.sweep(path3(w, "z", z), bead(0.020, 0.016, 2), UNDER, np.concatenate([unit(w - [XM, 0]), np.zeros((len(w), 1))], 1))
    K.cyl((9.10, 0, 0.72), (9.52, 0, 0.72), 0.070, UNDER, 18)
    K.loft([path3(rrect(-h, h, 0.72 - v, 0.72 + v, 0.04, 4), "x", x) for x, h, v in ((9.50, 0.10, 0.10), (9.56, 0.165, 0.145), (9.70, 0.170, 0.150), (9.715, 0.160, 0.140))], UNDER, caps=True)
    K.lathe([(0, 0.0), (0.080, 0.0), (0.085, 0.005), (0.070, 0.026), (0.030, 0.036), (0, 0.036)], STEEL, (9.712, -0.070, 0.72), (1, 0, 0), 22)
    K.lathe([(0.055, 0.0), (0.082, 0.0), (0.084, 0.006), (0.060, 0.006), (0.055, 0.0)], STEEL, (9.712, 0.085, 0.72), (1, 0, 0), 22)
    K.lathe([(0, 0.0045), (0.058, 0.0045), (0.058, 0.0), (0, 0.0)], RUBBER, (9.712, 0.085, 0.72), (1, 0, 0), 22)
    for y in (-0.36, -0.28, 0.30):
        K.tube([(9.36, y, 0.80), (9.47, y * 1.04, 0.74), (9.50, y * 1.10, 0.62), (9.47, y * 1.16, 0.53), (9.40, y * 1.2, 0.52)], 0.017, RUBBER, 8)
        K.cyl((9.40, y * 1.2, 0.52), (9.33, y * 1.22, 0.535), 0.022, STEEL, 10)
    K.prism(fillet([(9.42, -0.55), (9.46, 0.0), (9.42, 0.55), (9.18, 1.02), (9.15, 1.02), (9.38, 0.55), (9.42, 0.0), (9.38, -0.55), (9.15, -1.02), (9.18, -1.02)][::-1], 0.01), "z", 0.17, 0.42, UNDER, c=0.006)
    for y in (-0.62, 0.62):
        K.bx((9.02, y - 0.035, 0.25), (9.36, y + 0.035, 0.31), UNDER, 0.005)
        K.bx((9.012, y - 0.040, 0.244), (9.094, y + 0.040, 0.82), UNDER, 0.005)
    # chips along the lower edge, where ballast and shoes reach it
    for _ in range(34):
        q0, z = K.rng.uniform(-1.3, 1.3), 0.99 + K.rng.exponential(0.035)
        P, n = on(np.array([[q0, min(z, 1.2)]]), 0.0006)
        u = unit(np.cross((0, 0, 1.0), n[0]))
        K.film(P[0], u, np.cross(n[0], u), K.rng.uniform(0.002, 0.007), K.rng.uniform(0.0015, 0.004), UNDER, 7, 0.4)


# ------------------------------------------------------------ inside of the cab
def cab(K, G):
    front(K, G)
    x0 = BULKHEAD + 0.02
    # bulkhead with its door and a dark window beside it
    half = [(IN, 3.06), (1.05, 3.155), (0.80, 3.205), (0.30, 3.225)]
    shape = np.array([(-IN, 1.131), (IN, 1.131)] + half + [(-y, z) for y, z in half[::-1]])
    door, pane = rrect(-0.33, 0.33, 1.150, 3.00, 0.03, 3), rrect(0.50, 1.04, 2.02, 2.78, 0.05, 4)
    K.prism(shape, "x", BULKHEAD - 0.02, x0, LINING, [door, pane], c=0.002)
    K.prism(rrect(-0.326, 0.326, 1.154, 2.996, 0.028, 3), "x", BULKHEAD - 0.012, x0 - 0.008, LINING, [rrect(-0.20, 0.20, 2.05, 2.78, 0.05, 4)], c=0.003)
    for lo, hi, r in (((-0.20, 2.05), (0.20, 2.78), 0.05), ((0.50, 2.02), (1.04, 2.78), 0.05)):
        q = rrect(lo[0], hi[0], lo[1], hi[1], r, 4)
        K.prism(inner(q, -0.002), "x", BULKHEAD - 0.004, BULKHEAD + 0.002, MASK, c=0.001)
        for s, x in ((-1, BULKHEAD - (0.012 if lo[0] < 0 else 0.02)), (1, x0 - (0.008 if lo[0] < 0 else 0.0))):
            K.sweep(path3(q, "x", x), bead(0.020, 0.005, 2), RUBBER, (s, 0, 0), closed=True)
    K.tube([(BULKHEAD - 0.012, -0.265, 2.10), (BULKHEAD - 0.055, -0.265, 2.10), (BULKHEAD - 0.055, -0.265, 2.34), (BULKHEAD - 0.012, -0.265, 2.34)], 0.009, STEEL, 8)
    K.many([((BULKHEAD - 0.030, 0.318, z), (BULKHEAD - 0.010, 0.340, z + 0.09)) for z in (1.35, 2.05, 2.75)], STEEL, 0.003)
    K.bx((BULKHEAD - 0.050, -0.37, 3.066), (BULKHEAD - 0.018, 0.37, 3.170), MASK, 0.006)
    K.bx((BULKHEAD - 0.0525, -0.35, 3.080), (BULKHEAD - 0.0495, 0.35, 3.156), SIGN, 0.0008)
    K.bx((BULKHEAD - 0.0225, -1.06, 1.95), (BULKHEAD - 0.019, -0.50, 2.70), SIGN, 0.0008)
    K.sweep([(BULKHEAD - 0.020, a, b) for a, b in ((-1.066, 1.944), (-0.494, 1.944), (-0.494, 2.706), (-1.066, 2.706))], bead(0.014, 0.005, 2, -0.001), STEEL, (-1, 0, 0), closed=True)
    # lining of the cab walls below the glass, ceiling and lamp
    for s in (-1, 1):
        a, b = sorted((s * 0.0, s * LQ))
        K.skin(nose, (a, b), (1.11 - Z0, 1.90 - Z0), LINING, lambda P: -out(P), du=0.10, dv=0.4, lift=0.060, fold=0.0, gap=-0.0035)
        P, n = on(np.stack([np.linspace(a, b, 15), np.full(15, 1.90)], 1), -0.059)      # belt moulding over the joint of the two linings
        K.sweep(P, bead(0.026, 0.004, 2), LINING, -n)
        # pocket of the last passenger door: its open leaf stands behind this casing
        K.bx((x0 - 0.001, s * 1.260, 1.131), (8.68, s * 1.287, 3.032), LINING, 0.004)
        K.bx((8.655, s * 1.280, 1.131), (8.68, s * (W - 0.058), 3.032), LINING, 0.004)
        a = 0.045
        K.skin(lambda x, z, s=s: np.stack([x, np.full(len(x), s * (W - 0.060)), z], 1), (8.657, XM), (1.13, 3.04), LINING, lambda P, s=s: np.array([[0, -s, 0.0]]) * np.ones((len(P), 1)), du=0.8, dv=0.9, fold=0.0, gap=-0.0035)
    # the floor follows the nose behind the lining
    q = np.linspace(-LQ, LQ, 41)
    edge = on(np.stack([q, np.full(41, 1.125)], 1), -0.055)[0][:, :2]
    edge = edge[edge[:, 0] > XM + 0.58]
    K.prism(np.concatenate([edge, [[XM + 0.59, edge[-1, 1]], [XM + 0.59, edge[0, 1]]]]), "z", 1.092, 1.1302, FLOOR, c=0)
    edge = on(np.stack([np.linspace(-LQ, LQ, 41), np.full(41, 3.024)], 1), -0.052)[0][:, :2]      # it reaches into the wall lining all round
    K.prism(np.concatenate([edge, [[x0, edge[-1, 1]], [x0, edge[0, 1]]]]), "z", 3.018, 3.040, LINING, c=0)
    for s in (-1, 1):      # post over the joint between the door casing and the front lining
        K.bx((8.662, s * 1.283, 1.131), (8.800, s * 1.304, 3.022), LINING, 0.004)
    K.prism(rrect(8.30, 8.90, -0.09, 0.09, 0.03, 4), "z", 3.002, 3.022, LIGHT, c=0.005)
    # desk: a moulded console with a raised hood, two dark screens, keys, a brake and power handle and a gooseneck microphone
    side = fillet([(8.99, 1.131), (8.99, 1.42, 0.05), (8.80, 1.80, 0.03), (8.80, 1.885, 0.02), (9.06, 1.915, 0.03), (9.16, 2.060, 0.04), (9.245, 2.045, 0.03), (9.46, 1.90, 0.02), (9.46, 1.131)], 0.0, 5)
    for y0, y1 in ((-1.10, -0.40), (0.40, 1.10)):
        K.prism(side * [[1, 1]], "y", y0, y1, LINING, c=0.010)
    K.prism(side[:, :] * [[1, 1]] - [[0, 0]], "y", -0.398, -0.392, MASK, c=0.001)
    K.prism(side[:, :], "y", 0.392, 0.398, MASK, c=0.001)
    for y in (-0.94, -0.64):
        m = K.mark()
        K.bx((-0.012, -0.125, -0.085), (0.010, 0.125, 0.085), MASK, 0.004)
        K.bx((-0.0135, -0.112, -0.070), (-0.011, 0.112, 0.070), "metro_screen", 0.0005)
        K.move(m, at(9.106, y, 1.992) @ turn("y", -34.6 + 0))
    K.many([((8.86 + 0.035 * i, -0.62 + 0.035 * j, 1.893 + 0.004 * i), (8.884 + 0.035 * i, -0.596 + 0.035 * j, 1.905 + 0.004 * i)) for i in range(3) for j in range(4)], MASK, 0.003)
    K.many([((8.86, -0.80 + 0.045 * j, 1.893), (8.89, -0.770 + 0.045 * j, 1.909)) for j in range(3)], AMBER, 0.004)
    K.bx((8.84, -0.965, 1.885), (9.00, -0.915, 1.902), MASK, 0.004)
    K.cyl((8.91, -0.94, 1.89), (8.90, -0.94, 1.985), 0.009, STEEL, 10)
    K.lathe([(0, 0), (0.022, 0.004), (0.028, 0.02), (0.024, 0.04), (0, 0.046)], MASK, (8.90, -0.94, 1.975), sides=16)
    K.tube([(9.02, -0.47, 1.90), (9.00, -0.47, 2.02), (8.96, -0.48, 2.09), (8.90, -0.49, 2.11)], 0.006, MASK, 7)
    K.lathe([(0, 0), (0.012, 0.002), (0.014, 0.035), (0, 0.04)], MASK, (8.905, -0.489, 2.109), (-1, -0.1, 0.2), 10)
    cab_fittings(K, x0)
    # driver's seat on a pillar
    y = -0.74
    K.lathe([(0, 0), (0.17, 0), (0.17, 0.012), (0.06, 0.03), (0.05, 0.06), (0.05, 0.36), (0, 0.36)], UNDER, (8.42, y, 1.131), sides=18)
    K.loft([path3(rrect(8.42 - a, 8.42 + a, y - a, y + a, 0.07, 4), "z", 1.131 + z) for a, z in ((0.19, 0.350), (0.225, 0.365), (0.228, 0.420), (0.20, 0.445))], SEAT, caps=True)
    m = K.mark()
    K.loft([path3(rrect(-a, a, 0.0 + (0.23 - a), 0.56 - (0.23 - a), 0.08, 4), "x", x) for a, x in ((0.20, -0.030), (0.222, -0.018), (0.222, 0.030), (0.18, 0.045))], SEAT, caps=True)
    K.move(m, at(8.22, y, 1.62) @ turn("y", -9))
    K.bx((8.19, y - 0.03, 1.49), (8.24, y + 0.03, 1.72), UNDER, 0.006)


def cab_fittings(K, x0):
    """What a driver's place is full of: a dark instrument face, gauges, switch rows, pedals, a breaker cupboard behind the seat, blinds over
    the screens, the latch of the emergency door, a vent and an extinguisher. No words; the dials have ticks only."""
    dark = RUBBER
    for y in (-0.75, 0.75):      # it lies on the sloping top, under keys and handles
        m = K.mark()
        K.prism(rrect(-0.108, 0.108, -0.325, 0.325, 0.012, 3), "z", -0.003, 0.0022, dark, c=0.001)
        K.move(m, at(8.94, y, 1.9012) @ turn("y", -6.58))
    M = lambda y, z=0.0, x=9.106: at(x, y, 1.992) @ turn("y", -34.6) @ at(0, 0, z)
    for y in (-0.455, 0.52, 0.66):       # round pressure gauges on the slope of the console
        m = K.mark()
        K.lathe([(0, 0.004), (0.036, 0.004), (0.036, 0.0), (0, 0.0)], SIGN, (0, 0, 0), (-1, 0, 0), 18)
        K.lathe([(0.036, -0.002), (0.045, -0.002), (0.045, 0.010), (0.040, 0.013), (0.036, 0.010), (0.036, -0.002)], MASK, (0, 0, 0), (-1, 0, 0), 18)
        for k in range(5):
            q = K.mark()
            K.bx((-0.0052, -0.0010, 0.024), (-0.0038, 0.0010, 0.032), MASK, 0)
            K.move(q, turn("x", -120 + 60 * k))
        q = K.mark()
        K.bx((-0.0062, -0.0014, -0.008), (-0.0050, 0.0014, 0.028), BRICK, 0)
        K.move(q, turn("x", -70 + 60 * (y > 0)))
        K.move(m, M(y))
    m = K.mark()      # the assistant's side: a radio with a handset
    K.bx((-0.014, -0.075, -0.055), (0.010, 0.075, 0.055), MASK, 0.004)
    K.many([((-0.0165, -0.060 + 0.024 * i, -0.040 + 0.020 * j), (-0.0135, -0.044 + 0.024 * i, -0.028 + 0.020 * j)) for i in range(3) for j in range(4)], LINING, 0)
    K.bx((-0.016, 0.020, -0.042), (-0.013, 0.064, 0.042), "metro_screen", 0)
    K.move(m, M(0.90))
    for j in range(7):      # toggles along the front of the desk
        y = 0.50 + 0.075 * j
        K.cyl((8.88, y, 1.890), (8.88, y, 1.899), 0.012, STEEL, 8, 0)
        K.cyl((8.88, y, 1.897), (8.868, y, 1.922), 0.0042, STEEL, 6, 0)
    K.many([((8.95, 0.50 + 0.05 * j, 1.898), (8.98, 0.53 + 0.05 * j, 1.913)) for j in range(10)], LINING, 0)
    K.lathe([(0, 0), (0.034, 0), (0.034, 0.010), (0.014, 0.014), (0.014, 0.024), (0.026, 0.030), (0.028, 0.040), (0.020, 0.048), (0, 0.050)], BRICK, (8.965, -0.86, 1.903), sides=16)      # emergency stop
    # console front: a door with a lock and a kick strip, and the two pedals under it
    for y in (-0.75, 0.75):
        K.bx((8.9865, y - 0.30, 1.21), (8.9925, y + 0.30, 1.42), LINING, 0.002)
        K.bx((8.983, y - 0.33, 1.131), (8.992, y + 0.33, 1.20), "metro_scuff", 0.002)
        K.cyl((8.990, y + 0.24, 1.37), (8.982, y + 0.24, 1.37), 0.009, STEEL, 10, 0)
    for y in (-0.86, -0.70):
        m = K.mark()
        K.bx((-0.055, -0.045, 0.0), (0.055, 0.045, 0.012), RUBBER, 0.003)
        K.many([((-0.045 + 0.018 * i, -0.040, 0.011), (-0.037 + 0.018 * i, 0.040, 0.0150)) for i in range(6)], STEEL, 0)
        K.move(m, at(8.90, y, 1.165) @ turn("y", -22))
        K.bx((8.89, y - 0.012, 1.129), (8.93, y + 0.012, 1.172), UNDER, 0)
    # breaker cupboard on the bulkhead behind the driver, a coat hook, papers in a wire pocket on the other side
    K.bx((x0 - 0.002, -1.20, 1.42), (x0 + 0.030, -0.46, 2.86), LINING, 0.006)
    K.bx((x0 + 0.028, -1.17, 1.98), (x0 + 0.036, -0.49, 2.83), LINING, 0.004)
    K.bx((x0 + 0.0345, -1.10, 2.36), (x0 + 0.0375, -0.56, 2.74), dark, 0.001)
    K.many([((x0 + 0.036, -1.075 + 0.0425 * i, z), (x0 + 0.050, -1.045 + 0.0425 * i, z + 0.075)) for i in range(12) for z in (2.61, 2.42)], MASK, 0)
    K.many([((x0 + 0.049, -1.068 + 0.0425 * i, z + (0.035 if (i * 7 + int(z * 100)) % 11 else 0.012)), (x0 + 0.060, -1.052 + 0.0425 * i, z + (0.060 if (i * 7 + int(z * 100)) % 11 else 0.036))) for i in range(12) for z in (2.61, 2.42)], LINING, 0)
    K.many([((x0 + 0.034, -1.06 + 0.13 * i, 2.08), (x0 + 0.040, -0.96 + 0.13 * i, 2.26)) for i in range(4)], SIGN, 0.001)
    K.many([((x0 + 0.0285, -1.05, 1.52 + 0.030 * j), (x0 + 0.0325, -0.61, 1.532 + 0.030 * j)) for j in range(11)], MASK, 0)      # its vent
    K.many([((x0 + 0.029, -1.178, z), (x0 + 0.040, -1.158, z + 0.06)) for z in (2.05, 2.70)], STEEL, 0.002)
    K.cyl((x0 + 0.034, -0.52, 2.30), (x0 + 0.044, -0.52, 2.30), 0.012, STEEL, 12)
    K.tube([(x0 - 0.002, 0.42, 2.62), (x0 + 0.045, 0.42, 2.61), (x0 + 0.060, 0.42, 2.64)], 0.005, STEEL, 6)
    e = (x0 + 0.090, 1.10)
    K.lathe([(0, 0.0), (0.052, 0.0), (0.057, 0.010), (0.057, 0.30), (0.046, 0.335), (0.020, 0.355), (0.017, 0.370), (0, 0.370)], BRICK, (*e, 1.40), sides=18)
    K.lathe([(0, 0), (0.016, 0), (0.016, 0.040), (0, 0.040)], MASK, (*e, 1.768), sides=10)
    K.many([((e[0] - 0.010, e[1] - 0.075, z), (e[0] + 0.010, e[1] + 0.018, z + 0.008)) for z in (1.800, 1.818)] + [((e[0] - 0.007, e[1] - 0.010, 1.806), (e[0] + 0.007, e[1] + 0.010, 1.820))], MASK, 0.002)
    K.many([((x0 - 0.001, e[1] - 0.018, z), (e[0] - 0.050, e[1] + 0.018, z + 0.020)) for z in (1.46, 1.66)] + [((x0 - 0.001, e[1] - 0.045, 1.388), (e[0] + 0.045, e[1] + 0.045, 1.400))], STEEL, 0.002)
    # rolled blinds above the two screens, on their brackets; a vent and a hand grip in the ceiling
    for s in (-1, 1):
        q = on(np.array([[s * 0.45, 2.925], [s * 1.10, 2.925]]), -0.095)[0]
        K.tube(q, 0.019, dark, 10)
        for p in q:
            K.bx(p - [0.004, 0.006, 0.024], p + [0.042, 0.006, 0.024], STEEL, 0.001)
        d = unit(q[1] - q[0]); a, b = q[0] + d * 0.03, q[1] - d * 0.03
        w = np.array([-0.016, 0, 0])
        K.shell(np.stack([a + w, b + w, b + w - [0, 0, 0.10], a + w - [0, 0, 0.10]]), [[0, 1, 2, 3]], dark, None, (-1.0, 0, 0))
        K.shell(np.stack([a + w, b + w, b + w - [0, 0, 0.10], a + w - [0, 0, 0.10]]) + [0.001, 0, 0], [[0, 1, 2, 3]], dark, None, (1.0, 0, 0))
        K.tube(np.stack([a + w - [0, 0, 0.102], b + w - [0, 0, 0.102]]), 0.006, STEEL, 7)
    K.prism(rrect(8.42, 8.78, 0.42, 0.78, 0.02, 3), "z", 3.006, 3.022, LINING, c=0.004)
    K.many([((8.45, 0.455 + 0.036 * j, 3.0035), (8.75, 0.470 + 0.036 * j, 3.008)) for j in range(9)], MASK, 0)
    # emergency door in the middle of the front: frame, a red lever behind a guard, a folded ramp under the pane
    c = on(np.array([[0.0, 1.50], [0.17, 1.74]]), -0.066)[0]
    K.bx(c[0] - [0.022, 0.27, 0.26], c[0] + [0.020, 0.27, 0.26], LINING, 0.008)
    K.many([(c[0] + [-0.026, -0.23, -0.20 + 0.10 * j], c[0] + [-0.020, 0.23, -0.175 + 0.10 * j]) for j in range(5)], STEEL, 0.001)
    K.bx(c[1] - [0.022, 0.050, 0.030], c[1] + [0.012, 0.050, 0.030], STEEL, 0.004)
    K.tube([c[1] + [-0.020, 0.03, 0.0], c[1] + [-0.052, 0.03, 0.0], c[1] + [-0.052, -0.10, 0.0]], 0.008, BRICK, 8)


def inner(q, d):
    from kit_metro_lib import inset
    return inset(q, -d)


# ------------------------------------------------------------ door leaves
def leaf(K, right):
    """0.70 x 1.95 m. Built for the right-hand leaf: closing edge at x = 0, leaf along +X, outside toward -Y."""
    lo, hi, t = -0.012, 1.938, 0.016
    hole = rrect(0.165, 0.565, 0.80, 1.70, 0.075, 6)
    for s, mat in ((-1, BRICK), (1, STEEL)):
        K.skin(lambda x, z, s=s: np.stack([x, s * (t + 0.0006 * np.sin(5 * x + 1) * np.sin(2.6 * z)), z], 1), (0.021, 0.70), (lo, hi), mat, lambda P, s=s: np.array([[0, s, 0.0]]) * np.ones((len(P), 1)), hole, du=0.2, dv=0.28, fold=0.0125, r=0.003)
        q = rrect(0.168, 0.562, 0.803, 1.697, 0.072, 6)
        K.sweep(path3(q, "y", s * t), bead(0.022, 0.0045, 2), RUBBER, (0, s, 0), closed=True)
    K.prism(rrect(0.024, 0.697, lo + 0.003, hi - 0.003, 0.002, 1), "y", -0.012, 0.012, MASK, [hole], c=0)
    K.prism(inner(hole, 0.006), "y", -0.0035, 0.0035, GLASS, c=0.001)
    # closing edge: a tongue on one leaf, a groove in the other
    if right:
        nose_ = [(0.024, -0.0155), (0.005, -0.0155), (0.001, -0.012), (0.0005, -0.007), (-0.007, -0.004), (-0.007, 0.004), (0.0005, 0.007), (0.001, 0.012), (0.005, 0.0155), (0.024, 0.0155)]
    else:
        nose_ = [(0.024, -0.0155), (0.005, -0.0155), (0.001, -0.012), (0.0005, -0.0075), (0.0085, -0.0045), (0.0085, 0.0045), (0.0005, 0.0075), (0.001, 0.012), (0.005, 0.0155), (0.024, 0.0155)]
    K.prism(np.array(nose_), "z", lo, hi, RUBBER, c=0.001)
    # guide shoes in the sill groove, a kick plate inside, a round warning disc without words
    K.many([((0.08, -0.007, -0.026), (0.22, 0.007, 0.004)), ((0.50, -0.007, -0.026), (0.64, 0.007, 0.004))], STEEL, 0.002)
    K.prism(rrect(0.05, 0.67, 0.03, 0.26, 0.008, 3), "y", t - 0.001, t + 0.0016, STEEL, c=0.0008)
    K.many([((x - 0.004, t + 0.001, z - 0.004), (x + 0.004, t + 0.0032, z + 0.004)) for x in (0.07, 0.36, 0.65) for z in (0.045, 0.245)], STEEL, 0.0012)
    K.lathe([(0, 0.0014), (0.043, 0.0012), (0.045, 0.0), (0, 0.0)], PRIORITY, (0.10, t - 0.0003, 1.32), (0, 1, 0), 28)
    K.lathe([(0, 0.0020), (0.032, 0.0019), (0.033, 0.001), (0, 0.001)], MASK, (0.10, t - 0.0003, 1.32), (0, 1, 0), 24)
    # wear: scuffs from shoes low down, paint gone along the closing edge at hand height
    for _ in range(16):
        s = K.rng.choice([-1, 1])
        K.scratch((K.rng.uniform(0.08, 0.62), s * (t + (0.0026 if s > 0 else 0.0012)), K.rng.uniform(0.04, 0.24)), (1, 0, K.rng.uniform(-0.3, 0.3)), (0, 0, -s), K.rng.uniform(0.02, 0.09), K.rng.uniform(0.0008, 0.002), SCUFF)
    for _ in range(12):
        K.film((0.0255 + K.rng.exponential(0.002), -t - 0.0008, K.rng.normal(1.15, 0.28)), (1, 0, 0), (0, 0, 1), K.rng.uniform(0.0008, 0.0022), K.rng.uniform(0.002, 0.010), UNDER, 8, 0.4)
    if not right:
        K.move(0, FLIP_X)


@piece("kit.metro.door_leaf_r", pivot="floor level on the closing edge; leaf along +X, outside toward -Y", slide_cm=66, see_through=True)
def _(p):
    K = Kit(p)
    leaf(K, True)
    finish(K)


@piece("kit.metro.door_leaf_l", pivot="floor level on the closing edge; leaf along -X, outside toward -Y", slide_cm=-66, see_through=True)
def _(p):
    K = Kit(p)
    leaf(K, False)
    finish(K)


# ------------------------------------------------------------ bogie
AXLE, R = 1.10, 0.43


def wheelset(K):
    for s in (-1, 1):
        y = (0, s, 0)
        K.lathe([(0.095, 0.812), (0.35, 0.812), (0.375, 0.801), (0.450, 0.800), (0.458, 0.806), (0.459, 0.818), (0.447, 0.829), (0.4335, 0.840), (R, 0.862), (0.4265, 0.925), (0.420, 0.931), (0.385, 0.931), (0.368, 0.918), (0.345, 0.886),
                 (0.185, 0.868), (0.165, 0.880), (0.160, 0.945), (0.095, 0.948), (0.095, 0.812)], DUST, (0, 0, R), y, 40)
        K.lathe([(0.4345, 0.8405), (0.4312, 0.862), (0.4280, 0.920), (0.4262, 0.920), (0.429, 0.862), (0.432, 0.8405), (0.4345, 0.8405)], STEEL, (0, 0, R), y, 40)
        K.lathe([(0, 0.93), (0.088, 0.93), (0.088, 1.04), (0, 1.04)], DUST, (0, 0, R), y, 16)
    K.cyl((0, -0.83, R), (0, 0.83, R), 0.088, DUST, 18)
    K.lathe([(0, -0.10), (0.15, -0.10), (0.255, -0.08), (0.265, -0.05), (0.265, 0.05), (0.255, 0.08), (0.15, 0.10), (0, 0.10)], UNDER, (0, 0.36, R), (0, 1, 0), 24)


@piece("kit.metro.bogie", pivot="rail level, middle; axles along Y", wheelbase_cm=220, wheel_diameter_cm=86, gauge_cm=167.6)
def _(p):
    K = Kit(p)
    wheelset(K)
    K.spread(0, [at(-AXLE), at(AXLE)])
    prof = fillet([(-1.44, 0.63), (-1.36, 0.60), (-0.86, 0.585), (-0.52, 0.45), (0.52, 0.45), (0.86, 0.585), (1.36, 0.60), (1.44, 0.63), (1.44, 0.755), (0.80, 0.765), (0.50, 0.675), (-0.50, 0.675), (-0.80, 0.765), (-1.44, 0.755)], 0.06, 4)
    m = K.mark()
    K.prism(prof, "y", 1.010, 1.170, UNDER, c=0.008)
    K.prism(fillet([(-1.30, 0.625), (-0.84, 0.615), (-0.50, 0.485), (0.50, 0.485), (0.84, 0.615), (1.30, 0.625), (1.30, 0.735), (0.80, 0.740), (0.52, 0.65), (-0.52, 0.65), (-0.80, 0.740), (-1.30, 0.735)], 0.04, 3), "y", 1.168, 1.176, DUST, c=0.002)
    for x in (-AXLE, AXLE):
        K.prism(fillet([(x - 0.155, 0.30), (x + 0.155, 0.30), (x + 0.185, 0.50), (x + 0.10, 0.585), (x - 0.10, 0.585), (x - 0.185, 0.50)], 0.04, 4), "y", 0.985, 1.195, DUST, c=0.008)
        K.lathe([(0, 1.215), (0.095, 1.215), (0.110, 1.208), (0.112, 1.190), (0, 1.190)], UNDER, (x, 0, R), (0, 1, 0), 24)
        for k in range(6):
            a = math.pi * (k / 3 + 1 / 6)
            K.cyl((x + 0.088 * math.cos(a), 1.212, R + 0.088 * math.sin(a)), (x + 0.088 * math.cos(a), 1.225, R + 0.088 * math.sin(a)), 0.011, STEEL, 6, 0)
        for s in (-1, 1):   # stacked rubber and steel springs between box and frame
            for j in range(5):
                K.bx((x + s * 0.235 - 0.05, 1.03, 0.455 + 0.028 * j), (x + s * 0.235 + 0.05, 1.15, 0.4835 + 0.028 * j), RUBBER if j % 2 else UNDER, 0.003)
            K.bx((x + s * 0.235 - 0.055, 1.025, 0.583), (x + s * 0.235 + 0.055, 1.155, 0.640), UNDER, 0.004)      # spring seat under the frame
            K.bx((x + s * 0.215 - 0.065, 1.02, 0.425), (x + s * 0.215 + 0.065, 1.16, 0.457), DUST, 0.006)
    K.lathe([(0, 0.0), (0.25, 0.0), (0.25, 0.03), (0.17, 0.05), (0.17, 0.075), (0.225, 0.10), (0.252, 0.145), (0.245, 0.19), (0.21, 0.215), (0.24, 0.222), (0.24, 0.245), (0, 0.245)], RUBBER, (0, 1.02, 0.672), sides=28)
    K.lathe([(0, 0), (0.262, 0), (0.262, 0.024), (0, 0.024)], UNDER, (0, 1.02, 0.668), sides=28)
    K.lathe([(0, 0), (0.262, 0), (0.262, 0.040), (0, 0.040)], UNDER, (0, 1.02, 0.916), sides=28)
    # brake: cylinder, lever and shoe at each wheel
    for x, s in ((-AXLE, 1), (AXLE, -1)):
        K.cyl((x + s * 0.62, 0.87, 0.60), (x + s * 0.50, 0.87, 0.52), 0.075, UNDER, 14)
        K.bx((x + s * 0.440, 0.84, 0.33), (x + s * 0.495, 0.915, 0.60), DUST, 0.008)
        K.bx((x + s * 0.485, 0.86, 0.36), (x + s * 0.53, 0.90, 0.80), UNDER, 0.005)
        K.bx((x + s * 0.488, 0.88, 0.60), (x + s * 0.527, 1.02, 0.65), UNDER, 0.004)      # its hanger on the frame
    # damper, pipe run
    K.cyl((-0.62, 1.215, 0.70), (-0.24, 1.215, 0.90), 0.030, UNDER, 12)
    K.cyl((-0.26, 1.215, 0.89), (-0.06, 1.215, 0.995 - 0.05), 0.018, STEEL, 10)
    K.tube([(-1.30, 0.99, 0.775), (-0.80, 0.99, 0.785), (-0.50, 0.99, 0.695), (0.50, 0.99, 0.695), (0.80, 0.99, 0.785), (1.30, 0.99, 0.775)], 0.011, STEEL, 7)
    # current collector: insulated beam, arm and the worn shoe that slides under the live rail's cover
    K.bx((-0.72, 1.200, 0.300), (0.72, 1.245, 0.375), "metro_insulator", 0.006)
    K.many([((x - 0.03, 1.165, 0.285), (x + 0.03, 1.205, 0.53)) for x in (-0.46, 0.46)], UNDER, 0.004)
    K.bx((-0.10, 1.243, 0.285), (0.10, 1.285, 0.385), UNDER, 0.006)
    K.bx((-0.045, 1.28, 0.262), (0.045, 1.35, 0.288), UNDER, 0.004)
    K.bx((-0.095, 1.335, 0.252), (0.095, 1.415, 0.274), STEEL, 0.005)
    K.again(m, FLIP_Y)
    K.many([((x - 0.09, -1.02, 0.47), (x + 0.09, 1.02, 0.66)) for x in (-0.27, 0.27)], UNDER, 0.012)
    K.bx((-0.20, -0.16, 0.42), (0.20, 0.16, 0.80), UNDER, 0.012)
    K.lathe([(0, 0), (0.12, 0), (0.10, 0.155), (0, 0.155)], UNDER, (0, 0, 0.80), sides=18)
    for s in (-1, 1):   # traction motors
        K.lathe([(0, 0), (0.17, 0), (0.205, 0.02), (0.205, 0.62), (0.17, 0.64), (0, 0.64)], UNDER, (s * 0.64, -0.42, 0.47), (0, 1, 0), 20)
        K.many([((s * 0.64 - 0.19, -0.36 + 0.06 * j, 0.655), (s * 0.64 + 0.19, -0.345 + 0.06 * j, 0.69)) for j in range(9)], UNDER, 0.002)
        K.many([((s * 0.34, y - 0.04, 0.50), (s * 0.50, y + 0.04, 0.60)) for y in (-0.30, 0.10)], UNDER, 0.006)      # nose brackets on the cross beam
        K.cyl((s * 0.64, 0.20, 0.47), (s * 0.64, 0.30, 0.47), 0.05, STEEL, 12)
        K.tube([(s * 0.52, -0.3, 0.68), (s * 0.40, -0.35, 0.80), (s * 0.15, -0.40, 0.90), (0, -0.42, 0.955)], 0.020, RUBBER, 8)
    finish(K)


# ------------------------------------------------------------ gangway
@piece("kit.metro.gangway", pivot="rail level, on the joint between two cars (x = 975 cm from each car's middle)", clear_cm=[100, 186])
def _(p):
    K = Kit(p)
    loops_o, loops_i = [], []
    n = 10
    for k in range(n + 1):
        x = -0.272 + 0.544 * k / n
        o = 0.048 if k % 2 else 0.0
        loops_o.append(path3(rrect(-0.655 - o, 0.655 + o, 0.985 - o, 3.105 + o, 0.10 + o, 4), "x", x))
        loops_i.append(path3(rrect(-0.632 - o, 0.632 + o, 1.008 - o, 3.082 + o, 0.08 + o, 4), "x", x))
    K.loft(loops_o, "metro_bellows", ("off", (0, 0, 2.0)))
    K.loft(loops_i, "metro_bellows", ("to", (0, 0, 2.0)))
    for s in (-1, 1):
        K.prism(rrect(-0.70, 0.70, 0.94, 3.15, 0.12, 5), "x", s * 0.268, s * 0.299, UNDER, [rrect(-0.60, 0.60, 1.04, 3.05, 0.07, 5)], c=0.004)
        # sliding inner panels, one pair riding inside the other
        g = 0.008 if s > 0 else 0.0
        for y in (-1, 1):
            K.bx((s * 0.335, y * (0.528 - g), 1.150), (-s * 0.060, y * (0.534 - g), 2.985 - g), LINING, 0.002)
        K.bx((s * 0.335, -0.534, 2.985 - g), (-s * 0.060, 0.534, 2.991 - g), LINING, 0.002)
        K.sweep(path3([(-0.527 + g, 1.155), (-0.527 + g, 2.979 - g), (0.527 - g, 2.979 - g), (0.527 - g, 1.155)], "x", -s * 0.058), bead(0.012, 0.004, 2), RUBBER, (-s, 0, 0))
        z = 1.1335 + (0.0055 if s > 0 else 0)
        K.prism(fillet([(s * 0.375, -0.49), (s * 0.375, 0.49), (-s * 0.055, 0.49, 0.05), (-s * 0.055, -0.49, 0.05)], 0.004, 5), "z", z, z + 0.0055, STEEL, c=0.002)
        K.many([((s * 0.355 - 0.0 * i, -0.47 + 0.047 * i, z + 0.005), (s * (0.01 if s > 0 else 0.10), -0.455 + 0.047 * i, z + 0.0075)) for i in range(20)], STEEL, 0.001)
        for y in (-1, 1):
            K.tube([(s * 0.300, y * 0.505, 1.95), (s * 0.300, y * 0.470, 1.95), (s * 0.300, y * 0.470, 2.35), (s * 0.300, y * 0.505, 2.35)], 0.0125, STEEL, 9)
            K.many([((s * 0.300 - 0.022, y * 0.505, z0 - 0.022), (s * 0.300 + 0.022, y * 0.527, z0 + 0.022)) for z0 in (1.95, 2.35)], STEEL, 0.003)
    # draw bar and the cables that hang beside it
    K.lathe([(0, -0.36), (0.075, -0.36), (0.075, -0.20), (0.055, -0.19), (0.055, -0.09), (0.095, -0.085), (0.095, 0.085), (0.055, 0.09), (0.055, 0.19), (0.075, 0.20), (0.075, 0.36), (0, 0.36)], UNDER, (0, 0, 0.72), (1, 0, 0), 20)
    for k in range(6):
        a = math.pi * k / 3
        K.cyl((-0.10, 0.078 * math.cos(a), 0.72 + 0.078 * math.sin(a)), (0.10, 0.078 * math.cos(a), 0.72 + 0.078 * math.sin(a)), 0.010, STEEL, 6, 0)
    for y, drop, r in ((-0.52, 0.24, 0.022), (-0.44, 0.20, 0.022), (-0.35, 0.26, 0.016), (0.40, 0.22, 0.022), (0.50, 0.25, 0.018)):
        K.tube([(x, y, 0.84 - drop * (1 - (x / 0.36) ** 2) ** 0.8) for x in np.linspace(-0.36, 0.36, 13)], r, RUBBER, 8)
        for s in (-1, 1):
            K.bx((s * 0.35 - 0.02, y - 0.035, 0.80), (s * 0.35 + 0.02, y + 0.035, 0.89), UNDER, 0.004)
    finish(K)
