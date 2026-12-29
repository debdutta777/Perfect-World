"""Facade family, part B: mouldings, pipes, meters, roof pieces, signs, awnings and canopies. Imported by kit_facade.py."""
import math

from mathutils import Vector, noise

from kit_facade import bent, bolt, frame, loft, ring, spread
from pwkit import piece


# ------------------------------------------------------------ tileable mouldings, 200 wide
def moulding(p, profile, mat, wear=0.0016, chips=(), nose=None, smooth=35, joints=()):
    """The end profiles are exact, so modules meet without a step; hand-run waviness and chips live between them."""
    phase = p.rng.random() * 30

    def wavy(x, a, b, _k):
        fade = min(1.0, (1.0 - abs(x)) / 0.12)
        if a > -0.002 and nose is None:
            return 0, 0, 0
        n = noise.noise_vector((x * 2.3 + phase, a * 6, b * 6)) * wear * fade
        dy, dz = n.y, n.z
        for cx, ca, cb, r, depth in chips:
            d = math.hypot(x - cx, (a - ca) * 1.6, (b - cb) * 1.6) / r
            if d < 1:
                k = (1 - d * d) * depth * (0.75 + 0.5 * noise.noise((x * 60, b * 60, phase)))
                dy, dz = dy + k * (1 if ca <= 0 else -1), dz - k * 0.35 * (1 if cb > b - 0.02 else -1)
        if any(abs(x - j) < 0.003 for j in joints) and b > 0.010:      # a trowelled joint
            dy, dz = dy - 0.007 * (a / 0.13), dz - 0.006 * (b > 0.065)
        return 0, dy, dz
    stations = sorted(set([j + d for j in joints for d in (-0.0055, -0.0022, 0.0022, 0.0055)] + spread(-1.0, 1.0, 20) + [cx + r * t for cx, _, _, r, _ in chips for t in (-0.9, -0.55, -0.2, 0.15, 0.5, 0.85)]))
    stations = [x for x in stations if x in (-1.0, 1.0) or not any(0.0056 < abs(x - j) < 0.02 or (abs(x - j) < 0.0054 and abs(abs(x - j) - 0.0022) > 1e-6) for j in joints)]
    return loft(p, profile, stations, mat, disp=wavy, smooth=smooth)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


@piece("kit.facade.cornice_200", replaces="BuildFull cornice", tile_x=200)
def _(p):
    """22 high, 14 deep: bed mould, corona with a drip, cyma and a weathered top. Hang its top at the roof level."""
    prof = [(0.0, 0.0), (-0.018, 0.0), (-0.020, 0.002), (-0.020, 0.022), (-0.026, 0.026)]
    prof += [(-0.026 - 0.036 * (1 - math.cos(t * math.pi / 12)), 0.026 + 0.036 * math.sin(t * math.pi / 12)) for t in range(1, 7)]   # cavetto
    prof += [(-0.068, 0.062), (-0.070, 0.072), (-0.080, 0.075), (-0.080, 0.069), (-0.091, 0.069), (-0.091, 0.078), (-0.104, 0.078), (-0.107, 0.081), (-0.107, 0.128), (-0.104, 0.131)]
    prof += [(-0.104 - 0.030 * t, 0.133 + 0.046 * t - 0.009 * math.sin(2 * math.pi * t)) for t in [i / 8 for i in range(9)]]              # cyma
    prof += [(-0.137, 0.181), (-0.140, 0.184), (-0.140, 0.203), (-0.137, 0.207), (0.0, 0.220)]
    moulding(p, prof, "trim_light", chips=((0.37, -0.138, 0.196, 0.055, 0.011), (-0.61, -0.107, 0.080, 0.035, 0.006)))


@piece("kit.facade.floor_band_200", replaces="BuildFull storey band", tile_x=200)
def _(p):
    prof = [(0.0, 0.0), (-0.024, 0.0), (-0.024, 0.006), (-0.032, 0.006), (-0.036, 0.009), (-0.036, 0.030), (-0.041, 0.034)] + arc(-0.0335, 0.060, 0.0165, 250, 112, 9) + \
           [(-0.040, 0.082), (-0.046, 0.085), (-0.046, 0.102), (-0.043, 0.106), (0.0, 0.120)]
    moulding(p, prof, "trim_light", chips=((-0.28, -0.046, 0.10, 0.04, 0.007),))


@piece("kit.facade.coping_200", replaces="AddRoof coping", tile_x=200)
def _(p):
    """Centred on the parapet's centre line; sits on the 14 cm parapet and falls to the roof side (+Y), with a drip each side."""
    prof = [(0.070, 0.0), (-0.070, 0.0), (-0.072, 0.008), (-0.098, 0.008), (-0.100, 0.014), (-0.108, 0.014), (-0.110, 0.008), (-0.126, 0.008), (-0.130, 0.012), (-0.130, 0.062), (-0.124, 0.075),
            (-0.108, 0.084), (-0.030, 0.097), (0.010, 0.100), (0.050, 0.094), (0.112, 0.074), (0.127, 0.064), (0.130, 0.054), (0.130, 0.012), (0.126, 0.008), (0.110, 0.008), (0.108, 0.014), (0.100, 0.014), (0.098, 0.008), (0.072, 0.008)]
    moulding(p, prof, "trim_light", wear=0.0030, nose="both", smooth=20, joints=(-0.02, ), chips=((0.52, -0.128, 0.070, 0.07, 0.013), (-0.44, 0.128, 0.060, 0.05, 0.009)))


@piece("kit.facade.plinth_200", replaces="AddWallVolume plinth fascia", tile_x=200)
def _(p):
    """Cement dado: a base course, two ruled joints and a sloped weathering on top. z = 0 is the footpath."""
    def joint(z):
        return [(-0.034, z - 0.007), (-0.0285, z - 0.002), (-0.0285, z + 0.002), (-0.034, z + 0.007)]
    prof = [(0.0, 0.0), (-0.040, 0.0), (-0.040, 0.128), (-0.0385, 0.136), (-0.034, 0.143)] + joint(0.330) + joint(0.520) + \
           [(-0.034, 0.685), (-0.0375, 0.689), (-0.040, 0.694), (-0.040, 0.716), (-0.038, 0.722), (0.0, 0.750)]
    moulding(p, prof, "plinth", wear=0.0022, smooth=25, chips=((-0.55, -0.040, 0.705, 0.06, 0.010), (0.28, -0.040, 0.05, 0.09, 0.010)))


# ------------------------------------------------------------ pipes, meters, conduits
PIPE_Y, PIPE_R = -0.110, 0.055


def pipe_socket(p, z_top, mat):
    """The bell at the head of a cast pipe; the next length stands in it, caulked."""
    r = PIPE_R
    p.lathe([(r, z_top - 0.125), (r + 0.004, z_top - 0.118), (r + 0.013, z_top - 0.095), (r + 0.013, z_top - 0.030), (r + 0.020, z_top - 0.026), (r + 0.020, z_top - 0.004),
             (r + 0.017, z_top - 0.0005), (r + 0.008, z_top - 0.0005), (r + 0.006, z_top - 0.008), (r - 0.002, z_top - 0.014)], mat, sides=36, origin=(0, PIPE_Y, 0), smooth=40)


def holderbat(p, z, turn=0.0):
    """A two-part clamp on a stem let into the wall."""
    r = PIPE_R
    p.lathe([(r - 0.001, z - 0.019), (r + 0.0055, z - 0.019), (r + 0.0065, z - 0.017), (r + 0.0065, z + 0.017), (r + 0.0055, z + 0.019), (r - 0.001, z + 0.019)], "iron_dark", sides=36, origin=(0, PIPE_Y, 0))
    for s in (-1, 1):
        a, b = sorted((s * (r + 0.004), s * (r + 0.034)))
        p.box((a, PIPE_Y - 0.007, z - 0.018), (b, PIPE_Y - 0.001, z + 0.018), "iron_dark", bevel=0.002)
        p.box((a, PIPE_Y + 0.001, z - 0.018), (b, PIPE_Y + 0.007, z + 0.018), "iron_dark", bevel=0.002)
        bolt(p, (s * (r + 0.021), PIPE_Y - 0.007, z), 0.008, 0.006, "steel_bare")
        bolt(p, (s * (r + 0.021), PIPE_Y + 0.007, z), 0.008, 0.006, "steel_bare", axis=(0, 1, 0))
    p.cylinder((0, PIPE_Y + r, z), (0, 0.0, z), 0.010, "iron_dark", sides=14)
    p.cylinder((0, -0.007, z), (0, 0.0, z), 0.032, "iron_dark", sides=24, bevel=0.002)


@piece("kit.facade.drain_pipe_300", replaces="none: facade dressing", tile_z=300)
def _(p):
    """One storey of cast-iron rainwater pipe. Stack every 300; the pipe's foot stands in the socket below."""
    mat = "steel_grey"
    p.cylinder((0, PIPE_Y, 0.0), (0, PIPE_Y, 1.52), PIPE_R, mat, sides=36, bevel=0.0)
    p.cylinder((0, PIPE_Y, 1.495), (0, PIPE_Y, 2.985), PIPE_R - 0.0004, mat, sides=36, bevel=0.0)
    pipe_socket(p, 1.60, mat)
    pipe_socket(p, 3.0, mat)
    for z in (0.62, 1.43, 2.30, 2.82):
        holderbat(p, z + p.rng.uniform(-0.012, 0.012))


@piece("kit.facade.drain_pipe_foot", replaces="none: facade dressing")
def _(p):
    """The bottom 75 cm: socket to receive drain_pipe_300, an access door, and a shoe that throws water clear onto a cement gully."""
    mat, r = "steel_grey", PIPE_R
    pipe_socket(p, 0.75, mat)
    path = [(0, PIPE_Y, 0.735), (0, PIPE_Y, 0.255)] + [(0, PIPE_Y - 0.115 * (1 - math.cos(t)) , 0.255 - 0.115 * math.sin(t)) for t in [math.radians(55) * i / 8 for i in range(1, 9)]]
    e = Vector(path[-1])
    d = Vector((0, -math.sin(math.radians(55)), -math.cos(math.radians(55))))
    path.append(tuple(e + d * 0.055))
    p.tube(path, r, mat, sides=40, smooth=50)
    q = e + d * 0.040
    p.cylinder(q, e + d * 0.064, r + 0.009, mat, sides=36, bevel=0.003)
    p.cylinder(e + d * 0.0642, e + d * 0.0655, r - 0.007, "plastic_black", sides=36, bevel=0.0)          # the dark mouth
    # Access door on the front of the pipe, two straps and bolts.
    p.box((-0.040, PIPE_Y - r - 0.012, 0.385), (0.040, PIPE_Y - r + 0.022, 0.515), mat, bevel=0.007, segments=3)
    for z in (0.402, 0.498):
        for s in (-1, 1):
            bolt(p, (s * 0.027, PIPE_Y - r - 0.012, z), 0.007, 0.005, "steel_bare")
    holderbat(p, 0.575)
    holderbat(p, 0.310)
    # Gully: a cement dish cast on the footpath.
    rim = 0.032
    frame(p, (-0.17, -0.40, 0.17, -0.002), (-0.125, -0.355, 0.125, -0.050), 0.0, rim, "concrete", plane="xy", bevel=0.006)
    p.sheet(lambda u, v: (-0.130 + 0.260 * u, -0.360 + 0.315 * v, 0.024 - 0.017 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** 0.6), 10, 10, "concrete", (0.26, 0.315))


def saddle(p, x, y, z, r, mat="steel_bare"):
    pts = [(x + (r + 0.0015) * math.cos(a), y - (r + 0.0015) * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]]
    out = [(x + r + 0.018, -0.0008)] + [(x + r + 0.0015, -0.0008)] + pts + [(x - r - 0.0015, -0.0008), (x - r - 0.018, -0.0008), (x - r - 0.018, -0.0024), (x - r - 0.0035, -0.0024)]
    out += [(x + (r + 0.0035) * math.cos(a), y - (r + 0.0035) * math.sin(a)) for a in [math.pi * i / 10 for i in range(10, -1, -1)]] + [(x + r + 0.0035, -0.0024), (x + r + 0.018, -0.0024)]
    p.extrude(out, 0.014, mat, plane="xy", at=z - 0.007, bevel=0.0)
    for s in (-1, 1):
        p.cylinder((x + s * (r + 0.011), -0.0022, z), (x + s * (r + 0.011), -0.005, z), 0.0032, mat, sides=12, bevel=0.0008)


@piece("kit.facade.meter_board", replaces="none: facade dressing")
def _(p):
    """A supply board on battens: two sealed meters, main switch, three cut-outs under a sheet hood. Conduits enter below and leave above."""
    w, z0, z1 = 0.30, 0.095, 0.830
    for z in (0.17, 0.74):
        p.box((-w + 0.02, -0.022, z - 0.022), (w - 0.02, 0.0, z + 0.022), "wood_dark", bevel=0.003, grain="x")
    edges = [-w, -0.103, 0.098, w]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):       # three boards, joints open a hair
        p.box((a + 0.0008, -0.040 - i % 2 * 0.0006, z0), (b - 0.0008, -0.022, z1), "teak", bevel=0.0022, grain="z")
    for x in (-0.262, 0.0, 0.262):
        for z in (0.17, 0.74):
            p.cylinder((x, -0.0400, z), (x, -0.0430, z), 0.0065, "steel_bare", sides=14, bevel=0.0012)
    f = -0.0405
    for n, x in enumerate((-0.150, 0.105)):          # meters: moulded base, clear cover, a small dark display, blank label
        zc = 0.625
        p.box((x - 0.090, f - 0.048, zc - 0.125), (x + 0.090, f, zc + 0.125), "plastic_white" if n else "steel_cream", bevel=0.010, segments=3)
        p.box((x - 0.080, f - 0.098, zc - 0.045), (x + 0.080, f - 0.046, zc + 0.115), "plastic_white" if n else "steel_cream", bevel=0.012, segments=4)
        p.box((x - 0.060, f - 0.1005, zc + 0.030), (x + 0.060, f - 0.096, zc + 0.090), "glass_window", bevel=0.0015)
        p.box((x - 0.062, f - 0.0995, zc - 0.028), (x + 0.030, f - 0.0965, zc + 0.012), "sign_face", bevel=0.0008)
        p.cylinder((x + 0.052, f - 0.097, zc - 0.008), (x + 0.052, f - 0.1025, zc - 0.008), 0.0075, "plastic_black", sides=20, bevel=0.0015)
        p.box((x - 0.078, f - 0.066, zc - 0.118), (x + 0.078, f - 0.046, zc - 0.052), "plastic_black" if n else "steel_grey", bevel=0.005, segments=3)
        for s in (-1, 1):
            p.cylinder((x + s * 0.060, f - 0.065, zc - 0.085), (x + s * 0.060, f - 0.070, zc - 0.085), 0.0065, "brass", sides=14, bevel=0.0012)
        p.tube([(x + 0.060, f - 0.070, zc - 0.089), (x + 0.064, f - 0.072, zc - 0.104), (x + 0.060, f - 0.070, zc - 0.118)], 0.0010, "steel_bare", sides=6)   # seal wire
        p.cylinder((x + 0.060, f - 0.066, zc - 0.124), (x + 0.060, f - 0.074, zc - 0.124), 0.007, "steel_bare", sides=16, bevel=0.0015)
    # Main switch: cast box with a side lever.
    p.box((-0.255, f - 0.075, 0.175), (-0.105, f, 0.390), "steel_grey", bevel=0.008, segments=3)
    p.box((-0.243, f - 0.0815, 0.187), (-0.117, f - 0.073, 0.378), "steel_grey", bevel=0.004)
    for dx in (-0.232, -0.128):
        for z in (0.198, 0.367):
            p.cylinder((dx, f - 0.081, z), (dx, f - 0.0855, z), 0.005, "steel_bare", sides=12, bevel=0.0012)
    p.cylinder((-0.106, f - 0.038, 0.285), (-0.088, f - 0.038, 0.285), 0.015, "iron_dark", sides=20)
    p.box((-0.0955, f - 0.049, 0.280), (-0.0875, f - 0.027, 0.375), "iron_dark", bevel=0.003)
    p.cylinder((-0.0915, f - 0.038, 0.360), (-0.0915, f - 0.038, 0.405), 0.0095, "plastic_black", sides=18, bevel=0.003)
    # Ceramic cut-outs, the last one replaced in black.
    for i, x in enumerate((-0.020, 0.075, 0.170)):
        m = "plastic_black" if i == 2 else "ceramic"
        p.box((x - 0.036, f - 0.026, 0.215), (x + 0.036, f, 0.355), m, bevel=0.005, segments=3)
        p.box((x - 0.029, f - 0.052, 0.240), (x + 0.029, f - 0.024, 0.330), m, bevel=0.007, segments=3)
        p.box((x - 0.022, f - 0.066, 0.270), (x + 0.022, f - 0.050, 0.300), m, bevel=0.006, segments=3)
    # Wiring clipped to the board between the parts.
    for i, x in enumerate((-0.020, 0.075, 0.170)):
        p.tube(bent([(x, f - 0.006, 0.352), (x, f - 0.006, 0.425 + 0.012 * i), (0.090 + 0.016 * i, f - 0.006, 0.425 + 0.012 * i), (0.090 + 0.016 * i, f - 0.006, 0.505)], 0.014), 0.0036, ("facade_steel_red", "plastic_black", "cloth_green")[i], sides=8)
        p.tube(bent([(x, f - 0.006, 0.218), (x, f - 0.006, 0.150 - 0.010 * i), (0.232 + 0.008 * i, f - 0.006, 0.150 - 0.010 * i), (0.232 + 0.008 * i, f - 0.006, 0.100)], 0.012), 0.0036, ("facade_steel_red", "plastic_black", "cloth_green")[i], sides=8)
    p.tube(bent([(-0.165, f - 0.007, 0.388), (-0.165, f - 0.007, 0.505)], 0.01), 0.0065, "plastic_black", sides=10)
    # Conduits: supply up from the ground on the left, house runs on the right and out at the top.
    for x, r in ((-0.180, 0.0160), (0.240, 0.0125)):
        p.cylinder((x, -0.0215 - r * 0.0 - 0.034, 0.0), (x, -0.0555, z0 + 0.082 if x < 0 else z0 + 0.020), r, "plastic_white" if x > 0 else "steel_bare", sides=20)
        p.cylinder((x, -0.0555, z0 - 0.026), (x, -0.0555, z0 + 0.004), r + 0.004, "plastic_white" if x > 0 else "steel_bare", sides=20)
    p.cylinder((-0.150, -0.060, 0.742), (-0.150, -0.060, 0.900), 0.0160, "steel_bare", sides=20)
    p.cylinder((-0.150, -0.060, 0.748), (-0.150, -0.060, 0.768), 0.0205, "steel_bare", sides=20)
    # Folded sheet hood with a front lip.
    hood = [(0.0, 0.868), (-0.150, 0.838), (-0.176, 0.832), (-0.178, 0.812), (-0.1765, 0.812), (-0.1745, 0.8305), (-0.150, 0.8362), (0.0, 0.8662)]
    loft(p, hood, spread(-w, w, 10), "facade_galvanised", disp=lambda x, a, b, k: (0, 0, -0.004 * abs(a) / 0.17 * math.sin(x * 7 + 0.6)), smooth=30)
    for s in (-1, 1):
        p.extrude([(-0.022, 0.700), (-0.030, 0.700), (-0.165, 0.832), (-0.022, 0.8605)], 0.002, "facade_galvanised", plane="yz", at=s * (w - 0.006) - 0.001, bevel=0.0)


@piece("kit.facade.wall_conduit_bundle_300", replaces="none: facade dressing", tile_z=300)
def _(p):
    """One storey of services: three conduits, a tied hank of cables and a joint box. Ends match, so it stacks every 300."""
    runs = ((-0.100, 0.0160, "plastic_white"), (-0.052, 0.0125, "plastic_white"), (-0.008, 0.0125, "steel_bare"))
    phase = p.rng.random() * 9
    for i, (x, r, m) in enumerate(runs):
        y = -r - 0.004
        def at(z, i=i, x=x, y=y):           # conduits bow a few millimetres between saddles
            k = math.sin(math.pi * z / 3.0)
            return (x + 0.004 * k * math.sin(z * 2.2 + i * 2 + phase), y - 0.002 * k, z)
        p.tube([at(z) for z in spread(0.0, 3.0, 24)], r, m, sides=20)
        for z in (0.35, 0.95, 1.95, 2.60):
            c = at(z)
            saddle(p, c[0], c[1], z + (i % 2) * 0.03, r + 0.0008)
        z = 1.30 + 0.16 * i
        c = at(z)
        p.cylinder((c[0], c[1], z - 0.035), (c[0], c[1], z + 0.035), r + 0.0035, m, sides=20)
    # Cables: old copper pairs and slim fibre, tied to a wire at intervals.
    kinds = ((0.0062, "plastic_black"), (0.0062, "plastic_black"), (0.0050, "steel_grey"), (0.0040, "plastic_white"), (0.0036, "steel_yellow"), (0.0050, "plastic_black"), (0.0036, "plastic_white"))
    ties = (0.0, 0.42, 0.98, 1.52, 2.08, 2.62, 3.0)
    for i, (r, m) in enumerate(kinds):
        a0, pts = i * 2.4, []
        for z in spread(0.0, 3.0, 60):
            lo = max(t for t in ties if t <= z)
            hi = min((t for t in ties if t > z), default=3.0)
            k = math.sin(math.pi * (z - lo) / (hi - lo)) if hi > lo else 0.0
            spreadout = 0.0085 + 0.010 * k
            a = a0 + 0.35 * math.sin(math.pi * z / 3.0) * math.sin(z * 2.0 + i)
            pts.append((0.062 + 0.006 * k * math.sin(lo * 5) + spreadout * math.cos(a), -0.0215 - 0.004 * k + spreadout * 0.8 * math.sin(a), z))
        p.tube(pts, r, m, sides=8)
    for z in ties[1:-1]:
        ring(p, (0.062, -0.0215, z), 0.0175, 0.0024, "plastic_white", normal="z", squash=0.92, n=16, sides=6)
        p.tube([(0.062, -0.002, z), (0.062, -0.012, z)], 0.003, "steel_bare", sides=6)
        p.tube([(0.076, -0.033, z), (0.090, -0.046, z + 0.006)], 0.0016, "plastic_white", sides=6)      # tail of the tie
    # Joint box with a lid that has been opened before: one screw missing.
    p.box((-0.085, -0.066, 2.18), (0.030, -0.001, 2.34), "steel_grey", bevel=0.005, segments=3)
    p.box((-0.089, -0.073, 2.176), (0.034, -0.064, 2.344), "steel_grey", bevel=0.003, rot=(0, 0.8, 0))
    for x, z in ((-0.076, 2.19), (0.021, 2.19), (-0.076, 2.33)):
        p.cylinder((x, -0.0725, z), (x, -0.0765, z), 0.0045, "steel_bare", sides=12, bevel=0.001)
    p.tube(bent([(0.030, -0.030, 2.23), (0.050, -0.034, 2.23), (0.060, -0.036, 2.18), (0.060, -0.036, 2.10)], 0.02), 0.005, "plastic_black", sides=8)


# ------------------------------------------------------------ roof
@piece("kit.facade.roof_stair_room", replaces="AddRoof stair room")
def _(p):
    """The stair head on the roof. Pivot: floor, centre of the 260 x 240 footprint; the door faces -Y. Closed box, no interior."""
    hx, hy, h, t = 1.30, 1.20, 2.35, 0.125
    wall = "wall_cream"
    dx, dw, dh = 0.0, 0.50, 2.07
    frame(p, (-hx, 0, hx, h), (dx - dw, 0, dx + dw, dh), -hy, t, wall, bevel=0.010)
    p.box((-hx, hy - t, 0.0), (hx, hy, h), wall, bevel=0.010, segments=3, grain="z")
    wy, ww, wz0, wz1 = 0.10, 0.33, 1.25, 1.85
    for s in (-1, 1):
        at = hx - t if s > 0 else -hx
        frame(p, (-hy + t - 0.004, 0, hy - t + 0.004, h), (wy - ww, wz0, wy + ww, wz1), at + (-0.0015 if s > 0 else 0.0015), t, wall, plane="yz", bevel=0.0)
        x = s * (hx - 0.075)                      # ventilator: frame, three bars, wired glass
        a, b = sorted((x - 0.022, x + 0.022))
        frame(p, (wy - ww, wz0, wy + ww, wz1), (wy - ww + 0.045, wz0 + 0.045, wy + ww - 0.045, wz1 - 0.045), a, b - a, "paint_frame", plane="yz")
        p.box((x - 0.003, wy - ww + 0.04, wz0 + 0.04), (x + 0.003, wy + ww - 0.04, wz1 - 0.04), "glass_window", bevel=0.0)
        for i in range(1, 6):
            yb = wy - ww + 2 * ww * i / 6
            p.cylinder((s * (hx - 0.035), yb, wz0 - 0.005), (s * (hx - 0.035), yb, wz1 + 0.005), 0.007, "iron_dark", sides=12)
        a, b = sorted((s * (hx - t + 0.01), s * (hx + 0.045)))
        p.box((a, wy - ww - 0.06, wz0 - 0.045), (b, wy + ww + 0.06, wz0 + 0.001), "trim_light", bevel=0.006, grain="y")
        a, b = sorted((s * (hx - t + 0.01), s * (hx + 0.085)))
        p.box((a, wy - ww - 0.08, wz1 - 0.001), (b, wy + ww + 0.08, wz1 + 0.045), "trim_light", bevel=0.006, grain="y")
    # Cement skirting, broken at the door.
    for a, b in ((-hx - 0.012, dx - dw - 0.002), (dx + dw + 0.002, hx + 0.012)):
        p.box((a, -hy - 0.012, 0.0), (b, -hy + 0.02, 0.18), "plinth", bevel=0.006, grain="x")
    p.box((-hx - 0.012, hy - 0.02, 0.0), (hx + 0.012, hy + 0.012, 0.18), "plinth", bevel=0.006, grain="x")
    for s in (-1, 1):
        a, b = sorted((s * (hx - 0.02), s * (hx + 0.012)))
        p.box((a, -hy + 0.019, 0.0), (b, hy - 0.019, 0.1795), "plinth", bevel=0.006, grain="y")
    # Roof slab: edge beam, drip groove, and a screed laid to fall, with a parapet kerb of brick on edge.
    p.box((-1.40, -1.30, h + 0.010), (1.40, 1.30, h + 0.105), "concrete", bevel=0.010, segments=3, grain="x")
    p.box((-1.36, -1.26, h - 0.002), (1.36, 1.26, h + 0.014), "concrete", bevel=0.004, grain="x")
    p.sheet(lambda u, v: (-1.375 + 2.75 * u, -1.275 + 2.55 * v, h + 0.1035 + 0.0165 * (1 - abs(2 * u - 1) ** 3) * (1 - abs(2 * v - 1) ** 3)), 12, 12, "plinth", (2.75, 2.55))
    # Plank door on ledges, in a rough frame.
    y = -hy + 0.045
    for s in (-1, 1):
        a, b = sorted((dx + s * dw, dx + s * (dw - 0.055)))
        p.box((a, y - 0.030, 0.0), (b, y + 0.055, dh), "wood_dark", bevel=0.004, grain="z")
    p.box((dx - dw + 0.053, y - 0.029, dh - 0.055), (dx + dw - 0.053, y + 0.055, dh), "wood_dark", bevel=0.004, grain="x")
    p.box((dx - dw - 0.03, -hy - 0.055, -0.0), (dx + dw + 0.03, -hy + 0.06, 0.045), "concrete", bevel=0.008, segments=3, grain="x")
    n, x0, x1 = 6, dx - dw + 0.058, dx + dw - 0.058
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        o = p.rng.uniform(-0.002, 0.002)
        p.box((a + 0.0014, y - 0.012 + o, 0.056 + p.rng.uniform(0, 0.007)), (b - 0.0014, y + 0.014 + o, dh - 0.060), "teak", bevel=0.003, grain="z")
    for z in (0.32, 1.02, 1.74):
        p.box((x0 + 0.03, y - 0.034, z - 0.055), (x1 - 0.03, y - 0.0145, z + 0.055), "teak", bevel=0.005, grain="x")
        for i in range(n):
            xb = x0 + (x1 - x0) * (i + 0.5) / n
            for dz in (-0.026, 0.026):
                p.cylinder((xb + 0.02 * (1 if dz > 0 else -1), y - 0.0335, z + dz), (xb + 0.02 * (1 if dz > 0 else -1), y - 0.0365, z + dz), 0.0045, "iron_dark", sides=8, bevel=0.001)
    for z in (0.32, 1.74):              # tee hinges over the ledges
        p.extrude([(x0 - 0.004, z - 0.020), (x0 + 0.36, z - 0.008), (x0 + 0.375, z), (x0 + 0.36, z + 0.008), (x0 - 0.004, z + 0.020)], 0.005, "iron_dark", at=y - 0.0395, bevel=0.0012)
        p.cylinder((x0 - 0.006, y - 0.040, z - 0.045), (x0 - 0.006, y - 0.040, z + 0.045), 0.007, "iron_dark", sides=12)
    p.box((x1 - 0.105, y - 0.019, 1.185), (x1 - 0.010, y - 0.010, 1.225), "iron_dark", bevel=0.002)
    p.cylinder((x1 - 0.13, y - 0.024, 1.205), (x1 + 0.025, y - 0.024, 1.205), 0.0068, "iron_dark", sides=12)
    p.tube(bent([(x1 - 0.045, y - 0.012, 1.05), (x1 - 0.045, y - 0.050, 1.05), (x1 - 0.045, y - 0.050, 1.15), (x1 - 0.045, y - 0.012, 1.15)], 0.016), 0.0065, "iron_dark", sides=10)
    # Bulkhead lamp and its conduit.
    p.cylinder((dx, -hy, 2.215), (dx, -hy - 0.035, 2.215), 0.075, "iron_dark", sides=32, bevel=0.004)
    p.lathe([(0.060, 0.0), (0.060, 0.012), (0.052, 0.034), (0.032, 0.050), (0.0, 0.056)], "lamp_warm", sides=28)
    from mathutils import Matrix
    p.objects[-1].data.transform(Matrix.Translation((dx, -hy - 0.034, 2.215)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    for r in (0.064,):
        ring(p, (dx, -hy - 0.052, 2.215), r, 0.0036, "iron_dark", n=28)
    for a in (0.0, math.pi / 2):
        c, s = math.cos(a), math.sin(a)
        p.tube([(dx + 0.064 * c * k, -hy - 0.052 - 0.042 * (1 - k * k), 2.215 + 0.064 * s * k) for k in spread(-1, 1, 12)], 0.0032, "iron_dark", sides=8)
    p.tube(bent([(dx + 0.07, -hy - 0.012, 2.215), (hx - 0.16, -hy - 0.012, 2.215), (hx - 0.16, -hy - 0.012, 0.250), (hx - 0.16, -hy - 0.024, 0.200), (hx - 0.16, -hy - 0.024, 0.006)], 0.06), 0.0105, "plastic_white", sides=14)


@piece("kit.facade.roof_aerial", replaces="AddRoof aerial")
def _(p):
    """A television aerial on a galvanised mast, 260 to the tip. The elements stand in the 70 x 4 plane."""
    p.cylinder((0, 0, 0.002), (0, 0, 1.40), 0.0190, "facade_galvanised", sides=20)
    p.cylinder((0, 0, 1.34), (0, 0, 2.585), 0.0145, "facade_galvanised", sides=20)
    p.lathe([(0.0, 2.600), (0.012, 2.597), (0.017, 2.585), (0.017, 2.565)], "plastic_black", sides=20)
    p.cylinder((0, 0, 1.335), (0, 0, 1.405), 0.0215, "iron_dark", sides=20)
    p.box((-0.075, -0.020, 0.0), (0.075, 0.020, 0.010), "iron_dark", bevel=0.002)
    for s in (-1, 1):
        p.extrude([(s * 0.018, 0.009), (s * 0.068, 0.009), (s * 0.018, 0.090)], 0.006, "iron_dark", at=-0.003, bevel=0.0012)
        bolt(p, (s * 0.058, 0.0, 0.010), 0.008, 0.007, "steel_bare", axis=(0, 0, 1))
    # Main array: boom along X, elements shorten toward the front; one is bent from a crow.
    zb, yb = 2.300, 0.0
    p.box((-0.350, yb - 0.0085, zb - 0.0085), (0.350, yb + 0.0085, zb + 0.0085), "steel_bare", bevel=0.0015, grain="x")
    p.box((-0.045, -0.0195, zb - 0.030), (0.045, 0.0195, zb + 0.030), "iron_dark", bevel=0.004)
    for i, x in enumerate((-0.335, -0.150, -0.075, 0.110, 0.185, 0.260, 0.335)):
        l = 0.215 - 0.016 * i
        tip = 0.030 if i == 4 else 0.0
        p.tube([(x, yb, zb - l), (x, yb, zb + l * 0.5), (x + tip * 0.35, yb, zb + l * 0.8), (x + tip, yb, zb + l)], 0.0040, "steel_bare", sides=10)
        p.box((x - 0.011, yb - 0.0125, zb - 0.011), (x + 0.011, yb + 0.0125, zb + 0.011), "plastic_black", bevel=0.002)
    loop = bent([(-0.225, 0, zb), (-0.225, 0, zb + 0.185), (-0.195, 0, zb + 0.185), (-0.195, 0, zb - 0.185), (-0.225, 0, zb - 0.185), (-0.225, 0, zb - 0.002)], 0.015)
    p.tube(loop, 0.0048, "steel_bare", sides=10)
    p.box((-0.235, -0.0190, zb - 0.026), (-0.185, 0.0190, zb + 0.026), "plastic_black", bevel=0.005, segments=3)
    # The second, older bar above it.
    p.tube([(-0.280, 0, 2.488), (-0.10, 0, 2.472), (0.10, 0, 2.470), (0.280, 0, 2.476)], 0.0055, "steel_bare", sides=10)
    p.box((-0.028, -0.019, 2.450), (0.028, 0.019, 2.492), "plastic_black", bevel=0.004)
    # Coaxial lead taped down the mast, with a spare coil.
    pts = bent([(-0.200, -0.012, zb - 0.024), (-0.200, -0.013, zb - 0.075), (-0.090, -0.016, zb - 0.125), (-0.022, -0.019, zb - 0.150), (-0.018, -0.018, zb - 0.330)], 0.06)
    pts += [(-0.018 + 0.006 * math.sin(z * 4), -0.0165 + 0.003 * math.sin(z * 6), z) for z in spread(1.95, 0.06, 26)]
    p.tube(pts, 0.0033, "plastic_black", sides=8)
    for z in (1.86, 1.42, 1.02, 0.66, 0.30):
        p.cylinder((0, 0, z - 0.011), (0, 0, z + 0.011), 0.0205 if z < 1.4 else 0.0175, "plastic_black", sides=18, bevel=0.0008)
    for k in range(3):
        ring(p, (0.004 * k - 0.002, -0.0225 - 0.0015 * k, 0.86), 0.068 + 0.004 * k, 0.0032, "plastic_black", squash=1.25, n=28)


# ------------------------------------------------------------ signs
def sign_board(p, w, d, h, hoods, sheets):
    """Folded steel tray with a recessed face, on wall cleats. Only the flat panel carries `sign_face`."""
    half, lip = w / 2, 0.024
    frame(p, (-half, 0, half, h), (-half + lip, lip, half - lip, h - lip), -d, d - 0.012, "steel_grey", bevel=0.0032, grain="x")
    face_y = -d + 0.012
    cuts = spread(-half + lip - 0.004, half - lip + 0.004, sheets)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        p.box((a + (0.0006 if i else 0), face_y - 0.0002, lip - 0.004), (b - 0.0006, face_y + 0.004, h - lip + 0.004), "sign_face", bevel=0.0006)
    # Dome screws just inside the frame, and cleats to the wall.
    n = max(4, round(w / 0.36))
    for i in range(n + 1):
        x = -half + 0.040 + (w - 0.080) * i / n
        for z in (lip + 0.012, h - lip - 0.012):
            p.cylinder((x, face_y, z), (x, face_y - 0.0030, z), 0.0048, "steel_bare", sides=12, bevel=0.0012)
    for x in spread(-half + 0.18, half - 0.18, max(1, round(w / 0.9))):
        p.box((x - 0.022, -0.016, 0.045), (x + 0.022, 0.0, h - 0.045), "iron_dark", bevel=0.002)
    # Light hoods: folded visors along the top edge with a slim tube tucked underneath.
    for x0, x1 in hoods:
        y0, top = -d + 0.020, h + 0.001
        prof = [(y0, top), (y0, top + 0.007), (-d - 0.006, top + 0.012), (-d - 0.026, top + 0.003), (-d - 0.030, top - 0.016), (-d - 0.0278, top - 0.016), (-d - 0.0240, top + 0.0012), (-d - 0.006, top + 0.0092), (-d + 0.002, top + 0.004), (-d + 0.002, top)]
        loft(p, prof, [x0, (x0 + x1) / 2, x1], "steel_grey", smooth=30)
        for x in (x0 + 0.004, x1 - 0.004):
            p.extrude([(-d + 0.001, top - 0.003), (-d + 0.001, top + 0.008), (-d - 0.006, top + 0.0108), (-d - 0.0255, top + 0.002), (-d - 0.0290, top - 0.015)], 0.0022, "steel_grey", plane="yz", at=x - 0.0011, bevel=0.0)
        p.cylinder((x0 + 0.018, -d - 0.011, top - 0.0045), (x1 - 0.018, -d - 0.011, top - 0.0045), 0.0062, "lamp_warm", sides=14, bevel=0.001)
        for x in (x0 + 0.012, x1 - 0.012):
            p.box((x - 0.009, -d - 0.0195, top - 0.012), (x + 0.009, -d - 0.001, top + 0.004), "plastic_white", bevel=0.002)


@piece("kit.facade.sign_board_300", replaces="NsSignboard, AddSign")
def _(p):
    sign_board(p, 3.00, 0.08, 0.44, [(-1.32, -0.62), (-0.35, 0.35), (0.62, 1.32)], 3)
    # The supply lead for the lamps leaves by the right-hand end.
    p.tube(bent([(1.325, -0.066, 0.4445), (1.372, -0.066, 0.4445), (1.372, -0.0045, 0.4445), (1.4955, -0.0045, 0.4445), (1.4955, -0.0045, 0.300)], 0.010), 0.0035, "plastic_black", sides=8)


@piece("kit.facade.sign_board_144", replaces="KsAddSignBoard")
def _(p):
    sign_board(p, 1.44, 0.06, 0.40, [(-0.42, 0.42)], 1)


@piece("kit.facade.blade_sign", replaces="NsGroundShutterShop blade sign")
def _(p):
    """A projecting sign, square to the wall: 5 thick along X, 62 out along -Y, 47 high, readable from both ends of the street."""
    y0, y1, h = -0.640, -0.060, 0.430
    lip = 0.022
    frame(p, (y0, 0.0, y1, h), (y0 + lip, lip, y1 - lip, h - lip), -0.025, 0.050, "steel_grey", plane="yz", bevel=0.0045, grain="y")
    p.box((-0.0175, y0 + lip - 0.004, lip - 0.004), (0.0175, y1 - lip + 0.004, h - lip + 0.004), "sign_face", bevel=0.0010)
    for s in (-1, 1):
        for y in (y0 + lip + 0.012, y1 - lip - 0.012):
            for z in (lip + 0.012, h - lip - 0.012):
                p.cylinder((s * 0.0170, y, z), (s * 0.0205, y, z), 0.0048, "steel_bare", sides=12, bevel=0.0012)
    # Wall plate and two arms; the upper arm runs over the sign and carries it by straps, with a scroll beneath it at the wall.
    p.box((-0.034, -0.009, 0.010), (0.034, 0.0, 0.470), "iron_dark", bevel=0.0025)
    for z in (0.045, 0.235, 0.435):
        for x in (-0.020, 0.020):
            bolt(p, (x, -0.009, z), 0.0075, 0.006, "steel_bare")
    p.box((-0.010, -0.660, 0.446), (0.010, -0.006, 0.464), "iron_dark", bevel=0.002, grain="y")
    p.cylinder((0, -0.655, 0.455), (0, -0.672, 0.455), 0.0145, "iron_dark", sides=20, bevel=0.004)
    for y in (y0 + 0.09, y1 - 0.09):
        for s in (-1, 1):
            a, b = sorted((s * 0.0115, s * 0.0095))
            p.box((s * 0.0105 - 0.0016, y - 0.013, 0.424), (s * 0.0105 + 0.0016, y + 0.013, 0.470), "steel_bare", bevel=0.0006)
        p.cylinder((-0.017, y, 0.455), (0.017, y, 0.455), 0.0055, "steel_bare", sides=12)
    for z in (0.080, 0.330):
        p.box((-0.007, y1 - 0.004, z - 0.012), (0.007, -0.006, z + 0.012), "iron_dark", bevel=0.002, grain="y")


# ------------------------------------------------------------ awnings and the tin canopy
def awning(p, width, colour, pale="cloth", patch=None):
    """Striped cotton canvas laced to a steel frame. Pivot: wall, footpath level. Valance hem at 210, nothing lower."""
    half, wall_z, bar_y, bar_z = width / 2, 2.715, -1.205, 2.372
    stripes = round(width / 0.20)
    sw = width / stripes
    rafters = spread(-half + 0.025, half - 0.025, 2 if width < 2.4 else 3)
    phase = p.rng.random() * 40

    def path(s):
        """0..1 is the slope, 1..1.25 turns over the front bar, 1.25..2 is the valance (z then depends on the scallop)."""
        if s <= 1:
            return -0.012 + (bar_y + 0.012) * s, wall_z + (bar_z + 0.0185 - wall_z) * s
        t = min(1.0, (s - 1) / 0.25)
        a = math.radians(90 + 75 * t)
        return bar_y + 0.0185 * math.cos(a), bar_z + 0.0185 * math.sin(a)

    def cloth(x, s, w):
        y, z = path(s)
        gap = next((((x - a) / (b - a)) for a, b in zip(rafters, rafters[1:]) if a <= x <= b), 0.0)
        belly = math.sin(math.pi * min(1, max(0, gap)))
        if s <= 1:
            fold = 0.0090 * noise.noise((x * 2.6 + s * 1.8 + phase, s * 2.4, 0)) + 0.0040 * noise.noise((x * 9 + phase, s * 3.5 - x * 2, 4))
            z -= 0.038 * belly ** 0.8 * math.sin(math.pi * s ** 1.25) + fold * math.sin(math.pi * s)
            return x, y, z + 0.0125 * math.sin(math.pi * min(1.0, s * 1.02)) ** 0.2
        if s <= 1.25:
            return x, y, z
        d = (s - 1.25) / 0.75
        arch = math.sqrt(max(0.0, 1 - (2 * w - 1) ** 2))
        hem = 2.1015 + 0.052 * (1 - arch) ** 1.0
        flutter = 0.016 * d * noise.noise((x * 3.1 + phase, 7, 0)) + 0.007 * d * math.cos(2 * math.pi * w)
        return x, max(-1.246, y - 0.002 + flutter - 0.006 * d), z + (hem - z) * d

    rows = [0, 0.05, 0.12, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.88, 0.95, 1.0, 1.06, 1.12, 1.18, 1.25, 1.40, 1.55, 1.70, 1.85, 2.0]
    m = len(rows) - 1
    for i in range(stripes):
        a = -half + i * sw
        lap = 0.0 if i % 2 == 0 else 0.0065       # pale strips run under the coloured ones and are stitched there
        drop = 0.0 if i % 2 == 0 else 0.0022

        def fn(u, v, a=a, lap=lap, drop=drop):
            j = min(m - 1, int(v * m))
            s = rows[j] + (rows[j + 1] - rows[j]) * (v * m - j)
            x = a - lap + (sw + 2 * lap) * u
            w = min(1.0, max(0.0, (x - a) / sw))
            x, y, z = cloth(x, s, w)
            return x, y + (drop if s > 1.1 else 0), z - (drop if s <= 1.1 else 0) + (0.004 if lap and s >= 2.0 else 0)
        p.sheet(fn, 10, m, colour if i % 2 == 0 else pale, (sw, 1.62), thickness=0.0016)
        # Bound hem along the scallop.
        p.tube([tuple(Vector(cloth(a + sw * t, 2.0, t)) + Vector((0, drop, 0.0008))) for t in spread(0.0, 1.0, 12)], 0.0030, colour, sides=8)
    if patch:                                      # one mend: a square of the pale cloth, sewn down along its edge
        x0, x1, s0, s1 = patch
        over = lambda u, v, up=0.0034: tuple(Vector(cloth(x0 + (x1 - x0) * u + 0.004 * v, s0 + (s1 - s0) * v + 0.012 * u, 0.5)) + Vector((0, 0, up)))
        p.sheet(over, 8, 8, pale, (x1 - x0, (s1 - s0) * 1.24), thickness=0.0014)
        edge = [(0.05 + 0.9 * t, 0.05) for t in spread(0, 1, 23)] + [(0.95, 0.05 + 0.9 * t) for t in spread(0, 1, 23)] + [(0.95 - 0.9 * t, 0.95) for t in spread(0, 1, 23)] + [(0.05, 0.95 - 0.9 * t) for t in spread(0, 1, 23)]
        for a, b in zip(edge[::2], edge[1::2]):
            p.tube([over(*a, 0.0045), over(*b, 0.0045)], 0.0008, "facade_steel_red", sides=4)
    # Frame: wall rail, front bar, rafters, and stay rods from low on the wall.
    p.tube([(-half + 0.004, -0.018, wall_z - 0.018), (half - 0.004, -0.018, wall_z - 0.018)], 0.0125, "iron_dark", sides=14)
    p.tube([(-half - 0.010, bar_y, bar_z), (half + 0.010, bar_y, bar_z)], 0.0145, "iron_dark", sides=16)
    for x in rafters:
        p.tube([(x, -0.018, wall_z - 0.030), (x, bar_y, bar_z - 0.004)], 0.0095, "iron_dark", sides=12)
        p.box((x - 0.022, -0.007, wall_z - 0.080), (x + 0.022, 0.0, wall_z + 0.022), "iron_dark", bevel=0.002)
        for dz in (-0.064, 0.008):
            bolt(p, (x, -0.007, wall_z + dz), 0.0072, 0.006, "steel_bare")
        p.cylinder((x - 0.014, bar_y, bar_z), (x + 0.014, bar_y, bar_z), 0.0166, "iron_dark", sides=18)
    for s in (-1, 1):
        x = s * (half - 0.048)
        p.tube([(x, -0.012, 2.345), (x, -0.60, 2.338), (x, bar_y + 0.05, bar_z - 0.022)], 0.0070, "iron_dark", sides=10)
        p.box((x - 0.020, -0.006, 2.305), (x + 0.020, 0.0, 2.385), "iron_dark", bevel=0.002)
        for dz in (-0.028, 0.028):
            bolt(p, (x, -0.006, 2.345 + dz), 0.0065, 0.005, "steel_bare")
        ring(p, (x, -0.014, 2.345), 0.011, 0.0035, "iron_dark", normal="x", n=14)
    # Lacing to the wall rail, one loop at every seam.
    for i in range(1, stripes):
        x = -half + i * sw + p.rng.uniform(-0.01, 0.01)
        ring(p, (x, -0.0195, wall_z - 0.012), 0.0185, 0.0020, "cloth", normal="x", n=14, sides=6)


@piece("kit.facade.awning_canvas_220", replaces="AddOpenStall awning")
def _(p):
    awning(p, 2.20, "cloth_red")


@piece("kit.facade.awning_canvas_260", replaces="KsAddStall awning, TsBuildFront awning")
def _(p):
    awning(p, 2.60, "cloth_blue", patch=(0.322, 0.470, 0.55, 0.69))


@piece("kit.facade.awning_canvas_300", replaces="KsAddStall awning")
def _(p):
    awning(p, 3.00, "cloth_green")


@piece("kit.facade.shop_canopy_tin_260", replaces="KfBuildFront canopy")
def _(p):
    """Corrugated sheet on two purlins and three angle brackets, reach 110. Pivot: wall, footpath level; clear height 210 or more."""
    half, z0, z1, reach = 1.30, 2.640, 2.330, 1.10
    pitch, amp = 0.0765, 0.0092
    slope = math.atan2(z0 - z1, reach)
    plane = lambda y: z0 + (z1 - z0) * (-y / reach)
    # Four sheets side by side, each lapping one and a half corrugations; the third is a newer, painted replacement.
    sheets = 4
    span = (2 * half + 3 * 1.5 * pitch) / sheets
    for i in range(sheets):
        a = -half + i * (span - 1.5 * pitch)
        skew, short = p.rng.uniform(-0.004, 0.004), p.rng.uniform(0.0, 0.018)
        lift = 0.0033 * (i % 2)
        if i in (0, 3):
            skew = 0.0
        n = round(span / pitch * 10)

        def fn(u, v, a=a, skew=skew, short=short, lift=lift):
            x = a + span * u
            y = -0.006 - (reach - 0.012 - short) * v
            wave = amp * math.cos(2 * math.pi * (x + half) / pitch)
            sag = -0.006 * math.sin(math.pi * v) ** 2 * (1 + 0.6 * noise.noise((x * 3, v * 2, 3))) - 0.010 * max(0, v - 0.86) / 0.14 * max(0.0, noise.noise((x * 5, 9, i)))
            return x + skew * v, y, plane(y) + 0.030 + wave + lift + sag
        p.sheet(fn, n, 9, "steel_green" if i == 2 else "facade_galvanised", (span, 1.14), thickness=0.0012, smooth=60)
    # Purlins of angle iron, and three brackets: wall leg, arm and strut.
    for y in (-0.22, -0.90):
        z = plane(y) + 0.018
        p.box((-half + 0.03, y - 0.0025, z - 0.040), (half - 0.03, y + 0.0025, z - 0.0030), "iron_dark", bevel=0.0012, grain="x")
        p.box((-half + 0.03, y - 0.0020, z - 0.007), (half - 0.03, y + 0.036, z - 0.002), "iron_dark", bevel=0.0012, grain="x")
        for k in range(-5, 6):        # hook bolts with a dished washer on the crest
            crest = round((k * 0.236 + half) / pitch) * pitch - half
            zc = plane(y) + 0.030 + amp + 0.001
            p.lathe([(0.0165, -0.002), (0.012, 0.0025), (0.0055, 0.0035), (0.0055, 0.0095), (0.0, 0.0105)], "steel_bare", sides=16, origin=(crest, y + 0.012, zc))
    drop = 0.027
    for x in (-half + 0.09, 0.0, half - 0.09):
        a, b = (-0.004, plane(0) - drop), (-reach + 0.05, plane(-reach + 0.05) - drop)
        p.box((x - 0.019, -0.006, 2.115), (x + 0.019, 0.0, a[1] + 0.035), "iron_dark", bevel=0.0015, grain="z")
        p.box((x - 0.0025, -0.038, 2.120), (x + 0.0025, -0.004, a[1] + 0.030), "iron_dark", bevel=0.0012, grain="z")
        for (ya, za), (yb, zb) in ((a, b), ((-0.012, 2.150), (-0.70, plane(-0.70) - drop - 0.012))):
            L, ang = math.hypot(yb - ya, zb - za), math.degrees(math.atan2(zb - za, -(yb - ya)))
            ym, zm = (ya + yb) / 2, (za + zb) / 2
            for lo, hi in (((x + 0.003, ym - L / 2, zm - 0.017), (x + 0.0075, ym + L / 2, zm + 0.0160)), ((x + 0.0036, ym - L / 2, zm + 0.0125), (x + 0.036, ym + L / 2 - 0.0006, zm + 0.017))):
                p.box(lo, hi, "iron_dark", bevel=0.0012, grain="y", rot=(-ang, 0, 0), pivot=(x, ym, zm))
        for z in (2.145, 2.330, 2.560):
            bolt(p, (x - 0.011, -0.006, z), 0.0075, 0.007, "steel_bare")
        for y in (-0.66, -0.045):
            p.cylinder((x - 0.004, y, plane(y) - drop - 0.004), (x + 0.0125, y, plane(y) - drop - 0.004), 0.0065, "steel_bare", sides=8)
    # Cement flaunching seals the sheet to the wall.
    p.sheet(lambda u, v: (-half + 2 * half * u, -0.002 - 0.060 * v, plane(0) + 0.072 - 0.062 * v ** 1.3 + 0.004 * noise.noise((u * 14, v * 2, 5))), 40, 5, "concrete", (2.6, 0.09), thickness=0.005)

