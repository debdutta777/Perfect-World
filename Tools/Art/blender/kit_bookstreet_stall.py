"""The bookstall of the book street and everything in it: carcass, counter, glass cases, awning, closing leaves, sign, lamps, books.

One module: 3.60 m wide, 1.80 deep, counter 0.92 high, eaves 2.56, top 3.02 (depth 1.5 to 2 m: Docs/Kolkata/landmarks.md row 44 [E]; the
rest is estimated from a person of 1.65 m in the target picture). A narrow module of 1.63 m fills short gaps. Front to -Y, pivot in the
middle of the footprint on the paving. Pieces are drawn with kit_landmark_lib.Mesh and registered there, so far versions, glass and lamps
follow the same rules as the landmarks.

BOOKS are boxes of 5 faces whose UVs point at one painted spine or cover (textures/kit_bookstreet_books.py). A shelf row of about 34 books
is 340 triangles and one mesh, used hundreds of times. From far away a whole row is one card: 31 spines lie side by side in the sheet."""
import math
import random

from mathutils import Matrix

import kit_landmark_lib as lib
from kit_landmark_lib import PI, lerp, make
from kit_landmark_parts import bar, spiral

TEAK, WOOD, IRON, CANVAS, ROOF = "bookstreet_teak_dark", "bookstreet_teak_counter", "renew_iron_paint", "bookstreet_canvas_green", "bookstreet_zinc_roof"
GREEN, GLASS, BRASS, SPINE, COVER = "renew_shutter_leaf", "renew_glass_shop", "renew_brass_hand", "bookstreet_spines", "bookstreet_covers"
DEEP, COUNTER, EAVES, TOP, BAY = 1.80, 0.92, 2.56, 3.02, 0.94
SHELVES = [1.00, 1.28, 1.56, 1.84, 2.12]


def wide(bays):
    return round(0.64 + bays * 0.985, 3)          # 3 bays: 3.595 m, 1 bay: 1.625 m


# ------------------------------------------------------------ books
def spine_uv(i):
    c, r = i % 31, (i // 31) % 4
    return (c * 64 + 3) / 2048, 1 - (r + 1) / 4 + .004, (c * 64 + 61) / 2048, 1 - r / 4 - .004


PAGES = (31 * 64 + 4) / 2048, .01, 1 - 4 / 2048, .24
PAGES_LYING = 7 * 256 / 2048 + .004, 1 - (6 * 341) / 2048 + .004, .996, 1 - (5 * 341) / 2048 - .004


def cover_uv(i):
    c, r = i % 8, (i // 8) % 5
    return (c * 256 + 1) / 2048, 1 - (r + 1) * 341 / 2048 + .001, ((c + 1) * 256 - 1) / 2048, 1 - r * 341 / 2048 - .001


def quad(b, pts, mat, uv, turn=0):
    u0, v0, u1, v1 = uv
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    b.add(pts, [(0, 1, 2, 3)], mat, [uvs[turn:] + uvs[:turn]])


def upright(b, x, y, z, t, h, d, i, lean=0.0):
    """A book on its foot, spine to -Y. lean: metres the top moves to +X."""
    s = spine_uv(i)
    u0, v0, u1, v1 = s
    plain = (u0 + .002, v0 + .012, u0 + .008, v0 + .02)
    A, B, C, D = (x, y, z), (x + t, y, z), (x + t + lean, y, z + h), (x + lean, y, z + h)
    back = lambda p: (p[0], y + d, p[2])
    quad(b, [A, B, C, D], SPINE, s)
    quad(b, [D, C, back(C), back(D)], SPINE, PAGES)
    quad(b, [back(A), A, D, back(D)], SPINE, plain)
    quad(b, [B, back(B), back(C), C], SPINE, plain)


def flat(b, x, y, z, w, t, d, i, k, yaw=0.0, top=True):
    """A book lying down, spine to -Y. w: length of the spine. Its cover k is seen when it is the top one."""
    with b.at(x, y, z, yaw):
        u0, v0, u1, v1 = spine_uv(i)
        a, c = w / 2, d / 2
        quad(b, [(-a, -c, 0), (a, -c, 0), (a, -c, t), (-a, -c, t)], SPINE, (u0, v0, u1, v1), 1)
        quad(b, [(a, -c, 0), (a, c, 0), (a, c, t), (a, -c, t)], COVER, PAGES_LYING)
        quad(b, [(-a, c, 0), (-a, -c, 0), (-a, -c, t), (-a, c, t)], COVER, PAGES_LYING)
        quad(b, [(a, c, 0), (-a, c, 0), (-a, c, t), (a, c, t)], COVER, PAGES_LYING)
        quad(b, [(-a, -c, t), (a, -c, t), (a, c, t), (-a, c, t)], COVER, cover_uv(k), 1)


def standing_cover(b, x, y, z, w, h, k, t=0.016, lean=0.055):
    """A book shown with its face to the street, leaning back."""
    A, B, C, D = (x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + lean, z + h), (x - w / 2, y + lean, z + h)
    up = lambda p: (p[0], p[1] + t, p[2] + .002)
    quad(b, [A, B, C, D], COVER, cover_uv(k))
    quad(b, [D, C, up(C), up(D)], COVER, PAGES_LYING)
    quad(b, [B, up(B), up(C), C], COVER, PAGES_LYING)
    quad(b, [up(A), A, D, up(D)], COVER, cover_uv(k)[:2] + (cover_uv(k)[0] + .002, cover_uv(k)[3]))


def fill_row(b, seed, width=BAY, tall=.245):
    r, x = random.Random(seed), .004
    end = width - .006
    while x < end - .02:
        if r.random() < .06 and end - x > .24:              # a few lying on their side
            z = 0
            for _ in range(r.randint(3, 6)):
                t = r.uniform(.018, .034)
                w = r.uniform(.19, .22)
                flat(b, x + .11, .075, z, w, t, .15, r.randrange(124), r.randrange(40), r.uniform(-2, 2))
                z += t
            x += .232
            continue
        run, base = r.randint(1, 6), r.randrange(124)
        h0, t0 = r.uniform(.185, tall), r.uniform(.015, .036)
        for k in range(run):                                # sets of one maker share height and look
            t = min(t0 * r.uniform(.92, 1.08), .04)
            if x + t > end:
                return
            lean = .035 if r.random() < .05 and x + t + .05 < end else 0
            upright(b, x, r.uniform(0, .012), 0, t, h0 * r.uniform(.985, 1.0), r.uniform(.12, .16), (base + (k if run > 4 else 0)) % 124, lean)
            x += t + .0008 + lean


def row(k):
    card = lambda b: quad(b, [(0, .01, 0), (BAY, .01, 0), (BAY, .01, .225), (0, .01, .225)], SPINE, (0, 1 - (k % 4 + 1) / 4, 31 / 32, 1 - (k % 4) / 4))
    return make(f"books_row_{'abcdefgh'[k % 8]}", lambda b: fill_row(b, 100 + k), card)


def faces(k):
    """Five or six covers side by side on a shelf."""
    def near(b):
        r, x = random.Random(300 + k), .015
        while True:
            w = r.uniform(.135, .165)
            if x + w > BAY - .01:
                break
            standing_cover(b, x + w / 2, r.uniform(.0, .02), 0, w, w * r.uniform(1.32, 1.45), r.randrange(40), r.uniform(.01, .025))
            x += w + r.uniform(.006, .024)
    card = lambda b: quad(b, [(0, .02, 0), (BAY, .02, 0), (BAY, .06, .21), (0, .06, .21)], COVER, (0, 1 - (k % 5 + 1) * 341 / 2048, 6 / 8, 1 - (k % 5) * 341 / 2048))
    return make(f"books_faces_{'abcdef'[k % 6]}", near, card)


def pile(k, high=None):
    """A pile on the paving or on a counter, spines to the front, straightened by a careful hand."""
    def near(b):
        r, z = random.Random(500 + k), 0.0
        goal = high or (.18, .30, .46, .62, .24, .54)[k % 6]
        w, d = r.uniform(.20, .235), r.uniform(.145, .17)
        base = r.randrange(124)
        while z < goal:
            t = r.uniform(.016, .036)
            same = r.random() < .45
            flat(b, r.gauss(0, .005), r.gauss(0, .005), z, w * r.uniform(.93, 1), t, d * r.uniform(.93, 1), base if same else r.randrange(124), r.randrange(40), r.gauss(0, 2.2))
            z += t
    return make(f"books_pile_{'abcdef'[k % 6]}", near, lambda b: b.box((-.11, -.08, 0), (.11, .08, .4), SPINE))


def counter_load(k):
    """What lies on 0.94 m of counter: low piles with their faces up, two deep, one gap to lean on."""
    def near(b):
        r = random.Random(700 + k)
        gap = r.randrange(5)
        for j in range(2):
            for i in range(5):
                if i == gap and j == 0:
                    continue
                x, z = .095 + i * .188, 0.0
                w = r.uniform(.155, .176)
                for n in range(r.randint(1, 4) if j == 0 else r.randint(3, 9)):
                    t = r.uniform(.014, .03)
                    flat(b, x + r.gauss(0, .003), -.13 + j * .235 + r.gauss(0, .003), z, w, t, .212, r.randrange(124), r.randrange(40), r.gauss(0, 1.8))
                    z += t
    return make(f"books_counter_{'abcd'[k % 4]}", near, lambda b: b.box((.02, -.2, 0), (.92, .2, .08), COVER))


def line_of_papers(k):
    """Thin magazines pegged to a string across the opening, 1.9 m."""
    def near(b):
        r, n = random.Random(900 + k), 11
        sag = lambda x: -.05 * (1 - (x / .95) ** 2)
        b.tube([(x, 0, sag(x)) for x in [-.95 + .19 * i for i in range(11)]], .0018, "bookstreet_twine", 4)
        for i in range(n):
            x = -.86 + i * .172
            if r.random() < .12:
                continue
            w, h, z = r.uniform(.12, .15), r.uniform(.18, .215), sag(x)
            with b.at(x, -.004, z, r.gauss(0, 7)):
                cov = cover_uv(r.randrange(40))
                bend = r.uniform(.004, .02)
                pts = [[(-w / 2, 0, -h), (w / 2, 0, -h)], [(-w / 2, -bend, -h / 2), (w / 2, -bend, -h / 2)], [(-w / 2, 0, .008), (w / 2, 0, .008)]]
                vs = [cov[1], (cov[1] + cov[3]) / 2, cov[3]]
                for (p, q), v0, v1 in zip(zip(pts, pts[1:]), vs, vs[1:]):
                    quad(b, [p[0], p[1], q[1], q[0]], COVER, (cov[0], v0, cov[2], v1))
                    quad(b, [(m[0], m[1] + .0015, m[2]) for m in (p[1], p[0], q[0], q[1])], COVER, (cov[0], v0, cov[2], v1))
                b.box((-.006, -.01, -.02), (.006, .006, .022), WOOD, 0)
    return make(f"books_line_{'abc'[k % 3]}", near)


# ------------------------------------------------------------ carcass
def panel(b, x0, x1, z0, z1, y=0.0, mat=TEAK, frame=.07, t=.04):
    """Frame and raised panel, face to -Y at depth y."""
    if b.far:
        b.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat)
        return
    b.box((x0, y, z0), (x0 + frame, y + t, z1), mat, .005)
    b.box((x1 - frame, y, z0), (x1, y + t, z1), mat, .005)
    b.box((x0 + frame, y + .001, z0), (x1 - frame, y + t, z0 + frame * 1.2), mat, .005)
    b.box((x0 + frame, y + .001, z1 - frame), (x1 - frame, y + t, z1), mat, .005)
    p, q, r, s = x0 + frame, x1 - frame, z0 + frame * 1.2, z1 - frame
    k = min(.045, (q - p) * .2, (s - r) * .2)
    rows = [[(p, y + .022, r), (q, y + .022, r), (q, y + .022, s), (p, y + .022, s)], [(p + k * .3, y + .024, r + k * .3), (q - k * .3, y + .024, r + k * .3), (q - k * .3, y + .024, s - k * .3), (p + k * .3, y + .024, s - k * .3)],
            [(p + k, y + .008, r + k), (q - k, y + .008, r + k), (q - k, y + .008, s - k), (p + k, y + .008, s - k)]]
    for a, c in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            u = lambda m: (m[2], m[0]) if i % 2 else (m[0], m[2])
            b.add([a[i], a[j], c[j], c[i]], [(0, 1, 2, 3)], mat, [[u(a[i]), u(a[j]), u(c[j]), u(c[i])]])
    b.poly(rows[2], mat)


def iron_post(b, x, y, h=EAVES - .14):
    b.box((x - .085, y - .085, 0), (x + .085, y + .085, .09), IRON, .008)
    b.box((x - .065, y - .065, .09), (x + .065, y + .065, COUNTER - .03), IRON, .008)
    if not b.far:
        for a in range(4):                                  # a sunk panel with a small boss on every face of the pedestal
            with b.at(x, y, 0, 90 * a):
                b.prism([(-.045, .15), (.045, .15), (.045, COUNTER - .12), (-.045, COUNTER - .12)], -.072, -.06, IRON, [[(-.033, .165), (.033, .165), (.033, COUNTER - .135), (-.033, COUNTER - .135)][::-1]])
                b.tube([(q[0], -.067, .48 + q[1]) for q in spiral(0, 0, .024, .006, 0, 1.5, 12)], .0045, IRON, 5)
    b.box((x - .078, y - .078, COUNTER - .03), (x + .078, y + .078, COUNTER + .03), IRON, .01)
    z0 = COUNTER + .03
    with b.at(x, y, 0):
        b.lathe([(.062, z0), (.068, z0 + .02), (.062, z0 + .045), (.047, z0 + .06), (.044, z0 + .1), (.04, h - .16), (.05, h - .15), (.052, h - .13), (.042, h - .11), (.046, h - .07), (.07, h - .02), (.078, h)], IRON, 24,
                wave=lambda a, z: 1 - .09 * (.5 + .5 * math.cos(10 * a)) if z0 + .08 < z < h - .165 else 1)
    b.box((x - .085, y - .085, h), (x + .085, y + .085, h + .05), IRON, .008)


def spandrel(b, x, side, y, z, r=.34):
    """Cast scrollwork in the corner under the beam; side +1 grows to +X."""
    if b.far:
        return
    pts = [(x + side * .05, z - r)] + [(x + side * (.05 + (r - .05) * (1 - math.cos(t))), z - r + (r - .02) * math.sin(t)) for t in [PI / 2 * i / 8 for i in range(1, 9)]]
    b.tube([(p, y, q) for p, q in pts], .011, IRON, 6)
    b.tube([(x + side * a, y, c) for a, c in spiral(.125, z - r + .235, .075, .012, PI * .7, -side * 1.4, 18)], .006, IRON, 5)
    b.tube([(x + side * a, y, c) for a, c in spiral(.235, z - .06, .045, .01, 0, side * 1.3, 14)], .005, IRON, 5)
    b.tube([(x + side * a, y, c) for a, c in spiral(.075, z - r + .1, .035, .008, 0, side * 1.2, 12)], .005, IRON, 5)


def valance(b, x0, x1, z, y=0.0, drop=.10, unit=.12):
    """The fretted board under the eaves: rounded drops with a hole in each."""
    n = max(1, round((x1 - x0) / unit))
    if b.far:
        b.poly([(x0, y, z - drop * .8), (x1, y, z - drop * .8), (x1, y, z), (x0, y, z)], GREEN)
        return
    w = (x1 - x0) / n
    pts, holes = [(x1, z), (x0, z)], []
    for i in range(n):
        a = x0 + i * w
        pts += [(a, z - drop * .45)] + [(a + w * (.5 - .36 * math.cos(PI * k / 6)), z - drop * (.55 + .45 * math.sin(PI * k / 6))) for k in range(7)]
        holes.append([(a + w / 2 + w * .15 * math.cos(-2 * PI * k / 8), z - drop * .52 + w * .15 * math.sin(-2 * PI * k / 8)) for k in range(8)])
    pts.append((x1, z - drop * .45))
    b.prism(pts, y - .009, y + .009, GREEN, holes, back=True)


def roof(b, w):
    """A low hipped zinc roof on a boxed, moulded eave, with standing seams and two finials."""
    a, d, z = w / 2 + .30, DEEP / 2 + .30, EAVES
    ring = [(-a, -d), (a, -d), (a, d), (-a, d)]
    b.poly([(x, y, z) for x, y in ring][::-1], GREEN, (0, 1))
    b.sweep(ring, [(0, z), (0, z + .025), (.02, z + .035), (.02, z + .055), (.045, z + .085), (.045, z + .1), (.0, z + .11)], GREEN, True)
    for x0, x1, yaw, off in ((-a, a, 0, d), (-d, d, 90, a), (-a, a, 180, d), (-d, d, 270, a)):
        with b.at(0, 0, 0, yaw):
            valance(b, x0 + .02, x1 - .02, z + .01, -off + .015)
    k, e = d - .12, z + .11
    ridge = a - k
    A = [(-a - .03, -d - .03, e), (a + .03, -d - .03, e), (a + .03, d + .03, e), (-a - .03, d + .03, e)]
    R = [(-ridge, 0, TOP - .04), (ridge, 0, TOP - .04)]
    low = [(-a - .03, -d - .03, z + .1), (a + .03, -d - .03, z + .1), (a + .03, d + .03, z + .1), (-a - .03, d + .03, z + .1)]
    for i in range(4):
        j = (i + 1) % 4
        b.poly([low[i], low[j], A[j], A[i]], ROOF, (0 if i % 2 == 0 else 1, 2))
    b.poly([A[0], A[1], R[1], R[0]], ROOF, (0, 1)); b.poly([A[2], A[3], R[0], R[1]], ROOF, (0, 1))
    b.poly([A[1], A[2], R[1]], ROOF, (1, 0)); b.poly([A[3], A[0], R[0]], ROOF, (1, 0))
    if b.far:
        return
    rise = TOP - .04 - e
    for s in (-1, 1):                                       # seams on the two long slopes, hips and ridge
        n = round(2 * a / .42)
        for i in range(1, n):
            x = -a + 2 * a * i / n
            t = min(1.0, (a - abs(x)) / k)
            if t > .15:
                b.tube([(x, s * (d + .02), e + .006), (x, s * (d + .03) * (1 - t) + s * .004, e + rise * t + .006)], .009, ROOF, 4)
        for q in (-1, 1):
            b.tube([(q * (a + .02), s * (d + .02), e + .008), (q * ridge, 0, TOP - .03)], .016, ROOF, 6)
            if s == 1:
                with b.at(q * ridge, 0, TOP - .05):
                    b.lathe([(.05, 0), (.03, .03), (.018, .05), (.034, .085), (.03, .11), (.008, .13), (.001, .18)], IRON, 12)
    b.tube([(-ridge, 0, TOP - .03), (ridge, 0, TOP - .03)], .018, ROOF, 6)


def frame(bays=3):
    """Everything that never moves: posts, panelled base, counter, shelves, end cases without their glass, back, beams and roof."""
    w = wide(bays)

    def near(b):
        a, d = w / 2 - .075, DEEP / 2 - .075
        for x in (-a, a):
            for y in (-d, d):
                iron_post(b, x, y)
        b.box((-a, -d + .06, .02), (a, d - .06, .10), "renew_granite", .008)
        n = 2 * bays
        for i in range(n):                                  # front base, six raised panels
            x0, x1 = lerp(-a + .066, a - .066, i / n), lerp(-a + .066, a - .066, (i + 1) / n)
            panel(b, x0, x1, .10, COUNTER - .235, -d - .02)
            b.box((x0 + .004, -d - .012, COUNTER - .235), (x1 - .004, -d + .02, COUNTER - .045), TEAK, .002)
            b.box((x0 + .022, -d - .034, COUNTER - .222), (x1 - .022, -d - .010, COUNTER - .060), WOOD, .007)         # a drawer with a ring pull
            if not b.far:
                m = (x0 + x1) / 2
                b.box((m - .032, -d - .040, COUNTER - .150), (m + .032, -d - .033, COUNTER - .118), BRASS, .003)
                b.tube([(m + .022 * math.cos(q), -d - .047, COUNTER - .138 - .022 * math.sin(q)) for q in [PI * i / 6 for i in range(7)]], .0035, BRASS, 5)
        b.box((-a + .07, -d - .035, .10), (a - .07, -d - .02, .19), TEAK, .006)
        b.box((-a + .07, -d - .20, COUNTER - .045), (a - .07, -d + .42, COUNTER), WOOD, .012)     # the walk-up counter
        if not b.far:
            for i in range(bays + 1):                       # iron brackets under its edge
                x = lerp(-a + .2, a - .2, i / bays)
                b.tube([(x, -d - .03, COUNTER - .30), (x, -d - .06, COUNTER - .17), (x, -d - .17, COUNTER - .055)], .011, IRON, 6)
                b.tube([(x, -d - .035 - q[0], COUNTER - .11 + q[1]) for q in spiral(.045, 0, .03, .007, 0, 1.3, 12)], .005, IRON, 5)
        for s in (-1, 1):                                   # ends: panels below, a shallow show case above
            with b.at(s * a, 0, 0, 90 * s):
                e = d - .066
                panel(b, -e, 0, .10, COUNTER - .03, -.02); panel(b, 0, e, .10, COUNTER - .03, -.02)
                b.box((-e, -.045, COUNTER - .03), (e, .25, COUNTER + .01), WOOD, .008)
                z1 = EAVES - .16
                for x in (-e, -.03, e - .06):
                    b.box((x, -.02, COUNTER + .01), (x + .06, .02, z1), TEAK, .006)
                for x in (-e, e - .025):
                    b.box((x, .02, COUNTER + .01), (x + .025, .23, z1), TEAK, .003)
                b.box((-e, -.021, z1 - .06), (e, .02, z1), TEAK, .006)
                b.box((-e, .22, COUNTER + .01), (e, .245, z1), TEAK, .004)
                for z in SHELVES[1:]:
                    b.box((-e + .025, .03, z - .022), (e - .025, .22, z), WOOD, .003)
        c = w / 2 - .32
        for i in range(bays + 1):                           # book case along the back
            x = lerp(-c, c, i / bays)
            b.box((x - .014, d - .31, .12), (x + .014, d - .03, EAVES - .16), TEAK, .003)
        for z in [.14, .42, .70] + SHELVES + [2.38]:
            b.box((-c, d - .305, z - .022), (c, d - .03, z), WOOD, .003)
        b.box((-a, d - .03, .10), (a, d, EAVES - .14), TEAK, .004)
        m = max(1, 2 * bays - 1)
        for i in range(m):                                  # the back, seen from the houses: panelled, one of them is the door
            x0, x1 = lerp(-a + .066, a - .066, i / m), lerp(-a + .066, a - .066, (i + 1) / m)
            with b.at(0, 0, 0, 180):
                panel(b, x0, x1, .10, 1.02, -d - .035); panel(b, x0, x1, 1.02, EAVES - .15, -d - .035)
        for y0, y1 in ((-d - .055, -d + .055), (d - .055, d + .055)):
            b.box((-a, y0, EAVES - .16), (a, y1, EAVES), TEAK, .008)
        for s in (-1, 1):
            b.box((s * a - .055, -d + .05, EAVES - .16), (s * a + .055, d - .05, EAVES), TEAK, .008)
        spandrel(b, -a, 1, -d, EAVES - .16); spandrel(b, a, -1, -d, EAVES - .16)
        for s in (-1, 1):                                   # and beside the posts at the ends, over the glass, a thin iron rail for hooks
            b.tube([(s * (a + .06), -d + .1, EAVES - .2), (s * (a + .06), d - .1, EAVES - .2)], .008, IRON, 6)
        b.box((-c, -d + .14, .36), (c, -d + .36, .385), TEAK, .004)
        roof(b, w)

    def far(b):
        a, d = w / 2 - .07, DEEP / 2 - .07
        b.box((-a, -d, 0), (a, d, COUNTER), TEAK, 0)
        b.box((-a, d - .3, COUNTER), (a, d, EAVES), TEAK, 0)
        for s in (-1, 1):
            b.box((s * a - .1, -d, COUNTER), (s * a + .1, d, EAVES), TEAK, 0)
        roof(b, w)
    return make(f"stall_frame_{round(w * 100)}", near, far)


def end_glass():
    e = DEEP / 2 - .141
    def near(b):
        for x0, x1 in ((-e + .06, -.03), (.03, e - .06)):
            b.poly([(x0, 0, COUNTER + .01), (x1, 0, COUNTER + .01), (x1, 0, EAVES - .22), (x0, 0, EAVES - .22)], GLASS)
    return make("stall_glass_end", near)


def scallops(b, x0, x1, y, z, drop, mat, unit=.15, wave=lambda x: 0.0):
    n = round((x1 - x0) / unit)
    w, line = (x1 - x0) / n, []
    for i in range(n):
        line += [(x0 + w * (i + k / 6), z - drop * (.55 + .45 * math.sin(PI * k / 6))) for k in range(6)]
    line.append((x1, z - drop * .55))
    rows = [[(x, y + wave(x), z) for x, _ in line], [(x, y - .006 + wave(x) * 1.4, q) for x, q in line]]
    us, vs = [x for x, _ in line] + [x1], [0, drop]
    b.grid(rows[::-1], mat, us, vs)
    b.grid([r[::-1] for r in rows[::-1]], mat, us, vs)


def awning(bays=3, out=True):
    """Green canvas on two folding arms. Out: 1.0 m over the walk, 2.10 m clear at the edge. In: rolled under the eave."""
    w = wide(bays)
    a, y0, z0, y1, z1 = w / 2 - .14, -DEEP / 2 + .0, EAVES - .19, -DEEP / 2 - 1.02, 2.17

    def near(b):
        b.tube([(-a, y0 - .02, z0 + .03), (a, y0 - .02, z0 + .03)], .032 if out else .055, IRON if out else CANVAS, 10)
        if not out:
            scallops(b, -a + .02, a - .02, y0 - .07, z0 + .02, .16, CANVAS)
            for s in (-1, 1):
                b.tube([(s * a, y0, z0 - .55), (s * a, y0 - .03, z0 - .02)], .011, IRON, 6)
            return
        n, m = 24, 8
        wave = lambda x: .012 * math.sin(x * 5.0) + .006 * math.sin(x * 13)
        sag = lambda x, t: -.035 * math.sin(PI * t) * (1 + .5 * math.sin(x * 4.1)) - .012 * t * (1 - math.cos(2 * PI * (x + a) / (2 * a) * bays)) * .5
        rows = [[(lerp(-a, a, i / n), lerp(y0 - .02, y1, j / m), lerp(z0 + .06, z1, j / m) + sag(lerp(-a, a, i / n), j / m)) for i in range(n + 1)] for j in range(m, -1, -1)]
        us, vs = [2 * a * i / n for i in range(n + 1)], [1.05 * j / m for j in range(m + 1)]
        b.grid(rows, CANVAS, us, vs)
        b.grid([[(x, y, z - .004) for x, y, z in r[::-1]] for r in rows], CANVAS, us, vs)
        b.tube([(-a - .01, y1, z1 - .004), (a + .01, y1, z1 - .004)], .014, IRON, 8)
        scallops(b, -a, a, y1 - .004, z1 + .004, .13, CANVAS, wave=wave)
        for s in (-1, 1):
            b.tube([(s * a, y0 - .01, z0 - .62), (s * a, y1 + .02, z1 - .01)], .012, IRON, 8)
            b.tube([(s * a, y0 - .01, z0 - .05), (s * a, lerp(y0, y1, .5), lerp(z0 - .62, z1, .5))], .009, IRON, 6)
            b.tube([(s * a, y0 - .12 + q[0], z0 - .36 + q[1]) for q in spiral(0, 0, .07, .015, PI, 1.4, 16)], .006, IRON, 5)
            b.box((s * a - .03, y0 - .012, z0 - .67), (s * a + .03, y0 + .0, z0 - .57), IRON, .004)

    def far(b):
        if out:
            b.poly([(-a, y1, z1 - .1), (a, y1, z1 - .1), (a, y1, z1), (-a, y1, z1)], CANVAS)
            for turn in (1, -1):
                b.poly([(-a, y1, z1), (a, y1, z1), (a, y0, z0 + .06), (-a, y0, z0 + .06)][::turn], CANVAS, (0, 1))
        else:
            b.box((-a, y0 - .07, z0 - .1), (a, y0, z0 + .06), CANVAS)
    return make(f"stall_awning_{'out' if out else 'in'}_{round(w * 100)}", near, far)


def leaves(bays=3):
    """Closed: panelled teak leaves stand on the counter and are held by an iron bar with a padlock."""
    w = wide(bays)

    def near(b):
        a, y = w / 2 - .075 - .05, -DEEP / 2 + .075 - .03
        n = 2 * bays if bays > 1 else 3
        for i in range(n):
            x0, x1 = lerp(-a, a, i / n) + .003, lerp(-a, a, (i + 1) / n) - .003
            panel(b, x0, x1, COUNTER + .004, 1.62, y); panel(b, x0, x1, 1.624, EAVES - .165, y)
            for z in (1.06, 2.2):
                if i % 2 == 0:
                    b.tube([(x1 + .003, y - .006, z - .05), (x1 + .003, y - .006, z + .05)], .007, BRASS, 6)
        b.box((-a + .1, y - .035, 1.585), (a - .1, y - .015, 1.635), IRON, .005)
        for x in (-a * .7, 0, a * .7):
            b.box((x - .03, y - .042, 1.55), (x + .03, y, 1.67), IRON, .006)
        b.tube([(.02, y - .05, 1.55), (.02, y - .05, 1.52), (-.02, y - .05, 1.52), (-.02, y - .05, 1.55)], .005, "renew_iron_worn", 6)
        b.box((-.032, y - .066, 1.46), (.032, y - .036, 1.525), BRASS, .008)
    return make(f"stall_leaves_{round(w * 100)}", near, lambda b: b.box((-w / 2 + .1, -.85, COUNTER), (w / 2 - .1, -.8, EAVES - .16), TEAK))


def sign():
    """Name board on the edge of the roof. Its face is a flat panel for the game to letter: 114 x 35 cm."""
    def near(b):
        b.box((-.62, -.022, 0), (.62, .022, .44), WOOD, .008)
        b.poly([(-.57, -.0235, .045), (.57, -.0235, .045), (.57, -.0235, .395), (-.57, -.0235, .395)], "sign_face")
        for s in (-1, 1):
            b.tube([(s * .45, .02, .30), (s * .45, .30, .05)], .009, IRON, 6)
            b.box((s * .45 - .02, -.015, -.05), (s * .45 + .02, .015, .02), IRON, .004)
    return make("stall_sign", near, lambda b: b.poly([(-.62, 0, 0), (.62, 0, 0), (.62, 0, .44), (-.62, 0, .44)], WOOD))


def lamps(b, bays=3):
    """Warm strip behind the front beam and one small opal lamp for each bay: never seen as a bright line from the street."""
    w = wide(bays)
    strip = make(f"stall_glow_{round(w * 100)}", lambda m: m.box((-w / 2 + .35, -.012, -.012), (w / 2 - .35, .012, 0), "renew_lamp_shop"))
    hood = make("stall_lamp", lambda m: (m.tube([(0, 0, -.14), (0, 0, 0)], .005, IRON, 6), m.lathe([(.075, -.215), (.05, -.165), (.022, -.14), (.001, -.135)], BRASS, 16), m.lathe([(.001, -.137), (.02, -.142), (.048, -.167), (.073, -.215)], "renew_paint_white", 16)))
    glow = make("stall_lamp_glow", lambda m: m.lathe([(.001, -.235), (.028, -.22), (.034, -.195), (.02, -.165), (.001, -.16)], "renew_lamp_shop", 12))
    b.put(strip, 0, -DEEP / 2 + .16, EAVES - .165, group="lamp")
    for i in range(bays):
        x = (i - (bays - 1) / 2) * 1.0
        b.put(hood, x, -.32, EAVES - .02); b.put(glow, x, -.32, EAVES - .02, group="lamp")
        b.light("point", x, -.32, EAVES - .3, 420, 2700, (0, 0, -1), 160, 3.5, "shop")


def stool():
    def near(b):
        for i in range(4):
            t = PI / 4 + i * PI / 2
            b.tube([(.15 * math.cos(t), .15 * math.sin(t), 0), (.105 * math.cos(t), .105 * math.sin(t), .43)], .013, WOOD, 8)
        b.tube([(.13 * math.cos(PI / 4 + i * PI / 2), .13 * math.sin(PI / 4 + i * PI / 2), .2) for i in range(4)], .008, WOOD, 6, closed=True)
        b.lathe([(.001, .425), (.15, .425), (.165, .435), (.165, .45), (.15, .46), (.001, .455)], WOOD, 24)
    return make("stool", near)


def low_table():
    """A trestle for the overflow of books, 1.40 x 0.62 x 0.46."""
    def near(b):
        for i in range(5):
            y = -.31 + i * .125
            b.box((-.70, y, .435), (.70, y + .118, .46), WOOD, .005)
        for s in (-1, 1):
            for y in (-.25, .25):
                b.box((s * .60 - .025, y - .025, 0), (s * .60 + .025, y + .025, .435), WOOD, .005)
            b.box((s * .60 - .018, -.25, .14), (s * .60 + .018, .25, .19), WOOD, .004)
            b.box((s * .60 - .02, -.29, .385), (s * .60 + .02, .29, .435), WOOD, .004)
        b.box((-.60, -.015, .145), (.60, .015, .185), WOOD, .004)
    return make("table_low", near, lambda b: b.box((-.7, -.31, .3), (.7, .31, .46), WOOD))


# ------------------------------------------------------------ a whole stall
def stall(b, seed=0, bays=3, is_open=True, piles=True, name=None):
    """Puts one furnished stall at the current frame."""
    r, w = random.Random(seed * 7 + 3), wide(bays)
    b.put(frame(bays), group="stall")
    c, d = w / 2 - .32, DEEP / 2 - .075
    sg = sign()
    if bays == 3:
        b.put(sg, r.choice((-.75, 0, .75)), -DEEP / 2 - .375, EAVES + .015, group="sign")
    b.put(awning(bays, is_open), group="awning")
    for s in (-1, 1):                                        # end cases: covers to the street, two bays of 0.72
        with b.at(s * (w / 2 - .075), 0, 0, 90 * s):
            b.put(end_glass(), 0, 0, 0, group="glass")
            for j, z in enumerate(SHELVES[:5]):
                zz = z if j else COUNTER + .012
                for q in range(2):
                    b.put(faces(r.randrange(6)), -.72 + q * .745 + .0, .05, zz, scale=(.72 / BAY, 1, 1), group="book")
    if not is_open:
        b.put(leaves(bays), group="stall")
        return
    for i in range(bays):
        x = lerp(-c, c, i / bays) + .0225
        for j, z in enumerate([.42, .70] + SHELVES):
            show = j == 4 or (j >= 2 and r.random() < .16)
            b.put(faces(r.randrange(6)) if show else row(r.randrange(8)), x, d - .285, z, group="book")
        b.put(counter_load(r.randrange(4)), x, -d + .06, COUNTER, group="book")
    if bays == 3:
        b.put(line_of_papers(r.randrange(3)), r.choice((-.55, .55)), -d + .08, EAVES - .23, group="book")
        b.put(stool(), r.uniform(-.8, .8), .1, .10)
    lamps(b, bays)
    if piles:
        for k in range(r.randint(2, 4) if bays == 3 else 1):
            x = r.uniform(-w / 2 + .25, w / 2 - .25)
            b.put(pile(r.randrange(6)), x, -DEEP / 2 - .19 - r.random() * .05, 0, r.gauss(0, 5), group="book")
            if r.random() < .5:
                b.put(pile(r.randrange(6)), x + .26, -DEEP / 2 - .20, 0, r.gauss(0, 6), group="book")


def overflow(b, seed=0):
    """The low table with its piles, for the pavement beside a stall."""
    r = random.Random(seed + 40)
    b.put(low_table())
    for i in range(5):
        for j in range(2):
            b.put(pile(r.randrange(6)), -.55 + i * .275, -.14 + j * .27, .46, r.gauss(0, 3), group="book") if r.random() < .85 else None
