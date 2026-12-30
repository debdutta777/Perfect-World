"""North facade family, part D: wall bays with real holes for the recessed windows, and the unique walls of the corner house.

Wall bays are 240 wide, 335 high, 30 thick (y = 0 to 0.30): 2.4 mm of limewash layers over 20 mm of render over brick, so a loss shows two steps.
The paint coat carries the "weather" vertex colour (see kit_northfacade_wear.py): run-off under every sill, balcony and cornice, rising damp.
Hole = clear opening of the matching window + 2 cm each side. `sill_cm` is the height at which the window's pivot goes.

The corner house stands on four uneven sides: front 7.30, side street 5.70, back 5.61, party wall 6.10; the street corner is 75 degrees.
House pieces keep their pivot on that corner at footpath level. kit_northfacade_house.py holds the placement list."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

import kit_northfacade_lib as nf
import kit_northfacade_wear as wear
from kit_northfacade_lib import opening
from pwkit import piece, slot

BRICK, SKIN, PAINT_T = "northfacade_brick_wall", 0.022, 0.0024
WALL_H = 3.35
FRONT, SIDE, ANGLE = 7.30, 5.70, 75.0
FLOORS = (4.00, 7.45, 10.80, 14.15)
TURN = 180.0 - ANGLE                                          # yaw of the side street wall
_d = math.radians(TURN)
CORNERS = [(0.0, 0.0), (SIDE * math.cos(_d), SIDE * math.sin(_d)), (-7.05, 6.095), (-FRONT, 0.0)]


def hole(w, h, kind="rect", rise=0.0, x=0.0, z=0.0):
    m = 0.02
    return opening(w + 2 * m, h + 2 * m, kind, rise + (m * 0.3 if rise else 0), x=x, z=z - m)


def damp_edge(h, seed):
    """Upper edge of the damp zone: slow swings, then quiet lengths and ragged ones in turn. Salts lift the paint in patches, so the bites
    come in clusters of many sizes and never at one pitch."""
    def top(x):
        x += 0.05 * noise.noise((x * 3.1, seed, 8.0))
        rough = max(0.10, 0.55 + 1.5 * noise.noise((x * 2.3, seed, 5.0)))
        q, r = noise.noise((x * 9.0, seed, 2.0)), noise.noise((x * 26.0, seed, 6.0))
        bite = 0.075 * max(0.0, q - 0.02) ** 0.6 * rough - 0.030 * max(0.0, r - 0.22) ** 0.5
        return h + 0.21 * noise.noise((x * 1.1, seed, 0.0)) + 0.085 * noise.noise((x * 3.7, seed, 1.0)) + bite + 0.016 * rough * noise.noise((x * 60.0, seed, 3.0)) + 0.005 * noise.noise((x * 130.0, seed, 4.0))
    return top


def scrap(p, x, z, r):
    """Outline of a small flake."""
    s, n = p.rng.random() * 50, max(9, int(r * 520))
    q = [(1 + 0.75 * noise.noise((math.cos(a) * 1.1 + s, math.sin(a) * 1.1, 0)) + 0.16 * noise.noise((math.cos(a) * 4 + s, math.sin(a) * 4, 1)), a) for a in [2 * math.pi * i / n for i in range(n)]]
    return wear.tidy([(x + r * 1.15 * max(0.3, k) * math.cos(a), z + r * max(0.3, k) * math.sin(a)) for k, a in q])


def wall(p, outline, holes, losses, skin, mitre=0.0, depth=0.30, damp=0.0, sheds=(), flakes=0, low="wall_mossy"):
    """Brick, render and paint as three real layers.
    losses: (x, z, rx, rz[, clip]) as in wear.loss. damp: mean height of the zone where salts pushed the paint off, over the full width
    of every piece of wall that touches the ground. sheds: rows for wear.drips. flakes: how many small paint losses to scatter."""
    seed = p.rng.random() * 60
    box, taken = wear.span(outline), [wear.span(q) for q in holes]
    top = damp_edge(damp, seed)
    floor = damp - 0.30 if damp else -9.0
    bare, thin = [], list(holes)                              # holes in the render, holes in the paint
    for item in losses:
        inner, outer = wear.loss(p.rng, *item[:4], clip=item[4] if len(item) > 4 else None)
        a = wear.span(outer)
        for b in taken:                                       # overlapping holes break the face into black slivers
            assert wear.apart(a, b), f"lost plaster {a} runs into {b}"
        assert a[0] > box[0] and a[1] < box[1] and a[2] > box[2] and a[3] < box[3], f"lost plaster {a} leaves the wall {box}"
        assert not damp or a[3] < floor or a[2] > damp + 0.30, f"lost plaster {a} crosses the damp edge at {damp}"
        taken.append(a)
        bare.append(inner)
        if not damp or a[2] > damp:
            thin.append(outer)
    lip = [(x0, x1, z) for x0, x1, z, *_r in sheds]
    tries = 0
    while flakes and tries < 4000:
        tries += 1
        r = 0.008 + 0.050 * p.rng.random() ** 2.5
        near = p.rng.random()
        if near < 0.45 and taken[len(holes):]:                # most sit round a bigger loss
            a = p.rng.choice(taken[len(holes):])
            x, z = p.rng.uniform(a[0] - 0.25, a[1] + 0.25), p.rng.uniform(a[2] - 0.25, a[3] + 0.25)
        elif near < 0.65 and lip:
            a = p.rng.choice(lip)
            x, z = p.rng.uniform(a[0], a[1]), a[2] - p.rng.uniform(0.03, 0.5)
        elif near < 0.85 and damp:
            x = p.rng.uniform(box[0], box[1])
            z = top(x) + p.rng.uniform(0.03, 0.40) ** 1.3
        else:
            x, z = p.rng.uniform(box[0], box[1]), p.rng.uniform(box[2], box[3])
        q = scrap(p, x, z, r)
        a = wear.span(q)
        if a[0] < box[0] + 0.01 or a[1] > box[1] - 0.01 or a[2] < box[2] + 0.01 or a[3] > box[3] - 0.01 or not inside(outline, x, z, 0.09):
            continue
        if any(not wear.apart(a, b) for b in taken) or (damp and a[2] < max(top(a[0]), top(a[1]), top(x)) + 0.055):
            continue
        taken.append(a)
        thin.append(q)
        flakes -= 1
    core = wear.filled(p.extrude(outline, depth - SKIN, BRICK, at=SKIN, bevel=0.0, holes=holes), outline, holes)
    body = wear.filled(p.extrude(outline, SKIN - PAINT_T + 0.002, "northfacade_render", at=PAINT_T - 0.001, bevel=0.0, holes=[*holes, *bare]), outline, [*holes, *bare])
    line = outline
    if damp:
        line = []
        for i, (a, b) in enumerate(zip(outline, [*outline[1:], outline[0]])):
            if abs(a[1]) < 1e-6 and abs(b[1]) < 1e-6:
                n = max(2, int(abs(b[0] - a[0]) / 0.008))
                line += [(a[0] + (b[0] - a[0]) * k / n, top(a[0] + (b[0] - a[0]) * k / n)) for k in range(n + 1)]
            elif not (abs(a[1]) < 1e-6 and line and abs(line[-1][0] - a[0]) < 1e-6):
                line.append(a)
        split_low(body, damp + 0.34, low)
    ys = [z for _a, _b, z in lip]
    xs = wear.steps(box[0], box[1], 0.042)
    zs = wear.steps(box[2], box[3], 0.36, [z - o for z in ys for o in (0.03, 0.14, 0.34, 0.62)] + ([damp + o for o in (0.15, 0.3, 0.45, 0.6, 0.8)] if damp else []))
    face = wear.coat(p, line, thin, skin, PAINT_T, xs, zs)
    if damp:                                                  # islands of paint that still hold inside the damp zone
        for a, b in zip(outline, [*outline[1:], outline[0]]):
            if abs(a[1]) < 1e-6 and abs(b[1]) < 1e-6:
                for _i in range(int(abs(b[0] - a[0]) * 7)):
                    r = 0.008 + 0.040 * p.rng.random() ** 2
                    x = p.rng.uniform(min(a[0], b[0]) + 0.07, max(a[0], b[0]) - 0.07)
                    z = top(x) - r * 1.8 - 0.045 - 0.35 * p.rng.random() ** 2.2
                    q = scrap(p, x, z, r)
                    if all(wear.apart(wear.span(q), wear.span(k)) for k in bare):
                        p.extrude(q, PAINT_T, skin, at=0.0003, bevel=0.0007)
    if mitre:
        for ob in (core, body, face):
            for v in ob.data.vertices:
                if abs(v.co.x) < 1e-4:
                    v.co.x = mitre * v.co.y
    wear.paint(p, wear.drips(sheds, seed, top if damp else None))
    return core, face


def inside(poly, x, z, gap=0.0):
    """Point in polygon, for walls that are not plain rectangles; gap asks the same of points around it."""
    def hit(u, v):
        ok = False
        for (ax, az), (bx, bz) in zip(poly, [*poly[1:], poly[0]]):
            if (az > v) != (bz > v) and u < (bx - ax) * (v - az) / (bz - az) + ax:
                ok = not ok
        return ok
    return all(hit(x + a * gap, z + b * gap) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))


def split_low(ob, z, mat):
    """The render below z gets the mossy slot; the paint above hides the straight change."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    ob.data.materials.append(slot(mat))
    for f in bm.faces:
        if f.calc_center_median().z < z:
            f.material_index = 1
    bm.to_mesh(ob.data)
    bm.free()


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# ------------------------------------------------------------ repeatable bays
BAYS = {
    "tall": (0.0, lambda z: [hole(1.20, 2.40, z=z)]),
    "window": (0.75, lambda z: [hole(1.20, 1.35, z=z)]),
    "fan": (0.55, lambda z: [hole(1.20, 1.95, "round", z=z)]),
    "paired": (0.50, lambda z: [hole(1.60, 2.00, z=z)]),
    "stair": (0.90, lambda z: [hole(0.60, 0.90, "segment", 0.10, z=z)]),
    "blank": (None, lambda z: []),
}
# Brick shows only where water did it. Plain bays have lost no more than flakes of paint; "_worn" is for the bay with the rain pipe at its left
# edge, "_worn_b" for one with the pipe at its right edge or a leaking cornice above. Lay them by damp, never in a fixed rhythm.
SILL_L, SILL_R = (-1.17, 0.10, 0.05, 0.705, -0.69, 0.69), (-0.15, 1.17, 0.05, 0.705, -0.69, 0.69)
LOSS = {
    "window": ([], [(-0.99, 2.25, 0.20, 0.80, (-1.185, -0.74, 1.05, 3.28)), (0.48, 0.50, 0.42, 0.27, SILL_R)], [(0.66, 2.90, 0.46, 0.27, (-0.10, 1.185, 2.56, 3.29))]),
    "fan": ([], [(-1.00, 0.95, 0.20, 0.72, (-1.185, -0.76, 0.05, 2.7))], [(0.99, 2.10, 0.20, 0.78, (0.78, 1.185, 0.75, 3.28)), (-0.30, 0.33, 0.34, 0.17, (-1.17, 0.45, 0.04, 0.505, -0.69, 0.69))]),
    "paired": ([], [(-1.02, 2.55, 0.16, 0.62, (-1.185, -0.86, 1.6, 3.29))], [(0.22, 0.24, 0.62, 0.17, (-0.75, 1.17, 0.03, 0.455, -0.95, 0.95))]),
    "stair": ([], [(-0.84, 2.0, 0.30, 0.80, (-1.185, -0.46, 0.05, 3.25))], [(0.78, 1.05, 0.34, 0.62, (0.46, 1.185, 0.05, 2.35)), (-0.55, 2.95, 0.42, 0.22, (-1.17, 0.2, 2.62, 3.29))]),
    "tall": ([], [(-1.00, 1.10, 0.19, 0.95, (-1.185, -0.80, 0.03, 3.0))], [(1.00, 2.45, 0.19, 0.62, (0.80, 1.185, 1.2, 3.29))]),
    "blank": ([], [(-0.80, 0.75, 0.42, 0.62, (-1.185, 0.1, 0.02, 2.2)), (0.62, 2.75, 0.50, 0.30, (-0.1, 1.17, 2.3, 3.29))], [(0.45, 1.25, 0.60, 0.78, (-0.60, 1.185, 0.05, 2.7))]),
}


def bay(p, name, worn):
    sill, make = BAYS[name]
    holes = make(sill)
    sheds = [(-1.35, 1.35, WALL_H - 0.02, 0.9, 0.55 if not worn else 0.9)]                    # the floor band or cornice above
    if sill:
        a = {"stair": 0.37, "paired": 0.95}.get(name, 0.69)
        sheds.append((-a, a, sill - 0.08, 1.1, 0.95))
    losses, small = LOSS[name][worn], 13 if not worn else 28
    if name == "tall":                                        # the hole reaches the floor: a notch, not a hole
        q = holes[0]
        out = [(-1.2, 0.0), (q[0][0], 0.0), (q[0][0], q[1][1]), (q[2][0], q[1][1]), (q[2][0], 0.0), (1.2, 0.0), (1.2, WALL_H), (-1.2, WALL_H)]
        wall(p, out, [], losses, "wall_cream", sheds=[*sheds, (-0.9, 0.9, -0.01, 0.5, 0.8)], flakes=small)
    else:
        wall(p, rect(-1.2, 1.2, 0.0, WALL_H), holes, losses, "wall_cream", sheds=sheds, flakes=small)


for _name, (_sill, _make) in BAYS.items():
    for _worn in (0, 1, 2):
        @piece(f"kit.northfacade.wall_bay_240_{_name}" + ("", "_worn", "_worn_b")[_worn], replaces="none: wall panel", tile_x=240, tile_z=335, sill_cm=None if _sill is None else round(_sill * 100))
        def _(p, name=_name, worn=_worn):
            bay(p, name, worn)


GROUND = {                                                    # tail: (height of the damp zone, losses). Losses that reach an edge need a pipe there.
    "": (0.95, [(-0.72, 0.30, 0.20, 0.22, (-1.15, -0.30, 0.04, 0.62))]),
    "_b": (0.88, [(-0.92, 2.55, 0.26, 0.52, (-1.185, -0.45, 1.5, 3.29))]),                                 # pipe at the left edge
    "_c": (1.06, [(0.90, 0.38, 0.27, 0.30, (0.52, 1.185, 0.04, 0.74)), (0.94, 2.30, 0.24, 0.56, (0.45, 1.185, 1.4, 3.25))]),      # pipe at the right edge
    "_d": (1.12, []),
}
for _tail, (_damp, _lost) in GROUND.items():
    @piece("kit.northfacade.wall_bay_240_ground" + _tail, replaces="none: wall panel that stands on the footpath", tile_x=240, tile_z=335)
    def _(p, damp=_damp, lost=_lost):
        """A blind ground-floor bay with rising damp over its full width."""
        wall(p, rect(-1.2, 1.2, 0.0, WALL_H), [], lost, "wall_cream", damp=damp, sheds=[(-1.35, 1.35, WALL_H - 0.02, 0.9, 0.6)], flakes=22)


# ------------------------------------------------------------ the corner house: which opening goes where
F1, F2, F3, ROOF = FLOORS
FRONT_OPENINGS = [                                            # (piece, x, z, hole arguments)
    ("window_grilled_ground", -1.38, 1.50, (1.20, 1.35)),
    ("window_louvred_tall_open", -6.05, F1, (1.20, 2.40)), ("window_louvred_tall_closed", -3.75, F1, (1.20, 2.40)), ("window_half_louvre_fan", -1.38, F1 + 0.55, (1.20, 1.95, "round")),
    ("window_half_louvre_fan", -6.05, F2 + 0.45, (1.20, 1.95, "round")), ("window_paired_arched", -3.75, F2 + 0.40, (1.60, 2.00)), ("window_louvred_tall", -1.38, F2, (1.20, 2.40)),
    ("window_broken_mended", -6.05, F3 + 0.75, (1.20, 1.35)), ("window_louvred_tall_slats_lost", -3.75, F3, (1.20, 2.40)), ("window_modern_sliding", -1.38, F3 + 0.75, (1.20, 1.35)),
]
SIDE_OPENINGS = [
    ("window_louvred_tall_plain", 1.50, F1, (1.20, 2.40)), ("window_stair_small", 2.98, F1 + 1.40, (0.60, 0.90, "segment", 0.10)), ("window_modern_sliding", 4.38, F1 + 0.75, (1.20, 1.35)),
    ("window_half_louvre_fan", 1.50, F2 + 0.45, (1.20, 1.95, "round")), ("window_stair_small", 2.98, F2 + 1.40, (0.60, 0.90, "segment", 0.10)), ("window_bricked_up", 4.38, F2 + 0.75, (1.20, 1.35)),
    ("window_louvred_tall_closed", 1.50, F3, (1.20, 2.40)), ("window_stair_small", 2.98, F3 + 1.40, (0.60, 0.90, "segment", 0.10)), ("window_half_louvre_fan", 4.38, F3 + 0.55, (1.20, 1.95, "round")),
]
DOOR, GATE = 1.42, 4.20
PAINT = "northfacade_limewash"


SILL_HALF = {"window_half_louvre_fan": 0.69, "window_paired_arched": 0.95, "window_stair_small": 0.37, "window_grilled_ground": 0.70}


def sheds_of(rows, x0, x1, balconies, floors):
    """Run-off for a whole wall: every sill, balcony and floor band, and the cornice at the top."""
    out = [(x0, x1, ROOF - 0.44, 1.7, 0.85)] + [(a, b, z - 0.17, 0.8, 0.42) for a, b, z in floors]
    out += [(x - SILL_HALF.get(n, 0.69), x + SILL_HALF.get(n, 0.69), z - 0.085, 1.5, 0.95) for n, x, z, _a in rows if "tall" not in n]
    return out + [(x - w, x + w, z, length, 1.0) for x, w, z, length in balconies]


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
    lost = [(-0.36, 3.35, 0.30, 0.46, (-0.70, -0.02, 2.95, 3.80)),                        # from behind the quoins, beside the hood
            (-2.42, 5.30, 0.23, 0.80, (-2.72, -2.12, 4.10, 6.9)),                      # between veranda and window
            (-7.10, 9.35, 0.20, 0.80, (-7.285, -6.72, 8.0, 10.55)),                    # down the party wall
            (-5.72, 11.20, 0.44, 0.30, (-6.60, -4.66, 10.86, 11.505, -6.74, -5.36)),                 # hanging from the end of the mended window's sill
            (-2.42, 13.00, 0.34, 0.55, (-2.90, -2.18, 12.1, 13.68)),                   # under the cornice
            (-0.36, 9.60, 0.28, 0.70, (-0.68, -0.02, 8.4, 10.55)),
            (-1.40, 0.52, 0.50, 0.11, (-2.4, -0.1, 0.30, 0.64))]
    sheds = sheds_of(FRONT_OPENINGS, -FRONT, 0.0, [(-1.38, 0.86, F2 - 0.1, 1.6), (-3.75, 0.86, F3 - 0.12, 1.8), (-2.43, 0.03, 9.48, 1.7)], [(-FRONT, 0.0, F2), (-FRONT, 0.0, F3), (-2.4, 0.0, F1)])
    wall(p, out, holes_of([r for r in FRONT_OPENINGS if r not in doors]), lost, PAINT, mitre=m, damp=0.98, sheds=sheds, flakes=95)


@piece("kit.northfacade.house_shell_side", unique="corner house")
def _(p):
    m = 1 / math.tan(math.radians(ANGLE / 2))
    out = [(0.0, 0.0), (DOOR - 0.56, 0.0), (DOOR - 0.56, 2.86), (DOOR + 0.56, 2.86), (DOOR + 0.56, 0.0), (GATE - 0.91, 0.0), (GATE - 0.91, 2.53), (GATE + 0.91, 2.53), (GATE + 0.91, 0.0), (SIDE, 0.0), (SIDE, ROOF), (0.0, ROOF)]
    lost = [(2.62, 3.10, 0.52, 0.34, (2.04, 3.27, 2.58, 3.72)), (0.34, 7.15, 0.26, 0.62, (0.02, 0.66, 6.0, 7.75)), (5.48, 6.45, 0.19, 0.85, (5.10, 5.685, 5.0, 8.1)),
            (2.98, 6.95, 0.44, 0.42, (2.30, 3.55, 6.4, 8.795)), (5.46, 10.4, 0.20, 0.60, (5.12, 5.685, 9.65, 11.2)), (3.05, 13.45, 0.52, 0.24, (2.2, 3.62, 13.22, 13.69)),
            (5.42, 0.42, 0.20, 0.24, (5.14, 5.685, 0.05, 0.60)), (0.30, 11.9, 0.24, 0.55, (0.02, 0.64, 11.0, 13.6))]
    sheds = sheds_of(SIDE_OPENINGS, 0.0, SIDE, [(1.50, 0.86, F1 - 0.12, 1.5), (1.50, 0.86, F3 - 0.17, 1.8), (4.77, 0.03, 2.84, 1.6), (DOOR, 0.62, 2.94, 0.8)], [(0.0, SIDE, F1), (0.0, SIDE, F2), (0.0, SIDE, F3)])
    wall(p, out, holes_of(SIDE_OPENINGS), lost, PAINT, mitre=m, damp=0.92, sheds=sheds, flakes=85)
    first = len(p.objects)
    # Gate passage: a lobby with stairs going up, seen through the lattice.
    x0, x1 = GATE - 0.91, GATE + 0.91
    p.box((x0 - 0.02, 0.29, 0.0), (x1 + 0.02, 1.80, 0.15), "floor_cement", bevel=0.004, grain="x")
    p.box((x0 - 0.10, 0.295, 0.0), (x0 - 0.02, 1.80, 2.70), "plaster_pale", bevel=0.0)
    p.box((x1 + 0.02, 0.295, 0.0), (x1 + 0.10, 1.80, 2.70), "plaster_pale", bevel=0.0)
    p.box((x0 - 0.1, 1.80, 0.0), (x1 + 0.1, 1.86, 2.70), "plaster_pale", bevel=0.0)        # no deeper: the open shop lies behind
    p.box((x0 - 0.1, 0.295, 2.62), (x1 + 0.1, 1.80, 2.70), "ceiling_white", bevel=0.0)
    for i in range(5):                                        # up to a half landing; the next flight turns back over it, seen as a sloping soffit
        p.box((x0 + 0.72, 0.72 + i * 0.20, 0.15 + i * 0.18 - (0.0 if i else 0.02)), (x1 + 0.015, 1.795, 0.33 + i * 0.18), "floor_oxide", bevel=0.006, grain="x")
    p.extrude([(x0 - 0.01, 2.45), (x0 + 0.95, 1.80), (x0 + 0.95, 1.68), (x0 - 0.01, 2.31)], 0.72, "plaster_pale", at=1.075, bevel=0.004)
    for y in (0.80, 1.20, 1.60):
        z = 0.33 + 0.18 * round((y - 0.80) / 0.20)
        p.cylinder((x0 + 0.76, y, z - 0.01), (x0 + 0.76, y, z + 0.80), 0.008, "iron_dark", sides=10)
    p.tube([(x0 + 0.76, 0.76, 1.09), (x0 + 0.76, 1.66, 1.90)], 0.016, "wood_dark", sides=12)
    p.cylinder((GATE - 0.3, 0.85, 2.62), (GATE - 0.3, 0.85, 2.50), 0.035, "plastic_white", sides=16)
    p.lathe([(0.0, -0.06), (0.022, -0.052), (0.032, -0.028), (0.026, 0.0), (0.014, 0.02), (0.0, 0.02)], "lamp_warm", sides=20, origin=(GATE - 0.3, 0.85, 2.485))
    nf.sweep(p, opening(1.82, 2.53, x=GATE), [(-0.010, -0.294), (-0.010, 0.004), (0.03, 0.004), (0.03, -0.294)], nf.STUCCO, plane="xz", side=-1, wear=0.002, fade=False)
    # Plaster margin round the gate.
    nf.architrave(p, opening(1.82, 2.53, x=GATE), width=0.12, proud=0.035)
    done = p.objects                                          # the lobby stays clean; the wall was painted by wall()
    p.objects = done[first:]
    wear.trim(p, 0.5, only={nf.STUCCO, nf.MOSSY})
    p.objects = done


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
    from kit_northfacade_f import shop_fittings
    shop_fittings(p, sx0, sx1, back + 0.225, sy, 0.302)      # the placement list adds glass jars and open sacks
    for x, y in ((-3.6, 2.9), (-6.1, 1.2)):
        top = 2.90 if x > -5 else F1 - 0.10
        p.tube([(x, y, top), (x, y, 2.62)], 0.004, "wire_black", sides=6)
        p.lathe([(0.0, 0.05), (0.016, 0.05), (0.018, 0.0), (0.0, 0.0)], "plastic_black", sides=14, origin=(x, y, 2.58))
        p.lathe([(0.0, -0.10), (0.020, -0.092), (0.034, -0.062), (0.028, -0.028), (0.014, 0.0), (0.0, 0.0)], "lamp_warm", sides=20, origin=(x, y, 2.579))
