"""Riverside family, part 3: brick warehouse bays for the invented River Warehouse Gate, dock crane, jute bales.

  SOURCED  Pucca jute bale 120 x 45 x 50 cm, 180 kg, roped, hydraulically pressed (trade glossary,
           https://www.scribd.com/document/575024894/Glossery-of-Terms; not confirmed against an official standard).
  SOURCED  A preserved wharf crane: jib just over 9 m, radius just under 5 m, more than 6 m high, about 2.5 t
           (https://vertikal.net/en/news/story/14743/vintage-crane-restored). The crane here is my own larger design, 9.5 m high.
  SOURCED  (project report buildings.md 4.2, a design target) warehouses 1-2 storeys x 5.0 m, sheet or north-light roof, iron ties.
  ESTIMATE bay 5.0 m, wall 0.55 m, openings, buttresses, roof depth 6.0 m, cornice. No measured drawing of a Strand warehouse was found.

Wall modules: 5.0 wide, 5.0 high, outer face at y = 0, thickness to +Y. Stack: ground bay, upper bay at z = 5, cornice at z = 10.
Roof modules sit on z = 10 behind the wall, run 6.0 m to +Y from y = 0.3."""
import math

from mathutils import Matrix, Vector

from kit_riverside_lib import Bins, angle_iron, arc, bar, cells, clamp, grade, lerp, nz, spalled, tin_roof, upright
from pwkit import piece

T = .55
RED = ["riverside_brick_red", "riverside_brick_red", "riverside_brick_soot", "riverside_brick_dark"]
WARE = ["riverside_brick_ware", "riverside_brick_ware_1", "riverside_brick_ware_2", "riverside_brick_ware_3"]
RENDER = ["riverside_plaster_damp", "riverside_plaster_damp_1", "riverside_plaster_damp_2", "riverside_plaster_damp_3"]


def soot(p, ob, *cuts, marks=(), foot=True, seed=None):
    """Weathers a brick shell brick by brick: broad cloudy patches so the wall never reads as a tile, damp at the foot, dirt under
    ledges. marks are (x, z, half width, length, strength): black runs that hang from sills, gutters and vents."""
    s0 = p.rng.random() * 70 if seed is None else seed

    def value(c, n):
        v = .55 + 1.25 * nz(c.x * .42 + s0, c.z * .36, c.y * .4) + .75 * nz(c.x * 1.5 + s0, c.z * .9, c.y) + .55 * nz(c.x * 6, c.z * 13, c.y * 6 + s0)
        if foot:
            v += 1.5 * clamp((.95 + .5 * nz(c.x * 1.3, s0) - c.z) / .8)
        for x, z, w, L, k in marks:
            d = z - c.z
            if 0 < d < L:
                v += k * clamp((w * (1 + .3 * nz(c.x * 7, s0)) - abs(c.x - x)) / .10) * (1 - d / L)
        return v
    return grade(cells(p, upright(ob), *cuts), WARE, value, dither=.22)


def opening(cx, half, sill, spring, rise, n=18):
    """Segmental-arched opening outline, anticlockwise from the lower left."""
    R = (half * half + rise * rise) / (2 * rise)
    a = math.degrees(math.asin(clamp(half / R, -1, 1)))
    return [(cx - half, sill), (cx + half, sill)] + arc(cx, spring + rise - R, R, 90 - a, 90 + a, n), (cx, spring + rise - R, R, a)


def arch_bricks(b, spec, rings=2, y0=-.022, y1=.14, key=None):
    cx, cz, R, a = spec
    for k in range(rings):
        r0 = R + .006 + k * .118
        n = max(5, round(2 * math.radians(a + 2.5) * (r0 + .055) / .082))
        for i in range(n):
            t = 90 - (a + 2.5) + (i + .5) * 2 * (a + 2.5) / n
            m = Matrix.Translation((cx, 0, cz)) @ Matrix.Rotation(math.radians(90 - t), 4, "Y")
            w = 2 * math.radians(a + 2.5) * r0 / n / 2 - .004
            b[b.p.rng.choice(RED)].brick((-w, y0 + b.p.rng.uniform(-.005, .005), r0), (w, y1, r0 + .110), b=.008, rough=.0035, m=m)
    if key:
        b["riverside_stone_pale"].block((cx - .11, y0 - .035, cz + R - .02), (cx + .11, y1, cz + R + .30), b=.014, step=.08, rough=.004)


def wall(p, holes, door=None, z1=5.0, marks=()):
    """The brick mass. door is an outline that reaches the ground, holes are closed outlines."""
    if door:
        left = [(-2.5, 0)] + [door[0]] + list(reversed(door[2:])) + [door[1], (2.5, 0), (2.5, z1), (-2.5, z1)]
    else:
        left = [(-2.5, 0), (2.5, 0), (2.5, z1), (-2.5, z1)]
    soot(p, p.extrude(left, T, "riverside_brick_ware", bevel=.007, holes=holes), (0, .125), (2, .152), marks=tuple(marks) + ((0, 4.62, 2.5, .5, .8),))


def plinth(p, b, gaps=()):
    """Three plinth courses with a splayed top and a stone base, broken at doors; damp plaster patch on it."""
    spans, x = [], -2.5
    for a, c in gaps:
        spans.append((x, a))
        x = c
    spans.append((x, 2.5))
    for a, c in spans:
        soot(p, p.extrude([(-.10, .0), (.01, .0), (.01, .72), (-.0, .72), (-.10, .62)], c - a, "riverside_brick_ware", plane="yz", at=a, bevel=.006), (0, .125), (2, .15))
        s0 = p.rng.random() * 40
        spalled(p, lambda u, v, a=a, c=c: (lerp(a, c, u), -.098, lerp(.0, .60, v)), round((c - a) / .05), 12, (c - a, .6), "riverside_plaster_damp",
                lambda u, v, a=a, c=c: nz(lerp(a, c, u) * .9 + s0, v * 1.1, 5) + .4 * nz(lerp(a, c, u) * 4, v * 4, 2) + .5 * (v - .5) - .02, thickness=.017, cracks=2,
                stain=(RENDER, lambda c, n: 2.2 - 3 * c.z + 1.3 * nz(c.x * 1.4 + s0, c.z)))


def string_course(b, z, y=-.045, x0=-2.5, x1=2.5):
    r = b.p.rng
    n = round((x1 - x0) / .122)
    w = (x1 - x0) / n
    for i in range(n):  # headers, every second one pushed out as a dentil
        b[r.choice(RED)].brick((x0 + i * w + .004, y * (.5 if i % 2 else 1.1), z), (x0 + i * w + w - .004, .06, z + .070), b=.008, rough=.003, skip=("+y",))
    for i in range(n // 2):
        w2 = (x1 - x0) / (n // 2)
        b[r.choice(RED)].brick((x0 + i * w2 + .004, y * 1.5 + r.uniform(-.003, .003), z + .078), (x0 + i * w2 + w2 - .004, .06, z + .148), b=.008, rough=.003, skip=("+y",))


def iron_leaf(p, b, x0, x1, z0, z1, y, mat="riverside_iron_rust", yaw=0.0, hinge="left", top=None):
    """Half of a pair of boiler-plate doors: plate, riveted flat-bar straps, diagonal brace, strap hinges on pintles.
    top(x) gives the curved head."""
    top = top or (lambda x: z1)
    hx = x0 if hinge == "left" else x1
    m = Matrix.Translation((hx, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Translation((-hx, -y, 0))
    n = 10
    outline = [(x0, z0), (x1, z0)] + [(lerp(x1, x0, k / n), top(lerp(x1, x0, k / n))) for k in range(n + 1)]
    ob = p.extrude(outline, .008, mat, at=y, bevel=.002)
    ob.data.transform(m)
    q = b[mat]

    def strap(a, c, w=.075):
        a, c = Vector((a[0], y - .006, a[1])), Vector((c[0], y - .006, c[1]))
        d = (c - a)
        side = d.normalized().cross(Vector((0, 1, 0)))
        mm = m @ Matrix(((side.x, 0, d.normalized().x, a.x), (0, 1, 0, a.y), (side.z, 0, d.normalized().z, a.z), (0, 0, 0, 1)))
        q.block((-w / 2, -.006, 0), (w / 2, .006, d.length), b=.003, grain="z", m=mm)
        k = max(2, round(d.length / .16))
        for i in range(k + 1):
            q.rivet(mm @ Vector((0, -.006, lerp(.04, d.length - .04, i / k))), m.to_3x3() @ Vector((0, -1, 0)), .013)
    e = .04
    strap((x0 + e, z0 + .02), (x0 + e, top(x0 + e) - .03))
    strap((x1 - e, z0 + .02), (x1 - e, top(x1 - e) - .03))
    H = min(top(x0), top(x1)) - z0
    zs = [z0 + e, z0 + H * .5, z0 + H - e]
    for z in zs:
        strap((x0 + .08, z), (x1 - .08, z))
    strap((x0 + .09, zs[0] + .05), (x1 - .09, zs[1] - .05), .06)
    strap((x0 + .09, zs[1] + .05), (x1 - .09, zs[2] - .05), .06)
    s = 1 if hinge == "left" else -1
    for z in (z0 + H * .16, z0 + H * .84):
        q.tube([m @ Vector((hx + s * .01, y - .02, z - .07)), m @ Vector((hx + s * .01, y - .02, z + .07))], .022, sides=10)
        q.block((hx - s * .10 if s > 0 else hx - .02, y - .03, z - .035), (hx + .02 if s > 0 else hx + .10, y - .012, z + .035), b=.004)
    lx = x1 - .12 if s > 0 else x0 + .12
    q.tube([m @ Vector((lx, y - .012, z0 + H * .42)), m @ Vector((lx, y - .055, z0 + H * .43)), m @ Vector((lx, y - .055, z0 + H * .50)), m @ Vector((lx, y - .012, z0 + H * .51))], .011, sides=8)


def door_bay(p, yaws):
    out, spec = opening(0, 1.35, 0, 2.75, .62)
    wall(p, [], door=out, marks=((-.95, 3.86, .12, .9, 1.3), (.95, 3.86, .16, 1.2, 1.4), (-1.7, 3.78, .06, .8, 1.2)))
    b = Bins(p)
    plinth(p, b, [(-1.52, 1.52)])
    arch_bricks(b, spec, 3, key=True)
    cx, cz, R, _a = spec

    def head(x):
        return cz + math.sqrt(max(0, (R - .03) ** 2 - x * x)) - .01
    iron_leaf(p, b, -1.31, -.006, .30, 3, .26, hinge="left", top=head, yaw=yaws[0])
    iron_leaf(p, b, .006, 1.31, .30, 3, .26, hinge="right", top=head, yaw=yaws[1])
    p.box((-1.33, .47, .1), (1.33, .53, 3.32), "shop_soot", bevel=0)  # darkness behind the open leaf
    # stone jamb blocks, sill, loading step with worn edge, wheel guards
    r = p.rng
    for s in (-1, 1):
        for z in (.62, 2.52):
            b["riverside_stone_pale"].block((s * 1.44 - .11, -.03, z), (s * 1.44 + .11, .30, z + .26), b=.012, step=.08, rough=.004)
        b["riverside_iron_tar"].tube([(s * 1.52, -.16, 0), (s * 1.50, -.15, .32), (s * 1.44, -.10, .62)], [.10, .085, .05], sides=14)

    def worn(v):
        if v.z > .2:
            v.z -= .03 * math.exp(-(v.x / .6) ** 2) * math.exp(-((v.y + .62) / .2) ** 2)
        return v
    for x0, x1 in ((-1.40, -.42), (-.42, .50), (.50, 1.40)):
        b[r.choice(["riverside_stone", "riverside_stone_warm"])].block((x0 + .004, -.62, .0), (x1 - .004, .54, .29), b=.018, step=.09, rough=.006, freq=4, warp=worn)
        b["riverside_stone_damp"].block((x0 - .08 + .004, -.95, .0), (x1 + .08 - .004, -.60, .145), b=.016, step=.1, rough=.006, freq=4)
    string_course(b, 4.62)
    p.box((-.95, -.10, 3.86), (.95, -.055, 4.42), "riverside_iron_green", bevel=.01)
    p.box((-.90, -.106, 3.91), (.90, -.096, 4.37), "sign_face", bevel=.002)
    for x in (-1.70, 1.70):  # clear of the buttress coping (2.05), the rainwater pipe (1.95) and the arch
        tie_plate(b, x, 4.1)
    b.done()


BAY = "bottom centre, outer wall plane"


@piece("kit.riverside.warehouse_door_bay", size=(5.0, 1.5, 5.01), pivot=BAY)
def _(p):
    door_bay(p, (0, 24))


@piece("kit.riverside.warehouse_door_bay_b", size=(5.0, 1.5, 5.01), pivot=BAY)
def _(p):
    """Shut up for the day."""
    door_bay(p, (-1.2, 1.5))


def tie_plate(b, x, z):
    """Cast S-iron on the end of a tie rod."""
    pts = [(x + .17 * math.cos(math.radians(t)), z + .17 + .17 * math.sin(math.radians(t))) for t in range(20, 271, 25)]
    pts += [(x + .17 * math.cos(math.radians(t)), z - .17 + .17 * math.sin(math.radians(t))) for t in range(90, -161, -25)]
    b["riverside_iron_tar"].tube([(a, -.022, c) for a, c in pts], [.018 + .014 * math.sin(math.pi * i / (len(pts) - 1)) for i in range(len(pts))], sides=8)
    b["riverside_iron_tar"].block((x - .04, -.065, z - .04), (x + .04, .01, z + .04), b=.008)


def window_bay(p, states):
    """states, one per window: None is shut, or the two shutter angles and the set of lost panes."""
    a, sa = opening(-1.18, .55, 1.35, 3.10, .22)
    c, sc = opening(1.18, .55, 1.35, 3.10, .22)
    wall(p, [a, c], marks=((-1.8, 1.25, .10, .9, 1.4), (1.75, 1.25, .14, 1.1, 1.5), (.55, 1.25, .08, .7, 1.2)))
    b = Bins(p)
    plinth(p, b)
    for spec, state in ((sa, states[0]), (sc, states[1])):
        arch_bricks(b, spec, 2)
        cx, cz, R, _a = spec
        b["riverside_stone"].block((cx - .68, -.09, 1.24), (cx + .68, .30, 1.355), b=.016, step=.1, rough=.005)

        def head(x, cx=cx, cz=cz, R=R):
            return cz + math.sqrt(max(0, (R - .02) ** 2 - (x - cx) ** 2)) - .008
        if state is None:
            iron_leaf(p, b, cx - .54, cx - .004, 1.365, 3, .12, "riverside_iron_green", top=head)
            iron_leaf(p, b, cx + .004, cx + .54, 1.365, 3, .12, "riverside_iron_green", hinge="right", top=head, yaw=3)
        else:
            iron_leaf(p, b, cx - .54, cx - .004, 1.365, 3, -.01, "riverside_iron_green", top=head, yaw=state[0])
            iron_leaf(p, b, cx + .004, cx + .54, 1.365, 3, -.01, "riverside_iron_green", hinge="right", top=head, yaw=state[1])
            window(b, cx, .55, 1.355, head, lost=state[2])
        p.box((cx - .56, .47, 1.33), (cx + .56, .53, 3.36), "shop_soot", bevel=0)
    string_course(b, 4.62)
    b.done()


@piece("kit.riverside.warehouse_window_bay", size=(5.0, 0.8, 5.0), pivot=BAY)
def _(p):
    window_bay(p, ((-163, 154, {(1, 3), (2, 0)}), None))


@piece("kit.riverside.warehouse_window_bay_b", size=(5.0, 1.04, 5.0), pivot=BAY)
def _(p):
    window_bay(p, ((-118, 166, {(0, 4), (0, 3), (1, 1)}), (-168, 131, {(2, 2)})))


def window(b, cx, half, z0, head, y=.20, lost=()):
    """Bars and a steel sash with dusty panes; lost names the (column, row) of the missing ones."""
    for k in range(1, 8):
        x = cx - half + 2 * half * k / 8
        b["riverside_iron_tar"].tube([(x, y - .08, z0), (x, y - .08, head(x))], .011, sides=6)
    for f in (.33, .68):
        z = z0 + 1.7 * f
        b["riverside_iron_tar"].block((cx - half, y - .086, z - .02), (cx + half, y - .074, z + .02), b=.002)
    for k in range(4):
        x = cx - half + .02 + (2 * half - .04) * k / 3
        b["riverside_iron_rust"].block((x - .015, y, z0), (x + .015, y + .035, head(clamp(x, cx - half + .02, cx + half - .02))), b=.003)
    rows = 5
    for j in range(rows + 1):
        z = z0 + .02 + 1.76 * j / rows
        b["riverside_iron_rust"].block((cx - half + .02, y + .002, z - .013), (cx + half - .02, y + .033, z + .013), b=.003)
    for k in range(3):
        for j in range(rows):
            if (k, j) in lost:
                continue
            x = cx - half + .035 + (2 * half - .04) * k / 3
            z = z0 + .035 + 1.76 * j / rows
            b["glass_window" if b.p.rng.random() < .75 else "glass_dark"].block((x, y + .014, z), (x + .325, y + .019, z + .322), b=.001, rot=(b.p.rng.uniform(-.4, .4), 0, b.p.rng.uniform(-.4, .4)))


def blind_bay(p, seed, bare, patch=True):
    """A bricked-up arch with a louvred vent, and old limewash falling off."""
    out, spec = opening(0, 1.35, .72, 2.75, .62)
    wall(p, [out], marks=((-.3, 2.1, .12, 1.2, 1.5), (.35, 2.1, .08, .8, 1.3)))
    b = Bins(p)
    plinth(p, b)
    arch_bricks(b, spec, 3)
    soot(p, p.box((-1.36, .14, .70), (1.36, .50, 3.40), "riverside_brick_ware", bevel=0), (0, .125), (2, .15), marks=((0, 2.1, .5, 1.1, 1.2),))
    vent(b, 0, 2.55, .40, .13)

    def lost(u, v):
        x, z = lerp(-2.49, 2.49, u), lerp(.74, 4.60, v)
        cx, cz, R, _a = spec
        if abs(x) < 1.42 and z < 2.8 or math.hypot(x - cx, z - cz) < R + .40 and z > 2.7 and abs(x) < 1.8:
            return 1
        return nz(x * .55 + seed, z * .5, 2) + .42 * nz(x * 2.2 + seed, z * 2.2) + .18 * nz(x * 6, z * 6, seed) + .16 * (1.9 - z) + bare
    if patch:
        spalled(p, lambda u, v: (lerp(-2.49, 2.49, u), .002, lerp(.74, 4.60, v)), 104, 80, (5, 3.9), "riverside_plaster_worn", lost, thickness=.013, cracks=10,
                stain=(["riverside_plaster_worn", "riverside_plaster_worn_1", "riverside_plaster_worn_2", "riverside_plaster_worn_3"],
                       lambda c, n: .7 + 1.6 * nz(c.x * 2 + seed, c.z * .35) + .6 * nz(c.x * 7, c.z * 1.6, seed) + .9 * clamp((c.z - 4.0) / .6)))
    string_course(b, 4.62)
    b.done()


@piece("kit.riverside.warehouse_blind_bay", size=(5.0, 0.67, 5.0), pivot=BAY)
def _(p):
    blind_bay(p, 2.0, .10)


@piece("kit.riverside.warehouse_blind_bay_b", size=(5.0, 0.67, 5.0), pivot=BAY)
def _(p):
    blind_bay(p, 21.0, .38)


def vent(b, x, z, half, y):
    b["riverside_iron_rust"].block((x - half - .05, y - .03, z - half - .05), (x + half + .05, y + .02, z - half), b=.004)
    b["riverside_iron_rust"].block((x - half - .05, y - .03, z + half), (x + half + .05, y + .02, z + half + .05), b=.004)
    for s in (-1, 1):
        b["riverside_iron_rust"].block((x + s * (half + .025) - .025, y - .03, z - half), (x + s * (half + .025) + .025, y + .02, z + half), b=.004)
    n = round(half * 2 / .075)
    for k in range(n):
        zz = z - half + (k + .5) * 2 * half / n
        b["riverside_iron_rust"].block((x - half, y - .035, zz - .003), (x + half, y + .035, zz + .003), b=.002, rot=(38 + b.p.rng.uniform(-3, 3), 0, 0))


def upper_bay(p, states):
    """states, one per window: (left shutter angle or None if it has gone, right angle or None, panes lost)."""
    specs = [opening(x, .60, .95, 3.05, .60) for x in (-1.2, 1.2)]
    wall(p, [s[0] for s in specs], marks=((-1.85, .85, .12, .8, 1.4), (-.55, .85, .09, .6, 1.3), (1.8, .85, .15, .85, 1.5), (0, 3.7, .05, .7, 1.2)))
    b = Bins(p)
    for (_o, spec), (la, ra, gone) in zip(specs, states):
        arch_bricks(b, spec, 2, key=True)
        cx, cz, R, _a = spec
        b["riverside_stone"].block((cx - .74, -.10, .83), (cx + .74, .30, .955), b=.016, step=.1, rough=.005)

        def head(x, cx=cx, cz=cz, R=R):
            return cz + math.sqrt(max(0, (R - .02) ** 2 - (x - cx) ** 2)) - .008
        window(b, cx, .60, .955, head, lost=gone)
        if la is not None:
            iron_leaf(p, b, cx - .59, cx - .004, .965, 3, -.01 if abs(la) > 20 else .10, "riverside_iron_rust", top=head, yaw=la)
        if ra is not None:
            iron_leaf(p, b, cx + .004, cx + .59, .965, 3, -.01 if abs(ra) > 20 else .10, "riverside_iron_rust", hinge="right", top=head, yaw=ra)
        p.box((cx - .61, .47, .93), (cx + .61, .53, 3.68), "shop_soot", bevel=0)
    tie_plate(b, 0, 4.1)
    string_course(b, 4.62)
    b.done()


UPPER = dict(pivot="bottom centre, outer wall plane; stands at z=5")


@piece("kit.riverside.warehouse_upper_bay", size=(5.0, 0.87, 5.0), **UPPER)
def _(p):
    upper_bay(p, ((-158, 149, {(1, 3), (2, 0)}), (None, 6, {(0, 2)})))


@piece("kit.riverside.warehouse_upper_bay_b", size=(5.0, 1.06, 5.0), **UPPER)
def _(p):
    upper_bay(p, ((-2, 4, set()), (-166, 122, {(0, 0), (1, 0), (2, 3)})))


@piece("kit.riverside.warehouse_upper_bay_c", size=(5.0, 1.01, 5.0), **UPPER)
def _(p):
    upper_bay(p, ((-131, None, {(1, 4), (1, 2), (0, 1)}), (-155, 163, {(2, 1)})))


def buttress(p, h):
    """h is the height of the top of the weathering."""
    k = h * .45
    prof = [(.0, 0), (-.95, 0), (-.95, .60), (-.86, .72), (-.86, k), (-.52, k + .57), (-.52, h - .70), (0, h)]
    soot(p, p.extrude(prof, .78, "riverside_brick_ware", plane="yz", at=-.39, bevel=.009), (0, .125), (1, .125), (2, .15))
    b = Bins(p)
    z = k + .308
    b["riverside_stone"].block((-.45, -1.08, z - .045), (.45, -.38, z + .045), b=.014, step=.1, rough=.006, rot=(59, 0, 0))
    z = h - .323
    b["riverside_stone"].block((-.45, -.756, z - .045), (.45, .164, z + .045), b=.014, step=.1, rough=.006, rot=(53, 0, 0))
    # rainwater pipe in the angle
    b["riverside_iron_green"].tube([(.47, -.09, h + .1), (.47, -.09, .35), (.47, -.20, .18)], .052, sides=14)
    for z in [.9 + 2.1 * i for i in range(int(h / 2.15))]:
        b["riverside_iron_green"].tube([(.47, -.09, z), (.47, -.09, z + .10)], .066, sides=14)
        b["riverside_iron_rust"].block((.40, -.05, z + .02), (.54, .01, z + .06), b=.004)
    b.done()


@piece("kit.riverside.warehouse_buttress", size=(0.99, 0.96, 9.1), pivot="bottom centre, outer wall plane; covers a bay joint of two storeys")
def _(p):
    buttress(p, 9.0)


@piece("kit.riverside.warehouse_buttress_low", size=(0.99, 0.96, 4.7), pivot="bottom centre, outer wall plane; covers a bay joint of one storey")
def _(p):
    buttress(p, 4.6)


@piece("kit.riverside.warehouse_cornice", size=(5.0, 0.59, 1.23), pivot="bottom centre, outer wall plane; stands at z=10")
def _(p):
    """Corbelled brick cornice and a low parapet with stone coping."""
    b = Bins(p)
    string_course(b, .0, y=-.06)
    string_course(b, .155, y=-.10)
    for lo, hi in (((-2.5, -.17, .312), (2.5, .34, .42)), ((-2.5, -.02, .0), (2.5, .34, .311)), ((-2.5, -.03, .42), (2.5, .34, 1.12))):
        soot(p, p.box(lo, hi, "riverside_brick_ware", bevel=.006), (0, .125), (2, .15), marks=((0, 1.12, 2.5, .4, .9),), foot=False)
    r = p.rng
    for k in range(5):
        x = -2.5 + k
        b[r.choice(["riverside_stone", "riverside_stone_damp"])].block((x + .004, -.11, 1.12), (x + .996, .42, 1.22), b=.018, step=.11, rough=.007, freq=4, rot=(r.uniform(-.6, .6), r.uniform(-.3, .3), r.uniform(-.4, .4)))
    b.done()


def truss_end(b, x, y0, y1, z, zr, yr):
    g = b["riverside_iron_tar"]
    angle_iron(g, (x, y0, z), (x, y1, z), .07, .009)
    angle_iron(g, (x, y0, z + .02), (x, yr, zr - .10), .07, .009)
    angle_iron(g, (x, y1, z + .02), (x, yr, zr - .10), .07, .009)


@piece("kit.riverside.warehouse_roof_sawtooth", size=(5.0, 5.96, 2.5), pivot="front bottom edge middle; repeats every 6.0 m to +Y")
def _(p):
    """North-light bay: a long tin slope and a steep glazed face, on angle trusses with a valley gutter."""
    b = Bins(p)
    Z = 2.35
    for x in (-2.44, 0, 2.38):
        truss_end(b, x, .05, 5.95, .05, Z + .02, 4.45)
        for y, zz in ((1.6, .85), (3.1, 1.60)):
            angle_iron(b["riverside_iron_tar"], (x, y, .05), (x, y, zz), .05, .007)
    for k in range(5):
        y = lerp(.25, 4.3, k / 4)
        bar(b["riverside_iron_tar"], (-2.5, y, lerp(.13, Z - .15, k / 4)), (2.5, y, lerp(.13, Z - .15, k / 4)), .06, .06, .004)
    tin_roof(p, -2.5, 2.5, (.10, .16), (4.50, Z + .05), ["riverside_tin"] * 3 + ["riverside_tin_rust"] * 2)
    # glazed face, sloping away on the +Y side
    y0, z0, y1, z1 = 5.72, .30, 4.52, Z
    for k in range(9):
        x = -2.47 + 4.94 * k / 8
        bar(b["riverside_iron_rust"], (x, y0, z0), (x, y1, z1), .04, .05, .004)
    for f in (0, .5, 1):
        bar(b["riverside_iron_rust"], (-2.5, lerp(y0, y1, f), lerp(z0, z1, f)), (2.5, lerp(y0, y1, f), lerp(z0, z1, f)), .05, .05, .004)
    for k in range(8):
        for j in range(2):
            if (k, j) == (5, 0):
                continue
            xa, xb = -2.45 + 4.94 * k / 8, -2.49 + 4.94 * (k + 1) / 8
            f0, f1 = j * .5 + .012, j * .5 + .488
            tin = (k, j) == (2, 1)
            p.sheet(lambda u, v, xa=xa, xb=xb, f0=f0, f1=f1: (lerp(xa, xb, u), lerp(y0, y1, lerp(f0, f1, v)) + .018, lerp(z0, z1, lerp(f0, f1, v)) + .014), 2, 2,
                    "riverside_tin_rust" if tin else "glass_dark" if (k * 3 + j) % 4 == 0 else "glass_window", (.6, 1.1), thickness=.005)
    p.box((-2.5, 5.70, .04), (2.5, 6.0, .10), "riverside_tin_rust", bevel=.004)
    p.box((-2.5, 5.96, .10), (2.5, 6.0, .30), "riverside_tin_rust", bevel=.004)
    b["riverside_tin_rust"].tube([(-2.5, 4.50, Z + .07), (2.5, 4.50, Z + .07)], .06, sides=10)
    b.done()


@piece("kit.riverside.warehouse_roof_pitched", size=(5.0, 6.62, 2.1), pivot="front bottom edge middle; ridge at y = 3.0 along X")
def _(p):
    b = Bins(p)
    for x in (-2.44, 0, 2.38):
        truss_end(b, x, .0, 6.0, .05, 1.85, 3.0)
        angle_iron(b["riverside_iron_tar"], (x, 3.0, .05), (x, 3.0, 1.72), .05, .007)
    for k in range(4):
        for s in (-1, 1):
            y = 3 + s * lerp(2.9, .12, k / 3)
            z = lerp(.10, 1.74, k / 3)
            bar(b["riverside_iron_tar"], (-2.5, y, z), (2.5, y, z), .06, .06, .004)
    for s in (-1, 1):
        tin_roof(p, -2.5, 2.5, (3 + s * 3.25, -.02), (3.0, 1.84), ["riverside_tin"] * 3 + ["riverside_tin_rust"] * 2)
    b["riverside_tin_rust"].tube([(-2.5, 3.0, 1.85), (2.5, 3.0, 1.85)], .085, sides=12)
    b["riverside_iron_tar"].tube([(-2.5, -.30, -.08), (2.5, -.30, -.10)], .07, sides=12)
    b.done()


@piece("kit.riverside.warehouse_gate", size=(7.33, 3.54, 7.24), pivot="bottom centre, outer wall plane; clear opening 4.2 x 4.6 m")
def _(p):
    """The River Warehouse Gate: two brick piers, a stone-banded arch, folded-back iron gates and a blank name panel.
    The passage is open; the game puts its gate effect in the opening."""
    out, spec = opening(0, 2.1, 0, 3.55, 1.05, 26)
    outline = [(-3.5, 0), out[0]] + list(reversed(out[2:])) + [out[1], (3.5, 0), (3.5, 6.2), (1.9, 6.2), (1.5, 7.0), (-1.5, 7.0), (-1.9, 6.2), (-3.5, 6.2)]
    soot(p, p.extrude(outline, .95, "riverside_brick_ware", bevel=.009), (0, .125), (2, .152), marks=((-1.4, 5.55, .15, 1.0, 1.4), (1.4, 5.55, .1, .8, 1.4), (0, 7.0, 1.6, .5, 1.0)))
    b = Bins(p)
    arch_bricks(b, spec, 3, y0=-.03, key=True)
    r = p.rng
    for s in (-1, 1):
        soot(p, p.box((s * 2.95 - .55, -.32, 0), (s * 2.95 + .55, .01, 5.55), "riverside_brick_ware", bevel=.009), (0, .125), (2, .15))
        for z in (.0, 1.25, 2.5, 3.75):  # stone bands
            h = .55 if z == 0 else .24
            b[r.choice(["riverside_stone", "riverside_stone_pale"])].block((s * 2.95 - .60, -.38, z), (s * 2.95 + .60, .02, z + h), b=.018, step=.12, rough=.006, freq=4)
        for k, o in enumerate((.04, .10, .16)):
            b["riverside_stone_pale"].block((s * 2.95 - .55 - o, -.32 - o, 5.55 + .10 * k), (s * 2.95 + .55 + o, .95 + .02, 5.65 + .10 * k), b=.014, step=.16, rough=.005, freq=4)
        b["riverside_iron_tar"].tube([(s * 2.22, -.42, 0), (s * 2.20, -.38, .5), (s * 2.12, -.30, .95)], [.15, .12, .06], sides=16)
        # an iron gate leaf folded back flat inside the passage
        x = s * 2.02
        for y in [1.0 + .16 * k for k in range(12)]:
            b["riverside_iron_tar"].tube([(x, y, .12), (x, y, 3.35), (x, y, 3.50)], [.013, .013, .003], sides=8)
        for z in (.18, 1.4, 1.52, 3.10):
            b["riverside_iron_tar"].block((x - .02, .96, z - .03), (x + .02, 2.82, z + .03), b=.004)
        b["riverside_iron_tar"].block((x - .035, .93, .05), (x + .035, 1.0, 3.42), b=.006)
        b["riverside_iron_tar"].block((x - .035, 2.78, .10), (x + .035, 2.85, 3.42), b=.006)
        for k in range(6):
            yy = 1.16 + .29 * k
            b["riverside_iron_tar"].tube([(x, yy + .13 * math.cos(t * math.pi / 8), 1.46 + .05 * math.sin(t * math.pi / 8)) for t in range(17)], .006, sides=6, cap=False)
    x = -3.5
    while x < 3.49:
        zt = 6.2 if abs(x + .25) > 1.7 else 7.0
        b[r.choice(DARK_STONE)].block((x + .004, -.09, zt), (x + .496, 1.02, zt + .13), b=.018, step=.12, rough=.007, freq=4)
        x += .5
    p.box((-1.45, -.045, 5.55), (1.45, .02, 6.35), "riverside_stone_pale", bevel=.02)
    p.box((-1.32, -.055, 5.66), (1.32, -.040, 6.24), "sign_face", bevel=.003)
    string_course(b, 5.25, y=-.04, x0=-2.35, x1=2.35)
    # granite cart tracks through the passage and a lantern
    for s in (-1, 1):
        for k in range(3):
            b["riverside_stone_damp"].block((s * .82 - .20, -.35 + .62 * k, -.10), (s * .82 + .20, .26 + .62 * k, .02), b=.014, step=.09, rough=.005)
    b["riverside_iron_tar"].tube([(0, -.05, 5.02), (0, -.50, 5.08), (0, -.52, 4.98)], .016, sides=8)
    p.lathe([(0, 4.98), (.03, 4.98), (.17, 4.88), (.175, 4.86), (.10, 4.875), (0, 4.90)], "riverside_iron_tar", sides=24, origin=(0, -.52, 0))
    p.lathe([(0, 4.60), (.06, 4.62), (.105, 4.72), (.10, 4.86), (0, 4.875)], "riverside_lamp_deck", sides=20, origin=(0, -.52, 0))
    b.done()


DARK_STONE = ["riverside_stone", "riverside_stone_damp", "riverside_stone"]
