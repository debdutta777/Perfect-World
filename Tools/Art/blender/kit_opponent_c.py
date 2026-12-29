"""Practice gear for a supervised stick-sparring lesson at the neighbourhood club: bamboo, cotton, cane, jute and coir, all mended and used.

Hand-held pieces: pivot at the grip centre, long axis +Z. Everything else stands on the floor, centred, front to -Y."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from kit_school_lib import bent, pipe, strands
from kit_tower_lib import batch, frame, loft, turn
from pwkit import piece, slot

BAMBOO, COTTON, JUTE, ROPE, CANE, IRON = "tower_bamboo", "home_cotton", "jute", "tower_rope", "home_cane", "iron_dark"


def bamboo(p, z0, z1, r, nodes, mat=BAMBOO, bend=0.0, sides=28, taper=0.94):
    """A culm: a swollen ring and a dark scar at every node, a slight bend, never a perfect cylinder."""
    L = z1 - z0
    zs = {z0, z0 + 0.004, z1 - 0.004, z1}
    for k in range(int(L / 0.05)):
        zs.add(z0 + (k + 0.5) * L / int(L / 0.05))
    for n in nodes:
        zs |= {n - 0.014, n - 0.006, n - 0.0025, n, n + 0.003, n + 0.007, n + 0.014}
    prof = []
    for z in sorted(z for z in zs if z0 <= z <= z1):
        k = 1 - (1 - taper) * (z - z0) / L
        for n in nodes:
            d = z - n
            k += 0.075 * math.exp(-((d - 0.004) / 0.005) ** 2) - 0.05 * math.exp(-((d + 0.0025) / 0.0022) ** 2)
        if z in (z0, z1):
            k -= 0.10
        prof.append((r * k, z))
    ob = p.lathe([(0.0, z0)] + prof + [(0.0, z1)], mat, sides=sides, smooth=50)
    for v in ob.data.vertices:
        t = (v.co.z - z0) / L
        v.co.x += bend * math.sin(math.pi * t) + 0.03 * r * noise.noise(Vector((0, v.co.z * 7, r * 50)))
        v.co.y += 0.4 * bend * math.sin(math.tau * t)
    me = ob.data
    me.materials.append(slot("wood_dark"))
    for f in me.polygons:  # the leaf scar under each node is a thin dark line, as on a real culm
        z = f.center.z
        if any(n - 0.0032 < z < n + 0.0002 for n in nodes) and abs(f.normal.z) < 0.9:
            f.material_index = 1
    return ob


def wind(p, z0, z1, r, pitch, cord, mat, sides=4):
    """Cord wound tight round a grip or post, wandering a little."""
    turns = (z1 - z0) / pitch
    n = int(turns * 14)
    phase = p.rng.random() * 9
    pts = []
    for i in range(n + 1):
        t = i / n
        a = math.tau * turns * t
        rr = r + cord * 0.75 + 0.10 * cord * math.sin(a * 0.31 + phase)
        pts.append((rr * math.cos(a), rr * math.sin(a), z0 + (z1 - z0) * t + pitch * 0.10 * math.sin(a * 0.17 + phase)))
    return strands(p, [pts], cord, mat, sides=sides)


def knot(p, at, r, mat, axis=(0, 0, 1)):
    """An overhand knot: a small trefoil of cord."""
    m = frame(at, axis)
    pts = []
    for i in range(48):
        t = math.tau * i / 48
        pts.append(m @ Vector((r * (math.sin(t) + 2 * math.sin(2 * t)) / 2.6, r * (math.cos(t) - 2 * math.cos(2 * t)) / 2.6, -r * math.sin(3 * t) / 2.2)))
    return strands(p, [pts], r * 0.42, mat, sides=8, closed=True)


def padded_nose(p, z0, z1, r, mat=COTTON):
    """Kapok under cotton: a soft blunt end, gathered and bound, with stitched panels."""
    L = z1 - z0
    rings = []
    N = 40
    for t, k in ((0.0, 0.62), (0.05, 0.70), (0.10, 0.74), (0.14, 0.70), (0.20, 0.90), (0.32, 1.0), (0.55, 1.02), (0.74, 0.97), (0.88, 0.80), (0.96, 0.52), (1.0, 0.16)):
        ring = []
        for i in range(N):
            a = math.tau * i / N
            seam = 1 - 0.045 * math.exp(-((math.sin(a * 2)) / 0.16) ** 2)
            pucker = 1 + (0.05 * math.cos(a * 14) if t < 0.2 else 0)
            ring.append((r * k * seam * pucker * math.cos(a), r * k * seam * pucker * math.sin(a), z0 + L * t))
        rings.append(ring)
    loft(p, rings, mat, bevel=0, smooth=60)


@piece("kit.opponent.practice_stick", replaces="new", size="75 long, 3 across, padded nose 4.4", pivot="grip centre, 12 from the butt; points to +Z", grip_radius_cm=1.75, tip_cm=[0, 0, 63])
def _(p):
    bamboo(p, -0.118, 0.600, 0.0150, [0.085, 0.262, 0.428], bend=0.0015)
    wind(p, -0.066, 0.064, 0.0150, 0.0036, 0.0018, "home_cotton_madder")
    for z in (-0.071, 0.069):
        wind(p, z - 0.005, z + 0.005, 0.0150, 0.0025, 0.0013, COTTON)
    turn(p, [(0.0, -0.120), (0.0135, -0.120), (0.0162, -0.1175), (0.0166, -0.108), (0.0166, -0.092), (0.0155, -0.090), (0.0, -0.090)], "home_leather", sides=32)
    padded_nose(p, 0.500, 0.630, 0.0220)
    wind(p, 0.5115, 0.5205, 0.0160, 0.0026, 0.0014, "home_cotton_madder")


@piece("kit.opponent.staff_bamboo", replaces="new", size="150 long, 3.2 across", pivot="middle of the staff; points to +Z", grip_radius_cm=1.6)
def _(p):
    bamboo(p, -0.750, 0.750, 0.0162, [-0.560, -0.335, -0.105, 0.128, 0.352, 0.565], bend=0.004, taper=0.90)
    for a, b in ((-0.32, -0.18), (0.16, 0.30)):
        wind(p, a, b, 0.0160, 0.0042, 0.0021, ROPE if a > 0 else "home_cotton_indigo")
    for s in (-1, 1):  # leather end caps, stitched
        r = 0.0168 if s < 0 else 0.0155
        turn(p, [(0.0, 0.0), (r * 0.80, 0.0), (r, 0.003), (r + 0.0012, 0.010), (r + 0.0012, 0.045), (r - 0.001, 0.047), (0.0, 0.047)], "home_leather", axis=(0, 0, -s), origin=(0, 0, s * 0.752), sides=32)
        batch(p, COTTON, [(frame(((r + 0.0014) * math.cos(t), (r + 0.0014) * math.sin(t), s * 0.711), (math.cos(t), math.sin(t), 0)), (0.0009, 0.006, 0.0012)) for t in [math.tau * k / 20 for k in range(20)]])


@piece("kit.opponent.forearm_guard", replaces="new", size="14 x 14 x 28", pivot="middle of the forearm; elbow end +Z, outer side of the arm -Y", inner_radius_cm=4.4)
def _(p):
    """Split cane slats sewn to a quilted cotton pad; three straps with steel buckles close it on the inside of the arm."""
    def r_at(z):
        return 0.044 + 0.010 * (z + 0.14) / 0.28
    H = 0.14
    # Pad: a thick open cuff with a rolled hem, quilted between the slats.
    rings = []
    A = 48
    for z in [-H + 2 * H * k / 21 for k in range(22)]:
        r = r_at(z)
        end = min(1.0, (H - abs(z)) / 0.010)
        ring = []
        for side in (1, -1):
            for i in range(A + 1):
                a = math.radians(-90 + (-138 + 276 * (i if side > 0 else A - i) / A))
                puff = 0.0012 * abs(math.sin(z / 0.28 * math.pi * 7)) if side > 0 else 0
                rr = r + (0.0095 * (0.55 + 0.45 * end) + puff if side > 0 else 0.0)
                ring.append((rr * math.cos(a), rr * math.sin(a), z))
        rings.append(ring)
    loft(p, rings, "home_cotton_indigo", bevel=0, smooth=60)
    for z in (-H + 0.004, H - 0.004):
        r = r_at(z) + 0.0045
        strands(p, [[(r * math.cos(math.radians(-90 + a)), r * math.sin(math.radians(-90 + a)), z) for a in range(-138, 139, 6)]], 0.0058, COTTON, sides=10)
    for k in range(11):  # cane slats over the outer side
        a = math.radians(-90 + (k - 5) * 17)
        c, s = math.cos(a), math.sin(a)
        rings = []
        for z in (-H + 0.018, -H + 0.022, 0.0, H - 0.022, H - 0.018):
            r = r_at(z) + 0.0105
            w = 0.0066 if abs(z) < H - 0.02 else 0.0050
            up = 0.0062 if abs(z) < H - 0.02 else 0.0040
            m = [(-w, 0.0), (-w * 0.92, up * 0.55), (-w * 0.5, up * 0.92), (0, up), (w * 0.5, up * 0.92), (w * 0.92, up * 0.55), (w, 0.0)]
            rings.append([(c * (r + h) - s * d, s * (r + h) + c * d, z + p.rng.uniform(0, 0.0005)) for d, h in m][::-1])
        loft(p, rings, CANE, bevel=0.0006, smooth=50)
    for z in (-0.088, 0.0, 0.088):  # sewing over the slats
        r = r_at(z) + 0.0172
        for dz in (-0.0022, 0.0022):
            pts = []
            for i in range(103):
                a = math.radians(-90 - 90 + 180 * i / 102)
                rr = r - 0.0042 * (0.5 - 0.5 * math.cos((math.degrees(a) + 180) / 17 * math.tau)) * 0.6
                pts.append((rr * math.cos(a), rr * math.sin(a), z + dz))
            strands(p, [pts], 0.0012, COTTON, sides=4)
    for z in (-0.095, 0.0, 0.095):  # straps over the open side
        r = r_at(z) + 0.0125
        rings = []
        for i in range(31):
            a = math.radians(30 + 120 * i / 30)
            c, s = math.cos(a), math.sin(a)
            k = r + 0.001 * math.sin(i * 0.9)
            rings.append([(c * (k + h), s * (k + h) * 0.985, z + d) for d, h in ((-0.010, 0.0), (0.010, 0.0), (0.010, 0.0024), (-0.010, 0.0024))])
        loft(p, rings, "home_leather", bevel=0.0005)
        a = math.radians(70)
        m = frame((math.cos(a) * (r + 0.004), math.sin(a) * (r + 0.004), z), (math.cos(a), math.sin(a), 0))
        ring = [m @ Vector((x, y, 0.0)) for x, y in ((-0.009, -0.0145), (0.009, -0.0145), (0.009, 0.0145), (-0.009, 0.0145))]
        p.tube([Vector(q) for q in bent(ring, 0.004, 3, True)], 0.0016, "steel_bare", sides=8, closed=True)
        p.tube([m @ Vector((-0.009, 0, 0.001)), m @ Vector((0.011, 0, 0.0018))], 0.0013, "steel_bare", sides=8)


def quilt(z, a, pitch=0.045, n=22):
    """Vertical channels with a horizontal tack line every 'pitch': how a padded vest is stitched."""
    c = abs(math.sin(a * n / 2)) ** 0.55
    t = 1 - 0.55 * math.exp(-((((z / pitch) % 1.0) - 0.5) / 0.09) ** 2)
    return c * t


@piece("kit.opponent.padded_vest_stand", replaces="new", size="47 x 42 x 146", front="-Y", pivot="floor, centre")
def _(p):
    """A quilted cotton chest guard, sized for a teenager, hung on a bamboo cross with a round wooden foot."""
    turn(p, [(0.0, 0.0), (0.205, 0.0), (0.212, 0.006), (0.212, 0.026), (0.200, 0.036), (0.060, 0.042), (0.050, 0.060), (0.030, 0.066), (0.0, 0.066)], "teak", sides=56, smooth=32)
    n = len(p.objects)
    bamboo(p, 0.050, 1.455, 0.0195, [0.27, 0.53, 0.80, 1.06, 1.30], bend=0.003)
    ob = bamboo(p, -0.235, 0.235, 0.0165, [-0.12, 0.10], bend=0.001, taper=1.0)
    ob.data.transform(Matrix.Translation((0, 0, 1.315)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    for d in (-1, 1):  # lashing at the cross
        pts = []
        for i in range(120):
            t = math.tau * i / 24
            pts.append(Vector((0.026 * math.cos(t), 0.029 * math.sin(t) + 0.004 * math.sin(t * 0.2), 1.315 + d * 0.026 * math.cos(t) + i * 0.00006)))
        strands(p, [pts], 0.0028, ROPE, sides=6)
    # The vest: a tube of quilting with arm and neck openings cut by the height of its upper edge.
    N, M = 132, 46
    lo = 0.835

    def edge(a):  # top edge height against the angle; front at -90 deg
        s = math.sin(a)
        c = abs(math.cos(a))
        strap = math.exp(-((c - 0.60) / 0.17) ** 4)
        neck = 1.255 if s < 0 else 1.315
        arm = 1.135
        low = neck if c < 0.60 else arm
        return low + (1.372 - low) * strap

    def body(a, t, out):
        z = lo + (edge(a) - lo) * t
        k = (z - lo) / 0.50
        w = 0.172 + 0.030 * k - 0.014 * math.sin(k * math.pi) - 0.050 * max(0, k - 0.86)
        d = 0.108 + 0.016 * math.sin(min(1, k) * math.pi) - 0.075 * max(0.0, k - 0.72) / 0.28
        c, s = math.cos(a), math.sin(a)
        puff = (0.010 + 0.007 * quilt(z, a)) * min(1.0, 0.35 + t * 9, 0.35 + (1 - t) * 9) if out else 0.0
        sag = 0.006 * noise.noise(Vector((c * 2, s * 2, z * 4)))
        ex = 0.86
        q = Vector((abs(c) ** ex * math.copysign(1, c) * (w + puff + sag), abs(s) ** ex * math.copysign(1, s) * (d + puff + sag), z))
        return q
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    grids = []
    for out in (True, False):
        grids.append([[bm.verts.new(body(math.tau * i / N, j / M, out)) for i in range(N)] for j in range(M + 1)])
    outer, inner = grids

    def quad(vs, uvs):
        f = bm.faces.new(vs)
        for loop, w in zip(f.loops, uvs):
            loop[layer].uv = w
    for i in range(N):
        k = (i + 1) % N
        u0, u1 = i * 0.0085, (i + 1) * 0.0085
        for j in range(M):
            v0, v1 = j * 0.0115, (j + 1) * 0.0115
            quad((outer[j][i], outer[j][k], outer[j + 1][k], outer[j + 1][i]), ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
            quad((inner[j][k], inner[j][i], inner[j + 1][i], inner[j + 1][k]), ((u1, v0), (u0, v0), (u0, v1), (u1, v1)))
        quad((outer[M][i], outer[M][k], inner[M][k], inner[M][i]), ((u0, 0), (u1, 0), (u1, 0.01), (u0, 0.01)))
        quad((inner[0][i], inner[0][k], outer[0][k], outer[0][i]), ((u0, 0), (u1, 0), (u1, 0.01), (u0, 0.01)))
    p._add(bm, "home_cotton_indigo", 0, 1, 70, None, None, None, 0.0)
    # Binding tape on both rims.
    for t in (0.0, 1.0):
        ring = [(body(math.tau * i / N, t, True) + body(math.tau * i / N, t, False)) / 2 for i in range(N)]
        strands(p, [ring], 0.0074, COTTON, sides=10, closed=True)
    # A plain target square on the chest, sewn on, and one honest darn near the hem.
    for (cx, cz, w, h, m, th) in ((0.0, 1.085, 0.150, 0.150, "home_cotton_madder", 0.004), (0.105, 0.905, 0.060, 0.050, "home_cotton_ochre", 0.003)):
        def patch(u, v, cx=cx, cz=cz, w=w, h=h):
            x, z = cx + (u - 0.5) * w, cz + (v - 0.5) * h
            a = -math.pi / 2 + math.asin(max(-1, min(1, x / 0.215)))
            best = min((body(b, (z - lo) / (edge(b) - lo), True) for b in [a + d * 0.01 for d in range(-24, 25)]), key=lambda q: abs(q.x - x))
            return x, best.y - 0.0055, z
        p.sheet(patch, 14, 14, m, (w, h), thickness=th)
        rim = [patch(u, v) for u, v in [(0.06 + 0.88 * i / 14, 0.06) for i in range(15)] + [(0.94, 0.06 + 0.88 * i / 14) for i in range(1, 15)] + [(0.94 - 0.88 * i / 14, 0.94) for i in range(1, 15)] + [(0.06, 0.94 - 0.88 * i / 14) for i in range(1, 14)]]
        dash = []
        for i in range(len(rim)):
            a, b = Vector(rim[i]), Vector(rim[(i + 1) % len(rim)])
            dash.append([a.lerp(b, 0.15) + Vector((0, -th * 0.6, 0)), a.lerp(b, 0.75) + Vector((0, -th * 0.6, 0))])
        strands(p, dash, 0.0010, COTTON, sides=5)
    # Side ties: two tapes a side with bows left loose.
    for s in (-1, 1):
        a = 0.0 if s > 0 else math.pi
        for z in (0.93, 1.05):
            q = body(a, (z - lo) / (edge(a) - lo), True) + Vector((s * 0.004, 0, 0))
            knot(p, q, 0.0085, COTTON, axis=(s, 0, 0))
            for d in (-1, 1):
                strands(p, [[q, q + Vector((s * 0.008, d * 0.020, -0.012)), q + Vector((s * 0.006, d * 0.030, -0.050)), q + Vector((s * 0.004, d * 0.026, -0.085 - 0.01 * d))]], 0.0026, COTTON, sides=6)


# ------------------------------------------------------------ dummy
def straw(p, at, axis, n, length, spread, mat="tower_straw", r=0.0017):
    """A burst of straw: stiff stalks that leave a tie and bend a little."""
    m = frame(at, axis)
    lines_ = []
    for i in range(n):
        a = p.rng.uniform(0, math.tau)
        k = math.sqrt(p.rng.random())
        d0 = Vector((math.cos(a), math.sin(a), 0)) * k
        l = length * p.rng.uniform(0.55, 1.0)
        side = Vector((p.rng.uniform(-1, 1), p.rng.uniform(-1, 1), 0)) * 0.12 * l
        lines_.append([m @ (d0 * spread * 0.45), m @ (d0 * spread * 0.70 + Vector((0, 0, l * 0.45)) + side * 0.3), m @ (d0 * spread * (1.0 + 0.5 * k) + Vector((0, 0, l)) + side)])
    return strands(p, lines_, r, mat, sides=4)


def sack(p, stations, mat, seed, folds=0.010, n=64, bevel=0.0):
    """A stuffed jute body: stations (z, half width, half depth, cx, cy). Lumps and gathers toward the ties."""
    rings = []
    dense = []
    for a, b in zip(stations, stations[1:]):
        k = max(2, round((b[0] - a[0]) / 0.014))
        dense += [[a[i] + (b[i] - a[i]) * (3 * (t / k) ** 2 - 2 * (t / k) ** 3 if i else t / k) for i in range(5)] for t in range(k)]
    dense.append(list(stations[-1]))
    for z, w, d, cx, cy in dense:
        ring = []
        tight = 1 - min(1.0, min(w, d) / 0.10)
        for i in range(n):
            a = math.tau * i / n
            q = Vector((math.cos(a), math.sin(a), 0))
            lump = noise.noise(Vector((q.x * 1.6 + seed, q.y * 1.6, z * 7))) * folds + noise.noise(Vector((q.x * 4 + seed, q.y * 4, z * 16))) * folds * 0.35
            gather_ = 0.05 * tight * math.cos(a * 13 + seed) * w
            ring.append((cx + q.x * (w + lump + gather_), cy + q.y * (d + lump + gather_), z))
        rings.append(ring)
    return loft(p, rings, mat, bevel=bevel, smooth=60)


@piece("kit.opponent.practice_dummy", replaces="new", size="96 x 47 x 170", front="-Y", pivot="floor, centre", hit_zones="chest ring centre (0, -17, 116); head bag centre (0, 0, 155), plain, no face")
def _(p):
    """Straw in jute sacking on a bamboo post. Built by the club: lashed joints, one patch, straw showing at the cuffs. The head is a plain bag."""
    # Foot: two crossed timbers, wedged, with sandbags to hold them.
    for rot, lift in ((0, 0.0), (90, 0.0)):
        ob = p.box((-0.30, -0.035, 0.0), (0.30, 0.035, 0.070 if rot == 0 else 0.069), "street_wood_worn", bevel=0.005, grain="x")
        ob.data.transform(Matrix.Rotation(math.radians(rot + 45), 4, "Z"))
    bamboo(p, 0.02, 1.60, 0.030, [0.24, 0.52, 0.80, 1.08, 1.36], bend=0.004)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        c = Vector((math.cos(a), math.sin(a), 0))
        p.tube([c * 0.205 + Vector((0, 0, 0.066)), c * 0.032 + Vector((0, 0, 0.36))], 0.0135, BAMBOO, sides=14)
    wind(p, 0.33, 0.385, 0.0420, 0.0085, 0.0042, ROPE)
    # Arms: one culm through the shoulders, wrapped in sacking.
    ob = bamboo(p, -0.47, 0.47, 0.0185, [-0.40, -0.22, 0.02, 0.24, 0.41], bend=0.006, taper=0.97)
    ob.data.transform(Matrix.Translation((0, 0.034, 1.285)) @ Matrix.Rotation(math.pi / 2 + 0.030, 4, "Y"))
    # Torso.
    sack(p, [(0.735, 0.050, 0.046, 0, 0), (0.760, 0.088, 0.078, 0, 0), (0.830, 0.142, 0.112, 0, -0.004), (0.940, 0.150, 0.116, 0, -0.006), (1.000, 0.140, 0.106, 0, -0.004), (1.130, 0.176, 0.128, 0, -0.008),
             (1.250, 0.188, 0.122, 0, -0.004), (1.330, 0.150, 0.096, 0, 0), (1.375, 0.075, 0.066, 0, 0), (1.405, 0.047, 0.046, 0, 0)], JUTE, 3.0, folds=0.016)
    for s in (-1, 1):  # sleeves, tied at the cuff
        n = len(p.objects)
        sack(p, [(0.100, 0.070, 0.074, 0, 0), (0.180, 0.066, 0.068, 0, 0), (0.270, 0.054, 0.056, 0, 0), (0.345, 0.046, 0.047, 0, 0), (0.372, 0.029, 0.029, 0, 0), (0.392, 0.040, 0.040, 0, 0), (0.402, 0.043, 0.043, 0, 0)], JUTE, 11.0 + s, folds=0.010, n=44)
        wind(p, 0.360, 0.384, 0.0300, 0.0060, 0.0030, ROPE)
        m = Matrix.Translation((0, 0.030, 1.285 - s * 0.006)) @ Matrix.Rotation(s * (math.pi / 2 + s * 0.030), 4, "Y")
        for ob in p.objects[n:]:
            ob.data.transform(m)
        straw(p, m @ Vector((0, 0, 0.392)), m.to_3x3() @ Vector((0, 0, 1)), 90, 0.090, 0.036)
    straw(p, (0, 0, 0.752), (0, 0, -1), 170, 0.150, 0.062)
    # Head: a round bag with a gathered neck. No features at all.
    sack(p, [(1.395, 0.046, 0.045, 0, 0), (1.420, 0.050, 0.050, 0, 0), (1.455, 0.090, 0.094, 0, 0), (1.520, 0.108, 0.114, 0, 0), (1.590, 0.108, 0.113, 0, 0), (1.645, 0.080, 0.085, 0, 0), (1.672, 0.038, 0.040, 0, 0), (1.680, 0.020, 0.020, 0, 0)], JUTE, 21.0, folds=0.008)
    turn(p, [(0.0, 0.0), (0.020, 0.0), (0.016, 0.006), (0.021, 0.016), (0.012, 0.022), (0.0, 0.020)], JUTE, origin=(0, 0, 1.677), sides=20)
    wind(p, 1.396, 1.430, 0.0500, 0.0085, 0.0042, ROPE)
    wind(p, 0.748, 0.772, 0.0680, 0.0085, 0.0042, ROPE)
    # Belts of coir rope drawn into the sacking, and rope braces over the shoulders.
    for z, w, d in ((0.985, 0.146, 0.114), (0.998, 0.146, 0.114), (1.011, 0.147, 0.115)):
        strands(p, [[((w + 0.006 * noise.noise(Vector((math.cos(a) * 1.6 + 3, math.sin(a) * 1.6, z * 7)))) * math.cos(a), (d + 0.004) * math.sin(a) - 0.004, z + 0.004 * math.sin(a + z * 40)) for a in [math.tau * i / 56 for i in range(56)]]], 0.0062, ROPE, sides=8, closed=True)
    knot(p, (0.045, -0.128, 0.990), 0.016, ROPE, axis=(0.3, -1, 0))
    strands(p, [[(0.045, -0.130, 0.985), (0.050, -0.142, 0.94), (0.046, -0.138, 0.87)], [(0.048, -0.130, 0.985), (0.070, -0.140, 0.95), (0.078, -0.138, 0.895)]], 0.0055, ROPE, sides=8)
    # Target: a coiled straw-rope ring sewn on the chest, a cotton disc in the middle.
    def chest(x, z):
        k = (z - 1.13) / 0.12
        d = 0.128 + (0.122 - 0.128) * max(0, min(1, k)) + 0.012
        return -0.008 - d * math.sqrt(max(0.05, 1 - (x / 0.20) ** 2))
    coil = []
    for i in range(420):
        t = i / 419
        a = math.tau * 5 * t
        r = 0.034 + 0.062 * t
        x, z = r * math.cos(a), 1.160 + r * math.sin(a)
        coil.append((x, chest(x, z) - 0.004, z))
    strands(p, [coil], 0.0068, "tower_straw", sides=8)
    p.sheet(lambda u, v: ((lambda r, a: (r * math.cos(a), chest(r * math.cos(a), 1.160 + r * math.sin(a)) - 0.006, 1.160 + r * math.sin(a)))(0.0004 + 0.0336 * v, math.tau * u)), 40, 5, "home_cotton_madder", (0.2, 0.03), thickness=0.003)
    # One darned patch on the side of the chest.
    def darn(u, v):
        x = -0.115 + 0.062 * u + 0.002 * math.sin(v * 9)
        return x, -0.005 - 0.1265 * math.sqrt(max(0.05, 1 - (x / 0.165) ** 2)), 0.862 + 0.060 * v + 0.002 * math.sin(u * 8)
    p.sheet(darn, 10, 10, "home_cotton_ochre", (0.06, 0.06), thickness=0.003)
    edge = [(i / 8, e) for e in (0.04, 0.96) for i in range(9)] + [(e, i / 8) for e in (0.04, 0.96) for i in range(1, 8)]
    strands(p, [[Vector(darn(u + (0.5 - u) * 0.10, v + (0.5 - v) * 0.10)) + Vector((0, -0.0022, 0)), Vector(darn(u - (0.5 - u) * 0.14, v - (0.5 - v) * 0.14)) + Vector((0, -0.0012, 0))] for u, v in edge], 0.0012, COTTON, sides=5)


# ------------------------------------------------------------ mat, ring post, water
@piece("kit.opponent.mat_practice_200", replaces="new", size="200 x 200 x 3", front="any", pivot="floor, centre; top at exactly 3", tiles="X and Y")
def _(p):
    """A coir-filled canvas mat in four stitched panels, bound at the edge, with corner ties to the next mat."""

    def top(u, v):
        x, y = -0.985 + 1.970 * u, -0.985 + 1.970 * v
        q = 1.0
        for s in (-0.4925, 0.0, 0.4925):  # stitch lines sink the canvas
            q = min(q, abs(x - s) / 0.030, abs(y - s) / 0.030)
        rim = min(1.0, (0.985 - max(abs(x), abs(y))) / 0.02)
        puff = min(1.0, q) ** 0.5
        z = 0.0205 + 0.0085 * puff * (0.6 + 0.4 * rim) - 0.0030 * max(0.0, noise.noise(Vector((x * 2.6, y * 2.6, 3))))
        return x, y, min(0.030, z)
    p.sheet(top, 80, 80, "home_cotton_indigo", (1.97, 1.97))
    p.box((-0.984, -0.984, 0.001), (0.984, 0.984, 0.016), COTTON, bevel=0.003)
    for ax in (0, 1):  # binding on four sides, mitred by overlap
        for s in (-1, 1):
            prof = [(-0.012, 0.0), (0.012, 0.0), (0.0145, 0.004), (0.0145, 0.020), (0.010, 0.0275), (0.0, 0.0290), (-0.012, 0.0285), (-0.0145, 0.024), (-0.0145, 0.004)]
            c = s * 0.9855
            L = 1.0 if ax == 0 else 0.971
            rings = []
            for i in range(25):
                t = -L + 2 * L * i / 24
                w = 0.0008 * math.sin(i * 2.1 + s)
                rings.append([(t, c + a, h + (w if h > 0.02 else 0)) if ax == 0 else (c + a, t, h + (w if h > 0.02 else 0)) for a, h in prof])
            loft(p, rings, COTTON, bevel=0.0, smooth=50)
    dash = []
    for s in (-0.4925, 0.0, 0.4925):
        for i in range(96):
            t = -0.965 + i * 0.0201
            dash.append([(s, t, 0.0225), (s, t + 0.012, 0.0225)])
            dash.append([(t, s, 0.0225), (t + 0.012, s, 0.0225)])
    strands(p, dash, 0.0011, COTTON, sides=4)
    p.sheet(lambda u, v: (lambda x, y: (x, y, min(0.0300, top((x + 0.985) / 1.97, (y + 0.985) / 1.97)[2] + 0.0012)))(0.60 + 0.16 * u, -0.80 + 0.13 * v), 16, 14, "home_cotton_madder", (0.16, 0.13), thickness=0.001)


@piece("kit.opponent.rope_ring_post", replaces="new", size="40 x 40 x 120", front="-Y", pivot="floor, centre", rope_eyes_cm="(+-5, 0, 55) and (+-5, 0, 102); string kit.opponent rope between posts in code")
def _(p):
    """A corner post for the practice ring: a turned wooden post in a cement-filled tin, coir binding where hands hold it, steel eyes for two ropes."""
    turn(p, [(0.0, 0.0), (0.188, 0.0), (0.196, 0.006), (0.196, 0.016), (0.190, 0.022), (0.188, 0.090), (0.1915, 0.094), (0.188, 0.098), (0.186, 0.172), (0.193, 0.178), (0.194, 0.188), (0.188, 0.194), (0.182, 0.190), (0.180, 0.168), (0.0, 0.172)], "steel_worn_green", sides=72, smooth=32)
    turn(p, [(0.0, 0.176), (0.09, 0.175), (0.181, 0.170), (0.181, 0.150), (0.0, 0.150)], "concrete", sides=56, smooth=60)
    post = [(0.0, 0.16), (0.036, 0.16), (0.036, 1.095), (0.034, 1.100), (0.029, 1.108), (0.029, 1.116), (0.036, 1.128), (0.043, 1.150), (0.043, 1.170), (0.036, 1.188), (0.022, 1.198), (0.0, 1.200)]
    p.lathe(post, "teak", sides=40, smooth=34)
    for z0, z1, m in ((0.30, 0.42, "shop_paint_red"), (0.66, 0.78, "shop_paint_red")):
        turn(p, [(0.030, z0), (0.0364, z0), (0.0369, z0 + 0.002), (0.0369, z1 - 0.002), (0.0364, z1), (0.030, z1)], m, sides=40)
    wind(p, 0.80, 0.95, 0.036, 0.0088, 0.0043, ROPE)
    for z in (0.55, 1.02):
        turn(p, [(0.030, -0.018), (0.0385, -0.018), (0.0395, -0.016), (0.0395, 0.016), (0.0385, 0.018), (0.030, 0.018)], IRON, origin=(0, 0, z), sides=40)
        for s in (-1, 1):
            p.cylinder((s * 0.036, 0, z), (s * 0.050, 0, z), 0.006, "steel_bare", sides=14)
            ring = [(s * (0.064 + 0.016 * math.cos(t)), 0.0, z + 0.016 * math.sin(t)) for t in [math.tau * k / 28 for k in range(28)]]
            p.tube(ring, 0.0040, "steel_bare", sides=10, closed=True)
    # A coil of spare ring rope over the lower eye.
    lines_ = []
    for k in range(5):
        w = 0.052 + 0.006 * k
        lines_.append([(-0.072 - 0.004 * k + 0.012 * math.sin(t * 2), w * math.sin(t) * (0.55 + 0.45 * abs(math.sin(t / 2))), 0.556 - 0.155 * (1 - math.cos(t)) * (1 + 0.04 * k) + 0.008) for t in [math.tau * i / 48 for i in range(48)]])
    strands(p, lines_, 0.0062, COTTON, sides=8, closed=True)


@piece("kit.opponent.water_jug", replaces="new", size="33 x 38 x 48", front="-Y (tap)", pivot="floor, centre")
def _(p):
    """The club's insulated drinking-water jug: ribbed blue body, white collar and lid, push tap, bail handle, a steel tumbler upside down on top."""
    blue, white = "home_plastic_blue", "plastic_white"
    prof = [(0.0, 0.0), (0.118, 0.0), (0.126, 0.006), (0.130, 0.020), (0.130, 0.040), (0.134, 0.046)]
    for k in range(3):
        z = 0.052 + k * 0.012
        prof += [(0.1375, z), (0.1375, z + 0.006), (0.134, z + 0.009)]
    prof += [(0.138, 0.098), (0.1415, 0.200), (0.1425, 0.285), (0.139, 0.291)]
    for k in range(2):
        z = 0.296 + k * 0.012
        prof += [(0.1430, z), (0.1430, z + 0.006), (0.1395, z + 0.009)]
    prof += [(0.1395, 0.322), (0.0, 0.322)]
    p.lathe(prof, blue, sides=88, smooth=32)
    turn(p, [(0.0, 0.320), (0.146, 0.320), (0.1485, 0.323), (0.1485, 0.340), (0.146, 0.344), (0.128, 0.347), (0.0, 0.347)], white, sides=88, smooth=32)
    lid = turn(p, [(0.0, 0.346), (0.124, 0.346), (0.127, 0.349), (0.127, 0.376), (0.121, 0.383), (0.088, 0.390), (0.084, 0.386), (0.0, 0.384)], blue, sides=88, smooth=32)
    batch(p, blue, [(frame((0.1275 * math.cos(t), 0.1275 * math.sin(t), 0.362), (math.cos(t), math.sin(t), 0)), (0.006, 0.022, 0.005)) for t in [math.tau * k / 40 for k in range(40)]], bevel=0.0015)
    # Tap with a push lever.
    turn(p, [(0.0, 0.0), (0.021, 0.0), (0.0215, 0.004), (0.0165, 0.007), (0.0115, 0.009), (0.0115, 0.034), (0.0, 0.034)], white, axis=(0, -1, 0), origin=(0, -0.1355, 0.066), sides=28)
    turn(p, [(0.0, -0.022), (0.0075, -0.022), (0.0095, -0.018), (0.0135, 0.002), (0.0135, 0.020), (0.011, 0.024), (0.0, 0.025)], white, origin=(0, -0.176, 0.066), sides=28)
    ob = p.box((-0.0085, -0.206, 0.0905), (0.0085, -0.166, 0.0955), "home_plastic_red", bevel=0.002, rot=(-14, 0, 0))
    p.cylinder((0, -0.176, 0.088), (0, -0.176, 0.094), 0.006, "home_plastic_red", sides=14)
    # Bail handle, folded back against the lid.
    for s in (-1, 1):
        turn(p, [(0.0, 0.0), (0.017, 0.0), (0.017, 0.010), (0.013, 0.013), (0.0, 0.013)], white, axis=(s, 0, 0), origin=(s * 0.1475, 0, 0.331), sides=24)
    pts = [(-0.163, 0.0, 0.331), (-0.163, 0.080, 0.352), (-0.110, 0.165, 0.372), (0.110, 0.165, 0.372), (0.163, 0.080, 0.352), (0.163, 0.0, 0.331)]
    pipe(p, pts, 0.0042, "steel_bare", bend=0.09, sides=12)
    p.tube([(-0.052, 0.163, 0.3722), (0.052, 0.163, 0.3722)], 0.0098, "rubber", sides=16)
    # Steel tumbler, upside down on a folded cloth.
    p.sheet(lambda u, v: (-0.062 + 0.124 * u + 0.004 * math.sin(v * 5), -0.058 + 0.116 * v + 0.003 * math.sin(u * 6), 0.3915 + 0.0012 * noise.noise(Vector((u * 4, v * 4, 1))) - 0.010 * max(0.0, math.hypot(u - 0.5, v - 0.5) - 0.46) / 0.2), 24, 24, "shop_cloth_check_red", (0.124, 0.116), thickness=0.0028)
    t = turn(p, [(0.0, 0.0855), (0.0265, 0.0855), (0.0285, 0.0835), (0.0290, 0.079), (0.0300, 0.072), (0.0360, 0.006), (0.0372, 0.003), (0.0378, 0.0), (0.0345, 0.0), (0.0285, 0.070), (0.0, 0.074)], "steel_bare", origin=(0.004, 0.0, 0.3965), sides=48, smooth=34)
