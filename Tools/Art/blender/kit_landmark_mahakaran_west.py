"""The west corner of the old secretariat and the open carriage way in its north range.

West corner (Docs/Kolkata/MAHAKARAN_STUDY.md, "West corner"): an eight-sided block under a round slate dome stands beside the west pavilion.
Its three street faces are measured from one photo whose camera was solved on the pavilion; the sides no photo shows repeat them (estimate).
The carriage way follows the owner's rear pictures; its place follows the mapped court behind it.
"""
import math

import kit_landmark_mahakaran as mk
import kit_landmark_mahakaran_hall as inside
import kit_landmark_secretariat as sec
from kit_landmark_lib import PI, op
from kit_landmark_mahakaran import WOOD, pier, strips
from kit_landmark_parts import IRON, RED, TRIM, architrave, ceiling_lamp, hang, rail, rustic, scroll_rail

# front frame, metres: x along the front from the west end, y into the building. From the north-east round by the west to the pavilion's side.
RING = [(-3.1, 26.2), (-17.88, 26.2), (-23.70, 20.38), (-23.70, 11.05), (-17.88, 5.23), (-8.52, 5.23), (-2.75, 10.85), (0.0, 10.85)]
MID = (-13.2, 15.72)
GRANITE = "renew_granite"


def eight(a):
    """A regular eight-sided ring round the dome, a from middle to side."""
    r = a / math.cos(PI / 8)
    return [(MID[0] + r * math.cos(PI / 8 + PI / 4 * k), MID[1] + r * math.sin(PI / 8 + PI / 4 * k)) for k in range(8)]


def face(w, L, n, doors=()):
    """n wide bays as the wings have them, but glazed on the second floor: white casements under the louvred head, a scroll panel before them."""
    s = L / n
    mids = [(i + .5) * s for i in range(n)]
    rows = [sec.wing_bay(w, x, door=i in doors) for i, x in enumerate(mids)]
    for k, (z0, z1) in enumerate(((0, sec.STRING), (sec.STRING, 10.9), (10.9, sec.A1 + .02))):
        w.wall(0, L, z0, z1, [r[k] for r in rows], RED, .74 if k == 2 else .55, RED)
    for x in mids:
        sec.sash(w, op(x, 2.06, sec.F2, 2.78), 0, .4, .60, 3)
        w.poly([(x - 1.03, .58, sec.F2 + 2.7), (x + 1.03, .58, sec.F2 + 2.7), (x + 1.03, .58, 15.3), (x - 1.03, .58, 15.3)], sec.CARD)
    for i in range(n + 1):
        end = i in (0, n)
        wd = .60 if end else .92
        x = min(max(i * s, .33), L - .33)
        rustic(w, max(0, i * s - .60), min(L, i * s + .60), .56, 2.9, RED, .46, .08)
        w.box((x - wd / 2 - .02, -.34, sec.F1), (x + wd / 2 + .02, .02, 6.35), RED, .025, ("+y",))
        for q, z0, z1 in ((.10, 6.35, 6.55), (.05, 6.55, 6.95), (.09, 6.95, 7.10), (.02, 7.10, 7.30)):
            w.box((x - wd / 2 - q, -.24 - q, z0), (x + wd / 2 + q, .02, z1), TRIM, .03, ("+y",))
        pier(w, x, wd, 7.30, sec.A1, .22, 1.02, 0)
    strips(w, .1, L - .1, 4.52, .28)


def nook(w, L):
    """The one narrow bay between the pavilion's side and the eight-sided block."""
    x = L / 2
    g, f1, f2 = op(x, 1.5, .9, 1.9, .75), op(x, 1.5, 6.10, 2.7, .75), op(x, 1.5, sec.F2, 2.75, .75)
    for (z0, z1), o in zip(((0, sec.STRING), (sec.STRING, 10.9), (10.9, sec.A1 + .02)), (g, f1, f2)):
        w.wall(0, L, z0, z1, [o], RED, .6, RED)
        w.trim(sec.ring_of(o), architrave(.30, .10), RED)
        t = o["z"] + o["h"] + o["rise"]
        w.prism([(x - .13, t), (x + .13, t), (x + .20, t + .55), (x - .20, t + .55)], -.22, .02, TRIM)
    sec.grid(w, g, 0)
    for o in (f1, f2):
        sec.sash(w, op(x, 1.5, o["z"], o["h"] - .02), 0, .4, .5, 3)
        w.put(sec.arch_louvre(1.5), x, .40, o["z"] + o["h"])
    rail(w, [(x - .75, .10), (x + .75, .10)], 5.60, .92, TRIM, .28, 9, .13, piers=False)
    w.put(scroll_rail(1.5, .92), x, .16, sec.F2 + .01)
    strips(w, .1, L - .1, 10.1, .26)


def attic(w):
    """Red parapet with cream panels between posts, a second one with balusters behind it, two gabled windows, the dome with its iron crown."""
    z = sec.C1 + .02
    w.sweep(RING, [(0, z), (.12, z), (.12, z + .22), (0, z + .28), (0, z + 1.36)], RED)
    w.sweep(RING, [(0, z + 1.36), (.12, z + 1.40), (.12, z + 1.52), (.06, z + 1.56), (-.38, z + 1.56), (-.44, z + 1.52), (-.44, z + 1.40), (-.32, z + 1.36)], TRIM)
    w.sweep(RING, [(-.32, z + 1.36), (-.32, z)], RED)
    for p, q in zip(RING[:-2], RING[1:-1]):
        with w.front(p, q) as L:
            n = max(1, round(L / 4.7))
            for i in range(n + 1):
                x = min(max(i * L / n, .30), L - .30)
                end = i in (0, n)
                w.box((x - (.30 if end else .48), -.14, z), (x + (.30 if end else .48), .50, z + 2.02), RED, .02)
                w.box((x - (.38 if end else .58), -.24, z + 2.02), (x + (.38 if end else .58), .60, z + 2.18), sec.STONE, .03)
            for i in range(n):
                a, b = i * L / n + .95, (i + 1) * L / n - .95
                w.box((a, -.07, z + .60), (b, .02, z + 1.04), TRIM, .02, ("+y",))
    inner = eight(8.75)
    w.sweep(inner, [(0, sec.C1), (0, 19.72), (.08, 19.76), (.08, 19.88), (-.34, 19.88), (-.34, 19.0)], RED, True)
    rail(w, inner, 19.88, 1.02, TRIM, .30, 99, .18, True, False)
    for x, y in inner:
        t = math.degrees(math.atan2(y - MID[1], x - MID[0])) + 90
        with w.at(x, y, 0, t):
            w.box((-.44, -.34, 19.0), (.44, .54, 21.40), RED, .02)
            w.box((-.54, -.44, 21.40), (.54, .64, 21.57), TRIM, .03)
            w.box((-.40, -.30, 21.57), (.40, .50, 21.90), sec.STONE, .04)
    for turn in (0, -90):
        with w.at(MID[0], MID[1], 0, turn):
            w.box((-1.39, -8.95, 18.9), (1.39, -5.0, 20.12), RED, .02)
            w.box((-1.54, -9.08, 19.92), (1.54, -8.9, 20.12), TRIM, .02, ("+y",))
            sec.dormer(w, 0, 20.08, -8.95, .68, 2.3)
            hang(w, op(0, 1.0, 20.42, .86, .5), -8.90, .4, wood=WOOD, bars=2)
    with w.at(*MID):
        top = math.acos(.34 ** (1 / .7))
        line = [(7.35 * math.cos(top * i / 22) ** .7, 19.0 + 9.98 * math.sin(top * i / 22)) for i in range(23)]
        w.lathe([(7.5, 18.9)] + line, mk.SLATE, 72)
        for k in range(8):
            c, s = math.cos(PI / 8 + PI / 4 * k), math.sin(PI / 8 + PI / 4 * k)
            w.tube([(r * c, r * s, z + .02) for r, z in line], .06, mk.LEAD, 6)
        w.lathe([(2.50, 28.86), (2.74, 28.90), (2.78, 29.10), (2.62, 29.18), (.001, 29.20)], TRIM, 40)
    ring = eight(2.42)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        w.put(mk.cresting(), (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 29.18, yaw, scale=(math.dist(a, b) / 1.95, 1, 1))
    for x, y in ring:
        w.put("roof_finial", x, y, 29.16)


def corner(w):
    w.section("corner_west")
    for i, (p, q) in enumerate(zip(RING, RING[1:])):
        with w.front(p, q) as L:
            if i == 6:
                nook(w, L)
            else:
                face(w, L, 4 if i == 0 else 2, (0,) if i == 4 else ())
    sec.base(w, RING)
    sec.string(w, RING)
    w.sweep(RING, [(0, 10.86), (.08, 10.90), (.16, 10.92), (.16, 11.02), (0, 11.08)], RED)
    sec.entablature(w, RING)
    w.section("corner_west_top")
    w.poly([(x, y, sec.C1 + .03) for x, y in RING + [(.3, 10.85), (.3, 26.2)]], sec.ROOF, (0, 1))
    attic(w)
    # the plain red upper floor between dome and pavilion, with one small hooded window
    x0, y0 = -3.55, 12.4
    with w.front((x0, y0), (0, y0)) as L:
        o = op(1.9, .80, 18.55, 1.30, .40)
        w.wall(0, L, sec.C1, 21.4, [o], RED, .35, RED)
        w.trim(o, architrave(.22, .10), TRIM)
        sec.sash(w, o, 0, .3, .28, 2)
    with w.front((x0, 26.2), (x0, y0)) as L:
        w.wall(0, L, sec.C1, 21.4, [], RED)
    w.sweep([(x0, 26.2), (x0, y0), (0, y0)], [(0, 21.4), (.12, 21.44), (.12, 21.58), (-.40, 21.58), (-.40, 21.44)], TRIM)
    w.poly([(x0, y0, 21.45), (0, y0, 21.45), (0, 26.2, 21.45), (x0, 26.2, 21.45)], sec.ROOF, (0, 1))


# ------------------------------------------------------------ the carriage way through the north range
def carriage(w, a, b, wide_a, wide_b, spring=2.9, rise=(1.15, .95)):
    """A passage from a to b, both (x, y) in the frame of the rear wall; b is the middle of the court arch. Granite foot, red walls, a lime
    ceiling on beams, two lanterns. The two arches themselves belong to the walls at its ends."""
    d = math.dist(a, b)
    yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90
    side, top = 2.75, 4.80
    with w.at(a[0], a[1], 0, yaw):
        w.poly([(-side, -.6, .022), (side, -.6, .022), (side, d + .6, .022), (-side, d + .6, .022)], sec.PAVE, (0, 1))
        w.poly([(-side, d, top), (side, d, top), (side, 0, top), (-side, 0, top)], sec.LIMEWALL, (0, 1))
        for s in (-1, 1):
            def flat(z0, z1, off, mat):
                q = [(s * (side - off), 0, z0), (s * (side - off), d, z0), (s * (side - off), d, z1), (s * (side - off), 0, z1)]
                w.poly(q if s < 0 else q[::-1], mat, (1, 2))
            flat(0, 1.2, .10, GRANITE)
            flat(1.2, top, 0, RED)
            w.box((min(s * side, s * (side - .16)), 0, 1.16), (max(s * side, s * (side - .16)), d, 1.28), GRANITE, .02)
            w.box((min(s * side, s * (side - .22)), 0, top - .42), (max(s * side, s * (side - .22)), d, top - .24), TRIM, .03)
        n = max(2, round(d / 1.9))
        for i in range(1, n):
            y = i * d / n
            w.box((-side, y - .14, top - .26), (side, y + .14, top + .02), TRIM, .02, ("+z",))
        inside.gates(w, -.24)
        for t in (.28, .72):
            ceiling_lamp(w, 0, d * t, top, 1.0, IRON, 1600)
        for y, wd, r, turn in ((0, wide_a, rise[0], 180), (d, wide_b, rise[1], 0)):      # the inner faces of the two end walls
            with w.at(0, y, 0, turn):
                w.wall(-side - .3, side + .3, 0, top, [op(0, wd, .0, spring, r)], RED, .04, RED, sill=False)


def canopy(L=5.6, deep=2.55):
    """One length of the glass roof over the rear footpath: steel frame, two posts at its left end, fixed to the wall at its back (y = 0)."""
    from kit_landmark_lib import make
    steel = "renew_iron_grey"

    def near(b):
        z0, z1 = 4.02, 4.30
        at = lambda y: z1 + (z0 - z1) * y / deep
        for y, t in ((.05, .05), (deep * .5, .035), (deep - .03, .05)):
            b.box((-L / 2, -y - t, at(y) - .14), (L / 2, -y + t, at(y) - .03), steel, .008)
        for i in range(5):
            x = -L / 2 + i * L / 4
            b.add([(x - .03, 0, z1 - .10), (x + .03, 0, z1 - .10), (x + .03, -deep, z0 - .10), (x - .03, -deep, z0 - .10),
                   (x - .03, 0, z1), (x + .03, 0, z1), (x + .03, -deep, z0), (x - .03, -deep, z0)],
                  [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (2, 1, 5, 6)], steel, [[(0, 0), (.06, 0), (.06, deep), (0, deep)]] * 4)
        q = [(-L / 2, -deep - .10, z0 + .02), (L / 2, -deep - .10, z0 + .02), (L / 2, 0, z1 + .02), (-L / 2, 0, z1 + .02)]
        uv = [[(0, 0), (L, 0), (L, deep), (0, deep)]]
        b.add(q, [(0, 1, 2, 3)], "renew_glass_shop", uv)
        b.add([(x, y, z - .015) for x, y, z in q], [(3, 2, 1, 0)], "renew_glass_shop", uv)
        for y in (deep - .25,):
            for x in (-L / 2 + .02, -L / 2 + .16):
                b.tube([(x, -y, 0), (x, -y, at(y) - .12)], .035, steel, 10)
            b.box((-L / 2 - .12, -y - .14, 0), (-L / 2 + .30, -y + .14, .03), steel, .006, ("-z",))
    return make(f"canopy_{int(L * 100)}", near)
