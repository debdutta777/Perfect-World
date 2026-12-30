"""North facade family, part E: the two broken and mended windows and the loose things people add (cloth, pots). Imported by
kit_northfacade.py, whose docstring lists sources and estimates. Everything here is estimated by eye.

Add-ons are separate so that a street does not repeat them: place none, one or two on a balcony. Their pivots:
  balcony_cloth_*   on the centre line of a rail, at its top; drop side to -Y. Fits balcony_plain_slab at (x, -0.955, 1.00).
  pots_*            floor, centred.        grille_pot   on the tray of window_modern_sliding at (x, -0.055, 0.051)."""
import math

from mathutils import Matrix, Vector, noise

import kit_northfacade_lib as nf
from kit_northfacade_b import bush
from kit_northfacade_lib import MOSSY, opening
from pwkit import piece, slot


# ------------------------------------------------------------ broken glass
def edge_point(c, a, box):
    """Where a ray from c at angle a leaves the box, and which side it leaves by."""
    x0, x1, z0, z1 = box
    dx, dz, best = math.cos(a), math.sin(a), None
    for side, (d, lo, hi, o) in enumerate(((dx, x0, x1, c[0]), (dz, z0, z1, c[1]))):
        if abs(d) > 1e-6:
            t = ((hi if d > 0 else lo) - o) / d
            if best is None or t < best[0]:
                best = (t, side * 2 + (d > 0))
    return (c[0] + dx * best[0], c[1] + dz * best[0]), best[1]


def broken_pane(p, box, y, hit, rays, gone=(), glass="glass_window"):
    """A pane hit at one point. rays: (degrees, how far the glass is lost along the ray, 0 to 1). Between two rays stands one shard, held in
    the rebate by its outer edge; the 1.2 mm gaps between them are the cracks. `gone` lists shards that fell out altogether."""
    x0, x1, z0, z1 = box
    corner = {(1, 3): (x1, z1), (3, 0): (x0, z1), (0, 2): (x0, z0), (2, 1): (x1, z0)}
    n = len(rays)
    for i in range(n):
        if i in gone:
            continue
        (a0, r0), (a1, r1) = rays[i], rays[(i + 1) % n]
        a1 = a1 + 360 if a1 <= a0 else a1
        gap = 0.0011
        (e0, s0), (e1, s1) = edge_point(hit, math.radians(a0), box), edge_point(hit, math.radians(a1), box)
        rim, side = [e0], s0
        while side != s1:                                     # walk round the frame corners between the two rays
            step = next(k for k in corner if k[0] == side)
            rim.append(corner[step])
            side = step[1]
        rim.append(e1)
        p0, p1 = [(hit[0] + (e[0] - hit[0]) * r, hit[1] + (e[1] - hit[1]) * r) for e, r in ((e0, r0), (e1, r1))]
        mid = []
        for t in (0.3, 0.62):                                 # the inner edge breaks in two or three flat facets, never in an even star
            q = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
            pull = p.rng.uniform(-0.10, 0.34) * (1 if t < 0.5 else 0.6)
            m = ((rim[0][0] + rim[-1][0]) / 2, (rim[0][1] + rim[-1][1]) / 2)
            mid.append((q[0] + (m[0] - q[0]) * pull, q[1] + (m[1] - q[1]) * pull))
        q = rim + [p1, *reversed(mid), p0]
        cx, cz = sum(u for u, _ in q) / len(q), sum(v for _, v in q) / len(q)
        q = [(u + (cx - u) * gap / max(0.004, math.dist((u, v), (cx, cz))) * 1.6, v + (cz - v) * gap / max(0.004, math.dist((u, v), (cx, cz))) * 1.6) for u, v in q]
        clean = [q[0]]
        for u in q[1:]:
            if math.dist(u, clean[-1]) > 0.0015:
                clean.append(u)
        ob = p.extrude(clean, 0.003, glass, at=0.0, bevel=0.0004, smooth=20)
        out = max(rim, key=lambda e: math.dist(e, hit))       # each shard sits a little crooked, pivoting where the frame holds it
        ob.data.transform(Matrix.Translation((0, y, 0)) @ nf.rot("X", p.rng.uniform(-1.6, 1.6), (out[0], 0, out[1])) @ nf.rot("Z", p.rng.uniform(-1.4, 1.4), (out[0], 0, out[1])))


def tape(p, a, b, y, w=0.024, mat="northfacade_tape"):
    """Old packing tape: torn ends, slightly slack, never quite straight."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    n, s = Vector((-d.y, d.x)), p.rng.random() * 30

    def f(u, v):
        end = 0.010 * noise.noise((v * 6, s + round(u), 0)) * (1 if u in (0.0, 1.0) else 0)
        q = a.lerp(b, u) + d * end + n * (w * (v - 0.5) * (1 + 0.10 * noise.noise((u * 5, s, 0))) + 0.004 * math.sin(u * 3 + s))
        return q.x, y - 0.0012 - 0.0022 * max(0.0, noise.noise((u * 7, v * 2, s))), q.y
    p.sheet(f, 18, 6, mat, ((b - a).length, w), thickness=0.0005)


def card(p, x0, x1, z0, z1, y, fold=0.45, stain=0.35, bent="right"):
    """A side of a packing case: two liners over real corrugation, one crease, one corner bent out and a tide mark from the rain."""
    w, h, s = x1 - x0, z1 - z0, p.rng.random() * 40

    def f(u, v, off=0.0):
        x, z = x0 + w * u, z0 + h * v
        crease = -0.016 * max(0.0, 1 - abs(v - fold - 0.02 * math.sin(u * 5)) / 0.14)
        k = u if bent == "right" else 1 - u
        curl = -0.070 * max(0.0, (k + v - 1.52) / 0.48) ** 1.6
        wave = -0.0035 * noise.noise((u * 3 + s, v * 3, 0)) - 0.0016 * math.sin(u * w / 0.016 * math.pi) * max(0.0, 1 - v / stain)       # wet card shows its flutes
        slump = 0.010 * max(0.0, 1 - v / stain) * noise.noise((u * 5, s, 1))
        return x + 0.004 * noise.noise((v * 9, s, 2)) * (u - 0.5) * 2, y + crease + curl + wave + off, z + slump + 0.006 * noise.noise((u * 14, s, 5)) * (v > 0.98) + 0.012 * (u - 0.5)
    rows, low = 36, 14                                        # the grid bends to the tide mark, so its edge is a line and not a stair

    def tide(u):
        return stain + 0.10 * noise.noise((u * 2.6 + s, 0, 0)) + 0.045 * noise.noise((u * 9 + s, 1, 0)) + 0.015 * noise.noise((u * 26 + s, 2, 0))

    def bend(u, v):
        k = low / rows
        return tide(u) * v / k if v <= k else tide(u) + (1 - tide(u)) * (v - k) / (1 - k)
    for off in (0.0, 0.0042):
        ob = p.sheet(lambda u, v, off=off: f(u, bend(u, v), off), 44, rows, "northfacade_board", (w, h), smooth=40)
        me = ob.data
        me.materials.append(slot("northfacade_board_damp"))
        for i, poly in enumerate(me.polygons):                # rows of 44 quads, from the bottom up
            poly.material_index = int(i // 44 < low)
        want = -1 if off == 0.0 else 1                         # the outer liner faces the street, the inner one the room
        if sum(q.normal.y * q.area for q in me.polygons) * want < 0:
            me.flip_normals()
    n = int(w / 0.0052)                                       # the flutes, seen at the cut top and side edges
    p.sheet(lambda u, v: Vector(f(u, 1.0 - 0.10 * v, 0.0021)) + Vector((0, 0.0017 * math.cos(u * n * math.pi), 0)), n * 3, 2, "northfacade_board", (w, 0.04), thickness=0.0004, smooth=70)


def casement(p, x0, x1, y, h, zs, mat):
    for a, b in ((x0, x0 + 0.05), (x1 - 0.05, x1)):
        p.box((a, y - 0.018, 0.054), (b, y + 0.018, h - 0.062), mat, bevel=0.003, grain="z")
    for z, t in zip(zs, (0.045, 0.014, 0.014, 0.035)):
        p.box((x0 + 0.049, y - 0.0165, max(0.054, z - t)), (x1 - 0.049, y + 0.0165, min(h - 0.062, z + t)), mat, bevel=0.003, grain="x")


def surround(p, mat):
    w, h = 1.20, 1.35
    path = opening(w, h)
    nf.reveal(p, path, MOSSY)
    nf.architrave(p, path, MOSSY, wear=0.005)
    nf.sill(p, w, mat=MOSSY, wear=0.007, broken=4)
    nf.hood(p, 1.46, h + 0.125, mat=MOSSY, k=0.8, broken=4)
    nf.frame_on(p, path, mat, foot=0.05)
    return w, h, nf.RECESS, w / 2 - 0.058


FACTS = dict(replaces="AddWindow, neglected house", opening=[120, 135, "rect"], recess_cm=18, hole_margin_cm=2)


@piece("kit.northfacade.window_broken_mended", **FACTS)
def _(p):
    """Still lived in: a leaf hangs from one hinge, lost blades, the middle pane broken and taped along its cracks, card over the lowest."""
    mat = "paint_weathered"
    w, h, y0, half = surround(p, mat)
    nf.leaf(p, -half, y0 - 0.004, 0.075, h - 0.066, half - 0.006, [("l", 1.0), ("l", 0.9)], mat, yaw=-4, lean=-2.4, missing={5, 6, 11, 21, 22, 23, 28})
    x0, x1, y = 0.004, half, y0 + 0.030
    zs = [0.054, 0.46, 0.86, h - 0.062]
    casement(p, x0, x1, y, h, zs, mat)
    box, hit = (x0 + 0.046, x1 - 0.046, 0.468, 0.852), (x0 + 0.335, 0.735)
    broken_pane(p, box, y, hit, [(12, 0.30), (58, 0.08), (131, 0.20), (172, 0.34), (199, 0.12), (228, 0.62), (262, 0.86), (296, 0.22), (331, 0.14)], gone=(5,))
    p.box((x0 + 0.046, y, 0.858), (x1 - 0.046, y + 0.003, h - 0.08), "glass_window", bevel=0.0)
    for a, r0, r1 in ((131, 0.30, 1.10), (172, 0.42, 1.07)):         # tape runs along three of the cracks
        e, _s = edge_point(hit, math.radians(a), box)
        q = [(hit[0] + (e[0] - hit[0]) * t, hit[1] + (e[1] - hit[1]) * t) for t in (r0, r1)]
        tape(p, q[0], q[1], y - 0.002 if r1 < 1.08 else y - 0.004)
    card(p, x0 + 0.030, x1 - 0.022, 0.072, 0.488, y - 0.026)
    for a, b in (((x0 + 0.006, 0.452), (x0 + 0.135, 0.476)), ((x0 + 0.010, 0.150), (x0 + 0.115, 0.128)), ((x1 - 0.13, 0.120), (x1 - 0.004, 0.150))):
        tape(p, a, b, y - 0.031, 0.040)
    # A strip of corrugated tin nailed over the head of the frame, one corner lifted; the galvanised wire that holds the leaf.
    p.sheet(lambda u, v: (-0.57 + 1.10 * u, y0 - 0.082 - 0.007 * math.sin(u * 1.10 / 0.076 * 2 * math.pi) - 0.05 * max(0, u - 0.7) * max(0, 0.6 - v) * 4, h - 0.30 + 0.265 * v - 0.03 * u + 0.012 * noise.noise((u * 9, 0, 3)) * (v < 0.1)), 110, 10, "northfacade_iron_rust", (1.1, 0.27), thickness=0.0012)
    for x in (-0.50, -0.12, 0.28, 0.48):
        nf.bolt(p, (x, y0 - 0.084, h - 0.085 - 0.02 * (x > 0)), 0.009, 0.004)
    p.tube([(-0.08, y0 - 0.030, 0.60), (-0.03, y0 - 0.048, 0.63), (0.02, y0 - 0.02, 0.615), (0.03, y0 + 0.004, 0.60), (0.00, y0 - 0.032, 0.585), (-0.06, y0 - 0.034, 0.590), (-0.07, y0 - 0.055, 0.55)], 0.0016, "steel_bare", sides=6)
    nf.room(p, w, h, curtain=("home_cotton_indigo", -0.52, 0.52, h - 0.14, 0.42), furnish=None)


@piece("kit.northfacade.window_broken_mended_b", **FACTS)
def _(p):
    """The other way round: the top left pane broken and stuffed with cloth, two boards nailed across the middle, a leaf lost on the right."""
    mat = "paint_weathered"
    w, h, y0, half = surround(p, mat)
    x0, x1, y = -half, -0.004, y0 + 0.030
    zs = [0.054, 0.44, 0.83, h - 0.062]
    casement(p, x0, x1, y, h, zs, mat)
    box, hit = (x0 + 0.046, x1 - 0.046, 0.838, h - 0.092), (x0 + 0.16, 1.03)
    broken_pane(p, box, y, hit, [(15, 0.36), (52, 0.74), (97, 0.20), (140, 0.66), (188, 0.24), (233, 0.58), (268, 0.14), (301, 0.40), (338, 0.72)], gone=(1, 4))
    box = (x0 + 0.046, x1 - 0.046, 0.448, 0.822)               # cracked across but still whole
    broken_pane(p, box, y, (x0 + 0.40, 0.52), [(24, 0.02), (101, 0.03), (152, 0.02), (171, 0.05), (246, 0.03), (330, 0.02)])
    p.box((x0 + 0.046, y, 0.092), (x1 - 0.046, y + 0.003, 0.432), "glass_window", bevel=0.0)
    s = 3.7                                                   # an old cloth pushed through the hole, its end hanging down outside

    def rag(u, v):
        wide = 0.045 + 0.060 * min(1.0, v / 0.5) - 0.012 * v
        pleat = 0.013 * math.sin(u * 4.3 * math.pi + s) * (0.4 + v) + 0.010 * noise.noise((u * 5 + s, v * 4, 0))
        x = hit[0] - 0.045 + wide * (u - 0.5) * 2 + 0.018 * noise.noise((v * 3, s, u))
        if v < 0.35:
            t = v / 0.35
            return x, y + 0.055 - 0.090 * t - pleat, hit[1] + 0.012 * math.sin(math.pi * t) + 0.030 * math.cos((u - 0.5) * math.pi) - 0.02
        t = (v - 0.35) / 0.65
        return x, y - 0.035 - 0.012 * math.sin(t * 2.6) - pleat, hit[1] - 0.02 + 0.030 * math.cos((u - 0.5) * math.pi) * (1 - t) - 0.235 * t - 0.02 * t * noise.noise((u * 3, s, 4))
    p.sheet(rag, 40, 34, "home_newsprint", (0.24, 0.40), thickness=0.0025)
    for z, r, m in ((0.50, 4.5, "wood_grey"), (0.685, -3.0, "planks_painted")):                                     # two boards, bent nails
        p.box((x0 - 0.02, y - 0.040, z), (x1 + 0.09, y - 0.019, z + 0.105), m, bevel=0.003, grain="x", rot=(0, r, 0))
        for x in (x0 + 0.02, x1 - 0.03):
            nf.bolt(p, (x, y - 0.040, z + 0.06 - math.tan(math.radians(r)) * (x - (x0 + x1 + 0.07) / 2)), 0.0045, 0.003)
    nf.leaf(p, half, y0 - 0.004, 0.066, h - 0.066, half - 0.006, [("l", 1.0), ("l", 0.9)], mat, yaw=27, hinge="right", missing={2, 8, 9, 10, 19, 27, 31})
    p.tube([(half - 0.02, y0 - 0.02, 0.60), (half - 0.10, y0 - 0.06, 0.55), (half - 0.22, y0 - 0.10, 0.60)], 0.0018, "home_coir", sides=6)
    nf.room(p, w, h, curtain=("home_cotton", 0.02, 0.50, h - 0.14, 0.05), furnish="shelf")


# ------------------------------------------------------------ loose things for balconies
def hang(p, w, out, back, mat, s, folds=3, thick=0.004, taper=0.0, quilted=0.0, at=0.0):
    """A cloth folded over a rail 5 cm wide: `out` hangs in front, `back` behind. quilted: depth of the seams of running stitch, 9 cm apart.
    Folds only ever swing away from the railing, so no bar comes through. Returns the surface, for sewing things on."""
    total = out + back + 0.05

    def f(u, v):
        d = v * total - back                                  # signed distance along the cloth from the rail
        side = max(-1.0, min(1.0, (d - 0.025) / 0.025))
        drop = max(0.0, abs(d - 0.025) - 0.025)
        fold = 0.015 * (1 + math.sin(u * folds * 2 * math.pi + s + drop * 2)) * min(1.0, drop / 0.15) + 0.020 * min(1.0, drop / 0.1) * (0.6 + noise.noise((u * 2.3 + s, drop * 3, side)))
        edge = 0.02 * noise.noise((u * 3 + s, side * 5, 0)) * min(1.0, drop / 0.2)
        x = at + w * (u - 0.5) * (1 - taper * drop) + 0.012 * noise.noise((drop * 5, s, u * 2))
        puff = quilted * (min(1.0, 2.2 * abs(math.sin(math.pi * (d + 0.03) / 0.09))) ** 0.6 - 1 + 0.5 * noise.noise((u * 9, d * 20, s))) if quilted else 0.0
        stand = 0.030 + 0.008 * min(1.0, drop / 0.06)          # clear of the hand rail, then of the bars and anything wired to them
        return x, -stand * side - max(0.0, fold) * side * (1 if side > 0 else 0.5) - puff * side, 0.010 - 0.006 * abs(side) - drop + edge
    p.sheet(f, 36, 110 if quilted else 44, mat, (w, total), thickness=thick)
    return f


@piece("kit.northfacade.balcony_cloth_sheet", replaces="none: add-on, washing over a rail")
def _(p):
    hang(p, 0.62, 0.78, 0.34, "home_cotton_madder", 2.0)


@piece("kit.northfacade.balcony_cloth_quilt", replaces="none: add-on, quilt airing on a rail")
def _(p):
    """A thick stitched quilt, folded once."""
    hang(p, 0.95, 0.52, 0.45, "home_cotton_indigo", 5.0, folds=1, thick=0.016, quilted=0.007)
    hang(p, 0.90, 0.31, 0.24, "home_cotton", 5.0, folds=1, thick=0.005)
    for v in p.objects[-1].data.vertices:                     # its thin cover lies on top: same folds, one quilt's thickness further out
        v.co.z += 0.017 * max(0.0, 1 + v.co.z / 0.06) if v.co.z > -0.06 else 0.0
        v.co.y += 0.017 * max(-1.0, min(1.0, v.co.y / 0.012))


@piece("kit.northfacade.balcony_cloth_small", replaces="none: add-on, small washing on a rail")
def _(p):
    """Two towels, and a shirt folded over the rail at its chest: tails, placket and one cuff outside. 110 wide, from -52 to +58."""
    hang(p, 0.24, 0.36, 0.30, "home_cotton", 1.0, folds=1, at=-0.40)
    hang(p, 0.28, 0.48, 0.18, "home_cotton_leaf", 8.0, folds=1, at=-0.11)
    mat, total = "home_cotton_indigo", 0.47 + 0.36 + 0.05
    f = hang(p, 0.44, 0.47, 0.36, mat, 4.0, folds=1.5, thick=0.0025, at=0.30)
    p.sheet(lambda u, v: Vector(f(0.475 + 0.065 * u, 0.44 + 0.555 * v)) + Vector((0, -0.0032, 0)), 4, 30, mat, (0.03, 0.46), thickness=0.0012)       # the buttoned edge
    for v in (0.55, 0.70, 0.85):
        c = Vector(f(0.507, v))
        p.cylinder(c + Vector((0, -0.0038, 0)), c + Vector((0, -0.0066, 0)), 0.0055, "plastic_white", sides=12, bevel=0.0008)
    for u0, v0, u1, v1 in ((0.02, 0.975, 0.98, 0.975),):       # the hem is turned up and stitched
        p.sheet(lambda u, v: Vector(f(u0 + (u1 - u0) * u, v0 + 0.022 * v)) + Vector((0, -0.0024, 0)), 36, 2, mat, (0.42, 0.02), thickness=0.0010)

    def sleeve(u, v):
        """Over the rail beside the body and down, flat at the cuff."""
        if v < 0.08:                                          # the bend over the rail
            k = v / 0.08 * math.pi / 2
            return 0.565 + 0.15 * (u - 0.5), 0.004 - 0.052 * math.sin(k), -0.014 + 0.026 * math.cos(k)
        v = (v - 0.08) / 0.92
        w = 0.15 - 0.045 * v
        x = 0.565 + 0.012 * math.sin(3 * v) - 0.03 * v + w * (u - 0.5)
        turn = 0.016 * math.sin(math.pi * u) * (1 - 0.4 * v)
        return x, -0.048 - 0.034 * min(1.0, v / 0.25) - turn * min(1.0, v / 0.2) - 0.010 * min(1.0, v / 0.2) * noise.noise((u * 3, v * 4, 9)), -0.014 - 0.42 * v
    p.sheet(sleeve, 14, 26, mat, (0.15, 0.43), thickness=0.007)
    p.sheet(lambda u, v: Vector(sleeve(0.02 + 0.96 * u, 0.88 + 0.115 * v)) + Vector((0, -0.0050, 0)), 12, 4, mat, (0.10, 0.05), thickness=0.0022)


def pot(p, x, y, r, soil=True, mat="terracotta", seed=0):
    k = 1 + 0.05 * p.rng.uniform(-1, 1)
    p.lathe([(0.0, 0.0), (0.062 * r, 0.0), (0.090 * r, 0.15 * r * k), (0.102 * r, 0.15 * r * k), (0.102 * r, 0.18 * r * k), (0.088 * r, 0.18 * r * k), (0.080 * r, 0.155 * r * k), (0.0, 0.150 * r * k)], mat, sides=28, origin=(x, y, 0.0))


def spikes(p, x, y, z, n, ln, wide=0.012):
    for i in range(n):                                        # aloe or snake plant
        a, q = i * 2.4, ln * p.rng.uniform(0.6, 1.1)
        c, s, b = math.cos(a), math.sin(a), wide
        p.sheet(lambda u, v, c=c, s=s, q=q, b=b: (x + c * q * 0.42 * v ** 1.5 - s * b * (u - 0.5) * 2 * (1 - v ** 2), y + s * q * 0.38 * v ** 1.5 + c * b * (u - 0.5) * 2 * (1 - v ** 2), z + q * v * (1 - 0.25 * v)),
                2, 6, "leaf_light" if i % 3 else "leaf_dark", (0.02, q), thickness=0.003)


@piece("kit.northfacade.pots_a", replaces="none: add-on, balcony or ledge")
def _(p):
    """Two clay pots with leafy plants."""
    pot(p, -0.17, 0.02, 1.0)
    bush(p, -0.17, 0.02, 0.146, 0.20)
    pot(p, 0.16, -0.01, 0.8)
    bush(p, 0.16, -0.01, 0.118, 0.15)


@piece("kit.northfacade.pots_b", replaces="none: add-on, balcony or ledge")
def _(p):
    """A paint tin, a cut drum and a cracked pot: whatever holds soil."""
    p.lathe([(0.0, 0.0), (0.088, 0.0), (0.090, 0.006), (0.088, 0.012), (0.088, 0.195), (0.092, 0.200), (0.088, 0.204), (0.083, 0.200), (0.083, 0.175), (0.0, 0.172)], "sheet_rusted", sides=32, origin=(-0.26, 0.0, 0.0))
    spikes(p, -0.26, 0.0, 0.168, 14, 0.42, 0.017)
    p.lathe([(0.0, 0.0), (0.135, 0.0), (0.140, 0.02), (0.146, 0.19), (0.140, 0.195), (0.128, 0.16), (0.0, 0.155)], "goods_green", sides=32, origin=(0.03, 0.03, 0.0))
    bush(p, 0.03, 0.03, 0.150, 0.26)
    pot(p, 0.27, -0.03, 0.9)
    spikes(p, 0.27, -0.03, 0.130, 11, 0.16)


@piece("kit.northfacade.grille_pot", replaces="none: add-on for a box grille or a sill")
def _(p):
    pot(p, 0.0, 0.0, 0.68)
    spikes(p, 0.0, 0.0, 0.098, 15, 0.17)
