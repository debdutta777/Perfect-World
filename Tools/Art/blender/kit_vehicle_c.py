"""The city bus and the tram car: riveted panels on a rounded box, opening windows with guard bars, seats and poles inside."""
import math

from mathutils import Vector

from kit_vehicle_lib import (FRONT, SIDE, Shell, circle, cushion, dense, disc, ease, panel, pill, place, raw, ribbon, ring_round, rounded, rrect, spline, sweep, turn, tyre)
from kit_vehicle_fit import BLACK, CHROME, GLASS, plate, round_lamp, steering_wheel, wiper
from pwkit import piece

RUBBER, STEEL, CREAM, LINING = "rubber", "steel_bare", "vehicle_paint_cream", "vehicle_lining_cream"


class Coach:
    """Shared coachwork. u runs along the body: u(x, s) is the point of side s (+1 left, -1 right) at x; walls are v = z - z0."""

    def __init__(self, p, shell, lower, upper, seam=0.0016):
        self.p, self.S, self.lower, self.upper, self.seam = p, shell, lower, upper, seam
        self.L = shell.total / 2

    def u(self, x, s):
        a = self.S.inv(x, self.S.z0 + 0.8, SIDE)[0]
        return a if s > 0 else -a

    def skin(self, u0, u1, z0, z1, mat, holes=(), step=(0.16, 0.10), fold=0.018, hole_fold=0.02, notch=None, lift=0.0, gap=None):
        a, b = min(u0, u1), max(u0, u1)
        z = self.S.z0
        out = notch if notch else dense(rounded([(a, z0 - z, 0.004), (b, z0 - z, 0.004), (b, z1 - z, 0.004), (a, z1 - z, 0.004)], 0.004, 2), 0.06)
        panel(self.p, self.S, out, mat, list(holes), step, fold, hole_fold, gap=self.seam if gap is None else gap, lift=lift)

    def rivets(self, line, n, r=0.006):
        """A row of domed rivets as one light mesh."""
        v, f = [], []
        for k in range(n):
            t = (k + 0.5) / n
            u = line[0][0] + (line[1][0] - line[0][0]) * t
            w = line[0][1] + (line[1][1] - line[0][1]) * t
            q, nn = self.S.both(u, w)
            t1 = nn.orthogonal().normalized()
            t2 = nn.cross(t1)
            base = len(v)
            for ring, h in ((1.0, -0.0004), (0.72, 0.0021)):
                v += [q + (t1 * math.cos(a) + t2 * math.sin(a)) * r * ring + nn * h for a in [math.pi * i / 4 for i in range(8)]]
            v.append(q + nn * 0.0030)
            f += [(base + i, base + (i + 1) % 8, base + 8 + (i + 1) % 8, base + 8 + i) for i in range(8)] + [(base + 8 + i, base + 8 + (i + 1) % 8, base + 16) for i in range(8)]
        return v, f

    def window(self, u0, u1, z0, z1, open_=0.0, bars=3, frame="vehicle_rim_silver"):
        """Aluminium-framed sliding pair behind a rubber gasket; open_ slides one pane over the other."""
        p, S, z = self.p, self.S, self.S.z0
        hole = rrect(u0, u1, z0 - z, z1 - z, 0.045, 5)
        ribbon(p, S, dense(hole, 0.05), 0.024, 0.007, RUBBER)
        mid = (u0 + u1) / 2
        rail = dense(rrect(u0 + 0.012, u1 - 0.012, z0 - z + 0.012, z1 - z - 0.012, 0.035, 4), 0.06)
        ribbon(p, S, rail, 0.026, 0.014, frame, lift=-0.026)
        for a, b, lift in ((u0 + 0.014, mid + 0.018, -0.020), (mid - 0.018, u1 - 0.014, -0.030)):
            if lift < -0.025:
                a, b = a - (mid - u0 - 0.03) * open_, b - (mid - u0 - 0.03) * open_
            pane = dense(rrect(a, b, z0 - z + 0.018, z1 - z - 0.018, 0.012, 3), 0.10)
            panel(p, S, pane, GLASS, [], 0.25, lift=lift, thick=0.004)
            for e in (a, b):
                ribbon(p, S, dense([(e, z0 - z + 0.02), (e, z1 - z - 0.02)], 0.12, False), 0.020, 0.010, frame, closed=False, lift=lift - 0.003)
        for k in range(bars):
            w = z0 - z + (z1 - z0) * (0.16 + 0.15 * k)
            pts, _n = S.path(dense([(u0 - 0.02, w), (u1 + 0.02, w)], 0.12, False), -0.055)
            p.tube(pts, 0.0075, STEEL, sides=8)

    def leaf(self, u0, u1, z0, z1, mat, lift=-0.035, glass_from=0.32, split=0.62):
        """One leaf of a folding door: pressed panel below, two panes above, rubber on its meeting edges."""
        p, S, z = self.p, self.S, self.S.z0
        h = z1 - z0
        a, b = z0 - z + h * glass_from, z1 - z - 0.09
        m = a + (b - a) * split
        holes = [rrect(u0 + 0.055, u1 - 0.055, a, m - 0.02, 0.035, 5), rrect(u0 + 0.055, u1 - 0.055, m + 0.02, b, 0.035, 5)]
        out = dense(rrect(u0, u1, z0 - z, z1 - z, 0.012, 3), 0.05)
        panel(p, S, out, mat, [dense(q, 0.05) for q in holes], (0.10, 0.10), thick=0.026, lift=lift)
        for q in holes:
            panel(p, S, dense(q, 0.05), GLASS, [], 0.2, lift=lift - 0.010, thick=0.004)
            ribbon(p, S, dense(q, 0.04), 0.016, 0.006, RUBBER, lift=lift)
        for e in (u0, u1):
            ribbon(p, S, dense([(e, z0 - z + 0.01), (e, z1 - z - 0.01)], 0.1, False), 0.020, 0.010, RUBBER, closed=False, lift=lift - 0.004)
        w = (z0 - z) + h * 0.22
        ribbon(p, S, dense(rrect(u0 + 0.07, u1 - 0.07, w - h * 0.13, w + h * 0.05, 0.02, 3), 0.05), 0.012, 0.005, mat, lift=lift)

    def roof(self, mat, rho=0.86, step=(0.16, 0.05)):
        """Cove above the gutter plus the crown between, built as longitudinal strips."""
        S, L = self.S, self.L
        v1 = S.v_at(rho)
        for s in (0, 1):
            panel(self.p, S, dense([(s * L, S.h), ((s + 1) * L, S.h), ((s + 1) * L, v1), (s * L, v1)], 0.06), mat, [], step, 0.0)
        n = 200
        edge = [S.pos(2 * L * k / n, v1) for k in range(n)]
        xf, xr, b = S.prof(S.z1)
        P, N, F = [], [], []
        m = 12
        for j in range(m + 1):
            for k in range(n):
                t = j / m
                q = S.pos(2 * L * k / n, v1)
                rho_ = rho * (1 - t)
                x, y = S.xm + (q.x - S.xm) * (1 - t), q.y * (1 - t)
                pw, r = S.power(x, y)

                def zz(xx, yy, rr):
                    return S.z1 + (S.top(xx, yy) - S.z1) * max(0.0, 1 - rr ** pw) ** (1 / r)
                P.append(Vector((x, y, zz(x, y, max(rho_, 1e-3)))))
        import numpy as np
        G = np.array(P).reshape(m + 1, n, 3)
        du = np.roll(G, -1, 1) - np.roll(G, 1, 1)
        dv = np.gradient(G, axis=0)
        nn = np.cross(du, dv)
        nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=2))[:, :, None]
        nn[-1, :, :] = (0, 0, 1)
        for k in range(n):
            nn[0, k] = S.normal(2 * L * k / n, v1)
        N = [Vector(q) for q in nn.reshape(-1, 3).tolist()]
        for j in range(m):
            F += [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for k in range(n)]
        raw(self.p, P, F, mat, N)
        return edge


def grab(p, x, y, z, drop=0.16):
    """A hanging strap handle."""
    p.box((x - 0.012, y - 0.002, z - drop), (x + 0.012, y + 0.002, z), "vehicle_vinyl_black", bevel=0.001, segments=1)
    p.tube([(x, y + dy, z - drop + dz) for dy, dz in ((0, 0), (-0.045, -0.075), (0.045, -0.075))], 0.007, "plastic_white", sides=8, closed=True)


def coach_seat(p, x, y, z, w, mat, face=1):
    """A two-place bus bench on a tubular frame with a grab rail along the back."""
    s = face
    foot = lambda fx, fy: z if abs(fy) < 0.77 else max([z] + [0.435 + math.sqrt(0.597 ** 2 - (fx - c) ** 2) for c in (B_FRONT, B_REAR) if abs(fx - c) < 0.59])  # stands on the wheel box
    cushion(p, (0.42, w, 0.075), mat, 0.03, 0.012, 0, 0, (x, y, z + 0.36), (0, -3 * s, 0), seg=(6, 10, 3), dent=0.006)
    cushion(p, (0.46, w, 0.060), mat, 0.028, 0.010, 0, 0, (x - s * 0.20, y, z + 0.63), (0, -100 if s > 0 else 100, 0), seg=(6, 10, 3))
    for sy in (-1, 1):
        yy = y + sy * (w / 2 - 0.035)
        p.tube([(x + s * 0.17, yy, foot(x + s * 0.17, yy)), (x + s * 0.16, yy, z + 0.355), (x - s * 0.18, yy, z + 0.355)], 0.012, STEEL, sides=8)
        p.tube([(x - s * 0.20, yy, foot(x - s * 0.20, yy)), (x - s * 0.20, yy, z + 0.38), (x - s * 0.275, yy, z + 0.90)], 0.012, STEEL, sides=8)
    p.tube([(x - s * 0.275, y - w / 2 + 0.035, z + 0.90), (x - s * 0.285, y - w / 2 + 0.06, z + 0.935), (x - s * 0.285, y + w / 2 - 0.06, z + 0.935), (x - s * 0.275, y + w / 2 - 0.035, z + 0.90)], 0.013, STEEL, sides=10)


# ------------------------------------------------------------ the bus
B_R, B_FRONT, B_REAR, B_TRACK = 0.48, 2.92, -2.65, 1.07


def bus_wheel(p, at=(0, 0, 0), side=1):
    """A 20-inch steel disc wheel: ten studs, hand holes, deep dish and a chunky lorry tyre."""
    tyre(p, B_R, 0.270, 0.260, at=at, side=side, lugs=30, per=3, groove=0.011, ribs=3)
    turn(p, [(0.225, 0.070), (0.240, 0.100), (0.256, 0.112), (0.272, 0.120), (0.285, 0.118), (0.287, 0.108), (0.270, 0.098), (0.262, 0.06), (0.262, -0.08), (0.285, -0.115), (0.27, -0.12), (0.24, -0.09)], "vehicle_rim_silver", at, 80, side)
    y = spline([(0.10, 0.030), (0.150, 0.032), (0.185, 0.050), (0.232, 0.085)])
    disc(p, y, 0.09, 0.232, 8, lambda a: circle(a, 0.194, 0.024 / 0.194, 0.018, 20), "vehicle_rim_silver", at, side, 0.028)
    turn(p, [(0, 0.105), (0.055, 0.103), (0.078, 0.092), (0.086, 0.060), (0.092, 0.028)], BLACK, at, 40, side)
    turn(p, [(0.235, -0.04), (0.20, -0.09), (0, -0.09)], BLACK, at, 40, side)
    for k in range(10):
        a = 2 * math.pi * k / 10
        nut = [p.cylinder((0, 0.026, 0), (0, 0.052, 0), 0.0145, STEEL, sides=6, bevel=0.002), p.cylinder((0, 0.05, 0), (0, 0.066, 0), 0.008, STEEL, sides=10, bevel=0.001)]
        place(nut, (0.128 * math.cos(a), 0, 0.128 * math.sin(a)))
        place(nut, at, (0, 0, 0 if side > 0 else 180))


def bus(p, wheels):
    paint, waist = "vehicle_paint_blue", "vehicle_paint_yellow"
    z0, belt, sill, head, z1 = 0.34, 1.42, 1.47, 2.24, 2.54
    S = Shell(ring_round(4.93, 1.25, 0.34, 0.20, 5, 2), z0, z1, lambda z: (4.93 - 0.16 * ease(1.35, 2.7, z), -4.95 + 0.05 * ease(1.4, 2.6, z), 1.25 - 0.045 * ease(1.3, 2.6, z)),
              lambda x, y: 2.885 - 0.05 * (x / 4.95) ** 4, lambda x, y: (7, 2.3), None, ref=(7, 2.3), half=1.2, rise=0.34, grid=(330, 40))
    c = Coach(p, S, paint, CREAM)
    u, L = c.u, c.L
    doors = {1: [(3.52, 4.42), (-1.35, -0.25)], -1: []}
    bays = {1: [(3.52, 2.32), (2.32, 1.20), (1.20, -0.25), (-1.35, -2.48), (-2.48, -3.57), (-3.57, -4.66)],
            -1: [(3.57, 2.32), (2.32, 1.24), (1.24, 0.12), (0.12, -0.98), (-0.98, -2.08), (-2.08, -3.37), (-3.37, -4.66)]}
    rivets_v, rivets_f = [], []

    def rivet(a, b, n):
        v, f = c.rivets((a, b), n)
        k = len(rivets_v)
        rivets_v.extend(v)
        rivets_f.extend(tuple(i + k for i in q) for q in f)
    lining_holes = []
    for s in (1, -1):
        edges = [x for bay in bays[s] for x in bay]
        for i, (a, b) in enumerate(bays[s]):
            ua, ub = u(a, s), u(b, s)
            lo, hi = min(ua, ub), max(ua, ub)
            # Lower side: skirt with the wheel cut, then the waist panel.
            notch = None
            for cx in (B_FRONT, B_REAR):
                if b < cx + 0.62 and a > cx - 0.62:
                    pts = [(a, z0 + 0.004)] + [(x, z) for x, z in [(cx + 0.575 * math.cos(math.radians(t)), 0.44 + 0.575 * math.sin(math.radians(t))) for t in range(-8, 189, 7)] if b < x < a and z > z0 + 0.004]
                    if pts[-1][0] > b + 1e-3:
                        x, z = pts[-1]
                        pts += [(b, z0 + 0.004)] if z < z0 + 0.09 else [(b, 0.44 + math.sqrt(max(0, 0.3306 - (b - cx) ** 2)))]
                    if len(pts) > 1 and pts[1][1] > z0 + 0.10:
                        pts[0] = (a, 0.44 + math.sqrt(max(0, 0.3306 - (a - cx) ** 2)))
                    pts += [(b, 1.085), (a, 1.085)]
                    notch = dense([(u(x, s), z - z0) for x, z in pts], 0.04)
            c.skin(ua, ub, z0 + 0.004, 1.085, paint, notch=notch)
            c.skin(ua, ub, 1.085, belt, paint)
            hole = rrect(lo + 0.065, hi - 0.065, sill - z0 + 0.03, head - z0 - 0.03, 0.045, 5)
            c.skin(ua, ub, belt, z1, CREAM, [dense(hole, 0.05)], fold=0.012)
            lining_holes.append((s, rrect(lo + 0.075, hi - 0.075, sill - z0 + 0.04, head - z0 - 0.04, 0.045, 5)))
            c.window(lo + 0.065, hi - 0.065, sill + 0.03, head - 0.03, open_=[0, 0.55, 0.0, 0.8, 0.3, 0, 0.6][(i + (s > 0)) % 7])
            for zz in (0.375, 1.062, 1.108, belt - 0.03):
                if not (notch and zz < 1.0):
                    rivet((lo + 0.03, zz - z0), (hi - 0.03, zz - z0), 14)
            for uu in (lo + 0.022, hi - 0.022):
                rivet((uu, 1.115 - z0), (uu, belt - 0.04 - z0), 5)
        for a, b in doors[s]:
            ua, ub = sorted((u(a, s), u(b, s)))
            c.skin(ua, ub, 2.36, z1, CREAM, fold=0.05)
            mid = (ua + ub) / 2
            for q0, q1 in ((ua + 0.012, mid - 0.006), (mid + 0.006, ub - 0.012)):
                c.leaf(q0, q1, z0 + 0.03, 2.345, CREAM)
            ribbon(p, S, dense([(ua, 0.02), (ua, 2.36 - z0), (ub, 2.36 - z0), (ub, 0.02)], 0.05, False), 0.022, 0.010, RUBBER, closed=False)
            for k, (z, d) in enumerate(((0.36, 0.0), (0.62, 0.22), (0.87, 0.44))):  # the step well behind the leaves
                y0, y1 = sorted((s * (1.16 - d), s * (0.94 - d)))
                x0, x1 = min(a, b) + 0.03, max(a, b) - 0.03
                p.box((x0, y0, z - 0.02), (x1, y1, z), "steel_grey", bevel=0.006)
                p.box((x0, s * (1.16 - d) - 0.012, z - 0.022), (x1, s * (1.16 - d) + 0.012, z + 0.004), waist, bevel=0.003)
        for a, b in ((4.56, 4.42),) if s > 0 else ((4.56, 3.57),):
            ua, ub = u(a, s), u(b, s)
            if s > 0:
                c.skin(ua, ub, z0 + 0.004, belt - 0.12, paint, step=(0.05, 0.10))
                c.skin(ua, ub, belt - 0.12, z1, CREAM, step=(0.05, 0.10))
                ribbon(p, S, dense([(ua - 0.02, belt - z0 - 0.12), (ub - 0.004, belt - z0 - 0.12)], 0.05, False), 0.060, 0.010, waist, closed=False)
            else:  # the driver's own door with a drop window
                drop = [(u(3.57 + 0.99 * k / 24, s), belt - z0 - 0.12 * ease(3.70, 4.50, 3.57 + 0.99 * k / 24)) for k in range(25)]  # the rail sweeps down to the nose
                c.skin(ua, ub, 0, 0, paint, notch=drop + [(ua, 0.004), (ub, 0.004)])
                ribbon(p, S, dense([(drop[0][0] - 0.004, drop[0][1] + 0.022)] + [(a_, b_ + 0.022 * (1 - k / 24)) for k, (a_, b_) in enumerate(drop)][1:] + [(ua + 0.03, drop[-1][1])], 0.03, False), 0.054, 0.012, waist, closed=False)
                lo, hi = min(ua, ub), max(ua, ub)
                hole = rrect(lo + 0.09, hi - 0.10, sill - z0 - 0.02, head - z0 - 0.02, 0.07, 6)
                c.skin(ua, ub, 0, 0, CREAM, [dense(hole, 0.05)], fold=0.012, notch=drop[::-1] + [(ub, z1 - z0), (ua, z1 - z0)])
                lining_holes.append((s, rrect(lo + 0.10, hi - 0.11, sill - z0 - 0.01, head - z0 - 0.03, 0.07, 6)))
                c.window(lo + 0.09, hi - 0.10, sill - 0.02, head - 0.02, 0.5, bars=0)
                p.tube([(4.40, -1.262, 1.22), (4.40, -1.285, 1.22), (4.28, -1.285, 1.22), (4.28, -1.262, 1.22)], 0.008, CHROME, sides=10)
        tail_u = u(-4.66, s)
        c.skin(tail_u, s * (L - 1.02), z0 + 0.004, belt, paint, step=(0.05, 0.10))
        c.skin(tail_u, s * (L - 1.02), belt, z1, CREAM, step=(0.05, 0.10))
        # Waist rail and gutter.
        for a, b in [(3.50, -0.23), (-1.37, None)] if s > 0 else [(3.57, None)]:
            ribbon(p, S, dense([(u(a, s), belt - z0 + 0.022), (u(b, s) if b else s * (L - 1.04), belt - z0 + 0.022)], 0.02, False), 0.052, 0.012, waist, closed=False)
    raw(p, rivets_v, rivets_f, paint, smooth=60)
    # ---- face: screen, destination box, lamps, grille, bumper
    uf = u(4.56, 1)
    ws = [dense(rounded([(sg * 0.030, sill - 0.10 - z0), (sg * (uf - 0.10), sill - 0.06 - z0), (sg * (uf - 0.10), 2.18 - z0), (sg * 0.030, 2.20 - z0)], 0.07, 7), 0.04) for sg in (-1, 1)]
    box = dense(rrect(-0.86, 0.86, 2.27 - z0, 2.50 - z0, 0.03, 4), 0.05)
    c.skin(-uf, uf, belt - 0.12, z1, CREAM, [*ws, box], step=(0.05, 0.08), fold=0.018, hole_fold=0.03)
    for q in ws:
        panel(p, S, q, GLASS, [], 0.09, lift=-0.010, thick=0.006)
        ribbon(p, S, q, 0.032, 0.010, RUBBER)
    panel(p, S, box, "sign_face", [], 0.12, 0.004, lift=-0.022)
    ribbon(p, S, box, 0.022, 0.007, RUBBER)
    vents = [rrect(-0.46, 0.46, 0.80 - z0 + k * 0.042, 0.818 - z0 + k * 0.042, 0.007, 3) for k in range(7)]
    lamps = [(sg * y, 0.86) for sg in (-1, 1) for y in (0.93, 0.70)]
    holes = [S.draw(circle(y, z, 0.092 if abs(y) > 0.8 else 0.076, n=32), FRONT, 1, 0.02) for y, z in lamps]
    c.skin(-uf, uf, z0 + 0.004, belt - 0.12, paint, [*vents, *holes], step=(0.05, 0.08), hole_fold=0.02)
    p.box((4.70, -0.60, 0.70), (4.73, 0.60, 1.15), BLACK, bevel=0.004)
    for y, z in lamps:
        x = S.pos(*S.inv(y, z, FRONT)).x
        round_lamp(p, (x + 0.004, y, z), 0.086 if abs(y) > 0.8 else 0.070, depth=0.06)
    for sg in (-1, 1):
        q, n = S.both(sg * 1.06, 1.05 - z0)
        round_lamp(p, q + n * 0.004, 0.040, "vehicle_lamp_amber", 0.03, bulb=False, sides=28, yaw=math.degrees(math.atan2(n.y, n.x)))
        a, b = S.both(sg * 0.16, 1.31 - z0), S.both(sg * 0.60, 1.86 - z0)
        wiper(p, a[0], b[0] + b[1] * 0.004, a[1])
        q, _n = S.both(sg * (uf - 0.03), 2.16 - z0)
        p.tube([q, q + Vector((0.10, -sg * 0.02, 0.04)), q + Vector((0.13, -sg * 0.05, -0.04)), q + Vector((0.13, -sg * 0.05, -0.30))], 0.011, BLACK, sides=10)
        k = q + Vector((0.12, -sg * 0.05, -0.21))
        p.box((k.x - 0.028, k.y - 0.075, k.z - 0.14), (k.x + 0.022, k.y + 0.075, k.z + 0.14), BLACK, bevel=0.018, segments=3)
        p.box((k.x - 0.0305, k.y - 0.064, k.z - 0.128), (k.x - 0.0275, k.y + 0.064, k.z + 0.128), "steel_bare", bevel=0.001)
    ribbon(p, S, dense([(-uf + 0.02, belt - z0 - 0.12), (uf - 0.02, belt - z0 - 0.12)], 0.08, False), 0.060, 0.010, waist, closed=False)
    bumper = [(-0.095, -0.012), (0.095, -0.012), (0.100, 0.010), (0.070, 0.030), (0.045, 0.034), (0.030, 0.024), (-0.030, 0.024), (-0.045, 0.034), (-0.070, 0.030), (-0.100, 0.010)]
    for a, b in ((-uf + 0.02, uf - 0.02), (L - 1.06, L + 1.06)):
        pts, nn = S.path(dense([(a, 0.51 - z0), (b, 0.51 - z0)], 0.05, False), 0.028)
        sweep(p, pts, nn, bumper, BLACK)
        for k in range(8 if a < 0 else 0):
            w = a + (b - a) * (k + 0.25) / 8
            panel(p, S, dense([(w, 0.468 - z0), (w + 0.12, 0.468 - z0), (w + 0.17, 0.552 - z0), (w + 0.05, 0.552 - z0)], 0.03), waist, [], 0.05, 0.0, lift=0.0565)
    plate(p, (4.995, 0, 0.455), (0.50, 0.11), 1)
    # ---- tail: rear window, engine lid, lamp clusters
    glass = dense(rrect(L - 0.72, L + 0.72, sill - z0 + 0.05, head - z0 - 0.02, 0.09, 7), 0.05)
    c.skin(L - 1.02, L + 1.02, belt, z1, CREAM, [glass], step=(0.08, 0.08))
    panel(p, S, glass, GLASS, [], 0.12, lift=-0.010, thick=0.005)
    ribbon(p, S, glass, 0.032, 0.010, RUBBER)
    louvres = [rrect(L + k0 * 0.30 - 0.22, L + k0 * 0.30 + 0.22, 0.76 - z0 + k * 0.040, 0.776 - z0 + k * 0.040, 0.006, 3) for k0 in (-1, 1) for k in range(8)]
    c.skin(L - 0.66, L + 0.66, 0.62, 1.20, paint, louvres, step=(0.08, 0.08), hole_fold=0.014)
    c.skin(L - 0.66, L + 0.66, z0 + 0.004, 0.62, paint)
    c.skin(L - 0.66, L + 0.66, 1.20, belt, paint)
    p.box((-4.78, -0.62, 0.64), (-4.75, 0.62, 1.18), BLACK, bevel=0.004)
    for sg in (-1, 1):
        c.skin(L + sg * 0.66, L + sg * 1.02, z0 + 0.004, belt, paint)
        for z, slot in ((1.24, "vehicle_lamp_amber"), (1.10, "vehicle_lamp_tail"), (0.96, "vehicle_lamp_tail"), (0.82, "vehicle_reflector")):
            q, n = S.both(L + sg * 0.84, z - z0)
            round_lamp(p, q + n * 0.002, 0.050, slot, 0.02, bulb=False, sides=30, yaw=180, rim=BLACK)
    plate(p, (-4.962, 0, 1.24), (0.50, 0.14), -1)
    ribbon(p, S, dense([(L - 1.04, belt - z0 + 0.022), (L + 1.04, belt - z0 + 0.022)], 0.02, False), 0.052, 0.012, waist, closed=False)
    # ---- roof, gutter, hatches, side route boards
    c.roof(CREAM)
    pts, nn = S.path([(2 * L * k / 260, S.h - 0.004) for k in range(260)])
    sweep(p, pts, nn, [(-0.018, -0.003), (0.016, -0.003), (0.018, 0.018), (0.011, 0.020), (0.006, 0.008), (-0.018, 0.006)], CREAM, closed=True)
    for x in (2.6, -2.2):
        p.box((x - 0.36, -0.36, 2.855), (x + 0.36, 0.36, 2.898), CREAM, bevel=0.016, segments=3)
    for k in range(-3, 4):
        x = k * 1.25
        pts = [(x, 1.02 * (i / 12 - 1), 0) for i in range(25)]
        pts = [(x, y, S.lid(x, y) + 0.001) for x, y, _z in pts]
        sweep(p, pts, Vector((0, 0, 1)), pill(0.030, 0.007, 3, -0.003), CREAM)
    for s, x in ((1, 2.32), (-1, 2.32)):
        a, b = sorted((u(x + 0.62, s), u(x - 0.62, s)))
        c.skin(a, b, 2.29, 2.47, "sign_face", lift=0.012, fold=0.012, gap=0)
        ribbon(p, S, dense(rrect(a, b, 2.29 - z0, 2.47 - z0, 0.01, 2), 0.08), 0.016, 0.018, BLACK)
    bus_inside(p, c, S, lining_holes, uf, ws, glass, z0, z1, doors)
    # ---- arches and running gear
    for cx in (B_FRONT, B_REAR):
        for s in (-1, 1):
            curve = lambda r, d=1: [(cx + r * math.cos(math.radians(a)), 0.44 + r * math.sin(math.radians(a))) for a in range(-8, 189, 7)][::d]
            p.extrude(curve(0.597) + curve(0.581, -1), 0.435, BLACK, plane="xz", at=min(s * 0.80, s * 1.235), bevel=0.0)
            p.extrude(curve(0.597), 0.016, BLACK, plane="xz", at=s * 0.792 - 0.008, bevel=0.0)
            pts = [(cx + 0.578 * math.cos(math.radians(a)), s * 1.246, 0.44 + 0.578 * math.sin(math.radians(a))) for a in range(-8, 189, 7)]
            sweep(p, pts, [Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) for a in range(-8, 189, 7)], [(-0.018, 0), (0.014, 0), (0.014, 0.016), (-0.018, 0.022)], RUBBER)
        p.cylinder((cx, -0.92, B_R), (cx, 0.92, B_R), 0.065, BLACK, sides=20)
        for s in (-1, 1):
            for k in range(4):
                w = 0.60 - k * 0.11
                p.tube([(cx - w, s * 0.62, B_R + 0.17 - k * 0.013), (cx, s * 0.62, B_R + 0.085 - k * 0.013), (cx + w, s * 0.62, B_R + 0.17 - k * 0.013)], 0.008, BLACK, sides=6)
    p.lathe([(0, 0.16), (0.10, 0.14), (0.17, 0.07), (0.18, 0), (0.17, -0.07), (0.10, -0.14), (0, -0.16)], BLACK, sides=28, origin=(B_REAR, 0, B_R))
    for y in (-0.40, 0.40):
        p.box((-4.80, y - 0.04, 0.62), (4.70, y + 0.04, 0.84), BLACK, bevel=0.01)
    p.box((-4.75, -0.77, 0.84), (4.60, 0.77, 0.868), BLACK, bevel=0.004)
    p.box((0.30, -1.10, 0.42), (1.50, -0.55, 0.80), "steel_black", bevel=0.05, segments=4)
    p.box((-4.70, -0.45, 0.40), (-3.70, 0.45, 0.80), "iron_dark", bevel=0.05, segments=3)
    p.tube([(-3.7, 0.62, 0.42), (-4.6, 0.62, 0.42), (-4.99, 0.66, 0.40)], 0.045, "iron_dark", sides=16)
    if wheels:
        for x in (B_FRONT, B_REAR):
            for s in (-1, 1):
                bus_wheel(p, (x, s * B_TRACK, B_R), s)
                if x == B_REAR:
                    tyre(p, B_R, 0.270, 0.240, at=(x, s * (B_TRACK - 0.29), B_R), side=s, lugs=24, per=3, groove=0.011, ribs=2)


def bus_inside(p, c, S, holes, uf, ws, glass, z0, z1, doors):
    """Lining, floor, seats in rows, stanchions, straps, roof lamps and the driver's place."""
    L, fl = c.L, 0.90
    for s in (1, -1):
        cuts = [dense(q, 0.08) for t, q in holes if t == s]
        lo = 1.075 - z0
        outer = [(s * uf, lo), (s * (L - 0.80), lo), (s * (L - 0.80), z1 - z0), (s * uf, z1 - z0)]
        if s > 0:  # doorways stay open in the lining
            f0, f1 = c.u(4.42, 1), c.u(3.52, 1)
            m0, m1 = c.u(-0.25, 1), c.u(-1.35, 1)
            t = 2.36 - z0
            outer = [(f1, lo), (m0, lo), (m0, t), (m1, t), (m1, lo), (L - 0.80, lo), (L - 0.80, z1 - z0), (uf, z1 - z0), (uf, t), (f0, t), (f1, t)]
        panel(p, S, dense(outer, 0.10), LINING, cuts, (0.25, 0.16), 0.0, lift=-0.050, flip=True)
    panel(p, S, dense([(L - 0.80, fl - z0), (L + 0.80, fl - z0), (L + 0.80, z1 - z0), (L - 0.80, z1 - z0)], 0.1), LINING, [glass], (0.2, 0.16), 0.0, lift=-0.050, flip=True)
    v1 = S.v_at(0.93)
    for k in (0, 1):
        panel(p, S, dense([(k * L, S.h), ((k + 1) * L, S.h), ((k + 1) * L, v1), (k * L, v1)], 0.12), LINING, [], (0.3, 0.08), 0.0, lift=-0.040, flip=True)
    p.box((-4.45, -1.00, 2.740), (4.35, 1.00, 2.760), LINING, bevel=0.004)
    w, i0 = 1.17, 0.775  # the floor steps in round the wheels and stops at the doorwells
    house = lambda cx, s: [(cx + 0.64, s * w), (cx + 0.64, s * i0), (cx - 0.64, s * i0), (cx - 0.64, s * w)]
    deck = [(4.62, -0.95), (4.62, 0.48), (3.46, 0.48), (3.46, i0), (B_FRONT - 0.64, i0), (B_FRONT - 0.64, w), (-0.20, w), (-0.20, 0.48), (-1.40, 0.48), (-1.40, w), *house(B_REAR, 1), (-4.80, w), (-4.80, -w),
            *house(B_REAR, -1)[::-1], *house(B_FRONT, -1)[::-1], (4.40, -w)]
    p.extrude(deck, 0.03, "steel_grey", plane="xy", at=fl - 0.03, bevel=0.003)
    p.box((-4.6, -0.28, fl), (4.0, 0.28, fl + 0.006), RUBBER, bevel=0.002)
    seat = "vehicle_vinyl_green"
    for x in (2.75, 1.95, 1.15, 0.35, -0.45, -1.25, -2.05, -2.85, -3.65):
        coach_seat(p, x, -0.745, fl, 0.84, seat)
    for x in (2.75, 1.95, 1.15, 0.35, -2.05, -2.85, -3.65):
        coach_seat(p, x, 0.745, fl, 0.84, seat)
    cushion(p, (0.44, 2.20, 0.09), seat, 0.03, 0.012, 0, 0, (-4.42, 0, fl + 0.36), seg=(6, 24, 3))
    cushion(p, (0.46, 2.20, 0.07), seat, 0.03, 0.010, 0, 0, (-4.64, 0, fl + 0.66), (0, -98, 0), seg=(6, 24, 3))
    p.box((-4.64, -1.08, fl), (-4.24, 1.08, fl + 0.36), "steel_grey", bevel=0.01)
    for sy in (-0.36, 0.36):
        p.tube([(-4.50, sy, 2.42), (3.35, sy, 2.42)], 0.016, STEEL, sides=12)
        for x in (3.30, 1.55, -0.12 if sy > 0 else 0.0, -1.48 if sy > 0 else -1.65, -3.25):
            p.tube([(x, sy, fl), (x, sy, 2.74)], 0.0165, STEEL, sides=12)
            p.cylinder((x, sy, fl), (x, sy, fl + 0.012), 0.036, STEEL, sides=20, bevel=0.003)
        for k in range(13):
            grab(p, 2.85 - k * 0.55 + (0.1 if sy > 0 else 0), sy, 2.405)
    for x in (-1.40, -0.20, 3.46):
        p.tube([(x, 1.12, fl + 0.02), (x, 1.12, fl + 0.80), (x, 0.50, fl + 0.80), (x, 0.50, fl)], 0.015, STEEL, sides=10)
        p.box((x - 0.006, 0.52, fl + 0.10), (x + 0.006, 1.10, fl + 0.74), "steel_grey", bevel=0.003)
    for x in (2.4, 0.4, -1.6, -3.6):
        p.box((x - 0.32, -0.07, 2.700), (x + 0.32, 0.07, 2.738), "plastic_white", bevel=0.010)
        p.box((x - 0.29, -0.050, 2.694), (x + 0.29, 0.050, 2.702), "vehicle_lamp_sign", bevel=0.002)
    # Driver: seat, partition, dash, wheel, engine cover.
    cushion(p, (0.46, 0.50, 0.12), "vehicle_vinyl_black", 0.04, 0.015, 4, 0.005, (3.82, -0.70, fl + 0.42))
    cushion(p, (0.60, 0.48, 0.10), "vehicle_vinyl_black", 0.04, 0.012, 4, 0.005, (3.62, -0.70, fl + 0.82), (0, -98, 0))
    p.cylinder((3.82, -0.70, fl), (3.82, -0.70, fl + 0.43), 0.07, BLACK, sides=20)
    p.box((3.40, -1.14, fl), (3.43, -0.36, fl + 0.95), "steel_grey", bevel=0.005)
    p.tube([(3.415, -1.10, fl + 0.95), (3.415, -1.10, 2.30), (3.415, -0.36, 2.30), (3.415, -0.36, fl + 0.95)], 0.013, STEEL, sides=10)
    edge = [(S.pos(k * uf / 16, 1.30 - z0).x - 0.06, S.pos(k * uf / 16, 1.30 - z0).y * 0.94) for k in range(-15, 16)]
    p.extrude([(4.40, -1.12), *edge, (4.40, 1.12)], 0.26, "vehicle_vinyl_black", plane="xy", at=1.06, bevel=0.02)
    p.box((4.32, -0.98, 1.14), (4.44, -0.42, 1.38), "vehicle_vinyl_black", bevel=0.025, segments=3)
    for k in range(3):
        dial = [p.lathe([(0.048, 0), (0.048, 0.006), (0.042, 0.008), (0.041, 0.002)], CHROME, sides=28), p.lathe([(0, 0.0025), (0.0415, 0.0025)], "vehicle_dial_face", sides=28)]
        place(place(dial, (0, 0, 0), (0, -80, 0)), (4.319, -0.84 + k * 0.14, 1.29))
    steering_wheel(p, (4.16, -0.70, 1.42), 0.25, 30, spokes=4)
    p.box((3.75, -0.25, fl), (4.55, 0.28, fl + 0.34), "vehicle_vinyl_black", bevel=0.07, segments=4)
    p.tube([(4.05, -0.33, fl), (4.0, -0.36, fl + 0.35), (3.94, -0.38, fl + 0.56)], 0.010, STEEL, sides=8)
    p.lathe([(0, 0.05), (0.016, 0.046), (0.024, 0.025), (0.016, 0.004), (0, 0)], "plastic_black", sides=18, origin=(3.94, -0.38, fl + 0.55))


WHEELS_BUS = [(292, 107, 48), (292, -107, 48), (-265, 107, 48), (-265, -107, 48)]


@piece("kit.vehicle.city_bus_static", replaces="traffic Bus", wheels_cm=WHEELS_BUS)
def _(p):
    bus(p, True)


@piece("kit.vehicle.city_bus_body", replaces="traffic Bus without wheels", wheel="kit.vehicle.wheel_bus", wheels_cm=WHEELS_BUS)
def _(p):
    bus(p, False)


@piece("kit.vehicle.wheel_bus", pivot="wheel centre, axle along Y, outer face toward +Y; turn 180 about Z for the right side", radius_cm=48, width_cm=26)
def _(p):
    bus_wheel(p)
