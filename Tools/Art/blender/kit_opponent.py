"""The ridge sentinel: a surveying instrument given legs. Rigid parts with their pivots at the joints, plus one assembled copy.

Every limb part is modelled hanging straight down (-Z) from its joint, hinge axis X, outward side to -Y. The table SENTINEL is the
rest pose; joints() turns it into numbers for the game. +rx swings a hanging limb to +Y (backwards), rz turns it about the vertical.
The machine faces -Y, so its right side, with the arm and the brass latch, is -X."""
import math

from mathutils import Euler, Matrix, Vector

from kit_school_lib import bent, circle, pipe
from kit_tower_lib import (arc_shell, batch, bolts, column, dial_marks, frame, gather,
                           limb, loft, marks, place, ring_marks, scale_marks, turn)
from pwkit import piece

CER, STEEL, DARK, INK, AMBER, LENS, BRASS, STONE = ("tower_ceramic", "tower_steel", "tower_steel_dark", "tower_ink", "tower_amber", "tower_lens", "brass", "tower_basalt")
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

HIP_R, HIP_Z, KNEE_R, KNEE_Z = 0.190, 0.905, 0.352, 0.650  # leg joints: distance from the axis, height above the floor
L_UP = math.hypot(KNEE_R - HIP_R, HIP_Z - KNEE_Z)
LEAN = math.degrees(math.atan2(KNEE_R - HIP_R, HIP_Z - KNEE_Z))
L_ARM, L_FORE = 0.52, 0.52  # one long arm

# joint: (part, parent joint, position in the parent joint's frame in metres, rotation in degrees)
SENTINEL = {
    "root": (None, None, (0, 0, 0), (0, 0, 0)),
    "base": ("sentinel_base", "root", (0, 0, 0.930), (0, 0, 0)),
}
for _i, _a in enumerate((-60, 60, 180)):  # two feet forward, one behind
    SENTINEL[f"hip_{_i + 1}"] = ("sentinel_leg_upper", "base", (HIP_R * math.sin(math.radians(_a)), -HIP_R * math.cos(math.radians(_a)), HIP_Z - 0.930), (-LEAN, 0, _a))
    SENTINEL[f"knee_{_i + 1}"] = ("sentinel_leg_lower", f"hip_{_i + 1}", (0, 0, -L_UP), (LEAN, 0, 0))
SENTINEL.update({
    "torso": ("sentinel_torso", "base", (0, 0, 0.050), (0, 0, 0)),
    "hood": ("sentinel_hood_round", "torso", (0, 0, 0.850), (6, 0, 0)),
    "shoulder": ("sentinel_arm_upper", "torso", (-0.335, 0, 0.440), (30, 0, 0)),
    "latch": ("sentinel_latch", "shoulder", (0, 0, 0), (0, 0, 0)),
    "elbow": ("sentinel_arm_lower", "shoulder", (0, 0, -L_ARM), (-118, 0, 0)),
    "wrist": ("sentinel_baton", "elbow", (0, 0, -L_FORE), (126, 10, 0)),
})


def local(row):
    return Matrix.Translation(Vector(row[2])) @ Euler([math.radians(a) for a in row[3]], "XYZ").to_matrix().to_4x4()


def world(table, name):
    row = table[name]
    return local(row) if row[1] is None else world(table, row[1]) @ local(row)


def joints(table, family="kit.opponent."):
    """The rest pose as plain data, in centimetres and degrees, for the piece info."""
    out = {}
    for name, row in table.items():
        w = world(table, name).translation
        out[name] = dict(part=family + row[0] if row[0] else None, parent=row[1], in_parent_cm=[round(c * 100, 2) for c in row[2]],
                         rest_rot_deg=[round(c, 2) for c in row[3]], on_floor_frame_cm=[round(c * 100, 2) for c in w])
        if len(row) > 4:
            out[name]["scale"] = row[4]
    return out


def shell(p, fn, matrix=None):
    n = len(p.objects)
    fn(p)
    if matrix is not None:
        place(p, n, matrix)


def knuckle(p, r, half, mat=STEEL, cap=BRASS, at=(0, 0, 0)):
    """A hinge barrel on the X axis with a turned cap at each end."""
    at = Vector(at)
    turn(p, [(0.0, -half), (r * 0.92, -half), (r, -half + 0.004), (r, half - 0.004), (r * 0.92, half), (0.0, half)], mat, axis=X, origin=at, sides=32)
    for s in (-1, 1):
        turn(p, [(0.0, 0.007), (r * 0.40, 0.007), (r * 0.46, 0.004), (r * 0.60, 0.0035), (r * 0.64, 0.0), (0.0, -0.002)], cap, axis=X * s, origin=at + X * s * half, sides=24)


# ------------------------------------------------------------ legs
def leg_upper(p):
    n = len(p.objects)
    knuckle(p, 0.034, 0.034)
    limb(p, [(-0.004, 0.048, 0.050), (-0.040, 0.046, 0.058), (-0.150, 0.042, 0.052), (-L_UP + 0.060, 0.044, 0.046), (-L_UP + 0.030, 0.050, 0.040)], DARK, r=0.25)
    # A shield of ceramic on the outer side, held off the beam by two spacers.
    sh = limb(p, [(-0.012, 0.060, 0.020, 0, -0.046), (-0.030, 0.088, 0.034, 0, -0.050), (-0.120, 0.098, 0.044, 0, -0.056), (-0.215, 0.086, 0.036, 0, -0.050), (-0.250, 0.060, 0.022, 0, -0.044)], CER, r=0.48, bevel=0.002, bow=0.02)
    scale_marks(p, sh, (0.012, -0.2, -0.045), (0.012, -0.2, -0.205), Y, X, 17, short=0.012, long=0.024)
    bolts(p, STEEL, [((0, -0.0755, -0.062), (0, -1, 0.1)), ((0, -0.0715, -0.225), (0, -1, -0.2))], r=0.0075, h=0.005)
    # Damper behind the beam.
    p.cylinder((0, 0.046, -0.030), (0, 0.052, -0.150), 0.0135, STEEL, sides=20)
    p.cylinder((0, 0.052, -0.148), (0, 0.040, -0.262), 0.0075, "tower_bronze", sides=16)
    for z, y in ((-0.028, 0.040), (-0.262, 0.034)):
        p.cylinder((-0.018, y + 0.006, z), (0.018, y + 0.006, z), 0.010, DARK, sides=18)
    for s in (-1, 1):  # fork round the knee
        a, b = sorted((s * 0.036, s * 0.048))
        out = [(-0.024, -L_UP + 0.085), (0.024, -L_UP + 0.085), *[(0.041 * math.cos(t), -L_UP + 0.041 * math.sin(t)) for t in [-math.pi * k / 14 for k in range(15)]]]
        p.extrude(out, b - a, DARK, plane="yz", at=a, bevel=0.0025)
        turn(p, [(0.0, 0.009), (0.017, 0.009), (0.020, 0.006), (0.022, 0.0), (0.0, -0.001)], BRASS, axis=X * s, origin=(s * 0.048, 0, -L_UP), sides=24)
    return n


def leg_lower(p):
    knuckle(p, 0.038, 0.0335, cap=DARK)
    sh = limb(p, [(-0.010, 0.058, 0.052, 0, 0.0), (-0.045, 0.074, 0.084, 0, -0.012), (-0.120, 0.078, 0.092, 0, -0.018), (-0.220, 0.064, 0.074, 0, -0.012), (-0.318, 0.052, 0.054, 0, -0.002)], CER, r=0.46, bevel=0.002)
    scale_marks(p, sh, (0.004, -0.2, -0.075), (0.004, -0.2, -0.295), Y, X, 23, short=0.009, long=0.018)
    for s in (-1, 1):
        bolts(p, STEEL, [((s * 0.0385, -0.018, -0.120), X * s)], r=0.0068, h=0.005)
    turn(p, [(0.020, -0.318), (0.031, -0.318), (0.034, -0.323), (0.034, -0.342), (0.031, -0.347), (0.020, -0.347)], DARK, sides=32)
    p.cylinder((0.034, 0, -0.3325), (0.060, 0, -0.3325), 0.0065, STEEL, sides=12)
    turn(p, [(0.0, 0.0), (0.011, 0.0), (0.0125, 0.003), (0.0125, 0.010), (0.011, 0.013), (0.0, 0.013)], BRASS, axis=X, origin=(0.056, 0, -0.3325), sides=12)
    tube = p.cylinder((0, 0, -0.345), (0, 0, -0.60), 0.0215, STEEL, sides=32)
    ring_marks(p, tube, -0.400, 12, reach=0.1, short=0.008, long=0.016, every=3)
    # The weight: one hexagon drum of basalt, the same stone as the ridge, in two steel straps.
    hexa = [Vector((0.112 * math.cos(math.pi / 6 + k * math.pi / 3), 0.112 * math.sin(math.pi / 6 + k * math.pi / 3))) for k in range(6)]
    bm = column(hexa, -0.602, -0.425, 23.0, rough=0.004, chip=0.012, gap=0.001)
    gather(p, [bm], STONE)
    for z in (-0.462, -0.565):
        ring = [Vector((0.1125 * math.cos(math.pi / 6 + k * math.pi / 3), 0.1125 * math.sin(math.pi / 6 + k * math.pi / 3), z)) for k in range(6)]
        pts = [Vector((q.x, q.y, 0)) for q in bent(ring, 0.018, 4, True)]
        loft(p, [[q * k + Vector((0, 0, z + d)) for q in pts] for k, d in ((0.93, -0.011), (0.995, -0.011), (1.0, -0.009), (1.0, 0.009), (0.995, 0.011), (0.93, 0.011))], DARK, bevel=0, caps=False)
    bolts(p, BRASS, [((0, -0.0955, z), (0, -1, 0)) for z in (-0.462, -0.565)], r=0.010, h=0.008)
    turn(p, [(0.0, -0.424), (0.050, -0.424), (0.052, -0.420), (0.050, -0.412), (0.030, -0.402), (0.0, -0.402)], STEEL, sides=32)
    turn(p, [(0.0, -0.632), (0.080, -0.632), (0.088, -0.626), (0.088, -0.612), (0.074, -0.601), (0.0, -0.601)], DARK, sides=40)
    turn(p, [(0.0, -0.650), (0.074, -0.650), (0.084, -0.645), (0.085, -0.634), (0.080, -0.630), (0.0, -0.630)], "rubber", sides=40)


# ------------------------------------------------------------ base and torso
def lobed(r0, r1, power=2.0, n=72, a0=-90):
    """Three lobes over the three hips."""
    out = []
    for k in range(n):
        a = math.tau * k / n
        s = max(0.0, math.cos(3 * (a - math.radians(a0)))) ** power
        r = r0 + (r1 - r0) * s
        out.append((r * math.cos(a), r * math.sin(a)))
    return out


def base(p):
    lobes = lobed(0.150, 0.205, 1.3, a0=90)
    hole = circle(0, 0, 0.100, 48)
    p.extrude(lobes, 0.026, DARK, plane="xy", at=-0.046, bevel=0.003, holes=[hole])
    turn(p, [(0.098, -0.050), (0.112, -0.050), (0.114, -0.046), (0.114, -0.020), (0.098, -0.020)], STEEL, sides=56)
    for k in range(3):
        a = math.radians(-60 + 120 * k)
        out = Vector((math.sin(a), -math.cos(a), 0))
        side = Vector((math.cos(a), math.sin(a), 0))
        # Clevis for the hip: two cheeks and a pin with brass nuts.
        for s in (-1, 1):
            c = out * HIP_R + side * s * 0.043
            m = Matrix((side, -out, Z)).transposed().to_4x4()
            n = len(p.objects)
            prof = [(-0.038, 0.018), (0.060, 0.018), (0.060, -0.004), *[(0.036 * math.sin(t), -0.025 - 0.036 * math.cos(t) * 1.0) for t in [math.pi * 0.42 - i * math.pi * 0.84 / 10 for i in range(11)]], (-0.038, -0.006)]
            p.extrude(prof, 0.014, DARK, plane="yz", at=-0.007, bevel=0.0025)
            m.translation = c
            place(p, n, m)
            turn(p, [(0.0, 0.010), (0.013, 0.010), (0.016, 0.007), (0.018, 0.0), (0.0, -0.001)], BRASS, axis=side * s, origin=c + side * s * 0.007 + Z * -0.025, sides=20)
        # Levelling screw between the hips.
        b = a + math.pi / 3
        q = Vector((math.sin(b), -math.cos(b), 0)) * 0.132
        p.cylinder(q + Z * -0.030, q + Z * 0.012, 0.009, STEEL, sides=16)
        knob = [(0.0, -0.014), (0.026, -0.014), (0.029, -0.011), (0.029, 0.001), (0.026, 0.004), (0.0, 0.004)]
        turn(p, knob, BRASS, origin=q, sides=28)
        batch(p, BRASS, [(frame(q + Vector((0.029 * math.cos(t), 0.029 * math.sin(t), -0.005)), (math.cos(t), math.sin(t), 0)), (0.003, 0.011, 0.003)) for t in [math.tau * i / 24 for i in range(24)]])
    # Horizontal circle: the ceramic ring the torso turns against, 5 degrees a mark.
    limbo = turn(p, [(0.104, 0.010), (0.166, 0.010), (0.172, 0.014), (0.172, 0.024), (0.160, 0.0365), (0.128, 0.0415), (0.104, 0.0415)], CER, sides=96, smooth=30)
    batch(p, INK, [(frame((0.166 * math.cos(t), 0.166 * math.sin(t), 0.0302), (math.cos(t) * 0.72, math.sin(t) * 0.72, 0.694), Z), (0.0016, 0.013 if i % 6 == 0 else 0.007, 0.0012)) for i, t in enumerate([math.tau * i / 72 for i in range(72)])])
    turn(p, [(0.104, 0.041), (0.122, 0.041), (0.122, 0.047), (0.104, 0.047)], STEEL, sides=64)
    # Bull's-eye level on the front lobe.
    c = Vector((0, -0.150, 0))
    turn(p, [(0.0, -0.022), (0.021, -0.022), (0.023, -0.018), (0.023, 0.000), (0.019, 0.003), (0.0165, 0.0005), (0.0, 0.0005)], BRASS, origin=c, sides=28)
    turn(p, [(0.0, 0.003), (0.010, 0.0025), (0.0165, 0.000), (0.0, -0.001)], AMBER, origin=c, sides=24)


BOB = [(0.096, 0.050), (0.112, 0.072), (0.137, 0.116), (0.161, 0.162), (0.1645, 0.1685), (0.1630, 0.1705), (0.1645, 0.1725), (0.168, 0.179), (0.187, 0.222), (0.200, 0.262), (0.2035, 0.288),
       (0.2025, 0.2895), (0.2030, 0.2915), (0.2045, 0.2930), (0.201, 0.312), (0.186, 0.334), (0.160, 0.350), (0.128, 0.360), (0.100, 0.364)]


def bob_r(z):
    for (r0, z0), (r1, z1) in zip(BOB, BOB[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return BOB[-1][0]


def torso(p):
    """A plumb bob: brass point under the base, a steel stem through it, a full ceramic body in three panels, and the yoke on top."""
    core = [(0.0, 0.000), (0.092, 0.000), (0.096, 0.006), (0.096, 0.036), (0.070, 0.046)] + [(r - 0.014, z) for r, z in BOB[1:]] + [(0.076, 0.372), (0.0, 0.372)]
    turn(p, core, DARK, sides=72, smooth=34)
    shells = [arc_shell(p, BOB, a - 57.2, a + 57.2, 0.008, CER, n=30, bevel=0.0018) for a in (-90, 30, 150)]
    for sh in shells:
        ring_marks(p, sh, 0.236, 72, reach=0.5, short=0.010, long=0.020, w=0.0018, every=6)
        ring_marks(p, sh, 0.330, 36, reach=0.5, short=0.007, long=0.007, w=0.0018)
    for a in (-90, 30, 150):
        for d in (-50, 50):
            t = math.radians(a + d)
            c = Vector((math.cos(t), math.sin(t), 0))
            bolts(p, STEEL, [(c * bob_r(z) + Z * z, c + Z * k) for z, k in ((0.085, -0.60), (0.150, -0.55), (0.270, -0.16), (0.322, 0.65))], r=0.0062, h=0.0045)
    # Chime slot: three amber bars deep in each gap between panels.
    for a in (90, -30, 210):
        t = math.radians(a)
        c = Vector((math.cos(t), math.sin(t), 0))
        batch(p, AMBER, [(frame(c * (bob_r(z) - 0.0125) + Z * z, c + Z * -0.52), (0.007, 0.036, 0.004)) for z in (0.120, 0.163, 0.206)], bevel=0.0015)
    # The bob below the base.
    turn(p, [(0.0, 0.002), (0.052, 0.002), (0.052, -0.052), (0.060, -0.058), (0.076, -0.066), (0.084, -0.080), (0.0, -0.080)], STEEL, sides=56)
    low = turn(p, [(0.0, -0.078), (0.080, -0.078), (0.086, -0.084), (0.086, -0.112), (0.076, -0.165), (0.056, -0.235), (0.036, -0.300), (0.032, -0.312), (0.0, -0.312)], CER, sides=64, smooth=34)
    ring_marks(p, low, -0.110, 48, reach=0.3, short=0.008, long=0.014, every=4)
    turn(p, [(0.0, -0.308), (0.034, -0.308), (0.037, -0.314), (0.037, -0.326), (0.030, -0.334), (0.030, -0.342), (0.034, -0.350), (0.031, -0.375), (0.014, -0.485), (0.004, -0.520), (0.0, -0.522)], BRASS, sides=48, smooth=34)
    # Neck, trunnion beam and yoke.
    turn(p, [(0.0, 0.368), (0.092, 0.368), (0.095, 0.373), (0.095, 0.384), (0.070, 0.394), (0.062, 0.410), (0.0, 0.410)], STEEL, sides=56)
    limb(p, [(-0.262, 0.074, 0.070, 0, 0.440), (-0.190, 0.082, 0.078, 0, 0.440), (-0.060, 0.096, 0.076, 0, 0.436), (0.060, 0.096, 0.076, 0, 0.436), (0.190, 0.082, 0.078, 0, 0.440), (0.245, 0.074, 0.070, 0, 0.440)], DARK, r=0.25, axis="x")
    for s in (-1, 1):
        x = s * 0.194
        up = limb(p, [(0.462, 0.044, 0.128, x, 0), (0.500, 0.046, 0.136, x, 0), (0.640, 0.040, 0.104, x, 0), (0.770, 0.036, 0.082, x, 0), (0.815, 0.036, 0.080, x, 0)], CER, r=0.42, bevel=0.002)
        turn(p, [(0.0, -0.020), (0.052, -0.020), (0.056, -0.016), (0.056, 0.016), (0.052, 0.020), (0.0, 0.020)], CER, axis=X * s, origin=(x, 0, 0.850), sides=48)
        turn(p, [(0.0, 0.0), (0.040, 0.0), (0.040, 0.007), (0.034, 0.010), (0.016, 0.010), (0.014, 0.016), (0.0, 0.017)], BRASS if s > 0 else STEEL, axis=X * s, origin=(x + s * 0.0195, 0, 0.850), sides=36)
        scale_marks(p, up, (x + s * 0.2, -0.020, 0.530), (x + s * 0.2, -0.020, 0.770), X * -s, Y, 25, short=0.012, long=0.024, w=0.0018)
        dial_marks(p, (x + s * 0.0200, 0, 0.850), X * s, Z, 0.0525, 24, short=0.006, long=0.009, w=0.0016, every=3, thick=0.0012)
        bolts(p, STEEL, [((x + s * 0.0235, y, 0.492), X * s) for y in (-0.040, 0.040)], r=0.007, h=0.005)
    # Right shoulder: the drum the arm hangs from. Left: a stone that balances it.
    turn(p, [(0.0, 0.0), (0.070, 0.0), (0.078, 0.006), (0.080, 0.014), (0.080, 0.050), (0.074, 0.058), (0.050, 0.060), (0.0, 0.060)], CER, axis=-X, origin=(-0.226, 0, 0.440), sides=56, smooth=32)
    turn(p, [(0.050, 0.0), (0.082, 0.0), (0.084, 0.004), (0.082, 0.008), (0.050, 0.008)], DARK, axis=-X, origin=(-0.250, 0, 0.440), sides=56)
    p.cylinder((-0.255, 0, 0.440), (-0.300, 0, 0.440), 0.030, STEEL, sides=32)
    turn(p, [(0.0, 0.0), (0.060, 0.0), (0.066, 0.005), (0.066, 0.018), (0.0, 0.018)], STEEL, axis=X, origin=(0.232, 0, 0.440), sides=48)
    hexa = [Vector((0.090 * math.cos(k * math.pi / 3), 0.090 * math.sin(k * math.pi / 3))) for k in range(6)]
    bm = column(hexa, 0.0, 0.110, 5.0, rough=0.004, chip=0.010, gap=0.001)
    bm.transform(Matrix.Translation((0.250, 0, 0.440)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    gather(p, [bm], STONE)
    turn(p, [(0.0, 0.0), (0.044, 0.0), (0.046, 0.004), (0.044, 0.010), (0.020, 0.012), (0.018, 0.028), (0.0, 0.030)], BRASS, axis=X, origin=(0.358, 0, 0.440), sides=36)
    # Two chime tubes on a rail behind the yoke, one short and one long: the two-chime cycle.
    pipe(p, [(-0.090, 0.040, 0.448), (-0.090, 0.236, 0.478), (0.090, 0.236, 0.478), (0.090, 0.040, 0.448)], 0.006, STEEL, bend=0.02)
    for x, l in ((-0.036, 0.30), (0.036, 0.23)):
        p.tube([(x, 0.236, 0.478), (x, 0.236, 0.452)], 0.0022, INK, sides=6)
        turn(p, [(0.0165, 0.0), (0.0185, 0.0), (0.0185, -0.012), (0.0165, -0.014), (0.0165, -l), (0.0140, -l), (0.0140, -0.004)][::-1], "tower_bronze", origin=(x, 0.236, 0.462), sides=28)
    # Leads from the body to the head.
    for s in (-1, 1):
        pipe(p, [(s * 0.050, 0.050, 0.376), (s * 0.115, 0.125, 0.425), (s * 0.165, 0.090, 0.560), (s * 0.170, 0.056, 0.780), (s * 0.172, 0.020, 0.835)], 0.0062, INK, bend=0.05, sides=10)


# ------------------------------------------------------------ hood
def hood(p, square):
    """One lens deep inside a hood with a long brow. Nothing on it resembles a face: no second eye, no mouth, only an objective."""
    N = 72

    def ring(k, y):
        out = []
        for i in range(N):
            a = -math.tau * i / N
            c, s = math.cos(a), math.sin(a)
            r = 0.150
            if square:
                r = 0.139 * (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5)
            out.append((r * k * c, y(s) if callable(y) else y, r * k * s))
        return out
    lip = lambda s: -0.165 - 0.135 * max(0.0, s + 0.12) ** 0.75
    shift = lambda d: (lambda s: lip(s) + d)
    body = loft(p, [ring(0.90, 0.166), ring(0.985, 0.158), ring(1.0, 0.140), ring(1.0, 0.0), ring(1.0, -0.120), ring(1.0, shift(0.010)), ring(0.993, shift(0.002)), ring(0.975, shift(0.0)), ring(0.958, shift(0.003)),
                    ring(0.950, shift(0.012)), ring(0.945, -0.120), ring(0.940, -0.050)], CER, bevel=0.0, smooth=34)
    # Seams: a band round the middle, the brow a separate panel with its own screws.
    for y, w in ((0.060, 0.010), (-0.128, 0.004)):
        loft(p, [ring(0.98, y + w), ring(1.010, y + w), ring(1.014, y + w * 0.7), ring(1.014, y - w * 0.7), ring(1.010, y - w), ring(0.98, y - w)], STEEL if w > 0.005 else INK, bevel=0.0, smooth=34, caps=False)
    rays = []
    for i in range(41):
        a = math.radians(20 + 3.5 * i)
        d = Vector((math.cos(a), 0, math.sin(a)))
        l = 0.020 if i % 5 == 0 else 0.010
        rays.append((d * 0.4 + Vector((0, -0.150 - l / 2, 0)), -d, Y, 0.0017, l))
    marks(p, body, rays)
    # Objective: stepped baffles, an amber ring, a deep domed glass.
    turn(p, [(0.0, 0.0), (0.138, 0.0), (0.138, 0.030), (0.130, 0.032), (0.130, 0.022), (0.121, 0.022), (0.121, 0.040), (0.113, 0.042), (0.113, 0.018), (0.0, 0.018)], DARK, axis=-Y, origin=(0, -0.052, 0), sides=72, smooth=30)
    turn(p, [(0.106, 0.016), (0.1125, 0.016), (0.1125, 0.028), (0.106, 0.028)], AMBER, axis=-Y, origin=(0, -0.052, 0), sides=72)
    turn(p, [(0.088, 0.016), (0.105, 0.016), (0.105, 0.036), (0.100, 0.044), (0.093, 0.044), (0.088, 0.034)], STEEL, axis=-Y, origin=(0, -0.052, 0), sides=72, smooth=30)
    turn(p, [(0.0, 0.060), (0.030, 0.0575), (0.056, 0.050), (0.076, 0.039), (0.089, 0.028), (0.0, 0.020)], LENS, axis=-Y, origin=(0, -0.052, 0), sides=64, smooth=60)
    for k in range(3):  # retaining lugs
        a = math.radians(90 + k * 120)
        c = Vector((math.cos(a), 0, math.sin(a)))
        p.box(Vector((0, -0.099, 0)) + c * 0.098 - Vector((0.010, 0.006, 0.008)), Vector((0, -0.099, 0)) + c * 0.098 + Vector((0.010, 0.006, 0.008)), BRASS, bevel=0.002, rot=(0, -math.degrees(a) + 90, 0))
    # Back: cover plate, cooling slots, eyepiece, focus wheel on the left.
    loft(p, [ring(0.86, 0.160), ring(0.86, 0.174), ring(0.80, 0.180), ring(0.30, 0.182)], DARK, bevel=0.0015, smooth=34)
    batch(p, INK, [(Matrix.Translation((0, 0.182, -0.045 - k * 0.013)), (0.110 - k * 0.012, 0.006, 0.005)) for k in range(5)], bevel=0.001)
    turn(p, [(0.0, 0.0), (0.036, 0.0), (0.036, 0.020), (0.030, 0.024), (0.028, 0.050), (0.032, 0.054), (0.032, 0.068), (0.024, 0.072), (0.020, 0.062), (0.0, 0.062)], STEEL, axis=Y, origin=(0, 0.178, 0.045), sides=40, smooth=30)
    for s in (-1, 1):  # trunnion pins that meet the yoke
        r = 0.150 if not square else 0.139
        turn(p, [(0.0, 0.0), (0.048, 0.0), (0.048, 0.010), (0.040, 0.014), (0.036, 0.174 - r), (0.0, 0.174 - r)], STEEL, axis=X * s, origin=(s * (r - 0.006), 0, 0), sides=40)
    # Carrying handle and open sights: the highest point, 27 cm over the pivot.
    r = 0.150 if not square else 0.139
    pipe(p, [(0, -0.110, r - 0.006), (0, -0.095, r + 0.062), (0, 0.105, r + 0.062), (0, 0.120, r - 0.006)], 0.0105, STEEL, bend=0.035, sides=16)
    p.cylinder((0, -0.045, r + 0.062), (0, 0.055, r + 0.062), 0.0145, "rubber", sides=20, bevel=0.003)
    for y in (-0.110, 0.120):
        p.box((-0.020, y - 0.022, r - 0.010), (0.020, y + 0.022, r + 0.007), DARK, bevel=0.003)
    p.box((-0.003, -0.090, r + 0.066), (0.003, -0.078, 0.270), BRASS, bevel=0.001)
    ringp = [(0.014 * math.cos(t), 0.088, 0.246 + 0.014 * math.sin(t)) for t in [math.tau * k / 24 for k in range(24)]]
    p.tube(ringp, 0.0028, BRASS, sides=8, closed=True)
    p.cylinder((0, 0.088, r + 0.066), (0, 0.088, 0.233), 0.004, BRASS, sides=10)


# ------------------------------------------------------------ arm, latch, baton
def stretch(p, first, z0, z1, add):
    """Lengthens a limb between two heights without touching its ends."""
    for ob in p.objects[first:]:
        for v in ob.data.vertices:
            v.co.z -= add * max(0.0, min(1.0, (v.co.z - z0) / (z1 - z0)))


def arm_upper(p):
    first, L_ARM = len(p.objects), 0.46
    turn(p, [(0.0, -0.036), (0.062, -0.036), (0.068, -0.031), (0.068, 0.030), (0.063, 0.035), (0.0, 0.035)], DARK, axis=-X, sides=56, smooth=32)
    turn(p, [(0.0, 0.034), (0.050, 0.034), (0.050, 0.039), (0.030, 0.041), (0.0, 0.041)], AMBER, axis=-X, sides=48)  # lit face, seen when the latch springs out
    limb(p, [(-0.040, 0.058, 0.084), (-0.090, 0.054, 0.076), (-0.330, 0.048, 0.056), (-L_ARM + 0.052, 0.052, 0.054)], DARK, r=0.22)
    sh = limb(p, [(-0.076, 0.070, 0.060, 0, -0.006), (-0.092, 0.084, 0.106, 0, -0.006), (-0.170, 0.086, 0.110, 0, -0.008), (-0.300, 0.074, 0.088, 0, -0.004), (-0.372, 0.066, 0.076, 0, 0), (-0.382, 0.058, 0.066, 0, 0)], CER, r=0.42, bevel=0.0018)
    scale_marks(p, sh, (-0.2, 0.006, -0.110), (-0.2, 0.006, -0.350), X, Y * -1, 25, short=0.013, long=0.026)
    scale_marks(p, sh, (0.010, -0.2, -0.110), (0.010, -0.2, -0.350), Y, X, 25, short=0.010, long=0.020)
    for s in (-1, 1):
        a, b = sorted((s * 0.037, s * 0.050))
        prof = [(-0.030, -L_ARM + 0.085), (0.030, -L_ARM + 0.085), *[(0.046 * math.cos(t), -L_ARM + 0.046 * math.sin(t)) for t in [-math.pi * k / 14 for k in range(15)]]]
        p.extrude(prof, b - a, DARK, plane="yz", at=a, bevel=0.0025)
        turn(p, [(0.0, 0.010), (0.020, 0.010), (0.024, 0.006), (0.026, 0.0), (0.0, -0.001)], BRASS, axis=X * s, origin=(s * 0.050, 0, -L_ARM), sides=28)
    p.cylinder((0, 0.056, -0.095), (0, 0.050, -0.270), 0.011, STEEL, sides=20)  # return spring rod
    coil = [(0.0155 * math.cos(t * 0.9), 0.0535 + 0.0155 * math.sin(t * 0.9), -0.110 - 0.150 * t / 70) for t in range(71)]
    p.tube(coil, 0.0026, "tower_bronze", sides=8)
    stretch(p, first, -0.100, -0.340, 0.06)


def arm_lower(p):
    first, L_FORE = len(p.objects), 0.46
    knuckle(p, 0.043, 0.0355, cap=DARK)
    limb(p, [(-0.010, 0.056, 0.060), (-0.060, 0.050, 0.060), (-0.360, 0.044, 0.046), (-0.405, 0.050, 0.050)], DARK, r=0.25)
    sh = limb(p, [(-0.048, 0.066, 0.076, 0, 0), (-0.062, 0.084, 0.100, 0, 0.004), (-0.130, 0.090, 0.116, 0, 0.008), (-0.260, 0.076, 0.092, 0, 0.002), (-0.350, 0.064, 0.072, 0, 0), (-0.360, 0.056, 0.064, 0, 0)], CER, r=0.42, bevel=0.0018)
    scale_marks(p, sh, (-0.2, -0.010, -0.080), (-0.2, -0.010, -0.330), X, Y, 26, short=0.013, long=0.026)
    marks(p, sh, [((-0.2, 0.008, -0.200), X, Z, 0.0016, 0.250)])
    turn(p, [(0.0, -0.360), (0.036, -0.360), (0.040, -0.365), (0.040, -0.384), (0.036, -0.390), (0.0, -0.390)], STEEL, sides=40)
    turn(p, [(0.0365, -0.371), (0.0412, -0.371), (0.0412, -0.378), (0.0365, -0.378)], AMBER, sides=40)
    for s in (-1, 1):  # fork that carries the baton collar
        a, b = sorted((s * 0.044, s * 0.057))
        prof = [(-0.026, -0.386), (0.026, -0.386), (0.030, -0.420), *[(0.031 * math.cos(t), -L_FORE + 0.031 * math.sin(t)) for t in [-math.pi * k / 12 for k in range(13)]], (-0.030, -0.420)]
        p.extrude(prof, b - a, STEEL, plane="yz", at=a, bevel=0.0025)
        turn(p, [(0.0, 0.008), (0.014, 0.008), (0.017, 0.005), (0.019, 0.0), (0.0, -0.001)], BRASS, axis=X * s, origin=(s * 0.057, 0, -L_FORE), sides=24)
    p.box((-0.057, -0.028, -0.402), (0.057, 0.028, -0.384), STEEL, bevel=0.004)
    stretch(p, first, -0.090, -0.340, 0.06)


def latch(p):
    """The weak point: a brass bayonet collar, 18 cm across. Closed at 0; it springs 6 cm along -X and
    uncovers the amber face of the shoulder hub."""
    turn(p, [(0.056, 0.038), (0.074, 0.038), (0.080, 0.042), (0.080, 0.050), (0.088, 0.054), (0.090, 0.059), (0.090, 0.078), (0.087, 0.084), (0.078, 0.088), (0.066, 0.088), (0.060, 0.083), (0.056, 0.074)], BRASS, axis=-X, sides=72, smooth=30)
    turn(p, [(0.0, 0.070), (0.057, 0.070), (0.057, 0.076), (0.040, 0.079), (0.036, 0.086), (0.022, 0.090), (0.0, 0.091)], DARK, axis=-X, sides=48, smooth=32)
    turn(p, [(0.040, 0.0755), (0.050, 0.0755), (0.050, 0.0795), (0.040, 0.0805)], BRASS, axis=-X, sides=48)
    items = []
    for k in range(36):  # finger grips round the rim
        t = math.tau * k / 36
        items.append((frame((-0.0685, 0.090 * math.cos(t), 0.090 * math.sin(t)), (0, math.cos(t), math.sin(t)), X), (0.0055, 0.020, 0.005)))
    batch(p, BRASS, items, bevel=0.0012)
    for k in range(3):  # bayonet lugs
        t = math.radians(30 + 120 * k)
        m = frame((-0.0585, 0.089 * math.cos(t), 0.089 * math.sin(t)), (0, math.cos(t), math.sin(t)), X)
        batch(p, STEEL, [(m, (0.030, 0.014, 0.014))], bevel=0.003, segments=2)
    dial_marks(p, (-0.0880, 0, 0), -X, Z, 0.0775, 24, short=0.005, long=0.009, w=0.0016, every=3, thick=0.0012)


def baton(p):
    """A ranging rod: 20 cm bands of bone and burnt orange, a blunt padded nose, a steel collar on trunnions at the grip."""
    r = 0.0205
    z = -0.18
    k = 0
    while z < 0.975:
        z1 = min(z + 0.20, 0.98) if k else -0.05
        p.lathe([(0.0, z), (r, z), (r, z1), (0.0, z1)], "tower_band" if k % 2 else CER, sides=36)
        z, k = z1, k + 1
        if z1 >= 0.98:
            break
    for zz in (0.15, 0.35, 0.55, 0.75, 0.95):
        turn(p, [(0.018, -0.003), (0.0218, -0.003), (0.0225, 0.0), (0.0218, 0.003), (0.018, 0.003)], STEEL, origin=(0, 0, zz), sides=32)
    turn(p, [(0.018, -0.052), (0.031, -0.052), (0.034, -0.047), (0.034, 0.047), (0.031, 0.052), (0.018, 0.052)], DARK, sides=40, bevel=0.0)
    for zz in (-0.036, 0.036):
        turn(p, [(0.030, -0.006), (0.036, -0.006), (0.037, 0.0), (0.036, 0.006), (0.030, 0.006)], BRASS, origin=(0, 0, zz), sides=40)
    p.cylinder((-0.0435, 0, 0), (0.0435, 0, 0), 0.0165, STEEL, sides=24)
    turn(p, [(0.0, -0.220), (0.020, -0.220), (0.030, -0.212), (0.033, -0.200), (0.030, -0.186), (0.024, -0.178), (0.0, -0.178)], STONE, sides=32)
    turn(p, [(0.020, -0.184), (0.0245, -0.184), (0.0245, -0.172), (0.020, -0.172)], BRASS, sides=32)
    turn(p, [(0.0, 0.968), (0.024, 0.968), (0.0255, 0.973), (0.0255, 0.983), (0.024, 0.988), (0.0, 0.988)], BRASS, sides=36)
    turn(p, [(0.0, 0.986), (0.0245, 0.986), (0.0245, 0.997), (0.0, 0.997)], AMBER, sides=36)
    turn(p, [(0.0, 0.995), (0.0265, 0.995), (0.0300, 1.002), (0.0305, 1.040), (0.0275, 1.062), (0.018, 1.076), (0.0, 1.080)], "rubber", sides=36)


# ------------------------------------------------------------ registered pieces
HANGS = "joint at the top; hangs to -Z, hinge axis X, outward side -Y"
piece("kit.opponent.sentinel_leg_upper", replaces="new", pivot="hip " + HANGS, next_joint_cm=[0, 0, round(-L_UP * 100, 2)], reuse=3)(leg_upper)
piece("kit.opponent.sentinel_leg_lower", replaces="new", pivot="knee " + HANGS + "; foot sole at -65", reuse=3)(leg_lower)
piece("kit.opponent.sentinel_base", replaces="new", pivot="centre of the tripod head, 93 above the floor")(base)
piece("kit.opponent.sentinel_torso", replaces="new", pivot="turntable, axis Z; the bob hangs 52 below it", next_joint_cm=dict(hood=[0, 0, 85], shoulder=[-33.5, 0, 44]))(torso)
piece("kit.opponent.sentinel_hood_round", replaces="new", pivot="trunnion centre, axis X, looks to -Y")(lambda p: hood(p, False))
piece("kit.opponent.sentinel_hood_square", replaces="new", pivot="trunnion centre, axis X, looks to -Y; the second twin")(lambda p: hood(p, True))
piece("kit.opponent.sentinel_arm_upper", replaces="new", pivot="shoulder " + HANGS, next_joint_cm=[0, 0, -52])(arm_upper)
piece("kit.opponent.sentinel_arm_lower", replaces="new", pivot="elbow " + HANGS, next_joint_cm=[0, 0, -52])(arm_lower)
piece("kit.opponent.sentinel_baton", replaces="new", pivot="grip centre, points to +Z; hinge axis X in the wrist fork", length_cm=130, tip_cm=[0, 0, 108])(baton)
piece("kit.opponent.sentinel_latch", replaces="new", pivot="shoulder joint; closed at 0, springs open 6 cm along -X", weak_point="ring 18 across, centre at (-6.3, 0, 0)")(latch)

SENTINEL_PARTS = dict(sentinel_leg_upper=leg_upper, sentinel_leg_lower=leg_lower, sentinel_base=base, sentinel_torso=torso, sentinel_hood_round=lambda p: hood(p, False),
                      sentinel_arm_upper=arm_upper, sentinel_arm_lower=arm_lower, sentinel_baton=baton, sentinel_latch=latch)


def assemble(p, table, parts):
    for name, row in table.items():
        if row[0]:
            m = world(table, name)
            if len(row) > 4:
                m = m @ Matrix.Diagonal((row[4], row[4], row[4], 1))
            shell(p, parts[row[0]], m)


@piece("kit.opponent.sentinel_assembled", replaces="new", front="-Y", pivot="floor, centre of the tripod", preview_only=True,
       axes="Blender space, right-handed, Z up, front -Y; Unreal flips Y as for every kit piece. Rotations are XYZ Euler in the parent's frame",
       joints=joints(SENTINEL))
def _(p):
    assemble(p, SENTINEL, SENTINEL_PARTS)
