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
offset (0, -4.2, -1.8) then (0, -1.4, 0). Corners: pivot at the inner top corner, steps fall to -Y and +X.

Each flight is stained for ONE place in the stair, so the tide mark runs level across the ghat: first flight (top at z = 0)
ghat_flight and _c; second (-1.8) _b and _d; third (-3.6) _tidal and _broken; fourth (-5.4) _silted. The stain follows the
tide heights above: dry stone to about -1.1, dark and damp to -2.4, algae to -4, a film of silt below."""
import math

from mathutils import Vector, noise

from kit_riverside_lib import HEART, Batch, Bins, cells, clamp, grade, lerp, nz, paint_faces, scan_uv, spalled, upright
from pwkit import piece

RISE, GO, STEPS, WIDE = 0.15, 0.35, 12, 4.0
STONE = ["riverside_stone_pale", "riverside_stone", "riverside_stone_stain", "riverside_stone_damp", "riverside_stone_wet", "riverside_stone_algae", "riverside_stone_silt"]
DRY = ["riverside_stone", "riverside_stone", "riverside_stone_pale"]
DAMP = ["riverside_stone_damp", "riverside_stone_damp", "riverside_stone_stain"]
BRICK = ["riverside_brick_wall", "riverside_brick_wall_1", "riverside_brick_wall_2", "riverside_brick_wall_3", "riverside_brick_wall_4"]
RENDER = ["riverside_plaster_damp", "riverside_plaster_damp_1", "riverside_plaster_damp_2", "riverside_plaster_damp_3"]
MARKS = ((9, .5), (-.5, .5), (-1.1, 1.0), (-1.8, 2.0), (-2.4, 3.1), (-3.0, 4.2), (-3.6, 5.0), (-4.4, 5.2), (-5.0, 6.0), (-9, 6.2))


def tide(z, x=0.0, y=0.0, half=0.0):
    """How far down STONE a surface at bank height z is stained. half: the piece's half width, where the wandering of the line dies
    away so that neighbours meet."""
    k = clamp((half - abs(x)) / .7) if half else 1.0
    z += k * (.34 * nz(x * .8, y * .8, 3) + .16 * nz(x * 2.9, y * 2.9, 8))
    for (z0, v0), (z1, v1) in zip(MARKS, MARKS[1:]):
        if z >= z1:
            return lerp(v1, v0, (z - z1) / (z0 - z1))
    return 6.0


def finish(p, bins, top, half=2.0, dx=0.0):
    """Closes the bins and grades every stone by its height above the river; top is the bank height of the piece's z = 0."""
    for ob in bins.done():
        if ob.data.materials[0].name == "riverside_stone":
            grade(ob, STONE, lambda c, n: tide(c.z + top, c.x + dx, c.y, half))


def worn_tread(front, top, amount):
    """Feet wear a nosing down and round, most in the middle of a flight."""
    def f(v):
        d = v.y - front
        if v.z > top - 0.09 and d < 0.30:
            k = math.exp(-(d / 0.11) ** 2) * (0.55 + 0.45 * nz(v.x * 0.9, front * 3.1, 5.0)) + 0.18 * nz(v.x * 3, v.y * 3, front)
            v.z -= amount * max(0.0, k) * (1.0 if v.z > top - 0.03 else 0.45)
        return v
    return f


def course(p, bins, x0, x1, back, front, top, wear=0.022, gone=None, tilt=None):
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
            bins["riverside_stone"].tone = r.gauss(0, .38)
            bins["riverside_stone"].block((x + 0.004, front + 0.006 + nose, top - RISE + 0.004), (x + w - 0.004, back + 0.05, top - drop), b=0.012,
                                       step=0.09, rot=rot, rough=0.006, freq=5, warp=worn_tread(front, top, wear), skip=("-z", "+y"))
        x += w


def core(p, x0, x1, inset=0.035, mat="riverside_mortar", steps=STEPS, rise=RISE, go=GO, deep=0.55):
    """The solid mass behind the stones, seen only through joints and gaps."""
    pts = [(-0.02, -rise - inset)]
    for i in range(1, steps + 1):
        y = -go * i + inset
        pts += [(y, -rise * i - inset), (y, -rise * (i + 1) - inset if i < steps else -rise * steps - 0.25)]
    pts += [(-go * steps + inset, -rise * steps - deep), (-0.02, -deep)]
    ob = p.extrude(pts, x1 - x0 - 0.02, mat, plane="yz", at=x0 + 0.01, bevel=0.0)
    if mat.startswith("riverside_brick_wall"):
        scan_uv(upright(ob))


def flight(p, wear=0.022, gone=None, tilt=None, inset=0.035, coremat="riverside_mortar"):
    bins = Bins(p)
    for i in range(1, STEPS + 1):
        course(p, bins, -WIDE / 2, WIDE / 2, -GO * (i - 1), -GO * i, -RISE * i, wear if i < STEPS else 0, gone, tilt)  # the last tread lies flush with a landing
    core(p, -WIDE / 2, WIDE / 2, inset, coremat)
    return bins


def weeds(p, spots, size=0.10, lean=(0, -1, 0)):
    """What roots in a joint: tufts of grass, and fig seedlings with heart-shaped leaves on thin stalks. lean points off the wall."""
    r, lean = p.rng, Vector(lean)
    grass, fig, stalk = Batch(p, "riverside_leaf", 60), Batch(p, "riverside_leaf_young", 60), Batch(p, "riverside_stalk", 60)
    for at in spots:
        at, big = Vector(at), size * r.uniform(.55, 1.35)
        if r.random() < .55:
            for _ in range(r.randrange(9, 22)):
                a = r.uniform(0, 2 * math.pi)
                d = Vector((math.cos(a) * .55, math.sin(a) * .55, r.uniform(.5, 1.5))) + lean * r.uniform(0, .7)
                grass.blade(at + Vector((r.uniform(-.02, .02), r.uniform(-.008, .008), 0)), d, big * r.uniform(.6, 1.5), r.uniform(.003, .006))
        else:
            for _ in range(r.randrange(1, 4)):
                a = r.uniform(0, 2 * math.pi)
                d = (Vector((math.cos(a) * .45, math.sin(a) * .45, 1)) + lean * r.uniform(.2, .8)).normalized()
                L = big * r.uniform(1.0, 2.1)
                stem = [at + d * L * t + Vector((0, 0, L * .22 * t * t)) for t in (0, .33, .66, 1)]
                stalk.tube(stem, [.0032, .0026, .0020, .0012], sides=4)
                n = r.randrange(4, 9)
                for k in range(n):
                    t = lerp(.25, 1, k / (n - 1))
                    q = stem[min(3, int(t * 3))].lerp(stem[min(3, int(t * 3) + 1)], t * 3 % 1)
                    b = k * 2.4 + a
                    side = Vector((math.cos(b), math.sin(b), .35)) + lean * .5
                    e = q + side.normalized() * big * .22
                    stalk.tube([q, e], [.0011, .0008], sides=3, cap=False)
                    fig.leaf(e, side + Vector((0, 0, -.7)), big * r.uniform(.34, .62) * (1.1 - .35 * t), width=.86, fold=.18, atlas=HEART)
    for b in (grass, fig, stalk):
        if len(b.bm.faces):
            b.done(closed=b is stalk)


def step_joint(p, i, x):
    return (x, -GO * i - 0.012 + 0.03, -RISE * (i + 1) + 0.01)


def plain_flight(p, top, wear, joints, size=.10):
    finish(p, flight(p, wear=wear), top)
    weeds(p, [step_joint(p, i, p.rng.uniform(-1.9, 1.9)) for i in joints], size)


FLIGHT = dict(module=(4.0, 4.2, 1.8), pivot="middle of top edge")


@piece("kit.riverside.ghat_flight", size=(4.0, 4.26, 2.2), use="first flight, top at z=0", **FLIGHT)
def _(p):
    plain_flight(p, 0, .024, (1, 1, 2, 3, 5))


@piece("kit.riverside.ghat_flight_c", size=(4.0, 4.26, 2.2), use="first flight, top at z=0", **FLIGHT)
def _(p):
    plain_flight(p, 0, .032, (1, 2, 2, 4, 6, 7), .12)


@piece("kit.riverside.ghat_flight_b", size=(4.0, 4.26, 2.25), use="second flight, top at z=-1.8", **FLIGHT)
def _(p):
    plain_flight(p, -1.8, .034, (1, 2))


@piece("kit.riverside.ghat_flight_d", size=(4.0, 4.26, 2.26), use="second flight, top at z=-1.8", **FLIGHT)
def _(p):
    plain_flight(p, -1.8, .028, (1,))


@piece("kit.riverside.ghat_flight_tidal", size=(4.0, 4.26, 2.2), use="third flight, top at z=-3.6", **FLIGHT)
def _(p):
    plain_flight(p, -3.6, .034, ())


@piece("kit.riverside.ghat_flight_broken", size=(4.02, 4.25, 2.21), use="third flight, top at z=-3.6", **FLIGHT)
def _(p):
    """Undermined by the tide: a hollow where stones have slid, the brick core showing."""
    def hole(x, y):
        return 1 - math.hypot((x - 0.75) / 1.25, (y + 2.0) / 1.25) + 0.25 * nz(x * 2, y * 2)
    r = p.rng
    bins = flight(p, 0.034, gone=lambda x, y: hole(x, y) > 0.30,
                  tilt=lambda x, y: (r.uniform(-1, 1) + 9 * clamp(hole(x, y) * 3 + .3), r.uniform(-1, 1) + 5 * clamp(hole(x, y) * 3 + .3) * r.choice((-1, 1)),
                                     r.uniform(-.5, .5) + 6 * clamp(hole(x, y) * 3 + .3) * r.choice((-1, 1))), inset=0.17, coremat="riverside_brick_wall_3")
    for i in range(1, STEPS + 1):  # broken brick courses of the core, slimed like the stone round them
        x = -1.99
        while x < 1.95:
            y = -GO * i + 0.09
            if hole(x + .12, y) > 0.05 and r.random() < 0.9:
                bins[r.choice(["riverside_brick_slime", "riverside_brick_slime", "riverside_brick_dark"])].brick(
                    (x, y - 0.03, -RISE * i - 0.155), (x + 0.235, y + 0.2, -RISE * i - 0.085 - r.uniform(0, .01)), b=0.010, rough=0.007,
                    rot=(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(-9, 9)))
            x += 0.25
    st = bins["riverside_stone"]
    for _ in range(9):  # stones that slid down
        x, y = r.uniform(-0.3, 1.7), r.uniform(-4.0, -2.6)
        z = y / GO * RISE - 0.03
        s = r.uniform(0.14, 0.34)
        st.tone = r.uniform(-.6, .2)
        st.block((x - s, y - s * .6, z - .05), (x + s, y + s * .6, z + r.uniform(.05, .12)), b=0.02, step=0.07, rough=0.022,
                 freq=4, rot=(r.uniform(5, 32), r.uniform(-18, 18), r.uniform(-60, 60)))
    finish(p, bins, -3.6)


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


@piece("kit.riverside.ghat_flight_silted", size=(4.0, 4.26, 2.2), module=(4.0, 4.2, 1.8), pivot="middle of top edge", use="fourth flight, top at z=-5.4")
def _(p):
    """The bottom flight: river mud lies over the treads and thickens downward."""
    finish(p, flight(p, wear=0.034), -5.4)

    def h(x, y):
        t = -y / 4.2
        return y / GO * RISE - 0.17 + 0.30 * clamp(t * 1.25 - 0.18) ** 1.3 + 0.09 * nz(x * .7 + 3, y * .7) * t + ripple(x, y)
    mud_sheet(p, -1.995, 1.995, -4.195, -0.4, h, 90, 90)
    drift(p, [(p.rng.uniform(-1.8, 1.8), y, h(0, y) + .02) for y in (-1.6, -1.9, -2.2, -2.6, -3.1, -3.4)])


def drift(p, spots):
    """What the tide leaves: sticks, a coconut husk, leaves."""
    b, lf = Batch(p, "riverside_wood_wet"), Batch(p, "riverside_leaf_dry")
    r = p.rng
    for x, y, z in spots:
        a, n = r.uniform(-.5, .5), r.uniform(.12, .32)
        b.tube([(x - n * math.cos(a), y - n * math.sin(a), z), (x, y, z + .02), (x + n * math.cos(a), y + n * math.sin(a), z + .005)], [.012, .010, .006], sides=6)
        for _ in range(5):
            lf.leaf((x + r.uniform(-.4, .4), y + r.uniform(-.12, .12), z + .015), (r.uniform(-1, 1), r.uniform(-1, 1), .1), r.uniform(.05, .10))
    b.done()
    lf.done(closed=False)


# ------------------------------------------------------------ landings, corners, side walls
def slabs(p, bins, x0, x1, y0, y1, top, thick=0.12, size=(0.62, 0.70), step=.12):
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
            bins["riverside_stone"].tone = r.gauss(0, .34)
            bins["riverside_stone"].block((x + .004, y - d + .004, top - thick), (x + w - .004, y - .004, top - r.uniform(0, .006)), b=0.010, step=step, rough=0.005,
                                       freq=4, rot=(r.uniform(-.4, .4), r.uniform(-.4, .4), 0), skip=("-z",))
            x += w
        y -= d


def landing(p, top, iron=False):
    b = Bins(p)
    if iron:
        for x0, x1, y0, y1 in ((-2, -.32, -1.4, 0), (.32, 2, -1.4, 0), (-.32, .32, -.36, 0), (-.32, .32, -1.4, -1.0)):
            slabs(p, b, x0, x1, y0, y1, 0)

        def dish(v):
            d = math.hypot(v.x - .02, v.y + .74)
            if v.z > -.05:
                v.z -= .035 * math.exp(-(d / .13) ** 2)
            return v
        b["riverside_stone"].tone = -.3
        b["riverside_stone"].block((-.316, -.996, -.14), (.316, -.364, .012), b=0.012, step=0.04, rough=.003, warp=dish)
        ring(b["riverside_iron_rust"], (0, -.68, .012), .10, .014, lean=62)
    else:
        slabs(p, b, -2, 2, -1.4, 0, 0)
    b["riverside_mortar"].block((-1.99, -1.37, -0.55), (1.99, -0.01, -0.10), b=0.004)
    b["riverside_mortar"].block((-1.99, -.035, -.16), (1.99, .035, -.013), b=.004, step=.3, rough=.004)  # pointing against the last tread
    finish(p, b, top)


LANDING = "middle of back edge, walking surface z=0"


@piece("kit.riverside.ghat_landing", size=(4.0, 1.44, 0.55), pivot=LANDING, use="street level, z=0")
def _(p):
    landing(p, 0)


@piece("kit.riverside.ghat_landing_b", size=(4.0, 1.44, 0.55), pivot=LANDING, use="first landing, z=-1.8")
def _(p):
    landing(p, -1.8)


@piece("kit.riverside.ghat_landing_ring", size=(4.0, 1.44, 0.64), pivot=LANDING, use="first landing, z=-1.8")
def _(p):
    """A landing with an iron mooring ring let into a dressed stone, and the hollow it has worn."""
    landing(p, -1.8, iron=True)


@piece("kit.riverside.ghat_landing_tidal", size=(4.0, 1.44, 0.55), pivot=LANDING, use="second and third landing, z=-3.6 and -5.4")
def _(p):
    landing(p, -3.8)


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
        o, n = GO * (i - 1), GO * i
        course(p, b, 0, o, -o, -n, -RISE * i)
        # The side turned to +X: build facing -Y in a second set, then turn it a quarter.
        sub = Bins(p)
        course(p, sub, 0, o, -o, -n, -RISE * i)
        for part in sub.made.values():
            for v in part.bm.verts:
                v.co = Vector((-v.co.y, -v.co.x, v.co.z))
        finish(p, sub, 0, 0)
        r = p.rng
        b["riverside_stone"].tone = r.gauss(0, .3)
        b["riverside_stone"].block((o + .004, -n + .006, -RISE * i - RISE + .004), (n - .006, -o - .004, -RISE * i - r.uniform(0, .005)), b=.014, step=.07, rough=.007, freq=5)
    for i in range(1, STEPS + 1):  # core, one square slab per step
        n = GO * i - .035
        b["riverside_mortar"].block((.01, -n, -RISE * i - .16 - .02 * (i % 2)), (n, -.01, -RISE * i - .035), b=.003)
    b["riverside_mortar"].block((.012, -4.15, -2.1), (4.15, -.012, -1.90), b=.003)
    finish(p, b, 0, 0)


def brick_tide(p, ob, top, *cuts, dirty=0.0):
    """Bricks take the same marks as the stone, on one brick texture, so courses run through and the pointing darkens too."""
    return grade(cells(p, ob, *cuts) if cuts else ob, BRICK, lambda c, n: tide(c.z + top, c.x + c.y * .7) * .70 - .2 + dirty)


def render_tide(top):
    return RENDER, lambda c, n: tide(c.z + top, c.x + c.y * .7) * .60 - .1


def cheek(p, top, loss):
    """The side wall of a flight: plastered brick under a sloping stone coping, 0.45 m above the nosings."""
    up = 0.42
    foot = upright(p.box((-.27, -4.19, -4.7), (.27, -.01, -2.34), "riverside_brick_wall", bevel=.01))
    wall = upright(p.extrude([(0, up - .0), (-4.2, up - 1.8), (-4.2, -2.35), (0, -2.35)], .56, "riverside_brick_wall", plane="yz", at=-.28, bevel=.01))
    for ob in (foot, wall):
        brick_tide(p, ob, top, (1, .13), (2, .15))
    r = p.rng
    for sx in (-1, 1):
        spalled(p, lambda u, v, s=sx: (s * .281, -.012 - 4.176 * u, lerp(-2.34, up - .012 - 1.8 * u, v)), 76, 48, (4.2, 2.2), "riverside_plaster_damp",
                lambda u, v, s=sx: nz(u * 4 + s * 9, v * 2.4) * .9 + .38 * nz(u * 14, v * 8, s) + .42 * (.42 - v) - .30 + loss, thickness=.016, out=(sx, 0, 0), cracks=5, stain=render_tide(top))
    b = Bins(p)
    n = 6
    slope = math.degrees(math.atan2(1.8, 4.2))
    for i in range(n):
        y = -4.2 * (i + .5) / n
        z = up + 1.8 * y / 4.2 + .055
        ln = 4.2 / n / math.cos(math.radians(slope)) / 2 - .004
        b["riverside_stone"].tone = r.gauss(0, .3)
        b["riverside_stone"].block((-.35, y - ln, z - .055), (.35, y + ln, z + .055), b=.016, step=.10, rough=.006, freq=4, rot=(slope, r.uniform(-.5, .5), r.uniform(-.4, .4)))
    finish(p, b, top)


CHEEK = dict(size=(0.71, 4.23, 5.22), pivot="top edge of the flight, middle of the wall's thickness")


@piece("kit.riverside.ghat_cheek", use="first flight", **CHEEK)
def _(p):
    cheek(p, 0, 0)


@piece("kit.riverside.ghat_cheek_b", use="second flight", **CHEEK)
def _(p):
    cheek(p, -1.8, .06)


@piece("kit.riverside.ghat_cheek_tidal", use="third and fourth flight", **CHEEK)
def _(p):
    cheek(p, -3.8, .16)


def pier(p, top, loss):
    """The square block that stops a side wall at a landing: a seat, and a place to stand a lamp."""
    for lo, hi in (((-.38, -1.36, -1.6), (.38, -.04, .62)), ((-.37, -1.37, -4.7), (.37, -.03, -1.59))):
        brick_tide(p, upright(p.box(lo, hi, "riverside_brick_wall", bevel=.012)), top, (0, .13), (1, .13), (2, .15))
    r = p.rng
    for a, c, s, o in (((-.381, -1.361), (.381, -1.361), 1, (0, -1, 0)), ((-.381, -.039), (-.381, -1.361), 2, (-1, 0, 0)), ((.381, -1.361), (.381, -.039), 3, (1, 0, 0)), ((.381, -.039), (-.381, -.039), 4, (0, 1, 0))):
        w = math.dist(a, c)
        spalled(p, lambda u, v, a=a, c=c: (lerp(a[0], c[0], u), lerp(a[1], c[1], u), lerp(-1.49, .60, v)), round(w / .052), 38, (w, 2.1), "riverside_plaster_damp",
                lambda u, v, s=s: .9 * nz(u * 2 + s * 7, v * 2.6) + .4 * nz(u * 7, v * 11, s) + .62 * (.42 - v) + .5 * max(0, abs(u - .5) - .40) - .27 + loss, thickness=.015, out=o, cracks=2, stain=render_tide(top))
    b = Bins(p)
    st = b["riverside_stone"]
    st.tone = -.3
    st.block((-.45, -1.40, .62), (.45, 0, .74), b=.02, step=.09, rough=.006, freq=4)
    st.block((-.42, -1.385, .58), (.42, -.015, .622), b=.01, step=.2)
    del r
    finish(p, b, top)


PIER = dict(size=(0.91, 1.4, 5.44), pivot="back edge middle; walking level z=0")


@piece("kit.riverside.ghat_pier", use="street level, z=0", **PIER)
def _(p):
    pier(p, 0, 0)


@piece("kit.riverside.ghat_pier_b", use="first landing, z=-1.8", **PIER)
def _(p):
    pier(p, -1.8, .08)


@piece("kit.riverside.ghat_pier_tidal", use="second and third landing, z=-3.6 and -5.4", **PIER)
def _(p):
    pier(p, -3.8, .2)


# ------------------------------------------------------------ river wall

def river_wall(p, weeps, repair, spots):
    """Battered brick retaining wall with stone coping, a string course and weep pipes, stained by the tide. y = 0 is the face at the
    top; the foot stands 0.55 m further out. repair is (x, z, half width, half height) of a patch once made good in cement."""
    H, bat = 6.7, .55 / 6.7
    s0 = p.rng.random() * 50
    r = p.rng

    def f(u, v):
        x, z = lerp(-2, 2, u), lerp(-H, -.30, v)
        e = 0 if u in (0, 1) else 1
        gone = max(0, nz(x * 4.2 + s0, z * 12, 9) - .47) * .16 if z < -.6 else 0  # bricks lost here and there
        return (x, bat * z + e * (.010 * nz(x * 2.2 + s0, z * 2.2) + .012 * nz(x * .6, z * .6, 3 + s0) + gone), z)
    ob = p.sheet(f, 72, 128, "riverside_brick_wall", (4, H - .3))

    def leak(c):  # where a pipe drips the wall stays wet: a ragged tongue that widens and fades downward
        k = 0
        for x, z in weeps:
            d = z - c.z
            if d > -.06:
                w = .10 + .15 * clamp(d / 1.2) + .06 * nz(c.x * 3, c.z * 4, x)
                k = max(k, clamp((w - abs(c.x - x - .15 * nz(c.z * 1.1, x))) / .07) * (2.7 - 1.5 * clamp(d / 2.2)))
        return k

    def value(c, n):
        x0, z0, hw, hh = repair
        edge = max(abs(c.x - x0) / hw, abs(c.z - z0) / hh) + .22 * nz(c.x * 3.1, c.z * 3.1, 5)
        v, k = tide(c.z, c.x + s0, 0, 0) * .70 - .2 + .5 * nz(c.x * .9, c.z * .5, s0) + (.9 if .95 < edge < 1.1 else 0), leak(c)
        return 5.0 if k > 1.3 + .5 * nz(c.x * 14, c.z * 5, s0) else 3.0 if k > .25 else min(v, 3.9)  # 4 is dried silt, 5 the running wet
    grade(ob, BRICK + ["riverside_brick_wall_wet"], value)
    x0, z0, hw, hh = repair

    def bed(u, v):
        x, z = lerp(-1.96, 1.96, u), lerp(-4.6, -.42, v)
        return (x, bat * z - .010, z)
    spalled(p, bed, 118, 126, (3.92, 4.2), "riverside_plaster_damp",
            lambda u, v: max(abs(lerp(-1.96, 1.96, u) - x0) / hw, abs(lerp(-4.6, -.42, v) - z0) / hh) - 1 + .25 * nz(u * 6 + s0, v * 6) + .17 * noise.cell(Vector((u * 17 + s0, v * 56, 0))) + .16 * nz(u * 30, v * 40, s0), thickness=.011, scratch=None, cracks=6, stain=render_tide(-.2))
    p.extrude([(.03, -.31), (.55, -.31), (.55, -H), (-.55 + .03, -H)], 3.98, "riverside_mortar", plane="yz", at=-1.99, bevel=0)
    b = Bins(p)
    x1 = r.uniform(-.9, -.5)
    x2 = x1 + r.uniform(1.2, 1.5)
    for xa, xb in ((-2, x1), (x1, x2), (x2, 2)):
        b["riverside_stone"].tone = r.gauss(0, .4)
        b["riverside_stone"].block((xa + .004, -.09, -.02), (xb - .004, .55, .16), b=.022, step=.11, rough=.007, freq=4, rot=(0, r.uniform(-.3, .3), r.uniform(-.3, .3)))
    for k in range(34):  # two header courses under the coping
        x = -2 + k * 4 / 34
        for z, y in ((-.135, -.055), (-.245, -.025)):
            b[r.choice(["riverside_brick_red", "riverside_brick_soot", "riverside_brick_dark"])].brick((x + .004, y + r.uniform(-.006, .006), z + .008), (x + .1135, .2, z + .104), b=.008, rough=.0035, skip=("+y",))
    for x, z in weeps:
        y = bat * z
        b["riverside_iron_rust"].tube([(x, y + .15, z), (x + .004, y - .11, z - .02), (x + .004, y - .111, z - .02)], [.052, .052, .040], sides=16)
    finish(p, b, .3)
    weeds(p, [(x, bat * z - .004, z) for x, z in spots], size=.17)


WALL = dict(size=(4.0, 1.11, 6.87), pivot="middle of the top back edge of the coping, bank level z=0")


@piece("kit.riverside.river_wall", **WALL)
def _(p):
    river_wall(p, ((-1.05, -2.2), (.95, -2.35), (-.1, -3.9)), (1.15, -1.25, .42, .34), ((-1.5, -.31), (.3, -.95), (1.0, -2.28), (-.2, -1.75)))


@piece("kit.riverside.river_wall_b", **WALL)
def _(p):
    river_wall(p, ((.35, -1.75), (-1.4, -3.3), (1.45, -3.5)), (-.75, -1.55, .72, .5), ((1.2, -.31), (.4, -1.70), (1.5, -1.3), (-1.7, -2.1), (-1.65, -.32)))


@piece("kit.riverside.river_wall_c", **WALL)
def _(p):
    river_wall(p, ((1.3, -2.6), (-.55, -2.05)), (.2, -3.1, .55, .7), ((-.5, -2.0), (-1.2, -1.0), (.8, -.31)))


@piece("kit.riverside.river_wall_buttress", size=(1.01, 1.16, 6.34), pivot="as river_wall; goes in front of a joint")
def _(p):
    prof = [(.0, -.45), (-.32, -.75), (-.32 - .25, -3.4), (-.70, -3.75), (-1.15, -6.7), (.0, -6.7)]
    brick_tide(p, upright(p.extrude(prof, .90, "riverside_brick_wall", plane="yz", at=-.45, bevel=.012)), 0, (0, .11), (1, .13), (2, .13))
    b = Bins(p)
    b["riverside_stone"].tone = .3
    b["riverside_stone"].block((-.5, -.434, -.613), (.5, .046, -.513), b=.014, step=.1, rough=.006, rot=(43, 0, 0))
    b["riverside_stone"].block((-.5, -.872, -3.601), (.5, -.472, -3.521), b=.014, step=.1, rough=.006, rot=(69.6, 0, 0))
    b["riverside_iron_rust"].tube([(-.30, -.36, -1.5), (-.30, -.47, -1.5), (.0, -.50, -1.55), (.30, -.47, -1.5), (.30, -.36, -1.5)], .016, sides=8)
    finish(p, b, 0)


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


@piece("kit.riverside.mud_bank", size=(8.07, 6.0, 2.0), pivot="middle of the back edge, at the wall foot; z = 0 is the mud against the wall")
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
