"""Shared by the kit_promenade_* files: the restored Hooghly riverfront at Fairlie Ghat. Runs inside Blender on kit_landmark_lib.Mesh.

SITE FRAME (metres): x runs DOWNSTREAM (south-west) along the quay, y runs INLAND, z is up; z = 0 is the promenade. The river is toward -Y,
as every front of the kits. The pivot is a point of the mapped shoreline, PIVOT_GAME_CM; the frame is turned YAW_GAME degrees in Unreal.

  [M] mapped (KolkataGeo/river_core t25_22, t25_23): the shoreline from game (-243378, 383071) to (-251196, 402987) is straight within 1.6 m
      over 214 m. The ferry stage of Fairlie Ghat is the mapped point (-247415, 390204); the pontoon lies in front of it. The ghat's other
      mapped point (-244895, 381293) is the old jetty north of our quay.
  [M] the big bridge: centre game (-230759, 283452), yaw 14.801 (KolkataGeo/overlays/landmark_masks.json). From here its two towers stand
      24 degrees apart, 1.08 km to the middle: the view of the target picture is the true view from this ghat.
  [P] river level of the game: RiverZ = -640 cm (CityTileWork.h). Tide: kit_riverside.py, from tide-forecast.com for Garden Reach.
  [E] promenade 2.40 m above the game's river level; the mapped ground at the shore is 0.9 to 1.3 m above it, so the site needs a level pad.
"""
import math

from mathutils import Vector

import kit_landmark_lib as lib
from kit_landmark_lib import PI, lerp, make  # noqa: F401

PIVOT_GAME_CM = (-247323, 393321)
YAW_GAME = 111.43               # Unreal yaw of the site frame; Blender yaw is the negative
RIVER_GAME_CM = -640
LEVELS = dict(high=-0.60, game=-2.40, low=-5.80)          # water below the promenade: spring high, the game's river, spring low
DECK_GAME_CM = RIVER_GAME_CM + 240

RISE, GO = 0.15, 0.40           # [E] broad steps; the project's authoring rule is 0.15 x 0.35
FIRST, LANDING, STEPS = 17, 1.60, 40     # 17 risers to the boat landing at -2.55, 23 more to -6.00
WIDE = 6.0                      # module along the quay
DEPTH = 10.0                    # width of the promenade
BASTION = 8.0

WHITE = "prom_white"
STEP = ("prom_step_a", "prom_step_b", "prom_step_c")
STEP_LOW, STEP_DAMP, STEP_TIDE = "prom_step_low", "prom_step_damp", "prom_step_tide"
ASHLAR = ("prom_ashlar_a", "prom_ashlar_b", "prom_ashlar_c")
ASHLAR_DAMP, ASHLAR_TIDE = "prom_ashlar_damp", "prom_ashlar_tide"
PAVER = ("prom_paver_a", "prom_paver_b", "prom_paver_c")
PAVER_RED, JOINT = "prom_paver_red", "prom_joint"
IRON, TEAK, SOIL = "renew_iron_paint", "renew_teak_oiled", "renew_soil"
HERB, BOUGAIN, HEDGE = "renew_leaf_herb", "renew_leaf_bougain", "leaf_dark"

COLLIDE = {}                    # piece -> simple shapes: ("box", low, high) or ("ramp", (x0, x1), (y, z) at the top, (y, z) at the foot)
UP = Vector((0, 0, 1))


def solid(name, *shapes):
    COLLIDE[name] = shapes
    return name


def tread(y):
    """Height of the ghat's surface at y (metres, river side negative)."""
    d = -y
    if d <= FIRST * GO:
        return -RISE * math.floor(d / GO + 1)
    if d <= FIRST * GO + LANDING:
        return -RISE * FIRST if d < FIRST * GO + LANDING - 1e-6 else -RISE * (FIRST + 1)
    return -RISE * min(STEPS, FIRST + math.floor((d - FIRST * GO - LANDING) / GO + 1))


def by_tide(z, rng, dry, low, damp, tide):
    """Which stone lies at height z: clean above the tide, a little darker where the river stood last week, green-brown below."""
    z += rng.uniform(-.13, .13)
    return rng.choice(dry) if z > -1.35 else low if z > -2.0 else damp if z > -2.75 else tide


def chain(*runs):
    return [p for r in runs for p in r]


def ring(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * PI * i / n), cy + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]


def panel(b, x0, x1, z0, z1, y, mat, sink=.018, edge=.03):
    """A sunk panel on a face that looks to -Y: a frame of four sloping strips and the field behind it."""
    a, c = (x0 + edge, x1 - edge), (z0 + edge, z1 - edge)
    o = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    i = [(a[0], y + sink, c[0]), (a[1], y + sink, c[0]), (a[1], y + sink, c[1]), (a[0], y + sink, c[1])]
    for k in range(4):
        n = (k + 1) % 4
        b.poly([o[k], o[n], i[n], i[k]], mat, (0, 2))
    b.poly(i, mat, (0, 2))


# ------------------------------------------------------------------ leaves on a Mesh, with normals of their own
CELL = {"a": (0.0, 0.5), "b": (0.5, 0.5), "c": (0.0, 0.0), "d": (0.5, 0.0)}


def soft(b, first, centre, k=.75, face=None):
    """Remembers rounded normals for the vertices from index first on: leaves are lit as one mass, not card by card."""
    store = b.__dict__.setdefault("soft", {})
    c = b.stack[-1] @ Vector(centre)
    for i in range(first, len(b.v)):
        n = Vector(b.v[i]) - c
        store[i] = tuple((n.normalized() * k + (face or UP) * (1 - k)).normalized())


def card(b, foot, along, face, size, cell, mat, wide=1.0, bend=.16, span=.5):
    """One twig of leaves, folded along its rib and bent at the tip."""
    foot, along = Vector(foot), Vector(along).normalized()
    face = Vector(face)
    face = face - along * face.dot(along)
    face = face.normalized() if face.length > 1e-3 else Vector((along.y, -along.x, .01)).normalized()
    across = face.cross(along).normalized()
    u0, v0 = CELL[cell]
    pts, uv = [], []
    for j, t in enumerate((0, .55, 1)):
        for s in (-.5, 0, .5):
            pts.append(tuple(foot + along * (size * t) + across * (size * wide * s) - face * (size * bend * (t * t * .7 + abs(s) * .8))))
            uv.append((u0 + .004 + (s + .5) * (span - .008), v0 + .004 + t * (.5 - .008)))
    faces = []
    for j in range(2):
        for i in range(2):
            k = j * 3 + i
            faces.append((k, k + 1, k + 4, k + 3))
    b.add(pts, faces, mat, [[uv[i] for i in f] for f in faces])


def bush(b, c, r, n, mat=HERB, size=.30, cells="abcd", flat=.85, heart=True):
    """A rounded shrub at c = (x, y, z of its foot), radii r = (x, y, height)."""
    x, y, z = c
    rx, ry, h = r
    if heart:                                      # an opaque dark core, so that a thin shrub does not show the sky
        with b.at(x, y, z, 0, (rx * .74, ry * .74, h * .80)):
            n0 = len(b.v)
            b.lathe([(.55, .02), (.92, .22), (1.0, .48), (.80, .78), (.42, .95), (.001, 1.0)], "prom_leaf_core", 9)
            soft(b, n0, (0, 0, .3))
    if b.far:
        return
    n0 = len(b.v)
    for i in range(n):
        q = (i + .5) / n
        a, t = i * 2.39996 + b.rng.uniform(-.2, .2), math.asin(min(1, .04 + .96 * q))
        d = Vector((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t)))
        s = size * b.rng.uniform(.8, 1.2)
        p = Vector((x + d.x * rx * .80, y + d.y * ry * .80, z + .05 + d.z * h * .74))
        grow = (d + Vector((b.rng.uniform(-.5, .5), b.rng.uniform(-.5, .5), b.rng.uniform(.2, .9))))
        card(b, p - grow.normalized() * s * .35, grow, d + Vector((0, 0, .25)), s, b.rng.choice(cells), mat, flat)
    soft(b, n0, (x, y, z + h * .15))


def hedge(b, x0, x1, y0, y1, h, z=0.0, mat=HERB, size=.17, thick=46):
    """A clipped hedge: a dark core with leaves standing a few centimetres out of flat, softly rounded sides. thick: cards a square metre."""
    e = .05
    n0 = len(b.v)
    b.box((x0 + e, y0 + e, z), (x1 - e, y1 - e, z + h - e), "prom_leaf_core", .04, ("-z",))
    if b.far:
        return
    sides = [((x1 - x0), h, lambda u, v: (lerp(x0, x1, u), y0, z + v * h), (0, -1, 0)), ((x1 - x0), h, lambda u, v: (lerp(x0, x1, u), y1, z + v * h), (0, 1, 0)),
             ((y1 - y0), h, lambda u, v: (x0, lerp(y0, y1, u), z + v * h), (-1, 0, 0)), ((y1 - y0), h, lambda u, v: (x1, lerp(y0, y1, u), z + v * h), (1, 0, 0)),
             ((x1 - x0), (y1 - y0), lambda u, v: (lerp(x0, x1, u), lerp(y0, y1, v), z + h), (0, 0, 1))]
    for w, d, at, out in sides:
        o = Vector(out)
        for i in range(max(1, round(w * d * thick))):
            u, v = (i * .754877) % 1, (i * .569840) % 1
            p = Vector(at(u, v)) - o * .10
            way = o * .45 + Vector((b.rng.uniform(-1, 1), b.rng.uniform(-1, 1), b.rng.uniform(-.2, 1)))
            way = way - o * min(0, way.dot(o))
            card(b, p, way, o + Vector((0, 0, .35)), size * b.rng.uniform(.75, 1.2), b.rng.choice("abcd"), mat, 1.0)
    soft(b, n0, ((x0 + x1) / 2, (y0 + y1) / 2, z - .4), .55)


def blade(b, x, y, z, h, mat, w=.0035):
    """A bent blade of grass with both its sides."""
    a = b.rng.uniform(0, 6.283)
    c, s, lean = math.cos(a), math.sin(a), b.rng.uniform(.1, .7) * h
    dx, dy = -s * lean, c * lean
    pts = [(x - c * w, y - s * w, z), (x + c * w, y + s * w, z), (x + c * w * .8 + dx * .35, y + s * w * .8 + dy * .35, z + h * .62),
           (x - c * w * .8 + dx * .35, y - s * w * .8 + dy * .35, z + h * .62), (x + dx, y + dy, z + h)]
    uv = [(0, 0), (.01, 0), (.01, h * .6), (0, h * .6), (.005, h)]
    for faces in ([(0, 1, 2, 3), (3, 2, 4)], [(3, 2, 1, 0), (4, 2, 3)]):
        b.add(pts, faces, mat, [[uv[i] for i in f] for f in faces])


def finish(m, name, sharp=38):
    """Mesh.object plus the stored leaf normals."""
    ob = m.object(name, sharp)
    store = getattr(m, "soft", None)
    if store:
        me = ob.data
        normals = [tuple(c.vector) for c in me.corner_normals]
        for li, loop in enumerate(me.loops):
            n = store.get(loop.vertex_index)
            if n:
                normals[li] = n
        me.normals_split_custom_set(normals)
    return ob
