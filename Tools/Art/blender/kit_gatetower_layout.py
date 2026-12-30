"""Writes the three assembled Gate towers as placement lists. Plain Python, no Blender:  python kit_gatetower_layout.py <out dir>

Each item: piece id, mesh asset, 'at' (metres), 'rot' (degrees; turn about X, then Y, then Z) and 'scale', all in the modelling frame
(Z up, front -Y), and the same thing for Unreal: 'ue_loc' in cm and 'ue_quat' [x, y, z, w]. The mirror between the two frames is Y."""
import json
import math
import os
import random
import sys

AP = {n: 2 / math.tan(math.pi / n) for n in (8, 12, 16, 24)}
LIFT = 4.0


def quat(rot):
    (cx, sx), (cy, sy), (cz, sz) = [(math.cos(math.radians(a) / 2), math.sin(math.radians(a) / 2)) for a in rot]
    w = cx * cy * cz + sx * sy * sz
    x = sx * cy * cz - cx * sy * sz
    y = cx * sy * cz + sx * cy * sz
    z = cx * cy * sz - sx * sy * cz
    return x, y, z, w


class Tower:
    def __init__(self, rank, seed):
        self.rank, self.items, self.rng = rank, [], random.Random(seed)
        self.decks = []
        self.dx = {n: 0.0 for n in AP}  # how far each shell's axis is set back towards -X

    def add(self, name, at, rot=(0, 0, 0), scale=(1, 1, 1)):
        x, y, z, w = quat(rot)
        self.items.append(dict(piece="kit.gatetower." + name, asset="SM_gatetower_" + name, at=[round(v, 4) for v in at], rot=[round(v, 3) for v in rot], scale=[round(v, 4) for v in scale],
                               ue_loc=[round(at[0] * 100, 2), round(-at[1] * 100, 2), round(at[2] * 100, 2)], ue_quat=[round(-x, 6), round(y, 6), round(-z, 6), round(w, 6)]))

    # ---- polar helpers: facet k of an n-sided shaft, 0 at the front, counting towards +X
    def facet(self, name, n, k, z, out=0.0, side=0.0, tilt=0.0):
        a = math.radians(-90 + 360 / n * k)
        r = AP[n] + out
        self.add(name, (self.dx[n] + r * math.cos(a) - side * math.sin(a), r * math.sin(a) + side * math.cos(a), z), (tilt, 0, 360 / n * k))

    def vertex(self, name, n, k, z, out=0.0):
        """The corner between facet k and facet k + 1."""
        t = 360 / n * (k + 0.5)
        a, r = math.radians(-90 + t), AP[n] / math.cos(math.pi / n) + out
        self.add(name, (self.dx[n] + r * math.cos(a), r * math.sin(a), z), (0, 0, t))

    def collar(self, n, z, riser=None, stair=None, dark=False, bare=()):
        """riser: the facet the service riser climbs; its hatch lane alternates with every collar. stair: the facet with the way out to the stair.
        Under each facet that is concrete hang the runs of rust and water that the girder sheds. bare: facets that are open or steel."""
        lane = "ab"[len(self.decks) % 2]
        self.decks.append(z)
        for k in range(n):
            self.facet("collar_service_" + lane if k == riser else "collar_stair" if k == stair else "collar", n, k, z)
            self.vertex(f"collar_corner_{n}", n, k, z)
            q = k if k <= n // 2 else k - n
            if q not in bare and self.rng.random() < 0.8:
                self.facet("drip" + ("_dark" if dark else "") + self.rng.choice(("", "_b")), n, k, z - 1.0, 0.0)

    def run(self, name, a, b, unit, roll=0.0, start=0.0, end=0.0):
        """Repeats a +Z unit piece from a to b, stretching it a little to fit."""
        d = [q - p for p, q in zip(a, b)]
        L = math.sqrt(sum(v * v for v in d))
        u = [v / L for v in d]
        rot = (0, math.degrees(math.acos(u[2])), math.degrees(math.atan2(u[1], u[0])))
        span = L - start - end
        n = max(1, round(span / unit))
        for i in range(n):
            s = start + span * i / n
            self.add(name, [p + v * s for p, v in zip(a, u)], rot, (1, 1, span / n / unit))
        return rot, u

    def stay(self, top, foot, yaw):
        """A stay from a collar to a ground anchor with fittings at both ends. foot: anchor centre on the ground."""
        for s in (-0.7, 0.7):
            c, si = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            a = (foot[0] + c * s - si * 0.10, foot[1] + si * s + c * 0.10, foot[2] + 2.65)
            b = (top[0] + c * s, top[1] + si * s, top[2])
            rot, _ = self.run("stay_cable", a, b, 10.0, start=1.4, end=1.2)
            back, _ = self.run("stay_socket", b, a, 1e9)
            self.items.pop()
            self.add("stay_socket", a, rot)
            self.add("stay_socket", b, back)
        self.add("stay_anchor", foot, (0, 0, yaw + 180))

    def aim(self, name, a, d, face):
        """A wall piece at a whose own -Y looks along 'face' (degrees, 0 = -Y) and whose +Z leans over to follow direction d along the wall."""
        t = math.radians(face)
        across = d[0] * math.cos(t) + d[1] * math.sin(t)
        self.add(name, a, (0, math.degrees(math.atan2(across, d[2])), face))

    def chain(self, pts, faces):
        """A chain over corner points, a padeye with its shackle at each end. pts[0] and pts[-1] are the pins; faces: which way each padeye looks."""
        ends = []
        for p, q, f in ((pts[0], pts[1], faces[0]), (pts[-1], pts[-2], faces[1])):
            d = [b - a for a, b in zip(p, q)]
            L = math.sqrt(sum(v * v for v in d))
            t = math.radians(f)
            out = (math.sin(t), -math.cos(t), 0.0)
            self.aim("chain_lug", [v - 0.40 * o for v, o in zip(p, out)], d, f)
            ends.append([v + 0.385 * e / L for v, e in zip(p, d)])   # the bow of the shackle
        pts = [ends[0]] + list(pts[1:-1]) + [ends[1]]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            L = math.dist(a, b)
            if i < len(pts) - 2:
                self.run("chain", a, b, 4.0)
                continue
            n = max(1, round((L - 3.6) / 4.0) + 1)      # the last unit has an odd number of links
            f = L / ((n - 1) * 4.0 + 3.6)
            cut = [x + (y - x) * (n - 1) * 4.0 * f / L for x, y in zip(a, b)]
            if n > 1:
                self.run("chain", a, cut, 4.0 * f)
                for it in self.items[-(n - 1):]:
                    it["scale"] = [1, 1, round(f, 4)]
            self.run("chain_end", cut, b, 3.6 * f)
            self.items[-1]["scale"] = [1, 1, round(f, 4)]


def pick(t, last, k, L):
    """A blank lift that differs from the one below it and the one beside it."""
    s = t.rng.choice([v for v in ("", "_b", "_c", "_d") if v not in (last.get((k, L - 1)), last.get((k - 1, L)))])
    last[k, L] = s
    return s


def shell(t, tiers, stop, open_from, dark=False, brick=0, slots=None, shear=0.10, burst=None):
    """tiers: [(sides, lifts)]. stop: lift where the right half ends and lattice begins. open_from: first lift with an open slot.
    slots: {sides: half width of the slot in facets (0 = one facet)}. burst: {(sides, facet, lift): kind}, seams torn open over three lifts. Returns [(sides, first lift, lifts)]."""
    d = "_dark" if dark else ""
    lv, out, last = 0, [], {}
    torn = {(n, k, L + i) for (n, k, L) in (burst or {}) for i in range(3)}
    for (n, _), (m, _) in zip(tiers, tiers[1:]):  # same rule as cap(): the next shell stands 0.6 m in from the back
        t.dx[m] = t.dx[n] + AP[m] - AP[n] + 0.6
    for ti, (n, lifts) in enumerate(tiers):
        hw = (slots or {}).get(n, 0)
        for i in range(lifts):
            L = lv + i
            z = L * LIFT + (0.4 * ti)
            for k in range(-n // 2 + 1, n // 2 + 1):
                kk = k if k >= 0 else k + n
                front, back = abs(k) <= hw, n // 2 - abs(k) <= hw
                right = 0 < k < n // 2
                if L < open_from:
                    if k == 0 and L == 0:
                        t.facet("portal", n, kk, z)
                        continue
                elif front or back:
                    if (n, k, L) in (burst or {}):
                        s = ("", "_b")[burst[n, k, L]]
                        t.facet("panel_seal_burst" + s, n, kk, z)
                        t.facet("rift_leak" + s, n, kk, z)
                    elif dark and (n, k, L) not in torn:
                        t.facet("panel_seal", n, kk, z)
                    continue
                if right and L >= stop:
                    t.facet("panel_seal" if dark else "panel_lattice", n, kk, z)
                    continue
                r = t.rng.random()
                if L < brick:
                    name = "panel_brick"
                elif dark:
                    name = "panel_plain_dark" + pick(t, last, k, L)
                elif r < shear and L >= open_from and min(abs(k) - hw, n // 2 - abs(k) - hw) <= 2:
                    name = "panel_sheared" + ("", "_b", "_c")[last.setdefault("shear", t.rng.randrange(3)) % 3]
                    last["shear"] += 1
                elif r < shear + 0.10:
                    name = "panel_window"
                elif r < shear + 0.19:
                    name = "panel_vent"
                else:
                    name = "panel_plain" + pick(t, last, k, L)
                t.facet(name, n, kk, z)
            for k in range(n):
                a, b = k if k <= n // 2 else k - n, k + 1 if k + 1 <= n // 2 else k + 1 - n
                solid = [not (abs(q) <= hw or n // 2 - abs(q) <= hw) for q in (a, b)]
                edge = L >= open_from and solid[0] != solid[1]
                bare = L >= stop and (0 < a < n // 2 or 0 < b < n // 2)
                if edge or bare:
                    t.vertex("jamb_seal" if dark else "jamb", n, k, z)
                elif L >= open_from and not any(solid):
                    if dark:
                        t.vertex("jamb_seal", n, k, z)
                else:
                    t.vertex("rib" + d, n, k, z)
        out.append((n, lv, lifts, 0.4 * ti))
        lv += lifts
        t.add(f"cap_{n}", (t.dx[n], 0, lv * LIFT + 0.4 * ti))
    return out


def foot(t, n, dark=False, skip=()):
    for k in range(n):
        if k not in skip and k != 0 and k != n - 1:
            t.vertex("buttress_dark" if dark else "buttress", n, k, 0.0, 0.05)


def plaza(t, half_x, front, back, gate=True, posts=((-1, -1), (1, 1)), z=-0.12, drain=None):
    """Flags, cordon wall with gates, hall, covered walk, lights. The cordon is a rectangle on the 4 m grid. drain: the row (y) of the covered drain."""
    nx = round(half_x / 4)
    for i in range(-nx, nx):
        for j in range(round(front / 4), round(back / 4)):
            band = j % 3 == 0
            if j * 4 + 2 == drain:
                t.add("plaza_drain", (i * 4 + 2, j * 4 + 2, z), (0, 0, 180 if t.rng.random() < 0.5 else 0))
                continue
            t.add("plaza_tile_band" if band else "plaza_tile_b" if t.rng.random() < 0.18 else "plaza_tile", (i * 4 + 2, j * 4 + 2, z), (0, 0, 0 if band else 90 * t.rng.randrange(4)))
    skip = {-1, 0} if gate else set()
    turn = 2
    wall = [(i * 4 + 2, back, 180) for i in range(-nx, nx)] + [(i * 4 + 2, front, 0) for i in range(-nx, nx) if i not in skip and i != turn]
    wall += [(s * half_x, j * 4 + 2, 90 * s) for s in (-1, 1) for j in range(round(front / 4), round(back / 4))]
    for q, (x, y, deg) in enumerate(wall):
        t.add("cordon_wall_b" if q % 5 == 2 else "cordon_wall", (x, y, 0), (0, 0, deg))
    if gate:
        t.add("cordon_gate", (0, front, 0))
        t.add("road_apron", (0, front - 0.55, 0))
        for x in (-4.6, 4.6):
            t.add("bollard", (x, front - 0.75, 0), (0, 0, t.rng.uniform(0, 360)))
    t.add("cordon_turnstile", (turn * 4 + 2, front, 0))
    for i in range(-nx, nx):
        if i not in skip:
            t.add("kerb", (i * 4 + 2, front - 0.22, z))
    for sx, sy in posts:
        t.add("watch_post", (sx * (half_x - 3.2), (front if sy < 0 else back) - sy * 3.2, 0), (0, 0, 0 if sy < 0 else 180))
    for sx in (-1, 1):
        t.add("floodlight", (sx * (half_x - 1.5), front + 12, 0), (0, 0, 90 * -sx + 180 if sx < 0 else 90))
    for i in range(4):
        t.add("barricade", (-7.0 - 2.3 * i, front - 2.6 - 0.25 * (i % 2), z), (0, 0, t.rng.uniform(-12, 12)))
    t.add("barricade_stack", (-half_x + 6.2, front + 1.0, 0), (0, 0, 180))
    t.add("guard_corner", (5.9, front + 2.0, 0), (0, 0, -24))


def yard(t, items):
    """Things that people have put down: (piece, x, y, turn)."""
    for name, x, y, turn in items:
        t.add(name, (x, y, 0.008 if name == "plaza_gully" else 0), (0, 0, turn))
        if name == "plaza_gully":
            t.items[-1]["at"][2], t.items[-1]["ue_loc"][2] = -0.12, -12.0


def feeder(t, gen, row, ramp, turn, pillar):
    """A generator's cables to its pillar by the tower: south from the set, a quarter turn, east through a cable ramp on the walking line, a
    second turn, north. gen: where the set stands (turned 90). row: y of the eastward line. ramp: x of the ramp. turn: x of the northward line."""
    def run(a, b, deg):
        L = math.dist(a, b)
        n = max(1, round(L / 2.0))
        for i in range(n):
            q = (i + 0.5) / n
            t.add("cable_run", (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, 0), (0, 0, deg + 180 * t.rng.randrange(2)), (round(L / n / 2.0, 4), 1, 1))
    t.add("generator", (*gen, 0), (0, 0, 90))
    x0, y0 = gen[0], gen[1] - 2.1
    assert y0 - 1 - row > 0.3 and ramp - 2.2 - x0 - 1 > 0.3 and turn - 1 - ramp - 2.2 > 0.3 and pillar - 1 - row - 1 > 0.3, (gen, row, ramp, turn, pillar)
    run((x0, y0), (x0, row + 1), 90)
    t.add("cable_bend", (x0, row + 1, 0), (0, 0, -90))
    run((x0 + 1, row), (ramp - 2.2, row), 0)
    t.add("cable_ramp", (ramp, row, 0))
    run((ramp + 2.2, row), (turn - 1, row), 0)
    t.add("cable_bend", (turn - 1, row, 0))
    run((turn, row + 1), (turn, pillar - 1), 90)
    t.add("feeder_pillar", (turn, pillar, 0))


def services(t, tiers, kr, ks, dark=False):
    """The riser climbs one facet of the tall half, the escape stair another. kr, ks: {sides: facet}. The ladder changes lane at every collar."""
    lane = 0
    for n, first, lifts, dz in tiers:
        for i in range(lifts):
            z = (first + i) * LIFT + dz
            under = [z - d for d in t.decks if -0.05 < z - d < 0.45]     # a tier starts 0.4 above the deck it stands on
            deck = bool(under)
            low = deck or first + i == 0
            lane += deck
            t.facet("riser_" + "ab"[lane % 2] + ("_landing" if low else ""), n, kr[n], z - (under[0] if deck else 0.0))
            if deck and under[0] > 0.05:
                t.items[-1]["scale"] = [1, 1, round((LIFT + under[0]) / LIFT, 4)]
            if ks:
                t.facet("stair_bay", n, ks[n], z, 1.42)


def rank_f():
    """About 36 m. A neighbourhood tower: eight sides, brick at the foot, two collars, scaffold on the short half."""
    t = Tower("F", 11)
    tiers = shell(t, [(8, 6)], stop=4, open_from=1, brick=1, shear=0.22)
    for z in (8.0, 16.0):
        t.collar(8, z, 5, 6, bare=(0, 4, 1, 2, 3) if z > 16 else (0, 4))
    t.add("headframe_small", (0, 0, 24.4))
    t.add("mast", (-3.6, 3.0, 24.4))
    foot(t, 8)
    services(t, tiers, {8: 5}, {8: 6})
    t.add("rift_small", (0, 0, 2.5))
    t.add("rift_echo", (0.7, -2.2, 5.0), (0, 0, 205))
    for L, name in enumerate(("scaffold_c", "scaffold_b", "scaffold", "scaffold_bare")):
        t.facet(name, 8, 2, L * 4.0 + (0.1 if L else 0.0), 0.30 if L < 2 else 1.5)
    t.facet("cooling_rack", 8, 7, 10.4, 0.05)
    t.facet("sensor_rack", 8, 7, 18.5, 0.05)
    t.facet("sensor_rack_b", 8, 1, 10.4, 0.05)
    t.facet("warning_lamp", 8, 7, 23.0)
    t.facet("warning_lamp", 8, 3, 23.4)
    t.facet("davit", 8, 1, 16.0, 0.8)
    plaza(t, 20, -32, 12, posts=((-1, -1),), drain=-10)
    t.add("hall", (11.0, -21.0, 0))
    t.add("rank_plate", (-10.6, -11.6, 0), (0, 0, 20))
    for j in range(3):
        t.add("walkway", (0, -8.4 - 4 * j, 0))
    feeder(t, (-16.8, -15.4), -19.2, -9.3, -5.2, -10.6)
    yard(t, [("cable_drum", -14.2, -12.2, 24), ("toolbox_pile", 10.0, -3.4, -70), ("water_point", 17.9, -12.8, -90), ("planter", 3.9, -28.6, 90), ("planter", -3.6, -15.6, 90),
             ("plaza_gully", -7.3, -24.6, 12), ("sandbag_row", 12.8, -8.9, 4), ("bollard", -2.4, -6.9, 0), ("bollard", 2.4, -6.9, 0)])
    t.stay((-3.9, 3.9, 15.4), (-13.0, 9.6, 0), 45 + 0)
    return t, 36.0


def rank_d():
    """About 92 m. Sixteen, twelve, then eight sides; the short half stops at half height and lattice carries on."""
    t = Tower("D", 23)
    tiers = shell(t, [(16, 6), (12, 7), (8, 5)], stop=10, open_from=1, slots={16: 1, 12: 0, 8: 0}, shear=0.16)
    kr, ks = {16: 11, 12: 8, 8: 5}, {16: 12, 12: 9, 8: 6}
    for n, z in ((16, 8.0), (16, 16.0), (16, 24.0), (12, 32.4), (12, 40.4), (12, 52.4), (8, 60.8), (8, 68.8)):
        open_ = (0, n // 2) + ((1, -1, 7, -7) if n == 16 else ()) + (tuple(range(1, n // 2)) if z > 44 else ())
        t.collar(n, z, kr[n], ks[n], bare=open_)
    x8, x12 = t.dx[8], t.dx[12]
    t.add("headframe_large", (x8, 0, 73.2))
    t.add("mast", (x8 - 3.7, 3.2, 73.2))
    foot(t, 16)
    services(t, tiers, kr, ks)
    t.add("rift_large", (0, 0, 2.5))
    for a, y, z, s in ((205, -5.5, 6.0, 1), (160, -5.8, 15.0, 1), (230, -3.8, 27.0, 1), (190, -3.6, 38.0, 1)):
        t.add("rift_echo", ((1.6 if a > 200 else -1.8) + (x12 if z > 24 else 0), y, z), (0, 0, a))
    nets = ("scaffold_c", "scaffold_b", "scaffold", "scaffold_bare")
    for L in range(0, 5):
        for k in (4, 5):
            t.facet(nets[(L * 3 + k * 2) % 4 if L else (0, 3)[k - 4]], 16, k, L * 4.0 + (0.1 if L else 0.0), 0.30 if L < 2 else 1.5)
    for n, k, z, one in ((16, 13, 10.4, ""), (16, 3, 18.4, ""), (12, 10, 34.8, "_single"), (12, 7, 42.8, ""), (12, 2, 34.8, ""), (8, 7, 71.2, "_single")):
        t.facet("cooling_rack" + one, n, k, z, 0.05)
    for n, k, z, v in ((16, 14, 18.4, ""), (16, 2, 18.4, "_b"), (12, 10, 46.0, "_b"), (12, 11, 34.8, "_c"), (12, 1, 34.8, ""), (8, 7, 63.2, "_c"), (12, 11, 42.8, "")):
        t.facet("sensor_rack" + v, n, k, z, 0.05)
    for n, z in ((12, 43.0), (8, 71.6)):
        for k in range(1, n, 2):
            if k not in (kr[n], ks[n]) and (n, k) not in ((12, 7), (8, 7), (12, 11)):
                t.facet("warning_lamp", n, k, z)
    t.facet("davit", 12, 2, 52.4, 0.75)
    t.facet("davit", 16, 13, 24.0, 0.75)
    plaza(t, 28, -44, 28, posts=((-1, -1), (1, 1)), drain=-18)
    t.add("rank_plate", (-7.4, -22.0, 0), (0, 0, 12))
    for j in range(4):
        t.add("walkway", (0, -13.5 - 4 * j, 0))
    t.add("hall", (15.5, -28.0, 0), (0, 0, 0))
    feeder(t, (-21.5, -24.0), -28.3, -11.5, -4.5, -16.4)
    feeder(t, (-18.6, -24.0), -27.5, -12.2, -5.6, -16.4)
    yard(t, [("cable_drum", -17.0, -19.6, -30), ("cable_drum", -15.2, -20.6, 70), ("toolbox_pile", 15.5, -7.4, -50), ("water_point", 25.6, -20.0, -90),
             ("planter", 4.2, -39.0, 90), ("planter", 4.2, -35.8, 90), ("planter", -4.2, -34.0, 90), ("plaza_gully", -9.0, -33.0, 8), ("plaza_gully", 9.6, -20.4, -20), ("sandbag_row", 18.0, -16.6, 2),
             ("bollard", -2.4, -11.8, 0), ("bollard", 2.4, -11.8, 0), ("barricade_stack", -12.0, -14.5, 30)])
    for y in (-20.0, 20.0):
        t.stay((x12 - 6.5, math.copysign(3.9, y), 51.8), (-24.0, y, 0), 90 - math.copysign(43, y) + (180 if y > 0 else 0))
        t.stay((x8 - 3.7, math.copysign(3.4, y), 68.2), (-24.0, y * 0.45, 0), 90 - math.copysign(22, y) + (180 if y > 0 else 0))
    return t, 93.0


def rank_b():
    """About 181 m, sealed. Dark concrete, black plates over the slot, chains across it, blades coming through all the same."""
    t = Tower("B", 37)
    burst = {(24, 1, 3): 0, (24, -1, 7): 1, (16, 1, 11): 1, (16, -1, 19): 0, (12, 0, 31): 1, (16, 8, 15): 0}
    tiers = shell(t, [(24, 11), (16, 13), (12, 10), (8, 5)], stop=26, open_from=0, dark=True, slots={24: 2, 16: 1, 12: 0, 8: 0}, burst=burst)
    kr = {24: 16, 16: 11, 12: 8, 8: 5}
    zt = [11 * 4, 24 * 4 + 0.4, 34 * 4 + 0.8, 39 * 4 + 1.2]
    hw = {24: 2, 16: 1, 12: 0, 8: 0}
    for n, z in ((24, 12.0), (24, 28.0), (24, zt[0]), (16, 60.4), (16, 76.4), (16, zt[1]), (12, 112.8), (12, 124.8), (12, zt[2]), (8, 149.2), (8, zt[3])):
        steel = [q for q in range(-n // 2 + 1, n // 2 + 1) if abs(q) <= hw[n] or n // 2 - abs(q) <= hw[n] or (z > 105 and 0 < q < n // 2)]
        t.collar(n, z, kr[n], dark=True, bare=steel)
    top = zt[3] + 0.4
    x8, x12, x16 = t.dx[8], t.dx[12], t.dx[16]
    t.add("seal_lid", (x8, 0, top - 0.02))
    t.add("headframe_sealed", (x8, 0, top + 0.3))
    t.add("mast", (x8 - 3.8, 3.2, top))
    t.add("mast", (x8 - 3.8, -3.2, top))
    for k in range(0, 24):
        if k not in (0, 1, 22, 23):
            t.vertex({2: "buttress_dark_r", 21: "buttress_dark_l"}.get(k, "buttress_dark"), 24, k, 0.0, 0.05)
    services(t, tiers, kr, None, dark=True)
    for n, k, z, v in ((24, 19, 14.4, "_b"), (24, 4, 30.4, ""), (24, 8, 14.4, "_c"), (16, 13, 48.6, ""), (16, 3, 62.8, "_b"), (16, 13, 79.0, "_c"), (12, 10, 99.2, "_b"), (12, 9, 115.2, "_c"), (12, 10, 127.2, ""), (8, 6, 151.6, "_c")):
        t.facet("sensor_rack" + v, n, k, z, 0.05)
    for n, k, z in ((24, 20, 14.4), (16, 5, 62.8), (12, 9, 99.2)):
        t.facet("cooling_rack_single", n, k, z, 0.05)
    # Chains over the slot. Each is held by a padeye with a shackle at both ends and bears on every corner it crosses. Where a seam has torn, one
    # of the pair has been let go; the other crosses above the tear. ends: 0 = both of an X, 1 = only the chain that climbs to +X, -1 = the other.
    for n, w, z0, z1, ends in ((24, 2, 1.55, 10.0, 0), (24, 2, 14.4, 26.0, 1), (24, 2, 30.4, 42.0, -1), (16, 1, 46.6, 58.4, 1), (16, 1, 62.8, 74.4, 0), (16, 1, 78.8, 94.4, -1), (12, 0, 99.2, 110.8, 0), (12, 0, 115.2, 122.8, 0), (8, 0, 139.6, 147.2, 0)):
        step = 360 / n
        R = AP[n] / math.cos(math.pi / n)
        for s, off in ((1, 0.0), (-1, 0.34)):        # s: the side the chain climbs to
            if ends and s != ends:
                continue
            q = 2 * w + 1
            pts = []
            for i in range(q + 1):
                b = math.radians(-s * step * (w + 0.5) + s * step * i)
                rr = R + (0.75 if i in (0, q) else 0.60 + off)
                pts.append([t.dx[n] + rr * math.sin(b), -rr * math.cos(b), z0 + (z1 - z0) * i / q])
            faces = [-s * step * (w + 0.5), s * step * (w + 0.5)]
            if n == 24 and z0 < 7:
                # The slot's corners carry buttresses here: the padeye goes on the flank of the fin, 1.35 out, and looks across the slot.
                b = math.radians(faces[0])
                out, tan = (math.sin(b), -math.cos(b)), (math.cos(b), math.sin(b))
                rr = R + 0.05 + 1.35
                pts[0] = [t.dx[n] + rr * out[0] + s * 0.92 * tan[0], rr * out[1] + s * 0.92 * tan[1], z0]
                faces[0] = faces[0] + 90 * s
            t.chain(pts, faces)
    for z, n in ((43.0, 24), (zt[1] - 8, 16), (zt[2] - 1.4, 12), (zt[3] - 1.0, 8)):
        for k in range(1, n, max(2, n // 6)):
            if k != kr[n]:
                t.facet("warning_lamp", n, k, z)
    plaza(t, 40, -48, 36, posts=((-1, -1), (1, -1), (-1, 1), (1, 1)), drain=-22)
    t.add("rank_plate", (-8.0, -30.0, 0), (0, 0, 10))
    t.add("rank_plate", (8.0, -30.0, 0), (0, 0, -10))
    t.add("hall", (23.0, -34.0, 0))
    for i in range(6):
        t.add("barricade", (-6.0 + 2.4 * i, -24.0, 0), (0, 0, t.rng.uniform(-10, 10)))
    for k, (gx, gy) in enumerate(((-30.5, -30.0), (-27.4, -30.3), (-24.3, -29.8))):
        feeder(t, (gx, gy), -35.4 + 0.8 * k, -17.0 + 0.3 * k, -10.4 - 1.1 * k, -20.6)
    yard(t, [("cable_drum", -21.0, -25.6, -30), ("toolbox_pile", 24.0, -22.0, -20), ("water_point", 37.6, -26.0, -90),
             ("planter", 4.4, -42.5, 90), ("planter", -4.4, -42.5, 90), ("planter", 4.4, -39.0, 90), ("plaza_gully", -11.0, -36.0, 8), ("plaza_gully", 11.5, -25.5, -20), ("sandbag_row", 14.0, -20.4, 3),
             ("sandbag_row", 16.9, -20.3, -2), ("barricade_stack", -14.0, -31.5, 24), ("barricade_stack", 13.2, -28.5, -60)])
    for i in range(3):
        a = 135 + 45 * i
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.stay((x16 + 9.0 * c, 9.0 * s, zt[1] - 0.6), (36.0 * c, 33.0 * s, 0), a - 90)
        t.stay((x12 + 6.6 * c, 6.6 * s, zt[2] - 0.6), (31.0 * c, 28.0 * s, 0), a - 90)
    # Two raking props on the stepped side push back against the stays: the whole tower reads as something held up and held in. Each stands
    # square to its own facet, ends on a pinned shoe across two ribs, and the shoe hangs from the collar, whose ring takes the push round.
    rake, pin_z = math.radians(14.14), zt[1] - 2.2
    for k in (3, 5):
        a = math.radians(-90 + 22.5 * k)
        c, s = math.cos(a), math.sin(a)
        t.facet("raker_shoe", 16, k, pin_z)
        pin = (x16 + (AP[16] + 1.25) * c, (AP[16] + 1.25) * s, pin_z)
        pad = 2.075
        r0 = AP[16] + 1.25 + (pin_z - pad) * math.tan(rake)
        base = (x16 + r0 * c, r0 * s, pad)
        t.add("raker_foot", (x16 + (r0 + 0.05) * c, (r0 + 0.05) * s, 0), (0, 0, 22.5 * k - 90))
        L = math.dist(base, pin)
        u = [(q - p) / L for p, q in zip(base, pin)]
        head = [p - v * 4.2 for p, v in zip(pin, u)]
        rot, _ = t.run("raker", [p + v * 0.12 for p, v in zip(base, u)], head, 12.0)
        t.add("raker_head", head, rot)
    return t, 179.0


PROUD = ("panel_window", "panel_vent", "panel_sheared", "panel_sheared_b", "panel_sheared_c")
CARRIED = (("riser", 0.0, 4.0), ("stair_bay", -0.1, 5.1), ("collar_stair", -1.0, 1.1), ("cooling_rack", -0.8, 2.8), ("sensor_rack", 0.0, 4.0), ("scaffold", -0.3, 4.7))


def settle(t):
    """A hood, a window frame or a strapped break stands 0.3 to 0.5 m proud of the wall, so none may sit behind pipes, racks, the stair or a
    scaffold that is tied close to the wall. Those lifts become blank ones that differ from every neighbour. Uses its own dice, so that nothing else in a list moves."""
    dice, rows = random.Random(77), [i for i in t.items if i["piece"].startswith("kit.gatetower.panel_plain")]
    for i in t.items:
        name = i["piece"][14:]
        if name not in PROUD:
            continue
        x, y, z = i["at"]
        for o in t.items:
            c = next((c for c in CARRIED if o["piece"][14:].startswith(c[0])), None)
            away = math.dist((x, y), o["at"][:2])
            if c and away < (0.6 if c[0] == "scaffold" else 1.9) and z + 0.05 < o["at"][2] + c[2] and o["at"][2] + c[1] < z + 3.95:
                near = {q["piece"] for q in rows if math.dist(q["at"], i["at"]) < 4.6}
                i["piece"] = dice.choice([v for v in ("kit.gatetower.panel_plain" + e for e in ("", "_b", "_c", "_d")) if v not in near] or ["kit.gatetower.panel_plain_d"])
                i["asset"] = "SM_gatetower_" + i["piece"][14:]
                rows.append(i)
                break
    for n, i in enumerate([i for i in t.items if i["piece"][14:].startswith("panel_sheared")]):    # no two alike next to each other
        i["piece"] = "kit.gatetower.panel_sheared" + ("_c", "", "_b")[n % 3]
        i["asset"] = "SM_gatetower_" + i["piece"][14:]


def main(out):
    os.makedirs(out, exist_ok=True)
    for fn in (rank_f, rank_d, rank_b):
        t, h = fn()
        settle(t)
        counts = {}
        for i in t.items:
            counts[i["piece"]] = counts.get(i["piece"], 0) + 1
        path = os.path.join(out, f"placement_gatetower_rank_{t.rank.lower()}.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"schema": "gatetower.placement.1", "rank": "%s", "height_m": %s, "frame": "metres, Z up, front -Y; ue_* fields are cm and Unreal axes",\n "counts": %s,\n "items": [\n' % (t.rank, h, json.dumps(counts)))
            f.write(",\n".join("  " + json.dumps(i) for i in t.items) + "\n ]}\n")
        print("PLACEMENT", path, len(t.items), "items")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
