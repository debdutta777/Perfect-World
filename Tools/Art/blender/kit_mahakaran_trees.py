"""Trees, shrubs, pot flowers and lawn of the square round Lal Dighi, with every leaf a small folded face instead of a painted card.

    blender -b --factory-startup --python build_mahakaran.py -- --only trees        (writes SM_mahakaran_tree_*, SM_mahakaran_green_*)

Why faces: a painted card of 0.6 m turned into one big solid leaf a few metres away. A leaf here is two triangles, 6 to 12 cm long, opaque,
so the sky stays visible between them and Nanite draws them cheaply; far away Nanite keeps their area (pw_meshes.py: "leaves").
How a tree grows: its crown is a set of flat clouds of leaves ("pads") with gaps between them, as on the rain trees of the Maidan. Branches grow
towards the pads (kit_trees.grow), then twigs with leaves in two rows fill each pad.
What stands in the photographs: large old spreading trees, dense dark ones along the front of the secretariat, coconut palms round the water,
yellow-flowering and red-flowering trees, bougainvillea over the railings, low golden-green cushions and pots of flowers in the garden.

UV0 of a leaf: u = number of the leaf + place across it, v = place along it. The leaf material reads its own tone from the number.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Vector, noise

import kit_renew_lib as rl  # noqa: F401  (loads kit_trees under its own family)
import kit_trees as T
from pwkit import slot

UP = np.array([0.0, 0.0, 1.0])


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


class Leaves:
    """Folded leaves collected as arrays and written as one mesh object for each surface."""

    def __init__(self):
        self.sets = {}

    def add(self, mat, foot, along, face, long, wide, out, soft=.5, bend=.12):
        """foot, along, face, out: n x 3; long, wide: n. A leaf is foot, right, tip, left; it folds a little along its rib."""
        n = len(foot)
        long, wide = (np.broadcast_to(np.asarray(v, float), (n,)) for v in (long, wide))
        along = unit(along)
        face = unit(face - along * (face * along).sum(1, keepdims=True))
        side = np.cross(along, face)
        mid = foot + along * (long * .46)[:, None] + face * (long * bend)[:, None]
        pts = np.stack([foot, mid + side * (wide / 2)[:, None], foot + along * long[:, None], mid - side * (wide / 2)[:, None]], 1)
        nor = unit(face * (1 - soft) + unit(out) * soft)
        self.sets.setdefault(mat, []).append((pts, nor))

    def finish(self, part):
        for mat, rows in self.sets.items():
            pts, nor = np.concatenate([r[0] for r in rows]), np.concatenate([r[1] for r in rows])
            n = len(pts)
            me = bpy.data.meshes.new(part.name)
            me.vertices.add(n * 4)
            me.vertices.foreach_set("co", pts.reshape(-1).astype(np.float32))
            quad = np.arange(n * 4).reshape(n, 4)
            tri = np.concatenate([quad[:, (0, 1, 2)], quad[:, (0, 2, 3)]], 1).reshape(-1)
            me.loops.add(n * 6)
            me.loops.foreach_set("vertex_index", tri.astype(np.int32))
            me.polygons.add(n * 2)
            me.polygons.foreach_set("loop_start", np.arange(0, n * 6, 3, dtype=np.int32))
            layer = me.uv_layers.new(name="UVMap")
            number = (np.arange(n) * 7 % 61).astype(float)
            uv = np.zeros((n, 4, 2))
            uv[:, :, 0] = number[:, None] + np.array([.5, .98, .5, .02])
            uv[:, :, 1] = np.array([.02, .46, .98, .46])
            uv = np.concatenate([uv[:, (0, 1, 2)], uv[:, (0, 2, 3)]], 1)
            layer.data.foreach_set("uv", uv.reshape(-1).astype(np.float32))
            me.polygons.foreach_set("use_smooth", np.ones(n * 2, dtype=bool))
            me.materials.append(slot(mat))
            me.update(calc_edges=True)
            me.normals_split_custom_set_from_vertices(np.repeat(nor, 4, 0).astype(np.float32))
            ob = bpy.data.objects.new(part.name, me)
            bpy.context.scene.collection.objects.link(ob)
            part.objects.append(ob)


def sprays(L, rng, mat, at, way, face, centre, long, leaf, wide, pairs, droop=.15, soft=.5, tone=None):
    """Twigs with leaves in two rows. at, way, face, centre: n x 3 (centre: middle of the pad each belongs to)."""
    n = len(at)
    way = unit(way)
    face = unit(face - way * (face * way).sum(1, keepdims=True))
    side = np.cross(way, face)
    long = long * rng.uniform(.75, 1.2, n)
    for k in range(pairs * 2 + 1):
        tip = k == pairs * 2
        t = 1.0 if tip else (k // 2 + .55) / (pairs + .35)
        s = 0 if tip else (1 if k % 2 else -1)
        a = rng.normal(.95, .16, n)[:, None]
        along = way if tip else way * np.cos(a) + side * s * np.sin(a)
        along = along - UP * (droop * (.6 + t)) + rng.normal(0, .13, (n, 3))
        foot = at + way * (long * t)[:, None] - UP * (long * droop * t * t)[:, None]
        size = leaf * rng.uniform(.75, 1.2, n) * (.72 + .5 * math.sin(math.pi * min(1, .2 + .75 * t)))
        lean = face + side * (s * -.25) + rng.normal(0, .22, (n, 3))
        m = mat if tone is None else tone(k)
        L.add(m, foot, along, lean, size, size * wide, foot - centre, soft)


def pads_of(rng, R, low, high, count, size, flat, uneven=.3, deep=.55, seed=0.0, open_=0.0):
    """Clouds of leaves under a dome: (middle, radius). They keep apart, so that light falls between them."""
    rows = []
    for _ in range(count * 60):
        a, q = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(open_, 1))
        edge = R * (1 + uneven * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, seed))))
        top = low + (high - low) * math.sqrt(max(0, 1 - (q * .97) ** 2.3)) + uneven * 1.5 * noise.noise(Vector((math.cos(a) * q * 2.4, math.sin(a) * q * 2.4, seed + 4)))
        z = top - (high - low) * deep * rng.uniform(0, 1) ** 1.6 * (1 - .4 * q)
        r = size * rng.uniform(.72, 1.25) * (1.08 - .3 * q)
        p = Vector((math.cos(a) * q * (edge - r * .6), math.sin(a) * q * (edge - r * .6), max(low, z)))
        if all(math.hypot(p.x - o.x, p.y - o.y) + abs(p.z - o.z) / flat * .55 > (r + s) * .66 for o, s in rows):
            rows.append((p, r))
            if len(rows) >= count:
                break
    return rows


def fluted(deep, folds, over=1.6):
    def shape(p, a, r):
        d = deep * math.exp(-max(p.z, 0) / over)
        return r * (1 + d * math.cos(a * folds + p.z * .4) + d * .5 * math.cos(a * (folds * 2 - 1) + 1.3))
    return shape


def tree(p, seed, R, low, high, trunk, girth, pads, size, flat, leaf, wide, pairs, twig, per, mat, bark, droop=.15, soft=.45, uneven=.3, deep=.55, step=.5,
         power=2.25, shape=None, roots=None, bloom=None, open_=0.0, rise=.25, stems=1, band=0.0):
    """per: twigs on a square metre of pad. bloom = (surface, share of the twigs, leaf, width, only above this share of the height)."""
    rng, nr = random.Random(seed), np.random.default_rng(seed)
    stem = T.leaning(rng, trunk, max(3, int(trunk / .5)), .10 * trunk)
    clouds = pads_of(rng, R, low, high, pads, size, flat, uneven, deep, seed * .37, open_)
    targets = []
    for c, r in clouds:
        for _ in range(12):
            a, q = rng.uniform(0, 6.283), math.sqrt(rng.random())
            targets.append(c + Vector((math.cos(a) * q * r * .85, math.sin(a) * q * r * .85, -r * flat * rng.uniform(.1, .7))))
    rng.shuffle(targets)
    nodes, parent = T.grow(rng, stem, targets, step, R * 1.3, step * 1.3)
    girths = T.thickness(parent, .011, power, girth)
    extra = roots(rng, nodes, girths, 0) if roots else ()
    ob = T.wood(p, "renew_wood", nodes, parent, girths, 0, 0.0, .75, shape, extra)
    ob.data.materials[0] = slot(bark)
    L = Leaves()
    middle = np.array([0, 0, low - (high - low) * .3])
    for c, r in clouds:
        n = int(per * math.pi * r * r)
        d = unit(nr.normal(0, 1, (n, 3)) + np.array([0, 0, .25]))
        q = nr.uniform(0, 1, n) ** (1 / 2.6)
        off = d * q[:, None] * np.array([r, r, r * flat])
        # ragged edge: a cloud is no ellipsoid
        off *= (1 + .24 * np.array([noise.noise(Vector((float(v[0]), float(v[1]), float(v[2]) + r)) * 1.7) for v in d]))[:, None]
        at = np.array(c) + off
        way = off / np.array([r, r, r * flat * 2.2]) * .8 + nr.normal(0, .42, (n, 3)) + UP * rise
        way = unit(way)
        face = UP * 1.0 + off / r * .55 + nr.normal(0, .28, (n, 3))
        heart = np.array(c) * .75 + middle * .25 - UP * r * flat * .8
        flower = nr.uniform(0, 1, n) < bloom[1] if bloom else np.zeros(n, bool)
        if bloom:
            flower &= (off[:, 2] > -.1 * r * flat) & (at[:, 2] > low + (high - low) * bloom[4])
        keep = ~flower
        sprays(L, nr, mat, at[keep] - way[keep] * twig * .5, way[keep], face[keep], np.broadcast_to(heart, (n, 3))[keep], twig, leaf, wide, pairs, droop, soft)
        if flower.any():
            w = unit(way[flower] + UP * .9)
            sprays(L, nr, bloom[0], at[flower] + UP * twig * .12, w, face[flower], np.broadcast_to(heart, (n, 3))[flower], twig * .55, bloom[2], bloom[3], 5, 0, .35)
    L.finish(p)


def hanging_roots(rng, nodes, girths, level):
    return T.aerial_roots(rng, nodes, girths, level)


# ------------------------------------------------------------ palms
def frond(L, S, nr, top, turn, rise, long, leaf, wide, count, mat, curl=1.3, hang=.45, old=False):
    """One feather leaf: a bent rib with leaflets hanging from both sides."""
    out = np.array([math.cos(turn), math.sin(turn), 0.0])
    side = np.array([-math.sin(turn), math.cos(turn), 0.0])
    steps, p, a, line, ways = 14, np.array(top, float), rise, [], []
    for i in range(steps + 1):
        w = out * math.cos(a) + UP * math.sin(a)
        line.append(p.copy())
        ways.append(w)
        p = p + w * long / steps
        a -= curl / steps * (.5 + 1.1 * i / steps) * (1.0 if a > -1.35 else .1)
    T.limb(S, [Vector(q) for q in line], [.030 * (1 - .85 * i / steps) + .003 for i in range(steps + 1)], 5)
    t = (np.arange(count) + .5) / count * .86 + .14
    k = np.minimum((t * steps).astype(int), steps - 1)
    f = (t * steps - k)[:, None]
    line, ways = np.array(line), np.array(ways)
    foot, w = line[k] * (1 - f) + line[k + 1] * f, unit(ways[k] * (1 - f) + ways[k + 1] * f)
    size = leaf * (.35 + .65 * np.sin(np.pi * np.clip(.12 + t * .80, 0, 1)) ** .7) * nr.uniform(.88, 1.1, count)
    for s in (-1, 1):
        along = side * s * .80 + w * (.45 + .5 * t[:, None]) - UP * (hang + .35 * nr.uniform(0, 1, count)[:, None]) + nr.normal(0, .06, (count, 3))
        face = np.cross(w, np.broadcast_to(side * s, w.shape)) * s
        face = np.where((face[:, 2:3] < 0), -face, face) + side * s * .25
        L.add(mat, foot, along, face, size, wide, face, .2, bend=.05)


def palm(p, seed, tall, girth, fronds, long, leaf, wide, count, lean=.5, bark="trees_palm_bark", mat="mahakaran_leaf_palm", nuts=True, ring=.007, curl=1.35, dead=2):
    rng, nr = random.Random(seed), np.random.default_rng(seed)
    steps = max(10, int(tall * 6))
    way = rng.uniform(0, 6.28)
    line = [Vector((lean * (i / steps) ** 1.8 * math.cos(way), lean * (i / steps) ** 1.8 * math.sin(way), -.3 + (tall + .3) * i / steps)) for i in range(steps + 1)]
    thick = [girth * (1 + 1.0 * math.exp(-max(q.z, 0) / .45) - .22 * i / steps) + ring * (i % 2) for i, q in enumerate(line)]
    S = T.Shell()
    T.limb(S, line, thick, 14)
    S.finish(p, bark, False)
    L, R = Leaves(), T.Shell()
    top = np.array(line[-1])
    for i in range(fronds):
        t = i / (fronds - 1)
        frond(L, R, nr, top + UP * .25 * (1 - t), i * 2.39996 + rng.gauss(0, .1), 1.42 - 1.75 * t + rng.gauss(0, .07), long * (.78 + .3 * math.sin(math.pi * min(1, t + .25))), leaf, wide, count, mat, curl)
    for i in range(dead):
        frond(L, R, nr, top - UP * .1, i * 2.3 + 1, -1.0, long * .7, leaf * .8, wide * .7, count, "mahakaran_leaf_dry", .5, .8)
    R.finish(p, "mahakaran_stalk", False)
    L.finish(p)
    for i in range(13 if nuts else 0):
        a = i * 2.4
        ob = p.lathe([(0, -.13), (.07, -.11), (.105, -.03), (.10, .05), (.05, .12), (0, .135)], "trees_coconut", sides=8)
        ob.data.transform(__import__("mathutils").Matrix.Translation((top[0] + math.cos(a) * .26, top[1] + math.sin(a) * .26, top[2] - .2 - .1 * (i % 4))))


def crown_clump(p, seed, stems, long, leaf, wide, count, mat="mahakaran_leaf_palm", rise=1.25):
    """A palm-like clump that rises from the ground: areca, young date palm."""
    rng, nr = random.Random(seed), np.random.default_rng(seed)
    L, R = Leaves(), T.Shell()
    for i in range(stems):
        a, r = i * 2.39996, .05 + .16 * math.sqrt(i / stems)
        frond(L, R, nr, (math.cos(a) * r, math.sin(a) * r, 0), a + rng.gauss(0, .3), rise - .55 * i / stems + rng.gauss(0, .08), long * rng.uniform(.75, 1.1), leaf, wide, count, mat, 1.15, .1)
    R.finish(p, "mahakaran_stalk", False)
    L.finish(p)


# ------------------------------------------------------------ low plants
def cushion(p, seed, clouds, leaf, wide, pairs, twig, per, mat, bloom=None, rise=.7, droop=.05, soft=.5, stems=True):
    """A shrub out of low clouds: [(x, y, z, r, flat)]. bloom = (surface, share, size, width)."""
    nr = np.random.default_rng(seed)
    L, S = Leaves(), T.Shell()
    for x, y, z, r, flat in clouds:
        n = int(per * math.pi * r * r)
        d = unit(nr.normal(0, 1, (n, 3)) + np.array([0, 0, .35]))
        off = d * (nr.uniform(0, 1, n) ** .33)[:, None] * np.array([r, r, r * flat])
        off *= (1 + .3 * np.array([noise.noise(Vector((float(v[0]), float(v[1]), float(v[2]) + seed)) * 2.1) for v in d]))[:, None]
        at = np.array([x, y, z]) + off
        ok = at[:, 2] > .03
        at, off = at[ok], off[ok]
        n = len(at)
        way = unit(off / r * .8 + nr.normal(0, .4, (n, 3)) + UP * rise)
        face = off / r + UP * .7 + nr.normal(0, .35, (n, 3))
        heart = np.broadcast_to(np.array([x, y, z - r * .5]), (n, 3))
        f = nr.uniform(0, 1, n) < (bloom[1] if bloom else 0)
        sprays(L, nr, mat, at[~f] - way[~f] * twig * .5, way[~f], face[~f], heart[~f], twig, leaf, wide, pairs, droop, soft)
        if f.any():
            sprays(L, nr, bloom[0], at[f], way[f], face[f], heart[f], twig * .7, bloom[2], bloom[3], pairs, droop, .4)
        if stems:
            for i in range(5):
                a = i * 1.26 + seed
                T.limb(S, [Vector((x * .4, y * .4, -.05)), Vector((x * .7 + math.cos(a) * r * .2, y * .7 + math.sin(a) * r * .2, z * .6)), Vector((x + math.cos(a) * r * .5, y + math.sin(a) * r * .5, z + r * flat * .3))], [.018, .012, .005], 5)
    if stems:
        S.finish(p, "renew_bark_neem", False)
    L.finish(p)


def ring_of(n, R, r, z, flat, seed=1):
    g = random.Random(seed)
    return [(math.cos(i * 6.283 / n + .3) * R * g.uniform(.85, 1.15), math.sin(i * 6.283 / n + .3) * R * g.uniform(.85, 1.15), z * g.uniform(.85, 1.2), r * g.uniform(.8, 1.2), flat) for i in range(n)]


def flower_pot(p, petal, seed):
    """A clay pot of winter chrysanthemums, as along the garden walk in the photograph."""
    rl.pot(p, 0, 0, .15, .24)
    nr = np.random.default_rng(seed)
    L = Leaves()
    n = 70
    d = unit(nr.normal(0, 1, (n, 3)) * np.array([1, 1, .5]) + UP * .35)
    at = np.array([0, 0, .38]) + d * .15 * (nr.uniform(.4, 1, n) ** .4)[:, None]
    sprays(L, nr, "mahakaran_leaf_herb", at - d * .05, d + UP * .2, d + UP, np.broadcast_to(np.array([0, 0, .3]), (n, 3)), .10, .055, .5, 2, .1)
    m = 46
    k = np.arange(m)
    z = 1 - (k + .5) / m * .95
    c = np.stack([np.sqrt(1 - z * z) * np.cos(k * 2.39996), np.sqrt(1 - z * z) * np.sin(k * 2.39996), z], 1)
    heads = np.array([0, 0, .40]) + c * np.array([.24, .24, .22]) * nr.uniform(.88, 1.08, (m, 1))
    for i in range(22):                                        # petals of every head, in three storeys
        a, up = i * 2.39996, .15 + .75 * i / 22
        t = unit(np.cross(c, np.array([.3, .2, .9])))
        b = np.cross(c, t)
        way = (t * math.cos(a) + b * math.sin(a)) * (1 - up * .7) + c * up
        L.add(petal, heads, way, c - way * .3, nr.uniform(.030, .042, m), .013, c, .3)
    L.finish(p)


def hedge_leafy(p, L_=2.0, w=.62, h=.72):
    """A clipped hedge of small leaves, tileable along X."""
    nr = np.random.default_rng(5)
    L = Leaves()
    n = 3100
    x = (np.arange(n) + .5) / n * L_ - L_ / 2
    x = nr.permutation(x)
    k = nr.uniform(0, 1, n)
    top = k < .36
    s = np.where(k < .68, 1.0, -1.0)
    y = np.where(top, nr.uniform(-w / 2, w / 2, n), s * (w / 2 + nr.normal(-.02, .025, n)))
    z = np.where(top, h + nr.normal(-.02, .03, n), nr.uniform(.03, h, n))
    at = np.stack([x, y, z], 1)
    face = np.where(top[:, None], np.array([0, 0, 1.0]), np.stack([0 * s, s, .25 + 0 * s], 1))
    way = nr.normal(0, .6, (n, 3)) + UP * .8 + face * .5
    sprays(L, nr, "mahakaran_leaf_hedge", at - face * .05, way, face, at - face, .07, .034, .55, 2, 0, .3)
    m = 420                                                        # the ends, seen where a row stops
    s = np.where(np.arange(m) % 2, 1.0, -1.0)
    at = np.stack([s * (L_ / 2 - .03 + nr.normal(0, .02, m)), nr.uniform(-w / 2, w / 2, m), nr.uniform(.03, h, m)], 1)
    face = np.stack([s, 0 * s, .25 + 0 * s], 1)
    sprays(L, nr, "mahakaran_leaf_hedge", at - face * .05, nr.normal(0, .6, (m, 3)) + UP * .8 + face * .5, face, at - face, .07, .034, .55, 2, 0, .3)
    L.finish(p)
    p.box((-L_ / 2 + .12, -w / 2 + .09, 0), (L_ / 2 - .12, w / 2 - .09, h - .09), "mahakaran_hedge_dark", 0)


def lawn(p, side=1.0, n=520, h=.050, seed=3, dry=.12):
    """A square metre of mown lawn: single blades."""
    nr = np.random.default_rng(seed)
    L = Leaves()
    at = np.stack([nr.uniform(-side / 2, side / 2, n), nr.uniform(-side / 2, side / 2, n), np.full(n, -.004)], 1)
    for low, high, mat in ((0, 1 - dry, "mahakaran_grass"), (1 - dry, 1, "mahakaran_grass_dry")):
        a = at[int(low * n):int(high * n)]
        m = len(a)
        way = UP + nr.normal(0, .42, (m, 3))
        L.add(mat, a, way, nr.normal(0, 1, (m, 3)), nr.uniform(.6, 1.45, m) * h, nr.uniform(.0035, .006, m), np.broadcast_to(UP, (m, 3)), .8, .06)
    L.finish(p)


def fallen(p, mat="mahakaran_leaf_dry", n=60, R=2.6, seed=9):
    """Leaves that lie on the ground under a tree."""
    nr = np.random.default_rng(seed)
    L = Leaves()
    a, r = nr.uniform(0, 6.283, n), R * np.sqrt(nr.uniform(0, 1, n))
    at = np.stack([r * np.cos(a), r * np.sin(a), np.full(n, .006)], 1)
    L.add(mat, at, nr.normal(0, 1, (n, 3)) * np.array([1, 1, .08]), UP + nr.normal(0, .15, (n, 3)), nr.uniform(.05, .10, n), nr.uniform(.025, .045, n), np.broadcast_to(UP, (n, 3)), .5)
    L.finish(p)


TREES = {
    # the great spreading ones
    "tree_rain_a": lambda p: tree(p, 41, 10.2, 6.6, 14.2, 2.7, .60, 76, 2.05, .40, .088, .50, 5, .42, 34, "mahakaran_leaf_rain", "renew_bark_rain", .10, uneven=.34, deep=.5, step=.62, shape=fluted(.10, 5)),
    "tree_rain_b": lambda p: tree(p, 57, 8.4, 5.4, 12.0, 2.3, .48, 62, 1.80, .42, .088, .50, 5, .42, 34, "mahakaran_leaf_rain", "renew_bark_rain", .10, uneven=.42, deep=.55, step=.58, shape=fluted(.10, 5)),
    "tree_fig": lambda p: tree(p, 19, 7.6, 3.9, 12.4, 2.3, .66, 70, 1.80, .55, .115, .56, 5, .40, 38, "mahakaran_leaf_fig", "trees_banyan_bark", .20, uneven=.22, deep=.75, step=.58, shape=fluted(.24, 6, 2.6), roots=hanging_roots),
    # the dense dark ones along the front, foliage nearly to the ground
    "tree_front_a": lambda p: tree(p, 23, 3.9, 2.4, 9.6, 1.7, .19, 58, 1.15, .72, .092, .46, 5, .36, 42, "mahakaran_leaf_dark", "renew_bark_neem", .22, uneven=.36, deep=.95, step=.40),
    "tree_front_b": lambda p: tree(p, 37, 3.2, 2.2, 7.6, 1.5, .15, 40, 1.05, .70, .085, .48, 5, .34, 42, "mahakaran_leaf_dark", "renew_bark_neem", .22, uneven=.42, deep=.95, step=.38, bloom=("mahakaran_petal_yellow", .10, .05, .7, .35)),
    # the tall wall of leaves before the east corner; the second one carries bougainvillea that has climbed into it
    "tree_front_c": lambda p: tree(p, 51, 4.5, 2.6, 13.4, 2.0, .23, 84, 1.25, .72, .092, .46, 5, .38, 42, "mahakaran_leaf_dark", "renew_bark_neem", .22, uneven=.40, deep=.95, step=.44),
    "tree_front_d": lambda p: tree(p, 67, 3.9, 1.9, 10.8, 1.7, .19, 70, 1.15, .74, .080, .46, 5, .36, 42, "mahakaran_leaf_herb", "renew_bark_neem", .24, uneven=.42, deep=.95, step=.42, bloom=("mahakaran_petal_magenta", .17, .055, .75, .12)),
    "tree_neem": lambda p: tree(p, 97, 4.6, 4.0, 12.2, 2.7, .23, 54, 1.35, .60, .080, .30, 7, .40, 36, "mahakaran_leaf_neem", "renew_bark_neem", .32, uneven=.40, deep=.85, step=.45),
    "tree_radha": lambda p: tree(p, 88, 5.0, 4.4, 10.4, 2.5, .24, 50, 1.40, .52, .070, .42, 7, .40, 36, "mahakaran_leaf_fern", "renew_bark_rain", .14, uneven=.38, deep=.7, step=.45, bloom=("mahakaran_petal_yellow", .20, .055, .75, .35)),
    "tree_krishna": lambda p: tree(p, 73, 5.6, 4.4, 8.6, 2.1, .27, 48, 1.45, .36, .066, .36, 8, .44, 34, "mahakaran_leaf_fern", "renew_bark_rain", .12, uneven=.36, deep=.5, step=.46, bloom=("mahakaran_petal_red", .46, .062, .80, .1)),
    "tree_small": lambda p: tree(p, 61, 2.1, 2.0, 5.0, 1.5, .075, 26, .78, .62, .070, .46, 5, .28, 48, "mahakaran_leaf_herb", "renew_bark_neem", .18, uneven=.36, deep=.8, step=.28, bloom=("mahakaran_petal_white", .10, .05, .7, .3)),
    "tree_palm_a": lambda p: palm(p, 5, 10.4, .135, 25, 4.4, .82, .050, 62, 1.1),
    "tree_palm_b": lambda p: palm(p, 9, 7.8, .140, 23, 4.2, .80, .050, 60, .7),
    "tree_palm_c": lambda p: palm(p, 14, 12.8, .125, 24, 4.0, .78, .048, 58, 1.6),
}
GREEN = {
    "green_areca": lambda p: crown_clump(p, 3, 13, 1.9, .42, .034, 34),
    "green_areca_low": lambda p: crown_clump(p, 8, 10, 1.15, .30, .028, 26),
    "green_gold": lambda p: cushion(p, 11, [(0, 0, .16, .62, .42)] + ring_of(5, .62, .42, .14, .45), .036, .52, 2, .10, 260, "mahakaran_leaf_gold", stems=False),
    "green_dark": lambda p: cushion(p, 12, [(0, 0, .55, .55, .85), (.35, .2, .42, .42, .8), (-.32, .25, .46, .42, .9), (.05, -.38, .38, .44, .8)], .062, .48, 4, .22, 110, "mahakaran_leaf_dark"),
    "green_croton": lambda p: cushion(p, 13, [(0, 0, .42, .42, .9), (.28, .1, .34, .32, .85), (-.2, -.24, .36, .34, .9)], .105, .40, 4, .20, 90, "mahakaran_leaf_herb", ("mahakaran_leaf_croton", .55, .105, .40)),
    "green_bougain": lambda p: cushion(p, 14, [(0, 0, 1.0, .85, .95), (.7, .2, .8, .65, .8), (-.65, .3, .9, .62, .85), (.1, -.6, .75, .7, .8), (.2, .3, 1.65, .55, .7)], .055, .58, 5, .34, 90, "mahakaran_leaf_herb", ("mahakaran_petal_magenta", .42, .046, .8), rise=.35, droop=.22),
    "green_hedge": hedge_leafy,
    "green_lawn": lawn,
    "green_fallen": fallen,
    "green_pot_yellow": lambda p: flower_pot(p, "mahakaran_petal_yellow", 1),
    "green_pot_purple": lambda p: flower_pot(p, "mahakaran_petal_purple", 2),
    "green_pot_white": lambda p: flower_pot(p, "mahakaran_petal_white", 3),
    "green_pot_rust": lambda p: flower_pot(p, "mahakaran_petal_rust", 4),
}
