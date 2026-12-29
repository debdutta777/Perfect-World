"""Riverside family, part 5: the parts that let a player walk right round a warehouse: end walls, rear bays and corner piers.

ESTIMATE, own design; every size follows the bays in kit_riverside_c.py (5.0 m bays, 0.55 m walls, saw-tooth module 6.0 m deep, pitched
roof 6.0 m deep with its ridge 1.85 m above the wall). See kit_riverside_scene.placement() for a worked example:
  two storeys  front wall at y; sides: one side_saw per saw-tooth from y + 0.35; rear_bay twice, turned 180, at y + 12.9; corners.
  one storey   front wall at y; gable at each end centred on y + 3.1; rear_bay once, turned 180, at y + 6.2; corner_low.
Side pieces face -Y like the rest: turn +90 for a wall looking to +X and -90 for one looking to -X."""
import math

from mathutils import Matrix

from kit_riverside_c import BAY, RED, T, arch_bricks, iron_leaf, opening, plinth, soot, string_course, tie_plate, vent, window
from kit_riverside_lib import Bins, euler, lerp, nz, spalled
from pwkit import piece

PALE = ["riverside_plaster_worn", "riverside_plaster_worn_1", "riverside_plaster_worn_2", "riverside_plaster_worn_3"]


def old_wash(p, x0, x1, z0, z1, seed, bare, holes=()):
    """Remains of limewashed plaster; holes are (x, z, half width, half height) kept clear."""
    def lost(u, v):
        x, z = lerp(x0, x1, u), lerp(z0, z1, v)
        if any(abs(x - a) < w and abs(z - c) < h for a, c, w, h in holes):
            return 1
        return nz(x * .5 + seed, z * .45, 2) + .42 * nz(x * 2.2 + seed, z * 2.2) + .18 * nz(x * 6, z * 6, seed) + bare
    spalled(p, lambda u, v: (lerp(x0, x1, u), .002, lerp(z0, z1, v)), round((x1 - x0) / .055), round((z1 - z0) / .055), (x1 - x0, z1 - z0), "riverside_plaster_worn", lost, thickness=.013, cracks=6,
            stain=(PALE, lambda c, n: .8 + 1.6 * nz(c.x * 2 + seed, c.z * .35) + .6 * nz(c.x * 7, c.z * 1.6, seed)))


def downpipe(b, x, top, y=-.09):
    g = b["riverside_iron_green"]
    g.tube([(x, y, top), (x, y, .35), (x, y - .11, .18)], .052, sides=14)
    for k in range(int(top / 2.15)):
        z = .9 + 2.1 * k
        g.tube([(x, y, z), (x, y, z + .10)], .066, sides=14)
        b["riverside_iron_rust"].block((x - .07, y + .04, z + .02), (x + .07, y + .10, z + .06), b=.004)


REAR = dict(size=(5.0, 0.8, 5.0), pivot=BAY, use="either storey, turned to face away from the river")


@piece("kit.riverside.warehouse_rear_bay", **REAR)
def _(p):
    rear_bay(p, 33.0, .30, {(0, 1), (2, 3), (2, 4)})


@piece("kit.riverside.warehouse_rear_bay_b", **REAR)
def _(p):
    rear_bay(p, 71.0, .52, {(1, 0)}, shut=True)


@piece("kit.riverside.warehouse_rear_bay_c", **REAR)
def _(p):
    rear_bay(p, 118.0, .12, {(1, 2), (0, 4)}, vented=False)


def rear_bay(p, seed, bare, gone, shut=False, vented=True):
    """Plain back wall: one high barred window, a vent, a pipe from the valley gutter and what is left of the limewash."""
    out, spec = opening(-.9, .50, 2.25, 3.50, .18)
    soot(p, p.extrude([(-2.5, 0), (2.5, 0), (2.5, 5), (-2.5, 5)], T, "riverside_brick_ware", bevel=.007, holes=[out]), (0, .125), (2, .152),
         marks=((-1.3, 2.15, .10, 1.2, 1.4), (-.5, 2.15, .08, .8, 1.3), (1.15, 2.9, .2, 1.4, 1.5), (2.2, 5, .16, 5, 1.1)))
    b = Bins(p)
    plinth(p, b)
    arch_bricks(b, spec, 2)
    b["riverside_stone"].block((-1.52, -.09, 2.14), (-.28, .30, 2.255), b=.016, step=.1, rough=.005)
    cx, cz, R, _a = spec
    window(b, cx, .50, 2.255, lambda x: min(4.0, cz + math.sqrt(max(0, (R - .02) ** 2 - (x - cx) ** 2)) - .008), lost=gone)
    p.box((-1.41, .47, 2.24), (-.39, .53, 3.72), "shop_soot", bevel=0)
    if shut:
        iron_leaf(p, b, -1.39, -.904, 2.27, 3, .10, "riverside_iron_green", top=lambda x: cz + math.sqrt(max(0, (R - .02) ** 2 - (x - cx) ** 2)) - .008)
        iron_leaf(p, b, -.896, -.41, 2.27, 3, -.01, "riverside_iron_green", hinge="right", top=lambda x: cz + math.sqrt(max(0, (R - .02) ** 2 - (x - cx) ** 2)) - .008, yaw=158)
    if vented:
        p.box((.72, -.004, 2.78), (1.58, .02, 3.62), "shop_soot", bevel=0)
        vent(b, 1.15, 3.20, .36, -.01)
    downpipe(b, 2.2, 5.0)
    string_course(b, 4.62)
    old_wash(p, -2.49, 2.1, .74, 4.58, seed, bare, ((-.9, 2.9, .75, 1.15),) + (((1.15, 3.2, .52, .55),) if vented else ()))
    b.done()


def coping(b, r, a, c, y0=-.09, y1=.64, h=.10):
    """Coping stones along the line a -> c, (x, z) of the wall's top edge."""
    d = math.hypot(c[0] - a[0], c[1] - a[1])
    tilt = -math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
    n = max(1, round(d / .72))
    for k in range(n):
        x, z = lerp(a[0], c[0], (k + .5) / n), lerp(a[1], c[1], (k + .5) / n)
        s = b["riverside_stone_damp" if r.random() < .4 else "riverside_stone"]
        s.block((x - d / n / 2 + .003, y0, z - .01), (x + d / n / 2 - .003, y1, z + h), b=.018, step=.13, rough=.007, freq=4, rot=(r.uniform(-.4, .4), tilt, r.uniform(-.3, .3)), pivot=(x, .3, z))


@piece("kit.riverside.warehouse_gable", size=(6.5, 1.0, 7.28), pivot="bottom centre, outer wall plane; covers the end of a one-storey range with the pitched roof")
def _(p):
    out, spec = opening(0, .85, 0, 2.15, .42)
    eye = [(.38 * math.cos(k * math.pi / 14), 5.55 + .38 * math.sin(k * math.pi / 14)) for k in range(28)]
    line = [(-3.13, 0), out[0]] + list(reversed(out[2:])) + [out[1], (3.13, 0), (3.13, 5.12), (.22, 7.10), (-.22, 7.10), (-3.13, 5.12)]
    soot(p, p.extrude(line, T, "riverside_brick_ware", bevel=.007, holes=[eye]), (0, .125), (2, .152),
         marks=((-2.9, 5.0, .25, 2.0, 1.1), (2.9, 5.0, .2, 1.6, 1.1), (0, 5.15, .25, 1.3, 1.5), (-1.6, 4.55, .1, 1.0, 1.2)))
    b = Bins(p)
    r = p.rng
    arch_bricks(b, spec, 2, key=True)
    cx, cz, R, _a = spec

    def head(x):
        return cz + math.sqrt(max(0, (R - .03) ** 2 - x * x)) - .01
    iron_leaf(p, b, -.82, -.005, .13, 3, .22, "riverside_iron_green", top=head)
    iron_leaf(p, b, .005, .82, .13, 3, .22, "riverside_iron_green", hinge="right", top=head, yaw=7)
    p.box((-.84, .47, .05), (.84, .53, 2.6), "shop_soot", bevel=0)
    b["riverside_stone"].block((-1.0, -.34, 0), (1.0, .50, .125), b=.016, step=.1, rough=.006)
    for k in range(30):  # brick ring round the gable eye
        a = 360 * k / 30
        m = Matrix.Translation((0, 0, 5.55)) @ euler((0, a, 0))
        b[r.choice(["riverside_brick_red", "riverside_brick_soot", "riverside_brick_dark"])].brick((-.037, -.022, .385), (.037, .14, .50), b=.008, rough=.003, m=m)
    p.box((-.40, .16, 5.15), (.40, .20, 5.95), "shop_soot", bevel=0)
    for k in range(9):
        z = 5.55 - .34 + .085 * k
        w = math.sqrt(max(.002, .372 ** 2 - (z - 5.55) ** 2))
        b["riverside_iron_rust"].block((-w, .04, z - .003), (w, .11, z + .003), b=.002, rot=(38, 0, 0))
    for x0, x1 in ((-3.13, 3.13),):
        string_course(b, 4.62, x0=x0, x1=x1)
    for x in (-1.9, 1.9):
        tie_plate(b, x, 3.95)
    for s in (-1, 1):
        coping(b, r, (s * 3.20, 5.08) if s < 0 else (.20, 7.12), (-.20, 7.12) if s < 0 else (3.20, 5.08))
        k0, k1 = (-3.19, -2.93) if s < 0 else (2.93, 3.19)
        b["riverside_stone"].block((k0, -.12, 4.86), (k1, .62, 5.10), b=.018, step=.12, rough=.006)
    b["riverside_stone"].block((-.24, -.10, 7.09), (.24, .65, 7.27), b=.02, step=.11, rough=.007)
    old_wash(p, -3.05, 3.05, .3, 4.55, 9.0, .26, ((0, 1.2, 1.25, 1.9), (-1.9, 3.95, .3, .5), (1.9, 3.95, .3, .5)))
    b.done()


@piece("kit.riverside.warehouse_side_saw", size=(6.12, 0.75, 12.72), pivot="bottom centre, outer wall plane; the end of one saw-tooth of a two-storey range",
       note="front of the building to the left (-X) when turned +90; warehouse_side_saw_l is its mirror")
def _(p):
    side_saw(p, 1)


@piece("kit.riverside.warehouse_side_saw_l", size=(6.12, 0.75, 12.72), pivot="bottom centre, outer wall plane; the end of one saw-tooth of a two-storey range",
       note="for a wall turned -90, looking to -X")
def _(p):
    side_saw(p, -1)


def side_saw(p, s):
    """Parapet stepped to the saw-tooth: long slope up from the front, short steep face behind. s = -1 mirrors it."""
    specs = [opening(-1.5 * s, .50, 6.0, 7.75, .50), opening(1.5 * s, .50, 6.0, 7.75, .50)]
    top = [(-3.0 * s, 10.35), (1.45 * s, 12.62), (1.75 * s, 12.62), (3.0 * s, 10.50)]
    slits = [[(x - .37, 1.70), (x + .37, 1.70), (x + .37, 3.10), (x - .37, 3.10)] for x in (-1.5, 1.5)]
    line = [(-3.0 * s, 0), (3.0 * s, 0)] + list(reversed(top))
    if s < 0:
        line = list(reversed(line))
    soot(p, p.extrude(line, T, "riverside_brick_ware", bevel=.007, holes=[q[0] for q in specs] + slits), (0, .125), (2, .152),
         marks=((-2.0, 5.9, .12, 1.2, 1.3), (1.1, 5.9, .10, .9, 1.3), (2.75 * s, 10.4, .3, 4.5, 1.3), (-.4, 4.6, .3, 1.4, .9)))
    b = Bins(p)
    r = p.rng
    for i, (_o, spec) in enumerate(specs):
        arch_bricks(b, spec, 2, key=True)
        cx, cz, R, _a = spec
        b["riverside_stone"].block((cx - .64, -.10, 5.88), (cx + .64, .30, 6.005), b=.016, step=.1, rough=.005)

        def head(x, cx=cx, cz=cz, R=R):
            return cz + math.sqrt(max(0, (R - .02) ** 2 - (x - cx) ** 2)) - .008
        window(b, cx, .50, 6.005, head, lost={(0, 2), (1, 4)} if i else {(2, 1)})
        p.box((cx - .51, .47, 5.98), (cx + .51, .53, 8.3), "shop_soot", bevel=0)
    for x in (-1.5, 1.5):
        soot(p, p.box((x - .38, .13, 1.68), (x + .38, .50, 3.12), "riverside_brick_ware", bevel=0), (0, .125), (2, .15), foot=False)
    for x in (-1.5, 1.5):  # recessed blind panels below, framed in proud headers
        for k in range(13):
            z = 1.7 + .108 * k
            for e in (-1, 1):
                b[r.choice(RED)].brick((x + e * .42 - .055, -.030, z), (x + e * .42 + .055, .06, z + .098), b=.008, rough=.003, skip=("+y",))
        for k in range(9):
            b[r.choice(RED)].brick((x - .475 + k * .1056 + .003, -.034, 3.105), (x - .475 + (k + 1) * .1056 - .003, .06, 3.33), b=.008, rough=.003, skip=("+y",))
        b["riverside_stone"].block((x - .55, -.08, 1.58), (x + .55, .10, 1.695), b=.014, step=.12, rough=.005)
    for z in (4.62, 9.62):
        string_course(b, z, x0=-3.0, x1=3.0)
    for x in (-2.55, 0, 2.55):
        tie_plate(b, x, 9.1)
    pts = top if s > 0 else list(reversed(top))
    for a, c in zip(pts, pts[1:]):
        coping(b, r, a, c)
    old_wash(p, -2.95, 2.95, .1, 4.58, 14.0 + 9 * s, .20, ((-1.5, 2.45, .60, 1.0), (1.5, 2.45, .60, 1.0)))
    b.done()


def corner(p, h):
    """Square pier that closes a corner: brick with long-and-short stone quoins, a splayed foot and a stone cap."""
    soot(p, p.box((-.36, -.36, 0), (.36, .36, h), "riverside_brick_ware", bevel=.010), (0, .12), (1, .12), (2, .15), marks=((.1, h, .25, 1.4, 1.3),))
    soot(p, p.box((-.42, -.42, 0), (.42, .42, .62), "riverside_brick_ware", bevel=.03), (0, .12), (1, .12), (2, .15))
    b = Bins(p)
    r = p.rng
    z, k = .64, 0
    while z < h - .35:
        a, c = (.40, .27) if k % 2 else (.27, .40)
        s = b["riverside_stone_damp" if z < 1.2 or r.random() < .15 else "riverside_stone"]
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, x1 = sorted((sx * .385, sx * (.385 - a)))
                y0, y1 = sorted((sy * .385, sy * (.385 - c)))
                s.block((x0, y0, z), (x1, y1, z + .295), b=.014, step=.15, rough=.004, freq=4)
        z += .305 + (.30 if k % 3 == 2 else 0)
        k += 1
    b["riverside_stone"].block((-.47, -.47, h - .02), (.47, .47, h + .10), b=.02, step=.12, rough=.006)
    b["riverside_stone"].block((-.40, -.40, h + .09), (.40, .40, h + .20), b=.04, step=.12, rough=.006)
    b.done()


@piece("kit.riverside.warehouse_corner", size=(0.94, 0.94, 11.4), pivot="floor, centred on the corner of the walls", use="two-storey range")
def _(p):
    corner(p, 11.2)


@piece("kit.riverside.warehouse_corner_low", size=(0.94, 0.94, 5.4), pivot="floor, centred on the corner of the walls", use="one-storey range")
def _(p):
    corner(p, 5.2)
