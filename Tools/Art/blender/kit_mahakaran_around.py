"""The neighbours of Lal Dighi with real fronts, on their mapped outlines (OpenStreetMap, ODbL; ../landmarks/mahakaran_site.json).

Five are modelled after photographs (Wikimedia Commons, only looked at): the white church with its spire, the stepped bank tower, the red office
with the slate roof beside the post office, the long white telephone house with its masts, the cream bank house with the raised corner. The others
get one of five kinds of front that stand round the square: old offices in lime wash with arcades, shutters, hoods and cornices; red brick with
light dressings; plain offices of the 1950s with sunshades; houses with long iron balconies; banded fronts of the 1930s. No sign carries a name.
Only sides that can be seen from the streets and the garden get a front; the rest gets plain windows. Windows are shared pieces.
"""
import functools
import math
import random

from mathutils import Vector

import kit_landmark_lib as lib
import kit_mahakaran_site as site
from kit_landmark_lib import PI, lerp, make, op
from kit_landmark_parts import (IRON, bar_rail, band, baluster, cm, column, cornice, dentils, modillion, pilaster, plinth, put_clock, rail, rustic, scroll_rail,
                                urn, window)

WHITE, STONE = "mahakaran_white_wash", "mahakaran_bank_stone"
ROOF = "mahakaran_roof_grit"
CHURCH, TOWER, REDHALL, PHONES, CREAM, POST = 238, 188, 114, 270, 199, 394
GREEN, BROWN, GREY = "renew_shutter_green", "renew_shutter_teak", "renew_iron_grey"
REACH = 330.0
CHURCH_HALF, CHURCH_DEEP = 11.5, 46.0
POST_AT = (-197.83, -71.09)


def centre(ring):
    return Vector((sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)))


def edges(ring):
    return list(zip(ring, ring[1:] + ring[:1]))


def clean(ring, small=.7):
    """Leaves out corners that the map repeats and corners on a straight side."""
    out = [p for i, p in enumerate(ring) if math.dist(p, ring[i - 1]) > small]
    keep = []
    for i, p in enumerate(out):
        a, b = Vector(out[i - 1]), Vector(out[(i + 1) % len(out)])
        u, v = (Vector(p) - a), (b - Vector(p))
        if u.length and v.length and abs(u.normalized().x * v.normalized().y - u.normalized().y * v.normalized().x) > .035:
            keep.append(p)
    return keep if len(keep) > 2 else ring


def seen_sides(rings):
    """Which sides of which building can be seen from the streets and the garden, on the plan."""
    import numpy as np
    eyes = []
    for u in range(-150, 171, 20):
        for v in (20, 26, 45):
            eyes.append((.9334 * u - .3588 * v, -.3588 * u - .9334 * v))
    eyes += [(-129, 14), (-122, 40), (-109, 72), (-101, 97), (-95, 130), (-88, 165), (-149, -56), (-168, -118), (-191, -190), (-206, -238), (103, -106), (92, -140), (78, -186), (60, -240), (69, -120), (45, -187),
             (125, -8), (135, 12), (149, 27), (156, -58), (166, -20), (170, 30), (174, 60), (182, 100), (200, -92), (240, -106), (40, 66), (0, 78), (-60, 95), (110, 47), (150, -100), (165, -130), (-190, -100), (-215, -80),
             (-30, 176), (40, 176), (100, 160), (-120, 175), (-46, -250), (-100, -110), (20, -200), (-150, -215), (-20, -90)]
    A, B, own = [], [], []
    for i, r in rings.items():
        for p, q in edges(r):
            A.append(p), B.append(q), own.append(i)
    A, B, own = np.array(A), np.array(B), np.array(own)
    E = np.array(eyes, float)
    D = B - A
    seen = {}
    for i, r in rings.items():
        for k, (p, q) in enumerate(edges(r)):
            d = Vector((q[0] - p[0], q[1] - p[1]))
            if d.length < 1:
                continue
            n = Vector((d.y, -d.x)).normalized()
            ok = False
            for t in (.12, .5, .88):
                m = np.array([p[0] + d.x * t + n.x * .25, p[1] + d.y * t + n.y * .25])
                for e in E:
                    w = e - m
                    if w[0] * n.x + w[1] * n.y <= .5:
                        continue
                    den = w[0] * D[:, 1] - w[1] * D[:, 0]
                    den[np.abs(den) < 1e-9] = 1e-9
                    s = ((A[:, 0] - m[0]) * D[:, 1] - (A[:, 1] - m[1]) * D[:, 0]) / den
                    u = ((A[:, 0] - m[0]) * w[1] - (A[:, 1] - m[1]) * w[0]) / den
                    if not ((s > 0) & (s < 1) & (u > 0) & (u < 1)).any():
                        ok = True
                        break
                if ok:
                    break
            seen[(i, k)] = ok
    return seen


# ------------------------------------------------------------ pieces
def pane(w, h, rise=0.0):
    """Dark glass that stands for the room behind a far window."""
    return make(f"around_pane_{cm(w, h, rise)}", lambda b: b.poly([(x, 0, z) for x, z in lib.rim(op(0, w, 0, h, rise))][::-1], "renew_glass_old"))


def win(w, o, y, kind, paint, rng):
    """Joinery with dark glass behind, set y deep. kind louvre: shutters, some open, some ajar; sash; steel."""
    ow, oh, rise = o["w"], o["h"], o["rise"]
    if kind == "steel":
        def near(b):
            for x in (-ow / 2, -ow / 6 - .02, ow / 6 - .02, ow / 2 - .04):
                b.box((x, 0, 0), (x + .04, .05, oh), paint, 0, ("+y",))
            for z in (0, oh * .32, oh * .66, oh - .04):
                b.box((-ow / 2, .005, z), (ow / 2, .045, z + .04), paint, 0, ("+y",))
        w.put(make(f"around_steel_{cm(ow, oh)}_{paint.split('_')[-1]}", near), o["x"], y, o["z"])
    elif kind == "louvre":
        a = rng.choice(((0, 0), (0, 0), (0, 0), (75, 75), (112, 112), (0, 100), (35, 0)))
        for name, dy in window(ow, oh, rise, "louvre", GREY if paint == GREY else "renew_paint_white", paint, a):
            if not name.startswith("glass_"):
                w.put(name, o["x"], y - .02 + dy, o["z"])
    else:
        for name, dy in window(ow, oh, rise, "sash", paint):
            if not name.startswith("glass"):
                w.put(name, o["x"], y + dy, o["z"])
    w.put(pane(ow, oh, rise), o["x"], y + .10, o["z"])


def roller(ow, oh, mat):
    """A rolling shutter, pulled down."""
    def near(b):
        n = int(oh / .12)
        rows = [[(x, .0 if k % 2 else .025, oh * k / (2 * n)) for x in (-ow / 2, ow / 2)] for k in range(2 * n + 1)]
        b.grid(rows, mat, [0, ow], [oh * k / (2 * n) for k in range(2 * n + 1)])
        b.box((-ow / 2, -.04, 0), (ow / 2, .02, .09), GREY, .008)
    return make(f"around_roller_{cm(ow, oh)}_{mat.split('_')[-1]}", near)


def shop(ow, oh, k):
    """An open shop front: a glazed door between two windows, a plain painted board over it."""
    mats = (("renew_shutter_teak", "renew_board_green"), ("renew_shutter_darkteak", "renew_board_red"), ("renew_shutter_indigo", "renew_board_cream"), ("renew_shutter_green", "renew_board_cobalt"))[k % 4]

    def near(b):
        head = oh - .62
        b.poly([(-ow / 2, .12, 0), (ow / 2, .12, 0), (ow / 2, .12, head), (-ow / 2, .12, head)], "renew_glass_shop")
        b.poly([(-ow / 2, .55, 0), (ow / 2, .55, 0), (ow / 2, .55, head), (-ow / 2, .55, head)], "landmark_room")
        b.box((-ow / 2, 0, 0), (-ow * .18, .14, .62), mats[0], .012)
        b.box((ow * .18, 0, 0), (ow / 2, .14, .62), mats[0], .012)
        for x in (-ow / 2, -ow * .18 - .04, ow * .18 - .04, ow / 2 - .08):
            b.box((x, 0, 0), (x + .08, .14, head), mats[0], .010)
        for z in (head - .08, head * .74):
            b.box((-ow / 2, .02, z), (ow / 2, .13, z + .07), mats[0], .008)
        b.box((-ow / 2 - .02, -.06, head), (ow / 2 + .02, .10, oh), mats[1], .012)
        b.box((-ow / 2 + .05, -.075, head + .06), (ow / 2 - .05, -.05, oh - .06), mats[0], .006)
        b.box((-ow / 2 + .09, -.085, head + .10), (ow / 2 - .09, -.06, oh - .10), mats[1], .006)
    return make(f"around_shop_{cm(ow, oh)}_{k % 4}", near)


def awning(ow, k):
    cloth = ("renew_canvas_rust", "renew_canvas_leaf", "renew_canvas_cream", "renew_canvas_indigo")[k % 4]

    def near(b):
        b.poly([(-ow / 2, -1.25, -.45), (ow / 2, -1.25, -.45), (ow / 2, 0, 0), (-ow / 2, 0, 0)], cloth)
        b.poly([(-ow / 2, -1.25, -.46), (-ow / 2, 0, -.01), (ow / 2, 0, -.01), (ow / 2, -1.25, -.46)], cloth)
        b.box((-ow / 2, -1.26, -.66), (ow / 2, -1.24, -.45), cloth, 0)
        for s in (-1, 1):
            b.tube([(s * ow / 2, -1.24, -.46), (s * ow / 2, 0, -.75)], .012, GREY, 5)
    return make(f"around_awning_{cm(ow)}_{k % 4}", near)


def _cooler(b):
    b.box((-.42, -.34, 0), (.42, 0, .56), "renew_iron_white", .02)
    b.box((-.34, -.352, .06), (.14, -.335, .50), GREY, .004)
    for s in (-.34, .30):
        b.box((s, -.36, -.05), (s + .04, 0, 0), GREY, 0)


def _tank(b):
    for x in (-.55, .55):
        b.box((x - .08, -.6, 0), (x + .08, .6, .5), "renew_lime_concrete", .01)
    b.lathe([(.62, .5), (.64, .6), (.64, 1.5), (.60, 1.62), (.28, 1.78), (.26, 1.86), (.001, 1.88)], "renew_iron_paint", 28, wave=lambda a, z: 1 + (.012 if int(z * 8) % 2 else 0))


def _aerial(b):
    b.tube([(0, 0, 0), (0, 0, 3.4)], .025, GREY, 6)
    for i in range(6):
        b.tube([(-.5 + i * .05, -.4 + i * .16, 3.2), (.5 - i * .05, -.4 + i * .16, 3.2)], .008, GREY, 4)
    b.tube([(0, -.45, 3.2), (0, .45, 3.2)], .012, GREY, 4)


for _n, _f in dict(around_cooler=_cooler, around_tank=_tank, around_aerial=_aerial).items():
    make(_n, _f)


def mast(w, x, y, z, high, wide=1.9):
    """A lattice radio mast."""
    red, white = "mahakaran_sign_red", "mahakaran_paint_white"
    n = int(high / 1.6)
    pt = lambda k, i: Vector((x + (1 if k in (0, 3) else -1) * wide / 2 * (1 - .72 * i / n), y + (1 if k < 2 else -1) * wide / 2 * (1 - .72 * i / n), z + high * i / n))
    for i in range(n):
        mat = red if i // 3 % 2 else white
        for k in range(4):
            w.tube([pt(k, i), pt(k, i + 1)], .045, mat, 5)
            w.tube([pt(k, i), pt((k + 1) % 4, i + 1)], .022, mat, 4)
            w.tube([pt(k, i + 1), pt((k + 1) % 4, i + 1)], .022, mat, 4)
    for i in (n - 2, n - 4):
        for a in (0, 2.1, 4.2):
            with w.at(x + math.cos(a) * .8, y + math.sin(a) * .8, z + high * i / n, math.degrees(a)):
                w.lathe([(.001, 0), (.42, .02), (.46, .14), (.001, .16)], white, 14)


# ------------------------------------------------------------ one side
KINDS = {
    "lime": dict(bay=3.5, story=4.1, ground=4.7, walls=("mahakaran_cream_wash", WHITE, "mahakaran_ochre_wash", "renew_lime_pale", "mahakaran_pink_wash"), trim=WHITE),
    "brick": dict(bay=3.6, story=4.2, ground=4.8, walls=("mahakaran_red_wash", "landmark_brick_red", "renew_brick_front"), trim="landmark_dressing"),
    "office": dict(bay=3.3, story=3.5, ground=4.2, walls=(WHITE, "mahakaran_grey_wash", "mahakaran_cream_wash", "renew_lime_concrete", "renew_lime_sage"), trim="renew_lime_concrete"),
    "iron": dict(bay=3.2, story=3.9, ground=4.4, walls=("renew_lime_apricot", "mahakaran_ochre_wash", "renew_lime_sage", "mahakaran_pink_wash", "renew_lime_indigo"), trim=WHITE),
    "deco": dict(bay=3.6, story=3.6, ground=4.4, walls=("mahakaran_cream_wash", "renew_lime_stone", "mahakaran_grey_wash"), trim=WHITE)}


def quantum(v, step=.1):
    return round(v / step) * step


def side(w, L, h, kind, wall, trim, paint, rng, visible, lead):
    """One side of a building in its front frame, from the pavement to the foot of the parapet. lead: a main side with shops."""
    k = KINDS[kind]
    floors = max(1, round((h - k["ground"]) / k["story"])) if h > 6.5 else 0
    g = k["ground"] if floors else h
    fh = (h - g) / floors if floors else 0
    bays = max(1, round(L / k["bay"])) if L > 2.4 else 0
    b = L / bays if bays else L
    mids = [(i + .5) * b for i in range(bays)]
    if not visible or not bays:
        w.poly([(0, 0, -.3), (L, 0, -.3), (L, 0, h), (0, 0, h)], wall)
        if visible or L < 3:
            return
        for f in range(floors):                                    # over the roofs in front only the upper rows show
            for x in mids:
                w.put(pane(1.1, 1.6), x, -.03, g + f * fh + .9)
        return
    ow, deep = quantum(min(b * .62, 2.4)), .34
    oh = quantum(min(g - 1.1, 3.1))
    arch = kind in ("lime", "brick") and lead and rng.random() < .6
    rise = quantum(ow / 2, .05) if arch else 0
    if arch:
        oh = quantum(g - 1.0 - rise)
    doors = [op(x, ow, 0, oh, rise) for x in mids]
    w.wall(0, L, -.3, g, doors, wall, deep)
    choice = rng.randrange(8)
    for i, o in enumerate(doors):
        r = rng.random()
        if arch:
            win(w, o, deep - .12, "sash", BROWN, rng)
            w.trim(o, [(0, 0), (0, .06), (.16, .06), (.20, .02), (.20, 0)], trim)
        elif lead and r < .52:
            w.put(shop(ow, oh, choice + i), o["x"], deep - .20, 0)
            if r < .20:
                w.put(awning(quantum(ow + .3), choice + i), o["x"], -.02, oh + .1)
        else:
            w.put(roller(ow, oh, ("facade_steel_blue", "facade_galvanised", "facade_steel_red", "facade_galvanised")[(choice + i) % 4]), o["x"], deep - .10, 0)
    piers = [0] + [(i + 1) * b for i in range(bays - 1)] + [L]
    half = (b - ow) / 2
    if kind in ("lime", "brick"):
        for x in piers:
            x0, x1 = max(0, x - half + .22), min(L, x + half - .22)
            if x1 - x0 > .2:
                rustic(w, x0, x1, 0, g - .35, wall if kind == "lime" else trim, .55, .05)
    for f in range(floors):
        z = g + f * fh
        if kind in ("lime", "brick", "iron"):
            uw, uh = quantum(min(1.25, b * .42)), quantum(min(2.4, fh * .60))
            sill = .72 if not (kind == "iron") else .06
            uh = uh if kind != "iron" else quantum(min(2.6, fh * .68))
            curved = kind == "brick" and f == floors - 1
            ops = [op(x, uw, z + sill, uh, quantum(uw / 2, .05) if curved else 0) for x in mids]
            w.wall(0, L, z, z + fh, ops, wall, .30)
            for i, o in enumerate(ops):
                win(w, o, .20, "louvre" if not curved else "sash", paint, rng)
                if not curved:
                    w.trim(o, [(0, 0), (0, .05), (.14, .05), (.16, .09), (.20, .09), (.20, 0)], trim)
                if kind != "iron":
                    w.box((o["x"] - uw / 2 - .24, -.20, z + sill - .14), (o["x"] + uw / 2 + .24, .04, z + sill), trim, .015, ("+y",))
                    for s in (-1, 1):
                        w.box((o["x"] + s * (uw / 2 + .06) - .06, -.14, z + sill - .36), (o["x"] + s * (uw / 2 + .06) + .06, .02, z + sill - .14), trim, .012, ("+y",))
                top = z + sill + uh + .24
                if f == 0 and kind != "iron" and not curved:       # hoods of the first floor: pediments and flat ones by turns
                    if i % 2 == 0:
                        c = uw / 2 + .36
                        w.prism([(o["x"] - c, top), (o["x"] + c, top), (o["x"] + c, top + .08), (o["x"], top + .46), (o["x"] - c, top + .08)], -.26, .02, trim)
                    else:
                        w.box((o["x"] - uw / 2 - .34, -.28, top), (o["x"] + uw / 2 + .34, .02, top + .14), trim, .02, ("+y",))
                elif not curved:
                    w.box((o["x"] - uw / 2 - .26, -.20, top - .02), (o["x"] + uw / 2 + .26, .02, top + .09), trim, .015, ("+y",))
            if kind == "iron" and lead and L > 5:                   # the long balcony with cast iron
                w.box((.15, -1.15, z - .16), (L - .15, .02, z), trim, .02, ("+y",))
                n = max(1, round((L - .4) / b))
                rw = quantum((L - .4) / n, .05)
                for i in range(n):
                    w.put(scroll_rail(rw, .95, "renew_iron_cobalt" if choice % 2 else IRON), .2 + (i + .5) * (L - .4) / n, -1.08, z)
                for x in piers:
                    w.put(modillion(.18, .55, 1.0, trim), min(max(x, .3), L - .3), 0, z - .71)
                    w.tube([(min(max(x, .25), L - .25), -1.06, z), (min(max(x, .25), L - .25), -1.06, z + fh - .16)], .035, IRON, 8)
        else:
            uw, uh = quantum(b * (.80 if kind == "office" else .66)), quantum(fh * .50)
            ops = [op(x, uw, z + .95, uh) for x in mids]
            w.wall(0, L, z, z + fh, ops, wall, .22)
            for o in ops:
                win(w, o, .12, "steel", GREY if choice % 2 else "renew_paint_white", rng)
            if kind == "office":
                w.box((0, -.62, z + .95 + uh + .05), (L, .02, z + .95 + uh + .15), trim, .012, ("+y",))
                w.box((0, -.10, z + .80), (L, .02, z + .93), trim, .012, ("+y",))
            else:
                w.box((0, -.34, z + .95 + uh + .06), (L, .02, z + .95 + uh + .22), trim, .05, ("+y",))
                for q in (.24, .42, .60):
                    w.box((0, -.05, z + q), (L, .02, z + q + .09), trim, .012, ("+y",))
        if rng.random() < .8:
            for x in mids:
                if rng.random() < (.20 if kind == "office" else .10):
                    w.put("around_cooler", x + ow * .1, -.02, z + .12)
    if floors:
        if kind in ("lime", "brick"):
            for x in piers:                                        # flat columns through the upper floors
                x = min(max(x, .32), L - .32)
                w.box((x - .24, -.12, g + .25), (x + .24, .02, h - 1.05), trim if kind == "lime" else wall, .02, ("+y",))
                w.box((x - .31, -.17, h - 1.05), (x + .31, .02, h - .78), trim, .02, ("+y",))
                w.box((x - .30, -.16, g + .10), (x + .30, .02, g + .38), trim, .02, ("+y",))
            dentils(w, [(0, 0), (L, 0)], h - .62, .13, .16, .22, .30, trim)
        elif kind == "office" and choice % 3 == 0:
            for x in piers:
                x = min(max(x, .10), L - .10)
                w.box((x - .09, -.60, g), (x + .09, .02, h - .1), trim, .015, ("+y",))
    for x in (.12, L - .12):                                       # rain pipes
        w.tube([(x, -.10, 0), (x, -.10, h - .4)], .055, GREY, 8)


def mouldings(w, ring, h, kind, trim, wall, rng, near):
    """String courses, cornice and parapet run round the whole outline."""
    g = KINDS[kind]["ground"]
    if h > 7:
        w.sweep(ring, band(g - .22, .30, .22), trim, True)
    if kind in ("lime", "brick", "iron"):
        w.sweep(ring, cornice(h - .46, .62, .78), trim, True)
        base = h + .16
        if near and rng.random() < .6:
            rail(w, ring, base, 1.0, trim, .34, 3.6, closed=True)
        else:
            w.sweep(ring, [(.0, base - .1), (.0, base + .85), (.08, base + .88), (.08, base + 1.0), (-.28, base + 1.0), (-.28, base + .88), (-.22, base + .85), (-.22, h)], wall, True)
    else:
        w.sweep(ring, [(.0, h - .25), (.55, h - .20), (.55, h - .06), (.0, h), (.0, h + .85), (.05, h + .88), (.05, h + .96), (-.22, h + .96), (-.22, h)], trim, True)


def roof(w, ring, h, wall, rng):
    """The terrace: stair head, water tanks, aerials."""
    w.poly([(x, y, h + .02) for x, y in ring], ROOF, (0, 1))
    c = centre(ring)
    pick = []
    for _ in range(60):
        t, i = rng.uniform(.30, .85), rng.randrange(len(ring))
        p = Vector(ring[i]).lerp(c, t).lerp(Vector(ring[(i + 1) % len(ring)]).lerp(c, t), rng.random())
        if site._inside(p, ring) and all((p - q).length > 3.6 for q in pick) and all(site._inside(p + Vector(o), ring) for o in ((2, 0), (-2, 0), (0, 2), (0, -2))):
            pick.append(p)
    yaw = math.degrees(math.atan2(ring[1][1] - ring[0][1], ring[1][0] - ring[0][0]))
    for i, p in enumerate(pick[:7]):
        if i == 0:
            with w.at(p.x, p.y, h, yaw):
                w.box((-1.6, -1.8, 0), (1.6, 1.8, 2.7), wall, .03, ("-z",))
                w.box((-1.9, -2.1, 2.7), (1.9, 2.1, 2.86), "renew_lime_concrete", .02)
                w.box((-.5, -1.84, 0), (.5, -1.78, 2.05), BROWN, .01)
            w.put("around_tank", p.x, p.y, h + 2.86, yaw)
        elif i < 5:
            w.put("around_tank", p.x, p.y, h + .02, yaw + rng.uniform(-8, 8))
        else:
            w.put("around_aerial", p.x, p.y, h, rng.uniform(0, 360))


def house(w, i, ring, h, kind, rng, seen):
    k = KINDS[kind]
    wall, trim = rng.choice(k["walls"]), k["trim"]
    if trim == wall:
        trim = "landmark_dressing" if kind != "office" else "mahakaran_grey_wash"
    paint = rng.choice((GREEN, GREEN, BROWN, "renew_shutter_leaf", "renew_shutter_oxide"))
    vis = [seen.get((i, n), False) for n in range(len(ring))]
    for n, (p, q) in enumerate(edges(ring)):
        with w.front(p, q) as L:
            side(w, L, h, kind, wall, trim, paint, rng, vis[n], L > 6 and vis[n])
    mouldings(w, ring, h, kind, trim, wall, rng, any(vis))
    roof(w, ring, h, wall, rng)


# ------------------------------------------------------------ the five after photographs
def block(w, x0, y0, x1, y1, z0, z1, mat):
    """An upright block without its bottom, for setbacks."""
    w.box((x0, y0, z0), (x1, y1, z1), mat, .03, ("-z",))


def church(w):
    """White, two storeys, a portico of four Doric columns and a pediment, a tower in stages with a clock and a tall eight-sided spire."""
    a, b = Vector((122.6, -53.7)), Vector((136.2, -58.2))          # the narrow front, seen from the south
    p, q = Vector((119.6, -47.4)), Vector((132.8, -7.9))
    fw = (b - a).normalized()
    into = Vector((-fw.y, fw.x))
    mid = (a + b) / 2
    yaw = math.degrees(math.atan2(fw.y, fw.x))
    M, T = WHITE, "landmark_white"
    H, half, deep = 11.6, CHURCH_HALF, CHURCH_DEEP
    w.section("church_body")
    with w.at(mid.x, mid.y, 0, yaw):
        body = [(-half, 5.2), (half, 5.2), (half, deep), (-half, deep)]
        for (x0, y0), (x1, y1) in zip(body, body[1:] + body[:1]):
            with w.front((x0, y0), (x1, y1)) as L:
                n = max(3, round(L / 4.4))
                s = L / n
                front = y0 == y1 == 5.2
                low = [op((k + .5) * s, 1.3, 1.5, 2.3) for k in range(n) if not (front and abs((k + .5) * s - L / 2) < 5)]
                high = [op((k + .5) * s, 1.4, 6.0, 2.2, .7) for k in range(n) if not (front and abs((k + .5) * s - L / 2) < 5)]
                if front:
                    low += [op(L / 2, 2.0, .9, 3.4), op(L / 2 - 3.6, 1.2, .9, 2.8), op(L / 2 + 3.6, 1.2, .9, 2.8)]
                w.wall(0, L, -.3, 5.0, low, M, .35)
                w.wall(0, L, 5.0, H, high, M, .35)
                for o in low:
                    win(w, o, .22, "louvre" if o["z"] > 1 else "sash", GREY if o["z"] > 1 else BROWN, w.pick)
                    w.box((o["x"] - o["w"] / 2 - .2, -.16, o["z"] - .16), (o["x"] + o["w"] / 2 + .2, .02, o["z"]), T, .015, ("+y",))
                    w.trim(o, [(0, 0), (0, .05), (.16, .05), (.18, .09), (.22, .09), (.22, 0)], T)
                for o in high:
                    win(w, o, .22, "sash", "renew_paint_white", w.pick)
                    w.trim(o, [(0, 0), (0, .06), (.18, .06), (.22, 0)], T)
                for k in range(n + 1):
                    x = min(max(k * s, .45), L - .45)
                    if front and abs(x - L / 2) < 6.4:
                        continue
                    w.box((x - .40, -.14, .8), (x + .40, .02, H - 1.6), M, .02, ("+y",))
                    w.box((x - .50, -.20, H - 1.6), (x + .50, .02, H - 1.25), T, .02, ("+y",))
                    w.box((x - .50, -.20, .4), (x + .50, .02, .8), T, .02, ("+y",))
        w.sweep(body, plinth(0, .55, .16), M, True)
        w.sweep(body, band(4.75, .35, .16), T, True)
        w.sweep(body, cornice(H - .9, .95, .95), T, True)
        w.sweep(body, [(0, H), (0, H + 1.15), (.1, H + 1.2), (.1, H + 1.35), (-.35, H + 1.35), (-.35, H + .2)], M, True)
        w.poly([(x, y, H + .25) for x, y in body], ROOF, (0, 1))
        w.box((-5.5, deep, -.3), (5.5, deep + 7.5, H - 1.5), M, .04, ("-z", "-y"))      # the chancel
        w.box((-5.8, deep, H - 1.5), (5.8, deep + 7.8, H - 1.1), T, .04, ("-y",))
        # portico
        w.section("church_front")
        pw, ph = 6.9, 9.0
        for k in range(4):
            z = .15 * (k + 1)
            w.box((-pw - .9 + k * .3, -1.7 + k * .34, -.2 if k == 0 else z - .15), (pw + .9 - k * .3, 5.3, z), "renew_sandstone_cut", .02, ("-z", "+y"))
        for x in (-pw + .9, -2.15, 2.15, pw - .9):
            with w.at(x, .75, .6):
                w.box((-.72, -.72, 0), (.72, .72, .22), T, .02)
                w.lathe([(.66, .22), (.70, .30), (.66, .40), (.60, .46), (.585, 3.0), (.50, ph - .65), (.54, ph - .60), (.50, ph - .55), (.50, ph - .40), (.68, ph - .22)], M, 40, wave=lambda a, z: 1 - (.035 * abs(math.sin(10 * a)) if .5 < z < ph - .7 else 0))
                w.box((-.72, -.72, ph - .22), (.72, .72, ph), T, .02)
        z0 = .6 + ph
        for s in (-1, 1):
            w.box((s * (pw - .9) - .55, 4.95, .6), (s * (pw - .9) + .55, 5.22, z0), M, .02)
        w.box((-pw + .25, .1, z0), (pw - .25, 5.3, z0 + 1.0), M, .03)
        w.sweep([(-pw + .25, 5.2), (-pw + .25, .1), (pw - .25, .1), (pw - .25, 5.2)], cornice(z0 + 1.0, .62, .75), T)
        dentils(w, [(-pw + .3, .1), (pw - .3, .1)], z0 + .82, .16, .18, .16, .36, T)
        top = z0 + 1.62
        w.prism([(-pw + .3, top), (pw - .3, top), (0, top + 2.2)], .25, 5.3, M)
        for quad in ([(-pw - .4, top), (0, top + 2.3), (0, top + 2.8), (-pw - .4, top + .46)], [(0, top + 2.3), (pw + .4, top), (pw + .4, top + .46), (0, top + 2.8)]):
            w.prism(quad, -.55, 5.3, T)
        ring = [(.9 * math.cos(2 * PI * k / 28), 6.6 + .9 * math.sin(2 * PI * k / 28)) for k in range(28)]
        w.prism(ring, 5.08, 5.22, T, [[(x * .74, 6.6 + (z - 6.6) * .74) for x, z in ring]])
        w.poly([(x * .74, 5.17, 6.6 + (z - 6.6) * .74) for x, z in ring], "renew_glass_old")
        # tower
        w.section("church_tower")
        cy, z = 7.6, H + .3
        with w.at(0, cy, 0):
            def square(a):
                return [(-a, -a), (a, -a), (a, a), (-a, a)]
            stages = ((3.55, z, 21.4), (2.95, 21.4, 28.6))
            for t, (a, z0, z1) in enumerate(stages):
                for p0, q0 in edges(square(a)):
                    with w.front(p0, q0) as L:
                        ops = [op(L / 2, 1.5, z0 + (4.6 if t == 0 else 99), 2.3, .75)] if t == 0 else []
                        w.wall(0, L, z0, z1, ops, M, .4)
                        for o in ops:
                            win(w, o, .26, "louvre", GREY, random.Random(1))
                            w.trim(o, [(0, 0), (0, .08), (.22, .08), (.26, 0)], T)
                        if t:
                            put_clock(w, 1.12, L / 2, -.10, (z0 + z1) / 2 + .2)
                            w.prism([(L / 2 - 1.62, z0 + 1.5), (L / 2 + 1.62, z0 + 1.5), (L / 2 + 1.62, z1 - 1.1), (L / 2 - 1.62, z1 - 1.1)], -.07, .02, T)
                        for x in (.42, L - .42):
                            w.box((x - .34, -.13, z0 + .7), (x + .34, .02, z1 - .75), T, .02, ("+y",))
                w.sweep(square(a), plinth(z0, .7, .20), T, True)
                w.sweep(square(a), cornice(z1 - .75, .75, .70), T, True)
                w.poly([(x, y, z1 + .02) for x, y in square(a + .1)], M, (0, 1))
            r, z0, z1 = 2.55, 28.6, 34.4
            oct_ = [(r * math.cos(PI / 8 + k * PI / 4), r * math.sin(PI / 8 + k * PI / 4)) for k in range(8)]
            for p0, q0 in edges(oct_):
                with w.front(p0, q0) as L:
                    o = op(L / 2, .85, z0 + 1.5, 2.1, .42)
                    w.wall(0, L, z0, z1, [o], M, .3)
                    win(w, o, .18, "louvre", GREY, random.Random(1))
                    w.trim(o, [(0, 0), (0, .06), (.14, .06), (.17, 0)], T)
                    w.box((-.22, -.12, z0 + .5), (.22, .05, z1 - .6), T, .02)
            w.sweep(oct_, plinth(z0, .5, .16), T, True)
            w.sweep(oct_, cornice(z1 - .6, .6, .6), T, True)
            s0 = [(2.15 * math.cos(PI / 8 + k * PI / 4), 2.15 * math.sin(PI / 8 + k * PI / 4)) for k in range(8)]
            rows = [[(x * f, y * f, zz) for x, y in s0] for f, zz in ((1.12, z1), (1.0, z1 + .5), (.62, z1 + 6.4), (.10, z1 + 15.6))]
            w.grid(rows, M, [k * 1.7 for k in range(9)], [0, .5, 6.4, 15.6], True)
            for f, zz in ((.90, z1 + 2.2), (.60, z1 + 7.0), (.36, z1 + 11.0)):
                for k in range(0, 8, 2):
                    with w.at(0, 0, zz, 45 * k):
                        x = 2.15 * f * math.cos(PI / 8)
                        w.box((x - .12, -.26 * f - .08, -.34), (x + .05, .26 * f + .08, .34), T, .02)
                        w.box((x + .04, -.17 * f - .03, -.22), (x + .065, .17 * f + .03, .22), "landmark_room", 0)
            zz = z1 + 15.6
            w.lathe([(.20, zz - .1), (.10, zz + .2), (.30, zz + .55), (.30, zz + .75), (.06, zz + 1.05), (.04, zz + 2.6), (.001, zz + 2.62)], "renew_iron_paint", 14)
            w.tube([(-.6, 0, zz + 1.6), (.6, 0, zz + 1.6)], .025, "renew_iron_paint", 6)
            w.prism([(-.55, zz + 2.6), (.1, zz + 2.5), (.35, zz + 2.7), (.55, zz + 3.15), (.25, zz + 3.0), (0, zz + 2.95), (-.3, zz + 3.3), (-.62, zz + 3.35)], -.03, .03, "renew_iron_paint", back=True)


def tower(w, ring):
    """The stepped bank tower: a long low front of stone along the street, behind it a tower that steps back three times."""
    M, T = STONE, "landmark_dressing"
    w.section("tower_low")
    seen = (0, 1, 2, 3, 4)
    h = 16.5
    for p, q in edges(ring):
        with w.front(p, q) as L:
            n = max(2, round(L / 3.6))
            s = L / n
            ops0 = [op((k + .5) * s, 1.7, .9, 3.0) for k in range(n)]
            w.wall(0, L, -.3, 4.9, ops0, "renew_granite", .45)
            for o in ops0:
                win(w, o, .3, "steel", IRON, w.pick)
            ops = [op((k + .5) * s, 1.5, 5.6, 8.7) for k in range(n)]
            w.wall(0, L, 4.9, h, ops, M, .45)
            for o in ops:                                          # one tall slot through three floors, with stone panels between them
                for f in range(3):
                    q0 = op(o["x"], 1.5, 5.6 + f * 3.2, 2.3)
                    win(w, q0, .30, "steel", IRON, w.pick)
                    if f < 2:
                        w.box((o["x"] - .75, .22, 7.9 + f * 3.2), (o["x"] + .75, .46, 8.8 + f * 3.2), T, .02, ("+y",))
    w.sweep(ring, band(4.6, .4, .20), T, True)
    w.sweep(ring, cornice(h - .5, .7, .55), T, True)
    w.sweep(ring, [(0, h + .2), (0, h + 1.3), (-.4, h + 1.3), (-.4, h)], M, True)
    w.poly([(x, y, h + .05) for x, y in ring], ROOF, (0, 1))
    # the entrance: a tall porch of plain stone in the middle of the side to the street
    a, b = Vector((-146.0, 43.9)), Vector((-130.1, 94.0))
    d = (b - a).normalized()
    yaw = math.degrees(math.atan2(d.y, d.x))
    m = (a + b) / 2
    with w.at(m.x, m.y, 0, yaw):
        for x in (-5.4, -1.8, 1.8, 5.4):
            w.box((x - .55, -1.6, 0), (x + .55, .1, 13.2), M, .04, ("+y",))
        w.box((-6.6, -1.9, 13.2), (6.6, .1, 15.0), M, .04, ("+y",))
        for k in range(3):
            w.box((-7.5 + k * .3, -2.8 + k * .35, -.1 if k == 0 else k * .15), (7.5 - k * .3, .1, .15 + k * .15), "renew_granite", .02, ("+y",))
    # the tower: bands of windows between plain piers, stepping back
    w.section("tower_high")
    c = Vector((-183, 78))
    steps = ((20.5, 15.5, h, 52.0), (17.0, 13.0, 52.0, 59.0), (12.5, 10.5, 59.0, 66.0), (7.5, 7.5, 66.0, 71.5))
    with w.at(c.x, c.y, 0, yaw):
        for t, (a_, b_, z0, z1) in enumerate(steps):
            box = [(-a_, -b_), (a_, -b_), (a_, b_), (-a_, b_)]
            for p, q in edges(box):
                with w.front(p, q) as L:
                    corner = 3.0 if t < 2 else 2.2
                    n = max(1, round((L - 2 * corner) / 3.4))
                    s = (L - 2 * corner) / n
                    ops, floors = [], int((z1 - z0 - 1.6) / 3.5)
                    if t < 3:
                        for f in range(floors):
                            row = [op(corner + (k + .5) * s, 2.0, z0 + .9 + f * 3.5, 2.2) for k in range(n)]
                            ops += row
                            for o in row:
                                win(w, o, .34, "steel", IRON, w.pick)
                    w.wall(0, L, z0, z1, ops, M, .45)
                    for k in range(n + 1):
                        x = corner + k * s
                        w.box((x - .42, -.38, z0), (x + .42, .02, z1 - 1.0 + (.6 if k % 2 else 0)), M, .03, ("+y",))
                    for x in (corner / 2 - .3, L - corner / 2 + .3):
                        w.box((x - corner / 2 + .3, -.16, z0), (x + corner / 2 - .3, .02, z1 - .7), T, .03, ("+y",))
            w.sweep(box, [(0, z1 - .55), (.25, z1 - .45), (.25, z1), (0, z1 + .02), (0, z1 + 1.0), (-.35, z1 + 1.0), (-.35, z1)], T, True)
            w.poly([(x, y, z1 + .03) for x, y in box], ROOF, (0, 1))
        w.tube([(0, 0, 71.5), (0, 0, 80)], .07, GREY, 8)
        for x in (-11, 11):
            block(w, x - 2, 6, x + 2, 9.5, 59, 61.5, M)


def redhall(w, ring):
    """Red with white dressings, three tall floors, galleries of arches, a steep slate roof with gabled dormers and four corner turrets."""
    R, T = "mahakaran_red_wash", "landmark_dressing"
    w.section("redhall")
    g, fh, H = 5.0, 4.9, 14.8
    for n, (p, q) in enumerate(edges(ring)):
        with w.front(p, q) as L:
            bays = max(3, round(L / 3.9))
            s = L / bays
            mids = [(k + .5) * s for k in range(bays)]
            for f in range(3):
                z = 0 if f == 0 else g + (f - 1) * fh
                top = g if f == 0 else z + fh
                gallery = f and bays > 6
                ops = [op(x, 1.7 if gallery else 1.35, z + (.95 if not gallery else .05), 2.1 if not gallery else 2.55, (.85 if gallery else .65) if f else 0) for x in mids]
                w.wall(0, L, z - (.3 if f == 0 else 0), top, ops, R, .5 if gallery else .35)
                for k, o in enumerate(ops):
                    win(w, o, .42 if gallery else .22, "louvre" if (k + f) % 3 else "sash", GREEN if (k + f) % 3 else "renew_paint_white", w.pick)
                    w.trim(o, [(0, 0), (0, .07), (.20, .07), (.24, 0)], T)
                    if gallery:
                        w.put(rail_piece(1.7), o["x"], .06, z + .05)
                    else:
                        w.box((o["x"] - .95, -.18, o["z"] - .16), (o["x"] + .95, .02, o["z"]), T, .015, ("+y",))
                for k in range(bays + 1):
                    x = min(max(k * s, .4), L - .4)
                    w.box((x - .30, -.16, z + .3), (x + .30, .02, top - .5), R if f else T, .02, ("+y",))
                    w.box((x - .38, -.22, top - .72), (x + .38, .02, top - .42), T, .02, ("+y",))
            dentils(w, [(0, 0), (L, 0)], H - .70, .18, .22, .26, .42, T)
            # gabled dormers over every third bay
            for k in range(1, bays, 3):
                x = mids[k]
                w.prism([(x - 1.35, H + .5), (x + 1.35, H + .5), (x + 1.35, H + 2.9), (x, H + 4.3), (x - 1.35, H + 2.9)], .5, 3.6, R, [[(x - .5, H + 1.1), (x + .5, H + 1.1), (x + .5, H + 2.6), (x - .5, H + 2.6)]])
                w.poly([(x - .5, .7, H + 1.1), (x + .5, .7, H + 1.1), (x + .5, .7, H + 2.6), (x - .5, .7, H + 2.6)], "renew_glass_old")
                for sg in (-1, 1):
                    w.prism([(x, H + 4.3), (x, H + 4.62), (x + sg * 1.65, H + 2.92), (x + sg * 1.65, H + 2.6)][:: -sg], .3, 3.6, T)
    for z in (g - .2, g + fh - .2):
        w.sweep(ring, band(z, .36, .26), T, True)
    w.sweep(ring, plinth(0, .8, .12), T, True)
    w.sweep(ring, cornice(H - .5, .85, .95), T, True)
    w.sweep(ring, [(-.1, H + .3), (-.1, H + .75), (-.35, H + .75), (-.35, H + .3)], T, True)
    inner = site.grown(ring, -5.0)
    rows = [[(*p, H + .35) for p in site.grown(ring, -.6)], [(*p, H + 5.4) for p in inner]]
    run = [0.0]
    for a, b in edges(ring):
        run.append(run[-1] + math.dist(a, b))
    w.grid(rows, "landmark_slate", run, [0, 6.6], True)
    w.poly([(*p, H + 5.4) for p in inner], ROOF, (0, 1))
    w.sweep(inner, [(.18, H + 5.2), (.18, H + 5.55), (-.18, H + 5.55), (-.18, H + 5.3)], T, True)
    for a, b in edges(inner):
        for x, y, yaw in lib.along([a, b], 2.0, 1.0):
            w.put(bar_rail(2.0, .8, IRON, True, .2), x, y, H + 5.5, yaw)
    for p in ring:
        c = Vector(p).lerp(centre(ring), .035)
        with w.at(c.x, c.y, 0):
            r = [(1.7 * math.cos(PI / 8 + k * PI / 4), 1.7 * math.sin(PI / 8 + k * PI / 4)) for k in range(8)]
            w.grid([[(*q, z) for q in r] for z in (H + .2, H + 4.6)], R, [k * 1.3 for k in range(9)], [0, 4.4], True)
            for a0, b0 in edges(r):
                with w.front(a0, b0) as L:
                    w.put(pane(.6, 1.7, .3), L / 2, -.03, H + 1.7)
                    w.trim(op(L / 2, .6, H + 1.7, 1.7, .3), [(0, .02), (0, .08), (.12, .08), (.12, 0)], T)
            w.sweep(r, cornice(H + 4.2, .5, .5), T, True)
            w.lathe([(1.75, H + 4.6), (1.6, H + 5.3), (1.05, H + 6.3), (.45, H + 7.0), (.16, H + 7.4), (.20, H + 7.7), (.06, H + 8.0), (.001, H + 8.9)], "landmark_slate", 24)


def rail_piece(width):
    return scroll_rail(width, .95, "renew_iron_white")


def phones(w, ring, h=36.5):
    """The long white house south of the water: ten equal floors in a grid of piers and ledges, two radio masts on the roof."""
    M, T = "landmark_white", WHITE
    w.section("phones")
    fh, g = 3.55, 4.6
    floors = int((h - g) / fh)
    h = g + floors * fh
    for p, q in edges(ring):
        with w.front(p, q) as L:
            n = max(1, round(L / 3.5))
            s = L / n
            for f in range(floors + 1):
                z, top = (0, g) if f == 0 else (g + (f - 1) * fh, g + f * fh)
                ops = [op((k + .5) * s, 2.3, z + .95, 1.9 if f else 2.6) for k in range(n)]
                w.wall(0, L, z - (.3 if f == 0 else 0), top, ops, M, .25)
                for o in ops:
                    win(w, o, .14, "steel", GREY, w.pick)
                    if w.pick.random() < .12:
                        w.put("around_cooler", o["x"], -.02, z + .15)
                w.box((0, -.55, top - .26), (L, .02, top - .10), T, .015, ("+y",))
            for k in range(n + 1):
                x = min(max(k * s, .16), L - .16)
                w.box((x - .16, -.62, 2.0), (x + .16, .02, h + .3), T, .02, ("+y",))
    w.sweep(ring, [(.0, h - .1), (.70, h), (.70, h + .22), (0, h + .24), (0, h + 1.2), (-.3, h + 1.2), (-.3, h)], T, True)
    roof(w, ring, h, M, random.Random(6))
    c = centre(ring)
    d = (Vector(ring[1]) - Vector(ring[0])).normalized()
    w.section("phones_masts")
    mast(w, *(c + d * 22), h, 24)
    mast(w, *(c - d * 20), h, 15, 1.4)


def creambank(w, ring, h=31.0):
    """White and cream, ten floors, arched windows under the cornice and square towers that rise over the corners."""
    M, T = "mahakaran_white_wash", "landmark_dressing"
    w.section("creambank")
    g, fh = 6.2, 4.1
    floors = int((h - g) / fh)
    h = g + floors * fh
    for p, q in edges(ring):
        with w.front(p, q) as L:
            n = max(3, round(L / 4.0))
            s = L / n
            for f in range(floors + 1):
                z, top = (0, g) if f == 0 else (g + (f - 1) * fh, g + f * fh)
                last = f in (0, floors)
                ops = [op((k + .5) * s, 2.2 if f == 0 else 1.7, z + (.1 if f == 0 else .8), 3.4 if f == 0 else (2.1 if f == floors else 2.4), (1.1 if f == 0 else .85) if last else 0) for k in range(n)]
                w.wall(0, L, z - (.3 if f == 0 else 0), top, ops, M, .4)
                for o in ops:
                    win(w, o, .26, "sash" if last else "steel", BROWN if f == 0 else "renew_paint_white", w.pick)
                    w.trim(o, [(0, 0), (0, .06), (.18, .06), (.22, 0)], T)
                    if f and not last:
                        w.box((o["x"] - 1.05, -.18, o["z"] - .16), (o["x"] + 1.05, .02, o["z"]), T, .015, ("+y",))
                for k in range(n + 1):
                    x = min(max(k * s, .45), L - .45)
                    if f == 0:
                        rustic(w, x - .55 if k else 0, x + .55 if k < n else L, .2, g - .5, M, .6, .07)
                    elif f == 1:
                        w.box((x - .36, -.22, g + .3), (x + .36, .02, h - 1.3), T, .02, ("+y",))
                        w.box((x - .48, -.30, h - 1.3), (x + .48, .02, h - .8), T, .03, ("+y",))
            dentils(w, [(0, 0), (L, 0)], h - .66, .2, .24, .30, .5, T)
    w.sweep(ring, band(g - .35, .5, .35), T, True)
    w.sweep(ring, band(h - fh - .2, .36, .28), T, True)
    w.sweep(ring, cornice(h - .5, .95, 1.15), T, True)
    roof(w, ring, h, M, random.Random(3))
    rail(w, ring, h + .4, 1.1, T, .36, 4.0, closed=True)
    c = centre(ring)
    d = (Vector(ring[1]) - Vector(ring[0])).normalized()
    yaw = math.degrees(math.atan2(d.y, d.x))
    w.section("creambank_corners")
    for p in ring[-4:]:
        q = Vector(p).lerp(c, .13)
        with w.at(q.x, q.y, 0, yaw):
            a, z0, z1 = 3.5, h + .3, h + 11.5
            sq = [(-a, -a), (a, -a), (a, a), (-a, a)]
            for p0, q0 in edges(sq):
                with w.front(p0, q0) as L:
                    o = op(L / 2, 2.0, z0 + 2.4, 5.0, 1.0)
                    w.wall(0, L, z0, z1, [o], M, .5)
                    win(w, o, .34, "sash", "renew_paint_white", w.pick)
                    w.trim(o, [(0, 0), (0, .10), (.28, .10), (.32, 0)], T)
                    for x in (.55, L - .55):
                        w.box((x - .5, -.18, z0), (x + .5, .02, z1 + .8), M, .02, ("+y",))
            w.sweep(sq, cornice(z1 - .5, .7, .7), T, True)
            w.sweep(sq, [(0, z1), (0, z1 + 1.1), (-.35, z1 + 1.1), (-.35, z1)], M, True)
            w.poly([(x, y, z1 + .1) for x, y in sq], ROOF, (0, 1))


def low_market(w, ring, h=4.6):
    """The covered walk with small shops on the west side of the south-eastern block: posts, a sloping roof, shutters."""
    w.section("market")
    for p, q in edges(ring):
        with w.front(p, q) as L:
            if L < 12:
                w.poly([(0, 0, -.3), (L, 0, -.3), (L, 0, h), (0, 0, h)], "mahakaran_cream_wash")
                continue
            n = round(L / 3.4)
            s = L / n
            ops = [op((k + .5) * s, 2.6, 0, 2.8) for k in range(n)]
            w.wall(0, L, -.3, h, ops, "mahakaran_cream_wash", .3)
            for k, o in enumerate(ops):
                w.put(shop(2.6, 2.8, k // 2) if k % 5 in (0, 1, 3) else roller(2.6, 2.8, ("facade_steel_blue", "facade_galvanised")[k % 2]), o["x"], .12, 0)
            w.poly([(0, -1.5, 3.05), (L, -1.5, 3.05), (L, 0, 3.6), (0, 0, 3.6)], "mahakaran_red_wash")
            w.poly([(0, -1.5, 3.0), (0, 0, 3.55), (L, 0, 3.55), (L, -1.5, 3.0)], "renew_shutter_teak")
            w.box((0, -1.54, 2.92), (L, -1.48, 3.08), "renew_shutter_green", .01)
    w.sweep(ring, [(0, h - .3), (.2, h - .2), (.2, h), (-.2, h), (-.2, h - .1)], WHITE, True)
    w.poly([(x, y, h) for x, y in ring], ROOF, (0, 1))


def kiosk(w, i, ring, h, rng):
    """Small tram and garden offices: one room, a deep roof edge, shuttered windows."""
    h = min(h, 3.6)
    wall = ("mahakaran_cream_wash", "renew_lime_sage", "mahakaran_ochre_wash")[i % 3]
    for p, q in edges(ring):
        with w.front(p, q) as L:
            n = max(0, int(L / 2.6))
            ops = [op((k + .5) * L / n, 1.1, 1.0, 1.4) for k in range(n)]
            w.wall(0, L, -.3, h, ops, wall, .2)
            for o in ops:
                win(w, o, .12, "louvre", GREEN, rng)
                w.box((o["x"] - .7, -.10, o["z"] - .1), (o["x"] + .7, .02, o["z"]), WHITE, .01, ("+y",))
    w.sweep(ring, plinth(0, .5, .06), "mahakaran_grey_wash", True)
    w.sweep(ring, [(0, h - .1), (.55, h), (.55, h + .14), (-.1, h + .2)], "renew_shutter_green", True)
    w.poly([(x, y, h + .2) for x, y in ring], ROOF, (0, 1))


@functools.lru_cache(None)
def footprints():
    """index -> (outline, height) of everything that stands near, as built here: the drawing and the collision set use the same."""
    out, post = {}, [(x + POST_AT[0], y + POST_AT[1]) for x, y in lib.outline("posthouse")]
    for i, b in enumerate(site.MAP["buildings"]):
        ring = clean(site.north(b["ring"]))
        c = centre(ring)
        if i == POST or math.hypot(c.x + 20, c.y + 70) > REACH or b["h"] < 2 or site._inside(c, site.grown(post, 3.0)) or site._inside(c, lib.outline("secretariat")):
            continue
        out[i] = (church_frame([(-CHURCH_HALF, 5.2), (CHURCH_HALF, 5.2), (CHURCH_HALF, CHURCH_DEEP), (5.8, CHURCH_DEEP), (5.8, CHURCH_DEEP + 7.8), (-5.8, CHURCH_DEEP + 7.8), (-5.8, CHURCH_DEEP), (-CHURCH_HALF, CHURCH_DEEP)]) if i == CHURCH else ring, b["h"])
    return out


def church_frame(points):
    """Points of the church's front frame on the plan."""
    a, b = Vector((122.6, -53.7)), Vector((136.2, -58.2))
    d, m = (b - a).normalized(), (a + b) / 2
    return [tuple(m + d * x + Vector((-d.y, d.x)) * y) for x, y in points]


def build(w):
    P = footprints()
    seen = seen_sides({i: r for i, (r, h) in P.items()})
    church(w)
    tower(w, P[TOWER][0])
    redhall(w, P[REDHALL][0])
    phones(w, P[PHONES][0])
    creambank(w, P[CREAM][0])
    count = {}
    for i, (ring, h) in P.items():
        if i in (CHURCH, TOWER, REDHALL, PHONES, CREAM):
            continue
        rng = random.Random(i * 31 + 7)
        c = centre(ring)
        near = any(seen.get((i, n)) for n in range(len(ring)))
        w.section(f"b{i}" if near else "back_" + ("e" if c.x > 0 else "w") + ("n" if c.y > -60 else "s"))   # what only shows over the roofs is a few meshes
        if i == 250:
            low_market(w, ring)
        elif (h < 5 or 26 < i < 39 or i < 12):
            kiosk(w, i, ring, h, rng)
        else:
            near_square = math.hypot(c.x + 10, c.y + 70) < 260
            kind = rng.choice(("lime", "lime", "brick", "iron", "deco") if h < 26 and near_square else ("office", "office", "lime", "deco"))
            kind = "office" if h > 30 else {424: "lime", 435: "brick", 434: "office", 239: "lime", 213: "deco", 223: "lime", 198: "iron", 107: "lime", 156: "office", 155: "office", 111: "office", 401: "iron"}.get(i, kind)
            count[kind] = count.get(kind, 0) + 1
            house(w, i, ring, h, kind, rng, seen)
    print("AROUND", len(P), count, "seen sides", sum(seen.values()), "of", len(seen), flush=True)
    return P


def ends(w):
    """What closes the view at the ends of the streets: four plain rows of houses along the edge of the modelled ground. Invented, never nearer than 80 m."""
    rng = random.Random(77)
    x0, y0, x1, y1 = -401.0, -451.0, 401.0, 311.0
    walls = ("mahakaran_cream_wash", "mahakaran_grey_wash", "mahakaran_ochre_wash", "renew_lime_concrete", "mahakaran_grey_wash", "mahakaran_cream_wash", WHITE)
    for name, p, q in (("end_n", (x1, y1), (x0, y1)), ("end_s", (x0, y0), (x1, y0)), ("end_w", (x0, y1), (x0, y0)), ("end_e", (x1, y0), (x1, y1))):
        w.section(name)
        # front() looks to the right of its line: turned so that every row looks into the square
        with w.front(q, p) as L:
            x = 0.0
            while x < L - 6:
                wide = min(rng.uniform(9, 22), L - x)
                h, wall = rng.choice((9.5, 12.8, 13.4, 16.5, 17.2, 20.5, 24)), rng.choice(walls)
                floors = int((h - 1.2) / 3.7)
                w.box((x, 0, -.4), (x + wide, 13, h), wall, 0, ("-z", "+y"))
                w.box((x - .1, -.35, h - .15), (x + wide + .1, 0, h + .25), WHITE, 0, ("+y",))
                w.box((x + wide * .3, 4, h), (x + wide * .3 + 3.4, 8, h + 2.8), wall, 0, ("-z", "+y"))
                n = max(2, int(wide / 3.1))
                for f in range(floors):
                    z = .9 + f * 3.7
                    if f == 1:
                        w.box((x, -.9, z - .55), (x + wide, 0, z - .35), WHITE, 0, ("+y",))
                    for i in range(n):
                        c, hw = x + (i + .5) * wide / n, .55 if f else .95
                        o = rng.choice((GREEN, BROWN, "landmark_room", "landmark_room")) if f else rng.choice((GREEN, BROWN, "renew_shutter_oxide"))
                        w.poly([(c - hw, -.03, z), (c + hw, -.03, z), (c + hw, -.03, z + 2.0), (c - hw, -.03, z + 2.0)], o)
                        w.box((c - hw - .15, -.4, z + 2.05), (c + hw + .15, 0, z + 2.15), WHITE, 0, ("+y",))
                x += wide
