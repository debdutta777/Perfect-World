"""Pieces that only the old secretariat needs: pilaster heads, carved rings and strips, grilles, lions, roof cresting, slate roofs, gables.

Shapes follow Docs/Kolkata/MAHAKARAN_STUDY.md. Same rules as kit_landmark_parts.py: a function returns the name of a piece and registers its
builder once; wall pieces have their front to -Y. Functions that take a Work draw straight into it.
"""
import math

import numpy as np

import kit_landmark_sculpt as carved
from kit_landmark_lib import PI, lerp, make, op, rim
from kit_landmark_parts import IRON_WHITE, RED, TRIM, bar, cm, spiral

SLATE, SEA, LEAD, WOOD = "landmark_slate", "landmark_iron_sea", "renew_zinc", "renew_paint_white"


# ------------------------------------------------------------ leafy heads and carved cream work
def flatcap(wd, h, ahead=.16):
    """The leafy head of a flat pilaster, wd wide and h high: two rows of leaves, corner scrolls, a moulded slab."""
    def near(b):
        a = ahead
        b.box((-wd / 2, -a, 0), (wd / 2, .02, h * .88), TRIM, .01, ("+y",))
        b.box((-wd / 2 - .04, -a - .05, -.01), (wd / 2 + .04, .02, h * .07), TRIM, .015, ("+y",))
        low = max(2, round(wd / (h * .34)))
        fine = 1.0 if h > .7 else .7
        for row, (n, z, size) in enumerate(((low, .06, .50), (max(1, low - 1), .14, .72))):
            step = wd / low
            for i in range(n):
                x = (i - (n - 1) / 2) * step
                with b.at(0, -a, 0):
                    carved.flat_leaf(b, x, z * h, PI / 2, size * h, TRIM, h * (.20 if row == 0 else .15), fine)
        for s in (-1, 1):
            with b.at(s * (wd / 2 - .02 * h), -a - .03 * h, 0):
                r = .17 * h
                b.tube([(s * -.20 * h, .02, h * .42), (s * -.10 * h, -.02 * h, h * .62)] + [(s * (p - .02 * h), -.10 * h, q + h * .74) for p, q in spiral(0, 0, r, r * .2, PI * .8, -1.35, 16)], [.030 * h] * 2 + [lerp(.045, .022, i / 16) * h for i in range(17)], TRIM, 6)
                for y in (-.02 * h,):                            # the scroll seen from the side
                    b.lathe([(.001, h * .66), (.055 * h, h * .69), (.055 * h, h * .79), (.001, h * .82)], TRIM, 8)
        carved.rosette(b, 0, h * .90, h * .10, TRIM, a + .09 * h, 6)
        b.box((-wd / 2 - .10 * h, -a - .12 * h, h * .86), (wd / 2 + .10 * h, .02, h * .93), TRIM, .012, ("+y",))
        b.box((-wd / 2 - .15 * h, -a - .17 * h, h * .93), (wd / 2 + .15 * h, .02, h), TRIM, .012, ("+y",))
    return make(f"flatcap_{cm(wd, h, ahead)}", near)


def pier(b, x, wd, z0, z1, ahead=.14, cap=.6, foot=.35, mat=RED, y=0.0, sunk=False):
    """A pilaster with a cream moulded foot and a leafy head. sunk: a panel is let into its face."""
    f = lambda grow, a, c: b.box((x - wd / 2 - grow, y - ahead - grow, a), (x + wd / 2 + grow, y + .02, c), TRIM, .02, ("+y",))
    if foot:
        f(.09, z0, z0 + foot * .5)
        f(.05, z0 + foot * .5, z0 + foot * .8)
        f(.02, z0 + foot * .8, z0 + foot)
    b.box((x - wd / 2, y - ahead, z0 + foot), (x + wd / 2, y + .02, z1 - cap + .01), mat, .015, ("+y",))
    if sunk:
        a, c, e = wd / 2 - .14, z0 + foot + .16, z1 - cap - .14
        for lo, hi in (((-a, c), (a, c + .05)), ((-a, e - .05), (a, e)), ((-a, c + .05), (-a + .05, e - .05)), ((a - .05, c + .05), (a, e - .05))):
            b.box((x + lo[0], y - ahead - .035, lo[1]), (x + hi[0], y - ahead + .01, hi[1]), mat, .01, ("+y",))
    if cap:
        b.put(flatcap(wd, cap, ahead), x, y, z1 - cap)


def leafring(r, wd, ahead=.10):
    """A half-round band of leaf scroll over an arch of radius r; origin at the centre of the arch."""
    def near(b):
        n = 40
        rows = []
        for q, a in ((r, .0), (r, ahead * .5), (r + .03, ahead * .7), (r + wd - .03, ahead * .7), (r + wd, ahead * .5), (r + wd, 0)):
            rows.append([(-q * math.cos(PI * i / n), -a, q * math.sin(PI * i / n)) for i in range(n + 1)])
        b.grid(rows, TRIM, [r * PI * i / n for i in range(n + 1)], [0, .05, .08, .08 + wd, .11 + wd, .16 + wd])
        k = max(8, round(PI * (r + wd / 2) / (wd * .72)))
        for i in range(k):
            t = PI * (i + .5) / k
            x, z = -(r + wd / 2) * math.cos(t), (r + wd / 2) * math.sin(t)
            tang = PI / 2 - t if t < PI / 2 else PI / 2 - t
            with b.at(0, -ahead * .7, 0):
                side = 1 if i % 2 else -1
                carved.flat_leaf(b, x - .3 * wd * math.cos(tang), z - .3 * wd * math.sin(tang), tang + side * .55, wd * .80, TRIM, .07, .7, bend=-side * .9)
                carved.rosette(b, x + side * wd * .22 * -math.sin(tang), z + side * wd * .22 * math.cos(tang), wd * .17, TRIM, .05, 5)
    return make(f"leafring_{cm(r, wd)}", near)


def strip(L=1.25, h=.30):
    """One length of the carved cream band between two storeys: a running scroll. Set side by side."""
    def near(b):
        b.box((-L / 2, -.045, 0), (L / 2, .02, h), TRIM, 0, ("+y",))
        for z in (0, h - .035):
            b.box((-L / 2, -.075, z), (L / 2, .0, z + .035), TRIM, 0, ("+y",))
        n = round(L / (h * 1.04))
        for i in range(n):
            x, s = -L / 2 + (i + .5) * L / n, 1 if i % 2 else -1
            with b.at(0, -.04, h / 2):
                b.tube([(x + p, 0, q) for p, q in spiral(0, 0, h * .30, h * .05, PI * (0 if s > 0 else 1), s * 1.1, 12)], [h * .13 - h * .06 * i / 12 for i in range(13)], TRIM, 5)
                b.prism([(x - L / n * .5 + a * h, c * h * -s) for a, c in ((-.10, .30), (.02, .05), (.10, -.30), (.16, -.02), (.06, .20))][::1 if s < 0 else -1], -.05, .0, TRIM)
    return make(f"strip_{cm(L, h)}", near)


def strips(b, x0, x1, z, h=.30, y=0.0):
    n = max(1, round((x1 - x0) / 1.25))
    s = (x1 - x0) / n
    for i in range(n):
        b.put(strip(1.25, h), x0 + (i + .5) * s, y, z, scale=(s / 1.25, 1, 1))


def boss(r=.26):
    """A plain round medallion in a moulded ring."""
    return make(f"boss_{cm(r)}", lambda b: _boss(b, r))


def _boss(b, r):
    ring = lambda q, y: [(q * math.cos(2 * PI * i / 28), y, q * math.sin(2 * PI * i / 28)) for i in range(28)]
    b.grid([ring(k * r, -y) for k, y in ((1, 0), (1, .07), (.92, .10), (.80, .10), (.74, .05), (.45, .06), (.30, .11), (.001, .13))], TRIM, [i * .05 for i in range(29)], [i * .06 for i in range(8)], True)


def bigbracket(w=.42, h=1.05, d=.75):
    """The carved console under a loggia."""
    def near(b):
        side = [(0, 0), (-.16 * d, .03 * h), (-.24 * d, .14 * h), (-.20 * d, .24 * h), (-.34 * d, .34 * h), (-.60 * d, .46 * h), (-.86 * d, .56 * h), (-.98 * d, .68 * h), (-.96 * d, .80 * h), (-.88 * d, .86 * h), (-.88 * d, h), (0, h)]
        with b.at(yaw=90):
            b.prism(side[::-1], -w / 2, w / 2, TRIM, back=True)
        for s in (-1, 1):
            with b.at(s * (w / 2 + .012), 0, 0, 90):
                b.tube([(p - .74 * d, 0, q + .70 * h) for p, q in spiral(0, 0, .16 * h, .03 * h, -.4, 1.3, 16)], .024, TRIM, 6)
        with b.at(0, -.42 * d, 0):
            carved.flat_leaf(b, 0, .30 * h, PI / 2, .46 * h, TRIM, .34 * d, .9)
        b.box((-w * .62, -d * .98, h), (w * .62, 0, h * 1.10), TRIM, .012, ("+y",))
    return make(f"bigbracket_{cm(w, h, d)}", near)


# ------------------------------------------------------------ iron and joinery
def grille(w, h, rise=0.0, step=.30, mat=WOOD, t=.02):
    """A white grid filling an opening, arch included; origin at its bottom centre."""
    def near(b):
        a = w / 2
        top = lambda x: h + (rise * math.sqrt(max(0, 1 - (x / a) ** 2)) if rise else 0)
        n = max(2, round(w / step))
        for i in range(1, n):
            x = -a + i * w / n
            b.box((x - t, -.03, 0), (x + t, .02, top(x)), mat, 0, ("+y",))
        m = max(2, round((h + rise) / step))
        for j in range(1, m):
            z = j * (h + rise) / m
            q = a if z <= h or not rise else a * math.sqrt(max(0, 1 - ((z - h) / rise) ** 2))
            if q > .08:
                b.box((-q, -.045, z - t), (q, -.01, z + t), mat, 0, ("+y",))
        o = op(0, w, 0, h, rise)
        b.prism(rim(o)[::-1], -.05, .03, mat, [rim(o, -.07, foot=-.07)[::-1]])
    return make(f"grille_{cm(w, h, rise)}_{mat.split('_')[-1]}", near)


def pierced(w, h):
    """A cut screen under a window, white."""
    def near(b):
        holes, n, m = [], max(2, round(w / .16)), max(2, round(h / .16))
        for i in range(n):
            for j in range(m):
                x, z = -w / 2 + (i + .5) * w / n, (j + .5) * h / m
                q = .055 if (i + j) % 2 else .038
                holes.append([(x + q * math.cos(PI / 4 * k + PI / 8), z + q * math.sin(PI / 4 * k + PI / 8)) for k in range(8)])
        b.prism([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], -.03, .03, WOOD, holes)
        b.poly([(-w / 2, .1, 0), (w / 2, .1, 0), (w / 2, .1, h), (-w / 2, .1, h)], "landmark_room")
    return make(f"pierced_{cm(w, h)}", near)


def cresting(L=1.95, h=1.5):
    """Wrought scrollwork along the edge of a slate roof, sea green, with spear points."""
    def near(b):
        for z, t in ((.04, .022), (h * .72, .016)):
            b.box((-L / 2, -t, z), (L / 2, t, z + t * 2), SEA, 0)
        n = 3
        s = L / n
        for i in range(n):
            x = -L / 2 + i * s
            b.box((x - .014, -.014, 0), (x + .014, .014, h * .90), SEA, 0)
            with b.at(x, 0, h * .88):
                b.lathe([(.014, 0), (.045, .05), (.02, .10), (.035, .14), (.001, .30)], SEA, 6)
            for q in (-1, 1):
                b.tube([(x, 0, h * .80), (x + q * .06, 0, h * .84), (x + q * .11, 0, h * .81), (x + q * .09, 0, h * .77)], .011, SEA, 4)
            c = x + s / 2
            for q in (-1, 1):
                b.tube([(c + q * (p + s * .22), 0, z + h * .26) for p, z in spiral(0, 0, s * .22, .03, PI * (0 if q > 0 else 1) + PI, q * 1.4, 14)], .012, SEA, 4)
                b.tube([(c + q * (p + s * .20), 0, z + h * .54) for p, z in spiral(0, 0, s * .17, .02, PI * (0 if q > 0 else 1) + PI, -q * 1.3, 12)], .011, SEA, 4)
            b.tube([(c, 0, .06), (c, 0, h * .98)], .010, SEA, 4)
            with b.at(c, 0, h * .96):
                b.lathe([(.010, 0), (.03, .03), (.001, .16)], SEA, 6)
    return make(f"cresting_{cm(L, h)}", near)


# ------------------------------------------------------------ the lions beside the gables
def lion(side, h=1.55):
    """A resting lion, head up, forepaws over the edge. side -1 looks to the left end of the front, 1 to the right."""
    def field():
        f = carved.Field((-1.05, -.55, -.02), (1.25, .55, 1.42), .016)
        f.join(np.maximum(np.maximum(np.abs(f.x - .12) - .98, np.abs(f.y) - .36), np.abs(f.z - .04) - .05), .02)
        f.ball((.45, 0, .40), (.62, .29, .27), .06)
        f.ball((-.18, 0, .52), (.34, .30, .36), .10)
        for s in (-1, 1):
            f.ball((.78, s * .24, .30), (.30, .15, .25), .05)                       # haunch
            f.limb((.86, s * .30, .14), (.42, s * .34, .12), .075, .07, .03)
            f.ball((.36, s * .34, .11), (.11, .075, .07), .02)
            f.limb((-.30, s * .19, .42), (-.42, s * .20, .16), .12, .09, .05)
            f.limb((-.42, s * .20, .14), (-.86, s * .20, .13), .085, .075, .03)     # foreleg
            f.ball((-.92, s * .20, .12), (.12, .095, .075), .02)
            for k in range(3):
                f.ball((-1.0, s * .20 + (k - 1) * .055, .10), (.045, .026, .05), .008)
        f.ball((-.36, 0, .98), (.20, .175, .20), .04)                               # head
        f.ball((-.52, 0, .92), (.13, .105, .095), .03)
        f.limb((-.42, 0, 1.03), (-.60, 0, .97), .045, .05, .02)
        f.ball((-.63, 0, .965), (.035, .05, .03), .01)
        f.ball((-.55, 0, .84), (.075, .075, .04), .02)                              # chin
        for s in (-1, 1):
            f.cut(np.sqrt((f.x + .505) ** 2 + (f.y - s * .085) ** 2 + (f.z - 1.03) ** 2) - .022, .012)
            f.ball((-.30, s * .15, 1.14), (.045, .035, .055), .015)
        rng = np.random.default_rng(3)                                              # the mane, in locks
        for ring, (n, r, z0, l) in enumerate(((11, .20, 1.02, .22), (13, .25, .92, .30), (15, .29, .76, .34), (13, .28, .58, .30))):
            for k in range(n):
                t = -2.5 + 5.0 * k / (n - 1)
                x, y = -.26 + r * -math.cos(t) * .62 + ring * .015, r * math.sin(t)
                if abs(t) < .7 and ring < 2:
                    continue
                w = float(rng.uniform(-.03, .03))
                f.limb((x, y, z0 + .10 * math.cos(t * .5) + w), (x - .05, y * 1.12, z0 - l + w), .050, .022, .012)
        f.limb((1.05, .1, .16), (.72, .40, .10), .035, .045, .02)                   # tail
        f.ball((.66, .42, .10), (.08, .05, .05), .02)
        return f

    def near(b):
        k = h / 1.3
        with b.at(scale=(k * -side, k, k)):
            carved.carve(b, field(), TRIM)
    return make(f"carved_lion_{'w' if side < 0 else 'e'}", near)


# ------------------------------------------------------------ roofs and gables, drawn into the Work
def slate(w, x0, x1, y0, y1, z0, steps, sides="wesn"):
    """A slate roof over a rectangle. steps: [(inset, height over z0)], inset one number or (sides, front, back); returns the rectangle of its deck and the deck's height."""
    ring = lambda i: [(x0 + i[0], y0 + i[1]), (x1 - i[0], y0 + i[1]), (x1 - i[0], y1 - i[2]), (x0 + i[0], y1 - i[2])]
    names = "senw"
    last = ((0.0,) * 3, 0.0)
    steps = [(i if isinstance(i, tuple) else (i,) * 3, z) for i, z in steps]
    v = [0.0] * 4
    for i, z in steps:
        a, b = ring(last[0]), ring(i)
        for k in range(4):
            if names[k] not in sides:
                continue
            p, q, r, s = a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]
            axis = 0 if k % 2 == 0 else 1
            m = (1, 0, 2, 0)[k]
            v0, v[k] = v[k], v[k] + math.hypot(i[m] - last[0][m], z - last[1])
            w.add([(*p, z0 + last[1]), (*q, z0 + last[1]), (*r, z0 + z), (*s, z0 + z)], [(0, 1, 2, 3)], SLATE,
                  [[(abs(p[axis]), v0), (abs(q[axis]), v0), (abs(r[axis]), v[k]), (abs(s[axis]), v[k])]])
        for k in range(4):                                         # lead over the hips
            w.tube([(*a[k], z0 + last[1] + .02), (*b[k], z0 + z + .02)], .075, LEAD, 6)
        last = (i, z)
    return ring(last[0]), z0 + last[1]


def crown(w, ring, z, back=True):
    """The flat top of a slate roof: scalloped edge, red kerb, lead flat, cresting on every side."""
    w.sweep(ring, [(-.10, z - .30), (.03, z - .30), (.10, z - .22), (.10, z - .12), (-.05, z - .12)], TRIM, True)
    n_out = lambda a, b: math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    drop = make("roof_scallop", lambda b: b.prism([(-.15, 0), (-.13, -.10), (0, -.17), (.13, -.10), (.15, 0)], -.02, .02, TRIM, back=True))
    w.sweep(ring, [(.04, z - .12), (.20, z - .08), (.20, z + .06), (.12, z + .10), (.12, z + .30), (-.12, z + .30), (-.12, z + .02)], RED, True)
    w.poly([(x, y, z + .03) for x, y in ring], LEAD, (0, 1))
    for a, b in zip(ring, ring[1:] + ring[:1]):
        L, yaw = math.dist(a, b), n_out(a, b)
        n = max(1, round(L / 1.95))
        for i in range(n):
            t = (i + .5) / n
            w.put(cresting(), lerp(a[0], b[0], t), lerp(a[1], b[1], t), z + .30, yaw, scale=(L / n / 1.95, 1, 1))
        m = round(L / .32)
        for i in range(m):
            t = (i + .5) / m
            with w.at(lerp(a[0], b[0], t), lerp(a[1], b[1], t), z - .28, yaw):
                w.put(drop, 0, -.10, 0)
    for x, y in ring:
        w.put(make("roof_finial", lambda b: b.lathe([(.05, 0), (.03, .3), (.03, 1.5), (.09, 1.56), (.03, 1.64), (.06, 1.8), (.12, 1.9), (.03, 2.05), (.001, 2.4)], SEA, 10)), x, y, z + .28)


def halfround(w, x, z, y, r=1.62):
    """A half-round gable on a parapet: red field, cream rim, a ring with sunk dots over a blind arch. z: its springing."""
    disc = lambda q, n=30: [(x + q * math.cos(PI * i / n), z + q * math.sin(PI * i / n)) for i in range(n + 1)]
    w.prism([(x - r + .05, z - 1.1), (x + r - .05, z - 1.1)] + disc(r - .05), y, y + .5, RED, back=True)

    def ring(a, b, y0, y1, mat=TRIM):
        w.prism(disc(b) + disc(a)[::-1], y0, y1, mat, back=True)
    ring(r - .34, r - .10, y - .12, y + .5)
    ring(r - .12, r + .03, y - .22, y + .6)
    ring(r * .64, r * .70, y - .10, y + .02)
    ring(r * .46, r * .63, y - .06, y + .02)
    ring(r * .40, r * .47, y - .11, y + .02)
    for i in range(11):
        t = PI * (i + .5) / 11
        with w.at(x + r * .545 * math.cos(t), y - .06, z + r * .545 * math.sin(t)):
            w.put(make("sunk_dot", lambda b: b.prism([(.05 * math.cos(PI / 4 * k), .05 * math.sin(PI / 4 * k)) for k in range(8)], -.012, .02, "landmark_room")))
    w.prism([(x - r * .40, z - .02), (x + r * .40, z - .02)] + disc(r * .40), y - .015, y + .01, RED)
    w.prism([(x - .10, z + r * .38), (x + .10, z + r * .38), (x + .17, z + r + .05), (x - .17, z + r + .05)], y - .26, y + .02, TRIM)
    for s in (-1, 1):
        w.box((x + s * r * .72 - .36, y - .16, z - .13), (x + s * r * .72 + .36, y + .02, z + .02), TRIM, .02, ("+y",))


def shell(w, x, z, y, r=.50, tall=.75):
    """A small shell on a red block with a cream panel, standing on the parapet; z is the top of the block."""
    w.box((x - r - .06, y - .10, z - tall), (x + r + .06, y + .45, z), RED, .02)
    w.box((x - r * .62, y - .13, z - tall + .14), (x + r * .62, y - .08, z - .12), TRIM, .012, ("+y",))
    w.box((x - r - .14, y - .18, z), (x + r + .14, y + .52, z + .12), TRIM, .02)

    def near(b):
        n = 26
        wave = lambda t: 1 - .06 * abs(math.sin(t * 9))
        front = [(r * wave(PI * i / n) * math.cos(PI * i / n), r * wave(PI * i / n) * math.sin(PI * i / n)) for i in range(n + 1)]
        b.prism(front, -.06, .36, TRIM, back=True)
        for k in range(9):
            t = PI * (k + .5) / 9
            b.tube([(.12 * r * math.cos(t), -.08, .12 * r * math.sin(t) + .02), (.55 * r * math.cos(t), -.13, .55 * r * math.sin(t)), (.93 * r * math.cos(t), -.07, .93 * r * math.sin(t))], [.02, .05 * r / .5, .055 * r / .5], TRIM, 6)
        b.tube([(r * 1.02 * math.cos(PI * i / 18), -.05, r * 1.02 * math.sin(PI * i / 18)) for i in range(19)], .035, TRIM, 6)
        with b.at(m=None, y=-.08, z=.03):
            b.lathe([(.001, -.09), (.09, -.04), (.10, .02), (.06, .09), (.001, .11)], TRIM, 10)
    w.put(make(f"shell_{cm(r)}", near), x, y, z + .12)


def gable(w, x0, x1, z, rise, y, out=.78, depth=1.4, field=RED):
    """A low gable of painted brick on a cornice: moulded slopes with dentils and brackets. z: top of the cornice; y: the wall under it."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    w.prism([(x0, z), (x1, z), (mid, z + rise)], y, y + depth, field, back=True)
    ang = math.atan2(rise, half)
    c = math.cos(ang)
    for t0, t1, a in ((-.62, -.46, .10), (-.46, -.30, .20), (-.12, .10, out), (.10, .22, out * .92), (.22, .34, out * 1.08)):
        for s in (-1, 1):
            q = (t0 + t1) / 2 / c
            p0, p1 = (mid + s * (half + out * .55), z - out * .55 * rise / half + q + .30), (mid, z + rise + q + .30)
            p0, p1 = (p0, p1) if s < 0 else (p1, p0)
            bar(w, p0, p1, (t1 - t0) / 2, y - a, y + depth, TRIM)
    from kit_landmark_parts import modillion
    n = int(half / .62)
    for s in (-1, 1):
        for i in range(n):
            t = (i + .5) / n
            x, zz = lerp(mid, mid + s * half, t), lerp(z + rise, z, t)
            w.box((x - .11, y - out * .82, zz - .16), (x + .11, y + .0, zz + .16), TRIM, .02, ("+y",))
            w.box((x - .13, y - out * .90, zz + .10), (x + .13, y + .0, zz + .20), TRIM, .012, ("+y",))
        k = int(half / .19)
        for i in range(k):
            t = (i + .5) / k
            x, zz = lerp(mid, mid + s * half, t), lerp(z + rise, z, t)
            w.box((x - .05, y - .22, zz - .34), (x + .05, y - .10, zz - .20), TRIM, 0, ("+y",))
