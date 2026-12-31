"""The practice hall's first mock-ups and gear. This file: the Chalk Runner. kit_practice_b.py: the Slate Ram. kit_practice_c.py: the Old
Roller. kit_practice_d.py: padded bamboo and lens lamp. kit_practice_motion.py: how they move. kit_practice_scene.py: pictures and
the openable file.

A mock-up is an object: slate, chalk, bamboo, canvas, rope and iron, with no face and nothing that bleeds. Every moving part is its own
mesh with the pivot on its joint; limbs hang along -Z, hinge axis X, front -Y. RUNNER is the joint table: (part, parent joint, place in
the parent in metres, rest rotation in degrees)."""
import math

from mathutils import Matrix, Vector

from kit_practice_lib import (BAMBOO, BRASS, CANVAS, CHALK, EDGE, IRON, LEATHER, POLISH, ROPE, RUST, SLATE, X, Y, Z, assemble, at, bamboo, bar, bolts, chalk, cloth, hoop,
                              joints, lash, loft, mirrored, pin, place, reach, slate, strands, turn)
from pwkit import piece

HIP = (0.0, 0.10, 0.70)
L_THIGH, L_SHIN, L_FOOT = 0.34, 0.36, 0.24
HALF_HIP = 0.232                                                                 # hips stand wide, so that a lifted knee passes beside the ribs
TOE_Z = 0.049                                                                   # the ball of the foot stands this high
FOOT_LEAN = -32.0                                                               # the long foot leans forward this much at rest


# ------------------------------------------------------------ body
def runner_body(p):
    """A cage of iron and split bamboo packed with sticks of chalk, slates laced over the back, canvas under the belly."""
    spine = [(0, 0.44, 0.035), (0, 0.30, 0.105), (0, 0.12, 0.165), (0, -0.08, 0.200), (0, -0.28, 0.180), (0, -0.42, 0.125), (0, -0.50, 0.090)]
    bar(p, spine, 0.052, 0.024, up=(1, 0, 0))
    keel = [(0, 0.30, -0.075), (0, 0.10, -0.150), (0, -0.12, -0.175), (0, -0.32, -0.125), (0, -0.48, -0.020), (0, -0.50, 0.080)]
    bar(p, keel, 0.034, 0.016, up=(1, 0, 0))
    hoops = ((0.300, 0.100, 0.095, 0.010, IRON), (0.150, 0.150, 0.150, 0.0, BAMBOO), (-0.010, 0.180, 0.180, 0.010, IRON), (-0.170, 0.178, 0.178, 0.018, BAMBOO), (-0.320, 0.140, 0.146, 0.026, IRON))
    for y, rx, rz, cz, mat in hoops:
        hoop(p, (0, y, cz), rx, rz, 0.034 if mat == IRON else 0.028, 0.009, mat)
        for a in (90, -90):
            q = Vector((rx * math.cos(math.radians(a)), y, cz + rz * math.sin(math.radians(a)))) * 1.0
            bolts(p, BRASS if mat == IRON else IRON, [(q + Vector((s * 0.013, 0, 0.0095 if a > 0 else -0.0095)), (0, 0, 1 if a > 0 else -1)) for s in (-1, 1)], r=0.0055, h=0.005)
    # The charge: sticks as thick as a wrist, some cracked off short, their broken ends crowding forward.
    k = 0
    for ring, count in ((0.0, 1), (0.072, 6), (0.128, 11)):
        for i in range(count):
            a = math.tau * (i + 0.4 * (ring > 0.1)) / count
            x, z = ring * math.cos(a), 0.012 + ring * math.sin(a)
            r = p.rng.uniform(0.029, 0.036)
            back = 0.33 - 1.1 * ring + p.rng.uniform(-0.05, 0.03)
            front = -0.44 + 0.9 * ring * 0.5 + p.rng.uniform(-0.05, 0.05)
            if k % 7 == 3:                                                      # one in seven has snapped: two pieces, not quite in line
                cut = p.rng.uniform(-0.12, 0.10)
                chalk(p, (x, back, z), (x * 1.01, cut + 0.012, z), r)
                chalk(p, (x * 1.03, front, z * 1.02), (x, cut - 0.008, z), r)
            else:
                chalk(p, (x, back, z), (x * 0.90, front, z * 0.90 + 0.004), r)
            k += 1
    # Slates over the back, laid like a roof from tail to neck, each hung from the spine by two bolts.
    for s in (-1, 1):
        for i, (y, w, h, lean) in enumerate(((0.225, 0.20, 0.16, 34), (0.075, 0.22, 0.21, 40), (-0.090, 0.23, 0.24, 42), (-0.255, 0.21, 0.21, 38))):
            z = (0.140, 0.188, 0.212, 0.196)[i]
            pts = [(0.0, -w / 2), (0.0, w / 2), (h * 0.62, w / 2 + 0.010), (h * p.rng.uniform(0.92, 1.05), w * 0.18), (h * p.rng.uniform(0.80, 0.95), -w * 0.30), (h * 0.5, -w / 2 - 0.006)]
            m = Matrix.Translation((s * 0.020, y, z)) @ Matrix.Diagonal((s, 1, 1, 1)) @ at(0, 0, 0, 0, lean + p.rng.uniform(-3, 3), 0) @ at(0, 0, 0, -9 + p.rng.uniform(-2, 2), 0, p.rng.uniform(-4, 4))
            slate(p, pts, 0.017, m, bite=0.011, flakes=1)
            bolts(p, IRON, [(m @ Vector((0.022, d, 0.0088)), m.to_3x3() @ Z) for d in (-0.05, 0.05)], r=0.0075, h=0.007)
    # Canvas sling laced under the belly, stained by dust, with an eyeleted hem.
    def sling(u, v):
        a = math.radians(202 + 136 * u)
        y = 0.27 - 0.56 * v
        r = 0.128 + 0.066 * math.sin(math.pi * min(1, max(0, (0.34 - y) / 0.72))) + 0.004 * math.sin(v * 24) * math.sin(math.pi * u)
        return (r * math.cos(a), y, 0.010 + r * math.sin(a) - 0.006)
    cloth(p, sling, 26, 24, (0.42, 0.56))
    for e in (0.0, 1.0):
        strands(p, [[sling(e, j / 30) for j in range(31)]], 0.0055, CANVAS, sides=8)
        pts = []
        for j in range(15):
            q = Vector(sling(e, (j + 0.5) / 15))
            pts += [q, Vector((q.x * 1.06, q.y - 0.010, q.z + 0.085 + 0.01 * (j % 2)))]
        strands(p, [pts], 0.0030, ROPE, sides=6)
    # Hip axle and shoulder pins, polished where the legs turn; a collar for the prow and a socket for the tail.
    pin(p, HALF_HIP + 0.034, 0.024, (0, 0, 0), POLISH, IRON)
    for s in (-1, 1):
        bar(p, [(s * 0.168, 0.0, 0.0), (s * 0.158, 0.030, 0.085), (s * 0.060, 0.060, 0.176)], 0.040, 0.018, up=(0, 1, 0))
        bar(p, [(s * 0.168, 0.0, -0.005), (s * 0.145, 0.040, -0.085), (s * 0.040, 0.075, -0.150)], 0.036, 0.016, up=(0, 1, 0))
        bar(p, [(s * 0.030, -0.300, 0.176), (s * 0.120, -0.325, 0.130), (s * 0.166, -0.355, 0.075), (s * 0.170, -0.392, 0.030)], 0.040, 0.018, up=(0, 1, 0))
        pin(p, 0.022, 0.018, (s * 0.186, -0.385, 0.030), IRON, BRASS)
    turn(p, [(0.0, 0.0), (0.062, 0.0), (0.070, 0.008), (0.070, 0.034), (0.050, 0.048), (0.0, 0.048)], IRON, axis=(0, -1, 0.10), origin=(0, -0.462, 0.090), sides=10, smooth=25)
    turn(p, [(0.0, 0.0), (0.046, 0.0), (0.052, 0.006), (0.052, 0.040), (0.0, 0.040)], IRON, axis=(0, 1, 0), origin=(0, 0.405, 0.040), sides=10, smooth=25)
    lash(p, (0, 0.300, 0.108), (0, 0.390, 0.062), 0.034)


# ------------------------------------------------------------ prow
def runner_prow(p):
    """The part that hits: an axe of slate on edge between two swept cheeks, with a row of chalk splinters under it. No face."""
    axe = [(0.03, 0.085), (-0.10, 0.185), (-0.27, 0.150), (-0.45, 0.015), (-0.565, -0.135), (-0.41, -0.118), (-0.26, -0.150), (-0.10, -0.135), (0.02, -0.075)]
    yz = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # a plate's (x, y, z) becomes (y, z, x)
    slate(p, axe, 0.052, yz, bite=0.009, flakes=2, step=0.013)
    for s in (-1, 1):
        for k, (yaw, grow, out, drop) in enumerate(((15, 1.0, 0.034, 0.0), (30, 0.74, 0.060, -0.020))):
            cheek = [(0.05, 0.070), (-0.08, 0.150), (-0.24, 0.085), (-0.42, -0.075), (-0.28, -0.085), (-0.16, -0.130), (0.03, -0.095)]
            pts = [(a * grow, b * grow) for a, b in cheek]
            m = at(s * out, 0.012 * k, drop) @ at(0, 0, 0, 0, s * (7 + 5 * k), 0) @ at(0, 0, 0, 0, 0, -s * yaw) @ yz
            slate(p, pts, 0.026 - 0.004 * k, m, bite=0.011, flakes=1, step=0.015)
    # Splinters of chalk wedged along the lower edge, pointing at whoever stands in front.
    for s in (-1, 1):
        for i in range(6):
            t = i / 5
            root = Vector((s * (0.050 + 0.030 * (1 - t)), -0.05 - 0.27 * t, -0.088 - 0.010 * t))
            tip = root + Vector((s * 0.012, -0.070 - 0.02 * p.rng.random(), -0.070 - 0.035 * p.rng.random() - 0.02 * (i % 2)))
            chalk(p, root, tip, 0.0165, 0.0035, "spike", sides=9)
        bar(p, [(s * 0.090, 0.030, -0.075), (s * 0.090, -0.14, -0.090), (s * 0.056, -0.335, -0.104)], 0.026, 0.012, up=(0, 0, 1))
    # Iron: a stirrup that clamps the plates, two through-bolts, and the neck boss.
    for y, z0, z1 in ((-0.045, -0.115, 0.150), (-0.160, -0.120, 0.150)):
        for s in (-1, 1):
            bar(p, [(s * 0.100, y, z0), (s * 0.112, y, 0.0), (s * 0.075, y, z1 - 0.02), (s * 0.010, y, z1 + 0.036)], 0.034, 0.011, up=(0, 1, 0))
        turn(p, [(0.0, -0.140), (0.009, -0.140), (0.009, 0.140), (0.0, 0.140)], POLISH, axis=X, origin=(0, y, 0.030), sides=16)
        bolts(p, IRON, [(Vector((s * 0.118, y, 0.030)), X * s) for s in (-1, 1)], r=0.015, h=0.016)
    turn(p, [(0.0, -0.030), (0.052, -0.030), (0.058, -0.020), (0.058, 0.026), (0.040, 0.040), (0.0, 0.040)], IRON, axis=(0, -1, 0), sides=10, smooth=25)
    lash(p, (0, 0.010, 0.0), (0, 0.046, 0.0), 0.058, cord=0.004)


def runner_crest(p):
    """A comb of seven chalk spikes on a hinge along the back (the +X side). It lies back while it runs and stands up as a warning."""
    bar(p, [(0, 0.175, -0.030), (0, 0.0, 0.0), (0, -0.175, -0.008)], 0.030, 0.026, up=(1, 0, 0))
    for i in range(7):
        t = i / 6
        y = 0.150 - 0.300 * t
        z = -0.028 + 0.028 * math.sin(math.pi * (0.30 + 0.65 * t))
        long = 0.235 + 0.165 * math.sin(math.pi * (0.18 + 0.72 * t)) + p.rng.uniform(-0.025, 0.025)
        d = Vector((0.20 + 0.05 * p.rng.uniform(-1, 1), 0.86 - 0.18 * t, 0.42 + 0.30 * t)).normalized()
        q = Vector((0, y, z))
        chalk(p, q - d * 0.010, q + d * long, 0.0200 - 0.002 * (i % 2), 0.0030, "spike", sides=10)
        turn(p, [(0.018, -0.006), (0.0255, -0.006), (0.0265, 0.0), (0.0240, 0.030), (0.0195, 0.032)], IRON, axis=d, origin=q, sides=12)
    for y in (-0.10, 0.10):
        turn(p, [(0.0, -0.016), (0.012, -0.016), (0.012, 0.016), (0.0, 0.016)], POLISH, axis=Y, origin=(0, y, -0.016), sides=16)


# ------------------------------------------------------------ tail
def runner_tail_a(p):
    """Three culms lashed together, stiff and springy."""
    for k in range(3):
        a = math.radians(90 + 120 * k)
        bamboo(p, (0.022 * math.cos(a), 0.0, 0.022 * math.sin(a)), (0.016 * math.cos(a + 0.5), 0.46, 0.016 * math.sin(a + 0.5)), 0.0185, bend=0.004 * (k - 1))
    for y in (0.045, 0.240, 0.415):
        lash(p, (0, y - 0.022, 0), (0, y + 0.022, 0), 0.040 - 0.010 * y, cord=0.0036)
    turn(p, [(0.0, -0.030), (0.040, -0.030), (0.046, -0.022), (0.046, 0.020), (0.0, 0.020)], IRON, axis=Y, sides=10, smooth=25)


def runner_tail_b(p):
    """One long culm with a slate rudder let into its split end."""
    bamboo(p, (0, -0.045, 0), (0, 0.40, 0.012), 0.0165, bend=0.006, taper=0.82)
    lash(p, (0, 0.285, 0.008), (0, 0.375, 0.011), 0.0160, cord=0.0030)
    lash(p, (0, -0.030, 0), (0, 0.020, 0), 0.0175, cord=0.0034)
    yz = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    slate(p, [(0.30, -0.012), (0.36, -0.080), (0.53, -0.120), (0.475, 0.010), (0.585, 0.165), (0.40, 0.105), (0.31, 0.030)], 0.014, yz, bite=0.008, flakes=1, step=0.013)


# ------------------------------------------------------------ legs and arms
def runner_thigh(p):
    L = L_THIGH
    for s in (-1, 1):
        bar(p, [(s * 0.030, 0, 0.022), (s * 0.034, -0.006, -L * 0.45), (s * 0.026, 0, -L - 0.022)], 0.050, 0.012, up=(0, 1, 0), taper=0.78)
    pin(p, 0.036, 0.022, (0, 0, 0), POLISH, IRON)
    pin(p, 0.034, 0.016, (0, 0, -L), POLISH, BRASS)
    bamboo(p, (0, 0.0, -0.030), (0, 0.0, -L + 0.026), 0.019)
    # A rope tendon behind and a slate guard in front.
    strands(p, [[(x, 0.030 + 0.010 * math.sin(math.pi * t), -0.02 - (L - 0.02) * t) for t in [i / 14 for i in range(15)]] for x in (-0.012, 0.0, 0.012)], 0.0056, ROPE, sides=8)
    slate(p, [(-0.045, 0.02), (0.045, 0.02), (0.058, -0.10), (0.034, -0.225), (-0.010, -0.285), (-0.045, -0.20), (-0.060, -0.09)], 0.018, Matrix.Translation((0, -0.036, 0.0)) @ at(0, 0, 0, 94, 0, 0), bite=0.009, flakes=1, step=0.013)
    for z in (-0.060, -0.190):
        hoop(p, (0, -0.004, z), 0.048, 0.036, 0.022, 0.005, LEATHER, n=28, normal=(0, 0, 1), squash=0.7)


def runner_shin(p):
    L = L_SHIN
    for s in (-1, 1):
        bamboo(p, (s * 0.013, 0, 0.0), (s * 0.010, 0.0, -L + 0.018), 0.0150, bend=s * 0.003)
        bar(p, [(s * 0.022, 0, 0.026), (s * 0.026, 0, -0.060)], 0.040, 0.008, up=(0, 1, 0))
        bar(p, [(s * 0.020, 0, -L + 0.075), (s * 0.024, 0, -L - 0.018)], 0.034, 0.008, up=(0, 1, 0))
    for z in (-0.050, -0.165, -L + 0.058):
        lash(p, (0, 0, z - 0.017), (0, 0, z + 0.017), 0.0285, cord=0.0030)
    pin(p, 0.030, 0.014, (0, 0, -L), POLISH, BRASS)
    slate(p, [(-0.030, -0.035), (0.030, -0.035), (0.040, -0.13), (0.016, -0.30), (-0.004, -0.335), (-0.022, -0.26), (-0.040, -0.12)], 0.015, Matrix.Translation((0, -0.026, 0.0)) @ at(0, 0, 0, 91, 0, 0), bite=0.007, flakes=1, step=0.012)
    strands(p, [[(x, 0.024 + 0.008 * math.sin(math.pi * t), -0.03 - (L - 0.05) * t) for t in [i / 14 for i in range(15)]] for x in (-0.007, 0.007)], 0.0050, ROPE, sides=8)


def runner_foot(p):
    """The long foot: an iron fork. The ball of the foot is the end of the bone."""
    L = L_FOOT
    for s in (-1, 1):
        bar(p, [(s * 0.012, 0, 0.018), (s * 0.018, 0, -L * 0.5), (s * 0.030, 0, -L)], 0.040, 0.010, up=(0, 1, 0), taper=0.8)
    turn(p, [(0.0, -0.014), (0.024, -0.014), (0.024, 0.014), (0.0, 0.014)], IRON, axis=X, sides=20)


def runner_talons(p):
    """Three slate talons and a spur on the toe axle. They stay flat on the floor while the foot rolls over them."""
    turn(p, [(0.0, -0.050), (0.020, -0.050), (0.023, -0.044), (0.023, 0.044), (0.020, 0.050), (0.0, 0.050)], IRON, axis=X, sides=24)
    for yaw, long, wide in ((-24, 0.170, 0.050), (24, 0.170, 0.050), (0, 0.205, 0.056)):
        q = [(-wide / 2, 0.010), (wide / 2, 0.010), (wide * 0.52, -long * 0.45), (wide * 0.08, -long), (-wide * 0.10, -long * 0.98), (-wide * 0.54, -long * 0.42)]
        m = at(math.sin(math.radians(yaw)) * 0.040, 0, -0.0215 - (0.0 if yaw else -0.004), 5 if yaw else 6, 0, yaw)
        slate(p, q, 0.021, m, bite=0.004, flakes=1, step=0.011)
        bar(p, [m @ Vector((0, 0.016, 0.013)), m @ Vector((0, -long * 0.38, 0.0135))], 0.020, 0.007, up=(1, 0, 0))
        bolts(p, IRON, [(m @ Vector((0, -long * 0.30, 0.0165)), (0, 0, 1))], r=0.0065, h=0.006)
    slate(p, [(-0.018, -0.004), (0.018, -0.004), (0.014, 0.060), (0.0, 0.098), (-0.014, 0.058)], 0.018, at(0, 0, -0.0235, -4, 0, 0), bite=0.003, flakes=1, step=0.010)


def runner_arm(p):
    """Upper arm of the +X side; the blade hangs from its end."""
    L = 0.23
    for s in (-1, 1):
        bar(p, [(s * 0.016, 0, 0.016), (s * 0.018, 0, -L - 0.014)], 0.036, 0.009, up=(0, 1, 0), taper=0.85)
    bamboo(p, (0, 0, -0.014), (0, 0, -L + 0.014), 0.0135)
    pin(p, 0.024, 0.014, (0, 0, -L), POLISH, BRASS)
    lash(p, (0, 0, -0.135), (0, 0, -0.095), 0.0245, cord=0.003)


def runner_blade(p):
    """A sickle of slate riveted to an iron back. Its edge looks forward."""
    yz = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    back = [(0.030 - 0.150 * math.sin(math.pi * t * 0.62) * t - 0.02 * t, 0.030 - 0.50 * t) for t in [i / 10 for i in range(11)]]
    edge = [(a - 0.078 * math.sin(math.pi * min(1, 0.22 + 0.78 * (i / 10))) - 0.006, b + 0.010) for i, (a, b) in enumerate(back)]
    slate(p, back + edge[::-1][1:], 0.017, yz, bite=0.006, flakes=1, step=0.012)
    for s in (-1, 1):
        bar(p, [(s * 0.011, a - 0.010, b) for a, b in back[:8]], 0.026, 0.006, up=(0, 1, 0), taper=0.55)
    bolts(p, BRASS, [(Vector((s * 0.0135, back[i][0] - 0.010, back[i][1])), X * s) for i in (2, 4, 6) for s in (-1, 1)], r=0.0060, h=0.005)
    turn(p, [(0.0, -0.013), (0.026, -0.013), (0.026, 0.013), (0.0, 0.013)], IRON, axis=X, sides=24)


# ------------------------------------------------------------ the whole
def _legs():
    foot = math.radians(-FOOT_LEAN)
    out = {}
    for name, s, dy in (("r", -1, -0.03), ("l", 1, 0.11)):
        ball = (HIP[1] + dy, TOE_Z)
        ankle = (ball[0] + L_FOOT * math.sin(foot), ball[1] + L_FOOT * math.cos(foot))
        a, b = reach((HIP[1], HIP[2]), ankle, L_THIGH, L_SHIN)
        out[f"hip_{name}"] = ("runner_thigh", "body", (s * HALF_HIP, 0, 0), (a, 0, 0))
        out[f"knee_{name}"] = ("runner_shin", f"hip_{name}", (0, 0, -L_THIGH), (b, 0, 0))
        out[f"ankle_{name}"] = ("runner_foot", f"knee_{name}", (0, 0, -L_SHIN), (FOOT_LEAN - a - b, 0, 0))
        out[f"toe_{name}"] = ("runner_talons", f"ankle_{name}", (0, 0, -L_FOOT), (-FOOT_LEAN, 0, 0))
    return out


RUNNER = {"root": (None, None, (0, 0, 0), (0, 0, 0)), "body": ("runner_body", "root", HIP, (0, 0, 0)), **_legs()}
RUNNER.update({
    "prow": ("runner_prow", "body", (0, -0.505, 0.095), (-6, 0, 0)),
    "crest_l": ("runner_crest_l", "body", (0.050, -0.060, 0.222), (0, 14, 0)),
    "crest_r": ("runner_crest_r", "body", (-0.050, -0.060, 0.222), (0, -14, 0)),
    "tail_a": ("runner_tail_a", "body", (0, 0.440, 0.040), (12, 0, 0)),
    "tail_b": ("runner_tail_b", "tail_a", (0, 0.455, 0.0), (-20, 0, 0)),
    "shoulder_l": ("runner_arm", "body", (0.222, -0.385, 0.030), (-24, -12, 0)),
    "shoulder_r": ("runner_arm", "body", (-0.222, -0.385, 0.030), (-30, 12, 0)),
    "blade_l": ("runner_blade", "shoulder_l", (0, 0, -0.23), (-40, 0, 0)),
    "blade_r": ("runner_blade", "shoulder_r", (0, 0, -0.23), (-32, 0, 0)),
})
RUNNER_PARTS = dict(runner_body=runner_body, runner_prow=runner_prow, runner_crest_l=runner_crest, runner_crest_r=mirrored(runner_crest), runner_tail_a=runner_tail_a, runner_tail_b=runner_tail_b,
                    runner_thigh=runner_thigh, runner_shin=runner_shin, runner_foot=runner_foot, runner_talons=runner_talons, runner_arm=runner_arm, runner_blade=runner_blade)
PIVOTS = {
    "runner_body": "middle of the hip axle, 70 above the floor", "runner_prow": "neck boss; nods about X, plates run to -Y",
    "runner_crest_l": "hinge along Y on the back, left side; +ry lies it down, -ry stands it up", "runner_crest_r": "as crest_l, mirrored",
    "runner_tail_a": "socket behind the hips; runs to +Y", "runner_tail_b": "end of tail_a; runs to +Y",
    "runner_thigh": "hip; hangs to -Z, hinge X; both sides", "runner_shin": "knee; hangs to -Z, hinge X; both sides",
    "runner_foot": "ankle; hangs to -Z, hinge X; both sides", "runner_talons": "toe axle, 5 above the floor; hinge X; both sides", "runner_arm": "shoulder; hangs to -Z, hinge X; both sides",
    "runner_blade": "elbow; hangs to -Z, hinge X; both sides",
}
for _n, _f in RUNNER_PARTS.items():
    piece("kit.practice." + _n, front="-Y", pivot=PIVOTS[_n])(_f)


@piece("kit.practice.runner_assembled", front="-Y", pivot="floor under the hips", preview_only=True, joints=joints(RUNNER),
       axes="Blender space, right-handed, Z up, front -Y; Unreal flips Y. Rotations are XYZ Euler in degrees in the parent's frame")
def _(p):
    assemble(p, RUNNER, RUNNER_PARTS)
