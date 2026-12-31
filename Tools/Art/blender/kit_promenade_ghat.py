"""Stone of the riverfront: ghat steps, river wall, bastion, balustrade, paving, mooring iron. Frame and levels: kit_promenade_lib.py.

Every piece is a module along the quay (x) with its pivot on the quay line at promenade level, middle of its length. Steps run to -Y:
17 broad steps to a boat landing that lies 15 cm under the game's river and dry at half tide, then 23 more to 20 cm under spring low water.
At spring high water four steps stay dry, at the game's level sixteen, at spring low water all forty but the last.
"""
import math

from kit_landmark_lib import PI, lerp, make
from kit_promenade_lib import (ASHLAR, ASHLAR_DAMP, ASHLAR_TIDE, BASTION, DEPTH, FIRST, GO, IRON, JOINT, LANDING, PAVER, PAVER_RED, RISE, SOIL, STEP, STEP_DAMP,
                               STEP_LOW, STEP_TIDE, STEPS, WHITE, WIDE, BOUGAIN, HERB, bush, by_tide, solid, tread)

FOOT = -6.30                    # the river wall goes on below the game's bed at -4.20


# ------------------------------------------------------------------ steps
def _profile():
    """[(y, z)] of the finished steps from the top edge down."""
    out, y, z = [(0.0, 0.0)], 0.0, 0.0
    for i in range(STEPS):
        z -= RISE
        out.append((y, z))
        y -= LANDING if i == FIRST - 1 else GO
        out.append((y, z))
    return out


def steps(b, seed, wide=WIDE):
    b.rng.seed(seed)
    prof = _profile()
    half = wide / 2
    sunk = [(y + .012, z - .012) for y, z in prof][::-1]
    for i in range(1 if b.far else 4):                    # the edge stone at the head of the flight
        b.box((-half + (i * 1.5 if not b.far else 0) + .002, -.012, -.24), (half if b.far else -half + (i + 1) * 1.5 - .002, .40, 0), WHITE, .016, ("-z",))
    if b.far:
        flat = [(prof[-1][0], prof[-1][1]), (-(FIRST * GO + LANDING), -FIRST * RISE), (-FIRST * GO, -FIRST * RISE), (0, 0)]
        for (y0, z0), (y1, z1), m in zip(flat, flat[1:], (STEP_TIDE, STEP_DAMP, STEP[0])):
            b.grid([[(-half, y0, z0), (half, y0, z0)], [(-half, y1, z1), (half, y1, z1)]], m, [0, wide], [0, math.dist((y0, z0), (y1, z1))])
        return
    b.grid([[(-half, y, z), (half, y, z)] for y, z in sunk], "prom_joint_wet", [0, wide], [i * .2 for i in range(len(sunk))])
    y = 0.0
    for i in range(STEPS):
        z, go = -RISE * (i + 1), LANDING if i == FIRST - 1 else GO
        lanes = 2 if go > 1 else 1                      # the landing is two rows of slabs
        for lane in range(lanes):
            d = go / lanes
            y1, x = y - lane * d, -half
            y0 = y1 - d
            cuts = [x]
            first = b.rng.uniform(.7, 1.5)
            while x + first < half - .6:
                x += first
                cuts.append(x)
                first = b.rng.uniform(1.15, 1.75)
            cuts.append(half)
            for a, c in zip(cuts, cuts[1:]):
                m = by_tide(z, b.rng, STEP, STEP_LOW, STEP_DAMP, STEP_TIDE)
                lift = b.rng.uniform(-.003, .003)
                b.box((a + (.003 if a > -half else 0), y0 + b.rng.uniform(-.002, .002), z - RISE + .002), (c - (.003 if c < half else 0), y1 + .004, z + lift), m, .011, ("-z", "+y"))
        y -= go


for _n, _s in (("a", 3), ("b", 14), ("c", 25)):
    make("ghat_steps_" + _n, lambda b, s=_s: steps(b, s), lambda b, s=_s: steps(b, s))
    _run = FIRST * GO
    solid("ghat_steps_" + _n, ("ramp", (-3, 3), (0, 0), (-_run, -RISE * FIRST)), ("box", (-3, -_run - LANDING, FOOT), (3, -_run, -RISE * FIRST)),
          ("ramp", (-3, 3), (-_run - LANDING, -RISE * FIRST), (-_run - LANDING - 23 * GO, -RISE * STEPS)))


def _handrail(b):
    """An iron rail down the middle of the steps as far as the landing: two bars, brass top, one post on every fourth step."""
    foot = [(-.20 - i * GO * 4, tread(-.20 - i * GO * 4 - .001)) for i in range(5)]
    for y, z in foot:
        b.box((-.055, y - .055, z), (.055, y + .055, z + .012), IRON, .003, ("-z",))
        with b.at(0, y, z):
            b.lathe([(.034, .01), (.034, .03), (.021, .045), (.019, .86), (.026, .875), (.026, .89), (.012, .90)], IRON, 12)
    line = [(0, y, z + .92) for y, z in foot]
    ends = [(0, line[0][1] + .30, line[0][2] - .02), (0, line[0][1] + .34, line[0][2] - .10), (0, line[0][1] + .28, line[0][2] - .16)]
    b.tube(ends[::-1] + line + [(0, line[-1][1] - .30, line[-1][2] - .11), (0, line[-1][1] - .34, line[-1][2] - .2), (0, line[-1][1] - .28, line[-1][2] - .26)], .021, "renew_brass_hand", 10)
    b.tube([(0, y, z - .42) for _, y, z in line], .011, IRON, 8)


solid(make("ghat_handrail", _handrail), ("ramp", (-.05, .05), (0, 1.0), (-6.7, -1.6)))


# ------------------------------------------------------------------ river wall and bastion
def ashlar(b, x0, x1, y=0.0, hide=None, top=-.24, ch=.014, course=.36):
    """Coursed sandstone looking to -Y. hide(x, z) says that nobody can see the block with its top at z."""
    n = round((top - FOOT) / course)
    s = (top - FOOT) / n
    if b.far:
        b.poly([(x0, y, -2.6), (x1, y, -2.6), (x1, y, top), (x0, y, top)], ASHLAR[0])
        b.poly([(x0, y, FOOT), (x1, y, FOOT), (x1, y, -2.6), (x0, y, -2.6)], ASHLAR_TIDE)
        return
    b.poly([(x0, y + .012, FOOT), (x1, y + .012, FOOT), (x1, y + .012, top), (x0, y + .012, top)], "prom_joint_wet")
    for i in range(n):
        z0, x = FOOT + i * s, x0
        cuts, step = [x0], b.rng.uniform(.40, 1.0)
        while x + step < x1 - .35:
            x += step
            cuts.append(x)
            step = b.rng.uniform(.72, 1.12)
        cuts.append(x1)
        for a, c in zip(cuts, cuts[1:]):
            if hide and hide((a + c) / 2, z0 + s):
                continue
            m = by_tide(z0 + s / 2, b.rng, ASHLAR, ASHLAR[2], ASHLAR_DAMP, ASHLAR_TIDE)
            b.box((a + .003, y - b.rng.uniform(.012, .020), z0 + .003), (c - .003, y + .02, z0 + s - .003), m, ch, ("+y",))


COPING = [(-.40, -.24), (.02, -.24), (.03, -.22), (.10, -.19), (.13, -.17), (.13, -.02), (.11, 0.0), (-.40, 0.0)]


def coping(b, path, closed=False):
    """The white moulded edge stone of the quay; its joints are cut every 1.5 m."""
    if b.far:
        b.sweep(path, [(.03, -.24), (.12, -.2), (.12, 0), (-.4, 0)], WHITE, closed)
        return
    b.sweep(path, COPING, WHITE, closed)


def weep(b, x, z):
    b.tube([(x, .03, z), (x, -.055, z - .01)], .045, IRON, 12)


def mooring_ring(b, x, z, y=-.02):
    b.box((x - .09, y - .025, z - .09), (x + .09, y + .01, z + .09), IRON, .012, ("+y",))
    b.tube([(x, y - .02, z + .02), (x, y - .075, z + .03), (x, y - .075, z - .02), (x, y - .02, z - .01)], .016, IRON, 8)
    b.tube([(x + .13 * math.sin(a), y - .06 - .012 * math.cos(a), z - .125 + .13 * math.cos(a)) for a in [2 * PI * k / 20 for k in range(20)]], .014, IRON, 8, closed=True)


def quay_wall(b, seed, kind):
    b.rng.seed(seed)
    ashlar(b, -3, 3)
    coping(b, [(-3, 0), (3, 0)])
    if b.far:
        return
    for x in (-1.5, 1.5):
        weep(b, x, -.98)
    if kind == "ring":
        for x in (-2.2, 2.2):
            mooring_ring(b, x, -1.25)
    if kind == "ladder":
        for x in (-.22, .22):
            b.tube([(x, -.04, -.10), (x, -.17, -.05), (x, -.17, -4.0)], .021, IRON, 8)
        for i in range(13):
            b.tube([(-.22, -.17, -.32 - i * .29), (.22, -.17, -.32 - i * .29)], .013, IRON, 6)


for _n, _s in (("ring", 5), ("ladder", 8), ("plain", 11)):
    solid(make("quay_wall_" + _n, lambda b, s=_s, k=_n: quay_wall(b, s, k), lambda b, s=_s, k=_n: quay_wall(b, s, k)), ("box", (-3, 0, FOOT), (3, .6, 0)))


def paved(b, x0, x1, y0, y1, seed, size=(.92, .61), z=0.0):
    """Stone slabs in rows along y, broken joints, 7 mm open joints."""
    b.rng.seed(seed)
    if b.far:
        b.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], PAVER[0], (0, 1))
        return
    b.poly([(x0, y0, z - .007), (x1, y0, z - .007), (x1, y1, z - .007), (x0, y1, z - .007)], JOINT, (0, 1))
    rows = max(1, round((y1 - y0) / size[1]))
    d = (y1 - y0) / rows
    n = max(1, round((x1 - x0) / size[0]))
    w = (x1 - x0) / n
    for j in range(rows):
        off = w / 2 if j % 2 else 0.0
        xs = [x0] + [x0 + off + i * w for i in range(0 if off else 1, n)] + [x1]
        for a, c in zip(xs, xs[1:]):
            if c - a < .02:
                continue
            b.box((a + .0035, y0 + j * d + .0035, z - .03), (c - .0035, y0 + (j + 1) * d - .0035, z + b.rng.uniform(-.0015, .0015)), b.rng.choice(PAVER), .004, ("-z",))


def band(b, x0, x1, y0, y1, along="x", z=0.0):
    """A border of brick-red setts, two or more in the width."""
    if b.far:
        b.poly([(x0, y0, z + .002), (x1, y0, z + .002), (x1, y1, z + .002), (x0, y1, z + .002)], PAVER_RED, (0, 1))
        return
    b.poly([(x0, y0, z - .007), (x1, y0, z - .007), (x1, y1, z - .007), (x0, y1, z - .007)], JOINT, (0, 1))
    L, W = (x1 - x0, y1 - y0) if along == "x" else (y1 - y0, x1 - x0)
    n, k = round(L / .20), max(1, round(W / .20))
    for i in range(n):
        for j in range(k):
            u0, u1, v0, v1 = i * L / n + .003, (i + 1) * L / n - .003, j * W / k + .003, (j + 1) * W / k - .003
            lo, hi = ((x0 + u0, y0 + v0), (x0 + u1, y0 + v1)) if along == "x" else ((x0 + v0, y0 + u0), (x0 + v1, y0 + u1))
            b.box((*lo, z - .03), (*hi, z + b.rng.uniform(-.001, .001)), b.rng.choice((PAVER_RED, PAVER_RED, "prom_paver_red_b")), .004, ("-z",))


def paving(b, seed, cross):
    """One module of promenade, 6 x 10 m: red border, slabs, red border; one kind has a cross band too. No kerb anywhere: wheels go where feet go."""
    e = .42
    paved(b, -3, 2.6 if cross else 3, e + .4, DEPTH - .45, seed)
    if cross:
        band(b, 2.6, 3, e + .4, DEPTH - .45, "y")
    for y in (e, DEPTH - .45):
        band(b, -3, 3, y, y + .4)
    if not b.far:
        b.poly([(-3, .38, -.02), (3, .38, -.02), (3, e, -.02), (-3, e, -.02)], JOINT, (0, 1))
        b.poly([(-3, DEPTH - .05, -.004), (3, DEPTH - .05, -.004), (3, DEPTH, -.004), (-3, DEPTH, -.004)], JOINT, (0, 1))


for _n, _s in (("a", 31), ("b", 42), ("c", 53)):
    solid(make("paving_" + _n, lambda b, s=_s: paving(b, s, s == 53), lambda b, s=_s: paving(b, s, s == 53)), ("box", (-3, 0, -.4), (3, DEPTH, 0)))


def bastion(b, left, right):
    """A square platform into the river. left, right: True where steps lean against that side and hide it."""
    h, B = BASTION / 2, BASTION
    b.rng.seed(77 + left * 2 + right)
    under = lambda flip: (lambda x, z: z < tread(-(B - x) if flip else -x) - .02)
    with b.at(0, -B):
        ashlar(b, -h, h)
    with b.at(-h, 0, 0, -90):                              # its left side as one looks from the river: runs from the quay out
        ashlar(b, 0, B, hide=under(False) if left else None)
    with b.at(h, -B, 0, 90):
        ashlar(b, 0, B, hide=under(True) if right else None)
    coping(b, [(-h, .42), (-h, -B), (h, -B), (h, .42)])
    paved(b, -h + .41, h - .41, -B + .41, .42, 9)
    if not b.far:
        with b.at(0, -B):
            for x in (-h + 1.0, h - 1.0):
                mooring_ring(b, x, -1.2)
            for x in (-1.2, 1.2):
                weep(b, x, -.98)


for _n, _l, _r in (("steps_both", True, True), ("steps_right", False, True), ("steps_left", True, False)):
    solid(make("bastion_" + _n, lambda b, l=_l, r=_r: bastion(b, l, r), lambda b, l=_l, r=_r: bastion(b, l, r)), ("box", (-4, -8, FOOT), (4, 0, 0)))


# ------------------------------------------------------------------ balustrade
VASE = ((.082, 0), (.082, .055), (.060, .075), (.052, .105), (.060, .135), (.090, .23), (.101, .33), (.092, .43), (.066, .57), (.050, .69), (.046, .755), (.066, .785), (.066, .825), (.050, .85), (.080, .90), (.080, 1.0))


def _vase(b, x, h=.56, z=.20):
    with b.at(x, 0, z):
        if b.far:
            b.box((-.06, -.06, 0), (.06, .06, h), WHITE, 0, ("-z", "+z"))
        else:
            b.lathe([(r, t * h) for r, t in VASE], WHITE, 14)


def _pier(b, x, high=1.10):
    w = .22
    b.box((x - w - .03, -w - .03, 0), (x + w + .03, w + .03, .19), WHITE, .012, ("-z",))
    if b.far:
        b.box((x - w, -w, .19), (x + w, w, high), WHITE, 0)
        return
    b.box((x - w + .02, -w + .02, .19), (x + w - .02, w - .02, high - .13), WHITE, .006, ("-z", "+z"))
    for k in range(4):
        with b.at(x, 0, 0, 90 * k):
            o, i = [(-w, .19), (w, .19), (w, high - .13), (-w, high - .13)], [(-w + .07, .28), (w - .07, .28), (w - .07, high - .21), (-w + .07, high - .21)]
            b.prism(o, -w, -w + .03, WHITE, [i])
    with b.at(x, 0):
        b.sweep([(-w, -w), (w, -w), (w, w), (-w, w)], [(0, high - .13), (.02, high - .115), (.045, high - .09), (.05, high - .045), (.04, high - .03), (-.05, high - .005), (-w + .001, high + .02)], WHITE, True)


def balustrade(b, long=3.0, pier=True):
    """One bay: a pier at its left end, balusters and rails to the next pier. Centre line on y = 0, 1.00 m to the top of the rail."""
    x0, x1 = -long / 2, long / 2
    if pier:
        _pier(b, x0)
    a, c = x0 + (.22 if pier else 0), x1 - (.22 if pier else 0)
    b.sweep([(a, 0), (c, 0)], [(.15, 0), (.15, .13), (.115, .17), (.105, .20), (-.105, .20), (-.115, .17), (-.15, .13), (-.15, 0)], WHITE)
    b.sweep([(a, 0), (c, 0)], [(.085, .76), (.095, .79), (.13, .82), (.15, .85), (.15, .92), (.13, .945), (.10, .97), (.05, .995), (0, 1.0), (-.05, .995), (-.10, .97), (-.13, .945), (-.15, .92), (-.15, .85), (-.13, .82), (-.095, .79), (-.085, .76), (.085, .76)], WHITE)
    n = round((c - a) / .262)
    for i in range(n):
        _vase(b, lerp(a, c, (i + .5) / n))
    for x in (a, c):                                    # half balusters against the piers
        if not b.far:
            b.box((x - .045 if x > 0 else x - .01, -.06, .19), (x + .01 if x > 0 else x + .045, .06, .77), WHITE, .008)


for _n, _l in (("300", 3.0), ("200", 2.0), ("150", 1.5)):
    solid(make("balustrade_" + _n, lambda b, l=_l: balustrade(b, l), lambda b, l=_l: balustrade(b, l)), ("box", (-_l / 2 - .22, -.2, 0), (_l / 2, .2, 1.1)))
solid(make("balustrade_pier", lambda b: _pier(b, 0), lambda b: _pier(b, 0)), ("box", (-.25, -.25, 0), (.25, .25, 1.12)))


def _bollard(b):
    b.lathe([(.26, 0), (.26, .03), (.20, .05), (.145, .10), (.13, .20), (.135, .34), (.20, .40), (.225, .44), (.215, .49), (.12, .54), (.001, .555)], IRON, 24)
    for k in range(6):
        with b.at(.225 * math.cos(k * PI / 3), .225 * math.sin(k * PI / 3), .03):
            b.lathe([(.018, 0), (.018, .012), (.001, .016)], "renew_iron_worn", 6)


solid(make("bollard", _bollard, lambda b: b.lathe([(.16, 0), (.2, .5), (.001, .55)], IRON, 12)), ("box", (-.2, -.2, 0), (.2, .2, .55)))


# ------------------------------------------------------------------ the round planter of a bastion
def _planter(b):
    """A round raised bed, 3.4 m across, whose white rim is a seat 45 cm high; shrubs and flowers."""
    b.lathe([(1.70, 0), (1.70, .10), (1.62, .13), (1.58, .33), (1.62, .36), (1.72, .39), (1.74, .42), (1.73, .45), (1.30, .455), (1.28, .43), (1.28, .36)], WHITE, 56)
    b.lathe([(1.29, .385), (.6, .43), (.001, .46)], SOIL, 24)
    for k in range(9):
        a = 2 * PI * k / 9 + .2
        bush(b, (.93 * math.cos(a), .93 * math.sin(a), .40), (.38, .38, .42), 26, BOUGAIN if k % 3 == 1 else HERB, .24)
    bush(b, (0, 0, .42), (.72, .72, 1.05), 90, HERB, .34)


solid(make("planter_round", _planter, _planter), ("box", (-1.5, -1.5, 0), (1.5, 1.5, .455)))


def name_stone(b):
    """A low white stone with a blank bronze field at the head of the ghat; the game writes the place name on sign_face."""
    b.box((-1.15, -.24, 0), (1.15, .24, .16), "renew_granite", .015, ("-z",))
    b.prism([(-1.0, .16), (1.0, .16), (1.0, .86), (.86, .98), (.42, 1.02), (0, 1.12), (-.42, 1.02), (-.86, .98), (-1.0, .86)], -.14, .14, WHITE, back=True)
    b.box((-.82, -.165, .30), (.82, -.13, .82), "renew_brass_hand", .012, ("+y",))
    b.poly([(-.78, -.168, .34), (.78, -.168, .34), (.78, -.168, .78), (-.78, -.168, .78)], "sign_face")


solid(make("name_stone", name_stone, name_stone), ("box", (-1.15, -.24, 0), (1.15, .24, 1.1)))
