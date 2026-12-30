"""North facade family, part B: six balconies, the shop arcade, rowak, collapsible gate and corner quoins. Imported by kit_northfacade.py,
whose docstring lists sources and estimates.

Balcony pivot: centre of the door at floor level on the wall face; 176 wide, 100 deep, rail top at 100, as kit.balcony.iron.
Veranda modules are 110 deep and 200 or 240 long: put left, any number of mids, right. The 240 set belongs on the arcade: its columns and
brackets stand on the arcade's own column lines (bracket_x_cm in the listing), over arcade_arch_240_plain, whose spandrels are bare."""
import math

import bmesh
from mathutils import Matrix, noise

import kit_northfacade_lib as nf
import kit_northfacade_wear as wear
from kit_northfacade_lib import IRON, MOSSY, RUST, STUCCO, arc
from kit_northfacade_wear import knock, moss_top
from pwkit import piece

W, D = 0.88, 1.00


def deck(p, path, thick, mat, nose=0.0, wear=0.002, z=0.0):
    """A balcony slab with a moulded edge following a three-sided plan line; the middle is filled by a plain block."""
    xs, ys = [q[0] for q in path], [q[1] for q in path]
    prof = [(-0.06, -thick), (0.0, -thick), (0.004, -thick * 0.72), (nose * 0.45, -thick * 0.66), (nose * 0.75, -thick * 0.5), (nose, -thick * 0.42), (nose, -0.012), (nose - 0.012, 0.0), (-0.06, 0.0)]
    ob = nf.sweep(p, path, prof, mat, at=z, wear=wear, fade=False, smooth=32)
    knock(p, ob, 3, (0.012, 0.032), where=lambda v: v.y < min(ys) + 0.1)
    p.box((min(xs) + 0.05, min(ys) + 0.05, z - thick + 0.003), (max(xs) - 0.05, 0.05, z - 0.003), mat, bevel=0.0, grain="x")


def three(w, d, y0=0.03):
    return [(-w, y0), (-w, -d), (w, -d), (w, y0)]


def hand_rail(p, path, z, mat, w=0.030, h=0.034):
    prof = [(-w, z - h), (w, z - h), (w, z - h * 0.45), (w * 0.8, z - h * 0.12), (w * 0.4, z), (-w * 0.4, z), (-w * 0.8, z - h * 0.12), (-w, z - h * 0.45)]
    nf.sweep(p, path, prof, mat, smooth=50, bevel=0.0015)


def flat_rail(p, path, z, mat, w=0.012, h=0.014):
    nf.sweep(p, path, [(-w, z - h / 2), (w, z - h / 2), (w, z + h / 2), (-w, z + h / 2)], mat, smooth=30, bevel=0.0015)


# ------------------------------------------------------------ 1: cast iron on brackets
def casting(p, mat=IRON, w=0.206):
    """One cast panel: a lyre of paired scrolls round a rosette, with an arched head and bead rings. Origin: middle of its foot."""
    r = lambda q, a=0.011, closed=False, taper=None: nf.ribbon(p, q, a, 0.011, mat, closed=closed, taper=taper)
    thin = lambda t: 1.15 - 0.45 * t
    for s in (-1, 1):
        q = nf.spiral(s * 0.045, 0.165, 0.040, 0.010, 270, -1.25 * s, 26)
        r(q, taper=thin)
        r([(s * 0.045, 0.125), (s * 0.075, 0.131), (s * 0.094, 0.160), (s * 0.090, 0.25), (s * 0.055, 0.34), (s * 0.028, 0.40)])
        r(nf.spiral(s * 0.052, 0.62, 0.038, 0.010, 90, 1.25 * s, 26), taper=thin)
        r([(s * 0.052, 0.658), (s * 0.082, 0.645), (s * 0.093, 0.60), (s * 0.082, 0.53), (s * 0.050, 0.47), (s * 0.028, 0.44)])
        r([(s * 0.012, 0.075), (s * 0.030, 0.100), (s * 0.018, 0.150), (s * 0.004, 0.20)])
    p.box((-w / 2 - 0.0065, -0.0065, 0.055), (-w / 2 + 0.0065, 0.0065, 0.90), mat, bevel=0.001, segments=1)
    r(nf.circle(0, 0.42, 0.034, 20), 0.012, True)
    p.lathe([(0.0, -0.010), (0.010, -0.009), (0.015, -0.004), (0.0295, -0.0025), (0.0295, 0.0025), (0.015, 0.004), (0.010, 0.009), (0.0, 0.010)], mat, sides=16)
    p.objects[-1].data.transform(Matrix.Translation((0, 0, 0.42)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    r([(0, 0.055), (0, 0.386)], 0.010)
    r([(0, 0.454), (0, 0.745)], 0.010)
    r(arc(0, 0.745, w / 2 - 0.004, 178, 2, 16), 0.010)
    for x in (-0.066, 0.0, 0.066):
        r(nf.circle(x, 0.882, 0.022, 12), 0.007, True)
    r([(-0.045, 0.745), (0, 0.80), (0.045, 0.745), (0, 0.70)], 0.008, True)


def iron_bracket(p, x, reach, drop, mat=IRON):
    """Cast wall bracket: two arms, a quadrant and scrolls in the plane across the wall."""
    first = len(p.objects)
    rb = lambda q, a, t=None, c=False: nf.ribbon(p, q, a, 0.026, mat, closed=c, taper=t)
    rb([(-reach, -0.012), (0.0, -0.012)], 0.024)
    rb([(-0.012, 0.0), (-0.012, -drop)], 0.024)
    rb([(-reach * 0.97, -0.020), *[(-0.02 - reach * 0.93 * math.cos(t) ** 1.2, -0.03 - drop * 0.88 * math.sin(t) ** 1.2) for t in [i * math.pi / 28 for i in range(1, 14)]], (-0.02, -drop * 0.92)], 0.022)
    rb(nf.spiral(-reach * 0.30, -drop * 0.32, reach * 0.24, 0.016, 100, 1.5, 34), 0.015, lambda t: 1.1 - 0.4 * t)
    rb(nf.spiral(-reach * 0.67, -drop * 0.17, reach * 0.12, 0.010, 90, -1.3, 26), 0.012)
    rb(nf.spiral(-0.022 - reach * 0.10, -drop * 0.70, reach * 0.10, 0.010, 0, 1.3, 26), 0.012)
    p.lathe([(0.0, 0.0), (0.012, -0.006), (0.022, -0.026), (0.018, -0.046), (0.0, -0.060)], mat, sides=16, origin=(-0.018, 0, -drop))
    nf.turn(p, p.objects[first:], Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"))
    p.box((x - 0.045, -0.010, -drop - 0.01), (x + 0.045, 0.02, 0.0), mat, bevel=0.003)
    for z in (-0.05, -drop + 0.04):
        for s in (-1, 1):
            nf.bolt(p, (x + s * 0.030, -0.010, z), 0.008, 0.006)


@piece("kit.northfacade.balcony_cast_iron", replaces="AddBalcony slab and railing")
def _(p):
    """Stone flag on three cast brackets with cast panels and a teak rail."""
    deck(p, three(W - 0.022, D - 0.022), 0.085, STUCCO, nose=0.022)
    for x in (-0.66, 0.0, 0.66):
        iron_bracket(p, x, 0.78, 0.62)
    nf.turn(p, [o for o in p.objects[2:]], Matrix.Translation((0, 0, -0.086)))
    path = three(W - 0.055, D - 0.055, 0.0)
    first = len(p.objects)
    casting(p)
    nf.place(p, first, [(x, y, a) for x, y, a in nf.along(path, 0.212)])
    for z in (0.050, 0.905):
        flat_rail(p, path, z, IRON)
    hand_rail(p, path, 1.000, "teak")
    for x, y in path[1:3]:                                    # corner newels with a ball
        p.lathe([(0.0, 0.0), (0.030, 0.0), (0.030, 0.02), (0.018, 0.035), (0.016, 0.45), (0.022, 0.47), (0.016, 0.49), (0.016, 0.92), (0.026, 0.945), (0.026, 0.965), (0.0, 0.966)], IRON, sides=18, origin=(x, y, 0.0))


# ------------------------------------------------------------ 2: masonry balustrade
def stucco_baluster(p, h=0.62, mat=STUCCO, r=1.0):
    k = h / 0.62
    prof = [(0.0, 0.0), (0.058, 0.0), (0.058, 0.040), (0.040, 0.050), (0.046, 0.066), (0.040, 0.080), (0.030, 0.095), (0.044, 0.140), (0.056, 0.195), (0.055, 0.245), (0.042, 0.320), (0.030, 0.400), (0.027, 0.470),
            (0.030, 0.498), (0.044, 0.506), (0.044, 0.524), (0.032, 0.534), (0.040, 0.556), (0.056, 0.574), (0.058, 0.620), (0.0, 0.620)]
    p.lathe([(a * r, b * k) for a, b in prof], mat, sides=22, smooth=48)


def pedestal(p, x, y, h, w=0.16, mat=STUCCO, yaw=0.0):
    first = len(p.objects)
    p.box((-w / 2, -w / 2, 0), (w / 2, w / 2, h), mat, bevel=0.008, segments=3, grain="z")
    p.box((-w * 0.32, -w / 2 - 0.007, h * 0.2), (w * 0.32, w / 2 + 0.007, h * 0.78), mat, bevel=0.007, grain="z")
    nf.turn(p, p.objects[first:], Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z"))


@piece("kit.northfacade.balcony_masonry", replaces="AddBalcony slab and railing")
def _(p):
    path = three(W - 0.045, D - 0.045)
    deck(p, path, 0.17, STUCCO, nose=0.045, wear=0.003)
    for x in (-0.62, 0.62):
        nf.console(p, x, -0.168, reach=0.72, drop=0.52, width=0.15)
    inner = three(W - 0.13, D - 0.13)
    nf.sweep(p, inner, [(-0.075, 0.0), (0.075, 0.0), (0.075, 0.055), (0.060, 0.075), (-0.060, 0.075), (-0.075, 0.055)], STUCCO, wear=0.002, fade=False)
    nf.sweep(p, inner, [(-0.075, 0.875), (0.075, 0.875), (0.078, 0.890), (0.100, 0.905), (0.100, 0.950), (0.088, 0.965), (0.040, 0.995), (-0.040, 1.000), (-0.088, 0.970), (-0.095, 0.950), (-0.095, 0.905), (-0.078, 0.890)], STUCCO, wear=0.003, fade=False)
    moss_top(knock(p, p.objects[-1], 4, (0.015, 0.035), front=False, where=lambda v: v.z > 0.90))
    for x, y in inner[1:3]:
        pedestal(p, x, y, 0.88)
    pedestal(p, inner[0][0], -0.045, 0.88, 0.15)
    pedestal(p, inner[3][0], -0.045, 0.88, 0.15)
    first = len(p.objects)
    stucco_baluster(p, 0.802)
    front = nf.along(inner[1:3], 0.165, 0.09)
    sides = nf.along([inner[0], inner[1]], 0.17, 0.14) + nf.along([inner[2], inner[3]], 0.17, 0.14)
    nf.place(p, first, front + sides, z=0.074)


# ------------------------------------------------------------ 3: long shared veranda
def iron_column(p, x, y, h):
    p.lathe([(0.0, 0.0), (0.070, 0.0), (0.070, 0.030), (0.052, 0.045), (0.058, 0.070), (0.044, 0.095), (0.036, 0.13), (0.034, 0.90), (0.046, 0.925), (0.046, 0.955), (0.034, 0.98), (0.030, h - 0.30), (0.040, h - 0.285), (0.040, h - 0.265),
             (0.030, h - 0.250), (0.034, h - 0.16), (0.058, h - 0.075), (0.072, h - 0.045), (0.072, h - 0.02), (0.0, h - 0.02)], IRON, sides=26, origin=(x, y, 0))
    p.box((x - 0.085, y - 0.085, h - 0.022), (x + 0.085, y + 0.085, h), IRON, bevel=0.004)


def bracket_lines(left, right, width):
    """Local x of the brackets: one under each column of the module."""
    a = width / 2
    return ([-a + 0.055] if left else [-a]) + ([a - 0.055] if right else [])


def veranda(p, left, right, width=2.0, brackets=None):
    """brackets: local x of each wall bracket. The default puts one under each column; pass others where masonry is somewhere else."""
    depth, h, y, a = 1.10, 2.62, -1.045, width / 2
    x0, x1 = (-a + 0.055 if left else -a), (a - 0.055 if right else a)
    # Timber floor on joists that come through the wall; a fascia board hides their ends.
    for i in range(12):
        y0 = -depth + 0.020 + i * 0.091
        p.box((-a + (0.0 if not left else -0.02), y0, -0.034), (a + (0.02 if right else 0.0), y0 + 0.087, 0.0 - 0.001 * (i % 3)), "wood_grey", bevel=0.003, grain="x")
    for i in range(4):
        x = a * (-0.75 + i * 0.5)
        p.box((x - 0.035, -depth + 0.045, -0.165), (x + 0.035, 0.05, -0.035), "wood_dark", bevel=0.004, grain="y")
    nf.sweep(p, [(-a, -depth + 0.045), (a, -depth + 0.045)], [(-0.02, -0.19), (0.010, -0.19), (0.022, -0.175), (0.022, -0.065), (0.040, -0.050), (0.040, -0.036), (-0.02, -0.036)], "paint_shutter", smooth=30)
    iron_column(p, x0, y, h)
    if right:
        iron_column(p, x1, y, h)
    for x in brackets or bracket_lines(left, right, width):     # brackets under the floor
        first = len(p.objects)
        iron_bracket(p, x, 0.95, 0.70)
        nf.turn(p, p.objects[first:], Matrix.Translation((0, 0, -0.166)))
    # Cast railing between columns; the ends turn back to the wall.
    rail = ([(x0, 0.0)] if left else []) + [(x0, y), (x1, y)] + ([(x1, 0.0)] if right else [])
    first = len(p.objects)
    casting(p, w=0.200)
    spots = nf.along([(x0, y), (x1, y)], 0.205, 0.04)
    if left:
        spots += nf.along([(x0, 0.0), (x0, y)], 0.205, 0.03)
    if right:
        spots += nf.along([(x1, y), (x1, 0.0)], 0.205, 0.03)
    nf.place(p, first, spots)
    for z in (0.050, 0.905):
        flat_rail(p, rail, z, IRON)
    hand_rail(p, rail, 1.000, "teak")
    # Head beam, a fretted valance of louvres, and the lean-to roof of old corrugated iron.
    p.box((-a, y - 0.045, h), (a, y + 0.045, h + 0.115), "paint_shutter", bevel=0.005, grain="x")
    p.box((-a, y - 0.018, h - 0.40), (a, y + 0.018, h - 0.355), "paint_shutter", bevel=0.004, grain="x")
    first = len(p.objects)
    p.box((x0 + 0.045, y - 0.024, -0.004), (x1 - 0.045, y + 0.024, 0.004), "paint_shutter", bevel=0.002, segments=1, grain="x", rot=(40, 0, 0))
    nf.place(p, first, [(0, 0, 0)], z=0)
    slat = p.objects[-1]
    nf.turn(p, slat, Matrix.Translation((0, y, h - 0.33)) @ Matrix.Translation((0, -y, 0)))
    for i in range(1, 9):
        nf.clone(p, slat, (0, 0, i * 0.038))
    for s in (-0.33 * a, 0.33 * a):
        p.box((s - 0.022, y - 0.020, h - 0.356), (s + 0.022, y + 0.020, h), "paint_shutter", bevel=0.003, grain="z")
    scallop = [(-a, h - 0.40)]
    n = round(10 * width)
    for i in range(n):
        q = -a + width * i / n
        scallop += [(q + 0.1 * t, h - 0.415 - 0.055 * math.sin(math.pi * t)) for t in (0.08, 0.25, 0.5, 0.75, 0.92)]
    scallop.append((a, h - 0.40))
    p.extrude(scallop, 0.014, "paint_shutter", at=y - 0.007, bevel=0.002)
    for i in range(5):
        x = a * (-0.8 + i * 0.4)
        nf.bar(p, (x, y - 0.03, h + 0.120), (x, 0.02, h + 0.400), 0.06, 0.07, "wood_dark")
    tin(p, -a, a, y - 0.22, 0.01, h + 0.150, h + 0.480, "facade_galvanised")


def tin(p, x0, x1, y0, y1, z0, z1, mat, pitch=0.076, wave=0.009, curl=0.02):
    """Corrugated sheet falling from (y1, z1) to (y0, z0); full corrugations, so modules line up."""
    n = max(1, round((x1 - x0) / pitch))

    def f(u, v):
        x = x0 + (x1 - x0) * u
        edge = min(1.0, u / 0.04, (1 - u) / 0.04)
        sag = -0.012 * math.sin(math.pi * v) + edge * curl * (1 - v) ** 6 * noise.noise((x * 3, 1.7, z0))
        return x, y0 + (y1 - y0) * v, z0 + (z1 - z0) * v + wave * math.cos(2 * math.pi * n * u) + sag
    return p.sheet(f, n * 8, 10, mat, (x1 - x0, math.hypot(y1 - y0, z1 - z0)), thickness=0.0016, smooth=70)


for _width in (2.0, 2.4):
    for _name, _l, _r in (("left", True, False), ("mid", False, False), ("right", False, True)):
        @piece(f"kit.northfacade.veranda_{_name}_{_width * 100:.0f}", replaces="none: shared veranda", tile_x=round(_width * 100), bracket_x_cm=[round(100 * x, 1) for x in bracket_lines(_l, _r, _width)])
        def _(p, left=_l, right=_r, width=_width):
            veranda(p, left, right, width)


# ------------------------------------------------------------ 4: enclosed louvred bay
@piece("kit.northfacade.balcony_enclosed_louvred", replaces="AddBalcony, enclosed later")
def _(p):
    """A balcony boxed in with panels, louvres and panes under a tin cap."""
    mat, h = "northfacade_paint_blue", 2.42
    deck(p, three(W - 0.02, D - 0.02), 0.12, STUCCO, nose=0.02)
    for x in (-0.62, 0.62):
        nf.console(p, x, -0.119, reach=0.60, drop=0.44, width=0.12)
    a, d = W - 0.055, D - 0.055
    posts = [(-a, -0.035), (-a, -d), (-a / 3, -d), (a / 3, -d), (a, -d), (a, -0.035)]
    for x, y in posts:
        p.box((x - 0.034, y - 0.034, 0.0), (x + 0.034, y + 0.034, h), mat, bevel=0.004, grain="z")
    path = [(-a, 0.0), (-a, -d), (a, -d), (a, 0.0)]
    for z, hh, w in ((0.0, 0.07, 0.030), (0.92, 0.06, 0.044), (h - 0.40, 0.045, 0.030), (h, 0.10, 0.048)):
        nf.sweep(p, path, [(-w, z), (w, z), (w, z + hh), (-w, z + hh)], mat, smooth=30, bevel=0.004)
    # Front: three lights. Sides: one each. Louvres below the sill, leaves above, small panes on top.
    fields = [((-a, -d), 2 * a / 3), ((-a / 3, -d), 2 * a / 3), ((a / 3, -d), 2 * a / 3)]
    for i, ((x, y), w) in enumerate(fields):
        nf.leaf(p, x + 0.036, y, 0.072, 0.918, w - 0.072, [("p", 1.0)], mat)
        if i == 1:
            nf.leaf(p, x + 0.036, y - 0.036, 0.984, h - 0.404, w - 0.074, [("l", 1.0), ("l", 0.7)], mat, yaw=-38)
        else:
            nf.leaf(p, x + 0.036, y, 0.984, h - 0.404, w - 0.072, [("l", 1.0), ("l", 0.7)], mat)
        nf.leaf(p, x + 0.036, y, h - 0.352, h - 0.004, w - 0.072, [("g", 1.0)], mat, glass=("glass_window", "northfacade_glass_amber", "glass_window")[i])
    for s in (-1, 1):
        first = len(p.objects)
        nf.leaf(p, 0.036, 0, 0.072, 0.918, d - 0.105, [("p", 1.0)], mat)
        nf.leaf(p, 0.036, 0, 0.984, h - 0.404, (d - 0.105) / 2, [("l", 1.0), ("l", 0.7)], mat)
        nf.leaf(p, 0.036 + d - 0.105, 0, 0.984, h - 0.404, (d - 0.107) / 2, [("l", 1.0), ("l", 0.7)], mat, hinge="right")
        nf.leaf(p, 0.036, 0, h - 0.352, h - 0.004, d - 0.105, [("g", 1.0)], mat)
        yaw, at = (-90, (-a, -0.035, 0)) if s < 0 else (90, (a, -d, 0))
        nf.turn(p, p.objects[first:], Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z"))
    p.box((-a, -d, h + 0.002), (a, 0.02, h + 0.05), "wood_grey", bevel=0.0)
    tin(p, -0.915, 0.915, -D - 0.12, 0.012, h + 0.135, h + 0.40, "northfacade_iron_rust")
    for s in (-1, 1):                                         # boarded cheeks between the top rail and the sloping sheet
        p.extrude([(0.0, h + 0.055), (-d - 0.02, h + 0.055), (-d - 0.02, h + 0.150), (0.0, h + 0.385)], 0.018, "wood_grey", plane="yz", at=s * (a - 0.012) - 0.009, bevel=0.003)
    nf.sweep(p, [(-0.93, 0), (0.93, 0)], [(-0.02, h + 0.350), (0.050, h + 0.372), (0.066, h + 0.384), (0.060, h + 0.398), (0.030, h + 0.440), (0.008, h + 0.474), (-0.02, h + 0.480)], "northfacade_mortar", wear=0.009, fade=False, step=0.05, smooth=60)
    n = 13                                                    # sawn fringe board
    fringe = [(-a - 0.05, h + 0.10)] + [q for i in range(n) for q in ((-a - 0.05 + (2 * a + 0.1) * (i + 0.04) / n, h + 0.02), (-a - 0.05 + (2 * a + 0.1) * (i + 0.5) / n, h - 0.045), (-a - 0.05 + (2 * a + 0.1) * (i + 0.96) / n, h + 0.02))] + [(a + 0.05, h + 0.10)]
    p.extrude(fringe, 0.016, mat, at=-d - 0.068, bevel=0.002)


# ------------------------------------------------------------ 5 and 6: plain and rusted
@piece("kit.northfacade.balcony_plain_slab", replaces="AddBalcony on 1960-90 houses")
def _(p):
    """Cast slab with an upstand, square-bar railing, a drip and a spout. Washing and pots are separate pieces (part E)."""
    path = three(W, D)
    nf.sweep(p, path, [(-0.09, 0.0), (-0.09, 0.075), (0.0, 0.080), (0.0, -0.10), (-0.018, -0.10), (-0.022, -0.090), (-0.034, -0.090), (-0.038, -0.10), (-0.09, -0.10)], "concrete_stained", wear=0.003, fade=False)
    p.box((-W + 0.08, -D + 0.08, -0.099), (W - 0.08, 0.05, 0.004), "concrete_stained", bevel=0.0)
    inner = three(W - 0.045, D - 0.045, 0.0)
    for z in (0.17, 0.985):
        flat_rail(p, inner, z, "steel_worn_green", 0.0125, 0.025)
    first = len(p.objects)
    p.box((-0.006, -0.006, 0.17), (0.006, 0.006, 0.98), "steel_worn_green", bevel=0.001, segments=1)
    nf.place(p, first, nf.along(inner, 0.112))
    for x, y in inner[1:3] + [(0.0, inner[1][1])]:
        p.box((x - 0.0127, y - 0.0127, 0.07), (x + 0.0127, y + 0.0127, 0.975), "steel_worn_green", bevel=0.002)
    p.cylinder((-0.55, -D + 0.10, 0.018), (-0.55, -D - 0.13, 0.008), 0.021, "plastic_white", sides=16)


def bush(p, x, y, z, r):
    """Paired leaves on thin stems."""
    for _i in range(9):
        a, lean = p.rng.uniform(0, 6.28), p.rng.uniform(0.15, 0.6)
        h = r * p.rng.uniform(1.0, 1.7)
        tip = (x + math.cos(a) * lean * r, y + math.sin(a) * lean * r, z + h)
        p.tube([(x, y, z), ((x + tip[0]) / 2, (y + tip[1]) / 2, z + h * 0.6), tip], 0.0022, "leaf_dark", sides=6)
        for k in range(6):
            t, b = 0.35 + 0.13 * k, a + k * 2.4
            c = (x + (tip[0] - x) * t, y + (tip[1] - y) * t, z + h * (1.2 * t if t < 0.5 else 0.6 + 0.8 * (t - 0.5)))         # on the bent stem
            ln, cb, sb = r * 0.38, math.cos(b), math.sin(b)
            p.sheet(lambda u, v, c=c, ln=ln, cb=cb, sb=sb: (c[0] + cb * ln * v - sb * ln * 0.28 * (u * 2 - 1) * math.sin(math.pi * min(1, v * 0.92 + 0.06)), c[1] + sb * ln * v + cb * ln * 0.28 * (u * 2 - 1) * math.sin(math.pi * min(1, v * 0.92 + 0.06)), c[2] + ln * (0.35 * v - 0.6 * v * v) + 0.1 * ln * abs(u * 2 - 1)),
                    2, 5, "leaf_light" if k % 3 == 0 else "leaf_dark", (ln, ln), thickness=0.0012)


@piece("kit.northfacade.balcony_rusted_repaired", replaces="AddBalcony, neglected house")
def _(p):
    """Old wrought railing gone to rust: two bars replaced by twisted reinforcement, a tin sheet wired on, the slab edge broken to
    its steel and an angle-iron prop added below."""
    path = three(W - 0.02, D - 0.02)
    deck(p, path, 0.11, MOSSY, nose=0.02, wear=0.007)
    for x in (-0.60, 0.60):
        iron_bracket(p, x, 0.62, 0.50, RUST)
    nf.turn(p, p.objects[2:], Matrix.Translation((0, 0, -0.111)))
    edge = p.objects[0]                                       # the lip has spalled back to its bars: a ragged trough, two rusted rods in it
    wear.cut(p, edge, [wear.lump(p.rng, (0.07 + 0.088 * i, -D - 0.004 + p.rng.uniform(-0.010, 0.006), p.rng.uniform(-0.075, -0.040)), p.rng.uniform(0.036, 0.056), long=1.3) for i in range(7)], "northfacade_mortar")
    for z, y in ((-0.040, 0.014), (-0.074, 0.018)):
        p.tube([(0.00, -D + 0.032, z), (0.10, -D + y, z - 0.002), (0.34, -D + y - 0.006, z - 0.005), (0.56, -D + y, z - 0.001), (0.68, -D + 0.032, z)], 0.005, RUST, sides=8)
    rail = three(W - 0.05, D - 0.05, 0.0)
    for z in (0.07, 0.80):
        flat_rail(p, rail, z, RUST, 0.004, 0.022)
    nf.sweep(p, rail, [(-0.021, 0.955), (0.021, 0.955), (0.024, 0.968), (0.012, 0.978), (-0.012, 0.978), (-0.024, 0.968)], RUST, wear=0.004, fade=False, step=0.10)
    for k, (x, y, a) in enumerate(nf.along(rail, 0.125)):
        if k in (10, 14):                                     # replaced with ribbed bar, a little crooked, tied with wire
            pts = [(x + 0.012 * math.sin(i * 0.5), y - 0.010, 0.03 + i * 0.115) for i in range(9)]
            p.tube(pts, 0.006, "iron_dark", sides=8)
            for z in (0.085, 0.80, 0.945):
                p.tube([(x - 0.016, y - 0.02, z - 0.008), (x + 0.016, y - 0.021, z + 0.008), (x + 0.016, y + 0.016, z), (x - 0.016, y + 0.016, z - 0.003)], 0.0016, "steel_bare", sides=6, closed=True)
            continue
        if k == 12:
            continue
        first = len(p.objects)
        p.box((-0.0065, -0.0065, 0.07), (0.0065, 0.0065, 0.96), RUST, bevel=0.001, segments=1, rot=(0, p.rng.uniform(-0.8, 0.8), 0))
        if k % 2 == 0:
            nf.ribbon(p, nf.spiral(0.034, 0.44, 0.030, 0.008, 180, 1.2, 20), 0.007, 0.010, RUST)
            nf.ribbon(p, nf.spiral(-0.034, 0.36, 0.030, 0.008, 0, 1.2, 20), 0.007, 0.010, RUST)
        nf.place(p, first, [(x, y, a)])
    for x, y in rail[1:3]:
        p.box((x - 0.012, y - 0.012, 0.0), (x + 0.012, y + 0.012, 0.96), RUST, bevel=0.002)
    # Tin sheet wired inside the front rail.
    y = rail[1][1] - 0.018
    p.sheet(lambda u, v: (-0.80 + 0.86 * u, y - 0.007 * math.cos(u * 0.86 / 0.076 * 2 * math.pi) - 0.03 * max(0, v - 0.75) * max(0, 0.4 - u) * 6, 0.09 + 0.74 * v + 0.035 * u), 92, 8, "sheet_rusted", (0.86, 0.74), thickness=0.0014)
    for x, z in ((-0.70, 0.80), (-0.25, 0.80), (-0.02, 0.81), (-0.66, 0.10), (-0.10, 0.12)):
        p.tube([(x - 0.012, y - 0.016, z), (x + 0.012, y - 0.017, z + 0.004), (x + 0.012, y + 0.028, z), (x - 0.012, y + 0.028, z - 0.004)], 0.0016, "steel_bare", sides=6, closed=True)
    for q in ((0.20, 0.232), (0.232, 0.20)):                  # angle-iron prop to the wall
        w1, w2 = (0.032, 0.004) if q[0] < q[1] else (0.004, 0.032)
        nf.bar(p, (0.20 if w1 > 0.01 else 0.216, -D + 0.12, -0.118), (0.20 if w1 > 0.01 else 0.216, -0.004, -0.575), w1, w2, "steel_worn_grey")
    p.box((0.14, -0.008, -0.635), (0.27, 0.02, -0.515), "steel_worn_grey", bevel=0.002)


# ------------------------------------------------------------ arcade
SPRING, BAY, THICK = 2.35, 2.40, 0.46


@piece("kit.northfacade.arcade_column", replaces="none: pavement arcade", bay_cm=240)
def _(p):
    """Free-standing: floor, centred. 235 high to the springing of arcade_arch_240."""
    knock(p, p.box((-0.29, -0.23, 0.0), (0.29, 0.23, 0.34), STUCCO, bevel=0.012, segments=3), 5, (0.02, 0.055), front=False)
    prof = [(0.0, 0.335), (0.228, 0.335), (0.228, 0.375), (0.215, 0.392), (0.232, 0.412), (0.232, 0.432), (0.205, 0.455), (0.196, 0.470)]
    prof += [(0.196 - 0.026 * t ** 1.8, 0.47 + 1.52 * t) for t in [i / 12 for i in range(1, 13)]]
    prof += [(0.186, 1.995), (0.186, 2.015), (0.170, 2.030), (0.172, 2.085), (0.196, 2.125), (0.222, 2.150), (0.222, 2.165), (0.0, 2.165)]
    p.lathe(prof, STUCCO, sides=48, smooth=40)
    ob = p.objects[-1]
    for v in ob.data.vertices:                                # hand-run plaster, knocked at shoulder height
        n = noise.noise_vector(v.co * 3.0) * 0.004 + noise.noise_vector(v.co * 11.0) * 0.0015
        v.co.x, v.co.y = v.co.x + n.x, v.co.y + n.y
    p.box((-0.245, -0.227, 2.164), (0.245, 0.227, 2.235), STUCCO, bevel=0.006)
    p.box((-0.27, -0.229, 2.234), (0.27, 0.229, SPRING), STUCCO, bevel=0.010, segments=3)


@piece("kit.northfacade.arcade_pier", replaces="none: arcade corner or end", bay_cm=240)
def _(p):
    """A square rusticated pier of the same height, for ends and corners."""
    p.box((-0.27, -0.225, 0.0), (0.27, 0.225, 2.2), STUCCO, bevel=0.0)
    p.box((-0.31, -0.262, 0.0), (0.31, 0.262, 0.32), "northfacade_dado", bevel=0.012, segments=3)
    z = 0.335
    for i in range(6):
        ob = p.box((-0.295 + 0.002 * (i % 2), -0.246, z), (0.295, 0.246, z + 0.285), "northfacade_stucco_grey" if i == 3 else STUCCO, bevel=0.016, segments=2, jitter=0.002)
        knock(p, ob, (4, 2, 0, 1, 2, 0)[i], (0.018, 0.050), front=False)
        z += 0.300
    p.box((-0.31, -0.262, 2.140), (0.31, 0.262, 2.205), STUCCO, bevel=0.008)
    knock(p, p.box((-0.33, -0.280, 2.205), (0.33, 0.280, SPRING), STUCCO, bevel=0.016, segments=3), 3, (0.015, 0.04), front=False)


def arch(p, bosses):
    a, h, r = BAY / 2, 1.35, BAY / 2 - 0.245
    out = [(-a, 0.0), (-r, 0.0), *arc(0, 0, r, 180, 0, 36)[1:-1], (r, 0.0), (a, 0.0), (a, h), (-a, h)]
    p.extrude(out, THICK, STUCCO, bevel=0.0)
    ring = arc(0, 0, r, 180, 0, 36)
    for at, plane_side in ((0.0, 1), (THICK, -1)):
        prof = [(0.0, -0.02), (-0.006, 0.012), (0.004, 0.036), (0.060, 0.036), (0.072, 0.050), (0.140, 0.056), (0.165, 0.034), (0.165, -0.02)]
        ob = nf.sweep(p, ring, [(o, d * plane_side) for o, d in prof], STUCCO, plane="xz", side=-1, at=at, wear=0.002, fade=False)
        knock(p, ob, 5, (0.014, 0.040), front=False, where=lambda v, at=at: abs(v.y - at) > 0.03)
    knock(p, p.extrude([(-0.075, r - 0.03), (0.075, r - 0.03), (0.115, r + 0.235), (-0.115, r + 0.235)], THICK + 0.18, STUCCO, at=-0.09, bevel=0.010), 1, (0.02, 0.035))
    for s in (-1, 1) if bosses else ():                      # round bosses in the spandrels
        p.lathe([(0.0, -0.02), (0.135, -0.02), (0.140, 0.010), (0.122, 0.028), (0.104, 0.014), (0.085, 0.014), (0.060, 0.030), (0.0, 0.040)], STUCCO, sides=36)
        p.objects[-1].data.transform(Matrix.Translation((s * (a - 0.215), 0.0, 1.02)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    moss_top(nf.sweep(p, [(-a, 0), (a, 0)], [(-0.02, 0.0), (0.020, 0.0), (0.030, 0.012), (0.030, 0.045), (0.046, 0.060), (0.046, 0.085), (-0.02, 0.098)], STUCCO, at=h - 0.10, wear=0.002))


@piece("kit.northfacade.arcade_arch_240", replaces="none: pavement arcade", tile_x=240)
def _(p):
    """Spans two columns. Pivot: middle of the span at the springing, on the wall face; 46 thick, 135 high."""
    arch(p, True)


@piece("kit.northfacade.arcade_arch_240_plain", replaces="none: pavement arcade under a veranda", tile_x=240)
def _(p):
    """The same without bosses, so that veranda brackets have a flat spandrel to stand on."""
    arch(p, False)


# ------------------------------------------------------------ rowak
ROWAK_H, ROWAK_D = 0.45, 0.60


def ledge(p, x0, x1, left=False, right=False):
    """Brick body under cement, red-oxide top with a rounded nose worn by sitters."""
    path = ([(x0, 0.05)] if left else []) + [(x0, -ROWAK_D + 0.03), (x1, -ROWAK_D + 0.03)] + ([(x1, 0.05)] if right else [])
    nf.sweep(p, path, [(-0.08, -0.12), (0.022, -0.12), (0.022, 0.085), (0.010, 0.095), (0.0, 0.10), (0.0, ROWAK_H - 0.04), (-0.08, ROWAK_H - 0.04)], "northfacade_dado", wear=0.004)
    nf.sweep(p, path, [(-0.14, ROWAK_H - 0.042), (0.020, ROWAK_H - 0.042), (0.030, ROWAK_H - 0.034), (0.033, ROWAK_H - 0.020), (0.027, ROWAK_H - 0.007), (0.010, ROWAK_H - 0.001), (-0.14, ROWAK_H)], "floor_oxide", wear=0.0025, smooth=50)
    p.box((x0 + (0.13 if left else 0), -ROWAK_D + 0.165, 0.0), (x1 - (0.13 if right else 0), 0.05, ROWAK_H - 0.0006), "floor_oxide", bevel=0.0, grain="x")


@piece("kit.northfacade.rowak_200", replaces="none: street ledge", tile_x=200)
def _(p):
    """The sitting ledge along the house front. 45 high, 60 deep; its body runs 12 cm below the footpath."""
    ledge(p, -1.0, 1.0)


@piece("kit.northfacade.rowak_end_left", replaces="none: street ledge end, 100 long")
def _(p):
    ledge(p, -0.5, 0.5, left=True)


@piece("kit.northfacade.rowak_end_right", replaces="none: street ledge end, 100 long")
def _(p):
    ledge(p, -0.5, 0.5, right=True)


@piece("kit.northfacade.rowak_steps", replaces="none: steps through the ledge to the house door")
def _(p):
    """120 wide: three 15 cm risers, treads 30; the top landing is level with the ledge, cheeks at both sides."""
    for i, (y0, z) in enumerate(((-1.20, 0.15), (-0.90, 0.30), (-0.60, 0.45))):
        y1 = 0.05 if i == 2 else y0 + 0.312
        x = 0.7165 if i == 2 else 0.6 - 0.004 * i              # the landing is as wide as the cheeks, so the door's threshold ends on it
        p.box((-x, y0 + 0.015, -0.12 + 0.002 * i), (x, y1, z - 0.034), "northfacade_dado", bevel=0.004, grain="x")
        nf.sweep(p, [(-x, 0), (x, 0)], [(-(y1 - y0), -0.036), (-0.012, -0.036), (0.0, -0.030), (0.003, -0.018), (-0.003, -0.006), (-0.018, 0.0), (-(y1 - y0), 0.002)], "floor_oxide", at=z, wear=0.0022, fade=False, smooth=50)
        nf.turn(p, p.objects[-1], Matrix.Translation((0, y0, 0)))
        ob = p.objects[-1]                                    # the middle of each tread is worn hollow
        for v in ob.data.vertices:
            if v.co.z > z - 0.012:
                v.co.z -= 0.006 * math.exp(-(v.co.x / 0.28) ** 2)
    for s in (-1, 1):
        p.extrude([(-0.565, -0.12), (-0.565, 0.440), (-0.60, 0.440), (-0.66, 0.448), (-1.16, 0.205), (-1.22, 0.19), (-1.22, -0.12)], 0.115, "northfacade_dado", plane="yz", at=s * 0.6615 - 0.0575, bevel=0.012)


# ------------------------------------------------------------ collapsible gate
def lattice_gate(p, half, h, groups, mat):
    """groups: (x of first picket, spacing, count, latch side). Double channel pickets joined by crossed flats on rivets."""
    for z0, z1 in ((0.0, 0.040), (h - 0.050, h)):             # runners
        if z0 == 0.0:
            p.box((-half, 0.020, -0.010), (half, 0.060, 0.004), "steel_worn_grey", bevel=0.002)
            for y in (0.024, 0.053):
                p.box((-half, y, 0.004), (half, y + 0.004, 0.018), "steel_worn_grey", bevel=0.001)
        else:
            nf.sweep(p, [(-half, 0.04), (half, 0.04)], [(-0.026, z0), (-0.026, z1), (0.026, z1), (0.026, z0), (0.020, z0), (0.020, z1 - 0.006), (-0.020, z1 - 0.006), (-0.020, z0)], "steel_worn_grey", smooth=30)
    for s in (-1, 1):
        p.box((s * half - 0.006, 0.006, 0.0), (s * half + 0.006, 0.075, h), mat, bevel=0.002)
    lo, hi = 0.030, h - 0.040
    levels = [(0.22, 0.86), (0.86, 1.50), (1.50, h - 0.22)]
    rivet, flats = None, {}                                   # modelled once, then copied
    for x0, sp, n, latch in groups:
        xs = [x0 + sp * i for i in range(n)]
        first = len(p.objects)
        for y in (0.022, 0.050):
            t = 0.010 if y < 0.04 else -0.010
            p.box((-0.010, y, lo), (0.010, y + 0.002, hi), mat, bevel=0.0006, segments=1, grain="z")
            for e in (-0.010, 0.008):
                p.box((e, min(y + 0.0021, y + t), lo), (e + 0.002, max(y, y + t), hi), mat, bevel=0.0005, segments=1, grain="z")
        for z in (lo + 0.012, hi - 0.012):
            p.cylinder((0, 0.026, z), (0, 0.049, z), 0.013, "steel_bare", sides=14)
        nf.place(p, first, [(x, 0, 0) for x in xs])
        for za, zb in levels:
            for i in range(n - 1):
                for k, (q, r) in enumerate((((xs[i], za), (xs[min(i + 2, n - 1)], None)), ((xs[i], zb), (xs[min(i + 2, n - 1)], None)))):
                    span = min(i + 2, n - 1) - i
                    zc = (za + zb) / 2
                    z_end = (zc if span == 1 else zb) if k == 0 else (zc if span == 1 else za)
                    y = 0.0335 + 0.0045 * k
                    key = (span, k, za)
                    if key in flats:
                        nf.clone(p, flats[key][0], (q[0] - flats[key][1], 0, 0))
                    else:
                        flats[key] = nf.bar(p, (q[0], y, q[1]), (r[0], y, z_end), 0.019, 0.0035, mat), q[0]
            for i, x in enumerate(xs):
                for z in ((za, zb, (za + zb) / 2)):
                    if rivet:
                        nf.clone(p, rivet[0], (x - rivet[1], 0, z - rivet[2]))
                    else:
                        rivet = p.cylinder((x, 0.0185, z), (x, 0.053, z), 0.0055, "steel_bare", sides=8, bevel=0.0), x, z
        x = xs[-1] if latch > 0 else xs[0]
        p.box((x - 0.013, 0.010, 0.95), (x + 0.013, 0.018, 1.20), mat, bevel=0.002)
        p.tube([(x, 0.014, 0.99), (x, -0.025, 0.99), (x, -0.025, 1.13), (x, 0.014, 1.13)], 0.006, mat, sides=10)


@piece("kit.northfacade.collapsible_gate_closed", replaces="none: stair or shop gate", **dict(opening=[180, 235, "rect"]))
def _(p):
    """180 x 235, runs from y = 0 to 7.5 cm behind the wall face; two leaves met in the middle with a hasp and lock."""
    lattice_gate(p, 0.90, 2.35, [(-0.875, 0.1065, 9, 1), (0.023, 0.1065, 9, -1)], "steel_worn_green")
    p.box((-0.040, 0.002, 1.07), (0.045, 0.008, 1.105), "steel_bare", bevel=0.0015)
    p.box((-0.024, -0.016, 1.015), (0.020, 0.0, 1.058), "brass", bevel=0.005, segments=3)
    p.tube([(-0.014, -0.008, 1.055), (-0.014, -0.008, 1.082), (0.010, -0.008, 1.082), (0.010, -0.008, 1.055)], 0.0036, "steel_bare", sides=8)


@piece("kit.northfacade.collapsible_gate_open", replaces="none: stair or shop gate, drawn back", **dict(opening=[180, 235, "rect"]))
def _(p):
    lattice_gate(p, 0.90, 2.35, [(-0.875, 0.034, 9, 1), (0.603, 0.034, 9, -1)], "steel_worn_green")


# ------------------------------------------------------------ quoins
def broken_end(p, a, z):
    """A cutter for the lost end of a block: a stepped, splintered line from the foot of its free end to its top edge, sloping inwards."""
    line, s = [(-a - 0.12, 0.060), (-a + 0.030, 0.074), (-a + 0.105, 0.088), (-a + 0.120, 0.146), (-a + 0.205, 0.166), (-a + 0.222, 0.158), (-a + 0.240, 0.226), (-a + 0.318, 0.246), (-a + 0.345, 0.330), (-a + 0.350, 0.42)], p.rng.random() * 40
    fine = []
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        n = max(1, int(math.dist((x0, z0), (x1, z1)) / 0.012))
        for i in range(n):
            u, v = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
            fine.append((u + 0.016 * noise.noise((v * 34, u * 34, s)) + 0.007 * noise.noise((v * 110, u * 110, s)), v + 0.016 * noise.noise((u * 34, v * 34, s + 9)) + 0.007 * noise.noise((u * 110, v * 110, s + 9))))
    q = [*fine, line[-1], (-a - 0.12, 0.42)]
    bm = bmesh.new()
    rings = []
    for y, k in ((-0.09, 0.022), (0.030, -0.008)):            # wider at the face, so the break slopes
        rings.append([bm.verts.new((u + k * (1 if i > 0 else 0), y, z + v - k)) for i, (u, v) in enumerate(q)])
    bm.faces.new(rings[0])
    bm.faces.new(rings[1][::-1])
    for i in range(len(q)):
        j = (i + 1) % len(q)
        bm.faces.new((rings[0][j], rings[0][i], rings[1][i], rings[1][j]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def quoin(p, angle, kind="a"):
    """Pivot: the corner itself at the foot. First wall runs to -X and faces -Y; the second turns back by the inside angle.
    a: knocked edges. b: one block recast in grey cement, the other with a lost corner. c: the end of a block gone, brick behind. d: sound."""
    d = math.radians(180 - angle)
    way = lambda a, b: [(-a, 0.0), (0.0, 0.0), (b * math.cos(d), b * math.sin(d))]
    for i, (a, b) in enumerate(((0.46, 0.27), (0.27, 0.46))):
        z = 0.300 * i
        grey = kind == "b" and i == 0
        ob = nf.sweep(p, way(a, b), [(-0.03, z + 0.004), (0.018, z + 0.004), (0.036, z + 0.022), (0.036, z + 0.278), (0.018, z + 0.296), (-0.03, z + 0.296)],
                      "northfacade_stucco_grey" if grey else "northfacade_dado" if kind == "d" and i else STUCCO, wear=0.0030 if grey else 0.0045, fade=False, smooth=25, bevel=0.004, step=0.05)
        if grey:                                              # its concrete shows board joints 75 cm apart: slide the block between two of them
            uv = ob.data.uv_layers.active.data
            low = min(q.uv[1] for q in uv)
            for q in uv:
                q.uv = (q.uv[0], q.uv[1] - low + 1.915)
        edge = [q * 0.034 / math.cos(d / 2) for q in (math.cos(d / 2 - math.pi / 2), math.sin(d / 2 - math.pi / 2))]      # on the arris
        lumps = []
        if kind == "a":
            lumps = [(edge[0], edge[1], z + p.rng.uniform(0.03, 0.27), 0.024), (-a, -0.036, z + p.rng.choice((0.02, 0.28)), 0.030), (-p.rng.uniform(0.05, a - 0.05), -0.036, z + 0.288, 0.020)]
        elif kind == "b" and i == 1:
            lumps = [(edge[0], edge[1], z + 0.275, 0.085), (edge[0], edge[1], z + 0.17, 0.045), (-a * 0.5, -0.036, z + 0.01, 0.022)]
        elif kind == "c" and i == 0:                          # its whole upper end broke away, down to the joint of a brick course here and there
            wear.cut(p, ob, [broken_end(p, a, z)], least=0.35)
        elif kind == "c":
            lumps = [(edge[0], edge[1], z + 0.02, 0.055), (-a, -0.036, z + 0.02, 0.05)]
        elif kind == "d":                                     # nearly whole, from another hand: only the arris is rubbed
            lumps = [(edge[0] * 1.25, edge[1] * 1.25, z + (0.20 if i else 0.09), 0.026), (-a + 0.02, -0.040, z + (0.03 if i else 0.27), 0.024)]
        if lumps:
            wear.cut(p, ob, [wear.lump(p.rng, q[:3], q[3]) for q in lumps], least=0.35)
        if kind == "c" and i == 0:                            # the brick corner that the block was cast on: the wall's own brick, courses level
            core = nf.sweep(p, way(a - 0.012, b - 0.012), [(-0.03, z + 0.006), (0.011, z + 0.006), (0.011, z + 0.294), (-0.03, z + 0.294)], "northfacade_brick_wall", wear=0.003, fade=False, bevel=0.003, smooth=30, step=0.04)
            for q in core.data.uv_layers.active.data:         # the sweep runs V along the path; courses need it upright
                q.uv = (q.uv[1], q.uv[0])
            wear.cut(p, core, [wear.lump(p.rng, (-a + p.rng.uniform(-0.02, 0.035), -0.011, z + 0.03 + 0.048 * k), p.rng.uniform(0.030, 0.052)) for k in range(6)], "northfacade_mortar", least=0.6)      # no straight end where it meets the plaster


for _angle in (90, 75):
    for _kind in "abcd":
        @piece(f"kit.northfacade.quoin_{_angle}_060" + ("" if _kind == "a" else "_" + _kind), replaces="none: corner blocks, stack every 60, mix a to d", tile_z=60, corner_deg=_angle)
        def _(p, angle=_angle, kind=_kind):
            quoin(p, angle, kind)
