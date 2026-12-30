"""Gate containment towers, part 2: the crown, the stays and chains, and the escape stair. Services are in _f.

The crown is a raking steel headframe, like the winding gear over the old Bengal coal shafts: it lowers instruments and crews beside the
rift on ropes over two spoked sheaves. Its lean and its wheels are what you recognise from far away.
Sources and estimates: see kit_gatetower.py. Pivots: headframe, mast, davit: floor, centred on the base. Wall services: wall plane, bottom
centre. Stay and chain units run along +Z from the origin so that a list can turn them to any direction."""
import math

from mathutils import Matrix, Vector

from kit_gatetower_lib import (BEACON, CABLE, CON, CON_D, FORGED, GALV, GREY, HAZ, OXIDE, SEAL, TREAD, angle, arc, bamboo, beacon_lamp, beams, chevrons,
                               cubes, discs, grating, handrail, hexes, ibeam, ladder, lashings, prisms, rect, ringpts, rivets, rods)
from kit_gatetower_lib import piece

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


def links(p, n):
    """n stud links, 0.40 apart, each turned a quarter from the last. The first one lies across a wall, the way a shackle needs it."""
    pitch, r, wdt = 0.40, 0.062, 0.135
    for k in range(n):
        c = (k + 0.5) * pitch
        h = pitch / 2 + r - wdt
        q = [(wdt * math.cos(t), h + wdt * math.sin(t)) for t in [math.pi * i / 14 for i in range(15)]] + [(wdt * math.cos(t), -h + wdt * math.sin(t)) for t in [math.pi + math.pi * i / 14 for i in range(15)]]
        f = Matrix.Rotation((0 if k % 2 else math.pi / 2) + p.rng.uniform(-0.10, 0.10), 4, "Z")
        p.tube([tuple(f @ Vector((u, 0, c + v))) for u, v in q], r, FORGED, sides=20, closed=True)
        rods(p, FORGED, [(f @ Vector((-wdt, 0, c)), f @ Vector((wdt, 0, c)))], r * 0.62, 16)


@piece("kit.gatetower.chain")
def _(p):
    """Four metres of stud-link chain, the size used to moor ships: ten links of 0.65. Units follow each other link through link."""
    links(p, 10)


@piece("kit.gatetower.chain_end")
def _(p):
    """The last 3.6 m of a chain: nine links, so that both its ends lie the way a shackle takes them."""
    links(p, 9)


@piece("kit.gatetower.chain_lug")
def _(p):
    """The padeye a chain ends on, with its shackle. Pivot: centre of the lug on the wall; the pin stands 0.40 out, the bow reaches 0.45 up +Z.
    A list turns it about its own axis so that the bow points along the chain."""
    cubes(p, SEAL, [((-0.52, -0.06, -0.52), (0.52, 0.0, 0.52))], 0.012, 2)
    prisms(p, SEAL, [(Matrix.Translation((x - 0.035, 0, 0)) @ SIDE, [(-0.05, -0.36), (-0.30, -0.24), (-0.52, -0.12), (-0.52, 0.10), (-0.30, 0.20), (-0.05, 0.30)], 0.07) for x in (-0.085, 0.085)], 0.012)
    prisms(p, SEAL, [(Matrix.Translation((x - 0.012, 0, 0)) @ SIDE, [(-0.05, -0.10), (-0.17, -0.10), (-0.19, -0.13), (-0.19, -0.17), (-0.10, -0.38), (-0.05, -0.38)], 0.030) for x in (-0.34, 0.34)], 0.006)
    rods(p, FORGED, [((-0.33, -0.40, 0), (0.33, -0.40, 0), 0.062), ((-0.36, -0.40, 0), (-0.29, -0.40, 0), 0.105), ((0.29, -0.40, 0), (0.33, -0.40, 0), 0.10)], 0.06, 20)
    bow = [(-0.215, -0.40, -0.02), (-0.215, -0.40, 0.10)] + [(-0.215 * math.cos(math.pi * i / 14), -0.40, 0.17 + 0.215 * math.sin(math.pi * i / 14)) for i in range(15)] + [(0.215, -0.40, 0.10), (0.215, -0.40, -0.02)]
    p.tube(bow, 0.055, FORGED, sides=20)
    rods(p, FORGED, [((s * 0.165, -0.40, 0), (s * 0.265, -0.40, 0)) for s in (-1, 1)], 0.115, 20)
    hexes(p, FORGED, [((a, -0.06, b), FRONT) for a in (-0.42, 0.42) for b in (-0.40, -0.13, 0.13, 0.40)] + [((0.33, -0.40, 0), (1, 0, 0))], 0.042, 0.035)


# ------------------------------------------------------------ services
@piece("kit.gatetower.warning_lamp")
def _(p):
    """Red obstacle light on an outrigger, 1.2 m off the wall, with its own guard and conduit."""
    cubes(p, OXIDE, [((-0.16, -0.02, -0.30), (0.16, 0.0, 0.10))], 0.004)
    beams(p, OXIDE, [((0, 0, 0), (0, -1.25, 0), ibeam(0.10, 0.08, 0.006, 0.008)), ((0, 0, -0.25), (0, -0.8, -0.05), rect(0.05, 0.05))], 0.002)
    beacon_lamp(p, (0, -1.10, 0.05), BEACON, 1.7)
    p.tube([(0.05, -1.05, 0.06), (0.05, -0.5, 0.075), (0.05, -0.02, 0.075), (0.05, -0.02, -0.6)], 0.012, GALV, sides=8)
    hexes(p, FORGED, [((i * 0.11, -0.02, z), FRONT) for i in (-1, 1) for z in (-0.24, 0.05)], 0.018)


@piece("kit.gatetower.stair_bay")
def _(p):
    """One lift of the escape stair: two flights of ten risers of 0.20 in a steel frame, 3.2 x 2.5 x 4.0. Pivot: 1.42 m out from the wall
    plane, bottom centre, so that it clears the collar walks; its ties reach back to the wall at +Y."""
    X, Y = 1.55, 2.45
    beams(p, GREY, [((sx * X, y, 0), (sx * X, y, 4.0), ibeam(0.16, 0.16, 0.009, 0.012), (0, 1, 0)) for sx in (-1, 1) for y in (-0.12, -Y)], 0.003)
    for z in (1.93, 3.93):
        beams(p, GREY, [((-X, y, z - 0.07), (X, y, z - 0.07), ibeam(0.16, 0.10, 0.008, 0.010)) for y in (-0.12, -Y)] + [((sx * X, -0.12, z - 0.07), (sx * X, -Y, z - 0.07), ibeam(0.16, 0.10, 0.008, 0.010)) for sx in (-1, 1)], 0.003)
    beams(p, GREY, [((sx * X, -0.12, a), (sx * X, -Y, b), angle(0.06, 0.007)) for sx in (-1, 1) for a, b in ((0.05, 1.8), (1.95, 3.8))], 0.001)
    # Landings at both ends, flights between them: up along +X on the outer side, back along -X on the wall side.
    for x0, x1, z in ((X - 0.62, X - 0.02, 2.0), (-X + 0.02, -X + 0.62, 4.0)):
        grating(p, x0, x1, -Y + 0.05, -0.15, z)
    for s, y0, y1, z0 in ((1, -Y + 0.10, -1.36, 0.0), (-1, -1.22, -0.20, 2.0)):
        a, b = Vector((-s * (X - 0.62), 0, z0)), Vector((s * (X - 0.62), 0, z0 + 2.0))
        for y, e in ((y0, -s * 0.024), (y1, -0.024)):  # posts stand against the stringer, each on two bolts
            beams(p, GREY, [(a + Vector((0, y, -0.02)), b + Vector((0, y, -0.02)), rect(0.010, 0.24))], 0.002)
            foot = [a.lerp(b, t) + Vector((0, y + e, -0.05)) for t in (0.04, 0.35, 0.66, 0.97)]
            rods(p, GALV, [(foot[0] + Vector((0, 0, h)), foot[3] + Vector((0, 0, h))) for h in (1.0, 0.55)] + [(q, q + Vector((0, 0, 1.0))) for q in foot], 0.019, 10)
            side = -1 if e < 0 else 1
            hexes(p, FORGED, [(q + Vector((0, side * 0.018, h)), (0, side, 0)) for q in foot for h in (0.03, 0.11)], 0.011, 0.008)
        cubes(p, TREAD, [((min(q, q + s * 0.25), y0 + 0.01, z), (max(q, q + s * 0.25), y1 - 0.01, z + 0.03)) for i in range(10) for q, z in ((a.x + s * i * (2 * (X - 0.62)) / 10, z0 + 0.17 + 0.2 * i),)], 0.004)
    for y in (-Y,):
        rods(p, GALV, [((sx * X, y, z + h), (sx * (X - 0.62), y, z + h)) for sx, z in ((1, 2.0), (-1, 4.0)) for h in (0.52, 1.08) if z + h < 5.2] + [((X, -0.12, 2.0 + h), (X, -Y, 2.0 + h)) for h in (0.52, 1.08)] + [((-X, -0.12, h), (-X, -Y, h)) for h in (0.52, 1.08)] + [((-x, -Y, 4.0), (-x, -Y, 5.08)) for x in (X, X - 0.62)] + [((X - 0.62, -Y, 2.0), (X - 0.62, -Y, 3.08))], 0.019, 10)
    hexes(p, FORGED, [((sx * X + e, y - 0.09, z), FRONT) for sx in (-1, 1) for y in (-Y,) for z in (1.80, 1.92, 3.80, 3.92) for e in (-0.05, 0.05)], 0.014)
    beams(p, OXIDE, [((sx * X, -0.12, 3.30), (sx * X, 1.44, 3.30), rect(0.12, 0.12)) for sx in (-1, 1)] + [((sx * X, -0.12, 2.55), (sx * X, 1.40, 3.26), rect(0.07, 0.07)) for sx in (-1, 1)], 0.003)
    cubes(p, OXIDE, [((sx * X - 0.17, 1.40, 3.08), (sx * X + 0.17, 1.43, 3.52)) for sx in (-1, 1)], 0.004)
    hexes(p, FORGED, [((sx * X + i * 0.12, 1.40, 3.30 + j * 0.16), FRONT) for sx in (-1, 1) for i in (-1, 1) for j in (-1, 1)], 0.02)
    rods(p, "lamp_cool", [((-0.5, -1.29, 1.72), (0.5, -1.29, 1.72))], 0.018, 10)
    cubes(p, GREY, [((-0.55, -1.32, 1.74), (0.55, -1.26, 1.78))], 0.004)
