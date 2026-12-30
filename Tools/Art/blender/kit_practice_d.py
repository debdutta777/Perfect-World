"""Gear of the practice hall: a padded bamboo pole, a lens lamp that blinds whatever charges into its beam, and a wedge that stops a roller."""
import math

from mathutils import Matrix, Vector

from kit_practice_lib import (BAMBOO, BRASS, CANVAS, IRON, LEATHER, POLISH, ROPE, RUST, X, Y, Z, at, bamboo, bar, bolts, clean, hoop, knot, lash, pipe, place, strands, turn, wind)
from kit_tower_lib import dial_marks, loft
from pwkit import piece

RED = "practice_canvas_red"


def pad(p, z0, z1, r, n=72):
    """Kapok under canvas: four sewn panels, gathered under the cord, round at the end and a little lumpy from use."""
    keys = [(0.0, 0.62), (0.05, 0.70), (0.10, 0.74), (0.14, 0.70), (0.20, 0.90), (0.32, 1.0), (0.55, 1.02), (0.74, 0.985)]
    keys += [(1 - 0.26 * (1 - math.sin(a)), 0.985 * math.cos(a)) for a in [math.radians(12 * i) for i in range(1, 8)]]
    lump = [p.rng.uniform(0, math.tau) for _ in range(3)]
    rings = []
    for t, k in keys:
        ring = []
        for i in range(n):
            a = math.tau * i / n
            seam = 1 - 0.040 * math.exp(-(math.sin(a * 2) / 0.12) ** 2)
            pucker = 1 + 0.05 * math.cos(a * 14) * max(0.0, 1 - t / 0.24)
            soft = 1 + 0.012 * math.sin(3 * a + lump[0] + 5 * t) + 0.008 * math.sin(5 * a + lump[1] - 9 * t)
            ring.append((r * k * seam * pucker * soft * math.cos(a), r * k * seam * pucker * soft * math.sin(a), z0 + (z1 - z0) * t))
        rings.append(ring)
    loft(p, rings, CANVAS, bevel=0, smooth=60)


@piece("kit.practice.padded_bamboo", size="180 long, 3.6 across, pads 11 across", pivot="between the hands; points to +Z", grip_radius_cm=1.75, hands_cm=[[0, 0, -28], [0, 0, 28]], tip_cm=[0, 0, 90])
def _(p):
    """A two-handed pole. Kapok under canvas at both ends, a longer pad on the striking end, cord where the hands go."""
    bamboo(p, (0, 0, -0.80), (0, 0, 0.80), 0.0178, nodes=[0.17, 0.42, 0.66, 0.90, 1.14, 1.38], bend=0.004, sides=28)
    for s, long, r in ((1, 0.34, 0.056), (-1, 0.20, 0.048)):
        n = len(p.objects)
        pad(p, 0.90 - long, 0.90, r)
        # A second skin of red canvas over the end, sewn on with thick thread: worn through to the first.
        rim = [(r * 1.035 * (1 + 0.010 * math.sin(7 * a)) * math.cos(a), r * 1.035 * (1 + 0.010 * math.sin(7 * a)) * math.sin(a)) for a in [math.tau * i / 40 for i in range(40)]]
        z0 = 0.90 - long * 0.50
        loft(p, [[(x * k, y * k, z0 + dz) for x, y in rim] for dz, k in ((0.0, 0.97), (0.002, 1.0), (0.030, 1.01), (0.066, 1.0), (0.068, 0.97))], RED, bevel=0.0, smooth=60)
        for z in (z0 + 0.008, z0 + 0.060):
            st = []
            for i in range(26):
                a = math.tau * i / 26
                q = lambda b, dz: (r * 1.052 * math.cos(b), r * 1.052 * math.sin(b), z + dz)
                st.append([q(a, -0.003), q(a + 0.10, 0.003)])
            strands(p, st, 0.0011, ROPE, sides=5)
        for z in (0.90 - long * 0.93, 0.90 - long * 0.86):
            wind(p, z - 0.009, z + 0.009, r * 0.735, 0.0046, 0.0022, ROPE, sides=6)
        knot(p, (r * 0.80, 0, 0.90 - long * 0.895), 0.0085, ROPE, axis=(1, 0, 0))
        if s < 0:
            place(p, n, Matrix.Rotation(math.pi, 4, "X"))
    for c in (-0.28, 0.28):
        wind(p, c - 0.085, c + 0.085, 0.0178, 0.0046, 0.0023, ROPE, sides=6)
        for e in (-0.092, 0.092):
            wind(p, c + e - 0.006, c + e + 0.006, 0.0178, 0.0032, 0.0016, RED, sides=6)


# ------------------------------------------------------------ lens lamp
@piece("kit.practice.lens_lamp", front="-Y, where the beam goes", pivot="base, middle", size_cm=[25, 34, 36], beam_cm=[0, -17, 16], handle_cm=[0, 1, 33.5])
def _(p):
    """A signal lamp: a riveted drum with a stepped lens as wide as a plate, a finned chimney, a carrying handle and a battery case."""
    c = Vector((0, 0, 0.160))
    turn(p, [(0.0, -0.110), (0.070, -0.110), (0.094, -0.100), (0.102, -0.080), (0.102, 0.085), (0.112, 0.090), (0.112, 0.128), (0.106, 0.134), (0.098, 0.134), (0.096, 0.100), (0.0, 0.098)], IRON, axis=(0, -1, 0), origin=c, sides=56, smooth=34)
    turn(p, [(0.099, 0.120), (0.120, 0.120), (0.124, 0.126), (0.124, 0.148), (0.118, 0.154), (0.100, 0.154), (0.096, 0.146), (0.096, 0.128)], BRASS, axis=(0, -1, 0), origin=c, sides=64, smooth=40)
    # The reflector behind the light, then the stepped lens.
    turn(p, [(0.094, 0.128), (0.080, 0.080), (0.058, 0.040), (0.030, 0.018), (0.0, 0.014), (0.0, 0.010), (0.096, 0.100)], "practice_polish", axis=(0, -1, 0), origin=c, sides=56, smooth=50)
    turn(p, [(0.0, 0.026), (0.010, 0.026), (0.012, 0.034), (0.012, 0.056), (0.008, 0.066), (0.0, 0.069)], "practice_lamp_core", axis=(0, -1, 0), origin=c, sides=20)
    prof = [(0.0, 0.158), (0.018, 0.1565), (0.034, 0.151)]
    for r in (0.034, 0.052, 0.068, 0.083):
        prof += [(r + 0.0004, 0.1565), (r + 0.0155, 0.1485)]
    prof += [(0.0985, 0.138), (0.0985, 0.134), (0.0, 0.134)]
    turn(p, prof, "practice_lens", axis=(0, -1, 0), origin=c, sides=72, smooth=25)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        q = c + Vector((0.112 * math.cos(a), -0.137, 0.112 * math.sin(a)))
        bolts(p, IRON, [(q + Vector((0, -0.016, 0)), (0, -1, 0))], r=0.0055, h=0.004)
    for y in (-0.074, 0.070):
        hoop(p, c + Vector((0, y, 0)), 0.1022, 0.1022, 0.014, 0.003, RUST, n=48)
        bolts(p, BRASS, [(c + Vector((0.1052 * math.cos(a), y, 0.1052 * math.sin(a))), (math.cos(a), 0, math.sin(a))) for a in [math.tau * (i + 0.5) / 14 for i in range(14)]], r=0.0036, h=0.0025)
    # Chimney with fins.
    turn(p, [(0.0, 0.092), (0.034, 0.092), (0.034, 0.118), (0.0, 0.118)], IRON, axis=Z, origin=c, sides=28)
    for z in (0.104, 0.112, 0.120):
        turn(p, [(0.0, z), (0.050, z), (0.052, z + 0.0015), (0.050, z + 0.003), (0.0, z + 0.003)], IRON, axis=Z, origin=c, sides=36)
    turn(p, [(0.0, 0.126), (0.040, 0.126), (0.034, 0.138), (0.012, 0.143), (0.0, 0.143)], IRON, axis=Z, origin=c, sides=32)
    # Handle over the top: a strap frame with a leather roll, dark and shiny in the middle.
    pipe(p, [(0, -0.082, 0.262), (0, -0.092, 0.336), (0, 0.094, 0.336), (0, 0.082, 0.262)], 0.0055, POLISH, bend=0.030)
    turn(p, [(0.0, -0.052), (0.0125, -0.052), (0.0140, -0.046), (0.0135, 0.0), (0.0140, 0.046), (0.0125, 0.052), (0.0, 0.052)], LEATHER, axis=Y, origin=(0, 0.001, 0.336), sides=24)
    for y in (-0.082, 0.082):
        p.box((-0.012, y - 0.008, 0.252), (0.012, y + 0.008, 0.270), IRON, bevel=0.002)
    # Cradle and battery case. The case is the foot it stands on.
    p.box((-0.105, -0.080, 0.0), (0.105, 0.120, 0.050), IRON, bevel=0.007, segments=3)
    p.box((-0.108, -0.083, 0.036), (0.108, 0.123, 0.042), RUST, bevel=0.0015)
    for s in (-1, 1):
        bar(p, [(s * 0.098, 0.0, 0.046), (s * 0.114, 0.0, 0.095), (s * 0.114, 0.0, 0.175)], 0.030, 0.006, up=(0, 1, 0))
        turn(p, [(0.0, 0.0), (0.018, 0.0), (0.020, 0.004), (0.020, 0.012), (0.0, 0.014)], BRASS, axis=X * s, origin=(s * 0.112, 0.0, 0.160), sides=18, smooth=20)
        p.box((s * 0.107 - 0.004, 0.060, 0.012), (s * 0.107 + 0.004, 0.092, 0.034), BRASS, bevel=0.0015)
        for y in (-0.060, 0.100):
            turn(p, [(0.0, -0.002), (0.012, -0.002), (0.013, 0.004), (0.0, 0.004)], "rubber", axis=Z, origin=(s * 0.085, y, 0.0), sides=16)
    # Behind: a switch lever with a guard, a small meter and the cable from the case.
    turn(p, [(0.0, 0.106), (0.026, 0.106), (0.028, 0.110), (0.028, 0.120), (0.023, 0.122), (0.022, 0.118), (0.0, 0.118)], BRASS, axis=(0, 1, 0), origin=c + Vector((-0.030, 0, 0.030)), sides=32)
    turn(p, [(0.0, 0.1182), (0.022, 0.1182), (0.022, 0.1188), (0.0, 0.1188)], "school_paper", axis=(0, 1, 0), origin=c + Vector((-0.030, 0, 0.030)), sides=28)
    dial_marks(p, c + Vector((-0.030, 0.1190, 0.030)), (0, 1, 0), (0, 0, 1), 0.019, 10, short=0.003, long=0.006, w=0.0008, every=5, mat="school_print")
    p.box((-0.0306, 0.1192, 0.186), (-0.0294, 0.1198, 0.205), RED, bevel=0.0, rot=(0, 35, 0), pivot=(-0.030, 0.119, 0.190))
    turn(p, [(0.0, 0.106), (0.016, 0.106), (0.017, 0.110), (0.012, 0.116), (0.0, 0.116)], IRON, axis=(0, 1, 0), origin=c + Vector((0.042, 0, 0.010)), sides=24)
    bar(p, [(0.042, 0.114, 0.170), (0.042, 0.132, 0.178), (0.042, 0.146, 0.196)], 0.011, 0.006, POLISH, up=(1, 0, 0))
    pipe(p, [(-0.040, 0.118, 0.026), (-0.040, 0.142, 0.030), (-0.040, 0.142, 0.110), (-0.040, 0.100, 0.118)], 0.0042, "plastic_black", bend=0.020, sides=10)
    clean(p)


@piece("kit.practice.lens_lamp_shutter", front="-Y", pivot="hinge above the lens: at (0, -15.8, 28.2) in the lamp; -100 about X opens it", size_cm=[25, 2, 25])
def _(p):
    """The lid that keeps the beam in until the being has started to run."""
    turn(p, [(0.0, 0.0), (0.108, 0.0), (0.114, 0.004), (0.116, 0.012), (0.110, 0.014), (0.080, 0.011), (0.0, 0.016)], IRON, axis=(0, -1, 0), origin=(0, -0.004, -0.122), sides=56, smooth=35)
    turn(p, [(0.0, -0.036), (0.0055, -0.036), (0.0055, 0.036), (0.0, 0.036)], POLISH, axis=X, sides=14)
    bar(p, [(0, -0.004, 0.002), (0, -0.013, -0.030), (0, -0.021, -0.122)], 0.030, 0.005, IRON, up=(1, 0, 0))
    bolts(p, BRASS, [((0, -0.0235, z), (0, -1, 0)) for z in (-0.060, -0.122)], r=0.005, h=0.004)
    turn(p, [(0.0, 0.0), (0.005, 0.0), (0.005, 0.016), (0.011, 0.020), (0.011, 0.030), (0.0, 0.033)], BRASS, axis=(0, -1, 0), origin=(0, -0.014, -0.212), sides=18)


@piece("kit.practice.wedge", front="-Y, the thin edge", pivot="floor, middle", size_cm=[34, 46, 19])
def _(p):
    """An iron-shod wooden wedge with a rope loop: put in the drum's path it stops two tonnes."""
    p.extrude([(-0.230, 0.0), (0.230, 0.0), (0.230, 0.165), (0.205, 0.185), (0.150, 0.180), (-0.225, 0.018)], 0.34, "wood_dark", plane="yz", at=-0.17, bevel=0.006)
    for x in (-0.125, 0.125):
        bar(p, [(x, 0.236, 0.004), (x, 0.236, 0.160), (x, 0.206, 0.191), (x, 0.150, 0.186), (x, -0.228, 0.022), (x, -0.244, 0.006)], 0.052, 0.008, IRON, up=(1, 0, 0))
        bolts(p, RUST, [((x, y, 0.187 - (0.150 - y) * 0.430 + 0.004), (0, -0.40, 0.92)) for y in (0.10, -0.03, -0.16)] + [((x, 0.241, z), (0, 1, 0)) for z in (0.04, 0.12)], r=0.010, h=0.007)
    for i in range(5):                                                         # a rough strip that bites the drum
        y = 0.120 - 0.065 * i
        z = 0.186 - (0.150 - y) * 0.430
        p.box((-0.095, y - 0.012, z - 0.010), (0.095, y + 0.012, z + 0.006), IRON, bevel=0.002, rot=(23.3, 0, 0))
    loop = [(-0.060, 0.235, 0.085), (-0.062, 0.290, 0.080), (-0.045, 0.345, 0.052), (0.0, 0.372, 0.040), (0.045, 0.345, 0.052), (0.062, 0.290, 0.080), (0.060, 0.235, 0.085)]
    pipe(p, loop, 0.0095, ROPE, bend=0.02, sides=10)
