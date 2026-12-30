"""Tram stop shelter and the overhead wire.

SOURCED: 550 V overhead with trolley poles, https://en.wikipedia.org/wiki/Trams_in_Kolkata
ESTIMATED: everything else. Shelter 4.97 x 1.79 x 2.74 m with a 0.45 m bench; contact wire 6.00 m above the rail (12 mm wire), cross-span
fixed to poles 14 m apart at 8.20 m, which are the eyes of kit.street.pole_tram; two tracks 3.0 m between centres.

Shelter: the open front faces -Y, pivot on the pavement at the footprint centre. Wires: the pivot is at road level under the middle of the
span (cross-span, running along Y across the street) or under one end (contact wire, running along +X)."""
import math

from mathutils import Vector

from kit_transit_lib import STEEL, boxes, merge, slim
from kit_vehicle_lib import loft, place, rounded, sweep
from pwkit import piece

PAINT, WIRE_Z, EYE_Z = "transit_coat_shelter", 6.0, 8.20
FOLD = {"steel_green": PAINT, "plastic_black": "iron_dark", "steel_grey": "street_galvanised", "plastic_white": "street_paper_white", "wood_grey": "teak", "street_paper_pink": "street_paper_yellow",
        "transit_track_concrete": "floor_cement"}


@piece("kit.transit.stop_shelter", replaces="tram and bus stop stand-ins", bench_height_cm=45, envelope_cm=[497, 179, 274])
def _(p):
    """A cast and riveted steel shelter: four posts, curved ribs, a corrugated roof, a slatted bench and an end glazing screen."""
    xs = (-2.18, -0.73, 0.73, 2.18)
    yb = 0.55
    slim(p, 1)
    p.box((-2.42, -0.80, 0.0), (2.42, 0.80, 0.055), "floor_cement", bevel=0.010, segments=3)
    p.box((-2.42, -0.80, 0.0), (2.42, -0.735, 0.062), "transit_track_concrete", bevel=0.008)
    under = lambda y: 2.40 + 0.30 * math.cos((y + 0.10) * 1.15) - 0.05 * (y + 0.8)
    for x in xs:
        p.lathe([(0, 0), (0.092, 0), (0.095, 0.014), (0.090, 0.040), (0.072, 0.060), (0.066, 0.16), (0.072, 0.175), (0.066, 0.19), (0.052, 0.21), (0, 0.21)], PAINT, sides=40, origin=(x, yb, 0.05))
        p.lathe([(0.040, 0.24), (0.040, 1.30), (0.048, 1.312), (0.048, 1.345), (0.038, 1.36), (0.036, 2.30), (0.046, 2.315), (0.050, 2.345), (0.038, 2.36), (0.036, 2.62), (0.0, 2.62)], PAINT, sides=32, origin=(x, yb, 0))
        for a in range(4):
            t = math.pi / 4 + a * math.pi / 2
            p.cylinder((x + 0.074 * math.cos(t), yb + 0.074 * math.sin(t), 0.09), (x + 0.074 * math.cos(t), yb + 0.074 * math.sin(t), 0.118), 0.009, "iron_dark", sides=6)
        # Curved T-section rib and its scrolled bracket.
        rib = [Vector((x, y, under(y) - 0.030)) for y in [-0.80 + 1.60 * k / 24 for k in range(25)]]
        sweep(p, rib, Vector((0, 0, 1)), [(-0.004, -0.035), (0.004, -0.035), (0.004, 0.018), (0.024, 0.018), (0.024, 0.026), (-0.024, 0.026), (-0.024, 0.018), (-0.004, 0.018)], PAINT)
        # The brace springs from a collar on the post and ends in a riveted foot flat against the underside of the rib.
        y1, y0 = yb - 0.62, yb - 0.030
        z1 = under(y1) - 0.068
        arc = [Vector((x, y0 + (y1 - y0) * math.sin(t), 1.95 + (z1 - 1.95) * (1 - math.cos(t)))) for t in [k * math.pi / 2 / 16 for k in range(17)]]
        sweep(p, arc, Vector((1, 0, 0)), [(-0.016, -0.005), (0.016, -0.005), (0.016, 0.005), (-0.016, 0.005)], PAINT)
        slope = math.degrees(math.atan2(under(y1 + 0.05) - under(y1 - 0.05), 0.10))
        p.box((x - 0.017, y1 - 0.055, z1 - 0.004), (x + 0.017, y1 + 0.055, z1 + 0.006), PAINT, bevel=0.002, rot=(slope, 0, 0))
        for dy in (-0.036, 0.036):
            p.lathe([(0, -0.012), (0.006, -0.011), (0.009, -0.004), (0.009, 0.004)], PAINT, sides=10, origin=(x, y1 + dy, z1 + dy * math.tan(math.radians(slope))))
        p.lathe([(0.030, -0.030), (0.046, -0.026), (0.046, 0.026), (0.030, 0.030)], PAINT, sides=28, origin=(x, yb, 1.95))
        # The scroll is one ring that touches the post, the rib and the brace, with a curl that grows out of the ring.
        post = yb - 0.038
        touch = lambda cy, cz: min(post - cy, min(math.dist((cy, cz), (q.y, q.z)) for q in rib) - 0.030, min(math.dist((cy, cz), (q.y, q.z)) for q in arc) - 0.012)
        cy, cz = max(((post - 0.004 * a, 2.10 + 0.004 * b) for a in range(8, 60) for b in range(100)), key=lambda q: touch(*q))
        r = touch(cy, cz) - 0.003
        p.tube([(x, cy + r * math.cos(t), cz + r * math.sin(t)) for t in [k * math.pi / 16 for k in range(32)]], 0.009, PAINT, sides=10, closed=True)
        p.tube([(x, cy + r * (1 - t / 9.4) * math.cos(t + 1.2), cz + r * (1 - t / 9.4) * math.sin(t + 1.2)) for t in [k * 0.25 for k in range(31)]], 0.0065, PAINT, sides=8)
        near = lambda path: min(path, key=lambda q: math.dist((cy, cz), (q.y, q.z)))
        for q in (Vector((x, post, cz)), near(rib) - Vector((0, 0, 0.030)), near(arc)):  # wrought collars where it touches
            d = (Vector((x, cy, cz)) - q).normalized()
            c = Vector((x, cy, cz)) - d * (r + 0.002)
            p.box(c - Vector((0.013, 0.013, 0.013)), c + Vector((0.013, 0.013, 0.013)), PAINT, bevel=0.003, rot=(math.degrees(math.atan2(d.z, d.y)), 0, 0))
        for y in (-0.76, 0.05, 0.62):
            p.cylinder((x + 0.014, y, under(y) - 0.012), (x + 0.014, y, under(y) + 0.030), 0.006, STEEL, sides=8)
    # Purlins, corrugated sheets with a worn overlap, ridge-to-gutter fall toward the back.
    for y in (-0.74, -0.22, 0.30, 0.76):
        z = under(y)
        p.box((-2.44, y - 0.018, z - 0.002), (2.44, y + 0.018, z + 0.034), PAINT, bevel=0.003, grain="x")
    for k in range(5):
        x0, x1 = -2.50 + k * 0.98 - (0.03 if k else 0), -2.50 + (k + 1) * 0.98 + 0.03
        x1 = min(x1, 2.50)
        dz, dy = 0.046 + 0.0035 * (k % 2), p.rng.uniform(-0.008, 0.008)

        def roof(u, v, x0=x0, x1=x1, dz=dz, dy=dy):
            x, y = x0 + (x1 - x0) * u, -0.84 + 1.68 * v + dy
            return x, y, under(y) + dz + 0.0095 * math.cos(2 * math.pi * x / 0.076) + 0.004 * math.sin(3.1 * y + k)
        p.sheet(roof, 104, 18, "corrugated_iron" if k != 3 else "sheet_rusted", (x1 - x0, 1.75), 0.0012, smooth=70)
        for y in (-0.74, -0.22, 0.30, 0.76):
            for x in (x0 + 0.13, (x0 + x1) / 2, x1 - 0.13):
                x = round(x / 0.076) * 0.076
                p.lathe([(0, 0.012), (0.006, 0.011), (0.007, 0.004), (0.015, 0.002), (0.015, -0.001), (0, -0.001)], STEEL, sides=12, origin=(x, y, under(y) + dz + 0.0125))
    gut = [Vector((x, 0.865, under(0.84) + 0.022 + 0.004 * x)) for x in (-2.47, 0, 2.47)]
    sweep(p, gut, Vector((0, 0, 1)), [(0.052 * math.cos(t), 0.052 * math.sin(t)) for t in [math.pi + math.pi * k / 10 for k in range(11)]] + [(0.048 * math.cos(t), 0.048 * math.sin(t)) for t in [2 * math.pi - math.pi * k / 10 for k in range(11)]], "street_galvanised")
    p.tube([(-2.42, 0.865, 2.425), (-2.42, 0.865, 2.22), (-2.40, 0.62, 2.02), (-2.40, 0.62, 0.16), (-2.40, 0.72, 0.08)], 0.030, "street_galvanised", sides=16)
    # Fascia board for the stop name: a flat panel the game letters.
    p.box((-1.80, -0.872, 2.36), (1.80, -0.852, 2.62), PAINT, bevel=0.006)
    p.box((-1.76, -0.877, 2.39), (1.76, -0.871, 2.59), "sign_face", bevel=0.002)
    for x in (-1.5, -0.5, 0.5, 1.5):
        p.box((x - 0.012, -0.855, 2.44), (x + 0.012, -0.70, 2.47), PAINT, bevel=0.002)
    # Back: dado of pressed sheet, mesh above, a framed route board and a notice panel.
    for a, b in zip(xs, xs[1:]):
        a, b = a + 0.055, b - 0.055
        p.box((a, yb - 0.012, 0.30), (b, yb - 0.004, 1.12), PAINT, bevel=0.003)
        p.box((a + 0.07, yb - 0.022, 0.37), (b - 0.07, yb - 0.011, 1.05), PAINT, bevel=0.005, segments=3)
        for z in (0.29, 1.12, 2.02):
            p.box((a - 0.02, yb - 0.018, z - 0.014), (b + 0.02, yb + 0.010, z + 0.014), PAINT, bevel=0.003, grain="x")
    a, b = xs[0] + 0.055, xs[1] - 0.055
    n = int((b - a + 0.88) / 0.05)
    items = []
    for k in range(n):  # woven mesh in the left bay
        for lean in (1, -1):
            x0, z0, x1, z1 = a - 0.88 + k * 0.05, 1.135, a + k * 0.05, 2.005
            lo, hi = max(a, x0), min(b, x1)
            if hi - lo < 0.02:
                continue
            f = lambda x: (x - x0) / 0.88 * 0.87
            za, zb = (z0 + f(lo), z0 + f(hi)) if lean > 0 else (z1 - f(lo), z1 - f(hi))
            c = ((lo + hi) / 2, yb - 0.004 + 0.003 * lean, (za + zb) / 2)
            items.append((c, (math.hypot(hi - lo, zb - za), 0.0032, 0.0032), (0, -math.degrees(math.atan2(zb - za, hi - lo)), 0)))
    boxes(p, items, "steel_green", 0.0)
    p.box((xs[1] + 0.06, yb - 0.030, 1.18), (xs[2] - 0.06, yb - 0.006, 1.96), "teak", bevel=0.005)
    p.box((xs[1] + 0.10, yb - 0.034, 1.22), (xs[2] - 0.10, yb - 0.029, 1.92), "sign_face", bevel=0.001)
    for k, (w, h, mat, tilt) in enumerate(((0.42, 0.60, "street_paper_white", 1.4), (0.34, 0.46, "street_paper_yellow", -2.2), (0.30, 0.42, "street_paper_pink", 0.8))):
        x = xs[2] + 0.32 + 0.37 * k
        p.box((x - w / 2, yb - 0.0245 - k * 0.0012, 0.0), (x + w / 2, yb - 0.0235 - k * 0.0012, h), mat, bevel=0.0, rot=(0, tilt, 0))
        place(p.objects[-1], (0, 0, 1.30 + 0.05 * k))
    p.box((xs[2] + 0.055, yb - 0.020, 1.135), (xs[3] - 0.055, yb - 0.008, 2.005), "plywood", bevel=0.002)
    # Bench: five teak slats, one replaced, on three cast frames; polished dips where people sit.
    for x in (-1.45, 0.0, 1.45):
        prof = rounded([(-0.02, 0.055), (0.05, 0.055), (0.075, 0.30), (0.30, 0.34), (0.40, 0.055), (0.46, 0.055), (0.42, 0.415), (0.40, 0.425), (0.0, 0.415)], 0.03, 5)
        p.extrude([(a + 0.02, b) for a, b in prof], 0.036, "iron_dark", plane="yz", at=x - 0.018, bevel=0.005)
    for k in range(5):
        y = 0.055 + 0.088 * k
        rings = []
        for i in range(33):
            x = -1.98 + 3.96 * i / 32
            dip = 0.0035 * (0.5 + 0.5 * math.cos(2 * math.pi * (x + 0.33) / 0.66)) * (1 if k < 4 else 0.3)
            rings.append([(x, y + a, 0.45 - 0.026 + (b if b < 0.01 else b - dip)) for a, b in ((-0.036, 0.004), (-0.032, 0.0), (0.032, 0.0), (0.036, 0.004), (0.036, 0.022), (0.031, 0.026), (-0.031, 0.026), (-0.036, 0.022))])
        loft(p, rings, "wood_grey" if k == 2 else "teak", smooth=35)
        for x in (-1.45, 0.0, 1.45):
            p.lathe([(0, 0.002), (0.009, 0.0015), (0.010, 0.0)], STEEL, sides=12, origin=(x, y, 0.4478))
    # End screen on the weather side, a caged lamp, and a grab rail.
    for y in (-0.52, 0.50):
        p.box((-2.200, y - 0.018, 0.055), (-2.164, y + 0.018, 2.62 if y < 0 else 2.50), PAINT, bevel=0.004)
    for z0, z1, mat in ((0.30, 1.05, PAINT), (1.10, 2.02, "vehicle_glass")):
        p.box((-2.186, -0.50, z0), (-2.178, 0.48, z1), mat, bevel=0.002)
        for z in (z0 - 0.012, z1 + 0.012):
            p.box((-2.196, -0.50, z - 0.012), (-2.168, 0.48, z + 0.012), PAINT, bevel=0.003)
    p.box((-0.62, -0.10, 2.545), (0.62, 0.00, 2.600), "plastic_white", bevel=0.010)
    p.box((-0.58, -0.085, 2.532), (0.58, -0.015, 2.547), "lamp_cool", bevel=0.006)
    for x in (-0.55, 0.0, 0.55):
        p.tube([(x, -0.115, 2.61), (x, -0.112, 2.515), (x, 0.012, 2.515), (x, 0.015, 2.61)], 0.004, "steel_grey", sides=8)
    p.tube([(0.62, -0.05, 2.58), (0.74, 0.0, 2.62), (0.74, 0.50, 2.55), (0.77, 0.56, 2.30), (0.77, 0.56, 1.4)], 0.008, "plastic_black", sides=8)
    merge(p, FOLD)


# ------------------------------------------------------------ the wires
def porcelain(p, a, b, n=5, r=0.034):
    a, b = Vector(a), Vector(b)
    length = (b - a).length
    prof = [(0.0, 0.0), (0.012, 0.0)]
    for k in range(n):
        z = length * (k + 0.5) / n
        prof += [(0.014, z - 0.35 * length / n), (r, z - 0.05 * length / n), (r, z + 0.10 * length / n), (0.014, z + 0.28 * length / n)]
    prof += [(0.012, length), (0.0, length)]
    ob = p.lathe(prof, "street_porcelain", sides=20, smooth=60)
    ob.data.transform((b - a).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4())
    place(ob, a)


def ear(p, y, z_span):
    """Hanger on the cross-span: clamp, porcelain drop and the bronze ear that grips the contact wire."""
    p.box((-0.014, y - 0.055, z_span - 0.022), (0.014, y + 0.055, z_span + 0.016), "steel_bare", bevel=0.004)
    top = z_span - 0.022
    p.cylinder((0, y, WIRE_Z + 0.235), (0, y, top), 0.007, "steel_bare", sides=10)
    porcelain(p, (0, y, WIRE_Z + 0.095), (0, y, WIRE_Z + 0.235), 3, 0.040)
    p.box((-0.075, y - 0.009, WIRE_Z + 0.004), (0.075, y + 0.009, WIRE_Z + 0.030), "brass", bevel=0.004)
    p.box((-0.022, y - 0.012, WIRE_Z + 0.028), (0.022, y + 0.012, WIRE_Z + 0.098), "brass", bevel=0.004)


def span(p, tracks, width=14.0):
    """The steel span wire hangs in straight runs between its loads, as a weighted cable does."""
    lift = 0.52
    knots = [(-width / 2, EYE_Z)] + [(y, WIRE_Z + lift) for y in tracks] + [(width / 2, EYE_Z)]
    for (y0, z0), (y1, z1) in zip(knots, knots[1:]):
        n = 10
        sag = 0.06 if abs(y1 - y0) > 3.5 else 0.012
        pts = [(0, y0 + (y1 - y0) * k / n, z0 + (z1 - z0) * k / n - sag * math.sin(math.pi * k / n)) for k in range(n + 1)]
        p.tube(pts, 0.0055, STEEL, sides=8)
    for s in (-1, 1):  # strain insulators and turnbuckles a metre from each pole
        a, b = (knots[0], knots[1]) if s < 0 else (knots[-1], knots[-2])
        d = (Vector((0, b[0], b[1])) - Vector((0, a[0], a[1]))).normalized()
        o = Vector((0, a[0], a[1]))
        porcelain(p, o + d * 1.10 - Vector((0, 0, 0.035)), o + d * 1.26 - Vector((0, 0, 0.040)), 4, 0.036)
        p.tube([o + d * 0.30 + Vector((0.014, 0, -0.012)), o + d * 0.55 + Vector((0.014, 0, -0.020))], 0.006, STEEL, sides=8)
        p.tube([o + d * 0.30 + Vector((-0.014, 0, -0.012)), o + d * 0.55 + Vector((-0.014, 0, -0.020))], 0.006, STEEL, sides=8)
    for y in tracks:
        ear(p, y, WIRE_Z + lift)


@piece("kit.transit.wire_span_double", pivot="road level, street centre; span runs along Y", poles_cm=1400, eye_cm=820, contact_cm=600, tracks_cm=[-150, 150])
def _(p):
    span(p, (-1.5, 1.5))


@piece("kit.transit.wire_span_single", pivot="road level under the wire; span runs along Y", poles_cm=1400, eye_cm=820, contact_cm=600, tracks_cm=[0])
def _(p):
    span(p, (0.0,))


@piece("kit.transit.wire_contact_10m", pivot="road level under one end; stretch along X between spans, 9 to 12 m", contact_cm=600, end_cm=[1000, 0, 0])
def _(p):
    # Grooved copper wire: round below, with the two nips that the ears clamp. It hangs 15 mm between spans.
    sec = [(0.0062 * math.cos(t), 0.0062 * math.sin(t)) for t in [math.pi * (0.75 + 1.5 * k / 12) for k in range(13)]] + [(0.0026, 0.0045), (0.0036, 0.0078), (-0.0036, 0.0078), (-0.0026, 0.0045)]
    pts = [Vector((10.0 * k / 16, 0, WIRE_Z - 0.015 * math.sin(math.pi * k / 16))) for k in range(17)]
    sweep(p, pts, Vector((0, 0, 1)), sec, "transit_copper_wire", smooth=50)


@piece("kit.transit.wire_bracket", pivot="road level under the wire; the pole stands 4.0 m away on +Y", contact_cm=600, pole_cm=400)
def _(p):
    """A single-arm bracket for a street too narrow, or too open on one side, for a cross-span."""
    y0, z = 4.0, 6.78
    p.tube([(0, y0 - 0.09, z), (0, -0.45, z + 0.10)], 0.024, "steel_green", sides=16)
    p.tube([(0, y0 - 0.08, z + 1.02), (0, y0 - 1.2, z + 0.78), (0, 0.35, z + 0.09)], 0.008, STEEL, sides=10)
    for zz in (z, z + 1.02):
        p.lathe([(0.075, -0.04), (0.090, -0.036), (0.090, 0.036), (0.075, 0.04)], "steel_bare", sides=36, origin=(0, y0, zz))
        p.box((-0.025, y0 - 0.135, zz - 0.03), (0.025, y0 - 0.080, zz + 0.03), "steel_bare", bevel=0.005)
    scroll = [(0, y0 - 0.10 - 0.42 * t, z - 0.42 + 0.44 * math.sin(t * math.pi / 2)) for t in [k / 12 for k in range(13)]]
    p.tube(scroll, 0.011, "steel_green", sides=10)
    p.lathe([(0, 0.0), (0.030, 0.012), (0.034, 0.034), (0.020, 0.060), (0, 0.075)], "steel_green", sides=24, origin=(0, -0.45, z + 0.066))
    p.tube([(0, 0.55, z + 0.070), (0, 0.55, z - 0.20), (0, -0.40, z - 0.22), (0, -0.40, z + 0.095)], 0.0055, STEEL, sides=8)
    ear(p, 0.0, z - 0.21)
