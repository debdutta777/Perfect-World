"""Nabapara Vidyalaya, furniture: desks, tables, boards, cupboards, counters and small things. The building and the grounds are in
kit_school_b.py, the shared shapes in kit_school_lib.py.

Sizes come from PerfectWorldSchoolCampusRoom.cpp, ...Office.cpp and ...Gate.cpp. Free-standing pieces: pivot on the floor, centred
on the footprint, front to -Y. Wall pieces: pivot at the bottom centre on the wall plane. 'front' in the piece info says what the
front is; the cupboard is authored as the game's box lies (70 in X, 135 in Y), so its doors face -X."""
import math

from mathutils import Vector

from kit_school_lib import bent, boards, bolt, circle, panel_front, pipe, rect, strands
from pwkit import piece


def paper(p, x0, z0, w, h, y, mat="school_paper", tilt=0.0, curl=0.012, lines=0, pins=2, head=None):
    """A sheet pinned to a board facing -Y: pinned at the top, lower corners lifting, with faint unreadable print."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    ph = p.rng.random() * 6

    def at(u, v, lift=0.0):
        a, b = (u - 0.5) * w, (v - 1.0) * h
        edge = (1 - v) ** 2.2 * (0.35 + 0.65 * abs(2 * u - 1) ** 1.6)
        off = 0.0016 + curl * edge * (0.75 + 0.25 * math.sin(ph + 3 * u)) + lift
        return (x0 + w / 2 + a * c - b * s, y - off, z0 + h + a * s + b * c)
    p.sheet(lambda u, v: at(u, v), 8, 8, mat, (w, h), thickness=0.0007)
    rows = []  # print too small to read: short strokes the length of words, set in lines and paragraphs
    count = int(lines * 1.6)
    for i in range(count):
        v, u = 0.86 - 0.76 * i / max(1, count - 1), 0.10
        end = p.rng.uniform(0.80, 0.90) if i % 6 != 5 else p.rng.uniform(0.3, 0.55)
        while u < end:
            word = p.rng.uniform(0.010, 0.034) / w
            rows.append([at(u, v, 0.0003), at(min(u + word, 0.92), v, 0.0003)])
            u += word + 0.0055 / w
    if head:
        rows += [[at(a, 0.925, 0.0004), at(b, 0.925, 0.0004)] for a, b in ((0.24, 0.40), (0.43, 0.52), (0.55, 0.76))]
        strands(p, rows[-3:], 0.0022, "school_print", sides=4)
        rows = rows[:-3]
    if rows:
        strands(p, rows, 0.0009, "school_print", sides=3)
    for k in range(pins):
        u = 0.5 if pins == 1 else 0.06 + 0.88 * k / (pins - 1)
        x, yy, z = at(u, 0.97)
        p.lathe([(0.0, 0.007), (0.004, 0.0062), (0.0052, 0.004), (0.004, 0.0), (0.0, 0.0)], ["school_red", "steel_bare", "brass"][k % 3], sides=10, origin=(0, 0, 0))
        ob = p.objects[-1]
        for vert in ob.data.vertices:
            q = vert.co.copy()
            vert.co = (x + q.x, yy - 0.0006 - q.z, z + q.y)


def book(p, cx, cy, z, w, d, h, cover, yaw=0.0):
    """A closed book lying flat: two boards, a rounded spine on the left and a page block set back inside them."""
    t = min(0.0028, h * 0.18)
    made = [p.box((-w / 2 + 0.0046, -d / 2, 0), (w / 2, d / 2, t), cover, bevel=0.0009, segments=1),
            p.box((-w / 2 + 0.0046, -d / 2, h - t), (w / 2, d / 2, h), cover, bevel=0.0009, segments=1),
            p.box((-w / 2 + 0.003, -d / 2 + 0.004, t * 0.9), (w / 2 - 0.004, d / 2 - 0.004, h - t * 0.9), "school_paper", bevel=0.0006, segments=1)]
    arc = [(-w / 2 + 0.004 - 0.004 * math.sin(math.pi * i / 8) - 0.0015, h * i / 8) for i in range(9)] + [(-w / 2 + 0.0045, h), (-w / 2 + 0.0045, 0)]
    made.append(p.extrude(arc, d - 0.0004, cover, plane="xz", at=-d / 2 + 0.0002, bevel=0.0))
    p.move(made, (cx, cy, z), rot_z=yaw)


def drawer(p, x0, x1, z0, z1, y, mat, pull="brass", facing=1):
    ya, yb = sorted((y, y - facing * 0.018))
    p.box((x0, ya, z0), (x1, yb, z1), mat, bevel=0.003, grain="x")
    c, z, f = (x0 + x1) / 2, (z0 + z1) / 2 + 0.01, facing
    pipe(p, [(c - 0.045, y, z), (c - 0.045, y + f * 0.024, z), (c + 0.045, y + f * 0.024, z), (c + 0.045, y, z)], 0.0042, pull, bend=0.012, sides=8)
    for s in (-1, 1):
        p.cylinder((c + s * 0.045, y - f * 0.0005, z), (c + s * 0.045, y + f * 0.003, z), 0.011, pull, sides=14, bevel=0.001)


# ------------------------------------------------------------ classroom
def carvings(p, z, spots):
    """What forty years of pupils leave: tallies, a compass flower, a noughts-and-crosses grid. Never words."""
    lines = []
    for kind, x, y, s, turn in spots:
        c0, s0 = math.cos(turn), math.sin(turn)

        def at(a, b):
            return (x + (a * c0 - b * s0) * s, y + (a * s0 + b * c0) * s, z)
        if kind == "tally":
            lines += [[at(i * 0.22, 0), at(i * 0.22 + 0.04, 1)] for i in range(4)] + [[at(-0.12, 0.2), at(0.85, 0.82)]]
        elif kind == "grid":
            lines += [[at(a, -1), at(a + 0.03, 1)] for a in (-0.33, 0.33)] + [[at(-1, a), at(1, a - 0.02)] for a in (-0.33, 0.33)]
        elif kind == "flower":
            for i in range(6):
                a = i * math.pi / 3
                q = circle(math.cos(a), math.sin(a), 1.0, 9, a + math.pi * 2 / 3, a + math.pi * 4 / 3)
                lines.append([at(*r) for r in q])
        elif kind == "star":
            v = [(math.cos(math.pi / 2 + k * 0.8 * math.pi), math.sin(math.pi / 2 + k * 0.8 * math.pi)) for k in range(6)]
            lines += [[at(*v[k]), at(*v[k + 1])] for k in range(5)]
        elif kind == "nick":
            lines += [[at(0, 0), at(0.5, 0.06), at(1, 0.02)]]
    strands(p, lines, 0.0008, "wood_dark", sides=4)


@piece("kit.school.desk_double", replaces="ScDeskWithBench", front="modesty panel (towards the blackboard)")
def _(p):
    """100 x 83, top at 76, bench at 44. Pupils sit at +Y looking to -Y. One bent-pipe frame each side carries both."""
    top, pipe_r = 0.76, 0.0135
    # Desk top: a strip with two old inkwell holes, a pen groove, two boards. One board was replaced with paler wood.
    p.extrude(rect(-0.498, -0.415, 0.498, -0.337), 0.028, "teak", plane="xy", at=top - 0.028, bevel=0.003,
              holes=[circle(-0.25, -0.376, 0.021), circle(0.25, -0.376, 0.021)])
    for x in (-0.25, 0.25):
        p.lathe([(0.0, top - 0.030), (0.022, top - 0.030), (0.0238, top - 0.026), (0.0238, top - 0.0285), (0.0, top - 0.034)], "brass", sides=20, origin=(x, -0.376, 0))
    p.box((-0.496, -0.340, top - 0.028), (0.496, -0.314, top - 0.008), "wood_dark", bevel=0.002, grain="x")
    boards(p, -0.5, 0.5, (-0.3165, -0.142, 0.035), top - 0.028, top, ["teak", "wood_pale"], bevel=0.006)
    carvings(p, top, [("tally", -0.36, -0.10, 0.05, 0.1), ("grid", 0.17, -0.05, 0.035, 0.15), ("flower", -0.12, -0.23, 0.022, 0.0),
                      ("star", 0.39, -0.22, 0.026, 0.3), ("nick", 0.05, -0.27, 0.09, 0.4), ("nick", -0.42, -0.03, 0.12, -0.2), ("nick", 0.30, 0.01, 0.10, 2.9)])
    for x in (-0.40, 0.0, 0.40):
        p.box((x - 0.022, -0.385, top - 0.050), (x + 0.022, 0.012, top - 0.027), "teak", bevel=0.003, grain="y")
    # Book shelf with a low lip, and the modesty panel of three boards.
    boards(p, -0.462, 0.462, (-0.36, -0.19, -0.02), 0.560, 0.576, "teak", bevel=0.003)
    p.box((-0.462, -0.028, 0.574), (0.462, -0.016, 0.592), "teak", bevel=0.003, grain="x")
    for i, (a, b) in enumerate(((0.44, 0.518), (0.521, 0.612), (0.615, 0.700))):
        p.box((-0.470, -0.388, a), (0.470, -0.374, b), "teak", bevel=0.003, grain="x")
    # Iron frames: a floor skid, bent up at the front into the desk leg, with a second upright and the bench hoop.
    for s in (-1, 1):
        x = s * 0.440
        pipe(p, [(x, 0.360, 0.399), (x, 0.385, 0.016), (x, -0.385, 0.016), (x, -0.355, 0.710), (x, 0.005, 0.710)], pipe_r, "steel_green", bend=0.07)
        pipe(p, [(x, -0.020, 0.709), (x, -0.045, 0.024)], pipe_r, "steel_green")
        pipe(p, [(x, 0.360, 0.386), (x, 0.170, 0.386), (x, 0.150, 0.024)], pipe_r, "steel_green", bend=0.05)
        pipe(p, [(x, -0.366, 0.548), (x, -0.028, 0.548)], 0.009, "steel_green")
        pipe(p, [(x, -0.036, 0.30), (x, 0.158, 0.17)], 0.009, "steel_green")
        for y in (-0.33, 0.33):
            p.cylinder((x, y, 0.0), (x, y, 0.014), 0.019, "rubber", sides=16, bevel=0.002)
        for y in (-0.30, -0.08):
            p.box((x - 0.017, y - 0.012, 0.7235), (x + 0.017, y + 0.012, 0.7335), "iron_dark", bevel=0.001)
        for z in (0.48, 0.565, 0.655):
            bolt(p, (x, -0.388, z), (0, -1, 0), "steel_bare")
    for y, z in ((-0.374, 0.15), (0.156, 0.10), (-0.036, 0.34)):
        pipe(p, [(-0.440, y, z), (0.440, y, z)], 0.0105, "steel_green")
    # Bench: two boards on the hoops, one mended with a steel strap.
    boards(p, -0.48, 0.48, (0.135, 0.274, 0.415), 0.412, 0.440, ["teak", "teak"], bevel=0.007)
    for x in (-0.440, 0.0, 0.440):
        p.box((x - 0.020, 0.150, 0.398), (x + 0.020, 0.402, 0.413), "teak" if x == 0 else "iron_dark", bevel=0.002, grain="y")
        for y in (0.20, 0.345):
            bolt(p, (x, y, 0.4395), (0, 0, 1), "steel_bare", r=0.0055, h=0.0012)
    p.box((0.17, 0.225, 0.4395), (0.20, 0.325, 0.4412), "steel_bare", bevel=0.0005)
    carvings(p, 0.440, [("tally", -0.2, 0.19, 0.04, 0.6), ("nick", 0.1, 0.36, 0.13, 0.1), ("nick", -0.33, 0.33, 0.1, 0.5)])


@piece("kit.school.teacher_table", replaces="class.table", front="panelled face towards the class")
def _(p):
    """280 x 70, top at 78. Three fielded panels face the class; two drawers and the knee space are on the +Y side."""
    boards(p, -1.40, 1.40, (-0.35, -0.175, 0.0, 0.18, 0.35), 0.745, 0.780, "teak", bevel=0.006)
    for s in (-1, 1):
        p.box((s * 1.385 - 0.012, -0.344, 0.742), (s * 1.385 + 0.012, 0.344, 0.7775), "teak", bevel=0.004, grain="y")
    panel_front(p, -1.36, 1.36, 0.24, 0.745, -0.335, 3, "teak", depth=0.026, stile=0.085)
    for x in (-1.345, 0.0, 1.345):
        for y in (-0.300, 0.300):
            p.box((x - 0.033, y - 0.033, 0.10), (x + 0.033, y + 0.033, 0.745), "teak", bevel=0.004, grain="z")
            p.box((x - 0.026, y - 0.026, 0.0), (x + 0.026, y + 0.026, 0.103), "teak", bevel=0.008, grain="z")
        p.box((x - 0.018, -0.27, 0.13), (x + 0.018, 0.27, 0.18), "teak", bevel=0.003, grain="y")
    p.box((-1.33, -0.02, 0.135), (1.33, 0.02, 0.175), "teak", bevel=0.004, grain="x")
    p.box((-1.32, 0.295, 0.715), (1.32, 0.318, 0.747), "teak", bevel=0.003, grain="x")
    p.box((-1.32, 0.295, 0.590), (1.32, 0.318, 0.612), "teak", bevel=0.003, grain="x")
    for x in (-1.02, 0.34):
        for k in (0, 1):
            a = x + k * 0.345 - 0.0
            drawer(p, a + 0.004, a + 0.336, 0.616, 0.712, 0.322, "teak")
        p.box((x - 0.01, -0.29, 0.60), (x + 0.69, 0.30, 0.612), "teak", bevel=0.002, grain="x")
        for a in (x - 0.022, x + 0.686):
            p.box((a, -0.29, 0.61), (a + 0.018, 0.316, 0.746), "teak", bevel=0.002, grain="y")
    carvings(p, 0.780, [("nick", -0.6, 0.2, 0.16, 0.2), ("nick", 0.7, 0.1, 0.22, -0.3), ("nick", 0.2, -0.2, 0.12, 0.9)])


@piece("kit.school.teacher_chair", replaces="class.chair", front="open side of the seat")
def _(p):
    """44 x 45 x 92, woven cane seat at 46. The sitter faces -Y."""
    def leg(x):
        q = [(0.150, 0.0), (0.190, 0.0), (0.196, 0.42), (0.200, 0.50), (0.224, 0.905), (0.215, 0.92), (0.196, 0.905), (0.162, 0.50), (0.158, 0.42)]
        p.extrude(q, 0.036, "teak", plane="yz", at=x - 0.018, bevel=0.005)
    for s in (-1, 1):
        leg(s * 0.196)
        p.box((s * 0.196 - 0.019, -0.216, 0.0), (s * 0.196 + 0.019, -0.178, 0.425), "teak", bevel=0.005, grain="z")
        p.box((s * 0.195 - 0.022, -0.222, 0.420), (s * 0.195 + 0.022, 0.176, 0.458), "teak", bevel=0.007, segments=3, grain="y")
        p.box((s * 0.196 - 0.011, -0.182, 0.17), (s * 0.196 + 0.011, 0.156, 0.200), "teak", bevel=0.004, grain="y")
        p.box((s * 0.196 - 0.013, -0.182, 0.365), (s * 0.196 + 0.013, 0.160, 0.418), "teak", bevel=0.004, grain="y")
    p.box((-0.218, -0.225, 0.419), (0.218, -0.180, 0.460), "teak", bevel=0.008, segments=3, grain="x")
    p.box((-0.176, 0.138, 0.421), (0.176, 0.176, 0.457), "teak", bevel=0.006, grain="x")
    p.box((-0.180, -0.207, 0.355), (0.180, -0.187, 0.420), "teak", bevel=0.004, grain="x")
    for y, z in ((0.004, 0.185), (-0.197, 0.120)):
        p.box((-0.186, y - 0.010, z - 0.014), (0.186, y + 0.010, z + 0.014), "teak", bevel=0.004, grain="x")
    # Woven cane: two sets of strands over and under, with the hollow that sitting leaves.
    nx, ny, x0, x1, y0, y1 = 17, 16, -0.178, 0.178, -0.184, 0.142
    sag = lambda u, v: 0.448 - 0.016 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** 0.8
    lines = []
    for i in range(nx):
        u = (i + 0.5) / nx
        lines.append([(x0 + (x1 - x0) * u, y0 + (y1 - y0) * j / (ny * 1), sag(u, j / ny) + 0.0016 * (1 if (i + j) % 2 else -1)) for j in range(ny + 1)])
    for j in range(ny):
        v = (j + 0.5) / ny
        lines.append([(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * v, sag(i / nx, v) + 0.0016 * (1 if (i + j) % 2 else -1)) for i in range(nx + 1)])
    strands(p, lines, 0.0040, "school_cork", sides=5)
    # Back: a bowed crest rail and four bowed slats between the raked posts.
    for z0, z1, lean, t in ((0.845, 0.918, 0.204, 0.022), (0.560, 0.596, 0.186, 0.018)):
        def crest(v, u, z0=z0, z1=z1, lean=lean):  # u runs across: the grain follows it
            return ((u - 0.5) * 0.366, lean + 0.022 * math.sin(math.pi * u) * 0.8 + 0.012 * (v - 0.5), z0 + (z1 - z0) * v + (0.010 * math.sin(math.pi * u) * v if z0 > 0.8 else 0) - (0.008 if z0 > 0.8 else 0))
        p.sheet(crest, 3, 14, "teak", (z1 - z0, 0.366), thickness=t)
    for x in (-0.12, -0.04, 0.04, 0.12):
        bow = 0.018 * math.cos(x / 0.183 * math.pi / 2)
        p.sheet(lambda u, v, x=x, bow=bow: (x + (u - 0.5) * 0.040, 0.186 + bow + 0.018 * v + 0.010 * math.sin(math.pi * v), 0.59 + 0.27 * v), 2, 8, "teak", (0.04, 0.27), thickness=0.010)


@piece("kit.school.blackboard", replaces="class.blackboard", front="writing face")
def _(p):
    """712 x 172 on the wall, face 2 cm proud, tray to 11 cm. Three sheets of board, joints covered by thin beads."""
    for i in range(3):
        a = -3.50 + i * 7.0 / 3
        p.box((a + 0.0015, -0.020, 0.07), (a + 7.0 / 3 - 0.0015, 0.0, 1.65), "school_chalkboard", bevel=0.001, segments=1, grain="z")
    for i in (1, 2):
        x = -3.50 + i * 7.0 / 3
        p.box((x - 0.010, -0.0235, 0.075), (x + 0.010, -0.018, 1.645), "teak", bevel=0.002, grain="z")
    p.box((-3.56, -0.042, 1.64), (3.56, 0.0, 1.72), "teak", bevel=0.008, segments=3, grain="x")
    p.box((-3.56, -0.040, 0.0), (3.56, 0.0, 0.08), "teak", bevel=0.006, segments=3, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * 3.56, s * 3.495))
        p.box((a, -0.041, 0.07), (b, 0.0, 1.65), "teak", bevel=0.006, segments=3, grain="z")
        for z in (0.15, 0.86, 1.57):
            bolt(p, (s * 3.528, -0.040, z), (0, -1, 0), "steel_bare", r=0.007, h=0.002)
    # Tray: floor, lip and iron brackets, with chalk, the duster and a pointer.
    p.box((-3.50, -0.110, 0.022), (3.50, -0.036, 0.034), "teak", bevel=0.002, grain="x")
    p.box((-3.50, -0.118, 0.018), (3.50, -0.106, 0.056), "teak", bevel=0.004, segments=3, grain="x")
    for i in range(7):
        x = -3.3 + i * 1.1
        p.box((x - 0.012, -0.104, 0.017), (x + 0.012, -0.036, 0.0225), "iron_dark", bevel=0.001)
        p.box((x - 0.012, -0.0445, -0.0), (x + 0.012, -0.0385, 0.022), "iron_dark", bevel=0.001)
    for x, l, yaw in ((-0.9, 0.075, 8), (-0.78, 0.05, -14), (0.35, 0.08, 3), (0.47, 0.03, 40), (1.9, 0.06, -6), (2.02, 0.022, 70), (-2.5, 0.07, 12)):
        c, s = math.cos(math.radians(yaw)) * l / 2, math.sin(math.radians(yaw)) * l / 2
        p.cylinder((x - c, -0.074 - s, 0.0395), (x + c, -0.074 + s, 0.0395), 0.0052, "school_chalk", sides=12, bevel=0.0012)
    p.box((1.05, -0.100, 0.0345), (1.20, -0.050, 0.052), "cloth", bevel=0.004, grain="x")
    p.box((1.052, -0.098, 0.052), (1.198, -0.052, 0.080), "wood_pale", bevel=0.007, segments=3, grain="x")
    p.cylinder((-2.2, -0.078, 0.041), (-1.35, -0.064, 0.041), 0.0066, "wood_pale", radius_top=0.0038, sides=10)
    # Left from the last lesson: a circle theorem and a plotted curve, drawn by hand (lines only, no letters).
    y, L = -0.0207, []

    def stroke(pts, wob=0.0035):
        a, b = p.rng.random() * 6, p.rng.random() * 6
        L.append([(u + wob * math.sin(a + 5 * i / len(pts)), y, v + wob * math.sin(b + 7 * i / len(pts))) for i, (u, v) in enumerate(pts)])

    def line(a, b):
        stroke([(a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8) for i in range(9)])
    cx, cz, r = -2.55, 0.93, 0.31
    stroke(circle(cx, cz, r, 49, 0.3, 0.3 + math.tau * 1.03), 0.007)
    tri = [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in (1.95, 3.55, 5.80)]
    for a, b in ((0, 1), (1, 2), (2, 0)):
        line(tri[a], tri[b])
    line((cx, cz), tri[1]); line((cx, cz), tri[2])
    stroke(circle(cx, cz, 0.05, 9, 3.6, 5.8), 0.001)
    ox, oz = 2.05, 0.62
    line((ox - 0.10, oz), (ox + 1.12, oz + 0.01)); line((ox, oz - 0.12), (ox - 0.006, oz + 0.82))
    for a, b, c in (((ox + 1.12, oz + 0.01), (ox + 1.08, oz + 0.035), (ox + 1.08, oz - 0.012)), ((ox - 0.006, oz + 0.82), (ox - 0.03, oz + 0.78), (ox + 0.018, oz + 0.78))):
        line(a, b); line(a, c)
    stroke([(ox - 0.06 + 1.10 * i / 40, oz + 0.04 + 0.74 * (1 - ((i - 21) / 20.5) ** 2) * (1 if abs(i - 21) < 20.5 else 0)) for i in range(1, 41)], 0.004)
    for i in range(1, 7):
        line((ox + 0.155 * i, oz - 0.014), (ox + 0.155 * i, oz + 0.016))
    for i in range(1, 5):
        line((ox - 0.016, oz + 0.16 * i), (ox + 0.014, oz + 0.16 * i))
    for i in range(12):
        line((ox + 0.03 + 0.042 * i, oz + 0.778), (ox + 0.052 + 0.042 * i, oz + 0.778))
    strands(p, L, 0.0021, "school_chalk", sides=4)


@piece("kit.school.cupboard", replaces="class.cupboard", front="-X (the doors look to -X, as the game's box lies)")
def _(p):
    """70 (X) x 135 (Y) x 180. Built facing -Y and turned, so it drops into the game's box without a rotation."""
    w, d, h, m = 0.665, 0.335, 1.80, "school_enamel_grey"
    p.box((-w, -d + 0.02, 0.10), (w, d, h - 0.012), m, bevel=0.006, segments=3, grain="z")
    p.box((-w - 0.010, -d - 0.003, h - 0.022), (w + 0.010, d + 0.010, h), m, bevel=0.006, segments=3, grain="x")
    p.box((-w + 0.02, -d + 0.05, 0.03), (w - 0.02, d - 0.02, 0.102), m, bevel=0.004, grain="x")
    for sx in (-1, 1):
        for y in (-d + 0.045, d - 0.053):
            p.box((sx * (w - 0.045) - 0.03, y - 0.03, 0.0), (sx * (w - 0.045) + 0.03, y + 0.03, 0.105), m, bevel=0.004, grain="z")
    f = -d + 0.02
    # Two pressed doors: a skin with a raised field, vent slots at the head, and a folded edge between them.
    for sx in (-1, 1):
        a, b = sorted((sx * 0.003, sx * (w - 0.010)))
        g = f - 0.020 + (0.002 if sx > 0 else 0.0)
        p.box((a, g, 0.112), (b, f - 0.001, h - 0.030), m, bevel=0.004, segments=3, grain="z")
        for z0, z1 in ((0.18, 0.62), (0.68, 1.42)):
            p.box((a + 0.055, g - 0.004, z0), (b - 0.055, g + 0.004, z1), m, bevel=0.0035, segments=3, grain="z")
        for i in range(6):
            z = 1.50 + i * 0.030
            p.box((a + 0.10, g - 0.007, z), (b - 0.10, g + 0.003, z + 0.014), m, bevel=0.0025, segments=2, grain="x", rot=(28, 0, 0))
        for z in (0.24, 0.95, 1.64):
            p.cylinder((sx * (w - 0.004), g + 0.002, z), (sx * (w - 0.004), g + 0.002, z + 0.09), 0.0065, "steel_bare", sides=12)
    p.box((-0.012, f - 0.026, 0.118), (0.012, f - 0.016, h - 0.036), m, bevel=0.003, grain="z")
    # Handle with its lock, a card holder and a small padlocked hasp added later.
    p.box((0.030, f - 0.028, 0.86), (0.075, f - 0.020, 1.04), "steel_bare", bevel=0.004, segments=3)
    pipe(p, [(0.052, f - 0.026, 1.005), (0.052, f - 0.056, 1.005), (0.052, f - 0.052, 0.90)], 0.0065, "steel_bare", bend=0.02, sides=10)
    p.cylinder((0.052, f - 0.027, 0.885), (0.052, f - 0.032, 0.885), 0.009, "brass", sides=16)
    p.box((-0.42, f - 0.0285, 1.30), (-0.22, f - 0.022, 1.38), "steel_bare", bevel=0.002)
    p.box((-0.412, f - 0.0295, 1.308), (-0.228, f - 0.027, 1.374), "sign_face", bevel=0.0005)
    p.box((-0.055, f - 0.029, 1.155), (0.050, f - 0.0235, 1.180), "steel_bare", bevel=0.001)
    pipe(p, [(0.018, f - 0.030, 1.150), (0.018, f - 0.036, 1.178), (0.040, f - 0.036, 1.178), (0.040, f - 0.030, 1.150)], 0.0026, "steel_bare", bend=0.008, sides=8)
    p.box((0.008, f - 0.043, 1.112), (0.050, f - 0.027, 1.152), "brass", bevel=0.004, segments=3)
    p.move(p.objects, rot_z=-90)


# ------------------------------------------------------------ office
def counter_body(p, half, h, shelf_side=True):
    """Matchboarded front and ends, plinth, moulded top and open shelves for the staff at +Y."""
    x0, x1 = -half + 0.03, half - 0.03
    p.box((-half, -0.30, h - 0.040), (half, 0.30, h), "teak", bevel=0.009, segments=3, grain="x")
    p.box((-half + 0.018, -0.282, h - 0.062), (half - 0.018, 0.285, h - 0.039), "wood_dark", bevel=0.005, grain="x")
    return x0, x1


@piece("kit.school.counter_high", replaces="office.counter_high", front="the public side")
def _(p):
    """280 x 60, top at 96. Vertical matchboarding to the public, three open bays of shelves to the staff."""
    h = 0.96
    x0, x1 = counter_body(p, 1.40, h)
    n = 26
    for i in range(n):
        a = x0 + 0.05 + (x1 - x0 - 0.10) * i / n
        b = x0 + 0.05 + (x1 - x0 - 0.10) * (i + 1) / n
        p.box((a + 0.0008, -0.262, 0.14), (b - 0.0008, -0.244, h - 0.13), "teak", bevel=0.0035, grain="z")
    p.box((x0, -0.270, h - 0.135), (x1, -0.242, h - 0.058), "teak", bevel=0.004, grain="x")
    p.box((x0, -0.270, 0.09), (x1, -0.242, 0.16), "teak", bevel=0.004, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * (1.37), s * (1.37 - 0.06)))
        p.box((a, -0.271, 0.09), (b, -0.241, h - 0.058), "teak", bevel=0.004, grain="z")
        a, b = sorted((s * 1.3675, s * 1.345))
        p.box((a, -0.245, 0.0), (b, 0.262, h - 0.058), "teak", bevel=0.003, grain="z")
    p.box((x0 + 0.02, -0.235, 0.0), (x1 - 0.02, -0.215, 0.10), "wood_dark", bevel=0.003, grain="x")
    p.box((x0 + 0.02, -0.232, 0.10), (x1 - 0.02, 0.255, 0.122), "teak", bevel=0.003, grain="x")
    for x in (-0.455, 0.455):
        p.box((x - 0.011, -0.24, 0.12), (x + 0.011, 0.25, h - 0.058), "teak", bevel=0.002, grain="z")
    for a, b, z in ((-1.345, -0.466, 0.50), (-0.444, 0.444, 0.44), (0.466, 1.345, 0.50)):
        p.box((a, -0.238, z), (b, 0.225, z + 0.020), "teak", bevel=0.003, grain="x")
    p.tube([(-1.34, -0.300, 0.105), (1.34, -0.300, 0.105)], 0.011, "brass", sides=14)
    for x in (-1.25, -0.42, 0.42, 1.25):
        pipe(p, [(x, -0.262, 0.125), (x, -0.300, 0.125), (x, -0.300, 0.094)], 0.006, "brass", bend=0.01, sides=8)
    y = 0.245
    for i, (x, w, c) in enumerate(((-1.2, 0.045, "cloth_blue"), (-1.15, 0.05, "cloth_red"), (-1.09, 0.04, "cloth_green"), (0.62, 0.05, "cloth_mustard"), (0.68, 0.05, "cloth_blue"))):
        p.box((x, -0.10, 0.521), (x + w - 0.003, 0.20, 0.521 + 0.30), c, bevel=0.004, grain="z")
        p.box((x + 0.004, -0.096, 0.8205), (x + w - 0.007, 0.194, 0.8225), "school_paper", bevel=0.0)


@piece("kit.school.counter_low", replaces="office.counter_low", front="the public side")
def _(p):
    """290 x 60, top at 76: the low section, open underneath so a wheelchair rolls in. A plate (sign_face) hangs on the back panel."""
    h = 0.76
    counter_body(p, 1.45, h)
    for s in (-1, 1):
        a, b = sorted((s * 1.42, s * 0.92))
        panel_front(p, a, b, 0.10, h - 0.058, -0.262, 1, "teak", depth=0.024, stile=0.075)
        for x in (a + 0.001, b - 0.023):
            p.box((x, -0.240, 0.0), (x + 0.022, 0.262, h - 0.058), "teak", bevel=0.003, grain="z")
        p.box((a + 0.02, -0.225, 0.0), (b - 0.02, -0.205, 0.102), "wood_dark", bevel=0.003, grain="x")
        p.box((a + 0.022, -0.235, 0.34), (b - 0.022, 0.235, 0.36), "teak", bevel=0.002, grain="x")
        p.box((a + 0.022, -0.235, 0.10), (b - 0.022, 0.250, 0.12), "teak", bevel=0.002, grain="x")
    n = 18
    for i in range(n):
        a = -0.925 + 1.85 * i / n
        p.box((a + 0.0008, 0.150, 0.06), (a + 1.85 / n - 0.0008, 0.168, h - 0.062), "teak", bevel=0.0035, grain="z")
    p.box((-0.92, 0.140, 0.02), (0.92, 0.172, 0.085), "wood_dark", bevel=0.004, grain="x")
    p.box((-0.92, -0.225, h - 0.125), (0.92, -0.200, h - 0.060), "teak", bevel=0.006, segments=3, grain="x")
    p.box((-0.40, 0.128, 0.33), (0.40, 0.148, 0.57), "teak", bevel=0.005, grain="x")
    p.box((-0.385, 0.1245, 0.345), (0.385, 0.130, 0.555), "sign_face", bevel=0.001)
    for s in (-1, 1):
        p.box((s * 0.93 - 0.04, 0.12, h - 0.30), (s * 0.93 + 0.04, 0.15, h - 0.062), "teak", bevel=0.004, grain="z")


@piece("kit.school.staff_desk", replaces="office.desk", front="modesty panel; the drawers and the chair are at +Y")
def _(p):
    """140 x 70, top at 76: a steel office desk with a linoleum top, one pedestal of three drawers and a mended caster-free leg."""
    h, m = 0.76, "school_enamel_grey"
    p.box((-0.70, -0.35, h - 0.030), (0.70, 0.35, h - 0.002), "teak", bevel=0.006, segments=3, grain="x")
    p.box((-0.672, -0.322, h - 0.006), (0.672, 0.322, h), "school_lino", bevel=0.0015, segments=1, grain="x")
    p.box((-0.66, -0.310, 0.10), (-0.20, 0.300, h - 0.029), m, bevel=0.005, segments=3, grain="z")
    p.box((-0.64, -0.29, 0.02), (-0.22, 0.27, 0.102), "plastic_black", bevel=0.004, grain="x")
    for i, (a, b) in enumerate(((0.115, 0.400), (0.406, 0.560), (0.566, 0.715))):
        drawer(p, -0.650, -0.210, a, b, 0.320 + (0.006 if i == 1 else 0.0), m, pull="steel_bare")
        p.box((-0.61, 0.3195 + (0.006 if i == 1 else 0), b - 0.050), (-0.53, 0.3225 + (0.006 if i == 1 else 0), b - 0.022), "steel_bare", bevel=0.001)
    p.cylinder((-0.25, 0.319, 0.69), (-0.25, 0.3245, 0.69), 0.009, "brass", sides=16)
    p.box((-0.205, -0.312, 0.25), (0.655, -0.294, h - 0.029), m, bevel=0.004, segments=3, grain="x")
    for i in range(3):
        a = -0.15 + i * 0.27
        p.box((a, -0.3165, 0.30), (a + 0.23, -0.310, 0.68), m, bevel=0.003, segments=3, grain="z")
    for y in (-0.295, 0.295):
        p.box((0.620, y - 0.020, 0.02), (0.660, y + 0.020, h - 0.029), m, bevel=0.003, grain="z")
        p.cylinder((0.64, y, 0.0), (0.64, y, 0.022), 0.017, "rubber", sides=16)
    for x in (-0.62, -0.24):
        for y in (-0.27, 0.25):
            p.cylinder((x, y, 0.0), (x, y, 0.024), 0.017, "rubber", sides=16)
    p.box((0.626, -0.28, 0.12), (0.654, 0.28, 0.155), m, bevel=0.003, grain="y")
    p.box((-0.205, 0.288, h - 0.085), (0.655, 0.304, h - 0.029), m, bevel=0.003, grain="x")
    p.box((-0.205, -0.29, 0.13), (0.63, -0.265, 0.155), m, bevel=0.003, grain="x")


@piece("kit.school.waiting_bench", replaces="office.bench", front="the seat")
def _(p):
    """170 x 42, seat at 45, back to 90. Slats on two wooden end frames."""
    for x in (-0.76, 0.0, 0.76):
        side = [(0.150, 0.0), (0.192, 0.0), (0.170, 0.40), (0.200, 0.885), (0.186, 0.895), (0.168, 0.885), (0.130, 0.42)]
        p.extrude(side, 0.044, "wood_dark", plane="yz", at=x - 0.022, bevel=0.005)
        p.box((x - 0.021, -0.190, 0.0), (x + 0.021, -0.145, 0.405), "wood_dark", bevel=0.005, grain="z")
        p.box((x - 0.020, -0.185, 0.368), (x + 0.020, 0.150, 0.424), "wood_dark", bevel=0.005, grain="y")
        p.box((x - 0.013, -0.150, 0.110), (x + 0.013, 0.160, 0.150), "wood_dark", bevel=0.004, grain="y")
    p.box((-0.745, 0.0, 0.112), (0.745, 0.026, 0.148), "wood_dark", bevel=0.004, grain="x")
    ys = (-0.210, -0.128, -0.046, 0.036, 0.122)
    boards(p, -0.85, 0.85, ys, 0.424, 0.450, ["teak", "teak", "wood_pale", "teak"], bevel=0.007, gap=0.004)
    for i, z in enumerate((0.55, 0.66, 0.77, 0.86)):
        t = (z - 0.42) / 0.47
        y = 0.124 + 0.052 * t
        tall = 0.036 if i < 3 else 0.040
        p.box((-0.85, y - 0.012, z - tall), (0.85, y + 0.008, z + tall), "teak", bevel=0.007, segments=3, grain="x", rot=(-6, 0, 0))
        for x in (-0.76, 0.0, 0.76):
            bolt(p, (x, y - 0.0115, z), (0, -1, 0), "steel_bare", r=0.006, h=0.0018)
    for x in (-0.76, 0.0, 0.76):
        for y in ys[:-1]:
            bolt(p, (x, y + 0.041, 0.4496), (0, 0, 1), "steel_bare", r=0.006, h=0.001)
    for s in (-1, 1):
        p.box((s * 0.76 - 0.026, -0.200, 0.640), (s * 0.76 + 0.026, 0.168, 0.668), "teak", bevel=0.009, segments=3, grain="y")
        p.box((s * 0.76 - 0.018, -0.182, 0.44), (s * 0.76 + 0.018, -0.146, 0.645), "wood_dark", bevel=0.005, grain="z")


# ------------------------------------------------------------ boards
@piece("kit.school.notice_board_230", replaces="office.notice_board", front="papers")
def _(p):
    """230 x 90 cork board on the wall, 4 cm deep, with pinned papers that nobody can read."""
    p.box((-1.11, -0.018, 0.04), (1.11, 0.0, 0.86), "school_cork", bevel=0.0, grain="x")
    for a, b, c, d, g in ((-1.15, 1.15, 0.85, 0.90, "x"), (-1.15, 1.15, 0.0, 0.05, "x"), (-1.15, -1.10, 0.05, 0.85, "z"), (1.10, 1.15, 0.05, 0.85, "z")):
        p.box((a, -0.036, c), (b, 0.0, d), "teak", bevel=0.007, segments=3, grain=g)
    y = -0.018
    for a in ((-1.05, 0.40, 0.21, 0.297, "school_paper", 1.4, 14), (-0.80, 0.46, 0.21, 0.297, "school_paper", -2.0, 12), (-0.55, 0.22, 0.42, 0.56, "school_paper_buff", 0.6, 16),
              (-0.98, 0.10, 0.28, 0.21, "school_paper_blue", -1.0, 6), (-0.08, 0.50, 0.21, 0.297, "school_paper", 1.0, 13), (0.16, 0.44, 0.30, 0.38, "school_paper_blue", -1.6, 10),
              (-0.06, 0.12, 0.297, 0.30, "school_paper", 2.2, 9), (0.50, 0.40, 0.297, 0.42, "school_paper", -0.8, 18), (0.30, 0.10, 0.15, 0.21, "school_paper_buff", 4.0, 6),
              (0.83, 0.52, 0.21, 0.297, "school_paper_buff", 2.0, 10), (0.55, 0.09, 0.21, 0.25, "school_paper", -3.0, 8), (0.84, 0.14, 0.21, 0.297, "school_paper", 1.2, 12)):
        paper(p, a[0], a[1], a[2], a[3], y, a[4], tilt=a[5], lines=a[6], pins=2 if a[2] > 0.2 else 1, head=True, curl=p.rng.uniform(0.008, 0.024))
    for _i in range(9):
        x, z = p.rng.uniform(-1.0, 1.0), p.rng.uniform(0.70, 0.84)
        p.cylinder((x, y, z), (x, y - 0.006, z), 0.0042, p.rng.choice(["school_red", "brass", "steel_bare"]), sides=8, bevel=0.001)


@piece("kit.school.timetable_board", replaces="board.plate, board.glass, board.header", front="the board face (road side)")
def _(p):
    """500 wide, board from 100 to 270 and header to 290, on three posts against the wall. Pivot: ground, wall plane. The game
    typesets the timetable on the big sign_face panel (480 x 150) and the title on the header panel."""
    for x in (-2.44, 0.0, 2.44):
        p.box((x - 0.038, -0.088, 0.0), (x + 0.038, -0.012, 2.72), "school_enamel_green", bevel=0.005, segments=3, grain="z")
        p.box((x - 0.080, -0.115, 0.0), (x + 0.080, -0.004, 0.012), "iron_dark", bevel=0.002)
        for dx in (-0.06, 0.06):
            for dy in (-0.1, -0.02):
                p.cylinder((x + dx, dy, 0.012), (x + dx, dy, 0.024), 0.008, "steel_bare", sides=6, bevel=0.001)
        p.extrude([(x + 0.038, 0.012), (x + 0.075, 0.012), (x + 0.038, 0.09)], 0.006, "iron_dark", at=-0.053, bevel=0.001)
        p.extrude([(x - 0.038, 0.012), (x - 0.038, 0.09), (x - 0.075, 0.012)], 0.006, "iron_dark", at=-0.053, bevel=0.001)
    for z in (1.12, 2.58):
        p.box((-2.47, -0.105, z - 0.03), (2.47, -0.087, z + 0.03), "school_enamel_green", bevel=0.003, grain="x")
    p.box((-2.46, -0.128, 1.04), (2.46, -0.103, 2.66), "wood_pale", bevel=0.003, grain="x")
    p.box((-2.41, -0.133, 1.10), (2.41, -0.127, 2.60), "sign_face", bevel=0.0008, segments=1)
    for a, b, c, d, g in ((-2.50, 2.50, 2.60, 2.70, "x"), (-2.50, 2.50, 1.00, 1.10, "x"), (-2.50, -2.40, 1.10, 2.60, "z"), (2.40, 2.50, 1.10, 2.60, "z")):
        p.box((a, -0.152, c), (b, -0.100, d), "teak", bevel=0.010, segments=3, grain=g)
    p.box((-2.50, -0.150, 2.702), (2.50, -0.080, 2.895), "teak", bevel=0.008, segments=3, grain="x")
    p.box((-2.44, -0.1535, 2.725), (2.44, -0.148, 2.868), "school_enamel_green", bevel=0.001, segments=1)
    p.extrude([(-0.175, 2.900), (-0.010, 2.925), (-0.010, 2.932), (-0.178, 2.907), (-0.178, 2.880), (-0.174, 2.880)], 5.08, "school_enamel_green", plane="yz", at=-2.54, bevel=0.0012)
    for x in (-2.45, 2.45):
        for z in (1.05, 2.65):
            bolt(p, (x, -0.151, z), (0, -1, 0), "brass", r=0.010, h=0.004)


# ------------------------------------------------------------ small things
@piece("kit.school.register_stand", replaces="register.stand", front="where the person signing stands")
def _(p):
    """64 x 52 x 107: a sloping top on a panelled pedestal, with the attendance register open and a pen on a cord."""
    p.box((-0.27, -0.22, 0.0), (0.27, 0.22, 0.045), "wood_dark", bevel=0.008, segments=3, grain="x")
    p.box((-0.245, -0.195, 0.044), (0.245, 0.195, 0.085), "teak", bevel=0.010, segments=3, grain="x")
    panel_front(p, -0.21, 0.21, 0.084, 0.970, -0.165, 1, "teak", depth=0.022, stile=0.065)
    for s in (-1, 1):
        a, b = sorted((s * 0.209, s * 0.187))
        p.box((a, -0.144, 0.084), (b, 0.165, 0.981), "teak", bevel=0.003, grain="z")
    p.box((-0.19, 0.145, 0.084), (0.19, 0.163, 0.990), "teak", bevel=0.002, grain="z")
    slope = 7.0
    top = [p.box((-0.32, -0.26, 0.0), (0.32, 0.26, 0.026), "teak", bevel=0.007, segments=3, grain="x"),
           p.box((-0.32, -0.262, 0.018), (0.32, -0.242, 0.046), "teak", bevel=0.006, segments=3, grain="x")]
    # The register: cover boards and two swelling page blocks falling into the gutter.
    top.append(p.box((-0.245, -0.185, 0.0262), (0.245, 0.185, 0.0295), "cloth_red", bevel=0.001, segments=1))
    for s in (-1, 1):
        def page(u, v, s=s):
            swell = 0.017 * (1 - (1 - u) ** 3) * (1 - 0.35 * u) + 0.0025
            return (s * (0.001 + 0.232 * u), -0.175 + 0.350 * v, 0.0295 + swell)
        top.append(p.sheet(page, 14, 2, "school_paper", (0.232, 0.35), thickness=0.0006))
        prof = [(s * (0.001 + 0.232 * i / 14), 0.0294 + 0.017 * (1 - (1 - i / 14) ** 3) * (1 - 0.35 * i / 14) + 0.0018) for i in range(15)]
        top.append(p.extrude(prof + [(s * 0.233, 0.0294), (s * 0.001, 0.0294)], 0.349, "school_paper", at=-0.1745, bevel=0.0))
        rows = [[tuple(Vector(page(u0 + (u1 - u0) * k / 5, v)) + Vector((0, 0, 0.0006))) for k in range(6)] for v in [0.08 + 0.043 * i for i in range(20)] for u0, u1 in ((0.10, 0.96),)]
        cols = [[tuple(Vector(page(u, v)) + Vector((0, 0, 0.0006))) for v in (0.06, 0.92)] for u in (0.10, 0.34, 0.62, 0.80)]
        top.append(strands(p, rows + cols, 0.0004, "cloth_blue", sides=3))
        ink = [[tuple(Vector(page(0.36 + 0.03 * k, 0.905 - 0.043 * i + 0.006 * math.sin(k * 2.1 + i))) + Vector((0, 0, 0.0007))) for k in range(p.rng.randint(4, 8))] for i in range(14 if s < 0 else 5)]
        top.append(strands(p, ink, 0.0006, "school_print", sides=3))
    top.append(p.cylinder((0.262, -0.10, 0.031), (0.285, 0.04, 0.031), 0.0046, "plastic_black", sides=12))
    top.append(p.cylinder((0.262, -0.10, 0.031), (0.2595, -0.115, 0.031), 0.0046, "brass", radius_top=0.0008, sides=12, bevel=0.0))
    top.append(p.tube(bent([(0.285, 0.04, 0.031), (0.292, 0.09, 0.029), (0.27, 0.16, 0.0285), (0.295, 0.22, 0.0285), (0.295, 0.245, 0.0285)], 0.03), 0.0011, "school_net", sides=6))
    r = math.radians(slope)
    for ob in top:
        for v in ob.data.vertices:
            y, z = v.co.y, v.co.z
            v.co.y, v.co.z = y * math.cos(r) - z * math.sin(r), 1.0035 + y * math.sin(r) + z * math.cos(r)


@piece("kit.school.bell_school", replaces="class.table.bell", front="any")
def _(p):
    """A cast brass handbell, 11 across and 21 high, standing on a table."""
    p.lathe([(0.0, 0.092), (0.018, 0.0905), (0.027, 0.084), (0.031, 0.070), (0.034, 0.045), (0.040, 0.024), (0.050, 0.008), (0.055, 0.0),
             (0.0525, 0.0), (0.046, 0.010), (0.036, 0.026), (0.030, 0.046), (0.027, 0.070), (0.020, 0.082), (0.0, 0.086)], "brass", sides=48, smooth=35)
    for z, r in ((0.030, 0.0385), (0.034, 0.0372)):
        p.lathe([(r, z - 0.0012), (r + 0.0014, z), (r, z + 0.0012)], "brass", sides=48)
    p.lathe([(0.0, 0.100), (0.013, 0.100), (0.016, 0.096), (0.012, 0.0905), (0.0, 0.0905)], "brass", sides=28)
    p.lathe([(0.0, 0.099), (0.0085, 0.100), (0.0095, 0.108), (0.0125, 0.128), (0.0150, 0.152), (0.0135, 0.176), (0.0105, 0.188), (0.0125, 0.196), (0.0115, 0.205), (0.006, 0.210), (0.0, 0.211)], "wood_dark", sides=28)
    p.tube([(0, 0, 0.086), (0, 0, 0.020)], 0.0022, "iron_dark", sides=8)
    p.lathe([(0.0, 0.006), (0.006, 0.008), (0.0085, 0.014), (0.006, 0.020), (0.0, 0.022)], "iron_dark", sides=16)


@piece("kit.school.book_pile", replaces="class.table.books", front="spines and page edges")
def _(p):
    """About 32 x 25 x 18: a marked stack of exercise books under two textbooks."""
    z = 0.0
    covers = [["school_paper_buff", "school_paper_blue", "school_paper_buff", "cloth"][k % 4] for k in range(11)] + ["cloth_blue"]
    for c in covers:
        h = p.rng.uniform(0.0065, 0.0095)
        book(p, p.rng.uniform(-0.008, 0.008), p.rng.uniform(-0.007, 0.007), z, 0.17 + p.rng.uniform(-0.002, 0.003), 0.215, h, c, yaw=90 + p.rng.uniform(-5, 5))
        z += h + 0.0004
    for w, d, h, c, yaw in ((0.185, 0.245, 0.026, "cloth_red", 86), (0.150, 0.215, 0.031, "cloth_green", 101), (0.135, 0.205, 0.018, "cloth_mustard", 80)):
        book(p, p.rng.uniform(-0.01, 0.01), p.rng.uniform(-0.008, 0.008), z, w, d, h, c, yaw=yaw)
        z += h + 0.0004


@piece("kit.school.chalk_box", replaces="class.table.chalk", front="long side")
def _(p):
    """18 x 10 x 5: an open card box of chalk with its lid tucked under, a few sticks loose on top."""
    t, w, d, h = 0.0016, 0.090, 0.050, 0.046
    p.box((-w, -d, 0), (w, d, t), "school_paper_buff", bevel=0.0004, segments=1)
    for s in (-1, 1):
        p.box((-w, s * d - t / 2, 0), (w, s * d + t / 2, h), "school_paper_buff", bevel=0.0005, segments=1)
        p.box((s * w - t / 2, -d + t / 2, 0), (s * w + t / 2, d - t / 2, h), "school_paper_buff", bevel=0.0005, segments=1)
        p.box((s * w - (0.0 if s < 0 else 0.028), -d + 0.003, h - 0.0008), (s * w + (0.028 if s < 0 else 0.0), d - 0.003, h + 0.0006), "school_paper_buff", bevel=0.0004, segments=1, rot=(0, s * 38, 0), pivot=(s * w, 0, h))
    p.box((-0.070, -d - 0.0014, 0.010), (0.070, -d - 0.0004, 0.036), "school_paper_blue", bevel=0.0003, segments=1)
    cols = ["school_chalk"] * 6 + ["school_paper_blue", "school_paper_buff"]
    for layer in range(1, 3):
        for i in range(8):
            y = -0.042 + 0.012 * i + (0.0045 if layer % 2 else 0)
            if y > 0.045:
                continue
            for s in (-1, 1):
                l = p.rng.uniform(0.070, 0.080)
                x = s * 0.044 + p.rng.uniform(-0.003, 0.003)
                z = 0.0125 + layer * 0.0105
                p.cylinder((x - l / 2, y, z), (x + l / 2, y + p.rng.uniform(-0.001, 0.001), z), 0.0050, p.rng.choice(cols), radius_top=0.0043, sides=9, bevel=0.0006 if layer == 2 else 0.0)
    for x, y, a, l in ((-0.02, 0.01, 0.5, 0.078), (0.035, -0.015, 2.6, 0.060)):
        p.cylinder((x, y, 0.0440), (x + l * math.cos(a), y + l * math.sin(a) * 0.4, 0.0452), 0.0050, "school_chalk", radius_top=0.0043, sides=10, bevel=0.0006)


@piece("kit.school.dustbin", replaces="a corner bin", front="the pedal")
def _(p):
    """A painted steel pedal bin, 34 across and 50 high, with one dent and a lid that no longer closes flat."""
    prof = [(0.0, 0.020), (0.140, 0.020), (0.146, 0.026)]
    for z in (0.10, 0.24, 0.38):
        r = 0.146 + (z - 0.026) * 0.035
        prof += [(r, z - 0.010), (r + 0.005, z - 0.004), (r + 0.005, z + 0.004), (r, z + 0.010)]
    prof += [(0.1605, 0.440), (0.1655, 0.444), (0.1655, 0.452), (0.158, 0.452), (0.157, 0.42), (0.143, 0.04), (0.0, 0.034)]
    ob = p.lathe(prof, "school_enamel_green", sides=64, smooth=40)
    for v in ob.data.vertices:
        away = (v.co - Vector((0.10, -0.115, 0.17))).length
        if away < 0.09:
            v.co += Vector((-0.65, 0.75, 0)) * 0.010 * (math.cos(away / 0.09 * math.pi) + 1) / 2
    p.lathe([(0.0, 0.0), (0.150, 0.0), (0.156, 0.006), (0.154, 0.024), (0.146, 0.028), (0.0, 0.022)], "rubber", sides=56)
    lid = p.lathe([(0.0, 0.052), (0.020, 0.0515), (0.10, 0.040), (0.158, 0.014), (0.169, 0.004), (0.170, -0.008), (0.1675, -0.008), (0.166, 0.002), (0.155, 0.010), (0.10, 0.035), (0.0, 0.047)], "school_enamel_green", sides=64)
    knob = p.lathe([(0.0, 0.072), (0.013, 0.071), (0.017, 0.066), (0.012, 0.058), (0.010, 0.050), (0.0, 0.050)], "plastic_black", sides=24)
    a = math.radians(4.5)
    for q in (lid, knob):
        for v in q.data.vertices:
            y, z = v.co.y - 0.17, v.co.z
            v.co.y, v.co.z = 0.17 + y * math.cos(a) + z * math.sin(a), 0.456 - y * math.sin(a) * 1.0 + z * math.cos(a) - 0.0
    p.cylinder((-0.040, 0.176, 0.452), (0.040, 0.176, 0.452), 0.006, "steel_bare", sides=12)
    p.box((-0.032, 0.160, 0.36), (0.032, 0.172, 0.452), "steel_bare", bevel=0.002)
    pipe(p, [(-0.012, -0.150, 0.012), (-0.012, -0.200, 0.016)], 0.005, "steel_bare", sides=8)
    pipe(p, [(0.012, -0.150, 0.012), (0.012, -0.200, 0.016)], 0.005, "steel_bare", sides=8)
    p.box((-0.034, -0.222, 0.012), (0.034, -0.188, 0.024), "rubber", bevel=0.004, segments=3, rot=(-6, 0, 0))
    for s in (-1, 1):
        pipe(p, [(s * 0.157, -0.045, 0.33), (s * 0.182, -0.045, 0.325), (s * 0.182, 0.045, 0.325), (s * 0.157, 0.045, 0.33)], 0.0038, "steel_bare", bend=0.015, sides=8)
