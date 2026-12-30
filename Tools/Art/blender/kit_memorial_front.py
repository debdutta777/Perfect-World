"""The marble memorial: the entrance front with its two wings (built once, used north and south), the side with the bowed colonnade (used east
and west), one corner tower and one small cupola. Measures and sources: kit_memorial_lib.py. Each function draws one module in its own frame.

Front and side: origin in the middle of the building, looking at -Y. Tower and cupola: origin on their own axis at garden level."""
import math

from mathutils import Matrix

from kit_memorial_lib import (ARC0, ASH, COR, COR0, COURT, FL, FLOOR, INSIDE, MAR, PAR, PI, ROOF, STR, STR0, TEAK, TOWER_H, TOWER_X, TOWER_Y, X_BLOCK,
                              X_CORE, X_PORCH, Y_BLOCK, Y_PORCH, Y_WING, arc, architrave, band, column, corner_pier, cornice, crown, dentils,
                              figure, flat, foot, gable, hang, keystone, lerp, make, modillion, op, pier, pilaster, rail, rim, sheet, square, string_course,
                              swag, urn, window, wreath)



# ------------------------------------------------------------------ front
def half_columns(w, xs, d, z0, z1, y, cap="plain", flutes=0):
    for x in xs:
        w.put(column(d, round(z1 - z0, 3), cap, flutes, MAR), x, y, z0)


def wing(w, s):
    x0, x1 = sorted((s * X_BLOCK, s * (TOWER_X - TOWER_H)))
    with w.at(0, -Y_WING):
        upper = [op(s * 14.62, .72, 10.6, 2.5), op(s * 19.55, 1.32, 10.5, 2.75), op(s * 25.9, 1.32, 10.5, 2.75), op(s * 29.2, 1.32, 10.5, 2.75), op(s * 32.5, 1.32, 10.5, 2.75), op(s * 38.85, 1.32, 10.5, 2.75)]
        lower = [op(s * 14.62, .72, 3.4, 2.6), op(s * 29.2, 1.6, 3.6, 3.0)]
        w.wall(x0, x1, FL, STR0, lower, ASH, .32, MAR)
        w.wall(x0, x1, STR0, COR0 + .3, upper, ASH, .32, MAR)
        for i, o in enumerate(upper):
            window(w, o, TEAK, 2, lit=.3)
            if i:
                gable(w, o, "peak" if i in (1, 3, 5) else "round")
        for i, o in enumerate(lower):
            window(w, o, TEAK, 3, lit=.3)
        gable(w, lower[1], "round")
        for x in (16.4, 23.1, 35.4):
            pier(w, s * x, .75, FL + .6, STR0, .32)
            pier(w, s * x, .72, STR, ARC0, .30)
        for a, b in ((17.35, 22.15), (24.05, 27.7), (30.7, 34.45), (36.35, 41.9)):          # raised fields of the lower storey
            a, b = sorted((s * a, s * b))
            w.box((a, -.09, FL + 1.2), (b, .02, STR0 - .6), ASH, .05, ("+y",))
        for x in (17.72, 21.4, 24.6, 27.55, 30.85, 33.85, 37.05, 40.65):
            if not w.far:
                w.box((s * x - .40, -.16, STR), (s * x + .40, .02, ARC0), ASH, .02, ("+y",))
                w.box((s * x - .44, -.66, STR), (s * x + .44, .02, STR + .30), MAR, .025, ("+y",))
        half_columns(w, [s * x for x in (17.72, 21.4, 24.6, 27.55, 30.85, 33.85, 37.05, 40.65)], .56, STR + .30, ARC0, -.32)


def side_bay(w, s):
    """The part of the middle block to one side of the great arch."""
    x0, x1 = sorted((s * X_PORCH, s * X_BLOCK))
    c = s * 9.45
    with w.at(0, -Y_BLOCK):
        lo, up = op(c, 1.9, 3.55, 3.5), op(c, 1.9, 10.55, 2.45)
        w.wall(x0, x1, FL, STR0, [lo], ASH, .45, MAR)
        w.wall(x0, x1, STR0, COR0 + .3, [up], ASH, .45, MAR)
        window(w, lo, TEAK, 3, .45, trim=.22)
        window(w, up, bars=3, deep=.45, trim=.22)
        with w.at(0, 0):                                                    # blind shell over the upper window
            shell = op(c, 1.9, 13.35, 0, .95)
            if not w.far:
                w.trim(shell, architrave(.24, .16), MAR)
                w.box((c - 1.3, -.22, 13.12), (c + 1.3, .02, 13.32), MAR, .02, ("+y",))
                for k in range(9):
                    a = PI * (k + .5) / 9
                    w.prism([(c + .10 * math.cos(a - .5), 13.36 + .10 * math.sin(a - .5)), (c + .92 * math.cos(a - .15), 13.36 + .92 * math.sin(a - .15)), (c + .92 * math.cos(a + .15), 13.36 + .92 * math.sin(a + .15)), (c + .10 * math.cos(a + .5), 13.36 + .10 * math.sin(a + .5))], -.06, .02, MAR)
                keystone(w, shell, .5, .3, .2, MAR)
        rail(w, [(c - 1.35, -.42), (c + 1.35, -.42)], STR, 1.0, MAR, .27, 2.7, .11)
        half_columns(w, [s * 11.45, s * 7.5], .66, STR + .22, ARC0, -.46, "ionic")
        half_columns(w, [s * 11.45, s * 7.5], .78, FL + .45, STR0 - .9, -.50)
        half_columns(w, [c - 1.42, c + 1.42], .34, FL + 1.45, 7.2, -.26)
        if not w.far:
            for x in (s * 11.45, s * 7.5):
                w.box((x - .56, -.98, FL), (x + .56, .02, FL + .45), MAR, .03, ("+y",))
                w.box((x - .46, -.86, STR), (x + .46, .02, STR + .22), MAR, .025, ("+y",))
            w.box((c - 1.75, -.40, FL), (c + 1.75, .02, FL + 1.45), MAR, .03, ("+y",))
            w.box((c - 1.7, -.34, 7.2), (c + 1.7, .02, 7.42), MAR, .02, ("+y",))
            w.put(swag(1.1), c, -.03, 7.88)
        entab(w, [(s * 7.0, 0), (s * 11.95, 0)] if s > 0 else [(s * 11.95, 0), (s * 7.0, 0)], .78)
        pier(w, s * 12.72, .78, FL + .6, STR0, .36)
        pier(w, s * 12.72, .75, STR, ARC0, .34)
    p, q = (s * X_BLOCK, -Y_BLOCK), (s * X_BLOCK, -Y_WING)
    with w.front(*((p, q) if s > 0 else (q, p))) as L:
        w.wall(0, L, FL, COR0 + .3, [], ASH)
        for x in ((.80, L - .2) if s > 0 else (L - .80, .2)):
            if abs(x - (.8 if s > 0 else L - .8)) < .01:
                pier(w, x, .80, FL + .6, STR0, .20)
                pier(w, x, .78, STR, ARC0, .18)


def entab(w, path, out):
    """The beam over the lower columns."""
    w.sweep(path, [(out, STR0 - .95), (out, STR0 - .62), (out + .05, STR0 - .60), (out + .05, STR0 - .30), (out + .12, STR0 - .22), (out + .12, STR0 - .12), (out - .02, STR0 - .10), (out - .02, STR0)], MAR)
    a, b = path[0], path[-1]
    w.poly([(a[0], -out, STR0 - .95), (a[0], .02, STR0 - .95), (b[0], .02, STR0 - .95), (b[0], -out, STR0 - .95)], MAR, (0, 1))


def porch(w):
    with w.at(0, -Y_PORCH):
        o = op(0, 8.8, FL, 9.2, 4.4)
        w.wall(-X_PORCH, X_PORCH, FL, COR0 + .3, [o], ASH, 5.4, ASH, sill=False)
        head = op(0, 8.8, FL + 9.2, 0, 4.4)
        w.trim(head, [(0, 0), (0, .10), (.20, .10), (.22, .16), (.52, .16), (.55, .24), (.68, .26), (.70, .20), (.70, 0)], MAR)
        if not w.far:
            for depth in (1.3, 2.7, 4.1):                                   # ribs of the vault
                w.trim(op(0, 8.8 - .3, FL + 9.2, 0, 4.4 - .15), [(0, .3), (0, 0), (.16, 0)], MAR, y=depth)
        keystone(w, o, 1.45, 1.0, .55, MAR, .10)
        for s in (-1, 1):
            lo, hi = sorted((s * 5.08, s * 6.82))
            w.box((lo, -.42, FL), (hi, .02, FL + 1.30), MAR, .04, ("+y",))
            w.box((lo + .04, -.36, FL + 1.30), (hi - .04, .02, FL + 1.48), MAR, .03, ("+y",))
            pilaster(w, s * 5.95, 1.42, FL + 1.48, ARC0, .28, ASH, "corinth", MAR)
            if not w.far:                                                   # sunk panel of the pilaster, imposts, a disc in each spandrel
                w.box((s * 5.95 - .44, -.34, FL + 3.0), (s * 5.95 + .44, -.27, ARC0 - 3.2), MAR, .03, ("+y",))
                w.put(swag(.36), s * 5.95, -.36, ARC0 - 2.35)
                lo, hi = sorted((s * 4.36, s * 5.12))
                w.box((lo, -.16, FL + 8.86), (hi, .30, FL + 9.2), MAR, .03)
                with w.at(0, .28, 0):
                    lo, hi = sorted((s * 4.22, s * 4.44))
                    w.box((lo, .0, FL + 8.90), (hi, 5.0, FL + 9.16), MAR, .03)
            w.put(wreath(.42), s * 4.62, 0, 14.75)
            p, q = (s * X_PORCH, 0), (s * X_PORCH, Y_PORCH - Y_BLOCK)
            with w.front(*((p, q) if s > 0 else (q, p))) as L:
                w.wall(0, L, FL, COR0 + .3, [], ASH)
                if not w.far:
                    w.box((0, -.10, FL), (L, .02, FL + 1.30), MAR, .03, ("+y",))
        # back of the porch: three doors under a gallery, the half-round window above it
        with w.at(0, 5.4):
            doors = [op(-2.95, 1.45, FL, 3.3, .72), op(0, 1.9, FL, 3.75, .95), op(2.95, 1.45, FL, 3.3, .72)]
            w.wall(-4.6, 4.6, FL, STR0, doors, ASH, .5, MAR, sill=False)
            for d in doors:
                w.trim(d, architrave(.18, .08), MAR)
                keystone(w, d, .34, .24, .12, MAR)
                hang(w, d, .5, .8, style="louvre", leaves=(72, 72) if d["x"] == 0 else (0, 0), bars=2, wood=TEAK, paint=TEAK)
            lunette = op(0, 6.2, STR + 1.55, .35, 3.05)
            w.wall(-4.6, 4.6, STR0, COR0, [lunette], ASH, .4, MAR)
            w.trim(lunette, architrave(.34, .16), MAR)
            window(w, lunette, FRAME_DARK, 0, .4, 1.0, trim=0)
            if not w.far:
                for x in (-1.9, -.95, .95, 1.9):
                    w.box((x - .07, .10, STR + 1.55), (x + .07, .26, STR + 1.9 + math.sqrt(max(0, 1 - (x / 3.1) ** 2)) * 3.0), MAR, .015)
            w.box((-4.5, -1.75, STR0 - .55), (4.5, .02, STR), MAR, .05, ("+y",))
            half_columns(w, [-4.05, -1.55, 1.55, 4.05], .46, FL, STR0 - .55, -1.35)
            rail(w, [(-4.4, -1.55), (4.4, -1.55)], STR, .95, MAR, .26, 2.93, .10)
            w.light("point", 0, -2.6, STR0 - 1.0, 1800, 2700, (0, 0, -1), 160, 9, "lamp")
            w.light("graze", 0, -1.0, STR + .15, 2600, 2700, (0, .35, 1), 60, 9, "graze")
    # attic, upper cornice and the long pedestal
    y0, y1 = Y_PORCH, Y_BLOCK - 3.6
    around = lambda x, y: [(-x, -y1), (-x, -y), (x, -y), (x, -y1)]
    sheet(w, around(7.0, y0 + .02), COR - .1, 19.15)
    w.sweep(around(7.0, y0 + .02), band(COR + .0, .34, .16), MAR)
    w.sweep(around(7.0, y0 + .02), cornice(19.1, .9, .95), MAR)
    if not w.far:
        dentils(w, around(7.0, y0 + .02), 19.16, .16, .18, .18, .34, MAR, .10)
        for x in (-5.9, 5.9):
            w.box((x - .95, -y0 - .14, 17.45), (x + .95, -y0 + .05, 19.0), MAR, .04, ("+y",))
            w.put(wreath(.52), x, -y0 - .14, 18.22)
        w.put(wreath(.78), 0, -y0 - .02, 18.22, scale=(1, 1.6, 1))
        for s in (-1, 1):
            w.put(swag(1.0), s * 2.5, -y0 - .02, 18.45, scale=(1, 1.4, 1))
    flat(w, [(-7.9, -y0 - .9), (7.9, -y0 - .9), (7.9, -y1), (-7.9, -y1)], 20.0, ROOF)
    p = y0 - .75
    sheet(w, around(6.3, p), 19.98, 22.0)
    w.sweep(around(6.3, p), band(21.75, .5, .20), MAR)
    flat(w, [(-6.3, -p), (6.3, -p), (6.3, -y1), (-6.3, -y1)], 22.24, ROOF)
    if not w.far:
        for x in (-5.45, 0, 5.45):
            a = .82 if x else 1.45
            w.box((x - a, -p - .16, 19.98), (x + a, -p + .05, 21.78), MAR, .04, ("+y",))
            w.box((x - a + .28, -p - .21, 20.35), (x + a - .28, -p - .1, 21.4), MAR, .03, ("+y",))
    # plain allegorical figures: knowledge and the crafts, no portraits
    for x, who, h, z in ((0, "scholar", 1.0, .56), (-.85, "weaver", .80, .56), (.85, "mason", .80, .56), (-5.45, "boatwoman", .82, 0), (5.45, "scholar", .82, 0)):
        if x == 0:
            w.box((-1.35, -p - .1, 22.24), (1.35, -p + 1.5, 22.8), MAR, .05)
        w.put(figure(who, MAR), x, -p + (.85 if x else .75), 22.24 + z, scale=h)


FRAME_DARK = "renew_shutter_darkteak"


def build_front(w):
    for s in (-1, 1):
        wing(w, s)
        side_bay(w, s)
    porch(w)
    T = TOWER_X - TOWER_H
    line = [(-T, -Y_WING), (-X_BLOCK, -Y_WING), (-X_BLOCK, -Y_BLOCK), (-X_PORCH, -Y_BLOCK), (-X_PORCH, -Y_PORCH), (X_PORCH, -Y_PORCH), (X_PORCH, -Y_BLOCK), (X_BLOCK, -Y_BLOCK), (X_BLOCK, -Y_WING), (T, -Y_WING)]
    crown(w, line, parapet=False)
    for part in (line[:4], line[6:]):                                       # the parapet stops at the attic over the arch
        w.sweep(part, [(-.30, COR), (-.30, COR + .22), (-.36, COR + .26), (-.36, PAR - .28), (-.24, PAR - .24), (-.24, PAR - .06), (-.30, PAR), (-.86, PAR), (-.92, PAR - .06), (-.92, PAR - .24), (-.80, PAR - .28), (-.80, COR - .1)], MAR)
    for run in ([(-T, -Y_WING), (-X_BLOCK, -Y_WING), (-X_BLOCK, -Y_BLOCK), (-X_PORCH, -Y_BLOCK)], [(X_PORCH, -Y_BLOCK), (X_BLOCK, -Y_BLOCK), (X_BLOCK, -Y_WING), (T, -Y_WING)]):
        string_course(w, run)
        foot(w, run)
    if not w.far:
        for s in (-1, 1):
            for x in (16.4, 23.1, 35.4):                                    # parapet blocks over the piers
                w.box((s * x - .8, -Y_WING - .04 + .30, COR), (s * x + .8, -Y_WING + .95, PAR + .06), MAR, .03, ("-z",))
            w.box((s * 12.7 - .85, -Y_BLOCK + .24, COR), (s * 12.7 + .85, -Y_BLOCK + .98, PAR + .06), MAR, .03, ("-z",))
            for x in (16.4, 23.1, 35.4):
                w.light("graze", s * x, -Y_WING - .9, FL + .1, 1500, 2800, (0, .10, 1), 30, 16, "graze")
            for x in (17.72, 21.4, 24.6, 27.55, 30.85, 33.85, 37.05, 40.65):
                w.light("graze", s * x, -Y_WING - .85, STR + .1, 500, 2800, (0, .14, 1), 34, 7, "graze")
            for x in (7.5, 11.45, 12.72):
                w.light("graze", s * x, -Y_BLOCK - 1.2, FL + .1, 1300, 2800, (0, .12, 1), 30, 14, "graze")
    # the roofs behind the parapets, and the round skylights of the galleries
    flat(w, [(-T, -Y_WING + .4), (T, -Y_WING + .4), (T, -TOWER_Y + TOWER_H + .2), (38.0, -TOWER_Y + TOWER_H + .2), (38.0, -16.0), (35.5, -16.0), (35.5, -COURT), (X_CORE, -COURT), (X_CORE, 0), (-X_CORE, 0), (-X_CORE, -COURT), (-35.5, -COURT), (-35.5, -16.0), (-38.0, -16.0), (-38.0, -TOWER_Y + TOWER_H + .2), (-T, -TOWER_Y + TOWER_H + .2)], COR + .05, ROOF)
    flat(w, [(-X_BLOCK, -Y_BLOCK + .4), (X_BLOCK, -Y_BLOCK + .4), (X_BLOCK, -Y_WING + .4), (-X_BLOCK, -Y_WING + .4)], COR + .05, ROOF)
    for s in (-1, 1):
        skylight(w, s * 29.5, -18.6)


def skylight(w, x, y):
    r = 2.65
    with w.at(x, y):
        w.lathe([(r + .15, COR), (r + .15, COR + .7), (r, COR + .75), (r, COR + 3.1), (r + .28, COR + 3.2), (r + .28, COR + 3.45), (r - .1, COR + 3.55), (.001, COR + 3.8)], "memorial_skylight", 48)
        if not w.far:
            for k in range(10):
                with w.at(0, 0, 0, 36 * k):
                    o = op(0, 1.05, COR + 1.0, 1.0, .52)
                    pts = [(px, -r - .02, pz) for px, pz in rim(o)]
                    w.poly(pts[::-1], "landmark_room")
                    w.trim(o, architrave(.13, .10), "memorial_skylight", y=-r + .02)


# ------------------------------------------------------------------ side
def build_side(w):
    """The narrow side: curved walls that sweep in from the towers, two pavilions, and between them a bowed colonnade with a terrace on top."""
    a, r = TOWER_Y - TOWER_H, 8.5                                           # 25.1: inner face of the towers
    yt, yp, yb = 46.5, 38.0, 35.5
    left = [(x, -y) for x, y in arc(-a + r, yt, r, 180, 270, 7)]            # from the tower, bending out of the way, to the pavilion
    right = [(-x, y) for x, y in left[::-1]]
    X = a - r                                                               # 16.6
    full = left + [(-X + .6, -yp), (-X + .6, -yb), (-COURT, -yb), (-COURT, -X_CORE), (COURT, -X_CORE), (COURT, -yb), (X - .6, -yb), (X - .6, -yp)] + right
    for curve in (left, right):
        i = 3
        sheet(w, curve[:i + 1], FL, COR0 + .3)
        sheet(w, curve[i + 1:], FL, COR0 + .3)
        with w.front(curve[i], curve[i + 1]) as L:
            lo, up = op(L / 2, 1.15, 3.4, 2.9), op(L / 2, 1.15, 10.5, 2.7)
            w.wall(0, L, FL, STR0, [lo], ASH, .32, MAR)
            w.wall(0, L, STR0, COR0 + .3, [up], ASH, .32, MAR)
            window(w, lo, TEAK, 3, trim=.16)
            window(w, up, TEAK, 2, trim=.16)
            if not w.far:
                w.box((L / 2 - .9, -.26, 13.55), (L / 2 + .9, .02, 13.8), MAR, .02, ("+y",))
                w.box((L / 2 - .9, -.26, 6.6), (L / 2 + .9, .02, 6.85), MAR, .02, ("+y",))
    lower = left + [(-X + .6, -yp), (-X + .6, -yb), (X - .6, -yb), (X - .6, -yp)] + right
    for s in (-1, 1):
        p, q = (s * (X - .6), -yp), (s * (X - .6), -yb)
        with w.front(*((p, q) if s < 0 else (q, p))) as L:
            w.wall(0, L, FL, COR0 + .3, [], ASH)
        lo, hi = sorted((s * X, s * (X - .6)))
        sheet(w, [(lo, -yp), (hi, -yp)], FL, COR0 + .3)
        lo, hi = sorted((s * COURT, s * (X - .6)))
        with w.at(0, -yb):                                                  # upper face of the pavilion
            o = op(s * 12.6, 1.7, 10.35, 1.9, .85)
            w.wall(lo, hi, STR0, COR0 + .3, [o], ASH, .4, MAR)
            window(w, o, bars=2, deep=.4, trim=.24)
            keystone(w, o, .5, .3, .2, MAR)
            half_columns(w, [s * 14.75, s * 10.45], .56, STR + .25, ARC0, -.34, "ionic")
            if not w.far:
                for x in (s * 14.75, s * 10.45):
                    w.box((x - .42, -.72, STR), (x + .42, .02, STR + .25), MAR, .025, ("+y",))
        p, q = (s * COURT, -yb), (s * COURT, -X_CORE)                      # the wall along the upper court
        with w.front(*((p, q) if s < 0 else (q, p))) as L:
            ops = [op(L * t, 1.2, 10.4, 2.6) for t in (.2, .5, .8)]
            w.wall(0, L, STR0, COR0 + .3, ops, ASH, .32, MAR)
            for o in ops:
                window(w, o, TEAK, 2)
    with w.at(0, -X_CORE):
        o = op(0, 1.6, STR + .02, 2.7)
        w.wall(-COURT, COURT, STR0, COR0 + .3, [o], ASH, .4, MAR, sill=False)
        hang(w, o, .4, .3, style="louvre", leaves=(0, 0), bars=2, wood=TEAK, paint=TEAK)
        w.trim(o, architrave(.22, .10), MAR)
    crown(w, full)
    # lower storey behind the colonnade
    with w.at(0, -yb):
        xs = (-12.4, -7.6, 0, 7.6, 12.4)
        ops = [op(x, 1.6 if x else 2.4, FL, 3.7, .8 if x else 1.2) for x in xs]
        w.wall(-X + .6, X - .6, FL, STR0 + .02, ops, ASH, .5, MAR, sill=False)
        for o in ops:
            w.trim(o, architrave(.20, .10), MAR)
            keystone(w, o, .4, .28, .16, MAR)
            hang(w, o, .5, .6, style="louvre", leaves=(0, 0) if o["x"] else (75, 75), bars=2, wood=TEAK, paint=TEAK)
        for x in (-10.0, -4.4, 4.4, 10.0):
            pilaster(w, x, .7, FL, STR0 - .9, .16, MAR, "", MAR)
    half = X - .6
    big = math.hypot(half, 17.4)
    bow = [(x, y) for x, y in arc(0, -(yp - 17.4), big, 270 - math.degrees(math.asin(half / big)), 270 + math.degrees(math.asin(half / big)), 28)]
    inner = [(x * (1 - 1.0 / big), -(yp - 17.4) + (y + yp - 17.4) * (1 - 1.0 / big)) for x, y in bow]
    string_course(w, left + [(-X + .6, -yp)])
    string_course(w, [(X - .6, -yp)] + right)
    foot(w, left)
    foot(w, right)
    w.sweep(bow, [(.55, FL), (.55, FL + .13), (.53, FL + .15), (.20, FL + .15), (.20, FL + .28), (.18, FL + .30), (-1.35, FL + .30)], MAR)
    # beam, its underside, the deck, the balustrade
    beam = STR0 - .95
    w.sweep(bow, [(-1.0, beam), (.02, beam), (.02, beam + .3), (.07, beam + .32), (.07, beam + .62), (.14, beam + .70), (.14, beam + .78), (.04, beam + .80), (.04, STR0)], MAR)
    w.sweep(bow, band(STR0, STR - STR0, .38), MAR)
    w.sweep(inner[::-1], [(0, beam), (0, STR0 - .12)], MAR)
    poly = inner + [(half, -yb), (-half, -yb)]
    flat(w, poly, STR0 - .14, INSIDE, False)
    flat(w, bow + [(half, -yb), (COURT, -yb), (COURT, -X_CORE), (-COURT, -X_CORE), (-COURT, -yb), (-half, -yb)], STR + .01, FLOOR)
    rail(w, [(x * .996, y * .996) for x, y in bow], STR, 1.05, MAR, .30, 3.42, .13)
    post = column(.74, round(beam - FL - .30, 3), "plain", 0, MAR)
    n = 10
    for i in range(n + 1):
        t = 270 + lerp(-38.6, 38.6, i / n)
        for d in (-1.35, 1.35) if 0 < i < n else ((.6,) if i == 0 else (-.6,)):
            g = math.radians(t + d)
            w.put(post, (big - .5) * math.cos(g), -(yp - 17.4) + (big - .5) * math.sin(g), FL + .30, t + d + 90)
        g = math.radians(t)
        if i % 2 == 1:
            w.light("graze", (big - 1.6) * math.cos(g), -(yp - 17.4) + (big - 1.6) * math.sin(g), FL + .4, 900, 2800, (0, .1, 1), 40, 7, "graze")
    # roof over the curved corner
    for s in (-1, 1):
        flat(w, [(s * a, -yt), (s * a, -37.9), (s * X, -37.9)] + [(s * abs(x), y) for x, y in left[::-1][1:-1]], COR + .05, ROOF)


# ------------------------------------------------------------------ corner tower
def build_tower(w):
    h = TOWER_H
    ring = square(h)
    foot(w, ring, True)
    string_course(w, ring, True)
    w.sweep(ring, band(COR0 + .10, .75, .34), MAR, True)
    w.sweep(ring, [(.02, ARC0 + .1), (.08, ARC0 + .12), (.08, ARC0 + .42), (.02, ARC0 + .44)], MAR, True)
    for k in range(4):
        with w.at(0, 0, 0, 90 * k):
            corner_pier(w, h, 1.75, FL + .6, STR0)
            corner_pier(w, h, 1.72, STR, COR0)
            corner_pier(w, h, 1.66, COR, 20.6, .08)
            with w.at(0, -h):
                door, win = op(0, 1.6, FL, 2.9, .8), op(0, 1.45, 10.5, 2.75)
                w.wall(-h, h, FL, STR0, [door], ASH, .4, MAR, sill=False)
                w.wall(-h, h, STR0, 20.7, [win], ASH, .32, MAR)
                w.trim(door, architrave(.22, .12), MAR)
                hang(w, door, .4, .2, style="louvre", leaves=(0, 0), bars=2, wood=TEAK, paint=TEAK)
                window(w, win, TEAK, 2, trim=.2)
                gable(w, win, "peak")
                if not w.far:
                    for s in (-1, 1):                                       # little doorcase
                        w.put(column(.36, 4.1, "plain", 0, MAR), s * 1.5, -.28, FL + .5)
                        w.box((s * 1.5 - .3, -.62, FL), (s * 1.5 + .3, .02, FL + .5), MAR, .025, ("+y",))
                    w.box((-1.95, -.58, FL + 4.6), (1.95, .02, FL + 5.05), MAR, .04, ("+y",))
                    w.box((-2.1, -.74, FL + 5.05), (2.1, .02, FL + 5.25), MAR, .04, ("+y",))
                    w.put(wreath(.45), 0, -.02, FL + 6.0)
                    rail(w, [(-1.1, -.42), (1.1, -.42)], STR, .95, MAR, .26, 2.2, .10)
                    w.put(ring_window(), 0, 0, 18.75)
                    w.box((-1.55, -.06, STR + .1), (1.55, .02, 10.3), MAR, .03, ("+y",))
                # segmental hood over the round window
                half, rise, z = 3.0, 1.35, 21.42
                r = (half * half + rise * rise) / (2 * rise)
                a0 = math.asin(half / r)
                n = 6 if w.far else 20
                bow = lambda q, up=0: [(q * math.sin(t), z + rise - r + q * math.cos(t) + up) for t in [lerp(-a0, a0, i / n) for i in range(n + 1)]]
                w.prism([(-half, z), (half, z)] + bow(r)[::-1][1:-1], -.10, 1.2, MAR)
                w.prism(bow(r) + bow(r + .30)[::-1], -.62, 1.2, MAR)
                if not w.far:
                    w.prism(bow(r - .12) + bow(r + .02)[::-1], -.34, .3, MAR)
                    w.put(swag(.8), 0, -.12, 22.2)
    w.sweep(ring, cornice(20.6, .85, .72), MAR, True)
    dentils(w, ring + [ring[0]], 20.66, .16, .18, .16, .34, MAR, .08)
    # block over the cornice, pedestals with urns, the open belfry
    flat(w, square(h + .1), 21.45, ROOF)
    sheet(w, square(3.75) + [square(3.75)[0]], 21.4, 24.3)
    w.sweep(square(3.75), band(23.95, .42, .20), MAR, True)
    flat(w, square(3.8), 24.36, ROOF)
    for k in range(4):
        with w.at(0, 0, 0, 90 * k):
            w.box((3.45, -4.75, 21.4), (4.75, -3.45, 23.5), MAR, .04, ("-z",))
            w.box((3.35, -4.85, 23.5), (4.85, -3.35, 23.75), MAR, .04)
            w.put(urn(1.9, MAR), 4.1, -4.1, 23.75)
            belfry_side(w)
    flat(w, square(2.9), 29.0, INSIDE, False)
    w.sweep(square(3.08), [(.0, 28.7), (.06, 28.72), (.06, 28.98), (.12, 29.02), (.12, 29.2), (.05, 29.22)], MAR, True)
    w.sweep(square(3.12), cornice(29.2, .72, .52), MAR, True)
    dentils(w, square(3.12) + [square(3.12)[0]], 29.24, .12, .14, .12, .27, MAR, .06)
    flat(w, square(3.2), 29.93, ROOF)
    for x, y in square(3.0):
        w.put(ball(.24), x, y, 29.95)
    with w.at(0, 0, 0, 22.5):
        w.lathe([(3.05, 29.9), (3.05, 30.25), (2.95, 30.3), (2.75, 30.55), (2.75, 30.75), (2.62, 30.8)], MAR, 8 if not w.far else 24)
    bulb = [(2.60, 30.78), (2.80, 31.2), (2.92, 31.75), (2.92, 32.25), (2.80, 32.75), (2.56, 33.25), (2.20, 33.72), (1.74, 34.12), (1.24, 34.42), (.92, 34.56), (.80, 34.66)]
    w.lathe(bulb, "memorial_dome", 64, wave=lambda t, z: 1 + .016 * max(0, math.cos(8 * t)) ** 24)
    w.lathe([(.95, 34.62), (.98, 34.72), (.90, 34.80), (.62, 34.88), (.55, 35.0), (.52, 35.7), (.60, 35.78), (.84, 35.86), (.86, 35.98), (.74, 36.05), (.60, 36.25), (.34, 36.45), (.14, 36.55), (.10, 36.7), (.20, 36.82), (.10, 36.94), (.07, 37.05), (.21, 37.2), (.21, 37.32), (.09, 37.45), (.001, 37.5)], MAR, 24)
    for k in range(4):
        w.light("graze", 3.4 * math.cos(PI / 2 * k + PI / 4), 3.4 * math.sin(PI / 2 * k + PI / 4), 30.1, 900, 2800, (-math.cos(PI / 2 * k + PI / 4) * .6, -math.sin(PI / 2 * k + PI / 4) * .6, 1), 55, 6, "graze")
        w.light("graze", 5.9 * math.cos(PI / 2 * k), 5.9 * math.sin(PI / 2 * k), FL + .1, 1700, 2800, (-math.cos(PI / 2 * k) * .12, -math.sin(PI / 2 * k) * .12, 1), 34, 20, "graze")


def ball(r):
    return make(f"ball_{int(r * 100)}", lambda b: b.lathe([(r * .7, 0), (r * .7, r * .3), (r * .4, r * .5)] + [(r * math.cos(t), r * 1.45 + r * math.sin(t)) for t in [lerp(-1.1, PI / 2, i / 8) for i in range(9)]], MAR, 16))


def ring_window():
    def near(b):
        with b.at(m=Matrix.Rotation(PI / 2, 4, "X")):
            b.lathe([(1.02, 0), (1.02, .10), (.98, .16), (.82, .17), (.78, .24), (.66, .24), (.62, .16), (.62, .02)], MAR, 40)
            b.lathe([(.63, .03), (.001, .03)], "landmark_room", 32)
        for k in range(4):
            a = PI / 2 * k
            b.box((1.0 * math.cos(a) - .16, -.28, 1.0 * math.sin(a) - .16), (1.0 * math.cos(a) + .16, 0, 1.0 * math.sin(a) + .16), MAR, .03, ("+y",))
        b.box((-.03, -.07, -.62), (.03, -.03, .62), TEAK, .004)
        b.box((-.62, -.07, -.03), (.62, -.03, .03), TEAK, .004)
    return make("ring_window", near, lambda b: b.poly([(.6 * math.cos(-2 * PI * i / 10), -.05, .6 * math.sin(-2 * PI * i / 10)) for i in range(10)][::1], "landmark_room"))


def belfry_side(w):
    z0, z1, h, c = 24.35, 28.75, 3.0, 1.62
    w.box((c, -h, z0), (h, -c, z1), ASH, .03)                               # corner pier, one for each side
    spring, r = 27.0, 1.12
    n = 5 if w.far else 14
    head = [(-r * math.cos(PI * i / n), spring + r * math.sin(PI * i / n)) for i in range(n + 1)]
    w.prism([(-c, z1), (-c, z0 + .02), (-r, z0 + .02)] + head + [(r, z0 + .02), (c, z0 + .02), (c, z1)], -h + .12, -h + .85, ASH, back=True)
    if w.far:
        return
    w.trim(op(0, 2 * r, spring, 0, r), architrave(.22, .12), MAR, y=-h + .12)
    for s in (-1, 1):
        w.box((s * (r + .13) - .16, -h + .02, spring - .22), (s * (r + .13) + .16, -h + .9, spring), MAR, .02)
        for x in (1.95, 2.72):
            w.box((s * x - .30, -h - .55, z0), (s * x + .30, -h + .02, z0 + .42), MAR, .02, ("+y", "-z"))
            w.put(column(.42, 3.95, "plain", 0, MAR), s * x, -h - .26, z0 + .42)
    rail(w, [(-r, -h + .45), (r, -h + .45)], z0, .85, MAR, .25, 2.3, .09, piers=False)


# ------------------------------------------------------------------ small cupola on the middle block
def build_cupola(w):
    a = 2.28                                                                # half width over the flats
    R = a / math.cos(PI / 8)
    oct_ = [(R * math.cos(PI / 8 + PI / 4 * k), R * math.sin(PI / 8 + PI / 4 * k)) for k in range(8)]
    grow = lambda q: [(x * q, y * q) for x, y in oct_]
    sheet(w, grow(1.06) + [grow(1.06)[0]], COR, 20.35)
    w.sweep(grow(1.06), band(20.2, .34, .16), MAR, True)
    flat(w, grow(1.05), 20.53, ROOF)
    half = R * math.sin(PI / 8)
    for k in range(8):
        with w.at(0, 0, 0, 45 * k):
            r, spring = .56, 22.35
            n = 4 if w.far else 10
            head = [(-r * math.cos(PI * i / n), spring + r * math.sin(PI * i / n)) for i in range(n + 1)]
            w.prism([(-half, 23.7), (-half, 20.5), (-r, 20.5)] + head + [(r, 20.5), (half, 20.5), (half, 23.7)], -a, -a + .32, ASH, back=True)
            if not w.far:
                w.trim(op(0, 2 * r, spring, 0, r), architrave(.13, .08), MAR, y=-a)
                rail(w, [(-r, -a + .16), (r, -a + .16)], 20.52, .72, MAR, .2, 2, .06, piers=False)
        x, y = oct_[k]
        w.put(column(.30, 3.05, "plain", 0, MAR), x * 1.035, y * 1.035, 20.52)
        w.put(ball(.17), x * 1.13, y * 1.13, 24.72)
    flat(w, grow(.98), 23.62, INSIDE, False)
    w.sweep(grow(1.05), [(0, 23.55), (.05, 23.57), (.05, 23.8), (.10, 23.84), (.10, 23.98), (.04, 24.0)], MAR, True)
    w.sweep(grow(1.05), cornice(24.0, .62, .42), MAR, True)
    dentils(w, grow(1.05) + [grow(1.05)[0]], 24.04, .10, .12, .10, .22, MAR, .05)
    flat(w, grow(1.2), 24.63, ROOF)
    w.lathe([(2.18, 24.6), (2.18, 24.95), (2.08, 25.0), (2.08, 25.12)], MAR, 40)
    w.lathe([(2.05 * math.cos(t) ** .92, 25.1 + 2.75 * math.sin(t)) for t in [PI / 2 * i / 14 for i in range(13)]] + [(.36, 27.8)], "memorial_dome", 48)
    w.lathe([(.55, 27.72), (.55, 27.86), (.42, 27.92), (.32, 28.0), (.30, 28.5), (.36, 28.55), (.52, 28.62), (.52, 28.72), (.36, 28.82), (.20, 29.0), (.08, 29.1), (.06, 29.2), (.15, 29.34), (.14, 29.46), (.05, 29.56), (.001, 29.62)], MAR, 20)
