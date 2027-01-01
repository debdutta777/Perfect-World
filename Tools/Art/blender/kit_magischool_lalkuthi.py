"""Lalkuthi Government School, 2042: the best public school of the city. A tower of stacked learning gardens stands behind a small old
red gatehouse; two curved wings hold the court with the heart spire. All positions come from the core's campus plan."""
import math
import random

import numpy as np

import kit_magischool as S
from kit_magischool_lib import TAU, Kit, T, bezier, offset, place, smooth, walk

A, B, CX, CY = 34.0, 22.0, 150.0, 156.0  # the tower's oval in the plan
FH, FLOORS, Z0 = 4.0, 8, 0.45
N = 220


def _wrap(a):
    return (a + math.pi) % TAU - math.pi


def ring(f, share=1.0, deck=False, notch=1.0):
    """The tower's outline at one floor. Decks swell and turn a little from floor to floor, so gardens get sun and rain; the south
    face opens in a tall cleft with the lifts."""
    a = np.arange(N) / N * TAU
    r = np.full(N, share)
    if deck:
        r = r + .075 * np.sin(2 * a + f * .62 + .5) + .035 * np.sin(3 * a - f * .8) + .03
        r *= 1.0 - .012 * f
    gap = np.abs(_wrap(a + math.pi / 2))
    half = .22 if deck else .27
    r = r * (1 - notch * .66 * (1 - smooth(half * .72, half * 1.30, gap)))
    return np.c_[CX + A * r * np.cos(a), CY + B * r * np.sin(a)]


def tower(plants):
    k = Kit(21)
    rnd = random.Random(5)
    for f in range(FLOORS + 1):
        z = Z0 + f * FH
        deck = ring(f, deck=True)
        k.plate(deck, z - .55, z, "ms_paving" if f == 0 else "ms_timber", "ms_ceramic_edge", "ms_bamboo", [(-.14, 0), (0, .10), (.05, .45), (-.12, .78), (-.9, 1)])
        k.bar(np.c_[offset(deck, .055), np.full(N, z - .36)], .03, .05, "ms_teal" if f in (2, 5, 8) else "ms_bronze", closed=True)
        if f:
            rail = offset(deck, -.34)
            k.band(rail, z, z + 1.06, "ms_glass_rail", closed=True)
            k.tube(np.c_[rail, np.full(N, z + 1.09)], .03, "ms_bronze", 6, True)
        if f == FLOORS:
            break
        glass = ring(f, .77)
        top = z + FH - .55
        if f == 0:
            glass = ring(f, .62)
        k.band(glass, z, top, "ms_glass_line" if f % 3 == 1 else "ms_glass", closed=True)
        for q in (.02, 2.55, FH - .62):
            k.bar(np.c_[glass, np.full(N, z + q)], .08, .10, "ms_bronze", closed=True)
        for p, ang, _ in walk(glass, 1.6, True):
            k.box((*p, (z + top) / 2), (.05, .16, top - z), "ms_bronze", ang, .012)
        core = ring(f, .40)
        k.band(core, z, top, "ms_bamboo_v", closed=True)
        for s in (.50, .66 if f else .56):
            k.bar(np.c_[ring(f, s), np.full(N, top - .06)], .22, .05, "ms_warm_soft", closed=True)
        a = np.arange(26) / 26 * TAU + f * .05
        for b in a:  # classroom walls between core and glass
            if abs(_wrap(b + math.pi / 2)) < .36 or f == 0:
                continue
            p0, p1 = (np.array([CX + A * s * math.cos(b), CY + B * s * math.sin(b)]) for s in (.40, .755))
            c, d = (p0 + p1) / 2, p1 - p0
            k.box((*c, (z + top) / 2), (np.linalg.norm(d), .16, top - z), "ms_wall" if int(b * 10) % 3 else "ms_bamboo", math.atan2(d[1], d[0]), .02)
            k.box((*(p0 + d * .55), z + .74), (np.linalg.norm(d) * .5, 2.6, .06), "ms_bamboo", math.atan2(d[1], d[0]), .02)
        # The sun side: ceramic blades and lattice screens take turns with the open gardens.
        skin = ring(f, .90 if f else .80, deck=False)
        for p, ang, s in walk(skin, 1.12, True):
            b = _wrap(math.atan2((p[1] - CY) / B, (p[0] - CX) / A))
            if abs(_wrap(b + math.pi / 2)) < .40 or f == 0:
                continue
            w = math.sin(2 * b + f * .62 + .5)
            if w < .05:
                place(S.once("fin", S.fin), T(*p, z, ang + math.pi / 2 - .55))
        for p, ang, s in walk(skin, 3.1, True):
            b = _wrap(math.atan2((p[1] - CY) / B, (p[0] - CX) / A))
            w = math.sin(2 * b + f * .62 + .5)
            if abs(_wrap(b + math.pi / 2)) > .42 and f and .05 <= w < .52 and (int(s * 40) + f) % 3:
                place(S.once("screen_lotus", lambda: S.screen("lotus")), T(*p, z, ang, (.98, 1, 1)))
        for i in range(30 if f else 26):  # columns stand in one line from the ground to the crown
            b = TAU * (i + .5) / (30 if f else 26)
            if abs(_wrap(b + math.pi / 2)) < .30:
                continue
            p = np.array([CX + A * .85 * math.cos(b), CY + B * .85 * math.sin(b)])
            if f:
                k.tube([(*p, z), (*p, z + FH - .5)], .16, "ms_ceramic_edge", 12)
            else:
                for d in (-.05, .05):  # the open ground floor stands on branching columns
                    q = np.array([CX + A * .87 * math.cos(b + d), CY + B * .87 * math.sin(b + d)])
                    k.tube(bezier([(*p, z), (*p, z + 1.6), (*q, z + FH - .5)], 9), .19, "ms_bronze", 12, scale=np.linspace(1.2, .75, 9))
        if f:
            lip = offset(deck, -1.0)
            for p, ang, s in walk(lip, 1.7, True):
                b = _wrap(math.atan2((p[1] - CY) / B, (p[0] - CX) / A))
                w = math.sin(2 * b + f * .62 + .5)
                if abs(_wrap(b + math.pi / 2)) > .30 and (w > -.45 or rnd.random() < .5):
                    plants.append(((*p, z), ang, w > .55))
    # The cleft: lift discs on light guides, and garden bridges that cross at every other floor.
    for i, (dx, fl) in enumerate(((-2.3, 1), (2.3, 4), (-2.3, 6), (2.3, 2))):
        place(S.once("lift_disc", S.disc_lift), T(CX + dx, CY - B * .50 + (i // 2) * 3.4, Z0 + fl * FH + (1.4 if i % 2 else .0)))
    for i, dx in enumerate((-2.3, 2.3)):
        for y in (CY - B * .50, CY - B * .50 + 3.4):
            for q in range(3):
                b = TAU * q / 3 + .5
                k.tube([(CX + dx + 1.86 * math.cos(b), y + 1.86 * math.sin(b), Z0), (CX + dx + 1.86 * math.cos(b), y + 1.86 * math.sin(b), Z0 + FLOORS * FH)], .035, "ms_teal", 6)
    for f in (2, 4, 6):
        place(S.bridge((CX - 7.2, CY - B * .70), (CX + 7.2, CY - B * .70), Z0 + f * FH + .02, 2.6, .25).mesh(f"SM_magischool_cleft_bridge_{f}"))
    # Seed lamps in the open ground floor
    for i in range(14):
        b = TAU * i / 14
        k.ball((CX + A * .72 * math.cos(b), CY + B * .72 * math.sin(b), Z0 + 2.75), .22, "ms_warm")
    crown(k)
    k.put("SM_magischool_lalkuthi_tower")


def crown(k):
    """Two leaves rise from the back of the tower and open towards the city; rain runs down their stems into the gardens."""
    z = Z0 + FLOORS * FH
    for s in (-1, 1):
        stem = bezier([(CX + s * 22, CY + 25, z + 3.0), (CX + s * 31, CY + 8, z + 5.0), (CX + s * 20, CY - 16, z + 8.5), (CX + s * 4.5, CY - 33, z + 21.0)], 56)
        t = np.gradient(stem, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        side = np.cross(t, (0, 0, 1))
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        up = np.cross(side, t)
        u = np.linspace(0, 1, 56)
        half = 13.5 * np.sin(math.pi * np.clip(u * .97 + .03, 0, 1) ** .82) ** .72 + .15
        V = np.linspace(-1, 1, 25)
        at = lambda v, d=0.0: stem + side * (half * v)[:, None] + up * (-(v * v) * half * .20 + .55 * abs(v) ** 4 + d)[:, None]
        P = np.stack([at(v) for v in V])
        k.shell(P, .42, "ms_ceramic", "ms_bamboo_pale", "ms_ceramic_edge", taper=np.stack([np.full(56, 1 - .7 * abs(v) ** 2) for v in V]))
        k.bar(at(0, .10), .55, .22, "ms_bronze")
        k.bar(at(0, .24), .16, .06, "ms_teal")
        for v0, v1 in ((-.80, -.52), (-.44, -.12), (.12, .44), (.52, .80)):
            Q = np.stack([at(v, .08)[8:-9] for v in np.linspace(v0, v1, 6)])
            k.shell(Q, .06, "ms_solar", "ms_dark", "ms_bronze")
        for i in range(4, 54, 3):  # leaf veins: laminated bamboo ribs under the shell
            for d in (-1, 1):
                v = np.linspace(.02, .95, 14)
                j = np.minimum(55, i + v * 5)
                g = lambda A: np.stack([np.interp(j, np.arange(56), A[:, c]) for c in range(3)], 1)
                h = np.interp(j, np.arange(56), half)[:, None]
                k.bar(g(stem) + g(side) * h * v[:, None] * d + g(up) * (-(v * v)[:, None] * h * .20 - .50), .15, .34, "ms_timber")
        for i, b in ((8, .35), (16, .15), (25, -.25), (33, -.75)):  # struts down to the roof garden
            for d in (-.45, .45):
                p = stem[i] + side[i] * half[i] * d * .8 - up[i] * .7
                g = (CX + s * A * .66 * math.cos(b), CY + B * .66 * math.sin(b), z)
                k.tube(bezier([g, ((g[0] + p[0]) / 2, (g[1] + p[1]) / 2, z + 2), p], 12), .19, "ms_bronze", 10, scale=np.linspace(1.1, .6, 12))
    k.lathe([(6.0, z), (6.6, z + 2.6), (6.2, z + 4.6)], "ms_glass_dense", (CX, CY + 1, 0), 40)
    k.lathe([(6.3, z + 4.5), (6.5, z + 4.7), (3.4, z + 5.6), (.01, z + 5.9)], "ms_ceramic", (CX, CY + 1, 0), 40)
    for q in range(20):
        b = TAU * q / 20
        k.tube([(CX + 6.0 * math.cos(b), CY + 1 + 6.0 * math.sin(b), z), (CX + 6.4 * math.cos(b), CY + 1 + 6.4 * math.sin(b), z + 4.6)], .07, "ms_bronze", 6)
    k.ball((CX, CY + 1, z + 2.3), 1.1, "ms_warm")


def wings(plants):
    """Two curved classroom wings of four floors that step down towards the gate, each under one long rain-shell."""
    for s in (-1, 1):
        k = Kit(31 + s)
        # From the tower end round to the gate end.
        a = np.radians(np.linspace(137, 224, 70)) if s < 0 else np.radians(np.linspace(43, -44, 70))
        line = np.c_[150 + 66 * np.cos(a), 92 + 66 * np.sin(a)]
        mine = []
        S.decks(k, line, 16, 4, [(0, 1.0), (0, .86), (0, .72), (0, .56)], front=1 if s < 0 else -1, plants=mine, roof=False, setback=1.35)
        plants += [(p, g, i % 5 == 0) for i, (p, g) in enumerate(mine)]
        # Roof shells: a big one over the top floor and small leaves over the steps.
        for f, (u0, u1) in enumerate(((.80, 1.03), (.66, .90), (.50, .76), (-.05, .60))):
            z = .35 + (f + 1) * 4.0 + (.0 if f < 3 else .3)
            m = 40
            u = np.linspace(u0, u1, m)
            c = np.stack([np.interp(u, np.linspace(0, 1, 70), line[:, i]) for i in (0, 1)], 1)
            if u0 < 0:
                c[u < 0] += (line[0] - line[2]) * (-u[u < 0] * 25)[:, None]
            if u1 > 1:
                c[u > 1] += (line[-1] - line[-3]) * ((u[u > 1] - 1) * 25)[:, None]
            q = np.linspace(-1, 1, m)
            half = (10.2 if f == 3 else 8.6) * (1 - (.55 if f == 3 else .62) * np.abs(q) ** 3)
            shift = 0 if f == 3 else 0
            V = np.linspace(-1, 1, 15)
            P = []
            for v in V:
                e = offset(c, half * v + shift, False)
                P.append(np.c_[e, z + 2.0 * (1 - v * v) + (2.6 if f == 3 else 1.5) * np.clip(q, 0, 1) ** 2.4 + (2.2 if f == 3 else 0) * np.clip(-q, 0, 1) ** 2.4 + .5 * abs(v) ** 3])
            P = np.stack(P)
            k.shell(P, .34, "ms_ceramic", "ms_bamboo", "ms_ceramic_edge", taper=np.stack([np.full(m, 1 - .6 * v * v) for v in V]))
            k.bar(P[7] + (0, 0, .06), .6, .12, "ms_glass_line")
            for b0 in (2, 10):
                k.shell(P[b0:b0 + 3, 5:-5] + (0, 0, .07), .05, "ms_solar", "ms_dark", "ms_bronze")
            for i in range(3, m - 2, 4):
                k.bar(P[1:-1, i] - (0, 0, .46), .14, .26, "ms_bamboo")
        k.put(f"SM_magischool_lalkuthi_wing_{'w' if s < 0 else 'e'}")
        # Lattice screens on the court side
        for f in range(4):
            u = np.linspace(.03, (.97, .83, .69, .53)[f], 60)
            c = np.stack([np.interp(u, np.linspace(0, 1, 70), line[:, i]) for i in (0, 1)], 1)
            d = 16 / 2 - 1.35 * f - 2.0
            e = offset(c, d if s < 0 else -d, False)
            for i, (p, g, _) in enumerate(walk(e, 3.15)):
                if (i + f * 2) % 4 < 2:
                    place(S.once("screen_" + ("lotus" if f % 2 else "kantha"), lambda: S.screen("lotus" if f % 2 else "kantha")), T(*p, .37 + f * 4.0, g + (math.pi if s > 0 else 0)))


def library():
    """The living library: four round floors under one shell like an upturned lotus leaf."""
    k = Kit(41)
    x, y = 150, 202
    for f in range(5):
        z = .45 + f * 4
        r = 18.6 - .5 * f + (.7 if f % 2 else 0)
        a = np.arange(96) / 96 * TAU
        line = np.c_[x + np.cos(a) * r, y + np.sin(a) * r]
        k.plate(line, z - .5, z, "ms_timber", "ms_ceramic_edge", "ms_bamboo", [(-.1, 0), (.02, .3), (-.1, .8), (-.7, 1)])
        if f == 4:
            break
        k.band(line * 0 + np.c_[x + np.cos(a) * (r - 2.4), y + np.sin(a) * (r - 2.4)], z, z + 3.5, "ms_glass_line", closed=True)
        k.lathe([(9, z), (9, z + 3.5)], "ms_bamboo_v", (x, y, 0), 40)
        k.bar(np.c_[x + np.cos(a) * 12.5, y + np.sin(a) * 12.5, np.full(96, z + 3.4)], .3, .06, "ms_warm_soft", closed=True)
        for p, g, s in walk(np.c_[x + np.cos(a) * (r - .8), y + np.sin(a) * (r - .8)], 1.3, True):
            if (int(s * 88) + f * 5) % 9 < 6:
                place(S.once("fin", S.fin), T(*p, z, g + .4))
    R, A_ = np.linspace(0, 1, 16), np.arange(97) / 96 * TAU
    P = [[(x + math.cos(b) * r * 21 * (1 + .05 * math.sin(8 * b) * r), y + math.sin(b) * r * 21 * (1 + .05 * math.sin(8 * b) * r), 16.9 + 3.4 * (1 - r * r) + 1.6 * r ** 5 + .3 * math.sin(8 * b) * r) for b in A_] for r in np.maximum(R, .02)]
    k.shell(P, .35, "ms_ceramic", "ms_bamboo", "ms_ceramic_edge")
    for b in np.arange(16) / 16 * TAU:
        k.bar([(x + math.cos(b) * r * 20, y + math.sin(b) * r * 20, 17.0 + 3.4 * (1 - r * r) + 1.6 * r ** 5) for r in np.linspace(.15, .98, 12)], .22, .16, "ms_bronze")
    k.lathe([(3.0, 20.0), (2.6, 21.0), (.01, 21.6)], "ms_glass_dense", (x, y, 0), 32)
    k.put("SM_magischool_lalkuthi_library")


def gatehouse():
    """The small old red gatehouse, kept as a relic: brick, one low arch, a mended roof. It is a museum room now."""
    k = Kit(51)
    x0, y0 = 114.0, 28.0
    for i in range(9):
        place(S.plant("vine_flower" if i % 3 == 0 else "vine"), T(x0 + 1.2 + i * 2.45, y0 - .25, (7.1 if i % 4 else 5.0), 0, (1, 1, 1.0 + (i * 5 % 3) * .5)))
    for x in (x0, x0 + 15):
        k.box((x + 3.5, y0 + 4.5, 3.6), (7, 9, 7.2), "ms_brick", bev=.05)
        for z in (3.55, 7.2):
            k.box((x + 3.5, y0 + 4.5, z), (7.4, 9.4, .28), "ms_lime", bev=.06)
        for dx in (1.9, 5.1):
            for z in (1.0, 4.4):
                k.box((x + dx, y0 - .02, z + .85), (1.0, .16, 1.7), "ms_glass_dense", bev=.02)
                k.box((x + dx, y0 - .06, z - .06), (1.3, .26, .12), "ms_lime", bev=.02)
                k.box((x + dx, y0 - .06, z + 1.78), (1.3, .22, .16), "ms_lime", bev=.02)
    def window(x, y, z, ang):                              # the three sides one meets on the way in: the same window, a bricked arch over it
        u, o = (math.cos(ang), math.sin(ang)), (math.sin(ang), -math.cos(ang))
        k.box((x + o[0] * .02, y + o[1] * .02, z + .85), (1.0, .16, 1.7), "ms_glass_dense", ang, .02)
        for dx in (-.25, .25):
            k.box((x + u[0] * dx + o[0] * .11, y + u[1] * dx + o[1] * .11, z + .85), (.05, .05, 1.7), "ms_lime", ang, .01)
        k.box((x + o[0] * .11, y + o[1] * .11, z + 1.05), (1.0, .05, .05), "ms_lime", ang, .01)
        for h, w, t in ((-.06, 1.3, .12), (1.78, 1.3, .16)):
            k.box((x + o[0] * .06, y + o[1] * .06, z + h), (w, .26, t), "ms_lime", ang, .02)
        b = np.linspace(.35, math.pi - .35, 9)
        k.bar([(x - u[0] * .72 * math.cos(q) + o[0] * .06, y - u[1] * .72 * math.cos(q) + o[1] * .06, z + 1.62 + .62 * math.sin(q)) for q in b], .16, .16, "ms_terracotta", up=(o[0], o[1], 0))
    for side, ang in ((x0, -math.pi / 2), (x0 + 22, math.pi / 2)):
        for y in (1.7, 4.5, 7.3):
            for z in (1.0, 4.4):
                window(side, y0 + y, z, ang)
    for x in (x0 + 1.9, x0 + 5.1, x0 + 16.9, x0 + 20.1):
        for z in (1.0, 4.4):
            window(x, y0 + 9, z, math.pi)
    for x in (x0, x0 + 22):                                # corner stones and a foot of stone, as such houses had them
        for y in (y0, y0 + 9):
            for i in range(9):
                k.box((x, y, .35 + i * .8), (.62 if i % 2 else .44, .44 if i % 2 else .62, .42), "ms_lime", bev=.03)
    for x in (x0, x0 + 15):
        k.box((x + 3.5, y0 + 4.5, .22), (7.3, 9.3, .44), "ms_lime", bev=.05)
    cx = x0 + 11
    a = np.linspace(0, math.pi, 21)
    for y, d in ((y0 + .0, 1), (y0 + 9, -1)):
        prof = np.r_[[(cx - 4, 0)], np.c_[cx - 3 * np.cos(a), 2.6 + 2.2 * np.sin(a)], [(cx + 4, 0)]]
        out = np.r_[[(cx - 4, 0)], np.c_[cx - 4 * np.cos(a) / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))), np.where(np.abs(np.cos(a)) > np.sin(a), 2.6 + 4.6 * np.abs(np.tan(a)), 7.2)], [(cx + 4, 0)]]
        k.grid(np.stack([np.c_[prof[1:-1, 0], np.full(21, y), prof[1:-1, 1]], np.c_[out[1:-1, 0], np.full(21, y), out[1:-1, 1]]]), "ms_brick", flip=d < 0)
        for s in (-1, 1):
            k.box((cx + s * 3.5, y + .4 * d, 1.3), (1, .8, 2.6), "ms_brick", bev=.03)
        k.bar(np.c_[cx - 3 * np.cos(a), np.full(21, y - .05 * d), 2.6 + 2.2 * np.sin(a)], .35, .30, "ms_lime", up=(0, 1, 0))
    k.box((cx, y0 + 4.5, 7.25), (8.2, 9.4, .3), "ms_lime", bev=.05)
    P = [[(cx - 8 + 16 * u, y0 + 4.5 + 5.2 * v, 7.45 + 1.9 * (1 - abs(v)) * min(1, 3.2 * min(u, 1 - u))) for u in np.linspace(0, 1, 13)] for v in np.linspace(-1, 1, 9)]
    k.shell(P, .12, "ms_terracotta_deep", "ms_timber", "ms_lime")
    k.put("SM_magischool_lalkuthi_gatehouse")


def gate():
    """The public gate: two tall leaves of ceramic and bamboo that shade the crowd, wide open, with no bars."""
    k = Kit(61)
    for s in (-1, 1):
        stem = bezier([(150 + s * 25, 2, .3), (150 + s * 25, 4, 7.0), (150 + s * 20, 8, 12.4), (150 + s * 7.2, 15, 12.6)], 44)
        t = np.gradient(stem, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        side = np.tile((0.0, 1.0, 0.0), (44, 1))
        side -= t * np.sum(side * t, 1)[:, None]
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        up = np.cross(t, side) * s
        u = np.linspace(0, 1, 44)
        half = .55 + 7.2 * np.sin(math.pi * np.clip(u, 0, .985) ** 1.5) ** .85
        V = np.linspace(-1, 1, 19)
        at = lambda v, d=0.0: stem + side * (half * v)[:, None] + up * (-(v * v) * half * .16 + d)[:, None]
        k.shell(np.stack([at(v) for v in V]), .30, "ms_terracotta", "ms_bamboo", "ms_ceramic_edge", taper=np.stack([np.full(44, 1 - .6 * v * v) for v in V]))
        k.bar(at(0, .06), .5, .3, "ms_bronze")
        k.bar(at(0, -.45), .5, .5, "ms_bronze")
        k.bar(at(0, -.72), .08, .05, "ms_teal")
        for i in range(10, 42, 3):
            for d in (-1, 1):
                q = [stem[min(43, i + int(v * 4))] + side[min(43, i + int(v * 4))] * half[min(43, i + int(v * 4))] * v * d - up[min(43, i + int(v * 4))] * (.36 + v * v * half[min(43, i + int(v * 4))] * .16) for v in np.linspace(.05, .94, 7)]
                k.bar(q, .12, .22, "ms_bamboo")
        k.lathe([(1.7, 0), (1.7, .45), (1.3, .6), (1.0, 1.1)], "ms_marble", (150 + s * 25, 2, 0), 36)
        # A low wall of water and lattice beside the way in
        for i in range(6):
            x = 150 + s * (31 + i * 3.1)
            place(S.once("screen_lotus_low", lambda: S.screen("lotus", 3.0, 2.2)), T(x, 1.2, .5))
        k.box((150 + s * 38.8, 1.2, .25), (19, .7, .5), "ms_marble", bev=.05)
    for x in (-6, -2, 2, 6):  # quiet posts read the wrist band; nobody queues
        k.box((150 + x, 3, .55), (.22, .5, 1.1), "ms_ceramic_edge", bev=.09)
        k.box((150 + x, 2.74, .95), (.12, .02, .12), "ms_teal", bev=.01)
    k.put("SM_magischool_lalkuthi_gate")


def court():
    k = Kit(71)
    b = np.arange(121) / 120 * TAU
    for r0, r1, m in ((18.0, 23.2, "ms_paving_warm"), (30.0, 35.2, "ms_paving_warm"), (24.0, 24.9, "ms_paving_dark"), (28.6, 29.0, "ms_paving_dark"), (36.2, 36.8, "ms_paving_dark")):
        k.grid(np.stack([np.c_[150 + np.cos(b) * r * 1.18, 90 + np.sin(b) * r, np.full(121, .0575)] for r in (r1, r0)]), m)
    # Alpona laid in the paving: rings of petals in darker stone round the pool.
    for r, n, w in ((18.4, 26, 1.7), (24.9, 34, 1.5), (30.4, 40, 2.0)):
        for i in range(n):
            q = S.rot(S.petal(r, r + 4.2, w * .8, 12), TAU * i / n)
            q = np.c_[q[:, 0] * 1.18, q[:, 1]] + (150, 90)
            k.flat(q, .060, ("ms_paving_dark", "ms_marble", "ms_terracotta")[(i + (n == 32)) % (2 if n != 40 else 3)])
            c = q.mean(0)
            k.flat(c + (q - c) * .52, .064, "ms_marble" if i % 2 else "ms_paving")
            k.bar(np.c_[q, np.full(len(q), .064)], .10, .012, "ms_bronze", closed=True, bev=.002)
    a = np.arange(120) / 120 * TAU
    for r, w, m in ((14.9, .8, "ms_marble"), (17.6, .22, "ms_bronze"), (29.2, .18, "ms_bronze")):
        k.bar(np.c_[150 + np.cos(a) * r * (1.18 if r > 15 else 1), (90 if r > 15 else 92) + np.sin(a) * r, np.full(120, .07 if r > 15 else .28)], w, .05 if r > 15 else .42, m, closed=True)
    rng = random.Random(8)

    def spot(r):
        b, q = r.random() * TAU, 5.0 + 8.4 * math.sqrt(r.random())
        return 150 + math.cos(b) * q, 92 + math.sin(b) * q, math.sin(3 * b + 1) > -.35
    S.lotus_pads(k, spot, 230, .05, rng)
    for i in range(4):  # stepping causeway to the spire, one from each side
        b = math.pi / 2 * i + math.pi / 4
        for r in np.arange(4.6, 14.2, 1.5):
            k.lathe([(.62, -.1), (.66, .20), (.60, .25), (.001, .25)], "ms_paving", (150 + math.cos(b) * r, 92 + math.sin(b) * r, 0), 20)
    k.put("SM_magischool_lalkuthi_court")
    place(S.once("spire", S.spire), T(150, 92, .05))
    # Garden islands with seats: shade, flowers and wet leaves between the pool and the wings.
    g = Kit(72)
    for i, b in enumerate(np.radians((14, 44, 136, 164, 197, 226, 326))):
        t = np.linspace(b - .17, b + .17, 14)
        o, n = np.c_[150 + 44.5 * np.cos(t), 89 + 37.5 * np.sin(t)], np.c_[150 + 37.5 * np.cos(t), 89 + 31 * np.sin(t)]
        line = np.vstack([o, n[::-1]])
        g.plate(line, .0, .46, "ms_turf", "ms_ceramic_edge", "ms_lime", [(-.30, .06), (-.28, 0), (0, 0), (.04, .2), (-.05, .5), (-.05, 1)])
        g.bar(np.c_[offset(n, -.18, False), np.full(14, .50)], .5, .07, "ms_bamboo", bev=.03)
        g.bar(np.c_[offset(n, -.30, False), np.full(14, .07)], .03, .03, "ms_warm_soft")
        r = random.Random(i)
        for j in range(40):
            q, h = r.uniform(t[0] + .02, t[-1] - .02), r.uniform(.15, .85)
            place(S.plant(r.choice(("shrub", "fern", "flower", "shrub2", "fern"))), T(150 + (37.5 + 7 * h) * math.cos(q), 89 + (31 + 6.5 * h) * math.sin(q), .42, r.random() * 6, r.uniform(.7, 1.2)))
        if i not in (3,):
            S.tree("krishnachura" if i % 2 else "neem", r.uniform(6.5, 8), (150 + 41 * math.cos(b), 89 + 34 * math.sin(b), .4), i)
    g.put("SM_magischool_lalkuthi_islands")


def build(plan, detail=True):
    plants = []
    S.grounds(plan, skip=("court_ring",))
    tower(plants)
    wings(plants)
    library()
    gatehouse()
    gate()
    court()
    for i, (p, g, big) in enumerate(plants):
        r = random.Random(i)
        kind = r.choice(("shrub", "shrub2", "fern", "flower"))
        place(S.plant(kind), T(*p, r.random() * TAU, r.uniform(.95, 1.55)))
        if i % 2 == 0:
            place(S.plant("vine" if r.random() < .8 else "vine_flower"), T(p[0] + math.sin(g) * .98, p[1] - math.cos(g) * .98, p[2], g, (1.0, 1.0, r.uniform(.55, 1.25))))
        if big and i % 2 == 0:
            S.tree("neem" if i % 2 else "krishnachura", r.uniform(3.0, 3.9), (p[0] - math.sin(g) * .4, p[1] + math.cos(g) * .4, p[2]), i)
    S.put_hall("assembly_hall", 36, 75, 0, 44, 30, 11)
    S.put_hall("canteen", 36, 116, 0, 40, 20, 8, "kantha")
    S.put_hall("practice_arena", 35, 157, 0, 54, 34, 12, "fins", fins="ms_bronze")
    S.put_hall("sports_hall", 266, 79, 0, 56, 38, 12, "kantha")
    S.put_hall("rune_workshop", 264, 121, 0, 48, 18, 9, "fins")
    S.put_hall("glasshouse", 261, 154, 0, 42, 16, 9, "fins", top="ms_glass_dense", glow="ms_teal_soft")
    for name, x, y, L, D, fl in (("hostel", 35, 197, 58, 13, 4), ("boarders", 264, 191, 52, 13, 3)):
        k = Kit(81)
        more = []
        S.decks(k, np.c_[np.linspace(x - L / 2, x + L / 2, 40), y + 2.0 * np.sin(np.linspace(0, math.pi, 40))], D, fl, [(0, 1)] * fl, setback=1.1, plants=more, inset=2.0)
        S.leaf_roof(k, L - 4, D - 1, .35 + fl * 4 + 2.6)
        for p in np.linspace(-L / 2 + 6, L / 2 - 6, 7):
            for d in (-3, 3):
                k.tube([(x + p, y + d, .35 + fl * 4), (x + p, y + d * 1.2, .35 + fl * 4 + 3.6)], .12, "ms_bronze", 8)
        k.v = k.v
        k.put("SM_magischool_lalkuthi_" + name)
        for i, (p, g) in enumerate(more):
            place(S.plant(("shrub", "fern", "flower")[i % 3]), T(*p, i * 1.7, .85))
    for d in plan["device"]:
        if d["kind"] == "floating_bridge" and d["id"] != "bridge_3":
            place(S.bridge(d["a"], d["b"], .4 + d["floor"] * 4, 3.6).mesh("SM_magischool_" + d["id"]))
    S.scatter(plan, keep=lambda t: not (128 < t["at"][0] < 172 and t["at"][1] < 62))
    S.street(-60, 360)
    S.verges(plan)
    for g in plan["ground"]:
        if g["use"] == "running_track":
            S.veil_masts(g["line"], 18).put("SM_magischool_veil_field")
        elif g["use"] == "assembly_ground":
            S.veil_masts(g["line"] * .99 + np.array([150, 89]) * .01, 9, 9.0).put("SM_magischool_veil_court")
    r = random.Random(3)
    k = Kit()
    S.alpona(k, (150, 18), ((2.2, 8, .9, 2.6, "ms_terracotta"), (5.4, 16, 1.0, 3.0, "ms_paving_dark"), (9.0, 24, 1.1, 3.2, "ms_terracotta")))
    k.put("SM_magischool_gate_alpona")
    for s in (-1, 1):  # raised gardens at the gate
        k = Kit()
        line = np.array([(150 + s * (14 + 16 * u) - (0), 6.5 + 9 * v) for u, v in ((0, .1), (.5, 0), (1, .1), (1.04, .55), (.8, .9), (.35, 1), (-.02, .7))])
        k.plate(line if s > 0 else line[::-1], 0, .5, "ms_turf", "ms_ceramic_edge", "ms_lime")
        k.put("SM_magischool_gate_bed")
        for j in range(70):
            x, y = 150 + s * r.uniform(14, 30), r.uniform(6.8, 15)
            if S.inside(offset(line if s > 0 else line[::-1], -.5), x, y):
                place(S.plant(r.choice(("shrub", "fern", "flower", "shrub2"))), T(x, y, .48, r.random() * 6, r.uniform(.6, 1.05)))
        for x, y in ((18, 11), (26, 10)):
            S.tree("krishnachura" if s > 0 else "neem", 7.5, (150 + s * x, y, .4), x)
    for i in range(3):
        place(S.once("pod", S.pod), T(240 + i * 12, 27, .06, .1 * i))
    k = Kit()
    S.leaf_roof(k, 46, 9, 4.0, 1.2, 1.2, 1.5)
    for x in np.linspace(-18, 18, 5):
        k.tube(bezier([(x, 0, 0), (x, 0, 2.5), (x, 2.5, 4.4)], 10), .14, "ms_bronze", 8)
        k.tube(bezier([(x, 0, 0), (x, 0, 2.5), (x, -2.5, 4.4)], 10), .14, "ms_bronze", 8)
    k.put("SM_magischool_pod_stop", (258, 34, 0))
    for y in range(12, 56, 11):
        for s in (-1, 1):
            place(S.once("lamp", S.lamp), T(150 + s * 5.2, y, 0, 0 if s < 0 else math.pi))
