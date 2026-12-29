"""Street family, part four: kerbs, drains, compound wall, bollard and the road-end barricades, plus the filled-sack shape the
other street files share. Imported by kit_street."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from kit_street import bolt, loft, put, rect_tube_frame, stripes, weather
from pwkit import piece


# ------------------------------------------------------------ ground edges, walls and barricades
@piece("kit.street.drain_cover_slab")
def _(p):
    """A cast cover slab 60 x 40 x 6 with two lifting irons and a row of slots."""
    slots = []
    for i in range(5):
        x = -0.16 + i * 0.08
        slots.append([(x - 0.009, -0.09), (x + 0.009, -0.09), (x + 0.009, 0.09), (x - 0.009, 0.09)])
    c = 0.012
    outline = [(-0.30 + c, -0.20), (0.262, -0.20), (0.283, -0.188), (0.291, -0.176), (0.30, -0.160), (0.30, 0.20 - c), (0.30 - c, 0.20), (-0.30 + c, 0.20), (-0.30, 0.20 - c), (-0.30, -0.20 + c)]
    p.extrude(outline, 0.060, "concrete", plane="xy", at=0.0, bevel=0.005, holes=slots)
    p.box((-0.18, -0.10, 0.003), (0.18, 0.10, 0.006), "street_soot", bevel=0.0)
    for s in (-1, 1):
        p.lathe([(0.0, 0.0585), (0.022, 0.0605), (0.030, 0.0608), (0.034, 0.0590)], "concrete", sides=24, origin=(s * 0.245, 0, 0))
        p.tube([(s * 0.245, -0.032, 0.058), (s * 0.245, -0.030, 0.064), (s * 0.245, 0.030, 0.064), (s * 0.245, 0.032, 0.058)], 0.005, "iron_dark", sides=8)


@piece("kit.street.kerb_200", note="tiles along X; road side is -Y; front 12 deep x 17 high")
def _(p):
    prof = [(-0.060, 0.0), (0.060, 0.0), (0.060, 0.166), (0.056, 0.170), (-0.026, 0.170), (-0.040, 0.166), (-0.050, 0.156), (-0.0555, 0.140)]
    for i in range(2):
        ob = p.extrude(prof, 0.988, "concrete", plane="yz", at=-1.0 + 0.006 + i * 1.0, bevel=0.006)
        weather(p, ob, 0.0022, 9.0, smooth=35)
    inner = [(-0.050, 0.0), (0.054, 0.0), (0.054, 0.160), (-0.030, 0.160), (-0.050, 0.140)]
    p.extrude(inner, 2.0, "plinth", plane="yz", at=-1.0, bevel=0.0)


@piece("kit.street.drain_channel_200", note="tiles along X; a shallow dished channel that sits ON the road slab (lip 2.8 cm), because the ground has no trench")
def _(p):
    prof = [(-0.125, 0.0), (0.125, 0.0), (0.125, 0.022), (0.121, 0.026), (0.100, 0.028), (0.092, 0.025), (0.070, 0.0125), (0.035, 0.005), (0.0, 0.003), (-0.035, 0.005), (-0.070, 0.0125), (-0.092, 0.025), (-0.100, 0.028), (-0.121, 0.026), (-0.125, 0.022)]
    for i in range(4):
        p.extrude(prof, 0.494, "concrete", plane="yz", at=-0.997 + i * 0.5, bevel=0.0025)
    p.extrude([(-0.12, 0.0005), (0.12, 0.0005), (0.12, 0.018), (0.099, 0.019), (0.07, 0.008), (-0.07, 0.008), (-0.099, 0.019), (-0.12, 0.018)], 2.0, "plinth", plane="yz", at=-1.0, bevel=0.0)
    # Standing water in the invert, with a wandering edge that meets itself at the tile ends.
    def wet(u, v):
        x = -1.0 + 2.0 * u
        half = 0.047 + 0.010 * math.sin(math.pi * x) + 0.006 * math.sin(3 * math.pi * x + 1.0)
        return (x, (v - 0.5) * 2 * half, 0.0085)
    p.sheet(wet, 48, 2, "street_water", (2.0, 0.1), thickness=0.0012)


@piece("kit.street.bollard_stone")
def _(p):
    """A dressed stone post: a square foot worked up into a tapering octagon with a shallow pyramid top. 45 wide, 90 high."""
    def ring(half, z, cut, n=6):
        """An octagon as a square with cut corners; every side carries n points so the chisel marks have something to move."""
        c = half * cut
        corners = [(half, -half + c), (half, half - c), (half - c, half), (-half + c, half), (-half, half - c), (-half, -half + c), (-half + c, -half), (half - c, -half)]
        out = []
        for k in range(8):
            (x0, y0), (x1, y1) = corners[k], corners[(k + 1) % 8]
            out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, z) for i in range(n)]
        return out
    steps = [(0.219, 0.0, 0.07), (0.225, 0.008, 0.07)] + [(0.225, z, 0.07) for z in (0.05, 0.09, 0.13, 0.165)] + [(0.221, 0.178, 0.09)]
    steps += [(0.221 - 0.026 * k / 5, 0.178 + 0.062 * k / 5, 0.09 + 0.48 * k / 5) for k in range(1, 6)]
    steps += [(0.195 - 0.030 * k / 14, 0.240 + 0.530 * k / 14, 0.57) for k in range(1, 15)]
    steps += [(0.157, 0.778, 0.57), (0.157, 0.792, 0.57), (0.165, 0.800, 0.57), (0.165, 0.835, 0.57), (0.158, 0.846, 0.57)]
    steps += [(0.158 * (1 - k / 5) + 0.012 * k / 5, 0.846 + 0.054 * k / 5, 0.57) for k in range(1, 6)]
    ob = loft(p, [ring(*q) for q in steps], "street_stone", caps=(True, True), smooth=28)
    for v in ob.data.vertices:
        if v.co.z > 0.002:
            q = v.co.copy()
            chip = 0.0035 * noise.noise(q * 13) + 0.0020 * noise.noise(q * 41)
            bite = max(0.0, noise.noise(q * 6 + Vector((9, 2, 5))) - 0.40) * 0.06
            k = 1 + (chip - bite) / max(0.05, math.hypot(q.x, q.y))
            v.co.x, v.co.y = q.x * k, q.y * k
    p._shade(ob, 28)
    p._box_uv(ob, "z")


@piece("kit.street.compound_wall_200", note="tiles along X; wall 25 x 220, coping top 228 as the emitter; same colour slot as a house wall")
def _(p):
    wall = [(-0.125, 0.36), (-0.125, 2.20), (0.125, 2.20), (0.125, 0.36)]
    p.extrude(wall, 2.0, "wall_cream", plane="yz", at=-1.0, bevel=0.0)
    p.extrude([(-0.150, 0.0), (-0.150, 0.350), (-0.144, 0.362), (-0.120, 0.380), (0.120, 0.380), (0.144, 0.362), (0.150, 0.350), (0.150, 0.0)], 2.0, "plinth", plane="yz", at=-1.0, bevel=0.0)
    cope = [(-0.155, 2.200), (-0.155, 2.232), (-0.150, 2.240), (-0.020, 2.276), (0.0, 2.280), (0.020, 2.276), (0.150, 2.240), (0.155, 2.232), (0.155, 2.200), (0.146, 2.200), (0.140, 2.207), (0.134, 2.200), (0.10, 2.190), (-0.10, 2.190), (-0.134, 2.200), (-0.140, 2.207), (-0.146, 2.200)]
    p.extrude(cope, 2.0, "trim_light", plane="yz", at=-1.0, bevel=0.0, smooth=25)
    # One pier per module, with a moulded neck and its own cap.
    p.box((-0.17, -0.147, 0.30), (0.17, 0.147, 2.185), "wall_cream", bevel=0.010, segments=3, grain="z")
    p.box((-0.19, -0.172, 0.0), (0.19, 0.172, 0.385), "plinth", bevel=0.012, segments=3)
    p.box((-0.185, -0.160, 2.10), (0.185, 0.160, 2.135), "trim_light", bevel=0.008, segments=3)
    p.box((-0.205, -0.180, 2.185), (0.205, 0.180, 2.245), "trim_light", bevel=0.010, segments=3)
    cap = p.box((-0.195, -0.170, 2.238), (0.195, 0.170, 2.300), "trim_light", bevel=0.006, segments=3)
    for v in cap.data.vertices:
        if v.co.z > 2.27:
            v.co.x, v.co.y = v.co.x * 0.35, v.co.y * 0.30
    p._shade(cap, 30)
    for x in (-0.62, 0.62):  # weep holes
        for s in (-1, 1):
            p.tube([(x, s * 0.10, 0.135), (x, s * 0.172, 0.130)], 0.022, "plastic_white", sides=20)
            p.cylinder((x, s * 0.171, 0.130), (x, s * 0.1735, 0.130), 0.017, "street_soot", sides=20, bevel=0.0)


@piece("kit.street.road_end_board", replaces="NsRoadEnd boards", note="100 x 40 x 110; tiles along X as a line of barricades; front striped")
def _(p):
    lean = math.degrees(math.atan2(0.16, 1.07))
    group = []
    def boards(rows, mats):
        start = len(p.objects)
        for z in rows:
            stripes(p, -0.498, 0.498, z, z + 0.150, -0.020, 0.020, mats, 0.125)
            for x in (-0.43, 0.43):
                bolt(p, (x, -0.020, z + 0.075), "-y", r=0.010)
        for x in (-0.43, 0.43):
            p.box((x - 0.030, 0.000, 0.0), (x + 0.030, 0.038, 1.085), "street_wood_worn", bevel=0.004, segments=3, grain="z")
        return p.objects[start:]
    front = boards((0.925, 0.635, 0.345), ("street_paint_red", "steel_cream"))
    put(front, Matrix.Translation((0, -0.178, 0.002)) @ Matrix.Rotation(math.radians(-lean), 4, "X"))
    back = boards((0.925, 0.345), ("street_paint_red", "steel_cream"))
    put(back, Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, -0.178, 0.002)) @ Matrix.Rotation(math.radians(-lean), 4, "X"))
    for x in (-0.43, 0.43):  # hinge strap and spreader chain
        p.cylinder((x - 0.036, 0.0, 1.075), (x + 0.036, 0.0, 1.075), 0.009, "iron_dark", sides=12)
        pts = [(x * 0.92, -0.115 + 0.23 * t, 0.42 - 0.045 * math.sin(math.pi * t)) for t in [k / 10 for k in range(11)]]
        p.tube(pts, 0.004, "iron_dark", sides=8)
    # Two sandbags across the feet keep it standing in the wind.
    for cx, yaw in ((-0.24, 4), (0.22, -7)):
        put(sack(p, 0.38, 0.22, 0.095, mat="street_jute", tie=False, seed=3, turn=cx > 0), Matrix.Translation((cx, -0.02, 0.0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z"))
    p.box((-0.46, -0.03, 0.105), (0.46, 0.03, 0.135), "street_wood_worn", bevel=0.004, grain="x")


@piece("kit.street.hazard_sign_460", replaces="NsRoadEnd hazard sign", note="panel z 130 to 190; blank face x -190 to 190")
def _(p):
    for x in (-2.14, 0.0, 2.14):
        w = 0.030 if x == 0.0 else 0.045
        p.box((x - w, -0.012, 0.0), (x + w, 0.044, 1.875), "steel_grey", bevel=0.005, grain="z")
        p.box((x - w - 0.035, -0.045, 0.0), (x + w + 0.035, 0.078, 0.012), "steel_grey", bevel=0.003)
        for s in (-1, 1):
            p.cylinder((x + s * (w + 0.018), 0.016, 0.010), (x + s * (w + 0.018), 0.016, 0.030), 0.009, "steel_bare", sides=6)
        for z in (1.40, 1.80):
            bolt(p, (x, 0.044, z), "y", r=0.012, h=0.010)
    for z in (1.345, 1.785):
        for a, b in ((-2.094, -0.031), (0.031, 2.094)):
            p.box((a, -0.012, z), (b, 0.022, z + 0.045), "steel_grey", bevel=0.004, grain="x")
    # The face: four folded sheets, black and yellow ends, a blank middle.
    for a, b in ((-1.90, -0.951), (-0.949, -0.001), (0.001, 0.949), (0.951, 1.90)):
        p.box((a, -0.036, 1.318), (b, -0.013, 1.882), "sign_face", bevel=0.002)
    for a, b in ((-2.284, -1.902), (1.902, 2.284)):
        stripes(p, a, b, 1.318, 1.882, -0.036, 0.023, ("steel_yellow", "steel_black"), 0.13, lean=-0.7 if a < 0 else 0.7)
    rect_tube_frame(p, -2.300, 2.300, 1.300, 1.900, -0.044, -0.010, 0.020, "steel_black", bevel=0.004)
    for x in (-0.95, 0.0, 0.95):
        for z in (1.36, 1.84):
            p.cylinder((x - 0.02, -0.036, z), (x - 0.02, -0.0385, z), 0.006, "steel_bare", sides=12, bevel=0.0008)


_SEWN = {}


def sewn_bag(length, depth, seed, nx=44, ny=34):
    """A flat bag sewn round its edge and pumped up by a short cloth simulation, so the creases at the seams are the real ones.
    Returns (vertices, faces, uvs) round z = 0; every size and seed is simulated once a run."""
    key = (round(length, 3), round(depth, 3), seed)
    if key in _SEWN:
        return _SEWN[key]
    rng = random.Random(seed)
    top = {(i, j): j * (nx + 1) + i for j in range(ny + 1) for i in range(nx + 1)}
    verts = [(length * (i / nx - 0.5), depth * (j / ny - 0.5), 0.0005 if 0 < i < nx and 0 < j < ny else 0.0) for j in range(ny + 1) for i in range(nx + 1)]
    low = dict(top)
    for j in range(1, ny):
        for i in range(1, nx):
            low[(i, j)] = len(verts)
            verts.append((verts[top[(i, j)]][0], verts[top[(i, j)]][1], -0.0005))
    verts = [(x + rng.uniform(-1, 1) * 0.0015, y + rng.uniform(-1, 1) * 0.0015, z) for x, y, z in verts]
    faces, uvs = [], []
    for table, flip in ((top, False), (low, True)):
        for j in range(ny):
            for i in range(nx):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                q = q[::-1] if flip else q
                faces.append([table[c] for c in q])
                uvs.append([(a / nx * length + (0.37 if flip else 0.0), b / ny * depth) for a, b in q])
    me = bpy.data.meshes.new("sewn")
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("sewn", me)
    scene = bpy.context.scene
    scene.collection.objects.link(ob)
    mod = ob.modifiers.new("cloth", "CLOTH")
    s = mod.settings
    s.quality, s.mass, s.air_damping = 7, 0.25, 6.0
    s.tension_stiffness = s.compression_stiffness = 22
    s.shear_stiffness, s.bending_stiffness = 6, 0.9
    s.use_pressure, s.uniform_pressure_force = True, 5.5
    s.effector_weights.gravity = 0.0
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, 46
    for f in range(1, 47):
        scene.frame_set(f)
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    out = [tuple(v.co) for v in done.vertices]
    bpy.data.objects.remove(ob)
    scene.frame_set(1)
    _SEWN[key] = (out, faces, uvs, nx, ny)
    return _SEWN[key]


def sack(p, length, depth, height, mat="street_jute", tie=True, seed=1, turn=False):
    """A filled sack lying flat, long axis X, resting on z = 0; length and depth are the finished size over the seams."""
    out, faces, uvs, nx, ny = sewn_bag(length * 1.10, depth * 1.16, seed)
    if turn:
        out = [(-x, -y, z) for x, y, z in out]
    span = [max(abs(v[a]) for v in out) for a in range(3)]
    margin = 0.020
    k = [(length / 2 - margin) / span[0], depth / 2 / span[1], 1.0]
    full = max(v[2] for v in out)
    def settle_z(z):
        """Weight above and below: the crown and the base flatten, the flanks stay round."""
        t = z / full
        return height / 2 * math.copysign(1 - (1 - min(1.0, abs(t))) ** 1.55, t)
    pts = [(x * k[0], y * k[1], settle_z(z) + height / 2) for x, y, z in out]
    base = min(q[2] for q in pts)
    pts = [(x, y, z - base) for x, y, z in pts]
    bm = bmesh.new()
    vs = [bm.verts.new(q) for q in pts]
    layer = bm.loops.layers.uv.new("UVMap")
    for f, uv in zip(faces, uvs):
        face = bm.faces.new([vs[i] for i in f])
        for loop, c in zip(face.loops, uv):
            loop[layer].uv = c
    made = [p._add(bm, mat, 0.0, 1, 80, None, None, None, 0.0)]
    # The sewn mouth and tail: a doubled hem standing off each end, with running stitches along it.
    for i in (0, nx):
        line = [Vector(pts[j * (nx + 1) + i]) for j in range(ny + 1)]
        s = 1 if line[0].x > 0 else -1
        line.sort(key=lambda q: q.y)
        droop = [0.004 * math.sin(7.0 * j / ny + seed) - 0.004 for j in range(ny + 1)]
        rows = [[(q.x + s * (margin * t - 0.006 * (1 - t)), q.y * (1 + 0.015 * t), q.z + droop[j] * t) for j, q in enumerate(line)] for t in (0.0, 0.35, 0.7, 1.0)]
        made.append(loft(p, rows, mat, closed=False, thick=0.0042, smooth=60))
        if tie:
            for j in range(1, ny - 1, 3):
                a, b = Vector(rows[1][j]) + Vector((0, 0, 0.0026)), Vector(rows[1][j + 2]) + Vector((0, 0, 0.0026))
                made.append(p.tube([tuple(a - Vector((0, 0, 0.002))), tuple(a.lerp(b, 0.2) + Vector((0, 0, 0.0006))), tuple(a.lerp(b, 0.8) + Vector((0, 0, 0.0006))), tuple(b - Vector((0, 0, 0.002)))], 0.0013, "cloth", sides=4))
    return made
