"""Windows, balconies and roof-line fittings of the Kolkata facades.

Sizes match the openings the game already lays out (PerfectWorldLaneBuildings.cpp): a window is 120 x 135 cm with its
sill 75 cm above the floor, a balcony is 176 x 100 cm with a 100 cm railing and a 90 x 210 cm door. Window and door pieces
have their pivot at the bottom centre of the opening on the outer wall plane, so the game places them at (bay centre, sill)."""
import math

from pwkit import piece


# ------------------------------------------------------------ reusable joinery
def louvre_leaf(p, x, y, z0, z1, width, mat="paint_shutter", yaw=0.0, hinge="left", thick=0.030):
    """One louvred leaf hinged at (x, y). Slats overlap and tilt so rain runs outward; a thin rod links them."""
    made = []
    s = 1 if hinge == "left" else -1
    stile, rail = 0.050, 0.070
    a, b = (0, width) if s > 0 else (-width, 0)
    y0, y1 = -thick / 2, thick / 2
    made.append(p.box((a, y0, z0), (a + stile, y1, z1), mat, bevel=0.003, grain="z"))
    made.append(p.box((b - stile, y0, z0), (b, y1, z1), mat, bevel=0.003, grain="z"))
    middle = z0 + (z1 - z0) * 0.52
    for lo, hi in ((z0, z0 + rail * 1.25), (middle - rail / 2, middle + rail / 2), (z1 - rail, z1)):
        made.append(p.box((a + stile, y0 + 0.002, lo), (b - stile, y1 - 0.002, hi), mat, bevel=0.002, grain="x"))
    for lo, hi in ((z0 + rail * 1.25, middle - rail / 2), (middle + rail / 2, z1 - rail)):
        n = max(3, int((hi - lo) / 0.034))
        for i in range(n):
            zc = lo + (i + 0.5) * (hi - lo) / n
            tilt = 36 + p.rng.uniform(-2.5, 2.5)
            made.append(p.box((a + stile - 0.004, -0.0225, zc - 0.0032), (b - stile + 0.004, 0.0225, zc + 0.0032), mat,
                              bevel=0.0012, segments=1, grain="x", rot=(tilt, 0, 0)))
        made.append(p.box(((a + b) / 2 - 0.006, y0 - 0.012, lo + 0.02), ((a + b) / 2 + 0.006, y0 - 0.002, hi - 0.02), mat,
                          bevel=0.0015, segments=1, grain="z"))
    p.move(made, (x, y, 0), rot_z=yaw)
    return made


def moulded_slab(p, x0, x1, front, back, z0, z1, mat):
    """A projecting slab with a drip lip and a softened nose."""
    p.box((x0, front, z0 + (z1 - z0) * 0.35), (x1, back, z1), mat, bevel=0.008, segments=3, grain="x")
    p.box((x0 + 0.012, front + 0.016, z0), (x1 - 0.012, front + 0.040, z0 + (z1 - z0) * 0.40), mat, bevel=0.004, grain="x")


def corbel(p, x, z_top, reach, mat, width=0.07, drop=0.16):
    """A small S-curved bracket under a slab."""
    pts = [(0.0, 0.0), (-reach, 0.0), (-reach, -0.030)]
    for i in range(13):
        t = i / 12
        pts.append((-reach + reach * 0.94 * t, -0.030 - (drop - 0.03) * (0.5 - 0.5 * math.cos(math.pi * t)) - 0.012 * math.sin(2 * math.pi * t)))
    pts.append((0.0, -drop))
    p.extrude([(a, z_top + b) for a, b in pts], width, mat, plane="yz", at=x - width / 2, bevel=0.004)


def grille(p, half, z0, z1, y, mat="iron_dark"):
    """The flat-bar security grille of a Bengali window: verticals, two rails and a row of diamonds and rings."""
    bar = 0.0055
    for z in (z0 + 0.04, z0 + (z1 - z0) * 0.62, z1 - 0.04):
        p.box((-half, y - 0.003, z - 0.009), (half, y + 0.003, z + 0.009), mat, bevel=0.001, segments=1, grain="x")
    n = max(5, round(half * 2 / 0.115))
    for i in range(n + 1):
        x = -half + 2 * half * i / n
        p.tube([(x, y, z0), (x, y, z1)], bar, mat, sides=8)
    lo, hi = z0 + (z1 - z0) * 0.62 + 0.009, z1 - 0.049
    for i in range(n):
        c, zc = -half + 2 * half * (i + 0.5) / n, (lo + hi) / 2
        r, h = half / n * 0.86, (hi - lo) / 2 * 0.92
        if i % 2 == 0:
            p.tube([(c, y, zc - h), (c + r, y, zc), (c, y, zc + h), (c - r, y, zc)], 0.0042, mat, sides=8, closed=True)
        else:
            k = min(r, h)
            p.tube([(c + k * math.cos(t * math.pi / 10), y, zc + k * math.sin(t * math.pi / 10)) for t in range(20)], 0.0042, mat, sides=8, closed=True)


def casement(p, x0, x1, z0, z1, y, glass, frame="paint_frame", bars=2):
    """One glazed leaf: stiles and rails round panes, glass set back in the rebate."""
    s = 0.045
    p.box((x0, y - 0.018, z0), (x0 + s, y + 0.018, z1), frame, bevel=0.003, grain="z")
    p.box((x1 - s, y - 0.018, z0), (x1, y + 0.018, z1), frame, bevel=0.003, grain="z")
    for lo, hi in ((z0, z0 + 0.065), (z1 - 0.05, z1)):
        p.box((x0 + s, y - 0.017, lo), (x1 - s, y + 0.017, hi), frame, bevel=0.003, grain="x")
    for i in range(1, bars + 1):
        z = z0 + 0.065 + (z1 - z0 - 0.115) * i / (bars + 1)
        p.box((x0 + s, y - 0.013, z - 0.011), (x1 - s, y + 0.013, z + 0.011), frame, bevel=0.002, grain="x")
    p.box((x0 + s - 0.005, y + 0.001, z0 + 0.06), (x1 - s + 0.005, y + 0.005, z1 - 0.045), glass, bevel=0.0)


def window_body(p, glass, shutters):
    half, h = 0.60, 1.35
    # Raised plaster surround with a keystone block: the wall behind is solid, so depth comes from projecting forward.
    for sx in (-1, 1):
        a, b = sorted((sx * half, sx * (half + 0.095)))
        p.box((a, -0.075, 0.0), (b, 0.0, h), "trim_light", bevel=0.007, segments=3, grain="z")
    p.box((-half - 0.115, -0.085, h), (half + 0.115, 0.0, h + 0.105), "trim_light", bevel=0.008, segments=3, grain="x")
    p.box((-0.075, -0.105, h - 0.012), (0.075, 0.0, h + 0.150), "trim_light", bevel=0.010, segments=3, grain="z")
    moulded_slab(p, -half - 0.15, half + 0.15, -0.155, 0.0, -0.075, 0.0, "trim_light")
    # The sunshade (chhajja) on two brackets.
    moulded_slab(p, -0.80, 0.80, -0.46, 0.0, h + 0.150, h + 0.225, "trim_light")
    for sx in (-0.62, 0.62):
        corbel(p, sx, h + 0.150, 0.30, "trim_light")
    # Outer frame, glazing and grille.
    p.box((-half, -0.052, 0.0), (-half + 0.055, 0.0, h), "paint_frame", bevel=0.003, grain="z")
    p.box((half - 0.055, -0.052, 0.0), (half, 0.0, h), "paint_frame", bevel=0.003, grain="z")
    p.box((-half + 0.055, -0.052, h - 0.055), (half - 0.055, 0.0, h), "paint_frame", bevel=0.003, grain="x")
    p.box((-half + 0.055, -0.052, 0.0), (half - 0.055, 0.0, 0.05), "paint_frame", bevel=0.003, grain="x")
    casement(p, -half + 0.057, -0.001, 0.052, h - 0.057, -0.020, glass)
    casement(p, 0.001, half - 0.057, 0.052, h - 0.057, -0.020, glass)
    p.tube([(-0.026, -0.040, 0.60), (-0.026, -0.060, 0.60), (-0.026, -0.060, 0.70), (-0.026, -0.040, 0.70)], 0.005, "brass", sides=8)
    grille(p, half - 0.058, 0.052, h - 0.057, -0.058)
    if shutters:
        # Bifold leaves folded back beside the opening: 30 cm each, so neighbours never collide at the tightest bay.
        for sx, hinge in ((-1, "right"), (1, "left")):
            x = sx * (half + 0.030)
            louvre_leaf(p, x, -0.105, 0.015, h - 0.015, 0.300, yaw=-sx * p.rng.uniform(3, 8), hinge=hinge)
            louvre_leaf(p, x + sx * 0.012, -0.143, 0.015, h - 0.015, 0.292, yaw=-sx * p.rng.uniform(5, 12), hinge=hinge)
            for z in (0.18, h - 0.18):
                p.tube([(sx * (half + 0.005), -0.076, z), (sx * (half + 0.030), -0.120, z)], 0.007, "iron_dark", sides=8)


@piece("kit.window.shuttered_dusk", replaces="AddWindow bShutters")
def _(p):
    window_body(p, "glass_window", True)


@piece("kit.window.shuttered_lit", replaces="AddWindow bLit bShutters")
def _(p):
    window_body(p, "glass_lit", True)


@piece("kit.window.plain_dusk", replaces="AddWindow")
def _(p):
    window_body(p, "glass_window", False)


@piece("kit.window.plain_lit", replaces="AddWindow bLit")
def _(p):
    window_body(p, "glass_lit", False)


@piece("kit.window.shutters_closed", replaces="AddWindow at noon heat or night")
def _(p):
    half, h = 0.60, 1.35
    window_body(p, "glass_window", False)
    for i, x in enumerate((-half + 0.004, -0.297, 0.299, half - 0.004)):
        louvre_leaf(p, x, -0.098, 0.015, h - 0.015, 0.294, yaw=p.rng.uniform(-1.5, 1.5), hinge="left" if i in (0, 1) else "right")


# ------------------------------------------------------------ balcony
@piece("kit.balcony.iron", replaces="AddBalcony slab and railing")
def _(p):
    """Pivot: centre of the door at floor level on the wall plane. 176 wide, 100 deep, rail top at 100."""
    w, d = 0.88, 1.00
    moulded_slab(p, -w, w, -d, 0.0, -0.14, 0.0, "concrete")
    for x in (-0.62, 0.62):
        corbel(p, x, -0.14, 0.62, "trim_light", width=0.10, drop=0.34)
    y = -d + 0.03
    posts = [(-w + 0.03, y), (w - 0.03, y), (0.0, y)]
    for x, yy in posts:
        p.box((x - 0.014, yy - 0.014, 0.0), (x + 0.014, yy + 0.014, 0.985), "iron_dark", bevel=0.002, grain="z")
    for a, b in (((-w + 0.03, y), (w - 0.03, y)), ((-w + 0.03, y), (-w + 0.03, 0.0)), ((w - 0.03, y), (w - 0.03, 0.0))):
        along_x = a[1] == b[1]
        lo, hi = (min(a[0], b[0]), min(a[1], b[1])), (max(a[0], b[0]), max(a[1], b[1]))
        pad = (0.0, 0.026) if along_x else (0.026, 0.0)
        p.box((lo[0] - pad[0], lo[1] - pad[1], 0.965), (hi[0] + pad[0], hi[1] + pad[1], 1.000), "teak", bevel=0.010, segments=3, grain="x" if along_x else "y")
        for z in (0.085, 0.80):
            q = (0.0, 0.004) if along_x else (0.004, 0.0)
            p.box((lo[0] - q[0], lo[1] - q[1], z - 0.010), (hi[0] + q[0], hi[1] + q[1], z + 0.010), "iron_dark", bevel=0.001, segments=1)
        length = (hi[0] - lo[0]) if along_x else (hi[1] - lo[1])
        n = max(4, round(length / 0.105))
        for i in range(1, n):
            t = i / n
            cx, cy = lo[0] + (hi[0] - lo[0]) * t, lo[1] + (hi[1] - lo[1]) * t
            p.tube([(cx, cy, 0.09), (cx, cy, 0.80)], 0.0062, "iron_dark", sides=8)
            r = 0.040
            ring = [(cx + (r * math.cos(k * math.pi / 9) if along_x else 0), cy + (0 if along_x else r * math.cos(k * math.pi / 9)), 0.882 + 0.070 * math.sin(k * math.pi / 9)) for k in range(18)]
            p.tube(ring, 0.0048, "iron_dark", sides=8, closed=True)
            if i % 2 == 0:
                scroll = []
                for k in range(26):
                    ang, rad = k / 25 * 3.4 * math.pi, 0.036 * (1 - k / 25 * 0.78)
                    off, up = rad * math.cos(ang), rad * math.sin(ang)
                    scroll.append((cx + (off + 0.036 if along_x else 0), cy + (0 if along_x else off + 0.036), 0.44 + up))
                p.tube(scroll, 0.0044, "iron_dark", sides=8)


@piece("kit.door.balcony_louvred", replaces="AddBalcony door")
def _(p):
    """A 90 x 210 double door with glazed top lights and louvred lower leaves. Pivot: bottom centre, wall plane."""
    half, h = 0.45, 2.10
    for sx in (-1, 1):
        a, b = sorted((sx * half, sx * (half + 0.10)))
        p.box((a, -0.080, 0.0), (b, 0.0, h + 0.02), "trim_light", bevel=0.007, segments=3, grain="z")
        a, b = sorted((sx * half, sx * (half - 0.045)))
        p.box((a, -0.055, 0.0), (b, 0.0, h), "paint_frame", bevel=0.003, grain="z")
    p.box((-half - 0.12, -0.090, h + 0.02), (half + 0.12, 0.0, h + 0.13), "trim_light", bevel=0.008, segments=3, grain="x")
    p.box((-half + 0.045, -0.055, h - 0.045), (half - 0.045, 0.0, h), "paint_frame", bevel=0.003, grain="x")
    casement(p, -half + 0.047, half - 0.047, 1.72, h - 0.047, -0.022, "glass_window", bars=0)
    p.box((-half + 0.045, -0.050, 1.675), (half - 0.045, -0.005, 1.72), "paint_frame", bevel=0.003, grain="x")
    louvre_leaf(p, -half + 0.048, -0.030, 0.012, 1.672, 0.400, hinge="left")
    louvre_leaf(p, half - 0.048, -0.030, 0.012, 1.672, 0.400, hinge="right")
    p.tube([(0.030, -0.048, 0.98), (0.030, -0.078, 0.98), (0.030, -0.078, 1.10), (0.030, -0.048, 1.10)], 0.006, "brass", sides=10)
    p.box((-half, -0.085, 0.0), (half, 0.0, 0.012), "concrete", bevel=0.004, grain="x")


# ------------------------------------------------------------ roof line and wall fittings
@piece("kit.roof.water_tank", replaces="AddRoof tank")
def _(p):
    """A ribbed 1,000-litre polyethylene tank on a brick-and-slab stand. Pivot: floor centre of the stand. No maker's name."""
    p.box((-0.65, -0.65, 0.30), (0.65, 0.65, 0.40), "concrete", bevel=0.012, segments=3)
    for x in (-0.42, 0.42):
        p.box((x - 0.13, -0.55, 0.0), (x + 0.13, 0.55, 0.30), "brick", bevel=0.006)
    prof = [(0.0, 0.40), (0.50, 0.40), (0.525, 0.425)]
    z = 0.47
    for _i in range(5):
        prof += [(0.525, z), (0.548, z + 0.030), (0.548, z + 0.075), (0.525, z + 0.105)]
        z += 0.165
    prof += [(0.525, 1.29), (0.50, 1.345), (0.40, 1.42), (0.235, 1.455), (0.225, 1.50)]
    p.lathe(prof, "plastic_black", sides=56, smooth=45)
    p.lathe([(0.0, 1.545), (0.150, 1.540), (0.225, 1.520), (0.245, 1.500), (0.245, 1.470), (0.225, 1.468)], "plastic_black", sides=48)
    for k in range(6):
        a = k * math.pi / 3
        p.box((0.236 * math.cos(a) - 0.014, 0.236 * math.sin(a) - 0.014, 1.475), (0.236 * math.cos(a) + 0.014, 0.236 * math.sin(a) + 0.014, 1.512), "plastic_black", bevel=0.004)
    p.tube([(0.50, -0.05, 0.50), (0.66, -0.05, 0.50), (0.66, -0.05, 0.05), (0.66, -0.65, 0.05)], 0.017, "plastic_white", sides=12)
    p.tube([(0.50, 0.10, 1.25), (0.60, 0.10, 1.25), (0.60, 0.10, 0.05), (0.60, 0.65, 0.05)], 0.013, "steel_bare", sides=12)


@piece("kit.wall.window_ac", replaces="AddUpperFloors AcUnit")
def _(p):
    """A window air-conditioner on an angle-iron bracket, hung below the sill. Pivot: top centre on the wall plane."""
    p.box((-0.30, -0.36, -0.45), (0.30, 0.0, -0.02), "steel_cream", bevel=0.012, segments=3)
    for i in range(13):
        z = -0.405 + i * 0.029
        p.box((-0.270, -0.368, z), (0.090, -0.352, z + 0.013), "plastic_white", bevel=0.002, segments=1, rot=(24, 0, 0))
    p.box((-0.278, -0.3625, -0.418), (0.098, -0.358, -0.030), "plastic_black", bevel=0.0)
    p.box((0.115, -0.366, -0.410), (0.275, -0.356, -0.050), "plastic_white", bevel=0.004)
    for z in (-0.12, -0.19):
        p.cylinder((0.195, -0.366, z), (0.195, -0.386, z), 0.021, "plastic_black", sides=24)
    for x in (-0.25, 0.25):
        p.box((x - 0.018, -0.40, -0.475), (x + 0.018, 0.0, -0.452), "iron_dark", bevel=0.002)
        p.tube([(x, -0.36, -0.475), (x, -0.004, -0.80)], 0.009, "iron_dark", sides=8)
    p.tube([(-0.22, -0.10, -0.45), (-0.22, -0.09, -0.62), (-0.24, -0.03, -0.95), (-0.24, -0.02, -1.30)], 0.007, "plastic_white", sides=10)
