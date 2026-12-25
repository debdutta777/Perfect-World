"""Street furniture of Nabapara: poles, lamps, benches, the bus stop, boards, kerbs, walls and barricades.

Sizes come from the box versions (PerfectWorldLaneProps.cpp, PerfectWorldNeighbourhoodProps.cpp, ...Furniture.cpp,
...Boundaries.cpp). Stalls and carts are in kit_street_b.py, cloth and small props in kit_street_c.py, ground edges and
barricades in kit_street_d.py; importing this module registers all four. Free-standing pieces: pivot at the floor, centred on the footprint, front toward -Y."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from pwkit import piece


# ------------------------------------------------------------ helpers shared by the three street files
def put(ob, matrix):
    """Moves finished shapes by a matrix; accepts one object or a list."""
    for o in ob if isinstance(ob, (list, tuple)) else [ob]:
        o.data.transform(matrix)
    return ob


def settle(p):
    """Joins everything built so far. Each new shape costs time in proportion to the objects in the scene, so long pieces call
    this between sections (and only there: earlier references to single shapes end here)."""
    if len(p.objects) > 1:
        p.join()


def aim(a, b):
    """The matrix that carries something modelled up the Z axis from the origin onto the line from a toward b."""
    a, b = Vector(a), Vector(b)
    return Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(b - a).to_matrix().to_4x4()


def turned(centre, about="x", degrees=90.0):
    return Matrix.Translation(Vector(centre)) @ Matrix.Rotation(math.radians(degrees), 4, about.upper())


def bar(p, a, b, w, d, mat, bevel=0.003, segments=2):
    """A straight rectangular member from a to b, w wide by d deep."""
    length = (Vector(b) - Vector(a)).length
    return put(p.box((-w / 2, -d / 2, 0), (w / 2, d / 2, length), mat, bevel=bevel, segments=segments, grain="z"), aim(a, b))


def bolt(p, co, axis="y", r=0.009, h=0.007, mat="steel_bare"):
    """A hexagonal bolt head standing on a surface at co and projecting along axis (prefix '-' for the other way)."""
    s = -1 if axis[0] == "-" else 1
    d = [0, 0, 0]
    d["xyz".index(axis[-1])] = s * h
    return p.cylinder(co, tuple(c + e for c, e in zip(co, d)), r, mat, sides=6, bevel=0.0012)


def flex(points, per=6):
    """Runs a smooth curve through a few hand-placed points, so cables bend instead of folding."""
    q = [Vector(c) for c in points]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(q[-2])]


def loft(p, rings, mat, closed=True, caps=(False, False), thick=0.0, smooth=60):
    """Skins rings of points (all the same length). UVs run in metres round and along. thick turns a skin into a solid."""
    n = len(rings[0])
    bm = bmesh.new()
    vs = [[bm.verts.new(q) for q in ring] for ring in rings]
    layer = bm.loops.layers.uv.new("UVMap")
    widest = max(rings, key=lambda r: sum((Vector(r[i]) - Vector(r[i - 1])).length for i in range(n)))
    across = [0.0]
    for i in range(n):
        across.append(across[-1] + (Vector(widest[(i + 1) % n]) - Vector(widest[i])).length)
    run = [0.0]
    for a, b in zip(rings, rings[1:]):
        run.append(run[-1] + max((Vector(a[i]) - Vector(b[i])).length for i in range(0, n, max(1, n // 8))))
    for j in range(len(rings) - 1):
        for i in range(n if closed else n - 1):
            k = (i + 1) % n
            f = bm.faces.new((vs[j][i], vs[j][k], vs[j + 1][k], vs[j + 1][i]))
            for loop, uv in zip(f.loops, ((across[i], run[j]), (across[i + 1], run[j]), (across[i + 1], run[j + 1]), (across[i], run[j + 1]))):
                loop[layer].uv = uv
    for wanted, ring in zip(caps, (vs[0], vs[-1])):
        if wanted:
            f = bm.faces.new(ring)
            for loop in f.loops:
                loop[layer].uv = (loop.vert.co.x, loop.vert.co.y)
    ob = p._add(bm, mat, 0.0, 1, smooth, None, None, None, 0.0)
    if thick:
        mod = ob.modifiers.new("solid", "SOLIDIFY")
        mod.thickness, mod.offset = thick, 0
        p._apply(ob)
        p._shade(ob, smooth)
    return ob


def weather(p, ob, amount, scale, smooth=40, keep=None):
    """Pushes vertices about with smooth noise: chiselled stone, hand-laid clay. keep(co) false leaves a vertex alone."""
    for v in ob.data.vertices:
        if keep is None or keep(v.co):
            v.co += noise.noise_vector(v.co * scale + Vector((p.rng.random() * 1e-4, 3.7, 1.9))) * amount
    p._shade(ob, smooth)
    return ob


def bamboo(p, a, b, r, bend=0.008, mat="street_bamboo"):
    """A bamboo culm with swollen nodes, a cut hollow end and a slight natural bend."""
    length = (Vector(b) - Vector(a)).length
    prof, z = [(0.0, 0.0), (r * 1.04, 0.0)], p.rng.uniform(0.10, 0.24)
    size = lambda q: r * (1.05 - 0.14 * q / length)
    while z < length - 0.05:
        s = size(z)
        prof += [(s * 0.98, z - 0.016), (s * 1.10, z - 0.005), (s * 1.05, z + 0.002), (s * 1.08, z + 0.006), (s * 0.96, z + 0.016)]
        z += p.rng.uniform(0.25, 0.34)
    s = size(length)
    prof += [(s, length - 0.002), (s * 0.96, length), (s * 0.76, length), (s * 0.74, length - 0.03), (0.0, length - 0.03)]
    ob = p.lathe(prof, mat, sides=12, smooth=60)
    ang = p.rng.uniform(0, 6.28)
    for v in ob.data.vertices:
        off = bend * math.sin(math.pi * v.co.z / length)
        v.co.x += off * math.cos(ang)
        v.co.y += off * math.sin(ang)
    return put(ob, aim(a, b))


def lashing(p, centre, axis, r, turns=5, rope=0.0035, mat="street_jute", pitch=2.0):
    """Rope wound round a post at centre, with a loose tail."""
    h = turns * rope * pitch
    pts = [((r + rope * 0.7) * math.cos(t), (r + rope * 0.7) * math.sin(t), -h / 2 + h * t / (turns * 2 * math.pi)) for t in [k * math.pi / 5 for k in range(turns * 10 + 1)]]
    x, y, z = pts[-1]
    pts += [(x + 0.012, y + 0.004, z - 0.01), (x + 0.018, y + 0.008, z - 0.05), (x + 0.014, y + 0.010, z - 0.08)]
    c = Vector(centre)
    return put(p.tube(pts, rope, mat, sides=6), aim(c, c + Vector(axis)))


def cable_coil(p, centre, radius, turns, wire=0.006, mat="plastic_black", normal="y", squash=1.25):
    """Spare cable gathered in an untidy hanging loop and tied at the top."""
    pts = []
    for k in range(turns * 20 + 1):
        t = 2 * math.pi * k / 20
        rr = radius * (1 + 0.10 * noise.noise(Vector((t * 0.31, centre[2], 0.0))) + 0.03 * math.sin(t * 2.7))
        a, b, d = rr * math.cos(t), rr * math.sin(t) * squash, 0.022 * math.sin(t * 0.37 + centre[2] * 5)
        pts.append((centre[0] + a, centre[1] + d, centre[2] + b) if normal == "y" else (centre[0] + d, centre[1] + a, centre[2] + b))
    return p.tube(pts, wire, mat, sides=8)


def corrugated(p, x0, x1, y0, y1, height, mat, pitch=0.076, amp=0.009, thick=0.0016, rows=6):
    """A corrugated sheet with its flutes running along Y; height(x, y) is the middle surface."""
    n = max(8, int((x1 - x0) / pitch * 8))
    def at(u, v):
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
        return (x, y, height(x, y) + amp * math.sin(2 * math.pi * (x - x0) / pitch))
    return p.sheet(at, n, rows, mat, (x1 - x0, y1 - y0), thickness=thick)


def stripes(p, x0, x1, z0, z1, y, depth, mats, pitch, lean=1.0, bevel=0.0008):
    """A board made of slanting coloured bands that butt together: hazard paint without coplanar faces."""
    h, i = z1 - z0, 0
    x = x0 - h * lean
    while x < x1:
        pts = [(x, 0.0), (x + pitch, 0.0), (x + pitch + h * lean, h), (x + h * lean, h)]
        for limit, keep_above in ((x0, True), (x1, False)):
            out = []
            for a, b in zip(pts, pts[1:] + pts[:1]):
                ia, ib = (a[0] >= limit) == keep_above or a[0] == limit, (b[0] >= limit) == keep_above or b[0] == limit
                if ia:
                    out.append(a)
                if ia != ib:
                    t = (limit - a[0]) / (b[0] - a[0])
                    out.append((limit, a[1] + (b[1] - a[1]) * t))
            pts = out
            if len(pts) < 3:
                break
        clean = [q for k, q in enumerate(pts) if math.dist(q, pts[k - 1]) > 1e-4] if pts else []
        if len(clean) >= 3 and max(q[0] for q in clean) - min(q[0] for q in clean) > 0.004:
            p.extrude([(a, z0 + b) for a, b in clean], depth, mats[i % len(mats)], at=y, bevel=bevel)
        x += pitch
        i += 1


def rect_tube_frame(p, x0, x1, z0, z1, y0, y1, w, mat, bevel=0.004):
    """Four mitre-free members round a rectangle in the XZ plane."""
    p.box((x0, y0, z0), (x0 + w, y1, z1), mat, bevel=bevel, grain="z")
    p.box((x1 - w, y0, z0), (x1, y1, z1), mat, bevel=bevel, grain="z")
    p.box((x0 + w, y0 + 0.001, z0), (x1 - w, y1 - 0.001, z0 + w), mat, bevel=bevel, grain="x")
    p.box((x0 + w, y0 + 0.001, z1 - w), (x1 - w, y1 - 0.001, z1), mat, bevel=bevel, grain="x")


# ------------------------------------------------------------ poles
def insulator(p, x, y, z):
    """A brown porcelain pin insulator, 14 cm high, standing on a steel pin at (x, y, z)."""
    p.cylinder((x, y, z - 0.05), (x, y, z + 0.05), 0.009, "steel_bare", sides=10)
    p.cylinder((x, y, z), (x, y, z + 0.012), 0.017, "steel_bare", sides=6)
    p.lathe([(0.012, 0.034), (0.036, 0.030), (0.047, 0.036), (0.045, 0.046), (0.026, 0.060), (0.028, 0.068), (0.041, 0.074), (0.039, 0.084), (0.024, 0.096),
             (0.021, 0.104), (0.020, 0.114), (0.026, 0.121), (0.027, 0.130), (0.020, 0.138), (0.0, 0.140)], "street_porcelain", sides=28, origin=(x, y, z), smooth=70)


def pole_half(z):
    return 0.14 * (1 - 0.36 * z / 9.0)


def concrete_pole(p, busy=True):
    """The tapered pre-stressed pole with its cross-arm at 825, junction box, earth pipe, step irons and cable coils."""
    shaft = p.box((-0.14, -0.14, 0.0), (0.14, 0.14, 9.0), "concrete", bevel=0.022, segments=3, grain="z")
    for v in shaft.data.vertices:
        k = pole_half(v.co.z) / 0.14
        v.co.x, v.co.y = v.co.x * k, v.co.y * k
    # Cross-arm: a rolled channel strapped to the front face, two flat stays, three insulators.
    f = -pole_half(8.3)
    y0 = f - 0.055
    p.extrude([(f, 8.250), (y0, 8.250), (y0, 8.260), (f - 0.010, 8.260), (f - 0.010, 8.360), (y0, 8.360), (y0, 8.370), (f, 8.370)], 1.50, "street_galvanised", plane="yz", at=-0.75, bevel=0.0015)
    for z in (8.285, 8.335):
        for x in (-0.115, 0.115):
            p.cylinder((x, f - 0.030, z), (x, -f + 0.030, z), 0.006, "steel_bare", sides=8)
            bolt(p, (x, f - 0.012, z), "-y", r=0.012, h=0.010)
    p.box((-0.135, -f + 0.002, 8.265), (0.135, -f + 0.014, 8.355), "street_galvanised", bevel=0.002)
    for s in (-1, 1):
        bar(p, (s * 0.045, f - 0.008, 7.88), (s * 0.46, f - 0.018, 8.262), 0.035, 0.007, "street_galvanised", bevel=0.001)
        bolt(p, (s * 0.445, f - 0.021, 8.247), "-y", r=0.010)
        insulator(p, s * 0.60, f - 0.030, 8.370)
    insulator(p, 0.0, f - 0.030, 8.370)
    bolt(p, (0.0, f - 0.012, 7.88), "-y", r=0.012, h=0.010)
    # Earth wire in a pipe down the +X side, clipped at intervals.
    p.tube([(pole_half(0) + 0.012, 0.05, 0.0), (pole_half(2.4) + 0.014, 0.05, 2.4)], 0.011, "street_galvanised", sides=12)
    p.tube([(pole_half(2.4) + 0.014, 0.05, 2.38), (pole_half(5) + 0.005, 0.046, 5.0), (pole_half(8) + 0.004, 0.04, 8.0), (0.03, f - 0.01, 8.25)], 0.0035, "steel_bare", sides=8)
    for z in (0.5, 1.3, 2.1):
        x = pole_half(z)
        p.box((x - 0.002, 0.020, z - 0.012), (x + 0.027, 0.080, z + 0.012), "street_galvanised", bevel=0.002)
    settle(p)
    # Number plate: a blank enamel panel with a painted band above and below.
    q = pole_half(1.75)
    p.box((-0.085, -q - 0.006, 1.66), (0.085, -q + 0.002, 1.84), "sign_face", bevel=0.002)
    for x in (-0.07, 0.07):
        bolt(p, (x, -q - 0.006, 1.75), "-y", r=0.005, h=0.004)
    # Junction box with a sloping lid, gland and two conduits.
    q = pole_half(2.9)
    box = [(-q - 0.170, 2.70), (-q - 0.004, 2.70), (-q - 0.004, 3.16), (-q - 0.170, 3.12)]
    p.extrude(box, 0.34, "steel_grey", plane="yz", at=-0.17, bevel=0.006)
    p.extrude([(-q - 0.186, 3.122), (-q - 0.186, 3.108), (-q - 0.180, 3.108), (-q - 0.176, 3.118), (0.0 - q, 3.162), (-q, 3.172)], 0.37, "steel_grey", plane="yz", at=-0.185, bevel=0.001)
    p.box((-0.150, -q - 0.178, 2.72), (0.150, -q - 0.168, 3.095), "steel_grey", bevel=0.004)
    for z in (2.80, 3.02):
        p.cylinder((-0.158, -q - 0.174, z - 0.025), (-0.158, -q - 0.174, z + 0.025), 0.007, "steel_bare", sides=10)
    p.tube([(0.115, -q - 0.178, 2.93), (0.115, -q - 0.192, 2.93), (0.115, -q - 0.192, 2.87), (0.115, -q - 0.178, 2.87)], 0.004, "steel_bare", sides=8)
    for x, top in ((-0.09, 5.05), (-0.055, 4.72)):
        p.tube(flex([(x, -q - 0.07, 3.13), (x, -q - 0.06, 3.22), (x * 0.9, -pole_half(3.5) - 0.012, 3.50), (x * 0.8, -pole_half(top) - 0.010, top)]), 0.010, "plastic_black", sides=10)
    p.tube(flex([(0.06, -q - 0.08, 2.71), (0.06, -q - 0.08, 2.60), (0.05, -pole_half(2.4) - 0.014, 2.42), (0.05, -pole_half(0.2) - 0.014, 0.0)]), 0.013, "plastic_black", sides=12)
    for z in (0.45, 1.25, 2.05):
        y = -pole_half(z)
        p.box((0.018, y - 0.030, z - 0.010), (0.082, y + 0.002, z + 0.010), "street_galvanised", bevel=0.002)
    # Step irons up two sides, starting above reach.
    for i in range(12):
        z, s = 3.5 + i * 0.40, 1 if i % 2 else -1
        x = pole_half(z)
        p.tube([(s * (x - 0.01), 0.0, z), (s * (x + 0.125), 0.0, z), (s * (x + 0.135), 0.0, z + 0.012), (s * (x + 0.135), 0.0, z + 0.030)], 0.008, "iron_dark", sides=8)
    settle(p)
    # Strapping bands that hold the communication cables, small splitter boxes, and coils of spare cable.
    for z in (4.75, 5.15, 6.95):
        h = pole_half(z) + 0.003
        p.box((-h, -h, z - 0.015), (h, h, z + 0.015), "steel_bare", bevel=0.004)
    if busy:
        q = pole_half(5.0)
        cable_coil(p, (-0.05, -q - 0.050, 4.86), 0.17, 7, wire=0.0065)
        cable_coil(p, (0.10, -q - 0.085, 4.98), 0.13, 5, wire=0.005)
        cable_coil(p, (q + 0.05, 0.02, 5.02), 0.15, 5, wire=0.0055, normal="x")
        p.box((0.02, -q - 0.10, 5.24), (0.17, -q - 0.002, 5.44), "plastic_black", bevel=0.010, segments=3)
        p.box((-0.15, -q - 0.07, 5.28), (-0.03, -q - 0.002, 5.43), "plastic_white", bevel=0.008, segments=3)
        for k in range(5):
            x = -0.13 + k * 0.055 + p.rng.uniform(-0.01, 0.01)
            sway = p.rng.uniform(-0.04, 0.04)
            p.tube(flex([(x, -q - 0.045, 5.24), (x + sway, -q - 0.08, 5.10 - 0.05 * (k % 3)), (x * 0.6, -q - 0.055, 4.98 - 0.04 * (k % 2)), (x * 0.4, -q - 0.02, 4.76)]), 0.0045, "plastic_black", sides=8)
        for k, z in enumerate((6.80, 6.95, 7.05)):
            a = -pole_half(z)
            p.tube(flex([(-0.02 + 0.02 * k, -q - 0.03, 5.42), (0.03 - 0.03 * k, a - 0.020, 6.2), (0.01 * k, a - 0.012, z)]), 0.0055, "plastic_black", sides=8)
        cable_coil(p, (0.02, -pole_half(6.9) - 0.045, 6.78), 0.11, 4, wire=0.005)


def jumper(p, a, b, slack, mat="plastic_black", r=0.006):
    a, b = Vector(a), Vector(b)
    pts = []
    for k in range(15):
        t = k / 14
        q = a.lerp(b, t)
        q += Vector((0, -1, -0.25)) * slack * math.sin(math.pi * t)
        pts.append(tuple(q))
    p.tube(pts, r, mat, sides=8)


@piece("kit.street.pole_power", replaces="AddPole, NsPowerPole", note="cross-arm runs along X on the front face; wires attach at z 849")
def _(p):
    concrete_pole(p)


@piece("kit.street.pole_transformer", replaces="AddPole bTransformer", note="60x60x100 tank stands in front of the pole at 590, not round it")
def _(p):
    concrete_pole(p)
    settle(p)
    back = -pole_half(6.0) - 0.055
    # A bracket of two channels with raking struts, bolted through the pole.
    for x in (-0.16, 0.16):
        p.box((x - 0.030, back - 0.56, 5.815), (x + 0.030, 0.16, 5.895), "street_galvanised", bevel=0.004, grain="y")
        bar(p, (x, back - 0.44, 5.82), (x * 0.86, back + 0.02, 5.33), 0.045, 0.045, "street_galvanised", bevel=0.003)
    for z in (5.33, 5.86):
        q = pole_half(z)
        for y in (-q - 0.022, q + 0.022):
            p.box((-0.22, y - 0.020, z - 0.035), (0.22, y + 0.020, z + 0.035), "street_galvanised", bevel=0.003, grain="x")
        for x in (-0.19, 0.19):
            p.cylinder((x, -q - 0.055, z), (x, q + 0.055, z), 0.008, "steel_bare", sides=8)
    # Tank: a rounded welded body, bolted lid, cooling fins on three sides, bushings and a low-voltage box.
    f, b = back - 0.50, back
    p.box((-0.205, f + 0.09, 5.900), (0.205, b, 6.640), "steel_grey", bevel=0.045, segments=4)
    p.box((-0.235, f + 0.06, 6.640), (0.235, b + 0.012, 6.656), "steel_grey", bevel=0.004)
    p.box((-0.235, f + 0.06, 6.658), (0.235, b + 0.012, 6.676), "steel_grey", bevel=0.005)
    for i in range(6):
        x = -0.20 + i * 0.08
        for y in (f + 0.075, b - 0.003):
            p.cylinder((x, y, 6.630), (x, y, 6.690), 0.007, "steel_bare", sides=6)
    for s in (-1, 1):
        for i in range(7):
            y = f + 0.135 + i * 0.044
            p.box((s * 0.200 if s > 0 else -0.290, y - 0.0035, 6.02), (0.290 if s > 0 else -0.200, y + 0.0035, 6.55), "steel_grey", bevel=0.003, grain="z")
        for z in (6.07, 6.50):
            p.tube([(s * 0.284, f + 0.120, z), (s * 0.284, f + 0.415, z)], 0.006, "steel_grey", sides=8)
    for i in range(8):
        x = -0.154 + i * 0.044
        p.box((x - 0.0035, f + 0.012, 6.10), (x + 0.0035, f + 0.095, 6.50), "steel_grey", bevel=0.003, grain="z")
    for x in (-0.13, 0.0, 0.13):
        insulator(p, x, f + 0.30, 6.700)
        p.lathe([(0.030, 6.676), (0.030, 6.700), (0.022, 6.715), (0.0, 6.715)], "steel_grey", sides=20, origin=(x, f + 0.30, 0))
        jumper(p, (x * 1.0, f + 0.30, 6.84), (x * 4.6, -pole_half(8.3) - 0.03, 8.49), 0.16 + 0.05 * abs(x))
    for x in (-0.12, -0.04, 0.04, 0.12):
        p.lathe([(0.016, 0.0), (0.020, 0.012), (0.012, 0.022), (0.018, 0.034), (0.010, 0.046), (0.0, 0.05)], "street_porcelain", sides=16, origin=(x, f + 0.16, 6.676))
        p.tube(flex([(x, f + 0.16, 6.72), (x * 1.1, f + 0.02, 6.74), (x * 0.9, f - 0.04, 6.60), (x * 0.6, f - 0.035, 6.15), (x * 0.5, f + 0.04, 5.96), (x * 0.45, b - 0.02, 5.75), (x * 0.4, b + 0.02, 5.45)]), 0.009, "plastic_black", sides=10)
    settle(p)
    # Breather and oil gauge, blank rating plate, drain valve.
    p.tube([(0.19, b - 0.10, 6.676), (0.19, b - 0.10, 6.75), (0.245, b - 0.10, 6.75), (0.245, b - 0.10, 6.62)], 0.008, "steel_grey", sides=10)
    p.cylinder((0.245, b - 0.10, 6.52), (0.245, b - 0.10, 6.62), 0.024, "glass_window", sides=20)
    p.box((-0.06, f + 0.004, 6.545), (0.06, f + 0.094, 6.625), "sign_face", bevel=0.002)
    p.cylinder((0.0, f + 0.10, 5.955), (0.0, f + 0.045, 5.955), 0.016, "brass", sides=16)
    p.tube([(-0.03, f + 0.045, 5.955), (0.03, f + 0.045, 5.955)], 0.006, "iron_dark", sides=8)


@piece("kit.street.pole_tram", replaces="tram pole pairs, NsBuildStreetFurniture", note="span wire eyes at z 820 on +X and -X")
def _(p):
    """A stepped steel tube pole with a cast base, 9 m high."""
    p.lathe([(0.0, 0.0), (0.166, 0.0), (0.170, 0.012), (0.167, 0.045), (0.156, 0.064), (0.0, 0.068)], "concrete", sides=48, bevel=0.0)
    base = [(0.140, 0.060), (0.148, 0.075), (0.148, 0.130), (0.140, 0.150), (0.130, 0.160), (0.127, 0.62), (0.133, 0.64), (0.142, 0.665), (0.142, 0.690), (0.131, 0.715), (0.120, 0.735), (0.110, 0.760)]
    p.lathe(base, "steel_green", sides=48, smooth=40)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        c, s = math.cos(a), math.sin(a)
        ob = p.box((-0.022, -0.006, 0.18), (0.022, 0.006, 0.60), "steel_green", bevel=0.005, segments=3, grain="z")
        put(ob, Matrix.Translation((0.129 * c, 0.129 * s, 0)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z"))
    prof = [(0.108, 0.74), (0.108, 3.60), (0.112, 3.61), (0.112, 3.72), (0.104, 3.75), (0.090, 3.77), (0.090, 6.30), (0.094, 6.31), (0.094, 6.40), (0.086, 6.43), (0.074, 6.45), (0.074, 8.86)]
    p.lathe(prof, "steel_green", sides=40, smooth=35)
    p.lathe([(0.074, 8.85), (0.090, 8.86), (0.092, 8.875), (0.076, 8.89), (0.050, 8.905), (0.044, 8.92), (0.052, 8.945), (0.044, 8.975), (0.020, 8.995), (0.0, 9.0)], "steel_green", sides=40, smooth=60)
    p.lathe([(0.1105, 1.10), (0.1110, 1.105), (0.1110, 1.395), (0.1105, 1.40)], "steel_cream", sides=40)
    p.box((-0.075, -0.128, 1.64), (0.075, -0.104, 1.86), "steel_green", bevel=0.004)
    p.box((-0.068, -0.134, 1.65), (0.068, -0.127, 1.85), "sign_face", bevel=0.002)
    # Inspection door in the base and its triangular key.
    p.box((-0.050, -0.146, 0.24), (0.050, -0.118, 0.54), "steel_green", bevel=0.006, segments=3)
    p.cylinder((0.030, -0.146, 0.39), (0.030, -0.152, 0.39), 0.010, "brass", sides=20)
    # Clamp bands with strain insulators for the span wire on both sides.
    for z in (8.05, 8.20):
        p.lathe([(0.074, z - 0.028), (0.084, z - 0.024), (0.084, z + 0.024), (0.074, z + 0.028)], "steel_bare", sides=40)
        for s in (-1, 1):
            p.box((s * 0.098 - 0.018, -0.010, z - 0.022), (s * 0.098 + 0.018, 0.010, z + 0.022), "steel_bare", bevel=0.003)
            p.cylinder((s * 0.100, -0.026, z), (s * 0.100, 0.026, z), 0.006, "steel_bare", sides=6)
    for s in (-1, 1):
        ring = [(s * (0.140 + 0.022 * math.cos(t)), 0.022 * math.sin(t), 8.20) for t in [k * math.pi / 8 for k in range(16)]]
        p.tube(ring, 0.006, "steel_bare", sides=8, closed=True)
        ob = p.lathe([(0.0, 0.0), (0.010, 0.004), (0.024, 0.014), (0.034, 0.024), (0.022, 0.036), (0.022, 0.046), (0.034, 0.056), (0.022, 0.068), (0.022, 0.078), (0.034, 0.088), (0.022, 0.100), (0.010, 0.112), (0.0, 0.114)], "street_porcelain", sides=24, smooth=70)
        put(ob, aim((s * 0.162, 0, 8.20), (s * 0.5, 0, 8.20)))
        p.tube([(s * 0.10, 0.0, 8.05), (s * 0.20, -0.02, 8.09), (s * 0.27, 0.0, 8.19)], 0.004, "steel_bare", sides=8)
    p.tube([(0.0, -0.112, 0.9), (0.0, -0.113, 1.5)], 0.010, "steel_green", sides=10)
    p.tube(flex([(0.11, 0.0, 3.6), (0.098, 0.0, 3.8), (0.094, 0.0, 6.2), (0.082, 0.0, 6.6), (0.082, 0.0, 8.02)]), 0.009, "plastic_black", sides=10)
    for z in (4.2, 5.2, 6.9, 7.6):
        r = 0.090 if z < 6.3 else 0.074
        p.lathe([(r, z - 0.012), (r + 0.006, z - 0.008), (r + 0.006, z + 0.008), (r, z + 0.012)], "steel_bare", sides=32)


@piece("kit.street.lamp_post", replaces="NsLampPost", note="lamp face centre at (0, -90, 587)")
def _(p):
    p.box((-0.12, -0.12, 0.0), (0.12, 0.12, 0.17), "concrete", bevel=0.018, segments=3)
    p.box((-0.105, -0.105, 0.17), (0.105, 0.105, 0.186), "steel_grey", bevel=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.cylinder((sx * 0.082, sy * 0.082, 0.18), (sx * 0.082, sy * 0.082, 0.225), 0.008, "steel_bare", sides=8)
            p.cylinder((sx * 0.082, sy * 0.082, 0.186), (sx * 0.082, sy * 0.082, 0.200), 0.014, "steel_bare", sides=6)
            put(p.extrude([(0.0, 0.0), (0.050, 0.0), (0.0, 0.10)], 0.008, "steel_grey", at=-0.004, bevel=0.0015),
                Matrix.Translation((0, 0, 0.186)) @ Matrix.Rotation(math.atan2(sy, sx), 4, "Z") @ Matrix.Translation((0.066, 0, 0)))
    shaft = p.cylinder((0, 0, 0.18), (0, 0, 5.94), 0.074, "steel_grey", radius_top=0.040, sides=8, bevel=0.007, smooth=20)
    put(shaft, Matrix.Rotation(math.radians(22.5), 4, "Z"))
    p.box((-0.034, -0.075, 0.62), (0.034, -0.056, 0.90), "steel_grey", bevel=0.007, segments=3)
    p.cylinder((0.018, -0.075, 0.76), (0.018, -0.079, 0.76), 0.007, "steel_bare", sides=6)
    p.box((-0.052, -0.078, 1.62), (0.052, -0.063, 1.78), "sign_face", bevel=0.002)
    # Swept arm.
    p.lathe([(0.041, 5.84), (0.050, 5.85), (0.050, 5.97), (0.044, 5.985), (0.0, 6.0)], "steel_grey", sides=32)
    arm = [(0.0, -0.02, 5.885)] + [(0.0, -0.05 - 0.62 * t, 5.885 + 0.055 * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(11)]]
    p.tube(arm, 0.026, "steel_grey", sides=20)
    p.tube([(0.0, -0.04, 5.66), (0.0, -0.20, 5.80), (0.0, -0.40, 5.915)], 0.011, "steel_grey", sides=12)
    p.lathe([(0.060, 5.63), (0.064, 5.635), (0.064, 5.685), (0.060, 5.69)], "steel_grey", sides=32)
    # Die-cast head: rounded in plan, cooling ribs on top, recessed lens below, a small motion-sensor dome.
    def plan(half_w, y0, y1, r):
        out = []
        for cx, cy, a0 in ((half_w - r, y1 - r, 0), (-half_w + r, y1 - r, 90), (-half_w + r, y0 + r, 180), (half_w - r, y0 + r, 270)):
            out += [(cx + r * math.cos(math.radians(a0 + d)), cy + r * math.sin(math.radians(a0 + d))) for d in range(0, 91, 15)]
        return out
    p.extrude(plan(0.150, -1.140, -0.690, 0.060), 0.050, "steel_grey", plane="xy", at=5.885, bevel=0.012)
    p.extrude(plan(0.138, -1.125, -0.705, 0.050), 0.014, "plastic_black", plane="xy", at=5.874, bevel=0.003)
    p.extrude(plan(0.112, -1.085, -0.745, 0.030), 0.012, "lamp_warm", plane="xy", at=5.866, bevel=0.003)
    p.box((-0.045, -0.78, 5.900), (0.045, -0.640, 5.975), "steel_grey", bevel=0.014, segments=3)
    for i in range(9):
        x = -0.104 + i * 0.026
        p.box((x - 0.003, -1.08, 5.930), (x + 0.003, -0.80, 5.956), "steel_grey", bevel=0.002, grain="y")
    p.lathe([(0.030, 5.885), (0.030, 5.868), (0.022, 5.852), (0.0, 5.846)], "plastic_white", sides=24, origin=(0.0, -0.722, 0))


@piece("kit.street.bamboo_post", replaces="NsClubGrounds marker posts")
def _(p):
    """A bamboo marker post bedded in a ring of half bricks, with rope tied near the top."""
    bamboo(p, (0, 0, 0), (0.0, 0.0, 3.0), 0.045, bend=0.018)
    for z, t in ((2.66, 6), (2.40, 4)):
        lashing(p, (0.0, 0.0, z), (0.06, 0.0, 1), 0.050, turns=t, rope=0.0045)
    p.tube(flex([(0.052, 0.0, 2.66), (0.075, -0.02, 2.57), (0.066, -0.03, 2.42), (0.074, -0.028, 2.28)]), 0.0045, "street_jute", sides=8)
    for k in range(6):
        a = k * math.pi / 3 + p.rng.uniform(-0.1, 0.1)
        ob = p.box((0.056, -0.040, -0.002), (0.112, 0.040, 0.046 + p.rng.uniform(0, 0.012)), "brick", bevel=0.007, segments=3, grain="y", jitter=0.004)
        put(ob, Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(p.rng.uniform(-5, 5)), 4, "X"))


# ------------------------------------------------------------ seats and the bus stop
@piece("kit.street.bench_street", replaces="NsBench")
def _(p):
    """Timber slats on three cast-iron end frames. Seat top 47, back top 88, 180 long, 42 deep; the sitter faces -Y."""
    for x in (-0.80, 0.0, 0.80):
        w = 0.040
        leg = lambda pts, a=x: p.extrude(pts, w, "iron_dark", plane="yz", at=a - w / 2, bevel=0.005)
        front, rear = [], []
        for k in range(9):
            t = k / 8
            front.append((-0.205 + 0.045 * math.sin(math.pi * t) * (1 - t) + 0.022 * t, 0.028 + 0.392 * t))
        leg([(a - 0.014 - 0.006 * (1 - i / 8), b) for i, (a, b) in enumerate(front)] + [(a + 0.014 + 0.006 * (1 - i / 8), b) for i, (a, b) in reversed(list(enumerate(front)))])
        for k in range(15):
            t = k / 14
            rear.append((0.172 - 0.055 * math.sin(math.pi * min(1.0, t * 1.9)) + 0.018 * t, 0.028 + 0.842 * t))
        leg([(a - 0.015, b) for a, b in rear] + [(a + 0.015, b) for a, b in reversed(rear)])
        p.box((x - 0.030, -0.212, 0.0), (x + 0.030, -0.150, 0.030), "iron_dark", bevel=0.007, segments=3)
        p.box((x - 0.030, 0.130, 0.0), (x + 0.030, 0.207, 0.030), "iron_dark", bevel=0.007, segments=3)
        p.box((x - 0.019, -0.190, 0.405), (x + 0.019, 0.150, 0.436), "iron_dark", bevel=0.005, grain="y")
        p.tube([(x, -0.165 + 0.29 * t, 0.20 + 0.075 * math.sin(math.pi * t)) for t in [k / 12 for k in range(13)]], 0.010, "iron_dark", sides=10)
        for c in (-0.085, 0.045):
            p.tube([(x, c + 0.042 * math.cos(t), 0.330 + 0.042 * math.sin(t)) for t in [k * math.pi / 10 for k in range(20)]], 0.0075, "iron_dark", sides=8, closed=True)
        if x:
            arm = [(x, 0.140, 0.660), (x, 0.06, 0.672), (x, -0.08, 0.668), (x, -0.160, 0.650), (x, -0.190, 0.615), (x, -0.180, 0.575), (x, -0.176, 0.44)]
            p.tube(arm, 0.013, "iron_dark", sides=12)
    y = -0.206
    for i in range(5):
        d = 0.066
        sag = p.rng.uniform(-0.002, 0.0)
        p.box((-0.90, y, 0.436 + sag), (0.90, y + d, 0.470 + sag), "street_wood_worn", bevel=0.005, segments=3, grain="x")
        for x in (-0.80, 0.0, 0.80):
            p.cylinder((x, y + d / 2, 0.468 + sag), (x, y + d / 2, 0.4715 + sag), 0.008, "steel_bare", sides=14, bevel=0.0012)
        y += d + 0.011
    for i, z in enumerate((0.560, 0.680, 0.800)):
        yb = 0.128 + 0.018 * (z - 0.47) / 0.4 + (0.003 if i == 1 else 0.0)
        p.box((-0.90, yb, z), (0.90, yb + 0.024, z + 0.080), "street_wood_worn", bevel=0.005, segments=3, grain="x", rot=(-3, p.rng.uniform(-0.15, 0.15), 0))
        for x in (-0.80, 0.0, 0.80):
            p.cylinder((x, yb + 0.002, z + 0.04), (x, yb - 0.003, z + 0.04), 0.008, "steel_bare", sides=14, bevel=0.0012)


@piece("kit.street.bus_shelter", replaces="NsBusStop shelter", note="z = 0 is the ROAD datum the emitter uses: seat 52, roof underside 262; the 17 cm footing blocks bury in the 15 cm footpath")
def _(p):
    """Footprint 300 x 160 (front at y -80). Steel frame, glazed back, slatted bench, curved ribbed roof with a blank fascia."""
    posts = [(-1.42, -0.72), (1.42, -0.72), (-1.42, 0.745), (1.42, 0.745)]
    for x, y in posts:
        p.box((x - 0.11, y - 0.055 if y > 0 else y - 0.075, 0.0), (x + 0.075 if x > 0 else x + 0.11, y + 0.055 if y > 0 else y + 0.11, 0.165), "concrete", bevel=0.012, segments=3)
        p.box((x - 0.040, y - 0.040, 0.165), (x + 0.040, y + 0.040, 2.56), "steel_green", bevel=0.008, segments=3, grain="z")
        p.box((x - 0.065, y - 0.050, 0.165), (x + 0.065, y + 0.050, 0.177), "steel_bare", bevel=0.003)
        for s in (-1, 1):
            p.cylinder((x + s * 0.053, y, 0.175), (x + s * 0.053, y, 0.196), 0.008, "steel_bare", sides=6)
    # Side beams with curved knee braces, front and rear beams.
    for x in (-1.42, 1.42):
        p.box((x - 0.030, -0.95, 2.560), (x + 0.030, 0.785, 2.620), "steel_green", bevel=0.005, grain="y")
        for y, s in ((-0.68, 1), (0.705, -1)):
            p.tube([(x, y + s * 0.34 * (1 - math.cos(t)), 2.22 + 0.34 * math.sin(t)) for t in [k * math.pi / 20 for k in range(11)]], 0.013, "steel_green", sides=10)
    for y in (-0.72, 0.745):
        p.box((-1.39, y - 0.025, 2.565), (1.39, y + 0.025, 2.618), "steel_green", bevel=0.004, grain="x")
        for x, s in ((-1.38, 1), (1.38, -1)):
            p.tube([(x + s * 0.34 * (1 - math.cos(t)), y, 2.225 + 0.34 * math.sin(t)) for t in [k * math.pi / 20 for k in range(11)]], 0.013, "steel_green", sides=10)
    settle(p)
    # Roof: purlins, ribbed sheet, folded edge trim and a gutter at the back.
    for y in (-0.86, -0.30, 0.22, 0.70):
        p.box((-1.56, y - 0.02, 2.620), (1.56, y + 0.02, 2.650), "steel_green", bevel=0.003, grain="x")
    corrugated(p, -1.585, 1.585, -0.985, 0.785, lambda x, y: 2.672 - 0.012 * (y + 1.0) / 1.8, "street_galvanised", pitch=0.105, amp=0.011, rows=2)
    for x in (-1.60, 1.585):
        p.box((x, -0.99, 2.622), (x + 0.015, 0.80, 2.700), "steel_green", bevel=0.003, grain="y")
    p.extrude([(0.770, 2.632), (0.800, 2.632), (0.800, 2.700), (0.793, 2.700), (0.793, 2.640), (0.777, 2.640), (0.777, 2.660), (0.770, 2.660)], 3.17, "steel_green", plane="yz", at=-1.585, bevel=0.001)
    p.box((-1.585, -1.000, 2.622), (1.585, -0.986, 2.700), "steel_green", bevel=0.003, grain="x")
    # Blank fascia board for the typeset stop name, held by hangers.
    rect_tube_frame(p, -1.22, 1.22, 2.300, 2.612, -1.000, -0.962, 0.024, "steel_green")
    p.box((-1.198, -0.990, 2.322), (1.198, -0.972, 2.590), "sign_face", bevel=0.001)
    for x in (-0.85, 0.85):
        p.box((x - 0.018, -0.962, 2.33), (x + 0.018, -0.950, 2.66), "steel_green", bevel=0.002)
    # Back wall: three glazed bays in a steel frame over a low solid panel.
    y0, y1 = 0.722, 0.768
    for x in (-0.47, 0.47):
        p.box((x - 0.022, y0, 0.165), (x + 0.022, y1, 2.565), "steel_green", bevel=0.004, grain="z")
    for z in (0.30, 0.62, 2.42):
        for a, b in ((-1.38, -0.492), (-0.448, 0.448), (0.492, 1.38)):
            p.box((a, y0 + 0.002, z), (b, y1 - 0.002, z + 0.040), "steel_green", bevel=0.004, grain="x")
    for a, b in ((-1.38, -0.492), (-0.448, 0.448), (0.492, 1.38)):
        p.box((a, 0.741, 0.335), (b, 0.747, 0.625), "steel_green", bevel=0.0)
        p.box((a - 0.004, 0.742, 0.655), (b + 0.004, 0.748, 2.425), "street_clear_glass", bevel=0.0)
        for lo, hi in ((a, a + 0.010), (b - 0.010, b)):
            p.box((lo, 0.734, 0.662), (hi, 0.756, 2.418), "rubber", bevel=0.002, segments=1, grain="z")
    settle(p)
    # A framed blank panel for the route map inside the left bay.
    rect_tube_frame(p, -1.22, -0.66, 1.05, 1.90, 0.712, 0.734, 0.020, "steel_bare", bevel=0.003)
    p.box((-1.205, 0.720, 1.065), (-0.675, 0.732, 1.885), "sign_face", bevel=0.0)
    # Bench: seat top at 52, y 20 to 66.
    for x in (-1.10, 0.0, 1.10):
        p.box((x - 0.045, 0.24, 0.0), (x + 0.045, 0.62, 0.160), "concrete", bevel=0.010, segments=3)
        p.box((x - 0.020, 0.405, 0.160), (x + 0.020, 0.455, 0.462), "steel_green", bevel=0.005, grain="z")
        p.extrude([(0.215, 0.478), (0.645, 0.478), (0.645, 0.462), (0.46, 0.420), (0.40, 0.420), (0.215, 0.462)], 0.036, "steel_green", plane="yz", at=x - 0.018, bevel=0.004)
    for i in range(7):
        y = 0.202 + i * 0.066
        p.box((-1.20, y, 0.478), (1.20, y + 0.056, 0.520), "street_wood_worn", bevel=0.006, segments=3, grain="x")
        for x in (-1.10, 0.0, 1.10):
            p.cylinder((x, y + 0.028, 0.519), (x, y + 0.028, 0.5215), 0.007, "steel_bare", sides=12, bevel=0.0008)
    for x in (-0.40, 0.40):
        p.tube([(x, 0.24, 0.505), (x, 0.24, 0.66), (x, 0.27, 0.69), (x, 0.58, 0.69), (x, 0.61, 0.66), (x, 0.61, 0.505)], 0.012, "steel_bare", sides=12)
    # A slim tube light under the roof.
    p.box((-0.62, -0.035, 2.585), (0.62, 0.035, 2.618), "steel_cream", bevel=0.004, grain="x")
    p.cylinder((-0.58, 0.0, 2.572), (0.58, 0.0, 2.572), 0.013, "lamp_cool", sides=16)
    for x in (-0.595, 0.595):
        p.box((x - 0.016, -0.018, 2.555), (x + 0.016, 0.018, 2.590), "plastic_white", bevel=0.003)
    p.tube([(0.62, 0.0, 2.60), (1.38, 0.02, 2.612), (1.38, 0.70, 2.60), (1.372, 0.71, 2.40), (1.372, 0.712, 0.17)], 0.006, "plastic_black", sides=8)


@piece("kit.street.route_post", replaces="NsBusStop route board", note="pivot at the post; panel z 200 to 300 spans x -10 to +150, blank on both faces")
def _(p):
    p.box((-0.10, -0.10, 0.0), (0.10, 0.10, 0.030), "concrete", bevel=0.010, segments=3)
    p.cylinder((0, 0, 0.02), (0, 0, 2.985), 0.034, "steel_grey", sides=32, bevel=0.004)
    p.lathe([(0.036, 2.980), (0.040, 2.985), (0.040, 2.993), (0.028, 3.000), (0.0, 3.000)], "steel_grey", sides=32)
    p.lathe([(0.036, 0.028), (0.062, 0.030), (0.060, 0.048), (0.046, 0.058), (0.040, 0.080), (0.034, 0.090)], "steel_grey", sides=32)
    x0, x1, z0, z1 = -0.100, 1.500, 2.000, 2.990
    p.box((0.040, -0.013, 2.022), (1.478, 0.013, 2.968), "steel_grey", bevel=0.0)
    for s in (-1, 1):
        lo, hi = sorted((s * 0.0132, s * 0.0175))
        p.box((0.075, lo, 2.040), (1.462, hi, 2.950), "sign_face", bevel=0.001)
        lo, hi = sorted((s * 0.036, s * 0.040))
        p.box((-0.080, lo, 2.040), (0.056, hi, 2.950), "street_sign_blue", bevel=0.0015)
    rect_tube_frame(p, x0, x1, z0, z1, -0.024, 0.024, 0.030, "street_sign_blue", bevel=0.008)
    p.box((0.044, -0.022, 2.03), (0.070, 0.022, 2.96), "street_sign_blue", bevel=0.005, grain="z")
    for z in (2.12, 2.50, 2.87):
        p.lathe([(0.034, z - 0.022), (0.0425, z - 0.019), (0.0425, z + 0.019), (0.034, z + 0.022)], "steel_bare", sides=32)
    p.tube([(0.03, 0.0, 1.62), (0.42, 0.0, 1.985)], 0.012, "steel_grey", sides=12)
    p.lathe([(0.034, 1.58), (0.041, 1.584), (0.041, 1.636), (0.034, 1.64)], "steel_bare", sides=32)
    # Timetable holder at reading height, blank.
    p.box((-0.110, -0.052, 1.20), (0.110, -0.036, 1.52), "steel_bare", bevel=0.005)
    p.box((-0.097, -0.0555, 1.213), (0.097, -0.051, 1.507), "sign_face", bevel=0.001)
    for z in (1.27, 1.45):
        p.lathe([(0.034, z - 0.010), (0.039, z - 0.008), (0.039, z + 0.008), (0.034, z + 0.010)], "steel_bare", sides=32)


@piece("kit.street.notice_board", replaces="NsNoticeBoard", note="board 110 to 210; blank papers")
def _(p):
    for x in (-0.72, 0.72):
        p.box((x - 0.045, -0.030, 0.0), (x + 0.045, 0.050, 2.14), "wood_dark", bevel=0.006, segments=3, grain="z")
        p.box((x - 0.050, -0.040, 0.0), (x + 0.050, 0.058, 0.12), "iron_dark", bevel=0.004)
        for z in (1.18, 2.02):
            bolt(p, (x, 0.050, z), "y", r=0.011)
    for i in range(6):
        z = 1.100 + i * 0.1667
        p.box((-0.800, -0.036, z + 0.001), (0.800, -0.016, z + 0.1657), "street_wood_worn", bevel=0.0025, grain="x")
    p.box((-0.830, -0.058, 1.060), (0.830, -0.012, 1.100), "wood_dark", bevel=0.006, segments=3, grain="x")
    p.box((-0.830, -0.058, 2.100), (0.830, -0.012, 2.140), "wood_dark", bevel=0.006, segments=3, grain="x")
    for x in (-0.830, 0.792):
        p.box((x, -0.056, 1.100), (x + 0.038, -0.014, 2.100), "wood_dark", bevel=0.005, segments=3, grain="z")
    # Blank sheets, curling away from the pins at the free corners.
    sheets = [(-0.74, 1.62, 0.30, 0.42, "street_paper_white", 1.5), (-0.40, 1.66, 0.21, 0.297, "street_paper_yellow", -3), (-0.14, 1.60, 0.297, 0.42, "street_paper_white", 0.8),
              (0.21, 1.72, 0.21, 0.297, "street_paper_pink", 2.4), (0.47, 1.58, 0.27, 0.40, "street_paper_white", -1.6), (-0.68, 1.18, 0.21, 0.297, "street_paper_white", -2),
              (-0.42, 1.14, 0.35, 0.42, "street_paper_yellow", 1), (0.02, 1.22, 0.21, 0.297, "street_paper_white", 3.5), (0.27, 1.13, 0.21, 0.297, "street_paper_white", -1), (0.52, 1.19, 0.20, 0.26, "street_paper_pink", -3)]
    for x, z, w, h, mat, tilt in sheets:
        c1, c2 = p.rng.uniform(0.006, 0.030), p.rng.uniform(0.004, 0.024)
        r = math.radians(tilt)
        def at(u, v, x=x, z=z, w=w, h=h, c1=c1, c2=c2, r=r):
            a, b = (u - 0.5) * w, -v * h
            lift = c1 * max(0.0, v - 0.45) ** 2 * 3.3 * u + c2 * max(0.0, v - 0.5) ** 2 * 4 * (1 - u)
            return (x + w / 2 + a * math.cos(r) - b * math.sin(r), -0.0385 - lift - 0.0015 * math.sin(u * 5), z + h + a * math.sin(r) + b * math.cos(r))
        p.sheet(at, 8, 10, mat, (w, h), thickness=0.0006)
        for u in (0.06, 0.94):
            q = at(u, 0.05)
            p.lathe([(0.0055, 0.0), (0.0060, 0.0015), (0.004, 0.003), (0.0, 0.0035)], "brass", sides=12)
            put(p.objects[-1], Matrix.Translation(Vector(q)) @ Matrix.Rotation(math.radians(90), 4, "X"))


# The other files import the helpers above, so they load last.
import kit_street_b  # noqa: E402,F401  stalls, carts, sacks, jars
import kit_street_c  # noqa: E402,F401  cloth lines, bicycle, small props
import kit_street_d  # noqa: E402,F401  kerbs, drains, walls, barricades
