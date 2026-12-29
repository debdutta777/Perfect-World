"""The virtual tower, floor 1a: a basalt ridge, its parapet, bridge and shelter. The stone is a little too regular on purpose.

Free-standing pieces: pivot on the floor, centred on the footprint, front to -Y. Floor and deck pieces: walking surface at Z 0, body
below. 400 cm pieces tile along X (the floor along Y too): the same joints and columns continue across the edge.
Measuring marks inlaid in bone white run through every piece; amber is the only light."""
import math

from mathutils import Matrix, Vector, noise

from kit_school_lib import bent, pipe
from kit_tower_lib import HexField, batch, bolts, column, cut, dial_marks, frame, gather, limb, loft, place, section, stone, turn
from pwkit import piece

ROCK, DARK, PALE = "tower_basalt", "tower_basalt_dark", "tower_basalt_pale"
IRON, STEEL, STEEL_D, INLAY, INK, AMBER = "tower_iron", "tower_steel", "tower_steel_dark", "tower_inlay", "tower_ink", "tower_amber"


def tone(p, k=(0.62, 0.86)):
    r = p.rng.random()
    return ROCK if r < k[0] else DARK if r < k[1] else PALE


# ------------------------------------------------------------ basalt columns
def cluster(p, size, height, w, h, lean, keep, rubble=()):
    """Columns from a hexagon field. height(x, y) gives the top; keep(x, y) says whether a column stands there."""
    f = HexField(p.rng, w, h, w * 0.12)
    piles = {ROCK: [], DARK: [], PALE: []}
    for j in range(-4, 5):
        for i in range(-4, 5):
            c, pts = f.cell(i, j)
            if not keep(c.x, c.y):
                continue
            z = height(c.x, c.y) + p.rng.uniform(-0.16, 0.0)
            joints, s = [], p.rng.uniform(0.25, 0.60)
            while s < z:
                joints.append(s)
                s += p.rng.uniform(0.34, 0.78)
            seed = p.rng.random() * 100
            piles[tone(p)].append(column(pts, 0.0, z, seed, joints, lean=(lean[0] + c.x * lean[2], lean[1] + c.y * lean[2]),
                                         tilt=(p.rng.uniform(-0.09, 0.09), p.rng.uniform(-0.09, 0.09)), rough=0.012, chip=0.024, open_joint=0.010))
    for x, y, r, hh, spin in rubble:  # drums that broke off and lie at the foot
        pts = [Vector((r * p.rng.uniform(0.9, 1.08) * math.cos(k * math.pi / 3), r * p.rng.uniform(0.9, 1.08) * math.sin(k * math.pi / 3))) for k in range(6)]
        bm = column(pts, 0.0, hh, p.rng.random() * 100, rough=0.014, chip=0.03)
        low = r * math.cos(math.pi / 6)
        bm.transform(Matrix.Translation((x, y, low)) @ Matrix.Rotation(math.radians(spin), 4, "Z") @ Matrix.Translation((-hh / 2, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(math.pi / 6, 4, "Z"))
        piles[tone(p)].append(bm)
    for m, solids in piles.items():
        if solids:
            gather(p, solids, m)
    # Bring the whole group to the exact envelope, centred, standing on the floor.
    co = [v.co for ob in p.objects for v in ob.data.vertices]
    lo, hi = [min(q[a] for q in co) for a in range(3)], [max(q[a] for q in co) for a in range(3)]
    k = [size[a] / (hi[a] - lo[a]) for a in range(3)]
    place(p, 0, Matrix.Diagonal((*k, 1)) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))


@piece("kit.tower.basalt_column_a", replaces="new", size="200 x 170 x 400", front="-Y", pivot="floor, centre")
def _(p):
    cluster(p, (2.0, 1.7, 4.0), lambda x, y: max(1.2, 3.98 - 1.5 * max(0, -y - 0.05) * 1.5 - 1.35 * abs(x - 0.12) ** 1.3), 0.44, 0.39, (0.0, 0.0, 0.012),
            lambda x, y: (x / 0.92) ** 2 + (y / 0.70) ** 2 < 1.0, [(-0.66, -0.68, 0.17, 0.46, 24)])


@piece("kit.tower.basalt_column_b", replaces="new", size="200 x 170 x 280", front="-Y", pivot="floor, centre")
def _(p):
    cluster(p, (2.0, 1.7, 2.8), lambda x, y: 2.15 + 0.88 * x + 0.5 * y, 0.36, 0.32, (0.05, 0.02, 0.0),
            lambda x, y: ((x + 0.05) / 0.80) ** 2 + (y / 0.68) ** 2 < 1.0, [(-0.60, -0.70, 0.15, 0.42, -18), (0.30, -0.76, 0.13, 0.30, 62)])


@piece("kit.tower.basalt_column_c", replaces="new", size="200 x 170 x 150", front="-Y", pivot="floor, centre")
def _(p):
    cluster(p, (2.0, 1.7, 1.5), lambda x, y: 0.70 + 0.62 * (y + 0.6) + 0.30 * math.sin(x * 3.2 + 1.0), 0.52, 0.45, (0.0, 0.0, 0.03),
            lambda x, y: (x / 0.95) ** 2 + (y / 0.72) ** 2 < 1.0, [(0.62, -0.64, 0.16, 0.42, 40)])


@piece("kit.tower.basalt_floor_400", replaces="new", size="400 x 400 x 14", front="any", pivot="centre, walking surface at Z 0", tiles="X and Y")
def _(p):
    """Column tops as paving. Only cells that touch the edge are exactly at 0; the others lie up to 1.6 cm lower."""
    nx, ny = 9, 10
    f = HexField(p.rng, 4.0 / nx, 4.0 / ny, 0.032, nx, ny, origin=(-2.0, -2.0))
    piles = {ROCK: [], DARK: [], PALE: []}
    look = {}
    for j in range(-1, ny + 2):
        for i in range(-2, nx + 2):
            c, pts = f.cell(i, j)
            xs, ys = [q.x for q in pts], [q.y for q in pts]
            if max(xs) < -1.999 or min(xs) > 1.999 or max(ys) < -1.999 or min(ys) > 1.999:
                continue
            k = f.key(i, j)
            if k not in look:
                look[k] = (p.rng.random() * 100, tone(p, (0.66, 0.84)), p.rng.uniform(-0.014, 0.0), p.rng.uniform(-0.010, 0.010), p.rng.uniform(-0.010, 0.010))
            seed, mat, drop, tx, ty = look[k]
            edge = min(xs) < -2 or max(xs) > 2 or min(ys) < -2 or max(ys) > 2
            bm = column(pts, -0.10, 0.0 if edge else drop, seed, gap=0.005, tilt=(0, 0) if edge else (tx, ty), rough=0.004, chip=0.013)
            if edge:
                for at, out in (((-2, 0, 0), (-1, 0, 0)), ((2, 0, 0), (1, 0, 0)), ((0, -2, 0), (0, -1, 0)), ((0, 2, 0), (0, 1, 0))):
                    cut(bm, at, out)
            piles[mat].append(bm)
    for m, solids in piles.items():
        gather(p, solids, m)
    p.box((-2.0, -2.0, -0.14), (2.0, 2.0, -0.034), DARK, bevel=0.0)  # packed grit in the joints


@piece("kit.tower.basalt_wall_400", replaces="new", size="400 x 60 x 300", front="-Y", pivot="floor, centre", tiles="X")
def _(p):
    """A cliff of standing columns. The front row has broken away at different heights and left ledges."""
    nx = 9
    f = HexField(p.rng, 4.0 / nx, 0.33, 0.026, nx, None, origin=(-2.0, 0.24))
    piles = {ROCK: [], DARK: [], PALE: []}
    broken = [2.62, 1.18, 0.72, 2.05, 2.90, 2.86, 1.72, 0.46, 1.95]
    look = {}
    for j in (0, -1):
        for i in range(-2, nx + 2):
            c, pts = f.cell(i, j)
            if max(q.x for q in pts) < -1.999 or min(q.x for q in pts) > 1.999:
                continue
            k = f.key(i, j)
            if k not in look:
                joints, s = [], p.rng.uniform(0.2, 0.55)
                while s < 3:
                    joints.append(s)
                    s += p.rng.uniform(0.30, 0.72)
                look[k] = (p.rng.random() * 100, tone(p), joints, p.rng.uniform(2.70, 2.98) if j == 0 else broken[k[0]], p.rng.uniform(-0.07, 0.07), p.rng.uniform(-0.03, 0.12))
            seed, mat, joints, z, tx, ty = look[k]
            bm = column(pts, 0.0, z, seed, joints, tilt=(tx, ty), rough=0.011, chip=0.024, open_joint=0.010)
            for at, out in (((-2, 0, 0), (-1, 0, 0)), ((2, 0, 0), (1, 0, 0)), ((0, 0.30, 0), (0, 1, 0))):
                cut(bm, at, out)
            piles[mat].append(bm)
    for m, solids in piles.items():
        if solids:
            gather(p, solids, m)
    p.box((-2.0, 0.16, 0.0), (2.0, 0.299, 2.66), DARK, bevel=0.0)


# ------------------------------------------------------------ worked stone
def protractor(p, x, y, z, r, mat=INLAY, face=-1, n=37, bars=True):
    """The tower's own sign: a half circle of degrees round a plumb point. Raised 1.5 mm on a vertical face."""
    up = (0, 0, 1)
    dial_marks(p, (x, y, z), (0, face, 0), up, r, n, -90, 90, short=r * 0.09, long=r * 0.17, w=max(0.003, r * 0.013), every=6, mat=mat, thick=0.004)
    if bars:
        arc = [(x + (r * 1.05) * math.cos(a), y, z + (r * 1.05) * math.sin(a)) for a in [math.pi * i / 40 for i in range(41)]]
        items = []
        for a, b in zip(arc, arc[1:]):
            a, b = Vector(a), Vector(b)
            items.append((frame((a + b) / 2, (0, face, 0), b - a), (max(0.004, r * 0.018), (b - a).length * 1.03, 0.004)))
        items.append((frame((x, y, z - r * 0.03), (0, face, 0), (1, 0, 0)), (max(0.004, r * 0.018), r * 2.1, 0.004)))
        batch(p, mat, items)


def staff_marks(p, x0, x1, y, z, face=-1, step=0.05, mat=INLAY, short=0.030, long=0.060, w=0.005):
    """A surveyor's rule let into the stone, one long mark every 50 cm."""
    items = []
    for i in range(round((x1 - x0) / step) + 1):
        x = x0 + i * step
        if i in (0, round((x1 - x0) / step)) and x1 - x0 > 3.9:
            continue  # the neighbour's joint falls here
        l = long if i % 10 == 0 else short
        items.append((frame((x, y, z - l / 2), (0, face, 0)), (w, l, 0.004)))
    return batch(p, mat, items)


@piece("kit.tower.parapet_400", replaces="new", size="400 x 45 x 100", front="-Y", pivot="floor, centre", tiles="X", cover="niche 90 wide, 17 deep, 78 high, centred at X 0")
def _(p):
    """A leeward parapet: plinth, one tall course, carved rule, weathered coping. Two pilasters make a niche to shelter in."""
    for i in range(4):
        x0 = -2 + i * 1.0
        stone(p, (x0 + 0.002, -0.215, 0.0), (x0 + 0.998, 0.215, 0.165), tone(p), bevel=0.012, cuts=4)
    # Body: wide panels each side, thin back wall in the niche.
    for a, b in ((-2.0, -1.30), (-1.30, -0.66), (0.66, 1.30), (1.30, 2.0)):
        stone(p, (a + 0.002, -0.160, 0.165), (b - 0.002, 0.160, 0.845), tone(p), bevel=0.010, rough=0.003, cuts=4, grain="z")
    for a, b in ((-0.45, 0.02), (0.02, 0.45)):
        stone(p, (a, -0.010, 0.165), (b - 0.002, 0.160, 0.845), DARK, bevel=0.008, rough=0.003, cuts=4, grain="z")
    for s in (-1, 1):  # buttress pilasters: battered face, three courses
        for k, (z0, z1) in enumerate(((0.165, 0.40), (0.40, 0.63), (0.63, 0.845))):
            x0, x1 = sorted((s * 0.45, s * 0.66))
            stone(p, (x0, -0.222 + k * 0.012, z0 + 0.002), (x1, 0.175, z1 - 0.001), tone(p), bevel=0.010, rough=0.003, cuts=3)
    # Coping: a sloped weathering in section, cut in four stones.
    prof = [(-0.225, 0.845), (0.225, 0.845), (0.225, 0.915), (0.150, 0.978), (0.050, 1.0), (-0.050, 1.0), (-0.150, 0.978), (-0.225, 0.915)]
    for i in range(4):
        x0, x1 = -2 + i + 0.0025, -1 + i - 0.0025
        rings = []
        for k in range(9):
            x = x0 + (x1 - x0) * k / 8
            ring = []
            for y, z in prof:
                n = noise.noise_vector(Vector((x * 5, y * 6 + 3, z * 6)))
                ring.append((x, y + (abs(n.y) * -0.004 if y > 0 else abs(n.y) * 0.004), z - (abs(n.z) * 0.005 if z > 0.9 else 0)))
            rings.append(ring)
        loft(p, rings, tone(p, (0.5, 0.6)), bevel=0.007, smooth=30)
    # Carving: a sunk band with the rule, on both faces, and the protractor in the niche.
    for face, y in ((-1, -0.1605), (1, 0.1605)):
        for a, b in ((-2.0, -0.70), (0.70, 2.0)):
            batch(p, INK, [(Matrix.Translation(((a + b) / 2, y, 0.785)), (b - a, 0.004, 0.004)),
                           (Matrix.Translation(((a + b) / 2, y, 0.690)), (b - a, 0.004, 0.004))])
            staff_marks(p, a, b, y, 0.775, face)
    # Each panel carries the ridge's own skyline: five half columns cut in relief, at different heights.
    sky = ((0.33, 0.45, 0.40, 0.27, 0.36), (0.24, 0.31, 0.43, 0.47, 0.38), (0.38, 0.47, 0.42, 0.29, 0.22), (0.35, 0.26, 0.41, 0.45, 0.32))
    for x, hs in zip((-1.65, -0.98, 0.98, 1.65), sky):
        for face, y in ((-1, -0.150), (1, 0.150)):
            for i, hh in enumerate(hs):
                cx, r = x + (i - 2) * 0.112 * face, 0.053
                half = [(cx - r, y), (cx - r * 0.5, y + face * 0.050), (cx + r * 0.5, y + face * 0.050), (cx + r, y)]
                z1 = 0.190 + hh
                tip = [(cx + (qx - cx) * 0.80, y + (qy - y) * 0.62) for qx, qy in half]
                loft(p, [[(qx, qy, 0.150) for qx, qy in half], [(qx, qy, z1 - 0.012 * (1 + math.sin(qx * 40))) for qx, qy in half], [(qx, qy, z1 + 0.006) for qx, qy in tip]], PALE if i % 2 else ROCK, bevel=0.004, smooth=24)
    protractor(p, 0.0, -0.013, 0.42, 0.27)
    batch(p, "brass", [(frame((0, -0.013, 0.42), (0, -1, 0)), (0.030, 0.030, 0.012))], bevel=0.003)


@piece("kit.tower.bridge_deck_400", replaces="new", size="400 x 300 x 66", front="+-X", pivot="centre, walking surface at Z 0, kerb top at Z 20", tiles="X", clear="250 between kerbs")
def _(p):
    """Basalt planks on riveted iron girders. Low kerbs with iron cramps; the gap shows between the planks."""
    n = 10
    for i in range(n):
        x0 = -2 + i * 0.4
        cutx = p.rng.uniform(-0.35, 0.35)
        for y0, y1 in ((-1.25, cutx), (cutx, 1.25)):
            stone(p, (x0 + 0.004, y0 + 0.003, -0.130), (x0 + 0.396, y1 - 0.003, 0.0), tone(p), bevel=0.009, rough=0.0025, cuts=4, grain="y")
    for s in (-1, 1):
        for i in range(4):
            x0 = -2 + i
            stone(p, (x0 + 0.002, min(s * 1.25, s * 1.50), -0.16), (x0 + 0.998, max(s * 1.25, s * 1.50), 0.200), tone(p), bevel=0.016, rough=0.004, cuts=4)
            # An iron cramp across each joint, half of the end ones on this piece.
        for x in (-1.0, 0.0, 1.0):
            p.box((x - 0.11, s * 1.375 - 0.016, 0.192), (x + 0.11, s * 1.375 + 0.016, 0.208), IRON, bevel=0.004)
            for e in (-0.095, 0.095):
                p.box((x + e - 0.022, s * 1.375 - 0.030, 0.190), (x + e + 0.022, s * 1.375 + 0.030, 0.209), IRON, bevel=0.005)
        items = []
        for i in range(1, 40):
            l = 0.09 if i % 5 == 0 else 0.045
            items.append((frame((-2 + i * 0.1, s * 1.2475, 0.165 - l / 2), (0, -s, 0)), (0.006, l, 0.004)))
        batch(p, INLAY, items)
    # Girders: a web, two flanges, stiffeners and rivets.
    for y in (-1.32, -0.45, 0.45, 1.32):
        p.box((-2.0, y - 0.09, -0.182), (2.0, y + 0.09, -0.162 if abs(y) > 1 else -0.132), IRON, bevel=0.0)
        p.box((-2.0, y - 0.011, -0.630), (2.0, y + 0.011, -0.182), IRON, bevel=0.0)
        p.box((-2.0, y - 0.09, -0.660), (2.0, y + 0.09, -0.630), IRON, bevel=0.0)
        out = -1 if y < 0 else 1
        batch(p, IRON, [(Matrix.Translation((x, y + e * 0.045, -0.406)), (0.012, 0.068, 0.440)) for x in (-1.5, -0.5, 0.5, 1.5) for e in (-1, 1)], bevel=0.002)
        if abs(y) > 1:  # rivets only where they can be seen
            bolts(p, IRON, [((-1.95 + i * 0.1, y + out * 0.011, z), (0, out, 0)) for i in range(40) for z in (-0.215, -0.597)], r=0.011, h=0.010, sides=10)
    for x in (-1.0, 1.0):  # cross members
        p.box((x - 0.06, -1.32, -0.50), (x + 0.06, 1.32, -0.485), IRON, bevel=0.002)
        p.box((x - 0.006, -1.31, -0.485), (x + 0.006, 1.31, -0.30), IRON, bevel=0.0)


@piece("kit.tower.bollard", replaces="new", size="45 x 41 x 90", front="-Y", pivot="floor, centre")
def _(p):
    """A mooring post cut from one basalt column: flat worn head, a waist for the rope, an iron band and a steel cross pin."""
    hexa = [Vector((0.227 * math.cos(k * math.pi / 3), 0.227 * math.sin(k * math.pi / 3))) for k in range(6)]
    gather(p, [column(hexa, 0.0, 0.56, 31.0, rough=0.005, chip=0.018, gap=0.001)], ROCK)
    gather(p, [column([q * 0.80 for q in hexa], 0.50, 0.75, 7.0, rough=0.004, chip=0.0, gap=0.001)], DARK)
    gather(p, [column(hexa, 0.715, 0.90, 52.0, rough=0.005, chip=0.022, gap=0.001)], ROCK)
    hexring = [Vector((q.x, q.y, 0)) for q in bent([(*q, 0) for q in hexa], 0.03, 4, True)]
    loft(p, [[q * k + Vector((0, 0, z)) for q in hexring] for k, z in ((0.95, 0.395), (1.004, 0.395), (1.010, 0.399), (1.010, 0.461), (1.004, 0.465), (0.95, 0.465))], IRON, bevel=0.0, caps=False)
    ap = 0.227 * math.cos(math.pi / 6)
    places, items = [], []
    for k in range(6):
        a = math.pi / 6 + k * math.pi / 3
        c, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        places += [(c * (ap * 1.010) + t * d + Vector((0, 0, 0.43)), c) for d in (-0.07, 0.07)]
        items += [(frame(c * (ap - 0.0068) + t * (-0.090 + i * 0.015) + Vector((0, 0, 0.350 - (0.045 if i % 6 == 0 else 0.024) / 2)), c), (0.0035, 0.045 if i % 6 == 0 else 0.024, 0.010)) for i in range(13)]
    bolts(p, IRON, places, r=0.012, h=0.010)
    batch(p, INLAY, items)
    p.cylinder((-0.222, 0, 0.632), (0.222, 0, 0.632), 0.021, STEEL, sides=28, bevel=0.004)
    for s in (-1, 1):
        turn(p, [(0.018, 0.0), (0.034, 0.0), (0.036, 0.003), (0.036, 0.009), (0.030, 0.014), (0.018, 0.014)], IRON, axis=(s, 0, 0), origin=(s * 0.176, 0, 0.632), sides=32)


# ------------------------------------------------------------ the shelter gate
@piece("kit.tower.shelter_gate", replaces="new", size="400 x 65 x 339, opening 300 x 260", front="-Y",
       pivot="floor, centre of the opening, wall plane at Y 0 (projects 16 to 19, recedes 46)", shutter="kit.tower.shelter_shutter at (0, 12, 0); raise by 250 to open")
def _(p):
    """Basalt jambs and lintel round an iron shutter: guides, drum housing behind the lintel, a protractor over the door."""
    w, h = 1.50, 2.60
    courses = [0.0, 0.34, 0.90, 1.44, 2.02, h]
    for s in (-1, 1):
        for k, (a, b) in enumerate(zip(courses, courses[1:])):
            deep = 0.02 if k % 2 else 0.0
            x0, x1 = sorted((s * (w + 0.006), s * (w + (0.50 if k == 0 else 0.44 + deep))))
            stone(p, (x0, -0.155 if k == 0 else -0.125 + deep, a + 0.002), (x1, 0.455, b - 0.002), tone(p), bevel=0.013, rough=0.004, cuts=4, grain="z")
        # Shutter guide: a folded channel bolted into the reveal.
        x = s * w
        for y0, y1 in ((0.060, 0.074), (0.166, 0.180)):
            a, b = sorted((x + s * 0.004, x - s * 0.026))
            p.box((a, y0, 0.012), (b, y1, h), IRON, bevel=0.002, grain="z")
        a, b = sorted((x + s * 0.010, x + s * 0.0015))
        p.box((a, 0.052, 0.012), (b, 0.188, h), IRON, bevel=0.001, grain="z")
        bolts(p, IRON, [((x - s * 0.013, 0.060, 0.15 + i * 0.33), (0, -1, 0)) for i in range(8)], r=0.008, h=0.006)
        # Height rule on the front of the jamb: floor to spring, long mark every 50 cm.
        items = []
        for i in range(1, 52):
            l = 0.075 if i % 10 == 0 else 0.030
            items.append((frame((s * (w + 0.030 + l / 2), (-0.1555 if i * 0.05 < 0.34 else -0.1257 + (0.02 if (0.34 <= i * 0.05 < 0.90 or 1.44 <= i * 0.05 < 2.02) else 0)), i * 0.05), (0, -1, 0)), (l, 0.006, 0.004)))
        batch(p, INLAY, items)
    # Lintel of five wedge stones; the middle one hangs a little lower at the back, never into the opening.
    cuts = [-1.98, -1.02, -0.34, 0.34, 1.02, 1.98]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        mid = i == 2
        y = -0.160 if mid else -0.135
        z1 = 3.36 if mid else 3.22
        # Joints splay outwards like a flat arch.
        ta = a if i == 0 else a + math.copysign(0.07, a)
        tb = b if i == 4 else b + math.copysign(0.07, b)
        rings = []
        for t in (0, 0.25, 0.5, 0.75, 1):
            z = h + (z1 - h) * t
            xa, xb = a + (ta - a) * t + 0.002, b + (tb - b) * t - 0.002
            ring = []
            for x0, y0 in ((xa, 0.455), ((xa + xb) / 2, 0.455), (xb, 0.455), (xb, 0.15), (xb, y), (xb + (xa - xb) * 0.33, y), (xb + (xa - xb) * 0.67, y), (xa, y), (xa, 0.15)):
                n = noise.noise_vector(Vector((x0 * 4, y0 * 4, z * 4))) * 0.004
                ring.append((x0 + n.x * 0.3, y0 + abs(n.y) * (1 if y0 < 0.2 else -1), z + (n.z if 0 < t < 1 else 0)))
            rings.append(ring)
        loft(p, rings, (ROCK, DARK, PALE, ROCK, DARK)[i], bevel=0.013, smooth=30, segments=3)
    stone(p, (-2.0, -0.135, 3.222), (-0.42, 0.455, 3.312), DARK, bevel=0.012)
    stone(p, (0.42, -0.135, 3.222), (2.0, 0.455, 3.312), DARK, bevel=0.012)
    protractor(p, 0.0, -0.1625, 2.80, 0.26)
    p.tube([(0, -0.168, 2.80), (0, -0.168, 2.70)], 0.003, "brass", sides=8)
    turn(p, [(0.0005, 0.0), (0.013, 0.030), (0.014, 0.042), (0.006, 0.050), (0.0005, 0.052)], "brass", origin=(0, -0.176, 2.645), sides=20)
    # Drum housing behind the lintel: folded iron with ribs. It sits above the opening.
    p.box((-1.52, 0.030, h + 0.004), (1.52, 0.060, h + 0.070), IRON, bevel=0.003, grain="x")
    # Threshold: iron sill with grip bars, flush with the floor.
    p.box((-w - 0.004, -0.02, -0.03), (w + 0.004, 0.32, 0.004), IRON, bevel=0.003, grain="x")
    batch(p, IRON, [(Matrix.Translation((-1.44 + i * 0.12, 0.125, 0.0045)), (0.012, 0.24, 0.007)) for i in range(25)], bevel=0.002)


@piece("kit.tower.shelter_shutter", replaces="new", size="300 x 8 x 260", front="-Y", pivot="floor, centre; slides along Z", place="(0, 12, 0) in kit.tower.shelter_gate")
def _(p):
    """Five riveted iron plates that overlap like clapboard on three ribs, a heavy foot rail with a rubber lip, two pull bars, hold-pin holes."""
    w = 1.496
    lap = [0.16, 0.65, 1.14, 1.63, 2.12, 2.595]
    for i, (a, b) in enumerate(zip(lap, lap[1:])):
        prof = [(-0.012, a - 0.012), (0.006, a - 0.012), (0.012, b), (0.002, b), (-0.022, a + 0.040), (-0.026, a + 0.006)]
        loft(p, [[(x, y, z) for y, z in prof][::-1] for x in (-w, -0.5, 0.5, w)], IRON, bevel=0.0018, smooth=30)
        bolts(p, IRON, [((-1.44 + k * 0.12, -0.0245, a + 0.022), (0, -1, 0.05)) for k in range(25)], r=0.0085, h=0.007, sides=10)
    for x in (-1.0, 0.0, 1.0):  # ribs on the front, tapered at the ends
        rings = [[(x - k, -0.010, z), (x + k, -0.010, z), (x + k * 0.8, y, z), (x - k * 0.8, y, z)] for z, k, y in ((0.17, 0.034, -0.032), (0.26, 0.034, -0.0385), (2.46, 0.034, -0.0385), (2.57, 0.030, -0.026))]
        loft(p, rings, STEEL_D, bevel=0.003, smooth=30)
        bolts(p, STEEL, [((x, -0.038, 0.31 + k * 0.245), (0, -1, 0)) for k in range(9)], r=0.010, h=0.008 * 0.2)
    rail = section(0.074, 0.150, 0.012, 3)
    loft(p, [[(x, y, z + 0.093) for y, z in rail] for x in (-w, w)], STEEL_D, bevel=0.003)
    p.box((-w + 0.01, -0.024, 0.0), (w - 0.01, 0.024, 0.024), "rubber", bevel=0.007, segments=3, grain="x")
    items = [(frame((-1.44 + i * 0.04, -0.0375, 0.115 + (0.012 if i % 5 else 0)), (0, -1, 0)), (0.0045, 0.022 if i % 5 else 0.046, 0.0025)) for i in range(73)]
    batch(p, INLAY, items)
    for x in (-0.52, 0.52):
        pipe(p, [(x - 0.17, -0.022, 1.02), (x + 0.17, -0.022, 1.02)], 0.013, "brass", sides=12)
        for e in (-0.13, 0.13):
            p.box((x + e - 0.018, -0.0345, 0.995), (x + e + 0.018, -0.008, 1.045), STEEL_D, bevel=0.005)
    for s in (-1, 1):  # hold-pin plates: the manual pin of the ratchet lever goes in here
        x = s * 1.36
        p.box((x - 0.05, -0.034, 0.50), (x + 0.05, -0.010, 1.55), STEEL_D, bevel=0.003, grain="z")
        for k in range(7):
            turn(p, [(0.0, 0.0), (0.014, 0.0), (0.0145, 0.005), (0.020, 0.006), (0.022, 0.0), (0.022, -0.004), (0.0, -0.004)], "brass" if k == 3 else STEEL, axis=(0, -1, 0), origin=(x, -0.0345, 0.58 + k * 0.145), sides=20)
            p.cylinder((x, -0.0335, 0.58 + k * 0.145), (x, -0.0352, 0.58 + k * 0.145), 0.0135, INK, sides=16, bevel=0)


# ------------------------------------------------------------ lever, lamp, flag
RATCHET = dict(assembly=[["kit.tower.lever_base", [0, 0, 0], [0, 0, 0]], ["kit.tower.lever_handle", [0, 0, 78], [-35, 0, 0]]],
               handle="axle at (0, 0, 78), hinge axis X; -35 deg leans to the front (locked), +35 deg is held open; ratchet teeth every 5 deg")


@piece("kit.tower.lever_base", replaces="new", size="46 x 62 x 104", front="-Y", pivot="floor, centre", **RATCHET)
def _(p):
    """A cast-iron stand for the counterweight lever: two cheeks, a toothed quadrant, a brass pawl."""
    stone(p, (-0.23, -0.30, 0.0), (0.23, 0.30, 0.110), DARK, bevel=0.012, rough=0.004)
    p.box((-0.17, -0.22, 0.108), (0.17, 0.22, 0.128), IRON, bevel=0.004)
    bolts(p, STEEL, [((sx * 0.14, sy * 0.19, 0.128), (0, 0, 1)) for sx in (-1, 1) for sy in (-1, 1)], r=0.014, h=0.014)
    for s in (-1, 1):  # A-shaped cheeks with a lightening hole
        out = [(-0.19, 0.125), (0.19, 0.125), (0.19, 0.17), (0.060, 0.735), *[(0.062 * math.cos(a), 0.78 + 0.062 * math.sin(a)) for a in [math.pi * k / 10 for k in range(11)]], (-0.060, 0.735), (-0.19, 0.17)]
        hole = [(-0.105, 0.20), (0.105, 0.20), (0.035, 0.56), (-0.035, 0.56)]
        a, b = sorted((s * 0.045, s * 0.067))
        p.extrude(out, b - a, IRON, plane="yz", at=a, bevel=0.0035, holes=[[(q.x, q.y) for q in bent([(*q, 0) for q in hole], 0.03, 4, True)]])
        turn(p, [(0.0, 0.0), (0.040, 0.0), (0.040, 0.012), (0.030, 0.018), (0.0, 0.018)], STEEL, axis=(s, 0, 0), origin=(s * 0.066, 0, 0.78), sides=28, bevel=0.002)
        for y in (-0.150, 0.150):  # gussets
            tri = [(s * 0.066, 0.126), (s * 0.150, 0.126), (s * 0.150, 0.138), (s * 0.078, 0.235), (s * 0.066, 0.235)]
            p.extrude(tri, 0.012, IRON, plane="xz", at=y - 0.006, bevel=0.0025)
    p.cylinder((-0.070, 0, 0.78), (0.070, 0, 0.78), 0.022, STEEL, sides=24)
    # Quadrant above the axle with real teeth, 5 degrees each.
    teeth = []
    for k in range(-11, 12):
        a = math.radians(90 + k * 5)
        teeth += [(0.236 * math.cos(a - 0.030), 0.78 + 0.236 * math.sin(a - 0.030)), (0.258 * math.cos(a + 0.024), 0.78 + 0.258 * math.sin(a + 0.024)), (0.236 * math.cos(a + 0.034), 0.78 + 0.236 * math.sin(a + 0.034))]
    inner = [(0.196 * math.cos(math.radians(a)), 0.78 + 0.196 * math.sin(math.radians(a))) for a in range(150, 29, -6)]
    q = p.extrude(teeth + inner, 0.014, STEEL, plane="yz", at=0.052, bevel=0.0012, smooth=30)
    for a in (40, 140):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.tube([(0.059, 0.03 * c, 0.78 + 0.03 * s), (0.059, 0.205 * c, 0.78 + 0.205 * s)], 0.011, IRON, sides=12)
    dial_marks(p, (0.0665, 0, 0.78), (1, 0, 0), (0, 0, 1), 0.232, 23, -55, 55, short=0.012, long=0.024, w=0.003, mat=INLAY, thick=0.002)
    # Bone-white rule on the front of the foot and a rubber stop at each end of the throw.
    batch(p, INLAY, [(frame((-0.18 + i * 0.03, -0.301, 0.075), (0, -1, 0)), (0.004, 0.045 if i % 4 == 0 else 0.022, 0.006)) for i in range(13)])
    for s in (-1, 1):
        p.box((-0.045, s * 0.150 - 0.02, 0.58), (0.045, s * 0.150 + 0.02, 0.625), "rubber", bevel=0.008, segments=3)
        p.box((-0.052, s * 0.125 - 0.02, 0.585), (0.052, s * 0.125 + 0.012, 0.61), IRON, bevel=0.003)


@piece("kit.tower.lever_handle", replaces="new", size="22 x 16 x 138", front="-Y", pivot="axle centre, hinge axis X, points to +Z", **RATCHET)
def _(p):
    """Forged bar, two-hand grip, pawl trigger with its rod, and a stone counterweight under the axle."""
    turn(p, [(0.024, -0.036), (0.052, -0.036), (0.054, -0.030), (0.054, 0.030), (0.052, 0.036), (0.024, 0.036)], IRON, axis=(1, 0, 0), sides=36, bevel=0.0015)
    limb(p, [(-0.27, 0.040, 0.030), (-0.05, 0.046, 0.046), (0.05, 0.046, 0.056), (0.25, 0.040, 0.044), (0.60, 0.034, 0.034), (0.76, 0.034, 0.034)], IRON, r=0.28, bevel=0.002)
    turn(p, [(0.0, -0.034), (0.026, -0.034), (0.026, 0.034), (0.0, 0.034)], STEEL, axis=(1, 0, 0), sides=28)
    # Two-hand crossbar grip, ash sleeves on a steel bar.
    p.cylinder((-0.100, 0, 0.83), (0.100, 0, 0.83), 0.011, STEEL, sides=20)
    limb(p, [(0.75, 0.036, 0.036), (0.81, 0.050, 0.046), (0.858, 0.040, 0.040), (0.866, 0.030, 0.030)], IRON, r=0.4)
    for s in (-1, 1):
        turn(p, [(0.0, 0.0), (0.0175, 0.0), (0.0195, 0.008), (0.0200, 0.035), (0.0185, 0.066), (0.0205, 0.078), (0.015, 0.083), (0.0, 0.083)], "teak", axis=(s, 0, 0), origin=(s * 0.026, 0, 0.83), sides=28)
    # Pawl, its rod and the squeeze trigger.
    p.tube([(0.030, -0.028, 0.255), (0.030, -0.028, 0.76)], 0.005, STEEL, sides=10)
    limb(p, [(0.225, 0.020, 0.012, 0.043, 0.0), (0.245, 0.024, 0.026, 0.043, 0.0), (0.300, 0.024, 0.030, 0.043, -0.004), (0.325, 0.020, 0.020, 0.043, -0.010)], "brass", r=0.25)
    for z in (0.36, 0.56):
        p.box((0.012, -0.036, z), (0.037, -0.010, z + 0.022), IRON, bevel=0.003)
    pipe(p, [(0.030, -0.028, 0.75), (0.030, -0.052, 0.775), (-0.075, -0.052, 0.800)], 0.0055, "brass", bend=0.02, sides=10)
    # Counterweight: a stone cheese in an iron strap.
    turn(p, [(0.0, -0.072), (0.070, -0.072), (0.079, -0.062), (0.081, 0.0), (0.079, 0.062), (0.070, 0.072), (0.0, 0.072)], PALE, axis=(1, 0, 0), origin=(0, 0, -0.33), sides=40, smooth=34)
    turn(p, [(0.078, -0.020), (0.0845, -0.020), (0.0845, 0.020), (0.078, 0.020)], IRON, axis=(1, 0, 0), origin=(0, 0, -0.33), sides=40)
    bolts(p, STEEL, [((s * 0.071, 0, -0.33), (s, 0, 0)) for s in (-1, 1)], r=0.018, h=0.014)


@piece("kit.tower.warning_lamp", replaces="new", size="24 x 30 x 46", front="-Y", pivot="wall plane, centre of the back plate at its foot", light="amber point light at (0, -17, 27)")
def _(p):
    """A bulkhead beacon: iron plate and arm, stepped collar, ribbed amber glass inside a brass cage, a rain cap."""
    p.extrude([(q.x, q.y) for q in bent([(-0.085, 0.0, 0), (0.085, 0.0, 0), (0.085, 0.34, 0), (-0.085, 0.34, 0)], 0.03, 5, True)], 0.014, IRON, plane="xz", at=-0.014, bevel=0.003)
    bolts(p, STEEL, [((sx * 0.062, -0.014, z), (0, -1, 0)) for sx in (-1, 1) for z in (0.03, 0.31)], r=0.010, h=0.008)
    y = -0.17
    limb(p, [(-0.012, 0.075, 0.150, 0, 0.13), (-0.07, 0.058, 0.100, 0, 0.125), (y, 0.050, 0.050, 0, 0.115)], IRON, r=0.3, axis="y")
    turn(p, [(0.0, 0.085), (0.060, 0.085), (0.066, 0.092), (0.066, 0.118), (0.092, 0.126), (0.095, 0.132), (0.095, 0.156), (0.090, 0.162), (0.0, 0.162)], IRON, origin=(0, y, 0), sides=40, bevel=0.0015)
    glass = [(0.0, 0.160), (0.064, 0.160)]
    for k in range(8):
        z = 0.166 + k * 0.024
        glass += [(0.066, z), (0.071, z + 0.012), (0.066, z + 0.023)]
    glass += [(0.050, 0.372), (0.0, 0.374)]
    turn(p, glass, AMBER, origin=(0, y, 0), sides=40)
    for z in (0.222, 0.300):
        ring = [(0.085 * math.cos(a), y + 0.085 * math.sin(a), z) for a in [math.tau * k / 40 for k in range(40)]]
        p.tube(ring, 0.004, "brass", sides=10, closed=True)
    for k in range(6):
        a = math.tau * (k + 0.5) / 6
        c, s = math.cos(a), math.sin(a)
        pipe(p, [(0.083 * c, y + 0.083 * s, 0.150), (0.0885 * c, y + 0.0885 * s, 0.26), (0.085 * c, y + 0.085 * s, 0.385)], 0.0045, "brass", bend=0.03, sides=10)
    turn(p, [(0.0, 0.376), (0.100, 0.372), (0.112, 0.374), (0.113, 0.380), (0.105, 0.390), (0.060, 0.424), (0.026, 0.434), (0.022, 0.452), (0.010, 0.460), (0.0, 0.460)], IRON, origin=(0, y, 0), sides=56, smooth=50)
    dial = [(frame((0.0955 * math.cos(a), y + 0.0955 * math.sin(a), 0.144), (math.cos(a), math.sin(a), 0)), (0.002, 0.014, 0.0012)) for a in [math.tau * k / 48 for k in range(48)]]
    batch(p, INLAY, dial)


@piece("kit.tower.wind_flag_post", replaces="new", size="143 x 43 x 309", front="-Y", pivot="floor, centre of the post", wind="the windsock streams to +X; turn the piece so +X is downwind")
def _(p):
    """A ranging pole on a stone foot with an anemometer and a banded windsock. Players read the crosswind from it."""
    foot = [Vector((0.215 * math.cos(k * math.pi / 3), 0.215 * math.sin(k * math.pi / 3))) for k in range(6)]
    gather(p, [column(foot, 0.0, 0.30, 11.0, rough=0.008, chip=0.02)], ROCK)
    turn(p, [(0.030, 0.290), (0.110, 0.290), (0.113, 0.296), (0.112, 0.308), (0.050, 0.322), (0.046, 0.380), (0.042, 0.388), (0.030, 0.388)], IRON, sides=36)
    bolts(p, STEEL, [((0.085 * math.cos(a), 0.085 * math.sin(a), 0.309), (0, 0, 1)) for a in [math.tau * k / 6 for k in range(6)]], r=0.010, h=0.010)
    z = 0.32
    for k in range(13):  # ranging-rod bands, 20 cm each
        r0, r1 = 0.030 - k * 0.0011, 0.030 - (k + 1) * 0.0011
        p.lathe([(0.0, z), (r0, z), (r1, z + 0.20), (0.0, z + 0.20)], "tower_ceramic" if k % 2 else "tower_band", sides=24)
        z += 0.20
    turn(p, [(0.0, 0.0), (0.024, 0.0), (0.026, 0.010), (0.020, 0.030), (0.012, 0.040), (0.012, 0.115), (0.022, 0.122), (0.024, 0.140), (0.014, 0.160), (0.0, 0.164)], "brass", origin=(0, 0, z - 0.005), sides=28)
    hub = z + 0.127
    for k in range(3):  # anemometer cups
        a = math.tau * k / 3 + 0.5
        c = Vector((math.cos(a), math.sin(a), 0))
        t = Vector((-c.y, c.x, 0))
        end = c * 0.165 + Vector((0, 0, hub))
        p.tube([Vector((0, 0, hub)), end], 0.004, STEEL, sides=8)
        turn(p, [(0.0, 0.045), (0.022, 0.040), (0.038, 0.022), (0.044, 0.0), (0.0425, 0.0), (0.036, 0.020), (0.021, 0.037), (0.0, 0.042)], "tower_ceramic", axis=t, origin=end, sides=26)
    # Windsock: a steel hoop on a swivel, five cloth bands that sag and flutter more towards the open tail.
    top = 2.70
    for zz in (top - 0.10, top + 0.10):
        turn(p, [(0.014, -0.012), (0.026, -0.012), (0.027, 0.0), (0.026, 0.012), (0.014, 0.012)], "brass", origin=(0, 0, zz), sides=28)
        p.tube([(0.020, 0, zz), (0.075, 0, top + (zz - top) * 1.62)], 0.0055, STEEL, sides=10)
    hoop = [(0.075, 0.165 * math.cos(t), top + 0.165 * math.sin(t)) for t in [math.tau * k / 48 for k in range(48)]]
    p.tube(hoop, 0.0062, STEEL, sides=10, closed=True)

    def sock(u, a):  # u 0..1 along the sock, a round it
        r = 0.166 - 0.072 * u
        x = 0.075 + 1.14 * u
        r *= 1 + 0.055 * u * math.sin(3 * a + u * 9) + 0.035 * math.sin(u * 26 + 2 * a) * u
        y = 0.050 * u * math.sin(u * 7.5 + 0.6)
        z = top - 0.150 * u * u + 0.020 * u * math.sin(u * 10)
        squash = 1 - 0.20 * u
        return x + 0.020 * u * math.sin(a * 2 + 1), y + r * math.cos(a) * (2 - squash), z + r * math.sin(a) * squash
    for k in range(5):
        a0, a1 = k / 5, (k + 1) / 5
        p.sheet(lambda u, v, a0=a0, a1=a1: sock(a0 + (a1 - a0) * v, math.tau * u), 56, 16, "tower_flag" if k % 2 else "home_cotton", (1.0, 0.23), thickness=0.0018)
    for u in (0.004, 0.2, 0.4, 0.6, 0.8, 0.996):  # flat-felled seams between the bands and a hem at each end
        p.tube([sock(u, math.tau * k / 56) for k in range(56)], 0.0026, "home_cotton", sides=8, closed=True)
