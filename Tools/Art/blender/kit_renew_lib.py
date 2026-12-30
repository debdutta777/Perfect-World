"""Shared by the kit_renew* modules: takes a worn piece of an older family and builds it as good as new, and grows small plants.

RESTORED PIECES. adopt("kit.northfacade.balcony_cast_iron", "kit.renewhouse.balcony_cast_iron") registers a new piece that runs the old
builder with every kind of damage switched off (knocked edges, wandering lines, moss, soot) and then hands its slots to the renew_*
surfaces. Size, pivot and opening stay those of the old piece, so the city can swap one for the other without moving anything.

COLOUR PER BUILDING. A piece is built once. Three slots carry the colour the building chooses; the game replaces the material of that slot:
  renew_shutter_green   joinery          renew_stucco_trim   mouldings          renew_iron_paint   railings
Data/Content/city_style/city_style.kolkata_renewed.json.draft says which surface goes there."""
import contextlib
import math
import sys

from mathutils import Vector

import pwkit
from pwkit import piece, slot

_mine = dict(pwkit.PIECES)
import kit_facade  # noqa: E402,F401
import kit_northfacade  # noqa: E402,F401
import kit_openings  # noqa: E402,F401
import kit_northfacade_lib as nf  # noqa: E402
import kit_trees as trees  # noqa: E402
SOURCE = dict(pwkit.PIECES)
pwkit.PIECES.clear()                                          # the old pieces belong to their own families
pwkit.PIECES.update(_mine)

SHUTTER, TRIM, IRON = "renew_shutter_green", "renew_stucco_trim", "renew_iron_paint"
SLOTS = {
    # plaster
    "northfacade_stucco": TRIM, "northfacade_stucco_mossy": TRIM, "northfacade_stucco_grey": TRIM, "northfacade_render": TRIM, "trim_light": TRIM,
    "northfacade_dado": "renew_lime_foot", "plinth": "renew_lime_foot", "wall_cream": "renew_lime_cream", "concrete_stained": "renew_lime_concrete",
    "concrete": "renew_lime_concrete", "northfacade_brick_unit": "renew_brick_edge", "northfacade_mortar": TRIM,
    # joinery
    "paint_shutter": SHUTTER, "paint_frame": SHUTTER, "northfacade_paint_brown": SHUTTER, "northfacade_paint_blue": SHUTTER, "paint_weathered": SHUTTER,
    "wood_grey": "renew_teak_oiled", "wood_dark": "renew_teak_oiled", "teak": "renew_teak_oiled", "northfacade_bamboo": "renew_bamboo",
    # metal
    "iron_dark": IRON, "northfacade_iron_enamel": IRON, "northfacade_iron_rust": IRON, "sheet_rusted": "renew_zinc", "facade_galvanised": "renew_zinc",
    "brass": "renew_brass_hand", "steel_worn_green": "renew_iron_park", "steel_worn_grey": "renew_iron_worn", "steel_cream": "renew_iron_white",
    # glass, floors
    "glass_window": "renew_glass_old", "northfacade_glass_red": "renew_fanlight_red", "northfacade_glass_amber": "renew_fanlight_amber",
    "northfacade_glass_green": "renew_fanlight_leaf", "northfacade_glass_blue": "renew_fanlight_cobalt", "floor_oxide": "renew_oxide_floor",
    "terracotta": "renew_terracotta", "lamp_warm": "renew_lamp_warm",
}


@contextlib.contextmanager
def sound():
    """While this is open, the older builders make no damage."""
    still = {"knock": lambda p, ob, *a, **k: ob, "moss_top": lambda ob, *a, **k: ob, "cut": lambda p, ob, *a, **k: ob,
             "trim": lambda *a, **k: None, "paint": lambda *a, **k: None}
    straight = nf.sweep

    def sweep(*a, **k):
        k["wear"] = 0.0
        return straight(*a, **k)
    kept = []
    for name, mod in list(sys.modules.items()):
        if not name.startswith("kit_northfacade"):
            continue
        for word, fn in {**still, "sweep": sweep}.items():
            if callable(getattr(mod, word, None)):
                kept.append((mod, word, getattr(mod, word)))
                setattr(mod, word, fn)
    try:
        yield
    finally:
        for mod, word, fn in kept:
            setattr(mod, word, fn)


def hand_over(p, slots=None):
    """Swaps the old slots for ours. slots: extra rows for one piece."""
    table = {**SLOTS, **(slots or {})}
    for ob in p.objects:
        for i, m in enumerate(ob.data.materials):
            if m.name in table:
                ob.data.materials[i] = slot(table[m.name])


def restore(p, source, slots=None):
    with sound():
        SOURCE[source][0](p)
    hand_over(p, slots)


def adopt(source, new, slots=None, extra=None, **info):
    facts = {**SOURCE[source][1], "restores": source, **info}

    @piece(new, **facts)
    def _(p):
        restore(p, source, slots)
        if extra:
            extra(p)


# ------------------------------------------------------------ plants from leaf cards
def leaves(p, rows, mat, soft=0.35):
    """rows: (foot, along, size, cell, face). Cards with a fold, as on the trees; the normals lean outwards from the plant."""
    shell = trees.Shell()
    mid = sum((Vector(r[0]) for r in rows), Vector()) / max(1, len(rows)) - Vector((0, 0, 0.1))
    for foot, along, size, cell, face in rows:
        trees.card(shell, p.rng, Vector(foot), Vector(along), Vector(face), size, cell, mid, soft, bend=0.12)
    return shell.finish(p, mat, True)


def tuft(p, x, y, z, r, h, n, mat="renew_leaf_herb", size=0.26, cells="abc", lean=0.8):
    """An upright pot plant: n twigs from one foot, leaning outwards."""
    rows = []
    for i in range(n):
        a, q = i * 2.4 + p.rng.uniform(-0.3, 0.3), math.sqrt((i + 0.5) / n)
        out = Vector((math.cos(a), math.sin(a), 0))
        s = size * p.rng.uniform(0.8, 1.2)
        foot = Vector((x, y, z)) + out * r * q * 0.7 + Vector((0, 0, max(0.0, h - s) * (1 - q) * p.rng.uniform(0.5, 1.0)))
        rows.append((foot, out * lean * q + Vector((0, 0, 1)), s, p.rng.choice(cells), out + Vector((0, 0, 0.3))))
    return leaves(p, rows, mat)


def trailing(p, line, drop, n, mat="renew_leaf_herb", size=0.26, out=(0, -1, 0), cells="abc", spread=0.06):
    """A curtain of twigs from the line (a, b) down to `drop` below it, longest in the middle."""
    a, b, o = Vector(line[0]), Vector(line[1]), Vector(out)
    side = (b - a).normalized()
    rows = []
    for i in range(n):
        t = (i + p.rng.random()) / n
        long = drop * (0.35 + 0.65 * math.sin(math.pi * min(1.0, max(0.0, t))) ** 0.7) * p.rng.uniform(0.75, 1.1)
        k, z = max(1, round(long / (size * 0.45))), 0.0
        for j in range(k):
            q = j / k
            foot = a.lerp(b, t) + side * p.rng.uniform(-0.05, 0.05) + o * (spread * (0.5 + p.rng.random()) * (1 - 0.4 * q)) - Vector((0, 0, long * q))
            rows.append((foot, Vector((0, 0, -1)) + side * p.rng.uniform(-0.5, 0.5) + o * p.rng.uniform(0.05, 0.45 * (1 - q) + 0.1), size * p.rng.uniform(0.8, 1.15), p.rng.choice(cells), o + side * p.rng.uniform(-0.5, 0.5)))
    return leaves(p, rows, mat)


def pot(p, x, y, r, h, mat="renew_terracotta", z=0.0):
    """A thrown clay pot with a rolled rim, filled with soil."""
    p.lathe([(0.0, 0.0), (r * 0.62, 0.0), (r * 0.66, 0.008), (r * 0.90, h * 0.84), (r * 0.99, h * 0.86), (r, h * 0.90), (r, h * 0.98), (r * 0.96, h), (r * 0.86, h), (r * 0.84, h * 0.9), (0.0, h * 0.9)],
            mat, sides=28, origin=(x, y, z))
    p.lathe([(0.0, h * 0.915), (r * 0.845, h * 0.905)], "renew_soil", sides=20, origin=(x, y, z))
