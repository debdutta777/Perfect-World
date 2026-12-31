"""Street trees of the renewed city: rain tree, krishnachura without flowers, radhachura, neem and debdaru, with leaves of true size.

    blender -b --factory-startup --python build_kit.py -- --modules kit_renewtrees --out D:\\PWWork\\artlab\\fbx\\renewtrees

The growing, the wood and the cards are kit_trees.py. New here: cards of 0.6 m instead of 1 m, three times as many, painted by
textures/pack_renew_leaves.py with leaflets of 1 to 7 cm; a lime-white band on the trunk; two species that suit footpaths.
Outlines, trunk place and the names of the levels (_l0 near, _l1 street, _l2 behind) are those of kit.trees, so
kit.renewtrees.rain_tree replaces kit.trees.rain_tree one for one. Foot at z = 0, 30 cm of trunk below it.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

import pwkit
from pwkit import piece, slot

_before = dict(pwkit.PIECES)
import kit_trees as T  # noqa: E402
pwkit.PIECES.clear()                     # its pieces belong to its own family
pwkit.PIECES.update(_before)

LEVELS = ("_l0", "_l1", "_l2")


def dress(part, leaf, bark, band=1.0):
    """Gives the finished shells our surfaces; the trunk between the ground and `band` metres is limewashed."""
    for ob in part.objects:
        name = ob.data.materials[0].name
        if name.endswith("_leaf"):
            ob.data.materials[0] = slot("renew_leaf_" + leaf)
            continue
        ob.data.materials[0] = slot("renew_bark_" + bark)
        if not band:
            continue
        ob.data.materials.append(slot("renew_bark_lime"))
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        near = [f for f in bm.faces if min(v.co.z for v in f.verts) < band and max(math.hypot(v.co.x, v.co.y) for v in f.verts) < 1.6]
        geom = list({x for f in near for x in (f, *f.edges, *f.verts)})
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, band), plane_no=(0, 0, 1))
        for f in bm.faces:
            c = f.calc_center_median()
            if c.z < band and math.hypot(c.x, c.y) < 1.6:
                f.material_index = 1
        bm.to_mesh(ob.data)
        bm.free()


def broad(part, name, leaf, bark, **how):
    level = int(part.name[-1])
    T.spreading(part, level, name, **how)
    dress(part, leaf, bark)


def three(ident, size):
    def wrap(fn):
        for end in LEVELS:
            piece(f"kit.renewtrees.{ident}{end}", size=size, pivot="floor, trunk")(fn)
        return fn
    return wrap


@three("rain_tree", (18.0, 18.0, 12.5))
def rain_tree(p):
    """Samanea saman. Same skeleton as kit.trees.rain_tree: only the leaves are finer."""
    broad(p, "rain", "rain", "rain", seed=41, trunk=2.6, girth=0.52, radius=8.6, low=6.0, high=12.0, thick=2.1, uneven=0.32, counts=(7600, 3600, 1500),
          sizes=(0.66, 0.92, 1.35), cells=("abc", "abc", "ccd"), soft=0.60, lift=0.9, power=2.2, step=0.6)


@three("krishnachura", (10.5, 10.5, 8.6))
def krishnachura(p):
    """Delonix regia out of flower, as from August to March. The flowering crown stays kit.trees.krishnachura, April to June."""
    broad(p, "krishna", "krishna", "rain", seed=73, trunk=2.2, girth=0.24, radius=5.0, low=4.6, high=8.2, thick=1.5, uneven=0.36, counts=(3300, 1500, 640),
          sizes=(0.62, 0.86, 1.25), cells=("abc", "abc", "ccd"), soft=0.55, lift=1.1, power=2.3, step=0.42, droop=0.15, hidden=(0.0, 0.03, 0.07))


@three("radhachura", (9.4, 9.4, 9.6))
def radhachura(p):
    """Peltophorum pterocarpum: a rounder, denser crown than its red cousin, some yellow spikes."""
    broad(p, "radha", "radha", "rain", seed=88, trunk=2.7, girth=0.22, radius=4.4, low=4.4, high=9.2, thick=2.2, uneven=0.34, counts=(3800, 1700, 700),
          sizes=(0.62, 0.86, 1.25), cells=("abcc", "abc", "ccd"), soft=0.60, lift=0.9, power=2.3, step=0.42, hidden=(0.0, 0.03, 0.07))


@three("neem", (8.4, 8.4, 10.0))
def neem(p):
    """Azadirachta indica: an oval, airy crown; the tree beside every tea stall."""
    broad(p, "neem", "neem", "neem", seed=97, trunk=2.8, girth=0.21, radius=3.9, low=4.0, high=9.6, thick=2.8, uneven=0.40, counts=(4300, 1900, 760),
          sizes=(0.60, 0.84, 1.2), cells=("abc", "abc", "ccd"), soft=0.58, lift=0.6, power=2.3, step=0.40, droop=0.25, hidden=(0.0, 0.03, 0.07))


@three("debdaru", (2.9, 2.9, 11.6))
def debdaru(p):
    """Monoon longifolium, the tall narrow one: a straight stem, short branches that slope down, a curtain of hanging leaves."""
    level = int(p.name[-1])
    rng = random.Random(61)
    tall = 11.2
    nodes, parent = [Vector((0.05 * math.sin(i * 0.4), 0.04 * math.cos(i * 0.5) - 0.04, -0.3 + (tall + 0.3) * i / 28)) for i in range(29)], [i - 1 for i in range(29)]
    girths = [0.115 * (1 - 0.88 * i / 28) + 0.006 for i in range(29)]

    def wide(z):                                              # half width of the crown at a height
        t = max(0.0, min(1.0, (z - 1.9) / (tall - 1.9)))
        return 1.22 * (math.sin(math.pi * min(1.0, 0.16 + t * 0.55)) ** 0.8) * (1 - t ** 5) + 0.10
    for i in range(6, 28):
        for k in range(5):
            a, z = i * 2.4 + k * 1.2566 + rng.gauss(0, 0.2), nodes[i].z
            long = wide(z) * rng.uniform(0.7, 0.95)
            last = i
            for s in (0.5, 1.0):
                nodes.append(nodes[i] + Vector((math.cos(a) * long * s, math.sin(a) * long * s, -0.30 * long * s * s - 0.02)))
                parent.append(last)
                girths.append(0.016 * (1.4 - s))
                last = len(nodes) - 1
    T.wood(p, "renew_wood", nodes, parent, girths, level, (0.0, 0.012, 0.03)[level], flare=0.5)

    def spot():
        z, a = 1.9 + (tall + 0.2 - 1.9) * rng.random(), rng.uniform(0, 2 * math.pi)
        r = wide(z) * (1 + 0.16 * noise.noise(Vector((math.cos(a), math.sin(a), z * 0.9)))) * math.sqrt(rng.uniform(0.30, 1.0))
        return Vector((math.cos(a) * r, math.sin(a) * r, z))
    size = (0.66, 0.90, 1.20)[level]
    spots = T.scatter(rng, (1500, 700, 330)[level], spot, size * 0.17)
    shell, centre = T.Shell(), Vector((0, 0, 0))
    for q in spots:                                           # the card's stalk points up and out: its leaves hang along it
        out = Vector((q.x, q.y, 0)).normalized()
        along = Vector((0, 0, 1)) + out * rng.uniform(0.0, 0.45) + Vector((rng.gauss(0, 0.12), rng.gauss(0, 0.12), 0))
        big = size * rng.uniform(0.85, 1.15)
        T.card(shell, rng, q - along.normalized() * big * 0.5, along, out + Vector((rng.gauss(0, 0.4), rng.gauss(0, 0.4), 0.25)), big,
               rng.choice(("abc", "abc", "ccd")[level]), Vector((0, 0, q.z - 1.0)), 0.55, bend=0.10)
    shell.finish(p, "renew_leaf", True)
    dress(p, "debdaru", "debdaru")
