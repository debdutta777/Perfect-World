"""Where everything stands on the restored riverfront at Fairlie Ghat, 192 m of it. Frame: kit_promenade_lib.py (x downstream, y inland, z up from
the promenade). GROUPS go to the game as they are; THEIRS are pieces of the other kits of the renewed city. The mapped trees keep their places.
"""
import math

from kit_promenade_boat import WIDE
from kit_promenade_cabin import build_ferry
from kit_promenade_hall import build_hall
from kit_promenade_lib import BASTION, DEPTH, WIDE as MODULE
from kit_promenade_stage import build_stage

RIVER = -2.40                                       # the game's river
WEST, EAST = -94.0, 98.0                            # upstream and downstream end
GHATS = ((-26, 6), (18, 7))                         # first x and number of flights
BASTIONS = ((-30, "steps_right"), (14, "steps_both"), (64, "steps_left"))
HALL, GANG, FERRY = (-12.0, 20.0), -30.0, (-24.4, -39.05)
LAWN = 12.4

LAMP, BENCH, BIN = "kit.renewstreet.lamp_lantern", "kit.renewstreet.bench_180", "kit.renewstreet.bin_pair"
RAIN, NEEM, GOLD, COCO, FLAME = "kit.renewtrees.rain_tree_l0", "kit.renewtrees.neem_l0", "kit.renewtrees.radhachura_l0", "kit.trees.coconut_palm_l0", "kit.trees.krishnachura_l0"
# mapped trees (KolkataGeo tile t25_23): x, y in the site's frame, height in metres. Two more stood where the hall is now.
TREES = [(-91, 13.4, 14, RAIN), (-95, 45, 7, NEEM), (-71, 13.4, 16, RAIN), (-77, 44, 8, NEEM), (-70, 44, 9, GOLD), (-58, 24, 10, GOLD), (-41, 13.6, 16, RAIN), (-39, 31.5, 9, NEEM), (-31, 45, 13, RAIN), (-18, 45, 13, RAIN),
         (7, 43, 13, RAIN), (35, 34, 13, RAIN), (53, 15, 12, FLAME), (52, 25, 15, RAIN), (71, 12.8, 5, GOLD), (84, 33, 16, RAIN), (97, 26, 15, RAIN)]


def balus(w, a, c, piers=True):
    """Balustrade from plan point a to c, bays of about 3 m, a pier at every joint."""
    with w.front(a, c) as n:
        k = max(1, round(n / 3))
        for i in range(k):
            w.put("balustrade_300", (i + .5) * n / k, 0, 0, scale=(n / k / 3, 1, 1))
        if piers:
            w.put("balustrade_pier", n, 0)


def build_quay(w):
    w.section("quay")
    abc = "abcbacb"
    walls = [x for x0, x1 in ((WEST, BASTIONS[0][0] - 4), (BASTIONS[2][0] + 4, EAST)) for x in [x0 + 3 + 6 * i for i in range(round((x1 - x0) / 6))]]
    for i, x in enumerate(walls):
        w.put("quay_wall_" + ("ring", "plain", "ladder", "plain")[i % 4], x)
    for x0, n in GHATS:
        for i in range(n):
            w.put("ghat_steps_" + abc[i], x0 + 3 + i * MODULE)
    for x0, xs in ((-26, (6, 18, 30)), (18, (9, 21, 33))):
        for d in xs:
            w.put("ghat_handrail", x0 + d, 0)
    for x, kind in BASTIONS:
        w.put("bastion_" + kind, x)
        q, b = 3.74, -BASTION + .27
        with w.at(x):
            balus(w, (-q, .22), (-q, b), False)
            if x == GANG:                             # an opening for the gangway
                for a, c in ((-q, -1.92), (1.92, q)):
                    w.put("balustrade_200", (a + c) / 2, b, scale=((c - a) / 2, 1, 1))
                w.put("balustrade_pier", -1.92, b)
            else:
                balus(w, (-q, b), (q, b), False)
                w.put("planter_round", 0, -4.0)
            balus(w, (q, b), (q, .22))
    for a, c in ((-1.4, 10.26), (45.0, 60.26)):       # beside the bastions the head of the steps has a balustrade
        w.put("balustrade_pier", a, .22)
        balus(w, (a, .22), (c, .22), False)
    balus(w, (WEST + .3, .22), (BASTIONS[0][0] - 3.74, .22), False)
    balus(w, (BASTIONS[2][0] + 3.74, .22), (EAST - .3, .22))
    for i in range(round((EAST - WEST) / 6)):
        w.put("paving_" + abc[i % 7], WEST + 3 + 6 * i)
    k = 0
    for y, xs in ((DEPTH, range(-31, 12, 6)), (2 * DEPTH, (-31, 11)), (3 * DEPTH, range(-31, 12, 6))):
        for x in xs:
            w.put("paving_" + abc[k % 7], x, y)
            k += 1
    w.put("name_stone", 14, 9.2)
    for x in (-33, -27, 11, 17):
        w.put("bollard", x, -.9 if x < 0 else 1.0)
    for x, y in ((-16.9, 11.2), (-7.1, 11.2)):
        w.put("tub_shrub", x, y, scale=1.15)


def build_garden(w):
    w.section("garden")
    kinds = "abdcabcd"
    beds = [x for x0, x1 in ((WEST, -34), (14, EAST)) for x in [x0 + 3 + 6 * i for i in range(round((x1 - x0) / 6))]]
    for i, x in enumerate(beds):
        w.put("bed_" + kinds[i % 8], x, DEPTH)
        for j in range(3):
            w.put("lawn_600", x, LAWN + 6 * j)
        for j in range(4):
            if 14 < x < 66:
                w.put("grass_patch", x - 2.25 + 1.5 * j, LAWN + .85, .02, 90 * (i + j))
        for s in (-1.5, 1.5):
            w.put("hedge_300", x + s, LAWN + 18.3)
        if i % 2 == 0:
            w.put("royal_palm", x + 1.2, DEPTH + 1.15, .05, 47 * i, 1 + .06 * math.sin(i * 2.1))
        elif i % 4 == 1:
            w.put("fan_palm", x - .4, DEPTH + 1.25, .05, 71 * i, .82 + .10 * math.sin(i))
    for x in (-21.5, -2.5):
        w.put("bed_c", x, 9.4)
    for x, y in ((-29.0, 11.6), (-29.0, 29.4), (11.8, 29.4)):
        w.put("royal_palm", x, y, 0, x * y)
    w.put("fan_palm", 11.8, 11.2, 0, 20, 1.18)


def theirs():
    """Pieces of the other kits: (id, x, y, z, yaw, scale)."""
    out = []
    n = round((EAST - WEST) / 12)
    for i in range(n):
        x = WEST + 6 + 12 * i
        out.append((LAMP, x, 9.35, 0, 90, 1))
        if abs(x - HALL[0]) > 4 and abs(x + 6 - 14) > 3:
            out.append((BENCH, x + 3.4, 9.0, 0, 0, 1))
            out.append((BENCH, x + 8.6, 9.0, 0, 0, 1))
        if i % 3 == 1:
            out.append((BIN, x + 1.3, 9.3, 0, 0, 1))
    for x, _ in BASTIONS:                                           # a lamp on each side of every bastion's mouth
        for s in (-1, 1):
            out.append((LAMP, x + s * 3.1, -7.1 if x != GANG else -5.6, 0, 0, 1))
    out.append((LAMP, 44.0, .5, 0, 90, 1))
    for x in range(-90, -36, 12):
        out.append((LAMP, x, 1.0, 0, 90, 1))
    for x in (74, 86, 97):
        out.append((LAMP, x, 1.0, 0, 90, 1))
    for i, (x, y, h, kind) in enumerate(TREES):
        out.append((kind, x, y, .02, 67 * i, ("height", h)))
    out += [(COCO, -47, 27, .02, 30, ("height", 11)), (COCO, 66.5, 20, .02, 200, ("height", 12)), (COCO, 24, 29, .02, 90, ("height", 10))]
    return out


GROUPS = dict(quay=(build_quay, (0, 0, 0)), garden=(build_garden, (0, 0, 0)), hall=(build_hall, (*HALL, 0)), stage=(lambda w: build_stage(w, RIVER, GANG), (0, 0, 0)), ferry=(build_ferry, (*FERRY, RIVER)))
RAMP = (GANG + 5.6 - 3.0, FERRY[1] + WIDE(1.27) + .06, RIVER + 1.262)        # hinge of the boarding ramp; it leads to the stage and dips 11.9 degrees
