"""Coachbuilding helpers for the vehicle family: curved shells cut into real panels, swept trim, cushions and wheels.

A body is a smooth analytic surface pos(u, v). A panel is a region of that surface, bounded by outlines drawn in side, top or
front view, triangulated in parameter space and given a folded edge. Normals come from the surface itself, so holes and
seams never disturb the shading. Vehicles face +X, so their left side is +Y and the driver sits on the right, at -Y."""
import math
from bisect import bisect_right

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from pwkit import slot

SIDE, TOP, FRONT = (0, 2), (0, 1), (1, 2)


# ------------------------------------------------------------ curves
def spline(pts):
    """Monotone cubic through (x, y) points; flat outside them."""
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]

    def f(x):
        if x <= xs[0]:
            return ys[0] + m[0] * (x - xs[0])
        if x >= xs[-1]:
            return ys[-1] + m[-1] * (x - xs[-1])
        i = bisect_right(xs, x) - 1
        h = xs[i + 1] - xs[i]
        t = (x - xs[i]) / h
        return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h * m[i + 1])
    return f


def ease(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def rounded(pts, r=0.03, seg=6):
    """A closed polygon with filleted corners. A point may carry its own radius as a third value."""
    out, n = [], len(pts)
    for i in range(n):
        a, b, c = Vector(pts[i - 1][:2]), Vector(pts[i][:2]), Vector(pts[(i + 1) % n][:2])
        rad = pts[i][2] if len(pts[i]) > 2 else r
        d1, d2 = (a - b), (c - b)
        l1, l2 = d1.length, d2.length
        d1, d2 = d1 / l1, d2 / l2
        cosang = max(-1.0, min(1.0, d1.dot(d2)))
        half = math.acos(cosang) / 2
        if rad <= 1e-5 or half > math.pi / 2 - 0.02 or half < 0.02:
            out.append(tuple(b))
            continue
        cut = min(rad / math.tan(half), 0.48 * l1, 0.48 * l2)
        for k in range(seg + 1):
            t = k / seg
            q = (b + d1 * cut) * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + d2 * cut) * t * t
            out.append(tuple(q))
    return out


def rrect(u0, u1, v0, v1, r=0.03, seg=6):
    return rounded([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], r, seg)


def circle(cx, cy, rx, ry=None, n=32):
    ry = rx if ry is None else ry
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def dense(loop, step, closed=True):
    out, n = [], len(loop)
    for i in range(n if closed else n - 1):
        a, b = Vector(loop[i]), Vector(loop[(i + 1) % n])
        k = max(1, math.ceil((b - a).length / step))
        out += [tuple(a.lerp(b, j / k)) for j in range(k)]
    if not closed:
        out.append(tuple(loop[-1]))
    return out


# ------------------------------------------------------------ surfaces
def ring_super(a, b, n=4.5, samples=1600):
    """Plan outline as a superellipse; returns (perimeter, f(u) -> unit X, Y), u = 0 at the front centre, +u toward +Y."""
    nf, nr = n if isinstance(n, tuple) else (n, n)  # squareness of the front and the rear half
    al = np.linspace(0, 2 * math.pi, samples + 1)
    c, s = np.cos(al), np.sin(al)
    n = np.where(c > 0, nf, nr)
    r = 1 / (np.abs(c) ** n + np.abs(s) ** n) ** (1 / n)
    d = np.hypot(np.diff(r * c) * a, np.diff(r * s) * b)
    run = np.concatenate([[0], np.cumsum(d)]).tolist()
    total, step = run[-1], 2 * math.pi / samples

    def f(u):
        u %= total
        i = min(samples - 1, bisect_right(run, u) - 1)
        x = (i + (u - run[i]) / (run[i + 1] - run[i])) * step
        cx, sx = math.cos(x), math.sin(x)
        k = nf if cx > 0 else nr
        q = 1 / (abs(cx) ** k + abs(sx) ** k) ** (1 / k)
        return q * cx, q * sx
    return total, f


def ring_round(a, b, rf, rr, bow_f=6.0, bow_r=3.0):
    """Plan outline as a rounded rectangle with bowed ends (bow angles in degrees), for buses, trams, vans and cabs."""
    def end(r, bow):
        d = math.radians(bow)
        ye = b - r + r * math.sin(d)
        xe = a - ye * math.tan(d) / 2
        return d, ye, xe, xe - r * math.cos(d)
    df, yf, xf, cf = end(rf, bow_f)
    dr, yr, xr, cr = end(rr, bow_r)
    lens = [yf, rf * (math.pi / 2 - df), cf + cr, rr * (math.pi / 2 - dr), yr]
    half = sum(lens)

    def f(u):
        u = (u + half) % (2 * half) - half
        sy, w = (1, u) if u >= 0 else (-1, -u)
        if w < lens[0]:
            x, y = a - w * w / yf * math.tan(df) / 2, w
        elif w < sum(lens[:2]):
            q = df + (w - lens[0]) / rf
            x, y = cf + rf * math.cos(q), b - rf + rf * math.sin(q)
        elif w < sum(lens[:3]):
            x, y = cf - (w - sum(lens[:2])), b
        elif w < sum(lens[:4]):
            q = dr + (sum(lens[:4]) - w) / rr
            x, y = -(cr + rr * math.cos(q)), b - rr + rr * math.sin(q)
        else:
            y = half - w
            x = -(a - y * y / yr * math.tan(dr) / 2)
        return x / a, sy * y / b
    return 2 * half, f


class Surf:
    """Any smooth surface pos(u, v) whose du x dv points outward."""

    def __init__(self, pos, urange=(0, 1), vrange=(0, 1), grid=(150, 60)):
        self.pos, self.urange, self.vrange, self.grid, self._table = pos, urange, vrange, grid, None

    def normal(self, u, v, e=2e-4):
        n = (self.pos(u + e, v) - self.pos(u - e, v)).cross(self.pos(u, v + e) - self.pos(u, v - e))
        return n.normalized() if n.length > 1e-14 else Vector((0, 0, 1))

    def both(self, u, v, e=1e-4):
        """Point and normal together, with three evaluations instead of five."""
        q = self.pos(u, v)
        n = (self.pos(u + e, v) - q).cross(self.pos(u, v + e) - q)
        return q, (n.normalized() if n.length > 1e-13 else self.normal(u, v))

    def _guess(self, axes, side):
        if self._table is None:
            (u0, u1), (v0, v1), (nu, nv) = self.urange, self.vrange, self.grid
            uv = np.array([(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv) for i in range(nu + 1) for j in range(nv + 1)])
            co = np.array([self.pos(*q) for q in uv.tolist()])
            g = co.reshape(nu + 1, nv + 1, 3)
            no = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1)).reshape(-1, 3)
            self._table = uv, co, no / np.maximum(1e-12, np.linalg.norm(no, axis=1))[:, None]
        uv, co, no = self._table
        facing = 3 - sum(axes)
        return uv, co, no[:, facing] * side > 0.12

    def inv(self, a, b, axes, side=1):
        """Parameters of the point seen at (a, b) in a view; side picks the +/- face."""
        uv, co, ok = self._guess(axes, side)
        d = (co[:, axes[0]] - a) ** 2 + (co[:, axes[1]] - b) ** 2 + np.where(ok, 0, 1e6)
        u, v = uv[int(np.argmin(d))]
        e = 1e-4
        for _i in range(14):
            q = self.pos(u, v)
            r0, r1 = q[axes[0]] - a, q[axes[1]] - b
            if abs(r0) + abs(r1) < 1e-6:
                break
            pu, pv = self.pos(u + e, v), self.pos(u, v + e)
            j = [[(pu[k] - q[k]) / e, (pv[k] - q[k]) / e] for k in axes]
            det = j[0][0] * j[1][1] - j[0][1] * j[1][0]
            if abs(det) < 1e-6:
                break
            du, dv = (r0 * j[1][1] - r1 * j[0][1]) / det, (j[0][0] * r1 - j[1][0] * r0) / det
            k = min(1.0, 0.08 / (abs(du) + abs(dv) + 1e-9))
            u, v = u - du * k, v - dv * k
        return u, v

    def draw(self, pts, axes, side=1, step=0.02, closed=True):
        """An outline drawn in a view, carried onto the surface as parameters."""
        return [self.inv(a, b, axes, side) for a, b in dense(pts, step, closed)]

    def mix(self, *segments):
        """One outline from several stretches, each ('uv'|'side'|'top'|'front', points, face)."""
        out = []
        for view, pts, *face in segments:
            if view == "uv":
                out += [tuple(q) for q in dense(pts, 0.02, False)]
            else:
                out += self.draw(pts, {"side": SIDE, "top": TOP, "front": FRONT}[view], face[0] if face else 1, 0.02, False)
        return [q for i, q in enumerate(out) if math.dist(q, out[i - 1]) > 2e-4]

    def path(self, loop, lift=0.0):
        got = [self.both(*q) for q in loop]
        return [q + n * lift for q, n in got], [n for _q, n in got]


class Shell(Surf):
    """A wall that follows a plan ring from z0 to z1, closed by a crowned top.

    prof(z) -> (front x, rear x, half width); top(x, y) -> crown height; power(x, y) -> (p, r) of the shoulder (1 - t^p)^(1/r)."""

    def __init__(self, ring, z0, z1, prof, top, power=lambda x, y: (8, 3), bulge=None, ref=(8, 3), half=0.8, rise=0.3, xm=0.0, grid=(170, 70)):
        self.total, self.ring = ring
        self.z0, self.z1, self.prof, self.top, self.power, self.bulge, self.xm = z0, z1, prof, top, power, bulge, xm
        self.h = z1 - z0
        ang = np.linspace(0, math.pi / 2, 1200)
        rho, up = np.cos(ang) ** (2 / ref[0]), np.sin(ang) ** (2 / ref[1])
        run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rho) * half, np.diff(up) * rise))])
        self._run, self._rho = run.tolist(), rho.tolist()
        self.vmax = self.h + self._run[-1]
        super().__init__(self._pos, (-self.total / 2, self.total / 2), (0, self.vmax * 0.985), grid)

    def v_at(self, rho):
        """The v at which the crown has shrunk to a given fraction of the plan ring."""
        i = min(range(len(self._rho)), key=lambda k: abs(self._rho[k] - rho))
        return self.h + self._run[i]

    def lid(self, x, y):
        """Height of the crown over (x, y) on a boxy ring, where the distance to the nearest wall decides the shoulder."""
        xf, xr, b = self.prof(self.z1)
        rho = max((x - self.xm) / (xf - self.xm), (self.xm - x) / (self.xm - xr), abs(y) / b)
        pw, r = self.power(x, y)
        return self.z1 + (self.top(x, y) - self.z1) * max(0.0, 1 - rho ** pw) ** (1 / r)

    def crown(self, n=4.5, urange=None):
        """The same top surface as a plain (x, y) chart, regular through the centre. Superellipse rings only."""
        xf, xr, b = self.prof(self.z1)

        def pos(x, y):
            a = (xf - self.xm) if x > self.xm else (self.xm - xr)
            k = n if not isinstance(n, tuple) else n[0] if x > self.xm else n[1]
            rho = (abs((x - self.xm) / a) ** k + abs(y / b) ** k) ** (1 / k)
            pw, r = self.power(x, y)
            q = Vector((x, y, self.z1 + (self.top(x, y) - self.z1) * max(0.0, 1 - rho ** pw) ** (1 / r)))
            return q + self.bulge(q) if self.bulge else q
        return Surf(pos, (xr, xf), (-b, b))

    def _pos(self, u, v):
        ux, uy = self.ring(u)
        w = v - self.h
        z, rho = self.z0 + v, 1.0
        if w > 0:
            i = min(len(self._run) - 2, bisect_right(self._run, w) - 1)
            t = (w - self._run[i]) / (self._run[i + 1] - self._run[i])
            rho = max(1e-4, self._rho[i] + (self._rho[i + 1] - self._rho[i]) * min(1.0, t))
            z = self.z1
        xf, xr, b = self.prof(z)
        x = self.xm + ((xf - self.xm) if ux > 0 else (self.xm - xr)) * ux * rho
        y = b * uy * rho
        if w > 0:
            p, r = self.power(x, y)
            z = self.z1 + (self.top(x, y) - self.z1) * max(0.0, 1 - rho ** p) ** (1 / r)
        q = Vector((x, y, z))
        return q + self.bulge(q) if self.bulge else q


# ------------------------------------------------------------ meshes
def raw(p, verts, faces, mat, norms=None, mirror=False, smooth=40):
    """Adds a mesh from arrays, with exact vertex normals when given; mirror also adds the copy at -y."""
    verts, faces = [Vector(v) for v in verts], [tuple(f) for f in faces]
    if mirror:
        n = len(verts)
        verts += [Vector((v.x, -v.y, v.z)) for v in verts]
        faces += [tuple(n + i for i in reversed(f)) for f in faces]
        norms = norms + [Vector((v.x, -v.y, v.z)) for v in norms] if norms else None
    me = bpy.data.meshes.new(p.name)
    me.from_pydata(verts, [], faces)
    me.materials.append(slot(mat))
    ob = bpy.data.objects.new(p.name, me)
    bpy.context.scene.collection.objects.link(ob)
    if norms:
        me.shade_smooth()
        me.normals_split_custom_set_from_vertices(norms)
    else:
        p._shade(ob, smooth)
    p._box_uv(ob, None)
    p.objects.append(ob)
    return ob


def mirrored(p, obs):
    """The same parts on the other side of the vehicle (y -> -y), facing outward again."""
    out = []
    for ob in obs if isinstance(obs, (list, tuple)) else [obs]:
        me = ob.data
        new = bpy.data.meshes.new(p.name)
        new.from_pydata([(v.co.x, -v.co.y, v.co.z) for v in me.vertices], [], [tuple(reversed(f.vertices)) for f in me.polygons])
        new.shade_smooth()
        nn = []
        for f in me.polygons:
            nn += [Vector((c.vector.x, -c.vector.y, c.vector.z)) for c in reversed([me.corner_normals[i] for i in f.loop_indices])]
        src, dst = me.uv_layers[0].data, new.uv_layers.new(name="UVMap").data
        k = 0
        for f in me.polygons:
            for i in reversed(f.loop_indices):
                dst[k].uv = src[i].uv
                k += 1
        new.normals_split_custom_set(nn)
        new.materials.append(me.materials[0])
        q = bpy.data.objects.new(p.name, new)
        bpy.context.scene.collection.objects.link(q)
        p.objects.append(q)
        out.append(q)
    return out


def _area(loop):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1])) / 2


def _inside(px, py, loop):
    odd = np.zeros(len(px), bool)
    for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
        if y0 != y1:
            odd ^= ((y0 > py) != (y1 > py)) & (px < (x1 - x0) * (py - y0) / (y1 - y0) + x0)
    return odd


def _lean(q, sag=0.02, longest=0.85):
    """Drops outline points that lie on a straight run between their neighbours; flush edges are never passed here."""
    keep, a, n = [0], 0, len(q)
    for i in range(1, n):
        x, y = q[(i + 1) % n][0] - q[a][0], q[(i + 1) % n][1] - q[a][1]
        d = math.hypot(x, y)
        if d > longest or any(abs(x * (q[k][1] - q[a][1]) - y * (q[k][0] - q[a][0])) > sag * max(d, 1e-9) for k in range(a + 1, i + 1)):
            keep.append(i)
            a = i
    return [q[i] for i in keep] if len(keep) > 7 else q


def panel(p, S, outline, mat, holes=(), step=(0.03, 0.03), fold=0.012, hole_fold=None, r=0.003, gap=0.0, lift=0.0, thick=0.0, flip=False,
          mirror=False, shape=None, open_edge=None):
    """Cuts a panel out of surface S. fold: depth of the turned-in edge; thick: closes the back as well (glass, flaps).
    shape(point, normal, u, v) may press the panel into relief (louvres, swages, pleats). open_edge(u, v) marks border points that
    stay flush because another panel continues there."""
    step = (step, step) if isinstance(step, (int, float)) else step
    fold = thick if thick else fold
    loops = []
    for k, loop in enumerate([outline, *holes]):
        q = [(a / step[0], b / step[1]) for a, b in loop]
        if fold > 0 and open_edge is None:
            q = _lean(q)
        q = dense(q, 0.85)
        if (_area(q) > 0) != (k == 0):
            q.reverse()
        loops.append(q)
    flat = [c for q in loops for c in q]
    us, vs = [c[0] for c in loops[0]], [c[1] for c in loops[0]]
    gx, gy = np.meshgrid(np.arange(min(us), max(us), 1.0), np.arange(min(vs), max(vs), 1.0))
    gx = gx + (np.arange(gx.shape[0]) % 2)[:, None] * 0.5
    gx, gy = gx.ravel(), gy.ravel()
    keep = _inside(gx, gy, loops[0])
    for q in loops[1:]:
        keep &= ~_inside(gx, gy, q)
    gx, gy = gx[keep], gy[keep]
    if len(gx):
        edge = np.array(flat)
        near = np.full(len(gx), 9.0)
        for i in range(0, len(edge), 64):
            near = np.minimum(near, np.hypot(gx[:, None] - edge[None, i:i + 64, 0], gy[:, None] - edge[None, i:i + 64, 1]).min(1))
        gx, gy = gx[near > 0.55], gy[near > 0.55]
    pts = flat + list(zip(gx.tolist(), gy.tolist()))
    cons, base = [], 0
    for q in loops:
        cons += [(base + i, base + (i + 1) % len(q)) for i in range(len(q))]
        base += len(q)
    co, _e, tri, orig, _oe, _of = delaunay_2d_cdt([Vector(c) for c in pts], cons, [], 0, 1e-6)
    back = [o[0] if o else -1 for o in orig]
    cx = np.array([sum(co[i][0] for i in t) / 3 for t in tri])
    cy = np.array([sum(co[i][1] for i in t) / 3 for t in tri])
    good = _inside(cx, cy, loops[0])
    for q in loops[1:]:
        good &= ~_inside(cx, cy, q)
    faces = [tuple(back[i] for i in t) for t, g in zip(tri, good) if g and min(back[i] for i in t) >= 0]
    P, N = [], []
    for a, b in pts:
        u, v = a * step[0], b * step[1]
        q, n = S.both(u, v)
        if shape:
            q, n = shape(q, n, u, v)
        P.append(q + n * lift)
        N.append(n)
    tail, base = [], 0
    for k, q in enumerate(loops):
        depth = fold if k == 0 or hole_fold is None else hole_fold
        ids, m = [base + i for i in range(len(q))], len(q)
        base += m
        if depth <= 0 and gap <= 0:
            continue
        T, old = [], [P[i].copy() for i in ids]
        for i in range(m):
            t1, t2 = (old[i] - old[i - 1]).normalized(), (old[(i + 1) % m] - old[i]).normalized()
            t = (t1 + t2)
            t = t.normalized() if t.length > 1e-6 else t1
            T.append(N[ids[i]].cross(t).normalized() / max(0.6, math.sqrt(max(0.0, (1 + t1.dot(t2)) / 2))))
        shut = [open_edge is not None and open_edge(q[i][0] * step[0], q[i][1] * step[1]) for i in range(m)]
        rad = r if depth > 0 else 0.0
        for i, j in enumerate(ids):
            if shut[i]:
                continue
            P[j] = P[j] + T[i] * (gap + rad)
        if depth <= 0:
            continue
        prev = ids
        for ang, extra in ((55, 0), (90, max(0.0, depth - rad))):
            s, c = math.sin(math.radians(ang)), math.cos(math.radians(ang))
            row = []
            for i, j in enumerate(ids):
                row.append(len(P))
                P.append(P[j] - T[i] * rad * s - N[j] * (rad * (1 - c) + extra))
                N.append((N[j] * c - T[i].normalized() * s).normalized())
            faces += [(prev[(i + 1) % m], prev[i], row[i], row[(i + 1) % m]) for i in range(m) if not (shut[i] and shut[(i + 1) % m])]
            prev = row
        tail.append((ids, prev))
    if thick:
        rep = {}
        n0 = len(pts)
        for i in range(n0):
            rep[i] = len(P)
            P.append(P[i] - N[i] * thick)
            N.append(-N[i])
        for ids, last in tail:
            for i, j in zip(ids, last):
                P[rep[i]] = P[j].copy()
        faces += [tuple(rep[i] for i in reversed(f)) for f in faces if max(f) < n0]
    if flip:
        faces, N = [tuple(reversed(f)) for f in faces], [-n for n in N]
    return raw(p, P, faces, mat, N, mirror)


def sweep(p, pts, ups, profile, mat, closed=False, smooth=35, taper=None, bevel=0.0):
    """Carries a closed profile [(side, out), ...] along a path; ups gives the 'out' direction at each point."""
    pts = [Vector(q) for q in pts]
    n, m = len(pts), len(profile)
    ups = [Vector(ups)] * n if isinstance(ups[0], (int, float)) else ups
    bm = bmesh.new()
    rings = []
    for i, q in enumerate(pts):
        a = pts[i - 1] if i or closed else q
        b = pts[(i + 1) % n] if i < n - 1 or closed else q
        t1, t2 = (q - a), (b - q)
        t = ((t1.normalized() if t1.length > 1e-9 else Vector()) + (t2.normalized() if t2.length > 1e-9 else Vector())).normalized()
        up = (ups[i] - t * ups[i].dot(t)).normalized()
        side = t.cross(up)
        k = taper(i / max(1, n - 1)) if taper else 1.0
        rings.append([bm.verts.new(q + side * s * k + up * o * k) for s, o in profile])
    for i in range(n if closed else n - 1):
        A, B = rings[i], rings[(i + 1) % n]
        for j in range(m):
            bm.faces.new((A[j], A[(j + 1) % m], B[(j + 1) % m], B[j]))
    if not closed:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    return p._add(bm, mat, bevel, 1, smooth, "box", None, None, 0.0)


def pill(w, h, seg=4, base=0.0):
    """Trim profile: flat back at 'base', rounded face; w wide, h proud."""
    out = [(-w / 2, base), (w / 2, base)]
    for i in range(seg * 2 + 1):
        a = math.pi * i / (seg * 2)
        out.append((w / 2 * math.cos(a), base + h * (0.35 + 0.65 * math.sin(a))))
    return out


def thin(pts, ups, sag=0.0003, turn_deg=3.0, longest=0.6):
    """Drops points a straight run does not need: keeps one wherever the path or the surface direction bends."""
    lim, keep, a = math.cos(math.radians(turn_deg)), [0], 0
    for i in range(1, len(pts) - 1):
        nxt, run = pts[i + 1], pts[i + 1] - pts[a]
        length = run.length
        bend = any(((pts[k] - pts[a]) - run * ((pts[k] - pts[a]).dot(run) / max(1e-12, length * length))).length > sag for k in range(a + 1, i + 1))
        if bend or ups[i + 1].dot(ups[a]) < lim or length > longest:
            keep.append(i)
            a = i
    keep.append(len(pts) - 1)
    return [pts[i] for i in keep], [ups[i] for i in keep]


def ribbon(p, S, loop, w, h, mat, closed=True, lift=0.0, smooth=40):
    """Rubber gasket or chrome strip lying along a parameter path."""
    pts, nn = thin(*S.path(loop, lift))
    return sweep(p, pts, nn, pill(w, h, 2 if w < 0.03 else 3, -0.004), mat, closed, smooth)


def loft(p, rings, mat, caps=True, closed=True, smooth=50, subdiv=0):
    """Joins rings of equal point count; subdiv > 0 rounds it with a subdivision surface."""
    bm = bmesh.new()
    rr = [[bm.verts.new(q) for q in ring] for ring in rings]
    m = len(rr[0])
    for A, B in zip(rr, rr[1:]):
        for j in range(m if closed else m - 1):
            bm.faces.new((A[j], A[(j + 1) % m], B[(j + 1) % m], B[j]))
    if caps:
        bm.faces.new(rr[0])
        bm.faces.new(rr[-1])
    if subdiv:
        me = bpy.data.meshes.new("t")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        ob = bpy.data.objects.new("t", me)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new("s", "SUBSURF")
        mod.levels = subdiv
        p._apply(ob)
        bm.free()
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bpy.data.objects.remove(ob)
    return p._add(bm, mat, 0.0, 1, smooth, "box", None, None, 0.0)


def place(ob, at=(0, 0, 0), rot=(0, 0, 0)):
    """Rotates about the origin (x, y, z degrees) and then moves one or more objects."""
    r = Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ Matrix.Rotation(math.radians(rot[0]), 4, "X")
    for o in ob if isinstance(ob, (list, tuple)) else [ob]:
        o.data.transform(Matrix.Translation(Vector(at)) @ r)
    return ob


def cushion(p, size, mat, r=0.04, crown=0.02, pleats=0, depth=0.006, at=(0, 0, 0), rot=(0, 0, 0), seg=None, dent=0.0, piping=None):
    """An upholstered pad, base centred at z = 0. Pleats run along x; crown swells the top; dent is where people sit."""
    sx, sy, sz = size
    nx, ny, nz = seg or (8, max(12, pleats * 5), 4)
    r = min(r, sx / 2.01, sy / 2.01, sz / 2.01)
    bm = bmesh.new()

    def warp(q):
        q = Vector((math.sin(q[0] * math.pi / 2), math.sin(q[1] * math.pi / 2) if not pleats else q[1], q[2]))
        c = Vector((q.x * sx / 2, q.y * sy / 2, q.z * sz / 2))
        inner = Vector((max(-sx / 2 + r, min(sx / 2 - r, c.x)), max(-sy / 2 + r, min(sy / 2 - r, c.y)), max(-sz / 2 + r, min(sz / 2 - r, c.z))))
        d = c - inner
        c = inner + d.normalized() * r if d.length > 1e-9 else inner
        if q.z > 0:
            k = (1 - abs(q.x) ** 4) * (1 - abs(q.y) ** 4) * q.z
            c.z += crown * k
            if pleats:
                c.z -= depth * k * (1 - abs(math.sin(math.pi * pleats * (q.y + 1) / 2)) ** 0.6)
            c.z -= dent * k * max(math.exp(-((q.y - s) / 0.24) ** 2 - ((q.x + 0.1) / 0.5) ** 2) for s in (-0.5, 0.5))
        return c + Vector((0, 0, sz / 2))
    for ax, (na, nb) in ((2, (nx, ny)), (0, (ny, nz)), (1, (nz, nx))):
        for sgn in (-1, 1):
            grid = []
            for i in range(na + 1):
                line = []
                for j in range(nb + 1):
                    q = [0, 0, 0]
                    q[(ax + 1) % 3], q[(ax + 2) % 3], q[ax] = 2 * i / na - 1, 2 * j / nb - 1, sgn
                    line.append(bm.verts.new(warp(q)))
                grid.append(line)
            for i in range(na):
                for j in range(nb):
                    bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    out = [p._add(bm, mat, 0.0, 1, 60, "box", None, None, 0.0)]
    if piping:
        k = r * 0.30
        z = sz - k
        out.append(p.tube([(a, b, z) for a, b in rounded([(-sx / 2 + k, -sy / 2 + k), (sx / 2 - k, -sy / 2 + k), (sx / 2 - k, sy / 2 - k), (-sx / 2 + k, sy / 2 - k)], r * 0.8)],
                          0.005, piping, sides=8, closed=True))
    return place(out, at, rot)


# ------------------------------------------------------------ wheels: built round the Y axis, outer face toward +Y
def turn(p, profile, mat, at=(0, 0, 0), sides=64, side=1, smooth=40):
    """Lathe about the axle: profile is [(radius, y), ...] with +y outward."""
    ob = p.lathe(profile, mat, sides=sides, smooth=smooth)
    return place(ob, at, (-90 * side, 0, 0))


def tyre(p, R, rim, width, mat="rubber", at=(0, 0, 0), side=1, lugs=36, groove=0.006, per=4, ribs=3, whitewall=False):
    """A treaded tyre: bulged sidewalls, bead, shoulder lugs with sipes and circumferential ribs."""
    w, h = width / 2, R - rim
    half = [(rim - 0.004, w * 0.74), (rim + h * 0.10, w * 0.83), (rim + h * 0.13, w * 0.89), (rim + h * 0.35, w * 0.985), (rim + h * 0.52, w),
            (rim + h * 0.69, w * 0.975), (rim + h * 0.72, w * 0.99), (rim + h * 0.80, w * 0.93), (rim + h * 0.92, w * 0.86)]
    crown = []
    for k in range(ribs):
        a, b = -0.80 + 1.6 * k / ribs, -0.80 + 1.6 * (k + 1) / ribs
        g = 0.045
        for t, deep in ((a + g, 0), (b - g, 0), (b - g * 0.6, 1), (b + g * 0.6, 1)):
            if k == ribs - 1 and deep:
                continue
            crown.append((R - 0.030 * h * 4 * (t * t) * 0.5 - (groove if deep else 0), -t * w, not deep))
    prof = [(a, b, False) for a, b in half] + [(a, b, c) for a, b, c in crown] + [(a, -b, False) for a, b in reversed(half)]
    shoulder = {len(half) - 1, len(half) - 2, len(half), len(prof) - len(half), len(prof) - len(half) + 1, len(prof) - len(half) - 1}
    n = lugs * per
    V, F = [], []
    for i in range(n):
        for k, (rad, y, top) in enumerate(prof):
            phase = (i + (per // 2 if y < 0 else 0)) % per
            if k in shoulder and phase == 0:
                rad -= groove
            elif top and phase == 0 and k not in shoulder:
                rad -= groove * 0.35
            a = 2 * math.pi * (i + (0.4 if phase == 0 else 0)) / n
            V.append((rad * math.cos(a), y, rad * math.sin(a)))
    m = len(prof)
    for i in range(n):
        for k in range(m - 1):
            a, b = i * m + k, ((i + 1) % n) * m + k
            F.append((a, a + 1, b + 1, b))
    bm = bmesh.new()
    vv = [bm.verts.new(v) for v in V]
    for f in F:
        bm.faces.new([vv[i] for i in f])
    out = [p._add(bm, mat, 0.0, 1, 38, "box", None, Matrix.Translation(Vector(at)), 0.0)]
    if whitewall:
        out.append(turn(p, [(rim + h * 0.16, w * 0.90), (rim + h * 0.18, w * 0.935), (rim + h * 0.38, w * 1.005), (rim + h * 0.40, w * 0.99)], whitewall, at, 96, side))
    return out


def disc(p, y_of_r, r0, r1, holes, hole, mat, at=(0, 0, 0), side=1, step=0.016):
    """A pressed wheel centre with pierced slots. y_of_r(radius) gives the pressing; hole(k) draws one slot in (angle, radius)."""
    def pos(u, v):
        return Vector((v * math.cos(u), side * y_of_r(v), v * math.sin(u) * -side))
    S = Surf(pos)
    out = []
    for k in range(holes):
        a0, a1 = 2 * math.pi * k / holes, 2 * math.pi * (k + 1) / holes
        mid = (r0 + r1) / 2
        n = max(6, int((a1 - a0) * r1 / step))
        ring = [(a0 + (a1 - a0) * i / n, r0) for i in range(n + 1)] + [(a1 - (a1 - a0) * i / n, r1) for i in range(n + 1)]
        cut = hole((a0 + a1) / 2)
        out.append(panel(p, S, ring, mat, [cut] if cut else [], (step / mid, step), 0.0, 0.005, 0.0015))
    return place(out, at)
