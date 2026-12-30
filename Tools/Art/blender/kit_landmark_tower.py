"""Round and square towers, belfry stages and small domes for the corner store and the curved mansions."""
import math

from kit_landmark_lib import PI, arc, make, op
from kit_landmark_parts import IRON, TRIM, architrave, band, column, cornice, dentils, dome, hang, keystone, modillion, pilaster, put_clock


def circle(cx, cy, r, n=48):
    return arc(cx, cy, r, 0, 360, n)[:-1]


def tuck(profile, d=.35):
    """A moulding round a tower of flat panels, carried back into the wall so no gap shows above or below it."""
    return [(-d, profile[0][1])] + list(profile) + [(-d, profile[-1][1])]


def round_floor(w, cx, cy, r, z0, z1, n, o, wall, trim=TRIM, start=0.0, paint=None, lit=.4, style="sash", solid=(), deep=.35, strips=None, key=True, bars=2):
    """One storey of a round tower as n flat panels, each with the opening o (made at x = 0). solid: panels hidden in the building behind."""
    for i in range(n):
        u0, u1 = (math.radians(start + 360 * (i + d) / n) for d in (0, 1))
        with w.front((cx + r * math.cos(u0), cy + r * math.sin(u0)), (cx + r * math.cos(u1), cy + r * math.sin(u1))) as L:
            if i in solid:
                w.wall(0, L, z0, z1, [], wall)
                continue
            a = dict(o, x=L / 2)
            w.wall(0, L, z0, z1, [a], wall, deep, trim)
            w.trim(a, architrave(.18, .07), trim)
            if key:
                keystone(w, a, .34, .22, .12, trim)
            hang(w, a, deep, lit, style=style, bars=bars, **(dict(paint=paint, leaves=w.pick.choice(((0, 0), (0, 0), (35, 35), (80, 80)))) if style == "louvre" else {}))
            if not w.far:
                w.box((a["x"] - a["w"] / 2 - .2, -.16, a["z"] - .16), (a["x"] + a["w"] / 2 + .2, .02, a["z"]), trim, .02, ("+y",))
                if strips:
                    pilaster(w, 0, strips, z0 + .2, z1 - .05, .12, trim, None, trim)


def belfry(w, cx, cy, z, r, h, dome_h, n=8, mat=TRIM, top="landmark_gilding", clocks=None, ribs=16, ball=True, turn=22.5, shell=True):
    """An open arcaded stage under a small dome. Returns the height of the tip. One can see through it; the ceiling is lit from below at night."""
    ring = circle(cx, cy, r, 32)
    w.sweep(ring, [(.30, z), (.30, z + .35), (.16, z + .45), (0, z + .5)], mat, True)
    z0, z1 = z + .5, z + h
    d = r * .17
    for i in range(n):
        u0, u1 = (math.radians(turn + 360 * (i + k) / n) for k in (0, 1))
        p0, p1 = ((cx + r * .94 * math.cos(u), cy + r * .94 * math.sin(u)) for u in (u0, u1))
        with w.front(p0, p1) as L:
            wide = L * .56
            o = op(L / 2, wide, z0 + .75, (z1 - z0) - 1.15 - wide / 2, wide / 2)
            w.wall(0, L, z0, z1, [o], mat, .3, mat)
            w.trim(o, architrave(.14, .06), mat)
            keystone(w, o, .30, .2, .1, mat)
            if not w.far:
                w.box((L / 2 - wide / 2 - .1, -.14, o["z"] - .14), (L / 2 + wide / 2 + .1, .1, o["z"]), mat, .02)
        i0, i1 = ((cx + (r * .94 - .34) * math.cos(u), cy + (r * .94 - .34) * math.sin(u)) for u in (u0, u1))
        with w.front(i1, i0) as L2:                                # the inner face, seen through the arches opposite
            w.wall(0, L2, z0, z1, [op(L2 / 2, wide, z0 + .75, (z1 - z0) - 1.15 - wide / 2, wide / 2)], mat, .02, mat)
        w.put(column(d, z1 - z0, "corinth", 0, mat), cx + r * 1.0 * math.cos(u0), cy + r * 1.0 * math.sin(u0), z0, math.degrees(u0) + 90)
    with w.at(cx, cy):
        w.poly([(r * math.cos(-PI * i / 12), r * math.sin(-PI * i / 12), z1 - .02) for i in range(24)], mat, (0, 1))
        w.lathe([(r * .92, z0 + .02), (.01, z0 + .03)], mat, 24)
    w.light("point", cx, cy, z0 + .4, 700, 2700, (0, 0, 1), 170, 6, "graze")
    ce = r * .34
    w.sweep(ring, [(-r * .2, z1), (.05, z1), (.05, z1 + ce * .5), (.0, z1 + ce * .55)], mat, True)
    w.sweep(ring, cornice(z1 + ce * .5, ce * .7, r * .20), mat, True)
    dentils(w, ring + ring[:1], z1 + ce * .54, .10, .13, .14, .26, mat)
    zb = z1 + ce * 1.2
    with w.at(cx, cy):
        w.lathe([(r * 1.0, zb - .1), (r * 1.0, zb + r * .20), (r * .96, zb + r * .24)], mat, 48)
        dome(w, r * .96, zb + r * .22, dome_h, top, ribs, top, r * .035, 2.25, 56)
        tip = zb + r * .22 + dome_h
        s = r * .16
        prof = [(s * 1.5, tip - s * .35), (s * 1.6, tip), (s * .8, tip + s * .5), (s * .6, tip + s * 1.3), (s * .9, tip + s * 1.5)]
        if ball:
            prof += [(s * 1.3 * math.sin(a), tip + s * 2.8 - s * 1.3 * math.cos(a)) for a in [PI * k / 8 for k in range(1, 8)]]
            prof += [(.03, tip + s * 4.2), (.001, tip + s * 5.0)]
        else:
            prof += [(s * .5, tip + s * 2.0), (.04, tip + s * 2.8), (.001, tip + s * 4.2)]
        w.lathe(prof, top, 20)
    if clocks:                                                     # dials in round-headed dormers at the foot of the dome
        for a in clocks:
            with w.at(cx, cy, 0, a + 90):
                q, zc, y = r * .34, zb + r * .52, -r * .95
                with w.at(0, y, zc):
                    ring2 = [(q * 1.22 * math.cos(PI * i / 16), q * 1.22 * math.sin(PI * i / 16)) for i in range(17)]
                    w.prism([(-q * 1.22, -r * .34), (q * 1.22, -r * .34)] + ring2, -.12, r * .4, mat)
                put_clock(w, q, 0, y - .14, zc)
    return tip + s * 5


def balcony(w, path, z, out=.75, h=1.0, mat=TRIM, rail=IRON, step=.13, brackets=.0):
    """A thin slab with an iron rail that follows a plan path (front of the wall)."""
    w.sweep(path, [(0, z - .22), (out * .82, z - .20), (out * .9, z - .10), (out, z - .08), (out, z), (0, z)], mat)
    if w.far:
        return
    from kit_landmark_lib import along
    from mathutils import Vector
    edge = []                                                      # the rail line, out - 6 cm in front of the wall
    n = len(path)
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(n - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        edge.append((p[0] + d.y * (out - .07), p[1] - d.x * (out - .07)))
    first, last = path[0], path[-1]
    whole = [(lerp2(first, edge[0], .1))] + edge + [(lerp2(last, edge[-1], .1))]
    for zz, t in ((z + h, .024), (z + h - .16, .010), (z + .07, .012)):
        w.tube([(x, y, zz) for x, y in whole], t, rail, 5)
    bar = make(f"railbar_{int(h * 100)}_{rail.split('_')[-1]}", lambda b: (b.box((-.007, -.007, 0), (.007, .007, h), rail, 0), b.box((-.022, -.012, h * .42), (.022, .012, h * .58), rail, .004)))
    for x, y, yaw in along(whole, step, step * .5):
        w.put(bar, x, y, z, yaw)
    if brackets:
        m = modillion(.14, .34, out * .8, mat)
        for x, y, yaw in along(path, brackets, brackets * .5):
            w.put(m, x, y, z - .60, yaw)


def lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
