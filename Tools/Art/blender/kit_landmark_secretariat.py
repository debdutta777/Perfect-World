"""The old secretariat, "Lal Dighi Secretariat" (RENEWED_CITY.md 8.1). Pivot: middle of the mapped south front, at pavement level.

From the map: the outline, 222 m long, and four courts. Documented (not checked at the source): a 39 m centre with 9.75 m Ionic columns.
From photos of the verandas: red painted brick, cream leafy capitals, arches on small columns, louvred heads, white scrollwork, deep
bracketed cornice. The rhythm of nine parts (pavilion, range, pavilion, range, centre and back) is an estimate: no straight photo exists here.
"""
import math

from mathutils import Matrix

from kit_landmark_lib import PI, along, lerp, make, op, outline
from kit_landmark_parts import (GREEN, IRON_WHITE, RED, TRIM, architrave, band, bar, capital, ceiling_lamp, column, cornice, dentils, figure, hang,
                                keystone, modillion, pilaster, plinth, rail, rustic, scroll_rail, urn, wall_lamp)

LIMEWALL, FLOOR, ROOF = "renew_lime_cream", "renew_oxide_floor", "landmark_roof_terrace"
STONE = "renew_sandstone_cut"
G0, G1, F1, S0, S1, TOP = .45, 6.6, 7.2, 12.5, 17.25, 19.6          # ground floor, its ceiling band, first floor, second floor, columns' top, cornice top
RANGE_Y, PAV_Y = 1.6, .8
STATES = ((0, 0), (0, 0), (0, 0), (32, 32), (78, 78), (0, 78))


def leaves(w):
    return w.pick.choice(STATES)


def veranda(w, x0, x1, y0, y1, z0, z1, doors, floor=FLOOR, lamps=True, lit=.55, step=0):
    """The space behind an arcade: floor, ceiling, back wall with louvred doors, lamps."""
    w.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], floor, (0, 1))
    w.poly([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], LIMEWALL, (0, 1))
    w.wall(x0, x1, z0, z1, doors, LIMEWALL, .25, y=y1)
    w.poly([(x0 + .015, y0, z0), (x0 + .015, y1, z0), (x0 + .015, y1, z1), (x0 + .015, y0, z1)], LIMEWALL, (1, 2))
    w.poly([(x1 - .015, y1, z0), (x1 - .015, y0, z0), (x1 - .015, y0, z1), (x1 - .015, y1, z1)], LIMEWALL, (1, 2))
    for i, o in enumerate(doors):
        hang(w, o, y1 + .25, lit, style="louvre", leaves=leaves(w), bars=2, wood="renew_paint_white")
        if lamps and not w.far and i % 2 == 0:
            ceiling_lamp(w, o["x"], (y0 + y1) / 2, z1, .9)


def arch_head(o, mat=GREEN):
    """Fixed louvres in the head of a veranda arch, with a cut-wood valance under them."""
    a, b, n = o["w"] / 2, o["rise"], 9

    def near(m):
        for i in range(n):
            z = .06 + i * (b - .1) / n
            half = a * math.sqrt(max(0, 1 - (z / b) ** 2)) - .02
            if half > .08:
                m.poly([(-half, -.03, z - .03), (half, -.03, z - .03), (half, .05, z + .06), (-half, .05, z + .06)], mat)
                m.poly([(half, -.03, z - .045), (-half, -.03, z - .045), (-half, .05, z + .045), (half, .05, z + .045)], mat)
                m.poly([(-half, -.03, z - .045), (half, -.03, z - .045), (half, -.03, z - .03), (-half, -.03, z - .03)], mat)
        m.box((-a, -.05, -.04), (a, .05, .05), "renew_iron_white", .008)
        k = 15
        for i in range(k):
            x0, x1 = lerp(-a, a, i / k), lerp(-a, a, (i + 1) / k)
            m.prism([(x0 + .008, -.12), ((x0 + x1) / 2, -.24), (x1 - .008, -.12), (x1 - .008, -.03), (x0 + .008, -.03)], -.02, .0, "renew_iron_white", back=True)
        for s in (-1, 1):
            m.box((s * a * .45 - .025, -.045, 0), (s * a * .45 + .025, .045, b * .86), mat, .005)
    return make(f"archhead_{int(a * 200)}", near)


def bands(w, path, parapet=True, middle=True):
    """Every horizontal line of the front, run round one projecting or receding part."""
    w.sweep(path, [(.16, 0), (.16, .36), (.10, .42), (0, G0)], STONE)
    w.sweep(path, band(G1, F1 - G1, .28), TRIM)
    if middle:
        w.sweep(path, band(S0 - .55, .22, .16), TRIM)
        w.sweep(path, band(S0 - .08, .28, .22), TRIM)
    w.sweep(path, [(0, S1), (.02, S1), (.10, S1 + .02), (.10, S1 + .28), (.15, S1 + .3), (.15, S1 + .58), (.24, S1 + .66), (.24, S1 + .72), (.06, S1 + .74), (.06, S1 + 1.32)], TRIM)
    w.sweep(path, cornice(S1 + 1.32, TOP - S1 - 1.32, .95), TRIM)
    dentils(w, path, S1 + 1.36, .13, .16, .20, .26, TRIM)
    if not w.far:
        for x, y, yaw in along(path, .92, .46):
            w.put(modillion(.2, .36, .62), x, y, S1 + 1.36, yaw)
    if parapet:
        rail(w, [(x, y + .25) for x, y in path], TOP + .02, 1.2, TRIM, .32, 3.656)


def range_(w, x0, n, s=3.65625):
    L = n * s
    with w.at(x0, RANGE_Y):
        mid = [(i + .5) * s for i in range(n)]
        ground = [op(x, 2.25, G0, 3.55, 1.12) for x in mid]
        w.wall(0, L, 0, G1, ground, RED, .6, TRIM)
        for o in ground:
            w.trim(o, architrave(.30, .10), TRIM)
            keystone(w, o, .62, .34)
        for i in range(n + 1):
            x = min(max(i * s, .3), L - .3)
            a, b = (0, .46) if i == 0 else (L - .46, L) if i == n else (x - .38, x + .38)
            rustic(w, a, b, G0, 4.0, RED, .52, .07)
            if not w.far:
                w.box((x - .45, -.13, 4.0), (x + .45, .02, 4.26), TRIM, .03, ("+y",))
        veranda(w, 0, L, .6, 3.4, G0, G1 - .25, [op(x, 1.5, G0, 3.2) for x in mid])
        first = [op(x, 1.7, 8.25, 2.15, .40) for x in mid]
        w.wall(0, L, G1, S0, first, RED, .42, TRIM)
        for i, o in enumerate(first):
            w.trim(o, architrave(.26, .11), TRIM)
            keystone(w, o, .50, .30)
            if not w.far:
                w.box((o["x"] - 1.2, -.24, 8.0), (o["x"] + 1.2, .02, 8.25), TRIM, .03, ("+y",))
                for q in (-1, 1):
                    w.put(modillion(.16, .30, .18), o["x"] + q * .92, 0, 7.68)
                w.box((o["x"] - 1.0, -.06, 7.36), (o["x"] + 1.0, .02, 7.62), TRIM, .02, ("+y",))
            hang(w, o, .42, .34, wood="renew_paint_white", bars=3)
            if not w.far:                                          # a plaque of scrollwork and a boss between the storeys
                w.box((o["x"] - 1.0, -.07, 12.02), (o["x"] - .34, .02, 12.36), TRIM, .03, ("+y",))
                w.box((o["x"] + .34, -.07, 12.02), (o["x"] + 1.0, .02, 12.36), TRIM, .03, ("+y",))
                with w.at(m=Matrix.Translation((o["x"], -.02, 12.19)) @ Matrix.Rotation(PI / 2, 4, "X")):
                    w.lathe([(.17, 0), (.17, .05), (.12, .09), (.001, .11)], TRIM, 16)
        second = [op(x, 2.05, 12.95, 2.05, 1.02) for x in mid]
        w.wall(0, L, S0, S1, second, RED, .6, TRIM)
        for o in second:
            w.trim(op(o["x"], o["w"], o["z"] + o["h"], 0, o["rise"]), architrave(.24, .10), TRIM)
            keystone(w, o, .42, .28)
            w.put(scroll_rail(2.05), o["x"], .16, 12.95)
            w.put(arch_head(o), o["x"], .30, 15.0)
            if not w.far:
                for q in (-1, 1):                                  # little columns' heads carry the arch
                    w.put(capital(.34), o["x"] + q * 1.2, .04, 14.62)
                    w.box((o["x"] + q * 1.2 - .15, -.10, 12.78), (o["x"] + q * 1.2 + .15, .02, 14.64), RED, .015, ("+y",))
        veranda(w, 0, L, .6, 3.4, S0 + .02, S1 - .15, [op(x, 1.4, S0 + .02, 2.7) for x in mid])
        for i in range(n + 1):
            x = min(max(i * s, .37), L - .37)
            if not w.far:
                w.box((x - .36, -.09, F1), (x + .36, .02, 11.95), RED, .02, ("+y",))
                w.box((x - .42, -.14, 11.55), (x + .42, .02, 11.8), TRIM, .03, ("+y",))
            pilaster(w, x, .66, S0 + .12, S1, .16, RED)
        bands(w, [(0, 0), (L, 0)])
        for i in range(0, n + 1, 2):
            w.put(urn(1.05), min(max(i * s, .3), L - .3), .25, TOP + 1.24)
        for i in range(n):
            if i % 2 == 1:
                w.light("graze", mid[i] + s / 2, -.30, F1 + .1, 900, 2700, (0, .12, 1), 34, 14, "graze")
            w.light("graze", mid[i] + s / 2 if i < n - 1 else mid[i], -1.4, .15, 1500, 2700, (0, .16, 1), 36, 18, "graze")


def pediment(w, x0, x1, z, rise, y, deep=1.0, field=RED, relief=False):
    """A triangular gable standing on the cornice, its front wall at depth y."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    w.prism([(x0, z), (x1, z), (mid, z + rise)], y, y + 1.2, field, back=True)
    ang = math.atan2(rise, half)
    for t0, t1, out in ((-.02, .22, .30), (.20, .34, .62), (.32, .56, .85)):
        for s in (-1, 1):
            c = (t0 + t1) / 2
            p, q = (mid + s * (half + .35), z - .15 + c), (mid, z + rise + c + .02)
            p, q = (p, q) if s < 0 else (q, p)
            bar(w, p, q, (t1 - t0) / 2 * math.cos(ang), y - out, y + 1.2, TRIM)
    if relief and not w.far:
        # a sheaf of rice between two rivers: plain work, no emblem
        for i in range(-6, 7):
            a = i * .11
            top = rise * .60 - abs(i) * .075
            pts = [(mid + math.sin(a) * top * t * t * 1.1, y - .10, z + .45 + top * t) for t in (0, .3, .55, .8, 1)]
            w.tube(pts, [.05, .05, .055, .09, .03], TRIM, 7)
        w.box((mid - .42, y - .22, z + .45 + rise * .22), (mid + .42, y, z + .45 + rise * .30), TRIM, .04, ("+y",))
        for s in (-1, 1):
            for k in range(4):
                reach = half * (.66 - .14 * k)
                pts = [(mid + s * (1.3 + (reach - 1.3) * t), y - .06, z + .42 + k * .42 + .13 * math.sin(t * reach * 1.9 + k)) for t in [j / 22 for j in range(23)]]
                w.tube(pts, .06, TRIM, 6)


def pavilion(w, x0, width, bays, who, tall=True):
    s = width / bays
    y = PAV_Y
    with w.at(x0, 0):
        mid = [(i + .5) * s for i in range(bays)]
        cap_w = min(2.7, s * .52)
        ground = [op(x, cap_w, G0, 3.4, cap_w / 2) for x in mid]
        w.wall(0, width, 0, G1, ground, RED, .8, TRIM, y=y)
        first = [op(x, cap_w * .86, 8.2, 2.5, 0) for x in mid]
        w.wall(0, width, G1, S0, first, RED, .42, TRIM, y=y)
        second = [op(x, cap_w * .86, 12.9, 2.1, cap_w * .43) for x in mid]
        w.wall(0, width, S0, S1 + .1, second, RED, .42, TRIM, y=y)
        with w.at(0, y):
            for o in ground:
                w.trim(o, architrave(.36, .13), TRIM)
                keystone(w, o, .7, .4)
            for o in first:
                w.trim(o, architrave(.26, .12), TRIM)
                hang(w, o, .42, .5, wood="renew_paint_white", bars=3)
                if not w.far:                                      # a small gable over each first-floor window
                    a, t = o["w"] / 2 + .45, 10.98
                    w.box((o["x"] - a, -.30, t), (o["x"] + a, .02, t + .18), TRIM, .03, ("+y",))
                    w.prism([(o["x"] - a, t + .18), (o["x"] + a, t + .18), (o["x"], t + .82)], -.12, 0, RED)
                    for q in (-1, 1):
                        p = [(o["x"] - a - .04, t + .2), (o["x"], t + .86)] if q < 0 else [(o["x"], t + .86), (o["x"] + a + .04, t + .2)]
                        bar(w, *p, .08, -.30, 0, TRIM)
                    w.box((o["x"] - a, -.26, 7.95), (o["x"] + a, .02, 8.2), TRIM, .03, ("+y",))
            for o in second:
                w.trim(o, architrave(.26, .12), TRIM)
                keystone(w, o, .5, .32)
                hang(w, o, .42, .5, wood="renew_paint_white", bars=2)
                if not w.far:
                    w.box((o["x"] - o["w"] / 2 - .3, -.24, 12.66), (o["x"] + o["w"] / 2 + .3, .02, 12.9), TRIM, .03, ("+y",))
            veranda(w, 0, width, .8, 3.2, G0, G1 - .25, [op(x, 1.8, G0, 3.3) for x in mid])
        col = column(.86, S1 - F1 - .55, "corinth", 0, TRIM)
        for i in range(bays + 1):
            for d in ((-.62, .62) if 0 < i < bays else (.55,) if i == 0 else (-.55,)):
                x = i * s + d
                if not w.far:
                    w.box((x - .60, -.18, F1), (x + .60, y + .05, F1 + .55), TRIM, .03, ("+y",))
                w.put(col, x, .36, F1 + .55)
            x = min(max(i * s, .75), width - .75)
            rustic(w, x - (.95 if 0 < i < bays else .7), x + (.95 if 0 < i < bays else .7), G0, G1 - .05, RED, .56, .74, y)
            w.light("graze", x, -1.6, .15, 3200, 2700, (0, .14, 1), 34, 24, "graze")
            w.light("graze", x, -.12, F1 + .7, 1100, 2700, (0, .10, 1), 40, 12, "graze")
        for yaw, px in ((-90, 0), (90, width)):                    # the sides that stand out past the ranges
            with w.at(px, RANGE_Y + .02 if yaw < 0 else y, 0, yaw):
                w.wall(0, RANGE_Y - y + .02, 0, TOP, [], RED)
        path = [(0, RANGE_Y), (0, 0), (width, 0), (width, RANGE_Y)]
        w.sweep([(0, RANGE_Y), (0, .1), (width, .1), (width, RANGE_Y)], [(.10, 0), (.10, .36), (.04, .42), (0, G0)], STONE)
        w.poly([(0, 0, F1), (width, 0, F1), (width, y + .1, F1), (0, y + .1, F1)], TRIM, (0, 1))   # the ledge the columns stand on
        w.sweep([(0, y), (width, y)], band(S0 - .5, .4, .16), TRIM)
        w.poly([(0, y + .1, S1 + .01), (width, y + .1, S1 + .01), (width, 0, S1 + .01), (0, 0, S1 + .01)], TRIM, (0, 1))
        w.poly([(0, y + .1, G1), (width, y + .1, G1), (width, 0, G1), (0, 0, G1)], TRIM, (0, 1))
        bands(w, path, False, False)
        # attic, gable, figures
        z = TOP + .02
        mid_x, side = width / 2, width * .5 - .55
        w.sweep([(0, 8), (0, .35), (width, .35), (width, 8)], [(.0, z), (.0, z + 1.9)], RED)
        w.sweep([(0, 8), (0, .35), (width, .35), (width, 8)], band(z + 1.9, .5, .3), TRIM)
        w.poly([(0, .35, z + 2.4), (width, .35, z + 2.4), (width, 8, z + 2.4), (0, 8, z + 2.4)], ROOF, (0, 1))
        with w.at(width, 8, 0, 180):
            w.wall(0, width, z - .02, z + 2.4, [], RED)
        pediment(w, mid_x - side * .62, mid_x + side * .62, z + 2.3, 2.5, .3)
        with w.at(mid_x, .5):
            w.box((-.6, -.55, z + 4.8), (.6, .55, z + 5.45), TRIM, .04)
            w.put(figure(who), 0, 0, z + 5.45, group="figure")
        for x in (.6, width - .6):
            w.box((x - .42, -.02, z + 2.3), (x + .42, .82, z + 3.0), TRIM, .03)
            w.put(urn(1.5), x, .4, z + 3.0)


def centre(w, x0):
    width, bays = 39.0, 7
    s = width / bays
    yw = 4.6
    with w.at(x0, 0):
        mid = [(i + .5) * s for i in range(bays)]
        ground = [op(x, 3.0, G0, 3.1, 1.5) for x in mid]
        w.wall(0, width, 0, G1, ground, RED, .8, TRIM, y=.35)
        with w.at(0, .35):
            for i, o in enumerate(ground):
                w.trim(o, architrave(.36, .13), TRIM)
                keystone(w, o, .72, .42)
        veranda(w, 0, width, 1.15, 5.4, G0, G1 - .2, [op(x, 2.3, G0, 3.6) for x in mid], "renew_marble_white", lit=.8)
        for i in range(bays + 1):
            x = min(max(i * s, .85), width - .85)
            a, b = (0, .88) if i == 0 else (width - .88, width) if i == bays else (x - .85, x + .85)
            rustic(w, a, b, G0, G1 - .05, RED, .56, .10, .35)
            if 0 < i < bays:
                wall_lamp(w, x, .25, 3.6, s=.36)
        # the great veranda: free columns, two storeys of windows behind them
        w.poly([(0, 0, F1), (width, 0, F1), (width, yw, F1), (0, yw, F1)], "renew_marble_white", (0, 1))
        w.poly([(0, yw, S1 + .01), (width, yw, S1 + .01), (width, 0, S1 + .01), (0, 0, S1 + .01)], LIMEWALL, (0, 1))
        tall = [op(x, 1.9, F1 + .05, 2.9, .95) for x in mid]
        upper = [op(x, 1.7, 13.1, 2.4, 0) for x in mid]
        w.wall(0, width, F1, 12.2, tall, RED, .42, TRIM, y=yw)
        w.wall(0, width, 12.2, S1 + .03, upper, RED, .42, TRIM, y=yw)
        with w.at(0, yw):
            for o in tall:
                w.trim(o, architrave(.28, .12), TRIM)
                keystone(w, o, .55, .34)
                hang(w, o, .42, .8, wood="renew_paint_white", bars=3)
            w.sweep([(0, 0), (width, 0)], band(12.2, .35, .2), TRIM)
            for o in upper:
                w.trim(o, architrave(.24, .10), TRIM)
                hang(w, o, .42, .6, style="louvre", leaves=leaves(w), wood="renew_paint_white", bars=2)
            for i in range(bays + 1):
                pilaster(w, min(max(i * s, .5), width - .5), .8, F1, S1, .2, TRIM, "ionic")
        for yaw, px, py in ((-90, 0, RANGE_Y + .02), (90, width, .35)):
            with w.at(px, py, 0, yaw):
                w.wall(0, RANGE_Y - .33, 0, G1, [], RED)
        for x, turn in ((0, 1), (width, -1)):                      # end walls of the great veranda, both faces
            w.box((x if turn > 0 else x - .7, .15, F1), (x + .7 if turn > 0 else x, yw + .1, S1), TRIM, .03)
        col = column(1.08, 9.75, "ionic", 24, TRIM)
        assert abs(F1 + .3 + 9.75 - S1) < 1e-6
        for i in range(bays + 1):
            x = min(max(i * s, 1.35), width - 1.35)
            if not w.far:
                w.box((x - .78, .08, F1), (x + .78, 1.68, F1 + .3), TRIM, .03)
            w.put(col, x, .88, F1 + .3)
            w.light("graze", x, 1.9, F1 + .2, 1900, 2700, (0, .10, 1), 40, 14, "graze")
            w.light("graze", x, -1.9, .15, 3600, 2700, (0, .13, 1), 32, 26, "graze")
        for i in range(bays):
            a, b = max(i * s, 1.35) + .8, min((i + 1) * s, width - 1.35) - .8
            rail(w, [(a, .88), (b, .88)], F1, 1.0, TRIM, .28, 9, .13, piers=False)
            if i % 2 == 0:
                ceiling_lamp(w, mid[i], 2.8, S1, 3.6, lumens=2200)
        path = [(0, RANGE_Y), (0, 0), (width, 0), (width, RANGE_Y)]
        w.poly([(0, 1.2, G1), (width, 1.2, G1), (width, 0, G1), (0, 0, G1)], TRIM, (0, 1))
        bands(w, path, False, False)
        # attic block behind, gable over the five middle bays
        z = TOP + .02
        w.sweep([(0, 12), (0, 1.9), (width, 1.9), (width, 12)], [(0, z), (0, z + 2.7)], RED)
        w.sweep([(0, 12), (0, 1.9), (width, 1.9), (width, 12)], cornice(z + 2.7, .7, .5), TRIM)
        w.poly([(0, 1.9, z + 3.4), (width, 1.9, z + 3.4), (width, 12, z + 3.4), (0, 12, z + 3.4)], ROOF, (0, 1))
        with w.at(width, 12, 0, 180):
            w.wall(0, width, z - .02, z + 3.4, [], RED)
        pediment(w, s, width - s, z, 4.9, .25, relief=True)
        rail(w, [(.3, .3), (s - .5, .3)], z, 1.2, TRIM, .32, 2.4)
        rail(w, [(width - s + .5, .3), (width - .3, .3)], z, 1.2, TRIM, .32, 2.4)
        with w.at(width / 2, .7):
            w.box((-.95, -.8, z + 4.7), (.95, .8, z + 5.6), TRIM, .05)
            w.put(figure("scholar"), 0, 0, z + 5.6, group="figure", scale=3.1 / 2.6)
        for x, who, yaw in ((s + .4, "weaver", 0), (width - s - .4, "boatwoman", 0)):
            w.box((x - .7, -.1, z), (x + .7, 1.2, z + 1.5), TRIM, .04)
            w.put(figure(who), x, .55, z + 1.5, yaw, group="figure")


def side_front(w, p, q, bay=4.4):
    """The other three sides: the same brick and lines, plainer windows."""
    with w.front(p, q) as L:
        n = max(1, round(L / bay))
        s = L / n
        mid = [(i + .5) * s for i in range(n)]
        for z0, z1, o in ((0, G1, lambda x: op(x, 1.7, 1.2, 2.6, .85)), (G1, S0, lambda x: op(x, 1.5, 8.2, 2.4, .35)), (S0, S1 + .1, lambda x: op(x, 1.5, 13.2, 2.2, .75))):
            ops = [o(x) for x in mid]
            w.wall(0, L, z0, z1, ops, RED, .35, TRIM)
            for a in ops:
                w.trim(a, architrave(.22, .08), TRIM)
                hang(w, a, .35, .3, style="louvre", leaves=leaves(w), wood="renew_paint_white", bars=2)
                if not w.far:
                    w.box((a["x"] - a["w"] / 2 - .25, -.16, a["z"] - .2), (a["x"] + a["w"] / 2 + .25, .02, a["z"]), TRIM, .02, ("+y",))
        path = [(0, 0), (L, 0)]
        w.sweep(path, [(.12, 0), (.12, .72), (.06, .82), (0, .88)], TRIM)
        w.sweep(path, band(G1, .5, .2), TRIM)
        w.sweep(path, band(S0 - .3, .3, .16), TRIM)
        w.sweep(path, [(.05, S1), (.05, S1 + 1.32)], TRIM)
        w.sweep(path, cornice(S1 + 1.32, TOP - S1 - 1.32, .7), TRIM)
        dentils(w, path, S1 + 1.36, .16, .2, .3, .55, TRIM)
        w.sweep(path, [(-.1, TOP), (-.1, TOP + 1.1), (-.05, TOP + 1.1), (-.05, TOP + 1.25), (-.5, TOP + 1.25), (-.5, TOP)], RED)


def entrance(w, x, wide):
    """Three low steps before an open arch, inside the width of the pavement."""
    for i in range(3):
        w.box((x - wide / 2 - .3 * (2 - i), -1.05 + .33 * i, 0), (x + wide / 2 + .3 * (2 - i), .02, .15 * (i + 1)), STONE, .015, ("+y", "-z"))


def build_secretariat(w):
    ring = outline("secretariat")
    west, east = (-103.61, 39.83), (103.6, -39.82)
    with w.front(west, east) as L:
        k = L / 222.0
        with w.at(scale=(k, 1, 1)):
            at = 0.0
            for i, (kind, width, extra) in enumerate((("p", 18, "mason"), ("r", 8, None), ("p", 15, "weaver"), ("r", 8, None), ("c", 39, None), ("r", 8, None), ("p", 15, "boatwoman"), ("r", 8, None), ("p", 18, "scholar"))):
                w.section(f"front{i + 1}")
                if kind == "p":
                    pavilion(w, at, width, 3, extra)
                elif kind == "r":
                    range_(w, at, width)
                    width = width * 3.65625
                else:
                    centre(w, at)
                    with w.at(at + width / 2):
                        entrance(w, 0, 9.0)
                at += width
    i0 = min(range(len(ring)), key=lambda i: math.dist(ring[i], east))
    path = ring[i0:] + ring[:i0]
    for i, j in ((0, 1), (-1, -2)):                                # the end walls start where the end blocks' own walls stand
        t = PAV_Y / math.dist(path[i], path[j])
        path[i] = (lerp(path[i][0], path[j][0], t), lerp(path[i][1], path[j][1], t))
    for n, (p, q) in enumerate(zip(path, path[1:])):
        w.section(f"side{n + 1}")
        side_front(w, p, q)
    w.section("roof")
    holes = [outline("secretariat", r)[::-1] for r in range(1, 5)]
    # the sheet starts behind the set-back ranges; the forward blocks have roofs of their own
    back = [(x + .3588 * (RANGE_Y + .4), y + .9334 * (RANGE_Y + .4)) if min(math.dist((x, y), west), math.dist((x, y), east)) < .1 else (x, y) for x, y in ring]
    w.poly([(x, y, TOP + .01) for x, y in back], ROOF, (0, 1), [[(x, y, TOP + .01) for x, y in h] for h in holes])
    for h in holes:
        for p, q in zip(h, h[1:] + h[:1]):
            with w.front(p, q) as L:
                n = max(1, round(L / 4.0))
                for z0, z1, o in ((0, G1, (2.4, .4, 3.4, 1.2)), (G1, S0, (2.4, 7.6, 3.0, .5)), (S0, TOP, (2.4, 13.0, 2.6, .9))):
                    ops = [op((i + .5) * L / n, o[0], o[1], o[2], o[3]) for i in range(n)]
                    w.wall(0, L, z0, z1, ops, RED, .5, TRIM)
                    for a in ops:
                        w.poly([(a["x"] - 1.3, .5, a["z"] - .1), (a["x"] + 1.3, .5, a["z"] - .1), (a["x"] + 1.3, .5, a["z"] + a["h"] + a["rise"] + .1), (a["x"] - 1.3, .5, a["z"] + a["h"] + a["rise"] + .1)], "landmark_room")
                w.sweep([(0, 0), (L, 0)], band(G1, .4, .2), TRIM)
                w.sweep([(0, 0), (L, 0)], band(S0 - .3, .3, .16), TRIM)
                w.sweep([(0, -.02), (L, -.02)], [(.12, TOP - .2), (.12, TOP + .7), (-.2, TOP + .7), (-.2, TOP)], TRIM)
        # 2042: a thin glass roof over each court, below the parapet
        loop = h[::-1]
        cx, cy = sum(p[0] for p in loop) / len(loop), sum(p[1] for p in loop) / len(loop)
        for p, q in zip(loop, loop[1:] + loop[:1]):
            w.tube([(p[0], p[1], TOP + .72), (cx, cy, TOP + 1.25)], .06, "renew_iron_white", 6)
            for t in (.25, .5, .75):
                w.tube([(lerp(p[0], q[0], t), lerp(p[1], q[1], t), TOP + .72), (cx, cy, TOP + 1.25)], .035, "renew_iron_white", 5)
        w.put(make(f"glasscourt_{int(abs(cx))}", lambda b, loop=loop, cx=cx, cy=cy: [b.poly([(p[0], p[1], TOP + .74), (q[0], q[1], TOP + .74), (cx, cy, TOP + 1.27)], "renew_glass_old", (0, 1)) for p, q in zip(loop, loop[1:] + loop[:1])]), group="glass")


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
