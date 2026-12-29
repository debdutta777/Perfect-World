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
def bale(p, b, m, seed, wisps=70, detail=.030):
    """1.20 x 0.50 x 0.45 m of pressed fibre: bulges between six rope turns, fibre ends standing out at the cut faces."""
    ropes = [-.50, -.30, -.10, .10, .30, .50]
    r = p.rng

    def squash(v):
        q = m.inverted() @ v
        pinch = max(math.exp(-((q.x - x) / .030) ** 2) for x in ropes)
        k = 1 + .012 * math.cos(q.x * 10 * math.pi) - .024 * pinch
        end = clamp((abs(q.x) - .54) / .06)
        q.y *= k - .05 * end
        q.z = .225 + (q.z - .225) * (k - .05 * end)
        fold = .009 * nz(q.x * 1.4 + seed, q.y * 15, q.z * 15) + .006 * nz(q.x * 2 + seed, q.y * 34, q.z * 34) + .009 * nz(q.x * 5, q.y * 5 + seed, q.z * 5)
        q += Vector((fold * 2.2 * end, fold * (1 if q.y > 0 else -1), fold))
        return m @ q
    mat = "riverside_raw_jute" if r.random() < .7 else "riverside_raw_jute_dark"
    b[mat].block((-.60, -.25, .0), (.60, .25, .45), b=.035, step=detail, grain="x", m=m, warp=squash)
    for x in ropes:
        x += r.uniform(-.012, .012)
        loop = []
        for k in range(29):
            a = 2 * math.pi * k / 28
            c, s = math.cos(a), math.sin(a)
            loop.append(m @ Vector((x + .006 * math.sin(a * 2 + seed), (.25 + .002) * (abs(c) ** .28) * (1 if c > 0 else -1), .225 + (.225 + .002) * (abs(s) ** .28) * (1 if s > 0 else -1))))
        b["riverside_rope"].tube(loop, .0095, sides=6, cap=False)
    f = b["riverside_raw_jute"]
    for _ in range(wisps):  # loose fibre
        e = r.choice((-1, 1))
        a = Vector((e * .585, r.uniform(-.22, .22), r.uniform(.03, .42)))
        L = r.uniform(.03, .10)
        c = a + Vector((e * L, r.uniform(-.04, .04), -L * r.uniform(.1, .9)))
        f.tube([m @ a, m @ (a.lerp(c, .5) + Vector((0, 0, .012))), m @ c], [.0032, .0024, .0010], sides=4, cap=False)


@piece("kit.riverside.jute_bale", size=(1.37, 0.53, 0.47), pivot="floor, centred")
def _(p):
    b = Bins(p, 60)
    bale(p, b, Matrix.Identity(4), 2.0, wisps=150, detail=.022)
    b.done()


def pile(p, layers, detail=.045):
    b = Bins(p, 60)
    r = p.rng
    for x, y, layer, yaw in layers:
        m = Matrix.Translation((x + r.uniform(-.025, .025), y + r.uniform(-.02, .02), layer * .437)) @ Matrix.Rotation(math.radians(yaw + r.uniform(-1.8, 1.8)), 4, "Z") @ Matrix.Rotation(math.radians(r.uniform(-.6, .6)), 4, "X")
        bale(p, b, m, r.random() * 50, wisps=26, detail=detail)
    return b


@piece("kit.riverside.jute_stack", size=(3.87, 2.41, 2.29), pivot="floor, centred")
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
    b = pile(p, [(x, y, k, a) for x, y, k, a in lay])
    for s in p.objects:
        s.data.transform(Matrix.Translation((0, 0, .08)))
    for bt in b.made.values():
        for v in bt.bm.verts:
            v.co.z += .08
    for x in (-1.6, -.8, 0, .8, 1.6):
        b["riverside_wood_wet"].block((x - .05, -1.02, 0), (x + .05, 1.02, .08), b=.006, step=.2, rough=.005, grain="y")
    b.done()


@piece("kit.riverside.jute_bales_loose", size=(3.14, 2.28, 0.93), pivot="floor, centred")
def _(p):
    """Seven bales as porters leave them, one fallen on edge."""
    b = pile(p, [(-.8, -.35, 0, 4), (-.75, .22, 0, -3), (.55, .1, 0, 88), (1.12, .15, 0, 96), (-.62, -.05, 1, 12), (-.62, -1.06, 0, -9)], detail=.04)
    m = Matrix.Translation((.98, -1.0, .245)) @ Matrix.Rotation(math.radians(9), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, 0, -.225))
    bale(p, b, m, 9.0, wisps=40, detail=.04)
    b.done()
