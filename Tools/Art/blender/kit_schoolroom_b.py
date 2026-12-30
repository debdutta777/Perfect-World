"""What stands and hangs in the classroom: desks for forty, dais, board, smart board, table, cupboard, notice board, fan, tube lights.

Envelopes are those of the game's boxes (PerfectWorldSchoolCampusRoom.cpp). The desk tops and seats, and the blackboard, use atlases
from textures/pw_schoolroom.py, so the wear lies where arms, sitters and the duster go. The room itself is in kit_schoolroom.py."""
import bmesh
import math

import pwkit
from kit_school_lib import bolt, circle, pipe, rect, strands
from pwkit import piece

_before = set(pwkit.PIECES)
import kit_school  # noqa: E402  (its table, chair and cupboard are used again with other surfaces)
import kit_school_b  # noqa: E402
from kit_school import book, paper  # noqa: E402
OLD = {k: pwkit.PIECES.pop(k) for k in list(pwkit.PIECES) if k not in _before}     # building this family must not build the old one

DESK, TEAK, NEW, FRAME, IRON, STEEL = "schoolroom_desk", "schoolroom_teak", "schoolroom_teak_new", "steel_worn_green", "iron_dark", "steel_bare"


def reuse(p, old_id, swap):
    """Builds a piece of the school family and changes its surfaces."""
    OLD[old_id][0](p)
    for ob in p.objects:
        for i, m in enumerate(ob.data.materials):
            if m and m.name in swap:
                ob.data.materials[i] = pwkit.slot(swap[m.name])


def atlas(ob, fn):
    """Rewrites UV0 from positions: fn(x, y, z) -> (u, v) in metres on the atlas."""
    me, layer = ob.data, ob.data.uv_layers.active.data
    for loop in me.loops:
        layer[loop.index].uv = fn(*me.vertices[loop.vertex_index].co)


def clamp(x, a, b):
    return min(b, max(a, x))


# ------------------------------------------------------------ desks
def desk(p, cell, seat, new_top=False, new_seat=False, askew=0.0):
    """100 x 83, top at 76, bench at 44. Pupils sit at +Y and look to -Y."""
    top, r = 0.76, 0.0135
    on_top = lambda x, y, z: (0.5 * cell + clamp(y + 0.415 + max(0.0, top - 0.004 - z), 0.004, 0.496), 1.0 + clamp(x + 0.5, 0.004, 0.996))
    on_seat = lambda x, y, z: (0.5 * seat + clamp(y - 0.135 + max(0.0, 0.436 - z), 0.004, 0.330), clamp(x + 0.5, 0.004, 0.996))
    ob = p.extrude(rect(-0.498, -0.415, 0.498, -0.337), 0.028, DESK, plane="xy", at=top - 0.028, bevel=0.004, holes=[circle(-0.25, -0.376, 0.021), circle(0.25, -0.376, 0.021)])
    atlas(ob, on_top)
    for x in (-0.25, 0.25):
        p.lathe([(0.0, top - 0.032), (0.0205, top - 0.032), (0.0205, top - 0.004), (0.0235, top - 0.0005), (0.0235, top + 0.0010), (0.0190, top + 0.0010), (0.0188, top - 0.028), (0.0, top - 0.028)], "brass", sides=24, origin=(x, -0.376, 0))
    ob = p.box((-0.496, -0.340, top - 0.028), (0.496, -0.314, top - 0.008), DESK, bevel=0.002, grain="x")
    atlas(ob, lambda x, y, z: (0.5 * cell + 0.010, 1.0 + clamp(x + 0.5, 0.004, 0.996)))
    for k, (a, b) in enumerate(((-0.3165, -0.1425), (-0.1405, 0.035))):
        lift = (0.0, 0.0012)[k]
        fresh = new_top and k == 1
        ob = p.box((-0.5, a, top - 0.028), (0.5, b, top - 0.0005 - lift), NEW if fresh else DESK, bevel=0.007, segments=4, grain="x", jitter=0.0011, cuts=5)
        for v in ob.data.vertices:                                             # the front edge has been rounded by forty years of forearms
            if v.co.z > top - 0.010 and v.co.y > 0.015 and not fresh:
                v.co.z -= 0.0035 * (0.5 + 0.5 * math.cos((abs(v.co.x) - 0.25) / 0.22 * math.pi)) if abs(abs(v.co.x) - 0.25) < 0.22 else 0.0
        if not fresh:
            atlas(ob, on_top)
    for x in (-0.40, 0.0, 0.40):
        p.box((x - 0.022, -0.385, top - 0.050), (x + 0.022, 0.012, top - 0.027), TEAK, bevel=0.003, grain="y")
    old = lambda ob, c, base: atlas(ob, lambda x, y, z, dx=p.rng.uniform(0, 0.10): (1.0 + 0.5 * c + clamp(dx + abs(y) + z - base, 0.004, 0.496), clamp(x + 0.5, 0.004, 0.996)))
    for a, b in ((-0.36, -0.192), (-0.188, -0.02)):
        old(p.box((-0.462, a, 0.560), (0.462, b, 0.576), DESK, bevel=0.003, grain="x"), 0, 0.56)
    p.box((-0.462, -0.028, 0.574), (0.462, -0.016, 0.592), TEAK, bevel=0.003, grain="x")
    for i, (a, b) in enumerate(((0.44, 0.518), (0.521, 0.612), (0.615, 0.700))):
        tilt = askew if i == 0 else 0.0
        old(p.box((-0.470, -0.388, a), (0.470, -0.374, b), DESK, bevel=0.003, grain="x", rot=(0, tilt, 0)), i % 2, 0.80)
    for s in (-1, 1):
        x = s * 0.440
        pipe(p, [(x, 0.360, 0.399), (x, 0.385, 0.016), (x, -0.385, 0.016), (x, -0.355, 0.710), (x, 0.005, 0.710)], r, FRAME, bend=0.07)
        pipe(p, [(x, -0.020, 0.709), (x, -0.045, 0.024)], r, FRAME)
        pipe(p, [(x, 0.360, 0.386), (x, 0.170, 0.386), (x, 0.150, 0.024)], r, FRAME, bend=0.05)
        pipe(p, [(x, -0.366, 0.548), (x, -0.028, 0.548)], 0.009, FRAME)
        pipe(p, [(x, -0.036, 0.30), (x, 0.158, 0.17)], 0.009, FRAME)
        for y in (-0.33, 0.33):
            p.cylinder((x, y, 0.0), (x, y, 0.014), 0.019, "rubber", sides=16, bevel=0.002)
            p.lathe([(0.0135, -0.006), (0.0165, -0.005), (0.0165, 0.005), (0.0135, 0.006)], "rubber", sides=14, origin=(x, y, 0.016))
        for y in (-0.30, -0.08):
            p.box((x - 0.017, y - 0.012, 0.7235), (x + 0.017, y + 0.012, 0.7335), IRON, bevel=0.001)
        for z in (0.48, 0.565, 0.655):
            bolt(p, (x, -0.388, z), (0, -1, 0), STEEL)
        # A hook for a bag on the aisle side.
        pipe(p, [(s * 0.436, -0.10, 0.548), (s * 0.468, -0.10, 0.548), (s * 0.468, -0.10, 0.495), (s * 0.484, -0.10, 0.500)], 0.004, STEEL, bend=0.012, sides=8)
    for y, z in ((-0.374, 0.15), (0.156, 0.10), (-0.036, 0.34)):
        pipe(p, [(-0.440, y, z), (0.440, y, z)], 0.0105, FRAME)
    # The front rail has lost its paint where shoes rest.
    p.cylinder((-0.36, -0.036, 0.34), (-0.12, -0.036, 0.34), 0.0109, STEEL, sides=16, bevel=0.0)
    p.cylinder((0.14, -0.036, 0.34), (0.33, -0.036, 0.34), 0.0109, STEEL, sides=16, bevel=0.0)
    for k, (a, b) in enumerate(((0.135, 0.274), (0.276, 0.415))):
        fresh = new_seat and k == 0
        ob = p.box((-0.48, a, 0.412), (0.48, b, 0.440), NEW if fresh else DESK, bevel=0.008, segments=4, grain="x", jitter=0.0010, cuts=5)
        for v in ob.data.vertices:                                             # two shallow seats
            if v.co.z > 0.43 and not fresh:
                d = min(abs(v.co.x + 0.24), abs(v.co.x - 0.24)) / 0.17
                v.co.z -= 0.003 * max(0.0, 1 - d * d)
        if not fresh:
            atlas(ob, on_seat)
    for x in (-0.440, 0.0, 0.440):
        p.box((x - 0.020, 0.150, 0.398), (x + 0.020, 0.402, 0.413), TEAK if x == 0 else IRON, bevel=0.002, grain="y")
        for y in (0.20, 0.345):
            bolt(p, (x, y, 0.4385), (0, 0, 1), STEEL, r=0.0055, h=0.0016)


INFO = dict(front="modesty panel, towards the blackboard", contact="top 76, bench 44; pupils at (+-25, 27)")


@piece("kit.schoolroom.desk_a", **INFO)
def _(p):
    desk(p, 0, 0, askew=0.5)


@piece("kit.schoolroom.desk_b", **INFO)
def _(p):
    """One seat board was replaced last year and strapped underneath."""
    desk(p, 1, 1, new_seat=True)
    p.box((0.17, 0.225, 0.4395), (0.20, 0.325, 0.4412), STEEL, bevel=0.0005)


@piece("kit.schoolroom.desk_c", **INFO)
def _(p):
    """The board under the pupils' arms was replaced; the rest is old."""
    desk(p, 2, 0, new_top=True, askew=-0.4)


@piece("kit.schoolroom.desk_d", **INFO)
def _(p):
    desk(p, 3, 1)


# ------------------------------------------------------------ the front of the room
@piece("kit.schoolroom.dais_720", pivot="floor, middle", contact="top 15; the ramp is the 120 cm at the +X end", front="the pupils' side")
def _(p):
    """A hollow boarded platform, 7.20 x 1.40 x 0.15, with a ramp of 1 in 8 at one end."""
    dais(p, 1.40, True)
    for ob in p.objects:                                                       # built with the ramp at -X; in the room it belongs away from the cupboard
        ob.data.transform(pwkit.Matrix.Diagonal((-1, 1, 1, 1)))
        ob.data.flip_normals()
        if max(ob.dimensions) < 0.02:                                          # screw heads under 1 mm high: Blender's outward test fails at this size, so do it enlarged
            c, bm = sum((v.co for v in ob.data.vertices), pwkit.Vector()) / len(ob.data.vertices), bmesh.new()
            bm.from_mesh(ob.data)
            for f in (pwkit.Matrix.Scale(200, 4) @ pwkit.Matrix.Translation(-c), pwkit.Matrix.Translation(c) @ pwkit.Matrix.Scale(1 / 200, 4)):
                bm.transform(f)
                if f[0][0] > 1:
                    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                    if bm.calc_volume(signed=True) < 0:
                        bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.to_mesh(ob.data)
            bm.free()


@piece("kit.schoolroom.dais_back_720", pivot="floor, middle", contact="top 15", front="open: stands against the front part")
def _(p):
    """The same platform 0.70 deep. Behind dais_720 it makes 2.10, enough for the table and the chair."""
    dais(p, 0.70, False)


def dais(p, deep, nosing):
    x0, xr, x1, y0, y1, h = -3.60, -2.40, 3.60, -deep / 2, deep / 2, 0.15
    n = round(deep / 0.117)
    for i in range(n):                                                         # boards along X, butt-jointed over the joists
        a, b = y0 + (deep - 0.0) * i / n, y0 + deep * (i + 1) / n
        cut = xr + (x1 - xr) * (0.36 + 0.3 * (i % 2)) if i % 3 else xr + (x1 - xr) * 0.62
        for lo, hi in ((xr, cut), (cut, x1)):
            worn = i < 3 and nosing
            ob = p.box((lo + 0.0008, a + 0.0012, h - 0.024), (hi - 0.0008, b - 0.0012, h - p.rng.uniform(0, 0.0012)), TEAK, bevel=0.003, segments=2, grain="x")
            for x in (lo + 0.03, hi - 0.03):
                for y in (a + 0.028, b - 0.028):
                    bolt(p, (x, y, h - 0.0012), (0, 0, 1), IRON, r=0.0035, h=0.0008)
            del ob, worn
        ob = p.box((x0, a + 0.0012, h - 0.024), (xr - 0.001, b - 0.0012, h - 0.001), TEAK, bevel=0.002, segments=2, grain="x")
        for v in ob.data.vertices:                                             # the ramp: the boards run down to a feathered foot
            t = (v.co.x - x0) / (xr - x0)
            v.co.z = 0.004 + (v.co.z - 0.004) * t if v.co.z > h - 0.012 else max(0.0, (v.co.z) * t - 0.001 * (1 - t))
    if nosing:
        p.box((xr, y0 - 0.018, h - 0.040), (x1, y0 + 0.004, h - 0.0005), TEAK, bevel=0.007, segments=4, grain="x")
        for i in range(5):                                                     # framed riser
            a = xr + 0.02 + i * (x1 - xr - 0.04) / 5
            b = a + (x1 - xr - 0.04) / 5
            p.box((a + 0.004, y0 + 0.004, 0.012), (b - 0.004, y0 + 0.020, h - 0.036), TEAK, bevel=0.003, grain="x")
        for i in range(6):                                                     # grip strips on the ramp, one per step of a small foot
            x = x0 + 0.16 + 0.17 * i
            z = 0.15 * (x - x0) / 1.2 - 0.001
            p.box((x - 0.018, y0 + 0.05, z - 0.004), (x + 0.018, y1 - 0.02, z + 0.0045), "rubber", bevel=0.0015, grain="y", rot=(0, -math.degrees(math.atan(0.125)), 0))
    p.box((x1 - 0.020, y0 + 0.004, 0.0), (x1 - 0.002, y1 - 0.004, h - 0.024), TEAK, bevel=0.003, grain="y")
    for y in (y0 + 0.030, y1 - 0.030):
        p.box((xr - 0.10, y - 0.020, 0.0), (x1 - 0.02, y + 0.020, h - 0.0245), "schoolroom_teak_new", bevel=0.003, grain="x")
    # The ramp's cheeks.
    for y in (y0, y1):
        s = 1 if y < 0 else -1
        p.extrude([(x0 + 0.05, 0.0), (xr - 0.002, 0.0), (xr - 0.002, h - 0.025), (x0 + 0.05, 0.003)], 0.016, TEAK, plane="xz", at=min(y + s * 0.004, y + s * 0.020), bevel=0.001)


@piece("kit.schoolroom.blackboard", front="writing face", pivot="wall, bottom centre; hang it at 84", contact="face 2 proud, tray to 11.8", swap="slot schoolroom_board: v, u + 2.4 is the same board wiped clean")
def _(p):
    """712 x 172. Three painted sheets; the picture runs on across their joints."""
    for i in range(3):
        a = -3.50 + i * 7.0 / 3
        ob = p.box((a + 0.0015, -0.020, 0.07), (a + 7.0 / 3 - 0.0015, 0.0, 1.65), "schoolroom_board", bevel=0.001, segments=1, grain="z")
        atlas(ob, lambda x, y, z, a=a, i=i: (clamp(x - a, 0.002, 2.331), 1.6 * i + clamp(z - 0.07, 0.002, 1.578)))
    for i in (1, 2):
        x = -3.50 + i * 7.0 / 3
        p.box((x - 0.009, -0.0232, 0.075), (x + 0.009, -0.018, 1.645), TEAK, bevel=0.002, grain="z")
    p.box((-3.56, -0.042, 1.64), (3.56, 0.0, 1.72), TEAK, bevel=0.008, segments=3, grain="x")
    p.box((-3.56, -0.040, 0.0), (3.56, 0.0, 0.08), TEAK, bevel=0.006, segments=3, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * 3.56, s * 3.495))
        p.box((a, -0.041, 0.07), (b, 0.0, 1.65), TEAK, bevel=0.006, segments=3, grain="z")
        for z in (0.15, 0.86, 1.57):
            bolt(p, (s * 3.528, -0.040, z), (0, -1, 0), STEEL, r=0.007, h=0.002)
    p.box((-3.50, -0.110, 0.022), (3.50, -0.036, 0.034), TEAK, bevel=0.002, grain="x")
    p.box((-3.50, -0.118, 0.018), (3.50, -0.106, 0.056), TEAK, bevel=0.004, segments=3, grain="x")
    for i in range(7):
        x = -3.3 + i * 1.1
        p.box((x - 0.012, -0.104, 0.017), (x + 0.012, -0.036, 0.0225), IRON, bevel=0.001)
        p.box((x - 0.012, -0.0445, -0.0), (x + 0.012, -0.0385, 0.022), IRON, bevel=0.001)
    # Chalk dust banked in the tray, deepest under the places where the duster works.
    ph = p.rng.random() * 9

    def drift(u, v):
        x = -3.49 + 6.98 * u
        d = 0.0035 + 0.0055 * max(0.0, math.sin(x * 1.9 + ph) * math.sin(x * 4.3 + 1.0)) + 0.0012 * math.sin(x * 37) * math.sin(x * 11)
        return (x, -0.107 + 0.070 * v, 0.0338 + d * (0.35 + 0.65 * v) * math.sin(math.pi * min(1.0, 0.12 + v * 0.95)) ** 0.5)
    p.sheet(drift, 220, 6, "school_chalk", (6.98, 0.07), thickness=0.0)
    for x, l, yaw in ((-0.9, 0.075, 8), (-0.78, 0.05, -14), (0.35, 0.08, 3), (0.47, 0.03, 40), (1.9, 0.06, -6), (2.02, 0.022, 70), (-2.5, 0.07, 12), (-2.38, 0.028, -30), (2.9, 0.045, 20)):
        c, s = math.cos(math.radians(yaw)) * l / 2, math.sin(math.radians(yaw)) * l / 2
        p.cylinder((x - c, -0.074 - s, 0.0435), (x + c, -0.074 + s, 0.0435), 0.0052, "school_chalk", sides=12, bevel=0.0012)
    p.box((1.05, -0.102, 0.0380), (1.20, -0.052, 0.054), "schoolroom_felt", bevel=0.004, grain="x")
    p.box((1.052, -0.100, 0.054), (1.198, -0.054, 0.082), NEW, bevel=0.007, segments=3, grain="x")
    p.cylinder((-2.2, -0.078, 0.046), (-1.35, -0.064, 0.044), 0.0066, NEW, radius_top=0.0038, sides=10)


@piece("kit.schoolroom.smart_board_rail", pivot="wall, bottom centre; hang it at 256, on top of the blackboard's frame", length_cm=720)
def _(p):
    """Twin aluminium track in front of the blackboard, held off the wall by brackets."""
    for z in (0.030, 0.072):
        p.extrude([(-0.082, z - 0.010), (-0.060, z - 0.010), (-0.060, z + 0.010), (-0.082, z + 0.010), (-0.082, z + 0.006), (-0.070, z + 0.006), (-0.070, z - 0.006), (-0.082, z - 0.006)], 7.20, "schoolroom_aluminium", plane="yz", at=-3.60, bevel=0.0008)
    for i in range(7):
        x = -3.45 + i * 1.15
        p.box((x - 0.022, -0.062, 0.008), (x + 0.022, 0.0, 0.094), "schoolroom_fitting", bevel=0.003)
        p.box((x - 0.045, -0.006, -0.0), (x + 0.045, 0.0, 0.102), "schoolroom_fitting", bevel=0.002)
        for s in (-1, 1):
            bolt(p, (x + s * 0.034, -0.0055, 0.051), (0, -1, 0), STEEL, r=0.0055, h=0.003)
    for s in (-1, 1):
        p.box((s * 3.602 - 0.006, -0.088, 0.010), (s * 3.602 + 0.006, -0.054, 0.092), "schoolroom_bezel", bevel=0.003)
    pipe(p, [(3.50, -0.071, 0.012), (3.52, -0.066, -0.020), (3.590, -0.030, -0.040), (3.590, -0.012, -0.20)], 0.006, "plastic_black", bend=0.03, sides=8)


@piece("kit.schoolroom.smart_board", pivot="wall line, middle of its foot; slides along X between -257 and +257, foot at 137 above the floor", size_cm=[205, 9, 125], screen_cm=[190, 107])
def _(p):
    """86-inch panel in a folded aluminium frame, on two trolleys that hook over the rail (rail foot = 119 above this pivot)."""
    y0, y1 = -0.190, -0.100                                                    # clear of the chalk tray's lip at 11.8
    w, h = 2.05, 1.25
    p.box((-w / 2, y0 + 0.012, 0.0), (w / 2, y1, h), "schoolroom_fitting", bevel=0.010, segments=4)
    sx, sz0, sz1 = 0.95, 0.105, 0.105 + 1.07
    for a, b, c, d in ((-w / 2, -sx, 0.0, h), (sx, w / 2, 0.0, h), (-sx, sx, 0.0, sz0), (-sx, sx, sz1, h)):
        p.box((a + (0.0 if abs(a) > 1 else -0.001), y0, c), (b, y0 + 0.020, d), "schoolroom_aluminium", bevel=0.0035, segments=3, grain="x" if b - a > d - c else "z")
    p.box((-sx - 0.002, y0 + 0.0050, sz0 - 0.002), (sx + 0.002, y0 + 0.012, sz1 + 0.002), "schoolroom_screen", bevel=0.0)
    for i in range(5):                                                         # keys, a light and a row of sound holes
        p.box((0.60 + 0.055 * i, y0 - 0.0022, 0.044), (0.636 + 0.055 * i, y0 + 0.002, 0.060), "schoolroom_bezel", bevel=0.0012)
    p.box((0.560, y0 - 0.0010, 0.049), (0.566, y0 + 0.002, 0.055), "schoolroom_screen_mark", bevel=0.0)
    for s in (-1, 1):
        for i in range(16):
            p.cylinder((s * (0.18 + 0.016 * i), y0 - 0.0004, 0.052), (s * (0.18 + 0.016 * i), y0 + 0.002, 0.052), 0.0042, "schoolroom_bezel", sides=8, bevel=0.0)
        # Pen shelf ends, the trolley arm and its hook over both tracks.
        x = s * 0.62
        p.box((x - 0.040, y1 - 0.004, 0.30), (x + 0.040, y1 + 0.008, h - 0.02), "schoolroom_fitting", bevel=0.002)
        p.box((x - 0.030, y1 - 0.004, h - 0.10), (x + 0.030, y1 + 0.012, h + 0.045), "schoolroom_fitting", bevel=0.003)
        p.box((x - 0.030, y1 + 0.004, h + 0.030), (x + 0.030, y1 + 0.036, h + 0.045), "schoolroom_fitting", bevel=0.003)
        for dx in (-0.020, 0.020):
            p.cylinder((x + dx, y1 + 0.012, h + 0.0145), (x + dx, y1 + 0.030, h + 0.0145), 0.012, "plastic_black", sides=20, bevel=0.002)
    p.box((-0.36, y0 - 0.034, 0.012), (0.36, y0 + 0.002, 0.020), "schoolroom_aluminium", bevel=0.002, grain="x")
    p.box((-0.36, y0 - 0.036, 0.012), (0.36, y0 - 0.031, 0.028), "schoolroom_aluminium", bevel=0.002, grain="x")
    for x, m in ((-0.20, "schoolroom_bezel"), (0.05, "schoolroom_plastic_teal")):
        p.cylinder((x, y0 - 0.018, 0.0275), (x + 0.14, y0 - 0.018, 0.0275), 0.0068, m, sides=14, bevel=0.002)


@piece("kit.schoolroom.smart_board_lesson", pivot="the smart board's own pivot; show it only while the board is on")
def _(p):
    """A lesson as shapes of light: a tank that fills, its pipes and a rising line. No words; the game writes those."""
    y = -0.1862
    L, W, F, M = "schoolroom_screen_line", "schoolroom_screen_water", "schoolroom_screen_field", "schoolroom_screen_mark"
    box = lambda x0, z0, x1, z1, m, k=0: p.box((x0, y - 0.0005 - 0.0003 * k, z0), (x1, y + 0.0009, z1), m, bevel=0.0)
    box(-0.945, 0.110, 0.945, 1.170, F)
    line = lambda a, b, w, m, k=1: p.box((-w / 2, y - 0.0005 - 0.0003 * k, 0), (w / 2, y + 0.0006, math.dist(a, b)), m, bevel=0.0) and p.objects[-1].data.transform(
        __import__("mathutils").Matrix.Translation((a[0], 0, a[1])) @ __import__("mathutils").Matrix.Rotation(math.atan2(b[0] - a[0], b[1] - a[1]), 4, "Y"))
    box(-0.745, 0.285, -0.255, 0.625, W, 1)
    for q in (((-0.75, 0.28), (-0.75, 0.90)), ((-0.25, 0.28), (-0.25, 0.90)), ((-0.753, 0.28), (-0.247, 0.28)), ((-0.88, 1.02), (-0.62, 1.02)), ((-0.88, 0.97), (-0.67, 0.97)),
              ((-0.62, 1.023), (-0.62, 0.86)), ((-0.67, 0.973), (-0.67, 0.86)), ((-0.25, 0.36), (-0.12, 0.36)), ((-0.25, 0.31), (-0.12, 0.31))):
        line(*q, 0.007, L, 2)
    for i in range(6):
        line((-0.235, 0.32 + 0.1 * i), (-0.205 if i % 2 else -0.185, 0.32 + 0.1 * i), 0.004, L, 2)
    box(-0.655, 0.64, -0.635, 0.86, W, 1)
    line((0.10, 0.26), (0.10, 0.98), 0.006, L, 2)
    line((0.10, 0.26), (0.86, 0.26), 0.006, L, 2)
    for i in range(1, 7):
        line((0.10 + 0.11 * i, 0.26), (0.10 + 0.11 * i, 0.95), 0.0014, L, 1)
        line((0.10, 0.26 + 0.11 * i), (0.82, 0.26 + 0.11 * i), 0.0014, L, 1)
    pts = [(0.10 + 0.72 * t, 0.26 + 0.62 * t ** 0.62) for t in [i / 16 for i in range(17)]]
    for a, b in zip(pts, pts[1:]):
        line(a, b, 0.010, M, 3)
    for i, x in enumerate((-0.80, -0.55, -0.30, 0.55, 0.70)):
        box(x, 1.105, x + 0.12 + 0.05 * (i % 2), 1.125, L, 2)


@piece("kit.schoolroom.teacher_table", front="panelled face towards the class", contact="280 x 70, top 78")
def _(p):
    reuse(p, "kit.school.teacher_table", {"teak": TEAK})
    # A square of green baize under glass has marked its place; a tea ring beside it.
    p.box((-0.42, -0.10, 0.7795), (0.42, 0.27, 0.7815), "school_lino", bevel=0.0008)
    p.box((-0.43, -0.11, 0.7812), (0.43, 0.28, 0.7860), "glass_window", bevel=0.001)
    for x, yy, w, d, h, c in ((-0.95, 0.02, 0.22, 0.30, 0.026, "home_cover_navy"), (0.74, 0.02, 0.17, 0.24, 0.012, "schoolroom_cover_brown"), (0.745, 0.025, 0.17, 0.24, 0.012, "schoolroom_cover_brown")):
        book(p, x, yy, 0.7805 + (0.012 if x == 0.745 else 0.0), w, d, h, c, yaw=p.rng.uniform(-9, 9))


@piece("kit.schoolroom.teacher_chair", front="open side of the seat", contact="seat 46, back 92")
def _(p):
    reuse(p, "kit.school.teacher_chair", {"teak": TEAK})


@piece("kit.schoolroom.cupboard", front="-X", contact="70 x 135 x 180")
def _(p):
    reuse(p, "kit.school.cupboard", {"school_enamel_grey": "steel_worn_grey"})
    for ob in p.objects:                                                       # each side of the cupboard takes another part of the paint, or its rust would repeat
        uv = ob.data.uv_layers.active.data
        for poly in ob.data.polygons:
            n = poly.normal
            du, dv = ((0.0, 0.0), (0.53, 0.71), (1.10, 0.37))[max(range(3), key=lambda i: abs(n[i]))]
            du, dv = (du + 0.31, dv + 0.19) if n.x + n.y > 0 else (du, dv)
            for li in poly.loop_indices:
                uv[li].uv = (uv[li].uv[0] + du, uv[li].uv[1] + dv)


@piece("kit.schoolroom.clock_30", pivot="wall, middle of the face; hands at ten past ten", size_cm=[30, 5, 30])
def _(p):
    from kit_tower_lib import dial_marks, turn
    ax = (0, -1, 0)
    turn(p, [(0.0, 0.0), (0.140, 0.0), (0.150, 0.006), (0.150, 0.034), (0.146, 0.041), (0.136, 0.041), (0.133, 0.030), (0.0, 0.030)], "schoolroom_bakelite", axis=ax, sides=72)
    turn(p, [(0.0, 0.028), (0.1335, 0.028), (0.1335, 0.0312), (0.0, 0.0312)], "school_paper", axis=ax, sides=72)
    dial_marks(p, (0, -0.0314, 0), ax, (0, 0, 1), 0.124, 60, short=0.006, long=0.018, w=0.0022, every=5, mat="school_print")
    for a, l, w in ((-55, 0.070, 0.0075), (60, 0.105, 0.0055)):
        p.box((-w / 2, -0.0350, -0.016), (w / 2, -0.0338, l), "school_print", bevel=0.0004, rot=(0, a, 0), pivot=(0, -0.034, 0))
    turn(p, [(0.0, 0.0), (0.006, 0.0), (0.006, 0.006), (0.0, 0.007)], "brass", axis=ax, origin=(0, -0.032, 0), sides=16)
    # No glass: it was broken long ago, and the hands can be read from the last bench.


@piece("kit.schoolroom.notice_board_120", pivot="wall, bottom centre; hang it at 120", size_cm=[120, 3, 80], front="papers")
def _(p):
    """The class's own wall magazine: drawings and essays pinned on cork by pupils."""
    p.box((-0.575, -0.014, 0.025), (0.575, 0.0, 0.775), "school_cork", bevel=0.002)
    for z in (0.0, 0.76):
        p.box((-0.60, -0.028, z), (0.60, 0.0, z + 0.040), TEAK, bevel=0.004, segments=3, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * 0.60, s * 0.56))
        p.box((a, -0.0275, 0.038), (b, 0.0, 0.762), TEAK, bevel=0.004, segments=3, grain="z")
    y = -0.0145
    paper(p, -0.53, 0.44, 0.21, 0.297, y, tilt=1.5, lines=11, head=True, pins=2)
    paper(p, -0.28, 0.42, 0.297, 0.21, y, "school_paper_buff", tilt=-2.0, curl=0.006, pins=2)
    paper(p, 0.07, 0.40, 0.21, 0.297, y, "school_paper_blue", tilt=1.0, lines=13, pins=2)
    paper(p, 0.32, 0.455, 0.20, 0.28, y, tilt=-1.2, lines=8, head=True, pins=2)
    paper(p, -0.50, 0.09, 0.297, 0.21, y, tilt=-1.0, curl=0.006, pins=2)
    paper(p, -0.16, 0.08, 0.21, 0.27, y, "school_paper_buff", tilt=2.2, lines=10, pins=1)
    paper(p, 0.10, 0.07, 0.40, 0.28, y, tilt=0.4, curl=0.005, pins=2)
    # Three drawings in crayon: a river with a bridge, a tram, and a tree in the rain.
    yy = y - 0.0042
    river = lambda x0, z0, k, a, f: [(x0 + 0.24 * i / 24, yy - 0.0004, z0 + k + a * math.sin(i * f)) for i in range(25)]
    strands(p, [river(-0.255, 0.465, 0.012 * j, 0.004, 0.9) for j in range(3)], 0.0022, "schoolroom_crayon_blue", sides=5)
    strands(p, [[(-0.25 + 0.23 * i / 20, yy - 0.0004, 0.51 + 0.05 * abs(math.sin(i * math.pi / 10)) ** 0.7) for i in range(21)], [(-0.25, yy - 0.0004, 0.51), (-0.02, yy - 0.0004, 0.508)]], 0.0020, "schoolroom_crayon_orange", sides=5)
    tram = [[(-0.44, yy, 0.16), (-0.27, yy, 0.158), (-0.268, yy, 0.235), (-0.438, yy, 0.238), (-0.44, yy, 0.16)], [(-0.435, yy, 0.195), (-0.27, yy, 0.193)]] + [[(-0.40 + 0.045 * i, yy, 0.197), (-0.40 + 0.045 * i, yy, 0.232)] for i in range(3)]
    strands(p, tram, 0.0022, "schoolroom_crayon_green", sides=5)
    strands(p, [[(x + 0.014 * math.cos(t), yy, 0.150 + 0.014 * math.sin(t)) for t in [k * 0.45 for k in range(15)]] for x in (-0.40, -0.31)], 0.0020, "school_print", sides=5)
    strands(p, [[(0.20, yy, 0.12), (0.205, yy, 0.17), (0.20, yy, 0.21)]], 0.0045, "schoolroom_cover_brown", sides=6)
    strands(p, [[(0.20 + (0.045 + 0.012 * math.sin(5 * t)) * math.cos(t), yy, 0.250 + (0.040 + 0.010 * math.sin(4 * t)) * math.sin(t)) for t in [k * 0.21 for k in range(31)]] for _ in range(1)]
            + [[(0.17 + 0.02 * i, yy, 0.23 + 0.012 * (i % 2)), (0.18 + 0.02 * i, yy, 0.265)] for i in range(4)], 0.0030, "schoolroom_crayon_green", sides=5)
    strands(p, [[(0.29 + 0.022 * i, yy, 0.30 - 0.028 * (i % 3)), (0.28 + 0.022 * i, yy, 0.265 - 0.028 * (i % 3))] for i in range(8)], 0.0018, "schoolroom_crayon_blue", sides=5)


def chart(p):
    """A cloth-backed wall chart on two battens. Returns where a point of the picture lies."""
    p.sheet(lambda u, v: (-0.48 + 0.96 * u, -0.010 - 0.005 * math.sin(math.pi * v) - 0.003 * math.sin(2 * math.pi * u) * (1 - v), 0.03 + 0.70 * v), 16, 12, "school_paper", (0.96, 0.70), thickness=0.0012)
    for z in (0.018, 0.735):
        p.cylinder((-0.50, -0.013, z), (0.50, -0.013, z), 0.011, NEW, sides=16)
    pipe(p, [(-0.30, -0.013, 0.742), (0.0, -0.006, 0.795), (0.30, -0.013, 0.742)], 0.0015, "school_net", bend=0.002, sides=6)
    p.cylinder((0, 0.0, 0.793), (0, -0.014, 0.795), 0.0022, IRON, sides=8)
    return lambda x, z: (x, -0.0185 - 0.005 * math.sin(math.pi * (z - 0.03) / 0.70) * 0 - 0.0005, z)


@piece("kit.schoolroom.chart_100", pivot="wall, bottom centre; hang it at 125", size_cm=[100, 3, 75], front="picture")
def _(p):
    """The water cycle, as lines and shapes."""
    f = chart(p)
    sea = [[f(-0.44 + 0.034 * i, 0.10 + 0.024 * j + 0.004 * math.sin(i * 1.2 + j)) for i in range(15)] for j in range(4)]
    strands(p, sea, 0.0030, "schoolroom_crayon_blue", sides=5)
    strands(p, [[f(0.06 + 0.04 * i, 0.10 + 0.34 * (math.sin(math.pi * i / 10) ** 1.5)) for i in [k / 4 for k in range(41)]], [f(0.22 + 0.03 * i, 0.10 + 0.20 * math.sin(math.pi * i / 7)) for i in [k / 4 for k in range(29)]]], 0.0032, "schoolroom_crayon_green", sides=5)
    cloud = lambda cx, cz, r: [f(cx + (r + 0.25 * r * abs(math.sin(3 * t))) * math.cos(t) * 1.6, cz + (r + 0.25 * r * abs(math.sin(3 * t))) * math.sin(t) * 0.8) for t in [k * math.tau / 40 for k in range(41)]]
    strands(p, [cloud(0.20, 0.60, 0.050), cloud(-0.12, 0.62, 0.036)], 0.0026, "school_print", sides=5)
    strands(p, [[f(0.12 + 0.03 * i, 0.53), f(0.105 + 0.03 * i, 0.485)] for i in range(6)], 0.0022, "schoolroom_crayon_blue", sides=5)
    strands(p, [[f(-0.40 + 0.05 * math.cos(t), 0.62 + 0.05 * math.sin(t)) for t in [k * math.tau / 24 for k in range(25)]]], 0.0034, "schoolroom_crayon_orange", sides=5)
    for x in (-0.34, -0.24, -0.14):                                            # rising water
        strands(p, [[f(x + 0.010 * math.sin(k * 0.9), 0.22 + 0.026 * k) for k in range(10)], [f(x - 0.016, 0.43), f(x, 0.462), f(x + 0.018, 0.432)]], 0.0022, "schoolroom_crayon_orange", sides=5)


@piece("kit.schoolroom.chart_100_b", pivot="wall, bottom centre; hang it at 125", size_cm=[100, 3, 75], front="picture")
def _(p):
    """Four solids with their hidden edges dashed: cube, cylinder, cone and ball."""
    f = chart(p)
    ring = lambda cx, cz, a, b, t0=0.0, t1=math.tau: [f(cx + a * math.cos(t0 + (t1 - t0) * k / 40), cz + b * math.sin(t0 + (t1 - t0) * k / 40)) for k in range(41)]

    def dashed(q):
        return [q[i:i + 3] for i in range(0, len(q) - 2, 4)]
    line = lambda *q: [f(q[0][0] + (q[1][0] - q[0][0]) * k / 24, q[0][1] + (q[1][1] - q[0][1]) * k / 24) for k in range(25)]
    c = [(-0.40, 0.42), (-0.20, 0.42), (-0.20, 0.62), (-0.40, 0.62)]
    d = [(x + 0.075, z + 0.055) for x, z in c]
    solid = [line(c[i], c[(i + 1) % 4]) for i in range(4)] + [line(d[1], d[2]), line(d[2], d[3])] + [line(c[i], d[i]) for i in (1, 2, 3)]
    hidden = [line(d[0], d[1]), line(d[3], d[0]), line(c[0], d[0])]
    strands(p, solid, 0.0028, "schoolroom_crayon_blue", sides=5)
    strands(p, [q for h in hidden for q in dashed(h)], 0.0018, "schoolroom_crayon_blue", sides=5)
    strands(p, [ring(0.22, 0.655, 0.105, 0.026), ring(0.22, 0.43, 0.105, 0.026, math.pi, math.tau), line((0.115, 0.43), (0.115, 0.655)), line((0.325, 0.43), (0.325, 0.655))], 0.0028, "schoolroom_crayon_green", sides=5)
    strands(p, dashed(ring(0.22, 0.43, 0.105, 0.026, 0, math.pi)) + dashed(line((0.22, 0.43), (0.22, 0.655))), 0.0018, "schoolroom_crayon_green", sides=5)
    strands(p, [ring(-0.26, 0.11, 0.115, 0.028, math.pi, math.tau), line((-0.375, 0.11), (-0.26, 0.335)), line((-0.145, 0.11), (-0.26, 0.335))], 0.0028, "schoolroom_crayon_orange", sides=5)
    strands(p, dashed(ring(-0.26, 0.11, 0.115, 0.028, 0, math.pi)) + dashed(line((-0.26, 0.11), (-0.26, 0.335))), 0.0018, "schoolroom_crayon_orange", sides=5)
    strands(p, [ring(0.22, 0.215, 0.115, 0.115), ring(0.22, 0.215, 0.115, 0.030, math.pi, math.tau)], 0.0028, "school_print", sides=5)
    strands(p, dashed(ring(0.22, 0.215, 0.115, 0.030, 0, math.pi)) + dashed(line((0.22, 0.215), (0.335, 0.215))), 0.0018, "school_print", sides=5)


# ------------------------------------------------------------ ceiling and wall fittings
def fan_split(p, blades):
    """The school fan taken apart: what turns lies within 80 of the axis between z -0.42 and -0.40, outside the motor."""
    reuse(p, "kit.school.ceiling_fan_school", {"steel_cream": "schoolroom_fitting"})
    keep = []
    for ob in p.objects:
        r = max(math.hypot(v.co.x, v.co.y) for v in ob.data.vertices)
        off = sum((v.co.x for v in ob.data.vertices)) / len(ob.data.vertices), sum((v.co.y for v in ob.data.vertices)) / len(ob.data.vertices)
        turning = r > 0.13 or math.hypot(*off) > 0.05
        if turning == blades:
            keep.append(ob)
        else:
            pwkit.bpy.data.objects.remove(ob)
    p.objects = keep


@piece("kit.schoolroom.fan_body", pivot="ceiling point", contact="lowest part 46 below the ceiling")
def _(p):
    fan_split(p, False)


@piece("kit.schoolroom.fan_blades", pivot="ceiling point; spin about Z", span_cm=150)
def _(p):
    fan_split(p, True)


@piece("kit.schoolroom.tube_light_120", pivot="ceiling point, middle; runs along X", contact="hangs 11 below the ceiling")
def _(p):
    """A folded steel batten with a white reflector, one tube, spring holders, a starter, and the conduit's box."""
    m = "schoolroom_fitting"
    p.box((-0.60, -0.024, -0.052), (0.60, 0.024, -0.006), m, bevel=0.003, grain="x")
    for x in (-0.42, 0.42):
        p.box((x - 0.030, -0.016, -0.008), (x + 0.030, 0.016, 0.0), m, bevel=0.002)
    for s in (-1, 1):
        p.sheet(lambda u, v, s=s: (-0.600 + 1.200 * u, s * (0.022 + 0.070 * v), -0.050 + 0.022 * v * v - 0.012 * v), 2, 5, m, (1.2, 0.08), thickness=0.0012)
        p.box((s * 0.598 - 0.012, -0.013, -0.098), (s * 0.598 + 0.012, 0.013, -0.050), "plastic_white", bevel=0.004, segments=3)
        p.cylinder((s * 0.586, 0, -0.082), (s * 0.560, 0, -0.082), 0.0136, STEEL, sides=20, bevel=0.002)
        p.cylinder((s * 0.561, 0, -0.082), (s * 0.545, 0, -0.082), 0.01305, "plastic_black", sides=20, bevel=0.0)
    p.cylinder((-0.556, 0, -0.082), (0.556, 0, -0.082), 0.0130, "schoolroom_tube", sides=24, bevel=0.0)
    p.cylinder((0.36, 0.030, -0.052), (0.36, 0.030, -0.088), 0.0105, "plastic_white", sides=18, bevel=0.002)
    p.cylinder((0.0, 0, -0.008), (0.0, 0, 0.0), 0.034, "schoolroom_switch", sides=24, bevel=0.002)


@piece("kit.schoolroom.switch_board", pivot="wall, bottom centre; hang it at 125", size_cm=[46, 7, 28])
def _(p):
    """Teak board with a row of old tumbler switches, two fan regulators, a socket, and a new sensor plate screwed on beside them."""
    p.box((-0.23, -0.030, 0.0), (0.23, 0.0, 0.28), TEAK, bevel=0.006, segments=3, grain="x")
    p.box((-0.218, -0.034, 0.012), (0.218, -0.028, 0.268), TEAK, bevel=0.003, grain="x")
    for i in range(6):
        x = -0.180 + 0.052 * i
        p.lathe([(0.0, 0.0), (0.021, 0.0), (0.0225, 0.003), (0.019, 0.012), (0.012, 0.015), (0.0, 0.015)], "schoolroom_bakelite" if i != 3 else "schoolroom_switch", sides=28)
        q = p.objects[-1]
        q.data.transform(pwkit.Matrix.Translation((x, -0.034, 0.075)) @ pwkit.Matrix.Rotation(math.radians(90), 4, "X"))
        up = 1 if i % 3 else -1
        p.cylinder((x, -0.046, 0.075), (x, -0.062, 0.075 + 0.007 * up), 0.0042, "brass", radius_top=0.0052, sides=12, bevel=0.0008)
    for i, x in enumerate((-0.135, 0.0)):
        p.lathe([(0.0, 0.0), (0.040, 0.0), (0.042, 0.004), (0.040, 0.016), (0.034, 0.020), (0.0, 0.021)], "schoolroom_bakelite", sides=36)
        p.objects[-1].data.transform(pwkit.Matrix.Translation((x, -0.034, 0.185)) @ pwkit.Matrix.Rotation(math.radians(90), 4, "X"))
        p.lathe([(0.0, 0.0), (0.020, 0.0), (0.018, 0.016), (0.014, 0.019), (0.0, 0.019)], "schoolroom_bakelite", sides=12)
        p.objects[-1].data.transform(pwkit.Matrix.Translation((x, -0.054, 0.185)) @ pwkit.Matrix.Rotation(math.radians(90), 4, "X"))
        p.box((x - 0.0015, -0.0745, 0.186), (x + 0.0015, -0.0725, 0.203), "school_chalk", bevel=0.0, rot=(0, (40, -80)[i], 0), pivot=(x, -0.073, 0.185))
    p.box((0.085, -0.046, 0.140), (0.165, -0.032, 0.225), "schoolroom_switch", bevel=0.004, segments=3)
    for x, z, r in ((0.125, 0.203, 0.0055), (0.112, 0.172, 0.0042), (0.138, 0.172, 0.0042)):
        p.cylinder((x, -0.0463, z), (x, -0.0440, z), r, "plastic_black", sides=14, bevel=0.0)
    p.box((0.150, -0.042, 0.040), (0.212, -0.032, 0.112), "plastic_white", bevel=0.005, segments=3)
    p.box((0.158, -0.0432, 0.056), (0.204, -0.0415, 0.104), "schoolroom_screen", bevel=0.001)
    for x, z in ((-0.205, 0.255), (0.205, 0.255), (-0.205, 0.025), (0.205, 0.025)):
        bolt(p, (x, -0.034, z), (0, -1, 0), "brass", r=0.0045, h=0.0014)
    pipe(p, [(0.0, -0.010, 0.279), (0.0, -0.010, 1.75)], 0.0095, "schoolroom_switch", sides=12)
    for z in (0.55, 1.05, 1.55):
        p.box((-0.022, -0.004, z - 0.006), (0.022, 0.0, z + 0.006), STEEL, bevel=0.001)
        p.box((-0.011, -0.0212, z - 0.006), (0.011, -0.0185, z + 0.006), STEEL, bevel=0.0008)


# ------------------------------------------------------------ what pupils bring
def bottle(name, body, band, cap):
    @piece(f"kit.schoolroom.{name}", pivot="base, middle", size_cm=[7.4, 7.4, 25])
    def _(p):
        p.lathe([(0.0, 0.0), (0.033, 0.0), (0.0365, 0.004), (0.037, 0.012), (0.037, 0.165), (0.0345, 0.185), (0.026, 0.200), (0.0215, 0.206), (0.0, 0.206)], body, sides=48, smooth=50)
        if band:
            p.lathe([(0.0372, 0.040), (0.0374, 0.042), (0.0374, 0.120), (0.0372, 0.122)], band, sides=48)
        p.lathe([(0.0, 0.203), (0.0235, 0.203), (0.0245, 0.206), (0.0245, 0.236), (0.022, 0.241), (0.0, 0.242)], cap, sides=36)
        pipe(p, [(-0.022, 0, 0.228), (-0.024, 0, 0.250), (0.024, 0, 0.250), (0.022, 0, 0.228)], 0.0032, cap, bend=0.014, sides=8)


bottle("pupil_bottle", STEEL, "schoolroom_plastic_teal", "plastic_black")
bottle("pupil_bottle_b", STEEL, None, "plastic_black")
bottle("pupil_bottle_c", "schoolroom_plastic_blue", None, "plastic_white")
bottle("pupil_bottle_d", "schoolroom_plastic_red", "schoolroom_plastic_red", "plastic_black")


@piece("kit.schoolroom.pupil_tiffin", pivot="base, middle", size_cm=[17, 11.5, 5.6])
def _(p):
    from kit_tower_lib import loft, section
    ring = lambda w, d, r, z: [(x, y, z) for x, y in section(w, d, r, 6)]
    loft(p, [ring(0.150, 0.096, 0.020, 0.0), ring(0.158, 0.104, 0.024, 0.004), ring(0.160, 0.106, 0.026, 0.036), ring(0.163, 0.109, 0.027, 0.038), ring(0.163, 0.109, 0.027, 0.040)], STEEL, bevel=0.0)
    loft(p, [ring(0.166, 0.112, 0.028, 0.036), ring(0.167, 0.113, 0.028, 0.038), ring(0.167, 0.113, 0.028, 0.050), ring(0.160, 0.106, 0.026, 0.055), ring(0.120, 0.066, 0.016, 0.0555)], STEEL, bevel=0.0)
    for s in (-1, 1):
        p.box((s * 0.084 - 0.0012, -0.014, 0.018), (s * 0.084 + 0.0012, 0.014, 0.047), STEEL, bevel=0.0008)
        p.cylinder((s * 0.0865, -0.015, 0.046), (s * 0.0865, 0.015, 0.046), 0.0022, STEEL, sides=10)


@piece("kit.schoolroom.pupil_book_open", pivot="base, middle; the writer sits at -Y", size_cm=[34, 24, 2])
def _(p):
    """An exercise book lying open: two bellied page blocks, ruled, half written, with a pen in the fold."""
    for s in (-1, 1):
        surf = lambda u, v, s=s, k=0.0: (s * (0.002 + 0.163 * u), -0.118 + 0.236 * v, 0.0022 + (0.0085 if s < 0 else 0.0060) * (1 - (1 - u) ** 3 * 0.75) * (1 - 0.55 * u) * 1.7 + k + 0.0012 * u * u * math.sin(v * 5 + s))
        p.sheet(surf, 16, 6, "school_paper", (0.163, 0.236), thickness=0.0008)
        p.sheet(lambda u, v, s=s: (s * (0.002 + 0.161 * u), -0.117 + 0.234 * v, 0.0022 + 0.55 * (surf(u, v)[2] - 0.0022)), 10, 3, "school_paper", (0.161, 0.234), thickness=0.0010)
        p.box((min(0, s * 0.168), -0.120, 0.0), (max(0, s * 0.168), 0.120, 0.0020), "schoolroom_cover_brown", bevel=0.0006, segments=1)
        rows, ink = [], []
        for i in range(17):
            v = 0.90 - 0.052 * i
            rows.append([(q[0], q[1], q[2] + 0.0006) for q in (surf(0.06 + 0.88 * k / 6, v) for k in range(7))])
            if s < 0 or i < 8:
                u = 0.10
                while u < 0.86 and p.rng.random() < 0.96:
                    b = min(0.92, u + p.rng.uniform(0.05, 0.16))
                    n = 7
                    ink.append([(q[0], q[1] + 0.0016 * (-1) ** k, q[2] + 0.0008) for k, q in enumerate(surf(u + (b - u) * k / n, v + 0.014) for k in range(n + 1))])
                    u = b + 0.03
        strands(p, rows, 0.00022, "schoolroom_crayon_blue", sides=3)
        strands(p, ink, 0.00042, "school_print", sides=3)
    p.cylinder((0.012, -0.075, 0.0125), (0.034, 0.062, 0.0165), 0.0038, "schoolroom_crayon_blue", sides=12, bevel=0.001)
    p.cylinder((0.012, -0.075, 0.0125), (0.0098, -0.089, 0.0122), 0.0030, STEEL, radius_top=0.0006, sides=10, bevel=0.0)


@piece("kit.schoolroom.pupil_umbrella", pivot="tip on the floor; stands along +Z, lean it in the scene", size_cm=[9, 9, 86])
def _(p):
    from kit_tower_lib import loft
    rings, n = [], 48
    for t in [i / 24 for i in range(25)]:
        r = 0.010 + 0.030 * math.sin(math.pi * min(1.0, t * 0.62 + 0.02)) ** 0.8 * (1 - 0.15 * t)
        ring = []
        for k in range(n):
            a = math.tau * k / n
            fold = 1 + 0.26 * math.sin(8 * a + 3.0 * t) * min(1.0, 3 * t + 0.2)
            ring.append((r * fold * math.cos(a), r * fold * math.sin(a), 0.075 + 0.52 * t))
        rings.append(ring)
    loft(p, rings, "schoolroom_umbrella", bevel=0.0, smooth=60)
    p.lathe([(0.0, 0.0), (0.0035, 0.0), (0.0045, 0.030), (0.0060, 0.080), (0.0, 0.082)], STEEL, sides=16)
    p.lathe([(0.0330, 0.352), (0.0345, 0.354), (0.0345, 0.372), (0.0330, 0.374)], "schoolroom_umbrella", sides=32)
    p.cylinder((0, 0, 0.58), (0, 0, 0.76), 0.0050, STEEL, sides=14)
    pipe(p, [(0, 0, 0.70), (0, 0, 0.815), (0.030, 0, 0.850), (0.060, 0, 0.815), (0.060, 0, 0.775)], 0.0105, "wood_dark", bend=0.03, sides=14)


@piece("kit.schoolroom.pupil_tablet", pivot="base, middle", size_cm=[25, 17, 0.8])
def _(p):
    p.box((-0.125, -0.085, 0.0), (0.125, 0.085, 0.0068), "schoolroom_bezel", bevel=0.0030, segments=3)
    p.box((-0.117, -0.077, 0.0060), (0.117, 0.077, 0.0074), "schoolroom_screen", bevel=0.0004)
    p.box((-0.128, -0.088, 0.0), (-0.108, -0.066, 0.0085), "rubber", bevel=0.003)
    p.box((0.108, 0.066, 0.0), (0.128, 0.088, 0.0085), "rubber", bevel=0.003)
