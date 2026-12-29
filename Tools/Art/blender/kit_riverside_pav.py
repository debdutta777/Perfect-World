"""Riverside family, part 1b: the pillared pavilion and the banyan-on-masonry piece.

ESTIMATES, own design: no measured drawing of a small Hooghly ghat pavilion was found. General character only: rows of plain
classical columns carrying a flat roof, as described for the riverside memorial porches
(https://www.wikipedia.org/wiki/Prinsep_Ghat gives a 40 ft roof there; this pavilion is a small one, 5.65 m). Secular: no images.

Pavilion kit: plinth 12.4 x 6.8 m (top z = 0.45), 14 columns 3.90 m, roof piece. Placement: see PAVILION below; every piece's
pivot is at floor level on the pavilion's centre, columns on their own axis."""
import math

from mathutils import Vector

from kit_riverside import RENDER, finish, slabs, weeds, worn_tread
from kit_riverside_lib import Batch, Bins, cells, clamp, euler, grade, lerp, level_bricks, nz, paint_faces, spalled
from pwkit import piece

PLINTH, COL = 0.45, 3.90
XS = [-5.4, -3.24, -1.08, 1.08, 3.24, 5.4]
COLUMNS = [(x, y) for y in (-2.6, 2.6) for x in XS] + [(-5.4, 0.0), (5.4, 0.0)]


PLASTER = ["riverside_plaster_worn", "riverside_plaster_worn_1", "riverside_plaster_worn_2", "riverside_plaster_worn_3"]


def aged(seed, foot=1.0):
    """Rain runs and rising damp on the lime plaster; value for grade()."""
    return PLASTER, lambda c, n: (.35 + 1.5 * nz(c.x * 2.3 + seed, c.y * 2.3, c.z * .35) + .5 * nz(c.x * 7, c.y * 7 + seed, c.z * 1.1) + foot * 1.9 * clamp((.95 + .35 * nz(c.x * 3, c.y * 3, seed) - c.z) / .8))


def column(p, seed, loss, side):
    """Brick drum under lime plaster, Tuscan mouldings, slight swelling. The plaster goes first at the foot, where damp climbs, and on
    the side the weather comes from (side, degrees)."""
    def rad(z):
        t = clamp((z - .36) / (3.46 - .36))
        return lerp(.262, .218, t ** 1.7)
    b = Bins(p)
    b["riverside_stone"].block((-.36, -.36, 0), (.36, .36, .14), b=.014, step=.12, rough=.005)
    grade(p.lathe([(.0, .14), (.345, .14), (.360, .17), (.362, .20), (.345, .235), (.312, .245), (.312, .262), (.300, .275), (.285, .30), (.270, .335), (.262, .36), (.24, .37)],
                  "riverside_plaster_worn", sides=48), *aged(seed))
    p.lathe([(rad(.3) - .034, .30)] + [(rad(.36 + 3.1 * k / 8) - .034, .36 + 3.1 * k / 8) for k in range(9)] + [(.19, 3.50)], "riverside_mortar", sides=32)
    r = p.rng
    lean = math.radians(side)

    def lost(u, v):
        z = .36 + 3.1 * v
        a = 2 * math.pi * u
        c, s = math.cos(a), math.sin(a)
        n = .95 * nz(c * 1.1 + seed, s * 1.1, z * .8) + .34 * nz(c * 4 + seed, s * 4, z * 3.4) + .16 * nz(c * 11, s * 11 + seed, z * 11)
        low = clamp((1.15 - z) / .9)
        return n + loss * (.30 + .75 * low) + .22 * low + .16 * math.cos(a - lean) - .60

    def skin(u, v):
        a, z = 2 * math.pi * u, .36 + 3.1 * v
        R = rad(z) - .014 + .0035 * nz(math.cos(a) * 3, math.sin(a) * 3 + seed, z * 2.2)
        return (R * math.cos(a), R * math.sin(a), z)
    spalled(p, skin, 46, 88, (1.62, 3.1), "riverside_plaster_worn", lost, thickness=.014, out=lambda c: (c[0], c[1], 0), wrap=True, cracks=7, stain=aged(seed))
    n = 14
    for c in range(int(3.0 / .082)):  # bricks, laid only where they can be seen
        z = .40 + c * .082
        for k in range(n):
            u = ((k + .5 * (c % 2)) / n) % 1
            if max(lost((u + d) % 1, (z - .32) / 3.1) for d in (-.03, 0, .03)) > -.10:
                R = rad(z) - .016
                w = math.pi * R / n - .004
                b[r.choice(["riverside_brick_red", "riverside_brick_soot", "riverside_brick_dark"])].brick(
                    (R - .05, -w, z), (R - .003 + r.uniform(-.008, .003), w, z + .072), b=.008, rough=.003, m=euler((0, 0, 360 * u)), skip=("-x",))
    grade(p.lathe([(.18, 3.44), (.222, 3.44), (.243, 3.455), (.243, 3.485), (.222, 3.50), (.220, 3.60), (.235, 3.615), (.262, 3.655), (.285, 3.70), (.292, 3.735), (.292, 3.745), (.18, 3.75)],
                  "riverside_plaster_worn", sides=48), *aged(seed + 3))
    b["riverside_plaster_worn"].block((-.325, -.325, 3.745), (.325, .325, COL), b=.010, step=.12, rough=.004)
    b.done()


COLUMN = dict(size=(0.73, 0.73, 3.9), pivot="floor, centred")


@piece("kit.riverside.pavilion_column", **COLUMN)
def _(p):
    column(p, 3.3, .0, 200)


@piece("kit.riverside.pavilion_column_b", **COLUMN)
def _(p):
    column(p, 41.7, .12, 300)


@piece("kit.riverside.pavilion_column_worn", **COLUMN)
def _(p):
    column(p, 17.9, .42, 250)


@piece("kit.riverside.pavilion_column_worn_b", **COLUMN)
def _(p):
    column(p, 63.2, .30, 80)


@piece("kit.riverside.pavilion_plinth", size=(12.4, 7.5, 0.46), pivot="ground, centre of the pavilion")
def _(p):
    b = Bins(p)
    b["riverside_mortar"].block((-6.15, -3.35, 0), (6.15, 3.35, .36), b=.01)
    slabs(p, b, -6.2, 6.2, -3.4, 3.4, PLINTH, thick=.10, size=(.8, .85), step=.21)
    r = p.rng
    for (a, c, nrm, o) in (((-6.17, 3.352), (6.17, 3.352), 1, (0, 1, 0)), ((-6.152, -3.37), (-6.152, 3.37), 2, (-1, 0, 0)), ((6.152, -3.37), (6.152, 3.37), 3, (1, 0, 0)), ((-6.17, -3.352), (6.17, -3.352), 4, (0, -1, 0))):
        ln = math.dist(a, c)
        spalled(p, lambda u, v, a=a, c=c: (lerp(a[0], c[0], u), lerp(a[1], c[1], u), lerp(.005, .345, v)), int(ln / .055), 7, (ln, .34), "riverside_plaster_damp",
                lambda u, v, s=nrm, ln=ln: nz(u * ln * .8 + s * 11, v) + .4 * nz(u * ln * 3, v * 3, s) - .30, thickness=.018, out=o, stain=(RENDER, lambda c, n: 1.6 - 3 * c.z + 1.4 * nz(c.x * 1.3, c.y * 1.3, 4)))
    for i, (y, z) in enumerate(((-3.4, .30), (-3.75, .15))):  # two front steps
        x = -2.4 - .35 * i
        while x < 2.4 + .35 * i - .01:
            w = min(r.uniform(.8, 1.3), 2.4 + .35 * i - x)
            if 2.4 + .35 * i - x - w < .4:
                w = 2.4 + .35 * i - x
            b["riverside_stone"].tone = r.gauss(0, .35)
            b["riverside_stone"].block((x + .004, y - .35, z - .15 if i == 0 else 0), (x + w - .004, y + .03, z), b=.013, step=.09, rough=.005, warp=worn_tread(y - .35, z, .03))
            x += w
    b["riverside_mortar"].block((-2.38, -3.70, .0), (2.38, -3.38, .16), b=.005)
    finish(p, b, 0, 0)


@piece("kit.riverside.pavilion_roof", size=(12.2, 6.64, 1.91), pivot="ground, centre of the pavilion")
def _(p):
    """Entablature, five shallow brick vaults on iron joists, a flat lime-terraced roof with parapet and spouts."""
    z0 = PLINTH + COL
    X, Y = 5.72, 2.92
    # beams over the columns: brick core with a plaster skin
    for y in (-2.6, 2.6):
        p.box((-X + .02, y - .30, z0), (X - .02, y + .30, z0 + .50), "riverside_brick_core", bevel=.01)
    for x in (-5.4, 5.4):
        p.box((x - .30, -2.3, z0), (x + .30, 2.3, z0 + .50), "riverside_brick_core", bevel=.01)
    r = p.rng
    q = .018
    faces = [((-X + q, -Y + q), (X - q, -Y + q), 1, (0, -1, 0)), ((X - q, -Y + q), (X - q, Y - q), 2, (1, 0, 0)), ((X - q, Y - q), (-X + q, Y - q), 3, (0, 1, 0)), ((-X + q, Y - q), (-X + q, -Y + q), 4, (-1, 0, 0))]
    for a, c, s, o in faces:
        ln = math.dist(a, c)
        spalled(p, lambda u, v, a=a, c=c: (lerp(a[0], c[0], u), lerp(a[1], c[1], u), lerp(z0 + .004, z0 + .505, v)), int(ln / .045), 11, (ln, .5), "riverside_plaster_worn",
                lambda u, v, s=s, ln=ln: nz(u * ln * .7 + s * 13, v * .8) + .45 * nz(u * ln * 3, v * 2.4, s) + .22 * (.5 - v) - .46, thickness=.018, out=o, cracks=9, stain=aged(s * 5, 0))
    for a, c, s in (((-5.1, -2.3), (5.1, -2.3), 5), ((5.1, 2.3), (-5.1, 2.3), 6), ((-5.1, 2.3), (-5.1, -2.3), 7), ((5.1, -2.3), (5.1, 2.3), 8)):
        ln = math.dist(a, c)
        p.box((min(a[0], c[0]) - .008, min(a[1], c[1]) - .008, z0 + .003), (max(a[0], c[0]) + .008, max(a[1], c[1]) + .008, z0 + .49), "riverside_plaster_worn", bevel=.004)
    for y in (-2.6, 2.6):  # plastered soffits
        p.box((-X + .012, y - .306, z0 - .006), (X - .012, y + .306, z0 + .03), "riverside_plaster_worn", bevel=.006)
    for x in (-5.4, 5.4):
        p.box((x - .306, -2.3, z0 - .0055), (x + .306, 2.3, z0 + .03), "riverside_plaster_worn", bevel=.006)

    # cornice run round as one mitred moulding
    prof = [(.0, .50), (.045, .50), (.045, .535), (.075, .55), (.09, .585), (.13, .62), (.21, .64), (.33, .645), (.34, .66), (.34, .72), (.365, .735), (.38, .765), (.38, .785), (.0, .82)]
    b = Batch(p, "riverside_plaster_worn", 35)
    n = 26
    loops = []
    for o, z in prof:
        ring = []
        for (x0, y0), (x1, y1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            for k in range(n):
                t = k / n
                q = Vector((lerp(x0, x1, t) * (X + o), lerp(y0, y1, t) * (Y + o), z0 + z))
                q.z += .008 * nz(q.x * .5, q.y * .5)
                if o > .3:  # a chipped edge
                    q.z += .03 * max(0, nz(q.x * 1.9, q.y * 1.9, 4) - .35)
                ring.append(b.bm.verts.new(q))
        loops.append(ring)
    m = len(loops[0])
    run = 0
    for j in range(len(loops) - 1):
        dv = math.dist(prof[j], prof[j + 1])
        for k in range(m):
            k2 = (k + 1) % m
            f = b.bm.faces.new((loops[j][k], loops[j][k2], loops[j + 1][k2], loops[j + 1][k]))
            for loop, (uu, vv) in zip(f.loops, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1))):
                loop[b.uv].uv = (uu * .35, run + vv * dv)
        run += dv
    grade(b.done(), PLASTER, lambda c, n: .4 + 1.7 * nz(c.x * 1.9, c.y * 1.9, c.z * .4) + .8 * nz(c.x * 7, c.y * 7, c.z))
    # ceiling: iron joists across the short span, vault crowns between
    b = Bins(p)
    xs = [lerp(-5.1, 5.1, k / 6) for k in range(7)]
    for x in xs[1:-1]:
        for lo, hi in (((x - .06, -2.32, z0 + .24), (x + .06, 2.32, z0 + .252)), ((x - .006, -2.32, z0 + .25), (x + .006, 2.32, z0 + .42))):
            b["riverside_iron_rust"].block(lo, hi, b=.002)
    for k in range(6):
        a, c = xs[k], xs[k + 1]
        hw, rise = (c - a) / 2, .15

        def vault(u, v, a=a, c=c):
            s = 2 * u - 1
            return (lerp(a, c, u), lerp(-2.32, 2.32, v), z0 + .262 + rise * (1 - s * s) + .004 * nz(u * 4 + k, v * 9))
        ob = p.sheet(vault, *((26, 60) if k in (1, 4) else (14, 30)), "riverside_plaster_worn", (c - a, 4.64), thickness=.02)
        if k in (1, 4):  # plaster has dropped off part of two vaults
            paint_faces(ob, ["riverside_plaster_worn", "riverside_brick_core"], lambda c, k=k: 1 if nz(c.x * 1.3, c.y * .9, k) + .4 * nz(c.x * 5, c.y * 5) > .40 else 0)
    # roof terrace and parapet
    p.box((-X + .05, -Y + .05, z0 + .46), (X - .05, Y - .05, z0 + .80), "riverside_plaster_damp", bevel=.01)
    drip = lambda c, n: .2 + 1.9 * nz(c.x * 1.7, c.y * 1.7, c.z * .3) + .8 * nz(c.x * 6, c.y * 6, c.z * .8) + (.7 if n.z < -.5 else 0)
    top = z0 + 1.22
    for y in (-1, 1):
        grade(cells(p, p.box((-X, y * (Y - .11) - .11, z0 + .78), (X, y * (Y - .11) + .11, top), "riverside_plaster_worn", bevel=.012), (0, .12), (2, .11)), PLASTER, drip)
    for x in (-1, 1):
        grade(cells(p, p.box((x * (X - .11) - .11, -Y + .22, z0 + .78), (x * (X - .11) + .11, Y - .22, top - .003), "riverside_plaster_worn", bevel=.012), (1, .12), (2, .11)), PLASTER, drip)
    for lo, hi in (((-X - .05, -Y - .05), (X + .05, -Y + .27)), ((-X - .05, Y - .27), (X + .05, Y + .05)), ((-X - .05, -Y + .27), (-X + .27, Y - .27)), ((X - .27, -Y + .27), (X + .05, Y - .27))):
        b["riverside_plaster_damp"].block((*lo, top - .002), (*hi, top + .07), b=.018, step=.3, rough=.007, freq=3)
    for x in (-4.3, -1.4, 1.4, 4.3):
        b["riverside_iron_rust"].tube([(x, -Y + .3, z0 + .86), (x, -Y - .42, z0 + .83)], .045, sides=14)
    b.done()
    level_bricks(p)
    weeds(p, [(5.3, -2.97, top + .06), (5.42, -2.90, top + .06), (-3.1, -3.1, z0 + .80), (-3.0, -3.0, z0 + .81), (2.4, -3.0, z0 + .81)], size=.24)


# ------------------------------------------------------------ banyan over masonry
def root_path(rng, start, length, surface, wander=.16, step=.075, pull=-1.0):
    """A root feeling its way down a face. surface(x, z) returns the face's y."""
    x, z = start
    vx, pts = rng.uniform(-.5, .5), []
    s1 = rng.random() * 50
    for i in range(int(length / step)):
        vx += (nz(s1, i * .11) * 1.1 - vx * .22) * wander * 2
        d = math.hypot(vx, 1.0)
        x += vx / d * step
        z += pull / d * step
        pts.append((x, surface(x, z), z))
    return pts


@piece("kit.riverside.banyan_wall", size=(3.73, 3.08, 5.52), pivot="floor, centre of the wall's front face")
def _(p):
    """A young banyan has split an old boundary wall: laid bricks, a leaning crack, roots over both faces, trunk and crown."""
    r = p.rng
    b = Bins(p)
    T = .42

    def top(x):
        return 2.55 - .75 * clamp((abs(x + .1) - .75) / 1.2) ** 1.1 + .22 * nz(x * 1.7, 3) - (.5 if abs(x - .32) < .12 else 0)
    def lost(u, v):
        x, h = lerp(-1.84, 1.84, u), lerp(0, 2.4, v)
        return .9 * nz(u * 2.6, v * 1.7, 4) + .34 * nz(u * 8, v * 7, 1) + .14 * nz(u * 25, v * 20, 2) + 1.25 * (v - .42) + (1 if h > top(x) - .16 else 0) - .02
    c = 0
    z = 0.0
    while z < 2.9:
        k = 0
        x = -1.85 - (.125 if c % 2 else 0)
        while x < 1.85:
            w = .245
            if z + .07 < top(x + .12):
                split = .055 * clamp((z - .5) / 1.9) * (1 if x > .32 else -1) * math.exp(-abs(x - .32) * .9)
                for y0, y1, face in ((0, .118, 1), (T - .118, T, -1)):
                    if face > 0 and max(lost((x + d + 1.84) / 3.68, clamp((z + e) / 2.4)) for d in (0, .12, .24) for e in (0, .07)) < -.10:
                        continue  # under sound plaster
                    edge = top(x + .12) - z < .2
                    b[r.choice(["riverside_brick_red", "riverside_brick_red", "riverside_brick_soot", "riverside_brick_dark"])].brick(
                        (max(x, -1.85) + split, y0 + r.uniform(-.005, .005), z), (min(x + w - .010, 1.85) + split, y1, z + .070), b=.009, rough=.004, skip=() if edge else ("+y",) if face > 0 else ("-y",),
                        rot=(r.uniform(-1, 1) * (4 if edge else .5), r.uniform(-1, 1) * (4 if edge else .5), r.uniform(-1, 1) * (8 if edge else .6)))
            x += w
        z += .080
        c += 1
    n = 44  # mortar heart, kept inside the brick outline
    pts = [(-1.84, .0)] + [(lerp(-1.84, 1.84, i / n), max(.1, top(lerp(-1.84, 1.84, i / n)) - .10)) for i in range(n + 1)] + [(1.84, .0)]
    p.extrude(pts, T - .024, "riverside_mortar", plane="xz", at=.012, bevel=0)
    spalled(p, lambda u, v: (lerp(-1.84, 1.84, u), .004, lerp(.0, 2.4, v)), 92, 60, (3.7, 2.4), "riverside_plaster_damp", lost, thickness=.020, cracks=9,
            stain=(RENDER, lambda c, n: 1.7 - 1.5 * c.z + 1.5 * nz(c.x * 1.2, c.z * .8, 7)))
    bark = b["riverside_bark"]
    N = Vector((0, 1, 0))
    for side, count in ((-1, 11), (1, 7)):
        def face(x, z, side=side):
            t = top(x) - .02
            if z > t:  # over the broken top
                return (.0 if side < 0 else T) + side * -.02 + (z - t) * .25 * -side
            return (-.035 if side < 0 else T + .02)
        for i in range(count):
            x0 = -.05 + r.uniform(-.55, .55) + (i - count / 2) * .07
            L = r.uniform(1.9, 2.75)
            R = r.uniform(.030, .072) * (1 if i % 3 else 1.35)
            path = root_path(r, (x0 * .55, 2.62), L, face)
            path = [q for q in path if q[2] > -.05]
            m = len(path)
            rad = [R * (1 - .72 * k / m) * (1 + .16 * nz(k * .16, i * 3)) for k in range(m)]
            bark.tube([(-.05, T / 2, 3.0), (lerp(-.05, path[0][0], .6), lerp(T / 2, path[0][1], .6), 2.86)] + path, [R * 1.3, R * 1.15] + rad, sides=8)
            for _ in range(3):  # side roots
                k = r.randrange(m // 5, max(m // 5 + 1, int(m * .8)))
                q = path[k]
                sub = root_path(r, (q[0], q[2]), r.uniform(.4, 1.3), face, wander=.4)
                sub = [s for s in sub if s[2] > -.03]
                if len(sub) > 3:
                    bark.tube([q] + sub, [rad[k] * .55 * (1 - .8 * j / (len(sub) + 1)) for j in range(len(sub) + 1)], sides=5)
        for i in range(5):  # roots that run out over the ground
            a = math.radians(-90 + (i - 2) * 26) if side < 0 else math.radians(90 + (i - 2) * 26)
            y0 = -.05 if side < 0 else T + .03
            x0 = (i - 2) * .30
            bark.tube([(x0 - .04, y0, .62), (x0 - .01, y0, .36), (x0, y0, .16), (x0 + .12 * math.cos(a), y0 + .12 * math.sin(a), .04)] +
                      [(x0 + d * math.cos(a) + .05 * nz(d * 4, i), y0 + d * math.sin(a), .022 - .03 * d) for d in (.25, .4, .55, .75, .95)],
                      [.012, .034, .05, .05, .044, .036, .028, .018, .008], sides=8)
    # trunk of several fused stems, then branching crown
    tips, limbs = [], []

    def grow(q, d, R, L, depth):
        n = max(3, int(L / .17))
        pts, rad = [q], [R]
        for k in range(n):
            d = (d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.35, .6))) * .15).normalized()
            q = q + d * (L / n)
            pts.append(q)
            rad.append(R * (1 - .42 * (k + 1) / n))
        bark.tube(pts, rad, sides=12 if depth == 0 else 8 if depth < 2 else 5)
        if depth:
            limbs.extend(zip(pts[1:], rad[1:]))
        if depth >= 3:
            tips.extend(pts[1:])
        if depth >= 4:
            return
        for k in range(3 if depth < 2 else 2):
            a = r.uniform(0, 2 * math.pi)
            side = (d + Vector((math.cos(a), math.sin(a), r.uniform(-.1, .45))) * r.uniform(.6, 1.05)).normalized()
            grow(pts[-1 - (k and r.randrange(0, 2))], side, rad[-1] * .76, L * r.uniform(.60, .80), depth + 1)
    for dx, dy, R in ((-.05, .20, .135), (.12, .24, .085), (-.18, .16, .075)):
        grow(Vector((dx, dy, 2.35)), Vector((dx * 1.2, -.12 + dy * .3, 1)).normalized(), R, 1.1, 0 if R > .1 else 1)
    for q, R in r.sample([x for x in limbs if x[1] > .010 and x[0].z > 3.1], 17):  # aerial roots, each from inside a real branch
        L = min(r.uniform(.4, 1.5), q.z - 2.7)
        w = .06 * nz(L * 9, q.x)
        bark.tube([q, q + Vector((w * .3, 0, -R - L * .25)), q + Vector((w * .6, .01, -L * .6)), q + Vector((w, .02, -L))], [min(R * .8, .010), .008, .006, .002], sides=5)
    leaves = {m: Batch(p, m, 60) for m in ("riverside_leaf", "riverside_leaf_new")}
    for q in tips:  # leafy twigs all round, so the crown closes
        for _ in range(2):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.35, .7))).normalized()
            L = r.uniform(.14, .34)
            e = q + d * L + Vector((0, 0, -.04))
            bark.tube([q, e], [.0045, .002], sides=3, cap=False)
            for k in range(6):
                a = k * 2.4
                o = d.orthogonal().normalized()
                o = o * math.cos(a) + d.cross(o) * math.sin(a)
                leaves["riverside_leaf_new" if k == 5 and r.random() < .45 else "riverside_leaf"].leaf(q.lerp(e, .25 + .15 * k), o + d * .55 + Vector((0, 0, -.25)), r.uniform(.10, .16), width=.56)
    for lf in leaves.values():
        lf.done(closed=False)
    b.done()
