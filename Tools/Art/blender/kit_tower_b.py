"""The virtual tower, floor 1b: the laterite weir. Cut blocks 40 x 20 with the pores and iron stain of the real stone, dark below the wet line.

Pivot on the floor, centred on the footprint, front to -Y. The wall tiles along X."""
import math

from kit_tower_lib import (LATERITE, batch, bolts, frame, laterite, lines, loft, pitted_cap, pore_all, pores, relief, section, slab,
                           turn)
from pwkit import piece

IRON, STEEL, INLAY = "tower_iron", "tower_steel", "tower_inlay"


def pick(p, wet=False):
    return LATERITE[3] if wet else p.rng.choice((LATERITE[0], LATERITE[0], LATERITE[1], LATERITE[2]))


@piece("kit.tower.laterite_block_wall_400", replaces="new", size="400 x 50 x 200", front="-Y", pivot="floor, centre", tiles="X")
def _(p):
    """Nine courses in half bond under a coping. Dark to about 55 cm, two iron weep spouts."""
    top = 1.80
    us, vs = lines(-2.0, 2.0, 0.2, 6), lines(0.0, top, 0.2, 6)
    front = relief(p, lambda u, v: (u, -0.215, v), us, vs, laterite(seed=2.0, fade=2.0, wet=0.55), LATERITE, skirt=0.06)
    us2, vs2 = lines(-2.0, 2.0, 0.2, 2), lines(0.0, top, 0.2, 2)
    back = relief(p, lambda u, v: (-u, 0.215, v), us2, vs2, laterite(seed=9.0, fade=2.0, wet=0.35), LATERITE, skirt=0.06)
    inside = lambda q, n: abs(q.x) < 1.985 and abs(n.y) > 0.8
    pores(p, front, keep=inside)
    pores(p, back, 260, keep=inside)
    p.box((-2.0, -0.165, 0.0), (2.0, 0.165, top), LATERITE[1], bevel=0.0)
    for i in range(5):  # coping stones; the end ones meet the neighbour's joint
        slab(p, (-2 + i * 0.8 + 0.002, -0.25, top), (-1.2 + i * 0.8 - 0.002, 0.25, 2.0), 3.0 + i * 7, pick(p), cell=0.022, bevel=0.020, pit=0.009)
    pore_all(p, 0, 380, lambda q, n: q.z > 1.83 and abs(q.x) < 1.985)
    for x in (-1.0, 1.0):
        rings = [[(x + a, y, z + b) for a, b in section(0.11, 0.075, 0.012, 3)] for y, z in ((-0.18, 0.905), (-0.235, 0.90), (-0.245, 0.898))]
        loft(p, rings, IRON, bevel=0.002)
        p.box((x - 0.043, -0.2475, 0.868), (x + 0.043, -0.2440, 0.926), "tower_ink", bevel=0.0)
    batch(p, INLAY, [(frame((-1.95 + i * 0.05, -0.2505, 1.945 - (0.035 if i % 10 == 0 else 0.018)), (0, -1, 0)), (0.005, 0.07 if i % 10 == 0 else 0.036, 0.008)) for i in range(79)])


@piece("kit.tower.laterite_steps", replaces="new", size="300 x 120 x 70, rise 17.5, tread 30, 4 steps", front="-Y, climbs to +Y", pivot="floor, centre")
def _(p):
    """Spillway steps in long blocks, worn hollow at the middle of the nosing, the lowest one dark with water."""
    for k in range(4):
        y0, z1 = -0.60 + 0.30 * k, 0.175 * (k + 1)
        cuts = [-1.5, -0.88, -0.12, 0.60, 1.5] if k % 2 else [-1.5, -0.62, 0.22, 0.94, 1.5]
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            ob = slab(p, (a + 0.002, y0, z1 - 0.175 + 0.002), (b - 0.002, y0 + (0.34 if k < 3 else 0.30), z1), 5.0 + k * 11 + i * 3.7, pick(p, wet=k == 0), cell=0.020, bevel=0.016, pit=0.008)
            for v in ob.data.vertices:  # wear: a shallow dip at the nosing where everyone walks
                if v.co.z > z1 - 0.03:
                    v.co.z -= 0.007 * math.exp(-((v.co.x) / 0.8) ** 2) * math.exp(-max(0, v.co.y - y0) / 0.10)
        if k:
            p.box((-1.30, y0 + 0.03, 0.0), (1.30, y0 + 0.33 if k < 3 else 0.59, z1 - 0.18), LATERITE[1], bevel=0.0)
        if k < 3:  # the ends: the same courses run on behind each tread, so the side is a real wall
            a, b = y0 + 0.344, 0.60
            parts = max(1, round((b - a) / 0.42))
            for x in (-1.5, 1.27):
                for i in range(parts):
                    slab(p, (x + 0.004, a + (b - a) * i / parts, z1 - 0.173), (x + 0.226, a + (b - a) * (i + 1) / parts - 0.004, z1 - 0.004), 60.0 + k * 9 + i * 4.1 + x,
                         pick(p, wet=k == 0), cell=0.030, bevel=0.014, pit=0.008)
    pore_all(p, 0, 420, lambda q, n: n.z > 0.7 or n.y < -0.7 or abs(n.x) > 0.9 and abs(q.x) > 1.45)


@piece("kit.tower.sluice_buttress", replaces="new", size="120 x 200 x 250", front="-Y (upstream nose)", pivot="floor, centre", sluice="stop-log slot 12 wide on both sides at Y 20")
def _(p):
    """A weir pier: rounded cutwater, battered courses, iron-lined slots for the sluice boards, a water staff, a capstone with a lifting ring."""
    H = 2.20

    def outline(scale):
        w, d = 0.60 * scale, 1.0
        pts = []
        nose = 0.52
        for i in range(17):  # rounded cutwater towards -Y
            a = math.pi + math.pi * i / 16
            pts.append((w * math.cos(a), -d + nose + nose * math.sin(a) * scale + (1 - scale) * 0.0))
        pts += [(w, d * scale), (-w, d * scale)]
        return pts

    pts = outline(1.0)
    seg = [0.0]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        seg.append(seg[-1] + math.dist(a, b))
    total = seg[-1]
    n_blocks = round(total / 0.4)
    length = total / n_blocks

    def base(u, v):
        u = u % total
        i = max(k for k in range(len(pts)) if seg[k] <= u + 1e-12)
        a, b = pts[i], pts[(i + 1) % len(pts)]
        t = (u - seg[i]) / (seg[i + 1] - seg[i])
        k = 1 - 0.045 * min(1.0, v / H)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        return (x * k, y * k, v)
    us = lines(0.0, total, length / 2, 5)
    rule = laterite(length=length, seed=4.0, wet=0.80)

    def with_slot(u, v, q):
        d, m = rule(u, v, q)
        if abs(q.y - 0.20) < 0.075 and abs(q.x) > 0.4:
            return 0.11, 1
        return d, m
    shaft = relief(p, base, us, lines(0.0, H, 0.2, 5), with_slot, LATERITE, skirt=0.14)
    pores(p, shaft, keep=lambda q, n: abs(n.z) < 0.4 and not (abs(q.x) > 0.4 and abs(q.y - 0.20) < 0.10))
    p.box((-0.47, -0.55, 0.0), (0.47, 0.84, H), LATERITE[1], bevel=0.0)
    p.cylinder((0, -0.50, 0), (0, -0.50, H), 0.40, LATERITE[1], sides=24, bevel=0)
    for s in (-1, 1):  # iron channel in the slot, following the batter
        for y in (0.133, 0.267):
            rings = [[(s * (0.60 * (1 - 0.045 * z / H) + dx), y + dy, z) for dx, dy in ((-0.10, -0.008), (0.013, -0.009), (0.013, 0.009), (-0.10, 0.008))] for z in (0.0, H)]
            loft(p, rings, IRON, bevel=0.002)
        rings = [[(s * (0.60 * (1 - 0.045 * z / H) + dx), 0.20 + dy, z) for dx, dy in ((-0.110, -0.062), (-0.092, -0.062), (-0.092, 0.062), (-0.110, 0.062))] for z in (0.0, H)]
        loft(p, rings, IRON, bevel=0.002)
    # Capstone, two slabs with a drip edge, following the plan.
    cap = outline(1.0)
    for ob in (pitted_cap(p, cap, H, H + 0.17, LATERITE[2], 3.0, step=0.030), pitted_cap(p, [(x * 0.88, y * 0.91) for x, y in cap], H + 0.16, 2.50, LATERITE[0], 8.0, step=0.030)):
        pores(p, ob, 380, keep=lambda q, n: n.z > -0.3)
    turn(p, [(0.0, 0.0), (0.075, 0.0), (0.078, 0.008), (0.060, 0.022), (0.030, 0.028), (0.0, 0.028)], IRON, origin=(0, 0.45, 2.488), sides=32)
    # Water staff on the nose: a bone-white ceramic board with black divisions.
    k = 1 - 0.045 * 0.5
    y = -1.0 * k - 0.004
    p.box((-0.075, y - 0.030, 0.10), (0.075, y + 0.06, 1.95), IRON, bevel=0.003, grain="z")
    p.box((-0.062, y - 0.040, 0.12), (0.062, y - 0.028, 1.93), "tower_ceramic", bevel=0.002, grain="z")
    items = []
    for i in range(1, 36):
        z = 0.12 + i * 0.05
        if i % 2:
            items.append((frame(((-0.028 if (i // 2) % 2 else 0.028), y - 0.0403, z + 0.0), (0, -1, 0)), (0.055, 0.05, 0.0012)))
        if i % 10 == 0:
            items.append((frame((0, y - 0.0403, z), (0, -1, 0)), (0.118, 0.008, 0.0016)))
    batch(p, "tower_ink", items)
    bolts(p, STEEL, [((sx * 0.069, y - 0.030, z), (0, -1, 0)) for sx in (-1, 1) for z in (0.2, 0.8, 1.4, 1.88)], r=0.005, h=0.006)
