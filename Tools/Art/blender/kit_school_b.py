"""Nabapara Vidyalaya, building and grounds: door, window, verandah, gate, flag post, dais, goal, tap, fan.

Sizes come from PerfectWorldSchoolCampusBlock.cpp, ...Gate.cpp and ...Grounds.cpp. Shared shapes live in kit_school_lib.py."""
import math

from mathutils import Matrix, Vector

from kit_school_lib import bolt, panel_front, pipe, rect, run, soft, strands
from pwkit import piece


# ------------------------------------------------------------ door and window
@piece("kit.school.door_school", replaces="door_leaf", front="outer face; hinge at the origin, leaf along +X")
def _(p):
    """130 x 230 x 4 framed and panelled leaf, painted, with a kicking plate, a long tower bolt and a ring latch."""
    w, h, t, m = 1.288, 2.290, 0.040, "school_door_paint"
    y0, y1 = -t / 2, t / 2
    a0, s = 0.006, 0.115
    for a, b in ((a0, a0 + s), (w / 2 - 0.05, w / 2 + 0.05), (w - s, w)):
        p.box((a, y0, 0.008), (b, y1, h), m, bevel=0.004, segments=3, grain="z")
    zs = ((0.008, 0.215), (0.86, 1.02), (1.56, 1.66), (h - 0.115, h))
    for lo, hi in zs:
        for a, b in ((a0 + s, w / 2 - 0.05), (w / 2 + 0.05, w - s)):
            p.box((a, y0 + 0.0006, lo), (b, y1 - 0.0006, hi), m, bevel=0.003, grain="x")
    for (_, lo), (hi, _) in zip(zs, zs[1:]):
        for a, b in ((a0 + s, w / 2 - 0.05), (w / 2 + 0.05, w - s)):
            p.box((a - 0.005, -0.008, lo - 0.005), (b + 0.005, 0.008, hi + 0.005), m, bevel=0.0, grain="z")
            p.box((a + 0.045, -0.015, lo + 0.045), (b - 0.045, 0.015, hi - 0.045), m, bevel=0.007, grain="z")
            for sy in (-1, 1):  # planted moulding round each panel
                y = sy * 0.0125
                for q in (((a, y - 0.004, lo), (a + 0.012, y + 0.004, hi)), ((b - 0.012, y - 0.004, lo), (b, y + 0.004, hi)),
                          ((a + 0.012, y - 0.004, lo), (b - 0.012, y + 0.004, lo + 0.012)), ((a + 0.012, y - 0.004, hi - 0.012), (b - 0.012, y + 0.004, hi))):
                    p.box(*q, m, bevel=0.0035)
    for sy in (-1, 1):
        a, b = sorted((sy * 0.0198, sy * 0.0215))
        p.box((0.035, a, 0.030), (w - 0.030, b, 0.190), "steel_bare", bevel=0.0006, segments=1, grain="x")
        for i in range(5):
            for z in (0.045, 0.175):
                bolt(p, (0.055 + i * (w - 0.105) / 4, sy * 0.0213, z), (0, sy, 0), "steel_bare", r=0.0045, h=0.0014)
    # Hinges: three butt hinges with their knuckles on the hinge line.
    for z in (0.25, 1.10, 1.95):
        for i in range(5):
            p.cylinder((0.0, 0.021, z + i * 0.030 + 0.0006), (0.0, 0.021, z + (i + 1) * 0.030 - 0.0006), 0.0075, "steel_bare", sides=14, bevel=0.0008)
        p.box((0.003, 0.0195, z), (0.058, 0.0222, z + 0.150), "steel_bare", bevel=0.0006, segments=1)
    # Aldrop outside, tower bolt inside, ring handles both sides.
    p.box((w - 0.36, -0.0245, 1.130), (w - 0.015, -0.0195, 1.170), "iron_dark", bevel=0.0015)
    p.cylinder((w - 0.40, -0.036, 1.150), (w + 0.004, -0.036, 1.150), 0.0085, "steel_bare", sides=14)
    for x in (w - 0.33, w - 0.05):
        p.box((x - 0.012, -0.048, 1.132), (x + 0.012, -0.024, 1.168), "iron_dark", bevel=0.004)
    pipe(p, [(w - 0.20, -0.040, 1.150), (w - 0.20, -0.058, 1.150), (w - 0.20, -0.058, 1.075)], 0.006, "steel_bare", bend=0.01, sides=8)
    p.box((w - 0.075, 0.0195, 1.72), (w - 0.035, 0.0235, 2.18), "steel_bare", bevel=0.001)
    p.cylinder((w - 0.055, 0.032, 1.70), (w - 0.055, 0.032, 2.282), 0.0065, "steel_bare", sides=12)
    for z in (1.76, 1.95, 2.13):
        p.box((w - 0.073, 0.022, z), (w - 0.037, 0.041, z + 0.022), "steel_bare", bevel=0.003)
    for sy in (-1, 1):
        x, z, y = w - 0.058, 0.955, sy * 0.021
        p.cylinder((x, y - sy * 0.002, z), (x, y + sy * 0.004, z), 0.026, "iron_dark", sides=24)
        p.cylinder((x, y, z), (x, y + sy * 0.018, z), 0.008, "iron_dark", sides=12)
        p.tube([(x + 0.036 * math.sin(k * math.tau / 22), y + sy * 0.013, z - 0.036 + 0.036 * math.cos(k * math.tau / 22)) for k in range(22)], 0.005, "iron_dark", sides=8, closed=True)


@piece("kit.school.door_frame_school", replaces="facade door jambs and head", front="architrave (verandah side)")
def _(p):
    """Clear opening 130 x 230 in a 30 cm wall: a plaster architrave to 150 x 238 outside, a painted lining in the reveal."""
    half, h = 0.65, 2.30
    for s in (-1, 1):
        a, b = sorted((s * half, s * (half + 0.10)))
        p.box((a, -0.050, 0.0), (b, 0.0, h + 0.004), "trim_light", bevel=0.006, segments=3, grain="z")
        a, b = sorted((s * (half + 0.012), s * (half + 0.062)))
        p.box((a, -0.060, 0.16), (b, -0.048, h + 0.004), "trim_light", bevel=0.005, segments=3, grain="z")
        a, b = sorted((s * (half - 0.004), s * (half + 0.105)))
        p.box((a, -0.060, 0.0), (b, 0.0, 0.17), "trim_light", bevel=0.008, segments=3, grain="z")
        a, b = sorted((s * (half - 0.016), s * (half + 0.003)))
        p.box((a, -0.030, 0.0), (b, 0.300, h - 0.0145), "school_door_paint", bevel=0.003, grain="z")
        a, b = sorted((s * (half - 0.030), s * (half - 0.014)))
        p.box((a, 0.205, 0.0), (b, 0.252, h - 0.028), "school_door_paint", bevel=0.003, grain="z")
        for z in (0.32, 1.18, 2.02):
            p.box((s * (half - 0.0175) - 0.0016, 0.258, z - 0.075), (s * (half - 0.0175) + 0.0016, 0.298, z + 0.075), "steel_bare", bevel=0.0005, segments=1)
    p.box((-half - 0.10, -0.050, h), (half + 0.10, 0.0, h + 0.076), "trim_light", bevel=0.006, segments=3, grain="x")
    p.box((-half - 0.112, -0.062, h + 0.056), (half + 0.112, 0.0, h + 0.080), "trim_light", bevel=0.006, segments=3, grain="x")
    p.box((-half + 0.0, -0.030, h - 0.016), (half - 0.0, 0.300, h + 0.003), "school_door_paint", bevel=0.003, grain="x")
    p.box((-half + 0.014, 0.205, h - 0.030), (half - 0.014, 0.252, h - 0.014), "school_door_paint", bevel=0.003, grain="x")


def school_shutter(p, x, y, z0, z1, w, yaw, hinge, first=True):
    """One leaf: fixed slats above, a solid panel below, battens behind. Hinged at (x, y), closing towards the opening."""
    m, made, s, t = "paint_shutter", [], (1 if hinge == "left" else -1), 0.030
    a, b = (0.0, w) if s > 0 else (-w, 0.0)
    q = 0.055
    made += [p.box((a, -t / 2, z0), (a + q, t / 2, z1), m, bevel=0.003, grain="z"), p.box((b - q, -t / 2, z0), (b, t / 2, z1), m, bevel=0.003, grain="z")]
    mid = z0 + (z1 - z0) * 0.36
    for lo, hi in ((z0, z0 + 0.075), (mid - 0.030, mid + 0.030), (z1 - 0.065, z1)):
        made.append(p.box((a + q, -t / 2 + 0.001, lo), (b - q, t / 2 - 0.001, hi), m, bevel=0.0025, grain="x"))
    made.append(p.box((a + q - 0.004, -0.006, z0 + 0.07), (b - q + 0.004, 0.006, mid - 0.026), m, bevel=0.0, grain="z"))
    made.append(p.box((a + q + 0.025, -0.012, z0 + 0.10), (b - q - 0.025, 0.012, mid - 0.055), m, bevel=0.006, grain="z"))
    lo, hi = mid + 0.030, z1 - 0.065
    n = int((hi - lo) / 0.036)
    for i in range(n):
        z = lo + (i + 0.5) * (hi - lo) / n
        made.append(p.box((a + q - 0.004, -0.021, z - 0.0035), (b - q + 0.004, 0.021, z + 0.0035), m, bevel=0.0015, segments=1, grain="x", rot=(38 + p.rng.uniform(-2, 2), 0, 0)))
    for z in (z0 + 0.12, z1 - 0.17):
        made.append(p.cylinder((0, 0, z), (0, 0, z + 0.075), 0.0075, "iron_dark", sides=12))
        made.append(p.box((min(0, s * 0.10), -t / 2 - 0.003, z + 0.022), (max(0, s * 0.10), -t / 2 + 0.001, z + 0.053), "iron_dark", bevel=0.001))
    p.move(made, (x, y, 0), rot_z=yaw)


@piece("kit.school.window_school", replaces="ScWindowSouth", front="verandah side")
def _(p):
    """Opening 200 x 130, pivot bottom centre on the wall plane. Four glazed casements behind an iron grille of square bars, and two
    pairs of folding wooden shutters laid back against the wall. All of it stands proud of the wall, which is solid."""
    half, h = 1.00, 1.30
    for s in (-1, 1):
        a, b = sorted((s * half, s * (half + 0.075)))
        p.box((a, -0.070, 0.0), (b, 0.0, h), "trim_light", bevel=0.006, segments=3, grain="z")
        a, b = sorted((s * half, s * (half - 0.050)))
        p.box((a, -0.055, 0.0), (b, 0.0, h), "paint_frame", bevel=0.003, grain="z")
    p.box((-half - 0.080, -0.076, h), (half + 0.080, 0.0, h + 0.065), "trim_light", bevel=0.007, segments=3, grain="x")
    run(p, soft([(0.0, -0.10), (-0.085, -0.10), (-0.085, -0.082), (-0.135, -0.070), (-0.135, -0.040), (-0.05, 0.0), (0.0, 0.0)], 0.005), -half - 0.12, half + 0.12, "trim_light")
    p.box((-half + 0.05, -0.055, h - 0.050), (half - 0.05, 0.0, h), "paint_frame", bevel=0.003, grain="x")
    p.box((-half + 0.05, -0.055, 0.0), (half - 0.05, 0.0, 0.045), "paint_frame", bevel=0.003, grain="x")
    p.box((-0.024, -0.058, 0.045), (0.024, 0.0, h - 0.050), "paint_frame", bevel=0.003, grain="z")
    # Casements: each leaf two panes high, one of them left a hand's width out of line.
    xs = (-half + 0.052, -0.4875, -0.026, 0.026, 0.4875, half - 0.052)
    for a, b in ((xs[0], xs[1] - 0.001), (xs[1] + 0.001, xs[2]), (xs[3], xs[4] - 0.001), (xs[4] + 0.001, xs[5])):
        q, z0, z1 = 0.038, 0.047, h - 0.052
        p.box((a, -0.036, z0), (a + q, -0.004, z1), "paint_frame", bevel=0.0025, grain="z")
        p.box((b - q, -0.036, z0), (b, -0.004, z1), "paint_frame", bevel=0.0025, grain="z")
        for lo, hi in ((z0, z0 + 0.055), (0.62, 0.645), (z1 - 0.042, z1)):
            p.box((a + q, -0.035, lo), (b - q, -0.005, hi), "paint_frame", bevel=0.0025, grain="x")
        p.box((a + q - 0.004, -0.019, z0 + 0.05), (b - q + 0.004, -0.015, z1 - 0.038), "glass_window", bevel=0.0)
        p.box((a + q, -0.012, z0 + 0.05), (b - q, -0.002, z1 - 0.038), "plastic_black", bevel=0.0)
    for x in (-0.4875, 0.4875):
        p.box((x - 0.011, -0.041, 0.56), (x + 0.011, -0.035, 0.68), "brass", bevel=0.001)
        pipe(p, [(x, -0.041, 0.62), (x, -0.052, 0.62), (x + 0.012, -0.052, 0.575)], 0.004, "brass", bend=0.006, sides=8)
    # The grille: square bars through two flat rails, set in the frame.
    n = 15
    for i in range(1, n):
        x = -half + 0.05 + (2 * half - 0.10) * i / n
        p.box((x - 0.006, -0.071, 0.040), (x + 0.006, -0.059, h - 0.045), "iron_dark", bevel=0.001, segments=1, grain="z", rot=(0, 0, 45))
    for z in (0.10, 0.43, 0.87, 1.20):
        p.box((-half + 0.02, -0.0685, z - 0.012), (half - 0.02, -0.0615, z + 0.012), "iron_dark", bevel=0.001, segments=1, grain="x")
        for x in (-half + 0.026, half - 0.026):
            p.box((x - 0.012, -0.0645, z - 0.020), (x + 0.012, -0.050, z + 0.020), "iron_dark", bevel=0.002)
            bolt(p, (x, -0.0680, z), (0, -1, 0), "iron_dark", r=0.007, h=0.005)
    for s, hinge in ((-1, "right"), (1, "left")):
        x = s * (half + 0.040)
        school_shutter(p, x, -0.098, 0.010, h - 0.006, 0.465, -s * p.rng.uniform(1.0, 2.5), hinge)
        school_shutter(p, x + s * 0.012, -0.136, 0.010, h - 0.006, 0.460, -s * p.rng.uniform(2.0, 4.5), hinge)
        for z in (0.17, h - 0.135):
            pipe(p, [(s * (half + 0.012), -0.066, z), (s * (half + 0.040), -0.098, z)], 0.007, "iron_dark", sides=8)


# ------------------------------------------------------------ verandah
@piece("kit.school.pillar_verandah", replaces="verandah.pillar, verandah.pillar_base", front="any")
def _(p):
    """40 x 40 x 330, base 48 x 48 x 30. Chamfered plaster shaft, a moulded neck, polished where shoulders rub."""
    def square(r, z0, z1, mat, c=0.0, bev=0.006):
        pts = [(-r + c, -r), (r - c, -r), (r, -r + c), (r, r - c), (r - c, r), (-r + c, r), (-r, r - c), (-r, -r + c)] if c else rect(-r, -r, r, r)
        p.extrude(pts, z1 - z0, mat, plane="xy", at=z0, bevel=bev)
    square(0.240, 0.0, 0.235, "plinth", bev=0.010)
    square(0.226, 0.232, 0.268, "plinth", bev=0.012)
    square(0.212, 0.265, 0.300, "plinth", bev=0.012)
    square(0.200, 0.297, 0.62, "trim_light", bev=0.009)
    square(0.200, 0.617, 2.86, "trim_light", c=0.030, bev=0.004)
    square(0.200, 2.857, 3.300, "trim_light", bev=0.006)
    for z, r, k in ((2.90, 0.214, 0.030), (2.93, 0.207, 0.020), (3.225, 0.210, 0.030), (3.255, 0.222, 0.0445)):
        square(r, z, z + k, "trim_light", bev=0.007)


@piece("kit.school.parapet_200", replaces="verandah.parapet and cap", front="outer face")
def _(p):
    """200 long, 25 thick, rail top at 100 (105 with nothing on it is the old cap line). Cast lattice between a kerb and a coping;
    the ends are plain so the next one joins. Pivot: floor, centred."""
    y = 0.125
    run(p, soft([(-y, 0.0), (y, 0.0), (y, 0.20), (-y, 0.20)], 0.006), -1.0, 1.0, "trim_light")
    run(p, soft([(-y - 0.012, 0.0), (-y + 0.02, 0.0), (-y + 0.02, 0.085), (-y - 0.012, 0.075)], 0.006), -1.0, 1.0, "plinth")
    run(p, soft([(-y - 0.010, 0.885), (y + 0.010, 0.885), (y + 0.010, 0.905), (y + 0.032, 0.925), (y + 0.032, 0.975), (0.02, 1.0), (-y - 0.032, 0.980), (-y - 0.032, 0.925), (-y - 0.010, 0.905)], 0.007), -1.0, 1.0, "trim_light")
    run(p, soft([(-y + 0.02, 0.845), (y - 0.02, 0.845), (y - 0.02, 0.89), (-y + 0.02, 0.89)], 0.005), -1.0, 1.0, "trim_light")
    # Two half piers at the ends make one whole pier with the neighbour; one pier stands in the middle.
    for a, b in ((-1.0, -0.89), (-0.11, 0.11), (0.89, 1.0)):
        run(p, rect(-y + 0.004, 0.195, y - 0.004, 0.850), a, b, "trim_light")
    # The lattice: open eyes and small lozenges between them, too small for a head.
    for x0, x1 in ((-0.89, -0.11), (0.11, 0.89)):
        holes, nx, nz = [], 6, 5
        dx, dz = (x1 - x0) / nx, 0.645 / nz
        for i in range(nx):
            for j in range(nz):
                cx, cz = x0 + dx * (i + 0.5), 0.2 + dz * (j + 0.5)
                holes.append([(cx + dx * 0.36 * math.copysign(abs(math.cos(t)) ** 1.25, math.cos(t)), cz + dz * 0.40 * math.copysign(abs(math.sin(t)) ** 1.25, math.sin(t))) for t in [k * math.tau / 12 for k in range(12)]])
        for i in range(1, nx):
            for j in range(1, nz):
                cx, cz, k = x0 + dx * i, 0.2 + dz * j, 0.016
                holes.append([(cx + k, cz), (cx, cz + k), (cx - k, cz), (cx, cz - k)])
        p.extrude(rect(x0 - 0.01, 0.19, x1 + 0.01, 0.855), 0.070, "trim_light", plane="xz", at=-0.035, bevel=0.004, holes=holes)


# ------------------------------------------------------------ gate
@piece("kit.school.gate_pillar", replaces="gate.pillar, cap, base, lamp", front="road side")
def _(p):
    """Shaft 100 x 60 x 330 on a 108 x 68 x 45 base, cap to 344, lamp to 380. Pivot: ground, centred on the shaft."""
    def block(hx, hy, z0, z1, mat, bev=0.008):
        p.box((-hx, -hy, z0), (hx, hy, z1), mat, bevel=bev, segments=3, grain="z")
    block(0.54, 0.34, 0.0, 0.40, "plinth", 0.010)
    block(0.522, 0.322, 0.398, 0.452, "plinth", 0.018)
    block(0.50, 0.30, 0.45, 3.235, "wall_cream", 0.010)
    # Sunk panel made by a raised border on the road and inner faces; one recess holds a dark letter slot.
    for s in (-1, 1):
        a, b = sorted((s * 0.298, s * 0.314))
        for q in ((-0.42, 0.60, -0.36, 3.02), (0.36, 0.60, 0.42, 3.02), (-0.36, 0.60, 0.36, 0.66), (-0.36, 2.96, 0.36, 3.02)):
            p.box((q[0], a, q[1]), (q[2], b, q[3]), "trim_light", bevel=0.005, segments=3, grain="z")
    block(0.525, 0.325, 3.10, 3.14, "trim_light", 0.012)
    block(0.515, 0.315, 3.232, 3.27, "trim_light", 0.010)
    block(0.545, 0.345, 3.268, 3.305, "trim_light", 0.014)
    p.box((-0.58, -0.38, 3.302), (0.58, 0.38, 3.395), "trim_light", bevel=0.014, segments=3, grain="x")
    p.box((-0.40, -0.26, 3.392), (0.40, 0.26, 3.442), "trim_light", bevel=0.020, segments=3, grain="x")
    # Lamp: a square lantern with a pyramid lid.
    p.box((-0.10, -0.10, 3.440), (0.10, 0.10, 3.462), "iron_dark", bevel=0.004)
    p.cylinder((0, 0, 3.470), (0, 0, 3.640), 0.050, "lamp_warm", radius_top=0.062, sides=24, bevel=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pipe(p, [(sx * 0.085, sy * 0.085, 3.455), (sx * 0.120, sy * 0.120, 3.675)], 0.0062, "iron_dark", sides=8)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ax = Vector((sy, sx, 0))
        for z, r in ((3.52, 0.094), (3.672, 0.118)):
            c = Vector((sx * r, sy * r, z))
            pipe(p, [c - ax * r, c + ax * r], 0.0042, "iron_dark", sides=8)
    p.lathe([(0.0, 3.800), (0.012, 3.796), (0.014, 3.782), (0.008, 3.768), (0.024, 3.752), (0.10, 3.715), (0.178, 3.690), (0.182, 3.680), (0.176, 3.676), (0.10, 3.698), (0.0, 3.704)], "iron_dark", sides=4, smooth=30)
    p.move(p.objects[-1], rot_z=45)
    # Conduit up the back to the lamp and the cast hinge blocks for the leaf on the inner edge.
    pipe(p, [(0.30, 0.318, 0.46), (0.30, 0.318, 3.09)], 0.011, "steel_bare", sides=10)
    for z in (0.9, 1.8, 2.7):
        p.box((0.280, 0.300, z), (0.320, 0.332, z + 0.018), "steel_bare", bevel=0.002)


@piece("kit.school.gate_leaf", replaces="gate.leaf_west, gate.leaf_east", front="road side; hinge at the origin, leaf along +X")
def _(p):
    """200 x 205 (feet 6 clear of the ground): tube frame, twisted-looking square bars with spear heads, scrolls, a sheet kick panel."""
    w, m, z0, z1 = 1.985, "iron_dark", 0.06, 1.90
    f = 0.022
    p.box((0.012, -f, z0), (0.012 + 2 * f, f, 1.98), m, bevel=0.004, segments=3, grain="z")
    p.box((w - 2 * f, -f, z0), (w, f, 1.98), m, bevel=0.004, segments=3, grain="z")
    for x in (0.012 + f, w - f):
        p.lathe([(0.0, 2.048), (0.012, 2.044), (0.022, 2.028), (0.020, 2.010), (0.010, 1.996), (0.026, 1.990), (0.026, 1.978), (0.0, 1.978)], m, sides=20, origin=(x, 0, 0))
    for a, b in ((z0, z0 + 0.044), (0.56, 0.595), (1.02, 1.05), (1.62, 1.65), (z1 - 0.035, z1)):
        p.box((0.050, -0.018, a), (w - 0.040, 0.018, b), m, bevel=0.003, grain="x")
    # Kick panel of folded sheet with a pressed diamond.
    p.box((0.054, -0.004, 0.100), (w - 0.042, 0.000, 0.562), "school_enamel_green", bevel=0.0, grain="x")
    cx = (w + 0.012) / 2
    for a, b in ((0.10, cx - 0.045), (cx + 0.045, w - 0.09)):
        c, hx = (a + b) / 2, (b - a) / 2
        for s in (-1, 1):
            y0, y1 = (-0.010, -0.0035) if s < 0 else (-0.0005, 0.006)
            p.extrude([(c - hx, 0.33), (c, 0.13), (c + hx, 0.33), (c, 0.53)], y1 - y0, "school_enamel_green", at=y0, bevel=0.003)
    n = 15
    for i in range(1, n):
        x = 0.05 + (w - 0.09) * i / n
        top = 1.975 + 0.050 * math.sin(math.pi * i / n) - (0.0 if i % 2 else 0.045)
        p.box((x - 0.007, -0.007, 0.590), (x + 0.007, 0.007, top - 0.05), m, bevel=0.0015, segments=1, grain="z")
        p.extrude([(x, top + 0.030), (x - 0.017, top - 0.028), (x - 0.007, top - 0.055), (x + 0.007, top - 0.055), (x + 0.017, top - 0.028)], 0.009, m, at=-0.0045, bevel=0.0025)
        p.lathe([(0.0, top - 0.050), (0.0125, top - 0.054), (0.0125, top - 0.064), (0.0, top - 0.068)], m, sides=12, origin=(x, 0, 0))
        # Between the middle rails every other gap carries a pair of scrolls, the others a ring.
        xc, gap = x - (w - 0.09) / n / 2, (w - 0.09) / n
        if i % 2 == 0:
            p.tube([(xc + gap * 0.42 * math.cos(t * math.tau / 20), 0, 1.76 + 0.052 * math.sin(t * math.tau / 20)) for t in range(20)], 0.0045, m, sides=8, closed=True)
            curl = [(math.radians(-90 - 570 * (1 - k / 26)), 0.016 + (gap * 0.43 - 0.016) * (k / 26) ** 0.8) for k in range(27)]
            top_half = [(q * math.cos(a), gap * 0.43 + q * math.sin(a)) for a, q in curl]  # an S-scroll touching both its bars
            whole = top_half + [(-a, -b) for a, b in reversed(top_half[:-1])]
            p.tube([(xc + a, 0, 1.335 + b * 2.0) for a, b in whole], 0.0045, m, sides=6)
    # Brace from the bottom hinge to the free top corner: flat bar behind the pickets.
    ang = math.degrees(math.atan2(1.02, w - 0.09))
    mid, lng = Vector((cx, 0.0235, 1.10)), math.hypot(1.02, w - 0.09)
    p.box((mid.x - lng / 2, 0.0190, mid.z - 0.015), (mid.x + lng / 2, 0.0250, mid.z + 0.015), m, bevel=0.0015, grain="x", rot=(0, -ang, 0))
    for z in (0.22, 1.72):  # strap hinges and pins
        p.box((0.002, -0.029, z - 0.022), (0.26, -0.0215, z + 0.022), m, bevel=0.002, grain="x")
        for x in (0.09, 0.16, 0.23):
            bolt(p, (x, -0.029, z), (0, -1, 0), m, r=0.009, h=0.005)
        p.cylinder((0.0, 0.0, z - 0.06), (0.0, 0.0, z + 0.06), 0.014, m, sides=16)
    # Latch, drop bolt, and a length of chain with a padlock.
    p.cylinder((w - 0.16, -0.038, 1.12), (w + 0.010, -0.038, 1.12), 0.009, "steel_bare", sides=12)
    for x in (w - 0.13, w - 0.03):
        p.box((x - 0.012, -0.052, 1.10), (x + 0.012, -0.018, 1.14), m, bevel=0.003)
    p.box((w - 0.16, -0.026, 1.085), (w - 0.005, -0.018, 1.155), m, bevel=0.002)
    pipe(p, [(w - 0.08, -0.036, 0.62), (w - 0.08, -0.036, 0.012)], 0.0095, "steel_bare", sides=12)
    pipe(p, [(w - 0.08, -0.036, 0.615), (w - 0.115, -0.036, 0.615), (w - 0.115, -0.036, 0.58)], 0.0075, "steel_bare", bend=0.012, sides=8)
    for z in (0.13, 0.50):
        p.box((w - 0.098, -0.050, z), (w - 0.062, -0.003, z + 0.025), m, bevel=0.003)


@piece("kit.school.name_board", replaces="gate.board", front="lettered face (sign_face)")
def _(p):
    """588 x 100 x 8 board over the gate: folded steel tray, a moulded rim and one flat sign_face panel (572 x 84) the game typesets."""
    p.box((-2.91, -0.055, 0.03), (2.91, 0.0, 0.97), "school_enamel_grey", bevel=0.004, grain="x")
    p.box((-2.865, -0.0615, 0.075), (2.865, -0.054, 0.925), "sign_face", bevel=0.0, grain="x")
    for a, b, c, d, g in ((-2.94, 2.94, 0.925, 1.0, "x"), (-2.94, 2.94, 0.0, 0.075, "x"), (-2.94, -2.865, 0.070, 0.930, "z"), (2.865, 2.94, 0.070, 0.930, "z")):
        p.box((a, -0.080, c), (b, -0.002, d), "paint_frame", bevel=0.010, segments=3, grain=g)
    for a, b, c, d in ((-2.862, 2.862, 0.905, 0.922), (-2.862, 2.862, 0.078, 0.095), (-2.862, -2.845, 0.095, 0.905), (2.845, 2.862, 0.095, 0.905)):
        p.box((a, -0.068, c), (b, -0.060, d), "brass", bevel=0.003)
    for i in range(7):
        for z in (0.0375, 0.9625):
            bolt(p, (-2.7 + 0.9 * i, -0.0795, z), (0, -1, 0), "brass", r=0.012, h=0.006)


# ------------------------------------------------------------ grounds
@piece("kit.school.flag_post", replaces="flag.plinth, flag.pole", front="steps all round")
def _(p):
    """Plinth 200 square, 20 and 40 high; tapered steel pole to 740 with a truck, a pulley, a cleat and the halyard. No flag: hang
    kit.school.flag_plain with its hoist at X +6, top at 730."""
    p.box((-1.0, -1.0, 0.0), (1.0, 1.0, 0.165), "wall_cream", bevel=0.010, segments=3)
    p.box((-1.002, -1.002, 0.160), (1.002, 1.002, 0.200), "floor_oxide", bevel=0.014, segments=4)
    p.box((-0.59, -0.59, 0.198), (0.59, 0.59, 0.362), "wall_cream", bevel=0.010, segments=3)
    p.box((-0.60, -0.60, 0.358), (0.60, 0.60, 0.400), "floor_oxide", bevel=0.014, segments=4)
    p.lathe([(0.0, 0.420), (0.118, 0.418), (0.124, 0.412), (0.124, 0.398), (0.0, 0.398)], "steel_bare", sides=40)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        p.cylinder((0.098 * math.cos(a), 0.098 * math.sin(a), 0.418), (0.098 * math.cos(a), 0.098 * math.sin(a), 0.438), 0.010, "steel_bare", sides=6)
        g = p.extrude([(0.055, 0.418), (0.112, 0.418), (0.058, 0.60)], 0.006, "steel_bare", at=-0.003, bevel=0.001)
        p.move(g, rot_z=math.degrees(a) + 45)
    # Three joined tubes, each thinner than the last, with collars.
    p.lathe([(0.0, 0.41), (0.060, 0.41), (0.060, 3.10), (0.064, 3.105), (0.064, 3.16), (0.050, 3.175), (0.050, 5.40), (0.054, 5.405), (0.054, 5.455), (0.040, 5.47),
             (0.036, 7.28), (0.048, 7.285), (0.048, 7.312), (0.020, 7.322), (0.014, 7.334), (0.030, 7.350), (0.035, 7.368), (0.028, 7.388), (0.0, 7.400)], "steel_bare", sides=28, smooth=35)
    p.box((0.036, -0.012, 7.225), (0.085, 0.012, 7.270), "steel_bare", bevel=0.004)
    p.cylinder((0.072, -0.016, 7.232), (0.072, 0.016, 7.232), 0.020, "steel_bare", sides=20)
    # The halyard: up one side and down the other to a horn cleat, with the spare turned round it.
    down = [(0.092 + 0.006 * math.sin(i / 14 * math.pi), 0.012, 7.23 - (7.23 - 1.50) * i / 14) for i in range(15)]
    up = [(0.052 + 0.020 * math.sin(i / 14 * math.pi), -0.030 * math.sin(i / 14 * math.pi) - 0.004, 1.50 + (7.23 - 1.50) * i / 14) for i in range(15)]
    p.tube(down, 0.0038, "school_net", sides=8)
    p.tube([(up[0][0] + 0.02, *up[0][1:])] + up[1:], 0.0038, "school_net", sides=8)
    p.box((0.056, -0.014, 1.42), (0.075, 0.014, 1.52), "steel_bare", bevel=0.003)
    pipe(p, [(0.092, 0, 1.37), (0.078, 0, 1.42), (0.078, 0, 1.52), (0.092, 0, 1.57)], 0.008, "steel_bare", bend=0.02, sides=10)
    turns = []
    for i in range(64):
        t = i / 63 * math.tau * 4
        turns.append((0.080 + 0.012 * math.cos(2 * t) + 0.002 * i / 63, 0.017 * math.sin(2 * t), 1.47 + 0.052 * math.sin(t)))
    p.tube(turns, 0.0038, "school_net", sides=6)


@piece("kit.school.flag_plain", replaces="flag cloth", front="hoist at the origin, fly along +X")
def _(p):
    """180 x 120 cloth moving in a light wind; clean and whole. One slot, school_flag; UV0 is 0..1.8 by 0..1.2 metres with the origin at
    the lower hoist corner, so the game can map the flag exactly. Pivot: lower end of the hoist."""
    def cloth(u, v):
        # Arc length is kept close to 1.8 m by shortening X where the cloth swings.
        a = 0.150 * u ** 0.75
        phase = 1.75 * math.tau * u - 1.5 * v + 0.3
        x = 1.745 * u - 0.012 * u * math.sin(2 * phase)
        y = a * math.sin(phase) + 0.040 * u ** 0.6 * math.sin(3.9 * math.tau * u + 3.4 * v) + 0.014 * math.sin(5.2 * v + 9 * u)
        droop = 0.045 * u * u * (1.0 + 0.3 * (1 - v)) + 0.010 * u * math.sin(math.tau * 1.75 * u)
        return (x + 0.012 * (1 - v) * u, y, 1.2 * v - droop)
    p.sheet(cloth, 72, 40, "school_flag", (1.8, 1.2), thickness=0.0016)
    # Hems and the hoist sleeve lie a millimetre proud on both faces; same slot, same mapping.
    for u0, u1, v0, v1, nu, nv in ((0.0, 0.020, 0.0, 1.0, 2, 40), (0.991, 1.0, 0.0, 1.0, 1, 40), (0.02, 0.991, 0.0, 0.012, 72, 1), (0.02, 0.991, 0.988, 1.0, 72, 1)):
        ob = p.sheet(lambda a, b: cloth(u0 + (u1 - u0) * a, v0 + (v1 - v0) * b), nu, nv, "school_flag", (1.8 * (u1 - u0), 1.2 * (v1 - v0)), thickness=0.0042)
        for d in ob.data.uv_layers.active.data:
            d.uv = (d.uv[0] + 1.8 * u0, d.uv[1] + 1.2 * v0)


@piece("kit.school.dais", replaces="assembly.dais", front="the side towards the pupils")
def _(p):
    """800 x 310, top at exactly 30: rendered brick sides, a red oxide floor cast in four bays with a rounded nosing."""
    p.box((-3.985, -1.535, 0.0), (3.985, 1.546, 0.262), "wall_cream", bevel=0.008, segments=3, grain="x")
    p.box((-3.992, -1.543, 0.0), (3.992, 1.55, 0.075), "plinth", bevel=0.008, segments=3, grain="x")
    for i in range(4):
        a = -4.0 + 2.0 * i
        p.box((a + (0.002 if i else 0), -1.39, 0.258), (a + 2.0 - (0.002 if i < 3 else 0), 1.55, 0.300), "floor_oxide", bevel=0.003, segments=2, grain="x")
    p.extrude(soft([(-1.55, 0.250), (-1.392, 0.250), (-1.392, 0.300), (-1.55, 0.300)], 0.018, 5), 8.0, "plinth", plane="yz", at=-4.0, bevel=0.0)
    # Two worn grip lines in the nosing and drain weeps along the front.
    for y in (-1.505, -1.475):
        p.box((-3.95, y - 0.004, 0.2985), (3.95, y + 0.004, 0.3012), "concrete", bevel=0.001, segments=1, grain="x")
    for i in range(5):
        x = -3.2 + 1.6 * i
        p.cylinder((x, -1.560, 0.13), (x, -1.52, 0.13), 0.016, "plastic_white", sides=16, bevel=0.002)


@piece("kit.school.lectern", replaces="assembly.lectern", front="the side towards the pupils; the speaker stands at +Y")
def _(p):
    """60 x 40 x 90 (lip at 90): a panelled wooden lectern with a sloping top, a shelf behind and a microphone socket."""
    p.box((-0.30, -0.20, 0.0), (0.30, 0.20, 0.050), "wood_dark", bevel=0.010, segments=3, grain="x")
    panel_front(p, -0.265, 0.265, 0.048, 0.835, -0.172, 1, "teak", depth=0.024, stile=0.080)
    for s in (-1, 1):
        a, b = sorted((s * 0.264, s * 0.240))
        p.extrude([(-0.149, 0.048), (0.170, 0.048), (0.170, 0.765), (-0.149, 0.842)], b - a, "teak", plane="yz", at=a, bevel=0.003)
    for z in (0.050, 0.42):
        p.box((-0.241, -0.148, z), (0.241, 0.155, z + 0.018), "teak", bevel=0.002, grain="x")
    top = [p.box((-0.30, -0.206, 0.0), (0.30, 0.206, 0.024), "teak", bevel=0.007, segments=3, grain="x"),
           p.box((-0.285, 0.176, 0.022), (0.285, 0.192, 0.040), "teak", bevel=0.004, segments=3, grain="x")]
    r = Matrix.Translation((0, 0, 0.822)) @ Matrix.Rotation(math.radians(-14), 4, "X")
    for ob in top:
        ob.data.transform(r)
    p.cylinder((0.21, -0.10, 0.862), (0.21, -0.10, 0.880), 0.014, "steel_bare", sides=18)
    p.lathe([(0.0, 0.0), (0.075, 0.0), (0.075, 0.005), (0.066, 0.008), (0.0, 0.008)], "brass", sides=40)
    for v in p.objects[-1].data.vertices:
        x, y, z = v.co
        v.co = (x, -0.1755 - z, 0.50 + y)
    p.objects[-1].data.update()


@piece("kit.school.goal_post", replaces="goal.*", front="the mouth")
def _(p):
    """Mouth 500 wide, 244 high to the top of the bar, 120 deep. Welded pipe frame and a hand-knotted net that hangs and sags.
    Pivot: ground, centred on the footprint; the posts stand at Y -54, the back bar at Y +60."""
    f, b, h, hw = -0.54, 0.585, 2.44, 2.50
    R = 0.055
    p.tube([(-hw, f, 0.0), (-hw, f, 1.2), (-hw, f, h - R), (0.0, f, h - R), (hw, f, h - R), (hw, f, 1.2), (hw, f, 0.0)], R, "paint_frame", sides=24)
    for s in (-1, 1):
        x = s * hw
        pipe(p, [(x, f, 0.030), (x, b, 0.030)], 0.022, "paint_frame", sides=14)
        pipe(p, [(x, f, h - 0.07), (x, f + 0.42, h - 0.10), (x, b, 0.035)], 0.018, "paint_frame", bend=0.18, sides=14)
        p.box((x - 0.10, f - 0.08, 0.0), (x + 0.10, f + 0.08, 0.012), "iron_dark", bevel=0.002)
        p.box((x - 0.03, b - 0.06, 0.0), (x + 0.03, b + 0.015, 0.016), "iron_dark", bevel=0.003)
    p.tube([(-hw, b, 0.030), (hw, b, 0.030)], 0.022, "paint_frame", sides=14)

    def back(u, v):  # u across, v from the bar (0) down to the ground (1); the net leans on nothing, so it bellies
        zz = [(f + 0.05, h - 0.055), (f + 0.42, h - 0.105), (b, 0.05)]
        t = v * 2.65
        if t < 0.37:
            k = t / 0.37
            y, z = zz[0][0] + (zz[1][0] - zz[0][0]) * k, zz[0][1] + (zz[1][1] - zz[0][1]) * k
        else:
            k = (t - 0.37) / 2.28
            y, z = zz[1][0] + (zz[2][0] - zz[1][0]) * k, zz[1][1] + (zz[2][1] - zz[1][1]) * k
        edge = min(1.0, 7 * min(u, 1 - u))
        sag = math.sin(math.pi * min(1, max(0, (t - 0.0) / 2.65))) ** 0.8 * edge
        tie = abs(math.sin(u * math.pi * 10)) * math.exp(-v * 16)
        return ((u - 0.5) * 2 * (hw - 0.01), y - 0.085 * sag + 0.012 * math.sin(17 * u + 5 * v) * sag, z - 0.075 * sag - 0.035 * tie)
    nu, nv = 40, 22
    lines = [[back(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)] + [[back(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
    # Side nets: a triangle between post, stay and ground pipe.
    for s in (-1, 1):
        def side(a, v, s=s):
            edge = back(0.0 if s < 0 else 1.0, v)
            y = f + 0.045 + (edge[1] - f - 0.045) * a
            return (edge[0] + s * 0.020 * math.sin(math.pi * a) * math.sin(math.pi * v), y, edge[2] - 0.03 * math.sin(math.pi * a) * (1 - v))
        for j in range(2, nv + 1):
            lines.append([side(k / 6, j / nv) for k in range(7)])
        for k in range(1, 7):
            lines.append([side(k / 7, j / nv) for j in range(2, nv + 1)])
    strands(p, lines, 0.0021, "school_net", sides=3)
    hooks = [[(x + 0.063 * math.cos(t * math.tau / 12) * 0.12, f + 0.060 * math.cos(t * math.tau / 12), h - R + 0.060 * math.sin(t * math.tau / 12)) for t in range(12)] for x in [-hw + 0.5 * k for k in range(1, 10)]]
    strands(p, hooks, 0.0035, "school_net", sides=5, closed=True)


@piece("kit.school.tap_trough", replaces="tap.*", front="the drinking side")
def _(p):
    """Trough 200 x 50 x 40, three brass bib taps on a pipe at 98 between two short pillars (105) standing behind at Y +30."""
    # The trough: a cast rim over tiled sides, hollow, sloping to a drain.
    for q in (((-1.0, -0.25), (1.0, -0.16)), ((-1.0, 0.16), (1.0, 0.25)), ((-1.0, -0.161), (-0.91, 0.161)), ((0.91, -0.161), (1.0, 0.161))):
        p.box((*q[0], 0.0), (*q[1], 0.375), "concrete", bevel=0.004, grain="x")
    p.extrude(soft(rect(-1.0, -0.25, 1.0, 0.25), 0.020), 0.034, "concrete", plane="xy", at=0.366, bevel=0.009, holes=[soft(rect(-0.905, -0.155, 0.905, 0.155), 0.030)])
    p.sheet(lambda u, v: (-0.915 + 1.83 * u, -0.165 + 0.33 * v, 0.245 - 0.020 * (1 - abs(2 * u - 1)) - 0.015 * math.sin(math.pi * v)), 16, 8, "ceramic", (1.83, 0.33), thickness=0.012)
    for y0, y1 in ((-0.1615, -0.154), (0.154, 0.1615)):
        for i in range(12):
            a = -0.905 + 1.81 * i / 12
            p.box((a + 0.001, y0, 0.225), (a + 1.81 / 12 - 0.001, y1, 0.366), "ceramic", bevel=0.0012, segments=1)
    p.lathe([(0.0, 0.213), (0.030, 0.2135), (0.036, 0.216), (0.036, 0.210), (0.0, 0.208)], "steel_bare", sides=28)
    for k in range(-2, 3):
        p.box((-0.022, k * 0.009 - 0.002, 0.2132), (0.022, k * 0.009 + 0.002, 0.2150), "iron_dark", bevel=0.0005, segments=1)
    # Glazed tiles on the front, two courses, one replaced in another white.
    for i in range(13):
        for j in range(2):
            a, z = -0.975 + 0.15 * i, 0.045 + 0.152 * j
            p.box((a + 0.001, -0.2565, z), (a + 0.149, -0.249, z + 0.150), "plastic_white" if (i, j) == (9, 0) else "ceramic", bevel=0.002, segments=2)
    for s in (-1, 1):
        p.box((s * 1.0 - 0.06, 0.24, 0.0), (s * 1.0 + 0.06, 0.36, 1.020), "wall_cream", bevel=0.008, segments=3, grain="z")
        p.box((s * 1.0 - 0.07, 0.23, 1.018), (s * 1.0 + 0.07, 0.37, 1.050), "trim_light", bevel=0.008, segments=3)
    p.tube([(-0.95, 0.30, 0.98), (0.95, 0.30, 0.98)], 0.0165, "steel_bare", sides=16)
    pipe(p, [(0.80, 0.30, 0.98), (0.80, 0.345, 0.98), (0.80, 0.345, 0.0)], 0.0135, "steel_bare", bend=0.03, sides=14)
    for i, x in enumerate((-0.70, 0.0, 0.70)):
        p.cylinder((x - 0.026, 0.30, 0.98), (x + 0.026, 0.30, 0.98), 0.0225, "steel_bare", sides=18, bevel=0.003)
        p.cylinder((x, 0.283, 0.98), (x, 0.262, 0.98), 0.0165, "brass", sides=6, bevel=0.002)
        pipe(p, [(x, 0.268, 0.98), (x, 0.180, 0.984), (x, 0.158, 0.915)], 0.0115, "brass", bend=0.035, sides=16)
        p.cylinder((x, 0.1575, 0.913), (x, 0.1545, 0.903), 0.0140, "brass", sides=18, bevel=0.0015)
        p.lathe([(0.0, 0.0), (0.016, 0.0), (0.0175, 0.010), (0.011, 0.020), (0.010, 0.034), (0.0, 0.034)], "brass", sides=20, origin=(x, 0.215, 0.985))
        turn = (12, -25, 60)[i]
        t = [p.box((-0.036, -0.0065, 0.0), (0.036, 0.0065, 0.008), "school_red", bevel=0.003, segments=3), p.lathe([(0.0, 0.012), (0.009, 0.011), (0.010, 0.0), (0.0, -0.001)], "school_red", sides=16)]
        p.move(t, (x, 0.215, 1.018), rot_z=turn)


# ------------------------------------------------------------ ceiling
@piece("kit.school.ceiling_fan_school", replaces="ScFan", front="pivot at the ceiling; hangs down to 46")
def _(p):
    """150 span, three pressed blades with a slight twist, a two-shell motor. Pivot: ceiling point, everything below it."""
    p.lathe([(0.0, 0.0), (0.052, 0.0), (0.054, -0.010), (0.045, -0.040), (0.022, -0.058), (0.0, -0.058)], "steel_cream", sides=36)
    p.cylinder((0, 0, -0.33), (0, 0, -0.02), 0.0125, "steel_cream", sides=20)
    p.lathe([(0.0, -0.275), (0.020, -0.275), (0.040, -0.300), (0.043, -0.345), (0.0, -0.345)], "steel_cream", sides=36)
    p.lathe([(0.0, -0.340), (0.045, -0.343), (0.098, -0.358), (0.116, -0.376), (0.119, -0.392), (0.119, -0.406), (0.114, -0.412), (0.108, -0.414), (0.108, -0.420), (0.114, -0.422),
             (0.111, -0.436), (0.090, -0.452), (0.045, -0.460), (0.0, -0.461)], "steel_cream", sides=56, smooth=32)
    p.lathe([(0.1192, -0.396), (0.1205, -0.399), (0.1192, -0.402)], "brass", sides=56)
    for k in range(3):
        parts = []
        # Blade iron, bolted to the motor and to the blade.
        parts.append(p.extrude([(0.095, -0.020), (0.150, -0.016), (0.200, -0.045), (0.232, -0.045), (0.232, 0.045), (0.200, 0.045), (0.150, 0.016), (0.095, 0.020)], 0.0035, "steel_cream", plane="xy", at=-0.4185, bevel=0.0010))
        for x, y in ((0.212, -0.028), (0.212, 0.028), (0.180, 0.0), (0.108, 0.0)):
            parts.append(bolt(p, (x, y, -0.4185), (0, 0, -1), "steel_bare", r=0.0065, h=0.004))

        def blade(u, v):
            wide = 0.108 + 0.030 * math.sin(math.pi * min(1.0, u * 1.15)) - 0.018 * u
            corner = 1.0 - 0.22 * max(0.0, (u - 0.94) / 0.06) ** 2 - 0.16 * max(0.0, (0.05 - u) / 0.05) ** 2
            y = (v - 0.5) * wide * corner
            tw = math.radians(11 - 5 * u)
            camber = -0.007 * (1 - (2 * v - 1) ** 2)
            return (0.170 + 0.578 * u, y * math.cos(tw), -0.4125 + y * math.sin(tw) - camber - 0.012 * u * u + 0.0045)
        parts.append(p.sheet(blade, 24, 8, "steel_cream", (0.578, 0.125), thickness=0.0014))
        p.move(parts, rot_z=20 + 120 * k + p.rng.uniform(-0.6, 0.6))
