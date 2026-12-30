"""Two buses with original bodies: a private-style minibus and a full-size electric city bus.

SOURCED
  * Standard city bus 12.0 m long and 2.6 m wide with a 650 mm (semi-low) floor, midi bus 9 m by 2.5 m: Urban Bus Specifications table
    of the Indian urban development ministry, as summarised at https://www.slideshare.net/slideshow/27-urban-bus-specifications/40147605
  * Wheelbase 6.1-6.5 m for a 12 m body: a bus body tender quoted at https://future.indiankanoon.org/doc/75941299/ (weak source)
ESTIMATED
  * Minibus 7.2 x 2.26 x 2.86 m, wheelbase 4.0 m, floor 0.80 m; heights, doors, seats and glazing of both; roof battery pod 3.16 m.

The minibus is a riveted coachbuilt box with a proud bonnet lip, guard bars and a roof rack. The city bus has a single deep screen, a
sweeping side line and a battery pod under a roof cowl. Neither follows a maker's design. Face +X, doors on the left (+Y)."""
import math
from types import SimpleNamespace

from mathutils import Vector

from kit_transit_lib import (BLACK, Body, GLASS, LINING, RUBBER, STEEL, arch_rubber, bench_seat, boxes, compact, dents, face, fan, grab, lamp, merge, slim, tread, wheel, wider)
from kit_vehicle_fit import CHROME, plate, steering_wheel, wiper
from kit_vehicle_lib import Shell, circle, cushion, dense, ease, loft, panel, pill, place, ribbon, ring_round, rounded, rrect, sweep
from pwkit import piece

FRAME, RUST, MUD = "home_aluminium", "transit_wear_rust", "transit_wear_mud"
# Small slots fold into a neighbour of nearly the same look: fewer materials on one mesh.
FOLD = {FRAME: STEEL, CHROME: STEEL, "vehicle_rim_silver": STEEL, "vehicle_reflector": STEEL, "home_mirror": STEEL, "steel_tread": STEEL, "vehicle_dial_face": "sign_face",
        "steel_black": BLACK, "iron_dark": BLACK, "plastic_black": BLACK, "vehicle_vinyl_black": BLACK, RUBBER: BLACK, "steel_grey": LINING, "plastic_white": LINING, "transit_fan_grey": LINING}
DEEP = 0.052        # the wall is this thick at every window: skin edges turn in as far as the lining

MINI = SimpleNamespace(
    a=3.55, b=1.115, rf=0.26, rr=0.16, bow=(6, 2), z0=0.36, belt=1.38, sill=1.43, head=2.12, z1=2.42, top=2.72, floor=0.80, rake=0.10, dent=0.0016,
    lower="transit_coat_mini_lower", upper="transit_coat_mini_upper", trim="transit_coat_mini_trim", seat="vehicle_vinyl_red", wheel=0.40, axles=(2.42, -1.58), track=0.93, arch=0.50,
    doors=[(1.72, 0.82)], left=[(3.20, 1.72), (0.82, -0.12), (-0.12, -1.06), (-1.06, -2.00), (-2.00, -2.94)], right=[(3.20, 2.10), (2.10, 1.10), (1.10, 0.10), (0.10, -0.90), (-0.90, -1.92), (-1.92, -2.94)],
    seats_l=(0.42, -0.32, -1.06, -1.80), seats_r=(1.42, 0.68, -0.06, -0.80, -1.54, -2.28), back=-2.98, bench=0.80, bars=3, electric=False, fold={**FOLD, "wood_grey": "transit_coat_mini_upper", "goods_yellow": "transit_coat_mini_upper"},
    knocks=[(-2.55, 1, 0.66, 0.19, 0.016), (1.55, -1, 0.78, 0.22, 0.014), (-0.55, -1, 1.24, 0.12, 0.007), (-3.05, -1, 0.72, 0.20, 0.018), (0.35, 1, 0.70, 0.17, 0.010), (3.05, -1, 0.70, 0.16, 0.012)])
CITY = SimpleNamespace(
    a=5.94, b=1.285, rf=0.36, rr=0.22, bow=(8, 3), z0=0.27, belt=1.20, sill=1.26, head=2.26, z1=2.58, top=2.80, floor=0.65, rake=0.22, dent=0.0008,
    lower="transit_coat_bus_lower", upper="transit_coat_bus_upper", trim="transit_coat_bus_sweep", seat="vehicle_vinyl_green", wheel=0.48, axles=(3.22, -2.90), track=1.09, arch=0.60,
    doors=[(5.36, 4.14), (0.72, -0.62)], left=[(4.14, 2.44), (2.44, 0.72), (-0.62, -1.98), (-1.98, -3.60), (-3.60, -5.34)],
    right=[(5.36, 4.10), (4.10, 2.45), (2.45, 0.80), (0.80, -0.75), (-0.75, -2.30), (-2.30, -3.85), (-3.85, -5.34)],
    seats_l=(2.10, 1.35, -1.25, -3.95, -4.70), seats_r=(2.10, 1.35, 0.60, -0.15, -0.90, -1.65, -3.95, -4.70), back=-5.36, bench=0.0, bars=0, electric=True, fold={**FOLD, "goods_yellow": "transit_coat_bus_sweep"},
    knocks=[(-4.55, 1, 0.62, 0.24, 0.013), (1.05, -1, 0.66, 0.22, 0.011), (4.75, -1, 0.60, 0.18, 0.010), (-4.9, -1, 0.78, 0.17, 0.008)])


def bus(p, m):
    S = Shell(ring_round(m.a, m.b, m.rf, m.rr, *m.bow), m.z0, m.z1, lambda z: (m.a - m.rake * ease(m.belt - 0.1, m.top, z), -m.a + 0.04 * ease(m.belt, m.top, z), m.b - 0.035 * ease(m.belt, m.z1, z)),
              lambda x, y: m.top - 0.04 * (x / m.a) ** 4, lambda x, y: (6, 2.3), dents(m.a, m.dent, knocks=m.knocks), ref=(6, 2.3), half=1.15, rise=m.top - m.z1, grid=(330, 40))
    c = Body(p, S, m.lower, m.upper, knocks=m.knocks)
    u, L, z0 = c.u, c.L, m.z0
    # ---- skirts: one long panel between doors, bitten by the wheel arches
    skirts = {1: [], -1: [(m.right[0][0], m.right[-1][1])]}
    at = m.left[0][0] if m.left[0][0] > m.doors[0][0] else m.doors[0][1]
    for a, b in m.doors:
        if at > a:
            skirts[1].append((at, a))
        at = b
    skirts[1].append((at, m.left[-1][1]))
    cz = m.wheel
    split = m.belt - (0.05 if m.electric else 0.30)
    for s in (1, -1):
        for a, b in skirts[s]:
            low = [(a, z0 + 0.004)]
            for cx in m.axles:
                if b < cx < a:
                    low += [(cx + m.arch * math.cos(math.radians(t)), cz + m.arch * math.sin(math.radians(t))) for t in range(-20, 201, 5) if cz + m.arch * math.sin(math.radians(t)) > z0 + 0.004]
            low += [(b, z0 + 0.004), (b, split), (a, split)]
            c.skin(0, 0, 0, 0, m.lower, notch=[(u(x, s), z - z0) for x, z in low], step=(0.17, 0.14))
            lo, hi = c.span(a, b, s)
            ribbon(p, S, dense([(lo + 0.01, 0.075), (hi - 0.01, 0.075)], 0.1, False), 0.030, 0.008, RUBBER, closed=False) if not m.electric and not any(b < cx < a for cx in m.axles) else None
            for cx in m.axles:
                if b < cx < a:
                    arch_rubber(p, S, u, s, cx, cz, m.arch, z0)
        compact(p)
        for i, (a, b) in enumerate(m.left if s > 0 else m.right):
            lo, hi = c.span(a, b, s)
            c.skin(lo, hi, split, m.belt, "transit_coat_mini_patch" if not m.electric and s < 0 and i == 3 else m.lower)  # one waist panel is new sheet, painted from another tin
            if not m.electric:
                for zz in (split + 0.02, m.belt - 0.025, split - 0.02):
                    c.rivet((lo + 0.02, zz - z0), (hi - 0.02, zz - z0), max(5, int((hi - lo) / 0.075)), m.lower)
                for e in (lo + 0.018, hi - 0.018):
                    c.rivet((e, split + 0.06 - z0), (e, m.belt - 0.06 - z0), 4, m.lower)
                c.rivet((lo + 0.02, m.z1 - 0.07 - z0), (hi - 0.02, m.z1 - 0.07 - z0), max(5, int((hi - lo) / 0.09)), m.upper)
            g = 0.030 if m.electric else 0.060
            hole = rrect(lo + g, hi - g, m.sill - z0, m.head - z0, 0.06 if m.electric else 0.045, 4)
            c.skin(lo, hi, m.belt, m.z1, m.upper, [dense(hole, 0.16)], fold=0.012, hole_fold=DEEP)
            c.cuts[s].append(wider(hole))
            if m.electric:
                glazing(p, c, S, lo + g, hi - g, m, i % 3)
            else:
                c.window(lo + g, hi - g, m.sill, m.head, [0.0, 0.8, 0.35, 0.9, 0.0, 0.6][(i + (s > 0)) % 6], frame=FRAME)
                for k in range(m.bars):
                    pts, _n = S.path(dense([(lo + 0.02, m.sill - z0 + 0.10 + 0.115 * k), (hi - 0.02, m.sill - z0 + 0.10 + 0.115 * k)], 0.2, False), -0.055)
                    p.tube(pts, 0.0075, STEEL, sides=8)
        for a, b in m.doors if s > 0 else []:
            doorway(p, c, S, m, a, b)
        # Rear quarter and front quarter.
        t = m.left[-1][1] if s > 0 else m.right[-1][1]
        c.skin(u(t, s), s * (L - 0.98 * m.b / 1.25), z0 + 0.004, m.belt, m.lower, step=(0.030, 0.12))
        c.skin(u(t, s), s * (L - 0.98 * m.b / 1.25), m.belt, m.z1, m.upper, step=(0.030, 0.12))
        for a, b in skirts[s]:
            last = b == skirts[s][-1][1]  # the final band runs on round the rear quarter
            stops = [(u(a, s), s * (L - 0.98 * m.b / 1.25 - 0.004) if last else u(b, s))]
            if m.electric:
                stripe(p, S, u, s, a, b, m, s * (L - 0.98 * m.b / 1.25 - 0.004) if last else None)
            else:
                for e0, e1 in stops:
                    ribbon(p, S, dense([(e0, m.belt - z0 + 0.018), (e1, m.belt - z0 + 0.018)], 0.02, False), 0.046, 0.014, m.trim, closed=False)
                    ribbon(p, S, dense([(e0, split - z0 - 0.055), (e1, split - z0 - 0.055)], 0.02, False), 0.050, 0.0120, m.upper, closed=False)
    use(p, c, S, m, skirts)
    c.flush_rivets()
    compact(p)
    (city_face if m.electric else mini_face)(p, c, S, m)
    tail(p, c, S, m)
    top(p, c, S, m)
    compact(p)
    inside(p, c, S, m)
    compact(p)
    chassis(p, S, m)
    merge(p, m.fold)


def use(p, c, S, m, skirts):
    """Signs of a working life, each where it happens: mud behind the wheels, scrapes at the arches and corners, rust at the seams."""
    r, u, z0, L = p.rng, c.u, S.z0, c.L

    def clear(s):
        def ok(q, v):
            x = S.pos(q, v).x
            return all(math.hypot(x - cx, v + z0 - m.wheel) > m.arch + 0.030 for cx in m.axles)
        return ok
    k = 0.6 if m.electric else 0.8       # the city bus is newer and washed now and then
    for s in (1, -1):
        for a, b in skirts[s]:
            c.spatter(*c.span(a, b, s), int(75 * k * (a - b)), MUD, 0.085, clear=clear(s))
            for cx in m.axles:
                if b < cx < a:  # each tyre throws its own fan backward
                    c.spatter(*c.span(cx - m.arch, max(b, cx - m.arch - 0.75), s), int(420 * k), MUD, 0.17, clear=clear(s), size=1.15)
                    c.spatter(*c.span(min(a, cx + m.arch + 0.18), cx + m.arch * 0.9, s), int(110 * k), MUD, 0.12, clear=clear(s))
                    for _n in range(3 if m.electric else 6):  # bare metal where stones and kerbs hit the lip
                        t = math.radians(r.choice((r.uniform(-8, 40), r.uniform(140, 188))))
                        q = m.arch + r.uniform(0.034, 0.050)
                        if m.wheel + q * math.sin(t) > z0 + 0.03:
                            c.chips(u(cx + q * math.cos(t), s), m.wheel + q * math.sin(t) - z0, r.uniform(0.010, 0.024), r.uniform(0.010, 0.022), 5, RUST)
            for _n in range(int((a - b) * (1.3 if m.electric else 1.8))):
                x = r.uniform(b + 0.05, a - 0.05)
                if clear(s)(u(x, s), 0.03):
                    c.chips(u(x, s), r.uniform(0.012, 0.030), r.uniform(0.02, 0.06), r.uniform(0.010, 0.020), 6, RUST)
        if not m.electric:
            split = m.belt - 0.30 - z0
            for a, b in m.left if s > 0 else m.right:  # water stands on the waist strip and weeps from the seams
                for _n in range(2):
                    x = r.choice((a - r.uniform(0.012, 0.03), b + r.uniform(0.012, 0.03), r.uniform(b, a)))
                    c.run(u(x, s), split + r.uniform(-0.03, 0.02), r.uniform(0.06, 0.22), r.uniform(0.004, 0.009), RUST)
                if r.random() < 0.5:
                    c.run(u(a - r.uniform(0.05, 0.08), s), m.sill - z0 - 0.006, 0.030, 0.007, RUST)
        # Corners meet the world first.
        w = s * (L - 0.98 * m.b / 1.25)
        t = m.left[-1][1] if s > 0 else m.right[-1][1]
        mid = (u(t, s) + w) / 2
        c.spatter(*sorted((u(t, s), w)), int(170 * k), MUD, 0.13)
        c.scrape(mid, 0.80 - z0, 0.34, 14 if not m.electric else 6, STEEL, 0.05, 0.05)
        c.chips(mid + r.uniform(-0.05, 0.05), 0.80 - z0, 0.06, 0.030, 12, RUST)
        c.scrape(u(m.axles[0] - 1.25, s), 0.74 - z0, 0.9, 9 if not m.electric else 5, STEEL, 0.03, 0.04)
        c.scrape(u(m.axles[1] + 1.2, s), 0.62 - z0, 0.6, 7 if not m.electric else 4, STEEL, -0.04, 0.03)
    if m.electric:
        a, b = c.span(-4.05, -4.95, -1)  # a service flap swapped from another vehicle: near blue, not the same blue
        c.skin(a, b, 0.42, 0.88, "transit_coat_tram_lower", lift=0.003, fold=0.003, gap=0)
        for zz in (0.445, 0.855):
            c.rivet((a + 0.03, zz - z0), (b - 0.03, zz - z0), 6, STEEL, 0.008)
        for s in (1, -1):  # branches and low awnings brush the gutter; rain carries the rust down
            for _n in range(9):
                q = u(r.uniform(m.right[-1][1], m.right[0][0]), s)
                c.chips(q, S.h - r.uniform(0.012, 0.03), r.uniform(0.012, 0.04), 0.010, 5, RUST)
                c.run(q, S.h - 0.03, r.uniform(0.05, 0.16), 0.005, RUST)
            c.scrape(u(r.uniform(-1, 2), s), S.h - 0.10, 1.2, 9, STEEL, 0.01, 0.05)
    for a, b in m.doors:  # hands, bags and boots at the door posts
        for x, g in ((a, 1), (b, -1)):
            if x < m.right[0][0] - 0.02:
                for _n in range(2 if m.electric else 4):
                    c.chips(u(x + g * r.uniform(0.02, 0.07), 1), r.uniform(0.08, m.belt - z0 - 0.05), r.uniform(0.006, 0.018), r.uniform(0.012, 0.035), 5, RUST)


def glazing(p, c, S, u0, u1, m, kind):
    """A bonded pane with a black printed border and, on two bays in three, a sliding hopper across the top."""
    z = S.z0
    lo, hi = m.sill - z, m.head - z
    pane = dense(rrect(u0 + 0.004, u1 - 0.004, lo + 0.004, hi - 0.004, 0.056, 3), 0.25)
    split = hi - 0.30
    border = [dense(rrect(u0 + 0.045, u1 - 0.045, lo + 0.045, (split if kind else hi) - 0.045, 0.04, 3), 0.25)]
    if kind:
        border.append(dense(rrect(u0 + 0.045, u1 - 0.045, split + 0.02, hi - 0.03, 0.02, 2), 0.25))
    panel(p, S, pane, "transit_dark_glass", border, 0.30, thick=0.012, lift=-0.004)
    panel(p, S, border[0], GLASS, [], 0.25, lift=-0.006, thick=0.005)
    if kind:
        mid = (u0 + u1) / 2 + 0.05
        for a, b, d in ((u0 + 0.045, mid + 0.02, -0.008), (mid - 0.02 - 0.22 * (kind == 2), u1 - 0.045 - 0.22 * (kind == 2), -0.018)):
            q = dense(rrect(a, b, split + 0.022, hi - 0.032, 0.01, 1), 0.25)
            panel(p, S, q, GLASS, [], 0.25, lift=d, thick=0.004)
            ribbon(p, S, q, 0.018, 0.008, BLACK, lift=d - 0.002)


def stripe(p, S, u, s, a, b, m, tail_u=None):
    """The side line. It leaves the nose at the height and width of the line round the front, dips, and climbs broader to the tail."""
    curve = lambda x: 1.0 - 0.085 * ease(5.3, 2.4, x) + 0.205 * ease(1.6, -5.3, x) - S.z0
    w = lambda x: 0.013 + 0.037 * ease(4.6, -5.3, x)
    keep = m.arch + 0.036
    cuts, at = [], a

    def edge(cx, front, x):
        """Seven points down the end of the line, a fixed gap from the arch rubber."""
        out = []
        for k in range(7):
            f = 1 - k / 3
            q = x
            for _n in range(4):
                h = curve(q) + f * w(q) + S.z0 - m.wheel
                q = cx + (1 if front else -1) * math.sqrt(max(0.0, keep * keep - h * h))
            out.append((q, curve(q) + f * w(q)))
        return out
    for cx in m.axles:
        if b < cx < a and curve(cx) - w(cx) + S.z0 - m.wheel < keep:
            cuts.append((at, edge(cx, True, cx + 0.3), True))
            at = edge(cx, False, cx - 0.3)
    cuts.append((at, b, False))

    def lay(q, step):
        panel(p, S, q, m.trim, [], step, 0.0040, 0.0, 0.001, lift=0.0040)
    for x0, x1, _c in cuts:
        first = x0 if isinstance(x0, list) else [(x0 - 0.004, curve(x0) + f * w(x0)) for f in (1, 0, -1)]
        last = x1 if isinstance(x1, list) else [(x1 + (0.004 if tail_u is None else 0.0), curve(x1) + f * w(x1)) for f in (1, 0, -1)]
        if min(q[0] for q in first) - max(q[0] for q in last) < 0.05:
            continue
        run = lambda p0, p1, f: [(x, curve(x) + f * w(x)) for x in [p0 + (p1 - p0) * k / 24 for k in range(1, 24)]]
        q = first[::-1] + run(first[0][0], last[0][0], 1) + last + run(last[-1][0], first[-1][0], -1)
        lay([(u(x, s), v) for x, v in q], (0.12, 0.03))
    if tail_u is not None:  # round the rear quarter, in short chords that hug the curve
        u0 = u(b, s)
        n = 24
        line = [(u0 + (tail_u - u0) * k / n, curve(b)) for k in range(n + 1)]
        lay([(q, v + w(b)) for q, v in line] + [(q, v - w(b)) for q, v in reversed(line)], (0.025, 0.025))


def doorway(p, c, S, m, a, b):
    z0 = S.z0
    lo, hi = c.span(a, b, 1)
    t = m.head + 0.03
    c.skin(lo, hi, t + 0.012, m.z1, m.upper, fold=0.05)
    mid = (lo + hi) / 2
    leaves = ((lo + 0.012, mid - 0.006), (mid + 0.006, hi - 0.012))
    for q0, q1 in leaves:
        if m.electric:
            out = dense(rrect(q0, q1, 0.03, t - z0, 0.02, 2), 0.25)
            hole = dense(rrect(q0 + 0.060, q1 - 0.060, 0.16, t - z0 - 0.07, 0.05, 3), 0.25)
            panel(p, S, out, BLACK, [hole], (0.24, 0.24), thick=0.028, lift=-0.012)
            panel(p, S, hole, GLASS, [], 0.2, lift=-0.020, thick=0.005)
            for e in (q0, q1):
                ribbon(p, S, dense([(e, 0.04), (e, t - z0 - 0.01)], 0.1, False), 0.022, 0.010, RUBBER, closed=False, lift=-0.016)
            pts, nn = S.path([(q1 - 0.085 if q0 > mid - 0.01 else q0 + 0.085, v) for v in (0.62, 0.66, 1.30, 1.34)], -0.055)
            pts[0], pts[-1] = pts[0] + nn[0] * 0.03, pts[-1] + nn[-1] * 0.03
            p.tube(pts, 0.014, m.trim, sides=12)
        else:
            c.leaf(q0, q1, z0 + 0.03, t, m.lower)
    q = S.pos((lo + hi) / 2, 1.5)
    for x in (a, b):
        g = -1 if x == a else 1
        p.box((min(x + g * 0.002, x + g * 0.016), q.y - 0.075, z0 + 0.03), (max(x + g * 0.002, x + g * 0.016), q.y - 0.003, t + 0.02), BLACK, bevel=0.002)
    p.box((b + 0.004, q.y - 0.085, t - 0.012), (a - 0.004, q.y - 0.003, t + 0.020), BLACK, bevel=0.002)
    ribbon(p, S, dense([(lo, 0.02), (lo, t - z0 + 0.012), (hi, t - z0 + 0.012), (hi, 0.02)], 0.05, False), 0.022, 0.010, RUBBER, closed=False)
    x0, x1 = b + 0.03, a - 0.03
    steps = [(0.36, 0.0), (m.floor, 0.30)] if m.electric else [(0.46, 0.0), (0.63, 0.20), (m.floor, 0.40)]
    for z, d in steps[:-1]:
        p.box((x0, m.b - 0.40 - d, z - 0.03), (x1, m.b - 0.055 - d * 0.8, z), "steel_tread", bevel=0.004)
        p.box((x0, m.b - 0.075 - d * 0.8, z - 0.034), (x1, m.b - 0.048 - d * 0.8, z + 0.004), "goods_yellow", bevel=0.003)
        m0 = (x0 + x1) / 2  # paint worn through where people step
        p.box((m0 - 0.22, m.b - 0.070 - d * 0.8, z - 0.026), (m0 + 0.17, m.b - 0.0472 - d * 0.8, z + 0.0048), STEEL, bevel=0.003)
    p.box((x0, m.b - 0.43 - steps[-2][1], 0.36), (x1, m.b - 0.40 - steps[-2][1], m.floor - 0.03), "steel_grey", bevel=0.004)
    for x in (x0 - 0.012, x1 + 0.012):
        p.box((x - 0.006, m.b - 0.60, 0.32), (x + 0.006, m.b - 0.05, m.floor), "steel_grey", bevel=0.002)


def mini_face(p, c, S, m):
    z0, uf, r = S.z0, c.u(m.left[0][0], 1), p.rng
    sill, head = m.sill + 0.02, m.head + 0.02
    ws = [dense(rounded([(sg * 0.026, sill - z0), (sg * (uf - 0.09), sill + 0.03 - z0), (sg * (uf - 0.09), head - 0.03 - z0), (sg * 0.026, head - z0)], 0.06, 6), 0.04) for sg in (-1, 1)]
    box = dense(rrect(-0.62, 0.62, 2.205 - z0, 2.385 - z0, 0.02, 4), 0.05)
    c.skin(-uf, uf, m.belt, m.z1, m.upper, [*ws, box], step=(0.045, 0.14), hole_fold=DEEP)
    c.end_lining(-uf, uf, 1.20 - z0, m.z1 - z0, [wider(q) for q in ws], LINING, -0.050)
    for e in (-uf, uf - 0.34):  # footwell sides
        c.end_lining(e, e + 0.34, m.floor - 0.03 - z0, 1.21 - z0, [], LINING, -0.050)
    for q in ws:
        panel(p, S, q, GLASS, [], 0.09, lift=-0.010, thick=0.006)
        ribbon(p, S, q, 0.030, 0.010, RUBBER)
    panel(p, S, box, "sign_face", [], 0.12, 0.004, lift=-0.020)
    ribbon(p, S, box, 0.022, 0.008, m.trim)
    # Oval intake with upright bars inside a cream shield; the lamps sit in proud pods.
    grille = dense(rrect(-0.40, 0.40, 0.70 - z0, 1.12 - z0, 0.17, 8), 0.04)
    holes = [S.draw(circle(sg * 0.78, 0.86, 0.098, n=32), (1, 2), 1, 0.02) for sg in (-1, 1)]
    c.skin(-uf, uf, z0 + 0.004, m.belt, m.lower, [grille, *holes], step=(0.040, 0.12), hole_fold=0.090)
    ribbon(p, S, grille, 0.040, 0.022, CHROME)
    x = S.pos(0, 0.9 - z0).x
    boxes(p, [((x - 0.030 - 0.04 * abs(-0.36 + 0.048 * k), -0.36 + 0.048 * k, 0.91), (0.030, 0.012, 0.40 - 0.5 * max(0, abs(-0.36 + 0.048 * k) - 0.22))) for k in range(16)], "steel_bare", 0.004)
    p.box((x - 0.130, -0.52, 0.60), (x - 0.105, 0.52, 1.22), BLACK, bevel=0.004)
    for y in (-0.50, 0.50):
        p.box((x - 0.12, y - 0.01, 0.60), (x - 0.042 - 0.02, y + 0.01, 1.22), BLACK, bevel=0.002)
    ribbon(p, S, dense([(-uf - 0.004, m.belt - z0 + 0.018), (uf + 0.004, m.belt - z0 + 0.018)], 0.02, False), 0.046, 0.014, m.trim, closed=False)
    shield = dense(rounded([(-0.56, 0.62 - z0, 0.12), (0.56, 0.62 - z0, 0.12), (0.66, 1.31 - z0, 0.08), (-0.66, 1.31 - z0, 0.08)], 0.1, 6), 0.04)
    panel(p, S, shield, m.upper, [dense(rrect(-0.42, 0.42, 0.68 - z0, 1.14 - z0, 0.18, 8), 0.04)], (0.05, 0.08), 0.003, 0.0, lift=0.003)
    for sg in (-1, 1):
        q, n = S.both(*S.inv(sg * 0.78, 0.86, (1, 2)))
        lamp(p, q + n * 0.012, 0.092, depth=0.06, yaw=math.degrees(math.atan2(n.y, n.x)))
        q, n = S.both(sg * 0.94, 1.10 - z0)
        lamp(p, q + n * 0.004, 0.042, "vehicle_lamp_amber", 0.03, bulb=False, sides=28, yaw=math.degrees(math.atan2(n.y, n.x)))
        a, b = S.both(sg * 0.14, 1.415 - z0), S.both(sg * 0.46, 1.86 - z0)
        wiper(p, a[0], b[0] + b[1] * 0.004, a[1])
        mirror(p, S.both(sg * (uf - 0.03), 2.02 - z0)[0], sg, 0.30)

    for sg in (-1, 1):
        c.scrape(sg * (uf - 0.16), 0.72 - z0, 0.30, 12, STEEL, 0.05, 0.06)
        c.chips(sg * (uf - 0.12), 0.68 - z0, 0.06, 0.035, 14, RUST)
        c.chips(sg * r.uniform(0.70, 0.95), 1.24 - z0, 0.02, 0.014, 7, RUST)
    c.spatter(-uf, uf, 330, MUD, 0.09)
    c.flush_rivets()
    bumper(p, S, -uf + 0.02, uf - 0.02, 0.50, "steel_worn_grey")
    plate(p, (m.a + 0.060, 0, 0.445), (0.46, 0.10), 1)


def city_face(p, c, S, m):
    z0, uf = S.z0, c.u(m.doors[0][0], 1)
    # One deep screen whose lower edge dips at the centre, under a black visor that carries the sign.
    edge = lambda y: 1.16 - 0.10 * (1 - ease(0, uf - 0.1, abs(y)))
    ys = [(-uf + 0.07) + (2 * uf - 0.14) * k / 40 for k in range(41)]
    screen = [(y, edge(y) - z0) for y in ys] + [(uf - 0.07, 2.18 - z0), (-uf + 0.07, 2.18 - z0)]
    screen = dense(rounded([(-uf + 0.07, edge(uf) - z0 + 0.005, 0.10), *[(y, edge(y) - z0, 0.0) for y in ys[3:-3]], (uf - 0.07, edge(uf) - z0 + 0.005, 0.10), (uf - 0.07, 2.20 - z0, 0.05), (-uf + 0.07, 2.20 - z0, 0.05)], 0.05, 6), 0.05)
    visor = dense(rrect(-uf + 0.07, uf - 0.07, 2.215 - z0, 2.52 - z0, 0.06, 6), 0.022)
    c.skin(-uf, uf, 1.0, m.z1, m.upper, [screen, visor], step=(0.045, 0.14), hole_fold=DEEP)
    c.end_lining(-uf, uf, 0.80 - z0, m.z1 - z0, [wider(screen)], LINING, -0.050)
    panel(p, S, screen, GLASS, [], 0.09, lift=-0.005, thick=0.007)
    ribbon(p, S, screen, 0.022, 0.006, RUBBER)
    sign = dense(rrect(-0.80, 0.80, 2.265 - z0, 2.475 - z0, 0.01, 2), 0.05)
    panel(p, S, visor, "transit_dark_glass", [sign], (0.022, 0.16), 0.006, 0.02, 0.002, lift=-0.004)
    panel(p, S, sign, "sign_face", [], 0.12, 0.004, lift=-0.020)
    # Nose: lower colour rises in a shallow smile; lamps are three flat bars in a dark blade with a round corner lamp.
    blade = {sg: dense(rounded([(sg * 0.52, 0.700 - z0), (sg * (uf - 0.06), 0.745 - z0), (sg * (uf - 0.06), 0.905 - z0), (sg * 0.60, 0.825 - z0)], 0.03, 5), 0.03) for sg in (-1, 1)}
    slots = [rrect(-0.46, 0.46, 0.555 - z0 + 0.045 * k, 0.578 - z0 + 0.045 * k, 0.010, 3) for k in range(4)]
    c.skin(-uf, uf, z0 + 0.004, 1.0, m.lower, [blade[1], blade[-1], *slots], step=(0.05, 0.12), hole_fold=0.03)
    x = S.pos(0, 0.3).x
    p.box((x - 0.10, -0.52, 0.52), (x - 0.07, 0.52, 0.74), BLACK, bevel=0.004)
    line = [(-uf + 0.004 + (2 * uf - 0.008) * k / 90, 1.0 - z0) for k in range(91)]  # the side line runs on round the nose
    panel(p, S, [(q, v - 0.013) for q, v in line] + [(q, v + 0.013) for q, v in reversed(line)], m.trim, [], (0.03, 0.02), 0.0040, 0.0, 0.001, lift=0.0040)
    for sg in (-1, 1):
        c.scrape(sg * (uf - 0.14), 0.62 - z0, 0.30, 9, STEEL, 0.05, 0.05)
        c.chips(sg * (uf - 0.12), 0.60 - z0, 0.05, 0.025, 10, RUST)
        c.scrape(sg * (uf - 0.10), 0.90 - z0, 0.22, 8, STEEL, 0.03, 0.03)
        for _n in range(6):  # stone chips low on the nose, and paint lost round the lamp blade and the screen corners
            c.chips(sg * p.rng.uniform(0.15, uf - 0.1), p.rng.uniform(0.09, 0.20), p.rng.uniform(0.004, 0.012), p.rng.uniform(0.004, 0.010), 5, RUST)
        c.chips(sg * (uf - 0.05), 0.93 - z0, 0.022, 0.012, 9, RUST)
        c.chips(sg * (uf - 0.035), 1.24 - z0, 0.010, 0.030, 8, RUST)
        c.run(sg * (uf - 0.035), 1.21 - z0, 0.16, 0.007, RUST)
        for q, h in ((uf - 0.03, 0.22), (0.62, 0.028), (0.25, 0.028)):
            c.run(sg * q, S.h - 0.012, h, 0.006, RUST)
    c.spatter(-uf, uf, 420, MUD, 0.10)
    c.flush_rivets()
    for sg in (-1, 1):
        panel(p, S, blade[sg], "transit_dark_glass", [], 0.05, 0.003, lift=-0.014)
        for k in range(3):
            y0 = 0.655 + 0.135 * k
            q = dense(rrect(*sorted((sg * y0, sg * (y0 + 0.105))), 0.755 + 0.008 * k - z0, 0.800 + 0.010 * k - z0, 0.012, 3), 0.03)
            panel(p, S, q, "transit_lamp_led", [], 0.04, 0.012, lift=-0.003)
            ribbon(p, S, q, 0.010, 0.006, CHROME, lift=-0.008)
        q, n = S.both(sg * (uf - 0.17), 0.825 - z0)
        lamp(p, q - n * 0.014, 0.044, "vehicle_lamp_amber", 0.01, bulb=False, sides=32, yaw=math.degrees(math.atan2(n.y, n.x)))
        a, b = S.both(sg * 0.10, 1.09 - z0), S.both(sg * 0.66, 1.62 - z0)
        wiper(p, a[0], b[0] + b[1] * 0.006, a[1])
        mirror(p, S.both(sg * (uf - 0.05), 2.30 - z0)[0], sg, 0.36)
    bumper(p, S, -uf + 0.02, uf - 0.02, 0.40, BLACK)
    plate(p, (m.a + 0.060, 0, 0.350), (0.50, 0.11), 1)


def mirror(p, q, sg, drop):
    p.tube([q, q + Vector((0.12, sg * 0.01, 0.03)), q + Vector((0.17, sg * 0.0, -0.05)), q + Vector((0.17, 0, -drop))], 0.012, BLACK, sides=10)
    k = q + Vector((0.155, 0, -drop * 0.72))
    p.box((k.x - 0.032, k.y - 0.085, k.z - 0.15), (k.x + 0.026, k.y + 0.085, k.z + 0.15), BLACK, bevel=0.022, segments=3)
    p.box((k.x - 0.0345, k.y - 0.072, k.z - 0.136), (k.x - 0.0315, k.y + 0.072, k.z + 0.136), "home_mirror", bevel=0.001)


def bumper(p, S, a, b, z, mat):
    prof = [(-0.075, -0.012), (0.075, -0.012), (0.080, 0.010), (0.056, 0.030), (0.036, 0.034), (0.024, 0.024), (-0.024, 0.024), (-0.036, 0.034), (-0.056, 0.030), (-0.080, 0.010)]
    pts, nn = S.path(dense([(a, z - S.z0), (b, z - S.z0)], 0.05, False), 0.020)
    sweep(p, pts, nn, prof, mat)


def tail(p, c, S, m):
    z0, L, r = S.z0, c.L, p.rng
    w = 0.98 * m.b / 1.25
    glass = dense(rrect(L - 0.66 * m.b, L + 0.66 * m.b, m.sill + 0.10 - z0, m.head - 0.06 - z0, 0.09, 7), 0.05)
    c.skin(L - w, L + w, m.belt, m.z1, m.upper, [glass], step=(0.08, 0.08), hole_fold=DEEP)
    ur = c.u(m.right[-1][1], 1)
    c.end_lining(ur, 2 * L - ur, (1.09 if m.electric else 0.78) - z0, m.z1 - z0, [wider(glass)], LINING, -0.050)
    panel(p, S, glass, GLASS, [], 0.12, lift=-0.010, thick=0.005)
    ribbon(p, S, glass, 0.032, 0.010, RUBBER)
    k = 0.55 * m.b
    louvres = [rrect(L + e * k * 0.46 - 0.20, L + e * k * 0.46 + 0.20, 0.72 - z0 + j * 0.042, 0.738 - z0 + j * 0.042, 0.007, 3) for e in (-1, 1) for j in range(7)] if m.electric else []
    t0, t1 = (1.07, 1.17) if m.electric else (m.belt - 0.08, m.belt - 0.001)
    c.skin(L - k, L + k, 0.60, t0, m.lower, louvres, step=(0.08, 0.08), hole_fold=0.014)
    c.skin(L - k, L + k, z0 + 0.004, 0.60, m.lower)
    c.skin(L - k, L + k, t0, t1, m.trim if m.electric else m.lower)
    if not m.electric:  # the waist rail runs right round the back
        ribbon(p, S, dense([(L - w - 0.004, m.belt - z0 + 0.018), (L + w + 0.004, m.belt - z0 + 0.018)], 0.04, False), 0.046, 0.014, m.trim, closed=False)
    c.spatter(L - w, L + w, 300 if m.electric else 600, MUD, 0.16)
    for e in (-1, 1):
        c.scrape(L + e * 0.6 * k, 0.70 - z0, 0.5, 8, STEEL, 0.02, 0.06)
        c.run(L + e * r.uniform(0.2, 0.9) * k, m.belt - 0.03 - z0, r.uniform(0.1, 0.25), 0.007, RUST)
    c.flush_rivets()
    if m.electric:
        c.skin(L - k, L + k, t1, m.belt, m.lower)
    p.box((-m.a + 0.10, -k, 0.62), (-m.a + 0.13, k, 1.08), BLACK, bevel=0.004)
    for sg in (-1, 1):
        c.skin(L + sg * k, L + sg * w, z0 + 0.004, m.belt, m.lower)
        mid = L + sg * (k + w) / 2
        for z, lens in ((m.belt - 0.10, "vehicle_lamp_amber"), (m.belt - 0.23, "vehicle_lamp_tail"), (m.belt - 0.36, "vehicle_reflector")):
            q, n = S.both(mid, z - z0)
            lamp(p, q + n * 0.002, 0.052, lens, 0.02, bulb=False, sides=24, yaw=math.degrees(math.atan2(n.y, n.x)), rim=CHROME)
    bumper(p, S, L - w - 0.22, L + w + 0.22, 0.48, BLACK)
    plate(p, (-m.a - 0.012, 0, m.belt - 0.22 if not m.electric else 0.60), (0.46, 0.12), -1)
    if not m.electric:  # a ladder to the roof rack
        x = -m.a - 0.075
        for y in (-0.98, -0.66):
            p.tube([(x + 0.09, y, 0.72), (x, y, 0.74), (x, y, m.top + 0.02), (x + 0.12, y, m.top + 0.16), (x + 0.32, y, m.top + 0.14)], 0.014, BLACK, sides=10)
        for j in range(7):
            p.tube([(x, -0.98, 0.86 + j * 0.27), (x, -0.66, 0.86 + j * 0.27)], 0.011, BLACK, sides=8)


def top(p, c, S, m):
    L = c.L
    c.roof(m.upper)
    pts, nn = S.path([(2 * L * k / 180, S.h - 0.004) for k in range(180)])
    sweep(p, pts, nn, [(-0.016, -0.003), (0.014, -0.003), (0.016, 0.014), (0.010, 0.016), (0.005, 0.006), (-0.016, 0.005)], m.upper, closed=True)
    if m.electric:
        # Battery pod: a low cowl with louvred flanks, bolted feet and a sweep-coloured fin line.
        a, b, h0, h1, w = 2.6, -3.4, m.top - 0.03, 3.11, 0.86
        rings = []
        for x, kx in ((a + 0.55, 0.05), (a + 0.35, 0.42), (a + 0.12, 0.86), (a - 0.10, 1.0), (b + 0.10, 1.0), (b - 0.10, 0.80), (b - 0.22, 0.10)):
            rings.append([(x, y * w * (0.90 + 0.10 * kx), h0 + (z * (h1 - h0)) * kx) for y, z in rounded([(-1, 0), (1, 0), (0.94, 1), (-0.94, 1)], 0.12, 6)])
        loft(p, rings, m.upper, smooth=45)
        for s in (-1, 1):
            for k in range(9):
                x = b + 0.45 + k * 0.58
                boxes(p, [((x + 0.22, s * (w * 0.977), 2.88 + 0.030 * j), (0.44, 0.030, 0.012), (s * 32, 0, 0)) for j in range(5)], BLACK, 0.0)
            p.box((b + 0.2, s * 0.80 - 0.012, h1 - 0.002), (a - 0.2, s * 0.80 + 0.012, h1 + 0.010), m.trim, bevel=0.004)
        for x in (4.3, -4.5):
            p.box((x - 0.34, -0.36, m.top - 0.03), (x + 0.34, 0.36, m.top + 0.035), "steel_black", bevel=0.02, segments=3)
    else:
        for x in (-2.7, -1.7, -0.7, 0.3):
            for s in (-1, 1):
                p.tube([(x, s * 0.92, S.lid(x, 0.92) - 0.02), (x, s * 0.92, m.top + 0.13)], 0.012, BLACK, sides=8)
            p.box((x - 0.018, -0.92, m.top + 0.02), (x + 0.018, 0.92, m.top + 0.045), BLACK, bevel=0.003)
        p.tube([(-2.9, -0.92, m.top + 0.13), (0.5, -0.92, m.top + 0.13), (0.5, 0.92, m.top + 0.13), (-2.9, 0.92, m.top + 0.13)], 0.014, BLACK, sides=10, closed=True)
        boxes(p, [((-1.2, -0.80 + 0.16 * k, m.top + 0.052), (3.2, 0.07, 0.014)) for k in range(11)], "wood_grey", 0.003, grain="x")
        for x in (1.6,):
            p.box((x - 0.30, -0.30, m.top - 0.03), (x + 0.30, 0.30, m.top + 0.04), m.upper, bevel=0.018, segments=3)
        for k in range(6):
            x = -2.75 + k * 1.1
            q = [(x, 0.98 * (i / 12 - 1), 0) for i in range(25)]
            sweep(p, [(x, y, S.lid(x, y) + 0.001) for x, y, _z in q], Vector((0, 0, 1)), pill(0.030, 0.006, 3, -0.003), m.upper)


def inside(p, c, S, m):
    u, L, z0, fl = c.u, c.L, S.z0, m.floor
    lo, t, hi = max(fl, m.wheel + m.arch + 0.03) - z0, m.head + 0.03 - z0, m.z1 - z0
    front, rear = m.right[0][0], m.right[-1][1]
    c.side_lining([(u(front, -1), lo), (u(rear, -1), lo), (u(rear, -1), hi), (u(front, -1), hi)], -1, LINING, -0.050)
    edge = [(u(front, 1), hi), (u(rear, 1), hi), (u(rear, 1), lo)]
    for a, b in reversed(m.doors):
        edge += [(u(b, 1), lo), (u(b, 1), t), (u(a, 1), t)] + ([(u(a, 1), lo)] if a < front - 0.01 else [])
    if m.doors[0][0] < front - 0.01:
        edge += [(u(front, 1), lo)]
    c.side_lining(edge[::-1], 1, LINING, -0.050)
    v1 = S.v_at(0.93)
    for k in (0, 1):
        panel(p, S, dense([(k * L, S.h), ((k + 1) * L, S.h), ((k + 1) * L, v1), (k * L, v1)], 0.12), LINING, [], (0.3, 0.08), 0.0, lift=-0.040, flip=True)
    zc = S.lid(0, m.b * 0.90) - 0.05
    p.box((rear, -m.b * 0.925, zc), (front - 0.15, m.b * 0.925, zc + 0.015), LINING, bevel=0.003)
    w, i0, r = m.b - 0.075, m.track - 0.26 - (0.10 if m.electric else 0.05), m.arch + 0.04
    pad = lambda cx, s: [(cx + r, s * w), (cx + r, s * i0), (cx - r, s * i0), (cx - r, s * w)]
    deck, yd = [(front - 0.08, -w * 0.8)], m.b - 0.42 - (0.0 if m.electric else 0.20)
    stops = sorted([("d", a, b) for a, b in m.doors] + [("w", cx + r, cx - r) for cx in m.axles], key=lambda q: -q[1])
    deck.append((front - 0.08, yd if m.electric else w * 0.9))
    for kind, a, b in stops:
        y = yd if kind == "d" else i0
        a = min(a + 0.02, front - 0.09)
        deck += [(a, w if deck[-1][1] > 0 and a < front - 0.1 else yd), (a, y), (b, y), (b, w)]
    deck += [(rear, w), (rear, -w)]
    for cx in reversed(m.axles):
        deck += pad(cx, -1)[::-1]
    deck.append((front - 0.4, -w))
    clean = [q for i, q in enumerate(deck) if math.dist(q, deck[i - 1]) > 0.004]
    p.extrude(clean, 0.03, "steel_grey", plane="xy", at=fl - 0.03, bevel=0.002)
    p.box((rear + 0.35, -0.24, fl), (front - 0.9, 0.24, fl + 0.006), RUBBER, bevel=0.002)
    for cx in m.axles:  # wheel boxes
        for s in (-1, 1):
            arc = lambda q: [(cx + q * math.cos(math.radians(g)), m.wheel + q * math.sin(math.radians(g))) for g in range(-12, 193, 8)]
            y0, y1 = sorted((s * (i0 + 0.004), s * (m.b - 0.02)))
            p.extrude(arc(r) + arc(r - 0.014)[::-1], y1 - y0, BLACK, plane="xz", at=y0, bevel=0.0)
            p.extrude(arc(r), 0.014, BLACK, plane="xz", at=s * i0 - 0.007, bevel=0.0)

    for s in (1, -1):  # kick panels close the wall between the lining and the floor
        stops = [(cx + r, cx - r) for cx in m.axles] + ([d for d in m.doors] if s > 0 else [])
        at = front - 0.1
        for a, b in [*sorted(stops, reverse=True), (rear, rear)]:
            if at - a > 0.08:
                p.box((a + 0.004, s * (m.b - 0.062) - 0.004, fl - 0.01), (at - 0.004, s * (m.b - 0.062) + 0.004, lo + z0 + 0.03), LINING, bevel=0.002)
                p.box((a + 0.004, s * (m.b - 0.075) - 0.006, fl), (at - 0.004, s * (m.b - 0.075) + 0.006, fl + 0.09), RUBBER, bevel=0.002)
            at = min(at, b)

    for cx in m.axles:  # and a cut plate closes it above each wheel box
        cut = [(cx + r * math.cos(math.radians(g)), m.wheel + r * math.sin(math.radians(g))) for g in range(0, 181, 10)]
        cut = [q for q in cut if q[1] > fl - 0.01]
        for s in (1, -1):
            p.extrude([(cx + r + 0.01, fl - 0.01), (cx + r + 0.01, lo + z0 + 0.03), (cx - r - 0.01, lo + z0 + 0.03), (cx - r - 0.01, fl - 0.01), *cut[::-1]], 0.008, LINING, plane="xz", at=s * (m.b - 0.062) - 0.004, bevel=0.0)

    def foot(x, y):
        z = fl
        for cx in m.axles:
            if abs(x - cx) < r and abs(y) > i0:
                z = max(z, m.wheel + math.sqrt(r * r - (x - cx) ** 2))
        return z
    wide = 0.86 if m.electric else 0.80
    for s, xs in ((1, m.seats_l), (-1, m.seats_r)):
        for x in xs:
            bench_seat(p, x, s * (m.b - 0.10 - wide / 2), fl, wide, m.seat, pitch_back=98, foot=foot)
    compact(p)
    y = m.b - 0.16
    cushion(p, (0.44, 2 * y, 0.09), m.seat, 0.03, 0.012, 0, 0, (m.back + 0.30, 0, fl + 0.36), seg=(4, 14, 2))
    cushion(p, (0.46, 2 * y, 0.07), m.seat, 0.03, 0.010, 0, 0, (m.back + 0.10, 0, fl + 0.66), (0, -98, 0), seg=(4, 14, 2))
    p.box((m.back + 0.08, -y, fl), (m.back + 0.48, y, fl + 0.36), "steel_grey", bevel=0.01)
    pole = "goods_yellow" if m.electric else STEEL
    y = m.b - 0.10 - wide - 0.03
    n = 5 if m.electric else 3
    for s in (-1, 1):
        x0, x1 = m.back + 0.55, front - (1.6 if m.electric else 1.35)
        p.tube([(x0, s * y, zc - 0.30), (x1, s * y, zc - 0.30)], 0.016, pole, sides=12)
        for k in range(n):
            x = x1 - (x1 - x0 - 0.1) * k / (n - 1)
            if s > 0 and any(b < x < a for a, b in m.doors):
                x = [b for a, b in m.doors if b < x < a][0] - 0.02
            p.tube([(x, s * y, fl), (x, s * y, zc)], 0.0165, pole, sides=8)
        for k in range(12 if m.electric else 6):
            grab(p, x0 + 0.3 + (x1 - x0 - 0.6) * k / (11 if m.electric else 5), s * y, zc - 0.315)
    for k in range(4 if m.electric else 2):
        x = rear + 1.0 + k * (front - rear - 2.2) / (3 if m.electric else 1)
        p.box((x - 0.45, -0.06, zc - 0.03), (x + 0.45, 0.06, zc), "plastic_white", bevel=0.010)
        p.box((x - 0.42, -0.045, zc - 0.036), (x + 0.42, 0.045, zc - 0.028), "vehicle_lamp_sign", bevel=0.002)
        if not m.electric:
            fan(p, x + 0.6, -0.55, zc, 1)
    # Driver: seat, half partition, dash, column.
    dx, dy = front - (1.22 if m.electric else 0.72), -(m.b - 0.55)
    cushion(p, (0.46, 0.48, 0.12), "vehicle_vinyl_black", 0.04, 0.015, 4, 0.005, (dx, dy, fl + 0.40))
    cushion(p, (0.62, 0.46, 0.10), "vehicle_vinyl_black", 0.04, 0.012, 4, 0.005, (dx - 0.20, dy, fl + 0.80), (0, -98, 0))
    p.cylinder((dx, dy, fl), (dx, dy, fl + 0.41), 0.07, BLACK, sides=20)
    x = dx - 0.42
    p.box((x - 0.015, -(m.b - 0.10), max(fl, foot(x, -m.b + 0.12))), (x + 0.015, dy + 0.30, fl + 0.95), "steel_grey", bevel=0.005)
    p.tube([(x, -(m.b - 0.13), fl + 0.95), (x, -(m.b - 0.16), zc - 0.2), (x, dy + 0.28, zc - 0.2), (x, dy + 0.28, fl + 0.95)], 0.013, pole, sides=10)
    uf, zd = c.u(front, 1), m.sill - (0.30 if m.electric else 0.24)
    rim = [(S.pos(k * uf / 16, zd + 0.1 - z0).x - 0.07, S.pos(k * uf / 16, zd + 0.1 - z0).y * 0.93) for k in range(-15, 16)]
    back = front - (0.05 if m.electric else 0.08)
    ends = [(back, -rim[-1][1])], [(back, rim[-1][1])]
    p.extrude([*ends[0], *rim, *ends[1]], 0.20 if m.electric else 0.24, "vehicle_vinyl_black", plane="xy", at=zd - 0.04, bevel=0.02)
    p.box((back - 0.10, dy - 0.27, zd + 0.02), (back + 0.06, dy + 0.27, zd + 0.24), "vehicle_vinyl_black", bevel=0.03, segments=3)
    steering_wheel(p, (back - 0.27, dy, zd + 0.24), 0.23, 32, spokes=4)
    if m.electric:
        p.box((back - 0.106, dy - 0.17, zd + 0.09), (back - 0.099, dy + 0.17, zd + 0.20), "transit_dark_glass", bevel=0.003)
    else:
        for k in range(3):
            place(p.lathe([(0, 0.0025), (0.042, 0.0025), (0.048, 0.008), (0.050, 0)], "vehicle_dial_face", sides=28), (back - 0.104, dy - 0.15 + 0.15 * k, zd + 0.14), (0, -90, 0))
        p.box((front - 0.62, -0.20, fl), (front + 0.05, 0.28, fl + 0.36), "vehicle_vinyl_black", bevel=0.07, segments=4)  # engine cover beside the driver


def chassis(p, S, m):
    a, b = m.a - 0.22, -m.a + 0.15
    for y in (-0.38, 0.38):
        p.box((b, y - 0.04, m.floor - 0.24), (a, y + 0.04, m.floor - 0.035), BLACK, bevel=0.008)
    p.box((b, -0.60 * m.b, m.floor - 0.034), (a, 0.60 * m.b, m.floor - 0.031), BLACK, bevel=0.0)
    x = m.axles[1]
    for side in (-1, 1):
        p.box((x + 1.0, side * (m.b - 0.55) - 0.24, 0.30), (x + 2.3, side * (m.b - 0.55) + 0.24, m.floor - 0.05), "steel_black" if side < 0 else "iron_dark", bevel=0.05, segments=4)
    k = m.wheel / 0.48
    for i, cx in enumerate(m.axles):
        p.cylinder((cx, -m.track + 0.1, m.wheel), (cx, m.track - 0.1, m.wheel), 0.060 * k, BLACK, sides=20)
        for s in (-1, 1):
            wheel(p, (cx, s * m.track, m.wheel), s, m.wheel, 0.260 * k)
            if i:
                place(tread(p, m.wheel, 0.270 * k, 0.24 * k, s, ribs=False), (cx, s * (m.track - 0.29 * k), m.wheel))
            for j in range(4):
                w = 0.52 - j * 0.10
                p.tube([(cx - w, s * 0.55, m.wheel + 0.15 - j * 0.013), (cx, s * 0.55, m.wheel + 0.075 - j * 0.013), (cx + w, s * 0.55, m.wheel + 0.15 - j * 0.013)], 0.008, BLACK, sides=6)
    p.lathe([(0, 0.15), (0.10, 0.13), (0.16, 0.07), (0.17, 0), (0.16, -0.07), (0.10, -0.13), (0, -0.15)], BLACK, sides=28, origin=(m.axles[1], 0, m.wheel))


def wheels_cm(m):
    return [(round(x * 100, 1), round(s * m.track * 100, 1), m.wheel * 100) for x in m.axles for s in (1, -1)]


@piece("kit.transit.minibus", replaces="new", wheels_cm=wheels_cm(MINI), envelope_cm=[720, 226, 286])
def _(p):
    slim(p, 1)
    bus(p, MINI)


@piece("kit.transit.city_bus", replaces="kit.vehicle.city_bus_static where a full 12 m bus is wanted", wheels_cm=wheels_cm(CITY), envelope_cm=[1200, 260, 312])
def _(p):
    slim(p, 1)
    bus(p, CITY)
