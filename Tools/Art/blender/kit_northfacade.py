"""North facade family, part A: eight recessed windows. Part B: balconies, arcade, rowak, gate, quoins. Part C: cornices, parapets, roof,
scaffold, services. `--modules kit_northfacade` builds all of them; kit_northfacade_house.py assembles one corner house.

Pivot of a window: bottom centre of the clear opening on the wall face (y = 0). Joinery sits 18 cm back; hoods and sills come forward.
`opening` in the listing is the clear hole (width, height, head) in cm; make the hole in the wall 2 cm larger on each side.
120 x 135 is the opening every existing kit.window piece uses, so those designs can be swapped one for one.

SOURCED numbers
  * Existing kit sizes (120 x 135 window, 176 x 100 balcony, 200 mouldings, tall 1.1 x 2.4 m old windows, 15-25 cm reveals): project survey
    D:/PWWork/results/kolkata/buildings.md, sections 2, 4, 12.
  * Kharkhari: slanting blades fixed to an upright wooden rod, teak: https://www.joinpaperplanes.com/louvred-windows-in-kolkata/
  * Rowak, the raised ledge in front of the house: https://homegrown.co.in/homegrown-voices/kolkatas-disappearing-rowaks-once-shaped-a-culture-of-conversation
  * 1,000 l tank, 1100 diameter x 1220 high, 450 manhole: https://www.moglix.com/sintex-1000-litre-white-virgin-plastic-triple-layer-overhead-water-tank/mp/msn2qnwechreg3
  * Split outdoor unit 780 x 540 x 250: https://www.bajajfinserv.in/hindi/bmall/carrier-1-5-ton-3-star-bee-rating-inverter-split-ac-white-18k-3-star-austra/p/29185
  * Collapsible gate, IS 10521: 2 mm channels, pickets at most 120 apart when extended, 40 mm runners: https://law.resource.org/pub/in/bis/S03/is.10521.1983.pdf
  * Dish 60 x 65 cm offset, 40 mm feed holder: https://inverto.tv/dish/378/60-cm-steel-ku-off-set-dish-antenna
  (search extracts of those pages; no drawing of a real Kolkata house was measured)
ESTIMATED: every moulding section, louvre pitch 36 mm, brick 230 x 75 face with 10 mm joints, balcony castings, arcade 240 bays, rowak 45 high x 60 deep,
bamboo 70-90 mm at 1.2 m, cornice projections, concrete and riveted tank sizes."""
import math

from mathutils import Matrix, noise

import kit_northfacade_lib as nf
from kit_northfacade_lib import MOSSY, STUCCO, arc, opening
from pwkit import piece


def info(w, h, kind="rect", **more):
    return dict(opening=[w, h, kind], recess_cm=18, hole_margin_cm=2, **more)


# ------------------------------------------------------------ 1: louvred full height
@piece("kit.northfacade.window_louvred_tall", replaces="AddWindow, balcony door on old floors", **info(120, 240))
def _(p):
    """The tall kharkhari: floor-to-head louvred leaves, one ajar. Also the door behind a balcony."""
    w, h = 1.20, 2.40
    path = opening(w, h)
    nf.reveal(p, path)
    nf.architrave(p, path)
    nf.sill(p, w, project=0.050, drop=0.060, horn=0.13)
    for s in (-1, 1):
        nf.console(p, s * 0.665, h + 0.335, drop=0.33)
        p.box((s * 0.665 - 0.065, -0.030, h + 0.128), (s * 0.665 + 0.065, 0.02, h + 0.336), STUCCO, bevel=0.004)
    nf.hood(p, 1.52, h + 0.335)
    p.box((-0.52, -0.022, h + 0.165), (0.52, 0.02, h + 0.300), STUCCO, bevel=0.008)          # sunk frieze
    nf.frame_on(p, path, "paint_shutter", foot=0.045)
    half, y = w / 2 - 0.058, nf.RECESS - 0.005
    parts = [("l", 0.85), ("l", 1.0), ("l", 0.55)]
    nf.leaf(p, -half, y, 0.05, h - 0.060, half - 0.002, parts, "paint_shutter", yaw=-7)
    nf.leaf(p, half, y, 0.05, h - 0.060, half - 0.002, parts, "paint_shutter", yaw=64, hinge="right")
    # Low iron guard across the reveal: people stand here.
    for z in (0.10, 0.86):
        p.box((-0.605, 0.050, z - 0.011), (0.605, 0.062, z + 0.011), nf.IRON, bevel=0.002)
    for i in range(9):
        x = -0.52 + i * 0.13
        p.cylinder((x, 0.056, 0.10), (x, 0.056, 0.86), 0.0065, nf.IRON, sides=10)
    for i in range(8):
        nf.ribbon(p, nf.circle(-0.455 + i * 0.13, 0.775, 0.050, 18), 0.006, 0.012, nf.IRON, y=0.056, closed=True)
    nf.room(p, w, h, curtain=("home_cotton_ochre", -0.56, 0.10, h - 0.05, 0.12))


# ------------------------------------------------------------ 2: half louvre and a coloured fan
@piece("kit.northfacade.window_half_louvre_fan", replaces="AddWindow on old floors", **info(120, 195, "round"))
def _(p):
    w, h, spring = 1.20, 1.95, 1.35
    path = opening(w, h, "round")
    nf.reveal(p, path)
    nf.architrave(p, path, width=0.115)
    nf.sill(p, w)
    for s in (-1, 1):                                       # impost blocks where the arch springs, a keystone at the crown
        p.box((s * 0.665 - 0.078, -0.072, spring - 0.055), (s * 0.665 + 0.078, 0.02, spring + 0.040), STUCCO, bevel=0.010, segments=3)
        nf.console(p, s * 0.52, -0.084, reach=0.085, drop=0.17, width=0.08)
    p.extrude([(-0.055, h - 0.012), (0.055, h - 0.012), (0.085, h + 0.175), (-0.085, h + 0.175)], 0.115, STUCCO, at=-0.095, bevel=0.008)
    nf.frame_on(p, path, "northfacade_paint_brown", foot=0.05)
    y0 = nf.RECESS
    p.box((-0.546, y0 - 0.008, spring - 0.032), (0.546, y0 + 0.062, spring + 0.032), "northfacade_paint_brown", bevel=0.004, grain="x")
    # Fan: a hub, seven bars, coloured panes between.
    hub, rim, cols = 0.115, 0.544, ["red", "amber", "green", "blue", "green", "amber", "red"]
    zc = spring + 0.030
    n = len(cols)
    for i, c in enumerate(cols):
        a0, a1 = 180 - 180 * i / n, 180 - 180 * (i + 1) / n
        ring = arc(0, zc, rim + 0.006, a0, a1, 6) + arc(0, zc, hub - 0.006, a1, a0, 3)
        ring = [(x, z) for x, z in ring if z < h - 0.05]
        p.extrude(ring, 0.004, "northfacade_glass_" + c, at=y0 + 0.030 + 0.0006 * (i % 2), bevel=0.0)
        if i:
            a = math.radians(a0)
            nf.bar(p, (hub * math.cos(a), y0 + 0.028, zc + hub * math.sin(a)), (rim * math.cos(a), y0 + 0.028, zc + rim * math.sin(a)), 0.022, 0.036, "northfacade_paint_brown", bevel=0.003)
    nf.ribbon(p, arc(0, zc, 0.33, 178, 2, 24), 0.018, 0.030, "northfacade_paint_brown", y=y0 + 0.028)
    p.extrude(arc(0, zc, hub, 0, 180, 14), 0.040, "northfacade_paint_brown", at=y0 + 0.008, bevel=0.006)
    half, y = w / 2 - 0.058, y0 + 0.012
    for s, hinge in ((-1, "left"), (1, "right")):
        nf.leaf(p, s * half, y, 0.054, spring - 0.036, half - 0.002, [("l", 1.0), ("g", 1.0)], "northfacade_paint_brown", yaw=-s * p.rng.uniform(0, 1.5), hinge=hinge)
    p.tube([(0.03, y - 0.018, 0.62), (0.03, y - 0.045, 0.62), (0.03, y - 0.045, 0.73), (0.03, y - 0.018, 0.73)], 0.005, "brass", sides=8)
    nf.room(p, w, h, curtain=("home_cotton_madder", -0.55, 0.55, 0.72, 0.05))


# ------------------------------------------------------------ 3: grilled ground floor
@piece("kit.northfacade.window_grilled_ground", replaces="NsGroundHouse barred window", **info(120, 135))
def _(p):
    w, h = 1.20, 1.35
    path = opening(w, h)
    nf.reveal(p, path, proud=True)
    nf.sill(p, w, project=0.090, drop=0.10, horn=0.10)
    nf.sweep(p, [(-0.80, 0.02), (-0.80, 0), (0.80, 0), (0.80, 0.02)], [(-0.02, 0.0), (0.05, 0.0), (0.05, 0.05), (0.075, 0.06), (0.075, 0.085), (-0.02, 0.11)], STUCCO, at=h + 0.075, wear=0.003, fade=False)
    p.box((-0.69, -0.028, h - 0.004), (0.69, 0.02, h + 0.076), STUCCO, bevel=0.006)                                  # lintel band
    nf.frame_on(p, path, "northfacade_paint_blue", width=0.065, foot=0.055)
    iron, y = nf.IRON, 0.045
    # Grille let into the reveal: square bars through punched flats, a scrollwork row in the middle and spear tips on top.
    for z in (0.09, 0.47, 0.83, 1.22):
        p.box((-0.615, y - 0.004, z - 0.014), (0.615, y + 0.004, z + 0.014), iron, bevel=0.0015, grain="x")
    xs = [-0.525 + i * 0.105 for i in range(11)]
    for i, x in enumerate(xs):
        for lo, hi in ((0.012, 0.47), (0.83, 1.335)) if i % 2 else ((0.012, 1.335),):
            p.box((x - 0.0065, y - 0.0065, lo), (x + 0.0065, y + 0.0065, hi), iron, bevel=0.001, segments=1, rot=(0, 0, 0.0))
        p.lathe([(0.008, -0.018), (0.015, -0.010), (0.017, 0.0), (0.015, 0.010), (0.008, 0.018)], iron, sides=12, origin=(x, y, 0.28))
    for i in range(5):                                       # pairs of S-scrolls between the long bars
        c = -0.420 + i * 0.21
        for s in (-1, 1):
            q = nf.spiral(c + s * 0.046, 0.575, 0.012, 0.040, 90, 1.1 * s, 18)
            q2 = nf.spiral(c + s * 0.046, 0.725, 0.012, 0.040, 270, 1.1 * s, 18)
            nf.ribbon(p, q + list(reversed(q2)), 0.0095, 0.012, iron, y=y)
        nf.ribbon(p, nf.circle(c, 0.65, 0.024, 14), 0.0095, 0.012, iron, y=y, closed=True)
    y0 = nf.RECESS + 0.010                                   # four panelled leaves; the two on the right folded inwards
    lw = (w / 2 - 0.066) / 2
    nf.leaf(p, -w / 2 + 0.066, y0, 0.060, h - 0.068, lw * 2 - 0.002, [("p", 1), ("p", 0.9)], "northfacade_paint_blue")
    nf.leaf(p, w / 2 - 0.066, y0 + 0.03, 0.060, h - 0.068, lw * 2 - 0.002, [("p", 1), ("p", 0.9)], "northfacade_paint_blue", yaw=-78, hinge="right")
    nf.room(p, w, h, curtain=("home_cotton_indigo", 0.02, 0.56, h - 0.10, 0.10))


# ------------------------------------------------------------ 4: small stair window
@piece("kit.northfacade.window_stair_small", replaces="none: stair landings and flanks", **info(60, 90, "segment"))
def _(p):
    w, h, rise = 0.60, 0.90, 0.10
    path = opening(w, h, "segment", rise)
    nf.reveal(p, path)
    nf.architrave(p, path, width=0.075, proud=0.028)
    nf.sill(p, w, project=0.075, drop=0.065, horn=0.07)
    r = ((w / 2) ** 2 + rise ** 2) / (2 * rise)              # a thin label mould follows the segment
    t = math.degrees(math.asin((w / 2 + 0.10) / (r + 0.095)))
    nf.sweep(p, arc(0, h - r, r + 0.075, 90 + t, 90 - t, 16), [(0, -0.02), (0, 0.045), (0.012, 0.060), (0.034, 0.060), (0.048, 0.030), (0.048, -0.02)], STUCCO, plane="xz", side=-1, wear=0.0015, fade=False)
    nf.frame_on(p, path, "paint_frame", width=0.045, foot=0.04)
    y = nf.RECESS + 0.03
    p.box((-0.256, y - 0.016, 0.56), (0.256, y + 0.018, 0.60), "paint_frame", bevel=0.003, grain="x")
    for i in range(5):                                       # fixed boards above for air
        z = 0.632 + i * 0.043
        a = 0.254 if z < 0.80 else 0.225 - 0.03 * (i == 4)
        p.box((-a, y - 0.026, z - 0.0045), (a, y + 0.026, z + 0.0045), "paint_frame", bevel=0.002, segments=1, grain="x", rot=(36, 0, 0))
    p.box((-0.013, y - 0.013, 0.04), (0.013, y + 0.015, 0.56), "paint_frame", bevel=0.002, grain="z")
    p.box((-0.255, y - 0.012, 0.29), (0.255, y + 0.014, 0.315), "paint_frame", bevel=0.002, grain="x")
    for x0, x1, z0, z1, g in ((-0.256, -0.012, 0.039, 0.291, "glass_window"), (0.012, 0.256, 0.039, 0.291, "northfacade_glass_green"), (-0.256, -0.012, 0.314, 0.561, "northfacade_glass_amber"), (0.012, 0.256, 0.314, 0.561, "glass_window")):
        p.box((x0, y, z0), (x1, y + 0.004, z1), g, bevel=0.0, rot=(p.rng.uniform(-0.5, 0.5), 0, 0))
    for x in (-0.20, -0.10, 0.0, 0.10, 0.20):
        p.cylinder((x, 0.10, -0.004), (x, 0.10, h - 0.008 - (x / 0.3) ** 2 * rise), 0.0065, nf.IRON, sides=10)
    p.box((-0.305, 0.095, 0.42), (0.305, 0.101, 0.445), nf.IRON, bevel=0.0015)
    nf.room(p, w, h, depth=0.35)


# ------------------------------------------------------------ 5: paired arches
@piece("kit.northfacade.window_paired_arched", replaces="AddWindow, feature bay", **info(160, 200, "pair", hole="two round heads 66 wide, 28 cm apart; or one 160 x 200 hole: the piece fills the middle"))
def _(p):
    cw, h, spring = 0.66, 1.85, 1.52
    xs = (-0.47, 0.47)
    # The spandrel plate closes a plain rectangular 160 x 200 hole.
    holes = [opening(cw + 0.05, h + 0.025, "round", x=x, z=-0.03) for x in xs]
    p.extrude([(-0.83, -0.031), (0.83, -0.031), (0.83, 2.03), (-0.83, 2.03)], 0.23, STUCCO, at=0.004, bevel=0.0, holes=[[(a, b + (0.0 if b > 0 else 0.004)) for a, b in q] for q in holes])
    for x in xs:
        path = opening(cw, h, "round", x=x)
        nf.reveal(p, path)
        arch = arc(x, spring, cw / 2, 180, 0, 24)
        nf.sweep(p, arch, [(0.004, -0.02), (0.004, 0.030), (0.020, 0.044), (0.050, 0.044), (0.058, 0.060), (0.092, 0.064), (0.110, 0.045), (0.110, -0.02)], STUCCO, plane="xz", side=-1, wear=0.0016, fade=False)
        nf.frame_on(p, path, "paint_shutter", width=0.046, foot=0.045)
        y0 = nf.RECESS + 0.012
        p.box((x - 0.286, y0 - 0.014, spring - 0.026), (x + 0.286, y0 + 0.050, spring + 0.026), "paint_shutter", bevel=0.004, grain="x")
        rays = 7                                              # carved sunburst in the head
        for i in range(rays):
            a0, a1 = 180 * i / rays + 2.2, 180 * (i + 1) / rays - 2.2
            zc = spring + 0.024
            q = [(x + 0.055 * math.cos(math.radians(a0)), zc + 0.055 * math.sin(math.radians(a0))), *arc(x, zc, 0.262, a0, a1, 4), (x + 0.055 * math.cos(math.radians(a1)), zc + 0.055 * math.sin(math.radians(a1)))]
            p.extrude(q, 0.022, "paint_shutter", at=y0 + 0.006 + 0.003 * (i % 2), bevel=0.005)
        p.extrude(arc(x, spring + 0.02, 0.29, 0, 180, 18), 0.012, "paint_shutter", at=y0 + 0.022, bevel=0.0)
        for s, hinge in ((-1, "left"), (1, "right")):
            ajar = 22 if (x > 0 and s > 0) else p.rng.uniform(0, 2)
            nf.leaf(p, x + s * 0.283, y0, 0.05, spring - 0.030, 0.281, [("l", 1.0), ("l", 0.8)], "paint_shutter", yaw=s * ajar if s > 0 else -ajar, hinge=hinge)
    # A turned colonnette stands before the middle pier, pilaster strips at the sides, one sill under both.
    p.lathe([(0.0, 0.0), (0.088, 0.0), (0.088, 0.045), (0.080, 0.052), (0.090, 0.066), (0.090, 0.082), (0.076, 0.096), (0.070, 0.105), (0.074, 0.118), (0.066, 0.128), (0.062, 0.70), (0.054, 1.28), (0.062, 1.288),
             (0.062, 1.300), (0.054, 1.308), (0.056, 1.335), (0.072, 1.375), (0.090, 1.400), (0.090, 1.412), (0.0, 1.412)], STUCCO, sides=32, origin=(0, -0.020, 0.0))
    p.box((-0.105, -0.125, 1.410), (0.105, 0.02, 1.522), STUCCO, bevel=0.010, segments=3)
    for s in (-1, 1):
        p.box((s * 0.865 - 0.055, -0.040, 0.0), (s * 0.865 + 0.055, 0.02, 1.412), STUCCO, bevel=0.008, segments=3, grain="z")
        p.box((s * 0.865 - 0.075, -0.070, 1.410), (s * 0.865 + 0.075, 0.02, 1.522), STUCCO, bevel=0.010, segments=3)
        nf.console(p, s * 0.72, -0.085, reach=0.09, drop=0.19, width=0.10)
    p.lathe([(0.0, -0.012), (0.075, -0.012), (0.080, 0.0), (0.066, 0.010), (0.048, 0.008), (0.036, 0.018), (0.0, 0.024)], STUCCO, sides=28)
    p.objects[-1].data.transform(Matrix.Translation((0, -0.004, 1.80)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    nf.sill(p, 1.66, project=0.13, horn=0.12)
    nf.hood(p, 1.94, 2.055, k=0.85)
    nf.room(p, 1.62, 1.98, curtain=("home_cotton", -0.76, -0.2, 1.50, 0.06))


# ------------------------------------------------------------ 6: modern sliding
@piece("kit.northfacade.window_modern_sliding", replaces="AddWindow on altered floors", **info(120, 135))
def _(p):
    """The later replacement: two-track aluminium, one sash pushed back, insect mesh, a cast sunshade and a bent box grille."""
    w, h, al = 1.20, 1.35, "home_aluminium"
    path = opening(w, h)
    nf.reveal(p, path, proud=True)
    p.box((-0.645, -0.055, -0.040), (0.645, 0.25, 0.002), "home_stone_black", bevel=0.005, segments=3, grain="x")
    nf.sweep(p, [(-0.80, 0), (0.80, 0)], [(-0.05, 0.0), (0.385, 0.0), (0.385, 0.012), (0.400, 0.012), (0.400, -0.004), (0.450, -0.004), (0.450, 0.070), (-0.05, 0.115)], "concrete_stained", at=h + 0.10, wear=0.003, fade=False)
    y0, y1, a = nf.RECESS, nf.REVEAL_BACK, 0.598
    prof = [(-0.001, -y1), (-0.030, -y1), (-0.030, -y0 - 0.050), (-0.012, -y0 - 0.049), (-0.012, -y0 - 0.044), (-0.030, -y0 - 0.043), (-0.030, -y0 - 0.024), (-0.012, -y0 - 0.023), (-0.012, -y0 - 0.018), (-0.030, -y0 - 0.017), (-0.030, -y0), (-0.001, -y0)]
    nf.sweep(p, [(-a, 0.004), (-a, h - 0.002), (a, h - 0.002), (a, 0.004)], prof, al, plane="xz", side=-1, closed=True, bevel=0.0008)
    lo, hi = 0.020, h - 0.018

    def sash(x0, x1, y, fill, mat, s=0.045):
        for q, r in (((x0, lo), (x0 + s, hi)), ((x1 - s, lo), (x1, hi))):
            p.box((q[0], y - 0.010, q[1]), (r[0], y + 0.010, r[1]), al, bevel=0.0018, grain="z")
        for z0, z1 in ((lo, lo + 0.055), (hi - 0.045, hi)):
            p.box((x0 + s - 0.001, y - 0.0095, z0), (x1 - s + 0.001, y + 0.0095, z1), al, bevel=0.0018, grain="x")
        p.box((x0 + s - 0.004, y - 0.0026, lo + 0.051), (x1 - s + 0.004, y + 0.0024, hi - 0.041), fill, bevel=0.0)
        p.box((mat - 0.008, y - 0.0155, 0.58), (mat + 0.008, y - 0.009, 0.70), "plastic_black", bevel=0.003)
    sash(-0.570, 0.020, y0 + 0.0215, "glass_window", -0.548)
    sash(-0.120, 0.470, y0 + 0.0465, "glass_window", 0.447)
    p.box((0.475, y0 + 0.052, 0.03), (0.569, y0 + 0.056, h - 0.03), "home_net", bevel=0.0)
    iron, d = "steel_cream", -0.13                           # box grille: square rod, stands 13 cm off the wall for plant pots
    X = 0.655
    for z in (0.055, 0.44, 0.84, 1.28):
        p.tube([(-X, 0.012, z), (-X, d, z), (X, d, z), (X, 0.012, z)], 0.0072, iron, sides=8, smooth=30)
    for i in range(11):
        x = -X + 0.06 + i * (2 * X - 0.12) / 10
        p.box((x - 0.005, d - 0.012, 0.055), (x + 0.005, d - 0.002, 1.28), iron, bevel=0.001, segments=1, grain="z")
    for i in range(6):
        y = d + 0.004 + i * 0.024
        p.box((-X, y, 0.044), (X, y + 0.012, 0.050), iron, bevel=0.001, segments=1, grain="x")
    p.lathe([(0.0, 0.0), (0.045, 0.0), (0.064, 0.100), (0.072, 0.100), (0.072, 0.122), (0.062, 0.122), (0.055, 0.105), (0.0, 0.100)], "terracotta", sides=28, origin=(-0.44, d + 0.075, 0.051))
    for i in range(16):                                      # aloe-like leaves
        a, ln = i * 2.4, p.rng.uniform(0.10, 0.19)
        c, s, b = math.cos(a), math.sin(a), 0.012
        p.sheet(lambda u, v, c=c, s=s, ln=ln, b=b: (-0.44 + c * ln * 0.45 * v ** 1.5 - s * b * (u - 0.5) * 2 * (1 - v ** 2), d + 0.075 + s * ln * 0.40 * v ** 1.5 + c * b * (u - 0.5) * 2 * (1 - v ** 2), 0.15 + ln * v * (1 - 0.25 * v)),
                2, 6, "leaf_light" if i % 3 else "leaf_dark", (0.02, ln), thickness=0.003)
    nf.room(p, w, h, curtain=("home_cotton_leaf", -0.57, -0.08, h - 0.08, 0.10))


# ------------------------------------------------------------ 7: bricked up
@piece("kit.northfacade.window_bricked_up", replaces="AddWindow, about 1 in 25", **info(120, 135))
def _(p):
    w, h = 1.20, 1.35
    path = opening(w, h)
    nf.reveal(p, path, MOSSY)
    nf.architrave(p, path, MOSSY, wear=0.004)
    nf.sill(p, w, mat=MOSSY, wear=0.005)
    nf.hood(p, 1.46, h + 0.125, mat=MOSSY, k=0.8)
    y0 = nf.RECESS
    pitch, course, joint = 0.240, 0.0845, 0.0095

    def mortar(u, v):
        x, z = -0.602 + 1.204 * u, -0.002 + 1.354 * v
        return x, y0 + 0.010 + 0.004 * noise.noise((x * 14, z * 14, 2.0)) + 0.002 * noise.noise((x * 60, z * 60, 5.0)), z
    p.sheet(mortar, 60, 68, "northfacade_mortar", (1.2, 1.35))
    vent = (0.22, 1.02, 0.075)
    for j in range(16):
        z0 = j * course + joint / 2
        z1 = min(z0 + course - joint, h - 0.001)
        x = -0.60 - (pitch / 2 if j % 2 else 0) + p.rng.uniform(-0.012, 0.012)
        while x < 0.60:
            a, b = max(x + joint / 2, -0.599), min(x + pitch - joint / 2, 0.599)
            x += pitch
            if b - a < 0.035 or (abs((a + b) / 2 - vent[0]) < 0.12 and abs((z0 + z1) / 2 - vent[1]) < 0.05):
                continue
            out = p.rng.uniform(-0.007, 0.004)
            ob = p.box((a, y0 + out, z0), (b, y0 + 0.07, z1), "northfacade_brick_unit" if p.rng.random() < 0.75 else "northfacade_brick_unit_dark", bevel=0.006, segments=2, grain="x", rot=(0, p.rng.uniform(-0.6, 0.6), p.rng.uniform(-0.5, 0.5)))
            for v in ob.data.vertices:
                v.co += noise.noise_vector(v.co * 40) * 0.0018
    # Squeezed mortar left on the lower courses, a clay vent pipe, and the old frame sawn off at the left.
    for _i in range(26):
        x, j = p.rng.uniform(-0.56, 0.56), p.rng.randrange(1, 16)
        s = p.rng.uniform(0.02, 0.06)
        p.sheet(lambda u, v, x=x, s=s, z=j * course: (x + s * (u - 0.5) * 2, y0 + 0.002 - 0.007 * math.sin(math.pi * u) * math.sin(math.pi * v), z + 0.013 * (v - 0.5) * (1 + 0.4 * math.sin(u * 7))), 6, 4, "northfacade_mortar", (s * 2, 0.02), thickness=0.004)
    p.lathe([(0.058, 0.0), (0.075, 0.0), (0.075, 0.16), (0.058, 0.16)], "terracotta", sides=32)
    p.lathe([(0.0, 0.10), (0.060, 0.10)], "northfacade_room_dark", sides=24)
    for ob in p.objects[-2:]:
        ob.data.transform(Matrix.Translation((vent[0], y0 - 0.022, vent[1])) @ Matrix.Rotation(math.radians(-90), 4, "X"))
    p.box((-0.598, 0.115, 0.004), (-0.548, y0 + 0.02, 0.93), "paint_weathered", bevel=0.004, grain="z")
    p.box((-0.594, 0.118, 0.925), (-0.550, y0 + 0.02, 0.958), "wood_grey", bevel=0.006, rot=(0, 14, 0))
    for z in (0.22, 0.74):
        p.box((-0.552, 0.120, z - 0.045), (-0.542, 0.150, z + 0.045), "northfacade_iron_rust", bevel=0.002)


# ------------------------------------------------------------ 8: broken and mended
@piece("kit.northfacade.window_broken_mended", replaces="AddWindow, neglected house", **info(120, 135))
def _(p):
    """Still lived in: a leaf hangs from one hinge, lost blades, a board over one pane, tin nailed across the top and wire holding it."""
    w, h, mat = 1.20, 1.35, "paint_weathered"
    path = opening(w, h)
    nf.reveal(p, path, MOSSY)
    nf.architrave(p, path, MOSSY, wear=0.005)
    nf.sill(p, w, mat=MOSSY, wear=0.007)
    nf.hood(p, 1.46, h + 0.125, mat=MOSSY, k=0.8)
    nf.frame_on(p, path, mat, foot=0.05)
    y0 = nf.RECESS
    half = w / 2 - 0.058
    nf.leaf(p, -half, y0 - 0.004, 0.075, h - 0.066, half - 0.006, [("l", 1.0), ("l", 0.9)], mat, yaw=-4, lean=-2.4, missing={5, 6, 11, 21, 22, 23, 28})
    # Right: a casement, the middle pane broken to a star, the lowest boarded with packing card and tape.
    x0, x1, y = 0.004, half, y0 + 0.030
    for q in ((x0, x0 + 0.05), (x1 - 0.05, x1)):
        p.box((q[0], y - 0.018, 0.054), (q[1], y + 0.018, h - 0.062), mat, bevel=0.003, grain="z")
    zs = [0.054, 0.46, 0.86, h - 0.062]
    for z, t in zip(zs, (0.045, 0.014, 0.014, 0.035)):
        p.box((x0 + 0.049, y - 0.0165, max(0.054, z - t)), (x1 - 0.049, y + 0.0165, min(h - 0.062, z + t)), mat, bevel=0.003, grain="x")
    c, cz, star = (x0 + x1) / 2 + 0.03, 0.66, []
    for i in range(15):
        r = (0.125 if i % 2 else 0.062) * p.rng.uniform(0.75, 1.25)
        a = 2 * math.pi * i / 15 + p.rng.uniform(-0.1, 0.1)
        star.append((c + r * math.cos(a), cz + r * math.sin(a)))
    p.extrude([(x0 + 0.046, 0.462), (x1 - 0.046, 0.462), (x1 - 0.046, 0.858), (x0 + 0.046, 0.858)], 0.003, "glass_window", at=y, bevel=0.0, holes=[star])
    p.box((x0 + 0.046, y, 0.858), (x1 - 0.046, y + 0.003, h - 0.08), "glass_window", bevel=0.0)
    p.sheet(lambda u, v: (x0 + 0.030 + (x1 - x0 - 0.055) * u, y - 0.021 - 0.005 * math.sin(3 * u + 5 * v), 0.075 + 0.40 * v + 0.012 * u), 10, 10, "northfacade_board", (0.45, 0.4), thickness=0.005)
    for a, b in (((x0 + 0.02, 0.44), (x0 + 0.16, 0.485)), ((x1 - 0.15, 0.50), (x1 - 0.01, 0.46)), ((c - 0.10, 0.735), (c + 0.19, 0.60)), ((c - 0.14, 0.58), (c + 0.12, 0.76))):
        dz = 0 if a[1] > 0.55 else -0.006
        p.sheet(lambda u, v, a=a, b=b, dz=dz: (a[0] + (b[0] - a[0]) * u, y - (0.027 if dz else 0.0012) - 0.0006 * math.sin(9 * u), a[1] + (b[1] - a[1]) * u + 0.024 * (v - 0.5)), 6, 1, "plastic_white" if dz else "home_newsprint", (0.2, 0.024), thickness=0.0006)
    # A strip of corrugated tin nailed over the head of the frame, one corner lifted; the galvanised wire that holds the leaf.
    p.sheet(lambda u, v: (-0.57 + 1.10 * u, y0 - 0.082 - 0.007 * math.sin(u * 1.10 / 0.076 * 2 * math.pi) - 0.05 * max(0, u - 0.7) * max(0, 0.6 - v) * 4, h - 0.30 + 0.265 * v - 0.03 * u), 110, 6, "northfacade_iron_rust", (1.1, 0.27), thickness=0.0012)
    for x in (-0.50, -0.12, 0.28, 0.48):
        nf.bolt(p, (x, y0 - 0.084, h - 0.085 - 0.02 * (x > 0)), 0.009, 0.004)
    p.tube([(-0.08, y0 - 0.030, 0.60), (-0.03, y0 - 0.048, 0.63), (0.02, y0 - 0.02, 0.615), (0.03, y0 + 0.004, 0.60), (0.00, y0 - 0.032, 0.585), (-0.06, y0 - 0.034, 0.590), (-0.07, y0 - 0.055, 0.55)], 0.0016, "steel_bare", sides=6)
    nf.room(p, w, h, curtain=("home_cotton_indigo", -0.52, 0.52, h - 0.14, 0.42))


import kit_northfacade_b  # noqa: E402,F401
import kit_northfacade_c  # noqa: E402,F401
import kit_northfacade_d  # noqa: E402,F401
