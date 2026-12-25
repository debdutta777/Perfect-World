"""Shapes shared by the school and the awakening hall families (kit_school, kit_school_b, kit_hall). Registers no piece."""
import math

import bmesh
from mathutils import Vector


def strands(p, lines, radius, mat, sides=5, closed=False):
    """Many thin round strands in one mesh: nets, cane, cords, scratches, printed lines. Much cheaper than one tube each."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    for pts in lines:
        pts = [Vector(q) for q in pts]
        n = len(pts)
        rings, run, normal = [], 0.0, None
        for i, q in enumerate(pts):
            a = pts[i - 1] if i or closed else q
            b = pts[(i + 1) % n] if i < n - 1 or closed else q
            t = (b - a).normalized()
            if normal is None:
                normal = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
            normal = (normal - t * normal.dot(t)).normalized()
            side = t.cross(normal)
            run += (q - pts[i - 1]).length if i else 0.0
            rings.append(([bm.verts.new(q + (normal * math.cos(k * math.tau / sides) + side * math.sin(k * math.tau / sides)) * radius)
                           for k in range(sides)], run))
        for j in range(n if closed else n - 1):
            (ra, ua), (rb, ub) = rings[j], rings[(j + 1) % n]
            for k in range(sides):
                m = (k + 1) % sides
                f = bm.faces.new((ra[k], ra[m], rb[m], rb[k]))
                for loop, uv in zip(f.loops, ((k, ua), (k + 1, ua), (k + 1, ub), (k, ub))):
                    loop[layer].uv = (uv[0] * radius * math.tau / sides, uv[1])
        if not closed:
            bm.faces.new(rings[0][0])
            bm.faces.new(rings[-1][0])
    return p._add(bm, mat, 0, 1, 80, None, None, None, 0.0)


def bent(points, r, n=5, closed=False):
    """A polyline with its corners rounded to radius r, as a bender leaves a pipe."""
    pts = [Vector(q) for q in points]
    out = [] if closed else [pts[0]]
    for i in range(0 if closed else 1, len(pts) if closed else len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        d1, d2 = (a - b), (c - b)
        k = min(r, d1.length * 0.48, d2.length * 0.48)
        s, e = b + d1.normalized() * k, b + d2.normalized() * k
        for j in range(n + 1):
            t = j / n
            out.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t ** 2)
    if not closed:
        out.append(pts[-1])
    return out


def pipe(p, points, radius, mat, bend=0.04, sides=12, closed=False):
    return p.tube(bent(points, bend, closed=closed), radius, mat, sides=sides, closed=closed)


def bolt(p, at, axis, mat="iron_dark", r=0.006, h=0.004):
    a = Vector(at)
    return p.cylinder(a, a + Vector(axis) * h, r, mat, sides=10, bevel=min(0.0012, h * 0.4))


def circle(cx, cy, r, n=20, a0=0.0, a1=math.tau):
    full = abs(a1 - a0 - math.tau) < 1e-6
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / (n if full else n - 1)), cy + r * math.sin(a0 + (a1 - a0) * i / (n if full else n - 1))) for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def boards(p, x0, x1, ys, z0, z1, mats, bevel=0.004, gap=0.0015):
    """Planks lying along X between consecutive ys; heights agree to the millimetre because hands rest on them."""
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        m = mats[i % len(mats)] if isinstance(mats, (list, tuple)) else mats
        p.box((x0 + p.rng.uniform(0, 0.002), a + gap, z0), (x1 - p.rng.uniform(0, 0.002), b - gap, z1), m, bevel=bevel, segments=3, grain="x")


def panel_front(p, x0, x1, z0, z1, y, n, mat, field=None, depth=0.022, stile=0.07, facing=-1):
    """A frame-and-panel face: stiles, rails and n fielded panels. y is the outer face; it looks to -Y (facing=-1) or +Y."""
    def bx(a, b, c, d, f0, f1, m, bev, g):
        ya, yb = sorted((y - facing * f0, y - facing * f1))
        p.box((a, ya, c), (b, yb, d), m, bevel=bev, grain=g)
    w = (x1 - x0 - stile) / n
    for i in range(n + 1):
        bx(x0 + i * w, x0 + i * w + stile, z0, z1, 0.0, depth, mat, 0.003, "z")
    for i in range(n):
        a, b = x0 + i * w + stile, x0 + (i + 1) * w
        bx(a, b, z0, z0 + stile, 0.001, depth, mat, 0.003, "x")
        bx(a, b, z1 - stile, z1, 0.001, depth, mat, 0.003, "x")
        bx(a - 0.004, b + 0.004, z0 + stile - 0.004, z1 - stile + 0.004, 0.012, depth - 0.002, field or mat, 0.0, "x" if b - a > z1 - z0 else "z")
        bx(a + 0.035, b - 0.035, z0 + stile + 0.035, z1 - stile - 0.035, 0.005, 0.0135, field or mat, 0.006, "x" if b - a > z1 - z0 else "z")


def run(p, outline, x0, x1, mat, smooth=40):
    """Sweeps a (y, z) section along X with plain ends, so a module meets the next one without a groove."""
    return p.extrude(outline, x1 - x0, mat, plane="yz", at=x0, bevel=0.0, smooth=smooth)


def soft(pts, r=0.008, n=3):
    """Rounds every corner of a 2D outline."""
    return [(v.x, v.y) for v in bent([(a, b, 0) for a, b in pts], r, n=n, closed=True)]
