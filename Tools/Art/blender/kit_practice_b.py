"""The Slate Ram: 1.6 m of stacked roofing slate on an iron frame, walking on its fists. RAM is its joint table.

The waist is a turntable: before the wide swing the whole upper body winds round it, which can be read from any side without colour or sound."""
import math

from mathutils import Matrix, Vector

from kit_practice_lib import (BRASS, CHALK, EDGE, GLOW, IRON, POLISH, ROPE, RUST, SLATE, X, Y, Z, assemble, at, bar, block, bolts, chalk, hoop, joints, lash, loft, mirrored, pin,
                              place, reach, slate, strands, turn)
from pwkit import piece

YZ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))            # a plate standing along the body
XZ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))           # a plate facing -Y
WAIST = (0.0, 0.26, 0.80)
SHOULDER = (0.50, -0.46, 0.40)                                                   # in the torso
HIPS = (0.235, 0.05, -0.115)                                                     # in the pelvis
L_UP, FORE_BONE, L_THIGH, SHIN_BONE = 0.50, 0.80, 0.33, 0.41                      # the lower bones reach the floor ...
ARM_FOOT, LEG_FOOT = (-0.42, 0.007), (0.36, 0.007)                               # ... here (y, z), when it stands at rest
ARM = reach((WAIST[1] + SHOULDER[1], WAIST[2] + SHOULDER[2]), ARM_FOOT, L_UP, FORE_BONE, forward=1)
LEG = reach((WAIST[1] + HIPS[1], WAIST[2] + HIPS[2]), LEG_FOOT, L_THIGH, SHIN_BONE, forward=-1)
WRIST_UP, ANKLE_UP = 0.235, 0.135                                                # but wrist and ankle turn this far above their end, so fists and feet stay flat
L_FORE, L_SHIN = FORE_BONE - WRIST_UP, SHIN_BONE - ANKLE_UP


def _joint_over(end, turn_, up):
    """(sideways step from the old end to the joint, height of the joint above the floor)"""
    a = math.radians(turn_)
    return -math.sin(a) * up, math.cos(a) * up


WRIST_DY, H_FIST = _joint_over(ARM_FOOT, ARM[0] + ARM[1], WRIST_UP)
ANKLE_DY, H_FOOT = _joint_over(LEG_FOOT, LEG[0] + LEG[1], ANKLE_UP)
FIST_AT, FOOT_AT = (ARM_FOOT[0] + WRIST_DY, ARM_FOOT[1]), (LEG_FOOT[0] + ANKLE_DY, LEG_FOOT[1])     # the floor point right under each joint


def oct_(w, h, c=0.25, dx=0.0, dy=0.0):
    c = min(w, h) * c
    return [(dx - w / 2 + c, dy - h / 2), (dx + w / 2 - c, dy - h / 2), (dx + w / 2, dy - h / 2 + c), (dx + w / 2, dy + h / 2 - c), (dx + w / 2 - c, dy + h / 2), (dx - w / 2 + c, dy + h / 2),
            (dx - w / 2, dy + h / 2 - c), (dx - w / 2, dy - h / 2 + c)]


def ram_pelvis(p):
    turn(p, [(0.0, -0.070), (0.175, -0.070), (0.190, -0.060), (0.190, -0.028), (0.170, -0.020), (0.0, -0.020)], IRON, axis=Z, sides=40, smooth=30)
    turn(p, [(0.110, -0.020), (0.160, -0.020), (0.160, -0.002), (0.110, -0.002)], POLISH, axis=Z, sides=40)
    bolts(p, IRON, [(Vector((0.176 * math.cos(a), 0.176 * math.sin(a), -0.024)), Z) for a in [math.tau * i / 14 for i in range(14)]], r=0.009, h=0.008)
    for s in (-1, 1):
        bar(p, [(s * 0.115, -0.13, -0.085), (s * 0.120, 0.05, -0.10), (s * 0.110, 0.24, -0.08)], 0.10, 0.030, up=(0, 0, 1))
        turn(p, [(0.0, -0.100), (0.034, -0.100), (0.034, 0.075), (0.0, 0.075)], POLISH, axis=X * s, origin=(s * 0.195, HIPS[1], HIPS[2]), sides=28)
        turn(p, [(0.034, -0.02), (0.062, -0.02), (0.066, -0.012), (0.066, 0.018), (0.034, 0.018)], IRON, axis=X * s, origin=(s * 0.140, HIPS[1], HIPS[2]), sides=20)
    for y in (-0.12, 0.22):
        bar(p, [(-0.125, y, -0.09), (0.125, y, -0.09)], 0.085, 0.030, up=(0, 0, 1))
    # The rump: plates bolted behind and below like tiles.
    for i, (w, h, y, z, tilt) in enumerate(((0.44, 0.26, 0.285, -0.10, -10), (0.36, 0.24, 0.320, -0.04, -20), (0.24, 0.20, 0.350, 0.015, -34))):
        m = at(p.rng.uniform(-0.01, 0.01), y, z - h * 0.25, tilt, 0, p.rng.uniform(-2, 2)) @ XZ
        slate(p, oct_(w, h, 0.3), 0.030, m, bite=0.013, flakes=2)
        bolts(p, IRON, [(m @ Vector((x, h * 0.32, -0.017)), m.to_3x3() @ -Z) for x in (-w * 0.28, w * 0.28)], r=0.010, h=0.009)
    m = at(0, 0.05, -0.150)
    slate(p, oct_(0.25, 0.32, 0.3), 0.036, m, bite=0.010, flakes=1)


def ram_torso(p):
    """Everything above the turntable except head and arms: a cage with a core of rubble, and a back of overlapping slabs."""
    turn(p, [(0.0, -0.002), (0.150, -0.002), (0.165, 0.004), (0.165, 0.040), (0.130, 0.055), (0.0, 0.055)], IRON, axis=Z, sides=36, smooth=30)
    # Two ribs of forged bar rise from the turntable and run forward over the shoulders, tied by the shoulder beam.
    for s in (-1, 1):
        bar(p, [(s * 0.120, 0.10, 0.045), (s * 0.170, 0.06, 0.20), (s * 0.200, -0.14, 0.42), (s * 0.205, -0.40, 0.48), (s * 0.170, -0.62, 0.40)], 0.080, 0.032, up=(1, 0, 0))
        bar(p, [(s * 0.115, -0.06, 0.045), (s * 0.160, -0.24, 0.13), (s * 0.170, -0.48, 0.22), (s * 0.150, -0.62, 0.32)], 0.070, 0.028, up=(1, 0, 0))
        pin(p, 0.055, 0.045, (s * (SHOULDER[0] - 0.055), SHOULDER[1], SHOULDER[2]), POLISH, IRON)
        turn(p, [(0.045, -0.07), (0.080, -0.07), (0.086, -0.06), (0.086, 0.028), (0.074, 0.040), (0.045, 0.040)], IRON, axis=X * s, origin=(s * 0.375, SHOULDER[1], SHOULDER[2]), sides=20, smooth=30)
    turn(p, [(0.0, -0.36), (0.052, -0.36), (0.052, 0.36), (0.0, 0.36)], IRON, axis=X, origin=(0, SHOULDER[1], SHOULDER[2]), sides=28)
    # The core: blocks jammed inside the cage, light in the gap between them.
    block(p, 0.36, 0.34, 0.20, at(0, -0.05, 0.050, 22, 0, 4), leaf=0.05)
    block(p, 0.44, 0.40, 0.24, at(0.0, -0.20, 0.185, 34, 0, -5), leaf=0.055)
    block(p, 0.40, 0.26, 0.22, at(0.0, -0.475, 0.235, 60, 0, 3), leaf=0.05)
    p.box((-0.150, -0.36, 0.155), (0.150, -0.10, 0.205), GLOW, bevel=0.004)
    # The back: slabs from the waist up to the hump, each overlapping the one behind, the biggest over the shoulders.
    rows = ((0.150, 0.085, 0.42, 0.27, 66, 0.032), (0.070, 0.215, 0.54, 0.31, 54, 0.036), (-0.060, 0.340, 0.66, 0.34, 40, 0.040), (-0.215, 0.440, 0.74, 0.36, 24, 0.044), (-0.385, 0.500, 0.68, 0.32, 6, 0.040))
    for i, (y, z, w, h, lean, t) in enumerate(rows):
        for s in (-1, 1):
            pts = [(0.006, -h / 2), (w * 0.34, -h / 2 - 0.012), (w / 2, -h * 0.22), (w * 0.50, h * 0.20), (w * 0.36, h / 2), (0.006, h * 0.46)]
            m = at(0, y, z, -lean, 0, 0) @ at(0, 0, 0, 0, s * (15 + p.rng.uniform(-2, 2)), s * p.rng.uniform(-3, 3)) @ Matrix.Diagonal((s, 1, 1, 1))
            slate(p, pts, t, m, bite=0.016, flakes=2, step=0.018)
            bolts(p, IRON, [(m @ Vector((x, h * 0.18, t * 0.5)), m.to_3x3() @ Z) for x in (0.055, w * 0.30)], r=0.013, h=0.012)
        # A ridge of slates on edge along the spine: the silhouette from the side.
        k = 0.8 + 0.5 * math.sin(math.pi * (i + 0.8) / 5.4)
        ridge = [(-0.11 * k, -0.02), (0.10 * k, -0.02), (0.13 * k, 0.055 * k), (0.085 * k, 0.150 * k), (0.0, 0.085 * k), (-0.07 * k, 0.045)]
        slate(p, ridge, 0.030, at(0.004 * (-1) ** i, y - 0.01, z + 0.010) @ at(0, 0, 0, -lean * 0.75, 0, 0) @ YZ, bite=0.009, flakes=1)
    # Shoulder roofs.
    for s in (-1, 1):
        for k, (w, h, z, tilt) in enumerate(((0.30, 0.42, 0.505, 24), (0.23, 0.34, 0.545, 15))):
            m = at(s * (0.385 - 0.035 * k), SHOULDER[1] + 0.01, z, 0, s * tilt, 0) @ at(0, 0, 0, 4, 0, s * p.rng.uniform(-6, 6))
            slate(p, oct_(w, h, 0.28), 0.038, m, bite=0.016, flakes=2, step=0.018)
            bolts(p, IRON, [(m @ Vector((-s * w * 0.2, d, 0.020)), m.to_3x3() @ Z) for d in (-0.09, 0.09)], r=0.013, h=0.012)
        bar(p, [(s * 0.200, -0.36, 0.470), (s * 0.300, SHOULDER[1], 0.505), (s * 0.420, SHOULDER[1], 0.475)], 0.070, 0.024, up=(0, 1, 0))
    # Neck collar.
    turn(p, [(0.0, 0.0), (0.105, 0.0), (0.115, 0.010), (0.115, 0.060), (0.080, 0.075), (0.0, 0.075)], IRON, axis=(0, -1, 0), origin=(0, -0.600, 0.360), sides=12, smooth=25)
    strands(p, [[(s * 0.115, -0.60 - 0.02 * t, 0.42 + 0.03 * math.sin(math.pi * t) - 0.12 * t) for t in [i / 8 for i in range(9)]] for s in (-1, 1)], 0.010, ROPE, sides=8)


def ram_head(p):
    """A blank slab, cracked through, between two horns of stacked slate. Nothing on it can be read as a face."""
    left = [(-0.030, -0.35), (-0.012, -0.20), (-0.050, -0.06), (-0.006, 0.07), (-0.034, 0.19), (-0.020, 0.285), (-0.19, 0.270), (-0.285, 0.13), (-0.270, -0.10), (-0.170, -0.315)]
    right = [(-0.008, -0.375), (0.010, -0.20), (-0.028, -0.06), (0.016, 0.07), (-0.012, 0.19), (0.004, 0.30), (0.17, 0.285), (0.290, 0.15), (0.262, -0.12), (0.150, -0.33)]
    slate(p, left, 0.078, at(-0.004, -0.150, 0.0, -11, 0, -7) @ XZ, bite=0.013, flakes=3)
    slate(p, right, 0.078, at(0.004, -0.150, 0.0, -11, 0, 7) @ XZ, bite=0.013, flakes=3)
    p.box((-0.034, -0.142, -0.20), (0.026, -0.128, 0.20), GLOW, bevel=0.002, rot=(-11, 0, 0), pivot=(0, -0.135, 0))
    # The bottom edge is chipped to a blade by use; a beam of slabs behind takes the blow.
    block(p, 0.44, 0.40, 0.105, at(0, -0.010, 0.02, 82, 0, 0), leaf=0.035)
    for s in (-1, 1):
        bar(p, [(s * 0.105, 0.085, -0.02), (s * 0.150, -0.06, -0.10), (s * 0.150, -0.215, -0.17)], 0.050, 0.020, up=(1, 0, 0))
        bar(p, [(s * 0.262, -0.090, 0.145), (s * 0.140, -0.200, 0.158), (s * 0.018, -0.222, 0.166)], 0.055, 0.016, up=(0, 0, 1))
        bolts(p, IRON, [(Vector((s * x, y, z)), (s * 0.12, -1, 0.15)) for x, y, z in ((0.140, -0.212, 0.158), (0.060, -0.224, 0.164))], r=0.013, h=0.012)
        # The horn: segments threaded on an iron rod, curling back, down and forward again.
        pts = []
        for i in range(27):
            t = i / 26
            a = math.radians(62 + 300 * t)
            r = 0.205 * (1 - 0.40 * t)
            pts.append(Vector((s * (0.232 + 0.165 * t ** 0.8), 0.035 - r * math.cos(a), 0.080 + r * math.sin(a))))
        strands(p, [pts], 0.016, IRON, sides=10)
        for i in range(26):
            d = pts[i + 1] - pts[i]
            size = 0.098 * (1 - 0.74 * (i / 25) ** 1.15)
            size *= 1.10 if i % 5 == 0 else p.rng.uniform(0.93, 1.02)
            z = d.normalized()
            u = (X * s - z * (X * s).dot(z)).normalized()
            m = Matrix((u, z.cross(u), z)).transposed().to_4x4()
            m.translation = pts[i] + d / 2
            slate(p, oct_(size * 1.9, size * 1.75, 0.30), d.length * 1.02, m @ at(0, 0, 0, 0, 0, p.rng.uniform(-7, 7)), bite=0.006, flakes=0, step=0.016, bevel=0.0024)
        d = (pts[-1] - pts[-3]).normalized()
        chalk(p, pts[-1] - d * 0.006, pts[-1] + d * 0.120, 0.026, 0.003, "spike", sides=10)
    turn(p, [(0.0, -0.02), (0.082, -0.02), (0.090, -0.010), (0.090, 0.030), (0.0, 0.030)], IRON, axis=(0, -1, 0), sides=12, smooth=25)


def ram_upper_arm(p):
    L = L_UP
    turn(p, [(0.047, -0.085), (0.088, -0.085), (0.096, -0.074), (0.096, 0.074), (0.088, 0.085), (0.047, 0.085)], IRON, axis=X, sides=28, smooth=30)
    turn(p, [(0.0, 0.085), (0.042, 0.085), (0.050, 0.092), (0.040, 0.112), (0.0, 0.116)], BRASS, axis=X, sides=24)
    for s in (-1, 1):
        bar(p, [(s * 0.062, 0, -0.06), (s * 0.072, 0, -L * 0.5), (s * 0.066, 0, -L - 0.050)], 0.100, 0.026, up=(0, 1, 0), taper=0.92)
    pin(p, 0.092, 0.036, (0, 0, -L), POLISH, BRASS)
    block(p, 0.105, 0.17, L - 0.23, at(0, 0, -L + 0.090), leaf=0.05, bite=0.010)
    # Slabs over the outer face, front and back, held by two iron straps.
    slate(p, [(-0.14, 0.05), (0.13, 0.06), (0.165, -0.12), (0.12, -0.37), (-0.02, -0.42), (-0.13, -0.34), (-0.16, -0.12)], 0.046, at(0.112, 0, 0.0, 0, -4, 0) @ YZ, bite=0.015, flakes=2, step=0.018)
    slate(p, [(-0.10, -0.06), (0.10, -0.06), (0.125, -0.22), (0.07, -0.40), (-0.07, -0.41), (-0.12, -0.24)], 0.038, at(0.010, -0.112, 0.0, 3, 0, 0) @ XZ, bite=0.013, flakes=1, step=0.018)
    slate(p, [(-0.09, -0.08), (0.10, -0.08), (0.115, -0.22), (0.05, -0.37), (-0.07, -0.36), (-0.11, -0.22)], 0.034, at(0.010, 0.108, 0.0, -3, 0, 0) @ XZ, bite=0.013, flakes=1, step=0.018)
    for z in (-0.150, -0.330):
        hoop(p, (0.030, 0, z), 0.125, 0.142, 0.042, 0.010, IRON, n=32, normal=(0, 0, 1), squash=0.45)
        bolts(p, IRON, [(Vector((0.165, d, z)), X) for d in (-0.05, 0.05)], r=0.011, h=0.010)


def ram_forearm(p):
    """It grows downwards to the wrist."""
    L = FORE_BONE
    turn(p, [(0.038, -0.050), (0.074, -0.050), (0.080, -0.042), (0.080, 0.042), (0.074, 0.050), (0.038, 0.050)], IRON, axis=X, sides=26, smooth=30)
    for s in (-1, 1):
        bar(p, [(0, s * 0.055, 0.02), (0, s * 0.085, -0.22), (0, s * 0.105, -L + 0.24)], 0.090, 0.024, up=(1, 0, 0), taper=1.25)
    block(p, 0.30, 0.28, 0.24, at(0.006, 0, -L + 0.270, 0, 0, 3), leaf=0.05, bite=0.014, taper=0.34)
    slate(p, [(-0.09, -0.07), (0.09, -0.08), (0.125, -0.28), (0.150, -0.50), (0.02, -0.56), (-0.13, -0.51), (-0.13, -0.26)], 0.050, at(0.125, 0, 0.0, 0, 6, 0) @ YZ, bite=0.016, flakes=2, step=0.018)
    slate(p, [(-0.07, -0.10), (0.08, -0.10), (0.120, -0.30), (0.110, -0.47), (-0.02, -0.53), (-0.12, -0.45), (-0.115, -0.28)], 0.042, at(0.0, -0.105, 0.0, -7, 0, 0) @ XZ, bite=0.015, flakes=2, step=0.018)
    strands(p, [[(x, 0.112 + 0.012 * math.sin(math.pi * t), -0.04 - 0.46 * t) for t in [i / 12 for i in range(13)]] for x in (-0.030, 0.0, 0.030)], 0.011, ROPE, sides=8)
    # Chalk ground into the seams where it has hit the floor.
    for x, y in ((-0.06, 0.13), (0.09, 0.12)):
        chalk(p, (x, y, -L + 0.30), (x * 1.2, y + 0.015, -L + 0.42), 0.020, 0.012, "broken", sides=9)
    turn(p, [(0.0, -0.105), (0.050, -0.105), (0.056, -0.096), (0.056, 0.096), (0.050, 0.105), (0.0, 0.105)], IRON, axis=X, origin=(0, 0, -L_FORE), sides=24, smooth=30)


def ram_fist(p):
    """The fist: a block that could close a doorway, with four slates on edge for knuckles. It hangs from the wrist and stands level."""
    g = Matrix.Translation((0, -WRIST_DY, -H_FIST))
    n = len(p.objects)
    block(p, 0.40, 0.37, 0.275, at(0.012, -0.010, 0.0), leaf=0.058, bite=0.016, taper=0.10)
    for i, x in enumerate((-0.135, -0.045, 0.045, 0.135)):                       # knuckles: slates on edge in front
        slate(p, [(-0.05, 0.015), (0.045, 0.030), (0.055, 0.17), (0.02, 0.235), (-0.045, 0.200), (-0.062, 0.10)], 0.070, at(0.012 + x, -0.200, 0.004 + 0.004 * (i % 2), 0, 0, p.rng.uniform(-3, 3)) @ YZ, bite=0.010, flakes=1)
    hoop(p, (0.012, -0.008, 0.215), 0.196, 0.186, 0.050, 0.012, IRON, n=36, normal=(0, 0, 1), squash=0.35)
    bolts(p, IRON, [(Vector((0.012 + x, y, 0.215)), (0, 1 if y > 0 else -1, 0)) for x in (-0.12, 0.0, 0.12) for y in (-0.205, 0.189)], r=0.013, h=0.012)
    place(p, n, g)


def ram_thigh(p):
    L = L_THIGH
    turn(p, [(0.036, -0.045), (0.070, -0.045), (0.076, -0.036), (0.076, 0.050), (0.066, 0.060), (0.036, 0.060)], IRON, axis=X, sides=24, smooth=30)
    for s in (-1, 1):
        bar(p, [(s * 0.046, 0, -0.045), (s * 0.052, 0, -L * 0.5), (s * 0.046, 0, -L - 0.040)], 0.084, 0.022, up=(0, 1, 0), taper=0.9)
    pin(p, 0.064, 0.028, (0, 0, -L), POLISH, BRASS)
    block(p, 0.074, 0.13, L - 0.165, at(0, 0, -L + 0.070), leaf=0.05, bite=0.008)
    slate(p, [(-0.115, 0.055), (0.115, 0.045), (0.130, -0.10), (0.070, -0.265), (-0.055, -0.275), (-0.135, -0.11)], 0.040, at(0.094, 0, 0, 0, -4, 0) @ YZ, bite=0.013, flakes=2)
    slate(p, [(-0.085, 0.03), (0.095, 0.03), (0.110, -0.11), (0.055, -0.25), (-0.05, -0.25), (-0.105, -0.10)], 0.036, at(0.010, -0.092, 0, 4, 0, 0) @ XZ, bite=0.012, flakes=1)
    hoop(p, (0.022, 0, -0.165), 0.100, 0.112, 0.034, 0.009, IRON, n=28, normal=(0, 0, 1), squash=0.45)


def ram_shin(p):
    """Down to the ankle; the foot is its own part."""
    L = SHIN_BONE
    turn(p, [(0.030, -0.034), (0.058, -0.034), (0.064, -0.026), (0.064, 0.026), (0.058, 0.034), (0.030, 0.034)], IRON, axis=X, sides=22, smooth=30)
    for s in (-1, 1):
        bar(p, [(0, s * 0.040, 0.010), (0, s * 0.052, -0.17), (0, s * 0.070, -L + 0.100)], 0.066, 0.020, up=(1, 0, 0), taper=1.2)
    block(p, 0.17, 0.17, L - 0.22, at(0, 0, -L + 0.115, 0, 0, 5), leaf=0.05, bite=0.010, taper=0.25)
    slate(p, [(-0.070, 0.045), (0.070, 0.050), (0.100, -0.08), (0.070, -0.27), (-0.06, -0.28), (-0.095, -0.09)], 0.036, at(0.004, -0.098, 0, -3, 0, 0) @ XZ, bite=0.011, flakes=2)
    turn(p, [(0.0, -0.085), (0.036, -0.085), (0.042, -0.078), (0.042, 0.078), (0.036, 0.085), (0.0, 0.085)], IRON, axis=X, origin=(0, 0, -L_SHIN), sides=22, smooth=30)


def ram_foot(p):
    """A splayed foot of three slabs on a block. It hangs from the ankle and stands level."""
    g = Matrix.Translation((0, -ANKLE_DY, -H_FOOT))
    n = len(p.objects)
    block(p, 0.26, 0.30, 0.115, at(0.010, -0.030, 0.0), leaf=0.055, bite=0.012, taper=0.15)
    for x, yaw in ((-0.085, -14), (0.010, 0), (0.105, 14)):
        slate(p, [(-0.040, 0.03), (0.040, 0.03), (0.044, -0.09), (0.012, -0.155), (-0.020, -0.145), (-0.044, -0.08)], 0.050, at(x, -0.150, 0.0285, 4, 0, yaw), bite=0.006, flakes=1, step=0.013)
    place(p, n, g)


def _mirror(pos):
    return (-pos[0], pos[1], pos[2])


RAM = {
    "root": (None, None, (0, 0, 0), (0, 0, 0)),
    "pelvis": ("ram_pelvis", "root", WAIST, (0, 0, 0)),
    "waist": ("ram_torso", "pelvis", (0, 0, 0), (0, 0, 0)),
    "head": ("ram_head", "waist", (0, -0.665, 0.360), (6, 0, 0)),
    "shoulder_l": ("ram_upper_arm_l", "waist", SHOULDER, (ARM[0], 0, 0)),
    "elbow_l": ("ram_forearm_l", "shoulder_l", (0, 0, -L_UP), (ARM[1], 0, 0)),
    "wrist_l": ("ram_fist_l", "elbow_l", (0, 0, -L_FORE), (-(ARM[0] + ARM[1]), 0, 0)),
    "shoulder_r": ("ram_upper_arm_r", "waist", _mirror(SHOULDER), (ARM[0], 0, 0)),
    "elbow_r": ("ram_forearm_r", "shoulder_r", (0, 0, -L_UP), (ARM[1], 0, 0)),
    "wrist_r": ("ram_fist_r", "elbow_r", (0, 0, -L_FORE), (-(ARM[0] + ARM[1]), 0, 0)),
    "hip_l": ("ram_thigh_l", "pelvis", HIPS, (LEG[0], 0, 0)),
    "knee_l": ("ram_shin_l", "hip_l", (0, 0, -L_THIGH), (LEG[1], 0, 0)),
    "ankle_l": ("ram_foot_l", "knee_l", (0, 0, -L_SHIN), (-(LEG[0] + LEG[1]), 0, 0)),
    "hip_r": ("ram_thigh_r", "pelvis", _mirror(HIPS), (LEG[0], 0, 0)),
    "knee_r": ("ram_shin_r", "hip_r", (0, 0, -L_THIGH), (LEG[1], 0, 0)),
    "ankle_r": ("ram_foot_r", "knee_r", (0, 0, -L_SHIN), (-(LEG[0] + LEG[1]), 0, 0)),
}
RAM_PARTS = dict(ram_pelvis=ram_pelvis, ram_torso=ram_torso, ram_head=ram_head)
PIVOTS = {"ram_pelvis": "turntable, 80 above the floor", "ram_torso": "turntable; yaws about Z for the wide swing", "ram_head": "neck collar; nods about X"}
for _n, _f, _w in (("ram_upper_arm", ram_upper_arm, "shoulder"), ("ram_forearm", ram_forearm, "elbow"), ("ram_fist", ram_fist, "wrist; stands level on the floor"), ("ram_thigh", ram_thigh, "hip"),
                   ("ram_shin", ram_shin, "knee"), ("ram_foot", ram_foot, "ankle; stands level on the floor")):
    RAM_PARTS[_n + "_l"], RAM_PARTS[_n + "_r"] = _f, mirrored(_f)
    PIVOTS[_n + "_l"] = PIVOTS[_n + "_r"] = _w + "; hangs to -Z, hinge X"
for _n, _f in RAM_PARTS.items():
    piece("kit.practice." + _n, front="-Y", pivot=PIVOTS[_n])(_f)


@piece("kit.practice.ram_assembled", front="-Y", pivot="floor under the middle", preview_only=True, joints=joints(RAM),
       axes="Blender space, right-handed, Z up, front -Y; Unreal flips Y. Rotations are XYZ Euler in degrees in the parent's frame")
def _(p):
    assemble(p, RAM, RAM_PARTS)
