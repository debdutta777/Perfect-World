"""Routes of the scripted walks through Rajhansa House (school.sh walk rajhansa <part>): routes_rajhansa.py [part ...]. Plan metres in, X east, Y north.

Parts: first (pictures from the plan's cameras), front, stairs, lifts, rooms, library, halls, grounds, gardens, locked, pushes, moods."""
import math
import os

os.environ["PW_SCHOOL"] = "rajhansa"
import routes as r  # noqa: E402
from routes import D, DOORS, R, at, go, path, shot, side, through  # noqa: E402,F401

CAMS, FH, Z0, TAU, MID = {}, 4.0, 1.25, math.tau, (250, 228)
for name, *v in D["level"]["cameras"]:
    CAMS.setdefault(name, v)
NAV = {(n["block"], n["what"]): n for n in D["level"]["nav"]}
WAYS = {w["name"]: [(x / 100, -y / 100) for x, y in w["at"]] for w in D["walks"]}


def view(name, label=None, settle=3):
    """Stands where a camera of the plan stands and takes its picture, in the game."""
    x, y, z, a, b, c, _ = CAMS[name]
    at(x, y, max(.02, z - 1.65), (a, b), (label or name) + "_place")
    R.append(f"wait {settle} {label or name}_rest")
    shot((x, y), (a, b), label or name, round(math.degrees(math.atan2(c - z, math.hypot(a - x, b - y)))))


def first():
    for n in ("gate", "avenue", "lake", "court", "jewel", "aquatic", "stadium", "field", "courts", "library", "class_xi", "laboratory", "deck_wing_e", "assembly", "dining", "arena", "sports_hall"):
        view(n)


def polar(n, a, q):
    return n["x"] + q * math.cos(a), n["y"] + q * math.sin(a)


def helix(n, floors, name, up=True, pictures=()):
    """Up or down the ribbon stair (kit_campus_any.helix): a circle of two metres, one turn a floor, that ends at the building."""
    start, end = n["ang"] + .54, floors * TAU * 2 - 1.08
    s = [i * .95 for i in range(int(end / .95) + 1)] + [end]
    for i, v in enumerate(s if up else s[::-1]):
        go(*polar(n, start + v / 2, 2.0), f"{name}_{i:03d}")
        if i in pictures:
            shot(polar(n, start + v / 2, 2.0), polar(n, start + v / 2 + 1.2, 2.6), f"{name}_look_{i:03d}", 4)


def front():
    R.append("view first first_view")
    shot((250, -7.5), (250, 120), "01_gate_start", 8)
    path([(250, 0), (250, 10), (250, 26)], "gate")
    shot((250, 26), (250, 200), "02_forecourt", 8)
    path([(250, 46), (241, 61.5), (230, 68), (227, 84)], "to_drive")
    shot((227, 84), (250, 230), "03_drive", 5)
    path([(227.5, 120), (227.5, 150), (228, 182), (238, 190), (250, 194.5)], "drive", "run")
    shot((250, 194.5), (250, 260), "04_over_the_lake", 12)
    path([(250, 200), (250, 209), (244, 215), (238, 219)], "island")
    shot((238, 219), (264, 262), "05_court", 10)
    R.append("view third third_view")
    shot((238, 219), (256, 262), "06_court_third", 5)
    R.append("view first first_again")
    path([(237, 232), (241, 244), (250, 252), (250, 262), (250, 271), (250, 277), (250, 281)], "round_spire", "run")
    shot((250, 281), (200, 262), "07_landing", 6)
    path([(243, 283), (235, 280.5), (231, 275.2), *WAYS["deck_wing_w_0"][-3::-1]], "west_deck")
    shot(WAYS["deck_wing_w_0"][0], WAYS["deck_wing_w_0"][5], "08_west_tip", 4)
    path([*WAYS["deck_wing_w_0"][1:-2], (231, 275.2), (235, 280.5), (243, 283), (250, 285), (250, 291), (250, 297), (250, 320), (250, 342)], "to_library", "run")
    shot((250, 342), (250, 361), "09_library_front", 10)


def stairs():
    for block, label in (("wing_w", "west"), ("wing_e", "east")):
        n = NAV[block, "helix"]
        q = polar(n, n["ang"], 4.9)
        at(*q, Z0, (n["x"], n["y"]), label + "_foot")
        path([polar(n, n["ang"], 3.2), polar(n, n["ang"] + .35, 2.5)], label + "_to_stair")
        helix(n, 3, label + "_up", pictures=(10, 26))
        go(*q, label + "_top")
        shot(q, MID, f"20_{label}_from_the_top", -8)
        path([polar(n, n["ang"], 2.0)], label + "_back")
        helix(n, 3, label + "_down", False)
        path([polar(n, n["ang"] + .35, 2.5), polar(n, n["ang"], 3.2), q], label + "_out")
    n = NAV["arts_house", "helix"]
    at(*polar(n, n["ang"] + 1.0, 5.6), .02, (n["x"], n["y"]), "arts_foot")
    path([polar(n, n["ang"] + .8, 3.4), polar(n, n["ang"] + .54, 2.5)], "arts_to_stair")
    helix(n, 1, "arts_up")
    path([polar(n, n["ang"], 4.9), *WAYS["deck_arts_house_1"][5:]], "arts_deck")
    shot(WAYS["deck_arts_house_1"][-1], WAYS["deck_arts_house_1"][2], "21_arts_deck", 2)


def lifts():
    keys = ("Zero", "One", "Two", "Three")
    for block, label in (("wing_w", "west"), ("wing_e", "east")):
        n = NAV[block, "lift"]
        out, before = polar(n, n["ang"], 4.6), polar(n, n["ang"], 3.1)
        at(*out, Z0, (n["x"], n["y"]), label + "_lobby")
        for f in (2, 1, 3, 0):
            go(*before, f"{label}_before_{f}")
            go(n["x"], n["y"], f"{label}_aboard_{f}")
            R.append(f"key {keys[f]} {label}_to_{f}")
            R.append(f"wait 9 {label}_ride_{f}")
            go(*before, f"{label}_off_{f}")
            go(*out, f"{label}_out_{f}")
            if f == 3:
                shot(out, MID, f"22_{label}_third_floor", -6)


def rooms():
    for name, n in (("class_xi", "30"), ("laboratory", "35")):
        q = min((side(name, 1, 2.0), side(name, -1, 2.0)), key=lambda p: math.dist(p, MID))
        at(*q, Z0 + FH, side(name, 1, 0), name + "_front")
        q = through(name, q, name, f"{n}_{name}_door")
        a, b = side(name, 1, 0), q
        d = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        go(q[0] + d[0] * .8, q[1] + d[1] * .8, name + "_in")
        shot(q, (q[0] + d[0] * 6 + d[1] * 3.0, q[1] + d[1] * 6 - d[0] * 3.0), f"{n}_{name}", 2)
        shot(q, (q[0] + d[0] * 6 - d[1] * 3.0, q[1] + d[1] * 6 + d[0] * 3.0), f"{n}_{name}_b", 2)
        go(*q, name + "_back")
        through(name, q, name + "_out")
    for s, w in (("w", WAYS["deck_wing_w_1"]), ("e", WAYS["deck_wing_e_1"])):
        at(*w[-1 if s == "w" else 0], Z0 + FH, MID, f"deck_{s}_start")
        path(w[::-1] if s == "w" else w, f"deck_{s}", "run")
        e = w[0 if s == "w" else -1]
        shot(e, w[6 if s == "w" else -7], f"36_deck_{s}", 2)
    at(233.5, 283.6, Z0 + 2 * FH, (268, 283.6), "swan_west")
    path([(240, 283.6), (250, 283.6)], "swan")
    shot((250, 283.6), (250, 228), "37_swan_bridge", -4)
    path([(260, 283.6), (266.5, 283.6)], "swan_on")


def library():
    at(250, 344, .02, (250, 361), "library_front")
    q = through("library_south", (250, 344), "library", "40_library_front")
    shot(q, (240, 366), "41_library", 10)
    n = dict(x=241.5, y=359.26, ang=-math.pi / 2)
    path([(246.5, 352.4), (243.4, 354.2), polar(n, n["ang"] + .4, 2.5)], "library_to_stair")
    helix(n, 3, "library_up", pictures=(9, 22))
    path([polar(n, n["ang"], 3.9)], "library_top")
    shot(polar(n, n["ang"], 3.9), (262, 363), "42_library_top", -6)
    path([polar(n, n["ang"], 2.0)], "library_top_back")
    helix(n, 3, "library_down", False)
    path([polar(n, n["ang"] + .4, 2.5), (243.4, 354.2), (248, 353.0), (264.5, 355.5), (265.4, 361), (264.5, 366.6), (250, 367.4), (250, 370.6)], "library_round")
    through("library_north", (250, 370.6), "library_north")


def halls():
    at(182, 343.8, .05, (182, 361), "theatre_front")
    through("assembly_south", (182, 343.8), "theatre", "50_theatre_front")
    path([(182, 352), (182, 361)], "theatre_aisle")
    shot((182, 361), (164, 361), "51_theatre", 4)
    path([(173, 361), (169, 361), (166.6, 361)], "to_stage")
    shot((166.6, 361), (196, 361), "52_from_stage", 2)
    path([(169, 361), (173, 361), (182, 361), (182, 370)], "off_stage")
    through("assembly_north", (182, 370), "theatre_out")
    at(318, 343.8, .05, (318, 361), "dining_front")
    q = through("canteen_south", (318, 343.8), "dining")
    shot(q, (334, 364), "53_dining", 2)
    path([(318, 354), (318, 361), (318, 371)], "dining_walk")
    through("canteen_north", (318, 371), "dining_out")
    at(343.5, 147.4, .05, (343.5, 160), "arena_front")
    q = through("arena_south_west", (343.5, 147.4), "arena", "54_arena_front")
    shot(q, (362, 168), "55_arena", 4)
    path([(343.5, 153.6), (358.5, 155.9), (358.5, 159.6)], "arena_floor")
    shot((358.5, 159.6), (358, 168), "56_arena_ground", 4)
    path([(358.5, 155.9), (352, 152.2), (338.3, 152.2)], "arena_back")
    at(338.3, 154.25, .15, (348, 154.25), "ring_foot")
    path([(342, 154.25), (346, 154.25), (348.9, 154.25), (348.9, 152.5)], "ring_up")
    shot((348.9, 152.5), (360, 168), "57_arena_ring", -12)
    path([(348.9, 154.25), (346, 154.25), (342, 154.25), (338.3, 154.25)], "ring_down")
    at(38, 143.6, .05, (38, 160), "sports_front")
    q = through("sports_south_west", (38, 143.6), "sports")
    shot(q, (62, 172), "58_sports_hall", 4)
    path([(38, 152), (48, 158), (58, 168), (48, 176), (40, 178)], "sports_floor", "run")
    through("sports_north_west", (40, 178), "sports_out")


def grounds_():
    o = lambda pts: [(x + 14, y - 240) for x, y in pts]
    at(168, 129, .02, (110, 80), "track_side")
    path(o([(140, 363), (94, 364), (50, 363), (20, 349), (9.5, 320), (20, 292), (50, 277), (94, 276.5), (140, 277), (168, 292), (180, 320), (168, 349), (140, 363)]), "track", "run")
    path([(120, 127.5), (120, 129.3), (120, 130.6), (120, 131.6), (120, 132.6), (120, 133.5), (120, 134.4)], "stand_up")
    shot((120, 134.4), (110, 80), "60_from_the_stand", -6)
    path([(120, 133.5), (120, 132.6), (120, 131.6), (120, 130.6), (120, 129), (120, 124)], "stand_down")
    shot((120, 110), (110, 134), "61_stand", 6)
    at(92.8, 165, .02, (128, 165), "pool_steps")
    path([(95.6, 165), (99, 165)], "pool_up")
    shot((99, 165), (140, 165), "62_pool", 0)
    path([(99, 150), (128, 149.4), (157, 150), (157, 165), (161, 165), (166, 165)], "pool_round", "run")
    path([(174, 163), (174, 131.5), (200, 130), (226, 130)], "pool_walk", "run")
    at(416, 140, .02, (438, 167), "courts_side")
    path([(412, 150), (430, 158), (450, 176), (466, 158)], "courts", "run")
    shot((466, 158), (420, 176), "63_courts", 2)
    at(386, 470, .02, (386, 507), "hockey_side")
    path([(386, 480), (366, 500), (386, 520), (410, 500)], "hockey", "run")
    at(178, 500, .02, (107, 507), "riding_side")
    shot((178, 500), (110, 507), "64_riding", 0)
    at(37, 222, .05, (37, 207), "pods")
    shot((37, 222), (37, 205), "65_pods", 2)


def gardens():
    at(292, 196.2, .05, (357, 167), "jewel_walk")
    path([(272, 194), (272, 184), (272, 160), (272, 131.5), (300, 130), (330, 130), (342, 136.4), (343.5, 146)], "to_jewel", "run")
    view("jewel", "70_jewel")
    at(84, 200, .05, (84, 300), "west_walk")
    path([(84, 230), (84, 262), (100, 262), (119, 262)], "west_shore", "run")
    shot((119, 262), (180, 255), "71_west_shore", 8)
    path([(124, 262), (150, 262), (165, 262), (171, 262)], "west_causeway")
    shot((171, 262), (200, 262), "72_onto_the_wing", 6)
    at(250, 392, .05, (250, 440), "garden")
    path([(250, 410), (250, 440), (250, 470), (250, 500), (250, 540)], "garden_walk", "run")
    shot((250, 440), (250, 380), "73_garden", 6)
    for x in (144, 356):
        at(x, 196, .05, (x, 217), f"pavilion_{x}")
        path([(x, 199), (x, 206), (x, 211.6), (x, 214.2)], f"to_pavilion_{x}")
        shot((x, 214.2), (250, 250), f"74_pavilion_{x}", 8)
    view("houses", "75_houses")


def locked():
    mid = {"sports": (52, 165), "practice": (357, 167), "rune": (353, 432), "glasshouse": (52, 449), "stables": (203, 514)}
    for i, l in enumerate(D["locked"]):
        x, y, z, t = l["at"]
        x, y, a = x / 100, -y / 100, math.radians(t)
        sides = [(x - math.sin(a) * s * 1.5, y - math.cos(a) * s * 1.5) for s in (1, -1)]
        if "pod gate" in l["message"]:
            q = max(sides, key=lambda p: p[0])
        elif 180 < y < 290 and 150 < x < 350 and z > 200:
            q = min(sides, key=lambda p: math.dist(p, MID))
        elif 400 < y < 440 and x < 190:
            q = min(sides, key=lambda p: p[1])
        elif "hostel" in l["message"]:
            c = min(((37, 281), (57, 256.5), (57, 305.5), (37, 371), (57, 346.5), (57, 395.5), (463, 281), (443, 256.5), (443, 305.5), (463, 371), (443, 346.5), (443, 395.5)), key=lambda c: math.dist(c, (x, y)))
            q = max(sides, key=lambda p: math.dist(p, c))
        else:
            q = max(sides, key=lambda p: math.dist(p, next(v for k, v in mid.items() if k in l["message"])))
        if i < 46 and i % 6 not in (0, 3):       # the same doors on every floor: a third of them
            continue
        at(*q, z / 100 - 1.05, (x, y), f"shut_{i:02d}_place")
        R.append(f"try {round(l['at'][0])} {round(l['at'][1])} shut_{i:02d}")


def pushes():
    places = []
    for s in "we":
        for f in (0, 1, 2):
            w = WAYS[f"deck_wing_{s}_{f}"]
            for j in (1, 6, 12):
                places.append((*w[j], Z0 + f * FH, MID, f"rail_{s}{f}_{j}"))
        n = NAV[f"wing_{s}", "lift"]
        places.append((*polar(n, n["ang"], 3.6), Z0 + 2 * FH, (n["x"], n["y"]), f"lift_field_{s}"))
    places += [(250, 283.6, Z0 + 2 * FH + .17, (250, 270), "swan_side"), (250, 283.6, Z0 + 2 * FH + .17, (250, 300), "swan_side_b"), (250, 284, Z0, (238, 277), "landing_rail"), (144, 212.9, .66, (150, 207), "pavilion_rail"), (222, 240, .64, (205, 250), "island_edge"),
               (250, 211, .64, (250, 228), "spire_bed"), (250, 318, .6, (262, 318), "deck_rail"), (250, 190, .05, (250, 180), "mirror_pool"), (180, 197, .05, (180, 210), "lake_rim"), (20, 30, .02, (0, 15), "fence"), (232, -6, .05, (225, -20), "street"),
               (182, 366, .15, (192, 368), "theatre_seats"), (318, 361, .15, (326, 367), "tables"), (358.5, 159.6, .3, (352, 172), "arena_rocks"), (112, 134.6, 2.53, (112, 140), "stand_back"), (244.4, 354.7, .34, (241.5, 359), "library_stair"),
               (263.5, 355, 12.3, (255, 361), "library_void"), (236, 353.6, 8.3, (246, 361), "library_void_b"), (300, 194, .05, (306, 205), "wave_bed"), (297, 165, .02, (320, 165), "jewel_wall")]
    for x, y, z, look, name in places:
        at(x, y, z, look, name + "_place")
        R.append(f"push {r.yaw((x, y), look)} 6 {name}")


def moods():
    for key, mood in ((None, "day"), ("T", "golden"), ("T", "night")):
        if key:
            R.append(f"key {key} mood_{mood}")
            R.append(f"wait 6 settle_{mood}")
        for n in ("gate", "avenue", "lake", "court", "jewel", "library", "class_xi", "arena"):
            view(n, f"{mood}_{n}", 4)


PARTS = dict(first=first, front=front, stairs=stairs, lifts=lifts, rooms=rooms, library=library, halls=halls, grounds=grounds_, gardens=gardens, locked=locked, pushes=pushes, moods=moods)
if __name__ == "__main__":
    r.write(PARTS, "rajhansa_")
