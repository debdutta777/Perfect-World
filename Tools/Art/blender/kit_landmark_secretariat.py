"""The old secretariat, "Lal Dighi Secretariat" (RENEWED_CITY.md 8.1), rebuilt from measured photos: Docs/Kolkata/MAHAKARAN_STUDY.md.

Pivot: middle of the mapped south front, at pavement level. Everything is drawn in one front frame: x runs from the west end to the east end
(0 to 222), y goes into the building, z up. The end pavilions stand at y = 1.7, the centre at 2.0 with its columns before it, the wings at 7.5.
Side walls are frames of their own (side_frame). The study says which parts are measured and which are estimates.
"""
import math

import kit_landmark_mahakaran as mk
import kit_landmark_mahakaran_hall as inside
import kit_landmark_mahakaran_west as west_end
import kit_landmark_sculpt as carved
from kit_landmark_lib import PI, along, lerp, make, op, outline
from kit_landmark_mahakaran import WOOD, flatcap, grille, pier, strips
from kit_landmark_parts import (IRON, IRON_WHITE, RED, TRIM, architrave, band, ceiling_lamp, column, cornice, dentils, hang as hang_plain, modillion,
                                rail, rustic, scroll_rail, urn, wall_lamp)

LIMEWALL, FLOOR, ROOF = "renew_lime_cream", "renew_oxide_floor", "landmark_roof_terrace"
STONE, CARD, PAVE = "renew_sandstone_cut", "landmark_room", "renew_sandstone_flag"
FRONT, PAV, WING, CENTRE = 222.0, 30.5, 62.95, 35.1           # lengths along the front
PY, CY, WY = 1.7, 2.0, 7.5                                     # where the walls stand
STRING, F1, F2, A1, C1 = 5.3, 5.55, 11.35, 15.88, 17.52        # string course, floors, underside and top of the main entablature
DEEP, UPPER = 21.0, 9.9                                        # depth of a pavilion, and of its fourth floor
A2P, C2P, A2C, C2C = 21.3, 22.8, 21.0, 22.6                    # upper entablature: pavilions, centre
GATE_AT, OUT_N = 80.69, 1.2                                    # the carriage arch along the north front, and how far its blocks stand out
STATES = ((0, 0),) * 9 + ((0, 78), (34, 34), (78, 78))


def statue(w, who, h, x, y, z):
    """All figures of one kind share one mesh, cut 2.45 high."""
    w.put(carved.figure(who, h=2.45), x, y, z, 0, h / 2.45, group="figure")


def leaves(w):
    return w.pick.choice(STATES)


def shutters(w, o, y, lit=.3, deep=.30):
    hang_plain(w, o, y + deep, lit, style="louvre", leaves=leaves(w), wood=WOOD, paint=WOOD, bars=2)


def sash(w, o, y, lit=.45, deep=.36, bars=3):
    hang_plain(w, o, y + deep, lit, wood=WOOD, bars=bars)


def grid(w, o, y, deep=.30, step=.30, lit=.4, card=True):
    """A white grid with old glass behind it."""
    w.put(grille(o["w"], o["h"], o["rise"], step), o["x"], y + deep, o["z"])
    for name, dy in hang_glass(o):
        w.put(name, o["x"], y + deep + .06, o["z"], group="glass")
    if card:                                                        # no card where a real room is behind
        w.room(o, y + deep + .22, lit)


def hang_glass(o):
    from kit_landmark_parts import window
    return [p for p in window(o["w"], o["h"], o["rise"], wood=WOOD) if p[0].startswith("glass")]


def ring_of(o):
    """The head of an arched opening alone, for mouldings that stop at the springing."""
    return op(o["x"], o["w"], o["z"] + o["h"], 0, o["rise"])


def imposts(w, xs, z, wd, y=0.0, h=.34, ahead=.16):
    for x in xs:
        w.box((x - wd / 2, y - ahead * .6, z - h), (x + wd / 2, y + .02, z - h * .4), TRIM, .012, ("+y",))
        w.box((x - wd / 2 - .05, y - ahead, z - h * .4), (x + wd / 2 + .05, y + .02, z), TRIM, .015, ("+y",))


# ------------------------------------------------------------ the long lines
def entablature(w, path, brackets=True):
    """The main order's top: three steps, plain frieze, dentils, brackets, a deep cornice. One height all round the house."""
    w.sweep(path, [(0, A1), (.05, A1), (.05, A1 + .17), (.09, A1 + .19), (.09, A1 + .38), (.17, A1 + .45), (.17, A1 + .52), (.05, A1 + .54), (.05, A1 + .84), (.12, A1 + .90), (.12, A1 + .94)], TRIM)
    dentils(w, path, A1 + .94, .10, .13, .10, .19, TRIM, .06)
    w.sweep(path, [(.06, A1 + .92), (.06, A1 + 1.08)], TRIM)
    w.sweep(path, cornice(A1 + 1.07, C1 - A1 - 1.07, .80), TRIM)
    if brackets:
        for x, y, yaw in along(path, .62, .31):
            w.put(modillion(.22, .33, .56), x, y, A1 + .945, yaw)


def upper_entablature(w, path, z0, z1, tall=True):
    d = .80 if tall else .50
    w.sweep(path, [(0, z0), (.05, z0), (.05, z0 + .18), (.10, z0 + .21), (.10, z0 + .34), (.15, z0 + .38), (.15, z0 + .44), (.05, z0 + .46), (.05, z1 - .54)], TRIM)
    w.sweep(path, cornice(z1 - .54, .54, d), TRIM)
    if tall:                                                       # long consoles stand in the frieze, moulded courses between them
        for z in (.58, .72, .86):
            w.sweep(path, [(.05, z0 + z), (.10, z0 + z + .02), (.10, z0 + z + .06), (.05, z0 + z + .08)], TRIM, caps=False)
        for x, y, yaw in along(path, .64, .32):
            w.put(modillion(.17, .60, .50), x, y, z1 - .54 - .46, yaw)
    else:
        dentils(w, path, z1 - .82, .11, .16, .12, .22, TRIM, .06)
        w.sweep(path, [(.05, z0 + .62), (.12, z0 + .66), (.12, z0 + .72), (.05, z0 + .76)], TRIM, caps=False)


def string(w, path, carved_strip=True):
    """The red moulding over the ground floor."""
    w.sweep(path, [(0, 4.86), (.08, 4.90), (.08, 4.98), (.20, 5.10), (.26, 5.12), (.26, 5.24), (.20, 5.30), (.10, 5.34), (.10, 5.46), (0, 5.50)], RED)
    dentils(w, path, 4.97, .10, .12, .10, .21, RED, .07)


def base(w, path, gaps=(), tall=False):
    """The stone foot of a wall. gaps: stretches of doors, (from, to) measured along x on walls that run along x. tall: the granite of the rear."""
    line = [(.22, 0), (.22, 1.14), (.16, 1.22), (.0, 1.26)] if tall else [(.20, 0), (.20, .42), (.14, .50), (.0, .56)]
    runs, now = [], [path[0]]
    for p, q in zip(path, path[1:]):
        for a, b in sorted(gaps):
            if abs(p[1] - q[1]) < .01 and p[0] < a and b < q[0]:
                runs.append(now + [(a, p[1])])
                now = [(b, p[1])]
        now.append(q)
    for run in runs + [now]:
        w.sweep(run, line, "renew_granite" if tall else STONE)


def parapet(w, path, z, h, thick=.32):
    """A red parapet with a cream coping; its outer face runs on the path."""
    w.sweep(path, [(0, z), (.10, z), (.10, z + .16), (.0, z + .20), (.0, z + h - .16)], RED)
    w.sweep(path, [(.0, z + h - .16), (.12, z + h - .12), (.12, z + h - .02), (.08, z + h), (-thick - .08, z + h), (-thick - .12, z + h - .02), (-thick - .12, z + h - .12), (-thick, z + h - .16)], TRIM)
    w.sweep(path, [(-thick, z + h - .16), (-thick, z)], RED)


def post(w, x, y, z, h, wd=.62, top=None, cream=False):
    """A block in a parapet; top: ("urn", height) or ("figure", who, height)."""
    w.box((x - wd / 2, y - .12, z), (x + wd / 2, y + .46, z + h), TRIM if cream else RED, .02)
    w.box((x - wd / 2 - .08, y - .20, z + h), (x + wd / 2 + .08, y + .54, z + h + .10), TRIM, .02)
    w.box((x - wd / 2 - .02, y - .14, z + h + .10), (x + wd / 2 + .02, y + .48, z + h + .18), TRIM, .02)
    if top and top[0] == "urn":
        w.put(urn(top[1]), x, y + .17, z + h + .18)
    elif top:
        statue(w, top[1], top[2], x, y + .17, z + h + .18)


def side_frame(w, x, y, right, length):
    """Frame of a wall that looks east (right) or west; local x runs left to right for somebody facing it."""
    return w.at(x, y, 0, 90) if right else w.at(x, y + length, 0, -90)


# ------------------------------------------------------------ groups of windows
def serliana(w, x, sill, spring, aw=2.04, sw=.80, y=0.0, wall=None, louvre=False, ent=.42):
    """The openings of an arch between two narrow lights; draws columns and little entablatures and returns the openings for the wall."""
    gap = .34
    sx = aw / 2 + gap + sw / 2
    main = op(x, aw, sill, spring - sill, aw / 2)
    sides = [op(x + s * sx, sw, sill, spring - ent - sill) for s in (-1, 1)]
    if not w.far:
        for s in (-1, 1):
            a, b = sorted((x + s * (aw / 2 + .0), x + s * (aw / 2 + gap + sw + .26)))
            w.box((a, y - .16, spring - ent), (b, y + .10, spring - .14), TRIM, .012, ("+y",))
            w.box((a - .04, y - .24, spring - .14), (b + .04, y + .10, spring), TRIM, .018, ("+y",))
            for c in (aw / 2 + gap / 2, aw / 2 + gap + sw + .12):
                w.put(column(.19, spring - ent - sill, "corinth", 0, TRIM), x + s * c, y - .06, sill)
        if louvre:
            low = op(x, aw, sill, spring - sill - .10)
            sash(w, low, y)
            w.put(mk.make(f"fanlouvre_{int(aw * 100)}", lambda b: fan_louvre(b, aw)), x, y + .24, spring - .08)
        else:
            low = op(x, aw, sill, spring - sill - .30)
            sash(w, low, y)
            half = op(x, aw, spring - .26, .26, aw / 2)
            grid(w, half, y, .26, .26)
        for o in sides:
            sash(w, o, y, bars=4)
    return [sides[0], main, sides[1]]


def fan_louvre(b, wd):
    """A half-round head of fixed white louvres behind two uprights."""
    a, n = wd / 2, 13
    for i in range(n):
        z = .03 + i * (a - .06) / n
        q = math.sqrt(max(0, a * a - z * z)) - .03
        if q > .06:
            b.poly([(-q, -.03, z - .03), (q, -.03, z - .03), (q, .04, z + .05), (-q, .04, z + .05)], WOOD)
            b.poly([(-q, -.03, z - .045), (q, -.03, z - .045), (q, -.03, z - .03), (-q, -.03, z - .03)], WOOD)
    for x in (-a * .34, a * .34):
        b.box((x - .03, -.055, 0), (x + .03, .05, math.sqrt(a * a - x * x) - .02), WOOD, .006)
    b.box((-a, -.06, -.06), (a, .06, .03), WOOD, .008)
    b.poly([(q * math.cos(PI * i / 20), .07, q * math.sin(PI * i / 20)) for q in (a,) for i in range(21)], CARD)


def twin(w, x, sill, spring, wd, y=0.0, ring=True):
    """Two small arches under one big one, with a carved head: returns the big opening; the inner wall is drawn 0.34 back."""
    r = wd / 2
    big = op(x, wd, sill, spring - sill, r)
    d, sw = y + .34, wd * .36
    small = [op(x + s * wd * .235, sw, sill + .02, spring - sill - .42, sw / 2) for s in (-1, 1)]
    w.wall(x - r - .05, x + r + .05, sill, spring + r + .05, small, RED, .22, TRIM, y=d)
    if not w.far:
        for o in small:
            shutters(w, o, d, .3, .22)
            w.trim(ring_of(o), architrave(.10, .05), TRIM, y=d)
        w.put(column(.20, spring - sill - .34, "corinth", 0, TRIM), x, d - .12, sill)
        imposts(w, (x - r + .05, x + r - .05), spring - .34, .22, d, .22, .12)
        w.box((x - .2, d - .24, spring - .34), (x + .2, d, spring - .20), TRIM, .012, ("+y",))
        w.put(make(f"twin_head_{int(wd * 100)}", lambda b: twin_head(b, r)), x, d - .01, spring)
        if ring:
            w.put(mk.leafring(r + .06, wd * .13), x, y, spring)
        else:
            w.trim(ring_of(big), architrave(.24, .10), RED, y=y)
    return big


def twin_head(b, r):
    n = 24
    pts = [(r * .90 * math.cos(PI * i / n), .22 + r * .72 * math.sin(PI * i / n)) for i in range(n + 1)]
    b.prism(pts, -.05, .0, TRIM)
    with b.at(0, -.05, .22 + r * .30):
        carved.rosette(b, 0, 0, r * .26, TRIM, .06, 8)
        for s in (-1, 1):
            carved.scroll(b, s * r * .46, -r * .06, r * .17, s, PI if s > 0 else 0, TRIM, .05, leafy=False)
            carved.flat_leaf(b, s * r * .22, r * .14, PI / 2 - s * .7, r * .34, TRIM, .05, .8, bend=s * .6)


def ground_arch(w, o, y, ahead=.14, door=False, key=.62):
    """A wide street arch: cream frame, a second ring, imposts, big keystone, grille or door."""
    if w.far:
        return
    r = ring_of(o)
    w.trim(o, architrave(.13, .07), TRIM, y=y)
    w.trim(r, architrave(.17, ahead), TRIM, y=y, grow=.40)
    a = o["w"] / 2
    imposts(w, (o["x"] - a - .34, o["x"] + a + .34), o["z"] + o["h"], .56, y, .30, .18)
    w.prism([(o["x"] - .17, o["z"] + o["h"] + o["rise"] - .04), (o["x"] + .17, o["z"] + o["h"] + o["rise"] - .04), (o["x"] + .27, o["z"] + o["h"] + o["rise"] + key), (o["x"] - .27, o["z"] + o["h"] + o["rise"] + key)], y - .30, y + .02, TRIM)
    if door:
        w.put(make(f"doors_{int(o['w'] * 100)}x{int(o['h'] * 100)}", lambda b: teak_doors(b, o["w"], o["h"])), o["x"], y + .42, o["z"], group="door")
        half = op(o["x"], o["w"], o["z"] + o["h"], .02, o["rise"])
        grid(w, half, y, .36, .32)
    else:
        grid(w, o, y, .36, .30)


def teak_doors(b, wd, h):
    """Two panelled leaves in a frame."""
    t = "renew_teak_oiled"
    b.box((-wd / 2, -.06, h - .14), (wd / 2, .06, h + .04), t, .012)
    for s in (-1, 1):
        b.box((s * wd / 2 - .08, -.06, 0), (s * wd / 2 + .08, .06, h), t, .01)
        x0, x1 = sorted((s * .012, s * (wd / 2 - .08)))
        b.box((x0, -.03, .02), (x1, .03, h - .14), t, .006)
        m = (x1 - x0)
        for i in range(2):
            for z0, z1 in ((.14, h * .30), (h * .34, h * .60), (h * .64, h - .28)):
                a = x0 + .10 + i * (m - .08) / 2
                b.box((a, -.058, z0), (a + (m - .08) / 2 - .12, -.02, z1), t, .022, ("+y",))
        with b.at(s * .10, -.05, h * .45):
            b.lathe([(.001, -.04), (.028, -.02), (.034, 0), (.028, .02), (.001, .04)], "renew_brass_hand", 10)


def hooded(w, x, y=0.0, two=False):
    """The small third-floor window group under curved cream hoods. Returns its openings."""
    mids = [op(x + d, .62, 18.15, 1.45, .31) for d in ((-.42, .42) if two else (0,))]
    if not two:
        mids = [op(x, .76, 18.15, 1.45, .38)]
    far = 1.42 if two else 1.02
    slots = [op(x + s * far, .34, 18.35, .95, .17) for s in (-1, 1)]

    def hood(b, r):
        n = 16
        for a, c, d in ((r, r + .09, .22), (r + .08, r + .17, .32)):
            b.prism([(q * math.cos(PI * (.08 + .84 * i / n)), q * math.sin(PI * (.08 + .84 * i / n))) for q, order in ((c, range(n + 1)), (a, range(n, -1, -1))) for i in order], -d, .02, TRIM)
        for s in (-1, 1):
            b.box((s * (r + .12) - .13, -.26, r * .10 - .10), (s * (r + .12) + .13, .02, r * .28), TRIM, .012, ("+y",))
        if r > .5:
            b.prism([(-.30, r + .13), (.30, r + .13), (.22, r + .24), (.10, r + .28), (.12, r + .40), (0, r + .50), (-.12, r + .40), (-.10, r + .28), (-.22, r + .24)], -.28, .02, TRIM)
    if not w.far:
        big = 1.02 if two else .66
        w.put(make(f"hood_{int(big * 100)}", lambda b: hood(b, big)), x, y, 19.50 if two else 19.62)
        for o in slots:
            w.put(make("hood_36", lambda b: hood(b, .30)), o["x"], y, o["z"] + o["h"] - .06)
            w.put("room_dark", o["x"], y + .2, o["z"], scale=(o["w"], 1, o["h"] + o["rise"]), group="room")
        for o in mids:
            shutters(w, o, y)
        w.box((x - far - .3, y - .16, 18.0), (x + far + .3, y + .02, 18.12), TRIM, .015, ("+y",))
    return sorted(slots + mids, key=lambda o: o["x"])


# ------------------------------------------------------------ end pavilions
def pavilion_wall(w, L, floors, y=0.0, deep=.55):
    """Four storeys of one flat stretch of wall. floors: openings by storey."""
    for (z0, z1), ops in zip(((0, STRING), (STRING, 10.7), (10.7, A1 + .02), (C1 - .05, A2P + .02)), floors):
        if ops is not None:
            w.wall(L[0], L[1], z0, z1, ops, RED, deep, RED, y=y)


def pavilion_front(w, x0):
    with w.at(x0, PY):
        mid = PAV / 2
        for s in (-1, 1):                                          # ---- side bays, 0.25 forward
            c, y = mid + s * 7.4, -.25
            g = op(c, 2.6, .35, 1.85, 1.3)
            f1 = serliana(w, c, 6.05, 8.0, 2.04, .80, y)
            f2 = serliana(w, c, 11.5, 13.65, 2.06, .80, y, louvre=True)
            f3 = [op(c + d, .92, 18.15, 1.68, .46) for d in (-1.42, 0, 1.42)]
            pavilion_wall(w, (c - 3.75, c + 3.75), ([g], f1, f2, f3), y)
            ground_arch(w, g, y)
            for a, b in ((c - 3.72, c - 2.0), (c + 2.0, c + 3.72)):
                rustic(w, a, b, .56, 4.42, RED, .46, .08, y)
            w.put(mk.leafring(1.12, .40), c, y, 8.0)
            for d in (-3.25, -2.52, 2.52, 3.25):
                pier(w, c + d, .48, 6.05, 9.75, .14, .60, .26, y=y)
                pier(w, c + d, .48, 11.5, A1, .14, .62, .26, y=y)
            for q in (-1, 1):
                w.put(mk.boss(.17), c + q * 1.72, y, 14.95)
                w.box((c + q * 2.88 - .72, y - .22, 5.48), (c + q * 2.88 + .72, y + .02, 6.05), RED, .02, ("+y",))
                pier(w, c + q * 2.95, 1.30, C1, A2P, .14, .76, .30, y=y, sunk=True)
                for d in (1.21,):
                    w.box((c + q * d - .20, y - .28, 5.48), (c + q * d + .20, y + .02, 6.05), RED, .02, ("+y",))
            rail(w, [(c - 1.0, y - .14), (c + 1.0, y - .14)], 5.48, .57, TRIM, .24, 9, .10, piers=False)
            for q in (-1, 1):
                a = c + q * 1.80
                rail(w, [(a - .36, y - .14), (a + .36, y - .14)], 5.48, .57, TRIM, .24, 9, .10, piers=False)
            w.trim(ring_of(f2[1]), architrave(.30, .09), RED, y=y)
            strips(w, c - 3.6, c + 3.6, 10.02, .30, y)
            for o in f3:
                shutters(w, o, y)
                w.trim(ring_of(o), architrave(.20, .08), RED, y=y)
                w.prism([(o["x"] - .11, 20.42), (o["x"] + .11, 20.42), (o["x"] + .16, 21.02), (o["x"] - .16, 21.02)], y - .16, y + .02, TRIM)
            for d in (-2.13, -.71, .71, 2.13):
                w.put(flatcap(.34, .30, .10), c + d, y, 19.56)
            rail(w, [(c - 2.0, y - .10), (c + 2.0, y - .10)], C1 + .02, .56, TRIM, .22, 9, .09, piers=False)
        y = 0.0                                                    # ---- the middle
        g = op(mid, 2.3, .16, 2.55, 1.15)
        f1 = [op(mid + d, 1.5, 6.05, 2.0, .75) for d in (-2.42, 0, 2.42)]
        ends = [op(mid + d, .60, 11.5, 1.73) for d in (-3.27, 0, 3.27)]
        arches = [op(mid + d, 2.06, 11.5, 2.15, 1.03) for d in (-1.85, 1.85)]
        f3 = [op(mid + (i - 1.5) * 1.82, .98, 18.15, 1.68, .49) for i in range(4)]
        pavilion_wall(w, (mid - 3.65, mid + 3.65), ([op(mid + d, .7, 1.4, 1.5, .35) for d in (-2.75,)] + [g] + [op(mid + 2.75, .7, 1.4, 1.5, .35)], f1, [ends[0], arches[0], ends[1], arches[1], ends[2]], f3), y)
        for o in f1:
            grid(w, o, y, .30, .30)
            w.trim(ring_of(o), architrave(.32, .10), RED)
            w.prism([(o["x"] - .15, 8.76), (o["x"] + .15, 8.76), (o["x"] + .22, 9.46), (o["x"] - .22, 9.46)], -.26, .02, TRIM)
        imposts(w, [mid + d for d in (-3.42, -1.21, 1.21, 3.42)], 8.05, .62, 0, .36, .22)
        for o in arches:
            sash(w, op(o["x"], o["w"], 11.5, 2.05), y)
            w.put(make("fanlouvre_206", lambda b: fan_louvre(b, 2.06)), o["x"], y + .24, 13.57)
        for o in arches:
            w.trim(ring_of(o), architrave(.30, .10), RED)
            w.prism([(o["x"] - .13, 14.70), (o["x"] + .13, 14.70), (o["x"] + .19, 15.42), (o["x"] - .19, 15.42)], -.22, .02, TRIM)
        for o in ends:
            sash(w, o, y, bars=4)
        for a, b in ((mid - 3.32, mid - 2.60), (mid - .56, mid + .84), (mid + 2.88, mid + 3.60)):
            w.box((a - .28, -.16, 13.23), (b, .02, 13.51), TRIM, .012, ("+y",))
            w.box((a - .30, -.24, 13.51), (b + .03, .02, 13.65), TRIM, .018, ("+y",))
        for d in (-3.52, -3.02, -.72, -.44, .44, .72, 3.02, 3.52):
            w.put(column(.19, 1.73, "corinth", 0, TRIM), mid + d, -.06, 11.5)
        w.put(mk.boss(.30), mid, 0, 14.95)
        strips(w, mid - 3.5, mid + 3.5, 10.02, .30)
        for i, o in enumerate(f3):
            shutters(w, o, y)
            w.put(mk.pierced(.98, .52), o["x"], -.02, C1 + .06)
            w.trim(ring_of(o), architrave(.24, .09), RED)
        w.sweep([(mid - 3.6, 0), (mid + 3.6, 0)], [(0, 19.66), (.06, 19.68), (.06, 19.80), (0, 19.83)], RED)
        porch(w, mid, g)
        for s in (-1, 1):                                          # ---- the two ends
            c = mid + s * (mid - 2.45)
            a, b = sorted((mid + s * 11.15, mid + s * mid))
            g = op(c, 1.5, .9, 1.7, .75)
            f1 = op(c, 1.5, 6.05, 2.1, .75)
            f2 = twin(w, c, 11.5, 13.95, 2.0)
            pavilion_wall(w, (a, b), ([g], [f1], [f2], hooded(w, c)))
            grid(w, g, 0)
            grid(w, f1, 0)
            for o, z in ((g, 3.36), (f1, 8.92)):
                w.trim(ring_of(o), architrave(.32, .10), RED)
                w.prism([(o["x"] - .15, z - .04), (o["x"] + .15, z - .04), (o["x"] + .22, z + .66), (o["x"] - .22, z + .66)], -.26, .02, TRIM)
            imposts(w, (c - 1.02, c + 1.02), 8.15, .46, 0, .36, .22)
            rail(w, [(c - .74, -.12), (c + .74, -.12)], 5.48, .57, TRIM, .24, 9, .10, piers=False)
            corner(w, mid + s * (mid - .66), 1.24)
            rustic(w, *sorted((mid + s * (mid - 1.6), mid + s * mid)), .56, 4.42, RED, .46, .10)
            strips(w, *sorted((mid + s * 11.25, mid + s * (mid - 1.4))), 10.02, .30)
        # ---- the lines
        front = [(0, 0), (mid - 11.15, 0), (mid - 11.15, -.25), (mid - 3.65, -.25), (mid - 3.65, 0), (mid + 3.65, 0), (mid + 3.65, -.25), (mid + 11.15, -.25), (mid + 11.15, 0), (PAV, 0)]
        for x in (mid - 11.15, mid - 3.65, mid + 3.65, mid + 11.15):
            r = x in (mid - 3.65, mid + 11.15)
            for z0, z1 in ((0, A1), (C1, A2P)):
                w.poly([(x, 0 if not r else -.25, z0), (x, -.25 if not r else 0, z0), (x, -.25 if not r else 0, z1), (x, 0 if not r else -.25, z1)], RED, (1, 2))
        return front


def corner(w, x, wd):
    """The great pier at a corner: cream block, brick shaft through two floors, leafy head; a shorter one on the fourth floor."""
    w.box((x - wd / 2 - .10, -.30, F1), (x + wd / 2 + .10, .02, 6.35), RED, .025, ("+y",))
    for g, z0, z1 in ((.18, 6.35, 6.55), (.10, 6.55, 6.95), (.16, 6.95, 7.10), (.04, 7.10, 7.30)):
        w.box((x - wd / 2 - g, -.22 - g, z0), (x + wd / 2 + g, .02, z1), TRIM, .03, ("+y",))
    pier(w, x, wd, 7.30, A1, .20, 1.06, 0)
    pier(w, x, wd - .04, C1, A2P, .14, .76, .30, sunk=True)


def porch(w, x, g):
    """The gabled porch before the middle door."""
    if w.far:
        return
    y, a = -1.35, 2.05
    for s in (-1, 1):
        rustic(w, *sorted((x + s * 1.28, x + s * a)), .16, 3.9, RED, .46, .02, y)
        w.box((x + (1.28 if s > 0 else -a), y, .1), (x + (a if s > 0 else -1.28), 0, 4.0), RED, .02, ("+y",))
    arch = op(x, 2.3, .16, 2.55, 1.15)
    w.wall(x - a, x + a, 2.7, 4.3, [op(x, 2.3, 2.71, .0, 1.15)], RED, .5, TRIM, y=y)
    w.poly([(x - a, 0, 4.3), (x - a, y, 4.3), (x - a, y, 2.7), (x - a, 0, 2.7)], RED, (1, 2))
    w.poly([(x + a, y, 4.3), (x + a, 0, 4.3), (x + a, 0, 2.7), (x + a, y, 2.7)], RED, (1, 2))
    w.poly([(x - 1.28, y + .5, 3.9), (x - 1.28, 0, 3.9), (x + 1.28, 0, 3.9), (x + 1.28, y + .5, 3.9)], LIMEWALL, (0, 1))
    w.trim(op(x, 2.3, 2.71, 0, 1.15), architrave(.26, .12), TRIM, y=y)
    w.prism([(x - .16, 3.80), (x + .16, 3.80), (x + .25, 4.50), (x - .25, 4.50)], y - .26, y + .02, TRIM)
    imposts(w, (x - 1.62, x + 1.62), 2.71, .74, y, .30, .16)
    w.sweep([(x - a, 0), (x - a, y), (x + a, y), (x + a, 0)], band(4.3, .30, .24), TRIM)
    w.prism([(x - a, 4.60), (x + a, 4.60), (x, 5.95)], y, 0, RED)
    from kit_landmark_parts import bar
    for s in (-1, 1):
        for t, q, o in ((.05, .06, .16), (.18, .08, .30)):
            p0, p1 = (x + s * (a + .22), 4.52 + t), (x, 5.98 + t)
            bar(w, *((p0, p1) if s < 0 else (p1, p0)), q, y - o, 0, TRIM)
    w.trim(op(x, .62, 5.04, 0, .31), [(0, 0), (0, .08), (.12, .08), (.12, 0)], TRIM, y=y)
    w.box((x - .18, y - .12, 6.10), (x + .18, y + .3, 6.55), TRIM, .02)
    w.put(urn(.75), x, y + .08, 6.55)
    w.put(make("doors_230x255", lambda b: teak_doors(b, 2.3, 2.55)), x, .42, .16, group="door")
    grid(w, op(x, 2.3, 2.71, .02, 1.15), 0, .36, .32)
    for i in range(2):
        w.box((x - 1.9 - .3 * (1 - i), y - .72 + .36 * i, 0), (x + 1.9 + .3 * (1 - i), y + .4, .08 * (i + 1)), STONE, .015, ("-z",))


def pavilion_west(w):
    """The outer side of the west pavilion, free for 9.1 m before the corner block: three carved twin arches over three arched windows (photo g6)."""
    m = w.flip
    at = [m(d) for d in (2.92, 5.52, 8.10)]
    g = [op(at[0] * .5 + at[1] * .5, 3.0, .16, 2.35, 1.5), op(at[2], 1.5, .9, 1.7, .75)]
    f1 = [op(x, 1.5, 5.66, 3.19, .75) for x in at]
    f2 = [twin(w, x, 11.5, 14.10, 1.95) for x in at]
    lo, hi = sorted((m(0), m(9.6)))
    for (z0, z1), ops in zip(((0, STRING), (STRING, 10.7), (10.7, A1 + .02)), (g, f1, f2)):
        w.wall(lo, hi, z0, z1, sorted(ops, key=lambda o: o["x"]), RED, .6, RED)
    ground_arch(w, g[0], 0, door=True)
    grid(w, g[1], 0)
    for o in g[1:] + f1:
        w.trim(ring_of(o), architrave(.30, .10), RED)
        t = o["z"] + o["h"] + o["rise"]
        w.prism([(o["x"] - .13, t - .02), (o["x"] + .13, t - .02), (o["x"] + .20, t + .62), (o["x"] - .20, t + .62)], -.24, .02, TRIM)
    for o in f1:
        sash(w, op(o["x"], 1.5, 6.40, 2.43), 0, .4, .40, 3)
        w.put(arch_louvre(1.5), o["x"], .30, o["z"] + o["h"])
        rail(w, [(o["x"] - .75, .10), (o["x"] + .75, .10)], 5.66, .76, TRIM, .25, 9, .11, piers=False)
        w.box((o["x"] - .75, .24, 5.66), (o["x"] + .75, .42, 6.42), RED, 0, ("+y",))
    imposts(w, [m(d) for d in (1.75, 4.22, 6.81, 9.2)], 8.85, .52, 0, .30, .16)
    corner(w, m(.66), 1.24)
    rustic(w, *sorted((m(.02), m(2.1))), .56, 4.42, RED, .46, .08)
    strips(w, *sorted((m(1.5), m(9.1))), 10.02, .30)
    strips(w, *sorted((m(.1), m(9.1))), 4.48, .28)
    pavilion_upper(w, m)


def pavilion_outer(w, L=DEEP):
    """The long outer side in a side frame whose left end is the front corner (mirrored by the caller through w.flip)."""
    m = w.flip
    y = 0.0
    g = [op(m(3.85), 3.0, .16, 2.35, 1.5), op(m(7.6), 1.7, .9, 1.6, .85)] + [op(m(d), 1.5, .9, 1.9, .75) for d in (11.75, 15.05, 18.35)]
    f1 = [twin(w, m(3.55), 6.05, 8.35, 2.3), twin(w, m(6.85), 6.05, 8.35, 2.3)] + [op(m(d), 1.6, 6.05, 2.75, .8) for d in (11.65, 15.05, 18.4)]
    f2 = [twin(w, m(3.55), 11.5, 13.95, 2.3), twin(w, m(6.85), 11.5, 13.95, 2.3)] + [op(m(d), 1.6, 11.5, 2.4, .8) for d in (11.65, 15.05, 18.4)]
    for (z0, z1), ops in zip(((0, STRING), (STRING, 10.7), (10.7, A1 + .02)), (g, f1, f2)):
        w.wall(0, L, z0, z1, sorted(ops, key=lambda o: o["x"]), RED, .6, RED)
    ground_arch(w, g[0], 0, door=True)
    for o in g[1:]:
        grid(w, o, 0)
        w.trim(ring_of(o), architrave(.34, .10), RED)
        t = o["z"] + o["h"] + o["rise"]
        w.prism([(o["x"] - .15, t - .04), (o["x"] + .15, t - .04), (o["x"] + .22, t + .62), (o["x"] - .22, t + .62)], -.24, .02, TRIM)
    for o in f1[2:] + f2[2:]:
        shutters(w, op(o["x"], o["w"], o["z"], o["h"] - .02), 0, .4)
        half = op(o["x"], o["w"], o["z"] + o["h"], .02, o["rise"])
        grid(w, half, 0, .22, .27)
        w.trim(ring_of(o), architrave(.34, .11), RED)
        t = o["z"] + o["h"] + o["rise"]
        if o in f2:
            w.prism([(o["x"] - .13, t + .02), (o["x"] + .13, t + .02), (o["x"] + .19, t + .74), (o["x"] - .19, t + .74)], -.22, .02, TRIM)
        w.box((o["x"] - .98, -.22, o["z"] - .18), (o["x"] + .98, .02, o["z"]), RED, .02, ("+y",))
    corner(w, m(.66), 1.24)
    for d in (5.2, 8.55):
        pier(w, m(d), .36, 12.6, A1 - .5, .10, .42, .2)
        pier(w, m(d), .36, 6.05, 9.7, .10, .42, .2)
    for d in (9.75, 13.35, 16.72, 20.25):
        pier(w, m(d), .86, 7.30, A1, .20, .98, 0)
        w.box((m(d) - .55, -.28, F1), (m(d) + .55, .02, 6.35), RED, .025, ("+y",))
        for q, z0, z1 in ((.14, 6.35, 6.55), (.07, 6.55, 6.95), (.12, 6.95, 7.10), (.03, 7.10, 7.30)):
            w.box((m(d) - .43 - q, -.22 - q, z0), (m(d) + .43 + q, .02, z1), TRIM, .03, ("+y",))
    for a, b in ((.02, 2.1), (5.65, 6.5), (8.7, 10.7), (12.8, 14.0), (16.1, 17.3), (19.4, 20.98)):
        rustic(w, *sorted((m(a), m(b))), .56, 4.42, RED, .46, .08)
    strips(w, *sorted((m(1.5), m(9.2))), 10.02, .30)
    strips(w, *sorted((m(.1), m(20.9))), 4.48, .28)
    pavilion_upper(w, m)
    for d in (1.5, 5.2, 9.75, 13.35, 16.72, 20.25):                # the wall lights go round the corner into the side street
        w.light("graze", m(d), -1.4, .15, 2300, 2700, (0, .13, 1), 38, 22, "graze")


def pavilion_upper(w, m):
    """The fourth floor over an outer side: five arched windows."""
    ops = sorted([op(m(d), .92, 18.15, 1.68, .46) for d in (2.35, 3.68, 5.01, 6.34, 7.67)], key=lambda o: o["x"])
    lo, hi = sorted((m(0), m(UPPER)))
    w.wall(lo, hi, C1 - .05, A2P + .02, ops, RED, .5, RED)
    for o in ops:
        shutters(w, o, 0)
        w.trim(ring_of(o), architrave(.20, .08), RED)
        w.prism([(o["x"] - .11, 20.42), (o["x"] + .11, 20.42), (o["x"] + .16, 21.02), (o["x"] - .16, 21.02)], -.16, .02, TRIM)
    for i in range(6):
        w.put(flatcap(.30, .30, .10), m(1.68 + i * 1.33), 0, 19.56)
    pier(w, m(UPPER - .66), 1.2, C1, A2P, .14, .76, .30, sunk=True)


def pavilion_inner(w, L):
    """The short side that stands out before the wing, and the fourth floor over the wing's roof. The corner is at m(0)."""
    m = w.flip
    c = m(3.35)
    g, f1, f2 = op(c, 1.9, .9, 1.6, .95), op(c, 1.8, 6.05, 2.35, .9), twin(w, c, 11.5, 13.95, 2.2)
    lo, hi = sorted((m(0), m(L)))
    for (z0, z1), o in zip(((0, STRING), (STRING, 10.7), (10.7, A1 + .02)), (g, f1, f2)):
        w.wall(lo, hi, z0, z1, [o], RED, .6, RED)
    for o in (g, f1):
        grid(w, o, 0)
        t = o["z"] + o["h"] + o["rise"]
        w.trim(ring_of(o), architrave(.34, .10), RED)
        w.prism([(o["x"] - .15, t - .04), (o["x"] + .15, t - .04), (o["x"] + .22, t + .66), (o["x"] - .22, t + .66)], -.26, .02, TRIM)
    corner(w, m(.66), 1.24)
    rustic(w, *sorted((m(0.02), m(2.1))), .56, 4.42, RED, .46, .10)
    strips(w, *sorted((m(1.5), m(L - .1))), 10.02, .30)
    lo, hi = sorted((m(0), m(UPPER)))
    w.wall(lo, hi, C1 - .05, A2P + .02, hooded(w, m(4.95), 0, True), RED, .5, RED)
    for d in (.62, UPPER - .62):
        pier(w, m(d), 1.2, C1, A2P, .14, .76, .30, sunk=True)


def pavilion(w, x0, outer_right):
    """One end pavilion. outer_right: its free side looks east."""
    front = pavilion_front(w, x0)
    mid = PAV / 2
    inner = WY - PY
    for right in (False, True):
        out = right == outer_right
        L = DEEP if out else inner
        length = DEEP if out else UPPER
        with side_frame(w, x0 + (PAV if right else 0), PY, right, length):
            w.flip = (lambda d: d) if right else (lambda d, q=length: q - d)
            if out and not right:
                pavilion_west(w)
            else:
                (pavilion_outer if out else pavilion_inner)(w, L)
    with w.at(x0, PY):
        for i in range(8):
            w.light("graze", 1.6 + i * (PAV - 3.2) / 7, -1.5, .15, 2300, 2700, (0, .13, 1), 38, 22, "graze")
        lines = [(x, y) for x, y in front]
        left, right = (DEEP, inner) if not outer_right else (inner, DEEP)
        path = [(0, left)] + lines + [(PAV, right)]
        base(w, path)
        string(w, path)
        w.sweep(path, [(0, 10.42), (.10, 10.50), (.18, 10.52), (.18, 10.64), (.08, 10.70), (.08, 10.84), (0, 10.88)], RED)
        w.sweep(path, [(0, 11.28), (.12, 11.32), (.12, 11.44), (.0, 11.50)], RED)
        entablature(w, path)
        top = [(0, UPPER)] + lines + [(PAV, UPPER)]
        w.poly([(-.3, left, C1 + .005), (-.3, -.4, C1 + .005), (PAV + .3, -.4, C1 + .005), (PAV + .3, right, C1 + .005)], ROOF, (0, 1))
        upper_entablature(w, top, A2P, C2P)
        ring = [(.35, UPPER - .35), (.35, .35), (PAV - .35, .35), (PAV - .35, UPPER - .35)]
        z, h = C2P + .02, 1.34
        parapet(w, ring, z, h)
        for a, b in ((1.4, mid - 10.6), (mid - 4.2 + .7, mid - 2.5), (mid + 2.5, mid + 3.6), (mid + 10.6, PAV - 1.4)):
            if b > a:
                niches(w, a, b, .35, z)
        for s in (-1, 1):
            mk.halfround(w, mid + s * 7.4, z + 1.22, .22)
            for d in (4.85, 9.95):
                mk.shell(w, mid + s * d, z + h + .02, .32, .46, h - .1)
        dormer(w, mid, z, .16)
        with w.at(0, 0):
            for x, who in ((.95, "scholar"), (PAV - .95, "boatwoman")):
                post(w, x, .45, z + .2, h + .10, 1.0, ("figure", who, 2.45))
            for x, who in ((.95, "weaver"), (PAV - .95, "mason")):
                post(w, x, UPPER - 1.0, z + .2, h + .10, 1.0, ("figure", who, 2.45))
        for right in (False, True):                                # the half-round gable over each side
            with side_frame(w, PAV if right else 0, 0, right, UPPER):
                mk.halfround(w, UPPER / 2, z + 1.22, .22)
        # back of the fourth floor
        with w.at(PAV, UPPER, 0, 180):
            ops = [op(2.6 + i * (PAV - 5.2) / 7, 1.0, 18.3, 2.0) for i in range(8)]
            w.wall(0, PAV, C1 - .05, A2P + .02, ops, RED, .4, TRIM)
            for o in ops:
                shutters(w, o, 0)
                w.trim(o, architrave(.16, .06), TRIM)
            upper_entablature(w, [(0, 0), (PAV, 0)], A2P, C2P, False)
            parapet(w, [(0, .35), (PAV, .35)], z, h)
        w.poly([(.5, .5, z + .1), (PAV - .5, .5, z + .1), (PAV - .5, UPPER - .5, z + .1), (.5, UPPER - .5, z + .1)], mk.LEAD, (0, 1))
        ring, top_z = mk.slate(w, .95, PAV - .95, .95, UPPER - .95, z + .12, [(2.45, 5.35)])
        mk.crown(w, ring, top_z)
        # parapet with urns behind the fourth floor, on the free side
        back = [(PAV, UPPER), (PAV, DEEP)] if outer_right else [(0, DEEP), (0, UPPER)]
        if outer_right:                                            # on the west the corner block joins here
            wing_parapet(w, back, [2.6, 5.6, 8.6], ends=False)


def niches(w, x0, x1, y, z):
    def niche(b):
        pts = [(-.13, 0), (.13, 0)] + [(.13 * math.cos(PI * i / 8), .30 + .13 * math.sin(PI * i / 8)) for i in range(9)]
        b.prism([(x * 1.5, zz * 1.14 - .03) for x, zz in pts], -.04, .01, RED, [pts])
        b.poly([(x, .004 - .012, zz) for x, zz in pts], CARD)
    n = max(1, round((x1 - x0) / .62))
    for i in range(n):
        w.put(make("niche", niche), lerp(x0, x1, (i + .5) / n), y, z + .36)


def red_gable(w, x0, x1, z, rise, y, depth):
    """The gable of a roof window: a red field inside slim cream mouldings under a red coping (photos g6 and m1)."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    w.prism([(x0, z), (x1, z), (mid, z + rise)], y, y + depth, RED, back=True)
    c = math.cos(math.atan2(rise, half))
    for t0, t1, a, back, mat in ((-.20, -.10, .10, .1, TRIM), (0, .11, .22, .3, TRIM), (.11, .24, .30, depth, RED)):
        q = (t0 + t1) / 2 / c
        for e in (-1, 1):
            p0, p1 = (mid + e * (half + .22), z - .22 * rise / half + q), (mid, z + rise + q)
            p0, p1 = (p0, p1) if e < 0 else (p1, p0)
            mk.bar(w, p0, p1, (t1 - t0) / 2, y - a, y + back, mat)


def dormer(w, x, z, y, k=1.0, high=2.72):
    """The red gable in the middle of a pavilion's roof: blind arch, two leafy piers, scrolls at its sides, a real gable. k narrows it for the corner block."""
    top, r, mid, half = z + high, .62 if k == 1 else .52, z + high - 1.10, 2.05 * k
    w.box((x - half, y, z), (x + half, y + 3.2, top), RED, .02)
    arch = [(x - r, z + .62), (x + r, z + .62)] + [(x + r * math.cos(PI * i / 16), mid + r * math.sin(PI * i / 16)) for i in range(17)]
    w.poly([(a, y - .006, b) for a, b in arch], RED)
    w.trim(op(x, r * 2, mid, 0, r), architrave(.24 if k == 1 else .17, .16), TRIM, y=y)
    for s in (-1, 1):
        at = x + s * (r + .24 * k)
        w.box((at - .20 * k, y - .20, mid - .18), (at + .20 * k, y + .02, mid + .02), TRIM, .015, ("+y",))
        pier(w, x + s * 1.62 * k, .72 * k, z + .1, top - .05, .16, .62, .2, y=y)

        def side(b):                                               # the S-scroll that leans on the pier
            b.tube([(0, 0, 1.55), (.20, 0, 1.45), (.30, 0, 1.15), (.26, 0, .85), (.42, 0, .55), (.66, 0, .40)] + [(.62 + p, 0, .22 + q) for p, q in mk.spiral(0, 0, .20, .04, 1.2, -1.3, 14)], [.11] * 6 + [lerp(.11, .05, i / 14) for i in range(15)], TRIM, 8)
            b.tube([(.06 + p, 0, 1.52 + q) for p, q in mk.spiral(0, 0, .15, .04, -1.0, 1.2, 12)], .06, TRIM, 7)
        if s > 0:
            w.put(make("dormer_scroll_e", side), x + half + .05, y + .12, z + .12)
        else:
            w.put(make("dormer_scroll_w", lambda b: _mirror(b, side)), x - half - .05, y + .12, z + .12)
    red_gable(w, x - half - .2, x + half + .2, top + .16, 1.02 * k, y, 3.4)
    w.sweep([(x - half, y + 3.2), (x - half, y), (x + half, y), (x + half, y + 3.2)], band(top - .06, .20, .24), TRIM)
    n = int(half * 1.9 / .245)
    for i in range(n):
        a = x - half + .15 + i * .245
        w.box((a, y - .14, top + .12), (a + .10, y + .0, top + .24), RED, 0, ("+y",))


def _mirror(b, fn):
    with b.at(scale=(-1, 1, 1)):
        fn(b)


# ------------------------------------------------------------ wings
def wing_bay(w, x, floors=True, door=False):
    """One arcade bay, 3.7 wide, in the plane of its wall."""
    g = op(x, 2.4, .16 if door else 1.0, 2.74 if door else 1.9, .88)
    f1 = op(x, 2.06, F1 + .04, 3.28, 1.03)
    f2 = op(x, 2.06, F2, 2.81, 1.03)
    if not w.far:
        if door:
            w.put(make("doors_240x274", lambda b: teak_doors(b, 2.4, 2.74)), x, .42, .16, group="door")
            grid(w, op(x, 2.4, 2.9, .02, .88), 0, .36, .30)
        else:
            grid(w, g, 0, .34, .30)
        w.trim(ring_of(g), architrave(.44, .09), RED)
        w.prism([(x - .20, 3.74), (x + .20, 3.74), (x + .33, 4.44), (x - .33, 4.44)], -.20, .02, TRIM)
        w.trim(ring_of(f1), architrave(.36, .10), RED)
        low = op(x, 2.06, F1 + .98, f1["z"] + f1["h"] - F1 - .98, 1.03)
        grid(w, low, 0, .30, .26)
        rail(w, [(x - 1.03, .10), (x + 1.03, .10)], F1 + .04, .92, TRIM, .29, 9, .13, piers=False)
        w.box((x - 1.03, .24, F1 + .04), (x + 1.03, .34, F1 + .98), RED, 0, ("+y",))
        imposts(w, (x - 1.22, x + 1.22), f1["z"] + f1["h"], .36, 0, .26, .14)
        for s in (-1, 1):
            w.put(carved.panel(.78, .34), x + s * .74, 0, 10.36)
        w.put(mk.boss(.17), x, 0, 10.53)
        w.box((x - 1.30, -.20, F2 - .16), (x + 1.30, .02, F2), RED, .025, ("+y",))
        w.trim(ring_of(f2), architrave(.17, .06), RED)
        w.trim(ring_of(f2), architrave(.14, .11), RED, grow=.18)
        w.prism([(x - .15, 15.16), (x + .15, 15.16), (x + .22, A1), (x - .22, A1)], -.20, .02, TRIM)
        w.put(scroll_rail(2.06, .92), x, .16, F2 + .01)
        w.put(arch_louvre(2.06), x, .46, f2["z"] + f2["h"])
        for s in (-1, 1):
            w.put(flatcap(.34, .48, .12), x + s * 1.215, 0, f2["z"] + f2["h"] - .48)
            w.put(flatcap(.60, .48, .08), x + s * 1.032, .32, f2["z"] + f2["h"] - .48, -90 * s)
    return g, f1, f2


def arch_louvre(wd):
    """White louvred fan with the scalloped wooden valance under it."""
    def near(b):
        fan_louvre(b, wd)
        k, a = 13, wd / 2
        b.box((-a, -.07, -.10), (a, .05, -.02), WOOD, .008)
        for i in range(k):
            x0, x1 = lerp(-a, a, i / k), lerp(-a, a, (i + 1) / k)
            m = (x0 + x1) / 2
            b.prism([(x0 + .004, -.24), (m - .03, -.33), (m, -.36), (m + .03, -.33), (x1 - .004, -.24), (x1 - .004, -.10), (x0 + .004, -.10)], -.035, -.012, WOOD, back=True)
    return make(f"archlouvre_{int(wd * 100)}", near)


def veranda(w, x0, x1, y0, y1, z0, z1, doors, lamps=True, lit=.5):
    w.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], FLOOR, (0, 1))
    w.poly([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], LIMEWALL, (0, 1))
    w.wall(x0, x1, z0, z1, doors, LIMEWALL, .22, y=y1)
    w.poly([(x0 + .01, y0, z0), (x0 + .01, y1, z0), (x0 + .01, y1, z1), (x0 + .01, y0, z1)], LIMEWALL, (1, 2))
    w.poly([(x1 - .01, y1, z0), (x1 - .01, y0, z0), (x1 - .01, y0, z1), (x1 - .01, y1, z1)], LIMEWALL, (1, 2))
    for i, o in enumerate(doors):
        hang_plain(w, o, y1 + .22, lit, style="louvre", leaves=leaves(w), bars=2, wood=WOOD, paint="renew_shutter_leaf")
        if lamps and i % 2 == 0 and not w.far:
            ceiling_lamp(w, o["x"], (y0 + y1) / 2, z1, .7)


def wing_block(w, L, n, ends, doors=()):
    """n bays in one plane. ends: which ends carry a second pilaster."""
    s = L / n
    mids = [(i + .5) * s for i in range(n)]
    rows = [wing_bay(w, x, door=i in doors) for i, x in enumerate(mids)]
    for k, (z0, z1) in enumerate(((0, STRING), (STRING, 10.9), (10.9, A1 + .02))):
        w.wall(0, L, z0, z1, [r[k] for r in rows], RED, .74 if k == 2 else .55, RED)
    veranda(w, 0, L, .74, 3.1, F2 - .02, 15.75, [op(x, 1.35, F2 - .02, 2.75) for x in mids])
    for i in range(n + 1):
        end = i in (0, n)
        x, wd = min(max(i * s, .31), L - .31), .60 if end else .86
        rustic(w, max(0, i * s - .60), min(L, i * s + .60), .56, 2.9, RED, .46, .08)
        w.box((x - wd / 2 - .13, -.34, F1), (x + wd / 2 + .13, .02, 6.35), RED, .025, ("+y",))
        for q, z0, z1 in ((.13, 6.35, 6.55), (.06, 6.55, 6.95), (.11, 6.95, 7.10), (.03, 7.10, 7.30)):
            w.box((x - wd / 2 - q, -.24 - q, z0), (x + wd / 2 + q, .02, z1), TRIM, .03, ("+y",))
        pier(w, x, wd, 7.30, A1, .22, 1.02, 0)
        w.light("graze", x, -1.5, .15, 1700, 2700, (0, .15, 1), 36, 20, "graze")
    strips(w, .1, L - .1, 4.52, .28)


def wing_parapet(w, path, posts, ends=True, skip=()):
    """Red parapet with rows of pierced rounds between cream-topped blocks with urns. posts: distances along a straight path."""
    (ax, ay), (bx, by) = path
    L, yaw = math.dist(*path), math.degrees(math.atan2(by - ay, bx - ax))
    z = C1 + .02
    with w.at(ax, ay, 0, yaw):
        w.sweep([(0, .28), (L, .28)], [(0, z), (.12, z), (.12, z + .22), (0, z + .28), (0, z + .34)], RED)
        w.sweep([(0, .28), (L, .28)], [(0, z + 1.18), (.10, z + 1.22), (.10, z + 1.34), (.05, z + 1.38), (-.37, z + 1.38), (-.42, z + 1.34), (-.42, z + 1.22), (-.32, z + 1.18)], TRIM)
        w.poly([(L, .60, z), (0, .60, z), (0, .60, z + .34), (L, .60, z + .34)], RED)
        marks = [0.0] + [p for p in posts] + [L]
        for a, b in zip(marks, marks[1:]):
            a, b = a + (.42 if a else 0), b - (.42 if b < L else 0)
            if b - a > .3 and not any(s0 <= (a + b) / 2 <= s1 for s0, s1 in skip):
                w.put(pierced_red(), (a + b) / 2, .28, z + .34, scale=((b - a) / 2.8, 1, 1))
        for p in posts:
            if not any(s0 < p < s1 for s0, s1 in skip):
                w.box((p - .42, .10, z), (p + .42, .78, z + 1.30), RED, .02)
                w.box((p - .54, -.02, z + 1.30), (p + .54, .90, z + 1.46), TRIM, .025)
                w.box((p - .44, .06, z + 1.46), (p + .44, .82, z + 1.74), TRIM, .03)
                w.put(urn(1.15), p, .44, z + 1.74)


def pierced_red():
    """2.8 of brick parapet with a row of large trefoil holes."""
    def near(b):
        r = lambda t: .150 + .034 * math.cos(3 * (t - PI / 2))
        holes = [[(-1.4 + (i + .5) * .56 + r(t) * math.cos(t), .42 + r(t) * math.sin(t)) for t in [2 * PI * k / 20 for k in range(20)]] for i in range(5)]
        b.prism([(-1.4, 0), (1.4, 0), (1.4, .84), (-1.4, .84)], 0, .32, RED, holes, back=True)
    return make("parapet_pierced", near)


def _round(b):
    """A plain carved round: no date, no emblem."""
    mk._boss(b, .64)
    carved.rosette(b, 0, 0, .40, TRIM, .12, 8)


def group(w, x, who):
    """The block in the middle of a range with a carved round and three figures: one stands, two sit."""
    z, a = C1 + .02, 2.35
    w.box((x - a, .02, z), (x + a, 1.6, z + 2.34), RED, .025)
    w.sweep([(x - a, 1.6), (x - a, .02), (x + a, .02), (x + a, 1.6)], band(z + 2.12, .36, .24), TRIM)
    w.box((x - a - .1, -.1, z + 2.46), (x + a + .1, 1.7, z + 2.60), RED, .02)
    w.trim(op(x, 1.24, z + 1.12, 0, .62), architrave(.13, .12), TRIM, y=.02)
    w.put(make("group_round", _round), x, .02, z + 1.12)
    for s in (-1, 1):
        w.put(carved.panel(1.15, 1.35), x + s * 1.50, .02, z + .42)

        def scroll(b):
            pts = [(0, 1.55), (.35, 1.40), (.62, 1.02), (.95, .72), (1.55, .58), (1.75, .40), (1.75, 0), (0, 0)]
            b.prism(pts[::-1], 0, .34, RED, back=True)
            b.tube([(p, .10, q + .03) for p, q in pts[:6]] + [(1.52 + p, .10, .34 + q) for p, q in mk.spiral(0, 0, .22, .05, .3, -1.3, 12)], .085, TRIM, 7)
        w.put(make("group_scroll_e" if s > 0 else "group_scroll_w", scroll if s > 0 else (lambda b, f=scroll: _mirror(b, f))), x + s * a, .20, z)
    top = z + 2.60
    w.box((x - 1.85, .15, top), (x + 1.85, 1.45, top + .22), TRIM, .03)
    w.box((x - .62, .30, top + .22), (x + .62, 1.4, top + .50), TRIM, .03)
    statue(w, who[0], 2.5, x, .85, top + .50)
    statue(w, "sheaf", 2.35, x - 1.15, .85, top + .22)
    statue(w, "wheel", 2.35, x + 1.12, .85, top + .22)


def wing(w, x0, who):
    n = 17
    s = WING / n
    a, b = 7 * s, 10 * s
    out = 1.2
    with w.at(x0, WY):
        w.section(f"wing{'w' if x0 < 111 else 'e'}1")
        wing_block(w, a, 7, 0, (3,))
        w.section(f"wing{'w' if x0 < 111 else 'e'}2")
        with w.at(a, -out):
            wing_block(w, b - a, 3, 2, (1,))
        for x, right in ((a, False), (b, True)):
            with side_frame(w, x, -out, right, out):
                w.wall(0, out, 0, A1 + .02, [], RED)
        w.section(f"wing{'w' if x0 < 111 else 'e'}3")
        with w.at(b, 0):
            wing_block(w, WING - b, 7, 0, (3,))
        path = [(0, 0), (a, 0), (a, -out), (b, -out), (b, 0), (WING, 0)]
        base(w, path, [(x - 1.24, x + 1.24) for x in (3.5 * s, 8.5 * s, 13.5 * s)])
        for x, y in ((3.5 * s, 0), (8.5 * s, -out), (13.5 * s, 0)):
            w.box((x - 1.5, y - .42, 0), (x + 1.5, y + .5, .15), STONE, .015, ("-z",))
        string(w, path)
        w.sweep(path, [(0, 10.86), (.08, 10.90), (.16, 10.92), (.16, 11.02), (0, 11.08)], RED)
        entablature(w, path)
        w.section(f"wing{'w' if x0 < 111 else 'e'}top")
        for x, name in ((3.5 * s, who[0]), (13.5 * s, who[1])):
            group(w, x, (name,))
        clear = [(3.5 * s - 4.05, 3.5 * s + 4.05)]
        for q in (0, b):
            wing_parapet(w, [(q, 0), (q + a, 0)], [s * i for i in range(1, 7)], skip=clear)
        gable_block(w, a, b, -out)


def gable_block(w, a, b, y):
    """The gable over the three middle bays of a wing, its short roof, the figure and the lions."""
    x, z, rise = (a + b) / 2, C1 + .02, 2.75
    mk.gable(w, a, b, z, rise, y, .72, 5.2)
    w.trim(op(x, 1.24, z + 1.16, 0, .62), architrave(.13, .12), TRIM, y=y)
    w.put(make("group_round", _round), x, y, z + 1.16)
    for s in (-1, 1):                                              # slate over the slopes
        p, q = (x + s * ((b - a) / 2 + .75), z + .04), (x, z + rise + .72)
        lo, hi = y - .3, y + 5.2
        pts = [(p[0], lo, p[1]), (p[0], hi, p[1]), (q[0], hi, q[1]), (q[0], lo, q[1])]
        v = math.dist(p, q)
        w.add(pts if s > 0 else pts[::-1], [(0, 1, 2, 3)], mk.SLATE, [[(lo, 0), (hi, 0), (hi, v), (lo, v)] if s > 0 else [(lo, v), (hi, v), (hi, 0), (lo, 0)]])
    w.box((x - .62, y - .45, z + rise - .1), (x + .62, y + .85, z + rise + 1.15), RED, .025)
    w.box((x - .72, y - .55, z + rise + 1.15), (x + .72, y + .95, z + rise + 1.30), TRIM, .025)
    statue(w, "guide" if x < 0 else "weaver", 2.2, x, y + .2, z + rise + 1.30)
    for s in (-1, 1):
        c = x + s * ((b - a) / 2 - .55)
        w.box((c - .95, y - .35, z), (c + .95, y + .75, z + .95), RED, .025)
        w.box((c - 1.02, y - .42, z + .95), (c + 1.02, y + .82, z + 1.10), TRIM, .025)
        w.put(mk.lion(s), c, y + .2, z + 1.10, group="figure")


# ------------------------------------------------------------ the centre
def loggia(w, xs, y=0.0):
    """Small columns on carved brackets under their own cornice, against the first floor. xs: places of the columns."""
    if w.far:
        return
    a, b, out = xs[0] - .38, xs[-1] + .38, .66
    w.box((a, y - out - .06, 6.86), (b, y + .02, 7.10), TRIM, .03, ("+y",))
    w.box((a - .06, y - out - .14, 7.10), (b + .06, y + .02, 7.20), TRIM, .025, ("+y",))
    for x in xs:
        w.put(mk.bigbracket(.40, 1.02, .66), x, y, 5.82)
        w.box((x - .24, y - out - .02, 7.20), (x + .24, y - out + .46, 7.34), TRIM, .02)
        w.put(column(.38, 2.96, "corinth", 0, TRIM), x, y - out + .22, 7.34)
    for p, q in zip(xs, xs[1:]):
        w.put(mk.boss(.13), (p + q) / 2, y, 6.42)
    path = [(a + .14, y), (a + .14, y - out), (b - .14, y - out), (b - .14, y)]
    w.sweep(path, [(0, 10.30), (.05, 10.30), (.05, 10.52), (.10, 10.56), (.10, 10.62), (.02, 10.64), (.02, 10.76)], TRIM)
    dentils(w, path, 10.72, .08, .08, .08, .16, TRIM, .02)
    w.sweep(path, cornice(10.76, .26, .30), TRIM)
    w.poly([(a + .14, y, 10.30), (b - .14, y, 10.30), (b - .14, y - out, 10.30), (a + .14, y - out, 10.30)], TRIM, (0, 1))
    w.poly([(a - .1, y - out - .2, 11.03), (b + .1, y - out - .2, 11.03), (b + .1, y, 11.03), (a - .1, y, 11.03)], TRIM, (0, 1))
    bal = make("loose_baluster", lambda m: m.lathe([(.10, 0), (.10, .10), (.06, .14), (.075, .20), (.13, .40), (.135, .50), (.09, .68), (.055, .86), (.06, .92), (.10, .96), (.11, 1.10), (.11, 1.18)], TRIM, 14))
    for x in xs:
        w.put(bal, x, y - .16, 11.06)
    w.box((a - .1, y - .34, 12.22), (b + .1, y + .02, 12.34), TRIM, .025, ("+y",))
    w.box((a, y - .26, 12.10), (b, y + .02, 12.22), TRIM, .02, ("+y",))


def centre_end(w, L, m, cols, wins, arch, doors=False):
    """An end bay of the centre block (front) or one of its return walls. m: distance from the corner -> x of the frame."""
    lo, hi = sorted((m(0), m(L)))
    g = op(m(arch[0]), arch[1], .35 if not doors else .16, 1.95 if not doors else 2.14, arch[1] / 2 * 1.12)
    f1 = sorted([op(m((p + q) / 2), .95, 7.42, 2.62) for p, q in zip(cols, cols[1:])], key=lambda o: o["x"])
    f2 = sorted([op(m(d), 1.0, 12.36, 2.12, .5) for d in wins], key=lambda o: o["x"])
    for (z0, z1), ops in zip(((0, STRING), (STRING, 10.9), (10.9, A1 + .02)), ([g], f1, f2)):
        w.wall(lo, hi, z0, z1, ops, RED, .55, RED)
    ground_arch(w, g, 0, door=doors)
    for o in f1:
        sash(w, o, 0, .6, bars=4)
    for o in f2:
        sash(w, o, 0, .5)
        w.trim(ring_of(o), architrave(.30, .10), RED)
        w.prism([(o["x"] - .13, 15.02), (o["x"] + .13, 15.02), (o["x"] + .19, 15.72), (o["x"] - .19, 15.72)], -.24, .02, TRIM)
    gaps = [(p + q) / 2 for p, q in zip(wins, wins[1:])]
    for d in gaps:
        w.put(flatcap(.40, .42, .10), m(d), 0, 14.06)
    for d in (wins[0] - .86, wins[-1] + .86):
        w.put(flatcap(.56, .52, .12), m(d), 0, 13.96)
    loggia(w, sorted(m(c) for c in cols))
    corner_pier(w, m(.56), 1.02)


def corner_pier(w, x, wd):
    w.box((x - wd / 2 - .06, -.26, F1), (x + wd / 2 + .10, .02, 6.35), RED, .025, ("+y",))
    for g, z0, z1 in ((.16, 6.35, 6.58), (.08, 6.58, 7.02), (.14, 7.02, 7.20), (.03, 7.20, 7.42)):
        w.box((x - wd / 2 - g, -.20 - g, z0), (x + wd / 2 + g, .02, z1), TRIM, .03, ("+y",))
    pier(w, x, wd, 7.42, A1, .20, 1.06, 0)


def pairs(w, x0, x1, bays, y=0.0):
    """The fourth floor of the centre: a pair of shuttered windows in each bay, channelled piers between. bays: [(from, to)]."""
    ops = []
    for a, b in bays:
        c = (a + b) / 2
        ops += [op(c + d, .86, 18.1, 1.62, .43) for d in (-.80, .80)]
    w.wall(x0, x1, C1 - .05, A2C + .02, ops, RED, .5, RED, y=y)
    if w.far:
        return
    for o in ops:
        shutters(w, o, y)
        w.trim(ring_of(o), architrave(.22, .09), RED, y=y)
        w.prism([(o["x"] - .12, 20.20), (o["x"] + .12, 20.20), (o["x"] + .17, 20.86), (o["x"] - .17, 20.86)], y - .20, y + .02, TRIM)
        w.box((o["x"] - .56, y - .14, 17.98), (o["x"] + .56, y + .02, 18.10), RED, .015, ("+y",))
    for a, b in bays:
        w.put(flatcap(.40, .34, .10), (a + b) / 2, y, 19.40)


def centre(w, x0):
    W, fl = CENTRE, 7.0
    back = WY - CY
    depth = 10.0
    cols = [W / 2 + (i - 2.5) * 3.9 for i in range(6)]
    with w.at(x0, CY):
        w.section("centre_ends")
        for s in (-1, 1):
            m = (lambda d: d) if s < 0 else (lambda d: W - d)
            centre_end(w, fl, m, [1.42, 3.12, 4.82, 6.52], [2.27, 3.97, 5.67], (3.95, 3.1))
            with side_frame(w, W if s > 0 else 0, 0, s > 0, back):
                q = (lambda d: d) if s > 0 else (lambda d: back - d)
                centre_end(w, back, q, [1.50, 3.20, 4.90], [2.30, 4.10], (3.15, 2.6), True)
        w.section("portico")
        portico(w, fl, W - fl, cols)
        w.section("centre_top")
        y = -1.28
        path = [(0, back), (0, 0), (fl - .05, 0), (fl - .05, y), (W - fl + .05, y), (W - fl + .05, 0), (W, 0), (W, back)]
        low = [(0, back), (0, 0), (fl - .05, 0), (fl - .05, -1.55), (W - fl + .05, -1.55), (W - fl + .05, 0), (W, 0), (W, back)]
        base(w, low, [(W / 2 - 1.62, W / 2 + 1.62)])                # open at the front door
        string(w, low)
        entablature(w, path)
        w.poly([(-.3, -.4, C1 + .005), (W + .3, -.4, C1 + .005), (W + .3, depth, C1 + .005), (-.3, depth, C1 + .005)], ROOF, (0, 1))
        w.poly([(fl, y - .4, C1 + .004), (W - fl, y - .4, C1 + .004), (W - fl, 0, C1 + .004), (fl, 0, C1 + .004)], ROOF, (0, 1))
        # fourth floor
        t = .12
        marks = [4.35 + i * (W - 8.7) / 7 for i in range(8)]
        edges = [.75] + marks + [W - .75]
        pairs(w, 0, W, list(zip(edges, edges[1:])), t)
        for i, x in enumerate(marks):
            rustic(w, x - .52, x + .52, C1 + .02, A2C, RED, .36, .16, t)
            w.box((x - .515, t - .14, C1), (x + .515, t + .02, A2C + .06), RED, 0, ("+y",))
        for a, b in ((0, 1.02), (W - 1.02, W)):
            rustic(w, a, b, C1 + .02, A2C, RED, .36, .16, t)
        for right in (False, True):
            with side_frame(w, W if right else 0, t, right, depth - t):
                L = depth - t
                f = (lambda d: d) if right else (lambda d: L - d)
                ops = sorted([op(f(d), .86, 18.1, 1.62, .43) for d in (1.55, 3.0, 4.45, 6.9, 8.3)], key=lambda o: o["x"])
                w.wall(0, L, C1 - .05, A2C + .02, ops, RED, .5, RED)
                for o in ops:
                    shutters(w, o, 0)
                    w.trim(ring_of(o), architrave(.22, .09), RED)
                    w.prism([(o["x"] - .12, 20.20), (o["x"] + .12, 20.20), (o["x"] + .17, 20.86), (o["x"] - .17, 20.86)], -.20, .02, TRIM)
                for d in (.5, 5.68, L - .5):
                    rustic(w, f(d) - .5, f(d) + .5, C1 + .02, A2C, RED, .36, .14)
        with w.at(W, depth, 0, 180):
            ops = [op(2.4 + i * (W - 4.8) / 8, 1.0, 18.2, 2.0) for i in range(9)]
            w.wall(0, W, C1 - .05, A2C + .02, ops, RED, .4, TRIM)
            for o in ops:
                shutters(w, o, 0)
                w.trim(o, architrave(.16, .06), TRIM)
        up = [(0, depth), (0, t)]
        for x in marks:
            up += [(x - .52, t), (x - .52, t - .16), (x + .52, t - .16), (x + .52, t)]
        up += [(W, t), (W, depth), (0, depth)]
        upper_entablature(w, up, A2C, C2C, False)
        z = C2C + .02
        ring = [(.25, t + .22), (W - .25, t + .22), (W - .25, depth - .2), (.25, depth - .2)]
        w.sweep(ring, [(0, z), (.10, z), (.10, z + .14), (0, z + .18), (0, z + .82)], RED, True)
        w.sweep(ring, [(0, z + .82), (.10, z + .86), (.10, z + .96), (.05, z + 1.0), (-.35, z + 1.0), (-.38, z + .82)], TRIM, True)
        w.poly([(p, q, z + .3) for p, q in ring], mk.LEAD, (0, 1))
        for a, b in zip([1.5] + marks, marks + [W - 1.5]):
            niches(w, a + .7, b - .7, t + .22, z - .04)
        for x in marks:
            post(w, x, t + .12, z, 1.0, .92, ("urn", 1.05))
        for x, yy, who in ((.72, t + .2, "scholar"), (W - .72, t + .2, "weaver"), (.72, depth - 1.0, "mason"), (W - .72, depth - 1.0, "boatwoman")):
            post(w, x, yy, z, 1.25, 1.0, ("figure", who, 2.5))
        ring, top = mk.slate(w, .45, W - .45, .80, depth - .55, z + .30, [((.42, .70, 1.15), 2.65), ((3.80, 3.40, 2.60), 6.05)])
        mk.crown(w, ring, top)
        for x in (W / 2 - 1.2, W / 2 + 2.6):                       # two bare poles
            w.tube([(x, depth / 2, top), (x, depth / 2, top + 8.5)], [.07, .04], IRON_WHITE, 8)
        # the great gable
        a, b, rise = fl - .05, W - fl + .05, 4.35
        mk.gable(w, a, b, C1 + .02, rise, y, .78, -y + .3)
        shield(w, W / 2, y, C1 + .02 + rise * .38)
        for s in (-1, 1):
            p, q = (W / 2 + s * ((b - a) / 2 + .75), C1 + .06), (W / 2, C1 + rise + .74)
            pts = [(p[0], y - .5, p[1]), (p[0], t, p[1]), (q[0], t, q[1]), (q[0], y - .5, q[1])]
            v = math.dist(p, q)
            w.add(pts if s > 0 else pts[::-1], [(0, 1, 2, 3)], mk.LEAD, [[(0, 0), (2, 0), (2, v), (0, v)] if s > 0 else [(0, v), (2, v), (2, 0), (0, 0)]])
            c = W / 2 + s * ((b - a) / 2 - .35)
            w.box((c - 1.05, y - .35, C1), (c + 1.05, y + .85, C1 + 1.25), RED, .025)
            w.box((c - 1.13, y - .43, C1 + 1.25), (c + 1.13, y + .93, C1 + 1.42), TRIM, .025)
            w.put(mk.lion(s), c, y + .25, C1 + 1.42, group="figure")
        zz = C1 + rise + .25
        w.box((W / 2 - .85, y - .45, zz), (W / 2 + .85, y + 1.05, zz + 1.05), RED, .03)
        w.box((W / 2 - .95, y - .55, zz + 1.05), (W / 2 + .95, y + 1.15, zz + 1.22), TRIM, .03)
        statue(w, "guide", 3.0, W / 2, y + .3, zz + 1.22)


def shield(w, x, y, z):
    """A plain gilded oval shield with leaves: no emblem."""
    def near(b):
        carved.cartouche(b, 1.15, 1.6, "landmark_gilding", .26)
    w.put(make("gilt_shield", near), x, y - .01, z)


def portico(w, a, b, cols):
    """Six smooth columns on red blocks, the wall behind them with its own pilasters, and the channelled ground floor that carries them."""
    y0, yw, axis = -1.5, .30, -.90                                 # ground-floor wall, wall behind the columns, line of the columns
    mids = [(p + q) / 2 for p, q in zip(cols, cols[1:])]
    g = [op(x, 2.3, .16 if i == 2 else 1.0, 2.5 if i == 2 else 1.66, 1.12) for i, x in enumerate(mids)]
    w.wall(a, b, 0, STRING, g, RED, .7, RED, y=y0)
    for x, right in ((a, False), (b, True)):
        with side_frame(w, x, y0, right, -y0):
            w.wall(0, -y0, 0, STRING, [], RED)
    for i, o in enumerate(g):
        if i == 2:
            inside.entrance(w, "door.lal_dighi.secretariat_front", o["x"], y0 + .42, .16, 2.3, 2.5)
            grid(w, op(o["x"], 2.3, 2.66, .02, 1.12), y0, .36, .3, card=False)
        else:
            grid(w, o, y0, .36, .30, card=False)
        w.trim(ring_of(o), architrave(.42, .10), RED, y=y0)
        t = o["z"] + o["h"] + o["rise"]
        w.prism([(o["x"] - .18, t - .04), (o["x"] + .18, t - .04), (o["x"] + .28, t + .66), (o["x"] - .28, t + .66)], y0 - .26, y0 + .02, TRIM)
    marks = [a] + cols + [b]
    for x in cols:
        rustic(w, max(a, x - .76), min(b, x + .76), .56, 4.45, RED, .46, .12, y0)
        w.light("graze", x, y0 - 1.6, .15, 3600, 2700, (0, .12, 1), 32, 26, "graze")
        w.light("graze", x, axis - .9, 7.1, 1900, 2700, (0, .10, 1), 40, 14, "graze")
    imposts(w, cols, 2.66, 1.30, y0, .28, .20)
    strips(w, a + .1, b - .1, 4.52, .28, y0)
    w.poly([(a, y0 - .1, STRING + .2), (b, y0 - .1, STRING + .2), (b, yw, STRING + .2), (a, yw, STRING + .2)], "renew_marble_white", (0, 1))
    # the wall behind
    f1 = [op(x, 1.6, 6.3, 2.65, .8) for x in mids]
    f2 = [op(x, 1.5, 11.5, 2.35, .75) for x in mids]
    w.wall(a, b, STRING, 10.9, f1, RED, .5, RED, y=yw)
    w.wall(a, b, 10.9, A1 + .02, f2, RED, .5, RED, y=yw)
    for o in f1 + f2:
        sash(w, o, yw, .75)
        t = o["z"] + o["h"] + o["rise"]
        w.trim(ring_of(o), architrave(.34, .12), RED, y=yw)
        w.prism([(o["x"] - .16, t - .02), (o["x"] + .16, t - .02), (o["x"] + .24, t + .66), (o["x"] - .24, t + .66)], yw - .26, yw + .02, TRIM)
    for o in f2:
        w.put(scroll_rail(1.6, .85), o["x"], yw - .28, 11.5)
        w.box((o["x"] - .86, yw - .34, 11.38), (o["x"] + .86, yw + .02, 11.50), TRIM, .02, ("+y",))
    w.sweep([(a, yw), (b, yw)], [(0, 10.72), (.12, 10.78), (.12, 10.92), (0, 10.98)], TRIM)
    for x in cols:
        pier(w, x, .80, 7.42, A1, .24, .98, .3, y=yw)
        for z in (8.75, 13.15):
            for s in (-1, 1):
                w.put(modillion(.30, .42, .26), x + s * .58, yw, z)
    for x, turn in ((a, False), (b, True)):                        # the inner faces of the end bays
        with side_frame(w, x, 0, not turn, yw):
            w.wall(0, yw, STRING, A1 + .02, [], RED)
    w.poly([(a, yw, A1 + .01), (b, yw, A1 + .01), (b, -1.28, A1 + .01), (a, -1.28, A1 + .01)], LIMEWALL, (0, 1))
    # blocks, columns, balustrade
    for x in cols:
        w.box((x - .66, axis - .66, STRING + .15), (x + .66, yw, 6.82), RED, .025)
        w.box((x - .74, axis - .74, 6.82), (x + .74, yw, 7.0), TRIM, .025)
        w.put(column(.87, A1 - 7.0, "corinth", 0, TRIM), x, axis, 7.0)
    for p, q in zip(cols, cols[1:]):
        rail(w, [(p + .68, axis - .25), (q - .68, axis - .25)], STRING + .2, 1.15, TRIM, .30, 9, .14, piers=False)
        if cols.index(p) % 2 == 0:
            ceiling_lamp(w, (p + q) / 2, -.3, A1, 3.4, lumens=2200)
    for i in range(3):
        x = mids[2]
        w.box((x - 1.9 - .35 * (2 - i), y0 - 1.15 + .36 * i, 0), (x + 1.9 + .35 * (2 - i), y0 + .1, .055 * (i + 1)), STONE, .012, ("-z",))


# ------------------------------------------------------------ courts, sides behind the pavilions, rear (estimates in the same style)
def court_wall(w, p, q):
    """The arcaded court side of the photos: arches with a beam at their springing, wide white-framed openings, three vents, a gallery on top."""
    front = q[0] - p[0] < -.7 * math.dist(p, q)                     # the side of the south range: no gallery, the wings are three floors high
    with w.front(p, q) as L:
        n = max(1, round(L / 3.75))
        s = L / n
        mids = [(i + .5) * s for i in range(n)]
        wd = min(2.55, s - 1.1)
        k = wd / 2.55
        through = abs(p[0] - 109.16) + abs(p[1] - 58.01) + abs(q[0] - 142.52) < 1.5      # the arch of the carriage way from the rear street
        g = [op(x, wd, .02 if i == n // 2 else .9, 2.75 if i == n // 2 else 1.87, .95 * k) for i, x in enumerate(mids)]
        if through:
            g[n // 2] = op(mids[n // 2], 3.2, .0, 2.9, .95)
        hall = abs(p[0] - 143.4) + abs(p[1] - 14.5) + abs(q[0] - 110.1) < 3               # the other side of this wall is the passage from the front hall
        if hall:
            g[n // 2] = op(mids[n // 2], wd, .16, 2.61, .95 * k)
            w.box((mids[n // 2] - 1.75, -.42, .02), (mids[n // 2] + 1.75, .02, .092), STONE, .012, ("-z",))
        f1 = [op(x, wd, F1 + .02, 3.05, 1.15 * k) for x in mids]
        f2 = [op(x, wd, 11.32, 3.0, .42) for x in mids]
        vents = [op(x + d * k, .46, 15.32, .52) for x in mids for d in (-.84, 0, .84)]
        for z0, z1, ops, deep, side in ((0, STRING, g, .5, TRIM), (STRING, 10.9, f1, .5, RED), (10.9, 15.2, f2, .5, TRIM), (15.2, A1 + .42, vents, .3, RED)):
            w.wall(0, L, z0, z1, ops, RED, deep, side)
        w.poly([(0, .31, 15.2), (L, .31, 15.2), (L, .31, 16.0), (0, .31, 16.0)], CARD)
        for i, o in enumerate(g):
            if i != n // 2:
                grid(w, o, 0, .30, .32, card=not (hall and i > n // 2 - 1))
            elif hall:
                inside.entrance(w, "door.lal_dighi.secretariat_court", o["x"], .42, .16, wd, 2.61)
                grid(w, op(o["x"], wd, o["z"] + o["h"], .02, o["rise"]), 0, .36, .32, card=False)
            elif not through:
                w.put(make(f"doors_{int(wd * 100)}x275", lambda b: teak_doors(b, wd, 2.75)), o["x"], .42, .02, group="door")
                grid(w, op(o["x"], wd, o["z"] + o["h"], .02, o["rise"]), 0, .36, .32)
        for z0, z1 in ((F1 + .02, 10.4), (11.32, 15.05)):
            veranda(w, 0, L, .5, 1.6 if front else 2.6, z0, z1, [op(x, 1.3, z0, 2.5) for x in mids], z0 > 11)
        for o in f1:
            z = o["z"] + o["h"]
            w.box((o["x"] - wd / 2 - .02, .02, z - .42), (o["x"] + wd / 2 + .02, .40, z - .12), RED, .015)
            w.box((o["x"] - wd / 2 - .02, -.02, z - .12), (o["x"] + wd / 2 + .02, .42, z), TRIM, .02)
            for d in (-1, 1):
                w.put(modillion(.16, .30, .30), o["x"] + d * (wd / 2 - .02), .20, z - .72, 90 * d)
            rail(w, [(o["x"] - wd / 2, .16), (o["x"] + wd / 2, .16)], F1 + .02, .90, TRIM, .28, 9, .12, piers=False)
        for o in g + f1:
            w.trim(ring_of(o), architrave(.34, .12), TRIM)
            t = o["z"] + o["h"] + o["rise"]
            w.prism([(o["x"] - .16, t), (o["x"] + .16, t), (o["x"] + .28, t + .78), (o["x"] - .28, t + .78)], -.22, .02, TRIM)
        for o in f2:
            w.trim(o, architrave(.30, .14), TRIM)
            w.put(scroll_rail(2.1, .92), o["x"], .16, o["z"], scale=(wd / 2.1, 1, 1))
            t = o["z"] + o["h"] + o["rise"]
            w.prism([(o["x"] - .17, t), (o["x"] + .17, t), (o["x"] + .24, t + .42), (o["x"] - .24, t + .42)], -.24, .02, TRIM)
            for d in (-1, 1):
                w.box((o["x"] + d * (wd / 2 + .19) - .24, -.22, 11.32), (o["x"] + d * (wd / 2 + .19) + .24, .02, 11.86), TRIM, .02, ("+y",))
        path = [(0, 0), (L, 0)]
        string(w, path)
        w.sweep(path, [(0, F1 + 2.93), (.10, F1 + 2.96), (.10, F1 + 3.05), (0, F1 + 3.08)], TRIM, caps=False)
        w.sweep(path, [(0, 11.02), (.18, 11.10), (.18, 11.26), (0, 11.32)], TRIM)
        w.sweep(path, [(0, 15.16), (.05, 15.18), (.05, 15.24), (0, 15.26)], TRIM, caps=False)
        w.sweep(path, cornice(A1 + .40, .60, .5), TRIM)
        dentils(w, path, A1 + .50, .14, .2, .2, .42, TRIM)
        w.sweep(path, [(0, A1 + 1.0), (0, A1 + 2.55), (.06, A1 + 2.57), (.06, A1 + 2.69), (-.36, A1 + 2.69), (-.36, C1)], RED)
        for i in range(n + 1):                                     # a red pipe at every pier, and the posts of the gallery
            x = min(max(i * s, .25), L - .25)
            w.box((x - .26, -.05, C1 - .1), (x + .26, .40, A1 + 2.82), RED, .015)
            w.box((x - .31, -.10, A1 + 2.82), (x + .31, .45, A1 + 2.92), TRIM, .015)
            if not front:
                w.tube([(x, .18, A1 + 2.9), (x, .18, 20.65)], .07, TRIM, 8)
        if not front:
            zf = C1 + .03
            w.wall(0, L, zf, 21.6, [op(x, 1.3, zf, 2.5) for x in mids], LIMEWALL, .22, y=3.0)
            for x in mids:
                hang_plain(w, op(x, 1.3, zf, 2.5), 3.22, .3, style="louvre", leaves=leaves(w), bars=2, wood=WOOD, paint="renew_shutter_leaf")
            w.box((0, .08, 20.62), (L, .28, 20.84), TRIM, .015)
            w.poly([(L, 3.26, C1), (0, 3.26, C1), (0, 3.26, 21.76), (L, 3.26, 21.76)], RED)
            a, c, z0, z1 = -.55, 3.3, 20.72, 21.75
            v = math.hypot(c - a, z1 - z0)
            w.add([(-.5, a, z0), (L + .5, a, z0), (L + .5, c, z1), (-.5, c, z1)], [(0, 1, 2, 3)], mk.SLATE, [[(0, 0), (L + 1, 0), (L + 1, v), (0, v)]])
            w.add([(-.5, a, z0 - .06), (L + .5, a, z0 - .06), (L + .5, c, z1 - .06), (-.5, c, z1 - .06)], [(3, 2, 1, 0)], WOOD, [[(0, 0), (L + 1, 0), (L + 1, v), (0, v)]])
            w.box((-.5, a - .06, z0 - .10), (L + .5, a, z0 + .05), WOOD, .01)


def rear_wall(w, p, q, north=False):
    """Sides behind the pavilions and the north front: the main lines, cream giant pilasters, a plain fourth floor. The long north front has
    shallow three-bay blocks as the wings have, brown shutters, and the rear entrance under an iron balcony in its middle (estimates)."""
    with w.front(p, q) as L:
        n = max(1, round(L / 3.8))
        if north and n % 2 == 0:
            n += 1
        s, wood = L / n, "renew_teak_oiled" if north else WOOD
        mids = [(i + .5) * s for i in range(n)]
        gate = min(range(n), key=lambda i: abs(mids[i] - GATE_AT)) if north else -1
        step = 9
        blocks = [i for i in range(gate % step, n, step) if 2 <= i <= n - 3] if north else []
        parts, at = [], 0
        for c in blocks:
            parts += [(at, c - 1, 0.0), (c - 1, c + 2, OUT_N)]
            at = c + 2
        parts.append((at, n, 0.0))
        path = []
        for i0, i1, out in parts:
            path += [(i0 * s, -out), (i1 * s, -out)]
            with w.at(0, -out):
                rear_part(w, mids, i0, i1, s, L, wood, gate)
            if out:
                w.poly([(i0 * s, -out, C1), (i1 * s, -out, C1), (i1 * s, 0, C1), (i0 * s, 0, C1)], ROOF, (0, 1))
                for right in (False, True):
                    with side_frame(w, (i1 if right else i0) * s, -out, right, out):
                        w.wall(0, out, 0, A1 + .02, [], RED)
        f3 = [op(x, 1.25, 18.4, 2.1) for x in mids]
        w.wall(0, L, C1 - .05, 21.4, f3, RED, .5, TRIM)
        for o in f3:
            hang_plain(w, o, .30, .3, style="louvre", leaves=leaves(w), wood=wood, paint=wood, bars=2)
            w.trim(o, architrave(.12, .05), TRIM)
        base(w, path, [(mids[gate] - 2.36, mids[gate] + 2.36)] if north else (), north)
        if north:
            q0 = (GATE_AT + 1.45, 12.24)
            west_end.carriage(w, (mids[gate], .5 - OUT_N), (q0[0], q0[1] - .5), 4.6, 3.2)
            glass = west_end.canopy()
            for i0, i1, out in parts:
                if not out and i1 - i0 > 3:
                    k = max(1, round((i1 - i0) * s / 5.6))
                    f = (i1 - i0) * s / k
                    for j in range(k):
                        w.put(glass, (i0 * s + (j + .5) * f), -.02, 0, scale=(f / 5.6, 1, 1))
        string(w, path)
        entablature(w, path)
        top = [(0, 0), (L, 0)]
        w.sweep(top, band(21.35, .35, .28), TRIM)
        w.sweep(top, [(0, 21.7), (0, 22.5), (.06, 22.52), (.06, 22.62), (-.34, 22.62), (-.34, 21.7)], RED)


def rear_part(w, mids, i0, i1, s, L, wood, gate):
    a, b = i0 * s, i1 * s
    some = range(i0, i1)
    north = wood != WOOD
    kinds = ((1.7, 1.55, 2.10, .42), (1.7, 6.05, 3.0, .44), (1.7, 11.5, 2.85, .44)) if north else ((1.9, .9, 1.9, .85), (1.5, 6.05, 2.7, .75), (1.5, 11.5, 2.5, .75))
    g, f1, f2 = ([op(mids[i], *o) for i in some] for o in kinds)
    if gate in some:
        g[gate - i0] = op(mids[gate], 4.6, .0, 2.9, 1.15)
    for (z0, z1), ops in zip(((0, STRING), (STRING, 10.7), (10.7, A1 + .02)), (g, f1, f2)):
        w.wall(a, b, z0, z1, ops, RED, .5, TRIM)
    for o in g:
        if o["w"] > 2:
            r, t = ring_of(o), o["h"] + o["rise"]
            w.trim(r, [(0, 0), (0, .10), (.44, .10), (.48, .14), (.56, .14), (.56, 0)], TRIM)
            w.prism([(o["x"] - .20, t - .06), (o["x"] + .20, t - .06), (o["x"] + .30, t + .74), (o["x"] - .30, t + .74)], -.26, .02, TRIM)
            for d in (-1, 1):
                lo, hi = sorted((o["x"] + d * 2.30, o["x"] + d * 2.90))
                w.box((lo, -.17, 2.62), (hi, .02, 2.92), TRIM, .02, ("+y",))
                wall_lamp(w, o["x"] + d * 2.62, -.02, 2.2, IRON, 900, .36)
            c = 5.35                                                # half the length of the long iron balcony over the arch
            w.box((o["x"] - c, -1.20, 5.52), (o["x"] + c, .02, 5.72), TRIM, .03, ("+y",))
            w.box((o["x"] - c + .10, -1.10, 5.36), (o["x"] + c - .10, .02, 5.52), TRIM, .03, ("+y",))
            for d in (-4.9, -2.45, 2.45, 4.9):
                w.put(mk.bigbracket(.34, 1.0, .95), o["x"] + d, 0, 4.36)
            m = 5
            for i in range(m):
                w.put(scroll_rail(1.9, .98, IRON), o["x"] - c + .08 + (i + .5) * (2 * c - .16) / m, -1.12, 5.72, scale=((2 * c - .16) / m / 1.9, 1, 1))
            for d in (-1, 1):
                w.put(scroll_rail(1.9, .98, IRON), o["x"] + d * (c - .06), -.57, 5.72, 90, scale=(.57, 1, 1))
        elif not north:
            grid(w, o, 0)
    for o in f1 + f2 + ([o for o in g if o["w"] < 2] if north else []):
        low = op(o["x"], o["w"], o["z"], o["h"] - .02)
        hang_plain(w, low, .30, .3, style="louvre", leaves=leaves(w), wood=wood, paint=wood, bars=2)
        grid(w, op(o["x"], o["w"], o["z"] + o["h"], .02, o["rise"]), 0, .22, .25)
        w.box((o["x"] - o["w"] / 2 - .17, -.18, o["z"] - .14), (o["x"] + o["w"] / 2 + .17, .02, o["z"]), TRIM, .02, ("+y",))
    for o in g + f1 + f2:
        if o["w"] < 2:
            t = o["z"] + o["h"] + o["rise"]
            w.trim(ring_of(o), [(0, 0), (0, .09), (.40, .09), (.40, 0)] if north else architrave(.30, .10), TRIM if north else RED)
            w.prism([(o["x"] - .13, t), (o["x"] + .13, t), (o["x"] + .20, t + .62), (o["x"] - .20, t + .62)], -.20, .02, TRIM)
    for i in range(i0, i1 + 1):
        x = min(max(i * s, a + .40), b - .40)
        pier(w, x, .74, 6.35, A1, .22, .84, .5, TRIM)
        w.box((x - .39, -.30, F1), (x + .39, .02, 6.35), RED, .025, ("+y",))
        if i not in (gate, gate + 1):
            rustic(w, max(a, i * s - .7), min(b, i * s + .7), 1.28 if north else .56, 4.45, RED, .46, .08)
    strips(w, a + .1, b - .1, 4.52, .28)


def rear(w):
    """Outline of the map behind the pavilions, with the fourth-floor range that follows it."""
    outer = [(222.65, PY + DEEP - .02), (222.85, 42.4), (205.8, 81.0), (-6.4, 53.8), (-2.7, PY + DEEP)]
    for i, (p, q) in enumerate(zip(outer, outer[1:])):
        w.section(f"rear{i + 1}")
        rear_wall(w, p, q, i == 2)
        if i < 2:                                                  # the east side street
            with w.front(p, q) as L:
                n = max(2, round(L / 5.5))
                for k in range(n):
                    w.light("graze", (k + .5) * L / n, -1.5, .15, 2100, 2700, (0, .13, 1), 38, 22, "graze")
    w.section("rear_join")
    west_end.corner(w)
    with w.front((222.0, PY + DEEP - .02), (222.65, PY + DEEP - .02)) as L:
        w.wall(0, L, 0, A1 + .02, [], RED)
        w.wall(0, L, A1, C1, [], TRIM)                             # behind the two ends of the main cornice: without it the sky shows through
        w.wall(0, L, C1 - .05, 22.6, [], RED)
    # inner side of the fourth-floor range
    inner = [(213.5, PY + DEEP), (213.7, 41.5), (200.4, 72.2), (2.9, 46.9), (6.0, PY + DEEP)]
    for p, q in zip(inner[1:], inner):
        with w.front(p, q) as L:
            n = max(1, round(L / 4.0))
            ops = [op((i + .5) * L / n, 1.3, 18.4, 2.1) for i in range(n)]
            w.wall(0, L, C1 - .05, 21.7, ops, RED, .35, TRIM)
            for o in ops:
                shutters(w, o, 0, .3)
                w.trim(o, architrave(.12, .05), TRIM)
            w.sweep([(0, 0), (L, 0)], [(0, 21.7), (0, 22.5), (.06, 22.52), (.06, 22.62), (-.34, 22.62), (-.34, 21.7)], RED)
    for p, q in (((213.5, PY + DEEP), (222.0, PY + DEEP)), ((-2.7, PY + DEEP), (6.0, PY + DEEP))):
        with w.front(p, q) as L:                                   # its end over the pavilion's roof: two windows and the same coping
            ops = [op(x, 1.3, 18.4, 2.1) for x in (L * .27, L * .73)] if p[0] > 0 else []
            w.wall(0, L, C1 - .05, 21.7, ops, RED, .35, TRIM)
            for o in ops:
                shutters(w, o, 0, .3)
                w.trim(o, architrave(.12, .05), TRIM)
            w.sweep([(0, 0), (L, 0)], [(0, 21.7), (0, 22.5), (.06, 22.52), (.06, 22.62), (-.34, 22.62), (-.34, 21.7)], RED)
    for i in range(4):
        w.poly([(*outer[i], 21.8), (*outer[i + 1], 21.8), (*inner[i + 1], 21.8), (*inner[i], 21.8)], ROOF, (0, 1))


def build_secretariat(w):
    west, east = (-103.61, 39.83), (103.6, -39.82)
    w.flip = lambda d: d
    with w.front(west, east) as L:
        with w.at(scale=(L / FRONT, 1, 1)):
            w.section("pavilion_w")
            pavilion(w, 0.0, False)
            wing(w, PAV, ("scholar", "mason"))
            centre(w, PAV + WING)
            wing(w, PAV + WING + CENTRE, ("guide", "boatwoman"))
            w.section("pavilion_e")
            pavilion(w, FRONT - PAV, True)
            rear(w)
            step = 33.312 / 9                                       # as court_wall() divides the wall behind the passage
            inside.build_hall(w, [111 + (i - 2) * 3.9 for i in range(5)], [126.75 - step * i for i in range(5)])
            w.section("roof")
            d, n = ((east[0] - west[0]) / L, (east[1] - west[1]) / L), (-(east[1] - west[1]) / L, (east[0] - west[0]) / L)
            local = lambda p: ((p[0] - west[0]) * d[0] + (p[1] - west[1]) * d[1], (p[0] - west[0]) * n[0] + (p[1] - west[1]) * n[1])
            holes = [[local(p) for p in outline("secretariat", r)] for r in range(1, 5)]
            a, b = PAV + WING, PAV + WING + CENTRE
            ring = [(0, PY + .1), (PAV, PY + .1), (PAV, WY + .1), (a, WY + .1), (a, CY + .1), (b, CY + .1), (b, WY + .1), (FRONT - PAV, WY + .1), (FRONT - PAV, PY + .1), (FRONT, PY + .1),
                    (FRONT, 22.7), (222.85, 42.4), (205.8, 81.0), (-6.4, 53.8), (-2.7, 22.7), (0, 22.7)]
            w.poly([(x, y, C1 - .01) for x, y in ring], ROOF, (0, 1), [[(x, y, C1 - .01) for x, y in h[::-1]] for h in holes])
            for h in holes:
                loop = h[::-1]
                for p, q in zip(loop, loop[1:] + loop[:1]):
                    court_wall(w, p, q)
                w.poly([(x, y, .02) for x, y in h], PAVE, (0, 1))
            w.section("forecourt")                                 # the ground before the set-back wings
            for x0, x1 in ((PAV, a), (b, FRONT - PAV)):
                w.poly([(x0, -.5, .012), (x1, -.5, .012), (x1, WY, .012), (x0, WY, .012)], PAVE, (0, 1))
            w.poly([(-.6, -.5, .010), (FRONT + .6, -.5, .010), (FRONT + .6, CY, .010), (-.6, CY, .010)], PAVE, (0, 1))


# outward normal of the front points to bearing 201: (-.36, -.93)
def _p(along, out, z=1.65):
    d, n = (.9334, -.3588), (-.3588, -.9334)
    return (d[0] * along + n[0] * out, d[1] * along + n[1] * out, z)


build = build_secretariat
VIEWS = {
    "water": dict(cam=_p(-40, 205), look=_p(0, 0, 11), lens=30, sun=(235, 26), shift=.02),
    "centre": dict(cam=_p(-30, 46), look=_p(0, 0, 11), lens=26, sun=(225, 38)),
    "close": dict(cam=_p(-37, 13), look=_p(-24, 0, 9), lens=26, sun=(225, 42)),
    "along": dict(cam=_p(112, 11), look=_p(40, 1, 8), lens=32, sun=(160, 44)),
    "night": dict(cam=_p(-26, 62), look=_p(4, 0, 10), lens=28, night=True),
    "far": dict(cam=_p(-40, 205), look=_p(0, 0, 11), lens=30, sun=(235, 26)),
    "back": dict(cam=(60, 170, 70), look=(0, 25, 8), lens=32, sun=(330, 45)),
}
PEOPLE = {"secretariat": [_p(-34, 9), _p(-33, 10), _p(-10, 14), _p(5, 12), _p(20, 9), _p(36, 6), _p(-60, 11), _p(74, 7), _p(75, 7.8), _p(96, 6)]}
PEOPLE["secretariat"] = [(p[0], p[1]) for p in PEOPLE["secretariat"]]
