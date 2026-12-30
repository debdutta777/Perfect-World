"""North facade family, part C: five cornices and parapets, roof shed, three water tanks, bamboo scaffold, split air conditioner and dish.
Imported by kit_northfacade.py, whose docstring lists sources and estimates.

Every cornice or parapet comes as _200 (tile), _corner_90 and _corner_75 (outside corners, 50 cm arms; pivot on the corner, first wall along -X,
the second turning back by the inside angle), _end_left, _end_right (50 long, pivot at the free end on the wall face) and _joint (covers a seam where
a 200 length was cut or stretched). Cornices: z = 0 is the underside, front to -Y. Parapets stand on the roof slab, 20 thick, into +Y."""
import math

import bpy
from mathutils import Matrix, Vector, noise

import kit_northfacade_lib as nf
from kit_northfacade_b import stucco_baluster, tin
from kit_northfacade_lib import MOSSY, RUST, STUCCO, arc
from kit_northfacade_wear import cut, knock, lump, moss_top
from pwkit import piece

ARM = 0.50
CHAJJA = [(-0.05, 0.0), (0.030, 0.0), (0.030, 0.050), (0.055, 0.068), (0.500, 0.068), (0.500, 0.078), (0.515, 0.078), (0.515, 0.062), (0.575, 0.062), (0.580, 0.070), (0.580, 0.130), (0.570, 0.138), (-0.05, 0.205)]
DENTIL = [(-0.05, 0.0), (0.020, 0.0), (0.024, 0.006), (0.024, 0.045), (0.034, 0.052), *[(0.034 + 0.040 * (1 - math.cos(t)), 0.055 + 0.040 * math.sin(t)) for t in [i * math.pi / 12 for i in range(1, 7)]],
          (0.080, 0.100), (0.080, 0.185), (0.098, 0.190), (0.112, 0.205), (0.122, 0.222), (0.215, 0.226), (0.215, 0.216), (0.232, 0.216), (0.236, 0.226), (0.236, 0.300), (0.244, 0.306),
          *[(0.246 + 0.062 * t, 0.312 + 0.070 * t - 0.012 * math.sin(2 * math.pi * t)) for t in [i / 8 for i in range(9)]], (0.314, 0.386), (0.314, 0.412), (0.306, 0.420), (-0.05, 0.450)]
BRACKET = [(-0.05, 0.0), (0.030, 0.0), (0.030, 0.026), (0.016, 0.036), (0.016, 0.285), (0.030, 0.300), (0.050, 0.312), (0.480, 0.318), (0.480, 0.306), (0.500, 0.306), (0.505, 0.318), (0.505, 0.372), (0.518, 0.380), (0.545, 0.420), (0.552, 0.426),
           (0.552, 0.448), (0.542, 0.456), (-0.05, 0.500)]


def old(p, ob, worn):
    """Mossy tops for every moulding; `worn` lists (x, r) where the lip broke down to the brick core."""
    if worn:
        lo, hi = min(v.co.y for v in ob.data.vertices), max(v.co.z for v in ob.data.vertices)
        cut(p, ob, [lump(p.rng, (x + dx, lo + 0.01 + abs(dx) * 0.3, hi - 0.07), r * k) for x, r in worn for dx, k in ((-r * 0.8, 0.8), (0.0, 1.0), (r * 0.9, 0.7))])
        knock(p, ob, 6, (0.012, 0.030), where=lambda v: abs(v.x) < 0.9)
    return moss_top(ob)


def dentil(p, path, wear=0.0025, worn=()):
    old(p, nf.sweep(p, path, DENTIL, STUCCO, wear=wear, smooth=32), worn)
    first = len(p.objects)
    p.box((-0.036, -0.122, 0.112), (0.036, -0.06, 0.196), STUCCO, bevel=0.004, segments=2)
    lost = (4, 5, 11) if worn else ()
    nf.place(p, first, [q for i, q in enumerate(nf.along(path, 0.125)) if i not in lost])


def bracketed(p, path, wear=0.0025, worn=()):
    old(p, nf.sweep(p, path, BRACKET, STUCCO, wear=wear, smooth=32), worn)
    first = len(p.objects)
    nf.console(p, 0.0, 0.319, reach=0.40, drop=0.27, width=0.13)
    nf.place(p, first, [q for i, q in enumerate(nf.along(path, 0.50)) if not worn or i != 2])
    first = len(p.objects)                                    # raised lozenge between the brackets
    p.extrude([(-0.105, 0.17), (0.0, 0.105), (0.105, 0.17), (0.0, 0.235)], 0.040, STUCCO, at=-0.032, bevel=0.006)
    spots = [(x, y, a) for x, y, a in nf.along(path, 0.50, phase=0.0)]
    spots = [q for q in spots if math.hypot(q[0], q[1]) > 0.02 and min(math.dist(q[:2], e) for e in (path[0], path[-1])) > 0.12]
    if spots:
        nf.place(p, first, spots)
    else:
        for ob in p.objects[first:]:
            ob.data.transform(Matrix.Translation((path[0][0] * 0.5, 0.02, 0)) @ Matrix.Scale(0.5, 4))


def chajja(p, path, wear=0.004, worn=()):
    old(p, nf.sweep(p, path, CHAJJA, "concrete_stained", wear=wear, smooth=30), worn)
    for x, r in worn:                                         # bare rusted bars where the lip fell off
        for y in (-0.555, -0.500):
            p.tube([(x - r * 3.4, y + 0.045, 0.100), (x - r * 1.7, y + 0.010, 0.094), (x - r, y - 0.004, 0.090), (x + r, y - 0.008, 0.088), (x + r * 1.7, y + 0.010, 0.094), (x + r * 3.4, y + 0.045, 0.100)], 0.005, RUST, sides=8)      # both ends deep in the sound slab


BASE = [(-0.20, 0.0), (0.012, 0.0), (0.020, 0.010), (0.020, 0.095), (0.0, 0.115), (-0.20, 0.115)]
COPING = [(-0.20, 0.800), (0.0, 0.800), (0.004, 0.812), (0.035, 0.826), (0.035, 0.820), (0.046, 0.820), (0.050, 0.826), (0.050, 0.885), (0.040, 0.900), (-0.02, 0.935), (-0.18, 0.930), (-0.240, 0.895), (-0.245, 0.830), (-0.235, 0.822)]
WALL = [(-0.20, 0.10), (0.0, 0.10), (0.0, 0.805), (-0.20, 0.805)]


def balustrade(p, path, wear=0.003, corner=False, worn=()):
    nf.sweep(p, path, BASE, STUCCO, wear=wear, fade=True)
    top = nf.sweep(p, path, COPING, MOSSY, wear=wear * 1.3, fade=True)
    if worn:
        old(p, top, worn)
    if corner:
        nf.sweep(p, path, WALL, STUCCO, wear=0.002, fade=True)
        return
    n = max(1, round(math.dist(*path) / 2.0))
    for i in range(n):
        x = path[0][0] + 2.0 * (i + 0.5)
        p.box((x - 0.13, -0.012, 0.112), (x + 0.13, 0.206, 0.803), STUCCO, bevel=0.008, segments=3, grain="z")
        p.box((x - 0.075, -0.022, 0.25), (x + 0.075, 0.05, 0.68), STUCCO, bevel=0.008, grain="z")
    xs = [x for x, _, _ in nf.along(path, 1 / 6)]
    first = len(p.objects)
    stucco_baluster(p, 0.692, r=1.08)
    spots = [(x, 0.10, 0) for x in xs if abs(x) > 0.20]
    nf.place(p, first, spots[:1] + spots[3:] if worn else spots, z=0.113)
    if worn:                                                  # two balusters fell: one gap closed with bricks, one stump left standing
        nf.brick_pier(p, spots[1][0] - 0.115, spots[1][0] + 0.115, 0.045, 0.155, 0.690, z=0.113)
        stub = p.lathe([(0.0, 0.0), (0.062, 0.0), (0.062, 0.043), (0.043, 0.054), (0.049, 0.071), (0.043, 0.086), (0.033, 0.103), (0.046, 0.140), (0.0, 0.150)], STUCCO, sides=22, origin=(spots[2][0] + 0.03, 0.10, 0.113))
        for v in stub.data.vertices:
            if v.co.z > 0.24:
                v.co.z += 0.05 * noise.noise(v.co * 30)


def jali_tile(p, s=0.30, t=0.075):
    """A pierced cement tile: four petals round a boss."""
    holes = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u, v = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        q = [u * (0.030 + 0.118 * i / 9) + v * (0.043 * math.sin(math.pi * i / 9) ** 0.8) for i in range(10)] + [u * (0.030 + 0.118 * i / 9) - v * (0.043 * math.sin(math.pi * i / 9) ** 0.8) for i in range(8, 0, -1)]
        holes.append([(x, z + s / 2) for x, z in q])
    for k in range(4):
        a = math.radians(90 * k)
        cx, cz = 0.098 * math.cos(a), 0.098 * math.sin(a)
        holes.append([(cx + 0.026 * math.cos(b), cz + s / 2 + 0.026 * math.sin(b)) for b in [2 * math.pi * i / 14 for i in range(14)]])
    b = s / 2 - 0.0015
    p.extrude([(-b, 0.0015), (b, 0.0015), (b, s - 0.0015), (-b, s - 0.0015)], t, STUCCO, at=0.062, bevel=0.0035, holes=holes)


def pierced(p, path, wear=0.003, corner=False, worn=()):
    nf.sweep(p, path, BASE, STUCCO, wear=wear)
    nf.sweep(p, path, COPING, MOSSY, wear=wear * 1.3)
    if corner:
        nf.sweep(p, path, WALL, STUCCO, wear=0.002)
        return
    low = [(a, 0.10 if b < 0.5 else 0.205) for a, b in WALL]
    nf.sweep(p, path, low, STUCCO, wear=0.002)
    for x in (path[0][0], path[1][0]):
        s = 1 if x == path[0][0] else -1
        a, b = sorted((x, x + s * 0.10))
        p.box((a, 0.0005, 0.20), (b, 0.1995, 0.803), STUCCO, bevel=0.0, grain="z")
    first = len(p.objects)
    jali_tile(p)
    n = round((path[1][0] - path[0][0] - 0.2) / 0.30)
    made = p.objects[first:]
    lost = 7 if n >= 6 else -1
    for i in range(n):
        for j in range(2):
            if i * 2 + j != lost and (i or j):
                nf.clone(p, made, (path[0][0] + 0.25 + 0.30 * i, 0, 0.203 + 0.30 * j))
    if lost >= 0:                                             # one tile was lost and bricked up
        x0, z0 = path[0][0] + 0.10 + 0.30 * (lost // 2), 0.203 + 0.30 * (lost % 2)
        for j in range(4):
            for a, b in (((0.004, 0.145), (0.155, 0.296)) if j % 2 else ((0.004, 0.225), (0.235, 0.296))):
                p.box((x0 + a, 0.058, z0 + 0.003 + j * 0.0745), (x0 + b, 0.140, z0 + 0.067 + j * 0.0745), "northfacade_brick_unit", bevel=0.005, grain="x")
        p.box((x0 + 0.002, 0.066, z0), (x0 + 0.298, 0.132, z0 + 0.297), "northfacade_mortar", bevel=0.0)
    nf.turn(p, made, Matrix.Translation((path[0][0] + 0.25, 0, 0.203)))


def corner_path(angle, arm=ARM):
    d = math.radians(180 - angle)
    return [(-arm, 0.0), (0.0, 0.0), (arm * math.cos(d), arm * math.sin(d))]


def register(name, run, parapet, prof=None):
    base = f"kit.northfacade.{name}"

    @piece(base + "_200", replaces="kit.facade.cornice_200, kit.facade.coping_200", tile_x=200)
    def _(p):
        run(p, [(-1.0, 0.0), (1.0, 0.0)])

    if name != "parapet_pierced":                             # that one already has a bricked-up tile
        @piece(base + "_200_worn", replaces="one in three or four of the plain lengths", tile_x=200)
        def _(p):
            run(p, [(-1.0, 0.0), (1.0, 0.0)], worn=((-0.34, 0.075), (0.42, 0.045)))

    for angle in (90, 75):
        @piece(f"{base}_corner_{angle}", corner_deg=angle, arm_cm=50)
        def _(p, angle=angle):
            path = corner_path(angle)
            if parapet:
                run(p, path, corner=True)
                half = math.radians(180 - angle) / 2
                m, d = Vector((math.sin(half), -math.cos(half))) / math.cos(half), Vector(path[2]).normalized()   # outward mitre, second wall
                n = Vector((d.y, -d.x))

                def pier(arm, out, back):
                    return [tuple(q) for q in (m * out, Vector((-arm, -out)), Vector((-arm, back)), m * -back, d * arm - n * back, d * arm + n * out)]
                p.extrude(pier(0.32, 0.024, 0.222), 0.972, STUCCO, plane="xy", at=0.0, bevel=0.009)
                p.extrude(pier(0.36, 0.070, 0.265), 0.062, STUCCO, plane="xy", at=0.966, bevel=0.014)
                c = m * -0.10
                p.lathe([(0.0, 1.022), (0.120, 1.022), (0.120, 1.050), (0.062, 1.066), (0.046, 1.090), (0.056, 1.104), (0.105, 1.135), (0.138, 1.185), (0.142, 1.235), (0.118, 1.292), (0.070, 1.325), (0.034, 1.345), (0.028, 1.375), (0.0, 1.395)], STUCCO, sides=32, origin=(c.x, c.y, 0))
            else:
                run(p, path)

    for side, s in (("left", 1), ("right", -1)):
        @piece(f"{base}_end_{side}", length_cm=50)
        def _(p, s=s):
            if parapet:
                run(p, [(0.0, 0.0), (0.5, 0.0)] if s > 0 else [(-0.5, 0.0), (0.0, 0.0)], corner=True)
                a, b = sorted((0.0, s * 0.28))
                p.box((a - 0.02, -0.020, 0.0), (b + 0.02, 0.225, 0.955), STUCCO, bevel=0.010, segments=3, grain="z")
                p.box((a - 0.05, -0.065, 0.950), (b + 0.05, 0.265, 1.025), STUCCO, bevel=0.016, segments=3, grain="x")
            else:
                back = 0.07                                   # deeper than the profile's back edge, or the return folds over itself
                run(p, [(0.0, back), (0.0, 0.0), (ARM, 0.0)] if s > 0 else [(-ARM, 0.0), (0.0, 0.0), (0.0, back)])

    @piece(base + "_joint", covers="seams between lengths")
    def _(p):
        if parapet:
            p.box((-0.15, -0.030, 0.0), (0.15, 0.230, 0.965), STUCCO, bevel=0.010, segments=3, grain="z")
            p.box((-0.10, -0.042, 0.18), (0.10, 0.05, 0.76), STUCCO, bevel=0.010, grain="z")
            p.box((-0.19, -0.072, 0.960), (0.19, 0.270, 1.035), STUCCO, bevel=0.016, segments=3, grain="x")
        else:
            grown = [(a if a < 0 else a + 0.012, b + (0.010 if b > prof[-2][1] - 0.02 else -0.006 if b == 0 else 0)) for a, b in prof]
            nf.sweep(p, [(-0.09, 0), (0.09, 0)], grown, "concrete_stained" if name == "cornice_chajja" else STUCCO, bevel=0.004, wear=0.002, fade=False, step=0.05)


register("cornice_dentil", dentil, False, DENTIL)
register("cornice_bracketed", bracketed, False, BRACKET)
register("cornice_chajja", chajja, False, CHAJJA)
register("parapet_balustrade", balustrade, True)
register("parapet_pierced", pierced, True)


# ------------------------------------------------------------ roof shed
@piece("kit.northfacade.roof_shed", replaces="AddRoof stair room, second roof object")
def _(p):
    """240 x 200, about 225 high: posts, patched tin walls, a plank door on strap hinges, weights on the roof. Pivot: floor centre."""
    a, b = 1.12, 0.92
    for x, y, h in ((-a, -b, 1.84), (0.12, -b, 1.84), (a, -b, 1.84), (-a, b, 2.10), (a, b, 2.10), (0.0, b, 2.10)):
        p.box((x - 0.038, y - 0.038, 0.0), (x + 0.038, y + 0.038, h), "wood_grey", bevel=0.006, rot=(0, p.rng.uniform(-0.7, 0.7), 0))
    for z in (0.30, 1.05, 1.80):
        p.box((0.12, -b - 0.055, z), (a, -b - 0.030, z + 0.06), "wood_grey", bevel=0.004)
        for s in (-1, 1):
            p.box((s * a - 0.0125 + s * 0.045, -b, z), (s * a + 0.0125 + s * 0.045, b, z + 0.06), "wood_grey", bevel=0.004, grain="y")
        p.box((-a, b + 0.030, z), (a, b + 0.055, z + 0.06), "wood_grey", bevel=0.004)
    for y, z in ((-b, 1.832), (0.0, 1.962), (b, 2.092)):
        p.box((-1.20, y - 0.03, z), (1.20, y + 0.03, z + 0.055), "wood_grey", bevel=0.005, grain="x")

    def upright(x0, x1, y, z0, z1, mat, face=0.0, tip=0.0):
        """A standing corrugated sheet in the x direction, then turned to its wall."""
        n = max(2, round((x1 - x0) / 0.076))
        k = p.rng.random() * 9
        ob = p.sheet(lambda u, v: (x0 + (x1 - x0) * u + tip * v, -0.008 * math.cos(2 * math.pi * n * u) - 0.010 * noise.noise((u * 3 + k, v * 2, 0)), z0 + (z1 - z0) * v + 0.02 * u * tip), n * 8, 6, mat, (x1 - x0, z1 - z0), thickness=0.0015, smooth=70)
        ob.data.transform(y @ Matrix.Rotation(math.radians(face), 4, "Z"))
    front, back = Matrix.Translation((0, -b - 0.068, 0)), Matrix.Translation((0, b + 0.068, 0))
    upright(0.14, 0.72, front, 0.02, 1.90, "facade_galvanised")
    upright(0.66, 1.18, Matrix.Translation((0, -b - 0.082, 0)), 0.05, 1.86, RUST, tip=0.012)
    left, right = Matrix.Translation((-a - 0.070, 0, 0)), Matrix.Translation((a + 0.070, 0, 0))
    for i, m in enumerate(("facade_galvanised", "sheet_rusted", "facade_galvanised")):
        upright(-0.98 + i * 0.65, -0.98 + i * 0.65 + 0.72, right, 0.02 + 0.01 * i, 1.90 + 0.06 * i, m, 90)
        upright(-0.98 + i * 0.65, -0.98 + i * 0.65 + 0.72, left, 0.02 + 0.01 * i, 1.98 - 0.04 * i, "sheet_rusted" if i == 0 else "facade_galvanised", -90)
        upright(-1.17 + i * 0.78, -1.17 + i * 0.78 + 0.86, back, 0.02, 2.10, m, 180)
    # Plank door, ajar.
    first = len(p.objects)
    for i in range(7):
        p.box((0.006 + i * 0.153, -0.012, 0.0 + p.rng.uniform(0, 0.012)), (0.006 + i * 0.153 + 0.149, 0.012, 1.78 + p.rng.uniform(-0.01, 0.01)), "planks_painted", bevel=0.003, grain="z")
    for z in (0.22, 1.50):
        p.box((0.02, 0.0125, z), (1.06, 0.036, z + 0.095), "wood_grey", bevel=0.004, grain="x")
        p.box((-0.01, -0.0165, z + 0.03), (0.42, -0.0125, z + 0.06), RUST, bevel=0.001)
    nf.bar(p, (0.06, 0.048, 0.32), (1.02, 0.048, 1.50), 0.09, 0.022, "wood_grey", bevel=0.004)
    p.tube([(0.98, -0.012, 0.92), (0.98, -0.055, 0.92), (0.98, -0.055, 1.04), (0.98, -0.012, 1.04)], 0.007, RUST, sides=8)
    nf.turn(p, p.objects[first:], Matrix.Translation((-a + 0.05, -b - 0.045, 0.03)) @ Matrix.Rotation(math.radians(-24), 4, "Z"))
    for i, m in enumerate(("facade_galvanised", RUST, "facade_galvanised")):
        x = -1.28 + i * 0.836
        tin(p, x, x + 0.912, -b - 0.30, b + 0.22, 1.885 + 0.004 * (i % 2), 2.215 + 0.004 * (i % 2), m)
    for x, y in ((-0.9, -0.6), (0.15, 0.55), (0.95, -0.45), (-0.4, 0.75)):   # bricks and a tyre hold it down
        z = 1.885 + (y + b + 0.30) / 2.36 * 0.33 + 0.004
        p.box((x - 0.12, y - 0.056, z), (x + 0.12, y + 0.056, z + 0.072), "northfacade_brick_unit", bevel=0.006, rot=(8, 0, p.rng.uniform(-40, 40)))
    first = len(p.objects)
    p.lathe([(0.19, -0.05), (0.27, -0.06), (0.305, -0.035), (0.31, 0.0), (0.305, 0.035), (0.27, 0.06), (0.19, 0.05), (0.205, 0.0), (0.19, -0.05)], "rubber", sides=36)
    nf.turn(p, p.objects[first:], Matrix.Translation((0.45, 0.0, 2.127)) @ Matrix.Rotation(math.radians(8), 4, "X"))


# ------------------------------------------------------------ water tanks
def into_roof(p, x, y, r=0.052):
    """The mortar collar where a pipe goes down through the roof."""
    p.lathe([(0.0, 0.0), (r, 0.0), (r * 0.94, 0.008), (r * 0.65, 0.013), (0.0, 0.013)], "northfacade_mortar", sides=20, origin=(x, y, 0.0))


def stand(p, x, y, h):
    for sx in (-1, 1):
        nf.brick_pier(p, sx * x - 0.12, sx * x + 0.12, -y, y, h)


@piece("kit.northfacade.tank_poly_1000", replaces="AddRoof tank")
def _(p):
    """Black moulded tank, 110 across and 122 high with a 45 cm lid, on brick walls and a slab. No maker's mark."""
    stand(p, 0.36, 0.55, 0.32)
    p.box((-0.62, -0.62, 0.32), (0.62, 0.62, 0.40), "concrete_stained", bevel=0.010, segments=3)
    prof, z = [(0.0, 0.0), (0.50, 0.0), (0.535, 0.025), (0.542, 0.07)], 0.10
    for i in range(6):
        prof += [(0.530, z), (0.530, z + 0.020), (0.550, z + 0.040), (0.550, z + 0.098), (0.530, z + 0.118)]
        z += 0.142
    prof += [(0.532, 0.965), (0.515, 1.005), (0.470, 1.045), (0.330, 1.095), (0.262, 1.110), (0.250, 1.120), (0.246, 1.165), (0.0, 1.166)]
    p.lathe([(r, h + 0.400) for r, h in prof], "tank_black", sides=64, smooth=40)
    p.lathe([(0.0, 1.622), (0.11, 1.619), (0.200, 1.606), (0.262, 1.590), (0.270, 1.578), (0.270, 1.530), (0.256, 1.528), (0.250, 1.545), (0.0, 1.546)], "tank_black", sides=48)
    for k in range(8):
        a = k * math.pi / 4
        p.box((-0.012, -0.012, 1.532), (0.012, 0.012, 1.582), "tank_black", bevel=0.004)
        p.objects[-1].data.transform(Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0.270, 0, 0)))
    for k in range(8):                                        # shoulder webs
        ob = p.extrude([(0.27, 1.50), (0.33, 1.490), (0.49, 1.436), (0.525, 1.400), (0.33, 1.470)], 0.022, "tank_black", at=-0.011, bevel=0.005)
        ob.data.transform(Matrix.Rotation(k * math.pi / 4 + 0.2, 4, "Z"))
    pipe = "plastic_white"
    p.cylinder((0.30, -0.44, 0.475), (0.30, -0.64, 0.475), 0.030, pipe, sides=20)
    p.tube([(0.30, -0.60, 0.475), (0.30, -0.70, 0.475), (0.30, -0.70, 0.05), (0.59, -0.70, 0.05), (0.612, -0.70, 0.043), (0.62, -0.70, 0.022), (0.62, -0.70, 0.001)], 0.021, pipe, sides=14)
    into_roof(p, 0.62, -0.70)
    p.box((0.265, -0.655, 0.45), (0.335, -0.628, 0.50), "brass", bevel=0.004)
    p.box((0.245, -0.690, 0.503), (0.355, -0.676, 0.515), "goods_red", bevel=0.003)
    p.cylinder((0.30, -0.683, 0.49), (0.30, -0.683, 0.505), 0.008, "brass", sides=10)
    p.tube([(-0.53, 0.0, 1.34), (-0.62, 0.0, 1.34), (-0.62, 0.0, 0.05), (-0.62, 0.60, 0.05), (-0.62, 0.614, 0.044), (-0.62, 0.62, 0.03), (-0.62, 0.62, 0.001)], 0.0135, "steel_bare", sides=12)
    into_roof(p, -0.62, 0.62, 0.038)
    p.tube([(-0.20, 0.50, 1.32), (-0.20, 0.62, 1.32), (-0.20, 0.62, 1.10)], 0.0135, pipe, sides=12)


@piece("kit.northfacade.tank_concrete", replaces="AddRoof tank on older flats")
def _(p):
    """Cast in place, 180 x 130 x 110 on brick piers: board marks, a wet foot, step irons and a steel hatch. Overall 170 high."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            nf.brick_pier(p, sx * 0.70 - 0.12, sx * 0.70 + 0.12, sy * 0.45 - 0.12, sy * 0.45 + 0.12, 0.46)
    p.box((-0.94, -0.69, 0.46), (0.94, 0.69, 0.58), "concrete_stained", bevel=0.012, segments=3, grain="x")
    z = 0.58
    for i in range(6):                                        # board-marked lifts, each a few millimetres off
        o = p.rng.uniform(-0.004, 0.004)
        p.box((-0.90 + o, -0.65 + o, z + 0.0015), (0.90 + o, 0.65 + o, z + 0.176), "concrete_stained", bevel=0.004, segments=1, grain="x", jitter=0.0)
        z += 0.176
    p.box((-0.885, -0.635, 0.60), (0.885, 0.635, z), "concrete_stained", bevel=0.0)
    p.box((-0.97, -0.72, z), (0.97, 0.72, z + 0.075), "concrete_stained", bevel=0.012, segments=3, grain="x")
    p.box((0.18, -0.38, z + 0.0745), (0.80, 0.24, z + 0.115), "concrete_stained", bevel=0.008)
    p.box((0.20, -0.36, z + 0.1155), (0.78, 0.22, z + 0.122), "steel_tread", bevel=0.002)
    for x in (0.32, 0.66):
        p.cylinder((x - 0.05, 0.235, z + 0.121), (x + 0.05, 0.235, z + 0.121), 0.012, RUST, sides=12)
    p.tube([(0.44, -0.28, z + 0.121), (0.44, -0.28, z + 0.155), (0.54, -0.28, z + 0.155), (0.54, -0.28, z + 0.121)], 0.007, RUST, sides=8)
    for i in range(4):
        zz = 0.70 + i * 0.27
        p.tube([(-0.62, -0.64, zz), (-0.62, -0.78, zz), (-0.61, -0.795, zz), (-0.33, -0.795, zz), (-0.32, -0.78, zz), (-0.32, -0.64, zz)], 0.009, RUST, sides=10)
    p.tube([(0.55, -0.64, 0.66), (0.55, -0.80, 0.66), (0.55, -0.80, 0.001)], 0.0215, "steel_worn_grey", sides=14)
    into_roof(p, 0.55, -0.80)
    p.cylinder((0.55, -0.80, 0.42), (0.55, -0.80, 0.50), 0.031, "brass", sides=16)
    p.box((0.50, -0.868, 0.455), (0.60, -0.856, 0.467), RUST, bevel=0.003)
    p.cylinder((0.55, -0.83, 0.461), (0.55, -0.858, 0.461), 0.007, "brass", sides=10)
    p.tube([(0.75, -0.64, 1.52), (0.75, -0.74, 1.52), (0.75, -0.76, 1.47)], 0.0165, "steel_worn_grey", sides=12)


@piece("kit.northfacade.tank_riveted_steel", replaces="AddRoof tank on old commercial houses")
def _(p):
    """Pressed steel plates, 122 cube, flanged and bolted, on rolled joists. Two plates dented, three replaced by other sheets."""
    mat, s, z0 = "steel_worn_grey", 0.61, 0.42
    stand(p, 0.42, 0.62, 0.2245)                              # the joists bed a few millimetres into the mortar
    for y in (-0.45, 0.0, 0.45):
        nf.sweep(p, [(-0.72, y), (0.72, y)], [(-0.045, 0.22), (0.045, 0.22), (0.045, 0.230), (0.004, 0.234), (0.004, 0.406), (0.045, 0.410), (0.045, 0.42), (-0.045, 0.42), (-0.045, 0.410), (-0.004, 0.406), (-0.004, 0.234), (-0.045, 0.230)], RUST, smooth=30)

    def plate(p, skin, dent=0.0):
        """A 61 cm plate facing -Y: a dished field, two pressed ridges from corner to corner, flanges and hexagon bolts."""
        a, k, h = 0.30, 0.225, 0.019
        rings = [(a, 0.0), (k + 0.034, 0.0), (k + 0.022, -h * 0.30), (k + 0.008, -h * 0.85), (k - 0.006, -h), (0.10, -h), (0.0, -h)]

        def pan(u, v):
            r, y = rings[min(len(rings) - 1, round(v * (len(rings) - 1)))]
            t = (u * 4) % 4
            side, f = int(t) % 4, 2 * (t - int(t)) - 1
            x, z = ((f, -1), (1, f), (-f, 1), (-1, -f))[side]
            if 0.05 < r < a - 0.01:                           # the pressed field has round corners
                q = max(abs(x), abs(z)) / (abs(x) ** 14 + abs(z) ** 14) ** (1 / 14)
                x, z = x * q, z * q
            y += dent * math.exp(-((x * r - 0.07) ** 2 + (z * r + 0.04) ** 2) / 0.012)
            return x * r, y, z * r
        p.sheet(pan, 32, len(rings) - 1, skin, (2.4, 0.3), smooth=30)
        ob = p.objects[-1]
        uv = ob.data.uv_layers[0].data                        # flat mapping with its own offset, so no two plates wear alike
        du, dv = p.rng.random() * 3, p.rng.random() * 3
        for loop in ob.data.loops:
            c = ob.data.vertices[loop.vertex_index].co
            uv[loop.index].uv = (c.x + du, c.z + dv)
        for s in (-1, 1):
            r = k - 0.010

            def ridge(u, v, s=s):
                t, q = 2 * u - 1, (2 * v - 1) * s             # along, across; the sign keeps both faces turned outwards
                end = min(1.0, (1 - abs(t)) / 0.10) ** 0.6
                x, z = r * t, r * t * s
                o = 0.030 * q * (0.45 + 0.55 * end)
                y = -h + 0.0015 - (0.0165 * end) * math.cos(q * math.pi / 2) ** 1.3 + dent * math.exp(-((x - 0.07) ** 2 + (z + 0.04) ** 2) / 0.012)
                return x - o * s * 0.707, y, z + o * 0.707
            p.sheet(ridge, 16, 8, skin, (0.62, 0.07), smooth=60)
        for q in p.objects[-3:]:
            if sum(f.normal.y * f.area for f in q.data.polygons) > 0:
                q.data.flip_normals()
        if edges:
            nf.clone(p, edges)
            return
        first = len(p.objects)
        for e in (-1, 1):
            p.box((-0.305, -0.022, e * 0.302 - 0.0035), (0.305, 0.004, e * 0.302 + 0.0035), RUST if e < 0 else mat, bevel=0.0)
            p.box((e * 0.302 - 0.0035, -0.0215, -0.2985), (e * 0.302 + 0.0035, 0.004, 0.2985), mat, bevel=0.0)
        for i in range(5):
            p.cylinder((-0.24 + i * 0.12, -0.013, -0.2985), (-0.24 + i * 0.12, -0.013, -0.2905), 0.0095, RUST, sides=6, bevel=0.0)
        kept = len(p.objects)
        nf.clone(p, p.objects[first:kept])
        edges.extend(p.objects[first:kept])                   # the first set stays at the origin until the end
        del p.objects[first:kept]
    edges = []
    for k in range(4):
        for i in (-1, 1):
            for j in (0, 1):
                first = len(p.objects)
                n = k * 4 + (i + 1) + j
                plate(p, {1: "facade_galvanised", 6: "sheet_rusted", 12: "facade_galvanised"}.get(n, mat), dent={2: 0.022, 9: 0.014}.get(n, 0.0))
                nf.turn(p, p.objects[first:], Matrix.Rotation(k * math.pi / 2, 4, "Z") @ Matrix.Translation((i * 0.305, -s, z0 + 0.305 + j * 0.61)))
    for ob in edges:
        bpy.data.objects.remove(ob)
    p.box((-0.60, -0.60, z0 + 0.002), (0.60, 0.60, z0 + 0.010), RUST, bevel=0.0)
    top = z0 + 1.222
    for i in range(3):                                        # loose cover sheets, one skewed
        p.box((-0.66 + i * 0.435, -0.65, top + 0.002 + 0.003 * i), (-0.66 + i * 0.435 + 0.46, 0.65, top + 0.0045 + 0.003 * i), "sheet_rusted" if i == 1 else mat, bevel=0.0008, rot=(0, 0, (0, 1.2, -3.0)[i]), grain="y")
    for x, y in ((-0.35, 0.3), (0.4, -0.3)):
        p.box((x - 0.115, y - 0.055, top + 0.0095), (x + 0.115, y + 0.055, top + 0.0815), "northfacade_brick_unit", bevel=0.006, rot=(0, 0, 20))
    p.tube([(0.30, -0.60, z0 + 0.10), (0.30, -0.74, z0 + 0.10), (0.30, -0.74, 0.05), (0.72, -0.74, 0.05), (0.742, -0.74, 0.043), (0.75, -0.74, 0.022), (0.75, -0.74, 0.001)], 0.0215, "steel_worn_grey", sides=14)
    into_roof(p, 0.75, -0.74)
    p.cylinder((0.30, -0.615, z0 + 0.10), (0.30, -0.645, z0 + 0.10), 0.045, RUST, sides=8, bevel=0.003)
    p.tube([(-0.5, 0.60, top - 0.10), (-0.5, 0.70, top - 0.10), (-0.5, 0.70, 0.001)], 0.0135, "steel_worn_grey", sides=12)
    into_roof(p, -0.5, 0.70, 0.038)


# ------------------------------------------------------------ bamboo scaffold
def bamboo(p, a, b, r0, r1, bend=0.02):
    """A culm: rings every 25-35 cm, a groove beside each, slight taper and bow. Hollow ends."""
    a, b = Vector(a), Vector(b)
    axis = b - a
    length = axis.length
    prof, z = [(r0 * 0.70, 0.03), (r0 * 0.72, 0.0), (r0, 0.0)], p.rng.uniform(0.06, 0.22)
    while z < length - 0.05:
        r = r0 + (r1 - r0) * z / length
        prof += [(r * 0.985, z - 0.045), (r * 0.955, z - 0.010), (r * 1.075, z - 0.003), (r * 1.085, z + 0.003), (r * 0.985, z + 0.012), (r, z + 0.05)]
        z += p.rng.uniform(0.25, 0.35)
    prof += [(r1, length), (r1 * 0.72, length), (r1 * 0.70, length - 0.03)]
    prof = [q for i, q in enumerate(prof) if i < 3 or i >= len(prof) - 3 or 0 < q[1] < length]
    ob = p.lathe(prof, "northfacade_bamboo", sides=14, smooth=50)
    k, d = p.rng.random() * 6.28, bend * p.rng.uniform(0.4, 1.0)
    for v in ob.data.vertices:
        s = math.sin(math.pi * v.co.z / length) * d
        v.co.x, v.co.y = v.co.x + math.cos(k) * s, v.co.y + math.sin(k) * s
    ob.data.transform(Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4())
    return ob


def lash(p, at, u, v, n, reach=0.060, deep=0.082):
    """Coir rope round two crossing poles; u and v are the pole directions, n points from one pole to the other."""
    at, u, v, n = Vector(at), Vector(u).normalized(), Vector(v).normalized(), Vector(n).normalized()
    for s in (-1, 1):
        d, side = (u + v * s).normalized(), (u - v * s).normalized()
        pts = []
        for i in range(43):
            t = i / 14 * 2 * math.pi
            c, e = math.cos(t), math.sin(t)
            pts.append(at + d * (reach * abs(c) ** 0.75 * math.copysign(1, c)) + n * (deep * abs(e) ** 0.75 * math.copysign(1, e)) + side * (-0.018 + 0.036 * i / 42) + Vector((0, 0, p.rng.uniform(-0.002, 0.002))))
        p.tube([tuple(q) for q in pts], 0.0052, "home_coir", sides=8)
    q = at + n * deep
    p.tube([tuple(q), tuple(q + Vector((0.03, 0, -0.05)) + n * 0.01), tuple(q + Vector((0.025, 0, -0.13)) + n * 0.005)], 0.0042, "home_coir", sides=6)


@piece("kit.northfacade.scaffold_bay_240", replaces="none: houses under repair", tile_x=240, tile_z=360)
def _(p):
    """Two rows of standards at 120, ledgers at 175 and 350, putlogs into the wall, a split-bamboo walk and one brace.
    Pivot: middle of the bay at the wall face; reaches 135 out. Stack every 360; add scaffold_end to close a run."""
    yo, yi, zs = -1.22, -0.30, (1.75, 3.48)
    for x in (-1.2, 0.0):
        for y in (yo, yi):
            bamboo(p, (x + p.rng.uniform(-0.02, 0.02), y, -0.02), (x + p.rng.uniform(-0.03, 0.03), y, 4.05), 0.044, 0.036)
    for z in zs:
        for y, s in ((yo, 1), (yi, 1)):
            bamboo(p, (-1.38, y + s * 0.080, z + p.rng.uniform(-0.02, 0.02)), (1.38, y + s * 0.080, z + p.rng.uniform(-0.03, 0.03)), 0.042, 0.034, 0.015)
            for x in (-1.2, 0.0):
                lash(p, (x, y + 0.040, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))
        for x in (-0.94, -0.30, 0.30, 0.94):
            bamboo(p, (x, yo - 0.12, z + 0.078), (x + p.rng.uniform(-0.03, 0.03), 0.02, z + 0.078), 0.034, 0.030, 0.008)
            lash(p, (x, yo + 0.080, z + 0.038), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.052, 0.076)
    bamboo(p, (-1.25, yo - 0.080, 0.25), (1.15, yo - 0.075, 3.62), 0.038, 0.030, 0.03)
    lash(p, (0.0, yo - 0.040, 2.0), (1, 0, 0.9), (0, 0, 1), (0, -1, 0))
    for z in zs[:1]:                                          # the walk: split culms laid side by side, two tied slats across
        for i in range(9):
            y = yo + 0.24 + i * 0.075
            x0, x1 = -1.22 - p.rng.uniform(0, 0.10), 1.22 + p.rng.uniform(0, 0.10)
            half = arc(0, 0, 0.036, 180, 0, 7) + arc(0, 0, 0.028, 0, 180, 7)
            w = p.rng.uniform(-0.006, 0.006)
            nf.sweep(p, [(x0, y + w), (x1, y - w)], [(a, b + z + 0.103) for a, b in half], "northfacade_bamboo", wear=0.006, fade=False, step=0.2, smooth=50)
    bamboo(p, (-1.36, yo + 0.075, 2.72), (1.36, yo + 0.078, 2.75), 0.034, 0.028, 0.02)
    for x in (-1.2, 0.0):
        lash(p, (x, yo + 0.038, 2.735), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.055, 0.074)


@piece("kit.northfacade.scaffold_end", replaces="none: closes a scaffold run", tile_z=360)
def _(p):
    """The last pair of standards with their lashings. Pivot: on the line of the standards at the wall face."""
    for y in (-1.22, -0.30):
        bamboo(p, (0, y, -0.02), (p.rng.uniform(-0.03, 0.03), y, 4.05), 0.044, 0.036)
        for z in (1.75, 3.48):
            lash(p, (0, y + 0.040, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))


# ------------------------------------------------------------ services
@piece("kit.northfacade.ac_split_outdoor", replaces="AddUpperFloors AcUnit")
def _(p):
    """Outdoor unit 78 x 54 x 25 on two angle brackets, wrapped copper lines and a drain hose. Pivot: bracket level, wall face."""
    enamel, y1, y0 = "northfacade_ac_enamel", -0.125, -0.375
    w = 0.39
    p.box((-w, y0 + 0.014, 0.036), (w, y1, 0.560), enamel, bevel=0.014, segments=3)
    p.box((-w - 0.004, y0 + 0.004, 0.545), (w + 0.004, y1 + 0.004, 0.576), enamel, bevel=0.010, segments=3)
    cx, cz, r = -0.105, 0.300, 0.218
    n = 40
    hole = nf.circle(cx, cz, r, n)
    p.extrude([(-w + 0.004, 0.040), (w - 0.004, 0.040), (w - 0.004, 0.542), (-w + 0.004, 0.542)], 0.0125, enamel, at=y0, bevel=0.0025, holes=[hole])
    p.lathe([(0.0, 0.0), (r + 0.006, 0.0), (r + 0.006, 0.0015), (0.0, 0.0015)], "plastic_black", sides=40)
    p.objects[-1].data.transform(Matrix.Translation((cx, y0 + 0.0138, cz)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    for k in range(3):                                        # fan blades just behind the guard
        ob = p.sheet(lambda u, v: ((0.045 + 0.155 * v) * math.cos(1.15 * u + 0.35 * v), -0.0065 + 0.006 * (u - 0.5), (0.045 + 0.155 * v) * math.sin(1.15 * u + 0.35 * v)), 10, 8, "steel_grey", (0.15, 0.15), thickness=0.0015)
        ob.data.transform(Matrix.Translation((cx, y0 + 0.0125, cz)) @ Matrix.Rotation(k * 2.094, 4, "Y"))
    for i in range(9):                                        # wire guard, dished a little
        q = 0.050 + i * 0.0215
        d = y0 - 0.004 - 0.014 * (1 - (q / 0.225) ** 2)
        p.tube([(cx + q * math.cos(2 * math.pi * k / 36), d, cz + q * math.sin(2 * math.pi * k / 36)) for k in range(36)], 0.0014, enamel, sides=6, closed=True)
    for k in range(12):
        a = k * math.pi / 6
        p.tube([(cx + q * math.cos(a), y0 - 0.0055 - 0.014 * (1 - (q / 0.225) ** 2), cz + q * math.sin(a)) for q in (0.04, 0.10, 0.16, 0.224)], 0.0017, enamel, sides=6)
    p.lathe([(0.0, 0.0), (0.046, 0.0), (0.046, 0.004), (0.036, 0.009), (0.0, 0.010)], enamel, sides=28)
    p.objects[-1].data.transform(Matrix.Translation((cx, y0 - 0.016, cz)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    for i in range(9):                                        # pressed louvres beside the fan
        p.box((0.165, y0 - 0.004, 0.10 + i * 0.046), (0.350, y0 + 0.004, 0.118 + i * 0.046), enamel, bevel=0.003, segments=1, rot=(-18, 0, 0))
    p.box((w + 0.0005, y0 + 0.050, 0.10), (w + 0.030, y1 - 0.02, 0.33), enamel, bevel=0.008, segments=3)
    for x in (-0.26, 0.26):
        for a, b in (((x - 0.018, -0.42, 0.0), (x + 0.018, 0.0, 0.004)), ((x + 0.0142, -0.42, -0.034), (x + 0.018, 0.0, 0.0005)), ((x - 0.018, -0.006, -0.36), (x + 0.018, 0.0, 0.0002)), ):
            p.box(a, b, "steel_worn_grey", bevel=0.001)
        p.tube([(x + 0.012, -0.385, -0.018), (x + 0.012, -0.006, -0.32)], 0.0085, "steel_worn_grey", sides=8)
        for y in (-0.33, -0.17):
            p.cylinder((x, y, 0.004), (x, y, 0.037), 0.020, "rubber", sides=16)
        nf.bolt(p, (x, -0.006, -0.10), 0.009, 0.007, "steel_bare")
        nf.bolt(p, (x, -0.006, -0.30), 0.009, 0.007, "steel_bare")
    for i, (r1, dz) in enumerate(((0.019, 0.0), (0.014, 0.055))):
        z = 0.15 + dz
        p.cylinder((w + 0.028, -0.26, z), (w + 0.055, -0.26, z), 0.0085, "brass", sides=8)
        p.tube([(w + 0.050, -0.26, z), (w + 0.085, -0.255, z), (w + 0.105 - i * 0.012, -0.20, z + 0.03), (w + 0.105 - i * 0.012, -0.055 - i * 0.02, z + 0.16), (w + 0.100 - i * 0.012, -0.040 - i * 0.02, 0.55), (w + 0.09 - i * 0.012, -0.030, 0.86), (w + 0.08, 0.03, 0.90)], r1, "northfacade_foam", sides=14)
        p.cylinder((w + 0.034, -0.26, z), (w + 0.056, -0.26, z), 0.0045, "northfacade_copper", sides=10)
    # Drain hose: clipped down the wall and turned out at the end, where it drips. Put a run-off stain under (4, -118) on the wall.
    p.tube([(-0.05, -0.24, 0.036), (-0.05, -0.24, -0.02), (-0.045, -0.17, -0.075), (-0.01, -0.05, -0.13), (0.015, -0.014, -0.20), (0.020, -0.013, -0.45), (0.030, -0.016, -0.62), (0.024, -0.013, -0.80), (0.034, -0.013, -1.06), (0.036, -0.022, -1.12), (0.038, -0.055, -1.160), (0.039, -0.070, -1.185)], 0.0085, "northfacade_hose", sides=10)
    for z, x in ((-0.24, 0.0165), (-0.62, 0.030), (-1.02, 0.0325)):
        p.tube([(x - 0.017, -0.001, z), (x - 0.0115, -0.013, z), (x - 0.006, -0.0235, z), (x + 0.006, -0.0235, z), (x + 0.0115, -0.013, z), (x + 0.017, -0.001, z)], 0.0022, "steel_worn_grey", sides=6)
        nf.bolt(p, (x + 0.021, 0.0, z), 0.005, 0.004, "steel_bare")
        p.box((x + 0.012, -0.0022, z - 0.006), (x + 0.030, 0.001, z + 0.006), "steel_worn_grey", bevel=0.0005)


def limp(points, cuts=5):
    """A cable has no corners: a curve through the points."""
    q = [Vector(a) for a in points]
    q = [q[0], *q, q[-1]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(cuts):
            t = i / cuts
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(v) for v in [*out, q[-1]]]


def dish(p, post):
    """60 x 65 offset dish on a bent arm, with feed and cable. post: radius of the tube it is clamped to, or 0 for a wall plate."""
    grey = "steel_grey"
    p.box((-0.045, -0.006, -0.10), (0.045, 0.0, 0.10), "steel_worn_grey", bevel=0.002)
    for z in (-0.07, 0.07):
        if post:                                              # U-bolts round the post, with a saddle plate behind
            c, r = post + 0.004, post + 0.006
            p.tube([(-r, -0.012, z), (-r, c, z), *[(-r * math.cos(t), c + r * math.sin(t), z) for t in [i * math.pi / 10 for i in range(1, 10)]], (r, c, z), (r, -0.012, z)], 0.004, "steel_bare", sides=8)
            for x in (-r, r):
                p.cylinder((x, -0.0125, z), (x, -0.006, z), 0.0085, "steel_bare", sides=6, bevel=0.0005)
        else:
            for x in (-0.026, 0.026):
                nf.bolt(p, (x, -0.006, z), 0.008, 0.006, "steel_bare")
    p.tube([(0, -0.004, 0.0), (0, -0.20, 0.0), (0, -0.235, 0.012), (0, -0.25, 0.045), (0, -0.25, 0.34)], 0.019, "steel_worn_grey", sides=18)
    first = len(p.objects)
    a, b, f = 0.30, 0.325, 0.36                               # half axes and focal length of the parent curve

    def bowl(u, v):
        t, r = 2 * math.pi * u, max(v, 0.004)
        x, z = a * r * math.cos(t), b * r * math.sin(t)
        rim = 0.006 * max(0.0, (v - 0.95) / 0.05)
        return x, (x * x + z * z) / (4 * f) * -1 + rim, z
    p.sheet(bowl, 56, 14, "steel_cream", (1.9, 0.33), thickness=0.0022, smooth=60)
    p.tube([(a * math.cos(2 * math.pi * k / 56), -(a * a * math.cos(2 * math.pi * k / 56) ** 2 + b * b * math.sin(2 * math.pi * k / 56) ** 2) / (4 * f) + 0.006, b * math.sin(2 * math.pi * k / 56)) for k in range(56)], 0.0035, "steel_cream", sides=8, closed=True)
    p.box((-0.055, 0.010, -0.10), (0.055, 0.016, 0.10), grey, bevel=0.002)
    for s in (-1, 1):
        p.box((s * 0.045 - 0.002, 0.014, -0.085), (s * 0.045 + 0.002, 0.095, 0.085), grey, bevel=0.001)
    p.tube([(0.0, 0.020, -0.09), (0.0, 0.006, -b - 0.015), (0.0, -0.10, -b - 0.045), (0.0, -0.40, -0.215)], 0.0105, grey, sides=12)
    tip = Vector((0, -0.40, -0.205))
    aim = (Vector((0, 0.0, 0.0)) - tip).normalized()
    p.cylinder(tip - aim * 0.075, tip + aim * 0.030, 0.0205, "plastic_white", sides=24, bevel=0.003)
    p.cylinder(tip + aim * 0.029, tip + aim * 0.058, 0.0290, "plastic_white", sides=28, bevel=0.004)
    p.cylinder(tip - aim * 0.02, tip + aim * 0.012, 0.0265, grey, sides=24)
    p.cylinder(tip - aim * 0.075, tip - aim * 0.092, 0.0055, "brass", sides=8)
    aimed = Matrix.Translation((0, -0.32, 0.26)) @ Matrix.Rotation(math.radians(-32), 4, "Z") @ Matrix.Rotation(math.radians(-28), 4, "X")
    nf.turn(p, p.objects[first:], aimed)
    for z in (0.215, 0.295):
        p.tube([(-0.045, -0.295, z), (-0.026, -0.240, z), (0.0, -0.226, z), (0.026, -0.240, z), (0.045, -0.295, z)], 0.0045, "steel_bare", sides=8)
    # The cable screws on behind the feed, turns down in a small loop and is strapped along the side of the arm.
    end, side = tip - aim * 0.088, b + 0.045
    path = [end, end - aim * 0.030, end - aim * 0.045 + Vector((0.006, 0.004, -0.022)), (0.012, -0.425, -0.262), (0.0145, -0.375, -0.232), (0.0145, -0.24, -0.300), (0.0145, -0.105, -side), (0.0145, -0.035, -side + 0.012)]
    feed = [*[tuple(aimed @ Vector(q)) for q in path], (-0.02, -0.30, -0.055), (0.026, -0.18, -0.040)]
    for t in (0.25, 0.75):
        p.box((-0.0125, -0.006, -0.0125), (0.0195, 0.006, 0.0125), "plastic_black", bevel=0.002)
        nf.turn(p, p.objects[-1], aimed @ Matrix.Translation((0, -0.375 + 0.27 * t, -0.2275 - 0.1395 * t)) @ Matrix.Rotation(math.radians(-27.3), 4, "X"))
    if post:                                                  # cable taped to the arm, then wound down the post
        c, r = post + 0.004, post + 0.004
        turns = [(math.sin(t) * r, c - math.cos(t) * r, -0.12 - 0.030 * t) for t in [i * 0.45 for i in range(22)]]
        p.tube([*limp([*feed, (0.012, -0.05, -0.075), turns[0]])[:-1], *turns], 0.0034, "wire_black", sides=8)
        for z in (-0.15, -0.38):
            p.tube([(math.cos(t) * (r + 0.001), c + math.sin(t) * (r + 0.001), z) for t in [i * math.pi / 8 for i in range(16)]], 0.0024, "plastic_black", sides=6, closed=True)
    else:                                                     # clipped to the wall, a drip loop, then through a sealed hole
        p.tube(limp([*feed, (0.030, -0.03, -0.06), (0.030, -0.006, -0.12), (0.028, -0.006, -0.24), (0.034, -0.012, -0.300), (0.050, -0.026, -0.318), (0.064, -0.020, -0.296), (0.066, 0.02, -0.285)]), 0.0034, "wire_black", sides=8)
        for z, x in ((-0.135, 0.030), (-0.215, 0.0285)):
            p.box((x - 0.009, -0.0105, z - 0.004), (x + 0.013, 0.001, z + 0.004), "plastic_white", bevel=0.002)
        p.lathe([(0.0, 0.0), (0.017, 0.0), (0.015, 0.005), (0.007, 0.008), (0.0, 0.008)], "plastic_black", sides=16)
        nf.turn(p, p.objects[-1], Matrix.Translation((0.066, 0.0, -0.285)) @ Matrix.Rotation(math.radians(90), 4, "X"))


@piece("kit.northfacade.dish_aerial", replaces="none: roof and wall clutter")
def _(p):
    """Pivot: wall plate centre on the wall face; points up and left. Needs 10 x 20 cm of solid wall and 32 cm below for the cable."""
    dish(p, 0.0)


@piece("kit.northfacade.dish_aerial_clamp", replaces="none: for a railing post or a mast", post_cm=4.4)
def _(p):
    """Pivot: front of a 44 mm post at the middle of the clamp; the post stands behind it, centred 2.6 cm into +Y."""
    dish(p, 0.022)
