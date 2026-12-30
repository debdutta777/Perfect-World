"""The river hall: an open, white, colonnaded waiting hall for the ferries of Fairlie Ghat. Our own design in the manner of the river's
porches; no such building stands there. Pivot: ground, centre of the hall. The river front looks to -Y, the portico to +X.

SIZES [E], none measured: 28 x 15 m over the walls, podium 1.20 m (8 risers of 15 cm), Ionic columns 5.20 m, cornice at 7.75 m, parapet 8.75 m,
portico 9.6 x 4 m. Checked against Prinsep Ghat, whose porch roof is given as 40 ft (12.2 m) high: ours is the lesser building.
The place must hold a waiting crowd of about 120, reached without a step by the ramp along the garden side.
"""
import math

from mathutils import Matrix

import kit_landmark_parts as P
from kit_landmark_lib import PI, Work, along, lerp, make, op, rim
from kit_promenade_ghat import _vase, balustrade
from kit_promenade_lib import HERB, IRON, SOIL, TEAK, WHITE, bush, panel, solid

L, D, ZP = 14.0, 7.5, 1.20
B, CH, Z1 = 4.2, 5.20, ZP + 5.20          # corner block, column height, underside of the beam
ZC, ZT, ZQ = Z1 + .85, Z1 + 1.35, Z1 + 2.35   # cornice from, to; top of the parapet
S = (2 * L - 2 * B) / 7                   # 2.80 m between columns
PX, PY = 4.0, 4.8                         # portico: how far out, half width
TREAD = .36
RING = [(-L, -D), (L, -D), (L, -PY), (L + PX, -PY), (L + PX, PY), (L, PY), (L, D), (-L, D)]
COL = lambda: P.column(.62, CH, "ionic", 0, WHITE)
FLOOR, FLOOR2 = "prom_floor_white", "prom_floor_grey"


def side_wall(w, y0=.45):
    """One outer face of a corner block, 4.2 m wide, with its round-headed opening."""
    o = op(B / 2, 1.90, ZP + .02, 2.75, .95)
    w.wall(0, B, ZP, Z1, [o], WHITE, y0)
    if w.far:
        return
    w.poly([(B - y0, y0, ZP), (y0, y0, ZP), (y0, y0, Z1), (B - y0, y0, Z1)], WHITE, (0, 2), [[(x, y0, z) for x, z in rim(o)]])
    w.trim(o, [(0, 0), (0, .05), (.09, .05), (.10, .065), (.18, .07), (.19, .10), (.24, .10), (.24, 0)], WHITE)
    P.keystone(w, o, .42, .30, .13, WHITE)
    for a, c in ((.52, 1.13), (B - 1.13, B - .52)):                       # impost moulding, broken by the opening
        w.sweep([(a, 0), (c, 0)], P.band(ZP + 2.60, .20, .09), WHITE)
        panel(w, a + .06, c - .06, ZP + .75, ZP + 2.35, -.001, WHITE, .03, .05)
        panel(w, a + .06, c - .06, ZP + 3.05, ZP + 4.45, -.001, WHITE, .03, .05)
    for x in (.27, B - .27):
        P.pilaster(w, x, .46, ZP, Z1, .10, WHITE, "ionic", WHITE)


def block(w, x, y):
    """A corner room, open on all four sides through arches. x, y: its lower left corner."""
    c = [(x, y), (x + B, y), (x + B, y + B), (x, y + B)]
    for i in range(4):
        with w.front(c[i], c[(i + 1) % 4]):
            side_wall(w)
    if not w.far:
        P.ceiling_lamp(w, x + B / 2, y + B / 2, Z1 + .05, 1.5, IRON, 900)


def stairs(w, wide, risers=8):
    """Steps down to -Y from the podium edge at y = 0, centred on x = 0, between cheeks that carry a balustrade."""
    h, run = wide / 2, risers * TREAD
    if w.far:
        w.grid([[(-h, -run, 0), (h, -run, 0)], [(-h, 0, ZP), (h, 0, ZP)]], WHITE, [0, wide], [0, run])
    else:
        for i in range(risers - 1):
            z = ZP - (i + 1) * .15
            n = max(2, round(wide / 1.5))
            for k in range(n):
                w.box((-h + k * wide / n + .002, -(i + 1) * TREAD - .02, z - .15), (-h + (k + 1) * wide / n - .002, -i * TREAD + .01, z), "prom_white_warm", .012, ("-z", "+y"))
    for s in (-1, 1):
        x0, x1 = sorted((s * h, s * (h + .44)))
        w.box((x0, -run - .50, -.05), (x1, 0, .16), WHITE, .015, ("-z", "+y"))
        # the cheek follows the slope; balusters stand on it, upright, under a sloping rail
        with w.at(m=Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))):       # local x -> y, y -> x
            pts = [(-run, .10), (0, .10), (0, ZP + .05), (-run, .30)]
            w.prism(pts, x0 + .06, x1 - .06, WHITE, back=True)
            for lo, hi, a in ((0, .12, .0), (.74, .92, .0)):
                q = [(-run, .28 + lo), (0, ZP + .03 + lo), (0, ZP + .03 + hi), (-run, .28 + hi)]
                w.prism(q, x0 + .04, x1 - .04, WHITE, back=True)
        if not w.far:
            n = 10
            for i in range(n):
                t = (i + .5) / n
                y = -run * t
                _y = lerp(ZP + .03, .28, t)
                with w.at((x0 + x1) / 2, y):
                    _vase(w, 0, .64, _y + .11)
        w.put("balustrade_pier", (x0 + x1) / 2, -run - .24, .16, scale=(1, 1, 1.05))
        if not w.far:
            w.put(P.urn(.62, WHITE), (x0 + x1) / 2, -run - .24, .16 + 1.17)


def pediment(w, half, z, rise, out=.45):
    """A plain gable over the cornice, looking to -Y, centred on x = 0; in its field a wreath of river reeds round a plain shield."""
    w.poly([(-half, .06, z), (half, .06, z), (0, .06, z + rise)], WHITE)
    n = math.hypot(half + out, rise)
    k = (rise) / (half + out)
    for s in (-1, 1):
        for lo, hi, ahead in ((-.02, .10, .10), (.10, .17, .30), (.17, .33, out), (.33, .40, out + .06)):
            pts = [(s * (half + out), z + lo), (0, z + rise + lo), (0, z + rise + hi), (s * (half + out), z + hi)]
            w.prism(pts if s < 0 else pts[::-1], -ahead, .08, WHITE, back=True)
    if w.far:
        return
    m = z + rise * .36
    w.box((-.24, -.02, m - .30), (.24, .07, m + .28), WHITE, .04)
    for s in (-1, 1):
        for i in range(7):
            a = -PI / 2 + s * (.35 + i * .34)
            x, zz = .52 * math.cos(a), m + .46 * math.sin(a)
            t = a + s * PI / 2
            w.tube([(x, .0, zz), (x + .09 * math.cos(t) + .02 * math.cos(a), -.04, zz + .09 * math.sin(t)), (x + .20 * math.cos(t) + .06 * math.cos(a), -.01, zz + .20 * math.sin(t) + .05 * math.sin(a))], [.022, .036, .006], WHITE, 6)
        w.tube([(s * (.7 + i * .16), .02, m - .30 + .035 * math.sin(i * 1.3) + i * .0) for i in range(11)], .026, WHITE, 6)
        w.tube([(s * (.7 + i * .13), .02, m - .16 + .035 * math.sin(i * 1.3 + 1)) for i in range(9)], .022, WHITE, 6)


def beam_soffit(w, a, b):
    """The underside and inner face of the beam that lies on a row of columns, from a to b (plan), seen from inside."""
    with w.front(a, b) as n:
        w.poly([(0, 0, Z1), (0, .95, Z1), (n, .95, Z1), (n, 0, Z1)], WHITE, (0, 1))
        w.poly([(n, .95, Z1), (0, .95, Z1), (0, .95, Z1 + .62), (n, .95, Z1 + .62)], WHITE)


def floor(w):
    """White marble with a border of grey, small grey lozenges where the corners meet."""
    z = ZP + .006
    if w.far:
        w.poly([(x, y, ZP) for x, y in RING], FLOOR, (0, 1))
        return
    w.poly([(x, y, ZP) for x, y in RING], FLOOR2, (0, 1))
    n, m = 28, 15
    for i in range(n):
        for j in range(m):
            x, y = -L + i * 1.0, -D + j * 1.0
            if min(i, n - 1 - i, j, m - 1 - j) == 1:
                continue                                              # one course stays grey: the border
            c, e = .13, .0025
            w.poly([(x + c, y + e, z), (x + 1 - c, y + e, z), (x + 1 - e, y + c, z), (x + 1 - e, y + 1 - c, z), (x + 1 - c, y + 1 - e, z), (x + c, y + 1 - e, z), (x + e, y + 1 - c, z), (x + e, y + c, z)], FLOOR, (0, 1))
    for i in range(4):
        for j in range(9):
            x, y = L + i * 1.0, -4.5 + j * 1.0
            w.poly([(x + .003, y + .003, z), (x + .997, y + .003, z), (x + .997, y + .997, z), (x + .003, y + .997, z)], FLOOR, (0, 1))


def ceiling(w):
    z = Z1 + .62
    w.poly([(L - .3, -D + .3, z), (-L + .3, -D + .3, z), (-L + .3, D - .3, z), (L - .3, D - .3, z)], "prom_white_warm", (0, 1))
    w.poly([(L + PX - .3, -PY + .3, z), (L - .3, -PY + .3, z), (L - .3, PY - .3, z), (L + PX - .3, PY - .3, z)], "prom_white_warm", (0, 1))
    if w.far:
        return
    for i in range(8):
        x = -L + B + i * S
        w.box((x - .17, -D + .9, Z1 + .16), (x + .17, D - .9, z + .01), WHITE, .025, ("+z",))
    for y in (-2.9, 2.9):
        w.box((-L + B - .1, y - .20, Z1 + .02), (L - B + .1, y + .20, z + .01), WHITE, .025, ("+z",))
    for i in range(7):                                                # a sunk rosette panel in every bay of the nave
        x = -L + B + (i + .5) * S
        w.sweep([(x - 1.0, -2.3), (x - 1.0, 2.3), (x + 1.0, 2.3), (x + 1.0, -2.3)], [(0, z - .10), (.05, z - .10), (.05, z - .06), (.13, z - .03), (.13, z)], WHITE, True)


def fan(b):
    """A four-bladed ceiling fan on a rod, brass and teak; its origin is the ceiling."""
    b.lathe([(.001, 0), (.07, 0), (.06, -.05), (.016, -.07), (.016, -1.05), (.05, -1.07), (.12, -1.10), (.135, -1.17), (.12, -1.24), (.05, -1.27), (.001, -1.28)][::-1], "renew_brass_hand", 24)
    for k in range(4):
        with b.at(0, 0, -1.19, 90 * k + 20):
            b.box((.10, -.02, -.008), (.26, .02, .008), "renew_brass_hand", .003)
            b.prism([(.24, -.006), (.80, -.010), (.80, .004), (.24, .006)], -.065, .065, TEAK, back=True)


solid(make("hall_fan", fan))


def bench(b):
    """A double bench of teak slats on cast ends, back to back, 2.4 m long; seats 0.45 m high."""
    for x in (-1.1, 0, 1.1):
        for s in (-1, 1):
            b.tube([(x, s * .10, .86), (x, s * .07, .50), (x, s * .10, .40), (x, s * .44, .415)], .018, IRON, 8)
            b.tube([(x, s * .10, .40), (x, s * .16, .16), (x, s * .10, .02)], .018, IRON, 8)
            b.tube([(x, s * .44, .415), (x, s * .40, .20), (x, s * .46, .02)], .018, IRON, 8)
            if x:
                b.tube([(x, s * .09, .66), (x, s * .30, .67), (x, s * .42, .62), (x, s * .44, .42)], .014, IRON, 8)
        b.box((x - .03, -.50, 0), (x + .03, .50, .022), IRON, .005, ("-z",))
    for s in (-1, 1):
        for i in range(5):
            y = s * (.12 + i * .072)
            b.box((-1.2, min(y, y + s * .062), .425), (1.2, max(y, y + s * .062), .450), TEAK, .006)
        for i in range(5):
            z = .53 + i * .068
            y = s * (.075 + (z - .5) * .09)
            b.box((-1.2, min(y, y + s * .020), z), (1.2, max(y, y + s * .020), z + .056), TEAK, .005)


solid(make("hall_bench", bench, lambda b: b.box((-1.2, -.45, 0), (1.2, .45, .45), TEAK)), ("box", (-1.2, -.5, 0), (1.2, .5, .45)), ("box", (-1.2, -.12, .45), (1.2, .12, .87)))


def kiosk(b):
    """The ticket office: an eight-sided teak booth with brass grilles, a counter all round and a clock on each long side."""
    r, n = 1.55, 8
    pts = [(r * math.cos(PI / 8 + PI / 4 * i), r * math.sin(PI / 8 + PI / 4 * i)) for i in range(n)]
    b.sweep(pts, [(.05, 0), (.05, .12), (.02, .14)], "renew_oxide_border", True)
    b.sweep(pts, [(.0, .14), (.0, .98), (.04, 1.0), (.22, 1.02), (.24, 1.035), (.24, 1.07), (.22, 1.08), (-.05, 1.08)], TEAK, True)
    b.sweep(pts, [(.02, 2.25), (.02, 2.33), (.08, 2.38), (.08, 2.58), (.16, 2.64), (.18, 2.70), (.0, 2.72)], TEAK, True)
    b.lathe([(r + .02, 2.70), (1.3, 2.80), (.75, 2.98), (.30, 3.10), (.12, 3.16), (.12, 3.26), (.001, 3.34)], "renew_paint_white", 8, 22.5, 382.5)
    b.lathe([(r * .9, 2.26), (.001, 2.26)], "renew_paint_cream", 8, 22.5, 382.5)
    b.lathe([(r * .92, .05), (.001, .05)][::1], "prom_sole_dark", 8, 22.5, 382.5)
    b.lathe([(r * .94, 1.075), (r * .94, .05)], TEAK, 8, 22.5, 382.5)              # the inner side of the counter
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        w = math.dist(p, q)
        with b.at(p[0], p[1], 0, a):
            b.box((-.045, -.03, 1.06), (.045, .07, 2.28), TEAK, .008)
            for x0, x1 in ((.10, w - .10),):
                panel(b, x0, x1, .22, .90, -.001, TEAK, .022, .035)
            if i % 2:                                                   # solid sides carry a board for the timetable
                b.box((.06, .0, 1.07), (w - .06, .04, 2.26), TEAK, .006)
                b.box((.13, -.014, 1.18), (w - .13, .002, 2.12), "renew_board_cream", .004, ("+y",))
                b.poly([(.16, -.0155, 1.21), (w - .16, -.0155, 1.21), (w - .16, -.0155, 2.09), (.16, -.0155, 2.09)], "sign_face")
            else:
                b.box((.05, .0, 1.90), (w - .05, .05, 2.26), TEAK, .006)
                for k in range(9):
                    x = lerp(.10, w - .10, k / 8)
                    b.box((x - .005, .015, 1.24), (x + .005, .025, 1.90), "renew_brass_hand", 0)
                for z in (1.22, 1.56):
                    b.box((.05, .010, z), (w - .05, .030, z + .02), "renew_brass_hand", .003)
    with b.at(.55, 0, 0):                                               # what the clerk needs: a stool, a till, a lamp
        b.lathe([(.16, .06), (.16, .08), (.02, .10), (.02, .62), (.17, .64), (.18, .69), (.001, .70)], IRON, 16)
    b.box((-1.30, -.22, 1.08), (-1.0, .22, 1.36), "renew_board_green", .02)


solid(make("hall_kiosk", kiosk, lambda b: b.lathe([(1.55, 0), (1.55, 2.7), (.001, 3.3)], TEAK, 24)), ("box", (-1.6, -1.6, 0), (1.6, 1.6, 2.7)))


def tub(b):
    """A white marble tub with a shrub."""
    b.lathe([(.26, 0), (.28, .04), (.22, .09), (.24, .14), (.40, .42), (.44, .62), (.42, .66), (.47, .70), (.47, .74), (.38, .74), (.36, .66)], WHITE, 28)
    b.lathe([(.37, .67), (.001, .70)], SOIL, 14)
    bush(b, (0, 0, .66), (.48, .48, .95), 90, HERB, .30)


solid(make("tub_shrub", tub, tub), ("box", (-.45, -.45, 0), (.45, .45, .74)))


def fountain(b):
    """Drinking water: a white wall slab with two brass spouts over a basin. The water in the basin is a part of its own."""
    b.prism([(-.75, 0), (.75, 0), (.75, 1.35), (.55, 1.50), (0, 1.62), (-.55, 1.50), (-.75, 1.35)], -.12, .10, WHITE, back=True)
    b.sweep([(-.78, -.12), (-.70, -.50), (-.45, -.62), (.45, -.62), (.70, -.50), (.78, -.12)], [(-.06, 0), (-.06, .62), (.0, .68), (.03, .74), (.03, .80), (.0, .82), (-.10, .82), (-.10, .60)], WHITE)
    b.poly([(-.68, -.13, .60), (-.60, -.45, .60), (-.36, -.54, .60), (.36, -.54, .60), (.60, -.45, .60), (.68, -.13, .60)], "prom_floor_grey", (0, 1))
    for x in (-.32, .32):
        b.tube([(x, -.12, 1.08), (x, -.24, 1.08), (x, -.30, 1.05), (x, -.30, 1.0)], .016, "renew_brass_hand", 8)
        b.box((x - .035, -.22, 1.10), (x + .035, -.18, 1.13), "renew_brass_hand", .005)


solid(make("hall_fountain", fountain, fountain), ("box", (-.78, -.65, 0), (.78, .1, 1.6)))
make("hall_fountain_water", lambda b: b.poly([(-.67, -.13, .72), (-.60, -.45, .72), (-.36, -.54, .72), (.36, -.54, .72), (.60, -.45, .72), (.67, -.13, .72)], "renew_water_bowl", (0, 1)))


def build_hall(w):
    w.section("podium")
    lip = .62                                                           # the podium stands out from the columns all round
    foot = [(-L - lip, -D - lip), (L + lip, -D - lip), (L + lip, -PY - lip), (L + PX + lip, -PY - lip), (L + PX + lip, PY + lip), (L + lip, PY + lip), (L + lip, D + lip), (-L - lip, D + lip)]
    w.sweep(foot, [(.10, 0), (.10, .20), (.06, .25), (.0, .28), (0, ZP - .22), (.05, ZP - .19), (.09, ZP - .13), (.09, ZP - .02), (.07, ZP), (-lip - .6, ZP)], WHITE, True)
    if not w.far:
        for p, q in ((foot[0], foot[1]), (foot[6], foot[7])):
            with w.front(p, q) as n:
                k = 14
                for i in range(k):
                    if p is foot[0] and 5 <= i <= 8:
                        continue
                    panel(w, i * n / k + .22, (i + 1) * n / k - .22, .40, ZP - .34, -.001, WHITE, .03, .05)
    floor(w)
    w.section("walls")
    for x in (-L, L - B):
        for y in (-D, D - B):
            block(w, x, y)
    w.section("roof")
    w.sweep(RING, [(.0, Z1), (.0, Z1 + .26), (.035, Z1 + .27), (.035, Z1 + .50), (.08, Z1 + .52), (.09, Z1 + .58), (.0, Z1 + .60), (.0, ZC)], WHITE, True)
    w.sweep(RING, P.cornice(ZC, ZT - ZC, .55), WHITE, True)
    P.dentils(w, RING + [RING[0]], ZC + .02, .085, .11, .13, .17, WHITE)
    w.poly([(x, y, ZT + .01) for x, y in RING], "landmark_roof_terrace", (0, 1))
    ceiling(w)
    for y0, s in ((-D, 1), (D, -1)):
        beam_soffit(w, (-s * (L - B), y0), (s * (L - B), y0))
    for x0, s in ((-L, -1), (L, 1)):
        beam_soffit(w, (x0, -s * (D - B)), (x0, s * (D - B)))
    beam_soffit(w, (L + PX, -PY), (L + PX, PY))
    beam_soffit(w, (L, -PY), (L + PX, -PY))
    beam_soffit(w, (L + PX, PY), (L, PY))
    # parapet: solid over the corners, balustrade between, urns on the corners
    for i, (p, q) in enumerate(zip(RING, RING[1:] + RING[:1])):
        with w.front(p, q, -.05) as n:
            if i == 3:                                                  # the gable
                with w.at(n / 2, 0):
                    pediment(w, n / 2, ZT, 1.75)
                continue
            if n < 5:
                w.box((0, .0, ZT), (n, .34, ZQ - .12), WHITE, .015)
                w.box((-.03, -.05, ZQ - .12), (n + .03, .39, ZQ), WHITE, .02)
                continue
            for a in (0, n - B):
                w.box((a, .0, ZT), (a + B, .34, ZQ - .12), WHITE, .015)
                w.box((a - .05, -.06, ZQ - .12), (a + B + .05, .40, ZQ), WHITE, .02)
                if not w.far:
                    panel(w, a + .45, a + B - .45, ZT + .24, ZQ - .28, -.001, WHITE, .035, .05)
            k = max(1, round((n - 2 * B) / 2.8))
            for j in range(k):
                w.put("balustrade_300", B + (j + .5) * (n - 2 * B) / k, .17, ZT, scale=((n - 2 * B) / k / 3.0, 1, 1.0))
    for x, y in ((-L, -D), (L, -D), (L, D), (-L, D)):
        w.put(P.urn(.95, WHITE), x - math.copysign(.35, x), y - math.copysign(.35, y), ZQ)
    for s in (-1, 1):                                                   # the two slopes behind the gable
        w.poly([(L + PX, s * PY, ZT), (L + .2, s * PY, ZT), (L + .2, 0, ZT + 1.75), (L + PX, 0, ZT + 1.75)][::s], "landmark_roof_terrace", (0, 1))
    w.poly([(L + .2, PY, ZT), (L + .2, -PY, ZT), (L + .2, 0, ZT + 1.75)], WHITE, (1, 2))
    w.section("stairs")
    with w.at(0, -D - lip):
        stairs(w, 2 * S - .30)
    with w.at(L + PX + lip, 0, 0, 90):
        stairs(w, 7.2)
    # the level way in: a ramp of 1 in 12 along the garden side to the north end
    n = ZP * 12
    x0, y0 = -L - lip + n, D + lip
    w.poly([(x0, y0, 0), (x0, y0 + 1.7, 0), (x0 - n, y0 + 1.7, ZP), (x0 - n, y0, ZP)], "prom_white_warm", (0, 1))
    w.poly([(x0, y0 + 1.7, 0), (x0 - n, y0 + 1.7, 0), (x0 - n, y0 + 1.7, ZP)], WHITE)
    w.box((x0 - n - 1.8, y0 - .02, 0), (x0 - n, y0 + 1.7, ZP), "prom_white_warm", .015, ("-z",))
    if not w.far:
        for z in (.55, .92):
            w.tube([(x0, y0 + 1.62, z), (x0 - n, y0 + 1.62, ZP + z), (x0 - n - 1.72, y0 + 1.62, ZP + z), (x0 - n - 1.72, y0 + .1, ZP + z)], .02, IRON, 8)
        for i in range(13):
            t = i / 12
            w.tube([(x0 - n * t, y0 + 1.62, ZP * t), (x0 - n * t, y0 + 1.62, ZP * t + .92)], .014, IRON, 6)
    w.section("inside")
    col = COL()
    for y in (-D + .47, D - .47):
        for i in range(1, 7):
            w.put(col, -L + B + i * S, y, ZP)
    for y in (-2.9, 2.9):
        for i in range(1, 7, 1):
            w.put(col, -L + B + i * S, y, ZP)
    for y in (-1.1, 1.1):
        w.put(col, -L + .47, y, ZP)
    for y in (-PY + .47, -PY + 1.60, PY - 1.60, PY - .47):
        w.put(col, L + PX - .47, y, ZP)
    for y in (-PY + .47, PY - .47):
        w.put(col, L + PX - 1.75, y, ZP)
    # the open edge of the podium between the columns has a balustrade, except at the river stairs
    for i in range(7):
        x = -L + B + (i + .5) * S
        for y in (-D + .47, D - .47):
            if y < 0 and i in (2, 3, 4):
                continue
            w.put("balustrade_open", x, y, ZP, scale=((S - .62) / 2.18, .8, .85))
    w.put("hall_kiosk", -L + B + 1.5 * S, 0, ZP)
    for i in (2.5, 3.5, 4.5, 5.5):
        for y in (-1.45, 1.45):
            w.put("hall_bench", -L + B + (i + .5) * S - .5 * S, y, ZP)
    for i in (1, 3, 5):
        for y in (-5.0, 5.0):
            w.put("hall_bench", -L + B + (i + .5) * S, y, ZP)
    for i in range(7):
        x = -L + B + (i + .5) * S
        if i % 2:
            w.put("hall_fan", x, 0, Z1 + .62)
        else:
            P.ceiling_lamp(w, x, 0, Z1 + .62, 1.9, IRON, 1800)
        for y in (-5.2, 5.2):
            if i % 2 == 0:
                P.ceiling_lamp(w, x, y, Z1 + .62, 1.5, IRON, 900)
    for x, y in ((-L + B + .55, -2.9 - 1.0), (-L + B + .55, 2.9 + 1.0), (L - B - .55, -3.9), (L - B - .55, 3.9), (L + .7, -3.0), (L + .7, 3.0)):
        w.put("tub_shrub", x, y, ZP)
    w.put("hall_fountain", -L + .75, 0, ZP, 90)
    w.put("hall_fountain_water", -L + .75, 0, ZP, 90, group="water")
    for x, y in ((L + PX - .47, -PY + 1.0), (L + PX - .47, PY - 1.0), (L - 2.1, -D - .30), (-L + 2.1, -D - .30), (2.6, -D - .3), (-2.6, -D - .3), (6.4, -D - .3), (-6.4, -D - .3)):
        w.light("graze", x, y, ZP + .1, 900, 2700, (0, .05, 1), 32, 9, "graze")


def open_rail(b):
    balustrade(b, 2.18, False)


solid(make("balustrade_open", open_rail, open_rail), ("box", (-1.09, -.15, 0), (1.09, .15, 1.0)))


def shapes():
    """Simple shapes for walking and bumping: podium, both stairs and the ramp as slopes, columns and the L-shaped piers of the corner rooms."""
    e = .62
    out = [("box", (-L - e, -D - e, 0), (L + e, D + e, ZP)), ("box", (L, -PY - e, 0), (L + PX + e, PY + e, ZP)), ("ramp", (-S + .15, S - .15), (-D - e, ZP), (-D - e - 2.88, 0)),
           ("slope_x", (-3.6, 3.6), (L + PX + e, ZP), (L + PX + e + 2.88, 0)), ("slope_x", (D + e, D + e + 1.7), (-L - e, ZP), (-L - e + 14.4, 0))]
    for x in (-L, L - B):
        for y in (-D, D - B):
            for a in (x, x + B - 1.15):
                for c in (y, y + B - 1.15):
                    out.append(("box", (a, c, ZP), (a + 1.15, c + 1.15, Z1)))
    rows = [(-L + B + i * S, y) for i in range(1, 7) for y in (-D + .47, -2.9, 2.9, D - .47)] + [(-L + .47, -1.1), (-L + .47, 1.1)]
    rows += [(L + PX - .47, s * (PY - q)) for s in (-1, 1) for q in (.47, 1.6)] + [(L + PX - 1.75, s * (PY - .47)) for s in (-1, 1)]
    return out + [("box", (x - .36, y - .36, ZP), (x + .36, y + .36, Z1)) for x, y in rows]
