"""Builds and draws metro pieces without Blender: a check of shape, size, winding and triangle count that needs no graphics card.

  <blender>/5.3/python/bin/python.exe kit_metro_dry.py kit_metro.car_middle out.png eyeX,eyeY,eyeZ aimX,aimY,aimZ [fov] [width]
Several pieces: a+b@x/y/z/yaw. Faces seen from behind are drawn magenta. Flat light, no shadows, no textures."""
import importlib
import json
import math
import os
import struct
import sys
import types
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


class _Any(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return type(name, (), {})


for _m in ("bpy", "bmesh", "mathutils", "mathutils.geometry"):
    sys.modules.setdefault(_m, _Any(_m))
import pwkit  # noqa: E402
import kit_metro_lib as lib  # noqa: E402

DONE = {}


def _flush(self, smooth=50, weighted=True):
    DONE["v"], DONE["l"], DONE["s"] = np.concatenate(self.verts), np.concatenate(self.loops), np.concatenate(self.sizes)
    DONE["m"], DONE["names"] = np.concatenate(self.mats), list(self.names)


lib.Bulk.flush = _flush


def make(pid):
    fn, info = pwkit.PIECES[pid]
    part = pwkit.Part(pid, seed=sum(map(ord, pid)))
    fn(part)
    d = {k: v for k, v in DONE.items()}
    d["info"] = info
    d["tris"] = int((d["s"] - 2).sum())
    return d


def fan(d):
    """Triangles as vertex indices with their slot."""
    start = np.cumsum(d["s"]) - d["s"]
    T, M = [], []
    for n in np.unique(d["s"]):
        rows = np.where(d["s"] == n)[0]
        q = d["l"][start[rows][:, None] + np.arange(n)[None]]
        for k in range(1, n - 1):
            T.append(q[:, [0, k, k + 1]]); M.append(d["m"][rows])
    return np.concatenate(T), np.concatenate(M)


def edges_open(d):
    """Edges used an odd number of times: 0 for closed solids. Skins are open on purpose, so this is only a hint."""
    start = np.cumsum(d["s"]) - d["s"]
    nxt = np.arange(len(d["l"])) + 1
    nxt[start + d["s"] - 1] = start
    a, b = d["l"], d["l"][nxt]
    key = np.sort(np.stack([a, b], 1), 1)
    _u, c = np.unique(key[:, 0] * (len(d["v"]) + 1) + key[:, 1], return_counts=True)
    return int((c % 2).sum())


def png(path, a):
    h, w, _ = a.shape
    raw = b"".join(b"\0" + a[y].tobytes() for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def draw(tris, cols, eye, aim, path, fov=60, W=1200, H=750, lit=None):
    eye, aim = np.array(eye, float), np.array(aim, float)
    f = lib.unit(aim - eye); r = lib.unit(np.cross(f, (0, 0, 1.0))); u = np.cross(r, f)
    k = W / 2 / math.tan(math.radians(fov) / 2)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ok = np.linalg.norm(n, axis=1) > 1e-12
    n = lib.unit(n)
    back = np.sum(n * (eye - tris[:, 0]), 1) < 0
    c = (tris - eye) @ np.stack([r, u, f], 1)
    ok &= c[:, :, 2].max(1) > 0.05
    near = 0.05
    out_t, out_i = [], []
    for i in np.where(ok)[0]:   # clip against the near plane
        q = c[i]
        if q[:, 2].min() >= near:
            out_t.append(q); out_i.append(i); continue
        poly = []
        for a, b in zip(q, np.roll(q, -1, 0)):
            if a[2] >= near:
                poly.append(a)
            if (a[2] >= near) != (b[2] >= near):
                poly.append(a + (b - a) * (near - a[2]) / (b[2] - a[2]))
        for j in range(1, len(poly) - 1):
            out_t.append(np.array([poly[0], poly[j], poly[j + 1]])); out_i.append(i)
    c, idx = np.array(out_t), np.array(out_i)
    X, Y, Z = W / 2 + k * c[:, :, 0] / c[:, :, 2], H / 2 - k * c[:, :, 1] / c[:, :, 2], 1 / c[:, :, 2]
    zb, img = np.zeros((H, W)), np.full((H, W), -1)
    x0, x1 = np.clip(np.floor(X.min(1)), 0, W).astype(int), np.clip(np.ceil(X.max(1)) + 1, 0, W).astype(int)
    y0, y1 = np.clip(np.floor(Y.min(1)), 0, H).astype(int), np.clip(np.ceil(Y.max(1)) + 1, 0, H).astype(int)
    det = (Y[:, 1] - Y[:, 2]) * (X[:, 0] - X[:, 2]) + (X[:, 2] - X[:, 1]) * (Y[:, 0] - Y[:, 2])
    for i in np.where((x1 > x0) & (y1 > y0) & (np.abs(det) > 1e-9))[0]:
        xs, ys = np.arange(x0[i], x1[i]) + 0.5, np.arange(y0[i], y1[i])[:, None] + 0.5
        a = ((Y[i, 1] - Y[i, 2]) * (xs - X[i, 2]) + (X[i, 2] - X[i, 1]) * (ys - Y[i, 2])) / det[i]
        b = ((Y[i, 2] - Y[i, 0]) * (xs - X[i, 2]) + (X[i, 0] - X[i, 2]) * (ys - Y[i, 2])) / det[i]
        g = 1 - a - b
        z = a * Z[i, 0] + b * Z[i, 1] + g * Z[i, 2]
        s = slice(y0[i], y1[i]), slice(x0[i], x1[i])
        m = (a >= 0) & (b >= 0) & (g >= 0) & (z > zb[s])
        zb[s][m] = z[m]; img[s][m] = idx[i]
    shade = 0.40 + 0.35 * np.clip(n @ lib.unit((0.35, -0.55, 0.75)), 0, 1) + 0.25 * np.abs(np.sum(n * f, 1))
    rgb = cols * (np.where(lit, 1.0, shade) if lit is not None else shade)[:, None]
    rgb[back] = (255, 0, 255)
    a = np.where((img >= 0)[..., None], rgb[np.maximum(img, 0)], (150, 165, 185))
    # thin dark lines where the depth or the face direction jumps
    e = np.zeros((H, W), bool)
    N = n[np.maximum(img, 0)]
    for ax in (0, 1):
        dz = np.abs(np.diff(zb, axis=ax)) > 0.03 * np.minimum(*(np.take(zb, range(1, zb.shape[ax]), ax), np.take(zb, range(zb.shape[ax] - 1), ax)))
        dn = np.sum(np.take(N, range(1, N.shape[ax]), ax) * np.take(N, range(N.shape[ax] - 1), ax), -1) < 0.8
        if ax == 0:
            e[1:] |= dz | dn
        else:
            e[:, 1:] |= dz | dn
    a = np.where(e[..., None], a * 0.55, a)
    png(path, np.clip(a, 0, 255).astype(np.uint8))


def main():
    for m in ("kit_metro", "kit_metro_b", "kit_metro_c", "kit_metro_d", "kit_metro_e"):
        if os.path.exists(os.path.join(HERE, m + ".py")):
            importlib.import_module(m)
    rows = {}
    import glob
    for p in glob.glob(os.path.join(HERE, "..", "surfaces*.json")):
        with open(p, encoding="utf-8") as f:
            rows.update({r["id"]: r for r in json.load(f)["surfaces"]})
    if len(sys.argv) < 3:
        for pid in sys.argv[1].split("+") if len(sys.argv) > 1 else pwkit.PIECES:
            d = make(pid if pid.startswith("kit.") else "kit.metro." + pid)
            lo, hi = d["v"].min(0), d["v"].max(0)
            print(f"{pid:36s} tris={d['tris']:7d} size={np.round(hi - lo, 3)} min={np.round(lo, 3)} max={np.round(hi, 3)} slots={len(d['names'])} open={edges_open(d)} bad={[s for s in d['names'] if s not in rows]}")
        return
    T, C, L = [], [], []
    for item in sys.argv[1].split("+"):
        name, _, pos = item.partition("@")
        d = make("kit.metro." + name)
        x, y, z, yaw = ([float(q) for q in pos.split("/")] + [0, 0, 0, 0])[:4] if pos else (0, 0, 0, 0)
        M = lib.at(x, y, z) @ lib.turn("z", yaw)
        t, m = fan(d)
        T.append((d["v"] @ M[:3, :3].T + M[:3, 3])[t])
        tint = np.array([rows.get(n, {}).get("tint", [255, 0, 0]) for n in d["names"]], float)
        C.append(tint[m]); L.append(np.array([rows.get(n, {}).get("kind") == "emissive" for n in d["names"]])[m])
    eye, aim = ([float(q) for q in a.split(",")] for a in sys.argv[3:5])
    fov, W = float(sys.argv[5]) if len(sys.argv) > 5 else 60, int(sys.argv[6]) if len(sys.argv) > 6 else 1200
    draw(np.concatenate(T), np.concatenate(C), eye, aim, sys.argv[2], fov, W, W * 5 // 8, np.concatenate(L))


if __name__ == "__main__":
    main()
