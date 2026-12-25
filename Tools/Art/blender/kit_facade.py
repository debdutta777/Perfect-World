"""Facade family, part A: shared helpers, roller shutters, house doors, door leaves and barred or far windows.

Part B (kit_facade_b.py) holds mouldings, pipes, meters, roof pieces, signs and awnings; it is imported at the end, so
`--modules kit_facade` builds the whole family.
Wall pieces: pivot bottom centre, y = 0 is the outer wall plane, everything projects to -Y. z = 0 is the footpath or floor."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from pwkit import piece


# ------------------------------------------------------------ helpers
def loft(p, profile, stations, mat, disp=None, smooth=40, bevel=0.0, axis="x", uv_at=None):
    """Sweeps a closed (a, b) outline along x (outline is y, z) or z (outline is x, y). Grain runs along the sweep, UVs in metres.
    disp(s, a, b, k) -> (ds, da, db) moves a point: dents, wear and sag that a plain extrusion cannot have."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    n = len(profile)
    off, along = uv_at if uv_at else (p.rng.random(), p.rng.random())
    run = [off]
    for i in range(n):
        a, b = profile[i], profile[(i + 1) % n]
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    put = (lambda s, a, b: (s, a, b)) if axis == "x" else (lambda s, a, b: (a, b, s))
    rings = []
    for s in stations:
        ring = []
        for k, (a, b) in enumerate(profile):
            ds, da, db = disp(s, a, b, k) if disp else (0, 0, 0)
            ring.append(bm.verts.new(put(s + ds, a + da, b + db)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        q, r = stations[j] + along, stations[j + 1] + along
        for i in range(n):
            k = (i + 1) % n
            f = bm.faces.new((rings[j][i], rings[j][k], rings[j + 1][k], rings[j + 1][i]))
            for loop, uv in zip(f.loops, ((run[i], q), (run[i + 1], q), (run[i + 1], r), (run[i], r))):
                loop[layer].uv = uv
    for ring in (rings[0], rings[-1]):
        f = bm.faces.new(ring)
        for loop, (a, b) in zip(f.loops, profile):
            loop[layer].uv = (a, b)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    ob = p._add(bm, mat, bevel, 2, smooth, None, None, None, 0.0)
    me, volume = ob.data, 0.0
    for poly in me.polygons:                  # thin channels can fool the outward test, so check the enclosed volume
        vs = [me.vertices[i].co for i in poly.vertices]
        volume += sum(vs[0].dot(vs[i].cross(vs[i + 1])) for i in range(1, len(vs) - 1))
    if volume < 0:
        me.flip_normals()
        p._shade(ob, smooth)
    return ob


def frame(p, outer, opening, at, depth, mat, plane="xz", bevel=0.003, grain="z"):
    """A flat member with one rectangular opening (a0, b0, a1, b1), made of clean quads. An opening that reaches the edge is a notch."""
    lift = {"xz": lambda a, b, d: (a, d, b), "xy": lambda a, b, d: (a, b, d), "yz": lambda a, b, d: (d, a, b)}[plane]
    cols, rows = sorted({outer[0], opening[0], opening[2], outer[2]}), sorted({outer[1], opening[1], opening[3], outer[3]})
    bm = bmesh.new()
    grid = {}

    def vert(i, j):
        if (i, j) not in grid:
            grid[i, j] = bm.verts.new(lift(cols[i], rows[j], at))
        return grid[i, j]
    for i in range(len(cols) - 1):
        for j in range(len(rows) - 1):
            if opening[0] <= cols[i] < opening[2] and opening[1] <= rows[j] < opening[3]:
                continue
            bm.faces.new([vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)])
    grown = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    bmesh.ops.translate(bm, vec=Vector(lift(0, 0, depth)), verts=[g for g in grown["geom"] if isinstance(g, bmesh.types.BMVert)])
    return p._add(bm, mat, bevel, 2, 40, "box", grain, None, 0.0)


def spread(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


def bent(points, r, steps=5):
    """Rounds the corners of a polyline, as a pipe bender would."""
    pts = [Vector(q) for q in points]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = (a - b), (c - b)
        d = min(r, u.length * 0.49, v.length * 0.49)
        s, e = b + u.normalized() * d, b + v.normalized() * d
        for i in range(steps + 1):
            t = i / steps
            out.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t ** 2)
    out.append(pts[-1])
    return [tuple(q) for q in out]


def bolt(p, at, r=0.008, h=0.006, mat="iron_dark", axis=(0, -1, 0), sides=6):
    a = Vector(at)
    return p.cylinder(a, a + Vector(axis) * h, r, mat, sides=sides, bevel=0.0012)


def ring(p, centre, r, wire, mat, normal="y", squash=1.0, n=18, sides=8):
    """A closed hoop in the plane across `normal`."""
    pts = []
    for i in range(n):
        a, b = r * math.cos(2 * math.pi * i / n), r * squash * math.sin(2 * math.pi * i / n)
        d = {"y": (a, 0, b), "x": (0, a, b), "z": (a, b, 0)}[normal]
        pts.append((centre[0] + d[0], centre[1] + d[1], centre[2] + d[2]))
    return p.tube(pts, wire, mat, sides=sides, closed=True)


def padlock(p, x, y, z, scale=1.0, body="brass"):
    """Body hangs from z; the shackle passes through whatever is at (x, y, z)."""
    w, h = 0.021 * scale, 0.040 * scale
    p.box((x - w, y - 0.009, z - 0.022 - h), (x + w, y + 0.009, z - 0.022), body, bevel=0.004, segments=3)
    r = 0.013 * scale
    pts = [(x - r, y, z - 0.024)] + [(x + r * math.cos(a), y, z - 0.004 + r * math.sin(a)) for a in [math.pi * (1 - i / 8) for i in range(9)]] + [(x + r, y, z - 0.024)]
    p.tube(pts, 0.0032 * scale, "steel_bare", sides=8)
    p.cylinder((x, y - 0.009, z - 0.022 - h * 0.62), (x, y - 0.011, z - 0.022 - h * 0.62), 0.005 * scale, "iron_dark", sides=12, bevel=0.0005)


# ------------------------------------------------------------ roller shutters
def shutter(p, width, paint, trim, opens=0.0, dent=(0.3, 0.5)):
    """Curtain of curved laths at a 7.5 cm pitch in folded guides, under a sheet drum box. `opens` is the curtain's lower edge."""
    half, top, box = width / 2, 2.35, 2.09
    yc = -0.050                                    # the plane the laths hang in
    gx = half - 0.060                              # inner lip of the guide
    # The curtain leans a little and carries shallow dents: one from years of knocks, the rest from the roller.
    lean, phase = p.rng.uniform(-0.0025, 0.0025), p.rng.random() * 20

    def dents(x, y, z, _k):
        fade = max(0.0, 1 - (abs(x) / gx) ** 6)
        kick = 0.013 * math.exp(-((x - dent[0]) / 0.17) ** 2 - ((z - dent[1]) / 0.13) ** 2) + 0.007 * math.exp(-((x + 0.55) / 0.12) ** 2 - ((z - 0.22) / 0.07) ** 2)
        return 0, fade * (kick * (0 if opens else 1) + 0.0050 * noise.noise((x * 1.7 + phase, z * 1.3, 0))), lean * x / gx

    lath = [(0.0010, 0.000), (-0.0050, 0.001), (-0.0066, 0.005), (-0.0050, 0.0095), (-0.0005, 0.0125), (-0.0045, 0.019), (-0.0095, 0.029), (-0.0118, 0.041), (-0.0100, 0.053),
            (-0.0055, 0.064), (0.0000, 0.0715), (0.0030, 0.0740), (0.0045, 0.0700), (0.0010, 0.062), (-0.0055, 0.050), (-0.0072, 0.040), (-0.0050, 0.029), (0.0030, 0.0125), (0.0040, 0.004)]
    pitch = 0.075
    first = opens + 0.055
    count = math.ceil((box + 0.02 - first) / pitch)
    for i in range(count):
        z = first + i * pitch
        slip, seat, roll = p.rng.uniform(-0.004, 0.004), p.rng.uniform(-0.0012, 0.0012), p.rng.uniform(-0.030, 0.030)
        loft(p, [(yc + a + seat + roll * (b - 0.037), z + b) for a, b in lath], [s + slip for s in spread(-gx - 0.022, gx + 0.022, 14)], paint, disp=dents, smooth=38, uv_at=(z, phase))   # rust and paint run on across the laths
    # Bottom rail: a flat bar with a folded foot and a rubber strip.
    tilt = lambda x, y, z, k: (0, 0, lean * x / gx)
    loft(p, [(yc + 0.006, opens + 0.008), (yc - 0.030, opens + 0.008), (yc - 0.030, opens + 0.013), (yc - 0.012, opens + 0.014), (yc - 0.012, opens + 0.060), (yc + 0.006, opens + 0.060)],
         [-gx - 0.018, 0, gx + 0.018], trim, disp=tilt, bevel=0.0015)
    p.box((-gx - 0.010, yc - 0.024, opens), (gx + 0.010, yc + 0.002, opens + 0.010), "rubber", bevel=0.002)
    # Guides: folded channels with fixing lugs.
    for s in (-1, 1):
        o = [(half, 0.0), (half, -0.078), (gx, -0.078), (gx, -0.072), (half - 0.006, -0.072), (half - 0.006, -0.028), (gx, -0.028), (gx, 0.0)]
        o = [(s * a, b) for a, b in o]
        loft(p, o, [0.0, 1.2, box + 0.01], trim, axis="z", bevel=0.0018)
        for z in (0.32, 1.05, 1.80):
            bolt(p, (s * (half - 0.030), -0.078, z + p.rng.uniform(-0.01, 0.01)), 0.0085, 0.006, "steel_bare")
        # Floor staple and side bolt.
        p.box((s * (gx - 0.070) - 0.045, yc - 0.024, 0.076 + opens), (s * (gx - 0.070) + 0.045, yc - 0.016, 0.112 + opens), "steel_bare", bevel=0.002)
        p.cylinder((s * (gx - 0.135), yc - 0.030, 0.094 + opens), (s * (gx + 0.004), yc - 0.030, 0.094 + opens), 0.0065, "steel_bare", sides=12)
        for dx in (-0.032, 0.032):
            p.box((s * (gx - 0.070) + dx - 0.007, yc - 0.041, 0.080 + opens), (s * (gx - 0.070) + dx + 0.007, yc - 0.020, 0.108 + opens), "steel_bare", bevel=0.003)
        p.tube(bent([(s * (gx - 0.105), yc - 0.030, 0.094 + opens), (s * (gx - 0.105), yc - 0.055, 0.094 + opens), (s * (gx - 0.105), yc - 0.058, 0.070 + opens)], 0.008), 0.0042, "steel_bare", sides=8)
        if not opens:
            padlock(p, s * (gx - 0.105), yc - 0.047, 0.081, 1.0)
    # Drum box: pressed sheet with a rounded nose and a swage, two lengths lapped off-centre, end plates.
    def box_profile(grow):
        f, b0, b1 = -0.112 - grow, box - grow, top - 0.004 + grow
        return [(0.0, b0), (f + 0.030, b0), (f + 0.012, b0 + 0.006), (f, b0 + 0.024), (f, b0 + 0.095), (f + 0.006, b0 + 0.101), (f + 0.006, b0 + 0.121), (f, b0 + 0.127), (f, b1 - 0.024), (f + 0.010, b1 - 0.006), (f + 0.026, b1), (0.0, b1)]
    bulge = lambda x, y, z, k: (0, -0.0025 * math.cos(x * 5) if 3 <= k <= 8 else 0, 0)
    lap = 0.18 * half
    loft(p, box_profile(0.0), spread(-half + 0.004, lap, 8), trim, disp=bulge, smooth=35)
    loft(p, box_profile(0.0022), spread(lap - 0.045, half - 0.004, 6), trim, disp=bulge, smooth=35)
    for s in (-1, 1):
        a, b = sorted((s * half, s * (half - 0.008)))
        p.box((a, -0.120, box - 0.010), (b, 0.0, top), trim, bevel=0.003)
        for z in (box + 0.06, top - 0.05):
            bolt(p, (s * (half - 0.030), -0.1145, z), 0.007, 0.005, "steel_bare")
    for z in (box + 0.050, box + 0.165, box + 0.225):
        p.cylinder((lap - 0.022, -0.113, z), (lap - 0.022, -0.1195, z), 0.0045, "steel_bare", sides=12, bevel=0.0015)
    # Lock plate at hand height, a pull handle and the hasp.
    z = opens + 0.42
    p.box((-0.10, yc - 0.017, z - 0.075), (0.10, yc - 0.011, z + 0.075), trim, bevel=0.002)
    for dx, dz in ((-0.085, -0.06), (0.085, -0.06), (-0.085, 0.06), (0.085, 0.06)):
        p.cylinder((dx, yc - 0.016, z + dz), (dx, yc - 0.0205, z + dz), 0.005, "steel_bare", sides=12, bevel=0.0015)
    p.box((-0.052, yc - 0.024, z - 0.018), (0.052, yc - 0.0165, z + 0.018), "steel_bare", bevel=0.002)
    p.tube(bent([(0.030, yc - 0.020, z), (0.030, yc - 0.046, z), (0.030, yc - 0.046, z + 0.024), (0.030, yc - 0.020, z + 0.024)], 0.008), 0.0040, "steel_bare", sides=8)
    if not opens:
        padlock(p, 0.030, yc - 0.036, z + 0.006, 1.25)
    for dx in (-0.36, 0.36):
        p.tube(bent([(dx - 0.055, yc - 0.008, opens + 0.128), (dx - 0.055, yc - 0.046, opens + 0.128), (dx + 0.055, yc - 0.046, opens + 0.128), (dx + 0.055, yc - 0.008, opens + 0.128)], 0.015), 0.0055, "steel_bare", sides=10)


@piece("kit.facade.shutter_closed_a", replaces="NsGroundShutterShop, AddShutterBay")
def _(p):
    shutter(p, 2.60, "facade_steel_blue", "steel_grey", dent=(0.42, 0.55))


@piece("kit.facade.shutter_closed_b", replaces="NsGroundShutterShop, AddShutterBay")
def _(p):
    shutter(p, 2.20, "facade_steel_red", "steel_grey", dent=(-0.38, 0.75))


@piece("kit.facade.shutter_half_open", replaces="AddShutterBay")
def _(p):
    shutter(p, 2.60, "steel_green", "steel_grey", opens=1.30)


# ------------------------------------------------------------ joinery
def fielded(p, x0, x1, z0, z1, y_mid, edge, face, margin, mat):
    """A raised-and-fielded panel, the same on both sides."""
    bm = bmesh.new()
    rows = []
    low = face - 0.0040                      # the field stands on a small square step, which is what catches the light
    for y, m in ((y_mid - face, margin + 0.0008), (y_mid - low, margin), (y_mid - edge, 0.0), (y_mid + edge, 0.0), (y_mid + low, margin), (y_mid + face, margin + 0.0008)):
        rows.append([bm.verts.new(c) for c in ((x0 + m, y, z0 + m), (x1 - m, y, z0 + m), (x1 - m, y, z1 - m), (x0 + m, y, z1 - m))])
    bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    return p._add(bm, mat, 0.0010, 1, 9, "box", "z", None, 0.0)


def panelled_leaf(p, x0, x1, z0, z1, y, thick, mat, rails, stile=0.095, columns=1, bead=0.008):
    """Stiles, rails and fielded panels. `rails` lists (bottom, top) of the intermediate rails as heights above z0."""
    t = thick / 2
    p.box((x0, y - t, z0), (x0 + stile, y + t, z1), mat, bevel=0.0025, grain="z")
    p.box((x1 - stile, y - t, z0), (x1, y + t, z1), mat, bevel=0.0025, grain="z")
    bands = [(0.0, 0.20), *rails, (z1 - z0 - 0.11, z1 - z0)]
    for lo, hi in bands:
        p.box((x0 + stile, y - t + 0.0008, z0 + lo), (x1 - stile, y + t - 0.0008, z0 + hi), mat, bevel=0.0025, grain="x")
    mullion = 0.075
    for (_, lo), (hi, _) in zip(bands, bands[1:]):
        lo, hi = z0 + lo, z0 + hi
        cw = (x1 - x0 - 2 * stile - mullion * (columns - 1)) / columns
        for c in range(columns):
            a = x0 + stile + c * (cw + mullion)
            b = a + cw
            if c:
                p.box((a - mullion, y - t + 0.0014, lo), (a, y + t - 0.0014, hi), mat, bevel=0.0025, grain="z")
            fielded(p, a - 0.004, b + 0.004, lo - 0.004, hi + 0.004, y, 0.0045, t * 0.86, min(0.050, cw * 0.22), mat)
            for s in (-1, 1):       # a planted bead closes the joint between panel and frame, on both faces
                ya, yb = sorted((y + s * 0.005, y + s * (t - 0.004)))
                for q in (((a, ya, lo), (a + bead, yb, hi)), ((b - bead, ya, lo), (b, yb, hi)), ((a + bead, ya, lo), (b - bead, yb, lo + bead)), ((a + bead, ya, hi - bead), (b - bead, yb, hi))):
                    p.box(*q, mat, bevel=0.003, segments=2)


def ring_pull(p, x, y, z, r=0.042):
    p.lathe([(0.0, 0.0), (0.034, 0.0), (0.034, 0.003), (0.027, 0.006), (0.013, 0.008), (0.011, 0.016), (0.0, 0.019)], "iron_dark", sides=24)
    p.objects[-1].data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    ring(p, (x, y - 0.013, z - r * 0.92), r, 0.0048, "iron_dark", n=24)


def chain(p, x, y, z, links, mat="iron_dark"):
    for i in range(links):
        ring(p, (x, y, z - i * 0.026), 0.0085, 0.0024, mat, normal="y" if i % 2 else "x", squash=2.0, n=12, sides=6)


def fanlight(p, half, z0, z1, wood):
    """A glazed light over the door, with glazing bars that spread like a fan."""
    y0, s = -0.060, 0.030
    frame(p, (-half, z0, half, z1), (-half + 0.05, z0 + 0.004, half - 0.05, z1 - s), y0, -y0 - 0.001, wood)
    p.box((-half + 0.04, -0.030, z0 + 0.002), (half - 0.04, -0.026, z1 - 0.02), "glass_window", bevel=0.0)
    w, h, base = half - 0.052, z1 - s - z0 - 0.006, z0 + 0.006
    for i in range(1, 8):
        a = math.pi * i / 8
        c, sn = math.cos(a), math.sin(a)
        k = min(w / max(abs(c), 1e-3), h / sn)
        r0 = 0.045
        p.tube([(r0 * c, -0.036, base + r0 * sn), (k * c, -0.036, base + k * sn)], 0.0050, wood, sides=8)
    p.tube([(0.048 * math.cos(math.pi * i / 12), -0.038, base + 0.048 * math.sin(math.pi * i / 12)) for i in range(13)], 0.0062, wood, sides=8)


def door_case(p, clear, h, jamb, head, light_top, wood, step_w=1.24):
    """Plaster margin, rebated frame with fanlight, saddle, and the red-oxide step (top flush with the floor, 5 mm lip)."""
    half, out = clear / 2, clear / 2 + jamb
    margin = min(0.062, step_w / 2 - out)
    for s in (-1, 1):
        a, b = sorted((s * out, s * (out + margin)))
        p.box((a, -0.034, 0.005), (b, 0.0, light_top + 0.001), "trim_light", bevel=0.006, segments=3, grain="z")
        a, b = sorted((s * half, s * out))
        p.box((a, -0.076, 0.005), (b, -0.0006, h + head), wood, bevel=0.004, segments=3, grain="z")
        a, b = sorted((s * (half - 0.012), s * (half + 0.01)))       # the stop the leaf closes against
        p.box((a, -0.018, 0.006), (b, -0.001, h), wood, bevel=0.002, grain="z")
    p.box((-out - margin, -0.0375, light_top), (out + margin, 0.0, light_top + 0.058), "trim_light", bevel=0.006, segments=3, grain="x")
    p.box((-half + 0.002, -0.0755, h), (half - 0.002, 0.0, h + head), wood, bevel=0.004, segments=3, grain="x")
    fanlight(p, out - 0.004, h + head + 0.001, light_top, wood)
    p.box((-half, -0.072, 0.003), (half, -0.002, 0.014), wood, bevel=0.004, grain="x")
    w = step_w / 2
    p.box((-w + 0.012, -0.408, -0.14), (w - 0.012, 0.0, -0.020), "concrete", bevel=0.008, segments=3, grain="x")
    p.box((-w, -0.42, -0.022), (w, 0.0, 0.005), "floor_oxide", bevel=0.009, segments=3, grain="x")


def name_plate(p, x, y, z, w=0.20, h=0.075):
    p.box((x - w / 2, y - 0.004, z - h / 2), (x + w / 2, y, z + h / 2), "brass", bevel=0.0015)
    p.box((x - w / 2 + 0.007, y - 0.0055, z - h / 2 + 0.007), (x + w / 2 - 0.007, y - 0.003, z + h / 2 - 0.007), "sign_face", bevel=0.0007)
    for s in (-1, 1):
        p.cylinder((x + s * (w / 2 - 0.013), y - 0.005, z), (x + s * (w / 2 - 0.013), y - 0.0075, z), 0.0032, "iron_dark", sides=12, bevel=0.0008)


@piece("kit.facade.house_door_double", replaces="NsGroundHouse door and step")
def _(p):
    door_case(p, 0.96, 2.13, 0.070, 0.10, 2.365, "wood_dark")
    y, t = -0.040, 0.036
    rails = [(0.78, 0.90), (1.42, 1.51)]
    # Two leaves; the right one closed a few millimetres prouder than the left, as old leaves do.
    panelled_leaf(p, -0.4765, -0.0015, 0.018, 2.126, y, t, "teak", rails, stile=0.080)
    panelled_leaf(p, 0.0015, 0.4765, 0.018, 2.124, y - 0.0025, t, "teak", rails, stile=0.080)
    f = y - t / 2 - 0.0025
    p.box((-0.021, f - 0.012, 0.020), (0.021, f + 0.001, 2.121), "teak", bevel=0.005, segments=3, grain="z")   # cover strip on the meeting
    for x in (-0.053, 0.053):
        ring_pull(p, x, f + (0.002 if x < 0 else 0), 1.045)
    # Hasp, staple and lock.
    z = 1.245
    p.box((-0.115, f - 0.016, z - 0.017), (0.056, f - 0.012, z + 0.017), "iron_dark", bevel=0.0018)
    p.box((-0.108, f - 0.013, z - 0.024), (-0.070, f + 0.002, z + 0.024), "iron_dark", bevel=0.002)
    p.cylinder((-0.067, f - 0.0165, z - 0.022), (-0.067, f - 0.0165, z + 0.022), 0.0052, "iron_dark", sides=12)
    p.tube(bent([(0.038, f - 0.002, z - 0.012), (0.038, f - 0.032, z - 0.012), (0.038, f - 0.032, z + 0.012), (0.038, f - 0.002, z + 0.012)], 0.007), 0.0036, "iron_dark", sides=8)
    padlock(p, 0.038, f - 0.026, z - 0.004, 1.15)
    # The chain latch (shikol) hangs from the head of the left leaf beside its staple.
    p.box((-0.150, f - 0.004, 1.985), (-0.118, f + 0.003, 2.050), "iron_dark", bevel=0.0015)
    ring(p, (-0.134, f - 0.007, 2.018), 0.010, 0.0030, "iron_dark", normal="x", n=12)
    chain(p, -0.134, f - 0.010, 1.992, 7)
    ring(p, (-0.134, f - 0.010, 1.795), 0.017, 0.0035, "iron_dark", normal="y", n=14)
    p.tube(bent([(-0.148, -0.076, 2.185), (-0.148, -0.092, 2.185), (-0.120, -0.092, 2.185), (-0.120, -0.076, 2.185)], 0.006), 0.0036, "iron_dark", sides=8)
    name_plate(p, 0.245, f + 0.001, 1.465)
    for s in (-1, 1):
        for z in (0.26, 1.08, 1.90):
            p.cylinder((s * 0.478, y - t / 2 - 0.0035, z - 0.05), (s * 0.478, y - t / 2 - 0.0035, z + 0.05), 0.0065, "iron_dark", sides=12)


@piece("kit.facade.house_door_single", replaces="AddResidence door and threshold")
def _(p):
    door_case(p, 0.90, 2.10, 0.070, 0.07, 2.315, "paint_frame", step_w=1.24)
    y, t = -0.040, 0.038
    panelled_leaf(p, -0.447, 0.447, 0.018, 2.096, y, t, "paint_shutter", [(0.80, 0.94), (1.50, 1.60)], stile=0.100, columns=2)
    f = y - t / 2
    # Rim-lock plate with a pull, a peephole-high name plate, a letter slot and a tower bolt.
    p.box((0.352, f - 0.004, 0.955), (0.392, f + 0.001, 1.150), "brass", bevel=0.0018)
    p.tube(bent([(0.372, f - 0.002, 0.985), (0.372, f - 0.050, 0.985), (0.372, f - 0.050, 1.095), (0.372, f - 0.002, 1.095)], 0.016), 0.0075, "brass", sides=12)
    p.cylinder((0.372, f - 0.003, 1.128), (0.372, f - 0.010, 1.128), 0.011, "brass", sides=20, bevel=0.002)
    p.box((-0.115, f - 0.006, 0.845), (0.115, f + 0.001, 0.900), "brass", bevel=0.0025)
    p.box((-0.095, f - 0.0095, 0.858), (0.095, f - 0.004, 0.887), "brass", bevel=0.002, rot=(-6, 0, 0))
    name_plate(p, 0.0, f + 0.001, 1.555, 0.17, 0.062)
    z = 1.285
    p.box((0.300, f - 0.0045, z - 0.021), (0.440, f + 0.001, z + 0.021), "iron_dark", bevel=0.0018)
    p.cylinder((0.310, f - 0.013, z), (0.470, f - 0.013, z), 0.0065, "iron_dark", sides=12)
    for x in (0.322, 0.418):
        p.box((x - 0.007, f - 0.022, z - 0.013), (x + 0.007, f - 0.002, z + 0.013), "iron_dark", bevel=0.004)
    p.box((0.456, -0.092, z - 0.018), (0.484, -0.074, z + 0.018), "iron_dark", bevel=0.003)
    for z in (0.26, 1.06, 1.88):
        p.cylinder((-0.4475, f - 0.0035, z - 0.05), (-0.4475, f - 0.0035, z + 0.05), 0.0065, "steel_bare", sides=12)


# ------------------------------------------------------------ door leaves for the working doors
def lever_set(p, y_face, metal):
    """A lever on a long plate, both sides, spindle at x 78, z 105. The lever points back to the hinge."""
    x, z = 0.78, 1.05
    for s in (-1, 1):
        a, b = sorted((s * (y_face - 0.001), s * (y_face + 0.006)))
        p.box((x - 0.021, a, z - 0.135), (x + 0.021, b, z + 0.075), metal, bevel=0.0025, segments=3)
        p.cylinder((x, s * (y_face + 0.005), z), (x, s * (y_face + 0.013), z), 0.0165, metal, sides=24, bevel=0.002)
        o = s * (y_face + 0.040)
        p.tube(bent([(x, s * (y_face + 0.010), z), (x, o, z), (x - 0.075, o, z), (x - 0.122, o - s * 0.004, z - 0.004)], 0.014, 7), 0.0085, metal, sides=14)
        p.cylinder((x, s * (y_face + 0.005), z - 0.088), (x, s * (y_face + 0.0085), z - 0.088), 0.0095, metal, sides=20, bevel=0.001)
        p.box((x - 0.0015, min(s * (y_face + 0.0078), s * (y_face + 0.0092)), z - 0.095), (x + 0.0015, max(s * (y_face + 0.0078), s * (y_face + 0.0092)), z - 0.082), "iron_dark", bevel=0.0)
        for dz in (-0.122, 0.062):
            p.cylinder((x, s * (y_face + 0.0055), z + dz), (x, s * (y_face + 0.0078), z + dz), 0.0042, metal, sides=12, bevel=0.0008)
    p.box((0.8975, -0.011, z - 0.115), (0.9012, 0.011, z + 0.055), metal, bevel=0.0008)       # lock forend on the closing edge
    p.box((0.8995, -0.006, z - 0.012), (0.9075, 0.006, z + 0.012), metal, bevel=0.002)


def butt_hinges(p, thick, metal):
    for z in (0.23, 1.06, 1.89):
        for k in range(5):
            p.cylinder((-0.002, -thick / 2 - 0.004, z - 0.05 + k * 0.02 + 0.0006), (-0.002, -thick / 2 - 0.004, z - 0.03 + k * 0.02 - 0.0006), 0.0062, metal, sides=14, bevel=0.0007)
        p.box((-0.0012, -thick / 2 - 0.003, z - 0.049), (0.0006, thick / 2 - 0.006, z + 0.049), metal, bevel=0.0004)


LIFT = 0.010   # the working door hangs 1 cm clear of the floor (PWDoor::LeafLift); the pivot stays at floor level


@piece("kit.facade.door_leaf_panel", replaces="DoorActor leaf and handles")
def _(p):
    panelled_leaf(p, 0.001, 0.899, LIFT, LIFT + 2.10, 0.0, 0.040, "teak", [(0.80, 0.98), (1.42, 1.52)], stile=0.105, columns=2)
    lever_set(p, 0.020, "brass")
    butt_hinges(p, 0.040, "brass")


@piece("kit.facade.door_leaf_flush", replaces="DoorActor leaf and handles")
def _(p):
    """A veneered flush leaf: hardwood lipping, thin steel kick plates and a tower bolt."""
    z0, z1, t = LIFT, LIFT + 2.10, 0.020
    p.box((0.011, -t + 0.0004, z0 + 0.010), (0.889, t - 0.0004, z1 - 0.010), "wood_pale", bevel=0.0008, grain="z")
    for x in (0.0005, 0.889):
        p.box((x, -t, z0), (x + 0.0105, t, z1), "wood_dark", bevel=0.0018, grain="z")
    for z in (z0, z1 - 0.010):
        p.box((0.011, -t, z), (0.889, t, z + 0.010), "wood_dark", bevel=0.0018, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * (t - 0.0006), s * (t + 0.0012)))
        p.box((0.030, a, z0 + 0.018), (0.870, b, z0 + 0.218), "steel_bare", bevel=0.0006)
        for i in range(5):
            for dz in (0.030, 0.206):
                x = 0.045 + i * 0.2025
                p.cylinder((x, s * (t + 0.001), z0 + dz), (x, s * (t + 0.0026), z0 + dz), 0.0042, "steel_bare", sides=12, bevel=0.0005)
    lever_set(p, t, "steel_bare")
    butt_hinges(p, 0.040, "steel_bare")
    p.box((0.735, t - 0.0005, 1.880), (0.875, t + 0.003, 1.916), "steel_bare", bevel=0.001)
    p.cylinder((0.745, t + 0.0095, 1.898), (0.885, t + 0.0095, 1.898), 0.006, "steel_bare", sides=12)
    for x in (0.757, 0.850):
        p.box((x - 0.006, t + 0.001, 1.886), (x + 0.006, t + 0.017, 1.910), "steel_bare", bevel=0.003)
    p.cylinder((0.795, t + 0.012, 1.898), (0.795, t + 0.030, 1.898), 0.0055, "steel_bare", sides=12)


# ------------------------------------------------------------ windows
@piece("kit.facade.window_barred", replaces="NsGroundHouse barred window")
def _(p):
    """Ground-floor window: painted timber frame, two glazed leaves and a bar grille. z = 0 is the underside of the sill."""
    half, z0, z1 = 0.55, 0.080, 1.230
    frame(p, (-half, z0, half, z1), (-half + 0.055, z0 + 0.050, half - 0.055, z1 - 0.055), -0.044, 0.044, "paint_shutter", bevel=0.0035)
    lo, hi = z0 + 0.052, z1 - 0.057
    for a, b in ((-half + 0.057, -0.0015), (0.0015, half - 0.057)):
        s = 0.042
        for x in (a, b - s):
            p.box((x, -0.036, lo), (x + s, -0.004, hi), "paint_shutter", bevel=0.0028, grain="z")
        for q, r in ((lo, lo + 0.060), (hi - 0.046, hi)):
            p.box((a + s, -0.035, q), (b - s, -0.005, r), "paint_shutter", bevel=0.0028, grain="x")
        g0, g1 = lo + 0.060, hi - 0.046
        for i in (1, 2):
            z = g0 + (g1 - g0) * i / 3
            p.box((a + s, -0.031, z - 0.010), (b - s, -0.008, z + 0.010), "paint_shutter", bevel=0.002, grain="x")
        for i in range(3):      # three panes, one a little out of true so reflections break
            q, r = g0 + (g1 - g0) * i / 3, g0 + (g1 - g0) * (i + 1) / 3
            p.box((a + s - 0.003, -0.018, q), (b - s + 0.003, -0.015, r), "glass_window", bevel=0.0, rot=(p.rng.uniform(-0.35, 0.35), 0, p.rng.uniform(-0.3, 0.3)))
    # Bars pass through three flats screwed to the frame, with small forged collars at the middle.
    for z in (z0 + 0.075, (z0 + z1) / 2, z1 - 0.075):
        p.box((-half + 0.012, -0.0700, z - 0.013), (half - 0.012, -0.0640, z + 0.013), "iron_dark", bevel=0.0015)
        for s in (-1, 1):
            p.box((s * (half - 0.027) - 0.013, -0.066, z - 0.012), (s * (half - 0.027) + 0.013, -0.042, z + 0.012), "iron_dark", bevel=0.002)
            bolt(p, (s * (half - 0.027), -0.070, z), 0.006, 0.0045, "steel_bare", sides=10)
    for i in range(8):
        x = -0.455 + i * 0.130
        p.cylinder((x, -0.067, z0 + 0.012), (x, -0.067, z1 - 0.014), 0.0068, "iron_dark", sides=12, bevel=0.002)
        p.lathe([(0.0068, -0.016), (0.0125, -0.012), (0.0125, 0.012), (0.0068, 0.016)], "iron_dark", sides=14, origin=(x, -0.067, (z0 + z1) / 2 + 0.1475))
        p.lathe([(0.0068, -0.016), (0.0125, -0.012), (0.0125, 0.012), (0.0068, 0.016)], "iron_dark", sides=14, origin=(x, -0.067, (z0 + z1) / 2 - 0.1475))
    p.tube(bent([(-0.024, -0.034, 0.60), (-0.024, -0.054, 0.60), (-0.024, -0.054, 0.70), (-0.024, -0.034, 0.70)], 0.008), 0.0048, "brass", sides=8)
    loft(p, [(0.0, 0.0), (-0.074, 0.0), (-0.074, 0.010), (-0.080, 0.014), (-0.090, 0.016), (-0.090, 0.056), (-0.084, 0.064), (-0.040, 0.0785), (0.0, 0.0795)], spread(-0.62, 0.62, 10), "trim_light", bevel=0.002)


@piece("kit.facade.window_far", replaces="NsMediumBlock, BuildMedium")
def _(p):
    """Back-row window: one merged piece, cheap. Surround, two leaves, louvred look from depth alone."""
    half, h = 0.60, 1.35
    p.box((-half + 0.05, -0.012, 0.07), (half - 0.05, -0.002, h - 0.05), "glass_window", bevel=0.0)
    for s in (-1, 1):
        a, b = sorted((s * half, s * (half - 0.075)))
        p.box((a, -0.040, 0.055), (b, 0.0, h - 0.080), "trim_light", bevel=0.006, segments=1, grain="z")
        a, b = sorted((s * 0.500, s * 0.524))
        p.box((a, -0.028, 0.056), (b, -0.003, h - 0.081), "paint_shutter", bevel=0.0, grain="z")
    p.box((-half, -0.050, h - 0.080), (half, 0.0, h), "trim_light", bevel=0.006, segments=1, grain="x")
    p.box((-half, -0.050, 0.0), (half, 0.0, 0.055), "trim_light", bevel=0.006, segments=1, grain="x")
    p.box((-0.032, -0.030, 0.056), (0.032, -0.003, h - 0.081), "paint_shutter", bevel=0.0, grain="z")
    for z in (0.42, 0.86):
        for a, b in ((-0.500, -0.032), (0.032, 0.500)):
            p.box((a, -0.026, z - 0.014), (b, -0.004, z + 0.014), "paint_shutter", bevel=0.0, grain="x")
    for x in (-0.40, -0.266, -0.133, 0.133, 0.266, 0.40):
        p.box((x - 0.006, -0.037, 0.056), (x + 0.006, -0.031, h - 0.081), "iron_dark", bevel=0.0, grain="z")


@piece("kit.facade.window_strip_far", replaces="BuildLow glass strip")
def _(p):
    """Skyline window strip: glass behind a thin frame with three lights."""
    half, h = 0.80, 1.20
    p.box((-half + 0.03, -0.007, 0.03), (half - 0.03, -0.001, h - 0.03), "glass_window", bevel=0.0)
    p.box((-half, -0.020, 0.0), (half, 0.0, 0.055), "trim_light", bevel=0.0, grain="x")
    p.box((-half, -0.020, h - 0.050), (half, 0.0, h), "trim_light", bevel=0.0, grain="x")
    for x in (-half + 0.025, half - 0.025):
        p.box((x - 0.025, -0.018, 0.055), (x + 0.025, -0.0005, h - 0.050), "paint_frame", bevel=0.0, grain="z")
    for x in (-0.262, 0.262):
        p.box((x - 0.018, -0.016, 0.055), (x + 0.018, -0.0005, h - 0.050), "paint_frame", bevel=0.0, grain="z")
    p.box((-half + 0.05, -0.0145, 0.815), (half - 0.05, -0.0008, 0.850), "paint_frame", bevel=0.0, grain="x")


import kit_facade_b  # noqa: E402,F401  (registers part B; it uses the helpers above)
