"""Carved work of the landmarks: draped figures, acanthus leaves, a Corinthian capital, scroll relief. See kit_landmark_lib.py.

Figures are modelled as distance fields (limbs, robe, folds), joined softly and turned into one closed mesh by OpenVDB, which Blender's
Python carries. They are plain allegories with one tool each: nobody is portrayed, no emblem, no letters. Front to -Y, foot at z = 0.
Everything is written into a Mesh, so kit_landmark_parts.make() can instance it like any other piece.
"""
import math
from contextlib import contextmanager

import numpy as np

from kit_landmark_lib import PI, lerp, make

TRIM = "landmark_dressing"


# ------------------------------------------------------------ distance fields
class Field:
    """A sampled distance field on a box. Shapes are joined softly, k metres wide."""

    def __init__(self, lo, hi, step):
        self.lo, self.step = np.array(lo, np.float32), step
        n = [int(math.ceil((b - a) / step)) + 1 for a, b in zip(lo, hi)]
        self.x, self.y, self.z = np.meshgrid(*[np.arange(c, dtype=np.float32) * step + a for c, a in zip(n, lo)], indexing="ij")
        self.d = np.full(n, 9.0, np.float32)

    def join(self, d, k=.03):
        h = np.clip(.5 + .5 * (self.d - d) / k, 0, 1)
        self.d = self.d + (d - self.d) * h - k * h * (1 - h)

    @contextmanager
    def near(self, lo, hi):
        """Work only on the part of the box a small shape can touch; far away the field stays large. Many times faster."""
        cut = tuple(slice(max(0, int((a - o) / self.step)), max(1, int((b - o) / self.step) + 2)) for a, b, o in zip(lo, hi, self.lo))
        keep = self.x, self.y, self.z, self.d
        self.x, self.y, self.z, self.d = (q[cut] for q in keep)
        try:
            yield
        finally:
            keep[3][cut] = self.d
            self.x, self.y, self.z, self.d = keep

    def ball(self, c, r, k=.03, turn=0.0):
        """An ellipsoid; r is one radius or three."""
        r = (r,) * 3 if isinstance(r, (int, float)) else r
        m = max(r) + 3 * k + .02
        with self.near([q - m for q in c], [q + m for q in c]):
            self._ball(c, r, k, turn)

    def _ball(self, c, r, k, turn):
        x, y, z = self.x - c[0], self.y - c[1], self.z - c[2]
        if turn:
            s, q = math.sin(turn), math.cos(turn)
            x, z = x * q + z * s, -x * s + z * q
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
        self.join(k0 * (k0 - 1) / np.maximum(k1, 1e-5), k)

    def limb(self, a, b, r0, r1, k=.03, folds=0.0, count=5):
        """A tapering limb; folds: depth of the cloth's ridges round it."""
        m = max(r0, r1) + abs(folds) + 3 * k + .02
        with self.near([min(p, q) - m for p, q in zip(a, b)], [max(p, q) + m for p, q in zip(a, b)]):
            self._limb(a, b, r0, r1, k, folds, count)

    def _limb(self, a, b, r0, r1, k, folds, count):
        a, b = np.array(a, np.float32), np.array(b, np.float32)
        v = b - a
        px, py, pz = self.x - a[0], self.y - a[1], self.z - a[2]
        t = np.clip((px * v[0] + py * v[1] + pz * v[2]) / float(v @ v), 0, 1)
        d = np.sqrt((px - v[0] * t) ** 2 + (py - v[1] * t) ** 2 + (pz - v[2] * t) ** 2)
        r = r0 + (r1 - r0) * t
        if folds:
            r = r + folds * (np.abs(np.sin(t * PI * count + 1.7 * np.arctan2(py, px))) - .5)
        self.join(d - r, k)

    def robe(self, rows, folds=16, deep=.035, k=.03, lean=0.0, top=None, phase=0.0):
        """A hanging robe through rows (z, half width, half depth, x, y): folds that run down, deeper towards the hem."""
        rows = np.array(sorted(rows), np.float32)
        z = np.clip(self.z, rows[0, 0], rows[-1, 0])
        w, d, cx, cy = (np.interp(z, rows[:, 0], rows[:, i]).astype(np.float32) for i in (1, 2, 3, 4))
        x, y = self.x - cx, self.y - cy
        a = np.arctan2(y / d, x / w)
        q = np.sqrt((x / w) ** 2 + (y / d) ** 2)
        down = np.clip((rows[-1, 0] - self.z) / (rows[-1, 0] - rows[0, 0]), 0, 1)
        wave = a * folds + 2.2 * np.sin(a * 3 + phase) + lean * self.z + .6 * np.sin(self.z * 4 + a * 2)
        ridge = 1 - np.abs(np.sin(wave * .5)) ** .8
        side = (q - 1) * np.minimum(w, d) * .86 + deep * ridge * (.12 + .88 * down ** .8)
        self.join(np.maximum(side, np.maximum(rows[0, 0] - self.z, self.z - rows[-1, 0])), k)

    def cloth(self, a, b, r, k=.012, n=5, spread=.05, sag=.0, bulge=(0, -1, 0)):
        """A bundle of n round folds from a to b, the gathered edge of a mantle."""
        a, b, o = (np.array(v, np.float32) for v in (a, b, bulge))
        side = np.cross(b - a, o)
        side = side / max(1e-6, float(np.linalg.norm(side)))
        for i in range(n):
            t = (i / max(1, n - 1) - .5) * 2
            p = [a + (b - a) * u + side * spread * t * (1 + .35 * math.sin(u * 5 + i)) + o * sag * math.sin(PI * u) - np.array((0, 0, 1)) * abs(sag) * .35 * math.sin(PI * u) for u in [j / 8 for j in range(9)]]
            for u, v in zip(p, p[1:]):
                self.limb(u, v, r, r * .92, k)

    def cut(self, d, k=.01):
        self.d = -self.d
        self.join(d, k)
        self.d = -self.d

    def mesh(self):
        import openvdb
        grid = openvdb.FloatGrid(9.0)
        grid.copyFromArray(np.clip(self.d, -9, 9))
        pts, tri, quad = grid.convertToPolygons(isovalue=0.0, adaptivity=.12)
        pts = np.asarray(pts, np.float64) * self.step + self.lo
        faces = [tuple(int(i) for i in f) for f in tri] + [tuple(int(i) for i in f) for f in quad]
        a, b, c = (pts[[f[i] for f in faces]] for i in (0, 1, 2))
        if float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) < 0:
            faces = [f[::-1] for f in faces]
        return [tuple(p) for p in pts.tolist()], faces


def carve(b, field, mat):
    """The field as a mesh in b, with a box UV in metres."""
    pts, faces = field.mesh()
    uvs = []
    for f in faces:
        p, q, r = (np.array(pts[f[i]]) for i in (0, 1, 2))
        axis = int(np.argmax(np.abs(np.cross(q - p, r - p))))
        u, v = [i for i in range(3) if i != axis]
        uvs.append([(pts[i][u], pts[i][v]) for i in f])
    b.add(pts, faces, mat, uvs)


# ------------------------------------------------------------ the figures
def head(f, c, turn=0.0, hair="bun", s=1.0):
    """c: middle of the skull. A calm face without a likeness; hair: bun, short, veil."""
    x, y, z = c
    f.ball((x, y, z + .02 * s), (.088 * s, .105 * s, .120 * s), .03)
    f.ball((x, y - .035 * s, z - .055 * s), (.066 * s, .078 * s, .082 * s), .03)          # jaw
    f.limb((x, y - .106 * s, z + .012 * s), (x, y - .128 * s, z - .030 * s), .011 * s, .016 * s, .014)      # nose
    f.limb((x - .045 * s, y - .098 * s, z + .026 * s), (x + .045 * s, y - .098 * s, z + .026 * s), .012 * s, .012 * s, .016)   # brow
    f.limb((x - .022 * s, y - .106 * s, z - .062 * s), (x + .022 * s, y - .106 * s, z - .062 * s), .009 * s, .009 * s, .010)   # mouth
    for q in (-1, 1):
        f.cut(np.sqrt((f.x - x - q * .034 * s) ** 2 + (f.y - y + .118 * s) ** 2 + (f.z - z - .004 * s) ** 2) - .016 * s, .014)
    f.limb((x, y + .015 * s, z - .10 * s), (x, y + .03 * s, z - .22 * s), .055 * s, .066 * s, .03)
    if hair == "bun":
        for i in range(5):
            a = (i - 2) * .5
            f.limb((x + .080 * s * math.sin(a), y - .055 * s * math.cos(a), z + (.105 - .02 * abs(i - 2)) * s), (x + .05 * s * math.sin(a), y + .10 * s, z + .06 * s), .026 * s, .034 * s, .018)
        f.ball((x, y + .02 * s, z + .075 * s), (.090 * s, .10 * s, .082 * s), .02)
        f.ball((x, y + .135 * s, z + .075 * s), .056 * s, .02)
    elif hair == "short":
        for i in range(9):
            a = i * 2.4
            f.ball((x + .062 * s * math.cos(a), y + .025 * s + .070 * s * math.sin(a), z + (.098 - .012 * (i % 3)) * s), .036 * s, .014)
        f.ball((x, y + .02 * s, z + .085 * s), (.080 * s, .090 * s, .072 * s), .02)
    else:                                                      # a veil over the hair, down to the shoulders
        f.ball((x, y + .03 * s, z + .035 * s), (.112 * s, .118 * s, .128 * s), .02)
        f.limb((x - .07 * s, y + .06 * s, z), (x - .13 * s, y + .06 * s, z - .30 * s), .05 * s, .075 * s, .03, .012, 4)
        f.limb((x + .07 * s, y + .06 * s, z), (x + .13 * s, y + .06 * s, z - .30 * s), .05 * s, .075 * s, .03, .012, 4)
        f.limb((x, y + .10 * s, z), (x, y + .13 * s, z - .32 * s), .09 * s, .12 * s, .03, .012, 4)


def arm(f, shoulder, elbow, hand, bare=True):
    f.limb(shoulder, lerp3(shoulder, elbow, .55), .066, .066, .03, .014, 3)               # sleeve
    f.limb(shoulder, elbow, .062, .050, .02)
    f.limb(elbow, hand, .050, .034, .02)
    v = np.array(hand, float) - np.array(elbow, float)
    v /= max(1e-6, np.linalg.norm(v))
    f.ball(tuple(np.array(hand) + v * .035), (.038, .036, .044), .014)
    for i in range(4):
        side = np.cross(v, (0, 1, .3))
        p = np.array(hand) + v * .055 + side * (i - 1.5) * .018
        f.limb(tuple(p), tuple(p + v * .055 + np.array((0, -.012, 0))), .010, .008, .006)


def lerp3(a, b, t):
    return tuple(lerp(p, q, t) for p, q in zip(a, b))


def standing(who):
    """Contrapposto, 2.05 m of field for a figure of 1.85 m; the caller scales it."""
    f = Field((-.95, -.62, -.02), (.95, .55, 2.75), .0125)
    knee = 1 if who in ("guide", "weaver") else -1
    f.robe([(0, .29, .25, 0, .02), (.10, .275, .235, 0, .02), (.55, .225, .19, 0, 0), (.95, .19, .155, 0, 0), (1.14, .140, .115, 0, 0)], 15, .055, .02, 1.2, phase=len(who))
    f.limb((knee * .09, -.02, .98), (knee * .12, -.17, .55), .115, .095, .08)            # the free leg presses through the cloth
    f.limb((knee * .12, -.17, .55), (knee * .13, -.10, .06), .092, .085, .08)
    for s, y in ((knee, -.24), (-knee, -.20)):
        f.ball((s * .12, y, .035), (.055, .11, .045), .02)                              # feet
    f.robe([(1.04, .150, .125, 0, 0), (1.14, .138, .110, 0, 0), (1.36, .165, .122, 0, 0), (1.50, .150, .105, 0, .005)], 13, .018, .03, 4.0)
    for s in (-1, 1):
        f.ball((s * .075, -.10, 1.345), (.075, .062, .068), .035)
        f.ball((s * .165, .005, 1.475), (.075, .070, .068), .05)
    f.cloth((-.14, -.09, 1.10), (.14, -.09, 1.10), .013, .006, 3, .020, .06)               # girdle
    f.cloth((knee * -.15, .08, 1.52), (knee * -.13, -.10, 1.44), .021, .006, 6, .066, .02)      # the mantle: over a shoulder,
    f.cloth((knee * -.13, -.10, 1.44), (knee * .21, -.02, .99), .021, .006, 6, .066, .105)     # across the body,
    f.cloth((-knee * .22, .02, .90), (knee * .22, .0, .99), .021, .006, 6, .064, .175)         # round the hips,
    f.cloth((knee * .21, -.04, 1.02), (knee * .255, -.03, .34), .022, .006, 5, .056, .03)      # and down in one gathered end
    f.limb((-knee * .10, .08, 1.45), (-knee * .11, .10, .40), .085, .125, .05, .014, 7)
    f.limb((knee * .08, .09, 1.42), (knee * .10, .10, .40), .085, .125, .05, .014, 7)
    head(f, (0, -.035, 1.745), 0, dict(guide="bun", mason="short", weaver="veil", boatwoman="bun", scholar="short")[who])
    r, l = (.195, .0, 1.485), (-.195, .0, 1.485)
    if who == "guide":                                            # the right hand raised, open; the left holds a rolled leaf
        arm(f, l, (-.40, -.07, 1.66), (-.42, -.13, 1.97))
        arm(f, r, (.31, -.03, 1.20), (.27, -.24, 1.12))
        f.limb((.27, -.30, .98), (.29, -.27, 1.30), .030, .030, .008)
    elif who == "mason":                                          # a square and a set stone at his side
        arm(f, r, (.33, -.02, 1.20), (.29, -.22, 1.05))
        arm(f, l, (-.34, -.02, 1.21), (-.36, -.12, .97))
        f.limb((.17, -.27, 1.06), (.44, -.27, 1.06), .016, .016, .004)
        f.limb((.44, -.27, 1.06), (.44, -.27, .80), .016, .016, .004)
        f.join(np.maximum(np.maximum(np.abs(f.x + .43) - .15, np.abs(f.y + .02) - .15), np.abs(f.z - .43) - .43), .01)
    elif who == "weaver":                                         # a length of cloth over both forearms
        arm(f, r, (.33, -.06, 1.22), (.22, -.30, 1.22))
        arm(f, l, (-.33, -.06, 1.22), (-.22, -.30, 1.22))
        for i in range(9):
            x = -.20 + i * .05
            f.limb((x, -.35 + .02 * math.sin(i * 2.1), 1.24), (x + .012, -.36 + .03 * math.sin(i * 2.1), .62 + .04 * math.sin(i)), .030, .034, .012)
    elif who == "boatwoman":                                      # an oar, blade up
        arm(f, r, (.36, -.05, 1.27), (.40, -.22, 1.45))
        arm(f, l, (-.32, -.05, 1.20), (-.16, -.24, 1.14))
        f.limb((.42, -.25, .02), (.40, -.25, 1.95), .021, .019, .006)
        f.ball((.395, -.25, 2.20), (.075, .020, .32), .02)
    else:                                                         # an open book
        arm(f, r, (.31, -.05, 1.20), (.13, -.27, 1.20))
        arm(f, l, (-.31, -.05, 1.20), (-.13, -.27, 1.20))
        for s in (-1, 1):
            c, a = math.cos(.35 * s), math.sin(.35 * s)
            x, z = f.x - s * .115, f.z - 1.27 - .4 * (f.y + .33)
            u, w = x * c + z * a * 0 + (f.y + .33) * a, -x * a + (f.y + .33) * c
            f.join(np.maximum(np.maximum(np.abs(u) - .115, np.abs(w) - .012), np.abs(z) - .15), .008)
    return f


def seated(side):
    """A companion on a stone seat, turned a little to the middle. side -1: a sheaf on the arm; 1: a wheel at the knee."""
    f = Field((-.85, -.95, -.02), (.85, .55, 1.95), .0125)
    f.join(np.maximum(np.maximum(np.abs(f.x) - .34, np.abs(f.y - .17) - .30), np.abs(f.z - .30) - .32), .01)          # the seat
    for s in (-1, 1):
        out = s * .15 + side * -.05
        f.limb((s * .09, .10, .67), (out, -.36, .69), .118, .092, .07, .008, 4)          # thighs
        f.limb((out, -.37, .67), (out + s * .02, -.36 - .06 * (s == side), .06), .088, .074, .06, .005, 3)
        f.ball((out + s * .02, -.46 - .06 * (s == side), .04), (.055, .12, .045), .02)
    f.robe([(0, .27, .16, side * -.05, -.32), (.30, .245, .125, side * -.05, -.34), (.66, .235, .09, side * -.05, -.34)], 13, .050, .035, 1.0)   # cloth between the legs
    f.limb((-.16, -.02, .76), (.16, -.02, .76), .085, .085, .06, .010, 5)               # the lap
    f.cloth((-.17, -.16, .795), (.17, -.16, .785), .018, .008, 5, .06, .02, (0, -.3, 1))
    f.robe([(.62, .21, .18, 0, .12), (.82, .175, .145, 0, .11), (1.04, .185, .135, 0, .10), (1.18, .165, .115, 0, .10)], 13, .020, .03, 4.0)
    for s in (-1, 1):
        f.ball((s * .073, .0, 1.02), (.073, .062, .066), .035)
        f.ball((s * .182, .10, 1.155), (.083, .077, .074), .05)
    f.cloth((-side * .15, .15, 1.21), (-side * .13, .02, 1.14), .021, .006, 6, .066, .02)
    f.cloth((-side * .13, .02, 1.14), (side * .20, .06, .74), .021, .006, 6, .066, .105)
    head(f, (side * -.015, .055, 1.415), 0, "veil" if side < 0 else "bun")
    a, b = (side * .215, .10, 1.17), (-side * .215, .10, 1.17)
    arm(f, b, (-side * .33, -.03, .92), (-side * .20, -.30, .84))
    if side < 0:
        arm(f, a, (side * .36, -.02, .93), (side * .22, -.22, 1.02))
        for i in range(13):                                       # the sheaf
            t = (i - 6) / 6
            f.limb((side * .26, -.24, .82), (side * (.34 + .17 * t), -.24 + .05 * math.sin(i * 1.9), 1.50 - .10 * t * t), .014, .026, .010)
        f.limb((side * .20, -.24, .98), (side * .36, -.24, 1.0), .055, .055, .015)
    else:
        arm(f, a, (side * .40, -.08, .95), (side * .46, -.28, .80))
        r = np.sqrt((f.x - side * .50) ** 2 + (f.z - .42) ** 2)
        f.join(np.sqrt((r - .34) ** 2 + (f.y + .40) ** 2) - .040, .01)
        f.join(np.maximum(r - .075, np.abs(f.y + .40) - .055), .01)
        for i in range(4):
            c, s = .33 * math.cos(i * PI / 4), .33 * math.sin(i * PI / 4)
            f.limb((side * .50 - c, -.40, .42 - s), (side * .50 + c, -.40, .42 + s), .020, .020, .01)
    return f


def figure(who, mat=TRIM, h=2.6):
    """guide, mason, weaver, boatwoman, scholar stand; sheaf and wheel sit. h is the height a standing figure would have."""
    k = h / 1.86

    def near(b):
        with b.at(scale=k):
            carve(b, standing(who) if who not in ("sheaf", "wheel") else seated(-1 if who == "sheaf" else 1), mat)
    return make(f"carved_{who}_{int(round(h * 100))}_{mat.split('_')[-1]}", near, lambda b: b.lathe([(.45, 0), (.34, 1.4), (.36, 1.9), (.12, 2.15), (.14, 2.4), (.001, 2.6)], mat, 18))


# ------------------------------------------------------------ leaves
def acanthus(b, place, mat, nj=20, ni=15, lobes=5, wide=.5, thick=.02, tip=.0):
    """One leaf. place(u, v, up) -> point: u across -1..1, v from foot to tip 0..1, up is the relief in units of the leaf's length."""
    front, back = [], []
    for j in range(nj):
        v = j / (nj - 1)
        if tip:                                                   # a leaf whose end rolls over stays broad to the roll
            body = (.62 + .38 * min(1, v / .45)) * (1 - (1 - tip) * max(0, (v - .72) / .28) ** 2)
        else:
            body = (.42 + .62 * math.sin(PI * min(1, v * 1.05 + .06)) ** .8) * (1 - .80 * max(0, v - .55) / .45 * v ** 2)
        lobe = abs(math.sin(PI * (v * lobes + .15)))
        w = wide * body * (.62 + .42 * lobe ** .6)
        row, rear = [], []
        for i in range(ni):
            u = -1 + 2 * i / (ni - 1)
            vein = math.cos(PI * (v * lobes + .15 - abs(u) * .85))
            up = .055 * (1 - abs(u)) + .075 * vein * abs(u) ** .6 * (1 - .4 * abs(u)) + (.055 if i == ni // 2 else 0) + .05 * u * u * v
            row.append(place(u * w, v, up))
            rear.append(place(u * w * (.97 if i in (0, ni - 1) else 1), v, up - (0 if i in (0, ni - 1) or j == nj - 1 else thick * 2)))
        front.append(row)
        back.append(rear[::-1])
    us, vs = [i * .03 for i in range(ni)], [j * .03 for j in range(nj)]
    b.grid(front, mat, us, vs)
    b.grid(back, mat, us, vs)


def corinthian(b, d, mat, fine=True):
    """A leafy capital, 1.12 d high, on a shaft whose top is 0.84 d wide: two rings of eight leaves, corner scrolls, a flower in each face."""
    r = .42 * d
    b.lathe([(r * .8, -.002), (r, 0), (r * 1.10, .012 * d), (r * 1.13, .035 * d), (r * 1.10, .06 * d), (r * .98, .075 * d), (r * .96, .5 * d), (r * 1.06, .82 * d), (r * 1.34, .97 * d)], mat, 32)
    nj, ni = (30, 17) if fine else (15, 9)
    for tall, turn, start in ((.44, 0, .10), (.78, .5, .02)):
        for k in range(8):
            a = 2 * PI * (k + turn) / 8

            def place(u, v, up, a=a, tall=tall, start=start):
                L = tall * d
                t = max(0.0, (v - .70) / .30)                     # the tip rolls outwards and down
                bell = r * (1.0 + .10 * v + .06 * v * v)
                bend = .085 * d * (1 + .25 * (tall > .5))
                out = bell + .042 * d + bend * (1 - math.cos(t * PI * 1.05)) + up * L * math.cos(t * PI * 1.05)
                z = .07 * d + L * (min(v, .70) / .70 * .86) + bend * math.sin(t * PI * 1.05) * .95 + up * L * math.sin(t * PI * 1.05)
                th = a + u * L * .92 / max(out, .1)
                return (out * math.cos(th), out * math.sin(th), z)
            acanthus(b, place, mat, nj, ni, 5, .44 if tall < .5 else .29, .02, .42)
    n = 26 if fine else 14
    for k in range(4):
        a = PI / 4 + k * PI / 2
        for spread in (-1, 1):                                    # each corner scroll is two bands that meet
            pts = []
            for i in range(8):
                t = i / 7
                q = a - spread * .62 * (1 - t) ** 1.4
                rad = lerp(r * 1.10, .545 * d, t ** 1.3)
                pts.append((rad * math.cos(q), rad * math.sin(q), lerp(.50, .905, 1 - (1 - t) ** 1.7) * d))
            b.tube(pts, [lerp(.022, .036, i / 7) * d for i in range(8)], mat, 6)
        pts = [((.60 * d + lerp(.125, .012, i / n) * d * math.cos(PI * .62 - 2 * PI * 1.65 * i / n)), .80 * d + lerp(.125, .012, i / n) * d * math.sin(PI * .62 - 2 * PI * 1.65 * i / n)) for i in range(n + 1)]
        b.tube([(p * math.cos(a), p * math.sin(a), z) for p, z in pts], [lerp(.040, .020, i / n) * d for i in range(n + 1)], mat, 8 if fine else 6)
        t = k * PI / 2
        with b.at(.475 * d * math.cos(t), .475 * d * math.sin(t), 1.02 * d, math.degrees(t) + 90):
            for i in range(7):                                    # the shell over the middle of each face
                q = PI * (i / 6)
                b.tube([(0, .02 * d, -.04 * d), (.045 * d * math.cos(q), -.028 * d, -.02 * d + .06 * d * math.sin(q)), (.088 * d * math.cos(q), -.012 * d, -.02 * d + .118 * d * math.sin(q))], [.012 * d, .020 * d, .014 * d], mat, 6)
            b.lathe([(.001, -.085 * d), (.030 * d, -.07 * d), (.036 * d, -.045 * d), (.001, -.01 * d)], mat, 10)
            for s in (-1, 1):
                b.tube([(s * .13 * d, .05 * d, -.34 * d), (s * .10 * d, .01 * d, -.16 * d)] + [(s * (.075 * d - .034 * d * (1 - j / 10) * math.cos(j * .62)), -.012 * d, -.10 * d + .034 * d * (1 - j / 10) * math.sin(j * .62)) for j in range(10)], .012 * d, mat, 6)
    from kit_landmark_parts import _abacus
    _abacus(b, .60 * d, .98 * d, .14 * d, .17, mat)


# ------------------------------------------------------------ relief on a wall: front to -Y, the ground of the relief at y = 0
def flat_leaf(b, x, z, angle, size, mat, deep=.10, fine=1.0, bend=0.0):
    """An acanthus leaf lying on the wall, its foot at (x, z), pointing along angle (radians from +X)."""
    c, s = math.cos(angle), math.sin(angle)

    def place(u, v, up):
        q = bend * v * v
        a, o = v * math.cos(q) - 0, u + v * math.sin(q)
        return (x + size * (a * c - o * s) * 1.0, -deep * (.35 + .65 * math.sin(PI * min(1, .15 + v * .85))) - up * size * 1.1, z + size * (a * s + o * c))
    # u runs so that the front looks to -Y
    acanthus(b, lambda u, v, up: place(u, v, up), mat, int(12 * fine) + 2, int(5 * fine) * 2 + 1, 4, .40, .01)


def rosette(b, x, z, r, mat, deep=.1, n=8):
    for k in range(n):
        a = 2 * PI * k / n
        flat_leaf(b, x + r * .15 * math.cos(a), z + r * .15 * math.sin(a), a, r * .9, mat, deep, .7)
    with b.at(x, -deep, z):
        b.lathe([(r * .30, 0)] and [(.001, -r * .30), (r * .16, -r * .22), (r * .26, 0), (r * .16, r * .22), (.001, r * .30)], mat, 14)


def scroll(b, x, z, r, turn, start, mat, deep=.1, leafy=True, turns=1.35, thick=.085):
    """One curl of a running scroll round (x, z), entering at the angle start; turn +1 or -1. Ends in a flower."""
    n = 34
    pts = [(x + r * lerp(1, .30, (i / n) ** .8) * math.cos(start + turn * 2 * PI * turns * i / n), -deep * .8, z + r * lerp(1, .30, (i / n) ** .8) * math.sin(start + turn * 2 * PI * turns * i / n)) for i in range(n + 1)]
    b.tube(pts, [r * lerp(thick, thick * .5, i / n) for i in range(n + 1)], mat, 8)
    rosette(b, x, z, r * .30, mat, deep, 6)
    if leafy:
        for i in (3, 7, 11, 15, 20):
            p, q = pts[i], pts[i + 1]
            along = math.atan2(q[2] - p[2], q[0] - p[0])
            out = -turn if i % 2 else turn
            flat_leaf(b, p[0], p[2], along + out * -.62, r * (.62 if out == -turn else .38), mat, deep, .8, bend=out * -.5)
    return pts


def cartouche(b, w, h, mat, deep=.16):
    """A plain oval shield in a rolled frame, with a shell above and leaves below. Its field is empty on purpose."""
    ring = lambda k, y: [(w / 2 * k * math.cos(2 * PI * i / 44), y, h / 2 * k * math.sin(2 * PI * i / 44)) for i in range(44)]
    dome = [(1.0, -.02), (.92, -.40 * deep), (.75, -.72 * deep), (.5, -.92 * deep), (.25, -.99 * deep), (.02, -deep)]
    b.grid([ring(k, y) for k, y in dome], mat, [i * .05 for i in range(45)], [i * .1 for i in range(6)], True)
    b.tube(ring(1.04, -.55 * deep), .075 * w, mat, 10, closed=True)
    b.tube(ring(.86, -.62 * deep), .022 * w, mat, 6, closed=True)
    for i in range(9):
        a = PI * (.12 + .76 * i / 8)
        b.tube([(w * .10 * math.cos(a), -deep * .7, h * .52 + w * .06 * math.sin(a)), (w * .30 * math.cos(a), -deep * 1.15, h * .52 + w * .24 * math.sin(a)), (w * .42 * math.cos(a), -deep * .7, h * .52 + w * .36 * math.sin(a))], [.03 * w, .055 * w, .03 * w], mat, 7)
    for s in (-1, 1):
        for a, size in ((-.5, .50), (-1.0, .42), (.15, .46), (.75, .42)):
            flat_leaf(b, s * w * .52 * math.cos(a), h * .52 * math.sin(a), (a if s > 0 else PI - a) + s * -.25, h * size, mat, deep, 1.0, bend=s * .5)


def pediment_relief(half, rise, mat=TRIM):
    """The carved field of a gable: the shield in the middle and three scrolls that shrink towards each corner. Foot of the field at z = 0."""
    def near(b):
        h = rise * .50
        with b.at(0, 0, rise * .40):
            cartouche(b, h * .72, h, mat, .22)
        for s in (-1, 1):
            x, slope = h * .56, rise / half
            for k in range(6):                                    # each scroll as large as the gable allows at its place
                r = (rise - x * slope) * .36 / (1 + .36 * slope)
                r = min(r, rise * .30)
                c, z = s * (x + r * 1.02), .10 + r * 1.12
                turn = s if k % 2 else -s
                scroll(b, c, z, r, turn, PI if s > 0 else 0, mat, .17 * (1 - .10 * k), thick=.105)
                flat_leaf(b, c + s * r * .75, z + r * .72 * (1 if k % 2 == 0 else -.9), (.42 if s > 0 else PI - .42) * 1.0, r * 1.05, mat, .15, 1.0, bend=s * -.6)
                flat_leaf(b, c - s * r * .2, z + r * .98, (1.9 if s > 0 else PI - 1.9), r * .75, mat, .13, .8, bend=s * .7)
                x += r * 2.04
                if (rise - x * slope) < rise * .11:
                    break
            flat_leaf(b, s * x, .14, 0 if s > 0 else PI, (half - x) * .42, mat, .10, 1.0)
    return make(f"carved_gable_{int(half * 100)}x{int(rise * 100)}", near)


def crest(w=2.6, mat=TRIM):
    """A free-standing shield with scrolls, for the top of a parapet; both faces are closed. Foot at z = 0."""
    def near(b):
        h = w * .42
        for yaw in (0, 180):
            with b.at(0, 0, h * .62, yaw):
                cartouche(b, h * .74, h, mat, .13)
                for s in (-1, 1):
                    scroll(b, s * w * .27, -h * .26, w * .085, -s, 0 if s < 0 else PI, mat, .10)
                    scroll(b, s * w * .41, -h * .40, w * .055, s, 0 if s < 0 else PI, mat, .08)
                    flat_leaf(b, s * w * .30, -h * .1, (.5 if s > 0 else PI - .5), w * .12, mat, .1, .8)
        b.box((-w * .5, -.12, -.02), (w * .5, .12, h * .14), mat, .02)
        b.prism([(-w * .42, 0), (w * .42, 0), (w * .30, h * .45), (.16 * w, h * .85), (0, h * 1.05), (-.16 * w, h * .85), (-w * .30, h * .45)], -.035, .035, mat, back=True)
    return make(f"carved_crest_{int(w * 100)}", near)


def panel(w, h, mat=TRIM):
    """A sunk panel with two scrolls and a flower, under a window."""
    def near(b):
        b.box((-w / 2, -.035, 0), (w / 2, .02, h), mat, .012, ("+y",))
        for lo, hi in (((-w / 2, -.075, 0), (w / 2, 0, .05)), ((-w / 2, -.075, h - .05), (w / 2, 0, h)), ((-w / 2, -.075, .05), (-w / 2 + .05, 0, h - .05)), ((w / 2 - .05, -.075, .05), (w / 2, 0, h - .05))):
            b.box(lo, hi, mat, .01, ("+y",))
        r = h * .29
        with b.at(0, -.035, h / 2):
            rosette(b, 0, 0, r * .95, mat, .05, 6)
            for s in (-1, 1):
                scroll(b, s * r * 2.1, 0, r * .92, s, PI if s > 0 else 0, mat, .045)
                flat_leaf(b, s * r * 3.0, 0, 0 if s > 0 else PI, max(.05, min(w / 2 - .08 - r * 3.0, r * 1.7)), mat, .05, .9)
    return make(f"carved_panel_{int(w * 100)}x{int(h * 100)}", near)


def egg_and_dart(length=1.8, h=.13, mat=TRIM):
    """A strip of the egg moulding under a cornice, front to -Y, foot at z = 0."""
    def near(b):
        n = round(length / .18)
        s = length / n
        for i in range(n):
            x = -length / 2 + (i + .5) * s
            with b.at(x, -.02, h * .5, scale=(1, .8, 1)):
                b.lathe([(.001, -h * .44), (s * .20, -h * .34), (s * .29, -h * .08), (s * .26, h * .22), (s * .12, h * .40), (.001, h * .44)], mat, 10)
            b.tube([(x + s * .40 * math.cos(a), -.03, h * .56 + h * .55 * math.sin(a)) for a in [PI + PI * j / 8 for j in range(9)]], .010, mat, 5)
            b.prism([(x + s / 2 - .008, h * .9), (x + s / 2, h * .04), (x + s / 2 + .008, h * .9)], -.035, 0, mat)
    return make(f"carved_eggs_{int(length * 100)}", near)
