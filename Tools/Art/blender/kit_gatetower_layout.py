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

    def collar(self, n, z):
        for k in range(n):
            self.facet("collar", n, k, z)
            self.vertex(f"collar_corner_{n}", n, k, z)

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

    def chain(self, a, b):
        self.run("chain", a, b, 4.0)


def shell(t, tiers, stop, open_from, dark=False, brick=0, slots=None, shear=0.10, lattice_to=None):
    """tiers: [(sides, lifts)]. stop: lift where the right half ends and lattice begins. open_from: first lift with an open slot.
    slots: {sides: half width of the slot in facets (0 = one facet)}. Returns [(sides, first lift, lifts)]."""
    d = "_dark" if dark else ""
    lv, out = 0, []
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
                    if dark:
                        t.facet("panel_seal", n, kk, z)
                    continue
                if right and L >= stop:
                    t.facet("panel_seal" if dark else "panel_lattice", n, kk, z)
                    continue
                r = t.rng.random()
                if L < brick:
                    name = "panel_brick"
                elif dark:
                    name = "panel_plain_dark"
                elif r < shear and L >= open_from and min(abs(k) - hw, n // 2 - abs(k) - hw) <= 2:
                    name = "panel_sheared"
                elif r < shear + 0.10:
                    name = "panel_window"
                elif r < shear + 0.19:
                    name = "panel_vent"
                else:
                    name = "panel_plain" if r < 0.68 else "panel_plain_b"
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


def plaza(t, half_x, front, back, gate=True, posts=((-1, -1), (1, 1)), z=-0.12):
    """Flags, cordon wall with gates, hall, covered walk, lights. The cordon is a rectangle on the 4 m grid."""
    nx = round(half_x / 4)
    for i in range(-nx, nx):
        for j in range(round(front / 4), round(back / 4)):
            band = j % 3 == 0
            t.add("plaza_tile_band" if band else "plaza_tile", (i * 4 + 2, j * 4 + 2, z), (0, 0, 0 if band else 90 * t.rng.randrange(4)))
    skip = {-1, 0} if gate else set()
    turn = 2
    for i in range(-nx, nx):
        x = i * 4 + 2
        t.add("cordon_wall", (x, back, 0), (0, 0, 180))
        if i in skip or i == turn:
            continue
        t.add("cordon_wall", (x, front, 0))
    if gate:
        t.add("cordon_gate", (0, front, 0))
    t.add("cordon_turnstile", (turn * 4 + 2, front, 0))
    for j in range(round(front / 4), round(back / 4)):
        t.add("cordon_wall", (half_x, j * 4 + 2, 0), (0, 0, 90))
        t.add("cordon_wall", (-half_x, j * 4 + 2, 0), (0, 0, -90))
    for sx, sy in posts:
        t.add("watch_post", (sx * (half_x - 3.2), (front if sy < 0 else back) - sy * 3.2, 0), (0, 0, 0 if sy < 0 else 180))
    for sx in (-1, 1):
        t.add("floodlight", (sx * (half_x - 1.5), front + 12, 0), (0, 0, 90 * -sx + 180 if sx < 0 else 90))
    for i in range(5):
        t.add("barricade", (-6.4 - 2.3 * i, front - 2.6 - 0.25 * (i % 2), 0), (0, 0, t.rng.uniform(-12, 12)))


def services(t, tiers, facet_l, lo, hi, dark=False):
    """The riser climbs one facet of the tall half, the escape stair another; coolers, sensors and lamps hang between collars."""
    for n, first, lifts, dz in tiers:
        kr, ks = round(facet_l[0] * n) % n, round(facet_l[1] * n) % n
        for i in range(lifts):
            L = first + i
            z = L * LIFT + dz
            if L >= lo:
                t.facet("riser", n, kr, z, 0.02)
                if not dark:
                    t.facet("stair_bay", n, ks, z, 0.28)


def rank_f():
    """About 36 m. A neighbourhood tower: eight sides, brick at the foot, two collars, scaffold on the short half."""
    t = Tower("F", 11)
    tiers = shell(t, [(8, 6)], stop=4, open_from=1, brick=1, shear=0.22)
    for z in (8.0, 16.0):
        t.collar(8, z)
    t.add("headframe_small", (0, 0, 24.4))
    t.add("mast", (-3.6, 3.0, 24.4))
    foot(t, 8)
    services(t, tiers, (0.62, 0.75), 0, 6)
    t.add("rift_small", (0, 0, 2.5))
    t.add("rift_echo", (0.7, -2.2, 5.0), (0, 0, 205))
    for L in (1, 2, 3):
        t.facet("scaffold", 8, 2, L * 4.0 + 0.1, 0.30 if L else 0)
    t.facet("scaffold", 8, 2, 0.0, 0.30)
    t.facet("cooling_rack", 8, 7, 9.0, 0.05)
    t.facet("sensor_rack", 8, 7, 16.6, 0.05)
    t.facet("sensor_rack", 8, 1, 8.6, 0.05)
    t.facet("warning_lamp", 8, 7, 23.0)
    t.facet("warning_lamp", 8, 3, 23.4)
    t.facet("davit", 8, 1, 16.0, 0.8)
    plaza(t, 20, -32, 12, posts=((-1, -1),))
    t.add("hall", (11.0, -21.0, 0))
    t.add("rank_plate", (-5.8, -13.0, 0), (0, 0, 14))
    for j in range(3):
        t.add("walkway", (0, -8.4 - 4 * j, 0))
    t.stay((-3.9, 3.9, 15.4), (-13.0, 9.6, 0), 45 + 0)
    return t, 36.0


def rank_d():
    """About 92 m. Sixteen, twelve, then eight sides; the short half stops at half height and lattice carries on."""
    t = Tower("D", 23)
    tiers = shell(t, [(16, 6), (12, 7), (8, 5)], stop=10, open_from=1, slots={16: 1, 12: 0, 8: 0}, shear=0.16)
    for n, z in ((16, 8.0), (16, 16.0), (16, 24.0), (12, 32.4), (12, 40.4), (12, 52.4), (8, 60.8), (8, 68.8)):
        t.collar(n, z)
    x8, x12 = t.dx[8], t.dx[12]
    t.add("headframe_large", (x8, 0, 73.2))
    t.add("mast", (x8 - 3.7, 3.2, 73.2))
    foot(t, 16)
    services(t, tiers, (0.66, 0.75), 0, 18)
    t.add("rift_large", (0, 0, 2.5))
    for a, y, z, s in ((205, -5.5, 6.0, 1), (160, -5.8, 15.0, 1), (230, -3.8, 27.0, 1), (190, -3.6, 38.0, 1)):
        t.add("rift_echo", ((1.6 if a > 200 else -1.8) + (x12 if z > 24 else 0), y, z), (0, 0, a))
    for L in range(0, 5):
        for k in (4, 5):
            t.facet("scaffold", 16, k, L * 4.0 + 0.1, 0.30)
    for n, k, z in ((16, 13, 9.0), (16, 3, 17.0), (12, 9, 33.4), (12, 8, 41.4), (12, 2, 33.4), (8, 5, 61.8)):
        t.facet("cooling_rack", n, k, z, 0.05)
    for n, k, z in ((16, 14, 20.4), (16, 2, 20.4), (12, 10, 45.0), (12, 11, 33.0), (12, 1, 33.0), (8, 7, 61.4), (8, 7, 69.4)):
        t.facet("sensor_rack", n, k, z, 0.05)
    for n, z in ((12, 43.0), (8, 71.6)):
        for k in range(1, n, 2):
            t.facet("warning_lamp", n, k, z)
    t.facet("davit", 12, 2, 52.4, 0.75)
    t.facet("davit", 16, 13, 24.0, 0.75)
    plaza(t, 28, -44, 28, posts=((-1, -1), (1, 1)))
    t.add("rank_plate", (-7.4, -22.0, 0), (0, 0, 12))
    for j in range(4):
        t.add("walkway", (0, -13.5 - 4 * j, 0))
    t.add("hall", (15.5, -28.0, 0), (0, 0, 0))
    for y in (-20.0, 20.0):
        t.stay((x12 - 6.5, math.copysign(3.9, y), 51.8), (-24.0, y, 0), 90 - math.copysign(43, y) + (180 if y > 0 else 0))
        t.stay((x8 - 3.7, math.copysign(3.4, y), 68.2), (-24.0, y * 0.45, 0), 90 - math.copysign(22, y) + (180 if y > 0 else 0))
    return t, 93.0


def rank_b():
    """About 181 m, sealed. Dark concrete, black plates over the slot, chains across it, blades coming through all the same."""
    t = Tower("B", 37)
    tiers = shell(t, [(24, 11), (16, 13), (12, 10), (8, 5)], stop=26, open_from=0, dark=True, slots={24: 2, 16: 1, 12: 0, 8: 0})
    zt = [11 * 4, 24 * 4 + 0.4, 34 * 4 + 0.8, 39 * 4 + 1.2]
    for n, z in ((24, 12.0), (24, 28.0), (24, zt[0]), (16, 60.4), (16, 76.4), (16, zt[1]), (12, 112.8), (12, 124.8), (12, zt[2]), (8, 149.2), (8, zt[3])):
        t.collar(n, z)
    top = zt[3] + 0.4
    x8, x12, x16 = t.dx[8], t.dx[12], t.dx[16]
    t.add("seal_lid", (x8, 0, top - 0.02))
    t.add("headframe_sealed", (x8, 0, top + 0.3))
    t.add("mast", (x8 - 3.8, 3.2, top))
    t.add("mast", (x8 - 3.8, -3.2, top))
    for k in range(0, 24):
        if k not in (0, 1, 22, 23):
            t.vertex("buttress_dark", 24, k, 0.0, 0.05)
    services(t, tiers, (0.66, 0.75), 0, 39, dark=True)
    for n, first, lifts, dz in tiers:
        for z in range(first, first + lifts, 5):
            if z % 2 == 0 or n < 16:
                t.facet("sensor_rack", n, round(0.82 * n), z * 4 + dz + 1.2, 0.05)
    # Crossed chains over the slot, one X between each pair of collars, lugs on the jambs either side.
    for n, hw, z0, z1 in ((24, 2, 0.8, 11.0), (24, 2, 14.0, 26.8), (24, 2, 30.0, 42.6), (16, 1, 46.2, 58.8), (16, 1, 62.4, 74.8), (16, 1, 78.4, 94.8), (12, 0, 98.8, 111.2), (12, 0, 114.8, 123.2), (8, 0, 139.0, 147.6)):
        ang = math.radians(360 / n * (hw + 0.5))
        R = AP[n] / math.cos(math.pi / n)
        x, y = R * math.sin(ang), -R * math.cos(ang)
        deg = math.degrees(ang)
        for s in (-1, 1):
            for z in (z0, z1):
                t.add("chain_lug", (t.dx[n] + s * (x + 0.10), y - 0.36, z), (0, 0, s * deg * 0.5))
        # Each chain bears on every corner it crosses, so it follows the curve of the shaft instead of cutting through it.
        for s, off in ((-1, 0.0), (1, 0.34)):
            pts = []
            for q in range(2 * hw + 2):
                b, rr = s * ang * (1 - 2 * q / (2 * hw + 1)), R + 0.62 + off
                pts.append((t.dx[n] + rr * math.sin(b), -rr * math.cos(b), z0 + (z1 - z0) * q / (2 * hw + 1)))
            for u, v in zip(pts, pts[1:]):
                t.chain(u, v)
    for n, k, z, side in ((24, 0, 15.0, 2.0), (24, 1, 31.0, -2.0), (16, 0, 47.0, -2.0), (16, 0, 80.0, 2.0), (12, 0, 100.0, 0.0), (12, 0, 126.6, 0.95), (8, 0, 139.8, 0.0)):
        t.facet("rift_leak", n, k, z, 0.10, side)
        t.items[-1]["scale"] = [1.7, 1.7, 1.45]
    for z, n in ((43.0, 24), (zt[1] - 8, 16), (zt[2] - 1.4, 12), (zt[3] - 1.0, 8)):
        for k in range(1, n, max(2, n // 6)):
            t.facet("warning_lamp", n, k, z)
    plaza(t, 40, -48, 36, posts=((-1, -1), (1, -1), (-1, 1), (1, 1)))
    t.add("rank_plate", (-8.0, -30.0, 0), (0, 0, 10))
    t.add("rank_plate", (8.0, -30.0, 0), (0, 0, -10))
    t.add("hall", (23.0, -34.0, 0))
    for i in range(6):
        t.add("barricade", (-6.0 + 2.4 * i, -24.0, 0), (0, 0, t.rng.uniform(-10, 10)))
    for i in range(3):
        a = 135 + 45 * i
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.stay((x16 + 9.0 * c, 9.0 * s, zt[1] - 0.6), (36.0 * c, 33.0 * s, 0), a - 90)
        t.stay((x12 + 6.6 * c, 6.6 * s, zt[2] - 0.6), (31.0 * c, 28.0 * s, 0), a - 90)
    # Two raking props on the stepped side push back against the stays: the whole tower reads as something held up and held in.
    for s in (-1, 1):
        t.add("raker_foot", (35.5, s * 10.0, 0))
        t.run("raker", (35.4, s * 10.0, 2.2), (x16 + 9.6, s * 3.4, zt[1] - 2.2), 12.0)
    return t, 179.0


def main(out):
    os.makedirs(out, exist_ok=True)
    for fn in (rank_f, rank_d, rank_b):
        t, h = fn()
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
