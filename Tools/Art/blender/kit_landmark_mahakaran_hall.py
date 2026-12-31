"""Inside the old secretariat: the entrance hall behind the front door, the passage to the third court, an enquiry room and a reading room,
and every door that works.

No photo shows this part; it follows the owner's two pictures of the hall and the corridor (red walls, cream arches, a tiled floor in a dark
margin, teak, brass fans and lanterns, palms in brass pots). Plan in the front frame of kit_landmark_secretariat.py, metres:
  hall 101.6-120.4 x 1.2-8.4, passage 101.6-129.6 x 8.8-12.9, reading room 94-101.2 x 3-8.55, enquiry room 120.8-127.9 x 3-8.55, floor .16.
Besides what is drawn it keeps two lists on the Work: w.solids, simple shapes a body meets (plan polygon, foot, top), and w.doors.
"""
import math

from mathutils import Matrix, Vector

import kit_landmark_lib as lib
from kit_landmark_lib import PI, arc, lerp, make, op
from kit_landmark_parts import IRON, architrave, bar

RED, CREAM, BLACK = "mahakaran_wall_red", "renew_lime_cream", "mahakaran_tile_black"
OCHRE, PALE, TEAK, LEAF_TEAK, BRASS = "mahakaran_tile_ochre", "mahakaran_tile_cream", "renew_teak_oiled", "renew_teak_oiled", "renew_brass_hand"
OXIDE, GLASS, WARM, TEAL = "renew_oxide_waxed", "renew_glass_old", "mahakaran_glow_warm", "mahakaran_glow_teal"
FLOOR, TOP, SPRING = .16, 4.95, 2.66
HALL, PASSAGE = (101.6, 1.2, 120.4, 8.4), (101.6, 8.8, 129.6, 12.9)
READING, ENQUIRY = (94.0, 3.0, 101.2, 8.55), (120.8, 3.0, 127.9, 8.55)
COURT_DOOR, DOOR_Y = 2.55, 4.7                                   # width of the court door, where the two inner doors stand


# ------------------------------------------------------------ what a body meets, and doors
def solid(w, pts, z0, z1, name):
    """A simple shape: plan polygon in the frame that is open now."""
    m = w.stack[-1]
    ring = [m @ Vector((x, y, 0)) for x, y in pts]
    w.__dict__.setdefault("solids", []).append(dict(ring=[(p.x, p.y) for p in ring], z0=z0 + m.translation.z, z1=z1 + m.translation.z, name=name))


def solid_box(w, x0, y0, x1, y1, z0, z1, name):
    solid(w, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, name)


def disc(x, y, r, n=10):
    return [(x + r * math.cos(2 * PI * i / n), y + r * math.sin(2 * PI * i / n)) for i in range(n)]


def door(w, ident, x, y, z, wide, high, art, thick=.06):
    """A pair of leaves the player opens: wide is the clear width between the posts, z the floor. The hinge of the near leaf is on the left."""
    m = w.stack[-1] @ Matrix.Translation((x - wide / 2, y, z))
    w.__dict__.setdefault("doors", []).append(dict(id=ident, m=m.copy(), leaf=wide / 2, high=high, thick=thick, art=art))


# ------------------------------------------------------------ joinery
def frame(b, wd, h, mat=TEAK):
    """The fixed part of a double door: two posts and the head."""
    b.box((-wd / 2, -.07, h - .14), (wd / 2, .07, h + .04), mat, .012)
    for s in (-1, 1):
        x0, x1 = sorted((s * wd / 2, s * (wd / 2 - .08)))
        b.box((x0, -.07, 0), (x1, .07, h), mat, .01)


def _handle(b, x, z=1.05):
    for s in (-1, 1):
        b.box((x - .022, s * .029 - .004, z - .16), (x + .022, s * .029 + .004, z + .16), BRASS, .003)
        b.tube([(x, s * .03, z - .11), (x, s * .075, z - .09), (x, s * .075, z + .09), (x, s * .03, z + .11)], .011, BRASS, 8)


def astragal(b, wd, h, half, mat=LEAF_TEAK, z0=.012):
    """The strip that covers the gap where two leaves meet: on this face of this leaf; the other leaf is the same turned round, so its strip is on the other face."""
    b.box((wd - .026, -half - .013, z0), (wd + .024, -half + .003, h - .008), mat, .005)


def leaf_louvre(wd, h):
    """A teak leaf, louvred above a panel, alike on both faces. Hinge at the origin, leaf along +X, foot at z = 0."""
    def near(b):
        x0, x1, t = .004, wd - .004, .024
        for a, c in ((x0, x0 + .10), (x1 - .10, x1)):
            b.box((a, -t, .012), (c, t, h - .008), LEAF_TEAK, .006)
        for z0, z1 in ((.012, .20), (.86, .99), (h - .13, h - .008)):
            b.box((x0 + .095, -t, z0), (x1 - .095, t, z1), LEAF_TEAK, .006)
        b.box((x0 + .09, -.010, .19), (x1 - .09, .010, .87), LEAF_TEAK, 0)
        b.box((x0 + .14, -.020, .25), (x1 - .14, .020, .81), LEAF_TEAK, .014)
        b.box((x0 + .09, -.004, .98), (x1 - .09, .004, h - .12), "renew_shutter_darkteak", 0)
        n = int((h - 1.13) / .062)
        for i in range(n):
            z = 1.02 + i * (h - 1.16) / n
            for s in (-1, 1):
                with b.at(m=Matrix.Translation((0, s * .014, z)) @ Matrix.Rotation(math.radians(s * 40), 4, "X")):
                    b.box((x0 + .09, -.018, -.005), (x1 - .09, .018, .005), LEAF_TEAK, 0, ("-x", "+x"))
        _handle(b, x1 - .05)
        astragal(b, wd, h, t)
        for z in (.28, h * .5, h - .30):
            b.lathe([(.001, z - .05), (.010, z - .05), (.010, z + .05), (.001, z + .05)], BRASS, 8)
    return make(f"hall_leaf_{int(wd * 1000)}_{int(h * 1000)}", near)


def leaf_panel(wd, h):
    """The heavy panelled leaf of the two great doors."""
    def near(b):
        x0, x1 = .004, wd - .004
        b.box((x0, -.022, .012), (x1, .022, h - .008), LEAF_TEAK, .006)
        m = (x1 - x0 - .10) / 2
        for i in range(2):
            for z0, z1 in ((.16, h * .30), (h * .345, h * .62), (h * .665, h - .15)):
                a = x0 + .10 + i * m
                b.box((a, -.040, z0), (a + m - .10, .040, z1), LEAF_TEAK, .020)
        for s in (-1, 1):
            b.box((x0 + .01, s * .024 - .006, .02), (x1 - .03, s * .024 + .006, .13), BRASS, .004)
        _handle(b, x1 - .05)
        astragal(b, wd, h, .022)
    return make(f"hall_panel_{int(wd * 1000)}_{int(h * 1000)}", near)


def leaf_iron(wd, h):
    """A gate leaf: round bars between flat rails, a scroll at mid height."""
    def near(b):
        for a, c in ((.006, .056), (wd - .056, wd - .006)):
            b.box((a, -.025, .03), (c, .025, h), IRON, .004)
        for z, t in ((.03, .06), (.95, .05), (1.30, .05), (h - .06, .06)):
            b.box((.05, -.022, z), (wd - .05, .022, z + t), IRON, .004)
        n = round((wd - .1) / .13)
        for i in range(1, n):
            x = .05 + i * (wd - .1) / n
            b.tube([(x, 0, .08), (x, 0, h - .05)], .010, IRON, 6)
        for i in range(4):
            c = .05 + (i + .5) * (wd - .1) / 4
            b.tube([(c + .15 * math.cos(a), 0, 1.15 + .15 * math.sin(a)) for a in (2 * PI * k / 20 for k in range(20))], .010, IRON, 6, True)
        b.box((.056, -.010, .09), (wd - .056, .010, .55), IRON, .003)
        _handle(b, wd - .09, 1.12)
        astragal(b, wd, h, .025, IRON, .03)
    return make(f"hall_gate_{int(wd * 1000)}", near)


def padlock():
    """Hasp, staple and a brass padlock: this door does not open."""
    def near(b):
        b.box((-.13, -.012, -.022), (.13, .0, .022), "renew_iron_worn", .004)
        for x in (-.10, .10):
            b.box((x - .008, -.017, -.008), (x + .008, -.010, .008), BRASS, .002)
        b.tube([(-.022, -.03, -.015), (-.022, -.03, .012), (-.012, -.03, .028), (.012, -.03, .028), (.022, -.03, .012), (.022, -.03, -.015)], .0055, "renew_iron_grey", 6)
        b.box((-.036, -.045, -.082), (.036, -.016, -.012), BRASS, .006)
        b.box((-.004, -.048, -.055), (.004, -.043, -.035), "home_stone_black", 0)
    return make("hall_padlock", near)


def fan_head(b, wd, rise, z=0.0, glass=GLASS):
    """The half round light over a door: rays, a hub ring, old glass."""
    a = wd / 2
    o = op(0, wd, z, .02, rise)
    b.prism(lib.rim(o)[::-1], -.04, .04, TEAK, [lib.rim(o, -.06, foot=-.03)[::-1]], back=True)
    for k in range(1, 8):
        t = PI * k / 8
        bar(b, (a * .26 * math.cos(t), z + .03 + rise * .26 * math.sin(t)), ((a - .05) * math.cos(t), z + .02 + (rise - .05) * math.sin(t)), .012, -.025, .025, TEAK)
    b.prism([(a * .30 * math.cos(PI * i / 12), z + .03 + rise * .30 * math.sin(PI * i / 12)) for i in range(13)], -.028, .028, TEAK, back=True)
    pane = [(x, z2) for x, z2 in lib.rim(o, -.05, foot=-.03)]
    b.poly([(x, 0, q) for x, q in pane][::-1], glass)


def shut(wd, h, rise):
    """A louvred double door with its light, for good closed; it stands in the wall and has two faces."""
    def near(b):
        frame(b, wd, h)
        fan_head(b, wd, rise, h)
        lw = wd / 2 - .08
        for s in (0, 1):
            with b.at(-lw if s == 0 else lw, 0, .02, 0 if s == 0 else 180):
                lib.PARTS[leaf_louvre(lw, h - .17)](b)
    return make(f"hall_shut_{int(wd * 100)}x{int(h * 100)}", near)


# ------------------------------------------------------------ furniture and lamps
def _panel(b, x0, x1, z0, z1, y, mat=TEAK):
    b.box((x0, y - .018, z0), (x1, y + .01, z1), mat, .012, ("+y",))


def desk(L=4.3):
    """The reception desk: a rounded teak counter, panelled, black foot, brass line, the working top behind."""
    def near(b):
        r, d = .42, .48
        path = [(-L / 2 + r, d)] + [(-L / 2 + r + r * math.cos(math.radians(t)), d - r + r * math.sin(math.radians(t))) for t in range(90, 181, 15)][1:]
        path += [(-L / 2 + r + r * math.cos(math.radians(t)), -d + r + r * math.sin(math.radians(t))) for t in range(180, 271, 15)]
        path += [(-x, y) for x, y in path[::-1]]
        b.sweep(path, [(-.05, 0), (-.05, .11)], "home_stone_black", True)
        b.sweep(path, [(-.05, .11), (.0, .115), (.0, .19), (-.02, .21), (-.02, .90), (.0, .92), (.0, .98), (.05, 1.0), (.05, 1.04), (.035, 1.055), (-.2, 1.055)], TEAK, True)
        b.sweep(path, [(-.02, .205), (-.008, .21), (-.008, .225), (-.02, .23)], BRASS, True)
        b.poly([(x * .97, y * .92, 1.054) for x, y in path], TEAK, (0, 1))
        n = 6
        for i in range(n):
            a = lerp(-L / 2 + r + .04, L / 2 - r - .04, i / n)
            c = lerp(-L / 2 + r + .04, L / 2 - r - .04, (i + 1) / n)
            b.box((a + .05, -d - .004, .30), (c - .05, -d + .03, .82), TEAK, .02, ("+y",))
        b.box((-.9, .30, .72), (.9, .95, .76), TEAK, .008)               # a lower desk behind, where the clerk writes
        for s in (-1, 1):
            b.box((s * .86 - .03, .48, 0), (s * .86 + .03, .92, .72), TEAK, .006)
    return make("hall_desk", near)


def desk_lamp():
    def near(b):
        b.lathe([(.001, 0), (.10, 0), (.10, .015), (.05, .03), (.014, .05), (.012, .30), (.02, .31), (.012, .33), (.012, .40)], BRASS, 20)
        b.lathe([(.20, .34), (.19, .37), (.14, .43), (.06, .465), (.012, .475), (.001, .48)], BRASS, 28)
        b.lathe([(.001, .36), (.135, .365), (.19, .345)][::-1], WARM, 24)
    return make("hall_desk_lamp", near)


def flowers():
    """White spider lilies in a brass bowl."""
    def near(b):
        b.lathe([(.001, 0), (.09, 0), (.09, .02), (.05, .05), (.10, .12), (.13, .20), (.12, .27), (.14, .29), (.12, .29), (.10, .24), (.001, .24)], BRASS, 24)
        for i in range(46):
            a, q = i * 2.39996, math.sqrt((i + .5) / 46)
            x, y, z = .30 * q * math.cos(a), .30 * q * math.sin(a), .66 - .22 * q * q + b.rng.uniform(-.03, .05)
            b.tube([(x * .2, y * .2, .24), (x * .6, y * .6, .42), (x, y, z)], .004, "prom_fan_leaf", 4)
            if i % 4 == 3:
                for s in (-1, 1):
                    d = Vector((x, y, .15)).normalized()
                    n = Vector((-d.y, d.x, 0)) * .022
                    p, e = Vector((x, y, z - .05)), Vector((x, y, z - .05)) + d * .24
                    m = p.lerp(e, .5) + Vector((0, 0, .03))
                    quad = [tuple(p), tuple(m + n), tuple(e), tuple(m - n)]
                    b.poly(quad if s > 0 else quad[::-1], "prom_fan_leaf", (0, 1))
                continue
            for k in range(6):
                t = 2 * PI * k / 6 + a
                c, s = math.cos(t), math.sin(t)
                for up in (1, -1):
                    quad = [(x, y, z), (x + .034 * math.cos(t - .4), y + .034 * math.sin(t - .4), z + .018), (x + .062 * c, y + .062 * s, z + .008), (x + .034 * math.cos(t + .4), y + .034 * math.sin(t + .4), z + .018)]
                    b.poly(quad if up > 0 else quad[::-1], "renew_lime_white", (0, 1))
    return make("hall_flowers", near)


def palm():
    """A feather palm in a brass pot, 1.9 m high."""
    def near(b):
        b.lathe([(.001, 0), (.17, 0), (.18, .02), (.17, .05), (.22, .16), (.255, .30), (.245, .42), (.215, .50), (.24, .53), (.25, .56), (.225, .57), (.205, .53), (.001, .52)], BRASS, 36)
        for z in (.20, .38):
            b.lathe([(.235 if z < .3 else .25, z - .012), (.262, z), (.235 if z < .3 else .25, z + .012)], BRASS, 36)
        b.lathe([(.205, .525), (.001, .535)][::-1], "renew_soil", 20)
        rng = b.rng
        for i in range(19):
            a, lean = i * 2.39996, .30 + .62 * ((i * 7) % 19) / 19
            L = rng.uniform(1.0, 1.35) * (1.0 if lean < .7 else .78)      # short enough to stay on its own side of a wall
            line = []
            for k in range(13):
                t = k / 12
                th = lean * (.25 + 1.25 * t * t)
                r = .8 * L * (t * math.sin(th * .75) + .02)         # .8: a leaf at 7.75 m went through the .4 m wall into the passage
                line.append(Vector((r * math.cos(a) + .05 * math.cos(a), r * math.sin(a) + .05 * math.sin(a), .53 + L * t * math.cos(th * .62) - .10 * t ** 3)))
            b.tube([tuple(p) for p in line], [.011 - .008 * k / 12 for k in range(13)], "prom_fan_leaf", 5)
            for k in range(3, 13):
                for half in (0, .5):
                    if k == 12 and half:
                        continue
                    p = line[k].lerp(line[k + 1], half) if half else line[k]
                    d = (line[k] - line[k - 1]).normalized()
                    side = d.cross(Vector((0, 0, 1))).normalized()
                    up = side.cross(d).normalized()
                    wd = .30 * math.sin(PI * min(1, (k + half - 2) / 11.5)) ** .6 + .05
                    for s in (-1, 1):
                        out = (side * s * .80 + d * .62 + up * .12).normalized()
                        tip = p + out * wd - Vector((0, 0, wd * .28))
                        mid = p + out * wd * .45 + Vector((0, 0, .012))
                        n = d * .013
                        q = [tuple(p), tuple(mid - n), tuple(tip), tuple(mid + n)]
                        b.poly(q, "prom_fan_leaf", (0, 1))
                        b.poly(q[::-1], "prom_fan_leaf", (0, 1))
    return make("hall_palm", near)


def bench():
    """A teak bench with a slatted back and turned front legs, 1.7 m, facing -Y."""
    def near(b):
        for s in (-1, 1):
            x = s * .80
            with b.at(x, -.22):
                b.lathe([(.001, 0), (.030, 0), (.022, .08), (.036, .15), (.024, .22), (.038, .36), (.034, .43)], TEAK, 14)
                b.lathe([(.034, .43), (.022, .48), (.032, .56), (.026, .63)], TEAK, 14)
            b.box((x - .03, .20, 0), (x + .03, .26, .44), TEAK, .006)
            with b.at(m=Matrix.Translation((x, .23, .42)) @ Matrix.Rotation(math.radians(-10), 4, "X")):
                b.box((-.03, -.025, 0), (.03, .025, .56), TEAK, .008)
            b.box((x - .035, -.27, .625), (x + .035, .30, .66), TEAK, .012)
        b.box((-.80, -.235, .34), (.80, -.205, .41), TEAK, .006)
        b.box((-.80, .20, .34), (.80, .23, .41), TEAK, .006)
        for i in range(7):
            y = -.26 + i * .070
            b.box((-.84, y, .415), (.84, y + .060, .440), TEAK, .006)
        with b.at(m=Matrix.Translation((0, .23, .42)) @ Matrix.Rotation(math.radians(-10), 4, "X")):
            b.box((-.80, -.018, .10), (.80, .018, .15), TEAK, .006)
            b.box((-.84, -.028, .50), (.84, .028, .58), TEAK, .014)
            for i in range(21):
                x = -.75 + i * .075
                b.box((x - .013, -.010, .14), (x + .013, .010, .51), TEAK, .003)
    return make("hall_bench", near)


def ceiling_fan(drop=.85):
    def near(b):
        b.lathe([(.001, 0), (.07, 0), (.06, -.05), (.013, -.08), (.013, -drop + .12), (.05, -drop + .10), (.06, -drop + .06), (.12, -drop + .03), (.13, -drop - .06), (.09, -drop - .09)][::-1], BRASS, 28)
        b.lathe([(.001, -drop - .13), (.05, -drop - .125), (.075, -drop - .10), (.09, -drop - .085)], TEAL, 24)
        for k in range(4):
            with b.at(0, 0, -drop - .01, 90 * k + 20):
                b.box((.11, -.022, -.006), (.27, .022, .006), BRASS, .003)
                with b.at(m=Matrix.Rotation(math.radians(9), 4, "X")):
                    b.box((.22, -.07, -.005), (.84, .07, .005), TEAK, .004)
    return make("hall_fan", near)


def lantern():
    """A brass wall lantern with an amber glass and a teal heart, front to -Y."""
    def near(b):
        b.box((-.055, -.02, -.30), (.055, 0, .34), BRASS, .008)
        for z in (-.20, .24):
            b.tube([(0, -.01, z), (0, -.17, z)], .010, BRASS, 6)
        with b.at(0, -.17, 0):
            b.lathe([(.001, -.27), (.03, -.26), (.075, -.22), (.082, -.20), (.075, -.185)], BRASS, 20)
            b.lathe([(.078, .20), (.086, .215), (.075, .24), (.04, .285), (.015, .30), (.02, .33), (.001, .35)], BRASS, 20)
            for k in range(6):
                t = 2 * PI * k / 6
                b.tube([(.076 * math.cos(t), .076 * math.sin(t), -.19), (.076 * math.cos(t), .076 * math.sin(t), .21)], .005, BRASS, 5)
            b.lathe([(.066, -.185), (.066, .20)], WARM, 20)
            for z in (-.06, .08):
                b.lathe([(.070, z - .006), (.079, z), (.070, z + .006)], BRASS, 20)
    return make("hall_lantern", near)


def shelves(L=2.6, h=2.5, books=True):
    """A teak bookcase, back at y = 0, front to -Y, filled."""
    def near(b):
        d = .36
        b.box((-L / 2, -d, 0), (L / 2, 0, .12), TEAK, .008)
        b.box((-L / 2 - .03, -d - .03, h - .07), (L / 2 + .03, 0, h), TEAK, .014)
        b.box((-L / 2, -.02, .1), (L / 2, 0, h - .05), "renew_shutter_darkteak", 0)
        k = max(1, round(L / .9))
        for i in range(k + 1):
            x = lerp(-L / 2 + .02, L / 2 - .02, i / k)
            b.box((x - .02, -d + .01, .1), (x + .02, -.01, h - .05), TEAK, .004)
        rows = int((h - .3) / .36)
        colours = ("mahakaran_book_brown", "mahakaran_book_brown", "mahakaran_book_red", "mahakaran_book_green", "mahakaran_book_blue", "mahakaran_book_black", "mahakaran_book_tan", "mahakaran_book_buff")
        for j in range(rows + 1):
            z = .12 + j * (h - .24) / rows
            if j:
                b.box((-L / 2 + .02, -d + .02, z - .024), (L / 2 - .02, -.01, z), TEAK, .003)
            if j == rows or not books:
                continue
            for i in range(k):
                x, end = lerp(-L / 2 + .02, L / 2 - .02, i / k) + .03, lerp(-L / 2 + .02, L / 2 - .02, (i + 1) / k) - .03
                stop = end - b.rng.choice((0, 0, .12, .25))
                run, set_ = 0, None
                while x < stop - .05:
                    t, tall = b.rng.uniform(.022, .055), b.rng.uniform(.20, .29)
                    if b.rng.random() < .22 and run:                 # sets of one binding
                        run = 0
                    if not run:
                        run, set_ = b.rng.randint(2, 7), (b.rng.choice(colours), b.rng.uniform(.20, .29), b.rng.uniform(.026, .052))
                    run -= 1
                    c, tall, t = set_
                    tall, back = tall + b.rng.uniform(-.004, .004), b.rng.uniform(.05, .10)
                    b.box((x, -d + back, z), (min(x + t, stop), -.06, z + tall), c, .004, ("-z", "+y"))
                    if t > .034 and x + t < stop:                    # raised bands and a paper label
                        for u in (.18, .80):
                            b.box((x - .0005, -d + back - .0025, z + tall * u), (x + t + .0005, -d + back + .004, z + tall * u + .006), "mahakaran_book_gilt", 0, ("+y",))
                        if b.rng.random() < .6:
                            b.box((x + .006, -d + back - .0015, z + tall * .58), (x + t - .006, -d + back + .004, z + tall * .70), "mahakaran_book_buff", 0, ("+y",))
                    x += t + .002
    return make(f"hall_shelves_{int(L * 100)}_{int(h * 100)}_{int(books)}", near)


def print_frame(kind, wd=1.1, h=.8):
    """A framed old print behind glass: 0 a map of a river town, 1 a street front, 2 a row of portraits without faces, 3 typed notices. Back at y = 0."""
    def near(b):
        b.box((-wd / 2, -.035, 0), (wd / 2, 0, h), TEAK, .010)
        b.box((-wd / 2 + .05, -.040, .05), (wd / 2 - .05, -.030, h - .05), "mahakaran_print_paper", 0, ("+y",))
        a, c, y, ink = wd / 2 - .13, h - .13, -.0415, "mahakaran_print_ink"

        def line(p, q, t=.004):
            d = Vector((q[0] - p[0], 0, q[1] - p[1]))
            n = Vector((-d.z, 0, d.x)).normalized() * t / 2
            b.poly([(p[0] - n.x, y, p[1] - n.z), (q[0] - n.x, y, q[1] - n.z), (q[0] + n.x, y, q[1] + n.z), (p[0] + n.x, y, p[1] + n.z)], ink)
        for p, q in (((-a, .13), (a, .13)), ((a, .13), (a, c)), ((a, c), (-a, c)), ((-a, c), (-a, .13))):
            line(p, q)
        if kind == 0:
            river = [(-a + .10 + .10 * math.sin(k * .7), lerp(.13, c, k / 12)) for k in range(13)]
            for s in (0, .07):
                for p, q in zip(river, river[1:]):
                    line((p[0] + s, p[1]), (q[0] + s, q[1]), .006)
            for i in range(1, 9):
                x = lerp(-a + .26, a, i / 9)
                line((x, .13), (x + .05, c), .003)
            for i in range(1, 7):
                z = lerp(.13, c, i / 7)
                line((-a + .27, z), (a, z + .02), .003)
        elif kind == 1:
            n = 9
            for i in range(n + 1):
                x = lerp(-a + .05, a - .05, i / n)
                line((x, .22), (x, c - .16), .006 if i in (0, n) else .003)
                if i < n:
                    m = lerp(-a + .05, a - .05, (i + .5) / n)
                    for z in (.27, .42):
                        b.poly([(m - .018, y, z), (m + .018, y, z), (m + .018, y, z + .07), (m - .018, y, z + .07)], ink)
            for z in (.22, .38, c - .16, c - .13):
                line((-a + .02, z), (a - .02, z), .004)
            line((-.15, c - .13), (0, c - .05))
            line((0, c - .05), (.15, c - .13))
        elif kind == 2:
            for x in (-a * .66, 0, a * .66):
                b.poly([(x + .10 * math.cos(2 * PI * k / 20), y, h / 2 + .14 * math.sin(2 * PI * k / 20)) for k in range(20)], "mahakaran_print_wash")
                b.poly([(x + .042 * math.cos(2 * PI * k / 16), y - .001, h / 2 + .045 + .055 * math.sin(2 * PI * k / 16)) for k in range(16)], ink)
                b.poly([(x + .08 * math.cos(PI * k / 12), y - .001, h / 2 - .11 + .09 * math.sin(PI * k / 12)) for k in range(13)], ink)
        else:
            for i, x in enumerate((-a * .55, a * .45)):
                b.poly([(x - .17, y, .16), (x + .17, y, .16), (x + .17, y, c - .02), (x - .17, y, c - .02)], "mahakaran_book_buff")
                for k in range(11):
                    z = c - .07 - k * (c - .28) / 11
                    line((x - .14, z - .001), (x + (.13 if k % 4 != 3 else .02), z - .001), .008 if k == 0 else .003)
    return make(f"hall_print_{kind}", near)


def dado(w, p, q, gaps=(), high=1.02):
    """Teak panelling to the height of a chair's back along one wall; gaps are left for doors and windows."""
    with w.front(p, q) as L:
        x = .02
        for a, c in list(gaps) + [(L - .02, L)]:
            if a - x > .3:
                w.box((x, -.030, FLOOR + .19), (a, .01, FLOOR + high), TEAK, .006, ("+y",))
                w.box((x, -.055, FLOOR + high), (a, .01, FLOOR + high + .05), TEAK, .010, ("+y",))
                n = max(1, round((a - x) / .62))
                for i in range(n):
                    u, v = lerp(x, a, i / n) + .06, lerp(x, a, (i + 1) / n) - .06
                    w.box((u, -.046, FLOOR + .30), (v, -.02, FLOOR + high - .11), TEAK, .018, ("+y",))
            x = c


def board(b):
    """A cork board in a teak frame with papers on it, 1.8 x 1.1, front to -Y, middle at the origin."""
    b.box((-.90, -.045, -.55), (.90, 0, .55), TEAK, .014)
    b.box((-.83, -.050, -.48), (.83, -.040, .48), "school_cork", 0)
    for i in range(9):
        x, z, k = -.66 + (i % 5) * .33 + (.12 if i > 4 else 0), (.20 if i < 5 else -.24) + b.rng.uniform(-.03, .03), b.rng.uniform(.10, .14)
        b.box((x - k, -.053, z - k * 1.3), (x + k, -.049, z + k * 1.3), b.rng.choice(("home_paper", "school_paper", "school_paper_buff", "school_paper_blue")), 0, ("+y",))
        b.box((x - .008, -.060, z + k * 1.2 - .008), (x + .008, -.052, z + k * 1.2 + .008), BRASS, .002)


def table(L=3.2, d=1.0):
    def near(b):
        b.box((-L / 2, -d / 2, .72), (L / 2, d / 2, .76), TEAK, .012)
        b.box((-L / 2 + .10, -d / 2 + .10, .63), (L / 2 - .10, d / 2 - .10, .72), TEAK, .006)
        for sx in (-1, 1):
            for sy in (-1, 1):
                with b.at(sx * (L / 2 - .14), sy * (d / 2 - .14)):
                    b.lathe([(.001, 0), (.035, 0), (.026, .06), (.042, .14), (.028, .24), (.046, .52), (.04, .64)], TEAK, 14)
        b.box((-L / 2 + .16, -.24, .762), (L / 2 - .16, .24, .764), "home_cover_olive", 0)
    return make(f"hall_table_{int(L * 100)}", near)


def chair():
    def near(b):
        for s in (-1, 1):
            b.box((s * .19 - .018, -.20, 0), (s * .19 + .018, -.165, .43), TEAK, .005)
            with b.at(m=Matrix.Translation((s * .19, .20, 0)) @ Matrix.Rotation(math.radians(-5), 4, "X")):
                b.box((-.018, -.018, 0), (.018, .018, .92), TEAK, .005)
        b.box((-.215, -.215, .425), (.215, .20, .455), "home_cane", .010)
        b.box((-.215, -.215, .385), (.215, -.195, .425), TEAK, .004)
        with b.at(m=Matrix.Translation((0, .20, 0)) @ Matrix.Rotation(math.radians(-5), 4, "X")):
            b.box((-.19, -.014, .82), (.19, .014, .91), TEAK, .008)
            for i in range(5):
                b.box((-.13 + i * .065 - .012, -.007, .47), (-.13 + i * .065 + .012, .007, .83), TEAK, .003)
    return make("hall_chair", near)


# ------------------------------------------------------------ rooms
def diamonds(w, x0, y0, x1, y1, z, size=.44):
    """Diagonal tiles: rows of black between rows that alternate ochre and cream. The field is cut to whole diamonds."""
    nx, ny = round((x1 - x0) / size), round((y1 - y0) / size)
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    for j in range(2 * ny + 1):
        for i in range(j % 2, 2 * nx + 1, 2):
            c, d = x0 + i * sx / 2, y0 + j * sy / 2
            pts = [(c - sx / 2, d), (c, d - sy / 2), (c + sx / 2, d), (c, d + sy / 2)]
            pts = [(min(max(x, x0), x1), min(max(y, y0), y1)) for x, y in pts]
            pts = [p for k, p in enumerate(pts) if math.dist(p, pts[k - 1]) > 1e-4]
            turn = lambda p, q, r: (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])
            pts = [p for k, p in enumerate(pts) if abs(turn(pts[k - 1], p, pts[(k + 1) % len(pts)])) > 1e-6]
            if len(pts) > 2:
                w.poly([(x, y, z) for x, y in pts], BLACK if j % 2 else (OCHRE if (i // 2 + j // 2) % 2 else PALE), (0, 1))


def tiled(w, x0, y0, x1, y1, z, margin=.55, size=.44):
    """A tiled field with four border lines inside a dark margin."""
    x, y, a, b = x0, y0, x1, y1
    for by, mat in ((margin, BLACK), (.05, PALE), (.14, OCHRE), (.05, BLACK), (.05, PALE)):
        for q in ([(x, y), (a, y), (a, y + by), (x, y + by)], [(x, b - by), (a, b - by), (a, b), (x, b)], [(x, y + by), (x + by, y + by), (x + by, b - by), (x, b - by)], [(a - by, y + by), (a, y + by), (a, b - by), (a - by, b - by)]):
            w.poly([(p, r, z) for p, r in q], mat, (0, 1))
        x, y, a, b = x + by, y + by, a - by, b - by
    diamonds(w, x, y, a, b, z, size)


def inner(w, p, q, ops, posts=(), deep=.01):
    """One wall of a room, seen from inside: red, black foot, cream arches, pilasters and cornice. ops carry their own depth."""
    with w.front(p, q) as L:
        w.wall(0, L, FLOOR, TOP, ops, RED, deep, CREAM, sill=False)
        gaps = sorted((o["x"] - o["w"] / 2, o["x"] + o["w"] / 2) for o in ops if o["z"] < .3)
        x = 0.0
        for a, c in gaps + [(L, L)]:
            if a - x > .05:
                w.sweep([(x, 0), (a - (0 if a == L else .24), 0)], [(.03, FLOOR), (.03, FLOOR + .15), (.018, FLOOR + .165), (0, FLOOR + .17)], "home_stone_black")
                w.sweep([(x, 0), (a - (0 if a == L else .24), 0)], [(.0, FLOOR + .17), (.012, FLOOR + .172), (.012, FLOOR + .185), (0, FLOOR + .19)], "tower_inlay")
            x = c + (.24 if c < L else 0)
        for o in ops:
            if o.get("deep", 0) > .02:
                w.reveal(o, o["deep"], CREAM, 0, o["z"] > .3)
            if o["z"] < .3:
                w.poly([(o["x"] - o["w"] / 2, 0, FLOOR + .001), (o["x"] + o["w"] / 2, 0, FLOOR + .001), (o["x"] + o["w"] / 2, o.get("deep", 0) + .01, FLOOR + .001), (o["x"] - o["w"] / 2, o.get("deep", 0) + .01, FLOOR + .001)], BLACK, (0, 1))
            else:
                w.box((o["x"] - o["w"] / 2 - .16, -.10, o["z"] - .07), (o["x"] + o["w"] / 2 + .16, .04, o["z"]), CREAM, .015)
            w.trim(o, architrave(.20, .07), CREAM)
            a, t = o["w"] / 2, o["z"] + o["h"]
            for s in (-1, 1):
                w.box((o["x"] + s * (a + .10) - .13, -.12, t - .02), (o["x"] + s * (a + .10) + .13, .01, t + .11), CREAM, .012, ("+y",))
            t += o["rise"]
            w.prism([(o["x"] - .09, t - .03), (o["x"] + .09, t - .03), (o["x"] + .14, t + .34), (o["x"] - .14, t + .34)], -.15, .01, CREAM)
        for x in posts:
            w.box((x - .21, -.13, FLOOR), (x + .21, .01, FLOOR + .52), CREAM, .012, ("+y",))
            w.box((x - .17, -.09, FLOOR + .52), (x + .17, .01, 4.05), CREAM, .010, ("+y",))
            w.box((x - .11, -.105, FLOOR + .75), (x + .11, -.08, 3.80), CREAM, .012, ("+y",))
            for by, z0, z1 in ((.03, 3.90, 3.97), (.03, 4.05, 4.12), (.06, 4.12, 4.24), (.09, 4.24, 4.36)):
                w.box((x - .17 - by, -.09 - by, z0), (x + .17 + by, .01, z1), CREAM, .01, ("+y",))
        w.sweep([(0, 0), (L, 0)], [(0, 4.34), (.05, 4.36), (.05, 4.46), (.09, 4.50), (.11, 4.60), (.20, 4.72), (.22, 4.80), (.22, 4.88), (.26, 4.90), (.26, TOP)], CREAM)


def ceiling(w, x0, y0, x1, y1, along_x, step=.62, girders=()):
    w.poly([(x0, y1, TOP), (x1, y1, TOP), (x1, y0, TOP), (x0, y0, TOP)], CREAM, (0, 1))
    n = round(((y1 - y0) if along_x else (x1 - x0)) / step)
    for i in range(1, n):
        if along_x:
            y = lerp(y0, y1, i / n)
            w.box((x0, y - .05, TOP - .15), (x1, y + .05, TOP + .01), CREAM, .010, ("+z", "-x", "+x"))
        else:
            x = lerp(x0, x1, i / n)
            w.box((x - .05, y0, TOP - .15), (x + .05, y1, TOP + .01), CREAM, .010, ("+z", "-y", "+y"))
    for g in girders:
        w.box((g - .13, y0, TOP - .30), (g + .13, y1, TOP + .01), CREAM, .015, ("+z", "-y", "+y"))


def court_y(x):
    """Street-side face of the court wall that ends the passage, in the front frame."""
    return 13.6 + (x - 110.1) * .9 / 33.3 - .5


def put_solid(w, piece, x, y, yaw, ring, h, name, z=FLOOR):
    w.put(piece, x, y, z, yaw)
    with w.at(x, y, 0, yaw):
        solid(w, ring, z, z + h, name)


BOX = lambda a, c, y0=None, y1=None: [(-a, -c if y0 is None else y0), (a, -c if y0 is None else y0), (a, c if y1 is None else y1), (-a, c if y1 is None else y1)]


def build_hall(w, mids, court):
    """mids: the five openings of the front wall. court: middles of the court openings behind the passage, the door among them first."""
    if w.far:
        return
    w.section("hall")
    x0, y0, x1, y1 = HALL
    front = [op(x1 - x, 2.3, FLOOR if i == 2 else 1.0, 2.5 if i == 2 else 1.66, 1.12) for i, x in enumerate(mids)]
    posts = [x1 - (a + b) / 2 for a, b in zip(mids, mids[1:])]
    inner(w, (x1, y0), (x0, y0), front, posts)
    arches = [op(105.15 - x0, 2.2, FLOOR, 2.5, 1.1, deep=.41), op(111 - x0, 3.0, FLOOR, 2.5, 1.35, deep=.14), op(116.85 - x0, 2.2, FLOOR, 2.5, 1.1, deep=.41)]
    inner(w, (x0, y1), (x1, y1), arches, [108.2 - x0, 113.8 - x0, .9, x1 - x0 - .9])
    inner(w, (x0, y0), (x0, y1), [op(DOOR_Y - y0, 1.6, FLOOR, 2.5, .8, deep=.41)], [1.2, 5.9])
    inner(w, (x1, y1), (x1, y0), [op(y1 - DOOR_Y, 1.6, FLOOR, 2.5, .8, deep=.41)], [y1 - y0 - 5.9, y1 - y0 - 1.2])
    tiled(w, x0, y0, x1, y1, FLOOR)
    ceiling(w, x0, y0, x1, y1, True, .60, [105.15, 109.05, 112.95, 116.85])
    w.put(shut(3.0, 2.5, 1.35), 111, y1 + .20, FLOOR)

    w.section("passage")
    a0, b0, a1, b1 = PASSAGE
    south = [op(a1 - 116.85, 2.2, FLOOR, 2.5, 1.1), op(a1 - 111, 3.0, FLOOR, 2.5, 1.35, deep=.14), op(a1 - 105.15, 2.2, FLOOR, 2.5, 1.1), op(a1 - 124.4, 1.6, FLOOR, 2.5, .8, deep=.16)]
    inner(w, (a1, b0), (a0, b0), sorted(south, key=lambda o: o["x"]), [a1 - x for x in (128.6, 121.6, 119.0, 113.8, 108.2, 102.6)])
    w.put(shut(1.6, 2.5, .8), 124.4, b0 - .16, FLOOR)
    north = [op(x - a0, 2.70, FLOOR if i == 0 else .86, 2.5 if i == 0 else 1.94, 1.05, deep=court_y(x) - b1 + .03) for i, x in enumerate(court)]
    north = sorted([o for o in north if 1.4 < o["x"] < a1 - a0 - 1.4], key=lambda o: o["x"])
    xs = [o["x"] for o in north]
    inner(w, (a0, b1), (a1, b1), north, [(p + q) / 2 for p, q in zip(xs, xs[1:])] + [xs[0] - 1.86])
    inner(w, (a0, b0), (a0, b1), [op((b1 - b0) / 2, 1.6, FLOOR, 2.5, .8, deep=.16)], [.5, 3.6])
    with w.at(a0 - .16, (b0 + b1) / 2, 0, 90):
        w.put(shut(1.6, 2.5, .8), 0, 0, FLOOR)
    inner(w, (a1, b1), (a1, b0), [op((b1 - b0) / 2, 1.6, FLOOR, 2.5, .8, deep=.16)], [.5, 3.6])
    with w.at(a1 + .16, (b0 + b1) / 2, 0, -90):
        w.put(shut(1.6, 2.5, .8), 0, 0, FLOOR)
    tiled(w, a0, b0, a1, b1, FLOOR, .50)
    ceiling(w, a0, b0, a1, b1, False, .62)

    w.section("hall_rooms")
    for (p0, r0, p1, r1), west in ((READING, True), (ENQUIRY, False)):
        there = [op((r1 - DOOR_Y) if west else (DOOR_Y - r0), 1.6, FLOOR, 2.5, .8)]
        blank = []
        inner(w, (p1, r1), (p1, r0), there if west else blank, [])
        inner(w, (p0, r0), (p0, r1), blank if west else there, [])
        shutters = [op((p1 - p0) * t, 1.4, 1.0, 1.66, .7, deep=.12) for t in (.28, .72)]
        inner(w, (p1, r0), (p0, r0), shutters, [(p1 - p0) / 2])
        for o in shutters:
            with w.at(p1 - o["x"], r0 - .10, 0, 180):
                w.put(shut(1.4, 1.66, .7), 0, 0, 1.0)
        inner(w, (p0, r1), (p1, r1), [], [])
        for x, y in ((p0, r0), (p0, r1), (p1, r0), (p1, r1)):        # the corners are closed by a post: two walls that only touch let the sun through
            w.box((x - .07, y - .07, FLOOR), (x + .07, y + .07, TOP), CREAM, .02)
        for q, m in (((p0, r0, p1, r1), BLACK), ((p0 + .4, r0 + .4, p1 - .4, r1 - .4), OXIDE)):
            w.poly([(q[0], q[1], FLOOR + (.001 if m == OXIDE else 0)), (q[2], q[1], FLOOR + (.001 if m == OXIDE else 0)), (q[2], q[3], FLOOR + (.001 if m == OXIDE else 0)), (q[0], q[3], FLOOR + (.001 if m == OXIDE else 0))], m, (0, 1))
        ceiling(w, p0, r0, p1, r1, True)
    for x, yaw, ident in ((101.4, 90, "reading"), (120.6, -90, "enquiry")):
        with w.at(x, DOOR_Y, 0, yaw):
            w.put(make("hall_frame_160", lambda b: (frame(b, 1.6, 2.5), fan_head(b, 1.6, .8, 2.5))), 0, 0, FLOOR)
            door(w, f"door.lal_dighi.secretariat_{ident}", 0, 0, FLOOR, 1.44, 2.35, leaf_louvre(.72, 2.35))
    furnish(w, xs)


def furnish(w, windows):
    """What stands and hangs in the rooms, and their lamps."""
    w.section("hall")
    lights = lambda *a, **k: w.light(*a, **{**k, "group": "hall"})
    put_solid(w, desk(), 111, 6.15, 0, BOX(2.18, .5), 1.055, "desk")
    for x in (109.45, 112.55):
        w.put(desk_lamp(), x, 6.05, FLOOR + 1.055)
        lights("point", x, 6.05, FLOOR + 1.35, 500, 2600, reach=5)
    w.put(flowers(), 111, 6.0, FLOOR + 1.055)
    put_solid(w, chair(), 112.3, 7.25, 14, BOX(.24, .24), .9, "chair")
    pots = [(102.35, 1.95), (119.65, 1.95), (109.0, 1.75), (113.0, 1.75), (107.0, 7.75), (115.0, 7.75), (102.3, 7.7), (119.7, 7.7)]
    pots += [(x, 12.35) for x in ((windows[0] + windows[1]) / 2, (windows[2] + windows[3]) / 2)] + [(128.95, 12.3), (128.95, 9.4), (102.3, 12.3)]
    for i, (x, y) in enumerate(pots):
        put_solid(w, palm(), x, y, i * 67, disc(0, 0, .27), 1.0, "palm")
    for x, y, yaw in ((102.05, 2.95, 90), (102.05, 6.55, 90), (119.95, 2.95, -90), (119.95, 6.55, -90), (113.8, 9.18, 180), (108.2, 9.18, 180), (121.6, 9.18, 180)):
        put_solid(w, bench(), x, y, yaw, BOX(.86, .3, -.28, .32), .45, "bench")
        with w.at(x, y, 0, yaw):
            solid(w, BOX(.86, .3, .18, .34), FLOOR, FLOOR + .98, "bench_back")
    for x, y in ((105.15, 2.9), (111, 3.4), (116.85, 2.9), (106.8, 6.4), (115.2, 6.4)):
        w.put(ceiling_fan(), x, y, TOP - .02)
        lights("point", x, y, TOP - 1.2, 5200, 3000, reach=11)
    for x in (104.2, 108.6, 113.4, 118.2, 122.6, 126.8):
        w.put(ceiling_fan(), x, 10.85, TOP - .02)
        lights("point", x, 10.85, TOP - 1.2, 3600, 3000, reach=9)
    spots = [(101.6, 2.4, 90), (101.6, 7.1, 90), (120.4, 2.4, -90), (120.4, 7.1, -90), (108.2, 8.4, 0), (113.8, 8.4, 0), (119.0, 8.8, 180), (113.8, 8.8, 180), (108.2, 8.8, 180), (102.6, 8.8, 180), (121.6, 8.8, 180)]
    spots += [((p + q) / 2, 12.9, 0) for p, q in zip(windows, windows[1:])]
    for x, y, yaw in spots:
        with w.at(x, y, 0, yaw):
            w.put(lantern(), 0, -.12, 2.35)
            lights("point", 0, -.42, 2.35, 900, 2500, reach=5)
    for x in (104.6, 108.0):
        w.put(make("hall_board", board), x, 12.9, 1.85)
    put_solid(w, bench(), 106.3, 12.55, 0, BOX(.86, .3, -.28, .32), .45, "bench")
    # reading room
    for y in (4.6, 6.9):
        put_solid(w, table(), 97.3, y, 0, BOX(1.62, .52), .77, "table")
        for x in (96.4, 98.2):
            w.put(desk_lamp(), x, y, FLOOR + .765)
            lights("point", x, y, FLOOR + 1.1, 450, 2700, reach=4)
        for i in range(4):
            for s in (-1, 1):
                put_solid(w, chair(), 96.05 + i * .84, y + s * .74, 0 if s > 0 else 180, BOX(.23, .23), .9, "chair")
    for x in (95.45, 98.15):
        put_solid(w, shelves(), x, 8.53, 0, BOX(1.34, 0, -.40, .02), 2.5, "shelves")
    with w.at(94.02, 5.9, 0, 90):
        put_solid(w, shelves(), 0, 0, 0, BOX(1.34, 0, -.40, .02), 2.5, "shelves")
    for x in (95.9, 98.9):
        w.put(ceiling_fan(), x, 5.8, TOP - .02)
        lights("point", x, 5.8, TOP - 1.2, 4200, 3000, reach=9)
    for x0, y0, x1, y1, door_at in ((*READING, "east"), (*ENQUIRY, "west")):
        room = lambda t: lerp(x0, x1, t)
        for a, c, gaps in (((x1, y1), (x1, y0), [(y1 - DOOR_Y - 1.02, y1 - DOOR_Y + 1.02)] if door_at == "east" else []), ((x0, y0), (x0, y1), [(DOOR_Y - y0 - 1.02, DOOR_Y - y0 + 1.02)] if door_at == "west" else []),
                           ((x1, y0), (x0, y0), [((x1 - x0) * t - .88, (x1 - x0) * t + .88) for t in (.28, .72)]), ((x0, y1), (x1, y1), [])):
            dado(w, a, c, gaps)
        for i, t in enumerate((.20, .50, .80)):
            w.put(print_frame((0, 1, 2)[i]), room(t), y1 - .005, 3.02)
        far = x0 if door_at == "east" else x1
        for i, y in enumerate((4.35, 5.9, 7.45)):
            w.put(print_frame((3, 0, 1)[i]), far + (.005 if door_at == "east" else -.005), y, 3.02, 90 if door_at == "east" else -90)
        near = x1 if door_at == "east" else x0
        for y in (6.75, 7.9):
            w.put(print_frame(3 if y < 7 else 2), near - (.005 if door_at == "east" else -.005), y, 1.75, -90 if door_at == "east" else 90)
    # enquiry room: a counter across it, files behind, a bench for those who wait
    with w.at(124.35, 6.3):
        put_solid(w, make("hall_counter", counter), .55, 0, 0, BOX(2.15, .34), 1.06, "counter")
        for x in (-.9, 1.6):
            w.put(desk_lamp(), x, .05, FLOOR + 1.05)
            lights("point", x, .05, FLOOR + 1.4, 450, 2700, reach=4)
        for x in (-.5, 1.4):
            put_solid(w, chair(), x, .85, 0, BOX(.23, .23), .9, "chair")
    for x in (122.6, 125.35):
        put_solid(w, shelves(), x, 8.53, 0, BOX(1.34, 0, -.40, .02), 2.5, "shelves")
    put_solid(w, bench(), 124.35, 3.42, 180, BOX(.86, .3, -.28, .32), .45, "bench")
    for x in (122.7, 126.0):
        w.put(ceiling_fan(), x, 5.2, TOP - .02)
        lights("point", x, 5.2, TOP - 1.2, 4200, 3000, reach=9)


def counter(b):
    """A straight teak counter, 4.3 m, public side to -Y."""
    b.box((-2.10, -.28, 0), (2.10, .28, .10), "home_stone_black", .006)
    b.box((-2.12, -.30, .10), (2.12, .30, 1.0), TEAK, .010)
    b.box((-2.17, -.36, 1.0), (2.17, .34, 1.05), TEAK, .016)
    for i in range(6):
        x = -2.02 + i * .69
        b.box((x, -.322, .20), (x + .58, -.28, .88), TEAK, .018, ("+y",))
    b.sweep([(-2.12, -.30), (2.12, -.30)], [(.0, .94), (.012, .945), (.012, .965), (0, .97)], BRASS)


def entrance(w, ident, x, y, z, wd, h):
    """One of the two great doors: the fixed frame, and leaves that work. Boards behind the posts and round the arch close the wall beside the frame."""
    if "court" in ident:
        for s in (-1, 1):
            x0, x1 = sorted((s * (wd / 2 - .03), s * (wd / 2 + .13)))
            w.box((x + x0, y - .055, z), (x + x1, y + .055, z + h + .06), TEAK, .008)
        w.box((x - wd / 2 - .13, y - .055, z + h - .02), (x + wd / 2 + .13, y + .055, z + h + .10), TEAK, .008)
        o = op(x, wd, z + h, .02, .95 * wd / 2.55)
        w.prism(lib.rim(o, .15, foot=.0)[::-1], y - .05, y + .05, TEAK, [lib.rim(o, -.05, foot=.0)[::-1]], back=True)
    w.put(make(f"hall_frame_{int(wd * 100)}x{int(h * 100)}", lambda b: frame(b, wd, h)), x, y, z)
    door(w, ident, x, y, z, wd - .16, h - .15, leaf_panel(round(wd / 2 - .08, 3), round(h - .15, 3)))


def gates(w, y, wide=4.6, spring=2.9, rise=1.15):
    """Iron gates in the carriage way, a fixed fan over them. The stack stands in the frame of the passage: x across, z = 0 the paving."""
    if w.far:
        return
    from kit_landmark_mahakaran import grille
    with w.at(0, y, 0):
        for s in (-1, 1):
            a, c = sorted((s * wide / 2, s * (wide / 2 - .09)))
            w.box((a, -.05, .02), (c, .05, spring + .06), IRON, .006)
        w.box((-wide / 2, -.05, spring - .04), (wide / 2, .05, spring + .06), IRON, .006)
        w.put(grille(wide, .02, rise, .22, IRON, .012), 0, 0, spring + .02)
        door(w, "door.lal_dighi.secretariat_rear", 0, 0, .02, wide - .18, spring - .08, leaf_iron(round(wide / 2 - .09, 3), spring - .08), .05)
