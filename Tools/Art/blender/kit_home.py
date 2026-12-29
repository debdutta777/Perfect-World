"""The furniture of the opening home. Importing this module also registers kit_home_b (fixtures), kit_home_c
(soft goods) and kit_home_d (entry).

Envelopes and contact heights come from PerfectWorldLaneHomeFurniture.cpp, so each mesh replaces its box in place: floor
pieces have their pivot on the floor at the centre of the footprint and the side a person uses faces -Y."""
import math

from mathutils import Matrix, Vector

from kit_home_lib import (along, bend, booti, cloth, folded, lerp, loft, member, piece, rounded, rrect,
                          spin, sweep, turned, wob)


# ------------------------------------------------------------ joinery shared by the timber pieces
def raised_panel(p, x0, x1, z0, z1, y, mat, rise=0.007, slope=0.028, back=0.006):
    """A fielded panel: thin in its groove, sloping up to a flat centre. Faces -Y with its rim at y."""
    def rect(inset, yy):
        return [(x0 + inset, yy, z0 + inset), (x1 - inset, yy, z0 + inset), (x1 - inset, yy, z1 - inset), (x0 + inset, yy, z1 - inset)]
    ob = loft(p, [rect(0, y + back), rect(0, y), rect(slope, y - rise)], mat, smooth=25, bevel=0.0016)
    _grain_v(ob, "z")
    return ob


def _grain_v(ob, axis):
    """Planar UV for a front-facing panel, grain along the given axis."""
    layer = ob.data.uv_layers["UVMap"]
    for li, loop in enumerate(ob.data.loops):
        c = ob.data.vertices[loop.vertex_index].co
        layer.data[li].uv = (c.x + 0.31, c.z) if axis == "z" else (c.z + 0.17, c.x)


def panel_leaf(p, x0, x1, z0, z1, y, mat, splits=(0.42,), stile=0.062, thick=0.022):
    """A frame-and-panel door leaf whose front is at y. splits are the heights of the lock rails as fractions."""
    p.box((x0, y, z0), (x0 + stile, y + thick, z1), mat, bevel=0.0025, grain="z")
    p.box((x1 - stile, y, z0), (x1, y + thick, z1), mat, bevel=0.0025, grain="z")
    marks = [z0] + [lerp(z0, z1, s) for s in splits] + [z1]
    for k, z in enumerate(marks):
        lo = z if k == 0 else z - stile * (1 if k == len(marks) - 1 else 0.5)
        hi = lo + stile * (1.25 if k == 0 else 1.0)
        p.box((x0 + stile, y + 0.0008, lo), (x1 - stile, y + thick - 0.0008, hi), mat, bevel=0.002, grain="x")
        if k:
            below = marks[k - 1] + stile * (1.25 if k == 1 else 0.5)
            raised_panel(p, x0 + stile - 0.001, x1 - stile + 0.001, below - 0.001, lo + 0.001, y + 0.010, mat)


def knob(p, at, r=0.013, mat="brass", reach=0.026):
    """A turned knob on a rose, pointing to -Y."""
    x, y, z = at
    ob = p.lathe([(0, 0), (r * 1.15, 0), (r * 1.1, 0.0025), (r * 0.5, 0.005), (r * 0.42, reach * 0.45), (r * 0.8, reach * 0.62),
                  (r, reach * 0.8), (r * 0.86, reach * 0.94), (r * 0.4, reach), (0, reach)], mat, sides=20)
    spin(p, ob, (0, 0, 0), "X", 90)
    p.move(ob, (x, y, z))


def drawer_front(p, x0, x1, z0, z1, y, mat, knobs=1, thick=0.020, hw="brass"):
    """An overlay drawer with a small moulded field and knobs, standing a hair proud of its reveal."""
    dy = p.rng.uniform(-0.0015, 0.0015)
    p.box((x0, y + dy, z0), (x1, y + dy + thick, z1), mat, bevel=0.003, grain="x")
    ob = raised_panel(p, x0 + 0.020, x1 - 0.020, z0 + 0.018, z1 - 0.018, y + dy + 0.001, mat, rise=0.004, slope=0.012)
    _grain_v(ob, "x")
    for k in range(knobs):
        knob(p, (lerp(x0, x1, (k + 0.5) / knobs) if knobs > 1 else (x0 + x1) / 2, y + dy - 0.004, (z0 + z1) / 2), mat=hw)


def bolster(p, at, length, r, mat, band, axis="y"):
    """A round cotton bolster with gathered ends tied into a button."""
    n, rings = 48, []
    for j in range(35):
        t = j / 34
        e = min(t, 1 - t) * length
        rr = r * (0.16 + 0.84 * math.sqrt(max(0.0, 1 - (1 - min(1.0, e / (r * 0.75))) ** 2)))
        gather = max(0.0, 1 - e / (r * 0.8))
        inset = 0.020 * gather ** 2 * (1 if t < 0.5 else -1)
        row = []
        for i in range(n):
            a = 2 * math.pi * i / n
            k = rr * (1 + 0.075 * gather * math.sin(a * 14) + 0.018 * wob(math.cos(a), math.sin(a), t * 4, f=1.6, seed=at[0]))
            flat = 1 - 0.09 * max(0.0, -math.sin(a)) ** 2
            row.append((k * math.cos(a), (t - 0.5) * length + inset, k * math.sin(a) * flat))
        rings.append(row)
    def pick(_i, j):
        e = min(j, 33 - j)
        return band if e in (5, 6, 8) else mat
    ob = loft(p, rings, mat, smooth=70, pick=pick)
    buttons = [p.lathe([(0, -0.004), (r * 0.17, -0.003), (r * 0.17, 0.003), (0, 0.007)], band, sides=16) for _ in range(2)]
    for s, b in zip((-1, 1), buttons):
        spin(p, b, (0, 0, 0), "X", 90 if s < 0 else -90)
        p.move(b, (0, s * (length / 2 - 0.017), 0))
    p.move([ob] + buttons, at, rot_z=0 if axis == "y" else 90)


def pillow(p, at, w, d, h, mat, band=None, rot=0.0, seed=0.0):
    """A cotton pillow: plump in the middle, pinched corners, a head's dent and an open flanged end."""
    def shape(q):
        a, b = abs(q.x) / (w / 2), abs(q.y) / (d / 2)
        k = (max(0.0, 1 - a ** 3.2) * max(0.0, 1 - b ** 3.2)) ** 0.52
        dent = 0.20 * math.exp(-((q.x / (w * 0.22)) ** 2 + (q.y / (d * 0.34)) ** 2)) if q.z > 0 else 0.0
        z = q.z * (0.10 + 0.90 * k) * (1 - dent) + (0.006 * wob(q.x, q.y, f=9, seed=seed) + 0.004 * wob(q.x, q.y, f=22, seed=seed)) * (k if q.z > 0 else 0)
        pull = 1 - 0.035 * (1 - a) * b ** 2 - 0.02 * (a * b) ** 3
        pull_x = 1 - 0.045 * (1 - b) * a ** 2
        return Vector((q.x * pull_x, q.y * pull, z))
    pick = (lambda c, _n: band if abs(abs(c.x) - (w / 2 - 0.055)) < 0.008 else mat) if band else None
    ob = rounded(p, (w / 2, d / 2, h / 2), h * 0.42, mat, step=0.014, k=3, shape=shape, pick=pick)
    p.move(ob, (at[0], at[1], at[2] + h * 0.44), rot_z=rot)


def drape(p, x0, x1, path, mat, size_pick=None, hang=None, thickness=0.004, nu=90, nv=70, swap=False, seed=0.0):
    """A cover laid over a mattress. path is the (across, z) line it follows; the part below hang ripples outward."""
    f, length = along([(0, a, z) for a, z in path])
    w = x1 - x0

    def fn(u, v):
        q = f(v)
        a = lerp(x0, x1, u)
        across, z = q.y, q.z
        if hang and z < hang:
            k = min(1.0, (hang - z) / 0.08)
            across += (0.0045 * math.sin(a * 41 + 2.2 * wob(a, f=3, seed=seed)) + 0.003 * wob(a, z, f=14, seed=seed)) * k * (1 if across > 0 else -1)
            z += 0.004 * wob(a, f=5, seed=seed + 2) * k
        else:
            pull = 1 - abs(wob(a * 0.7 + across * 0.5, across - a * 0.35, f=5.5, seed=seed))
            z += 0.0022 * wob(a, across, f=4, seed=seed + 4) + 0.0030 * max(0.0, pull - 0.80) / 0.20 - 0.0040
        return (across, a, z) if swap else (a, across, z)
    return cloth(p, fn, nu, nv, mat, (w, length), thickness, pick=size_pick((w, length)) if size_pick else None)


# ------------------------------------------------------------ living room
@piece("kit.home.divan", pivot="floor centre", contact="seat 42, back 85")
def _(p):
    wood = "wood_dark"
    for x in (-0.713, 0.713):
        turned(p, (x, -0.312, 0), (x, -0.312, 0.125), [(0.017, 0.0), (0.021, 0.10), (0.030, 0.42), (0.031, 0.55), (0.021, 0.78), (0.027, 0.90), (0.027, 1.0)], wood)
        p.box((x - 0.032, -0.344, 0.120), (x + 0.032, -0.280, 0.372), wood, bevel=0.004, grain="z")
        sweep(p, [(x, 0.316, 0.0), (x, 0.312, 0.42), (x, 0.317, 0.64), (x, 0.322, 0.795)], rrect(0.058, 0.048, 0.006, 2), wood, up=(0, 1, 0))
        p.lathe([(0, 0), (0.024, 0), (0.024, 0.006), (0.013, 0.012), (0.021, 0.026), (0.021, 0.034), (0.008, 0.046), (0, 0.048)], wood, sides=20, origin=(x, 0.322, 0.794))
        a, b = sorted((x - 0.010, x + 0.018 * (1 if x > 0 else -1)))
        p.box((a, -0.282, 0.215), (b, 0.292, 0.345), wood, bevel=0.003, grain="y")
    p.box((-0.683, -0.338, 0.215), (0.683, -0.310, 0.345), wood, bevel=0.004, grain="x")
    p.box((-0.683, -0.343, 0.226), (0.683, -0.336, 0.238), wood, bevel=0.003, grain="x")
    p.box((-0.683, 0.300, 0.215), (0.683, 0.326, 0.345), wood, bevel=0.003, grain="x")
    for i in range(6):
        y = -0.262 + i * 0.105
        p.box((-0.690, y - 0.043, 0.318), (0.690, y + 0.043, 0.334), "wood_pale", bevel=0.002, grain="x")
    # Back: two rails with turned spindles between, and a gently arched crest.
    p.box((-0.686, 0.302, 0.470), (0.686, 0.330, 0.512), wood, bevel=0.004, grain="x")
    n = 24
    crest = [(lerp(-0.688, 0.688, i / n), 0.798 + 0.050 * math.sin(math.pi * i / n) ** 0.8) for i in range(n + 1)]
    crest += [(lerp(0.688, -0.688, i / n), 0.735 + 0.020 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    p.extrude(crest, 0.030, wood, at=0.305, bevel=0.005)
    for i in range(13):
        x = lerp(-0.62, 0.62, i / 12)
        top = 0.740 + 0.020 * math.sin(math.pi * (x + 0.688) / 1.376)
        turned(p, (x, 0.317, 0.508), (x, 0.319, top), [(0.008, 0), (0.0085, 0.15), (0.013, 0.32), (0.009, 0.42), (0.0145, 0.50), (0.009, 0.58), (0.013, 0.68), (0.0085, 0.85), (0.008, 1)], wood, sides=14)
    # Cotton mattress in ticking, block-printed cover, two bolsters used as arm rests.
    tick = lambda c, n: "home_cotton_indigo" if int((c.x + 5) / 0.009) % 5 == 0 else "home_cotton"
    rounded(p, (0.712, 0.296, 0.0375), 0.030, "home_cotton", at=(0, -0.030, 0.3705), step=(0.0092, 0.05, 0.03), k=2, pick=tick)
    line = bend([(0, 0.268, 0.360), (0, 0.268, 0.4185), (0, -0.338, 0.4185), (0, -0.342, 0.292)], 0.030, 6)
    drape(p, -0.660, 0.660, [(q.y, q.z) for q in line], "home_cotton", size_pick=lambda s: booti(s, (103, 58), "home_cotton", "home_cotton_indigo", "home_cotton_leaf", "home_cotton_madder"),
          hang=0.385, thickness=0.004, nu=103, nv=58)
    bolster(p, (-0.590, -0.040, 0.500), 0.52, 0.083, "home_cotton_madder", "home_cotton_ochre")
    bolster(p, (0.592, -0.030, 0.500), 0.52, 0.083, "home_cotton_madder", "home_cotton_ochre")


@piece("kit.home.dining_table", pivot="floor centre", contact="top 76")
def _(p):
    wood = "teak"
    edges = [-0.350, -0.213, -0.070, 0.068, 0.211, 0.350]
    for a, b in zip(edges, edges[1:]):
        dz = p.rng.uniform(-0.0006, 0.0)
        p.box((-0.540, a + 0.0006, 0.731 + dz), (0.540, b - 0.0006, 0.760 + dz), wood, bevel=0.0022, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * 0.541, s * 0.600))
        p.box((a, -0.350, 0.7305), (b, 0.350, 0.7600), wood, bevel=0.004, segments=3, grain="y")
        for y in (-0.22, 0.0, 0.22):
            p.cylinder((s * 0.570, y, 0.752), (s * 0.570, y, 0.7604), 0.005, "wood_dark", sides=10, bevel=0.0003)
    for x in (-0.540, 0.540):
        for y in (-0.290, 0.290):
            loft(p, [[(x + a, y + b, z) for a, b in rrect(s, s, 0.005, 3)] for s, z in ((0.032, 0.0), (0.036, 0.004), (0.060, 0.585), (0.060, 0.731))], wood)
    for y in (-0.300, 0.300):
        p.box((-0.512, y - 0.012, 0.636), (0.512, y + 0.012, 0.730), wood, bevel=0.002, grain="x")
        p.box((-0.512, y * 1.045 - 0.003, 0.644), (0.512, y * 1.045 + 0.003, 0.651), wood, bevel=0.002, grain="x")
    for x in (-0.548, 0.548):
        p.box((x - 0.012, -0.262, 0.636), (x + 0.012, 0.262, 0.730), wood, bevel=0.002, grain="y")
    for x in (-0.18, 0.18):
        p.box((x - 0.022, -0.290, 0.700), (x + 0.022, 0.290, 0.7305), wood, bevel=0.002, grain="y")


def chair_frame(p, half, wood, back_curve=0.012, seat_z=0.45):
    """Legs, rear posts that lean back, rails and stretchers. Returns the y of the rear posts at the seat."""
    front, rear = -half + 0.022, half - 0.026
    x = half - 0.022
    posts = [(z, rear + dy) for z, dy in ((0.0, 0.010), (0.20, 0.004), (0.40, -0.006), (0.55, -0.005), (0.72, 0.002), (0.88, 0.011))]
    for s in (-1, 1):
        member(p, (s * x, front, 0.0), (s * x, front, seat_z - 0.020), (0.026, 0.026), (0.036, 0.036), wood, bevel=0.004)
        line, _ = along([(s * x, y, z) for z, y in posts])
        sweep(p, [line(i / 20) for i in range(21)], rrect(0.036, 0.030, 0.006, 2), wood, up=(0, 1, 0), grow=lambda t: 1.0 - 0.18 * abs(2 * t - 0.9) ** 2)
        p.box((s * x - 0.010, front + 0.012, seat_z - 0.076), (s * x + 0.010, rear - 0.016, seat_z - 0.020), wood, bevel=0.002, grain="y")
        member(p, (s * x, front + 0.008, 0.155), (s * x, rear - 0.004, 0.155), (0.016, 0.024), (0.016, 0.024), wood, bevel=0.004)
    p.box((-x + 0.014, front - 0.010, seat_z - 0.076), (x - 0.014, front + 0.010, seat_z - 0.020), wood, bevel=0.002, grain="x")
    p.box((-x + 0.014, rear - 0.014, seat_z - 0.076), (x - 0.014, rear + 0.004, seat_z - 0.020), wood, bevel=0.002, grain="x")
    p.box((-x + 0.004, -0.010, 0.145), (x - 0.004, 0.012, 0.167), wood, bevel=0.004, grain="x")
    p.box((-x + 0.012, rear - 0.004, 0.225), (x - 0.012, rear + 0.014, 0.250), wood, bevel=0.004, grain="x")
    return x, rear, posts


def back_slat(p, x, y, z0, z1, wood, bow=0.012, crown=0.0, thick=0.013, over=0.0):
    """A bent back rail: bowed away from the sitter, its top edge slightly crowned."""
    n = 16
    rings = []
    for i in range(n + 1):
        t = i / n * 2 - 1
        xx, yy = t * (x + over), y + bow * (1 - t * t)
        top = z1 + crown * (1 - t * t)
        rings.append([(xx, yy + a, (z0 + top) / 2 + b) for a, b in rrect(thick, top - z0, 0.005, 2)])
    return loft(p, rings, wood)


@piece("kit.home.dining_chair", pivot="floor centre", contact="seat 45, back 90")
def _(p):
    wood = "teak"
    x, rear, _posts = chair_frame(p, 0.19, wood)

    def dish(q):
        if q.z > 0:
            k = max(0.0, 1 - (q.x / 0.150) ** 2) * max(0.0, 1 - ((q.y + 0.01) / 0.145) ** 2)
            q = Vector((q.x, q.y, q.z - 0.008 * k ** 0.7))
        return q
    rounded(p, (0.190, 0.1685, 0.011), 0.008, wood, at=(0, -0.0215, 0.439), step=0.020, shape=dish, grain="y", smooth=60)
    back_slat(p, x - 0.012, rear - 0.004, 0.560, 0.602, wood)
    back_slat(p, x - 0.012, rear - 0.001, 0.680, 0.722, wood)
    back_slat(p, x, rear - 0.002, 0.822, 0.886, wood, bow=0.012, crown=0.014, thick=0.018, over=0.016)


def cane_seat(p, half_x, y0, y1, z, mat="home_cane"):
    """Open six-way cane: pairs running both ways and single diagonals, sagging a little in the middle."""
    def sag(x, y):
        return z - 0.007 * max(0.0, 1 - (x / half_x) ** 2) * max(0.0, 1 - ((2 * y - y0 - y1) / (y1 - y0)) ** 2)
    prof = [(-0.0014, 0), (0, -0.0005), (0.0014, 0), (0, 0.0005)]
    nx, ny = 20, 19
    for i in range(nx):
        for off in (-0.0021, 0.0021):
            x = lerp(-half_x, half_x, (i + 0.5) / nx) + off
            sweep(p, [(x, lerp(y0, y1, t / 6), sag(x, lerp(y0, y1, t / 6)) + 0.0006 * (-1) ** t) for t in range(7)], prof, mat, caps=(False, False))
    for i in range(ny):
        for off in (-0.0021, 0.0021):
            y = lerp(y0, y1, (i + 0.5) / ny) + off
            sweep(p, [(lerp(-half_x, half_x, t / 6), y, sag(lerp(-half_x, half_x, t / 6), y) - 0.0004) for t in range(7)], prof, mat, caps=(False, False))
    step = 2 * half_x / nx
    for s in (-1, 1):
        for k in range(-ny, nx + ny, 1):
            pts = []
            for t in range(41):
                y = lerp(y0, y1, t / 40)
                x = -half_x + k * step + s * (y - y0) + (0 if s > 0 else (y1 - y0))
                if -half_x <= x <= half_x:
                    pts.append((x, y, sag(x, y) + 0.0011 * s))
            if len(pts) > 3:
                sweep(p, [pts[0]] + pts[4:-3:5] + [pts[-1]], prof, mat, caps=(False, False))


@piece("kit.home.desk_chair", pivot="floor centre", contact="seat 45, back 90")
def _(p):
    wood = "wood_dark"
    x, rear, _posts = chair_frame(p, 0.21, wood)
    s = 0.048
    p.box((-0.210, -0.210, 0.424), (0.210, -0.210 + s, 0.450), wood, bevel=0.006, segments=3, grain="x")
    p.box((-0.205, rear - 0.018 - s, 0.424), (0.205, rear - 0.018, 0.450), wood, bevel=0.006, segments=3, grain="x")
    for k in (-1, 1):
        a, b = sorted((k * 0.210, k * (0.210 - s)))
        p.box((a, -0.210 + s, 0.4245), (b, rear - 0.018 - s, 0.4495), wood, bevel=0.004, segments=3, grain="y")
    cane_seat(p, 0.210 - s + 0.002, -0.210 + s - 0.002, rear - 0.018 - s + 0.002, 0.4470)
    for t in range(18):
        u = lerp(-0.155, 0.155, t / 17)
        for y in (-0.210 + s - 0.006, rear - 0.018 - s + 0.006):
            p.cylinder((u, y, 0.4488), (u, y, 0.4508), 0.0026, "home_cane", sides=6, bevel=0.0)
    back_slat(p, x - 0.012, rear - 0.002, 0.565, 0.600, wood)
    for i in range(6):
        t = lerp(-0.74, 0.74, i / 5)
        bow = 0.012 * (1 - t * t)
        member(p, (t * (x - 0.012), rear - 0.002 + bow, 0.596), (t * x, rear + 0.002 + bow, 0.826), (0.020, 0.010), (0.024, 0.010), wood, bevel=0.003)
    back_slat(p, x, rear + 0.000, 0.818, 0.884, wood, bow=0.012, crown=0.016, thick=0.019, over=0.018)


def bead_panel(p, x0, x1, z0, z1, y, mat, r=0.007):
    """The pressed rib that stiffens a sheet-steel door: a rounded rectangle of half-round section."""
    pts = [(a, y, b) for a, b in rrect(x1 - x0, z1 - z0, 0.030, 5, (x0 + x1) / 2, (z0 + z1) / 2)]
    prof = [(r * math.cos(math.radians(a)), 0.55 * r * math.sin(math.radians(a))) for a in range(0, 181, 30)] + [(-r, -0.002), (r, -0.002)]
    return sweep(p, pts, prof, mat, up=(0, -1, 0), closed=True, smooth=60)


@piece("kit.home.almirah_steel", pivot="floor centre")
def _(p):
    """A two-door sheet-steel almirah: folded edges, pressed ribs, lever handle, lock, long mirror on the right door."""
    m = "home_steel_paint"
    p.box((-0.496, -0.280, 0.095), (0.496, 0.296, 1.785), m, bevel=0.006, segments=3)
    p.box((-0.500, -0.290, 1.772), (0.500, 0.300, 1.800), m, bevel=0.007, segments=3)
    p.box((-0.500, -0.290, 0.088), (0.500, 0.300, 0.112), m, bevel=0.006, segments=3)
    # Folded skirt with bracket feet, front and sides.
    foot = [(-0.496, 0.0), (-0.400, 0.0), (-0.385, 0.030), (-0.340, 0.052), (0.340, 0.052), (0.385, 0.030), (0.400, 0.0), (0.496, 0.0), (0.496, 0.094), (-0.496, 0.094)]
    p.extrude(foot, 0.0045, m, at=-0.2865, bevel=0.0012)
    p.extrude(foot, 0.0045, m, at=0.2900, bevel=0.0012)
    side = [(-0.284, 0.0), (-0.205, 0.0), (-0.190, 0.030), (-0.150, 0.052), (0.150, 0.052), (0.190, 0.030), (0.205, 0.0), (0.288, 0.0), (0.288, 0.094), (-0.284, 0.094)]
    for x in (-0.4955, 0.4910):
        p.extrude(side, 0.0045, m, plane="yz", at=x, bevel=0.0012)
    for x in (-0.462, 0.462):
        for y in (-0.255, 0.262):
            p.cylinder((x, y, 0.0), (x, y, 0.014), 0.019, "rubber", sides=16)
    for s in (-1, 1):
        x = s * 0.4965
        for z0, z1 in ((0.20, 0.92), (1.00, 1.70)):
            pts = [(x, a, b) for a, b in rrect(0.44, z1 - z0, 0.035, 5, 0.0, (z0 + z1) / 2)]
            sweep(p, pts, [(0.006 * math.cos(math.radians(a)), 0.0032 * math.sin(math.radians(a))) for a in range(0, 181, 30)] + [(-0.006, -0.002), (0.006, -0.002)],
                  m, up=(s, 0, 0), closed=True, smooth=60)
    # Doors: 3 mm gaps, the left one hanging a hair low as they do after a few years.
    y0, y1 = -0.300, -0.2825
    left = [p.box((-0.4940, y0, 0.118), (-0.0018, y1, 1.766), m, bevel=0.0045, segments=3),
            bead_panel(p, -0.445, -0.050, 0.170, 0.720, y0, m), bead_panel(p, -0.445, -0.050, 0.780, 1.710, y0, m)]
    for ob in left:
        ob.data.transform(Matrix.Rotation(math.radians(-0.12), 4, "Y"))
    p.box((0.0018, y0, 0.118), (0.4940, y1, 1.767), m, bevel=0.0045, segments=3)
    bead_panel(p, 0.050, 0.445, 0.170, 0.520, y0, m)
    p.box((-0.014, y0 - 0.0030, 0.122), (0.0060, y0 + 0.004, 1.762), m, bevel=0.0014, grain="z")
    # Mirror in a folded chrome channel with corner clips.
    x0, x1, z0, z1 = 0.092, 0.402, 0.580, 1.690
    p.box((x0, y0 - 0.0050, z0), (x1, y0 + 0.002, z1), "home_mirror", bevel=0.0010)
    sweep(p, [(x0, y0 - 0.003, z0), (x1, y0 - 0.003, z0), (x1, y0 - 0.003, z1), (x0, y0 - 0.003, z1)], rrect(0.013, 0.009, 0.003, 2), "home_chrome",
          up=(0, -1, 0), closed=True, mitre=True)
    # Lever handle, key escutcheon and the key left in it.
    p.box((-0.052, y0 - 0.0050, 0.900), (-0.024, y0 + 0.001, 1.050), "home_chrome", bevel=0.004, segments=3)
    p.cylinder((-0.038, y0, 0.985), (-0.038, y0 - 0.022, 0.985), 0.010, "home_chrome", sides=20)
    rounded(p, (0.0085, 0.0045, 0.052), 0.0044, "home_chrome", at=(-0.038, y0 - 0.0245, 0.950), step=0.012)
    p.cylinder((-0.038, y0 - 0.004, 1.026), (-0.038, y0 - 0.0085, 1.026), 0.0085, "brass", sides=20)
    p.box((-0.0392, y0 - 0.026, 1.017), (-0.0368, y0 - 0.008, 1.024), "steel_bare", bevel=0.0008)
    p.tube([(-0.038, y0 - 0.026 + 0.010 * math.cos(a), 1.020 + 0.010 * math.sin(a)) for a in (i * math.pi / 8 for i in range(16))][0:16], 0.0012, "steel_bare", closed=True)
    for sx in (-1, 1):
        for z in (0.30, 0.94, 1.60):
            p.cylinder((sx * 0.4965, y0 + 0.006, z - 0.035), (sx * 0.4965, y0 + 0.006, z + 0.035), 0.0055, "steel_bare", sides=14)


@piece("kit.home.wardrobe", pivot="floor centre")
def _(p):
    """A teak wardrobe: panelled doors over two drawers, moulded cornice and bracket feet."""
    wood = "teak"
    w, f, b = 0.575, -0.262, 0.274
    for s in (-1, 1):
        a, c = sorted((s * w, s * (w - 0.022)))
        p.box((a, f, 0.105), (c, b, 1.785), wood, bevel=0.003, grain="z")
        for zz in ((0.16, 0.42), (0.50, 1.72)):
            ax = s * w
            for y0, y1, z0, z1 in ((f, f + 0.055, *zz), (b - 0.055, b, *zz)):
                q = sorted((ax, ax + s * 0.006))
                p.box((q[0], y0, z0 - 0.05), (q[1], y1, z1 + 0.05), wood, bevel=0.002, grain="z")
            for z0, z1 in ((zz[0] - 0.05, zz[0]), (zz[1], zz[1] + 0.05)):
                q = sorted((ax, ax + s * 0.0055))
                p.box((q[0], f + 0.055, z0), (q[1], b - 0.055, z1), wood, bevel=0.002, grain="y")
    p.box((-w + 0.02, b - 0.010, 0.11), (w - 0.02, b, 1.78), wood, bevel=0.001, grain="z")
    p.box((-w + 0.02, f + 0.02, 0.105), (w - 0.02, b, 0.135), wood, bevel=0.002, grain="x")
    p.box((-w, f, 1.765), (w, b, 1.788), wood, bevel=0.002, grain="x")
    p.box((-w + 0.02, f + 0.002, 0.448), (w - 0.02, b - 0.01, 0.470), wood, bevel=0.002, grain="x")
    p.box((-0.012, f + 0.002, 0.13), (0.012, f + 0.30, 0.450), wood, bevel=0.002, grain="z")
    path = [(-w, b, 0), (-w, f, 0), (w, f, 0), (w, b, 0)]
    crown = [(-0.02, 0.0), (0.004, 0.0), (0.006, 0.010), (0.012, 0.018), (0.014, 0.030), (0.022, 0.042), (0.024, 0.058), (0.020, 0.062), (-0.02, 0.062)]
    sweep(p, [(x, y, 1.788) for x, y, _ in path], [(x, z) for x, z in crown], wood, mitre=True, smooth=30)
    p.box((-w + 0.012, f + 0.012, 1.830), (w - 0.012, b - 0.004, 1.846), wood, bevel=0.001, grain="x")
    base = [(-0.02, 0.0), (0.022, 0.0), (0.022, 0.020), (0.014, 0.030), (0.004, 0.034), (-0.02, 0.034)]
    sweep(p, [(x, y, 0.082) for x, y, _ in path], base, wood, mitre=True, smooth=30)
    for sx in (-1, 1):
        q = [(0.0, 0.0), (0.075, 0.0), (0.085, 0.030), (0.120, 0.052), (0.150, 0.060), (0.165, 0.084), (0.0, 0.084)]
        p.extrude([(sx * (-0.590 + a), z) for a, z in q], 0.022, wood, at=f - 0.017, bevel=0.003)
        p.extrude([(-0.279 + a, z) for a, z in q], 0.022, wood, plane="yz", at=sx * 0.590 - (0.022 if sx > 0 else 0), bevel=0.003)
        p.box((sx * 0.555 - 0.025, b - 0.052, 0.0), (sx * 0.555 + 0.025, b, 0.084), wood, bevel=0.003, grain="z")
    y = f - 0.0215
    for x0, x1 in ((-w + 0.004, -0.0015), (0.0015, w - 0.004)):
        drawer_front(p, x0, x1, 0.140, 0.446, y, wood, knobs=2)
        panel_leaf(p, x0, x1, 0.466, 1.768, y, wood, splits=(0.36,))
    p.box((-0.013, y - 0.005, 0.470), (0.009, y + 0.002, 1.764), wood, bevel=0.002, grain="z")
    for x in (-0.046, 0.046):
        knob(p, (x, y, 1.02), r=0.014)
    p.box((0.036, y - 0.0018, 1.052), (0.056, y + 0.001, 1.098), "brass", bevel=0.0012)
    p.cylinder((0.046, y - 0.0016, 1.078), (0.046, y - 0.0024, 1.078), 0.0035, "iron_dark", sides=12, bevel=0.0)
    for sx in (-1, 1):
        for z in (0.62, 1.62):
            p.cylinder((sx * (w - 0.001), y + 0.012, z - 0.032), (sx * (w - 0.001), y + 0.012, z + 0.032), 0.006, "brass", sides=14)


# ------------------------------------------------------------ sleeping and study
@piece("kit.home.bed_single", pivot="floor centre, head toward +Y", contact="top of mattress 48")
def _(p):
    wood = "teak"
    for x in (-0.392, 0.392):
        for y in (-0.905, 0.905):
            member(p, (x, y, 0.0), (x, y, 0.392), (0.056, 0.056), (0.074, 0.074), wood, bevel=0.007, segments=3)
        p.box((x * 1.035 - 0.014, -0.872, 0.262), (x * 1.035 + 0.014, 0.872, 0.372), wood, bevel=0.004, grain="y")
    for y in (-0.924, 0.924):
        p.box((-0.358, y - 0.014, 0.262), (0.358, y + 0.014, 0.372), wood, bevel=0.004, grain="x")
    for y in (-0.45, 0.0, 0.45):
        p.box((-0.40, y - 0.022, 0.300), (0.40, y + 0.022, 0.371), wood, bevel=0.003, grain="x")
    xs = [-0.418, -0.282, -0.140, 0.002, 0.141, 0.279, 0.418]
    for a, b in zip(xs, xs[1:]):
        e = p.rng.uniform(-0.003, 0.003)
        p.box((a + 0.002, -0.944 + e, 0.3715), (b - 0.002, 0.944 + e, 0.3935), wood, bevel=0.0025, grain="y")
    tick = lambda c, n: "home_cotton_indigo" if int((c.x + 5) / 0.0115) % 4 == 0 else "home_cotton"
    rounded(p, (0.414, 0.932, 0.0370), 0.030, "home_cotton", at=(0, 0, 0.4295), step=(0.0115, 0.05, 0.03), k=2, pick=tick,
            shape=lambda q: Vector((q.x + 0.004 * wob(q.y, f=2.3), q.y + 0.004 * wob(q.x, f=5), q.z)))
    line = bend([(-0.437, 0, 0.292), (-0.434, 0, 0.4775), (0.434, 0, 0.4775), (0.437, 0, 0.300)], 0.032, 6)
    bands = []
    for c in (0.20, 0.34, 0.48, 0.62, 0.76, 0.90, 1.04):
        bands += [(c - 0.030, c - 0.024, "home_cotton_ochre"), (c - 0.018, c + 0.018, "home_cotton_indigo"), (c + 0.024, c + 0.030, "home_cotton_ochre")]

    def pattern(size):
        def pick(x, y):
            if x < 0.018 or x > size[0] - 0.018:
                return "home_cotton_indigo"
            for a, b, m in bands:
                if a <= y < b:
                    return m
            return "home_cotton"
        return pick
    # The cover runs across the bed, so its woven stripes run the length of it.
    drape(p, -0.905, 0.905, [(q.x, q.z) for q in line], "home_cotton", size_pick=pattern, hang=0.435, thickness=0.004, nu=84, nv=150, swap=True, seed=3)
    pillow(p, (0.006, 0.715, 0.480), 0.66, 0.36, 0.105, "home_cotton", band="home_cotton_indigo", rot=2.0, seed=2)
    folded(p, 0.58, 0.30, 5, 0.0135, "home_cotton_madder", at=(-0.03, -0.690, 0.4795), rot=-3, nx=60, seed=4,
           pick=lambda x, y: "home_cotton" if (int(x / 0.0097) + 3 * int(y / 0.028)) % 9 == 0 or x < 0.02 or x > 0.56 else "home_cotton_madder")


@piece("kit.home.study_desk", pivot="floor centre", contact="top 76")
def _(p):
    wood = "teak"
    for a, b in ((-0.280, -0.094), (-0.094, 0.095), (0.095, 0.280)):
        p.box((-0.700, a + 0.0005, 0.732), (0.700, b - 0.0005, 0.760 - p.rng.uniform(0, 0.0004)), wood, bevel=0.0025, segments=3, grain="x")
    for y in (-0.232, 0.232):
        member(p, (-0.642, y, 0.0), (-0.642, y, 0.732), (0.034, 0.034), (0.048, 0.048), wood, bevel=0.004)
    p.box((-0.652, -0.208, 0.640), (-0.632, 0.208, 0.732), wood, bevel=0.002, grain="y")
    p.box((-0.650, -0.215, 0.130), (-0.634, 0.215, 0.162), wood, bevel=0.003, grain="y")
    p.box((-0.620, 0.222, 0.420), (0.260, 0.240, 0.732), wood, bevel=0.002, grain="x")
    # Pencil drawer over the knees.
    p.box((-0.620, -0.248, 0.722), (0.260, 0.224, 0.7325), wood, bevel=0.001, grain="x")
    p.box((-0.616, -0.236, 0.655), (0.254, 0.210, 0.664), wood, bevel=0.001, grain="x")
    drawer_front(p, -0.612, 0.250, 0.650, 0.722, -0.256, wood, knobs=2)
    # Pedestal with three graduated drawers.
    x0, x1 = 0.262, 0.666
    for x in (x0, x1 - 0.018):
        p.box((x, -0.240, 0.060), (x + 0.018, 0.245, 0.732), wood, bevel=0.002, grain="z")
    p.box((x0, 0.232, 0.060), (x1, 0.246, 0.732), wood, bevel=0.001, grain="z")
    p.box((x0 + 0.004, -0.238, 0.060), (x1 - 0.004, 0.240, 0.082), wood, bevel=0.002, grain="x")
    p.box((x0 + 0.010, -0.222, 0.0), (x1 - 0.010, 0.232, 0.062), "wood_dark", bevel=0.003, grain="x")
    for lo, hi in ((0.078, 0.322), (0.326, 0.532), (0.536, 0.722)):
        p.box((x0 + 0.018, -0.236, lo - 0.004), (x1 - 0.018, 0.20, lo + 0.004), wood, bevel=0.001, grain="x")
        drawer_front(p, x0 + 0.002, x1 - 0.002, lo, hi, -0.260, wood, knobs=1)
    p.box((0.454, -0.2625, 0.690), (0.474, -0.259, 0.712), "brass", bevel=0.001)


COVERS = ("home_cover_maroon", "home_cover_navy", "home_cover_olive", "home_cover_tan", "home_cover_slate", "home_cotton_leaf", "home_cotton_ochre", "home_leather", "home_paper", "home_paper", "home_cover_navy", "home_cover_maroon")


def book(p, x, y, z, t, h, d, cover, lean=0.0, flat=False, rot=0.0):
    """One bound book, spine to -Y, standing with its left side at x; flat=True lays it down with t as its height."""
    c = 0.0022
    made = [p.box((c * 0.6, 0.004, 0.003), (t - c * 0.6, d - 0.003, h - 0.003), "home_paper", bevel=0.0),
            p.box((0, 0.002, 0), (c, d, h), cover, bevel=0.0008, segments=1, grain="z"), p.box((t - c, 0.002, 0), (t, d, h), cover, bevel=0.0008, segments=1, grain="z")]
    r = 0.004 if t > 0.012 else 0.0015
    arc = [(t * i / 5, -r * math.sin(math.pi * i / 5) + 0.003) for i in range(6)]
    made.append(p.extrude(arc + [(t, 0.0052), (0, 0.0052)], h, cover, plane="xy", bevel=0.0))
    if t > 0.020 and p.rng.random() < 0.7:
        for q in ((0.13, 0.16), (0.80, 0.83)):
            made.append(p.extrude([(a, b - 0.0006) for a, b in arc] + [(t, 0.0045), (0, 0.0045)], h * (q[1] - q[0]) * 0.5, "brass" if cover.startswith("home_leather") else "home_paper",
                                  plane="xy", at=h * q[0], bevel=0.0))
        if p.rng.random() < 0.5:
            made.append(p.box((t * 0.14, -r + 0.0010, h * 0.52), (t * 0.86, 0.001, h * 0.72), "sign_face", bevel=0.0))
    m = Matrix.Identity(4)
    if flat:
        m = Matrix.Translation((h, 0, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Y")
        m = Matrix.Translation((h / 2, d / 2, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Translation((-h / 2, -d / 2, 0)) @ m
    elif lean:
        m = Matrix.Rotation(math.radians(lean), 4, "Y")
    for ob in made:
        ob.data.transform(Matrix.Translation((x, y, z)) @ m)


@piece("kit.home.bookshelf", pivot="floor centre")
def _(p):
    wood = "teak"
    for x in (-0.500, 0.478):
        p.box((x, -0.125, 0.0), (x + 0.022, 0.125, 1.200), wood, bevel=0.003, grain="z")
    p.box((-0.480, 0.112, 0.060), (0.480, 0.120, 1.190), wood, bevel=0.001, grain="z")
    p.box((-0.479, -0.110, 0.0), (0.479, -0.092, 0.060), wood, bevel=0.002, grain="x")
    shelves = [0.060, 0.345, 0.630, 0.905, 1.178]
    for k, z in enumerate(shelves):
        bow = 0.003 if 0 < k < 4 else 0.0
        rings = [[(lerp(-0.4785, 0.4785, i / 12), a - 0.004, z + 0.011 + b - bow * math.sin(math.pi * i / 12)) for a, b in rrect(0.236, 0.022, 0.003, 2)] for i in range(13)]
        ob = loft(p, rings, wood)
        layer = ob.data.uv_layers["UVMap"]
        for li, loop in enumerate(ob.data.loops):
            c = ob.data.vertices[loop.vertex_index].co
            layer.data[li].uv = (c.y + c.z + k * 0.27, c.x)
    rooms = [(0.082, 0.255), (0.364, 0.258), (0.649, 0.248), (0.924, 0.248)]
    for k, (z, clear) in enumerate(rooms):
        x, last = -0.474, None
        stop = (0.470, 0.120, 0.470, 0.05)[k]
        while x < stop - 0.045:
            t = p.rng.choice((0.010, 0.014, 0.018, 0.022, 0.027, 0.034, 0.042))
            h = min(clear - 0.006, p.rng.choice((0.178, 0.198, 0.212, 0.232, 0.244)) + p.rng.uniform(-0.004, 0.004))
            d = min(0.180, h * p.rng.uniform(0.66, 0.76))
            cover = p.rng.choice([c for c in COVERS if c != last])
            last = cover
            book(p, x, -0.092 + p.rng.uniform(-0.012, 0.014), z, t, h, d, cover)
            x += t + p.rng.uniform(0.0003, 0.0012)
        if stop > 0.3:
            continue
        # The tail of a part-filled shelf leans, then a lying stack takes the rest.
        t = 0.024
        book(p, x + 0.012, -0.085, z + 0.0002, t, 0.212, 0.150, "home_cover_slate")
        book(p, x + 0.012 + t + 0.0565, -0.088, z + 0.0055, 0.016, 0.205, 0.148, "home_cotton_ochre", lean=-14.0)
        sx, zz = x + 0.012 + t + 0.090, z
        for j in range((3, 6)[k == 3]):
            t = p.rng.choice((0.012, 0.018, 0.024, 0.030))
            book(p, sx + p.rng.uniform(-0.004, 0.004), -0.090, zz, t, 0.225 - 0.012 * (j % 3), 0.160, COVERS[(j * 4 + k) % len(COVERS)], flat=True, rot=p.rng.uniform(-5, 5))
            zz += t + 0.0003
    # A pencil tin beside the stack on the top shelf.
    p.lathe([(0.0, 0.0), (0.036, 0.0), (0.037, 0.002), (0.037, 0.094), (0.0385, 0.096), (0.036, 0.097), (0.0352, 0.095), (0.0352, 0.004), (0, 0.004)], "home_enamel_blue", sides=28, origin=(0.425, -0.040, 0.924))
    for a, h, m in ((20, 0.150, "home_cotton_ochre"), (110, 0.165, "home_plastic_red"), (200, 0.142, "home_plastic_blue"), (300, 0.158, "wood_pale")):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q0, q1 = Vector((0.425 - 0.018 * c, -0.040 - 0.018 * s, 0.930)), Vector((0.425 + 0.040 * c, -0.040 + 0.040 * s, 0.924 + h))
        p.cylinder(q0, q1, 0.0036, m, sides=6, bevel=0.0)
        p.cylinder(q1, q1 + (q1 - q0).normalized() * 0.012, 0.0036, "wood_pale", radius_top=0.0008, sides=6, bevel=0.0)


import kit_home_b  # noqa: E402,F401
import kit_home_c  # noqa: E402,F401
import kit_home_d  # noqa: E402,F401
