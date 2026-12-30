"""Pieces shared by the landmarks: windows, shutters, columns, capitals, railings, brackets, figures, lamps. See kit_landmark_lib.py.

Every function returns the name of a piece and registers its builder the first time, so a size used 200 times is one mesh. Wall pieces
have their origin at the bottom centre of the opening, front to -Y. Glass and glowing parts are always pieces of their own.
"""
import math

from mathutils import Matrix

from kit_landmark_lib import PI, along, lerp, make, op, rim

TRIM, WHITE, RED = "landmark_dressing", "landmark_white", "landmark_brick_red"
IRON, IRON_WHITE, GREEN, TEAK = "renew_iron_paint", "renew_iron_white", "renew_shutter_leaf", "renew_teak_oiled"
GLASS, GOLD, GLOBE = "renew_glass_old", "landmark_gilding", "landmark_lamp_globe"


def cm(*v):
    return "x".join(str(int(round(a * 100))) for a in v)


# ------------------------------------------------------------ profiles: [(out, z)] for sweep, [(away, ahead)] for trim
def cornice(z, h, d):
    """Bed mould, soffit, corona and gutter mould. The step under the corona is what throws the shadow."""
    p = ((0, 0), (.10, 0), (.10, .10), (.17, .20), (.26, .26), (.28, .38), (.84, .40), (.84, .44), (.80, .44), (.80, .45), (.88, .45), (.88, .68), (.92, .70), (.95, .80), (1, .88), (1, .97), (.97, 1), (0, 1.04))
    return [(a * d, z + b * h) for a, b in p]


def band(z, h, d):
    p = ((0, 0), (.45, .06), (.5, .3), (.85, .42), (1, .5), (1, .86), (.94, .92), (0, 1))
    return [(a * d, z + b * h) for a, b in p]


def plinth(z, h, d):
    return [(d, z), (d, z + h * .82), (d * .8, z + h * .9), (d * .3, z + h * .96), (0, z + h)]


def architrave(w, a):
    return [(0, 0), (0, a * .7), (w * .45, a * .7), (w * .5, a * .85), (w * .85, a * .9), (w * .9, a * 1.2), (w, a * 1.2), (w, 0)]


# ------------------------------------------------------------ small helpers that draw into a Mesh
def bar(b, p, q, half, y0, y1, mat):
    """A flat bar in the plane of the wall from p to q, both (x, z)."""
    dx, dz = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dz)
    nx, nz = -dz / n * half, dx / n * half
    b.prism([(p[0] - nx, p[1] - nz), (q[0] - nx, q[1] - nz), (q[0] + nx, q[1] + nz), (p[0] + nx, p[1] + nz)], y0, y1, mat, back=True)


def spiral(cx, cz, r0, r1, a0, turns, n=18):
    return [(cx + lerp(r0, r1, i / n) * math.cos(a0 + turns * 2 * PI * i / n), cz + lerp(r0, r1, i / n) * math.sin(a0 + turns * 2 * PI * i / n)) for i in range(n + 1)]


def keystone(b, o, h=0.55, w=0.30, ahead=0.16, mat=TRIM, drop=0.05):
    if b.far:
        return
    z = o["z"] + o["h"] + o["rise"] - drop
    b.prism([(o["x"] - w * .38, z), (o["x"] + w * .38, z), (o["x"] + w * .55, z + h), (o["x"] - w * .55, z + h)], -ahead, 0.02, mat)


def rustic(b, x0, x1, z0, z1, mat, course=0.52, ahead=0.06, y=0.0):
    """Channelled courses of stucco over a pier."""
    if b.far:
        return
    n = max(1, round((z1 - z0) / course))
    s = (z1 - z0) / n
    for i in range(n):
        b.box((x0, y - ahead, z0 + i * s + .02), (x1, y + .02, z0 + (i + 1) * s - .02), mat, .022, ("+y",))


def dentils(b, path, z, w, h, d, step, mat, out=0.0):
    if b.far:
        return
    for x, y, yaw in along(path, step, step / 2):
        with b.at(x, y, z, yaw):
            b.box((-w / 2, -out - d, 0), (w / 2, -out, h), mat, 0, ("+y", "+z"))


def rail(b, path, z, h=1.05, mat=TRIM, step=0.30, pier=3.4, thick=0.15, closed=False, piers=True):
    """A stone balustrade along a plan path."""
    t = thick
    if b.far:
        b.sweep(path, [(t, z), (t, z + h), (-t, z + h), (-t, z)], mat, closed)
        return
    b.sweep(path, [(t, z), (t, z + .16), (t * .8, z + .2), (-t * .8, z + .2), (-t, z + .16), (-t, z)], mat, closed)
    b.sweep(path, [(t * .8, z + h - .2), (t * 1.05, z + h - .17), (t * 1.05, z + h - .04), (t * .7, z + h), (-t * .7, z + h), (-t * 1.05, z + h - .04), (-t * 1.05, z + h - .17), (-t * .8, z + h - .2), (t * .8, z + h - .2)], mat, closed)
    path = list(path) + ([path[0]] if closed else [])
    bal = baluster(h - .4, mat)
    for x, y, yaw in along(path, step, step * .6):
        b.put(bal, x, y, z + .2, yaw)
    if piers:
        for x, y, yaw in along(path, pier, 0.0):
            with b.at(x, y, z, yaw):
                b.box((-.2, -t - .05, 0), (.2, t + .05, h + .05), mat, .02)


# ------------------------------------------------------------ windows
def _frame(b, w, h, rise, wood, bars, fan=True, y=0.0, stile=0.07):
    if wood == TEAK:                                               # oiled teak is shown: a stouter frame and two more upright bars
        stile = 0.10
        for s in (-1, 1):
            b.box((s * w * .26 - .016, y + .012, stile), (s * w * .26 + .016, y + .06, h - .05), wood, .005)
    o = op(0, w, 0, h, rise)
    b.prism(rim(o)[::-1], y, y + .09, wood, [rim(o, -stile, foot=-stile)[::-1]])
    if rise > 0 or fan:
        b.box((-w / 2 + .04, y - .015, h - .05), (w / 2 - .04, y + .08, h + .03), wood, .008)
    b.box((-stile * .5, y + .005, stile), (stile * .5, y + .07, h - .05), wood, .008)
    for z in bars:
        b.box((-w / 2 + stile, y + .012, z - .018), (w / 2 - stile, y + .06, z + .018), wood, .005)
    if rise > 0:
        a = w / 2 - stile
        for k in range(1, 6):
            t = PI * k / 6
            bar(b, (a * .30 * math.cos(t), h + .03 + rise * .3 * math.sin(t)), (a * math.cos(t), h + (rise - stile) * math.sin(t)), .014, y + .015, y + .055, wood)
        ring = [(a * .32 * math.cos(PI * i / 10), h + .03 + rise * .32 * math.sin(PI * i / 10)) for i in range(11)]
        for p, q in zip(ring, ring[1:]):
            bar(b, p, q, .014, y + .013, y + .058, wood)


def _leaf(b, w, h, angle, side, mat, y=0.0, pitch=0.075):
    """A louvred leaf hung on its outer edge, swung angle degrees towards the street. side: -1 left, 1 right."""
    with b.at(side * (w + .012), y, 0, side * angle):
        x0, x1 = (0, w) if side < 0 else (-w, 0)
        for a, c in ((x0, x0 + .075), (x1 - .075, x1)):
            b.box((a, -.022, 0), (c, .022, h), mat, .006)
        for z, t in ((0, .13), (h * .46, .09), (h - .1, .1)):
            b.box((x0 + .07, -.02, z), (x1 - .07, .02, z + t), mat, .005)
        n = int((h - .36) / pitch)
        for i in range(n):
            z = .16 + i * (h - .30) / n
            if abs(z - h * .46 - .045) < .075:
                continue
            with b.at(m=Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(-52), 4, "X")):
                b.box((x0 + .07, -.036, -.006), (x1 - .07, .036, .006), mat, 0, ("-x", "+x"))
        b.box((x0 + (x1 - x0) / 2 - .008, -.05, .2), (x0 + (x1 - x0) / 2 + .008, -.036, h - .16), mat, 0)


def window(w, h, rise=0.0, style="sash", wood=TEAK, paint=GREEN, leaves=(0, 0), bars=3, fan=GLASS):
    """style sash: glazed casements. louvre: two louvred leaves at the given angles, casements behind if they stand open.
    Returns [(piece, depth)]: the joinery and, apart from it, the glass."""
    size, wood_id, paint_id = cm(w, h, rise), wood.split("_")[-1], paint.split("_")[-1]
    grid = [h * (i + 1) / (bars + 1) for i in range(bars)]
    out = [(make(f"window_{size}_{wood_id}{bars}", lambda b: _frame(b, w, h, rise, wood, grid)), 0.0)]
    if style == "louvre":
        a, c = leaves
        fixed = lambda b: (_leaf(b, w / 2 - .012, h - .03, a, -1, paint, -.03), _leaf(b, w / 2 - .012, h - .03, c, 1, paint, -.03))
        out.append((make(f"shutter_{cm(w, h)}_{paint_id}_{a}_{c}", fixed), 0.0))
    o = op(0, w, 0, h, rise)
    if style == "sash" or max(leaves) > 5:
        out.append((make(f"glass_{size}", lambda b: b.poly([(x, 0, z) for x, z in rim(o, -.05, foot=-.05)][::-1], GLASS)), .05))
    elif rise > 0:
        half = op(0, w, h, 0, rise)
        out.append((make(f"glassfan_{size}_{fan.split('_')[-1]}", lambda b: b.poly([(x, 0, z) for x, z in rim(half, -.05, foot=-.04)][::-1], fan)), .05))
    return out


def hang(b, o, y, lit=0.35, **more):
    """Hangs a window in an opening whose jambs end at depth y, with the room card behind it."""
    if b.far:
        return
    for name, dy in window(o["w"], o["h"], o["rise"], **more):
        b.put(name, o["x"], y - .13 + dy, o["z"], group="glass" if name.startswith("glass") else "")
    b.room(o, y - .005, lit)


# ------------------------------------------------------------ columns
def _abacus(b, a, z, h, dip, mat):
    ring = []
    for k in range(4):
        with_a = k * PI / 2
        for i in range(8):
            t = -1 + 2 * i / 8
            x, y = a * (1 - dip * (1 - t * t)), a * t
            ring.append((x * math.cos(with_a) - y * math.sin(with_a), x * math.sin(with_a) + y * math.cos(with_a)))
    us = [i * a / 4 for i in range(len(ring) + 1)]
    b.grid([[(x * s, y * s, z + dz) for x, y in ring] for s, dz in ((.86, 0), (.93, h * .3), (.93, h * .45), (1, h * .6), (1, h))], mat, us, [0, .3 * h, .5 * h, .7 * h, h], True)
    b.poly([(x, y, z + h) for x, y in ring], mat, (0, 1))
    b.poly([(x * .86, y * .86, z) for x, y in ring][::-1], mat, (0, 1))


def corinth(b, d, mat, side=1.0):
    """A leafy capital, 1.12 d high, on a shaft whose top is 0.84 d wide."""
    if mat == TRIM:                                                # the carved one; the old plain one stays for the far smaller houses
        import kit_landmark_sculpt
        return kit_landmark_sculpt.corinthian(b, d, mat, d > .6)
    r = .42 * d
    b.lathe([(r * .8, -.002), (r * 1.0, 0), (r * 1.1, .01 * d), (r * 1.1, .05 * d), (r * .98, .07 * d), (r * .98, .5 * d), (r * 1.1, .85 * d), (r * 1.34, .97 * d)], mat, 24)
    nj, ni = (8, 5) if d > .6 else (6, 3)                          # small capitals need fewer points
    for row, (n, h, turn, r0) in enumerate(((8, .46, 0, 1.0), (8, .80, .5, 1.0))):
        for k in range(n):
            a0, rows, back = 2 * PI * (k + turn) / n, [], []
            for j in range(nj):
                v = j / (nj - 1)
                wide = (.40 + .30 * math.sin(PI * min(1, v * 1.15)) - .32 * v ** 3) * (1 + .16 * math.sin(v * 5 * PI)) * (PI / n) * 1.45
                reach = r * (r0 + .07 + .10 * v + .42 * v ** 5)
                z = .07 * d + h * d * (v - .16 * max(0, v - .72) / .28 * v)
                line = []
                for i in range(ni):
                    u = -1 + 2 * i / (ni - 1)
                    rr = reach + r * (.05 * (1 - abs(u)) - .05 * u * u)
                    line.append((rr * math.cos(a0 + u * wide), rr * math.sin(a0 + u * wide), z - .03 * d * u * u))
                rows.append(line)
                edge = lambda i: 1.0 if i in (0, ni - 1) or j == nj - 1 else .955      # the back meets the front along the leaf's edge
                back.append([(x * edge(i), y * edge(i), zz) for i, (x, y, zz) in enumerate(line)][::-1])
            us, vs = [i * d * .06 for i in range(ni)], [j * d * .07 for j in range(nj)]
            b.grid(rows, mat, us, vs)
            b.grid(back, mat, us, vs)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        pts = [(.36 * d + .06 * d * t, .55 * d + .26 * d * t) for t in (0, .5)] + spiral(.60 * d, .86 * d, .115 * d, .02 * d, PI * .9, -1.35, 16)
        b.tube([(p * math.cos(a), p * math.sin(a), z) for p, z in pts], [.035 * d] * 2 + [lerp(.04, .022, i / 16) * d for i in range(17)], mat, 6)
        t = k * PI / 2
        with b.at(.47 * d * math.cos(t), .47 * d * math.sin(t), 1.0 * d):
            b.lathe([(.001, -.07 * d), (.06 * d, -.04 * d), (.075 * d, 0), (.06 * d, .04 * d), (.001, .07 * d)], mat, 8)
    _abacus(b, .60 * d, .98 * d, .14 * d, .17, mat)


def ionic(b, d, mat):
    """Volutes to front and back, 0.62 d high."""
    r = .42 * d
    b.lathe([(r, 0), (r * 1.08, .02 * d), (r * 1.08, .06 * d), (r * 1.0, .08 * d), (r * 1.0, .16 * d), (r * 1.18, .26 * d), (r * 1.28, .34 * d), (r * 1.2, .42 * d)], mat, 24)
    for sx in (-1, 1):
        c, z, big = sx * .47 * d, .24 * d, .235 * d
        with b.at(c, 0, z):
            for face in (-1, 1):
                pts = [(sx * p, face * .44 * d, q) for p, q in spiral(0, 0, big * .93, .03 * d, PI * .5, -2.4, 40)]
                b.tube(pts, [lerp(.038, .02, i / 40) * d for i in range(41)], mat, 6)
                with b.at(0, face * .47 * d, 0, 0 if face < 0 else 180):
                    b.lathe([(.05 * d, -.03 * d), (.05 * d, .03 * d)], mat, 8)
            with b.at(m=Matrix.Rotation(PI / 2, 4, "X")):      # the roll between the two volutes
                b.lathe([(.001, -.43 * d), (big, -.43 * d), (big * .72, -.18 * d), (big * .66, 0), (big * .72, .18 * d), (big, .43 * d), (.001, .43 * d)], mat, 20)
    b.box((-.47 * d, -.44 * d, .30 * d), (.47 * d, .44 * d, .48 * d), mat, .01)
    _abacus(b, .56 * d, .48 * d, .14 * d, 0, mat)


CAP_H = {"corinth": 1.12, "ionic": .62, "plain": .5}


def column(d, h, cap="corinth", flutes=0, mat=TRIM, cap_mat=None, shaft=None):
    """A whole column: plinth, attic base, swelling shaft, capital. d is the width at the foot."""
    cap_mat, shaft = cap_mat or mat, shaft or mat

    def near(b):
        top = h - CAP_H[cap] * d
        b.box((-.68 * d, -.68 * d, 0), (.68 * d, .68 * d, .20 * d), mat, .02)
        torus = lambda r, z, t: [(r + t * math.cos(a), z + t * math.sin(a)) for a in (-PI / 2, -PI / 4, 0, PI / 4, PI / 2)]
        b.lathe(torus(.57 * d, .28 * d, .08 * d) + [(.55 * d, .38 * d), (.53 * d, .43 * d)] + torus(.53 * d, .485 * d, .045 * d) + [(.52 * d, .54 * d), (.5 * d, .58 * d)], mat, 32)
        rows = [(d * lerp(.5, .42, max(0, (t - .3) / .7) ** 1.4), lerp(.57 * d, top, t)) for t in (0, .04, .3, .5, .7, .85, .955, 1)]
        if flutes:
            rows = [(rows[0][0], rows[0][1])] + rows[1:]
            wave = lambda a, z: 1 - (.075 * max(0, math.sin(a * flutes / 2) ** 2) if .1 * d < z - .57 * d < top - .75 * d else 0)
        else:
            wave = None
        b.lathe(rows, shaft, max(28, flutes * 6), wave=wave)
        with b.at(0, 0, top):
            if cap == "corinth":
                corinth(b, d, cap_mat)
            elif cap == "ionic":
                ionic(b, d, cap_mat)
            else:
                b.lathe([(.42 * d, 0), (.46 * d, .03 * d), (.46 * d, .08 * d), (.43 * d, .1 * d), (.43 * d, .2 * d), (.56 * d, .32 * d)], cap_mat, 28)
                b.box((-.62 * d, -.62 * d, .32 * d), (.62 * d, .62 * d, .5 * d), cap_mat, .015)

    def far(b):
        b.lathe([(.5 * d, 0), (.5 * d, h * .4), (.42 * d, h - d), (.62 * d, h)], shaft, 18)
    flute_id = f"f{flutes}" if flutes else ""
    return make(f"column_{cap}_{cm(d, h)}{flute_id}_{shaft.split('_')[-1]}", near, far)


def capital(d, cap="corinth", mat=TRIM):
    return make(f"capital_{cap}_{cm(d)}_{mat.split('_')[-1]}", lambda b: ((corinth if cap == "corinth" else ionic)(b, d, mat), b.poly([(.42 * d * math.cos(-PI * i / 8), .42 * d * math.sin(-PI * i / 8), .001) for i in range(16)], mat, (0, 1))))


def pilaster(b, x, w, z0, z1, ahead, mat, cap="corinth", cap_mat=TRIM, y=0.0):
    """A flat column on a wall; its capital is the round one, set half into the wall."""
    b.box((x - w * .62, y - ahead - .07, z0), (x + w * .62, y + .02, z0 + w * .32), cap_mat, .02, ("+y",))
    b.box((x - w * .56, y - ahead - .035, z0 + w * .32), (x + w * .56, y + .02, z0 + w * .5), cap_mat, .02, ("+y",))
    ch = CAP_H.get(cap, 0) * w / .84 * .84
    b.box((x - w / 2, y - ahead, z0 + w * .5), (x + w / 2, y + .02, z1 - ch + (.0 if cap else 0)), mat, .015, ("+y",))
    if cap:
        b.put(capital(w, cap, cap_mat), x, y - ahead * .25, z1 - ch)


# ------------------------------------------------------------ stone details
def baluster(h, mat=TRIM):
    p = ((.075, 0), (.075, .07), (.045, .10), (.05, .14), (.088, .27), (.092, .36), (.07, .50), (.042, .68), (.038, .76), (.06, .80), (.06, .84), (.044, .87), (.075, .92), (.075, 1))
    return make(f"baluster_{cm(h)}_{mat.split('_')[-1]}", lambda b: b.lathe([(r * h / .65, z * h) for r, z in p], mat, 10))


def modillion(w, h, d, mat=TRIM):
    """An S-shaped bracket under a cornice or balcony; its top is flat, origin at the bottom against the wall."""
    def near(b):
        side = [(0, 0), (-.18 * d, .02 * h), (-.26 * d, .16 * h), (-.24 * d, .32 * h), (-.36 * d, .50 * h), (-.62 * d, .56 * h), (-.86 * d, .58 * h), (-1.0 * d, .70 * h), (-.98 * d, .84 * h), (-.9 * d, h), (0, h)]
        with b.at(yaw=90):            # local x becomes +y of the wall
            b.prism(side[::-1], -w / 2, w / 2, mat, back=True)
        b.box((-w * .62, -d * 1.03, h), (w * .62, 0, h * 1.12), mat, .008, ("+y",))
    return make(f"modillion_{cm(w, h, d)}_{mat.split('_')[-1]}", near)


def urn(h=1.0, mat=TRIM):
    p = ((.16, 0), (.16, .08), (.08, .12), (.07, .2), (.12, .26), (.25, .42), (.29, .58), (.27, .66), (.16, .70), (.15, .74), (.22, .78), (.19, .84), (.08, .9), (.05, .96), (.001, 1))
    return make(f"urn_{cm(h)}_{mat.split('_')[-1]}", lambda b: b.lathe([(r * h, z * h) for r, z in p], mat, 18), lambda b: b.lathe([(.16 * h, 0), (.26 * h, .5 * h), (.001, h)], mat, 18))


def figure(who, mat=TRIM, h=2.6):
    """An original robed figure for a roof line, meant for 25 m and more: scholar, mason, weaver, boatwoman."""
    def near(b):
        k = h / 2.6
        fold = lambda a, z: 1 + .085 * math.sin(a * 9 + z * 1.4) * max(0, 1 - z / (1.7 * k)) + .02 * math.sin(a * 17)
        with b.at(scale=(1, .74, 1)):
            b.lathe([(.46 * k, 0), (.47 * k, .06 * k), (.40 * k, .5 * k), (.34 * k, 1.0 * k), (.30 * k, 1.32 * k), (.33 * k, 1.6 * k), (.37 * k, 1.86 * k), (.34 * k, 2.0 * k), (.16 * k, 2.10 * k), (.10 * k, 2.14 * k)], mat, 48, wave=fold)
        sash = [(.40 * k * math.cos(t), -.30 * k * math.sin(t) * 1.0, (1.12 + .72 * t / PI) * k) for t in [PI * i / 10 for i in range(11)]]
        b.tube(sash, .05 * k, mat, 6)
        with b.at(0, -.02 * k, 2.32 * k):
            b.lathe([(.001, -.24 * k), (.08 * k, -.2 * k), (.125 * k, -.08 * k), (.14 * k, .04 * k), (.12 * k, .15 * k), (.001, .22 * k)], mat, 18)
            hair = dict(scholar=(.05, .10, .17), mason=(0, .13, .20), weaver=(.10, .02, .13), boatwoman=(.11, .06, .14))[who]
            with b.at(0, hair[0] * k, hair[1] * k):
                b.lathe([(.001, -hair[2] * .7 * k), (hair[2] * .8 * k, -.05 * k), (hair[2] * k, .02 * k), (hair[2] * .7 * k, .1 * k), (.001, .13 * k)], mat, 16)
        arm = lambda pts: b.tube([(x * k, y * k, z * k) for x, y, z in pts], [.10 * k, .095 * k, .075 * k, .055 * k][:len(pts)], mat, 8)
        if who == "scholar":
            arm([(.33, 0, 1.9), (.44, -.14, 1.55), (.18, -.40, 1.50), (.06, -.42, 1.52)])
            arm([(-.33, 0, 1.9), (-.44, -.12, 1.55), (-.2, -.38, 1.44), (-.06, -.42, 1.46)])
            for s in (-1, 1):
                with b.at(m=Matrix.Translation((0, -.46 * k, 1.56 * k)) @ Matrix.Rotation(s * .3, 4, "Y") @ Matrix.Rotation(-.6, 4, "X")):
                    b.box(((0 if s > 0 else -.24) * k, -.02 * k, -.15 * k), ((.24 if s > 0 else 0) * k, .02 * k, .15 * k), mat, .006)
        elif who == "mason":
            arm([(.33, 0, 1.9), (.48, -.08, 1.55), (.46, -.34, 1.36), (.44, -.4, 1.34)])
            arm([(-.33, 0, 1.9), (-.50, -.04, 1.55), (-.46, -.2, 1.22), (-.46, -.22, 1.18)])
            b.box((.3 * k, -.62 * k, 1.30 * k), (.58 * k, -.4 * k, 1.33 * k), mat, .004)
            b.box((-.62 * k, -.30 * k, 0), (-.36 * k, -.12 * k, 1.12 * k), mat, .01)
        elif who == "weaver":
            arm([(.33, 0, 1.9), (.52, -.12, 1.62), (.50, -.38, 1.72), (.5, -.42, 1.75)])
            arm([(-.33, 0, 1.9), (-.50, -.12, 1.58), (-.36, -.40, 1.50), (-.32, -.42, 1.5)])
            b.grid([[(lerp(-.34, .52, u) * k, (-.44 + .04 * math.sin(u * 14)) * k, lerp(.55 + .1 * u, 1.55 + .22 * u, v) * k) for u in [i / 10 for i in range(11)]] for v in (0, .5, 1)], mat, [i * .09 for i in range(11)], [0, .5, 1])
            b.grid([[(lerp(.52, -.34, u) * k, (-.42 + .04 * math.sin((1 - u) * 14)) * k, lerp(.65 - .1 * u, 1.77 - .22 * u, v) * k) for u in [i / 10 for i in range(11)]] for v in (0, .5, 1)], mat, [i * .09 for i in range(11)], [0, .5, 1])
        else:
            arm([(.33, 0, 1.9), (.50, -.10, 1.62), (.52, -.26, 1.90), (.52, -.28, 1.96)])
            arm([(-.33, 0, 1.9), (-.42, -.12, 1.52), (-.16, -.36, 1.42), (-.08, -.38, 1.42)])
            b.tube([(.60 * k, -.3 * k, 0), (.52 * k, -.3 * k, 2.75 * k)], .03 * k, mat, 8)
            b.prism([(.56 * k, .02 * k), (.70 * k, .02 * k), (.68 * k, .55 * k), (.60 * k, .62 * k), (.55 * k, .5 * k)], -.32 * k, -.28 * k, mat, back=True)
    return make(f"figure_{who}_{mat.split('_')[-1]}", near, lambda b: b.lathe([(.45, 0), (.34, 1.4), (.36, 1.9), (.12, 2.15), (.14, 2.4), (.001, 2.6)], mat, 18))


# ------------------------------------------------------------ iron
def scroll_rail(w, h=0.95, mat=IRON_WHITE, r=0.012):
    """Wrought scrollwork between two rails, the pattern of the secretariat's verandas: mirrored scrolls round a small flower."""
    def near(b):
        b.box((-w / 2, -.035, h - .05), (w / 2, .035, h), mat, .008)
        for z in (.05, h - .15):
            b.box((-w / 2, -.012, z), (w / 2, .012, z + .022), mat, 0)
        n = max(2, round(w / .62))
        s, z0, z1 = w / n, .07, h - .15
        m, t = (z0 + z1) / 2, z1 - z0
        for i in range(n + 1):
            x = -w / 2 + min(max(i * s, .012), w - .012)
            b.box((x - .012, -.012, 0), (x + .012, .012, h - .05), mat, 0)
        for i in range(n):
            c = -w / 2 + (i + .5) * s
            for sx in (-1, 1):
                for sz in (-1, 1):
                    pts = [(c, m + sz * t * .48), (c + sx * s * .16, m + sz * t * .46)] + [(c + sx * (s * .27 + p), m + sz * (t * .24 + q)) for p, q in spiral(0, 0, t * .22, t * .05, PI * .55, -1.25, 14)]
                    b.tube([(x, 0, z) for x, z in pts], r, mat, 5)
            b.tube([(c + .055 * math.cos(a), 0, m + .055 * math.sin(a)) for a in [PI * k / 5 for k in range(10)]], r, mat, 5, closed=True)
            for k in range(4):
                a = PI / 4 + k * PI / 2
                bar(b, (c + .05 * math.cos(a), m + .05 * math.sin(a)), (c + .15 * math.cos(a), m + .15 * math.sin(a)), .014, -.008, .008, mat)
    return make(f"rail_scroll_{cm(w, h)}_{mat.split('_')[-1]}", near)


def bar_rail(w, h=1.0, mat=IRON, spear=False, step=0.13):
    """Upright bars between two rails; spear ends for a garden railing."""
    def near(b):
        for z in ((.12, h - .12) if spear else (.06, h - .04)):
            b.box((-w / 2, -.02, z), (w / 2, .02, z + .035), mat, .004)
        n = round(w / step)
        for i in range(n):
            x = -w / 2 + (i + .5) * w / n
            b.box((x - .008, -.008, .02 if spear else .09), (x + .008, .008, h if spear else h - .04), mat, 0)
            if spear:
                with b.at(x, 0, h):
                    b.lathe([(.008, 0), (.022, .02), (.018, .05), (.001, .12)], mat, 6)
        if not spear:
            b.box((-w / 2, -.03, h - .01), (w / 2, .03, h + .025), mat, .006)
    return make(f"rail_{'spear' if spear else 'bar'}_{cm(w, h)}_{mat.split('_')[-1]}", near)


# ------------------------------------------------------------ lamps. The glowing part is always a piece of its own: lamp_glow_*
def _cage(b, z, s, mat):
    """A square street lantern, s wide at the shoulder."""
    b.lathe([(.05, z - .08), (.09 * s / .4, z - .05), (s * .30, z), (.001, z + .002)], mat, 12)
    for k in range(4):
        with b.at(0, 0, z, 90 * k):
            b.tube([(s * .24, s * .24, 0), (s * .42, s * .42, s * 1.15)], .012, mat, 4)
            b.box((-s * .44, -s * .44, s * 1.13), (s * .44, -s * .38, s * 1.19), mat, 0)
            b.poly([(-s * .46, -s * .46, s * 1.19), (s * .46, -s * .46, s * 1.19), (s * .12, -s * .12, s * 1.6), (-s * .12, -s * .12, s * 1.6)], mat)
            b.poly([(0, 0, s * 1.5), (s * .46, -s * .46, s * 1.19), (-s * .46, -s * .46, s * 1.19)], mat)   # the underside of the cap
    b.lathe([(.001, z + s * 1.57), (s * .17, z + s * 1.58), (s * .2, z + s * 1.62), (s * .16, z + s * 1.74), (.03, z + s * 1.8), (.035, z + s * 1.9), (.001, z + s * 2.0)], mat, 10)


def _flame(s, mat=GLOBE):
    return lambda b: b.lathe([(s * .13, 0), (s * .15, s * .1), (s * .24, s * .9), (s * .2, s * 1.05), (.001, s * 1.1)], mat, 10)


def post_lamp(h=4.2, mat=IRON):
    """A cast-iron post with one lantern. The lantern glow is put beside it by lamp()."""
    def near(b):
        b.box((-.24, -.24, 0), (.24, .24, .12), "renew_granite", .015)
        b.lathe([(.19, .12), (.2, .2), (.15, .28), (.14, .75), (.17, .8), (.17, .86), (.11, .95), (.085, 1.1)], mat, 16, wave=lambda a, z: 1 + .03 * math.cos(8 * a))
        b.lathe([(.075, 1.1), (.05, h - .75), (.075, h - .72), (.075, h - .68), (.05, h - .64), (.045, h - .1), (.07, h - .06)], mat, 16, wave=lambda a, z: 1 - .06 * math.sin(4 * a) ** 2)
        b.tube([(-.34, 0, h - .5), (.34, 0, h - .5)], .014, mat, 6)
        for s in (-1, 1):
            b.tube([(s * x, 0, z) for x, z in [(.05, h - .72), (.16, h - .62)] + spiral(.2, h - .57, .06, .015, -PI / 2, 1.1, 10)], .011, mat, 5)
            with b.at(s * .34, 0, h - .5):
                b.lathe([(.001, -.03), (.03, 0), (.001, .03)], mat, 8)
        _cage(b, h, .42, mat)
    return make(f"lamp_post_{cm(h)}_{mat.split('_')[-1]}", near, lambda b: b.box((-.05, -.05, 0), (.05, .05, h + .7), mat))


def lamp(b, x, y, z=0.0, h=4.2, mat=IRON, lumens=2400):
    b.put(post_lamp(h, mat), x, y, z)
    b.put(make("lamp_glow_42", _flame(.42)), x, y, z + h + .02, group="lamp")
    b.light("point", x, y, z + h + .3, lumens, 2700, (0, 0, -1), 160, 14, "lamp")


def wall_lamp(b, x, y, z, mat=IRON, lumens=600, s=0.30):
    """A lantern on a scrolled bracket, front to -Y."""
    def near(m):
        m.box((-.05, -.02, -.32), (.05, 0, .12), mat, .008)
        m.tube([(0, -.02, -.22), (0, -.2, -.26), (0, -.42, -.12), (0, -.46, .0)], .014, mat, 6)
        m.tube([(0, -.02, .06), (0, -.24, -.02), (0, -.44, -.03)], .011, mat, 6)
        with m.at(0, -.46, 0):
            _cage(m, .06, s, mat)
    b.put(make(f"lamp_wall_{cm(s)}_{mat.split('_')[-1]}", near), x, y, z)
    b.put(make(f"lamp_glow_{cm(s)}", _flame(s)), x, y - .46, z + .08, group="lamp")
    b.light("point", x, y - .46, z + .25, lumens, 2500, (0, 0, -1), 160, 7, "lamp")


def ceiling_lamp(b, x, y, z, drop=1.2, mat=IRON, lumens=900):
    """An opal bowl on a rod, for verandas and halls."""
    b.put(make(f"lamp_hang_{cm(drop)}", lambda m: (m.tube([(0, 0, -drop + .1), (0, 0, 0)], .012, mat, 6), m.lathe([(.1, -drop + .05), (.13, -drop + .06), (.12, -drop + .1), (.001, -drop + .16)], mat, 14))), x, y, z)
    b.put(make("lamp_glow_bowl", lambda m: m.lathe([(.001, -.17), (.09, -.15), (.15, -.07), (.16, 0), (.12, .06), (.012, .10)], GLOBE, 16)), x, y, z - drop, group="lamp")
    b.light("point", x, y, z - drop - .1, lumens, 2700, (0, 0, -1), 170, 9, "lamp")


def clock(r, rimmed="landmark_clock_black", hour=16.75):
    """A dial facing -Y, centred on its origin: ring, twelve marks, two hands. The white disc is a piece of its own, so it can be lit."""
    def near(b):
        ring = lambda q: [(q * math.cos(2 * PI * i / 40), q * math.sin(2 * PI * i / 40)) for i in range(40)]
        b.prism(ring(r), -.10, .02, rimmed, [ring(r * .90)])
        b.prism(ring(r * .64), -.03, .0, "landmark_clock_black", [ring(r * .62)])
        for k in range(12):
            a = PI / 6 * k
            bar(b, (r * .69 * math.cos(a), r * .69 * math.sin(a)), (r * .86 * math.cos(a), r * .86 * math.sin(a)), r * (.035 if k % 3 else .055), -.03, 0, "landmark_clock_black")
        for turn, l, w in ((hour / 12, .5, .045), (hour % 1, .78, .03)):
            a = PI / 2 - 2 * PI * turn
            bar(b, (-r * .14 * math.cos(a), -r * .14 * math.sin(a)), (r * l * math.cos(a), r * l * math.sin(a)), r * w, -.055 - w, -.05 - w, "landmark_clock_black")
    face = lambda b: b.poly([(r * .92 * math.cos(2 * PI * i / 40), 0, r * .92 * math.sin(2 * PI * i / 40)) for i in range(40)], "landmark_clock_face")
    return make(f"clock_{cm(r)}_{rimmed.split('_')[-1]}", near), make(f"clock_glow_{cm(r)}", face, face)


def put_clock(b, r, x, y, z, yaw=0.0, rimmed="landmark_clock_black"):
    ring, face = clock(r, rimmed)
    b.put(face, x, y, z, yaw, group="lamp")
    b.put(ring, x, y, z, yaw)


def dome(b, r, z, h, mat, ribs=0, rib_mat=None, rib=0.12, power=2.0, n=64):
    """A shell of radius r and height h: power 2 is an ellipse, more is fuller at the shoulder. Raised ribs on top."""
    shape = lambda t: (r * max(0.0, math.cos(t)) ** (2 / power), z + h * math.sin(t) ** (2 / power))
    steps = [PI / 2 * i / 26 for i in range(27)]
    b.lathe([shape(t) for t in steps], mat, n)
    if b.far:
        return
    for k in range(ribs):
        a = 2 * PI * (k + .5) / ribs
        rows = []
        for t in steps[:-1]:
            q, zz = shape(t)
            w = rib * max(.35, math.cos(t))
            for_side = []
            for s, up in ((-1, -.02), (-.7, rib * .55), (.7, rib * .55), (1, -.02)):
                rr = q + up * math.cos(t)
                for_side.append((rr * math.cos(a) - s * w * math.sin(a), rr * math.sin(a) + s * w * math.cos(a), zz + up * math.sin(t)))
            rows.append(for_side)
        b.grid(rows, rib_mat or mat, [0, rib, rib * 2.4, rib * 3.4], [i * h / 26 for i in range(26)])
