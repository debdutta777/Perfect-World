"""The resonator pylon of the laterite weir: half water mill, half bell tower. Laterite foot, iron mast, three equal double
discs in a guide cage, a sweep arm.

The arm turns about the mast (axis Z) and reaches 320. Its king post carries tie rods, so nothing sweeps outside the arm's own plane.
The brass pawl ring sits on the arm's hub and lifts 7 cm when the arm finishes its return arc. PYLON is the rest pose."""
import math

from mathutils import Matrix, Vector, noise

from kit_opponent import assemble, joints
from kit_school_lib import circle
from kit_tower_lib import LATERITE, batch, bolts, dial_marks, frame, limb, loft, pore_all, section, slab, turn
from pwkit import piece

IRON, STEEL, DARK, INLAY, INK, AMBER, BRASS, BRONZE, CER = ("tower_iron", "tower_steel", "tower_steel_dark", "tower_inlay", "tower_ink", "tower_amber", "brass", "tower_bronze", "tower_ceramic")
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

ARM_Z, TIP, TAIL = 1.20, 3.20, -1.05
PYLON = {
    "root": (None, None, (0, 0, 0), (0, 0, 0)),
    "base": ("pylon_base", "root", (0, 0, 0), (0, 0, 0)),
    "arm": ("pylon_arm", "root", (0, 0, ARM_Z), (0, 0, 0)),
    "weight": ("pylon_weight", "arm", (-0.86, 0, 0), (0, 0, 0)),
    "pawl_ring": ("pylon_pawl_ring", "arm", (0, 0, 0.150), (0, 0, 0)),
    "coupling_rod": ("pylon_coupling_rod", "arm", (-0.50, 0, 0.135), (0, 34.41, 0)),
    "disc_1": ("pylon_disc", "root", (0, 0, 2.38), (0, 0, 0), 0.90),
    "disc_2": ("pylon_disc", "root", (0, 0, 2.66), (0, 0, 0), 0.90),
    "disc_3": ("pylon_disc", "root", (0, 0, 2.94), (0, 0, 0), 0.90),
}


def octagon(r, turn8=0.5):
    return [Vector((r * math.cos((k + turn8) * math.pi / 4), r * math.sin((k + turn8) * math.pi / 4))) for k in range(8)]


def base(p):
    """Three stepped courses of cut laterite, an iron shoe with raking struts, the mast, a guide cage for the discs, an amber beacon."""
    seed, first = 1.0, len(p.objects)
    apothem = math.cos(math.pi / 8)
    for k, (r, z0, z1, wet) in enumerate(((0.600 / apothem, 0.0, 0.26, True), (0.500 / apothem, 0.26, 0.50, False), (0.400 / apothem, 0.50, 0.70, False))):
        pts = octagon(r)
        core = [q * 0.92 for q in pts]
        loft(p, [[(q.x, q.y, z) for q in core] for z in (z0 + 0.004, z1 - 0.02)], LATERITE[1], bevel=0.0)
        for i in range(8):  # one wedge-shaped stone to a side, meeting at the corners; every other course is turned half a stone
            a, b = pts[i], pts[(i + 1) % 8]
            seed += 5.3
            half = (b - a).length / 2
            ob = slab(p, (-half + 0.003, -r * apothem, z0 + 0.002), (half - 0.003, -r * apothem + 0.24, z1), seed, LATERITE[3] if wet else p.rng.choice(LATERITE[:3]), cell=0.024, bevel=0.014, pit=0.010)
            for v in ob.data.vertices:  # the mitre
                t = (v.co.y + r * apothem) * math.tan(math.pi / 8)
                v.co.x *= max(0.2, (half - t) / half)
            mid = (a + b) / 2
            ang = math.atan2(mid.x, -mid.y)
            ob.data.transform(Matrix.Rotation(ang, 4, "Z"))
        ring = [q * 0.62 for q in pts]
        loft(p, [[(q.x, q.y, z) for q in ring] for z in (z1 - 0.05, z1 - 0.008)], LATERITE[1], bevel=0.004)
    pore_all(p, first, 330, lambda q, n: math.hypot(q.x, q.y) > 0.30)
    # Iron shoe.
    turn(p, [(0.0, 0.690), (0.300, 0.690), (0.305, 0.696), (0.305, 0.722), (0.300, 0.728), (0.150, 0.734), (0.120, 0.760), (0.110, 0.860), (0.118, 0.866), (0.118, 0.900), (0.0, 0.900)], IRON, sides=64, bevel=0.0015)
    bolts(p, STEEL, [((0.262 * math.cos(t), 0.262 * math.sin(t), 0.729), Z) for t in [math.tau * (k + 0.5) / 12 for k in range(12)]], r=0.017, h=0.018)
    for k in range(6):
        t = math.tau * k / 6
        n = len(p.objects)
        ob = p.extrude([(0.095, 0.725), (0.225, 0.725), (0.225, 0.745), (0.125, 0.858), (0.095, 0.858)], 0.014, IRON, plane="xz", at=-0.007, bevel=0.0025)
        ob.data.transform(Matrix.Rotation(t, 4, "Z"))
    dial_marks(p, (0, 0, 0.7225), Z, Y, 0.2995, 72, short=0.012, long=0.020, w=0.0028, every=6, mat=INLAY, thick=0.014)
    # Mast: a tapered tube in three lengths with flanged joints.
    for z0, z1, r0, r1 in ((0.88, 1.98, 0.078, 0.074), (1.98, 2.62, 0.060, 0.056), (2.62, 3.20, 0.050, 0.044)):
        p.lathe([(0.0, z0), (r0, z0), (r1, z1), (0.0, z1)], IRON, sides=40)
    for z, r in ((1.985, 0.092), (2.515, 0.072), (2.80, 0.066)):
        turn(p, [(0.0, -0.020), (r, -0.020), (r + 0.003, -0.016), (r + 0.003, 0.012), (r - 0.006, 0.020), (0.0, 0.022)], STEEL, origin=(0, 0, z), sides=40)
    bolts(p, STEEL, [((0.076 * math.cos(t), 0.076 * math.sin(t), 2.006), Z) for t in [math.tau * k / 6 for k in range(6)]], r=0.008, h=0.007)
    turn(p, [(0.074, 0.0), (0.108, 0.0), (0.112, 0.006), (0.112, 0.026), (0.104, 0.034), (0.074, 0.034)], BRONZE, origin=(0, 0, 0.985), sides=48)  # thrust bearing under the arm
    # Governor box on the mast between the discs and the king post, and the beacon on top.
    turn(p, [(0.0, 3.195), (0.058, 3.195), (0.062, 3.200), (0.062, 3.214), (0.056, 3.220), (0.0, 3.220)], IRON, sides=36)
    glass = [(0.0, 3.218), (0.043, 3.218)]
    for k in range(4):
        z = 3.224 + k * 0.020
        glass += [(0.045, z), (0.050, z + 0.010), (0.045, z + 0.019)]
    turn(p, glass + [(0.0, 3.306)], AMBER, sides=32)
    for k in range(4):
        t = math.tau * (k + 0.5) / 4
        p.tube([(0.056 * math.cos(t), 0.056 * math.sin(t), 3.21), (0.056 * math.cos(t), 0.056 * math.sin(t), 3.316)], 0.0042, BRASS, sides=8)
    turn(p, [(0.0, 3.306), (0.060, 3.306), (0.062, 3.309), (0.062, 3.330), (0.059, 3.334), (0.0, 3.334)], IRON, sides=40)
    p.tube([(0, 0, 3.33), (0, 0, 3.394)], 0.007, STEEL, sides=12)
    turn(p, [(0.0, 0.0), (0.013, 0.0), (0.013, 0.012), (0.0, 0.012)], BRASS, origin=(0, 0, 3.388), sides=6)
    # The cage: three guide rods between two spiders. The discs ride inside it, so the stack reads as one instrument.
    for z in (2.215, 3.105):
        turn(p, [(0.040, -0.026), (0.092, -0.026), (0.096, -0.021), (0.096, 0.021), (0.092, 0.026), (0.040, 0.026)], IRON, origin=(0, 0, z), sides=40)
        ringp = [(0.452 * math.cos(t), 0.452 * math.sin(t), z) for t in [math.tau * k / 72 for k in range(72)]]
        p.tube(ringp, 0.0125, IRON, sides=12, closed=True)
        for k in range(3):
            t = math.tau * k / 3 + 0.5
            c = Vector((math.cos(t), math.sin(t), 0))
            batch(p, IRON, [(frame(c * 0.268 + Z * z, Z, c), (0.030, 0.368, 0.016))], bevel=0.003)
    for k in range(3):
        t = math.tau * k / 3 + 0.5
        c = Vector((math.cos(t), math.sin(t), 0)) * 0.452
        p.cylinder(c + Z * 2.170, c + Z * 3.150, 0.0135, STEEL, sides=20)
        batch(p, INK, [(frame(c + Vector((-math.sin(t + 1.6), math.cos(t + 1.6), 0)) * 0.0137 + Z * (2.26 + i * 0.02), (-math.sin(t + 1.6), math.cos(t + 1.6), 0)), (0.010 if i % 5 else 0.016, 0.0018, 0.0012)) for i in range(41)])
        for z in (2.170, 2.215, 3.105, 3.150):
            turn(p, [(0.0, -0.011), (0.023, -0.011), (0.025, -0.008), (0.025, 0.008), (0.023, 0.011), (0.0, 0.011)], BRASS, origin=c + Z * z, sides=6)


def disc(p):
    """Two shallow bronze bowls, lip to lip, with an amber line between them. Turned grooves catch the light when it rings."""
    prof = [(0.070, 0.052), (0.100, 0.060), (0.112, 0.054)]
    r = 0.130
    while r < 0.430:  # concentric tuning grooves
        t = (r - 0.112) / 0.338
        z = 0.050 - 0.030 * t ** 1.6
        prof += [(r, z), (r + 0.024, z - 0.0020), (r + 0.027, z - 0.0058), (r + 0.032, z - 0.0058)]
        r += 0.036
    prof += [(0.443, 0.0185), (0.449, 0.0150), (0.450, 0.0105), (0.446, 0.0070), (0.428, 0.0078), (0.250, 0.028), (0.070, 0.040)]
    prof = [(a, b * (1.0 + 0.75 * max(0.0, min(1.0, (0.45 - a) / 0.30)))) for a, b in prof]  # a fuller belly than a flat cymbal
    for s in (1, -1):
        pr = [(a, b * s) for a, b in prof]
        turn(p, pr if s < 0 else pr[::-1], BRONZE, sides=96, smooth=26)
    turn(p, [(0.10, -0.004), (0.434, -0.004), (0.437, 0.0), (0.434, 0.004), (0.10, 0.004)], AMBER, sides=96)
    turn(p, [(0.057, -0.122), (0.074, -0.122), (0.078, -0.117), (0.078, 0.117), (0.074, 0.122), (0.057, 0.122)], IRON, sides=48)
    for s in (1, -1):
        turn(p, [(a, s * b) for a, b in ((0.076, 0.092), (0.097, 0.099), (0.099, 0.108), (0.093, 0.112), (0.076, 0.112))], BRASS, sides=40)
        bolts(p, STEEL, [((0.087 * math.cos(t), 0.087 * math.sin(t), s * 0.1115), Z * s) for t in [math.tau * k / 6 for k in range(6)]], r=0.006, h=0.005)
    items = []
    for k in range(6):  # clamps at the lip hold the two bowls apart
        t = math.tau * (k + 0.5) / 6
        c = Vector((math.cos(t), math.sin(t), 0))
        items.append((frame(c * 0.440, c), (0.030, 0.050, 0.026)))
    batch(p, IRON, items, bevel=0.004, segments=2)


def arm(p):
    """A riveted lattice boom, a king post with tie rods, a padded striking end and the tail that carries the stone."""
    # Hub: a bearing sleeve round the mast.
    turn(p, [(0.082, -0.180), (0.128, -0.180), (0.134, -0.174), (0.134, -0.150), (0.120, -0.140), (0.120, 0.095), (0.150, 0.102), (0.154, 0.108), (0.154, 0.128), (0.150, 0.134), (0.082, 0.134)], IRON, sides=56, bevel=0.0015)
    turn(p, [(0.082, 0.130), (0.104, 0.130), (0.100, 0.330), (0.110, 0.336), (0.110, 0.360), (0.100, 0.366), (0.092, 0.760), (0.082, 0.760)], IRON, sides=48, bevel=0.0015)
    turn(p, [(0.095, 0.152), (0.1125, 0.152), (0.1155, 0.156), (0.1155, 0.214), (0.1125, 0.218), (0.095, 0.218)], AMBER, sides=56)  # covered by the pawl ring until it lifts
    # Two chords that draw together towards the tip.
    def chord(s, z):
        def at(x):
            t = max(0.0, x) / TIP
            return Vector((x, s * (0.128 - 0.080 * t), z * (1 - 0.35 * t)))
        return at
    top = {s: chord(s, 0.070) for s in (-1, 1)}
    low = {s: chord(s, -0.100) for s in (-1, 1)}
    ang = section(0.036, 0.036, 0.004, 2)
    for table in (top, low):
        for s in (-1, 1):
            xs = [TAIL, -0.50, -0.14, 0.0, 0.14, 0.8, 1.6, 2.4, 2.86]
            loft(p, [[Vector((0, a, b)) + table[s](x) for a, b in ang] for x in xs], IRON, bevel=0.0)
    lace, riv = [], []
    xs = [0.16 + i * 0.225 for i in range(13)]
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        for s in (-1, 1):
            q0, q1 = (low[s](a), top[s](b)) if i % 2 else (top[s](a), low[s](b))
            lace.append((q0, q1, Vector((0, s, 0)), 0.016))
            riv += [(q0 + Vector((0, s * 0.024, 0)), (0, s, 0)), (q1 + Vector((0, s * 0.024, 0)), (0, s, 0))]
        for table, u in ((top, Z), (low, -Z)):
            s = 1 if i % 2 else -1
            lace.append((table[s](a), table[-s](b), u, 0.016))
        lace.append((low[-1](a), low[1](a), -Z, 0.016))
        lace.append((top[-1](a), top[1](a), Z, 0.016))
    for a, b in zip((-1.02, -0.62, -0.30), (-0.62, -0.30, -0.13)):
        for s in (-1, 1):
            lace.append((top[s](a), low[s](b), Vector((0, s, 0)), 0.018))
            lace.append((top[s](a), low[s](a), Vector((0, s, 0)), 0.018))
    items = []
    for q0, q1, n, off in lace:
        d = q1 - q0
        items.append((frame((q0 + q1) / 2 + n * off, n, d), (0.026, d.length + 0.016, 0.007)))
    batch(p, IRON, items, bevel=0.0012, grain="x")
    bolts(p, STEEL, riv, r=0.0075, h=0.006, sides=8)
    for x in (-0.142, 0.142):  # hub plates
        p.box((x - 0.009, -0.150, -0.130), (x + 0.009, 0.150, 0.098), IRON, bevel=0.003)
    # Tail plates carry the counterweight pin.
    for s in (-1, 1):
        y0, y1 = sorted((s * 0.146, s * 0.158))
        p.box((-1.05, y0, -0.120), (-0.66, y1, 0.092), IRON, bevel=0.004)
        bolts(p, STEEL, [((x, s * 0.158, z), (0, s, 0)) for x in (-1.02, -0.69) for z in (-0.095, 0.066)], r=0.010, h=0.008)
    # Tie rods from the king post.
    turn(p, [(0.090, 0.705), (0.122, 0.705), (0.126, 0.710), (0.126, 0.740), (0.122, 0.745), (0.090, 0.745)], STEEL, sides=40)
    for s in (-1, 1):
        for x, r in ((2.10, 0.008), (1.05, 0.008), (-0.98, 0.009)):
            e = top[s](x) + Vector((0, 0, 0.020))
            b = Vector((math.copysign(0.105, x), s * 0.050, 0.725))
            p.tube([b, e], r, STEEL, sides=12)
            p.tube([b.lerp(e, 0.30), b.lerp(e, 0.355)], r * 1.9, BRASS, sides=12)  # tension sleeve
            p.box(e - Vector((0.030, 0.012, 0.024)), e + Vector((0.030, 0.012, 0.012)), IRON, bevel=0.004)
    # Lug for the coupling rod, on the tail side.
    for s in (-1, 1):
        p.box((-0.54, s * 0.026 - 0.006, 0.075), (-0.46, s * 0.026 + 0.006, 0.165), IRON, bevel=0.004)
    p.box((-0.56, -0.140, 0.068), (-0.44, 0.140, 0.084), IRON, bevel=0.003)
    p.cylinder((-0.50, -0.040, 0.135), (-0.50, 0.040, 0.135), 0.010, BRASS, sides=16)
    for s in (-1, 1):  # upper lug on the king post
        p.box((-0.150, s * 0.026 - 0.006, 0.640), (-0.086, s * 0.026 + 0.006, 0.700), IRON, bevel=0.004)
    p.cylinder((-0.128, -0.040, 0.678), (-0.128, 0.040, 0.678), 0.010, BRASS, sides=16)
    # Striking end: a padded paddle with a light bar on both edges, blunt all round.
    limb(p, [(2.80, 0.150, 0.190, 0, -0.012), (2.86, 0.150, 0.180, 0, -0.012), (2.90, 0.110, 0.150, 0, -0.012)], IRON, r=0.18, axis="x")
    limb(p, [(2.88, 0.120, 0.170, 0, -0.012), (2.895, 0.140, 0.196, 0, -0.012), (3.110, 0.140, 0.196, 0, -0.012), *[(3.110 + 0.090 * math.sin(t), 0.140 - 0.110 * (1 - math.cos(t)), 0.196 - 0.130 * (1 - math.cos(t)), 0, -0.012) for t in [math.pi / 2 * k / 9 for k in range(1, 10)]]], "rubber", r=0.45, n=8, axis="x", bevel=0.0)
    for x in (2.95, 3.08):
        limb(p, [(x - 0.014, 0.143, 0.199, 0, -0.012), (x - 0.012, 0.147, 0.203, 0, -0.012), (x + 0.012, 0.147, 0.203, 0, -0.012), (x + 0.014, 0.143, 0.199, 0, -0.012)], CER, r=0.44, n=6, axis="x", bevel=0.0)
    for s in (-1, 1):
        rings = []
        for x in (1.60, 2.78):
            c = (top[s](x) + low[s](x)) / 2 + Vector((0, s * 0.030, 0))
            rings.append([c + Vector((0, s * a, b)) for a, b in ((-0.008, -0.013), (0.006, -0.013), (0.010, 0.0), (0.006, 0.013), (-0.008, 0.013))][::s])
        loft(p, rings, AMBER, bevel=0.001)
        for x in (1.58, 2.00, 2.40, 2.80):
            c = (top[s](x) + low[s](x)) / 2 + Vector((0, s * 0.026, 0))
            p.box(c - Vector((0.016, 0.018, 0.024)), c + Vector((0.016, 0.018, 0.024)), IRON, bevel=0.004)
    # Reach marks on the top of the boom every 10 cm, so the sweep can be read.
    for s in (-1, 1):
        batch(p, INLAY, [(frame(top[s](0.3 + i * 0.1) + Vector((0, 0, 0.0185)), Z), (0.005, 0.030 if i % 5 else 0.036, 0.004)) for i in range(25)])


def weight(p):
    """A millstone cheese of basalt on an iron pin, held by a strap: hangs between the tail plates."""
    prof = [(0.0, -0.100), (0.070, -0.100), (0.250, -0.095), (0.272, -0.088), (0.284, -0.070), (0.287, 0.0), (0.284, 0.070), (0.272, 0.088), (0.250, 0.095), (0.070, 0.100), (0.0, 0.100)]
    ob = turn(p, prof, "tower_basalt", axis=Y, sides=72, smooth=32)
    for v in ob.data.vertices:
        r = Vector((v.co.x, v.co.z))
        if r.length > 0.2:
            k = 1 - 0.014 * abs(noise.noise(v.co * 11)) - 0.05 * max(0, noise.noise(v.co * 19) - 0.32)
            v.co.x, v.co.z = v.co.x * k, v.co.z * k
    turn(p, [(0.270, -0.032), (0.2905, -0.032), (0.293, -0.028), (0.293, 0.028), (0.2905, 0.032), (0.270, 0.032)], IRON, axis=Y, sides=72)
    p.box((-0.045, -0.034, 0.284), (0.045, 0.034, 0.318), IRON, bevel=0.005)
    bolts(p, BRASS, [((x, s * 0.034, 0.302), (0, s, 0)) for x in (-0.022, 0.022) for s in (-1, 1)], r=0.008, h=0.007)
    for s in (-1, 1):
        turn(p, [(0.0, 0.0), (0.078, 0.0), (0.082, 0.004), (0.080, 0.010), (0.046, 0.014), (0.044, 0.024), (0.0, 0.024)], IRON, axis=Y * s, origin=(0, s * 0.097, 0), sides=40)
        dial_marks(p, (0, s * 0.0965, 0), Y * s, Z, 0.236, 36, short=0.022, long=0.044, w=0.005, every=3, mat=INLAY, thick=0.006)
        for k in range(4):  # dressed furrows, as on a millstone
            t = math.radians(45 + 90 * k)
            batch(p, INK, [(frame((0.135 * math.cos(t), s * 0.0988, 0.135 * math.sin(t)), Y * s, (math.cos(t), 0, math.sin(t))), (0.008, 0.080, 0.002))])
    p.cylinder((0, -0.182, 0), (0, 0.182, 0), 0.026, STEEL, sides=28)
    for s in (-1, 1):
        turn(p, [(0.0, 0.0), (0.034, 0.0), (0.038, 0.004), (0.038, 0.012), (0.030, 0.018), (0.0, 0.019)], BRASS, axis=Y * s, origin=(0, s * 0.160, 0), sides=28)


def pawl_ring(p):
    """The weak point: a brass ratchet wheel 46 across with 24 saw teeth, a raised rule and two pull lugs. Lifts 7 cm to open
    and uncovers the amber sleeve on the hub, so the opening shows as movement and light together."""
    n = 24
    teeth = []
    for k in range(n):
        a = math.tau * k / n
        teeth += [(0.200 * math.cos(a), 0.200 * math.sin(a)), (0.230 * math.cos(a + 0.030), 0.230 * math.sin(a + 0.030)), (0.226 * math.cos(a + 0.075), 0.226 * math.sin(a + 0.075))]
    p.extrude(teeth, 0.030, BRASS, plane="xy", at=0.0, bevel=0.002, smooth=30, holes=[circle(0, 0, 0.122, 56)])
    turn(p, [(0.120, -0.006), (0.176, -0.006), (0.180, 0.0), (0.180, 0.036), (0.176, 0.042), (0.150, 0.046), (0.146, 0.074), (0.140, 0.080), (0.124, 0.080), (0.120, 0.074)], BRASS, sides=72, smooth=30)
    dial_marks(p, (0, 0, 0.0305), Z, Y, 0.1965, 48, short=0.008, long=0.013, w=0.0025, every=4, mat=INK, thick=0.0014)
    turn(p, [(0.1470, 0.054), (0.1496, 0.054), (0.1496, 0.064), (0.1470, 0.064)], INK, sides=64)
    for k in range(3):  # spring posts on which the ring rides
        t = math.tau * (k + 0.25) / 3
        c = Vector((0.162 * math.cos(t), 0.162 * math.sin(t), 0))
        turn(p, [(0.0, 0.040), (0.0125, 0.040), (0.0125, 0.072), (0.010, 0.076), (0.0, 0.077)], STEEL, origin=c, sides=20)
    for s in (-1, 1):  # pull lugs with an eye
        ring = [(s * 0.156 + 0.0, 0.026 * math.cos(t), 0.082 + 0.024 * math.sin(t)) for t in [math.tau * k / 28 for k in range(28)]]
        p.tube(ring, 0.0070, BRASS, sides=10, closed=True)


ROD = 0.6582


def rod(p):
    """Two forged eyes, a brass turnbuckle, a bone-white band where it should be struck. Lower eye at the pivot, points to +Z."""
    for z in (0.0, ROD):
        turn(p, [(0.0115, -0.018), (0.026, -0.018), (0.029, -0.014), (0.029, 0.014), (0.026, 0.018), (0.0115, 0.018)], STEEL, axis=Y, origin=(0, 0, z), sides=32)
    limb(p, [(0.024, 0.030, 0.024), (0.060, 0.022, 0.022), (0.215, 0.022, 0.022)], STEEL, r=0.49, bevel=0.0)
    limb(p, [(0.375, 0.022, 0.022), (ROD - 0.060, 0.022, 0.022), (ROD - 0.024, 0.030, 0.024)], STEEL, r=0.49, bevel=0.0)
    for s in (-1, 1):
        p.box((s * 0.017 - 0.005, -0.012, 0.215), (s * 0.017 + 0.005, 0.012, 0.375), BRASS, bevel=0.003, grain="z")
    for z in (0.200, 0.368):
        p.cylinder((0, 0, z), (0, 0, z + 0.022), 0.024, BRASS, sides=6, bevel=0.003)
    p.cylinder((0, 0, 0.21), (0, 0, 0.255), 0.009, STEEL, sides=16)
    p.cylinder((0, 0, 0.335), (0, 0, 0.38), 0.009, STEEL, sides=16)
    p.cylinder((0, 0, 0.105), (0, 0, 0.165), 0.0145, CER, sides=28)
    p.cylinder((0, 0, 0.425), (0, 0, 0.485), 0.0145, "tower_band", sides=28)


piece("kit.opponent.pylon_base", replaces="new", pivot="floor, centre; mast axis Z", size="120 x 120 x 340")(base)
piece("kit.opponent.pylon_disc", replaces="new", pivot="disc centre on the mast axis", reuse="3, scaled 0.90; each may ring by lifting up to 5 cm inside the cage", size="90 across")(disc)
piece("kit.opponent.pylon_arm", replaces="new", pivot="mast axis at 120 above the floor; turns about Z, points to +X", sweep_radius_cm=320, strike_band_cm=[106, 128])(arm)
piece("kit.opponent.pylon_weight", replaces="new", pivot="pin centre, axis Y; hangs in the tail plates", size="58 across, 20 thick")(weight)
piece("kit.opponent.pylon_pawl_ring", replaces="new", pivot="mast axis, underside of the ring; lifts +7 cm along Z to open", weak_point="ring 46 across")(pawl_ring)
piece("kit.opponent.pylon_coupling_rod", replaces="new", pivot="lower eye, hinge axis Y, points to +Z", next_joint_cm=[0, 0, 65.82])(rod)

PYLON_PARTS = dict(pylon_base=base, pylon_disc=disc, pylon_arm=arm, pylon_weight=weight, pylon_pawl_ring=pawl_ring, pylon_coupling_rod=rod)


@piece("kit.opponent.pylon_assembled", replaces="new", front="any", pivot="floor, centre", preview_only=True, sweep_radius_cm=320,
       axes="as kit.opponent.sentinel_assembled", joints=joints(PYLON))
def _(p):
    assemble(p, PYLON, PYLON_PARTS)
