"""Inside the ferry: seats, helm, tea counter, wheelchair bay, lamps. Everything stands in the ferry's own frame (kit_promenade_boat.py)."""
import math

from kit_landmark_lib import PI, lerp, make
from kit_promenade_boat import AFT, CEIL, DOOR, FLOOR, GOLD, HULL, LINING, MASK, STEEL, WIDE, half, plan, skin
from kit_promenade_lib import TEAK, solid

SEAT, SCREEN = "prom_cushion", "prom_screen"
ROWS = [-.95 + .86 * i for i in range(7)]
ACROSS = [-3.20, -2.70, -.75, -.25, .25, .75, 2.70, 3.20]


def seat(b):
    """One seat, facing +X, on the front bar of its row: a thin shell, a cushion, a pad for the back."""
    side = [(-.24, .86), (-.185, .50), (-.13, .435), (.22, .455), (.235, .435), (-.14, .405), (-.205, .47), (-.262, .86)]
    b.prism(side[::-1], -.225, .225, HULL, back=True)
    cush = [(-.11, .44), (.215, .46), (.225, .475), (.20, .495), (-.10, .475), (-.125, .46)]
    b.prism(cush, -.205, .205, SEAT, back=True)
    back = [(-.180, .53), (-.162, .52), (-.205, .82), (-.222, .845), (-.236, .84)]
    b.prism(back, -.205, .205, SEAT, back=True)


make("ferry_seat", seat, lambda b: b.box((-.24, -.22, .4), (.22, .22, .5), SEAT))


def bank(n):
    def fn(b):
        w = n * .5 / 2
        for x in (-.10, .14):
            b.box((x - .02, -w + .04, .365), (x + .02, w - .04, .405), STEEL, .005)
        for y in (-w + .18, w - .18):
            b.box((-.03, y - .025, 0), (.05, y + .025, .37), STEEL, .006, ("-z",))
            b.box((-.16, y - .05, 0), (.20, y + .05, .014), STEEL, .004, ("-z",))
        for i in range(n):
            with b.at(0, -w + .25 + i * .5):
                seat(b)
        for y in (-w, w):
            b.tube([(-.15, y, .42), (-.13, y, .64), (.12, y, .645), (.17, y, .60), (.10, y, .42)], .012, STEEL, 6)
            b.box((-.12, y - .022, .64), (.13, y + .022, .665), TEAK, .008)
    return fn


for _n in (2, 4):
    solid(make("ferry_seats_%d" % _n, bank(_n), lambda b, n=_n: b.box((-.24, -n * .25, .4), (.22, n * .25, .5), SEAT)), ("box", (-.25, -_n * .25, 0), (.24, _n * .25, .46)), ("box", (-.27, -_n * .25, .46), (-.17, _n * .25, .86)))


def helm(b):
    """Dashboard in the nose, the wheel stand and the pilot's chair behind it."""
    us = [1.20 + .6 * i / 24 for i in range(25)]
    inner = lambda z, d: [plan(u, z, d) for u in us]
    skin(b, [[(x - 1.05, y * .93, 1.27) for x, y, _ in inner(1.9, .1)], [(x - 1.05, y * .93, 1.86) for x, y, _ in inner(1.9, .1)], [(x - 1.0, y * .94, 1.93) for x, y, _ in inner(1.9, .1)]], LINING, True)
    skin(b, [[(x - 1.0, y * .94, 1.93) for x, y, _ in inner(1.9, .1)], inner(1.985, .09)], MASK, True)
    with b.at(8.35, 0, FLOOR):                                          # the stand; its face looks aft
        with b.at(0, 0, 0, -90):
            b.prism([(-.95, 0), (.95, 0), (.95, .78), (-.95, .78)], -.02, .62, LINING, back=False)
            b.grid([[(-.95, -.02, .78), (.95, -.02, .78)], [(-.95, .34, 1.02), (.95, .34, 1.02)]], MASK, [0, 1.9], [0, .43])
            for s in (-1, 1):
                b.poly([(s * .95, -.02, .0), (s * .95, .62, 0), (s * .95, .62, 1.02), (s * .95, .34, 1.02), (s * .95, -.02, .78)][::s], LINING, (1, 2))
            b.poly([(-.95, .34, 1.02), (.95, .34, 1.02), (.95, .62, 1.02), (-.95, .62, 1.02)], MASK, (0, 1))
            n = lambda y: .78 + (y + .02) / .36 * .24
            for x0, x1 in ((-.86, -.36), (-.28, .28), (.36, .86)):       # three dark screens
                b.poly([(x0, .06, n(.06) + .004), (x1, .06, n(.06) + .004), (x1, .31, n(.31) + .004), (x0, .31, n(.31) + .004)], SCREEN, (0, 1))
            for i in range(9):
                b.box((-.80 + i * .2 - .012, .005, n(.005) + .002), (-.80 + i * .2 + .012, .029, n(.029) + .010), STEEL, .002)
            c, r = (0, -.17, .80), .19
            tilt = .9
            ringp = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a) * math.cos(tilt), c[2] + r * math.sin(a) * math.sin(tilt)) for a in [2 * PI * k / 28 for k in range(28)]]
            b.tube(ringp, .014, MASK, 8, closed=True)
            for k in (2, 11, 21):
                b.tube([c, ringp[k]], .009, STEEL, 6)
            b.tube([c, (0, .02, .72)], .025, STEEL, 8)
            for x in (.52, .60):
                b.tube([(x, .02, n(.02)), (x, -.06, n(.02) + .13)], [.010, .016], STEEL, 8)
    with b.at(7.25, 0, FLOOR):
        b.lathe([(.24, 0), (.24, .02), (.05, .05), (.045, .42), (.12, .46), (.001, .47)], STEEL, 20)
        b.box((-.24, -.25, .47), (.26, .25, .58), SEAT, .04)
        b.box((-.32, -.24, .56), (-.21, .24, 1.22), SEAT, .04)
        for s in (-1, 1):
            b.box((-.20, s * .30 - .035, .70), (.14, s * .30 + .035, .74), MASK, .012)
            b.tube([(-.22, s * .30, .70), (-.22, s * .24, .60)], .014, STEEL, 6)


solid(make("ferry_helm", helm), ("box", (7.7, -1, FLOOR), (8.5, 1, 2.3)), ("box", (6.95, -.3, FLOOR), (7.55, .3, 2.4)))


def screen_wall(b):
    """The half wall between helm and passengers, with a glass above that is part of the glass piece, and a swing gate left open."""
    x = 5.6
    w = half(5.63, 1.9) - .09
    for s in (-1, 1):
        a, c = sorted((s * .46, s * w))
        b.box((x - .03, a, FLOOR), (x + .03, c, 2.02), LINING, .008, ("-z",))
        b.box((x - .04, a, 2.02), (x + .04, c, 2.06), TEAK, .008)
        for y in (s * .46, s * w * .52, s * (half(5.63, 3.3) - .13)):
            b.tube([(x, y, 2.04), (x, y, CEIL)], .017, STEEL, 8)
    with b.at(x, .46, FLOOR, -20):
        b.box((.02, -.02, .12), (.86, .02, .78), LINING, .01)
        b.box((.02, -.025, .78), (.86, .025, .82), TEAK, .008)


make("ferry_screen", screen_wall)
make("ferry_screen_glass", lambda b: [b.poly(p, "prom_glass_clear", (1, 2)) for s in (-1, 1) for p in _pane(s)])


def _pane(s):
    a, c = sorted((s * .49, s * (half(5.63, 3.3) - .16)))
    q = [(5.60, a, 2.07), (5.60, c, 2.07), (5.60, c, 3.30), (5.60, a, 3.30)]
    return q, [(5.594, y, z) for _, y, z in q[::-1]]


def tea(b):
    """A small tea counter to port, aft: a teak front, a stone top, an urn, a row of clay cups, shelves on the wall."""
    x0, x1, y0, y1 = -7.35, -5.0, 1.75, 2.35
    b.box((x0, y0, FLOOR), (x1, y1, FLOOR + .94), TEAK, .012, ("-z",))
    for i in range(5):
        a, c = lerp(x0, x1, i / 5) + .05, lerp(x0, x1, (i + 1) / 5) - .05
        b.box((a, y0 - .014, FLOOR + .12), (c, y0 + .01, FLOOR + .84), HULL, .010, ("+y",))
    b.box((x0 - .02, y0 - .07, FLOOR + .94), (x1 + .05, y1 + .04, FLOOR + .98), "prom_floor_white", .010)
    z = FLOOR + .98
    with b.at(-6.9, 2.05, z):
        b.lathe([(.13, 0), (.14, .02), (.10, .05), (.15, .10), (.165, .22), (.15, .36), (.11, .42), (.05, .45), (.03, .50), (.04, .53), (.001, .55)], "renew_brass_hand", 28)
        b.tube([(0, -.14, .10), (0, -.23, .10), (0, -.24, .06)], .012, "renew_brass_hand", 8)
    for i in range(11):
        with b.at(-6.45 + (i % 6) * .085, 1.95 + (i // 6) * .09, z):
            b.lathe([(.022, 0), (.035, .06), (.031, .06), (.018, .008), (.001, .008)], "prom_paver_red", 12)
    for i in range(3):
        with b.at(-5.65 + i * .17, 2.08, z):
            b.lathe([(.055, 0), (.055, .15), (.045, .17), (.045, .19), (.055, .19), (.055, .21), (.001, .215)], (GOLD, "renew_brass_hand", SEAT)[i], 16)
    y = 3.55
    for zz in (2.02 - .10,):
        b.box((x0, y - .42, FLOOR), (x1, y - .02, zz), TEAK, .01, ("-z", "+y"))
    b.box((x0, y - .44, 1.92), (x1, y - .02, 1.95), "prom_floor_white", .006)


solid(make("ferry_tea", tea), ("box", (-7.4, 1.7, FLOOR), (-5.0, 2.4, 2.25)), ("box", (-7.4, 3.1, FLOOR), (-5.0, 3.6, 1.95)))


def bay(b):
    """Room for two wheelchairs to starboard, aft: a rail with a back pad, three tip-up seats, a life-jacket locker; the grab poles by the doors."""
    y = -(WIDE(2.0) - .13)
    b.tube([(-7.2, y + .05, 2.0), (-7.2, y + .13, 2.0), (-4.1, y + .13, 2.0), (-4.1, y + .05, 2.0)], .018, STEEL, 8)
    for x in (-6.9, -5.4):
        b.box((x - .22, y + .02, 1.62), (x + .22, y + .12, 1.95), SEAT, .03)
    for i in range(3):
        with b.at(-7.45, -1.05 - i * .52, FLOOR):
            b.box((.02, -.22, .42), (.09, .22, .80), HULL, .02)
            b.box((.09, -.20, .46), (.11, .20, .76), SEAT, .008)
    for s in (-1, 1):
        for x in DOOR:
            b.tube([(x + (.06 if x > -3 else -.06), s * 2.98, FLOOR), (x + (.06 if x > -3 else -.06), s * 2.98, CEIL)], .019, STEEL, 10)
    for y in (-1.72, 1.72):                                              # hand rails under the ceiling along both aisles
        b.tube([(-1.6, y, CEIL - .02), (-1.5, y, CEIL - .16), (5.1, y, CEIL - .16), (5.2, y, CEIL - .02)], .016, STEEL, 8)
        for x in (.8, 3.0):
            b.tube([(x, y, CEIL - .16), (x, y, CEIL)], .012, STEEL, 6)
        for i in range(9):
            x = -1.2 + i * .72
            b.tube([(x, y, CEIL - .16), (x, y, CEIL - .30)], .006, MASK, 6)
            b.tube([(x + .055 * math.cos(a), y, CEIL - .355 + .055 * math.sin(a)) for a in [2 * PI * k / 12 for k in range(12)]], .009, TEAK, 6, closed=True)
    for s in (-1, 1):                                                    # teak trim under the windows, light coves over them
        b.box((DOOR[1] + .1, min(s * 3.66, s * 3.62), 1.92), (3.6, max(s * 3.66, s * 3.62), 1.965), TEAK, .008)
    for x, y, turn in ((5.52, -2.0, -90), (5.52, 2.0, -90)):             # information screens
        with b.at(x, y, 2.75, turn):
            b.box((-.36, -.03, 0), (.36, .02, .42), MASK, .008)
            b.poly([(-.34, -.032, .02), (.34, -.032, .02), (.34, -.032, .40), (-.34, -.032, .40)], "sign_face")
    for s in (-1, 1):                                                    # a ring buoy by each door
        with b.at(-1.98 if s > 0 else -4.02, s * 3.52, 1.62):
            b.tube([(.0 + .16 * math.cos(a), 0, .16 * math.sin(a)) for a in [2 * PI * k / 20 for k in range(20)]], .035, "prom_buoy", 8, closed=True)


solid(make("ferry_fittings", bay), ("box", (-7.45, -3.55, 1.6), (-4.1, -3.4, 2.05)))


def lamps(b):
    """All light-giving parts: two ceiling lines, the after deck's, the side lights and the mast light. Day: off, night: on."""
    for y in (-1.15, 1.15, -2.95, 2.95):
        x0, x1 = -7.0, 5.2
        b.box((x0, y - .035, CEIL - .012), (x1, y + .035, CEIL + .004), "prom_lamp_cabin", .003, ("+z",))
    for y in (-1.4, 1.4):
        b.box((-10.9, y - .04, 3.43), (-8.2, y + .04, 3.45), "prom_lamp_cabin", .003, ("+z",))
    for s, m in ((-1, "prom_lamp_green"), (1, "prom_lamp_red")):
        with b.at(5.26, s * (half(5.2, 3.5) - .13), 3.53):
            b.lathe([(.045, 0), (.05, .02), (.05, .10), (.001, .115)], m, 14)
    with b.at(4.05, 0, 5.75):
        b.lathe([(.03, 0), (.045, .01), (.045, .09), (.001, .10)], "prom_lamp_cabin", 14)
    for y in (-.72, .72):
        with b.at(5.105, y, 3.91):
            b.box((0, -.07, -.07), (.012, .07, .07), "prom_lamp_cabin", .004, ("-x",))


make("ferry_lamps", lamps)


def build_ferry(w):
    """The ferry put together, doors to port open for boarding. Everything named here is a piece of its own in the game."""
    w.section("body")
    w.put("ferry_body")
    w.put("ferry_glass", group="glass")
    w.put("ferry_lamps", group="lamps")
    if w.far:
        return
    w.put("ferry_fittings"), w.put("ferry_helm"), w.put("ferry_screen"), w.put("ferry_tea")
    w.put("ferry_screen_glass", group="glass")
    for i, x in enumerate(ROWS):
        for y, n in ((-2.95, 2), (0, 4), (2.95, 2)):
            w.put("ferry_seats_%d" % n, x, y, FLOOR)
    mid = sum(DOOR) / 2
    for side, y, slide in (("starboard", -WIDE(FLOOR), 0), ("port", WIDE(FLOOR), -1.55)):
        w.put("ferry_door_" + side, mid + slide, y, FLOOR, group="door_" + side)
        w.put("ferry_door_%s_glass" % side, mid + slide, y, FLOOR, group="door_" + side)
    for side, y, turn in (("left", .665, -170), ("right", -.665, -10)):         # both leaves laid open
        w.put("ferry_door_aft_" + side, AFT, y, FLOOR, turn, group="door_aft")
        w.put("ferry_door_aft_%s_glass" % side, AFT, y, FLOOR, turn, group="door_aft")
    w.light("cabin", -4, 0, CEIL - .1, 1400, 3500, (0, 0, -1), 80, 6, "cabin")
    w.light("cabin", 1.8, -1.5, CEIL - .1, 1400, 3500, (0, 0, -1), 80, 6, "cabin")
    w.light("cabin", 1.8, 1.5, CEIL - .1, 1400, 3500, (0, 0, -1), 80, 6, "cabin")
