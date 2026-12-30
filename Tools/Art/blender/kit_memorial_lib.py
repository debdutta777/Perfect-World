"""The white marble memorial on the Maidan: measures, materials and shapes shared by kit_memorial_*.py. Runs inside Blender.

WHERE. Middle of the mapped outline (way 36165294, KolkataGeo, ODbL): 2823.45 m west and 1111.66 m south of the projection centre, that is
game position x = -275845, y = 727566 cm. The building stands turned: its front looks 9.86 degrees west of south (map, all four sides agree).
Everything is modelled in the building's own axes, X to its right hand (east), Y north, Z up from the garden; the build turns it.

SIZES. [M] map, [D] documented in Docs/Kolkata/landmarks.md, [P] measured on two photos (from_owner maidan_night_00, commons maidan_04) and
scaled so that the bronze figure comes out at its known 4.9 m, about 5% either way, [E] estimate.
  length 103.0 and depth 69.0 over the towers [D], outline with porches 105.0 x 78.8 [M]; top of the dome's lantern 56.0 [D]
  terrace 1.8 [P/E]; string course 9.3, cornice 17.0, parapet 18.4 [P]; corner towers 9.4 square, 37.5 to the ball [P]; dome 19.4 wide [P]
"""
import math

from kit_landmark_lib import PARTS, PI, Mesh, Work, along, arc, lerp, make, op, rim  # noqa: F401
from kit_landmark_parts import (architrave, band, bar, bar_rail, baluster, capital, column, cornice, dentils, figure, hang, keystone,  # noqa: F401
                                modillion, pilaster, plinth, rail, rustic, scroll_rail, spiral, urn)

PIVOT_GAME_CM, TURN = (-275845, 727566), -9.86
MAP_TILE, MAP_HASH = "t24_29", "2bd84b323476"
OUTLINE = [(-52.5, 39.4), (52.5, 39.4), (52.5, -39.4), (-52.5, -39.4)]

ASH, MAR, DOME = "memorial_ashlar", "memorial_marble", "memorial_dome"
FLOOR, ROOF, EDGE = "memorial_floor", "memorial_roof", "memorial_pool_edge"
PATH, LAWN, WATER, BRONZE = "memorial_path", "memorial_lawn", "memorial_water", "memorial_bronze"
PARK, IRON, TEAK, FRAME = "renew_iron_park", "renew_iron_paint", "renew_teak_oiled", "renew_paint_white"
INSIDE = "renew_lime_pale"

# heights
FL, STR0, STR, ARC0, COR0, COR, PAR = 1.8, 8.8, 9.3, 15.0, 16.2, 17.0, 18.4
# plan: the front's planes measured from the middle; the towers
Y_WING, Y_BLOCK, Y_PORCH, X_BLOCK, X_PORCH = 28.4, 34.4, 36.6, 13.5, 6.9
TOWER_X, TOWER_Y, TOWER_H = 46.8, 29.8, 4.7
X_CORE, COURT = 16.0, 9.6                                    # middle block; half width of the open side courts
TERRACE = (55.0, 38.6)


def borrow(name):
    """A piece another family owns: it is placed here, never copied. The runner builds it with pwkit for the pictures only."""
    PARTS.setdefault(name, None)
    return name


def square(h):
    return [(-h, -h), (h, -h), (h, h), (-h, h)]


def sheet(w, path, z0, z1, mat=ASH, u0=0.0):
    """An upright wall along a plan path whose courses keep to the building's courses. Its face looks to the right of the path."""
    run, pts, faces, uvs = u0, [], [], []
    for a, b in zip(path, path[1:]):
        d, k = math.dist(a, b), len(pts)
        pts += [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
        faces.append((k, k + 1, k + 2, k + 3))
        uvs.append([(run, z0), (run + d, z0), (run + d, z1), (run, z1)])
        run += d
    w.add(pts, faces, mat, uvs)


def flat(w, pts, z, mat, up=True):
    """A level polygon."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    pts = pts if (area > 0) == up else pts[::-1]
    w.poly([(x, y, z) for x, y in pts], mat, (0, 1))


def pier(w, x, half, z0, z1, ahead=.30, mat=ASH, y=0.0):
    """A pier of channelled blocks, one for each 600 mm course."""
    if w.far:
        w.box((x - half, y - ahead, z0), (x + half, y + .02, z1), mat, 0, ("+y",))
        return
    n = max(1, round((z1 - z0) / .6))
    s = (z1 - z0) / n
    w.box((x - half + .03, y - ahead + .035, z0), (x + half - .03, y + .02, z1), mat, 0, ("+y", "-z", "+z"))
    for i in range(n):
        w.box((x - half, y - ahead, z0 + i * s + .013), (x + half, y + .02, z0 + (i + 1) * s - .013), mat, .028, ("+y",))


def corner_pier(w, h, size, z0, z1, ahead=.12, mat=ASH):
    """Quoins at the corner (h, -h) of a square tower."""
    if w.far:
        w.box((h - size, -h - ahead, z0), (h + ahead, -h + size, z1), mat, 0)
        return
    n = max(1, round((z1 - z0) / .6))
    s = (z1 - z0) / n
    w.box((h - size + .03, -h - ahead + .035, z0), (h + ahead - .035, -h + size - .03, z1), mat, 0, ("-z", "+z"))
    for i in range(n):
        w.box((h - size, -h - ahead, z0 + i * s + .013), (h + ahead, -h + size, z0 + (i + 1) * s - .013), mat, .028)


def crown(w, path, closed=False, parapet=True):
    """What runs round the whole building above the upper storey: architrave, frieze with small brackets, cornice, parapet."""
    w.sweep(path, [(.02, ARC0), (.10, ARC0 + .01), (.10, ARC0 + .20), (.15, ARC0 + .22), (.15, ARC0 + .38), (.20, ARC0 + .42), (.20, ARC0 + .46), (.08, ARC0 + .48), (.08, COR0)], MAR, closed)
    w.sweep(path, cornice(COR0, COR - COR0, .85), MAR, closed)
    if not w.far:
        loop = list(path) + ([path[0]] if closed else [])
        dentils(w, loop, COR0 + .06, .16, .17, .16, .34, MAR, out=.08)
        block = modillion(.24, .62, .30, MAR)
        for x, y, yaw in along(loop, 1.36, .68):
            with w.at(x, y, 0, yaw):
                w.put(block, 0, -.08, COR0 - .70)
    if parapet:
        w.sweep(path, [(-.30, COR), (-.30, COR + .22), (-.36, COR + .26), (-.36, PAR - .28), (-.24, PAR - .24), (-.24, PAR - .06), (-.30, PAR), (-.86, PAR), (-.92, PAR - .06), (-.92, PAR - .24), (-.80, PAR - .28), (-.80, COR - .1)], MAR, closed)


def string_course(w, path, closed=False):
    w.sweep(path, band(STR0, STR - STR0, .30), MAR, closed)


def foot(w, path, closed=False):
    w.sweep(path, [(.26, FL), (.26, FL + .42), (.20, FL + .50), (.12, FL + .56), (.10, FL + .62), (0, FL + .66)], MAR, closed)


def gable(w, o, kind, mat=MAR, y=0.0, over=.42):
    """The hood of an upper window: two brackets, a small cornice, a triangular or a segmental pediment."""
    top, half = o["z"] + o["h"] + o["rise"], o["w"] / 2 + over
    if w.far:
        w.box((o["x"] - half, y - .24, top + .3), (o["x"] + half, y + .02, top + .75), mat, 0, ("+y",))
        return
    x = o["x"]
    w.box((x - half + .05, y - .10, top + .26), (x + half - .05, y + .02, top + .44), mat, .012, ("+y",))
    for s in (-1, 1):
        w.put(modillion(.17, .34, .24, mat), x + s * (half - .16), y, top + .06)
    w.box((x - half, y - .34, top + .44), (x + half, y + .02, top + .56), mat, .018, ("+y",))
    z, rise = top + .56, .46
    if kind == "peak":
        w.prism([(x - half, z), (x + half, z), (x, z + rise)], y - .14, y + .02, mat)
        n = math.hypot(half, rise)
        for s in (-1, 1):
            p, q = (x + s * half, z + .05), (x, z + rise + .05)
            p, q = (p, q) if s < 0 else (q, p)
            bar(w, p, q, .055, y - .34, y + .02, mat)
    else:
        r = (half * half + rise * rise) / (2 * rise)
        a0 = math.asin(half / r)
        curve = [(x + r * math.sin(t), z + rise - r + r * math.cos(t)) for t in [lerp(-a0, a0, i / 12) for i in range(13)]]
        w.prism([(x - half, z), (x + half, z)] + curve[::-1][1:-1], y - .14, y + .02, mat)
        outer = [(x + (px - x) * (r + .12) / r, z + rise - r + (pz - z - rise + r) * (r + .12) / r) for px, pz in curve]
        w.prism(curve + outer[::-1], y - .34, y + .02, mat)
    with w.at(x, y - .13, top + .60):
        w.box((-.10, -.05, .05), (.10, 0, .25), mat, .02)


def window(w, o, wood=FRAME, bars=2, deep=.32, lit=.35, trim=.20, sill=True):
    """Glazing, architrave and sill of one opening that wall() has already cut."""
    if trim:
        w.trim(o, architrave(trim, .10), MAR)
    if sill and not w.far:
        w.box((o["x"] - o["w"] / 2 - .28, -.22, o["z"] - .16), (o["x"] + o["w"] / 2 + .28, .10, o["z"]), MAR, .02, ("+y",))
    hang(w, o, deep, lit, style="sash", wood=wood, bars=bars)


def wreath(r=.5):
    """A laurel ring with a plain disc: stands where the original carries coats of arms."""
    def near(b):
        for k in range(22):
            a = 2 * PI * k / 22
            for side in (-1, 1):
                x, z = (r + side * .055 * r) * math.cos(a), (r + side * .055 * r) * math.sin(a)
                t = a + PI / 2 + side * .5
                dx, dz = math.cos(t) * .16 * r, math.sin(t) * .16 * r
                nx, nz = -math.sin(t) * .055 * r, math.cos(t) * .055 * r
                p = [(x - dx, -.02, z - dz), (x + nx * 1.3, -.03, z + nz * 1.3), (x + dx, -.05 * r - .05, z + dz), (x - nx * 1.3, -.03, z - nz * 1.3), (x, -.10 * r - .03, z)]
                f = [(0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4)]
                b.add(p, f, MAR, [[(p[i][0], p[i][2]) for i in q] for q in f])
        b.prism([(r * .62 * math.cos(2 * PI * i / 28), r * .62 * math.sin(2 * PI * i / 28)) for i in range(28)], -.05, .02, MAR)
        b.prism([(r * .42 * math.cos(2 * PI * i / 24), r * .42 * math.sin(2 * PI * i / 24)) for i in range(24)], -.085, -.04, MAR)
        for s in (-1, 1):                                       # two ribbon ends
            pts = [(s * (.10 + .5 * t) * r * 1.4, -.05, -r * (1.05 + .12 * math.sin(t * 7)) - .1 * r * t) for t in [i / 8 for i in range(9)]]
            b.tube(pts, [.055 * r * (1 - .5 * i / 8) for i in range(9)], MAR, 6)
    return make(f"wreath_{int(r * 100)}", near)


def swag(half=.9):
    """A garland between two knobs, for frieze panels."""
    def near(b):
        n = 16
        for i in range(n + 1):
            t = -1 + 2 * i / n
            z = -.30 * (1 - t * t)
            fat = .055 + .05 * (1 - t * t)
            with b.at(t * half, -.02, z):
                b.lathe([(.001, -fat), (fat * .8, -fat * .5), (fat, 0), (fat * .8, fat * .5), (.001, fat)], MAR, 7)
        for s in (-1, 1):
            with b.at(s * half, -.03, .02):
                b.lathe([(.001, -.09), (.08, -.05), (.10, 0), (.08, .05), (.001, .09)], MAR, 10)
            b.tube([(s * half, -.03, 0), (s * (half + .05), -.03, -.25), (s * (half + .02), -.03, -.42)], [.05, .04, .02], MAR, 6)
    return make(f"swag_{int(half * 100)}", near)
