"""The marble memorial: terrace with its steps, the stepped base of the dome, drum, dome, lantern and the bronze winged figure that turns above it.
Measures and sources: kit_memorial_lib.py. Origin: middle of the building at garden level."""
import math

from mathutils import Matrix, Vector

from kit_memorial_lib import (ASH, BRONZE, COR, DOME, FL, FLOOR, INSIDE, MAR, PI, ROOF, TEAK, TERRACE, architrave, band, column, cornice, dentils, figure, flat,
                              keystone, lerp, make, modillion, op, rail, rim, sheet, spiral, square, swag, urn, window)
from kit_memorial_front import ball

Z0, Z1, Z2 = 27.3, 34.7, 36.05                                 # foot of the drum, top of its columns, deck behind the balustrade
SPRING, TOP = 39.3, 56.0


def ring(r, n=72, turn=0.0):
    return [(r * math.cos(2 * PI * i / n + turn), r * math.sin(2 * PI * i / n + turn)) for i in range(n)]


def at_angle(r, deg):
    """A point r metres from the axis, deg to the right of straight ahead (-Y) for somebody looking at the drum."""
    t = math.radians(deg)
    return r * math.sin(t), -r * math.cos(t)


# ------------------------------------------------------------------ dome
def build_dome(w):
    n = 24 if w.far else 72
    # three steps from the square roof to the round drum
    sheet(w, square(15.2) + [square(15.2)[0]], COR, 20.4)
    w.sweep(square(15.2), band(20.05, .45, .22), MAR, True)
    flat(w, square(15.25), 20.48, ROOF)
    a = 13.9 / math.cos(PI / 8)
    eight = ring(a, 8, PI / 8)
    sheet(w, eight + [eight[0]], 20.4, 24.3)
    w.sweep(eight, [(.35, 20.45), (.35, 20.95), (.15, 21.1), (0, 21.12)], MAR, True)
    w.sweep(eight, band(24.0, .55, .28), MAR, True)
    flat(w, eight, 24.53, ROOF)
    drum = ring(12.7, n)
    sheet(w, drum + [drum[0]], 24.5, Z0 - .2)
    w.sweep(drum, [(.30, 24.5), (.30, 25.0), (.10, 25.12), (0, 25.14)], MAR, True)
    w.sweep(drum, band(Z0 - .42, .44, .22), MAR, True)
    flat(w, ring(12.75, n), Z0, FLOOR)
    for k in range(4):
        with w.at(0, 0, 0, 90 * k):
            drum_side(w)
        with w.at(0, 0, 0, 90 * k + 45):
            buttress(w)
    beam = ring(10.95, n)
    w.sweep(beam, [(-2.2, Z1 - .1), (0, Z1 - .1), (0, Z1 + .18), (.05, Z1 + .20), (.05, Z1 + .44), (.10, Z1 + .48), (.02, Z1 + .52), (.02, Z1 + .62)], MAR, True)
    w.sweep(beam, cornice(Z1 + .60, Z2 - Z1 - .60, 1.05), MAR, True)
    if not w.far:
        dentils(w, beam + [beam[0]], Z1 + .64, .13, .14, .14, .30, MAR, .10)
        block = modillion(.20, .30, .62, MAR)
        for i in range(72):
            t = 2 * PI * i / 72
            w.put(block, 10.98 * math.cos(t), 10.98 * math.sin(t), Z1 + .66, math.degrees(t) + 90)
    w.lathe([(11.95, Z2 + .02), (10.3, Z2 + .02)], FLOOR, n)
    rail(w, ring(11.45, n), Z2, 1.42, MAR, .285, 3.0, .13, closed=True)
    # sloping belt with ribs and small lunettes, then the shell in overlapping courses
    w.lathe([(10.55, Z2), (10.55, Z2 + .45), (10.42, Z2 + .52), (10.0, 38.6), (10.12, 38.72), (10.12, 39.02), (9.98, 39.14), (9.86, SPRING)], MAR, n)
    for k in range(24):
        with w.at(0, 0, 0, 15 * k):
            w.prism([(9.6, Z2), (11.05, Z2), (11.05, Z2 + .75), (10.86, Z2 + .95), (10.52, 38.3), (10.45, 39.25), (9.6, 39.25)], -.24, .24, MAR, back=True)
            w.put(ball(.27), 10.18, 0, 39.22)
        if not w.far:
            with w.at(*at_angle(10.36, 15 * k + 7.5), 0, 15 * k + 7.5):
                with w.at(m=Matrix.Translation((0, 0, 36.75)) @ Matrix.Rotation(-.21, 4, "X")):
                    o = op(0, .95, 0, .55, .47)
                    w.poly([(x, -.05, z) for x, z in rim(o)][::-1], "landmark_room")
                    w.trim(o, architrave(.13, .16), MAR, y=0)
    r, h = 9.75, 9.92
    end = math.asin(9.6 / h)
    courses = 26
    prof = []
    for i in range(courses):
        t0, t1 = end * i / courses, end * (i + 1) / courses
        q0, q1 = (r * math.cos(t0), SPRING + h * math.sin(t0)), (r * math.cos(t1), SPRING + h * math.sin(t1))
        prof += [(q0[0] + .055, q0[1] + .0), (q1[0] + .05, q1[1] - .012)]
    w.lathe(prof, DOME, 144)
    lantern(w)


def drum_side(w):
    """One of the four fronts of the drum: an arched window between two niches, behind six columns."""
    cuts = (-36, -13.2, 13.2, 36)
    R = 9.05
    for i, (t0, t1) in enumerate(zip(cuts, cuts[1:])):
        with w.front(at_angle(R, t0), at_angle(R, t1)) as L:
            if i == 1:
                o = op(L / 2, 1.75, Z0 + 1.2, 2.7, .87)
                w.wall(0, L, Z0, Z1, [o], ASH, .35, MAR)
                window(w, o, TEAK, 3, .35, .5, trim=.26)
                keystone(w, o, .55, .34, .2, MAR)
                if not w.far:
                    w.put(swag(.95), L / 2, -.03, Z1 - .75)
            else:
                m = L / 2 + (.15 if i == 0 else -.15)
                o = op(m, 1.35, Z0 + 1.35, 2.35, .67)
                w.wall(0, L, Z0, Z1, [o], ASH, .55, MAR)
                if not w.far:
                    w.poly([(m - .8, .55, Z0 + 1.2), (m + .8, .55, Z0 + 1.2), (m + .8, .55, Z0 + 4.6), (m - .8, .55, Z0 + 4.6)], ASH)
                    w.trim(o, architrave(.20, .10), MAR)
                    w.box((m - .85, -.42, Z0 + 1.0), (m + .85, .10, Z0 + 1.35), MAR, .03, ("+y",))
                    w.put(swag(.8), m, -.03, Z1 - .75)
                w.put(figure("weaver" if i == 0 else "scholar", MAR), m, .12, Z0 + 1.36, scale=.98)
    post = column(.86, 7.0, "corinth", 0, MAR)
    for t in (-31.4, -25.0, -9.4, 9.4, 25.0, 31.4):
        x, y = at_angle(10.4, t)
        with w.at(x, y, 0, t):
            w.box((-.62, -.62, Z0), (.62, .62, Z0 + .36), MAR, .03, ("-z",))
            w.put(post, 0, 0, Z0 + .34)
    for t in (-16, 0, 16):
        x, y = at_angle(11.7, t)
        w.light("graze", x, y, Z0 + .1, 1500, 2800, (-x / 60, -y / 60, 1), 45, 11, "graze")


def buttress(w):
    """The great scroll on the diagonal. Drawn as a side view: local X runs outwards."""
    with w.at(0, 0, 0):
        cx, cz, q = 12.35, Z0 + 1.15, 1.13
        k = 5 if w.far else 16
        roll = [(cx + q * math.cos(math.radians(a)), cz + q * math.sin(math.radians(a))) for a in [lerp(-88, 118, i / k) for i in range(k + 1)]]
        e, c, g = roll[-1], (10.95, Z0 + 2.9), (10.75, Z0 + 5.4)
        bend = [((1 - t) ** 2 * e[0] + 2 * t * (1 - t) * c[0] + t * t * g[0], (1 - t) ** 2 * e[1] + 2 * t * (1 - t) * c[1] + t * t * g[1]) for t in [i / 8 for i in range(1, 9)]]
        w.prism([(8.2, Z0)] + roll + bend + [(10.75, Z1), (8.2, Z1)], -1.75, 1.75, ASH, back=True)
        if not w.far:
            for s in (-1, 1):
                pts = [(x, s * 1.77, z) for x, z in spiral(cx, cz, q - .16, .16, PI * .65, -1.9, 44)]
                w.tube(pts, [lerp(.10, .05, i / 44) for i in range(45)], MAR, 8)
                edge = [(x - .12, s * 1.77, z - .02) for x, z in bend[1:]] + [(10.63, s * 1.77, Z1 - .5)]
                w.tube(edge, .08, MAR, 8)
            for y in (-1.15, 0, 1.15):                          # flutes down the outer face
                w.tube([(x + .01, y, z) for x, z in roll[2:] + bend], .10, MAR, 6)
            w.box((10.6, -1.95, Z1 - .55), (11.0, 1.95, Z1 - .1), MAR, .04)
    # the wall between a buttress and the columned fronts
    for s in (-1, 1):
        a, b = (9.05 * math.cos(math.radians(9)), 9.05 * math.sin(math.radians(9)) * s), (9.0, s * 1.6)
        sheet(w, [b, a] if s > 0 else [a, b], Z0, Z1)


def lantern(w):
    z = 48.82
    w.lathe([(2.95, z - .1), (2.95, z + .16), (2.80, z + .22), (2.70, z + .34), (2.60, z + .36), (.2, z + .36)], MAR, 48)
    path = ring(2.45 / math.cos(PI / 8), 8, PI / 8)
    rail(w, path, z + .34, 1.12, MAR, .24, 50, .09, closed=True, piers=False)
    for x, y in path:
        w.box((x - .17, y - .17, z + .34), (x + .17, y + .17, z + 1.56), MAR, .02)
        w.put(ball(.17), x, y, z + 1.54)
    a, lo, hi = 1.32, z + .36, 53.1
    half = a * math.tan(PI / 8)
    for k in range(8):
        with w.at(0, 0, 0, 45 * k):
            r, spring = .33, 51.55
            n = 4 if w.far else 10
            head = [(-r * math.cos(PI * i / n), spring + r * math.sin(PI * i / n)) for i in range(n + 1)]
            w.prism([(-half, hi), (-half, lo), (-r, lo)] + head + [(r, lo), (half, lo), (half, hi)], -a, -a + .24, MAR, back=True)
        with w.at(0, 0, 0, 45 * k + 22.5):                      # little scroll feet on the corners
            w.prism([(1.3, lo), (2.05, lo), (2.10, lo + .2), (1.95, lo + .42), (1.68, lo + .6), (1.52, lo + 1.3), (1.3, lo + 1.7)], -.12, .12, MAR, back=True)
    eight = ring(1.40 / math.cos(PI / 8), 8, PI / 8)
    w.sweep(eight, cornice(53.0, .72, .42), MAR, True)
    dentils(w, eight + [eight[0]], 53.04, .08, .10, .10, .19, MAR, .03)
    flat(w, ring(1.75, 24), 53.72, MAR)
    flat(w, ring(1.4, 24), 53.05, INSIDE, False)
    w.lathe([(1.50, 53.7), (1.50, 53.95), (1.42, 54.0)] + [(1.40 * math.cos(t), 54.0 + 1.5 * math.sin(t)) for t in [PI / 2 * i / 10 for i in range(9)]] + [(.50, 55.42), (.50, 55.55), (.42, 55.62), (.38, 55.8), (.46, 55.9), (.46, TOP), (.001, TOP)], DOME, 40)


# ------------------------------------------------------------------ figure
def loft(b, rows, mat, n=36, folds=11, wild=0.0):
    """Rings through (x, y, z, half width, half depth, fold depth): a robe that bends in the wind."""
    pts = []
    for j, (x, y, z, rx, ry, deep) in enumerate(rows):
        line = []
        for i in range(n):
            t = 2 * PI * i / n
            q = 1 + deep * math.sin(folds * t + wild * j) + deep * .5 * math.sin((2 * folds + 3) * t - j * .5)
            line.append((x + rx * q * math.cos(t), y + ry * q * math.sin(t), z))
        pts.append(line)
    b.grid(pts, mat, [i * .05 for i in range(n + 1)], [j * .08 for j in range(len(rows))], True)


def feather(b, length, wide, mat, thick=.010):
    pts = [(0, -wide * .3), (length * .25, -wide * .5), (length * .75, -wide * .46), (length * .93, -wide * .26), (length, 0), (length * .93, wide * .2), (length * .7, wide * .4), (length * .2, wide * .42), (0, wide * .3)]
    b.prism(pts, -thick, thick, mat, back=True)
    b.prism([(0, -wide * .05), (length * .95, 0), (0, wide * .05)], -thick * 2.1, -thick * .8, mat)


def victory(b):
    """A winged woman in a robe on a ball, a long trumpet in her raised hand, a wreath in the other. Bronze, 4.9 m over all. Faces -Y."""
    k = 3.55                                                    # height of the body
    with b.at(0, 0, .50, scale=k):
        rows = [(.0, .02, 0, .040, .055, 0), (.0, .015, .02, .05, .07, .05), (.0, .10, .05, .11, .20, .16), (.0, .115, .09, .115, .19, .16), (.0, .085, .18, .100, .150, .15), (0, .045, .30, .095, .115, .12), (0, .015, .42, .098, .092, .08),
                (0, .0, .50, .100, .080, .06), (0, -.008, .56, .086, .068, .05), (0, -.012, .61, .070, .056, .04), (0, -.016, .66, .078, .064, .04), (0, -.024, .715, .088, .074, .03), (0, -.02, .76, .090, .058, .02), (0, -.012, .80, .078, .046, .01),
                (0, -.008, .825, .040, .034, 0), (0, -.012, .85, .026, .028, 0), (0, -.016, .872, .026, .028, 0)]
        loft(b, rows, BRONZE)
        loft(b, [(0, .0, .47, .112, .098, .12), (0, -.004, .52, .106, .086, .10), (0, -.010, .575, .088, .072, .05), (0, -.012, .60, .076, .062, .04)], BRONZE, 36, 13)
        with b.at(0, -.022, .925, scale=(1, 1.12, 1.22)):
            b.lathe([(.001, -.058), (.026, -.050), (.043, -.022), (.047, .006), (.040, .032), (.022, .050), (.001, .056)], BRONZE, 20)
        with b.at(0, .012, .940):
            b.lathe([(.001, -.05), (.036, -.03), (.049, .005), (.040, .032), (.001, .05)], BRONZE, 16)
        with b.at(0, .062, .935):
            b.lathe([(.001, -.024), (.024, 0), (.001, .024)], BRONZE, 12)
        arm = lambda pts, r=(.026, .024, .019, .014): b.tube([Vector(p) for p in pts], list(r), BRONZE, 10)
        arm([(-.080, -.012, .775), (-.135, -.045, .885), (-.120, -.085, 1.02), (-.112, -.095, 1.045)])
        arm([(.080, -.012, .775), (.150, -.010, .665), (.190, -.075, .575), (.196, -.092, .560)])
        # trumpet from the lips over the raised hand up to the sky
        a, c = Vector((-.012, -.075, .915)), Vector((-.235, -.170, 1.235))
        b.tube([a, a.lerp(c, .5), c], [.008, .009, .012], BRONZE, 8)
        d = (c - a).normalized()
        turn = Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
        with b.at(m=Matrix.Translation(c) @ turn):
            b.lathe([(.010, -.03), (.016, .0), (.030, .035), (.058, .06), (.060, .064), (.026, .036), (.001, .02)], BRONZE, 16)
        ring_ = [(.205 + .060 * math.cos(t), -.10 + .012 * math.sin(3 * t), .515 + .060 * math.sin(t)) for t in [2 * PI * i / 18 for i in range(18)]]
        b.tube(ring_, .013, BRONZE, 6, closed=True)
        for t in range(3):                                      # ends of the sash, blown back
            b.tube([(.03 * (t - 1), .07, .60), (.05 * (t - 1), .16, .56 - .02 * t), (.07 * (t - 1), .24, .585 - .03 * t), (.10 * (t - 1), .33, .55 - .02 * t)], [.012, .016, .013, .004], BRONZE, 6)
        for s in (-1, 1):
            root = Matrix.Translation((s * .045, .050, .755)) @ Matrix.Rotation(s * math.radians(-24), 4, "Z")
            bone = [(0, 0, 0), (s * .10, .012, .120), (s * .175, .015, .285), (s * .195, .012, .40)]
            with b.at(m=root):
                b.tube(bone, [.030, .030, .022, .012], BRONZE, 8)
                for layer, (count, long0, long1, wide, off) in enumerate(((13, .60, .30, .062, .010), (11, .34, .20, .056, -.004), (9, .18, .12, .050, -.018))):
                    for i in range(count):
                        t = i / (count - 1)
                        j = t * (len(bone) - 1)
                        m = min(int(j), len(bone) - 2)
                        foot = Vector(bone[m]).lerp(Vector(bone[m + 1]), j - m)
                        up = lerp(-28, 74, t ** .8)             # from hanging down and out, to straight up at the tip
                        deg = up if s > 0 else 180 - up
                        with b.at(m=Matrix.Translation(foot + Vector((0, off, 0))) @ Matrix.Rotation(-math.radians(deg), 4, "Y") @ Matrix.Rotation(math.radians(4), 4, "X")):
                            feather(b, lerp(long1, long0, t), wide, BRONZE)
    b.lathe([(.44, 0), (.44, .06), (.30, .10)], BRONZE, 24)
    b.lathe([(.001, .06), (.14, .08), (.23, .16), (.26, .29), (.23, .42), (.14, .50), (.001, .53)], BRONZE, 24)


def build_victory(w):
    w.put(make("winged_figure", victory, lambda b: (b.lathe([(.4, 0), (.3, .5), (.62, .9), (.36, 2.6), (.3, 3.4), (.15, 3.7), (.001, 4.05)], BRONZE, 18), b.prism([(-1.5, 4.3), (-.2, 3.0), (.2, 3.0), (1.5, 4.3), (1.1, 2.6), (.1, 2.9), (-.1, 2.9), (-1.1, 2.6)][::-1], .2, .26, BRONZE, back=True))), 0, 0, 0)


# ------------------------------------------------------------------ terrace
STEPS, TREAD, FLIGHT = 12, .33, 12.4                            # risers of 15 cm; half width of the flight


def build_terrace(w):
    X, Y = TERRACE
    ring_ = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    w.sweep(ring_, [(.12, -.2), (.12, .30), (.04, .38), (0, .40), (0, FL - .30), (.10, FL - .24), (.12, FL - .20), (.12, FL - .04), (.09, FL), (-.45, FL)], ASH, True)
    flat(w, [(-X + .4, -Y + .4), (X - .4, -Y + .4), (X - .4, Y - .4), (-X + .4, Y - .4)], FL, FLOOR)
    kerb = [(.06, FL - .02), (.06, FL + .30), (.10, FL + .34), (.10, FL + .42), (.07, FL + .45), (-.37, FL + .45), (-.40, FL + .42), (-.40, FL + .34), (-.36, FL + .30), (-.36, FL - .02)]
    g = FLIGHT + 1.7
    w.sweep([(g, -Y), (X, -Y), (X, Y), (g, Y)], kerb, MAR)
    w.sweep([(-g, Y), (-X, Y), (-X, -Y), (-g, -Y)], kerb, MAR)
    for yaw in (0, 180):
        with w.at(0, 0, 0, yaw):
            rise = FL / STEPS
            if w.far:
                n = 3
            else:
                n = STEPS - 1
            for i in range(n):
                z = FL - rise * (i + 1) * ((STEPS - 1) / n if w.far else 1)
                depth = -Y - TREAD * (i + 1) * ((STEPS - 1) / n if w.far else 1)
                w.box((-FLIGHT, depth, -.1), (FLIGHT, -Y + .05, max(z, .15)), FLOOR, .018, ("-z", "+y"))
            for s in (-1, 1):                                   # cheek walls: two blocks, lamps' pedestals with an urn
                x = s * (FLIGHT + .85)
                w.box((x - .85, -Y - 1.9, -.1), (x + .85, -Y + .6, FL + .62), ASH, .03, ("-z",))
                w.box((x - .95, -Y - 2.0, FL + .62), (x + .95, -Y + .7, FL + .84), MAR, .04)
                w.box((x - .85, -Y - 4.4, -.1), (x + .85, -Y - 1.9, .95), ASH, .03, ("-z", "+y"))
                w.box((x - .95, -Y - 4.5, .95), (x + .95, -Y - 1.96, 1.15), MAR, .04, ("+y",))
                w.box((x - .62, -Y - 1.55, FL + .84), (x + .62, -Y - .31, FL + 1.75), MAR, .04, ("-z",))
                w.box((x - .72, -Y - 1.65, FL + 1.75), (x + .72, -Y - .21, FL + 1.92), MAR, .04)
                w.put(urn(1.25, MAR), x, -Y - .93, FL + 1.92)
                w.put(urn(1.0, MAR), x, -Y - 3.3, 1.15)
