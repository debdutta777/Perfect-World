"""Riverside family, part 1: ghat steps, pavilion, river wall, mooring iron, banyan on masonry, mud bank.

Datum: z = 0 is the top of the bank (street side). The river is toward -Y.
  SOURCED  Tide at Garden Reach, Kolkata: lows 0.48-2.1 m, highs 3.3-4.9 m on the page's datum, late Dec 2026 to Jan 2027
           (https://www.tide-forecast.com/locations/Calcutta-Garden-Reach-India/tides/latest); a July spring high of 5.75 m was
           quoted from the same site. So the river rises and falls about 2-5 m and the steps must be stained that far.
  SOURCED  (project report buildings.md section 5, itself marked as authoring rule) steps 0.15 x 0.35 m to below low water.
  ESTIMATE bank top 6.3 m above that tide datum: high spring water z = -0.6, mean water about -3.7, low spring water -5.8.
           Four flights of 1.8 m reach -7.2. Pavilion, wall batter, column size (0.52 x 3.9 m) and bollards: my design; no
           measured drawing of a small Hooghly ghat pavilion was found.

Modules (all snap): flights 4.0 wide, 4.2 run, 1.8 drop. Pivot: middle of the TOP edge, one riser above the first tread, so a
flight goes at the front edge of a landing. Landings: 4.0 x 1.4, top at z = 0, pivot middle of the back edge. Next flight:
offset (0, -4.2, -1.8) then (0, -1.4, 0). Corners: pivot at the inner top corner, steps fall to -Y and +X."""
import math

from mathutils import Vector

from kit_riverside_lib import Batch, Bins, clamp, lerp, level_bricks, nz, paint_faces, spalled
from pwkit import piece

RISE, GO, STEPS, WIDE = 0.15, 0.35, 12, 4.0
DRY = ["riverside_stone", "riverside_stone", "riverside_stone_pale", "riverside_stone_warm"]
DAMP = ["riverside_stone_damp", "riverside_stone_damp", "riverside_stone", "riverside_stone_algae"]
WET = ["riverside_stone_algae", "riverside_stone_algae", "riverside_stone_damp"]


def worn_tread(front, top, amount):
    """Feet wear a nosing down and round, most in the middle of a flight."""
    def f(v):
        d = v.y - front
        if v.z > top - 0.09 and d < 0.30:
            k = math.exp(-(d / 0.11) ** 2) * (0.55 + 0.45 * nz(v.x * 0.9, front * 3.1, 5.0)) + 0.18 * nz(v.x * 3, v.y * 3, front)
            v.z -= amount * max(0.0, k) * (1.0 if v.z > top - 0.03 else 0.45)
        return v
    return f


def course(p, bins, x0, x1, back, front, top, mats, wear=0.022, gone=None, tilt=None):
    """One tread of loose-laid stones between x0 and x1."""
    x = x0
    r = p.rng
    while x < x1 - 1e-6:
        w = r.uniform(0.55, 1.15)
        if x1 - (x + w) < 0.42:
            w = x1 - x
        cx = x + w / 2
        if not (gone and gone(cx, (front + back) / 2)):
            nose, drop = r.uniform(-0.006, 0.008), r.uniform(0, 0.008)
            rot = tilt(cx, (front + back) / 2) if tilt else (r.uniform(-.5, .5), r.uniform(-.35, .35), r.uniform(-.25, .25))
            bins[r.choice(mats)].block((x + 0.004, front + 0.006 + nose, top - RISE + 0.004), (x + w - 0.004, back + 0.05, top - drop), b=0.012,
                                       step=0.09, rot=rot, rough=0.006, freq=5, warp=worn_tread(front, top, wear))
        x += w


def core(p, x0, x1, inset=0.035, mat="riverside_mortar", steps=STEPS, rise=RISE, go=GO, deep=0.55):
    """The solid mass behind the stones, seen only through joints and gaps."""
    pts = [(-0.02, -rise - inset)]
    for i in range(1, steps + 1):
        y = -go * i + inset
        pts += [(y, -rise * i - inset), (y, -rise * (i + 1) - inset if i < steps else -rise * steps - 0.25)]
    pts += [(-go * steps + inset, -rise * steps - deep), (-0.02, -deep)]
    p.extrude(pts, x1 - x0 - 0.02, mat, plane="yz", at=x0 + 0.01, bevel=0.0)


def flight(p, mats, wear=0.022, gone=None, tilt=None, inset=0.035, coremat="riverside_mortar"):
    bins = Bins(p)
    for i in range(1, STEPS + 1):
        m = mats(i) if callable(mats) else mats
        course(p, bins, -WIDE / 2, WIDE / 2, -GO * (i - 1), -GO * i, -RISE * i, m, wear, gone, tilt)
    core(p, -WIDE / 2, WIDE / 2, inset, coremat)
    return bins


def weeds(p, spots, mat="riverside_leaf", n=7, size=0.10):
    b = Batch(p, mat)
    for x, y, z in spots:
        for _ in range(n):
            a = p.rng.uniform(0, 2 * math.pi)
            b.leaf((x + p.rng.uniform(-.03, .03), y + p.rng.uniform(-.02, .02), z), (math.cos(a) * 0.6, math.sin(a) * 0.6, p.rng.uniform(.4, 1.6)), p.rng.uniform(.5, 1.1) * size, width=0.3)
    b.done(closed=False)


def step_joint(p, i, x):
    return (x, -GO * i - 0.012 + 0.03, -RISE * (i + 1) + 0.01)


@piece("kit.riverside.ghat_flight", size=(4.0, 4.26, 2.2), module=(4.0, 4.2, 1.8), pivot="middle of top edge")
def _(p):
    flight(p, DRY).done()


@piece("kit.riverside.ghat_flight_b", size=(4.0, 4.26, 2.2), module=(4.0, 4.2, 1.8), pivot="middle of top edge")
def _(p):
    """High-water mark crosses this one: dry above, stained below."""
    flight(p, lambda i: DRY if i < 4 else DRY[:2] + DAMP if i < 7 else DAMP, wear=0.030).done()
    weeds(p, [step_joint(p, i, p.rng.uniform(-1.9, 1.9)) for i in (1, 2, 3, 5, 6) for _ in range(2)])


@piece("kit.riverside.ghat_flight_tidal", size=(4.0, 4.26, 2.2), module=(4.0, 4.2, 1.8), pivot="middle of top edge")
def _(p):
    flight(p, lambda i: DAMP if i < 6 else WET, wear=0.034).done()


@piece("kit.riverside.ghat_flight_broken", size=(4.02, 4.29, 2.21), module=(4.0, 4.2, 1.8), pivot="middle of top edge")
def _(p):
    """Undermined by the tide: a hollow where stones have slid, the brick core showing."""
    def hole(x, y):
        return 1 - math.hypot((x - 0.75) / 1.25, (y + 2.9) / 1.35) + 0.25 * nz(x * 2, y * 2)
    r = p.rng
    bins = flight(p, lambda i: DRY[:2] + DAMP, 0.034, gone=lambda x, y: hole(x, y) > 0.30,
                  tilt=lambda x, y: (r.uniform(-1, 1) + 9 * clamp(hole(x, y) * 3 + .3), r.uniform(-1, 1) + 5 * clamp(hole(x, y) * 3 + .3) * r.choice((-1, 1)),
                                     r.uniform(-.5, .5) + 6 * clamp(hole(x, y) * 3 + .3) * r.choice((-1, 1))), inset=0.17, coremat="riverside_brick_core")
    for i in range(1, STEPS + 1):  # broken brick courses of the core
        x = -1.99
        while x < 1.95:
            y = -GO * i + 0.09
            if hole(x + .12, y) > 0.05 and r.random() < 0.9:
                bins[r.choice(["riverside_brick_red", "riverside_brick_dark"])].block(
                    (x, y - 0.03, -RISE * i - 0.155), (x + 0.235, y + 0.2, -RISE * i - 0.085 - r.uniform(0, .01)), b=0.008, step=0.08, rough=0.006,
                    rot=(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(-9, 9)))
            x += 0.25
    for _ in range(9):  # stones that slid down
        x, y = r.uniform(-0.3, 1.7), r.uniform(-4.0, -3.0)
        z = y / GO * RISE - 0.03
        s = r.uniform(0.14, 0.34)
        bins[r.choice(DAMP)].block((x - s, y - s * .6, z - .05), (x + s, y + s * .6, z + r.uniform(.05, .12)), b=0.02, step=0.07, rough=0.022,
                                   freq=4, rot=(r.uniform(5, 32), r.uniform(-18, 18), r.uniform(-60, 60)))
    bins.done()
    weeds(p, [step_joint(p, i, r.uniform(-.4, 1.8)) for i in (3, 4, 5, 6, 7)], n=11, size=.16)


def mud_sheet(p, x0, x1, y0, y1, height, nx, ny, mat="riverside_silt_wet", dry=None, thickness=0.0):
    def f(u, v):
        x, y = lerp(x0, x1, u), lerp(y0, y1, v)
        return (x, y, height(x, y))
    ob = p.sheet(f, nx, ny, mat, (x1 - x0, abs(y1 - y0)), thickness=thickness)
    if dry:
        paint_faces(ob, [mat, "riverside_silt"], lambda c: 1 if dry(c) else 0)
    return ob


def ripple(x, y):
    return 0.018 * nz(x * 1.3, y * 1.3, 2) + 0.009 * math.sin(y * 34 + 5 * nz(x * .8, y * .8)) * (0.5 + 0.5 * nz(x, y, 7)) + 0.007 * nz(x * 9, y * 9)


@piece("kit.riverside.ghat_flight_silted", size=(4.0, 4.26, 2.2), module=(4.0, 4.2, 1.8), pivot="middle of top edge")
def _(p):
    """The bottom flight: river mud lies over the treads and thickens downward."""
    flight(p, lambda i: DAMP + WET if i < 6 else WET, wear=0.034).done()

    def h(x, y):
        t = -y / 4.2
        return y / GO * RISE - 0.17 + 0.30 * clamp(t * 1.25 - 0.18) ** 1.3 + 0.09 * nz(x * .7 + 3, y * .7) * t + ripple(x, y)
    mud_sheet(p, -1.995, 1.995, -4.195, -0.4, h, 90, 90)
    drift(p, [(p.rng.uniform(-1.8, 1.8), y, h(0, y) + .02) for y in (-1.6, -1.9, -2.2, -2.6, -3.1, -3.4)])


def drift(p, spots):
    """What the tide leaves: sticks, a coconut husk, leaves."""
    b, lf = Batch(p, "riverside_wood_wet"), Batch(p, "riverside_dry_leaf")
    r = p.rng
    for x, y, z in spots:
        a, n = r.uniform(-.5, .5), r.uniform(.12, .32)
        b.tube([(x - n * math.cos(a), y - n * math.sin(a), z), (x, y, z + .02), (x + n * math.cos(a), y + n * math.sin(a), z + .005)], [.012, .010, .006], sides=6)
        for _ in range(5):
            lf.leaf((x + r.uniform(-.4, .4), y + r.uniform(-.12, .12), z + .015), (r.uniform(-1, 1), r.uniform(-1, 1), .1), r.uniform(.05, .10))
    b.done()
    lf.done(closed=False)


# ------------------------------------------------------------ landings, corners, side walls
def slabs(p, bins, x0, x1, y0, y1, top, mats, thick=0.12, size=(0.62, 0.70)):
    y = y1
    r = p.rng
    n = max(1, round((y1 - y0) / size[1]))
    d = (y1 - y0) / n
    for j in range(n):
        x, first = x0, True
        while x < x1 - 1e-6:
            w = size[0] * r.uniform(.8, 1.35) * (0.6 if first and j % 2 else 1)
            first = False
            if x1 - (x + w) < 0.32:
                w = x1 - x
            bins[r.choice(mats)].block((x + .004, y - d + .004, top - thick), (x + w - .004, y - .004, top - r.uniform(0, .006)), b=0.010, step=0.12, rough=0.005,
                                       freq=4, rot=(r.uniform(-.4, .4), r.uniform(-.4, .4), 0))
            x += w
        y -= d


@piece("kit.riverside.ghat_landing", size=(4.0, 1.44, 0.55), pivot="middle of back edge, walking surface z=0")
def _(p):
    b = Bins(p)
    slabs(p, b, -2, 2, -1.4, 0, 0, DRY[:2] + ["riverside_stone_damp"])
    b["riverside_mortar"].block((-1.99, -1.37, -0.55), (1.99, -0.01, -0.10), b=0.004)
    b["riverside_mortar"].block((-1.99, -.035, -.16), (1.99, .035, -.024), b=.004, step=.15, rough=.006)  # pointing against the last tread
    b.done()


@piece("kit.riverside.ghat_landing_ring", size=(4.0, 1.44, 0.64), pivot="middle of back edge, walking surface z=0")
def _(p):
    """A landing with an iron mooring ring let into a dressed stone, and the hollow it has worn."""
    b = Bins(p)
    slabs(p, b, -2, -.32, -1.4, 0, 0, DAMP)
    slabs(p, b, .32, 2, -1.4, 0, 0, DAMP)
    slabs(p, b, -.32, .32, -.36, 0, 0, DAMP)
    slabs(p, b, -.32, .32, -1.4, -1.0, 0, DAMP)

    def dish(v):
        d = math.hypot(v.x - .02, v.y + .74)
        if v.z > -.05:
            v.z -= .035 * math.exp(-(d / .13) ** 2)
        return v
    b["riverside_stone_pale"].block((-.316, -.996, -.14), (.316, -.364, .012), b=0.012, step=0.03, rough=.003, warp=dish)
    b["riverside_mortar"].block((-1.99, -1.37, -0.55), (1.99, -0.01, -0.10), b=0.004)
    b["riverside_mortar"].block((-1.99, -.035, -.16), (1.99, .035, -.024), b=.004, step=.15, rough=.006)  # pointing against the last tread
    ring(b["riverside_iron_rust"], (0, -.68, .012), .10, .014, lean=62)
    b.done()


def ring(b, at, radius, bar_r, lean=70, yaw=0):
    """Eye bolt with a loose ring lying over."""
    x, y, z = at
    b.tube([(x - .035, y, z - .03), (x - .035, y, z + .04), (x - .02, y, z + .066), (x + .02, y, z + .066), (x + .035, y, z + .04), (x + .035, y, z - .03)], bar_r * 1.1, sides=8)
    a = math.radians(lean)
    pts = []
    for k in range(29):
        t = 2 * math.pi * k / 28
        u, v = radius * math.sin(t), radius * (1 - math.cos(t))
        pts.append((x + u, y - v * math.sin(a), z + .040 + bar_r - v * math.cos(a) * .32 if lean < 80 else z + .05 - v))
    b.tube(pts, bar_r, sides=8, cap=False)


@piece("kit.riverside.ghat_corner", size=(4.2, 4.2, 1.95), pivot="inner top corner; steps fall to -Y and +X")
def _(p):
    b = Bins(p)
    for i in range(1, STEPS + 1):
        m = DRY if i < 5 else DRY[:2] + DAMP
        o, n = GO * (i - 1), GO * i
        course(p, b, 0, o, -o, -n, -RISE * i, m)
        # The side turned to +X: build facing -Y in a second set, then turn it a quarter.
        sub = Bins(p)
        course(p, sub, 0, o, -o, -n, -RISE * i, m)
        for part in sub.made.values():
            for v in part.bm.verts:
                v.co = Vector((-v.co.y, -v.co.x, v.co.z))
            part.done()
        r = p.rng
        b[r.choice(m)].block((o + .004, -n + .006, -RISE * i - RISE + .004), (n - .006, -o - .004, -RISE * i - r.uniform(0, .005)), b=.014, step=.07, rough=.007, freq=5)
    for i in range(1, STEPS + 1):  # core, one square slab per step
        n = GO * i - .035
        b["riverside_mortar"].block((.01, -n, -RISE * i - .16 - .02 * (i % 2)), (n, -.01, -RISE * i - .035), b=.003)
    b["riverside_mortar"].block((.012, -4.15, -2.1), (4.15, -.012, -1.90), b=.003)
    b.done()


@piece("kit.riverside.ghat_cheek", size=(0.71, 4.23, 5.22), pivot="top edge of the flight, middle of the wall's thickness")
def _(p):
    """The side wall of a flight: plastered brick under a sloping stone coping, 0.45 m above the nosings."""
    up = 0.42
    p.box((-.27, -4.19, -4.7), (.27, -.01, -2.34), "riverside_brick_tidal", bevel=.01)
    out = [(0, up - .0), (-4.2, up - 1.8), (-4.2, -2.35), (0, -2.35)]
    p.extrude(out, .56, "riverside_brick_wall", plane="yz", at=-.28, bevel=.01)
    r = p.rng
    for sx in (-1, 1):
        spalled(p, lambda u, v, s=sx: (s * .291, -.012 - 4.176 * u, lerp(-2.34 , up - .012 - 1.8 * u, v)), 84, 56, (4.2, 2.2), "riverside_plaster_damp",
                lambda u, v, s=sx: nz(u * 5 + s * 9, v * 3.2) + .55 * nz(u * 14, v * 9, s) + .55 * (u - .55) - .32 - .25 * (v > .93), thickness=.02)
    b = Bins(p)
    n = 6
    slope = math.degrees(math.atan2(1.8, 4.2))
    for i in range(n):
        y = -4.2 * (i + .5) / n
        z = up + 1.8 * y / 4.2 + .055
        ln = 4.2 / n / math.cos(math.radians(slope)) / 2 - .004
        b[r.choice(DRY)].block((-.35, y - ln, z - .055), (.35, y + ln, z + .055), b=.016, step=.10, rough=.006, freq=4, rot=(slope, r.uniform(-.5, .5), r.uniform(-.4, .4)))
    b.done()
    level_bricks(p)


@piece("kit.riverside.ghat_pier", size=(0.91, 1.4, 5.44), pivot="back edge middle; walking level z=0")
def _(p):
    """The square block that stops a side wall at a landing: a seat, and a place to stand a lamp."""
    p.box((-.38, -1.36, -1.6), (.38, -.04, .62), "riverside_brick_wall", bevel=.012)
    p.box((-.37, -1.37, -4.7), (.37, -.03, -1.59), "riverside_brick_tidal", bevel=.012)
    r = p.rng
    for a, c, s in (((-.392, -1.372), (.392, -1.372), 1), ((-.392, -.028), (-.392, -1.372), 2), ((.392, -1.372), (.392, -.028), 3), ((.392, -.028), (-.392, -.028), 4)):
        spalled(p, lambda u, v, a=a, c=c: (lerp(a[0], c[0], u), lerp(a[1], c[1], u), lerp(-1.49, .615, v)), 34, 56, (1.3, 2.1), "riverside_plaster_damp",
                lambda u, v, s=s: nz(u * 3 + s * 7, v * 3.4) + .5 * nz(u * 9, v * 11, s) + .5 * (.35 - v) - .30, thickness=.022)
    b = Bins(p)
    b["riverside_stone_pale"].block((-.45, -1.40, .62), (.45, 0, .74), b=.02, step=.09, rough=.006, freq=4)
    b["riverside_stone"].block((-.42, -1.385, .58), (.42, -.015, .622), b=.01, step=.2)
    b.done()
    level_bricks(p)


# ------------------------------------------------------------ river wall

@piece("kit.riverside.river_wall", size=(4.0, 1.11, 6.87), pivot="middle of the top back edge of the coping, bank level z=0")
def _(p):
    """Battered brick retaining wall with stone coping, a string course, weep pipes and three tide zones. y = 0 is the face at the
    top; the foot stands 0.55 m further out."""
    H, bat = 6.7, .55 / 6.7

    def f(u, v):
        x, z = lerp(-2, 2, u), lerp(-H, -.30, v)
        e = 0 if u in (0, 1) else 1
        return (x, bat * z + e * (.010 * nz(x * 2.2, z * 2.2) + .012 * nz(x * .6, z * .6, 3) - .03 * max(0, nz(x * 5, z * 6, 9) - .42)), z)
    ob = p.sheet(f, 100, 160, "riverside_brick_wall", (4, H - .3))

    def zone(c):
        e = .32 * nz(c.x * .8, 1.7) + .10 * nz(c.x * 5, c.z * 5)
        return 2 if c.z < -4.9 + e else 1 if c.z < -1.55 + e else 0
    paint_faces(ob, ["riverside_brick_wall", "riverside_brick_tidal", "riverside_silt_wet"], zone)
    p.extrude([(.03, -.31), (.55, -.31), (.55, -H), (-.55 + .03, -H)], 3.98, "riverside_mortar", plane="yz", at=-1.99, bevel=0)
    b = Bins(p)
    r = p.rng
    for x0, x1 in ((-2, -.72), (-.72, .60), (.60, 2)):
        b[r.choice(DRY)].block((x0 + .004, -.09, -.02), (x1 - .004, .55, .16), b=.022, step=.11, rough=.007, freq=4, rot=(0, r.uniform(-.3, .3), r.uniform(-.3, .3)))
    for k in range(17):  # header course under the coping, brick on edge
        x = -2 + k * 4 / 17
        b[r.choice(["riverside_brick_red", "riverside_brick_red", "riverside_brick_dark"])].block((x + .005, -.055 + r.uniform(-.006, .006), -.135), (x + .230, .2, -.026), b=.007, step=.08, rough=.004)
        b[r.choice(["riverside_brick_red", "riverside_brick_dark"])].block((x + .005, -.025 + r.uniform(-.005, .005), -.30), (x + .230, .2, -.142), b=.007, step=.08, rough=.004)
    for x, z in ((-1.05, -2.2), (.95, -2.25), (-.1, -3.9)):
        y = bat * z
        b["riverside_iron_rust"].tube([(x, y + .15, z), (x + .004, y - .13, z - .02)], .052, sides=16)
        b["riverside_silt_wet"].tube([(x, y - .02, z - .05), (x + .02, y - .012 - bat * .5, z - .55), (x - .01, y - .008 - bat * 1.1, z - 1.2)], [.05, .035, .01], sides=8)
    b.done()
    weeds(p, [(r.uniform(-1.9, 1.9), bat * z - .01, z) for z in (-.6, -.9, -1.3, -1.6, -2.0)], n=14, size=.17)


@piece("kit.riverside.river_wall_buttress", size=(1.01, 1.16, 6.34), pivot="as river_wall; goes in front of a joint")
def _(p):
    prof = [(.0, -.45), (-.32, -.75), (-.32 - .25, -3.4), (-.70, -3.75), (-1.15, -6.7), (.0, -6.7)]
    p.extrude(prof, .90, "riverside_brick_wall", plane="yz", at=-.45, bevel=.012)
    for ob in p.objects:
        paint_faces(ob, ["riverside_brick_wall", "riverside_brick_tidal"], lambda c: 1 if c.z < -2 else 0)
    b = Bins(p)
    b["riverside_stone"].block((-.5, -.434, -.613), (.5, .046, -.513), b=.014, step=.1, rough=.006, rot=(43, 0, 0))
    b["riverside_stone_damp"].block((-.5, -.872, -3.601), (.5, -.472, -3.521), b=.014, step=.1, rough=.006, rot=(69.6, 0, 0))
    b["riverside_iron_rust"].tube([(-.30, -.36, -1.5), (-.30, -.47, -1.5), (.0, -.50, -1.55), (.30, -.47, -1.5), (.30, -.36, -1.5)], .016, sides=8)
    b.done()
    level_bricks(p)


@piece("kit.riverside.river_railing", size=(4.01, 0.17, 1.05), pivot="floor, centre; stands on the coping")
def _(p):
    """Cast posts and two pipe rails, one of them bent by a lorry."""
    for x in (-1.98 + .06, 0, 1.98 - .06):
        p.lathe([(0, 0), (.085, 0), (.085, .02), (.055, .05), (.040, .10), (.036, .48), (.052, .52), (.036, .56), (.034, .92), (.055, .97), (.050, 1.02), (.02, 1.05), (0, 1.05)],
                "riverside_iron_green", sides=20, origin=(x, 0, 0))
    b = Batch(p, "riverside_iron_green")
    for z, bend in ((.52, .0), (.95, .055)):
        b.tube([(-2 + 4 * k / 24, -bend * math.exp(-((k - 16) / 3) ** 2), z - bend * .3 * math.exp(-((k - 16) / 3) ** 2)) for k in range(25)], .021, sides=12)
    b.done()


@piece("kit.riverside.bollard", size=(0.63, 0.63, 0.76), pivot="floor, centred")
def _(p):
    """Cast-iron mooring post on a stone, with three turns of rope."""
    p.lathe([(0, .10), (.26, .10), (.26, .135), (.20, .16), (.145, .20), (.135, .40), (.145, .50), (.20, .56), (.225, .61), (.215, .665), (.15, .715), (.06, .745), (0, .75)],
            "riverside_iron_tar", sides=44)
    b = Bins(p)
    b["riverside_stone"].block((-.31, -.31, 0), (.31, .31, .105), b=.02, step=.07, rough=.008)
    for k in range(8):
        a = (k + .5) * math.pi / 4
        b["riverside_iron_rust"].rivet((.232 * math.cos(a), .232 * math.sin(a), .136), (0, 0, 1), .016)
    turns = [((.158 + .003 * math.sin(k)) * math.cos(k * math.pi / 9), (.158) * math.sin(k * math.pi / 9), .225 + .036 * k / 18 + .006 * math.sin(k * .7)) for k in range(56)]
    turns += [(.20, -.12, .30), (.26, -.22, .22), (.27, -.30, .125)]
    b["riverside_rope"].rope(turns, .018)
    b.done()


@piece("kit.riverside.wall_ring", size=(0.29, 0.14, 0.36), pivot="on the wall face")
def _(p):
    b = Batch(p, "riverside_iron_rust")
    b.block((-.09, -.022, -.09), (.09, 0, .09), b=.006)
    for x in (-.065, .065):
        for z in (-.065, .065):
            b.rivet((x, -.022, z), (0, -1, 0), .013)
    b.tube([(0, -.01, .03), (0, -.06, .03), (0, -.075, .0), (0, -.06, -.03), (0, -.01, -.03)], .013, sides=8)
    b.tube([(.13 * math.sin(k * math.pi / 14), -.062 + .035 * math.cos(k * math.pi / 14) - .035, -.13 + .13 * math.cos(k * math.pi / 14)) for k in range(29)], .013, sides=8, cap=False)
    b.done()


@piece("kit.riverside.mud_bank", size=(8.14, 6.0, 2.0), pivot="middle of the back edge, at the wall foot; z = 0 is the mud against the wall")
def _(p):
    """Foreshore for low tide: slopes 1 in 4, rill channels, a tide wrack line and half-buried bricks."""
    def h(x, y):
        rill = abs(nz(x * .9 + .25 * math.sin(y * 1.8), 4))
        return y * .27 - .10 * max(0, .16 - rill) * 6 * clamp(-y * .6) + .10 * nz(x * .35, y * .35, 1) + ripple(x, y) - .02
    mud_sheet(p, -4, 4, -6, 0, h, 150, 116, dry=lambda c: c.y > -1.2 + .45 * nz(c.x * .9, 3) + .15 * nz(c.x * 5, c.y * 5))
    r, b = p.rng, Bins(p)
    for _ in range(34):
        x, y = r.uniform(-3.8, 3.8), -abs(r.gauss(0, 2.0))
        y = max(y, -5.6)
        z = h(x, y)
        if r.random() < .6:
            b[r.choice(["riverside_brick_red", "riverside_brick_dark"])].block((x - .12, y - .055, z - .05), (x + .12, y + .055, z + .03), b=.012, step=.06, rough=.012,
                                                                              rot=(r.uniform(-25, 25), r.uniform(-20, 20), r.uniform(0, 180)))
        else:
            s = r.uniform(.05, .16)
            b["riverside_stone_damp"].block((x - s, y - s * .7, z - s * .5), (x + s, y + s * .7, z + s * .35), b=s * .3, step=.05, rough=s * .3, freq=5, rot=(0, 0, r.uniform(0, 180)))
    b.done()
    drift(p, [(x, -1.25 + .45 * nz(x * .9, 3), h(x, -1.25 + .45 * nz(x * .9, 3)) + .02) for x in [r.uniform(-3.7, 3.7) for _ in range(22)]])
    for x, a in ((-2.4, 12), (1.9, -20)):  # two old mooring stakes
        s = Batch(p, "riverside_wood_wet")
        s.tube([(x, -3.2, h(x, -3.2) - .3), (x + .02 * a / 10, -3.15, h(x, -3.2) + .5), (x + .05 * a / 10, -3.12, h(x, -3.2) + 1.15)], [.055, .05, .035], sides=10)
        s.done()
