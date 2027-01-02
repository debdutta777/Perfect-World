"""Writes the routes of the scripted walks through Lalkuthi (walk.ps1 -Part <name>): routes.py [part ...], default all. Plan metres in, X east, Y north.

Parts: front (gate, court, tower hall), stairs (the hanging stair up to the roof and down), lifts, rooms (class XI, laboratory, decks, bridges), library, halls
(assembly, canteen, arena, sports), grounds (track, field, nets, courts, pool, garden, pond), locked (every door that stays shut), pushes, moods.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "..", "..", "..", "..", "Tools", "Art", "landmarks", os.environ.get("PW_SCHOOL", "lalkuthi") + "_place.json"), encoding="utf-8"))
OUT = "D:/PWWork/schools/campus"
DOORS = {d["id"].split(".")[-1]: d for d in D["doors"]}
TAU, CX, CY, A, B, Z0, FH = math.tau, 150.0, 156.0, 34.0, 22.0, .30, 4.0
R = []


def cm(p):
    return round(p[0] * 100), round(-p[1] * 100)


def go(x, y, name, verb="walk"):
    R.append(f"{verb} {cm((x, y))[0]} {cm((x, y))[1]} {name}")


def path(points, name, verb="walk"):
    for i, p in enumerate(points):
        go(p[0], p[1], f"{name}_{i}", verb)


def yaw(a, b):
    a, b = cm(a), cm(b)
    return round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1)


def shot(a, b, name, pitch=0):
    R.append(f"shot {yaw(a, b)} {pitch} {name}")


def at(x, y, z, look, name):
    R.append(f"at {cm((x, y))[0]} {cm((x, y))[1]} {round(z * 100)} {yaw((x, y), look)} {name}")


def side(name, s, off=1.4):
    r = DOORS[name]
    a = math.radians(r["at"][3])
    c = r["at"][0] + math.cos(a) * r["leaf"], r["at"][1] + math.sin(a) * r["leaf"]
    return (c[0] - math.sin(a) * s * off * 100) / 100, -(c[1] + math.cos(a) * s * off * 100) / 100


def through(name, here, label, picture=None):
    """To the door, open it, through, close it behind. Returns the place behind it."""
    p, q = side(name, 1), side(name, -1)
    if math.dist(q, here) < math.dist(p, here):
        p, q = q, p
    i = DOORS[name]["id"]
    if picture:                                            # from a few steps back, where a visitor first sees the door
        far = side(name, 1, 2.5 if os.environ.get("PW_SCHOOL") == "rajhansa" else 3.0 if name in ("class_xi", "laboratory") else 6.0), side(name, -1, 2.5 if os.environ.get("PW_SCHOOL") == "rajhansa" else 3.0 if name in ("class_xi", "laboratory") else 6.0)
        e = min(far, key=lambda v: math.dist(v, here))
        go(*e, label + "_approach")
        shot(e, q, picture, 4)
    go(*p, label + "_before")
    R.append(f"door {i} open {label}_open")
    go(*q, label + "_through")
    R.append(f"door {i} close {label}_close")
    return q


def P(share, b):
    return CX + A * share * math.cos(b), CY + B * share * math.sin(b)


def ellipse(cx, cy, a, b, start):
    """Same as kit_campus.round_curve: a place on the ellipse s metres on from the start."""
    n = 1440
    q = [(cx + a * math.cos(start + TAU * i / n), cy + b * math.sin(start + TAU * i / n)) for i in range(n + 1)]
    run = [0.0]
    for u, v in zip(q, q[1:]):
        run.append(run[-1] + math.dist(u, v))

    def f(s):
        s %= run[-1]
        i = next(i for i, r in enumerate(run) if r >= s)
        i = max(1, i)
        t = (s - run[i - 1]) / (run[i] - run[i - 1])
        return q[i - 1][0] + (q[i][0] - q[i - 1][0]) * t, q[i - 1][1] + (q[i][1] - q[i - 1][1]) * t
    return f


PER, RUN, FLAT = 10.1, 8.2, 1.9


def landing(f, n, out=1.9):
    """The middle of the flat part at the head of flight n, and the floor beside it (floors lie to the right of the way up)."""
    s = n * PER + RUN + FLAT / 2
    m, a, b = f(s), f(s - .5), f(s + .5)
    d = math.dist(a, b)
    return m, (m[0] + (b[1] - a[1]) / d * out, m[1] - (b[0] - a[0]) / d * out)


def climb(f, floors, name, up=True, pictures=()):
    end = floors * PER - FLAT / 2
    s = [-.9] + [i * .95 for i in range(1, int(end / .95))] + [end]
    for i, v in enumerate(s if up else s[::-1]):
        go(*f(v), f"{name}_{i:03d}")
        if i in pictures:
            shot(f(v), f(v + 3), f"{name}_look_{i:03d}", 4)


TOWER = ellipse(CX, CY, 7.75, 4.55, math.radians(200))
LIB = ellipse(150, 202, 6.40, 6.40, math.radians(-65))


def front():
    R.append("view first first_view")
    shot((150, -7.5), (150, 90), "01_gate_start", 6)
    path([(150, 0), (150, 10), (150, 26)], "gate")
    shot((150, 26), (150, 92), "02_forecourt", 8)
    shot((150, 26), (124, 32), "03_gatehouse", 3)
    path([(150, 46), (144, 62), (128, 74)], "to_court", "run")
    shot((128, 74), (150, 156), "04_court", 8)
    R.append("view third third_view")
    shot((128, 74), (150, 156), "05_court_third", 4)
    R.append("view first first_again")
    path([(126, 92), (131, 112), (143, 121), (144, 126), (146, 131), (146, 137)], "round_spire", "run")
    shot((146, 137), (150, 156), "06_tower_foot", 20)
    path([(144.1, 141.5), (144.1, 146.0), (148.6, 146.0), (150, 146.2)], "lobby")
    shot((150, 146.2), (150, 156), "07_stairwell", 24)
    path([(150, 149.0), (157, 150.9), (160.9, 154), (163, 156), (166, 156), (172, 153), (172, 149), (166, 142)], "hall_east")
    shot((166, 142), (140, 158), "08_hall", 2)
    path([(172, 148), (177, 155), (172, 166), (160, 172), (150, 173), (140, 172), (128, 166), (122.5, 156), (128, 146), (134, 140.5)], "hall_round", "run")
    shot((134, 140.5), (150, 92), "09_out_to_court", 4)


def stairs():
    at(150, 146.2, Z0, (150, 156), "lobby_start")
    path([(150, 148.8), (144.5, 151.0), (141.9, 155.8)], "to_stair")
    climb(TOWER, 8, "up", pictures=(12, 44))
    m, o = landing(TOWER, 7)
    path([o, (150, 149.3), (150, 145.6)], "roof_out")
    shot((150, 145.6), (150, 92), "20_roof_to_spire", -8)
    path([(145, 146.4), (141.5, 146.0), (137, 148.3), (132.3, 156)], "roof_walk")
    shot((132.3, 156), (118, 166), "21_roof_garden", 2)
    path([(137, 148.3), (141.5, 146.0), (145, 146.4), (150, 146.6), (150, 149.3), o], "roof_back")
    climb(TOWER, 8, "down", False)
    path([(141.0, 156.0), (141.6, 151.8), (146, 149.3), (150, 148.8), (150, 146.2)], "stair_out")


def lift_in(dx, name):
    go(CX + dx, 145.9, name + "_before")
    go(CX + dx, 143.2, name + "_aboard")


def lifts():
    keys = ("Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight")
    at(150, 146.2, Z0, (150, 156), "lobby_start")
    lift_in(-2.8, "west")
    for f in (1, 3, 8, 5, 0, 2, 4, 6, 7):
        R.append(f"key {keys[f]} west_to_{f}")
        R.append(f"wait {13 if f in (8, 0) else 9} ride_to_{f}")
        go(CX - 2.8, 145.95, f"west_out_{f}")
        go(CX, 146.0, f"west_lobby_{f}")
        if f in (3, 8):
            shot((CX, 146.0), (CX, 92), f"22_from_floor_{f}", -6)
        lift_in(-2.8, f"west_again_{f}")
    go(CX - 2.8, 145.95, "west_done")
    go(CX + 2.8, 145.95, "east_closed")
    R.append("try 15280 -14502 east_call")
    R.append("wait 9 east_comes")
    go(CX + 2.8, 143.2, "east_aboard")
    shot((CX + 2.8, 143.2), (CX + 2.8, 92), "23_aboard", -4)
    R.append("try 15280 -14400 east_ride")
    R.append("wait 8 east_rides")
    go(CX + 2.8, 145.95, "east_out")


def rooms():
    at(150, 146.0, Z0 + FH, (150, 156), "first_floor")
    path([(153.4, 145.95), (156.9, 143.0), (160.9, 138.9), (162.6, 139.6)], "to_deck")
    q = through("class_xi", (162.2, 139.7), "class_xi", "30_class_door")
    shot(q, (161, 147), "31_class_xi", 2)
    path([(q[0] - .9, q[1] + 1.7)], "class_in")
    shot((q[0] - .9, q[1] + 1.7), (170, 145.5), "32_class_back", 2)
    go(*q, "class_back")
    through("class_xi", q, "class_xi_out")
    far = [P(.845, t) for t in (-1.00, -.8, -.55, -.3, 0, .3, .6, .9, 1.15, 1.35)]
    path(far, "deck_east")
    shot(far[-1], far[-3], "33_deck", 2)
    path([P(.845, math.pi / 2), *[P(.845, math.pi - t) for t in (1.35, 1.15, .9, .6, .3, 0, -.3, -.55, -.8, -1.0)]], "deck_west", "run")
    q = through("laboratory", P(.845, math.pi + 1.05), "laboratory", "34_lab_door")
    shot(q, (139.5, 147), "35_laboratory", 2)
    go(q[0] + .6, q[1] + 1.5, "lab_in")
    shot((q[0] + .6, q[1] + 1.5), (130, 146.5), "36_lab_back", 2)
    go(*q, "lab_back")
    through("laboratory", q, "laboratory_out")
    path([(137.4, 139.6), (139.1, 138.9), (143.1, 143.0), (146.6, 145.95), (150, 146.0)], "back_to_lobby")
    at(104.5, 133.0, Z0 + 3 * FH + .15, (122, 146), "west_bridge_end")
    for name, pts in (("bridge_west", [(108, 135.8), (114, 140.0), (121, 145.2), (124.0, 147.0)]),):
        path(pts, name)
    shot((124.0, 147.0), (104, 134), "37_bridge", -2)
    at(150, 176.0, Z0 + 2 * FH + .18, (150, 186), "north_bridge_end")
    path([(150, 180), (150, 183.6)], "bridge_north")
    shot((150, 183.6), (150, 200), "38_library_door", 4)


def library():
    at(150, 182.5, .32, (150, 200), "library_front")
    q = through("library_south", (150, 182.5), "library", "40_library_front")
    shot(q, (150, 205), "41_library", 16)
    path([(147.5, 193.8), (142.6, 197.2), (141.4, 202), (143.5, 208.2), (150, 210.8), (156.5, 208.2), (158.6, 202), (156.2, 195.6)], "library_round")
    s = (150 + 6.4 * math.cos(math.radians(-74)), 202 + 6.4 * math.sin(math.radians(-74)))
    path([(150.5, 194.2), s], "library_to_stair")
    climb(LIB, 3, "library_up", pictures=(9, 19))
    m, o = landing(LIB, 2, 1.7)
    path([o], "library_top")
    shot(o, (150, 202), "42_library_top", -14)
    path([m], "library_top_back")
    climb(LIB, 3, "library_down", False)
    path([(151.2, 194.4), (150, 187.2)], "library_out")
    through("library_south", (150, 187.2), "library_leave")
    at(150, 183.9, Z0 + 2 * FH + .18, (150, 200), "upper_door")
    q = through("library_bridge", (150, 183.9), "library_upper")
    path([(147.4, 193.2), (142.2, 197.5), (141.2, 202)], "library_upper_walk")
    shot((141.2, 202), (154, 204), "43_library_second", 2)
    at(150, 221.5, .32, (150, 200), "library_north_front")
    through("library_north", (150, 221.5), "library_north")


def halls():
    at(36, 57.5, .08, (36, 75), "assembly_front")
    q = through("assembly_south", (36, 57.5), "assembly", "50_assembly_front")
    path([(36, 66), (36, 75)], "assembly_aisle")
    shot((36, 75), (18, 75), "51_assembly", 4)
    path([(27, 75), (22, 75), (20, 77)], "to_stage")
    shot((20, 77), (50, 75), "52_from_stage", 0)
    path([(22, 75), (27, 75), (36, 75), (36, 84)], "off_stage")
    through("assembly_north", (36, 84), "assembly_out")
    at(36, 104, .08, (36, 116), "canteen_front")
    q = through("canteen_south", (36, 104), "canteen")
    shot(q, (49, 117), "53_canteen", 0)
    path([(36, 112), (36.5, 116), (47.5, 113.5), (47.5, 119), (36.5, 116.2), (36, 121)], "canteen_walk")
    through("canteen_north", (36, 121), "canteen_out")
    at(21.5, 138, .08, (21.5, 150), "arena_front")
    q = through("arena_south_west", (21.5, 138), "arena", "54_arena_front")
    shot(q, (40, 158), "55_arena", 4)
    path([(21.5, 143.6), (36.5, 145.9), (36.5, 150), (36.5, 156)], "arena_floor")
    shot((36.5, 156), (26, 161), "56_arena_ground", 6)
    path([(36.5, 150), (36.5, 145.0), (53.5, 144.6), (54.2, 143.4)], "arena_to_door")
    # the flight to the watching ring: south-west one, x from 17.4 to 26 at y 144.25
    at(16.3, 144.25, .15, (26, 144.25), "ring_foot")
    path([(20, 144.25), (24, 144.25), (26.9, 144.25), (26.9, 142.6), (34, 142.2), (44, 142.2)], "ring_up")
    shot((44, 142.2), (34, 160), "57_arena_ring", -10)
    path([(34, 142.2), (26.9, 142.6), (26.9, 144.25), (24, 144.25), (20, 144.25), (16.3, 144.25)], "ring_down")
    at(252, 58, .08, (252, 75), "sports_front")
    q = through("sports_south_west", (252, 58), "sports")
    shot(q, (276, 86), "58_sports_hall", 4)
    path([(252, 66), (262, 72), (272, 82), (262, 90), (254, 92)], "sports_floor", "run")
    through("sports_north_west", (254, 92), "sports_out")


def grounds_():
    at(150, 265, .02, (120, 300), "field_edge")
    path([(140, 272), (120, 276.5), (94, 276.5), (50, 277), (20, 292), (9.5, 320), (20, 349), (50, 363), (94, 364), (140, 363), (168, 349), (180, 320), (168, 292), (140, 277)], "track", "run")
    shot((140, 277), (94, 320), "60_field", 2)
    path([(120, 300), (94.5, 320.5), (70, 330)], "pitch", "run")
    shot((70, 330), (150, 200), "61_field_to_tower", 6)
    at(190, 358, .02, (210, 358), "nets")
    path([(194, 357.9), (194, 365), (212, 366), (212, 350), (194, 350)], "round_nets")
    shot((194, 350), (212, 360), "62_cricket", 2)
    at(50, 223, .06, (50, 241), "courts")
    path([(50, 228), (32, 241), (32, 252), (50, 250), (50, 236), (68, 229)], "courts_walk", "run")
    shot((68, 229), (30, 248), "63_courts", 2)
    at(219, 238, .02, (240, 238), "pool_steps")
    path([(222.4, 238), (226.8, 238)], "pool_up")
    shot((226.8, 238), (262, 236), "64_pool", -4)
    path([(226.6, 245), (232, 250), (262, 249.4), (275.5, 246), (275.5, 232), (275.5, 226.3), (262, 226.3), (227.6, 226.6)], "pool_round", "run")
    path([(226.8, 238.9), (231, 238.9), (236, 238.9), (250, 238.9), (268, 238.9), (272.5, 238.9), (275.6, 238.9)], "through_the_water")
    path([(280.5, 238), (284, 238)], "pool_down")
    at(138, 224, .02, (150, 240), "pond_side")
    shot((138, 224), (158, 246), "65_pond", -2)
    path([(123, 224), (122, 213.4), (100, 213.6), (76, 214), (70, 206), (70, 180), (70, 150), (70, 120), (70, 90), (70, 50)], "garden_walk", "run")
    shot((70, 50), (72, 120), "66_west_walk", 2)
    path([(74, 47), (110, 47), (150, 47), (190, 47), (226, 47), (230, 52), (230, 90), (230, 130), (230, 180), (230, 206)], "east_walk", "run")
    shot((230, 206), (228, 150), "67_east_walk", 4)
    at(240, 31, .06, (258, 34), "pod_stop")
    shot((240, 31), (258, 32), "68_pods", 2)


def locked():
    for i, l in enumerate(D["locked"]):
        x, y, z, t = l["at"]
        a = math.radians(t)
        # the side that can be reached: away from the middle of the building
        best = None
        for s in (1, -1):
            q = (x / 100 - math.sin(a) * s * 1.5, -(y / 100 + math.cos(a) * s * 1.5))
            if 118 < x / 100 < 182 and 134 < -y / 100 < 178:
                score = math.hypot((q[0] - CX) / A, (q[1] - CY) / B)
            elif "gatehouse" in l["message"]:
                score = q[0]
            elif "wing" in l["message"]:
                score = math.dist(q, (150, 92))          # the wings' doors are on the outer side
            elif "pod gate" in l["message"]:
                score = q[1]
            else:
                mid = {"sports": (266, 79), "practice": (35, 157), "rune": (264, 121), "glasshouse": (261, 154), "hostel": (35, 197), "boarders": (264, 191)}
                c = next(v for k, v in mid.items() if k in l["message"])
                score = math.dist(q, c)
            if best is None or score > best[0]:
                best = (score, q)
        if 10 <= i < 69 and i % 10 not in (1, 5, 8):   # the same door on every floor: a third of them, and all of the first
            continue
        q = best[1]
        at(*q, z / 100 - (1.18 if "upper rooms" in l["message"] else 1.05), (x / 100, -y / 100), f"shut_{i:02d}_place")
        R.append(f"try {round(x)} {round(y)} shut_{i:02d}")


def inside_rail(f, b, back=2.3):
    """A place on the deck of floor f, a step inside its rail (deck_line in kit_campus_lalkuthi.py), and one outside in the same direction."""
    r = max(1.03 + .075 * math.sin(2 * b + f * .62 + .5) + .035 * math.sin(3 * b - f * .8) - .010 * f, .945)
    e = P(r, b)
    d = math.hypot((e[0] - CX) / A ** 2, (e[1] - CY) / B ** 2)
    n = (e[0] - CX) / A ** 2 / d, (e[1] - CY) / B ** 2 / d
    return (e[0] - n[0] * back, e[1] - n[1] * back), (e[0] + n[0] * 4, e[1] + n[1] * 4)


def pushes():
    """Ten seconds of running and jumping against what could hold or drop a body."""
    places = [(*inside_rail(f, t)[0], Z0 + f * FH, inside_rail(f, t)[1], f"rail_{f}_{i}") for f in (1, 4, 7) for i, t in enumerate((-.6, .4, 1.3, 2.4, 3.6))]
    places += [(150, 145.95, Z0 + 3 * FH, (147.2, 143), "lift_field"), (150, 145.95, Z0 + 3 * FH, (152.8, 143), "lift_field_b"), (150, 149.2, Z0 + 5 * FH, (150, 156), "void"), (150, 180, Z0 + 2 * FH + .35, (153, 180), "bridge_side"),
               (114, 140.0, Z0 + 3 * FH + .35, (116, 137), "bridge_side_b"), (150, 128, 0, (150, 133.6), "bell"), (150, 72, .07, (150, 92), "spire_pool"), (130, 92, .07, (150, 92), "spire_pool_b"), (120, 100, .07, (108, 102), "court_bed"),
               (128, 18, .06, (132, 18), "cycles"), (124, 40, .05, (124, 32), "gatehouse"), (190, -6, .05, (200, -20), "street"), (36, 70, .14, (28, 66), "seats"), (36, 117, .14, (30, 121), "tables"), (36.5, 155, .31, (26, 161), "arena_rocks"), (36.5, 155, .31, (48, 153), "arena_rocks_b"),
               (252, 70, .14, (238, 60), "sports_corner"), (150, 190, Z0, (150, 202), "library_tree"), (141, 202, Z0 + 3 * FH, (150, 202), "library_void"), (250, 236, .05, (250, 220), "pool_wall"), (140, 236, .02, (150, 244), "pond"), (20, 20, .02, (0, 0), "fence"), (176, 60, .05, (182, 64), "board")]
    for x, y, z, look, name in places:
        at(x, y, z, look, name + "_place")
        R.append(f"push {yaw((x, y), look)} 7 {name}")


def moods():
    views = (((150, -7.5), .06, (150, 90), "gate", 6), ((128, 74), .06, (150, 118), "court", 10), ((150, 62), .06, (150, 156), "tower", 10), (P(.87, -.55), Z0 + FH, P(.90, .1), "deck", 0), (P(.68, math.radians(-90 + 28)), Z0 + FH, P(.58, math.radians(-90 + 52)), "class", 0), ((150, 189), Z0, (150, 205), "library", 14))
    for key, mood in ((None, "day"), ("T", "golden"), ("T", "night")):
        if key:
            R.append(f"key {key} mood_{mood}")
            R.append(f"wait 6 settle_{mood}")
        for p, z, look, name, pitch in views:
            at(*p, z, look, f"{mood}_{name}_place")
            R.append(f"wait 4 {mood}_{name}_rest")
            shot(p, look, f"{mood}_{name}", pitch)


PARTS = dict(front=front, stairs=stairs, lifts=lifts, rooms=rooms, library=library, halls=halls, grounds=grounds_, locked=locked, pushes=pushes, moods=moods)


def write(parts, before=""):
    for part in sys.argv[1:] or parts:
        R.clear()
        parts[part]()
        with open(f"{OUT}/route_{before}{part}.txt", "w", encoding="ascii", newline="\n") as f:
            f.write("\n".join(R) + "\nleave KEYS end\n")
        print(part, len(R), "orders")


if __name__ == "__main__":
    write(PARTS)
