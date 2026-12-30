"""Metro station, third file: the well through which stairs and escalators climb from the platform to the ticket hall.

ESTIMATED: hall floor 6.0 m above the platform, hall 3.4 m clear, opening 4.2 m wide between the platform's columns."""
import numpy as np

from kit_metro_c import CLEAR, CONCRETE, GLAZE, GRANITE, ceiling_planks
from kit_metro_lib import MASK, SIGN, STEEL, Kit, at, finish, rrect
from pwkit import piece

HALL, TOP, HALF = 6.0, 9.40, 2.10


def tiles(K, u0, u1, z0, z1, place, red=None, c=0.0013):
    """Glazed 0.30 x 0.20 m tiles over a plane. place(u, w, z) gives a point: u along the wall, w out of it toward the viewer."""
    if u1 - u0 < 0.02 or z1 - z0 < 0.02:
        return
    nx, nz = max(1, round((u1 - u0) / 0.30)), max(1, round((z1 - z0) / 0.20))
    dx, dz = (u1 - u0) / nx, (z1 - z0) / nz
    a, b = np.array(place(u0, -0.05, z0)), np.array(place(u1, 0.0, z1))
    K.bx(tuple(np.minimum(a, b)), tuple(np.maximum(a, b)), "metro_grout", 0)
    items = {False: [], True: []}
    for i in range(nx):
        for j in range(nz):
            zz = z0 + j * dz
            p = np.array(place(u0 + i * dx + 0.0013, -0.004, zz + 0.0013))
            q = np.array(place(u0 + (i + 1) * dx - 0.0013, 0.0050 + K.rng.uniform(-0.0006, 0.0006), zz + dz - 0.0013))
            items[red is not None and zz <= red < zz + dz].append((tuple(np.minimum(p, q)), tuple(np.maximum(p, q))))
    for k, v in items.items():
        if v:
            K.many(v, GLAZE[4] if k else GLAZE[0], c)


@piece("kit.metro.well_600", pivot="as kit.metro.platform_bay_600: platform level, centre line, middle", size_cm=[600, 432], use="walls and ceiling over the open bays, from the platform ceiling to the hall ceiling")
def _(p):
    K = Kit(p)
    for s in (-1, 1):
        tiles(K, -3, 3, 4.94, TOP, lambda u, w, z, s=s: (u, s * (HALF + 0.055 - w), z), HALL + 1.15, 0)
        K.bx((-3, s * (HALF - 0.012), 4.925), (3, s * (HALF + 0.10), 4.945), STEEL, 0.002)
        K.tube([(-3, s * (HALF - 0.05), HALL + 0.95), (3, s * (HALF - 0.05), HALL + 0.95)], 0.019, STEEL, 12)
        for x in (-2.25, -0.75, 0.75, 2.25):
            K.tube([(x, s * (HALF + 0.05), HALL + 0.90), (x, s * (HALF - 0.05), HALL + 0.90), (x, s * (HALF - 0.05), HALL + 0.935)], 0.008, STEEL, 8)
    ceiling_planks(K, [(-HALF - 0.04, HALF + 0.04)], TOP, lamps=(-1.05, 1.05))
    finish(K)


@piece("kit.metro.well_foot", pivot="platform level, centre line, at the end of the opening; looks toward +X", size_cm=[434, 520], use="closes the well above the platform ceiling, at the low end")
def _(p):
    K = Kit(p)
    tiles(K, -HALF - 0.05, HALF + 0.05, CLEAR + 0.02, TOP, lambda u, w, z: (w - 0.055, u, z), HALL + 1.15, 0)
    K.bx((-0.12, -HALF, CLEAR - 0.015), (0.012, HALF, CLEAR + 0.022), STEEL, 0.003)
    K.prism(rrect(-1.0, 1.0, 4.70, 5.10, 0.012, 3), "x", -0.005, 0.030, MASK, c=0.004)     # station sign, met while coming down
    K.bx((0.029, -0.97, 4.73), (0.0325, 0.97, 5.07), SIGN, 0.001)
    finish(K)


def head(name, half, use):
    @piece(f"kit.metro.{name}", pivot="hall floor, centre line, on the hall's edge; looks toward +X into the hall", size_cm=[800, 340], opening_cm=round(200 * half), use=use)
    def _(p):
        K = Kit(p)
        place = lambda u, w, z: (w - 0.055, u, z)
        for s in (-1, 1):
            a, b = sorted((s * half, s * 4.0))
            K.bx((-0.05, a, 0), (0.012, b, 0.15), GRANITE, 0.004)
            tiles(K, a, b, 0.15, 3.40, place, 1.15)
            K.bx((-0.16, a, -0.24), (-0.07, b, 3.40), CONCRETE, 0)
            # the back of it, seen from the stairs, and the steel edge round the opening
            tiles(K, *sorted((s * half, s * (HALF + 0.05))), 0.0, 3.40, lambda u, w, z: (-0.215 - w + 0.05, u, z), 1.15)
            K.bx((-0.225, s * (half - 0.006), 0.0), (0.018, s * (half + 0.045), 2.56), STEEL, 0.003)
        K.bx((-0.225, -half - 0.045, 2.55), (0.018, half + 0.045, 2.60), STEEL, 0.003)
        tiles(K, -half, half, 2.60, 3.40, place)
        tiles(K, -half, half, 2.60, 3.40, lambda u, w, z: (-0.215 - w + 0.05, u, z))
        K.bx((-0.16, -half, 2.60), (-0.07, half, 3.40), CONCRETE, 0)
        K.prism(rrect(-half + 0.10, half - 0.10, 2.80, 3.16, 0.012, 3), "x", -0.002, 0.045, MASK, c=0.004)
        K.bx((0.044, -half + 0.13, 2.83), (0.0475, half - 0.13, 3.13), "metro_sign_lit", 0.001)
        K.move(0, at(0.23))      # the wall stands wholly on the hall side of the edge
        # apron from the hall floor down to the platform ceiling, seen while climbing
        tiles(K, -HALF - 0.05, HALF + 0.05, CLEAR + 0.02 - HALL, -0.24, lambda u, w, z: (-w + 0.055, u, z), None, 0)
        K.bx((-0.012, -HALF, CLEAR - 0.015 - HALL), (0.12, HALF, CLEAR + 0.022 - HALL), STEEL, 0.003)
        finish(K)


head("well_head_stair", 1.375, "portal at the top of the stairs")
head("well_head_escalator", 1.575, "portal at the top of two escalators, 1.60 m apart")
