"""Shared mesher for the metro family. No pieces are registered here.

Everything is plain numpy, so every piece can also be built and drawn without Blender by kit_metro_dry.py. Faces are wound outward by
construction: a closed solid is turned if its signed volume is negative, an open shell is told where it looks. The game's masters are
one-sided, so this matters."""
import math

import numpy as np

from kit_bridge_lib import Bulk

PEARL, BRICK, CREAM, MASK = "metro_coat_pearl", "metro_coat_brick", "metro_coat_cream", "metro_mask_black"
GLASS, STEEL, RUBBER, LINING = "metro_glass", "metro_steel", "rubber", "metro_lining"
FLOOR, SEAT, PRIORITY, LIGHT = "metro_floor_vinyl", "metro_seat_vinyl", "metro_seat_priority", "metro_light"
UNDER, ROOF, SIGN, AMBER = "metro_under", "metro_roof", "sign_face", "metro_lamp_door"
SCUFF = "metro_scuff"


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(1e-12, np.linalg.norm(v, axis=-1, keepdims=True))


# ------------------------------------------------------------ placing
def at(x=0.0, y=0.0, z=0.0):
    m = np.eye(4)
    m[:3, 3] = x, y, z
    return m


def turn(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    m = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


def grow(x=1.0, y=1.0, z=1.0):
    return np.diag([x, y, z, 1.0])


FLIP_X, FLIP_Y = grow(-1), grow(1, -1)


# ------------------------------------------------------------ outlines
def rrect(x0, x1, y0, y1, r=0.03, seg=5):
    """Rounded rectangle, anticlockwise, starting at the lower left corner arc. r may be four radii: ll, lr, ur, ul."""
    rs = (r,) * 4 if isinstance(r, (int, float)) else r
    out = []
    for (cx, cy, a), q in zip(((x0, y0, 180), (x1, y0, 270), (x1, y1, 0), (x0, y1, 90)), rs):
        sx, sy = 1 if cx == x0 else -1, 1 if cy == y0 else -1
        if q <= 1e-6:
            out.append((cx, cy))
            continue
        for k in range(seg + 1):
            t = math.radians(a + 90 * k / seg)
            out.append((cx + sx * q + q * math.cos(t), cy + sy * q + q * math.sin(t)))
    return np.array(out)


def fillet(pts, r=0.02, seg=4):
    """Rounds the corners of a closed polygon; a point may carry its own radius as a third value."""
    out, n = [], len(pts)
    for i in range(n):
        a, b, c = np.array(pts[i - 1][:2], float), np.array(pts[i][:2], float), np.array(pts[(i + 1) % n][:2], float)
        q = pts[i][2] if len(pts[i]) > 2 else r
        l1, l2 = np.linalg.norm(a - b), np.linalg.norm(c - b)
        d1, d2 = (a - b) / l1, (c - b) / l2
        half = math.acos(max(-1.0, min(1.0, float(d1 @ d2)))) / 2
        if q < 1e-5 or half > 1.55 or half < 0.02:
            out.append(tuple(b))
            continue
        cut = min(q / math.tan(half), 0.49 * l1, 0.49 * l2)
        for k in range(seg + 1):
            t = k / seg
            out.append(tuple((b + d1 * cut) * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + d2 * cut) * t * t))
    return np.array(out)


def ring(cx, cy, r, n=24, ry=None):
    a = np.arange(n) * 2 * math.pi / n
    return np.stack([cx + r * np.cos(a), cy + (r if ry is None else ry) * np.sin(a)], 1)


def arc(cx, cy, r, a0, a1, n=8):
    a = np.radians(np.linspace(a0, a1, n + 1))
    return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)


def area(q):
    x, y = q[:, 0], q[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def inset(q, d):
    """Moves an anticlockwise outline inward by d (outward if negative), mitred."""
    a, b = q - np.roll(q, 1, 0), np.roll(q, -1, 0) - q
    na, nb = unit(np.stack([-a[:, 1], a[:, 0]], 1)), unit(np.stack([-b[:, 1], b[:, 0]], 1))
    m = na + nb
    return q + m / np.maximum(0.35, 1 + np.sum(na * nb, 1))[:, None] * d


def dense(q, step, closed=True):
    q = np.asarray(q, float)
    out, n = [], len(q)
    for i in range(n if closed else n - 1):
        a, b = q[i], q[(i + 1) % n]
        k = max(1, math.ceil(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * j / k for j in range(k)]
    if not closed:
        out.append(q[-1])
    return np.array(out)


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def triangles(outer, holes=()):
    """Ear clipping; indices refer to outer followed by the holes. Outer is anticlockwise, holes are clockwise."""
    pts = np.concatenate([outer, *holes]) if len(holes) else np.asarray(outer)
    loop, base = list(range(len(outer))), len(outer)
    todo = []
    for h in holes:
        todo.append(list(range(base, base + len(h))))
        base += len(h)
    todo.sort(key=lambda h: -max(pts[i][0] for i in h))
    while todo:
        h = todo.pop(0)
        edges = [(loop[k], loop[(k + 1) % len(loop)]) for k in range(len(loop))]
        for g in [h, *todo]:
            edges += [(g[k], g[(k + 1) % len(g)]) for k in range(len(g))]
        ea, eb = pts[[e[0] for e in edges]], pts[[e[1] for e in edges]]
        pairs = sorted(((float(np.sum((pts[a] - pts[b]) ** 2)), i, j) for i, a in enumerate(loop) for j, b in enumerate(h)))
        for _d, i, j in pairs:
            a, b = pts[loop[i]], pts[h[j]]
            d1 = (b[0] - a[0]) * (ea[:, 1] - a[1]) - (b[1] - a[1]) * (ea[:, 0] - a[0])
            d2 = (b[0] - a[0]) * (eb[:, 1] - a[1]) - (b[1] - a[1]) * (eb[:, 0] - a[0])
            e = eb - ea
            d3 = e[:, 0] * (a[1] - ea[:, 1]) - e[:, 1] * (a[0] - ea[:, 0])
            d4 = e[:, 0] * (b[1] - ea[:, 1]) - e[:, 1] * (b[0] - ea[:, 0])
            if not np.any((d1 * d2 < -1e-15) & (d3 * d4 < -1e-15)):
                break
        loop = loop[:i + 1] + h[j:] + h[:j + 1] + loop[i:]
    out = []
    while len(loop) > 3:
        n, best = len(loop), None
        P = pts[loop]
        for k in range(n):
            a, b, c = P[k - 1], P[k], P[(k + 1) % n]
            w = _cross(a, b, c)
            if w <= 1e-14:
                continue
            i0, i1, i2 = loop[k - 1], loop[k], loop[(k + 1) % n]
            s1 = (b[0] - a[0]) * (P[:, 1] - a[1]) - (b[1] - a[1]) * (P[:, 0] - a[0])
            s2 = (c[0] - b[0]) * (P[:, 1] - b[1]) - (c[1] - b[1]) * (P[:, 0] - b[0])
            s3 = (a[0] - c[0]) * (P[:, 1] - c[1]) - (a[1] - c[1]) * (P[:, 0] - c[0])
            inside = (s1 >= -1e-13) & (s2 >= -1e-13) & (s3 >= -1e-13)
            same = np.array([(P[m] == a).all() or (P[m] == b).all() or (P[m] == c).all() for m in np.where(inside)[0]])
            if len(same) and not same.all():
                continue
            la, lb, lc = np.linalg.norm(c - b), np.linalg.norm(a - c), np.linalg.norm(b - a)
            q = w / (la * la + lb * lb + lc * lc)   # prefer fat triangles
            if best is None or q > best[0]:
                best = (q, k, (i0, i1, i2))
        if best is None:   # only flat corners are left
            k = min(range(n), key=lambda k: abs(_cross(P[k - 1], P[k], P[(k + 1) % n])))
            loop.pop(k)
            continue
        out.append(best[2])
        loop.pop(best[1])
    if len(loop) == 3 and _cross(*pts[loop]) > 1e-14:
        out.append(tuple(loop))
    return out


# ------------------------------------------------------------ the mesher
class Kit(Bulk):
    """Bulk (chamfered boxes as arrays) plus prisms, sweeps, lathes, sheets, skins, and replay of whole assemblies."""

    # ---- bookkeeping
    def mark(self):
        return len(self.verts)

    def _blocks(self, k0, k1):
        v = np.concatenate(self.verts[k0:k1])
        base = sum(len(q) for q in self.verts[:k0])
        return v, np.concatenate(self.loops[k0:k1]) - base, np.concatenate(self.sizes[k0:k1]), np.concatenate(self.uvs[k0:k1]), np.concatenate(self.mats[k0:k1])

    def again(self, k0, *moves, swap=None):
        """Replays everything made since mark k0 under each 4x4 matrix. swap renames slots in the copies."""
        k1 = len(self.verts)
        v, l, s, uv, m = self._blocks(k0, k1)
        if swap:
            m = m.copy()
            for a, b in swap.items():
                if a in self.names:
                    if b not in self.names:
                        self.names.append(b)
                    m[m == self.names.index(a)] = self.names.index(b)
        for M in moves:
            q, ll, ss, uu, mm = v @ M[:3, :3].T + M[:3, 3], l, s, uv + self.rng.random((1, 2)) * 3, m
            if np.linalg.det(M[:3, :3]) < 0:
                ll, ss, uu, mm = l[::-1], s[::-1], uu[::-1], m[::-1]
            self.verts.append(q); self.loops.append(ll + self.n); self.sizes.append(ss); self.uvs.append(uu); self.mats.append(mm)
            self.n += len(q)

    def move(self, k0, M):
        """Moves everything made since mark k0 in place."""
        k1 = len(self.verts)
        v, l, s, uv, m = self._blocks(k0, k1)
        base = self.n - len(v)
        for bag in (self.verts, self.loops, self.sizes, self.uvs, self.mats):
            del bag[k0:]
        if np.linalg.det(M[:3, :3]) < 0:
            l, s, uv, m = l[::-1], s[::-1], uv[::-1], m[::-1]
        self.verts.append(v @ M[:3, :3].T + M[:3, 3]); self.loops.append(l + base); self.sizes.append(s); self.uvs.append(uv); self.mats.append(m)

    def spread(self, k0, moves):
        """Takes the assembly made since mark k0 as a pattern and leaves only its copies."""
        k1 = len(self.verts)
        v = sum(len(q) for q in self.verts[k0:k1])
        self.again(k0, *moves)
        for bag in (self.verts, self.loops, self.sizes, self.uvs, self.mats):
            del bag[k0:k1]
        for i in range(k0, len(self.loops)):
            self.loops[i] = self.loops[i] - v
        self.n -= v

    def tris(self):
        return int(sum((q - 2).sum() for q in self.sizes))

    # ---- raw shells
    @staticmethod
    def _fan(V, faces):
        a, b, c = [], [], []
        for f in faces:
            for k in range(1, len(f) - 1):
                a.append(f[0]); b.append(f[k]); c.append(f[k + 1])
        return V[a], V[b], V[c]

    def shell(self, V, faces, mat, uv=None, look=None):
        """One surface. look None: a closed solid, turned outward by its volume; a vector: open, looks that way; ('to', p) or ('off', p)."""
        V = np.asarray(V, float)
        A, B, C = self._fan(V, faces)
        nn = np.cross(B - A, C - A)
        if look is None:
            s = float(np.sum(nn * (A - V.mean(0))))
        elif isinstance(look[0], str):
            d = np.asarray(look[1], float) - (A + B + C) / 3
            s = float(np.sum(nn * d)) * (1 if look[0] == "to" else -1)
        else:
            s = float(np.sum(nn @ np.asarray(look, float)))
        flat = np.concatenate([np.asarray(f) for f in faces])
        if uv is None:
            big = int(np.argmax(np.ptp(V, 0)))
            uv = np.empty((len(flat), 2))
            k = 0
            for f in faces:
                q = V[list(f)]
                n = np.cross(q[1] - q[0], q[2] - q[0])
                ax = int(np.argmax(np.abs(n)))
                o = [i for i in range(3) if i != ax]
                va = big if big in o else o[1]
                ua = o[0] if o[1] == va else o[1]
                uv[k:k + len(f), 0], uv[k:k + len(f), 1] = q[:, ua], q[:, va]
                k += len(f)
            uv = uv + self.rng.random((1, 2)) * 3
        if s < 0:
            faces = [list(f)[::-1] for f in faces]
            out, k = [], 0
            for f in faces:
                out.append(uv[k:k + len(f)][::-1])
                k += len(f)
            uv = np.concatenate(out)
        self._push(V[None], [list(f) for f in faces], np.asarray(uv)[None], mat)

    # ---- boxes
    def bx(self, lo, hi, mat, c=0.003, rot=None, about=None):
        """A chamfered box between two corners; rot is a 4x4 turn about its centre or 'about'."""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        mid, half = (lo + hi) / 2, np.abs(hi - lo) / 2
        if rot is None:
            return self.boxes(mid, half, mat, chamfer=c, plain=c <= 0)
        p = mid if about is None else np.asarray(about, float)
        self.boxes(p + rot[:3, :3] @ (mid - p), half, mat, rot[:3, :3], chamfer=c, plain=c <= 0)

    def many(self, items, mat, c=0.002):
        """[(lo, hi), ...] of one material in one push."""
        a = np.asarray(items, float)
        self.boxes((a[:, 0] + a[:, 1]) / 2, np.abs(a[:, 1] - a[:, 0]) / 2, mat, chamfer=c, plain=c <= 0)

    # ---- outlines pushed along an axis
    def prism(self, outline, axis, a0, a1, mat, holes=(), c=0.002, caps=True):
        """axis 'x': outline in (y, z); 'y': (x, z); 'z': (x, y). c chamfers both ends. Holes go right through."""
        lift = {"x": lambda q, t: np.stack([t, q[:, 0], q[:, 1]], 1), "y": lambda q, t: np.stack([q[:, 0], t, q[:, 1]], 1), "z": lambda q, t: np.stack([q[:, 0], q[:, 1], t], 1)}[axis]
        a0, a1 = min(a0, a1), max(a0, a1)
        loops = []
        for k, q in enumerate([outline, *holes]):
            q = np.asarray(q, float)
            loops.append(q if (area(q) > 0) == (k == 0) else q[::-1])
        rows = [(c, a0), (0, a0 + c), (0, a1 - c), (c, a1)] if c > 0 else [(0, a0), (0, a1)]
        V, F, UV = [], [], []
        size, starts = sum(len(q) for q in loops), []
        for d, t in rows:
            for q in loops:
                V.append(lift(inset(q, d) if d else q, np.full(len(q), t)))
        o = 0
        for q in loops:
            run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))])
            n = len(q)
            for j in range(len(rows) - 1):
                for i in range(n):
                    k = (i + 1) % n
                    F.append([j * size + o + i, j * size + o + k, (j + 1) * size + o + k, (j + 1) * size + o + i])
                    UV += [(run[i], rows[j][1]), (run[i + 1], rows[j][1]), (run[i + 1], rows[j + 1][1]), (run[i], rows[j + 1][1])]
            o += n
        if caps:
            tri = triangles(loops[0], loops[1:])
            flat = np.concatenate(loops)
            for f in tri:
                F.append(list(f)[::-1]); UV += [tuple(flat[i]) for i in f[::-1]]
                F.append([i + (len(rows) - 1) * size for i in f]); UV += [tuple(flat[i]) for i in f]
        self.shell(np.concatenate(V), F, mat, np.array(UV) + self.rng.random((1, 2)) * 3, None if caps else ("off", np.concatenate(V).mean(0)))

    # ---- profiles carried along a path
    def sweep(self, path, profile, mat, up=(0, 0, 1), closed=False, caps=True):
        """profile: closed outline in (side, up). up: one vector, or one for each point of the path."""
        P, prof = np.asarray(path, float), np.asarray(profile, float)
        prof = prof if area(prof) > 0 else prof[::-1]
        n, m = len(P), len(prof)
        ups = np.broadcast_to(np.asarray(up, float), (n, 3))
        t1 = unit(P - np.roll(P, 1, 0)); t2 = unit(np.roll(P, -1, 0) - P)
        if not closed:
            t1[0], t2[-1] = t2[0], t1[-1]
        t = unit(t1 + t2)
        k = 1 / np.maximum(0.5, np.sqrt(np.maximum(0, (1 + np.sum(t1 * t2, 1)) / 2)))
        u = unit(ups - t * np.sum(ups * t, 1)[:, None])
        s = np.cross(t, u)
        bend = unit(t2 - t1)   # mitre only across the bend
        V = []
        for i in range(n):
            off = prof[:, :1] * s[i] + prof[:, 1:] * u[i]
            if k[i] > 1.0005:
                off = off + (off @ bend[i])[:, None] * bend[i] * (k[i] - 1)
            V.append(P[i] + off)
        V = np.concatenate(V)
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))])
        wide = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(prof, -1, 0) - prof, axis=1))])
        F, UV = [], []
        for i in range(n if closed else n - 1):
            q = (i + 1) % n
            for j in range(m):
                e = (j + 1) % m
                F.append([i * m + j, q * m + j, q * m + e, i * m + e])
                UV += [(wide[j], run[i]), (wide[j], run[i + 1]), (wide[j + 1], run[i + 1]), (wide[j + 1], run[i])]
        if not closed and caps:   # (side, up) seen anticlockwise looks back along the path, so the start cap is as drawn
            for f in triangles(prof):
                F.append(list(f)); UV += [tuple(prof[i]) for i in f]
                F.append([(n - 1) * m + i for i in f[::-1]]); UV += [tuple(prof[i]) for i in f[::-1]]
        self.shell(V, F, mat, np.array(UV) + self.rng.random((1, 2)) * 3, None if closed or caps else ("off", P.mean(0)))

    def tube(self, path, r, mat, sides=10, closed=False, caps=True):
        """A round bar through points; its section is carried without twist, also through two square bends in a row."""
        P = np.asarray(path, float)
        n = len(P)
        t = unit(P[0] - P[-1]) if closed else unit(P[1] - P[0])
        u = np.array([0, 0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0])
        u = unit(u - t * (u @ t))
        ups = []
        for i in range(n):
            b = unit(P[(i + 1) % n] - P[i]) if i < n - 1 or closed else t
            m = unit(t + b)                                                 # half of the bend, then the other half
            for w in (m, b):
                k = np.cross(t, w)
                u = u * (t @ w) + np.cross(k, u) + k * (k @ u) / (1 + t @ w)
                u, t = unit(u - w * (u @ w)), w
                if w is m:
                    ups.append(u)
        self.sweep(P, ring(0, 0, r, sides), mat, np.array(ups), closed, caps)

    def lathe(self, profile, mat, at=(0, 0, 0), axis=(0, 0, 1), sides=24, arc_deg=360):
        """Turns [(radius, height), ...] about an axis through 'at'. A profile that starts and ends on the axis is a closed solid."""
        ax = unit(axis)
        u = unit(np.cross(ax, (0.0, 0.0, 1.0) if abs(ax[2]) < 0.9 else (1.0, 0.0, 0.0)))
        w = np.cross(ax, u)
        a = np.arange(sides) * 2 * math.pi / sides
        d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w
        V, idx, n = [], [], 0
        for r, h in profile:
            if r < 1e-5:
                V.append((np.asarray(at, float) + ax * h)[None]); idx.append([n] * sides); n += 1
            else:
                V.append(np.asarray(at, float) + ax * h + d * r); idx.append(list(range(n, n + sides))); n += sides
        big = max(r for r, _h in profile)
        run = [0.0]
        for p, q in zip(profile, profile[1:]):
            run.append(run[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        F, UV = [], []
        for j in range(len(profile) - 1):
            for i in range(sides):
                k = (i + 1) % sides
                f, g = [], []
                for q, uv in ((idx[j][i], (i, run[j])), (idx[j][k], (i + 1, run[j])), (idx[j + 1][k], (i + 1, run[j + 1])), (idx[j + 1][i], (i, run[j + 1]))):
                    if q not in f:
                        f.append(q); g.append((uv[0] / sides * 2 * math.pi * big, uv[1]))
                if len(f) > 2:
                    F.append(f); UV += g
        closed = (profile[0][0] < 1e-5 and profile[-1][0] < 1e-5) or profile[0] == profile[-1]
        self.shell(np.concatenate(V), F, mat, np.array(UV) + self.rng.random((1, 2)) * 3, None if closed else ("off", np.asarray(at, float) + ax * (profile[0][1] + profile[-1][1]) / 2))

    def cyl(self, a, b, r, mat, sides=16, c=0.0015, r2=None):
        a, b = np.asarray(a, float), np.asarray(b, float)
        L = float(np.linalg.norm(b - a))
        r2 = r if r2 is None else r2
        prof = [(0, 0), (r - c, 0), (r, c), (r2, L - c), (r2 - c, L), (0, L)] if c > 0 else [(0, 0), (r, 0), (r2, L), (0, L)]
        self.lathe(prof, mat, a, b - a, sides)

    # ---- sheets and lofts
    def grid(self, P, mat, look, thick=0.0, edge=0.0):
        """P (rows, columns, 3). thick closes the back; edge pulls the rim down as a soft lip."""
        P = np.asarray(P, float)
        nv, nu = P.shape[:2]
        V = P.reshape(-1, 3)
        lu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P.mean(0), axis=0), axis=1))])
        lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P.mean(1), axis=0), axis=1))])
        F, UV = [], []
        for j in range(nv - 1):
            for i in range(nu - 1):
                q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                F.append([a * nu + b for a, b in q]); UV += [(lu[b], lv[a]) for a, b in q]
        if thick <= 0:
            return self.shell(V, F, mat, np.array(UV) + self.rng.random((1, 2)) * 3, look)
        n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)).reshape(-1, 3)
        n = unit(n)
        ref = np.asarray(look if not isinstance(look[0], str) else (0, 0, 1), float)
        if np.sum(n @ ref) < 0:
            n = -n
        k = len(V)
        back = V - n * thick
        F2, UV2 = [f[::-1] for f in F], np.array(UV).reshape(-1, 4, 2)[:, ::-1].reshape(-1, 2)
        rim = [i for i in range(nu)] + [j * nu + nu - 1 for j in range(1, nv)] + [(nv - 1) * nu + i for i in range(nu - 2, -1, -1)] + [j * nu for j in range(nv - 2, 0, -1)]
        F3, UV3 = [], []
        run = 0.0
        for a, b in zip(rim, rim[1:] + rim[:1]):
            d = float(np.linalg.norm(V[b] - V[a]))
            F3.append([b, a, a + k, b + k]); UV3 += [(run + d, 0), (run, 0), (run, thick), (run + d, thick)]
            run += d
        self.shell(np.concatenate([V, back]), F + [[i + k for i in f] for f in F2] + F3, mat, np.concatenate([np.array(UV), UV2, np.array(UV3)]) + self.rng.random((1, 2)) * 3)

    def loft(self, rings, mat, look=None, closed=True, caps=False):
        """Joins loops of equal point count. Closed solid with caps, else say where it looks."""
        R = [np.asarray(r, float) for r in rings]
        m = len(R[0])
        V = np.concatenate(R)
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(R[0], -1, 0) - R[0], axis=1))])
        up = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a, axis=1).mean() for a, b in zip(R, R[1:])])])
        F, UV = [], []
        for j in range(len(R) - 1):
            for i in range(m if closed else m - 1):
                k = (i + 1) % m
                F.append([j * m + i, j * m + k, (j + 1) * m + k, (j + 1) * m + i])
                UV += [(run[i], up[j]), (run[i + 1], up[j]), (run[i + 1], up[j + 1]), (run[i], up[j + 1])]
        if caps:
            for end, r in ((0, R[0]), (len(R) - 1, R[-1])):
                n = unit(np.sum(np.cross(r - r.mean(0), np.roll(r, -1, 0) - r.mean(0)), 0))
                a = unit(np.cross(n, (0, 0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0, 0)))
                q = np.stack([(r - r.mean(0)) @ a, (r - r.mean(0)) @ np.cross(n, a)], 1)
                for f in triangles(q):
                    f = list(f) if end else list(f)[::-1]
                    F.append([end * m + i for i in f]); UV += [tuple(q[i]) for i in f]
        self.shell(V, F, mat, np.array(UV) + self.rng.random((1, 2)) * 3, look)

    # ---- a panel cut out of a smooth surface
    def skin(self, f, u, v, mat, out, hole=None, du=0.3, dv=0.2, fold=0.018, r=0.0025, gap=0.0012, lift=0.0, hole_fold=None, thick=0.0):
        """f(U, V) -> points. u, v: ranges. hole: a rounded rectangle from rrect(). out(P) -> rough outward direction.
        The rim is rounded over r and turned in by fold, as sheet metal is; thick closes the back instead (glass)."""
        g = gap + r
        (u0, u1), (v0, v1) = (min(u) + g, max(u) - g), (min(v) + g, max(v) - g)
        nu, nv = max(1, math.ceil((u1 - u0) / du)), max(1, math.ceil((v1 - v0) / dv))
        F = []
        if hole is None:
            U, W = np.meshgrid(np.linspace(u0, u1, nu + 1), np.linspace(v0, v1, nv + 1))
            Q = np.stack([U.ravel(), W.ravel()], 1)
            w = nu + 1
            F = [[j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i] for j in range(nv) for i in range(nu)]
            rims = [([i for i in range(nu)] + [j * w + nu for j in range(nv)] + [nv * w + i for i in range(nu, 0, -1)] + [j * w for j in range(nv, 0, -1)], 1)]
        else:
            q = inset(np.asarray(hole, float), -g)   # rrect: four arcs of equal length, anticlockwise from the lower left
            k = len(q) // 4
            corner = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            H, O = [], []
            for c in range(4):
                a = q[c * k:(c + 1) * k]
                H += list(a); O += [corner[c]] * k
                b, e = a[-1], q[((c + 1) % 4) * k]
                n = max(1, math.ceil(np.linalg.norm(np.subtract(corner[(c + 1) % 4], corner[c])) / (du if c % 2 == 0 else dv)))
                for j in range(1, n):
                    H.append(b + (e - b) * j / n); O.append(np.array(corner[c]) + (np.array(corner[(c + 1) % 4]) - np.array(corner[c])) * j / n)
            H, O = np.array(H), np.array(O, float)
            m = len(H)
            depth = max(2, math.ceil(max(hole[:, 0].min() - u0, u1 - hole[:, 0].max(), hole[:, 1].min() - v0, v1 - hole[:, 1].max()) / max(du, dv)))
            Q = np.concatenate([O + (H - O) * t for t in np.linspace(0, 1, depth + 1)])
            first, outer = [], []          # the outer row repeats each corner: keep one index for each distinct point
            for i in range(m):
                first.append(first[-1] if i and np.allclose(O[i], O[i - 1]) else i)
            for j in range(depth):
                for i in range(m):
                    e = (i + 1) % m
                    a, b = (first[i], first[e]) if j == 0 else (j * m + i, j * m + e)
                    F.append([a, b, (j + 1) * m + e, (j + 1) * m + i] if a != b else [a, (j + 1) * m + e, (j + 1) * m + i])
            outer = sorted(set(first))
            rims = [(outer, 1), ([depth * m + i for i in range(m)], -1)]
        e = 1e-3
        P = f(Q[:, 0], Q[:, 1])
        N = unit(np.cross(f(Q[:, 0] + e, Q[:, 1]) - f(Q[:, 0] - e, Q[:, 1]), f(Q[:, 0], Q[:, 1] + e) - f(Q[:, 0], Q[:, 1] - e)))
        sgn = 1 if np.sum(N * out(P)) > 0 else -1
        N = N * sgn
        P = P + N * lift
        V, UV, F = [P], [Q], [list(q) for q in F]
        count, back = len(P), {}
        for k, (ids, side) in enumerate(rims):
            deep = thick if thick else (fold if k == 0 or hole_fold is None else hole_fold)
            if deep <= 0:
                continue
            B, n = P[ids], N[ids]
            t = unit(np.roll(B, -1, 0) - np.roll(B, 1, 0))
            o = np.cross(t, n) * side * sgn     # in the surface, away from the panel
            rows = [(0.7, 0.3), (1.0, 1.0), (1.0, 1.0 + (deep - r) / r)] if not thick else [(0.7, 0.3), (1.0, 1.0), (1.0, thick / r - 1.0), (0.7, thick / r - 0.3)]
            prev = ids
            for a, b in rows:
                V.append(B + o * r * a - n * r * b); UV.append(Q[ids] + 0.0 + (b * r) * np.array([[0.7, 0.7]]))
                now = list(range(count, count + len(ids)))
                count += len(ids)
                for i in range(len(ids)):
                    j = (i + 1) % len(ids)
                    F.append([prev[j], prev[i], now[i], now[j]] if side > 0 else [prev[i], prev[j], now[j], now[i]])
                prev = now
            back[k] = (ids, prev)
        if thick:
            base = count
            V.append(P - N * thick); UV.append(Q)
            F += [[base + i for i in reversed(q)] for q in F[:len(F)] if max(q) < len(P)]
            for ids, last in back.values():
                for i in range(len(ids)):
                    j = (i + 1) % len(ids)
                    q = [last[j], last[i], base + ids[i], base + ids[j]]
                    F.append(q if rims[0][0] is ids else q[::-1])
        V, UV = np.concatenate(V), np.concatenate(UV)
        if sgn < 0:
            F = [q[::-1] for q in F]
        flat = np.concatenate([np.asarray(q) for q in F])
        self._push(V[None], F, (UV[flat] + self.rng.random((1, 2)) * 3)[None], mat)

    # ---- marks of use
    def film(self, at, u, v, ru, rv, mat=SCUFF, n=14, rough=0.3):
        """A thin ragged patch lying on a surface: u, v span it, u x v looks out."""
        u, v = np.asarray(u, float), np.asarray(v, float)
        k = 1 + (self.rng.random(n) - 0.5) * 2 * rough
        k = (np.roll(k, 1) + 2 * k + np.roll(k, -1)) / 4
        a = np.arange(n) * 2 * math.pi / n
        P = np.asarray(at, float) + (k * ru * np.cos(a))[:, None] * u + (k * rv * np.sin(a))[:, None] * v
        self.shell(np.concatenate([P, np.asarray(at, float)[None]]), [[i, (i + 1) % n, n] for i in range(n)], mat, None, np.cross(u, v))

    def scratch(self, at, along, across, length, width, mat=SCUFF):
        a, b = np.asarray(along, float) * length / 2, np.asarray(across, float) * width / 2
        p = np.asarray(at, float)
        self.shell([p - a, p - a * 0.1 - b, p + a, p + a * 0.2 + b], [[0, 1, 2, 3]], mat, None, np.cross(a, b))


def path3(q, axis, t):
    """A 2D outline as 3D points in the plane axis = t: 'x' (y, z), 'y' (x, z), 'z' (x, y)."""
    q, k = np.asarray(q, float), np.full(len(q), float(t))
    return np.stack({"x": (k, q[:, 0], q[:, 1]), "y": (q[:, 0], k, q[:, 1]), "z": (q[:, 0], q[:, 1], k)}[axis], 1)


def bead(w, h, n=4, base=-0.004):
    """Trim profile for sweep: flat back, rounded face; w wide, h proud."""
    a = np.linspace(0, math.pi, n * 2 + 1)
    return np.concatenate([[(-w / 2, base), (w / 2, base)], np.stack([w / 2 * np.cos(a), h * (0.35 + 0.65 * np.sin(a))], 1)])


def finish(k, smooth=38):
    """One mesh object; the pwkit Part joins it with nothing else."""
    k.flush(smooth)
