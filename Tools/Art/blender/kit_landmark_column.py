"""The lone column of the Maidan (RENEWED_CITY.md 8.3). 48 m documented; the heights of the parts come from the reference photos.
Pivot: centre of the mapped base, which lies 12.5 degrees off the map axes. The mapped annexe on the north side is left out on purpose."""
import math

from mathutils import Matrix

from kit_landmark_lib import PI, lerp, op
from kit_landmark_parts import IRON

YAW = -12.5
LIME = "renew_lime_white"


def _ring_rail(b, r, z, h, mat, n=56):
    for zz, t in ((z + h, .028), (z + h * .52, .014), (z + .08, .014)):
        b.tube([(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), zz) for i in range(n)], t, mat, 6, closed=True)
    if not b.far:
        for i in range(n):
            a = 2 * PI * i / n
            b.tube([(r * math.cos(a), r * math.sin(a), z), (r * math.cos(a), r * math.sin(a), z + h)], .009, mat, 4)


def _shaft_r(z):
    return lerp(2.30, 1.95, (z - 11) / 25)


def build(w):
    square = [(-3, -3), (3, -3), (3, 3), (-3, 3)]
    hollow = [(4.02 + .78 * (1 - math.cos(t)), 9.05 + 1.05 * math.sin(t)) for t in [PI / 2 * i / 8 for i in range(9)]]
    base = [(6.5, 0), (6.5, .74), (6.44, .8), (5.6, .8), (5.6, 1.54), (5.54, 1.6), (4.75, 1.6), (4.13, 7.55), (4.24, 7.6), (4.27, 7.7), (4.24, 7.84), (4.08, 7.9), (4.05, 8.62), (4.20, 8.66), (4.22, 8.8), (4.06, 8.86), (4.02, 9.05)] + hollow[1:]
    base += [(4.86, 10.12), (4.86, 10.36), (4.80, 10.40), (4.35, 10.42), (4.35, 10.62), (3.75, 10.64), (3.75, 10.82), (3.1, 10.84), (3.1, 11.0), (2.0, 11.02)]
    slope = math.degrees(math.atan2(.62, 5.95))
    with w.at(yaw=YAW):
        w.section("base")
        if w.far:
            w.far = False                       # keep the hollow cornice: it is half the silhouette
            w.sweep(square, [((r - 3), z) for r, z in base[::2] + [base[-1]]], LIME, True)
            w.far = True
        else:
            w.sweep(square, [((r - 3), z) for r, z in base], LIME, True)
        for side in range(4):
            with w.at(yaw=90 * side):
                if w.far:
                    continue
                n = 21
                for i in range(n):                     # two rows of small brackets under the hollow cornice
                    x = lerp(-3.9, 3.9, i / (n - 1))
                    w.box((x - .09, -4.18, 8.18), (x + .09, -4.0, 8.62), LIME, .02, ("+y",))
                    if i % 2 == 0:
                        w.box((x - .11, -4.30, 9.05), (x + .11, -4.0, 9.62), LIME, .03, ("+y",))
                t = Matrix.Translation((0, -4.75 + .62 * (4.7 - 1.6) / 5.95, 4.7)) @ Matrix.Rotation(-math.radians(slope), 4, "X")
                with w.at(m=t):
                    circle = lambda r, y, n=40: [(r * math.cos(2 * PI * i / n), y, r * math.sin(2 * PI * i / n)) for i in range(n)]
                    w.tube(circle(1.02, -.06), .13, LIME, 10, closed=True)
                    w.tube(circle(.84, -.02), .035, LIME, 6, closed=True)
                    for k in range(8):                 # the wreath is bound with ribbon
                        a = PI / 8 + k * PI / 4
                        w.tube([((1.02 + .155 * math.cos(q)) * math.cos(a), -.06 + .155 * math.sin(q), (1.02 + .155 * math.cos(q)) * math.sin(a)) for q in [2 * PI * j / 10 for j in range(10)]], .028, LIME, 5, closed=True)
        w.section("shaft")
        flute = lambda a, z: 1 - .042 * math.sin(PI * ((a * 20 / (2 * PI)) % 1)) if 11.7 < z < 35.3 else 1
        foot = [(2.62, 11.0), (2.62, 11.25), (2.5, 11.35), (2.46, 11.5), (2.34, 11.6)]
        body = [(_shaft_r(z), z) for z in (11.71, 14, 17, 20, 23, 26, 29, 32, 35.29)]
        w.lathe(foot + body + [(1.97, 35.45), (2.06, 35.55), (2.06, 35.7), (1.98, 35.75)], LIME, 160, wave=flute)
        flare = [(1.98, 35.75), (2.02, 36.0), (2.16, 36.1), (2.16, 36.25), (2.28, 36.32), (2.32, 36.5), (2.44, 36.56), (2.48, 36.74), (2.60, 36.8), (2.64, 37.0), (2.72, 37.04), (2.72, 37.42), (2.66, 37.5), (1.5, 37.52)]
        w.lathe(flare, LIME, 72)
        _ring_rail(w, 2.55, 37.5, 1.05, IRON)
        w.section("crown")
        w.lathe([(1.86, 37.5), (1.86, 37.9), (1.76, 38.0), (1.72, 38.05), (1.70, 41.1), (1.76, 41.15), (1.84, 41.3), (1.84, 41.45), (1.78, 41.5), (1.80, 41.9), (1.98, 42.1), (1.98, 42.3), (2.12, 42.4), (2.16, 42.74), (2.1, 42.8), (1.1, 42.82)], LIME, 64)
        for k in range(10):                             # blind niches between flat strips
            with w.at(yaw=36 * k):
                if w.far:
                    continue
                w.trim(op(0, .50, 38.45, 1.75, .25), [(0, 0), (0, .05), (.07, .08), (.07, 0)], LIME, y=-1.69)
                w.poly([(-.25, -1.735, 38.45), (.25, -1.735, 38.45), (.25, -1.735, 40.2), (.18, -1.735, 40.38), (0, -1.735, 40.45), (-.18, -1.735, 40.38), (-.25, -1.735, 40.2)], "renew_lime_stone")
                with w.at(yaw=18):
                    w.box((-.10, -1.84, 38.05), (.10, -1.6, 41.1), LIME, .02, ("+y",))
                    w.box((-.13, -2.02, 41.5), (.13, -1.7, 41.95), LIME, .03, ("+y",))
                with w.at(yaw=0):
                    w.box((-.13, -2.02, 41.5), (.13, -1.7, 41.95), LIME, .03, ("+y",))
        _ring_rail(w, 1.98, 42.8, 1.0, IRON, 44)
        w.lathe([(1.42, 42.8), (1.42, 43.1), (1.34, 43.2), (1.24, 45.2), (1.26, 45.26), (1.36, 45.34), (1.36, 45.5), (1.46, 45.56), (1.46, 45.74), (1.3, 45.8)], LIME, 96, wave=lambda a, z: 1 - .05 * math.sin(PI * ((a * 16 / (2 * PI)) % 1)) if 43.15 < z < 45.25 else 1)
        lobes = lambda a, z: 1 - .06 * abs(math.sin(a * 8)) ** 3 if 45.8 < z < 47.35 else 1
        lobes2 = lambda a, z: .94 + .06 * abs(math.sin(a * 8)) ** .7 if 45.82 < z < 47.3 else 1
        w.lathe([(1.22, 45.8), (1.36, 45.95), (1.46, 46.2), (1.44, 46.5), (1.30, 46.8), (1.02, 47.05), (.66, 47.22), (.3, 47.31), (.16, 47.36)], "landmark_cap_oxide", 96, wave=lobes2)
        w.lathe([(.16, 47.34), (.2, 47.42), (.1, 47.5), (.14, 47.62), (.05, 47.72), (.001, 48.0)], "landmark_cap_oxide", 14)
        w.section("shaft")
        for i, z in enumerate((13.2, 17.2, 20.6, 24.4, 28.0, 31.4, 34.0)):      # slit windows follow the stair inside
            for k in range(2):
                with w.at(yaw=i * 81 + k * 180):
                    r = _shaft_r(z)
                    if not w.far:
                        w.prism([(-.17, z - .06), (.17, z - .06), (.17, z + .72), (-.17, z + .72)], -r - .03, -r + .2, LIME, [[(-.09, z), (.09, z), (.09, z + .64), (-.09, z + .64)]])
                    w.poly([(-.09, -r + .0, z), (.09, -r + .0, z), (.09, -r + .0, z + .64), (-.09, -r + .0, z + .64)], "landmark_room")
        w.section("base")
        for side in range(4):
            with w.at(yaw=90 * side):
                for s in (-1, 1):
                    w.light("graze", s * 2.6, -8.2, .25, 2600, 2700, (-s * .12, .42, 1), 46, 22, "graze")
                w.light("graze", 0, -4.3, 11.1, 3200, 2700, (0, .10, 1), 24, 32, "graze")


VIEWS = {
    "eye": dict(cam=(16, -62, 1.65), look=(0, 0, 24.5), lens=40, tall=True),
    "base": dict(cam=(9, -15, 1.65), look=(0, 0, 7), lens=26),
    "crown": dict(cam=(14, -26, 34), look=(0, 0, 41), lens=62),
    "night": dict(cam=(30, -52, 1.65), look=(0, 0, 24.5), lens=40, night=True, tall=True),
    "far": dict(cam=(16, -62, 1.65), look=(0, 0, 24.5), lens=40, tall=True),
}
