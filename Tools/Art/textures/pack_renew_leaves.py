r"""Leaf cards of the renewed city, painted by code: rain tree and krishnachura with real leaflet sizes, neem, debdaru, radhachura, pot plants, bougainvillea.

    D:\TOOLS\venvs\render\Scripts\python.exe -I Tools/Art/textures/pack_renew_leaves.py --out D:\PWWork\artlab\tex [--only neem] [--size 2048]

Painter, file layout and the four cells are those of pack_trees.py. What differs is the measure: every set says how many metres its card is
wide (METRES), and leaves are drawn at their true size on it, 2 to 4 cm for a rain tree. kit_renewtrees.py reads the same numbers.
Sets: T_prop_trees_renew_<name>_{BC,N,ORMH}.png and .json. No photograph, no download; the same call gives the same pixels.
"""
import argparse
import math
import os
import sys

import cv2
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_trees import SS, Canvas, bipinnate, clump, compose, pinnate, vary, write  # noqa: E402

METRES = dict(rain=0.62, krishna=0.62, neem=0.60, debdaru=0.62, radha=0.60, herb=0.30, bougain=0.45)
BARK = (0.10, 0.075, 0.05)


def leafy_twig(c, spray, sprays, size, reach=0.60, bend=0.10, extra=None):
    """A branch from the bottom middle; sprays leave it on both sides, so the card is full to its edge."""
    x, y, a = 0.5, 0.985, -math.pi / 2
    for i in range(sprays):
        step = reach / sprays
        nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
        c.stalk((x, y), (nx, ny), 0.0050 * (1 - 0.6 * i / sprays), 0.0046 * (1 - 0.6 * i / sprays), BARK, 0.8)
        x, y, a = nx, ny, a + c.rng.normal(0, bend) + (0.5 - x) * 0.5
        sign = 1 if i % 2 else -1
        spray(c, (x, y), a + sign * c.rng.uniform(0.55, 1.1), size * c.rng.uniform(0.85, 1.12), c.rng.uniform(0.70, 1.0))
        if extra and c.rng.random() < 0.5:
            extra(c, (x + c.rng.normal(0, 0.10), y + c.rng.normal(0, 0.06)))
    spray(c, (x, y), a, size, 1.0)


def rain(c, foot, angle, size, shade):
    """Samanea saman: 3 to 5 pairs of side stalks, 4 to 7 pairs of blunt oval leaflets of 2 to 4 cm."""
    base = (0.046, 0.082, 0.018) if c.rng.random() > 0.2 else (0.080, 0.112, 0.026)
    bipinnate(c, foot, angle, size * 0.66, 4, 6, size * 0.36, (0.030 / METRES["rain"], 0.56), base, shade, c.rng.normal(0, 0.3))


def krishna(c, foot, angle, size, shade):
    base = (0.072, 0.128, 0.022) if c.rng.random() > 0.3 else (0.056, 0.100, 0.020)
    bipinnate(c, foot, angle, size * 0.84, 12, 15, size * 0.20, (0.010 / METRES["krishna"], 0.42), base, shade, c.rng.normal(0, 0.4))


def radha(c, foot, angle, size, shade):
    """Peltophorum: like krishnachura, darker, blunter leaflets of 1.5 cm."""
    base = (0.050, 0.092, 0.018) if c.rng.random() > 0.25 else (0.078, 0.118, 0.026)
    bipinnate(c, foot, angle, size * 0.84, 9, 12, size * 0.22, (0.015 / METRES["radha"], 0.50), base, shade, c.rng.normal(0, 0.4))


def radha_spike(c, at):
    """An upright spike of small yellow flowers."""
    for i in range(16):
        t = i / 16
        spot = (at[0] + c.rng.normal(0, 0.012 * (1.2 - t)), at[1] - 0.13 * t)
        for k in range(4):
            c.leaf(spot, c.rng.uniform(0, 6.28), 0.017, 0.014, vary(c.rng, (0.72, 0.42, 0.02), 0.12), 0.9 + 0.1 * t)


def neem(c, foot, angle, size, shade):
    """Azadirachta: a feather of curved, pointed leaflets of 5 to 7 cm, the green of a school fence."""
    base = (0.056, 0.108, 0.020) if c.rng.random() > 0.22 else (0.105, 0.140, 0.030)
    pinnate(c, foot, angle, size, 7, (0.062 / METRES["neem"], 0.30), base, shade, fold=0.86, droop=c.rng.normal(0, 0.7), stalk=0.0020)


def debdaru(c, foot, angle, size, shade):
    """Monoon longifolium: long, narrow leaves with a waving edge that hang."""
    x, y, a = foot[0], foot[1], angle
    for i in range(9):
        step = size / 9
        nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
        c.stalk((x, y), (nx, ny), 0.0030, 0.0026, BARK, shade)
        x, y, a = nx, ny, a + c.rng.normal(0, 0.06)
        young = c.rng.random() < 0.14
        base = (0.120, 0.135, 0.034) if young else (0.030, 0.066, 0.016)
        for sign in (-1, 1):
            long = c.rng.uniform(0.13, 0.17) / METRES["debdaru"]
            down = math.pi / 2 + sign * -c.rng.uniform(0.25, 0.85)          # y is down: the leaves hang on both sides
            c.leaf((x, y), down, long, long * 0.21, vary(c.rng, base), shade * c.rng.uniform(0.82, 1.0), tip=0.55, rib=0.0016, wave=0.16)


def herb(c, foot, angle, size, shade):
    """Leaves of the balcony pots: tulsi-like and croton-like ovals of 3 to 6 cm."""
    x, y, a = foot[0], foot[1], angle
    warm = c.rng.random() < 0.18
    for i in range(6):
        x, y, a = x + math.cos(a) * size / 6, y + math.sin(a) * size / 6, a + c.rng.normal(0, 0.12)
        base = (0.125, 0.150, 0.028) if warm else (0.050, 0.105, 0.022)
        for sign in (-1, 1):
            long = c.rng.uniform(0.032, 0.055) / METRES["herb"]
            c.leaf((x, y), a + sign * c.rng.uniform(0.6, 1.1), long, long * 0.52, vary(c.rng, base), shade * c.rng.uniform(0.85, 1.0), tip=0.2, rib=0.0022)


def bougain(c, foot, angle, size, shade):
    """Bougainvillea: thin green leaves, papery bracts in threes, coral red (violet and magenta stay free for the Gates)."""
    x, y, a = foot[0], foot[1], angle
    for i in range(7):
        x, y, a = x + math.cos(a) * size / 7, y + math.sin(a) * size / 7, a + c.rng.normal(0, 0.16)
        if c.rng.random() < 0.62:
            turn, red = c.rng.uniform(0, 6.28), vary(c.rng, (0.56, 0.105, 0.075), 0.12)
            for k in range(3):
                long = 0.032 / METRES["bougain"]
                c.leaf((x, y), turn + k * 2.094, long, long * 0.78, red, shade * c.rng.uniform(0.85, 1.0), tip=0.25, rib=0.0016)
        else:
            for sign in (-1, 1):
                long = c.rng.uniform(0.035, 0.050) / METRES["bougain"]
                c.leaf((x, y), a + sign * 0.9, long, long * 0.58, vary(c.rng, (0.052, 0.105, 0.024)), shade, tip=0.3, rib=0.0016)


def cards(size, seed, spray, twigs, twig_size, clumps, clump_size, extra=None):
    """Cells a and b: single full twigs; c: a thicker one; d: a clump for the far levels."""
    half, cells = size * SS // 2, []
    for number, (x, y) in enumerate(((0, 0), (half, 0), (0, half), (half, half))):
        c = Canvas(half, half, np.random.default_rng(seed + number))
        if number < 3:
            leafy_twig(c, spray, twigs + 2 * (number == 2), twig_size, extra=extra if number == 1 else None)
        else:
            clump(c, spray, clumps, clump_size, 0.36)
        cells.append((c, x, y))
    return compose(size, cells)


SETS = {
    "rain": lambda s: cards(s, 1100, rain, 9, 0.46, 60, 0.38),
    "krishna": lambda s: cards(s, 1200, krishna, 9, 0.44, 46, 0.40),
    "neem": lambda s: cards(s, 1300, neem, 11, 0.42, 80, 0.38),
    "debdaru": lambda s: cards(s, 1400, debdaru, 8, 0.36, 46, 0.32),
    "radha": lambda s: cards(s, 1500, radha, 9, 0.44, 50, 0.40, radha_spike),
    "herb": lambda s: cards(s, 1600, herb, 8, 0.31, 48, 0.30),
    "bougain": lambda s: cards(s, 1700, bougain, 11, 0.36, 60, 0.32),
}


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--out", required=True)
    ask.add_argument("--only", default="")
    ask.add_argument("--size", type=int, default=2048)
    a = ask.parse_args()
    cv2.setNumThreads(2)
    for name in [n for n in a.only.split(",") if n] or list(SETS):
        write(a.out, "renew_" + name, SETS[name](a.size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
