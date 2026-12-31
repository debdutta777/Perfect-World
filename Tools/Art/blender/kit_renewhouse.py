"""Restored house fronts of north and central Kolkata, twenty years on: the old pieces as good as new, four railing patterns, plants.

    blender -b --factory-startup --python build_kit.py -- --modules kit_renewhouse --out D:\\PWWork\\artlab\\fbx\\renewhouse

Every piece that has a counterpart keeps its size, pivot and opening, so the city swaps the name and nothing moves. How the colour of a
building reaches a piece is told in kit_renew_lib.py. Pieces marked "wall opening" need a hole in the wall; the others stand on a solid one."""
import math

from mathutils import Matrix

import kit_northfacade_b as nb
import kit_northfacade_d as nd
import kit_renew_lib as rl
from kit_renew_lib import IRON, SHUTTER, TRIM, adopt, nf, pot, trailing, tuft
from pwkit import piece

OLD, NEW = "kit.northfacade.", "kit.renewhouse."

# ------------------------------------------------------------ the same pieces, sound
for _name in ("window_louvred_tall", "window_louvred_tall_closed", "window_louvred_tall_open", "window_louvred_tall_plain", "window_half_louvre_fan",
              "window_grilled_ground", "window_stair_small", "window_paired_arched", "window_modern_sliding", "balcony_masonry",
              "balcony_enclosed_louvred", "arcade_column", "arcade_pier", "arcade_arch_240", "arcade_arch_240_plain", "rowak_200", "rowak_end_left",
              "rowak_end_right", "rowak_steps", "quoin_90_060", "cornice_dentil_200", "cornice_bracketed_200", "cornice_chajja_200",
              "cornice_dentil_corner_90", "cornice_bracketed_corner_90", "cornice_chajja_corner_90", "parapet_balustrade_200", "parapet_pierced_200",
              "parapet_balustrade_corner_90", "scaffold_bay_240", "collapsible_gate_open"):
    adopt(OLD + _name, NEW + _name)
adopt(OLD + "balcony_plain_slab", NEW + "balcony_plain_slab", {"steel_worn_green": IRON})
for _src, _new in (("kit.facade.window_barred", "window_barred"), ("kit.door.balcony_louvred", "door_louvred"), ("kit.facade.house_door_double", "house_door_double"),
                   ("kit.facade.house_door_single", "house_door_single"), ("kit.facade.cornice_200", "cornice_200"), ("kit.facade.floor_band_200", "floor_band_200"),
                   ("kit.facade.coping_200", "coping_200"), ("kit.facade.plinth_200", "plinth_200"), ("kit.facade.roof_stair_room", "roof_stair_room")):
    adopt(_src, NEW + _new)
for _new in ("shutter_closed_a", "shutter_closed_b"):         # rolling shutters: enamelled in the building's joinery colour
    adopt("kit.facade." + _new, NEW + _new, {"facade_steel_blue": SHUTTER, "facade_steel_red": SHUTTER, "steel_green": SHUTTER, "steel_grey": "renew_zinc"})
for _new in ("drain_pipe_300", "drain_pipe_foot"):            # cast-iron pipes painted like the mouldings, and so nearly unseen
    adopt("kit.facade." + _new, NEW + _new, {"steel_grey": TRIM, "iron_dark": TRIM, "plastic_black": IRON})


# ------------------------------------------------------------ railings: three new castings beside the lyre
Z0, Z1 = 0.050, 0.905


def rings(p, mat=IRON, w=0.206):
    """Two uprights, a small ring between them above and below, a long loop in the middle."""
    for x in (-w / 4, w / 4):
        nf.bar(p, (x, 0, Z0), (x, 0, Z1), 0.012, 0.012, mat)
        p.lathe([(0.0, -0.016), (0.013, -0.012), (0.013, 0.012), (0.0, 0.016)], mat, sides=10, origin=(x, 0, 0.475))
    r = w / 4 - 0.007
    for z in (Z0 + r + 0.012, Z1 - r - 0.012):
        for x in (0.0, w / 2 - 0.0005):
            nf.ribbon(p, nf.circle(x, z, r, 16), 0.008, 0.010, mat, closed=True)
    long = [(r * math.cos(a), 0.475 + 0.235 * math.sin(a)) for a in [math.tau * i / 28 for i in range(28)]]
    nf.ribbon(p, long, 0.008, 0.010, mat, closed=True)


def lattice(p, mat=IRON, w=0.206):
    """Crossed flat bars, a rosette on every crossing: cut-paper geometry."""
    n = 4
    step = (Z1 - Z0) / n
    for i in range(n):
        a, b = Z0 + step * i, Z0 + step * (i + 1)
        nf.bar(p, (-w / 2, -0.003, a), (w / 2, -0.003, b), 0.011, 0.007, mat)
        nf.bar(p, (w / 2, 0.004, a), (-w / 2, 0.004, b), 0.011, 0.007, mat)
        for x, z in [(0.0, (a + b) / 2)] + ([(w / 2, a)] if i else []):
            p.cylinder((x, -0.014, z), (x, 0.014, z), 0.019, mat, sides=8, bevel=0.004)


def sunburst(p, mat=IRON, w=0.206):
    """A half sun under the hand rail on slim bars."""
    r = w / 2 - 0.004
    zc = Z1 - r - 0.004
    nf.ribbon(p, nf.arc(0, zc, r, 0, 180, 18), 0.010, 0.012, mat)
    nf.ribbon(p, nf.arc(0, zc, 0.034, 0, 180, 10), 0.010, 0.012, mat)
    for a in (30, 60, 90, 120, 150):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        nf.bar(p, (0.034 * c, 0, zc + 0.034 * s), (r * c, 0, zc + r * s), 0.007, 0.008, mat)
    nf.bar(p, (-w / 2, 0, zc), (w / 2, 0, zc), 0.010, 0.014, mat)
    nf.bar(p, (-w / 2, 0, 0.20), (w / 2, 0, 0.20), 0.008, 0.010, mat)
    for x in (-w / 3, 0.0, w / 3):
        nf.bar(p, (x, 0, Z0), (x, 0, zc), 0.011, 0.011, mat)
        p.lathe([(0.0, -0.020), (0.014, -0.012), (0.009, 0.0), (0.014, 0.012), (0.0, 0.020)], mat, sides=10, origin=(x, 0, 0.44))


RAILS = {"lyre": None, "rings": rings, "lattice": lattice, "sunburst": sunburst}


def railed(source, new, make, **info):
    @piece(NEW + new, **{**rl.SOURCE[source][1], "restores": source, **info})
    def _(p):
        old = nb.casting
        if make:
            nb.casting = make
        try:
            rl.restore(p, source)
        finally:
            nb.casting = old


for _rail, _make in RAILS.items():
    railed(OLD + "balcony_cast_iron", "balcony_" + _rail, _make, rail=_rail)
for _side in ("left", "mid", "right"):                        # two patterns for the long shared verandas: they are the heavy pieces
    for _rail in ("lyre", "rings"):
        railed(f"{OLD}veranda_{_side}_240", f"veranda_{_rail}_{_side}_240", RAILS[_rail], rail=_rail)


# ------------------------------------------------------------ walls, freshly limewashed
def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


H = nd.WALL_H
for _name, (_sill, _make) in nd.BAYS.items():
    @piece(NEW + "wall_bay_240_" + _name, restores=f"{OLD}wall_bay_240_{_name}", tile_x=240, tile_z=335, sill_cm=None if _sill is None else round(_sill * 100))
    def _(p, name=_name, sill=_sill, make=_make):
        holes = make(sill)
        if name == "tall":                                    # the hole reaches the floor: a notch
            q = holes[0]
            p.extrude([(-1.2, 0), (q[0][0], 0), (q[0][0], q[1][1]), (q[2][0], q[1][1]), (q[2][0], 0), (1.2, 0), (1.2, H), (-1.2, H)], 0.30, "renew_lime_cream", bevel=0.0)
        else:
            p.extrude(rect(-1.2, 1.2, 0, H), 0.30, "renew_lime_cream", bevel=0.0, holes=holes)


@piece(NEW + "wall_bay_240_ground", restores=OLD + "wall_bay_240_ground", tile_x=240, tile_z=335)
def _(p):
    """The street wall with its foot in oxide red, the colour that hides the monsoon splash, and one ruled line above it."""
    p.extrude(rect(-1.2, 1.2, 0, H), 0.30, "renew_lime_cream", bevel=0.0)
    p.box((-1.2, -0.012, 0.0), (1.2, 0.01, 0.86), "renew_lime_foot", bevel=0.0)
    nf.sweep(p, [(-1.2, 0), (1.2, 0)], [(-0.01, 0.86), (0.012, 0.86), (0.022, 0.868), (0.022, 0.892), (0.010, 0.905), (-0.01, 0.905)], TRIM)


# ------------------------------------------------------------ the wide street arcade, 4.2 m bays
def oval(a, b, n=44):
    return [(-a * math.cos(math.pi * i / n), b * math.sin(math.pi * i / n)) for i in range(n + 1)]


@piece(NEW + "arcade_arch_420", bay_cm=420, tile_x=420, note="stands on arcade_column or arcade_pier (springing at 235); 46 thick, 135 high as arcade_arch_240")
def _(p):
    """A basket arch over a 4.2 m bay with a moulded ring on both faces, a keystone and a string course."""
    a, r, rise, h, thick = 2.10, 1.855, 1.03, 1.35, 0.46
    ring = oval(r, rise)
    p.extrude([(-a, 0), *ring, (a, 0), (a, h), (-a, h)], thick, TRIM, bevel=0.0)
    p.objects[-1].data.materials[0] = rl.slot("renew_lime_cream")
    for at, side in ((0.0, 1), (thick, -1)):
        prof = [(0.0, -0.02), (-0.006, 0.012), (0.004, 0.036), (0.060, 0.036), (0.072, 0.050), (0.140, 0.056), (0.165, 0.034), (0.165, -0.02)]
        nf.sweep(p, ring, [(o, d * side) for o, d in prof], TRIM, plane="xz", side=-1, at=at, fade=False)
    p.extrude([(-0.09, rise - 0.03), (0.09, rise - 0.03), (0.135, rise + 0.205), (-0.135, rise + 0.205)], thick + 0.18, TRIM, at=-0.09, bevel=0.010)
    for s in (-1, 1):                                         # a rosette in each spandrel
        p.lathe([(0.0, -0.02), (0.165, -0.02), (0.170, 0.010), (0.148, 0.028), (0.126, 0.014), (0.100, 0.014), (0.070, 0.030), (0.0, 0.042)], TRIM, sides=36)
        p.objects[-1].data.transform(Matrix.Translation((s * (a - 0.27), 0.0, 0.96)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    nf.sweep(p, [(-a, 0), (a, 0)], [(-0.02, 0.0), (0.020, 0.0), (0.030, 0.012), (0.030, 0.045), (0.046, 0.060), (0.046, 0.085), (-0.02, 0.098)], TRIM, at=h - 0.10)


# ------------------------------------------------------------ an open street door
@piece(NEW + "door_hall_open", opening=[120, 240, "rect"], recess_cm=18, hole_margin_cm=2, note="wall opening from the floor; the leaves stand open inwards")
def _(p):
    """Panelled leaves folded back, a stone threshold, a coloured fanlight and a lit hall behind."""
    w, h = 1.20, 2.40
    path = nf.opening(w, h)
    nf.reveal(p, path, TRIM)
    nf.architrave(p, path, TRIM)
    nf.hood(p, 1.52, h + 0.14, TRIM)
    nf.frame_on(p, path, SHUTTER, foot=0.0)
    y = nf.RECESS
    p.box((-0.66, -0.10, -0.02), (0.66, 0.30, 0.018), "renew_sandstone_cut", bevel=0.006, segments=3)
    p.box((-0.546, y + 0.004, 1.985), (0.546, y + 0.054, 2.035), SHUTTER, bevel=0.004, grain="x")
    for i, c in enumerate(("red", "amber", "leaf", "cobalt", "amber", "red")):
        x = -0.546 + 0.182 * i
        p.box((x, y + 0.026, 2.03), (x + 0.182, y + 0.030, 2.345), "renew_fanlight_" + c, bevel=0.0)
        if i:
            p.box((x - 0.011, y + 0.012, 2.03), (x + 0.011, y + 0.044, 2.345), SHUTTER, bevel=0.002, grain="z")
    for s, hinge in ((-1, "left"), (1, "right")):
        nf.leaf(p, s * 0.546, y + 0.05, 0.02, 1.985, 0.54, [("p", 1.0), ("p", 0.55)], SHUTTER, yaw=-s * 97, hinge=hinge)
    nf.room(p, w, h, furnish="door", depth=0.75)
    rl.hand_over(p, {"northfacade_room_floor": "renew_oxide_waxed"})


# ------------------------------------------------------------ green on the front
def box_of_plants(p, x0, x1, y0, y1, z, h, seed_cells="abc", flowers=True):
    p.extrude([(y0, z), (y1, z), (y1, z + h), (y0 - 0.025, z + h)], x1 - x0, "renew_terracotta", plane="yz", at=x0, bevel=0.008)
    p.box((x0 + 0.015, y0, z + h - 0.03), (x1 - 0.015, y1 - 0.015, z + h + 0.004), "renew_soil", bevel=0.0)
    p.box((x0 - 0.008, y0 - 0.034, z + h - 0.035), (x1 + 0.008, y0 - 0.022, z + h - 0.004), "renew_terracotta", bevel=0.004)
    n = max(3, round((x1 - x0) / 0.15))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        tuft(p, x, (y0 + y1) / 2, z + h, 0.08, p.rng.uniform(0.20, 0.32), 9, size=p.rng.uniform(0.18, 0.26), cells=seed_cells,
             mat="renew_leaf_bougain" if flowers and i % 4 == 1 else "renew_leaf_herb")
    trailing(p, ((x0 + 0.05, y0 - 0.01, z + h), (x1 - 0.05, y0 - 0.01, z + h)), 0.42, round(26 * (x1 - x0)), size=0.20)


@piece(NEW + "rail_planter", note="add-on for every balcony: hangs outside the front rail; same pivot as the balcony")
def _(p):
    box_of_plants(p, -0.76, 0.76, -1.19, -1.03, 0.62, 0.17)
    for x in (-0.55, 0.0, 0.55):
        p.tube([(x, -0.97, 1.012), (x, -1.02, 1.012), (x, -1.026, 0.99), (x, -1.026, 0.61), (x, -1.19, 0.61)], 0.006, IRON, sides=8)


@piece(NEW + "window_box_120", note="add-on: hangs on the wall under a window sill; pivot on the wall face, top of the box")
def _(p):
    box_of_plants(p, -0.56, 0.56, -0.24, -0.05, -0.19, 0.18, flowers=False)
    for x in (-0.42, 0.42):
        nf.bar(p, (x, -0.25, -0.20), (x, 0.0, -0.20), 0.020, 0.012, IRON)
        nf.bar(p, (x, -0.22, -0.20), (x, 0.0, -0.40), 0.016, 0.012, IRON)


@piece(NEW + "bougainvillea_balcony", note="add-on for a corner balcony: a pot inside and a flowering cascade over the rail; same pivot as the balcony")
def _(p):
    pot(p, 0.60, -0.74, 0.19, 0.34)
    p.tube([(0.60, -0.74, 0.30), (0.57, -0.80, 0.62), (0.62, -0.90, 0.90), (0.50, -1.00, 1.07)], 0.014, "renew_bark_rain", sides=8)
    p.tube([(0.60, -0.75, 0.34), (0.66, -0.80, 0.70), (0.40, -0.92, 1.04), (0.05, -1.00, 1.10)], 0.011, "renew_bark_rain", sides=8)
    tuft(p, 0.55, -0.86, 0.80, 0.22, 0.50, 26, "renew_leaf_bougain", 0.34, "abcd")
    trailing(p, ((-0.42, -0.98, 1.08), (0.82, -0.98, 1.10)), 1.05, 40, "renew_leaf_bougain", 0.33, spread=0.12)


def herbs(p, spots):
    for i, (x, y, r, h, kind) in enumerate(spots):
        pot(p, x, y, r, h, "renew_paint_white" if kind == "white" else "renew_terracotta")
        tuft(p, x, y, h * 0.9, r * 0.8, h * 1.0 + 0.10, 14, size=0.15 + r * 0.8, mat="renew_leaf_bougain" if kind == "flower" else "renew_leaf_herb")


@piece(NEW + "pots_a", restores=OLD + "pots_a")
def _(p):
    herbs(p, [(-0.17, -0.15, 0.12, 0.22, ""), (0.08, -0.13, 0.10, 0.17, "white"), (0.23, -0.17, 0.075, 0.13, "")])


@piece(NEW + "pots_b", restores=OLD + "pots_b")
def _(p):
    herbs(p, [(-0.26, -0.18, 0.13, 0.25, "flower"), (0.00, -0.15, 0.11, 0.19, ""), (0.20, -0.20, 0.085, 0.14, "white"), (0.34, -0.15, 0.07, 0.12, "")])


# ------------------------------------------------------------ new, lightly on the roof
@piece(NEW + "roof_pavilion", restores="kit.facade.roof_stair_room on one roof in five", envelope_cm=[280, 260, 247])
def _(p):
    """An open timber room: four paired posts, a low hipped roof of clay-coloured solar tiles, a bench, plants. It hides nothing behind it."""
    teak = "renew_teak_oiled"
    p.box((-1.30, -1.20, 0.0), (1.30, 1.20, 0.05), "renew_oxide_floor", bevel=0.006)
    for x in (-1.18, 1.18):
        for y in (-1.08, 1.08):
            p.box((x - 0.10, y - 0.10, 0.05), (x + 0.10, y + 0.10, 0.17), "renew_sandstone_cut", bevel=0.010, segments=3)
            for d in (-0.045, 0.045):
                p.box((x - 0.030, y + d - 0.024, 0.17), (x + 0.030, y + d + 0.024, 2.06), teak, bevel=0.005, grain="z")
            for d in ((0.36 if x < 0 else -0.36, 0), (0, 0.36 if y < 0 else -0.36)):
                nf.bar(p, (x, y, 1.70), (x + d[0], y + d[1], 2.04), 0.045, 0.045, teak)
    for y in (-1.08, 1.08):
        p.box((-1.34, y - 0.022, 2.03), (1.34, y + 0.022, 2.15), teak, bevel=0.005, grain="x")
    for x in (-1.18, 1.18):
        p.box((x - 0.022, -1.26, 2.05), (x + 0.022, 1.26, 2.13), teak, bevel=0.005, grain="y")
    eave, top, rx, ry = 2.13, 2.45, 1.40, 1.30
    ridge = 0.35
    rows = 6
    for side in range(4):                                     # four slopes of overlapping courses
        for k in range(rows):
            t0, t1 = k / rows, (k + 1.12) / rows if k < rows - 1 else 1.0
            half = lambda t: (rx + (ridge - rx) * t, ry * (1 - t))
            (a0, b0), (a1, b1) = half(t0), half(t1)
            z0, z1 = eave + (top - eave) * t0 + 0.012, eave + (top - eave) * t1
            long = side % 2 == 0
            s = -1 if side < 2 else 1
            e0, e1, d0, d1 = (a0, a1, b0, b1) if long else (b0, b1, a0, a1)

            def slope(u, v, e0=e0, e1=e1, d0=d0, d1=d1, z0=z0, z1=z1, s=s, long=long):
                c, d = (e0 + (e1 - e0) * v) * (2 * u - 1), s * (d0 + (d1 - d0) * v)
                return (c, d, z0 + (z1 - z0) * v) if long else (d, c, z0 + (z1 - z0) * v)
            p.sheet(slope, 1, 1, "renew_solar_tile", (2 * e0, 0.3), thickness=0.012)
    p.box((-1.36, -1.26, 2.115), (1.36, 1.26, 2.135), teak, bevel=0.0, grain="x")
    p.box((-0.95, 0.72, 0.42), (0.95, 1.02, 0.47), teak, bevel=0.008, segments=3, grain="x")
    for x in (-0.75, 0.75):
        p.box((x - 0.03, 0.76, 0.05), (x + 0.03, 0.98, 0.42), IRON, bevel=0.004)
    p.lathe([(0.0, -0.10), (0.06, -0.085), (0.075, -0.04), (0.05, 0.0), (0.0, 0.006)], "renew_lamp_warm", sides=20, origin=(0, 0, 1.92))
    p.cylinder((0, 0, 1.92), (0, 0, 2.12), 0.004, IRON, sides=8)
    for x, y, r in ((-1.12, -0.72, 0.15), (1.10, -0.70, 0.13), (1.12, 0.25, 0.14)):
        pot(p, x, y, r, r * 1.7, z=0.05)
        tuft(p, x, y, 0.05 + r * 1.6, r, 0.5, 16, size=0.30)
