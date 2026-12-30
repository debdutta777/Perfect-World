"""Gate containment towers, part 5: what carries the load, and what the rift has broken.

Raking props with their pinned heads and thrust shoes, cracked lifts held by straps, and the seal plates that have burst at a seam.
Sources and estimates: see kit_gatetower.py; every size here is estimated. Pivots: raker and raker_head run along +Z from their lower flange;
raker_shoe: wall plane, centre of the pin's height, pin 1.25 m out; panels: wall plane, bottom centre; burst panels are 12 m tall (3 lifts)."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from kit_gatetower_lib import (CON, CON_D, FORGED, GREY, HAZ, OXIDE, SEAL, _solid, angle, beams, chevrons, cubes, frame, hexes, ibeam, prisms, rect,
                               rivets, rods)
from kit_gatetower_rift import LEAK_H, seam, strand
from kit_tower_lib import finish_raw
from kit_gatetower_lib import piece

FRONT, UP = (0, -1, 0), (0, 0, 1)
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
BROKEN, STONE, REBAR = "gatetower_broken", "gatetower_aggregate", "gatetower_rebar"
RAKE = 14.14          # degrees between a prop and the vertical; kit_gatetower_layout.py places it to match


# ------------------------------------------------------------ props
def faces4(a0, a1=None, H=1.0):
    """For each side of a square mast (half width a0 at the foot, a1 at H): a matrix with X across, Y up the member, Z outwards."""
    a1 = a0 if a1 is None else a1
    for k in range(4):
        r = Matrix.Rotation(math.pi / 2 * k, 4, "Z")
        lo, hi = r @ Vector((0, -a0, 0)), r @ Vector((0, -a1, H))
        y = (hi - lo).normalized()
        x = r @ Vector((1, 0, 0))
        m = Matrix((x, y, x.cross(y))).transposed().to_4x4()
        m.translation = lo
        yield m


def laced(p, H, nodes, half, leg=0.26, t=0.026):
    """Bracing that lies inside the chord legs: every bar ends on a gusset, every gusset is bolted to a leg. half(v): half width of the mast."""
    bars, plates, bolts = [], [], []
    for m in faces4(half(0), half(H), H):
        def edge(v):
            return half(v) - 0.03
        zp, zb = -t - 0.012, -t - 0.013          # gussets bear on the inside of the leg, bars on the inside of the gussets
        for i, v in enumerate(nodes):
            for s in (-1, 1):
                e = edge(v)
                lo, hi = max(-v + 0.10, -0.27), min(H - v - 0.10, 0.27)
                plates.append((m @ Matrix.Translation((0, v, zp)), [(s * e, lo), (s * (e - 0.27), lo), (s * (e - 0.46), max(lo, -0.09)), (s * (e - 0.46), min(hi, 0.09)), (s * (e - 0.27), hi), (s * e, hi)], 0.012))
                for y in (lo + 0.05, lo + 0.14, hi - 0.14, hi - 0.05):
                    bolts.append((m @ Vector((s * (e - 0.09), v + y, 0.0)), m.to_3x3() @ Vector((0, 0, 1))))
            e = edge(v) - 0.30
            up = m.to_3x3() @ Vector((0, 1, 0))
            bars.append((m @ Vector((-e, v, zb)), m @ Vector((e, v, zb)), angle(0.10, 0.011, 1, -1), m.to_3x3() @ Vector((0, 0, 1))))
            if i + 1 < len(nodes):
                w = nodes[i + 1]
                s = 1 if i % 2 else -1
                a, b = m @ Vector((-s * (edge(v) - 0.30), v + 0.13, zb)), m @ Vector((s * (edge(w) - 0.30), w - 0.13, zb))
                bars.append((a, b, angle(0.11, 0.012, 1, -1), m.to_3x3() @ Vector((0, 0, 1))))
            del up
    beams(p, SEAL, bars, 0.002)
    prisms(p, SEAL, plates, 0.002)
    hexes(p, FORGED, bolts, 0.017, 0.013)


@piece("kit.gatetower.raker")
def _(p):
    """Twelve metres of raking prop along +Z: a 1.8 m square mast of four angles, laced inside the legs, battened and bolted at each splice."""
    a, H = 0.9, 12.0
    q = [(-a, -a), (a, -a), (a, a), (-a, a)]
    beams(p, SEAL, [((x, y, 0), (x, y, H), angle(0.26, 0.026, -1 if x > 0 else 1, -1 if y > 0 else 1), (0, 1, 0)) for x, y in q], 0.004)
    laced(p, H, [0.95, 2.97, 4.99, 7.01, 9.03, 11.05], lambda v: a)
    bat, bl = [], []
    for m in faces4(a):
        for v in (0.06, H - 0.50):
            bat.append((m @ Matrix.Translation((0, v, 0.001)), [(-a + 0.012, 0), (a - 0.012, 0), (a - 0.012, 0.44), (-a + 0.012, 0.44)], 0.014))
            bl += [(m @ Vector((s * (a - u), v + w, 0.015)), m.to_3x3() @ Vector((0, 0, 1))) for s in (-1, 1) for u in (0.07, 0.19) for w in (0.07, 0.22, 0.37)]
    prisms(p, SEAL, bat, 0.003)
    for z in (0.0, H - 0.04):
        cubes(p, SEAL, [((x - 0.15 - (0.11 if x > 0 else 0), y - 0.15 - (0.11 if y > 0 else 0), z), (x + 0.15 + (0.11 if x < 0 else 0), y + 0.15 + (0.11 if y < 0 else 0), z + 0.04)) for x, y in q], 0.004)
        bl += [((x + i, y + j, z + 0.04 if z < 1 else z), UP if z < 1 else (0, 0, -1)) for x, y in q for i, j in ((math.copysign(0.09, x), 0), (0, math.copysign(0.09, y)), (math.copysign(0.09, x), math.copysign(0.09, y)))]
    hexes(p, FORGED, bl, 0.024, 0.020)


@piece("kit.gatetower.raker_head")
def _(p):
    """The last bay of a prop: 4.2 m from its flange to the pin. The legs close in on a cast yoke whose two cheeks take the pin along Y."""
    a, b, h = 0.9, 0.36, 3.0
    for x in (-1, 1):
        for y in (-1, 1):
            beams(p, SEAL, [((x * a, y * a, 0.0), (x * b, y * b, h), angle(0.26, 0.026, -x, -y), (0, 1, 0))], 0.004)
    laced(p, h, [0.55, 1.65], lambda v: a + (b - a) * max(0, v) / h)
    cubes(p, SEAL, [((x * a - 0.15 - (0.11 if x > 0 else 0), y * a - 0.15 - (0.11 if y > 0 else 0), 0.0), (x * a + 0.15 + (0.11 if x < 0 else 0), y * a + 0.15 + (0.11 if y < 0 else 0), 0.04)) for x in (-1, 1) for y in (-1, 1)], 0.004)
    skirt = []
    for m in faces4(a, b, h):
        skirt.append((m @ Matrix.Translation((0, 2.28, 0.001)), [(-0.47, 0), (0.47, 0), (0.36, 0.76), (-0.36, 0.76)], 0.022))
    prisms(p, SEAL, skirt, 0.004)
    cubes(p, SEAL, [((-0.50, -0.50, h), (0.50, 0.50, h + 0.07))], 0.010, 2)
    hexes(p, FORGED, [((x * 0.42, y, h + 0.07), UP) for x in (-1, 1) for y in (-0.38, -0.13, 0.13, 0.38)], 0.034, 0.03)
    z0, r = h + 0.07, 0.33
    eye = [(-0.33, z0), (0.33, z0)] + [(r * math.cos(t), 4.2 + r * math.sin(t)) for t in [math.radians(-8 + 196 * i / 16) for i in range(17)]]
    lay = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    prisms(p, FORGED, [(Matrix.Translation((0, y - 0.035, 0)) @ lay, eye, 0.07) for y in (-0.20, 0.20)], 0.010)
    prisms(p, FORGED, [(Matrix.Translation((x, 0, z0)) @ SIDE @ Matrix.Rotation(0, 4, "Z"), [(s * 0.235, 0), (s * 0.46, 0), (s * 0.235, 0.62)], 0.03) for x in (-0.20, 0.17) for s in (-1, 1)], 0.004)
    cubes(p, FORGED, [((-0.26, -0.165, z0), (0.26, 0.165, z0 + 0.34))], 0.012, 2)


@piece("kit.gatetower.raker_shoe")
def _(p):
    """Where a prop pushes: a welded box beam on grout across two ribs, hung from the collar above it, with three lugs and the pin.
    4.3 wide. The collar's underside is 1.2 m above the pin."""
    cubes(p, "gatetower_mortar", [((s * 1.95 - 0.26, -0.40, -0.47), (s * 1.95 + 0.26, -0.12, 0.47)) for s in (-1, 1)], 0.012, 2)
    cubes(p, CON_D, [((-1.20, -0.40, -0.62), (1.20, 0.05, 0.62))], 0.03, 2)
    for z in (-0.45, 0.41):
        cubes(p, SEAL, [((-2.18, -0.82, z), (2.18, -0.36, z + 0.04))], 0.004)
    cubes(p, SEAL, [((-2.15, -0.78, -0.41), (2.15, -0.75, 0.41)), ((-2.15, -0.42, -0.41), (2.15, -0.39, 0.41))] + [((x - 0.012, -0.812, -0.41), (x + 0.012, -0.39, 0.41)) for x in (-2.13, -1.7, -1.25, -0.80, 0.80, 1.25, 1.7, 2.13)], 0.003)
    r = 0.34
    lug = [(-0.70, -0.55), (-0.70, 0.55)] + [(-1.25 - r * math.sin(t), r * math.cos(t)) for t in [math.radians(20 + 140 * i / 12) for i in range(13)]]
    prisms(p, FORGED, [(Matrix.Translation((x - t / 2, 0, 0)) @ SIDE, lug, t) for x, t in ((-0.31, 0.08), (0.0, 0.12), (0.31, 0.08))], 0.010)
    cubes(p, SEAL, [((-0.62, -0.845, -0.62), (0.62, -0.78, 0.62))], 0.008, 2)
    rods(p, FORGED, [((-0.44, -1.25, 0), (0.44, -1.25, 0), 0.115), ((-0.47, -1.25, 0), (-0.41, -1.25, 0), 0.175), ((0.41, -1.25, 0), (0.47, -1.25, 0), 0.175)], 0.1, 28)
    hexes(p, FORGED, [((x, -0.845, z), FRONT) for x in (-0.50, 0.50) for z in (-0.50, -0.17, 0.17, 0.50)] + [((x, -0.785, z), FRONT) for x in (-1.95, -1.48, 1.48, 1.95) for z in (-0.24, 0.24)], 0.050, 0.045)
    # Hangers up to the ring girder of the collar.
    beams(p, SEAL, [((x, -0.50, 0.45), (x, -0.50, 1.16), ibeam(0.26, 0.22, 0.014, 0.022), (0, 1, 0)) for x in (-1.48, -0.5, 0.5, 1.48)], 0.003)
    cubes(p, SEAL, [((x - 0.20, -0.66, 1.16), (x + 0.20, -0.30, 1.195)) for x in (-1.48, -0.5, 0.5, 1.48)], 0.004)
    hexes(p, FORGED, [((x + i, -0.58, 1.16), (0, 0, -1)) for x in (-1.48, -0.5, 0.5, 1.48) for i in (-0.15, 0.15)], 0.028, 0.024)
    chevrons(p, -2.12, -1.30, -0.36, -0.14, -0.7815)


@piece("kit.gatetower.raker_foot")
def _(p):
    """The thrust block under a prop, 5.4 x 5.4 x 2.5, its top square to the prop, which leans towards the tower at -X."""
    k = math.tan(math.radians(RAKE))
    lay = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    prisms(p, CON_D, [(Matrix.Translation((0, 2.4, 0)) @ lay, [(-2.4, 0), (2.4, 0), (2.4, 1.6), (1.5, 2.075 + 1.55 * k), (-1.6, 2.075 - 1.55 * k), (-2.4, 0.9)], 4.8)], 0.05, jitter=0.012)
    cubes(p, CON_D, [((-2.7, -2.7, 0), (2.7, 2.7, 0.35))], 0.04, 2)
    n = Vector((-math.sin(math.radians(RAKE)), 0, math.cos(math.radians(RAKE))))
    c = Vector((-0.05, 0, 2.075))
    t = Vector((0, 1, 0)).cross(n)
    m = Matrix((t, Vector((0, 1, 0)), n)).transposed().to_4x4()
    m.translation = c
    prisms(p, "gatetower_mortar", [(m, [(-1.42, -1.42), (1.42, -1.42), (1.42, 1.42), (-1.42, 1.42)], 0.06)], 0.012)
    prisms(p, GREY, [(m @ Matrix.Translation((0, 0, 0.055)), [(-1.32, -1.32), (1.32, -1.32), (1.32, 1.32), (-1.32, 1.32)], 0.065)], 0.008)
    prisms(p, GREY, [(m @ Matrix.Translation((x * 0.9 + s * 0.28 * i, y * 0.9 + s * 0.28 * (1 - i), 0.12)) @ (Matrix.Rotation(math.pi / 2, 4, "X") if i else Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z")), [(-0.13, 0), (0.13, 0), (0.06, 0.24), (-0.06, 0.24)], 0.02) for x in (-1, 1) for y in (-1, 1) for s in (-1, 1) for i in (0, 1)], 0.003)
    hexes(p, FORGED, [(m @ Vector((i * 1.17, j * 0.60, 0.12)), n) for i in (-1, 1) for j in (-1.9, -0.65, 0.65, 1.9)], 0.05, 0.05)
    chevrons(p, -2.3, 2.3, 0.40, 0.72, -2.405)


# ------------------------------------------------------------ cracked lifts
def stones(p, mat, places):
    """Broken bits: squashed, uneven eight-sided lumps. places: (centre, radius)."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    for c, r in places:
        rnd = p.rng.uniform
        m = Matrix.Translation(c) @ Matrix.Rotation(rnd(0, 6.3), 4, Vector((rnd(-1, 1), rnd(-1, 1), rnd(-1, 1) + 0.01)))
        v = [bm.verts.new(m @ (Vector(d) * r * rnd(0.6, 1.15) + Vector((rnd(-0.25, 0.25), rnd(-0.25, 0.25), 0)) * r)) for d in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 0.8), (0, 0, -0.8))]
        for a, b, d in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)):
            f = bm.faces.new((v[a], v[b], v[d]))
            for loop, uv in zip(f.loops, ((0, 0), (r * 2, 0), (r, r * 2))):
                loop[layer].uv = (uv[0] + c[0] + c[1], uv[1] + c[2])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish_raw(p, bm, [mat], 25)


def cells(pts, x0, x1, z0, z1):
    """Voronoi cells of the points, clipped to the lift: how concrete cracks when it is pulled from many places."""
    out = []
    for i, (px, pz) in enumerate(pts):
        poly = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        for j, (qx, qz) in enumerate(pts):
            if i == j:
                continue
            nx, nz = qx - px, qz - pz
            c = nx * (px + qx) / 2 + nz * (pz + qz) / 2
            got = []
            for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
                da, db = nx * ax + nz * az - c, nx * bx + nz * bz - c
                if da <= 0:
                    got.append((ax, az))
                if da * db < 0:
                    s = da / (da - db)
                    got.append((ax + (bx - ax) * s, az + (bz - az) * s))
            poly = got
            if len(poly) < 3:
                break
        if len(poly) >= 3:
            out.append(((px, pz), poly))
    return out


def wander(x, z):
    """Moves a point of a crack sideways. It only depends on the place, so both sides of a crack still fit each other."""
    k = min(1.0, max(0.0, min(1.98 - abs(x), z - 0.02, 3.98 - z) / 0.12))
    a, b, c = Vector((x * 1.7, z * 1.7, 5)), Vector((x * 6, z * 6, 9)), Vector((x * 19, z * 19, 2))
    return x + k * (0.15 * noise.noise(a) + 0.045 * noise.noise(b) + 0.012 * noise.noise(c)), z + k * (0.15 * noise.noise(a + Vector((40, 0, 0))) + 0.045 * noise.noise(b + Vector((40, 0, 0))) + 0.012 * noise.noise(c + Vector((40, 0, 0))))


def block(p, poly, crack, m, thick, chips, sd):
    """One broken piece of the wall. The cast face stays flat; corners are lost, and the sides are rough fracture."""
    cx, cz = sum(a for a, _ in poly) / len(poly), sum(b for _, b in poly) / len(poly)
    ring = []
    for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
        k = max(1, round(math.hypot(bx - ax, bz - az) / 0.06))
        for i in range(k):
            ring.append((*wander(ax + (bx - ax) * i / k, az + (bz - az) * i / k), i == 0))
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    rows, off = [], p.rng.random() * 3
    for d, inset, rough in ((0.0, 0.0015, 1.0), (0.030, 0.001, 0.55), (0.11, 0.0, 0.5), (0.20, 0.006, 0.7), (thick, 0.012, 0.5)):
        row = []
        for x, z, corner in ring:
            q = Vector((x * 2.2 + sd, z * 2.2, sd))
            lost = chips * max(0.0, noise.noise(q) + (0.35 if corner else 0.0)) if d < 0.05 else 0.0
            r = crack + inset + lost * rough + min(0.022, 0.003 + chips * 0.20) * abs(noise.noise(Vector((x * 9, z * 9, d * 14 + sd)))) * (0.3 if d == 0 else 1)
            s = Vector((cx - x, cz - z))
            s = s.normalized() * min(r, s.length * 0.6)
            row.append(bm.verts.new(m @ Vector((x + s.x, d - thick, z + s.y))))
        rows.append(row)
    n = len(ring)
    front = bm.faces.new(rows[0])
    for loop, (x, z, _) in zip(front.loops, ring):
        loop[layer].uv = (x + off, z + off)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            f = bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
            f.material_index = 1
            for loop, uv in zip(f.loops, ((i, 0), (i, 1), (i + 1, 1), (i + 1, 0))):
                loop[layer].uv = (uv[0] * 0.1 + off, uv[1] * 0.08 + off)
    bm.faces.new(rows[-1][::-1]).material_index = 1
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish_raw(p, bm, [CON, BROKEN], 24)


def shear(p, kind):
    """A lift the rift has pulled at: cracked, shifted along a slant, and held by straps that bear on packers and end on the ribs.
    kind 0: newly cracked. 1: well out, one packer crushed. 2: badly displaced, a hole, bars hanging out."""
    rng = p.rng
    slope, base = ((0.62, 2.0), (-0.75, 2.2), (0.45, 1.7))[kind]
    reach = (0.17, 0.30, 0.46)[kind]
    pts = []
    while len(pts) < (15, 19, 23)[kind]:
        x, z = rng.uniform(-1.9, 1.9), rng.uniform(0.1, 3.9)
        near = abs(z - base - slope * x) < 0.9
        if (near or rng.random() < 0.35) and all(math.hypot(x - a, z - b) > (0.38 if near else 0.75) for a, b in pts):
            pts.append((x, z))
    got = cells(pts, -1.99, 1.99, 0.01, 3.99)
    hole = min(got, key=lambda c: math.hypot(c[0][0] - 0.25, c[0][1] - base - 0.25 * slope))[0] if kind == 2 else None
    lie = []
    for (px, pz), poly in got:
        d = abs(pz - base - slope * px)
        f = reach * math.exp(-(d / (0.55 + 0.12 * kind)) ** 2) * rng.uniform(0.45, 1.0)
        f = 0.0 if f < 0.012 else f
        if (px, pz) == hole:
            continue
        tilt = f * 0.55
        m = Matrix.Translation((px, 0.30 - f, pz - f * 0.10)) @ Matrix.Rotation(rng.uniform(-tilt, tilt), 4, "X") @ Matrix.Rotation(rng.uniform(-tilt, tilt) * 0.6, 4, "Y") @ Matrix.Rotation(rng.uniform(-tilt, tilt), 4, "Z") @ Matrix.Translation((-px, 0, -pz))
        block(p, poly, 0.0008 + f * rng.uniform(0.02, 0.07), m, 0.30, 0.010 + 0.34 * f, rng.random() * 40)
        lie.append((px, pz, f, poly, m))
    cubes(p, CON_D, [((-1.98, 0.34, 0.02), (1.98, 0.60, 3.98))], 0.004)
    # Bars: straight where the wall is whole, dragged outwards where it is not.
    def pull(x, z):
        return reach * 0.62 * math.exp(-((z - base - slope * x) / 0.6) ** 2)
    bars = []
    for i in range(12):
        x = -1.8 + 0.327 * i
        bars.append([Vector((x + 0.03 * noise.noise(Vector((i, z, 1))), 0.31 - pull(x, z), z)) for z in [0.05 + 3.9 * k / 26 for k in range(27)]])
    for i in range(10):
        z = 0.25 + 0.38 * i
        bars.append([Vector((x, 0.325 - pull(x, z) * 0.9, z)) for x in [-1.94 + 3.88 * k / 24 for k in range(25)]])
    if hole:
        for _ in range(7):  # snapped ends that curl out of the gap
            x, z = hole[0] + rng.uniform(-0.35, 0.35), hole[1] + rng.uniform(-0.35, 0.35)
            dx, dz = rng.uniform(-0.5, 0.5), rng.choice((-1, 1)) * rng.uniform(0.3, 0.8)
            bars.append([Vector((x + dx * u * u * 0.6, 0.25 - 0.75 * u, z + dz * u * u * 0.7)) for u in [k / 9 for k in range(10)]])
    from kit_gatetower_rift import ribbons
    ribbons(p, REBAR, [strand(b, [0.0095] * len(b), 6) for b in bars])
    # Crumbs lie where a block stands out as a ledge.
    bits, pebbles = [], []
    for px, pz, f, poly, m in lie:
        top = max(b for _, b in poly)
        if f > 0.05:
            for _ in range(int(6 + 40 * f)):
                x = px + rng.uniform(-0.6, 0.6) * (max(a for a, _ in poly) - min(a for a, _ in poly))
                edge = [az + (bz - az) * (x - ax) / (bx - ax) for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]) if (ax - x) * (bx - x) < 0]
                if len(edge) == 2:
                    r = rng.uniform(0.006, 0.030)
                    if max(edge) < 3.95:
                        bits.append((m @ Vector((x, -0.30 + rng.uniform(0.02, 0.10), max(edge) + r * 0.2 - 0.02)), r))
                    e = min(edge) if rng.random() < 0.5 else max(edge)
                    pebbles.append((m @ Vector((x, -0.30 + rng.uniform(0.0, 0.05), e + (0.03 if e == min(edge) else -0.03))), rng.uniform(0.005, 0.013)))
        del top
    if bits:
        stones(p, BROKEN, bits)
    if pebbles:
        stones(p, STONE, pebbles)
    # Straps.
    def depth(x, z):
        best = 0.0
        for px, pz, f, poly, _m in lie:
            if min(a for a, _ in poly) < x < max(a for a, _ in poly) and min(b for _, b in poly) < z < max(b for _, b in poly):
                best = max(best, f * 1.12)
        return best
    zs = ((1.25, 2.7), (0.85, 2.05, 3.3), (0.8, 2.0, 3.2))[kind]
    for j, z in enumerate(zs):
        ya, xs = -0.425, 1.74
        spots = [(x, max(depth(x, z), depth(x - 0.09, z), depth(x + 0.09, z))) for x in (-1.25, -0.75, 0.80, 1.28)]
        want = [(-xs, ya)] + [(x, min(ya, -d - 0.05)) for x, d in spots] + [(xs, ya)]
        line = []
        for q in want:  # a taut band only touches what stands proud
            while len(line) > 1 and (line[-1][0] - line[-2][0]) * (q[1] - line[-2][1]) - (line[-1][1] - line[-2][1]) * (q[0] - line[-2][0]) <= 0:
                line.pop()
            line.append(q)

        def on(x):
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                if ax <= x <= bx:
                    return ay + (by - ay) * (x - ax) / (bx - ax)
            return ya
        mat = HAZ if j % 2 else OXIDE
        g0, g1 = -0.40, 0.30
        left = [(x, y) for x, y in line if x < g0] + [(g0, on(g0))]
        right = [(g1, on(g1))] + [(x, y) for x, y in line if x > g1]
        band = []
        for run in (left, right):
            for (ax, ay), (bx, by) in zip(run, run[1:]):
                if bx - ax > 0.01:
                    band.append(((ax - 0.004, ay, z), (bx + 0.004, by, z), rect(0.010, 0.15), UP))
        beams(p, mat, band, 0.002)
        prisms(p, mat, [(Matrix.Translation((x, on(x), z - 0.09)) , [(-0.016, -0.024), (0.016, -0.024), (0.016, 0.024), (-0.016, 0.024)], 0.18) for x in (g0, g1)], 0.004)
        # Packers: steel plate under the band, hardwood behind it.
        for x, d in spots:
            y = on(x)
            if -y - d > 0.02:
                p.box((x - 0.085, y + 0.018, z - 0.10), (x + 0.085, -d + 0.03, z + 0.10), "wood_grey", bevel=0.006, grain="x", rot=(0, rng.uniform(-3, 3), 0))
            cubes(p, GREY, [((x - 0.10, y + 0.006, z - 0.095), (x + 0.10, y + 0.018, z + 0.095))], 0.002)
        # Turnbuckle: eye, threaded rod, open body, threaded rod, eye.
        a, b = Vector((g0, on(g0), z)), Vector((g1, on(g1), z))
        d = (b - a).normalized()
        up = Vector((0, 0, 1))
        rods(p, FORGED, [(a, a + d * 0.24, 0.019), (b, b - d * 0.24, 0.019)] + [(q - up * 0.10, q + up * 0.10, 0.020) for q in (a, b)] + [(q - d * s * 0.0 - up * 0.032, q + up * 0.032, 0.040) for q, s in ((a, 1), (b, -1))], 0.02, 14)
        beams(p, FORGED, [(a + d * 0.15 + up * e, b - d * 0.15 + up * e, rect(0.022, 0.016), (0, 1, 0)) for e in (-0.036, 0.036)], 0.002)
        beams(p, FORGED, [(a + d * 0.13, a + d * 0.19, rect(0.055, 0.092), (0, 1, 0)), (b - d * 0.19, b - d * 0.13, rect(0.055, 0.092), (0, 1, 0))], 0.006)
        # Anchors on the ribs either side, packed off with grout because the rib faces turn away.
        for s in (-1, 1):
            cubes(p, "gatetower_mortar", [((s * 1.80 - 0.16, -0.385, z - 0.20), (s * 1.80 + 0.16, -0.16, z + 0.20))], 0.010, 2)
            cubes(p, mat, [((s * 1.80 - 0.18, -0.412, z - 0.22), (s * 1.80 + 0.18, -0.384, z + 0.22))], 0.004)
            hexes(p, FORGED, [((s * 1.80 + u, -0.412, z + v), FRONT) for u in (-0.13, 0.13) for v in (-0.16, 0.16)] + [((s * 1.80, -0.436, z + v), FRONT) for v in (-0.045, 0.045)], 0.022)


for _k, _n in enumerate(("panel_sheared", "panel_sheared_b", "panel_sheared_c")):
    piece("kit.gatetower." + _n)(lambda p, k=_k: shear(p, k))


# ------------------------------------------------------------ burst seal plates
def burst(p, kind):
    """Three lifts of blind seal, 4 x 12 m, split down one seam: plates peeled outwards, ribs bent, girts snapped. rift_leak of the same kind fills it."""
    rng = p.rng

    def push(x, z):
        """How far out the steel has been driven at a point of the wall."""
        c, g, e = seam(z, kind)
        d = max(0.0, abs(x - c) - g)
        return e * (0.62 + 0.25 * noise.noise(Vector((z * 0.5, kind * 5, 1)))) * math.exp(-(d / 0.62) ** 1.5) + 0.05 * e * math.exp(-(d / 1.3) ** 2)

    def lip(z, s):
        c, g, _ = seam(z, kind)
        e = min(1.0, g / 0.10)
        return c + s * (g + e * (0.035 * abs(noise.noise(Vector((z * 5.5, s * 3, kind)))) + 0.05 * abs(((z * 1.9 + s * 0.3) % 1) - 0.5)) + 0.004)
    nv = 132
    for s in (-1, 1):
        for skin, (y0, th, inset) in enumerate(((0.085, 0.05, 0.03), (0.043, 0.012, 0.0))):
            def plate(u, v, s=s, y0=y0, inset=inset, skin=skin):
                z = 0.01 + (LEAK_H - 0.02) * v
                a = lip(z, s) + s * inset * min(1, seam(z, kind)[1] * 6)
                x = a + (s * 1.96 - a) * u ** 0.8
                ripple = 0.018 * push(x, z) * math.sin(z * 11 + s)
                if skin:  # the outer skin is laid in 1.31 m courses with a lap
                    ripple += 0.006 * (((z % 1.3333) / 1.3333) - 0.5)
                return x, y0 - push(x, z) + ripple, z
            p.sheet(plate, 16, nv, SEAL, (2.0, LEAK_H), thickness=th, smooth=35)
        edge = [Vector((lip(z, s), 0.035 - push(lip(z, s), z), z)) for z in [0.9 + (LEAK_H - 1.8) * i / 150 for i in range(151)]]
        from kit_gatetower_rift import ribbons
        # Fresh metal shows only where the lip was dragged or folded over: short lengths, thick in the middle and gone at both ends.
        bright, i = [], 3
        while i < len(edge) - 12:
            n = rng.randrange(4, 12)
            r = rng.uniform(0.004, 0.012)
            bright.append(strand(edge[i:i + n], [0.001 + r * math.sin(math.pi * k / (n - 1)) * (0.6 + 0.8 * abs(noise.noise(q * 9))) for k, q in enumerate(edge[i:i + n])], 5))
            i += n + rng.randrange(5, 22)
        ribbons(p, "steel_bare", bright)

    def member(pts, prof, up):
        rows = []
        for i, q in enumerate(pts):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]
            m = frame((0, 0, 0), d, up)
            rows.append([m @ Vector((u, v, 0)) + q for u, v in prof])
        return rows
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    rv = []
    for x in (-1.90, -0.95, 0.0, 0.95, 1.90):
        runs, run = [], []
        for i in range(97):
            z = 0.02 + (LEAK_H - 0.04) * i / 96
            c, g, _ = seam(z, kind)
            if abs(x - c) < g + 0.13:
                if len(run) > 3:
                    runs.append(run)
                run = []
            else:
                run.append(Vector((x, -0.075 - push(x, z), z)))
        if len(run) > 3:
            runs.append(run)
        for r in runs:
            _solid(bm, layer, member(r, ibeam(0.19, 0.14, 0.014, 0.018), (0, 1, 0)), off=rng.random())
            for q in r[1:-1]:
                if (q.z + 0.03) % 4 > 0.38 and rng.random() < (0.95 if push(x, q.z) < 0.12 else 0.45):
                    rv += [((q.x + e, q.y - 0.095, q.z), FRONT) for e in (-0.045, 0.045)]
    for k in range(3):
        for h in (0.16, 2.0, 3.84):
            z = 4 * k + h
            c, g, e = seam(z, kind)
            cuts = [(-1.98, 1.98)] if e < 0.08 else [(-1.98, c - g - 0.10), (c + g + 0.10, 1.98)]
            for a, b in cuts:
                pts = [Vector((a + (b - a) * i / 14, -0.10 - push(a + (b - a) * i / 14, z) * 1.02, z + 0.10 * push(a + (b - a) * i / 14, z))) for i in range(15)]
                _solid(bm, layer, member(pts, ibeam(0.26, 0.22, 0.016, 0.022), (0, 0, 1)), off=rng.random())
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish_raw(p, bm, [SEAL], 35)
    rivets(p, SEAL, rv, 0.017)
    # The hole behind: a dark throat, so nobody sees the inside of the shell.
    p.sheet(lambda u, v: (-1.97 + 3.94 * u, 0.34 + 0.22 * math.sin(math.pi * u), LEAK_H * v), 8, 12, "gatetower_rift_deep", (4, LEAK_H), thickness=0.02)
    cubes(p, SEAL, [((s * 1.98 - 0.01, 0.06, 0.01), (s * 1.98 + 0.01, 0.40, LEAK_H - 0.01)) for s in (-1, 1)], 0.002)
    # Emergency cleats: bent flat bars somebody bolted across the ends of the tear.
    for z in (1.15, LEAK_H - 1.1):
        c, _, _ = seam(z, kind)
        pts = [Vector((c + x, -0.02 - push(c + x, z) - 0.012, z)) for x in [-0.42 + 0.84 * i / 8 for i in range(9)]]
        beams(p, HAZ, [(a, b, rect(0.014, 0.16), UP) for a, b in zip(pts, pts[1:])], 0.001)
        hexes(p, FORGED, [(pts[i] + Vector((0, -0.008, h)), FRONT) for i in (1, 7) for h in (-0.045, 0.045)], 0.022, 0.02)


@piece("kit.gatetower.panel_seal_burst")
def _(p):
    burst(p, 0)


@piece("kit.gatetower.panel_seal_burst_b")
def _(p):
    burst(p, 1)
