"""The streets round Lal Dighi: painted kerbs, the blue and white railings and lamp posts, lane marks, crossings, the tram track and its wires,
signals, and what stands and drives there. Frame of kit_mahakaran_site.py: metres round the secretariat's pivot, X east, Y north.

From photographs (Wikimedia Commons, only looked at; Docs/Kolkata/MAHAKARAN_STUDY.md): white turned balusters with a blue diamond in every panel
between pointed blue posts; lamp posts on a square blue foot with a white fluted shaft and blue scrolled arms; kerb stones painted blue and
white by turns; white crossings; rust-brown tram poles; yellow taxis. From the map (OpenStreetMap, ODbL): roads, kerbs, the two tram tracks.
"""
import math
import random

from mathutils import Matrix, Vector

import kit_landmark_lib as lib
from kit_landmark_lib import PI, lerp, make
from kit_landmark_parts import GLOBE, spiral

ROAD = -.15
BLUE, WHITE = "mahakaran_paint_sky", "mahakaran_paint_white"
OUT, EAST = Vector((-.3588, -.9334)), Vector((.9334, -.3588))
TRAMS = [  # the two tracks: up the east side of the garden (2 m east of the map at the south end, clear of the walk round the water), round the corner, away to the east
    [(27.6, -244.8), (29.2, -239.8), (46.4, -187.2), (63.7, -134.6), (74.7, -103.9), (80.3, -97.8), (88.0, -92.8), (107.3, -82.8), (119.3, -77.9), (134.0, -73.9), (146.1, -74.9), (162.0, -78.1), (170.2, -80.2), (216.4, -96.2), (254.6, -109.4), (308.9, -128.2)],
    [(30.4, -244.8), (31.8, -240.6), (49.0, -188), (66.1, -135.4), (76.9, -105.2), (81.9, -99.7), (89.3, -94.9), (108.3, -85.1), (120.7, -80.1), (134.2, -76.4), (150.8, -77.8), (169.2, -82.5), (182.2, -87.0), (231.2, -104.0), (283.8, -122.1), (308.9, -130.8)]]
ISLAND = [(116, -52), (118.5, -56.2), (147, -64.6), (150.5, -62), (163.2, -20.5), (166.3, 22), (165.5, 40), (160, 36), (139.5, 17), (124.6, -24.3)]  # the church's own block
STALLS = [(67.6, -184), (76.4, -184), (79.6, -173.8), (83.8, -161.0), (86.3, -153.6), (89.2, -144.6), (93.3, -133.9), (95.6, -134.6), (98.8, -124.2), (86.6, -120.4)]  # the paved apron under the booths beside the tram yard: the map puts them in the carriageway
SHOPWALK = [(117.2, -109.6), (114.74, -108.76), (46.04, -311.16), (48.5, -312)]  # the footpath before the row of small shops
LANES = [  # (centre line, distance of the lane marks from it, solid line in the middle)
    ([(-129.5, 14), (-148.8, -56), (-168, -118), (-191.5, -190), (-206, -238)], (-4.9, 4.9), True),
    ([(-119.5, 44), (-109, 72), (-101, 97)], (-3.4, 3.4), True),
    ([(-100, 105), (-92, 135), (-87.5, 158)], (-4.0, 4.0), True),
    ([(114, -38), (125.5, -8), (135, 12), (149, 27)], (0,), False),
    ([(156.5, -58), (166.5, -20), (170.5, 30), (174, 60)], (0,), False),
    ([(103, -106), (92.5, -140), (78, -186), (60, -240)], (-3.6, 3.6), True),
    ([(-60, 201), (30, 178), (118, 153), (178, 138)], (0,), False)]
CROSSINGS = [  # (place in the road, direction of the road): zebra with its stop lines, reaching from kerb to kerb
    ((-120.0, 42.5), (.32, .95)), ((-134.0, -4.0), (.27, .96)), ((112.2, -44.0), (.36, .93)), ((157.6, -55.0), (.28, .96)), ((107.0, -96.0), (.31, .95)), ((-94.5, 126.0), (.22, .97))]


def curve(points, step=1.5):
    """A smooth line through mapped points."""
    p = [Vector(q) for q in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        n = max(1, int((p[i + 1] - p[i]).length / step))
        for k in range(n):
            t = k / n
            a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            m0, m1 = (c - a) * .5, (d - b) * .5
            lo, L = (b - a).length + 1e-6, (c - b).length
            m0, m1 = (m0.normalized() * L), (m1.normalized() * L)
            out.append((2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * m0 + (-2 * t ** 3 + 3 * t * t) * c + (t ** 3 - t * t) * m1)
    return out + [p[-2]]


def ribbon(m, line, a, b, z, mat):
    """A strip on the ground between two distances to the left of a line."""
    side = []
    for i in range(len(line)):
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side.append(Vector((-d.y, d.x)))
    a, b = min(a, b), max(a, b)
    rows = [[(*(p + s * k), z) for p, s in zip(line, side)] for k in (a, b)]
    run = [0.0]
    for p, q in zip(line, line[1:]):
        run.append(run[-1] + (q - p).length)
    m.grid(rows, mat, run, [0, b - a])


def kerb_from(p, d, rings, far=24.0):
    """Distance from p along d to the nearest kerb."""
    best = far
    for ring in rings:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            e = (b[0] - a[0], b[1] - a[1])
            den = d.x * e[1] - d.y * e[0]
            if abs(den) < 1e-9:
                continue
            w = (a[0] - p.x, a[1] - p.y)
            t, u = (w[0] * e[1] - w[1] * e[0]) / den, (w[0] * d.y - w[1] * d.x) / den
            if t > 0 and 0 <= u <= 1:
                best = min(best, t)
    return best


def painted_kerb(m, ring, z, keep=lambda p: True):
    """Kerb stones half a metre long, blue and white by turns, slightly uneven as laid by hand."""
    rng = random.Random(5)
    k = 0
    for a, b in zip(ring, ring[1:] + ring[:1]):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        n = max(1, round(L / .52))
        with m.at(a.x, a.y, 0, math.degrees(math.atan2(b.y - a.y, b.x - a.x))):
            for i in range(n):
                x0, x1, e = i * L / n + .004, (i + 1) * L / n - .004, rng.uniform(-.006, .006)
                if keep(a.lerp(b, (i + .5) / n)):
                    m.box((x0, -.004 + e, ROAD - .08), (x1, .20, z + .004 + e * .5), BLUE if k % 2 else WHITE, .016, ("-z", "+y"))
                k += 1


def marks(m, rings):
    """Lane marks, crossings and stop lines, a little worn."""
    z = ROAD + .016
    for points, offs, solid in LANES:
        line = curve(points, .8)
        if solid:
            for s in (-.16, .16):
                ribbon(m, line, s - .055, s + .055, z, "mahakaran_line_worn")
        for o in offs:
            for i in range(0, len(line) - 4, 8):
                ribbon(m, line[i:i + 4], o - .065, o + .065, z, "mahakaran_line_worn")
    for p, d in CROSSINGS:
        p, d = Vector(p), Vector(d).normalized()
        n = Vector((-d.y, d.x))
        l, r = kerb_from(p, n, rings), kerb_from(p, -n, rings)
        for k in range(int((l + r - .8) / 1.05)):
            q = p + n * (-r + .7 + k * 1.05)
            m.poly([(*(q + n * u + d * v), z + .002) for u, v in ((-.25, -1.7), (-.25, 1.7), (.25, 1.7), (.25, -1.7))], "mahakaran_line_worn", (0, 1))
        mid = (l - r) / 2
        for s in (-1, 1):                                          # traffic keeps to the left and stops before the crossing
            a, b = (mid + .3, l - .4) if s < 0 else (-r + .4, mid - .3)
            m.poly([(*(p + n * u + d * v), z + .002) for u, v in ((a, s * 3.1 - .17), (b, s * 3.1 - .17), (b, s * 3.1 + .17), (a, s * 3.1 + .17))][::-1], "mahakaran_line_worn", (0, 1))
    # repairs in the tar, manhole lids, drains
    rng = random.Random(12)
    for points, _, _ in LANES:
        line = curve(points, 1.0)
        for i in range(5, len(line) - 6, 17):
            d = (line[i + 1] - line[i]).normalized()
            n, q = Vector((-d.y, d.x)), line[i] + Vector((-d.y, d.x)) * rng.uniform(-6, 6)
            if kerb_from(q, n, rings) > 23 or kerb_from(q, -n, rings) > 23:
                continue
            if i % 2:
                a, b = rng.uniform(.8, 3.2), rng.uniform(.5, 1.3)
                m.poly([(*(q + d * u + n * v), ROAD + .008) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))], "mahakaran_tar_patch", (0, 1))
            else:
                m.poly([(q.x + .34 * math.cos(2 * PI * k / 24), q.y + .34 * math.sin(2 * PI * k / 24), ROAD + .012) for k in range(24)], "renew_iron_worn", (0, 1))


def tracks(m):
    """Two tracks of 1435 mm in setts, the rails flush with the road."""
    z = ROAD + .021
    for points in TRAMS:
        line = curve(points, 1.0)
        ribbon(m, line, -1.18, 1.18, z, "renew_sett")
        for s in (-1, 1):
            ribbon(m, line, s * .7175 + s * .036, s * .7175 - s * .036, z + .006, "transit_rail_polished")
            ribbon(m, line, s * .7175 - s * .036, s * .7175 - s * .078, z + .004, "transit_groove_dirt")
            ribbon(m, line, s * .7175 - s * .078, s * .7175 - s * .10, z + .006, "transit_rail_worn")


# ------------------------------------------------------------ pieces
PITCH = 1.5


def _railing(b):
    """One bay: a pointed blue post at the left end, eleven white balusters, a blue diamond, a blue foot."""
    b.box((-.07, -.07, 0), (.07, .07, 1.06), BLUE, .012)
    b.lathe([(.10, 1.06), (.10, 1.09), (.055, 1.12), (.075, 1.17), (.055, 1.23), (.001, 1.36)], WHITE, 10)
    b.box((.07, -.055, 0), (PITCH - .07, .055, .16), BLUE, .012)
    b.box((.07, -.035, .16), (PITCH - .07, .035, .19), WHITE, .006)
    b.box((.07, -.04, .93), (PITCH - .07, .04, .985), WHITE, .010)
    b.box((.07, -.022, .55), (PITCH - .07, .022, .58), WHITE, .004)
    n = 11
    for i in range(n):
        x = lerp(.15, PITCH - .15, i / (n - 1))
        with b.at(x, 0, .19):
            b.lathe([(.030, 0), (.030, .05), (.018, .08), (.026, .20), (.031, .30), (.020, .42), (.015, .58), (.022, .66), (.030, .70), (.030, .74)], WHITE, 7)
        with b.at(x, 0, .985):
            b.lathe([(.016, 0), (.030, .035), (.020, .075), (.001, .13)], WHITE, 6)
    c, cz = PITCH / 2, .565
    b.prism([(c - .46, cz), (c, cz - .34), (c + .46, cz), (c, cz + .34)], -.044, .044, BLUE, back=True)
    for s in (-1, 1):
        b.prism([(c - .22, cz), (c, cz - .16), (c + .22, cz), (c, cz + .16)], s * .044 - .012, s * .044 + .012, WHITE, back=True)
        b.prism([(c - .13, cz), (c, cz - .095), (c + .13, cz), (c, cz + .095)], s * .054 - .012, s * .054 + .012, BLUE, back=True)


def _stub(b):
    """The low post that ends a railing and guards the footpath."""
    b.box((-.13, -.13, 0), (.13, .13, .12), BLUE, .015)
    b.box((-.10, -.10, .12), (.10, .10, .62), BLUE, .015)
    b.box((-.125, -.125, .62), (.125, .125, .67), WHITE, .012)
    b.lathe([(.09, .67), (.12, .72), (.13, .80), (.10, .88), (.06, .92), (.075, .95), (.05, 1.0), (.001, 1.08)], WHITE, 14, wave=lambda a, z: 1 + .03 * math.cos(8 * a))


HIGH = 4.7


def _post(b):
    """The lamp post of the square."""
    b.box((-.24, -.24, 0), (.24, .24, .10), "renew_granite", .015)
    b.box((-.20, -.20, .10), (.20, .20, .24), BLUE, .015)
    b.box((-.155, -.155, .24), (.155, .155, .98), BLUE, .014)
    for k in range(4):
        with b.at(0, 0, 0, 90 * k):
            b.box((-.10, -.166, .34), (.10, -.150, .88), WHITE, .006, ("+y",))
            b.box((-.075, -.172, .37), (.075, -.160, .85), BLUE, .005, ("+y",))
    b.box((-.20, -.20, .98), (.20, .20, 1.05), BLUE, .014)
    b.lathe([(.12, 1.05), (.17, 1.13), (.185, 1.24), (.16, 1.36), (.10, 1.43)], WHITE, 24, wave=lambda a, z: 1 + .05 * math.cos(10 * a + z * 18))
    b.lathe([(.12, 1.43), (.125, 1.47), (.10, 1.51)], BLUE, 18)
    b.lathe([(.095, 1.51), (.088, 2.4), (.074, 3.62)], WHITE, 32, wave=lambda a, z: 1 - .07 * abs(math.sin(6 * a)))
    b.lathe([(.075, 3.62), (.10, 3.66), (.10, 3.72), (.07, 3.76), (.065, 3.98), (.10, 4.03), (.12, 4.10), (.09, 4.16), (.06, 4.22), (.055, HIGH - .12), (.10, HIGH - .06), (.13, HIGH)], BLUE, 18)
    for k in range(4):
        with b.at(0, 0, 0, 90 * k):
            b.tube([(x, 0, z) for x, z in [(.06, 3.86), (.14, 3.80), (.26, 3.86), (.34, 3.98), (.44, 4.06), (.52, 4.02)]], .016, BLUE, 6)
            b.tube([(x, 0, z) for x, z in spiral(.20, 3.98, .075, .02, -PI / 2, 1.2, 12)], .011, BLUE, 5)
            with b.at(.52, 0, 4.02):
                b.lathe([(.001, -.05), (.032, -.02), (.028, .02), (.001, .05)], WHITE, 8)


def _globe(b):
    """An opal ball with its metal cap."""
    n, r = 20, .235
    b.lathe([(max(.001, r * math.sin(PI * (.12 + .84 * i / n))), .235 - r * math.cos(PI * (.12 + .84 * i / n))) for i in range(n + 1)], GLOBE, 56)
    b.lathe([(.075, .455), (.095, .463), (.06, .51), (.02, .55), (.028, .59), (.001, .65)], BLUE, 20)


def _lantern(b):
    """The six-sided lantern of the tall posts: opal panes between blue bars, a hood with a spike."""
    six = lambda r, z: [(r * math.cos(PI * k / 3), r * math.sin(PI * k / 3), z) for k in range(6)]
    lo, hi, h = six(.145, .05), six(.245, .60), .60
    for k in range(6):
        j = (k + 1) % 6
        b.poly([lo[k], lo[j], hi[j], hi[k]], GLOBE)
        b.tube([lo[k], hi[k]], .015, BLUE, 6)
        b.tube([lo[k], lo[j]], .014, BLUE, 6)
        b.tube([hi[k], hi[j]], .018, BLUE, 6)
        a, c = six(.30, h), six(.10, h + .19)
        b.poly([a[k], a[j], c[j], c[k]], BLUE)
        b.poly([a[j], a[k], (0, 0, h - .01)], BLUE)
        b.poly([(*six(.30, 0)[k][:2], h), (*six(.30, 0)[k][:2], h - .035), (*six(.30, 0)[j][:2], h - .035), (*six(.30, 0)[j][:2], h)], BLUE)
    b.lathe([(.12, 0), (.15, .02), (.15, .05), (.001, .055)], BLUE, 24)
    b.lathe([(.105, h + .18), (.12, h + .20), (.075, h + .25), (.03, h + .29), (.05, h + .33), (.03, h + .37), (.012, h + .42), (.001, h + .56)], WHITE, 20)


TALL = 1.22


def lamp(w, x, y, z=0.0, lit=True, lantern=False):
    """A ball on the common post; the tall posts along the railing before the building carry a lantern (photos y12 and y11)."""
    k = TALL if lantern else 1.0
    w.put(make("lamp_post_square", _post), x, y, z, 0, (1, 1, k))
    w.put(make("lamp_glow_lantern", _lantern) if lantern else make("lamp_glow_square", _globe), x, y, z + HIGH * k, group="lamp")
    if lit:
        w.light("point", x, y, z + HIGH * k + .25, 2400, 2700, (0, 0, -1), 160, 14, "lamp")


def _tram_pole(b):
    b.box((-.2, -.2, 0), (.2, .2, .14), "renew_granite", .02)
    b.lathe([(.13, .14), (.125, 2.2), (.10, 2.25), (.095, 5.2), (.075, 5.25), (.07, 7.9), (.09, 7.95), (.001, 8.05)], "transit_wear_rust", 14)
    b.tube([(0, 0, 6.35), (0, -3.1, 6.35)], .032, "transit_wear_rust", 8)
    b.tube([(0, 0, 7.3), (0, -2.9, 6.4)], .012, "mahakaran_wire", 5)
    b.tube([(0, -2.3, 6.33), (0, -2.3, 6.12)], .018, "mahakaran_wire", 5)


def _signal(b):
    """Traffic lights on a pole, with an arm over the road."""
    b.box((-.2, -.2, 0), (.2, .2, .10), "renew_granite", .015)
    for i in range(6):
        b.lathe([(.075, .10 + i * .25), (.075, .35 + i * .25)], WHITE if i % 2 else BLUE, 14)
    b.lathe([(.07, 1.6), (.055, 5.6), (.001, 5.66)], "renew_zinc", 14)
    b.tube([(0, 0, 5.3), (0, -1.6, 5.55), (0, -3.2, 5.6)], .035, "renew_zinc", 8)
    for y, z in ((-.17, 2.5), (-3.2, 4.85)):
        with b.at(0, y, z):
            b.box((-.14, -.15, 0), (.10, .15, .92), "renew_iron_paint", .02)
            for k, c in enumerate(("mahakaran_leaf_herb", "mahakaran_petal_yellow", "mahakaran_sign_red")):
                with b.at(m=Matrix.Translation((-.145, 0, .17 + k * .28)) @ Matrix.Rotation(-PI / 2, 4, "Y")):
                    b.lathe([(.10, 0), (.07, .015), (.001, .02)], "renew_still_glass" if k < 2 else c, 14)
                    b.lathe([(.115, -.01), (.115, .13), (.105, .13), (.105, 0)], "renew_iron_paint", 14, -20, 200)


def _spear(b):
    """The churchyard railing: iron spears on a low plastered wall, 2 m."""
    b.box((-1, -.16, 0), (1, .16, .55), "mahakaran_cream_wash", 0, ("-z",))
    b.box((-1, -.20, .55), (1, .20, .63), "mahakaran_white_wash", 0)
    for z in (.80, 1.52):
        b.box((-1, -.02, z), (1, .02, z + .045), "renew_iron_paint", .005, ("-x", "+x"))
    for i in range(14):
        x = -1 + (i + .5) * 2 / 14
        b.box((x - .010, -.010, .63), (x + .010, .010, 1.68), "renew_iron_paint", 0)
        with b.at(x, 0, 1.68):
            b.lathe([(.010, 0), (.030, .04), (.022, .07), (.001, .17)], "renew_iron_paint", 6)


def _pier(b):
    b.box((-.26, -.26, 0), (.26, .26, 1.75), "mahakaran_cream_wash", .02)
    b.box((-.32, -.32, 1.75), (.32, .32, 1.87), "mahakaran_white_wash", .02)
    with b.at(0, 0, 1.87):
        b.lathe([(.16, 0), (.10, .06), (.20, .22), (.18, .34), (.06, .42), (.001, .48)], "mahakaran_white_wash", 16)


for _n, _f in dict(street_railing=_railing, street_stub=_stub, street_tram_pole=_tram_pole, street_signal=_signal, street_spear=_spear, street_pier=_pier).items():
    make(_n, _f)


# ------------------------------------------------------------ where they stand
class Fences:
    """Runs of railing; what they block is kept for the collision set."""

    def __init__(self, w, blocked=None):
        self.w, self.lines, self.discs, self.blocked = w, [], [], blocked or (lambda p, r: False)

    def run(self, points, gaps=(), inset=.45, piece="street_railing", pitch=PITCH, half=.09, high=1.15, ends="street_stub"):
        """points in the anticlockwise order of the block they belong to: the inset goes to the left. gaps: (point, half width)."""
        for a, b in zip(points, points[1:]):
            a, b = Vector(a), Vector(b)
            d = (b - a).normalized()
            n, L = Vector((-d.y, d.x)), (b - a).length
            yaw = math.degrees(math.atan2(d.y, d.x))
            count = int((L - .6) / pitch)
            start = (L - count * pitch) / 2
            open_ = lambda c: self.blocked(c, .5) or any((c - Vector(g)).length < h for g, h in gaps)
            state, first = False, None
            for i in range(count + 1):
                p = a + d * (start + i * pitch) + n * inset
                ok = i < count and not open_(p + d * pitch / 2)
                if ok:
                    shift = pitch / 2 if piece == "street_spear" else 0
                    self.w.put(piece, *(p + d * shift), 0, yaw)
                    if not state:
                        first = p
                        self.end(p - d * .16, ends)
                elif state:
                    self.lines.append((first, p, half, high))
                    self.end(p + d * .16, ends)
                state = ok

    def end(self, p, piece):
        self.w.put(piece, p.x, p.y, 0, math.degrees(math.atan2(EAST.y, EAST.x)))
        self.discs.append((p.x, p.y, .17 if piece == "street_stub" else .3, 1.1))


def furnish(w, P, land, garden, tank_ring, blocked):
    """Railings, lamps, tram poles, signals. Returns the Fences with everything a body meets."""
    F = Fences(w, blocked)
    a, b = P["front"]
    d = (b - a).normalized()
    n = Vector((-d.y, d.x))
    top, stage, side = P["walk"]
    zebra = [a + d * 9.8, b - d * 9.2]                             # the crossings at both ends of the front
    # the garden along the road, along the west road; open at the broad walk, at the crossings and at the small gates
    F.run([b - d * 1.5, a + d * 1.5], [(top, 9.8)] + [(z, 2.6) for z in zebra], .45)
    west = [(-115.3, 10.7), (-137.2, -56.1), (-199.2, -244.8)]
    F.run([(p[0] - .2, p[1] - 1.5) for p in west], [((-134.7, -4), 3.0), ((-126, -22), 2.4), ((-143, -74), 3), ((-160, -125), 3), ((-178, -180), 3), ((-116.5, 7), 3.6)], .5)
    # the garden along the tram track
    east = P["track_side"]
    F.run(east, [((41, -205), 2.6), ((52.5, -166), 2.6), ((64, -127), 2.6), ((92, -88.5), 3.0)], .5)
    # the footpath before the secretariat
    kerb = [(-111.4, 25.6), (101.8, -52.5)]
    door = Vector(kerb[0]).lerp(Vector(kerb[1]), .5)
    k0, k1 = Vector(kerb[0]), Vector(kerb[1])
    kd = (k1 - k0).normalized()
    F.run(kerb, [(EAST * -1 + OUT * 14, 10.0)] + [(k0 + kd * (z - k0).dot(kd), 2.6) for z in zebra], .45)
    # the footpath before the post office and its neighbours
    F.run([(-203.1, -194.0), (-168.4, -87.7), (-139.5, 29.6)], [((-146.5, 1.0), 3.2), ((-154, -34), 5), ((-161, -62), 4), ((-171, -96), 5), ((-184, -136), 4), ((-141, 24), 4)], .45)
    # the churchyard
    isl = [Vector(p) for p in ISLAND]
    F.run([tuple(p) for p in isl + isl[:1]], [((128.4, -59.0), 3.2), ((164.5, -2), 2.4)], .95, "street_spear", 2.0, .17, 1.7, "street_pier")
    # lamps: both kerbs of the front road, the broad walk, the west road, the yard
    for i in range(8):
        p = a + d * (12 + i * ((b - a).length - 24) / 7) - n * 1.05
        if abs((p - top).dot(d)) > 9.5:
            lamp(w, p.x, p.y, .03)
            F.discs.append((p.x, p.y, .24, 5))
    for i in range(12):
        q = EAST * (-99 + i * 18) + OUT * 13.1
        lamp(w, q.x, q.y, 0, True, True)
        F.discs.append((q.x, q.y, .24, 5))
    for q in ((113.2, -36.5), (120.0, -19.5), (127.5, .5)):          # round the east corner: by the crossing and down the side street
        q = Vector(q)
        near = min((ring for ring in land), key=lambda r: min((Vector(c) - q).length for c in r))
        c = min((Vector(u).lerp(Vector(v), t / 40) for u, v in zip(near, near[1:] + near[:1]) for t in range(41)), key=lambda c: (c - q).length)
        mid = sum((Vector(v) for v in near), Vector((0, 0))) / len(near)
        c = c + (mid - c).normalized() * .75
        if not blocked(c, .4):
            lamp(w, c.x, c.y, 0, True, True)
            F.discs.append((c.x, c.y, .24, 5))
            print("CORNER LAMP", tuple(round(v, 1) for v in c), flush=True)
    out = (stage - top).normalized()
    for s in (-1, 1):
        for k in range(3):
            p = top + out * (10 + k * 16) + side * s * -(lerp(9, 11, (10 + k * 16) / (stage - top).length) - .7)
            lamp(w, p.x, p.y, .045)
            F.discs.append((p.x, p.y, .24, 5))
    for line, inset, gap in ((east, 1.1, 18.0), (west, 1.1, 18.0), ([(-203.1, -194.0), (-168.4, -87.7), (-139.5, 29.6)], 1.1, 18.0), ([(51.4, -244.8), (105.0, -80.5)], 1.0, 16.0), ([(77.3, -244.8), (135.6, -73.4)], .8, 20.0)):
        for p, q in zip(line, line[1:]):
            p, q = Vector(p), Vector(q)
            u = (q - p).normalized()
            for i in range(int((q - p).length / gap)):
                c = p + u * (gap * (i + .5)) + Vector((-u.y, u.x)) * inset
                if not blocked(c, .7):
                    lamp(w, c.x, c.y, ROAD if line[0][0] == 51.4 else 0, False)
                    F.discs.append((c.x, c.y, .24, 5))
    # tram poles beside the outer track and the wire over both
    for t, (points, sgn) in enumerate(zip(TRAMS, (1, -1))):
        line = curve(points, 1.0)
        w.section("wires")
        w.tube([(*p, 6.02) for p in line[::6] + [line[-1]]], .010, "mahakaran_wire", 5)
        for i in range(8, len(line) - 4, 26):
            u = (line[i + 1] - line[i]).normalized()
            v = Vector((-u.y, u.x)) * sgn
            far = 2.3
            if line[i].x > 98:                                     # in the road the pole stands behind the kerb and a wire reaches over
                far = kerb_from(line[i], v, land + [garden, ISLAND]) + .6
            c = line[i] + v * far
            if blocked(c, .4) or far > 13:
                continue
            if far > 3:
                w.tube([(c.x, c.y, 6.9), (*line[i], 6.06)], .009, "mahakaran_wire", 4)
            w.put("street_tram_pole", c.x, c.y, 0 if line[i].x > 98 else ROAD, math.degrees(math.atan2(u.y, u.x)) + (0 if sgn > 0 else 180))
            F.discs.append((c.x, c.y, .22, 6))
    rings = land + [garden, ISLAND]
    for p, u in CROSSINGS[:5]:
        p, u = Vector(p), Vector(u).normalized()
        v = Vector((-u.y, u.x))
        for s in (-1, 1):                                          # beside the stop line, on the driver's side
            reach = kerb_from(p, v * -s, rings) + .55
            c = p + v * -s * reach + u * s * 5.5
            if reach < 20 and not blocked(c, .4):
                w.put("street_signal", c.x, c.y, 0, math.degrees(math.atan2(u.y, u.x)) + (180 if s < 0 else 0))
                F.discs.append((c.x, c.y, .2, 5))
    return F


def traffic():
    """(asset, x, y, z, yaw): what stands and drives. Models face +X; India keeps to the left."""
    rows = []
    east = math.degrees(math.atan2(EAST.y, EAST.x))

    def front(what, u, out, yaw):
        p = EAST * u + OUT * out
        rows.append((what, p.x, p.y, ROAD, east + yaw))
    taxi, van, bus, mini = "SM_vehicle_taxi_static", "SM_vehicle_van_delivery", "SM_vehicle_city_bus_static", "SM_transit_minibus"
    for u in (20.0, 26.2, 32.1, 38.6):                              # the taxi stand before the east wing
        front(taxi, u, 16.0, 0 if u != 32.1 else 1.2)
    front(taxi, -66, 16.0, 0)
    front(taxi, -72.4, 16.1, -.8)
    front(taxi, -90, 21.0, 0)
    front(taxi, 58, 25.0, 180)
    front(van, -30, 28.0, 180)
    front(mini, 84, 24.2, 180)

    def along(what, line, share, off, back):
        pts = curve(line, 1.0)
        i = int(share * (len(pts) - 2))
        u = (pts[i + 1] - pts[i]).normalized()
        p = pts[i] + Vector((-u.y, u.x)) * off
        rows.append((what, p.x, p.y, ROAD if what != "SM_transit_tram_static" else ROAD + .027, math.degrees(math.atan2(u.y, u.x)) + (180 if back else 0)))
    west, south = LANES[0][0], LANES[5][0]                           # both lines run south: +off is the left of a driver going south
    along(taxi, west, .16, 7.2, False)
    along(taxi, west, .40, 2.6, False)
    along(bus, west, .52, 7.0, False)
    along(taxi, west, .68, -7.6, True)
    along(taxi, west, .30, -7.6, True)
    along(taxi, west, .27, -2.6, True)
    along(taxi, LANES[1][0], .5, -1.9, False)
    along(taxi, LANES[4][0], .42, 2.0, False)
    along(taxi, south, .30, 5.6, False)
    along(taxi, south, .37, 5.6, False)
    along(mini, south, .62, 1.9, False)
    along(taxi, south, .55, -5.2, True)
    along("SM_transit_tram_static", TRAMS[0], .335, 0, False)
    along("SM_transit_tram_static", TRAMS[1], .13, 0, True)
    along("SM_transit_tram_static", TRAMS[1], .80, 0, True)
    # what drives (mahakaran_life.json, PerfectWorldPlaceLife.cpp) needs its lane free: nothing that stands may stand there
    import json
    import os
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "landmarks", "mahakaran_life.json")
    lanes = [[Vector((x / 100, -y / 100)) for x, y in l["at"]] for l in json.load(open(path, encoding="utf-8"))["lanes"]] if os.path.exists(path) else []
    return [r for r in rows if not any((Vector(r[1:3]) - q).length < (3.2 if r[0] in (taxi, van) else 3.9 if "tram" not in r[0] else 1.5) for l in lanes for q in l)]


def track_side():
    """The kerb of the garden along the tram track, from south to north. The map draws the garden across the track."""
    line, out = curve(TRAMS[0], 1.0), []
    for i in range(0, len(line) - 1, 6):
        d = (line[i + 1] - line[i]).normalized()
        p = line[i] + Vector((-d.y, d.x)) * 1.9
        if p.x > 106:
            break
        out.append((p.x, p.y))
    return out


def on_track(p, by=3.4):
    return any((p - q).length < by for t in TRAMS for q in curve(t, 1.5))
