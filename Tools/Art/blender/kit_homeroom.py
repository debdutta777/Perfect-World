"""The finished opening bedrooms: window, curtain, door joinery, cornice and skirting, and the things that make a room lived in.

    blender -b --factory-startup --python build_kit.py -- --modules kit_homeroom,kit_homeroom_b --out D:\\PWWork\\artlab\\fbx\\homeroom

Sizes come from PerfectWorldLaneInteriors.cpp and PerfectWorldLaneCareInterior.cpp: openings are 94 x 212 (doors) and
120 x 135 (windows, sill 75 above the floor), walls 25 cm and partitions 12 cm, ceilings 274. Wall things have the wall plane at
y = 0 and stand out to -Y. Printed cloths and pictures use UV 0..1 over the whole cloth (textures/pack_homeroom.py)."""
import math

from mathutils import Matrix, Vector

import pwkit

_before = dict(pwkit.PIECES)
import kit_facade as F  # noqa: E402
import kit_home as H  # noqa: E402
pwkit.PIECES.clear()                      # their pieces belong to their own families
pwkit.PIECES.update(_before)

from kit_home_lib import bend, cloth, ease, folded, lerp, piece, ribbon, rounded, rrect, spin, sweep, turned, wob  # noqa: E402

GREEN, CREAM, OXIDE, WOOD = "homeroom_green", "ceiling_white", "floor_oxide", "teak"


# ------------------------------------------------------------ small helpers
def scale_uv(ob, su, sv, ou=0.0, ov=0.0):
    layer = ob.data.uv_layers["UVMap"].data
    for d in layer:
        d.uv = (d.uv[0] * su + ou, d.uv[1] * sv + ov)
    return ob


def half_uv(ob, upper, scale=1.0):
    """Keeps a cloth inside the upper or lower half of the quilts picture, which holds two different prints."""
    layer = ob.data.uv_layers["UVMap"].data
    base = 0.5 if upper else 0.0
    for poly in ob.data.polygons:
        vs = [layer[i].uv[1] * scale for i in poly.loop_indices]
        k = math.floor(sum(vs) / len(vs) / 0.44)
        for i, v in zip(poly.loop_indices, vs):
            layer[i].uv = (layer[i].uv[0] * scale, base + 0.03 + min(0.45, max(-0.02, v - k * 0.44)))
    return ob


def leaf(p, at, aim, size, droop=0.5, mat="homeroom_leaf"):
    """One heart-shaped pothos leaf: folded a little along its rib, its tip hanging."""
    rows = [(0.0, 0.16), (0.06, 0.38), (0.18, 0.50), (0.34, 0.49), (0.52, 0.40), (0.70, 0.26), (0.86, 0.12), (1.0, 0.0)]
    pts = [Vector(at)]
    n = len(rows) - 1
    a = Vector(aim).normalized()
    side = a.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
    up = side.cross(a)

    def fn(u, v):
        i = min(n - 1, int(v * n))
        t = lerp(rows[i][0], rows[i + 1][0], v * n - i)
        w = lerp(rows[i][1], rows[i + 1][1], v * n - i)
        s = (u - 0.5) * 2
        back = -0.10 * (1 - t) ** 6 * abs(s)                      # the lobes reach behind the stalk
        q = pts[0] + a * ((t + back) * size) + side * (s * w * size) + up * (0.16 * abs(s) * w * size)
        q.z -= droop * size * (t ** 2) * 0.6 + 0.02 * size * math.sin(t * 9 + s * 3)
        return q
    ob = p.sheet(fn, 4, n, mat, (size, size), smooth=80)
    return ob


def pothos(p, at, vines, crown=16 + 14, r=0.10, seed=0):
    """A pothos in a pot at `at` (soil level). vines: polylines the runners follow, given relative to the soil."""
    rng = p.rng
    o = Vector(at)
    for k in range(crown):
        a = rng.uniform(0, math.tau)
        out = Vector((math.cos(a), math.sin(a), 0))
        h = rng.uniform(0.03, 0.17)
        base = o + out * rng.uniform(0.0, r * 0.4)
        tip = o + out * rng.uniform(r * 0.5, r * 1.35) + Vector((0, 0, h))
        p.tube([base, base.lerp(tip, 0.6) + Vector((0, 0, 0.02)), tip], 0.0014, "homeroom_leaf", sides=4)
        leaf(p, tip, out + Vector((0, 0, rng.uniform(-0.5, 0.35))), rng.uniform(0.060, 0.110), rng.uniform(0.3, 0.9))
    for line in vines:
        pts = bend([o + Vector(q) for q in line], 0.05, 5)
        p.tube(pts, 0.0017, "homeroom_leaf", sides=4)
        run = 0.0
        flip = 1
        for q0, q1 in zip(pts, pts[1:]):
            seg = (q1 - q0).length
            while run < seg:
                q = q0.lerp(q1, run / max(seg, 1e-6))
                d = (q1 - q0).normalized()
                a = rng.uniform(-0.7, 0.7) + (0 if flip > 0 else math.pi)
                flip = -flip
                side = Vector((math.cos(a), math.sin(a) * 0.6 - 0.35, 0.1))
                leaf(p, q + side * 0.014, side + d * 0.6, rng.uniform(0.045, 0.085), rng.uniform(0.5, 1.1))
                run += rng.uniform(0.045, 0.075)
            run -= seg


def clay_pot(p, at, r, h):
    prof = [(0, 0), (r * 0.66, 0), (r * 0.70, 0.004), (r * 0.93, h * 0.78), (r, h * 0.79), (r * 1.02, h * 0.98), (r * 0.99, h), (r * 0.90, h), (r * 0.87, h * 0.86), (0, h * 0.86)]
    p.lathe(prof, "terracotta", sides=36, origin=at)


def basket(p, at, w, d, h, mat="homeroom_reed", lid=False):
    """A plaited basket: woven strands really stand out from each other."""
    x, y, z = at
    n = max(8, int(h / 0.011))
    for j in range(n):
        zz = z + (j + 0.5) * h / n
        grow = 1 + 0.05 * math.sin(math.pi * j / n)
        pts = rrect(w * grow, d * grow, min(w, d) * 0.22, 5, x, y)
        k = len(pts)
        loop = [(a + 0.0022 * math.cos(i * math.pi + j * math.pi) * (1 if i % 2 else -1), b, zz + 0.0012 * (1 if (i + j) % 2 else -1)) for i, (a, b) in enumerate(pts)]
        sweep(p, loop, rrect(0.0065, h / n * 1.12, 0.003, 1), mat, closed=True, smooth=60)
        del k
    sweep(p, [(a, b, z + h) for a, b in rrect(w * 1.03, d * 1.03, min(w, d) * 0.22, 5, x, y)], [(0.007 * math.cos(math.tau * i / 8), 0.007 * math.sin(math.tau * i / 8)) for i in range(8)], mat, closed=True)
    p.box((x - w * 0.46, y - d * 0.46, z), (x + w * 0.46, y + d * 0.46, z + 0.006), mat, bevel=0.002)
    if lid:
        for j in range(5):
            s = 1.05 - j * 0.03
            sweep(p, [(a, b, z + h + 0.012 + j * 0.006) for a, b in rrect(w * s, d * s, min(w, d) * 0.22, 5, x, y)], rrect(0.03, 0.008, 0.003, 1), mat, closed=True, smooth=60)
        p.box((x - w * 0.44, y - d * 0.44, z + h + 0.026), (x + w * 0.44, y + d * 0.44, z + h + 0.042), mat, bevel=0.005)


def fringe(p, points, length, mat="home_cotton", every=0.012):
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        n = max(1, int((b - a).length / every))
        for i in range(n):
            q = a.lerp(b, (i + 0.5) / n)
            e = p.rng.uniform(-0.004, 0.004)
            p.tube([q, q + Vector((e, e * 0.5, -length * p.rng.uniform(0.8, 1.05)))], 0.0013, mat, sides=4)


# ------------------------------------------------------------ joinery
def window(p, w, h, lights, wall=0.25):
    hw = w / 2
    # The plastered reveal, 5 cm on the wall round the hole and all the way through; the strips meet at butt joints.
    y0, y1 = -0.012, wall + 0.012
    for s in (-1, 1):
        a, b = sorted((s * hw, s * (hw + 0.05)))
        p.box((a, y0, -0.05), (b, y1, h + 0.05), CREAM, bevel=0.004)
    p.box((-hw, y0, h), (hw, y1, h + 0.05), CREAM, bevel=0.004)
    p.box((-hw, y0 + 0.002, -0.05), (hw, y1, -0.004), CREAM, bevel=0.003)
    # A polished red sill board with a rounded nose.
    p.box((-hw - 0.055, -0.040, -0.030), (hw + 0.055, 0.105, 0.000), OXIDE, bevel=0.009, segments=4)
    f0, f1 = 0.105, 0.160
    bar = 0.046
    for s in (-1, 1):
        a, b = sorted((s * hw, s * (hw - bar)))
        p.box((a, f0, 0.0), (b, f1, h), GREEN, bevel=0.004, grain="z")
    for z in (0.0, h - bar):
        p.box((-hw + bar, f0 + 0.001, z), (hw - bar, f1 - 0.001, z + bar), GREEN, bevel=0.004, grain="x")
    clear = (w - 2 * bar - (lights - 1) * bar) / lights
    xs = [-hw + bar + i * (clear + bar) for i in range(lights)]
    for x in xs[1:]:
        p.box((x - bar, f0, bar), (x, f1, h - bar), GREEN, bevel=0.004, grain="z")
    s = 0.026
    for x in xs:                                                  # each light has its own slim sash
        z0, z1 = bar + 0.002, h - bar - 0.002
        for a in (x + 0.002, x + clear - s - 0.002):
            p.box((a, f0 + 0.012, z0), (a + s, f1 - 0.012, z1), GREEN, bevel=0.003, grain="z")
        for z in (z0, z1 - s):
            p.box((x + s, f0 + 0.013, z), (x + clear - s, f1 - 0.013, z + s), GREEN, bevel=0.003, grain="x")
    # The grille outside the glass: two bays of arches over long bars, with a stepped square in the lower part.
    gy, r, m = 0.196, 0.0052, "homeroom_iron"
    g0, g1 = -hw + 0.02, hw - 0.02
    for z in ((0.05, h * 0.30, h * 0.56, h * 0.74, h - 0.05) if h > 1 else (0.05, h - 0.05)):
        p.tube([(-hw - 0.01, gy, z), (hw + 0.01, gy, z)], r, m, sides=8)
    bays = 6 if w > 1 else 3
    step = (g1 - g0) / bays
    for i in range(bays + 1):
        x = g0 + i * step
        p.tube([(x, gy, 0.0), (x, gy, h)], r * 1.1, m, sides=8)
    if h > 1:
        for i in range(bays):
            xm = g0 + (i + 0.5) * step
            top = h * 0.74
            for rad in (step * 0.48, step * 0.28):
                foot = [(xm - rad, gy, top)]
                arc = [(xm - rad * math.cos(math.pi * k / 14), gy, top + 0.10 + rad * math.sin(math.pi * k / 14)) for k in range(15)]
                p.tube(foot + arc + [(xm + rad, gy, top)], r * 0.8, m, sides=8)
            a, b, q = h * 0.30, h * 0.56, step * 0.24
            p.tube([(xm - q, gy, a + 0.07), (xm + q, gy, a + 0.07), (xm + q, gy, b - 0.07), (xm - q, gy, b - 0.07)], r * 0.8, m, sides=8, closed=True)
            p.tube([(xm, gy, a), (xm, gy, a + 0.07)], r * 0.8, m, sides=8)
            p.tube([(xm, gy, b - 0.07), (xm, gy, b)], r * 0.8, m, sides=8)
            p.tube([(xm, gy, 0.05), (xm, gy, a)], r * 0.8, m, sides=8)
    if h > 1:                                                     # a brass stay on the middle light
        p.box((xs[-1] + 0.03, f0 - 0.010, bar + 0.40), (xs[-1] + 0.046, f0 + 0.012, bar + 0.52), "brass", bevel=0.003)


@piece("kit.homeroom.window_set", pivot="room face of the wall, centre of the clear opening at its foot")
def _(p):
    window(p, 1.20, 1.35, 3)


@piece("kit.homeroom.window_glass", pivot="as window_set")
def _(p):
    p.box((-0.555, 0.131, 0.045), (0.555, 0.134, 1.305), "homeroom_glass", bevel=0.0)


@piece("kit.homeroom.window_vent", pivot="as window_set, 60 x 60")
def _(p):
    window(p, 0.60, 0.60, 1)


@piece("kit.homeroom.window_vent_glass", pivot="as window_vent")
def _(p):
    p.box((-0.255, 0.131, 0.045), (0.255, 0.134, 0.555), "homeroom_glass", bevel=0.0)


def door_frame(p, wall):
    """Jamb, head and a two-step architrave on both faces. The pivot is the middle of the wall, in the middle of the opening."""
    hw, h, t = 0.47, 2.12, wall / 2
    # Stops close the working gap round the 90 cm leaf, and a low saddle the gap under it.
    for s in (-1, 1):
        a, b = sorted((s * (hw - 0.017), s * (hw + 0.002)))
        p.box((a, -t - 0.004, 0.0), (b, t + 0.004, h), GREEN, bevel=0.002, grain="z")
    p.box((-hw, -t - 0.004, h - 0.013), (hw, t + 0.004, h + 0.002), GREEN, bevel=0.002, grain="x")
    p.box((-hw, -t - 0.006, 0.0), (hw, t + 0.006, 0.009), "floor_oxide", bevel=0.003)
    for s in (-1, 1):
        a, b = sorted((s * hw, s * (hw + 0.030)))
        p.box((a, -t - 0.008, 0.0), (b, t + 0.008, h), GREEN, bevel=0.003, grain="z")
        a, b = sorted((s * (hw + 0.029), s * (hw + 0.052)))
        p.box((a, -t - 0.017, 0.0), (b, t + 0.017, h + 0.052), GREEN, bevel=0.005, segments=3, grain="z")
        a, b = sorted((s * (hw + 0.012), s * (hw + 0.030)))
        p.box((a, -t - 0.013, 0.0), (b, t + 0.013, h + 0.012), GREEN, bevel=0.003, grain="z")
    p.box((-hw - 0.030, -t - 0.008, h), (hw + 0.030, t + 0.008, h + 0.030), GREEN, bevel=0.003, grain="x")
    p.box((-hw - 0.029, -t - 0.017, h + 0.029), (hw + 0.029, t + 0.017, h + 0.052), GREEN, bevel=0.005, segments=3, grain="x")


@piece("kit.homeroom.door_frame", pivot="middle of a 12 cm partition, floor")
def _(p):
    door_frame(p, 0.12)


@piece("kit.homeroom.door_frame_deep", pivot="middle of a 25 cm wall, floor")
def _(p):
    door_frame(p, 0.25)


@piece("kit.homeroom.door_leaf", pivot="as kit.facade.door_leaf_panel")
def _(p):
    lift = F.LIFT
    F.panelled_leaf(p, 0.001, 0.899, lift, lift + 2.10, 0.0, 0.040, GREEN, [(0.80, 0.98), (1.42, 1.52)], stile=0.105, columns=2)
    F.butt_hinges(p, 0.040, "brass")
    x, z = 0.838, 1.05
    for s in (-1, 1):
        p.box((x - 0.022, min(s * 0.019, s * 0.0235), z - 0.115), (x + 0.022, max(s * 0.019, s * 0.0235), z + 0.055), "brass", bevel=0.0018)
        turned(p, (x, s * 0.022, z), (x, s * 0.074, z), [(0.017, 0.0), (0.017, 0.10), (0.009, 0.16), (0.0085, 0.42), (0.020, 0.52), (0.0275, 0.70), (0.0265, 0.86), (0.014, 0.98)], "brass", sides=28)
        p.cylinder((x, s * 0.0230, z - 0.072), (x, s * 0.0242, z - 0.072), 0.0042, "iron_dark", sides=12, bevel=0.0)


# ------------------------------------------------------------ cornice, skirting and surface wiring, one piece for each room
def room_trim(p, u0, u1, v0, v1, gaps, wires=(), skirt=True, top=2.74):
    """The room rectangle in metres. gaps: {'n'|'s'|'w'|'e': [(a, b)]} along U or V where a door stands; s is the V0 wall."""
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    x0, x1, y0, y1 = u0 - cu, u1 - cu, v0 - cv, v1 - cv
    prof = [(0.0, 0.0), (-0.118, 0.0), (-0.118, -0.012), (-0.104, -0.016), (-0.100, -0.026)]
    prof += [(-0.100 + 0.066 * math.sin(math.pi / 2 * i / 6), -0.026 - 0.052 * (1 - math.cos(math.pi / 2 * i / 6))) for i in range(1, 7)]
    prof += [(-0.026, -0.080), (-0.024, -0.098), (-0.014, -0.102), (-0.012, -0.122), (0.0, -0.124)]
    sweep(p, [(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], [(a, b) for a, b in prof], CREAM, closed=True, mitre=True, smooth=30)
    walls = {"s": (y0, 1, x0, x1, cu, "x"), "n": (y1, -1, x0, x1, cu, "x"), "w": (x0, 1, y0, y1, cv, "y"), "e": (x1, -1, y0, y1, cv, "y")}
    for key, (line, inward, a0, a1, mid, axis) in walls.items():
        if not skirt:
            break
        cursor = a0
        for a, b in sorted(gaps.get(key, [])) + [(None, None)]:
            end = a1 if a is None else a - mid
            if end - cursor > 0.02:
                for z0, z1, d in ((0.0, 0.098, 0.016), (0.096, 0.112, 0.011)):
                    lo, hi = sorted((line, line + inward * d))
                    if axis == "x":
                        p.box((cursor, lo, z0), (end, hi, z1), OXIDE, bevel=0.0035, grain="x")
                    else:
                        p.box((lo, cursor, z0), (hi, end, z1), OXIDE, bevel=0.0035, grain="y")
            if b is not None:
                cursor = b - mid
    for run in wires:                                              # (wall, [(along, height), ...]) in room numbers
        key, pts = run
        line, inward, _, _, mid, axis = walls[key]
        off = line + inward * 0.0115
        co = [((a - mid, off, z) if axis == "x" else (off, a - mid, z)) for a, z in pts]
        p.tube(bend(co, 0.045, 6), 0.0095, "homeroom_conduit", sides=12)
        for a, b in zip(co, co[1:]):
            a, b = Vector(a), Vector(b)
            n = max(1, int((b - a).length / 0.62))
            for i in range(n):
                q = a.lerp(b, (i + 0.5) / n)
                d = (b - a).normalized()
                e = 0.011
                lo = q - d * 0.006 - Vector((e if axis == "x" else 0, e if axis == "y" else 0, 0)) - (Vector((0, 0, 0.018)) if abs(d.z) < 0.5 else Vector((0.018 if axis == "x" else 0, 0.018 if axis == "y" else 0, 0)))
                hi = q + d * 0.006 + (q - d * 0.006 - lo)
                lo2, hi2 = Vector([min(s, t) for s, t in zip(lo, hi)]), Vector([max(s, t) for s, t in zip(lo, hi)])
                if axis == "x":
                    lo2.y, hi2.y = sorted((line, line + inward * 0.0225))
                else:
                    lo2.x, hi2.x = sorted((line, line + inward * 0.0225))
                p.box(lo2, hi2, "homeroom_conduit", bevel=0.002)
        for q in (co[0], co[-1]):
            c = Vector(q)
            half = Vector((0.034, 0.017, 0.034)) if axis == "x" else Vector((0.017, 0.034, 0.034))
            c[1 if axis == "x" else 0] = line + inward * 0.016
            p.box(c - half, c + half, "homeroom_conduit", bevel=0.006, segments=3)


D = 0.525                                                          # half a doorway with its architrave
ROOMS = {
    "trim_sleeping": dict(u0=0.25, u1=3.74, v0=4.43, v1=8.75, gaps={"s": [(2.00 - D, 2.00 + D)]},
                          wires=[("w", [(4.50, 2.42), (8.70, 2.42)]), ("n", [(0.30, 2.42), (3.66, 2.42)]), ("n", [(3.665, 2.42), (3.665, 1.98)]), ("s", [(1.22, 2.42), (1.22, 1.42)]), ("s", [(0.30, 2.42), (1.22, 2.42)])]),
    "trim_living": dict(u0=0.25, u1=6.14, v0=0.25, v1=4.31, gaps={"n": [(2.0 - D, 2.0 + D), (5.0 - D, 5.0 + D)], "e": [(3.65 - D, 3.65 + D)]},
                        wires=[("w", [(0.30, 2.42), (4.26, 2.42)]), ("n", [(0.30, 2.42), (6.09, 2.42)]), ("n", [(3.0, 2.42), (3.0, 1.42)])]),
    "trim_entry": dict(u0=6.26, u1=9.75, v0=0.25, v1=4.31, gaps={"s": [(7.0 - D, 7.0 + D)], "w": [(3.65 - D, 3.65 + D)], "n": [(8.6 - D, 8.6 + D)]},
                       wires=[("e", [(0.30, 2.42), (4.26, 2.42)])]),
    "trim_kitchen": dict(u0=3.86, u1=7.34, v0=4.43, v1=8.75, gaps={}, skirt=False),
    "trim_care_entry": dict(u0=0.25, u1=5.00, v0=0.25, v1=5.01, gaps={"s": [(2.35 - D, 2.35 + D)], "e": [(4.35 - D, 4.35 + D)], "n": [(1.2 - D, 1.2 + D)]},
                            wires=[("w", [(0.30, 2.42), (4.96, 2.42)])]),
    "trim_care_common": dict(u0=5.12, u1=10.75, v0=0.25, v1=5.01, gaps={"w": [(4.35 - D, 4.35 + D)], "n": [(9.5 - D, 9.5 + D)]},
                             wires=[("n", [(5.2, 2.42), (10.7, 2.42)])]),
    "trim_dormitory": dict(u0=0.25, u1=8.14, v0=5.13, v1=8.75, gaps={"s": [(1.2 - D, 1.2 + D)]},
                           wires=[("n", [(0.30, 2.42), (8.09, 2.42)]), ("n", [(3.55, 2.42), (3.55, 1.96)]), ("s", [(1.98, 2.42), (1.98, 1.42)]), ("s", [(0.30, 2.42), (8.09, 2.42)]), ("w", [(5.20, 2.42), (8.70, 2.42)])]),
}


def _room(name, spec):
    @piece("kit.homeroom." + name, pivot="floor, middle of the room")
    def _(p):
        room_trim(p, **spec)


for _name, _spec in ROOMS.items():
    _room(_name, _spec)


# ------------------------------------------------------------ curtain
@piece("kit.homeroom.curtain_side", pivot="room face of the wall, centre of the window at its clear foot")
def _(p):
    """A linen cloth pushed to the right of an iron rod; the morning air holds its hem off the wall."""
    y, z1, z0 = -0.082, 1.472, 0.085
    p.cylinder((-0.78, y, z1), (0.70, y, z1), 0.0085, "iron_dark", sides=20)
    for s, x in ((-1, -0.78), (1, 0.70)):
        turned(p, (x, y, z1), (x + s * 0.045, y, z1), [(0.0095, 0), (0.0095, 0.15), (0.017, 0.5), (0.013, 0.8), (0.005, 0.98)], "iron_dark", sides=20)
        xb = x - s * 0.05
        p.cylinder((xb, 0, z1 - 0.004), (xb, -0.006, z1 - 0.004), 0.021, "iron_dark", sides=20)
        sweep(p, bend([(xb, 0.0, z1 - 0.004), (xb, y * 0.7, z1 - 0.018), (xb, y, z1 - 0.0125)], 0.012, 5), rrect(0.012, 0.006, 0.002, 2), "iron_dark", up=(1, 0, 0))
    folds = 8.5

    def fn(u, v):
        t = 1 - v
        left = lerp(0.215, 0.300, ease(t / 0.5)) + 0.16 * ease((t - 0.35) / 0.65)
        right = lerp(0.665, 0.700, t) + 0.17 * ease((t - 0.3) / 0.7)
        a = math.tau * folds * (u + 0.03 * wob(u * 2, t * 0.6, seed=2) * math.sin(math.pi * u))
        b = math.tau * folds * 0.55 * (u + 0.07 * wob(u * 1.7, t * 0.8, seed=5) * math.sin(math.pi * u)) + 0.6
        m = ease((t - 0.05) / 0.6)
        depth = (1 - m) * 0.021 * math.sin(a) + m * (0.030 + 0.012 * wob(u * 4, t, seed=8)) * math.sin(b)
        out = 0.075 * ease((t - 0.2) / 0.8) + 0.02 * wob(u * 2, t * 1.4, seed=11) * t
        x = lerp(left, right, u) + 0.010 * math.cos(a) * (1 - m) + 0.016 * math.cos(b) * m
        z = lerp(z1 + 0.018, z0, t) + 0.05 * u * t ** 3 + 0.010 * wob(u * 3, seed=4) * t ** 4
        return (x, y - depth - out, z)
    cloth(p, fn, 130, 80, "homeroom_linen", (1.0, 1.0), 0.0016)
    fringe(p, [Vector(fn(i / 60, 0.0)) for i in range(61)], 0.034, every=0.008)


# ------------------------------------------------------------ the bed of the target picture
@piece("kit.homeroom.bed_kantha", pivot="floor centre, head toward +Y", contact="top of mattress 48")
def _(p):
    p.box((-0.415, -0.915, 0.0), (0.415, 0.930, 0.060), "wood_dark", bevel=0.004, grain="y")
    p.box((-0.440, -0.940, 0.055), (0.440, 0.945, 0.330), WOOD, bevel=0.005, grain="y")
    for s in (-1, 1):
        for a, b in ((-0.925, -0.020), (0.020, 0.930)):
            x = s * 0.440
            lo, hi = sorted((x, x + s * 0.017))
            p.box((lo, a, 0.075), (hi, b, 0.300), WOOD, bevel=0.004, grain="y")
            mid = (a + b) / 2
            lo, hi = sorted((x + s * 0.016, x + s * 0.019))
            p.box((lo, mid - 0.055, 0.190), (hi, mid + 0.055, 0.232), "brass", bevel=0.001)
            lo, hi = sorted((x + s * 0.0175, x + s * 0.0215))
            p.box((lo, mid - 0.044, 0.199), (hi, mid + 0.044, 0.222), "iron_dark", bevel=0.0012)
    rounded(p, (0.432, 0.940, 0.075), 0.035, "home_cotton", at=(0, 0, 0.405), step=(0.05, 0.05, 0.03), k=3)
    line = bend([(-0.462, 0, 0.215), (-0.452, 0, 0.4870), (0.452, 0, 0.4870), (0.462, 0, 0.215)], 0.045, 7)
    ob = H.drape(p, -0.958, 0.925, [(q.x, q.z) for q in line], "homeroom_kantha", hang=0.44, thickness=0.007, nu=110, nv=90, swap=True, seed=3)
    layer = ob.data.uv_layers["UVMap"].data
    su, sv = max(d.uv[0] for d in layer), max(d.uv[1] for d in layer)
    scale_uv(ob, 0.995 / su, 0.995 / sv, 0.0025, 0.0025)
    # Two pillows leaning at the head and a small quilted cushion against them.
    for k, (x, yy, z, tilt, rot) in enumerate(((-0.09, 0.800, 0.555, 38, 4), (0.07, 0.690, 0.545, 30, -5))):
        n = len(p.objects)
        H.pillow(p, (0, 0, 0), 0.60, 0.40, 0.125, "home_cotton", rot=0, seed=k + 2)
        for o in list(p.objects)[n:]:
            o.data.transform(Matrix.Translation((x, yy, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Translation((0, 0, -0.05)))
    n = len(p.objects)
    H.pillow(p, (0, 0, 0), 0.36, 0.36, 0.13, "homeroom_kantha", seed=7)
    for o in list(p.objects)[n:]:
        scale_uv(o, 1.15, 1.6, 0.17, 0.2)
        o.data.transform(Matrix.Translation((0.17, 0.520, 0.590)) @ Matrix.Rotation(math.radians(-14), 4, "Z") @ Matrix.Rotation(math.radians(48), 4, "X") @ Matrix.Translation((0, 0, -0.05)))
    quilts(p, (-0.02, -0.700, 0.4925), 3)


def quilts(p, at, rot):
    """Two covers folded into thick bundles, the pale one on the dark one."""
    x, y, z = at
    ob = folded(p, 0.56, 0.34, 4, 0.021, "homeroom_quilts", at=(x, y, z), rot=rot, nx=44, seed=3, sag=0.004)
    half_uv(ob, False)
    ob = folded(p, 0.52, 0.32, 4, 0.023, "homeroom_quilts", at=(x + 0.012, y + 0.006, z + 0.080), rot=rot + 5, nx=44, seed=9, sag=0.005)
    half_uv(ob, True)


@piece("kit.homeroom.quilts_folded", pivot="base centre", contact="17 high")
def _(p):
    quilts(p, (0, 0, 0), 0)


# ------------------------------------------------------------ the blue steel almirah and what stands on it
@piece("kit.homeroom.almirah_blue", pivot="floor centre", contact="120 x 56 x 185; a basket, a plant and a towel on top")
def _(p):
    m = "homeroom_blue"
    w, f, b, h = 0.600, -0.262, 0.280, 1.850
    for x in (-0.555, 0.555):
        for y in (-0.225, 0.240):
            p.extrude([(x - 0.045, 0.115), (x + 0.045, 0.115), (x + 0.032, 0.0), (x - 0.032, 0.0)], 0.060, m, at=y - 0.030, bevel=0.004)
    p.box((-w, f, 0.110), (w, b, h - 0.012), m, bevel=0.007, segments=3)
    p.box((-w - 0.002, f - 0.022, h - 0.030), (w + 0.002, b, h), m, bevel=0.007, segments=3)
    y0, y1 = f - 0.018, f
    for a, c in ((-w + 0.004, -0.0015), (0.0015, w - 0.004)):
        p.box((a, y0, 0.122), (c, y1, h - 0.034), m, bevel=0.0055, segments=3)
        p.box((a + 0.085, y0 - 0.0022, 0.260), (c - 0.085, y0 + 0.002, h - 0.170), m, bevel=0.0022, segments=3)
    for s in (-1, 1):
        for z in (0.32, 0.98, 1.64):
            p.cylinder((s * (w - 0.001), y0 + 0.006, z - 0.04), (s * (w - 0.001), y0 + 0.006, z + 0.04), 0.006, "steel_bare", sides=14)
        for z0, z1 in ((0.22, 0.92), (1.02, 1.72)):
            lo, hi = sorted((s * w, s * (w + 0.003)))
            p.box((lo, -0.190, z0), (hi, 0.205, z1), m, bevel=0.0025, segments=3)
    p.box((0.030, y0 - 0.006, 0.985), (0.070, y0 + 0.001, 1.055), "home_chrome", bevel=0.004, segments=3)
    p.cylinder((0.050, y0, 1.020), (0.050, y0 - 0.026, 1.020), 0.011, "home_chrome", sides=20)
    rounded(p, (0.048, 0.0055, 0.011), 0.0052, "home_chrome", at=(0.083, y0 - 0.030, 1.020), step=0.012)
    p.cylinder((0.050, y0 - 0.001, 0.905), (0.050, y0 - 0.007, 0.905), 0.017, "home_chrome", sides=24)
    p.box((0.0484, y0 - 0.0085, 0.898), (0.0516, y0 - 0.006, 0.912), "iron_dark", bevel=0.0004)
    # On top: a lidded reed basket, a pothos, and a towel folded over the front edge.
    basket(p, (-0.300, 0.030, h + 0.001), 0.44, 0.34, 0.20, lid=True)
    clay_pot(p, (0.330, -0.010, h), 0.105, 0.150)
    pothos(p, (0.330, -0.010, h + 0.130), [[(0.03, -0.05, 0.05), (0.06, -0.24, 0.07), (0.09, -0.315, -0.08), (0.12, -0.320, -0.42)],
                                         [(-0.02, -0.05, 0.05), (-0.09, -0.24, 0.05), (-0.13, -0.315, -0.10), (-0.10, -0.320, -0.62)],
                                         [(0.05, 0.0, 0.05), (0.22, -0.03, 0.05), (0.300, -0.04, -0.10), (0.305, -0.06, -0.50)]], crown=22 + 14, r=0.13)
    fr = f - 0.026

    def towel(u, v):
        s = v * 0.92
        x = lerp(-0.180, 0.080, u) + 0.004 * wob(v * 6, seed=1)
        if s < 0.24:
            return (x, fr + 0.24 - s, h + 0.007 + 0.002 * wob(u * 3, s * 8, seed=2))
        q = s - 0.24
        k = min(1.0, q / 0.03)
        return (x + 0.012 * wob(q * 3, seed=6), fr - 0.004 * k - (0.006 + 0.007 * math.sin(u * 15 + q * 2)) * min(1, q / 0.2), h + 0.007 * (1 - k) - q)
    cloth(p, towel, 30, 70, "homeroom_gamcha", (1.0, 1.0), 0.0022)
    fringe(p, [Vector(towel(i / 26, 1.0)) for i in range(27)], 0.032)


# ------------------------------------------------------------ floor mat
@piece("kit.homeroom.mat_reed", pivot="floor centre", contact="200 x 95, 0.9 high")
def _(p):
    w, d = 1.00, 0.475

    def fn(u, v):
        x, y = lerp(-w + 0.012, w - 0.012, u), lerp(-d + 0.012, d - 0.012, v)
        return (x, y, 0.0062 + 0.0010 * wob(x, y, f=3) + 0.0035 * max(0, abs(x) / w - 0.9) * 10 * (0.5 + 0.5 * wob(y, f=2, seed=3)))
    cloth(p, fn, 60, 30, "homeroom_mat", (3.9, 1.85), 0.006)
    for a, b, c, e in ((-w, -d, w, -d + 0.028), (-w, d - 0.028, w, d), (-w, -d + 0.028, -w + 0.028, d - 0.028), (w - 0.028, -d + 0.028, w, d - 0.028)):
        rounded(p, ((c - a) / 2, (e - b) / 2, 0.0055), 0.005, "home_cotton_indigo", at=((a + c) / 2, (b + e) / 2, 0.0056), step=0.06, k=2)


import kit_homeroom_b  # noqa: E402,F401
