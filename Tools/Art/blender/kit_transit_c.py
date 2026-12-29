"""Tram track: grooved rails set in stone setts or in asphalt, curves and a turnout. Shelter and wires: kit_transit_d.py.

SOURCED
  * Gauge 1,435 mm, 550 V overhead, cobbled beds being replaced by concrete: https://en.wikipedia.org/wiki/Trams_in_Kolkata
  * Street tram curves of 25 m radius and standard turnouts of 25-30 m on a grooved-rail system: Manchester figures in
    https://orr.gov.uk/media/18519/download (seen as a search summary)
  * Grooved rail has a running head and a guard lip about 113 mm wide together: https://rails.arcelormittal.com/types-rails/tram-rails
ESTIMATED
  * Head 58, groove 38, lip 17 mm; groove 40 mm deep; paved strip 2.70 m wide; setts 100-110 x 160-230 mm; radii 15 and 40 m; and the switch casting.

HOW THE PIECES JOIN. The pivot is the centre line at one end, at road level; the track leaves toward +X. A curve bends to the left; turn it
round (start from its other end) for a right-hand bend. end_cm gives the pose for the next piece as (x, y, yaw degrees). Rail heads and
paving are level with z = 0 and the bed reaches 0.16 m down, so the road must be open under the strip (cut_cm wide)."""
import math

import bmesh
import bpy
from mathutils import Vector, noise

from kit_vehicle_lib import loft, raw
from pwkit import piece, slot

G = 0.7175
HEAD, GROOVE, LIP = 0.058, 0.038, 0.017
OUT, INN = G + HEAD, G - GROOVE - LIP      # a rail covers |y| from INN to OUT
HALF, BED = 1.35, -0.16
SETTS = ("transit_sett_a", "transit_sett_b", "transit_sett_c")


# ------------------------------------------------------------ a path: a straight or an arc, addressed by (s, y)
class Line:
    def __init__(self, length, radius=None):
        self.length, self.radius = length, radius

    def at(self, s, y, z=0.0):
        if self.radius is None:
            return Vector((s, y, z))
        a = s / self.radius
        r = self.radius - y
        return Vector((r * math.sin(a), self.radius - r * math.cos(a), z))

    def yaw(self, s):
        return 0.0 if self.radius is None else s / self.radius

    def local(self, x, y):
        if self.radius is None:
            return x, y
        dx, dy = x, self.radius - y
        return math.atan2(dx, dy) * self.radius, self.radius - math.hypot(dx, dy)

    def stations(self, step=0.25):
        n = max(1, math.ceil(self.length / step)) if self.radius else 1
        return [self.length * k / n for k in range(n + 1)]


def end_pose(line):
    q = line.at(line.length, 0)
    return [round(q.x * 100, 2), round(q.y * 100, 2), round(math.degrees(line.yaw(line.length)), 3)]


def ribbon3(p, line, ys, mat, smooth=30, stations=None):
    """Carries an open cross-section [(y, z), ...] along the path; the section runs from +y to -y for upward faces."""
    st = stations or line.stations()
    V = [line.at(s, y, z) for s in st for y, z in ys]
    m = len(ys)
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(st) - 1) for j in range(m - 1)]
    return raw(p, V, [f[::-1] for f in F], mat, smooth=smooth)


def rails(p, line):
    for s in (-1, 1):
        # Mirrored by hand so that the section always runs from +y to -y.
        def lay(sec, mat, smooth=30):
            q = [(s * y, z) for y, z in sec]
            ribbon3(p, line, q if q[0][0] > q[-1][0] else q[::-1], mat, smooth)
        lay([(OUT, BED + 0.02), (OUT, -0.006), (OUT - 0.005, -0.001)], "transit_rail_rust")
        lay([(OUT - 0.005, -0.001), (OUT - 0.016, 0.0), (G + 0.010, 0.0), (G + 0.004, -0.002), (G, -0.009), (G - 0.001, -0.014)], "transit_rail_polished", 60)
        lay([(G - 0.001, -0.014), (G - 0.003, -0.034), (G - 0.008, -0.040)], "transit_rail_rust")
        lay([(G - 0.008, -0.040), (G - GROOVE / 2, -0.037), (G - GROOVE + 0.007, -0.040)], "transit_groove_dirt")
        lay([(G - GROOVE + 0.007, -0.040), (G - GROOVE + 0.001, -0.032), (G - GROOVE, -0.006), (G - GROOVE - 0.003, -0.003), (INN + 0.003, -0.003), (INN, -0.006), (INN, BED + 0.02)], "transit_rail_rust")


def surface_height(x, y, amount, seed=0.0):
    q = Vector((x * 1.7 + seed, y * 1.7, 3.3))
    return (noise.noise(q) + 0.5 * noise.noise(q * 3.3) + 0.25 * noise.noise(q * 9.0)) * amount


def paving(p, line, mat, seed):
    """Asphalt or concrete in three strips: a rough lip along each rail, tyre polish hollows and settled patches."""
    for y0, y1 in ((-HALF, -OUT - 0.004), (-INN + 0.004, INN - 0.004), (OUT + 0.004, HALF)):
        nx, ny = max(8, round(line.length / 0.022)), max(6, round((y1 - y0) / 0.022))
        V, F = [], []
        for i in range(nx + 1):
            s = line.length * i / nx
            fade = min(1.0, 4 * i / nx, 4 * (nx - i) / nx) ** 0.7  # neighbours meet on one common profile
            for j in range(ny + 1):
                y = y1 + (y0 - y1) * j / ny
                w = line.at(s, y)
                edge = min((abs(y) - OUT) if abs(y) > OUT else 9, (INN - abs(y)) if abs(y) < INN else 9)
                z = -0.004 - 0.004 * math.exp(-((abs(y) - 1.02) / 0.10) ** 2) + fade * surface_height(w.x + seed, w.y, 0.0042)
                chew = max(0.0, noise.noise(Vector((w.x * 5.1 + seed, w.y * 5.1, 7.7))) + 0.10)
                z -= math.exp(-(max(0, edge) / 0.030) ** 2) * (0.003 + 0.030 * chew * fade)
                V.append(line.at(s, y, min(z, -0.0005)))
        m = ny + 1
        for i in range(nx):
            F += [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for j in range(ny)]
        raw(p, V, [f[::-1] for f in F], mat, smooth=50)
    skirts(p, line, mat)


def skirts(p, line, mat):
    for y, d in ((HALF, 1), (-HALF, -1)):
        sec = [(y, BED), (y, -0.012)] if d > 0 else [(y, -0.012), (y, BED)]
        ribbon3(p, line, sec if d > 0 else sec, mat)
    ribbon3(p, line, [(OUT, BED + 0.02), (-OUT, BED + 0.02)], "transit_groove_dirt")


def sett_mesh(p, polys):
    """Dressed stones from flat outlines [(points, slot, tilt)], each with a worn crown and its own grain offset."""
    by = {}
    for pts, mat, z, tilt in polys:
        by.setdefault(mat, []).append((pts, z, tilt))
    for mat, items in by.items():
        bm = bmesh.new()
        layer = bm.loops.layers.uv.new("UVMap")
        for pts, z, tilt in items:
            n = len(pts)
            mid = Vector((sum(q[0] for q in pts) / n, sum(q[1] for q in pts) / n))
            off = (p.rng.random() * 5, p.rng.random() * 5)
            rings = []
            for k, (grow, h) in enumerate(((0.0, -0.075), (0.0, -0.016), (0.004, -0.0065), (0.012, -0.0015), (0.034, 0.0))):
                ring = []
                for a, b in pts:
                    v = Vector((a, b)) - mid
                    ln = v.length
                    v *= max(0.1, (ln - grow * 1.3) / ln)
                    q = mid + v
                    rough = noise.noise(Vector((q.x * 19, q.y * 19, k * 3.1))) * (0.0016 if k > 1 else 0.003)
                    ring.append(bm.verts.new((q.x + (rough if k < 3 else 0), q.y + (rough if k < 3 else 0), z + h + (v.x * tilt[0] + v.y * tilt[1]) + (rough if k > 2 else 0))))
                rings.append(ring)
            for A, B in zip(rings, rings[1:]):
                for j in range(n):
                    bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
            c = bm.verts.new((mid.x, mid.y, z + 0.0012 + p.rng.uniform(-0.0015, 0.0008)))
            for j in range(n):
                bm.faces.new((rings[-1][j], rings[-1][(j + 1) % n], c))
            bm.faces.ensure_lookup_table()
            for f in bm.faces[-(n * 5):]:
                for loop in f.loops:
                    co = loop.vert.co
                    loop[layer].uv = (co.x + off[0] + (co.z if abs(f.normal.z) < 0.5 else 0), co.y + off[1] + co.z)
        me = bpy.data.meshes.new(p.name)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(p.name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(slot(mat))
        p._shade(ob, 55)
        p.objects.append(ob)


def clip(pts, normal, c):
    """Keeps the part of a convex outline where dot(q, normal) >= c."""
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        da, db = a[0] * normal[0] + a[1] * normal[1] - c, b[0] * normal[0] + b[1] * normal[1] - c
        if da >= 0:
            out.append(a)
        if (da > 0) != (db > 0) and abs(da - db) > 1e-9:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def tidy(pts):
    """Merges near points and adds edge midpoints and blunt corners, so that a stone is never a perfect quad."""
    q = [a for i, a in enumerate(pts) if math.dist(a, pts[i - 1]) > 0.008]
    if len(q) < 3:
        return []
    out = []
    for i, b in enumerate(q):
        a, c = Vector(q[i - 1]), Vector(q[(i + 1) % len(q)])
        b = Vector(b)
        cut = min(0.013, 0.3 * (a - b).length, 0.3 * (c - b).length)
        out += [tuple(b + (a - b).normalized() * cut), tuple(b + (c - b).normalized() * cut), tuple((b + c) / 2)]
    return out


def area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def cobbles(p, line, strips, others=(), x_range=None, limit=None):
    """Courses across the track. strips are (y0, y1) lanes; others are further tracks whose rails cut the stones."""
    x0, x1 = x_range or (0.0, line.length)
    courses = 2 * max(1, round((x1 - x0) / 0.222))
    dx = (x1 - x0) / courses
    polys = []
    for lane, (y0, y1) in enumerate(strips):
        n = max(1, round((y1 - y0) / 0.185))
        for i in range(courses):
            s0, s1 = x0 + i * dx, x0 + (i + 1) * dx
            cutsy = [y0] + [y0 + (k + (0.5 if i % 2 else 0.0)) * (y1 - y0) / n for k in range(0 if i % 2 else 1, n)] + [y1]
            cutsy = [c + (p.rng.uniform(-0.014, 0.014) if 0 < k < len(cutsy) - 1 else 0) for k, c in enumerate(cutsy)]
            for a, b in zip(cutsy, cutsy[1:]):
                g = [p.rng.uniform(0.004, 0.0085) for _k in range(4)]
                quad = [(s0 + g[0], a + g[1]), (s1 - g[2], a + g[1]), (s1 - g[2], b - g[3]), (s0 + g[0], b - g[3])]
                q = [tuple(line.at(*c)[:2]) for c in quad]
                for other, lo_s, hi_s in others:
                    mid = (sum(c[0] for c in q) / len(q), sum(c[1] for c in q) / len(q)) if q else None
                    if not mid:
                        break
                    s, y = other.local(*mid)
                    if s < lo_s - 0.2 or s > hi_s + 0.2:
                        continue
                    t = other.yaw(s)
                    nrm = (-math.sin(t), math.cos(t))
                    base = other.at(s, 0)
                    c0 = base.x * nrm[0] + base.y * nrm[1]
                    for r0, r1 in ((-OUT, -INN), (INN, OUT)):
                        if y > (r0 + r1) / 2:
                            q = clip(q, nrm, c0 + r1 + 0.005)
                        else:
                            q = clip(q, (-nrm[0], -nrm[1]), -(c0 + r0 - 0.005))
                        if len(q) < 3:
                            break
                if limit:
                    for nrm, c0 in limit:
                        q = clip(q, nrm, c0) if len(q) > 2 else q
                q = tidy(q) if len(q) > 2 else []
                if q and area(q) > 0.0035:
                    polys.append((q, p.rng.choice(SETTS), -0.0035 - p.rng.random() ** 2 * 0.009, (p.rng.gauss(0, 0.018), p.rng.gauss(0, 0.018))))
    sett_mesh(p, polys)


LANES = [(-HALF, -OUT - 0.002), (-INN + 0.002, INN - 0.002), (OUT + 0.002, HALF)]


def joint_bed(p, line):
    """Sand and dirt between the stones, a little lower than their crowns."""
    for y0, y1 in LANES:
        n = max(4, round((y1 - y0) / 0.09))
        st = [line.length * k / 40 for k in range(41)]
        V = [line.at(s, y1 + (y0 - y1) * j / n, -0.017 + 0.003 * noise.noise(Vector((s * 6, j, y0)))) for s in st for j in range(n + 1)]
        m = n + 1
        F = [((i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1, i * m + j) for i in range(40) for j in range(n)]
        raw(p, V, F, "transit_sett_joint", smooth=60)


def track(p, line, kind, seed=0.0):
    rails(p, line)
    if kind == "cobble":
        cobbles(p, line, LANES)
        joint_bed(p, line)
        skirts(p, line, "transit_track_concrete")
    else:
        paving(p, line, "transit_track_asphalt", seed)


STRAIGHT = Line(2.0)
CURVES = {15: Line(15 * math.radians(7.5), 15.0), 25: Line(25 * math.radians(5.0), 25.0), 40: Line(40 * math.radians(3.0), 40.0)}


def register(kind):
    base = dict(pivot="centre line at one end, road level", cut_cm=270, gauge_cm=143.5)

    @piece(f"kit.transit.track_{kind}_straight", end_cm=end_pose(STRAIGHT), **base)
    def _(p):
        track(p, STRAIGHT, kind, 0.0)

    for r, line in CURVES.items():
        def make(p, line=line, r=r):
            track(p, line, kind, r * 1.3)
        piece(f"kit.transit.track_{kind}_curve_r{r}", end_cm=end_pose(line), radius_cm=r * 100, **base)(make)


register("cobble")
register("asphalt")


# ------------------------------------------------------------ a left-hand turnout, radius 25 m
SW_MAIN, SW_TURN = Line(10.0), Line(25 * math.radians(23.0), 25.0)


def solid(p, line, y0, y1, z0, z1, stations=None):
    """A closed bar along the path, returned as a loose object for a boolean."""
    st = stations or [(-0.05 + (line.length + 0.10) * k / 60) for k in range(61)]
    V, F = [], []
    for s in st:
        V += [line.at(s, y, z) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
    for i in range(len(st) - 1):
        a, b = 4 * i, 4 * i + 4
        F += [(a + j, b + j, b + (j + 1) % 4, a + (j + 1) % 4) for j in range(4)]
    F += [(0, 1, 2, 3), tuple(len(V) - 4 + j for j in (3, 2, 1, 0))]
    me = bpy.data.meshes.new("t")
    me.from_pydata(V, [], F)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def boolean(ob, op, others):
    for o in others:
        mod = ob.modifiers.new("b", "BOOLEAN")
        mod.operation, mod.object, mod.solver = op, o, "EXACT"
    bpy.context.view_layer.objects.active = ob
    for mod in list(ob.modifiers):
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    for o in others:
        bpy.data.objects.remove(o)
    return ob


def keep(p, ob, mat, bevel=0.0):
    """Hands a boolean result to the part, trimmed to the piece's own ends."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    end = SW_TURN.at(SW_TURN.length, 0)
    t = SW_TURN.yaw(SW_TURN.length)
    d = Vector((math.cos(t), math.sin(t), 0))
    for co, no in ((Vector((0, 0, 0)), Vector((-1, 0, 0))), (end, d)):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    bpy.data.objects.remove(ob)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    return p._add(bm, mat, bevel, 1, 30, "box", None, None, 0.0)


def switch(p, kind):
    # Both tracks' rails are one casting: a union of bars with the wheel grooves cut through, so the crossing is open to flanges.
    lines = (SW_MAIN, SW_TURN)
    bars = [solid(p, ln, *sorted((s * INN, s * OUT)), BED + 0.02, 0.0) for ln in lines for s in (-1, 1)]
    box = [solid(p, SW_MAIN, s * (G + 0.02) - 0.085, s * (G + 0.02) + 0.085, BED + 0.021, -0.0012, [0.25, 3.05]) for s in (-1, 1)]  # cast point boxes
    casting = boolean(bars[0], "UNION", bars[1:] + box)
    slots = [solid(p, ln, *sorted((s * (G - GROOVE), s * G)), -0.040, 0.05) for ln in lines for s in (-1, 1)]
    casting = boolean(casting, "DIFFERENCE", slots)
    keep(p, casting, "transit_rail_worn")
    V, F = [], []
    for ln in lines:  # the polished wheel track on every running head, and dirt in the groove floor
        for s in (-1, 1):
            other = SW_TURN if ln is SW_MAIN else SW_MAIN
            st = [ln.length * k / 160 for k in range(161)]
            for a, b in zip(st, st[1:]):
                q = ln.at((a + b) / 2, s * (G + 0.024))
                _so, y = other.local(q.x, q.y)
                if abs(abs(y) - G + GROOVE / 2) > 0.037 and (a > 3.02 or (ln is SW_MAIN) == (s < 0)):  # the stock rails run on, the others start at the hinge
                    ya, yb = sorted((s * (G + 0.008), s * (G + 0.040)), reverse=True)
                    k = len(V)
                    V += [ln.at(a, ya, 0.0012), ln.at(a, yb, 0.0012), ln.at(b, yb, 0.0012), ln.at(b, ya, 0.0012)]
                    F.append((k, k + 1, k + 2, k + 3))
    raw(p, V, F, "transit_rail_polished", smooth=60)
    # The two tongues: planed wedges that lie against the outer edge of each point box, hinged at x = 3 m.
    for s, ln in ((1, SW_MAIN), (-1, SW_TURN)):
        st = [0.45 + 2.5 * k / 20 for k in range(21)]
        w = lambda x: 0.004 + 0.020 * (x - 0.45) / 2.5
        yy = lambda x: ln.at(x, s * (G - 0.004)).y
        rows = [[(x, yy(x), -0.038), (x, yy(x) - s * w(x), -0.038), (x, yy(x) - s * w(x) * 0.8, -0.002), (x, yy(x) - s * 0.0008, -0.002)] for x in st]
        loft(p, rows, "transit_rail_polished", smooth=30)
        p.cylinder((3.02, s * (G - 0.014), -0.05), (3.02, s * (G - 0.014), -0.0005), 0.030, "iron_dark", sides=28)
        for x in (0.40, 1.2, 2.0, 2.8):
            for dy in (-0.058, 0.082):
                p.cylinder((x, s * G + dy, -0.02), (x, s * G + dy, 0.0010), 0.011, "iron_dark", sides=6, bevel=0.001)
    # Paving over the union of both strips.
    top = max(SW_TURN.at(SW_TURN.length, HALF).y, SW_MAIN.at(0, HALF).y)
    tracks = [(SW_MAIN, 0, 10.6), (SW_TURN, 0, SW_TURN.length + 0.6)]

    def inside(x, y):
        s, d = SW_TURN.local(x, y)
        return (abs(y) <= HALF and -1e-6 <= x <= SW_MAIN.length + 1e-6) or (abs(d) <= HALF and -1e-6 <= s <= SW_TURN.length + 1e-6)

    def rail_gap(x, y):
        out = 9.0
        for ln, lo, hi in tracks:
            s, d = ln.local(x, y)
            if lo - 0.1 < s < hi:
                out = min(out, max(INN - abs(d), abs(d) - OUT))
        if 0.28 < x < 3.02:
            out = min(out, *(abs(y - s * (G + 0.02)) - 0.085 for s in (-1, 1)))
        return out
    if kind == "cobble":
        # Stones that fall off the union of the two strips are dropped; a concrete edge beam closes the outline.
        first = len(p.objects)
        cobbles(p, SW_MAIN, [(-HALF, -OUT - 0.002), (-INN + 0.002, INN - 0.002), (OUT + 0.002, top)], [(SW_MAIN, 0, 10.6), (SW_TURN, 0, SW_TURN.length + 0.6)], (0.0, 10.66))
        for ob in p.objects[first:]:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            seen, drop = set(), []
            for v in bm.verts:
                if v in seen:
                    continue
                isle, stack = [], [v]
                seen.add(v)
                while stack:
                    q = stack.pop()
                    isle.append(q)
                    for e in q.link_edges:
                        o = e.other_vert(q)
                        if o not in seen:
                            seen.add(o)
                            stack.append(o)
                if any(not inside(q.co.x, q.co.y) or rail_gap(q.co.x, q.co.y) < 0.0005 for q in isle):
                    drop += isle
            bmesh.ops.delete(bm, geom=drop, context="VERTS")
            bm.to_mesh(ob.data)
            bm.free()
    grid(p, inside, rail_gap, top, kind)


def grid(p, inside, rail_gap, top, kind):
    """A paving sheet over both strips, open where the casting lies; under setts it is the mortar bed that shows at cut edges."""
    cell = 0.022 if kind != "cobble" else 0.03
    x1 = 10.70
    nx, ny = round(x1 / cell), round((top + HALF) / cell)
    low = -0.0145 if kind == "cobble" else -0.004
    V, index, F = [], {}, []

    def vert(i, j):
        k = (i, j)
        if k not in index:
            x, y = i * cell, -HALF + (top + HALF) * j / ny
            near = max(0.0, rail_gap(x, y))
            fade = min(1.0, x / 0.4, max(0.0, (10.0 - x) / 0.4) if y < HALF and x < 10 else 1.0)
            chew = max(0.0, noise.noise(Vector((x * 5.1, y * 5.1, 7.7))) + 0.10)
            z = low + fade * surface_height(x, y, 0.0042) - math.exp(-(near / 0.03) ** 2) * (0.003 + 0.026 * chew * fade)
            index[k] = len(V)
            V.append((x, y, min(z, -0.0005 if kind != "cobble" else -0.012)))
        return index[k]
    for i in range(nx):
        for j in range(ny):
            pts = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            xy = [(a * cell, -HALF + (top + HALF) * b / ny) for a, b in pts]
            if all(inside(*q) for q in xy) and max(rail_gap(*q) for q in xy) > -0.006:
                F.append(tuple(vert(*q) for q in pts))
    raw(p, V, F, "transit_track_concrete" if kind == "cobble" else "transit_track_asphalt", smooth=50)


for _kind in ("cobble", "asphalt"):
    def _make(p, kind=_kind):
        switch(p, kind)
    piece(f"kit.transit.track_{_kind}_switch_left_r25", pivot="centre line at the toe end, road level", cut_cm=270, gauge_cm=143.5, main_end_cm=end_pose(SW_MAIN), branch_end_cm=end_pose(SW_TURN))(_make)
