"""Gate containment towers: the rift itself, always its own mesh so that the game can move, hide or replace it.

Told by shape first: a torn, folded membrane in nested layers with a branching filament inside it, and clusters of broken black glass growing
out of the tear. Then by its two reserved colours: teal in the fold, violet only on short broken lengths of a fractured edge.
Every shell here carries a vertex colour, "gate_glow": R is emission (0 to 1), G is depth into the fold (0 front, 1 back), B is a flicker
phase. The plain slots still read without it, because the folds and facets are real geometry that daylight shades.
All sizes are estimated. Pivot: foot of the tear, centred; the leaks: wall plane, foot of the seam."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from kit_gatetower_lib import frame
from kit_tower_lib import finish_raw
from kit_gatetower_lib import piece

DEEP, MEM, VEIN, CORE, EDGE = ("gatetower_rift_deep", "gatetower_rift_membrane", "gatetower_rift_vein", "gatetower_rift_core", "gatetower_rift_edge")
GLASS, BREAK = "gatetower_rift_shard", "gatetower_rift_fracture"
TAU = math.tau


def n1(*q):
    """Noise at a point given by one to three numbers, about -1 to 1."""
    return noise.noise(Vector((*q, *(0.37,) * (3 - len(q)))))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def stain(ob, fn):
    """Writes gate_glow on a shell. fn(point) -> (emission, depth, phase)."""
    me = ob.data
    a = me.color_attributes.new("gate_glow", "BYTE_COLOR", "CORNER")
    seen = {}
    for lo in me.loops:
        i = lo.vertex_index
        if i not in seen:
            e, d, f = fn(me.vertices[i].co)
            seen[i] = (max(0.0, min(1.0, e)), max(0.0, min(1.0, d)), max(0.0, min(1.0, f)), 1.0)
        a.data[lo.index].color = seen[i]
    me.color_attributes.active_color = a
    return ob


# ------------------------------------------------------------ broken glass
def hull(rng, L, w, t):
    """An irregular splinter growing along +Z from the origin: a hull of uneven rings, so that its facets are flat and all different."""
    bm = bmesh.new()
    wide = rng.uniform(0.18, 0.42)
    lean = (rng.uniform(-0.10, 0.10) * L, rng.uniform(-0.10, 0.10) * L)
    spin = rng.uniform(0, TAU)
    for s, r in ((-0.06, 0.55), (wide * 0.5, 0.86), (wide, 1.0), ((wide + 1) / 2, rng.uniform(0.55, 0.80)), (rng.uniform(0.86, 0.94), rng.uniform(0.16, 0.34))):
        k = rng.randint(3, 5)
        for i in range(k):
            a = spin + TAU * (i + rng.uniform(-0.28, 0.28)) / k
            q = r * rng.uniform(0.80, 1.12)
            bm.verts.new((w / 2 * q * math.cos(a) + lean[0] * s, t / 2 * q * math.sin(a) + lean[1] * s, L * (s + rng.uniform(-0.05, 0.05))))
    bm.verts.new((lean[0] + rng.uniform(-0.1, 0.1) * w, lean[1], L))
    got = bmesh.ops.convex_hull(bm, input=list(bm.verts))
    bmesh.ops.delete(bm, geom=[g for g in {*got["geom_interior"], *got["geom_unused"]} if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(7), verts=list(bm.verts), edges=list(bm.edges))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def slivers(rng, bm, scale, chance, skip=()):
    """Short tapered lights on some sharp edges: (rings, ...) each ring is inner, left lip, ridge, right lip."""
    out = []
    for e in bm.edges:
        if len(e.link_faces) != 2 or rng.random() > chance or e.calc_length() < 0.10 * scale:
            continue
        fa, fb = e.link_faces
        if fa.normal.angle(fb.normal, 0) < math.radians(38):
            continue
        a, b = (v.co.copy() for v in e.verts)
        d = (b - a).normalized()
        sides = []
        for f in (fa, fb):
            q = f.normal.cross(d)
            sides.append((q if q.dot(f.calc_center_median() - a) > 0 else -q, f.normal.copy()))
        nm = (sides[0][1] + sides[1][1]).normalized()
        s0 = rng.uniform(0.02, 0.55)
        s1 = min(0.98, s0 + rng.uniform(0.14, 0.42))
        mid = a.lerp(b, (s0 + s1) / 2)
        if any((mid - c).length < r * 1.05 for c, r in skip):
            continue
        wmax, sd = min(0.030, rng.uniform(0.006, 0.020) * scale), rng.uniform(0, 90)
        share = rng.choice(((1.0, 0.25), (0.3, 1.0), (0.8, 0.6)))
        rings = []
        for i in range(8):
            u = i / 7
            q = a.lerp(b, s0 + (s1 - s0) * u)
            w = wmax * (math.sin(math.pi * u) ** 0.8) * (0.55 + 0.75 * abs(n1(u * 5 + sd))) + 0.0004
            rings.append((q - nm * (w * 0.8 + 0.001), q + sides[0][0] * w * share[0] + sides[0][1] * 0.0015, q + nm * 0.0015, q + sides[1][0] * w * share[1] + sides[1][1] * 0.0015))
        out.append(rings)
    return out


def scoop(rng, bm, L, w, t, count):
    """Conchoidal breaks: bites with shallow ripples, taken out of the edges. Marks the bitten faces with index 1."""
    step = max(0.035, min(L / 26, w / 6))
    for _ in range(5):
        far = [e for e in bm.edges if e.calc_length() > step * 1.5]
        if not far or len(bm.verts) > 3500:
            break
        bmesh.ops.subdivide_edges(bm, edges=far, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bites, verts = [], list(bm.verts)
    for _ in range(count):
        v = rng.choice(verts)
        if v.co.z < L * 0.08:
            continue
        r = rng.uniform(0.35, 0.95) * w
        out = Vector((v.co.x, v.co.y, 0)).normalized()
        c = v.co + (out + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.4, 0.6)))).normalized() * r * rng.uniform(0.70, 0.88)
        eye = c + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * r
        hit = set()
        for q in verts:
            d = q.co - c
            if d.length < r:
                rip = 0.018 * r * math.sin((q.co - eye).length / (0.085 * r))
                q.co = c + d.normalized() * (r + rip)
                hit.add(q)
        for f in bm.faces:
            if all(q in hit for q in f.verts):
                f.material_index = 1
        bites.append((c, r))
    return bites


class Glass:
    """Collects splinters, then writes them as one shell of glass and one of lights."""

    def __init__(self, p):
        self.p, self.bm, self.lights = p, bmesh.new(), []
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.glow = self.bm.loops.layers.color.new("gate_glow")

    def take(self, bm, m, L, heat, lights):
        off = self.p.rng.random() * 3
        bm.transform(m)
        vs = {v: self.bm.verts.new(v.co) for v in bm.verts}
        for f in bm.faces:
            try:
                g = self.bm.faces.new([vs[v] for v in f.verts])
            except ValueError:
                continue
            g.material_index = f.material_index
            axis = max(range(3), key=lambda i: abs(f.normal[i]))
            i, j = [k for k in range(3) if k != axis]
            for loop, v in zip(g.loops, f.verts):
                loop[self.uv].uv = (v.co[i] + off, v.co[j] + off)
                root = max(0.0, 1 - (v.co - m.translation).length / (0.55 * L))
                loop[self.glow] = (heat * root ** 2, 0.2, off / 3, 1)
        bm.free()
        self.lights += [[[m @ q for q in ring] for ring in one] for one in lights]

    def splinter(self, at, axis, L, w, t, chance=0.16, bites=0, heat=0.35, snap=False):
        rng = self.p.rng
        bm = hull(rng, L, w, t)
        m = frame(at, axis, (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 1))) @ Matrix.Rotation(rng.uniform(0, TAU), 4, "Z")
        if snap:  # the tip has broken off and hangs a hand's breadth away
            co, no = Vector((0, 0, L * rng.uniform(0.55, 0.75))), Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 1)).normalized()
            tip = bm.copy()
            for half, inner in ((bm, False), (tip, True)):
                bmesh.ops.bisect_plane(half, geom=[*half.verts, *half.edges, *half.faces], plane_co=co, plane_no=no, clear_outer=not inner, clear_inner=inner)
                cap = bmesh.ops.holes_fill(half, edges=[e for e in half.edges if len(e.link_faces) == 1])
                for f in cap["faces"]:
                    f.material_index = 1
                bmesh.ops.recalc_face_normals(half, faces=half.faces)
            shift = Matrix.Translation((rng.uniform(-0.05, 0.05) * L, rng.uniform(-0.05, 0.05) * L, L * rng.uniform(0.04, 0.09))) @ Matrix.Translation(co) @ Matrix.Rotation(rng.uniform(-0.25, 0.25), 4, Vector((rng.random(), rng.random(), 0.2))) @ Matrix.Translation(-co)
            tip.normal_update()
            self.take(tip, m @ shift, L, 0.0, slivers(rng, tip, L * 0.4, chance * 1.6))
        bm.normal_update()
        lights = [] if not chance else slivers(rng, bm, L * 0.45, chance)
        if bites:
            cut = scoop(rng, bm, L, w, t, bites)
            lights = [r for r in lights if not any((r[3][2] - c).length < s * 1.1 for c, s in cut)]
            bm.normal_update()
        self.take(bm, m, L, heat, lights)

    def cluster(self, at, axis, size, fits=None):
        """One long splinter, a few middling ones and many chips, all leaning their own way from one root."""
        rng = self.p.rng
        at, axis = Vector(at), Vector(axis).normalized()
        side = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))).normalized()
        up = axis.cross(side)
        todo = [(1.0, 0.0)] + [(rng.uniform(0.34, 0.70), rng.uniform(0.25, 0.75)) for _ in range(rng.randint(2, 4))] + [(rng.uniform(0.12, 0.30), rng.uniform(0.2, 1.25)) for _ in range(rng.randint(5, 10))]
        for f, spread in todo:
            a = rng.uniform(0, TAU)
            off = side * math.cos(a) + up * math.sin(a)
            d = (axis + off * spread).normalized()
            root = at + off * size * 0.16 * min(1.0, spread * 1.6)
            L = size * f
            for _ in range(8):
                if fits is None or fits(root + d * L):
                    break
                L *= 0.80
            w = L * (rng.uniform(0.17, 0.33) if f > 0.3 else rng.uniform(0.26, 0.55))
            t = w * rng.uniform(0.35, 0.85)
            self.splinter(root, d, L, w, t, 0.17 if L > 0.5 else 0.06, 4 if L > 1.6 else 2 if L > 0.8 else 0, snap=L > 0.9 and rng.random() < 0.3)

    def crumbs(self, places, lo, hi):
        """Loose fragments hanging in the pull, none of them lit."""
        rng = self.p.rng
        for at in places:
            L = lo + (hi - lo) * rng.random() ** 3
            self.splinter(at, (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)), L, L * rng.uniform(0.3, 0.8), L * rng.uniform(0.2, 0.5), 0, heat=0)

    def done(self):
        finish_raw(self.p, self.bm, [GLASS, BREAK], 14).data.color_attributes.active_color_index = 0
        ribbons(self.p, EDGE, self.lights, taper=True, phase=self.p.rng.random())


def ribbons(p, mat, items, taper=False, phase=0.0, heat=1.0):
    """Closed strips and filaments through rings of equal size, pointed at both ends when 'taper'."""
    if not items:
        return
    bm = bmesh.new()
    uv, glow = bm.loops.layers.uv.new("UVMap"), bm.loops.layers.color.new("gate_glow")
    for rings in items:
        n, m = len(rings[0]), len(rings)
        vs = [[bm.verts.new(q) for q in r] for r in rings]

        def shade(face, js):
            for loop, j in zip(face.loops, js):
                u = j / max(1, m - 1)
                loop[uv].uv = (0.1 * u, u)
                loop[glow] = (heat * (math.sin(math.pi * u) ** 0.6 if taper else 1.0 - 0.7 * u), 0, phase, 1)
        for j in range(m - 1):
            for i in range(n):
                k = (i + 1) % n
                shade(bm.faces.new((vs[j][i], vs[j][k], vs[j + 1][k], vs[j + 1][i])), (j, j, j + 1, j + 1))
        shade(bm.faces.new(vs[0][::-1]), (0,) * n)
        shade(bm.faces.new(vs[-1]), (m - 1,) * n)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish_raw(p, bm, [mat], 60).data.color_attributes.active_color_index = 0


# ------------------------------------------------------------ filaments
def strand(pts, radii, n=6):
    """Rings along a wandering line, slightly flattened and turning, so the section is never the same twice."""
    rows = []
    for i, q in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]
        m = frame((0, 0, 0), d if d.length > 1e-6 else (0, 0, 1), (0.3, 1, 0.2))
        r, tw = max(0.0006, radii[i]), i * 0.35
        rows.append([q + m @ Vector((r * math.cos(TAU * k / n + tw) * 1.25, r * math.sin(TAU * k / n + tw) * 0.75, 0)) for k in range(n)])
    return rows


def branch(rng, at, d, L, r, depth, fine=0.07):
    """A forking discharge: it wanders, thins, and throws off thinner ones."""
    k = max(4, int(L / fine))
    pts, radii, out, q, d = [], [], [], Vector(at), Vector(d).normalized()
    for i in range(k + 1):
        u = i / k
        pts.append(q.copy())
        radii.append(r * (1 - u) ** 0.8 * (0.6 + 0.6 * rng.random()))
        kink = 0.55 if rng.random() < 0.18 else 0.16
        d = (d + Vector((rng.gauss(0, kink), rng.gauss(0, kink), rng.gauss(0, kink)))).normalized()
        q = q + d * L / k
        if depth and 0 < i < k and rng.random() < 0.14:
            out += branch(rng, q, d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 0.9))), L * rng.uniform(0.25, 0.55), radii[-1] * 0.6, depth - 1, fine)
    return [strand(pts, radii, 5)] + out


def trunk(p, H, centre, reach, big, forks):
    """One heavy strand that wanders, two thin ones that join it for a while, fade and come back elsewhere, and forks thrown off sideways."""
    rng, sd, main, off = p.rng, p.rng.random() * 50, [], []
    k = int(H * 9)
    for s in range(3):
        pts, radii = [], []
        for i in range(k + 1):
            t = i / k
            z = t * H
            a = TAU * s / 3 + 7.0 * n1(z * 0.075, s * 9, sd) + 1.6 * n1(z * 0.31, s * 5, sd)
            r = reach(t) * (0.35 + 0.75 * abs(n1(z * 0.21, s * 3, sd))) * min(1, t / 0.05, (1 - t) / 0.05)
            jag = Vector((n1(z * 2.3, s, sd), n1(z * 2.3, s + 20, sd), 0)) * 0.10 * big
            pts.append(centre(t) + Vector((r * math.cos(a), r * 0.6 * math.sin(a), 0)) + jag)
            there = 1.0 if s == 0 else min(1.0, max(0.0, 0.30 + 2.6 * n1(z * 0.16, s * 13, sd + 7)))
            radii.append(there * big * (0.010 + 0.050 * abs(n1(z * 0.9, s * 7, sd)) ** 1.3 * (1.7 if s == 0 else 0.7)) * min(1, t / 0.03, (1 - t) / 0.03))
        main.append(strand(pts, radii, 6))
        for _ in range(forks):
            i = rng.randrange(int(k * 0.04), int(k * 0.95))
            d = pts[i] - centre(i / k)
            off += branch(rng, pts[i], Vector((d.x + rng.uniform(-0.3, 0.3), d.y * 0.5 - 0.15, rng.uniform(-0.5, 0.8))), rng.uniform(0.5, 2.0) * big, radii[i] * 0.8 + 0.004, 2, 0.08 * big)
    ribbons(p, CORE, main, phase=0.2)
    ribbons(p, CORE, off, phase=0.7, heat=0.85)


# ------------------------------------------------------------ the membrane
def cloth(p, mat, fn, nu, nv, size, thick):
    """fn(u, v) -> (point, glow). A folded skin with its vertex colour."""
    got = {}

    def at(u, v):
        q, g = fn(u, v)
        got[tuple(round(c, 3) for c in q)] = g
        return q
    ob = p.sheet(at, nu, nv, mat, size, thickness=thick, smooth=70)
    keys = list(got)
    from mathutils.kdtree import KDTree
    tree = KDTree(len(keys))
    for i, k in enumerate(keys):
        tree.insert(k, i)
    tree.balance()
    return stain(ob, lambda q: got[keys[tree.find(q)[1]]])


def membrane(p, H, centre, half, big):
    """Three nested skins: a dark one behind, a middle one with a long tear, and in front two ragged curtains hanging from the sides."""
    sd = p.rng.random() * 40
    nv = int(H * (5.5 if H < 40 else 3.2))

    def gap(t, layer):  # half width of the tear in this layer, as a share of the opening
        z = t * H
        return 0.10 * layer + (0.12 + 0.20 * layer) * abs(n1(z * 0.23, layer * 9, sd)) + 0.07 * abs(n1(z * 1.4, layer, sd)) + 0.05 * abs(n1(z * 4.1, layer, sd))

    def fold(x, z, layer, deep):
        """Pleats that run up the tear, merge and split. Returns sideways and depth shifts, and how near a crest the point is."""
        a = x * (3.4 + 0.6 * layer) / big ** 0.6 + z * (0.22 - 0.17 * layer) + 2.6 * n1(x * 0.35, z * 0.20, sd + layer * 7) + 0.8 * n1(x * 0.9, z * 0.62, sd)
        s = math.sin(a * 2)
        h = deep * (0.25 + 1.5 * abs(n1(x * 0.4, z * 0.26, sd + 3 * layer)))
        return -0.42 * h * math.sin(a * 4 + 0.6), h * s + 0.08 * n1(x * 2.6, z * 1.1, sd) + 0.035 * n1(x * 7, z * 3.1, sd), 0.5 - 0.5 * s

    def back(u, v):
        c, w = centre(v), half(v, 1 if u > 0.5 else -1, 0)
        x = (2 * u - 1) * w
        fx, fy, crest = fold(x, v * H, 0, 0.42 * big ** 0.6)
        return (c.x + x + fx, c.y + 0.85 + fy, v * H), (0.10 + 0.20 * crest * (1 - abs(2 * u - 1)), 1.0, 0.3)
    cloth(p, DEEP, back, 54, nv, (3, H), 0.02)
    lips = []
    for layer, dy, mat, nu in ((1, 0.18, MEM, 34), (2, -0.55, MEM, 26)):
        for side in (-1, 1):
            shift = 0.12 * n1(side * 3, layer, sd)

            def curtain(u, v, side=side, layer=layer, dy=dy):
                z = v * H
                c, w = centre(v), half(v, side, layer)
                g = min(0.92, gap(v, layer) + shift * side + (0.35 if n1(z * 0.10, side * 5, sd + layer) > 0.28 else 0))
                x = side * w * (g + (1 - g) * u ** 0.85)
                fx, fy, crest = fold(x, z, layer, (0.30 + 0.10 * layer) * big ** 0.6)
                curl = 0.30 * big ** 0.5 * math.exp(-u / 0.10) * (0.5 + n1(z * 0.7, side, sd + layer))
                near = math.exp(-u * w * (1 - g) / max(0.12, 0.42 * big - 0.29))
                vein = max(0.0, 1 - 7 * abs(n1(x * 2.1 / big ** 0.6, z * 0.55, sd + layer)))      # thin lit threads that run up the cloth
                glow = 0.92 * near * (0.65 + 0.5 * n1(z * 1.1, side, sd)) + 0.42 * vein * (0.4 + 0.6 * math.exp(-u * 2)) + 0.10 * crest ** 3 + 0.03
                return (c.x + x + fx * min(1, u * 5), c.y + dy + fy * (0.35 + 0.65 * min(1, u * 4)) - curl, z), (glow, 0.55 - 0.45 * (layer - 1), 0.5 + 0.5 * n1(z * 0.3, side, sd))
            cloth(p, mat, curtain, nu, nv, (1.5, H), 0.012)
            pts = [Vector(curtain(0.0, i / (nv * 2))[0]) + Vector((0, -0.012, 0)) for i in range(nv * 2 + 1)]
            run = []
            for i, q in enumerate(pts):  # the lip burns only here and there
                r = 0.026 * big ** 0.5 * max(0.0, n1(i / (nv * 2) * H * 0.55, side * 4, sd + layer * 5) - 0.02) ** 0.8
                if r > 0.001:
                    run.append((q, r))
                elif len(run) > 3:
                    lips.append(run)
                    run = []
                else:
                    run = []
            if len(run) > 3:
                lips.append(run)
    ribbons(p, VEIN, [strand([q for q, _ in r], [w * math.sin(math.pi * (i + 0.05) / len(r)) ** 0.5 for i, (_, w) in enumerate(r)], 5) for r in lips], taper=True, phase=0.4)


# ------------------------------------------------------------ whole rifts
def rift(p, H, width, big, wall, slot, clusters, path=lambda t: 0.0, forks=16, loose=60):
    """A torn fold H metres tall. width(t) is the opening at height t, path(t) moves it sideways; nothing may touch the shaft wall
    (radius wall(t) about path(t)) except in the open slot of half width slot(t), front and back."""
    sd = p.rng.random() * 60

    def centre(t):
        z = t * H
        return Vector((path(t) + 0.30 * big ** 0.5 * (math.sin(z * 0.23 + sd) + 0.5 * math.sin(z * 0.61 + sd * 2)), 0.28 * math.sin(z * 0.31), z))

    def half(t, side, layer):
        z = t * H
        w = 0.5 * width(t) * min(1.0, (max(0.0, t) / 0.10) ** 0.7, (max(0.0, 1 - t) / 0.16) ** 0.8)
        tear = abs(n1(z * 0.38, side * 5 + layer * 3, sd)) * 0.85 + abs(n1(z * 1.9, side * 7 + layer, sd)) * 0.30 + abs(n1(z * 6.1, side, sd)) * 0.10
        return max(0.02, w * (1.10 - layer * 0.08 - tear))

    def fits(q):
        t = max(0.0, min(1.0, q.z / H))
        x = q.x - path(t)
        return math.hypot(x, q.y) < wall(t) or (abs(x) < slot(t) and abs(q.y) < wall(t) + 1.5)
    membrane(p, H, centre, half, big)
    trunk(p, H, centre, lambda t: 0.20 * width(t), big, forks)
    g = Glass(p)
    rng = p.rng
    for i in range(clusters):
        t = 0.02 + 0.95 * (i + rng.random()) / clusters
        side = 1 if rng.random() < 0.5 else -1
        c = centre(t)
        # Sizes follow a steep power law: many small nests, a few great ones.
        size = big * (0.6 + 3.3 * rng.random() ** 1.9)
        at = c + Vector((side * half(t, side, 1) * rng.uniform(0.80, 1.02), rng.uniform(-0.75, 0.55), 0))
        g.cluster(at, (side * rng.uniform(0.15, 1.0), rng.uniform(-1.1, 0.35), rng.choice((-1, 1, 1)) * rng.uniform(0.2, 1.5)), size, fits)
    spots = []
    while len(spots) < loose:
        t = rng.uniform(0.04, 0.98)
        c = centre(t)
        q = c + Vector((rng.choice((-1, 1)) * half(t, 1, 0) * rng.uniform(0.4, 1.35), rng.uniform(-1.9, 1.0), 0))
        if fits(q):
            spots.append(q)
    g.crumbs(spots, 0.04, 0.42 * big)
    g.done()


@piece("kit.gatetower.rift_small")
def _(p):
    """For the 8-sided shaft of a rank F tower: 24 m tall."""
    rift(p, 24.0, lambda t: 3.7 - 0.8 * t, 1.0, lambda t: 4.0, lambda t: 1.35, 44)


@piece("kit.gatetower.rift_large")
def _(p):
    """For the stepped shaft of a rank D tower: 70 m tall, about 9 m wide low down, 4 m higher up. It bends to follow the shaft's set-back axis."""
    def path(t):
        return -1.99 * ease((t - 0.27) / 0.12) - 2.04 * ease((t - 0.66) / 0.12)
    rift(p, 70.0, lambda t: 9.0 if t < 0.28 else 9.0 - 4.4 * min(1.0, (t - 0.28) / 0.10) - 1.2 * max(0.0, t - 0.5), 1.5,
         lambda t: 9.0 if t < 0.29 else 6.4 if t < 0.68 else 3.9, lambda t: 4.8 if t < 0.29 else 1.35, 76, path, 22, 110)


# ------------------------------------------------------------ what a sealed Gate still does
LEAK_H = 12.0


def seam(z, kind):
    """Sideways position of the torn seam and its half opening at height z (0 to 12 m). The burst plates and the leak share it."""
    sd = 3.3 + 17 * kind
    e = ease((z - 1.0) / 3.2) * ease((LEAK_H - 0.9 - z) / 3.6)
    return 0.42 * n1(z * 0.30, sd) + 0.10 * n1(z * 1.7, sd), e * (0.17 + 0.42 * abs(n1(z * 0.42, sd + 9)) + 0.16 * math.exp(-((z - 5.2 - kind) / 1.7) ** 2)), e


def leak(p, kind):
    """Glass, membrane and filament forcing a way out through one torn seam. It sits behind and through panel_seal_burst of the same kind."""
    for dy, s0, s1, mat in ((0.16, -1.0, 1.0, DEEP), (0.02, -1.0, -0.18, MEM), (-0.03, 1.0, 0.10, MEM)):   # a dark skin behind, two torn ones in front
        def lip(u, v, dy=dy, s0=s0, s1=s1):
            z = LEAK_H * v
            x, g, e = seam(z, kind)
            free = 0.0 if s1 == 1.0 else u        # 1 at the torn edge
            s = s0 + (s1 + 0.55 * n1(z * 0.55, s0 * 5, kind) + 0.25 * n1(z * 2.1, s0, kind) - s0) * u if s1 != 1.0 else 2 * u - 1
            a = s * 5.2 + 2.0 * n1(z * 0.6, s0 * 3, kind) + 0.7 * n1(z * 1.7, s, kind)
            y = dy - 0.50 * e * (1 - min(1.0, s * s)) + (0.05 + 0.13 * e) * math.sin(a * 2) - 0.16 * e * free ** 3
            vein = max(0.0, 1 - 7 * abs(n1(s * 1.9, z * 0.6, s0 * 4 + kind)))
            glow = 0.10 if s1 == 1.0 else 0.03 + 0.85 * free ** 6 * (0.5 + 0.7 * abs(n1(z * 1.3, s0 * 2, kind))) + 0.45 * vein * (1 - min(1.0, s * s))
            return (x + s * (g * 0.95 + 0.012) + 0.05 * math.sin(a * 4) * e, y, z), (glow, 0.4, 0.5)
        cloth(p, mat, lip, 18, 130, (1.0, LEAK_H), 0.010)
    lines, rng = [], p.rng
    for _ in range(9):
        z = rng.uniform(2.2, 9.6)
        x, g, e = seam(z, kind)
        lines += branch(rng, (x + rng.uniform(-0.5, 0.5) * g, -0.10 - 0.3 * e, z), (rng.uniform(-0.5, 0.5), -0.35, rng.choice((-1, 1))), rng.uniform(0.7, 1.9), 0.018, 2, 0.06)
    ribbons(p, CORE, lines, phase=0.6)
    gl = Glass(p)
    for i in range(11):
        z = 1.9 + 8.2 * (i + rng.random()) / 11
        x, g, e = seam(z, kind)
        s = rng.choice((-1, 1))
        gl.cluster((x + s * g * 0.55, 0.22, z), (s * rng.uniform(0.05, 0.75), -1, rng.uniform(-0.5, 0.9)), 0.35 + (0.5 + 2.3 * rng.random() ** 1.8) * e, lambda q: q.y > -2.1)
    gl.crumbs([(rng.uniform(-1.1, 1.1), rng.uniform(-1.6, -0.5), rng.uniform(2, 10.5)) for _ in range(16)], 0.03, 0.22)
    gl.done()


@piece("kit.gatetower.rift_leak")
def _(p):
    leak(p, 0)


@piece("kit.gatetower.rift_leak_b")
def _(p):
    leak(p, 1)
