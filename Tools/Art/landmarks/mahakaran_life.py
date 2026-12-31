"""Where people walk and vehicles drive round the old secretariat: writes mahakaran_life.json for mahakaran_level.py and PerfectWorldPlaceLife.cpp.
Plain Python with numpy, scipy, shapely and Pillow:  python mahakaran_life.py <shapes.json of Scripts/pipeline/mahakaran/clear.py> [picture.png]
Metres round the secretariat's pivot, X east, Y north; the file is in the game's centimetres, Y south.
"""
import heapq
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(HERE, "mahakaran_site.json"), encoding="utf-8"))
SHAPES = json.load(open(sys.argv[1], encoding="utf-8"))
OUTLINE = json.load(open(os.path.join(HERE, "outlines.json"), encoding="utf-8"))
K, X0, X1, Y0, Y1 = 5, -240, 200, -270, 170
STREET = open(os.path.join(HERE, "..", "blender", "kit_mahakaran_street.py"), encoding="utf-8").read()
TRAMS = eval(re.search(r"TRAMS = (\[.*?\n\s+\[.*?\]\])", STREET, re.S).group(1).split("\n", 1)[0].split("#")[0] + "\n" + "\n".join(re.search(r"TRAMS = (\[.*?\n\s+\[.*?\]\])", STREET, re.S).group(1).split("\n")[1:]))


def px(p):
    return (p[0] - X0) * K, (Y1 - p[1]) * K


def mask():
    im = Image.new("L", ((X1 - X0) * K, (Y1 - Y0) * K), 0)
    return im, ImageDraw.Draw(im)


def field():
    """(free, road): where feet may go, and where vehicles are."""
    land, d = mask()
    for l in SITE["land"]:
        d.polygon([px((x, -y)) for x, y in l["ring"]], fill=1)
    road = np.asarray(land) == 0
    solid, d = mask()
    for b in SITE["buildings"]:
        d.polygon([px((x, -y)) for x, y in b["ring"]], fill=1)
    d.polygon([px((x, -y)) for x, y in OUTLINE["landmarks"]["secretariat"]["rings"][0]], fill=1)
    for _, shape in SHAPES:
        for r in shape:
            d.polygon([px(q) for q in r], fill=1)
    d.polygon([px((x, -y)) for x, y in next(l["ring"] for l in SITE["land"] if l["kind"] == 12)], fill=0)
    return ndimage.distance_transform_edt(np.asarray(solid) == 0) / K, road


FREE, ROAD = field()


def cell(p):
    x, y = px(p)
    return int(y), int(x)


def route(points):
    """The way through the points that keeps clear of everything solid and off the road, except where a point is marked as a crossing."""
    out = []
    for a, b in zip(points, points[1:]):
        crossing = len(b) > 2
        s, e = cell(a), cell(b)
        lo = (min(s[0], e[0]) - 90, min(s[1], e[1]) - 90)
        hi = (max(s[0], e[0]) + 90, max(s[1], e[1]) + 90)
        best, came, heap = {s: 0.0}, {}, [(0.0, s)]
        while heap:
            _, c = heapq.heappop(heap)
            if c == e:
                break
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    n = (c[0] + dy, c[1] + dx)
                    if (dy or dx) and lo[0] < n[0] < hi[0] and lo[1] < n[1] < hi[1] and 0 <= n[0] < FREE.shape[0] and 0 <= n[1] < FREE.shape[1]:
                        f = FREE[n]
                        if f < .50 or (ROAD[n] and not crossing):
                            continue
                        g = best[c] + math.hypot(dx, dy) * (1 + 3 * max(0, 1.3 - f))
                        if g < best.get(n, 1e9):
                            best[n], came[n] = g, c
                            heapq.heappush(heap, (g + math.hypot(n[0] - e[0], n[1] - e[1]), n))
        if e not in came:
            raise SystemExit(f"NO WAY {a} -> {b} free {FREE[s]:.2f} {FREE[e]:.2f} road {ROAD[s]} {ROAD[e]}")
        way = [e]
        while way[-1] != s:
            way.append(came[way[-1]])
        way = np.array([(X0 + c / K, Y1 - r / K) for r, c in way[::-1]])
        for _ in range(60):                                        # soften the corners of the grid
            t = way.copy()
            t[1:-1] = (way[:-2] + way[2:]) / 2
            for i in range(1, len(t) - 1):
                if FREE[cell(t[i])] >= .5:
                    way[i] = t[i]
        out += [tuple(p) for p in (way if not out else way[1:])]
    keep, run = [out[0]], 0.0
    for a, b in zip(out, out[1:]):
        run += math.dist(a, b)
        if run >= 1.0:
            keep.append(b)
            run = 0.0
    return keep + ([out[-1]] if math.dist(keep[-1], out[-1]) > .3 else [])


def smooth(points, step=2.0):
    p = [np.array(q, float) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        L = np.linalg.norm(c - b)
        m0, m1 = (c - a), (d - b)
        m0, m1 = m0 / np.linalg.norm(m0) * L, m1 / np.linalg.norm(m1) * L
        n = max(1, int(L / step))
        for k in range(n):
            t = k / n
            out.append(tuple((2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * m0 + (-2 * t ** 3 + 3 * t * t) * c + (t ** 3 - t * t) * m1))
    return out + [tuple(p[-2])]


LANES = {  # India drives on the left
    "east": [(-215, -262), (-208, -235), (-197.5, -196), (-163, -89), (-146, -20), (-140, 4), (-134.5, 14.5), (-124, 20.5), (-109, 19.4), (-60, 1.7), (0, -21.5), (60, -44.6), (92, -55.6), (108, -59.6),
             (119, -65), (123.8, -75), (121, -89), (115, -103), (109, -118), (98, -151), (80, -205), (69, -238), (61, -262)],
    "west": [(54, -262), (62, -236), (76, -192), (90, -152), (100.5, -124), (109, -99), (115.8, -85), (119.4, -75), (117, -68.2), (109, -66.0), (90, -59.4), (60, -48.7), (0, -27.3), (-60, -5.8), (-104, 10.0), (-114, 13.2),
             (-121, 10), (-125.5, 0), (-142, -55), (-163, -118), (-186, -190), (-203, -240), (-210, -262)],
}
WALKS = {  # a third value: this leg crosses a road
    "front_a": [(-104, 24.5), (-60, 8.5), (-14, -8.5), (40, -28), (96, -46.8)],
    "front_b": [(-104, 27.5), (-60, 11.0), (-14, -6.0), (40, -25), (96, -45.5)],
    "post": [(-199.5, -172), (-175.5, -98), (-161.5, -45), (-149.5, 5), (-144, 33)],
    "broad": [(-4, -36), (-14, -60), (-21, -80)],
    "broad_b": [(-11, -34), (-19, -60), (-24, -79)],
    "over_west": [(-60, 8.5), (-104, 24.0), (-107.7, 7.6, 1), (-60, -11.6), (-12, -29.5), (-20, -76)],
    "over_east": [(20, -21), (94, -46.4), (102.3, -48.0), (107.6, -71.2, 1), (56, -53.2), (4, -35.2), (-20, -78)],
    "rear": [(-82, 98.5), (0, 79), (104, 53)],
    "gate": [(-14, -7), (-7.5, -30, 1), (-18, -70)],
}
STAND = [  # (x, y, yaw degrees anticlockwise from east): people who talk, wait or look
    (-20.0, -78.0, 250), (-19.0, -79.2, 160), (33.0, -23.6, 200), (31.7, -24.3, 30), (32.7, -25.0, 95), (-58, 10.6, 330), (-57.0, 10.2, 150), (-3.0, -40.0, 80), (70, -37.5, 250)]


def main():
    walks = []
    for name, pts in WALKS.items():
        w = route(pts)
        far = min(FREE[cell(p)] for p in w)
        print("WALK", name, len(w), "nearest", round(far, 2), "road", sum(bool(ROAD[cell(p)]) for p in w))
        walks.append(dict(name=name, at=[[round(x * 100), round(-y * 100), int(ROAD[cell((x, y))])] for x, y in w]))
    lanes = []
    for name, pts in LANES.items():
        w = smooth(pts)
        off = [tuple(round(c) for c in p) for p in w if not ROAD[cell(p)] and Y0 < p[1] < Y1]
        print("LANE", name, len(w), "off the road", off[:5], "nearest solid", round(min(FREE[cell(p)] for p in w), 2))
        lanes.append(dict(name=name, tram=False, at=[[round(x * 100), round(-y * 100)] for x, y in w]))
    lanes.append(dict(name="tram", tram=True, at=[[round(x * 100), round(-y * 100)] for x, y in smooth(TRAMS[0])]))
    for x, y, _ in STAND:
        if FREE[cell((x, y))] < .45 or ROAD[cell((x, y))]:
            print("STAND is not free", x, y, FREE[cell((x, y))])
    json.dump(dict(walks=walks, lanes=lanes, stand=[[round(x * 100), round(-y * 100), -a] for x, y, a in STAND]), open(os.path.join(HERE, "mahakaran_life.json"), "w"), separators=(",", ":"))
    if len(sys.argv) > 2:
        im = Image.fromarray(np.where(FREE < .02, 60, np.where(ROAD, 120, 210)).astype(np.uint8)).convert("RGB")
        d = ImageDraw.Draw(im)
        for i, w in enumerate(walks):
            d.line([px((p[0] / 100, -p[1] / 100)) for p in w["at"]], fill=((200, 0, 0), (200, 120, 0), (180, 0, 180))[i % 3], width=3)
        for l in lanes:
            d.line([px((p[0] / 100, -p[1] / 100)) for p in l["at"]], fill=(0, 60, 220), width=6)
        for x, y, _ in STAND:
            d.ellipse([px((x, y))[0] - 5, px((x, y))[1] - 5, px((x, y))[0] + 5, px((x, y))[1] + 5], fill=(0, 160, 0))
        im.save(sys.argv[2])


main()
