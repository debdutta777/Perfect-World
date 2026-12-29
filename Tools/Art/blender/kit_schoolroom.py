"""The classroom's own room: walls with real openings, floor, ceiling, beam, windows with bars and shutters, door.

Sizes are the game's (PerfectWorldSchoolCampusRoom.cpp, ...Block.cpp): room 9.40 x 10.40, clear height 3.30, walls 0.30, dado to 1.00,
door 1.30 x 2.30, windows 2.00 and 1.40 wide, 1.30 high, sill at 1.00. Furniture is in kit_schoolroom_b.py, the assembled room and its
placement list in kit_schoolroom_scene.py.

Wall pieces: y = 0 is the plaster face the pupils see and it looks to -Y; the wall goes back to y = 0.30, which is the outside. Pivot:
floor level, middle of the piece. The wall picture is an atlas (textures/pw_schoolroom.py): u is metres along the wall, v is height."""
import math

import bmesh
from mathutils import Vector

from kit_school_lib import bent, bolt, panel_front, pipe, run, soft
from kit_tower_lib import batch, finish_raw, loft
from pwkit import piece

WALL, OUT, TEAK, CEMENT, PAINT, IRON = "schoolroom_wall", "wall_butter", "schoolroom_teak", "schoolroom_cement", "schoolroom_door_paint", "iron_dark"
H, T, SILL, HEAD, DOOR_W, DOOR_H = 3.30, 0.30, 1.00, 2.30, 1.30, 2.30


# ------------------------------------------------------------ shell
def slab(p, x0, x1, z0, z1, u0, ends=(True, True), top=False, bottom=False):
    """One solid part of a wall. Room face, outer face, and the narrow faces that an opening leaves in sight, which carry on the picture."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")

    def quad(pts, uvs, mat):
        f = bm.faces.new([bm.verts.new(q) for q in pts])
        f.material_index = mat
        for loop, uv in zip(f.loops, uvs):
            loop[layer].uv = uv
    n = max(1, round((x1 - x0) / 0.5))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for a, b in zip(xs, xs[1:]):
        ua, ub = a + u0, b + u0
        quad([(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1)], [(ua, z0), (ub, z0), (ub, z1), (ua, z1)], 0)
        quad([(b, T, z0), (a, T, z0), (a, T, z1), (b, T, z1)], [(-b, z0), (-a, z0), (-a, z1), (-b, z1)], 1)
        quad([(a, 0, z1), (b, 0, z1), (b, T, z1), (a, T, z1)], [(ua, 3.36), (ub, 3.36), (ub, 3.66), (ua, 3.66)], 0)
        quad([(a, T, z0), (b, T, z0), (b, 0, z0), (a, 0, z0)], [(ua, 3.66), (ub, 3.66), (ub, 3.36), (ua, 3.36)], 0)
    quad([(x0, T, z0), (x0, 0, z0), (x0, 0, z1), (x0, T, z1)], [(x0 + u0 - T, z0), (x0 + u0, z0), (x0 + u0, z1), (x0 + u0 - T, z1)], 0)
    quad([(x1, 0, z0), (x1, T, z0), (x1, T, z1), (x1, 0, z1)], [(x1 + u0, z0), (x1 + u0 + T, z0), (x1 + u0 + T, z1), (x1 + u0, z1)], 0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return finish_raw(p, bm, [WALL, OUT], 30)


def skirting(p, x0, x1):
    """Cement skirting trowelled up from the floor, 10 cm high and a finger's width proud, with a worn round top."""
    run(p, soft([(0.004, 0.0), (0.004, 0.106), (-0.004, 0.104), (-0.012, 0.092), (-0.014, 0.0)], 0.003), x0, x1, CEMENT)


def wall(name, w, u0, note=""):
    @piece(f"kit.schoolroom.wall_{name}", pivot="floor, middle; room face at y 0 looking to -Y", width_cm=round(w * 100), height_cm=330, thick_cm=30, u0=u0, note=note)
    def _(p):
        slab(p, -w / 2, w / 2, 0.0, H, u0 + w / 2)
        skirting(p, -w / 2, w / 2)


wall("200_a", 2.0, 0.0)
wall("200_b", 2.0, 2.0)
wall("140", 1.4, 0.0, "north wall filler")
wall("130", 1.3, 2.0, "beside the front windows")
wall("100", 1.0, 1.4)
wall("040", 0.4, 0.4, "between window and door, and at the end of the long walls")


@piece("kit.schoolroom.wall_door_200", pivot="floor, middle of the door", opening_cm=[130, 230])
def _(p):
    a = DOOR_W / 2
    for x0, x1 in ((-1.0, -a), (a, 1.0)):
        slab(p, x0, x1, 0.0, H, 3.0)
        skirting(p, x0, x1)
    slab(p, -a, a, DOOR_H, H, 3.0)


def window_wall(name, w, u0):
    @piece(f"kit.schoolroom.wall_window_{name}", pivot="floor, middle of the window", opening_cm=[round(w * 100), 130], sill_cm=100)
    def _(p):
        """Only what is above and below the opening; the neighbours' ends are its sides, and the window's own plaster covers the joint."""
        slab(p, -w / 2, w / 2, 0.0, SILL, u0)
        slab(p, -w / 2, w / 2, HEAD, H, u0)
        skirting(p, -w / 2, w / 2)


window_wall("200", 2.0, 2.0)
window_wall("140", 1.4, 1.0)


def floor(name, w, d, cell):
    @piece(f"kit.schoolroom.floor_{name}", pivot="top of the floor, middle; goes down 15", top_cm=0)
    def _(p):
        """A cement panel with a trowelled round edge: the joint to its neighbour is a real groove."""
        ob = p.box((-w / 2, -d / 2, -0.15), (w / 2, d / 2, 0.0), "schoolroom_floor", bevel=0.0035, segments=3)
        cu, cv = (cell % 2) * 2.0, (cell // 2) * 2.0
        layer = ob.data.uv_layers.active.data
        for poly in ob.data.polygons:
            for li in poly.loop_indices:
                q = ob.data.vertices[ob.data.loops[li].vertex_index].co
                layer[li].uv = (cu + min(1.996, max(0.004, q.x + w / 2 + (0.002 if w == 2 else 0.3))), cv + min(1.996, max(0.004, q.y + d / 2)))


for _n, _cell in (("a", 0), ("b", 1), ("chalk", 2), ("aisle", 3)):
    floor(f"200_{_n}", 2.0, 2.0, _cell)
floor("140x200", 1.4, 2.0, 0)
floor("200x040", 2.0, 0.4, 1)
floor("140x040", 1.4, 0.4, 0)


@piece("kit.schoolroom.ceiling_200", pivot="underside of the ceiling, middle; the surface is world-projected, so fillers may be scaled")
def _(p):
    p.box((-1.0, -1.0, 0.0), (1.0, 1.0, 0.03), "ceiling_white", bevel=0.0)


@piece("kit.schoolroom.beam_940", pivot="underside of the ceiling, middle; hangs 30 below it", length_cm=940)
def _(p):
    """Plastered concrete beam with its small haunch at the ceiling."""
    run(p, soft([(-0.150, -0.30), (0.150, -0.30), (0.150, -0.035), (0.180, 0.004), (-0.180, 0.004), (-0.150, -0.035)], 0.012), -4.70, 4.70, "ceiling_white")


# ------------------------------------------------------------ window
def sweep_rect(p, w, z0, z1, prof, mat, bevel=0.0):
    """Runs a (inward, y) profile round a rectangular opening with mitred corners. inward > 0 is into the opening."""
    a = w / 2
    corners = [(-a, z0, 1, 1), (a, z0, -1, 1), (a, z1, -1, -1), (-a, z1, 1, -1)]
    rings = [[(x + sx * o, y, z + sz * o) for o, y in prof] for x, z, sx, sz in corners]
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    vs = [[bm.verts.new(q) for q in r] for r in rings]
    n, around = len(prof), [0.0]
    for i in range(n):
        around.append(around[-1] + math.dist(prof[i], prof[(i + 1) % n]))
    along = 0.0
    for j in range(4):
        k = (j + 1) % 4
        step = w if j % 2 == 0 else z1 - z0
        for i in range(n):
            m = (i + 1) % n
            f = bm.faces.new((vs[j][i], vs[j][m], vs[k][m], vs[k][i]))
            for loop, uv in zip(f.loops, ((around[i], along), (around[i + 1], along), (around[i + 1], along + step), (around[i], along + step))):
                # The plaster reveal takes a clean strip of the wall picture; timber keeps its grain along v.
                loop[layer].uv = (uv[1], 3.36 + uv[0] * 0.9) if mat == WALL else uv
        along += step
    return p._add(bm, mat, bevel, 2, 34, None, None, None, 0.0)


def window(p, w, leaves):
    h, a = HEAD - SILL, w / 2
    # Plaster lining of the hole with a rounded nose that sits 3 mm proud of the wall and hides the joint.
    sweep_rect(p, w, 0, h, [(-0.022, 0.0), (-0.022, -0.0022), (-0.016, -0.0035), (0.004, -0.0035), (0.0105, -0.0005), (0.012, 0.006), (0.012, T + 0.002), (-0.004, T + 0.002), (-0.004, 0.0)], WALL)
    # Stone-hard cement sill board inside, sloping sill outside with a drip.
    p.box((-a - 0.05, -0.055, -0.030), (a + 0.05, 0.110, 0.012), CEMENT, bevel=0.007, segments=3, grain="x")
    run(p, soft([(0.165, -0.040), (0.165, 0.030), (T + 0.070, 0.006), (T + 0.075, -0.010), (T + 0.062, -0.030), (T + 0.045, -0.026), (T, -0.040)], 0.004), -a - 0.02, a + 0.02, "trim_light")
    # Teak frame: rebated outer frame, a middle post, and a transom at 0.96 with small glass panes over it.
    y0, y1, f = 0.105, 0.185, 0.050
    fr = 0.011
    for s in (-1, 1):
        lo, hi = sorted((s * (a - fr), s * (a - fr - f)))
        p.box((lo, y0, 0.010), (hi, y1, h - 0.010), "paint_frame", bevel=0.003, grain="z")
    for z0, z1 in ((0.010, 0.055), (h - 0.055, h - 0.010), (0.945, 0.985)):
        p.box((-a + fr + f, y0 + 0.001, z0), (a - fr - f, y1 - 0.001, z1), "paint_frame", bevel=0.003, grain="x")
    posts = [0.0] if leaves == 4 else []
    for x in posts:
        p.box((x - 0.026, y0 - 0.002, 0.055), (x + 0.026, y1 + 0.001, h - 0.055), "paint_frame", bevel=0.003, grain="z")
    n = 6 if w > 1.7 else 4
    inner0, inner1 = -a + fr + f, a - fr - f
    for i in range(1, n):
        x = inner0 + (inner1 - inner0) * i / n
        if all(abs(x - q) > 0.05 for q in posts):
            p.box((x - 0.011, y0 + 0.02, 0.984), (x + 0.011, y1 - 0.02, h - 0.054), "paint_frame", bevel=0.002, grain="z")
    p.box((inner0 - 0.004, 0.143, 0.981), (inner1 + 0.004, 0.147, h - 0.051), "glass_window", bevel=0.0)
    # Grille: square bars through two flat rails, let into the frame on the room side of the shutters.
    m = round((inner1 - inner0) / 0.105)
    y = 0.132
    items = []
    for i in range(1, m):
        x = inner0 + (inner1 - inner0) * i / m
        if all(abs(x - q) > 0.035 for q in posts):
            bow = p.rng.uniform(-0.004, 0.004) if p.rng.random() < 0.25 else 0.0       # a few bars have been leaned on
            p.tube([(x, y, 0.050), (x + bow, y - abs(bow), 0.45), (x + bow * 0.8, y - abs(bow), 0.62), (x, y, 0.950)], 0.0062, "steel_worn_green", sides=8)
    for z in (0.24, 0.50, 0.76):
        spans = [(inner0 - 0.002, inner1 + 0.002)] if not posts else [(inner0 - 0.002, -0.024), (0.024, inner1 + 0.002)]
        for lo, hi in spans:
            p.box((lo, y - 0.0035, z - 0.012), (hi, y + 0.0035, z + 0.012), "steel_worn_green", bevel=0.001, grain="x")
    # Pintles for the shutters, on the outer side, and the hooks that keep them open.
    for s in (-1, 1):
        for z in (0.16, 0.80):
            pipe(p, [(s * (a - 0.03), y1 - 0.004, z), (s * (a - 0.03), T + 0.014, z)], 0.0065, IRON, bend=0.004, sides=8)
            p.cylinder((s * (a - 0.03), T + 0.014, z - 0.03), (s * (a - 0.03), T + 0.014, z + 0.035), 0.0062, IRON, sides=12)


@piece("kit.schoolroom.window_200", pivot="middle of the opening's foot, on the room face; hang it at 100", opening_cm=[200, 130], shutter_hinges_cm="(+-97, 31.4, 0)")
def _(p):
    window(p, 2.0, 4)


@piece("kit.schoolroom.window_140", pivot="middle of the opening's foot, on the room face; hang it at 100", opening_cm=[140, 130], shutter_hinges_cm="(+-67, 31.4, 0)")
def _(p):
    window(p, 1.4, 2)


def shutter(p, w, s):
    """One shutter 0.925 high: movable-looking louvres over a solid panel. Hinge at the origin; closed it runs along +X (s = 1) or -X."""
    m, t, q, z0, z1 = "paint_shutter", 0.030, 0.056, 0.012, 0.937
    bx = lambda x0, x1, lo, hi, zz0, zz1, bev, g, **k: p.box((min(s * x0, s * x1), lo, zz0), (max(s * x0, s * x1), hi, zz1), m, bevel=bev, grain=g, **k)
    e = 0.006
    bx(e, e + q, -t / 2, t / 2, z0, z1, 0.003, "z"); bx(w - q, w, -t / 2, t / 2, z0, z1, 0.003, "z")
    mid = z0 + 0.32
    for lo, hi in ((z0, z0 + 0.075), (mid - 0.03, mid + 0.03), (z1 - 0.062, z1)):
        bx(e + q, w - q, -t / 2 + 0.001, t / 2 - 0.001, lo, hi, 0.0025, "x")
    bx(e + q - 0.004, w - q + 0.004, -0.006, 0.006, z0 + 0.07, mid - 0.026, 0.0, "z")
    bx(e + q + 0.024, w - q - 0.024, -0.012, 0.012, z0 + 0.098, mid - 0.054, 0.006, "z")
    lo, hi = mid + 0.03, z1 - 0.062
    n = round((hi - lo) / 0.034)
    for i in range(n):
        z = lo + (i + 0.5) * (hi - lo) / n
        slip = 14 if (i == n // 3 and s > 0) else p.rng.uniform(-2, 2)              # one slat has worked loose
        bx(e + q - 0.004, w - q + 0.004, -0.020, 0.020, z - 0.0035, z + 0.0035, 0.0015, "x", rot=(-38 + slip, 0, 0))
    for z in (0.16, 0.80):
        p.box((min(0, s * 0.17), -t / 2 - 0.004, z - 0.016), (max(0, s * 0.17), -t / 2 + 0.0005, z + 0.016), IRON, bevel=0.0012)
        p.cylinder((0, 0, z - 0.024), (0, 0, z + 0.024), 0.0105, IRON, sides=16)
        for x in (0.05, 0.10, 0.15):
            bolt(p, (s * x, -t / 2 - 0.0035, z), (0, -1, 0), IRON, r=0.0055, h=0.002)
    pipe(p, [(s * (w - 0.028), -t / 2, 0.40), (s * (w - 0.028), -t / 2 - 0.022, 0.40), (s * (w - 0.028), -t / 2 - 0.022, 0.31), (s * (w - 0.028), -t / 2, 0.31)], 0.0045, IRON, bend=0.012, sides=8)


for _name, _w in (("95", 0.945), ("65", 0.645)):
    for _side, _s in (("l", 1), ("r", -1)):
        piece(f"kit.schoolroom.shutter_{_name}_{_side}", pivot="hinge line, level with the opening's foot; turn about Z", width_cm=_w * 100,
              closed="0 degrees, runs to " + ("+X" if _s > 0 else "-X"), open_deg=(172 if _s > 0 else -172))(lambda p, w=_w, s=_s: shutter(p, w, s))


# ------------------------------------------------------------ door
@piece("kit.schoolroom.door_frame", pivot="floor, middle of the door, on the room face; lines the wall to y 30", clear_cm=[130, 230])
def _(p):
    """Painted timber lining of the reveal with a flat architrave on the room side and a stop for the leaf."""
    a, h = DOOR_W / 2, DOOR_H
    for s in (-1, 1):
        lo, hi = sorted((s * (a - 0.014), s * (a + 0.004)))
        p.box((lo, -0.002, 0.0), (hi, T + 0.002, h - 0.013), PAINT, bevel=0.003, grain="z")
        lo, hi = sorted((s * (a - 0.006), s * (a + 0.085)))
        p.box((lo, -0.020, 0.0), (hi, 0.0, h + 0.004), PAINT, bevel=0.005, segments=3, grain="z")
        lo, hi = sorted((s * (a + 0.060), s * (a + 0.092)))
        p.box((lo, -0.030, 0.0), (hi, 0.0, h + 0.004), PAINT, bevel=0.006, segments=3, grain="z")
        lo, hi = sorted((s * (a - 0.028), s * (a - 0.012)))
        p.box((lo, 0.052, 0.0), (hi, 0.100, h - 0.028), PAINT, bevel=0.003, grain="z")
    p.box((-a - 0.092, -0.030, h + 0.060), (a + 0.092, 0.0, h + 0.092), PAINT, bevel=0.006, segments=3, grain="x")
    p.box((-a - 0.085, -0.0205, h - 0.006), (a + 0.085, 0.0, h + 0.070), PAINT, bevel=0.004, segments=3, grain="x")
    p.box((-a, -0.002, h - 0.0145), (a, T + 0.002, h + 0.004), PAINT, bevel=0.003, grain="x")
    p.box((-a + 0.014, 0.052, h - 0.029), (a - 0.014, 0.100, h - 0.013), PAINT, bevel=0.003, grain="x")
    # Threshold: a cement step worn hollow in the middle.
    rings = []
    for i in range(21):
        x = -a + 2 * a * i / 20
        dip = 0.004 * math.exp(-(x / 0.32) ** 2)
        rings.append([(x, 0.001, -0.10), (x, T - 0.001, -0.10), (x, T - 0.001, 0.002 - dip * 0.6), (x, T - 0.02, 0.005 - dip), (x, 0.02, 0.005 - dip), (x, 0.001, 0.002 - dip * 0.6)])
    loft(p, rings, CEMENT, bevel=0.0, smooth=30)


@piece("kit.schoolroom.door_leaf", pivot="hinge line at the floor; closed it runs along +X", open_deg=-180, leaf_cm=[127, 4, 227])
def _(p):
    """Framed and panelled leaf. The edge by the handle is worn to the wood, a kicking plate below, one panel split and battened."""
    w, h, t = 1.268, 2.270, 0.040
    y0, y1 = -t / 2, t / 2
    a0, s = 0.004, 0.115
    for a, b in ((a0, a0 + s), (w / 2 - 0.05, w / 2 + 0.05), (w - s, w - 0.0015)):
        p.box((a, y0, 0.010), (b, y1, h), PAINT, bevel=0.004, segments=3, grain="z")
    p.box((w - 0.006, y0 + 0.004, 0.72), (w + 0.0002, y1 - 0.004, 1.42), TEAK, bevel=0.002, grain="z")
    zs = ((0.010, 0.215), (0.86, 1.02), (1.56, 1.66), (h - 0.115, h))
    bays = ((a0 + s, w / 2 - 0.05), (w / 2 + 0.05, w - s))
    for lo, hi in zs:
        for a, b in bays:
            p.box((a, y0 + 0.0006, lo), (b, y1 - 0.0006, hi), PAINT, bevel=0.003, grain="x")
    for (_, lo), (hi, _) in zip(zs, zs[1:]):
        for a, b in bays:
            p.box((a - 0.005, -0.008, lo - 0.005), (b + 0.005, 0.008, hi + 0.005), PAINT, bevel=0.0, grain="z")
            p.box((a + 0.045, -0.015, lo + 0.045), (b - 0.045, 0.015, hi - 0.045), PAINT, bevel=0.007, grain="z")
            for sy in (-1, 1):
                y = sy * 0.0125
                for q in (((a, y - 0.004, lo), (a + 0.012, y + 0.004, hi)), ((b - 0.012, y - 0.004, lo), (b, y + 0.004, hi)),
                          ((a + 0.012, y - 0.004, lo), (b - 0.012, y + 0.004, lo + 0.012)), ((a + 0.012, y - 0.004, hi - 0.012), (b - 0.012, y + 0.004, hi))):
                    p.box(*q, PAINT, bevel=0.0035)
    for z in (0.40, 0.70):                                                     # battens over the split panel
        p.box((0.150, 0.0140, z - 0.022), (0.555, 0.0245, z + 0.022), "schoolroom_teak_new", bevel=0.003, grain="x")
        for x in (0.175, 0.53):
            bolt(p, (x, 0.0243, z), (0, 1, 0), "steel_bare", r=0.0045, h=0.0014)
    for sy in (-1, 1):
        a, b = sorted((sy * 0.0198, sy * 0.0215))
        p.box((0.035, a, 0.030), (w - 0.030, b, 0.190), "steel_worn_grey", bevel=0.0006, segments=1, grain="x")
        for i in range(5):
            for z in (0.045, 0.175):
                bolt(p, (0.055 + i * (w - 0.110) / 4, sy * 0.0213, z), (0, sy, 0), "steel_bare", r=0.0045, h=0.0014)
    for z in (0.25, 1.10, 1.93):
        for i in range(5):
            p.cylinder((0.0, 0.021, z + i * 0.030 + 0.0006), (0.0, 0.021, z + (i + 1) * 0.030 - 0.0006), 0.0075, "steel_bare", sides=14, bevel=0.0008)
        p.box((0.003, 0.0195, z), (0.058, 0.0222, z + 0.150), "steel_bare", bevel=0.0006, segments=1)
    # Sliding bolt on one face, tower bolt on the other, a ring handle on both.
    p.box((w - 0.36, -0.0245, 1.130), (w - 0.015, -0.0195, 1.170), IRON, bevel=0.0015)
    p.cylinder((w - 0.40, -0.036, 1.150), (w - 0.002, -0.036, 1.150), 0.0085, "steel_bare", sides=14)
    for x in (w - 0.33, w - 0.05):
        p.box((x - 0.012, -0.048, 1.132), (x + 0.012, -0.024, 1.168), IRON, bevel=0.004)
    pipe(p, [(w - 0.20, -0.040, 1.150), (w - 0.20, -0.058, 1.150), (w - 0.20, -0.058, 1.075)], 0.006, "steel_bare", bend=0.01, sides=8)
    p.box((w - 0.075, 0.0195, 1.72), (w - 0.035, 0.0235, 2.16), "steel_bare", bevel=0.001)
    p.cylinder((w - 0.055, 0.032, 1.70), (w - 0.055, 0.032, 2.262), 0.0065, "steel_bare", sides=12)
    for z in (1.76, 1.95, 2.12):
        p.box((w - 0.073, 0.022, z), (w - 0.037, 0.041, z + 0.022), "steel_bare", bevel=0.003)
    for sy in (-1, 1):
        x, z, y = w - 0.058, 0.955, sy * 0.021
        p.box((x - 0.030, min(y, y - sy * 0.003), z - 0.10), (x + 0.030, max(y, y - sy * 0.003), z + 0.06), "brass", bevel=0.001)
        p.cylinder((x, y - sy * 0.002, z), (x, y + sy * 0.004, z), 0.022, "brass", sides=24)
        p.cylinder((x, y, z), (x, y + sy * 0.018, z), 0.008, IRON, sides=12)
        p.tube([(x + 0.036 * math.sin(k * math.tau / 22), y + sy * 0.013, z - 0.036 + 0.036 * math.cos(k * math.tau / 22)) for k in range(22)], 0.005, IRON, sides=8, closed=True)
