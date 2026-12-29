"""Riverside family, part 2: country boat, small ferry, pontoon jetty, gangway, waiting shed.

Floating pieces: pivot on the WATERLINE at the centre (z = 0 is the river surface, hull below it), bow toward +X.
  SOURCED  Bengal boats: goina 7.60-12.80 m long, 1.80-3.00 m wide; sampan 5.40-6.10 x 1.40-1.55 m
           (https://en.banglapedia.org/index.php/Boat). No figures are given there for the dinghy.
  SOURCED  Hooghly ferries: about 25 x 8 m for 100 passengers (https://indianinfrastructure.com/?p=230254) and 24.8 x 6.4 m,
           draught 0.896 m (https://www.bairdmaritime.com/passenger/ferry/kanaklata-barua-hybrid-electric-review).
  SOURCED  West Bengal jetty practice: gangway 30 x 2.5 x 3.2 m with rollers and hinged flap, 75 mm sal decking
           (state irrigation tender on wbiwd.gov.in, seen as a search summary only); pontoon 35 x 8 x 1.6 m, draught 0.7 m (waterways schedule for the Brahmaputra, search summary only).
  ESTIMATE country boat 8.6 x 1.75 m, canopy 1.15 m above the gunwale; ferry 20 x 5.2 m, draught 0.8 m, an original design with a
           solar canopy; pontoon shortened to 18 x 6 x 1.6 m, draught 0.7 m; gangway 20 x 2.5 m; shed 8.0 x 3.6 m."""
import math

from mathutils import Matrix, Vector

from kit_riverside_lib import Batch, Bins, angle_iron, bar, clamp, lerp, nz, paint_faces, tin_roof
from pwkit import piece


# ------------------------------------------------------------ country boat
BL, BB = 8.6, 1.75


def boat_line(t):
    """t -1 (stern) .. 1 (bow): half width, sheer height, keel height."""
    a = abs(t)
    w = BB / 2 * max(0.0, 1 - a ** 2.5) ** .72
    sheer = .40 + (.78 if t < 0 else .56) * a ** 2.7
    keel = -.24 + (1.00 if t < 0 else .78) * a ** 3.6
    return max(w, .012), sheer, min(keel, sheer - .06)


def boat_skin(t, s, out=0.0):
    w, sh, k = boat_line(t)
    a = s * math.pi / 2
    y = (w + out) * math.sin(a) ** .78
    z = k - out * (1 - s) + (sh - k) * (1 - math.cos(a)) ** .86
    return t * BL / 2, y, z


@piece("kit.riverside.country_boat", size=(10.2, 1.93, 2.82), pivot="waterline, centre; bow +X", draught=0.24)
def _(p):
    strakes = 7
    for side in (-1, 1):
        for k in range(strakes):
            s0, s1 = k / strakes, (k + 1) / strakes + (.028 if k < strakes - 1 else 0)

            def f(u, v, s0=s0, s1=s1, side=side):
                x, y, z = boat_skin(lerp(-.985, .985, u), lerp(s0, s1, v), .012 + .014 * (1 - v))
                return (x, side * y, z + .003 * nz(u * 14, s0 * 9))
            ob = p.sheet(f, 72, 3, "riverside_tar_wood", (.14, BL), thickness=.022, smooth=60)
            uv = ob.data.uv_layers[0].data  # grain along the plank
            off = p.rng.random()
            for q in uv:
                q.uv = (q.uv[1] / BL * .14 + off, q.uv[0] / .14 * BL)
    b = Bins(p)
    wood, dk = b["riverside_wood_wet"], b["riverside_wood_deck"]
    # keel, gunwales, ribs
    ts = [lerp(-.99, .99, k / 40) for k in range(41)]
    wood.tube([(t * BL / 2, 0, boat_line(t)[2] - .035) for t in ts], .045, sides=8)
    for side in (-1, 1):
        wood.tube([(t * BL / 2, side * (boat_line(t)[0] + .012), boat_line(t)[1] + .012) for t in ts], .034, sides=8)
    for k in range(17):
        t = lerp(-.8, .8, k / 16)
        pts = [boat_skin(t, s / 10, -.022) for s in range(11)]
        wood.tube([(x, -y, z) for x, y, z in reversed(pts)] + [(x, y, z) for x, y, z in pts[1:]], .021, sides=6)
    for t, up in ((-.985, .10), (.985, .06)):  # stem and stern posts
        x = t * BL / 2
        _, sh, kz = boat_line(t)
        s = 1 if t > 0 else -1
        wood.tube([(x - s * .05, 0, kz - .02), (x + s * .02, 0, (sh + kz) / 2), (x + s * .05, 0, sh + up)], [.045, .05, .036], sides=8)
    # floor boards, end decks, cross beams
    x = -2.9
    while x < 2.9:
        w = p.rng.uniform(.14, .21)
        far = max(abs(x), abs(x + w)) / (BL / 2)
        inside = [boat_skin(far, q / 40, -.03) for q in range(41)]
        hw = max([y for _x, y, z in inside if z < .035] or [0]) - .01
        if hw > .15:
            dk.block((x + .004, -hw, .015), (x + w - .004, hw, .037), b=.004, grain="y", step=.5, rough=.004, rot=(p.rng.uniform(-.6, .6), 0, p.rng.uniform(-.6, .6)))
        x += w
    for t0, t1 in ((-.93, -.60), (.62, .93)):
        x = t0 * BL / 2
        while x < t1 * BL / 2:
            w = .155
            t = (x + w / 2) / (BL / 2)
            hw, sh, _k = boat_line(t)
            dk.block((x + .003, -hw * .97, sh - .035), (x + w - .003, hw * .97, sh - .010), b=.004, grain="y", rough=.003, rot=(0, 0, p.rng.uniform(-.5, .5)))
            x += w
    for t in (-.42, .02, .44):
        hw, sh, _k = boat_line(t)
        wood.block((t * BL / 2 - .045, -hw, sh - .075), (t * BL / 2 + .045, hw, sh - .015), b=.008, grain="y")
    # canopy: woven split bamboo over hoops
    X0, X1 = -1.75, 1.05

    def hood(x, a, lift=0.0):
        t = x / (BL / 2)
        hw, sh, _k = boat_line(t)
        sagx = .04 * math.sin(math.pi * (x - X0) / (X1 - X0))
        h = 1.13 - sagx + .02 * nz(x * 2, a)
        c, s = math.cos(a), math.sin(a)
        return Vector((x, (hw + .035 + lift) * abs(c) ** .72 * (1 if c > 0 else -1), sh + .02 + (h + lift) * s ** .85 if s > 0 else sh + .02))
    p.sheet(lambda u, v: tuple(hood(lerp(X0, X1, v), math.pi * u, -.004)), 60, 30, "riverside_bamboo_old", (2.9, 2.8), thickness=.004)
    bam = {m: Batch(p, m, 60) for m in ("riverside_bamboo", "riverside_bamboo_old")}
    NA, NX = 56, 58
    sx, sa = (X1 - X0) / NX, math.pi / NA

    def strip(q0, q1, side):
        """A flat split of bamboo between two hood points, given as (x, angle, lift) triples."""
        bt = bam["riverside_bamboo" if p.rng.random() < .72 else "riverside_bamboo_old"]
        return bt, q0, q1, side
    for i in range(NX):  # hoops across: two over, two under
        x = X0 + (i + .5) * sx
        bt = bam["riverside_bamboo" if p.rng.random() < .7 else "riverside_bamboo_old"]
        prev, run = None, 0
        for j in range(NA + 1):
            up = .009 if ((j + i) // 2) % 2 else .002
            a = math.pi * j / NA
            q0, q1 = hood(x - sx * .46, a, up), hood(x + sx * .46, a, up)
            v = (bt.bm.verts.new(q0), bt.bm.verts.new(q1))
            if prev:
                f = bt.bm.faces.new((prev[0], prev[1], v[1], v[0]))
                for loop, uv in zip(f.loops, ((0, run), (.045, run), (.045, run + .055), (0, run + .055))):
                    loop[bt.uv].uv = (uv[0] + i * .13, uv[1] + i * .37)
            prev = v
            run += .055
    for j in range(NA):
        a = math.pi * (j + .5) / NA
        bt = bam["riverside_bamboo" if p.rng.random() < .7 else "riverside_bamboo_old"]
        prev, run = None, 0
        for i in range(NX + 1):
            up = .002 if ((j + i) // 2) % 2 else .009
            x = X0 + i * sx
            v = (bt.bm.verts.new(hood(x, a - sa * .46, up)), bt.bm.verts.new(hood(x, a + sa * .46, up)))
            if prev:
                f = bt.bm.faces.new((prev[0], prev[1], v[1], v[0]))
                for loop, uv in zip(f.loops, ((0, run), (.045, run), (.045, run + .05), (0, run + .05))):
                    loop[bt.uv].uv = (uv[0] + j * .17, uv[1] + j * .29)
            prev = v
            run += .05
    for x in (X0 + .02, -1.05, -.35, .35, X1 - .02):  # inner hoops and lashed outer battens
        bam["riverside_bamboo"].tube([hood(x, math.pi * k / 24, -.022) for k in range(25)], .015, sides=7)
    for a in (.28, .62, 1.05, math.pi / 2, math.pi - 1.05, math.pi - .62, math.pi - .28):
        bam["riverside_bamboo"].tube([hood(lerp(X0 - .05, X1 + .05, k / 10), a, .022) for k in range(11)], .013, sides=7)
        for x in (X0 + .1, -.35, X1 - .1):
            c = hood(x, a, .022)
            for d in (-.01, .012):
                b["riverside_rope"].tube([c + Vector((d, .017 * math.cos(k * math.pi / 3), .017 * math.sin(k * math.pi / 3))) for k in range(7)], .004, sides=5)
    for bt in bam.values():
        bt.done(closed=False)
    # steering oar at the high stern, two rowing oars, a pole, rope, a clay pot and a plastic can
    pole = b["riverside_bamboo_old"]

    def oar(a, c, blade, width):
        a, c = Vector(a), Vector(c)
        pole.tube([a, a.lerp(c, .5), c], [.021, .025, .022], sides=10)
        d = (c - a).normalized()
        m = Matrix.Translation(c - d * .15) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()

        def shape(v, m=m, blade=blade):
            q = m.inverted() @ v
            q.x *= lerp(.35, 1.0, clamp(q.z / blade * 1.6)) * (1 - .25 * clamp((q.z / blade - .8) * 5))
            return m @ q
        wood.block((-width / 2, -.010, 0), (width / 2, .010, blade), b=.007, step=.06, grain="z", m=m, warp=shape)
    oar((-2.95, .18, 1.55), (-5.15, -.35, -.55), .95, .26)
    oar((1.35, .30, .52), (3.95, .22, 1.02), .62, .17)
    oar((1.30, -.34, .52), (3.90, -.18, 1.02), .62, .17)
    pole.tube([(-3.3, -.42, .92), (0, -.98, .82), (3.1, -.62, .85)], [.022, .026, .017], sides=9)
    for k in range(3):
        c = (-3.62, 0)
        b["riverside_rope"].rope([((.20 - .035 * k) * math.cos(a * math.pi / 9) + c[0] + .95, (.20 - .035 * k) * math.sin(a * math.pi / 9), .705 - .0 + .012 + .022 * k) for a in range(19)], .013)
    p.lathe([(0, .04), (.09, .042), (.14, .10), (.15, .17), (.11, .235), (.07, .26), (.085, .285), (.075, .285), (.06, .262), (0, .25)], "terracotta", sides=32, origin=(1.55, .33, 0))
    b["riverside_tarp_blue"].block((1.42, -.50, .04), (1.72, -.18, .30), b=.05, step=.07, rough=.02)
    b.done()


# ------------------------------------------------------------ ferry
FL, FB = 20.0, 5.2


def ferry_half(x):
    t = (x + FL / 2) / FL
    return FB / 2 * (1 - clamp((t - .60) / .40) ** 2.3) * (1 - .10 * clamp((.12 - t) / .12) ** 2)


def ferry_deck(x):
    t = (x + FL / 2) / FL
    return .92 + .62 * clamp((t - .55) / .45) ** 2


@piece("kit.riverside.ferry", size=(20.0, 5.68, 5.96), pivot="waterline, centre; bow +X", draught=0.8)
def _(p):
    """Hooghly 'solar punt': an original small electric ferry. Cream topsides, teal sheer band, one long solar canopy, a glass
    wheelhouse set to port so crowds can pass, slatted benches back to back."""
    # hull skins
    def hull(u, v, side):
        x = lerp(-FL / 2, FL / 2, u)
        w, dz = ferry_half(x), ferry_deck(x)
        rake = 1.0 * clamp((u - .8) / .2) ** 2 * (1 - v)  # the stem leans forward
        keel = -.80 + .95 * clamp((u - .82) / .18) ** 2 + .55 * clamp((.16 - u) / .16) ** 1.5
        def level(h):  # rows follow the water line and the sheer band, so paint edges are clean
            return clamp((h - keel) / (dz - keel)) ** (1 / 1.12)
        wl, band = max(.02, level(.16)), level(dz - .27)
        s = lerp(0, wl, v / .4) if v < .4 else lerp(wl, band, (v - .4) / .48) if v < .88 else lerp(band, 1, (v - .88) / .12)
        y = w * (min(1.0, (s / .42)) ** (.62 + .5 * u) * lerp(.90, .86, u) + (.14 - .04 * (1 - u)) * clamp((s - .42) / .58))
        z = lerp(keel, dz, s ** 1.12)
        return (x - rake * (1 if u > .8 else 0), side * max(y, .02), z)
    for side in (-1, 1):
        ob = p.sheet(lambda u, v, s=side: hull(u, v, s), 110, 50, "riverside_gloss_ferry_cream", (FL, 2.4), thickness=.010)
        paint_faces(ob, ["riverside_gloss_ferry_cream", "riverside_ferry_bottom", "riverside_gloss_ferry_teal"], lambda c: 1 if c.z < .16 else 2 if c.z > ferry_deck(c.x + (.5 * clamp((c.x - 6) / 4) ** 2 * .3)) - .28 else 0)
    p.sheet(lambda u, v: (-FL / 2 + .02, lerp(-1, 1, u) * abs(hull(0, v, 1)[1]), hull(0, v, 1)[2]), 10, 24, "riverside_gloss_ferry_cream", (4, 1.6), thickness=.012)
    # deck plate
    p.sheet(lambda u, v: (lerp(-FL / 2 + .02, FL / 2 - .30, u), lerp(-1, 1, v) * (ferry_half(lerp(-FL / 2 + .02, FL / 2 - .30, u)) - .01), ferry_deck(lerp(-FL / 2 + .02, FL / 2 - .3, u)) - .03),
            90, 6, "riverside_deck_plate", (FL, FB), thickness=.012)
    b = Bins(p)
    r = p.rng
    # rubbing strake, bulwark cap and stanchions
    line = [lerp(-FL / 2 + .03, FL / 2 - .06, k / 60) for k in range(61)]
    for side in (-1, 1):
        b["rubber"].tube([(x, side * (ferry_half(x) + .035), ferry_deck(x) - .10) for x in line], .062, sides=10)
        b["rubber"].tube([(x, side * (ferry_half(x) * .985 + .02), .42 + .3 * clamp((x - 2) / 8) ** 2) for x in line[:56]], .045, sides=8)
        ob = p.sheet(lambda u, v, s=side: (lerp(4.6, FL / 2 - .05, u), s * ferry_half(lerp(4.6, FL / 2 - .05, u)) * (1 + .03 * v) + s * .004, ferry_deck(lerp(4.6, FL / 2 - .05, u)) + v * (.42 + .30 * u) * clamp(u * 9)),
                     40, 6, "riverside_gloss_ferry_cream", (.7, 5.2), thickness=.012)
        b["riverside_sal_varnish"].tube([(x, side * ferry_half(x) * 1.03 + side * .004, ferry_deck(x) + (.42 + .30 * (x - 4.6) / 5.35) * clamp((x - 4.6) / 5.35 * 9) + .02) for x in line if x > 4.65], .036, sides=10)
    # passenger rails, posts, canopy
    top = 3.30
    posts = [-9.1 + 1.72 * k for k in range(9)]
    for side in (-1, 1):
        for i, x in enumerate(posts):
            y = side * (ferry_half(x) - .12)
            b["riverside_gloss_ferry_cream"].tube([(x, y, .88), (x, y, 2.85), (x, y - side * .05, 3.10), (x, y - side * .30, top - .02)], .034, sides=12)
            b["riverside_gloss_ferry_cream"].block((x - .07, y - .07, .885), (x + .07, y + .07, .905), b=.005)
            if i < 8 and i != 4:  # panel and rails; bay 4 is the boarding gate
                x2 = posts[i + 1]
                for z in (1.62, 1.92):
                    b["riverside_gloss_ferry_teal"].tube([(x, y, z), (x2, side * (ferry_half(x2) - .12), z)], .021, sides=10)
                p.box((x + .05, y - .010, .98), (x2 - .05, y + .010, 1.52), "riverside_gloss_ferry_cream", bevel=.006)
                for z in (1.08, 1.25, 1.42):
                    b["riverside_gloss_ferry_cream"].tube([(x + .12, y + side * .012, z), (x2 - .12, y + side * .012, z)], .010, sides=6)
            elif i == 4:
                x2 = posts[5]
                b["riverside_gloss_ferry_orange"].tube([(x, y, 1.72), ((x + x2) / 2, y, 1.60), (x2, y, 1.72)], .012, sides=8)
        for i in range(8):  # rolled rain blinds under the eave
            x, x2, y = posts[i] + .06, posts[i + 1] - .06, side * (FB / 2 - .20)
            b["riverside_tarp_blue"].tube([(lerp(x, x2, k / 8), y + .008 * nz(k * .9, i), 2.90 - .012 * math.sin(math.pi * k / 8)) for k in range(9)], .062, sides=10)
            for k in (.2, .8):
                q = lerp(x, x2, k)
                b["riverside_rope"].tube([(q, y + .068 * math.cos(a * math.pi / 5), 2.895 + .070 * math.sin(a * math.pi / 5)) for a in range(11)], .006, sides=5)

    def roof(u, v, lift=0.0):
        x = lerp(-9.7, 5.15, u)
        s = 2 * v - 1
        return (x, s * (FB / 2 + .10), top + .20 * (1 - s * s) + .10 * clamp((u - .8) / .2) ** 2 + lift)
    p.sheet(roof, 60, 16, "riverside_gloss_ferry_cream", (14.9, 5.4), thickness=.05, smooth=40)
    for side in (0, 1):
        b["riverside_gloss_ferry_teal"].tube([Vector(roof(k / 20, side)) + Vector((0, 0, -.01)) for k in range(21)], .045, sides=10)
    for u in (0, 1):
        b["riverside_gloss_ferry_teal"].tube([Vector(roof(u, k / 12)) for k in range(13)], .045, sides=10)
    for x in posts[:9]:  # roof bows
        u = (x + 9.7) / 14.85
        b["riverside_gloss_ferry_cream"].tube([Vector(roof(u, .06 + .88 * k / 12)) + Vector((0, 0, -.055)) for k in range(13)], .026, sides=8)
    for i in range(7):  # solar panels lying to the camber
        x0 = -9.35 + 1.80 * i
        for sx in (-1, 1):
            u0 = (x0 + .85 + 9.7) / 14.85
            q = Vector(roof(u0, .5 + sx * .21))
            tilt = math.degrees(math.atan(.20 * 4 * .42 / FB * 2)) * -sx
            b["home_aluminium"].block((x0, q.y - .50, q.z + .055), (x0 + 1.70, q.y + .50, q.z + .092), b=.004, rot=(tilt, 0, 0))
            for a in range(5):
                for c in range(3):
                    b["riverside_solar_glass"].block((x0 + .03 + a * .330, q.y - .475 + c * .318, q.z + .088), (x0 + .03 + a * .330 + .320, q.y - .475 + c * .318 + .310, q.z + .0955),
                                                     b=.002, rot=(tilt, 0, 0), pivot=(x0 + .85, q.y, q.z + .0735))
    # benches: two back-to-back rows down the middle and one each side
    def bench(x0, x1, y, facing, back=True):
        for x in [lerp(x0 + .12, x1 - .12, k / 3) for k in range(4)]:
            b["riverside_iron_green"].tube([(x, y - .19, .89), (x, y - .19, 1.31), (x, y + .19, 1.31), (x, y + .19, .89)], .016, sides=8)
        for k in range(5):
            b["riverside_sal_varnish"].block((x0, y - .205 + k * .084, 1.325), (x1, y - .205 + k * .084 + .072, 1.350), b=.005, grain="x")
        if back:
            for k in range(3):
                z = 1.48 + k * .125
                yy = y - facing * (.21 + .03 * k)
                b["riverside_sal_varnish"].block((x0, yy - .011, z), (x1, yy + .011, z + .095), b=.005, grain="x")
            for x in (x0 + .12, x1 - .12):
                b["riverside_iron_green"].tube([(x, y - facing * .19, 1.30), (x, y - facing * .29, 1.86)], .014, sides=8)
    for x0, x1 in ((-8.6, -6.2), (-5.7, -3.3), (.1, 2.5)):
        bench(x0, x1, .30, 1)
        bench(x0, x1, -.30, -1)
    for side in (-1, 1):
        bench(-8.9, -6.5, side * 2.10, -side, back=False)
        bench(-5.6, -3.2, side * 2.10, -side, back=False)
    # motor casing aft, wheelhouse forward (to port)
    p.box((-9.72, -1.0, .88), (-9.0, 1.0, 1.62), "riverside_gloss_ferry_teal", bevel=.03, segments=3)
    for k in range(9):
        b["steel_dark"].block((-8.996, -.8 + k * .18, 1.02), (-8.985, -.70 + k * .18, 1.42), b=.003)
    X0, X1, Y0, Y1, D = 3.0, 4.95, -.35, 1.85, .90
    p.box((X0, Y0, D), (X1, Y1, D + 1.02), "riverside_gloss_ferry_cream", bevel=.03, segments=3)
    p.box((X0 - .004, Y0 - .004, D + .62), (X1 + .004, Y1 + .004, D + .80), "riverside_gloss_ferry_teal", bevel=.004)
    rake = .22
    zt = D + 2.26
    corners = [((X0, Y0), (X0, Y0)), ((X1, Y0), (X1 + rake, Y0)), ((X1, Y1), (X1 + rake, Y1)), ((X0, Y1), (X0, Y1))]
    for lo, hi in corners:
        bar(b["riverside_gloss_ferry_cream"], (lo[0] + (.035 if lo[0] == X0 else -.035), lo[1] + (.035 if lo[1] == Y0 else -.035), D + 1.0),
            (hi[0] + (.035 if lo[0] == X0 else -.035), hi[1] + (.035 if lo[1] == Y0 else -.035), zt), .075, .075, .010)
    for y in (lerp(Y0, Y1, 1 / 3), lerp(Y0, Y1, 2 / 3)):
        bar(b["riverside_gloss_ferry_cream"], (X1 - .03, y, D + 1.0), (X1 + rake - .03, y, zt), .05, .05, .006)
    p.sheet(lambda u, v: (X1 - .03 + rake * v, lerp(Y0 + .04, Y1 - .04, u), lerp(D + 1.0, zt, v)), 2, 2, "glass_window", (2, 1.2), thickness=.006)
    for y in (Y0 + .03, Y1 - .03):
        p.sheet(lambda u, v, y=y: (lerp(X0 + .05, X1 - .05 + rake * v, u), y, lerp(D + 1.0, zt, v)), 2, 2, "glass_window", (2, 1.2), thickness=.006)
        bar(b["riverside_gloss_ferry_cream"], (3.95, y, D + 1.0), (3.95, y, zt), .05, .05, .006)
    # console, wheel, seat inside
    p.box((4.35, .15, D + .9), (4.85, 1.35, D + 1.18), "steel_dark", bevel=.03, segments=3)
    b["riverside_sal_varnish"].tube([(4.25, .75 + .24 * math.cos(k * math.pi / 12), D + 1.20 + .24 * math.sin(k * math.pi / 12)) for k in range(25)], .017, sides=8, cap=False)
    for k in range(3):
        a = k * math.pi / 3
        b["riverside_brass_worn"].tube([(4.25, .75 + .23 * math.cos(a), D + 1.2 + .23 * math.sin(a)), (4.25, .75 - .23 * math.cos(a), D + 1.2 - .23 * math.sin(a))], .009, sides=6)
    # name boards (blank), lifebuoys, fenders, lamps, mast, bitts, anchor line
    for side in (-1, 1):
        p.box((-1.95 + .0, side * (FB / 2 + .125) - .012, top - .02), (.45, side * (FB / 2 + .125) + .012, top + .26), "riverside_gloss_ferry_teal", bevel=.008)
        p.box((-1.90, side * (FB / 2 + .138) - .003, top + .02), (.40, side * (FB / 2 + .138) + .003, top + .22), "sign_face", bevel=.002)
        for x in (-7.3, -.45, 1.75):
            y = side * (FB / 2 - .09)
            ring = [(x + .29 * math.cos(k * math.pi / 14), y + side * .06, 1.52 + .29 * math.sin(k * math.pi / 14)) for k in range(29)]
            b["riverside_lifebuoy"].tube(ring, .062, sides=12, cap=False)
            for q in range(4):
                a = math.pi / 4 + q * math.pi / 2
                b["riverside_gloss_ferry_cream"].tube([(x + .29 * math.cos(a + d), y + side * .06, 1.52 + .29 * math.sin(a + d)) for d in (-.13, 0, .13)], .065, sides=12)
        for x in (-8.2, -5.0, -1.6, 1.8, 5.2):
            tyre(b, (x, side * (ferry_half(x) + .16), .44), 0, .30, .10)
            for d in (-.05, .05):
                b["riverside_rope"].tube([(x + d, side * (ferry_half(x) + .19), .74), (x + d * .6, side * (ferry_half(x) + .06), ferry_deck(x) + .10)], .011, sides=6)
    b["riverside_gloss_ferry_cream"].tube([(3.9, .75, top + .1), (3.9, .75, 5.05)], [.035, .022], sides=10)
    b["riverside_lamp_deck"].tube([(3.9, .75, 5.05), (3.9, .75, 5.15)], .045, sides=12)
    for y, m in ((Y0 - .05, "riverside_lamp_nav_green"), (Y1 + .05, "riverside_lamp_nav_red")):
        b["steel_dark"].block((4.5, y - .05, 3.02), (4.7, y + .05, 3.05), b=.004)
        b[m].tube([(4.6, y, 3.05), (4.6, y, 3.15)], .035, sides=12)
    for x in (-7.8, -4.5, -1.2, 1.6):
        b["riverside_lamp_deck"].block((x - .28, -.05, top + .075), (x + .28, .05, top + .105), b=.01)
    for x, y in ((8.1, 0), (-9.35, 1.6), (-9.35, -1.6)):
        z = ferry_deck(x) - .03
        for d in (-.14, .14):
            b["riverside_iron_tar"].tube([(x, y + d, z), (x, y + d, z + .30), (x, y + d, z + .33)], [.05, .05, .062], sides=14)
        b["riverside_iron_tar"].tube([(x, y - .25, z + .18), (x, y + .25, z + .18)], .024, sides=8)
    for k in range(4):
        b["riverside_rope"].rope([((.26 - .04 * (k % 2)) * math.cos(a * math.pi / 9) + 7.1, (.26 - .04 * (k % 2)) * math.sin(a * math.pi / 9) - .4, ferry_deck(7.1) + .01 + .034 * k) for a in range(19)], .019)
    b.done()
    del r


def tyre(b, at, yaw, R, w):
    """An old car tyre hung as a fender; its axle lies along Y before yaw."""
    x, y, z = at
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    bt = b["rubber"]
    n, prof = 32, [(R * .60, -.75), (R * .80, -1), (R * .95, -.86), (R, -.5), (R, .5), (R * .95, .86), (R * .80, 1), (R * .60, .75), (R * .66, .55), (R * .9, .5), (R * .9, -.5), (R * .66, -.55)]
    rings = []
    for k in range(n):
        a = 2 * math.pi * k / n
        ring = []
        for rad, d in prof:
            rad *= 1 - (.018 if rad == R and k % 2 else 0)
            u, v = rad * math.cos(a), d * w / 1.0 * .8
            ring.append(bt.bm.verts.new((x + u * c - v * s, y + u * s + v * c, z + rad * math.sin(a))))
        rings.append(ring)
    m = len(prof)
    for k in range(n):
        for j in range(m):
            bt.bm.faces.new((rings[k][j], rings[(k + 1) % n][j], rings[(k + 1) % n][(j + 1) % m], rings[k][(j + 1) % m]))


# ------------------------------------------------------------ jetty
@piece("kit.riverside.pontoon", size=(18.0, 6.3, 2.69), pivot="waterline, centre; deck at +0.90", draught=0.7, deck=0.90)
def _(p):
    L, W, D = 9.0, 3.0, .90
    b = Bins(p)
    ob = p.box((-L, -W, -.70), (L, W, D - .012), "riverside_iron_tar", bevel=.05, segments=3, cuts=0)
    del ob
    for x in [lerp(-L + .02, L - .02, k / 5) for k in range(1, 5)]:  # weld seams and stiffener bands
        for y in (-W - .006, W + .006):
            b["riverside_iron_tar"].block((x - .035, y - .010, -.68), (x + .035, y + .010, D - .06), b=.004)
    for y in (-W - .02, W + .02):
        b["riverside_iron_rust"].block((-L, y - .035, D - .16), (L, y + .035, D - .04), b=.01, step=.8, rough=.004)
        b["riverside_iron_rust"].block((-L, y - .018, -.04), (L, y + .018, .06), b=.006, step=.6, rough=.006)
    for i in range(6):  # deck plates, slightly uneven
        for j in range(2):
            x0, y0 = -L + 3.0 * i, -W + 3.0 * j
            b["riverside_deck_plate"].block((x0 + .004, y0 + .004, D - .014), (x0 + 2.996, y0 + 2.996, D - p.rng.uniform(0, .003)), b=.003, step=.5, rough=.0025, freq=1.5, grain="y")
    for x in (-6.5, 0, 6.5):  # hatches
        b["riverside_iron_green"].block((x - .36, -.36, D), (x + .36, .36, D + .055), b=.012)
        for k in range(8):
            a = (k + .5) * math.pi / 4
            b["riverside_iron_rust"].rivet((x + .29 * math.cos(a), .29 * math.sin(a), D + .055), (0, 0, 1), .02)
    for x in (-7.8, -3.2, 3.2, 7.8):  # bitts on the river edge
        for d in (-.18, .18):
            b["riverside_iron_tar"].tube([(x + d, -2.62, D), (x + d, -2.62, D + .36), (x + d, -2.62, D + .365), (x + d, -2.62, D + .40)], [.075, .075, .10, .095], sides=18)
        b["riverside_iron_tar"].block((x - .36, -2.76, D), (x + .36, -2.48, D + .022), b=.005)
    for x in [lerp(-8.2, 8.2, k / 9) for k in range(10)]:
        tyre(b, (x, -W - .14, .36 + p.rng.uniform(-.04, .04)), p.rng.uniform(-4, 4), .32, .11)
        for d in (-.06, .06):
            b["riverside_rope"].tube([(x + d, -W - .16, .68), (x + d * .5, -W - .05, D + .01), (x + d * .4, -W + .10, D + .015)], .013, sides=6)
    # railing round three sides with a gap for the gangway
    run = [((-L + .1, -W + .1), (-L + .1, W - .1)), ((L - .1, -W + .1), (L - .1, W - .1)), ((-L + .1, W - .1), (-1.6, W - .1)), ((1.6, W - .1), (L - .1, W - .1))]
    for a, c in run:
        n = max(2, round(math.dist(a, c) / 1.45))
        for k in range(n + 1):
            x, y = lerp(a[0], c[0], k / n), lerp(a[1], c[1], k / n)
            b["riverside_iron_green"].tube([(x, y, D), (x, y, D + 1.06)], .024, sides=10)
            b["riverside_iron_green"].block((x - .06, y - .06, D), (x + .06, y + .06, D + .012), b=.003)
        for z in (.36, .72, 1.07):
            b["riverside_iron_green"].tube([(lerp(a[0], c[0], k / 6), lerp(a[1], c[1], k / 6), D + z - .006 * (k % 2)) for k in range(7)], .021, sides=10)
    for k in range(5):  # a coil of hawser by the bitts
        R = .34 - .025 * (k % 3)
        b["riverside_rope"].rope([(5.4 + R * math.cos(a * math.pi / 10), -2.2 + R * math.sin(a * math.pi / 10), D + .025 + .044 * k) for a in range(21)], .026)
    b.done()


@piece("kit.riverside.gangway", size=(2.62, 20.66, 1.57), pivot="middle of the shore hinge, walking level; runs to -Y, level: the game tilts it with the tide")
def _(p):
    L, W, H = 20.0, 1.25, 1.18
    b = Bins(p)
    g, sal = b["riverside_iron_green"], b["riverside_wood_deck"]
    n = 14
    for sx in (-1, 1):
        x = sx * W
        for z in (-.10, H):
            bar(g, (x, 0, z), (x, -L, z), .09, .09, .006)
        bar(g, (x, 0, H * .52), (x, -L, H * .52), .04, .04, .004)
        for k in range(n + 1):
            y = -L * k / n
            bar(g, (x, y - (.03 if k == 0 else -.03 if k == n else 0), -.08), (x, y - (.03 if k == 0 else -.03 if k == n else 0), H), .06, .05, .004)
            if k < n:
                y2 = -L * (k + 1) / n
                a, c = ((y, -.06), (y2, H - .04)) if k % 2 else ((y, H - .04), (y2, -.06))
                angle_iron(g, (x - sx * .02, a[0], a[1]), (x - sx * .02, c[0], c[1]), .045, .007)
            for z in (-.08, H - .02):  # gusset plates with rivets
                g.block((x + sx * .046, max(y - .13, -L), z - .09), (x + sx * .055, min(y + .13, 0), z + .09), b=.003)
                for dy in (-.08, 0, .08):
                    if -L + .02 < y + dy < -.02:
                        for dz in (-.045, .045):
                            b["riverside_iron_rust"].rivet((x + sx * .055, y + dy, z + dz), (sx, 0, 0), .012)
    for k in range(n + 1):
        y = clamp(-L * k / n, -L + .04, -.04)
        bar(g, (-W, y, -.13), (W, y, -.13), .06, .09, .004)
    y, i = -.02, 0
    while y > -L + .05:  # 75 mm sal boards with treads
        w = p.rng.uniform(.18, .235)
        sal.block((-W + .06, max(y - w, -L), -.076 + p.rng.uniform(-.003, .003)), (W - .06, y - .009, -.001 + p.rng.uniform(-.004, .003)), b=.006, step=.35, rough=.004, grain="x",
                  rot=(0, p.rng.uniform(-.25, .25), p.rng.uniform(-.2, .2)))
        if i % 3 == 1:
            b["riverside_wood_wet"].block((-W + .22, y - w / 2 - .022, -.002), (W - .22, y - w / 2 + .022, .020), b=.005, grain="x")
        y -= w
        i += 1
    for x in (-.75, .75):  # hinge at the shore, rollers at the pontoon
        b["riverside_iron_tar"].tube([(x - .18, .06, -.10), (x + .18, .06, -.10)], .055, sides=16)
        b["riverside_iron_tar"].block((x - .12, -.04, -.17), (x + .12, .16, -.13), b=.006)
        b["riverside_iron_tar"].tube([(x - .10, -L + .14, -.235), (x + .10, -L + .14, -.235)], .085, sides=20)
        b["riverside_iron_tar"].block((x - .14, -L + .05, -.25), (x - .115, -L + .23, -.10), b=.004)
        b["riverside_iron_tar"].block((x + .115, -L + .05, -.25), (x + .14, -L + .23, -.10), b=.004)
    b["riverside_deck_plate"].block((-1.12, -L - .55, -.075), (1.12, -L - .01, -.058), b=.004, step=.3, rot=(26, 0, 0), pivot=(0, -L, -.066))
    b.done()


@piece("kit.riverside.waiting_shed", size=(8.6, 4.33, 3.24), pivot="floor, centred; open to -Y")
def _(p):
    """Riveted-angle frame, lapped tin roof, slatted benches, ticket window and a blank notice board."""
    b = Bins(p)
    g = b["riverside_iron_green"]
    X, Yf, Yb = 4.0, -1.8, 1.8
    frames = [-X + .05, -1.35, 1.35, X - .05]
    zf, zb, zr = 2.45, 2.45, 3.12
    for x in frames:
        for y in (Yf + .1, Yb - .1):
            bar(g, (x, y, 0), (x, y, zf), .075, .075, .005)
            g.block((x - .10, y - .10, 0), (x + .10, y + .10, .014), b=.003)
            for dx in (-.07, .07):
                for dy in (-.07, .07):
                    b["riverside_iron_rust"].rivet((x + dx, y + dy, .014), (0, 0, 1), .014)
            s = 1 if y < 0 else -1
            g.tube([(x, y, zf - .62), (x, y + s * .16, zf - .30), (x, y + s * .46, zf - .10), (x, y + s * .62, zf + .10)], .017, sides=8)
        bar(g, (x, Yf - .32, zf - .10), (x, 0, zr - .06), .05, .07, .004)
        bar(g, (x, 0, zr - .06), (x, Yb + .32, zb - .10), .05, .07, .004)
        bar(g, (x, Yf + .1, zf), (x, Yb - .1, zb), .05, .06, .004)
        bar(g, (x, 0, zf), (x, 0, zr - .05), .04, .04, .003)
    for y, z in ((Yf - .28, zf - .035), (Yf + .75, zf + .315), (-.09, zr - .025), (.09, zr - .025), (Yb - .75, zb + .315), (Yb + .28, zb - .035)):
        bar(g, (-X - .2, y, z), (X + .2, y, z), .05, .05, .003)
    mats = ["riverside_tin"] * 4 + ["riverside_tin_rust"]
    tin_roof(p, -X - .28, X + .28, (Yf - .36, zf - .03), (-.0, zr + .045), mats)
    tin_roof(p, -X - .28, X + .28, (Yb + .36, zb - .03), (.0, zr + .045), mats)
    b["riverside_tin_rust"].tube([(-X - .3, 0, zr + .05), (X + .3, 0, zr + .05)], .07, sides=12)
    # back wall: painted boards to 1.0 m, tin above on the ticket side
    x = -X + .1
    while x < X - .1:
        w = min(p.rng.uniform(.13, .17), X - .1 - x)
        b["planks_painted"].block((x + .002, Yb - .13, .06), (x + w - .002, Yb - .108, 1.05 + p.rng.uniform(-.006, .006)), b=.003, grain="z")
        x += w
    for z in (.12, .98):
        bar(g, (-X + .05, Yb - .09, z), (X - .05, Yb - .09, z), .035, .035, .003)
    # ticket booth in the +X bay
    bx0, bx1, by0, by1 = 2.05, 3.85, .25, 1.66
    for lo, hi in (((bx0, by0, .04), (bx1, by0 + .03, 1.0)), ((bx0, by0 + .03, .04), (bx0 + .03, by1, 2.35)), ((bx1 - .03, by0 + .03, .04), (bx1, by1, 2.35)),
                   ((bx0, by0, 1.62), (bx1, by0 + .03, 2.35)), ((bx0, by0, 1.0), (bx0 + .5, by0 + .03, 1.62)), ((bx1 - .5, by0, 1.0), (bx1, by0 + .03, 1.62))):
        p.box(lo, hi, "planks_painted", bevel=.004, grain="z")
    p.box((bx0 + .42, by0 - .16, .975), (bx1 - .42, by0 + .12, 1.005), "riverside_sal_varnish", bevel=.006, grain="x")
    for k in range(8):
        x = bx0 + .54 + k * .103
        b["riverside_iron_tar"].tube([(x, by0 + .015, 1.10), (x, by0 + .015, 1.62)], .006, sides=6)
    b["riverside_iron_tar"].tube([(bx0 + .5, by0 + .015, 1.10), (bx1 - .5, by0 + .015, 1.10)], .007, sides=6)
    p.box((bx0 + .15, by0 - .018, 1.78), (bx1 - .15, by0 - .002, 2.20), "sign_face", bevel=.003)
    # benches
    for x0, x1 in ((-3.7, -1.55), (-1.15, 1.15)):
        for x in (x0 + .1, x1 - .1):
            g.tube([(x, .95, 0), (x, .95, .43), (x, 1.38, .43), (x, 1.46, .90)], .018, sides=8)
            g.tube([(x, 1.38, .43), (x, 1.38, 0)], .018, sides=8)
        for k in range(5):
            b["riverside_wood_deck"].block((x0, .93 + k * .092, .450), (x1, 1.01 + k * .092, .474), b=.005, grain="x")
        for k in range(3):
            b["riverside_wood_deck"].block((x0, 1.395 + .022 * k, .58 + .115 * k), (x1, 1.418 + .022 * k, .67 + .115 * k), b=.005, grain="x", rot=(-10, 0, 0))
    # lamp, notice board
    b["riverside_iron_tar"].tube([(0, 0, zr - .06), (0, 0, 2.62)], .007, sides=6)
    p.lathe([(0, 2.64), (.03, 2.64), (.05, 2.60), (.16, 2.52), (.165, 2.51), (.05, 2.585), (0, 2.60)], "riverside_iron_green", sides=28)
    p.lathe([(0, 2.46), (.032, 2.475), (.038, 2.51), (.02, 2.56), (0, 2.57)], "riverside_lamp_deck", sides=18)
    p.box((-3.6, Yb - .165, 1.18), (-1.7, Yb - .135, 2.10), "riverside_sal_varnish", bevel=.006, grain="x")
    p.box((-3.54, Yb - .172, 1.24), (-1.76, Yb - .160, 2.04), "sign_face", bevel=.002)
    for x in (-3.4, -1.9):
        bar(g, (x, Yb - .12, 1.0), (x, Yb - .12, zb), .035, .035, .003)
    b.done()
