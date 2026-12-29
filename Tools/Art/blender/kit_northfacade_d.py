"""North facade family, part D: wall bays with real holes for the recessed windows, and the unique walls of the corner house.

Wall bays are 240 wide, 335 high, 30 thick (y = 0 to 0.30): painted plaster 2.2 cm thick over brick, so lost plaster shows real depth.
Hole = clear opening of the matching window + 2 cm each side. `sill_cm` is the height at which the window's pivot goes.

The corner house stands on four uneven sides: front 7.30, side street 5.70, back 5.61, party wall 6.10; the street corner is 75 degrees.
House pieces keep their pivot on that corner at footpath level. kit_northfacade_house.py holds the placement list."""
import math

from mathutils import Matrix, Vector

import kit_northfacade_lib as nf
from kit_northfacade_lib import opening
from pwkit import piece

BRICK, SKIN = "northfacade_brick_wall", 0.022
WALL_H = 3.35
FRONT, SIDE, ANGLE = 7.30, 5.70, 75.0
FLOORS = (4.00, 7.45, 10.80, 14.15)
TURN = 180.0 - ANGLE                                          # yaw of the side street wall
_d = math.radians(TURN)
CORNERS = [(0.0, 0.0), (SIDE * math.cos(_d), SIDE * math.sin(_d)), (-7.05, 6.095), (-FRONT, 0.0)]


def hole(w, h, kind="rect", rise=0.0, x=0.0, z=0.0):
    m = 0.02
    return opening(w + 2 * m, h + 2 * m, kind, rise + (m * 0.3 if rise else 0), x=x, z=z - m)


def blob(p, x, z, rx, rz, n=26):
    """Ragged outline of a place where the plaster fell."""
    k = [p.rng.uniform(0, 6.28) for _ in range(3)]
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + 0.20 * math.sin(2 * a + k[0]) + 0.13 * math.sin(3 * a + k[1]) + 0.10 * math.sin(7 * a + k[2]) + p.rng.uniform(-0.06, 0.06)
        out.append((x + rx * r * math.cos(a), z + rz * r * math.sin(a)))
    return out


def wall(p, outline, holes, patches, skin, mitre=0.0, depth=0.30):
    """Brick core with the holes, plaster skin with the holes and the lost patches. `mitre` cuts the end at x = 0 along the corner's bisector."""
    span = lambda q: (min(v[0] for v in q), max(v[0] for v in q), min(v[1] for v in q), max(v[1] for v in q))
    for a in map(span, patches):
        for b in map(span, holes):                            # overlapping holes break the face into black slivers
            assert a[1] < b[0] or a[0] > b[1] or a[3] < b[2] or a[2] > b[3], f"lost plaster {a} runs into opening {b}"
    core = p.extrude(outline, depth - SKIN, BRICK, at=SKIN, bevel=0.0, holes=holes)
    face = p.extrude(outline, SKIN + 0.001, skin, bevel=0.0, holes=[*holes, *patches])
    if mitre:
        for ob in (core, face):
            for v in ob.data.vertices:
                if abs(v.co.x) < 1e-4:
                    v.co.x = mitre * v.co.y
    return core, face


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def dado(p, x0, x1, h, skin="wall_mossy"):
    """Rising damp: a thin second coat with a wandering top edge."""
    n = max(4, int((x1 - x0) / 0.12))
    top = [(x1 + (x0 - x1) * i / n, h + 0.05 * math.sin(i * 0.9) + p.rng.uniform(-0.035, 0.035)) for i in range(n + 1)]
    p.extrude([(x0, 0.0), (x1, 0.0), *top], 0.008, skin, at=-0.0065, bevel=0.002)


# ------------------------------------------------------------ repeatable bays
BAYS = {
    "tall": (0.0, lambda z: [hole(1.20, 2.40, z=z)]),
    "window": (0.75, lambda z: [hole(1.20, 1.35, z=z)]),
    "fan": (0.55, lambda z: [hole(1.20, 1.95, "round", z=z)]),
    "paired": (0.50, lambda z: [hole(1.60, 2.00, z=z)]),
    "stair": (0.90, lambda z: [hole(0.60, 0.90, "segment", 0.10, z=z)]),
    "blank": (None, lambda z: []),
}
for _name, (_sill, _make) in BAYS.items():
    @piece(f"kit.northfacade.wall_bay_240_{_name}", replaces="none: wall panel", tile_x=240, tile_z=335, sill_cm=None if _sill is None else round(_sill * 100))
    def _(p, name=_name, sill=_sill, make=_make):
        spots = {"window": [(-0.95, 0.35, 0.13, 0.20)], "paired": [(1.03, 0.22, 0.09, 0.16)], "blank": [(-0.5, 0.9, 0.34, 0.26), (0.65, 2.3, 0.22, 0.30)], "stair": [(0.75, 0.55, 0.26, 0.2)]}.get(name, [])
        base = 0.0 if name != "tall" else -0.03
        holes = make(sill)
        if name == "tall":                                    # the hole reaches the floor: a notch, not a hole
            q = holes[0]
            out = [(-1.2, 0.0), (q[0][0], 0.0), (q[0][0], q[1][1]), (q[2][0], q[1][1]), (q[2][0], 0.0), (1.2, 0.0), (1.2, WALL_H), (-1.2, WALL_H)]
            wall(p, out, [], [], "wall_cream")
        else:
            wall(p, rect(-1.2, 1.2, base, WALL_H), holes, [blob(p, *s) for s in spots], "wall_cream")


# ------------------------------------------------------------ the corner house: which opening goes where
F1, F2, F3, ROOF = FLOORS
FRONT_OPENINGS = [                                            # (piece, x, z, hole arguments)
    ("window_grilled_ground", -1.38, 1.50, (1.20, 1.35)),
    ("window_louvred_tall", -6.05, F1, (1.20, 2.40)), ("window_louvred_tall", -3.75, F1, (1.20, 2.40)), ("window_half_louvre_fan", -1.38, F1 + 0.55, (1.20, 1.95, "round")),
    ("window_half_louvre_fan", -6.05, F2 + 0.45, (1.20, 1.95, "round")), ("window_paired_arched", -3.75, F2 + 0.40, (1.60, 2.00)), ("window_louvred_tall", -1.38, F2, (1.20, 2.40)),
    ("window_broken_mended", -6.05, F3 + 0.75, (1.20, 1.35)), ("window_louvred_tall", -3.75, F3, (1.20, 2.40)), ("window_modern_sliding", -1.38, F3 + 0.75, (1.20, 1.35)),
]
SIDE_OPENINGS = [
    ("window_louvred_tall", 1.50, F1, (1.20, 2.40)), ("window_stair_small", 2.98, F1 + 1.40, (0.60, 0.90, "segment", 0.10)), ("window_modern_sliding", 4.38, F1 + 0.75, (1.20, 1.35)),
    ("window_half_louvre_fan", 1.50, F2 + 0.45, (1.20, 1.95, "round")), ("window_stair_small", 2.98, F2 + 1.40, (0.60, 0.90, "segment", 0.10)), ("window_bricked_up", 4.38, F2 + 0.75, (1.20, 1.35)),
    ("window_louvred_tall", 1.50, F3, (1.20, 2.40)), ("window_stair_small", 2.98, F3 + 1.40, (0.60, 0.90, "segment", 0.10)), ("window_half_louvre_fan", 4.38, F3 + 0.55, (1.20, 1.95, "round")),
]
DOOR, GATE = 1.42, 4.20
PAINT = "northfacade_limewash"


def holes_of(rows, z0=-1.0, z1=99.0):
    out = []
    for _n, x, z, a in rows:
        if z0 < z < z1:
            out.append(hole(a[0], a[1], a[2] if len(a) > 2 else "rect", a[3] if len(a) > 3 else 0.0, x=x, z=z))
    return out


@piece("kit.northfacade.house_shell_front", unique="corner house")
def _(p):
    """Front wall with its holes; an L on the elevation because the shop arcade takes the left of the ground floor."""
    m = -1 / math.tan(math.radians(ANGLE / 2))
    out = [(-2.50, 0.0), (0.0, 0.0), (0.0, ROOF), (-FRONT, ROOF), (-FRONT, F1)]
    doors = [r for r in FRONT_OPENINGS if r[2] == F1 and r[1] < -2.50]
    for _n, x, _z, (w, h) in doors:                           # veranda doors reach the wall's lower edge: notches, not holes
        out += [(x - w / 2 - 0.02, F1), (x - w / 2 - 0.02, F1 + h + 0.02), (x + w / 2 + 0.02, F1 + h + 0.02), (x + w / 2 + 0.02, F1)]
    out.append((-2.50, F1))
    lost = [(-0.42, 3.30, 0.17, 0.26), (-2.50, 6.20, 0.16, 0.42), (-7.02, 9.20, 0.15, 0.50), (-2.42, 12.9, 0.26, 0.52), (-5.0, 11.25, 0.24, 0.26), (-4.93, 13.40, 0.42, 0.17), (-0.46, 10.35, 0.10, 0.22)]
    wall(p, out, holes_of([r for r in FRONT_OPENINGS if r not in doors]), [blob(p, *s) for s in lost], PAINT, mitre=m)
    dado(p, -2.22, -0.30, 1.02)


@piece("kit.northfacade.house_shell_side", unique="corner house")
def _(p):
    m = 1 / math.tan(math.radians(ANGLE / 2))
    out = [(0.0, 0.0), (DOOR - 0.56, 0.0), (DOOR - 0.56, 2.86), (DOOR + 0.56, 2.86), (DOOR + 0.56, 0.0), (GATE - 0.91, 0.0), (GATE - 0.91, 2.53), (GATE + 0.91, 2.53), (GATE + 0.91, 0.0), (SIDE, 0.0), (SIDE, ROOF), (0.0, ROOF)]
    lost = [(2.62, 3.05, 0.34, 0.22), (0.42, 7.2, 0.13, 0.34), (5.36, 6.4, 0.16, 0.52), (2.95, 7.0, 0.20, 0.34), (5.34, 10.2, 0.14, 0.4), (3.02, 13.64, 0.42, 0.19), (5.36, 0.72, 0.15, 0.36), (0.36, 11.8, 0.10, 0.3)]
    wall(p, out, holes_of(SIDE_OPENINGS), [blob(p, *s) for s in lost], PAINT, mitre=m)
    for a, b in ((0.30, DOOR - 0.86), (DOOR + 0.80, GATE - 0.93)):
        dado(p, a, b, 0.95)
    # Gate passage: a dark lobby with stairs going up, seen through the lattice.
    x0, x1 = GATE - 0.91, GATE + 0.91
    p.box((x0 - 0.02, 0.29, 0.0), (x1 + 0.02, 3.0, 0.15), "floor_cement", bevel=0.004, grain="x")
    p.box((x0 - 0.10, 0.295, 0.0), (x0 - 0.02, 3.0, 2.70), "plaster_pale", bevel=0.0)
    p.box((x1 + 0.02, 0.295, 0.0), (x1 + 0.10, 3.0, 2.70), "plaster_pale", bevel=0.0)
    p.box((x0 - 0.1, 3.0, 0.0), (x1 + 0.1, 3.1, 2.70), "plaster_pale", bevel=0.0)
    p.box((x0 - 0.1, 0.295, 2.62), (x1 + 0.1, 3.0, 2.70), "ceiling_white", bevel=0.0)
    for i in range(9):
        p.box((x0 + 0.62, 1.2 + i * 0.22, 0.15 + i * 0.18), (x1 + 0.015, 1.46 + i * 0.22, 0.33 + i * 0.18), "floor_oxide", bevel=0.006, grain="x")
    p.cylinder((GATE - 0.3, 1.4, 2.62), (GATE - 0.3, 1.4, 2.50), 0.035, "plastic_white", sides=16)
    p.lathe([(0.0, -0.06), (0.022, -0.052), (0.032, -0.028), (0.026, 0.0), (0.014, 0.02), (0.0, 0.02)], "lamp_warm", sides=20, origin=(GATE - 0.3, 1.4, 2.485))
    nf.sweep(p, opening(1.82, 2.53, x=GATE), [(-0.010, -0.294), (-0.010, 0.004), (0.03, 0.004), (0.03, -0.294)], nf.STUCCO, plane="xz", side=-1, wear=0.002, fade=False)
    # Plaster margin round the gate.
    nf.architrave(p, opening(1.82, 2.53, x=GATE), width=0.12, proud=0.035)


def edge_wall(p, a, b, z0, z1, mat, thick=0.24):
    """A blind wall on the line a to b (outside to the right of travel)."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    ob = p.extrude(rect(0.02, L - 0.02, z0, z1), thick, mat, bevel=0.0)
    ob.data.transform(Matrix.Translation((a.x, a.y, 0)) @ Matrix.Rotation(math.atan2(b.y - a.y, b.x - a.x), 4, "Z"))
    return ob


@piece("kit.northfacade.house_shell_rest", unique="corner house")
def _(p):
    """Back and party walls in bare brick, roof slab, and the arcade's floor, ceiling, shop wall and one open shop."""
    c = CORNERS
    edge_wall(p, c[1], c[2], 0.0, ROOF + 0.55, BRICK)
    edge_wall(p, c[2], c[3], 0.0, ROOF + 0.55, BRICK)
    p.extrude([(-0.10, 0.05), (c[1][0] - 0.05, c[1][1] - 0.05), (c[2][0] + 0.05, c[2][1] - 0.05), (-FRONT + 0.05, 0.05)], 0.12, "concrete_stained", plane="xy", at=ROOF - 0.12, bevel=0.0)
    x0, x1, back = -FRONT, -2.50, 1.90
    p.box((x0, -0.12, -0.10), (x1 + 0.30, 4.40, 0.300), "floor_oxide", bevel=0.006, segments=3, grain="x")
    p.box((x0, -0.46, -0.10), (x1 - 0.10, -0.115, 0.150), "northfacade_dado", bevel=0.012, segments=3, grain="x")
    p.box((x0, 0.465, F1 - 0.10), (x1 + 0.28, 4.4, F1 - 0.01), "ceiling_white", bevel=0.0)
    for i in range(6):                                        # steel joists of the arcade ceiling
        x = x0 + 0.5 + i * 0.78
        p.box((x - 0.045, 0.47, F1 - 0.22), (x + 0.045, back, F1 - 0.101), "paint_frame", bevel=0.005, grain="y")
    p.box((x0 + 0.10, 0.44, 0.30), (x0 + 0.345, back + 0.01, F1 - 0.10), "plaster_warm", bevel=0.0)
    p.box((x1, 0.02, 0.0), (x1 + 0.24, back + 0.2, F1), "plaster_warm", bevel=0.0)
    out = rect(x0, x1, 0.30, F1 - 0.10)
    p.extrude(out, 0.22, "plaster_warm", at=back, bevel=0.0, holes=[rect(-4.75, -2.85, 0.32, 2.62)])
    # The open shop: shelves with jars and tins, a counter and a bulb.
    sx0, sx1, sy = -4.80, -2.80, 4.10
    p.box((sx0 - 0.1, sy, 0.30), (sx1 + 0.1, sy + 0.1, 3.0), "plaster_pale", bevel=0.0)
    for x in (sx0 - 0.1, sx1):
        p.box((x, back + 0.225, 0.30), (x + 0.1, sy, 3.0), "plaster_pale", bevel=0.0)
    p.box((sx0, back + 0.225, 2.90), (sx1, sy, 3.0), "ceiling_white", bevel=0.0)
    for j in range(5):
        z = 0.95 + j * 0.36
        p.box((sx0 + 0.02, sy - 0.30, z), (sx1 - 0.02, sy - 0.01, z + 0.025), "wood_pale", bevel=0.003, grain="x")
        x = sx0 + 0.12
        while x < sx1 - 0.12:
            r, h = p.rng.uniform(0.045, 0.075), p.rng.uniform(0.14, 0.27)
            mat = p.rng.choice(["goods_red", "goods_yellow", "goods_green", "goods_orange", "plastic_white", "steel_bare", "northfacade_board"])
            if p.rng.random() < 0.5:
                p.lathe([(0, 0), (r, 0.0), (r, h * 0.8), (r * 0.8, h * 0.88), (r * 0.8, h), (0, h)], mat, sides=16, origin=(x, sy - 0.16, z + 0.0255))
            else:
                p.box((x - r, sy - 0.24, z + 0.0255), (x + r, sy - 0.10, z + h), mat, bevel=0.003)
            x += 2 * r + p.rng.uniform(0.01, 0.05)
    p.box((sx0 + 0.10, back + 0.30, 0.302), (sx1 - 0.75, back + 0.80, 1.17), "northfacade_paint_blue", bevel=0.006, grain="z")
    p.box((sx0 + 0.06, back + 0.26, 1.171), (sx1 - 0.71, back + 0.84, 1.205), "wood_dark", bevel=0.006, grain="x")
    for i in range(5):
        p.lathe([(0, 0), (0.075, 0.0), (0.082, 0.02), (0.082, 0.17), (0.060, 0.20), (0.062, 0.235), (0, 0.24)], "goods_orange" if i % 2 else "goods_yellow", sides=20, origin=(sx0 + 0.25 + i * 0.19, back + 0.42, 1.206))
    for x, y in ((-3.6, 2.9), (-6.1, 1.2)):
        top = 2.90 if x > -5 else F1 - 0.10
        p.tube([(x, y, top), (x, y, 2.62)], 0.004, "wire_black", sides=6)
        p.lathe([(0.0, 0.05), (0.016, 0.05), (0.018, 0.0), (0.0, 0.0)], "plastic_black", sides=14, origin=(x, y, 2.58))
        p.lathe([(0.0, -0.10), (0.020, -0.092), (0.034, -0.062), (0.028, -0.028), (0.014, 0.0), (0.0, 0.0)], "lamp_warm", sides=20, origin=(x, y, 2.579))
