"""Riverside family, part 4: dock crane and jute bales. Sources are listed in kit_riverside_c.py."""
import math

from mathutils import Matrix, Vector

from kit_riverside_lib import Bins, bar, clamp, lerp, nz, tin_sheet
from pwkit import piece


@piece("kit.riverside.dock_crane", size=(3.54, 9.3, 9.46), pivot="floor, centre of the slew ring; jib to -Y")
def _(p):
    """A disused hand-and-steam-era wharf crane, later given an electric winch: stone base, toothed slew ring, riveted side
    frames, lattice jib at 5.6 m radius, tin cab, counterweight box, chain of gears and a hook with a loose sling."""
    b = Bins(p)
    r = p.rng
    pt, tar, rust = b["riverside_crane_paint"], b["riverside_iron_tar"], b["riverside_iron_rust"]
    for ix in range(3):
        for iy in range(3):
            b[r.choice(["riverside_stone", "riverside_stone_damp"])].block((-1.7 + ix * 1.133 + .005, -1.7 + iy * 1.133 + .005, 0), (-1.7 + (ix + 1) * 1.133 - .005, -1.7 + (iy + 1) * 1.133 - .005, .42 + r.uniform(-.005, .005)),
                                                                              b=.022, step=.13, rough=.008, freq=3)
    p.lathe([(1.02, .42), (1.32, .42), (1.32, .50), (1.24, .52), (1.24, .60), (1.02, .60), (1.02, .42)], "riverside_iron_tar", sides=72)
    for k in range(72):  # rack teeth
        m = Matrix.Rotation(2 * math.pi * k / 72, 4, "Z")
        tar.block((1.235, -.026, .505), (1.30, .026, .595), b=.006, m=m)
    for k in range(16):
        a = 2 * math.pi * (k + .5) / 16
        rust.rivet((1.29 * math.cos(a), 1.29 * math.sin(a), .50), (0, 0, 1), .022)
    for a in (45, 135, 225, 315):  # rollers
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        rust.tube([(1.02 * c, 1.02 * s, .69), (1.24 * c, 1.24 * s, .69)], .09, sides=20)
    # turntable
    for x in (-.62, .62):
        bar(pt, (x, -1.45, .90), (x, 2.45, .90), .12, .24, .006)
        for z in (.785, 1.015):
            bar(pt, (x, -1.45, z), (x, 2.45, z), .22, .022, .004)
    for y in (-1.4, -.4, .6, 1.6, 2.38):
        bar(pt, (-.62, y, .90), (.62, y, .90), .10, .20, .005)
    y = -1.38
    while y < 2.4:
        b["riverside_wood_deck"].block((-1.05, y, 1.028), (1.05, y + .19, 1.072), b=.006, step=.3, rough=.004, grain="x", rot=(0, r.uniform(-.3, .3), r.uniform(-.4, .4)))
        y += .20
    # riveted A side frames
    foot, apex, back = Vector((0, -1.15, 1.07)), Vector((0, .15, 4.95)), Vector((0, 1.95, 1.07))
    for sx in (-1, 1):
        o = Vector((sx * .62, 0, 0))
        for a, c in ((foot, apex), (back, apex)):
            bar(pt, a + o, c + o, .024, .26, .005)
            for e in (-.115, .115):  # flange angles and rivet lines
                d = (c - a).normalized()
                n = Vector((1, 0, 0)).cross(d)
                bar(pt, a + o + n * e + Vector((sx * .03, 0, 0)), c + o + n * e + Vector((sx * .03, 0, 0)), .065, .014, .003)
                k = int((c - a).length / .12)
                for i in range(1, k):
                    rust.rivet(a + o + d * i * .12 + n * e * .72 + Vector((sx * .012, 0, 0)), (sx, 0, 0), .013)
        lo, hi = foot.lerp(apex, .42) + o, back.lerp(apex, .42) + o
        bar(pt, lo, hi, .03, .14, .004)
        p.box((sx * .62 - .022, -.10, 4.72), (sx * .62 + .022, .42, 5.12), "riverside_crane_paint", bevel=.008)
    tar.tube([(-.80, .15, 4.98), (.80, .15, 4.98)], .055, sides=18)
    # jib: four tapering chords laced with angles
    J0, J1 = Vector((0, -1.35, 1.25)), Vector((0, -6.0, 9.05))
    d = (J1 - J0).normalized()
    n = Vector((1, 0, 0)).cross(d).normalized()
    L = (J1 - J0).length

    def jib(t, sx, sn):
        w = lerp(.46, .13, t ** 1.2)
        h = lerp(.12, .30, clamp(t * 4)) if t < .25 else lerp(.30, .10, (t - .25) / .75)
        return J0 + d * L * t + Vector((sx * w, 0, 0)) + n * sn * h
    N = 13
    for sx in (-1, 1):
        for sn in (-1, 1):
            for k in range(N):
                bar(pt, jib(k / N, sx, sn), jib((k + 1) / N, sx, sn), .062, .062, .005)
    for k in range(N + 1):
        t = k / N
        for sx in (-1, 1):
            bar(pt, jib(t, sx, -1), jib(t, sx, 1), .034, .034, .003)
            if k < N:
                bar(pt, jib(t, sx, -1 if k % 2 else 1), jib((k + 1) / N, sx, 1 if k % 2 else -1), .034, .012, .002)
        for sn in (-1, 1):
            bar(pt, jib(t, -1, sn), jib(t, 1, sn), .034, .034, .003)
            if k < N:
                bar(pt, jib(t, -1 if k % 2 else 1, sn), jib((k + 1) / N, 1 if k % 2 else -1, sn), .034, .012, .002)
        for sx in (-1, 1):
            q = jib(t, sx, 1)
            pt.block((q.x + sx * .030, q.y - .07, q.z - .09), (q.x + sx * .038, q.y + .07, q.z + .09), b=.003)
            for dz in (-.05, .05):
                rust.rivet((q.x + sx * .038, q.y, q.z + dz), (sx, 0, 0), .012)
    tar.tube([(-.72, J0.y, J0.z - .02), (.72, J0.y, J0.z - .02)], .06, sides=18)
    for sx in (-1, 1):
        pt.block((sx * .55 - .03, J0.y - .16, 1.0), (sx * .55 + .03, J0.y + .16, 1.42), b=.01)
    sheave(p, (0, J1.y - .10, J1.z + .10), .30)
    for sx in (-1, 1):
        p.box((sx * .10 - .012, J1.y - .34, J1.z - .22), (sx * .10 + .012, J1.y + .16, J1.z + .32), "riverside_crane_paint", bevel=.01)
    # tie rods to the jib head, hoist rope, block and hook
    for sx in (-1, 1):
        rust.tube([(sx * .58, .15, 4.98), (sx * .16, J1.y + .10, J1.z + .16)], .024, sides=10)
        rust.tube([(sx * .62, .15, 4.98), (sx * .62, 2.30, 1.10)], .026, sides=10)
    wire = b["wire_black"]
    hz = 3.1
    wire.tube([(.0, .55, 1.72), (0, J1.y - .05, J1.z + .395)], .011, sides=6)
    wire.tube([(0, J1.y - .39, J1.z + .10), (0, J1.y - .39, hz + .55)], .011, sides=6)
    p.box((-.09, J1.y - .53, hz + .12), (.09, J1.y - .25, hz + .56), "riverside_iron_tar", bevel=.035, segments=3)
    tar.tube([(0, J1.y - .39, hz + .14), (0, J1.y - .39, hz)] + [(0, J1.y - .39 + .11 * math.sin(math.radians(a)) + .0, hz - .11 + .11 * math.cos(math.radians(a))) for a in range(0, 256, 15)],
             [.035, .032] + [lerp(.036, .008, (k / 17) ** 3) for k in range(18)], sides=12)
    b["riverside_rope"].rope([(.02 + .16 * math.sin(a * math.pi / 12), J1.y - .39 + .02 * math.cos(a), hz - .20 - .62 + .62 * math.cos(a * math.pi / 12)) for a in range(25)], .016)
    # winch: drum, two gears, motor, brake lever
    p.cylinder((-.42, .55, 1.62), (.42, .55, 1.62), .17, "riverside_iron_rust", sides=32)
    for k in range(17):
        wire.tube([(-.38 + k * .024, .55 + .178 * math.cos(a * math.pi / 10), 1.62 + .178 * math.sin(a * math.pi / 10)) for a in range(21)], .0115, sides=5)
    for x, y, z, R, teeth in ((.50, .55, 1.62, .46, 56), (.50, 1.17, 1.50, .15, 18)):
        gear(p, b, x, y, z, R, teeth)
    for sx in (-1, 1):
        p.box((sx * .57 - .03, .38, 1.07), (sx * .57 + .03, .72, 1.78), "riverside_crane_paint", bevel=.01)
    p.cylinder((-.35, 1.17, 1.50), (.30, 1.17, 1.50), .19, "steel_blue", sides=32, bevel=.015)
    for k in range(9):
        a = math.pi * (k + .5) / 9
        b["steel_blue"].block((-.33, 1.17 + .185 * math.cos(a) - .006, 1.50 + .185 * math.sin(a) - .006), (.22, 1.17 + .215 * math.cos(a) + .006, 1.50 + .215 * math.sin(a) + .006), b=.003)
    p.box((-.38, 1.0, 1.07), (.32, 1.36, 1.33), "riverside_crane_paint", bevel=.01)
    tar.tube([(-.50, .20, 1.07), (-.52, .02, 1.95), (-.52, .0, 2.08)], [.02, .017, .024], sides=8)
    # counterweight and tin cab
    p.box((-.95, 2.0, 1.08), (.95, 2.75, 1.95), "riverside_iron_rust", bevel=.02)
    for x in (-.62, .62):  # straps that hold the pig-iron box
        tar.block((x - .05, 2.74, 1.06), (x + .05, 2.765, 1.97), b=.004)
        tar.block((x - .05, 1.99, 1.945), (x + .05, 2.765, 1.965), b=.004)
    for z in (1.12, 1.90):
        rust.block((-.96, 2.735, z - .03), (.96, 2.758, z + .03), b=.004)
    for x in (-.9, -.45, 0, .45, .9):
        for z in (1.12, 1.90):
            rust.rivet((x, 2.757, z), (0, 1, 0), .02)
    X0, X1, Y0, Y1, zt = .72, 1.72, -1.0, .75, 3.25
    bar(pt, (.5, -1.0, .97), (1.7, -1.0, .97), .08, .10, .005)
    bar(pt, (.5, .7, .97), (1.7, .7, .97), .08, .10, .005)
    b["riverside_wood_deck"].block((X0, Y0, 1.03), (X1, Y1, 1.07), b=.005)
    for x in (X0 + .03, X1 - .03):
        for y in (Y0 + .03, Y1 - .03):
            bar(pt, (x, y, 1.07), (x, y, zt), .05, .05, .004)
    for lo, hi in (((X0, Y0, 1.08), (X1, Y0 + .015, 1.95)), ((X1 - .015, Y0 + .016, 1.08), (X1, Y1, 1.95)), ((X0, Y1 - .015, 1.08), (X1 - .016, Y1, 3.2)), ((X0, Y0, 2.92), (X1, Y0 + .015, 3.22)), ((X1 - .015, Y0 + .016, 2.92), (X1, Y1 - .016, 3.22))):
        p.box(lo, hi, "riverside_crane_paint", bevel=.004)
    for k in range(3):
        x = lerp(X0 + .03, X1 - .03, (k + .5) / 3)
        bar(pt, (x, Y0 + .02, 1.95), (x, Y0 + .02, 2.92), .03, .03, .003)
    b["glass_window"].block((X0 + .03, Y0 + .02, 1.95), (X1 - .03, Y0 + .026, 2.92), b=.001)
    b["glass_window"].block((X1 - .026, Y0 + .05, 1.95), (X1 - .02, -.15, 2.92), b=.001)
    tin_sheet(p, (X0 - .12, Y0 - .18, zt + .02), (X0 - .12, Y1 + .15, zt + .20), (1, 0, 0), 1.24, "riverside_tin_rust")
    bar(pt, (X0 - .1, Y1 - .02, zt + .13), (X1 + .1, Y1 - .02, zt + .13), .05, .05, .003)
    # ladder and handrail
    for x in (-.98, -.62 - .02):
        rust.tube([(x, 2.0, .44), (x, 1.98, 1.95)], .016, sides=8)
    for k in range(4):
        rust.tube([(-.98, 2.0, .66 + .28 * k), (-.64, 2.0, .66 + .28 * k)], .012, sides=8)
    b.done()


def sheave(p, at, R):
    x, y, z = at
    ob = p.lathe([(.05, -.05), (.07, -.05), (.07, -.02), (R * .82, -.018), (R * .84, -.045), (R, -.045), (R * .92, -.012), (R * .92, .012), (R, .045), (R * .84, .045), (R * .82, .018), (.07, .02), (.07, .05), (.05, .05), (.05, -.05)],
                 "riverside_iron_tar", sides=48)
    ob.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    p.cylinder((x - .14, y, z), (x + .14, y, z), .035, "riverside_iron_rust", sides=18)


def gear(p, b, x, y, z, R, teeth):
    m0 = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    ob = p.lathe([(R * .84, -.03), (R * .97, -.03), (R * .97, .03), (R * .84, .03), (R * .84, -.03)], "riverside_iron_tar", sides=teeth)
    ob.data.transform(m0)
    ob = p.lathe([(.035, -.05), (.075, -.05), (.075, .05), (.035, .05), (.035, -.05)], "riverside_iron_tar", sides=24)
    ob.data.transform(m0)
    for k in range(teeth):
        b["riverside_iron_tar"].block((R * .96, -R * .024, -.028), (R * 1.04, R * .024, .028), b=.003, m=m0 @ Matrix.Rotation(2 * math.pi * k / teeth, 4, "Z"))
    if R > .3:
        for k in range(6):
            b["riverside_iron_tar"].block((.06, -.028, -.014), (R * .86, .028, .014), b=.005, m=m0 @ Matrix.Rotation(math.pi * k / 3, 4, "Z"))
    p.cylinder((x - .16, y, z), (x + .09, y, z), .035, "riverside_iron_rust", sides=16)


# ------------------------------------------------------------ jute
ROPES = [-.50, -.30, -.10, .10, .30, .50]


def bale(p, b, m, seed, wisps=40, fine=1.0, boxes=(), me=None):
    """1.20 x 0.50 x 0.45 m of hydraulically pressed fibre: square edges, long strands combed lengthwise, six ropes that have bitten in,
    and strands folded over each other in layers on the two short faces. boxes are its neighbours: faces buried in them are left out."""
    r = p.rng
    around = max(16, round(56 * fine) // 4 * 4)
    mats = ["riverside_raw_jute", "riverside_raw_jute", "riverside_raw_jute_dark", "riverside_raw_jute_pale"]
    ropes = [x + r.uniform(-.014, .014) for x in ROPES]
    stops = [-.59]
    for x in ropes:
        stops += [x - .032, x, x + .032]
    stops += [.59]
    if fine > .7:
        stops += [(a + c) / 2 for a, c in zip(ropes, ropes[1:])]
    stops = sorted(stops)
    inv = [q.inverted() for q in boxes]

    turn_m, inv_m = m.to_3x3(), m.inverted()

    def buried(c, off=None):  # off: the outward direction in the bale's own axes; looks 5 cm beyond the face
        if off is not None:
            c = c + turn_m @ off * .05
        if m.to_translation().z < .02 and c.z < .012:
            return True
        for k, q in enumerate(inv):
            if k != me:
                l = q @ c
                if abs(l.x) < .585 and abs(l.y) < .238 and .012 < l.z < .438:
                    return True
        return False

    def ring(x):
        """The outline of a cross-section: a squarish loop with strand ridges."""
        bite = max(math.exp(-((x - q) / .020) ** 2) for q in ropes)
        belly = .003 * math.cos((x - ropes[0]) * 10 * math.pi)
        end = clamp((abs(x) - .55) / .04)
        out = []
        for k in range(around):
            t = 4 * k / around
            side, f = int(t), (t % 1) * 2 - 1
            y, z = ((1, f), (-f, 1), (-1, -f), (f, -1))[side]
            strand = .005 * nz(y * 13 + seed, z * 13, x * .9) + .005 * nz(y * 29, z * 29 + seed, x * 1.3) + .006 * nz(y * 2 + seed, z * 2, x * 2)
            g = 1 - .042 * bite - .022 * end
            k2 = 1 / (abs(y) ** 9 + abs(z) ** 9) ** (1 / 9)  # pressed square, but the arrises are fibre and give
            out.append(Vector((x, y * (.25 * g + belly + strand) * k2, .225 + z * (.225 * g + belly * .7 + strand) * k2)))
        return out
    loops = [ring(x) for x in stops]
    run = [0.0]
    for k in range(around):
        run.append(run[-1] + (loops[3][k] - loops[3][(k + 1) % around]).length)
    off = r.random() * 4
    seen = {}

    def put(bt, key, co):
        if (bt.mat, key) not in seen:
            seen[bt.mat, key] = bt.bm.verts.new(m @ co)
        return seen[bt.mat, key]
    base = r.choice(mats)
    for i in range(len(loops) - 1):
        for k in range(around):
            k2 = (k + 1) % around
            q = (loops[i][k], loops[i + 1][k], loops[i + 1][k2], loops[i][k2])
            mid = (q[0] + q[2]) / 2
            y, z = mid.y / .25, (mid.z - .225) / .225
            face = Vector((0, 1 if y > 0 else -1, 0)) if abs(y) > abs(z) else Vector((0, 0, 1 if z > 0 else -1))
            if boxes and buried(m @ mid, face):
                continue
            hank = nz(k * .21 + seed, seed)  # whole hanks differ in colour along the bale
            bt = b[base if hank < .18 else mats[int((hank * 90 + seed) % 4)]]
            f = bt.bm.faces.new([put(bt, (a, c), x) for (a, c), x in zip(((i, k), (i + 1, k), (i + 1, k2), (i, k2)), q)])
            for loop, (u, v) in zip(f.loops, ((k, stops[i]), (k, stops[i + 1]), (k + 1, stops[i + 1]), (k + 1, stops[i]))):
                loop[bt.uv].uv = (run[u] * 2.6 + off, v * .035 + off)  # a woven scan drawn out thirty times along its threads reads as combed fibre
    for e, i in ((-1, 0), (1, len(loops) - 1)):  # the short faces
        if boxes and all(buried(m @ Vector((e * .595, y, z)), Vector((e, 0, 0))) for y in (-.17, .17) for z in (.08, .37)):
            continue
        bt = b["riverside_raw_jute_dark"]
        back = [bt.bm.verts.new(m @ q) for q in loops[i]]
        f = bt.bm.faces.new(back if e > 0 else list(reversed(back)))
        for loop in f.loops:
            loop[bt.uv].uv = (loop.vert.co.y * 2.6, loop.vert.co.z * .035)
        z = .030
        while z < .42:  # layers of hanks, each doubled back on itself: a row of flattened loops
            h = r.uniform(.034, .052) / (.62 + .38 * fine)
            y = -.232 + r.uniform(0, .02)
            while y < .215:
                w = min(r.uniform(.06, .13) / (.62 + .38 * fine), .238 - y)
                bt = b[r.choice(mats)]
                n = 5 if fine > .7 else 3
                skew, reach = r.uniform(-.012, .012), r.uniform(.010, .030)
                rows = []
                for t in range(n + 1):
                    a = math.pi * t / n - math.pi / 2
                    rows.append([bt.bm.verts.new(m @ Vector((e * (.584 + reach * math.cos(a) * (.40 if s in (0, 3) else 1) + .007 * nz(y * 40, s * 3, z * 40)), clamp(y + w * s / 3 + skew * math.sin(a), -.232, .232),
                                                             clamp(z + h * .5 + h * (.46 if s in (0, 3) else .60) * math.sin(a) + .008 * nz(y * 23, s * 1.7, z * 9), .014, .436)))) for s in range(4)])
                u0, v0 = r.random() * 3, r.random() * 3
                for t in range(n):
                    for s in range(3):
                        q = (rows[t][s], rows[t][s + 1], rows[t + 1][s + 1], rows[t + 1][s])
                        f = bt.bm.faces.new(q if e > 0 else tuple(reversed(q)))
                        for loop in f.loops:
                            tt, ss = next((a, c) for a in (t, t + 1) for c in (s, s + 1) if rows[a][c] is loop.vert)
                            loop[bt.uv].uv = (u0 + ss * w / 3 * 2.6, v0 + tt * h * .035)
                y += w
            z += h * .92
    for x in ropes:  # sunk to half their thickness
        turn = 32 if fine > .7 else 12
        loop = []
        for k in range(turn + 1):
            a = 2 * math.pi * k / turn + math.pi / turn
            c, s = math.cos(a), math.sin(a)
            top = max(abs(c), abs(s))
            round_ = (abs(c / top) ** 9 + abs(s / top) ** 9) ** (-1 / 9)
            loop.append(m @ Vector((x + .006 * math.sin(a * 2 + seed), c / top * .2475 * round_, .225 + s / top * .2225 * round_)))
        if boxes:  # only the runs that show
            part = []
            for q in loop + [None]:
                if q is not None and not buried(q, Vector((0, (inv_m @ q).y * 3, ((inv_m @ q).z - .225) * 3))):
                    part.append(q)
                    continue
                if len(part) > 1:
                    b["riverside_rope"].tube(part, .0100, sides=6 if fine > .7 else 3, cap=False)
                part = []
        else:
            b["riverside_rope"].tube(loop, .0105, sides=8, cap=False)
    x = ropes[2]
    if not boxes or not buried(m @ Vector((x, .1, .46))):  # the knot
        b["riverside_rope"].tube([m @ Vector((x + d, .10 + q, .452 + h)) for d, q, h in ((-.03, .02, .0), (-.01, -.012, .010), (.012, .012, .012), (.035, -.02, .0), (.06, -.05, -.002))], .009, sides=5)
    around_at = [q.y for q in loops[len(loops) // 2]], [q.z for q in loops[len(loops) // 2]]
    for _ in range(round(wisps * (4 if fine > .7 else .6))):  # hanks combed along the faces, tucked under the ropes
        k, n = r.randrange(around), r.randrange(4, 8)
        c = Vector((0, around_at[0][k], around_at[1][k]))
        face = Vector((0, 1 if c.y > 0 else -1, 0)) if abs(c.y) / .25 > abs(c.z - .225) / .225 else Vector((0, 0, 1 if c.z > .225 else -1))
        if face.z < 0 or abs(face.dot(c - Vector((0, 0, .225)))) < .2 or boxes and buried(m @ c, face):
            continue
        side, s0, L, x0 = Vector((1, 0, 0)).cross(face), r.random() * 60, r.uniform(.12, .45), r.uniform(-.57, .30)
        path, drift = [], r.uniform(-.12, .12)
        lift = r.uniform(.001, .004) + (r.random() < .25) * .008
        for t in range(n + 1):
            x = min(x0 + L * t / n, .588)
            bite = max(math.exp(-((x - q) / .020) ** 2) for q in ropes)
            q = loops[min(range(len(stops)), key=lambda i: abs(stops[i] - x))][k]
            path.append(m @ (Vector((x, q.y, q.z)) + side * (drift * L * t / n + .022 * nz(t * .45, s0)) + face * (lift * (1 - bite) - .010 * bite + .004 * nz(t * 1.1, s0, 3))))
        w = r.uniform(.0010, .0032)
        b[r.choice(mats[1:])].tube(path, [w * .5] + [w] * (n - 1) + [w * .3], sides=3, cap=False)
    f = b["riverside_raw_jute_pale"]
    for _ in range(wisps):  # loose fibre
        if r.random() < .6:
            e = r.choice((-1, 1))
            a, d = Vector((e * .595, r.uniform(-.22, .22), r.uniform(.03, .42))), Vector((e, r.uniform(-.9, .9), r.uniform(-1.6, .4)))
        else:
            q = r.choice(ropes)
            a, d = Vector((q + .012, r.uniform(-.23, .23), .446)), Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.05, .5)))
        if boxes and buried(m @ a, Vector((d.x, 0, 0)) if abs(a.x) > .59 else Vector((0, 0, 1))):
            continue
        L = r.uniform(.02, .085)
        d = d.normalized() * L
        bend = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, .6))) * L * .3
        f.tube([m @ a, m @ (a + d * .5 + bend), m @ (a + d)], [.0016, .0013, .0006], sides=3, cap=False)


@piece("kit.riverside.jute_bale", size=(1.34, 0.54, 0.51), pivot="floor, centred")
def _(p):
    b = Bins(p, 60)
    bale(p, b, Matrix.Identity(4), 2.0, wisps=110, fine=1.35)
    b.done()


def pile(p, layers, fine=.5, lift=0.0, extra=()):
    b = Bins(p, 60)
    r = p.rng
    ms = [Matrix.Translation((x + r.uniform(-.025, .025), y + r.uniform(-.014, .014), layer * .437 + lift)) @ Matrix.Rotation(math.radians(yaw + r.uniform(-1.8, 1.8)), 4, "Z") @ Matrix.Rotation(math.radians(r.uniform(-.6, .6)), 4, "X")
          for x, y, layer, yaw in layers] + list(extra)
    for k, m in enumerate(ms):
        bale(p, b, m, r.random() * 50, wisps=24 if fine > .7 else 7, fine=fine, boxes=ms, me=k)
    return b


@piece("kit.riverside.jute_stack", size=(3.83, 2.36, 2.33), pivot="floor, centred")
def _(p):
    """Five courses, bonded crosswise, stepped at one end; on timber dunnage."""
    lay = []
    for k in range(5):
        cols = [(-1.23, 0), (0, 0), (1.23, 0)][:3 if k < 4 else 1]
        if k == 3:
            cols = cols[:2]
        for x, _ in cols:
            if k % 2 == 0:
                lay += [(x, y, k, 0) for y in (-.76, -.253, .253, .76)]
            else:
                lay += [(x - .305, s * .51, k, 90) for s in (-1.0, 1.0)] + [(x + .305, s * .51, k, 90) for s in (-1.0, 1.0)]
    b = pile(p, lay, fine=.30, lift=.08)
    for x in (-1.6, -.8, 0, .8, 1.6):
        b["riverside_wood_wet"].block((x - .05, -1.02, 0), (x + .05, 1.02, .08), b=.006, step=.2, rough=.005, grain="y")
    b.done()


@piece("kit.riverside.jute_bales_loose", size=(3.14, 2.21, 0.96), pivot="floor, centred")
def _(p):
    """Seven bales as porters leave them, one fallen on edge."""
    m = Matrix.Translation((.98, -1.0, .245)) @ Matrix.Rotation(math.radians(9), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, 0, -.225))
    b = pile(p, [(-.8, -.35, 0, 4), (-.75, .22, 0, -3), (.55, .1, 0, 88), (1.12, .15, 0, 96), (-.62, -.05, 1, 12), (-.62, -1.06, 0, -9)], fine=.95, extra=[m])
    b.done()
