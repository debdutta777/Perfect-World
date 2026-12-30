"""Gate containment towers, part 1: the shaft. "The splint": two unequal concrete half-shells stand either side of a rift, held together by
riveted steel collars, the way a broken bone is splinted. Original design; it copies no building, game or comic.

Modular rule: every shaft is a regular polygon of 4.00 m facets, 4.00 m high. The same flat pieces make an 8-, 12-, 16- or 24-sided shell
(4.83, 7.46, 10.05 and 15.19 m from axis to facet), so the tower steps in as it rises. Ribs and jambs hide the joint at any angle.
Facet pieces: pivot bottom centre on the outer wall plane, front to -Y. Rib, jamb and collar corners: pivot on the polygon's corner.
Collars: deck surface at Z 0, body below. Assembly lists come from kit_gatetower_layout.py. This module pulls in the whole family (_b crown and
stays, _c cordon and plaza, _d hall, _e props and broken panels, _f services and scaffold, _g plaza life, _rift): build "kit_gatetower" alone.

SOURCED
  climbing formwork advances in repeated lifts, up to 5 m in one lift as a system's target (4.00 m used here):
    https://www.designingbuildings.co.uk/wiki/Jumpform_v_slipform , https://fr.slideshare.net/RMDK/trulift-presentation
  ladder cages: 650-800 mm clear inside the hoop, hoops at most 1,500 mm apart, first hoop 2,200-3,000 mm up (0.70, 1.25 and 2.20 used):
    https://www.scribd.com/presentation/463351749/ladder (secondary)
  bamboo scaffold: standards of 75 mm or more, ledgers of 40 mm or more:
    https://www.labour.gov.hk/eng/public/os/D/SafetyGuideBambooScaffolding.pdf (Hong Kong guide, not an Indian one)
  tall obstacles carry steady red lights at the top and at evenly spaced levels between:
    https://caa.co.uk/commercial-industry/airspace/event-and-obstacle-notification/lighting-and-marking-of-obstacles
  obstacle lights at the top and at levels no more than 45 m apart; marking bands of 1/7 of the height, red or orange and white (Kenya's circular,
  used as a readable stand-in for the ICAO rule; the Indian text was not checked):
    https://www.kcaa.or.ke/sites/default/files/circulars/CAA-AC-AGA032A%20Marking%20and%20Lighting%20of%20Obstacles.pdf
  mine headframes in steel are built up to 81-87 m tall, so an 11-20 m one on a tower is modest: https://en.wikipedia.org/wiki/Headframe
ESTIMATED: every other number (wall 0.60 thick, collar 1.40 wide, rail 1.10, rivets, stays, plaza, hall, cordon). No structural design was done."""
import math

from mathutils import Matrix, Vector, noise

from kit_gatetower_lib import (AMBER, CON, CON_D, CON_N, FORGED, GALV, GREY, HAZ, OXIDE, SEAL, TREAD, angle, beams, cast_slab, chevrons, cubes,
                               discs, grating, handrail, hexes, ibeam, lamp_bulkhead, prisms, rect, rivets, rods, row)
from kit_gatetower_e import stones
from kit_gatetower_lib import piece

FRONT = (0, -1, 0)
JX, JZ = (-0.667, 0.667), ()        # the scan already carries the pour lines


def plane(x, y, z):
    """Matrix for prisms: outline in X and Z, thickness towards -Y."""
    return Matrix(((1, 0, 0, x), (0, 0, -1, y), (0, 1, 0, z), (0, 0, 0, 1)))


def ties(p, skip=(), mat=CON_N):
    """Mortar plugs where the formwork ties went through, and one honest repair."""
    at = [(x, 0.004, z) for x in (-1.67, -1.0, -0.33, 0.33, 1.0, 1.67) for z in (0.45, 1.75, 3.10) if not any(a < x < b and c < z < d for a, b, c, d in skip)]
    discs(p, mat, [(q, FRONT) for q in at], 0.034, 0.010, 12, 0.8)


def patch(p, x, z, w, h):
    prisms(p, CON_N, [(plane(x, 0.006, z), [(0, 0), (w * 0.8, -0.03), (w, h * 0.4), (w * 0.9, h), (w * 0.2, h * 0.95), (-0.04, h * 0.5)], 0.012)], 0.004)


def film(p, mat, runs, y=0.0085):
    """Marks left by water: ragged fingers that start wide, thin out and break. runs: (x, top, length, width). They share the wall's own scan,
    only darker or redder, so they read as a tint of the wall and not as something stuck on it."""
    items = []
    for x, top, L, w in runs:
        k, sd = max(4, int(L / 0.09)), p.rng.random() * 60
        left, right = [], []
        for i in range(k + 1):
            u = i / k
            z = top - L * u
            drift = 0.05 * noise.noise(Vector((z * 0.8, sd, 0)))
            r = w * (1 - u) ** 0.7 * (0.55 + 0.9 * abs(noise.noise(Vector((z * 5, sd, 1))))) + 0.0015
            left.append((x + drift - r, z))
            right.append((x + drift + r * p.rng.uniform(0.7, 1.1), z))
        items.append((plane(0, y, 0), left + right[::-1], 0.010))
    prisms(p, mat, items, 0)


def curtain(p, x0, x1, top, longest, n, w=0.015):
    """A row of runs of very uneven length, close together in places."""
    c = [p.rng.uniform(x0, x1) for _ in range(max(2, n // 5))]
    return [(max(x0, min(x1, p.rng.choice(c) + p.rng.gauss(0, 0.22))), top, longest * p.rng.uniform(0.12, 1.0) ** 1.6 + 0.08, w * p.rng.uniform(0.25, 1.2)) for _ in range(n)]


def honeycomb(p, x, z, w, h):
    """Where the pour was badly shaken down: a ragged hollow with the stones showing."""
    out = [(x + w * math.cos(t) * p.rng.uniform(0.7, 1.05), z + h * math.sin(t) * p.rng.uniform(0.7, 1.05)) for t in [math.tau * i / 22 for i in range(22)]]
    prisms(p, "gatetower_broken", [(plane(0, 0.007, 0), out, 0.008)], 0)
    q = [(p.rng.uniform(-1, 1), p.rng.uniform(-1, 1)) for _ in range(150)]
    stones(p, "gatetower_aggregate", [((x + a * w * 0.9, 0.002, z + b * h * 0.9), p.rng.uniform(0.006, 0.016)) for a, b in q if a * a + b * b < 0.95])


def plain(p, kind, dark=False):
    """A blank lift. kind 0-3 decides which accidents of casting and repair it carries."""
    mat, mend, damp = (CON_D, "gatetower_broken", "gatetower_stain_damp_dark") if dark else (CON, CON_N, "gatetower_stain_damp")
    cast_slab(p, -1.995, 1.995, 0.008, 3.992, 0.0, 0.60, mat, ((-0.667, 0.667), (0.10,), (-1.20, 1.20), (-0.667, 0.667))[kind], ((), (2.35,), (), (0.95,))[kind])
    ties(p, mat=mend if not dark else CON_D)
    film(p, damp, curtain(p, -1.45, 1.45, 3.97, (1.5, 2.6, 0.9, 3.3)[kind], (16, 26, 12, 22)[kind]))
    if kind in (0, 2):  # a lifting socket and a weep pipe with a cut end
        x = 1.05 if kind == 0 else -0.62
        rods(p, GALV, [((x, 0.05, 2.45), (x, -0.055, 2.44))], 0.021, 14)
        film(p, "gatetower_stain_rust", [(x + p.rng.uniform(-0.02, 0.02), 2.43, p.rng.uniform(0.5, 1.5), 0.016) for _ in range(3)])
    discs(p, FORGED, [((-1.15 + 0.7 * kind, 0.0, 3.62), FRONT)], 0.05, 0.012, 16)
    film(p, "gatetower_stain_rust", [(-1.15 + 0.7 * kind + p.rng.uniform(-0.03, 0.03), 3.58, p.rng.uniform(0.3, 1.2), 0.012) for _ in range(4)])
    if kind == 0:
        honeycomb(p, -0.85, 0.42, 0.42, 0.17)
    if kind == 1:  # capped sleeve and an old patch
        discs(p, GREY, [((0.2, 0.0, 0.75), FRONT)], 0.16, 0.05, 24, 0.95, 0.005)
        hexes(p, FORGED, [((0.2 + 0.12 * math.cos(t), -0.049, 0.75 + 0.12 * math.sin(t)), FRONT) for t in [math.tau * i / 6 for i in range(6)]], 0.014)
        film(p, "gatetower_stain_rust", [(0.2 + p.rng.uniform(-0.11, 0.11), 0.62, p.rng.uniform(0.2, 0.55), 0.014) for _ in range(6)])
        if not dark:
            patch(p, 0.55, 2.75, 0.8, 0.6)
            cubes(p, "steel_cream", [((-1.15, -0.012, 1.95), (-0.95, 0.004, 2.15))], 0.003)
            discs(p, HAZ, [((-1.05, -0.011, 2.05), FRONT)], 0.06, 0.004, 20)
    if kind == 2:  # three cuts where cores were drilled out for testing, two refilled
        for i, (x, z) in enumerate(((0.55, 1.35), (0.82, 1.35), (0.55, 1.08))):
            discs(p, mend if i else "plastic_black", [((x, 0.004, z), FRONT)], 0.05, 0.009, 24, 1.0)
        honeycomb(p, 0.95, 3.10, 0.26, 0.11)
    if kind == 3:  # a crack, stitched with short bars
        z, x, pts = 3.4, -0.5, []
        while z > 0.5:
            pts.append((x, z))
            x, z = x + p.rng.uniform(-0.10, 0.13), z - p.rng.uniform(0.08, 0.20)
        prisms(p, "plastic_black", [(plane(0, 0.006, 0), [(a - 0.004, b) for a, b in pts] + [(a + 0.003, b) for a, b in pts[::-1]], 0.0075)], 0)
        for i in range(2, len(pts) - 2, 3):
            a, b = pts[i]
            prisms(p, mend, [(plane(a, 0.006, b), [(-0.20, -0.035), (0.19, -0.03), (0.21, 0.035), (-0.18, 0.03)], 0.011)], 0.003)


for _i, _s in enumerate(("", "_b", "_c", "_d")):
    piece("kit.gatetower.panel_plain" + _s)(lambda p, k=_i: plain(p, k))
for _i, _s in enumerate(("", "_b", "_c", "_d")):
    piece("kit.gatetower.panel_plain_dark" + _s)(lambda p, k=_i: plain(p, k, True))


def under_collar(p, damp, n):
    """What drips off a collar: 3.2 m of rust and water runs, hung on the wall just below the girder. Pivot at the top, wall plane."""
    film(p, damp, curtain(p, -1.45, 1.45, 0.0, 3.1, n, 0.030), 0.006)
    film(p, "gatetower_stain_rust", curtain(p, -1.45, 1.45, 0.0, 2.2, n // 2, 0.016), 0.004)


for _s, _d, _n in (("", "gatetower_stain_damp", 34), ("_b", "gatetower_stain_damp", 20), ("_dark", "gatetower_stain_damp_dark", 30), ("_dark_b", "gatetower_stain_damp_dark", 18)):
    piece("kit.gatetower.drip" + _s)(lambda p, d=_d, n=_n: under_collar(p, d, n))


@piece("kit.gatetower.panel_vent")
def _(p):
    """Cooling intake: deep louvres in a bolted sleeve."""
    o = (-1.20, 1.20, 1.05, 2.95)
    cast_slab(p, -1.995, 1.995, 0.008, 3.992, 0.0, 0.60, CON, (-1.33, 1.33), JZ, [o])
    ties(p, [(-1.35, 1.35, 0.9, 3.1)])
    x0, x1, z0, z1 = o
    cubes(p, GREY, [((x0 - 0.10, -0.03, z0 - 0.10), (x0 + 0.02, 0.50, z1 + 0.10)), ((x1 - 0.02, -0.03, z0 - 0.10), (x1 + 0.10, 0.50, z1 + 0.10)),
                    ((x0 + 0.02, -0.028, z1 - 0.02), (x1 - 0.02, 0.50, z1 + 0.10)), ((x0 + 0.02, -0.028, z0 - 0.10), (x1 - 0.02, 0.50, z0 + 0.02)),
                    ((-0.03, -0.02, z0 + 0.02), (0.03, 0.40, z1 - 0.02))], 0.004)
    n = 13
    beams(p, GREY, [((sx * 0.03, 0.10, z0 + 0.09 + i * (z1 - z0 - 0.16) / (n - 1)), (sx * (x1 - 0.02), 0.10, z0 + 0.09 + i * (z1 - z0 - 0.16) / (n - 1)), rect(0.17, 0.006), (0, 0.72, 0.7)) for i in range(n) for sx in (-1, 1)], 0.001)
    cubes(p, "plastic_black", [((x0, 0.44, z0), (x1, 0.47, z1))], 0)
    b = [q for z in (z0 - 0.055, z1 + 0.055) for q in row((x0 - 0.04, -0.03, z), (x1 + 0.04, -0.03, z), 9, FRONT)]
    b += [q for x in (x0 - 0.055, x1 + 0.055) for q in row((x, -0.03, z0 + 0.14), (x, -0.03, z1 - 0.14), 6, FRONT)]
    hexes(p, FORGED, b, 0.016, 0.014)
    film(p, "gatetower_stain_rust", curtain(p, x0, x1, z0 - 0.10, 0.9, 16, 0.014))
    film(p, "gatetower_stain_damp", curtain(p, x0 - 0.1, x1 + 0.1, z0 - 0.10, 0.95, 14, 0.024))
    # A drip hood, folded from plate.
    beams(p, GREY, [((x0 - 0.18, -0.15, z1 + 0.20), (x1 + 0.18, -0.15, z1 + 0.20), rect(0.34, 0.006), (0, 0.35, 0.93))], 0.001)


@piece("kit.gatetower.panel_window")
def _(p):
    """Observation slit: thick glass in a steel box, an eyebrow plate above, a warm room behind."""
    o = (-1.45, 1.45, 1.35, 1.95)
    cast_slab(p, -1.995, 1.995, 0.008, 3.992, 0.0, 0.60, CON, JX, (2.667,), [o])
    ties(p, [(-1.7, 1.7, 1.2, 2.1)])
    x0, x1, z0, z1 = o
    cubes(p, OXIDE, [((x0 - 0.09, -0.05, z0 - 0.09), (x0 + 0.03, 0.35, z1 + 0.09)), ((x1 - 0.03, -0.05, z0 - 0.09), (x1 + 0.09, 0.35, z1 + 0.09)),
                     ((x0 + 0.03, -0.047, z1 - 0.03), (x1 - 0.03, 0.35, z1 + 0.09)), ((x0 + 0.03, -0.047, z0 - 0.09), (x1 - 0.03, 0.35, z0 + 0.03))]
          + [((x - 0.02, 0.0, z0 + 0.03), (x + 0.02, 0.10, z1 - 0.03)) for x in (-0.72, 0.0, 0.72)], 0.004)
    film(p, "gatetower_stain_rust", curtain(p, x0, x1, z0 - 0.09, 1.1, 18, 0.013))
    cubes(p, "glass_window", [((x0 + 0.02, 0.055, z0 + 0.02), (x1 - 0.02, 0.080, z1 - 0.02))], 0)
    cubes(p, "glass_lit", [((x0 + 0.02, 0.33, z0 + 0.02), (x1 - 0.02, 0.34, z1 - 0.02))], 0)
    beams(p, OXIDE, [((x0 - 0.2, -0.22, z1 + 0.20), (x1 + 0.2, -0.22, z1 + 0.20), rect(0.48, 0.008), (0, 0.25, 0.97))], 0.002)
    prisms(p, OXIDE, [(Matrix.Translation((x, 0, z1 + 0.09)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), [(0.0, 0.0), (0.0, 0.16), (-0.40, 0.06)], 0.010) for x in (-1.5, -0.5, 0.5, 1.5)], 0.001)
    rivets(p, OXIDE, [q for z in (z0 - 0.045, z1 + 0.045) for q in row((x0, -0.048, z), (x1, -0.048, z), 24, FRONT)], 0.013)


@piece("kit.gatetower.panel_brick")
def _(p):
    """Ground storeys of a small tower: concrete frame, brick infill laid in stretcher bond, a jali of missing bricks for air."""
    cubes(p, CON, [((-1.99, 0.0, 0.01), (-1.62, 0.55, 3.99)), ((1.62, 0.0, 0.01), (1.99, 0.55, 3.99)), ((-1.62, 0.004, 3.55), (1.62, 0.55, 3.985)), ((-1.62, 0.004, 0.015), (1.62, 0.55, 0.32))], 0.014, 2)
    cubes(p, CON_D, [((-1.63, 0.19, 0.30), (1.63, 0.55, 3.56))], 0)
    cubes(p, CON_N, [((-1.63, 0.092, 0.30), (-0.80, 0.2, 3.56)), ((0.80, 0.092, 0.30), (1.63, 0.2, 3.56)), ((-0.80, 0.092, 0.30), (0.80, 0.2, 2.24)), ((-0.80, 0.092, 3.20), (0.80, 0.2, 3.56))], 0)
    L, H, j = 0.240, 0.0705, 0.0105
    lots = {"gatetower_brick": [], "gatetower_brick_dark": []}
    for c in range(40):
        z = 0.324 + c * (H + j)
        x = -1.62 - (L / 2 if c % 2 else 0)
        i = 0
        while x < 1.62:
            a, b = max(-1.618, x), min(1.618, x + L)
            if b - a > 0.03 and not (2.26 < z < 3.14 and -0.80 < (a + b) / 2 < 0.80 and i % 2 == 0):
                y = 0.08 + p.rng.uniform(-0.004, 0.004)
                lots["gatetower_brick_dark" if p.rng.random() < 0.27 else "gatetower_brick"].append(((a, y, z), (b, y + 0.105, z + H)))
            x, i = x + L + j, i + 1
    for m, v in lots.items():
        cubes(p, m, v, 0.005)
    ties(p, [(-1.62, 1.62, 0, 4)])
    rods(p, GALV, [((1.45, 0.02, 0.05), (1.45, 0.02, 3.95))], 0.027, 14)
    cubes(p, GALV, [((1.41, 0.0, z), (1.49, 0.09, z + 0.03)) for z in (0.9, 2.1, 3.3)], 0.002)


@piece("kit.gatetower.panel_lattice")
def _(p):
    """Open riveted panel: used where the short half stops and the rift must stay visible."""
    y = 0.12
    for x in (-1.90, 1.90):
        s = 1 if x < 0 else -1
        beams(p, OXIDE, [((x, y - 0.10, 0), (x, y - 0.10, 4.0), angle(0.13, 0.014, s, 1), (0, 1, 0)), ((x, y + 0.14, 0), (x, y + 0.14, 4.0), angle(0.13, 0.014, s, -1), (0, 1, 0))], 0.002)
        beams(p, OXIDE, [((x - s * 0.005, y - 0.09, 0.1 + 0.36 * i), (x - s * 0.005, y + 0.13, 0.1 + 0.36 * (i + 0.8 if i % 2 else i)), rect(0.008, 0.06), (0, 0, 1)) for i in range(11)], 0.001)
    beams(p, OXIDE, [((-1.90, y, z), (1.90, y, z), ibeam(0.24, 0.16), (0, 0, 1)) for z in (0.14, 2.0, 3.86)], 0.003)
    dg = []
    for z in (0.14, 2.0):
        for s in (-1, 1):
            for e in (-0.055, 0.055):
                dg.append(((s * -1.80, y + e + s * 0.018, z + 0.06), (s * 1.80, y + e + s * 0.018, z + 1.80), angle(0.09, 0.010, 1, 1 if e > 0 else -1), (0, 1, 0)))
    beams(p, OXIDE, dg, 0.0015)
    g, rv = [], []
    for z in (0.14, 2.0, 3.86):
        for s in (-1, 1):
            o = [(0, -0.30), (s * 0.12, -0.32), (s * 0.55, -0.10), (s * 0.55, 0.10), (s * 0.12, 0.32), (0, 0.30)]
            o = [(a, max(-z + 0.01, min(3.99 - z, b))) for a, b in o]
            g.append((plane(-s * 1.94, y - 0.115, z), o, 0.012))
            rv += [((-s * 1.94 + s * a, y - 0.127, z + b), FRONT) for a in (0.07, 0.18, 0.30, 0.42) for b in (-0.06, 0.06)]
            rv += [((-s * 1.94 + s * 0.07, y - 0.127, z + b), FRONT) for b in (-0.24, -0.16, 0.16, 0.24) if 0.03 < z + b < 3.97]
    for z in (1.07, 2.93):
        g.append((plane(0, y - 0.095, z), [(-0.24, -0.10), (0, -0.20), (0.24, -0.10), (0.24, 0.10), (0, 0.20), (-0.24, 0.10)], 0.012))
        rv += [((a, y - 0.107, z + b), FRONT) for a in (-0.16, -0.06, 0.06, 0.16) for b in (-0.05, 0.05)]
    prisms(p, OXIDE, g, 0.002)
    rivets(p, OXIDE, rv, 0.019)


@piece("kit.gatetower.panel_seal")
def _(p):
    """Blind seal: lacquered black plate on ribs, no handle, no hinge, welded all round. The gloss is a clear coat."""
    cubes(p, SEAL, [((-1.99, 0.06, 0.01), (1.99, 0.11, 3.99))], 0.003)
    cubes(p, SEAL, [((-1.96, 0.02, 0.05 + 1.31 * k), (1.96, 0.066, 1.31 * k + 1.28)) for k in range(3)], 0.010, 2)
    beams(p, SEAL, [((x, -0.075, 0.02), (x, -0.075, 3.98), ibeam(0.19, 0.14, 0.014, 0.018), (0, 1, 0)) for x in (-1.90, -0.95, 0.0, 0.95, 1.90)], 0.003)
    beams(p, SEAL, [((-1.98, -0.10, z), (1.98, -0.10, z), ibeam(0.26, 0.22, 0.016, 0.022), (0, 0, 1)) for z in (0.16, 2.0, 3.84)], 0.004)
    rv = [q for x in (-1.90, -0.95, 0.0, 0.95, 1.90) for s in (-1, 1) for q in row((x + s * 0.045, -0.170, 0.42), (x + s * 0.045, -0.170, 1.74), 9, FRONT) + row((x + s * 0.045, -0.170, 2.26), (x + s * 0.045, -0.170, 3.58), 9, FRONT)]
    rivets(p, SEAL, rv, 0.017)
    prisms(p, SEAL, [(plane(x, -0.208, z), [(-0.22, -0.20), (0.22, -0.20), (0.22, 0.20), (-0.22, 0.20)], 0.016) for x in (-0.95, 0.95) for z in (2.0,)], 0.003)
    hexes(p, FORGED, [((x + a, -0.224, 2.0 + b), FRONT) for x in (-0.95, 0.95) for a in (-0.15, 0, 0.15) for b in (-0.14, 0.14)], 0.026, 0.022)


def rib(p, mat):
    pr = [(-0.46, 0.30), (-0.46, -0.10), (-0.34, -0.26), (0.34, -0.26), (0.46, -0.10), (0.46, 0.30)]
    prisms(p, mat, [(Matrix.Translation((0, 0, 0.008)), pr, 3.984)], 0.016, jitter=0.006)
    film(p, "gatetower_stain_rust", [(p.rng.uniform(-0.16, 0.16), zt - 0.22, p.rng.uniform(0.3, 1.1), 0.014) for zt in (0.85, 2.85) for _ in range(5)], -0.258)
    # Anchor head of the vertical tendon: bearing plate, wedge block, strand ends, and a grout cap on the next one.
    for z, open_ in ((0.85, True), (2.85, False)):
        cubes(p, GREY, [((-0.21, -0.29, z - 0.21), (0.21, -0.25, z + 0.21))], 0.005)
        discs(p, FORGED if open_ else CON_N, [((0, -0.288, z), FRONT)], 0.135, 0.075, 24, 0.94, 0.004)
        if open_:
            rods(p, GALV, [((0.082 * math.cos(a), -0.36, z + 0.082 * math.sin(a)), (0.082 * math.cos(a), -0.42 - 0.02 * (i % 3), z + 0.082 * math.sin(a))) for i, a in enumerate([math.tau * k / 6 for k in range(6)])] + [((0, -0.36, z), (0, -0.43, z))], 0.012, 8)
        hexes(p, FORGED, [((a, -0.29, z + b), FRONT) for a in (-0.165, 0.165) for b in (-0.165, 0.165)], 0.018)


@piece("kit.gatetower.rib")
def _(p):
    rib(p, CON)


@piece("kit.gatetower.rib_dark")
def _(p):
    rib(p, CON_D)


def jamb(p, mat):
    """The edge of the rift slot: a built-up box column with lacing, a fender rail and probes. Symmetric, so it serves both sides."""
    w, d = 0.34, 0.42
    y0, y1 = -0.34, 0.62
    cubes(p, mat, [((-w, y0 + 0.02, 0.006), (-w + 0.016, y1, 3.994)), ((w - 0.016, y0 + 0.02, 0.006), (w, y1, 3.994))], 0.002)
    beams(p, mat, [((s * (w + 0.003), y, 0.004), (s * (w + 0.003), y, 3.996), angle(0.11, 0.014, -s, t), (0, 1, 0)) for s in (-1, 1) for y, t in ((y0, 1), (y1 + 0.014, -1))], 0.002)
    cubes(p, mat, [((-w + 0.02, y0 - 0.012, z), (w - 0.02, y0 + 0.002, z + 0.34)) for z in (0.02, 1.33, 2.33, 3.64)], 0.003)
    lace = []
    for a, b in ((0.36, 1.33), (1.67, 2.33), (2.67, 3.64)):
        for s in (-1, 1):
            lace.append(((-s * 0.27, y0 - 0.006 - 0.004 * s, a + 0.03), (s * 0.27, y0 - 0.006 - 0.004 * s, b - 0.03), rect(0.010, 0.085), (0, 0, 1)))
    beams(p, mat, lace, 0.0015)
    cubes(p, "plastic_black", [((-w + 0.02, 0.10, 0.01), (w - 0.02, 0.14, 3.99))], 0)
    rv = [q for s in (-1, 1) for z in (0.02, 1.33, 2.33, 3.64) for q in row((s * 0.275, y0 - 0.012, z + 0.05), (s * 0.275, y0 - 0.012, z + 0.29), 4, FRONT)]
    rv += [q for s in (-1, 1) for y in (y0 + 0.06, y1 - 0.05) for q in row((s * w, y, 0.12), (s * w, y, 3.88), 19, (s, 0, 0))]
    rivets(p, mat, rv, 0.019)
    for s in (-1, 1):
        cubes(p, HAZ, [((s * (w + 0.012) - 0.010, y0 + 0.13, 0.30), (s * (w + 0.012) + 0.010, y0 + 0.21, 3.70))], 0.002)


@piece("kit.gatetower.jamb")
def _(p):
    jamb(p, OXIDE)


@piece("kit.gatetower.jamb_seal")
def _(p):
    jamb(p, SEAL)


# ------------------------------------------------------------ collars
REACH, DEEP = 1.40, 1.00


LANE = {"a": -1.17, "b": -0.40}      # where the riser's ladder climbs; it changes lane at every landing


def collar(p, service=None, stair=False):
    """One facet of a splint collar: a deep riveted girder against the wall, cantilever brackets, a grating walk and its rail.
    service 'a' or 'b': the walk is framed round the riser's pipes, with a hatch over that ladder lane. stair: a way out to the escape stair."""
    x, G = 1.99, GALV
    cubes(p, OXIDE, [((-x, -0.345, -DEEP), (x, -0.325, -0.06))], 0.002)
    pipes = (-0.10, 1.26)
    for z, t in ((-DEEP, 0.024), (-0.085, 0.024)):
        lo = [((-x, -0.46, z), (x, -0.02, z + t))]
        if service:  # the flanges stop round the pipes; the web carries on in front of them
            lo = [((-x, -0.46, z), (pipes[0], -0.02, z + t)), ((pipes[1], -0.46, z), (x, -0.02, z + t)), ((pipes[0], -0.46, z), (pipes[1], -0.324, z + t))]
        cubes(p, OXIDE, lo, 0.004)
    beams(p, OXIDE, [((-x, -0.3455, z), (x, -0.3455, z), angle(0.12, 0.014, -1, s), (0, 0, 1)) for z, s in ((-DEEP + 0.024, 1), (-0.085, -1))], 0.002)
    st = [-1.86, -1.24, -0.62, 0.0, 0.62, 1.24, 1.86]
    cubes(p, OXIDE, [((a - 0.007, -0.45, -DEEP + 0.024), (a + 0.007, -0.345, -0.085)) for a in st], 0.001)
    side = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    arms = (-1.86, -0.785, 0.62, 1.86) if service else (-1.86, -0.62, 0.62, 1.86)
    prisms(p, OXIDE, [(Matrix.Translation((a - 0.008, 0, 0)) @ side, [(-0.45, -0.09), (-REACH + 0.06, -0.09), (-REACH + 0.06, -0.24), (-0.45, -0.86)], 0.016) for a in arms], 0.002)
    fl = 0.07 if service else 0.13
    beams(p, OXIDE, [((a, -0.45, -0.875), (a, -REACH + 0.06, -0.25), rect(fl if a == -0.785 else 0.13, 0.014), (0, 0, 1)) for a in arms], 0.002)
    beams(p, OXIDE, [((-x, -REACH + 0.055, -0.135), (x, -REACH + 0.055, -0.135), channel_y(), (0, 0, 1))], 0.002)
    hatch = (LANE[service] - 0.375, LANE[service] + 0.375, -1.315, -0.50) if service else None
    spans = [(-x, x)] if not service else [(-x, hatch[0] - 0.02), (hatch[1] + 0.02, x)]
    beams(p, OXIDE, [((a, -0.92, -0.10), (b, -0.92, -0.10), ibeam(0.12, 0.07, 0.008, 0.010), (0, 0, 1)) for a, b in spans if b - a > 0.05], 0.002)
    y0, y1 = -REACH + 0.07, -0.02
    if not service:
        grating(p, -x, x, y0, y1, 0.0, G)
    else:
        for a, b, c, d in ((-x, hatch[0], y0, hatch[3]), (hatch[1], x, y0, hatch[3]), (-x, x, hatch[3], -0.375), (-x, pipes[0], -0.375, y1), (pipes[1], x, -0.375, y1)):
            if b - a > 0.05:
                grating(p, a, b, c, d, 0.0, G)
        h0, h1, hy0, hy1 = hatch
        beams(p, G, [((h0, hy0, 0), (h0, hy1, 0), rect(0.012, 0.09)), ((h1, hy0, 0), (h1, hy1, 0), rect(0.012, 0.09)), ((h0, hy1, 0), (h1, hy1, 0), rect(0.012, 0.09))], 0.002)
        # The hatch lid is shut: tread plate, two barrel hinges, a drop handle, and grab bars on the wall for whoever comes up.
        cubes(p, TREAD, [((h0 + 0.012, hy0 + 0.012, 0.002), (h1 - 0.012, hy1 - 0.012, 0.012))], 0.002)
        rods(p, GREY, [((h0 + 0.004, hy0 + v, 0.016), (h0 + 0.004, hy0 + v + 0.11, 0.016)) for v in (0.12, 0.56)], 0.013, 12)
        p.tube([(h1 - 0.10, hy0 + 0.32, 0.012), (h1 - 0.10, hy0 + 0.32, 0.030), (h1 - 0.10, hy0 + 0.46, 0.030), (h1 - 0.10, hy0 + 0.46, 0.012)], 0.007, GREY, sides=8)
        c = LANE[service]
        for s in (-1, 1):
            p.tube([(c + s * 0.30, 0.03, 0.55), (c + s * 0.30, -0.13, 0.55), (c + s * 0.30, -0.13, 1.35), (c + s * 0.30, 0.03, 1.35)], 0.017, HAZ, sides=10)
        # Pipes: a kick plate round the opening, a floor of split plates with collars, and fire mortar where the cables go through.
        beams(p, G, [((pipes[0], y1, 0.03), (pipes[0], -0.375, 0.03), rect(0.008, 0.16)), ((pipes[0], -0.375, 0.03), (pipes[1], -0.375, 0.03), rect(0.008, 0.16)), ((pipes[1], -0.375, 0.03), (pipes[1], y1, 0.03), rect(0.008, 0.16))], 0.001)
        cubes(p, GREY, [((pipes[0] + 0.006, -0.37, -0.012), (0.243, y1, -0.002)), ((0.247, -0.37, -0.012), (0.70, y1, -0.002))], 0.001)
        for cx, r in ((0.05, 0.11), (0.42, 0.085)):
            rods(p, GREY, [((cx, -0.19, -0.05), (cx, -0.19, 0.075))], r + 0.035, 28)
            rods(p, "rubber", [((cx, -0.19, 0.06), (cx, -0.19, 0.082))], r + 0.022, 28)
        cubes(p, CON_N, [((0.74, -0.20, -0.09), (1.24, -0.022, 0.03))], 0.012, 2)
        cubes(p, GREY, [((0.705, -0.368, -0.012), (1.255, -0.205, -0.002))], 0.001)
    r = -REACH + 0.045
    if stair:  # the rail opens on to the landing, 0.6 wide, with a bridge plate
        handrail(p, [(-0.88, r, 0.0), (x - 0.02, r, 0.0)])
        handrail(p, [(-x + 0.02, r, 0.0), (-1.58, r, 0.0)])
        cubes(p, TREAD, [((-1.56, -1.60, 0.004), (-0.90, -1.30, 0.012))], 0.002)
        beams(p, OXIDE, [((a, -1.33, -0.05), (a, -1.60, -0.05), angle(0.06, 0.007)) for a in (-1.54, -0.98)], 0.001)
    else:
        handrail(p, [(-x + 0.02, r, 0.0), (x - 0.02, r, 0.0)])
    rv = [q for z in (-DEEP + 0.095, -0.155) for q in row((-1.92, -0.360, z), (1.92, -0.360, z), 32, FRONT)]
    rv += [((a + s * 0.05, -0.346, z), FRONT) for a in st for s in (-1, 1) for z in (-0.78, -0.64, -0.50, -0.36)]
    rivets(p, OXIDE, rv, 0.017)
    # Conduit clipped along the girder behind the ladders, one fitting, and the lamp that lights the walk below.
    rods(p, GALV, [((-x, -0.475, -0.70), (x, -0.475, -0.70), 0.020), ((-x, -0.470, -0.76), (x, -0.470, -0.76), 0.014)], 0.02, 10)
    cubes(p, GREY, [((0.92, -0.58, -0.80), (1.12, -0.46, -0.64))], 0.006, 2)
    lamp_bulkhead(p, (0.31, -0.47, -0.34), "lamp_cool", 0.07)


piece("kit.gatetower.collar")(collar)
piece("kit.gatetower.collar_service_a")(lambda p: collar(p, "a"))
piece("kit.gatetower.collar_service_b")(lambda p: collar(p, "b"))
piece("kit.gatetower.collar_stair")(lambda p: collar(p, stair=True))


def channel_y():
    return [(0.0, -0.10), (0.012, -0.10), (0.012, 0.10), (0.0, 0.10), (-0.06, 0.10), (-0.06, 0.09), (0.0, 0.09), (0.0, -0.09), (-0.06, -0.09), (-0.06, -0.10)]


def corner(p, deg):
    """Fills the wedge between two collar facets that turn by deg."""
    a = math.radians(deg / 2)

    def at(r, s, z=0.0):
        return Vector((s * r * math.sin(a), -r * math.cos(a), z))

    def kite(r):
        return [(0, -0.01), tuple(at(r, -1)[:2]), (0, -r / math.cos(a)), tuple(at(r, 1)[:2])]
    prisms(p, TREAD, [(Matrix.Translation((0, 0, -0.012)), kite(REACH - 0.05), 0.014)], 0.002)
    prisms(p, OXIDE, [(Matrix.Translation((0, 0, z)), kite(0.475), 0.032) for z in (-DEEP - 0.006, -0.090)], 0.004)
    prisms(p, OXIDE, [(Matrix.Translation((0, 0, -DEEP + 0.03)), kite(0.36), DEEP - 0.13)], 0.003)
    pts = [at(REACH - 0.045, -1), Vector((0, -(REACH - 0.045) / math.cos(a), 0)), at(REACH - 0.045, 1)]
    beams(p, OXIDE, [(u + Vector((0, 0, -0.135)), v + Vector((0, 0, -0.135)), rect(0.020, 0.205)) for u, v in zip(pts, pts[1:])], 0.003)
    handrail(p, pts, posts=3.0)
    # A forged gusset that takes the hoop force round the corner, with its bolts.
    n = Vector((0, -1, 0))
    cubes(p, GREY, [((-0.14, -0.52, -DEEP - 0.03), (0.14, -0.30, -0.06))], 0.010, 2)
    hexes(p, FORGED, [((s * 0.08, -0.52, z), n) for s in (-1, 1) for z in (-0.92, -0.76, -0.60, -0.44, -0.28, -0.14)], 0.026, 0.024)


for _deg, _n in ((45, 8), (30, 12), (22.5, 16), (15, 24)):
    piece(f"kit.gatetower.collar_corner_{_n}")(lambda p, d=_deg: corner(p, d))


def poly(n, r, turn=0.0):
    """Outline of an n-sided shaft whose facets are r from the axis, first facet to the front."""
    R = r / math.cos(math.pi / n)
    return [(R * math.cos(-math.pi / 2 + math.pi / n + math.tau * k / n), R * math.sin(-math.pi / 2 + math.pi / n + math.tau * k / n)) for k in range(n)]


def cap(p, n, m):
    """The concrete ring where an n-sided shell steps in to m sides. Top at Z 0.40."""
    ap = {8: 4.828, 12: 7.464, 16: 10.055, 24: 15.193}
    # The next shell stands off centre, 0.6 m in from the back (-X), so that the back of the tower rises almost sheer and the front steps.
    dx = ap[m] - ap[n] + 0.6 if m else 0.0
    out, hole = poly(n, ap[n] + 0.34), [(x + dx, y) for x, y in (poly(m, ap[m] - 0.75) if m else poly(8, 2.9))]
    p.extrude(out, 0.40, CON, plane="xy", at=0.0, bevel=0.02, holes=[hole])
    p.extrude(poly(n, ap[n] + 0.42), 0.09, CON_N, plane="xy", at=0.375, bevel=0.012, holes=[poly(n, ap[n] - 0.02)])
    q = [Vector((*c, 0.46)) for c in poly(n, ap[n] + 0.16)]
    k = 3 * n // 4  # no rail on the back facet, where the riser and the stair come through
    handrail(p, q[k:] + q[:k], posts=2.0, toe=False)


for _a, _b in ((24, 16), (16, 12), (12, 8), (8, 0)):
    piece(f"kit.gatetower.cap_{_a}")(lambda p, a=_a, b=_b: cap(p, a, b))


# ------------------------------------------------------------ the foot
def buttress(p, mat, bare=0):
    """A raking fin against a rib: 6.85 m high, so that it ends under the first collar, 3.4 m out at the ground. Pivot on the polygon corner.
    bare: the flank (-1 or 1) where a chain's padeye plate covers the ends of the two lower tie rods, so they get no lugs of their own."""
    side = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    outline = [(0.10, 0.0), (-3.05, 0.0), (-3.05, 0.65), (-2.62, 0.90), (-0.62, 6.05), (-0.62, 6.55), (0.10, 6.85)]
    prisms(p, mat, [(Matrix.Translation((-0.52, 0, 0)) @ side, outline, 1.04)], 0.035, jitter=0.012)
    prisms(p, CON_D, [(Matrix.Translation((-0.80, 0, 0)) @ side, [(0.1, 0.0), (-3.42, 0.0), (-3.42, 0.30), (-3.34, 0.36), (0.1, 0.36)], 1.60)], 0.02, jitter=0.006)
    # Two steel shoes on the slope, tied through the fin.
    d = Vector((0, 2.0, 5.15)).normalized()
    nrm = Vector((0, -d.z, d.y))
    for t in (0.26, 0.66):
        c = Vector((0, -2.62, 0.90)) + d * 5.52 * t
        beams(p, OXIDE, [(c + d * -0.35 + nrm * 0.02, c + d * 0.35 + nrm * 0.02, rect(0.86, 0.03), nrm)], 0.004)
        beams(p, OXIDE, [(c + d * s * 0.2 + nrm * 0.10 + Vector((-0.60, 0, 0)), c + d * s * 0.2 + nrm * 0.10 + Vector((0.60, 0, 0)), rect(0.10, 0.14), nrm) for s in (-1, 1)], 0.005)
        rods(p, FORGED, [(c + d * s * 0.2 + nrm * 0.10 + Vector((x * 0.56, 0, 0)), c + d * s * 0.2 - nrm * 0.9 + Vector((x * (0.538 if x == bare and t < 0.5 else 0.56), 0, 0))) for s in (-1, 1) for x in (-1, 1)], 0.018, 10)
        hexes(p, FORGED, [(c + d * s * 0.2 + nrm * 0.17 + Vector((x * 0.56, 0, 0)), nrm) for s in (-1, 1) for x in (-1, 1)], 0.034, 0.03)
        # Each tie rod runs down the flank into a lug: a plate bolted to the concrete, a block the rod passes through, and its nut.
        for s in (-1, 1):
            for x in (-1, 1):
                if x == bare and t < 0.5:
                    continue
                e = c + d * s * 0.2 - nrm * 0.86 + Vector((x * 0.56, 0, 0))
                a, b = e - nrm * 0.02 + Vector((x * -0.026, 0, 0)), e + nrm * 0.16 + Vector((x * -0.026, 0, 0))
                beams(p, OXIDE, [(a - nrm * 0.14, b + nrm * 0.12, rect(0.022, 0.20), Vector((x, 0, 0)).cross(nrm)), (e + nrm * 0.01, e + nrm * 0.13, rect(0.085, 0.085), d)], 0.004)
                hexes(p, FORGED, [(e + nrm * 0.012, -nrm)], 0.034, 0.03)
                hexes(p, FORGED, [(e + nrm * h + d * g + Vector((x * -0.016, 0, 0)), (x, 0, 0)) for h in (-0.10, 0.22) for g in (-0.06, 0.06)], 0.020, 0.018)
    rods(p, GALV, [((0.30, -2.55, 0.55), (0.30, -3.16, 0.52))], 0.04, 14)


@piece("kit.gatetower.buttress")
def _(p):
    buttress(p, CON)


@piece("kit.gatetower.buttress_dark")
def _(p):
    buttress(p, CON_D)


@piece("kit.gatetower.buttress_dark_r")
def _(p):
    """Right of the sealed slot: a chain ends on its -X flank."""
    buttress(p, CON_D, -1)


@piece("kit.gatetower.buttress_dark_l")
def _(p):
    """Left of the sealed slot: a chain ends on its +X flank."""
    buttress(p, CON_D, 1)


@piece("kit.gatetower.portal")
def _(p):
    """The way in: two bulkhead leaves in a steel portal, 2.80 x 3.00 clear. Pivot bottom centre on the wall plane."""
    cast_slab(p, -1.995, 1.995, 3.50, 3.992, 0.0, 0.60, CON)
    cubes(p, OXIDE, [((-1.99, -0.42, 0.0), (-1.42, 0.55, 3.55)), ((1.42, -0.42, 0.0), (1.99, 0.55, 3.55)), ((-1.42, -0.415, 3.02), (1.42, 0.55, 3.55))], 0.010, 2)
    rv = [q for s in (-1, 1) for x in (1.49, 1.92) for q in row((s * x, -0.42, 0.15), (s * x, -0.42, 3.40), 26, FRONT)] + [q for z in (3.09, 3.48) for q in row((-1.38, -0.415, z), (1.38, -0.415, z), 22, FRONT)]
    rivets(p, OXIDE, rv, 0.017)
    chevrons(p, -1.40, 1.40, 3.16, 3.41, -0.42)
    for s in (-1, 1):
        a, b = sorted((s * 0.012, s * 1.415))
        cubes(p, GREY, [((a, -0.10, 0.03), (b, 0.02, 3.015))], 0.006)
        cubes(p, GREY, [((a, -0.17, z), (b, -0.095, z + 0.13)) for z in (0.06, 0.98, 1.92, 2.86)] + [((x - 0.06, -0.17, 0.10), (x + 0.06, -0.095, 2.95)) for x in (s * 0.085, s * 1.34)], 0.006)
        cubes(p, GREY, [((min(s * 0.20, s * 1.23), -0.125, z), (max(s * 0.20, s * 1.23), -0.095, z + 0.62)) for z in (0.24, 1.21, 2.13)], 0.02, 2)
        c = (s * 0.55, -0.26, 1.50)
        p.tube([(c[0] + 0.21 * math.cos(t), c[1], c[2] + 0.21 * math.sin(t)) for t in [math.tau * i / 28 for i in range(28)]], 0.016, HAZ, sides=10, closed=True)
        rods(p, HAZ, [(c, (c[0] + 0.21 * math.cos(t), c[1], c[2] + 0.21 * math.sin(t))) for t in (0.4, 0.4 + math.tau / 3, 0.4 + 2 * math.tau / 3)], 0.011, 8)
        rods(p, FORGED, [((c[0], -0.28, 1.5), (c[0], -0.09, 1.5), 0.03)] + [((s * 1.40, -0.19, z), (s * 1.40, -0.19, z + 0.30), 0.045) for z in (0.35, 1.35, 2.45)], 0.03, 14)
        lamp_bulkhead(p, (s * 1.70, -0.42, 2.70), AMBER, 0.10)
    cubes(p, TREAD, [((-1.42, -0.60, 0.0), (1.42, 0.30, 0.022))], 0.004)
    cubes(p, GREY, [((1.60, -0.53, 1.15), (1.82, -0.42, 1.50)), ((1.585, -0.55, 1.50), (1.835, -0.42, 1.53))], 0.006, 2)
    cubes(p, "glass_dark", [((1.63, -0.535, 1.34), (1.79, -0.529, 1.46))], 0)
    cubes(p, "sign_face", [((-0.70, -0.440, 3.63), (0.70, -0.02, 3.90))], 0.006)
    p.tube([(1.71, -0.47, 1.15), (1.71, -0.47, 0.5), (1.71, -0.47, 0.06)], 0.014, GALV, sides=8)

# One module name builds the whole family and writes one complete manifest.
import kit_gatetower_b, kit_gatetower_c, kit_gatetower_d, kit_gatetower_e, kit_gatetower_f, kit_gatetower_g, kit_gatetower_rift  # noqa: E401,E402,F401
