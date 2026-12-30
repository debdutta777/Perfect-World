"""The arcaded college on the book street: an invented institution on the mapped building edad19425993 of tile t29_23.

PLAN and PLACE [M]: the mapped outline, 57.5 m of front on the street, 9.6 to 20 m deep, 48 m wing to the east. Pivot: the middle of the
front, on the paving, X east, Y north, yaw 0.
HEIGHT: the map says 20.5 m (raster). Two tall storeys, a balustrade and a pediment reach 20.4 m at the tip of the acroterion.
STOREYS and BAYS [E]: read from the target picture and the photo college_street_10.jpg (proportion of storeys, arch to pier, louvred arch
heads, channelled ground floor). Six bays of 3.45 m, a centre of 14.3 m with columns, six bays. Cream lime, pink stone trims, green louvres.
No emblem: the medallion in the pediment is a plain rosette."""
import math

from mathutils import Matrix

from kit_bookstreet_stall import BRASS, IRON
from kit_landmark_lib import PI, lerp, make, op, rim
from kit_landmark_parts import (architrave, band, bar, bar_rail, ceiling_lamp, column, cornice, dentils, hang, keystone, pilaster, plinth, rail, spiral, urn, wall_lamp)

LIME, SHADE, PINK, TRIM, GREEN = "bookstreet_lime_warm", "bookstreet_lime_shade", "bookstreet_pink_stone", "landmark_dressing", "renew_shutter_leaf"
FLOOR, STRING, FIRST, ORDER, ENTAB, TOP = .45, 6.2, 6.95, 14.2, 15.95, 17.25
WING, REC, THICK, LOGGIA = 21.6, .45, .55, 2.7
TILE, HASH = "t29_23", "edad19425993"
RING_GAME = [(-580.28, 3839.76), (-602.31, 3892.89), (-583.38, 3900.66), (-576.63, 3884.41), (-586.07, 3880.55), (-574.56, 3852.81), (-539.99, 3866.98), (-536.20, 3857.84)]   # metres, X east, Y south; the first edge is the street front
PIVOT = ((RING_GAME[0][0] + RING_GAME[1][0]) / 2, (RING_GAME[0][1] + RING_GAME[1][1]) / 2)
RING = [(x - PIVOT[0], PIVOT[1] - y) for x, y in RING_GAME]


# ------------------------------------------------------------ pieces
def arch_louvre(w, rise, below=.5):
    """The louvred screen that fills an arch head, with a scalloped lower edge. Origin: middle of the springing line."""
    def near(b):
        a, o = w / 2, op(0, w, -below, below, rise)
        b.prism(rim(o)[::-1], -.035, .035, GREEN, [rim(o, -.06, foot=-.07)[::-1]], back=True)
        n = int((below + rise - .12) / .078)
        for i in range(n):
            z = -below + .10 + i * .078
            half = a - .05 if z <= 0 else (a - .055) * math.sqrt(max(0.0, 1 - ((z + .02) / (rise - .05)) ** 2))
            if half > .06:
                with b.at(m=Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(-38), 4, "X")):
                    b.box((-half, -.036, -.006), (half, .036, .006), GREEN, 0, ("-x", "+x"))
        for x in (-w / 6, w / 6):
            h = rise * math.sqrt(1 - (x / a) ** 2)
            b.box((x - .022, -.044, -below + .04), (x + .022, .04, h - .03), GREEN, .004)
        m = 8
        pts = [(a, -below), (-a, -below)]
        for i in range(m):
            pts += [(-a + w / m * (i + k / 4), -below - .09 * math.sin(PI * k / 4)) for k in range(1 if i else 1, 4)] + [(-a + w / m * (i + 1), -below - .012)]
        b.prism(pts[:-1], -.014, .014, GREEN, back=True)
    return make(f"arch_louvre_{round(w * 100)}", near)


def gate(w, h, rise):
    """Iron leaves of an arched doorway: bars, a scroll band, a sunburst head."""
    def near(b):
        a = w / 2
        o = op(0, w, 0, h, rise)
        b.prism(rim(o)[::-1], -.025, .025, GREEN, [rim(o, -.05, foot=-.05)[::-1]], back=True)
        b.box((-.035, -.03, .05), (.035, .03, h), GREEN, .006)
        for z in (.9, 1.12, h - .02):
            b.box((-a + .05, -.02, z), (a - .05, .02, z + .04), GREEN, .004)
        n = round(w / .125)
        for i in range(n + 1):
            x = -a + .05 + (w - .1) * i / n
            if abs(x) > .05:
                b.box((x - .009, -.009, .05), (x + .009, .009, h), GREEN, 0)
        for i in range(n):
            x = -a + .05 + (w - .1) * (i + .5) / n
            b.tube([(x + .045 * math.cos(t), 0, 1.03 + .045 * math.sin(t)) for t in [PI / 5 * k for k in range(10)]], .006, GREEN, 5, closed=True)
        for k in range(1, 8):
            t = PI * k / 8
            bar(b, (.18 * a * math.cos(t), h + .03 + .18 * rise * math.sin(t)), ((a - .05) * math.cos(t), h + (rise - .05) * math.sin(t)), .009, -.01, .01, GREEN)
        ring = [(.55 * a * math.cos(PI * i / 12), h + .55 * rise * math.sin(PI * i / 12)) for i in range(13)]
        for p, q in zip(ring, ring[1:]):
            bar(b, p, q, .011, -.012, .012, GREEN)
    return make(f"gate_{round(w * 100)}_{round((h + rise) * 100)}", near)


def rosette(r, mat):
    def near(b):
        ring = lambda q, n=28: [(q * math.cos(2 * PI * i / n), q * math.sin(2 * PI * i / n)) for i in range(n)]
        b.prism(ring(r), -.12, .02, mat, [ring(r * .86)])
        b.prism(ring(r * .22, 14), -.14, .02, mat)
        for k in range(12):
            t = 2 * PI * k / 12
            p = [(math.cos(t) * r * x - math.sin(t) * r * y, math.sin(t) * r * x + math.cos(t) * r * y) for x, y in ((.24, 0), (.42, -.10), (.66, -.13), (.80, 0), (.66, .13), (.42, .10))]
            b.prism(p, -.075, .02, mat)
    return make(f"rosette_{round(r * 100)}", near)


# ------------------------------------------------------------ masonry
def channelled(b, x0, x1, z0, z1, o, mat, course=.46, ahead=.07, ring=.52, key=PINK, y=0.0):
    """Courses of rusticated stucco round one arched opening: they stop at a ring of wedge stones, every other one of which is long."""
    if b.far:
        return
    n = max(1, round((z1 - z0) / course))
    s, g = (z1 - z0) / n, .022
    top, cx = o["z"] + o["h"], o["x"]
    R, H = o["w"] / 2 + ring, o["rise"] + ring

    def edge(z):                                               # half width kept free of courses at height z
        if z <= top:
            return o["w"] / 2
        q = (z - top) / H
        return R * math.sqrt(1 - q * q) if q < 1 else 0.0
    for i in range(n):
        a, c = z0 + i * s + g, z0 + (i + 1) * s - g
        for side in (-1, 1):
            far_x = x0 if side < 0 else x1
            if c <= top + .01:
                e0 = e1 = o["w"] / 2
            elif a < top:
                e0, e1 = R, edge(c)
            else:
                e0, e1 = edge(a), edge(c)
            if e0 <= 0 and e1 <= 0:
                if side < 0:
                    b.box((x0, y - ahead, a), (x1, y + .02, c), mat, .02, ("+y",))
                continue
            if c > top and a < top:                            # the course at the springing: under the ring it must not enter the opening
                e0 = R
            p, q = (far_x, a), (cx + side * e0, a)
            r, t = (cx + side * e1, c), (far_x, c)
            pts = [p, q, r, t] if side < 0 else [q, p, t, r]
            if abs(q[0] - p[0]) > .05:
                b.prism(pts, y - ahead, y + .02, mat)
    m = 11
    for k in range(m):                                         # wedge stones
        t0, t1 = PI * k / m + .012, PI * (k + 1) / m - .012
        long = 1.0 if k == m // 2 else (.92 if k % 2 else .80)
        a0, b0 = o["w"] / 2 + .01, o["rise"] + .01
        far_a, far_b = o["w"] / 2 + ring * long, o["rise"] + ring * long
        P = lambda A, B, t: (cx + A * math.cos(t), top + B * math.sin(t))
        centre = k == m // 2
        pts = [P(a0, b0, t0), P(far_a, far_b, t0), P(far_a, far_b, t1), P(a0, b0, t1)]
        b.prism(pts, y - ahead - (.07 if centre else .012), y + .02, key if centre else mat)


def loggia(b, x0, x1, y0, y1, z0, z1, floor="renew_oxide_floor"):
    """The gallery behind an arcade: floor, ceiling with joists, both ends."""
    if b.far:
        return
    b.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], floor, (0, 1))
    b.poly([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], TRIM, (0, 1))
    b.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], SHADE, (1, 2))
    b.poly([(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)], SHADE, (1, 2))
    n = round((x1 - x0) / .9)
    for i in range(1, n):
        x = lerp(x0, x1, i / n)
        b.box((x - .05, y0, z1 - .14), (x + .05, y1, z1 + .01), GREEN, .006, ("+z", "-y", "+y"))


def impost(b, x0, x1, y, z, mat=PINK):
    if not b.far:
        b.box((x0, y - .09, z - .20), (x1, y + .02, z - .13), mat, .01, ("+y",))
        b.box((x0, y - .12, z - .13), (x1, y + .02, z), mat, .015, ("+y",))


def inner_wall(b, xs, x0, x1, y, z0, z1, w, h, seed):
    """The wall at the back of a gallery with paired louvred doors."""
    if b.far:
        return
    ops = [op(x, w, z0 + .02, h, .28) for x in xs]
    b.wall(x0, x1, z0, z1, ops, SHADE, .24, y=y)
    for i, o in enumerate(ops):
        kind = (seed + i * 5) % 4
        with b.at(0, y, 0):
            b.trim(o, architrave(.16, .05), TRIM)
            hang(b, o, .24, .3, style="louvre" if kind != 2 else "sash", leaves=((0, 0), (0, 0), (0, 0), (75, 75))[kind], wood=GREEN, paint=GREEN)


def wing(b, x0, x1, seed, ends):
    """Six bays of arcade below, six of open gallery above. ends: (pier at the left, pier at the right) in metres."""
    y, a, c = REC, x0 + ends[0], x1 - ends[1]
    n = 6
    step = (c - a) / n
    xs = [a + step * (i + .5) for i in range(n)]
    low = [op(x, 2.36, FLOOR, 3.05, 1.18) for x in xs]
    high = [op(x, 2.24, FIRST + .02, 4.05, 1.12) for x in xs]
    cuts = [x0] + [a + step * i for i in range(1, n)] + [x1]
    b.wall(x0, x1, 0, STRING, low, LIME, THICK, y=y)
    b.wall(x0, x1, STRING, ORDER, high, LIME, THICK, SHADE, y=y)
    for i, (o, p, q) in enumerate(zip(low, cuts, cuts[1:])):
        channelled(b, p, q, .72, STRING - .12, o, LIME, y=y)
        impost(b, p, o["x"] - o["w"] / 2 + .02, y - .05, o["z"] + o["h"]); impost(b, o["x"] + o["w"] / 2 - .02, q, y - .05, o["z"] + o["h"])
    for o in high:
        with b.at(0, y, 0):
            b.trim(op(o["x"], o["w"], o["z"] + o["h"], 0, o["rise"]), architrave(.30, .08), PINK)
            keystone(b, o, .62, .26, .20, PINK, .06)
        s = o["z"] + o["h"]
        impost(b, o["x"] - o["w"] / 2 - .32, o["x"] - o["w"] / 2 + .02, y, s); impost(b, o["x"] + o["w"] / 2 - .02, o["x"] + o["w"] / 2 + .32, y, s)
        b.put(arch_louvre(o["w"], o["rise"]), o["x"], y + .22, s)
        if not b.far:
            rail(b, [(o["x"] - o["w"] / 2, y + .20), (o["x"] + o["w"] / 2, y + .20)], FIRST, 1.08, TRIM, .27, thick=.12, piers=False)
    for i in range(n + 1):                                     # flat columns between the arches
        x = a + step * i if 0 < i < n else (x0 + .42 if i == 0 and ends[0] > .5 else x1 - .42 if i == n and ends[1] > .5 else None)
        if x is not None:
            pilaster(b, x, .62, FIRST, ORDER, .14, LIME, "corinth", TRIM, y)
    yi = y + THICK
    loggia(b, x0 + .3, x1 - .3, yi, yi + LOGGIA, FLOOR, 5.55, "renew_sandstone_flag"); loggia(b, x0 + .3, x1 - .3, yi, yi + LOGGIA, FIRST, 13.35)
    inner_wall(b, xs, x0 + .3, x1 - .3, yi + LOGGIA, FLOOR, 5.56, 1.25, 2.75, seed); inner_wall(b, xs, x0 + .3, x1 - .3, yi + LOGGIA, FIRST, 13.36, 1.25, 2.9, seed + 2)
    if not b.far:
        for x in xs[::2]:
            ceiling_lamp(b, x, yi + 1.3, 5.55, .8); ceiling_lamp(b, x, yi + 1.3, 13.35, 1.3)


def centre(b, x0, x1):
    """Three bays with half columns, a pediment above and the doorway below."""
    m = (x0 + x1) / 2
    xs = [m - 3.62, m, m + 3.62]
    low = [op(x, 1.95, FLOOR, 3.25, .975) for x in xs]
    high = [op(x, 1.95, FIRST + .02, 4.2, .975) for x in xs]
    b.wall(x0, x1, 0, STRING, low, LIME, .5); b.wall(x0, x1, STRING, ORDER, high, LIME, THICK, SHADE)
    b.poly([(x0, REC + .02, 0), (x0, 0, 0), (x0, 0, ORDER), (x0, REC + .02, ORDER)], LIME, (1, 2))      # it steps out from the wings
    b.poly([(x1, 0, 0), (x1, REC + .02, 0), (x1, REC + .02, ORDER), (x1, 0, ORDER)], LIME, (1, 2))
    cuts = [x0, m - 1.81, m + 1.81, x1]
    for o, p, q in zip(low, cuts, cuts[1:]):
        channelled(b, p, q, .72, STRING - .12, o, LIME, ring=.46)
        b.put(gate(o["w"], o["h"], o["rise"]), o["x"], .30, o["z"])
        b.room(o, .52, .9)
    if not b.far:
        for x in (m - 1.81, m + 1.81):                         # plates of cut brass: the game letters them
            b.box((x - .36, -.115, 1.75), (x + .36, -.06, 2.3), "renew_shutter_darkteak", .008); b.poly([(x - .32, -.117, 1.79), (x + .32, -.117, 1.79), (x + .32, -.117, 2.26), (x - .32, -.117, 2.26)], "renew_brass_hand")
            wall_lamp(b, x, -.10, 3.35)
        b.box((m - 1.95, -.20, 5.02), (m + 1.95, -.06, 5.70), "renew_shutter_darkteak", .015)
        b.poly([(m - 1.85, -.202, 5.08), (m + 1.85, -.202, 5.08), (m + 1.85, -.202, 5.64), (m - 1.85, -.202, 5.64)], "sign_face")
    for o in high:
        b.trim(op(o["x"], o["w"], o["z"] + o["h"], 0, o["rise"]), architrave(.28, .08), PINK)
        keystone(b, o, .6, .24, .2, PINK, .06)
        s = o["z"] + o["h"]
        impost(b, o["x"] - o["w"] / 2 - .3, o["x"] - o["w"] / 2 + .02, 0, s); impost(b, o["x"] + o["w"] / 2 - .02, o["x"] + o["w"] / 2 + .3, 0, s)
        b.put(arch_louvre(o["w"], o["rise"]), o["x"], .22, s)
        if not b.far:
            rail(b, [(o["x"] - o["w"] / 2, .20), (o["x"] + o["w"] / 2, .20)], FIRST, 1.08, TRIM, .27, thick=.12, piers=False)
    shaft = column(.74, ORDER - FIRST - .02, "corinth", 0, TRIM, TRIM, LIME)
    for x in (m - 1.81, m + 1.81, m - 5.32, m + 5.32, m - 6.42, m + 6.42):
        b.put(shaft, x, .10, FIRST)
    loggia(b, x0 + .3, x1 - .3, THICK, THICK + LOGGIA, FIRST, 13.35)
    inner_wall(b, xs, x0 + .3, x1 - .3, THICK + LOGGIA, FIRST, 13.36, 1.35, 3.0, 1)
    # pediment
    z, e, h = ENTAB - .02, .62, 2.62
    half = (x1 - x0) / 2
    b.prism([(m - half, z), (m + half, z), (m, z + h + .1)], .12, .9, LIME, back=True)
    for d, t0, t1, ahead in ((0, 0, .16, .10), (0, .16, .42, e), (0, .42, .56, e + .10)):    # raking cornice in three steps
        for s in (-1, 1):
            k = h / half
            n = math.hypot(1, k)
            low_p, up = (m + s * (half + ahead), z - ahead * k), (m, z + h)
            off = lambda p, t: (p[0], p[1] + t * n)
            pts = [off(low_p, t0), off(up, t0), off(up, t1), off(low_p, t1)]
            b.prism(pts if s < 0 else pts[::-1], -ahead, .9, TRIM if t0 != .16 else LIME)
    if not b.far:
        for i in range(1, 26):                                 # small blocks under the sloping cornice
            for s in (-1, 1):
                x = m + s * half * i / 26
                zz = z + h * (1 - i / 26) - .02
                if zz > z + .12:
                    b.box((x - .09, -.34, zz - .09), (x + .09, .1, zz + .10), TRIM, .008, ("+y", "+z"))
        b.put(rosette(.62, PINK), m, .12, z + 1.12)
    b.box((m - .75, -.35, z + h + .42), (m + .75, .95, z + h + .84), TRIM, .02)
    b.put(urn(.95), m, .3, z + h + .84)
    b.tube([(m, 1.6, z), (m, 1.6, z + h + 4.6)], [.05, .025], "renew_iron_white", 8)          # a flagstaff without a flag
    for i in range(3):                                         # steps to the doors
        b.box((x0 + .9 - .0, -1.02 + .34 * i, 0), (x1 - .9, .1, .15 * (i + 1)), "renew_granite", .015, ("-z", "+y"))


def plain_side(b, length, seed, blank=False):
    """The sides and the court: the same storeys without galleries."""
    n = 0 if blank else max(1, round((length - .8) / 3.7))
    xs = [length * (i + .5) / n for i in range(n)]
    low, high = [op(x, 1.3, 1.15, 2.7, .28) for x in xs], [op(x, 1.3, 7.75, 3.1, .65) for x in xs]
    b.wall(0, length, 0, STRING, low, LIME, .26); b.wall(0, length, STRING, ORDER, high, LIME, .26)
    for i, (o, u) in enumerate(zip(low, high)):
        for k, q in enumerate((o, u)):
            b.trim(q, architrave(.2, .06), TRIM if k == 0 else PINK)
            if not b.far:
                b.box((q["x"] - .95, -.16, q["z"] - .16), (q["x"] + .95, .02, q["z"]), TRIM, .015, ("+y",))
            sty = (seed + i * 3 + k) % 5
            hang(b, q, .26, .25, style="louvre", leaves=((0, 0), (120, 120), (120, 120), (75, 0), (0, 0))[sty], wood=TRIM, paint=GREEN)
    if not b.far:
        for x in (.28, length - .28):
            for i in range(11):
                b.box((x - .28, -.06, .75 + i * .49), (x + .28, .02, .75 + i * .49 + .45), LIME, .02, ("+y",))


def build(b):
    n = len(RING)
    (px, py), (qx, qy) = RING[0], RING[1]
    length = math.hypot(qx - px, qy - py)
    ux, uy = (qx - px) / length, (qy - py) / length
    at = lambda s, y: (px + ux * s - uy * y, py + uy * s + ux * y)
    corner = {0: at(0, REC), 1: at(length, REC)}               # the wings stand 45 cm back, so the side walls begin there
    for i in range(n):
        p, q = RING[i], RING[(i + 1) % n]
        if i:
            p, q = corner.get(i, p), corner.get((i + 1) % n, q)
        b.section("front" if i == 0 else "sides" if i in (1, 7) else "court")
        with b.front(p, q) as run:
            if i == 0:
                wing(b, 0, WING, 3, (.9, 0)); centre(b, WING, length - WING); wing(b, length - WING, length, 6, (0, .9))
                for x in (WING - .16, length - WING + .16):    # rain pipes in the two inner corners
                    b.tube([(x, REC - .13, .1), (x, REC - .13, ENTAB - .7)], .055, LIME, 10)
                    if not b.far:
                        for z in (.9, 2.6, 4.4, 7.6, 9.6, 11.6, 13.4):
                            b.tube([(x, REC - .13, z), (x, REC - .13, z + .09)], .068, LIME, 10)
            else:
                plain_side(b, run, i, run < 5)
    # mouldings run round the whole building; the front path steps out round the centre
    b.section("crown")
    front = [at(0, REC), at(WING, REC), at(WING, 0), at(length - WING, 0), at(length - WING, REC), at(length, REC)]
    ring = front + RING[2:]
    b.sweep(ring, plinth(0, .66, .12), PINK, True)
    b.sweep(ring, band(STRING - .10, .42, .24), PINK, True); b.sweep(ring, band(STRING + .30, .45, .16), TRIM, True)
    b.sweep(ring, [(.06, ORDER - .04), (.06, ORDER + .16), (.10, ORDER + .18), (.10, ORDER + .36), (.16, ORDER + .42), (.16, ORDER + .47), (0, ORDER + .48)], TRIM, True)
    b.sweep(ring, [(.02, ORDER + .47), (.02, ORDER + .98)], LIME, True)
    b.sweep(ring, cornice(ORDER + .95, ENTAB - ORDER - .95, .72), TRIM, True)
    dentils(b, ring + ring[:1], ORDER + 1.03, .13, .13, .10, .27, TRIM, .10)
    walk = [at(.12, REC + .12), at(WING + .12, REC + .12)], [at(length - WING - .12, REC + .12), at(length - .12, REC + .12)]
    for path in walk:
        rail(b, path, ENTAB, TOP - ENTAB, TRIM, .34, 3.45, .16)
    b.sweep([corner[1], *RING[2:], corner[0]], [(-.02, ENTAB - .02), (-.02, TOP - .12), (.06, TOP - .10), (.06, TOP), (-.36, TOP), (-.36, ENTAB - .02)], LIME)
    b.poly([(x, y, ENTAB + .02) for x, y in ring], "landmark_roof_terrace", (0, 1))
    if not b.far:
        for path in walk:
            for x, y in path:
                b.put(urn(.95), x, y, TOP + .05)


VIEWS = dict(
    target=dict(cam=(-15.5, 42.0, 1.75), look=(-6.5, 0, 6.6), lens=28, sun=(262, 42)),
    front=dict(cam=(-52, 21, 4), look=(0, 0, 9), lens=30, sun=(262, 42)), close=dict(cam=(-9.5, 13, 1.7), look=(-.5, 3.2, 5.2), lens=24, sun=(262, 42)),
    upper=dict(cam=(-12.5, 3, 9.5), look=(0, -3.0, 11.2), lens=26, sun=(262, 42)), back=dict(cam=(48, -30, 14), look=(5, 0, 7), lens=28, sun=(140, 45)),
    far=dict(cam=(-52, 21, 4), look=(0, 0, 9), lens=30, sun=(262, 42)))
