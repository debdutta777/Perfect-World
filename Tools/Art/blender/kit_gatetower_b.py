"""Gate containment towers, part 2: the crown, the stays and chains, and the services bolted on over the years.

The crown is a raking steel headframe, like the winding gear over the old Bengal coal shafts: it lowers instruments and crews beside the
rift on ropes over two spoked sheaves. Its lean and its wheels are what you recognise from far away.
Sources and estimates: see kit_gatetower.py. Pivots: headframe, mast, davit: floor, centred on the base. Wall services: wall plane, bottom
centre. Stay and chain units run along +Z from the origin so that a list can turn them to any direction."""
import math

from mathutils import Matrix, Vector

from kit_gatetower_lib import (BEACON, CABLE, CON, CON_D, FORGED, GALV, GREY, HAZ, OXIDE, SEAL, TREAD, angle, arc, bamboo, beacon_lamp, beams, chevrons,
                               cubes, discs, grating, handrail, hexes, ibeam, ladder, lashings, prisms, rect, ringpts, rivets, rods)
from pwkit import piece

FRONT, UP = (0, -1, 0), (0, 0, 1)
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
WHITE, RED = "steel_cream", "gatetower_oxide_steel"


# ------------------------------------------------------------ crown
def sheave(p, c, r, mat=GREY, rim=OXIDE):
    """A spoked rope wheel turning in the XZ plane."""
    x, y, z = c
    n = 56
    for dy in (-0.10, 0.10):
        p.tube([(x + (r + 0.05) * math.cos(math.tau * i / n), y + dy, z + (r + 0.05) * math.sin(math.tau * i / n)) for i in range(n)], 0.035, rim, sides=8, closed=True)
    prof = [(r - 0.10, -0.10), (r - 0.02, -0.11), (r + 0.045, -0.10), (r - 0.01, 0.0), (r + 0.045, 0.10), (r - 0.02, 0.11), (r - 0.10, 0.10), (r - 0.10, -0.10)]
    ob = p.lathe(prof, rim, sides=n)
    ob.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    beams(p, mat, [((x + 0.16 * math.cos(a), y + s * 0.07, z + 0.16 * math.sin(a)), (x + (r - 0.06) * math.cos(a + s * 0.1), y + s * 0.03, z + (r - 0.06) * math.sin(a + s * 0.1)), rect(0.05, 0.11), (0, 1, 0)) for s in (-1, 1) for a in [math.tau * i / 8 for i in range(8)]], 0.004)
    rods(p, FORGED, [((x, y - 0.24, z), (x, y + 0.24, z), 0.21), ((x, y - 0.48, z), (x, y + 0.48, z), 0.085)], 0.1, 24)


def headframe(p, H, dark=False):
    """H is the height of the hood. The tower of four legs leans to +X; two long back legs rake down to -X, where the taller shell takes the pull."""
    st = SEAL if dark else OXIDE
    zt = H * 0.74                      # sheave floor
    lean = H * 0.10
    r = 1.05 if H < 14 else 1.75
    foot = [(-1.6, -3.4), (3.6, -3.4), (3.6, 3.4), (-1.6, 3.4)]
    top = [(lean - 1.7, -1.35), (lean + 1.7, -1.35), (lean + 1.7, 1.35), (lean - 1.7, 1.35)]

    def leg(k, t):
        return Vector((foot[k][0] + (top[k][0] - foot[k][0]) * t, foot[k][1] + (top[k][1] - foot[k][1]) * t, 0.25 + (zt - 0.25) * t))
    s = 0.30 if H < 14 else 0.42
    beams(p, st, [(leg(k, 0), leg(k, 1), ibeam(s, s * 0.9, 0.014, 0.022), (0, 1, 0)) for k in range(4)], 0.004)
    bays = 3 if H < 14 else 4
    lv = [(1 - (1 - i / bays) ** 1.15) for i in range(bays + 1)]
    lace, girts, gus, rv = [], [], [], []
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        for i in range(bays):
            q = [leg(a, lv[i]), leg(b, lv[i]), leg(b, lv[i + 1]), leg(a, lv[i + 1])]
            nrm = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
            for e, (u, v) in zip((-0.05, 0.05), ((q[0], q[2]), (q[1], q[3]))):
                lace.append((u + nrm * e, v + nrm * e, angle(0.10, 0.011), nrm))
            girts.append((q[3], q[2], ibeam(0.20, 0.13, 0.010, 0.014), UP))
            mid = (q[0] + q[2]) / 2
            x = (q[1] - q[0]).normalized()
            y = nrm.cross(x)
            m = Matrix((x, y, nrm)).transposed().to_4x4()
            m.translation = mid - nrm * 0.075
            gus.append((m, [(-0.26, -0.18), (0.26, -0.18), (0.26, 0.18), (-0.26, 0.18)], 0.016))
            rv += [(mid - nrm * 0.075 + x * u + y * w, -nrm) for u in (-0.17, 0, 0.17) for w in (-0.10, 0.10)]
    beams(p, st, lace, 0.002)
    beams(p, st, girts, 0.003)
    prisms(p, st, gus, 0.003)
    rivets(p, st, rv, 0.022)
    # Back legs: built-up box members with battens, tied to the main frame by two struts.
    bl = []
    for y in (-1, 1):
        a, b = Vector((-4.35, y * 2.3, 0.25)), Vector((lean - 1.3, y * 1.30, zt + 0.35))
        d = (b - a).normalized()
        across = Vector((0, 1, 0)).cross(d).normalized()
        for e in (-1, 1):
            bl.append((a + across * e * s * 0.62, b + across * e * s * 0.62, ibeam(s * 0.8, s * 0.6, 0.012, 0.018), (0, 1, 0)))
        L = (b - a).length
        n = int(L / 0.9)
        beams(p, st, [(a + d * (0.4 + i * (L - 0.8) / n) - across * s * 0.62 + Vector((0, f * s * 0.42, 0)), a + d * (0.4 + (i + (1 if i % 2 else 0.0)) * (L - 0.8) / n) + across * s * 0.62 + Vector((0, f * s * 0.42, 0)), rect(0.09, 0.012), (0, 1, 0)) for i in range(n) for f in (-1, 1)], 0.002)
        for t in (0.36, 0.70):
            q = a.lerp(b, t)
            k = 0 if y < 0 else 3
            tt = (q.z - 0.25) / (zt - 0.25)
            beams(p, st, [(q, leg(k, tt), ibeam(0.18, 0.14, 0.010, 0.014), UP)], 0.003)
    beams(p, st, bl, 0.004)
    for x, y in foot + [(-4.35, -2.3), (-4.35, 2.3)]:
        cubes(p, CON_D if dark else CON, [((x - 0.48, y - 0.48, 0), (x + 0.48, y + 0.48, 0.20))], 0.02, 2)
        cubes(p, GREY, [((x - 0.36, y - 0.36, 0.20), (x + 0.36, y + 0.36, 0.245))], 0.005)
        hexes(p, FORGED, [((x + i * 0.27, y + j * 0.27, 0.245), UP) for i in (-1, 1) for j in (-1, 1)], 0.034, 0.03)
    # Sheave floor.
    c = Vector((lean, 0, zt))
    cubes(p, st, [((c.x - 2.56, y - 0.12, zt), (c.x + 2.56, y + 0.12, zt + 0.32)) for y in (-1.35, 0.0, 1.35)] + [((x - 0.10, -2.1, zt + 0.02), (x + 0.10, 2.1, zt + 0.28)) for x in (c.x - 2.45, c.x + 2.45)], 0.006)
    grating(p, c.x - 2.6, c.x + 2.6, -2.25, 2.25, zt + 0.37, GALV, 0.06, 0.045)
    q = [c + Vector((a, b, 0.37)) for a, b in ((-2.55, -2.2), (2.55, -2.2), (2.55, 2.2), (-2.55, 2.2), (-2.55, -2.2))]
    handrail(p, q)
    zs = zt + 0.40 + r + 0.15
    for y in (-0.62, 0.62):
        cubes(p, GREY, [((c.x - 0.30, y + e - 0.09, zt + 0.37), (c.x + 0.30, y + e + 0.09, zs + 0.13)) for e in (-0.40, 0.40)], 0.02, 2)
        sheave(p, (c.x, y, zs), r)
        # Ropes: one falls beside the rift, one runs back to the winder over the back legs.
        rods(p, CABLE, [((c.x + r, y, zs), (c.x + r, y, 0.0)), ((c.x - r * 0.62, y, zs + r * 0.78), (-4.6, y * 1.6, 1.4))], 0.022, 8)
    # Hood on slim posts, a wavy sheet with an eave, higher over the wheels.
    zh = zs + r + 0.45
    posts = [(c.x + a, b) for a in (-r - 0.75, r + 0.75) for b in (-1.55, 1.55)]
    beams(p, st, [((x, y, zt + 0.3), (x, y, zh + 0.02), rect(0.11, 0.11)) for x, y in posts] + [((c.x - r - 0.95, y, zh), (c.x + r + 0.95, y, zh), ibeam(0.16, 0.10, 0.008, 0.012)) for y in (-1.55, 1.55)]
          + [((x, y, zt + 1.6), (x, y * -1, zh - 0.1), rect(0.05, 0.05)) for x in (c.x - r - 0.75, c.x + r + 0.75) for y in (-1.55,)], 0.004)
    w = 2 * r + 2.3

    def hood(u, v):
        yy = (v - 0.5) * 4.0
        return c.x + (u - 0.5) * w, yy, zh + 0.10 + 0.42 * (1 - (abs(yy) / 2.0) ** 1.6) + 0.022 * math.cos(u * w / 0.152 * math.tau)
    p.sheet(hood, round(w / 0.019), 14, "corrugated_iron", (w, 4.2), thickness=0.004, smooth=60)
    # Lightning rods and obstacle lights stand clear of the hood.
    for sx in (-1, 1):
        x, top_ = c.x + sx * (r + 0.95), zh + (2.3 if sx > 0 else 1.5)
        rods(p, GALV, [((x, 1.55, zh - 0.2), (x, 1.55, top_ - 0.9), 0.030), ((x, 1.55, top_ - 0.9), (x, 1.55, top_), 0.012)], 0.02, 10)
        beams(p, GREY, [((x, 1.55, zh + 0.35), (x, 1.15, zh + 0.35), rect(0.06, 0.02))], 0.002)
        beacon_lamp(p, (x, 1.12, zh + 0.36), BEACON, 1.4)
    lx = c.x + 2.84
    ladder(p, lx, 0.9, 0.0, zt + 1.45, cage=True)
    ties_ = [((lx + e, 0.9, leg(1, t).z), (leg(1, t).x, 0.9 + e, leg(1, t).z)) for t in lv[1:-1] for e in (-0.2, 0.2)]
    beams(p, GALV, [(a, b, rect(0.05, 0.05)) for a, b in ties_], 0.002)


@piece("kit.gatetower.headframe_small")
def _(p):
    headframe(p, 9.0)


@piece("kit.gatetower.headframe_large")
def _(p):
    headframe(p, 18.0)


@piece("kit.gatetower.headframe_sealed")
def _(p):
    headframe(p, 18.0, True)
    # The wheels are pinned: a beam through the spokes and a chain round it.
    z = 18 * 0.74 + 0.40 + 1.90
    beams(p, HAZ, [((1.8 - 1.0, -1.25, z + 0.9), (1.8 - 1.0, 1.25, z + 0.9), ibeam(0.24, 0.18, 0.014, 0.02))], 0.004)


@piece("kit.gatetower.seal_lid")
def _(p):
    """Low black lid over the 8-sided top of a sealed tower: eight lapped plates and a riveted crown disc."""
    R = 5.0 / math.cos(math.pi / 8)
    ang = [math.radians(-90 + 22.5 + 45 * k) for k in range(8)]
    for k in range(8):
        a, b = ang[k - 1], ang[k]
        lo = [Vector((R * math.cos(t), R * math.sin(t), 0.40)) for t in (a, b)]
        hi = [Vector((1.4 * math.cos(t), 1.4 * math.sin(t), 1.55)) for t in (b, a)]
        q = lo + hi
        n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
        x = (q[1] - q[0]).normalized()
        y = n.cross(x)
        m = Matrix((x, y, n)).transposed().to_4x4()
        m.translation = q[0]
        inv = m.inverted()
        prisms(p, SEAL, [(m, [tuple((inv @ v)[:2]) for v in q], 0.05 + 0.012 * (k % 2))], 0.006)
        d = (hi[1] - lo[0]).normalized()
        beams(p, SEAL, [(lo[0], hi[1], ibeam(0.26, 0.22, 0.014, 0.02), n)], 0.005)
        rivets(p, SEAL, [(lo[0] + d * (0.25 + 0.2 * i) + x * e + n * 0.065, n) for i in range(18) for e in (0.20,)], 0.02)
    p.lathe([(0, 1.45), (1.65, 1.45), (1.65, 1.58), (1.45, 1.66), (0.5, 1.72), (0, 1.72)], SEAL, sides=40)
    rivets(p, SEAL, [((1.52 * math.cos(t), 1.52 * math.sin(t), 1.63), (0.3 * math.cos(t), 0.3 * math.sin(t), 1)) for t in [math.tau * i / 28 for i in range(28)]], 0.035)


@piece("kit.gatetower.mast")
def _(p):
    """Lightning mast in obstacle bands: a three-legged lattice 9 m tall with a rod to 11.5 m, a down conductor and a red light."""
    n, H = 6, 9.0
    ang = [math.radians(90 + 120 * k) for k in range(3)]

    def leg(k, z):
        r = 0.42 * (1 - 0.68 * z / H)
        return Vector((r * math.cos(ang[k]), r * math.sin(ang[k]), z))
    for i in range(n):
        a, b = H * i / n, H * (i + 1) / n
        mat = WHITE if i % 2 else RED
        rods(p, mat, [(leg(k, a), leg(k, b), 0.030) for k in range(3)], 0.03, 10)
        rods(p, mat, [(leg(k, a), leg((k + 1) % 3, (a + b) / 2), 0.012) for k in range(3)] + [(leg((k + 1) % 3, (a + b) / 2), leg(k, b), 0.012) for k in range(3)] + [(leg(k, b), leg((k + 1) % 3, b), 0.012) for k in range(3)], 0.012, 6)
        discs(p, GREY, [(leg(k, b - 0.012), UP) for k in range(3)], 0.055, 0.024, 12, 1.0)
    rods(p, GALV, [((0, 0, H - 0.2), (0, 0, H + 1.5), 0.022), ((0, 0, H + 1.5), (0, 0, H + 2.5), 0.009)], 0.02, 10)
    rods(p, "brass", [(leg(0, 0) + Vector((0.05, 0.03, 0)), leg(0, H) + Vector((0.05, 0.03, 0.4)))], 0.008, 8)
    prisms(p, GREY, [(Matrix.Translation((0, 0, z)), [(0.24 * math.cos(math.tau * i / 12), 0.24 * math.sin(math.tau * i / 12)) for i in range(12)], 0.02) for z in (H, H * 0.6)], 0.002)
    beacon_lamp(p, (0.13, 0, H + 0.02), BEACON, 1.0)
    cubes(p, GREY, [((-0.55, -0.55, 0), (0.55, 0.55, 0.03))], 0.005)
    hexes(p, FORGED, [((i * 0.45, j * 0.45, 0.03), UP) for i in (-1, 1) for j in (-1, 1)], 0.026)


@piece("kit.gatetower.davit")
def _(p):
    """A small maintenance derrick with a chain block. Arm reaches 4.6 m to -Y, 5 m high."""
    cubes(p, GREY, [((-0.5, -0.5, 0), (0.5, 0.5, 0.04))], 0.006)
    hexes(p, FORGED, [((i * 0.4, j * 0.4, 0.04), UP) for i in (-1, 0, 1) for j in (-1, 1)], 0.03)
    rods(p, HAZ, [((0, 0, 0.03), (0, 0, 3.6))], 0.13, 20)
    rods(p, HAZ, [((0, 0, 2.2), (0, 0, 2.4)), ((0, 0, 0.6), (0, 0, 0.72))], 0.18, 20)
    beams(p, HAZ, [((0, 0.6, 3.45), (0, -4.6, 5.0), ibeam(0.26, 0.15, 0.010, 0.014)), ((0, -0.05, 1.7), (0, -2.0, 4.15), rect(0.12, 0.12))], 0.005)
    rods(p, CABLE, [((0, -4.4, 4.82), (0, -4.4, 2.4))], 0.010, 8)
    rods(p, GREY, [((0.09, -4.4, 4.72), (-0.09, -4.4, 4.72), 0.13)], 0.1, 20)
    cubes(p, HAZ, [((-0.12, -4.5, 2.0), (0.12, -4.3, 2.4))], 0.03, 2)
    p.tube(arc((0, -4.4, 1.86), 0.075, 90, -150, 14, "yz"), 0.018, FORGED, sides=8)
    cubes(p, GREY, [((-0.22, 0.20, 0.7), (0.22, 0.50, 1.25))], 0.02, 2)


# ------------------------------------------------------------ stays and chains (along +Z)
@piece("kit.gatetower.stay_cable")
def _(p):
    """Ten metres of sheathed stay with the raised helix that breaks up rain-driven shaking. Lists may scale it along Z by a few per cent."""
    rods(p, CABLE, [((0, 0, z), (0, 0, z + 2.5)) for z in (0, 2.5, 5.0, 7.5)], 0.085, 18)
    p.tube([(0.087 * math.cos(z * 2.6), 0.087 * math.sin(z * 2.6), z) for z in [10 * i / 90 for i in range(91)]], 0.006, CABLE, sides=8)


@piece("kit.gatetower.stay_socket")
def _(p):
    """End fitting: fork, pin, conical socket, rubber boot. 2.2 m."""
    cubes(p, OXIDE, [((s * 0.16 - 0.04, -0.20, -0.25), (s * 0.16 + 0.04, 0.20, 0.55)) for s in (-1, 1)], 0.02, 2)
    rods(p, FORGED, [((-0.28, 0, 0), (0.28, 0, 0))], 0.10, 24)
    p.lathe([(0, 0.50), (0.24, 0.50), (0.26, 0.56), (0.26, 0.95), (0.20, 1.05), (0.17, 1.55), (0, 1.55)], OXIDE, sides=32)
    p.lathe([(0.16, 1.50), (0.175, 1.52), (0.165, 1.60), (0.178, 1.66), (0.160, 1.74), (0.170, 1.80), (0.12, 2.15), (0.084, 2.20)], "rubber", sides=28)
    hexes(p, FORGED, [((s * 0.28, 0, 0), (s, 0, 0)) for s in (-1, 1)], 0.075, 0.05)


@piece("kit.gatetower.stay_anchor")
def _(p):
    """Ground anchor for two stays: a stepped concrete block , sloping face to -Y, plates standing up through it."""
    prisms(p, CON, [(Matrix.Translation((-1.5, 0, 0)) @ SIDE, [(-1.8, 0), (1.8, 0), (1.8, 0.9), (0.9, 2.1), (-0.5, 2.1), (-1.8, 0.7)], 3.0)], 0.04, jitter=0.012)
    cubes(p, CON_D, [((-1.8, -2.15, 0), (1.8, 2.15, 0.28))], 0.03, 2)
    prisms(p, OXIDE, [(Matrix.Translation((x + e - 0.025, 0, 0)) @ SIDE, [(-0.55, 1.4), (0.75, 1.4), (0.45, 2.75), (0.10, 2.95), (-0.25, 2.75)], 0.05) for x in (-0.7, 0.7) for e in (-0.10, 0.10)], 0.008)
    rods(p, FORGED, [((x - 0.24, 0.10, 2.65), (x + 0.24, 0.10, 2.65)) for x in (-0.7, 0.7)], 0.09, 20)
    chevrons(p, -1.45, 1.45, 0.34, 0.60, -1.805)
    rods(p, GALV, [((1.3, 1.82, 0.25), (1.3, 1.82, 1.1)), ((1.3, 1.82, 1.1), (0.8, 0.8, 2.13))], 0.012, 8)


@piece("kit.gatetower.chain")
def _(p):
    """Four metres of stud-link chain, the size used to moor ships. Links 0.66 long."""
    n = 9
    pitch = 4.0 / n
    r, wdt = 0.062, 0.135
    for k in range(n):
        c = (k + 0.5) * pitch
        h = pitch / 2 + r - wdt
        q = [(wdt * math.cos(t), h + wdt * math.sin(t)) for t in [math.pi * i / 9 for i in range(10)]] + [(wdt * math.cos(t), -h + wdt * math.sin(t)) for t in [math.pi + math.pi * i / 9 for i in range(10)]]
        tw = p.rng.uniform(-0.12, 0.12)
        f = Matrix.Rotation((math.pi / 2 if k % 2 else 0) + tw, 4, "Z")
        p.tube([tuple(f @ Vector((u, 0, c + v))) for u, v in q], r, FORGED, sides=12, closed=True)
        rods(p, FORGED, [(f @ Vector((-wdt, 0, c)), f @ Vector((wdt, 0, c)))], r * 0.62, 10)


@piece("kit.gatetower.chain_lug")
def _(p):
    """The plate a chain ends on. Pivot: centre of the lug on the wall plane; it stands 0.55 out."""
    cubes(p, SEAL, [((-0.52, -0.06, -0.52), (0.52, 0.0, 0.52))], 0.012, 2)
    prisms(p, SEAL, [(Matrix.Translation((x - 0.035, 0, 0)) @ SIDE, [(-0.05, -0.36), (-0.30, -0.24), (-0.55, -0.12), (-0.55, 0.12), (-0.30, 0.24), (-0.05, 0.36)], 0.07) for x in (-0.13, 0.13)], 0.012)
    rods(p, FORGED, [((-0.26, -0.40, 0), (0.26, -0.40, 0))], 0.075, 20)
    hexes(p, FORGED, [((a, -0.06, b), FRONT) for a in (-0.40, 0.40) for b in (-0.40, -0.13, 0.13, 0.40)] + [((0.26, -0.40, 0), (1, 0, 0)), ((-0.26, -0.40, 0), (-1, 0, 0))], 0.042, 0.035)


@piece("kit.gatetower.raker")
def _(p):
    """Twelve metres of raking prop along +Z: a 1.8 m square laced mast with flanged, bolted ends. Units butt end to end."""
    a, H = 0.9, 12.0
    q = [(-a, -a), (a, -a), (a, a), (-a, a)]
    beams(p, SEAL, [((x, y, 0), (x, y, H), angle(0.26, 0.026, -1 if x > 0 else 1, -1 if y > 0 else 1), (0, 1, 0)) for x, y in q], 0.004)
    lace, rv = [], []
    for k in range(4):
        (x0, y0), (x1, y1) = q[k], q[(k + 1) % 4]
        n = Vector((y1 - y0, x0 - x1, 0)).normalized()
        for i in range(6):
            z0, z1 = 2.0 * i + 0.12, 2.0 * i + 1.88
            s, e = ((x0, y0), (x1, y1)) if i % 2 else ((x1, y1), (x0, y0))
            lace.append((Vector((*s, z0)) + n * 0.03, Vector((*e, z1)) + n * 0.03, angle(0.12, 0.013), n))
            lace.append((Vector((x0, y0, 2.0 * i + 0.06)) + n * 0.03, Vector((x1, y1, 2.0 * i + 0.06)) + n * 0.03, angle(0.11, 0.012), n))
            for u in (0.10, 0.90):
                c = Vector((x0, y0, 2.0 * i + 0.10)).lerp(Vector((x1, y1, 2.0 * i + 0.10)), u) + n * 0.05
                rv += [(c + Vector((0, 0, h)), n) for h in (-0.03, 0.10, 0.22)]
    beams(p, SEAL, lace, 0.002)
    rivets(p, SEAL, rv, 0.024)
    for z in (0.0, H - 0.04):
        cubes(p, SEAL, [((x - 0.26, y - 0.26, z), (x + 0.26, y + 0.26, z + 0.04)) for x, y in q], 0.004)
        hexes(p, FORGED, [((x + i * 0.19, y + j * 0.19, z + 0.04 if z < 1 else z), UP if z < 1 else (0, 0, -1)) for x, y in q for i in (-1, 1) for j in (-1, 1)], 0.03, 0.026)


@piece("kit.gatetower.raker_foot")
def _(p):
    """The thrust block under a prop, 5.4 x 5.4 x 2.6, sloping towards the tower at -X, with its bearing pad and holding bolts."""
    prisms(p, CON_D, [(Matrix.Translation((0, 2.4, 0)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), [(-2.4, 0), (2.4, 0), (2.4, 1.6), (1.5, 2.6), (-1.6, 1.55), (-2.4, 0.8)], 4.8)], 0.05, jitter=0.015)
    cubes(p, CON_D, [((-2.7, -2.7, 0), (2.7, 2.7, 0.35))], 0.04, 2)
    n = Vector((-1.05, 0, 3.1)).normalized()
    c = Vector((-0.05, 0, 2.075))
    beams(p, GREY, [(c + Vector((0, -1.35, 0)) + n * 0.05, c + Vector((0, 1.35, 0)) + n * 0.05, rect(2.7, 0.12), n)], 0.01)
    t = Vector((0, 1, 0)).cross(n)
    hexes(p, FORGED, [(c + n * 0.11 + t * (i * 1.24) + Vector((0, j * 0.62, 0)), n) for i in (-1, 1) for j in (-2, -1, 1, 2)], 0.05, 0.05)
    chevrons(p, -2.3, 2.3, 0.40, 0.72, -2.405)


# ------------------------------------------------------------ services
@piece("kit.gatetower.riser")
def _(p):
    """One lift of the service riser: caged ladder, two coolant mains, a cable tray and a junction box. 2.9 x 0.85 x 4.00."""
    ladder(p, -0.95, -0.20, 0.0, 4.0, start=0.3)
    beams(p, GALV, [((-0.95 + s * 0.21, 0, z), (-0.95 + s * 0.21, -0.20, z), rect(0.05, 0.008)) for s in (-1, 1) for z in (0.5, 2.0, 3.5)], 0.001)
    for x, r, m in ((0.05, 0.11, GREY), (0.42, 0.085, "steel_blue")):
        rods(p, m, [((x, -0.22, 0.0), (x, -0.22, 4.0))], r, 22)
        rods(p, m, [((x, -0.22, z), (x, -0.22, z + 0.035)) for z in (0.02, 0.058)], r * 1.55, 24)
        hexes(p, FORGED, [((x + r * 1.3 * math.cos(t), -0.22 + r * 1.3 * math.sin(t), 0.093), UP) for t in [math.tau * i / 8 for i in range(8)]], 0.013)
        cubes(p, OXIDE, [((x - r - 0.05, -0.23, z), (x + r + 0.05, 0.0, z + 0.06)) for z in (1.2, 3.1)], 0.004)
    cubes(p, GALV, [((0.78, -0.16, 0.0), (0.785, -0.06, 4.0)), ((1.20, -0.16, 0.0), (1.205, -0.06, 4.0))] + [((0.78, -0.075, 0.1 + 0.25 * i), (1.205, -0.06, 0.14 + 0.25 * i)) for i in range(16)], 0.001)
    rods(p, "wire_black", [((0.84 + 0.055 * i, -0.10 - 0.012 * (i % 2), 0.0), (0.84 + 0.055 * i, -0.10 - 0.012 * (i % 2), 4.0), 0.022 + 0.004 * (i % 3)) for i in range(6)], 0.02, 8)
    cubes(p, GREY, [((1.02, -0.34, 1.35), (1.42, -0.165, 1.95)), ((1.04, -0.352, 1.37), (1.40, -0.338, 1.93))], 0.008, 2)
    p.tube([(1.2, -0.25, 1.35), (1.2, -0.25, 1.15), (1.1, -0.18, 1.0), (1.06, -0.12, 0.85)], 0.018, "wire_black", sides=8)


@piece("kit.gatetower.cooling_rack")
def _(p):
    """Four fans on a finned coil, carried on wall brackets. 3.5 x 1.25 x 2.75."""
    w, y0, y1, h = 1.72, -1.10, -0.35, 2.55
    cubes(p, GALV, [((-w, y0, 0.12), (-w + 0.05, y1, h)), ((w - 0.05, y0, 0.12), (w, y1, h)), ((-w, y0, h), (w, y1, h + 0.05)), ((-w, y0, 0.07), (w, y1, 0.12)), ((-0.03, y0, 0.12), (0.03, y1, h)), ((-w, y0, 1.31), (w, y1, 1.36))], 0.004)
    cubes(p, "steel_bare", [((-w + 0.05 + i * 0.030, y1 - 0.16, 0.13), (-w + 0.054 + i * 0.030, y1 - 0.01, h - 0.01)) for i in range(111)], 0)
    beams(p, OXIDE, [((x, 0.0, 0.0), (x, y0 - 0.05, 0.0), ibeam(0.14, 0.12, 0.008, 0.012)) for x in (-1.4, 0, 1.4)] + [((x, 0.0, h), (x, y1, h), rect(0.08, 0.08)) for x in (-1.4, 1.4)], 0.003)
    prisms(p, OXIDE, [(Matrix.Translation((x - 0.008, 0, 0)) @ SIDE, [(-0.02, -0.07), (-0.95, -0.07), (-0.02, -0.72)], 0.016) for x in (-1.4, 0, 1.4)], 0.002)
    for cx in (-0.87, 0.87):
        for cz in (0.715, 1.955):
            q = (cx, y0, cz)
            ob = p.lathe([(0.55, 0.02), (0.55, -0.02), (0.50, -0.12), (0.485, -0.12), (0.485, 0.02)], GREY, sides=40)
            ob.data.transform(Matrix.Translation(q) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
            front = Matrix(((1, 0, 0, cx), (0, 0, -1, y0), (0, 1, 0, cz), (0, 0, 0, 1)))
            cubes(p, GALV, [((cx - 0.82, y0 + 0.004, cz - 0.59), (cx + 0.82, y0 + 0.012, cz - 0.545)), ((cx - 0.82, y0 + 0.004, cz + 0.545), (cx + 0.82, y0 + 0.012, cz + 0.59)),
                            ((cx - 0.82, y0 + 0.004, cz - 0.545), (cx - 0.53, y0 + 0.012, cz + 0.545)), ((cx + 0.53, y0 + 0.004, cz - 0.545), (cx + 0.82, y0 + 0.012, cz + 0.545))], 0)
            t0 = p.rng.uniform(0, 1)
            for b in range(7):
                a = t0 + math.tau * b / 7

                def blade(u, v, a=a):
                    rr, tt = 0.11 + 0.35 * u, a + (v - 0.5) * 0.62
                    return tuple(front @ Vector((rr * math.cos(tt), rr * math.sin(tt), 0.02 + (v - 0.5) * 0.13)))
                p.sheet(blade, 4, 4, "plastic_black", (0.3, 0.2), thickness=0.008)
            rods(p, GREY, [((cx, y0 - 0.05, cz), (cx, y0 + 0.2, cz))], 0.115, 20)
            for r in (0.12, 0.21, 0.30, 0.39, 0.48):
                p.tube(ringpts((cx, y0 - 0.125, cz), r, 28), 0.004, GALV, sides=8, closed=True)
            rods(p, GALV, [((cx, y0 - 0.128, cz), (cx + 0.5 * math.cos(t), y0 - 0.12, cz + 0.5 * math.sin(t))) for t in [math.tau * i / 6 for i in range(6)]], 0.006, 6)
    p.tube([(-1.5, -0.42, h + 0.05), (-1.5, -0.42, h + 0.17), (1.5, -0.42, h + 0.17), (1.5, -0.12, h + 0.17), (1.5, -0.12, -0.6)], 0.045, GREY, sides=14)
    cubes(p, GREY, [((1.30, y0 - 0.16, 0.2), (1.62, y0 - 0.012, 0.42))], 0.01, 2)


@piece("kit.gatetower.sensor_rack")
def _(p):
    """Instruments that watch the rift: a drum dome, two flat arrays, a horn and a lens box on a pipe frame. 2.7 x 1.4 x 2.8."""
    rods(p, GALV, [((x, -0.55, 0.0), (x, -0.55, 2.7)) for x in (-1.1, 1.1)] + [((-1.3, -0.55, z), (1.3, -0.55, z)) for z in (0.35, 1.45, 2.45)] + [((x, 0, z), (x, -0.55, z)) for x in (-1.1, 1.1) for z in (0.35, 2.45)] + [((x, 0, 2.45), (x, -0.55, 1.45)) for x in (-1.1, 1.1)], 0.034, 12)
    cubes(p, OXIDE, [((x - 0.13, -0.025, z - 0.13), (x + 0.13, 0.0, z + 0.13)) for x in (-1.1, 1.1) for z in (0.35, 2.45)], 0.004)
    p.lathe([(0, 1.52), (0.30, 1.52), (0.33, 1.56), (0.33, 1.95), (0.29, 2.13), (0.18, 2.25), (0, 2.29)], "plastic_white", sides=36, origin=(-0.62, -0.72, 0), bevel=0.004)
    p.lathe([(0, 1.46), (0.20, 1.46), (0.20, 1.53), (0, 1.53)], GREY, sides=24, origin=(-0.62, -0.72, 0))
    for x, z, tilt in ((0.28, 1.95, -14), (0.86, 1.95, 10)):
        p.box((x - 0.23, -0.78, z - 0.42), (x + 0.23, -0.70, z + 0.42), "plastic_white", bevel=0.02, segments=3, rot=(8, 0, tilt))
        p.box((x - 0.05, -0.72, z - 0.10), (x + 0.05, -0.56, z + 0.10), GREY, bevel=0.006)
    p.box((-0.98, -1.05, 0.62), (-0.46, -0.58, 1.02), "steel_cream", bevel=0.012, segments=2, rot=(-14, 0, 0))
    rods(p, "glass_dark", [((-0.72, -1.06, 0.72), (-0.72, -1.13, 0.70))], 0.12, 24)
    rods(p, GREY, [((-0.72, -1.05, 0.72), (-0.72, -1.18, 0.688))], 0.15, 24)
    p.lathe([(0.055, 0.0), (0.06, 0.18), (0.24, 0.55), (0.25, 0.57), (0.23, 0.56), (0.05, 0.19)], "steel_bare", sides=28, origin=(0, 0, 0)).data.transform(Matrix.Translation((0.35, -0.62, 0.85)) @ Matrix.Rotation(math.radians(98), 4, "X"))
    cubes(p, GREY, [((0.78, -0.76, 0.50), (1.22, -0.585, 1.18))], 0.010, 2)
    for i in range(4):
        p.tube([(0.85 + 0.08 * i, -0.66, 0.50), (0.85 + 0.07 * i, -0.60, 0.25 - 0.03 * i), (0.5 + 0.1 * i, -0.4, 0.05), (0.3, -0.05, -0.10)], 0.010, "wire_black", sides=8)
    rods(p, GALV, [((1.1, -0.55, 2.7), (1.1, -0.55, 4.1), 0.013), ((-1.1, -0.55, 2.7), (-1.1, -0.55, 3.5), 0.013)], 0.013, 8)


@piece("kit.gatetower.warning_lamp")
def _(p):
    """Red obstacle light on an outrigger, 1.2 m off the wall, with its own guard and conduit."""
    cubes(p, OXIDE, [((-0.16, -0.02, -0.30), (0.16, 0.0, 0.10))], 0.004)
    beams(p, OXIDE, [((0, 0, 0), (0, -1.25, 0), ibeam(0.10, 0.08, 0.006, 0.008)), ((0, 0, -0.25), (0, -0.8, -0.05), rect(0.05, 0.05))], 0.002)
    beacon_lamp(p, (0, -1.10, 0.05), BEACON, 1.7)
    p.tube([(0.05, -1.05, 0.06), (0.05, -0.5, 0.075), (0.05, -0.02, 0.075), (0.05, -0.02, -0.6)], 0.012, GALV, sides=8)
    hexes(p, FORGED, [((i * 0.11, -0.02, z), FRONT) for i in (-1, 1) for z in (-0.24, 0.05)], 0.018)


# ------------------------------------------------------------ the repair crew's bamboo
@piece("kit.gatetower.scaffold")
def _(p):
    """One bay of bamboo scaffold, 4.0 wide, 1.25 deep, 4.0 high: two rows of standards, tied with jute, planked at 2 m, part netted.
    Bays stack and stand side by side; the pole ends overlap on purpose."""
    ys, xs = (-0.22, -1.12), (-1.95, -0.65, 0.65, 1.95)
    poles, ties = [], []
    for x in xs:
        for y in ys:
            e = p.rng.uniform(-0.04, 0.04)
            poles.append(((x + e, y, -0.10), (x - e, y + p.rng.uniform(-0.02, 0.02), 4.0 + p.rng.uniform(0.08, 0.35)), 0.047))
    for z in (0.12, 1.95, 3.78):
        for y in ys:
            s = -0.07 if y < -0.6 else 0.07
            poles.append(((-2.15, y + s, z + p.rng.uniform(-0.03, 0.03)), (2.15, y + s, z + p.rng.uniform(-0.03, 0.03)), 0.036))
            ties += [(x, y + s * 0.5, z) for x in xs]
        for x in xs:
            poles.append(((x + 0.09, -1.32, z + 0.07), (x + 0.09, -0.02, z + 0.07), 0.034))
    poles += [((-1.95, -1.24, 2.95), (1.95, -1.24, 2.98), 0.032), ((-1.9, -1.27, 0.15), (1.9, -1.27, 3.75), 0.036)]
    bamboo(p, poles)
    lashings(p, ties)
    for i in range(4):
        y = -1.02 + i * 0.225
        p.box((-2.05 + p.rng.uniform(-0.08, 0.05), y, 2.055), (2.0 + p.rng.uniform(-0.05, 0.1), y + 0.205, 2.090), "wood_grey", bevel=0.004, grain="x", rot=(0, p.rng.uniform(-0.2, 0.2), p.rng.uniform(-0.6, 0.6)), jitter=0.004, cuts=2)

    def net(u, v):
        x = -1.95 + 2.7 * u
        return x, -1.40 - 0.035 * math.sin(u * 9 + v * 2) * (0.4 + v * (1 - v) * 2) - 0.012 * math.sin(u * 31), 0.35 + 3.35 * v - 0.16 * math.sin(math.pi * u * 2.08) ** 2 * (1 if v > 0.5 else -0.4)
    p.sheet(net, 44, 20, "gatetower_net", (2.7, 3.35), thickness=0.002)


@piece("kit.gatetower.stair_bay")
def _(p):
    """One lift of the escape stair: two flights of ten risers of 0.20 in a steel frame, 3.2 x 2.5 x 4.0. Pivot: wall plane, bottom centre."""
    X, Y = 1.55, 2.45
    beams(p, GREY, [((sx * X, y, 0), (sx * X, y, 4.0), ibeam(0.16, 0.16, 0.009, 0.012), (0, 1, 0)) for sx in (-1, 1) for y in (-0.12, -Y)], 0.003)
    for z in (1.93, 3.93):
        beams(p, GREY, [((-X, y, z - 0.07), (X, y, z - 0.07), ibeam(0.16, 0.10, 0.008, 0.010)) for y in (-0.12, -Y)] + [((sx * X, -0.12, z - 0.07), (sx * X, -Y, z - 0.07), ibeam(0.16, 0.10, 0.008, 0.010)) for sx in (-1, 1)], 0.003)
    beams(p, GREY, [((sx * X, -0.12, a), (sx * X, -Y, b), angle(0.06, 0.007)) for sx in (-1, 1) for a, b in ((0.05, 1.8), (1.95, 3.8))], 0.001)
    # Landings at both ends, flights between them: up along +X on the outer side, back along -X on the wall side.
    for x0, x1, z in ((X - 0.62, X - 0.02, 2.0), (-X + 0.02, -X + 0.62, 4.0)):
        grating(p, x0, x1, -Y + 0.05, -0.15, z)
    for s, y0, y1, z0 in ((1, -Y + 0.10, -1.36, 0.0), (-1, -1.22, -0.16, 2.0)):
        a, b = Vector((-s * (X - 0.62), 0, z0)), Vector((s * (X - 0.62), 0, z0 + 2.0))
        for y in (y0, y1):
            beams(p, GREY, [(a + Vector((0, y, -0.02)), b + Vector((0, y, -0.02)), rect(0.010, 0.24))], 0.002)
            rods(p, GALV, [(a + Vector((0, y, 0.95)), b + Vector((0, y, 0.95))), (a + Vector((0, y, 0.50)), b + Vector((0, y, 0.50)))] + [(a.lerp(b, t) + Vector((0, y, 0)), a.lerp(b, t) + Vector((0, y, 0.95))) for t in (0.04, 0.35, 0.66, 0.97)], 0.019, 10)
        cubes(p, TREAD, [((min(q, q + s * 0.25), y0 + 0.01, z), (max(q, q + s * 0.25), y1 - 0.01, z + 0.03)) for i in range(10) for q, z in ((a.x + s * i * (2 * (X - 0.62)) / 10, z0 + 0.17 + 0.2 * i),)], 0.004)
    for y in (-Y,):
        rods(p, GALV, [((sx * X, y, z + h), (sx * (X - 0.62), y, z + h)) for sx, z in ((1, 2.0), (-1, 4.0)) for h in (0.52, 1.08) if z + h < 5.2] + [((X, -0.12, 2.0 + h), (X, -Y, 2.0 + h)) for h in (0.52, 1.08)] + [((-X, -0.12, h), (-X, -Y, h)) for h in (0.52, 1.08)] + [((-x, -Y, 4.0), (-x, -Y, 5.08)) for x in (X, X - 0.62)] + [((X - 0.62, -Y, 2.0), (X - 0.62, -Y, 3.08))], 0.019, 10)
    hexes(p, FORGED, [((sx * X + e, y - 0.09, z), FRONT) for sx in (-1, 1) for y in (-Y,) for z in (1.80, 1.92, 3.80, 3.92) for e in (-0.05, 0.05)], 0.014)
    beams(p, OXIDE, [((sx * X, -0.12, 3.6), (sx * X, 0.0, 3.6), rect(0.12, 0.12)) for sx in (-1, 1)], 0.003)
    rods(p, "lamp_cool", [((-0.5, -1.29, 1.72), (0.5, -1.29, 1.72))], 0.018, 10)
    cubes(p, GREY, [((-0.55, -1.32, 1.74), (0.55, -1.26, 1.78))], 0.004)
