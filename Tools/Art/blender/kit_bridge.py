"""Howrah Bridge steelwork: main truss panels, the bracing between the trusses, towers and hangers.

Sources, estimates and the layout are in kit_bridge_lib.py. Placement for the whole bridge is written by kit_bridge_view.py.
A truss panel is one main panel of ONE truss, drawn for the x > 0 half; the other half is the same piece turned 180 degrees.
Pivot of truss_*, brace_*: on the lower chord line at the panel's tower-side node (truss_*: in the truss plane; brace_*: mid-road).
"""
import math

import numpy as np

from kit_bridge_lib import (AGED, BAY, DEPTH, FT, H_TOWER, INNER, PAINT, PANELS, STONE, T, WIDTH, X_TOWER, Z_CHORD, Z_MONOLITH, Z_TOP, Bulk,
                            gusset, member, node_x, strut, sway, truss)
from pwkit import piece

NODES, MEMBERS, OWNER = truss()
# At mid-river the truss carries on into its mirror image, so node plates there need the far side's members too.
_mirror = [(a, b, kind) for a, b, kind, own in MEMBERS if own == "s4" and ("s4t" in (a, b) or "s4b" in (a, b))]


def arms(node):
    out, x0, z0 = [], *NODES[node]
    for a, b, kind, _ in MEMBERS:
        if node in (a, b):
            x, z = NODES[b if a == node else a]
            out.append((x - x0, z - z0, DEPTH[kind]))
            if OWNER[node] == "mid" and abs(x - x0) > 0.1:
                out.append((x0 - x, z - z0, DEPTH[kind]))
    return [((dx / math.hypot(dx, dz), dz / math.hypot(dx, dz)), d) for dx, dz, d in out]


def on_chord(node):
    return any(kind in ("top", "low") for a, b, kind, _ in MEMBERS if node in (a, b))


def walkway(k, x0, x1, z):
    """Inspection hand line on top of the lower chord: stanchions and two wires."""
    n = max(2, round((x1 - x0) / 2.8))
    xs = x0 + (np.arange(n) + 0.5) * (x1 - x0) / n
    for y in (-0.42, 0.42):
        k.boxes([(x, y, z + 0.53) for x in xs], (0.022, 0.022, 0.52), AGED, chamfer=0.004)
        for h in (0.55, 1.02):
            k.bar((x0, y, z + h), (x1, y, z + h), 0.012, 0.012, "bridge_wire", chamfer=0.003)


def truss_piece(p, pid):
    k, x0 = Bulk(p), 0.0 if pid == "mid" else node_x(INNER[pid])
    at = lambda n: (NODES[n][0] - x0, 0.0, NODES[n][1])
    for a, b, kind, own in MEMBERS:
        if own != pid:
            continue
        cut = [0.0, 0.0]
        if kind not in ("top", "low"):
            for i, n in enumerate((a, b)):
                cut[i] = 0.66 if on_chord(n) else 0.10 if n in ("T", "B") else 0.36
        low = kind == "low"
        member(k, at(a), at(b), DEPTH[kind], WIDTH[kind], trim=cut, pitch=0.16 if low else 0.30, fine=low,
               step={"sub": 0.62, "diag": 0.60}.get(kind, 0.52))
    for n, own in OWNER.items():
        if own == pid:
            gusset(k, at(n), arms(n), fine=n.endswith(("b", "h")))
    if pid == "mid":
        pass
    else:
        a, b = sorted((0.0, NODES[f"{pid}b"][0] - x0))
        walkway(k, a + 0.05, b - 0.05, DEPTH["low"] / 2)
    k.flush()


for _pid in PANELS + ["mid"]:
    @piece(f"kit.bridge.truss_{_pid}", replaces="new", pivot="lower chord line, tower-side node, truss plane")
    def _(p, pid=_pid):
        truss_piece(p, pid)


# ------------------------------------------------------------------ bracing between the trusses
def cross_plate(k, at, u, v, half, s=0.75):
    """A square plate each side of the crossing of two braces, in the (u, v) plane."""
    n = np.cross(u, v)
    pts = [(-s, -s * 0.55), (-s * 0.55, -s), (s * 0.55, -s), (s, -s * 0.55), (s, s * 0.55), (s * 0.55, s), (-s * 0.55, s), (-s, s * 0.55)]
    for q in (-1, 1):
        o = np.asarray(at, float) + n * q * (half + 0.028)
        k.plate(pts, o, u, v, 0.016, PAINT, 0.004)
        k.rivets([o + n * q * 0.008 + np.asarray(u) * a * s + np.asarray(v) * b * s for a in (-0.72, -0.4, 0, 0.4, 0.72) for b in (-0.72, -0.4, 0, 0.4, 0.72) if abs(a) + abs(b) < 1.2],
                 n * q, 0.018)


def sway_frame(k, x, h, kz):
    for (ya, za), (yb, zb), d, w, part in sway(h, kz):
        a, b = np.array((x, ya, za)), np.array((x, yb, zb))
        if part == "cross_cut":
            m = (a + b) / 2
            strut(k, a, m, d, w, (0, 0, 1), (0, 0.30))
            strut(k, m, b, d, w, (0, 0, 1), (0.30, 0))
            cross_plate(k, m, (0, 1, 0), (0, 0, 1), w / 2)
        else:
            strut(k, a, b, d, w)


def brace_piece(p, pid):
    k = Bulk(p)
    if pid == "mid":
        sway_frame(k, 0.0, NODES["s4t"][1], None)
        return k.flush()
    x0 = node_x(INNER[pid])
    inner = (0.0, NODES["T"][1]) if INNER[pid] == "tower" else (0.0, NODES[INNER[pid] + "t"][1])
    x1, h = NODES[f"{pid}t"][0] - x0, NODES[f"{pid}t"][1]
    if pid != "s4":
        sway_frame(k, x1, h, NODES.get(f"{pid}m", (0, None))[1])
    # upper lateral system: a crossed pair lying in the slope of the top chord
    y, e = T - 0.45, math.copysign(0.45, x1)
    slope = (h - inner[1]) / x1
    lift = lambda x: inner[1] + slope * x + 0.12
    a, b = np.array((e, -y, lift(e))), np.array((x1 - e, y, lift(x1 - e)))
    c, d = a * (1, -1, 1), b * (1, -1, 1)
    up = np.array((-slope, 0, 1)) / math.hypot(slope, 1)
    m = (a + b) / 2
    strut(k, a, b, 0.45, 0.45, up)
    strut(k, c, m, 0.45, 0.45, up, (0, 0.30))
    strut(k, m, d, 0.45, 0.45, up, (0.30, 0))
    u = np.array((1, 0, slope)) / math.hypot(slope, 1)
    cross_plate(k, m, u, np.cross(up, u), 0.225)
    k.flush()


for _pid in PANELS + ["mid"]:
    @piece(f"kit.bridge.brace_{_pid}", replaces="new", pivot="lower chord line, tower-side node, mid-road")
    def _(p, pid=_pid):
        brace_piece(p, pid)


def lateral_piece(p, length):
    """Lower lateral bay over the road: a deep laced strut and a V of diagonals meeting at its middle in a riveted box."""
    k = Bulk(p)
    y = T - 0.52
    strut(k, (length, -y, 0), (length, -0.75, 0), 0.88, 0.62, step=0.80, rivet=True)
    strut(k, (length, 0.75, 0), (length, y, 0), 0.88, 0.62, step=0.80, rivet=True)
    for s in (-1, 1):
        strut(k, (0.55, s * (y - 0.35), 0), (length - 0.55, s * 0.42, 0), 0.80, 0.55, step=0.76, rivet=True)
        k.boxes((length - 0.15, s * 0.78, 0), (0.62, 0.012, 0.47))
        k.boxes((length - 0.08, s * 0.30, 0), (0.44, 0.010, 0.44))
        k.boxes((0.30, s * (y - 0.02), 0), (0.62, 0.35, 0.010))
    for q in (-1, 1):  # top and bottom plates of the box, with their rivets
        k.plate([(length + 0.45, -0.95), (length + 0.45, 0.95), (length - 0.55, 0.95), (length - 1.35, 0.55), (length - 1.35, -0.55), (length - 0.55, -0.95)],
                (0, 0, q * 0.485), (1, 0, 0), (0, 1, 0), 0.016)
        k.rivets([(length + a, b, q * 0.493) for a in (0.33, 0.12, -0.09, -0.30, -0.51) for b in np.linspace(-0.82, 0.82, 11)], (0, 0, q), 0.018, fine=q < 0)
        for s in (-1, 1):  # corner plates against the chords
            yy = s * (y - 0.02)
            k.plate([(-0.2, yy), (1.5, yy), (1.5, yy - s * 0.35), (0.5, yy - s * 1.15), (-0.2, yy - s * 1.15)], (0, 0, q * 0.452), (1, 0, 0), (0, 1, 0), 0.014)
            k.rivets([(a, yy - s * b, q * 0.459) for a in (0.0, 0.25, 0.5, 0.8, 1.1, 1.35) for b in (0.1, 0.28)], (0, 0, q), 0.018)
    k.flush()


for _b, _len in BAY.items():
    @piece(f"kit.bridge.lateral_{_b}", replaces="new", pivot="lower chord line, start of the bay, mid-road")
    def _(p, length=_len):
        lateral_piece(p, length)


# ------------------------------------------------------------------ towers
def half_x(z):
    """Half the post's size along the bridge at height z above the monolith."""
    return 1.80 - 0.62 * z / (Z_TOP - Z_MONOLITH)


@piece("kit.bridge.tower_leg", replaces="new", pivot="top of the monolith, post centre")
def _(p):
    """One tower post, 280 ft: riveted plates with corner angles, three web lines, splices, manhole covers, a ladder and node plates."""
    k, hy, top = Bulk(p), 0.75, Z_TOP - Z_MONOLITH
    cuts = np.linspace(0.0, top - 1.2, 10)
    for a, b in zip(cuts, cuts[1:]):
        wa, wb = half_x(a), half_x(b)
        for s in (-1, 1):
            k.plate([(-wa, a), (wa, a), (wb, b - 0.006), (-wb, b - 0.006)], (0, s * (hy - 0.014), 0), (1, 0, 0), (0, 0, 1), 0.028)
            k.bar((s * (wa - 0.014), 0, a), (s * (wb - 0.014), 0, b - 0.006), 2 * hy - 0.06, 0.028, up=(1, 0, 0))
        z = b
        w = half_x(z)
        if b < cuts[-1]:  # splice covers with a close rivet pattern
            for s in (-1, 1):
                k.boxes((0, s * (hy + 0.022), z), (w - 0.24, 0.010, 0.55))
                k.boxes((s * (w + 0.022), 0, z), (0.010, hy - 0.24, 0.55))
                g = [(u, v) for u in np.linspace(-0.92, 0.92, 13) for v in np.arange(-0.47, 0.48, 0.134)]
                k.rivets([(u * (w - 0.24), s * (hy + 0.032), z + v) for u, v in g], (0, s, 0), 0.019)
                k.rivets([(s * (w + 0.032), u * (hy - 0.24), z + v) for u, v in g[::1] if abs(u) < 0.95], (s, 0, 0), 0.019)
        m = (a + b) / 2  # manhole cover on both broad faces
        for s in (-1, 1):
            k.plate([(0.34 * math.cos(t), 0.46 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], (half_x(m) * 0.45, s * (hy + 0.008), m), (1, 0, 0), (0, 0, 1), 0.016, AGED)
    for sx in (-1, 1):
        for sy in (-1, 1):  # corner angles
            a, b = (sx * (half_x(0) - 0.10), sy * (hy + 0.006), 0), (sx * (half_x(top) - 0.10), sy * (hy + 0.006), top - 1.2)
            k.bar(a, b, 0.012, 0.20, up=(1, 0, 0))
            a, b = (sx * (half_x(0) + 0.006), sy * (hy - 0.10), 0), (sx * (half_x(top) + 0.006), sy * (hy - 0.10), top - 1.2)
            k.bar(a, b, 0.20, 0.012, up=(1, 0, 0))
    for fine, z0, z1, step in ((True, 0.9, 17.0, 0.16), (False, 17.0, top - 1.4, 0.24)):
        zs = np.arange(z0, z1, step)
        for s in (-1, 1):
            for off in (-0.05, -0.15):
                k.rivets([(q * (half_x(z) + off), s * (hy + 0.012), z) for z in zs for q in (-1, 1)], (0, s, 0), 0.018, fine=fine)
            k.rivets([(q * half_x(z) * 0.36, s * hy, z) for z in zs for q in (-1, 1)], (0, s, 0), 0.018, fine=fine)
            k.rivets([(s * (half_x(z) + 0.012), q * (hy - 0.10), z) for z in zs for q in (-1, 1)], (s, 0, 0), 0.018, fine=fine)
            k.rivets([(s * half_x(z), 0, z) for z in zs], (s, 0, 0), 0.018, fine=fine)
        for z in np.arange(z0 + 2.2, z1, 2.25):  # diaphragm lines
            for s in (-1, 1):
                k.rivets([(u * (half_x(z) - 0.24), s * hy, z) for u in np.linspace(-1, 1, 15)], (0, s, 0), 0.018, fine=fine)
    # node plates where the trusses meet the post
    zc = Z_CHORD - Z_MONOLITH
    gusset(k, (0, 0, zc), arms("B"), reach=2.35, fine=True)
    gusset(k, (0, 0, zc + H_TOWER), arms("T"), reach=2.0)
    # head: a cap box, a cover plate and a hand rail
    k.boxes((0, 0, top - 0.75), (1.42, hy + 0.10, 0.50)); k.boxes((0, 0, top - 0.21), (1.55, hy + 0.22, 0.045))
    for x in (-1.45, 0, 1.45):
        for y in (-0.88, 0.88):
            k.boxes((x, y, top - 0.085), (0.02, 0.02, 0.085), AGED)
    k.rivets([(x, s * (hy + 0.10), top - 0.75 + v) for x in np.linspace(-1.3, 1.3, 14) for v in (-0.4, 0.4) for s in (-1,)], (0, -1, 0), 0.02)
    k.rivets([(x, hy + 0.10, top - 0.75 + v) for x in np.linspace(-1.3, 1.3, 14) for v in (-0.4, 0.4)], (0, 1, 0), 0.02)
    # shoe: base plates, upright ribs and holding-down bolts
    k.boxes((0, 0, 0.05), (2.85, 1.75, 0.05), AGED, chamfer=0.01)
    k.boxes((0, 0, 0.14), (2.55, 1.50, 0.045), AGED, chamfer=0.01)
    for s in (-1, 1):
        for x in np.linspace(-1.6, 1.6, 6):
            k.plate([(0, 0), (0.70, 0), (0.70, 0.18), (0.06, 1.25), (0, 1.25)], (x, s * (hy + 0.012), 0.185), (0, s, 0), (0, 0, 1), 0.026, AGED)
        for y in (-0.5, 0, 0.5):
            k.plate([(0, 0), (0.72, 0), (0.72, 0.18), (0.06, 1.25), (0, 1.25)], (s * 1.812, y, 0.185), (s, 0, 0), (0, 0, 1), 0.026, AGED)
    for x in (-2.7, -1.35, 1.35, 2.7):
        for y in (-1.62, 1.62):
            p.cylinder((x, y, 0.09), (x, y, 0.17), 0.075, AGED, sides=6, bevel=0.006)
            p.cylinder((x, y, 0.16), (x, y, 0.28), 0.036, "steel_bare", sides=14)
    # ladder up the river face
    z0, z1 = 18.6, top - 1.6
    for y in (-0.21, 0.21):
        k.bar((-half_x(z0) - 0.20, y, z0), (-half_x(z1) - 0.20, y, z1), 0.012, 0.05, AGED, up=(1, 0, 0))
    zs = np.arange(z0 + 0.2, z1, 0.30)
    k.boxes([(-half_x(z) - 0.20, 0, z) for z in zs], (0.010, 0.205, 0.010), AGED, chamfer=0.003)
    zs = zs[::8]
    k.boxes([(-half_x(z) - 0.115, y, z) for z in zs for y in (-0.21, 0.21)], (0.10, 0.006, 0.02), AGED, chamfer=0.003)
    k.flush()


FRAME_LEVELS = (20.0, 36.6, 53.2, 69.8)


def tower_frame():
    """Members between the two posts, y and z above the monolith: K bracing in four tiers over a road portal, a cross-braced head."""
    out, zt = [], Z_TOP - Z_MONOLITH
    y = 11.58 - 0.72
    for i, z in enumerate(FRAME_LEVELS):
        out.append(((-y, z), (y, z), 1.10, 0.90))
        z2 = (FRAME_LEVELS + (zt - 4.0,))[i + 1]
        for s in (-1, 1):
            out.append(((s * y, z + 0.9), (s * 0.55, z2 - 0.75), 0.80, 0.70))
    for z in (zt - 4.0, zt - 0.75):
        out.append(((-y, z), (y, z), 0.70, 0.80))
    for i in range(4):  # head panel
        a, b = -y + i * y / 2, -y + (i + 1) * y / 2
        out.append(((a + 0.1, zt - 3.75), (b - 0.1, zt - 1.0), 0.32, 0.36)); out.append(((b - 0.1, zt - 3.75), (a + 0.1, zt - 1.0), 0.32, 0.28))
    return out


@piece("kit.bridge.tower_frame", replaces="new", pivot="top of the monolith, mid-road")
def _(p):
    k = Bulk(p)
    for (ya, za), (yb, zb), h, w in tower_frame():
        strut(k, (0, ya, za), (0, yb, zb), h, w, step=0.36 if h < 0.4 else 0.75, rivet=h > 0.75)
    y = 11.58 - 0.72
    for z in FRAME_LEVELS + (Z_TOP - Z_MONOLITH - 4.0,):
        for q in (-1, 1):
            if z > FRAME_LEVELS[0]:
                shape = [(-1.25, -1.62), (1.25, -1.62), (1.62, -0.55), (1.45, 0.60), (-1.45, 0.60), (-1.62, -0.55)]
                k.plate(shape, (q * 0.478, 0, z), (0, 1, 0), (0, 0, 1), 0.018)
                k.rivets([(q * 0.487, a, z + b) for a in np.linspace(-1.10, 1.10, 9) for b in (-1.42, -1.1, -0.75, -0.40, 0.0, 0.42)], (q, 0, 0), 0.019)
            if z < 80:
                for s in (-1, 1):
                    k.plate([(s * (y - 0.02), -0.62), (s * (y - 1.7), -0.62), (s * (y - 2.0), 0.2), (s * (y - 0.85), 2.3), (s * (y - 0.02), 2.7)], (q * 0.478, 0, z), (0, 1, 0), (0, 0, 1), 0.018)
                    k.rivets([(q * 0.487, s * (y - a), z + b) for a in (0.12, 0.36, 0.6) for b in np.arange(-0.45, 2.1, 0.24)], (q, 0, 0), 0.019)
    # portal: curved haunches over the road, solid plate with a flange
    n = 9
    z = FRAME_LEVELS[0] - 0.55
    for s in (-1, 1):
        arc = [(s * (y - 5.2 + 5.2 * math.sin(t)), z - 5.2 + 5.2 * math.cos(t)) for t in np.linspace(0, math.pi / 2, n + 1)]
        for (ya, za), (yb, zb) in zip(arc, arc[1:]):
            k.plate([(ya, za), (yb, zb), (s * y, z - 0.01)], (0, 0, 0), (0, 1, 0), (0, 0, 1), 0.022, chamfer=0.001)
            k.bar((0, ya, za), (0, yb, zb), 0.62, 0.022, up=(0, -s, 1))
        ts = np.linspace(0.05, math.pi / 2 - 0.05, 34)
        for q in (-1, 1):
            k.rivets([(q * 0.011, s * (y - 5.2 + 5.32 * math.sin(t)), z - 5.2 + 5.32 * math.cos(t)) for t in ts], (q, 0, 0), 0.018)
    k.flush()


# ------------------------------------------------------------------ hangers
HANGERS = (7.5, 8.5, 9.5, 10.5, 11.5, 12.5)


def hanger_piece(p, drop):
    """A riveted hanger from under the lower chord to the cross girder. The foot disappears through the deck."""
    k, w, d = Bulk(p), 0.70, 0.60
    member(k, (0, 0, -0.62), (0, 0, -drop - 0.55), d, w, step=0.60, pitch=0.15, fine=True, wide=0.10)
    k.boxes((0, 0, -0.585), (0.85, 0.52, 0.014)); k.boxes((0, 0, -0.615), (0.62, 0.47, 0.014))
    for s in (-1, 1):  # flared head brackets, both ways
        o = (0, s * (w / 2 + 0.022), 0)
        k.plate([(-0.80, -0.63), (0.80, -0.63), (0.80, -0.80), (0.31, -2.05), (-0.31, -2.05), (-0.80, -0.80)], o, (1, 0, 0), (0, 0, 1), 0.018)
        pts = [(a * (0.24 + 0.48 * max(0, (z + 2.05) / 1.42) ** 1.4), z) for a in (-1, -0.5, 0, 0.5, 1) for z in np.arange(-1.95, -0.65, 0.16)]
        k.rivets([(a, s * (w / 2 + 0.031), z) for a, z in pts], (0, s, 0), 0.019, fine=True)
        for a in (-0.55, 0, 0.55):
            k.plate([(0, -0.63), (0.13, -0.63), (0.13, -0.72), (0.03, -1.25), (0, -1.25)], (a, s * (w / 2 + 0.031), 0), (0, s, 0), (0, 0, 1), 0.014)
        k.plate([(-0.34, -0.64), (0.34, -0.64), (0.34, -1.30), (0.10, -1.62), (-0.10, -1.62), (-0.34, -1.30)], (s * (d / 2 + 0.034), 0, 0), (0, 1, 0), (0, 0, 1), 0.014)
        k.rivets([(s * (d / 2 + 0.041), a, z) for a in (-0.27, -0.09, 0.09, 0.27) for z in (-0.78, -0.95, -1.12, -1.28)], (s, 0, 0), 0.018, fine=True)
    k.flush()


for _i, _d in enumerate(HANGERS):
    @piece(f"kit.bridge.hanger_{_i + 1}", replaces="new", drop_m=_d, pivot="lower chord line")
    def _(p, drop=_d):
        hanger_piece(p, drop)


@piece("kit.bridge.hanger_foot", replaces="new", pivot="kerb-line road level, hanger centre")
def _(p):
    """Washable casing round a hanger's foot: a plain sleeve to head height and a red flared shoe."""
    k = Bulk(p)
    for s in (-1, 1):
        k.boxes((0, s * 0.425, 1.26), (0.385, 0.010, 0.86), AGED, chamfer=0.006)
        k.boxes((s * 0.375, 0, 1.26), (0.010, 0.414, 0.86), AGED, chamfer=0.006)
        for x in (-0.33, 0.33):
            k.rivets([(x, s * 0.435, z) for z in np.arange(0.62, 2.1, 0.2)], (0, s, 0), 0.016, AGED, fine=True)
        for y in (-0.36, 0.36):
            k.rivets([(s * 0.385, y, z) for z in np.arange(0.62, 2.1, 0.2)], (s, 0, 0), 0.016, AGED, fine=True)
    k.boxes((0, 0, 2.125), (0.42, 0.46, 0.022), AGED, chamfer=0.008)
    k.flush()
    rings = [(0.50, 0.55, 0.0), (0.50, 0.55, 0.12), (0.43, 0.475, 0.34), (0.405, 0.45, 0.42)]
    corners = lambda a, b, z: [(x, y, z) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
    import bmesh
    bm = bmesh.new()
    vs = [[bm.verts.new(c) for c in corners(*r)] for r in rings]
    for lo, hi in zip(vs, vs[1:]):
        for i in range(4):
            bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
    bm.faces.new(vs[-1]); bm.faces.new(vs[0][::-1])
    p._add(bm, "bridge_band_red", 0.014, 3, 40, "box", "z", None, 0.0)
