"""The tram terminus of Dharmatala. Pivot: mean of the mapped outline of the yard office (969f9d648d79, inside the tram loop).

Two things: the two-storey yard office with its veranda and green sheet roof, restored as the owner's photos show it, and one new light
platform shelter of iron, teak and glass beside the inner track. The shelter's place comes from the mapped rails; its design is ours.
"""
import math

from mathutils import Matrix

from kit_landmark_lib import PI, along, lerp, make, op, outline
from kit_landmark_tower import lerp2
from kit_landmark_parts import (IRON, TEAK, architrave, band, bar, bar_rail, ceiling_lamp, clock, hang, modillion, put_clock, spiral, wall_lamp)

WALL, WHITEP, COBALT, SHEET = "renew_lime_cream", "renew_paint_white", "renew_iron_cobalt", "renew_paint_book"
F1, EAVE = 3.45, 6.55
SHELTER_AT, SHELTER_YAW, LONG = (8.27, 21.7), 161.5, 24.0


def sheet_roof(w, p0, p1, p2, p3, mat, wave=.018, pitch=.15):
    """Corrugated sheet over a four-cornered slope: p0, p1 along the eave (left to right from outside), p3, p2 the ridge above them."""
    n = 2 if w.far else max(4, int(math.dist(p0, p1) / pitch * 4))
    rows = []
    for a, b in ((p0, p1), (p3, p2)):
        rows.append([(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), lerp(a[2], b[2], i / n) + (0 if w.far else wave * math.sin(i * PI / 2))) for i in range(n + 1)])
    w.grid(rows, mat, [i * pitch / 4 for i in range(n + 1)], [0, math.dist(p0, p3)])
    w.grid([[(x, y, z - .02) for x, y, z in r[::-1]] for r in rows], WHITEP, [i * pitch / 4 for i in range(n + 1)], [0, math.dist(p0, p3)])


def office(w):
    ring = outline("terminus")
    south = min(range(len(ring)), key=lambda i: math.dist(ring[i], (-9.93, -5.5)))
    ring = ring[south:] + ring[:south]
    edges = list(zip(ring, ring[1:] + ring[:1]))
    deep = 1.9
    a, b = lerp2(ring[1], ring[2], deep / math.dist(ring[1], ring[2])), lerp2(ring[0], ring[-1], deep / math.dist(ring[0], ring[-1]))
    edges[1], edges[-1] = (a, ring[2]), (ring[-1], b)             # the two side walls stop where the veranda begins
    for k, (p, q) in enumerate(edges):
        with w.front(p, q) as L:
            main = k == 0                                         # the long front with the veranda looks south over the yard
            y = deep if main else 0.0
            n = max(1, round(L / 2.9))
            s = L / n
            for z0, z1 in ((0, F1), (F1, EAVE)):
                ops = []
                for i in range(n):
                    door = main and i % 2 == 0
                    if L > 3:
                        ops.append(op((i + .5) * s, 1.15, z0 + (.18 if door else .95), 2.4 if door else 1.55))
                w.wall(0, L, z0, z1, ops, WALL, .25, WALL, y=y)
                with w.at(0, y):
                    for o in ops:
                        w.trim(o, architrave(.14, .05), "renew_stucco_trim")
                        hang(w, o, .25, .7, style="louvre", leaves=w.pick.choice(((80, 80), (80, 80), (0, 0), (35, 35))), paint="renew_paint_cobalt", wood=WHITEP, bars=2)
            w.sweep([(0, y), (L, y)], [(.05, 0), (.05, .55), (0, .6)], "renew_lime_foot")
            if not main:
                w.sweep([(0, 0), (L, 0)], band(F1 - .12, .26, .12), "renew_stucco_trim")
            else:
                w.poly([(0, 0, .16), (L, 0, .16), (L, deep, .16), (0, deep, .16)], "renew_oxide_floor", (0, 1))
                w.sweep([(0, deep), (0, 0), (L, 0), (L, deep)], [(.0, 0), (.0, .16)], "renew_granite")
                w.box((-.05, -.06, F1 - .22), (L + .05, deep, F1), "renew_stucco_trim", .015)
                w.poly([(0, 0, F1 + .005), (L, 0, F1 + .005), (L, deep, F1 + .005), (0, deep, F1 + .005)], "renew_oxide_floor", (0, 1))
                for i in range(n + 1):
                    x = min(max(i * s, .1), L - .1)
                    for z0, z1 in ((.16, F1 - .22), (F1, EAVE - .06)):
                        w.put(iron_column(z1 - z0), x, .12, z0)
                        if not w.far:
                            for q in (-1, 1):
                                if 0 < x + q * .3 < L:
                                    w.put(bracket(q), x, .12, z1)
                for i in range(n):
                    g = s - (.16 if 0 < i < n - 1 else .26)
                    w.put(bar_rail(round(g, 1), .95, COBALT, False, .11), (i + .5) * s, .12, F1, scale=(g / round(g, 1), 1, 1))
                    if i % 2:
                        ceiling_lamp(w, (i + .5) * s, deep / 2, F1 - .22, .55)
                        ceiling_lamp(w, (i + .5) * s, deep / 2, EAVE - .02, .7)
                w.box((L / 2 - 2.4, -.10, F1 - .62), (L / 2 + 2.4, -.05, F1 - .08), "sign_face", .008)
                w.box((L / 2 - 2.46, -.085, F1 - .68), (L / 2 + 2.46, -.055, F1 - .02), TEAK, .01)
    # hipped roof over the main rectangle, green sheet, wide eaves; the small wing has its own lean-to
    a, b = ring[0], ring[1]
    with w.front(a, b) as L:
        d, e, rise = 11.75, .75, 2.1
        z = EAVE
        A, B, C, D = (-e, -e, z), (L + e, -e, z), (L + e, d + e, z), (-e, d + e, z)
        h = d / 2 + e
        r0, r1 = (h - e, d / 2, z + rise), (L - h + e, d / 2, z + rise)
        for quad in ((A, B, r1, r0), (C, D, r0, r1)):
            sheet_roof(w, *quad, SHEET)
        for tri in ((B, C, r1), (D, A, r0)):
            sheet_roof(w, tri[0], tri[1], tri[2], tri[2], SHEET)
        for p, q in ((r0, r1), (A, r0), (B, r1), (C, r1), (D, r0)):
            w.tube([(p[0], p[1], p[2] + .03), (q[0], q[1], q[2] + .03)], .06, SHEET, 6)
        w.sweep([A[:2], B[:2], C[:2], D[:2]], [(.0, z - .22), (.03, z - .22), (.03, z + .01), (0, z + .01), (0, z - .22)], WHITEP, True)
        if not w.far:                                             # cut-wood valance under the eave, as on old stations
            k = int((L + 2 * e) / .16)
            for i in range(k):
                x = -e + (i + .5) * (L + 2 * e) / k
                w.prism([(x - .072, z - .21), (x - .072, z - .32), (x, z - .42), (x + .072, z - .32), (x + .072, z - .21)], -e - .025, -e - .005, WHITEP, back=True)
        for i in range(2):                                        # solar tiles on the sunny slope
            t0, t1 = .30, .78
            x0, x1 = L * (.24 + .28 * i), L * (.24 + .28 * i + .24)
            f = lambda x, t: (x, lerp(-e, d / 2, t), lerp(z, z + rise, t) + .06)
            w.poly([f(x0, t0), f(x1, t0), f(x1, t1), f(x0, t1)], "renew_solar_tile", (0, 1))
    w.poly([(x, y, EAVE - .02) for x, y in ring], WHITEP, (0, 1))
    w.poly([(x, y, EAVE - .04) for x, y in ring][::-1], WALL, (0, 1))


def iron_column(h):
    def near(b):
        b.box((-.13, -.13, 0), (.13, .13, .06), IRON, .008)
        b.lathe([(.11, .06), (.12, .12), (.085, .2), (.075, .55), (.09, .58), (.09, .64), (.055, .7), (.047, h - .42), (.065, h - .40), (.065, h - .36), (.05, h - .33), (.075, h - .12), (.095, h - .08)], IRON, 14, wave=lambda a, z: 1 - .06 * math.sin(3 * a) ** 2 if .7 < z < h - .42 else 1)
        b.box((-.11, -.11, h - .08), (.11, .11, h), IRON, .008)
    return make(f"ironcolumn_{int(round(h * 100))}", near, lambda b: b.box((-.05, -.05, 0), (.05, .05, h), IRON))


def bracket(side, reach=.75, drop=.75):
    """A scrolled spandrel between column and beam, the form of the old balcony brackets."""
    def near(b):
        s = side
        curve = [(s * (.05 + reach * (1 - math.cos(t))), -drop + drop * math.sin(t) * .96) for t in [PI / 2 * i / 10 for i in range(11)]]
        b.tube([(x, 0, z) for x, z in curve], .016, IRON, 6)
        b.tube([(s * .05, 0, -.03), (s * (reach + .05), 0, -.03)], .014, IRON, 5)
        for cx, cz, r, a, t in ((.20, -.20, .13, 0, 1.3), (.42, -.12, .075, PI, -1.2), (.12, -.44, .07, PI / 2, 1.2)):
            b.tube([(s * x * reach / .75, 0, z * drop / .75) for x, z in spiral(cx, cz, r, .02, a, t, 14)], .010, IRON, 5)
    return make(f"spandrel_{'l' if side < 0 else 'r'}_{int(reach * 100)}", near)


def shelter(w):
    """A platform 24 x 4.6 m under a shallow vault. Track side to -Y, its edge at y = 0."""
    d, h, n = 4.6, .30, 5
    w.box((0, 0, 0), (LONG, d, h), "renew_sandstone_flag", .02, ("-z",))
    w.box((-.02, -.02, 0), (LONG + .02, .42, h + .012), "renew_granite", .02, ("-z",))
    w.box((.3, .62, h), (LONG - .3, 1.02, h + .012), "renew_tactile", .003, ("-z",))
    for x0, x1 in ((-1.8, 0), (LONG, LONG + 1.8)):                # gentle ramps at both ends
        a, b = (0, h) if x0 < 0 else (h, 0)
        w.poly([(x0, 0, a + .01), (x1, 0, b + .01), (x1, d, b + .01), (x0, d, a + .01)], "renew_sandstone_flag", (0, 1))
        w.poly([(x0, 0, 0), (x1, 0, 0), (x1, 0, b), (x0, 0, a)][:: 1], "renew_granite") if x0 >= 0 else w.poly([(x0, 0, 0), (x1, 0, 0), (x1, 0, b)], "renew_granite")
        w.poly([(x1, d, 0), (x0, d, 0), (x0, d, a), (x1, d, b)][:: 1], "renew_granite") if x0 >= 0 else w.poly([(x1, d, 0), (x0, d, 0), (x1, d, b)], "renew_granite")
    s = (LONG - 1.6) / (n - 1)
    beam = h + 3.15
    rows = (1.45, 3.75)
    for i in range(n):
        x = .8 + i * s
        for y in rows:
            w.put(iron_column(3.15), x, y, h)
            for q in (-1, 1):
                if 0 < i + (q + 1) / 2 < n:
                    w.put(bracket(q, .95, .8), x, y, beam)
    for y in rows:
        w.box((0, y - .06, beam), (LONG, y + .06, beam + .20), TEAK, .012)
    y0, y1, up = -.55, d + .55, .85
    vault = lambda t, lift=0.0: (lerp(y0, y1, t), beam + .20 + up * math.sin(PI * (.10 + .80 * t)) - up * math.sin(PI * .10) - .02 + lift)
    ribs = 21
    k = 12
    for i in range(ribs):
        x = lerp(.05, LONG - .05, i / (ribs - 1))
        for j in range(k):
            (a, za), (b, zb) = vault(j / k), vault((j + 1) / k)
            with w.at(x, 0, 0, 90):                               # draw the rib in the wall plane, then turn it across the roof
                bar(w, (a, za), (b, zb), .18 if i in (0, ribs - 1) else .055, -.03, .03, TEAK)
    us, ts = [.06, LONG - .06], [j / k for j in range(k + 1)]
    for a, b, mat, lift, back in ((0, 4, "g", .062, 1), (4, 8, "renew_solar_tile", .075, 1), (8, 12, "g", .062, 1)):
        band_ = [vault(t, lift) for t in ts[a:b + 1]]
        if mat == "g":
            def pane(m, band_=band_):
                for rev in (False, True):
                    r = [[(0, y, z), (LONG, y, z)][:: -1 if rev else 1] for y, z in band_]
                    m.grid(r, "renew_glass_shop", us, [j * .4 for j in range(len(band_))])
            w.put(make(f"glass_shelter_{a}", pane, pane), group="glass")
        else:
            w.grid([[(.06, y, z), (LONG - .06, y, z)] for y, z in band_], mat, us, [j * .4 for j in range(len(band_))])
            w.grid([[(LONG - .06, y, z - .03), (.06, y, z - .03)] for y, z in band_], TEAK, us, [j * .4 for j in range(len(band_))])
    for t, out in ((0, -.03), (1, .03)):
        y, z = vault(t)
        w.box((-.05, y + out - .025, z - .16), (LONG + .05, y + out + .025, z + .10), "renew_iron_white", .008)
        if not w.far:
            m = int(LONG / .15)
            for i in range(m):
                x = (i + .5) * LONG / m
                w.prism([(x - .068, z - .15), (x - .068, z - .24), (x, z - .33), (x + .068, z - .24), (x + .068, z - .15)], y + out - .012, y + out + .012, "renew_iron_white", back=True)
    for i in range(n - 1):
        x = .8 + (i + .5) * s
        ceiling_lamp(w, x, 2.6, beam + .72, .75, lumens=1500)
        # a long teak bench on iron feet between the back columns
        for q in (-1.3, 0, 1.3):
            w.box((x + q - .03, 3.35, h), (x + q + .03, 3.75, h + .42), IRON, .008)
            w.box((x + q - .03, 3.70, h + .42), (x + q + .03, 3.76, h + .86), IRON, .008)
        for j in range(4):
            w.box((x - 1.6, 3.28 + j * .115, h + .42), (x + 1.6, 3.38 + j * .115, h + .455), TEAK, .008)
        for j in range(3):
            w.box((x - 1.6, 3.67, h + .56 + j * .11), (x + 1.6, 3.70, h + .65 + j * .11), TEAK, .008)
    x = LONG / 2
    for q in (-1, 1):                                             # the stop's name hangs from the ribs, readable from both ways
        w.box((x + q * 5.6 - 1.15, 1.28, beam - .72), (x + q * 5.6 + 1.15, 1.40, beam - .22), "sign_face", .01)
        for r in (-.95, .95):
            w.tube([(x + q * 5.6 + r, 1.34, beam - .23), (x + q * 5.6 + r, 1.34, beam + .1)], .012, IRON, 6)
    w.tube([(x, 1.34, beam - .16), (x, 1.34, beam + .1)], .02, IRON, 6)
    with w.at(x, 1.34, beam - .50, 90):
        with w.at(m=Matrix.Rotation(PI / 2, 4, "X")):
            w.lathe([(.36, -.10), (.36, .10)], IRON, 32)
        put_clock(w, .34, 0, -.09, 0)
        put_clock(w, .34, 0, .09, 0, 180)


def build_terminus(w):
    w.section("office")
    office(w)
    w.section("shelter")
    dx, dy = math.cos(math.radians(SHELTER_YAW)), math.sin(math.radians(SHELTER_YAW))
    with w.at(SHELTER_AT[0] - dx * LONG / 2 + dy * 2.3, SHELTER_AT[1] - dy * LONG / 2 - dx * 2.3, 0, SHELTER_YAW):
        shelter(w)


build = build_terminus
VIEWS = {
    "office": dict(cam=(-14, -24, 1.65), look=(-1, -4, 3.6), lens=28, sun=(215, 38)),
    "shelter": dict(cam=(-6, 34, 1.65), look=(9, 21, 2.2), lens=28, sun=(330, 35)),
    "under": dict(cam=(-1.5, 23.2, 1.95), look=(18, 17, 2.4), lens=22, sun=(300, 28)),
    "night": dict(cam=(-6, 34, 1.65), look=(9, 21, 2.2), lens=28, night=True),
    "far": dict(cam=(-14, -24, 6), look=(2, 4, 3), lens=26, sun=(215, 38)),
}
PEOPLE = {"terminus": [(-4, -12), (2, -13), (4, 27), (14, 24)]}
