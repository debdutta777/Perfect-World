"""The book street put together: where every stall, house, tree, lamp and rail of the two blocks stands on the real map.

THE LINE [M]. s runs along the mapped street (way 1126641019, College Street) from (-571.4, 3800.5) to (-619.4, 3920.9) metres in game axes,
bearing 201.7 degrees; t is metres to the right of it, to the west. Fronts [M]: college edad19425993 at t = -5.8 for s 40 to 97; dff790164d74
at t = 23; dce8060ad780 at t = 24.2 from s = 90. The street land of the map lies between t = -2 and 13. Map trees stand at s 55, 79, 98.
SECTION [E], 30 m between the fronts: garden and railing 1.6 m, stalls 1.8, walk 5.2, roadway of setts 9.0 (t 3 to 12) with two tracks 3 m
apart, walk 7.8 with trees, stalls 1.8, verandas 2.35. The mapped line itself is drawn about 7.5 m east of the middle of that roadway, so
the renewed roadway needs an overlay for s 0 to 130 (reported, not done here).
THE ROW: the two galleries from s = 90.35 dress the mapped front of dce8060ad780 (25.5 m, 14 m high [M]). The four houses between s = 42.5
and 82.5 are an infill [N]: the map has a lawn there. RENEWED_CITY 2.3 allows infill at the neighbour's cornice height; without the owner's
yes leave them out, the stalls then stand before the garden railing.
Pieces of other families are named by their id in EXTRA and never copied."""
import math
import random

from mathutils import Vector

import kit_bookstreet_college as college
import kit_bookstreet_mansions as mansions
import kit_bookstreet_stall as st
from kit_landmark_lib import PI, lerp, make
from kit_landmark_parts import bar_rail

A, B = (-571.4, 3800.5), (-619.4, 3920.9)
_L = math.dist(A, B)
U = ((B[0] - A[0]) / _L, (B[1] - A[1]) / _L)                  # game axes: X east, Y south
N = (-U[1], U[0])
ORIGIN = (68.7, 7.5)                                           # s, t of the pivot of the whole street
PATH = .17                                                    # paving above the setts
ROAD = (3.0, 12.0)
TRACKS = (6.0, 9.0)
TO_WEST, TO_EAST = math.degrees(math.atan2(N[0], N[1])), math.degrees(math.atan2(-N[0], -N[1]))    # yaw of a front that looks west / east


def game(s, t):
    return A[0] + U[0] * s + N[0] * t, A[1] + U[1] * s + N[1] * t


PIVOT = game(*ORIGIN)


def local(s, t):
    x, y = game(s, t)
    return x - PIVOT[0], PIVOT[1] - y


# ------------------------------------------------------------ pieces of the ground and the garden
CELLS = {"a": (0, 0), "b": (1, 0), "c": (0, 1), "d": (1, 1)}   # the leaf sheets hold four twigs


def twig(b, foot, along, face, size, cell, mat="renew_leaf_herb"):
    u, f = Vector(along).normalized(), Vector(face)
    r = u.cross(f).normalized()
    p, c = Vector(foot), CELLS[cell]
    pts = [p - r * size / 2, p + r * size / 2, p + r * size / 2 + u * size, p - r * size / 2 + u * size]
    u0, v0 = c[0] * .5 + .004, 1 - (c[1] + 1) * .5 + .004
    b.add([tuple(q) for q in pts], [(0, 1, 2, 3)], mat, [[(u0, v0), (u0 + .492, v0), (u0 + .492, v0 + .492), (u0, v0 + .492)]])


def hedge(length=2.0, h=.95, d=.55):
    """A clipped hedge: twigs standing out of a dark core on every side."""
    def near(b):
        r = random.Random(5)
        b.box((-length / 2 + .03, -d / 2 + .09, 0), (length / 2 - .03, d / 2 - .09, h - .12), "renew_soil", 0)
        for i in range(int(520 * length / 2)):
            q, x = r.random(), r.uniform(-length / 2, length / 2)
            if q < .42:
                p, n = (x, -d / 2 + .10, r.uniform(.0, h - .15)), (0, -1, .1)
            elif q < .62:
                p, n = (x, d / 2 - .10, r.uniform(.0, h - .15)), (0, 1, .1)
            else:
                p, n = (x, r.uniform(-d / 2 + .06, d / 2 - .06), h - .19), (0, 0, 1)
            n = Vector(n)
            along = n * r.uniform(.5, 1.0) + Vector((r.gauss(0, .5), r.gauss(0, .5), r.uniform(.1, .8)))
            twig(b, p, along, n + Vector((r.gauss(0, .5), r.gauss(0, .5), r.gauss(0, .4))), r.uniform(.15, .22), r.choice("abc"))
    return make(f"hedge_{round(length * 100)}", near, lambda b: b.box((-length / 2, -d / 2, 0), (length / 2, d / 2, h), "renew_leaf_herb"))


def garden_edge():
    """Low wall of pink stone with a spear railing, 2.00 m; the walk is at -Y."""
    def near(b):
        b.box((-1.0, -.14, -.05), (1.0, .14, .40), "bookstreet_pink_stone", .01)
        b.box((-1.0, -.17, .38), (1.0, .17, .46), "landmark_dressing", .015)
    return make("garden_wall_200", near, lambda b: b.box((-1.0, -.15, 0), (1.0, .15, 1.2), "bookstreet_pink_stone"))


def slab(name, w, d, mat, band=None, thick=.16):
    """Four metres of paving, d deep from the kerb line (y = 0) backwards; band: a darker border stone course."""
    def near(b):
        y = 0
        if band:
            b.poly([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, band, 0), (-w / 2, band, 0)], "renew_granite", (0, 1))
            y = band
        n = max(1, round(d / 2))
        for i in range(2):
            for j in range(n):
                x0, x1, y0, y1 = -w / 2 + w / 2 * i, -w / 2 + w / 2 * (i + 1), lerp(y, d, j / n), lerp(y, d, (j + 1) / n)
                b.poly([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], mat, (0, 1))
        b.poly([(-w / 2, 0, -thick), (w / 2, 0, -thick), (w / 2, 0, 0), (-w / 2, 0, 0)], "renew_granite")
    return make(name, near, near)


def info_post():
    """A slim post for news and tram times: iron frame, teak back, a dark panel the game may light under 80 cd/m2."""
    def near(b):
        b.box((-.42, -.16, 0), (.42, .16, .10), "renew_granite", .012)
        b.box((-.36, -.085, .10), (.36, .085, 2.15), st.IRON, .018)
        b.box((-.31, -.095, .62), (.31, -.08, 2.05), "renew_shutter_darkteak", .006)
        b.poly([(-.28, -.097, .66), (.28, -.097, .66), (.28, -.097, 2.01), (-.28, -.097, 2.01)], "sign_face")
        b.sweep([(-.39, -.10), (.39, -.10), (.39, .10), (-.39, .10)], [(0, 2.15), (.03, 2.17), (.03, 2.21), (0, 2.24)], st.IRON, True)
        b.poly([(-.39, -.10, 2.24), (.39, -.10, 2.24), (.39, .10, 2.24), (-.39, .10, 2.24)], st.IRON, (0, 1))
    return make("info_post", near, lambda b: b.box((-.36, -.09, 0), (.36, .09, 2.2), st.IRON))


# ------------------------------------------------------------ the plan
EXTRA = []                                                    # (piece id of another family, s, t, height, yaw), filled by build()


def extra(pid, s, t, z=PATH, yaw=0.0):
    EXTRA.append((pid, s, t, z, yaw))


def put_at(b, s, t, yaw, z=PATH):
    x, y = local(s, t)
    return b.at(x, y, z, yaw)


STALLS_WEST = [(44.6, 3, 1), (48.8, 3, 1), (53.0, 3, 1), (57.4, 3, 1), (61.6, 3, 1), (64.6, 1, 1), (67.6, 3, 1), (72.0, 3, 0), (76.2, 3, 1), (80.4, 3, 1), (84.6, 3, 1)]      # s, bays, open
STALLS_EAST = [(45.0, 3, 1), (48.8, 3, 1), (55.6, 3, 1), (81.4, 3, 1), (85.2, 3, 1), (91.4, 3, 0), (95.2, 3, 1)]
ROW = [("gallery", 42.5, None, "infill"), ("quoins", 55.12, None, "infill"), ("arcade", 63.54, None, "infill"), ("quoins", 74.06, "renew_lime_straw", "infill"),
       ("gallery", 90.35, "renew_lime_white", "dce8060ad780"), ("gallery", 102.97, "renew_lime_rose", "dce8060ad780")]     # house, s of its north end, wall, what it stands for
TREES = [("rain_tree_l0", 55.2, 13.8, 20), ("rain_tree_l0", 78.7, 13.8, 140), ("neem_l0", 97.9, 13.8, 60), ("radhachura_l0", 110.0, 13.8, 10), ("neem_l0", 122.0, 13.8, 200),
         ("neem_l0", 66.6, 13.8, 300), ("radhachura_l0", 100.5, 1.5, 80), ("neem_l0", 111.5, 1.5, 30), ("rain_tree_l0", 124.0, 1.5, 250), ("neem_l0", 27.0, .8, 170), ("radhachura_l0", 88.0, 1.4, 15)]
FROM, TO = 0, 132
TRAM = (62.0, 6.0)                                              # where a tram stands in the pictures


def ground(b):
    for s in range(FROM, TO, 4):
        c = s + 2
        with put_at(b, c, ROAD[0], TO_WEST, PATH):             # the kerb line faces the road
            b.put(slab("pave_east_400", 4.0, 5.2 + 3.6 - .0, "renew_sandstone_flag", .5), group="ground")
        with put_at(b, c, ROAD[1], TO_EAST, PATH):
            b.put(slab("pave_west_400", 4.0, 12.4, "renew_sandstone_flag", .5), group="ground")
        for t0, t1 in ((ROAD[0], TRACKS[0] - 1.35), (TRACKS[0] + 1.35, TRACKS[1] - 1.35), (TRACKS[1] + 1.35, ROAD[1])):
            with put_at(b, c, t0, TO_EAST, 0):
                b.put(slab(f"setts_400_{round((t1 - t0) * 100)}", 4.0, t1 - t0, "renew_sett", None, .05), group="ground")
        for k in (1, 3):
            extra("kit.renewstreet.kerb_200", s + k, ROAD[0] - .06, 0, TO_WEST); extra("kit.renewstreet.kerb_200", s + k, ROAD[1] + .06, 0, TO_EAST)
            for t in TRACKS:
                extra("kit.renewstreet.track_sett_straight", s + k + 1, t, 0, TO_EAST)


def furniture(b):
    for s, bays, is_open in STALLS_WEST:
        with put_at(b, s, 20.7, TO_EAST):
            st.stall(b, int(s * 10), bays, bool(is_open))
    for s, bays, is_open in STALLS_EAST:
        with put_at(b, s, -3.0, TO_WEST):
            st.stall(b, int(s * 10) + 1, bays, bool(is_open))
    for s, t, yaw in ((69.9, 19.6, TO_EAST), (52.2, -2.2, TO_WEST), (88.3, -2.2, TO_WEST)):
        with put_at(b, s, t, yaw):
            st.overflow(b, int(s))
    for s0, s1 in ((40.4, 60.4), (77.4, 97.4)):                # the college garden on both sides of its steps
        n = round((s1 - s0) / 2)
        for i in range(n):
            with put_at(b, s0 + 1 + 2 * i, -4.30, TO_WEST):
                b.put(garden_edge(), group="garden"); b.put(bar_rail(2.0, .85, st.IRON, True, .125), 0, 0, .44, group="garden"); b.put(hedge(), 0, .62, 0, group="garden")
        for s in (s0, s1):
            with put_at(b, s, -4.30, TO_WEST):
                b.put(make("garden_pier", lambda m: (m.box((-.22, -.22, 0), (.22, .22, 1.45), "bookstreet_pink_stone", .015), m.box((-.28, -.28, 1.43), (.28, .28, 1.56), "landmark_dressing", .02),
                                                     m.lathe([(.12, 1.56), (.12, 1.6), (.07, 1.63), (.17, 1.74), (.2, 1.86), (.15, 1.98), (.001, 2.05)], "landmark_dressing", 18))), group="garden")
    for s in (36, 53, 70, 87, 104, 121):
        extra("kit.renewstreet.lamp_lantern", s, 2.2)
    for s in (43, 60.5, 73, 90, 107, 124):
        extra("kit.renewstreet.lamp_lantern", s, 12.8)
    for s in (57.6, 74.5, 107.5):
        extra("kit.renewstreet.bench_180", s, 1.9, PATH, TO_EAST)
    for s in (49.0, 62.8, 84.0, 93.0, 116.0):
        extra("kit.renewstreet.bench_180", s, 13.0, PATH, TO_WEST)
    for s, t in ((59.4, 1.9), (51.0, 13.0), (95.2, 13.0)):
        extra("kit.renewstreet.bin_pair", s, t, PATH, TO_EAST if t < 7 else TO_WEST)
    for s in (33, 63, 93, 123):                                # overhead line of the tram: spans every 30 m, poles at t = 0.5 and 14.5
        extra("kit.transit.wire_span_double", s, 7.5, 0, TO_EAST)
        for k in range(3):
            for t in TRACKS:
                extra("kit.transit.wire_contact_10m", s + 10 * k, t, 0, TO_WEST)
    extra("kit.renewstreet.water_tap", 98.9, -2.6, PATH, TO_WEST)
    for s, t in ((61.9, -4.6), (75.6, -4.6)):
        extra("kit.renewstreet.planter_pot", s, t)
    with put_at(b, 63.2, 1.9, TO_WEST - 90):
        b.put(info_post())
    for pid, s, t, turn in TREES:
        extra("kit.renewtrees." + pid, s, t, PATH, turn)
        extra("kit.renewstreet.tree_grille_150", s, t, PATH + .002, TO_EAST)


def row_places():
    """[(house, x, y, z, yaw, wall surface or None, mapped building or infill)] in the street's own axes. The pivot of a house is its south end."""
    out = []
    for name, s, wall, stands_for in ROW:
        x, y = local(s + mansions.WIDTH[name], 24.2)
        out.append((name, x, y, PATH, TO_EAST, wall, stands_for))
    return out


def college_place():
    return college.PIVOT[0] - PIVOT[0], PIVOT[1] - college.PIVOT[1], PATH


def build(b):
    EXTRA.clear()
    ground(b)
    furniture(b)


def cam(s, t, z, s2, t2, z2, **more):
    return dict(cam=(*local(s, t), z), look=(*local(s2, t2), z2), **more)


SUN = (238, 44)                                               # afternoon, from the south-west: the college is lit, the row is in soft shade
VIEWS = dict(
    target=cam(27.0, 13.4, 1.95, 60.0, 8.1, 3.9, lens=26, sun=SUN, reach=62), stalls=cam(41.0, 17.6, 1.82, 55.0, 20.2, 1.9, lens=26, sun=SUN, reach=24), counter=cam(48.2, 17.3, 1.80, 53.6, 21.2, 1.35, lens=26, sun=SUN, reach=14),
    college=cam(58.0, 14.5, 1.9, 70.0, -5.8, 6.8, lens=20, sun=SUN, reach=40), east=cam(39.0, 1.0, 1.85, 50.0, -3.4, 1.8, lens=26, sun=SUN, reach=25), balcony=cam(48.0, 21.9, 5.9, 80.0, 4.0, 4.6, lens=24, sun=SUN, reach=50),
    north=cam(118.0, 13.2, 1.95, 80.0, 9.5, 3.8, lens=26, sun=SUN, reach=62), air=cam(8.0, 34.0, 32.0, 70.0, 6.0, 3.0, lens=30, sun=SUN, reach=90))
