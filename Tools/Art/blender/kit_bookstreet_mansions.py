"""The row across the street from the college: three houses with shops below and galleries above, built once and used again and again.

  gallery   12.60 m front   two storeys of iron veranda over the footpath, long and unbroken, louvred screens under each ceiling
  quoins     8.40 m front   stuccoed corners, louvred doors on small iron balconies, a pediment over the middle window
  arcade    10.50 m front   three arches at the bottom, one iron gallery above them, an open loggia under the roof

Heights: 4.20 + 3.75 + 3.60 m and a parapet = 12.6 to 13.2 m; the mapped neighbour dce8060ad780 is 14.0 m [M raster]. Everything else is [E],
read from the target picture (posts every 2.1 m, screens in the upper quarter, rail 1.0 m) and docs section 4.2. Front to -Y, pivot at the
left foot of the front wall seen from the street, on the paving. Depth 12 m. The verandas stand 2.35 m over the footpath: keep that strip free
of poles. Walls are the slot bookstreet_lime_warm, so another house can wear another colour."""
import math
import random

from mathutils import Matrix

import kit_bookstreet_stall as st
from kit_bookstreet_college import GREEN, PINK, SHADE, TRIM, arch_louvre, impost, loggia
from kit_landmark_lib import PI, lerp, make, op
from kit_landmark_parts import architrave, band, ceiling_lamp, cornice, dentils, hang, keystone, plinth, rail, spiral, urn, wall_lamp

WALL, IRON, TEAK, GLASS = "bookstreet_lime_warm", "renew_iron_paint", "bookstreet_teak_dark", "renew_glass_shop"
PAINT = "bookstreet_iron_green"                       # posts, rails and screens of the verandas: one step lighter than the louvred doors
Z1, Z2, Z3, OUT, DEPTH = 4.20, 7.95, 11.55, 2.35, 12.0


# ------------------------------------------------------------ iron veranda
def post(h, foot=False):
    def near(b):
        k = .5 if foot else 0
        b.box((-.10, -.10, 0), (.10, .10, .07 + k), PAINT, .01)
        b.lathe([(.085, .07 + k), (.09, .10 + k), (.07, .13 + k), (.055, .17 + k), (.052, .3 + k), (.044, h - .42), (.056, h - .41), (.058, h - .37), (.046, h - .35), (.048, h - .22), (.075, h - .13), (.095, h - .10), (.095, h - .07)], PAINT, 24,
                wave=lambda a, z: 1 - .10 * (.5 + .5 * math.cos(12 * a)) if .28 + k < z < h - .43 else 1)
        b.box((-.105, -.105, h - .07), (.105, .105, h), PAINT, .008)
        if not foot:
            b.lathe([(.05, 1.02), (.066, 1.04), (.066, 1.08), (.05, 1.10)], PAINT, 16)
    return make(f"ver_post_{'foot_' if foot else ''}{round(h * 100)}", near, lambda b: b.box((-.05, -.05, 0), (.05, .05, h), PAINT))


def panel_rail(w):
    """Cast panels between two posts: lyre scrolls and pointed bars, hand rail at 1.0 m."""
    def near(b):
        a = w / 2 - .05
        b.box((-a, -.035, .96), (a, .035, 1.0), PAINT, .01)
        for z in (.08, .20, .80):
            b.box((-a, -.014, z), (a, .014, z + .02), PAINT, .003)
        n = max(2, round(2 * a / .30))
        s = 2 * a / n
        for i in range(n + 1):
            x = -a + s * i
            x = max(-a + .01, min(a - .01, x))
            b.box((x - .010, -.010, .08), (x + .010, .010, .96), PAINT, 0)
        for i in range(n):
            c = -a + s * (i + .5)
            for q in (-1, 1):
                pts = [(c, .22), (c + q * s * .20, .30), (c + q * s * .30, .42), (c + q * s * .20, .55), (c + q * s * .07, .64)] + [(c + q * (s * .17) + q * u, .71 + v) for u, v in spiral(0, 0, .046, .012, PI if q > 0 else PI, 1.2, 12)]
                b.tube([(x, 0, z) for x, z in pts], .0075, PAINT, 5)
                b.tube([(c + q * (.05 + u), 0, .14 + v) for u, v in spiral(0, 0, .035, .008, 0, 1.1, 10)], .005, PAINT, 5)
            b.tube([(c, 0, .22), (c, 0, .80)], .007, PAINT, 5)
            b.tube([(c + .035 * math.cos(t), 0, .43 + .05 * math.sin(t)) for t in [PI / 5 * k for k in range(10)]], .006, PAINT, 5, closed=True)
            for k in range(2):
                x = c + (k - .5) * s * .5
                b.tube([(x + .032 * math.cos(t), 0, .88 + .032 * math.sin(t)) for t in [PI / 5 * j for j in range(10)]], .005, PAINT, 5, closed=True)
    return make(f"ver_rail_{round(w * 100)}", near, lambda b: b.box((-w / 2, -.02, .75), (w / 2, .02, 1.0), PAINT))


def screen(w, h=.86):
    """Louvred screen under a veranda ceiling: it keeps the noon sun and the rain out. Hangs from its origin."""
    def near(b):
        a = w / 2 - .055
        for x0, x1 in ((-a, -a + .06), (a - .06, a), (-.03, .03)):
            b.box((x0, -.028, -h), (x1, .028, 0), PAINT, .006)
        b.box((-a, -.03, -h), (a, .03, -h + .07), PAINT, .006); b.box((-a, -.03, -.07), (a, .03, 0), PAINT, .006)
        n = int((h - .16) / .07)
        for i in range(n):
            z = -h + .11 + i * (h - .18) / n
            for x0, x1 in ((-a + .06, -.03), (.03, a - .06)):
                with b.at(m=Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(-40), 4, "X")):
                    b.box((x0, -.034, -.006), (x1, .034, .006), PAINT, 0, ("-x", "+x"))
    return make(f"ver_screen_{round(w * 100)}_{round(h * 100)}", near, lambda b: b.box((-w / 2, -.02, -h), (w / 2, .02, 0), PAINT))


def bracket(r=.62):
    """The scrolled cantilever under a gallery or balcony; origin at the wall, under the floor."""
    def near(b):
        with b.at(yaw=90):
            b.box((-r, -.018, -.05), (0, .018, 0), PAINT, .004); b.box((-.05, -.018, -r), (0, .018, 0), PAINT, .004)
            b.tube([(-.03 - (r - .06) * (1 - math.cos(t)), 0, -r + .03 + (r - .06) * math.sin(t)) for t in [PI / 2 * i / 8 for i in range(9)]], .014, PAINT, 6)
            b.tube([(-.20 + u, 0, -.19 + v) for u, v in spiral(0, 0, .12, .02, PI * .25, 1.5, 18)], .009, PAINT, 5)
    return make(f"ver_bracket_{round(r * 100)}", near)


def gallery(b, x0, x1, z, h, bays, roofed=False, ground=False, seed=0):
    """One storey of veranda from x0 to x1: floor edge, posts, rail, screens. Floor at z, next floor or eave at z + h."""
    y = -OUT
    step = (x1 - x0) / bays
    b.box((x0 - .06, y - .10, z - .20), (x1 + .06, .02, z), TRIM, .012, ("+y",))
    b.poly([(x0, y, z + .012), (x1, y, z + .012), (x1, 0, z + .012), (x0, 0, z + .012)], "renew_oxide_floor", (0, 1))
    if not b.far:
        b.sweep([(x0 - .06, 0), (x0 - .06, y - .10), (x1 + .06, y - .10), (x1 + .06, 0)], band(z - .24, .24, .07), PINK if seed == 0 else TRIM)
        for i in range(round((x1 - x0) / .7) + 1):             # joists seen from the footpath
            x = lerp(x0 + .1, x1 - .1, i / round((x1 - x0) / .7))
            b.box((x - .04, y + .1, z - .34), (x + .04, 0, z - .195), PAINT, .005, ("+z", "+y"))
    for i in range(bays + 1):
        x = lerp(x0 + .07, x1 - .07, i / bays)
        b.put(post(h - .20 - (.12 if roofed else 0)), x, y + .04, z)
    b.box((x0, y - .02, z + h - .36), (x1, y + .10, z + h - .20), PAINT, .01)
    for s in (0, 1):
        b.box(((x0, x1 - .12)[s], y + .1, z + h - .36), ((x0 + .12, x1)[s], 0, z + h - .20), PAINT, .01, ("+y",))
    for i in range(bays):
        c = lerp(x0 + .07, x1 - .07, (i + .5) / bays)
        b.put(panel_rail(step), c, y + .04, z + .01); b.put(screen(step), c, y + .05, z + h - .36)
    ends = round(OUT / 1.17)
    for x, yaw in ((x0 + .07, 90), (x1 - .07, -90)):
        for k in range(ends):
            c = y + .04 + (OUT - .04) * (k + .5) / ends
            b.put(panel_rail(1.15), x, c, z + .01, yaw); b.put(screen(1.15), x, c, z + h - .36, yaw)


def eave(b, x0, x1, z, rise=.75):
    """A lean-to roof of painted sheet over the top gallery, with a fretted board."""
    y = -OUT - .35
    A, B = [(x0 - .25, y, z), (x1 + .25, y, z)], [(x1 + .25, .02, z + rise), (x0 - .25, .02, z + rise)]
    b.poly(A + B, st.ROOF, (0, 1)); b.poly([(p[0], p[1], p[2] - .03) for p in (A + B)[::-1]], PAINT, (0, 1))
    if b.far:
        return
    with b.at(0, y + .012, 0):
        st.valance(b, x0 - .25, x1 + .25, z + .01, 0, .16, .18)
    for s, x in ((90, x1 + .245), (-90, x0 - .245)):
        b.poly([(x, y, z - .03), (x, .02, z + rise - .03), (x, .02, z + rise), (x, y, z)][::1 if s > 0 else -1], PAINT, (1, 2))
    n = round((x1 - x0 + .5) / .42)
    for i in range(n + 1):
        x = lerp(x0 - .25, x1 + .25, i / n)
        b.tube([(x, y, z + .008), (x, .0, z + rise + .008)], .011, st.ROOF, 4)


# ------------------------------------------------------------ fronts
def shop(b, x, w, y, seed, kind="books"):
    """A teak shopfront 2.95 m high in the ground floor: stall riser, glass, fanlight, letter board, shelves of books behind."""
    h, r = 2.95, random.Random(seed)
    if b.far:
        b.poly([(x - w / 2, y - .03, 0), (x + w / 2, y - .03, 0), (x + w / 2, y - .03, h), (x - w / 2, y - .03, h)], TEAK)
        return
    with b.at(x, y, 0):
        a, door = w / 2, .95
        for q in (-a, a - .1):
            b.box((q, .06, 0), (q + .1, .2, h), TEAK, .008)
        b.box((-a, .02, h - .50), (a, .22, h), TEAK, .01)
        b.poly([(-a + .14, .018, h - .44), (a - .14, .018, h - .44), (a - .14, .018, h - .08), (-a + .14, .018, h - .08)], "sign_face")
        b.sweep([(-a, .04), (a, .04)], band(h - .03, .12, .12), TEAK)
        d0, d1 = -door / 2, door / 2
        for x0, x1 in ((-a + .1, d0), (d1, a - .1)):
            m = max(1, round((x1 - x0) / .62))
            for i in range(m):
                st.panel(b, lerp(x0, x1, i / m), lerp(x0, x1, (i + 1) / m), .04, .58, .07, TEAK, .06)
                b.box((lerp(x0, x1, i / m) - .02, .08, .58), (lerp(x0, x1, i / m) + .02, .13, h - .5), TEAK, .005)
            b.box((x0, .05, .58), (x1, .16, .63), TEAK, .006); b.box((x0, .08, 1.95), (x1, .13, 1.99), TEAK, .005)
            b.poly([(x0, .11, .63), (x1, .11, .63), (x1, .11, h - .5), (x0, .11, h - .5)], GLASS)
            sx = (x1 - x0 - .04) / st.BAY
            for j, z in enumerate((.70, 1.02, 1.36, 1.70)):    # the window display, then shelves
                b.box((x0, .20, z - .02), (x1, .46, z), st.WOOD, .003)
                b.put(st.faces(r.randrange(6)) if j in (0, 1) else st.row(r.randrange(8)), x0 + .02, .24, z, scale=(sx, 1, 1), group="book")
        for q in (d0 - .03, d1 - .03):
            b.box((q, .06, 0), (q + .06, .2, h - .5), TEAK, .006)
        room = 2.5                                             # the shop itself: floor, walls, ceiling, a wall of books at the end
        b.poly([(-a, .2, .02), (a, .2, .02), (a, room, .02), (-a, room, .02)], "renew_oxide_floor", (0, 1)); b.poly([(-a, room, h), (a, room, h), (a, .2, h), (-a, .2, h)], TRIM, (0, 1))
        b.poly([(-a, .2, 0), (-a, room, 0), (-a, room, h), (-a, .2, h)], SHADE, (1, 2)); b.poly([(a, room, 0), (a, .2, 0), (a, .2, h), (a, room, h)], SHADE, (1, 2))
        b.poly([(-a, room, 0), (a, room, 0), (a, room, h), (-a, room, h)], TEAK)
        n = max(1, int((w - .2) / st.BAY))
        for i in range(n):
            x0 = -n * st.BAY / 2 + i * st.BAY
            b.box((x0 - .02, room - .26, .05), (x0 + .01, room, 2.5), TEAK, .003)
            for j in range(6):
                z = .30 + j * .37
                b.box((x0, room - .25, z - .025), (x0 + st.BAY, room, z), st.WOOD, .003)
                b.put(st.row(r.randrange(8)), x0 + .01, room - .22, z, scale=(.97, 1, 1.1), group="book")
        b.box((-.55, 1.35, .02), (.55, 1.8, .95), TEAK, .012); b.put(st.pile(r.randrange(6)), -.25, 1.55, .95, group="book"); b.put(st.pile(r.randrange(6)), .3, 1.6, .95, group="book")
        ceiling_lamp(b, 0, 1.1, h, .5, lumens=700)
        b.box((d0, .06, 0), (d1, .5, .03), "renew_granite", .006, ("-z",))
        for x0, x1 in ((-a, d0 - .02), (d1 + .02, a)):         # low back of the window, so one sees over it into the shop
            b.box((x0, .47, .03), (x1, .5, 1.2), TEAK, .003)
        for q, s in ((d0, 1), (d1, -1)):                       # the open door leaves, folded into the shop
            b.box((q, .2, .04), (q + s * .045, .2 + door * .48, 2.4), TEAK, .006)


def upper(b, xs, z, y, seed, wide=1.12, tall=2.45, arched=0.0, frame=TRIM):
    """Louvred doors on an upper floor; returns the openings for the wall."""
    ops = [op(x, wide, z + .05, tall, arched) for x in xs]
    kinds = ((0, 0), (110, 110), (0, 75), (110, 110), (75, 0), (0, 0), (110, 110))
    for i, o in enumerate(ops):
        with b.at(0, y, 0):
            b.trim(o, architrave(.15, .055), frame)
            hang(b, o, .26, .3, style="louvre", leaves=kinds[(seed + i * 2) % 7], wood=TRIM, paint=GREEN)
    return ops


def body(b, w, top, parapet="solid", roof="landmark_roof_terrace"):
    """Side and back walls, roof. Neighbours hide most of the sides, so they carry few windows."""
    for (p, q), n in ((((w, 0), (w, DEPTH)), 0), (((w, DEPTH), (0, DEPTH)), round(w / 3)), (((0, DEPTH), (0, 0)), 0)):
        with b.front(p, q) as run:
            ops = [op(run * (i + .5) / n, 1.05, z, 1.7, 0) for i in range(n) for z in (1.3, Z1 + .9, Z2 + .8)]
            for k, (z0, z1) in enumerate(((0, Z1), (Z1, Z2), (Z2, top + .55))):
                here = [o for o in ops if z0 < o["z"] < z1]
                b.wall(0, run, z0, z1, here, WALL, .22)
                for i, o in enumerate(here):
                    hang(b, o, .22, .3, style="louvre", leaves=((0, 0), (110, 110))[(i + k) % 2], wood=TRIM, paint=GREEN)
                    if not b.far:
                        b.box((o["x"] - .7, -.12, o["z"] - .12), (o["x"] + .7, .02, o["z"]), TRIM, .012, ("+y",))
            b.sweep([(0, 0), (run, 0)], plinth(0, .55, .06), PINK, caps=False)
    b.poly([(0, 0, top), (w, 0, top), (w, DEPTH, top), (0, DEPTH, top)], roof, (0, 1))
    for (p, q), yaw in ((((w, 0), (w, DEPTH)), 0), (((w, DEPTH), (0, DEPTH)), 0), (((0, DEPTH), (0, 0)), 0)):
        with b.front(p, q) as run:
            b.box((0, .22, top - .02), (run, .24, top + .55), WALL, 0) if b.far else b.box((-.03, -.04, top + .53), (run + .03, .28, top + .61), TRIM, .015)
            b.poly([(run, .22, top), (0, .22, top), (0, .22, top + .55), (run, .22, top + .55)], WALL)


def quoin(b, x0, x1, z0, z1, y=0.0, mat=TRIM):
    if b.far:
        return
    n = round((z1 - z0) / .40)
    for i in range(n):
        d = .0 if i % 2 else .14
        lo, hi = (x0, x1 - d) if x0 < 1 else (x0 + d, x1)
        b.box((lo, y - .07, lerp(z0, z1, i / n) + .012), (hi, y + .02, lerp(z0, z1, (i + 1) / n) - .012), mat, .018, ("+y",))


def build_gallery(b):
    w, bays = 12.6, 6
    xs = [w * (i + .5) / bays for i in range(bays)]
    b.section("front")
    shops = [op(x, 3.5, 0, 2.95) for x in (2.15, 6.3, 10.45)]
    b.wall(0, w, 0, Z1, shops, WALL, .06)
    for i, o in enumerate(shops):
        shop(b, o["x"], 3.5, 0, 3 + i)
    for k, z in enumerate((Z1, Z2)):
        b.wall(0, w, z, (Z2, Z3 + .2)[k], upper(b, xs, z, 0, 2 + k * 3, arched=.22), SHADE, .26)
        gallery(b, .05, w - .05, z, (Z2 - Z1, Z3 - Z2)[k], bays, k == 1)
    eave(b, .05, w - .05, Z3 - .18)
    for i in range(bays + 1):                                  # posts on the footpath carry it all
        b.put(post(Z1 - .20, True), lerp(.12, w - .12, i / bays), -OUT + .04, 0)
    if not b.far:
        b.box((.05, -OUT - .02, Z1 - .34), (w - .05, -OUT + .10, Z1 - .19), PAINT, .01)
        for i in range(bays + 1):
            x = lerp(.12, w - .12, i / bays)
            for s in (-1, 1):
                if 0 <= i + s <= bays:
                    st.spandrel(b, x, s, -OUT + .04, Z1 - .33, .62)
        for i in (0, 2, 4):
            ceiling_lamp(b, xs[i] + 1.05, -1.2, Z1 - .2, .55)
        for k, z in enumerate((Z1, Z2)):
            ceiling_lamp(b, xs[1], -1.2, z + 3.4 - .1 * k, .6); ceiling_lamp(b, xs[4], -1.2, z + 3.4 - .1 * k, .6)
    b.section("body")
    top = Z3 + .55
    b.wall(0, w, Z3 + .2, top + .75, [], WALL, .2)
    b.sweep([(0, 0), (w, 0)], cornice(top + .10, .42, .34), TRIM, caps=True)
    b.box((-.02, -.06, top + .72), (w + .02, .24, top + .82), TRIM, .015)
    body(b, w, top)


def balcony(b, x, z, w=1.9, out=.72):
    b.box((x - w / 2, -out, z - .14), (x + w / 2, .02, z), TRIM, .012, ("+y",))
    b.box((x - w / 2 - .04, -out - .04, z - .05), (x + w / 2 + .04, .02, z + .0), TRIM, .012, ("+y",))
    b.put(panel_rail(w), x, -out + .03, z)
    for s in (-1, 1):
        b.put(panel_rail(out), x + s * (w / 2 - .03), -out / 2, z, 90)
        b.put(post(1.3), x + s * (w / 2 - .03), -out + .03, z, scale=(.45, .45, .82))
        b.put(bracket(.55), x + s * (w / 2 - .25), 0, z - .14)


def build_quoins(b):
    w = 8.4
    xs = [1.75, 4.2, 6.65]
    b.section("front")
    fronts = [op(2.45, 3.6, 0, 2.95), op(6.3, 2.3, 0, 2.95)]
    b.wall(0, w, 0, Z1, fronts, WALL, .06)
    shop(b, 2.45, 3.6, 0, 11); shop(b, 6.3, 2.3, 0, 12)
    for k, z in enumerate((Z1, Z2)):
        ops = upper(b, xs, z, 0, 4 + k * 2, 1.15, 2.4, 0 if k else .3)
        b.wall(0, w, z, (Z2, Z3 + .1)[k], ops, WALL, .26)
        for i, o in enumerate(ops):
            if b.far:
                continue
            hood = o["z"] + o["h"] + o["rise"] + .30
            if k == 0:
                b.sweep([(o["x"] - .82, 0), (o["x"] + .82, 0)], cornice(hood, .20, .24), TRIM)
                if i == 1:
                    b.prism([(o["x"] - .84, hood + .20), (o["x"] + .84, hood + .20), (o["x"], hood + .62)], -.18, .02, TRIM)
            else:
                keystone(b, o, .42, .2, .1, PINK, -.02)
            for s in (-1, 1):
                b.box((o["x"] + s * .74 - .09, -.05, o["z"]), (o["x"] + s * .74 + .09, .02, hood - .02), TRIM, .01, ("+y",))
    if b.far:
        b.box((1.0, -.7, Z1 + .2), (w - 1.0, 0, Z1 + 1.0), PAINT)
    else:
        for x in xs:
            balcony(b, x, Z1 + .02, 1.95)
        balcony(b, xs[1], Z2 + .02, 1.95)
    quoin(b, .0, .62, .6, Z3); quoin(b, w - .62, w, .6, Z3)
    b.sweep([(0, 0), (w, 0)], band(Z1 - .36, .34, .16), PINK); b.sweep([(0, 0), (w, 0)], band(Z2 - .28, .26, .12), PINK)
    top = Z3 + .55
    b.wall(0, w, Z3 + .1, top + .2, [], WALL, .2)
    b.sweep([(0, 0), (w, 0)], cornice(Z3 + .14, .56, .50), TRIM); dentils(b, [(0, 0), (w, 0)], Z3 + .20, .1, .1, .09, .22, TRIM, .06)
    rail(b, [(.12, .12), (w - .12, .12)], top + .16, 1.0, TRIM, .30, 2.72, .13)
    if not b.far:
        for x in (.12, w - .12):
            b.put(urn(.8), x, .12, top + 1.22)
        wall_lamp(b, 4.42, -.02, 3.25)
        b.tube([(.72, -.10, .1), (.72, -.10, Z3 + .1)], .05, WALL, 10)
    b.section("body")
    body(b, w, top)


def build_arcade(b):
    w, bays = 10.5, 5
    b.section("front")
    a_xs = [1.95, 5.25, 8.55]
    arches = [op(x, 2.55, 0, 2.15, 1.275) for x in a_xs]
    b.wall(0, w, 0, Z1, arches, WALL, .5, SHADE)
    for o in arches:
        q = op(o["x"], o["w"], o["z"] + o["h"], 0, o["rise"])
        b.trim(q, architrave(.30, .08), PINK); keystone(b, o, .52, .26, .16, PINK)
        impost(b, o["x"] - o["w"] / 2 - .30, o["x"] - o["w"] / 2 + .02, 0, 2.15); impost(b, o["x"] + o["w"] / 2 - .02, o["x"] + o["w"] / 2 + .30, 0, 2.15)
    if not b.far:
        y1 = 2.6
        b.poly([(0, .5, .02), (w, .5, .02), (w, y1, .02), (0, y1, .02)], "renew_sandstone_flag", (0, 1)); b.poly([(0, y1, 3.95), (w, y1, 3.95), (w, .5, 3.95), (0, .5, 3.95)], TRIM, (0, 1))
        b.poly([(0, .5, 0), (0, y1, 0), (0, y1, 3.95), (0, .5, 3.95)], SHADE, (1, 2)); b.poly([(w, y1, 0), (w, .5, 0), (w, .5, 3.95), (w, y1, 3.95)], SHADE, (1, 2))
        b.wall(0, w, 0, 3.95, [op(x, 2.7, 0, 2.95) for x in a_xs], SHADE, .06, y=y1)
        for i, x in enumerate(a_xs):
            shop(b, x, 2.7, y1, 21 + i); ceiling_lamp(b, x, 1.5, 3.95, .7)
    xs = [w * (i + .5) / bays for i in range(bays)]
    b.wall(0, w, Z1, Z2, upper(b, xs, Z1, 0, 1, arched=.22), SHADE, .26)
    gallery(b, .05, w - .05, Z1, 3.10, bays, True, seed=1); eave(b, .05, w - .05, Z1 + 2.92, .60)
    if not b.far:
        for i in range(bays + 1):                              # this one hangs on brackets, no post on the footpath
            b.put(bracket(1.35), lerp(.2, w - .2, i / bays), 0, Z1 - .34)
    tops = [op(x, 2.2, Z2 + .12, 1.72, .72) for x in (1.85, 5.25, 8.65)]
    b.wall(0, w, Z2, Z3 + .2, tops, WALL, .42, SHADE)
    for o in tops:
        s = o["z"] + o["h"]
        b.trim(op(o["x"], o["w"], s, 0, o["rise"]), architrave(.24, .07), PINK); keystone(b, o, .42, .2, .12, PINK)
        impost(b, o["x"] - 1.38, o["x"] - 1.08, 0, s); impost(b, o["x"] + 1.08, o["x"] + 1.38, 0, s)
        b.put(arch_louvre(o["w"], o["rise"], .3), o["x"], .2, s)
        if not b.far:
            rail(b, [(o["x"] - 1.1, .16), (o["x"] + 1.1, .16)], Z2 + .12, .95, TRIM, .26, thick=.11, piers=False)
    if not b.far:
        loggia(b, .25, w - .25, .42, 2.6, Z2 + .1, Z3 + .1)
        b.wall(0, w, Z2, Z3 + .1, upper(b, [2.3, 5.25, 8.2], Z2 + .08, 2.6, 0), SHADE, .26, y=2.6)
        ceiling_lamp(b, 3.6, 1.4, Z3 + .1, .6)
    top = Z3 + .55
    b.wall(0, w, Z3 + .2, top + .2, [], WALL, .2)
    b.sweep([(0, 0), (w, 0)], cornice(Z3 + .18, .54, .46), TRIM); dentils(b, [(0, 0), (w, 0)], Z3 + .24, .1, .1, .09, .22, TRIM, .06)
    b.wall(0, w, top + .15, top + .95, [], WALL, .2); b.box((-.02, -.06, top + .92), (w + .02, .24, top + 1.04), TRIM, .015)
    if not b.far:
        for i in range(5):
            st.panel(b, .5 + i * 1.92, 2.3 + i * 1.92, top + .28, top + .84, -.03, TRIM, .08)
        for x in (.2, w - .2):
            b.put(urn(.75), x, .1, top + 1.04)
    b.section("body")
    body(b, w, top)


WIDTH = dict(gallery=12.6, quoins=8.4, arcade=10.5)
