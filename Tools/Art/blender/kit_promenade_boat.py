"""The river ferry: an electric catamaran of our own design. Faces +X; pivot on the waterline, middle of the ship; port side is +Y.

SIZES [E] of the design: length 24.0 m, beam 7.8 m, draught 0.95 m, hulls 1.9 m wide with 5.8 m between their middles, main deck 1.25 m above
water, cabin 2.15 m high inside, roof at 3.75 m, mast to 6.0 m. 56 seats, a bay for two wheelchairs. Close in size to the small electric
catamarans that began on this river in the 2020s, but no copy of one.
Shell, glass, lamps, doors, ramp and wake are pieces of their own. The cabin's furniture is in kit_promenade_cabin.py.
"""
import math

from kit_landmark_lib import PI, lerp, make
from kit_promenade_lib import TEAK, solid

HULL, BLUE, GOLD, MASK, LINING = "prom_hull_white", "prom_hull_indigo", "prom_hull_marigold", "prom_mask", "prom_lining"
RUBBER, STEEL, ALU = "prom_rubber", "prom_steel", "prom_hull_white"
DECK, FLOOR, CEIL = 1.25, 1.27, 3.42
AFT, MID = -7.6, 3.6                      # after wall of the cabin; where its sides begin to curve
DOOR = (-3.75, -2.25)                     # the side doors, clear width 1.5 m
SILL, HEAD = 1.98, 3.02


def table(z, rows):
    for (a, p), (c, q) in zip(rows, rows[1:]):
        if z <= c:
            return lerp(p, q, max(0, (z - a) / (c - a)))
    return rows[-1][1]


WIDE = lambda z: table(z, [(1.10, 3.80), (1.98, 3.74), (3.02, 3.60), (3.22, 3.54), (3.38, 3.44), (3.50, 3.26)])
NOSE = lambda z: table(z, [(1.10, 10.75), (1.60, 10.62), (1.98, 10.30), (3.02, 8.55), (3.22, 8.18), (3.38, 7.86), (3.50, 7.50)])


def plan(u, z, inside=0.0):
    """A point of the cabin wall. u: 0..1 starboard side aft to front, 1..2 round the nose, 2..3 port side front to aft, 3..4 the after wall."""
    w, n, a = WIDE(z) - inside, NOSE(z) - inside * 1.4, AFT + inside
    if u <= 1:
        return (lerp(a, MID, u), -w, z)
    if u <= 2:
        t = (u - 1) * PI - PI / 2
        c, s = math.cos(t), math.sin(t)
        return (MID + (n - MID) * abs(c) ** (2 / 2.7), w * math.copysign(abs(s) ** (2 / 2.7), s), z)
    if u <= 3:
        return (lerp(MID, a, u - 2), w, z)
    return (a, lerp(w, -w, u - 3), z)


def half(x, z):
    """Half the width of the cabin at a given place."""
    t = max(0, (x - MID) / (NOSE(z) - MID))
    return WIDE(z) * max(0, 1 - t ** 2.7) ** (1 / 2.7)


def girth(ring):
    """Running length round a closed ring, one entry more than it has points."""
    out = [0.0]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        out.append(out[-1] + math.dist(p, q))
    return out


def skin(b, rows, mat, flip=False):
    """A lofted face; rows run left to right as seen from outside and climb. UV in metres."""
    us, vs = [0.0], [0.0]
    for p, q in zip(rows[0], rows[0][1:]):
        us.append(us[-1] + math.dist(p, q))
    m = len(rows[0]) // 2
    for p, q in zip(rows, rows[1:]):
        vs.append(vs[-1] + math.dist(p[m], q[m]))
    if flip:
        rows, us = [r[::-1] for r in rows], us[::-1]
    b.grid(rows, mat, us, vs)


U_S = lambda x: (x - AFT) / (MID - AFT)
U_P = lambda x: 2 + (MID - x) / (MID - AFT)
POSTS = [AFT, -5.55, DOOR[0], DOOR[1], -.35, 1.60, MID]
UB = [U_S(x) for x in POSTS] + [1.22, 1.38, 1.5, 1.62, 1.78] + [U_P(x) for x in POSTS[::-1]] + [3.41, 3.59, 4.0]
ZB = [1.10, 1.52, 1.60, 1.76, SILL, HEAD, 3.10, 3.22, 3.38, 3.50]
KEYS = list(range(len(UB) - 1))
SIDE_DOORS = (2, 14)
AFT_DOOR = len(UB) - 3


def cell(i, k):
    """What closes the piece of wall between posts i, i+1 and heights k, k+1."""
    z = (ZB[k] + ZB[k + 1]) / 2
    if i in SIDE_DOORS + (AFT_DOOR,) and FLOOR - .2 < z < 3.05:
        return "open" if z > 1.2 else "solid"
    return "glass" if SILL < z < HEAD else "solid"


def paint(z):
    if 1.60 < z < 1.76:
        return BLUE
    if 1.52 < z < 1.60:
        return GOLD
    return MASK if SILL < z < 3.10 else HULL


def _span(b, i):
    n = 1 if b.far else 5 if 1 <= UB[i] < 2 else 1
    return [lerp(UB[i], UB[i + 1], j / n) for j in range(n + 1)]


POST = .045                               # half a window post, in metres along the wall


def _inset(i, by):
    """The two ends of a window in u, drawn in from the posts by the given metres."""
    a, c = UB[i], UB[i + 1]
    k = by / math.dist(plan(a, 2.5), plan(c, 2.5)) * (c - a)
    return a + k, c - k


def shell(b):
    far = b.far
    for i in KEYS:
        for k in range(len(ZB) - 1):
            z0, z1 = ZB[k], ZB[k + 1]
            kind = "solid" if far else cell(i, k)
            if kind == "open":
                continue
            us = _span(b, i)
            zs = [z0, z1]
            if kind == "solid":
                skin(b, [[plan(u, z) for u in us] for z in zs], paint((z0 + z1) / 2))
                if not far and z1 > FLOOR - .1 and z0 < CEIL:
                    skin(b, [[plan(u, max(z, FLOOR - .02) if z < CEIL else CEIL + .02, .08) for u in us] for z in zs], LINING, True)
                continue
            # a window: a black frame round the glass, reveals to the lining, and the lining's own frame
            a, c = _inset(i, POST)
            ui = [lerp(a, c, j / (len(us) - 1)) for j in range(len(us))]
            lo, hi = SILL + .05, HEAD - .05
            for side, m, flip in ((0.0, MASK, False), (.08, LINING, True)):
                skin(b, [[plan(u, z0, side) for u in us], [plan(u, lo, side) for u in ui]], m, flip)
                skin(b, [[plan(u, hi, side) for u in ui], [plan(u, z1, side) for u in us]], m, flip)
                skin(b, [[plan(us[0], z0, side), plan(a, lo, side)], [plan(us[0], z1, side), plan(a, hi, side)]], m, flip)
                skin(b, [[plan(c, lo, side), plan(us[-1], z0, side)], [plan(c, hi, side), plan(us[-1], z1, side)]], m, flip)
            skin(b, [[plan(u, lo, 0) for u in ui], [plan(u, lo, .08) for u in ui]], MASK)
            skin(b, [[plan(u, hi, .08) for u in ui], [plan(u, hi, 0) for u in ui]], MASK)
            skin(b, [[plan(a, lo, 0), plan(a, lo, .08)], [plan(a, hi, 0), plan(a, hi, .08)]], MASK, False)
            skin(b, [[plan(c, lo, .08), plan(c, lo, 0)], [plan(c, hi, .08), plan(c, hi, 0)]], MASK, False)
    if not far:                                                         # door frames
        for i in SIDE_DOORS + (AFT_DOOR,):
            top = 3.10
            for u, turn in ((UB[i], False), (UB[i + 1], True)):
                zs = [DECK - .15, 1.6, SILL, HEAD, top]
                skin(b, [[plan(u, z, 0), plan(u, z, .08)] if not turn else [plan(u, z, .08), plan(u, z, 0)] for z in zs], STEEL)
            skin(b, [[plan(u, top, .08) for u in UB[i:i + 2]], [plan(u, top, 0) for u in UB[i:i + 2]]], STEEL)
            skin(b, [[plan(u, FLOOR + .004, -.03) for u in UB[i:i + 2]], [plan(u, FLOOR + .004, .12) for u in UB[i:i + 2]]], STEEL)
    # roof: the wall's top edge drawn in to the middle line, slightly crowned
    ring = [plan(u, 3.50) for i in KEYS for u in _span(b, i)[:-1]]
    ts = (0, .06, .2, .5, .97) if not far else (0, .3, .97)
    crown = lambda p, t: (lerp(p[0], min(max(p[0], AFT + .8), 5.6), t), p[1] * (1 - t), 3.50 + .21 * (1 - (1 - t) ** 2.6))
    b.grid([[crown(p, t) for p in ring] for t in ts], HULL, girth(ring), [t * 3.2 for t in ts], closed=True)
    if not far:                                                         # floor and ceiling
        us = [u for i in KEYS for u in _span(b, i)[:-1]]
        b.poly([(x, y, FLOOR) for x, y, _ in (plan(u, FLOOR, .08) for u in us)], "prom_sole", (0, 1))
        b.poly([(x, y, CEIL) for x, y, _ in (plan(u, CEIL, .08) for u in us)][::-1], LINING, (0, 1))


# ------------------------------------------------------------------ hulls and platform
def hull(b, mid):
    """One slim hull, round-bilged, with a nearly upright stem that parts the water instead of riding over it."""
    n = 8 if b.far else 30
    levels = [-.95, -.86, -.62, -.25, .08, .20, .42, .80, 1.04]
    form = [0.0, .42, .74, .92, .975, .985, 1.0, 1.0, 1.0]

    def at(s, j, side):
        z = levels[j]
        tip = 11.55 + .55 * (z + .95) / 2
        stern = max(0, (.10 - s) / .10)
        fore = max(0, (s - .50) / .50)
        thick = (1 - fore ** 2.3) * (1 - .10 * stern)
        rise = .42 * stern ** 1.5 * max(0, -z) + .25 * fore ** 7 * max(0, -z)
        x = lerp(-11.9, tip, s)
        return (x, mid + side * max(.012, .95 * form[j] * thick), z + rise)

    ss = [i / n for i in range(n + 1)]
    ss = [s ** .86 for s in ss]                                         # stations lie closer together at the bow
    for j in range(len(levels) - 1):
        z = (levels[j] + levels[j + 1]) / 2
        m = "prom_antifoul" if z < .08 else BLUE if z < .20 else HULL
        skin(b, [[at(s, q, -1) for s in ss] for q in (j, j + 1)], m)
        skin(b, [[at(s, q, 1) for s in ss[::-1]] for q in (j, j + 1)], m)
        skin(b, [[at(0, q, 1), at(0, q, -1)] for q in (j, j + 1)], m)
        skin(b, [[at(1, q, -1), at(1, q, 1)] for q in (j, j + 1)], m)
    top = len(levels) - 1
    b.poly([at(s, top, -1) for s in ss] + [at(s, top, 1) for s in ss[::-1]], "prom_nonskid", (0, 1))
    if not b.far:                                                       # rudder and a shrouded screw
        b.box((-12.05, mid - .03, -.90), (-11.62, mid + .03, -.10), STEEL, .02)
        ring = [(-11.35, mid + .30 * math.cos(2 * PI * i / 20), -.62 + .30 * math.sin(2 * PI * i / 20)) for i in range(20)]
        b.tube(ring, .035, STEEL, 6, closed=True)


def platform(b):
    """The deck that joins the hulls: sides, a fairing under the nose, the underside, and what one sees of the deck fore and aft."""
    def edge(u, z):
        w = 3.80 + .10 * min(1, (z - .5) / .35)
        n = table(z, [(.50, 8.8), (.72, 10.6), (.95, 11.25), (1.25, 11.35)])
        if u <= 1:
            return (lerp(-11.7, MID, u), -w, z)
        if u <= 2:
            t = (u - 1) * PI - PI / 2
            c, s = math.cos(t), math.sin(t)
            return (MID + (n - MID) * abs(c) ** (2 / 3.2), w * math.copysign(abs(s) ** (2 / 3.2), s), z)
        return (lerp(MID, -11.7, u - 2), w, z)
    m = 6 if b.far else 26
    us = [0, .3, .6] + [1 + i / m for i in range(m + 1)] + [2.4, 2.7, 3.0]
    ring = [edge(u, .5) for u in us]
    zs = [.50, .60, .72, .86, .95, DECK - .02]
    b.grid([[edge(u, z) for u in us] for z in zs], HULL, girth(ring), zs, closed=True)
    b.poly([edge(u, .5) for u in us][::-1], HULL, (0, 1))
    b.poly([edge(u, DECK - .02) for u in us], "prom_nonskid", (0, 1))
    belt = [(*edge(u, 1.0)[:2], 0) for u in us]
    b.sweep([p[:2] for p in belt], [(-.02, .96), (.05, .97), (.085, 1.0), (.085, 1.10), (.05, 1.13), (-.02, 1.14)], RUBBER, True)
    if not b.far:
        b.sweep([p[:2] for p in belt], [(-.03, 1.18), (.02, 1.18), (.03, 1.20), (.03, 1.25), (.02, 1.262), (-.06, 1.262), (-.06, 1.22)], STEEL, True)
        for i in range(17):                                             # teak planks on the open deck aft
            y = -3.55 + i * .42
            b.box((-11.5, y, DECK - .02), (AFT - .02, y + .41, DECK + .014), "prom_sole", .004, ("-z",))


# ------------------------------------------------------------------ what stands on deck and roof
def cleat(b, x, y, z, yaw=0):
    with b.at(x, y, z, yaw):
        b.box((-.10, -.045, 0), (.10, .045, .015), STEEL, .004, ("-z",))
        for s in (-.045, .045):
            b.tube([(s, 0, .01), (s, 0, .07)], .013, STEEL, 8)
        b.tube([(-.15, 0, .085), (-.07, 0, .072), (.07, 0, .072), (.15, 0, .085)], [.009, .015, .015, .009], STEEL, 8)


def rail(b, pts, high=1.05, bars=(.35, .70), gap=1.2):
    """A steel rail along a plan line, each corner a post."""
    for p, q in zip(pts, pts[1:]):
        n = max(1, round(math.dist(p, q) / gap))
        for i in range(n + (q == pts[-1])):
            x, y = lerp(p[0], q[0], i / n), lerp(p[1], q[1], i / n)
            b.tube([(x, y, 0), (x, y, high)], .019, STEEL, 8)
            b.box((x - .045, y - .045, 0), (x + .045, y + .045, .012), STEEL, .003, ("-z",))
    b.tube([(x, y, high) for x, y in pts], .024, STEEL, 10)
    for z in bars:
        b.tube([(x, y, high * z) for x, y in pts], .011, STEEL, 6)


def outfit(b):
    far = b.far
    # canopy over the after deck
    top = [(-11.35, -3.20), (AFT + .5, -3.20), (AFT + .5, 3.20), (-11.35, 3.20)]
    b.sweep(top, [(-.3, 3.44), (.02, 3.44), (.09, 3.48), (.10, 3.54), (.05, 3.60), (-.2, 3.64), (-2.0, 3.70)], HULL, True)
    b.poly([(x, y, 3.445) for x, y in top][::-1], LINING, (0, 1))
    for y in (-3.05, 3.05):
        for x in (-11.15, -9.4):
            b.tube([(x, y, DECK), (x + .16, y, 3.46)], .040, HULL, 6 if far else 12)
    # solar roof
    for i in range(7):
        for y in (-1.72, 0, 1.72):
            x = -6.9 + i * 1.62
            if x > 3 and y:
                continue
            z = 3.735 - abs(y) * .035 if y else 3.755
            b.box((x - .77, y - .82, z), (x + .77, y + .82, z + .035), STEEL if not far else "prom_solar", .006, ("-z",))
            if not far:
                b.poly([(x - .75, y - .80, z + .0365), (x + .75, y - .80, z + .0365), (x + .75, y + .80, z + .0365), (x - .75, y + .80, z + .0365)], "prom_solar", (0, 1))
                for k in range(1, 6):
                    b.box((x - .75, y - .80 + k * .267 - .002, z + .036), (x + .75, y - .80 + k * .267 + .002, z + .0385), STEEL, 0, ("-z",))
    # a raked mast over the helm
    for y in (-.75, .75):
        b.tube([(4.9, y * 1.35, 3.62), (4.45, y, 4.45), (4.15, y * .35, 4.75)], .055, HULL, 6 if far else 12)
    b.tube([(4.15, -.27, 4.75), (4.15, .27, 4.75)], .055, HULL, 6 if far else 12)
    b.tube([(4.15, 0, 4.75), (4.05, 0, 5.75)], .028, HULL, 8)
    if far:
        return
    with b.at(4.15, 0, 4.80):
        b.lathe([(.05, 0), (.27, .03), (.30, .07), (.30, .17), (.26, .22), (.001, .24)], HULL, 24)
        b.lathe([(.05, 0), (.001, 0)], HULL, 24)
    for y in (-.72, .72):                                               # horn and searchlight
        with b.at(5.0, y, 3.70):
            b.lathe([(.03, 0), (.03, .10), (.10, .12), (.10, .30), (.001, .31)], STEEL, 16)
    # after deck: rail with a gate, two benches, cleats, the energy pack in its housing
    with b.at(0, 0, DECK + .012):
        rail(b, [(AFT - .15, -3.72), (-11.55, -3.72), (-11.55, 3.72), (AFT - .15, 3.72)])
    for s in (-1, 1):
        for k in range(5):
            y = s * (3.12 + k * .085)
            b.box((-10.7, y - .038, DECK + .43), (-8.3, y + .038, DECK + .455), TEAK, .006)
        for k in range(4):
            b.box((-10.7, s * (3.55 + k * .012) - .012, DECK + .52 + k * .085), (-8.3, s * (3.55 + k * .012) + .012, DECK + .59 + k * .085), TEAK, .005)
        for x in (-10.5, -9.5, -8.5):
            b.tube([(x, s * 3.10, DECK + .41), (x, s * 3.50, DECK + .41), (x, s * 3.58, DECK + .86)], .018, STEEL, 8)
            b.tube([(x, s * 3.30, DECK), (x, s * 3.30, DECK + .41)], .022, STEEL, 8)
        for x in (-11.1, 10.35):
            cleat(b, x, s * (3.35 if x < 0 else 2.55), DECK + (.014 if x < 0 else -.02))
        with b.at(5.2, s * (half(5.2, 3.5) - .22), 3.50):                                 # side lights in their screens
            b.box((-.16, min(0, s * .16), 0), (.12, max(0, s * .16), .16), MASK, .01)
    with b.at(-11.0, 0, DECK + .014, -90):
        b.box((-.85, -.34, 0), (.85, .34, .66), HULL, .05, ("-z",))
        b.box((-.70, -.355, .12), (.70, -.33, .54), "renew_iron_paint", .012, ("+y",))
        b.box((-.62, -.366, .18), (.62, -.35, .48), "renew_still_glass", .006, ("+y",))
        for i in range(3):
            b.box((-.54, -.3685, .235 + i * .088), (.54, -.365, .243 + i * .088), "renew_still_thread", 0, ("+y",))
    # foredeck rail, wipers, door rails
    with b.at(0, 0, DECK - .02):
        rail(b, [(9.35, -2.98), (10.40, -2.42), (11.02, -1.55), (11.12, 0), (11.02, 1.55), (10.40, 2.42), (9.35, 2.98)], .72, (.5,), 1.0)
    for u in (1.36, 1.46, 1.54):
        p, q = plan(u, 2.02, -.03), plan(u + .035, 2.72, -.03)
        b.tube([p, plan(u + .02, 2.4, -.05), q], .008, MASK, 6)
    for s in (-1, 1):
        for z in (1.36, 3.13):
            y = s * (WIDE(z) + .045)
            b.box((DOOR[0] - 1.6, min(y, y + s * .03), z), (DOOR[1] + .05, max(y, y + s * .03), z + .045), STEEL, .006)


def exterior(b):
    for s in (-1, 1):
        hull(b, s * 2.9)
    platform(b)
    shell(b)
    outfit(b)


_body = [("box", (-11.7, -3.9, .5), (11.0, 3.9, DECK + .02)), ("box", (-11.9, -3.85, -.95), (11.5, -1.95, .5)), ("box", (-11.9, 1.95, -.95), (11.5, 3.85, .5)), ("box", (AFT, -3.6, CEIL), (8, 3.6, 3.75))]
_body += [("box", (a, min(s * 3.6, s * 3.8), DECK), (c, max(s * 3.6, s * 3.8), CEIL)) for s in (-1, 1) for a, c in ((AFT, DOOR[0]), (DOOR[1], 5.6))]
_body += [("box", (AFT - .05, a, DECK), (AFT + .1, c, CEIL)) for a, c in ((-3.7, -.65), (.65, 3.7))] + [("box", (8.0, -3.4, DECK), (10.6, 3.4, 2.1)), ("box", (5.55, -3.6, DECK), (5.65, -.45, 2.4)), ("box", (5.55, .45, DECK), (5.65, 3.6, 2.4))]
_body += [("box", (-11.6, s * 3.72 - .05, DECK), (AFT, s * 3.72 + .05, 2.3)) for s in (-1, 1)] + [("box", (-11.6, -3.7, DECK), (-11.5, 3.7, 2.3))]
solid(make("ferry_body", exterior, exterior), *_body)


def glass(b):
    """One pane in every window, 6 mm thick by its two faces."""
    for i in KEYS:
        if cell(i, ZB.index(SILL)) != "glass":
            continue
        us = _span(b, i)
        a, c = _inset(i, POST)
        ui = [lerp(a, c, j / (len(us) - 1)) for j in range(len(us))]
        for d, flip in ((.030, False), (.036, True)):
            skin(b, [[plan(u, z, d) for u in ui] for z in (SILL + .05, 2.5, HEAD - .05)], "prom_glass_cabin", flip)


make("ferry_glass", glass)


def door(side):
    """A sliding leaf for the side doors. Pivot: threshold, middle of the door, on the wall. Slides 1.55 m aft, outside the wall."""
    i = SIDE_DOORS[side]
    y0 = -WIDE(FLOOR) if side == 0 else WIDE(FLOOR)
    mid = sum(DOOR) / 2

    def leaf(b, pane=False):
        a, c = UB[i], UB[i + 1]
        grow = .05 / 1.5 * (c - a)
        a, c = a - grow, c + grow
        lo, hi, z0, z1 = a + .20 * (c - a), c - .20 * (c - a), 1.30, 3.12
        g = lambda u, z, d: tuple(v - o for v, o in zip(plan(u, z, d), (mid, y0, FLOOR)))
        w0, w1 = 1.72, 2.92
        if pane:
            for d, flip in ((-.030, False), (-.024, True)):
                skin(b, [[g(u, z, d) for u in (lo, hi)] for z in (w0, w1)], "prom_glass_cabin", flip)
            return
        zs = [z0, 1.52, 1.60, w0]
        for d, flip in ((-.050, False), (-.008, True)):
            for p, q in zip(zs, zs[1:]):
                skin(b, [[g(u, z, d) for u in (a, c)] for z in (p, q)], HULL if flip or (p + q) / 2 < 1.52 else GOLD if (p + q) / 2 < 1.6 else BLUE, flip)
            m = MASK if not flip else HULL
            skin(b, [[g(u, z, d) for u in (a, c)] for z in (w1, z1)], m, flip)
            skin(b, [[g(u, z, d) for u in (a, lo)] for z in (w0, w1)], m, flip)
            skin(b, [[g(u, z, d) for u in (hi, c)] for z in (w0, w1)], m, flip)
        for z, up in ((z0, False), (w0, True), (w1, False), (z1, True)):
            p, q = (a, c) if z in (z0, z1) else (lo, hi)
            skin(b, [[g(u, z, -.05) for u in (p, q)], [g(u, z, -.008) for u in (p, q)]], RUBBER, not up)
        for u, right in ((a, False), (lo, True), (hi, False), (c, True)):
            r = (z0, z1) if u in (a, c) else (w0, w1)
            skin(b, [[g(u, z, -.05), g(u, z, -.008)] for z in r], RUBBER, not right)
        u = lo - .10 * (c - a)
        for d in (-.095, .03):
            b.tube([g(u, 2.02, d * .4), g(u, 2.02, d), g(u, 2.55, d), g(u, 2.55, d * .4)], .013, STEEL, 8)
    return leaf


for _s, _n in enumerate(("starboard", "port")):
    make("ferry_door_" + _n, door(_s))
    make("ferry_door_%s_glass" % _n, lambda b, s=_s: door(s)(b, True))


def door_aft(s, pane=False):
    """A leaf of the after door; pivot on its hinge at the threshold, outside to -Y. The leaf runs along s * X."""
    def fn(b):
        box = lambda x0, x1, z0, z1: [(min(s * x0, s * x1), z0), (max(s * x0, s * x1), z0), (max(s * x0, s * x1), z1), (min(s * x0, s * x1), z1)]
        if pane:
            q = box(.12, .55, .74, 1.69)
            b.poly([(x, -.018, z) for x, z in q], "prom_glass_cabin")
            b.poly([(x, -.012, z) for x, z in q[::-1]], "prom_glass_cabin")
            return
        b.prism(box(.01, .655, .02, 1.82), -.04, 0, HULL, [box(.13, .54, .75, 1.68)], True)
        for y in (-.04, .0):
            d = y - .05 if y else .05
            b.tube([(s * .60, y, .92), (s * .60, d, .92), (s * .60, d, 1.22), (s * .60, y, 1.22)], .012, STEEL, 8)
    return fn


for _s, _n in ((1, "left"), (-1, "right")):
    make("ferry_door_aft_" + _n, door_aft(_s))
    make("ferry_door_aft_%s_glass" % _n, door_aft(_s, True))


def ramp(b):
    """The boarding ramp, 1.4 m wide and 1.7 m long, lying level. Pivot: middle of its hinge at the deck edge; it leads to -Y."""
    b.box((-.70, -1.70, -.045), (.70, -.03, -.005), STEEL, .006)
    for i in range(12):
        b.box((-.60, -1.62 + i * .135, -.006), (.60, -1.55 + i * .135, .002), "prom_nonskid", .001, ("-z",))
    for x in (-.68, .68):
        b.box((x - .02, -1.70, -.04), (x + .02, -.03, .055), GOLD, .008)
        b.tube([(x, -.10, .05), (x, -.10, .95), (x, -1.45, .95), (x, -1.45, .05)], .018, STEEL, 8)
    b.tube([(-.70, 0, -.02), (.70, 0, -.02)], .028, STEEL, 10)


solid(make("ferry_ramp", ramp), ("box", (-.7, -1.7, -.05), (.7, 0, 0)))


def wake(b):
    """Foam behind and beside the two hulls: a thin lacy sheet on the water, a part of its own for the water material."""
    for s in (-1, 1):
        for side in (-1, 1):
            rows = []
            for t in (0, 1):
                rows.append([(11.6 - i * 1.15, s * 2.9 + side * ((.10 if i < 1 else .97 - .5 * math.exp(-i * .5)) + t * (.05 + .20 * abs(math.sin(i * 1.7 + s)) * min(1, i / 4))), .015) for i in range(21)])
            skin(b, rows, "prom_foam", side < 0)
        for i in range(26):
            x, y = -12.0 - i * .62, s * 2.9 + b.rng.gauss(0, .22 + i * .035)
            r = b.rng.uniform(.12, .42) * (1 - i / 34)
            b.poly([(x + r * 1.9 * math.cos(a) * b.rng.uniform(.7, 1.2), y + r * math.sin(a) * b.rng.uniform(.7, 1.2), .012) for a in [2 * PI * k / 9 for k in range(9)]], "prom_foam", (0, 1))


make("ferry_wake", wake)
