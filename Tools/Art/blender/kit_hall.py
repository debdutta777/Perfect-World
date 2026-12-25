"""The awakening hall under the school: a calm government training facility. Dark matt composite, brushed steel, rubber, few lights.

Sizes come from PerfectWorldAwakeningLayoutShell.cpp and ...LayoutStations.cpp. Free-standing pieces: pivot on the floor, centred.
Movers and thin walls keep the game's axes (a 30 x 240 wall is thin along X). Floor panels: top at Z 0, body below. Ceiling pieces:
pivot on the ceiling plane, everything below it. Pads are read by a person standing at -Y. hall_signal is the only accent light."""
import math

from mathutils import Vector

from kit_school_lib import circle, pipe, rect, run, soft
from pwkit import piece

STEEL, DARK, PANEL, LIGHT, SIGNAL, RUBBER = "steel_bare", "hall_panel_dark", "hall_panel", "hall_panel_light", "hall_signal", "hall_rubber"


def socket(p, at, axis, mat=STEEL, r=0.007):
    """A flush security screw: a dished head with a dark socket."""
    a, n = Vector(at), Vector(axis)
    p.cylinder(a, a + n * 0.0016, r, mat, sides=14, bevel=0.0006)
    p.cylinder(a + n * 0.0012, a + n * 0.0019, r * 0.45, DARK, sides=6, bevel=0.0)


# ------------------------------------------------------------ the room, on a 200 grid
@piece("kit.hall.floor_panel_200", replaces="floor.panel, grid lines", front="any")
def _(p):
    """200 x 200, top at Z 0, 6 deep. Four composite tiles on a tray, ribbed grip inlays, a thin sunk signal line round the edge that
    meets the neighbour's."""
    p.box((-1.0, -1.0, -0.060), (1.0, 1.0, -0.012), DARK, bevel=0.0)
    for a in (-1, 1):  # half of an 8 mm light line on each side, 5 mm down
        x0, x1 = sorted((a * 1.0, a * 0.996))
        p.box((x0, -1.0, -0.013), (x1, 1.0, -0.005), SIGNAL, bevel=0.0)
        p.box((-0.996, x0, -0.013), (0.996, x1, -0.005), SIGNAL, bevel=0.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 0.0015, sx * 0.992))
            y0, y1 = sorted((sy * 0.0015, sy * 0.992))
            p.extrude(soft(rect(x0, y0, x1, y1), 0.012, 2), 0.013, PANEL, plane="xy", at=-0.013, bevel=0.0022)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            # Lifting sockets near the outer corners and the screws of the tray.
            q = (cx + sx * 0.40, cy + sy * 0.40)
            p.lathe([(0.0, 0.0006), (0.016, 0.0006), (0.018, 0.0002), (0.020, 0.0008), (0.022, 0.0), (0.0, -0.001)], STEEL, sides=24, origin=(*q, 0))
            for dx, dy in ((-0.45, -0.45), (0.45, -0.45), (-0.45, 0.45)):
                socket(p, (cx + sx * dx, cy + sy * dy, -0.0003), (0, 0, 1), r=0.006)
    # Low grip studs in the middle of each tile: felt under a shoe, invisible to the step height.
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(9):
                y = sy * 0.4965 - 0.24 + i * 0.06
                p.box((sx * 0.4965 - 0.27, y - 0.006, -0.002), (sx * 0.4965 + 0.27, y + 0.006, 0.0015), RUBBER, bevel=0.0014, segments=1, grain="x")


@piece("kit.hall.wall_panel_200x520", replaces="wall.*, accent.*", front="room side")
def _(p):
    """200 x 520, up to 9 proud of the wall. Kick plate, rubber rail at hand height, a thin signal line inside the old 200 to 212 band, tall upper
    panels with an air slot, and a cable tray. The ends are plain and join the next panel."""
    p.box((-1.0, -0.012, 0.0), (1.0, 0.0, 5.20), DARK, bevel=0.0, grain="z")
    p.box((-0.998, -0.036, 0.0), (0.998, -0.010, 0.160), STEEL, bevel=0.003, grain="x")
    g = 0.003
    for a, b, z0, z1, m, d in ((-1.0, 0.0, 0.170, 0.860, PANEL, 0.030), (0.0, 1.0, 0.170, 0.860, PANEL, 0.030), (-1.0, 1.0, 1.010, 1.970, PANEL, 0.030),
                               (-1.0, 0.0, 2.150, 3.55, PANEL, 0.030), (0.0, 1.0, 2.150, 3.55, PANEL, 0.030), (-1.0, 1.0, 3.56, 4.46, PANEL, 0.030)):
        p.box((a + g, -d, z0), (b - g, -0.010, z1), m, bevel=0.004, segments=2, grain="z")
        for x in (a + 0.05, b - 0.05):
            for z in (z0 + 0.05, z1 - 0.05):
                socket(p, (x, -d + 0.0004, z), (0, -1, 0), r=0.0065)
    # Rubber rail with steel edge strips.
    run(p, soft([(-0.010, 0.880), (-0.052, 0.880), (-0.066, 0.900), (-0.066, 0.970), (-0.052, 0.990), (-0.010, 0.990)], 0.008), -1.0, 1.0, RUBBER)
    for z in (0.868, 0.992):
        p.box((-1.0, -0.040, z), (1.0, -0.010, z + 0.011), STEEL, bevel=0.0015, segments=1, grain="x")
    # The signal channel: a steel lip above and below a sunk diffuser.
    p.box((-1.0, -0.024, 2.045), (1.0, -0.010, 2.075), SIGNAL, bevel=0.0, grain="x")
    for z0, z1 in ((1.975, 2.050), (2.070, 2.145)):
        p.box((-1.0, -0.042, z0), (1.0, -0.010, z1), DARK, bevel=0.003, grain="x")
    # Air slot.
    p.box((-0.9, -0.013, 4.50), (0.9, -0.011, 4.72), "plastic_black", bevel=0.0)
    for i in range(7):
        z = 4.505 + i * 0.030
        p.box((-0.90, -0.036, z), (0.90, -0.012, z + 0.0035), LIGHT, bevel=0.001, segments=1, grain="x", rot=(-32, 0, 0))
    for a, b, c, d in ((-0.997, 0.997, 4.475, 4.505), (-0.997, 0.997, 4.715, 4.750), (-0.997, -0.895, 4.500, 4.720), (0.895, 0.997, 4.500, 4.720)):
        p.box((a, -0.038, c), (b, -0.010, d), PANEL, bevel=0.003, grain="x")
    # Cable tray: a folded steel trough on brackets, six cables laid straight so they run on into the next panel.
    run(p, [(-0.030, 4.860), (-0.215, 4.860), (-0.215, 4.925), (-0.211, 4.925), (-0.211, 4.864), (-0.030, 4.864)], -1.0, 1.0, STEEL)
    for x in (-0.5, 0.5):
        p.box((x - 0.020, -0.225, 4.842), (x + 0.020, -0.012, 4.860), LIGHT, bevel=0.002)
        p.box((x - 0.020, -0.020, 4.80), (x + 0.020, -0.012, 4.98), LIGHT, bevel=0.002)
        p.box((x - 0.012, -0.212, 4.905), (x + 0.012, -0.040, 4.912), RUBBER, bevel=0.002)
    for i, (y, r, m) in enumerate(((-0.052, 0.013, "plastic_black"), (-0.080, 0.011, "plastic_black"), (-0.104, 0.009, LIGHT), (-0.127, 0.012, "plastic_black"), (-0.155, 0.014, "plastic_black"), (-0.184, 0.009, LIGHT))):
        p.tube([(-1.0, y, 4.864 + r), (1.0, y, 4.864 + r)], r, m, sides=12)
    p.box((-1.0, -0.034, 5.02), (1.0, -0.010, 5.199), PANEL, bevel=0.0, grain="x")


@piece("kit.hall.ceiling_panel_200", replaces="ceiling.panel", front="any; fins run along X")
def _(p):
    """200 x 200, hangs 12 below the ceiling plane. Acoustic fins either side of a service strip that takes light_strip_200 (along X)."""
    p.box((-1.0, -1.0, -0.020), (1.0, 1.0, 0.0), DARK, bevel=0.0)
    p.box((-0.998, -0.110, -0.055), (0.998, 0.110, -0.018), PANEL, bevel=0.004, grain="x")
    for s in (-1, 1):
        for i in range(8):
            y = s * (0.165 + i * 0.110)
            p.box((-0.997, y - 0.016, -0.120), (0.997, y + 0.016, -0.018), PANEL, bevel=0.005, segments=3, grain="x")
        for x in (-0.66, 0.66):
            a, b = sorted((s * 0.112, s * 0.985))
            p.box((x - 0.014, a, -0.046), (x + 0.014, b, -0.019), STEEL, bevel=0.002, grain="y")
    # One sprinkler head and one small sensor in the service strip.
    p.lathe([(0.0, -0.054), (0.030, -0.054), (0.032, -0.058), (0.020, -0.066), (0.009, -0.068), (0.009, -0.092), (0.024, -0.095), (0.024, -0.097), (0.0, -0.097)], STEEL, sides=24, origin=(0.86, 0.082, 0))
    p.lathe([(0.0, -0.054), (0.026, -0.054), (0.026, -0.062), (0.018, -0.072), (0.0, -0.076)], "plastic_white", sides=24, origin=(-0.86, 0.082, 0))


@piece("kit.hall.light_strip_200", replaces="point lights' fittings", front="any; along X")
def _(p):
    """200 x 12 x 7: an extruded housing with a sunk diffuser (lamp_cool). Pivot: top centre, on the surface it is fixed to."""
    run(p, soft([(-0.060, 0.0), (0.060, 0.0), (0.060, -0.050), (0.050, -0.066), (0.043, -0.066), (0.043, -0.054), (-0.043, -0.054), (-0.043, -0.066), (-0.050, -0.066), (-0.060, -0.050)], 0.003, 2), -0.992, 0.992, LIGHT)
    run(p, [(-0.0425, -0.050), (0.0425, -0.050), (0.0425, -0.0565)] + [(0.0425 * math.cos(math.pi * k / 12), -0.0565 - 0.006 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(-0.0425, -0.0565)], -0.985, 0.985, "lamp_cool")
    for s in (-1, 1):
        a, b = sorted((s * 0.984, s * 1.0))
        p.box((a, -0.062, -0.068), (b, 0.062, 0.0), PANEL, bevel=0.004, segments=3)
        socket(p, (s * 0.9995, 0.0, -0.030), (s, 0, 0), r=0.006)
    for x in (-0.5, 0.5):
        p.box((x - 0.012, -0.0445, -0.0665), (x + 0.012, 0.0445, -0.0600), LIGHT, bevel=0.0015)


@piece("kit.hall.barrier_post", replaces="*.barrier.post", front="any")
def _(p):
    """6 x 6 x 90. Rubber-sleeved steel tube on a low disc, one thin light ring under the cap."""
    p.lathe([(0.0, 0.0), (0.030, 0.0), (0.030, 0.006), (0.026, 0.012), (0.023, 0.050), (0.0, 0.050)], RUBBER, sides=32)
    p.lathe([(0.0, 0.040), (0.020, 0.040), (0.020, 0.300), (0.0, 0.300)], STEEL, sides=32)
    p.lathe([(0.0, 0.200), (0.0225, 0.200), (0.0245, 0.206), (0.0245, 0.780), (0.0225, 0.786), (0.0, 0.786)], RUBBER, sides=32)
    for z in (0.30, 0.42, 0.54, 0.66):
        p.lathe([(0.0244, z), (0.0258, z + 0.004), (0.0258, z + 0.010), (0.0244, z + 0.014)], RUBBER, sides=32)
    p.lathe([(0.0, 0.780), (0.020, 0.780), (0.020, 0.812), (0.0, 0.812)], STEEL, sides=32)
    p.lathe([(0.0, 0.810), (0.0225, 0.810), (0.0225, 0.820), (0.0, 0.820)], SIGNAL, sides=32)
    p.lathe([(0.0, 0.819), (0.027, 0.819), (0.030, 0.823), (0.030, 0.893), (0.026, 0.899), (0.018, 0.900), (0.0, 0.900)], LIGHT, sides=32)
    for a in (0, 90):  # sockets that take the rail
        p.box((-0.0312, -0.012, 0.846), (0.0312, 0.012, 0.878), DARK, bevel=0.002, rot=(0, 0, a))


@piece("kit.hall.barrier_rail_200", replaces="*.barrier.rail", front="any; along X")
def _(p):
    """200 long, rail at 84 to 90. A padded rail with a steel core and a hair-thin light line on both faces. Pivot: floor, centred."""
    prof = soft([(-0.018, 0.842), (0.018, 0.842), (0.022, 0.850), (0.022, 0.8645), (0.0195, 0.8655), (0.0195, 0.8695), (0.022, 0.8705), (0.022, 0.890), (0.016, 0.900), (-0.016, 0.900),
                 (-0.022, 0.890), (-0.022, 0.8705), (-0.0195, 0.8695), (-0.0195, 0.8655), (-0.022, 0.8645), (-0.022, 0.850)], 0.0025, 2)
    run(p, prof, -0.960, 0.960, RUBBER, smooth=50)
    p.box((-0.955, -0.0205, 0.8658), (0.955, 0.0205, 0.8692), SIGNAL, bevel=0.0)
    for s in (-1, 1):
        a, b = sorted((s * 0.955, s * 0.985))
        p.box((a, -0.024, 0.840), (b, 0.024, 0.902), LIGHT, bevel=0.005, segments=3)
        a, b = sorted((s * 0.980, s * 1.0))
        p.box((a, -0.010, 0.850), (b, 0.010, 0.876), STEEL, bevel=0.002)


# ------------------------------------------------------------ consoles
@piece("kit.hall.console", replaces="s*.console.*", front="reading face; the game's text floats 3.5 in front of it")
def _(p):
    """248 x 68 x 126. A plain dark reading face for the situation text, steel ends with grab bars, real keys and dials on top."""
    p.box((-1.17, -0.255, 0.0), (1.17, 0.27, 0.085), RUBBER, bevel=0.006, segments=3, grain="x")
    p.box((-1.20, -0.285, 0.080), (1.20, 0.300, 1.185), PANEL, bevel=0.010, segments=3, grain="x")
    # The reading face: one matt sheet in a shallow steel frame, a seam line of light at its foot.
    p.box((-1.120, -0.2925, 0.190), (1.120, -0.284, 1.120), DARK, bevel=0.002, grain="x")
    for a, b, c, d, g in ((-1.140, 1.140, 1.118, 1.138, "x"), (-1.140, 1.140, 0.172, 0.192, "x"), (-1.140, -1.120, 0.190, 1.120, "z"), (1.120, 1.140, 0.190, 1.120, "z")):
        p.box((a, -0.300, c), (b, -0.284, d), STEEL, bevel=0.003, grain=g)
    p.box((-1.10, -0.2885, 0.128), (1.10, -0.284, 0.138), SIGNAL, bevel=0.0)
    for s in (-1, 1):
        x = s * 1.20
        for k in range(9):
            a, b = sorted((x - s * 0.004, x + s * 0.0035))
            p.box((a, -0.17, 0.22 + k * 0.030), (b, 0.18, 0.232 + k * 0.030), DARK, bevel=0.0012, segments=1, grain="y")
        pipe(p, [(x - s * 0.01, -0.19, 0.93), (x + s * 0.030, -0.19, 0.93), (x + s * 0.030, 0.19, 0.93), (x - s * 0.01, 0.19, 0.93)], 0.0095, STEEL, bend=0.025, sides=14)
    # The top: a thick slab with a soft nose; the deck slopes a hair to the reader.
    p.extrude(soft([(-0.340, 1.200), (-0.325, 1.186), (0.340, 1.186), (0.340, 1.250), (-0.300, 1.250), (-0.340, 1.232)], 0.012, 4), 2.48, LIGHT, plane="yz", at=-1.24, bevel=0.005)
    p.box((-1.02, -0.215, 1.2465), (1.02, 0.225, 1.2515), DARK, bevel=0.002, grain="x")
    top = 1.2512
    for i in range(3):  # three wide choice keys, each with a different raised mark to match the pads
        x = -0.72 + i * 0.24
        p.box((x - 0.085, -0.150, top - 0.002), (x + 0.085, 0.010, top + 0.0068), LIGHT, bevel=0.004, segments=3)
        c, z0, z1 = (x, -0.070), top + 0.006, top + 0.0088
        if i == 0:
            p.box((x - 0.030, -0.077, z0), (x + 0.030, -0.063, z1), "hall_tactile", bevel=0.0012); p.box((x - 0.007, -0.100, z0), (x + 0.007, -0.0775, z1), "hall_tactile", bevel=0.0012); p.box((x - 0.007, -0.0625, z0), (x + 0.007, -0.040, z1), "hall_tactile", bevel=0.0012)
        elif i == 1:
            p.extrude(rect(x - 0.030, -0.100, x + 0.030, -0.040), z1 - z0, "hall_tactile", plane="xy", at=z0, bevel=0.0010, holes=[rect(x - 0.018, -0.088, x + 0.018, -0.052)])
        else:
            for q in (-0.018, 0.018):
                p.box((x + q - 0.006, -0.102, z0), (x + q + 0.006, -0.038, z1), "hall_tactile", bevel=0.0012)
        p.box((x - 0.03, 0.045, top - 0.001), (x + 0.03, 0.053, top + 0.0016), SIGNAL, bevel=0.0008, segments=1)
    p.box((-0.16, -0.170, top - 0.001), (0.48, 0.170, top + 0.0022), "plastic_black", bevel=0.0015)
    p.box((-0.145, -0.155, top + 0.0018), (0.465, 0.155, top + 0.0030), "hall_screen", bevel=0.0)
    for x in (0.62, 0.78):
        p.lathe([(0.0, 0.0), (0.048, 0.0), (0.048, 0.0024), (0.0, 0.0024)], STEEL, sides=36, origin=(x, -0.05, top))
        p.lathe([(0.0, 0.0024), (0.034, 0.0024), (0.0325, 0.0085), (0.0, 0.0088)], LIGHT, sides=36, origin=(x, -0.05, top))
        p.box((x - 0.002, -0.048, top + 0.0086), (x + 0.002, -0.022, top + 0.0094), "hall_tactile", bevel=0.0004, segments=1, rot=(0, 0, 25 if x < 0.7 else -40), pivot=(x, -0.05, top))
    for i in range(4):
        for j in range(2):
            p.box((0.60 + i * 0.062, 0.070 + j * 0.055, top - 0.001), (0.65 + i * 0.062, 0.112 + j * 0.055, top + 0.0062), PANEL if (i + j) % 3 else LIGHT, bevel=0.0025)
    for x in (-1.10, 1.10):
        for y in (-0.22, 0.25):
            socket(p, (x, y, 1.2496), (0, 0, 1), r=0.009)


@piece("kit.hall.kiosk", replaces="terminal.*", front="screen; the game's text floats in front of it")
def _(p):
    """156 x 56 x 122. The entry terminal on the forecourt: a composite portal round a dark screen (110 x 52, from 50 to 102), a shelf
    with a grab rail, a round reader, louvres below."""
    p.box((-0.70, -0.215, 0.0), (0.70, 0.26, 0.070), RUBBER, bevel=0.005, segments=3, grain="x")
    p.box((-0.705, -0.235, 0.065), (0.705, 0.275, 1.110), DARK, bevel=0.006, segments=3, grain="z")
    # The portal: two cheeks and a head with rounded outer corners, cut as one ring, faced with a steel edge band.
    ring = soft([(-0.78, 0.0), (-0.695, 0.0), (-0.695, 1.105), (0.695, 1.105), (0.695, 0.0), (0.78, 0.0), (0.78, 1.22), (-0.78, 1.22)], 0.028, 5)
    ring = [(a, max(b, 0.0)) for a, b in ring]
    p.extrude(ring, 0.540, PANEL, plane="xz", at=-0.262, bevel=0.005)
    band = [(-0.768, 0.02), (-0.752, 0.02), (-0.752, 1.192), (0.752, 1.192), (0.752, 0.02), (0.768, 0.02), (0.768, 1.208), (-0.768, 1.208)]
    p.extrude(band, 0.024, STEEL, plane="xz", at=-0.278, bevel=0.003)
    for a, b, c, d in ((-0.694, -0.688, 0.10, 1.098), (0.688, 0.694, 0.10, 1.098), (-0.688, 0.688, 1.092, 1.098)):
        p.box((a, -0.242, c), (b, -0.233, d), SIGNAL, bevel=0.0)
    # Screen: a steel surround, a gasket and dark glass.
    p.box((-0.605, -0.252, 0.455), (0.605, -0.233, 1.065), STEEL, bevel=0.007, segments=3, grain="x")
    p.box((-0.580, -0.258, 0.475), (0.580, -0.246, 1.045), RUBBER, bevel=0.005, segments=3, grain="x")
    p.box((-0.550, -0.2605, 0.500), (0.550, -0.256, 1.020), "hall_screen", bevel=0.001, segments=1)
    # Two flush service doors with a finger gap, a round card reader between them on its own plate, vents low on the left door.
    for s in (-1, 1):
        a, b = sorted((s * 0.150, s * 0.655))
        p.box((a, -0.247, 0.105), (b, -0.233, 0.420), PANEL, bevel=0.004, segments=3, grain="x")
        socket(p, (s * 0.190, -0.2465, 0.385), (0, -1, 0), r=0.009)
        for k in range(5):
            p.box((a + 0.09, -0.2482, 0.140 + k * 0.020), (b - 0.09, -0.2460, 0.149 + k * 0.020), "plastic_black", bevel=0.0008, segments=1, grain="x")
    p.box((-0.135, -0.250, 0.105), (0.135, -0.233, 0.420), STEEL, bevel=0.005, segments=3, grain="z")
    dial = [p.lathe([(0.0, 0.0), (0.070, 0.0), (0.070, 0.006), (0.062, 0.012), (0.056, 0.012), (0.054, 0.007), (0.0, 0.007)], DARK, sides=44),
            p.lathe([(0.0, 0.006), (0.050, 0.006), (0.048, 0.0105), (0.0, 0.0115)], "hall_tactile", sides=44),
            p.lathe([(0.0515, 0.0065), (0.0515, 0.0085), (0.0535, 0.0085), (0.0535, 0.0065)], SIGNAL, sides=44)]
    for ob in dial:
        for v in ob.data.vertices:
            x, y, z = v.co
            v.co = (x, -0.249 - z, 0.275 + y)
        ob.data.update()
    # A grab rail for tired or unsteady hands.
    pipe(p, [(-0.56, -0.240, 0.438), (-0.56, -0.268, 0.438), (0.56, -0.268, 0.438), (0.56, -0.240, 0.438)], 0.0105, STEEL, bend=0.02, sides=14)
    p.box((-0.60, 0.274, 0.20), (0.60, 0.280, 1.0), DARK, bevel=0.002, grain="x")


# ------------------------------------------------------------ pads
def pad(p, shapes):
    """The common plate: rubber foot, steel tray, a soft composite plate at 4, then the raised mark up to 6 (2 cm: read by a foot)."""
    p.extrude(soft(rect(-0.200, -0.200, 0.200, 0.200), 0.030, 4), 0.008, RUBBER, plane="xy", at=0.0, bevel=0.001)
    p.extrude(soft(rect(-0.210, -0.210, 0.210, 0.210), 0.034, 5), 0.024, STEEL, plane="xy", at=0.007, bevel=0.004, holes=[soft(rect(-0.197, -0.197, 0.197, 0.197), 0.024, 5)])
    p.extrude(soft(rect(-0.1955, -0.1955, 0.1955, 0.1955), 0.023, 5), 0.032, "hall_pad", plane="xy", at=0.008, bevel=0.005)
    p.box((-0.060, -0.2115, 0.0125), (0.060, -0.209, 0.0175), SIGNAL, bevel=0.0)
    for k in range(4):
        socket(p, (0.176 * (1 if k in (0, 3) else -1), 0.176 * (1 if k < 2 else -1), 0.0394), (0, 0, 1), r=0.0075)
    for outline, holes in shapes:
        p.extrude(outline, 0.022, "hall_tactile", plane="xy", at=0.038, bevel=0.0045, holes=holes)


def dot(x, y, r, n=28):
    return (circle(x, y, r, n), ())


@piece("kit.hall.pad_a", shape="Plus", front="the reader stands at -Y")
def _(p):
    a, b = 0.130, 0.032
    pad(p, [(soft([(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)], 0.008), ())])


@piece("kit.hall.pad_b", shape="Frame", front="the reader stands at -Y")
def _(p):
    pad(p, [(soft(rect(-0.150, -0.150, 0.150, 0.150), 0.010), [soft(rect(-0.098, -0.098, 0.098, 0.098), 0.006)])])


@piece("kit.hall.pad_c", shape="Bars", front="the reader stands at -Y")
def _(p):
    pad(p, [(soft(rect(s * 0.080 - 0.032, -0.142, s * 0.080 + 0.032, 0.142), 0.010), ()) for s in (-1, 1)])


@piece("kit.hall.pad_d", shape="Tee", front="the reader stands at -Y")
def _(p):
    pad(p, [(soft([(-0.145, 0.070), (-0.034, 0.070), (-0.034, -0.140), (0.034, -0.140), (0.034, 0.070), (0.145, 0.070), (0.145, 0.138), (-0.145, 0.138)], 0.009), ())])


@piece("kit.hall.pad_e", shape="Arrow", front="the reader stands at -Y; the point is away from the reader")
def _(p):
    pad(p, [(soft([(-0.032, -0.150), (0.032, -0.150), (0.032, 0.015), (0.120, 0.015), (0.0, 0.155), (-0.120, 0.015), (-0.032, 0.015)], 0.008), ())])


@piece("kit.hall.pad_f", shape="Back", front="the reader stands at -Y; a hook that turns back towards the reader")
def _(p):
    r1, r0, cx, cy = 0.104, 0.046, 0.030, 0.040
    arc_out = [(cx + r1 * math.cos(math.pi * k / 16), cy + r1 * math.sin(math.pi * k / 16)) for k in range(17)]
    arc_in = [(cx + r0 * math.cos(math.pi * k / 16), cy + r0 * math.sin(math.pi * k / 16)) for k in range(16, -1, -1)]
    left = cx - (r0 + r1) / 2
    pts = [(cx + r1, -0.150)] + arc_out + [(cx - r1, -0.030), (left - 0.078, -0.030), (left, -0.145), (left + 0.078, -0.030), (cx - r0, -0.030)] + arc_in + [(cx + r0, -0.150)]
    # The head's right barb and the straight leg would touch: trim the barb.
    pts = [(min(a, 0.052) if abs(b + 0.030) < 1e-6 and a > cx - r0 + 1e-6 else a, b) for a, b in pts]
    pad(p, [(pts, ())])


@piece("kit.hall.pad_g", shape="Dots", front="the reader stands at -Y")
def _(p):
    pad(p, [dot(x, 0.0, 0.039) for x in (-0.120, 0.0, 0.120)])


@piece("kit.hall.pad_h", shape="Ring", front="the reader stands at -Y")
def _(p):
    pad(p, [(circle(0, 0, 0.150, 48), [circle(0, 0, 0.102, 40)]), dot(0, 0, 0.040)])


# ------------------------------------------------------------ movers
@piece("kit.hall.platform_moving", replaces="mover.s1.primary", front="long side")
def _(p):
    """240 x 150, top at 12. A steel tray with a ribbed rubber deck, yellow nosings, a light line under the lip, guide shoes below."""
    p.extrude(soft(rect(-1.165, -0.715, 1.165, 0.715), 0.05, 5), 0.070, DARK, plane="xy", at=0.018, bevel=0.004)
    p.extrude(soft(rect(-1.20, -0.75, 1.20, 0.75), 0.07, 6), 0.038, STEEL, plane="xy", at=0.080, bevel=0.007, holes=[soft(rect(-1.085, -0.635, 1.085, 0.635), 0.02, 3)])
    p.extrude(soft(rect(-1.083, -0.633, 1.083, 0.633), 0.019, 3), 0.034, RUBBER, plane="xy", at=0.080, bevel=0.002)
    n = 31
    for i in range(n):
        y = -0.60 + 1.20 * i / (n - 1)
        p.box((-1.06, y - 0.011, 0.111), (1.06, y + 0.011, 0.1200), RUBBER, bevel=0.0035, segments=1, grain="x")
    for s in (-1, 1):  # yellow nosings let into the steel
        a, b = sorted((s * 0.672, s * 0.712))
        p.box((-1.06, a, 0.1165), (1.06, b, 0.1200), "hall_crate", bevel=0.0012, segments=1, grain="x")
        a, b = sorted((s * 1.122, s * 1.162))
        p.box((a, -0.61, 0.1165), (b, 0.61, 0.1200), "hall_crate", bevel=0.0012, segments=1, grain="y")
        a, b = sorted((s * 0.713, s * 0.7175))
        p.box((-1.08, a, 0.060), (1.08, b, 0.070), SIGNAL, bevel=0.0)
        a, b = sorted((s * 1.163, s * 1.1675))
        p.box((a, -0.64, 0.060), (b, 0.64, 0.070), SIGNAL, bevel=0.0)
        for x in (-0.80, 0.80):
            p.box((x - 0.10, s * 0.45 - 0.05, 0.0), (x + 0.10, s * 0.45 + 0.05, 0.020), RUBBER, bevel=0.005, segments=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            socket(p, (sx * 1.142, sy * 0.692, 0.1178), (0, 0, 1), r=0.011)


def hall_wall(p, length, thick, height, bays, foot):
    """A free-standing wall along X seen from both faces: steel sole, composite bays, rubber rail, steel cap with rounded ends."""
    h, t = length / 2, thick / 2
    p.box((-h + 0.01, -t + 0.020, foot), (h - 0.01, t - 0.020, height - 0.04), DARK, bevel=0.0, grain="x")
    w = length / bays
    for s in (-1, 1):
        def face(d0, d1):
            return sorted((s * (t - d0), s * (t - d1)))
        for i in range(bays):
            a, b = -h + i * w, -h + (i + 1) * w
            for z0, z1 in ((0.165 + foot, 0.860), (1.005, height - 0.075)):
                y0, y1 = face(0.004, 0.030)
                p.box((a + 0.022 if i == 0 else a + 0.003, y0, z0), (b - 0.022 if i == bays - 1 else b - 0.003, y1, z1), PANEL, bevel=0.005, segments=3, grain="z")
                for x in (a + 0.075, b - 0.075):
                    for z in (z0 + 0.05, z1 - 0.05):
                        socket(p, (x, s * (t - 0.0043), z), (0, s, 0), r=0.0065)
        y0, y1 = face(0.0, 0.030)
        p.box((-h + 0.020, y0, foot), (h - 0.020, y1, 0.155 + foot), STEEL, bevel=0.004, segments=3, grain="x")
        lip = [(s * (t - 0.030), 0.872), (s * (t - 0.004), 0.872), (s * t, 0.886), (s * t, 0.978), (s * (t - 0.004), 0.992), (s * (t - 0.030), 0.992)]
        run(p, soft(lip, 0.004, 2), -h + 0.020, h - 0.020, RUBBER)
    for s in (-1, 1):  # end posts
        a, b = sorted((s * h, s * (h - 0.024)))
        p.box((a, -t, foot), (b, t, height - 0.052), LIGHT, bevel=0.007, segments=3, grain="z")
    p.box((-h, -t, height - 0.060), (h, t, height), LIGHT, bevel=0.010, segments=3, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * (t - 0.0005), s * (t - 0.010)))
        p.box((-h + 0.03, a, height - 0.074), (h - 0.03, b, height - 0.066), SIGNAL, bevel=0.0)


@piece("kit.hall.wall_corridor", replaces="s2.wall.north, s2.wall.south", front="both faces alike")
def _(p):
    """600 x 30 x 220, three bays."""
    hall_wall(p, 6.0, 0.30, 2.20, 3, 0.0)


@piece("kit.hall.wall_sliding", replaces="mover.s2.primary", front="both faces alike; thin along X, slides along Y")
def _(p):
    """30 (X) x 240 (Y) x 220. The same wall on a sill with rollers, with yellow edges so that a moving wall never looks like a fixed one."""
    hall_wall(p, 2.40, 0.30, 2.20, 2, 0.055)
    for s in (-1, 1):
        for z0, z1 in ((0.22, 0.80), (1.06, 1.98)):
            a, b = sorted((s * 1.2005, s * 1.195))
            p.box((a, -0.095, z0), (b, 0.095, z1), "hall_crate", bevel=0.002, segments=1, grain="z")
        for x in (-0.78, 0.78):
            p.cylinder((x, s * 0.10 - 0.022, 0.034), (x, s * 0.10 + 0.022, 0.034), 0.034, RUBBER, sides=28, bevel=0.005)
            p.cylinder((x, s * 0.10 - 0.026, 0.034), (x, s * 0.10 + 0.026, 0.034), 0.014, STEEL, sides=20)
    p.box((-1.17, -0.075, 0.030), (1.17, 0.075, 0.062), STEEL, bevel=0.003, grain="x")
    p.move(p.objects, rot_z=90)


@piece("kit.hall.barrier_swing", replaces="mover.s2.secondary", front="both faces alike; thin along X")
def _(p):
    """20 (X) x 140 (Y) x 140. A padded gate in a bent steel frame on two rubber-shod feet."""
    pipe(p, [(-0.655, 0, 0.030), (-0.655, 0, 1.375), (0.655, 0, 1.375), (0.655, 0, 0.030)], 0.025, STEEL, bend=0.13, sides=20)
    pipe(p, [(-0.655, 0, 0.26), (0.655, 0, 0.26)], 0.018, STEEL, sides=16)
    for i, (z0, z1) in enumerate(((0.315, 0.625), (0.645, 0.955), (0.975, 1.285))):
        p.box((-0.615, -0.045, z0), (0.615, 0.045, z1), "hall_crate" if i == 1 else RUBBER, bevel=0.030, segments=5, grain="x")
        for s in (-1, 1):
            p.box((-0.615 * 1.0 - 0.018 if s < 0 else 0.600, -0.012, (z0 + z1) / 2 - 0.05), (-0.600 if s < 0 else 0.633, 0.012, (z0 + z1) / 2 + 0.05), LIGHT, bevel=0.003)
        for y in (-0.0455, 0.0455):
            p.box((-0.52, y - 0.0012, (z0 + z1) / 2 - 0.0015), (0.52, y + 0.0012, (z0 + z1) / 2 + 0.0015), DARK, bevel=0.0006, segments=1)
    for s in (-1, 1):
        x = s * 0.655
        p.box((x - 0.035, -0.100, 0.0), (x + 0.035, 0.100, 0.034), RUBBER, bevel=0.010, segments=3, grain="y")
        p.box((x - 0.028, -0.080, 0.032), (x + 0.028, 0.080, 0.044), STEEL, bevel=0.003)
        p.cylinder((x, 0, 0.040), (x, 0, 0.095), 0.033, LIGHT, sides=28, bevel=0.004)
        p.cylinder((x, 0, 1.15), (x, 0, 1.17), 0.0262, SIGNAL, sides=28, bevel=0.0)
    p.move(p.objects, rot_z=90)


def crate(p, cx, cy, z, w, d, h, mat, yaw=0.0):
    """A moulded transit case: ribbed tub, overlapping lid, two draw latches at the front and drop handles at the ends."""
    x, y, lid = w / 2, d / 2, h * 0.70
    made = [p.box((-x + 0.018, -y + 0.018, 0.0), (x - 0.018, y - 0.018, lid), mat, bevel=0.012, segments=3, grain="x"),
            p.box((-x + 0.006, -y + 0.006, lid - 0.022), (x - 0.006, y - 0.006, lid + 0.002), mat, bevel=0.005, segments=2, grain="x"),
            p.box((-x + 0.002, -y + 0.002, lid + 0.004), (x - 0.002, y - 0.002, h - 0.012), mat, bevel=0.014, segments=4, grain="x"),
            p.extrude(soft(rect(-x + 0.06, -y + 0.06, x - 0.06, y - 0.06), 0.03), 0.014, mat, plane="xy", at=h - 0.014, bevel=0.004, holes=[soft(rect(-x + 0.10, -y + 0.10, x - 0.10, y - 0.10), 0.02)])]
    for s in (-1, 1):
        for i in range(7):
            u = -x + 0.09 + (w - 0.18) * i / 6
            if s < 0 and i in (1, 3, 5):
                continue
            made.append(p.box((u - 0.016, *sorted((s * (y - 0.021), s * (y - 0.008)))[:1], 0.020), (u + 0.016, sorted((s * (y - 0.021), s * (y - 0.008)))[1], lid - 0.020), mat, bevel=0.004, segments=2, grain="z"))
        a, b = sorted((s * (x - 0.024), s * (x - 0.012)))
        made.append(p.box((a, -0.12, lid * 0.42), (b, 0.12, lid * 0.86), DARK, bevel=0.004, segments=3))
        made.append(pipe(p, [(s * (x - 0.014), -0.085, lid * 0.74), (s * (x - 0.0035), -0.085, lid * 0.70), (s * (x - 0.0035), 0.085, lid * 0.70), (s * (x - 0.014), 0.085, lid * 0.74)], 0.0052, STEEL, bend=0.012, sides=10))
    for u in (-x + 0.09 + (w - 0.18) / 6, x - 0.09 - (w - 0.18) / 6):
        made.append(p.box((u - 0.026, -y + 0.004, lid - 0.075), (u + 0.026, -y + 0.022, lid - 0.028), STEEL, bevel=0.002))
        made.append(p.box((u - 0.019, -y - 0.0005, lid - 0.066), (u + 0.019, -y + 0.008, lid + 0.024), STEEL, bevel=0.003, segments=3))
        made.append(p.cylinder((u - 0.022, -y + 0.004, lid + 0.022), (u + 0.022, -y + 0.004, lid + 0.022), 0.0045, STEEL, sides=10))
    made.append(p.box((-0.085, -y + 0.0085, lid * 0.30), (0.085, -y + 0.0200, lid * 0.72), "hall_tactile", bevel=0.002))
    p.move(made, (cx, cy, z), rot_z=yaw)


@piece("kit.hall.crates_stack", replaces="mover.s3.primary", front="latches")
def _(p):
    """200 x 80 x 70: two transit cases side by side, a long and a short one stacked on them, one ratchet strap across."""
    crate(p, -0.502, 0.0, 0.0, 0.980, 0.785, 0.355, "hall_crate", 0.3)
    crate(p, 0.500, 0.0, 0.0, 0.980, 0.785, 0.355, "hall_crate", -0.4)
    crate(p, -0.345, 0.004, 0.355, 1.29, 0.760, 0.343, LIGHT, -0.35)
    crate(p, 0.655, -0.004, 0.355, 0.66, 0.755, 0.343, "hall_crate", 0.5)
    for x in (-0.42,):
        loop = soft([(-0.3935, 0.004), (-0.3935, 0.6995), (0.3935, 0.6995), (0.3935, 0.004)], 0.018, 4)
        inner = soft([(-0.3915, 0.006), (-0.3915, 0.6975), (0.3915, 0.6975), (0.3915, 0.006)], 0.016, 4)
        p.extrude(loop, 0.042, RUBBER, plane="yz", at=x - 0.021, bevel=0.0, holes=[inner])
        p.box((x - 0.028, -0.4005, 0.360), (x + 0.028, -0.389, 0.450), STEEL, bevel=0.003)
        p.box((x - 0.022, -0.4020, 0.372), (x + 0.022, -0.3985, 0.420), DARK, bevel=0.0015)


@piece("kit.hall.marker_beacon", replaces="mover.s3.secondary", front="any")
def _(p):
    """24 x 24 x 140. A weighted rubber base, a steel post and a caged lamp head (slot hall_signal, which the game recolours by pose)."""
    p.extrude(soft(rect(-0.120, -0.120, 0.120, 0.120), 0.035, 5), 0.055, RUBBER, plane="xy", at=0.0, bevel=0.012)
    p.lathe([(0.0, 0.054), (0.070, 0.054), (0.066, 0.066), (0.036, 0.086), (0.030, 0.120), (0.0, 0.120)], RUBBER, sides=36)
    p.lathe([(0.0, 0.10), (0.022, 0.10), (0.022, 1.045), (0.0, 1.045)], STEEL, sides=28)
    p.lathe([(0.0, 0.56), (0.0255, 0.56), (0.0275, 0.566), (0.0275, 0.774), (0.0255, 0.780), (0.0, 0.780)], RUBBER, sides=28)
    p.lathe([(0.0, 1.040), (0.034, 1.040), (0.060, 1.066), (0.072, 1.070), (0.072, 1.088), (0.060, 1.092), (0.0, 1.092)], LIGHT, sides=40)
    p.lathe([(0.0, 1.090), (0.052, 1.090), (0.054, 1.100), (0.054, 1.300), (0.052, 1.310), (0.0, 1.310)], SIGNAL, sides=40)
    for z in (1.146, 1.200, 1.254):
        p.lathe([(0.053, z - 0.003), (0.0575, z - 0.002), (0.0575, z + 0.002), (0.053, z + 0.003)], LIGHT, sides=40)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        pipe(p, [(0.066 * math.cos(a), 0.066 * math.sin(a), 1.082), (0.066 * math.cos(a), 0.066 * math.sin(a), 1.322)], 0.0045, STEEL, sides=10)
    p.lathe([(0.0, 1.308), (0.072, 1.308), (0.076, 1.314), (0.076, 1.334), (0.066, 1.358), (0.036, 1.374), (0.0, 1.378)], LIGHT, sides=40)
    pipe(p, [(-0.034, 0, 1.366), (-0.034, 0, 1.394), (0.034, 0, 1.394), (0.034, 0, 1.366)], 0.0058, STEEL, bend=0.018, sides=10)


@piece("kit.hall.desk_delivery", replaces="s3.desk.*", front="the side a carrier comes to")
def _(p):
    """128 x 88, top at 86. Half of the top is a short run of steel rollers, half a rubber mat; open shelf and folded steel frame below."""
    z = 0.86
    ring = soft(rect(-0.64, -0.44, 0.64, 0.44), 0.022, 4)
    p.extrude(ring, 0.058, LIGHT, plane="xy", at=z - 0.060, bevel=0.007, holes=[rect(-0.585, -0.375, -0.030, 0.375), rect(0.020, -0.385, 0.590, 0.385)])
    p.box((0.021, -0.384, z - 0.030), (0.589, 0.384, z), RUBBER, bevel=0.004, segments=3)
    for i in range(6):
        p.box((0.06 + i * 0.085, -0.35, z - 0.002), (0.066 + i * 0.085, 0.35, z + 0.0012), RUBBER, bevel=0.001, segments=1)
    for i in range(9):
        x = -0.553 + i * 0.0615
        p.cylinder((x, -0.366, z - 0.0232), (x, 0.366, z - 0.0232), 0.0235, STEEL, sides=24, bevel=0.003)
        p.cylinder((x, -0.376, z - 0.0232), (x, 0.376, z - 0.0232), 0.007, DARK, sides=10)
    p.box((-0.586, -0.376, z - 0.066), (-0.029, 0.376, z - 0.054), DARK, bevel=0.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box((sx * 0.572 - 0.028, sy * 0.372 - 0.028, 0.022), (sx * 0.572 + 0.028, sy * 0.372 + 0.028, z - 0.058), LIGHT, bevel=0.006, segments=3, grain="z")
            p.cylinder((sx * 0.572, sy * 0.372, 0.0), (sx * 0.572, sy * 0.372, 0.024), 0.024, RUBBER, sides=24, bevel=0.004)
    for y in (-0.372, 0.372):
        p.box((-0.545, y - 0.016, 0.150), (0.545, y + 0.016, 0.200), LIGHT, bevel=0.004, grain="x")
        p.box((-0.545, y - 0.012, z - 0.150), (0.545, y + 0.012, z - 0.058), PANEL, bevel=0.004, grain="x")
    p.box((-0.565, -0.355, 0.196), (0.565, 0.355, 0.214), PANEL, bevel=0.003, grain="x")
    p.box((-0.565, 0.350, 0.214), (0.565, 0.364, z - 0.070), PANEL, bevel=0.003, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * 0.560, s * 0.574))
        p.box((a, -0.345, 0.214), (b, 0.345, z - 0.070), PANEL, bevel=0.003, grain="y")
    p.box((-0.50, -0.3850, z - 0.108), (0.50, -0.3835, z - 0.100), SIGNAL, bevel=0.0)
    p.box((-0.15, -0.3895, z - 0.140), (0.15, -0.3835, z - 0.115), "hall_tactile", bevel=0.002)
