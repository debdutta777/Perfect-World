"""Trees family: rain tree, krishnachura, banyan and coconut palm as they stand in Kolkata, each in three levels of detail.

    blender -b --factory-startup --python build_kit.py -- --modules kit_trees --out D:\\PWWork\\artlab\\fbx\\trees
Leaf cards come from textures/pack_trees.py (four cells in one square). kit.trees.<tree>_l0 is for the player's surroundings, _l1 for the
street, _l2 for everything behind; all three share trunk, height and crown outline, so a change of level does not move the tree.

How a tree grows here: points are scattered in the space its crown fills, and branches grow step by step towards the points that are
nearest to them (space colonisation, Runions 2007). Thickness follows from the number of twigs a branch feeds. Pivot: floor, centre of
the trunk; the trunk goes 30 cm into the ground for slopes. Banyan: hanging and rooted aerial roots, and nothing else about its foot.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector, kdtree, noise

from pwkit import piece, slot

UP = Vector((0, 0, 1))
CELLS = {"a": (0.0, 0.5), "b": (0.5, 0.5), "c": (0.0, 0.0), "d": (0.5, 0.0)}  # lower left corner in UV, each 0.5 wide
MARGIN = 0.004


class Shell:
    """Faces with their UVs and, for leaves, chosen normals."""

    def __init__(self):
        self.points, self.normals, self.faces, self.uvs = [], [], [], []

    def add(self, p, n=None):
        self.points.append(Vector(p))
        self.normals.append(Vector(n) if n is not None else Vector((0, 0, 0)))
        return len(self.points) - 1

    def face(self, corners, uvs):
        self.faces.append(corners)
        self.uvs.append(uvs)

    def finish(self, part, mat, custom):
        me = bpy.data.meshes.new(part.name)
        me.from_pydata(self.points, [], self.faces)
        layer = me.uv_layers.new(name="UVMap")
        for poly, uvs in zip(me.polygons, self.uvs):
            for li, uv in zip(poly.loop_indices, uvs):
                layer.data[li].uv = uv
        me.shade_smooth()
        me.materials.append(slot(mat))
        me.update()
        # Every shell gets explicit normals, so that joining bark and leaves keeps the leaves' own ones.
        me.normals_split_custom_set_from_vertices([n.normalized() if n.length > 1e-6 else UP for n in self.normals] if custom
                                                  else [v.normal.copy() for v in me.vertices])
        ob = bpy.data.objects.new(part.name, me)
        bpy.context.scene.collection.objects.link(ob)
        part.objects.append(ob)
        return ob


# ------------------------------------------------------------------ wood
def grow(rng, trunk, targets, step, reach, kill, sag=0.0, limit=2600):
    """(positions, parents) of a skeleton that starts with the trunk's points and grows towards the targets."""
    nodes, parent = [Vector(p) for p in trunk], [i - 1 for i in range(len(trunk))]
    alive = [Vector(t) for t in targets]
    tried = set()
    while alive and len(nodes) < limit:
        tree = kdtree.KDTree(len(nodes))
        for i, p in enumerate(nodes):
            tree.insert(p, i)
        tree.balance()
        pull, kept = {}, []
        for t in alive:
            p, i, d = tree.find(t)
            if d <= kill:
                continue
            kept.append(t)
            if d <= reach:
                pull.setdefault(i, []).append((t - p).normalized())
        alive, born = kept, 0
        for i, ways in pull.items():
            way = sum(ways, Vector()) / len(ways) + Vector((rng.gauss(0, 0.12), rng.gauss(0, 0.12), rng.gauss(0, 0.10) - sag))
            back = nodes[i] - nodes[parent[i]] if parent[i] >= 0 else UP
            way = (way.normalized() + back.normalized() * 0.45).normalized()
            spot = nodes[i] + way * step
            key = (i, round(spot.x, 1), round(spot.y, 1), round(spot.z, 1))
            if key in tried:
                continue
            tried.add(key)
            nodes.append(spot)
            parent.append(i)
            born += 1
        if not born:
            break
    return nodes, parent


def thickness(parent, tip, power, largest):
    """Radius of every node: the cross-sections of the branches add up (with an exponent), scaled to the trunk's radius."""
    load = [0.0] * len(parent)
    for i in range(len(parent) - 1, -1, -1):
        load[i] = load[i] or 1.0
        if parent[i] >= 0:
            load[parent[i]] += load[i]
    radius = [tip * w ** (1 / power) for w in load]
    scale = largest / radius[0]
    return [max(tip, r * (1 + (scale - 1) * min(1.0, r / radius[0] * 1.6))) for r in radius]


def chains(nodes, parent, radius):
    """Runs of nodes from a fork to a twig's end. The thickest child goes on; the others start new runs at the fork."""
    children = [[] for _ in nodes]
    for i, p in enumerate(parent):
        if p >= 0:
            children[p].append(i)
    out, todo = [], [(None, 0)]
    while todo:
        start, at = todo.pop()
        line, thick = ([nodes[start]], [min(radius[start], radius[at] * 1.25)]) if start is not None else ([], [])
        while True:
            line.append(nodes[at])
            thick.append(radius[at])
            rest = sorted(children[at], key=lambda k: -radius[k])
            if not rest:
                break
            todo += [(at, k) for k in rest[1:]]
            at = rest[0]
        out.append((line, thick))
    return out


def smooth(line, times=2):
    for _ in range(times):
        line = [line[0]] + [line[i] * 0.5 + (line[i - 1] + line[i + 1]) * 0.25 for i in range(1, len(line) - 1)] + [line[-1]]
    return line


def limb(shell, line, thick, sides, shape=None):
    """A bent, tapering tube with bark UVs in metres. shape(point, angle, radius) -> radius for flutes and scars."""
    if len(line) < 2:
        return
    axis = (line[1] - line[0]).normalized()
    side = axis.orthogonal().normalized()
    run, rings = 0.0, []
    for i, p in enumerate(line):
        ahead = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = (side - ahead * side.dot(ahead)).normalized()
        other = ahead.cross(side)
        run += (p - line[i - 1]).length if i else 0.0
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            r = shape(p, a, thick[i]) if shape else thick[i]
            way = side * math.cos(a) + other * math.sin(a)
            ring.append(shell.add(p + way * r, way))
        rings.append((ring, run))
    around = max(1, round(2 * math.pi * thick[0])) if thick[0] > 0.12 else 2 * math.pi * max(thick[0], 0.02)
    for (low, v0), (high, v1) in zip(rings, rings[1:]):
        for k in range(sides):
            n = (k + 1) % sides
            u0, u1 = k / sides * around, (k + 1) / sides * around
            shell.face((low[k], low[n], high[n], high[k]), ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    end = shell.add(line[-1] + (line[-1] - line[-2]).normalized() * thick[-1], axis)
    ring, v = rings[-1]
    for k in range(sides):
        shell.face((ring[k], ring[(k + 1) % sides], end), ((0, v), (0.02, v), (0.01, v + 0.02)))


def wood(part, mat, nodes, parent, radius, level, thinnest, flare=0.6, shape=None, extra=()):
    shell = Shell()
    most = {0: 16, 1: 8, 2: 5}[level]
    for line, thick in chains(nodes, parent, radius):
        if thick[0] < thinnest and line[0].z > 0.2:
            continue
        if len(line) > 4 and level:  # fewer rings
            keep = list(range(0, len(line), 1 + level)) + ([len(line) - 1] if (len(line) - 1) % (1 + level) else [])
            line, thick = [line[k] for k in keep], [thick[k] for k in keep]
        line = smooth(line)
        thick = [r * (1 + flare * math.exp(-max(p.z, 0) / 0.45)) for p, r in zip(line, thick)]
        sides = max(3 if level else 4, min(most, int(4 + thick[0] * (34 if level == 0 else 14))))
        limb(shell, line, thick, sides, shape if thick[0] > 0.25 and level < 2 else None)
    for line, thick in extra:
        limb(shell, line, thick, {0: 6, 1: 4, 2: 3}[level])
    return shell.finish(part, mat, False)


# ------------------------------------------------------------------ leaves
def card(shell, rng, foot, along, face, size, cell, centre, soft, bend=0.18, wide=1.0):
    """One twig card. foot: where the stalk is; along: where it grows; face: the side that looks out of the crown."""
    along = along.normalized()
    face = (face - along * face.dot(along))
    face = face.normalized() if face.length > 1e-3 else along.orthogonal().normalized()
    across = along.cross(face).normalized()
    if along.cross(across).dot(face) < 0:  # keep the front of the card on the outer side
        across = -across
    u0, v0 = CELLS[cell]
    u0, v0, w = u0 + MARGIN, v0 + MARGIN, 0.5 - 2 * MARGIN
    flip = rng.random() < 0.5
    rows = []
    for j in range(3):
        t = j / 2
        row = []
        for i in range(3):
            s = i / 2 - 0.5
            p = foot + along * size * t + across * size * wide * s - face * size * bend * (t * t * 0.7 + abs(s) * 0.8)
            out = (p - centre).normalized()
            row.append(shell.add(p, out * soft + face * (1 - soft)))
        rows.append(row)
    # Two quads along the fold, or four when the tip bends: the fold hides that a card is flat.
    for j in range(2):
        for i in range(2):
            c = (rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])
            st = [(i / 2, j / 2), ((i + 1) / 2, j / 2), ((i + 1) / 2, (j + 1) / 2), (i / 2, (j + 1) / 2)]
            uv = [(u0 + (1 - s if flip else s) * w, v0 + t * w) for s, t in st]
            a, b, d = (shell.points[k] for k in (c[0], c[1], c[3]))
            if (b - a).cross(d - a).dot(face) < 0:
                c, uv = c[::-1], uv[::-1]
            shell.face(c, uv)


def crown(part, mat, rng, spots, nodes, centre, size, cells, soft, lift, droop=0.0, limit=None):
    """Cards at the spots, each hung on the nearest twig."""
    tree = kdtree.KDTree(len(nodes))
    for i, p in enumerate(nodes):
        tree.insert(p, i)
    tree.balance()
    shell = Shell()
    if limit and len(spots) > limit:
        spots = [spots[int(i * len(spots) / limit)] for i in range(limit)]
    for spot in spots:
        near, _, gap = tree.find(spot)
        out = (spot - centre).normalized()
        face = (out + UP * lift + Vector((rng.gauss(0, 0.35), rng.gauss(0, 0.35), rng.gauss(0, 0.25)))).normalized()
        level = Vector((out.x, out.y, 0))
        along = spot - near if gap > size * 0.15 else out
        along = along.normalized() * 0.6 + level * 0.7 + Vector((rng.gauss(0, 0.5), rng.gauss(0, 0.5), rng.gauss(0, 0.2) - droop))
        big = size * rng.uniform(0.82, 1.18)
        card(shell, rng, spot - along.normalized() * big * 0.45, along, face, big, rng.choice(cells), centre, soft)
    return shell.finish(part, mat, True)


def scatter(rng, count, make, apart):
    """Points from make() that keep their distance, in a mixed order."""
    out, grid = [], {}
    for _ in range(count * 40):
        p = make()
        if p is None:
            continue
        key = tuple(int(math.floor(v / apart)) for v in p)
        if any((p - q).length < apart for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for q in grid.get((key[0] + x, key[1] + y, key[2] + z), ())):
            continue
        grid.setdefault(key, []).append(p)
        out.append(p)
        if len(out) >= count:
            break
    rng.shuffle(out)
    return out


def umbrella(rng, radius, low, high, thick, uneven):
    """A point in the leaf layer of a spreading crown: a domed shell, hollow and open below, with a wavy edge."""
    a, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random())
    edge = radius * (1 + uneven * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, radius))))
    top = low + (high - low) * math.sqrt(max(0.0, 1 - (r * 0.98) ** 2.2))
    top += uneven * 1.6 * noise.noise(Vector((math.cos(a) * r * 2.6, math.sin(a) * r * 2.6, 5.0 + radius)))
    return Vector((math.cos(a) * r * edge, math.sin(a) * r * edge, top - thick * rng.random() ** 1.5))


def leaning(rng, height, points, lean):
    way = Vector((rng.gauss(0, lean), rng.gauss(0, lean), 0))
    return [Vector((0, 0, -0.3))] + [Vector((way.x * (i / points) ** 1.5, way.y * (i / points) ** 1.5, height * i / points)) for i in range(points + 1)]


def spreading(part, level, name, seed, trunk, girth, radius, low, high, thick, uneven, counts, sizes, cells, soft, lift, power=2.3, step=0.55, droop=0.0,
              hidden=(0.0, 0.05, 0.11), shape=None, roots=None, flare=0.6, sag=0.0):
    """All broad-leaved trees. The skeleton is grown from the same seed at every level, so the levels agree."""
    rng = random.Random(seed)
    stem = leaning(rng, trunk, max(3, int(trunk / 0.5)), 0.12 * trunk)
    targets = scatter(rng, 900, lambda: umbrella(rng, radius * 0.94, low, high - 0.3, thick, uneven), radius * 0.085)
    nodes, parent = grow(rng, stem, targets, step, radius * 1.25, step * 1.5, sag)
    girths = thickness(parent, 0.012, power, girth)
    extra = roots(rng, nodes, girths, level) if roots else ()
    wood(part, f"trees_{name}_bark", nodes, parent, girths, level, hidden[level], flare, shape, extra)
    # A card reaches past its spot, a large one farther: the spots of the coarse levels move in, so the outlines stay the same.
    inset = (sizes[level] - sizes[0]) * 0.42
    spots = scatter(random.Random(seed + 7), counts[level],
                    lambda: umbrella(rng, radius - inset, low + inset * 0.6, high - inset * 0.35, thick, uneven), sizes[level] * 0.28)
    centre = Vector((0, 0, low - (high - low) * 0.35))
    crown(part, f"trees_{name}_leaf", random.Random(seed + 11), spots, nodes, centre, sizes[level], cells[level], soft, lift, droop)


@piece("kit.trees.rain_tree_l0", size=(18.0, 18.0, 12.5), pivot="floor, trunk")
@piece("kit.trees.rain_tree_l1", size=(18.0, 18.0, 12.5), pivot="floor, trunk")
@piece("kit.trees.rain_tree_l2", size=(18.0, 18.0, 12.5), pivot="floor, trunk")
def rain_tree(p):
    """Samanea saman, the old avenue tree: a short thick trunk, a few huge level limbs, a flat umbrella half again as wide as high."""
    level = int(p.name[-1])
    spreading(p, level, "rain", 41, trunk=2.6, girth=0.52, radius=8.6, low=6.0, high=12.0, thick=2.1, uneven=0.20, counts=(2300, 850, 210), sizes=(1.05, 1.65, 2.9),
              cells=("abc", "ccd", "d"), soft=0.60, lift=0.9, power=2.2, step=0.6)


@piece("kit.trees.krishnachura_l0", size=(10.5, 10.5, 8.6), pivot="floor, trunk")
@piece("kit.trees.krishnachura_l1", size=(10.5, 10.5, 8.6), pivot="floor, trunk")
@piece("kit.trees.krishnachura_l2", size=(10.5, 10.5, 8.6), pivot="floor, trunk")
def krishnachura(p):
    """Delonix regia in its summer flower: thin smooth limbs, an airy umbrella of ferns, scarlet on top."""
    level = int(p.name[-1])
    spreading(p, level, "krishna", 73, trunk=2.2, girth=0.24, radius=5.0, low=4.6, high=8.2, thick=1.5, uneven=0.24, counts=(1250, 460, 130), sizes=(0.90, 1.35, 2.2),
              cells=("abbc", "bcd", "d"), soft=0.55, lift=1.1, power=2.3, step=0.42, droop=0.15, hidden=(0.0, 0.03, 0.07))


def flutes(p, angle, radius):
    """A banyan's foot is a bundle of grown-together roots."""
    deep = 0.22 * math.exp(-max(p.z, 0) / 2.6)
    return radius * (1 + deep * math.cos(angle * 6 + p.z * 0.25) + deep * 0.5 * math.cos(angle * 11 + 1.3))


def aerial_roots(rng, nodes, girths, level):
    """Straight roots let down from the limbs: some have reached the ground and thickened, most still hang."""
    out, limbs = [], [i for i, p in enumerate(nodes) if girths[i] > 0.05 and p.z > 3.2 and 1.4 < math.hypot(p.x, p.y) < 6.0]
    rng.shuffle(limbs)
    taken = []
    for number, i in enumerate(limbs):
        top = nodes[i]
        if any(math.hypot(top.x - q.x, top.y - q.y) < 0.55 for q in taken):
            continue
        taken.append(top)
        rooted = len(taken) <= 9
        if not rooted and level == 2 or len(taken) > (46 if level == 0 else 20):
            break
        foot = -0.25 if rooted else top.z - rng.uniform(0.8, 0.75 * top.z)
        thick = rng.uniform(0.05, 0.15) if rooted else rng.uniform(0.010, 0.024)
        steps = 7 if level == 0 else 3
        way = Vector((rng.gauss(0, 0.12), rng.gauss(0, 0.12), 0))
        line = [Vector((top.x + way.x * t * t + 0.03 * math.sin(t * 7 + number), top.y + way.y * t * t, top.z + (foot - top.z) * t)) for t in (k / steps for k in range(steps + 1))]
        out.append((line, [thick * (1.0 + (0.7 * (k / steps) ** 4 if rooted else -0.5 * k / steps)) for k in range(steps + 1)]))
    return out


@piece("kit.trees.banyan_l0", size=(16.0, 16.0, 12.0), pivot="floor, trunk")
@piece("kit.trees.banyan_l1", size=(16.0, 16.0, 12.0), pivot="floor, trunk")
@piece("kit.trees.banyan_l2", size=(16.0, 16.0, 12.0), pivot="floor, trunk")
def banyan(p):
    """Ficus benghalensis: a fluted bundle of a trunk, a dense dark dome that comes low at its edge, aerial roots under it."""
    level = int(p.name[-1])
    spreading(p, level, "banyan", 19, trunk=2.4, girth=0.62, radius=7.4, low=4.2, high=11.6, thick=2.6, uneven=0.16, counts=(2500, 900, 230), sizes=(1.00, 1.60, 2.8),
              cells=("abc", "ccd", "d"), soft=0.62, lift=0.55, power=2.1, step=0.6, droop=0.15, shape=flutes, roots=aerial_roots, flare=0.7)


# ------------------------------------------------------------------ palm
def palm_frond(shell, rng, crown_top, turn, rise, length, old, level):
    """A frond as a strip along a drooping curve, folded like a roof along its rib."""
    steps = {0: 9, 1: 5, 2: 3}[level]
    out = Vector((math.cos(turn), math.sin(turn), 0))
    point, pitch, line = crown_top + out * 0.10, rise, []
    for i in range(steps + 1):
        line.append((point.copy(), pitch))
        point = point + (out * math.cos(pitch) + UP * math.sin(pitch)) * length / steps
        pitch -= (0.55 + 0.75 * max(0.0, math.cos(rise))) / steps * (1.0 + 0.8 * i / steps)
    side = out.cross(UP).normalized()
    u0 = 0.5 if old else 0.0
    wide = length * 0.25
    rows = []
    for i, (q, pitch) in enumerate(line):
        t = i / steps
        up = (UP * math.cos(pitch) - out * math.sin(pitch)).normalized()
        hang = 0.42 + 0.35 * t
        row = [shell.add(q + side * wide * s - UP * wide * abs(s) * hang, (up + UP * 0.6 + side * s * 0.5)) for s in (-1, 0, 1)]
        rows.append((row, 0.01 + 0.98 * t))
    for (low, v0), (high, v1) in zip(rows, rows[1:]):
        for i in range(2):
            u = u0 + 0.004 + i * 0.246
            c, uv = (low[i], low[i + 1], high[i + 1], high[i]), ((u, v0), (u + 0.246, v0), (u + 0.246, v1), (u, v1))
            a, b, d = (shell.points[k] for k in (c[0], c[1], c[3]))
            if (b - a).cross(d - a).z < 0 and rise > -0.7:
                c, uv = c[::-1], uv[::-1]
            shell.face(c, uv)


@piece("kit.trees.coconut_palm_l0", size=(8.0, 8.0, 12.5), pivot="floor, trunk")
@piece("kit.trees.coconut_palm_l1", size=(8.0, 8.0, 12.5), pivot="floor, trunk")
@piece("kit.trees.coconut_palm_l2", size=(8.0, 8.0, 12.5), pivot="floor, trunk")
def coconut_palm(p):
    """Cocos nucifera: a thin leaning trunk with leaf scars, swollen at the foot, two dozen fronds from upright to hanging, green nuts."""
    level = int(p.name[-1])
    rng = random.Random(5)
    tall, steps = 9.6, {0: 64, 1: 12, 2: 5}[level]

    def at(t):
        return Vector((0.55 * t ** 1.7, 0.22 * math.sin(t * 2.2), -0.3 + (tall + 0.3) * t))
    line = [at(i / steps) for i in range(steps + 1)]
    thick = [0.115 + 0.13 * math.exp(-max(q.z, 0) / 0.5) + 0.02 * (1 - i / steps) + (0.007 * (i % 2) if level == 0 else 0) for i, q in enumerate(line)]
    bark = Shell()
    limb(bark, line, thick, {0: 14, 1: 8, 2: 4}[level])
    bark.finish(p, "trees_palm_bark", False)
    top = line[-1]
    leaves = Shell()
    count = {0: 26, 1: 20, 2: 13}[level]
    for i in range(count):
        t = i / (count - 1)
        rise = 1.32 - 1.75 * t + rng.gauss(0, 0.06)
        palm_frond(leaves, rng, top + UP * (0.18 * (1 - t)), i * 2.39996 + rng.gauss(0, 0.08), rise, 4.1 * (0.80 + 0.25 * math.sin(math.pi * min(1, t + 0.25))),
                   False, level)
    for i in range({0: 3, 1: 2, 2: 0}[level]):  # dead fronds that still hang on
        palm_frond(leaves, rng, top - UP * 0.15, i * 2.2 + 0.7, -1.05, 3.1, True, level)
    leaves.finish(p, "trees_palm_leaf", True)
    for i in range({0: 14, 1: 5, 2: 0}[level]):
        a, r = i * 2.4, 0.24 + 0.05 * (i % 3)
        nut = p.lathe([(0.0, -0.13), (0.07, -0.11), (0.105, -0.03), (0.10, 0.05), (0.05, 0.12), (0.0, 0.135)], "trees_coconut", sides=10 if level == 0 else 6)
        nut.data.transform(Matrix.Translation(top + Vector((math.cos(a) * r, math.sin(a) * r, -0.22 - 0.09 * (i % 4)))) @ Matrix.Rotation(rng.uniform(-0.5, 0.5), 4, "X"))
