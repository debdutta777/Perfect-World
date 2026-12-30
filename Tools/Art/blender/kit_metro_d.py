"""Metro station, second file: stairs, escalator, fare gates, benches, hanging signs, walls and a hall bay.

ESTIMATED throughout, from sections 6.1 and 9.2 of Docs/SCHOOL_AND_TRANSPORT_3D.md: stairs 2.4 m wide, escalator step 1.0 m, gate lanes
0.55 and 0.95 m clear, bench 2.4 m, board 2.0 x 0.5 m, hall 3.4 m clear, 6.0 m from platform to hall.

Stairs and escalator climb toward +Y from a pivot at the foot, on the centre line; the first riser of a stair stands at y = 0. Gates let
people walk along Y; a lane's pivot is on the floor in the middle of the clear lane. Wall pieces stand on y = 0 and look toward -Y."""
import math

import numpy as np

from kit_metro_c import (CEILING, CLEAR, COLUMN_R, CONCRETE, GLAZE, GRANITE, TACTILE, TERRAZZO, TILE, ceiling_planks, column, fitting, slabs)
from kit_metro_lib import (AMBER, BRICK, FLIP_X, FLIP_Y, GLASS, LIGHT, LINING, MASK, PRIORITY, RUBBER, SEAT, SIGN, STEEL, UNDER, Kit, arc, at, bead, dense, fillet, finish, grow,
                           inset, path3, ring, rrect, turn, unit)
from pwkit import piece

RISER, GOING, STEPS, STAIR_W = 0.15, 0.30, 20, 2.4
SLOPE = math.degrees(math.atan2(RISER, GOING))


# ------------------------------------------------------------ stairs
def rail_bracket(K, p, side):
    x, y, z = p
    K.tube([(x, y, z), (x - side * 0.045, y, z - 0.012), (x - side * 0.055, y, z + 0.035)], 0.007, STEEL, 7)
    K.lathe([(0, 0), (0.028, 0), (0.028, 0.004), (0.010, 0.008), (0, 0.008)], STEEL, p, (-side, 0, 0), 14)


@piece("kit.metro.stair_flight", pivot="foot, centre line, first riser at y = 0; climbs toward +Y", rise_cm=300, run_cm=570, clear_width_cm=240, steps=STEPS)
def _(p):
    """Twenty granite steps between two tiled parapets, a double handrail each side."""
    K = Kit(p)
    w, run = STAIR_W / 2, GOING * (STEPS - 1)
    for i in range(STEPS):
        y, z = GOING * i, RISER * (i + 1)
        deep = GOING + 0.022 if i < STEPS - 1 else 0.30
        # tread: a slab whose front edge is worn a little hollow where people walk
        X = np.linspace(-w, w, 25)
        hollow = 0.0035 * (np.exp(-((X - 0.55) / 0.30) ** 2) + np.exp(-((X + 0.55) / 0.30) ** 2)) * K.rng.uniform(0.6, 1.2)
        prof = [(-0.020, -0.034), (-0.020, -0.010), (-0.0165, -0.003), (-0.009, 0.0), (0.06, 0.0), (deep - 0.022, 0.0), (deep - 0.022, -0.034)]
        if i == STEPS - 1:      # only the nosing: the floor above, or the landing, is the last tread
            prof, hollow = prof[:4] + [(-0.0008, 0.0), (-0.0008, -0.034)], hollow * 0
        rings = [[(x, y + a, z + b - (h if b > -0.02 and a < 0.05 else h * 0.5 if b > -0.02 and a < 0.1 else 0)) for a, b in prof] for x, h in zip(X, hollow)]
        K.loft(rings, GRANITE, caps=True)
        last = 0.004 * (i == STEPS - 1)      # it stands in front of the edge of the floor above
        K.bx((-w, y - last, z - RISER - 0.001), (w, y + 0.02 - 5 * last, z - 0.033), GRANITE, 0)
        K.many([((-w + 0.03, y + 0.022 + 0.020 * j, z - 0.002), (w - 0.03, y + 0.032 + 0.020 * j, z + 0.0014)) for j in range(3)], TACTILE if i in (0, STEPS - 1) else MASK, 0.0008)
    # soffit slab; its top runs under the back edges of the treads, whose undersides lie at y / 2 - 0.034
    K.prism(np.array([(0.0, -0.001), (0.36, -0.001), (run + 0.30, 2.80), (run + 0.30, 2.962), (run + 0.012, 2.962), (run + 0.012, 2.812), (0.080, 0.0)]), "x", -w - 0.0, w + 0.0, CONCRETE, c=0)
    for s in (-1, 1):
        x0, x1 = s * w, s * (w + 0.14)
        lift = 0.92
        out = [(-0.12, 0.0), (0.38, 0.0), (run + 0.30, 2.78), (run + 0.30, 3.0 + lift), (run, 3.0 + lift), (0.0, lift + 0.15), (-0.12, lift + 0.15)]
        K.prism(np.array(out), "x", x0 + s * 0.004, x1 - s * 0.004, "metro_grout", c=0)
        # tiles on both faces follow the slope
        L = math.hypot(run, run * RISER / GOING)
        d, u = np.array([0, GOING, RISER]) / math.hypot(GOING, RISER), np.array([0, 0, 1.0])
        for face, sg in ((x0, -s), (x1, s)):
            n = round(L / 0.30)
            for k in range(n):
                a, b = L * k / n, L * (k + 1) / n
                for j in range(5):
                    z0, z1 = 0.165 + 0.178 * j, 0.165 + 0.178 * (j + 1)
                    A, B = d * (a + 0.0012), d * (b - 0.0012)
                    q = np.array([A + u * (z0 + 0.0012), B + u * (z0 + 0.0012), B + u * (z1 - 0.0012), A + u * (z1 - 0.0012)])
                    q[:, 0] = face + sg * (0.0035 + K.rng.uniform(0, 0.0006))
                    r = q.copy(); r[:, 0] = face - sg * 0.002
                    K.loft([r, q * 1.0], GLAZE[4] if j == 4 else GLAZE[0], caps=True)
        for face, sg in ((x0, -s), (x1, s)):      # one upright row between the end plate and the first sloping tiles
            zz = [0.005, 0.165] + [0.165 + 0.178 * j for j in range(1, 6)]
            for j in range(6):
                K.bx((face - sg * 0.002, -0.1035, zz[j] + 0.0012), (face + sg * 0.0038, -0.0012, zz[j + 1] - 0.0012), GLAZE[4] if j == 5 else GLAZE[0], 0.001)
        cap = np.array([(-0.135, lift + 0.15), (0.0, lift + 0.15), (run, 3.0 + lift), (run + 0.30, 3.0 + lift)])
        K.sweep([(s * (w + 0.07), a, b + 0.018) for a, b in cap], fillet([(-0.086, -0.018), (0.086, -0.018), (0.086, 0.018), (-0.086, 0.018)], 0.008, 2), GRANITE)
        K.bx((min(x0, x1) - 0.004, -0.124, 0.0), (max(x0, x1) + 0.004, -0.105, lift + 0.15), STEEL, 0.003)
        for h, r in ((0.70, 0.021), (0.46, 0.019)):
            x = s * (w - 0.062)
            K.tube([(x, -0.25, h + 0.03), (x, -0.17, h + 0.03), (x, 0.0, h + 0.15), (x, run, h + 3.0), (x, run + 0.14, h + 3.03), (x, run + 0.27, h + 3.03)], r, STEEL, 12)
            for k in range(6):
                y = 0.2 + (run - 0.4) * k / 5
                rail_bracket(K, (s * w, y, h + 0.15 + y * RISER / GOING - 0.045), s)
    finish(K)


@piece("kit.metro.landing", pivot="as a stair foot: its front edge at y = 0, top at z = 0", size_cm=[268, 150], use="between two flights: 300 cm up, 150 cm along")
def _(p):
    K = Kit(p)
    slabs(K, -1.2, 1.2, 0.0, 1.5, 4, 3, 0.0, GRANITE)
    K.bx((-1.337, 0.006, -0.196), (1.337, 1.497, -0.028), CONCRETE, 0.004)
    for s in (-1, 1):
        # the parapet of the flight below reaches 30 cm in, and that of the flight above starts 12 cm before the end
        K.bx((s * 1.2045, 0.302, -0.03), (s * 1.3355, 1.386, 0.92), "metro_grout", 0)
        for face, sg in ((1.2, -1), (1.34, 1)):
            K.many([((s * (face - sg * 0.002), 0.275 * k + 0.0012, 0.005 + 0.183 * j + 0.0012), (s * (face + sg * 0.004), 0.275 * (k + 1) - 0.0012, 0.005 + 0.183 * (j + 1) - 0.0012)) for k in range(5) for j in range(5)], GLAZE[0], 0.0012)
        K.prism(rrect(s * 1.27 - 0.086, s * 1.27 + 0.086, 0.92, 0.956, 0.008, 2), "y", 0.301, 1.376, GRANITE, c=0.002)
        for h, r in ((0.70, 0.021), (0.46, 0.019)):
            K.cyl((s * 1.138, 0.268, h + 0.03), (s * 1.138, 1.252, h + 0.03), r, STEEL, 12)      # butts against the rails of both flights
            for y in (0.27, 1.25):
                K.cyl((s * 1.138, y - 0.022, h + 0.03), (s * 1.138, y + 0.022, h + 0.03), r + 0.0018, STEEL, 12)
            rail_bracket(K, (s * 1.2, 0.75, h - 0.015), s)
    finish(K)


# ------------------------------------------------------------ escalator
RISE, FLAT, STEP_D, STEP_H, ESC_W = 6.0, 2.45, 0.400, 0.400 * math.tan(math.radians(30)), 1.0
BEND = 1.6                    # radius of the step track where it bends


def _track(offset=0.0, rise=RISE, flat=FLAT):
    """The line the step noses follow: level, 30 degrees, level; offset moves it square to itself."""
    a = math.radians(30)
    t = BEND * math.tan(a / 2)
    y1 = flat
    y2 = y1 + rise / math.tan(a)
    pts = [np.array([0.0, 0.0])]
    for c, a0, a1 in (((y1 - t, BEND), 0, 30), ((y2 + t, rise - BEND), 30, 0)):
        for k in range(9):
            q = math.radians(a0 + (a1 - a0) * k / 8)
            pts.append(np.array([c[0] + BEND * math.sin(q), c[1] - BEND * math.cos(q)]) if a0 == 0 else np.array([c[0] - BEND * math.sin(q), c[1] + BEND * math.cos(q)]))
    pts.append(np.array([y2 + flat, rise]))
    P = np.array(pts)
    if offset:
        d = np.gradient(P, axis=0)
        n = unit(np.stack([-d[:, 1], d[:, 0]], 1))
        n[0] = n[-1] = (0, 1)
        P = P + n * offset
    return P


ESC_LEN = 2 * FLAT + RISE / math.tan(math.radians(30))


def escalator(K, G):
    T = _track()
    hgt = lambda y: np.interp(y, T[:, 0], T[:, 1])
    w = ESC_W / 2
    # steps: cast treads with cleats, curved cleated risers; level ones lie flush near the combs
    ribs = np.linspace(-w + 0.012, w - 0.012, 56)
    pattern = K.mark()
    K.many([((-w + 0.004, 0.009, -0.030), (w - 0.004, STEP_D - 0.002, -0.0105)), ((-w + 0.005, STEP_D - 0.003, -0.032), (w - 0.005, STEP_D + 0.056, -0.0135))], UNDER, 0)
    K.many([((x - 0.0026, 0.0045, -0.012), (x + 0.0026, STEP_D - 0.003, 0.0)) for x in ribs], "metro_step", 0)
    riser = [(0.010, -0.012), (0.016, -0.07), (0.030, -0.15), (0.052, -0.247), (0.062, -0.247), (0.040, -0.15), (0.026, -0.07), (0.022, -0.012)]
    K.prism(np.array(riser), "x", -w + 0.004, w - 0.004, UNDER, c=0)
    for x in ribs[::2]:
        K.many([((x - 0.0035, 0.0055, -0.075), (x + 0.0035, 0.018, -0.006)), ((x - 0.0035, 0.012, -0.150), (x + 0.0035, 0.032, -0.074)), ((x - 0.0035, 0.028, -0.232), (x + 0.0035, 0.050, -0.149))], "metro_step", 0)
    K.many([((s * (w - 0.004), 0.004, -0.010), (s * (w - 0.034), STEP_D - 0.004, 0.0009)) for s in (-1, 1)], TACTILE, 0.001)
    K.bx((-w + 0.0035, 0.0032, -0.010), (w - 0.0035, 0.030, 0.0016), TACTILE, 0.001)
    moves = []
    y = 1.0
    while y < ESC_LEN - 1.0 - 0.05:
        moves.append(at(0, y, float(hgt(y + 0.02)) - 0.0045))
        y += STEP_D
    K.spread(pattern, moves)
    # combs and floor plates at both ends
    for y0, y1, z, sg in ((0.0, 1.0, 0.0, 1), (ESC_LEN, ESC_LEN - 1.0, RISE, -1)):
        K.bx((-0.76, min(y0, y1 - sg * 0.02), z - 0.03), (0.76, max(y0, y1 - sg * 0.02), z + 0.004), "metro_step", 0.003)
        K.many([((-0.70 + 0.05 * i, min(y0 + sg * 0.05, y1 - sg * 0.24), z - 0.001), (-0.682 + 0.05 * i, max(y0 + sg * 0.05, y1 - sg * 0.24), z + 0.0056)) for i in range(29)], UNDER, 0)
        K.bx((-w, min(y1 - sg * 0.19, y1 - sg * 0.02), z - 0.012), (w, max(y1 - sg * 0.19, y1 - sg * 0.02), z + 0.0065), TACTILE, 0.003)
        K.many([((x + 0.0045, min(y1 - sg * 0.03, y1 + sg * 0.035), z - 0.010), (x + 0.0120, max(y1 - sg * 0.03, y1 + sg * 0.035), z + 0.0025)) for x in ribs[:-1]], TACTILE, 0)
    # one side: skirt, inner deck, glass, outer deck, cladding, hand rail
    m = K.mark()
    up3 = lambda P, x: np.stack([np.full(len(P), x), P[:, 0], P[:, 1]], 1)
    lo, hi = _track(-0.26), _track(0.30)
    ribbon_ = lambda a, b, x, mat, look: K.grid(np.stack([up3(a, x), up3(b, x)]), mat, look)
    ribbon_(lo, hi, w + 0.004, STEEL, (-1, 0, 0))
    K.sweep(up3(_track(0.055), w + 0.004), [(-0.010, -0.007), (0.0, -0.007), (0.0, 0.007), (-0.010, 0.007)], MASK, (0, 0, 1))      # brush guard base
    K.sweep(up3(_track(0.055), w - 0.013), [(-0.007, -0.005), (0.007, -0.002), (0.007, 0.002), (-0.007, 0.005)], RUBBER, (0, 0, 1))
    deck = [(-0.118, 0.0), (0.0, 0.028), (0.012, 0.028), (0.012, 0.018), (-0.112, -0.012)]
    K.sweep(up3(_track(0.30), w + 0.122), [(a, b) for a, b in deck], STEEL, (0, 0, 1))
    K.sweep(up3(_track(0.30), w + 0.150), [(-0.004, 0.018), (0.110, 0.022), (0.110, -0.05), (0.104, -0.05), (0.104, 0.012), (-0.004, 0.012)], STEEL, (0, 0, 1))
    K.sweep(up3(_track(0.30), w + 0.140), [(-0.012, 0.010), (0.012, 0.010), (0.012, 0.016), (-0.012, 0.016)], RUBBER, (0, 0, 1))      # packing under the glass
    ribbon_(_track(-0.52), _track(0.32), w + 0.258, "metro_cladding", (1, 0, 0))
    K.sweep(up3(_track(-0.52), w + 0.250), [(-0.012, -0.012), (0.012, -0.012), (0.012, 0.012), (-0.012, 0.012)], STEEL, (0, 0, 1))
    # hand rail: along the top, round both newels, and back down into the newel casings
    top = _track(0.965)
    r, half = 0.30, np.linspace(0, math.pi, 15)
    foot, head = np.array([0.10, 0.965 - r]), np.array([ESC_LEN - 0.10, RISE + 0.965 - r])
    low = [foot + (0.42, -0.42), foot + (0.24, -0.355)] + [foot + (-r * math.sin(t), r * math.cos(t)) for t in half[::-1]]
    high = [head + (r * math.sin(t), r * math.cos(t)) for t in half] + [head + (-0.24, -0.355), head + (-0.42, -0.42)]
    xg = w + 0.135
    Q = up3(np.concatenate([low, top[1:-1], high]), xg)
    aim = [(0, -0.3, -1.0), (0, -0.2, -1.0)] + [(0, -math.sin(t), math.cos(t)) for t in half[::-1]]
    outs = np.array(aim + [(0, 0, 1.0)] * (len(top) - 2) + [(0, -a[1], a[2]) for a in aim[::-1]], float)
    grip = [(-0.040, -0.004), (-0.036, -0.014), (-0.022, -0.016), (-0.022, -0.006), (0.022, -0.006), (0.022, -0.016), (0.036, -0.014), (0.040, -0.004), (0.036, 0.010), (0.022, 0.017), (-0.022, 0.017), (-0.036, 0.010)]
    K.sweep(Q, grip, RUBBER, outs)
    K.sweep(Q - outs * 0.012, [(-0.018, -0.022), (0.018, -0.022), (0.018, 0.006), (-0.018, 0.006)], STEEL, outs)
    # glass between the deck and the hand rail, in panels
    n = 9
    a, b = _track(0.325), _track(0.965 - 0.028)
    ys = np.linspace(0.42, ESC_LEN - 0.42, n + 1)
    ia, ib = (lambda y: np.interp(y, a[:, 0], a[:, 1])), (lambda y: np.interp(y, b[:, 0], b[:, 1]))
    for k in range(n):
        yy = np.linspace(ys[k] + 0.003, ys[k + 1] - 0.003, 10)
        shape = np.concatenate([np.stack([yy, ia(yy) - 0.02], 1), np.stack([yy, ib(yy)], 1)[::-1]])
        G.prism(shape, "x", xg - 0.005, xg + 0.005, GLASS, c=0.0012)
    for y0, z0, sg in ((0.10, 0.0, -1), (ESC_LEN - 0.10, RISE, 1)):     # half-round end panes
        c = (y0, z0 + 0.965 - r)
        q = [(c[0] + sg * (r - 0.028) * math.sin(t), c[1] + (r - 0.028) * math.cos(t)) for t in np.linspace(0, math.pi * 0.80, 12)]
        inn = y0 - sg * 0.317
        q = [(inn, c[1] + r - 0.028)] + q + [(q[-1][0], z0 + 0.31), (inn, z0 + 0.31)]
        q = np.array(q)
        G.prism(q, "x", xg - 0.005, xg + 0.005, GLASS, c=0.0012)
        K.prism(fillet([(y0 + sg * 0.42, z0 + 0.32), (y0 + sg * 0.42, z0 - 0.0), (y0 - sg * 0.45, z0 - 0.0), (y0 - sg * 0.45, z0 + 0.32)], 0.05, 4), "x", w + 0.0012, w + 0.262, STEEL, c=0.004)
        K.lathe([(0, 0.016), (0.020, 0.014), (0.026, 0.004), (0.036, 0.004), (0.036, 0.0), (0, 0.0)], BRICK, (w + 0.0012, y0 + sg * 0.30, z0 + 0.20), (-1, 0, 0), 18)
    K.again(m, FLIP_X)
    G.again(0, FLIP_X)
    for y0, z0 in ((0.0, 0.0), (ESC_LEN, RISE)):     # end plates of the truss, inside the pit
        K.bx((-w - 0.255, y0 - 0.006, z0 - 0.516), (w + 0.255, y0 + 0.006, z0 - 0.004), UNDER, 0.002)
    # closed underside
    K.grid(np.stack([up3(_track(-0.52), -w - 0.258), up3(_track(-0.52), w + 0.258)]), "metro_cladding", (0, 0.3, -1.0))
    # it is seen by everyone who walks beneath: sheets with cover strips across the joints and along the middle
    T5 = _track(-0.522)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(T5, axis=0), axis=1))])
    for t in np.arange(1.2, run[-1] - 0.6, 1.2):
        y, z = np.interp(t, run, T5[:, 0]), np.interp(t, run, T5[:, 1])
        dy, dz = np.interp(t + 0.05, run, T5[:, 0]) - y, np.interp(t + 0.05, run, T5[:, 1]) - z
        m2 = K.mark()
        K.bx((-w - 0.250, -0.020, -0.004), (w + 0.250, 0.020, 0.004), STEEL, 0.0015)
        for x in (-0.66, -0.22, 0.22, 0.66):
            K.cyl((x, 0, -0.003), (x, 0, -0.007), 0.006, STEEL, 6, 0)
        K.move(m2, at(0, y, z) @ turn("x", math.degrees(math.atan2(dz, dy))))


@piece("kit.metro.escalator", pivot="foot of the lower floor plate, centre line; climbs toward +Y; stands 1 cm above both floors, whose slabs have no pit", rise_cm=600, step_width_cm=100, overall_cm=[153, round(ESC_LEN * 100)])
def _(p):
    K, G = Kit(p), Kit(p)
    escalator(K, G)
    finish(K)


@piece("kit.metro.escalator_glass", pivot="as kit.metro.escalator", see_through=True)
def _(p):
    K, G = Kit(p), Kit(p)
    escalator(K, G)
    finish(G)


# ------------------------------------------------------------ fare gates
CAB_W, CAB_L, CAB_H = 0.20, 1.62, 1.02


def cabinet(K, x):
    """One steel gate cabinet: sloped ends, dark glass top with a card field, lamps at both ends, a slot for the flap."""
    h, l = CAB_W / 2, CAB_L / 2
    prof = fillet([(-l, 0.09), (l, 0.09), (l, 0.86, 0.05), (l - 0.10, CAB_H, 0.05), (-l + 0.10, CAB_H, 0.05), (-l, 0.86, 0.05)], 0.01, 6)
    for s in (-1, 1):
        K.prism(prof, "x", x + s * h, x + s * (h - 0.024), STEEL, c=0.004)
    K.prism(inset(prof, 0.007), "x", x - h + 0.022, x + h - 0.022, STEEL, c=0)
    K.bx((x - h + 0.02, -l + 0.05, 0.0), (x + h - 0.02, l - 0.05, 0.095), MASK, 0.004)
    K.prism(rrect(x - h + 0.026, x + h - 0.026, -l + 0.14, l - 0.14, 0.02, 4), "z", CAB_H - 0.008, CAB_H + 0.002, MASK, c=0.002)
    for s in (-1, 1):
        # card field: a raised ring, lit
        c = (x, s * (l - 0.30), CAB_H + 0.0015)
        K.lathe([(0.048, 0), (0.060, 0), (0.060, 0.0035), (0.057, 0.0050), (0.051, 0.0050), (0.048, 0.0035), (0.048, 0)], "metro_gate_go", c, sides=32)
        K.lathe([(0, 0.0), (0.040, 0.0), (0.040, 0.0022), (0, 0.0022)], LINING, c, sides=28)
        a = math.degrees(math.atan2(0.16, 0.10))
        m = K.mark()    # sloped face: arrow lamp in dark glass
        K.prism(rrect(-0.060, 0.060, -0.065, 0.065, 0.012, 3), "z", -0.012, 0.004, MASK, c=0.001)
        K.prism(np.array([(0, 0.038), (-0.034, 0.0), (-0.014, 0.0), (-0.014, -0.038), (0.014, -0.038), (0.014, 0.0), (0.034, 0.0)]), "z", 0.0035, 0.0052, "metro_gate_go", c=0.0004)
        K.move(m, at(x, s * (l - 0.050), 0.944) @ turn("z", 0 if s < 0 else 180) @ turn("x", a))
        K.bx((x - 0.06, s * (l - 0.004), 0.30), (x + 0.06, s * (l + 0.0025), 0.62), SIGN, 0.001)
        for t in (-1, 1):   # service door seam, lock, sensors along the lane
            K.many([((x + t * (h - 0.002), s * y - 0.016, z - 0.010), (x + t * (h + 0.0015), s * y + 0.016, z + 0.010)) for y in (0.26, 0.42, 0.58) for z in (0.28, 0.62)], MASK, 0.001)
            K.many([((x + t * (h - 0.001), s * 0.18 - 0.0012, 0.12), (x + t * (h + 0.0006), s * 0.18 + 0.0012, 0.90))], MASK, 0)
    for t in (-1, 1):       # flap slot and rubber lips
        K.many([((x + t * (h - 0.002), s * 0.022 - 0.006, 0.20), (x + t * (h + 0.003), s * 0.022 + 0.006, 0.93)) for s in (-1, 1)], RUBBER, 0.001)
        K.bx((x + t * (h - 0.002), -0.016, 0.20), (x + t * (h + 0.0008), 0.016, 0.93), MASK, 0)
        for _ in range(8):
            K.scratch((x + t * (h + 0.0012), K.rng.uniform(-0.7, 0.7), K.rng.uniform(0.12, 0.5)), (0, 1, K.rng.uniform(-0.15, 0.15)), (0, 0, t), K.rng.uniform(0.04, 0.16), 0.0012, "metro_scuff")


def lane(clear, name):
    x = clear / 2 + CAB_W / 2

    @piece(f"kit.metro.{name}", pivot="floor, middle of the clear lane; the cabinet stands on the -X side", clear_cm=round(clear * 100), pitch_cm=round((clear + CAB_W) * 100), needs="kit.metro.gate_end after the last lane, two flaps in every lane, 1 cm off the cabinet faces")
    def _(p):
        K = Kit(p)
        cabinet(K, -x)
        finish(K)


lane(0.55, "gate_lane")
lane(0.95, "gate_wide")


@piece("kit.metro.gate_end", pivot="floor, middle of the cabinet", use="closes a row of lanes: at +X, half a lane and half a cabinet from the last lane's pivot")
def _(p):
    K = Kit(p)
    cabinet(K, 0.0)
    finish(K)


def flap(width, name):
    @piece(f"kit.metro.{name}", pivot="floor, on the cabinet face; the pane reaches along +X and swings about Z, up to 90 degrees either way", closed_reach_cm=round(width * 100), see_through=True)
    def _(p):
        K = Kit(p)
        q = fillet([(0.022, 0.24), (width, 0.24, 0.05), (width, 0.90, 0.12), (width * 0.55, 0.90), (0.022, 0.90)], 0.004, 6)
        K.prism(q, "y", -0.006, 0.006, GLASS, c=0.002)
        K.sweep(path3(np.array([(width - 0.004, 0.32), (width - 0.004, 0.76)]), "y", 0.0), fillet([(-0.010, -0.006), (0.010, -0.006), (0.010, 0.012), (-0.010, 0.012)], 0.005, 3), BRICK, (1, 0, 0))
        K.prism(rrect(0.012, 0.052, 0.235, 0.905, 0.004, 1), "y", -0.0105, 0.0105, STEEL, c=0.002)
        K.cyl((0.013, 0, 0.21), (0.013, 0, 0.93), 0.0125, STEEL, 16, 0.002)
        for z in (0.225, 0.915):      # hinge arms that carry the post, let into the cabinet
            K.bx((-0.012, -0.014, z - 0.012), (0.013, 0.014, z + 0.012), STEEL, 0.002)
        for z in (0.32, 0.57, 0.82):
            K.cyl((0.036, -0.0125, z), (0.036, 0.0125, z), 0.0055, STEEL, 8, 0.001)
        finish(K)


flap(0.245, "gate_flap")      # two flaps leave 2 cm between their red edges
flap(0.445, "gate_flap_wide")


# ------------------------------------------------------------ furniture and signs
@piece("kit.metro.bench", pivot="floor, centre; people sit facing -Y", seat_cm=45, size_cm=[240, 62, 86])
def _(p):
    """Four places of pressed steel sheet with round holes, on a beam between two legs."""
    K = Kit(p)
    from kit_metro import _resample, _smooth
    prof = _smooth([(0.215, 0.855), (0.235, 0.862), (0.232, 0.835), (0.180, 0.640), (0.140, 0.505), (0.085, 0.440), (-0.050, 0.428), (-0.175, 0.450), (-0.230, 0.452), (-0.246, 0.430), (-0.238, 0.415)])
    q, L = _resample(prof, 24)
    d = np.gradient(q, axis=0); nn = unit(np.stack([d[:, 1], -d[:, 0]], 1))
    w = 0.545
    m = K.mark()
    X = np.linspace(-w / 2, w / 2, 11)
    P = np.empty((24, 11, 3))
    up = nn if (nn[12] @ (0, 1)) > 0 else -nn
    for j in range(24):
        dish = 0.010 * (1 - (X / (w / 2)) ** 2) * min(1, j / 5, (23 - j) / 5) + np.where(np.abs(X) > w / 2 - 0.001, 0.012, 0.0)
        P[j] = np.stack([X, q[j, 0] - up[j, 0] * dish, q[j, 1] - up[j, 1] * dish], 1)
    K.grid(P, STEEL, (0, -0.5, 1.0), 0.0025)
    # the holes: dark discs a hair above the sheet
    for j in np.linspace(3.5, 19.5, 13):
        i0 = int(j); f = j - i0
        for x in np.linspace(-0.21, 0.21, 11):
            a = np.array([np.interp(x, X, P[i0, :, k]) * (1 - f) + np.interp(x, X, P[i0 + 1, :, k]) * f for k in range(3)])
            n = np.array([0, up[i0, 0] * (1 - f) + up[i0 + 1, 0] * f, up[i0, 1] * (1 - f) + up[i0 + 1, 1] * f])
            n = unit(n)
            u = np.cross(n, (1.0, 0, 0))
            t = np.arange(8) * math.pi / 4
            ringp = a + n * 0.0006 + 0.0062 * (np.cos(t)[:, None] * np.array([1.0, 0, 0]) + np.sin(t)[:, None] * u)
            K.shell(ringp, [list(range(8))], RUBBER, None, n)
            K.shell(ringp - n * 0.0037, [list(range(8))[::-1]], RUBBER, None, -n)      # the same hole seen from behind
    K.bx((-0.05, -0.12, 0.392), (0.05, 0.10, 0.420), UNDER, 0.004)
    K.spread(m, [at((k - 1.5) * 0.585) for k in range(4)])
    K.prism(rrect(-0.06, 0.02, 0.325, 0.395, 0.010, 3), "x", -1.16, 1.16, UNDER, c=0.004)
    for x in (-1.17, -0.585, 0.0, 0.585, 1.17):      # arm rests between the places
        K.tube([(x, 0.02, 0.36), (x, 0.13, 0.44), (x, 0.185, 0.62), (x, 0.165, 0.662), (x, 0.05, 0.668), (x, -0.14, 0.668), (x, -0.185, 0.650), (x, -0.195, 0.60), (x, -0.16, 0.44), (x, -0.05, 0.36)], 0.011, STEEL, 9)
        K.bx((x - 0.021, -0.15, 0.674), (x + 0.021, 0.12, 0.692), RUBBER, 0.006)
    for x in (-0.86, 0.86):
        K.prism(fillet([(-0.05, 0.33), (-0.05, 0.05), (-0.24, 0.022), (-0.24, 0.0), (0.24, 0.0), (0.24, 0.022), (0.01, 0.05), (0.01, 0.33)], 0.02, 4), "x", x - 0.03, x + 0.03, UNDER, c=0.004)
        for y in (-0.20, 0.20):
            K.cyl((x, y, 0.018), (x, y, 0.032), 0.012, STEEL, 6, 0)
    finish(K)


def hanger(K, xs, z0, z1, y=0.0):
    for x in xs:
        K.cyl((x, y, z0), (x, y, z1), 0.011, STEEL, 10)
        K.lathe([(0, 0), (0.035, 0), (0.035, 0.006), (0.015, 0.014), (0, 0.014)], STEEL, (x, y, z1), (0, 0, -1), 16)


@piece("kit.metro.sign_hanging", pivot="ceiling, centre; faces -Y and +Y", board_cm=[240, 40], drop_cm=100)
def _(p):
    """A thin double-faced board lit from inside, blank, with a coloured end block for the line."""
    K = Kit(p)
    K.prism(rrect(-1.20, 1.20, -1.00, -0.60, 0.02, 4), "y", -0.055, 0.055, MASK, c=0.006)
    for s in (-1, 1):
        K.bx((-0.86, s * 0.050, -0.965), (1.165, s * 0.0575, -0.635), "metro_sign_lit", 0.002)
        K.bx((-1.165, s * 0.050, -0.965), (-0.88, s * 0.0575, -0.635), "metro_glaze_red", 0.002)
        # the operator's wave, white, without letters
        x = np.linspace(-1.135, -0.91, 18)
        for z in (-0.755, -0.845):
            K.sweep(np.stack([x, np.full(18, s * 0.0575), z + 0.022 * np.sin((x + 1.135) / 0.225 * 4 * math.pi)], 1), [(-0.013, -0.002), (0.013, -0.002), (0.013, 0.0012), (-0.013, 0.0012)], LINING, (0, s, 0))
    hanger(K, (-0.95, 0.95), -0.605, 0.0)
    finish(K)


@piece("kit.metro.next_train_board", pivot="ceiling, centre; faces -Y and +Y", board_cm=[200, 50], drop_cm=110)
def _(p):
    K = Kit(p)
    K.prism(rrect(-1.0, 1.0, -1.10, -0.60, 0.03, 5), "y", -0.075, 0.075, UNDER, c=0.010)
    for s in (-1, 1):
        K.prism(rrect(-0.965, 0.965, -1.065, -0.635, 0.012, 3), "y", s * 0.070, s * 0.0775, MASK, c=0.002)
        for z0, z1 in ((-0.835, -0.665), (-1.035, -0.865)):    # two rows: the game writes on them
            K.bx((-0.93, s * 0.076, z0), (0.60, s * 0.0785, z1), "metro_board_row", 0.0005)
            K.bx((0.64, s * 0.076, z0), (0.93, s * 0.0785, z1), "metro_board_row", 0.0005)
    K.many([((-0.9 + 0.045 * i, -0.05, -0.604), (-0.875 + 0.045 * i, 0.05, -0.597)) for i in range(41)], MASK, 0.001)
    hanger(K, (-0.70, 0.70), -0.605, 0.0)
    finish(K)


def tiled(K, w, h, y=0.0, x=0.0, band=True):
    """Glazed 0.30 x 0.20 m wall tiles, each set by hand, over a stone skirting."""
    K.bx((x - w / 2, y + 0.008, 0), (x + w / 2, y + 0.15, h), "metro_grout", 0)
    K.bx((x - w / 2, y - 0.012, 0), (x + w / 2, y + 0.02, 0.15), GRANITE, 0.004)
    nx, nz = round(w / 0.30), round((h - 0.15) / 0.20)
    dx, dz = w / nx, (h - 0.15) / nz
    cx, cz = np.meshgrid(x - w / 2 + (np.arange(nx) + 0.5) * dx, 0.15 + (np.arange(nz) + 0.5) * dz)
    n = nx * nz
    F = np.tile(np.eye(3), (n, 1, 1))
    tx, tz = K.rng.normal(0, 0.0022, n), K.rng.normal(0, 0.0022, n)
    F[:, 1, 0], F[:, 0, 1], F[:, 1, 2], F[:, 2, 1] = tx, -tx, tz, -tz
    c = np.stack([cx.ravel(), np.full(n, y + 0.0055) + K.rng.uniform(-0.0006, 0.0006, n), cz.ravel()], 1)
    row = np.repeat(np.arange(nz), nx)
    red = (row == round(1.10 / dz)) if band else np.zeros(n, bool)
    for q, mat in ((~red, GLAZE[0]), (red, GLAZE[4])):
        if q.any():
            K.boxes(c[q], (dx / 2 - 0.0013, 0.0055, dz / 2 - 0.0013), mat, F[q], chamfer=0.0013)


@piece("kit.metro.wall_tiled_300", pivot="bottom centre on the tile face, looks toward -Y", size_cm=[300, 420])
def _(p):
    K = Kit(p)
    tiled(K, 3.0, CLEAR)
    finish(K)


@piece("kit.metro.platform_end_wall", pivot="platform level, centre line, on the tile face; looks toward -X and closes the platform between two portals", size_cm=[590, 440])
def _(p):
    """Tiled wall with a steel staff door, a hose cabinet and a clock without numerals."""
    K = Kit(p)
    tiled(K, 5.9, CLEAR + 0.2)      # the portals' concrete begins at 2.95
    K.prism([(-0.56, 0.0), (0.56, 0.0), (0.56, 2.20), (-0.56, 2.20)], "y", -0.022, 0.02, STEEL, [[(-0.47, 0.012), (0.47, 0.012), (0.47, 2.11), (-0.47, 2.11)]], c=0.004)
    K.bx((-0.466, -0.010, 0.015), (0.466, 0.02, 2.106), GLAZE[1], 0.004)
    K.bx((-0.36, -0.0125, 0.06), (0.36, -0.009, 0.32), STEEL, 0.001)
    K.many([((-0.485, -0.020, z), (-0.455, -0.008, z + 0.11)) for z in (0.25, 1.0, 1.75)], STEEL, 0.003)
    K.lathe([(0, 0), (0.026, 0), (0.026, 0.008), (0.012, 0.012), (0.012, 0.045), (0, 0.045)], STEEL, (0.39, -0.010, 1.02), (0, -1, 0), 16)
    K.tube([(0.39, -0.052, 1.02), (0.30, -0.056, 1.02), (0.27, -0.050, 1.02)], 0.010, STEEL, 9)
    K.bx((-0.15, -0.0125, 1.52), (0.15, -0.009, 1.66), SIGN, 0.001)
    K.prism(rrect(1.45, 2.15, 0.80, 1.70, 0.012, 3), "y", -0.16, 0.01, BRICK, c=0.006)
    K.prism(rrect(1.50, 2.10, 0.95, 1.65, 0.010, 3), "y", -0.168, -0.158, BRICK, [rrect(1.56, 2.04, 1.02, 1.58, 0.01, 3)], c=0.002)
    K.bx((1.555, -0.1615, 1.015), (2.045, -0.1595, 1.585), MASK, 0)
    K.lathe([(0.06, 0.0), (0.20, 0.0), (0.20, 0.004), (0.06, 0.004), (0.06, 0.0)], LINING, (1.80, -0.1615, 1.30), (0, -1, 0), 28)
    K.bx((2.055, -0.185, 1.26), (2.085, -0.165, 1.36), STEEL, 0.004)
    K.lathe([(0, 0.0), (0.27, 0.0), (0.285, 0.012), (0.285, 0.055), (0.27, 0.062), (0.255, 0.056), (0.255, 0.050), (0, 0.050)], MASK, (0, 0.0, 3.05), (0, -1, 0), 40)
    K.lathe([(0, 0.051), (0.253, 0.051), (0.253, 0.049), (0, 0.049)], SIGN, (0, 0.0, 3.05), (0, -1, 0), 40)
    for k in range(12):
        L = 0.05 if k % 3 == 0 else 0.028
        m = K.mark()
        K.bx((-0.005, -0.0535, 0.235 - L), (0.005, -0.050, 0.235), MASK, 0)
        K.move(m, at(0, 0, 3.05) @ turn("y", 30 * k))
    for deg, L, w in ((305, 0.13, 0.008), (54, 0.19, 0.0055)):
        m = K.mark()
        K.bx((-w, -0.057, -0.03), (w, -0.0545, L), MASK, 0.001)
        K.move(m, at(0, 0, 3.05) @ turn("y", deg))
    K.move(0, turn("z", -90))
    finish(K)


@piece("kit.metro.hall_bay_600", pivot="hall floor, middle of the bay", size_cm=[600, 800], clear_cm=340, columns_cm=[[-300, -240], [-300, 240]])
def _(p):
    """The ticket hall under the street: the same floor, columns and ceiling as the platform, 3.4 m high."""
    K = Kit(p)
    slabs(K, -3, 3, -4, 4, 10, 13)
    K.bx((-3, -4, -0.25), (3, 4, -0.028), CONCRETE, 0)
    for s in (-1, 1):
        column(K, -2.6, s * 2.4, 3.40)
        fitting(K, 1.4, s * 1.6, 3.40, "sprinkler")
        fitting(K, -0.4, s * 2.7, 3.40, "speaker")
    ceiling_planks(K, [(-4, 4)], 3.40, lamps=(-2.6, 0.0, 2.6))
    # a guiding strip in the floor: raised bars that a cane can follow
    K.many([((-2.99, -0.135 + 0.054 * j, -0.004), (2.99, -0.110 + 0.054 * j, 0.0048)) for j in range(6)], TACTILE, 0.0022)
    finish(K)
