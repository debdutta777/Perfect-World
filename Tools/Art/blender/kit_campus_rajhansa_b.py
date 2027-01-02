"""Rajhansa House, the finer half: panelled halls and a dark theatre, the practice class, the stand at the track, gardens in long waves, and the green edge
of the city with its towers far behind. Used by kit_campus_rajhansa.py."""
import math
import random

import numpy as np

import kit_campus as C
import kit_campus_any as A
import kit_campus_lalkuthi as Q
import kit_magischool as S
from kit_magischool_lib import TAU, Kit, T, bezier, offset, place, walk

HALF = math.pi / 2


# ------------------------------------------------------------------ halls
def panel(k, x, y, s, w, h, z=.14, motif=True):
    """Walnut blades on a dark board in a thin metal frame, a lotus or a feather of metal on it, light along its top."""
    k.box((x, y, z + h / 2), (w, .06, h), "ms_timber_dark", bev=.01)
    n = int(w / .16)
    for i in range(n):
        q = x - w / 2 + (i + .5) * w / n
        k.box((q, y - s * (.05 + .02 * math.sin(i * .9)), z + h / 2), (.085, .07, h - .16), "ms_walnut", bev=.008)
    for e in (-1, 1):
        k.box((x + e * w / 2, y - s * .05, z + h / 2), (.05, .15, h), "ms_bronze", bev=.01)
        k.box((x, y - s * .05, z + h / 2 + e * h / 2), (w, .15, .05), "ms_bronze", bev=.01)
    k.bar([(x - w / 2 + .1, y - s * .16, z + h + .05), (x + w / 2 - .1, y - s * .16, z + h + .05)], .05, .04, "ms_warm_soft", bev=.005)
    if motif:
        c = (x, y - s * .125, z + h * .56)
        for ring, count, wide in ((.16, 7, .20), (.62, 11, .22)):
            for i in range(count):
                p = S.rot(S.petal(ring, ring + .52, wide, 8), TAU * i / count)
                k.tube(np.c_[p[:, 0] + c[0], np.full(len(p), c[1]), p[:, 1] + c[2]], .012, "ms_bronze", 5, True)


def drape(k, a, b, z0, z1, mat, fold=.085, per=3.1):
    """A curtain in deep folds between two plan points."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = np.linalg.norm(d)
    n = np.array([d[1], -d[0]]) / L
    t = np.linspace(0, 1, max(8, int(L * per * 8)))
    row = lambda f: a + np.outer(t, d) + np.outer(np.sin(t * L * per * TAU) * f + .02 * np.sin(t * 9), n)
    P = [np.c_[row(fold * q), np.full(len(t), z)] for z, q in ((z0, 1.15), (z0 + (z1 - z0) * .5, 1.0), (z1 - .2, .8), (z1, .55))]
    k.grid(P, mat)
    k.grid([p + (*(n * -.012), 0) for p in P], mat, flip=True)


def soft_halls(camp):
    """Every hall gets closed, warm parts between its glass; the theatre is dark all round."""
    before = C.hall

    def hall(site, name, cx, cy, L, D, H, doors, walls="lotus", top="ms_ceramic", low="ms_bamboo_v", inner=None, roof=None):
        x, y = L / 2 - .9, D / 2 - .9
        theatre = name == "assembly_hall"

        def rich(k):
            if inner:
                inner(k)
            if name in ("workshop", "glasshouse", "stable"):
                return
            for s in (-1, 1):
                gaps = [d[1] for d in doors if d[0] == s]
                n = max(3, round(2 * x / (3.4 if theatre else 3.9)))
                w = 2 * x / n
                for i in range(n):
                    px = -x + (i + .5) * w
                    near = min((abs(px - g) for g in gaps), default=99)
                    if near < 1.5 + w / 2:
                        continue
                    yy = s * (y - .24)
                    if theatre:
                        panel(k, px, yy, s, w - .5, 6.4, motif=i % 2 == 0)
                        drape(k, (px + w / 2 - .25, yy), (px + w / 2 + .25, yy), .16, 9.6, "ms_drape")
                        k.box((px, s * (y - .16), 8.3), (w, .05, 3.0), "ms_walnut", bev=.01)
                    elif i % 2 == (0 if name != "canteen" else 1):
                        panel(k, px, yy, s, w - .3, 3.9 if name != "arena" else 3.4, motif=name != "arena")
                    elif name != "arena":
                        for e in (-1, 1):
                            drape(k, (px + e * (w / 2 - .15), yy), (px + e * (w / 2 - .8), yy), .16, 4.0, "ms_linen")
                if theatre:          # above and beside the doors the room stays dark too
                    for g in gaps:
                        k.box((g, s * (y - .16), 6.3), (w + 3.0, .05, 7.0), "ms_walnut", bev=.01)
                        for e in (-1, 1):
                            drape(k, (g + e * 1.5, s * (y - .3)), (g + e * 2.5, s * (y - .3)), .16, 5.6, "ms_drape")
            if theatre:
                for s in (-1, 1):
                    k.box((s * (x - .22), 0, 7.0), (.05, 2 * y, 6.4), "ms_timber_dark", bev=.01)
                    drape(k, (s * (x - .40), -y + .4), (s * (x - .40), y - .4), .16 if s > 0 else 1.0, 9.9, "ms_drape", .11, 2.4)
                for i in range(9):    # the small lamps of the house: a slow wave of drops
                    for j in range(5):
                        px, py = -9 + i * 3.3, (j - 2) * 4.6
                        q = 5.4 + .5 * math.sin(i * .9 + j * 1.3)
                        k.tube([(px, py, q + .25), (px, py, 9.3)], .006, "ms_bronze", 4)
                        k.lathe([(.001, .25), (.05, .2), (.09, .05), (.06, -.05), (.001, -.08)], "ms_warm", (px, py, q), 12)
            if name == "canteen":     # a lamp over every table and a garden wall at the quiet end
                for i in range(5):
                    for j in (-1, 0, 1):
                        px, py = -13.5 + i * 6.2, j * 6.6
                        k.tube([(px, py, 3.7), (px, py, 6.4)], .008, "ms_bronze", 4)
                        k.lathe([(.05, .45), (.36, .18), (.52, 0), (.48, 0), (.34, .15), (.04, .40)], "ms_bronze", (px, py, 3.2), 28)
                        k.lathe([(.44, .03), (.001, .06)], "ms_warm_soft", (px, py, 3.2), 24)
        return before(site, name, cx, cy, L, D, H, doors, walls, top, low, rich, roof)
    C.hall = hall
    return before


def theatre_more(camp):
    """More rows, more listeners, and a piano with somebody at it."""
    site, (cx, cy) = camp.site, camp.wings("auditorium")[0]["at"]
    zone, seat = "hall_assembly_hall", S.once("hall_seat", C.hall_seat)
    for r in range(13, 21):
        for j in range(-16, 17):
            if abs(j) < 1:
                continue
            y = (abs(j) * .62 + 1.25) * (1 if j > 0 else -1)
            x = -8.4 + r * 1.12 + .008 * y * y
            place(seat, T(cx + x, cy + y, .14, HALF + .035 * y))
        x = -8.4 + r * 1.12
        for s in (-1, 1):
            site.block(zone, (cx + x + .45, cy + s * 6.55, .59), (.34, 9.9, .9), -s * .10)
    for r in range(0, 19):
        if abs(-8.4 + r * 1.12) < 1.7:
            continue
        for j in range(-15, 16):
            if abs(j) >= 1 and (j * 7 + r * 5) % 9 == 0:
                y = (abs(j) * .62 + 1.25) * (1 if j > 0 else -1)
                site.seat(cx - 8.4 + r * 1.12 + .008 * y * y, cy + y, .14, math.pi + .035 * y)
    k = Kit(5)
    line = np.array([(-.75, -.8), (.75, -.8), (.75, .1), (.55, .75), (.1, 1.35), (-.45, 1.45), (-.75, 1.1)])
    fine = np.array(bezier([(*line[2],), (*line[3],), (.25, 1.5), (*line[5],)], 14))
    body = np.vstack([line[:2], fine, line[6:]])
    k.plate(body, .72, 1.00, "ms_dark", "ms_solar", "ms_dark", [(-.03, 0), (0, .05), (0, .95), (-.02, 1)])
    k.box((0, -.95, .70), (1.5, .34, .09), "ms_solar", bev=.01)
    k.box((0, -.98, .755), (1.36, .18, .02), "ms_line", bev=.002)
    for i in range(30):
        if i % 7 not in (2, 6):
            k.box((-.66 + i * .0455, -.94, .772), (.018, .10, .018), "ms_dark", bev=.001)
    P = [[(-.75 + (1.5 - .35 * v) * u, .1 + 1.2 * v, 1.02 + .0 * v + 1.05 * u) for u in np.linspace(0, 1, 2)] for v in np.linspace(-.7, 1, 6)]
    k.shell([[(p[0][0], p[0][1], 1.02), (p[0][0] + .95, p[0][1], 2.0)] for p in P], .03, "ms_solar", "ms_solar", "ms_solar")
    k.tube([(.55, .3, 1.0), (.05, .3, 1.72)], .012, "ms_bronze", 6)
    for x, y in ((-.62, -.62), (.62, -.62), (-.3, 1.15)):
        k.tube([(x, y, 0), (x, y, .74)], .05, "ms_solar", 10, scale=[.7, 1.3])
    k.box((0, -1.55, .24), (.7, .34, .44), "ms_cloth_navy", bev=.03)
    place(k.mesh("SM_campus_piano"), T(cx - 15.9, cy - 4.3, .94, .5))
    site.block(zone, (cx - 15.9, cy - 4.0, 1.45), (1.6, 2.2, 1.0), .5)
    p = S.rot([(0, -1.5)], .5)[0]
    site.sit.append(site.at(cx - 15.9 + p[0], cy - 4.3 + p[1], .94, HALF + .5) + ["keep"])
    for i in range(7):               # the choir
        b = (i - 3) * .22
        site.stand.append(site.at(cx - 18.0 + 1.1 * (1 - math.cos(b * 2)), cy + .4 + 5.0 * math.sin(b), .94, -b * .4) + ["pupil:talk"])


def practice_class(camp):
    """Two rows on guard round the beast of light, a teacher, and those who wait their turn up on the ring."""
    site, (gx, gy) = camp.site, camp.wings("practice_hall")[0]["at"]
    hill = lambda x, y: 2.2 * math.exp(-((x + 9) ** 2 + (y - 4) ** 2) / 24) + 1.6 * math.exp(-((x - 13) ** 2 + (y + 4) ** 2) / 14) + 1.2 * math.exp(-((x - 5) ** 2 + (y - 8) ** 2) / 10) - .22
    n = 0
    for r, count in ((7.4, 15), (10.2, 19)):
        for i in range(count):
            b = TAU * (i + .5 * (r > 8)) / count
            x, y = 1.5 + r * math.cos(b), -1.0 + r * .92 * math.sin(b)
            if abs(y) > 10.6 or abs(x) > 18 or hill(x, y) > -.03 or any(math.hypot(x - u, y - v) < 2.3 for u, v in ((-4.4, -7.6), (4.4, 7.6), (11.6, 7.2), (-11.6, -7.2))):
                continue
            site.stand.append(site.at(gx + x, gy + y, .20, math.atan2(-1.0 - y, 1.5 - x)) + ["pupil:train"])
            n += 1
    site.stand.append(site.at(gx + 16.8, gy + 4, .20, math.pi) + ["teacher"])
    a = np.linspace(0, TAU, 23)[:-1]
    sg = lambda v, p: math.copysign(abs(v) ** p, v)
    for i, b in enumerate(a):
        x, y = sg(math.cos(b), .36) * 23.6, sg(math.sin(b), .36) * 14.55
        if abs(y) > 13 and abs(x) < 22 and i % 5 != 2 and not (17 > abs(x) > 5 and x * y > 0):
            site.stand.append(site.at(gx + x, gy + y, 4.7, math.atan2(-y, -x * .4)) + ["pupil:" + ("talk" if i % 2 else "stand")])
    print("practice class", n)


def reading_hall(camp, x=250.0, y=361.0, z=.30):
    """The ground floor of the great library: carpets, the librarians' ring, low shelves, cases with treasures, and people who read, search and ask."""
    site, zone, a = camp.site, "great_library", np.arange(96) / 96 * TAU
    sq = lambda cx, cy, u, v, p=.5: np.c_[cx + np.sign(np.cos(a)) * np.abs(np.cos(a)) ** p * u, cy + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** p * v]
    k = Kit(71)
    for cx, cy, u, v, arms in ((x - 16.4, y, 4.1, 4.6, 22), (x + 16.4, y, 4.1, 4.6, 22), (x - 8.5, y - 1.74, 4.3, 4.4, 26), (x + 1.0, y, 2.7, 3.3, 18)):        # carpets: a wreath of feathers in pale thread on deep blue
        k.plate(sq(cx, cy, u, v), z, z + .016, "ms_drape", "ms_linen", "ms_drape", [(0, 0), (0, 1)])
        k.bar(np.c_[sq(cx, cy, u - .22, v - .22), np.full(96, z + .018)], .07, .004, "ms_linen", closed=True, bev=.001)
        for i in range(arms):
            b = TAU * i / arms
            d = np.array((math.cos(b), math.sin(b)))
            n = np.array((-d[1], d[0]))
            e = np.array((u, v)) * .86 / max(u, v) * max(u, v)
            line = [np.array((cx, cy)) + d * e * t + n * .34 * math.sin(t * 2.6) for t in np.linspace(.50, .98, 9)]
            k.bar([(*q, z + .018) for q in line], .05, .004, "ms_linen", bev=.001)
    k.put("SM_campus_library_carpets")
    k = Kit(72)                          # the librarians' ring: a curved counter round one clear post of light
    cx, cy = x + 1.0, y
    for b0, b1 in ((-1.15, 1.15), (math.pi - 1.15, math.pi + 1.15)):
        t = np.linspace(b0, b1, 30)
        arc = lambda r: np.c_[cx + np.cos(t) * r, cy + np.sin(t) * r]
        line = np.vstack([arc(1.62), arc(1.02)[::-1]])
        k.plate(line, z + .10, z + .98, "ms_walnut", "ms_walnut", "ms_dark", [(-.05, 0), (0, .05), (0, 1)])
        k.plate(offset(line, .05), z + .98, z + 1.03, "ms_marble", "ms_white_edge", "ms_white", [(0, 0), (0, 1)])
        k.bar(np.c_[arc(1.665), np.full(30, z + .90)], .012, .03, "ms_bronze", bev=.003)
        k.bar(np.c_[arc(1.64), np.full(30, z + .13)], .02, .03, "ms_warm_soft", bev=.003)
        for q in np.linspace(b0 + .1, b1 - .1, 15):
            k.box((cx + math.cos(q) * 1.64, cy + math.sin(q) * 1.64, z + .52), (.03, .05, .70), "ms_bronze", q, .004)
        site.wall(zone, arc(1.32), z, z + 1.05, thick=.62)
        for q, w in ((b0 + .5, .30), (b0 + 1.5, .42)):        # returned books in two small piles
            for i in range(4 if w < .4 else 6):
                k.box((cx + math.cos(q) * 1.3, cy + math.sin(q) * 1.3, z + 1.05 + i * .035), (.16, .23, .03), ("ms_cloth_navy", "ms_linen", "ms_cloth_teal", "ms_ochre")[i % 4], q + .12 * math.sin(i * 5), .003)
    k.put("SM_campus_library_desk")
    site.stand.append(site.at(cx - .1, cy + .45, z, 2.6) + ["librarian"])
    site.stand.append(site.at(cx + .1, cy - .45, z, -.4) + ["librarian"])

    def low_shelf():
        """Waist high, books on both faces, a stone top: one sees over it to the stair."""
        k, r = Kit(73), random.Random(5)
        for e in (-1.2, 1.2):
            k.box((e, 0, .56), (.05, .62, 1.12), "ms_walnut", bev=.01)
        k.box((0, 0, .06), (2.4, .56, .12), "ms_timber_dark", bev=.01)
        k.box((0, 0, 1.14), (2.5, .68, .05), "ms_marble", bev=.012)
        k.box((0, 0, .60), (2.36, .03, 1.0), "ms_walnut", bev=.004)
        k.box((0, 0, .62), (2.36, .56, .03), "ms_walnut", bev=.004)
        for s in (-1, 1):
            k.bar([(-1.15, s * .29, 1.10), (1.15, s * .29, 1.10)], .02, .015, "ms_warm_soft", bev=.003)
            for zz in (.12, .635):
                u = -1.14
                while u < 1.08:
                    w, h = r.uniform(.022, .05), r.uniform(.27, .40)
                    if r.random() < .93:
                        k.box((u + w / 2, s * .16, zz + h / 2), (w, r.uniform(.17, .21), h), r.choice(("ms_cloth_navy", "ms_linen", "ms_cloth_teal", "ms_white_edge", "ms_ochre", "ms_timber_dark", "ms_cloth_navy")), bev=.002)
                    u += w + .003
        return k

    def case():
        """A treasure under glass: a cut stone from the first floors of the Tower that still gives a little light."""
        k = Kit(74)
        k.lathe([(.46, 0), (.46, .04), (.30, .10), (.26, .80), (.52, .90), (.52, .95), (.001, .95)], "ms_white_edge", sides=40)
        k.lathe([(.525, .915), (.53, .925), (.525, .935)], "ms_bronze", sides=40)
        k.lathe([(.47, .95), (.47, 1.62), (.44, 1.68), (.001, 1.70)], "ms_glass", sides=40)
        for i, (u, v, h) in enumerate(((0, 0, .42), (.13, .06, .26), (-.12, .05, .30), (.02, -.13, .20), (-.06, .15, .18))):
            k.lathe([(.001, .95), (.055, .97), (.06, .95 + h * .7), (.001, .95 + h)], "ms_core" if i % 2 == 0 else "ms_teal_soft", (u, v, 0), 6)
        return k
    for px, py, t in ((x - 12.9, y + 3.5, 0), (x - 9.6, y + 4.0, 0), (x - 3.6, y + 2.7, HALF), (x - 2.9, y - 3.1, 0), (x + 13.0, y - 2.9, HALF), (x + 13.0, y + 2.9, HALF), (x - 13.2, y - 2.2, HALF)):
        place(S.once("low_shelf", low_shelf), T(px, py, z, t))
        site.block(zone, (px, py, z + .58), (2.5, .68, 1.16), t)
    for px, py in ((x - 6.2, y + 4.1), (x + 2.6, y + 4.4), (x + 2.6, y - 4.4)):
        place(S.once("library_case", case), T(px, py, z))
        site.post(zone, px, py, .5, z, z + 1.7)
        site.lamp(px, py, z + 2.9, 1500, 3800, 5, "always", cone=40)
    face = lambda px, py, qx, qy: math.atan2(qy - py, qx - px)
    for px, py, qx, qy, who in ((x - 2.1, y - .7, cx, cy, "pupil:talk"), (x - 2.3, y + .5, cx, cy, "pupil:stand"), (x - 12.6, y + 2.5, x - 12.6, y + 4, "pupil:stand"), (x - 9.2, y + 3.0, x - 9.2, y + 5, "pupil:stand"), (x - 14.5, y - 2.0, x - 13, y - 2.2, "pupil:stand"),
                                (x - 6.7, y + 3.1, x - 6.2, y + 4.1, "pupil:talk"), (x - 5.4, y + 3.2, x - 6.2, y + 4.1, "pupil:stand"), (x + 1.8, y - 3.6, x + 2.6, y - 4.4, "pupil:talk"), (x + 3.5, y - 3.6, x + 2.6, y - 4.4, "pupil:talk"), (x + 11.9, y + 2.6, x + 13, y + 2.6, "pupil:stand"),
                                (x + 11.9, y - 3.2, x + 13, y - 3.2, "pupil:talk"), (x - 2.6, y - 2.1, x - 2.6, y - 4, "pupil:stand"), (x - 13.9, y - 6.9, x - 13, y - 8, "teacher"), (x + 4.2, y + 3.7, x + 2.6, y + 4.4, "pupil:stand")):
        site.stand.append(site.at(px, py, z, face(px, py, qx, qy)) + [who])
    for f in (1, 2, 3):                  # on the galleries somebody leans at the rail or looks along a shelf
        for px, py, t in ((x + 3.2, y + 5.6, -HALF), (x + 4.1, y + 5.7, -HALF - .5), (x - 15.2, y + 1.5, .1), (x + 15.3, y - 1.0, math.pi), (x - 1.5, y - 10.1, -HALF), (x + 9.2, y - 10.2, -HALF)):
            if (int(px) + f) % 3:
                site.stand.append(site.at(px, py, z + 4.0 * f, t) + ["pupil:" + ("talk" if f % 2 else "stand")])


def games(camp):
    """The courts at play: a game at every hoop and net, a coach, and friends who watch."""
    site, (x, y), r = camp.site, camp.ground("courts")["at"], random.Random(31)
    for i, u in enumerate((-30, -10, 10, 30)):
        if i % 2 == 0:
            spots = [(-3.4, -5.6), (-1.0, -7.4), (1.6, -5.2), (3.9, -7.9), (.3, -4.0), (-4.6, -8.8), (2.2, -9.8)]
            for j, (px, py) in enumerate(spots):
                for s in ((1, -1) if i == 0 else (1,)):
                    site.stand.append(site.at(x + u + px * s, y + py * s, .07, math.atan2(-11.5 * s - py * s, -px * s) + r.uniform(-.5, .5)) + ["pupil:train" if j % 3 else "pupil:stand"])
        else:
            for px, py in ((-2.6, -2.4), (2.4, -2.0), (0, -6.4), (-3.0, 2.2), (2.8, 2.6), (.4, 6.2)):
                site.stand.append(site.at(x + u + px, y + py, .07, -math.copysign(HALF, py) + r.uniform(-.3, .3)) + ["pupil:train"])
        site.stand.append(site.at(x + u + 7.9, y + 3.0, .07, math.pi) + ["teacher"])
    for u, v, t in ((-34, 22.4, -HALF), (-33, 22.6, -HALF - .4), (-14, 22.4, -HALF), (-13.1, 22.6, -HALF - .3), (6, 22.4, -HALF), (26, 22.4, -HALF), (26.8, 22.7, -2.0)):
        site.stand.append(site.at(x + u, y + v, .02, t) + ["pupil:talk"])


# ------------------------------------------------------------------ the heart of the school
def swan(camp, x, y, base):
    """Two white wings rise out of a round basin and hold the column of light between them. The light is the school's store of Tower energy: it feeds lifts, lamps and boards."""
    site, a = camp.site, np.arange(120) / 120 * TAU
    ring = lambda r: np.c_[np.cos(a) * r, np.sin(a) * r]
    with camp.frame(x, y, 0, rise=base):
        k = Kit(61)
        k.flat(ring(6.9), .30, "ms_water_still")
        k.bar(np.c_[ring(7.2), np.full(120, .24)], .85, .48, "ms_white_edge", closed=True, bev=.10)
        k.bar(np.c_[ring(6.74), np.full(120, .38)], .03, .03, "ms_warm_soft", closed=True)
        k.bar(np.c_[ring(7.2), np.full(120, .495)], .10, .012, "ms_bronze", closed=True, bev=.003)
        k.lathe([(2.3, .30), (2.1, .52), (1.5, .74), (1.25, 1.1), (.001, 1.1)], "ms_white_edge", sides=64)
        k.put("SM_campus_swan_basin")
        k = Kit(62)                                  # the column: a slender drop of glass, three threads of light in it
        k.lathe([(.30, 1.0), (1.02, 3.2), (1.22, 7.0), (1.0, 13.0), (.55, 19.5), (.10, 24.5), (.001, 24.8)], "ms_glass_dense", sides=40)
        k.put("SM_campus_swan_glass")
        k, t = Kit(63), np.linspace(0, 1, 160)
        for i in range(3):
            b = TAU * (i / 3 + t * 2.6)
            r = .52 * np.sin(math.pi * np.clip(t * .96 + .03, 0, 1)) ** .7
            k.tube(np.c_[np.cos(b) * r, np.sin(b) * r, 1.2 + 21.5 * t], .055, "ms_core" if i else "ms_warm", 8, scale=np.linspace(1.2, .4, 160))
        for z, r in ((1.15, .9), (6.9, 1.26), (13.0, 1.03)):
            k.lathe([(r, z - .07), (r + .07, z), (r, z + .07)], "ms_bronze", sides=48)
        k.put("SM_campus_swan_light")
        k = Kit(64)
        n = 9
        for s in (-1, 1):
            for i in range(n):                       # feathers: the first stands almost upright behind the light, the last sweeps low over the water
                u = i / (n - 1)
                tip = np.array([s * (2.2 + 11.2 * u ** .9), .55 * (i % 2) - .9 * u, 29.5 - 21.5 * u ** 1.12])
                q = np.array(bezier([(s * (1.1 + .5 * u), -.1 + .12 * i, .7), (s * (3.1 + 3.9 * u), .1 * i, 5.0 - 1.8 * u), (s * (3.9 + 7.9 * u), .1 * i, 17.5 - 12.0 * u), tuple(tip)], 44))
                v = np.linspace(0, 1, 44)
                wide = (1.55 - .25 * u) * np.sin(math.pi * np.clip(v * .90 + .09, 0, 1)) ** .62 * (1 - v ** 5)
                d = np.gradient(q, axis=0)
                d /= np.linalg.norm(d, axis=1, keepdims=True)
                side = np.cross(d, (0, 1, 0))
                side /= np.linalg.norm(side, axis=1, keepdims=True)
                P = np.stack([q + side * (wide * w)[:, None] * .62 + np.array((0, 1, 0)) * (.30 * w * w * wide)[:, None] for w in np.linspace(-1, 1, 9)])
                k.shell(P if s < 0 else P[::-1], .10, "ms_white", "ms_white", "ms_white_edge")
                k.sweep(q - (0, .07, 0), np.array([(-.045, -.045), (.045, -.045), (.045, .045), (-.045, .045)]), "ms_bronze", scale=np.linspace(1.5, .3, 44))
        k.put("SM_campus_swan_wings")
        for i in range(7):                           # drops of light that carry the energy round
            b = Kit(70)
            b.ball((0, 0, 0), .13, "ms_core", 12)
            b.lathe([(.20, -.02), (.22, 0), (.20, .02)], "ms_bronze", sides=24)
            site.mover(S.once("swan_drop", lambda: b), 0, 0, 2.6 + i * 1.7, "circle", 0, 1.0, radius=1.75 - .05 * i, speed=.8 + .12 * (i % 3), lift=.25, phase=i * 1.3)
        S.lotus_pads(k := Kit(65), lambda r: (lambda b, q: (math.cos(b) * q, math.sin(b) * q, math.sin(3 * b) > -.1))(r.random() * TAU, 3.0 + 3.3 * math.sqrt(r.random())), 46, .29, random.Random(8))
        k.put("SM_campus_swan_lotus")
        site.wall("court", ring(7.2), 0, .52, True, .8)
        site.post("court", 0, 0, 2.4, 0, 5)
        for i in range(8):
            b = TAU * (i + .5) / 8
            place(S.once("bench", S.bench), T(9.5 * math.cos(b), 9.5 * math.sin(b), .01, b + HALF))
            site.block("court", (9.5 * math.cos(b), 9.5 * math.sin(b), .25), (4.3, .7, .48), b + HALF)
            for e in (-1.1, .9):
                site.seat(9.5 * math.cos(b) - e * math.sin(b), 9.5 * math.sin(b) + e * math.cos(b), .01, b + (math.pi if i % 2 else 0))
        for s in (-1, 1):                            # the wings are lit from the water
            site.lamp(s * 4.6, -4.6, .7, 9000, 4200, 34, cone=46, aim=(s * .12, .42, 1))
            site.lamp(s * 4.6, 4.6, .7, 7000, 4200, 30, cone=46, aim=(s * .12, -.42, 1))
        site.lamp(0, 0, 8.0, 6000, 8000, 22)
    camp.keep.append((x, y, 11.5))


def works(at, face, half, free, first=0):
    """What hangs in a room of this house: reliefs of pale metal on deep blue boards, lit from above."""
    n = first
    for u in np.arange(-half + .85, half - .6, 1.45):
        if not free(u):
            continue

        def one(i=n % 4):
            k, a = Kit(80 + i), np.arange(40) / 40 * TAU
            k.box((0, 0, 0), (1.14, .05, 1.5), "ms_cloth_navy", bev=.01)
            k.bar([(-.57, -.02, -.75), (.57, -.02, -.75), (.57, -.02, .75), (-.57, -.02, .75)], .035, .05, "ms_bronze", closed=True, bev=.006, up=(0, 1, 0))
            k.bar([(-.45, -.10, .80), (.45, -.10, .80)], .05, .03, "ms_warm_soft", bev=.005)
            if i == 0:                               # a wing
                for j in range(8):
                    k.tube(bezier([(-.36, -.05, -.48), (-.30 + .05 * j, -.06, .1), (-.22 + .085 * j, -.05, .52 - .085 * j)], 16), .013, "ms_bronze", 6, scale=np.linspace(1.3, .5, 16))
            elif i == 1:                             # the phases of the moon over water
                for j in range(5):
                    k.ball((-.36 + j * .18, -.05, .30 + .12 * math.sin(j / 4 * math.pi)), .035 + .03 * math.sin(j / 4 * math.pi), "ms_white_edge", 10)
                for j in range(6):
                    k.tube([(x, -.05, -.08 - j * .09 + .025 * math.sin(x * 14 + j)) for x in np.linspace(-.42, .42, 30)], .009, "ms_bronze", 5)
            elif i == 2:                             # a lotus from above
                for r, c in ((.10, 8), (.24, 12)):
                    for j in range(c):
                        p = S.rot(S.petal(r, r + .19, .10, 8), TAU * j / c)
                        k.tube(np.c_[p[:, 0], np.full(len(p), -.045), p[:, 1]], .008, "ms_bronze", 5, True)
            else:                                    # the orbits of a small system
                for j, r in enumerate((.14, .25, .36, .46)):
                    k.tube(np.c_[np.cos(a) * r, np.full(40, -.045), np.sin(a) * r], .006, "ms_bronze", 5, True)
                    k.ball((r * math.cos(j * 2.1), -.05, r * math.sin(j * 2.1)), .035, "ms_white_edge", 10)
                k.ball((0, -.05, 0), .07, "ms_warm_soft", 12)
            return k
        place(S.once(f"relief_{n % 4}", one), T(*at(u, .15, 1.72), face))
        n += 1


def company(camp):
    """Friends who stand together: on the court, the landing, the forecourt and the terraces' feet."""
    r, site = random.Random(77), camp.site
    for x, y, z in ((236, 224, .62), (263, 221, .62), (240, 246, .62), (262, 250, .62), (233, 236, .62), (267, 236, .62), (243, 287, 1.25), (258, 281, 1.25), (238, 36, .06), (263, 33, .06), (244, 52, .06), (271, 46, .06), (229, 24, .06),
                    (236, 196, .05), (265, 196, .05), (239, 347, .06), (262, 346, .06), (192, 343, .06), (308, 343, .06), (335, 148, .06), (378, 147, .06), (246, 430, .06), (254, 452, .06), (48, 142.6, .06)):
        n = r.randint(2, 4)
        b = r.random() * TAU
        for i in range(n):
            t = b + TAU * i / n
            q = .62 + .12 * n
            site.stand.append(site.at(x + q * math.cos(t), y + q * math.sin(t), z, t + math.pi) + ["pupil:talk" if i % 3 else "pupil:stand"])


# ------------------------------------------------------------------ the stand at the track
AISLES = (-15.0, 8.0)


def grandstand(camp, x=112.0, y=129.6, L=66.0, rows=6):
    site, k = camp.site, Kit(91)
    for i in range(rows):
        h, yy = .42 * (i + 1), y + i * .95 + .5
        k.box((x, yy + .0, h / 2), (L, .97, h), "ms_white", bev=.02)
        ends = [x - L / 2 + .15, *(x + e + s * .95 for e in AISLES for s in (-1, 1)), x + L / 2 - .15]
        for a, b in zip(ends[::2], ends[1::2]):
            k.box(((a + b) / 2, yy - .20, h + .035), (b - a, .46, .07), "ms_bamboo_pale", bev=.012)
        k.bar([(x - L / 2 + .1, yy - .50, h - .05), (x + L / 2 - .1, yy - .50, h - .05)], .02, .03, "ms_warm_soft", bev=.004)
        site.block("sport", (x, yy, h / 2), (L, .97, h))
        for j, q in enumerate(np.arange(x - L / 2 + 1.2, x + L / 2 - 1, 1.15)):
            if min(abs(q - x - e) for e in AISLES) > 1.4 and ((j * 5 + i * 3) % 8 == 0 or (abs(q - x) < 9 and (j + i) % 3 == 0)):
                site.seat(q, yy - .30, h - .45 + .07, -HALF)
    for q in AISLES:             # two stairs of half steps lead up through the rows
        for i in range(rows):
            yy, h = y + i * .95 + .5 - .485 - .21, .42 * i + .21
            k.box((x + q, yy, h - .105), (1.7, .42, .21), "ms_white", bev=.012)
            site.block("sport", (x + q, yy, h - .105), (1.7, .42, .21))
            k.bar([(x + q - .8, yy - .19, h + .004), (x + q + .8, yy - .19, h + .004)], .05, .012, "ms_bronze", bev=.002)
    top, back = .42 * rows, y + rows * .95
    k.band([(x - L / 2, back + .05), (x + L / 2, back + .05)], top, top + 1.1, "ms_glass_rail")
    k.tube([(x - L / 2, back + .05, top + 1.12), (x + L / 2, back + .05, top + 1.12)], .03, "ms_bronze", 8)
    site.wall("sport", [(x - L / 2, back + .1), (x + L / 2, back + .1)], 0, top + 2.4)
    for s in (-1, 1):
        site.wall("sport", [(x + s * L / 2, y), (x + s * L / 2, back)], 0, top + 1.2)
        k.band([(x + s * (L / 2 + .05), y), (x + s * (L / 2 + .05), back)], 0, top * .55, "ms_white_edge", thick=.12)
    for p in np.linspace(x - L / 2 + 3, x + L / 2 - 3, 8):
        k.tube(bezier([(p, back + .7, 0), (p, back + 1.5, 4.2), (p, back - 1.2, 7.2), (p, y - .6, 7.6)], 20), .24, "ms_white_edge", 12, scale=np.linspace(1.3, .4, 20))
        site.post("sport", p, back + .8, .3, 0, 3)
    for j in range(4):           # four long feathers make the roof
        u, v = np.linspace(-1, 1, 49), np.linspace(-1, 1, 7)
        P = [[(x + a * (L / 2 + 3 - j * .6), y - 1.0 + j * 2.1 + b * 1.45 * (1 - .8 * abs(a) ** 5), 7.5 + j * .22 + .28 * (1 - b * b) + 1.5 * abs(a) ** 3.2) for a in u] for b in v]
        k.shell(P, .16, "ms_white", "ms_bamboo_pale", "ms_white_edge")
    k.put("SM_campus_grandstand")
    camp.dry.append((x, y + 2.6, L / 2, 4.4))
    for q in (-24, -8, 8, 24):
        site.lamp(x + q, y + 2, 6.8, 2800, 3200, 16, cone=62)
    camp.keep += [(x + q, y + 3, 7.5) for q in np.arange(-L / 2, L / 2 + 1, 6)]
    # the board of light at the far bend
    k, X, Y = Kit(92), 203.0, 62.0
    for s in (-1, 1):
        k.tube(bezier([(X + .5, Y + s * 4.2, 0), (X + .9, Y + s * 4.8, 3), (X, Y + s * 4.6, 7.8)], 14), .17, "ms_white_edge", 10, scale=np.linspace(1.3, .5, 14))
        site.post("sport", X + .5, Y + s * 4.2, .25, 0, 3)
    k.grid([[(X, v, z) for v in np.linspace(Y - 4.5, Y + 4.5, 8)] for z in (3.0, 7.6)], "ms_holo")
    for z in (3.0, 7.6):
        k.tube([(X, Y - 4.5, z), (X, Y + 4.5, z)], .03, "ms_teal", 6)
    for i in range(5):           # lanes and how far each runner is: bars, no words
        k.box((X - .03, Y + 3.6 - (1.5 + (i * 7 % 4) * .8) / 2, 6.9 - i * .8), (.02, 1.5 + (i * 7 % 4) * .8, .30), "ms_warm" if i == 1 else "ms_core", bev=.004)
    k.put("SM_campus_score_board")
    camp.cam("stadium", (176, 112, 1.75), (108, 134, 4.0), 80)


def full_house(camp):
    """The theatre hears a rehearsal, the dining hall is half full, two classes train, the track has its runners."""
    site = camp.site
    for (x0, x1, y0, y1), count in (((160, 204, 344, 378), 168), ((295, 341, 344, 378), 70), ((75, 150, 127, 137), 40), ((226, 274, 347, 375), 84)):
        free = [s for s in site.sit if x0 < s[0] / 100 < x1 and y0 < -s[1] / 100 < y1 and len(s) == 4]
        step = max(1, len(free) / count)
        for i in range(min(count, len(free))):
            free[int(i * step)].append("keep")
        print("full house", len(free))
    for cx, cy, z, rows, cols, turn in ((52, 172, .15, 3, 5, HALF), (96, 84, .07, 3, 6, HALF)):
        for i in range(rows):
            for j in range(cols):
                site.stand.append(site.at(cx + (j - cols / 2) * 2.1 + (i % 2), cy - i * 2.3, z, turn) + ["pupil:train"])
        site.stand.append(site.at(cx, cy + 3.4, z, -turn) + ["teacher"])
    for px, py, t in ((29.2, 152.2, HALF), (32.0, 153.2, HALF), (30.6, 150.6, HALF), (29.0, 158.8, -HALF), (32.3, 157.6, -HALF), (31.0, 160.4, -HALF), (45.6, 149.4, .2), (47.2, 149.9, math.pi + .2)):
        site.stand.append(site.at(px, py, .15, t) + ["pupil:train"])
    for lane, name in ((36.5, "a"), (41.5, "b"), (39, "c")):
        t = np.linspace(0, TAU, 49)
        line = np.c_[108.5 + np.where(np.cos(t) > 0, 1, -1) * np.minimum(1, np.abs(np.cos(t)) * 3) * 42 + np.cos(t) * lane, 80.5 + np.sin(t) * lane]
        site.walks.append(dict(name="track_" + name, body="runner", at=[site.at(*p, 0)[:2] for p in line], z=7))


# ------------------------------------------------------------------ gardens
def wave_bed(camp, line, wide, kinds, seed=0, tree=None, high=.34, dense=1.9):
    """A long bed with soft ends and a white edge: clipped green inside the rim, drifts of one plant after another in the middle."""
    q, r = np.array(line, float), random.Random(seed)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    t = np.linspace(0, d[-1], max(12, int(d[-1] / .9)))
    q = np.stack([np.interp(t, d, q[:, i]) for i in (0, 1)], 1)
    g = np.gradient(q, axis=0)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    n = np.stack([g[:, 1], -g[:, 0]], 1)
    u = t / d[-1]
    w = wide / 2 * (np.clip(np.sin(math.pi * np.clip(u, .004, .996)), 0, 1) ** .42) * (1 + .22 * np.sin(u * 9 + seed))
    ring = np.vstack([q + n * w[:, None], (q - n * w[:, None])[::-1]])
    if np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]) < 0:
        ring = ring[::-1]
    k = Kit(6)
    k.plate(ring, 0, high, "ms_soil", "ms_white_edge", "ms_white", [(-.16, .02), (-.14, 0), (0, 0), (0, 1)])
    k.put("SM_campus_wave_bed")
    camp.site.floor("terrace", ring, high - .02, thick=high)
    for i in range(int(d[-1] * wide * dense)):
        s = r.random()
        j = min(len(q) - 1, int(s * len(q)))
        v = r.uniform(-.86, .86)
        p = q[j] + n[j] * w[j] * v
        kind = "shrub" if abs(v) > .66 else kinds[int(s * len(kinds) * 1.999 + .8 * v) % len(kinds)]
        place(C.plant(kind), T(*p, high - .05, r.random() * TAU, r.uniform(.42, .58) if abs(v) > .66 else r.uniform(.6, .98)))
    if tree:
        for s in np.arange(6, d[-1] - 4, 11.0):
            j = min(len(q) - 1, int(s / d[-1] * len(q)))
            C.tree(tree, r.uniform(6.5, 8.5), (*q[j], high), int(s) + seed)
            camp.site.post("terrace", *q[j], .25, 0, 3)
            camp.keep.append((*q[j], 1.0))


def gardens(camp):
    """Waves of flowers on both sides of the avenue, round the jewel and in front of the shore; groves where a lawn would be bare."""
    wave = lambda x0, amp, y0, y1, ph=0.0, n=40: [(x0 + amp * math.sin((y - y0) * .075 + ph), y) for y in np.linspace(y0, y1, n)]
    warm, cool, mix = ("flower", "gold", "flower", "fern"), ("shrub2", "fern", "gold", "shrub2"), ("gold", "flower", "fern", "shrub2")
    for s in (-1, 1):
        M = lambda line: [(250 + s * (x - 250), y) for x, y in line]
        wave_bed(camp, M(wave(297, 3.0, 62, 116)), 3.4, warm, 3 + s, "krishnachura")
        wave_bed(camp, M(wave(304, 3.4, 74, 124, .8)), 2.6, cool, 5 + s)
        wave_bed(camp, M(wave(298, 2.6, 135, 184, 2.0)), 3.2, mix, 8 + s, "radhachura")
        wave_bed(camp, M([(x, 199.0 + 1.3 * math.sin(x * .09)) for x in np.linspace(300, 348, 40)]), 1.9, warm, 11 + s)
        wave_bed(camp, M([(x, 189.4 + .7 * math.sin(x * .11)) for x in np.linspace(292, 322, 40)]), 2.0, mix, 12 + s)
        wave_bed(camp, M([(x, 199.7 + .5 * math.sin(x * .2)) for x in np.linspace(258, 294, 40)]), 1.5, mix, 13 + s)
    for x0, y0, x1, y1, seed, tree in ((400, 141.6, 476, 141.6, 51, "palm"), (482, 148, 482, 186, 52, "krishnachura")):      # the courts
        t = np.linspace(0, 1, 50)
        q = np.c_[x0 + (x1 - x0) * t, y0 + (y1 - y0) * t]
        q[:, 1 if x1 != x0 else 0] += .5 * np.sin(t * 15)
        wave_bed(camp, q, 2.4, warm if seed % 2 else mix, seed, tree)
    b = np.radians(np.linspace(194, 234, 40))          # the jewel's front garden
    wave_bed(camp, np.c_[357 + 49.5 * np.cos(b), 167 + 37.5 * np.sin(b)], 3.4, warm, 21)
    b = np.radians(np.linspace(190, 220, 36))
    wave_bed(camp, np.c_[357 + 57 * np.cos(b), 167 + 44.5 * np.sin(b)], 2.6, cool, 22, "krishnachura")
    b = np.radians(np.linspace(278, 318, 36))
    wave_bed(camp, np.c_[357 + 49.5 * np.cos(b), 167 + 37.5 * np.sin(b)], 3.0, mix, 23)
    for x0, y0, x1, y1, seed in ((100, 236, 116, 255, 31), (384, 236, 400, 255, 32), (94, 276, 116, 330, 33), (384, 276, 406, 330, 34), (92, 402, 124, 412, 35), (376, 402, 408, 412, 36)):
        t = np.linspace(0, 1, 36)
        wave_bed(camp, np.c_[x0 + (x1 - x0) * t + 2.4 * np.sin(t * 7 + seed), y0 + (y1 - y0) * t], 3.0, (warm, cool, mix)[seed % 3], seed, ("radhachura", "krishnachura")[seed % 2])
    for s in (-1, 1):          # the long walk to the north garden, and the lawns before the houses
        for i, (y0, y1, tree) in enumerate(((393, 422, "palm"), (426, 458, None), (490, 516, None), (519, 546, "palm"))):
            wave_bed(camp, [(250 + s * (255.2 + .5 * math.sin(y * .22) - 250), y) for y in np.linspace(y0, y1, 36)], 2.3, (warm, mix, cool, warm)[i], 61 + i + s, tree)
        for i, (y0, y1) in enumerate(((268, 318), (326, 376), (396, 452))):
            wave_bed(camp, [(250 + s * (79.0 + .8 * math.sin(y * .13) - 250), y) for y in np.linspace(y0, y1, 50)], 2.6, (mix, warm, cool)[i], 71 + i + s, "krishnachura" if i % 2 else None)
    for s in (-1, 1):          # the forecourt: a row of palms over flowers, and a thread of water beside the way in
        wave_bed(camp, [(250 + s * 17.0, y) for y in np.linspace(25, 56, 40)], 2.1, warm, 44 + s, "palm")
        k, x = Kit(46), 250 + s * 7.9
        ring = [(x - .62, 34.6), (x + .62, 34.6), (x + .62, 54.4), (x - .62, 54.4)]
        k.flat(ring, .17, "ms_water_still")
        k.bar(np.c_[np.array(ring), np.full(4, .11)], .26, .24, "ms_white_edge", closed=True, bev=.02)
        for y in np.linspace(36.4, 52.6, 6):          # low clear jets
            k.tube(bezier([(x, y, .17), (x, y + .1, .95), (x, y + .5, .95), (x, y + .62, .17)], 12), .016, "ms_glass_dense", 5)
        camp.site.wall("gate", ring, 0, .3, True, .2)
        camp.keep += [(x, y, 1.3) for y in np.arange(34, 56, 1.2)]
        k.put("SM_campus_runnel")
    # a low fan of flowers closes the mirror pool towards the gate, and the mast stands in it
    a = np.radians(np.linspace(200, 340, 40))
    wave_bed(camp, np.c_[250 + 8.6 * np.cos(a), 75.5 + 6.2 * np.sin(a)], 2.0, warm, 41)
    r, ok, n = random.Random(8), S.open_lawn(camp.plan, 3.0), 0
    for _ in range(4000):        # groves: five to nine trees close together, ferns in their shade
        if n >= 24:
            break
        x, y = r.uniform(12, 488), r.uniform(30, 548)
        if not ok(x, y) or any(math.dist((x, y), (u, v)) < q + 8 for u, v, q in camp.keep) or any(math.dist((x, y), t["at"]) < 7 for t in camp.plan["tree"]) or abs(x - 250) < 54 and y < 202:
            continue
        n += 1
        kind = r.choice(("neem", "palm", "krishnachura", "palm", "radhachura", "rain_tree"))
        for i in range(r.randint(3, 6)):
            b, q = r.random() * TAU, 2.0 + 5.5 * r.random() ** .6
            p = (x + q * math.cos(b), y + q * math.sin(b))
            if ok(*p):
                C.tree(kind, r.uniform(7.5, 12.5) if kind != "rain_tree" else 10, p, i + n * 7)
                camp.keep.append((*p, 2.0))
        for i in range(26):
            b, q = r.random() * TAU, 6.5 * r.random() ** .5
            p = (x + q * math.cos(b), y + q * math.sin(b))
            if ok(*p):
                place(C.plant(r.choice(("fern", "fern", "gold", "shrub2", "palm"))), T(*p, 0, b * 3, r.uniform(.6, 1.05)))
    print("groves", n)


# ------------------------------------------------------------------ what lies outside
def tower(k, r, x, y, h, kind):
    """A tower of 2042 with floors, gardens and a crown. Few faces: it is never nearer than three hundred metres."""
    w, turn, n = r.uniform(11, 17), r.random() * TAU, 20
    a = np.arange(n) / n * TAU
    sup = lambda p: np.c_[np.sign(np.cos(a)) * np.abs(np.cos(a)) ** p, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** p]
    base = sup(.5) * (w, w * r.uniform(.62, 1.0))
    mat = r.choice(("ms_far_c", "ms_far_a", "ms_far_c", "ms_far_d"))

    def ring(u):
        if kind == "twist":
            return S.rot(base * (1 - .28 * u), turn + u * 1.5) + (x, y)
        if kind == "sail":
            return S.rot(base * (1, 1 - .72 * u ** 2), turn) + (x, y)
        if kind == "waist":
            return S.rot(base * (1 - .5 * math.sin(math.pi * min(1, u * 1.15)) * .5), turn + .3 * u) + (x, y)
        return S.rot(base * (1 - .12 * u), turn) + (x, y)
    parts = 9
    for i in range(parts):
        u0, u1 = i / parts, (i + .86) / parts if kind != "sail" else (i + 1) / parts
        P = [np.c_[ring(u), np.full(n, u * h)] for u in (u0, (u0 + u1) / 2, u1)]
        k.grid([np.vstack([p, p[:1]]) for p in P], mat)
        if kind != "sail":          # a sky garden between two parts
            k.plate(offset(ring(u1), .9), u1 * h - .5, u1 * h + .5, "ms_turf" if i % 2 else "ms_white", "ms_white", "ms_white", [(0, 0), (0, 1)])
            k.grid([np.vstack([q, q[:1]]) for q in (np.c_[offset(ring(u1), -2.2), np.full(n, u1 * h)], np.c_[offset(ring((i + 1) / parts), -2.2), np.full(n, (i + 1) / parts * h)])], "ms_far_b")
    for j in range(0, n, 4 if kind != "sail" else 2):
        k.tube([(*ring(u)[j], u * h) for u in np.linspace(0, 1.04, 12)], .55, "ms_white", 4)
    k.plate(ring(1.0), h - .4, h + .6, "ms_solar", "ms_white", "ms_white", [(0, 0), (0, 1)])
    if r.random() < .6:
        k.tube([(x, y, h), (x, y, h + r.uniform(10, 26))], .5, "ms_white", 5, scale=[1, .2])


def villa(k, r, x, y):
    """White floors over glass under a green roof."""
    w, l, turn, n = r.uniform(7, 12), r.uniform(5, 8), r.uniform(-.5, .5), 18
    a = np.arange(n) / n * TAU
    ring = lambda q, dx: S.rot(np.c_[np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .35 * (w + q) + dx, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .35 * (l + q)], turn) + (x, y)
    fl = r.randint(2, 4)
    for f in range(fl):
        dx = 1.6 * math.sin(f * 2 + x)
        k.band(ring(-1.4, dx), f * 3.5, f * 3.5 + 3.1, "ms_far_c", closed=True)
        k.plate(ring(.4, dx), f * 3.5 + 3.05, f * 3.5 + 3.55, "ms_turf" if f == fl - 1 else "ms_lime", "ms_white", "ms_bamboo_pale", [(0, 0), (0, 1)])


def edge_of_the_city(camp):
    """The school stands where the city ends: water meadows, palms and white houses first, towers with sky gardens behind them."""
    r, b = random.Random(12), camp.plan["boundary"]
    lo, hi = b.min(0), b.max(0)
    near = lambda x, y: math.hypot(max(lo[0] - x, 0, x - hi[0]), max(lo[1] - y, 0, y - hi[1]))
    k = Kit(2)
    for i in range(-9, 14):
        for j in range(-9, 15):
            x0, y0 = i * 100.0, j * 100.0
            if math.hypot(x0 + 50 - 250, y0 + 50 - 280) > 1150 or (lo[0] <= x0 < hi[0] and lo[1] <= y0 < hi[1] - 60):
                continue
            k.flat([(x0, y0), (x0 + 100, y0), (x0 + 100, y0 + 100), (x0, y0 + 100)], -.09, "ms_turf")
    k.put("SM_campus_meadow")
    k, full = Kit(3), []
    for _ in range(600):         # water
        x, y, q = r.uniform(-420, 920), r.uniform(-380, 940), r.uniform(18, 52)
        if near(x, y) < q * 1.5 + 14 or near(x, y) > 330 or y < -10 and y > -90 - q or any(math.dist((x, y), p[:2]) < q * 1.5 + p[2] * 1.5 for p in full):
            continue
        a = np.arange(40) / 40 * TAU
        m = np.c_[x + np.cos(a) * q * (1.35 + .22 * np.sin(3 * a + x)), y + np.sin(a) * q * (.85 + .18 * np.cos(2 * a + y))]
        k.flat(offset(m, 1.6), -.06, "ms_soil")
        k.flat(m, -.02, "ms_water_still")
        full.append((x, y, q))
        if len(full) > 26:
            break
    k.put("SM_campus_meadow_water")
    k, houses = Kit(4), 0
    for _ in range(3000):
        x, y = r.uniform(-420, 920), r.uniform(-420, 980)
        if houses >= 90 or near(x, y) < 42 or near(x, y) > 380 or -70 < y < 0 or any(math.dist((x, y), p[:2]) < p[2] * 1.6 + 12 for p in full):
            continue
        villa(k, r, x, y)
        full.append((x, y, 9))
        houses += 1
    k.put("SM_campus_white_houses")
    k, n = Kit(5), 0
    for _ in range(4000):
        b_, d = r.random() * TAU, r.uniform(430, 1000)
        x, y = 250 + d * math.cos(b_), 280 + d * math.sin(b_)
        if near(x, y) < 300 or n >= 96 or any(math.dist((x, y), p[:2]) < p[2] * 1.6 + 26 for p in full):
            continue
        tower(k, r, x, y, r.uniform(48, 105) if r.random() < .6 else r.uniform(105, 205), r.choice(("twist", "sail", "waist", "plain", "plain")))
        full.append((x, y, 14))
        n += 1
    k.put("SM_campus_far_towers")
    far = [C.external(q) for q in ("SM_trees_rain_tree_l2", "SM_trees_krishnachura_l2", "SM_trees_banyan_l2", "SM_trees_rain_tree_l2")]
    count = 0
    for _ in range(30000):
        if count >= 2600:
            break
        x, y = r.uniform(-500, 1000), r.uniform(-460, 1060)
        d = near(x, y)
        wood = math.sin(x * .021 + 1) + math.sin(y * .019) + .6 * math.sin((x + y) * .043)
        if d < 7 or d > 480 or -46 < y < 1 or wood < (-.9 if d < 40 else .25) or any(math.dist((x, y), p[:2]) < p[2] * 1.42 for p in full[:27]) or any(abs(x - p[0]) < 13 and abs(y - p[1]) < 10 for p in full[27:]):
            continue
        place(far[count % 4], T(x, y, -.1, count, r.uniform(7, 15) / 11))
        count += 1
    print("edge: water", sum(p[2] > 15 for p in full), "houses", houses, "towers", n, "trees", count)
